param(
    [Parameter(Mandatory=$true)][string]$StudyDir,
    [Parameter(Mandatory=$true)][string]$ReleaseSha256,
    [Parameter(Mandatory=$true)][string]$Python,
    [Parameter(Mandatory=$true)][ValidateSet('analyst-origin','custodian-outcomes','analyst-fit','custodian-evaluate')][string]$Phase,
    [string]$CustodianRef
)
$ErrorActionPreference = 'Stop'
$Cli = Join-Path $PSScriptRoot '../backend/data/back-test/stage3_study.py'
$Manifest = Join-Path $PSScriptRoot 'stage3_manifest.json'
function Run-Stage3 { & $Python -I -S -B $Cli @args; if ($LASTEXITCODE -ne 0) { throw 'Stage 3 stopped: invalid or incomplete run' } }
if ($Phase -eq 'analyst-origin') {
    Run-Stage3 verify-release --manifest $Manifest --sha256 $ReleaseSha256 --output "$StudyDir/release_check.json"
    Run-Stage3 intake --delivery "$StudyDir/delivery/delivery.json" --output-dir "$StudyDir/prepared"
    Run-Stage3 split --prepared "$StudyDir/prepared" --output "$StudyDir/split.json"
    Run-Stage3 freeze --prepared "$StudyDir/prepared" --split "$StudyDir/split.json" --release $Manifest --release-sha256 $ReleaseSha256 --output-dir "$StudyDir/analyst" --receipt "$StudyDir/receipts/study.json"
    Run-Stage3 score --study "$StudyDir/analyst" --receipt "$StudyDir/receipts/study.json"
}
if ($Phase -eq 'custodian-outcomes') {
    if ([string]::IsNullOrWhiteSpace($CustodianRef)) { throw 'An approved bank custodian evidence reference is required' }
    Run-Stage3 prepare-outcomes --study "$StudyDir/analyst" --receipt "$StudyDir/receipts/study.json" --source-ledger "$StudyDir/custodian/source_ledger.json" --outcomes "$StudyDir/custodian/outcomes.json" --controls "$StudyDir/custodian/controls.json" --vault "$StudyDir/vault" --custodian-ref $CustodianRef --attestation-receipt "$StudyDir/receipts/attestation.json"
}
if ($Phase -eq 'analyst-fit') {
    Run-Stage3 fit --study "$StudyDir/analyst" --receipt "$StudyDir/receipts/study.json" --attestation "$StudyDir/receipts/attestation_payload.json" --attestation-receipt "$StudyDir/receipts/attestation.json" --fit-receipt "$StudyDir/receipts/fit.json"
}
if ($Phase -eq 'custodian-evaluate') {
    Run-Stage3 evaluate --study "$StudyDir/analyst" --receipt "$StudyDir/receipts/study.json" --fit-receipt "$StudyDir/receipts/fit.json" --holdout "$StudyDir/vault/holdout.json" --coverage "$StudyDir/vault/coverage.json" --output-dir "$StudyDir/report" --report-receipt "$StudyDir/receipts/report.json"
    Run-Stage3 verify-report --study "$StudyDir/analyst" --receipt "$StudyDir/receipts/study.json" --report-dir "$StudyDir/report" --report-receipt "$StudyDir/receipts/report.json"
    Run-Stage3 export-aggregates --study "$StudyDir/analyst" --receipt "$StudyDir/receipts/study.json" --report-dir "$StudyDir/report" --report-receipt "$StudyDir/receipts/report.json" --output-dir "$StudyDir/share"
    Run-Stage3 export-replay --study "$StudyDir/analyst" --receipt "$StudyDir/receipts/study.json" --report-dir "$StudyDir/report" --report-receipt "$StudyDir/receipts/report.json" --vault "$StudyDir/vault" --output-dir "$StudyDir/private-replay"
}
