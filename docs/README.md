# ICM Documentation Index

This folder keeps only the active reference documents at the top level. Time-bound planning,
assessment, and outreach artifacts have been moved to [`archive/`](./archive/).

## Current documents

- `CONFIGURATION_GUIDE.md` — three-layer configuration model, institution onboarding, and auth modes
- `ICM_Branding_Guidelines.md` — active design and voice guidance
- `ICM-Calibration-Data-Europe-Pensions-COL-LifeTables-2024-2025.md` — calibration research pack
- `ICM_Parameter_Validation_2024-2025.md` — parameter validation notes

## Validation pipeline

The back-test, calibration review, and edge-case hardening pipeline lives in
[`../backend/data/back-test/`](../backend/data/back-test/).

- `VALIDATION_RUNBOOK.md` — end-to-end instructions for all four validation goals
- `backtest_runner.py` — three modes: synthetic monotonicity, real-data scoring, Pearson r
- `calibration_review.py` — compares parameters against 2024–2025 Belgian benchmarks
- `edge_case_probe.py` — nine synthetic edge cases, six anomaly detectors
- `sample_clients.csv` — ten-row template with correct mortgage fields

Full test suite status: **2,098 passed, 8 skipped (2 documented known issues, 6 environment-dependent), 0 failed** (July 2026).

## Interactive docs

When the Flask app is running, the browser documentation is served at `/docs` from
`frontend/icm_docs.html`.

## Archive policy

Files belong in `archive/` when they are historical snapshots, completed release-planning
material, or documents that describe a superseded project state rather than the current
repository.