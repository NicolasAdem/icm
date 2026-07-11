# ICM — Session Handover (2026-07-02)

Paste this document into a new chat to continue work on the Intertemporal
Capital Model. It supersedes ICM_Continuation_Plan_v2.md. Repo:
https://github.com/NicolasAdem/icm — working copy at C:\dev\icm (the OneDrive
copy is legacy; do not use it). Suite state at handover: ~1964+ passed,
54 skipped, synthetic validation 5/5.

## What the ICM is

A simulation engine that projects a bank client's entire financial life
month-by-month (income by profession curve, taxes per country, cost of
living, products) and computes two scores per scenario: net worth (client
wealth) and potential_score (the bank's discounted lifetime profit — the
CLV, exported by app.py as clvScore). The commercial claim: the CLV delta
(After minus Before a mortgage) prices the true value of a mortgage client.
Goal: validate this with a real backtest, then monetize.

## What was fixed in the 2026-07-01/02 sessions (all committed & pushed)

1. Golden drift: the 2026-06 rebuild of config/countries/be.json changed
   parameters without regenerating fixtures → 87 regression failures.
   Root-caused, goldens regenerated, green.
2. Cross-sell calibration silently dead: the same rebuild switched the
   CrossSellPriorsBE block to the raw dataset schema; every lookup returned
   None. The reader now supports both schemas. Guard:
   tests/test_cross_sell_calibration.py (asserts on-disk config resolves AND
   measurably shifts CLV).
3. Profession curve mode dead for generic inputs: "EMPLOYEE PRIVATE SECTOR"
   etc. matched nothing → silent flat growth. Engine now synthesises three
   aggregate archetypes from the 54 concrete professions (by
   employment_type), plus an EN/NL/FR alias table and a loud audit trail
   (SimulatorIncome.unmatched_professions). Guard:
   tests/test_profession_curve_activation.py.
4. Curve mode was also semantically wrong (affected ALL professions):
   (a) declared income anchored at career start instead of current age
   (+60% phantom income mid-career, 8x wealth explosion); (b) gross curve
   values consumed as net (+23% phantom). Fixed: curve anchors to today's
   NET income and supplies only the shape. Known documented approximation:
   today's average tax ratio applied across the trajectory.
5. Backtest harness measured the wrong quantity: calculate_score_rescaled
   returns client NET WORTH, not CLV. Runner now reads potential_score.
   This explains the historical 1032% bias vs reference models in
   calibration_review.json.
6. Correlation validated on |r|: a perfectly inverted model would print
   VALIDATED. Now signed, with an explicit INVERTED status and a
   per-regressor breakdown (delta / before / after vs revenue).
7. FullBundleAttachRate was applied to the mortgage's funding cost
   (economically inverted, inflated margin 22bp). Removed; attach weighting
   only on ancillary products. FullBundle key currently unused, reserved.
8. Session C: NBB borrower segmentation live (FTB/Other/BTL; explicit
   Project.BorrowerType input field, else inferred: RentFuture project
   income→BTL, no existing credit→FTB, else OTHER). Mortgage Life Insurance
   and Home Insurance added as fee-only revenue products (zero balance,
   attach-weighted FeePerYear into the CLV loop; MLI expires at mortgage
   maturity). Net worth provably untouched (goldens unchanged). Guard:
   tests/test_cross_sell_segmentation.py.
9. Backtest runner gained --mode divisor (scripted ScoreRescaleDivisor
   recalibration; current 100,000 is nearly right: median raw Before CLV
   ≈ 93.7k on sample clients). Frontend profession catalog now served from
   the engine (includes the aggregate archetypes, flagged isAggregate).

## Model economics to remember (not bugs)

- Transfer pricing is deposit-funded by design (documented in
  parameters.json): mortgage NIM = rate − 1.0%; deposits earn 2.75% − rate.
- Consequence: mortgages below ~3.5% have NEGATIVE CLV deltas (repayment
  drag on deposit margins outweighs NIM). All 10 sample clients (2018-19
  vintage, 1.85-1.95%) score negative. Synthetic expectations encode this
  honestly (economically forced assertions only).
- Score field in regression fixtures = net worth; CLV lives in
  potential_score. Cross-sell and insurance revenue affect CLV only.

## Strategy (updated 2026-07-02, per Nicolas)

Hypotheekwinkel's role is credibility and bank introductions, NOT backtest
data. The backtest target is a BANK data partnership: banks hold exactly
what the CLV claims to predict (realised revenue/margin per client over
years, deposit balances, product holdings). This is strictly better: the
backtest then tests the real claim, not a broker-revenue proxy. The
correlate machinery and per-regressor breakdown apply unchanged to a bank
CSV. No email to Hypotheekwinkel is being sent; Nicolas drafts bank
outreach in parallel with continued model work.

## Honest status: is the model "done, without flaws"?

Functional, verified, and guarded: yes. Every defect FOUND has been fixed
and has a guard test making its silent-failure mode impossible. Flawless:
no — the following is what remains, split by severity. None of it blocks
bank outreach; items in (A) should be resolved before a backtest is
SIGNED OFF, items in (C) are the questions a bank's quant team will ask in
due diligence and deserve prepared answers.

(A) Provisional numbers — must be replaced before backtest sign-off
1. Insurance FeePerYear values (MLI 105, Home 75 EUR/yr) are
   industry-typical estimates, clearly marked PROVISIONAL in
   parameters.json. Replace with partner-provided per-policy distribution
   revenue (a bank can supply this directly).
2. ScoreRescaleDivisor = 100,000 is a placeholder; --mode divisor
   recalibrates it in one command once real client rows exist (on sample
   data it is already nearly right: median raw Before CLV ≈ 93.7k).

(B) Known approximations & gaps — documented, not blocking
3. Curve mode applies today's average net/gross tax ratio across the whole
   income trajectory (progressive-tax netting per age would need the tax
   engine per simulated year). Documented in simulator_income.py.
4. tests/fixtures/input2.json is byte-identical to input1.json — the second
   regression case adds zero coverage. Create a genuinely different profile
   (e.g. FTB civil servant, no BTL) and regenerate its golden.
5. Frontend state.js STATIC_PROFESSIONS fallback list never inspected
   (income.js reviewed, backend catalog fixed). Verify each entry resolves.
6. Cross-sell calibration exists for BE only; all other countries run
   uncalibrated (documented per-country). Fine for a Belgian bank pilot.
7. Unused priors segments (by_ltv_bucket, joint_conditionals, by_lender) —
   possible refinements, not blockers.
8. The 2026-06 be.json parameter rebuild was accepted on its documented
   sources; it has not been independently re-verified line by line against
   ICM_Parameter_Validation_2024-2025.md.

(C) Modeling choices a bank quant will challenge — prepare answers
9. Deposit-funded transfer pricing (mortgage funding cost = 1.0% savings
   rate, not a tenor-matched funds-transfer-pricing curve). Documented and
   defensible for a retail deposit-funded balance sheet, but a bank with
   internal FTP will want the model run with THEIR transfer curve — the
   parameter is configurable per product.
10. Consequence of 9: mortgages below ~3.5% show NEGATIVE CLV deltas
    (deposit-drag exceeds NIM). Decide whether that is the story you defend
    (plausibly true for 2018-2021 vintages) before a bank sees it.
11. The Before/After counterfactual: whether the no-mortgage world should
    charge implicit rent (cost-of-living treatment of housing across the
    two scenarios) has been QUESTIONED but never audited. If Before-world
    clients live cost-free relative to After, the delta is biased negative.
    Worth one focused session before any backtest is published.
12. Cross-sell attach rates come from broker data (Hypotheekwinkel), not
    bank data; a bank pilot should recalibrate CrossSellPriorsBE from the
    bank's own attach rates (the loader accepts both schemas).

## Key file map

- Engine core: backend/simulators/simulator_finances_of_person.py (products,
  attach rates, CLV loop), simulator_income.py (curve mode),
  backend/engines/profession_curve_engine.py (curves, aggregates, aliases)
- Config: config/parameters.json (products incl. PROVISIONAL insurance
  fees), config/countries/be.json (v 2026-06-rebuilt-v2, holds
  CrossSellPriorsBE)
- Validation: backend/data/back-test/backtest_runner.py (4 modes:
  synthetic / backtest / correlate / divisor)
- Guards: tests/test_cross_sell_calibration.py,
  test_profession_curve_activation.py, test_cross_sell_segmentation.py,
  test_icm_regression.py (+ goldens output1/2.json)

## Working agreement that produced these results

Reproduce in sandbox before changing anything; never regenerate goldens
without naming the cause; every fix ships with a guard test that makes the
silent-failure mode impossible; provisional numbers are marked PROVISIONAL
with derivation notes, never silently invented; commit and push after every
green session.