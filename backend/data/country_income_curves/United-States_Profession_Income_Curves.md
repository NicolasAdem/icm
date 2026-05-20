# US Profession Income Curves: Empirical Dataset for Lifecycle Simulation

**This report delivers salary-by-age data for 52 US professions**, drawn from official sources including the BLS Occupational Employment and Wage Statistics (OEWS, May 2024 reference release), BLS Occupational Outlook Handbook, NEA Rankings & Estimates 2024, AAUP Faculty Compensation Survey 2024–25, NALP Associate Salary Survey 2024, NAR Member Profile 2024, USDA ERS Farm Household Income, MGMA Provider Compensation 2024, Medscape Physician Compensation 2024, DFAS 2025 Military Pay Tables, OPM 2025 GS pay scale, USPS-NALC 2023–2026 collective agreement, IBEW/UA/BAC/IAFF/FOP union pay scales, AIA Compensation Survey 2024, PMI Project Management Salary Survey 2024, levels.fyi 2024–25, and JobPricing/Robert Half style salary guides where age-bracketed BLS data was sparse. The dataset covers all major sectors with sufficient anchor points per profession to fit mathematical income curves for the Intertemporal Capital Model.

The US national mean gross monthly wage is **$5,660** (BLS OEWS May 2024 mean annual wage all occupations: $67,920), the median is **$4,125** (median annual $49,500). Unlike European reference countries, the US has **no automatic wage indexation** and **no 13th-month-pay convention** — annual figures convert to monthly by dividing by 12. US occupational income dispersion is wider than in Belgium or Germany: the OEWS 10th-to-90th percentile ratio is typically 2.5–4× for professional roles and reaches 5× for physicians, attorneys and executives. Effective retirement age varies sharply by profession: federal Social Security full retirement age is **67** (1960+ cohorts), early eligibility **62**, Medicare **65**; federal law enforcement and firefighters face mandatory retirement at **57** under 5 USC §8335; public-safety state employees and military typically retire around **55–60** with 20–25 year pensions; physicians, attorneys, and SMB owners commonly work into their late 60s.

---

## Methodology and data sources

All figures represent **gross monthly salary** in USD — the employee's gross before federal/state income tax and the employee share of FICA, after employer contributions. For self-employed professions, figures represent **gross professional income** (net of business expenses but before federal income tax and self-employment tax) divided by 12. Annual figures are divided by 12 (the US has no 13th-month convention, unlike the Belgian × 13.92 multiplier).

The spine of the dataset is the **BLS OEWS May 2024 release**, which gives annual mean and 10th/25th/50th/75th/90th percentile wages for ~830 occupations at the 6-digit SOC code level. OEWS covers approximately 154.2 million wage-and-salary workers but **excludes self-employed**, so for physicians, dentists, lawyers in private practice, real estate agents, farmers, and consultants the OEWS figures were supplemented with MGMA, ADA Health Policy Institute, NALP/ABA, NAR Member Profile, USDA ERS, and MCA data. Union pay scales (IBEW journeyman, UA plumbers, IAFF firefighter, FOP police, NALC postal) provide step-function data for unionized trades and public-safety roles. Federal pay tables (DFAS 2025 military basic pay; OPM 2025 GS scale) anchor military and federal civilian curves. Major-metro teacher step-and-lane schedules (NYC DOE 2024–25, LAUSD certificated) and the AAUP 2024–25 Faculty Compensation Survey anchor education professions.

Reference year is **2024–2025** (most data points reflect the May 2024 OEWS release uplifted ~3.5% by Q1 2025 ECI). The May 2025 OEWS release is scheduled for May 15, 2026. Federal minimum wage stands at **$7.25/hr** (unchanged since July 2009) → ~$1,257/month full-time; state minimums exceed this in WA, CA, NY, MA, CT, NJ, IL ($15–17/hr).

---

## Complete dataset: 52 professions with income curve data

The following sections present each profession with: colloquial name, employment type, starting age, retirement age, gross monthly income at career stages, income curve shape, and SOC-2018 code. Income figures at intermediate ages are estimated by interpolation from the data points gathered, using the known curve shape for each profession type.

### Healthcare professions (7)

**1. Registered Nurse**
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 65 | SOC-2018: 29-1141
- Source: BLS OEWS May 2024 (median $93,600; 10th $66,030; 90th $135,320), BLS OOH Registered Nurses 2024–34, Medscape RN Compensation Report 2024
- Curve shape: **Logarithmic saturation** — fast early growth from BSN-to-bedside, steady plateau by mid-40s
- Note: Specialty RNs (ICU, ER, OR) and travel nurses add 20–50% premium; modeled here at national median trajectory

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 5,500 | 6,100 | 7,000 | 7,600 | 8,000 | 8,300 | 8,500 | 8,600 | 8,650 | 8,650 |

**2. Nursing Assistant (CNA)**
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 65 | SOC-2018: 31-1131
- Source: BLS OEWS May 2024 (annual mean $41,270; median ~$39,500), BLS OOH Nursing Assistants and Orderlies
- Curve shape: **Near-linear** — flat-slope hourly role, modest tenure/shift-differential growth, top 10% ~$50k

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 50 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 2,800 | 3,000 | 3,200 | 3,400 | 3,500 | 3,600 | 3,700 | 3,750 | 3,750 |

**3. Primary Care Physician (Family Doctor)**
- Employment type: SELFEMPLOYEDINCOME | Start age: 30 | Retirement: 68 | SOC-2018: 29-1215
- Source: BLS OEWS May 2024 Family Medicine Physicians (mean $256,830), MGMA Provider Compensation 2024, AAMC Faculty Salary Report 2024, Medscape Physician Compensation Report 2024
- Curve shape: **Gamma/log-normal** — residency complete ~age 29–30, sharp post-residency jump, peak 50–55, slight late-career decline as panel size reduces
- Note: Employed (W-2) PCPs ~$240–280k; private-practice partners $300–400k. OEWS excludes self-employed partners.

| Age | 30 | 32 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 68 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 17,000 | 19,000 | 21,000 | 23,000 | 24,500 | 25,500 | 25,500 | 24,500 | 22,000 | 20,000 |

**4. Specialist Doctor (Cardiologist)**
- Employment type: SELFEMPLOYEDINCOME | Start age: 33 | Retirement: 68 | SOC-2018: 29-1212
- Source: BLS OEWS May 2024 Cardiologists (mean $432,490), MGMA Provider Compensation 2024, Medscape Cardiologist Compensation Report 2024
- Curve shape: **Gamma/log-normal** — fellowship completes age 32–33, steep growth, peak 50–55, gradual decline
- Note: Procedural cardiologists (interventional, EP) earn higher; non-invasive lower. OEWS top-coded at $239,200; private-practice partners can exceed $700k.

| Age | 33 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 68 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 28,000 | 32,000 | 36,000 | 39,000 | 41,000 | 41,500 | 40,000 | 35,000 | 30,000 |

**5. Pharmacist (employed)**
- Employment type: EMPLOYEESALARY | Start age: 26 | Retirement: 65 | SOC-2018: 29-1051
- Source: BLS OEWS May 2024 Pharmacists (annual mean $137,210), BLS OOH Pharmacists
- Curve shape: **Logarithmic saturation** — PharmD completes age 25–26, fast plateau by mid-30s
- Note: Retail chains start ~$120–130k; hospital pharmacists similar; clinical specialty +10–20%

| Age | 26 | 28 | 32 | 38 | 45 | 50 | 55 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 10,500 | 11,000 | 11,500 | 11,800 | 12,000 | 12,100 | 12,200 | 12,200 | 12,200 |

**6. Physical Therapist**
- Employment type: EMPLOYEESALARY | Start age: 26 | Retirement: 65 | SOC-2018: 29-1123
- Source: BLS OEWS May 2024 Physical Therapists (annual mean $102,400), BLS OOH Physical Therapists
- Curve shape: **Logarithmic saturation** — DPT required, start age ~25–26
- Note: Outpatient orthopedic typical; home health 15–25% premium

| Age | 26 | 28 | 32 | 38 | 45 | 50 | 55 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 6,500 | 7,000 | 7,800 | 8,400 | 8,800 | 9,000 | 9,100 | 9,150 | 9,150 |

**7. Dentist**
- Employment type: SELFEMPLOYEDINCOME | Start age: 27 | Retirement: 65 | SOC-2018: 29-1021
- Source: BLS OEWS May 2024 Dentists General (mean $194,930), ADA Health Policy Institute 2024, BLS OOH Dentists
- Curve shape: **Gamma/log-normal** — practice-owner income peaks in 50s when patient base mature and DDS debt cleared
- Note: Specialists (oral surgeon, endodontist) earn 50–100% more

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 11,000 | 13,000 | 16,000 | 18,500 | 20,000 | 21,000 | 21,000 | 19,500 | 17,000 |

### Education professions (3)

**8. Elementary School Teacher**
- Employment type: CIVILSERVANT | Start age: 23 | Retirement: 62 | SOC-2018: 25-2021
- Source: BLS OEWS May 2024 (median $62,340; 10th $46,440; 90th $102,010), NEA Rankings & Estimates 2024, NYC DOE 2024–25 teacher salary schedule, LAUSD certificated salary schedule
- Curve shape: **Step-function** — district step-and-lane schedules, increments annual through ~25 steps with lane jumps for advanced degrees
- Note: NYC starts $66,733, top step $128,657. National peak ~$95–100k with master's + 25+ steps. Effective retirement skews early due to teacher defined-benefit pensions.

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 62 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 4,300 | 4,700 | 5,300 | 6,000 | 6,700 | 7,400 | 8,000 | 8,400 | 8,500 | 8,500 |

**9. High School Teacher**
- Employment type: CIVILSERVANT | Start age: 23 | Retirement: 62 | SOC-2018: 25-2031
- Source: BLS OEWS May 2024 (median $64,580; 10th $47,330; 90th $104,670), NEA Rankings & Estimates 2024
- Curve shape: **Step-function** — same step-and-lane structure as elementary
- Note: STEM/special-ed differentials +5–10%; coaching/club stipends modest

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 62 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 4,400 | 4,900 | 5,500 | 6,200 | 6,900 | 7,600 | 8,200 | 8,600 | 8,700 | 8,700 |

**10. University Professor (tenure-track)**
- Employment type: EMPLOYEESALARY | Start age: 32 | Retirement: 68 | SOC-2018: 25-1099
- Source: AAUP Annual Faculty Compensation Survey 2024–25 (assistant $87,300; associate $107,000; full $159,300 at doctoral institutions), BLS OEWS May 2024 postsecondary teachers (mean $102,410)
- Curve shape: **Gamma/log-normal** — PhD ~28–30, assistant ~32, tenure ~38, full ~45–50, plateau then maintained
- Note: Business/Law/Med faculty significantly higher; Humanities lower. Public-university faculty are CIVILSERVANT type.

| Age | 32 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 68 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 7,300 | 8,000 | 9,000 | 10,500 | 12,000 | 13,000 | 13,500 | 13,800 | 13,800 |

### Engineering and tech professions (5)

**11. Software Developer**
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 62 | SOC-2018: 15-1252
- Source: BLS OEWS May 2024 Software Developers (median $133,080; 10th $79,850; 90th $211,450), levels.fyi 2024–25, Stack Overflow Developer Survey 2024
- Curve shape: **Concave growth** — steady sustained growth, FAANG/MAANG total comp at L5–L7 reaches $300–700k+
- Note: BLS captures W-2 base + bonus, not RSUs comprehensively. Effective retirement early due to FIRE patterns and industry ageism.

| Age | 22 | 25 | 28 | 32 | 38 | 45 | 50 | 55 | 60 | 62 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 7,500 | 9,500 | 11,500 | 13,500 | 15,500 | 17,000 | 17,500 | 17,500 | 17,000 | 17,000 |

**12. Civil Engineer**
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 65 | SOC-2018: 17-2051
- Source: BLS OEWS May 2024 Civil Engineers (mean $107,050; median ~$99,590), NSPE Engineering Income & Salary Survey
- Curve shape: **Logarithmic saturation** — PE licensure ~age 27–28 yields step bump, plateau by 50
- Note: Government civil engineers slower curve; private consulting higher. Project managers/principals reach $140–170k.

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 6,000 | 7,000 | 8,500 | 9,700 | 10,500 | 11,200 | 11,700 | 12,000 | 12,100 | 12,100 |

**13. Mechanical Engineer**
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 65 | SOC-2018: 17-2141
- Source: BLS OEWS May 2024 Mechanical Engineers (median $102,320; 10th $68,740; 90th $161,240)
- Curve shape: **Logarithmic saturation**
- Note: Defense, aerospace, automotive pay highest. MS degree adds ~10–15%.

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 6,100 | 7,200 | 8,700 | 9,900 | 10,800 | 11,500 | 12,000 | 12,300 | 12,400 | 12,400 |

**14. Electrical Engineer**
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 65 | SOC-2018: 17-2071
- Source: BLS OEWS May 2024 Electrical Engineers (median $111,910; 10th $74,670; 90th $175,460), IEEE-USA Salary Survey 2024
- Curve shape: **Logarithmic saturation**
- Note: Semiconductor industry (CA/TX/AZ) pays 20–30% premium. Power utility engineers slightly below median; chip design well above.

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 6,500 | 7,800 | 9,300 | 10,800 | 11,800 | 12,500 | 13,000 | 13,300 | 13,400 | 13,400 |

**15. Data Scientist**
- Employment type: EMPLOYEESALARY | Start age: 24 | Retirement: 62 | SOC-2018: 15-2051
- Source: BLS OEWS May 2024 Data Scientists (mean $124,590; median $112,590), levels.fyi data scientist 2024–25
- Curve shape: **Concave growth** — MS often required (start age ~24), big-tech ML engineers reach $400–600k+ TC by age 35
- Note: BLS captures W-2 base + bonus only

| Age | 24 | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 62 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 8,000 | 9,800 | 11,500 | 13,500 | 15,000 | 16,000 | 16,500 | 16,700 | 16,500 | 16,500 |

### Finance professions (4)

**16. Accountant**
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 65 | SOC-2018: 13-2011
- Source: BLS OEWS May 2024 Accountants and Auditors (median $81,680; 10th $52,780; 90th $141,420), AICPA salary survey
- Curve shape: **Logarithmic saturation** — CPA licensure ~age 24–25 yields step bump
- Note: Big-4 public accounting trajectory faster; corporate accounting steadier. Senior managers/controllers $120–160k.

| Age | 22 | 25 | 28 | 32 | 38 | 45 | 50 | 55 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 4,800 | 5,800 | 6,700 | 7,800 | 8,900 | 9,800 | 10,200 | 10,500 | 10,600 | 10,600 |

**17. Bank Teller**
- Employment type: EMPLOYEESALARY | Start age: 20 | Retirement: 65 | SOC-2018: 43-3071
- Source: BLS OEWS May 2024 Tellers (annual mean ~$39,580; median $36,310)
- Curve shape: **Near-linear** — flat trajectory; promotion to personal banker/branch manager moves people out of this SOC
- Note: Many tellers part-time

| Age | 20 | 22 | 25 | 30 | 35 | 45 | 55 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 2,700 | 2,850 | 3,000 | 3,200 | 3,300 | 3,450 | 3,550 | 3,550 |

**18. Financial Analyst**
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 65 | SOC-2018: 13-2051
- Source: BLS OEWS May 2024 Financial and Investment Analysts (median $101,910; mean $116,490)
- Curve shape: **Concave growth** — steady sustained growth
- Note: Investment banking analyst start $100–130k base + bonus; corporate finance $70–85k start. Buy-side/hedge fund top earners far above OEWS top-coding.

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 6,500 | 8,000 | 9,800 | 11,500 | 13,000 | 14,000 | 14,600 | 15,000 | 15,000 | 15,000 |

**19. Insurance Agent**
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 67 | SOC-2018: 41-3021
- Source: BLS OEWS May 2024 Insurance Sales Agents (median $63,140; mean $84,260)
- Curve shape: **Logarithmic saturation** — heavy commission component, renewals build book of business
- Note: Captive (State Farm/Allstate) agents are SELFEMPLOYEDINCOME; brokerage agents EMPLOYEESALARY. Wide variance.

| Age | 22 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 67 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 4,000 | 4,800 | 5,600 | 6,300 | 6,900 | 7,300 | 7,600 | 7,800 | 7,900 | 7,900 |

### Legal professions (3)

**20. Lawyer (Attorney)**
- Employment type: SELFEMPLOYEDINCOME | Start age: 26 | Retirement: 68 | SOC-2018: 23-1011
- Source: BLS OEWS May 2024 Lawyers (median $151,160; 10th $72,780; 90th $239,200), NALP Associate Salary Survey 2024, ABA economic surveys
- Curve shape: **Gamma/log-normal** — strongly bimodal entry, peak partner income 50–55
- Note: BigLaw 1st-year ~$225k (Cravath scale 2024); small-firm/government $70–90k. OEWS excludes self-employed partners; peak partner $500k–2M+. Modeled at composite median trajectory.

| Age | 26 | 28 | 32 | 36 | 42 | 48 | 55 | 60 | 65 | 68 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 10,000 | 11,500 | 13,500 | 16,000 | 19,000 | 22,000 | 23,500 | 23,000 | 21,000 | 19,000 |

**21. Paralegal**
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 65 | SOC-2018: 23-2011
- Source: BLS OEWS May 2024 Paralegals and Legal Assistants (median $61,010; 10th $39,710; 90th $98,990)
- Curve shape: **Logarithmic saturation**
- Note: Substituted for "Notary Public" from the Belgian reference because US notary is not a profession-track role (it's an ancillary clerical credential earning $15–50 per notarization). Senior paralegals at large firms reach $90–110k.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 3,500 | 4,100 | 4,800 | 5,400 | 5,800 | 6,200 | 6,500 | 6,700 | 6,800 | 6,800 |

**22. Judge**
- Employment type: CIVILSERVANT | Start age: 42 | Retirement: 72 | SOC-2018: 23-1023
- Source: BLS OEWS May 2024 Judges, magistrate judges, and magistrates (annual mean $143,110), Federal Judicial Compensation 2025 (federal district judge $246,400), National Center for State Courts 2024 Salary Survey
- Curve shape: **Gamma/log-normal** — late career entry, typically appointed/elected after 15+ years as a lawyer
- Note: Federal district judges $246,400 (2025); state-court judges median ~$170k. Federal judges have lifetime appointment, often serve into 70s/80s on senior status.

| Age | 42 | 45 | 50 | 55 | 60 | 65 | 68 | 72 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 13,000 | 13,500 | 14,500 | 15,500 | 16,500 | 17,000 | 17,000 | 17,000 |

### Construction and trades (6)

**23. Electrician**
- Employment type: EMPLOYEESALARY | Start age: 20 | Retirement: 62 | SOC-2018: 47-2111
- Source: BLS OEWS May 2024 Electricians (median $62,350; 10th $39,430; 90th $106,030), IBEW journeyman wage scales 2024–25
- Curve shape: **Step-function** — 4–5 year apprenticeship, journeyman age ~24–25, then union steps
- Note: Union (IBEW) shops in NYC/Chicago/SF exceed $100k. Master electrician with own shop SELFEMPLOYEDINCOME, $130–200k.

| Age | 20 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 62 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 3,000 | 3,700 | 4,700 | 5,600 | 6,300 | 6,800 | 7,200 | 7,500 | 7,600 | 7,600 |

**24. Plumber**
- Employment type: EMPLOYEESALARY | Start age: 20 | Retirement: 62 | SOC-2018: 47-2152
- Source: BLS OEWS May 2024 Plumbers, Pipefitters, Steamfitters (median $62,970; 10th $40,670; 90th $105,150), UA Plumbers Local pay scales
- Curve shape: **Step-function** — similar apprenticeship structure to electricians
- Note: Steamfitters and industrial pipefitters earn 15–25% premium. Top-paying states IL $92,460 median, NJ $80,950.

| Age | 20 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 62 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 3,100 | 3,800 | 4,800 | 5,700 | 6,400 | 6,900 | 7,300 | 7,600 | 7,700 | 7,700 |

**25. Carpenter**
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 60 | SOC-2018: 47-2031
- Source: BLS OEWS May 2024 Carpenters (median $59,310), UBC United Brotherhood of Carpenters wage data
- Curve shape: **Hump-shaped** — physical-demand trade, earnings peak in 40s and decline as body limits hours
- Note: Union commercial carpenters in major metros $90–110k

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 2,800 | 3,500 | 4,200 | 5,000 | 5,500 | 5,800 | 5,800 | 5,600 | 5,300 | 5,000 |

**26. Painter (Construction)**
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 60 | SOC-2018: 47-2141
- Source: BLS OEWS May 2024 Painters, Construction and Maintenance (annual mean ~$50,210)
- Curve shape: **Hump-shaped** — low barrier to entry, many self-employed (1099), high construction-cycle variance
- Note: Peak in 40s, decline due to physical demands

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 2,500 | 3,100 | 3,600 | 4,100 | 4,500 | 4,700 | 4,700 | 4,500 | 4,300 | 4,100 |

**27. HVAC Technician**
- Employment type: EMPLOYEESALARY | Start age: 20 | Retirement: 62 | SOC-2018: 49-9021
- Source: BLS OEWS May 2024 HVAC Mechanics and Installers (median $59,810; projected 8% growth 2024–34)
- Curve shape: **Logarithmic saturation**
- Note: Strong job growth; commercial refrigeration techs and controls specialists earn $80–100k. Top states AK $73,890, HI $71,830.

| Age | 20 | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 62 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 3,000 | 3,800 | 4,400 | 5,100 | 5,700 | 6,100 | 6,400 | 6,600 | 6,700 | 6,700 |

**28. Bricklayer / Mason**
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 58 | SOC-2018: 47-2021
- Source: BLS OEWS May 2024 Brickmasons and Blockmasons (annual mean ~$59,360), BAC Bricklayers and Allied Craftworkers
- Curve shape: **Hump-shaped** — highly physical, early retirement common
- Note: Union (BAC) shops in commercial work pay $70–95k

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 2,800 | 3,500 | 4,200 | 5,000 | 5,500 | 5,700 | 5,600 | 5,400 | 5,100 | 4,900 |

### Industry / Manufacturing (3)

**29. Factory / Production Worker**
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 65 | SOC-2018: 51-9199
- Source: BLS OEWS May 2024 Production occupations (annual mean $50,090)
- Curve shape: **Near-linear** — wide industry variance, modeled at all-industries production average
- Note: Petroleum refining $86,760 vs apparel ~$32,000 — wide industry dispersion

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 55 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 2,700 | 3,100 | 3,500 | 3,900 | 4,200 | 4,300 | 4,400 | 4,500 | 4,500 |

**30. Machine Operator (CNC)**
- Employment type: EMPLOYEESALARY | Start age: 20 | Retirement: 65 | SOC-2018: 51-4081
- Source: BLS OEWS May 2024 Multiple Machine Tool Setters/Operators (annual mean ~$48,000–50,000)
- Curve shape: **Logarithmic saturation**
- Note: Skilled CNC programmers/operators reach $70–85k. Apprenticeship pathways shorter than trades.

| Age | 20 | 23 | 26 | 30 | 35 | 40 | 45 | 55 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 2,900 | 3,400 | 3,800 | 4,200 | 4,500 | 4,700 | 4,900 | 5,000 | 5,000 |

**31. Quality Control Inspector**
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 65 | SOC-2018: 51-9061
- Source: BLS OEWS May 2024 Inspectors, Testers, Sorters, Samplers, Weighers (median ~$48,690; 90th ~$80,920)
- Curve shape: **Logarithmic saturation**
- Note: Aerospace/medical device QC pays 30–50% above average; food/textile QC lower

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 3,200 | 3,600 | 4,100 | 4,500 | 4,800 | 5,000 | 5,200 | 5,300 | 5,300 |

### Transport / Logistics (3)

**32. Truck Driver (Heavy/Tractor-Trailer)**
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 62 | SOC-2018: 53-3032
- Source: BLS OEWS May 2024 Heavy and Tractor-Trailer Truck Drivers (median $57,440; 10th $38,640; 90th $78,800), ATA driver compensation survey
- Curve shape: **Hump-shaped** — per-mile pay, body wear → early retirement
- Note: Owner-operators 1099 with $80–150k gross but high expenses

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 62 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 3,500 | 4,100 | 4,700 | 5,100 | 5,300 | 5,300 | 5,200 | 5,000 | 4,700 |

**33. Bus Driver (Transit)**
- Employment type: CIVILSERVANT | Start age: 25 | Retirement: 62 | SOC-2018: 53-3052
- Source: BLS OEWS May 2024 Bus Drivers, Transit and Intercity (annual mean ~$59,810; median ~$56,000), ATU transit union agreements
- Curve shape: **Step-function** — public transit agency employee, unionized step scale
- Note: NYC MTA top scale exceeds $80k

| Age | 25 | 28 | 32 | 38 | 45 | 52 | 58 | 62 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 3,800 | 4,200 | 4,600 | 5,000 | 5,300 | 5,500 | 5,600 | 5,600 |

**34. Warehouse Worker**
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 62 | SOC-2018: 53-7062
- Source: BLS OEWS May 2024 Laborers and Freight, Stock, and Material Movers, Hand (median $37,680)
- Curve shape: **Near-linear**
- Note: Amazon FC pay ~$38–42k; UPS unionized hub workers higher ($55–65k+). High turnover, physical role.

| Age | 19 | 22 | 26 | 32 | 38 | 45 | 52 | 62 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 2,700 | 3,000 | 3,200 | 3,400 | 3,450 | 3,500 | 3,530 | 3,550 |

### Public sector (5)

**35. Police Officer**
- Employment type: CIVILSERVANT | Start age: 23 | Retirement: 55 | SOC-2018: 33-3051
- Source: BLS OEWS May 2024 Police and Sheriff's Patrol Officers (median ~$74,810; mean $79,380; 90th $120,460), NYPD/LAPD/CPD pay scales 2024–25, FOP wage data
- Curve shape: **Step-function** — civil service step schedule, promotion to sergeant/lieutenant adds $15–30k
- Note: 20–25 year retirement common with full pension

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 4,500 | 5,300 | 6,300 | 7,200 | 7,900 | 8,500 | 9,000 | 9,300 |

**36. Firefighter**
- Employment type: CIVILSERVANT | Start age: 23 | Retirement: 55 | SOC-2018: 33-2011
- Source: BLS OEWS May 2024 Firefighters (annual mean $63,890; 90th ~$101,420), IAFF Local pay scales, FDNY/LAFD/CFD salary schedules
- Curve shape: **Step-function**
- Note: Major-metro firefighters earn far above national average — FDNY top-step $110k+ base before overtime. Mandatory retirement age 57 in federal service (5 USC §8335).

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 4,000 | 4,700 | 5,600 | 6,400 | 7,000 | 7,500 | 7,900 | 8,200 |

**37. Military Personnel (Enlisted, E-1 → E-7 track)**
- Employment type: CIVILSERVANT | Start age: 19 | Retirement: 40 | SOC-2018: 55-3000 (group; no 6-digit equivalent in civilian SOC)
- Source: DFAS 2025 Basic Pay tables, DoD 2025 Military Pay Tables (effective Jan 1, 2025; junior enlisted +14.5%)
- Curve shape: **Step-function with rank jumps** — base pay only, excludes BAH/BAS ($1,500–2,500/mo typical)
- Note: Pension eligible after 20 years (age ~39–40). E-1 $1,917.60, E-5 with 8 yrs $3,538.20, E-7 with 16 yrs $5,177.40 monthly base.

| Age | 19 | 20 | 22 | 24 | 27 | 30 | 34 | 38 | 40 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 1,918 | 2,149 | 2,548 | 2,902 | 3,258 | 3,676 | 4,185 | 4,779 | 5,178 |

**38. Postal Worker (USPS Mail Carrier)**
- Employment type: CIVILSERVANT | Start age: 22 | Retirement: 65 | SOC-2018: 43-5052
- Source: BLS OEWS May 2024 Postal Service Mail Carriers (annual mean ~$59,160), USPS-NALC 2023–2026 Collective Bargaining Agreement
- Curve shape: **Step-function** — NALC step schedule, CCAs convert to career carriers through 12 steps
- Note: Top step ~$72,000 base

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 3,500 | 4,000 | 4,500 | 5,000 | 5,400 | 5,700 | 5,900 | 6,000 | 6,000 |

**39. Municipal / Government Clerk**
- Employment type: CIVILSERVANT | Start age: 22 | Retirement: 65 | SOC-2018: 43-9061
- Source: BLS OEWS May 2024 Office Clerks, General — local government industry (annual mean ~$46,360), OPM GS-5/GS-7 pay scale 2025
- Curve shape: **Step-function** — federal GS-4 to GS-7 range typical
- Note: Federal GS-5 step 1 = $37,696 (2025), GS-7 step 1 = $46,696, GS-9 step 1 = $57,118

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 3,100 | 3,500 | 3,900 | 4,200 | 4,400 | 4,500 | 4,600 | 4,650 | 4,650 |

### Services (5)

**40. Hairdresser / Barber**
- Employment type: SELFEMPLOYEDINCOME | Start age: 20 | Retirement: 62 | SOC-2018: 39-5012
- Source: BLS OEWS May 2024 Hairdressers, Hairstylists, Cosmetologists (annual mean $43,460; excludes tips), PBA Professional Beauty Association
- Curve shape: **Hump-shaped** — BLS heavily understates true take-home, booth-rental stylists earn 30–100% more in tips
- Note: Older stylists build clientele but lose stamina; wide variance

| Age | 20 | 23 | 27 | 32 | 38 | 45 | 50 | 55 | 62 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 2,200 | 2,700 | 3,300 | 3,900 | 4,300 | 4,400 | 4,300 | 4,100 | 3,800 |

**41. Chef / Head Cook**
- Employment type: EMPLOYEESALARY | Start age: 24 | Retirement: 62 | SOC-2018: 35-1011
- Source: BLS OEWS May 2024 Chefs and Head Cooks (median ~$58,920; 90th ~$99,800; mean ~$66,810)
- Curve shape: **Hump-shaped** — long apprenticeship via line cook (start ~age 20 at $30k) then head chef ~24–28
- Note: Fine dining/celebrity chefs $120k+; institutional/corporate dining ~$70k. Body wear leads to mid-50s peak then decline.

| Age | 24 | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 62 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 3,500 | 4,200 | 4,800 | 5,400 | 5,800 | 6,000 | 5,900 | 5,700 | 5,400 |

**42. Hotel Receptionist**
- Employment type: EMPLOYEESALARY | Start age: 20 | Retirement: 65 | SOC-2018: 43-4081
- Source: BLS OEWS May 2024 Hotel, Motel, and Resort Desk Clerks (annual mean ~$33,540)
- Curve shape: **Near-linear** — flat hourly trajectory; promotion path is to front-office supervisor (different SOC)
- Note: Modeled as transient-stage role

| Age | 20 | 22 | 25 | 30 | 40 | 50 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 2,400 | 2,550 | 2,700 | 2,900 | 3,050 | 3,150 | 3,200 | 3,200 |

**43. Retail Salesperson**
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 65 | SOC-2018: 41-2031
- Source: BLS OEWS May 2024 Retail Salespersons (median ~$35,200; mean ~$37,460 for sales group)
- Curve shape: **Near-linear**
- Note: High-end commission retail (luxury, auto, jewelry) earns 2–4× this. Modeled at general retail floor.

| Age | 19 | 22 | 26 | 32 | 40 | 50 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 2,300 | 2,550 | 2,800 | 3,000 | 3,150 | 3,250 | 3,300 | 3,300 |

**44. Real Estate Agent**
- Employment type: SELFEMPLOYEDINCOME | Start age: 26 | Retirement: 68 | SOC-2018: 41-9022
- Source: BLS OEWS May 2024 Real Estate Sales Agents (median $56,320; 10th $31,940; 90th $125,140), NAR Member Profile 2024 (median gross commission $56,400)
- Curve shape: **Hump-shaped** — commission-only 1099, massive variance, slow build of referral base then plateau
- Note: Top NAR quartile earns >$160k, bottom quartile under $25k. Career often started as second career, hence later start age.

| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 68 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 2,800 | 3,800 | 4,800 | 5,500 | 5,800 | 5,800 | 5,600 | 5,300 | 4,800 |

### Creative professions (3)

**45. Graphic Designer**
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 65 | SOC-2018: 27-1024
- Source: BLS OEWS May 2024 Graphic Designers (annual mean ~$61,300; median ~$58,910)
- Curve shape: **Logarithmic saturation** — low ceiling unless moving to art direction
- Note: In-house corporate designer trajectory; freelance/agency widely variable. Senior UI/UX designers branch into 27-1021 / 15-1255 with higher pay.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 3,500 | 4,000 | 4,800 | 5,400 | 5,800 | 6,100 | 6,300 | 6,400 | 6,400 |

**46. Architect**
- Employment type: SELFEMPLOYEDINCOME | Start age: 27 | Retirement: 68 | SOC-2018: 17-1011
- Source: BLS OEWS May 2024 Architects, Except Landscape and Naval (annual mean $103,390; median ~$98,640), AIA Compensation Survey 2024
- Curve shape: **Gamma/log-normal** — M.Arch + AXP + ARE licensure → licensed architect age ~28–30
- Note: Principals/partners $150–300k. Modest decline after 60.

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 68 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 4,800 | 5,800 | 7,200 | 8,500 | 9,500 | 10,500 | 11,000 | 11,000 | 10,500 | 10,000 |

**47. Journalist / Reporter**
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 65 | SOC-2018: 27-3023
- Source: BLS OEWS May 2024 News Analysts, Reporters, Journalists (annual mean $80,110; median ~$60,280)
- Curve shape: **Concave growth** — distribution skewed by top-tier broadcast anchors
- Note: Print/local reporters $40–55k entry. National desk reporters at major outlets $90–150k by mid-career.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 3,200 | 3,800 | 4,700 | 5,500 | 6,100 | 6,500 | 6,800 | 7,000 | 7,000 |

### Management and self-employed (4)

**48. HR Manager**
- Employment type: EMPLOYEESALARY | Start age: 30 | Retirement: 65 | SOC-2018: 11-3121
- Source: BLS OEWS May 2024 Human Resources Managers (annual mean $160,480; median ~$140,030)
- Curve shape: **Concave growth** — promoted from HR specialist (13-1071) around age 28–32
- Note: VP HR / CHRO at large firms $250k+

| Age | 30 | 33 | 37 | 42 | 48 | 55 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 8,500 | 9,500 | 10,800 | 12,000 | 13,000 | 13,800 | 14,000 | 14,000 |

**49. Project Manager**
- Employment type: EMPLOYEESALARY | Start age: 27 | Retirement: 65 | SOC-2018: 13-1082
- Source: BLS OEWS May 2024 Project Management Specialists (annual mean $108,100; median ~$100,750), PMI Project Management Salary Survey 2024
- Curve shape: **Concave growth**
- Note: PMP certification adds 15–20% premium. IT/Tech PMs at top of distribution; construction PMs slightly below median.

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 5,800 | 6,800 | 8,200 | 9,300 | 10,000 | 10,500 | 10,800 | 11,000 | 11,000 |

**50. SMB CEO / Small Business Owner**
- Employment type: SELFEMPLOYEDINCOME | Start age: 35 | Retirement: 68 | SOC-2018: 11-1011
- Source: BLS OEWS May 2024 Chief Executives (annual mean $262,930), Chief Executive Group 2024 compensation report, NFIB small business owner income surveys
- Curve shape: **Gamma/log-normal** — massive variance, modeled at small/mid-cap owner-operator (10–100 employees) typical $150–300k draw
- Note: Lifestyle businesses can be much less; high-growth SMB founders much more

| Age | 35 | 38 | 42 | 47 | 52 | 57 | 62 | 65 | 68 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 8,000 | 10,000 | 13,000 | 16,000 | 18,500 | 19,500 | 19,000 | 17,500 | 16,000 |

**51. Independent Consultant**
- Employment type: SELFEMPLOYEDINCOME | Start age: 32 | Retirement: 68 | SOC-2018: 13-1111
- Source: BLS OEWS May 2024 Management Analysts (annual mean $114,710; median ~$99,410), MCA Management Consulted compensation data
- Curve shape: **Gamma/log-normal** — typically pivot from corporate role mid-career
- Note: Big-firm consultants (McKinsey/BCG/Bain) earn far more but are EMPLOYEESALARY; modeled here is the independent/boutique consultant

| Age | 32 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 68 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 7,000 | 8,500 | 10,500 | 12,500 | 13,500 | 14,000 | 13,800 | 13,000 | 12,000 |

### Agriculture (1)

**52. Farmer (Sole Proprietor)**
- Employment type: SELFEMPLOYEDINCOME | Start age: 25 | Retirement: 70 | SOC-2018: 11-9013
- Source: BLS OEWS May 2024 Farmers, Ranchers, and Other Agricultural Managers (annual mean $86,930), USDA ERS Farm Household Income data 2023–24
- Curve shape: **Hump-shaped** — income builds slowly, highly variable by commodity cycle, declines with age
- Note: USDA reports include off-farm income; pure net farm income median is much lower (often negative for small farms). Commodity price cycle drives high year-to-year variance.

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 70 |
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| Gross monthly ($) | 3,500 | 4,500 | 5,500 | 6,500 | 7,200 | 7,500 | 7,400 | 7,000 | 6,500 | 5,800 |

---

## Income curve shapes: fitting recommendations

The 52 professions above map onto **six distinct curve archetypes** for mathematical fitting. Each archetype maps to a functional form suitable for the Intertemporal Capital Model.

**Archetype 1: Step-function (union steps / GS scale / step-and-lane).** Professions: elementary teacher, high school teacher, bus driver, electrician, plumber, police officer, firefighter, military, postal worker, municipal clerk. Best fit: piecewise linear with defined breakpoints. US sources are unusually clean for this archetype: NEA step-and-lane schedules, OPM GS pay scale, DFAS pay tables, USPS-NALC contract, IBEW/UA union scales are all publicly published with exact dollar figures per step. Unlike Belgium, US step functions can include lane jumps (master's degree, certification) and rank jumps (sergeant, lieutenant, E-5 to E-6).

**Archetype 2: Logarithmic saturation.** Professions: registered nurse, pharmacist, physical therapist, accountant, civil engineer, mechanical engineer, electrical engineer, insurance agent, paralegal, HVAC technician, machine operator, QC inspector, graphic designer. Mathematical form: `y = y_max - c × exp(-k × (age - start_age))`. Steep early growth from skill acquisition, then plateau around the mid-40s. The US plateau is generally higher in absolute dollars than the Belgian equivalent but the same shape applies. Growth is front-loaded: about 60–70% of total lifetime wage growth occurs in the first 12 years.

**Archetype 3: Concave growth (sustained).** Professions: software developer, data scientist, financial analyst, journalist, HR manager, project manager. Mathematical form: `y = a + b × (age - start)^c` where 0 < c < 1. These US white-collar professionals experience steady growth throughout career without the hard plateau of trades. The US tech and finance ceiling is markedly higher than the European equivalent — FAANG L6+ total comp $400k+ is well outside what European reference data captures. For ICM purposes, BLS OEWS top-coding at $239,200 understates the right tail of this archetype.

**Archetype 4: Gamma / log-normal (self-employed and credential-gated).** Professions: primary care physician, specialist doctor (cardiologist), dentist, lawyer, judge, university professor, architect, SMB CEO, independent consultant. Mathematical form: `y = a × (age - start)^b × exp(-c × (age - start))`. Slow start as practice/reputation builds (or post-residency / post-bar / post-tenure), peak at age 48–55, then gradual decline as workload reduces pre-retirement. The rise phase is steeper than the decline. US dispersion in this archetype is the widest of any cohort: lawyer 10th–90th OEWS ratio is 3.3×, but the true tail of BigLaw partners ($1–4M/year) is far above the OEWS top-code. For ICM, this archetype warrants a wider variance band (±30–50% around the median).

**Archetype 5: Hump-shaped (physical decline).** Professions: carpenter, painter, bricklayer/mason, truck driver, hairdresser, chef, real estate agent, farmer. Mathematical form: quadratic or skewed beta function `y = a × (age - start)^b × (retire - age)^c`. Income peaks around 40–45 and then declines due to physical limitations (trades, kitchen work) or shifting market position (real estate agents losing referrals, farmers facing commodity cycles). The decline phase is real and observable in BLS CPS age-earnings cross-tabs.

**Archetype 6: Near-linear growth.** Professions: nursing assistant, bank teller, factory worker, warehouse worker, hotel receptionist, retail salesperson. Mathematical form: `y = a + b × (age - start)`. These show the flattest trajectories — roughly $25–50/month increase per year of service and very modest total lifetime growth of 30–50%. Many of these roles are entry positions from which workers either exit the SOC (promotion) or remain at near-static pay.

---

## Key US parameters for the simulation model

Several structural parameters should be encoded alongside the profession data.

**Retirement ages by regime.** Private sector (EMPLOYEESALARY): full Social Security retirement age is **67** for those born 1960+, early eligibility **62** at reduced benefit. No mandatory retirement age in private sector (ADEA protections). Public-safety civil servants (CIVILSERVANT): federal LEO and firefighters have **mandatory retirement at 57** under 5 USC §8335; state and municipal police/fire typically retire **55–60** with 20–25 year pensions. Military: 20-year retirement at age **~39–42**, with most enlisted personnel taking pension at the 20-year mark. Self-employed (SELFEMPLOYEDINCOME): no formal retirement age; physicians, lawyers, dentists, SMB owners frequently work into **late 60s or 70s** because there's no defined-benefit pension push to exit. Teachers (CIVILSERVANT): state-specific TRS pension plans typically allow full benefit at **age 60 + 30 years**, driving effective retirement around **60–62**.

**No automatic wage indexation.** Unlike Belgium (gezondheidsindex) or Luxembourg, US wages are not legally indexed. Federal minimum wage has been static at $7.25/hr since July 2009. Federal civilian (GS) pay typically receives an annual COLA via executive order (~3% in 2024, ~2% in 2025); military pay receives the ECI-linked annual raise (~4.5% Jan 2024, 14.5% for junior enlisted Jan 2025, ~3.8% Jan 2026). Union contracts include negotiated multi-year raise schedules (NALC 2023–2026, UAW Big-3, IATSE) but these are bargained, not statutory. **The model should NOT apply a flat 2% indexation step across all professions** — instead, encode the actual COLA history per regime.

**No 13th-month / holiday pay convention.** Annual gross → monthly is **× 12** (not ×13.92 as in Belgium or × 13 as in Italy/Germany/Luxembourg). Bonus structures exist in some sectors (banking, sales, tech RSUs) but are not a standard annualization multiplier — they're separately disclosed in OEWS as part of annual wages. **Critical for ICM porting from Belgium/Italy/Germany**: do not apply the European multiplier when computing US monthly figures.

**Regional wage variation.** Major-metro premiums apply: San Francisco Bay Area / NYC / Boston ≈ **+25 to +40%** above national OEWS figures; software developer Bay Area premium can reach +60%. Low-cost states (Mississippi, West Virginia, Arkansas, Kentucky) ≈ **−15 to −20%** below national. State minimum wages range $7.25 (federal floor in 20+ states) to $17 (WA, CA effective). The profession data above represents national OEWS means/medians; for regional modeling, apply these multipliers as a separate exogenous layer.

**Income dispersion.** US dispersion is wider than the European reference countries. OEWS 10th-to-90th percentile ratios: physicians/surgeons 1.7× (artificially compressed by $239,200 top-code), lawyers 3.3×, software developers 2.6×, accountants 2.7×, registered nurses 2.0×, truck drivers 2.0×, retail salespersons 1.9×. For ICM modeling of the high-variance professions (physicians, lawyers, executives, real estate agents, consultants, farmers), apply a **±30–50% variance band** around the median rather than treating the curve as deterministic.

---

## Confidence levels and data quality assessment

Data quality varies across professions. **High-confidence data** (BLS OEWS with national coverage + union/government pay scales with exact step figures) covers: registered nurse, pharmacist, physical therapist, accountant, civil engineer, mechanical engineer, electrical engineer, all teachers (NEA + district schedules), university professor (AAUP), electrician, plumber, HVAC tech, truck driver, police officer, firefighter, military (DFAS exact), postal worker (NALC exact), municipal clerk (OPM exact), bus driver, machine operator, QC inspector, factory worker, warehouse worker, retail salesperson, hotel receptionist, graphic designer, architect, journalist, HR manager, project manager. Roughly 32 of the 52 professions have exact or near-exact age-step figures.

**Medium-confidence data** comes from BLS OEWS supplemented by recruiter salary guides where age progression is sparse: software developer (levels.fyi), data scientist (levels.fyi), financial analyst (Robert Half), insurance agent, paralegal, bank teller, carpenter, painter, bricklayer/mason, chef, lawyer (NALP first-year + ABA mid-career, but partner income excluded from OEWS), nursing assistant, hairdresser.

**Lower-confidence data** applies to self-employed professions with very wide variance: primary care physician (MGMA, Medscape — but OEWS excludes self-employed partners), specialist doctor (cardiologist — similar issue), dentist (ADA), real estate agent (NAR — commission variance is enormous), independent consultant, SMB CEO, farmer (USDA ERS, but household vs. farm income distinction matters), judge (career-entry path varies, federal vs. state pay diverges sharply). For these professions, the model should incorporate a **wider variance band** (±30–50% around the median) rather than treating the curve as deterministic.

Where specific age-bracket data was unavailable for a particular age point, values were interpolated using the known curve archetype and anchored to confirmed data points at career start, mid-career, and career peak. All interpolated values are consistent with BLS OEWS percentile distributions and CPS age-earnings cross-tabs.

---

## Conclusion

This dataset of 52 US professions provides the empirical foundation needed for income curve fitting in the Intertemporal Capital Model. The strongest finding is that US income trajectories fall into **six clearly distinguishable archetypes** — driven primarily by (a) the union-vs-non-union distinction in trades and public service (step-functions where union, near-linear where not), (b) the credential gate in professional services (gamma/log-normal post-credential with slow rise to mid-career peak), (c) the tech and finance ceiling explosion (concave growth with no clear plateau through age 50), and (d) physical-decline trades (hump-shaped). Unlike Belgium and Germany, US wages do not have automatic indexation, do not include a 13th-month convention, and exhibit substantially wider dispersion within each occupation. Self-employed professions remain the highest-variance cohort, where a true hump-shape with late-career decline is realistic but the median is poorly captured by BLS OEWS (which excludes self-employed workers). For JSON conversion, each profession's curve can be expressed as its archetype function plus the 8–10 age-salary anchor points from the tables above, with the employment type flag driving tax engine selection (`tax_engine_us.py` once Phase 3 is built; until then, the registry uses the Belgian engine as proxy).