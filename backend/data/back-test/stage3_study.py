"""Offline Stage 3 release CLI. Invalid commands and failed gates exit nonzero."""
import argparse
import json
from pathlib import Path
import sys
from datetime import datetime, timezone

# No optional imports, dotenv, HTTP client, subprocess or live services.
def _offline(event,args):
    if event.startswith('socket.') or event in ('subprocess.Popen','os.system'):
        raise PermissionError('Stage 3 offline execution forbids networking and child commands')

sys.addaudithook(_offline)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage3 import workflow as w
from stage3 import packaging as package
from stage3.validate import ContractError
from stage3.frozen_study import _write_new


def parser():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    definitions={
        'verify-release':['manifest','sha256','output'],
        'make-release':['output'], 'bundle':['manifest','sha256','output'],
        'intake':['delivery','output-dir'], 'split':['prepared','output'],
        'freeze':['prepared','split','release','release-sha256','output-dir','receipt'],
        'score':['study','receipt'],
        'prepare-outcomes':['study','receipt','source-ledger','outcomes','controls','vault','custodian-ref','attestation-receipt'],
        'fit':['study','receipt','attestation','attestation-receipt','fit-receipt'],
        'evaluate':['study','receipt','fit-receipt','holdout','coverage','output-dir','report-receipt'],
        'verify-report':['study','receipt','report-dir','report-receipt'],
        'export-aggregates':['study','receipt','report-dir','report-receipt','output-dir'],
        'export-replay':['study','receipt','report-dir','report-receipt','vault','output-dir'],
        'verify-replay':['directory','manifest-sha256'], 'offline-check':[]}
    for name,flags in definitions.items():
        command=sub.add_parser(name)
        for flag in flags: command.add_argument('--'+flag,required=True)
    return p


def journal(args,command,exit_code,error_code=None):
    directory=getattr(args,'study',None)
    if directory is None or not (Path(directory)/'study_lock.json').is_file(): return
    event=dict(utc=datetime.now(timezone.utc).isoformat(),command=command,
               exit_code=exit_code,error_code=error_code)
    with (Path(directory)/'cli_attempts.jsonl').open('a',encoding='utf-8') as handle:
        handle.write(json.dumps(event,sort_keys=True)+'\n')


def main(argv=None):
    args=parser().parse_args(argv)
    a=vars(args); name=a.pop('command')
    try:
        if name=='offline-check':
            import socket
            try: socket.socket()
            except PermissionError: result={'networking':'disabled'}
            else: raise RuntimeError('network guard missing')
        elif name=='make-release':
            _write_new(args.output,package.make_manifest()); result={'created':True}
        elif name=='verify-release':
            package.verify_release(args.manifest,args.sha256)
            result={'passed':True,'networking':'disabled'}; _write_new(args.output,result)
        elif name=='bundle': result=package.build_bundle(args.output,args.manifest,args.sha256)
        elif name=='intake': result=w.intake(args.delivery,args.output_dir)
        elif name=='split': result=w.split(args.prepared,args.output)
        elif name=='freeze': result=w.freeze(args.prepared,args.split,args.release,args.release_sha256,args.output_dir,args.receipt)
        elif name=='score': result=w.score(args.study,args.receipt)
        elif name=='prepare-outcomes': result=w.prepare_outcomes(args.study,args.receipt,args.source_ledger,args.outcomes,args.controls,args.vault,args.custodian_ref,args.attestation_receipt)
        elif name=='fit': result=w.fit(args.study,args.receipt,args.attestation,args.attestation_receipt,args.fit_receipt)
        elif name=='evaluate': result=w.evaluate(args.study,args.receipt,args.fit_receipt,args.holdout,args.coverage,args.output_dir,args.report_receipt)
        elif name=='verify-report':
            w.verify_report(args.study,args.receipt,args.report_dir,args.report_receipt); result={'passed':True}
        elif name=='export-aggregates': result=w.export_aggregates(args.study,args.receipt,args.report_dir,args.report_receipt,args.output_dir)
        elif name=='export-replay': result=w.export_replay(args.study,args.receipt,args.report_dir,args.report_receipt,args.vault,args.output_dir)
        elif name=='verify-replay': result=w.verify_replay(args.directory,args.manifest_sha256)
        journal(args,name,0)
        print(json.dumps(result,sort_keys=True,allow_nan=False))
        return 0
    except ContractError as error:
        # Only a registered structural code, never row values, paths or IDs.
        code=str(error).split(' ',1)[0]
        try: journal(args,name,2,code)
        except OSError: pass  # Still nonzero when the audit destination is unavailable.
        print(code+': Stage 3 command refused; consult the runbook and bank-private evidence.',file=sys.stderr)
        return 2
    except Exception:
        try: journal(args,name,2,'C_EXECUTION')
        except OSError: pass
        print('C_EXECUTION: Stage 3 command failed; no successful completion is claimed.',file=sys.stderr)
        return 2


if __name__=='__main__':
    sys.exit(main())
