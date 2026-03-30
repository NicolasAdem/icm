# Swiss Profession Income Dataset for Intertemporal Capital Model Calibration

**This dataset provides gross monthly CHF salary-by-age curves for 50 Swiss professions**, built from BFS Lohnstrukturerhebung 2022/2024 data, cantonal Lohnklassen scales, GAV collective agreements, FMH physician statistics, Agroscope farm accounting data, and cross-validated against salary platforms (jobs.ch, lohnanalyse.ch, Glassdoor). The Swiss national median gross monthly salary stands at **CHF 6,788** (2022 LSE) rising to **CHF 7,024** (2024 LSE). Switzerland's lack of automatic wage indexation, its 13th-month salary convention, enormous cantonal variation (Zurich +7% to Ticino −18%), and age-dependent BVG pension contributions all create distinct structural features compared to the Belgian barema model. The dataset covers healthcare, education, engineering, finance, legal, trades, public service, hospitality, transport, media, management, and self-employed professions with 8–11 age data points each.

---

## Structural parameters for model calibration

### Core wage metrics

The **BFS LSE 2024** reports a P10 of CHF 4,635, a median (P50) of CHF 7,024, and a P90 of CHF 12,526 monthly gross. The P90/P10 ratio of **~2.70** indicates moderate wage compression by international standards. Some **32.6%** of employees received bonuses averaging CHF 11,967 annually. Sector medians range from **CHF 10,723** (banking) down to **CHF 4,601** (hospitality).

**13th month salary**: Not legally mandated but present in **~85–90%** of employment contracts. Standard amount is one full additional monthly salary (multiplier of **×1.0833** on base monthly for annualized per-month equivalent). Virtually all GAVs include it. For ICM purposes, BFS standardized wage figures already incorporate the 13th month proportionally.

### Social security contribution schedule

| Component | Employee rate | Employer rate | Salary cap |
|-----------|-------------|-------------|-----------|
| AHV/IV/EO (1st pillar) | **5.30%** | 5.30% | No cap |
| ALV unemployment | **1.10%** | 1.10% | CHF 148,200/yr |
| BVG pension age 25–34 | **3.50%** | ≥3.50% | Coordinated salary CHF 25,725–62,475 |
| BVG pension age 35–44 | **5.00%** | ≥5.00% | Same band |
| BVG pension age 45–54 | **7.50%** | ≥7.50% | Same band |
| BVG pension age 55–65 | **9.00%** | ≥9.00% | Same band |
| NBUV accident insurance | ~1–2% | Varies | CHF 148,200/yr |
| **Total employee burden** | **~11–17%** | — | Age-dependent |

The mandatory BVG saving rates of **7/10/15/18%** (total employer+employee) remain in force after the September 2024 reform rejection. Employers must pay at least 50% of BVG contributions; many pay 60–70% in competitive sectors.

### Cantonal wage variation factors

| Canton/Region | Factor vs. national median |
|--------------|--------------------------|
| Zürich | **×1.07** |
| Geneva (city) | **×1.08–1.10** |
| Basel (Nordwestschweiz) | **×1.04** |
| Bern (Espace Mittelland) | **×0.97** |
| Ticino | **×0.82–0.88** |
| Valais | **×0.90–0.95** |

### Wage growth parameters

Long-run **nominal annual wage growth** averages **~1.0%** (2008–2024: +14.3% total). Real wage growth has been negligible. Career lifetime growth: white-collar **×1.45–1.60**, blue-collar **×1.20–1.35** from entry to peak. Approximately **55–65%** of total career growth occurs in the first 10 years.

---

## Healthcare professions (7 professions)

### 1. Nurse (Pflegefachperson HF)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 22 |
| Retirement age | 65 |
| Curve archetype | logarithmic_saturation |
| Confidence | HIGH |

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| CHF/mo | 5,600 | 5,950 | 6,400 | 6,800 | 7,200 | 7,500 | 7,800 | 8,050 | 8,200 | 8,250 |

Sources: Lohnbuch 2025 (ZH starting 5,940), lohnrechner.ch/SGB (median 7,475), medi-karriere.ch, GAV Gesundheitswesen. Lifetime growth ~47%.

### 2. Doctor/GP (Hausarzt)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY → SELFEMPLOYEDINCOME (from ~35) |
| Starting age | 26 |
| Retirement age | 65 |
| Curve archetype | gamma_lognormal |
| Confidence | MEDIUM-HIGH |

| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|-------|-------|-------|-------|-------|-------|-------|
| CHF/mo | 7,890 | 8,700 | 13,500 | 16,500 | 18,200 | 19,000 | 19,500 | 19,000 | 17,000 |

Sources: Lohnbuch 2025 (Assistenzarzt 7,890), BFS MAS 2019 (self-employed GP avg 199,975/yr), BAG study (median 237,000). Self-employed income = net business income before personal taxes. Sharp step at Facharzt/own-practice transition ~age 35.

### 3. Specialist Doctor (Facharzt)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY → SELFEMPLOYEDINCOME (from ~38) |
| Starting age | 26 |
| Retirement age | 65 |
| Curve archetype | gamma_lognormal |
| Confidence | MEDIUM |

| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|-------|-------|-------|-------|-------|-------|-------|
| CHF/mo | 7,890 | 8,700 | 12,200 | 22,000 | 28,000 | 32,000 | 33,000 | 30,000 | 25,000 |

Sources: BAG study 2018 (median self-employed specialist 257,000/yr), BFS MAS 2019 (avg 320,000). Enormous specialty variance: neurosurgery median 697,000/yr vs. psychiatry 195,000/yr. Figures represent mid-range non-surgical specialist.

### 4. Dentist (Zahnarzt)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY → SELFEMPLOYEDINCOME (from ~32) |
| Starting age | 27 |
| Retirement age | 65 |
| Curve archetype | gamma_lognormal |
| Confidence | MEDIUM |

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|-------|-------|-------|-------|-------|-------|-------|-------|
| CHF/mo | 8,500 | 10,000 | 14,000 | 18,000 | 20,000 | 21,000 | 20,000 | 18,000 | 14,000 |

Sources: lohnanalyse.ch, ZHAW hourly wage study (79 CHF/hr avg, 88 at 35+). Practice owner income highly variable.

### 5. Pharmacist (Apotheker)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 27 |
| Retirement age | 65 |
| Curve archetype | logarithmic_saturation |
| Confidence | MEDIUM-HIGH |

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|
| CHF/mo | 7,200 | 7,600 | 8,000 | 8,400 | 8,600 | 8,800 | 8,900 | 8,800 | 8,700 |

Sources: GAV APODRO (responsible pharmacist 8,755/mo), medi-karriere.ch (entry 86,440/yr). Pharmacy owners earn CHF 12,000–20,000+/mo.

### 6. Physiotherapist

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 25 |
| Retirement age | 65 |
| Curve archetype | near_linear |
| Confidence | HIGH |

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|
| CHF/mo | 5,350 | 5,900 | 6,300 | 6,600 | 6,800 | 7,000 | 7,100 | 7,200 | 7,200 |

Sources: Lohnbuch 2025 (6,680 avg, ZH 7,185), medi-karriere.ch. Modest lifetime growth of ~35%.

### 7. Care Aide (FaGe)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 19 |
| Retirement age | 65 |
| Curve archetype | logarithmic_saturation |
| Confidence | HIGH |

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|------|
| CHF/mo | 4,400 | 4,550 | 4,700 | 4,850 | 5,000 | 5,100 | 5,200 | 5,250 | 5,300 | 5,300 | 5,300 |

Sources: Lohnbuch 2025 (FaGe 4,708 avg), medi-karriere.ch, jobs.ch. Quick saturation at low level; ~20% lifetime growth.

---

## Education professions (3 professions)

### 8. Primary Teacher (Primarlehrer)

| Field | Value |
|-------|-------|
| Employment type | CIVILSERVANT |
| Starting age | 25 |
| Retirement age | 65 |
| Curve archetype | step_function |
| Confidence | HIGH |

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|-------|-------|-------|-------|
| CHF/mo | 6,900 | 7,900 | 8,750 | 9,300 | 9,750 | 10,100 | 10,200 | 10,200 | 10,200 |

Sources: EDK Lohndatenerhebung (starting 82,535/yr, max 122,439/yr), Kanton Zürich Grundlöhne 2026 (Kat. III: Stufe 1 = 99,113 → Stufe 27 = 159,159). Zurich benchmark ~30% above these Swiss averages. Maximum reached after ~25 years of service.

### 9. Secondary Teacher (Sekundarlehrer Sek I)

| Field | Value |
|-------|-------|
| Employment type | CIVILSERVANT |
| Starting age | 27 |
| Retirement age | 65 |
| Curve archetype | step_function |
| Confidence | HIGH |

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|-------|-------|-------|-------|-------|-------|
| CHF/mo | 7,940 | 8,700 | 9,700 | 10,500 | 11,200 | 11,600 | 11,750 | 11,750 | 11,750 |

Sources: EDK (starting 95,277/yr, max 141,096/yr), Zurich Kat. IV scale. Gymnasiallehrer (Sek II) earn ~15% more: starting 8,940 → max 13,500 CHF/mo.

### 10. University Professor

| Field | Value |
|-------|-------|
| Employment type | CIVILSERVANT |
| Starting age | 38 (typical full professor appointment) |
| Retirement age | 65 |
| Curve archetype | concave_growth |
| Confidence | MEDIUM-HIGH |

| Age | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|-------|-------|-------|-------|-------|-------|-------|
| CHF/mo | 12,500 | 16,250 | 17,900 | 19,200 | 20,400 | 21,250 | 21,700 |

Sources: swissuniversities (weighted avg full professor 213,094/yr), ETH/EPFL range 224,785–295,777/yr, Glassdoor median 195,000/yr. Individually negotiated within Lohnklassen; not a step function. Age 35 = assistant professor track.

---

## Engineering and tech professions (5 professions)

All five engineering/tech professions follow the **concave_growth** archetype with EMPLOYEESALARY type, starting age 25 (ETH/FH graduates), and retirement at 65. Peak earnings occur around age 50–55 before a slight decline, consistent with the Swiss Engineering Salärstudie finding of ~1.2% annual growth until age 54.

### 11–15. Engineering/Tech summary table

| Age | Software Dev | Civil Eng | Mech Eng | Elec Eng | Data Analyst |
|-----|-------------|----------|---------|---------|-------------|
| 25 | 7,100 | 6,700 | 6,500 | 6,800 | 6,300 |
| 30 | 8,200 | 7,600 | 7,700 | 7,700 | 7,700 |
| 35 | 9,400 | 8,500 | 8,800 | 8,700 | 8,700 |
| 40 | 10,000 | 9,200 | 9,600 | 9,300 | 9,300 |
| 45 | 10,500 | 9,700 | 10,200 | 9,800 | 9,800 |
| 50 | 10,800 | 10,000 | 10,500 | 10,200 | 10,100 |
| 55 | 11,000 | 10,200 | 10,500 | 10,300 | 10,200 |
| 60 | 10,700 | 10,000 | 10,200 | 10,000 | 9,800 |
| 65 | 10,400 | 9,700 | 9,800 | 9,700 | 9,500 |

| # | Profession | Confidence |
|---|-----------|-----------|
| 11 | Software Developer | HIGH |
| 12 | Civil Engineer | HIGH |
| 13 | Mechanical Engineer | MEDIUM-HIGH |
| 14 | Electrical Engineer | MEDIUM-HIGH |
| 15 | Data Analyst | MEDIUM |

Sources: BFS LSE 2022 (IT sector median 9,412/mo), Swiss Engineering Salärstudie 2024/25 (median 123,500/yr), jobs.ch (7,000+ entries for SW dev), Glassdoor, talent.com. Software developers earn a persistent premium due to tech talent shortage. Data analysts have fewer age-specific data points as a newer profession.

---

## Finance and legal professions (7 professions)

### 16. Accountant (Buchhalter/Treuhänder)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 23 |
| Retirement age | 65 |
| Curve archetype | concave_growth |
| Confidence | MEDIUM-HIGH |

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|
| CHF/mo | 5,800 | 6,700 | 7,500 | 8,300 | 8,800 | 9,200 | 9,200 | 9,000 | 8,800 |

Sources: Robert Walters 2025 (Junior 70–80k, Senior 120–130k), Careerplus 2025 (median 92,693 Zurich), jobs.ch.

### 17. Bank Employee (Bankangestellte)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 22 |
| Retirement age | 65 |
| Curve archetype | concave_growth |
| Confidence | MEDIUM |

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|-------|-------|-------|-------|-------|
| CHF/mo | 5,800 | 7,200 | 8,500 | 9,800 | 10,800 | 11,500 | 11,500 | 11,000 | 10,500 |

Sources: BFS LSE 2022 (banking median 10,491/mo; upper Kader 15,571), Lohnbuch Schweiz. Enormous salary dispersion: retail clerk CHF 6,000 vs. senior investment banker CHF 300,000+. Figures represent typical mid-level career path. Bonuses averaged CHF 147,796 for upper Kader.

### 18. Financial Analyst

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 25 |
| Retirement age | 65 |
| Curve archetype | concave_growth |
| Confidence | MEDIUM-HIGH |

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|-------|-------|-------|-------|-------|-------|-------|
| CHF/mo | 7,500 | 9,200 | 10,800 | 12,000 | 13,000 | 13,500 | 13,500 | 13,000 | 12,500 |

Sources: jobs.ch (median 104,350/yr), Glassdoor Zurich (avg 110,500), SalaryExpert, talent.com (median 105,000).

### 19. Insurance Agent (Versicherungsberater)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 24 |
| Retirement age | 65 |
| Curve archetype | concave_growth |
| Confidence | MEDIUM |

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|-------|-------|------|------|
| CHF/mo | 5,500 | 6,500 | 7,500 | 8,500 | 9,500 | 10,000 | 10,000 | 9,500 | 9,000 |

Sources: lohnanalyse.ch (avg 97,411/yr; +59% age growth), jobs.ch (median 85,000), Glassdoor (avg 135,000 incl. high commissions). Income highly commission-dependent; base salary may be only CHF 4,000–5,000/mo with total compensation reaching CHF 10,000–16,000+.

### 20. Lawyer (Rechtsanwalt)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY → SELFEMPLOYEDINCOME |
| Starting age | 27 |
| Retirement age | 65 |
| Curve archetype | gamma_lognormal |
| Confidence | MEDIUM |

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|-------|-------|-------|-------|-------|-------|-------|
| CHF/mo | 4,500 | 8,500 | 10,500 | 13,000 | 15,500 | 18,000 | 19,000 | 18,000 | 15,000 |

Age 27 = Anwaltspraktikant (trainee). Sources: SAV/HSG study (employed avg 134,000/yr, self-employed 150,000/yr Unternehmerlohn), lohnanalyse.ch (avg 140,299/yr), Glassdoor (avg 160,000). Enormous range: sole practitioners ~CHF 10,000/mo vs. Zurich/Geneva top-tier partners CHF 30,000–50,000+.

### 21. Notary (Notar)

| Field | Value |
|-------|-------|
| Employment type | SELFEMPLOYEDINCOME (Latin cantons) / CIVILSERVANT (German cantons) |
| Starting age | 30 |
| Retirement age | 65 |
| Curve archetype | gamma_lognormal |
| Confidence | LOW-MEDIUM |

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|-------|-------|-------|-------|-------|-------|
| CHF/mo | 7,500 | 9,000 | 11,000 | 12,500 | 14,000 | 14,500 | 14,000 | 13,000 |

Sources: jobs.ch (avg 108,100/yr; 52 entries), lohnanalyse.ch. Huge cantonal variation between self-employed Latin-canton notaries (fee-based, tied to real estate) and German-canton Amtsnotare (fixed civil servant salary).

### 22. Judge (Richter)

| Field | Value |
|-------|-------|
| Employment type | CIVILSERVANT |
| Starting age | 40 (mid-career appointment) |
| Retirement age | 65 |
| Curve archetype | step_function |
| Confidence | MEDIUM |

| Age | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|-------|-------|-------|-------|-------|-------|
| CHF/mo | 14,500 | 15,500 | 17,000 | 18,500 | 19,500 | 19,500 |

Sources: Federal court judges earn CHF 365,000/yr (30,417/mo); Bundesstrafgericht/Bundesverwaltungsgericht CHF 234,053/yr (LK 33). Cantonal Bezirksrichter ~CHF 155,000–175,000/yr. No entry at age 25 — judges are elected mid-career after 10–15+ years legal practice.

---

## Trades and construction (6 professions)

All trades professions use EMPLOYEESALARY type and begin at age 19 (EFZ completion). Key structural feature: GAV/CCT collective agreements set legally binding minimum wages. The Bauhauptgewerbe LMV is one of Switzerland's most important collective agreements, providing construction workers with **CHF 5,250–6,400/mo** minimum depending on qualification.

### 23–28. Trades summary table

| Age | Electrician | Plumber | Carpenter | Painter | Mason | HVAC Tech |
|-----|-----------|---------|----------|---------|-------|----------|
| 19 | 4,650 | 4,100 | 4,700 | 4,200 | 5,000 | 4,100 |
| 22 | 5,000 | 4,600 | 5,100 | 4,600 | 5,700 | 4,700 |
| 25 | 5,400 | 5,000 | 5,450 | 4,900 | 6,100 | 5,200 |
| 30 | 5,800 | 5,400 | 5,800 | 5,200 | 6,400 | 5,600 |
| 35 | 6,100 | 5,700 | 6,100 | 5,450 | 6,600 | 6,000 |
| 40 | 6,300 | 5,900 | 6,300 | 5,600 | 6,700 | 6,300 |
| 45 | 6,400 | 5,950 | 6,350 | 5,650 | 6,600 | 6,400 |
| 50 | 6,350 | 5,850 | 6,200 | 5,550 | 6,400 | 6,300 |
| 55 | 6,200 | 5,700 | 6,050 | 5,350 | 6,100 | 6,100 |
| 60 | 6,100 | 5,500 | 5,900 | 5,100 | 5,800 | 5,900 |
| 65 | 5,900 | 5,300 | 5,700 | 4,800 | — | 5,700 |

| # | Profession | Curve | Retirement | Confidence |
|---|-----------|-------|-----------|-----------|
| 23 | Electrician | logarithmic_saturation | 65 | MEDIUM-HIGH |
| 24 | Plumber | logarithmic_saturation | 65 | MEDIUM-HIGH |
| 25 | Carpenter | logarithmic_saturation | 65 | HIGH |
| 26 | Painter | hump_shaped | 63 (VRM) | MEDIUM |
| 27 | Mason/Bricklayer | hump_shaped | 60 (FAR) | HIGH |
| 28 | HVAC Technician | logarithmic_saturation | 65 | MEDIUM-HIGH |

**Early retirement schemes**: Masons benefit from FAR (Flexibler Altersrücktritt) at age 60 with max pension CHF 6,048/mo. Painters have VRM (Vorruhestandsmodell) enabling full retirement ~2 years before AHV age (~63). HVAC/Plumber (suissetec GAV) and Electricians have no industry-specific early retirement. Masons earn the highest GAV minimums but have the strongest physical decline curve.

Sources: GAV Holzbau 2024 official wage tables, LMV Bauhauptgewerbe (SBV: Maurer 3+yrs = 6,400/mo), suissetec GAV Gebäudetechnik, GAV Maler/Gipser, jobs.ch, lohnanalyse.ch.

---

## Public service professions (7 professions)

Public sector salaries follow cantonal/federal **Lohnklassen** (salary classes) with **Erfahrungsstufen** (experience steps). Employees typically start at 65–75% of maximum and advance 1.5–2.5% annually, reaching maximum after 12–20 years.

### 29. Police Officer

| Field | Value |
|-------|-------|
| Employment type | CIVILSERVANT |
| Starting age | 25 |
| Retirement age | 60 (early retirement common) |
| Curve archetype | step_function |
| Confidence | MEDIUM-HIGH |

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|
| CHF/mo | 6,200 | 7,150 | 7,800 | 8,500 | 9,000 | 9,400 | 9,750 | 9,750 |

Sources: Kapo Zürich official (5,892–6,866 during school), watson.ch, jobs.ch (avg 93,000–98,000/yr). Most retire by 60–62. Shift/weekend allowances add CHF 200–500/mo.

### 30. Firefighter (Professional)

| Field | Value |
|-------|-------|
| Employment type | CIVILSERVANT |
| Starting age | 25 |
| Retirement age | 58 |
| Curve archetype | step_function |
| Confidence | MEDIUM |

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|------|------|------|------|------|------|------|
| CHF/mo | 5,250 | 5,850 | 6,600 | 7,150 | 7,600 | 8,000 | 8,150 |

Only ~800–1,000 professional firefighters in Switzerland (8 cities). Most Swiss firefighters are militia. Sources: lohncheck.ch (avg 7,000/mo), Glassdoor (89,065–96,490/yr), Lohnspiegel.

### 31. Military Professional (Berufsoffizier)

| Field | Value |
|-------|-------|
| Employment type | CIVILSERVANT |
| Starting age | 28 |
| Retirement age | 63 |
| Curve archetype | step_function |
| Confidence | HIGH (framework) / MEDIUM (age mapping) |

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|-------|-------|-------|-------|-------|-------|
| CHF/mo | 8,250 | 9,750 | 11,250 | 12,500 | 13,750 | 15,000 | 15,500 |

Based on EPA/admin.ch federal Lohntabelle 2025 (38 Lohnklassen). Function levels range from Hptm (LK 18, max 9,293/mo) through Brigadier+ (LK 31+, 17,404+/mo). Figures represent typical officer career.

### 32. Postal Worker (Post CH)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 21 |
| Retirement age | 65 |
| Curve archetype | near_linear |
| Confidence | MEDIUM-HIGH |

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| CHF/mo | 4,350 | 4,650 | 5,000 | 5,250 | 5,500 | 5,700 | 5,850 | 5,950 | 5,950 | 5,950 |

Sources: syndicom.ch (GAV minimum 2026: 55,738/yr = 4,288/mo ×13), transfair.ch, lohnanalyse.ch (avg 60,695/yr).

### 33. Municipal Clerk (Gemeindeangestellte)

| Field | Value |
|-------|-------|
| Employment type | CIVILSERVANT |
| Starting age | 21 |
| Retirement age | 65 |
| Curve archetype | step_function |
| Confidence | MEDIUM |

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| CHF/mo | 4,700 | 5,050 | 5,500 | 5,900 | 6,300 | 6,600 | 6,850 | 6,900 | 6,900 | 6,900 |

Sources: lohnanalyse.ch (avg 73,204/yr), lohncheck.ch (avg 5,000/mo). Broad range due to heterogeneous roles; figures represent typical Sachbearbeiter/in.

### 34. Train Conductor (SBB Kundenbegleiter)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 25 |
| Retirement age | 65 |
| Curve archetype | near_linear |
| Confidence | MEDIUM-HIGH |

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|
| CHF/mo | 5,150 | 5,500 | 5,800 | 6,250 | 6,450 | 6,700 | 6,850 | 6,850 | 6,850 |

Sources: Blick Lohnbuch (40-yr-old = 6,154 base + 350 shift = 6,500), oev-jobs.ch, jobs.ch (avg 65,650/yr). Perks include free GA 2nd class worth ~CHF 3,860/yr.

### 35. Bus Driver

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 27 |
| Retirement age | 65 |
| Curve archetype | near_linear |
| Confidence | MEDIUM |

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|
| CHF/mo | 4,750 | 5,200 | 5,500 | 5,700 | 5,850 | 5,950 | 6,000 | 6,000 | 6,000 |

Sources: busfahrer-jobs.ch (start 4,500, avg 5,500), PostAuto avg 68,191/yr (jobs.ch). Many career changers; later start typical.

---

## Hospitality, services, transport, and media (7 professions)

These professions include Switzerland's lowest-paid workers. The **BFS LSE 2024** confirms hospitality sector median at just **CHF 4,601/mo** — only 65% of the national median. Nearly half (47.8%) of gastronomy jobs are classified as "Tieflohn" (low-wage).

### 36. Chef/Cook (Koch)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 19 |
| Retirement age | 65 |
| Curve archetype | near_linear |
| Confidence | MEDIUM-HIGH |

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|------|
| CHF/mo | 4,200 | 4,400 | 4,550 | 4,760 | 4,950 | 5,100 | 5,250 | 5,350 | 5,300 | 5,200 | 5,100 |

Sources: L-GAV Gastgewerbe 2025 (EFZ minimum 4,519), lohnrechner.ch (4,760 at age 30 — specific data point), jobs.ch (avg 57,179/yr). L-GAV minimums are effectively actual wages for many.

### 37. Hotel Receptionist

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 20 |
| Retirement age | 65 |
| Curve archetype | near_linear |
| Confidence | MEDIUM |

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| CHF/mo | 4,100 | 4,550 | 4,700 | 4,900 | 5,050 | 5,150 | 5,100 | 5,000 | 4,900 | 4,800 |

Sources: L-GAV Gastgewerbe, Lohnspiegel.org (start 3,973–5,409), jobs.ch (avg 59,065/yr), Randstad.

### 38. Hairdresser (Coiffeur)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 19 |
| Retirement age | 60 |
| Curve archetype | near_linear |
| Confidence | MEDIUM |

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| CHF/mo | 3,600 | 3,750 | 3,850 | 3,950 | 4,050 | 4,150 | 4,200 | 4,200 | 4,100 | 4,000 |

Among the **lowest-paid professions in Switzerland**. GAV Coiffeur 2025 minimum: CHF 4,000/mo (1st year EFZ), rising to 4,190 (3rd year), 4,460 by 2027. Sources: GAV Coiffeurgewerbe, lohnanalyse.ch (avg 44,507/yr). Lifetime growth only ~17%.

### 39. Retail Salesperson (Detailhandelsangestellte)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 19 |
| Retirement age | 65 |
| Curve archetype | near_linear |
| Confidence | MEDIUM-HIGH |

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|------|
| CHF/mo | 4,000 | 4,250 | 4,400 | 4,600 | 4,850 | 5,050 | 5,200 | 5,300 | 5,250 | 5,150 | 5,050 |

Sources: BFS LSE 2024 (retail median 5,095), Migros minimum 4,300, Coop 4,200, Lidl 4,360. Moderate growth anchored by major employer GAVs.

### 40. Truck Driver (Lastwagenfahrer)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 22 |
| Retirement age | 65 |
| Curve archetype | near_linear |
| Confidence | MEDIUM |

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| CHF/mo | 4,400 | 4,750 | 5,050 | 5,300 | 5,500 | 5,600 | 5,650 | 5,600 | 5,450 | 5,300 |

Sources: lohncheck.ch (median 4,698), lohnanalyse.ch (avg 59,029/yr), jobs.ch (avg 62,288/yr). Minimum age 21 for Cat. C license; specializations (Gefahrgut, international) pay more.

### 41. Journalist

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 25 |
| Retirement age | 65 |
| Curve archetype | concave_growth |
| Confidence | MEDIUM |

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|
| CHF/mo | 5,800 | 6,500 | 7,000 | 7,400 | 7,700 | 7,900 | 7,800 | 7,500 | 7,200 |

Sources: lohnanalyse.ch (avg 77,975/yr; older 97,500/yr), jobs.ch (avg 88,000/yr), Lohnspiegel. Declining industry with restructuring pressure from age 50+.

### 42. Graphic Designer (Grafiker)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 21 |
| Retirement age | 65 |
| Curve archetype | concave_growth |
| Confidence | MEDIUM |

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| CHF/mo | 4,300 | 4,700 | 5,200 | 5,600 | 5,900 | 6,200 | 6,400 | 6,300 | 6,100 | 5,900 |

Sources: SGD (minimum CHF 4,200 after EFZ), jobs.ch (avg 68,903/yr), Glassdoor (median 80,000). UX/UI digital skills increasingly command premium over traditional print design.

---

## Management and self-employed professions (8 professions)

### 43. Project Manager

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 27 |
| Retirement age | 65 |
| Curve archetype | concave_growth |
| Confidence | MEDIUM-HIGH |

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|-------|-------|-------|-------|
| CHF/mo | 6,500 | 7,700 | 8,500 | 9,200 | 9,800 | 10,200 | 10,400 | 10,300 | 10,000 |

Sources: jobs.ch (12,441 entries, avg 97,870/yr), talent.com (median 102,500), lohnanalyse.ch.

### 44. HR Manager (Personalleiter)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 30 |
| Retirement age | 65 |
| Curve archetype | concave_growth |
| Confidence | MEDIUM-HIGH |

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|-------|-------|-------|-------|-------|-------|
| CHF/mo | 8,000 | 9,500 | 10,800 | 11,800 | 12,500 | 12,800 | 12,500 | 12,000 |

Sources: Careerplus study (HR-Leiter top 180,000/yr), lohnanalyse.ch (avg 113,184/yr), jobs.ch, Glassdoor (Leiter HR avg 133,134/yr).

### 45. Quality Controller (Qualitätsmanager)

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 25 |
| Retirement age | 65 |
| Curve archetype | concave_growth |
| Confidence | MEDIUM-HIGH |

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|
| CHF/mo | 5,700 | 6,500 | 7,500 | 8,200 | 8,800 | 9,200 | 9,500 | 9,300 | 9,000 |

Sources: jobs.ch (4,665 entries, avg 85,643/yr), lohnanalyse.ch (avg 90,263; +47% age growth), Adorio (experience progression).

### 46. CEO/SME Director (Geschäftsführer KMU)

| Field | Value |
|-------|-------|
| Employment type | SELFEMPLOYEDINCOME |
| Starting age | 35 |
| Retirement age | 67 |
| Curve archetype | gamma_lognormal |
| Confidence | MEDIUM |

| Age | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|-------|-------|-------|-------|-------|-------|-------|
| CHF/mo | 10,000 | 13,000 | 15,000 | 16,500 | 17,000 | 16,000 | 14,500 |

Figures represent typical KMU director (10–50 employees). Micro-enterprise owners (<10) earn 20–40% less; larger SME directors (100–250 employees) earn 40–80% more. Kienbaum Kadersalärstudie reports CHF 324,000/yr median for all sizes. Sources: lohnanalyse.ch (avg 176,842/yr), indeed.ch, Kienbaum/Handelszeitung.

### 47. Architect

| Field | Value |
|-------|-------|
| Employment type | EMPLOYEESALARY |
| Starting age | 26 |
| Retirement age | 65 |
| Curve archetype | concave_growth |
| Confidence | MEDIUM-HIGH |

| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|-------|------|------|
| CHF/mo | 5,200 | 6,200 | 7,200 | 8,000 | 8,800 | 9,500 | 10,000 | 9,800 | 9,500 |

Sources: SIA Lohnerhebung 2017 (11,482 salaries, avg 100,049/yr), jobs.ch (avg 81,330/yr), Chefarchitekt avg 143,267/yr. Notable gender pay gap in architecture.

### 48. Real Estate Agent (Immobilienmakler)

| Field | Value |
|-------|-------|
| Employment type | SELFEMPLOYEDINCOME |
| Starting age | 28 |
| Retirement age | 65 |
| Curve archetype | gamma_lognormal |
| Confidence | LOW-MEDIUM |

| Age | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|-------|-------|-------|------|------|
| CHF/mo | 4,500 | 6,000 | 7,500 | 9,000 | 10,000 | 10,500 | 10,000 | 9,000 | 7,500 |

Commission-based with extreme variance. Sources: Betterhomes (professionals 10,000–13,000/mo), jobs.ch (avg 78,000/yr), lohnanalyse.ch (avg 88,477/yr). Bottom quartile earns CHF 50,000–60,000/yr while top performers exceed 200,000.

### 49. Independent Consultant (Unternehmensberater)

| Field | Value |
|-------|-------|
| Employment type | SELFEMPLOYEDINCOME |
| Starting age | 30 |
| Retirement age | 67 |
| Curve archetype | gamma_lognormal |
| Confidence | LOW-MEDIUM |

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|-------|-------|-------|-------|-------|-------|-------|
| CHF/mo | 8,000 | 11,000 | 13,500 | 15,000 | 15,500 | 15,000 | 13,000 | 10,000 |

Sources: lohnanalyse.ch (avg 135,813/yr), Glassdoor (avg 120,000/yr), Statista/BFS 2022 (consulting median 10,953/mo). Generalist solo consultants earn 30–50% less; top specialists 50–100%+ more.

### 50. Farmer (Landwirt)

| Field | Value |
|-------|-------|
| Employment type | SELFEMPLOYEDINCOME |
| Starting age | 23 |
| Retirement age | 67 |
| Curve archetype | near_linear |
| Confidence | HIGH |

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|
| CHF/mo | 3,500 | 4,200 | 4,800 | 5,200 | 5,500 | 5,500 | 5,300 | 5,000 | 4,500 |

Figures include Direktzahlungen (subsidies avg CHF 78,900/farm). Official Agroscope data: agricultural Arbeitsverdienst per family worker CHF 59,100/yr; total Gesamteinkommen (incl. off-farm) CHF 115,700/yr. Valley farms earn 83% of comparison wage; mountain farms only 55%. Income depends primarily on farm size/type, not age. Sources: Agrarbericht 2025, Agroscope, BLW.

---

## How Swiss income trajectories differ from Belgian ones

This section provides the key calibration differences for adapting a Belgian ICM to Swiss parameters.

### The indexation gap drives fundamentally different real-wage dynamics

Belgium's automatic wage indexation to the health price index means salaries mechanically track inflation, producing **2–3% nominal annual growth** from indexation alone. Switzerland has **no automatic indexation** — wages are negotiated individually or via GAV, yielding only **~1.0% nominal annual growth** over the last two decades. During the 2022–2023 inflation spike, Belgian wages rose 9–10% automatically while Swiss real wages fell. Over a 40-year career, this compounds dramatically: Belgian cumulative real wage protection far exceeds Switzerland's, despite Swiss absolute salary levels being 1.5–2× higher.

### Barema vs. Lohnklassen create different curve shapes

Belgian civil servants follow a **barème system** with 4 levels (A–D), each containing classes and automatic seniority steps providing **1.5–3% annual increases** for 20+ years, yielding **50–80% career growth** from seniority alone (before indexation). Swiss Lohnklassen provide similar step functions but with slower progression (1.5–2.5% annually for 12–20 years) and **no indexation on top**. Belgian public-sector curves are therefore steeper and more linear over the first 20 years, while Swiss curves are more concave with earlier flattening.

For private-sector white-collar workers, the structural difference is less pronounced but still material. Belgian employers face the **wage norm** (loonnorm) restricting above-indexation increases, creating uniform trajectories. Swiss private-sector wages are market-determined with more individual variance.

### Starting salary ratio narrows over career

Swiss graduate starting salaries run **1.8–2.0×** Belgian equivalents (CHF 5,500–6,500/mo vs. €2,500–3,500/mo). By mid-career (age 40–45), the ratio narrows to **~1.5–1.7×** due to Belgium's steeper growth from indexation plus seniority. By late career (55–60), it reaches **~1.3–1.5×**. However, Switzerland's dramatically lower effective tax burden (25–32% vs. 45–50% marginal rates) means the **net purchasing power gap remains large** throughout.

### Social contribution structures differ significantly

Belgian employees pay a flat **13.07%** global social security contribution covering all risks, while Swiss employees face a multi-component system totaling **11–17%** depending on age (rising BVG contributions). Belgian employer contributions are dramatically higher at **25–45%+** versus Swiss **12–18%**, explaining part of the gross wage differential. For ICM calibration, the age-dependent Swiss BVG schedule (7/10/15/18%) creates a rising effective deduction rate that has no Belgian equivalent.

### Curve archetype mapping between models

| Belgian archetype | Swiss equivalent | Key adjustment |
|------------------|-----------------|---------------|
| Barème civil servant (steep, linear) | step_function (slower, concave) | Reduce slope by ~30%, cap growth earlier |
| Indexed private sector | concave_growth | Remove indexation component; flatten late-career |
| Self-employed liberal | gamma_lognormal | Similar shape but higher absolute levels |
| Blue-collar indexed | logarithmic_saturation | Remove indexation; same basic shape |

---

## Methodology, confidence framework, and caveats

### Data source hierarchy and reliability

All salary figures are **gross monthly CHF** including pro-rata 13th month salary (annual ÷ 12). For self-employed professions, figures represent net business income before personal taxes and social contributions.

**Tier 1 sources (HIGH confidence)**: BFS Lohnstrukturerhebung 2022/2024 (1.7M employees surveyed), official cantonal Lohnklassen/salary scales (Zurich, Bern, federal), GAV collective agreement wage tables (Holzbau, LMV Bauhauptgewerbe, suissetec, L-GAV Gastgewerbe, Coiffeur), EPA federal salary table, Agroscope farm accounting data, FMH/BAG physician income studies.

**Tier 2 sources (MEDIUM-HIGH)**: jobs.ch (largest Swiss salary database, 1,000–12,000 entries per profession), Swiss Engineering Salärstudie (2,327 respondents), SIA Lohnerhebung, Robert Walters/Careerplus/Michael Page salary studies, Lohnbuch Schweiz 2025 (cantonal labor office publication).

**Tier 3 sources (MEDIUM)**: lohnanalyse.ch, lohncheck.ch, talent.com (user-submitted, potential younger-skew bias), Glassdoor Switzerland (varying sample sizes from 17 to 176 entries), Lohnspiegel.org.

### Key methodological limitations

Age-specific salary curves are **constructed from cross-sectional data** — different people at different ages surveyed at one point in time — not longitudinal tracking of individuals over careers. This means curves reflect both true aging/experience effects and cohort effects.

Swiss salary data typically provides experience-based or age-band brackets rather than exact age points. Individual age data points were **interpolated** from known bracket boundaries, GAV step tables, and cross-source triangulation.

**Self-employed income** (doctors after 35, dentists, lawyers, CEO/SME, consultants, farmers, real estate agents) is structurally different from employed salary: it includes business profits, is net of practice/business costs, and has no 13th month convention. Comparability with employed salaries requires caution.

**Cantonal variation** of 15–25% around these national-average figures means any single canton's data could differ materially. The dataset uses national averages; apply the cantonal factors above for canton-specific modeling.

### Curve archetype distribution across the 50 professions

| Archetype | Count | Professions |
|-----------|-------|------------|
| step_function | 8 | Primary teacher, secondary teacher, police, firefighter, military, municipal clerk, judge, postal worker (borderline) |
| logarithmic_saturation | 6 | Nurse, pharmacist, care aide, electrician, plumber, carpenter, HVAC technician |
| concave_growth | 18 | Software dev, civil eng, mech eng, elec eng, data analyst, accountant, bank employee, financial analyst, insurance agent, project manager, HR manager, quality controller, architect, journalist, graphic designer, professor, train conductor (borderline) |
| gamma_lognormal | 9 | GP, specialist doctor, dentist, lawyer, notary, CEO/SME, real estate agent, independent consultant |
| hump_shaped | 2 | Painter, mason/bricklayer |
| near_linear | 9 | Physiotherapist, cook, hotel receptionist, hairdresser, retail salesperson, truck driver, bus driver, farmer, postal worker |

This dataset provides the empirical foundation for calibrating Swiss ICM income trajectories. The combination of high absolute wage levels, absent indexation, age-dependent social contributions, and enormous cantonal variation makes Switzerland structurally distinct from Belgium's indexed barema model. The 50-profession dataset with 8–11 age data points each should enable robust curve fitting for all six archetype categories.