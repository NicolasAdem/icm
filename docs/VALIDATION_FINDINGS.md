# VALIDATION_FINDINGS — ICM Tax Engines BE / NL / DE / FR / LU (2025)

## RESOLUTION LOG — 2026-06-12 (Calibration release)

**FND-BE-1/2/3, FND-NL-1/2/3/4, FND-FR-1, FND-LU-1/2/3: RESOLVED.**
All four engines fixed in one coordinated release; every previously breaching
case now matches the scope-matched statutory derivation **to the cent** (28/28
calibration points across BE/NL/FR/LU, employee and SE).  All corresponding
xfail markers removed from `test_tax_engine_validation.py`.  Per-finding fix
details live in each engine's "Calibration release" changelog entry.

**Consequences requiring maintainer action:**
1. **BE golden regeneration** — for the golden client (EUR 2,150/mo gross
   employee) the fix RAISES net by EUR +13.07/month (+156.84/yr): at this
   income the 2025 bracket/allowance indexation outweighs the
   credit-mechanism tightening (measured, old engine vs new).  Every Belgian
   simulation trajectory therefore shifts modestly UPWARD.  Run
   `python icm/regenerate_golden.py`, review the printed diff
   (Before-trajectory wealth levels should RISE moderately at every
   checkpoint; trajectory *shape* — accumulation while working, drawdown
   after retirement, no ruin — must be unchanged; the shape tests in
   test_icm_regression.py enforce exactly this and are regeneration-proof),
   then commit output1/output2.
2. **Country unit suites** — `test_tax_engine_be/nl/lu/fr.py` encode expected
   values computed with the OLD (incorrect) parameters and will fail until
   reconciled with the statute-correct engines.
3. **Still open: FND-DE-1/2/3** — Germany passes all six points within
   tolerance, but its SV rates are stale (KV 8.15 % vs 8.55 %, PV 1.7 % vs
   1.8 %) and the Übergangsbereich is unmodelled; the two errors cancel at
   EUR 1,800/mo, so they MUST be fixed together (plus SolZ-Freigrenze 19,950).

---

Independent calibration run 2026-06-11. Engine = `compute_net_monthly(g, type, 1.0)`.
Reference = external published value (DE €1,800–5,000) or scope-matched statutory
derivation from officially verified 2025 parameters (everything else — see
PARAMETER_PROVENANCE.md). Tolerance per case: max(±2 % of reference, ±€40).

**No engine was modified.** Breaching cases are encoded as
`xfail(strict=True, reason="FND-…")` in `test_tax_engine_validation.py`, so the
suite is green today and will *fail loudly the moment an engine is fixed*,
forcing the marker — and for BE the golden-fixture regeneration — to be
revisited deliberately. Engine fixes, especially BE (input1/output1 goldens are
Belgian), are the maintainer's call.

---

## Belgium — EmployeeSalary (income year 2025) — 4 of 6 points BREACH

| gross €/mo | engine net | reference net | Δ € | Δ % | verdict |
|---:|---:|---:|---:|---:|---|
| 1,800 | 1,502.58 | 1,518.20 | −15.62 | −1.03 % | pass |
| 2,500 | 1,965.35 | 1,932.78 | +32.57 | +1.69 % | pass |
| 3,500 | 2,559.95 | 2,446.90 | **+113.05** | +4.62 % | **breach** |
| 5,000 | 3,308.41 | 3,164.08 | **+144.33** | +4.56 % | **breach** |
| 8,000 | 4,663.45 | 4,483.07 | **+180.38** | +4.02 % | **breach** |
| 15,000 | 7,706.00 | 7,525.62 | **+180.38** | +2.40 % | **breach** |

Root causes (the Δ decomposes almost exactly):

- **FND-BE-1 (mechanism, dominant).** The belastingvrije som is applied as a
  *deduction from the taxable base*, but since AJ 2017 it is a *tax reduction
  computed at the bottom bracket rate(s)* — for a standard allowance entirely
  inside bracket 1, a flat credit of 25 % × allowance. Deducting it from the
  base instead saves tax at the taxpayer's *marginal* rate, so the engine
  understates tax by (marginal − 25 %) × allowance: up to 25 % × 10,910 =
  **€2,727.50/yr = €227/mo** for a 50 %-bracket earner. This is the same class
  of error as the RU incident: a plausible-looking premise that is not the law.
- **FND-BE-2 (vintage).** Brackets and allowance are income-2024 values
  (15,820/27,920/48,320; 10,160) labelled 2025; income-2025 values are
  16,310/28,790/49,840 and 10,910. Direction: overstates tax, partially
  masking FND-BE-1 (net observed +180 instead of +227 at the top).
- **FND-BE-3 (minor).** Forfait cap 5,940 matches neither income-2024 (5,750)
  nor income-2025 (5,930).
- **Scope (not a test failure, but material for ICM realism):** no municipal
  surcharge (≈7 % avg of PIT → real net ≈ €40–130/mo *lower* at mid/high
  incomes), no werkbonus + fiscal werkbonus (real net at €1,800–2,500/mo is
  substantially *higher* than both engine and reference), BBSZ ignored.

## Netherlands — 4 of 6 employee + 3 of 4 SE points BREACH

EmployeeSalary:

| gross €/mo | engine | reference | Δ € | Δ % | verdict |
|---:|---:|---:|---:|---:|---|
| 1,800 | 1,735.31 | 1,728.58 | +6.73 | +0.39 % | pass |
| 2,500 | 2,250.31 | 2,293.73 | −43.42 | −1.89 % | pass (≤2 %) |
| 3,500 | 2,821.44 | 2,889.81 | **−68.37** | −2.37 % | **breach** |
| 5,000 | 3,398.42 | 3,642.73 | **−244.31** | −6.71 % | **breach** |
| 8,000 | 4,641.18 | 5,042.06 | **−400.88** | −7.95 % | **breach** |
| 15,000 | 8,013.23 | 8,397.63 | **−384.40** | −4.58 % | **breach** |

SelfEmployedIncome:

| profit €/mo | engine | reference | Δ € | Δ % | verdict |
|---:|---:|---:|---:|---:|---|
| 2,500 | 2,363.34 | 2,311.49 | **+51.85** | +2.24 % | **breach** |
| 3,500 | 3,005.57 | 2,992.51 | +13.06 | +0.44 % | pass |
| 5,000 | 3,714.45 | 3,832.60 | **−118.15** | −3.08 % | **breach** |
| 8,000 | 5,052.72 | 5,379.23 | **−326.51** | −6.07 % | **breach** |

- **FND-NL-1 (dominant ≥ €5,000/mo).** The 2025 Box 1 middle bracket is
  missing: income between €38,441 and €76,817 is taxed at 49.50 % instead of
  **37.48 %** (12.02 pp on up to €38,376/yr ≈ €4,613/yr ≈ €384/mo max).
- **FND-NL-2.** AHK phase-out uses 2024 parameters (start 24,813 @ 6.095 %)
  instead of 2025 (**28,406 @ 6.337 %**, nil at 76,817).
- **FND-NL-3.** Arbeidskorting uses the 2024 schedule (max 5,401) instead of
  2025 (**max 5,599**, knees 12,169/26,288/43,071, rates 8.053/30.030/2.258 %).
- **FND-NL-4 (SE only).** ZVW: 5.32 % on *gross* capped 71,628 instead of
  **5.26 % on belastbare winst capped 75,864**. The wrong (gross) base
  overstates ZVW; at €2,500/mo this flips the sign of the total delta.

## Germany — EmployeeSalary — ALL 6 points PASS (with caveats)

| gross €/mo | engine | reference | Δ € | Δ % | verdict |
|---:|---:|---:|---:|---:|---|
| 1,800 | 1,375.48 | 1,378.95 (published) | −3.47 | −0.25 % | pass¹ |
| 2,500 | 1,795.92 | 1,777.42 (published) | +18.50 | +1.04 % | pass |
| 3,500 | 2,370.33 | 2,345.09 (published) | +25.24 | +1.08 % | pass |
| 5,000 | 3,177.08 | 3,144.92 (published) | +32.16 | +1.02 % | pass |
| 8,000 | 4,711.57 | 4,704.48 (derived) | +7.09 | +0.15 % | pass |
| 15,000 | 8,545.96 | 8,520.33 (derived) | +25.63 | +0.30 % | pass |

- **FND-DE-1 (systematic, inside tolerance).** SV employee rates are stale:
  KV should be **8.55 %** (avg. Zusatzbeitrag 2025 = 2.5 %, engine uses 1.7 %)
  and PV **1.8 %** (engine 1.7 %) → engine understates SV by 0.5 % of gross
  (≈ €12–28/mo below the BBG), which is most of the observed +1 % surplus.
  SolZ-Freigrenze should be €19,950 (engine 18,130) — no effect at these points.
- **FND-DE-2 (masked error).** €1,800/mo is inside the Übergangsbereich
  (midijob, ≤ €2,000/mo): the published reference includes reduced employee SV,
  which the engine doesn't model. The engine passes there only because its
  too-low SV rates offset the missing relief. Fixing FND-DE-1 alone would
  *break* this point — fix both together or neither.
- **FND-DE-3 (not tested).** SE rates also stale (KV 17.1 %, PV 3.6 %); SE
  excluded from calibration (statutory min/max assessment bases not modelled).

## France — EmployeeSalary — 5 of 6 PASS, 1 knife-edge BREACH

| gross €/mo | engine | reference | Δ € | Δ % | verdict |
|---:|---:|---:|---:|---:|---|
| 1,800 | 1,381.86 | 1,422.36 | **−40.50** | −2.85 % | **breach (by €0.50)** |
| 2,500 | 1,878.26 | 1,908.35 | −30.09 | −1.58 % | pass |
| 3,500 | 2,561.58 | 2,561.58 | 0.00 | 0.00 % | pass (exact) |
| 5,000 | 3,424.65 | 3,424.65 | 0.00 | 0.00 % | pass (exact) |
| 8,000 | 5,158.17 | 5,158.17 | 0.00 | 0.00 % | pass (exact) |
| 15,000 | 8,726.62 | 8,726.62 | 0.00 | 0.00 % | pass (exact) |

- **FND-FR-1.** The décote (art. 197 I-4-a CGI; BOFiP BOI-IR-LIQ-20-20-30) is
  not modelled: when barème IR < €1,965 (single), IR is reduced by
  889 − 45.25 % × IR. At €1,800/mo this zeroes the real IR (engine charges
  €486/yr). Affects roughly the €1,400–2,800/mo band; everywhere above, the FR
  engine's parameters are **exactly right** — the cent-exact agreement at four
  points is strong evidence the engine and reference share correct statute.

## Luxembourg — EmployeeSalary (class 1) — 4 of 6 points BREACH

| gross €/mo | engine | reference | Δ € | Δ % | verdict |
|---:|---:|---:|---:|---:|---|
| 2,700 | 2,220.09 | 2,225.54 | −5.45 | −0.24 % | pass |
| 3,500 | 2,788.25 | 2,781.32 | +6.93 | +0.25 % | pass |
| 5,000 | 3,765.06 | 3,674.43 | **+90.63** | +2.47 % | **breach** |
| 6,500 | 4,625.93 | 4,442.47 | **+183.46** | +4.13 % | **breach** |
| 8,000 | 5,407.49 | 5,207.70 | **+199.79** | +3.84 % | **breach** |
| 15,000 | 9,121.45 | 8,774.73 | **+346.72** | +3.95 % | **breach** |

- **FND-LU-1 (tariff vintage).** Engine carries the pre-2024 barème (0 % band
  €11,265, 3,816-wide upper bands, 38 % only from €66,597). The official 2025
  ACD tariff has a 0 % band to **€13,230** but much *narrower* progression
  bands (2,295 wide), reaching 38 % already at €51,795 and 39 % at €54,090 —
  net effect: the engine **undertaxes** upper-middle incomes.
- **FND-LU-2 (deduction model).** The 25 %/floor 540/cap 2,970 professional
  deduction has no statutory basis we could locate; the LU standard is flat
  forfaits **€540 (frais d'obtention) + €480 (dépenses spéciales)**. The engine
  over-deducts by up to €1,950/yr.
- **FND-LU-3 (top incomes).** Solidarity surcharge is 9 %, not 7 %, for class-1
  taxable income above €150,000 (relevant at the €15,000/mo point).
- Reference bias note: the dependency-insurance abattement (¼ SSM/mo) is
  omitted from the reference → reference net is ≈ €9/mo *low*; this shrinks,
  not inflates, the reported deltas.

---

## Recommended sequencing (maintainer's call — no engine touched yet)

1. **NL** is the largest live mispricing (−8 % at €8,000/mo) and has no golden
   coupling: fix brackets + credits + ZVW in one change, flip the xfails.
2. **LU** next (tariff table + deduction forfaits + 9 % top solidarity).
3. **BE** requires the coordinated golden regeneration (input1/output1):
   bundle FND-BE-1 (credit mechanism), FND-BE-2 (2025 values), FND-BE-3 (cap
   5,930), and decide explicitly whether municipal surcharge / werkbonus enter
   scope (they dwarf the parameter fixes at the bottom of the distribution).
4. **FR** is a one-function fix (décote) — low risk, one xfail flips.
5. **DE** fix FND-DE-1 and FND-DE-2 together (they currently cancel at
   €1,800/mo); SolZ Freigrenze 19,950 alongside.