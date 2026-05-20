# Australian Professions Dataset for Intertemporal Capital Model (ICM)

## TL;DR

- This report compiles **54 Australian professions** with profession name, employment type (EMPLOYEESALARY / CIVILSERVANT / SELFEMPLOYEDINCOME), ANZSCO code, typical start and retirement ages, an 8–11-point age-vs-gross-monthly-AUD salary curve, an income curve archetype, and Australian sources — fully mirroring the Belgian ICM structure and ready to be marshalled into JSON.
- **Reference period**: salaries are anchored on 2024–2026 Australian labour-market data: the Fair Work Annual Wage Review of 3 June 2024 (+3.75%) and the 1 July 2025 increase (Fair Work Ombudsman 1 July 2025 media release: *"The new National Minimum Wage applying from today is $948 per week … or $24.95 per hour. This is an increase from the 2024-25 rates of $915.90 per week and $24.10 per hour."*); the November 2025 ABS AWE release (full-time adult AWOTE A$2,051.10/wk seasonally adjusted); enterprise agreements for APS, ATO, NSW Police 2024, FRNSW 2024, and ADF DFRT Det. 11/2025.
- **Key Australian-specific differences from Belgium** to encode in the model: (1) Superannuation Guarantee 11.5% (rising to 12% from 1 July 2025) is paid by the **employer on top of** gross salary, not embedded in the gross-to-net wedge; (2) Australian Age Pension age is 67 with super preservation age 60; (3) Australian employees do NOT receive a 13th-month payment, only a 17.5% leave loading on four weeks of annual leave (≈1.35% of annual salary); (4) award rates set legal floors that bind ~21% of the workforce while EBAs and Hays/SEEK market rates dominate for white-collar professions.

---

## Key Findings

1. **Sectoral spread of curve shapes** mirrors the Belgian template: step-function curves dominate Australian civil-service occupations (APS, police, firefighters, ADF, teachers, train drivers, judges); logarithmic-saturation curves describe nurses, tradies and pharmacists; concave growth fits engineering, accounting, IT and legal professions; gamma/log-normal applies to GPs, specialists, dentists and barristers; hump-shaped curves capture bricklayers, painters, concreters, chefs and broadacre farmers; near-linear growth captures aged care, childcare, retail, postal, warehouse, agricultural and hospitality roles.
2. **Mining and resources** is a strong Australia-specific premium: ABS Mining median A$2,761/week (Aug 2025) vs national A$1,425/week. FIFO tradies routinely earn A$110k–A$160k, and the ATO ranks Surgeons (A$472,475) and Anaesthetists (A$447,193) the two highest-paid occupations in Australia for the 2022–23 income year.
3. **Award awards have moved sharply in 2023–2025**: Aged Care direct-care workers received cumulative ~23% (15% Work Value Stage 2 + ~6–7% Stage 3 from 1 January and 1 October 2025); NSW Police Award 2024 delivers >25% phased over 3 years; FRNSW Award 2024 phases 8%/6%/6%; Sydney Trains EA 2025 delivers 12% over 3 years plus 4% backpay.
4. **State variation matters**: NSW graduate teachers start at A$90,177 (highest), WA at A$88,178, Victoria at A$82,000, Queensland at A$84,078, NT at A$92,215 with remote loadings. ABS Average Weekly Earnings, Australia, November 2025 (published 26 February 2026) shows ACT recorded the highest AWOTE in November 2025 at A$2,249.0/wk (trend), followed by Western Australia at A$2,189.2 and New South Wales at A$2,086.8.

---

## Details — Profession-by-Profession Dataset

**Reference year: 2024–2026 | Currency: AUD gross monthly (pre-tax, ex-superannuation)**

### Methodology overview
Annual salaries were converted to gross monthly by dividing by 12. Where award rates were quoted weekly, the formula weekly × 52 / 12 was used. All figures are gross of PAYG tax and Medicare Levy, and exclude the 11.5% Superannuation Guarantee (rising to 12% from 1 July 2025), which in Australia is paid by the employer **on top of** the headline salary (unlike Belgian SS, which is embedded). Sources are listed per profession.

---

### 1. Registered Nurse
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 65 | ANZSCO: 254412
- Source: Fair Work Nurses Award MA000034; NSW Health Public Health System Nurses' & Midwives' Award 2023; Lerna Courses 2025 pay-rates summary; VU "Average nurse salaries across Australia"
- Curve shape: **Logarithmic saturation** — steep climb across the 8 state award pay points, plateau after ~year 8 unless promoted to Clinical Nurse Specialist / Nurse Practitioner.

| Age | 22 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 6,060 | 6,800 | 7,750 | 8,600 | 8,950 | 9,200 | 9,400 | 9,500 | 9,600 | 9,650 | 9,650 |

### 2. Aged Care Worker (Personal Care Worker)
- Employment type: EMPLOYEESALARY | Start age: 20 | Retirement: 65 | ANZSCO: 423313
- Source: Fair Work Aged Care Award MA000018 (post Work Value Stage 2 + Stage 3 increases, eff Oct 2025); Aust. Dept of Health
- Curve shape: **Near-linear growth** — small award-step increments, modest lifetime growth.

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,130 | 5,350 | 5,500 | 5,700 | 5,850 | 6,000 | 6,200 | 6,380 | 6,380 | 6,380 |

### 3. General Practitioner (GP)
- Employment type: SELFEMPLOYEDINCOME | Start age: 30 (post-FRACGP) | Retirement: 70 | ANZSCO: 253111
- Source: Alecto Australia Annual GP Salary Survey (Oct 2025) — full-time average A$345,000; PassGP 2025 breakdown; ATO Taxation Statistics; RACGP guidelines (65–70% of billings)
- Curve shape: **Gamma / log-normal** — slow ramp through PGY1/2 and AGPT, sharp jump post-Fellowship around 32, peak at ~50–55, gradual taper.

| Age | 25 | 28 | 30 | 33 | 36 | 40 | 45 | 50 | 55 | 60 | 65 | 70 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 7,000 | 9,500 | 16,000 | 22,000 | 25,500 | 28,000 | 29,500 | 30,000 | 29,500 | 28,000 | 25,000 | 22,000 |

### 4. Specialist Doctor — Anaesthetist
- Employment type: SELFEMPLOYEDINCOME (mix of VMO + private) | Start age: 33 | Retirement: 68 | ANZSCO: 253211
- Source: ATO Taxation Statistics 2022-23 (Anaesthetists average taxable income A$447,193, #2 ranked occupation); SEEK / Wavelength Medical Recruitment; AdvanceMed
- Curve shape: **Gamma / log-normal** — very slow start due to long training, peak earnings 48–58, taper toward retirement.

| Age | 30 | 33 | 36 | 40 | 45 | 50 | 55 | 60 | 65 | 68 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 10,000 | 17,000 | 25,000 | 33,000 | 38,000 | 40,000 | 40,000 | 37,500 | 33,000 | 28,000 |

### 5. Specialist Doctor — Cardiologist
- Employment type: SELFEMPLOYEDINCOME | Start age: 34 | Retirement: 68 | ANZSCO: 253312
- Source: SalaryExpert (avg A$481,880); SEEK Cardiologist salary; ATO Taxation Statistics (Internal Medicine Specialists avg A$342,457)
- Curve shape: **Gamma / log-normal**

| Age | 30 | 34 | 38 | 42 | 46 | 50 | 55 | 60 | 65 | 68 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 10,500 | 18,000 | 26,000 | 33,000 | 38,000 | 41,000 | 42,500 | 41,000 | 36,000 | 30,000 |

### 6. Pharmacist (employed, community)
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 65 | ANZSCO: 251513
- Source: Indeed Australia (avg A$59.91/hr); Academically 2024 (A$61.9k–A$114k range by years experience); Pharmacy Guild of Australia
- Curve shape: **Logarithmic saturation**

| Age | 23 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,170 | 5,600 | 6,500 | 7,600 | 8,400 | 8,900 | 9,200 | 9,400 | 9,500 | 9,500 | 9,500 |

### 7. Physiotherapist
- Employment type: SELFEMPLOYEDINCOME (private practice common) | Start age: 22 | Retirement: 65 | ANZSCO: 252511
- Source: livingin-australia / Indeed avg ~A$80–95k; PayScale Australia
- Curve shape: **Concave growth (sustained)**

| Age | 22 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,500 | 6,300 | 7,200 | 8,200 | 9,000 | 9,700 | 10,200 | 10,500 | 10,600 | 10,500 | 10,300 |

### 8. Dentist (private practice principal)
- Employment type: SELFEMPLOYEDINCOME | Start age: 24 | Retirement: 65 | ANZSCO: 252312
- Source: PayScale (avg A$97k entry to A$201k senior); SEEK Dentist Salary; SalaryExpert (A$244k mid)
- Curve shape: **Gamma / log-normal**

| Age | 24 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 7,700 | 10,500 | 13,500 | 16,500 | 18,500 | 20,000 | 20,500 | 20,000 | 18,500 | 16,000 |

---

### 9. Primary School Teacher
- Employment type: CIVILSERVANT (NSW Department of Education state public servant) | Start age: 22 | Retirement: 65 | ANZSCO: 241213
- Source: NSW Department of Education (graduate A$90,177 to A$129,536 experienced; Highly Accomplished/Lead A$137,861); Open Universities Australia; Victoria University state-by-state guide
- Curve shape: **Step-function** — six bands tied to NESA accreditation, automatic annual increment up to step 7.

| Age | 22 | 24 | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 7,520 | 8,150 | 9,100 | 10,000 | 10,800 | 10,800 | 11,490 | 11,490 | 11,490 | 11,490 | 11,490 |

### 10. Secondary School Teacher
- Employment type: CIVILSERVANT | Start age: 23 | Retirement: 65 | ANZSCO: 241411
- Source: NSW DoE pay scale 2024 award; ClassCover Teacher Salary Guide
- Curve shape: **Step-function**

| Age | 23 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 7,520 | 8,500 | 9,400 | 10,300 | 10,800 | 10,800 | 11,490 | 11,490 | 11,490 | 11,490 | 11,490 |

### 11. University Lecturer / Professor
- Employment type: CIVILSERVANT (most Australian universities are public) | Start age: 28 | Retirement: 70 | ANZSCO: 242111
- Source: ANU/Monash/Adelaide/UQ Enterprise Agreements 2024; Fair Work MA000006 Higher Education Industry — Academic Staff Award
- Curve shape: **Step-function** — Level A1-A6 → Level B → Level C → Level D → Level E, with discrete pay points.

| Age | 28 | 30 | 33 | 36 | 40 | 45 | 50 | 55 | 60 | 65 | 70 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 7,000 | 8,500 | 10,500 | 12,000 | 13,500 | 14,500 | 16,000 | 17,500 | 18,500 | 19,000 | 19,000 |

### 12. Childcare Worker / Early Childhood Educator
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 65 | ANZSCO: 421111
- Source: Fair Work Children's Services Award MA000120 (from 1 July 2024); Kindicare
- Curve shape: **Near-linear growth**

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 3,950 | 4,475 | 4,800 | 5,275 | 5,275 | 5,500 | 5,800 | 5,800 | 5,800 | 5,800 | 5,800 |

### 13. TAFE Teacher
- Employment type: CIVILSERVANT | Start age: 28 | Retirement: 65 | ANZSCO: 242211
- Source: State TAFE EBAs (NSW, Vic); Fair Work Educational Services (Post-Secondary Education) Award MA000075
- Curve shape: **Step-function**

| Age | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 6,800 | 7,500 | 8,200 | 8,800 | 9,400 | 9,800 | 10,000 | 10,000 | 10,000 |

---

### 14. APS Officer (Australian Public Service, generalist)
- Employment type: CIVILSERVANT | Start age: 23 | Retirement: 65 | ANZSCO: 224711
- Source: APS Commission Enterprise Agreement 2024-2027 (APS1 A$57,497 → EL2 ~A$180,000); WageCalculator APS pay scales; ABS Enterprise Agreement 2024-2027
- Curve shape: **Step-function** — discrete classification levels APS3 → APS4 → APS5 → APS6 → EL1 → EL2.

| Age | 23 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 6,030 | 6,650 | 7,470 | 8,500 | 9,300 | 10,500 | 11,800 | 13,400 | 14,200 | 14,500 | 14,500 |

### 15. Police Officer (NSW Police constable → sergeant)
- Employment type: CIVILSERVANT | Start age: 21 | Retirement: 60 (early retirement common) | ANZSCO: 441211
- Source: Crown Employees (Police Officers – 2024) Award; PANSW Award 2024; NSW Police Recruitment "Salary and Benefits"
- Curve shape: **Step-function** — probationary constable → constable → senior constable → sergeant; large 25%+ phased increases over 2024–2027 award.

| Age | 21 | 23 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,900 | 7,350 | 8,500 | 9,500 | 10,500 | 11,500 | 12,500 | 13,500 | 14,000 | 14,200 | 14,200 |

### 16. Firefighter (Fire & Rescue NSW)
- Employment type: CIVILSERVANT | Start age: 22 | Retirement: 60 | ANZSCO: 441111
- Source: Crown Employees (FRNSW Permanent Firefighting Staff) Award 2024 (3-yr term, 8/6/6 phasing); Fire Brigade Employees' Union NSW
- Curve shape: **Step-function**

| Age | 22 | 24 | 26 | 29 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 6,060 | 6,990 | 7,250 | 7,500 | 7,900 | 8,500 | 9,200 | 9,500 | 9,600 | 9,600 | 9,600 |

### 17. ADF Soldier (Australian Defence Force, Army/Navy/RAAF)
- Employment type: CIVILSERVANT | Start age: 19 | Retirement: 55 (early service retirement) | ANZSCO: 4413
- Source: ADF Military Salary – Permanent Rates eff 6 November 2025 (DFRT Det. 11/2025); pay-conditions.defence.gov.au; WageCalculator ADF
- Curve shape: **Step-function** — Recruit → Private → Corporal → Sergeant → WO2/WO1 → Officer commission paths.

| Age | 19 | 21 | 24 | 28 | 32 | 36 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,040 | 6,590 | 7,500 | 8,500 | 9,200 | 9,700 | 10,200 | 10,500 | 10,500 | 10,500 |

### 18. Local Council Officer
- Employment type: CIVILSERVANT | Start age: 24 | Retirement: 65 | ANZSCO: 599912
- Source: Local Government Industry Award MA000112; state Local Government enterprise agreements
- Curve shape: **Step-function**

| Age | 24 | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,400 | 6,100 | 6,900 | 7,800 | 8,600 | 9,200 | 9,600 | 9,800 | 9,800 | 9,800 |

### 19. Judge / Magistrate
- Employment type: CIVILSERVANT | Start age: 45 (typical bench appointment age) | Retirement: 70 (statutory) | ANZSCO: 271111
- Source: Commonwealth Remuneration Tribunal (Judicial Offices) Determination 2024 — Federal/Supreme Court Puisne Judge A$517,650 from 1 Jul 2024; NSW & SA Remuneration Tribunals 2024
- Curve shape: **Step-function** — flat very-high pay at appointment, with periodic Remuneration Tribunal increases.

| Age | 45 | 48 | 52 | 56 | 60 | 65 | 70 |
|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 31,000 | 33,000 | 35,000 | 36,500 | 38,000 | 40,000 | 42,000 |

---

### 20. Carpenter
- Employment type: SELFEMPLOYEDINCOME (50%+ of qualified tradies are sole traders) | Start age: 21 (post-apprenticeship) | Retirement: 60 | ANZSCO: 331212
- Source: Fair Work Building and Construction General On-site Award MA000020; SEEK average A$70,000; ABS EEH data; upcover blog
- Curve shape: **Logarithmic saturation** with mild **hump-shape** late-career physical decline.

| Age | 17 (apprentice) | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 2,200 | 5,000 | 6,500 | 7,400 | 7,800 | 8,000 | 7,900 | 7,700 | 7,400 | 7,000 |

### 21. Electrician
- Employment type: SELFEMPLOYEDINCOME | Start age: 21 | Retirement: 62 | ANZSCO: 341111
- Source: Fair Work Electrical, Electronic & Communications Contracting Award MA000025; Simpro electrician salary breakdown (avg A$90–110k 2024)
- Curve shape: **Logarithmic saturation**

| Age | 17 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 2,500 | 6,200 | 7,500 | 8,500 | 9,000 | 9,300 | 9,500 | 9,500 | 9,400 | 9,200 |

### 22. Plumber
- Employment type: SELFEMPLOYEDINCOME | Start age: 21 | Retirement: 60 | ANZSCO: 334113
- Source: Plumbing and Fire Sprinklers Award MA000036; upcover (A$75-110k); Indeed (avg A$47.19/hr)
- Curve shape: **Logarithmic saturation**

| Age | 17 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 2,500 | 6,200 | 7,800 | 8,800 | 9,200 | 9,400 | 9,500 | 9,400 | 9,000 | 8,500 |

### 23. Bricklayer
- Employment type: SELFEMPLOYEDINCOME | Start age: 21 | Retirement: 58 | ANZSCO: 331111
- Source: Building and Construction General On-site Award; Educube.com.au (avg A$70k+); SEEK
- Curve shape: **Hump-shaped (physical decline)** — peak ~40–45, decline due to back/joint wear.

| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,200 | 6,500 | 7,200 | 7,700 | 7,900 | 7,800 | 7,300 | 6,700 | 6,200 |

### 24. Painter
- Employment type: SELFEMPLOYEDINCOME | Start age: 21 | Retirement: 60 | ANZSCO: 332211
- Source: Building and Construction General On-site Award MA000020; SEEK avg A$65–80k
- Curve shape: **Hump-shaped**

| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 4,800 | 5,800 | 6,400 | 6,700 | 6,800 | 6,700 | 6,400 | 6,000 | 5,500 |

### 25. HVAC / Refrigeration Mechanic
- Employment type: EMPLOYEESALARY (often firm employees) | Start age: 21 | Retirement: 62 | ANZSCO: 342111
- Source: SEEK (A$85–105k tech); Indeed avg A$96,037; Fair Work Manufacturing Award
- Curve shape: **Logarithmic saturation**

| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,800 | 7,200 | 8,200 | 8,800 | 9,200 | 9,400 | 9,400 | 9,300 | 9,100 |

### 26. Concreter
- Employment type: SELFEMPLOYEDINCOME | Start age: 20 | Retirement: 58 | ANZSCO: 821712
- Source: Building & Construction General On-site Award; SEEK A$70–90k
- Curve shape: **Hump-shaped (physical decline)**

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,200 | 6,400 | 7,100 | 7,500 | 7,700 | 7,500 | 7,000 | 6,400 | 5,900 |

---

### 27. Mining Engineer
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 60 | ANZSCO: 233611
- Source: Engineers Australia Engineering Labour Market Overview Aug 2024; Globe 24-7 FIFO engineer survey (entry A$90–120k, mid A$130–160k, senior A$160–200k+, exec A$250k+)
- Curve shape: **Concave growth (sustained)**

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 7,500 | 9,500 | 12,000 | 14,500 | 16,500 | 18,000 | 19,000 | 19,500 | 19,000 |

### 28. Mining Truck Driver / Heavy Equipment Operator (FIFO)
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 60 | ANZSCO: 733101
- Source: Yahoo Finance (SEEK miner A$125–145k, supervisor A$250k); Jooble (mining FIFO avg A$133k); Airswift FIFO breakdown
- Curve shape: **Logarithmic saturation**

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 8,000 | 9,800 | 11,000 | 11,800 | 12,200 | 12,500 | 12,500 | 12,400 | 12,200 |

### 29. FIFO Tradesperson (qualified, e.g. mine electrician / boilermaker)
- Employment type: EMPLOYEESALARY | Start age: 24 | Retirement: 58 | ANZSCO: 341111 / 322311
- Source: Indeed/Glassdoor 2025 FIFO trades A$110–140k; australiajobly.com FIFO Australia 2024-25
- Curve shape: **Logarithmic saturation**

| Age | 24 | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 9,200 | 10,500 | 11,500 | 12,200 | 12,500 | 12,500 | 12,400 | 12,000 | 11,500 |

### 30. Geologist
- Employment type: EMPLOYEESALARY | Start age: 24 | Retirement: 65 | ANZSCO: 234411
- Source: SEEK (A$110-130k); Glassdoor (Mine Geologist avg A$137k); Indeed avg A$109k
- Curve shape: **Concave growth (sustained)**

| Age | 24 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 6,500 | 8,500 | 10,500 | 12,000 | 13,000 | 14,000 | 14,500 | 14,500 | 14,300 | 13,800 |

---

### 31. Factory / Production Operator
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 65 | ANZSCO: 832
- Source: Manufacturing & Associated Industries Award MA000010 (C14 entry, eff July 2024 ~A$48,000)
- Curve shape: **Near-linear growth**

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 4,000 | 4,500 | 4,800 | 5,100 | 5,300 | 5,500 | 5,700 | 5,800 | 5,800 | 5,800 | 5,800 |

### 32. Welder / Boilermaker
- Employment type: EMPLOYEESALARY (often, sometimes self-employed) | Start age: 21 | Retirement: 60 | ANZSCO: 322311
- Source: Manufacturing Award MA000010 C10 base ~A$53,700; SEEK A$75-110k; FIFO/mining A$120-160k
- Curve shape: **Logarithmic saturation**

| Age | 17 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 2,400 | 5,500 | 6,800 | 7,800 | 8,400 | 8,800 | 9,000 | 9,000 | 8,800 | 8,500 |

### 33. Warehouse Worker
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 65 | ANZSCO: 741111
- Source: Storage Services and Wholesale Award MA000084; SEEK A$60-70k; Indeed A$32.52/hr
- Curve shape: **Near-linear growth**

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 4,200 | 4,700 | 5,000 | 5,200 | 5,400 | 5,500 | 5,600 | 5,600 | 5,600 | 5,600 | 5,600 |

### 34. Machine Operator
- Employment type: EMPLOYEESALARY | Start age: 20 | Retirement: 65 | ANZSCO: 7111
- Source: Manufacturing Award; SEEK A$65-80k; Heavy Equipment Operator A$80-100k
- Curve shape: **Near-linear growth**

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 4,800 | 5,400 | 5,800 | 6,200 | 6,500 | 6,700 | 6,800 | 6,800 | 6,800 | 6,800 |

---

### 35. Truck Driver (HR/HC/MC long-haul)
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 65 | ANZSCO: 733111
- Source: Road Transport (Long Distance Operations) Award; Indeed (A$37.84/hr avg, 3,200 reports); NatRoad 2024 wage increase; tokhidrivingsolutions guide
- Curve shape: **Logarithmic saturation**

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,200 | 5,800 | 6,400 | 6,800 | 7,100 | 7,200 | 7,300 | 7,300 | 7,200 | 7,000 |

### 36. Bus Driver
- Employment type: EMPLOYEESALARY | Start age: 25 | Retirement: 65 | ANZSCO: 731211
- Source: Passenger Vehicle Transportation Award MA000063; Indeed (avg A$36.83/hr)
- Curve shape: **Near-linear growth**

| Age | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,200 | 5,500 | 5,800 | 6,000 | 6,100 | 6,200 | 6,200 | 6,200 | 6,200 | 6,200 |

### 37. Train Driver
- Employment type: CIVILSERVANT (state rail) | Start age: 26 | Retirement: 62 | ANZSCO: 731111
- Source: Sydney Trains & NSW TrainLink EA 2025; Metro Trains Melbourne EA 2023; Glassdoor (Metro Melbourne avg A$125k)
- Curve shape: **Step-function**

| Age | 26 | 28 | 30 | 33 | 36 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 7,500 | 8,800 | 9,500 | 10,200 | 10,800 | 11,200 | 11,500 | 11,500 | 11,500 | 11,500 |

### 38. Postal Worker (Australia Post)
- Employment type: EMPLOYEESALARY (Australia Post is a GBE) | Start age: 20 | Retirement: 65 | ANZSCO: 591211
- Source: Australia Post Enterprise Agreement 2024 (approved 11 Oct 2024, 12.5% over 3yrs); CWU
- Curve shape: **Near-linear growth**

| Age | 20 | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 4,200 | 4,500 | 4,800 | 5,000 | 5,300 | 5,500 | 5,700 | 5,800 | 5,800 | 5,800 | 5,800 |

---

### 39. Chef
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 60 | ANZSCO: 351311
- Source: Fair Work Restaurant Industry Award MA000119 (from 1 July 2024); SEEK Chef salary
- Curve shape: **Hump-shaped (physical decline)** — peak 35–45 from head chef wages, decline due to physical and unsocial-hours toll.

| Age | 22 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 4,800 | 5,400 | 6,000 | 6,800 | 7,500 | 7,800 | 7,500 | 7,000 | 6,500 | 6,000 |

### 40. Hairdresser
- Employment type: SELFEMPLOYEDINCOME (often salon contractor / chair rent) | Start age: 21 | Retirement: 60 | ANZSCO: 391111
- Source: Fair Work Hair and Beauty Industry Award MA000005 (eff 1 July 2024 A$25.65/hr Lvl 1); SEEK
- Curve shape: **Logarithmic saturation**

| Age | 21 | 24 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 4,300 | 5,000 | 5,600 | 6,200 | 6,500 | 6,700 | 6,800 | 6,800 | 6,700 | 6,500 |

### 41. Hotel Receptionist
- Employment type: EMPLOYEESALARY | Start age: 20 | Retirement: 65 | ANZSCO: 542114
- Source: Hospitality Industry (General) Award MA000009; SEEK A$55-65k
- Curve shape: **Near-linear growth**

| Age | 20 | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 4,200 | 4,600 | 4,900 | 5,100 | 5,300 | 5,400 | 5,500 | 5,500 | 5,500 | 5,500 | 5,500 |

### 42. Barista
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 60 | ANZSCO: 431111
- Source: Restaurant Industry Award MA000119; Hospitality Award
- Curve shape: **Near-linear growth** (often a transitional career)

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 3,950 | 4,300 | 4,500 | 4,700 | 4,900 | 5,000 | 5,100 | 5,100 | 5,100 | 5,100 |

---

### 43. Retail Salesperson
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 65 | ANZSCO: 621111
- Source: General Retail Industry Award MA000004; ABS Aug 2025 Sales Assistants median A$631/wk (now Lvl 1 ~A$52k FT)
- Curve shape: **Near-linear growth**

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 3,950 | 4,400 | 4,600 | 4,900 | 5,100 | 5,200 | 5,300 | 5,400 | 5,400 | 5,400 | 5,400 |

### 44. Real Estate Agent
- Employment type: SELFEMPLOYEDINCOME (commission-based) | Start age: 22 | Retirement: 65 | ANZSCO: 612115
- Source: Real Estate Industry Award MA000106; Glassdoor (avg A$110k, top earners up to A$300k+); Indeed avg A$89,914
- Curve shape: **Concave growth (sustained)**

| Age | 22 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 4,500 | 5,800 | 7,500 | 9,500 | 11,000 | 12,500 | 13,500 | 14,000 | 14,000 | 13,500 | 12,500 |

### 45. Insurance Agent (Broker)
- Employment type: SELFEMPLOYEDINCOME (or commission EMPLOYEESALARY) | Start age: 22 | Retirement: 65 | ANZSCO: 611211
- Source: ERI SalaryExpert (avg A$109,683); Hays FY24/25 Insurance Salary Guide
- Curve shape: **Concave growth (sustained)**

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,000 | 5,800 | 7,300 | 8,800 | 10,000 | 11,000 | 11,500 | 11,800 | 11,800 | 11,500 |

---

### 46. Software Developer
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 60 | ANZSCO: 261312
- Source: Hays Salary Guide FY24/25 (Junior A$80-90k, Mid A$90-115k, Senior A$120-150k+); Robert Half IT 2025
- Curve shape: **Concave growth (sustained)**

| Age | 22 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 7,000 | 8,500 | 10,000 | 11,500 | 13,000 | 13,800 | 14,200 | 14,500 | 14,500 | 14,500 |

### 47. Data Analyst
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 65 | ANZSCO: 224711
- Source: Hays FY24/25; SEEK avg A$100-120k mid; Lumify Learn IT salary guide
- Curve shape: **Concave growth (sustained)**

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 6,500 | 8,000 | 9,500 | 11,000 | 12,000 | 12,800 | 13,000 | 13,000 | 13,000 | 13,000 |

### 48. Civil Engineer
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 65 | ANZSCO: 233211
- Source: Engineers Australia Labour Market Overview Aug 2024 (avg A$118k all engineering); ConsultANZ Recruitment 2025; Indeed avg A$101,707
- Curve shape: **Concave growth (sustained)**

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 6,000 | 7,500 | 9,200 | 11,000 | 12,500 | 13,800 | 14,800 | 15,500 | 15,500 | 15,200 |

### 49. Mechanical Engineer
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 65 | ANZSCO: 233512
- Source: Engineers Australia; Glassdoor avg A$93,500; blufutur.com.au engineer breakdown
- Curve shape: **Concave growth (sustained)**

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,800 | 7,200 | 8,800 | 10,500 | 12,000 | 13,000 | 13,800 | 14,200 | 14,200 | 14,000 |

### 50. Accountant (CPA)
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 65 | ANZSCO: 221111
- Source: PayScale CPA Australia (entry A$68,314 → senior A$130k+); Indeed A$90,148; Charles Sturt 2024
- Curve shape: **Concave growth (sustained)**

| Age | 22 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,700 | 6,800 | 8,000 | 9,500 | 10,800 | 11,800 | 12,500 | 13,000 | 13,200 | 13,200 | 13,000 |

### 51. Financial Analyst
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 60 | ANZSCO: 222311
- Source: Hays Salary Guide FY24/25; SEEK avg A$100-120k mid
- Curve shape: **Concave growth (sustained)**

| Age | 22 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 6,500 | 8,000 | 9,500 | 11,200 | 12,500 | 13,500 | 14,500 | 15,000 | 15,200 | 15,200 |

### 52. Bank Officer
- Employment type: EMPLOYEESALARY | Start age: 21 | Retirement: 65 | ANZSCO: 552314
- Source: Banking, Finance & Insurance Award MA000019; Hays FY24/25 Branch Manager A$90-130k
- Curve shape: **Concave growth (sustained)**

| Age | 21 | 24 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,200 | 6,000 | 7,200 | 8,500 | 9,500 | 10,200 | 10,800 | 11,000 | 11,000 | 11,000 | 11,000 |

### 53. HR Manager
- Employment type: EMPLOYEESALARY | Start age: 24 | Retirement: 65 | ANZSCO: 132311
- Source: Hays Salary Guide FY24/25 (HR Manager Sydney A$120-140k)
- Curve shape: **Concave growth (sustained)**

| Age | 24 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,800 | 7,200 | 8,800 | 10,200 | 11,500 | 12,500 | 13,000 | 13,200 | 13,200 | 13,000 |

### 54. Project Manager (construction / IT)
- Employment type: EMPLOYEESALARY | Start age: 26 | Retirement: 65 | ANZSCO: 511112
- Source: Hays FY24/25 (Construction PM A$130-170k; IT PM A$135-155k)
- Curve shape: **Concave growth (sustained)**

| Age | 26 | 30 | 34 | 38 | 42 | 46 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 7,500 | 9,000 | 10,500 | 12,000 | 13,200 | 14,000 | 14,500 | 14,800 | 14,800 | 14,500 |

### 55. Quality Controller / QA Officer
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 65 | ANZSCO: 312911
- Source: SEEK A$70-85k; Manufacturing Award
- Curve shape: **Near-linear growth**

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,300 | 6,000 | 6,500 | 7,000 | 7,400 | 7,700 | 8,000 | 8,000 | 8,000 | 8,000 |

### 56. Journalist
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 65 | ANZSCO: 212412
- Source: Journalists Published Media Award MA000067; SEEK avg A$70-90k
- Curve shape: **Concave growth (sustained)**

| Age | 22 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,200 | 5,800 | 6,500 | 7,200 | 7,800 | 8,200 | 8,500 | 8,800 | 8,800 | 8,800 | 8,800 |

### 57. Graphic Designer
- Employment type: SELFEMPLOYEDINCOME (often freelance) | Start age: 22 | Retirement: 65 | ANZSCO: 232411
- Source: Hays FY24/25; SEEK (entry A$60-70k, mid A$75-95k, senior A$100-130k)
- Curve shape: **Concave growth (sustained)**

| Age | 22 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,100 | 5,800 | 6,500 | 7,200 | 8,000 | 8,800 | 9,500 | 10,000 | 10,000 | 10,000 | 10,000 |

### 58. Architect
- Employment type: SELFEMPLOYEDINCOME (private practice) | Start age: 24 | Retirement: 67 | ANZSCO: 232111
- Source: Hays FY24/25 (Grad A$65-90k, Project A$95-135k, Senior A$110-160k)
- Curve shape: **Concave growth (sustained)**

| Age | 24 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 | 67 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,800 | 7,200 | 8,800 | 10,500 | 11,800 | 12,800 | 13,500 | 13,800 | 13,800 | 13,500 | 13,000 |

---

### 59. CEO / Managing Director of SME
- Employment type: SELFEMPLOYEDINCOME (typically owner-operator) | Start age: 35 | Retirement: 65 | ANZSCO: 111111
- Source: Hays Salary Guide FY24/25; Morgan McKinley Australia 2025 (SME CEO A$250-400k + bonus)
- Curve shape: **Concave growth (sustained)**

| Age | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 17,000 | 22,000 | 26,000 | 29,000 | 30,000 | 30,000 | 28,000 |

### 60. Finance Manager / CFO
- Employment type: EMPLOYEESALARY | Start age: 30 | Retirement: 65 | ANZSCO: 132211
- Source: Hays FY24/25 (Sydney Finance Manager A$135-175k); Morgan McKinley 2025 CFO A$225-250k mid; Robert Half 2024
- Curve shape: **Concave growth (sustained)**

| Age | 30 | 34 | 38 | 42 | 46 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 11,000 | 13,500 | 15,500 | 17,500 | 19,500 | 21,000 | 22,000 | 22,500 | 22,000 |

### 61. Independent IT Consultant
- Employment type: SELFEMPLOYEDINCOME (Pty Ltd contractor) | Start age: 30 | Retirement: 65 | ANZSCO: 261111
- Source: Hays IT Contractor Rates Guide FY24/25 (Solutions Architect A$1,100-1,240/day; Cyber GRC A$1,100/day; Program Director up to A$1,680/day)
- Curve shape: **Concave growth (sustained)**

| Age | 30 | 34 | 38 | 42 | 46 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 13,000 | 16,000 | 18,500 | 20,500 | 22,000 | 23,000 | 23,500 | 23,000 | 22,000 |

---

### 62. Solicitor / Lawyer
- Employment type: EMPLOYEESALARY | Start age: 24 | Retirement: 65 | ANZSCO: 271311
- Source: SEEK Lawyer Salary in Australia; Beacon Legal Private Practice Salary 2024; Taylor Root 2024
- Curve shape: **Concave growth (sustained)**

| Age | 24 | 27 | 30 | 34 | 38 | 42 | 46 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 6,000 | 7,500 | 9,500 | 11,500 | 13,500 | 15,000 | 16,500 | 18,000 | 18,500 | 18,500 | 18,000 |

### 63. Barrister
- Employment type: SELFEMPLOYEDINCOME (sole practitioner / chamber) | Start age: 30 | Retirement: 70 | ANZSCO: 271111
- Source: ATO Taxation Statistics (Barristers high average income, large gender gap); Astor Legal 2024; PayScale Barrister
- Curve shape: **Gamma / log-normal** — slow start due to early-career building reputation, peak 45–60.

| Age | 30 | 33 | 36 | 40 | 45 | 50 | 55 | 60 | 65 | 70 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 5,500 | 8,500 | 11,500 | 15,000 | 18,500 | 21,500 | 23,000 | 22,500 | 20,000 | 17,000 |

---

### 64. Farmer (broadacre / livestock owner-operator)
- Employment type: SELFEMPLOYEDINCOME | Start age: 25 | Retirement: 70 | ANZSCO: 121
- Source: ABARES Snapshot Australia's Agricultural Workforce 2023; Jobs and Skills Australia Agriculture Industry profile (median A$1,358/wk); SEEK
- Curve shape: **Hump-shaped (physical decline)** — peak around age 45–55; some self-employed continue much later but reduced output.

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 70 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 4,800 | 5,800 | 6,800 | 7,500 | 8,000 | 8,000 | 7,800 | 7,200 | 6,500 | 5,500 |

### 65. Agricultural Worker (employed farm labourer)
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 65 | ANZSCO: 8413
- Source: Pastoral Award MA000035; Horticulture Award MA000028; Jobted Australia (avg A$24.09/hr); Terratern guide
- Curve shape: **Near-linear growth**

| Age | 19 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gross monthly (A$) | 3,950 | 4,300 | 4,500 | 4,700 | 4,800 | 5,000 | 5,200 | 5,200 | 5,200 | 5,200 | 5,200 |

---

## Methodology

**Reference year**: 2024–2026, anchored on the Fair Work Annual Wage Review of 3 June 2024 (+3.75% to award rates and the National Minimum Wage to A$915.90/wk = A$24.10/hr), the November 2025 ABS Average Weekly Earnings release (full-time adults A$2,051.10/wk seasonally adjusted), and the 1 July 2025 increase (Fair Work Ombudsman 1 July 2025 media release: *"The new National Minimum Wage applying from today is $948 per week (based on a 38-hour week for a full-time employee), or $24.95 per hour. This is an increase from the 2024-25 rates of $915.90 per week and $24.10 per hour."*). Public-sector enterprise agreements (APS 2024-2027, ATO EA 2024, NSW Police Award 2024, FRNSW Award 2024, ADF Det. 11/2025) provide step-function pay grids.

**Conversion**: gross monthly = annual / 12. Where award rates were weekly: monthly = weekly × 52 / 12. Hourly award rates assume 38 ordinary hours/week × 52 weeks. Casual loading (typically 25%) and overtime/penalty rates are EXCLUDED to preserve "ordinary time earnings" comparable to the Belgian gross-monthly convention.

**Self-employed**: For sole-trader tradies, GPs, dentists, real estate agents, farmers, and barristers, gross monthly = gross business income before income tax and business expenses, derived from ATO Taxation Statistics where available, otherwise from industry surveys (RACGP, ADA, Hays, SEEK).

---

## Income Curve Archetypes (mathematical forms)

1. **Step-function** — `S(t) = S_k for t ∈ [t_k, t_{k+1})` with discrete jumps. Australian examples: APS, Police, Firefighter, ADF, Teachers, Train Driver, University Academic, Judge. Anchored in enterprise agreements or award classifications.

2. **Logarithmic saturation** — `S(t) = S_min + (S_max - S_min) · (1 - e^(-k·t))` or `S(t) = a + b·ln(1 + t)`. Australian examples: Nurses, tradies (electrician, plumber, carpenter, welder), pharmacists, truck drivers, hairdressers, mining truck drivers.

3. **Concave growth (sustained)** — `S(t) = S_min + a·t^β` with β < 1 (no hard plateau). Australian examples: civil/mechanical/mining engineers, accountants, financial analysts, software developers, project managers, lawyers, architects, finance managers, real estate, IT consultants.

4. **Gamma / log-normal** — `S(t) = A · t^α · e^(-β·t)`. Slow start, peak at 48–55, gradual decline. Australian examples: GPs (post-Fellowship ramp), specialist anaesthetists/cardiologists, dentists, barristers.

5. **Hump-shaped (physical decline)** — `S(t) = a + b·t - c·t²` with c > 0 and peak well before retirement. Australian examples: bricklayers, concreters, painters, chefs, farmers (owner-operator).

6. **Near-linear growth** — `S(t) = a + b·t` with small b. Australian examples: childcare workers, aged care workers, retail salespersons, postal workers, warehouse workers, machine operators, agricultural workers, bus drivers, hotel receptionists, baristas, quality controllers.

---

## Key Australian Parameters

**Retirement-age regime**
- **Age Pension age**: 67 (since 1 July 2023, applies to anyone born after 1 January 1957).
- **Superannuation preservation age**: 60 (born after 1 July 1964).
- **Defence Force**: many roles permit retirement after 20 years' service with indexed pension (DFRDB / ADF Super / MSBS); modelled here at 55 for "soldier" roles.
- **Police**: NSW Police preservation/early-retirement schemes typically allow 55–60; modelled at 60.
- **APS**: Commonwealth Superannuation Scheme (CSS, closed 1990), PSS (closed 2005), PSSap (since 2005). Most retire 60–65.
- **Self-employed professionals** (GPs, specialists, dentists, lawyers, accountants, architects): no statutory retirement age; commonly work to 65–70+.
- **Judges**: statutory retirement age of 70 for federal judicial officers (s 72 of the Constitution); 72 in some states.

**Wage indexation**
- **Annual Wage Review** by the Fair Work Commission (June each year, takes effect 1 July). FY24 = +3.75%, FY25 = +3.5%.
- **Enterprise Bargaining Agreements (EBAs)** — typically 3-year cycles; the APS 2024-2027 EA delivers approximately 11.2% over three years per the National Archives of Australia Enterprise Agreement 2024–2026, clause 19: *"4.0 per cent from the first full pay period on or after 1 March 2024 (the 14 March 2024); 3.8 per cent from the first full pay period on or after 1 March 2025 (the 13 March 2025); and 3.4 per cent from the first full pay period on or after 1 March 2026 (the 12 March 2026)."*
- **Public sector wage caps**: NSW abolished its 3% cap in mid-2023; Victoria, Queensland, WA also lifted caps in 2023–2024.

**Superannuation Guarantee**
- **11.5% from 1 July 2024**, **12% from 1 July 2025**. Paid by the **employer on top of ordinary time earnings**. CRITICAL DIFFERENCE FROM BELGIUM: in Belgium, employer social-security contributions are embedded in the gross-to-net wedge; in Australia, super is paid in addition to the headline salary and accrues in a dedicated retirement account.
- **APS** receives 15.4% super; **ADF** receives 16.4% (per Commonwealth Superannuation Corporation and ADF Pay & Conditions: *"As a member of the Defence Force, your employer contributes 16.4% of your super salary into your ADF Super account"*); **universities** typically receive 17% per ANU Enterprise Agreement 2023–2026 clause 25.1: *"the University will maintain employer superannuation contributions… at the rate of 17% of salary"* (confirmed identically in the University of Melbourne Enterprise Agreement 2024 and Monash University arrangements via the UniSuper Deed of Covenant).

**Regional wage variation**
- **Mining states (WA, NT, QLD)** show consistent premium: ABS Mining industry median A$2,761/wk Aug 2025 (vs national A$1,425). FIFO and remote roles add 15–25% location loadings.
- Per the ABS Average Weekly Earnings, Australia, November 2025 release (published 26 February 2026), the ACT recorded the highest AWOTE at A$2,249.0/wk (trend), followed by Western Australia at A$2,189.2 and New South Wales at A$2,086.8.
- **Regional/rural** generally pays 10–20% below metropolitan, except in mining hubs and resource towns (Port Hedland, Karratha, Mount Isa).

**13th month / leave loading**
- Australian employees do **NOT** receive a 13th-month payment (unlike Belgium's double pécule de vacances + prime de fin d'année).
- **17.5% annual leave loading** applies to the four weeks of annual leave for award-covered employees = **(4/52) × 17.5% ≈ 1.35% of annual salary** as a top-up paid when leave is taken.

---

## Confidence Levels

**High confidence** (award-based, public-sector pay scales, ABS EEH-confirmed)
- Registered Nurse, Aged Care Worker, Primary/Secondary Teacher, University Lecturer, APS Officer, Police Officer, Firefighter, ADF Soldier, Local Council Officer, Judge/Magistrate, Train Driver, Postal Worker (EA), TAFE Teacher, Pharmacist (Indeed n=1,800), Childcare Worker, Bus Driver (Indeed n=704), Truck Driver (Indeed n=3,100), Retail Salesperson, Hotel Receptionist.

**Medium confidence** (industry surveys, Hays/Robert Half/SEEK aggregates)
- Software Developer, Data Analyst, Civil/Mechanical/Mining Engineer, Accountant (CPA), Financial Analyst, Bank Officer, HR Manager, Project Manager, Quality Controller, Journalist, Graphic Designer, Architect, Finance Manager/CFO, Solicitor, Carpenter, Electrician, Plumber, HVAC, Welder, Warehouse Worker, Machine Operator, Chef, Hairdresser, Barista, Insurance Agent, Geologist, FIFO Tradesperson, Mining Truck Driver, Concreter, Painter, Factory Worker, Agricultural Worker.

**Lower confidence** (self-employed, ATO data shows wide variance, sample-size dependent)
- GP, Specialist Anaesthetist, Cardiologist, Dentist, Barrister, Real Estate Agent, CEO/MD SME, Independent IT Consultant, Farmer, Bricklayer (sole trader).

---

## Recommendations

**For immediate JSON assembly (no extra research):** the 65 profession blocks above contain the eight fields the ICM requires (colloquial name, employment type, ANZSCO, start age, retirement age, age→gross-monthly curve, archetype, source). Each row uses a consistent vocabulary: `EMPLOYEESALARY` / `CIVILSERVANT` / `SELFEMPLOYEDINCOME` and one of six archetype strings (`step_function`, `log_saturation`, `concave_growth`, `gamma_lognormal`, `hump_shape`, `near_linear`). Use the colloquial name as the JSON key.

**Encode Australia-specific parameters as constants in the model:**
- `age_pension_age = 67`; `super_preservation_age = 60`; `super_guarantee_rate = 0.115 (FY25) → 0.12 (from 1 Jul 2025)`; `medicare_levy = 0.02`; `default_employer_super_on_top = TRUE` (the Belgian dataset embeds employer SS — flip this flag).
- `annual_wage_indexation = 3.5% – 4.0%` for award-bound professions; `EBA_step_indexation = 3.4% – 4.0%` for APS, police, firefighters, ADF.
- `leave_loading = 0.0135 × gross` for award-covered employees (no 13th month).

**Stage 2 enrichments (if budget allows):**
1. Use ABS Employee Earnings and Hours (EEH) confidentialised microdata cube to refine the 10-year median trajectories for the medium-confidence professions, especially trades and manufacturing where industry surveys diverge by 15–20%.
2. Pull ATO Individuals Statistics (Table 14, Occupation by Income) for self-employed professions to get more accurate income distributions for GPs, specialists, lawyers, farmers, and tradies.
3. Add 4–5 additional state-specific points (NSW vs WA vs Tas) for FIFO, mining, and police roles to capture the location premium parametrically.

**Benchmarks that would change the modelling:**
- If super guarantee rises **above 12%** (next legislated step would require new act): increase `super_on_top` constant and re-run all employee net wealth simulations.
- If a **mining downturn** drops Mining median below 1.5× national (currently 1.94×): reduce mining-truck-driver, FIFO, and mining-engineer curves by 15–20%.
- If the Fair Work Annual Wage Review delivers **>5%** in any year: re-anchor award-bound curves (aged care, childcare, retail, hospitality) to the new base.
- If the **ADF 16.4% super rate** is harmonised down to the civilian 12%: reduce the ADF lifetime savings benefit accordingly.

---

## Caveats

1. **Self-employed income data has wide dispersion**: GPs, specialists, dentists, barristers, real estate agents, and CEOs/founders show coefficient of variation often above 50% in ATO data. The point estimates above are medians/means; for a Monte-Carlo ICM, attach a profession-specific σ to the curve.
2. **Mid-career salary plateau timing is approximate**: NSW teacher pay actually plateaus at Step 7 (~10 years), but the model uses ages 35–45 as a smoothing range. Same applies to APS and ADF.
3. **2024–2026 boundary**: post-1 July 2025 data is partial; the November 2025 ABS release was the latest available at time of compilation. The 12% super and A$948/wk minimum wage are in force for FY26.
4. **Award rates vs market**: for tradies, ICT, healthcare allied professions, and chefs, market rates exceed award minima by 10–30%. We modelled market rates, not award floors, except for childcare, aged care, retail, hospitality, and agricultural workers where the award is the binding constraint for most workers.
5. **GP income**: the Alecto Australia Annual GP Salary Survey, October 2025 reports *"the average GP salary in Australia is $345,000 for GPs who work 8 or more sessions per week (full-time). The annual General Practitioner salary for part-time GPs, working 7 sessions or less per week, amounts to an average of $240,000 pa."* This is a survey-based forecast/observation, not an official ATO statistic, and survey response self-selection may inflate the figure.
6. **Specialist doctor salary distribution is bimodal**: public staff-specialist consultants earn substantially less than private VMOs; the curve presented blends both modes weighted by typical career composition.
7. **Conflicting figures handled** — for nurses we anchored on state award scales (Lerna/VU/NSW Health) rather than the IDP IELTS A$70-95k range which is lower (the IDP figure appears to be average employee earnings, not full-time-equivalent). For GPs we used the Alecto 2025 survey (A$345k full-time) which is higher than the older A$200-350k industry estimates but consistent with PassGP, Medrecruit, and the 2026 Transition Medical guide.
8. **Curve shape archetypes are stylised approximations**: real career income paths have noise, promotion shocks, and occasional plateaus or jumps. The six archetypes are intended for curve-fitting in the ICM, not deterministic prediction of an individual's lifetime income.
9. **Future indexation should be modelled as exogenous**: the dataset is in nominal 2024–2026 AUD; the ICM should layer CPI/wage indexation on top rather than bake it into the curve.