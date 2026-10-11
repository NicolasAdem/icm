"""Explicit allowlist packaging; never walk a partner directory or open .env."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
import zipfile

from .frozen_study import ROOT, _runtime, digest, _write_new, _hash
from .validate import fail, load_json


def allowed_path(name):
    p=PurePosixPath(name)
    if p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name:
        return False
    if any(s.startswith('.') for s in p.parts): return False
    if name.startswith('backend/data/back-test/stage3/') and p.suffix=='.py': return True
    if name=='backend/data/back-test/stage3_study.py': return True
    if name=='backend/data/back-test/VALIDATION_RUNBOOK.md': return True
    if name.startswith('config/stage3/') and p.suffix in ('.json','.md'): return True
    if name.startswith('tests/fixtures/stage3/rehearsal/') and p.suffix=='.json': return True
    return name in ('requirements.txt','release/requirements-stage3.lock','release/rehearse.py',
        'release/run_stage3.ps1','release/bundle_files.json','release/stage3_manifest.json')


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _safe_source(root,name):
    if not allowed_path(name): fail('C_BUNDLE','$','path outside code-only allowlist')
    p=root/name
    if not p.is_file() or p.is_symlink() or root not in p.resolve().parents:
        fail('C_BUNDLE','$','missing file or path redirects outside release')
    return p


def scan(data):
    # No secrets echoed on refusal; intentionally not a proof of historic rotation.
    if re.search(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{24,}',data):
        fail('C_BUNDLE','$','credential-shaped material refused')


def make_manifest(root=ROOT):
    root=Path(root).resolve()
    lock=load_json(root/'release/requirements-stage3.lock')
    if lock.get('runtime')!=_runtime() or lock.get('install')!=[] or lock.get('offline') is not True:
        fail('C_RELEASE','$','required runtime lock must match the executing offline interpreter')
    names=load_json(root/'release/bundle_files.json')
    if not isinstance(names,list) or len(names)!=len(set(names)):
        fail('C_BUNDLE','$','unique reviewed file allowlist required')
    files={}
    for name in sorted(names):
        data=_safe_source(root,name).read_bytes(); scan(data)
        files[name]=hashlib.sha256(data).hexdigest()
    return dict(version='1.0',status='SOURCE_SNAPSHOT_PENDING_OWNER_COMMIT',owner_commit=None,
        source_tree_sha256=digest(files),runtime=_runtime(),files=files,
        bootstrap=dict(draws=10000,seed=20261010),artifact_schema='stage3-release-1.0',
        partner_data_included=False,dependencies='Python standard library only',
        claims='Software rehearsal only. Bank mapping, parameters, coverage and authority remain external gates.')


def verify_release(manifest_path, expected_hash, root=ROOT):
    manifest_path=Path(manifest_path); root=Path(root).resolve()
    if file_hash(manifest_path)!=_hash(expected_hash): fail('C_HASH','$','release manifest differs from adopted receipt')
    manifest=load_json(manifest_path)
    actual=make_manifest(root)
    if manifest!=actual: fail('C_RELEASE','$','release contents, runtime or metadata differ')
    return manifest


def build_bundle(destination, manifest_path, expected_hash):
    manifest=verify_release(manifest_path,expected_hash)
    destination=Path(destination)
    with zipfile.ZipFile(destination,'x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(manifest['files']):
            archive.writestr(name,_safe_source(ROOT,name).read_bytes())
        archive.writestr('release/stage3_manifest.json',Path(manifest_path).read_bytes())
    return dict(sha256=file_hash(destination),files=len(manifest['files'])+1)
