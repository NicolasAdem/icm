# ICM — ε-zero: Pilot-Kit Dress Rehearsal — Findings (2026-07-11)

**What this was:** the missing 5% of the pilot execution kit — a full run of
the ε pipeline against a real partner-shaped file (the Hypotheekwinkel beta
export, 8,674 rows / 28 Dutch-named columns), in the Linux sandbox, suite
verified at baseline 2,104 / 8 / 798 before AND after. No code changed, no
goldens touched, `regenerate_golden.py` never ran.

**Verdict: the pilot kit is now 100%.** Every stage ran and behaved:
mapping → `intake_validator` (BLOCKED, correctly) → gap resolution →
`intake_validator` (SCOREABLE) → `make_pilot_params` → 20-row dry run
(20/20) → full run (4,146/4,146, 0 errors, 187 s) → `calibration_review`.

---

## Findings (in the order a real pilot will hit them)

**1. "Closed mortgage deals" is ambiguous — pin the deal filter in writing.**
One file, three defensible counts: 5,842 rows with a deed date (Aktedatum),
4,147 after filtering to first-lien mortgages (`Type == HL`; the file also
contains second tranches HL2/HL3, consumer loans LOA, refinancings HF), and
the May integration memo's 3,930 (an additional, undocumented filter; ~217
gap unexplained). ε pinned: **Aktedatum present AND Type == HL**. Action for
any real pilot: the E/W resolution call defines "one row = one first-lien
origination" explicitly, and the DataSpec conversation states the filter.

**2. The field gap is exactly what the DataSpec predicted — broker data
cannot run the back-test; bank application-file data can.**

| DataSpec field | In broker export? | Notes |
|---|---|---|
| origination date | YES (Aktedatum) | |
| loan amount / rate / term | YES | Kredietbedrag / Rentevoet / Looptijd |
| LTV | YES (Quotiteit) | |
| borrower segment | YES (NBB) | maps cleanly to FTB/OTHER/BTL; "Buiten circulaire" → empty |
| loan purpose / property / EPC | YES | bonus fields, not required |
| **date_of_birth** | **NO** | E2 hard blocker on 4,147/4,147 rows |
| **gross income / income type / profession** | **NO** | accuracy-critical |
| current monthly rent | NO | W3 → imputation fallback engaged, as designed |
| own funds (cash contributed) | DERIVABLE ONLY | see finding 3 |
| balances | NO | runner defaults apply |
| **realised revenue (dependent variable)** | **NO** | W6: correlate-mode 0% ready |

This is the strongest possible confirmation of the outreach ask: every
missing field lives in a bank's mortgage application file + revenue systems.

**3. `own_funds` semantics: cash contributed, not total equity.** Deriving
own funds from LTV (value − credit) triggered W7 on 864 low-LTV deals — the
validator correctly caught that the derivation overstates the DataSpec's
meaning. In a pilot: request the field directly; if derived, cap and note.

**4. Real dirty data was caught pre-run.** One row (HW01993) had
`Looptijd = 0` → E4. Exactly the class of row that would have produced a
mid-run crash or a silent nonsense score without the validator gate.

**5. Throughput: ~22 clients/second.** 4,146 clients in 187 s, single
process, sandbox hardware. A 200–500-row pilot extract is a 10–25 second
full run. Compute will never be the bottleneck; partner compliance is.

**6. Pipeline behaviours confirmed under partner-shaped load:** segment
inference and stamping, aggregate-profession synthesis (32/11/11
constituents), imputed-rent fallback activation, scored-CSV handoff with the
`realised_revenue_5yr` column ready for the partner to fill, and
calibration_review flagging the standing review items (DiscountRatePerYear,
income growth set, IncomeRetirementFraction, etc. — known, unchanged).

## What ε-zero does NOT show — read this twice

The score distribution of the full run (mean delta +0.279, 89.2% positive)
is **not a finding and must never be quoted**. Dates of birth, incomes,
professions, genders, dependants and balances were deterministic
SYNTHETIC-FILL values (seeded, documented in the mapping script) inserted
solely to exercise the plumbing. The only legitimate observation is
negative: the pipeline introduced no distortion gross enough to invert the
sample-book shape. Vintage is also 2024–2026, outside the 2016–2019
back-test window. Claim discipline unchanged: the first real number remains
the Pearson r from partner data.

## Artifacts (this session)

- `ezero_map_hypotheekwinkel.py` — reusable mapper, `--real-only` /
  `--synth-fill` modes, deal filter and caveats documented in the docstring.
  Destination: `backend/data/back-test/hypotheekwinkel/` (local-only folder,
  excluded from every partner cut).
- `ezero_validator_pass1.json` — the honest gap report (BLOCKED: E2 ×4,147,
  E4 ×1, W7 ×864, W1/W3/W6).
- `ezero_validator_pass2.json` — SCOREABLE, 0 errors, W3+W6 only.
- `ezero_dryrun20_report.{json,csv}` — the 20-client dry run.
- `ezero_full_report.json` — full-run report (synthetic-fill; see above).
- `ezero_calibration_review.json` — standing review items, no new flags.
- `ezero_pilot_params.json` — pilot config (OwnerOccupiedImputedRentEnabled
  = true), regenerable via `make_pilot_params.py`.

## Status after ε-zero

| Layer | Before | After |
|---|---|---|
| Pilot execution kit | 95% | **100%** — dress rehearsal complete |
| Engine & code | 100% | 100% (untouched; suite at baseline before/after) |
| ε (real back-test) | waiting on data | unchanged — triggered by a partner CSV |

Remaining pre-ε items are all non-code: send the δ batch (yours, tomorrow),
Jan's review, the 10-minute frontend walkthrough.
