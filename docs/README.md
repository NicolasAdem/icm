# ICM Documentation Index

This folder is organized in three layers:

| Layer | Contents | Distributable? |
|---|---|---|
| `docs/` (top level) | Current technical truth: methodology, configuration, parameter provenance, validation audits | Yes — part of the partner cut (see `PARTNER_CUT.md`) |
| `docs/internal/` | Commercial strategy, outreach templates, branding, historical assessment | **Never** |
| `docs/sessions/` | Working-session handovers and plans (project-management trail) | **Never** |

## Current technical documents

- `MODEL_THEORY.md` — full methodology written from the code: three-stage
  Acquired/Before/After architecture, income and tax semantics, the monthly
  ledger and conservation identity, CLV scoring, cross-sell attach model,
  ROE/bisection pricing, determinism, and an explicit limitations section
  (§12). The document a model-validation team reads first.
- `CONFIGURATION_GUIDE.md` — three-layer configuration model, institution
  onboarding, and API key modes.
- `PARAMETER_PROVENANCE.md` — source and verification status of every
  calibrated parameter.
- `ICM_Parameter_Validation_2024-2025.md` — source-backed validation notes
  for key Belgian model parameters.
- `ICM-Calibration-Data-Europe-Pensions-COL-LifeTables-2024-2025.md` —
  calibration research pack (pensions, cost of living, life tables).
- `VALIDATION_FINDINGS.md` — findings register from the validation sprints.
- `ICM_CoL_Sigmoid_Audit.md` — audit of the legacy cost-of-living sigmoid
  and its C13 structural replacement.
- `ICM_Counterfactual_Rent_Audit.md` — audit of the item-11 counterfactual
  rent offset.
- `PARTNER_CUT.md` — the recipe for the distributable subset of this
  repository (operational tooling; itself excluded from the cut).

## Validation pipeline

The back-test, calibration review, and edge-case hardening pipeline lives in
[`../backend/data/back-test/`](../backend/data/back-test/):

- `VALIDATION_RUNBOOK.md` — end-to-end instructions for all validation goals
- `backtest_runner.py` — three modes: synthetic monotonicity, real-data
  scoring, Pearson r correlation
- `calibration_review.py` — compares parameters against 2024–2025 Belgian
  benchmarks
- `intake_validator.py` / `make_pilot_params.py` / `edge_case_probe.py` —
  pilot intake, parameter derivation, and edge-case hardening
- `sample_clients.csv` — ten-row template with correct mortgage fields

## Interactive docs

When the Flask app is running, the browser documentation is served at
`/docs` from `frontend/icm_docs.html`.

## Placement policy

New documents go to the top level only if they describe the current state of
the model or its calibration. Strategy, outreach, and branding material goes
to `internal/`. Session handovers and plans go to `sessions/`. Superseded
documents are deleted — git history is the archive.
