"""B7 paired holdout inference, conditional on the B6 frozen scores and fits.

No fitting, row deletion, empirical approval or bank parameter defaults occur
here. evaluate_study consumes the sealed B6 handoff; B8 supplies the complete
report and external gate evidence. Lower-level functions are arithmetic APIs.
"""
from collections import Counter
from decimal import Decimal, InvalidOperation, localcontext
import math
import random

from .validate import CONTRACT_DIR, fail, load_json

DRAWS = 10_000
SEED = 20261010
VINTAGES = (2016, 2017, 2018, 2019)
RANK_KEYS = ('icm_rho', 'naive_rho', 'paired_delta_rho')
AMOUNT_KEYS = ('mae_eur', 'mse_eur2', 'rmse_eur', 'bias_eur', 'predictive_r2')
ROW_KEYS = {'relationship_id', 'group_id', 'vintage', 'raw_score_eur',
            'naive_score_eur', 'icm_prediction_eur', 'naive_prediction_eur', 'outcome_eur'}


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        fail('C_NUMBER', '$.metrics', 'finite numeric values required; no dropped pairs')
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        fail('C_NUMBER', '$.metrics', 'invalid numeric value')
    if not result.is_finite():
        fail('C_NUMBER', '$.metrics', 'nonfinite numeric value')
    return result


def _pairs(x, y):
    if len(x) != len(y):
        fail('C_COVERAGE', '$.metrics', 'equal-length matched vectors required')
    return list(map(_number, x)), list(map(_number, y))


def _ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start + 1
        while end < len(order) and values[order[end]] == values[order[start]]:
            end += 1
        rank = (start + 1 + end) / 2
        for index in order[start:end]:
            ranks[index] = rank
        start = end
    return ranks


def average_ranks(values):
    """One-based average ranks; preserve Decimal/string precision for ties."""
    return _ranks(list(map(_number, values)))


def _correlation(x, y):
    if len(x) < 2:
        return None
    mx, my = math.fsum(x)/len(x), math.fsum(y)/len(y)
    dx, dy = [v-mx for v in x], [v-my for v in y]
    vx, vy = math.fsum(v*v for v in dx), math.fsum(v*v for v in dy)
    if vx == 0 or vy == 0:
        return None
    return max(-1.0, min(1.0, math.fsum(a*b for a,b in zip(dx,dy))/math.sqrt(vx*vy)))


def pearson(x, y):
    """Descriptive correlation, null for empty, singleton or constant pairs."""
    x, y = _pairs(x, y)
    if len(x) < 2 or len(set(x)) == 1 or len(set(y)) == 1:
        return None
    # Center in Decimal before conversion, avoiding overflow and artificial
    # constants when distinct nominal EUR values are close to a large offset.
    with localcontext() as context:
        context.prec = 50
        centered = []
        for values in (x,y):
            mean = sum(values)/len(values)
            deviations = [v-mean for v in values]
            scale = max(map(abs, deviations))
            centered.append([float(v/scale) for v in deviations])
    return _correlation(*centered)


def spearman(x, y):
    x, y = _pairs(x, y)
    return _correlation(_ranks(x), _ranks(y))


def _finite_float(value):
    result = float(_number(value))
    if not math.isfinite(result):
        fail('C_NUMBER', '$.metrics', 'amount exceeds finite reporting range')
    return result


def _amount_metrics(predictions, outcomes, calibration_mean):
    errors = [p-y for p,y in zip(predictions,outcomes)]
    try:
        sse = math.fsum(e*e for e in errors)
        denominator = math.fsum((y-calibration_mean)**2 for y in outcomes)
        mse = sse/len(errors)
        result = dict(mae_eur=math.fsum(map(abs,errors))/len(errors), mse_eur2=mse,
            rmse_eur=math.sqrt(mse), bias_eur=math.fsum(errors)/len(errors),
            predictive_r2=1-sse/denominator if denominator else None)
    except (OverflowError, ValueError):
        fail('C_NUMBER', '$.metrics', 'amount diagnostics exceed finite reporting range')
    if any(v is not None and not math.isfinite(v) for v in result.values()):
        fail('C_NUMBER', '$.metrics', 'amount diagnostics exceed finite reporting range')
    return result


def amount_metrics(predictions, outcomes, *, calibration_mean_eur):
    predictions, outcomes = _pairs(predictions,outcomes)
    if not outcomes:
        fail('C_COVERAGE', '$.metrics', 'nonempty amount pairs required')
    return _amount_metrics(list(map(_finite_float,predictions)), list(map(_finite_float,outcomes)),
                           _finite_float(calibration_mean_eur))


def _validated_rows(rows):
    if not isinstance(rows, list) or not rows:
        fail('C_COVERAGE', '$.holdout', 'nonempty complete holdout required')
    identities, groups, result = set(), {}, []
    for row in rows:
        if not isinstance(row, dict) or set(row) != ROW_KEYS:
            fail('C_COVERAGE', '$.holdout', 'exact matched metric row fields required')
        if any(not isinstance(row[k], str) or not row[k].strip()
               for k in ('relationship_id','group_id')):
            fail('C_IDENTITY', '$.holdout', 'stable relationship and group IDs required')
        if row['relationship_id'] in identities:
            fail('C_DUPLICATE_ID', '$.holdout', 'each relationship must occur exactly once')
        identities.add(row['relationship_id'])
        year = row['vintage']
        if type(year) is not int or year not in VINTAGES or groups.setdefault(row['group_id'],year) != year:
            fail('C_GROUP', '$.holdout', 'each whole group must have one frozen vintage')
        result.append({k: _number(v) if k.endswith('_eur') else v for k,v in row.items()})
    return sorted(result, key=lambda r:r['relationship_id'])


def _draw_indices(rows):
    strata = []
    for vintage in VINTAGES:
        groups = {}
        for index,row in enumerate(rows):
            if row['vintage'] == vintage:
                groups.setdefault(row['group_id'],[]).append(index)
        if groups:
            strata.append([groups[g] for g in sorted(groups)])
    rng = random.Random(SEED)
    for _ in range(DRAWS):
        # A list, never a set: each repeated group contributes ALL members again.
        yield [index for groups in strata for _ in groups for index in rng.choice(groups)]


def cluster_draw_indices(rows):
    """Inspection API: indices into canonical relationship-ID order, 10,000 draws."""
    return _draw_indices(_validated_rows(rows))


def _rho_reason(x,y):
    if len(x) < 2:
        return 'fewer_than_two_pairs'
    cx, cy = len(set(x)) == 1, len(set(y)) == 1
    if cx and cy:
        return 'constant_score_and_outcome'
    if cx:
        return 'constant_score'
    if cy:
        return 'constant_outcome'
    return None


def _statistics(rows, mean):
    x = [r['raw_score_eur'] for r in rows]
    baseline = [r['naive_score_eur'] for r in rows]
    y = [r['outcome_eur'] for r in rows]
    yr = _ranks(y)
    a, b = _correlation(_ranks(x),yr), _correlation(_ranks(baseline),yr)
    values = dict(icm_rho=a,naive_rho=b,paired_delta_rho=None if a is None or b is None else a-b)
    reasons = dict(icm_rho=_rho_reason(x,y),naive_rho=_rho_reason(baseline,y),
                   paired_delta_rho='undefined_constituent_rho' if a is None or b is None else None)
    for key,score in (('icm',x),('naive',baseline)):
        values['pearson.'+key] = pearson(score,y)
        reasons['pearson.'+key] = _rho_reason(score,y)
    outcomes = list(map(_finite_float,y))
    for method,field in (('icm','icm_prediction_eur'),('naive','naive_prediction_eur'),('constant',None)):
        predictions = [_finite_float(r[field]) for r in rows] if field else [mean]*len(rows)
        for key,value in _amount_metrics(predictions,outcomes,mean).items():
            name = f'amount.{method}.{key}'
            values[name] = value
            reasons[name] = 'zero_calibration_mean_denominator' if value is None else None
    for other in ('naive','constant'):
        for key in AMOUNT_KEYS:
            left,right = values[f'amount.icm.{key}'],values[f'amount.{other}.{key}']
            name = f'difference.icm_minus_{other}.{key}'
            values[name] = None if left is None or right is None else left-right
            reasons[name] = 'undefined_constituent_metric' if values[name] is None else None
    return values,reasons


def _percentile(ordered, p):
    if not ordered:
        return None
    position = (len(ordered)-1)*p
    lower = int(position)
    return ordered[lower] + (position-lower)*(ordered[min(lower+1,len(ordered)-1)]-ordered[lower])


def undefined_inference_passes(undefined_draws):
    return type(undefined_draws) is int and 0 <= undefined_draws <= DRAWS//100


def paired_cluster_bootstrap(rows, *, calibration_mean_eur):
    """Aggregate-only paired estimates/percentile intervals; no redraw or refit.

    Every method uses the same expanded group-index list. Each statistic's
    interval uses its finite replicates; the primary gate counts the union of
    undefined primary rhos (equivalently undefined paired deltas). Secondary
    null R2 is disclosed and cannot rescue or invalidate a ranking statistic.
    """
    rows = _validated_rows(rows)
    mean = _finite_float(calibration_mean_eur)
    point, reasons = _statistics(rows,mean)
    samples = {k:[] for k in point}
    undefined = {k:Counter() for k in point}
    for indices in _draw_indices(rows):
        values, draw_reasons = _statistics([rows[i] for i in indices],mean)
        for key,value in values.items():
            if value is None:
                undefined[key][draw_reasons[key]] += 1
            else:
                samples[key].append(value)
    estimates, counts = {}, {}
    for key,values in samples.items():
        values.sort()
        estimates[key] = dict(value=point[key],undefined_reason=reasons[key],
            lower_95=_percentile(values,.025),upper_95=_percentile(values,.975))
        counts[key] = dict(finite_draws=len(values),undefined_draws=DRAWS-len(values))
    missing = counts['paired_delta_rho']['undefined_draws']
    passed = undefined_inference_passes(missing) and all(point[k] is not None for k in RANK_KEYS)
    by_vintage = {str(year):len({r['group_id'] for r in rows if r['vintage']==year}) for year in VINTAGES}
    return dict(n_holdout=len(rows),groups_by_vintage=by_vintage,
        n_holdout_groups=sum(by_vintage.values()),inference_passed=passed,
        metrics={k:estimates[k] for k in RANK_KEYS},
        secondary_amount_metrics={m:{k:estimates[f'amount.{m}.{k}'] for k in AMOUNT_KEYS}
                                  for m in ('icm','naive','constant')},
        secondary_amount_differences={f'icm_minus_{m}':{k:estimates[f'difference.icm_minus_{m}.{k}']
            for k in AMOUNT_KEYS} for m in ('naive','constant')},
        pearson={m:estimates['pearson.'+m] for m in ('icm','naive')},
        bootstrap=dict(draws=DRAWS,seed=SEED,undefined_draws=missing,finite_draws=DRAWS-missing,
            undefined_fraction=missing/DRAWS,inference_passed=passed,counts=counts,
            undefined_reasons={k:dict(v) for k,v in undefined.items()},
            method='paired whole groups within fixed vintage strata, with replacement and multiplicity; '
                   'midranks recomputed; percentile 2.5/97.5 linear interpolation; no redraw',
            conditioning='frozen scores and calibration fits; no refitting',
            interval_population='finite replicates separately per statistic; paired delta requires both rhos'))


def precision_passes(assessment, rows):
    """Bank-supplied blinded precision floor, sealed in source_manifest at freeze.

    No universal sample-size/power threshold is invented. At least two groups
    per represented stratum are necessary for within-stratum resampling to vary.
    This structural safeguard is not a claim of adequate power.
    """
    required = {'adequate','blinded_before_outcomes','evidence_ref','minimum_holdout_groups'}
    if (not isinstance(assessment,dict) or set(assessment) != required
            or assessment['adequate'] is not True or assessment['blinded_before_outcomes'] is not True
            or not isinstance(assessment['evidence_ref'],str) or not assessment['evidence_ref'].strip()
            or type(assessment['minimum_holdout_groups']) is not int or assessment['minimum_holdout_groups'] < 2):
        return False
    groups = {year:{r['group_id'] for r in rows if r['vintage']==year} for year in VINTAGES}
    return (all(len(g)>=2 for g in groups.values() if g)
            and sum(map(len,groups.values())) >= assessment['minimum_holdout_groups'])


def _gate_pass(gate):
    return (isinstance(gate,dict) and set(gate)=={'passed','evidence_ref'} and gate['passed'] is True
            and isinstance(gate['evidence_ref'],str) and bool(gate['evidence_ref'].strip()))


def _gates_pass(gates):
    required = load_json(CONTRACT_DIR/'report_schema.json')['properties']['gates']['required']
    return (isinstance(gates,dict) and set(gates)==set(required)
        and all(_gate_pass(g) for g in gates.values()))


def ranking_decision(data_kind, gates, metrics):
    if data_kind == 'SYNTHETIC':
        return 'SYNTHETIC_DIAGNOSTIC'
    if data_kind != 'EMPIRICAL' or not _gates_pass(gates):
        return 'INVALID'
    if not isinstance(metrics,dict):
        return 'INVALID'
    for key in RANK_KEYS:
        metric = metrics.get(key,{})
        if not isinstance(metric,dict) or set(metric)!={'value','lower_95','upper_95','undefined_reason'}:
            return 'INVALID'
        values = [metric.get(k) for k in ('value','lower_95','upper_95')]
        bound = 2 if key=='paired_delta_rho' else 1
        if (any(type(v) not in (int,float) or not math.isfinite(v) or not -bound<=v<=bound for v in values)
                or values[1]>values[2] or metric.get('undefined_reason') is not None):
            return 'INVALID'
    delta,icm = metrics['paired_delta_rho'],metrics['icm_rho']
    if delta['lower_95']>0 and icm['lower_95']>0:
        return 'POSITIVE_RANKING_EVIDENCE'
    if any(m['lower_95']<=0<=m['upper_95'] for m in (delta,icm)):
        return 'INCONCLUSIVE'
    if delta['upper_95']<0 or icm['upper_95']<0:
        return 'NEGATIVE_EVIDENCE'
    return 'INCONCLUSIVE'  # Includes intervals crossing OR touching zero.


def evaluate_study(study, holdout_path, expected_fit_hash, *, gates):
    """B6 sealed holdout -> B7 aggregates. Never accepts a data-kind override.

    Caller gate evidence must be assembled by B8/bank governance; a true flag is
    not independently authenticated here. This returns the evaluation portion,
    not a complete B1 report. Missing report/external evidence prevents a claim.
    """
    fitted = study._fitted(expected_fit_hash)  # Verify before opening holdout.
    inputs = study.verified_inputs()
    kind = inputs['features']['data_kind']
    if inputs['source_manifest'].get('data_kind') != kind:
        fail('C_CONFIG', '$.source_manifest', 'feature/source provenance labels must agree')
    protocol = load_json(CONTRACT_DIR/'protocol.json')
    if protocol['bootstrap']['draws'] != DRAWS or protocol['bootstrap']['seed'] != SEED:
        fail('C_PROTOCOL', '$.bootstrap', 'fixed draw count and seed required')
    predictions = [r for r in study.replay(expected_fit_hash)['rows'] if r['split']=='holdout']
    actuals = study.holdout(holdout_path,expected_fit_hash)
    if len(predictions)!=len(actuals) or {r['relationship_id'] for r in predictions}!=set(actuals):
        fail('C_COVERAGE', '$.holdout', 'exact frozen prediction/outcome join required')
    rows = []
    for prediction in predictions:
        actual = actuals[prediction['relationship_id']]
        if any(prediction[k]!=actual[k] for k in ('group_id','vintage','client_id','origination_date','split')):
            fail('C_GROUP', '$.holdout', 'prediction/outcome identity differs from frozen assignment')
        row = {k:prediction[k] for k in ROW_KEYS-{'outcome_eur'}}
        rows.append(dict(row,outcome_eur=actual['outcome_eur']))
    result = paired_cluster_bootstrap(rows,calibration_mean_eur=fitted['icm']['calibration_mean_eur'])
    precision = precision_passes(inputs['source_manifest'].get('precision_assessment'),rows)
    positive_slope = _number(fitted['icm']['b'])>0
    # Never upgrade an absent/failed external gate to true.
    checked = dict(gates) if isinstance(gates,dict) else {}
    supplied = checked.get('valid_metrics',{})
    valid = _gate_pass(supplied) and result['inference_passed'] and precision and positive_slope
    checked['valid_metrics'] = dict(passed=valid,
        evidence_ref='B7 evaluation: finite primary estimates, undefined draws <=1%, '
                     'sealed blinded precision assessment and positive calibration slope; '
                     f'inference={result["inference_passed"]}, precision={precision}, slope={positive_slope}')
    result.update(data_kind=kind,horizon_months=60,country='BE',currency='EUR',
        title=protocol['title']+'; insurance fees/commissions excluded',
        score='raw nominal After_60m',target=protocol['target'],
        baseline=protocol['baseline'],insurance_policy='excluded_forecast_and_actual',
        fit_sha256=expected_fit_hash,study_lock_sha256=study.lock_hash,
        precision_passed=precision,positive_calibration_slope=positive_slope,gates=checked,
        decision=ranking_decision(kind,checked,result['metrics']),claim_limits=protocol['claims'],
        bank_comparator_status=inputs['bank_mapping']['bank_comparator_status'])
    study.verified_inputs()
    return result
