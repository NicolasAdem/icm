# UK Profession Income Dataset for Intertemporal Capital Modelling

**52 professions with lifecycle salary data from career entry to retirement — all figures gross monthly GBP (2024/25 data)**

The UK median full-time gross salary stands at **£37,430 per year (£3,119/month)** as of April 2024 (ONS ASHE revised). Earnings peak in the 40–49 age bracket at roughly **£3,500/month** before declining through the 50s and 60s. This dataset maps 52 professions against that lifecycle pattern, drawing on NHS Agenda for Change pay bands 2025/26, the Teachers' Pay and Conditions Document 2025/26, police and fire service NJC scales, ONS ASHE Tables 6 and 14, HMRC self-assessment statistics, and professional body salary surveys. The UK state pension age is currently **66, rising to 67 between April 2026 and March 2028**. All salary figures below are **gross monthly GBP** (annual ÷ 12) and represent UK national medians excluding London weighting unless stated.

---

## Master reference table

| # | Profession | Type | SOC 2020 | Start | Retire | Curve | Entry £/mo | Peak £/mo | Peak Age |
|---|-----------|------|----------|-------|--------|-------|-----------|----------|----------|
| 1 | Nurse | EMPLOYEESALARY | 2234 | 22 | 63 | step_function | 2,587 | 4,667 | 55 |
| 2 | Healthcare Assistant | EMPLOYEESALARY | 6131 | 18 | 66 | near_linear | 2,039 | 2,514 | 40 |
| 3 | Doctor / GP | SELFEMPLOYEDINCOME | 2211 | 24 | 62 | gamma_lognormal | 3,236 | 13,225 | 45 |
| 4 | Hospital Consultant | EMPLOYEESALARY | 2212 | 24 | 62 | step_function | 3,236 | 13,750 | 55 |
| 5 | Pharmacist | EMPLOYEESALARY | 2251 | 23 | 65 | step_function | 3,224 | 6,241 | 60 |
| 6 | Physiotherapist | EMPLOYEESALARY | 2221 | 22 | 63 | step_function | 2,587 | 5,224 | 55 |
| 7 | Dentist | SELFEMPLOYEDINCOME | 2253 | 24 | 62 | gamma_lognormal | 3,398 | 9,167 | 45 |
| 8 | Primary School Teacher | CIVILSERVANT | 2314 | 22 | 63 | step_function | 2,743 | 6,083 | 60 |
| 9 | Secondary School Teacher | CIVILSERVANT | 2313 | 23 | 63 | step_function | 2,743 | 8,750 | 60 |
| 10 | University Lecturer | EMPLOYEESALARY | 2311 | 28 | 67 | concave_growth | 3,141 | 10,000 | 65 |
| 11 | Software Developer | EMPLOYEESALARY | 2134 | 22 | 66 | concave_growth | 2,500 | 6,333 | 55 |
| 12 | Civil Engineer | EMPLOYEESALARY | 2121 | 22 | 66 | concave_growth | 2,250 | 6,333 | 55 |
| 13 | Mechanical Engineer | EMPLOYEESALARY | 2122 | 22 | 66 | concave_growth | 2,333 | 6,333 | 55 |
| 14 | Electrical Engineer | EMPLOYEESALARY | 2123 | 22 | 66 | concave_growth | 2,417 | 6,667 | 55 |
| 15 | Data Analyst | EMPLOYEESALARY | 3544 | 22 | 66 | concave_growth | 2,083 | 5,333 | 55 |
| 16 | Accountant | EMPLOYEESALARY | 2421 | 22 | 65 | concave_growth | 2,083 | 9,583 | 55 |
| 17 | Bank Clerk | EMPLOYEESALARY | 4123 | 18 | 65 | near_linear | 1,667 | 2,375 | 50 |
| 18 | Financial Analyst | EMPLOYEESALARY | 2422 | 22 | 65 | concave_growth | 2,333 | 5,250 | 45 |
| 19 | Insurance Underwriter | EMPLOYEESALARY | 3532 | 22 | 65 | concave_growth | 2,000 | 6,250 | 55 |
| 20 | Solicitor | EMPLOYEESALARY | 2412 | 24 | 65 | concave_growth | 2,333 | 9,583 | 55 |
| 21 | Barrister | SELFEMPLOYEDINCOME | 2411 | 26 | 68 | gamma_lognormal | 2,333 | 20,000 | 60 |
| 22 | Judge | CIVILSERVANT | 2411 | 50 | 70 | step_function | 11,622 | 14,488 | 65 |
| 23 | Electrician | SELFEMPLOYEDINCOME | 5241 | 18 | 65 | logarithmic_saturation | 1,000 | 4,000 | 45 |
| 24 | Plumber | SELFEMPLOYEDINCOME | 5315 | 18 | 63 | logarithmic_saturation | 1,083 | 4,000 | 40 |
| 25 | Carpenter | EMPLOYEESALARY | 5316 | 18 | 63 | hump_shaped | 1,167 | 3,500 | 40 |
| 26 | Bricklayer | SELFEMPLOYEDINCOME | 5313 | 18 | 60 | hump_shaped | 1,083 | 3,500 | 35 |
| 27 | Painter and Decorator | SELFEMPLOYEDINCOME | 5323 | 18 | 65 | logarithmic_saturation | 917 | 3,000 | 45 |
| 28 | HVAC Engineer | EMPLOYEESALARY | 5315 | 18 | 65 | logarithmic_saturation | 1,167 | 4,167 | 45 |
| 29 | Roofer | SELFEMPLOYEDINCOME | 5314 | 18 | 58 | hump_shaped | 1,000 | 3,167 | 35 |
| 30 | Police Officer | CIVILSERVANT | 3312 | 21 | 60 | step_function | 2,597 | 6,096 | 50 |
| 31 | Firefighter | CIVILSERVANT | 3313 | 22 | 60 | step_function | 2,431 | 5,819 | 55 |
| 32 | Paramedic | EMPLOYEESALARY | 2255 | 22 | 63 | step_function | 2,587 | 5,224 | 55 |
| 33 | HGV Driver | EMPLOYEESALARY | 8211 | 21 | 65 | logarithmic_saturation | 1,833 | 3,333 | 50 |
| 34 | Bus Driver | EMPLOYEESALARY | 8213 | 21 | 65 | logarithmic_saturation | 2,083 | 2,750 | 45 |
| 35 | Train Driver | EMPLOYEESALARY | 8231 | 25 | 60 | step_function | 3,667 | 5,750 | 45 |
| 36 | Chef | EMPLOYEESALARY | 5434 | 18 | 58 | hump_shaped | 1,500 | 3,500 | 40 |
| 37 | Hotel Receptionist | EMPLOYEESALARY | 4216 | 18 | 65 | near_linear | 1,625 | 2,083 | 45 |
| 38 | Hairdresser | SELFEMPLOYEDINCOME | 6221 | 16 | 65 | hump_shaped | 667 | 2,583 | 40 |
| 39 | Retail Sales Assistant | EMPLOYEESALARY | 7111 | 16 | 65 | near_linear | 1,300 | 2,083 | 30 |
| 40 | Office Administrator | EMPLOYEESALARY | 4119 | 18 | 66 | near_linear | 1,583 | 2,417 | 45 |
| 41 | HR Manager | EMPLOYEESALARY | 1136 | 22 | 66 | concave_growth | 2,000 | 5,833 | 55 |
| 42 | Project Manager | EMPLOYEESALARY | 2440 | 25 | 65 | concave_growth | 2,792 | 6,833 | 55 |
| 43 | Graphic Designer | EMPLOYEESALARY | 2142 | 22 | 65 | logarithmic_saturation | 1,750 | 3,667 | 50 |
| 44 | Architect | EMPLOYEESALARY | 2451 | 26 | 65 | logarithmic_saturation | 2,833 | 5,333 | 50 |
| 45 | Estate Agent | EMPLOYEESALARY | 3544 | 18 | 65 | gamma_lognormal | 1,833 | 5,833 | 50 |
| 46 | Veterinarian | SELFEMPLOYEDINCOME | 2240 | 23 | 62 | gamma_lognormal | 2,792 | 7,917 | 50 |
| 47 | Journalist | EMPLOYEESALARY | 2492 | 22 | 65 | concave_growth | 1,833 | 5,167 | 50 |
| 48 | Farmer | SELFEMPLOYEDINCOME | 5111 | 20 | 70 | hump_shaped | 1,833 | 4,167 | 50 |
| 49 | Postal Worker | EMPLOYEESALARY | 9211 | 18 | 65 | near_linear | 1,958 | 2,750 | 50 |
| 50 | Factory Worker | EMPLOYEESALARY | 8119 | 18 | 65 | near_linear | 1,875 | 3,083 | 50 |
| 51 | Warehouse Operative | EMPLOYEESALARY | 9252 | 18 | 63 | near_linear | 1,833 | 3,167 | 50 |
| 52 | Social Worker | CIVILSERVANT | 2461 | 22 | 65 | step_function | 2,583 | 5,167 | 50 |

---

## Curve shape distribution across 52 professions

The six archetypes distribute unevenly, reflecting the UK economy's structural features. **Step-function** curves dominate public-sector roles where pay is set by national frameworks (NHS bands, STPCD, police regulations). **Concave growth** characterises degree-educated professional careers where experience compounds returns. **Near-linear** profiles cluster around minimum-wage-linked occupations with limited upward mobility. **Hump-shaped** curves mark physically demanding work where the body imposes a natural earnings ceiling. **Gamma/log-normal** curves capture self-employed professionals whose income scales with reputation and client base before declining with age. **Logarithmic saturation** describes skilled trades where competence arrives quickly but earnings plateau once the skill ceiling is reached.

- **step_function** (12): Nurse, Consultant, Pharmacist, Physiotherapist, Primary Teacher, Secondary Teacher, Police, Firefighter, Paramedic, Train Driver, Judge, Social Worker
- **concave_growth** (12): University Lecturer, Software Developer, Civil Engineer, Mechanical Engineer, Electrical Engineer, Data Analyst, Accountant, Financial Analyst, Insurance Underwriter, Solicitor, HR Manager, Project Manager, Journalist
- **near_linear** (7): Healthcare Assistant, Bank Clerk, Hotel Receptionist, Retail Sales Assistant, Office Administrator, Postal Worker, Factory Worker, Warehouse Operative
- **logarithmic_saturation** (7): Electrician, Plumber, Painter/Decorator, HVAC Engineer, HGV Driver, Bus Driver, Graphic Designer, Architect
- **hump_shaped** (8): Carpenter, Bricklayer, Roofer, Chef, Hairdresser, Farmer
- **gamma_lognormal** (5): Doctor/GP, Dentist, Barrister, Estate Agent, Veterinarian

---

## Healthcare professions — age-salary tables

All NHS roles use Agenda for Change 2025/26 pay bands (3.6% uplift from April 2025). Doctor pay uses BMA/DDRB 2025/26 scales. GP partner income uses HMRC data via NHS Digital 2023/24. Dentist income uses BDA/NHS Digital data.

### 1. Nurse (Registered Nurse, NHS)
**Band 5 → 6 → 7 → 8a | Sources: NHS AfC 2025/26, NHS Employers**

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 63 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,587 | 3,150 | 3,224 | 3,882 | 3,984 | 4,559 | 4,559 | 4,667 | 4,667 | 4,667 |

Note: Band 5 entry £31,049 → top £37,796. Band 6 £38,682 → £46,580. Band 7 £47,810 → £54,710. Many nurses plateau at Band 6 (£3,882/mo). The trajectory above assumes promotion to Band 7 by age 40.

### 2. Healthcare Assistant / Care Worker
**Band 2 (spot rate) → Band 3 → Band 4 | Sources: NHS AfC 2025/26**

| Age | 18 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,039 | 2,039 | 2,078 | 2,217 | 2,290 | 2,514 | 2,514 | 2,514 | 2,514 | 2,514 |

Note: Band 2 is now a single spot rate (£24,465) with no progression. Very flat trajectory. Band 4 (£30,162 top) requires additional qualifications.

### 3. Doctor / GP (General Practitioner)
**FY1 → FY2 → GPST → Salaried GP → GP Partner | Sources: BMA 2025/26, HMRC/NHS Digital 2023/24, IfG**

| Age | 24 | 25 | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 3,236 | 3,703 | 4,388 | 6,337 | 10,000 | 12,083 | 13,225 | 13,225 | 12,500 | 10,833 |

Note: GP partner average income before tax £158,700 (2023/24 HMRC). Salaried GPs earn £76,038–£114,743. The trajectory assumes partnership at ~35. Junior doctor basic salaries exclude on-call enhancements (typically +20–40%).

### 4. Hospital Consultant / Specialist
**FY1 → Training → Consultant thresholds T1–T4 + NCIAs | Sources: BMA 2025/26, NHS Employers**

| Age | 24 | 25 | 30 | 33 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 3,236 | 3,703 | 5,421 | 6,166 | 9,144 | 9,958 | 12,083 | 12,123 | 13,750 | 13,750 |

Note: Consultant T1 £109,725 → T4 £145,478. NCIAs add up to £40,000. Many consultants earn £130,000–£180,000+ in total. Typical appointment age 33–37.

### 5. Pharmacist
**Band 6 → 7 → 8a → 8b | Sources: NHS AfC 2025/26**

| Age | 23 | 25 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 3,224 | 3,402 | 3,882 | 3,984 | 4,559 | 4,641 | 5,224 | 5,371 | 5,719 | 6,241 |

Note: Pharmacists start at Band 6 (not Band 5) reflecting MPharm qualification. Community pharmacists may follow a different trajectory.

### 6. Physiotherapist
**Band 5 → 6 → 7 → 8a | Sources: NHS AfC 2025/26**

| Age | 22 | 25 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,587 | 3,150 | 3,224 | 3,402 | 3,984 | 4,559 | 4,641 | 4,874 | 5,224 | 5,224 |

Note: Nearly identical trajectory to nursing. Many physios plateau at Band 7 (£54,710/yr = £4,559/mo).

### 7. Dentist
**Foundation → Associate → Principal/Practice Owner | Sources: BDA, NHS Digital 2024, HMRC**

| Age | 24 | 25 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 3,398 | 4,167 | 5,000 | 6,000 | 7,083 | 8,333 | 9,167 | 9,167 | 8,750 | 7,500 |

Note: Average taxable income for self-employed GDP (England, 2024) ~£78,200. Huge variance between NHS-only associates and private practice owners. Figures represent a dentist who becomes a practice owner/principal.

---

## Education professions — age-salary tables

Teacher pay uses STPCD 2025/26 (4% uplift from September 2025, England outside London). University pay uses UCEA National HE Pay Spine 2025/26 (1.4% uplift from August 2025).

### 8. Primary School Teacher
**M1–M6 → U1–U3 → Leadership | Sources: STPCD 2025/26, NEU, NASUWT**

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| £/mo | 2,743 | 3,198 | 3,956 | 4,254 | 4,587 | 4,875 | 5,167 | 5,667 | 6,083 |

Note: Main Pay Range M1 £32,916 → M6 £45,352. Upper Pay Range U1 £47,472 → U3 £51,048. Many primary teachers plateau at U3 (£4,254/mo). Leadership figures assume headship of a small/medium primary.

### 9. Secondary School Teacher
**M1–M6 → U1–U3 → Leadership | Sources: STPCD 2025/26**

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| £/mo | 2,743 | 3,004 | 4,127 | 4,629 | 5,167 | 6,000 | 7,083 | 7,917 | 8,750 |

Note: Identical base pay to primary but larger leadership pipeline. Secondary heads of large schools earn up to £143,795. A classroom teacher staying at U3+TLR plateaus around £55,000 (£4,583/mo).

### 10. University Lecturer / Professor
**Grade 7 Lecturer → Grade 8 Senior Lecturer → Grade 9 Reader → Professor | Sources: UCEA 2025/26, Cambridge Spine**

| Age | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|
| £/mo | 3,141 | 3,422 | 3,949 | 4,574 | 5,300 | 6,326 | 7,331 | 8,333 | 10,000 |

Note: Not all academics reach Professor rank. A Senior Lecturer who doesn't progress plateaus at ~£63,606 (£5,300/mo). Russell Group universities may pay 5–15% above UCEA minimums. Late start age reflects PhD + potential postdoc.

---

## Engineering and technology — age-salary tables

All five professions follow concave_growth. Sources include Prospects.ac.uk, The Engineer 2024 Survey, ICE/IET/IMechE salary data, Harnham (Data Analyst), and ONS ASHE age-earnings lifecycle patterns.

### 11. Software Developer

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,500 | 3,333 | 4,333 | 5,000 | 5,583 | 6,000 | 6,250 | 6,333 | 6,083 | 5,667 |

### 12. Civil Engineer

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,250 | 2,750 | 3,583 | 4,583 | 5,250 | 5,750 | 6,167 | 6,333 | 6,083 | 5,667 |

Note: Chartered Engineer (CEng) status typically achieved by age 30–35, adding £10,000–£15,000 to salary. Sources: ICE median CEng £55,000.

### 13. Mechanical Engineer

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,333 | 2,833 | 3,667 | 4,500 | 5,250 | 5,750 | 6,167 | 6,333 | 6,083 | 5,667 |

### 14. Electrical Engineer

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,417 | 3,000 | 4,000 | 4,833 | 5,583 | 6,167 | 6,583 | 6,667 | 6,417 | 6,000 |

Note: Highest-paid traditional engineering discipline per engineers.scot. Power, energy, and utilities sectors drive the premium.

### 15. Data Analyst

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,083 | 2,583 | 3,333 | 4,000 | 4,583 | 5,000 | 5,250 | 5,333 | 5,000 | 4,583 |

Note: Lower ceiling than engineering unless transitioning to data science or management. Harnham 2024 median nationally £40,000.

---

## Finance professions — age-salary tables

Sources: ICAEW/Hays 2024–25, Law Society, Glassdoor, Indeed UK, PayScale UK.

### 16. Accountant (Chartered ACA/ACCA)

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,083 | 2,917 | 4,333 | 5,667 | 6,833 | 7,917 | 9,000 | 9,583 | 9,167 | 8,333 |

Note: Sharp jump at qualification (~age 25–26). ICAEW 2025 average across all members: £107,000. Large City firm partners earn £200,000+. Figures represent UK-wide median path.

### 17. Bank Clerk / Cashier

| Age | 18 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,667 | 1,833 | 1,958 | 2,083 | 2,208 | 2,292 | 2,333 | 2,375 | 2,333 | 2,292 |

Note: Indeed UK average £24,734. Role declining due to branch closures and automation. Progression requires moving into personal banking or management.

### 18. Financial Analyst

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,333 | 2,917 | 3,583 | 4,167 | 4,750 | 5,250 | 5,000 | 4,750 | 4,500 | 4,167 |

Note: Investment banking/PE analysts earn dramatically more (£100k–£300k+). CFA qualification adds £10–20k. These figures represent the corporate finance median.

### 19. Insurance Underwriter

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,000 | 2,667 | 3,333 | 4,167 | 4,833 | 5,417 | 6,000 | 6,250 | 5,833 | 5,417 |

Note: Lloyd's market underwriters (London) earn significantly more. Prospects.ac.uk: head of underwriting can exceed £100,000.

---

## Legal professions — age-salary tables

Sources: Law Society, Bar Council Gross Earnings Report 2025 (2024 data), GOV.UK Judicial Salaries 2025–26.

### 20. Solicitor / Lawyer

| Age | 24 | 25 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,333 | 2,500 | 3,750 | 4,333 | 5,417 | 6,500 | 7,500 | 8,750 | 9,583 | 9,000 |

Note: **Enormous salary dispersion.** High-street solicitor may peak at £50,000; Magic Circle equity partner earns £1M+. Figures represent UK-wide median at a mid-market regional/national firm. Legal Cheek 2025 average NQ across top 100 firms: £118,756.

### 21. Barrister

| Age | 26 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,333 | 3,500 | 4,583 | 6,667 | 9,167 | 11,250 | 14,167 | 17,500 | 20,000 | 19,167 |

Note: All figures are **gross fee income** before deducting chambers rent, clerk's fees, and insurance (typically 20–40% of gross). Bar Council 2025 median gross: junior men £162,800, junior women £124,000. Criminal barristers earn far less than commercial. Only ~15% take silk (KC). KC median gross fees: men £520,100, women £374,500.

### 22. Judge (District Judge track)

| Age | 50 | 55 | 60 | 65 | 70 |
|-----|------|------|------|------|------|
| £/mo | 11,622 | 11,622 | 12,500 | 14,488 | — |

Note: **Mandatory retirement at 70.** District Judge (Group 7) £139,469. Circuit Judge (Group 5.2) £173,854. High Court £234,096. Official GOV.UK rates effective 1 April 2025. Pre-appointment earnings modelled using solicitor/barrister trajectory. Judges are salaried office holders with no increments within grade.

---

## Construction and trades — age-salary tables

Sources: JIB Industrial Determination 2025–27, CIJC Working Rule Agreement 2024–25, ONS ASHE 2024 Table 14, Checkatrade, MyJobQuote, Glassdoor UK. ASHE captures PAYE employees only; self-employed income typically 15–30% higher.

### 23. Electrician

| Age | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,000 | 2,333 | 2,917 | 3,333 | 3,667 | 3,917 | 4,000 | 3,917 | 3,750 | 3,500 |

Note: JIB Approved Electrician national rate £20.25/hr (2025). ONS ASHE 2024 median FT electrician: £38,760/yr. Self-employed experienced: £42,000–£55,000+.

### 24. Plumber

| Age | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,083 | 2,167 | 2,833 | 3,500 | 3,833 | 4,000 | 4,000 | 3,833 | 3,583 | 3,167 |

Note: Gas Safe registration adds significant earning premium. Self-employed sole trader average ~£64,902 (Checkatrade); employed average £33,285.

### 25. Carpenter / Joiner

| Age | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,167 | 2,000 | 2,500 | 3,000 | 3,333 | 3,500 | 3,500 | 3,333 | 3,083 | 2,750 |

Note: Average UK carpenter salary: £36,075. CIJC Skill Rate 1 (craft): £569.40/week ≈ £29,609/yr employed baseline. More commonly employed by firms than other trades.

### 26. Bricklayer

| Age | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,083 | 2,000 | 2,667 | 3,167 | 3,500 | 3,500 | 3,333 | 3,000 | 2,667 | 2,250 |

Note: Very physically demanding — knees, back. Most pronounced income decline after 45 of all trades. Strong demand due to UK housing shortage. Self-employed sole traders can earn ~£60,000.

### 27. Painter and Decorator

| Age | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 917 | 1,667 | 2,167 | 2,500 | 2,750 | 2,917 | 3,000 | 2,917 | 2,750 | 2,500 |

Note: Lowest-earning of the seven trades in employed positions. Glassdoor UK average £29,425. Less physical decline than bricklaying/roofing, enabling longer careers.

### 28. HVAC Engineer

| Age | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,167 | 2,083 | 2,750 | 3,333 | 3,750 | 4,000 | 4,167 | 4,167 | 4,000 | 3,667 |

Note: Highest earning potential of the seven trades due to technical complexity. BESA 2024 average £42,000. F-Gas/heat pump specialists: £55,000–£80,000. Strong growth sector.

### 29. Roofer

| Age | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,000 | 1,833 | 2,333 | 2,833 | 3,167 | 3,167 | 3,000 | 2,667 | 2,333 | 2,000 |

Note: Very physically demanding (heights, weather). Earliest effective retirement of all trades at ~58. Glassdoor UK average £30,441. Self-employed sole trader: ~£66,600 gross (Checkatrade).

---

## Public safety professions — age-salary tables

Sources: PRRB 2025/26 (police, 4.2% uplift September 2025), NJC/FBU July 2025 (firefighter, 3.2% increase), NHS AfC 2025/26 (paramedic).

### 30. Police Officer

| Age | 21 | 23 | 25 | 27 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,597 | 2,816 | 3,145 | 4,188 | 4,464 | 5,314 | 5,749 | 5,976 | 6,096 | 6,096 |

Note: Constable PP1 £31,164 → PP7 £50,256 (top reached in ~7 years). Compulsory retirement at 60. Pension NPA = 60. Many officers remain at Constable (£4,188/mo from ~age 27). Trajectory assumes promotion to Sergeant (~30), Inspector (~35), Chief Inspector (~45). Metropolitan Police adds ~£10,000 London allowance.

### 31. Firefighter

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| £/mo | 2,431 | 3,240 | 3,592 | 4,017 | 4,304 | 4,608 | 5,334 | 5,819 | — |

Note: Trainee £29,169 → Competent £38,881. Pension NPA = 60. Most firefighters remain at Competent rank (£3,240/mo from ~age 25). Trajectory assumes Watch Manager by 35, Station Manager by 40.

### 32. Paramedic

| Age | 22 | 25 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,587 | 3,150 | 3,224 | 3,402 | 3,984 | 4,189 | 4,641 | 4,874 | 5,224 | 5,371 |

Note: Same AfC bands as nursing/physiotherapy. Many paramedics plateau at Band 6 (£3,882/mo from ~age 33). Unsocial hours supplement adds ~30% for nights/weekends.

---

## Transport professions — age-salary tables

Sources: ASLEF 2024 pay deal, ONS ASHE 2024, Indeed/Glassdoor UK, National Careers Service.

### 33. HGV / Lorry Driver

| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,833 | 2,333 | 2,750 | 3,000 | 3,208 | 3,292 | 3,333 | 3,292 | 3,167 | 3,000 |

Note: Shortage has pushed wages up. Glassdoor UK average £32,988. ADR/tanker specialists earn £50,000–£80,000.

### 34. Bus Driver

| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,083 | 2,292 | 2,458 | 2,583 | 2,708 | 2,750 | 2,750 | 2,708 | 2,667 | 2,500 |

Note: TfL London bus drivers earn ~£55,000+ (significantly above national figures). Glassdoor UK average £33,329 includes London distortion.

### 35. Train Driver

| Age | 22 | 25 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,083 | 3,667 | 4,500 | 5,000 | 5,333 | 5,583 | 5,750 | 5,750 | 5,750 | 5,750 |

Note: Post-ASLEF 2024 deal (15% over 3 years) raised average from ~£60,000 to ~£69,000. Very flat once qualified — the main jump is training-to-qualified. Many retire at 60.

---

## Service and hospitality — age-salary tables

Sources: Indeed UK, Glassdoor, Jobted UK, Prospects.ac.uk, GOV.UK NMW/NLW rates.

### 36. Chef / Cook

| Age | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,500 | 1,833 | 2,250 | 2,750 | 3,167 | 3,500 | 3,167 | 2,833 | 2,500 | 2,167 |

Note: Career ladder: Commis → CDP → Sous → Head → Executive. The hump reflects burnout and physical strain (long standing hours, heat). Many chefs leave the profession by their mid-40s. Head chef average £38,556 (Indeed).

### 37. Hotel Receptionist

| Age | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,625 | 1,833 | 1,917 | 1,958 | 2,000 | 2,042 | 2,083 | 2,083 | 2,042 | 2,000 |

Note: Pay closely tied to NLW (£12.71/hr from April 2026 = ~£24,800/yr FT). Indeed average £24,420. Almost no progression unless moving into hotel management.

### 38. Hairdresser / Barber

| Age | 16 | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|------|
| £/mo | 667 | 1,250 | 1,583 | 1,917 | 2,250 | 2,500 | 2,583 | 2,417 | 2,250 | 2,000 | 1,833 |

Note: 60.5% self-employed (NHBF data). Apprentice wages very low. Self-employed income highly variable. Chair rental ~£150–£300/week reduces net income. Top London stylists can earn £40,000–£70,000+.

### 39. Retail Sales Assistant

| Age | 16 | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,300 | 1,767 | 2,067 | 2,067 | 2,083 | 2,083 | 2,083 | 2,083 | 2,083 | 2,083 | 2,067 |

Note: **Flattest trajectory in the dataset.** NLW effectively sets the salary: £12.71/hr × 37.5hrs × 52wks = ~£24,800/yr. Major retailers pay £11.50–£13.00/hr. No meaningful progression without moving to supervisor/management.

---

## Office and administration — age-salary tables

Sources: CIPD 2024 Reward Management Survey, APM Salary Survey 2025, PayScale UK, Indeed UK, Hays/Robert Half guides.

### 40. Office Administrator / Secretary

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,583 | 1,917 | 2,083 | 2,250 | 2,375 | 2,417 | 2,417 | 2,333 | 2,250 | 2,167 |

Note: Indeed UK average £25,177. Senior EA/Office Manager can reach £30,000–£38,000 but this represents the top quartile.

### 41. HR Manager

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,000 | 2,417 | 3,042 | 3,750 | 4,333 | 5,000 | 5,583 | 5,833 | 5,583 | 5,250 |

Note: CIPD 2024 median HR Manager: £49,000 nationally. HR Director: £80,000–£150,000+. CIPD Level 7 qualification adds £5,000–£12,000.

### 42. Project Manager

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|
| £/mo | 2,792 | 3,542 | 4,375 | 5,083 | 5,833 | 6,500 | 6,833 | 6,500 | 6,167 |

Note: APM 2025 average PM salary: £52,500. Entry from another discipline typically in late 20s. PRINCE2/APM PMQ adds £3,000–£8,000. 38% receive bonuses averaging £5,109.

### 43. Graphic Designer

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,750 | 2,083 | 2,500 | 2,958 | 3,250 | 3,458 | 3,667 | 3,583 | 3,417 | 3,250 |

Note: Steep initial rise (22–35), then diminishing returns. Creative Director ceiling ~£49,000–£67,000. Many designers plateau at £35,000–£42,000.

---

## Self-employed and professional — age-salary tables

Sources: RIBA 2025 Employment and Earnings Survey, RCVS 2024, BVA, NCTJ 2024, DEFRA Farm Business Survey 2024/25, Property Personnel, Indeed UK.

### 44. Architect

| Age | 21 | 24 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,167 | 2,583 | 2,833 | 3,333 | 3,833 | 4,417 | 4,833 | 5,333 | 5,167 | 4,833 |

Note: 7 years training (Part I, II, III). RIBA/Fees Bureau 2025 median: £52,000, peak at 50–54 at £62,000. Real-terms earnings have **declined significantly** since 1999.

### 45. Estate Agent

| Age | 18 | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,833 | 2,750 | 3,167 | 3,750 | 4,333 | 4,833 | 5,417 | 5,833 | 5,667 | 4,583 |

Note: Figures are **OTE (On-Target Earnings) including commission**. Base salary alone is much lower (£18,000–£25,000). Highly variable with market conditions. Indeed base average: £24,685.

### 46. Veterinarian

| Age | 23 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,792 | 3,167 | 3,833 | 4,583 | 5,167 | 5,833 | 6,833 | 7,917 | 7,500 | 6,250 |

Note: New graduate mean salary: £33,451 (VetJobHunt 2024). Corporate consolidation means fewer partnership routes. Practice owners with multiple sites: £70,000–£150,000+.

### 47. Journalist

| Age | 22 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,833 | 2,250 | 2,667 | 3,167 | 3,667 | 4,167 | 4,833 | 5,167 | 5,000 | 4,167 |

Note: NCTJ 2024 average: £34,500 nationally, £45,547 London. Enormous variation by outlet. Newspaper salaries saw **19.1% decrease** in 2024 ASHE data. BBC grades: trainee £26,000 → specialist £60,000+.

### 48. Farmer (Farm Owner/Manager)

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 70 |
|-----|------|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,833 | 2,083 | 2,500 | 3,167 | 3,667 | 4,000 | 4,167 | 4,000 | 3,333 | 2,667 | 2,083 |

Note: **Most variable income of all professions.** DEFRA FBI 2024/25: Dairy £153,800, Cereal £49,700, Lowland grazing £41,300. 61% of farms failed to recover costs in 2023/24. Average farmer age is 59; 40% are over 65. Many never formally retire.

---

## Other professions — age-salary tables

Sources: CWU/Royal Mail 2024/25, Indeed UK, PayScale, Glassdoor, Skills for Care 2024.

### 49. Postal Worker / Delivery Driver

| Age | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,958 | 2,042 | 2,125 | 2,208 | 2,292 | 2,500 | 2,667 | 2,750 | 2,333 | 2,250 |

Note: Royal Mail hourly rates £12.54–£15.50 (Breakroom 2024–26). CWU 2024/25: 3.75% consolidated increase. Very flat progression — mainly length-of-service increments and shift allowances.

### 50. Factory / Production Worker

| Age | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,875 | 2,000 | 2,167 | 2,333 | 2,500 | 2,750 | 3,000 | 3,083 | 2,500 | 2,333 |

Note: Indeed average £13.25/hr ≈ £27,560/yr. Night shift premiums add ~25–30%. Automotive/aerospace pays above average. Main progression via supervisory/specialist skills (CNC machining, quality control).

### 51. Warehouse Operative

| Age | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 1,833 | 1,958 | 2,083 | 2,208 | 2,417 | 2,667 | 2,833 | 3,167 | 2,250 | 2,083 |

Note: Indeed average £25,924. Amazon warehouses ~£12–£15/hr. Forklift licence holders earn ~10–15% premium. Physically demanding; some workers leave before 65.

### 52. Social Worker

| Age | 22 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|------|
| £/mo | 2,583 | 2,917 | 3,167 | 3,500 | 3,750 | 4,167 | 4,583 | 5,167 | 5,000 | 4,333 |

Note: Skills for Care 2024 mean practitioner salary: £43,000. NQSW local authority: £29,000–£35,000. Some councils offer market supplements of up to £10,000 + retention payments. Agency social workers earn 30–50% more. LGPS pension is a significant additional benefit.

---

## ONS ASHE age-earnings baseline for calibration

These all-occupation medians from ASHE 2024 provide a calibration benchmark for the profession-specific curves above. Each profession's trajectory should cross the all-occupation line at different ages depending on whether it pays above or below the national median.

| Age Group | Median Annual £ | Median Monthly £ |
|-----------|----------------|-----------------|
| 18–21 | ~18,000 | ~1,500 |
| 22–29 | ~30,300 | ~2,525 |
| 30–39 | ~37,500 | ~3,125 |
| 40–49 | ~40,000 (peak) | ~3,333 |
| 50–59 | ~38,000 | ~3,167 |
| 60+ | ~32,000 | ~2,667 |

---

## Methodology, sources, and known limitations

**Primary sources used across the dataset include**: ONS ASHE 2024 revised (Table 6 age groups, Table 14 occupation, annual release October 2025); NHS Agenda for Change pay bands 2025/26 (3.6% uplift from April 2025, NHS Employers); BMA/DDRB resident doctor and consultant pay scales 2025/26; STPCD 2025/26 (4% uplift from September 2025); PRRB police pay 2025/26 (4.2% uplift from September 2025); NJC/FBU fire service pay July 2025 (3.2% increase); UCEA National HE Pay Spine 2025/26; GOV.UK Judicial Salaries 2025/26; JIB Industrial Determination 2025–27; CIJC Working Rule Agreement 2024/25; ASLEF 2024 pay deal; CWU/Royal Mail 2024/25; RIBA Employment and Earnings Survey 2025; RCVS 2024 Survey; DEFRA Farm Business Survey 2024/25; NCTJ Journalists at Work 2024; Bar Council Gross Earnings Report 2025; CIPD Reward Management Survey 2024; APM Salary Survey 2025; ICE/IET/IMechE engineering salary surveys; Harnham Data Analyst survey 2024; and supplementary data from Indeed UK, Glassdoor UK, PayScale UK, Reed.co.uk, and Prospects.ac.uk.

**How age-salary mappings were constructed.** For public-sector roles with explicit pay scales (NHS, teachers, police, firefighters, judges), salary at each age is mapped directly from the relevant pay band/scale at the career stage typically reached by that age. For private-sector roles, the approach combines: (1) known entry-level salaries from graduate surveys and employer data, (2) experience-level salary brackets from recruitment firm surveys and job boards, (3) the ONS ASHE age-earnings lifecycle shape to interpolate between known data points, and (4) professional body survey data where available (ICAEW, APM, RIBA, etc.).

**Key limitations and caveats to note.** All trajectories represent a **median career path with normal promotions** — many workers plateau at mid-career levels and never reach the peak figures shown. **London weighting** adds 15–35% for most professions and is excluded from these national figures. ASHE data captures only PAYE employees; self-employed income (critical for trades, barristers, dentists, GPs, farmers) comes from HMRC data and professional body surveys, which have different methodologies. For self-employed professions, gross figures are income before personal tax but after business expenses (except barristers, where figures are gross fees before chambers deductions). Salary curves assume continuous full-time employment in the same profession — career breaks, part-time working, and career changes are not modelled. Bonus and overtime income varies significantly and is excluded from most figures unless noted. All data reflects 2024–2026 pay scales and market rates; historical growth rates of **4–6% per annum** in recent years should be applied when projecting forward.

**The curve shape classifications** were assigned based on the structural features of each profession's pay progression. Step-function applies where pay is governed by explicit pay scales with discrete increments. Concave growth applies where returns to experience compound throughout the career. Logarithmic saturation describes rapid early skill acquisition followed by earnings plateaus. Gamma/log-normal applies to self-employed professionals whose income scales with reputation. Hump-shaped captures occupations where physical demands impose earnings decline after mid-career. Near-linear describes occupations where earnings are anchored near the National Living Wage floor with minimal progression.