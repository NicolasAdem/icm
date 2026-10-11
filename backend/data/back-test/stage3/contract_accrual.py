"""B4: conserved personal cash and opening-exposure contract accrual.

No score, outcomes, discounting or invented holdings. B5 consumes the separate
interest/FTP exposures and constructs the lender-only revenue ledger. Monthly
rates, cash routing and terminal settlement require explicit bank conventions.
"""
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal, localcontext

from .household_path import HouseholdPath, build_household_paths, snapshot_hash
from .observed_state import decimal
from .origin import Period
from .validate import anniversary, fail, load_json

ZERO = Decimal(0)
RATE_CONVENTIONS = ('nominal_divided_by_12', 'effective_annual')


def validate_config(config):
    fields = {'asset_rate_convention', 'ftp_rate_convention',
              'overdraft_rate_convention', 'cash_routing'}
    if not isinstance(config, dict) or set(config) != fields:
        fail('C_CONFIG', '$.accrual_config', 'all four explicit accrual conventions required')
    for key in fields - {'cash_routing'}:
        if config[key] not in RATE_CONVENTIONS:
            fail('C_CONFIG', '$.accrual_config.' + key, 'annual-to-monthly convention required')
    if config['cash_routing'] != 'lender_current_then_stable_id':
        fail('C_CONFIG', '$.accrual_config.cash_routing', 'explicit supported cash policy required')


def monthly_rate(annual, convention):
    if convention == 'nominal_divided_by_12':
        return annual / 12
    if convention == 'effective_annual':
        return (1 + annual) ** (Decimal(1) / 12) - 1
    fail('C_CONFIG', '$.annual_rate_convention', 'unsupported rate convention')


@dataclass(frozen=True)
class ProductAccrual:
    product_id: str
    state: str
    opening_balance_eur: Decimal
    interest_eur: Decimal
    ftp_eur: Decimal
    payment_eur: Decimal
    cash_transfer_eur: Decimal
    closing_balance_eur: Decimal


@dataclass(frozen=True)
class AccruedMonth:
    period: Period
    income_eur: Decimal
    expenditure_eur: Decimal
    products: tuple[ProductAccrual, ...]


@dataclass(frozen=True)
class ContractPath:
    household_path: HouseholdPath
    months: tuple[AccruedMonth, ...]
    accrual_config_sha256: str


def _check_contracts(path):
    products = path.opening.state.products
    if len({p.product_id for p in products}) != len(products):
        fail('C_DUPLICATE_ID', '$.products', 'distinct account and loan contract IDs required')
    # Stable IDs preserve each account's rates even for same-kind contracts.
    currents = sorted((p for p in products if p.product_type == 'current'
        and p.holding_status == 'held' and p.lender_ownership == 'lender'
        and p.contract_end_date is None), key=lambda p: p.product_id)
    if not currents:
        fail('C_CONFIG', '$.cash_routing', 'observed open lender current account required; no synthetic account')
    for p in products:
        if p.balance_eur < 0 and p.product_type == 'current' and p.lender_ownership == 'external':
            fail('E_OBLIGATION_TYPE', '$.opening_balances', 'external overdraft terms are unsupported')
        if p.product_type in ('mortgage', 'existing_debt'):
            rate = monthly_rate(p.annual_rate_decimal, p.annual_rate_convention)
            origin, first = path.context.origin, date.fromisoformat(p.first_payment_date)
            first_period = (first.year-origin.year)*12 + first.month-origin.month
            if first > anniversary(origin, first_period):
                first_period += 1
            outstanding = -p.balance_eur * (1 + rate) ** (first_period - 1)
            # A recorded cent-rounded instalment may leave a small final
            # adjustment. Derive its maximum accumulated half-cent error;
            # never manufacture a balloon for an inconsistent origin contract.
            rounding_bound = ZERO
            for number in range(1, p.term_months + 1):
                owed = outstanding * (1 + rate)
                rounding_bound = rounding_bound * (1 + rate) + Decimal('.005') * p.client_share
                if number < p.term_months:
                    outstanding = max(ZERO, owed - p.scheduled_payment_eur)
            if owed > p.scheduled_payment_eur + rounding_bound:
                fail('E_REPAYMENT', '$.products',
                     'accepted payment does not amortise at the stated term; unsupported terminal balloon')
    return products, currents[0].product_id


def accrue_path(path, assumptions, config):
    """Consume B3 instructions once; all changes settle at period end.

    Opening principal bears one month's interest and FTP, including periods
    before a delayed first due date. Unpaid scheduled interest capitalizes.
    Accepted instalments are preserved; final settlement is remaining principal
    plus interest (the terminal amortising payment), with no residual debt.
    Surplus goes to a held lender current account. Deficits drain positive
    liquid holdings in stable lender/type/ID order before that account overdraws.
    Negative forecasts remain in the path. FTP never changes personal cash.
    """
    validate_config(config)
    products, settlement = _check_contracts(path)
    ftp = {r['key']: monthly_rate(decimal(r['annual_rate_decimal']),
           config['ftp_rate_convention']) for r in assumptions['ftp_mapping']}
    od = assumptions['overdraft_terms']
    od_rate = monthly_rate(decimal(od['client_annual_rate_decimal']), config['overdraft_rate_convention'])
    od_ftp = ftp[od['ftp_key']]
    balances = {p.product_id: p.balance_eur for p in products}
    order = sorted((p for p in products if p.product_type in ('current','savings','investment')
                    and p.holding_status == 'held'), key=lambda p: (
        p.lender_ownership != 'lender', ('current','savings','investment').index(p.product_type), p.product_id))
    months = []
    for cash in path.months:
        rows = {}
        due = {p.product_id: p for p in cash.payments}
        if len(due) != len(cash.payments):
            fail('C_STATE', '$.payments', 'multiple payments for one contract in a period')
        net = cash.income_eur - cash.household_expenditure_eur
        for p in products:
            opening = balances[p.product_id]
            interest = funding = payment = ZERO
            closing = opening
            if p.holding_status == 'verified_absent':
                state = 'absent'
            elif p.product_type in ('mortgage', 'existing_debt'):
                state = 'loan'
                rate = monthly_rate(p.annual_rate_decimal, p.annual_rate_convention)
                interest = -opening * rate
                funding = -opening * ftp[p.ftp_key] if p.lender_ownership == 'lender' else ZERO
                owed = -opening + interest
                instruction = due.get(p.product_id)
                if instruction:
                    payment = (owed if instruction.number == p.term_months else
                               min(owed, instruction.amount_eur))
                closing = opening - interest + payment
                net -= payment
            elif opening < 0:
                state = 'overdraft'
                interest, funding = -opening * od_rate, -opening * od_ftp
                closing -= interest
            else:
                state = 'investment' if p.product_type == 'investment' else 'deposit'
                active = p.contract_end_date is None or cash.period.start < date.fromisoformat(p.contract_end_date)
                if active:
                    interest = opening * monthly_rate(p.annual_rate_decimal, config['asset_rate_convention'])
                    if state == 'deposit' and p.lender_ownership == 'lender':
                        funding = opening * ftp[p.ftp_key]
                    closing += interest
            rows[p.product_id] = ProductAccrual(p.product_id, state, opening, interest,
                                               funding, payment, ZERO, closing)

        def transfer(product_id, amount):
            row = rows[product_id]
            rows[product_id] = replace(row, cash_transfer_eur=row.cash_transfer_eur + amount,
                                      closing_balance_eur=row.closing_balance_eur + amount)

        # Contract expiry returns the entire holding, including this period's
        # interest. No contribution, principal or growth vanishes at maturity.
        for p in products:
            if p.contract_end_date and cash.period.end >= date.fromisoformat(p.contract_end_date):
                released = rows[p.product_id].closing_balance_eur
                transfer(p.product_id, -released)
                net += released
        if net < 0:
            for p in order:
                used = min(max(ZERO, rows[p.product_id].closing_balance_eur), -net)
                transfer(p.product_id, -used)
                net += used
        transfer(settlement, net)
        balances = {pid: row.closing_balance_eur for pid, row in rows.items()}
        months.append(AccruedMonth(cash.period, cash.income_eur,
            cash.household_expenditure_eur, tuple(rows[k] for k in sorted(rows))))
    return ContractPath(path, tuple(months), snapshot_hash(config))


def build_contract_paths(features, assumptions, path_config, accrual_config, *, funding_order='lender_first'):
    """Validated canonical features -> B2/B3 -> finite B4 accrual, atomically."""
    validate_config(accrual_config)
    with localcontext() as ctx:
        ctx.prec = 28
        paths = build_household_paths(features, assumptions, path_config, funding_order=funding_order)
        return tuple(accrue_path(p, assumptions, accrual_config) for p in paths)


def load_contract_paths(features_path, assumptions_path, path_config_path, accrual_config_path):
    return build_contract_paths(*(load_json(p) for p in (
        features_path, assumptions_path, path_config_path, accrual_config_path)))
