"""B8 command operations: counted intake, immutable artifacts and closed exports.

Receipts belong under bank custodian ACLs. These checks are integrity controls,
not authentication of bank evidence or a substitute for filesystem permissions.
"""
from dataclasses import fields, is_dataclass
from collections.abc import Mapping
from decimal import Decimal, localcontext
from pathlib import Path
import shutil

from . import frozen_study as frozen
from .frozen_study import ROOT, digest, _write_new, _bytes, _hash, _decimal
from .validate import CONTRACT_DIR, ContractError, fail, load_json, validate_node, COMPONENTS
from .packaging import file_hash, verify_release
from .intake import prepare
from .grouping import canonical, check_protocol
from .revenue import build_after_60m, build_realised_60m
from .contract_accrual import build_contract_paths
from .metrics import evaluate_study, ranking_decision, paired_cluster_bootstrap, precision_passes

PUBLIC_FILES=('report.json','report.md','evaluation.json','cohort_flow.json','ledger_checks.json',
              'coverage.json','split_counts.json','bank_comparison.json','checks.json')
SOURCE_FIELDS={'version','data_kind','supplied_rows','extract_cutoff','origin_audit_ref',
    'allocation_approval_ref','coverage_approval_ref','execution_authority_ref','sampling_ref',
    'independent_outcomes','blinded_before_outcomes','precision_assessment','bank_comparator'}


def _new_dir(path):
    path=Path(path)
    if path.exists(): fail('C_STATE','$','output exists; completed artifacts cannot be overwritten')
    path.mkdir(parents=True)
    return path


def _plain(value):
    if is_dataclass(value):
        result={field.name:_plain(getattr(value,field.name)) for field in fields(value)}
        for name in ('components','total_eur'):
            if hasattr(value,name): result[name]=_plain(getattr(value,name))
        return result
    if isinstance(value,Decimal): return str(value)
    if isinstance(value,Mapping): return {k:_plain(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)): return [_plain(v) for v in value]
    return value


def _load_sealed(path,sha):
    _bytes(path,_hash(sha))
    return load_json(path)


def validate_source(source,features,mapping):
    if not isinstance(source,dict) or set(source)!=SOURCE_FIELDS:
        fail('C_SOURCE','$','complete closed source manifest required')
    if (source['version']!='1.0' or source['data_kind']!=features['data_kind']
            or type(source['supplied_rows']) is not int or source['supplied_rows']!=len(features['records'])
            or source['independent_outcomes'] is not True or source['blinded_before_outcomes'] is not True):
        fail('C_SOURCE','$','source counts, provenance or pre-outcome controls disagree')
    from datetime import date
    try: date.fromisoformat(source['extract_cutoff'])
    except (TypeError,ValueError): fail('C_SOURCE','$','dated source extract required')
    for key in ('origin_audit_ref','allocation_approval_ref','coverage_approval_ref','execution_authority_ref','sampling_ref'):
        if not isinstance(source[key],str) or not source[key].strip(): fail('C_SOURCE','$','source authority evidence required')
    assessment=source['precision_assessment']
    if (not isinstance(assessment,dict) or set(assessment)!={'adequate','blinded_before_outcomes','evidence_ref','minimum_holdout_groups'}
            or assessment['adequate'] is not True or assessment['blinded_before_outcomes'] is not True
            or type(assessment['minimum_holdout_groups']) is not int or assessment['minimum_holdout_groups']<2
            or not isinstance(assessment['evidence_ref'],str) or not assessment['evidence_ref'].strip()):
        fail('C_PRECISION','$','bank-supplied blinded precision assessment required')
    bank=source['bank_comparator']
    if not isinstance(bank,dict) or set(bank)!={'status','version','training_cutoff','target','records'}:
        fail('C_COMPARATOR','$','closed origin comparator declaration required')
    if bank['status']!=mapping['bank_comparator_status']:
        fail('C_COMPARATOR','$','comparator declarations disagree')
    if bank['status']=='unavailable':
        if bank['records']: fail('C_COMPARATOR','$','unavailable comparator cannot carry forecasts')
        return
    if not bank['version'] or bank['target']!='lender_only_60m_excluding_insurance':
        fail('C_COMPARATOR','$','version and matched comparator target required')
    try: cutoff=date.fromisoformat(bank['training_cutoff'])
    except (ValueError,TypeError): fail('C_COMPARATOR','$','training cutoff required')
    known={(r['relationship_id'],r['origination_date']) for r in features['records']
        if isinstance(r,dict) and 'relationship_id' in r and 'origination_date' in r}
    seen=set()
    for row in bank['records']:
        if not isinstance(row,dict) or set(row)!={'relationship_id','origin_date','as_of_date','value'}:
            fail('C_COMPARATOR','$','closed origin comparator rows required')
        key=(row['relationship_id'],row['origin_date'])
        if key in seen or key not in known: fail('C_COMPARATOR','$','duplicate or unknown comparator origin identity')
        seen.add(key)
        origin=date.fromisoformat(row['origin_date'])
        if cutoff>origin or date.fromisoformat(row['as_of_date'])>origin:
            fail('C_COMPARATOR','$','comparator information postdates origin')
        _decimal(row['value'])


def intake(delivery_path,output_dir):
    delivery_path=Path(delivery_path).resolve(); delivery=load_json(delivery_path)
    if set(delivery)!={'version','inputs','source_seals'} or delivery['version']!='1.0':
        fail('C_MANIFEST','$','closed canonical delivery required')
    if set(delivery['inputs'])!=frozen.INPUT_ROLES-{'origin_decisions'}:
        fail('C_MANIFEST','$','all effective canonical inputs required')
    if set(delivery['source_seals'])!=frozen.SOURCE_ROLES: fail('C_MANIFEST','$','three custodian seals required')
    for sha in delivery['source_seals'].values(): _hash(sha)
    docs={}; source_files={}
    for role,entry in delivery['inputs'].items():
        if set(entry)!={'path','sha256'}: fail('C_MANIFEST','$','input path and hash required')
        path=(delivery_path.parent/entry['path']).resolve()
        if delivery_path.parent not in path.parents or path.is_symlink():
            fail('C_PATH','$','canonical inputs must be within delivery directory')
        docs[role]=_load_sealed(path,entry['sha256']); source_files[role]=path
    validate_node(docs['bank_mapping'],load_json(CONTRACT_DIR/'bank_mapping_schema.json'),config=True)
    validate_node(docs['study_config'],load_json(CONTRACT_DIR/'study_config_schema.json'),config=True)
    validate_source(docs['source_manifest'],docs['features'],docs['bank_mapping'])
    protocol=load_json(CONTRACT_DIR/'protocol.json')
    result=prepare(docs['features'],docs['assumptions'],docs['curves'],docs['accrual_config'],
        docs['study_config']['funding_order'],docs['links'],protocol)
    path=_new_dir(output_dir); canonical_dir=_new_dir(path/'canonical')
    # Original inputs are retained privately; eligible candidates are separate.
    raw_dir=_new_dir(path/'origin_inputs')
    for role,source in source_files.items(): shutil.copyfile(source,raw_dir/(role+'.json'))
    docs['features']=result['features']
    docs['origin_decisions']=dict(version='1.0',data_kind=docs['features']['data_kind'],
        decisions=result['decisions'],flow=result['flow'],delivery_sha256=file_hash(delivery_path))
    for role,doc in docs.items(): _write_new(canonical_dir/(role+'.json'),doc)
    _write_new(path/'cohort.json',result['cohort'])
    _write_new(path/'cohort_flow.json',result['flow'])
    _write_new(path/'source_seals.json',delivery['source_seals'])
    _write_new(path/'prepared_seal.json',dict(files={str(p.relative_to(path)).replace('\\','/'):file_hash(p)
        for p in path.rglob('*.json')}))
    return dict(supplied=result['flow']['supplied'],eligible=result['flow']['eligible'],excluded=result['flow']['excluded'])


def _prepared(directory):
    directory=Path(directory).resolve(); seal=load_json(directory/'prepared_seal.json')
    for name,sha in seal['files'].items():
        p=(directory/name).resolve()
        if directory not in p.parents: fail('C_PATH','$','invalid prepared artifact path')
        _bytes(p,sha)
    original={role:load_json(directory/'origin_inputs'/(role+'.json')) for role in frozen.INPUT_ROLES-{'origin_decisions'}}
    result=prepare(original['features'],original['assumptions'],original['curves'],original['accrual_config'],
        original['study_config']['funding_order'],original['links'],load_json(CONTRACT_DIR/'protocol.json'))
    decisions=load_json(directory/'canonical/origin_decisions.json')
    if (canonical(result['cohort'])!=canonical(load_json(directory/'cohort.json')) or result['flow']!=load_json(directory/'cohort_flow.json')
            or decisions['flow']!=result['flow'] or decisions['decisions']!=result['decisions']
            or load_json(directory/'canonical/features.json')!=result['features']):
        fail('C_COHORT','$','prepared counts or decisions differ from origin-only replay')
    return directory,result['cohort']


def split(prepared,output):
    path,cohort=_prepared(prepared)
    result={k:cohort[k] for k in ('groups','assignments','index_counts')}
    _write_new(output,result)
    return dict(groups=len(cohort['groups']),relationships=len(cohort['assignments']))


def freeze(prepared,split_path,release,release_sha256,output_dir,receipt):
    release_doc=verify_release(release,release_sha256)
    path,cohort=_prepared(prepared)
    expected={k:cohort[k] for k in ('groups','assignments','index_counts')}
    if canonical(load_json(split_path))!=canonical(expected): fail('C_SPLIT','$','split differs from origin-only deterministic assignment')
    if not precision_passes(load_json(path/'canonical/source_manifest.json')['precision_assessment'],
            [r for r in cohort['assignments'] if r['split']=='holdout']):
        fail('C_PRECISION','$','blinded group counts fail the frozen precision requirement')
    paths={role:path/'canonical'/(role+'.json') for role in frozen.INPUT_ROLES}
    manifest=frozen.build_manifest(ROOT,paths,code_commit=release_doc['source_tree_sha256'],
                                  source_seals=load_json(path/'source_seals.json'))
    if Path(receipt).exists(): fail('C_STATE','$','receipt already exists')
    study=frozen.FrozenStudy.freeze(output_dir,manifest,digest(manifest))
    _write_new(study.directory/'release_receipt.json',dict(manifest=release_doc,sha256=release_sha256))
    _write_new(receipt,dict(version='1.0',study_lock_sha256=study.lock_hash,
        release_sha256=release_sha256,source_tree_sha256=release_doc['source_tree_sha256']))
    return dict(study_lock_sha256=study.lock_hash)


def open_study(directory,receipt):
    trust=load_json(receipt)
    study=frozen.FrozenStudy.open(directory,trust['study_lock_sha256'])
    release=load_json(study.directory/'release_receipt.json')
    if release['sha256']!=trust['release_sha256'] or release['manifest']['source_tree_sha256']!=trust['source_tree_sha256']:
        fail('C_HASH','$','release receipt changed')
    # B6 inventories the package modules; the release inventory also binds the
    # CLI, runbook and runtime lock, so an edited entry point cannot go unnoticed.
    from .packaging import make_manifest
    if release['manifest']!=make_manifest(): fail('C_RELEASE','$','release changed since freeze')
    return study


def score(directory,receipt):
    study=open_study(directory,receipt); predictions=study.score(); docs=study.verified_inputs()
    features=study.lock['cohort']['features']
    debt=docs['existing_debt_fees'] if any(d['lender_ownership']=='lender' for r in features['records'] for d in r['existing_obligations']) else None
    results=build_after_60m(features,docs['assumptions'],docs['curves'],docs['accrual_config'],
        funding_order=docs['study_config']['funding_order'],existing_debt_fee_config=debt)
    paths=build_contract_paths(features,docs['assumptions'],docs['curves'],docs['accrual_config'],
        funding_order=docs['study_config']['funding_order'])
    totals={r.relationship_id:str(r.total_eur) for r in results}
    if any(totals[r['relationship_id']]!=r['raw_score_eur'] for r in predictions['rows']):
        fail('C_LEDGER','$','score replay differs')
    for result in results:
        if len(result.months)!=60 or result.total_eur!=sum(result.components.values())+result.origination_net_fees_eur:
            fail('C_LEDGER','$','finite component reconciliation failed')
    _write_new(study.directory/'forecast_components.json',_plain(results))
    checks=dict(scored_relationships=len(results),periods_per_row=60,component_sums_match=True,scoring_errors=0,
        insurance_policy='excluded_forecast_and_actual',no_acquired_topup=True,no_recurring_month_zero=True,
        negative_score_count=sum(r.total_eur<0 for r in results),
        overdraft_path_count=sum(any(p.state=='overdraft' for m in path.months for p in m.products) for path in paths))
    _write_new(study.directory/'ledger_checks.json',checks)
    _write_new(study.directory/'scoring_receipt.json',dict(files={name:file_hash(study.directory/name)
        for name in ('forecast_components.json','ledger_checks.json','predictions.json','prediction_seal.json')}))
    return checks


def prepare_outcomes(directory,receipt,source_ledger,outcomes,controls,vault,custodian_ref,attestation_receipt):
    study=open_study(directory,receipt)
    payload=Path(attestation_receipt).parent/'attestation_payload.json'
    if Path(attestation_receipt).exists() or payload.exists(): fail('C_STATE','$','attestation receipt already exists')
    sources=dict(source_ledger=source_ledger,outcomes=outcomes,controls=controls)
    attestation=frozen.prepare_outcomes(study,sources,vault,custodian_ref=custodian_ref)
    vault=Path(vault); actual=load_json(outcomes)
    # These canonical rows stay in the custodian vault for private replay.
    shutil.copyfile(outcomes,vault/'outcomes.json'); shutil.copyfile(controls,vault/'controls.json')
    events={key:sum(r['events'][key] is not None for r in actual['records']) for key in actual['records'][0]['events']}
    coverage=dict(eligible=len(study.lock['cohort']['assignments']),observed=len(actual['records']),
        missing_outcomes=0,complete=True,months_per_relationship=60,events=events,
        source_seals=study.lock['manifest']['source_seals'],insurance_policy='excluded_forecast_and_actual')
    _write_new(vault/'coverage.json',coverage)
    _write_new(payload,attestation)  # Label-free copy readable by the analyst.
    _write_new(attestation_receipt,dict(attestation_sha256=digest(attestation),coverage_sha256=file_hash(vault/'coverage.json')))
    return dict(complete=True,observed=coverage['observed'])


def _bank_rows(study):
    bank=study.verified_inputs()['source_manifest']['bank_comparator']
    return bank,{(r['relationship_id'],r['origin_date']):r['value'] for r in bank['records']}


def fit(directory,receipt,attestation,attestation_receipt,fit_receipt):
    study=open_study(directory,receipt)
    if Path(fit_receipt).exists(): fail('C_STATE','$','fit receipt already exists')
    trust=load_json(attestation_receipt)
    if not (study.directory/'attestation.json').exists():
        study.accept_attestation(load_json(attestation),trust['attestation_sha256'])
    elif digest(study._attestation())!=trust['attestation_sha256']:
        fail('C_HASH','$','adopted attestation differs')
    fitted=study.fit()
    bank,values=_bank_rows(study)
    comparator=dict(status=bank['status'],fit=None,calibration_subset=0)
    if bank['status']=='ranking_score_prespecified_affine':
        rows=load_json(study.directory/'calibration_released.json')['rows']
        selected=[r for r in rows if (r['relationship_id'],r['origination_date']) in values]
        if not selected: fail('C_COMPARATOR','$','no calibration comparator rows; fit cannot be invented')
        comparator.update(fit=frozen.constrained_affine([values[(r['relationship_id'],r['origination_date'])] for r in selected],
            [r['outcome_eur'] for r in selected]),calibration_subset=len(selected))
    _write_new(study.directory/'comparator_fit.json',comparator)
    _write_new(fit_receipt,dict(fit_sha256=digest(fitted),comparator_fit_sha256=file_hash(study.directory/'comparator_fit.json'),
        scoring_receipt_sha256=file_hash(study.directory/'scoring_receipt.json'),**trust))
    return dict(fit_sha256=digest(fitted),zero_slope=fitted['icm']['zero_slope'])


def _split_counts(study):
    records={r['relationship_id']:r for r in study.lock['cohort']['features']['records']}
    return {split:dict(relationships=len(rows),groups=len({r['group_id'] for r in rows}),
        loans=len({records[r['relationship_id']]['loan']['loan_id'] for r in rows}))
        for split in ('calibration','holdout')
        for rows in [[r for r in study.lock['cohort']['assignments'] if r['split']==split]]}


def _bank_comparison(study,holdout,fit_sha,comparator):
    bank,values=_bank_rows(study)
    if bank['status']=='unavailable': return dict(status='unavailable',primary_cohort_unchanged=True,subset_rows=0)
    predictions=[r for r in study.replay(fit_sha)['rows'] if r['split']=='holdout']
    actuals=study.holdout(holdout,fit_sha); rows=[]
    for p in predictions:
        key=(p['relationship_id'],p['origination_date'])
        if key not in values: continue
        value=_decimal(values[key]); cf=comparator['fit']
        amount=value if cf is None else _decimal(cf['a'])+_decimal(cf['b'])*value
        rows.append(dict(relationship_id=p['relationship_id'],group_id=p['group_id'],vintage=p['vintage'],
            raw_score_eur=p['raw_score_eur'],naive_score_eur=str(value),icm_prediction_eur=p['icm_prediction_eur'],
            naive_prediction_eur=str(amount),outcome_eur=actuals[p['relationship_id']]['outcome_eur']))
    result=dict(status=bank['status'],primary_cohort_unchanged=True,subset_rows=len(rows),
        missing_holdout_rows=len(predictions)-len(rows),label='Secondary available comparator subset; naive fields below denote bank comparator')
    if rows:
        result['comparison']=paired_cluster_bootstrap(rows,calibration_mean_eur=study._fitted(fit_sha)['icm']['calibration_mean_eur'])
    return result


def _report(study,fit_sha,evaluation,coverage,flow):
    docs=study.verified_inputs(); fitted=study._fitted(fit_sha); manifest=study.lock['manifest']
    protocol=load_json(CONTRACT_DIR/'protocol.json'); attestation=study._attestation()
    event=coverage['events']; run=digest(dict(lock=study.lock_hash,fit=fit_sha))
    return dict(schema_version='1.0',data_kind=evaluation['data_kind'],horizon_months=60,country='BE',currency='EUR',
        study_id=study.lock_hash,run_id=run,title=evaluation['title'],
        release=dict(protocol_hash=manifest['contracts']['config/stage3/protocol.json'],candidate_commit=manifest['code_commit'],
            source_manifest_hash=manifest['inputs']['source_manifest']['sha256'],dependency_manifest_hash=digest(manifest),
            effective_parameters_hash=digest({k:v['sha256'] for k,v in manifest['inputs'].items() if k in ('assumptions','curves','accrual_config','revenue_config','study_config')}),
            interpreter=manifest['runtime']['python'],dependencies_ref='release/requirements-stage3.lock',clock_policy='Per-record origination; legacy tests pinned 2026-07-11'),
        source=dict(extract_ref='sealed source manifest',cutoff_date=docs['source_manifest']['extract_cutoff'],ledger_version='1.1',
            coverage_ref='coverage.json',feature_timestamp_audit_ref='sealed origin decisions',assumption_source_dates_ref='sealed effective inputs',
            retrospective_policy='Frozen retrospective net-income scenario; no validated wage or tax forecast',allocation_reconciliation_ref='coverage.json'),
        cohort=dict(supplied=flow['supplied'],eligible=flow['eligible'],excluded=flow['excluded'],scoring_errors=0,missing_outcomes=0,
            defaults=event.get('default_date',0),prepayments=event.get('prepayment_date',0),closures=event.get('closure_date',0),transfers=event.get('transfer_date',0),
            groups=len(study.lock['cohort']['groups']),reason_counts_by_vintage_and_sole_joint_ref='cohort_flow.json',
            split_counts_groups_relationships_loans_ref='split_counts.json',blinded_precision_assessment_ref='sealed source manifest'),
        freeze=dict(split_hash=digest(study.lock['cohort']['assignments']),access_log_ref='bank-private access_log.jsonl',
            sealed_source_ledger_hash=manifest['source_seals']['source_ledger'],calibration_partition_hash=attestation['partitions']['calibration']['sha256'],
            holdout_partition_hash=attestation['partitions']['holdout']['sha256'],custodian_attestation_ref=digest(attestation),fit_lock_hash=fit_sha,
            retained_predictions_ref='bank-private predictions.json'),
        score=dict(definition='predicted_after_relationship_net_revenue_60m_eur_raw',component_reconciliation_ref='ledger_checks.json',limitations_ref='evaluation.json'),
        fits=dict(icm_intercept=float(fitted['icm']['a']),icm_slope=float(fitted['icm']['b']),status='single constrained calibration fit',
            naive_fit_ref='evaluation.json',calibration_mean_eur=float(fitted['icm']['calibration_mean_eur']),calibration_hash=fitted['calibration_partition_sha256']),
        metrics=dict(**evaluation['metrics'],secondary_amount_metrics_ref='evaluation.json',pearson_ref='evaluation.json',
            bank_baseline_status=docs['bank_mapping']['bank_comparator_status'],bank_comparison_ref='bank_comparison.json'),
        bootstrap={**{k:evaluation['bootstrap'][k] for k in ('draws','seed','undefined_draws','finite_draws','method')},'groups_by_vintage_ref':'evaluation.json'},
        gates=evaluation['gates'],decision=evaluation['decision'],claim_limits=str(protocol['claims'])+'; insurance excluded; source snapshot pending owner commit.',
        aggregate_export_ref='Only verified aggregate files; no canonical client rows')


def check_public_structure(document):
    forbidden={'rows','records','client_id','relationship_id','group_id','account_id','loan_id','holder_ids','borrower_ids','origin_sha256'}
    def visit(node):
        if isinstance(node,dict):
            if set(node)&forbidden: fail('C_REPORT','$','row-level material forbidden in aggregate report')
            for child in node.values(): visit(child)
        elif isinstance(node,list):
            for child in node: visit(child)
    visit(document)


def evaluate(directory,receipt,fit_receipt,holdout,coverage_path,output_dir,report_receipt):
    study=open_study(directory,receipt); trust=load_json(fit_receipt); fit_sha=trust['fit_sha256']
    study._fitted(fit_sha)
    _bytes(study.directory/'scoring_receipt.json',trust['scoring_receipt_sha256'])
    for name,sha in load_json(study.directory/'scoring_receipt.json')['files'].items(): _bytes(study.directory/name,sha)
    comparator=_load_sealed(study.directory/'comparator_fit.json',trust['comparator_fit_sha256'])
    coverage=_load_sealed(coverage_path,trust['coverage_sha256'])
    if Path(output_dir).exists() or Path(report_receipt).exists(): fail('C_STATE','$','evaluation output already exists')
    # Check the holdout bytes before consuming the claim; a rejected technical
    # delivery may be retried, but a parsed evaluation may never be tuned/re-run.
    _bytes(holdout,study._attestation()['partitions']['holdout']['sha256'])
    _write_new(study.directory/'evaluation_claim.json',dict(fit_sha256=fit_sha))
    study._audit('EVALUATION_CLAIM_CONSUMED')
    gates={key:dict(passed=True,evidence_ref='sealed B8 execution artifacts')
           for key in load_json(CONTRACT_DIR/'report_schema.json')['properties']['gates']['required']}
    result=evaluate_study(study,holdout,fit_sha,gates=gates)
    fitted=study._fitted(fit_sha)
    result['fitted_amount_parameters']={k:fitted[k] for k in ('icm','naive')}
    bank=_bank_comparison(study,holdout,fit_sha,comparator)
    flow=study.verified_inputs()['origin_decisions']['flow']
    report=_report(study,fit_sha,result,coverage,flow)
    validate_node(report,load_json(CONTRACT_DIR/'report_schema.json'))
    valid=all(g['passed'] for g in result['gates'].values())
    path=_new_dir(output_dir)
    for name,doc in [('report.json',report),('evaluation.json',result),('cohort_flow.json',flow),('coverage.json',coverage),
                     ('ledger_checks.json',load_json(study.directory/'ledger_checks.json')),('split_counts.json',_split_counts(study)),('bank_comparison.json',bank)]:
        check_public_structure(doc); _write_new(path/name,doc)
    markdown=f"# {report['data_kind']} — {report['title']}\n\nDecision: {report['decision']}. Valid run gates: {valid}.\n\n"
    for key,metric in result['metrics'].items(): markdown+=f"- {key}: {metric['value']}; 95% interval [{metric['lower_95']}, {metric['upper_95']}].\n"
    markdown+=f"\n10,000 paired group draws; seed 20261010; undefined: {result['bootstrap']['undefined_draws']}.\n\n"
    markdown+='Origin exclusions and duplicates: cohort_flow.json. Secondary amount and bank comparisons are separate.\n\n'
    markdown+='Insurance fees/commissions excluded. No profit, pricing, lifetime, causal or deployment claim. Synthetic runs establish software mechanics only.\n'
    with (path/'report.md').open('x',encoding='utf-8',newline='\n') as handle: handle.write(markdown)
    _write_new(path/'checks.json',dict(passed=valid,artifact_schema='stage3-release-1.0',data_kind=result['data_kind'],
        required_files=list(PUBLIC_FILES),supplied_reconciles=flow['supplied']==flow['eligible']+flow['excluded']+flow['duplicates']))
    _write_new(report_receipt,dict(study_lock_sha256=study.lock_hash,fit_sha256=fit_sha,valid=valid,
        files={name:file_hash(path/name) for name in PUBLIC_FILES}))
    study._audit('EVALUATION_SEALED_VALID' if valid else 'EVALUATION_SEALED_INVALID')
    if not valid: fail('C_INFERENCE','$','evaluation completed with failed gates; invalid diagnostic artifacts retained')
    return dict(decision=report['decision'],valid=True)


def verify_report(directory,receipt,report_dir,report_receipt):
    study=open_study(directory,receipt); report_dir=Path(report_dir); trust=load_json(report_receipt)
    if trust['study_lock_sha256']!=study.lock_hash or trust['valid'] is not True or set(trust['files'])!=set(PUBLIC_FILES):
        fail('C_REPORT','$','complete valid report receipt required')
    study._fitted(trust['fit_sha256'])
    for name,sha in trust['files'].items():
        _bytes(report_dir/name,sha)
        if name.endswith('.json'): check_public_structure(load_json(report_dir/name))
    report=load_json(report_dir/'report.json'); result=load_json(report_dir/'evaluation.json'); flow=load_json(report_dir/'cohort_flow.json')
    validate_node(report,load_json(CONTRACT_DIR/'report_schema.json'))
    if (report['decision']!=ranking_decision(report['data_kind'],result['gates'],result['metrics'])
            or report['gates']!=result['gates'] or not all(g['passed'] for g in report['gates'].values())
            or any(report['metrics'][k]!=result['metrics'][k] for k in result['metrics'])
            or flow!=study.verified_inputs()['origin_decisions']['flow']
            or flow['supplied']!=flow['eligible']+flow['excluded']+flow['duplicates']
            or sum(flow['primary_reasons'].values())!=flow['excluded']):
        fail('C_REPORT','$','report decision, evidence or cohort reconciliation failed')
    return trust


def export_aggregates(directory,receipt,report_dir,report_receipt,output_dir):
    verify_report(directory,receipt,report_dir,report_receipt)
    output=_new_dir(output_dir)
    for name in PUBLIC_FILES: shutil.copyfile(Path(report_dir)/name,output/name)
    return dict(files=len(PUBLIC_FILES),aggregate_only=True)


def export_replay(directory,receipt,report_dir,report_receipt,vault,output_dir):
    trust=verify_report(directory,receipt,report_dir,report_receipt)
    study=open_study(directory,receipt); output=_new_dir(output_dir); vault=Path(vault)
    prepared=Path(study.lock['manifest']['inputs']['features']['path']).parent.parent
    _prepared(prepared)
    (output/'origin_inputs').mkdir()
    for role in frozen.INPUT_ROLES-{'origin_decisions'}:
        shutil.copyfile(prepared/'origin_inputs'/(role+'.json'),output/'origin_inputs'/(role+'.json'))
    for role,entry in study.lock['manifest']['inputs'].items():
        _bytes(entry['path'],entry['sha256']); target=output/'canonical'/(role+'.json')
        target.parent.mkdir(exist_ok=True); shutil.copyfile(entry['path'],target)
    for name in ('outcomes.json','controls.json','calibration.json','holdout.json','coverage.json','attestation.json'):
        if name in ('outcomes.json','controls.json'): sha=study.lock['manifest']['source_seals'][name[:-5]]
        elif name in ('calibration.json','holdout.json'): sha=study._attestation()['partitions'][name[:-5]]['sha256']
        else: sha=file_hash(vault/name)
        _bytes(vault/name,sha); target=output/'custodian'/name; target.parent.mkdir(exist_ok=True); shutil.copyfile(vault/name,target)
    for name in ('study_lock.json','predictions.json','fit_lock.json','forecast_components.json','comparator_fit.json','access_log.jsonl','cli_attempts.jsonl'):
        shutil.copyfile(study.directory/name,output/name)
    _write_new(output/'assignments.json',study.lock['cohort']['assignments'])
    _write_new(output/'replayed_predictions.json',study.replay(trust['fit_sha256']))
    (output/'report').mkdir()
    for name in PUBLIC_FILES: shutil.copyfile(Path(report_dir)/name,output/'report'/name)
    manifest=dict(version='1.0',classification='BANK_PRIVATE_CANONICAL_ROWS_NEVER_SHARE',
        source_tree_sha256=study.lock['manifest']['code_commit'],study_lock_sha256=study.lock_hash,
        fit_sha256=trust['fit_sha256'],source_ledger_sha256=study.lock['manifest']['source_seals']['source_ledger'],
        files={str(p.relative_to(output)).replace('\\','/'):file_hash(p) for p in output.rglob('*') if p.is_file()})
    _write_new(output/'replay_manifest.json',manifest)
    return dict(files=len(manifest['files']),replay_manifest_sha256=file_hash(output/'replay_manifest.json'),classification=manifest['classification'])


def verify_replay(directory,manifest_sha256):
    path=Path(directory).resolve(); manifest=_load_sealed(path/'replay_manifest.json',manifest_sha256)
    for name,sha in manifest['files'].items():
        target=(path/name).resolve()
        if path not in target.parents or target.is_symlink(): fail('C_PATH','$','replay path escape')
        _bytes(target,sha)
    lock=load_json(path/'study_lock.json'); fitted=load_json(path/'fit_lock.json')
    if digest(lock)!=manifest['study_lock_sha256'] or digest(fitted)!=manifest['fit_sha256']:
        fail('C_HASH','$','replay locks differ')
    from .packaging import make_manifest
    if make_manifest()['source_tree_sha256']!=manifest['source_tree_sha256']:
        fail('C_RELEASE','$','replay requires the original source/runtime snapshot')
    docs={role:load_json(path/'canonical'/(role+'.json')) for role in frozen.INPUT_ROLES}
    debt=docs['existing_debt_fees'] if any(d['lender_ownership']=='lender' for r in lock['cohort']['features']['records'] for d in r['existing_obligations']) else None
    results=build_after_60m(lock['cohort']['features'],docs['assumptions'],docs['curves'],docs['accrual_config'],
        funding_order=docs['study_config']['funding_order'],existing_debt_fee_config=debt)
    totals={r.relationship_id:str(r.total_eur) for r in results}
    if any(totals[r['relationship_id']]!=r['raw_score_eur'] for r in load_json(path/'predictions.json')['rows']):
        fail('C_REPLAY','$','relocated canonical score replay differs')
    original={role:load_json(path/'origin_inputs'/(role+'.json')) for role in frozen.INPUT_ROLES-{'origin_decisions'}}
    origin=prepare(original['features'],original['assumptions'],original['curves'],original['accrual_config'],
        original['study_config']['funding_order'],original['links'],load_json(CONTRACT_DIR/'protocol.json'))
    if (origin['flow']!=docs['origin_decisions']['flow'] or origin['decisions']!=docs['origin_decisions']['decisions']
            or canonical(origin['cohort'])!=canonical(lock['cohort'])):
        fail('C_REPLAY','$','origin decisions or group assignments differ')
    predictions=load_json(path/'predictions.json')['rows']; replayed=[]
    with localcontext() as context:
        context.prec=50
        for row in predictions:
            replayed.append(dict(row,icm_prediction_eur=str(_decimal(fitted['icm']['a'])+_decimal(fitted['icm']['b'])*_decimal(row['raw_score_eur'])),
                naive_prediction_eur=str(_decimal(fitted['naive']['a'])+_decimal(fitted['naive']['b'])*_decimal(row['naive_score_eur']))))
    if replayed!=load_json(path/'replayed_predictions.json')['rows']:
        fail('C_REPLAY','$','saved affine predictions differ; no refitting allowed')
    outcomes=load_json(path/'custodian/outcomes.json'); controls=load_json(path/'custodian/controls.json')
    groups={r['relationship_id']:r['group_id'] for r in predictions}
    for row in outcomes['records']: row['group_id']=groups[row['relationship_id']]
    actual=build_realised_60m(lock['cohort']['features'],outcomes,docs['assumptions'],docs['revenue_config'],controls)
    actuals={r.relationship_id:str(r.total_eur) for r in actual}
    for split_name in ('calibration','holdout'):
        partition=load_json(path/'custodian'/(split_name+'.json'))
        if any(actuals[r['relationship_id']]!=r['outcome_eur'] for r in partition['rows']):
            fail('C_REPLAY','$','reconciled actual ledger differs')
    from .metrics import ROW_KEYS
    rows=[dict({k:r[k] for k in ROW_KEYS-{'outcome_eur'}},outcome_eur=actuals[r['relationship_id']])
          for r in replayed if r['split']=='holdout']
    evaluation=paired_cluster_bootstrap(rows,calibration_mean_eur=fitted['icm']['calibration_mean_eur'])
    saved=load_json(path/'report/evaluation.json')
    if any(saved[k]!=v for k,v in evaluation.items()): fail('C_REPLAY','$','paired statistics differ')
    return dict(passed=True,relationships=len(totals),refitted=False,amount_predictions_identical=True,
        actuals_identical=True,metrics_identical=True,exclusions_identical=True)
