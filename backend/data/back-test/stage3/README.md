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

