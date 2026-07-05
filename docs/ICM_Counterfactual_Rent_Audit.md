# ICM — Counterfactual Rent Audit (Item 11)

**Date:** 2026-07-04 · **Status:** RESOLVED — opt-in fix shipped, disabled by
default · **Guard:** `tests/test_counterfactual_rent_offset.py` (20 tests)

This is the prepared due-diligence answer for handover item C11 ("whether the
no-mortgage world should charge implicit rent — questioned but never
audited") and the record of what the audit actually found.

## 1. The question

The commercial claim prices a mortgage by the CLV delta: After (client takes
the mortgage) minus Before (client does not). If the two worlds treat housing
cost asymmetrically, every delta the model produces is biased.

## 2. What the audit established (with code evidence)

1. Cost-to-live is the sigmoid model in production (`CostToLiveModel:
   "sigmoid"`): monthly expenses = income × (1 − f(age, income)), fitted on
   **total** Belgian household expenditure — housing included. It is a pure
   function of income/age/household size with **no tenure awareness**
   (`simulator_cost_to_live.py`).
2. Before and After are identical deep copies of the same input; After
   additionally (a) drains own funds, (b) appends the mortgage liability,
   whose full annuity is charged in the monthly loop **on top of** the
   unchanged CoL (`app.py` scenario staging;
   `simulator_finances_of_person.move_to_next_month`).
3. Therefore an owner-occupier buyer keeps paying the implicit rent embedded
   in CoL for life. In reality a first-time buyer stops renting at purchase.
   The After world's free cash flow — hence its deposit balances, hence its
   CLV — is understated. **The delta is biased negative for owner-occupied
   purchases.** For buy-to-let the model was already correct (the client's
   own housing situation is unchanged by the purchase).
4. Empirically, for the sample clients the sigmoid's household-size floor is
   the binding branch every month (amount == amount_minimum), so the implicit
   housing spend sits inside the floor as well.

## 3. Measured magnitude (10 sample clients, 2018-19 vintage, 1.85–1.95%)

Correction = imputed rent of (own funds + credit) / 350 (the repo's own
rent↔value multiplier, ≈3.4% Belgian gross yield), indexed at the CoL
minimum-growth rate.

| Measure | Stock model | Corrected |
|---|---|---|
| Aggregate CLV delta | −1.30 | **+0.58** |
| Clients with negative delta | 10 / 10 | 1 / 10 |

Sensitivity (constant-rent variant, aggregate delta): +0.91 at 4.8% yield,
+0.28 at 3.4%, −0.07 at 2.7%. The direction and bulk of the correction are
robust across every defensible rent assumption.

**Consequence for the negative-delta story (handover items 9/10):** the
"all sample clients negative because deposit-drag exceeds NIM at sub-3.5%
rates" narrative was mostly this counterfactual bias, not transfer pricing.
With the correction, low-rate 2018-19 vintages price *positive* for FTB
clients. Re-derive the story before it is defended in front of a bank quant.

## 4. The fix (shipped, opt-in)

`OwnerOccupiedImputedRentEnabled` (parameters.json, **default false** —
golden fixtures and all historic outputs unchanged). When enabled, the After
scenario reduces monthly CoL by the counterfactual rent, floored at zero,
indexed at the CoL minimum-growth rate:

- Rent source 1 — `Project.CurrentMonthlyRent` (new input field): the
  client's actual rent from the application file. Activates for FTB and
  OTHER. **This is what a bank pilot should feed** — banks hold the field.
- Rent source 2 — imputation (own funds + credit) /
  `OwnerOccupiedImputedRentMultiplier` (fallback `RentalPropertyMultiplier`,
  350). FTB only: for OTHER the tenure transition is ambiguous, so nothing
  is assumed without a stated rent.
- Never for BTL.

Implementation: scenario label threaded `Simulator.get_client_potential_score
→ SimulatorFinancesOfPerson.initialize(scenario_label=…)`;
`_initialize_counterfactual_rent_offset` holds the activation matrix; the
monthly loop consumes `max(CoL − offset, 0)`.

## 5. Collateral defect found and fixed: segment inference was dead in the live pipeline

`remove_own_funds_and_add_liability` appends the mortgage as a product named
"Primary Credit" **before** the simulator resolves the NBB borrower segment,
and the inference counts any "CREDIT"-named product as existing credit — so
in the After world every genuine FTB was inferred as OTHER. Session C's FTB
attach rates could never fire through inference (only explicit BorrowerType
or BTL worked). Fix: the segment is resolved and stamped onto
`Project.BorrowerType` at transformation time, while the input contains only
declared products; explicit values are never overwritten. This is active by
default (it is a correctness fix, not a modeling choice); goldens are
unaffected because both regression fixtures resolve BTL. Measured effect on
the sample book with the rent flag off: aggregate delta −1.3123 → −1.3033.

## 6. Known limitations of the fix (state these in due diligence)

1. The imputation assumes the Before-world client rents a dwelling equivalent
   to the one purchased; FTBs often rent smaller. Mitigation: supply the
   actual `CurrentMonthlyRent` — then no imputation is used.
2. Rent indexation is proxied by the CoL minimum-growth rate rather than the
   Belgian health index.
3. For the OTHER segment without a stated rent, no offset is applied — a
   conservative choice that under-corrects for renters holding non-mortgage
   credit.
4. The purchased property is (unchanged, pre-existing design) never added to
   the client's assets, so net worth in the After world excludes the home.
   This does not affect CLV, but it is an adjacent counterfactual question a
   quant may raise about the net-worth score.

## 7. Backtest instruction

Before any backtest is signed off, run it with
`OwnerOccupiedImputedRentEnabled: true` and per-client `CurrentMonthlyRent`
from the partner's application data. Flipping the flag in the shipped config
requires regenerating goldens together with the flip (guarded by
`test_shipped_config_has_flag_disabled`).
