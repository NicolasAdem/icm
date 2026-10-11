"""B3: explicit-origin, observed-net household cash instructions for months 1-60.

No lifetime engine, tax, Acquired, clock override, outcomes or revenue score.
B4 consumes the scheduled payment instructions alongside the observed contracts
to accrue interest, cap final repayments and fund accounts. Scheduled surplus is
therefore a budget instruction, not an accrued closing asset balance or profit.
"""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, localcontext
import hashlib
import json

from .observed_state import ObservedState, decimal, prepare_observed_states
from .origin import OriginationContext, Period
from .validate import (CONTRACT_DIR, anniversary, fail, load_json, monthly_net_salary,
                       unique, validate_node)


def snapshot_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode('utf-8')).hexdigest()


def validate_path_config(config, assumptions):
    validate_node(config, load_json(CONTRACT_DIR / 'path_config_schema.json'), config=True)
    if config['data_kind'] != assumptions['data_kind']:
        fail('C_CONFIG', '$.path_config.data_kind', 'scenario provenance must match')
    unique(config['profession_curves'], 'id', '$.profession_curves', 'C_CONFIG')
    curves = {curve['id']: curve['anchor_points'] for curve in config['profession_curves']}
    for points in curves.values():
        ages = [p['age_years'] for p in points]
        if ages != sorted(set(ages)):
            fail('C_CONFIG', '$.profession_curves', 'strictly increasing distinct anchor ages required')
    for mapping in assumptions['profession_mapping']:
        points = curves.get(mapping['curve_id'])
        if points is None or snapshot_hash(points) != mapping['source']['sha256']:
            fail('C_CONFIG', '$.profession_mapping', 'missing or changed frozen curve snapshot')
    col = config['cost_of_living']
    if (col['id'] != assumptions['cost_of_living']['household_curve_ref']
            or snapshot_hash(col['parameters']) != assumptions['cost_of_living']['source']['sha256']):
        fail('C_CONFIG', '$.cost_of_living', 'missing or changed frozen household snapshot')
    return curves


def _shape(points, age):
    if not decimal(points[0]['age_years']) <= age <= decimal(points[-1]['age_years']):
        fail('C_CONFIG', '$.profession_curves', 'frozen shape must cover the full origin age/horizon')
    for left, right in zip(points, points[1:]):
        lo, hi = decimal(left['age_years']), decimal(right['age_years'])
        if age <= hi:
            weight = (age - lo) / (hi - lo)
            return decimal(left['shape_value']) + weight * (
                decimal(right['shape_value']) - decimal(left['shape_value']))
    raise AssertionError('validated curve lacks a segment')


@dataclass(frozen=True)
class NetSalary:
    context: OriginationContext
    monthly_eur: Decimal
    points: tuple

    def receipt(self, period):
        # First receipt is the observed origin salary. Later receipts follow the
        # frozen shape at period START; no pre-receipt month-zero progression.
        origin_shape = _shape(self.points, self.context.age_on(self.context.origin))
        shape = _shape(self.points, self.context.age_on(period.start))
        return Receipt(period.end, self.monthly_eur * shape / origin_shape)


@dataclass(frozen=True)
class Receipt:
    date: date
    amount_eur: Decimal


@dataclass(frozen=True)
class Payment:
    product_id: str
    number: int
    date: date
    amount_eur: Decimal


@dataclass(frozen=True)
class HouseholdBudget:
    before_housing_eur: Decimal
    rent_removed_eur: Decimal
    owner_costs_eur: Decimal
    after_housing_eur: Decimal


def household_budget(household, parameters, period):
    """Unchanged bounded-exponential coefficients, evaluated in household units.

    Observed total household income/composition and explicit housing cash stay
    fixed. No unobserved partner wage path is invented. The frozen floor grows
    from period 1's origin level; each additional household member uses the
    existing additional-person coefficient, an explicit scenario assumption.
    """
    y = decimal(household['net_monthly_income_eur'])
    ref = decimal(parameters['CostToLiveIncomeReference'])
    fraction = Decimal(0)
    if y > ref:
        fraction = decimal(parameters['CostToLiveSavingsFractionMax']) * (
            1 - (-decimal(parameters['CostToLiveSavingsSlopePerEuro']) * (y - ref)).exp())
    members = household['adults'] - 1 + household['dependants_today']
    floor = (decimal(parameters['CostToLiveInMonthMinimum']) + members *
             decimal(parameters['CostToLiveInMonthMinimumPerDependantPerson']))
    floor *= (1 + decimal(parameters['CostToLiveInMonthMinimumGrowthPerYear'])) ** (
        Decimal(period.number - 1) / 12)
    before = max(y * (1 - fraction), floor)
    rent = decimal(household['rent_before_eur'])
    owner = decimal(household['owner_costs_monthly_eur'])
    if period.number == 1 and rent > before:
        fail('E_HOUSEHOLD', '$.household.rent_before_eur',
             'origin rent exceeds the entire modelled household budget')
    return HouseholdBudget(before, rent, owner, before - rent + owner)


def _payments(state):
    """Emit each contractual instruction once, preserving the accepted payment.

    Origin-aligned due dates retain the origin day through short months. Other
    schedules anchor on the supplied first due date, including delayed starts.
    Do not repeatedly add a month to an already-clamped date.
    """
    context = state.context
    end = context.period(60).end
    payments = []
    for product in state.products:
        if product.scheduled_payment_eur is None:
            continue
        first = date.fromisoformat(product.first_payment_date)
        aligned = first == context.period(1).end
        for offset in range(product.term_months):
            due = anniversary(context.origin, offset + 1) if aligned else anniversary(first, offset)
            if due > end:
                break
            payments.append(Payment(product.product_id, offset + 1, due,
                                    product.scheduled_payment_eur))
    return tuple(sorted(payments, key=lambda p: (p.date, p.product_id)))


@dataclass(frozen=True)
class OpeningSnapshot:
    date: date
    state: ObservedState
    dependants: int
    receipts: tuple = ()
    payments: tuple = ()
    household_expenditure_eur: Decimal = Decimal(0)


@dataclass(frozen=True)
class MonthlyCash:
    period: Period
    dependants: int
    receipts: tuple[Receipt, ...]
    payments: tuple[Payment, ...]
    household_budget: HouseholdBudget
    household_expenditure_eur: Decimal

    @property
    def income_eur(self):
        return sum((r.amount_eur for r in self.receipts), Decimal(0))

    @property
    def scheduled_surplus_eur(self):
        return self.income_eur - self.household_expenditure_eur - sum(
            (p.amount_eur for p in self.payments), Decimal(0))


@dataclass(frozen=True)
class HouseholdPath:
    context: OriginationContext
    opening: OpeningSnapshot
    months: tuple[MonthlyCash, ...]
    profession_id: str
    curve_id: str
    curve_source_date: str
    income_policy: str
    scenario_sha256: str
    assumptions_sha256: str


def build_household_paths(features, assumptions, path_config, *, funding_order='lender_first'):
    """Atomic canonical intake -> observed state -> exactly 60 cash instructions.

    Only feature documents are accepted. Closed B1 intake rejects all actual
    events and both past/future dependant-event lists. No clock or outcome
    argument exists. All parameter slots and matched curve IDs are explicit.
    """
    with localcontext() as ctx:
        ctx.prec = 28
        states = prepare_observed_states(features, assumptions, funding_order=funding_order)
        curves = validate_path_config(path_config, assumptions)
        mappings = {m['id']: m for m in assumptions['profession_mapping']}
        budgets, result = {}, []  # per-invocation, per-household/origin; never global
        for record, state in zip(features['records'], states):
            context = state.context
            mapping = mappings[record['income']['profession_id']]
            points = curves[mapping['curve_id']]
            _shape(points, context.age_on(context.period(60).end))
            salary = NetSalary(context, monthly_net_salary(record['income']), tuple(points))
            schedule = _payments(state)
            key = (record['household_id'], context.origin)
            if key not in budgets:
                budgets[key] = tuple(household_budget(record['household'],
                    path_config['cost_of_living']['parameters'], context.period(n))
                    for n in range(1, 61))
            months = []
            share = decimal(record['household']['expenditure_share'])
            for n, budget in enumerate(budgets[key], 1):
                period = context.period(n)
                due = tuple(p for p in schedule if period.start < p.date <= period.end)
                months.append(MonthlyCash(period, record['dependants_today'],
                    (salary.receipt(period),), due, budget, budget.after_housing_eur * share))
            result.append(HouseholdPath(context,
                OpeningSnapshot(context.origin, state, record['dependants_today']), tuple(months),
                record['income']['profession_id'], mapping['curve_id'], mapping['source']['source_date'],
                assumptions['net_income_scenario']['policy'], snapshot_hash(path_config),
                snapshot_hash(assumptions)))
        return tuple(result)


def load_household_paths(features_path, assumptions_path, path_config_path, *, funding_order='lender_first'):
    return build_household_paths(load_json(features_path), load_json(assumptions_path),
                                load_json(path_config_path), funding_order=funding_order)
