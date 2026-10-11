# Stage 3 Belgian 60-month ranking study: release runbook

This replaces the legacy validation/tuning instructions. Use `stage3_study.py`.
The old CSV/lifetime runner, `divisor`, pricing endpoints and residual-tuning
tools do not implement this study. There is no EDW/Freddie or arbitrary-bank-CSV
adapter. The release consumes B1 typed canonical JSON; the bank supplies and
approves its mapping. No missing income, balances, own funds or allocations are
manufactured. Product inventories are nested in canonical personal features,
rather than the illustrative separate CSV files proposed in the verdict.

The question is raw nominal lender-only After_60m ranking improvement over
personal original principal × accepted annual rate. B5 excludes insurance
fees/commissions from both forecast and actual. The population is Belgian EUR
fixed-rate amortising owner-occupied purchase loans, working-age salaried clients
with observed personal net income and complete opening balances. Joint clients
use personal allocations and remain together in connected groups. No profit,
pricing, lifetime, causal or deployment claim is supported by this software test.

## Release preparation and offline acceptance

Provision the exact bank-approved CPython interpreter identified by version and
SHA-256 in `release/requirements-stage3.lock`. Production and rehearsal use the
standard library only; no pip or network installation is needed. `-I -S` ignores
environment/user imports. Every CLI process denies socket creation, DNS/network
operations and child commands with an audit hook. Use the bank's offline host
policy as well; this package does not change the host firewall.

The manifest names the actual source snapshot, never baseline e95f99b as repaired.
`owner_commit: null` explicitly means a source candidate pending owner adoption.
The owner reviews and commits it separately, then independently adopts the
manifest hash. Code/protocol/runtime changes require a new manifest, bundle and
rehearsal before labels; substantive changes after labels need an untouched
holdout/new study. Do not edit hashes to disguise changed files.

The delivered candidate already has a manifest. For a new candidate, create the
manifest in a fresh release tree (publication refuses overwrite), then package
the reviewed `release/bundle_files.json` allowlist:

```powershell
$Python = 'C:\BankApprovedPython\python.exe'
$Cli = 'backend/data/back-test/stage3_study.py'
# Only when no manifest exists in this new candidate:
& $Python -I -S -B $Cli make-release --output 'release/stage3_manifest.json'
if ($LASTEXITCODE -ne 0) { throw 'Release creation failed' }
$ReleaseSha256 = (Get-FileHash 'release/stage3_manifest.json' -Algorithm SHA256).Hash.ToLower()
& $Python -I -S -B $Cli bundle --manifest 'release/stage3_manifest.json' --sha256 $ReleaseSha256 --output 'stage3-bank.zip'
if ($LASTEXITCODE -ne 0) { throw 'Bundle failed' }
& $Python -I -S -B 'release/rehearse.py' --bundle 'stage3-bank.zip' --directory 'D:\ICM-Rehearsal\fresh-01' --release-sha256 $ReleaseSha256
if ($LASTEXITCODE -ne 0) { throw 'Offline rehearsal failed' }
```

The rehearsal extracts to a new directory, runs separate offline processes,
tests failures, checks `share/` for personal rows, and verifies private replay
after relocation. Its fabricated records prove mechanics only. The bundle has
no partner rows, legacy client fixtures, outreach, demo media, `.env`, credentials,
Git history or runtime downloads. Rehearsal fixtures are explicitly SYNTHETIC.

## External bank gates and delivery

Use separate analyst/custodian OS identities. Analyst cannot read source outcomes
or holdout partitions. The custodian independently retains each receipt in
immutable storage before the next phase. Local hashes/state files are integrity
checks, not authentication or OS access controls. Grant analyst read access to
the label-free `receipts/attestation_payload.json`, not the vault. Custodian must
adopt the fit receipt before allowing holdout evaluation. No bank ACL deployment
is claimed by the local rehearsal.

Create an approved empty `$StudyDir` and its `receipts/` directory. The complete
fabricated delivery shape is in `tests/fixtures/stage3/rehearsal/`; its figures
and evidence references cannot substitute for bank inputs. All contracts are
under `config/stage3/`. Required empirical slots remain intentionally empty.
Supply effective bank configuration in the delivery; do not edit signed release
templates or economic coefficients.

`delivery/delivery.json` has exactly `version: "1.0"`, `inputs`, `source_seals`.
Each input has `path` relative to the delivery directory and `sha256` of the
exact file bytes. Paths must stay within that directory. Required input roles:

| Role | Required bank evidence/content |
|---|---|
| features | Typed origin features, observed holdings/debts and personal shares; no outcomes |
| links | Complete person/relationship/loan/account links, including excluded bridging people |
| assumptions | Approved FTP roles/rates, net fees, overdraft terms, source-dated profession mappings/net scenario and allocation agreement |
| curves | Sealed profession and CoL snapshots with source dates/hashes |
| accrual_config | Explicit monthly rate conventions and current-account cash routing |
| revenue_config | Actual FTP/allocation versions, ledger 1.1, approved reconciliation tolerance |
| existing_debt_fees | Sourced fee schedule for every existing lender debt, including explicit zeros |
| bank_mapping | Approved feature/product/link/revenue mappings, personal attribution, recoveries, reversals, closure zeros, coverage and authority |
| study_config | Explicit own-funds drainage policy and source reference |
| source_manifest | Closed pre-outcome control declaration, counts and precision assessment below |

The custodian supplies three `source_seals`: `source_ledger`, `outcomes`,
`controls`. Only hashes reach the analyst. Custodian files are
`custodian/source_ledger.json`, `custodian/outcomes.json`, `custodian/controls.json`.
The raw source is hashed as opaque bytes; canonical outcomes and independent
posting controls obey B1/B5 schemas. Controls must come independently from the
bank ledger, never from model predictions or reverse-engineered outcome totals.
Every fixed eligible relationship must have complete 60-month coverage, including
adverse events and deposits after payoff. Gaps halt the whole evaluation.

Source manifest fields are exactly `version`, `data_kind`, `supplied_rows`,
`extract_cutoff`, `origin_audit_ref`, `allocation_approval_ref`,
`coverage_approval_ref`, `execution_authority_ref`, `sampling_ref`,
`independent_outcomes`, `blinded_before_outcomes`, `precision_assessment`,
`bank_comparator`. Required evidence refs are nonblank, control flags true.
These are bank attestations; software cannot authenticate the source's truth.
The precision assessment requires `adequate`, `blinded_before_outcomes`,
`evidence_ref`, `minimum_holdout_groups` (bank-supplied integer at least 2).
Each represented holdout vintage also needs two independent groups. There is no
default promising statistical power. Session 2 economic decisions 1–4 remain
deferred; the bank must supply the specific figures this release requires.

Bank comparator fields are `status`, `version`, `training_cutoff`, `target`,
`records`. Status agrees with mapping: `unavailable`, `eur_forecast`, or
`ranking_score_prespecified_affine`. Unavailable has no records. Otherwise target
is `lender_only_60m_excluding_insurance`; each record has `relationship_id`,
`origin_date`, `as_of_date`, `value`. Dates must be known by that actual origin.
Missing forecasts never reduce the primary cohort. Available holdout subsets
are reported separately. A bank score conversion uses only available calibration
rows in its prespecified nonnegative affine family; EUR forecasts need no fit.
Secondary paired comparisons never replace the primary ICM-versus-naive decision.

## Exact run order on arrival

Run from the extracted release root. Set only approved bank paths/interpreter
and the independently adopted manifest hash. Execute the offline rehearsal above
and accept `rehearsal_result.json` before real labels. `run_stage3.ps1` contains
the full exact CLI arguments and throws immediately after every nonzero exit.
Run each phase under its stated identity, with receipt adoption between phases:

```powershell
$StudyDir = 'D:\ICM-Study\BE60-2026-01'
$Python = 'C:\BankApprovedPython\python.exe'
$ReleaseSha256 = Read-Host 'Independently adopted release manifest SHA-256'

# Analyst: verify -> count origin exclusions -> split -> freeze -> score without labels
& './release/run_stage3.ps1' -StudyDir $StudyDir -Python $Python -ReleaseSha256 $ReleaseSha256 -Phase analyst-origin

# Custodian: reconcile ALL eligible actuals -> seal both partitions -> release calibration
& './release/run_stage3.ps1' -StudyDir $StudyDir -Python $Python -ReleaseSha256 $ReleaseSha256 -Phase custodian-outcomes -CustodianRef (Read-Host 'Approved custodian evidence reference')

# Analyst: fit once; custodian independently adopts post-fit receipt
& './release/run_stage3.ps1' -StudyDir $StudyDir -Python $Python -ReleaseSha256 $ReleaseSha256 -Phase analyst-fit

# Custodian: evaluate -> verify report -> aggregate export -> private replay
& './release/run_stage3.ps1' -StudyDir $StudyDir -Python $Python -ReleaseSha256 $ReleaseSha256 -Phase custodian-evaluate
```

No manual correlation/divisor, parameter tuning, second fit, split-seed search or
post-outcome exclusion is permitted. Complete artifacts refuse overwrite. A
technical hash failure before labels may be retried after restoring identical
bytes. After fit/evaluation claims are consumed, interrupted or invalid runs
cannot be retuned/repeated. Preserve diagnostics and consult bank governance;
never delete claims to retry. A valid non-significant result exits 0. Invalid
inputs, coverage, hashes, gates or reports exit nonzero, including SYNTHETIC runs
with failed gates; their diagnostics cannot be exported as successful reports.
`analyst/cli_attempts.jsonl` records command/exit/reason metadata for successful
and failed study operations, without supplied rows. If its destination cannot
be written, the operation fails nonzero. Pre-freeze failures are reported to
stderr; the rehearsal retains every expected failure exit in its evidence.

## Final artifacts and sharing

| Artifact | Required evidence |
|---|---|
| release_check.json | Adopted source snapshot and exact runtime verified |
| prepared/cohort_flow.json | Supplied = eligible + excluded + duplicate copies; all/primary reasons by vintage and sole/joint; later indices counted |
| prepared/origin_inputs; canonical/origin_decisions.json | Original origin inputs/decisions retained privately; no filled missing values |
| split.json; analyst/study_lock.json | Connected memberships, deterministic 50/50 groups and full effective hashes |
| analyst/predictions.json; forecast_components.json; ledger_checks.json | Raw score component reconciliation, 60 months, no omitted clients, negative/overdraft prevalence |
| vault/coverage.json; attestation.json; receipts/attestation.json | Whole-cohort coverage and both partition seals before calibration release |
| analyst/fit_lock.json; comparator_fit.json; receipts/fit.json | Single constrained fit and frozen secondary comparator conversion |
| report/report.json; report.md; evaluation.json | Provenance label, raw/naive rhos, paired delta, intervals, 10,000 draws/seed/undefined counts, gates and decision |
| report/checks.json; cohort_flow.json; split_counts.json; bank_comparison.json | Completeness, exclusions, split totals and separate comparator subset |
| receipts/report.json | Adopted exact hashes for every aggregate report artifact |
| share/ | Verified aggregate files only; no personal IDs, canonical or source rows |
| private-replay/ | BANK PRIVATE: original/canonical inputs, source seals, assignments, predictions, fits, canonical outcomes/controls, report and replay manifest |

Raw partner ledger bytes remain in custody; replay retains their hash, not a
second raw source copy. Verify a relocated private replay without refitting:

```powershell
$ReplaySha256 = Read-Host 'Independently retained private replay manifest SHA-256'
& $Python -I -S -B 'backend/data/back-test/stage3_study.py' verify-replay --directory "$StudyDir/private-replay" --manifest-sha256 $ReplaySha256
if ($LASTEXITCODE -ne 0) { throw 'Private replay failed' }
```

Only bank-approved `share/` may leave custody. No command transmits files. Bank
small-cell disclosure policy and sharing permission remain external gates.
Maintain exact runtime/source receipts with the bank study archive.

Maintainers run `python -m pytest -q` for the complete repository regression.
B8 notes record every skip and the synthetic substitution for the legacy CSV
smoke fixture. Bank acceptance uses the independent standard-library rehearsal,
so no Flask, pytest, Hypothesis, legacy fixtures or live FX are required there.
