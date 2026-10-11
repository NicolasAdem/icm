"""B6 study seals and one calibration fit; no statistics or CLI (B7/B8).

The analyst API never accepts an outcome source or a holdout path before fit.
Only prepare_outcomes, run by the custodian under a different filesystem
identity, reads the whole reconciled outcome delivery. SHA-256 seals detect
changes; trusted receipts and OS permissions must be kept outside analyst write
access. Python objects/state files are not an OS security boundary.
"""
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, localcontext
import hashlib
import json
import math
from pathlib import Path
import re
import sys

from .grouping import canonical, prepare_cohort
from .revenue import build_after_60m, build_realised_60m
from .validate import CONTRACT_DIR, ContractError, fail, load_json, validate_assumptions, validate_node

ROOT = Path(__file__).resolve().parents[4]
INPUT_ROLES = frozenset(('features', 'links', 'assumptions', 'curves', 'accrual_config',
    'revenue_config', 'existing_debt_fees', 'bank_mapping', 'source_manifest', 'origin_decisions', 'study_config'))
SOURCE_ROLES = frozenset(('source_ledger', 'outcomes', 'controls'))


def digest(document):
    return hashlib.sha256(canonical(document).encode('utf-8')).hexdigest()


def _hash(value):
    if not isinstance(value, str) or re.fullmatch('[0-9a-f]{64}', value) is None:
        fail('C_HASH', '$.seal', 'a complete SHA-256 seal is required')
    return value


def _bytes(path, expected=None):
    try:
        data = Path(path).read_bytes()
    except OSError:
        fail('C_HASH', '$.dependency', 'sealed dependency is missing or unreadable')
    if expected is not None and hashlib.sha256(data).hexdigest() != _hash(expected):
        fail('C_HASH', '$.dependency', 'sealed dependency changed')
    return data


def _decode(data):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                fail('C_DUPLICATE_KEY', '$', 'duplicate JSON member')
            result[key] = value
        return result

    def number(token):
        value = float(token)
        if not math.isfinite(value):
            fail('C_NUMBER', '$', 'nonfinite number')
        return value

    try:
        return json.loads(data, object_pairs_hook=pairs, parse_float=number,
            parse_constant=lambda _: fail('C_NUMBER', '$', 'nonfinite number'))
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        fail('C_JSON', '$', 'invalid JSON document')


def _write_new(path, document):
    """Exclusive publication; an interrupted/incomplete artifact fails closed."""
    try:
        with Path(path).open('x', encoding='utf-8', newline='\n') as handle:
            handle.write(canonical(document) + '\n')
            handle.flush()
    except FileExistsError:
        fail('C_STATE', '$.study', 'completed artifacts cannot be overwritten')


def _runtime():
    return dict(python=sys.version, implementation=sys.implementation.name,
                interpreter_sha256=hashlib.sha256(_bytes(sys.executable)).hexdigest(),
                stage3_dependencies='Python standard library only; requirements.txt also sealed')


def _inventory(root):
    code = sorted((root/'backend/data/back-test/stage3').glob('*.py'))
    contracts = sorted((root/'config/stage3').glob('*.json')) + [root/'config/stage3/PROTOCOL.md', root/'requirements.txt']
    return ({str(p.relative_to(root)).replace('\\', '/'): p for p in code},
            {str(p.relative_to(root)).replace('\\', '/'): p for p in contracts})


def build_manifest(root, inputs, *, code_commit, source_seals):
    """Inventory every executable Stage 3 module/contract and effective input.

    code_commit is provenance, not a claim that uncommitted fixes are in it.
    Effective source hashes bind the working tree. B8 issues the repaired release
    commit and independently adopted manifest. Only custodian source hashes,
    never source paths or labels, enter this pre-outcome manifest.
    """
    root = Path(root).resolve()
    code, contracts = _inventory(root)
    manifest = dict(version='1.0', code_commit=code_commit, runtime=_runtime(),
        code={key: hashlib.sha256(_bytes(path)).hexdigest() for key, path in code.items()},
        contracts={key: hashlib.sha256(_bytes(path)).hexdigest() for key, path in contracts.items()},
        inputs={role: dict(path=str(Path(path).resolve()), sha256=hashlib.sha256(_bytes(path)).hexdigest())
                for role, path in inputs.items()}, source_seals=dict(source_seals))
    verify_manifest(manifest)
    return manifest


def verify_manifest(manifest):
    """Verify against the code actually running, not a caller-selected copy."""
    required = {'version', 'code_commit', 'runtime', 'code', 'contracts', 'inputs', 'source_seals'}
    if (not isinstance(manifest, dict) or set(manifest) != required or manifest['version'] != '1.0'
            or any(not isinstance(manifest[field], dict)
                   for field in ('runtime', 'code', 'contracts', 'inputs', 'source_seals'))
            or not isinstance(manifest['code_commit'], str)
            or re.fullmatch('[0-9a-f]{40}|[0-9a-f]{64}', manifest['code_commit']) is None):
        fail('C_MANIFEST', '$.manifest', 'complete versioned candidate identity required')
    if manifest['runtime'] != _runtime():
        fail('C_HASH', '$.runtime', 'interpreter/dependency identity changed')
    for field, actual in zip(('code', 'contracts'), _inventory(ROOT)):
        if set(manifest[field]) != set(actual):
            fail('C_MANIFEST', '$.'+field, 'complete executable/contract inventory required')
        for name, path in actual.items():
            _bytes(path, _hash(manifest[field][name]))
    if set(manifest['inputs']) != INPUT_ROLES or set(manifest['source_seals']) != SOURCE_ROLES:
        fail('C_MANIFEST', '$.inputs', 'every effective input and custodian source seal is required')
    for value in manifest['source_seals'].values():
        _hash(value)
    documents = {}
    for role, entry in manifest['inputs'].items():
        if not isinstance(entry, dict) or set(entry) != {'path', 'sha256'}:
            fail('C_MANIFEST', '$.inputs', 'dependency path and hash required')
        documents[role] = _decode(_bytes(entry['path'], _hash(entry['sha256'])))
    validate_node(documents['assumptions'], load_json(CONTRACT_DIR/'assumptions_schema.json'), config=True)
    validate_assumptions(documents['assumptions'])
    validate_node(documents['bank_mapping'], load_json(CONTRACT_DIR/'bank_mapping_schema.json'), config=True)
    validate_node(documents['study_config'], load_json(CONTRACT_DIR/'study_config_schema.json'), config=True)
    if documents['bank_mapping']['bank_id'] != documents['assumptions']['bank_id']:
        fail('C_CONFIG', '$.bank_mapping', 'bank mapping and assumptions must agree')
    return documents


def _decimal(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        fail('C_NUMBER', '$.amount', 'finite numeric amount required')
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        fail('C_NUMBER', '$.amount', 'invalid amount')
    if not result.is_finite():
        fail('C_NUMBER', '$.amount', 'nonfinite amount')
    return result


def constrained_affine(scores, outcomes):
    """Closed-form least squares with b>=0 and free intercept, equal row weights."""
    if len(scores) != len(outcomes) or not scores:
        fail('C_FIT', '$.calibration', 'nonempty matched calibration pairs required')
    with localcontext() as context:
        context.prec = 50
        x, y = list(map(_decimal, scores)), list(map(_decimal, outcomes))
        mx, my = sum(x)/len(x), sum(y)/len(y)
        variance = sum((v-mx)**2 for v in x)
        covariance = sum((v-mx)*(w-my) for v, w in zip(x, y))
        slope = max(Decimal(0), covariance/variance) if variance else Decimal(0)
        return dict(a=str(my-slope*mx), b=str(slope), calibration_mean_eur=str(my),
                    n=len(x), zero_slope=slope == 0)


class FrozenStudy:
    def __init__(self, directory, lock_hash):
        self.directory = Path(directory).resolve()
        self.lock_hash = _hash(lock_hash)
        self.lock = _decode(_bytes(self.directory/'study_lock.json'))
        self.verified_inputs()

    @classmethod
    def freeze(cls, directory, manifest, expected_manifest_hash):
        if digest(manifest) != _hash(expected_manifest_hash):
            fail('C_HASH', '$.manifest', 'manifest differs from independently adopted seal')
        inputs = verify_manifest(manifest)
        cohort = prepare_cohort(inputs['features'], inputs['assumptions'], inputs['links'],
                                load_json(CONTRACT_DIR/'protocol.json'))
        lock = dict(version='1.0', manifest=manifest, cohort=cohort)
        path = Path(directory)
        try:
            path.mkdir(parents=True, exist_ok=False)
        except FileExistsError:
            fail('C_STATE', '$.study', 'study directory already exists; no refreeze or overwrite')
        _write_new(path/'study_lock.json', lock)
        return cls(path, digest(lock))

    @classmethod
    def open(cls, directory, expected_lock_hash):
        return cls(directory, expected_lock_hash)

    def verified_inputs(self):
        disk = _decode(_bytes(self.directory/'study_lock.json'))
        if digest(disk) != self.lock_hash or digest(self.lock) != self.lock_hash:
            fail('C_HASH', '$.lock', 'pre-outcome study lock changed')
        return verify_manifest(disk['manifest'])

    def _audit(self, event):
        # Only structural status; never labels, row IDs or exception payloads.
        with (self.directory/'access_log.jsonl').open('a', encoding='utf-8') as handle:
            handle.write(canonical(dict(event=event, utc=datetime.now(timezone.utc).isoformat()))+'\n')

    def _read(self, name):
        path = self.directory/name
        if not path.is_file():
            fail('C_STATE', '$.study', 'required preceding study stage is incomplete')
        return _decode(_bytes(path))

    def _predictions(self):
        predictions = self._read('predictions.json')
        receipt = self._read('prediction_seal.json')
        if digest(predictions) != receipt['sha256'] or predictions['study_lock_sha256'] != self.lock_hash:
            fail('C_HASH', '$.predictions', 'frozen predictions changed')
        return predictions

    def score(self):
        inputs = self.verified_inputs()  # Must precede any simulator entry.
        if (self.directory/'predictions.json').exists():
            fail('C_STATE', '$.predictions', 'scoring already completed')
        features = self.lock['cohort']['features']
        # The unused blank existing-debt template is permissible only if there
        # are no existing lender debts. B5 rejects missing required schedules.
        debt_config = inputs['existing_debt_fees']
        if not any(d['lender_ownership']=='lender' for r in features['records'] for d in r['existing_obligations']):
            debt_config = None
        results = build_after_60m(features, inputs['assumptions'], inputs['curves'], inputs['accrual_config'],
                                 funding_order=inputs['study_config']['funding_order'],
                                 existing_debt_fee_config=debt_config)
        totals = {r.relationship_id: r.total_eur for r in results}
        records = {r['relationship_id']: r for r in features['records']}
        rows = []
        for assignment in self.lock['cohort']['assignments']:
            rid = assignment['relationship_id']
            loan = records[rid]['loan']
            naive = _decimal(loan['original_principal_eur'])*_decimal(loan['client_share'])*_decimal(loan['accepted_annual_rate'])
            rows.append(dict(assignment, raw_score_eur=str(totals[rid]), naive_score_eur=str(naive)))
        document = dict(study_lock_sha256=self.lock_hash, rows=rows,
                        score='After_60m', insurance_policy='excluded_forecast_and_actual')
        self.verified_inputs()  # Detect a concurrent input change before publishing.
        _write_new(self.directory/'predictions.json', document)
        _write_new(self.directory/'prediction_seal.json', dict(sha256=digest(document)))
        self._audit('FEATURES_SCORED_WITHOUT_OUTCOMES')
        return document

    def accept_attestation(self, attestation, expected_hash):
        self.verified_inputs()
        predictions = self._predictions()
        if digest(attestation) != _hash(expected_hash):
            fail('C_HASH', '$.attestation', 'custodian attestation changed')
        if (set(attestation) != {'version', 'study_lock_sha256', 'predictions_sha256', 'source_seals',
                'custodian_ref', 'coverage', 'partitions'} or attestation['version'] != '1.0'
                or not attestation['custodian_ref'] or attestation['coverage'] != 'complete_frozen_cohort'
                or attestation['study_lock_sha256'] != self.lock_hash
                or attestation['predictions_sha256'] != digest(predictions)
                or attestation['source_seals'] != self.lock['manifest']['source_seals']
                or set(attestation['partitions']) != {'calibration', 'holdout'}):
            fail('C_SEAL', '$.attestation', 'full-cohort custodian attestation required')
        for split, entry in attestation['partitions'].items():
            count = sum(r['split']==split for r in predictions['rows'])
            if set(entry) != {'sha256', 'rows'} or entry['rows'] != count:
                fail('C_SEAL', '$.attestation', 'partition coverage differs from frozen split')
            _hash(entry['sha256'])
        _write_new(self.directory/'attestation.json', attestation)
        _write_new(self.directory/'attestation_seal.json', dict(sha256=expected_hash))
        self._audit('CUSTODIAN_PARTITION_SEALS_ACCEPTED')

    def _attestation(self):
        attestation = self._read('attestation.json')
        if (digest(attestation) != self._read('attestation_seal.json')['sha256']
                or attestation['predictions_sha256'] != digest(self._predictions())):
            fail('C_HASH', '$.attestation', 'custodian partition seals changed')
        return attestation

    def _partition(self, path, split, attestation, data=None):
        if data is None:
            data = _bytes(path, attestation['partitions'][split]['sha256'])
        document = _decode(data)
        if (set(document) != {'study_lock_sha256', 'split', 'rows'}
                or document['study_lock_sha256'] != self.lock_hash or document['split'] != split):
            fail('C_SEAL', '$.partition', 'wrong study or outcome partition')
        expected = {r['relationship_id']:r for r in self.lock['cohort']['assignments'] if r['split']==split}
        rows = document['rows']
        if (not isinstance(rows, list) or len(rows) != len(expected)
                or {r['relationship_id'] for r in rows} != set(expected)):
            fail('C_COVERAGE', '$.partition', 'exact once-only frozen partition required')
        for row in rows:
            base = expected[row['relationship_id']]
            if set(row) != set(base)|{'outcome_eur'} or any(row[k]!=v for k,v in base.items()):
                fail('C_COVERAGE', '$.partition', 'outcome identity or group differs from origin')
            _decimal(row['outcome_eur'])
        return {r['relationship_id']:r for r in rows}

    def fit(self, calibration_path=None):
        self.verified_inputs()
        predictions, attestation = self._predictions(), self._attestation()
        if (self.directory/'fit_claim.json').exists():
            fail('C_STATE', '$.fit', 'one ICM fit only; a second attempt after label access is refused')
        released = self.directory/'calibration_released.json'
        if (calibration_path is not None and Path(calibration_path).resolve() != released
                or released.is_symlink()):
            fail('C_ACCESS', '$.calibration', 'fit accepts only the custodian-released calibration file')
        calibration_path = released
        # Check the delivery hash before unblinding. Failed technical hash checks
        # can be retried and are logged. Nothing is parsed or fitted on failure.
        try:
            data = _bytes(calibration_path, attestation['partitions']['calibration']['sha256'])
        except ContractError:
            self._audit('CALIBRATION_SEAL_REJECTED_BEFORE_UNBLINDING')
            raise
        claim = dict(study_lock_sha256=self.lock_hash, predictions_sha256=digest(predictions),
                     attestation_sha256=digest(attestation))
        _write_new(self.directory/'fit_claim.json', claim)  # Exclusive across processes/restarts.
        self._audit('CALIBRATION_OPENED_FIT_CONSUMED')
        actuals = self._partition(calibration_path, 'calibration', attestation, data)
        rows = [r for r in predictions['rows'] if r['split']=='calibration']
        outcomes = [actuals[r['relationship_id']]['outcome_eur'] for r in rows]
        fitted = dict(claim, version='1.0', calibration_relationships=[r['relationship_id'] for r in rows],
            icm=constrained_affine([r['raw_score_eur'] for r in rows], outcomes),
            naive=constrained_affine([r['naive_score_eur'] for r in rows], outcomes),
            calibration_partition_sha256=attestation['partitions']['calibration']['sha256'],
            holdout_partition_sha256=attestation['partitions']['holdout']['sha256'])
        self.verified_inputs()
        _write_new(self.directory/'fit_lock.json', fitted)
        self._audit('SINGLE_ICM_AND_PRESPECIFIED_NAIVE_FITS_SEALED')
        return fitted

    def _fitted(self, expected_fit_hash):
        self.verified_inputs()
        fitted = self._read('fit_lock.json')
        if digest(fitted) != _hash(expected_fit_hash):
            fail('C_HASH', '$.fit', 'fit differs from adopted post-fit seal')
        claim = self._read('fit_claim.json')
        if (any(fitted[k] != v for k,v in claim.items())
                or fitted['predictions_sha256'] != digest(self._predictions())
                or fitted['attestation_sha256'] != digest(self._attestation())):
            fail('C_HASH', '$.fit', 'fit dependencies changed')
        return fitted

    def replay(self, expected_fit_hash):
        fitted = self._fitted(expected_fit_hash)
        rows = []
        with localcontext() as context:
            context.prec = 50
            for row in self._predictions()['rows']:
                rows.append(dict(row, icm_prediction_eur=str(_decimal(fitted['icm']['a'])+
                    _decimal(fitted['icm']['b'])*_decimal(row['raw_score_eur'])),
                    naive_prediction_eur=str(_decimal(fitted['naive']['a'])+
                    _decimal(fitted['naive']['b'])*_decimal(row['naive_score_eur']))))
        return dict(study_lock_sha256=self.lock_hash, fit_sha256=expected_fit_hash, rows=rows)

    def holdout(self, holdout_path, expected_fit_hash):
        """Custodian evaluation handoff for B7; never callable before a sealed fit."""
        self._fitted(expected_fit_hash)
        result = self._partition(holdout_path, 'holdout', self._attestation())
        self._audit('CUSTODIAN_HOLDOUT_OPENED_AFTER_FIT')
        return result


def prepare_outcomes(study, source_paths, vault_directory, *, custodian_ref):
    """Custodian-only entry point. Deploy with protected OS identity/storage.

    Read and reconcile ALL fixed-cohort outcomes before partitioning; a missing
    row/month stops the entire call. Only the calibration file and label-free
    attestation are released to the analyst. Never share the vault directory.
    """
    inputs = study.verified_inputs()
    predictions = study._predictions()
    vault = Path(vault_directory).resolve()
    if vault == study.directory or study.directory in vault.parents or vault in study.directory.parents:
        fail('C_ACCESS', '$.vault', 'custodian storage must be separate from analyst study storage')
    if not isinstance(custodian_ref, str) or not custodian_ref.strip() or set(source_paths) != SOURCE_ROLES:
        fail('C_ACCESS', '$.custodian', 'identified custodian and complete source delivery required')
    sources = {role: _bytes(source_paths[role], study.lock['manifest']['source_seals'][role])
               for role in SOURCE_ROLES}
    outcomes, controls = _decode(sources['outcomes']), _decode(sources['controls'])
    source_hash = study.lock['manifest']['source_seals']['source_ledger']
    if outcomes['source_ledger_sha256'] != source_hash or controls['source_ledger_sha256'] != source_hash:
        fail('C_HASH', '$.source_ledger', 'derived ledgers must reference the sealed raw source')
    # Group identity comes exclusively from the origin graph. Rebind this
    # nonfinancial join key; never modify dates, client identity or any amount.
    groups = {r['relationship_id']:r['group_id'] for r in study.lock['cohort']['assignments']}
    for row in outcomes['records']:
        if row['relationship_id'] in groups:
            row['group_id'] = groups[row['relationship_id']]
    actuals = build_realised_60m(study.lock['cohort']['features'], outcomes, inputs['assumptions'],
                               inputs['revenue_config'], controls)
    totals = {r.relationship_id:r.total_eur for r in actuals}
    partitions = {split: dict(study_lock_sha256=study.lock_hash, split=split,
        rows=[dict(row, outcome_eur=str(totals[row['relationship_id']]))
              for row in study.lock['cohort']['assignments'] if row['split']==split])
        for split in ('calibration', 'holdout')}
    if any(not p['rows'] for p in partitions.values()):
        fail('C_GROUP', '$.split', 'both calibration and holdout must contain independent groups')
    study.verified_inputs()
    try:
        vault.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        fail('C_STATE', '$.vault', 'custodian preparation already exists; no overwrite')
    seals = {}
    for split, document in partitions.items():
        path = vault/(split+'.json')
        _write_new(path, document)
        seals[split] = dict(sha256=hashlib.sha256(_bytes(path)).hexdigest(), rows=len(document['rows']))
    attestation = dict(version='1.0', study_lock_sha256=study.lock_hash,
        predictions_sha256=digest(predictions), source_seals=study.lock['manifest']['source_seals'],
        custodian_ref=custodian_ref, coverage='complete_frozen_cohort', partitions=seals)
    _write_new(vault/'attestation.json', attestation)
    _write_new(study.directory/'calibration_released.json', partitions['calibration'])
    study._audit('CUSTODIAN_RECONCILED_COMPLETE_COHORT_AND_SEALED_PARTITIONS')
    return attestation
