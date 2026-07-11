# ICM — Session Handover (2026-07-06)

Paste this document into a new chat to continue work on the Intertemporal
Capital Model. It supersedes ICM_Session_Handover_2026-07-04.md. Repo:
https://github.com/NicolasAdem/icm — working copy at C:\dev\icm (OneDrive
copy is legacy; do not use it). The repo is private: upload a zip of the
working copy at session start (skip .git/__pycache__/.pytest_cache/venv;
include tests/fixtures, config/, docs/, frontend/js/state.js). PowerShell
Compress-Archive produces backslash-separated zips — extract with Python
zipfile normalizing '\\' to '/' in entry names, not with unzip.

Suite state at handover (Linux sandbox): 2065 passed, 6 skipped, 817
subtests, synthetic validation 5/5. Windows equivalent expected:
2017 passed, 54 skipped (48 tests are environment-skipped on Windows;
total 2071 either way). +19 tests vs the 2026-07-04 baseline (4 C13
calibration-facts guards + 15 pilot-pipeline guards). Goldens untouched
all session. VERIFY THE WINDOWS SUITE AND COMMIT/PUSH FIRST if the
2026-07-06 session's files were added but not yet committed.

## What the ICM is

A simulation engine that projects a bank client's entire financial life
month-by-month (income by profession curve, taxes per country, cost of
living, products) and computes two scores per scenario: net worth (client
wealth) and potential_score (the bank's discounted lifetime profit — the
CLV, exported by app.py as clvScore). The commercial claim: the CLV delta
(After minus Before a mortgage) prices the true value of a mortgage
client. Goal: validate with a real bank backtest, then monetize. Honest
positioning (agreed with Nicolas 2026-07-06): unvalidated single-country
prototype seeking one bank data partner; no licensing-value claims until
the delta↔realised-revenue correlation exists; deal talk follows the
backtest, not the reverse.

## What was done in the 2026-07-06 session

1. C10 RESOLVED — commercial narrative re-derived. Full sample-book grid
   with the item-11 rent correction on: aggregate delta −1.3033 → +0.5848
   (imputation /350), 9/10 positive, robust across 2.7–4.8% rent yields
   (+0.19 → +1.34). Residual negative (C006, 2016 vintage, 1.60%, small
   loan, big deposit book) is genuine thin-NIM economics — that
   discrimination IS the product. Relative uplift near-monotone in client
   youth/thinness (+59% of Before-CLV for the 24yo on €2,400/mo, ~0–1%
   for wealthy mid-40s). Single source for all outreach numbers:
   docs/ICM_Commercial_Narrative_2026-07.md (claims sign+ordering only;
   §5 lists the hard no-claims; §6 has the outreach paragraph; §7 is the
   open materials checklist).
2. C13 DIAGNOSED (recalibration deliberately deferred — data work). The
   handover's either/or resolves to: fraction_available is broken, the
   floor is fine. Three defects: f=1.0 at the €2,000 anchor (minimum-wage
   earner consumes €0); savings fraction DECREASES with income (inverted
   vs reality); gross-anchored curve fed NET income. Sigmoid branch is
   dead below net €3.9k–€6.1k → effective model is "consume the €1,450
   leefloon floor" → 40–65% savings rates → CLV LEVELS overstated est.
   1.6–2.5×. Decisive: DELTAS are robust — floor swept 1450→2600 and
   cross-checked vs the aspects model: aggregate delta moves ≤6%, 9/10
   sign pattern identical, ordering Spearman 0.976. The aspects model as
   shipped is NOT the fix (charges even less than the floor for singles).
   Full evidence + recalibration prescription:
   docs/ICM_CoL_Sigmoid_Audit.md. Guard pinning the diagnosed behaviour
   (designed to fail on recalibration):
   tests/test_col_sigmoid_calibration_facts.py.
3. Pilot ingestion gap CLOSED. backtest_runner.py could not ingest the
   one field the item-11 correction depends on. Now: optional CSV columns
   current_monthly_rent and borrower_type (FTB/OTHER/BTL) thread onto
   InputProject; bad values fail the ROW loudly (never silently
   re-inferred); both are echoed into the scored output for bank-side
   reconciliation. Guard: tests/test_backtest_runner_pilot_fields.py
   (incl. never-for-BTL with stated rent; one bad row doesn't poison the
   batch).
4. NEW intake_validator.py (backend/data/back-test/): pre-flight for
   partner deliveries. 8 error classes / 7 warning classes, line-numbered,
   SCOREABLE/BLOCKED verdict, exit code for scripting. Contract (tested):
   SCOREABLE ⇒ the runner scores every row ok. Pilot-specific: W2 fires
   if the rent column is absent, W3 reports the imputation-fallback rate,
   W6 reports correlate-mode readiness. Guard: tests/test_intake_validator.py.
5. NEW make_pilot_params.py (backend/data/back-test/): derives pilot
   configs from the shipped config with provenance-stamped overrides
   (_pilot_provenance block) — a pilot config is a command, not a fork.
   Rent flag ON by default (explicit override can disable for A/B).
   Handles the countries/-resolution trap (see gotchas). Guard:
   tests/test_make_pilot_params.py.
6. End-to-end dry run proven: make_pilot_params → intake_validator →
   backtest_runner on a synthetic bank delivery (sample book + observed
   rents + explicit FTB): 10/10 ok, and with observed rents even C006
   flips positive (+0.078) — its actual rent beats the small imputed one.

## Data-day runbook (now three commands)

    python backend/data/back-test/make_pilot_params.py --out pilot/parameters.json
        [--set OwnerOccupiedImputedRentMultiplier=…]
        [--set <bank transfer-curve params>=…]
    python backend/data/back-test/intake_validator.py --csv delivery.csv --output intake_report.json
    python backend/data/back-test/backtest_runner.py --mode backtest --csv delivery.csv --params pilot/parameters.json

When realised_revenue_5yr is filled by the partner: --mode correlate on
the same file; --mode divisor recalibrates ScoreRescaleDivisor.

## Model economics to remember

- Transfer pricing is deposit-funded by design: mortgage NIM = rate −
  1.0%; deposits earn 2.75% − rate. Configurable; a pilot reruns with the
  bank's own transfer curve via make_pilot_params overrides.
- DEFENDED STORY (supersedes all prior): corrected for the housing
  counterfactual, 2018-19 FTB vintages price positive; residual negatives
  are genuine thin-NIM cases; uplift concentrates on young/thin clients.
  Sign + ordering claims only — NO EUR levels (divisor placeholder), NO
  CLV level claims (C13, quantified 1.6–2.5× overstatement), BE only.
- Score field in regression fixtures = net worth; CLV lives in
  potential_score. The purchased property is never added to client assets
  (pre-existing design; affects net-worth score only, not CLV).

## Honest status, split by severity

(A) Provisional numbers — must be replaced before backtest sign-off
1. Insurance FeePerYear values (MLI 105, Home 75 EUR/yr) PROVISIONAL.
2. ScoreRescaleDivisor = 100,000 placeholder; --mode divisor recalibrates.

(B) Known approximations & gaps — documented, not blocking
3. Curve mode applies today's net/gross tax ratio across the whole
   trajectory (documented in simulator_income.py).
6. Cross-sell calibration BE-only (intake validator W5 warns on non-BE).
7. Unused priors segments (by_ltv_bucket, joint_conditionals, by_lender).
8. B8 OPEN: be.json line-by-line re-verification against
   ICM_Parameter_Validation_2024-2025.md still not done.

(C) Modeling choices a bank quant will challenge — prepared answers
9. Deposit-funded transfer pricing → rerun with bank's curve (one command).
11. Counterfactual rent → docs/ICM_Counterfactual_Rent_Audit.md §6.
12. Cross-sell attach rates from broker data → pilot recalibrates from
    the bank's own attach rates.
13. CoL calibration → docs/ICM_CoL_Sigmoid_Audit.md §7 has the one-liner
    (levels known-inflated and not claimed; delta ranking stress-tested,
    ≤6% / ρ=0.976). RECALIBRATION OPEN — see next steps.
14. OPEN: flag default flip (OwnerOccupiedImputedRentEnabled) — bundle
    with C13 recalibration so goldens regenerate ONCE
    (test_shipped_config_has_flag_disabled guards the shipped state).

## Recommended next-session order

1. B8 — line-by-line be.json re-verification against
   ICM_Parameter_Validation_2024-2025.md. One grinding session; log any
   corrections in PARAMETER_PROVENANCE.md. Builds the sourcing muscle
   for item 2.
2. C13 recalibration + item 14, as ONE cause-named commit: source Statbel
   HBS consumption by income decile × household size (+ CEBUD for the
   floor), refit the sigmoid (savings fraction must RISE with income, ≈0
   at min wage) OR recalibrate the aspects model — one, not both; flip
   the flag default; regenerate goldens once; update
   test_col_sigmoid_calibration_facts.py (it is designed to fail); rerun
   the audit doc's §4/§5 tables; lift the narrative doc's no-levels rule
   if levels stabilise.
3. Materials alignment — ICM_Commercial_Narrative_2026-07.md §7 checklist
   (outreach PDF → §6 language; DataSpec adds current_monthly_rent and
   borrower_type; icm_docs.html/README retire the dead story).

## Environment gotchas (cost real time; do not rediscover)

- backtest_runner.load_parameters resolves countries/ RELATIVE TO THE
  PARAMS FILE PATH. A params file outside config/ silently loses be.json
  → "no life-expectancy entry found" on every client. make_pilot_params
  handles this (symlink/copy); guarded in test_make_pilot_params.
- _f() CSV helper returns the default on unparseable input — never use it
  where bad data must fail loudly (pilot columns parse directly).
- Tests importing backtest-dir modules: the directory name contains a
  hyphen — import by path via importlib.util (see the three new test
  files for the pattern).

## Key file map (additions this session marked +)

- Engine core: backend/simulators/simulator_finances_of_person.py
  (counterfactual rent offset + segment resolution, unchanged this
  session), simulator_cost_to_live.py (READ-ONLY this session; C13
  defects live in _calculate_fraction_available), simulator_income.py
- Backtest kit: backend/data/back-test/backtest_runner.py (+ pilot column
  ingestion), + intake_validator.py, + make_pilot_params.py,
  edge_case_probe.py, sample_clients.csv
- Config: config/parameters.json (OwnerOccupiedImputedRentEnabled=false —
  shipped state guarded), config/countries/be.json (floor 1450/450
  validated; sigmoid anchor 2000)
- Docs: + docs/ICM_Commercial_Narrative_2026-07.md (single source for
  outreach numbers), + docs/ICM_CoL_Sigmoid_Audit.md (C13),
  docs/ICM_Counterfactual_Rent_Audit.md (item 11)
- Guards: + tests/test_col_sigmoid_calibration_facts.py,
  + tests/test_backtest_runner_pilot_fields.py,
  + tests/test_intake_validator.py, + tests/test_make_pilot_params.py,
  tests/test_counterfactual_rent_offset.py, test_icm_regression.py

## Working agreement that produced these results

Reproduce in sandbox before changing anything; never regenerate goldens
without naming the cause; every fix ships with a guard test that makes
the silent-failure mode impossible; audits that defer their fix ship a
guard PINNING the diagnosed behaviour so recalibration must be deliberate;
provisional numbers are marked PROVISIONAL with derivation notes, never
silently invented; pilot configs are derived commands with provenance,
never hand-edited forks; commit and push after every green session.
