# PARAMETER_PROVENANCE — ICM Tax Engines BE / NL / DE / FR / LU (tax year 2025)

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