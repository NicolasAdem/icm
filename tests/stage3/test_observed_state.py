"""B2: fabricated ownership/funding cases; no client files or outcomes."""
import copy
import importlib
import json
import sys
from decimal import Decimal as D
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend/data/back-test'))
FIX = ROOT / 'tests/fixtures/stage3'


@pytest.fixture
def state_api():
    assert (ROOT / 'backend/data/back-test/stage3/observed_state.py').is_file(), (
        'B2 requires an observed-state path without Acquired or synthetic top-ups')
    return importlib.import_module('stage3.observed_state')


def inputs():
    return (json.loads((FIX / 'features.valid.json').read_text()),
            json.loads((FIX / 'assumptions.synthetic.json').read_text()))


def single(holders=1, borrowers=1, total=40000, funds=20000):
    data, assumptions = inputs()
    data['records'] = data['records'][:1]
    r = data['records'][0]
    r['existing_obligations'] = []
    r['own_funds_total_eur'] = funds
    r['own_funds_share'] = 1 / borrowers
    r['loan'].update(borrower_ids=['SYN-P1', 'SYN-P9'][:borrowers],
                     borrower_count=borrowers, client_share=1 / borrowers)
    r['opening_balances'][0].update(holder_ids=['SYN-P1', 'SYN-P8'][:holders],
                                    holder_count=holders, client_share=1 / holders,
                                    balance_total_eur=total)
    return data, assumptions


@pytest.mark.parametrize('holders,borrowers,opening,debit,closing', [
    (1, 1, 40000, 20000, 20000), (2, 2, 20000, 10000, 10000),
    (2, 1, 20000, 20000, 0), (1, 2, 40000, 10000, 30000),
])
def test_personal_funding_once(state_api, holders, borrowers, opening, debit, closing):
    data, assumptions = single(holders, borrowers)
    untouched = copy.deepcopy(data)
    state, = state_api.prepare_observed_states(data, assumptions)
    account = state.products[0]
    assert account.opening_balance_eur == opening
    assert account.balance_eur == closing
    assert state.own_funds_eur == debit
    assert sum(x.amount_eur for x in state.funding_debits) == debit
    assert state.loan_principal_eur == D(200000) / borrowers
    assert state.products[-1].scheduled_payment_eur == D(900) / borrowers
    assert data == untouched
    assert state_api.prepare_observed_states(data, assumptions) == (state,)
    with pytest.raises(ValueError, match='C_STATE'):
        state_api.prepare_observed_states((state,), assumptions)


@pytest.mark.parametrize('order,expected', [
    ('lender_first', [0, 5000, 20000]), ('external_first', [5000, 10000, 10000]),
])
def test_mixed_holders_drain_personal_balances(state_api, order, expected):
    data, assumptions = single(1, 2)
    r = data['records'][0]
    base = r['opening_balances'][0]
    base['balance_total_eur'] = 5000
    shared = copy.deepcopy(base)
    shared.update(account_id='SYN-B', product_type='savings', balance_total_eur=20000,
                  holder_ids=['SYN-P1', 'SYN-P8'], holder_count=2, client_share=0.5)
    external = copy.deepcopy(base)
    external.update(account_id='SYN-C', lender_ownership='external', institution_id='OTHER',
                    balance_total_eur=20000, ftp_key='household_only')
    r['opening_balances'] += [shared, external]
    state, = state_api.prepare_observed_states(data, assumptions, funding_order=order)
    assert [p.balance_eur for p in state.products[:-1]] == expected
    assert sum(x.amount_eur for x in state.funding_debits) == 10000


@pytest.mark.parametrize('holders,borrowers,total,funds', [
    (2, 1, 20000, 20000), (1, 2, 5000, 20000), (1, 1, -100, 1),
])
def test_insufficient_personal_funds_fail_atomically(state_api, holders, borrowers, total, funds):
    data, assumptions = single(holders, borrowers, total, funds)
    untouched = copy.deepcopy(data)
    with pytest.raises(ValueError, match='E_OWN_FUNDS_INSUFFICIENT') as exc:
        state_api.prepare_observed_states(data, assumptions)
    assert data == untouched
    assert 'SYN-P1' not in str(exc.value)


def test_zero_observed_assets_never_acquired_or_topped_up(state_api, monkeypatch):
    from model.model_io import Input
    from backend.simulators.simulator import Simulator
    def forbidden(*args, **kwargs):
        pytest.fail('Stage 3 called a legacy Acquired/top-up path')
    monkeypatch.setattr(Simulator, 'get_acquired', forbidden)
    monkeypatch.setattr(Input, 'check_if_acquired_is_somewhere_and_if_not_add_it', forbidden)
    monkeypatch.setattr(Input, 'check_if_own_funds_is_somewhere_and_if_not_add_it', forbidden)
    data, assumptions = single(total=0, funds=0)
    data['records'][0]['opening_balances'][0]['holding_status'] = 'verified_absent'
    state, = state_api.prepare_observed_states(data, assumptions)
    assert len(state.products) == 2
    assert state.products[0].balance_eur == 0
    assert state.products[0].lender_revenue(D(25)) == 0
    assert state.funding_debits == ()


def test_joint_totals_capital_and_cost_reconcile(state_api):
    data, assumptions = inputs()
    data['records'] = data['records'][1:]
    for r in data['records']:
        r['opening_balances'] = r['opening_balances'][1:]
    states = state_api.prepare_observed_states(data, assumptions)
    assert sum(s.products[0].opening_balance_eur for s in states) == 40000
    assert sum(s.products[0].balance_eur for s in states) == 20000
    assert sum(s.own_funds_eur for s in states) == 20000
    assert sum(s.loan_principal_eur for s in states) == 200000
    config = dict(capital_fraction=0.03, proportional_cost_fraction=0.002,
                  source_reference='SYNTHETIC ONLY')
    diagnostics = [s.diagnostics(config) for s in states]
    assert sum(d['capital_eur'] for d in diagnostics) == 6000
    assert sum(d['proportional_cost_eur'] for d in diagnostics) == 400
    assert all(d['capital_eur'] == 3000 for d in diagnostics)


def test_unequal_explicit_shares_not_inferred_from_counts(state_api):
    data, assumptions = inputs()
    data['records'] = data['records'][1:]
    for r, share, own in zip(data['records'], (0.7, 0.3), (0.6, 0.4)):
        r['loan']['client_share'] = share
        r['own_funds_share'] = own
        r['opening_balances'][1]['client_share'] = share
    states = state_api.prepare_observed_states(data, assumptions)
    assert [s.loan_principal_eur for s in states] == [140000, 60000]
    assert [s.own_funds_eur for s in states] == [12000, 8000]
    assert sum(s.products[1].opening_balance_eur for s in states) == 40000


@pytest.mark.parametrize('mutate', [
    lambda r: r['loan'].update(client_share=0.6),
    lambda r: r.update(own_funds_share=0.6),
    lambda r: r['opening_balances'][1].update(client_share=0.6),
    lambda r: r['opening_balances'][1].update(balance_total_eur=40001),
    lambda r: r['loan'].update(original_principal_eur=200001),
    lambda r: r.update(own_funds_total_eur=20001),
])
def test_conflicting_joint_allocations_reject(state_api, mutate):
    data, assumptions = inputs()
    mutate(data['records'][1])
    with pytest.raises(ValueError, match='E_SHARES'):
        state_api.prepare_observed_states(data, assumptions)


@pytest.mark.parametrize('field', ['capital_fraction', 'proportional_cost_fraction', 'source_reference'])
def test_diagnostics_require_bank_slots(state_api, field):
    state, = state_api.prepare_observed_states(*single())
    config = dict(capital_fraction=0.03, proportional_cost_fraction=0.002,
                  source_reference='SYNTHETIC ONLY')
    config[field] = None
    with pytest.raises(ValueError, match='C_CONFIG'):
        state.diagnostics(config)
    with pytest.raises(ValueError, match='C_CONFIG'):
        state.diagnostics(json.loads((ROOT / 'config/stage3/diagnostics.json').read_text()))


def test_external_products_keep_personal_cash_and_zero_lender_contributions(state_api):
    data, assumptions = inputs()
    data['records'] = data['records'][:1]
    data['records'][0]['own_funds_total_eur'] = 0
    account = data['records'][0]['opening_balances'][0]
    account.update(lender_ownership='external', institution_id='OTHER', ftp_key='household_only')
    state, = state_api.prepare_observed_states(data, assumptions)
    asset, debt, mortgage = state.products
    assert asset.balance_eur == 40000
    assert debt.balance_eur == -2000
    assert debt.scheduled_payment_eur == 100
    for contribution in (D(24), D(-15)):
        assert asset.lender_revenue(contribution) == debt.lender_revenue(contribution) == 0
        assert mortgage.lender_revenue(contribution) == contribution


def legacy_input(holders, borrowers):
    from model.model_io import Input
    from model.model_simple import InputProduct
    inp = Input()
    inp.project.amount_credit = 200000
    inp.project.amount_own_funds = 20000
    inp.project.number_of_credit_takers = borrowers
    p = InputProduct()
    p.name, p.balance, p.number_of_holders = 'Primary Savings Account', 40000, holders
    inp.product_at_primary_list = [p]
    return inp


@pytest.mark.parametrize('holders,borrowers', [(2, 2), (2, 1)])
def test_legacy_drain_is_in_personal_units(holders, borrowers):
    inp = legacy_input(holders, borrowers)
    before = inp._sum_assets(inp.product_at_primary_list)
    inp.remove_own_funds_and_add_liability('FirstAtPrimaryThenElseWhere')
    assert before - inp._sum_assets(inp.product_at_primary_list) == 20000 / borrowers


def test_legacy_sufficiency_uses_personal_assets():
    inp = legacy_input(2, 1)
    inp.product_at_primary_list[0].balance = 20000
    inp.check_if_own_funds_is_somewhere_and_if_not_add_it()
    # Legacy demonstration may synthesize the personal gap; Stage 3 must fail.
    assert inp._sum_assets(inp.product_elsewhere_list) == 10000


@pytest.mark.parametrize('borrowers', [2, 4])
def test_legacy_capital_and_proportional_expenses_are_personal(borrowers):
    from backend.simulators.simulator import Simulator
    inp = legacy_input(1, borrowers)
    params = SimpleNamespace(mortgage_equity_fraction=0.03,
                             mortgage_operational_expense_fraction=0.002)
    sim = Simulator()
    assert sim._get_operational_expenses(inp, params) == 400 / borrowers
    assert sim.get_return_on_equity(inp, params, SimpleNamespace(potential_score=1000)) == pytest.approx(
        (1000 - 400 / borrowers) / (6000 / borrowers))


@pytest.mark.parametrize('kind', ['asset', 'liability'])
def test_external_simulator_product_cash_flows_but_no_margin(kind):
    from backend.simulators.simulator_product import SimulatorProduct
    from backend.simulators.simulator_finances_of_person import SimulatorFinancesOfPerson
    p = SimulatorProduct()
    p.lender_ownership = 'external'
    if kind == 'asset':
        p.initialize_asset('Savings Account', 10000, 0.003, 5, 0, 0.001, 0.001, 9999, '')
        p.move_to_next_month_asset(None, 0, False)
        assert p.balance == 10010
    else:
        p.initialize_liability('Credit', -10000, 0.001, 5, 0, 'Constant', 0.003, 24)
        cost = p.move_to_next_month_liability(None)
        assert cost.cost_of_interest > 0
        assert p.balance > -10000
    finances = SimulatorFinancesOfPerson()
    finances.product_list = [p]
    assert finances._calculate_present_value(0, 0, 'SumOfPotentialProfit') == 0
    assert finances._calculate_present_value(0, 0, 'Potential') == pytest.approx(p.balance, abs=0.01)


def test_legacy_initializers_stamp_ownership():
    from model.utils import Utils
    from backend.simulators.simulator_finances_of_person import SimulatorFinancesOfPerson
    inp = legacy_input(1, 1)
    external = inp.product_at_primary_list[0].deep_copy()
    external.name = 'Savings Account'
    inp.product_elsewhere_list = [external]
    params = Utils().retrieve_parameters(str(ROOT / 'config/parameters.json'))
    finances = SimulatorFinancesOfPerson()
    finances._initialize_products_dummy(params, None, inp)
    finances._initialize_products_at_primary(inp, params)
    finances._initialize_products_elsewhere(inp, params)
    for p in finances.product_list:
        expected = 'external' if p.name in ('Savings Account', 'Group Insurance Employer') else 'lender'
        assert getattr(p, 'lender_ownership', None) == expected


def test_merge_cannot_erase_external_ownership():
    from backend.simulators.simulator_product import SimulatorProduct
    from backend.simulators.simulator_finances_of_person import SimulatorFinancesOfPerson
    finances = SimulatorFinancesOfPerson()
    for owner in ('lender', 'external'):
        p = SimulatorProduct()
        p.initialize_asset('Savings Account', 100, 0.003, 5, 0, 0.001, 0.001, 9999, '')
        p.lender_ownership = owner
        finances.product_list.append(p)
    finances._merge_products()
    assert len(finances.product_list) == 2


@pytest.mark.parametrize('collection', ['opening_balances', 'existing_obligations'])
def test_present_co_owner_cannot_omit_shared_holding(state_api, collection):
    data, assumptions = inputs()
    if collection == 'existing_obligations':
        debt = copy.deepcopy(data['records'][0]['existing_obligations'][0])
        debt.update(obligation_id='SYN-JOINT-DEBT', borrower_ids=['SYN-P2', 'SYN-P3'],
                    borrower_count=2, client_share=0.5)
        data['records'][1][collection] = [debt]
    else:
        data['records'][2][collection].pop()
    with pytest.raises(ValueError, match='E_SHARES'):
        state_api.prepare_observed_states(data, assumptions)


def test_decimal_shares_preserve_fractional_cents(state_api):
    data, assumptions = inputs()
    data['records'] = data['records'][1:]
    for r in data['records']:
        r['own_funds_total_eur'] = 0
        r['opening_balances'] = r['opening_balances'][1:]
        r['opening_balances'][0]['balance_total_eur'] = 100.01
    states = state_api.prepare_observed_states(data, assumptions)
    assert sum(s.products[0].balance_eur for s in states) == D('100.01')


def test_input_order_does_not_change_drainage(state_api):
    data, assumptions = inputs()
    expected = state_api.prepare_observed_states(data, assumptions)
    for r in data['records']:
        r['opening_balances'].reverse()
    data['records'].reverse()
    actual = state_api.prepare_observed_states(data, assumptions)
    def ledger(states):
        return {s.client_id: ({p.product_id: p.balance_eur for p in s.products}, s.funding_debits)
                for s in states}
    assert ledger(actual) == ledger(expected)


def test_empty_account_inventory_with_positive_funds_fails(state_api):
    data, assumptions = single()
    data['records'][0]['opening_balances'] = []
    with pytest.raises(ValueError, match='E_OWN_FUNDS_INSUFFICIENT'):
        state_api.prepare_observed_states(data, assumptions)


def test_b2_origin_failures_have_countable_reason_codes():
    registry = json.loads((ROOT / 'config/stage3/eligibility.json').read_text())
    by_code = {r['code']: r for r in registry['rules']}
    for code in ('E_SHARES', 'E_OWN_FUNDS_INSUFFICIENT'):
        assert code in by_code
        assert by_code[code]['decision_time'] == 'origination'
        assert by_code[code]['origin_fields']
