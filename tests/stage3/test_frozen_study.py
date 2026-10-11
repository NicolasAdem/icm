"""B6: synthetic identities, seals and calibration; no partner data access."""
import copy
from decimal import Decimal as D
import hashlib
import importlib
import json
from pathlib import Path
import random
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend/data/back-test'))
from stage3.validate import ContractError


@pytest.fixture
def api():
    assert (ROOT / 'backend/data/back-test/stage3/frozen_study.py').is_file(), (
        'B6 missing: verified dependency freeze, separated labels and single-fit lifecycle')
    return importlib.import_module('stage3.frozen_study')


@pytest.fixture
def grouping():
    assert (ROOT / 'backend/data/back-test/stage3/grouping.py').is_file(), (
        'B6 missing: transitive identities, earliest index and fixed grouped split')
    return importlib.import_module('stage3.grouping')


def read(name):
    return json.loads((ROOT / 'tests/fixtures/stage3' / name).read_text())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    return path


def links_for(features):
    rows = []
    for r in features['records']:
        entities = [('relationship', r['relationship_id'], [r['client_id']]),
                    ('loan', r['loan']['loan_id'], r['loan']['borrower_ids'])]
        entities += [('account', a['account_id'], a['holder_ids'])
                     for a in r['opening_balances'] if a['holding_status'] == 'held']
        entities += [('loan', a['obligation_id'], a['borrower_ids'])
                     for a in r['existing_obligations']]
        for kind, entity, people in entities:
            for person in people:
                row = dict(kind=kind, entity_id=entity, client_id=person,
                           origin_date=r['origination_date'], as_of_date=r['origination_date'])
                if row not in rows:
                    rows.append(row)
    return dict(version='1.0', data_kind='SYNTHETIC', records=rows)


def protocol():
    return json.loads((ROOT / 'config/stage3/protocol.json').read_text())


def bundle(tmp_path, api):
    # Reuse B5's independently reconciled, entirely fabricated monthly source.
    from tests.stage3.test_revenue import actual_fixture, inputs
    f, o, a, rc, controls = actual_fixture()
    _, _, pc, ac = inputs()
    ledger = b'B6 fabricated independent source ledger, not bank data\n'
    source_hash = hashlib.sha256(ledger).hexdigest()
    o['source_ledger_sha256'] = controls['source_ledger_sha256'] = source_hash
    inputs_dir = tmp_path / 'input'
    mapping = json.loads((ROOT/'config/stage3/bank_mapping.json').read_text())
    mapping.update({k: 'SYNTHETIC-ONLY' for k in mapping if k != 'schema_version'})
    mapping.update(bank_id='SYN-BANK', extraction_date='2026-10-10',
                   outcome_component_mapping={k: 'SYNTHETIC-ONLY' for k in o['records'][0]['months'][0]
                                              if k.endswith('_eur')},
                   bank_comparator_status='unavailable')
    docs = dict(features=f, links=links_for(f), assumptions=a, curves=pc,
                accrual_config=ac, revenue_config=rc,
                existing_debt_fees=dict(source_reference='SYNTHETIC-ONLY', schedules=[]),
                bank_mapping=mapping,
                source_manifest=dict(data_kind='SYNTHETIC', source='fabricated'),
                origin_decisions=dict(data_kind='SYNTHETIC', eligible=3, excluded=0),
                study_config=dict(version='1.0',funding_order='lender_first',source_reference='SYNTHETIC'))
    paths = {role: write(inputs_dir/(role+'.json'), doc) for role, doc in docs.items()}
    custodian = tmp_path/'custodian-source'
    paths_out = dict(outcomes=write(custodian/'outcomes.json', o),
                     controls=write(custodian/'controls.json', controls),
                     source_ledger=custodian/'ledger.bin')
    paths_out['source_ledger'].write_bytes(ledger)
    source_seals = {role: hashlib.sha256(path.read_bytes()).hexdigest()
                    for role, path in paths_out.items()}
    manifest = api.build_manifest(ROOT, paths, code_commit='d'*40, source_seals=source_seals)
    return manifest, paths, paths_out


def frozen(tmp_path, api):
    manifest, paths, sources = bundle(tmp_path, api)
    study = api.FrozenStudy.freeze(tmp_path/'study', manifest, api.digest(manifest))
    return study, paths, sources


def prepared(tmp_path, api):
    study, paths, sources = frozen(tmp_path, api)
    study.score()
    attestation = api.prepare_outcomes(study, sources, tmp_path/'protected-vault',
                                       custodian_ref='SYNTHETIC-CUSTODIAN')
    study.accept_attestation(attestation, api.digest(attestation))
    return study, tmp_path/'protected-vault', paths, sources


def test_transitive_chain_including_excluded_bridge_and_repeats(grouping):
    f, a = read('features.valid.json'), read('path_assumptions.synthetic.json')
    links = links_for(f)
    # P1--excluded person--P2; P2--P3 already share an origination.
    for loan, people in [('bridge-a', ['SYN-P1', 'EXCLUDED']),
                         ('bridge-b', ['EXCLUDED', 'SYN-P2'])]:
        for person in people:
            links['records'].append(dict(kind='loan', entity_id=loan, client_id=person,
                origin_date='2019-01-01', as_of_date='2019-01-01'))
    late = copy.deepcopy(f['records'][0])
    late['origination_date'] = '2017-01-15'
    late['loan'].update(loan_id='later-loan', first_payment_date='2017-02-15')
    late['existing_obligations'] = []
    f['records'] += [late, copy.deepcopy(f['records'][0])]
    links['records'] += [r for r in links_for(dict(records=[late]))['records'] if r not in links['records']]
    result = grouping.prepare_cohort(f, a, links, protocol())
    assert len(result['groups']) == 1
    assert len(result['features']['records']) == 3
    assert result['groups'][0]['vintage'] == 2016
    assert len({r['group_id'] for r in result['features']['records']}) == 1
    assert result['index_counts'] == {'input_rows': 5, 'duplicates': 1, 'later_originations': 1, 'index_rows': 3}
    assert next(r for r in result['features']['records'] if r['client_id']=='SYN-P1')['origination_date']=='2016-01-15'
    for seed in range(5):
        random.Random(seed).shuffle(f['records'])
        random.Random(seed).shuffle(links['records'])
        assert grouping.prepare_cohort(f, a, links, protocol()) == result


def test_joint_rows_and_duplicate_records_cannot_cross_split(grouping):
    f, a = read('features.valid.json'), read('path_assumptions.synthetic.json')
    f['records'] += copy.deepcopy(f['records'])
    result = grouping.prepare_cohort(f, a, links_for(f), protocol())
    assert len(result['features']['records']) == 3
    assert len(result['groups']) == 2
    assignments = {row['relationship_id']: row for row in result['assignments']}
    assert assignments['SYN-R2']['split'] == assignments['SYN-R3']['split']
    assert assignments['SYN-R2']['group_id'] == assignments['SYN-R3']['group_id']


def test_fixed_hash_sort_floor_halves_and_odd_alternation(grouping):
    groups = [dict(group_id=f'g-{year}-{i}', vintage=year) for year,n in
              [(2016,3),(2017,2),(2018,5),(2019,1)] for i in range(n)]
    actual = grouping.split_groups(groups, protocol())
    expected = {}
    odd = 'calibration'
    for year in (2016,2017,2018,2019):
        ordered = sorted([g['group_id'] for g in groups if g['vintage']==year],
            key=lambda g:(hashlib.sha256(('ICM-STAGE3-BE60-20261010-v1:'+g).encode()).hexdigest(),g))
        half=len(ordered)//2
        expected.update({g:'calibration' for g in ordered[:half]})
        expected.update({g:'holdout' for g in ordered[half:half*2]})
        if len(ordered)%2:
            expected[ordered[-1]]=odd
            odd = 'holdout' if odd=='calibration' else 'calibration'
    assert actual == expected
    assert sum(v=='calibration' for v in actual.values()) == 6
    assert grouping.split_groups(list(reversed(groups)), protocol()) == actual


@pytest.mark.parametrize('change', ['missing_link','future_link','label_link','relationship_alias','conflicting_duplicate'])
def test_identity_and_origin_boundary_fail_closed(grouping, change):
    f, a = read('features.valid.json'), read('path_assumptions.synthetic.json')
    links = links_for(f)
    if change=='missing_link': links['records'].pop(0)
    if change=='future_link': links['records'][0]['as_of_date']='2020-01-01'
    if change=='label_link': links['records'][0]['defaulted']=True
    if change=='relationship_alias':
        twin=copy.deepcopy(f['records'][0]); twin['relationship_id']='ANOTHER'; f['records'].append(twin)
    if change=='conflicting_duplicate':
        twin=copy.deepcopy(f['records'][0]); twin['income']['regular_net_eur']+=1; f['records'].append(twin)
    with pytest.raises(ContractError): grouping.prepare_cohort(f,a,links,protocol())


@pytest.mark.parametrize('change', ['salt','fraction','vintage_order'])
def test_frozen_split_protocol_cannot_be_searched(grouping, change):
    p=protocol()
    p['split'][{'salt':'salt','fraction':'calibration_fraction','vintage_order':'vintage_order'}[change]] = (
        'another-salt' if change=='salt' else .7 if change=='fraction' else [2019,2018,2017,2016])
    with pytest.raises(ContractError, match='C_PROTOCOL'):
        grouping.split_groups([dict(group_id='g',vintage=2016)],p)


@pytest.mark.parametrize('role', ['features','links','assumptions','curves','accrual_config',
    'revenue_config','existing_debt_fees','bank_mapping','source_manifest','origin_decisions','study_config'])
def test_every_input_dependency_is_required_and_checked_before_scoring(api,tmp_path,role,monkeypatch):
    study, paths, _ = frozen(tmp_path,api)
    paths[role].write_text('{}')
    monkeypatch.setattr(api,'build_after_60m',lambda *a,**k: pytest.fail('scoring ran before hash gate'))
    with pytest.raises(ContractError,match='C_HASH'): study.score()
    assert not (tmp_path/'study/predictions.json').exists()


@pytest.mark.parametrize('change', ['missing_hash','missing_code','missing_schema','missing_commit','missing_source_seal','changed_runtime'])
def test_manifest_completeness_is_not_optional(api,tmp_path,change):
    manifest,_,_=bundle(tmp_path,api)
    if change=='missing_hash': manifest['inputs']['curves'].pop('sha256')
    if change=='missing_code': manifest['code'].pop(next(iter(manifest['code'])))
    if change=='missing_schema': manifest['contracts'].pop('config/stage3/feature_schema.json')
    if change=='missing_commit': manifest['code_commit']=''
    if change=='missing_source_seal': manifest['source_seals'].pop('source_ledger')
    if change=='changed_runtime': manifest['runtime']['python']='0.0.0'
    with pytest.raises(ContractError):
        api.FrozenStudy.freeze(tmp_path/'study',manifest,api.digest(manifest))


def test_missing_file_and_wrong_external_seal_fail(api,tmp_path):
    manifest,paths,_=bundle(tmp_path,api)
    with pytest.raises(ContractError,match='C_HASH'):
        api.FrozenStudy.freeze(tmp_path/'bad',manifest,'0'*64)
    paths['curves'].unlink()
    with pytest.raises(ContractError,match='C_HASH'):
        api.FrozenStudy.freeze(tmp_path/'study',manifest,api.digest(manifest))


def test_scoring_has_no_outcome_access_and_uses_actual_b5_score(api,tmp_path,monkeypatch):
    study,_,sources=frozen(tmp_path,api)
    original=Path.open
    def guard(path,*args,**kwargs):
        assert path.resolve() not in {p.resolve() for p in sources.values()}, 'label access during scoring'
        return original(path,*args,**kwargs)
    monkeypatch.setattr(Path,'open',guard)
    result=study.score()
    from stage3.revenue import build_after_60m
    inputs=study.verified_inputs()
    reference=build_after_60m(study.lock['cohort']['features'],inputs['assumptions'],inputs['curves'],inputs['accrual_config'])
    expected={r.relationship_id:r.total_eur for r in reference}
    assert {r['relationship_id']:D(r['raw_score_eur']) for r in result['rows']}==expected
    assert all('outcome' not in r for r in result['rows'])
    with pytest.raises(ContractError,match='C_STATE'): study.score()


@pytest.mark.parametrize('role',['source_ledger','outcomes','controls'])
def test_custodian_checks_source_seals_before_label_construction(api,tmp_path,role,monkeypatch):
    study,_,sources=frozen(tmp_path,api); study.score()
    sources[role].write_bytes(b'changed')
    monkeypatch.setattr(api,'build_realised_60m',lambda *a,**k: pytest.fail('unsealed actuals processed'))
    with pytest.raises(ContractError,match='C_HASH'):
        api.prepare_outcomes(study,sources,tmp_path/'vault',custodian_ref='SYNTHETIC')


def test_partitions_exact_group_membership_and_separate_protected_storage(api,tmp_path):
    study,vault,_,_=prepared(tmp_path,api)
    calibration=json.loads((vault/'calibration.json').read_text())
    holdout=json.loads((vault/'holdout.json').read_text())
    assert {r['group_id'] for r in calibration['rows']}.isdisjoint(r['group_id'] for r in holdout['rows'])
    assert len(calibration['rows'])+len(holdout['rows'])==3
    assert not list((tmp_path/'study').glob('*outcomes*'))
    with pytest.raises(ContractError,match='C_STATE'): study.holdout(vault/'holdout.json', '0'*64)
    with pytest.raises(ContractError,match='C_ACCESS'): study.fit(vault/'holdout.json')


def test_holdout_is_never_opened_by_fit_and_second_fit_refused_after_reload(api,tmp_path,monkeypatch):
    study,vault,_,_=prepared(tmp_path,api)
    original=Path.open
    def guard(path,*args,**kwargs):
        assert path.resolve() != (vault/'holdout.json').resolve(), 'holdout opened by fit'
        return original(path,*args,**kwargs)
    monkeypatch.setattr(Path,'open',guard)
    fitted=study.fit()
    assert D(fitted['icm']['b'])>=0
    assert fitted['attestation_sha256']==api.digest(json.loads((tmp_path/'study/attestation.json').read_text()))
    reopened=api.FrozenStudy.open(tmp_path/'study',study.lock_hash)
    with pytest.raises(ContractError,match='C_STATE'): reopened.fit()
    replay=reopened.replay(api.digest(fitted))
    assert len(replay['rows'])==3
    assert replay==study.replay(api.digest(fitted))


@pytest.mark.parametrize('scores,targets,expected', [
    ([1,2,3],[3,5,7],('1','2')),
    ([1,2,3],[7,5,3],('5','0')),
    ([4,4,4],[1,5,9],('5','0')),
    ([1,2,3],[1,1,4],('-1','1.5')),
    ([1],[8],('8','0')),
])
def test_nonnegative_affine_matches_closed_form(api,scores,targets,expected):
    fit=api.constrained_affine(scores,targets)
    assert (D(fit['a']),D(fit['b']))==tuple(map(D,expected))
    assert D(fit['calibration_mean_eur'])==sum(map(D,targets))/len(targets)


@pytest.mark.parametrize('bad',[[],[float('nan')],[float('inf')],[True]])
def test_affine_refuses_invalid_numbers(api,bad):
    with pytest.raises(ContractError): api.constrained_affine(bad,[1]*len(bad))


def test_coefficients_use_exact_calibration_join_not_order_or_holdout(api,tmp_path):
    study,vault,_,_=prepared(tmp_path,api)
    scores=json.loads((tmp_path/'study/predictions.json').read_text())
    cal=json.loads((vault/'calibration.json').read_text())
    expected=api.constrained_affine(
        [next(s['raw_score_eur'] for s in scores['rows'] if s['relationship_id']==r['relationship_id']) for r in cal['rows']],
        [r['outcome_eur'] for r in cal['rows']])
    # Any holdout bytes (even unavailable/corrupt bytes) cannot influence fit.
    (vault/'holdout.json').write_text('unavailable until custodian evaluation')
    fitted=study.fit()
    assert fitted['icm']==expected
    with pytest.raises(ContractError,match='C_HASH'): study.holdout(vault/'holdout.json',api.digest(fitted))


def test_changed_calibration_partition_and_tampered_fit_are_refused(api,tmp_path):
    study,vault,_,_=prepared(tmp_path,api)
    released=tmp_path/'study/calibration_released.json'
    old=released.read_bytes()
    released.write_text('{}')
    with pytest.raises(ContractError,match='C_HASH'): study.fit()
    # Failed pre-read seal check permits a logged technical retry.
    released.write_bytes(old)
    fitted=study.fit()
    changed=copy.deepcopy(fitted); changed['icm']['b']='999'
    write(tmp_path/'study/fit_lock.json',changed)
    with pytest.raises(ContractError,match='C_HASH'): study.replay(api.digest(fitted))


def test_feature_label_injection_never_reaches_score(api,tmp_path):
    manifest,paths,_=bundle(tmp_path,api)
    f=json.loads(paths['features'].read_text()); f['records'][0]['realised_revenue_eur']=999
    write(paths['features'],f)
    manifest['inputs']['features']['sha256']=hashlib.sha256(paths['features'].read_bytes()).hexdigest()
    with pytest.raises(ContractError,match='C_UNKNOWN'):
        api.FrozenStudy.freeze(tmp_path/'study',manifest,api.digest(manifest))


def test_attestation_and_fit_cannot_precede_scoring(api,tmp_path):
    study,_,_=frozen(tmp_path,api)
    with pytest.raises(ContractError,match='C_STATE'): study.fit(tmp_path/'never-open.json')
    with pytest.raises(ContractError,match='C_STATE'): study.accept_attestation({},'0'*64)


def test_custodian_rejects_vault_inside_analyst_study(api,tmp_path):
    study,_,sources=frozen(tmp_path,api); study.score()
    with pytest.raises(ContractError,match='C_ACCESS'):
        api.prepare_outcomes(study,sources,tmp_path/'study/vault',custodian_ref='SYNTHETIC')


def test_fit_refuses_any_unreleased_path_before_opening_it(api,tmp_path,monkeypatch):
    study,vault,_,_=prepared(tmp_path,api)
    original=Path.open
    def guard(path,*args,**kwargs):
        if path.resolve()==(vault/'holdout.json').resolve():
            pytest.fail('fit opened a path outside the released calibration file')
        return original(path,*args,**kwargs)
    monkeypatch.setattr(Path,'open',guard)
    with pytest.raises(ContractError,match='C_ACCESS'): study.fit(vault/'holdout.json')


def test_frozen_funding_policy_cannot_be_implicit(api,tmp_path,monkeypatch):
    manifest,paths,_=bundle(tmp_path,api)
    ac=json.loads(paths['accrual_config'].read_text())
    assert 'funding_order' not in ac
    monkeypatch.setattr(api,'build_after_60m',lambda *a,**kwargs: (
        pytest.fail('study used a scoring default instead of an explicit sealed funding order')
        if 'funding_order' not in kwargs else ()))
    study=api.FrozenStudy.freeze(tmp_path/'study',manifest,api.digest(manifest))
    # Trap before return construction; the explicit policy itself is asserted.
    with pytest.raises((KeyError, ContractError)):
        study.score()


@pytest.mark.parametrize('field',['funding_order','source_reference'])
def test_required_study_configuration_has_no_default(api,tmp_path,field):
    manifest,paths,_=bundle(tmp_path,api)
    config=json.loads(paths['study_config'].read_text()); config[field]=None
    write(paths['study_config'],config)
    manifest['inputs']['study_config']['sha256']=hashlib.sha256(paths['study_config'].read_bytes()).hexdigest()
    with pytest.raises(ContractError,match='C_CONFIG'):
        api.FrozenStudy.freeze(tmp_path/'study',manifest,api.digest(manifest))


@pytest.mark.parametrize('kind',['code','contracts'])
def test_changed_source_and_schema_hashes_refuse_execution(api,tmp_path,kind):
    manifest,_,_=bundle(tmp_path,api)
    manifest[kind][next(iter(manifest[kind]))]='0'*64
    with pytest.raises(ContractError,match='C_HASH'):
        api.FrozenStudy.freeze(tmp_path/'study',manifest,api.digest(manifest))


def test_group_vintage_uses_selected_index_not_excluded_link_year(grouping):
    f,a=read('features.valid.json'),read('path_assumptions.synthetic.json')
    for i,r in enumerate(f['records']):
        year=2019 if i==0 else 2017
        r['origination_date']=f'{year}-01-15'
        r['loan']['first_payment_date']=f'{year}-02-15'
        for debt in r['existing_obligations']: debt['first_payment_date']=f'{year}-02-15'
    links=links_for(f)
    for pid in ['SYN-P1','SYN-P2']:
        links['records'].append(dict(kind='loan',entity_id='old-excluded-origin',client_id=pid,
                                     origin_date='2016-02-01',as_of_date='2016-02-01'))
    result=grouping.prepare_cohort(f,a,links,protocol())
    assert len(result['groups'])==1
    assert result['groups'][0]['vintage']==2017
    assert all(r['vintage']==2017 for r in result['assignments'])


def test_same_day_index_tie_is_by_loan_id_not_source_order(grouping):
    f,a=read('features.valid.json'),read('path_assumptions.synthetic.json')
    extra=copy.deepcopy(f['records'][0]); extra['loan']['loan_id']='A-SAME-DAY'
    f['records'].append(extra)
    result=grouping.prepare_cohort(f,a,links_for(f),protocol())
    assert result['features']['records'][0]['loan']['loan_id']=='A-SAME-DAY'
    assert result['index_counts']['later_originations']==1
    f['records'].reverse()
    assert grouping.prepare_cohort(f,a,links_for(f),protocol())==result


def test_supplied_group_label_cannot_separate_joint_or_merge_independent_people(grouping):
    f,a=read('features.valid.json'),read('path_assumptions.synthetic.json')
    for r in f['records']: r['group_id']='untrusted-same-label'
    result=grouping.prepare_cohort(f,a,links_for(f),protocol())
    assert len(result['groups'])==2
    assert result['features']['records'][1]['group_id']==result['features']['records'][2]['group_id']


def test_valid_changes_to_holdout_outcomes_cannot_change_coefficients(api,tmp_path):
    fits=[]
    for run,change in enumerate(('none','holdout','calibration')):
        folder=tmp_path/str(run)
        manifest,paths,sources=bundle(folder,api)
        from stage3.grouping import prepare_cohort
        c=prepare_cohort(json.loads(paths['features'].read_text()),json.loads(paths['assumptions'].read_text()),
                         json.loads(paths['links'].read_text()),protocol())
        chosen={r['relationship_id'] for r in c['assignments'] if r['split']==change}
        o=json.loads(sources['outcomes'].read_text())
        controls=json.loads(sources['controls'].read_text())
        # Add EUR100 to each chosen personal outcome through the independently
        # reconciled origin-fee posting. All ledger periods remain observed.
        for r in o['records']:
            if r['relationship_id'] in chosen: r['origination_net_fees_eur']+=100
        for entry in controls['entries']:
            if entry['booking_kind']=='origination_fee' and entry['allocations'][0]['relationship_id'] in chosen:
                entry['amount_total_eur']+=100*len(entry['allocations'])
        for role,doc in [('outcomes',o),('controls',controls)]:
            write(sources[role],doc)
            manifest['source_seals'][role]=hashlib.sha256(sources[role].read_bytes()).hexdigest()
        study=api.FrozenStudy.freeze(folder/'study',manifest,api.digest(manifest)); study.score()
        att=api.prepare_outcomes(study,sources,folder/'vault',custodian_ref='SYNTHETIC')
        study.accept_attestation(att,api.digest(att))
        fits.append(study.fit())
    for family in ('icm','naive'):
        assert fits[0][family]==fits[1][family]
        assert D(fits[2][family]['b'])==D(fits[0][family]['b'])
        assert D(fits[2][family]['a'])-D(fits[0][family]['a'])==100


def test_missing_outcome_month_stops_custodian_before_either_partition_is_released(api,tmp_path):
    manifest,_,sources=bundle(tmp_path,api)
    o=json.loads(sources['outcomes'].read_text()); o['records'][-1]['months'].pop()
    write(sources['outcomes'],o)
    manifest['source_seals']['outcomes']=hashlib.sha256(sources['outcomes'].read_bytes()).hexdigest()
    study=api.FrozenStudy.freeze(tmp_path/'study',manifest,api.digest(manifest)); study.score()
    with pytest.raises(ContractError):
        api.prepare_outcomes(study,sources,tmp_path/'vault',custodian_ref='SYNTHETIC')
    assert not (tmp_path/'vault').exists()
    assert not (tmp_path/'study/calibration_released.json').exists()


@pytest.mark.parametrize('change',['duplicate','holdout_identity','extra_field'])
def test_fitting_requires_exact_sealed_calibration_identity_even_with_attestation(api,tmp_path,change):
    study,_,sources=frozen(tmp_path,api); study.score()
    att=api.prepare_outcomes(study,sources,tmp_path/'vault',custodian_ref='SYNTHETIC')
    path=tmp_path/'study/calibration_released.json'
    doc=json.loads(path.read_text())
    if change=='duplicate': doc['rows'].append(copy.deepcopy(doc['rows'][0]))
    if change=='holdout_identity':
        other=next(r for r in study.lock['cohort']['assignments'] if r['split']=='holdout')
        doc['rows'][0].update(other)
    if change=='extra_field': doc['rows'][0]['future_default']=True
    write(path,doc)
    att['partitions']['calibration']['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    study.accept_attestation(att,api.digest(att))
    with pytest.raises(ContractError,match='C_COVERAGE'): study.fit()
    with pytest.raises(ContractError,match='C_STATE'): study.fit()


def test_postfit_replay_and_holdout_are_bound_to_independent_receipt(api,tmp_path):
    study,vault,_,_=prepared(tmp_path,api)
    fitted=study.fit()
    rows=study.holdout(vault/'holdout.json',api.digest(fitted))
    assert set(rows)=={r['relationship_id'] for r in study.lock['cohort']['assignments'] if r['split']=='holdout'}
    with pytest.raises(ContractError,match='C_HASH'): study.replay('0'*64)
    with pytest.raises(ContractError,match='C_HASH'): api.FrozenStudy.open(tmp_path/'study','0'*64)


def test_split_fit_replay_golden(api,grouping):
    reference=read('split_fit_replay.golden.json')
    assert grouping.split_groups(reference['groups'],protocol())==reference['split']
    fit=api.constrained_affine(reference['calibration_scores'],reference['calibration_outcomes'])
    assert fit==reference['fit']
    assert [str(D(fit['a'])+D(fit['b'])*D(s)) for s in reference['replay_scores']]==reference['predictions']


@pytest.mark.parametrize('section',['code','contracts','inputs'])
def test_null_dependency_hash_is_not_an_unchecked_read(api,tmp_path,section):
    manifest,_,_=bundle(tmp_path,api)
    first=next(iter(manifest[section]))
    if section=='inputs': manifest[section][first]['sha256']=None
    else: manifest[section][first]=None
    with pytest.raises(ContractError,match='C_HASH'):
        api.FrozenStudy.freeze(tmp_path/'study',manifest,api.digest(manifest))


def test_missing_assumptions_fail_clear_configuration_error_before_grouping(api,tmp_path):
    manifest,paths,_=bundle(tmp_path,api)
    a=json.loads(paths['assumptions'].read_text()); a.pop('profession_mapping')
    write(paths['assumptions'],a)
    manifest['inputs']['assumptions']['sha256']=hashlib.sha256(paths['assumptions'].read_bytes()).hexdigest()
    with pytest.raises(ContractError,match='C_CONFIG'):
        api.FrozenStudy.freeze(tmp_path/'study',manifest,api.digest(manifest))
