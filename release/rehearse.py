"""Bank-style rehearsal using a new directory and audited offline CLI processes.

Run with a separately adopted manifest SHA-256. Only fabricated fixtures are
copied. A changed release needs a new manifest/bundle and a fresh directory.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rehearse(bundle,directory,release_sha):
    directory=Path(directory).resolve(); directory.mkdir(parents=True,exist_ok=False)
    root=directory/'candidate'; root.mkdir()
    with zipfile.ZipFile(bundle) as archive:
        for item in archive.infolist():
            target=(root/item.filename).resolve()
            if root not in target.parents or item.filename.startswith('.'):
                raise ValueError('Invalid bundle path')
        archive.extractall(root)
    cli=root/'backend/data/back-test/stage3_study.py'; manifest=root/'release/stage3_manifest.json'
    evidence=[]
    env={key:os.environ[key] for key in ('SystemRoot','WINDIR','TEMP','TMP') if key in os.environ}
    def command(name,expected=0,**flags):
        args=[sys.executable,'-I','-S','-B',str(cli),name]
        for key,value in flags.items(): args+=['--'+key.replace('_','-'),str(value)]
        result=subprocess.run(args,cwd=root,env=env,capture_output=True,text=True,encoding='utf-8')
        evidence.append(dict(command=name,expected='success' if expected==0 else 'nonzero',exit_code=result.returncode,
            error_code=next((line.split(':')[0] for line in result.stderr.splitlines()
                if line.startswith(('C_','E_'))), 'ARGUMENT_OR_RUNTIME') if result.returncode else None))
        if (result.returncode==0)!=(expected==0):
            raise RuntimeError(f'{name}: expected {expected}, got {result.returncode}; {result.stdout} {result.stderr}')
        return json.loads(result.stdout) if result.returncode==0 else None
    command('offline-check')
    command('verify-release',manifest=manifest,sha256='0'*64,output=directory/'bad-check.json',expected=2)
    command('verify-release',manifest=manifest,sha256=release_sha,output=directory/'release_check.json')
    command('verify-release',manifest=manifest,sha256=release_sha,output=directory/'release_check.json',expected=2)
    delivery=directory/'delivery'; shutil.copytree(root/'tests/fixtures/stage3/rehearsal',delivery)
    prepared=directory/'prepared'; study=directory/'analyst'; vault=directory/'vault'
    receipts=directory/'receipts'; receipts.mkdir()
    receipt=receipts/'study.json'; att=receipts/'attestation.json'; fitted=receipts/'fit.json'; report_seal=receipts/'report.json'
    common=dict(study=study,receipt=receipt)
    report=directory/'report'
    command('split',prepared=prepared,output=directory/'split.json',expected=2)
    command('intake',delivery=delivery/'absent.json',output_dir=prepared,expected=2)
    # Every malformed delivery runs through the actual process boundary.
    def altered_input(role,mutate):
        p=delivery/'inputs'/(role+'.json'); original=p.read_bytes()
        d=delivery/'delivery.json'; original_delivery=d.read_bytes()
        doc=json.loads(original); mutate(doc); p.write_text(json.dumps(doc),encoding='utf-8')
        packet=json.loads(original_delivery); packet['inputs'][role]['sha256']=sha(p)
        d.write_text(json.dumps(packet),encoding='utf-8')
        command('intake',delivery=d,output_dir=directory/('invalid-'+str(len(evidence))),expected=2)
        p.write_bytes(original); d.write_bytes(original_delivery)
    altered_input('features',lambda d:d['records'][0].update(outcome_eur=123))
    altered_input('features',lambda d:d['records'][0].update(horizon_months=36))
    altered_input('assumptions',lambda d:d.update(ftp_mapping=[]))
    altered_input('source_manifest',lambda d:d.update(supplied_rows=999))
    altered_input('source_manifest',lambda d:d.update(blinded_before_outcomes=False))
    altered_input('source_manifest',lambda d:d.update(precision_assessment=None))
    intake=command('intake',delivery=delivery/'delivery.json',output_dir=prepared)
    assert intake==dict(supplied=33,eligible=30,excluded=2)
    command('intake',delivery=delivery/'delivery.json',output_dir=prepared,expected=2)
    command('split',prepared=prepared,output=directory/'split.json')
    command('split',prepared=prepared,output=directory/'split.json',expected=2)
    split=directory/'split.json'; original=split.read_bytes(); split.write_text('{}')
    freeze=dict(prepared=prepared,split=split,release=manifest,release_sha256=release_sha,output_dir=study,receipt=receipt)
    command('freeze',**freeze,expected=2); split.write_bytes(original)
    command('freeze',**freeze)
    command('freeze',**freeze,expected=2)
    command('fit',**common,attestation=vault/'attestation.json',attestation_receipt=att,fit_receipt=fitted,expected=2)
    p=prepared/'canonical/curves.json'; original=p.read_bytes(); p.write_bytes(original+b' ')
    command('score',**common,expected=2); p.write_bytes(original)
    command('score',**common)
    command('score',**common,expected=2)
    kwargs=dict(**common,source_ledger=delivery/'custodian/source_ledger.json',outcomes=delivery/'custodian/outcomes.json',
        controls=delivery/'custodian/controls.json',vault=vault,custodian_ref='SYNTHETIC-CUSTODIAN',attestation_receipt=att)
    for key in ('source_ledger','outcomes','controls'):
        p=kwargs[key]; original=p.read_bytes(); p.write_bytes(original+b' ')
        command('prepare-outcomes',**kwargs,expected=2); p.write_bytes(original)
    command('prepare-outcomes',**kwargs)
    command('prepare-outcomes',**kwargs,expected=2)
    evaluation=dict(**common,fit_receipt=fitted,holdout=vault/'holdout.json',coverage=vault/'coverage.json',output_dir=report,report_receipt=report_seal)
    command('evaluate',**evaluation,expected=2)
    fit_args=dict(**common,attestation=receipts/'attestation_payload.json',attestation_receipt=att,fit_receipt=fitted)
    p=study/'calibration_released.json'; original=p.read_bytes(); p.write_bytes(original+b' ')
    command('fit',**fit_args,expected=2); p.write_bytes(original)
    command('fit',**fit_args)
    command('fit',**fit_args,expected=2)
    p=vault/'holdout.json'; original=p.read_bytes(); p.write_bytes(original+b' ')
    command('evaluate',**evaluation,expected=2); p.write_bytes(original)
    command('evaluate',**evaluation)
    command('evaluate',**evaluation,expected=2)
    report_args=dict(**common,report_dir=report,report_receipt=report_seal)
    command('verify-report',**report_args)
    p=report/'report.json'; original=p.read_bytes(); bad=json.loads(original); bad['rows']=[{'client_id':'DO-NOT-SHARE'}]
    p.write_text(json.dumps(bad))
    command('verify-report',**report_args,expected=2)
    command('export-aggregates',**report_args,output_dir=directory/'bad-share',expected=2)
    p.write_bytes(original)
    command('export-aggregates',**report_args,output_dir=directory/'share')
    command('export-aggregates',**report_args,output_dir=directory/'share',expected=2)
    replay=command('export-replay',**report_args,vault=vault,output_dir=directory/'private-replay')
    relocated=directory/'relocated-replay'; shutil.copytree(directory/'private-replay',relocated)
    command('verify-replay',directory=relocated,manifest_sha256=replay['replay_manifest_sha256'])
    p=relocated/'canonical/features.json'; p.write_bytes(p.read_bytes()+b' ')
    command('verify-replay',directory=relocated,manifest_sha256=replay['replay_manifest_sha256'],expected=2)
    # No personal IDs, row fields, source paths or supplied authority strings in share.
    shared='\n'.join(p.read_text(encoding='utf-8') for p in (directory/'share').iterdir())
    for marker in ('SYN-P','SYN-R','R00-','DO-NOT-SHARE','"records"','"rows"','SYNTHETIC-CUSTODIAN'):
        assert marker not in shared, marker
    counts=json.loads((report/'split_counts.json').read_text())
    assert counts['calibration']['groups']==counts['holdout']['groups']==10
    result=dict(passed=True,networking='socket and subprocess denied inside every CLI; isolated Python -I -S',
        release_sha256=release_sha,commands=evidence,successful_commands=sum(r['exit_code']==0 for r in evidence),
        injected_failures=sum(r['expected']=='nonzero' for r in evidence),sole_and_joint=True,
        private_replay_verified_after_relocation=True,shared_report_has_no_rows=True)
    (directory/'rehearsal_result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('bundle','directory','release-sha256'): p.add_argument('--'+name,required=True)
    a=p.parse_args()
    try:
        result=rehearse(a.bundle,a.directory,a.release_sha256)
        print(json.dumps({k:v for k,v in result.items() if k!='commands'}))
    except Exception as error:
        print(str(error),file=sys.stderr); sys.exit(2)
