# ICM — Cost-to-Live Sigmoid Audit (Item C13)

**Date:** 2026-07-06 · **Status:** DIAGNOSED — recalibration deferred,
cause-named, gated behind sourced consumption data · **Guard:**
`tests/test_col_sigmoid_calibration_facts.py` (4 tests pinning the
diagnosed behaviour so it cannot drift silently).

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
(ICM_Commercial_Narrative_2026-07.md §3) does not hang on the broken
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
