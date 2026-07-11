# ICM — Cost-to-Live Sigmoid Audit (Item C13)

**Date:** 2026-07-06 · **Status:** RESOLVED — recalibrated same day against
Statbel HBS 2024 (see §8; the diagnosis below, §§1–7, is retained verbatim
as the record) · **Guard:** `tests/test_col_sigmoid_calibration_facts.py`
(now pinning the CORRECTED calibration facts C1–C5; its earlier
designed-to-fail version did its job when the recalibration landed).

Handover question: "why does income × (1−f) land below the household floor
for normal incomes — is `fraction_available` miscalibrated or is the floor
too low?"

## 1. Verdict

**`fraction_available` is the broken element. The floor is not too low —
it is the only validated number in the path and it is carrying the entire
model.** Consequences: CLV *levels* are inflated up to ~2.5×; the CLV
*delta* claim (sign + client ordering) is essentially immune (§5). This
confirms and quantifies the narrative doc's rule: no level claims yet.

## 2. The three defects (with evidence)

1. **f = 1.0 at the anchor.** `fraction_available =
   exp(−d·(income − 2000))` equals exactly 1.0 at net €2,000 — the model
   asserts a minimum-wage earner consumes €0 and saves 100%. A curve that
   actually modelled "fraction left after basic living expenses" would give
   ≈0–10% there. (`simulator_cost_to_live.py:_calculate_fraction_available`;
   guard F1.)
2. **The savings fraction is inverted in income.** exp(−d·(income−ref))
   strictly DECREASES with income: the curve says a €2,500 earner saves
   90% of net and an €8,000 earner saves 27%. Empirical Belgian savings
   rates rise with income. (Guard F2.)
3. **Unit mismatch.** The anchor is documented as monthly GROSS minimum
   wage (parameters.json note), but the call site feeds NET income
   (`income_profession + income_other`; simulator_income.py's own comments
   confirm the simulation runs on net). Every client's (income − ref) is
   therefore compressed, inflating f further.

Net effect: the sigmoid branch produces less than the €1,450 floor for all
single clients below net €3,944 (age 25) to €6,141 (age 55) — roughly the
P85–P95 of Belgian net incomes. For virtually the whole client population
the effective model is "consume the leefloon-level floor, save the rest":
40–65% savings rates at normal incomes versus ~10–15% reality. This is the
handover's observed "amount == amount_minimum every month for all sample
clients."

The provenance line "Fitted curve from mycurvefit.com" (docstring) has no
recorded dataset, units, or fit target. Treat the curve as unvalidated.

## 3. Aspects model is NOT the ready-made fix

Direct probe of monthly consumption (single adult, age 30):

| Net income | Sigmoid+floor | Aspects (shipped calibration) |
|---|---|---|
| €1,800 | €1,452 (floor) | €783 |
| €2,400 | €1,452 (floor) | €890 |
| €3,000 | €1,452 (floor) | €1,042 |
| €3,600 | €1,452 (floor) | €1,129 |
| €4,500 | €1,880 (sigmoid) | €1,256 |

The structural v2 charges even LESS than the floor for singles (its
absolute/fraction clamps do not bind upward). Switching models without
recalibrating would worsen the level inflation, not fix it.

## 4. Level exposure (floor stress sweep, 10-client sample book)

Sweep of the single-adult floor (per-dependant held at the validated 450):

| Floor (EUR/mo) | Aggregate Before-CLV | vs. shipped |
|---|---|---|
| 1,450 (shipped) | +10.80 | 100% |
| 1,800 | +8.86 | 82% |
| 2,200 | +6.58 | 61% |
| 2,600 | +4.21 | 39% |

Any realistic Belgian consumption level for these profiles sits well above
€1,450 (CEBUD single working adult, private rental, is already €1,594 —
be.json's own source note), so shipped CLV LEVELS should be presumed
overstated by a factor of roughly 1.6–2.5 until recalibration.

## 5. Delta robustness (the important commercial result)

Same sweep, `OwnerOccupiedImputedRentEnabled=true` (imputation /350):

| Floor | Aggregate Δ | Positive clients | Ordering vs. shipped |
|---|---|---|---|
| 1,450 | +0.585 | 9/10 | — |
| 1,800 | +0.590 | 9/10 | stable |
| 2,200 | +0.581 | 9/10 | stable |
| 2,600 | +0.551 | 9/10 | Spearman 0.976 |

Aggregate delta moves −6% across the whole band; per-client deltas are
nearly unchanged; the sign pattern is identical (C006 the sole negative
throughout); client ordering is preserved. Cross-check with a completely
different CoL calibration (aspects model, rent on): aggregate +0.577 vs
+0.585, same 9/10 pattern. **The defended narrative
(internal/ICM_Commercial_Narrative_2026-07.md §3) does not hang on the broken
sigmoid.** Mechanism: the consumption bias is common to both scenarios;
it cancels in the delta up to second-order balance effects.

## 6. Recalibration path (deferred — do NOT do piecemeal)

1. Source the target: Statbel Household Budget Survey consumption by
   income decile and household size (plus CEBUD for the floor). This is
   data work, not code work, and must be provenance-logged in
   PARAMETER_PROVENANCE.md like the 2026-06 be.json rebuild.
2. Re-fit: either (a) re-anchor and re-shape the sigmoid so the savings
   fraction RISES with income and is ≈0 at the reference minimum wage, or
   (b) recalibrate the aspects model against the same target and flip
   `CostToLiveModel` — one decision, not both.
3. Ship as ONE cause-named commit together with: regenerated goldens, an
   updated `test_col_sigmoid_calibration_facts.py` (the guard is designed
   to fail on recalibration), and — recommended — the item-14 flag-default
   flip, so goldens regenerate once, not twice.
4. After recalibration, re-run this doc's §4/§5 tables and lift the
   narrative doc's no-levels rule if levels stabilise.

## 7. Prepared one-liner for a bank quant

"Known and quantified: the shipped cost-to-live calibration understates
consumption, which inflates CLV levels — we therefore make no level claims.
We stress-tested the delta ranking across a 1.8× consumption band and two
independent cost-of-living models: the ranking your pilot would validate
moves by less than 6% in aggregate and preserves client ordering
(ρ = 0.98). Recalibration against Statbel HBS deciles is scheduled before
backtest sign-off."

## 8. Recalibration record (2026-07-06, same-day resolution)

Executed exactly per §6, as ONE cause-named commit with the item-14 flag
flip and a single golden regeneration.

**Data.** Statbel HBS 2024 (workbook `EBM_2024_NL_02SEP25.XLSX`, published
2025-09-02 — one wave newer than the 2022 wave §6 anticipated). Target:
cash consumption (COICOP 0 minus 042 FICTIEVE HUUR — imputed rent is not a
cash flow; actual rent 041 retained because the ICM CoL covers housing and
the After-world double-count is the item-11 offset's job) per income
quartile group, against the survey's own average real (net disposable)
household income per group (metadata Sheet1 rows 20–23). Extract:
`backend/data/hbs_2024/hbs_2024_be_extract.csv`. The observed savings
fractions — Q1 −7.6%, Q2 +14.5%, Q3 +21.0%, Q4 +41.8% — empirically
confirm both diagnosed slope defects (§2): saving RISES with income and
crosses zero right at the minimum-wage band.

**Fit** (`backend/data/refit_col_fraction_available.py`, report
`backend/data/hbs_2024/refit_report.json`):

    f(y) = 0.67 · (1 − exp(−0.000175 · (y − 1840)))   for y > 1840, else 0

y in NET EUR/month. Fitted y0 = 1840 coincides with the Belgian
net-minimum-wage band — "savings ≈ 0 at minimum wage" emerges from the
data rather than being imposed. rmse 103 EUR/mo; worst residual 7.1% (Q1,
structural: household dissaving clamped at f = 0 — conservative and
outside the mortgage-client income range); all-households holdout 5.6%.
Selected over the unconstrained optimum (f_max 0.895) for better holdout
and moderate extrapolation. The legacy age modulation is DROPPED: HBS
TAB08 shows per-consumption-unit spending nearly flat across age bands
and offers no income-by-age table that could support it. The floor
(1450 + 450/dependant) is untouched — HBS TAB11 household-size increments
(partner +1088, further persons +311–556 EUR/mo cash) sit above the floor
add-on, consistent with a minimum. Household size still enters via the
floor only; the quartile fit blends household sizes, so the curve
under-saves mid-income singles and over-saves large families — a
documented approximation carried into the quant Q&A list.

**§4/§5 tables rerun (shipped default: C13 curve + item-14 flag ON).**

| Client | age | income | rate | Before CLV | Δ | Δ / Before |
|---|---|---|---|---|---|---|
| C009 | 24.2 | 2,400 | 2.30% | +0.063 | **+0.1233** | +197% |
| C005 | 27.5 | 2,800 | 2.25% | +0.082 | +0.0993 | +121% |
| C003 | 28.6 | 3,200 | 2.10% | +0.126 | +0.0996 | +79% |
| C007 | 30.2 | 4,500 | 1.90% | +0.353 | +0.0908 | +26% |
| C001 | 33.7 | 3,800 | 1.85% | +0.248 | +0.0756 | +30% |
| C002 | 39.7 | 4,100 | 1.95% | +0.307 | +0.0437 | +14% |
| C008 | 33.2 | 5,200 | 1.80% | +0.535 | +0.0386 | +7% |
| C004 | 41.6 | 6,500 | 1.75% | +1.131 | +0.0261 | +2.3% |
| C010 | 44.6 | 5,800 | 1.65% | +0.906 | +0.0084 | +0.9% |
| C006 | 47.8 | 4,800 | 1.60% | +0.526 | **−0.0207** | −3.9% |

Aggregate **+0.5846, 9/10 positive, C006 the sole negative** — versus the
pre-C13 corrected grid's +0.5848 / 9/10 / C006. The full consumption
recalibration moved the aggregate delta by 0.0003 and left the sign
pattern and ordering intact: the strongest delta-robustness evidence to
date, and consistent with §5's stress-sweep prediction. Relative uplifts
STEEPENED (24yo now +197% of Before-CLV vs +59% pre-C13) because Before
LEVELS deflated exactly as the diagnosed 1.6–2.5× inflation predicted.
A/B with the flag off reproduces the biased world: aggregate −1.45, 0/10.

**Level claims after recalibration.** The known 1.6–2.5× level inflation
is resolved — levels are now HBS-calibrated. The narrative doc's no-levels
rule is NOT lifted, but its justification narrows: EUR levels remain
unclaimable solely because ScoreRescaleDivisor is a placeholder (open item
A2) and no delta↔realised-revenue correlation exists yet. Both resolve
with partner data (`--mode divisor` / `--mode correlate`).

**Side effects, all deliberate and shipped in this commit:**
- Item 14 executed: `OwnerOccupiedImputedRentEnabled` defaults TRUE;
  goldens regenerated ONCE for curve+flip combined; disabling is now the
  explicit act (guard inverted in test_counterfactual_rent_offset.py).
- Golden fixture 1 (gross 2,150 carrying 215k/87mo) is non-viable under
  honest consumption — redefined as the documented STRESSED client (its
  ruin is now pinned; a return of phantom savings fails loudly). The
  viable-lifecycle invariants live on fixture 2 (civil servant, 4,300).
- Synthetic test 2's direction updated from the retired repayment-drag
  story to the defended one (younger → more positive delta), with a
  documented old-end wrinkle: the rent offset funds most of a modest
  client's retirement saving, so a 55yo (whose offset years discount
  less at 10%/yr) can locally edge out a 48yo. 5/5 after the update.
- Empirical viability frontier surfaced: a single earner needs ~2,900
  gross/month before Before-CLV turns positive — the discrimination IS
  the product; the pre-C13 model could not see it.

## 9. Updated one-liner for a bank quant

"The cost-to-live curve is fitted on Statbel HBS 2024 cash consumption by
income quartile (savings rise with income, zero at minimum wage, floor at
the leefloon/CEBUD minimum). We stress-tested the CLV delta through the
full recalibration: the aggregate moved by 0.0003 and the client sign
pattern and ordering were unchanged. EUR levels await your realised
revenue for divisor calibration — one command on your file."
