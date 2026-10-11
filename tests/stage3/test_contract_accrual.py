"""B4 mechanical regressions. All monetary examples are fabricated."""
import copy
from decimal import Decimal as D
import importlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace as NS

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend/data/back-test'))
from backend.simulators.simulator_product import SimulatorProduct
from backend.simulators.simulator_finances_of_person import SimulatorFinancesOfPerson
from backend.model.utils import Utils

LIFE = NS(has_retired=lambda: False, has_died=lambda: False,
          has_retired_for_how_many_years=lambda: -1, age_in_years=40)


def asset(name='Primary Savings Account', balance=1000, rate=.001, growth=.001, cap=99999):
    p = SimulatorProduct()
    p.initialize_asset(name, balance, .002, 1, 0, rate, growth, cap, '')
    return p


def engine(products, income=0, spending=0):
    f = SimulatorFinancesOfPerson()
    f.product_list = products
    f.cost_to_live = NS(amount=spending, move_to_next_month=lambda *a: None)
    f._counterfactual_rent_offset = 0
    f.calculate_income_professional = lambda: income
    f.calculate_income_other = lambda: 0
    f.calculate_group_insurance_employer = lambda *a: 0
    return f


def tick(f, n=1):
    params = NS(search_profile=lambda *a: NS(fraction_current=1, fraction_savings=0,
                                           fraction_investment=0))
    f.move_to_next_month(n, 'SumOfPotentialProfit', LIFE, False, params)


@pytest.mark.parametrize('cap,event', [(0, ''), (1, ''), (99999, 'RETIREMENT'), (99999, 'DEATH')])
def test_growth_cap_preserves_every_funded_contribution(cap, event):
    p = asset(cap=cap)
    p.if_asset_maximum_growth_event = event
    life = NS(has_retired=lambda: True, has_died=lambda: True)
    expected = 1000
    for n in range(1, 13):
        growth = round(expected * .001, 2) if n <= cap and not event else 0
        expected += growth + 455.53
        p.move_to_next_month_asset(life, 455.53, False)
        assert p.balance == pytest.approx(expected, abs=1e-8)


@pytest.mark.parametrize('months', [1, 12, 60])
def test_independent_legacy_loan_schedule_final_interest(months):
    p = SimulatorProduct()
    p.initialize_liability('Primary Credit', -1200, .001, 0, 0, 'DEGRESSIVE', .01, months)
    f = engine([p])
    for n in range(1, months + 1):
        opening = 1200 - (n - 1) * 1200 / months
        paid = p.move_to_next_month_liability(LIFE)
        assert paid.cost_of_interest == pytest.approx(round(opening * .01, 2))
        expected = round(round(opening * .01, 2) - opening * .001, 2)
        assert f._calculate_present_value(0, n, 'SumOfPotentialProfit') == pytest.approx(expected)
    assert p.balance == pytest.approx(0, abs=.001)
    assert paid.cost_of_interest > 0


@pytest.mark.parametrize('explicit_rate', [None, .10])
def test_explicit_current_retains_dual_terms(explicit_rate):
    pp = NS(rate_per_year=0, growth_per_year=0, maximum_growth_time=99999,
            maximum_growth_event='', transfer_rate_per_year=.02, fee_per_year=0)
    params = NS(search_product_at_primary_using_name=lambda n: pp,
                search_product_elsewhere_using_name=lambda n: pp)
    inp = NS(country='ZZ', product_at_primary_list=[NS(name='Primary Current Account',
        balance=-1000, number_of_holders=1, asset_rate_per_year=0,
        liability_type=None, liability_rate_per_year=explicit_rate,
        liability_remaining_maturity_in_months=None)])
    f = SimulatorFinancesOfPerson()
    f.current_account_liability_rate_per_year = .07
    f._initialize_products_dummy(params, None, inp)
    f._initialize_products_at_primary(inp, params)
    p = next(p for p in f.product_list if p.name == 'Primary Current Account')
    expected = (1 + (explicit_rate if explicit_rate is not None else .07)) ** (1/12) - 1
    assert p.if_liability_type == 'PERPETUAL'
    assert p.if_liability_rate_per_month == pytest.approx(expected)
    assert p.move_to_next_month_liability(LIFE).cost_of_interest == pytest.approx(round(1000*expected, 2))


def test_deposit_overdraft_deposit_accrues_once_on_opening_state():
    p = asset('Primary Current Account', 100, .001, 0)
    p.if_liability_type = 'PERPETUAL'
    p.if_liability_rate_per_month = .01
    p.if_liability_remaining_maturity_in_months = 99999
    f = engine([p], spending=150)
    tick(f)
    assert p.balance == -50
    assert f.cost_of_interest == 0
    assert f.score == pytest.approx(1.10)  # opening deposit margin + one fee
    f.calculate_income_professional = lambda: 200
    tick(f, 2)
    assert f.cost_of_interest == .50
    assert f.score == pytest.approx(2.50)  # opening overdraft .50-.10 + one fee
    assert p.balance == pytest.approx(-.50)
    f.cost_to_live.amount = 0
    tick(f, 3)
    assert p.balance > 0
    assert f.cost_of_interest == .01


@pytest.mark.parametrize('reverse', [False, True])
@pytest.mark.parametrize('field', ['if_asset_rate_per_month', 'if_asset_growth_per_month',
    'transfer_rate_per_month', 'fee_per_month', 'if_asset_maximum_growth_time_in_months'])
def test_incompatible_observed_merge_rejected_atomically(reverse, field):
    a, b = asset(balance=10000), asset(balance=30000)
    a.is_client_provided = b.is_client_provided = True
    setattr(b, field, getattr(b, field) + 1)
    f = engine([a, b] if not reverse else [b, a])
    before = copy.deepcopy([p.__dict__ for p in f.product_list])
    with pytest.raises(ValueError, match='incompatible'):
        f._merge_products()
    assert [p.__dict__ for p in f.product_list] == before


@pytest.mark.parametrize('term', [1, 12, 60, 120, 180, 240, 300])
def test_mortgage_life_actual_term_and_exact_fee_count(term):
    from model.model_io import Input
    raw = {'Country':'BE', 'ProductAtPrimaryList':[{'Name':'Primary Credit',
           'Balance':-1200, 'NumberOfHolders':1, 'LiabilityType':'Constant',
           'LiabilityRatePerYear':.03, 'LiabilityRemainingMaturityInMonths':term}]}
    inp = Input.from_dict(raw)
    params = Utils().retrieve_parameters(str(ROOT/'config/parameters.json'))
    f = SimulatorFinancesOfPerson()
    f._initialize_products_at_primary(inp, params)
    p = next(p for p in f.product_list if p.name == 'Mortgage Life Insurance')
    assert p.if_asset_maximum_growth_time_in_months == term
    f.product_list = [p]
    assert f._calculate_present_value(0, 0, 'SumOfPotentialProfit') == 0
    fees = []
    for n in range(1, term+3):
        p.move_to_next_month_asset(LIFE, 0, False)
        fees.append(f._calculate_present_value(0, n, 'SumOfPotentialProfit'))
    assert fees[:term] == [p.fee_per_month] * term
    assert fees[term:] == [0, 0]


@pytest.mark.parametrize('probability', [0, .4, 1])
@pytest.mark.parametrize('observed', [False, True])
def test_attach_weights_whole_contribution_once(probability, observed, monkeypatch):
    module = importlib.import_module(SimulatorFinancesOfPerson.__module__)
    monkeypatch.setattr(module, '_get_cross_sell_attach_rate', lambda *a: probability)
    monkeypatch.setattr(module, '_get_segmented_attach_rate', lambda *a: probability)
    pp = NS(rate_per_year=.012, growth_per_year=.012, maximum_growth_time=99999,
            maximum_growth_event='', transfer_rate_per_year=.024, fee_per_year=12)
    params = NS(search_product_at_primary_using_name=lambda n: pp,
                search_product_elsewhere_using_name=lambda n: pp)
    f = SimulatorFinancesOfPerson()
    inp = NS(country='BE', product_at_primary_list=[], product_elsewhere_list=[], project=None)
    f._initialize_products_dummy(params, None, inp)
    if observed:
        inp.product_at_primary_list=[NS(name='Primary Savings Account', balance=1000,
            number_of_holders=1, asset_rate_per_year=.012, liability_type=None,
            liability_rate_per_year=None, liability_remaining_maturity_in_months=None)]
        f._initialize_products_at_primary(inp, params)
    p = next(p for p in f.product_list if p.name == 'Primary Savings Account')
    p.balance = 1000
    f.product_list = [p]
    weight = 1 if observed else probability
    full = 1000*((1.024)**(1/12)-(1.012)**(1/12)) + 1
    assert f._calculate_present_value(0, 1, 'SumOfPotentialProfit') == pytest.approx(round(weight*full, 2))


@pytest.fixture
def accrual():
    assert (ROOT/'backend/data/back-test/stage3/contract_accrual.py').is_file(), (
        'B4 missing: finite contract accrual and conserved closing balances')
    return importlib.import_module('stage3.contract_accrual')


def canonical():
    fix = ROOT/'tests/fixtures/stage3'
    f = json.loads((fix/'features.valid.json').read_text())
    f['records'] = f['records'][:1]
    a = json.loads((fix/'path_assumptions.synthetic.json').read_text())
    c = json.loads((fix/'path_config.synthetic.json').read_text())
    return f, a, c


def conventions():
    return dict(asset_rate_convention='nominal_divided_by_12',
        ftp_rate_convention='nominal_divided_by_12', overdraft_rate_convention='nominal_divided_by_12',
        cash_routing='lender_current_then_stable_id')


@pytest.mark.parametrize('term', [1, 12, 60])
@pytest.mark.parametrize('convention', ['nominal_divided_by_12', 'effective_annual'])
def test_independent_finite_schedule_and_conservation(accrual, term, convention):
    f,a,c = canonical()
    r=f['records'][0]
    r['own_funds_total_eur']=0
    r['existing_obligations']=[]
    r['loan'].update(original_principal_eur=1200, original_term_months=term,
        accepted_annual_rate=.12, annual_rate_convention=convention)
    rate = .01 if convention=='nominal_divided_by_12' else 1.12**(1/12)-1
    payment=1200*rate/(1-(1+rate)**(-term))
    r['loan']['scheduled_payment_total_eur']=round(payment,2)
    paths = accrual.build_contract_paths(f,a,c,conventions())
    path,=paths
    assert len(path.months)==60
    balance=1200.0
    for n, month in enumerate(path.months,1):
        loan=next(p for p in month.products if p.product_id==r['loan']['loan_id'])
        interest=balance*rate
        paid=min(balance+interest, round(payment,2)) if n<term else balance+interest
        if n>term: paid=0
        assert float(loan.opening_balance_eur)==pytest.approx(-balance,abs=1e-8)
        assert float(loan.interest_eur)==pytest.approx(interest,abs=1e-8)
        assert float(loan.ftp_eur)==pytest.approx(balance*.01/12,abs=1e-8)
        assert float(loan.payment_eur)==pytest.approx(paid,abs=1e-8)
        balance=max(0,balance+interest-paid)
        assert float(loan.closing_balance_eur)==pytest.approx(-balance,abs=1e-8)
        # Independent external-flow identity, not inferred growth from balance differences.
        assets_interest=sum(p.interest_eur for p in month.products if p.state=='deposit')
        debt_interest=sum(p.interest_eur for p in month.products if p.state in ('loan','overdraft'))
        before=sum(p.opening_balance_eur for p in month.products)
        after=sum(p.closing_balance_eur for p in month.products)
        assert float(after-before)==pytest.approx(float(month.income_eur-month.expenditure_eur+
            assets_interest-debt_interest),abs=1e-8)
    final=next(p for p in path.months[term-1].products if p.state=='loan')
    assert final.interest_eur>0


@pytest.mark.parametrize('missing', ['asset_rate_convention','ftp_rate_convention',
    'overdraft_rate_convention','cash_routing'])
def test_missing_accrual_configuration_fails_closed(accrual, missing):
    config=conventions(); del config[missing]
    with pytest.raises(ValueError, match='C_CONFIG'):
        accrual.build_contract_paths(*canonical(),config)


def test_revolving_origin_excluded_before_accrual():
    from stage3.household_path import build_household_paths
    f,a,c=canonical()
    f['records'][0]['existing_obligations'][0]['repayment_type']='revolving'
    with pytest.raises(ValueError, match='E_OBLIGATION_TYPE'):
        build_household_paths(f,a,c)


def test_legacy_revolving_pays_full_target_from_income_and_assets():
    current=asset('Primary Current Account',0,0,0)
    savings=asset(balance=2000,rate=0,growth=0)
    debt=SimulatorProduct()
    debt.initialize_liability('Primary Credit Card',-1000,0,0,0,'PERPETUAL',0,99999)
    f=engine([current,savings,debt],income=500)
    tick(f)
    assert debt.balance==0
    assert savings.balance==1500
    assert sum(p.balance for p in f.product_list)==1500


def test_observed_insurance_is_full_and_has_actual_loan_term():
    from model.model_io import Input
    inp=Input.from_dict({'Country':'BE','ProductAtPrimaryList':[
        {'Name':'Primary Credit','Balance':-1200,'NumberOfHolders':1,
         'LiabilityType':'Constant','LiabilityRatePerYear':.03,'LiabilityRemainingMaturityInMonths':12},
        {'Name':'Mortgage Life Insurance','Balance':0,'NumberOfHolders':1,'AssetRatePerYear':0}]})
    params=Utils().retrieve_parameters(str(ROOT/'config/parameters.json'))
    f=SimulatorFinancesOfPerson(); f._initialize_products_at_primary(inp,params)
    p=next(p for p in f.product_list if p.name=='Mortgage Life Insurance')
    assert p.fee_per_month==8.75
    assert p.if_asset_maximum_growth_time_in_months==12


def test_external_current_explicit_overdraft_terms_and_balance_preserved():
    from model.model_io import Input
    inp=Input.from_dict({'ProductElsewhereList':[{'Name':'Current Account','Balance':-1000,
        'NumberOfHolders':1,'AssetRatePerYear':0,'LiabilityRatePerYear':.10}]})
    params=Utils().retrieve_parameters(str(ROOT/'config/parameters.json'))
    f=engine([],spending=0)
    f._initialize_products_elsewhere(inp,params)
    p=f.product_list[0]
    assert p.if_liability_type=='PERPETUAL'
    assert p.if_liability_rate_per_month==pytest.approx(1.1**(1/12)-1)
    tick(f)
    assert p.balance < -1000
    assert f.score==0


def test_finite_sign_switches_and_no_second_interest(accrual):
    from dataclasses import replace
    from stage3.household_path import build_household_paths, Receipt
    f,a,c=canonical()
    r=f['records'][0]; r['own_funds_total_eur']=0; r['existing_obligations']=[]
    r['opening_balances'][0].update(balance_total_eur=100,annual_rate_decimal=.12)
    path,=build_household_paths(f,a,c)
    months=[]
    # Ignore mortgage instructions only in this mechanical unit fixture; its
    # principal still accrues. The current account is traced independently.
    for cash,net in zip(path.months[:3],[-151, 200, 0]):
        months.append(replace(cash,payments=(),receipts=(Receipt(cash.period.end,D(max(net,0))),),
                              household_expenditure_eur=D(max(-net,0))))
    result=accrual.accrue_path(replace(path,months=tuple(months)),a,conventions())
    balance=D(100)
    for n,(month,net) in enumerate(zip(result.months,[-151,200,0]),1):
        row=next(p for p in month.products if p.product_id=='SYN-A1')
        assert row.opening_balance_eur==balance
        if balance>=0:
            interest=balance*D('.01'); funding=balance*D('.02')/12
            assert row.state=='deposit'; balance+=interest+D(net)
        else:
            interest=-balance*D('.08')/12; funding=-balance*D('.01')/12
            assert row.state=='overdraft'; balance-=interest-D(net)
        assert row.interest_eur==pytest.approx(interest,abs=D("1e-22"))
        assert row.ftp_eur==pytest.approx(funding,abs=D("1e-22"))
        assert row.closing_balance_eur==balance


def test_finite_same_kind_mixed_rates_order_invariant(accrual):
    f,a,c=canonical(); r=f['records'][0]
    r['own_funds_total_eur']=0
    base=copy.deepcopy(r['opening_balances'][0])
    for ident,balance,rate in [('A',10000,.01),('B',30000,.04)]:
        p=copy.deepcopy(base); p.update(account_id=ident,product_type='savings',
            balance_total_eur=balance,annual_rate_decimal=rate)
        r['opening_balances'].append(p)
    result,=accrual.build_contract_paths(f,a,c,conventions())
    r['opening_balances'].reverse()
    reverse,=accrual.build_contract_paths(f,a,c,conventions())
    assert result.months==reverse.months
    by_id={p.product_id:p for p in result.months[0].products}
    assert by_id['A'].interest_eur==D(10000)*D('.01')/12
    assert by_id['B'].interest_eur==pytest.approx(D(100),abs=D('1e-22'))


def test_finite_absent_and_zero_held_openings_never_manufactured(accrual):
    f,a,c=canonical(); r=f['records'][0]
    r['own_funds_total_eur']=0
    r['opening_balances'][0]['balance_total_eur']=0
    absent=copy.deepcopy(r['opening_balances'][0]); absent.update(account_id='ABSENT',
        product_type='savings',holding_status='verified_absent')
    r['opening_balances'].append(absent)
    result,=accrual.build_contract_paths(f,a,c,conventions())
    for month in result.months:
        row=next(p for p in month.products if p.product_id=='ABSENT')
        assert row.state=='absent'
        assert row.interest_eur==row.ftp_eur==row.cash_transfer_eur==row.closing_balance_eur==0
    r['opening_balances'][0]['holding_status']='verified_absent'
    with pytest.raises(ValueError,match='C_CONFIG'):
        accrual.build_contract_paths(f,a,c,conventions())


def test_shipped_accrual_config_is_required_and_blank(accrual):
    config=json.loads((ROOT/'config/stage3/accrual_config.json').read_text())
    with pytest.raises(ValueError,match='C_CONFIG'):
        accrual.build_contract_paths(*canonical(),config)


@pytest.mark.parametrize('seed', [0, 1, 2, 20261010])
def test_sixty_month_independent_cash_identity_with_capped_allocations(seed):
    import random
    rng=random.Random(seed)
    current=asset('Primary Current Account',100,0,0,0)
    current.if_liability_type='PERPETUAL'
    current.if_liability_rate_per_month=.01
    current.if_liability_remaining_maturity_in_months=99999
    savings=asset(balance=200,rate=0,growth=0,cap=0)
    investment=asset('Primary Investment',300,0,0,0)
    loan=SimulatorProduct()
    loan.initialize_liability('Primary Credit',-1200,0,0,0,'DEGRESSIVE',.005,12)
    f=engine([current,savings,investment,loan])
    params=NS(search_profile=lambda *a:NS(fraction_current=.1,fraction_savings=.5,fraction_investment=.4))
    for n in range(1,61):
        before=sum(p.balance for p in f.product_list)
        interest=round(max(-current.balance,0)*.01,2)
        if n<=12:
            interest+=round((1200-(n-1)*100)*.005,2)
        income,spending=rng.randrange(0,600),rng.randrange(100,500)
        f.calculate_income_professional=lambda:income
        f.cost_to_live.amount=spending
        f.move_to_next_month(n,'SumOfPotentialProfit',LIFE,False,params)
        assert sum(p.balance for p in f.product_list)-before==pytest.approx(income-spending-interest,abs=.02)
        assert savings.balance>=0 and investment.balance>=0


def test_finite_negative_scheduled_path_retained_and_external_debt_serviced(accrual):
    f,a,c=canonical(); r=f['records'][0]
    r['own_funds_total_eur']=0
    r['opening_balances'][0]['balance_total_eur']=0
    r['income']['regular_net_eur']=0; r['income']['annual_extra_net_eur']=0
    result,=accrual.build_contract_paths(f,a,c,conventions())
    assert len(result.months)==60
    assert result.months[1].products[0].state=='overdraft'
    ext=[next(p for p in m.products if p.product_id=='SYN-D1') for m in result.months]
    assert ext[0].interest_eur==pytest.approx(D(2000)*D('.02')/12,abs=D('1e-22'))
    assert sum(p.payment_eur for p in ext)>2000
    assert ext[-1].closing_balance_eur==0


def test_finite_duplicate_contract_id_and_external_overdraft_fail_at_origin(accrual):
    f,a,c=canonical(); r=f['records'][0]
    r['loan']['loan_id']=r['opening_balances'][0]['account_id']
    with pytest.raises(ValueError,match='C_DUPLICATE_ID'):
        accrual.build_contract_paths(f,a,c,conventions())
    f,a,c=canonical(); r=f['records'][0]
    ext=copy.deepcopy(r['opening_balances'][0]); ext.update(account_id='EXTERNAL-OD',
        institution_id='SYN-EXTERNAL',lender_ownership='external',ftp_key='household_only',balance_total_eur=-100)
    r['opening_balances'].append(ext)
    with pytest.raises(ValueError,match='E_OBLIGATION_TYPE'):
        accrual.build_contract_paths(f,a,c,conventions())


@pytest.mark.parametrize('term', [1,12])
def test_inconsistent_amortising_payment_cannot_create_terminal_balloon(accrual, term):
    f,a,c=canonical()
    f['records'][0]['loan'].update(original_principal_eur=1200,
        original_term_months=term,scheduled_payment_total_eur=1)
    with pytest.raises(ValueError,match='E_REPAYMENT'):
        accrual.build_contract_paths(f,a,c,conventions())
