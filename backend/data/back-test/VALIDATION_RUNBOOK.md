# ICM Model Validation Runbook
## Back-Test, Calibration Review, Edge-Case Hardening, and Golden-File Refresh

---

## Overview

This runbook connects all four validation goals in sequence.
Each step has a clear prerequisite, command, and expected output.

```
Goal 1: Back-test harness       → backtest_report.json
Goal 2: Calibration review      → calibration_review.json
Goal 3: Edge-case hardening     → edge_cases.json
Goal 4: Golden-file refresh     → updated tests/fixtures/output1.json, output2.json
```

---

## Prerequisites

1. Activate your virtualenv (Python 3.12):
   ```
   cd icm
   source .venv/bin/activate   # or .venv\Scripts\activate on Windows
   ```

2. Ensure pytest is green before starting:
   ```
   cd icm
   pytest -q
   # Expected: 0 failed, 2 skipped
   ```

3. Copy the three new scripts into the icm/ directory (or run from there):
   - `backtest_runner.py`
   - `calibration_review.py`
   - `edge_case_probe.py`

---

## Goal 1 — Back-Test Harness

### Prepare the CSV

The data team should supply a CSV with one row per historical client observation.
The full column contract is documented at the top of `backtest_runner.py`.

**Minimum required columns:**
| Column | Type | Example |
|---|---|---|
| `client_id` | string | `C001` |
| `date_of_birth` | ISO date | `1985-06-15` |
| `actual_total_assets` | float (EUR) | `48000` |

**Strongly recommended columns** (accuracy degrades sharply without these):
| Column | Type | Example |
|---|---|---|
| `profession` | string | `EMPLOYEE PRIVATE SECTOR` |
| `income_type` | string | `EmployeeSalary` |
| `gross_monthly_income` | float | `3800` |
| `snapshot_date` | ISO date | `2024-12-31` |

A sample with 10 rows is in `sample_clients.csv`.

**Profession name mapping:**
The `profession` column must match a name in `ProfessionList` in `parameters.json`
(or the country's `be.json` profession list). Common Belgian names:
- `EMPLOYEE PRIVATE SECTOR`
- `CIVIL SERVANT`
- `SELF-EMPLOYED`

If the data partner uses different labels, create a mapping CSV and pre-process.

### Run the back-test

```bash
python backtest_runner.py \
    --csv        clients.csv \
    --params     config/parameters.json \
    --country    BE \
    --output     backtest_report.json
```

With verbose per-client output:
```bash
python backtest_runner.py --csv clients.csv --params config/parameters.json --verbose
```

With a test run on the first 20 rows:
```bash
python backtest_runner.py --csv clients.csv --params config/parameters.json --limit 20
```

### Interpret the output

```
════════════════════════════════════════════════════════════════
  ICM BACK-TEST REPORT
════════════════════════════════════════════════════════════════
  MAE               :    €12,450.00    ← mean absolute error
  Median abs error  :     €8,900.00
  Median error      :    +€3,200.00    ← positive = model overshoots
  Mean % error      :        +8.50%
  RMSE              :    €18,200.00
  R²                :        0.8420    ← explains 84% of variance
```

**Thresholds for acceptability:**
| Metric | Green | Amber | Red |
|---|---|---|---|
| MAE | < €15k | €15k–€30k | > €30k |
| Mean % error | ±10% | ±10–20% | > ±20% |
| R² | > 0.80 | 0.65–0.80 | < 0.65 |
| RMSE | < €25k | €25–50k | > €50k |

A consistent positive mean % error (model overshoots) points to
income growth rates being too high, or cost-to-live growth being too low.

A consistent negative error (model undershoots) points to
income net-weight being too low, or discount rate being too high.

---

## Goal 2 — Calibration Review

### Run with back-test residuals

```bash
python calibration_review.py \
    --report  backtest_report.json \
    --params  config/parameters.json \
    --country BE \
    --output  calibration_review.json
```

### Run without back-test (desk review only)

```bash
python calibration_review.py \
    --params  config/parameters.json \
    --country BE
```

### Interpret the output

The script compares each key parameter against 2024-2025 Belgian benchmarks.
Items flagged with ⚠ are >15% off benchmark.

Example flagged item:
```
⚠  IncomeList[EmployeeSalary].Weight
   Gross-to-net multiplier for employee salary
   Current  : 0.720000
   Benchmark: 0.675000  (range 0.60–0.72)
   Deviation: +6.7%
   Source   : SPF Finances 2024 tax simulator...
```

### How to apply proposed changes

1. Open `config/countries/be.json` (preferred — keep the universal scaffold clean).
2. Locate the key (e.g. `IncomeList`).
3. Update only the flagged field.
4. Re-run the back-test to confirm the residuals improved.
5. If residuals improved by ≥10%, commit the change and note the data source.

**Never update `config/parameters.json` directly with country-specific values.**
The universal scaffold must remain country-agnostic.
Country-specific calibrations belong in `config/countries/be.json`.

---

## Goal 3 — Edge-Case Hardening

### Run the probe

```bash
python edge_case_probe.py \
    --params  config/parameters.json \
    --country BE \
    --output  edge_cases.json
```

### Test cases included

| Case | What it tests |
|---|---|
| `young_employee_typical` | Normal young professional — baseline |
| `high_income_professional` | High earner — score magnitude check |
| `civil_servant_near_retirement` | Pension income trajectory |
| `self_employed_minimal` | SE net weight, low asset trajectory |
| `young_mortgage_heavy` | Heavy liability + debt service |
| `minimum_wage` | CTL vs minimum income stress |
| `near_retirement_no_savings` | Pension-only post-retirement |
| `high_group_insurance_profession` | GI growth rate cap |
| `part_time_low_income` | Below-CTL income stress |

### Anomaly codes and fixes

**`negative_assets_young`** (CRITICAL)
- Cause: CTL base > net income for this profession's weight
- Fix: increase `IncomeList[...].Weight` or reduce `CostToLiveInMonthBase`

**`zero_pension_trajectory`** (WARNING)
- Cause: `IncomeRetirementFraction` too low, or `IncomeWhenRetired` = 0
- Fix: set `IncomeRetirementFraction` ≥ 0.55 in `be.json`

**`group_insurance_growth_explosion`** (WARNING)
- Cause: `GroupInsuranceEmployerFraction` > 0.08 or `GrowthPerYear` on
  `Group Insurance Employer` product > 0.05
- Fix: cap at 8% / 5% respectively

**`zero_or_nan_score`** (CRITICAL)
- Cause: `TransferRatePerYear` ≤ `RatePerYear` on all primary products
  (no positive margin = zero CLV score)
- Fix: ensure transfer rate > asset rate for at least one primary product

**`asset_explosion`** (WARNING)
- Cause: `GrowthPerYear` expressed as percentage (e.g. `5` instead of `0.05`)
- Fix: check that all rate fields in `parameters.json` are decimals

**`ctl_exceeds_income_young`** (WARNING)
- Cause: net income < CTL for a median-income profile
- Fix: reduce `CostToLiveInMonthBase` or increase income weight

---

## Goal 4 — Golden File Refresh

Run only after Goals 1–3 are complete and any parameter changes are finalised.

### Step 1: Verify the test suite is green

```bash
cd icm
pytest -q
```

### Step 2: Regenerate golden files

```bash
python docs/archive/regenerate_golden.py
```

Expected output shows a diff summary. Review it carefully:
- Small changes (< ±€1,000 on balances, < 0.05 on scores) are expected
  when parameter values changed by ≤15%.
- Large changes (> ±€10,000) require explicit sign-off: attach the
  diff to the change log entry before committing.

### Step 3: Confirm tests still pass

```bash
cd icm
pytest -q
```

Expected: 0 failed, 2 skipped (same as before).

### Step 4: Commit the change

Use a descriptive commit message that includes the data source:
```
git add tests/fixtures/output1.json tests/fixtures/output2.json
git add config/countries/be.json
git commit -m "chore: parameter calibration update Q1-2025

Updated IncomeList[EmployeeSalary].Weight: 0.72 → 0.675
Source: SPF Finances 2024 tax simulator at median income (€3,500/mth)

Updated CostToLiveInMonthMinimumGrowthPerYear: 0.032 → 0.028
Source: NBB Quarterly Bulletin 2024 Q4 core HICP forecast 2025: 2.6%

Back-test MAE improved: €18,400 → €12,100 (n=847 clients)
R² improved: 0.79 → 0.87

Golden files regenerated. Full test suite: 0 failed, 2 skipped."
```

---

## Troubleshooting

### ImportError when running the scripts

The scripts bootstrap their own `sys.path` by searching upward for `app.py`.
Run them from the repo root or from inside `icm/`:

```bash
cd icm
python ../backtest_runner.py --csv ...   # from repo root
# OR
python backtest_runner.py --csv ...     # from inside icm/
```

### "profession not found" warnings

If a profession name in the CSV does not match any entry in `ProfessionList`,
the simulator uses the `UNKNOWN` fallback profession (from `parameters.json`).
This degrades accuracy. Map all profession names before running the full back-test.

### All clients show error "age below age_of_start"

The minimum simulated age is `AgeOfStart` (typically 25). Clients younger than
this cannot be back-tested. Filter them out of the CSV before running.

### Score = 0 for all clients

Check that `TransferRatePerYear > RatePerYear` for at least one primary product
in the merged parameters (scaffold + country file). Zero margin = zero CLV.

---

## File locations after running the pipeline

```
icm/
├── backtest_report.json          ← Goal 1 output
├── calibration_review.json       ← Goal 2 output
├── edge_cases.json               ← Goal 3 output
├── config/countries/be.json      ← Updated parameters (if changes applied)
└── tests/fixtures/
    ├── output1.json              ← Regenerated golden file (Goal 4)
    └── output2.json              ← Regenerated golden file (Goal 4)
```
---

## Interpreting Negative CLV Deltas

### What a negative delta means

The CLV delta is `ScoreAfter − ScoreBefore`: the NPV impact of adding the mortgage to the
client relationship. A **negative delta** means the mortgage, at the proposed rate, costs the
bank more in deposit margin than it earns in interest margin — the relationship is worth less
with the mortgage than without it.

This is **economically correct behaviour**, not a model error.

The mechanism is straightforward: when the bank issues a mortgage, it must fund that loan.
The `TransferRatePerYear` on liability products (currently 0.01 — the Belgian deposit rate)
is the bank's cost of funds. If the net interest margin on the mortgage (lending rate minus
transfer rate) does not exceed the opportunity cost of the client's deposit relationship,
the mortgage destroys rather than creates value at that rate.

### What causes it in the current parameterisation

With `TransferRatePerYear = 0.01` on liability products and `ScoreRescaleDivisor = 100,000`
(placeholder), the bisection loop can converge on a rate that yields a marginally positive
ROE while the CLV delta remains negative. This means:

- The mortgage is marginally profitable on a standalone basis (ROE ≥ 0).
- But it displaces or encumbers a client relationship that was profitable without it.
- The delta correctly surfaces this trade-off.

### What to do about it before the Hypotheekwinkel meeting

You do not need to eliminate negative deltas — you need to be able to explain them. The
correct framing for a bank audience is:

> "A negative CLV delta flags a client where the proposed mortgage rate is insufficient to
> compensate the bank for the full cost of the relationship. The model is telling the
> relationship manager to either price higher, require additional product cross-sell, or
> accept a below-hurdle relationship. Most credit models do not surface this trade-off at all."

This is a feature. Banks that understand it will immediately grasp the commercial value.

---

## ScoreRescaleDivisor — Calibration Note

`ScoreRescaleDivisor = 100,000` is a normalisation constant that maps the raw NPV score
(in EUR) onto a dimensionless scale for reporting and comparison. The current value is a
placeholder. It has no effect on the sign of the CLV delta, the bisection convergence, or
the relative ranking of clients — it only affects the absolute magnitude of the reported score.

**This parameter cannot be calibrated without real data.** The correct procedure is:

1. Run `backtest_runner.py --mode correlate` against the Hypotheekwinkel cohort.
2. Identify the median raw NPV score across the population.
3. Set `ScoreRescaleDivisor` so that the median client scores approximately 1.0 (or whatever
   internal reporting convention the bank uses).
4. Commit the institution-specific value to `config/institutions/<bank>.json` — not to
   `config/parameters.json`, which must remain institution-agnostic.

Until this is done, treat all reported score magnitudes as indicative. Relative comparisons
between clients scored under the same divisor are valid and meaningful.