"""B5 revenue contract tests. Every input is fabricated; no partner files."""
import copy
from dataclasses import replace
from datetime import date
from decimal import Decimal as D
import importlib
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend/data/back-test'))
FIX = ROOT / 'tests/fixtures/stage3'
MORTGAGE = 'mortgage_net_interest_after_ftp_eur'
OTHER = 'other_lending_net_interest_after_ftp_eur'
DEPOSIT = 'deposit_margin_eur'
FEES = 'net_fees_commissions_eur'
COMPONENTS = (MORTGAGE, OTHER, DEPOSIT, FEES)


def read(name):
    return json.loads((FIX / name).read_text())


def inputs(sole=False):
    f = read('features.valid.json')
    if sole:
        f['records'] = f['records'][:1]
    return f, read('path_assumptions.synthetic.json'), read('path_config.synthetic.json'), dict(
        asset_rate_convention='nominal_divided_by_12', ftp_rate_convention='nominal_divided_by_12',
        overdraft_rate_convention='nominal_divided_by_12', cash_routing='lender_current_then_stable_id')


def config():
    return dict(ledger_version='1.1', ftp_mapping_version='SYN-FTP',
                allocation_version='SYN-ALLOCATION', reconciliation_tolerance_eur=0,
                source_reference='SYNTHETIC-RECONCILIATION-NOT-A-BANK-FIGURE')


@pytest.fixture
def api():
    assert (ROOT / 'backend/data/back-test/stage3/revenue.py').is_file(), (
        'B5 missing: separate After_60m and reconciled full-cohort realised revenue')
    return importlib.import_module('stage3.revenue')


def actual_fixture():
    """Independent source controls: one sole client and an unequal joint split.

    Mortgage 100/month through prepay m24; deposits 20/month all 60;
    fees 2/month, origin 100 once, and origin reversal -30 in month 30.
    Joint mortgage halves; shared deposit and monthly fee allocations 25/75.
    """
    f, a, _, _ = inputs()
    o = read('outcomes.valid.json')
    o['ledger_version'] = '1.1'
    controls = {k: o[k] for k in ('schema_version', 'data_kind', 'ledger_version',
                 'ftp_mapping_version', 'allocation_version', 'source_ledger_sha256')}
    controls['entries'] = []
    for i, r in enumerate(o['records']):
        r['origination_net_fees_eur'] = 100 if i == 0 else 50
        r['events']['prepayment_date'] = r['months'][23]['period_end_date']
        for m in r['months']:
            share = 1 if i == 0 else (.25 if i == 1 else .75)
            m.update({MORTGAGE: (100 if i == 0 else 50) if m['month'] <= 24 else 0,
                      OTHER: 0, DEPOSIT: 20*share, FEES: 2*share})
            if m['month'] == 30:
                m[FEES] -= 30 if i == 0 else 15
    for group, indexes in [('sole', [0]), ('joint', [1, 2])]:
        def entry(suffix, month, component, amount, product_type, shares, reversal=None):
            r = o['records'][indexes[0]]
            controls['entries'].append(dict(
                entry_id=group+'-'+suffix, product_id=f['records'][indexes[0]]['loan']['loan_id']
                    if product_type == 'mortgage' else group+'-deposit',
                institution_id='SYN-BANK', lender_ownership='lender', product_type=product_type,
                component=component, recognition_date=r['origination_date'] if month == 0 else
                    r['months'][month-1]['period_end_date'],
                booking_kind='origination_fee' if month == 0 else 'period_revenue',
                amount_total_eur=amount, reversal_of=reversal,
                ftp_ledger_code='not_applicable' if component == FEES else
                    'SYN-FTP-LOAN' if component in (MORTGAGE, OTHER) else 'SYN-FTP-DEPOSIT',
                allocations=[dict(relationship_id=o['records'][idx]['relationship_id'],
                    client_id=o['records'][idx]['client_id'], share=share)
                    for idx, share in zip(indexes, shares)]))
        loan_shares = [1] if group == 'sole' else [.5, .5]
        asset_shares = [1] if group == 'sole' else [.25, .75]
        entry('origin', 0, FEES, 100, 'mortgage', loan_shares)
        for m in range(1, 61):
            if m <= 24:
                entry(f'loan-{m}', m, MORTGAGE, 100, 'mortgage', loan_shares)
            entry(f'deposit-{m}', m, DEPOSIT, 20, 'deposit', asset_shares)
            entry(f'fee-{m}', m, FEES, 2, 'deposit', asset_shares)
        entry('reversal', 30, FEES, -30, 'mortgage', loan_shares, group+'-origin')
    return f, o, a, config(), controls


def test_forecast_independent_component_sums_accepted_rate_and_raw_units(api):
    f, a, pc, ac = inputs(sole=True)
    r = f['records'][0]
    r['own_funds_total_eur'] = 0
    r['existing_obligations'] = []
    r['loan'].update(original_principal_eur=1200, accepted_annual_rate=.12,
                     original_term_months=12, scheduled_payment_total_eur=106.62)
    r['opening_balances'][0].update(balance_total_eur=5000, annual_rate_decimal=.012)
    before = copy.deepcopy((f, a, pc, ac))
    result, = api.build_after_60m(f, a, pc, ac)
    from stage3.household_path import build_household_paths
    household, = build_household_paths(f, a, pc)
    loan, deposit = D(1200), D(5000)
    mortgage_sum = deposit_sum = D(0)
    for number, (cash, revenue) in enumerate(zip(household.months, result.months), 1):
        interest = loan * D('.01')
        funding = loan * D('.01') / 12
        paid = min(loan+interest, D('106.62')) if number < 12 else loan+interest
        dep_interest = deposit * D('.001')
        margin = deposit * D('.02') / 12 - dep_interest
        assert revenue.components[MORTGAGE] == pytest.approx(interest-funding, abs=D('1e-20'))
        assert revenue.components[DEPOSIT] == pytest.approx(margin, abs=D('1e-20'))
        assert revenue.components[OTHER] == 0
        assert revenue.components[FEES] == (2 if number <= 12 else 1)
        assert revenue.total_eur == sum(revenue.components.values())
        assert revenue.total_eur == sum(p.total_eur for p in revenue.products)
        mortgage_sum += interest-funding
        deposit_sum += margin
        loan = max(D(0), loan+interest-paid)
        deposit += dep_interest+cash.income_eur-cash.household_expenditure_eur-paid
    assert result.components[MORTGAGE] == pytest.approx(mortgage_sum, abs=D('1e-20'))
    assert result.components[DEPOSIT] == pytest.approx(deposit_sum, abs=D('1e-20'))
    assert result.components[FEES] == 72
    assert result.origination_net_fees_eur == 100  # existing account was not originated anew
    assert result.total_eur == sum(result.components.values()) + 100
    assert len(result.months) == 60 and result.score_name == 'After_60m'
    assert result.unit == 'raw nominal undiscounted EUR, lender-only'
    assert result.insurance_policy == 'excluded_forecast_and_actual'
    assert (f, a, pc, ac) == before
    golden = read('after_60m.golden.json')
    assert result.total_eur.quantize(D('.01')) == D(golden['forecast_total_eur'])
    assert result.components[MORTGAGE].quantize(D('.01')) == D(golden['forecast_mortgage_eur'])
    assert result.components[DEPOSIT].quantize(D('.01')) == D(golden['forecast_deposit_eur'])


def test_competitor_products_have_cash_effect_but_zero_lender_revenue(api):
    f, a, pc, ac = inputs(sole=True)
    r = f['records'][0]
    external = copy.deepcopy(r['opening_balances'][0])
    external.update(account_id='SYN-EXTERNAL-ASSET', institution_id='SYN-EXTERNAL',
                    lender_ownership='external', product_type='savings', balance_total_eur=12000,
                    annual_rate_decimal=.12, ftp_key='household_only')
    r['opening_balances'].append(external)
    from stage3.contract_accrual import build_contract_paths
    path, = build_contract_paths(f, a, pc, ac)
    result, = api.build_after_60m(f, a, pc, ac)
    for month, cash in zip(result.months, path.months):
        for pid in ('SYN-EXTERNAL-ASSET', 'SYN-D1'):
            assert next(p for p in month.products if p.product_id == pid).total_eur == 0
    assert next(p for p in path.months[0].products if p.product_id == 'SYN-EXTERNAL-ASSET').interest_eur == 120
    assert next(p for p in path.months[0].products if p.product_id == 'SYN-D1').payment_eur == 100
    assert next(p for p in path.months[59].products if p.product_id == 'SYN-EXTERNAL-ASSET').closing_balance_eur > 12000


@pytest.mark.parametrize('slot', ['loan', 'deposit', 'overdraft'])
def test_ftp_has_explicit_roles_no_legacy_fallback(api, slot):
    f, a, pc, ac = inputs(sole=True)
    if slot == 'overdraft':
        a['overdraft_terms']['ftp_key'] = 'deposit'
    else:
        a['ftp_mapping'] = [r for r in a['ftp_mapping'] if r['key'] != slot]
    with pytest.raises(ValueError, match='C_CONFIG'):
        api.build_after_60m(f, a, pc, ac)


def test_investment_growth_is_not_deposit_revenue_and_absence_has_no_fees(api):
    f, a, pc, ac = inputs(sole=True)
    r = f['records'][0]
    inv = copy.deepcopy(r['opening_balances'][0])
    inv.update(account_id='SYN-INV', product_type='investment', balance_total_eur=1000,
               annual_rate_decimal=.12, ftp_key='not_applicable', contract_end_date='2017-01-15')
    absent = copy.deepcopy(inv)
    absent.update(account_id='SYN-ABSENT', holding_status='verified_absent', balance_total_eur=0)
    r['opening_balances'] += [inv, absent]
    result, = api.build_after_60m(f, a, pc, ac)
    for m in result.months:
        row = next(p for p in m.products if p.product_id == 'SYN-INV')
        assert row.components[DEPOSIT] == 0
        assert row.total_eur == (1 if m.month <= 12 else 0)
        assert next(p for p in m.products if p.product_id == 'SYN-ABSENT').total_eur == 0


def test_negative_overdraft_score_not_clipped_or_dropped(api):
    f, a, pc, ac = inputs(sole=True)
    r = f['records'][0]
    r['own_funds_total_eur'] = 0
    r['opening_balances'][0]['balance_total_eur'] = -1200
    a['ftp_mapping'][0]['annual_rate_decimal'] = .24
    result, = api.build_after_60m(f, a, pc, ac)
    assert result.months[0].components[OTHER] == -16  # 1200 * (.08-.24)/12
    assert result.months[0].components[DEPOSIT] == 0
    assert result.total_eur < 0 and len(result.months) == 60


def test_principal_transfers_payments_and_wealth_never_enter_accumulator(api):
    from stage3.contract_accrual import build_contract_paths
    f, a, pc, ac = inputs(sole=True)
    path, = build_contract_paths(f, a, pc, ac)
    before = api.accumulate_after_60m(path, a)
    changed = replace(path, months=tuple(replace(m, products=tuple(replace(p,
        payment_eur=p.payment_eur+D('999999'), cash_transfer_eur=D('123456'),
        closing_balance_eur=D('888888')) for p in m.products)) for m in path.months))
    assert api.accumulate_after_60m(changed, a).total_eur == before.total_eur


@pytest.mark.parametrize('kind', ['missing', 'duplicate', 'wrong_date'])
def test_accumulator_refuses_incomplete_forecast_path(api, kind):
    from stage3.contract_accrual import build_contract_paths
    f, a, pc, ac = inputs(sole=True)
    path, = build_contract_paths(f, a, pc, ac)
    months = list(path.months)
    if kind == 'missing':
        months.pop()
    elif kind == 'duplicate':
        months[-1] = months[0]
    else:
        months[-1] = replace(months[-1], period=replace(months[-1].period, end=date(2020, 1, 1)))
    with pytest.raises(ValueError, match='C_COVERAGE'):
        api.accumulate_after_60m(replace(path, months=tuple(months)), a)


def test_realised_prepayment_keeps_deposits_reversals_and_joint_shares_once(api):
    args = actual_fixture()
    before = copy.deepcopy(args)
    results = api.build_realised_60m(*args)
    golden = read('after_60m.golden.json')
    assert [r.total_eur for r in results] == [D(v) for v in golden['realised_totals_eur']]
    assert results[1].total_eur + results[2].total_eur == 3790
    for r in results:
        assert r.total_eur == r.origination_net_fees_eur + sum(r.components.values())
        assert all(m.components[MORTGAGE] == 0 and m.components[DEPOSIT] > 0 for m in r.months[24:])
        assert len(r.months) == 60
        assert r.score_name == 'Realised_60m'
        assert r.insurance_policy == 'excluded_forecast_and_actual'
    assert results[0].origination_net_fees_eur == 100
    assert results[0].components[FEES] == 90  # 60*2 - 30; reversal not negated twice
    assert results[1].components[DEPOSIT] == 300
    assert results[2].components[DEPOSIT] == 900  # account allocation, not mortgage halves
    assert args == before
    args[1]['records'].reverse()
    args[4]['entries'].reverse()
    for r in args[1]['records']:
        r['months'].reverse()
    again = api.build_realised_60m(*args)
    assert [(r.client_id, r.total_eur) for r in again] == [(r.client_id, r.total_eur) for r in results]


@pytest.mark.parametrize('damage', ['missing_month', 'missing_client', 'extra_client', 'duplicate_client',
    'group', 'client', 'origin', 'component', 'principal', 'uncovered', 'early_extract'])
def test_any_outcome_failure_halts_entire_fixed_cohort(api, damage):
    f, o, a, c, controls = actual_fixture()
    r = o['records'][-1]
    if damage == 'missing_month': r['months'].pop(24)
    elif damage == 'missing_client': o['records'].pop()
    elif damage == 'extra_client':
        extra = copy.deepcopy(r); extra['relationship_id'] = 'EXTRA'; o['records'].append(extra)
    elif damage == 'duplicate_client': o['records'].append(copy.deepcopy(r))
    elif damage == 'group': r['group_id'] = 'WRONG'
    elif damage == 'client': r['client_id'] = 'WRONG'
    elif damage == 'origin': r['origination_date'] = '2016-01-16'
    elif damage == 'component': del r['months'][24][DEPOSIT]
    elif damage == 'principal': r['months'][24]['principal_eur'] = 200000
    elif damage == 'uncovered': r['months'][24]['coverage'] = 'missing'
    elif damage == 'early_extract': o['extraction_date'] = '2019-01-01'
    with pytest.raises(ValueError):
        api.build_realised_60m(f, o, a, c, controls)


@pytest.mark.parametrize('event', ['default_date', 'transfer_date'])
def test_later_adverse_events_never_drop_or_truncate_outcomes(api, event):
    args = actual_fixture()
    args[1]['records'][0]['events'][event] = '2017-01-15'
    assert api.build_realised_60m(*args)[0].total_eur == 3790


def closure_fixture():
    args = actual_fixture()
    o, controls = args[1], args[4]
    r = o['records'][0]
    r['events']['closure_date'] = '2018-01-15'
    for m in r['months'][24:]:
        m.update({key: 0 for key in COMPONENTS})
        m.update(coverage='documented_closure_zero', closure_evidence_ref='SYN-COMPLETE-CLOSURE')
    controls['entries'] = [e for e in controls['entries'] if not (
        e['entry_id'].startswith('sole-') and e['recognition_date'] > '2018-01-15')]
    return args


@pytest.mark.parametrize('damage', [None, 'missing_evidence', 'nonzero', 'closure_too_late', 'missing_month'])
def test_documented_closure_zeros_are_explicit_never_filled(api, damage):
    args = closure_fixture()
    r = args[1]['records'][0]
    if damage == 'missing_evidence': r['months'][24]['closure_evidence_ref'] = None
    elif damage == 'nonzero': r['months'][24][DEPOSIT] = 1
    elif damage == 'closure_too_late': r['events']['closure_date'] = '2018-02-01'
    elif damage == 'missing_month': r['months'].pop()
    if damage:
        with pytest.raises(ValueError, match='C_COVERAGE'):
            api.build_realised_60m(*args)
    else:
        assert api.build_realised_60m(*args)[0].total_eur == 100 + 24*122


@pytest.mark.parametrize('damage', ['duplicate_entry', 'joint_double', 'missing_share', 'wrong_person',
    'fee_twice', 'double_reversal', 'positive_reversal', 'principal', 'wrong_ftp', 'external',
    'insurance', 'unmatched_totals', 'wrong_seal', 'wrong_version', 'no_controls'])
def test_source_controls_prevent_double_counting_and_perimeter_drift(api, damage):
    f, o, a, c, controls = actual_fixture()
    e = controls['entries'][0]
    joint = next(x for x in controls['entries'] if x['entry_id'] == 'joint-origin')
    reversal = next(x for x in controls['entries'] if x['entry_id'] == 'sole-reversal')
    if damage == 'duplicate_entry': controls['entries'].append(copy.deepcopy(e))
    elif damage == 'joint_double':
        for x in joint['allocations']: x['share'] = 1
    elif damage == 'missing_share': joint['allocations'].pop()
    elif damage == 'wrong_person': e['allocations'][0]['client_id'] = 'WRONG'
    elif damage == 'fee_twice':
        duplicate = copy.deepcopy(e); duplicate['entry_id'] += '-again'; controls['entries'].append(duplicate)
    elif damage == 'double_reversal': controls['entries'].append(copy.deepcopy(reversal))
    elif damage == 'positive_reversal': reversal['amount_total_eur'] = 30
    elif damage == 'principal': e['component'] = 'principal_eur'
    elif damage == 'wrong_ftp': controls['entries'][1]['ftp_ledger_code'] = 'SYN-FTP-DEPOSIT'
    elif damage == 'external': e.update(institution_id='SYN-EXTERNAL', lender_ownership='external')
    elif damage == 'insurance': e['product_type'] = 'insurance'
    elif damage == 'unmatched_totals': o['records'][0]['months'][0][DEPOSIT] += 1
    elif damage == 'wrong_seal': controls['source_ledger_sha256'] = 'c'*64
    elif damage == 'wrong_version': o['ftp_mapping_version'] = 'WRONG'
    elif damage == 'no_controls': controls = None
    with pytest.raises(ValueError):
        api.build_realised_60m(f, o, a, c, controls)


@pytest.mark.parametrize('slot', list(config()))
def test_required_bank_reconciliation_slots_cannot_default(api, slot):
    args = list(actual_fixture())
    args[3][slot] = None
    with pytest.raises(ValueError, match='C_CONFIG'):
        api.build_realised_60m(*args)


def test_empty_shipped_bank_config_cannot_run(api):
    args = list(actual_fixture())
    args[3] = json.loads((ROOT/'config/stage3/revenue_config.json').read_text())
    with pytest.raises(ValueError, match='C_CONFIG'):
        api.build_realised_60m(*args)


def test_existing_lender_debt_fees_require_sourced_mapping_and_count_until_payoff(api):
    f, a, pc, ac = inputs(sole=True)
    debt = f['records'][0]['existing_obligations'][0]
    debt.update(institution_id='SYN-BANK', lender_ownership='lender', ftp_key='loan')
    with pytest.raises(ValueError, match='C_CONFIG'):
        api.build_after_60m(f, a, pc, ac)
    fee_config = {'source_reference': 'SYN-EXISTING-DEBT-FEES', 'schedules': [
        {'obligation_id': 'SYN-D1', 'fee_schedule_id': 'observed'}]}
    result, = api.build_after_60m(f, a, pc, ac, existing_debt_fee_config=fee_config)
    # Independently pay this small debt until it closes before its maximum term.
    balance = D(2000)
    for m in result.months:
        active = balance > 0
        row = next(p for p in m.products if p.product_id == 'SYN-D1')
        assert row.components[FEES] == (1 if active else 0)
        assert row.components[OTHER] == pytest.approx(balance*D('.01')/12, abs=D('1e-20'))
        balance = max(D(0), balance*(1+D('.02')/12)-100)
    assert result.origination_net_fees_eur == 100  # no re-origination of existing debt


def test_monthly_source_entry_cannot_repeat_origin_fee_under_new_id(api):
    args = actual_fixture()
    entry = copy.deepcopy(args[4]['entries'][0])
    entry.update(entry_id='new-id-same-origin-charge', recognition_date='2016-02-15')
    args[4]['entries'].append(entry)
    args[1]['records'][0]['months'][0][FEES] += 100
    with pytest.raises(ValueError, match='C_RECONCILIATION'):
        api.build_realised_60m(*args)


def test_actual_postclosure_reversal_is_observed_not_fabricated_zero(api):
    args = closure_fixture()
    reversal = copy.deepcopy(next(e for e in actual_fixture()[4]['entries'] if e['entry_id'] == 'sole-reversal'))
    args[4]['entries'].append(reversal)
    m = args[1]['records'][0]['months'][29]
    m.update(coverage='observed', closure_evidence_ref=None)
    m[FEES] = -30
    assert api.build_realised_60m(*args)[0].total_eur == 100 + 24*122 - 30


def test_external_coowner_share_is_never_reassigned_to_eligible_borrower(api):
    args = actual_fixture()
    # A co-holder outside the cohort is still in source allocation controls.
    for e in args[4]['entries']:
        if e['entry_id'].startswith('sole-') and e['component'] == DEPOSIT:
            e['allocations'][0]['share'] = .25
            e['allocations'].append({'relationship_id': 'SYN-OUTSIDE-R',
                'client_id': 'SYN-OUTSIDE-P', 'share': .75})
    for m in args[1]['records'][0]['months']:
        m[DEPOSIT] = 5
    assert api.build_realised_60m(*args)[0].components[DEPOSIT] == 300


def test_actual_ftp_uses_bank_postings_not_forecast_scenario_rates(api):
    args = actual_fixture()
    for row in args[2]['ftp_mapping']:
        row['annual_rate_decimal'] = .93
    assert api.build_realised_60m(*args)[0].total_eur == 3790


@pytest.mark.parametrize('bad', [None, {}, {'source_reference': None, 'schedules': None},
    {'source_reference': 'SYN', 'schedules': []},
    {'source_reference': 'SYN', 'schedules': [{'obligation_id': 'SYN-D1', 'fee_schedule_id': 'UNKNOWN'}]},
    {'source_reference': 'SYN', 'schedules': [{'obligation_id': 'WRONG', 'fee_schedule_id': 'observed'}]}])
def test_existing_debt_fee_configuration_fails_closed(api, bad):
    f, a, pc, ac = inputs(sole=True)
    f['records'][0]['existing_obligations'][0].update(
        institution_id='SYN-BANK', lender_ownership='lender', ftp_key='loan')
    with pytest.raises(ValueError, match='C_CONFIG'):
        api.build_after_60m(f, a, pc, ac, existing_debt_fee_config=bad)


def test_term_deposits_rejected_before_drainage_with_origin_count():
    from stage3.observed_state import prepare_observed_states
    from stage3.validate import ContractError
    f, a, _, _ = inputs()
    for r in f['records'][:2]:
        r['opening_balances'][0]['product_type'] = 'term_deposit'
    with pytest.raises(ContractError, match='E_TERM_DEPOSIT') as error:
        prepare_observed_states(f, a)
    assert error.value.exclusion_counts == {'E_TERM_DEPOSIT': 2}
    register = json.loads((ROOT/'config/stage3/eligibility.json').read_text())
    reason = next(r for r in register['rules'] if r['code'] == 'E_TERM_DEPOSIT')
    assert reason['decision_time'] == 'origination'
    assert reason['origin_fields'] == ['opening_balances[].product_type']


def test_insurance_exclusion_is_explicit_in_ledger_contract():
    ledger = json.loads((ROOT/'config/stage3/ledger.json').read_text())
    assert 'insurance fees and commissions (forecast and actual)' in ledger['excluded']
