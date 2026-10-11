"""B8 release boundaries; all examples are generated synthetic records."""
import copy
import importlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'backend/data/back-test'))


@pytest.fixture
def api():
    assert (ROOT/'backend/data/back-test/stage3/workflow.py').is_file(), 'B8 missing: fail-closed release workflow'
    return importlib.import_module('stage3.workflow')


@pytest.fixture
def intake():
    assert (ROOT/'backend/data/back-test/stage3/intake.py').is_file(), 'B8 missing: counted origin intake'
    return importlib.import_module('stage3.intake')


def inputs():
    from tests.stage3.test_revenue import inputs as original
    return original()


def test_cli_is_present_and_invalid_commands_fail():
    cli = ROOT/'backend/data/back-test/stage3_study.py'
    assert cli.is_file(), 'B8 missing: executable CLI'
    for args in ([], ['unknown'], ['score'], ['verify-release', '--manifest', 'absent']):
        run = subprocess.run([sys.executable, '-B', str(cli), *args], capture_output=True, text=True)
        assert run.returncode != 0
        assert 'Traceback' not in run.stderr


def test_all_origin_reasons_and_strata_are_counted(intake):
    f,a,p,c = inputs()
    f['records'][0].update(country='NL', currency='USD')
    f['records'][1]['income'].pop('regular_net_eur')
    result = intake.classify(f,a,p,c,'lender_first')
    flow = result['flow']
    assert flow['supplied'] == 3 and flow['eligible'] == 1 and flow['excluded'] == 2
    assert flow['all_reasons']['E_COUNTRY'] == flow['all_reasons']['E_CURRENCY'] == 1
    assert flow['primary_reasons']['E_COUNTRY'] == 1
    assert flow['all_reasons']['E_REQUIRED'] == 1
    assert sum(s['supplied'] for s in flow['strata']) == 3
    assert sum(flow['primary_reasons'].values()) == flow['excluded']
    assert set(flow['all_reasons']) == {r['code'] for r in intake.rules()}


@pytest.mark.parametrize('change,reason', [
    ('income','E_REQUIRED'), ('funds','E_OWN_FUNDS_INSUFFICIENT'),
    ('term','E_TERM_DEPOSIT'), ('payment','E_REPAYMENT'), ('age','E_AGE'),
    ('origin','E_ORIGIN_SOURCE'), ('household','E_HOUSEHOLD'),
    ('debt','E_OBLIGATION_TYPE'), ('retirement','E_RETIREMENT')])
def test_origin_failures_never_manufacture_inputs(intake,change,reason):
    f,a,p,c=inputs(); r=f['records'][0]
    if change=='income': r['income'].pop('regular_net_eur')
    if change=='funds': r['own_funds_total_eur']=1000000
    if change=='term': r['opening_balances'][0]['product_type']='term_deposit'
    if change=='payment': r['loan']['scheduled_payment_total_eur']=1
    if change=='age': r['date_of_birth']='2010-01-01'
    if change=='origin': r['income']['source_date']='2026-01-01'
    if change=='household': r['household']['expenditure_share']=.5
    if change=='debt': r['existing_obligations'][0]['rate_type']='variable'
    if change=='retirement': r['planned_retirement_within_60_months']=True
    before=copy.deepcopy(f)
    result=intake.classify(f,a,p,c,'lender_first')
    assert result['flow']['all_reasons'][reason] == 1
    assert result['flow']['eligible'] == 2 and f==before


def test_unknown_outcome_fields_are_hard_failure(intake):
    f,a,p,c=inputs(); f['records'][0]['outcome_eur']=99
    with pytest.raises(ValueError,match='C_UNKNOWN'): intake.classify(f,a,p,c,'lender_first')


def test_invalid_configuration_is_never_an_exclusion(intake):
    f,a,p,c=inputs(); a['ftp_mapping']=[]
    with pytest.raises(ValueError,match='C_CONFIG'): intake.classify(f,a,p,c,'lender_first')


def test_no_forecast_exclusion_of_negative_paths(intake):
    f,a,p,c=inputs(); r=f['records'][0]
    r['income']['regular_net_eur']=0; r['own_funds_total_eur']=0
    r['opening_balances'][0]['balance_total_eur']=0
    result=intake.classify(f,a,p,c,'lender_first')
    assert result['flow']['eligible']==3


def test_duplicate_and_later_origins_reconcile(intake):
    f,a,p,c=inputs()
    late=copy.deepcopy(f['records'][0]); late['origination_date']='2017-01-15'
    late['loan'].update(loan_id='later-loan',first_payment_date='2017-02-15')
    late['existing_obligations']=[]
    f['records'] += [copy.deepcopy(f['records'][0]),late]
    from tests.stage3.test_frozen_study import links_for,protocol
    result=intake.prepare(f,a,p,c,'lender_first',links_for(f),protocol())
    flow=result['flow']
    assert (flow['supplied'],flow['eligible'],flow['excluded'],flow['duplicates'])==(5,3,1,1)
    assert flow['primary_reasons']['E_LATER_INDEX']==1


def test_report_export_is_closed_and_rejects_added_rows(api):
    with pytest.raises(ValueError,match='C_REPORT'):
        api.check_public_structure({'rows':[{'client_id':'SECRET'}]})


def test_bundle_allowlist_rejects_data_credentials_media_and_traversal():
    module=ROOT/'backend/data/back-test/stage3/packaging.py'
    assert module.is_file(), 'B8 missing: verified code-only packaging'
    package=importlib.import_module('stage3.packaging')
    for path in ['.env','.git/config','../private.py','backend/data/back-test/hypotheekwinkel/a.json',
                 'tests/fixtures/input1.json','demo.mp4','client.csv']:
        assert not package.allowed_path(path)


def test_executable_offline_rehearsal_exists():
    assert (ROOT/'release/rehearse.py').is_file(), 'B8 missing: fresh-directory offline rehearsal'


def test_component_export_serializes_immutable_ledger(api):
    from stage3.revenue import build_after_60m
    f,a,p,c=inputs()
    ledger=build_after_60m(f,a,p,c)
    exported=api._plain(ledger)
    json.dumps(exported,allow_nan=False)
    assert len(exported)==3 and len(exported[0]['months'])==60
    assert exported[0]['total_eur']==str(ledger[0].total_eur)


def test_scope_failure_does_not_hide_other_origin_reasons(intake):
    f,a,p,c=inputs(); r=f['records'][0]
    r.update(country='NL',date_of_birth='2010-01-01')
    r['income']['source_date']='2026-01-01'
    result=intake.classify(f,a,p,c,'lender_first')
    assert result['flow']['all_reasons']['E_AGE']==1
    assert result['flow']['all_reasons']['E_ORIGIN_SOURCE']==1


def test_prepared_counts_cannot_be_resealed_without_reclassification(api,tmp_path):
    import hashlib
    api.intake(ROOT/'tests/fixtures/stage3/rehearsal/delivery.json',tmp_path/'prepared')
    path=tmp_path/'prepared/cohort_flow.json'
    flow=json.loads(path.read_text()); flow['excluded']=0
    path.write_text(json.dumps(flow))
    seal_path=tmp_path/'prepared/prepared_seal.json'; seal=json.loads(seal_path.read_text())
    seal['files']['cohort_flow.json']=hashlib.sha256(path.read_bytes()).hexdigest()
    seal_path.write_text(json.dumps(seal))
    with pytest.raises(ValueError,match='C_COHORT'):
        api.split(tmp_path/'prepared',tmp_path/'split.json')


def test_valid_prepared_graph_survives_json_roundtrip(api,tmp_path):
    api.intake(ROOT/'tests/fixtures/stage3/rehearsal/delivery.json',tmp_path/'prepared')
    result=api.split(tmp_path/'prepared',tmp_path/'split.json')
    assert result==dict(groups=20,relationships=30)


def test_full_fresh_offline_bundle_and_relocated_replay(tmp_path):
    from stage3.packaging import build_bundle,file_hash
    import importlib.util
    spec=importlib.util.spec_from_file_location('b8_rehearsal',ROOT/'release/rehearse.py')
    runner=importlib.util.module_from_spec(spec); spec.loader.exec_module(runner)
    manifest=ROOT/'release/stage3_manifest.json'; digest=file_hash(manifest)
    bundle=tmp_path/'release.zip'; build_bundle(bundle,manifest,digest)
    result=runner.rehearse(bundle,tmp_path/'offline',digest)
    assert result['injected_failures']>=25 and result['passed']
    replay=tmp_path/'offline/private-replay'
    assert (replay/'origin_inputs/features.json').is_file()
    from stage3.workflow import verify_replay
    proof=verify_replay(replay,file_hash(replay/'replay_manifest.json'))
    assert proof['amount_predictions_identical'] and proof['actuals_identical']
    assert proof['metrics_identical'] and proof['exclusions_identical']


def test_missing_field_does_not_hide_independent_origin_reasons(intake):
    f,a,p,c=inputs(); r=f['records'][0]
    r['income'].pop('regular_net_eur'); r['date_of_birth']='2010-01-01'
    r['own_funds_total_eur']=1000000
    result=intake.classify(f,a,p,c,'lender_first')
    assert set(result['decisions'][0]['reasons'])=={'E_REQUIRED','E_AGE','E_OWN_FUNDS_INSUFFICIENT'}


def test_comparator_must_match_an_actual_origin(api):
    base=ROOT/'tests/fixtures/stage3/rehearsal/inputs'
    source=json.loads((base/'source_manifest.json').read_text())
    f=json.loads((base/'features.json').read_text()); mapping=json.loads((base/'bank_mapping.json').read_text())
    mapping['bank_comparator_status']='eur_forecast'
    source['bank_comparator']=dict(status='eur_forecast',version='SYNTHETIC-v1',training_cutoff='2014-01-01',
        target='lender_only_60m_excluding_insurance',records=[dict(relationship_id=f['records'][0]['relationship_id'],
            origin_date='2015-01-01',as_of_date='2015-01-01',value=123)])
    with pytest.raises(ValueError,match='C_COMPARATOR'): api.validate_source(source,f,mapping)


@pytest.mark.parametrize('status',['eur_forecast','ranking_score_prespecified_affine'])
def test_bank_comparator_subset_is_secondary_and_paired(api,monkeypatch,status):
    predictions=[dict(relationship_id=f'p{i}',client_id=f'p{i}',origination_date='2016-01-15',
        group_id=f'g{i}',vintage=2016,split='holdout',raw_score_eur=str(i+1),naive_score_eur='1',
        icm_prediction_eur=str(2*(i+1))) for i in range(4)]
    bank=dict(status=status,records=[dict(relationship_id=f'p{i}',origin_date='2016-01-15',value=i+1) for i in range(3)])
    class Study:
        def verified_inputs(self): return {'source_manifest':{'bank_comparator':bank}}
        def replay(self,_): return {'rows':copy.deepcopy(predictions)}
        def holdout(self,*_): return {f'p{i}':{'outcome_eur':str(2*(i+1))} for i in range(4)}
        def _fitted(self,_): return {'icm':{'calibration_mean_eur':'2'}}
    seen={}
    def bootstrap(rows,**kwargs):
        seen['rows']=rows; return {'draws':10000}
    monkeypatch.setattr(api,'paired_cluster_bootstrap',bootstrap)
    result=api._bank_comparison(Study(),None,None,dict(fit=None if status=='eur_forecast' else dict(a='0',b='2')))
    assert result['subset_rows']==3 and result['missing_holdout_rows']==1 and result['primary_cohort_unchanged']
    assert len(predictions)==4 and [r['relationship_id'] for r in seen['rows']]==['p0','p1','p2']
    assert [r['naive_prediction_eur'] for r in seen['rows']]==(['1','2','3'] if status=='eur_forecast' else ['2','4','6'])


def test_runbook_powershell_phases_execute(tmp_path):
    import shutil
    from stage3.packaging import file_hash
    runner=ROOT/'release/run_stage3.ps1'; study=tmp_path/'bank'
    study.mkdir(); (study/'receipts').mkdir()
    shutil.copytree(ROOT/'tests/fixtures/stage3/rehearsal',study/'delivery')
    shutil.copytree(study/'delivery/custodian',study/'custodian')
    sha=file_hash(ROOT/'release/stage3_manifest.json')
    for phase in ('analyst-origin','custodian-outcomes','analyst-fit','custodian-evaluate'):
        run=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass',
            '-File',str(runner),'-StudyDir',str(study),'-ReleaseSha256',sha,'-Python',sys.executable,'-Phase',phase,
            '-CustodianRef','SYNTHETIC-CUSTODIAN'],
            capture_output=True,text=True)
        assert run.returncode==0,run.stdout+run.stderr
    assert json.loads((study/'report/checks.json').read_text())['passed']
    assert (study/'share/report.json').is_file() and (study/'private-replay/assignments.json').is_file()


def test_runtime_lock_is_semantic_not_just_an_opaque_file(monkeypatch,tmp_path):
    from stage3 import packaging
    original=packaging.load_json
    def changed(path):
        doc=original(path)
        if str(path).endswith('requirements-stage3.lock'):
            doc['runtime']['python']='incorrect interpreter'
        return doc
    monkeypatch.setattr(packaging,'load_json',changed)
    with pytest.raises(ValueError,match='C_RELEASE'): packaging.make_manifest()


def test_failed_cli_attempts_are_logged_without_rows(tmp_path):
    study=tmp_path/'study'; study.mkdir()
    (study/'study_lock.json').write_text('{}')
    run=subprocess.run([sys.executable,'-I','-S','-B',str(ROOT/'backend/data/back-test/stage3_study.py'),
        'score','--study',str(study),'--receipt',str(tmp_path/'missing.json')],capture_output=True,text=True)
    assert run.returncode!=0
    log=study/'cli_attempts.jsonl'
    assert log.is_file(), 'failed technical attempts must leave structural audit evidence'
    event=json.loads(log.read_text())
    assert event['command']=='score' and event['exit_code']==2 and event['error_code']=='C_IO'
    assert set(event)=={'utc','command','exit_code','error_code'}
