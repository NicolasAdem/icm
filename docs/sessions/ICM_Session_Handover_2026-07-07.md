# ICM — Session Handover (2026-07-07)

Paste this document into a new chat to continue work on the Intertemporal
Capital Model. It supersedes ICM_Session_Handover_2026-07-06.md. Repo:
https://github.com/NicolasAdem/icm — working copy at C:\dev\icm (OneDrive
copy is legacy; do not use it). The repo is private: upload a zip of the
working copy at session start (skip .git/__pycache__/.pytest_cache/venv;
include tests/fixtures, config/, docs/, frontend/js/state.js,
backend/data/hbs_2024/). PowerShell Compress-Archive produces
backslash-separated zips — extract with Python zipfile normalizing '\\'
to '/' in entry names, not with unzip.

Suite state at handover (Linux sandbox): 2087 passed, 7 skipped, 792
subtests, synthetic validation 5/5. +22 tests vs the 2026-07-06 morning
baseline (18 B8 pins + C13 guard rewrites net). GOLDENS REGENERATED ONCE
this session, cause-named: C13 recalibration + item-14 flag flip, one
commit. VERIFY THE WINDOWS SUITE AND COMMIT/PUSH FIRST if this session's
files were added but not yet committed.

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

## What was done in the 2026-07-06 evening session

1. B8 CLOSED — be.json line-by-line re-verification against
   ICM_Parameter_Validation_2024-2025.md: ZERO corrections needed. Both
   external anchors re-verified against primary sources (POD MI circular:
   leefloon 1,314.20 Feb-2025 exactly as cited; GGMMI 1,994.18→2,029.88
   Apr-2024). Bonus: realised leefloon indexation 1,314.20→1,340.47
   (Mar-2026) ≈ 2.0%/yr — the shipped floor-growth value is empirically
   dead-on. Life table passed a full consistency battery (e0 M80.19/
   F84.31/U82.29 = Statbel 2024). Log: PARAMETER_PROVENANCE.md B8 section.
   Guard: tests/test_be_json_validated_facts.py (18 pins — silent edits to
   doc-validated values now fail a named test). Known-weak spots logged,
   none blocking: young-cohort investment fractions slightly above the
   doc's advisory band (deferred); IncomeRetirementFraction/Minimum
   unvalidated; ProfessionList RECONSTRUCTED (fallback-only); insurance
   fees PROVISIONAL (A1). NEW WATCH ITEM: SyRB abolition JULY 2026 drops
   the IRB capital charge ~1.7%→~1.1% — a pilot anchored post-Jul-2026
   should override MortgageEquityFraction via make_pilot_params, not
   inherit 0.017.

2. C13 CLOSED — CoL recalibration executed per the audit's §6, as ONE
   cause-named commit with item 14. Data: Statbel HBS 2024
   (EBM_2024_NL_02SEP25.XLSX, one wave newer than planned; Nicolas
   downloaded it past the site's bot-wall). Target: cash consumption
   (COICOP 0 minus imputed rent 042; actual rent retained — item-11
   offset handles the After double-count) by income quartile, against the
   survey's own avg real income per group. Observed savings fractions
   (−7.6/+14.5/+21.0/+41.8%) empirically confirmed the diagnosis. New
   curve: f(y) = 0.67·(1−exp(−0.000175·(y−1840))), y NET EUR/mo; fitted
   y0=1840 lands in the net-minimum-wage band, so "zero savings at min
   wage" emerged from the data. rmse 103/mo, worst residual 7.1% (Q1
   structural), holdout 5.6%. Age modulation DROPPED (no empirical
   support, HBS TAB08). Floor untouched. Anchor semantics CORRECTED
   (old: f=1.0 at gross 2000 — the defect; new: f=0 at net 1840); the 11
   country files keep their income-scale placeholder values under the new
   semantics, only BE calibrated. New config keys:
   CostToLiveSavingsFractionMax, CostToLiveSavingsSlopePerEuro (wired
   through model_parameters.py). Full record: ICM_CoL_Sigmoid_Audit.md §8
   (+ §9 updated quant one-liner); provenance: PARAMETER_PROVENANCE.md;
   extract: backend/data/hbs_2024/hbs_2024_be_extract.csv; fit report:
   backend/data/hbs_2024/refit_report.json; fit script:
   backend/data/refit_col_fraction_available.py.

3. Item 14 EXECUTED in the same commit: OwnerOccupiedImputedRentEnabled
   ships TRUE. Goldens regenerated ONCE for curve+flip combined.
   Disabling is now the deliberate act (make_pilot_params
   --set OwnerOccupiedImputedRentEnabled=false for A/B); the shipped-state
   guard in test_counterfactual_rent_offset.py is inverted accordingly.

4. HEADLINE ROBUSTNESS RESULT — §4/§5 grid rerun under the recalibrated
   model: aggregate +0.5846 (pre-C13 corrected: +0.5848 — moved 0.0003),
   SAME 9/10 sign pattern, SAME sole negative (C006, thin-NIM), ordering
   intact. Yield sweep post-C13: +0.16 → +1.34 over 2.7–4.8% (6/10→10/10
   positive). Relative uplifts STEEPENED because Before LEVELS deflated
   as the diagnosed 1.6–2.5× inflation was removed: 24yo now +197% of
   Before-CLV (was +59%), wealthy mid-40s ~1–2%. Narrative doc §3/§5/§6
   updated with post-C13 numbers; no-levels rule KEPT but its
   justification narrowed to the divisor placeholder + missing
   realised-revenue correlation (both resolve on partner data).

5. Honest side effects, all deliberate:
   - Golden fixture 1 (gross 2,150 carrying 215k/87mo credit) is
     non-viable under honest consumption — REDEFINED as the documented
     STRESSED client; its ruin is now pinned (phantom-savings regressions
     fail loudly). Viable-lifecycle invariants live on fixture 2.
     Payoff test split per its own T-7 note (card residue at month 240).
   - test_icm_api fixture raised 2500→3400 gross; old-client test strips
     liabilities (its own "clean scenario" intent).
   - Synthetic test 2 direction updated from the retired repayment-drag
     story to the defended one (younger → more positive delta), with a
     documented old-end wrinkle: the rent offset funds most of a modest
     client's retirement saving, so a 55yo (less discounting on those
     years at 10%/yr) can locally edge a 48yo. 5/5 after update.
   - Empirical viability frontier surfaced: single earner needs ~2,900
     gross/mo before Before-CLV turns positive. The discrimination IS the
     product; the pre-C13 model could not see it.

## Data-day runbook (unchanged, three commands)

    python backend/data/back-test/make_pilot_params.py --out pilot/parameters.json
        [--set OwnerOccupiedImputedRentEnabled=false]   # A/B: flag now defaults ON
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
- DEFENDED STORY (post-C13): corrected for the housing counterfactual,
  2018-19 FTB vintages price positive (9/10); the residual negative is
  genuine thin-NIM economics; uplift concentrates on young/thin clients
  AND the ranking survived a full consumption recalibration unchanged.
  Sign + ordering claims only — NO EUR levels (divisor placeholder), BE
  only. Consumption levels are now HBS-2024-calibrated (the 1.6–2.5×
  caveat is RETIRED).
- Score field in regression fixtures = net worth; CLV lives in
  potential_score. The purchased property is never added to client assets
  (pre-existing design; affects net-worth score only, not CLV).
- Retirement saving for modest clients ≈ the rent offset (pension exceeds
  the floor slightly; f=0 below the anchor). Drives the synthetic test-2
  old-end wrinkle. A consumption-smoothing retirement model is a possible
  future refinement — not currently claimed or needed.

## Honest status, split by severity

(A) Provisional numbers — must be replaced before backtest sign-off
1. Insurance FeePerYear values (MLI 105, Home 75 EUR/yr) PROVISIONAL.
2. ScoreRescaleDivisor = 100,000 placeholder; --mode divisor recalibrates.

(B) Known approximations & gaps — documented, not blocking
3. Curve mode applies today's net/gross tax ratio across the whole
   trajectory (documented in simulator_income.py).
4. NEW: CoL curve blends household sizes (quartile-aggregate fit) —
   under-saves mid-income singles, over-saves large families; household
   size enters via the floor only. Documented in the fit script + §8.
5. NEW: non-BE country CoL anchors are uncalibrated placeholders under
   the corrected semantics; slope k is per-EUR (non-EUR needs refit).
6. Cross-sell calibration BE-only (intake validator W5 warns on non-BE).
7. Unused priors segments (by_ltv_bucket, joint_conditionals, by_lender).

(C) Modeling choices a bank quant will challenge — prepared answers
9. Deposit-funded transfer pricing → rerun with bank's curve (one command).
11. Counterfactual rent → docs/ICM_Counterfactual_Rent_Audit.md §6.
12. Cross-sell attach rates from broker data → pilot recalibrates from
    the bank's own attach rates.
13. CoL calibration → docs/ICM_CoL_Sigmoid_Audit.md §9 one-liner: fitted
    on Statbel HBS 2024; delta survived the full recalibration (aggregate
    moved 0.0003, ordering unchanged).
15. NEW: MortgageEquityFraction 0.017 reflects pre-Jul-2026 SyRB; pilots
    anchored after abolition should override to ~0.011 (bank's own
    number) via make_pilot_params.

## Recommended next-session order

1. Materials alignment — ICM_Commercial_Narrative_2026-07.md §7
   checklist: outreach PDF → §6 language (now includes the
   recalibration-survival sentence); DataSpec adds current_monthly_rent
   and borrower_type; icm_docs.html/README retire the dead story and the
   1.6–2.5× caveat (both resolved). Mostly mechanical.
2. Insurance fees (A1): source Assuralia/sector figures for MLI and home
   insurance annual fee income, replace PROVISIONAL values, small golden
   note if they move outputs.
3. OPTIONAL (only if partner conversations demand it): non-BE anchor
   recalibration methodology note; consumption-smoothing retirement
   refinement design sketch.

## Environment gotchas (cost real time; do not rediscover)

- backtest_runner.load_parameters resolves countries/ RELATIVE TO THE
  PARAMS FILE PATH. A params file outside config/ silently loses be.json
  → "no life-expectancy entry found" on every client. make_pilot_params
  handles this (symlink/copy); guarded in test_make_pilot_params.
- _f() CSV helper returns the default on unparseable input — never use it
  where bad data must fail loudly (pilot columns parse directly).
- Tests importing backtest-dir modules: the directory name contains a
  hyphen — import by path via importlib.util (see the test files for the
  pattern).
- regenerate_golden.py takes no flags (argparse-free); running it with
  --help REGENERATES. It writes both fixtures.
- HBS workbooks: TAB03 blocks are 3 columns wide (avg/n/pop); TAB08/11
  blocks are 5 wide (adds per-person and per-CU) — off-by-two trap.
  statbel.fgov.be and data.gov.be block automated access; a human
  download takes a minute.

## Key file map (additions/changes this session marked +/*)

- Engine core: * backend/simulators/simulator_cost_to_live.py (C13 curve
  in _calculate_fraction_available; age modulation dropped),
  * backend/model/model_parameters.py (two new params wired),
  simulator_finances_of_person.py (unchanged)
- Config: * config/parameters.json (flag TRUE; anchor 1840 + two new
  curve keys w/ notes), * config/countries/be.json (anchor 1840 + curve
  keys w/ full provenance)
- Data: + backend/data/hbs_2024/hbs_2024_be_extract.csv (provenance-
  logged), + backend/data/hbs_2024/refit_report.json,
  + backend/data/refit_col_fraction_available.py
- Backtest kit: * backend/data/back-test/backtest_runner.py (synthetic
  test-2 direction updated to the defended story)
- Docs: * docs/ICM_CoL_Sigmoid_Audit.md (RESOLVED; +§8 record, +§9
  one-liner), * docs/ICM_Commercial_Narrative_2026-07.md (post-C13
  numbers throughout), * docs/PARAMETER_PROVENANCE.md (+C13 section,
  +B8 section), + docs/ICM_Session_Handover_2026-07-07.md (this file)
- Tests: + tests/test_be_json_validated_facts.py (B8 guard),
  * tests/test_col_sigmoid_calibration_facts.py (rewritten: pins C1–C5
  of the corrected calibration), * tests/test_counterfactual_rent_offset.py
  (explicit-off fixtures; shipped-flag guard inverted),
  * tests/test_cost_to_live_models.py (frozen values updated),
  * tests/test_icm_api.py (fixture 3400), * tests/test_icm_extended.py
  (old client liability strip), * tests/test_icm_regression.py (stressed-
  client redefinition ×2; payoff T-7 split), * tests/fixtures/output1.json
  + output2.json (regenerated ONCE, cause-named)

## Working agreement that produced these results

Reproduce in sandbox before changing anything; never regenerate goldens
without naming the cause; every fix ships with a guard test that makes
the silent-failure mode impossible; audits that defer their fix ship a
guard PINNING the diagnosed behaviour so recalibration must be deliberate
(the C13 guard did exactly this and was rewritten when the recalibration
landed, same day); provisional numbers are marked PROVISIONAL with
derivation notes, never silently invented; pilot configs are derived
commands with provenance, never hand-edited forks; commit and push after
every green session.
