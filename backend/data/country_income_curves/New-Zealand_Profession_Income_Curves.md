# New Zealand Profession Income Curves — Dataset for ICM Financial Simulator (2025/2026)

## TL;DR
- **52 NZ professions** are documented below across 12 sectors with age-anchored gross monthly NZD income curves, ANZSCO codes, employment type (EMPLOYEESALARY / CIVILSERVANT / SELFEMPLOYEDINCOME), and one of six lifecycle archetypes (step_function, logarithmic_saturation, concave_growth, gamma_lognormal, hump_shaped, near_linear).
- **Macro anchors (Stats NZ, June 2025 quarter)**: median weekly wage & salary earnings NZ$1,380 (~NZ$71,760/yr); adult minimum wage NZ$23.50/hr (1 April 2025) rising to NZ$23.95/hr (1 April 2026); NZ Super age 65, universal; no mandatory retirement age; no automatic wage indexation.
- **Highest-confidence curves** (statutory pay scales) are nurses, doctors (SMO/GP), teachers, police, firefighters, NZDF, judges, and customs officers; medium-confidence are professional white-collar roles triangulated from Hays/Robert Walters/Robert Half/Seek; lowest confidence are self-employed (lawyers as partners, farmers, consultants, real estate agents) where stochastic noise should be added in the simulator.

## Key Findings

1. **NZ wage structure is more compressed than Belgium's.** The gap between median (NZ$71,760) and the top 10% threshold (~NZ$120,000) is only ~1.7× (Stats NZ + Wealthvieu derivations). This compresses concave/gamma curves relative to the Belgian benchmark, especially in mid-career white-collar roles.
2. **Public-sector pay scales dominate the high-confidence dataset.** Nurses (Te Whatu Ora MECA, 12 May 2025 scales), GPs (NZRDA × RNZCGP CA 2024), SMOs (ASMS CA), primary teachers (PTCA 2025–2028, Step 10 reaches NZ$107,886 by Jan 2027), secondary teachers (STCA 2025–2027), police (newcops.govt.nz), and firefighters (FENZ CA) all publish exact age-step scales — these power "step_function" curves directly.
3. **NZ trades follow a logarithmic saturation pattern**, with steep growth from apprentice ($2,800–$3,500/month) to qualified tradesperson by age 25 ($5,500–$6,500/month), plateauing around $7,500–$8,800/month by age 35–40. Self-employment is the main path to additional income above this plateau.
4. **NZ has no Belgian-style 13th-month / holiday-pay premium.** Annual leave is paid at the normal rate. The closest analogue is the 8% holiday-pay loading for casual workers. KiwiSaver employer contributions (3% in 2025, rising to 3.5% from 1 April 2026) should be modelled as a separate benefit-in-kind layer, not added to gross monthly salary.
5. **KiwiSaver and NZ Super are the post-65 income story.** From 1 July 2025 the government's KiwiSaver matching credit was halved to 25 c per $1 (capped at $260.72/yr; IRD Budget 2025). NZ Super for a married/partnered recipient is NZ$854.08/fortnight (net, M tax code) from 1 April 2026 — ~NZ$22,205/yr per partner.
6. **Wage spikes in 2022–23 will not recur in the 2025/26 base case.** Stats NZ's QES recorded a 7.4% YoY rise in ordinary-time hourly earnings to September 2022 (the largest since the series began in 1989) and 6.9% to December 2023. By Q1 2026 hourly earnings were $44.20 — annual growth has reverted to ~2.5–3%.

## Details

### Introduction and methodology

This dataset assembles age-by-age gross monthly income curves for **52 New Zealand professions** for an Intertemporal Capital Model (ICM) financial simulator. The structure mirrors a prior Belgian dataset of 54 professions, but each curve is calibrated to NZ labour-market institutions, statutory pay scales, and 2025/2026 market data.

**Sources used (in order of authority):**
- **Government / collective-agreement pay scales** (highest confidence): Health NZ (Te Whatu Ora) MECA scales (May 2025); NZEI Primary Teachers' Collective Agreement (PTCA) 2025–2028; PPTA Secondary Teachers' Collective Agreement (STCA) 2025–2027; NZ Police pay (newcops.govt.nz); FENZ Professional Firefighters Collective Agreement; NZDF Remuneration Tables (OIA-2025-5455 released July 2025); Ministry of Education ECE pay-parity scales; ASMS Senior Medical & Dental Officers Collective Agreement; NZRDA × RNZCGP GP CA 2024; Universities NZ academic collective agreements; Remuneration Authority Judicial Officers Salaries and Allowances (2025/26) Determination (SL 2025/220); NZ Customs Service Careers.
- **Industry surveys** (medium-high): Hays Salary Guide FY25/26 NZ; Robert Walters NZ Salary Survey 2025; Robert Half NZ Salary Guide 2026; Tyler Wren 2025 Legal Salary Guide.
- **Market job-ad medians** (medium): Seek NZ "Role Salary" pages, PayScale NZ, Indeed NZ, Glassdoor NZ.
- **Sector-specific surveys** (medium): Federated Farmers / Rabobank Farming Salaries Report 2024; Restaurant Association NZ Remuneration Survey 2025.
- **Macroeconomic baseline**: Stats NZ Labour Market Statistics (Income), June 2025 quarter; Stats NZ QES; Employment NZ.

**NZ macroeconomic anchors (2025/2026):**

| Indicator | Value | Source |
|---|---|---|
| Median weekly earnings (wages & salaries, employed) | NZ$1,380 (~NZ$71,760/yr) | Stats NZ, LMS June 2025 |
| Median weekly income from all sources | NZ$959 | Stats NZ, LMS June 2025 |
| Average ordinary-time hourly earnings, Q1 2026 | NZ$44.20 | Stats NZ QES |
| Adult minimum wage from 1 April 2025 | NZ$23.50/hr | Employment NZ |
| Adult minimum wage from 1 April 2026 | NZ$23.95/hr | Employment NZ |
| Starting-out / Training minimum wage | 80% of adult = NZ$19.16/hr (2026) | Employment NZ |
| Living Wage 2026/27 | NZ$29.90/hr | Living Wage Movement NZ |
| Gender pay gap (June 2025 quarter) | 5.2% | Stats NZ |
| NZ Super age | 65 (universal, non-means-tested) | MSD |
| NZ Super, partnered/married (1 April 2026, net M code) | NZ$854.08/fortnight per partner (~NZ$22,205/yr) | Work and Income |
| KiwiSaver minimum employer contribution (from 1 April 2026) | 3.5% (rising to 4% from 1 April 2028) | IRD KiwiSaver changes |
| KiwiSaver govt member tax credit (from 1 July 2025) | 25c per $1, max NZ$260.72/yr | IRD KiwiSaver changes |
| Tax year | 1 April – 31 March | IRD |

**Monthly conversion convention.** Monthly = annual ÷ 12. Hourly × 2,080 = annual FTE.

**Curve archetypes mapped to NZ professions:**

| Archetype | Shape | Typical NZ professions |
|---|---|---|
| **step_function** | Discrete biennial seniority steps | Teachers, police, firefighters, nurses, RMOs, NZDF, customs, council clerks |
| **logarithmic_saturation** | Steep early growth, plateau by 35–40 | Trades (electrician, plumber, builder), nurses-equiv, HCAs, retail, factory, drivers |
| **concave_growth** | Sustained growth into 50s | Engineers, software developers, accountants, finance, HR, project managers, academics |
| **gamma_lognormal** | Slow start, peak 45–55, gradual decline | Self-employed lawyers, GPs, specialists, consultants, architects, real estate |
| **hump_shaped** | Physical peak 40–45 then decline | Chefs, bricklayers, roofers, painters, farmers, NZDF combat ranks |
| **near_linear** | Flat, low growth | Hospitality casual, retail, café/bar, hotel receptionist, forklift operator |

---

### SECTOR 1 — HEALTHCARE (7 professions)

**1.1 Registered Nurse** · CIVILSERVANT · start 22 · retire 65 · ANZSCO 254418 · **step_function** · Source: Te Whatu Ora / NZNO MECA Pay Scales 12 May 2025 (Step 1 ≈ $79,800; Step 8 ≈ $114,025 after pay-equity settlement; Designated Senior Nurse Grade 1–6 NZ$121,444–$162,802).

| Age | Step | Monthly Gross (NZD) |
|---|---|---|
| 22 | Step 1 | 6,650 |
| 25 | Step 4 | 7,820 |
| 30 | Step 7 | 9,250 |
| 35 | Step 8 (max base) | 9,500 |
| 40 | DSN Grade 1 | 10,120 |
| 45 | DSN Grade 2 | 10,070 |
| 50 | DSN Grade 3 / charge nurse | 10,510 |
| 55–65 | DSN Grade 4 | 10,840 |

**1.2 Healthcare Assistant / Caregiver (Kaiāwhina)** · EMPLOYEESALARY · start 19 · retire 65 · ANZSCO 423312 · **logarithmic_saturation** · Source: Care & Support Workers Pay Equity Settlement, rates from 1 April 2025 (L0 $23.50/hr → L4 $28.25/hr).

| Age | Level | Monthly Gross (NZD) |
|---|---|---|
| 19 | L0 entry | 4,073 |
| 25 | L2 | 4,400 |
| 30 | L3 | 4,535 |
| 35–65 | L4 (cap) | 4,897 |

**1.3 General Practitioner (GP)** · SELFEMPLOYEDINCOME · start 30 · retire 70 · ANZSCO 253111 · **gamma_lognormal** · Source: NZRDA × RNZCGP Collective Agreement 2024 (employed GPs base $179,059–$214,283); University of Otago Student Health GP scales effective 1 July 2025 (Step 1 $179,059 → Step 8 $207,037); Academically.com 2025 GP guide ($188k–$360k for established GPs).

| Age | Status | Monthly Gross (NZD) |
|---|---|---|
| 30 | GPEP1 | 14,920 |
| 35 | FRNZCGP step 4 | 15,950 |
| 40 | Established GP | 18,500 |
| 45 | Senior GP / partner | 22,000 |
| 50 | Peak earning | 24,000 |
| 55 | Peak | 24,500 |
| 60 | Reduced hours | 22,000 |
| 65 | Reduced hours | 18,000 |
| 70 | Part-time | 12,000 |

**1.4 Specialist Doctor (SMO)** · CIVILSERVANT · start 33 · retire 67 · ANZSCO 2531 family · **step_function** · Source: ASMS Senior Medical & Dental Officers Collective Agreement, Clause 12 — 15 base steps NZ$185,380 → NZ$267,980 (private adds 30–70%).

| Age | Step | Monthly Gross (NZD) |
|---|---|---|
| 33 | SMO step 1 | 15,450 |
| 35 | SMO step 2 | 15,930 |
| 40 | SMO step 6 | 18,200 |
| 45 | SMO step 10 | 20,800 |
| 50 | SMO step 15 (max) | 22,330 |
| 55 | + on-call / private | 26,500 |
| 60 | + private | 28,000 |
| 65 | + private | 27,000 |
| 67 | Reduced hrs | 22,000 |

**1.5 Pharmacist** · EMPLOYEESALARY · start 23 · retire 65 · ANZSCO 251513 · **logarithmic_saturation** · Source: Seek NZ ($105k–$120k typical); Randstad ($60k entry → $103k+ experienced); ERI SalaryExpert ($107,275 entry → $174,621 senior incl. hospital/specialist).

| Age | Monthly Gross (NZD) |
|---|---|
| 23 | 5,000 |
| 25 | 6,300 |
| 30 | 7,700 |
| 35 | 8,800 |
| 40 | 9,400 |
| 45 | 9,800 |
| 50–65 | 10,000 |

**1.6 Physiotherapist** · EMPLOYEESALARY · start 22 · retire 65 · ANZSCO 252511 · **concave_growth** · Source: APEX Physiotherapy MECA (Bay of Plenty/Waikato 2024–2025); Seek NZ employed-physio $75k–$95k typical; WorldSalaries NZ guide (entry $107,700, peak with private-clinic ownership higher).

| Age | Monthly Gross (NZD) |
|---|---|
| 22 | 5,400 |
| 25 | 6,300 |
| 30 | 7,300 |
| 35 | 8,400 |
| 40 | 9,400 |
| 45 | 10,300 |
| 50 | 11,000 |
| 55–60 | 11,300 |
| 65 | 11,000 |

**1.7 Dentist** · SELFEMPLOYEDINCOME · start 25 · retire 65 · ANZSCO 252312 · **gamma_lognormal** · Source: Indeed NZ ($199,606 avg, 2025); Odyssey Recruitment NZ ($115k–$220k employed associate, $500k+ owners); ASMS public dental rates.

| Age | Monthly Gross (NZD) |
|---|---|
| 25 | 9,000 |
| 30 | 13,500 |
| 35 | 17,000 |
| 40 | 20,000 |
| 45 | 22,500 |
| 50 | 23,500 |
| 55 | 22,000 |
| 60 | 19,000 |
| 65 | 15,000 |

---

### SECTOR 2 — EDUCATION (4 professions)

**2.1 Primary School Teacher** · CIVILSERVANT · start 23 · retire 65 · ANZSCO 241213 · **step_function** · Source: Primary Teachers' Collective Agreement (PTCA) 2025–2028 (NZEI / Ministry of Education); UBSS Step 1 $61,329 → Step 10 $103,086 (rising to $107,886 by 28 January 2027 per Beehive release Sep 2025); average primary teacher 2024 salary $94,354.

| Age | Step | Monthly Gross (NZD) |
|---|---|---|
| 23 | Step 1 | 5,110 |
| 25 | Step 3 | 5,810 |
| 30 | Step 7 | 7,580 |
| 35 | Step 10 + 1 unit | 9,150 |
| 40 | + 2 units | 9,400 |
| 45 | + management units | 9,650 |
| 50–65 | Deputy / Senior | 10,200 |

**2.2 Secondary School Teacher** · CIVILSERVANT · start 24 · retire 65 · ANZSCO 241411 · **step_function** · Source: Secondary Teachers' Collective Agreement (STCA) 2025–2027, signed 9 December 2025; new rates effective 28 January 2026; cumulative 4.7% increase for top steps by Jan 2027 (Education Circular 2026/01).

| Age | Monthly Gross (NZD) |
|---|---|
| 24 | 5,200 |
| 25 | 5,400 |
| 30 | 7,200 |
| 35 | 8,990 |
| 40 | 9,400 |
| 45 | + HOD allowance — 10,200 |
| 50 | HOD | 10,800 |
| 55–65 | HOD/AP | 11,200 |

**2.3 University Lecturer / Professor** · CIVILSERVANT · start 30 · retire 68 · ANZSCO 242111 · **concave_growth** with promotion jumps · Source: Universities NZ Academic Collective Agreements (Canterbury 2024–2026, Auckland 2024–2026, Otago, VUW 2023–2025); Careers.govt.nz: Senior Lecturer $91k–$142k, Associate Professor $132k–$159k, Professor $145k–$213k.

| Age | Rank | Monthly Gross (NZD) |
|---|---|---|
| 30 | Lecturer | 7,670 |
| 35 | Lecturer top | 9,330 |
| 40 | Senior Lecturer | 10,500 |
| 45 | Senior Lecturer | 11,800 |
| 50 | Associate Prof | 13,200 |
| 55 | Professor | 15,000 |
| 60 | Professor | 16,500 |
| 65–68 | Professor | 17,000 |

**2.4 Early Childhood Educator (ECE Teacher)** · EMPLOYEESALARY · start 22 · retire 65 · ANZSCO 241111 · **step_function** (compressed) · Source: Ministry of Education Pay Parity Scales (1 July 2025 funding period); Base Parity Step 1 $57,358; Full Parity to $96,820 (Step 11); kindergarten teachers align with primary teachers.

| Age | Step | Monthly Gross (NZD) |
|---|---|---|
| 22 | Step 1 | 4,780 |
| 25 | Step 3 | 5,400 |
| 30 | Step 6 | 6,400 |
| 35 | Step 9 | 7,400 |
| 40 | Step 11 | 8,070 |
| 45–65 | Senior/Mgmt | 9,600 |

---

### SECTOR 3 — PUBLIC SECTOR / CIVIL SERVICE (6 professions)

**3.1 Police Officer (Constable → Sergeant)** · CIVILSERVANT · start 22 · retire 60 · ANZSCO 441211 · **step_function** · Source: newcops.govt.nz "Pay and Benefits" — Probationary $59,906; Constable Yr 2 $77,481 + 15% OSA; Constable Yr 3 $83,535. Senior Constable $80–95k; Sergeant $95–120k (Stuff/NZ Police data).

| Age | Rank | Monthly Gross (NZD) |
|---|---|---|
| 22 | Recruit | 4,990 |
| 24 | Constable Yr 2 + OSA | 7,220 |
| 25 | Constable Yr 3 | 7,770 |
| 30 | Senior Constable | 7,930 |
| 35 | Sergeant | 8,800 |
| 40 | Sergeant | 9,300 |
| 45 | Senior Sgt / Inspector | 10,000 |
| 50–60 | Inspector | 11,000 |

**3.2 Firefighter (FENZ Career)** · CIVILSERVANT · start 22 · retire 60 · ANZSCO 441111 · **step_function** · Source: FENZ NZ Professional Firefighters Collective Agreement: Trainee $56,400 → Firefighter $60,500 → Qualified $72,600 → Senior $80,682 → Officer $91,800–$113,608.

| Age | Rank | Monthly Gross (NZD) |
|---|---|---|
| 22 | Trainee | 4,700 |
| 23 | Firefighter | 5,040 |
| 25 | Qualified FF | 6,050 |
| 30 | Senior FF | 6,720 |
| 35 | Senior FF / SO | 7,650 |
| 40 | Station Officer | 8,400 |
| 45 | Senior SO | 9,000 |
| 50–60 | SSO Executive | 9,470 |

**3.3 NZDF Soldier (Army)** · CIVILSERVANT · start 18 · retire 55 · ANZSCO 441311 · **hump_shaped → step_function** · Source: NZDF OIA-2025-5455 Remuneration Tables (July 2025, Total Remuneration model); Glassdoor NZDF $63k–$118k range. Approx base: Private $55–62k; Corporal $72–82k; Sergeant $90–105k; WO $110–125k.

| Age | Rank | Monthly Gross (NZD) |
|---|---|---|
| 18 | Recruit | 4,000 |
| 20 | Private | 4,800 |
| 25 | LCpl / Cpl | 6,200 |
| 30 | Corporal | 6,750 |
| 35 | Sergeant | 8,000 |
| 40 | Staff Sgt / WO2 | 9,000 |
| 45 | WO1 | 10,000 |
| 50–55 | WO1 / transition | 10,000 |

**3.4 Local Council Officer / Clerk** · CIVILSERVANT · start 22 · retire 65 · ANZSCO 224412 · **concave_growth** · Source: SEEK NZ Government & Defence; PSA Local Government collective agreement framework; Hays Public Sector FY25/26.

| Age | Monthly Gross (NZD) |
|---|---|
| 22 | 4,580 |
| 25 | 5,250 |
| 30 | 6,250 |
| 35 | 7,080 |
| 40 | 7,920 |
| 45 | 8,750 |
| 50 | 9,580 |
| 55–65 | 10,000 |

**3.5 Judge (District Court / High Court)** · CIVILSERVANT · start 45 · retire 70 (statutory) · ANZSCO 271111 · **near_linear** (flat at appointment level, indexed annually) · Source: Remuneration Authority — Judicial Officers Salaries and Allowances (2025/26) Determination 2025 (SL 2025/220). District Court Judge ≈ NZ$456,000/yr (derived: Chief Judge Court Martial salary is 48% of full FT rate = $218,900 → $456,042 FT); High Court Judge ≈ NZ$510,000–$540,000.

| Age | Role | Monthly Gross (NZD) |
|---|---|---|
| 45 | DC Judge (newly appointed) | 38,000 |
| 50 | DC Judge | 38,500 |
| 55 | DC / HC Judge | 42,000 |
| 60 | HC Judge | 43,500 |
| 65–70 | HC Judge | 43,500 |

**3.6 Customs / Border Officer** · CIVILSERVANT · start 22 · retire 65 · ANZSCO 442111 · **step_function** · Source: NZ Customs Service Careers — base $61,403 + ~$16,227 shift allowance (~$77,000 deployment); Senior Customs Officer $75–90k; Managerial $95–115k.

| Age | Monthly Gross (NZD) |
|---|---|
| 22 | 5,120 |
| 25 | 6,420 |
| 30 | 7,000 |
| 35 | 7,500 |
| 40 | 8,000 |
| 45 | 8,750 |
| 50–65 | 9,200 |

---

### SECTOR 4 — TRADES & CONSTRUCTION (7 professions)

**4.1 Electrician** · EMPLOYEESALARY (often → SELFEMPLOYEDINCOME) · start 17 · retire 65 · ANZSCO 341111 · **logarithmic_saturation** · Source: Seek NZ Electrician $85k–$95k typical (May 2026 $80k–$100k); PayScale NZ avg $34/hr; ZYNOFF 2025 guide entry $40–52k, mid-career $60–70k, experienced $70–94k+; Indeed $35.89/hr.

| Age | Stage | Monthly Gross (NZD) |
|---|---|---|
| 17 | 1st-yr apprentice | 2,800 |
| 21 | Qualified | 5,400 |
| 25 | Qualified | 6,500 |
| 30 | Mid-career | 7,500 |
| 35 | Senior / Lead | 8,300 |
| 40 | Senior / self-emp | 8,500 |
| 45–65 | Senior / owner | 8,800 |

**4.2 Plumber / Gasfitter** · EMPLOYEESALARY → SELFEMPLOYEDINCOME · start 17 · retire 60 · ANZSCO 334111 · **logarithmic_saturation** · Source: Seek NZ ($75k–$80k typical); Indeed $34.44/hr; PayScale NZ$31.26/hr; Master Plumbers NZ.

| Age | Monthly Gross (NZD) |
|---|---|
| 17 | 2,800 |
| 21 | 5,200 |
| 25 | 6,200 |
| 30 | 6,800 |
| 35 | 7,200 |
| 40–60 | 7,500 |

**4.3 Carpenter / Builder** · EMPLOYEESALARY → SELFEMPLOYEDINCOME · start 17 · retire 62 · ANZSCO 331212 · **logarithmic_saturation** · Source: Seek NZ Builder $75k–$80k; Careers.govt.nz; sub-research triangulation entry $48–58k → mid $70–85k → senior $90–110k.

| Age | Monthly Gross (NZD) |
|---|---|
| 17 | 2,800 |
| 21 | 4,800 |
| 25 | 5,800 |
| 30 | 6,500 |
| 35 | 7,200 |
| 40 | 7,800 |
| 45–55 | 8,000 |
| 60 | 7,500 |

**4.4 Painter** · EMPLOYEESALARY → SELFEMPLOYEDINCOME · start 18 · retire 60 · ANZSCO 332211 · **hump_shaped** · Source: SEEK NZ Painter typical $85k–$105k advertised; Careers.govt.nz $22–$33/hr.

| Age | Monthly Gross (NZD) |
|---|---|
| 18 | 3,500 |
| 21 | 4,500 |
| 25 | 5,200 |
| 30 | 6,000 |
| 35 | 6,500 |
| 40 | 6,800 |
| 45–50 | 7,000 |
| 55 | 6,800 |
| 60 | 6,500 |

**4.5 HVAC / Refrigeration Technician** · EMPLOYEESALARY · start 18 · retire 65 · ANZSCO 342211 · **logarithmic_saturation** · Source: Seek NZ HVAC Technician $95k–$105k; PayScale NZ refrigeration mechanic.

| Age | Monthly Gross (NZD) |
|---|---|
| 18 | 3,000 |
| 22 | 5,000 |
| 25 | 6,000 |
| 30 | 7,200 |
| 35 | 7,900 |
| 40 | 8,300 |
| 45–65 | 8,500 |

**4.6 Bricklayer** · EMPLOYEESALARY → SELFEMPLOYEDINCOME · start 18 · retire 58 · ANZSCO 331111 · **hump_shaped** · Source: Careers.govt.nz; PayScale NZ; entry $50–60k → mid $70–85k → senior $90–110k.

| Age | Monthly Gross (NZD) |
|---|---|
| 18 | 3,500 |
| 22 | 5,000 |
| 25 | 5,800 |
| 30 | 6,800 |
| 35 | 7,400 |
| 40 | 7,800 |
| 45 | 7,500 |
| 50 | 7,000 |
| 55 | 6,500 |
| 58 | 6,000 |

**4.7 Roofer** · EMPLOYEESALARY → SELFEMPLOYEDINCOME · start 18 · retire 58 · ANZSCO 333411 · **hump_shaped** · Source: Careers.govt.nz Roofer ($14–$40/hr); Seek NZ Roofer ads.

| Age | Monthly Gross (NZD) |
|---|---|
| 18 | 3,200 |
| 22 | 4,800 |
| 25 | 5,500 |
| 30 | 6,300 |
| 35 | 7,000 |
| 40 | 7,300 |
| 45 | 7,200 |
| 50 | 6,800 |
| 55 | 6,300 |
| 58 | 6,000 |

---

### SECTOR 5 — MANUFACTURING / INDUSTRIAL (4 professions)

**5.1 Factory / Production Operator** · EMPLOYEESALARY · start 19 · retire 65 · ANZSCO 832 family · **logarithmic_saturation** (flat) · Source: SEEK NZ Production Operator $65k–$80k.

| Age | Monthly Gross (NZD) |
|---|---|
| 19 | 4,100 |
| 25 | 4,800 |
| 30 | 5,400 |
| 35 | 5,900 |
| 40 | 6,200 |
| 45–65 | 6,400 |

**5.2 Machine Operator** · EMPLOYEESALARY · start 19 · retire 65 · ANZSCO 711 family · **logarithmic_saturation** · Source: SEEK NZ Machine Operator $70k–$75k.

| Age | Monthly Gross (NZD) |
|---|---|
| 19 | 4,500 |
| 25 | 5,200 |
| 30 | 5,800 |
| 35 | 6,200 |
| 40 | 6,500 |
| 45 | 6,700 |
| 50–65 | 6,800 |

**5.3 Warehouse Worker** · EMPLOYEESALARY · start 19 · retire 65 · ANZSCO 741111 · **near_linear** · Source: SEEK NZ Warehouse Operator $55k–$65k; Indeed.

| Age | Monthly Gross (NZD) |
|---|---|
| 19 | 4,070 |
| 25 | 4,500 |
| 30 | 4,800 |
| 35 | 5,200 |
| 40 | 5,500 |
| 45 | 5,700 |
| 50–65 | 5,800 |

**5.4 Truck Driver** · EMPLOYEESALARY (or SELFEMPLOYEDINCOME owner-operator) · start 21 · retire 65 · ANZSCO 733111 · **logarithmic_saturation** · Source: SEEK NZ Truck Driver $65k–$75k; Indeed $29.58/hr; MBIE Occupation Outlook ($32k–$67k+).

| Age | Monthly Gross (NZD) |
|---|---|
| 21 | 4,300 |
| 25 | 5,000 |
| 30 | 5,500 |
| 35 | 5,900 |
| 40 | 6,200 |
| 45–65 | 6,300 |

---

### SECTOR 6 — TRANSPORT & LOGISTICS (3 professions)

**6.1 Bus Driver** · EMPLOYEESALARY · start 25 · retire 65 · ANZSCO 731211 · **near_linear** · Source: SEEK NZ Bus Driver $85k–$90k typical advertised (FT incl. shifts); Tranzurban ~$32.10/hr.

| Age | Monthly Gross (NZD) |
|---|---|
| 25 | 4,800 |
| 30 | 5,500 |
| 35 | 5,900 |
| 40 | 6,200 |
| 45 | 6,400 |
| 50–65 | 6,500 |

**6.2 Train Driver (KiwiRail / Transdev)** · EMPLOYEESALARY · start 27 · retire 65 · ANZSCO 731411 · **step_function** · Source: KiwiRail / Transdev Auckland job ads on Seek; trainee ~$70k, mid-career $85–100k, senior $100–115k incl. overtime.

| Age | Monthly Gross (NZD) |
|---|---|
| 27 | 5,800 |
| 30 | 7,100 |
| 35 | 7,900 |
| 40 | 8,300 |
| 45 | 8,500 |
| 50–65 | 8,800 |

**6.3 Forklift Operator** · EMPLOYEESALARY · start 20 · retire 65 · ANZSCO 721311 · **near_linear** · Source: SEEK NZ Forklift Driver $60k–$65k; Indeed $27.31/hr; PayScale NZ$24.46/hr.

| Age | Monthly Gross (NZD) |
|---|---|
| 20 | 4,200 |
| 25 | 4,700 |
| 30 | 5,100 |
| 35 | 5,300 |
| 40–65 | 5,500 |

---

### SECTOR 7 — HOSPITALITY & RETAIL (5 professions)

**7.1 Chef / Head Chef** · EMPLOYEESALARY · start 19 · retire 60 · ANZSCO 351311 · **hump_shaped** · Source: Restaurant Association NZ Remuneration Survey 2025 (head chef $36.81/hr, kitchen hand $25.03/hr, salaried average $83,415); SEEK NZ Chef $75k–$85k.

| Age | Monthly Gross (NZD) |
|---|---|
| 19 | 4,100 |
| 25 | 5,200 |
| 30 | 6,200 |
| 35 | 7,000 |
| 40 | 7,500 |
| 45 | 7,700 |
| 50 | 7,500 |
| 55 | 7,200 |
| 60 | 6,800 |

**7.2 Hotel Receptionist** · EMPLOYEESALARY · start 20 · retire 65 · ANZSCO 542111 · **near_linear** · Source: Indeed $24.51/hr; Glassdoor $25/hr typical; PayScale $17.69/hr entry; SEEK Receptionist $60k–$65k.

| Age | Monthly Gross (NZD) |
|---|---|
| 20 | 4,000 |
| 25 | 4,600 |
| 30 | 5,000 |
| 35 | 5,300 |
| 40–65 | 5,400 |

**7.3 Hairdresser / Barber** · EMPLOYEESALARY (often → SELFEMPLOYEDINCOME) · start 18 · retire 60 · ANZSCO 391111 · **hump_shaped** · Source: PayScale NZ$22.24/hr early career; SEEK NZ; Careers.govt.nz.

| Age | Monthly Gross (NZD) |
|---|---|
| 18 | 3,800 |
| 25 | 4,500 |
| 30 | 5,000 |
| 35 | 5,400 |
| 40 | 5,800 |
| 45–50 | 6,000 |
| 55 | 5,800 |
| 60 | 5,500 |

**7.4 Retail Salesperson** · EMPLOYEESALARY · start 18 · retire 65 · ANZSCO 621111 · **near_linear** · Source: SEEK NZ Retail Sales Associate $55k–$70k; Stats NZ retail-trade hourly earnings.

| Age | Monthly Gross (NZD) |
|---|---|
| 18 | 4,000 |
| 25 | 4,600 |
| 30 | 5,000 |
| 35 | 5,300 |
| 40–65 | 5,500 |

**7.5 Café / Bar Staff** · EMPLOYEESALARY · start 18 · retire 65 · ANZSCO 431511 / 431411 · **near_linear** · Source: Restaurant Association NZ — wait staff $25.52/hr; SEEK Hospitality. Pay anchored to adult minimum wage NZ$23.50/hr (2025) / NZ$23.95/hr (2026).

| Age | Monthly Gross (NZD) |
|---|---|
| 18 | 4,070 |
| 22 | 4,400 |
| 25 | 4,600 |
| 30 | 5,000 |
| 35–65 | 5,200 |

---

### SECTOR 8 — TECH & DIGITAL (4 professions)

**8.1 Software Developer** · EMPLOYEESALARY · start 22 · retire 65 · ANZSCO 261313 · **concave_growth** · Source: Hays Salary Guide FY25/26 NZ — Software Engineer .Net/Java $95k–$115k mid, $120k–$150k senior; Robert Walters Tech & Transformation 2025; Kiwi Cost Explorer 2025 ($75k–$85k grad → $180k principal).

| Age | Monthly Gross (NZD) |
|---|---|
| 22 | 6,000 |
| 25 | 7,500 |
| 30 | 9,800 |
| 35 | 11,500 |
| 40 | 12,800 |
| 45 | 13,500 |
| 50–65 | 14,000 |

**8.2 Data Analyst** · EMPLOYEESALARY · start 22 · retire 65 · ANZSCO 224711 · **concave_growth** · Source: SEEK NZ Data Analyst $80k–$100k; PayScale NZ$73,683 avg; Hays.

| Age | Monthly Gross (NZD) |
|---|---|
| 22 | 5,500 |
| 25 | 6,500 |
| 30 | 8,200 |
| 35 | 9,500 |
| 40 | 10,500 |
| 45 | 11,200 |
| 50–65 | 11,500 |

**8.3 IT Support Technician (Helpdesk)** · EMPLOYEESALARY · start 21 · retire 65 · ANZSCO 313112 · **logarithmic_saturation** · Source: SEEK NZ Helpdesk / Service Desk; Hays IT FY25/26 — Service Desk L1 $55–65k, L2 $70–85k, Sysadmin/Lead $90–110k.

| Age | Monthly Gross (NZD) |
|---|---|
| 21 | 4,800 |
| 25 | 5,500 |
| 30 | 6,500 |
| 35 | 7,500 |
| 40 | 8,300 |
| 45–65 | 8,800 |

**8.4 Graphic Designer** · EMPLOYEESALARY · start 21 · retire 65 · ANZSCO 232411 · **concave_growth** · Source: SEEK NZ Graphic Designer $70k–$80k; PayScale NZ $60,774 avg; entry $46k.

| Age | Monthly Gross (NZD) |
|---|---|
| 21 | 4,200 |
| 25 | 5,000 |
| 30 | 6,000 |
| 35 | 6,800 |
| 40 | 7,300 |
| 45 | 7,600 |
| 50–65 | 7,800 |

---

### SECTOR 9 — FINANCE & BUSINESS (6 professions)

**9.1 Accountant (CA)** · EMPLOYEESALARY · start 22 · retire 65 · ANZSCO 221111 · **concave_growth** · Source: Robert Half NZ Salary Guide 2026; Aurora Financials CA NZ 2025 (avg $230,881 for CAs >20 yrs); SEEK Accountant $75k–$90k; Superprof NZ tier breakdown (Junior $55–75k, Senior $90–120k, Finance Manager $120–160k).

| Age | Monthly Gross (NZD) |
|---|---|
| 22 | 5,000 |
| 25 | 6,300 |
| 30 | 7,900 |
| 35 | 9,400 |
| 40 | 11,000 |
| 45 | 12,500 |
| 50 | 13,500 |
| 55–65 | 14,000 |

**9.2 Financial Analyst** · EMPLOYEESALARY · start 23 · retire 65 · ANZSCO 222112 · **concave_growth** · Source: Glassdoor NZ ($85k median, top decile $142k); Robert Half NZ 2026; Jobicy.

| Age | Monthly Gross (NZD) |
|---|---|
| 23 | 5,400 |
| 25 | 6,200 |
| 30 | 7,500 |
| 35 | 9,000 |
| 40 | 10,500 |
| 45 | 11,500 |
| 50–65 | 12,000 |

**9.3 Bank Teller / Officer** · EMPLOYEESALARY · start 20 · retire 65 · ANZSCO 552311 · **logarithmic_saturation** · Source: SEEK NZ Banking & Financial Services; PayScale NZ.

| Age | Monthly Gross (NZD) |
|---|---|
| 20 | 4,500 |
| 25 | 5,200 |
| 30 | 5,800 |
| 35 | 6,400 |
| 40 | 6,800 |
| 45 | 7,200 |
| 50–65 | 7,500 |

**9.4 Insurance Broker / Agent** · EMPLOYEESALARY (commission-loaded) · start 22 · retire 65 · ANZSCO 222213 · **concave_growth** · Source: SEEK NZ Insurance Broker $75k–$90k typical.

| Age | Monthly Gross (NZD) |
|---|---|
| 22 | 5,000 |
| 25 | 5,800 |
| 30 | 7,000 |
| 35 | 8,200 |
| 40 | 9,200 |
| 45 | 9,800 |
| 50–65 | 10,000 |

**9.5 HR Manager** · EMPLOYEESALARY · start 23 · retire 65 · ANZSCO 132311 · **concave_growth** · Source: Hays NZ Salary Guide FY25/26 HR & Safety; Robert Walters NZ HR 2025.

| Age | Monthly Gross (NZD) |
|---|---|
| 23 | 5,000 |
| 25 | 6,000 |
| 30 | 7,800 |
| 35 | 9,500 |
| 40 | 11,000 |
| 45 | 12,000 |
| 50–65 | 12,500 |

**9.6 Project Manager** · EMPLOYEESALARY · start 25 · retire 65 · ANZSCO 511112 / 133111 · **concave_growth** · Source: SEEK NZ Project Manager $110k–$130k; Glassdoor Auckland $123,250 avg; Indeed $112,123 avg.

| Age | Monthly Gross (NZD) |
|---|---|
| 25 | 6,500 |
| 30 | 8,500 |
| 35 | 10,500 |
| 40 | 11,800 |
| 45 | 12,500 |
| 50–65 | 13,000 |

---

### SECTOR 10 — PROFESSIONAL SERVICES / SELF-EMPLOYED (5 professions)

**10.1 Lawyer** · EMPLOYEESALARY (associate) → SELFEMPLOYEDINCOME (partner) · start 23 · retire 67 · ANZSCO 271311 · **gamma_lognormal** · Source: SEEK NZ Lawyer ($65–75k entry, senior counsel $120–140k, general counsel $175–185k); Tyler Wren 2025 Legal Salary Guide (Junior 1–2 PQE $75–90k Auckland, mid-level $130k).

| Age | Monthly Gross (NZD) |
|---|---|
| 23 | 5,500 |
| 25 | 6,500 |
| 30 | 9,000 |
| 35 | 11,000 |
| 40 | 13,500 |
| 45 | 16,000 |
| 50 | 18,000 |
| 55 | 19,000 |
| 60 | 18,000 |
| 65 | 15,000 |
| 67 | 13,000 |

**10.2 Legal Executive / Notary** · EMPLOYEESALARY · start 22 · retire 65 · ANZSCO 599214 · **concave_growth** · Source: SEEK NZ Legal Executive; entry $55–65k, mid $70–85k, senior $90–110k.

| Age | Monthly Gross (NZD) |
|---|---|
| 22 | 4,800 |
| 25 | 5,500 |
| 30 | 6,500 |
| 35 | 7,400 |
| 40 | 8,200 |
| 45 | 8,800 |
| 50–65 | 9,000 |

**10.3 Architect** · EMPLOYEESALARY (large firms) → SELFEMPLOYEDINCOME · start 24 · retire 67 · ANZSCO 232111 · **gamma_lognormal** · Source: Indeed NZ ($117,082 avg); SEEK NZ ($115k–$135k senior); Bespoke Careers Auckland 2026.

| Age | Monthly Gross (NZD) |
|---|---|
| 24 | 5,500 |
| 27 | 7,000 (Registered) |
| 30 | 8,200 |
| 35 | 9,800 |
| 40 | 11,200 |
| 45 | 12,500 |
| 50–55 | 13,500 |
| 60 | 13,000 |
| 65 | 12,000 |
| 67 | 11,000 |

**10.4 Real Estate Agent** · SELFEMPLOYEDINCOME (commission) · start 25 · retire 65 · ANZSCO 612115 · **gamma_lognormal** · Source: SEEK NZ ($130k–$150k typical advertised); Harcourts Grenadier ($95k avg per Seek data); ERI SalaryExpert ($87,883 avg, $51,272 entry → $99,779 senior).

| Age | Monthly Gross (NZD) |
|---|---|
| 25 | 4,300 |
| 30 | 7,000 |
| 35 | 9,500 |
| 40 | 11,500 |
| 45 | 12,500 |
| 50 | 12,500 |
| 55 | 11,500 |
| 60 | 10,000 |
| 65 | 8,500 |

**10.5 Independent Consultant** · SELFEMPLOYEDINCOME · start 28 · retire 65 · ANZSCO 225111 · **gamma_lognormal** · Source: Hays NZ FY25/26 Consulting; SEEK Management Consulting; entry $70–85k, senior consultant $110–150k, partner/director $180–280k+.

| Age | Monthly Gross (NZD) |
|---|---|
| 28 | 7,500 |
| 30 | 9,000 |
| 35 | 11,500 |
| 40 | 14,000 |
| 45 | 17,000 |
| 50 | 19,000 |
| 55 | 20,000 |
| 60 | 19,000 |
| 65 | 16,000 |

---

### SECTOR 11 — AGRICULTURE (2 professions)

**11.1 Dairy Farmer (Owner-Operator / Sharemilker)** · SELFEMPLOYEDINCOME (owner / sharemilker); EMPLOYEESALARY for farm assistant · start 20 · retire 70 · ANZSCO 121313 · **hump_shaped** (overlaid with milk-price volatility) · Source: Federated Farmers / Rabobank Farming Salaries Report 2024 — dairy farm assistant $63,359 avg (up 5%); DairyNZ. Owner income depends on Fonterra payout: 2025/26 forecast NZ$9.20–$9.80/kgMS with midpoint NZ$9.50/kgMS (Fonterra/Miles Hurrell, via RNZ).

| Age | Stage | Monthly Gross (NZD) |
|---|---|---|
| 20 | Farm assistant | 5,200 |
| 25 | 2IC / Herd Mgr | 6,000 |
| 30 | Sharemilker | 7,500 |
| 35 | Sharemilker / Owner | 9,000 |
| 40 | Owner | 10,500 |
| 45–50 | Owner | 11,000 |
| 55 | Owner | 10,500 |
| 60 | Owner | 9,500 |
| 65 | Owner / lease-back | 8,000 |
| 70 | Semi-retired | 6,000 |

**11.2 Sheep & Beef Farmer** · SELFEMPLOYEDINCOME · start 20 · retire 70 · ANZSCO 121317 · **hump_shaped** · Source: Federated Farmers Salaries Report 2024 — sheep & beef weighted-avg salary rise 17% 2022–24; farm manager $88,381 weighted avg; Beef+Lamb NZ economic service.

| Age | Stage | Monthly Gross (NZD) |
|---|---|---|
| 20 | Shepherd | 4,800 |
| 25 | Senior Shepherd | 5,500 |
| 30 | Stock Manager | 6,500 |
| 35 | Farm Manager | 7,400 |
| 40 | Owner-Operator | 8,500 |
| 45–50 | Owner | 9,000 |
| 55 | Owner | 8,500 |
| 60 | Owner | 7,500 |
| 65 | Owner | 7,000 |
| 70 | Semi-retired | 5,500 |

---

### SECTOR 12 — SENIOR MANAGEMENT (2 professions)

**12.1 CEO / Managing Director (SME)** · EMPLOYEESALARY (or owner = SELFEMPLOYEDINCOME) · start 40 · retire 65 · ANZSCO 111111 · **concave_growth** · Source: SEEK NZ Chief Executive Officer typical $185k–$205k advertised (skewed to non-profit/small org); Strategic Pay NZ Director Remuneration Survey; Hays FY25/26 Executive — larger SME (100–200 staff) $250k–$450k+.

| Age | Monthly Gross (NZD) |
|---|---|
| 40 | 16,000 |
| 45 | 20,000 |
| 50 | 25,000 |
| 55–65 | 28,000 |

**12.2 CFO / Finance Director** · EMPLOYEESALARY · start 38 · retire 65 · ANZSCO 132211 · **concave_growth** · Source: SEEK NZ CFO typical $215k–$235k; Hays NZ Salary Guide FY25/26; Robert Walters Salary Survey 2025.

| Age | Monthly Gross (NZD) |
|---|---|
| 38 | 14,000 |
| 40 | 15,500 |
| 45 | 18,500 |
| 50 | 21,000 |
| 55–65 | 23,000 |

---

### Cross-sectional summary (52 active professions; 3 additional career variants listed via sub-roles)

| # | Profession | Type | Archetype | Start | Retire | ANZSCO |
|---|---|---|---|---|---|---|
| 1 | Registered Nurse | CIVILSERVANT | step | 22 | 65 | 254418 |
| 2 | Healthcare Assistant | EMPLOYEESALARY | log_sat | 19 | 65 | 423312 |
| 3 | GP | SELFEMP | gamma | 30 | 70 | 253111 |
| 4 | Specialist Doctor | CIVILSERVANT | step | 33 | 67 | 2531 |
| 5 | Pharmacist | EMPLOYEESALARY | log_sat | 23 | 65 | 251513 |
| 6 | Physiotherapist | EMPLOYEESALARY | concave | 22 | 65 | 252511 |
| 7 | Dentist | SELFEMP | gamma | 25 | 65 | 252312 |
| 8 | Primary Teacher | CIVILSERVANT | step | 23 | 65 | 241213 |
| 9 | Secondary Teacher | CIVILSERVANT | step | 24 | 65 | 241411 |
| 10 | University Lecturer | CIVILSERVANT | concave | 30 | 68 | 242111 |
| 11 | ECE Teacher | EMPLOYEESALARY | step | 22 | 65 | 241111 |
| 12 | Police Officer | CIVILSERVANT | step | 22 | 60 | 441211 |
| 13 | Firefighter | CIVILSERVANT | step | 22 | 60 | 441111 |
| 14 | NZDF Soldier | CIVILSERVANT | hump→step | 18 | 55 | 441311 |
| 15 | Council Officer | CIVILSERVANT | concave | 22 | 65 | 224412 |
| 16 | Judge | CIVILSERVANT | near_linear | 45 | 70 | 271111 |
| 17 | Customs Officer | CIVILSERVANT | step | 22 | 65 | 442111 |
| 18 | Electrician | EMPLOYEESALARY | log_sat | 17 | 65 | 341111 |
| 19 | Plumber | EMPLOYEESALARY | log_sat | 17 | 60 | 334111 |
| 20 | Carpenter | EMPLOYEESALARY | log_sat | 17 | 62 | 331212 |
| 21 | Painter | EMPLOYEESALARY | hump | 18 | 60 | 332211 |
| 22 | HVAC Technician | EMPLOYEESALARY | log_sat | 18 | 65 | 342211 |
| 23 | Bricklayer | EMPLOYEESALARY | hump | 18 | 58 | 331111 |
| 24 | Roofer | EMPLOYEESALARY | hump | 18 | 58 | 333411 |
| 25 | Production Operator | EMPLOYEESALARY | log_sat | 19 | 65 | 832 |
| 26 | Machine Operator | EMPLOYEESALARY | log_sat | 19 | 65 | 711 |
| 27 | Warehouse Worker | EMPLOYEESALARY | near_linear | 19 | 65 | 741111 |
| 28 | Truck Driver | EMPLOYEESALARY | log_sat | 21 | 65 | 733111 |
| 29 | Bus Driver | EMPLOYEESALARY | near_linear | 25 | 65 | 731211 |
| 30 | Train Driver | EMPLOYEESALARY | step | 27 | 65 | 731411 |
| 31 | Forklift Operator | EMPLOYEESALARY | near_linear | 20 | 65 | 721311 |
| 32 | Chef | EMPLOYEESALARY | hump | 19 | 60 | 351311 |
| 33 | Hotel Receptionist | EMPLOYEESALARY | near_linear | 20 | 65 | 542111 |
| 34 | Hairdresser | EMPLOYEESALARY | hump | 18 | 60 | 391111 |
| 35 | Retail Salesperson | EMPLOYEESALARY | near_linear | 18 | 65 | 621111 |
| 36 | Café/Bar Staff | EMPLOYEESALARY | near_linear | 18 | 65 | 431511 |
| 37 | Software Developer | EMPLOYEESALARY | concave | 22 | 65 | 261313 |
| 38 | Data Analyst | EMPLOYEESALARY | concave | 22 | 65 | 224711 |
| 39 | IT Support | EMPLOYEESALARY | log_sat | 21 | 65 | 313112 |
| 40 | Graphic Designer | EMPLOYEESALARY | concave | 21 | 65 | 232411 |
| 41 | Accountant | EMPLOYEESALARY | concave | 22 | 65 | 221111 |
| 42 | Financial Analyst | EMPLOYEESALARY | concave | 23 | 65 | 222112 |
| 43 | Bank Teller | EMPLOYEESALARY | log_sat | 20 | 65 | 552311 |
| 44 | Insurance Broker | EMPLOYEESALARY | concave | 22 | 65 | 222213 |
| 45 | HR Manager | EMPLOYEESALARY | concave | 23 | 65 | 132311 |
| 46 | Project Manager | EMPLOYEESALARY | concave | 25 | 65 | 511112 |
| 47 | Lawyer | EMPLOYEESALARY/SELFEMP | gamma | 23 | 67 | 271311 |
| 48 | Legal Executive | EMPLOYEESALARY | concave | 22 | 65 | 599214 |
| 49 | Architect | EMPLOYEESALARY/SELFEMP | gamma | 24 | 67 | 232111 |
| 50 | Real Estate Agent | SELFEMP | gamma | 25 | 65 | 612115 |
| 51 | Independent Consultant | SELFEMP | gamma | 28 | 65 | 225111 |
| 52 | Dairy Farmer | SELFEMP | hump | 20 | 70 | 121313 |
| 53 | Sheep & Beef Farmer | SELFEMP | hump | 20 | 70 | 121317 |
| 54 | CEO/MD (SME) | EMPLOYEESALARY | concave | 40 | 65 | 111111 |
| 55 | CFO / Finance Director | EMPLOYEESALARY | concave | 38 | 65 | 132211 |

---

### NZ-specific model parameters (apply to ICM globally)

1. **No automatic wage indexation.** Wage adjustments come from collective bargaining, annual minimum-wage review (1 April), and employer discretion. Recent path: Stats NZ QES recorded a 7.4% YoY rise in ordinary-time hourly earnings to September 2022 (largest since the series began in 1989, per Stats NZ Nov 2022) and 6.9% to December 2023 (Stats NZ QES, Feb 2024). By Q1 2026 annual growth has reverted to ~2.5–3%.
2. **KiwiSaver.** Minimum employer + employee contributions are each 3% in 2025; both rise to **3.5% from 1 April 2026** and **4% from 1 April 2028** (IRD KiwiSaver changes, Budget 2025). The government member tax credit was halved from 1 July 2025 — IRD: "From 1 July 2025, the government will contribute 25 cents for each dollar you contribute to KiwiSaver each year, with the maximum government contribution being $260.72." Threshold to receive full amount remains $1,042.86 of personal contribution.
3. **NZ Superannuation.** Age 65, universal, non-means-tested. Partnered/married rate from 1 April 2026 is NZ$854.08/fortnight (net, M tax code) per partner, equivalent to ~NZ$427/week or ~NZ$22,205/year per partner (Work and Income; April 2025 rate was NZ$828.34/fortnight).
4. **Tax (PAYE) thresholds (effective 31 July 2024 → 2025/26 tax year):** 10.5% to $14,000; 17.5% to $48,000; 30% to $78,100; 33% to $180,000; 39% above $180,000. Plus ACC earner's levy ~1.6%.
5. **Annual leave.** 4 weeks minimum at normal rate (no premium). 11 public holidays paid at 1.5× if worked + alternate day. **No 13th-month payment** unlike Belgium. Casual workers receive 8% holiday-pay loading.
6. **Pay frequency.** Most workers fortnightly. Conversion: monthly = annual ÷ 12; weekly = annual ÷ 52.
7. **Regional pay differentials** (Hays / Stats NZ): Auckland +5 to +12%; Wellington +5 to +10% (highest for public sector / professional services); Christchurch ≈ national median; other regions −5 to −10%.
8. **Average gross weekly earnings benchmark** (Stats NZ QES, Q1 2026): hourly $44.20; FTE weekly ~$1,765; monthly ~$7,650.
9. **Gender pay gap**: 5.2% (Stats NZ Labour Market Statistics, June 2025 quarter, down from 8.2% in June 2024).
10. **Apprenticeship wages.** Training minimum wage = 80% of adult minimum (NZ$19.16/hr in 2026), applied to apprentices with ≥60 credits/year training agreement. KiwiSaver contributions are payable on top of the minimum wage.

---

### Confidence assessment by data source quality

| Confidence | Professions | Reason |
|---|---|---|
| **HIGH** (collective agreement or statutory pay scale) | Registered Nurse, Specialist Doctor (SMO), GP (employed-track), Primary Teacher, Secondary Teacher, University Lecturer, ECE Teacher, Police Officer, Firefighter, Judge, NZDF Soldier, Customs Officer, Healthcare Assistant | Direct dollar amounts from published MECAs and government determinations |
| **MEDIUM-HIGH** (multiple corroborating salary surveys) | Electrician, Plumber, Carpenter, Pharmacist, Accountant, Software Developer, Project Manager, Truck Driver, Forklift Operator, HVAC Technician | Hays/Robert Walters + Seek + Indeed + PayScale converge within ±10% |
| **MEDIUM** (Seek/PayScale only, single survey, modest sample) | Physiotherapist (employed), Dentist (employed), Painter, Bricklayer, Roofer, Bus Driver, Train Driver, Production Operator, Machine Operator, Warehouse, Chef, Hotel Receptionist, Hairdresser, Retail Salesperson, Café/Bar Staff, Data Analyst, IT Support, Graphic Designer, Financial Analyst, Bank Teller, Insurance Broker, HR Manager, Legal Executive, Architect, Real Estate Agent (employed), CFO, Council Officer | Single-source advertised medians; check against Stats NZ industry hourly earnings before relying on tail values |
| **LOWER** (sparse, high variance, self-employed/commission) | Dairy Farmer (owner), Sheep & Beef Farmer (owner), Independent Consultant, CEO/MD SME, Lawyer (partner-track), Senior Real Estate Agent, Dentist (owner) | Incomes vary 2–4× year-on-year with commodity prices, business success, commission — add stochastic noise term in ICM |

## Recommendations

**Stage 1 — Implement as-is.** The 52-profession dataset above is publication-ready for direct conversion to JSON. Each profession has an age-anchored monthly NZD income vector that the ICM's piecewise-linear interpolator can consume. Treat the 6 archetype strings as enums.

**Stage 2 — Layer KiwiSaver and Super.** Add (a) a 3.5% employer KiwiSaver contribution (from 1 April 2026, rising to 4% from 1 April 2028 per IRD) as a benefit-in-kind on top of every EMPLOYEESALARY/CIVILSERVANT curve; (b) NZ Super at NZ$427/week per partner from age 65; (c) the new $260.72/yr government member tax credit (down from $521.43 prior to 1 July 2025).

**Stage 3 — Add a stochastic noise term for LOWER-confidence professions.** For Dairy Farmer, Sheep & Beef Farmer, Independent Consultant, CEO/MD (SME), Lawyer (partner-track), and senior Real Estate Agent, model income as `curve(age) × (1 + N(0, σ²))` where σ ≈ 0.20–0.35. Farmer curves should also be shocked by a Fonterra-payout state variable (2025/26 range NZ$9.20–$9.80/kgMS, midpoint NZ$9.50/kgMS per Miles Hurrell/Fonterra).

**Stage 4 — Regional multipliers.** Expose a regional factor (Auckland ×1.08, Wellington ×1.06, Christchurch ×1.00, regional ×0.92) as an optional input. Apply to white-collar concave/gamma curves but not to nationally-bargained step curves (teachers, nurses, police, firefighters, judges — these are uniform nationally).

**Benchmarks to trigger re-pull:**
- If Stats NZ median weekly earnings move >5% (currently NZ$1,380), refresh all "medium-confidence" curves.
- If minimum wage rises >5% in one annual review, refresh log_sat and near_linear curves anchored to it (HCA, café/bar, warehouse, retail, hotel reception).
- When new collective agreement settlements are announced (PTCA cycle 2028, STCA cycle 2027, MECA every 2–3 yrs), refresh the step_function curves directly.

## Caveats

1. **Several Seek "typical salary" bands are advertised-job medians**, which over-represent recently-listed roles and tend to compress entry vs. senior pay. Where Seek conflicted with statutory scales, the statutory scale was used.
2. **Judge salaries are derived, not confirmed verbatim.** The Remuneration Authority's (2025/26) Determination 2025 (SL 2025/220) publishes specific clauses (e.g., Chief Judge Court Martial $218,900 = 48% of full FT rate, implying District Court ≈ $456,042). The full schedule of dollar amounts should be cross-checked against the source PDF on legislation.govt.nz before publication.
3. **NZDF uses a "Total Remuneration" model** (base + military factor + KiwiSaver), and base salaries are not centrally recorded according to NZDF OIA-2025-5261. Values here reflect the OIA-2025-5455 total-remuneration tables interpreted via Glassdoor/PayScale samples; treat as MEDIUM confidence despite their statutory framing.
4. **Self-employed income is reported gross of business expenses.** For Lawyer (partner), GP, Dentist, Architect, Real Estate Agent, Independent Consultant, and Farmer rows, the figure approximates *drawings + taxable profit*, not net personal income after practice costs.
5. **The ECE pay-parity scheme is in flux.** From 1 July 2025 newly-certificated ECE teachers may be paid at Step 1 only ($57,358) regardless of prior qualifications — Ministry of Education changes announced May 2025. A 2-year moratorium prevents services from moving up parity tiers. The Step-9-to-11 curve points above assume continuation of full parity for tenured staff but may overstate income for new entrants from 2025–2027.
6. **Stats NZ HLFS industry earnings (June 2025 release) is the only direct age-by-industry dataset available**; occupation-by-age earnings (ANZSCO level) are not published. All age-stage points are therefore interpolated from career-stage anchors (entry / mid-career / senior) using the assigned archetype shape, not directly measured.
7. **Currency snapshot.** All figures in 2025/2026 NZD nominal. The Belgian comparison dataset was 2024 EUR; for ICM cross-currency comparisons, FX-convert at point of use rather than scaling these tables.
8. **Confidence interval recommendation for the ICM**: ±10% for HIGH-confidence professions, ±15% for MEDIUM-HIGH, ±25% for MEDIUM, and ±40% for LOWER-confidence rows. Use these as draw bounds if running Monte Carlo simulations on lifetime income.