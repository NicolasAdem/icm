"""B3 independent finite-clock/net-pay/household regressions; fabricated inputs only."""
import copy
from datetime import date
from decimal import Decimal as D
import hashlib
import importlib
import json
import math
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend/data/back-test'))
FIX = ROOT / 'tests/fixtures/stage3'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def inputs():
    features = json.loads((FIX / 'features.valid.json').read_text())
    assumptions = json.loads((FIX / 'assumptions.synthetic.json').read_text())
    config = json.loads((FIX / 'path_config.synthetic.json').read_text())
    seal(assumptions, config)
    return features, assumptions, config


def seal(assumptions, config):
    assumptions['profession_mapping'][0]['source']['sha256'] = digest(
        config['profession_curves'][0]['anchor_points'])
    assumptions['cost_of_living']['source']['sha256'] = digest(
        config['cost_of_living']['parameters'])


@pytest.fixture
def api():
    assert (ROOT / 'backend/data/back-test/stage3/household_path.py').is_file(), (
        'B3 is missing: explicit-origin, observed-net, 60-period household path required')
    return importlib.import_module('stage3.household_path')


def at_origin(record, origin):
    record['origination_date'] = origin
    record['source']['as_of_date'] = origin
    for block in [record['income'], record['household'], *record['opening_balances'],
                  *record['existing_obligations']]:
        block['source_date'] = origin
    # Test calendar is deliberately independent of the production helper.
    from dateutil.relativedelta import relativedelta
    first = str(date.fromisoformat(origin) + relativedelta(months=1))
    for loan in [record['loan'], *record['existing_obligations']]:
        loan['first_payment_date'] = first


def sole():
    f, a, c = inputs()
    f['records'] = f['records'][:1]
    return f, a, c


def test_interleaved_origins_reverse_order_and_clock_independence(api, monkeypatch):
    from model.utils import Utils
    def forbidden(*args, **kwargs):
        pytest.fail('Stage 3 read or changed a process-wide clock')
    monkeypatch.setattr(Utils, 'get_date_of_today', forbidden)
    monkeypatch.setenv('ICM_TODAY_OVERRIDE', '2099-12-31')
    f, a, c = inputs()
    at_origin(f['records'][0], '2019-01-31')
    f['records'][0]['date_of_birth'] = '1980-01-31'
    for r in f['records'][1:]:
        at_origin(r, '2016-02-29')
        r['date_of_birth'] = '1980-02-29'
    for r in f['records']:
        r['income']['annual_extra_net_eur'] = 0
    c['profession_curves'][0]['anchor_points'] = [
        {'age_years': 20, 'shape_value': 20}, {'age_years': 70, 'shape_value': 70}]
    seal(a, c)
    f['records'] = [f['records'][1], f['records'][0], f['records'][2]]
    before = copy.deepcopy((f, a, c))
    paths = api.build_household_paths(f, a, c)
    f['records'].reverse()
    reversed_paths = api.build_household_paths(f, a, c)
    assert {p.opening.state.client_id: p for p in paths} == {
        p.opening.state.client_id: p for p in reversed_paths}
    f['records'].reverse()
    assert (f, a, c) == before
    by_id = {p.opening.state.client_id: p for p in paths}
    for cid, origin, first, last in [
        ('SYN-P1', '2019-01-31', '2019-02-28', '2024-01-31'),
        ('SYN-P2', '2016-02-29', '2016-03-29', '2021-02-28'),
    ]:
        p = by_id[cid]
        assert str(p.context.origin) == str(p.opening.date) == origin
        assert p.opening.state.context == p.context
        assert str(p.months[0].period.end) == first
        assert str(p.months[-1].period.end) == last
    assert by_id['SYN-P1'].months[12].income_eur == D(3000) * D(40) / D(39)
    assert by_id['SYN-P2'].months[12].income_eur == D(3000) * D(37) / D(36)
    # Interleave independent invocations too; no global origin is retained.
    assert api.build_household_paths(*sole())[0].context.origin == date(2016, 1, 15)
    assert api.build_household_paths(f, a, c) == paths


def test_opening_is_nontransactional_and_sixty_receipts(api):
    f, a, c = sole()
    p, = api.build_household_paths(f, a, c)
    assert p.opening.receipts == p.opening.payments == ()
    assert p.opening.household_expenditure_eur == 0
    assert p.opening.state.products[0].balance_eur == 20000  # B2 own funds only
    assert [m.period.number for m in p.months] == list(range(1, 61))
    assert sum(len(m.receipts) for m in p.months) == 60
    payments = [x for m in p.months for x in m.payments if x.product_id == 'SYN-L1']
    assert len(payments) == 60
    assert [x.number for x in payments] == list(range(1, 61))
    assert sum(x.date == date(2016, 2, 15) for x in payments) == 1
    assert all(x.date > p.context.origin for x in payments)
    assert all(m.period.start < r.date <= m.period.end for m in p.months for r in m.receipts)


@pytest.mark.parametrize('term,first,count', [(1, '2016-02-15', 1),
    (12, '2016-02-15', 12), (300, '2016-03-15', 59)])
def test_contract_payment_dates_and_existing_debt_service(api, term, first, count):
    f, a, c = sole()
    f['records'][0]['loan'].update(original_term_months=term, first_payment_date=first)
    p, = api.build_household_paths(f, a, c)
    mortgage = [x for m in p.months for x in m.payments if x.product_id == 'SYN-L1']
    debt = [x for m in p.months for x in m.payments if x.product_id == 'SYN-D1']
    assert len(mortgage) == count
    assert mortgage[0].date.isoformat() == first
    assert len(debt) == 24
    assert sum(x.amount_eur for x in debt) == 2400
    assert all(x.amount_eur == 900 for x in mortgage)
    assert p.months[0].scheduled_surplus_eur == (
        p.months[0].income_eur - p.months[0].household_expenditure_eur -
        sum(x.amount_eur for x in p.months[0].payments))


def test_month_end_payment_does_not_drift_after_february(api):
    f, a, c = sole()
    at_origin(f['records'][0], '2016-01-31')
    p, = api.build_household_paths(f, a, c)
    assert [next(x.date.isoformat() for x in m.payments if x.product_id == 'SYN-L1')
            for m in p.months[:3]] == ['2016-02-29', '2016-03-31', '2016-04-30']


def test_net_salary_no_tax_allowance_or_fraction_duplication(api, monkeypatch):
    from engines.tax import tax_engine_be
    from model.model_io import Input
    from backend.simulators.simulator import Simulator
    def forbidden(*args, **kwargs):
        pytest.fail('observed net salary entered legacy tax/Acquired machinery')
    monkeypatch.setattr(tax_engine_be, 'compute_net_monthly', forbidden)
    monkeypatch.setattr(Simulator, 'get_acquired', forbidden)
    monkeypatch.setattr(Input, 'check_if_own_funds_is_somewhere_and_if_not_add_it', forbidden)
    f, a, c = sole()
    r = f['records'][0]
    r['household']['net_monthly_income_eur'] = 5000
    r['income'].update(regular_net_eur=4000, annual_extra_net_eur=1200, work_fraction=0.5)
    monthly, = api.build_household_paths(f, a, c)
    r['income'].update(regular_net_eur=48000, pay_basis='annual')
    annual, = api.build_household_paths(f, a, c)
    r['income'].update(regular_net_eur=2000 + 2000, pay_basis='monthly')
    combined, = api.build_household_paths(f, a, c)
    assert monthly.months == annual.months == combined.months
    assert all(m.income_eur == 4100 for m in monthly.months)
    assert sum(m.income_eur for m in monthly.months) == 246000


def test_declared_net_shape_anchored_at_origin_without_tax(api):
    f, a, c = sole()
    r = f['records'][0]
    r['date_of_birth'] = '1980-01-15'
    r['income'].update(regular_net_eur=3000, annual_extra_net_eur=0)
    c['profession_curves'][0]['anchor_points'] = [
        {'age_years': 25, 'shape_value': 25}, {'age_years': 65, 'shape_value': 65}]
    seal(a, c)
    p, = api.build_household_paths(f, a, c)
    assert p.months[0].income_eur == 3000
    assert p.months[12].income_eur == D(3000) * D(37) / D(36)
    assert p.months[48].income_eur == D(3000) * D(40) / D(36)
    assert p.income_policy == 'frozen_profession_shape_as_net'
    assert p.profession_id == 'SYN-SALARIED'
    assert p.curve_id == 'SYN-NET-SHAPE'
    assert p.curve_source_date == '2026-10-10'  # declared retrospective scenario


def test_household_budget_once_shared_with_explicit_unequal_shares(api, monkeypatch):
    f, a, c = inputs()
    f['records'] = f['records'][1:]
    calls = []
    original = api.household_budget
    def count(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)
    monkeypatch.setattr(api, 'household_budget', count)
    p, q = api.build_household_paths(f, a, c)
    assert len(calls) == 60
    # Independent float exponential equation, using the unchanged frozen BE shape.
    gross_budget = 6200 * (1 - .67 * (1 - math.exp(-.000175 * (6200 - 1840))))
    after_budget = gross_budget - 800 + 200
    for x, y in zip(p.months, q.months):
        assert x.household_budget is y.household_budget
        assert float(x.household_budget.before_housing_eur) == pytest.approx(gross_budget)
        assert x.household_budget.rent_removed_eur == 800
        assert x.household_budget.owner_costs_eur == 200
        assert float(x.household_expenditure_eur) == pytest.approx(after_budget * .6)
        assert float(y.household_expenditure_eur) == pytest.approx(after_budget * .4)
        assert x.household_expenditure_eur + y.household_expenditure_eur == x.household_budget.after_housing_eur
        assert sum(t.amount_eur for t in x.payments + y.payments) == 900


def test_origin_dependants_and_full_household_floor(api):
    f, a, c = sole()
    r = f['records'][0]
    r['dependants_today'] = 2
    r['income'].update(regular_net_eur=500, annual_extra_net_eur=0)
    r['household'].update(net_monthly_income_eur=1000, adults=2, dependants_today=2)
    p, = api.build_household_paths(f, a, c)
    assert p.opening.dependants == 2
    assert all(m.dependants == 2 for m in p.months)
    assert p.months[0].household_budget.before_housing_eur == 1450 + 3 * 450
    assert float(p.months[12].household_budget.before_housing_eur) == pytest.approx(2800 * 1.02)
    assert p.months[0].household_expenditure_eur == 2200


@pytest.mark.parametrize('change', [
    lambda r: r['household'].update(net_monthly_income_eur=6000),
    lambda r: r['household'].update(expenditure_share=.7),
    lambda r: r['household'].update(expenditure_share=.5),
    lambda r: r['household'].update(rent_before_eur=801),
    lambda r: r.update(dependants_today=1),
    lambda r: r['household'].update(adults=1),
])
def test_intake_rejects_conflicting_or_overallocated_households(change):
    # Fails directly on the current B1/B2 validator, independently of new API.
    validator = importlib.import_module('stage3.validate')
    f = json.loads((FIX / 'features.valid.json').read_text())
    a = json.loads((FIX / 'assumptions.synthetic.json').read_text())
    change(f['records'][1])
    with pytest.raises(validator.ContractError, match='E_HOUSEHOLD'):
        validator.validate_features(f, a)


def test_present_household_salary_cannot_exceed_observed_total(api):
    f, a, c = inputs()
    for r in f['records'][1:]:
        r['household']['net_monthly_income_eur'] = 6000
    with pytest.raises(ValueError, match='E_HOUSEHOLD'):
        api.build_household_paths(f, a, c)


def test_missing_household_members_never_receive_imputed_income_or_shares(api):
    f, a, c = inputs()
    f['records'] = f['records'][1:2]  # only one of the two adults is in this cohort
    p, = api.build_household_paths(f, a, c)
    assert p.months[0].household_expenditure_eur == p.months[0].household_budget.after_housing_eur * D('.6')
    assert p.months[0].income_eur == D(3000) + D(1000) / 12


def test_negative_scheduled_surplus_is_retained(api):
    f, a, c = sole()
    r = f['records'][0]
    r['income'].update(regular_net_eur=0, annual_extra_net_eur=0)
    r['household']['net_monthly_income_eur'] = 0
    r['opening_balances'][0]['balance_total_eur'] = 0
    r['own_funds_total_eur'] = 0
    p, = api.build_household_paths(f, a, c)
    assert len(p.months) == 60
    assert all(m.scheduled_surplus_eur < 0 for m in p.months)
    assert p.opening.state.products[0].balance_eur == 0


def test_rent_removal_cannot_exceed_origin_household_budget(api):
    f, a, c = sole()
    f['records'][0]['household']['rent_before_eur'] = 99999
    with pytest.raises(ValueError, match='E_HOUSEHOLD'):
        api.build_household_paths(f, a, c)


@pytest.mark.parametrize('first', ['2016-01-15', '2015-12-15'])
def test_month_zero_or_past_contractual_payment_is_rejected(api, first):
    f, a, c = sole()
    f['records'][0]['loan']['first_payment_date'] = first
    with pytest.raises(ValueError, match='E_VALUE'):
        api.build_household_paths(f, a, c)


def test_no_origination_dependent_mutable_process_state(api):
    from concurrent.futures import ThreadPoolExecutor
    f, a, c = sole()
    other = copy.deepcopy(f)
    at_origin(other['records'][0], '2019-07-31')
    expected = [api.build_household_paths(f, a, c), api.build_household_paths(other, a, c)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda doc: api.build_household_paths(doc, a, c), [f, other] * 5))
    assert results == expected * 5


def test_file_api_uses_explicit_snapshot_and_context(api):
    result = api.load_household_paths(FIX / 'features.valid.json',
        FIX / 'path_assumptions.synthetic.json', FIX / 'path_config.synthetic.json')
    assert len(result) == 3
    assert all(len(p.months) == 60 for p in result)
    assert all(p.context.origin == date(2016, 1, 15) for p in result)


@pytest.mark.parametrize('key,value,code', [
    ('planned_retirement_within_60_months', True, 'E_RETIREMENT'),
    ('dependant_events', [{'age': 20, 'count': 3}], 'C_UNKNOWN'),
    ('dependant_events', [{'date': '2017-01-01', 'count': 3}], 'C_UNKNOWN'),
    ('actual_default_date', '2017-01-01', 'C_UNKNOWN'),
    ('future_income', 9000, 'C_UNKNOWN'),
    ('outcomes', {'realised_revenue_60m': 1}, 'C_UNKNOWN'),
])
def test_no_past_replay_future_actual_or_retirement_route(api, key, value, code):
    f, a, c = sole()
    f['records'][0][key] = value
    with pytest.raises(ValueError, match=code):
        api.build_household_paths(f, a, c)


@pytest.mark.parametrize('block,key,value,code', [
    ('income', 'type', 'pension', 'E_INCOME'),
    ('income', 'type', 'OtherIncome', 'E_INCOME'),
    ('income', 'type', 'gross_salary', 'E_INCOME'),
    ('income', 'profession_id', 'Employee Private Sector (aggregate)', 'E_PROFESSION'),
    ('loan', 'purpose', 'refinance', 'E_PURPOSE'),
    ('loan', 'occupancy', 'buy_to_let', 'E_OCCUPANCY'),
    ('loan', 'mover_transaction', True, 'E_MOVER'),
    ('existing_obligations', 'rate_type', 'variable', 'E_OBLIGATION_TYPE'),
    ('existing_obligations', 'repayment_type', 'revolving', 'E_OBLIGATION_TYPE'),
])
def test_unsupported_intake_never_reaches_path(api, block, key, value, code):
    f, a, c = sole()
    target = f['records'][0][block]
    (target[0] if isinstance(target, list) else target)[key] = value
    with pytest.raises(ValueError, match=code):
        api.build_household_paths(f, a, c)


@pytest.mark.parametrize('defect', ['missing', 'unknown_curve', 'unsealed_curve',
    'unsealed_col', 'duplicate_curve', 'bad_ages', 'uncovered_age', 'missing_coefficient'])
def test_frozen_path_configuration_fails_closed(api, defect):
    f, a, c = sole()
    if defect == 'missing':
        c = None
    elif defect == 'unknown_curve':
        c['profession_curves'][0]['id'] = 'UNKNOWN'
    elif defect == 'unsealed_curve':
        c['profession_curves'][0]['anchor_points'][1]['shape_value'] = 2
    elif defect == 'unsealed_col':
        c['cost_of_living']['parameters']['CostToLiveIncomeReference'] = 1
    elif defect == 'duplicate_curve':
        c['profession_curves'].append(copy.deepcopy(c['profession_curves'][0]))
    elif defect == 'bad_ages':
        c['profession_curves'][0]['anchor_points'][1]['age_years'] = 20
        seal(a, c)
    elif defect == 'uncovered_age':
        c['profession_curves'][0]['anchor_points'][1]['age_years'] = 36
        seal(a, c)
    else:
        del c['cost_of_living']['parameters']['CostToLiveInMonthMinimum']
    with pytest.raises(ValueError, match='C_CONFIG'):
        api.build_household_paths(f, a, c)


def test_empty_shipped_config_and_snapshot_values(api):
    f, a, _ = sole()
    config = json.loads((ROOT / 'config/stage3/path_config.json').read_text())
    with pytest.raises(ValueError, match='C_CONFIG'):
        api.build_household_paths(f, a, config)
    be = json.loads((ROOT / 'config/countries/be.json').read_text())
    _, _, c = inputs()
    assert all(be[key] == value for key, value in c['cost_of_living']['parameters'].items())


@pytest.mark.parametrize('origin', ['2016-01-31', '2019-02-28'])
def test_dated_finite_path_golden(api, origin):
    f, a, c = sole()
    r = f['records'][0]
    at_origin(r, origin)
    r['income'].update(regular_net_eur=2000, annual_extra_net_eur=1200)
    r['household']['net_monthly_income_eur'] = 2100
    p, = api.build_household_paths(f, a, c)
    actual = {
        'origin': str(p.opening.date),
        'opening_assets_eur': str(p.opening.state.products[0].balance_eur),
        'opening_receipts': len(p.opening.receipts), 'opening_payments': len(p.opening.payments),
        'months': [{'month': m.period.number, 'start': str(m.period.start), 'end': str(m.period.end),
                    'net_income_eur': format(m.income_eur, '.2f'),
                    'spending_eur': format(m.household_expenditure_eur, '.6f'),
                    'payments_eur': format(sum(x.amount_eur for x in m.payments), '.2f'),
                    'surplus_eur': format(m.scheduled_surplus_eur, '.6f')}
                   for m in p.months]}
    expected = json.loads((FIX / ('path.' + origin + '.golden.json')).read_text())
    assert actual == expected
