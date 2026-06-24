# ICM Session D — Audit Report: Conservation Invariants & Scoring/Pricing Path
Date: 2026-06-12 · Scope: test_conservation_invariants.py, app.py (pricing path),
simulator.py (ROE), model_bisection.py, model_simple.py, test_score_rescale_divisor.py

## 1. Conservation test — VERDICT: sound, audit passed

The test is the real thing, not theatre. Verified point by point:
- **Identity derived from code, not assumed**: Δ(B) = I + GI + GROWTH − CTL − INT,
  with a written derivation of why amortization principal, perpetual re-credits,
  residual allocation and the GI retirement transfer cancel. The derivation matches
  my own reading of `move_to_next_month` steps 1–8.
- **Tolerance counted, not tuned**: 8 enumerated rounding sites × €0.005 = €0.04/month,
  each site named with its code location. The liability-overshoot allowance (€0.011)
  is itself derived (two half-cent roundings in the final amortization month).
- **Non-vacuity proven**: the asset-only deterministic client exercises the harness
  before the property is trusted; the instrumentation wraps `move_to_next_month_asset`
  without modifying the simulator and measures GROWTH per product.
- **Deterministic & hermetic**: derandomize=True, 60 examples, ≤600 months,
  urlopen blocked via autouse fixture; production loop semantics mirrored exactly
  (month 0 without income update; death checked before the financial update).

Recommendation (minor): derandomize=True freezes the same 60 clients forever — ideal
for CI, but add an opt-in exploratory mode (e.g. `ICM_HYPOTHESIS_EXPLORE=1` selecting a
non-derandomized profile with more examples) and run it occasionally; new defects are
found by new examples.

## 2. FND-SIM-1 — overdraft carryover money destruction: REAL, status "fixed, verification pending"

The property test found a genuine conservation defect, and the file keeps a
deterministic reproduction (`test_overdraft_carryover_payment_is_conserved`):
a current account starting in overdraft has its carryable (PERPETUAL) cost debited
from income in step 5a, but step 5c's `_remove_balance_of_perpetuals` selects
products via the NAME-based `is_liability_perpetual()` ("CREDIT CARD" in name) —
the current account never matches, so the payment is credited to no balance:
**money destroyed**. I verified the defect exists in the session-B vintage of
`simulator_finances_of_person.py` (lines ~1058–1070). Your suite is green with the
reproduction test active, so your current simulator must contain a fix made during
the conservation session.

**This is exactly the stringly-typed-dispatch failure mode flagged in the Stage-0
risk list, caught by the safety net built for it.** Two verification items remain
(send the CURRENT `simulator_finances_of_person.py`):
1. Confirm the fix's mechanics.
2. Check ALLOCATION, not just conservation: if both a credit card AND an overdrafted
   current account exist, the re-credit must be paired to the product whose cost was
   booked (overdraft payment reduces the overdraft; card payment reduces the card).
   A fix that credits "any negative perpetual in list order" conserves the TOTAL —
   the conservation identity cannot see misallocation — but routes money to the
   wrong product, distorting subsequent months because the two products carry
   different interest rates. If the fix is order-based, this is FND-SIM-2.

## 3. FND-APP-1 — /price returns a numeric "optimal" rate when NO feasible rate exists

In `_run_pricing`, the `unbounded_above` branch correctly reports
`optimal_rate_per_year: null`. But the symmetric failure — `no_feasible_rate_found`
(`best_rate_decimal is None`) — falls through to
`optimal_rate = input_after.project.rate_per_year`, i.e. **the last halving probe,
a rate known to be infeasible, is surfaced as the optimal rate** with a numeric
`roe_at_optimal_rate`. A consumer reading `optimal_rate_per_year` without checking
`pricingMeta.outcome` prices an unpriceable loan.

This is reachable in practice: `get_return_on_equity` returns the 99,999,999.99
sentinel whenever equity ≈ 0 (e.g. `amount_credit = 0` slips past validation) →
every probe infeasible → this branch.

**Patch (apply after confirming the frontend already handles null — it must, for
the unbounded_above case):** in `_run_pricing`, replace

```python
    else:
        optimal_rate = (
            float(best_rate_decimal)
            if best_rate_decimal is not None
            else input_after.project.rate_per_year
        )
```

with

```python
    elif best_rate_decimal is None:
        # no_feasible_rate_found: refuse to surface the last (infeasible) probe
        # as an optimum — mirror the unbounded_above contract.
        optimal_rate = None
        log.warning(
            "Pricing: no feasible rate found within %d iterations. "
            "Returning null optimal rate.", MAX_ITERATIONS,
        )
    else:
        optimal_rate = float(best_rate_decimal)
```

(The downstream code already handles `optimal_rate is None`: snapshot stays empty,
`roe_at_optimal_rate` nulls, outcome labelling is unchanged.) Add a regression test:
POST /price with `AmountCredit: 0` → expect `optimal_rate_per_year: null`,
`pricingMeta.outcome: "no_feasible_rate_found"`.

## 4. FND-APP-2 (minor) — bisection seed of 0.0 can never move

`BiSection.suggest_new_x_value` doubles the highest feasible rate when no infeasible
rate is known; a seed rate of exactly 0.0 doubles to 0.0 forever → 50 identical
probes → misleading `unbounded_above`/`max_iterations` outcome. Guard in /price input
validation: require `Project.RatePerYear > 0` (or floor the first suggestion at e.g.
0.0001). Verify `input_validator.py` already enforces this; if so, document it next
to the doubling branch and close.

## 5. Clean findings (no action)

- **Pricing loop architecture**: MAX_ITERATIONS=50 honors model_bisection's B1
  contract; `before_potential` computed once outside the loop (correct — it is
  rate-independent); feasible-snapshot cache uses Decimal-normalised keys; four
  terminal states distinguished; tax-engine fallbacks surfaced into `modelMeta`
  as warnings (excellent auditability).
- **Incremental-ROE design** (simulator.py): subtracting the Before baseline to make
  ROE rate-sensitive is correct and well documented; equity fraction (1.7 % IRB) and
  operational-expense fraction are parameterised with sane defaults.
- **Score path**: `_get_score_rescale_divisor` guards None and ~0 divisors;
  institution resolution is per-request (no global mutation); the `score` vs
  `clvScore` disambiguation fixes a real labelling bug and documents it.
- **model_bisection.py**: S7/M7 fixes are sound; `are_last_results_the_same` is
  dead code retained knowingly (M8) — fine for now, delete in Stage 4 hygiene.
- **test_score_rescale_divisor.py**: good contract tests. Its own docstring requests
  a Flask-level integration test now that app.py exists — add to test_icm_api.py:

```python
def test_institution_divisor_served_via_parameters_endpoint(client):
    """X-Api-Key: belfius must surface belfius.json's ScoreRescaleDivisor."""
    resp = client.get("/parameters", headers={"X-Api-Key": "belfius"})
    assert resp.status_code == 200
    expected = json.load(open("icm/config/institutions/belfius.json"))["ScoreRescaleDivisor"]
    assert resp.get_json()["scoreRescaleDivisor"] == pytest.approx(expected)
```

## 6. Session D exit criteria
1. Upload current `simulator_finances_of_person.py` → I verify FND-SIM-1's fix and
   rule allocation-pairing (potential FND-SIM-2) in or out.
2. Apply the FND-APP-1 patch + its regression test; confirm frontend null-handling.
3. Validate or implement the FND-APP-2 guard in input_validator.
4. Add the institution-divisor Flask test.
Then the scoring path is audited end to end and Session E (backtest protocol) begins.
