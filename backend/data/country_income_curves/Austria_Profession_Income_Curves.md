# Austrian Profession Income Dataset for ICM Lifecycle Simulator

Austria's **98% Kollektivvertrag coverage** makes it one of the most structured salary environments in Europe, enabling precise lifecycle income modeling across 51 professions. This dataset provides gross monthly anchor points (paid **14 times per year**), employment types, career start/retirement ages, income curve shapes, and ISCO-08 codes — all at 2024/2025 price levels. The data draws from official KV tables (WKÖ), GÖD civil servant salary tables, Statistik Austria earnings surveys, AMS Berufsinformationen, Pharmazeutische Gehaltskasse, and salary platforms (gehalt.at, stepstone.at, jobted.at).

---

## Austrian structural parameters for the model

**National wage benchmarks (2024/2025):** The median gross monthly salary across all employees is **€2,717** (14×), rising to **€3,679** for full-time full-year workers. The mean gross monthly is **€3,101** (14×). Civil servants (Beamte) earn a median of **€4,991/month** (14×), while blue-collar workers (Arbeiter) earn a median of **€2,957/month** full-time.

**The 14-month payment system (Sonderzahlungen):** Nearly all Austrian workers receive 14 salary payments per year — 12 regular monthly payments plus Urlaubsgeld (June) and Weihnachtsgeld (November/December), each equal to one full monthly gross. These Sonderzahlungen enjoy preferential taxation at a **flat 6% rate** (after a €620 Freibetrag) under §67 EStG, making the net benefit substantial. **All anchor points in this dataset represent the standard monthly gross figure paid 14× per year.** To convert to a 12-month equivalent for the model: multiply by 14/12 = 1.1667. For self-employed professions that do not receive Sonderzahlungen, figures are stated on a 12-month basis (annual ÷ 12) and marked accordingly.

**Retirement ages:** Statutory Regelpensionsalter is **65 for men** and currently 60 for women (harmonizing to 65 by 2033). Effective average retirement ages are **62.4 (men)** and **60.4 (women)**. Early retirement via Korridorpension is possible from age 62 (rising to 63 by 2029) with 40+ contribution years, with a 5.1% annual deduction. Schwerarbeiterpension allows retirement from 60 with 45 years.

**Social security:** Employee contributions total **18.07%** of gross (PV 10.25%, KV 3.87%, ALV 2.95%, WBF 0.50%, AK 0.50%). Employer contributions total ~**21%** plus levies. The Höchstbeitragsgrundlage (SV ceiling) is **€6,450/month** (2025). "Gross salary" means before employee deductions, after employer contributions — the standard Austrian convention.

**Regional wage differences:** Vienna leads with a full-time median of ~€59,000/year, followed by Vorarlberg and Salzburg. Burgenland and Kärnten trail at ~€51,800–52,500. The Wien premium over the lowest Bundesland is approximately **12–14%**.

**KV wage indexation:** Annual KV rounds (Herbstlohnrunde) follow the Benya Formula: rolling 12-month CPI inflation + productivity share. The Metallindustrie KV sets the benchmark. Recent results: **+9.15%** (2024), **+4.8%** (2025), **+1.41%** (2026, crisis round). KV coverage is 98% — the highest worldwide.

**Civil servant system (Beamte):** The Gehaltsgesetz (GehG) defines Verwendungsgruppen (A1–A7 for admin, E1–E2 for police, M for military, R for judges, pd for teachers) with 17–19 Gehaltsstufen each, advancing biennially. The 2015 Besoldungsreform replaced the age-discriminatory Vorrückungsstichtag with Besoldungsdienstalter (BDA). Funktionszulagen add €46–€4,500/month depending on role.

---

## Master summary table: all 51 professions

| # | id | Name (DE) | Employment Type | Start Age | Retirement Age | Curve Type | ISCO-08 |
|---|---|---|---|---|---|---|---|
| 1 | nurse | Diplomierte Gesundheits- und Krankenpflegeperson (DGKP) | EMPLOYEESALARY | 23 | 62 | logarithmic | 2221 |
| 2 | care_aide | Pflegeassistenz | EMPLOYEESALARY | 20 | 62 | logarithmic | 5321 |
| 3 | gp | Allgemeinmediziner / Hausarzt | SELFEMPLOYEDINCOME | 29 | 65 | gamma | 2211 |
| 4 | specialist_doctor | Facharzt (hospital-employed) | EMPLOYEESALARY | 33 | 65 | concave | 2212 |
| 5 | pharmacist | Apotheker | EMPLOYEESALARY | 27 | 65 | piecewise_linear | 2262 |
| 6 | physiotherapist | Physiotherapeut | EMPLOYEESALARY | 22 | 63 | logarithmic | 2264 |
| 7 | dentist | Zahnarzt | SELFEMPLOYEDINCOME | 27 | 65 | gamma | 2261 |
| 8 | primary_teacher | Volksschullehrer (pd) | CIVILSERVANT | 24 | 65 | piecewise_linear | 2341 |
| 9 | secondary_teacher | AHS/BHS Lehrer (pd) | CIVILSERVANT | 25 | 65 | piecewise_linear | 2330 |
| 10 | university_professor | Universitätsprofessor | EMPLOYEESALARY | 40 | 65 | piecewise_linear | 2310 |
| 11 | lawyer | Rechtsanwalt | SELFEMPLOYEDINCOME | 25 | 65 | gamma | 2611 |
| 12 | notary | Notar | SELFEMPLOYEDINCOME | 35 | 65 | gamma | 2611 |
| 13 | judge | Richter | CIVILSERVANT | 28 | 65 | piecewise_linear | 2612 |
| 14 | accountant | Buchhalter | EMPLOYEESALARY | 23 | 65 | concave | 3313 |
| 15 | tax_advisor | Steuerberater | SELFEMPLOYEDINCOME | 25 | 65 | gamma | 2411 |
| 16 | financial_analyst | Finanzanalyst | EMPLOYEESALARY | 24 | 65 | concave | 2413 |
| 17 | bank_employee | Bankangestellter | EMPLOYEESALARY | 22 | 63 | piecewise_linear | 3312 |
| 18 | hr_manager | Personalleiter / HR Manager | EMPLOYEESALARY | 25 | 65 | concave | 1212 |
| 19 | marketing_manager | Marketing Manager | EMPLOYEESALARY | 24 | 65 | concave | 1221 |
| 20 | project_manager | Projektmanager | EMPLOYEESALARY | 26 | 65 | concave | 2421 |
| 21 | journalist | Journalist / Redakteur | EMPLOYEESALARY | 24 | 63 | piecewise_linear | 2642 |
| 22 | architect | Architekt | EMPLOYEESALARY | 25 | 65 | concave | 2161 |
| 23 | real_estate_agent | Immobilienmakler | SELFEMPLOYEDINCOME | 23 | 65 | gamma | 3334 |
| 24 | consultant | Unternehmensberater | SELFEMPLOYEDINCOME | 27 | 65 | gamma | 2421 |
| 25 | civil_engineer | Bauingenieur | EMPLOYEESALARY | 24 | 65 | concave | 2142 |
| 26 | mechanical_engineer | Maschinenbauingenieur | EMPLOYEESALARY | 24 | 65 | concave | 2144 |
| 27 | electrical_engineer | Elektroingenieur | EMPLOYEESALARY | 24 | 65 | concave | 2151 |
| 28 | software_developer | Softwareentwickler | EMPLOYEESALARY | 24 | 65 | concave | 2512 |
| 29 | it_support | IT-Techniker / Systemadministrator | EMPLOYEESALARY | 21 | 65 | logarithmic | 3511 |
| 30 | bricklayer | Maurer / Hochbauer | EMPLOYEESALARY | 19 | 60 | hump | 7112 |
| 31 | electrician | Elektriker / Elektrotechniker | EMPLOYEESALARY | 19 | 62 | logarithmic | 7411 |
| 32 | plumber | Installateur (Gas/Wasser/Heizung) | EMPLOYEESALARY | 19 | 62 | logarithmic | 7126 |
| 33 | carpenter | Tischler | EMPLOYEESALARY | 18 | 62 | hump | 7115 |
| 34 | hvac_technician | Kälte- und Klimatechniker | EMPLOYEESALARY | 19 | 62 | logarithmic | 7127 |
| 35 | painter | Maler und Anstreicher | EMPLOYEESALARY | 18 | 62 | hump | 7131 |
| 36 | police_officer | Polizist (Exekutivdienst E2b) | CIVILSERVANT | 21 | 62 | piecewise_linear | 5412 |
| 37 | firefighter | Berufsfeuerwehrmann | CIVILSERVANT | 21 | 60 | piecewise_linear | 5411 |
| 38 | military | Berufssoldat / Unteroffizier | CIVILSERVANT | 20 | 62 | piecewise_linear | 0210 |
| 39 | government_clerk | Verwaltungsbeamter (A3) | CIVILSERVANT | 22 | 65 | piecewise_linear | 3343 |
| 40 | postal_worker | Post-Angestellter | EMPLOYEESALARY | 19 | 63 | piecewise_linear | 4412 |
| 41 | truck_driver | LKW-Fahrer / Berufskraftfahrer | EMPLOYEESALARY | 20 | 62 | logarithmic | 8332 |
| 42 | train_driver | Lokführer / Triebfahrzeugführer (ÖBB) | EMPLOYEESALARY | 23 | 62 | logarithmic | 8311 |
| 43 | bus_driver | Busfahrer / Buslenker | EMPLOYEESALARY | 22 | 62 | logarithmic | 8331 |
| 44 | warehouse_worker | Lagerarbeiter | EMPLOYEESALARY | 18 | 63 | linear | 9321 |
| 45 | retail_salesperson | Einzelhandelskauffrau/-mann | EMPLOYEESALARY | 18 | 63 | linear | 5223 |
| 46 | hotel_receptionist | Rezeptionist | EMPLOYEESALARY | 19 | 63 | logarithmic | 4224 |
| 47 | chef | Koch / Köchin | EMPLOYEESALARY | 18 | 60 | hump | 5120 |
| 48 | hairdresser | Friseur | EMPLOYEESALARY | 18 | 63 | linear | 5141 |
| 49 | waiter | Kellner | EMPLOYEESALARY | 18 | 62 | linear | 5131 |
| 50 | farmer | Landwirt / Bauer | SELFEMPLOYEDINCOME | 22 | 65 | gamma | 6130 |
| 51 | factory_worker | Fabrikarbeiter / Produktionsmitarbeiter | EMPLOYEESALARY | 18 | 62 | logarithmic | 8211 |

---

## Detailed anchor point data by profession

All employed/civil servant figures are **gross monthly EUR paid 14×/year**. Self-employed figures are **gross monthly on a 12-month basis** (annual income before personal income tax, after business expenses, ÷ 12) — marked with *(12×)*.

### Healthcare

**1. Nurse (DGKP)** — KV SWÖ VWG 7 / hospital KVs

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,900 | 3,100 | 3,400 | 3,650 | 3,850 | 4,000 | 4,150 | 4,300 | 4,450 |

Data source: SWÖ-KV 2025 VWG 7 (€2,997 entry → €4,286 at 35+ years). Anchors include typical hospital Zulagen. Curve notes: Biennial KV step advances; steady growth flattening after ~25 years service.

**2. Care aide (Pflegeassistenz)** — KV SWÖ VWG 5

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,500 | 2,700 | 2,900 | 3,050 | 3,150 | 3,250 | 3,350 | 3,450 | 3,550 |

Data source: SWÖ-KV 2025 VWG 5 (€2,609 → €3,566). Curve notes: Modest biennial steps, significant plateau after ~25 years.

**3. General practitioner / Hausarzt** *(12× self-employed from age 30)*

| Age | 27 | 29 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 4,200 | 4,800 | 5,000 | 7,000 | 8,000 | 8,500 | 8,500 | 8,000 | 7,500 |

Data source: ÖGK Kassenarzt revenue data; praktischarzt.at. Ages 27–29 are employed hospital training (14×). From age 30, self-employed Kassenpraxis (12×). Curve notes: Steep rise to established practice, plateau 45–50, gradual wind-down.

**4. Specialist doctor / Facharzt (hospital-employed)**

| Age | 26 | 28 | 30 | 33 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| EUR | 4,200 | 5,000 | 5,500 | 7,000 | 7,500 | 8,500 | 9,500 | 10,500 | 11,000 | 11,500 |

Data source: AKH Wien Gehaltsschema 2025; Ärztekammer OÖ tables. Includes typical Zulagen but moderate Nachtdienste. Curve notes: Strong sustained growth through Assistenzarzt → Facharzt → Oberarzt progression.

**5. Pharmacist (Apotheker)** — Pharmazeutische Gehaltskasse

| Age | 26 | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 3,100 | 5,265 | 5,594 | 5,953 | 6,459 | 7,012 | 7,669 | 8,094 | 8,280 |

Data source: Pharmazeutische Gehaltskasse Gehaltsschema 2026 (official 18-step table). Total includes base + €1,666 Ausgleichszulage. Curve notes: Highly predictable biennial steps; 36-year career to max step. Age 26 = Aspirantenjahr (training year).

**6. Physiotherapist**

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,700 | 2,850 | 3,150 | 3,400 | 3,550 | 3,700 | 3,800 | 3,900 | 4,000 |

Data source: SWÖ-KV 2025 VWG 8 (€3,264 → €4,860); WKO KV Ambulatorien. Blended median across employer types. Curve notes: Steady modest growth; SWÖ employers pay significantly above private Ambulatorien.

**7. Dentist / Zahnarzt** *(12× self-employed from age 28)*

| Age | 27 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 4,500 | 5,500 | 7,000 | 9,000 | 10,500 | 11,000 | 11,500 | 11,000 | 10,000 |

Data source: AMS BIS; bruttonetto-rechner.at; medi-karriere.at (avg ~€98K/year FT). Age 27 often employed in Zahnklinik (14×); from 28 self-employed (12×). Curve notes: Steep growth during practice establishment; peak 48–55; moderate decline pre-retirement.

### Education

**8. Primary school teacher (Volksschullehrer)** — Pädagogischer Dienst §46 VBG

| Age | 24 | 25 | 29 | 34 | 39 | 45 | 50 | 55 | 57 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|------|
| EUR | 3,520 | 3,520 | 4,006 | 4,493 | 4,980 | 5,467 | 5,467 | 5,954 | 6,255 | 6,255 | 6,255 |

Data source: GÖD 2025 official pd salary table. BEd pathway (240 ECTS → 4.5yr Stufe 1). Curve notes: Exact step function — 7 Stufen over ~33 years, biennial-equivalent advances with defined Verweildauer per step.

**9. Secondary school teacher (AHS/BHS Lehrer)** — pd + Fächervergütung

| Age | 25 | 28 | 30 | 34 | 39 | 45 | 50 | 56 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| EUR | 3,670 | 3,670 | 4,156 | 4,643 | 5,130 | 5,617 | 6,104 | 6,405 | 6,405 | 6,405 |

Data source: GÖD 2025 pd table + avg €150/month Fächervergütung §46e VBG. Master pathway (3.5yr Stufe 1). Same base pd as primary; difference is subject supplement and earlier Stufe 1 completion.

**10. University professor** — KV Universitäten A1

| Age | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|
| EUR | 6,604 | 7,200 | 7,800 | 8,300 | 8,800 | 9,200 |

Data source: KV Universitäten §49, 19. Nachtrag (Feb 2025). Entry A1 = €6,604. Old Beamte o.Univ.Prof. reach €9,540. Pre-professor career: PhD ~€3,715 (B1), PostDoc ~€4,933 (B1), Assoz.Prof. ~€5,808 (A2). Many negotiate above KV.

### Legal and finance

**11. Lawyer / Rechtsanwalt** *(12× self-employed from age 30)*

| Age | 25 | 26 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| EUR | 3,200 | 3,500 | 4,500 | 5,500 | 7,500 | 10,000 | 13,000 | 15,000 | 16,000 | 15,000 |

Data source: JUVE; Glassdoor (avg €106K/yr); jobted.at. Ages 25–29 as Konzipient (employed, 14×); from 30 self-employed (12×). Curve notes: Steep exponential growth; enormous variance — Einzelanwalt median much lower than Großkanzlei partner.

**12. Notary / Notar** *(12× self-employed from age 35)*

| Age | 25 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,800 | 3,500 | 4,000 | 5,500 | 7,000 | 8,000 | 8,500 | 9,000 | 8,500 |

Data source: jobted.at (avg €63,900/yr; 20+ yr €100K+). Ages 25–34 as Notariatskandidat/Substitut (employed, 14×); from 35 self-employed Notar (12×). Only ~520 Notarstellen in Austria.

**13. Judge / Richter** — R1a Gehaltsgesetz §66 RStDG

| Age | 27 | 28 | 30 | 32 | 36 | 40 | 44 | 48 | 52 | 56 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|------|
| EUR | 3,906 | 4,349 | 5,118 | 5,584 | 6,286 | 6,963 | 7,640 | 8,276 | 8,799 | 9,232 | 9,385 |

Data source: GÖD 2025 official R1a salary table. Ages 27–28: Richteramtsanwärter; from 30: full Richter. 4-year Vorrückung intervals. Plus Dienstzulagen §68: €208–€1,615 depending on function.

**14. Accountant / Buchhalter**

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,200 | 2,500 | 2,900 | 3,200 | 3,600 | 3,900 | 4,200 | 4,400 | 4,500 |

Data source: KV Handel / KV Gewerbe; karriere.at (€2,549–€4,248). Curve notes: Moderate concave growth; progression through Bilanzbuchhalter and team lead roles.

**15. Tax advisor / Steuerberater** *(12× self-employed from age 30)*

| Age | 25 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,500 | 3,200 | 4,000 | 5,000 | 5,800 | 6,500 | 7,200 | 7,500 | 7,000 |

Data source: KSW; Hays (Berufsanwärter €40–50K); Statistik Austria self-employment. Ages 25–29 as Berufsanwärter (employed, 14×); from 30 self-employed (12×).

**16. Financial analyst**

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 3,000 | 3,300 | 4,200 | 5,000 | 5,700 | 6,300 | 6,800 | 7,200 | 7,000 |

Data source: Glassdoor (median €49,500/yr); karriere.at; gehaltsvergleich.com (~€60K with university degree). Bonuses typical €2K–20K+ but not included in gross base.

**17. Bank employee / Bankangestellter** — KV Banken und Bankiers

| Age | 22 | 25 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| EUR | 2,539 | 2,977 | 3,067 | 3,598 | 3,857 | 4,251 | 4,578 | 4,988 | 5,388 | 5,600 |

Data source: KV Banken und Bankiers 2025 (GPA official). Groups A–G with 9 Stufen each. Trajectory assumes Group B→C→D→E→F progression. Exact KV figures.

### White-collar professions

**18. HR Manager / Personalleiter**

| Age | 25 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,500 | 2,900 | 3,300 | 3,800 | 4,200 | 4,800 | 5,500 | 6,000 | 5,800 |

Data source: karriere.at (€2,707–€4,512); sector KVs apply.

**19. Marketing Manager**

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,350 | 2,500 | 3,200 | 3,800 | 4,300 | 4,800 | 5,300 | 5,500 | 5,300 |

Data source: karriere.at; jobted.at (entry €35K → 20+ yr €70K+).

**20. Project Manager**

| Age | 26 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,800 | 3,200 | 3,700 | 4,400 | 5,200 | 5,800 | 6,500 | 7,000 | 6,800 |

Data source: karriere.at; Glassdoor (median €62,250/yr); PMA study 2024.

**21. Journalist / Redakteur** — KV Tages-/Wochenzeitungen

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 3,000 | 3,264 | 3,600 | 4,000 | 4,500 | 5,000 | 5,500 | 6,000 | 5,800 |

Data source: KV Journalisten (Aspirant €3,000; Redakteur 1.Jahr €3,264); VÖZ. Quinquennien system = 10% increase after first 5 years. ORF journalists earn somewhat more.

**22. Architect / Architekt**

| Age | 25 | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,400 | 2,700 | 3,100 | 3,500 | 4,000 | 4,500 | 5,000 | 5,300 | 5,000 |

Data source: jobted.at (avg €45,100/yr); KV Architekten/Ingenieurkonsulenten (minimum €2,358 entry).

**23. Real estate agent / Immobilienmakler** *(12× self-employed from age 30)*

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,200 | 2,600 | 3,500 | 4,500 | 5,500 | 6,000 | 6,500 | 6,000 | 5,000 |

Data source: jobted.at; AMS BIS; derstandard.at. Commissions represent 40–80% of income. High variance.

**24. Independent consultant / Unternehmensberater** *(12× self-employed from age 30)*

| Age | 27 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 3,100 | 3,500 | 4,000 | 4,800 | 5,500 | 6,000 | 6,500 | 6,200 | 5,500 |

Data source: jobted.at (avg €56,626/yr); Statistik Austria self-employment. EPU median is significantly lower (~€11K net/yr); figures above represent successful mid-tier practitioners.

### Engineering and technology

**25. Civil engineer / Bauingenieur**

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,850 | 3,050 | 3,600 | 4,100 | 4,600 | 5,000 | 5,300 | 5,500 | 5,600 |

Data source: KV Baugewerbe/Bauindustrie (Angestellte); jobted.at (€52,200/yr avg); AMS.

**26. Mechanical engineer / Maschinenbauingenieur**

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 3,000 | 3,200 | 3,800 | 4,300 | 4,900 | 5,400 | 5,800 | 6,100 | 6,200 |

Data source: KV Metalltechnische Industrie VGr III/IV; jobted.at (avg €54,100/yr). Metallindustrie KV is the bellwether agreement.

**27. Electrical engineer / Elektroingenieur**

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 3,100 | 3,300 | 3,900 | 4,500 | 5,100 | 5,600 | 6,000 | 6,300 | 6,400 |

Data source: KV FEEI (Elektro- und Elektronikindustrie); lohnanalyse.at (avg €55,506/yr). Slightly higher ceiling than mechanical due to E&E specialization demand.

**28. Software developer / Softwareentwickler**

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 3,000 | 3,300 | 4,000 | 4,600 | 5,200 | 5,600 | 5,900 | 6,100 | 6,200 |

Data source: IT-KV 2025 (ST1 Einstieg €3,175; Regel €3,843; Erfahrung €4,350; ST2 up to €5,132). IST salaries typically 15–30% above KV minimum. Steep early growth.

**29. IT support / Systemadministrator**

| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,400 | 2,700 | 3,100 | 3,500 | 3,800 | 4,100 | 4,300 | 4,400 | 4,400 |

Data source: IT-KV AT level (€2,473 Einstieg → €3,708 Erfahrung); lohnanalyse.at (avg €47,117/yr). Lower ceiling than software developer.

### Skilled trades

**30. Bricklayer / Maurer** — KV Bauindustrie und Baugewerbe (Arbeiter)

| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,900 | 3,200 | 3,500 | 3,650 | 3,600 | 3,450 | 3,300 | 3,100 | 2,900 |

Data source: KV Bau 2024 (Facharbeiter a: €20.64/h = €3,498/mo; Vizepolier: €21.22/h). BUAK system. Curve notes: **Hump-shaped** — physical peak 30–35, then decline. Many transition to Vorarbeiter/Polier to sustain income. Schwerarbeiterpension eligible.

**31. Electrician / Elektrotechniker** — KV Metallgewerbe / FEEI

| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,400 | 2,700 | 3,000 | 3,300 | 3,500 | 3,650 | 3,600 | 3,500 | 3,400 |

Data source: KV Elektro/Gebäudetechnik; AMS (entry min €2,630); jobted.at (avg €2,493/mo). Less physical than Maurer; Meisterprüfung opens higher brackets.

**32. Plumber / Installateur** — KV Sanitär/Heizung/Lüftungstechnik

| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,350 | 2,600 | 2,900 | 3,200 | 3,400 | 3,500 | 3,450 | 3,350 | 3,200 |

Data source: KV Installations-/Gebäudetechnik; jobted.at (avg €2,397/mo). Strong demand for Wärmepumpen/heat pump specialists pushing wages up.

**33. Carpenter / Tischler** — KV Tischler und Holzgestalter

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,100 | 2,350 | 2,550 | 2,700 | 2,800 | 2,850 | 2,800 | 2,750 | 2,650 |

Data source: KV Tischler 2024 (+7.27%); AMS (entry €2,180–2,430). Among the lower-paid trades; Meister or specialization needed for higher earnings.

**34. HVAC technician / Kälte- und Klimatechniker**

| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,500 | 2,800 | 3,100 | 3,400 | 3,600 | 3,700 | 3,650 | 3,500 | 3,350 |

Data source: AMS BIS (entry min €2,660); KV Metallindustrie/Metallgewerbe. Growing demand from climate change, heat pumps, and data centers driving premiums.

**35. Painter / Maler und Anstreicher** — KV Maler, Lackierer und Schilderhersteller

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,000 | 2,250 | 2,450 | 2,600 | 2,700 | 2,700 | 2,650 | 2,550 | 2,450 |

Data source: KV Maler 2024 (+7.3%); AMS. **Lowest-paid trade** in this dataset. Lehrlingseinkommen: €588–890 across 3 years.

### Public sector

**36. Police officer / Polizist** — Exekutivdienst E2b Gehaltsgesetz

| Age | 19 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| EUR | 2,500 | 3,230 | 3,300 | 3,500 | 3,750 | 4,100 | 4,500 | 4,800 | 5,100 | 5,300 |

Data source: GÖD 2025 E2b table (base €2,479–3,712) + ~€750 Zulagen (Wachdienstzulage §81, Gefahrenzulage, §83 Vergütung). Advancement E2b → E2a (Bezirksinspektor) after ~8 years. polizeikarriere.gv.at cites avg ~€4,050 for E2b GSt 2.

**37. Firefighter / Berufsfeuerwehrmann** — Municipal (Gemeindebediensteter)

| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,800 | 3,000 | 3,300 | 3,600 | 3,900 | 4,200 | 4,500 | 4,700 | 4,800 |

Data source: Federal W2 (Wachebeamte) table as proxy + ~€600 Zulagen. Professional fire service exists only in major cities (Wien, Graz, Linz, etc.). Vienna uses Besoldungsordnung 1994.

**38. Military / Unteroffizier (Bundesheer)** — Militärischer Dienst M BUO

| Age | 18 | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| EUR | 1,800 | 3,030 | 3,200 | 3,450 | 3,700 | 3,950 | 4,200 | 4,400 | 4,500 | 4,600 |

Data source: GÖD 2025 M BUO/ZUO table (€2,532–3,791 base) + ~€500 Zulagen. Age 18 = Ausbildungsdienst. Officers (M BO1/BO2) earn significantly more: M BO1 starts at €3,297 → €6,966.

**39. Government clerk / Verwaltungsbeamter** — A3 Allgemeine Verwaltung

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| EUR | 2,576 | 2,668 | 2,933 | 3,128 | 3,385 | 3,594 | 3,810 | 3,920 | 3,920 | 3,920 |

Data source: GÖD 2025 A3 table (€2,351–3,694 base) + Verwaltungsdienstzulage §120 (€225). A2-level clerks (university-educated) earn €2,584 entry → €5,154. Municipal employees follow separate Länder schemes.

**40. Postal worker / Post-Angestellter** — KV Österreichische Post AG

| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,300 | 2,500 | 2,700 | 2,950 | 3,200 | 3,450 | 3,650 | 3,800 | 3,850 |

Data source: GÖD 2025 PF5 table (old Beamte: €2,371–3,845); KV Post AG (new employees). New KV employees earn 10–20% less than grandfathered Beamte. Post AG now private; +6.45% increase for 2025.

### Transport and logistics

**41. Truck driver / LKW-Fahrer** — KV Güterbeförderungsgewerbe

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 1,800 | 2,200 | 2,400 | 2,550 | 2,650 | 2,750 | 2,800 | 2,800 | 2,750 |

Data source: KV Güterbeförderungsgewerbe 2025 Cat 4 (€2,176–2,403 by Betriebszugehörigkeit band). IST typically 10% above KV + Zulagen.

**42. Train driver / Lokführer (ÖBB)** — KV Eisenbahnunternehmen

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,500 | 2,700 | 3,000 | 3,300 | 3,550 | 3,750 | 3,900 | 3,950 | 3,900 |

Data source: ÖBB job ads (starting €38,352/yr = €2,740/mo); jobted.at (avg €2,839/mo). Strong seniority progression. Total with Zulagen (night, weekend, km-Geld) can reach €3,500–4,500.

**43. Bus driver / Buslenker** — KV Autobusbetriebe / Personenbeförderung

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 2,100 | 2,250 | 2,450 | 2,600 | 2,700 | 2,800 | 2,850 | 2,850 | 2,800 |

Data source: KV Personenbeförderung 2024/25 (min €2,000); jobted.at. Wiener Linien/ÖBB Postbus pay higher than private operators.

**44. Warehouse worker / Lagerarbeiter** — KV Speditionen und Lagereibetriebe

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 1,650 | 1,900 | 2,050 | 2,150 | 2,200 | 2,250 | 2,300 | 2,300 | 2,250 |

Data source: KV Speditionen; Glassdoor (median ~€2,337 base). Very flat progression; among the lowest-paid employed positions.

### Service and retail

**45. Retail salesperson / Einzelhandelskauffrau** — KV Handel (Angestellte)

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 1,800 | 2,000 | 2,150 | 2,300 | 2,400 | 2,500 | 2,550 | 2,550 | 2,500 |

Data source: KV Handel 2024 BG C (€1,962–2,254 by Stufe) → BG D (€2,074–2,477). The KV Handel covers ~500,000 workers — one of Austria's largest. 5 Stufen over 13+ years within each Beschäftigungsgruppe.

**46. Hotel receptionist / Rezeptionist** — KV Hotel- und Gastgewerbe (Angestellte)

| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 1,950 | 2,100 | 2,250 | 2,350 | 2,450 | 2,550 | 2,600 | 2,600 | 2,550 |

Data source: KV Gastronomie/Hotellerie Angestellte 2024 (BG 3: €2,078–2,178 + seniority %); AMS BIS.

**47. Chef / Koch** — KV Hotel- und Gastgewerbe (Arbeiter)

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 1,700 | 1,950 | 2,200 | 2,400 | 2,550 | 2,500 | 2,400 | 2,300 | 2,200 |

Data source: KV Gastronomie Wien Arbeiter (Koch LG 3–4: ~€1,800–2,100); AMS (entry ~€1,860). Curve notes: **Hump-shaped** — physical demands and kitchen heat lead to decline after 40–45. Küchenchef/Sous Chef earn significantly more (€2,800–4,000+).

**48. Hairdresser / Friseur** — KV Friseure (Bundesinnung)

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 1,800 | 1,950 | 2,050 | 2,100 | 2,150 | 2,150 | 2,100 | 2,050 | 2,000 |

Data source: KV Friseure 2024 (Angelernte €1,865; 6+ yr €2,115; Salonleiter +13%). **One of Austria's lowest-paid professions.** KV maxes out after just 6 years of Berufstätigkeit.

**49. Waiter / Kellner** — KV Hotel- und Gastgewerbe (Arbeiter)

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 1,650 | 1,850 | 2,000 | 2,100 | 2,200 | 2,250 | 2,200 | 2,150 | 2,100 |

Data source: KV Gastronomie Wien Arbeiter; jobted.at (avg €1,899/mo). **Gross figures exclude tips**, which typically add €200–500+/month.

### Other professions

**50. Farmer / Landwirt** *(12× self-employed)*

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 1,200 | 1,800 | 2,200 | 2,500 | 2,800 | 2,900 | 2,900 | 2,700 | 2,400 |

Data source: Grüner Bericht 2024/25 (avg farm income €40,024/year per Betrieb ÷ ~1.4 persons = ~€28,588/person/yr). Includes ~€1.7B in public subsidies (ÖPUL, AZ). **Extremely volatile**: 2022 +26.4%, 2023 −20.4%, 2024 +5.5%. Veredelungsbetriebe earn ~€96,484/yr; Bergbauern ~€33,221.

**51. Factory worker / Produktionsmitarbeiter** — KV Metallindustrie/Metallgewerbe (Arbeiter)

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| EUR | 1,750 | 2,100 | 2,350 | 2,500 | 2,600 | 2,700 | 2,750 | 2,700 | 2,650 |

Data source: KV Metallgewerbe 2024 (Facharbeiter min €2,424); jobted.at; Glassdoor (median ~€2,300). Progression via seniority and shift premiums.

---

## Curve type classification reference

Each profession's income trajectory maps to one of six archetypes that the ICM model can use for interpolation between anchor points:

**piecewise_linear** — Used for KV barema and civil servant grade tables where salary jumps at defined intervals. Professions: primary teacher, secondary teacher, university professor, pharmacist, judge, bank employee, journalist, police officer, firefighter, military, government clerk, postal worker. These have the most predictable, legally defined trajectories.

**logarithmic** — Steep early growth that plateaus after 15–20 years. Typical for healthcare employees, trades with less physical decline, and transport. Professions: nurse, care aide, physiotherapist, IT support, electrician, plumber, HVAC technician, truck driver, train driver, bus driver, hotel receptionist, factory worker.

**concave** — Sustained growth throughout the career, driven by promotions and increasing responsibility. Typical for white-collar professionals with university education. Professions: specialist doctor, accountant, financial analyst, HR manager, marketing manager, project manager, architect, civil engineer, mechanical engineer, electrical engineer, software developer.

**gamma** — Slow start (training/establishment), peak at 48–55, then gradual decline. Typical for self-employed professionals. Professions: GP, dentist, lawyer, notary, tax advisor, real estate agent, independent consultant, farmer.

**hump** — Peak at 35–45 then decline due to physical demands. Professions: bricklayer, carpenter, painter, chef.

**linear** — Very flat growth throughout career. Professions: warehouse worker, retail salesperson, hairdresser, waiter.

---

## Methodology notes and data quality assessment

**Source reliability hierarchy**: (1) Official GÖD/Gehaltsgesetz tables — exact, legally binding; (2) Official KV tables from WKÖ/GPA — exact minimums, IST-salaries 10–30% higher; (3) Pharmazeutische Gehaltskasse — exact for pharmacists; (4) AMS Gehaltskompass — KV-based entry figures; (5) jobted.at/karriere.at — good market-level aggregates; (6) Glassdoor/bruttogehalt.at — small Austrian samples, use with caution.

**Key assumptions in the anchor points**: Figures represent the estimated **median (P50)** worker in each profession. For employed professions, this means IST-salary (typically 10–20% above KV minimum) including standard Zulagen but excluding overtime. For self-employed, this represents successful mid-tier practitioners (~50th–60th percentile), acknowledging that the EPU median across all self-employed is much lower (~€11K net/year).

**Conversion formulas for the model**: For EMPLOYEESALARY and CIVILSERVANT: `annual_gross = anchor_point × 14`. For model monthly equivalent: `monthly_12 = anchor_point × 14 / 12`. For SELFEMPLOYEDINCOME (12× basis): `annual_gross = anchor_point × 12`. The 14/12 adjustment is **critical** — Austrian employed anchor points already reflect the standard monthly amount, and the Sonderzahlungen provide an additional 16.67% annual income versus a pure 12-month scheme.

**Tax treatment note**: The Sonderzahlungen enjoy the 6% flat tax rate (instead of marginal rates of 20–55%), meaning the *net* benefit of the 13th/14th month is disproportionately large. For lifecycle net-income modeling, this must be handled separately from the regular 12-month marginal tax calculation.

**Regional adjustment**: All figures represent national medians. For Wien-specific modeling, add ~7%. For Burgenland/Kärnten, subtract ~7%. Vorarlberg/Salzburg: +3–5%.

**Inflation adjustment**: Data is at 2024/2025 levels. For projection, apply the annual KV round results as the wage growth rate. Historical benchmark: Austrian wages grew at approximately 2.5–3% annually over 2010–2020, with exceptional spikes in 2023–2024 (8–10%) due to inflation catch-up.

---

## JSON generation template

The complete dataset above supports generating a JSON file with this structure:

```json
{
  "country": "AT",
  "reference_year": 2025,
  "currency": "EUR",
  "salary_payment_frequency": 14,
  "notes": "All EMPLOYEESALARY and CIVILSERVANT anchor_points are gross monthly amounts paid 14x/year (12 regular + Urlaubsgeld + Weihnachtsgeld). SELFEMPLOYEDINCOME anchor_points are annual gross / 12. To compute annual: employed = anchor × 14; self-employed = anchor × 12. Sonderzahlungen taxed at flat 6%. KV coverage 98%. SV employee rate 18.07%. Höchstbeitragsgrundlage €6,450/month.",
  "structural_parameters": {
    "kv_coverage_rate": 0.98,
    "sonderzahlungen_count": 2,
    "sonderzahlungen_tax_rate": 0.06,
    "employee_sv_rate": 0.1807,
    "employer_sv_rate": 0.2098,
    "sv_ceiling_monthly": 6450,
    "statutory_retirement_age_male": 65,
    "statutory_retirement_age_female_2025": 61,
    "statutory_retirement_age_female_2033": 65,
    "effective_retirement_age_male": 62.4,
    "effective_retirement_age_female": 60.4,
    "median_gross_monthly_all_14x": 2717,
    "median_gross_monthly_ft_14x": 3679,
    "vienna_wage_premium_pct": 7,
    "recent_kv_increases": {"2024": 0.09, "2025": 0.048, "2026": 0.015}
  },
  "professions": [
    {
      "id": "nurse",
      "name": "Nurse (Diplomierte Gesundheits- und Krankenpflegeperson)",
      "employment_type": "EMPLOYEESALARY",
      "start_age": 23,
      "retirement_age": 62,
      "isco_08": "2221",
      "curve_type": "logarithmic",
      "anchor_points": [
        {"age": 23, "gross_monthly_eur": 2900},
        {"age": 25, "gross_monthly_eur": 3100},
        {"age": 30, "gross_monthly_eur": 3400},
        {"age": 35, "gross_monthly_eur": 3650},
        {"age": 40, "gross_monthly_eur": 3850},
        {"age": 45, "gross_monthly_eur": 4000},
        {"age": 50, "gross_monthly_eur": 4150},
        {"age": 55, "gross_monthly_eur": 4300},
        {"age": 60, "gross_monthly_eur": 4450}
      ],
      "data_source": "SWÖ-KV 2025 VWG 7; hospital KVs"
    }
  ]
}
```

Each of the 51 profession entries follows this identical structure. The anchor points and parameters documented in the detailed sections above provide all data needed to populate the complete JSON file programmatically.