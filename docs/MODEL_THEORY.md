# ICM Model Theory

**Intertemporal Capital Model — methodology reference for model validation**
Version 2026-07-11 (session β) · Derived directly from the code at commit state 2026-07-11; every formula in this document is cross-referenced to the file and function that implements it. Where the document and the code disagree, the code is authoritative and this document has a bug.

Audience: a bank's model-validation or model-risk team evaluating the ICM before a back-test collaboration. Companion documents: `ICM_BackTest_DataSpec` (what data the back-test needs), `VALIDATION_RUNBOOK.md` (how the back-test is executed), `PARAMETER_PROVENANCE.md` (source citations for every calibrated parameter), `docs/VALIDATION_FINDINGS.md` (external calibration history of the tax engines).

The single most important disclosure comes first: **the ICM has not yet been empirically validated against realized client outcomes.** Every mechanism below is either sourced from public sector statistics, fitted to public survey data, or calibrated on one anonymised Belgian mortgage-broker dataset. The purpose of the planned back-test is to measure, for the first time, the correlation between the ICM's ex-ante score and realized client value. Section 12 lists every known limitation; the model's authors are not aware of any material limitation that is not in that list.

---

## 1. What the ICM computes

The ICM is a deterministic, month-resolution life-cycle simulation of one retail client's finances, run three times per request (`app.py::_run_simulation`, lines 1242–1419):

1. **Acquired** — a historical back-cast from the client's assumed career start (`AgeOfStart`, default 25) to today, used to estimate the asset base the client *should* have accumulated (`backend/simulators/simulator.py::Simulator.get_acquired`).
2. **Before** — a forward simulation from today until expected death, of the client's finances *without* the proposed mortgage. The bank-profit accumulator of this run is the baseline client lifetime value (`simulator.py::get_client_potential_score`, label `"Before"`).
3. **After** — the identical forward simulation with the project applied: own funds are drained from the client's asset products, the mortgage is added as a liability at the primary bank, and any future rental income attached to the financed property starts flowing (`model_io.py::Input.remove_own_funds_and_add_liability`, `check_if_future_income_there_and_if_so_move_to_income`).

**The score of interest is the difference `After − Before`** on the discounted bank-profit accumulator (`potential_score`): the net-present-value contribution of granting this specific loan to this specific client, including every knock-on effect on deposits, savings, investments, cross-sold insurance, and overdraft behaviour over the client's remaining lifetime. This is the quantity the back-test will correlate against realized outcomes (`backend/data/back-test/backtest_runner.py::run_simulation`, which extracts `clv_score_delta = After.potential_score − Before.potential_score`, both divided by `ScoreRescaleDivisor`).

`After − Before` rather than `After` alone is a deliberate identification choice: the total `After` score is dominated by non-mortgage product margins that exist in both worlds. Differencing removes everything common to the two worlds, leaving only what the loan causes — and, as a side effect, makes the return-on-equity used in pricing monotonic in the mortgage rate, which is what lets bisection converge (`simulator.py::get_return_on_equity`, docstring and lines 183–191).

### 1.1 Simulation clock and conventions

Time advances in monthly ticks. Month 0 initialises state without an income update; subsequent months run the full financial step (`simulator.py` lines 34, 49–53 and 89–96). The forward loop ends when the person dies; the acquired loop ends the month the person's historical age reaches today's age, with the break placed *after* the financial update so the final month is captured (comment at `simulator.py` lines 36–47). Both loops are hard-capped at 1,200 months (100 years) as a runaway guard.

All monetary amounts are rounded to euro cents at every mutation via `Utils.to_euro_amount` (`backend/model/utils.py`, line 104). Annual rates convert to monthly rates geometrically: `r_m = (1 + r_y)^(1/12) − 1` (`utils.py::year_to_month`). Discounting uses `DiscountRatePerYear = 0.10` (`config/parameters.json`), a through-the-cycle cost-of-equity estimate for a Belgian retail bank (source note in the JSON: CAPM 8.9–10.5%, EBA RAR Nov 2024 modal range 10–12%).

The simulation is fully deterministic: no random draws anywhere. Life expectancy is a point estimate per age and gender from the country `AgeList` (106 single-age entries in `config/countries/be.json`), converted to a fixed age of death at initialisation (`simulator_life_of_person.py::_get_expected_age_of_death_in_months`). There is no mortality, unemployment, divorce, or prepayment stochasticity; the model is a central-scenario projection, not a distribution. Determinism has been verified byte-identical across Windows and Linux on the full test suite and the 20-client sample-book back-test (2026-07-09 session record).

### 1.2 Parameter layering

Parameters resolve in three layers, merged at request time (`app.py::_find_and_load_parameters`, `_merge_institution_raw`): the universal scaffold `config/parameters.json`, overridden by the country file `config/countries/{cc}.json` (Belgium carries the full calibration; ten other country files exist with partially calibrated values), overridden by an optional institution file `config/institutions/{id}.json`. Every calibrated value in these files carries an inline `_source` note; the full citation trail is `docs/PARAMETER_PROVENANCE.md`.

---

## 2. Income model

### 2.1 Input semantics

Each client declares one or more income streams (`IncomeList`), each with a type, a gross monthly amount, and optionally a profession. Income types fall into two classes (`config/parameters.json → IncomeList`):

Professional types — `EmployeeSalary`, `CivilServant`, `SelfEmployedIncome` — are converted gross-to-net by a country tax engine (section 2.2). All other types (`RentExisting`, `RentFuture`, `BenefitsUnemployment` at weight 0.8, `MealVouchers`, and so on) use a flat lookup weight from parameters: `net = gross × weight` for `TypeOfEuro 0/1`, or `gross = net / weight` for `TypeOfEuro 2` (`utils.py::to_weighted_income_amount`, lines 264–283). `RentExisting` and `RentFuture` carry weight 0.75, a haircut representing taxes, vacancy and maintenance on rental income.

### 2.2 Tax engines

For the three professional types, the flat weight is replaced by a full personal-income-tax and social-contribution computation via the per-country engine registry (`backend/engines/tax/tax_engine_registry.py::get_tax_engine`; dispatch at `simulator_finances_of_person.py::_initialize_incomes`, lines 746–787). Thirty-one country engines exist; countries without a dedicated engine fall back to the Belgian engine as a proxy, and non-EUR engines (e.g. CH) declare `ENGINE_CURRENCY` so amounts are converted EUR↔local around the computation (lines 758–771). Any engine exception falls through to the weight-based conversion and is recorded in an audit trail surfaced in the API response (`tax_engine_fallbacks`, `modelMeta.taxEngineFallbacks`) so a reviewer can always distinguish engine-computed from approximated income.

The Belgian engine (`backend/engines/tax/tax_engine_be.py`) implements income-year-2025 rules: PIT brackets 25/40/45/50% with boundaries €16,310 / €28,790 / €49,840 annual; employee NSSO 13.07% of gross; self-employed social contributions 20.5% up to the €73,367 annual ceiling and 14.16% above; professional expense deduction 30% capped at €5,930/yr; and the belastingvrije som of €10,910/yr applied — correctly, per post-AJ2017 law — as a bottom-rate *tax credit* (€2,727.50), not a base deduction (fix FND-BE-1; the base-deduction treatment overstated net by up to (50−25)% × 10,910). A floor guarantees net ≥ 35% of gross to suppress rounding artefacts at very low incomes. Documented scope exclusions: municipal surcharge (~7% of PIT on average), werkbonus, and the special social contribution (BBSZ). The engine was externally calibrated against payroll references in `tests/tax/test_tax_engine_validation.py`; the calibration history (findings FND-BE-1/2/3, residual error after fixes) is in `docs/VALIDATION_FINDINGS.md`.

### 2.3 Profession income curves

Flat per-year income growth is a poor model of career dynamics. When the declared profession matches an entry in the country's empirical curve file (`backend/data/profession_curves/professions_{cc}.json`, 31 countries), the income stream switches to **curve mode**: each month, income is set by evaluating the profession's age-indexed gross-income curve at the person's current decimal age, scaled to the client's declared income (`simulator_income.py::_move_to_next_month_curve`; `profession_curve_engine.py::evaluate_income`, scale = declared / curve's `income_at_start`).

Two semantic corrections here are essential for a validator to know, because both were live bugs before mid-2026:

**Anchor semantics** (`simulator_income.py`, lines 163–199, "SEMANTIC ANCHOR FIX 2026-07"). The client's declared income is what they earn *today*, at their current age — not at career start. The engine therefore inverts the curve: `career_start_equivalent(profession, current_age, declared_amount)` maps the declared amount back to its career-start equivalent (`profession_curve_engine.py`, lines 416–450), so the curve reproduces the declared income at the current age and contributes only the *shape* of past and future progression. Without this inversion, a mid-career client's whole career progression was re-applied on top of today's income (~+50–70% overstatement, compounding into a multi-hundred-thousand-euro net-worth explosion over 40 years — observed on the regression fixture when curve mode first activated). The anchor uses the net amount; since only the shape ratio `curve(age)/curve(current_age)` survives the recalibration and the shape is scale-invariant, this simultaneously avoids granting the client the gross/net gap (~+23%) as free income. The cost of this construction is an approximation stated plainly: today's average net/gross ratio is applied across the whole trajectory rather than re-running progressive tax at each age (comment at lines 181–184).

**Generic archetypes** (`profession_curve_engine.py`, lines 193–336). Real inputs frequently declare generic professions ("Employee private sector") that no concrete curve matches; historically these silently fell back to flat growth — the most common client profile bypassing the model's flagship feature. The engine now synthesises three aggregate archetypes (employee private sector, employee public sector, independent) as the normalised-shape mean of all concrete curves sharing the corresponding `employment_type` (minimum three constituents), re-anchored to the constituents' mean starting income, plus an alias table covering the EN/NL/FR labels of the classic Belgian bank taxonomy. Every derivation is from empirical constituent curves; no figures are invented, and a concrete profession with the same name always wins over an alias. A profession that still matches nothing triggers a loud warning and lands in a machine-checkable audit list (`SimulatorIncome.unmatched_professions`) rather than degrading silently.

At retirement (country `AgeOfRetirement`; BE = 66) the income transitions to the profession's scaled empirical retirement income, floored by the client-declared minimum (`_transition_to_retirement_curve`), or — in flat mode — to `max(amount × IncomeRetirementFraction, IncomeRetirementMinimum)` (defaults 0.20 and €800; both flagged as Belgian-reference fallbacks for other countries). Post-retirement income grows at `IncomeRetirementGrowthPerYear` (1%).

### 2.4 Acquired-pass income semantics

The historical back-cast deliberately does **not** use the tax engine or curve mode (`_initialize_incomes_acquired`, lines 878–927, and the rationale block at lines 829–846): applying 2025 PIT rules to income earned 10–25 years ago is wrong, and scaling the curve from the current-age declared income as if it were career-start income systematically inflates the back-cast. Instead the raw gross amount is rolled back to age-of-start by dividing out the flat monthly growth rate, and the weight-based net conversion is applied to the rolled-back gross. Rolling back the *net* figure with a *gross* growth rate would mix bases; the code explicitly avoids this.

---

## 3. Cost-to-live model

Two models are implemented and selected by `CostToLiveModel` (`simulator_cost_to_live.py`); the shipping default is `"sigmoid"`. The alternative `"aspects"` model — a bottom-up structural build from seven expense aspects with complexity/luxury behavioural indices — is fully implemented and tested but off by default; flipping it is defined as a golden-regenerating event and it is not part of the pilot configuration, so it is not further described here.

### 3.1 The savings-fraction curve (C13 recalibration)

Monthly consumption is `income × (1 − f(y))` where `f(y)` is the fraction of net income available for saving:

```
f(y) = f_max · (1 − exp(−k · (y − y₀)))    for y > y₀,   else 0
```

with `y` the household's total net monthly income, `y₀ = CostToLiveIncomeReference = €1,840` (the net income at which saving begins), `f_max = CostToLiveSavingsFractionMax = 0.67`, and `k = CostToLiveSavingsSlopePerEuro = 0.000175 /EUR` (`simulator_cost_to_live.py::_calculate_fraction_available`, lines 579–618). All three were fitted against Statbel HBS 2024 Belgian cash consumption (total consumption minus imputed rent) by income-quartile group; the fit report is `backend/data/hbs_2024/refit_report.json`.

This curve replaced a legacy sigmoid with three diagnosed defects — it pinned f = 1.0 at its anchor, made savings *fall* with income over part of the range, and fed net income into a gross-calibrated anchor — documented in `docs/ICM_CoL_Sigmoid_Audit.md`. The legacy age modulation was dropped with the refit: HBS 2024 shows per-consumption-unit spending nearly flat across age bands and offers no income-by-age cross-tabulation that could support an age-varying fraction (docstring, lines 599–604).

### 3.2 The household floor

Consumption is floored at `CostToLiveInMonthMinimum + dependants × CostToLiveInMonthMinimumPerDependantPerson` (BE: €1,450 + €450 per dependant), growing at `CostToLiveInMonthMinimumGrowthPerYear` (2%) on live forward ticks (`move_to_next_month`, lines 427–445). The binding value each month is `max(income-fraction consumption, floor)`. In the acquired back-cast the floor is deflated month-by-month to the age-of-start price level and then held (the `do_minimum_update` flag is False on back-cast ticks; `initialize_acquired`, lines 351–391).

Dependants are supplied as a count plus an optional event timeline (`dependantEvents: [{age, count}]` in the API; `simulator_life_of_person.py`, lines 31–36, 95–106). A former hard-coded rule that granted every childless client one dependant at age 30 has been removed; household composition is now entirely caller-controlled.

### 3.3 The counterfactual rent offset (item 11)

The sigmoid is fitted on *total* household expenditure, housing included, and is charged identically in the Before and After worlds — while the After world additionally pays the full mortgage annuity. An owner-occupier buyer would therefore keep paying the implicit rent embedded in consumption for life, biasing the After−Before delta structurally negative. Measured on the ten sample clients this bias was −1.59 in aggregate (−1.31 → +0.28 after the fix) and produced six spurious negative deltas (`docs/ICM_Counterfactual_Rent_Audit.md`).

The fix (`simulator_finances_of_person.py::_initialize_counterfactual_rent_offset`, lines 932–1005, applied at lines 1039–1058): in the **After scenario only**, monthly consumption is reduced by the rent the client no longer pays, floored at zero, with the offset growing at the consumption floor's growth rate (Belgian rents are index-linked). Activation requires all of: the `OwnerOccupiedImputedRentEnabled` flag (ships true), scenario label `"After"`, a project with positive credit, and a borrower segment other than buy-to-let (a BTL purchase does not change the client's own housing situation). The rent figure comes, in priority order, from `Project.CurrentMonthlyRent` — the client's actual declared rent, which banks hold in the application file (activates for first-time buyers and movers alike) — or, for first-time buyers only, from imputation as `(own funds + credit) / OwnerOccupiedImputedRentMultiplier` (fallback multiplier 350 ≈ 3.4% Belgian gross yield). For non-FTB clients without a stated rent the tenure transition is ambiguous and nothing is imputed. Sensitivity: the sign of the aggregate bias correction is robust across all defensible yields (aggregate delta +0.91 at multiplier 250, +0.28 at 350, −0.07 at 450; `_OwnerOccupiedImputedRentMultiplier_note` in parameters.json). A bank pilot should always populate `CurrentMonthlyRent` and make imputation moot.

---

## 4. The monthly financial ledger

`SimulatorFinancesOfPerson.move_to_next_month` (lines 1014–1179) executes a fixed sequence each month. In order: incomes update (section 2); consumption is computed and the counterfactual offset applied (section 3); liabilities charge interest and amortise; a strict waterfall pays costs; residual income is allocated across accounts; products grow; the score accumulates.

### 4.1 Liability mechanics

Each liability type has a distinct monthly treatment (`simulator_product.py::move_to_next_month_liability`, lines 199–273). `CONSTANT` is a standard annuity: payment `a = P·r / (1 − (1+r)^(−n))` (`utils.py::get_constant_periodic_amount`), split into interest `= −balance × r` and capital `= a − interest`, both booked as non-deferrable cost; the balance amortises and maturity decrements. `DEGRESSIVE` repays linear capital `−balance / n` plus interest. `BULLET` charges interest-only until the final month, which repays the whole balance. `PERPETUAL` (credit cards and the current account in overdraft) charges interest as a hard cost and — a deliberate, conservative design convention carried from the original implementation — books the *entire outstanding balance* as a carry-able cost each month, so the model always attempts to clear revolving debt from available assets before saving anything (comment at lines 257–271; the overstated cash demand this implies for large revolving balances is a documented limitation, P2).

The Primary Current Account is initialised as a dual asset-and-liability (`_initialize_products_dummy`, lines 373–381): as an asset it earns the deposit rate; when its balance goes negative the PERPETUAL branch charges the overdraft rate (`CurrentAccountLiabilityRatePerYear`, BE 7%) — the two rates live in separate fields and are never conflated (design note in `simulator_product.py`, lines 294–302).

### 4.2 The payment waterfall

Non-deferrable costs (consumption plus amortising-loan payments) are paid from income first; any shortfall drains assets in the fixed order current accounts → savings → investments, and finally the first current account is allowed to go negative (`_reduce_balance_of_assets`, lines 1356–1403, with `can_go_negative_on_current_account=True` for this class of cost). Carry-able (perpetual) costs are then paid from remaining income and assets *without* pushing the current account negative, and every euro actually recovered is re-credited onto the perpetual liability balances (`_remove_balance_of_perpetuals`, lines 1405–1441). The re-credit predicate is type-based, matching the cost-creation predicate exactly — the C1 conservation fix: the previous name-based predicate never matched the overdrawn current account, so overdraft repayments were debited from assets and credited to nothing, destroying money at a measurable rate (a client with the account at −500.00 lost exactly 500.00 in month 0; the full arithmetic derivation is in the fix comment, lines 1411–1433).

### 4.3 Allocation of residual income

Whatever income survives the waterfall is split across savings, investment, and current account using the age-and-income bracket table `ProfileList` (NBB/ECB household balance-sheet calibration 2024; 40 brackets). Bracket resolution takes the smallest bracket whose bounds still contain the client (`model_parameters.py::search_profile`, lines 431–457 — made order-independent by fix S10). The current account receives the exact residual so the three allocations sum to available income to the cent (lines 1133–1155). In the client's retirement year, the accumulated group-insurance (second-pillar) balance is transferred into savings in one move (lines 1157–1162); the employer group-insurance contribution itself accrues monthly during the career as `income × group_insurance_employer_fraction` per profession.

### 4.4 The conservation invariant

The entire ledger above satisfies a machine-checked per-month identity, derived from the code (not from a design sketch) in `tests/test_conservation_invariants.py` (docstring, lines 1–98): with `B` the signed sum of all product balances,

```
Δ(B) = income + group_insurance + asset_growth − cost_to_live − interest
```

to within ±€0.04 per month — a tolerance *counted* from the eight rounding sites that can separate the two sides (0.005 × 8), not hand-tuned. The identity is asserted every month of every client by hypothesis-driven property tests, alongside no-NaN/inf, non-negativity of savings/investment/group-insurance balances, and a derived 1.1-cent bound on residual balances of matured amortising loans. The test's failure protocol forbids loosening the tolerance; the C1 money-destruction defect above was found by exactly this property.

---

## 5. Products, cross-sell, and the CLV score

### 5.1 Bank profit per product

The score accumulator (`_calculate_present_value`, lines 1185–1268) adds, each month and for every product, the discounted bank profit:

```
assets:       (transfer_rate_m − asset_rate_m) × balance  +  fee_m
liabilities:  (liability_rate_m − transfer_rate_m) × |balance|  +  fee_m
discounted by 1 / (1 + r_m)^t
```

`TransferRatePerYear` carries two deliberate meanings (source notes in `parameters.json → ProductAtPrimaryList`): on asset products it is the bank's deployment rate on client money (2.75%, an ECB-DFR-based conservative midpoint), so the asset margin is deployment minus what the bank pays the client; on liability products it is the bank's cost of funds (1.0%, the Belgian regulated-savings rate), so the mortgage margin is the client rate minus funding — e.g. a 3.0% mortgage contributes 200bp of NIM. Two structural guards: the dual asset/liability current account has its fee counted exactly once (asset block only; lines 1196–1207), and the scoring mode is validated against a whitelist — `SumOfPotentialProfit` for the forward CLV pass, `Potential` (discounted balances) for the acquired pass — so a typo can no longer silently score the wrong quantity (2026-07-09 fix, lines 1209–1234).

The client's own net worth never includes bank margins or fees: `if_asset_rate_per_month` and `fee_per_month` exist only in the score, never in balances (this separation is one leg of the conservation identity above).

### 5.2 Cross-sell attach model

The legacy model implicitly assumed every mortgage client holds every ancillary product at the primary bank with probability 1. This is replaced by empirical attach probabilities from `CrossSellPriorsBE` (`config/countries/be.json`): an anonymised Belgian mortgage-broker dataset of 3,930 closed deals across 18 lenders, deed dates April 2024 – April 2027 with ~94% in 2025–2026 (the dataset's own `_meta` block, which also states its limitations: a broker-channel sample may over-represent rate-shoppers and first-time buyers versus the total Belgian market, and attach is measured at origination). The attach rate scales *only the bank's revenue-side fields* (transfer margin and fee) of the relevant product — never the balance, which is the client's real money and does not shrink because the model acknowledges uncertainty about a relationship (`_get_cross_sell_attach_rate` and application sites, lines 38–130, 354–371, 517–535).

Unsegmented rates: Primary Current Account 88.93% (measured directly); Primary Savings Account 88.47% (proxy: salary-domiciliation rate, on the assumption that salary-domiciled clients keep their main savings at the same bank — a documented proxy, not a measurement). Where the borrower's NBB classification is known, segment-specific rates from `by_nbb_classification` supersede the overall rate (`_get_segmented_attach_rate`, lines 152–179); for mortgage life insurance the spread is material — FTB 93.5% vs BTL 73.7%, twenty points of CLV-relevant difference. The borrower segment resolves from explicit `Project.BorrowerType` (`FTB`/`OTHER`/`BTL`) or, failing that, by inference: positive `RentFuture` income on the project ⇒ BTL; an existing credit among declared products ⇒ OTHER; otherwise FTB (`_resolve_borrower_segment`, lines 182–216). Because the After transformation appends the project mortgage as a product named "Primary Credit", the segment is resolved and stamped onto the project *before* that transformation — otherwise every genuine first-time buyer would self-classify as OTHER (`model_io.py`, lines 216–236, guarded by `tests/test_counterfactual_rent_offset.py`).

One negative decision worth recording: an earlier pass applied the full-bundle attach rate (79.77%) to the mortgage itself. This was removed (2026-07) because scaling the mortgage's `TransferRatePerYear` — its *funding cost* — by an attach probability increased the margin by ~22bp; an attach probability is not a funding discount, and the anchor product being priced is certain in the After world. Attach weighting belongs exclusively to ancillary products (comment block, lines 508–516).

### 5.3 Ancillary insurance products

When the client holds a mortgage, two fee-only revenue products are added (Session C; lines 583–640): **Mortgage Life Insurance** (schuldsaldoverzekering) and **Home Insurance** (brandverzekering). They carry no balance — client net worth is untouched — and contribute `FeePerYear × attach_rate / 12` per month to the score, with the attach rate segment-specific as above. MLI revenue runs for the longest credit maturity (default 240 months when maturities are undeclared); home-insurance revenue runs while the client lives. The expiry is enforced in the score loop itself: for these two products the fee is only counted while `time_in_months` is inside the product's active lifetime, whereas other products keep the legacy fee-for-life behaviour (lines 1242–1252).

The fee levels — MLI €105/yr, Home €75/yr — are the bank's expected annual distribution revenue per policy, sector-validated 2026-07-10 against the Test-Aankoop premium envelope, the AFI ESCA 0–40% intermediary commission band (30% applied), and Assuralia fire-branch figures with the flora.insure 25% commission ceiling (full derivation in the `_FeePerYear_source` notes in `parameters.json`). These are *sector central estimates*, explicitly superseded by partner-provided per-policy revenue at back-test intake — a scheduled one-time golden regeneration (`VALIDATION_RUNBOOK.md`). A missing parameters entry yields fee 0.0 and the product contributes nothing; the model never silently invents revenue (lines 616–627).

### 5.4 Product merge semantics

Client-declared products and parameter-default placeholders sharing a name are merged by summing balances, with client-provided rate fields always winning over defaults (`_merge_products`, lines 1494–1554; the `is_client_provided` flag from Enhancement 10). Credit products are never merged — summing two loans' balances would corrupt their independent amortisation schedules — via an explicit frozen name set that provably equals what the historical substring rule matched across every config file and runtime literal (refactor 2026-07-10, pinned by `tests/test_merge_exclusion_list.py`, which fails loudly if a future product name would have been silently swallowed).

---

## 6. The Acquired stage and the wealth prior

The back-cast serves one purpose: estimating what the client's asset base *should* be, to fill the gap between declared products and plausible lifetime accumulation. It runs the same monthly engine from age-of-start to today in `"Potential"` scoring mode, in which the accumulator holds the discounted sum of product balances rather than profit. At the end, `apply_discounting_to_all` is called with a *negative* month count, dividing by `(1+r)^(−n)` — i.e. multiplying by `(1+r)^n` — which cancels the discounting and recovers today's net worth (`simulator.py`, lines 55–59; `model_io.py::apply_discounting_to_all`, lines 599–624, including the naming caveat that only the score is discounted, never the balance fields).

The simulated accumulation is then scaled by `AcquiredFactor = 0.75` — an acknowledgment that real households under-accumulate relative to the model's disciplined saver — and compared with the client's declared assets. Any shortfall, after crediting the estimated value of rental property implied by `RentExisting` income (monthly rent × `RentalPropertyMultiplier`, 350 for Belgium ≈ 3.4% gross yield), is added as a synthetic savings account in the elsewhere list (`model_io.py::check_if_acquired_is_somewhere_and_if_not_add_it`, lines 134–183). Both the Before and After worlds inherit this completed balance sheet, so the prior cancels in the delta to first order; its second-order effects (through margins on the synthetic balance) are one reason `AcquiredFactor` appears in the limitations list.

An analogous check runs before the back-cast for own funds: if declared assets cannot cover the project's own funds, the gap is likewise added as a synthetic savings account (`check_if_own_funds_is_somewhere_and_if_not_add_it`, lines 88–121, with the S8 fix comparing project-level totals rather than per-holder splits).

### 6.1 The After-world transformation

`remove_own_funds_and_add_liability` (`model_io.py`, lines 197–277) drains the own funds from asset products in the fixed order current → savings → investment, primary bank first then elsewhere, and appends the mortgage as a "Primary Credit" liability with the project's payment type, rate, and maturity. `RentFuture` income — future rent from the financed property — is parked on the project during Acquired/Before (so the Before world never sees it) and moved into the live income list only in the After world (`check_if_future_income_there_and_if_so_move_to_project` / `_move_to_income`, lines 123–132, 185–195), where it flows at the 0.75 weight.

---

## 7. Pricing mode: return on equity and bisection

Beyond scoring a proposed rate, the ICM can solve for the highest rate at which the loan still meets a return-on-equity hurdle (`app.py::_run_pricing`, lines 1440–1670). ROE is defined as

```
ROE = (ΔPV − opex) / equity
ΔPV     = After.potential_score − Before.potential_score
opex    = MortgageOperationalExpenseFraction × credit      (default 0.1%)
equity  = MortgageEquityFraction × credit                  (default 1.7%)
```

(`simulator.py::get_return_on_equity`, lines 151–201). The 1.7% equity fraction is derived for Belgian IRB banks — RWA density ~10% × total CET1 requirement ~16.6% including SyRB and CCyB — with 3.7% documented for standardised-approach banks (source note in `parameters.json`; the previous 15% had no empirical basis and made every loan look unprofitable). ΔPV is already a present value, so the ratio is economically coherent.

The Before run is executed once (it does not depend on the mortgage rate); each candidate rate re-runs only the After world. A rate is *feasible* when ROE ≤ the target (default 14%); bisection (`backend/model/model_bisection.py`) tracks the highest feasible and lowest infeasible rate, doubling upward while no infeasible rate is known, halving while no feasible one is, and converging on the midpoint to a precision of 10⁻⁴ within a hard cap of 50 iterations. Decimal arithmetic avoids float-key ambiguity, and rate suggestions are deliberately *not* cent-rounded (fix M7 — rounding 0.003 to 0.00 degenerates sub-1% searches). Four terminal states are distinguished and reported in `pricingMeta.outcome`: `converged`, `max_iterations_reached`, `no_feasible_rate_found`, and `unbounded_above` — the last meaning no infeasible rate was ever found, in which case the runaway doubling probe is *refused* as an answer and the optimal rate is reported null rather than absurd (lines 1547–1580).

Known issue, disclosed: on one specific regression fixture (`input1.json` with current parameters) the pricing loop does not converge within 50 iterations following the Enhancement-06 income-model change; the corresponding test is skipped with the cause named (`tests/test_icm_extended.py`, line ~603). The convergence criterion or initial bracket needs recalibration for that input class. This does not affect scoring mode, which is what the back-test exercises.

---

## 8. Score presentation

The raw accumulators are euros of discounted profit (or net worth). For display they are divided by `ScoreRescaleDivisor` (default 100,000; `model_io.py::calculate_score_rescaled`, `app.py::_get_score_rescale_divisor`). **This divisor is a placeholder by design**: the calibration note in `parameters.json` instructs each institution to set it to the median raw score of its own book so the median client scores 1.0, and `ObservedValuesList` — the empirical raw-score distribution used for percentile bucket labels (`utils.py::CLIENT_POTENTIAL_BUCKETS`, `get_client_potential_label`) — is the development dataset's distribution, to be replaced with the institution's own back-tested distribution before go-live. Neither affects the *ordering* of clients or the sign of any delta; both affect only presentation scale. Recalibration is a scheduled back-test-intake step (session ε in the project plan).

API responses expose both `score` (net worth rescaled, a display convenience) and `clvScore` (the profit accumulator rescaled); the back-test correlates on the latter, and the 2026-07 extraction fix in `backtest_runner.py` (lines 313–328) is explicit that reading the wrong field once produced sign-flipped rationalisations of monotonicity checks — which is why the field contract is now documented at the definition (`model_io.py::OutputResults.set_from`, lines 556–574, fix S9: `potential_score` is bank profit only on Before/After results; on intermediate snapshots it holds net worth and must not be used for ROE).

---

## 9. Multi-currency handling

All simulation arithmetic is in EUR. Non-EUR tax engines convert around the tax computation (section 2.2); profession curve files declare their native currency and are converted to EUR in memory at load (`profession_curve_engine.py`, lines 180–185). Exchange rates come from a middleware with live-ECB-rate fetch and a hardcoded fallback table (vintage-labelled), pre-warmed at startup (`backend/data/currency_middleware.py`; resolution order in `utils.py::convert_currency_amount`). The Belgian pilot is EUR-only end to end; currency handling is exercised by `tests/test_currency_middleware.py` and `tests/test_parameters_round_trip_and_engine_currency.py`.

---

## 10. Determinism, reproducibility, and test surface

The model contains no randomness, no wall-clock dependence beyond `date.today()` (which enters only through age computation), and no environment-dependent numerics; cross-platform byte-identical output is verified (Windows vs Linux: identical suite results and identical 20-client back-test output, mean delta 0.05846, recorded 2026-07-09). The test suite at this document's date: 2,104 passed, 8 skipped, 798 subtests. Golden regression fixtures (`tests/fixtures/output1.json`, `output2.json`) pin end-to-end outputs; the project's working discipline is that any behaviour-changing commit regenerates goldens exactly once with the cause named in the commit message, so the golden history is an auditable log of every intentional output change.

Coverage relevant to a validator: money conservation as a property test over generated clients (section 4.4); tax engines calibrated against external payroll references per country (`tests/tax/`, including `test_tax_engine_validation.py`); counterfactual-rent activation matrix (`test_counterfactual_rent_offset.py`); cross-sell schema and segmentation pinned to the on-disk dataset so a schema drift fails loudly instead of no-opping (`test_cross_sell_calibration.py`, `test_cross_sell_segmentation.py` — the 2026-06 be.json rebuild once silently disabled the entire calibration this way, which is why the reader now supports both schema layouts and is guarded; `simulator_finances_of_person.py`, lines 87–101); merge-exclusion pinning (`test_merge_exclusion_list.py`); scoring-mode whitelist and rescale-divisor plumbing (`test_score_rescale_divisor*.py`); synthetic monotonicity battery in the back-test runner itself (higher income ⇒ higher delta, younger ⇒ higher delta, larger loan ⇒ larger delta, higher rate ⇒ higher delta, all Before scores positive; `backtest_runner.py` mode `validate`).

---

## 11. What the back-test computes

For each historical client in the partner extract, the runner rebuilds the application-time input, runs the three stages, and emits `clv_score_before`, `clv_score_after`, `clv_score_delta`, and the acquired-asset estimate per client (`backtest_runner.py`). The headline statistic is the Pearson correlation between `clv_score_delta` (or `clv_score_before`, for book-level value ranking) and the partner's realized client-value measure over the observation window. Partner-provided per-policy insurance revenue replaces the sector estimates at intake (section 5.3), and `ScoreRescaleDivisor` is recalibrated on the partner's distribution (section 8). The execution procedure (intake validation, dry run, calibration review, correlate mode) is `VALIDATION_RUNBOOK.md`; the pass/fail framing and the honest-reporting commitment (the r > 0.5 target is an objective, not a guarantee; a weaker result triggers segment analysis and iteration and is written up either way) are stated in the commercialization strategy document. Both are policy rather than model theory and are only referenced here.

---

## 12. Known limitations

Everything in this section is known to the model's authors and disclosed here deliberately; a validator should expect to rediscover these and nothing beyond them.

**Validation status.** The model has no empirical validation against realized outcomes yet. That is the point of the back-test; until it completes, every score is a structured hypothesis.

**Deterministic central scenario.** No stochasticity: single life-expectancy point estimate per age/gender, no unemployment/divorce/illness shocks, no mortgage prepayment or refinancing behaviour, no default/credit-loss modelling (the score is a revenue-side CLV; expected loss is the bank's own domain and deliberately out of scope), no early-repayment penalty revenue.

**Belgian observed values reused cross-country.** The consumption curve (C13), the profession list, the cost-to-live floors, the cross-sell priors, and the score distribution are Belgian-calibrated. Ten other country files exist with income-scale-adjusted placeholders explicitly marked UNCALIBRATED in their notes; several countries fall back to the Belgian tax engine as a proxy. The BE-only pilot is unaffected; any non-BE use requires per-country recalibration.

**AcquiredFactor universality.** The 0.75 under-accumulation factor is a single scalar applied to every client regardless of age, income, or profession. Its influence on the *delta* is second-order (section 6) but not zero.

**ScoreRescaleDivisor and ObservedValuesList are placeholders** pending institution calibration (section 8). Ordering-invariant; presentation-only.

**A1 insurance fees are sector central estimates** (€105/€75) pending partner per-policy revenue (section 5.3).

**Salary-domiciliation proxy.** The savings-account attach rate is proxied by the salary-domiciliation rate, not measured directly (section 5.2).

**Cross-sell attach is static and channel-biased.** Attach probabilities are applied as constant revenue weights from month 0 — no attach/churn dynamics over the relationship lifetime, attach is measured at origination only, and the broker-channel sample may over-represent rate-shoppers and first-time buyers relative to a bank's own origination mix (the dataset's own stated limitations).

**Acquired-pass approximations.** Historical income uses flat growth and weight-based net conversion, not historical tax law or curve shapes (section 2.4) — consistent, but an approximation. The consumption model is likewise the deflated current calibration, not historical HBS vintages.

**Curve-mode net/gross approximation.** Today's net/gross ratio is applied across the whole future trajectory instead of monthly progressive-tax netting (section 2.3).

**Dependant modelling.** Dependants are a count with an optional timeline; ages are not tracked. The aspect model (off by default) assumes a configurable dependant age, choosing the conservative in-every-age-window default when unset. The sigmoid model prices dependants only through the linear floor add-on.

**PERPETUAL cash-demand overstatement (P2).** The full revolving balance is demanded monthly (section 4.1) — conservative for the bank, aggressive on the client's simulated liquidity; a minimum-payment-fraction parameter is a named future extension.

**Retirement-age simplification.** A single statutory `AgeOfRetirement` (BE 66) applies to all clients; the legislated move to 67 (2030) and early/late retirement heterogeneity are not modelled.

**Tax-engine scope exclusions.** For Belgium: municipal surcharge (~7% of PIT), werkbonus, BBSZ (section 2.2); residual calibration error after the FND fixes is quantified in `VALIDATION_FINDINGS.md`.

**Two known-issue test skips**, both cause-named in `tests/test_icm_extended.py`: (a) a young-client fixture produces a temporary negative aggregate asset balance at the BeforeAtAge30 snapshot via an Enhancement-06/10 interaction — the acquired top-up grants a larger initial asset base than the mortgage drain expects; root-cause fix tracked separately; (b) the pricing bisection non-convergence on `input1.json` (section 7). Neither affects the scoring path the back-test exercises, and both are disclosed rather than hidden in CI.

**Operational scope.** The service has never been load-tested under concurrent requests (`flask.g` parameter handling is per-request by construction but unverified under parallel load); irrelevant for the batch, single-user pilot, and required work before any hosted multi-user demo. There is no persistence layer; the API is stateless by design at this stage.

---

## 13. File map

For a reviewer navigating the code: orchestration `backend/simulators/simulator.py` and `app.py` (`_run_simulation`, `_run_pricing`); monthly ledger `backend/simulators/simulator_finances_of_person.py`; biography `simulator_life_of_person.py`; income streams `simulator_income.py` with `backend/engines/profession_curve_engine.py` and `backend/engines/tax/`; consumption `simulator_cost_to_live.py`; product mechanics `simulator_product.py`; input transformations and output contracts `backend/model/model_io.py`; parameter objects `backend/model/model_parameters.py`; numeric conventions `backend/model/utils.py`; bisection `backend/model/model_bisection.py`; back-test tooling `backend/data/back-test/`; calibration data `config/parameters.json`, `config/countries/`, `backend/data/hbs_2024/`, `backend/data/profession_curves/`; provenance `docs/PARAMETER_PROVENANCE.md`; audits `docs/ICM_CoL_Sigmoid_Audit.md`, `docs/ICM_Counterfactual_Rent_Audit.md`, `docs/VALIDATION_FINDINGS.md`.
