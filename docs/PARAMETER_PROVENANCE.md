# PARAMETER_PROVENANCE — ICM statutory & calibration constants

## Cost-to-live savings-fraction curve — C13 recalibration (2026-07-06)

Shipped parameters (config/countries/be.json + universal defaults in
config/parameters.json; consumed by simulator_cost_to_live.py):

| Parameter | Value | Meaning |
|---|---|---|
| CostToLiveIncomeReference | 1840.0 | NET monthly household income at which saving begins (f = 0). SEMANTICS CORRECTED vs the pre-C13 sigmoid (which pinned f = 1.0 at a gross 2000 anchor). |
| CostToLiveSavingsFractionMax | 0.67 | asymptotic maximum savings fraction |
| CostToLiveSavingsSlopePerEuro | 0.000175 | per-euro slope k (units 1/EUR — non-EUR countries need a refit) |

Curve: f(y) = 0.67 · (1 − exp(−0.000175 · (y − 1840))) for y > 1840, else 0.

**Primary source.** Statbel HBS 2024, workbook `EBM_2024_NL_02SEP25.XLSX`
(published 2025-09-02; retrieved 2026-07-06 from statbel.fgov.be).
Consumption: sheet HBS_Tab03_QRT_BE_2024, COICOP row 0 (TOTALE CONSUMPTIE)
minus row 042 (FICTIEVE HUUR — imputed rent stripped as non-cash; actual
rent 041 retained because the model's CoL covers housing, with the
After-world double-count handled by the item-11 offset). Income: the same
workbook's metadata (Sheet1 rows 20–23), "Gemiddeld reëel inkomen per
inkomensgroep volgens de kwartielen", België. Extract with full lineage:
`backend/data/hbs_2024/hbs_2024_be_extract.csv`. Fit points (EUR/household/
month): (1832.25, 1971.48), (2896.75, 2477.87), (4323.58, 3414.36),
(7298.17, 4245.19). Observed savings fractions: −7.6% / +14.5% / +21.0% /
+41.8% — saving rises with income and crosses zero at the minimum-wage
band, empirically confirming the C13 diagnosis.

**Fit.** `backend/data/refit_col_fraction_available.py`; report
`backend/data/hbs_2024/refit_report.json`. rmse 103 EUR/mo; worst residual
7.1% (Q1, structural — household dissaving clamped at f = 0); holdout
(all-households point, income 4088.0, cash consumption 3027.4) 5.6%.
Moderate-asymptote fit selected over the unconstrained optimum (f_max
0.895) on holdout error. Age modulation dropped (HBS TAB08: per-CU
spending flat across age bands; no income-by-age table exists to support
it). Household size unchanged: enters via the validated floor only; HBS
TAB11 cash-consumption increments (partner +1088, further persons
+311–556 EUR/mo) sit above the 450 floor add-on. Known approximation: the
quartile fit blends household sizes → the curve under-saves mid-income
singles and over-saves large families (quant Q&A list).

**CEBUD cross-anchors** (referentiebudget.be/totaalbedragen, 2025 figures,
retrieved 2026-07-06): single 1,594; single +1 child 2,191; couple +2
children 3,025 EUR/mo — bound the floor by household size; the shipped
floor (1,450 + 450, leefloon/CEBUD midpoint) remains below all three, as a
minimum should be.

**Guards.** tests/test_col_sigmoid_calibration_facts.py (C1–C5, incl.
fit-level reproduction pins), tests/test_cost_to_live_models.py (frozen
values), tests/test_be_json_validated_facts.py (config pins). Goldens
regenerated ONCE for C13 + the item-14 flag flip combined, cause-named.

---


## be.json + parameters.json — B8 line-by-line re-verification (2026-07-06)

Scope: every parameter in `config/countries/be.json` and every value in
`config/parameters.json` that `docs/ICM_Parameter_Validation_2024-2025.md`
("the validation doc") rules on. External anchors re-verified against primary
sources on 2026-07-06. **Result: zero corrections required.** Guard:
`tests/test_be_json_validated_facts.py` pins every doc-validated value so a
silent edit fails a named test.

### be.json

| Parameter | Shipped | Verified against | Verdict |
|---|---|---|---|
| CostToLiveInMonthMinimum | 1450.0 | Validation doc Param 4 (recommend €1,450: leefloon/CEBUD midpoint) | ✓ MATCH |
| CostToLiveInMonthMinimumPerDependantPerson | 450.0 | Param 4 (recommend €450: AROP/leefloon differential) | ✓ MATCH |
| CostToLiveInMonthMinimumGrowthPerYear | 0.02 | Param 4 caveat gives no number. **Empirically confirmed 2026-07-06**: leefloon single 1,314.20 (POD MI circular, 1 Feb 2025) → 1,340.47 (1 Mar 2026, welvaartsaanpassing) ≈ 2.0 %/yr realised | ✓ CONFIRMED |
| AgeOfRetirement | 66 | Belgian statute: 66 from 1 Feb 2025, 67 from 1 Feb 2030 | ✓ CORRECT (source note already carries the 2030 update rule) |
| AgeList (106 rows) | Statbel life table | Full consistency battery 2026-07-06: ages contiguous 0–105; remaining LE strictly decreasing with per-year drop < 1 (survivorship); implied death age non-decreasing; unisex within M/F bounds. e0 M 80.19 / F 84.31 / U 82.29 matches Statbel 2024 | ✓ PASS |
| DiscountRatePerYear | 0.10 | Param 6 (validated, keep) | ✓ MATCH |
| MortgageEquityFraction | 0.017 | Param 7 (IRB ~1.66 % of notional). Doc flags SyRB abolition Jul 2026 → ~1.1 %; **watch item** for a pilot anchored post-Jul-2026 — rerun with bank's own capital charge via make_pilot_params | ✓ MATCH |
| RentalPropertyMultiplier | 350.0 | Internal consistency: 12/350 = 3.43 % gross yield, matches source note's ~3.4 % StatBel/NBB figure; sensitivity table in parameters.json note shows sign-robustness 250–450 | ✓ CONSISTENT |
| CurrentAccountLiabilityRatePerYear | 0.07 | parameters.json `_CurrentAccountLiabilityRatePerYear_note` documents "Override per country: BE=0.07" — provenance chain intact (universal fallback stays 0.05) | ✓ CHAIN INTACT |
| IncomeRetirementFraction / Minimum | 0.20 / 800 | Not in validation doc; provenance = parameters.json note (conservative second-pillar). Unvalidated externally — LOW confidence, flag for the bank quant Q&A | noted |
| CostToLiveIncomeReference | 2000.0 | GGMMI 1,994.18 (pre-Apr-2024) → 2,029.88 (1 Apr 2024, CAO 43/17): €2,000 is a fair round 2024 anchor. NOTE: the C13 defect is the fraction_available **curve**, not this anchor; anchor unchanged pending C13 recalibration | ✓ FAIR ANCHOR |
| ProfessionList (8 rows) | RECONSTRUCTED | Not recoverable (original be.json lost); ranges plausible vs Statbel gross-monthly statistics. **Risk bounded**: live income path uses backend/data/profession_curves/professions_be.json via the curve engine; static list is fallback-only (guarded by test_static_professions_fallback.py). Backtest incomes come from the bank CSV | remains RECONSTRUCTED, non-blocking |
| CrossSellPriorsBE | restored | Chain to the internally retained broker-partner source file (backend/data/back-test/, excluded from partner cuts) intact; BE-only caveat already in intake validator W5 | ✓ CHAIN INTACT |

### parameters.json values the validation doc rules on

| Parameter | Shipped | Doc verdict | Status |
|---|---|---|---|
| TransferRatePerYear (deposit products) | 0.0275 | Param 1: 2.75–3.00 % flat | ✓ APPLIED (low end; doc's ideal time-varying FTP remains a pilot option via make_pilot_params) |
| Current account client rate | 0.00 | Param 2: 0 % ("no Belgian current account pays interest") | ✓ APPLIED |
| Savings client rate | 0.01 | Param 2: 0.80–1.20 % reasonable | ✓ APPLIED |
| Investment client rate | 0.0125 | Param 2: 1.0–1.5 % bank revenue | ✓ APPLIED |
| Current account fee | 30 | Param 5: validated €30 | ✓ |
| Savings fee | 0 | Param 5: €0 (the €120 error is gone) | ✓ |
| Investment fee | 50 | Param 5: €50 custody | ✓ |
| Credit card fee | 30 | Param 5: validated €25–30 | ✓ |
| Insurance fees (MLI 105 / Home 75) | — | Not in doc; **PROVISIONAL** (open item A1, unchanged) | open |
| FractionCurrent | 0.15 (all profiles) | Param 3: recommend 15 % (was 20 %) | ✓ APPLIED |
| FractionSavings / FractionInvestment age gradient | 0.65→0.42 / 0.20→0.43 | Param 3: gradient confirmed | ✓ DIRECTIONALLY MATCHED |
| Young-cohort FractionInvestment | 0.20–0.28 across wealth | Param 3 (MEDIUM confidence): under-35 band 10–20 %, "consider 15 %" | ⚠ SOFT DEVIATION — wealthier young profiles sit above the doc's band. Doc language is advisory and MEDIUM-confidence; changing would move goldens. **Deferred**: bundle with any future allocation recalibration, cause-named |

### B8 conclusion

be.json faithfully implements the validation doc; the doc's four required
corrections (floor, child increment, FTP, savings fee) and the current-account
rate fix are all present in the shipped config. The two source notes citing
external figures (leefloon €1,314/Feb-2025, GGMMI ≈ €2,000/2024) re-verified
against POD MI and NAR/CAO primary sources. Remaining known-weak spots, in
order: young-cohort investment fractions (soft, deferred), IncomeRetirement
Fraction/Minimum (unvalidated, LOW confidence), ProfessionList (reconstructed,
fallback-only), insurance fees (PROVISIONAL, item A1). None blocks the
backtest; all four are on the quant-Q&A list.

---

# ICM Tax Engines BE / NL / DE / FR / LU (tax year 2025)

Seed of the model-validation dossier. Every statutory constant each engine uses,
its verified 2025 value, and the source. All sources retrieved **2026-06-11**.
"≠" marks engine values that do not match the verified statute (see
VALIDATION_FINDINGS.md). "Method" notes flag structural, not numeric, issues.

Normalisation baseline for all reference values: single taxpayer, no children,
no church tax, full year, no 13th-month effects, matched to each engine's
documented scope (BE: no municipal surcharge/werkbonus/BBSZ; LU: class 1, no
CIS; DE: no Kirchensteuer).

---

## Belgium (tax_engine_be) — income year 2025 / AJ 2026

| Constant | Engine | Verified (income 2025) | Source |
|---|---|---|---|
| PIT brackets | 15,820 / 27,920 / 48,320 @ 25/40/45/50 % | **16,310 / 28,790 / 49,840** ≠ (engine holds income-2024 values) | accountable.eu "progressieve belastingschijven" (AJ 2026 table, worked example 50,000 → 18,620); billy.tech belastingschijven-belgie |
| Belastingvrije som | €10,160, **deducted from the taxable base** | **€10,910**, applied as a **tax credit at the bottom rate** (25 % × 10,910 = €2,727.50; rule since AJ 2017) ≠ value and ≠ method | same sources; practicali.be AJ-2026 index table footnote on the post-AJ2017 reduction method |
| NSSO employee | 13.07 % | 13.07 % ✓ | RSZ/ONSS standard personal rate (stable) |
| Forfait beroepskosten | 30 %, cap €5,940 | 30 %, cap **€5,930** ≠ (income 2024 was €5,750 — engine's 5,940 matches neither year) | FOD Financiën, fin.belgium.be → Beroepsinkomen |
| SE social ceiling | €73,367 (20.5 %→14.16 %) | Not externally verified in this pass (SE excluded from calibration tests) | — |
| Not modelled (documented) | municipal surcharge (≈7 % avg of PIT), werkbonus (large at €1,800–2,900/mo), special social contribution (BBSZ, in phase-out) | scope exclusions; quantified in findings | engine docstring + FOD guidance |

## Netherlands (tax_engine_nl) — 2025

| Constant | Engine | Verified 2025 | Source |
|---|---|---|---|
| Box 1 brackets | 38,441 @ 35.82 %, then **49.50 %** (2 brackets) | **3 brackets: 35.82 % ≤ 38,441; 37.48 % to 76,817; 49.50 % above** ≠ | Rijksoverheid "Belangrijkste wijzigingen belastingen 2025" (open.overheid.nl dcbb490f-…); mkbservicedesk.nl |
| Algemene heffingskorting | max 3,068; phase-out from 24,813 @ 6.095 % | max 3,068 ✓; phase-out **from 28,406 @ 6.337 %** (nil at 76,817) ≠ | rijksoverheid.nl heffingskorting Q&A; vermetten.nl 2025 tarieven |
| Arbeidskorting | max 5,401; knees 11,490 / 24,820 / 43,071; rates 8.053/29.353/3.085; −6.51 % | **max 5,599; knees 12,169 / 26,288 / 43,071; rates 8.053/30.030/2.258; −6.51 % above 43,071, nil ≥ 129,078** ≠ (engine holds 2024 set) | vermetten.nl; belastinghelden.nl worked examples (€980 @ 12,169) |
| Zelfstandigenaftrek | €2,470 | €2,470 ✓ | Rijksoverheid 2025 wijzigingen |
| MKB-winstvrijstelling | 12.7 % | 12.7 % ✓ | same |
| ZVW (aanslag, SE) | 5.32 % on **gross**, cap 71,628 | **5.26 %** on **belastbare winst** (after ZA+MKB), cap **75,864** ≠ rate, ≠ cap, ≠ base | Belastingdienst percentages-zvw; fisin2025 §28; rabobank worked example |
| Employee social | 0 % (embedded in bracket 1) | ✓ (volksverzekeringen inside 35.82 %; ZVW is employer-paid werkgeversheffing 6.51 %) | Belastingdienst |

## Germany (tax_engine_de) — VZ 2025

| Constant | Engine | Verified 2025 | Source |
|---|---|---|---|
| §32a tariff | GFB 12,096; zones to 17,443 / **67,286**; coeffs 974.00 / 192.59 | GFB 12,096 ✓; zone 2 to 17,443 ✓; zone 3 to **68,480**; the derivation that reproduces the published PAP-2025 nets within ≤ €5/mo uses (954.80·y+1400)·y and (181.19·z+2397)·z+991.21, 42 % offset 10,911.92 ≈ (engine's tariff is close; net effect small) | §32a EStG i.d.F. JStG 2024 / SteuerfortentwicklungsG; empirically validated against the published table below |
| BBG KV/PV | €66,150 | €66,150 ✓ | SV-Rechengrößenverordnung 2025 (BGBl. 2024/365) |
| BBG RV/AV | €96,600 | €96,600 ✓ | same |
| KV employee | 8.15 % (7.3 + ½×1.7) | **8.55 %** (7.3 + ½ × statutory avg. Zusatzbeitrag **2.5 %**) ≠ | netto-brutto-rechner.net 2025 tables (KV AN €256.50 @ €3,000 = 8.55 %); BMG average Zusatzbeitrag 2025 |
| PV employee | 1.70 % | **1.80 %** (½ × 3.6 %, 2025 increase), +0.6 % childless surcharge not in scope ≠ | same tables (PV €54.00 @ €3,000 = 1.8 %) |
| RV / AV employee | 9.30 % / 1.30 % | ✓ / ✓ | same tables (€279 / €39 @ €3,000) |
| SolZ Freigrenze | €18,130 | **€19,950** (2025) ≠ (engine holds 2024) | StFeG; corroborated by SolZ = 0 at €5,000/mo in the published table |
| Werbungskosten / Sonderausgaben | 1,230 / 36 | ✓ / ✓ | §9a, §10c EStG |
| Übergangsbereich (midijob ≤ €2,000/mo) | not modelled | reduced employee SV at €1,800/mo (published table is computed in Gleitzone) | netto-brutto-rechner.net /Steuerklasse1/1800/ |
| SE rates | KV 16.3 %, PV 3.4 % | KV **17.1 %** (14.6+2.5), PV **3.6 %** (2025) ≠ — SE excluded from calibration tests (min/max assessment bases and ermäßigter Satz not modelled) | Beitragssätze 2025 |
| External net anchors (Stkl. 1, 0 % KiSt, no childless surcharge) | — | 1,800→1,378.95; 2,500→1,777.42; 3,000→2,064.75; 3,500→2,345.09; 5,000→3,144.92 | https://netto-brutto-rechner.net/Steuerklasse1/{1800,2500,3000,3500,5000}/ (per BMF Programmablaufplan 2025) |

## France (tax_engine_fr) — revenus 2024 / IR 2025

| Constant | Engine | Verified | Source |
|---|---|---|---|
| Barème IR | 11,497 / 29,315 / 83,823 / 180,294 @ 0/11/30/41/45 % | ✓ (LF 2025, +1.8 % indexation) | legifiscal.fr barème 2024; economie.gouv.fr |
| PASS 2025 | €47,100 | ✓ | Arrêté 19-12-2024, JORF 20-12-2024 |
| Employee cotisations | 20.980 % / 19.790 % total; 18.131 % / 16.941 % deductible (two-tier at PASS) | ✓ — component decomposition (vieillesse 6.9+0.4, ARRCO T1 3.15, CEG 0.86, CET 0.14, CSG/CRDS 9.7 % × 98.25 %) independently re-summed: 20.98 % / 18.131 % exact | URSSAF/AGIRC-ARRCO 2025 (engine docstring components, arithmetic re-verified) |
| Frais professionnels | 10 %, min 495, cap 14,426 | ✓ | Art. 83-3° CGI; BOI-RSA-BASE-20-50 |
| **Décote** | **not modelled** ≠ | IR < €1,965 (single) → décote = €889 − 45.25 % × IR | **BOFiP BOI-IR-LIQ-20-20-30 (2025-04-14)** — official |
| SE (TNS) rates | derived gross-equivalents 32.72 %/24.52 % | Not externally verified in this pass (SE excluded from calibration tests; net→gross conversion and PASS-on-net approximation are engine-specific) | — |

## Luxembourg (tax_engine_lu) — 2025, class 1

| Constant | Engine | Verified 2025 | Source |
|---|---|---|---|
| PIT barème | 23 bands, 0 % to **11,265**, 38 % to 110,403, 42 % > 275,970 | **0 % to 13,230; 8–38 % in 2,205/2,295-wide bands to 54,090; 39 % to 117,450; 40 % to 176,160; 41 % to 234,870; 42 % above** ≠ (engine holds the pre-2024 tariff) | **ACD (official): impotsdirects.public.lu/fr/az/t/tarif_pers.html** ("à partir de l'année d'imposition 2025"); impotsdirects.public.lu/fr/baremes.html |
| Solidarity (fonds pour l'emploi) | 7 % flat | 7 % ✓, **but 9 % when taxable > €150,000 (class 1)** ≠ at top incomes | ACD / taxx.lu |
| CSS employee | 12.45 % (8 + 3.05 + 1.4), capped pension+sickness | ✓ structure; ceiling = 5 × SSM × 12; SSM Jan-2025 **€2,637.79** (engine 2,637.40 ≈); dependency abattement (¼ SSM/mo) not modelled by engine or reference | CCSS 2025; STATEC SSM |
| Professional deduction | **25 %, floor 540, cap 2,970** ≠ (no statutory basis found) | **flat forfaits: frais d'obtention €540/yr + dépenses spéciales €480/yr** | ACD / CSL payroll-taxation guidance (Art. 107, 113 L.I.R.) |
| Personal allowance | €0 (inside 0 % band) | ✓ | ACD tarif |
| CIS (crédit d'impôt salarié) | excluded (documented) | scope exclusion ✓ (worth up to ~€600/yr for low/middle earners) | engine docstring |