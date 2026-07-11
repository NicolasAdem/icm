# Partner Cut — Distributable Repository Subset

**Purpose.** Defines exactly what a data partner (or any external technical
reviewer) may receive when the repository is shared. The full repository is
private and is never shared as-is. Any distribution is produced by the
recipe below — nothing else.

**Principle.** The partner cut contains the complete working model — code,
configuration, tests, calibration data, and current technical documentation —
and nothing about strategy, other counterparties, session history, or
secrets. A stranger receiving the cut finds one consistent story: an
unvalidated single-country prototype with a fully built validation pipeline,
seeking its first back-test.

## Included

| Path | Rationale |
|---|---|
| `app.py`, `regenerate_golden.py`, `pytest.ini`, `requirements.txt`, `README.md`, `.gitignore` | Runnable root |
| `backend/` (see exclusions) | Full engine, simulators, model, data |
| `config/` | Parameters, country packs, institution configs |
| `tests/` | Complete suite — the test surface is part of the deliverable |
| `frontend/` | Simulator + interactive docs, including `static/` branding media |
| `docs/` top level only (minus `PARTNER_CUT.md`) | `README.md`, `MODEL_THEORY.md`, `CONFIGURATION_GUIDE.md`, `PARAMETER_PROVENANCE.md`, parameter validation + calibration packs, audits, `VALIDATION_FINDINGS.md` |
| `backend/data/acquisition_docs/` — DataSpec, Research Data Agreement draft, one-page technical summary only | The documents the partner conversation is built on |

## Excluded — never in any cut

| Path | Reason |
|---|---|
| `.env` | Secrets |
| `.git/`, `__pycache__/`, `.pytest_cache/`, `venv/` | Internals/artifacts |
| `docs/internal/` | Strategy, outreach templates, branding, historical assessment |
| `docs/sessions/` | Session handovers and plans |
| `current-state.txt` | Internal project status |
| `backend/data/back-test/hypotheekwinkel/` | Names and contains material from a specific third party; must never reach a different counterparty |
| `backend/data/acquisition_docs/ICM_DataPartner_OutreachStrategy.pdf` | Internal outreach strategy |
| `docs/PARTNER_CUT.md` | This recipe itself — names the excluded counterparty by operational necessity |

## Recipe (PowerShell, run from `C:\dev`)

```powershell
$src = "C:\dev\icm"
$cut = "$env:USERPROFILE\Downloads\icm_partner_cut_$(Get-Date -Format yyyy-MM-dd)"
Remove-Item $cut, "$cut.zip" -Recurse -Force -ErrorAction SilentlyContinue

$skipDirs  = @('.git','__pycache__','.pytest_cache','venv','.venv',
               'internal','sessions','hypotheekwinkel')
$skipFiles = @('.env','current-state.txt','PARTNER_CUT.md',
               'ICM_DataPartner_OutreachStrategy.pdf')

Get-ChildItem $src -Recurse -File | Where-Object {
    $rel = $_.FullName.Substring($src.Length + 1)
    $parts = $rel -split '\\'
    -not ($parts | Where-Object { $skipDirs -contains $_ }) -and
    ($skipFiles -notcontains $_.Name)
} | ForEach-Object {
    $rel  = $_.FullName.Substring($src.Length + 1)
    $dest = Join-Path $cut $rel
    New-Item -ItemType Directory -Path (Split-Path $dest) -Force | Out-Null
    Copy-Item $_.FullName $dest
}

Compress-Archive -Path "$cut\*" -DestinationPath "$cut.zip"
Remove-Item $cut -Recurse -Force
Get-Item "$cut.zip" | Select-Object Name, @{n='SizeMB';e={[math]::Round($_.Length/1MB,2)}}
```

## Verification before any send

Run inside the extracted cut — both must return nothing:

```powershell
Get-ChildItem -Recurse | Select-String -Pattern "Hypotheekwinkel","Casier" -List
Get-ChildItem -Recurse -Include ".env","*handover*","*Outreach*","*Commercialization*"
```

Then run the suite inside the cut (`python -m pytest -q`) — it must pass at
the same count as the source repository.
