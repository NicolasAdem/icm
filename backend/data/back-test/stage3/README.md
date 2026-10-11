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
