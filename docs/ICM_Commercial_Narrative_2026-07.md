# ICM — Defended Commercial Narrative (2026-07)

**Status:** C10 RESOLVED — this document is the single source for any number
or claim used in outreach or backtest materials. It supersedes every earlier
"negative-delta" narrative (2026-07-02 handover §economics, and any pitch
text derived from it). Companion evidence:
`docs/ICM_Counterfactual_Rent_Audit.md` (item 11) and
`tests/test_counterfactual_rent_offset.py` (20 guard tests).

## 1. The claim we defend

The CLV delta — the bank's discounted lifetime profit on a client After
minus Before a mortgage — prices the true value of a mortgage client, and
its *sign and ordering across clients* are meaningful today. We do NOT yet
defend EUR levels (see §5).

## 2. The superseded story, and why it died

The 2026-07-02 narrative ("mortgages below ~3.5% carry negative CLV deltas;
all 10 sample clients negative") was an artifact of the counterfactual rent
bias (item 11): the Before world lived implicitly rent-free while the After
world paid the full annuity on top of an unchanged, housing-inclusive cost
of living. Do not use that story, or any number generated with
`OwnerOccupiedImputedRentEnabled=false`, in front of a bank.

## 3. The defended story

Run basis: 10-client sample book (`sample_clients.csv`, BE, 2016–2019
originations, 1.60–2.30%), segment inference active (all 10 resolve FTB),
rent correction ON via imputation at the repo's own rent↔value multiplier
350 (≈3.4% Belgian gross yield). Runner: `backtest_runner.py --mode
backtest`, SHIPPED DEFAULT config (post-C13: HBS-2024-calibrated
consumption curve, item-14 flag on). Reproduced 2026-07-06 in a clean
Linux sandbox (suite 2087 passed / 7 skipped, synthetic 5/5). The flag-off
column is the A/B run (`--set OwnerOccupiedImputedRentEnabled=false`).
Δ%-of-Before figures are larger than in the pre-C13 version of this table
because Before-CLV LEVELS deflated when the diagnosed 1.6–2.5× consumption
understatement was corrected — the deltas themselves barely moved.

| Client | Vintage | Rate | Loan | Δ flag-off | Δ corrected | Δ as % of Before-CLV |
|---|---|---|---|---|---|---|
| C001 | 2019-03 | 1.85% | 220k | −0.1375 | **+0.0756** | +30.4% |
| C002 | 2018-11 | 1.95% | 180k | −0.1290 | **+0.0437** | +14.2% |
| C003 | 2019-06 | 2.10% | 195k | −0.1183 | **+0.0996** | +79.0% |
| C004 | 2017-04 | 1.75% | 350k | −0.2356 | **+0.0261** | +2.3% |
| C005 | 2019-09 | 2.25% | 160k | −0.0904 | **+0.0993** | +120.8% |
| C006 | 2016-05 | 1.60% | 140k | −0.1086 | **−0.0207** | −3.9% |
| C007 | 2018-07 | 1.90% | 240k | −0.1501 | **+0.0908** | +25.7% |
| C008 | 2017-02 | 1.80% | 310k | −0.2449 | **+0.0386** | +7.2% |
| C009 | 2019-11 | 2.30% | 145k | −0.0528 | **+0.1233** | +196.8% |
| C010 | 2016-08 | 1.65% | 280k | −0.1804 | **+0.0084** | +0.9% |
| **Aggregate** | | | | **−1.4476** | **+0.5846** | |

Three sentences a quant can attack and we can survive:

1. **Corrected for the housing counterfactual, 2018–19 vintage FTB
   mortgages at 1.85–2.30% price POSITIVE for the bank** — 9 of 10 sample
   clients, robust from 2.7% to 4.8% assumed rent yield (aggregate +0.16 →
   +1.34 across the band post-C13; 6/10→10/10 of clients positive; only
   the yield ≤2.7% corner puts the aggregate near zero, and no defensible
   Belgian rent series sits below that).
2. **The residual negative case is real economics, not bias.** C006 (2016
   vintage, 1.60%, €140k/180m, oldest client, largest deposit book) stays
   negative until ~4.8% yield: the smallest rent offset in the book meets
   the thinnest NIM (rate − 1.0% transfer) and the largest
   repayment-drag-on-deposits. The model distinguishes thin-margin deals
   from value-creating ones — that discrimination IS the product.
3. **Relative CLV uplift is close to monotone in client youth/thinness**:
   +197% of lifetime CLV for the 24-year-old on €2,400/mo (+121% for the
   27-year-old), ~1–2% for the wealthy mid-40s clients. The model
   quantifies why aggressive FTB rate competition is rational — and
   identifies where it is not. (These relatives steepened at the C13
   recalibration because Before-CLV levels deflated; the underlying
   deltas and ordering are unchanged.)

Edge-case probe (9 cases): anomaly profile and all Before-world values are
byte-identical with the correction on vs off — the offset provably touches
the After world only.

## 4. Basis of the headline numbers (state this whenever they are shown)

- Rent source: **imputation** (own funds + credit)/350 — chosen because the
  sample CSV holds no observed rents, and imputation is reproducible from
  loan data alone. Sensitivity across 250/292/350/445 (4.8%→2.7% yield) is
  part of the headline, not a footnote.
- Any pilot uses **rent source 1 instead**: per-client
  `Project.CurrentMonthlyRent` from the bank's application file, with
  `OwnerOccupiedImputedRentEnabled=true`. Source-1 precedence and
  activation matrix are covered by the guard tests; audit doc §4/§7.
- Known limitation to volunteer, not hide: imputation assumes the
  Before-world client rents a dwelling equivalent to the one purchased;
  FTBs often rent smaller, so imputation likely OVERSTATES the offset
  versus observed rents. That is precisely why the pilot feeds observed
  rents. (Audit doc §6 lists all four limitations.)

## 5. What we do NOT claim (and must not, yet)

1. **No EUR levels.** `ScoreRescaleDivisor=100,000` is a placeholder;
   deltas are index points until it is recalibrated on real client rows
   (`--mode divisor`). Sign, ordering, and ratios only.
2. **CLV levels: calibrated but unvalidated — still no level claims.**
   C13 RESOLVED 2026-07-06: the CoL curve is now fitted on Statbel HBS
   2024 cash consumption (`docs/ICM_CoL_Sigmoid_Audit.md` §8), removing
   the previously quantified 1.6–2.5× level inflation. The remaining
   reason not to claim levels is item 1 plus the absence of any
   delta↔realised-revenue correlation — both resolve on partner data.
   The delta claim survived the full recalibration: aggregate moved by
   0.0003 (+0.5848 → +0.5846), the 9/10 sign pattern and client ordering
   are unchanged. Guard: `tests/test_col_sigmoid_calibration_facts.py`
   (now pinning the corrected calibration).
3. **No cross-country claims.** Cross-sell calibration is BE-only; the
   corrected story is a Belgian story.
4. Insurance FeePerYear values remain PROVISIONAL (MLI 105 / Home 75
   EUR/yr) — flag if challenged on cross-sell revenue composition.
5. Transfer pricing is deposit-funded by design (NIM = rate − 1.0%;
   deposits earn 2.75% − rate). A bank pilot reruns with the bank's own
   transfer curve — this is a configuration, not a rebuild.

## 6. One-paragraph outreach language (replaces all prior)

> ICM simulates a client's full financial life month-by-month and prices a
> mortgage by the change in the bank's discounted lifetime profit. On a
> representative 2016–2019 Belgian FTB book it shows low-rate vintages
> creating positive lifetime value for 9 of 10 clients once the client's
> avoided rent is counted — and it isolates the deals where thin margins
> genuinely destroy value. The strongest value creation sits exactly where
> rate competition is fiercest: young, early-balance-sheet buyers. The
> consumption engine is calibrated on Statbel HBS 2024, and the client
> ranking survived that full recalibration unchanged. We are seeking one
> bank partner to validate the ranking against realised client-level
> revenue.

## 7. Materials alignment checklist (open)

- [ ] `ICM_DataPartner_OutreachStrategy.pdf` — replace negative-delta
      framing with §6 language.
- [ ] `ICM_BackTest_DataSpec` (docx/pdf) — add `CurrentMonthlyRent` to the
      requested per-client fields (bank application data).
- [ ] `icm_docs.html` / README limitations sections — reference this doc
      and the audit doc; retire the superseded economics note.
- [ ] Decide item 14 (flag default) AFTER C13: flipping the default changes
      all After goldens and should be one cause-named regeneration, ideally
      bundled with any C13 recalibration.
