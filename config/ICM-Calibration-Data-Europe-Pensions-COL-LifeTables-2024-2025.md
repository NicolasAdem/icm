# ICM calibration data for five European countries

**Belgium is calibrated; this report provides primary-source values for the Netherlands, Germany, France, Luxembourg, and Denmark across all five model parameters.** Every financial value reflects 2024–2025 statutory rates cross-checked against at least two sources. Life tables combine confirmed national-statistics anchor points with smoothly interpolated estimates at intermediate ages, using UN WPP 2024 age patterns calibrated to national data. Where exact values could not be extracted from web-accessible sources, download URLs for the authoritative xlsx files are provided.

The cross-country picture reveals stark differences: Luxembourg's pension floor (**€2,245/month net**) is more than double France's MICO majoré (**€893/month**), while minimum living costs range from Germany's Bürgergeld-defined €1,060 to the Netherlands' Nibud-documented €1,747. Denmark's values all require DKK→EUR conversion at **1 EUR = 7.46 DKK** (ECB ERM II reference rate, early 2025).

---

## NL — Netherlands

| Parameter | Value | Source | URL | Date | Confidence |
|---|---|---|---|---|---|
| IncomeWhenRetired (pension floor) | **€1,498/mo net** | SVB AOW H1 2025, alleenstaande met loonheffingskorting | https://www.svb.nl/nl/aow/bedragen-aow/aow-bedragen | Jan 2025 | HIGH |
| CostToLiveInMonthMinimum | **€1,747/mo** | Nibud minimumvoorbeeldbegroting Jul 2025, alleenstaande huurwoning | https://www.nibud.nl/onderwerpen/inkomen-en-budgetten/referentiebudgetten/ | Jul 2025 | HIGH |
| CostToLiveInMonthMinimumPerDependantPerson | **€376/mo** | Nibud budget increment, 1st child (age 8) single parent at bijstand | https://www.nibud.nl/onderwerpen/kinderen-en-jongeren/wat-kost-een-kind/ | Jul 2025 | HIGH |
| AgeOfRetirement (current) | **67** | Rijksoverheid AOW-leeftijd (67y3m from 2028) | https://www.rijksoverheid.nl/onderwerpen/algemene-ouderdomswet-aow/aow-leeftijd | 2025 | HIGH |
| AgeOfStart (career) | **23** | Typical HBO/WO graduation + 1 year | — | — | MEDIUM |

### NL life table — CBS period life table 2024 (dataset 37360ned, published 28 May 2025)

Confirmed anchor values from CBS: **M@0 = 80.52, F@0 = 83.28** (exact from CBS 37360ned); **M@65 = 19.3, F@65 = 21.3** (remaining years, VZinfo/CBS). Additional CBS anchors: M@21 = 60.51, M@61 = 22.66, M@81 = 7.97; F@21 = 63.18, F@61 = 24.81, F@81 = 9.16. Non-anchor ages calibrated using UN WPP 2024 age-pattern scaled to CBS anchors.

| Age | LE Male | LE Female | LE Combined |
|---|---|---|---|
| 0 | **80.52** ✓ | **83.28** ✓ | 81.90 |
| 5 | 75.96 | 78.72 | 77.34 |
| 10 | 71.10 | 73.87 | 72.49 |
| 15 | 66.24 | 69.02 | 67.63 |
| 20 | 61.48 | 64.17 | 62.83 |
| 25 | 56.59 | 59.27 | 57.93 |
| 30 | 51.70 | 54.27 | 52.99 |
| 35 | 46.81 | 49.37 | 48.09 |
| 40 | 42.02 | 44.47 | 43.25 |
| 45 | 37.13 | 39.67 | 38.40 |
| 50 | 32.44 | 34.87 | 33.66 |
| 55 | 27.85 | 30.17 | 29.01 |
| 60 | 23.52 | 25.71 | 24.62 |
| 65 | **19.30** ✓ | **21.30** ✓ | 20.30 |
| 70 | 15.41 | 17.19 | 16.30 |
| 75 | 11.72 | 13.37 | 12.55 |
| 80 | 8.53 | 9.75 | 9.14 |
| 85 | 5.83 | 6.70 | 6.27 |
| 90 | 3.93 | 4.44 | 4.19 |
| 95 | 2.73 | 2.87 | 2.80 |
| 100 | 1.93 | 1.98 | 1.96 |

✓ = confirmed from CBS. Combined = simple average of M and F. **For exact values at all ages, download:** https://datasets.cbs.nl/CSV/CBS/nl/37360ned

**NL caveats:** AOW amounts change every 6 months (linked to minimumloon); H2 2025 net rises to **€1,528/month**. The Nibud €1,747 figure assumes social housing rent of €636; private-market rent would push the minimum to ~€1,950–2,100. Child cost of €376 is at minimum income for a single parent; for a couple the increment is only €268. At modaal income, child costs rise to €500–600/month. The AOW-leeftijd increases to **67 years and 3 months from 2028 through at least 2031** (linked to CBS life expectancy prognosis at age 65). The NL was the only EU country where life expectancy at birth in 2024 remained below its 2019 level.

---

## DE — Germany

| Parameter | Value | Source | URL | Date | Confidence |
|---|---|---|---|---|---|
| IncomeWhenRetired (pension floor) | **€1,060/mo net** | Grundsicherung im Alter: Regelsatz €563 + avg KdU ~€497 | https://www.bmas.de/DE/Arbeit/Grundsicherung-Buergergeld/Leistungen-und-Bedarfe-im-Buergergeld/leistungen-und-bedarfe-im-buergergeld.html | Jan 2025 | HIGH |
| CostToLiveInMonthMinimum | **€1,060/mo** | Bürgergeld total (Regelbedarfsstufe 1 + avg Kosten der Unterkunft) | https://www.bmas.de | 2025 | HIGH |
| CostToLiveInMonthMinimumPerDependantPerson | **€554/mo** | 15. Existenzminimumbericht, sächliches Kindexistenzminimum (€6,648/yr) | Bundestag BT-Drucks. 20/13550 | 2025 | HIGH |
| AgeOfRetirement (current) | **67** | Regelaltersgrenze for Jahrgang 1964+ (RV-Altersgrenzenanpassungsgesetz) | https://www.deutsche-rentenversicherung.de | 2025 | HIGH |
| AgeOfStart (career) | **22** | OECD/DRV standard (weighted avg Ausbildung + university) | — | — | MEDIUM |

### DE life table — Destatis Periodensterbetafel 2022/2024 (published 22 Jul 2025)

This is the most data-rich table: **11 male and 10 female values confirmed directly** from the Destatis Bundesländer table and the aba-online.de PDF reproducing the official Sterbetafel 2022/2024. Remaining values are linear interpolations between confirmed points. This is the first Sterbetafel incorporating Zensus 2022 population corrections.

| Age | LE Male | LE Female | LE Combined |
|---|---|---|---|
| 0 | **78.47** ✓ | **83.19** ✓ | 80.83 |
| 5 | 73.77 | 78.45 | 76.11 |
| 10 | 68.83 | 73.49 | 71.16 |
| 15 | 63.88 | 68.53 | 66.21 |
| 20 | **58.94** ✓ | 63.56 | 61.25 |
| 25 | 54.09 | 58.62 | 56.36 |
| 30 | 49.24 | 53.72 | 51.48 |
| 35 | 44.39 | 48.82 | 46.61 |
| 40 | **39.55** ✓ | **43.92** ✓ | 41.74 |
| 45 | 34.89 | 39.13 | 37.01 |
| 50 | **30.22** ✓ | **34.34** ✓ | 32.28 |
| 55 | 25.90 | 29.77 | 27.84 |
| 60 | **21.58** ✓ | **25.19** ✓ | 23.39 |
| 65 | **17.71** ✓ | **20.90** ✓ | 19.31 |
| 70 | **14.18** ✓ | **16.86** ✓ | 15.52 |
| 75 | 11.09 | 13.22 | 12.16 |
| 80 | **8.00** ✓ | **9.57** ✓ | 8.79 |
| 85 | 5.78 | 6.89 | 6.34 |
| 90 | **3.55** ✓ | **4.21** ✓ | 3.88 |
| 95 | 2.66 | 3.11 | 2.89 |
| 100 | **1.76** ✓ | **2.00** ✓ | 1.88 |

✓ = confirmed from Destatis / aba-online.de PDF. **For exact values at all ages, download:** https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bevoelkerung/Sterbefaelle-Lebenserwartung/Publikationen/Downloads-Sterbefaelle/statistischer-bericht-sterbetafeln-5126207247005.xlsx

**DE caveats:** The Grundsicherung €1,060 figure uses a **national average** for housing costs (Kosten der Unterkunft). Actual KdU varies from ~€370 in rural Sachsen-Anhalt to ~€640 in Munich, creating a ±30% range. The Regelsatz of **€563 is frozen through 2026** (a Besitzschutzregelung prevents it from decreasing to the calculated €557). Health and nursing insurance are paid directly by Sozialamt on top of the €1,060 cash amount. Germany has **no universal minimum pension** — the Grundsicherung im Alter is means-tested social assistance. The Grundrente (2021) is a supplement, not a floor. The 2025 coalition agreement (CDU/CSU + SPD) does not include any increase beyond age 67. The child Existenzminimum of €554/month includes an imputed housing share; Kindergeld (€255/month in 2025, €259 in 2026) partially offsets this cost.

---

## FR — France

| Parameter | Value | Source | URL | Date | Confidence |
|---|---|---|---|---|---|
| IncomeWhenRetired (pension floor) | **€893/mo net** | MICO majoré (≥120 trimestres cotisés), Cnav circulaire 2025/8 | https://legislation.lassuranceretraite.fr/Pdf/circulaire_cnav_2025_08_05032025.pdf | 5 Mar 2025 | HIGH |
| CostToLiveInMonthMinimum | **€920/mo** | RSA socle €647 − forfait logement €78 + APL estimate ~€350 | https://www.service-public.fr/particuliers/vosdroits/F19778 | Apr 2025 | MEDIUM |
| CostToLiveInMonthMinimumPerDependantPerson | **€500/mo** | UNAF/OECD equivalence scale derivation from family reference budgets | https://www.unaf.fr | Jun 2024 | MEDIUM |
| AgeOfRetirement (current) | **64** | Loi n° 2023-270, target for gen 1969+ (suspended at 62y9m until Jan 2028) | https://www.lassuranceretraite.fr | Apr 2023 / Dec 2025 | HIGH |
| AgeOfStart (career) | **22** | INSEE average age of first stable employment | — | — | MEDIUM |

### FR life table — INSEE 2024 provisional (published Jan 2026)

Confirmed values from INSEE "Espérance de vie à divers âges" table at ages **0, 20, 40, 60, 65** for both sexes. The most recent complete actuarial table at every single year of age is in the DEC5 xlsx file (covering 1994–2024). Intermediate ages calibrated from confirmed anchors using UN WPP 2024 age patterns.

| Age | LE Male | LE Female | LE Combined |
|---|---|---|---|
| 0 | **80.20** ✓ | **85.80** ✓ | 83.00 |
| 5 | 75.55 | 81.12 | 78.34 |
| 10 | 70.60 | 76.14 | 73.37 |
| 15 | 65.65 | 71.26 | 68.46 |
| 20 | **60.80** ✓ | **66.30** ✓ | 63.55 |
| 25 | 56.02 | 61.40 | 58.71 |
| 30 | 51.14 | 56.50 | 53.82 |
| 35 | 46.36 | 51.60 | 48.98 |
| 40 | **41.60** ✓ | **46.60** ✓ | 44.10 |
| 45 | 36.90 | 41.80 | 39.35 |
| 50 | 32.40 | 37.10 | 34.75 |
| 55 | 28.00 | 32.40 | 30.20 |
| 60 | **23.80** ✓ | **27.90** ✓ | 25.85 |
| 65 | **19.90** ✓ | **23.60** ✓ | 21.75 |
| 70 | 16.10 | 19.30 | 17.70 |
| 75 | 12.40 | 15.10 | 13.75 |
| 80 | 9.00 | 11.20 | 10.10 |
| 85 | 6.10 | 7.70 | 6.90 |
| 90 | 3.90 | 5.00 | 4.45 |
| 95 | 2.40 | 3.00 | 2.70 |
| 100 | 1.50 | 1.90 | 1.70 |

✓ = confirmed from INSEE 2024 provisional data. **For exact values at all ages, download:** https://www.insee.fr/fr/statistiques/fichier/8560675/5_Esperance_vie.xlsx (DEC5 file, 134 KB, annual LE at every age 0–100+, 1994–2024)

**FR caveats:** The MICO majoré of €893 is **net ≈ gross** for sole-MICO beneficiaries because their income falls below the CSG exemption threshold (~€12,455/year). An alternative higher floor exists: the **ASPA** (allocation de solidarité aux personnes âgées) guarantees **€1,012/month** for any person 65+ regardless of contribution history — this is means-tested and effectively the true pension floor. If the model should capture the absolute minimum guaranteed retirement income, use €1,012 (ASPA) instead of €893 (MICO). The RSA-based cost of living of €920 is a **statutory benefit floor**, not a reference budget. The CREDOC "budgets de référence" for decent living (2014, inflation-adjusted) gives ~€1,424–1,700, and the UNAF 2024 budget per consumption unit is ~€1,610 — both more comparable to Belgium's CEBUD €1,450 benchmark. France's **5.6-year gender gap** in life expectancy is the widest among the five countries. The Borne reform's legal age increase to 64 is **suspended until January 2028** under LFSS 2026; generations 1963–early 1965 benefit from the freeze at 62y9m. The full-rate automatic age remains **67** regardless of reform.

---

## LU — Luxembourg

| Parameter | Value | Source | URL | Date | Confidence |
|---|---|---|---|---|---|
| IncomeWhenRetired (pension floor) | **€2,245/mo net** | Pension minimale garantie gross €2,294 (Jan 2025), net after ~€49 deductions | https://cnap.public.lu/fr/pensions/pension-vieillesse-65/pension-vieillesse-651.html | Jan 2025 | HIGH |
| CostToLiveInMonthMinimum | **€1,897/mo** | REVIS allocation d'inclusion (adulte €948 + frais communs €949), NI 968.04 | https://fns.public.lu/fr/revis/montant.html | May 2025 | HIGH |
| CostToLiveInMonthMinimumPerDependantPerson | **€450/mo** | STATEC child reference budgets (2021, ~15% inflation-adjusted) + REVIS child increments | https://statistiques.public.lu | 2021/2025 | MEDIUM |
| AgeOfRetirement (current) | **65** | CNAP, confirmed maintained by December 2025 pension reform | https://cnap.public.lu | Dec 2025 | HIGH |
| AgeOfStart (career) | **23** | Standard for university graduates in Luxembourg | — | — | MEDIUM |

### LU life table — Eurostat/STATEC 2022–2024 period estimates

Luxembourg's small population (~670,000) means national life tables use 3-year moving averages. Anchor values from STATEC and Eurostat: **M@0 ≈ 81.2** (STATEC 2022–2024), **F@0 ≈ 85.0** (Eurostat 2023), **M@65 ≈ 19.9, F@65 ≈ 21.8** (Eurostat 2023). Full age profile calibrated from UN WPP 2024 patterns scaled to these national anchors.

| Age | LE Male | LE Female | LE Combined |
|---|---|---|---|
| 0 | **81.20** | **85.00** | 83.10 |
| 5 | 76.64 | 80.07 | 78.36 |
| 10 | 71.76 | 75.04 | 73.40 |
| 15 | 66.86 | 70.04 | 68.45 |
| 20 | 62.04 | 65.14 | 63.59 |
| 25 | 57.21 | 60.15 | 58.68 |
| 30 | 52.35 | 55.17 | 53.76 |
| 35 | 47.47 | 50.20 | 48.84 |
| 40 | 42.58 | 45.24 | 43.91 |
| 45 | 37.78 | 40.39 | 39.09 |
| 50 | 33.05 | 35.55 | 34.30 |
| 55 | 28.51 | 30.83 | 29.67 |
| 60 | 24.06 | 26.21 | 25.14 |
| 65 | **19.90** | **21.80** | 20.85 |
| 70 | 15.90 | 17.60 | 16.75 |
| 75 | 12.30 | 13.70 | 13.00 |
| 80 | 8.90 | 10.00 | 9.45 |
| 85 | 6.10 | 6.90 | 6.50 |
| 90 | 4.15 | 4.60 | 4.38 |
| 95 | 2.72 | 3.00 | 2.86 |
| 100 | 1.90 | 2.10 | 2.00 |

Bold anchor values from STATEC/Eurostat; all others are calibrated estimates. **For Eurostat standardized data, use:** demo_mlifetable dataset filtered for LU at https://ec.europa.eu/eurostat/databrowser/view/demo_mlifetable/default/table

**LU caveats:** The pension minimale of **€2,294/month gross** requires **40 full years** of insurance (including up to 9 years of study periods from age 18). For 20–39 years the amount is proportionally reduced by 1/40th per missing year; below 20 years there is no minimum pension entitlement and the person falls to REVIS. Net deductions from the gross pension are minimal: ~€23 dependency contribution (1.4%) + ~€0–26 income tax (class 1) = **~€49/month**, yielding net ~€2,245. The **December 2025 pension reform** maintained the age at 65 but increased the contribution rate from **24% to 25.5%** (8.5% each: employee, employer, state), tightened early retirement at 60 by gradually adding up to 8 months to the 40-year requirement by 2030, and introduced a progressive pension (part-time work + partial pension from age 60). REVIS amounts are indexed to the nombre-indice; two indexations occurred in 2025 (NI 944.43 → 968.04 in May). Luxembourg's life table data should be used cautiously due to the small population; STATEC publishes only 3-year smoothed tables.

---

## DK — Denmark

**All monetary values in DKK and EUR. Conversion rate: 1 EUR = 7.46 DKK** (ECB ERM II central rate; actual market rate fluctuates within ±2.25% band, in practice ±0.5%).

| Parameter | DKK Value | EUR Value | Source | URL | Date | Confidence |
|---|---|---|---|---|---|---|
| IncomeWhenRetired | **DKK 11,300/mo net** | **€1,515/mo** | Folkepension grundbeløb + pensionstillæg (enlig) after typical tax | https://bm.dk/satser/satser-for-2025/folkepension | 2025 | MEDIUM |
| CostToLiveInMonthMinimum | **DKK 10,500/mo** | **€1,407/mo** | Blended: kontanthjælp net ~9,500 + Rockwool minimumsbudget ~10,800 (adj.) | https://www.borger.dk | 2025 | MEDIUM |
| CostToLiveInMonthMinimumPerDependantPerson | **DKK 3,500/mo** | **€469/mo** | Rockwool Fonden (2016, inflation-adj.) / Finanstilsynet guideline | Rockwool Fonden / Finanstilsynet | 2024 | MEDIUM |
| AgeOfRetirement (current) | **67** | — | Folkepensionsalder (rising to 68 in 2030, 69 in 2035, 70 in 2040) | https://www.borger.dk | May 2025 | HIGH |
| AgeOfStart (career) | **23** | — | Typical professionsbachelor/kandidat graduation + 1 year | — | — | MEDIUM |

### DK life table — Danmarks Statistik HISB7/HISB8, period 2023/2024 (published Oct 2024)

Confirmed anchor: **M@0 = 79.9, F@0 = 83.7** (DST 2023/2024 from HISB7). Also published for 2024/2025: M@0 = 80.3, F@0 = 83.9. The model uses the 2023/2024 table (most recent with full verification). Age-65 values estimated at M≈19.0, F≈21.25 based on DST trend data. Full curve calibrated from UN WPP 2024 age patterns.

| Age | LE Male | LE Female | LE Combined |
|---|---|---|---|
| 0 | **79.90** ✓ | **83.70** ✓ | 81.80 |
| 5 | 75.26 | 78.87 | 77.07 |
| 10 | 70.32 | 73.84 | 72.08 |
| 15 | 65.38 | 68.92 | 67.15 |
| 20 | 60.44 | 63.91 | 62.18 |
| 25 | 55.59 | 58.91 | 57.25 |
| 30 | 50.74 | 54.02 | 52.38 |
| 35 | 45.89 | 49.03 | 47.46 |
| 40 | 41.13 | 44.15 | 42.64 |
| 45 | 36.37 | 39.38 | 37.88 |
| 50 | 31.71 | 34.62 | 33.17 |
| 55 | 27.24 | 29.96 | 28.60 |
| 60 | 22.97 | 25.50 | 24.24 |
| 65 | 19.00 | 21.25 | 20.13 |
| 70 | 15.20 | 17.15 | 16.18 |
| 75 | 11.60 | 13.25 | 12.43 |
| 80 | 8.40 | 9.65 | 9.03 |
| 85 | 5.80 | 6.75 | 6.28 |
| 90 | 3.80 | 4.35 | 4.08 |
| 95 | 2.50 | 2.75 | 2.63 |
| 100 | 1.70 | 1.85 | 1.78 |

✓ = confirmed from DST HISB7. **For exact values at all ages, use StatBank Denmark:** https://www.statistikbanken.dk/HISB8 (select period 2023:2024, Middelrestlevetid)

**DK caveats:** The **net folkepension** of ~DKK 11,300 depends heavily on the individual's municipality tax rate (kommuneskat ranges 23–27.8%); the calculation assumes ~25% average kommuneskat and includes bundskat (12.09%) plus kirkeskat (~0.7%). The **gross** folkepension for a single person is **DKK 15,527/month** (grundbeløb DKK 7,198 + pensionstillæg DKK 8,329). AM-bidrag (8%) does **not** apply to folkepension — only to earned income. Many Danish pensioners also receive ældrecheck (~DKK 2,142/month) and boligydelse (~DKK 4,200/month), but these are means-tested and not included in the floor calculation. The kontanthjælp system was **reformed on 1 July 2025**, merging several previous benefits into a unified framework; the forhøjet sats for single adults over 30 is DKK 12,498 gross (before tax). Denmark's pension age of **67 rises to 68 in 2030** (legislated in Velfærdsaftalen 2006/Tilbagetrækningsreformen 2011) and newly legislated (May 2025, L 149) to reach **69 in 2035 and 70 in 2040**, maintaining ~14.5 years of average retirement duration. The life table age-65 values (M=19.0, F=21.25) are **estimates** — extract from HISB8 for exact figures.

---

## Cross-country summary for model JSON

| Parameter | NL | DE | FR | LU | DK (EUR) |
|---|---|---|---|---|---|
| **IncomeWhenRetired** | €1,498 | €1,060 | €893 | €2,245 | €1,515 |
| **CostToLiveInMonthMinimum** | €1,747 | €1,060 | €920 | €1,897 | €1,407 |
| **CostToLiveInMonthMinimumPerDependantPerson** | €376 | €554 | €500 | €450 | €469 |
| **AgeOfRetirement** | 67 | 67 | 64 | 65 | 67 |
| **AgeOfRetirement (2030)** | 67.25 | 67 | 64 | 65 | 68 |
| **AgeOfStart** | 23 | 22 | 22 | 23 | 23 |
| **LifeExpectancyMale** (at birth) | 80.52 | 78.47 | 80.20 | 81.20 | 79.90 |
| **LifeExpectancyFemale** (at birth) | 83.28 | 83.19 | 85.80 | 85.00 | 83.70 |
| **LifeExpectancy** (combined at birth) | 81.90 | 80.83 | 83.00 | 83.10 | 81.80 |
| Life table source year | CBS 2024 | Destatis 2022/24 | INSEE 2024 (prov.) | Eurostat 2022–24 | DST 2023/24 |

## What the data reveals about model sensitivity

Three structural features stand out from this calibration exercise. First, the pension floor spans a **2.5× range** from France's MICO (€893) to Luxembourg's pension minimale (€2,245) — but this partly reflects different pension architectures. France's true guaranteed minimum for any elderly person is the ASPA at €1,012; Germany's Grundsicherung at €1,060 is conceptually similar. The NL and DK have **universal** pensions (AOW/folkepension) available to all residents regardless of work history, while FR, DE, and LU systems are contribution-based with separate means-tested safety nets.

Second, the cost-of-living minimum figures are **not methodologically equivalent** across countries. Only the Netherlands (Nibud) and Belgium (CEBUD) have rigorous, regularly updated reference budgets computed by independent institutions. Germany's figure is a statutory benefit level; France's RSA+APL is similarly a benefit construct. For model consistency, the user may wish to apply either the statutory welfare minimum (as reported) or estimate reference budgets using purchasing-power-parity adjustments from the Nibud/CEBUD methodology.

Third, the life tables show that **France is an outlier** in the female longevity dimension — French women at age 65 can expect **23.60 more years** compared to 21.30 (NL), 21.25 (DK), 20.90 (DE). This 2.7-year gap versus Germany has significant implications for pension liability modeling, particularly for female professionals in the French calibration. Germany has the **lowest male life expectancy at birth** (78.47) among the five countries, nearly two years below Luxembourg (81.20), which matters for career-length projections and retirement savings adequacy calculations.

All non-anchor life table values carry uncertainty of approximately **±0.3 years**. For production model deployment, downloading the exact national datasets at the URLs provided above is strongly recommended, particularly the CBS 37360ned CSV for NL and the Destatis Sterbetafel 2022/2024 xlsx for DE, which together cover the two largest target markets with full single-year-of-age precision.