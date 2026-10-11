"""B7: independent synthetic statistics and decision checks; no partner data."""
import copy
import csv
from decimal import Decimal
import importlib
import json
import math
from pathlib import Path
import random
import statistics
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'backend/data/back-test'))
from stage3.validate import ContractError


@pytest.fixture(scope='module')
def api():
    assert (ROOT/'backend/data/back-test/stage3/metrics.py').exists(), (
        'B7 missing: paired holdout metrics, whole-group bootstrap and honest decision')
    return importlib.import_module('stage3.metrics')


def gates():
    schema = json.loads((ROOT/'config/stage3/report_schema.json').read_text())
    return {key: dict(passed=True, evidence_ref='synthetic-test-evidence')
            for key in schema['properties']['gates']['required']}


def rows():
    result = []
    for year in (2016, 2017):
        for group in range(4):
            for member in range(1 + group % 2):
                i = len(result)
                y = [3, 8, 6, 12, 11, 17, 4, 10, 8, 18, 15, 22][i]
                result.append(dict(relationship_id=f'r{i:02}', group_id=f'g{year}-{group}',
                    vintage=year, raw_score_eur=y + (i % 3 - 1)*2,
                    naive_score_eur=[9, 3, 7, 6, 12, 4, 8, 5, 13, 10, 15, 11][i],
                    icm_prediction_eur=y+2, naive_prediction_eur=y-3, outcome_eur=y))
    return result


def independent_rho(x, y):
    # Pairwise counts, independent of production's sorted tie-block algorithm.
    def ranks(values):
        return [sum(w < v for w in values) + (sum(w == v for w in values)+1)/2
                for v in values]
    if len(x) < 2 or len(set(x)) == 1 or len(set(y)) == 1:
        return None
    return statistics.correlation(ranks(x), ranks(y))


def percentile(values, p):
    values = sorted(v for v in values if v is not None)
    if not values:
        return None
    pos = (len(values)-1)*p
    lo = int(pos)
    return values[lo] + (pos-lo)*(values[min(lo+1,len(values)-1)]-values[lo])


@pytest.fixture(scope='module')
def result(api):
    return api.paired_cluster_bootstrap(rows(), calibration_mean_eur=10)


def test_legacy_ties_and_constant_are_fixed():
    runner = importlib.import_module('backtest_runner')
    assert runner._pearson_spearman([1,1,2], [1,2,2])[1] == pytest.approx(.5)
    assert runner._pearson_spearman([1,1,1], [1,2,3]) == (None, None)


@pytest.mark.parametrize('constant', [False, True])
def test_legacy_synthetic_correlation_never_claims_validation(tmp_path, capsys, constant):
    runner = importlib.import_module('backtest_runner')
    path = tmp_path/'fabricated.csv'
    fields = ['clv_score_delta','clv_score_before','clv_score_after','realised_revenue_5yr']
    with path.open('w', newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for i in range(1,8):
            w.writerow(dict(zip(fields, [1 if constant else i, i, i*2, i*100])))
    summary = runner.run_correlation(path)
    assert summary['validation_status'] == 'DESCRIPTIVE_ONLY'
    runner.print_correlation_report(summary)
    output=capsys.readouterr().out
    assert 'VALIDATED' not in output and 'PROMISING' not in output
    assert 'Pearson r >' not in output
    if constant:
        assert summary['spearman_r'] is None and summary['r_squared'] is None
        assert 'undefined' in output


def test_midranks_tie_fixture_and_permutation(api):
    assert api.average_ranks([3,1,1,2,3]) == [4.5,1.5,1.5,3,4.5]
    assert api.spearman([1,1,2], [1,2,2]) == pytest.approx(.5)
    assert api.spearman([2,1,1], [2,2,1]) == pytest.approx(.5)
    assert api.spearman(['1.00000000000000000001','1.00000000000000000002'], [1,2]) == pytest.approx(1)


@pytest.mark.parametrize('x,y', [([],[]),([1],[2]),([1,1,1],[1,2,3]),
    ([1,2,3],[2,2,2]),([0,0],[0,0])])
def test_constants_short_and_empty_are_null(api,x,y):
    assert api.spearman(x,y) is None
    assert api.pearson(x,y) is None


@pytest.mark.parametrize('x,y', [([1,2],[1]),([1,float('nan')],[1,2]),
    ([1,float('inf')],[1,2]),([True,2],[1,2]),([1,None],[1,2])])
def test_invalid_vectors_are_rejected_never_dropped(api,x,y):
    with pytest.raises(ContractError): api.spearman(x,y)


def test_independent_paired_improvement_and_all_ten_thousand_draws(api,result):
    data=rows()
    rng=random.Random(20261010)
    strata=[]
    for vintage in sorted({r['vintage'] for r in data}):
        groups=sorted({r['group_id'] for r in data if r['vintage']==vintage})
        strata.append([[r for r in data if r['group_id']==g] for g in groups])
    estimates={k:[] for k in ('icm_rho','naive_rho','paired_delta_rho')}
    for _ in range(10000):
        draw=[r for groups in strata for _ in groups for r in rng.choice(groups)]
        y=[r['outcome_eur'] for r in draw]
        a=independent_rho([r['raw_score_eur'] for r in draw],y)
        b=independent_rho([r['naive_score_eur'] for r in draw],y)
        for k,v in zip(estimates,(a,b,None if a is None or b is None else a-b)):
            estimates[k].append(v)
    y=[r['outcome_eur'] for r in data]
    a=independent_rho([r['raw_score_eur'] for r in data],y)
    b=independent_rho([r['naive_score_eur'] for r in data],y)
    for key,point in zip(estimates,(a,b,a-b)):
        metric=result['metrics'][key]
        assert metric['value']==pytest.approx(point,abs=1e-14)
        assert metric['lower_95']==pytest.approx(percentile(estimates[key],.025),abs=1e-14)
        assert metric['upper_95']==pytest.approx(percentile(estimates[key],.975),abs=1e-14)
        counts=result['bootstrap']['counts'][key]
        assert counts['finite_draws']==sum(v is not None for v in estimates[key])
        assert counts['finite_draws']+counts['undefined_draws']==10000
    assert result['bootstrap']['draws']==10000
    assert result['bootstrap']['seed']==20261010


def test_entire_clusters_multiplicity_vintages_and_pairing(api):
    data=rows()
    saw_duplicate=False
    for indices in api.cluster_draw_indices(data):
        for group in {r['group_id'] for r in data}:
            members=[i for i,r in enumerate(data) if r['group_id']==group]
            counts=[indices.count(i) for i in members]
            assert len(set(counts))==1
            saw_duplicate |= counts[0]>1
        for year in (2016,2017):
            # Four groups drawn per vintage even when person counts change.
            total=sum(indices.count(i)/(1+int(data[i]['group_id'][-1])%2)
                      for i in range(len(data)) if data[i]['vintage']==year)
            assert total==4
    assert saw_duplicate


def test_replay_order_invariance_and_frozen_amount_fits(api,result):
    original=rows(); reversed_rows=list(reversed(copy.deepcopy(original)))
    assert api.paired_cluster_bootstrap(reversed_rows,calibration_mean_eur=10)==result
    assert original==rows()
    # Residuals are fixed at +2 / -3 in every resample, with no bootstrap refit.
    for name,expected in [('icm',2),('naive',-3)]:
        bias=result['secondary_amount_metrics'][name]['bias_eur']
        assert bias['value']==expected and bias['lower_95']==expected and bias['upper_95']==expected
    assert result['secondary_amount_differences']['icm_minus_naive']['mae_eur']['value']==-1


def test_secondary_amounts_use_calibration_mean_not_pearson_squared(api):
    result=api.amount_metrics([2,5,5],[1,3,7],calibration_mean_eur=2)
    assert result['mae_eur']==pytest.approx(5/3)
    assert result['mse_eur2']==3
    assert result['rmse_eur']==pytest.approx(math.sqrt(3))
    assert result['bias_eur']==pytest.approx(1/3)
    assert result['predictive_r2']==pytest.approx(1-9/27)
    assert api.amount_metrics([2,3],[2,2],calibration_mean_eur=2)['predictive_r2'] is None
    assert api.amount_metrics([100,100],[1,2],calibration_mean_eur=0)['predictive_r2']<0


@pytest.mark.parametrize('change',['duplicate','missing','nan','mixed_vintage','extra_field','empty'])
def test_bootstrap_refuses_invalid_rows(api,change):
    data=rows()
    if change=='duplicate': data.append(copy.deepcopy(data[0]))
    if change=='missing': data[0].pop('outcome_eur')
    if change=='nan': data[0]['outcome_eur']=float('nan')
    if change=='mixed_vintage': data[2]['vintage']=2018
    if change=='extra_field': data[0]['split']='calibration'
    if change=='empty': data=[]
    with pytest.raises(ContractError): api.paired_cluster_bootstrap(data,calibration_mean_eur=10)


def test_undefined_replicates_not_redrawn_and_reasons_disclosed(api):
    data=rows()[:2]
    result=api.paired_cluster_bootstrap(data,calibration_mean_eur=10)
    counts=result['bootstrap']
    assert counts['draws']==10000
    assert 4500 < counts['undefined_draws'] < 5500
    assert counts['finite_draws']+counts['undefined_draws']==10000
    assert counts['inference_passed'] is False
    assert counts['undefined_reasons']['icm_rho']['constant_score_and_outcome']>0
    assert not result['inference_passed']


@pytest.mark.parametrize('undefined,passed',[(0,True),(100,True),(101,False),(10000,False)])
def test_one_percent_boundary(api,undefined,passed):
    assert api.undefined_inference_passes(undefined)==passed


def test_constant_primary_has_null_not_spurious_success(api):
    data=rows()
    for r in data: r['raw_score_eur']=1
    result=api.paired_cluster_bootstrap(data,calibration_mean_eur=10)
    assert result['metrics']['icm_rho']==dict(value=None,lower_95=None,upper_95=None,
                                              undefined_reason='constant_score')
    assert result['metrics']['paired_delta_rho']['value'] is None
    assert result['bootstrap']['undefined_draws']==10000
    assert not result['inference_passed']
    json.dumps(result,allow_nan=False)


def metric(lo,hi):
    return dict(value=(lo+hi)/2,lower_95=lo,upper_95=hi,undefined_reason=None)


@pytest.mark.parametrize('delta,icm,expected', [((.01,.2),(.1,.6),'POSITIVE_RANKING_EVIDENCE'),
    ((-.01,.2),(.1,.6),'INCONCLUSIVE'),((0,.2),(.1,.6),'INCONCLUSIVE'),
    ((.01,.2),(-.1,.6),'INCONCLUSIVE'),((-.3,-.1),(.1,.6),'NEGATIVE_EVIDENCE'),
    ((.01,.2),(-.6,-.1),'NEGATIVE_EVIDENCE')])
def test_interval_decision_no_threshold_or_secondary_rescue(api,delta,icm,expected):
    metrics=dict(paired_delta_rho=metric(*delta),icm_rho=metric(*icm),naive_rho=metric(0,.1))
    assert api.ranking_decision('EMPIRICAL',gates(),metrics)==expected
    assert api.ranking_decision('SYNTHETIC',gates(),metrics)=='SYNTHETIC_DIAGNOSTIC'


@pytest.mark.parametrize('gate',list(gates()))
def test_every_gate_blocks_positive_evidence(api,gate):
    gs=gates(); gs[gate]['passed']=False
    metrics=dict(paired_delta_rho=metric(.2,.4),icm_rho=metric(.5,.9),naive_rho=metric(.1,.2))
    assert api.ranking_decision('EMPIRICAL',gs,metrics)=='INVALID'
    assert api.ranking_decision('SYNTHETIC',gs,metrics)=='SYNTHETIC_DIAGNOSTIC'


@pytest.mark.parametrize('change',['missing','blank_evidence','string_bool','null_statistic'])
def test_decision_rejects_missing_or_invalid_evidence(api,change):
    gs=gates(); metrics=dict(paired_delta_rho=metric(.2,.4),icm_rho=metric(.5,.9),naive_rho=metric(.1,.2))
    if change=='missing': gs.pop('one_fit')
    if change=='blank_evidence': gs['one_fit']['evidence_ref']=' '
    if change=='string_bool': gs['one_fit']['passed']='true'
    if change=='null_statistic': metrics['paired_delta_rho']['value']=None
    assert api.ranking_decision('EMPIRICAL',gs,metrics)=='INVALID'


def test_evaluation_consumes_exact_sealed_holdout_and_raw_scores(api,tmp_path,monkeypatch):
    from tests.stage3.test_frozen_study import prepared
    frozen=importlib.import_module('stage3.frozen_study')
    study,vault,_,_=prepared(tmp_path,frozen)
    fit=study.fit(); receipt=frozen.digest(fit)
    monkeypatch.setattr(frozen,'constrained_affine',lambda *a,**k: pytest.fail('evaluation refit'))
    result=api.evaluate_study(study,vault/'holdout.json',receipt,gates=gates())
    replay=study.replay(receipt)['rows']
    actual=study.holdout(vault/'holdout.json',receipt)
    holdout=[r for r in replay if r['split']=='holdout']
    assert result['n_holdout']==len(holdout)
    assert result['metrics']['icm_rho']['value']==api.spearman(
        [r['raw_score_eur'] for r in holdout],[actual[r['relationship_id']]['outcome_eur'] for r in holdout])
    assert result['metrics']['naive_rho']['value']==api.spearman(
        [r['naive_score_eur'] for r in holdout],[actual[r['relationship_id']]['outcome_eur'] for r in holdout])
    assert result['positive_calibration_slope'] == (Decimal(fit['icm']['b']) > 0)
    assert result['decision']=='SYNTHETIC_DIAGNOSTIC'
    assert not result['gates']['valid_metrics']['passed']
    assert result['insurance_policy']=='excluded_forecast_and_actual'
    assert 'SYN-R' not in json.dumps(result) and 'SYN-P' not in json.dumps(result)


def test_evaluation_before_fit_or_wrong_seal_never_opens_holdout(api,tmp_path,monkeypatch):
    from tests.stage3.test_frozen_study import prepared
    frozen=importlib.import_module('stage3.frozen_study')
    study,vault,_,_=prepared(tmp_path,frozen)
    monkeypatch.setattr(study,'holdout',lambda *a,**k: pytest.fail('premature holdout open'))
    with pytest.raises(ContractError): api.evaluate_study(study,vault/'holdout.json','0'*64,gates=gates())


@pytest.mark.parametrize('precision,expected',[(None,False),({},False),
    (dict(adequate=True,blinded_before_outcomes=True,evidence_ref='sealed-assessment',minimum_holdout_groups=8),True),
    (dict(adequate=True,blinded_before_outcomes=True,evidence_ref='sealed-assessment',minimum_holdout_groups=9),False),
    (dict(adequate=True,blinded_before_outcomes=False,evidence_ref='assessment',minimum_holdout_groups=8),False)])
def test_precision_gate_requires_frozen_blinded_evidence(api,precision,expected):
    assert api.precision_passes(precision,rows())==expected


def test_single_group_vintage_cannot_claim_precision(api):
    data=rows()[:1]+[r for r in rows() if r['vintage']==2017]
    assessment=dict(adequate=True,blinded_before_outcomes=True,evidence_ref='test',minimum_holdout_groups=2)
    assert not api.precision_passes(assessment,data)


def test_zero_crossing_is_inconclusive_even_if_other_interval_is_negative(api):
    metrics=dict(paired_delta_rho=metric(-.1,.2),icm_rho=metric(-.6,-.1),naive_rho=metric(-.9,-.2))
    assert api.ranking_decision('EMPIRICAL',gates(),metrics)=='INCONCLUSIVE'


def test_evaluation_does_not_repair_blank_supplied_gate_evidence(api,tmp_path,monkeypatch,result):
    from tests.stage3.test_frozen_study import prepared
    frozen=importlib.import_module('stage3.frozen_study')
    study,vault,_,_=prepared(tmp_path,frozen)
    fit=study.fit(); receipt=frozen.digest(fit)
    # Force the other computed checks true to isolate the evidence guard.
    monkeypatch.setattr(api,'precision_passes',lambda *a: True)
    monkeypatch.setattr(api,'paired_cluster_bootstrap',lambda *a,**k: copy.deepcopy(result))
    monkeypatch.setattr(study,'_fitted',lambda *a: dict(fit,icm=dict(fit['icm'],b='1')))
    gs=gates(); gs['valid_metrics']['evidence_ref']=' '
    result=api.evaluate_study(study,vault/'holdout.json',receipt,gates=gs)
    assert not result['gates']['valid_metrics']['passed']


@pytest.mark.parametrize('change',['bounds_without_reason','reason_with_finite_value'])
def test_decision_requires_complete_statistic_contract(api,change):
    metrics=dict(paired_delta_rho=metric(.1,.2),icm_rho=metric(.2,.8),naive_rho=metric(.1,.4))
    if change=='bounds_without_reason': metrics['icm_rho'].pop('undefined_reason')
    else: metrics['icm_rho']['undefined_reason']='constant_score'
    assert api.ranking_decision('EMPIRICAL',gates(),metrics)=='INVALID'


@pytest.mark.parametrize('change',['changed_holdout','calibration_instead','changed_precision'])
def test_sealed_handoff_failures_never_reach_statistics(api,tmp_path,monkeypatch,change):
    from tests.stage3.test_frozen_study import prepared
    frozen=importlib.import_module('stage3.frozen_study')
    study,vault,paths,_=prepared(tmp_path,frozen)
    fit=study.fit(); receipt=frozen.digest(fit)
    path=vault/'holdout.json'
    if change=='changed_holdout': path.write_text('{}')
    if change=='calibration_instead': path=vault/'calibration.json'
    if change=='changed_precision': paths['source_manifest'].write_text('{}')
    monkeypatch.setattr(api,'paired_cluster_bootstrap',lambda *a,**k: pytest.fail('invalid data reached inference'))
    with pytest.raises(ContractError,match='C_HASH'):
        api.evaluate_study(study,path,receipt,gates=gates())


def test_constant_outcomes_secondary_nulls_are_json_safe(api):
    data=rows()
    for row in data: row['outcome_eur']=10
    result=api.paired_cluster_bootstrap(data,calibration_mean_eur=10)
    assert result['metrics']['icm_rho']['undefined_reason']=='constant_outcome'
    assert result['bootstrap']['undefined_draws']==10000
    assert result['secondary_amount_metrics']['icm']['predictive_r2']['value'] is None
    assert result['bootstrap']['counts']['amount.icm.predictive_r2']['undefined_draws']==10000
    assert result['secondary_amount_metrics']['icm']['predictive_r2']['undefined_reason']=='zero_calibration_mean_denominator'
    json.dumps(result,allow_nan=False)


def test_raw_score_not_calibrated_or_amount_rank_is_primary(api,result):
    data=rows()
    target=[r['outcome_eur'] for r in data]
    assert api.spearman([r['icm_prediction_eur'] for r in data],target)==1
    assert result['metrics']['icm_rho']['value']<1
    assert result['metrics']['icm_rho']['value']==api.spearman([r['raw_score_eur'] for r in data],target)


def test_secondary_intervals_share_draws_and_constant_calibration_reference(api,result):
    # Independent constant predictor MAE distribution from the exact group draws.
    data=rows(); draws=[]
    for indices in api.cluster_draw_indices(data):
        draws.append(statistics.mean(abs(10-data[i]['outcome_eur']) for i in indices))
    metric=result['secondary_amount_metrics']['constant']['mae_eur']
    assert metric['lower_95']==pytest.approx(percentile(draws,.025))
    assert metric['upper_95']==pytest.approx(percentile(draws,.975))
    assert result['secondary_amount_metrics']['constant']['predictive_r2']['value']==0


def test_zero_slope_blocks_positive_claim_even_with_positive_raw_ranking(api,tmp_path,monkeypatch,result):
    from tests.stage3.test_frozen_study import prepared
    frozen=importlib.import_module('stage3.frozen_study')
    study,vault,_,_=prepared(tmp_path,frozen)
    fit=study.fit(); receipt=frozen.digest(fit)
    # Isolate the decision boundary after independently tested B6 constrained fitting.
    monkeypatch.setattr(api,'precision_passes',lambda *a: True)
    monkeypatch.setattr(api,'paired_cluster_bootstrap',lambda *a,**k: copy.deepcopy(result))
    monkeypatch.setattr(study,'_fitted',lambda *a: dict(fit,icm=dict(fit['icm'],b='0')))
    evaluated=api.evaluate_study(study,vault/'holdout.json',receipt,gates=gates())
    assert not evaluated['positive_calibration_slope']
    assert not evaluated['gates']['valid_metrics']['passed']
