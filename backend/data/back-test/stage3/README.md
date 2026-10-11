# Stage 3 contract validation (B1)

Run from repository root with Python; the validator uses the standard library.

```powershell
python backend/data/back-test/stage3/validate.py --schema features --file tests/fixtures/stage3/features.valid.json --assumptions tests/fixtures/stage3/assumptions.synthetic.json
python backend/data/back-test/stage3/validate.py --schema outcomes --file tests/fixtures/stage3/outcomes.valid.json
python backend/data/back-test/stage3/validate.py --schema report --file tests/fixtures/stage3/report.synthetic.json
python backend/data/back-test/stage3/validate.py --schema assumptions --file config/stage3/assumptions.json
```

The first three accept contract shape; the last intentionally exits 2 because
required bank configuration is empty. Invalid feature examples in
`tests/fixtures/stage3/features.*.json` also exit 2. `features.valid.json` contains
one sole borrower and both members of a joint loan, with separate sole/shared
accounts and unequal household expenditure shares. All fixture values are
invented, labelled SYNTHETIC, and are not economic recommendations/defaults.
`report.synthetic.json` demonstrates required fields with failed gates; it is
not an executed study. Outcomes contain exactly 60 months, including negative
fees at month 60. No real partner data is required or read.

Canonical transport for B1 is UTF-8 JSON with literal typed numbers, not numeric
strings or CSV coercion. Nested product/debt arrays avoid ambiguous flattened
joint ownership. Every field/type/unit/allowed value/source is defined in
`config/stage3/*_schema.json`; all declared object fields are required and extra
fields are forbidden. Explicit nullable fields are documented. JSON duplicate
keys, nonfinite values, blanks, invalid dates and wrong types are errors.
One strict parser/walker is shared by features, outcomes, configuration and report.
Lender investments use `ftp_key: not_applicable` and may contribute fees, not
deposit FTP. External assets/debts use `household_only`. Institution IDs must
agree with the explicit lender/external ownership label.

A bank adapter must be versioned, explicitly mapped and frozen before supplying
this canonical format. The verdict's future CSV intake files are adapter/source
interfaces, not permission for the permissive legacy CSV runner to score Stage 3.
The original runner remains untouched in B1. Validation never imputes, allocates,
filters, emits records or calls the simulator. Invalid files fail as a whole with
a code and structural path; errors do not echo supplied values. The exclusion
register distinguishes origin reasons from run gates. B8 will count origin
exclusions; B2/B5/B6 will check cross-record shares, complete-cohort joins and
connected groups. The validator does not certify source truth or empirical readiness.

The authoritative study and ledger definitions are in
`config/stage3/PROTOCOL.md`, `protocol.json`, `eligibility.json` and `ledger.json`.
# B2 observed state boundary

Use `stage3.observed_state.load_observed_states(features_path, assumptions_path)`
with `backend/data/back-test` on the Python import path, or call
`prepare_observed_states(features, assumptions)` with the two canonical documents.
Both validate the complete B1 contracts before returning immutable personal After
opening states. They do not call the legacy Input/Acquired pipeline or run a score.
B3 supplies the income/household timeline and consumes these opening products;
B4 supplies contractual accrual; B5 supplies the 60-month revenue ledger.

Every financial total is multiplied by its explicit share exactly once. Account
holders are independent of mortgage borrowers; unequal recorded shares are kept.
Totals/contract metadata for repeated same-origin holdings must agree. Complete
owner sets sum to one; partial sets cannot over-allocate, and a co-owner present
at that origin cannot omit a shared item from their complete inventory. Missing
or excluded co-owners are never created. Decimal allocation preserves fractional
cents; no display rounding is applied. Normalized states are rejected as canonical
input, and repeated preparation of the source is deterministic and nonmutating.

Own funds are debited from positive personal observed balances only. Default
`funding_order='lender_first'` uses current, savings, then investment, then external
accounts; `external_first` reverses institution priority. Within a type, institution
and account ID give a stable order. No negative account or new mortgage funds the
own-funds contribution. A shortfall raises `E_OWN_FUNDS_INSUFFICIENT` without a
survivor subset or invented savings. `E_SHARES` identifies allocation conflicts.
B8 must count these origin-only reasons when it implements intake.

All products retain institution, ownership, holding status, rates and mappings.
External products retain personal balances and scheduled payments; the product's
`lender_revenue(personal_contribution_eur)` returns zero for external/verified-absent
products and preserves signed already-personal lender contributions. It performs
no accrual or second allocation. The existing simulator likewise excludes external
products only from lender margin/fees, retaining their household cash/wealth effects.

`state.diagnostics(config)` allocates capital and proportional costs using personal
mortgage principal. `config/stage3/diagnostics.json` deliberately has empty required
fractions and source; requesting diagnostics with it fails `C_CONFIG`. These are
optional allocation diagnostics, not validated capital, pricing, profit or ranking
inputs. No bank parameter values have been selected.

# B3 finite household path

Call `stage3.household_path.load_household_paths(features_path, assumptions_path,
path_config_path)` or `build_household_paths(features, assumptions, path_config)`.
All three documents are required. A runnable fabricated example uses
`tests/fixtures/stage3/features.valid.json`, `path_assumptions.synthetic.json`
and `path_config.synthetic.json`. `config/stage3/path_config.json` deliberately
contains empty empirical snapshot slots; it fails `C_CONFIG`. No automatic load
of legacy parameters, curve-name aliases, tax code or the current date occurs.

Each B2 observed state now carries its immutable `OriginationContext` (origin
and birth date). The opening snapshot is after the B2 own-funds debit and
mortgage setup, with no recurring salary, expenditure or payment. Exactly 60
periods follow: `(origin + m-1 months, origin + m months]`, with each anniversary
calculated from the original date and clamped to month end. Independent and
interleaved calls share no mutable clock or household cache. Legacy callers
keep their existing clock and the golden reference date `2026-07-11`.

There is one aggregated personal net receipt per period. Annual regular pay is
divided by 12; separately observed annual net extras are spread evenly across
12 months. Monthly regular pay is already monthly. Work fraction is descriptive
and is never multiplied into observed pay again. Concurrent salaries must have
been aggregated before canonical intake. Gross, pension, benefits and
`OtherIncome` inputs are rejected. No gross-to-net conversion or tax allowance
is calculated. The first receipt uses the observed origin salary. Later receipts
apply the frozen piecewise-linear shape ratio at the period start versus origin,
using ACT/ACT birthday age. This is an **assumed net-income scenario**, not a wage
or tax forecast and not a repair of the legacy tax or pension engines.

The path snapshot binds each stable `profession_id` via the assumptions mapping
to an exact `curve_id`. Display labels and unknown IDs never select a fallback.
Each curve must have positive values, strictly increasing ages and coverage of
the entire horizon. Source dates remain explicit in the assumptions and returned
path. `source.sha256` for each profession mapping must equal the SHA-256 of that
curve's `anchor_points`; the CoL source hash must equal the hash of its exact
`parameters` object. Hash UTF-8 JSON with sorted keys, compact `(',', ':')`
separators and no NaN (`snapshot_hash`). Preserve source numbers and units in
the source reference. These consumed snapshot hashes are part of, not a
replacement for, the complete B6 dependency freeze. The entire path snapshot
and assumptions hashes are retained on each returned path.

Household snapshots sharing an ID and origin must agree on income, composition,
rent, owner costs and source date. Personal dependant counts equal the observed
household count at origin. Expenditure shares cannot over-allocate; a household
whose adults are all represented sums to one. A partial household keeps only its
observed share; absent adults' records, earnings or shares are never fabricated.
Represented salaries cannot exceed the observed household total. All dependant
event lists, past or future, and all actual outcome/event fields are rejected
by closed intake. Composition is held at its origin value. Working ages 25-59,
no planned retirement in 60 months, and existing fixed amortising obligations
remain enforced; variable/revolving debt, BTL, refinancing and movers fail intake.

The explicit B3 budget scenario holds the **observed total household income**
constant for these 60 months. It does not invent a wage path for unrepresented
adults or change the household budget when a co-borrower is excluded. This is a
disclosed scenario limitation; personal salary receipts may follow their frozen
profession shapes. The bounded-exponential equation and six coefficient values
are supplied as a frozen snapshot. No values are selected by this implementation.
The new synthetic fixture copies the six existing BE coefficients unchanged.
The existing base floor applies once per household; the existing additional-person
floor coefficient applies to each additional adult/dependant. That composition
rule is explicit in the snapshot, not a new empirical calibration. The floor
starts at the origin level in period 1 and grows at its declared rate thereafter.

For each household/origin/period, compute the budget once, subtract observed rent
once, add observed owner costs once, and multiply the result by each explicit
expenditure share. Housing cash amounts stay at their observed monthly level;
mortgage service is separate. Rent greater than the entire origin modelled budget
fails `E_HOUSEHOLD`; it is not silently clipped. Negative scheduled surplus remains
in the path. None of these checks uses future performance or income.

Each accepted mortgage and existing debt supplies its personal scheduled payment
and term from B2. Each instruction is emitted once on its due date, at most through
the declared term. Origin-aligned schedules retain the original origin day after
February; other schedules anchor on the supplied first date, including a delayed
first payment. Dates at/before origin fail intake. B4 must use these instructions
and the original rate/convention to accrue each contract, cap its final payment
at remaining principal plus interest, and fund the cash account. Consequently
`scheduled_surplus_eur` is income minus personal budget minus **contractual payment
instructions**; it is not an accrued account balance, realised payment ledger,
revenue score or profit. B5 adds lender components/fees separately. No B3 output
is labelled an After_60m revenue score.

# B4 contract accrual

`contract_accrual.build_contract_paths(features, assumptions, path_config,
accrual_config)` consumes the validated B2/B3 path, returning immutable monthly
personal opening/closing balances, deposit/overdraft/loan states, interest,
FTP exposure, payments and cash transfers. `load_contract_paths` accepts the
same four documents as file paths. It has no outcome argument and computes no
After score; the nominal lender-only revenue/fee accumulator remains B5.

`config/stage3/accrual_config.json` deliberately has four empty required slots.
The bank must declare `asset_rate_convention`, `ftp_rate_convention` and
`overdraft_rate_convention` (`nominal_divided_by_12` or `effective_annual`) and
the supported `cash_routing` policy `lender_current_then_stable_id`. These
conventions must be frozen with the existing assumptions. Monetary rates come
only from observed contracts and required assumptions, never legacy parameters.

The monthly convention uses opening exposure, then period-end cash settlement.
An account that crosses zero accrues in exactly one state that period. The
deterministic path capitalizes interest before a delayed first payment and
uses the recorded payment thereafter, capped by what is owed; at contractual
maturity the final payment settles remaining principal plus interest. Origin
contracts whose payments would require a terminal balloon fail `E_REPAYMENT`;
only the accumulated half-cent instalment-rounding bound is allowed as a final
adjustment. The check uses only opening principal, rate, payment, term and dates.
No prepayment/default forecast or outcome-dependent exclusion is introduced.

Cash goes to the first held, open lender current account in stable account-ID
order. Positive current/savings/investment holdings fund deficits in stable
lender/type/ID order before that current account overdraws. Missing settlement
accounts fail `C_CONFIG`; they are never fabricated. Negative paths remain.
External overdrafts fail `E_OBLIGATION_TYPE` because their overdraft terms are
not in the canonical contract. Same-kind accounts retain distinct IDs/rates;
cross-kind duplicate IDs fail `C_DUPLICATE_ID`. Verified absence stays absent.

The canonical B1/B3 path does not yet carry insurance holdings or resolved
future attach schedules. B4 does not infer them or reuse legacy priors there.
The shared lifecycle insurance engine now uses actual initial credit maturity
and exactly fee periods 1..N, including observed-policy fee weight 1. B5 must
connect explicitly sourced insurance terms/fees to its revenue contract if
insurance is included; the current B4 cash path must not be labelled a complete
lender revenue score.

# B5 matching forecast and actual revenue

`revenue.build_after_60m(features, assumptions, path_config, accrual_config,
existing_debt_fee_config=...)` builds the new **After_60m** contract. The four
positional inputs are the validated B1/B3/B4 documents. No actual events or
outcome argument can enter this path. Each result has `score_name`, `data_kind`,
`ledger_version`, identities, `origination_net_fees_eur`, 60 `months`, four
`components` and `total_eur`. Each forecast month also exposes its product-level
components. Monetary amounts remain Decimal EUR with no display rounding.

The score is **raw nominal undiscounted EUR, lender-only**, at the accepted
contract rate, for periods 1–60 plus the index mortgage origin fee once. Mortgage
and other lending earn opening-exposure client interest minus funding FTP;
deposits earn deployment FTP minus depositor interest. An opening overdraft is
other lending, not negative deposit margin. Investment wealth growth, loan
principal, payments, transfers, closing wealth, capital, losses, tax and operating
costs do not enter revenue. External products keep their cash effects but every
lender revenue component is zero. Negative scores remain in the cohort.

Full-contract net fees in the required B1 schedules are shared once, separately
from already-personal interest/FTP. Only the index mortgage is newly originated:
existing accounts and debts do not receive a new origin fee. Monthly fees apply
to held active products, including a held zero current balance, through the
final interest-bearing loan period or asset expiry period. Existing lender debt
has no fee field in B1, so B5 requires a sourced obligation-ID-to-B1-fee-schedule
mapping in `existing_debt_fee_config`; `config/stage3/existing_debt_fees.json`
ships empty and fails `C_CONFIG` when needed. Explicit verified zero fees must
be bank-supplied; there is no implicit zero, legacy value or broker prior. External
debts need no lender fee mapping. The net fee/commission field is not a retail
cash-charge field; B5 does not invent a corresponding household cash debit.

**Insurance fees and commissions are excluded from both forecast and actual.**
Canonical inputs lack sourced insurance holdings/terms/fee policies. Ledger
version **1.1** and every B5 output state this restriction. The bank must strip
insurance before monthly aggregation, and source controls reject insurance
products. The target is therefore lender relationship net revenue **excluding
insurance**, not a claim about the complete insurance-inclusive relationship.
No future product acquisition or event probabilities are manufactured.

`revenue.build_realised_60m(features, outcomes, assumptions, revenue_config,
source_controls)` accepts the already-fixed eligible canonical cohort and the
B1 monthly outcome schema. It validates the entire outcome file, requires an
exact identity/group/origin/horizon match to every eligible relationship, and
returns a complete tuple only after reconciliation. No filtering, partial
iterator, event censoring, month filling or automatic closure inference occurs.
The 60 explicit records remain required after default, prepayment or transfer.
After a complete documented relationship closure, explicit zero rows require
closure evidence and zero components. Later observed fee reversals remain signed
observed rows even after closure. Mortgage payoff never ends deposit follow-up.

`config/stage3/revenue_config.json` contains empty required bank slots: ledger
version 1.1, actual FTP mapping version, allocation version, absolute EUR source
reconciliation tolerance and approval/source reference. Empty slots fail clearly.
Tolerance is only a reconciliation gate; it never rounds scores. Actual FTP is
already in the bank's net component amounts. It is checked against the B1
role-specific `actual_ledger_code`, never recalculated at forecast scenario rates.

The mandatory `revenue_controls_schema.json` sidecar contains stable unique bank
source posting IDs, products/institutions, recognition dates, signed total EUR,
FTP codes, booking kind and complete actual holder allocations. All source holder
shares sum to one, including holders outside this eligible cohort. The adapter
allocates each source amount once to independently verify each already-personal
B1 component and origin fee; it never divides the B1 outcome again. Monthly
recognition follows the same clamped calendar intervals as the forecast. Controls
cannot introduce principal or insurance. A consolidated index-mortgage origin
fee has one source entry; its later signed negative reversals are recognised once
in their actual month. A reversal can reference a bank-evidenced fee before the
window without importing that old charge into the target.

Controls and outcomes must agree on source hash and all mapping/version metadata.
These checks cannot attest bank source authenticity or completeness; bank approval
and complete product coverage remain pre-run prerequisites. B6 owns source seals,
frozen cohort access and split/fit enforcement. B7/B8 own aggregate evaluation and
report generation; they must carry `insurance_policy`, ledger version and the
restricted population/target labels from B5. No row-level exports are generated.

Term deposits now fail before own-funds drainage with **E_TERM_DEPOSIT**, based
only on origin product type. The exception carries `exclusion_counts`, counting
each affected origin record once even with multiple such accounts. The ordered
eligibility register includes its source and reason for B8's complete exclusion
report. Supporting locked principal/availability remains deferred.

**Legacy `potential_score` / lifetime CLV remains an unchanged discounted
lifetime diagnostic. It is not After_60m or a Stage 3 ranking input.** No lifetime
goldens or parameter values are replaced. Independent B5 arithmetic lives in
`tests/stage3/test_revenue.py` and `tests/fixtures/stage3/after_60m.golden.json`.
The scheduled forecast remains an unvalidated scenario, with no profit, pricing,
lifetime or empirical performance claim.

