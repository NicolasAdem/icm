"""B5: finite lender revenue, separate from legacy discounted lifetime CLV.

Forecasts consume B4 opening-exposure accruals. Actuals consume the B1 personal
monthly ledger and independently reconcile uniquely identified source postings.
Both are nominal EUR, exclude principal and insurance, and retain signed revenue.
No file access to outcomes occurs on the forecast path. No cohort subset returns.
"""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, localcontext
from types import MappingProxyType

from .contract_accrual import build_contract_paths
from .observed_state import decimal
from .validate import (COMPONENTS, CONTRACT_DIR, anniversary, fail,
                       load_json, unique, validate_assumptions, validate_features,
                       validate_node, validate_outcomes, validate_owner)

ZERO = Decimal(0)
LEDGER_VERSION = '1.1'
MORTGAGE, OTHER, DEPOSIT, FEES = COMPONENTS


def _components(values=None):
    return MappingProxyType({key: ZERO if values is None else values[key] for key in COMPONENTS})


def _sum_components(rows):
    return _components({key: sum((row.components[key] for row in rows), ZERO) for key in COMPONENTS})


@dataclass(frozen=True)
class ProductRevenue:
    product_id: str
    components: object

    @property
    def total_eur(self):
        return sum(self.components.values(), ZERO)


@dataclass(frozen=True)
class RevenueMonth:
    month: int
    period_end_date: str
    components: object
    products: tuple[ProductRevenue, ...] = ()

    @property
    def total_eur(self):
        return sum(self.components.values(), ZERO)


@dataclass(frozen=True)
class Revenue60m:
    client_id: str
    relationship_id: str
    group_id: str
    origination_date: str
    score_name: str
    origination_net_fees_eur: Decimal
    months: tuple[RevenueMonth, ...]
    data_kind: str
    ledger_version: str = LEDGER_VERSION
    unit: str = 'raw nominal undiscounted EUR, lender-only'
    insurance_policy: str = 'excluded_forecast_and_actual'

    @property
    def components(self):
        """Four period-1..60 totals; month-zero fee is explicitly separate."""
        return _sum_components(self.months)

    @property
    def total_eur(self):
        return self.origination_net_fees_eur + sum(self.components.values(), ZERO)


def _validate_assumptions(assumptions):
    validate_node(assumptions, load_json(CONTRACT_DIR/'assumptions_schema.json'), config=True)
    validate_assumptions(assumptions)


def _debt_fee_schedules(products, assumptions, config):
    required = {p.product_id for p in products if p.product_type == 'existing_debt'
                and p.lender_ownership == 'lender'}
    if config is None and not required:
        return {}
    validate_node(config, load_json(CONTRACT_DIR/'existing_debt_fees_schema.json'), config=True)
    unique(config['schedules'], 'obligation_id', '$.existing_debt_fees.schedules', 'C_CONFIG')
    schedules = {r['obligation_id']: r['fee_schedule_id'] for r in config['schedules']}
    known = {row['id'] for row in assumptions['fee_schedule']}
    if not required <= set(schedules) or not set(schedules.values()) <= known:
        fail('C_CONFIG', '$.existing_debt_fees', 'every lender debt requires a sourced B1 fee schedule, including explicit zero')
    return schedules


def accumulate_after_60m(path, assumptions, *, existing_debt_fee_config=None):
    """Accumulate a B4 ContractPath, never its payments or closing wealth.

    Opening balances, interest and FTP are already personal: do not share them
    again. Full-contract fees are allocated once. Only the new index mortgage
    receives an origin fee; existing holdings were not newly opened at origin.
    Scheduled monthly fees apply through the last interest-bearing loan period
    or asset expiry period. No unobserved product acquisition/insurance priors.
    """
    _validate_assumptions(assumptions)
    household = path.household_path
    state = household.opening.state
    products = {p.product_id: p for p in state.products}
    debt_fees = _debt_fee_schedules(state.products, assumptions, existing_debt_fee_config)
    if len(products) != len(state.products):
        fail('C_DUPLICATE_ID', '$.products', 'distinct contract IDs required')
    if (len(path.months) != 60 or any(m.period != household.context.period(n)
            for n, m in enumerate(path.months, 1))):
        fail('C_COVERAGE', '$.forecast.months', 'exactly 60 complete ordered forward periods required')
    fees = {f['id']: f for f in assumptions['fee_schedule']}
    mortgage = products[state.loan_id]
    origin_fee = mortgage.lender_revenue(
        decimal(fees[mortgage.fee_schedule_id]['origination_net_fee_eur']) * mortgage.client_share)
    months = []
    for month in path.months:
        if (len(month.products) != len(products)
                or {p.product_id for p in month.products} != set(products)):
            fail('C_COVERAGE', '$.forecast.products', 'every observed contract required once per month')
        rows = []
        for accrual in month.products:
            p = products[accrual.product_id]
            values = dict(_components())
            if accrual.state in ('loan', 'overdraft'):
                key = MORTGAGE if p.product_type == 'mortgage' else OTHER
                values[key] = accrual.interest_eur - accrual.ftp_eur
                active = accrual.opening_balance_eur < 0
                # A held current account has a recurring fee even at zero.
                if p.product_type == 'current':
                    active = True
            elif accrual.state == 'deposit':
                values[DEPOSIT] = accrual.ftp_eur - accrual.interest_eur
                active = True
            else:
                active = accrual.state == 'investment'
            if p.contract_end_date:
                active = active and month.period.start < date.fromisoformat(p.contract_end_date)
            schedule_id = debt_fees.get(p.product_id) if p.product_type == 'existing_debt' else p.fee_schedule_id
            if active and schedule_id is not None:
                values[FEES] = decimal(fees[schedule_id]['monthly_net_fee_eur']) * p.client_share
            rows.append(ProductRevenue(p.product_id, _components(
                {key: p.lender_revenue(value) for key, value in values.items()})))
        rows = tuple(rows)
        months.append(RevenueMonth(month.period.number, month.period.end.isoformat(),
                                   _sum_components(rows), rows))
    return Revenue60m(state.client_id, state.relationship_id, state.group_id,
        state.origination_date, 'After_60m', origin_fee, tuple(months), assumptions['data_kind'])


def build_after_60m(features, assumptions, path_config, accrual_config, *, funding_order='lender_first',
                    existing_debt_fee_config=None):
    """Canonical origin-only inputs -> complete scheduled After_60m cohort.

    B1 required FTP/fee slots and B4 conventions are enforced, with no legacy
    defaults. Lifetime CLV, rescaling, pricing and actual events are not called.
    """
    with localcontext() as ctx:
        ctx.prec = 28
        paths = build_contract_paths(features, assumptions, path_config, accrual_config,
                                     funding_order=funding_order)
        return tuple(accumulate_after_60m(path, assumptions,
            existing_debt_fee_config=existing_debt_fee_config) for path in paths)


def validate_revenue_config(config):
    validate_node(config, load_json(CONTRACT_DIR/'revenue_config_schema.json'), config=True)


def _join_cohort(features, outcomes):
    origins = {r['relationship_id']: r for r in features['records']}
    actuals = {r['relationship_id']: r for r in outcomes['records']}
    if set(origins) != set(actuals):
        fail('C_COVERAGE', '$.records', 'actuals must match the entire fixed eligible cohort exactly')
    for key, origin in origins.items():
        if any(origin[field] != actuals[key][field] for field in
               ('client_id', 'group_id', 'origination_date', 'horizon_months')):
            fail('C_COVERAGE', '$.records', 'origin and outcome identities/dates must agree')
    return origins, actuals


def _period(origin, recognition, kind):
    if kind == 'origination_fee':
        return 0 if recognition == origin else None
    # Exact B1 intervals (origin+(m-1), origin+m], including clamped anniversaries.
    for n in range(1, 61):
        if anniversary(origin, n-1) < recognition <= anniversary(origin, n):
            return n
    return None


def _reconcile_source(origins, actuals, outcomes, assumptions, config, controls):
    """Allocate bank source entries once, compare with already-personal B1 rows.

    Source shares describe the bank's actual account allocation; never infer
    them from mortgage borrower counts. Include all owners, even owners outside
    this cohort, to reconcile each source total. Only exact cohort identities
    contribute, and their recognition dates must lie inside the chosen horizon.
    """
    validate_node(controls, load_json(CONTRACT_DIR/'revenue_controls_schema.json'), config=True)
    for field in ('data_kind', 'ledger_version', 'ftp_mapping_version', 'allocation_version',
                  'source_ledger_sha256'):
        if controls[field] != outcomes[field]:
            fail('C_RECONCILIATION', '$.controls', 'source controls and monthly ledger metadata differ')
    entries = controls['entries']
    unique(entries, 'entry_id', '$.controls.entries', 'C_RECONCILIATION')
    by_id = {e['entry_id']: e for e in entries}
    ftp = {}
    for mapping in assumptions['ftp_mapping']:
        ftp.setdefault(mapping['role'], set()).add(mapping['actual_ledger_code'])
    expected = {rid: {m: {key: ZERO for key in COMPONENTS} for m in range(61)} for rid in origins}
    origin_fees = set()
    for e in entries:
        validate_owner(e, assumptions['bank_id'], '$.controls.entries')
        if e['lender_ownership'] != 'lender':
            fail('C_RECONCILIATION', '$.controls.entries', 'actual revenue must be lender-only')
        component, kind, product = e['component'], e['booking_kind'], e['product_type']
        allowed = {'mortgage': (MORTGAGE, FEES), 'other_lending': (OTHER, FEES),
                   'deposit': (DEPOSIT, FEES), 'investment': (FEES,)}
        if component not in allowed[product]:
            fail('C_RECONCILIATION', '$.controls.entries', 'product and revenue component disagree')
        role = ('loan_funding_charge' if component in (MORTGAGE, OTHER) else
                'deposit_deployment_credit' if component == DEPOSIT else None)
        allowed_codes = {'not_applicable'} if role is None else ftp[role]
        if e['ftp_ledger_code'] not in allowed_codes:
            fail('C_CONFIG', '$.controls.entries', 'actual FTP code has missing or incompatible role')
        amount = decimal(e['amount_total_eur'])
        if e['reversal_of']:
            original = by_id.get(e['reversal_of'])
            if (kind != 'period_revenue' or component != FEES or amount >= 0
                    or e['reversal_of'] == e['entry_id']):
                fail('C_RECONCILIATION', '$.controls.entries', 'fee reversals must be signed negative monthly postings')
            if original and (original['component'] != FEES or original['amount_total_eur'] <= 0
                    or original['product_id'] != e['product_id']
                    or original['recognition_date'] > e['recognition_date']):
                fail('C_RECONCILIATION', '$.controls.entries', 'reversal does not match the referenced fee')
            # A reversal of a pre-window fee may reference a bank source ID
            # outside this extract. It is still counted once at recognition.
        allocations = e['allocations']
        unique(allocations, 'relationship_id', '$.controls.allocations', 'C_RECONCILIATION')
        unique(allocations, 'client_id', '$.controls.allocations', 'C_RECONCILIATION')
        if sum((decimal(a['share']) for a in allocations), ZERO) != 1:
            fail('C_RECONCILIATION', '$.controls.allocations', 'all source holder shares must sum to one exactly')
        if kind == 'origination_fee':
            key = (e['institution_id'], e['product_id'])
            if component != FEES or product != 'mortgage' or key in origin_fees:
                fail('C_RECONCILIATION', '$.controls.entries', 'one consolidated origin fee per index mortgage required')
            origin_fees.add(key)
        matched = False
        for allocation in allocations:
            rid = allocation['relationship_id']
            if rid not in origins:
                if allocation['client_id'] in {r['client_id'] for r in origins.values()}:
                    fail('C_RECONCILIATION', '$.controls.allocations', 'cohort client has an incorrect relationship key')
                continue
            matched = True
            origin = origins[rid]
            if allocation['client_id'] != origin['client_id']:
                fail('C_RECONCILIATION', '$.controls.allocations', 'personal identity mismatch')
            month = _period(date.fromisoformat(origin['origination_date']),
                            date.fromisoformat(e['recognition_date']), kind)
            if month is None:
                fail('C_COVERAGE', '$.controls.entries', 'posting outside this relationship horizon')
            if kind == 'origination_fee' and e['product_id'] != origin['loan']['loan_id']:
                fail('C_RECONCILIATION', '$.controls.entries', 'origin fee must belong to the index mortgage')
            expected[rid][month][component] += amount * decimal(allocation['share'])
        if not matched:
            fail('C_RECONCILIATION', '$.controls.entries', 'unrelated source posting in cohort extract')
    tolerance = decimal(config['reconciliation_tolerance_eur'])
    for rid, actual in actuals.items():
        comparisons = [(decimal(actual['origination_net_fees_eur']), expected[rid][0][FEES])]
        comparisons.extend((decimal(m[key]), expected[rid][m['month']][key])
                           for m in actual['months'] for key in COMPONENTS)
        if any(abs(left-right) > tolerance for left, right in comparisons):
            fail('C_RECONCILIATION', '$.records', 'personal components do not reconcile to allocated source postings')


def build_realised_60m(features, outcomes, assumptions, revenue_config, source_controls):
    """Validate and reconcile the whole fixed cohort before returning outcomes.

    B1 amounts are already net of actual bank FTP and already personal. Do not
    recompute actual FTP using forecast rates, multiply shares again, replay
    events, fill months, clip reversals, or truncate follow-up at mortgage payoff.
    B6 owns frozen-cohort seals and access control; this join enforces equality.
    """
    validate_revenue_config(revenue_config)
    _validate_assumptions(assumptions)
    validate_node(features, load_json(CONTRACT_DIR/'feature_schema.json'))
    validate_features(features, assumptions)
    validate_node(outcomes, load_json(CONTRACT_DIR/'outcome_schema.json'))
    validate_outcomes(outcomes)
    if outcomes['data_kind'] != features['data_kind']:
        fail('C_CONFIG', '$.data_kind', 'feature and outcome provenance must match')
    for field in ('ledger_version', 'ftp_mapping_version', 'allocation_version'):
        if outcomes[field] != revenue_config[field]:
            fail('C_CONFIG', '$.'+field, 'actual ledger must use the frozen recognition/mapping version')
    origins, actuals = _join_cohort(features, outcomes)
    with localcontext() as ctx:
        ctx.prec = 28
        _reconcile_source(origins, actuals, outcomes, assumptions, revenue_config, source_controls)
        results = []
        for rid, origin in origins.items():
            record = actuals[rid]
            months = tuple(RevenueMonth(m['month'], m['period_end_date'],
                _components({key: decimal(m[key]) for key in COMPONENTS}))
                for m in sorted(record['months'], key=lambda m: m['month']))
            results.append(Revenue60m(origin['client_id'], rid, origin['group_id'],
                origin['origination_date'], 'Realised_60m', decimal(record['origination_net_fees_eur']),
                months, outcomes['data_kind']))
        return tuple(results)
