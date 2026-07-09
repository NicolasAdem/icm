# The Intertemporal Capital Model (ICM)
### A complete overview — synthesized from project sessions, June 29 – July 6, 2026

*Author context: this document consolidates the state of the ICM as recorded in the working sessions of the past week (the "Resuming critical codebase project" sessions of July 4–6, the July 1–2 progress reviews, and the technical detail those sessions carried forward in their handover documents). Where a fact is provisional or unproven, it is marked as such — the project's own working agreement demands it.*

---

## 1. What the ICM is

The Intertemporal Capital Model is a **Python/Flask lifetime wealth simulator for retail banking**. Given a single client profile — age, profession, country, income, existing assets and liabilities, and a candidate credit product (typically a mortgage) — it simulates that client's entire financial life, **month by month, from today until statistical death**, and computes what that client is worth to the bank over the whole relationship.

It answers two questions no standard credit model answers together:

1. **What is this client's lifetime value (CLV) to the bank** — not this quarter, not this loan, but across the full arc of income growth, savings accumulation, product holdings, retirement, and estate?
2. **What is the optimal price (mortgage rate) for this specific client** — the rate that satisfies the bank's return-on-equity target given that lifetime value, rather than a one-size-fits-all rate card?

The core mechanism is **counterfactual comparison**: the model runs the client's life in parallel worlds — *Before* (no new product), *After* (product granted), and *Acquired* (the historical relationship to date) — and the difference between those worlds is the economic impact of the lending decision. This is the "intertemporal" in the name: value is measured across time, not at origination.

### Architecture (as of July 6, 2026)
- **Backend**: Python/Flask, organized into a model layer (I/O, parameters, bisection), simulators (income, life, cost-to-live, finances, product), and engines (per-country tax engines, profession curve engine, currency middleware).
- **Frontend**: HTML + nine JavaScript modules rendering wealth trajectories, milestone tables, CLV scores, and the optimal-rate output.
- **Configuration**: per-country JSON parameter files (`be.json` etc.) covering 11+ countries, with Belgium as the fully calibrated reference market.
- **Test discipline**: ~2,089 tests passing / 6 skipped in the sandbox (≈2,041/54 expected on Windows), golden-fixture regression testing, synthetic validation suite (5/5), and a working agreement that every fix ships with a guard test and no golden file is ever regenerated without a named cause.
- **Delivery pipeline**: a proven three-command runbook from "bank hands over a CSV" to "correlation number" — the pilot ingestion kit, intake validator, and back-test runner were completed and dry-run end-to-end this week.

---

## 2. What it does, concretely

For each client, the ICM produces:

- **A full monthly wealth trajectory** to death: income (profession curve), taxes (country tax engine), cost of living (sigmoid consumption model), savings, investments, debt service, retirement transition, and estate at death.
- **A CLV score**: a dimensionless index of the bank's discounted lifetime profit on the client, computed from product margins over transfer rates and rescaled against a reference population distribution.
- **A CLV delta**: the change in that score if the credit is granted — the direct answer to "should we want this client, at this price?"
- **An optimal mortgage rate**: the highest rate at which the bank's ROE on the relationship stays at or below its target (e.g. 14%), found by bisection search. Exceptional clients correctly return "no feasible upper bound" — profitable at any rate.
- **Milestone outputs**: net worth at key ages, retirement wealth with and without the project, asset composition at death.
- **Segment-level narratives** (new this week, item C10): the corrected commercial story after the counterfactual-rent audit — e.g., first-time-buyer mortgages at 2018–21 rates showing *positive* CLV deltas once owner-occupied imputed rent is properly charged in the no-mortgage world.

---

## 3. Why competitors don't have this

This is the honest version, including the counterargument raised this week.

**What is genuinely differentiated:**

1. **Lifetime horizon instead of loan horizon.** Standard bank pricing engines and credit-risk models (PD/LGD/EAD under IRB, rate cards by LTV bucket) evaluate *the loan*. The ICM evaluates *the relationship* — including cross-sold products, deposit balances the client will accumulate over 40 years, and the retirement phase. Very few institutions model client value at monthly resolution to death.
2. **Counterfactual construction.** The Before/After/Acquired framing — including the subtle correction shipped this month, where the no-mortgage world must be charged imputed rent or every mortgage looks artificially value-destructive — is a modeling discipline most CLV dashboards (which are backward-looking aggregations) simply don't do.
3. **White-box transparency.** Every number is traceable: parameters have documented provenance (`PARAMETER_PROVENANCE.md`), fixes have guard tests, biases are audited and pinned rather than hidden. For a bank's model-risk and regulatory teams (SR 11-7 / ECB TRIM-style scrutiny), an auditable deterministic model is *easier to approve* than a black-box ML score. This is a real commercial argument, not a cope.
4. **Actionability.** The bisection pricing loop turns the theory into a number a mortgage advisor can quote tomorrow morning. CLV research stays in the analytics department; a rate goes into origination.

**What must be said honestly (the "you have no AI" critique):**

Large banks *do* have ML teams, churn models, next-best-offer engines, and CLV estimates. What they typically don't have is a forward-looking, economically structured, per-client lifetime simulation tied directly to pricing. The ICM's moat is not that the math is impossible to replicate — it isn't — but that it is a *coherent, calibrated, tested, explainable system* built for a use case banks under-serve. The realistic threat is not that competitors have this today; it is that a bank's internal quant team could build a version of it if convinced the idea is valuable. The defense is speed, calibration data (see §6), and being the one who shows up with a validated Pearson r before anyone else bothers.

---

## 4. What value it provides

**To the bank:**
- **Pricing personalization**: capturing margin left on the table by rate cards. If lifetime value varies enormously across clients (it does — the model shows CLV scores ranging from near-zero to "unconditionally profitable"), uniform pricing systematically overprices the best clients (losing them) and underprices the worst.
- **Back-book insight**: the corrected C10 narrative — "your cheap 2018–21 mortgage back-book is worth more than you think, and we can prove which clients" — is a retention and cross-sell targeting tool, not just an origination tool.
- **Cross-sell prioritization**: empirically calibrated attach rates (Belgian mortgage data: ~89% current account, ~87% mortgage life insurance, ~93% for first-time buyers) tell the bank which relationships to deepen.
- **Advisor-level decision support**: a concrete rate and a concrete "this client is worth fighting for" flag.

**Order of magnitude**: even single-digit basis-point improvements in pricing precision across a mortgage book measured in billions translate to millions per year. This is the standard economics of pricing optimization — but note that *the ICM has not yet demonstrated this uplift on real bank data*. That is precisely what the pending back-test is for.

---

## 5. The mathematics — models used, described, and rated

This is the heart of the document. The ICM is a **deterministic, discrete-time, structural micro-simulation** — closer in spirit to life-cycle economics (Modigliani/Friedman consumption-savings theory) and actuarial projection than to statistical machine learning.

### 5.1 The mathematical components

| # | Component | Mathematical model | Description |
|---|-----------|-------------------|-------------|
| 1 | **Life-cycle wealth simulation** | Deterministic discrete-time state-space recursion (monthly step) | The engine. State (assets, liabilities, income, age) evolves month-by-month via accounting identities: income − tax − consumption − debt service = savings flow, compounded at parameterized returns, through working life, retirement (income fraction parameter), and death. |
| 2 | **CLV scoring** | Discounted cash-flow / NPV with funds-transfer pricing | Bank profit per month = client balances × (product rate − transfer rate), accumulated as `SumOfPotentialProfit`, discounted at a calibrated discount rate, rescaled by `ScoreRescaleDivisor` and positioned against a reference distribution (`ObservedValuesList`) — effectively a percentile/index transform. |
| 3 | **Optimal-rate search** | Bisection root-finding on a monotone constraint | Finds the maximum mortgage rate r such that ROE(r) ≤ target (14%). Classic bracketed bisection with an iteration budget (50); "no feasible rate" is the documented, correct degenerate case when even the lower bracket satisfies the constraint. This week's data work added market-derived brackets ([P10, P90] of the matching LTV × fixity cell) to speed convergence. |
| 4 | **Consumption (cost-of-living)** | Sigmoid (logistic) function of income with a floor | Consumption rises with income but saturates — an Engel-curve-shaped assumption. Hand-fitted; the floor behavior is the model's weakest audited component (C13: sample clients showing ~65% savings rates, diagnosed, pinned by guard tests, recalibration prescribed but not yet executed). |
| 5 | **Income dynamics** | Parametric profession curves (start income, retirement income, annual growth) | Piecewise-deterministic income paths per profession per country, sourced from Labour Force Survey data (fully for Belgium; several countries still carry Belgian-derived placeholders). |
| 6 | **Taxation** | Piecewise-linear progressive bracket engines | Per-country personal income tax + social contributions, implemented and tested for BE/NL/DE/FR/LU/DK; ES/IT/PL/IE/US still proxy to the Belgian engine (documented limitation). |
| 7 | **Counterfactual comparison** | Parallel-scenario differencing with imputed rent | Before/After/Acquired worlds run under identical parameters; the July item-11 audit added owner-occupied imputed rent to the no-mortgage world (`OwnerOccupiedImputedRentEnabled`), correcting a systematic anti-mortgage bias — the single most consequential mathematical fix of the recent period. |
| 8 | **Empirical calibration priors** | Frequency-based conditional probabilities | Cross-sell attach rates from ~3,930 closed Belgian mortgage deals (Hypotheekwinkel dataset), conditioned on borrower type — an empirical prior layer multiplied into product simulation. |
| 9 | **Historical-score adjustment** | Scalar discount factor | `AcquiredFactor = 0.75` down-weights the historical relationship score — a calibrated assumption, currently universal across countries. |
| 10 | **Validation framework** | Pearson correlation back-testing + golden-fixture regression | Planned validation: correlate model CLV predictions against realized bank revenue per client (the "Pearson r number"). Internal validation: golden fixtures, synthetic suite, guard tests against every diagnosed failure mode. |
| 11 | **Currency handling** | Deterministic FX middleware with fallback rates | Non-EUR profession curves normalized via a rate table with repo-derived completeness tests. |

### 5.2 Rating the mathematics

**Overall rating: 7/10 as an applied financial model — with the honest caveat that the score is provisional until the real-data back-test lands.**

**What earns the score:**

- **Structural coherence (strong).** This is a genuine economic model, not a scoring heuristic. Accounting identities close (the death-month bug was found *because* a golden file shifted by exactly one month of savings growth — that level of traceability is rare). The counterfactual logic, after the rent audit, is now economically defensible.
- **Numerical soundness (strong).** Bisection is the right tool for a monotone one-dimensional constraint; degenerate cases are documented rather than papered over; iteration behavior has been studied and improved with empirical brackets.
- **Engineering rigor around the math (exceptional for a project of this size).** ~2,089 tests, guard tests that pin every diagnosed bias so recalibration must be deliberate, provenance-tracked parameters, provisional numbers explicitly marked PROVISIONAL. Most bank-internal models are not held to this standard.
- **Transparency (strong, and strategically valuable).** Every output decomposes into interpretable parts — a regulatory and due-diligence asset.

**What caps the score:**

- **Determinism.** There is no stochasticity anywhere: no income shocks, no unemployment, no mortality distribution (death is a point, not a survival curve), no interest-rate scenarios, no prepayment/default behavior. A bank quant team will ask for at least scenario analysis, and ideally a stochastic layer (Monte Carlo over income/rate paths). The model currently answers "expected path" questions, not "distribution of outcomes" questions — and credit is fundamentally a tail-risk business.
- **Two known soft spots, both self-identified.** The cost-of-living sigmoid floor (C13) inflates savings rates and therefore deposit balances and CLV levels — diagnosed, guarded, not yet recalibrated. And `ScoreRescaleDivisor` remains a placeholder pending real revenue data.
- **Calibration concentration.** Belgium is genuinely calibrated; other countries variously reuse Belgian tax engines, income curves, and — importantly — the Belgian CLV reference distribution, which makes non-Belgian percentile scores not yet meaningful.
- **No empirical validation yet.** The single most important number in the project — the Pearson r between predicted CLV and realized client revenue — does not exist yet, because no bank has handed over data. The entire pipeline to produce it in three commands is built and proven on synthetic data; the input is missing, not the machinery.

**On the "it needs ML" question:** the honest mathematical answer is that ML is not what this model is missing. What it is missing is *stochasticity and empirical validation*. ML would be a sensible **layer on top** — e.g., learning residuals between ICM predictions and realized revenue after a pilot, or replacing the hand-fitted sigmoid with a fitted consumption function from household spending microdata — but replacing the structural core with a black-box model would destroy the explainability that is the product's regulatory selling point. "Structural model first, ML-calibrated corrections second" is a defensible and even fashionable architecture in quantitative finance.

---

## 6. Is it monetizable?

**Plausibly yes, but nothing is proven yet.** The realistic paths, in order of maturity:

1. **Paid bank pilot / back-test** (the current strategy). A bank supplies anonymized client and revenue data via the newly built ingestion kit; ICM produces the validation correlation and a segment-level value analysis of their back-book. This is the natural first revenue event and the credibility unlock for everything else.
2. **SaaS / licensing to banks and large financial institutions** for origination pricing and portfolio analysis — the end-state business. Per-country tax-engine expansion is explicitly deferred "until after a licensing deal," which is the right sequencing.
3. **Adjacent buyers**: mortgage brokers (the Hypotheekwinkel relationship shows brokers find it interesting), insurers (the cross-sell layer), and potentially wealth managers (the life-cycle engine is product-agnostic).

**Monetization risks, stated plainly:** enterprise bank sales cycles are long (12–24 months is normal); procurement, model-risk review, and data-sharing legal work are heavy; and a one-person seller who is starting a degree at Columbia in September has a bandwidth constraint that is at least as binding as any technical one. The most monetizable near-term asset is a *validated result* — the Pearson r — packaged with the C10 narrative.

---

## 7. Is there demand?

**Evidence for (real but thin):**
- A Belgian mortgage company (Hypotheekwinkel) responded positively, took a meeting, and shared a real dataset of ~3,930 closed deals — actual market participation, not just politeness.
- The problem is acknowledged in the industry: personalized/risk-based pricing, CLV-driven retention, and back-book management are live topics at every retail bank; regulators pressing on deposit betas and margin compression make lifetime-value thinking more relevant, not less.
- The corrected commercial narrative ("your low-rate back-book contains hidden positive-CLV clients — we can identify them") is a concrete, testable pitch rather than a generic analytics offer.

**Evidence against / unknowns:**
- No bank has yet said yes to a pilot; no revenue exists; no letter of intent exists.
- Banks' internal teams and established vendors (pricing-optimization suites, core-banking analytics modules) are substitute options a buyer will weigh.
- Demand for the *idea* is clear; demand for *this implementation from this seller* is exactly what the next phase must prove. As the project's own handover puts it: what's left is the part no model can do — getting a bank to hand over the data.

---

## 8. Current status snapshot (July 6, 2026)

- **Suite**: 2,089 passed / 6 skipped (sandbox), synthetic validation 5/5, all diagnosed failure modes guard-tested.
- **Closed recently**: counterfactual rent audit (item 11) fixed and guarded; C10 commercial narrative re-derived on corrected math; C13 sigmoid floor diagnosed and pinned; pilot ingestion kit + intake validator + back-test runner shipped and dry-run end-to-end; N11 regression guard re-armed on both fixtures.
- **Open**: B8 (line-by-line `be.json` provenance re-verification), C13 recalibration (sourced, one golden-regeneration session), outreach-materials alignment, and — above all — **securing a bank dataset for the live back-test**.

## 9. Bottom line

The ICM is a serious, well-engineered, transparently built structural CLV-and-pricing model with genuinely differentiated framing (lifetime counterfactual simulation tied to an actionable rate), sitting one validated real-data result away from having a credible commercial claim. Its mathematics are sound within their deterministic paradigm (7/10), its weaknesses are known, documented, and guarded rather than hidden — which is itself unusual — and its monetization case is coherent but entirely unproven until a bank pilot produces the correlation number the whole architecture was built to compute.
