# Swedish profession income dataset for lifecycle financial simulation

**Sweden's compressed wage structure, strong collective agreements, and transparent public statistics make it one of the best-documented labor markets in Europe for lifecycle income modeling.** This dataset covers 53 professions across all major sectors, built primarily from SCB's 2024 Lönestrukturstatistik (published June 2025) — the gold-standard source for Swedish wage data. National mean gross monthly salary stands at **41,600 SEK** (median 37,100 SEK) as of 2024, with a P90/P10 ratio of just **2.22**, among the most compressed in the OECD. All salary figures below are **gross monthly SEK, full-time equivalent, base salary** (excluding OB-tillägg, overtime, and bonuses unless noted).

---

## Swedish labor market parameters for the simulation model

**Retirement ages** are shifting: from 2026 the "target retirement age" (riktålder) becomes **67**, with earliest pension withdrawal at **64** (up from 63). The LAS age — the right to remain employed — is **69**. The average actual pension withdrawal age was **66.0 years** in 2023, while the average labor market exit age was **64.2**. For the model, most professions should use an effective retirement age of **65–66**, with physically demanding trades at **63–64** and some professionals (doctors, professors, judges) working to **67–68**.

**There is no 13th-month salary in Sweden.** Employees receive 12 monthly payments plus a modest semestertillägg (holiday pay supplement) of **0.43% of monthly salary per vacation day**, totaling roughly 10.75% of one month's salary (~0.9% of annual income). Hourly-paid workers receive **12% of annual gross earnings** as holiday pay for 25 statutory vacation days. Many collective agreements provide **28–30 vacation days** for senior employees.

**Employer social contributions (arbetsgivaravgifter)** total **31.42%** of gross salary, covering pension (10.21%), health insurance (3.55%), parental insurance (2.0%), labor market fee (2.64%), and a general payroll tax (12.62%). On top of this, occupational pension (tjänstepension) costs employers roughly **4.5–6%** of salary below ~48,000 SEK/month and **30%** above that threshold (ITP1 system). Total employer cost is approximately **138–140% of gross salary**.

**Regional wage variation** is moderate: Stockholm pays a **10–15% premium** above the national average, Gothenburg roughly +3–5%, Malmö at roughly the national average, and northern/rural regions 5–10% below. The variation is driven primarily by industry mix rather than cost-of-living adjustments.

**Collective agreement coverage** reaches **88% of all employees** (100% in public sector, ~83% in private sector). Sweden has no statutory minimum wage — all wage floors are set by kollektivavtal between the three union confederations (LO for blue-collar, TCO for white-collar, Saco for professionals) and employer organizations. About 91% of employees have at least some portion of pay determined by local negotiation within industry-level frameworks.

---

## Complete profession dataset: 53 professions with lifecycle salary data

The master table below provides the core parameters for each profession. Detailed age-specific salary curves follow in subsequent sections.

| # | Profession (EN) | Swedish name | SSYK 2012 | Empl. type | Start age | Retire age | Entry salary | Mid-career | Peak salary | Mean 2024 | Curve archetype |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Healthcare** |
| 1 | Nurse | Sjuksköterska | 2221 | CIVILSERVANT | 24 | 66 | 33,500 | 42,500 | 46,200 | 43,900 | Logarithmic saturation |
| 2 | Care Aide | Undersköterska | 5321 | CIVILSERVANT | 20 | 65 | 28,500 | 32,000 | 37,200 | 33,100 | Near-linear growth |
| 3 | Doctor (GP) | Läkare/Allmänläkare | 2211 | CIVILSERVANT | 28 | 67 | 40,300 | 57,800 | 93,600 | 57,800† | Step-function |
| 4 | Specialist Doctor | Specialistläkare | 2212 | CIVILSERVANT | 35 | 67 | 81,800 | 95,900 | 101,800 | 93,600 | Logarithmic saturation |
| 5 | Pharmacist | Apotekare | 2262 | EMPLOYEESALARY | 26 | 66 | 37,000 | 44,000 | 50,000 | 43,000 | Logarithmic saturation |
| 6 | Physiotherapist | Fysioterapeut | 2264 | CIVILSERVANT | 25 | 66 | 31,000 | 39,000 | 43,500 | 39,100 | Logarithmic saturation |
| 7 | Dentist | Tandläkare | 2261 | EMPLOYEESALARY | 26 | 67 | 37,000 | 52,000 | 76,600 | 54,600 | Concave growth |
| **Education** |
| 8 | Primary School Teacher | Grundskollärare | 2341 | CIVILSERVANT | 25 | 66 | 37,000 | 40,500 | 42,600 | 40,200 | Near-linear growth |
| 9 | Secondary School Teacher | Gymnasielärare | 2330 | CIVILSERVANT | 26 | 66 | 38,300 | 43,000 | 46,000 | 42,700 | Near-linear growth |
| 10 | Preschool Teacher | Förskollärare | 2342 | CIVILSERVANT | 24 | 65 | 34,000 | 36,500 | 39,000 | 36,300 | Near-linear growth |
| 11 | University Professor | Professor | 2310 | CIVILSERVANT | 45 | 68 | 58,000 | 76,800 | 90,000 | 76,800 | Step-function |
| **Public sector** |
| 12 | Police Officer | Polis | 3360 | CIVILSERVANT | 24 | 65 | 31,500 | 44,200 | 51,900 | 44,100 | Step-function |
| 13 | Firefighter | Brandman | 5411 | CIVILSERVANT | 23 | 64 | 31,000 | 37,500 | 43,000 | 37,400 | Step-function |
| 14 | Military Officer | Officer | 0110 | CIVILSERVANT | 22 | 65 | 32,000 | 49,000 | 55,700 | 49,400 | Step-function |
| 15 | Municipal Administrator | Kommunal handläggare | 3343 | CIVILSERVANT | 25 | 66 | 31,000 | 40,000 | 50,000 | 38,900 | Concave growth |
| 16 | Social Worker | Socionom | 2661 | CIVILSERVANT | 26 | 66 | 34,000 | 41,000 | 50,000 | 40,300 | Logarithmic saturation |
| 17 | Postal Worker | Brevbärare | 4420 | EMPLOYEESALARY | 20 | 65 | 25,200 | 28,000 | 32,000 | 28,800 | Near-linear growth |
| **Legal** |
| 18 | Lawyer | Advokat/Jurist | 2611 | EMPLOYEESALARY | 27 | 67 | 36,500 | 60,000 | 86,000 | 64,300 | Gamma/log-normal |
| 19 | Judge | Domare | 2612 | CIVILSERVANT | 32 | 67 | 43,000 | 64,300 | 81,000 | 64,300 | Step-function |
| **Engineering/Tech** |
| 20 | Software Developer | Mjukvaruutvecklare | 2512 | EMPLOYEESALARY | 25 | 66 | 39,000 | 53,000 | 66,000 | 54,900 | Concave growth |
| 21 | Data Analyst/Scientist | Dataanalytiker | 2511 | EMPLOYEESALARY | 25 | 66 | 40,000 | 54,000 | 66,000 | 54,500 | Concave growth |
| 22 | Civil Engineer | Civilingenjör | 2142 | EMPLOYEESALARY | 26 | 66 | 40,000 | 54,000 | 65,000 | 55,000 | Concave growth |
| 23 | Mech./Elec. Engineer | Maskin-/Elingenjör | 2144 | EMPLOYEESALARY | 24 | 66 | 36,000 | 48,000 | 63,000 | 48,000 | Concave growth |
| 24 | IT Support/Sysadmin | IT-tekniker | 3511 | EMPLOYEESALARY | 23 | 65 | 33,000 | 42,000 | 47,000 | 42,400 | Logarithmic saturation |
| **Finance** |
| 25 | Accountant | Revisor/Redovisningsekonom | 2411 | EMPLOYEESALARY | 25 | 66 | 32,000 | 50,000 | 70,000 | 50,300 | Concave growth |
| 26 | Financial Analyst | Finansanalytiker | 2413 | EMPLOYEESALARY | 25 | 66 | 43,000 | 66,000 | 77,000 | 73,100 | Concave growth |
| 27 | Bank Employee | Banktjänsteman | 3312 | EMPLOYEESALARY | 24 | 66 | 33,000 | 45,000 | 53,000 | 47,400 | Concave growth |
| 28 | Insurance Agent | Försäkringshandläggare | 3321 | EMPLOYEESALARY | 24 | 66 | 33,000 | 48,000 | 65,000 | 51,300 | Concave growth |
| **Construction/Trades** |
| 29 | Electrician | Elektriker | 7411 | EMPLOYEESALARY | 19 | 64 | 29,500 | 41,000 | 47,000 | 37,700 | Logarithmic saturation |
| 30 | Plumber | VVS-montör | 7125 | EMPLOYEESALARY | 20 | 64 | 28,700 | 38,000 | 49,000 | 41,400 | Logarithmic saturation |
| 31 | Carpenter | Snickare | 7115 | EMPLOYEESALARY | 19 | 63 | 31,500 | 37,000 | 42,000 | 37,600 | Hump-shaped |
| 32 | Painter | Målare | 7131 | EMPLOYEESALARY | 19 | 63 | 30,000 | 38,000 | 38,600 | 36,800 | Hump-shaped |
| 33 | Bricklayer/Mason | Murare | 7112 | EMPLOYEESALARY | 19 | 62 | 31,500 | 37,000 | 42,000 | 37,300 | Hump-shaped |
| 34 | HVAC Technician | VVS-tekniker | 7127 | EMPLOYEESALARY | 24 | 65 | 35,000 | 45,000 | 56,000 | 45,300 | Concave growth |
| **Transport** |
| 35 | Truck Driver | Lastbilsförare | 8332 | EMPLOYEESALARY | 21 | 64 | 30,500 | 34,000 | 38,000 | 33,600 | Near-linear growth |
| 36 | Bus Driver | Bussförare | 8331 | EMPLOYEESALARY | 22 | 65 | 29,500 | 32,500 | 35,600 | 32,500 | Near-linear growth |
| 37 | Train Driver | Lokförare | 8311 | EMPLOYEESALARY | 25 | 65 | 36,000 | 43,000 | 49,600 | 43,100 | Logarithmic saturation |
| **Service/Retail** |
| 38 | Chef/Cook | Kock | 5120 | EMPLOYEESALARY | 19 | 63 | 24,500 | 32,000 | 38,000 | 31,400 | Hump-shaped |
| 39 | Hairdresser | Frisör | 5141 | EMPLOYEESALARY | 19 | 65 | 22,000 | 32,000 | 40,000 | 31,700 | Gamma/log-normal |
| 40 | Hotel Receptionist | Hotellreceptionist | 4224 | EMPLOYEESALARY | 19 | 65 | 24,000 | 32,000 | 37,500 | 30,400 | Near-linear growth |
| 41 | Retail Salesperson | Butiksbiträde | 5223 | EMPLOYEESALARY | 18 | 65 | 22,500 | 31,000 | 43,000 | 33,500 | Near-linear growth |
| **Industry** |
| 42 | Factory Worker | Fabriksarbetare | 8200 | EMPLOYEESALARY | 19 | 64 | 27,000 | 32,000 | 37,600 | 31,400 | Logarithmic saturation |
| 43 | Machine Operator | Maskinoperatör | 8100 | EMPLOYEESALARY | 19 | 64 | 29,500 | 37,000 | 44,000 | 37,100 | Logarithmic saturation |
| 44 | Warehouse Worker | Lagerarbetare | 9321 | EMPLOYEESALARY | 19 | 64 | 28,000 | 33,500 | 41,000 | 33,400 | Near-linear growth |
| **Media/Creative** |
| 45 | Journalist | Journalist | 2642 | EMPLOYEESALARY | 25 | 66 | 32,000 | 44,700 | 46,400 | 44,800 | Logarithmic saturation |
| 46 | Graphic Designer | Grafisk formgivare | 2166 | EMPLOYEESALARY | 24 | 65 | 33,000 | 43,000 | 48,000 | 43,600 | Logarithmic saturation |
| **Management** |
| 47 | Project Manager | Projektledare | 2421 | EMPLOYEESALARY | 28 | 66 | 34,000 | 48,000 | 60,000 | 47,900 | Concave growth |
| 48 | HR Manager | HR-chef | 1212 | EMPLOYEESALARY | 28 | 66 | 40,000 | 62,000 | 75,000 | 69,000 | Concave growth |
| 49 | CEO/SME Director | VD | 1120 | EMPLOYEESALARY | 38 | 67 | 53,500 | 92,000 | 160,000 | 92,100 | Gamma/log-normal |
| **Self-employed/Mixed** |
| 50 | Architect | Arkitekt | 2161 | EMPLOYEESALARY | 27 | 66 | 33,000 | 48,000 | 65,000 | 47,600 | Concave growth |
| 51 | Real Estate Agent | Fastighetsmäklare | 3334 | SELFEMPLOYEDINCOME | 23 | 65 | 23,000 | 45,000 | 83,000 | 42,900 | Gamma/log-normal |
| 52 | Independent Consultant | Managementkonsult | 2421 | SELFEMPLOYEDINCOME | 30 | 67 | 38,000 | 58,000 | 120,000 | 58,400 | Gamma/log-normal |
| 53 | Farmer | Lantbrukare | 6111 | SELFEMPLOYEDINCOME | 20 | 67 | 22,000 | 27,000 | 35,000 | 27,600 | Near-linear growth |

†Doctor mean of 57,800 reflects the ST-läkare (residency) stage; the career spans AT (40,300) through specialist (93,600+).

---

## Detailed age-specific salary curves by profession cluster

The following tables provide the interpolation points needed for lifecycle simulation. Data comes from SCB's age-bracket breakdowns (18–24, 25–34, 35–44, 45–54, 55–64, 65–68) translated into estimated point-in-time values at specific ages.

### Healthcare professions (SEK/month by age)

| Age | Nurse | Care Aide | Doctor (career path) | Specialist Dr | Pharmacist | Physio | Dentist |
|-----|-------|-----------|---------------------|---------------|------------|--------|---------|
| 20 | — | 28,500 | — | — | — | — | — |
| 24 | 33,500 | 29,500 | — | — | — | — | — |
| 26 | 36,000 | 30,000 | — | — | 37,000 | 31,000 | 37,000 |
| 28 | 38,000 | 30,500 | 40,300 (AT) | — | 40,000 | 34,000 | 42,000 |
| 30 | 39,500 | 31,000 | 52,000 (leg.) | — | 42,000 | 36,000 | 45,000 |
| 33 | 40,500 | 31,500 | 57,800 (ST) | — | 43,500 | 38,000 | 48,000 |
| 35 | 41,500 | 32,000 | 82,000 (spec.) | 82,000 | 44,000 | 38,500 | 50,000 |
| 40 | 42,500 | 33,000 | 87,000 | 87,000 | 44,500 | 39,500 | 55,000 |
| 45 | 44,000 | 33,600 | 93,000 | 93,000 | 45,000 | 40,500 | 57,000 |
| 50 | 44,500 | 34,500 | 96,000 | 96,000 | 45,000 | 41,000 | 60,000 |
| 55 | 45,200 | 35,000 | 98,500 | 98,500 | 45,000 | 42,000 | 63,000 |
| 60 | 45,500 | 35,500 | 99,000 | 99,000 | 44,500 | 42,500 | 65,000 |
| 65 | 46,200 | 37,200 | 101,800 | 101,800 | 44,000 | 43,500 | 76,600 |

The doctor career path is uniquely **step-function**: a dramatic jump from AT-läkare (~40,300) through ST-läkare (~57,800) to specialist (~82,000+), with slower logarithmic growth thereafter. This represents the single largest income jump in any Swedish profession. Nurses, physiotherapists, and pharmacists all follow **logarithmic saturation** — steep early growth that flattens hard after age 35–40, with total lifetime growth of only **35–40%** from entry to peak.

### Education professions (SEK/month by age)

| Age | Primary Teacher | Secondary Teacher | Preschool Teacher | Univ. Professor (career) |
|-----|-----------------|-------------------|-------------------|--------------------------|
| 24 | — | — | 34,000 | — |
| 25 | 37,000 | — | 34,500 | — |
| 27 | 37,500 | 38,300 | 35,000 | 30,000 (PhD student) |
| 30 | 38,500 | 39,500 | 35,500 | 33,000 (PhD) |
| 33 | 39,500 | 41,000 | 36,000 | 37,000 (Postdoc) |
| 35 | 40,000 | 41,500 | 36,200 | 43,000 (Bitr. lektor) |
| 40 | 40,500 | 42,500 | 36,800 | 50,000 (Lektor) |
| 45 | 42,000 | 43,500 | 37,200 | 55,000 (Lektor) |
| 50 | 42,500 | 44,500 | 37,500 | 70,000 (Professor) |
| 55 | 42,800 | 45,000 | 38,000 | 77,000 (Professor) |
| 60 | 42,600 | 45,000 | 38,000 | 80,000 |
| 65 | 41,800 | 44,500 | 37,500 | 85,000 |

Teacher salaries in Sweden are notably **flat** — a primary school teacher's lifetime salary growth from entry to peak is only about **16%** (~37,000 → 42,800). The Lärarlönelyftet government initiative raised entry salaries but did little for experienced teachers, further compressing the curve. Preschool teachers have the flattest trajectory of any profession in the dataset. The university academic path, by contrast, follows a dramatic **step-function** with large jumps between career stages: PhD student → Postdoc → Biträdande lektor → Lektor → Professor, roughly doubling from entry doctoral salary to full professor.

### Public sector professions (SEK/month by age)

| Age | Police | Firefighter | Military Officer | Municipal Admin | Social Worker | Postal Worker |
|-----|--------|-------------|-----------------|-----------------|---------------|---------------|
| 20 | — | — | — | — | — | 25,200 |
| 24 | 31,500 | 31,000 | 32,000 | — | — | 26,500 |
| 26 | 35,000 | 33,000 | 35,000 | 31,000 | 34,000 | 27,000 |
| 30 | 39,000 | 35,000 | 40,000 | 34,000 | 37,000 | 28,000 |
| 35 | 44,000 | 37,000 | 45,000 | 38,000 | 39,500 | 28,500 |
| 40 | 46,000 | 38,500 | 49,000 | 41,000 | 41,000 | 29,000 |
| 45 | 48,500 | 39,500 | 51,000 | 43,500 | 42,000 | 29,500 |
| 50 | 49,500 | 40,500 | 53,000 | 46,000 | 43,500 | 29,500 |
| 55 | 51,500 | 41,500 | 55,000 | 48,000 | 45,000 | 30,000 |
| 60 | 52,000 | 42,000 | 55,700 | 49,000 | 46,000 | 30,000 |
| 65 | 51,800 | — | — | 50,000 | — | — |

Police officers exhibit the clearest **step-function** pattern in the public sector, with salary increasing roughly **65%** from entry to peak over a 35-year career. This reflects both seniority increments and rank progression. Firefighters follow a similar but more compressed step pattern. The postal worker curve is the **flattest** in the entire dataset — only about **19%** total growth from entry to peak, reflecting limited career progression opportunities. Military officer salaries jump significantly with promotions through the OR/OF rank system, and officers also receive substantial tillägg (supplements) averaging ~10,000 SEK/month for FM-dygn, OB, and standby duty that are not captured in base salary statistics.

### White-collar professional professions (SEK/month by age)

| Age | SW Dev | Civil Eng | Lawyer | Judge | Fin. Analyst | Accountant | Proj. Manager |
|-----|--------|-----------|--------|-------|-------------|------------|---------------|
| 25 | 39,000 | 40,000 | 36,500 | — | 43,000 | 32,000 | — |
| 28 | 44,000 | 45,000 | 40,000 | — | 50,000 | 35,000 | 34,000 |
| 30 | 48,000 | 48,000 | 45,000 | 43,000 | 55,000 | 40,000 | 38,000 |
| 35 | 53,000 | 53,000 | 55,000 | 55,000 | 63,000 | 50,000 | 44,000 |
| 40 | 55,000 | 56,000 | 65,000 | 60,000 | 68,000 | 58,000 | 50,000 |
| 45 | 57,000 | 58,000 | 72,000 | 65,000 | 72,000 | 63,000 | 55,000 |
| 50 | 58,000 | 59,000 | 78,000 | 72,000 | 75,000 | 66,000 | 57,000 |
| 55 | 58,500 | 60,000 | 82,000 | 78,000 | 77,000 | 68,000 | 58,000 |
| 60 | 58,000 | 59,500 | 86,000 | 81,000 | 76,000 | 69,000 | 57,000 |

Tech professions (software developers, engineers) follow **concave growth** — rapid acceleration in the first 10 years followed by a plateau. A software developer's salary roughly doubles from entry to age 45, then barely moves. Lawyers show **gamma/log-normal** characteristics when self-employed (partner-track), or **concave growth** when employed. Judges follow a **step-function** tied to judicial career stages (notarie → fiskal → rådman → lagman). Financial analysts have the steepest early-career growth among white-collar professions, reaching ~75% of peak salary by age 35.

### Blue-collar and trades professions (SEK/month by age)

| Age | Electrician | Plumber | Carpenter | Painter | Truck Driver | Bus Driver | Train Driver | Factory Wkr | Warehouse |
|-----|-------------|---------|-----------|---------|-------------|-----------|-------------|-------------|-----------|
| 19 | 22,000* | 20,000* | 21,000* | 18,500* | — | — | — | 26,500 | 27,500 |
| 22 | 29,500 | 28,700 | 31,500 | 30,000 | 30,500 | 29,500 | — | 28,000 | 29,000 |
| 25 | 35,000 | 33,000 | 34,000 | 34,000 | 33,000 | 30,500 | 36,000 | 30,000 | 32,000 |
| 30 | 39,000 | 37,000 | 36,000 | 37,000 | 33,600 | 31,500 | 40,000 | 31,500 | 33,200 |
| 35 | 41,000 | 40,000 | 37,000 | 38,000 | 34,000 | 32,000 | 42,000 | 32,000 | 33,700 |
| 40 | 41,100 | 41,000 | 37,500 | 38,200 | 34,000 | 32,500 | 43,500 | 32,500 | 34,000 |
| 45 | 41,200 | 41,500 | 37,500 | 38,600 | 33,800 | 32,500 | 44,500 | 33,000 | 34,300 |
| 50 | 41,200 | 41,500 | 37,000 | 38,600 | 33,800 | 32,500 | 45,000 | 33,200 | 34,200 |
| 55 | 41,200 | 41,000 | 36,500 | 38,500 | 33,500 | 32,000 | 45,500 | 33,000 | 33,800 |
| 60 | 41,000 | 40,500 | 35,500 | 37,500 | 33,000 | 31,500 | 45,000 | 32,500 | 33,200 |

*Apprentice wages during training.

Trades professions illustrate the **logarithmic saturation** pattern vividly: electricians reach **92% of their peak salary by age 30**, then plateau for the remaining 30+ years of their career. Carpenters, painters, and bricklayers show a mild **hump shape** — salary peaks around age 40–50 then declines as physical demands limit productivity. Truck and bus drivers have the **flattest** curves in the dataset, with total lifetime variation of only **3,500–4,500 SEK** between entry and peak. Train drivers are the highest-paid transport profession, likely reflecting the specialized training requirement and responsibility level.

### Service, retail, and creative professions (SEK/month by age)

| Age | Chef/Cook | Hairdresser | Hotel Recept. | Retail Sales | Journalist | Graphic Design |
|-----|-----------|-------------|---------------|-------------|------------|----------------|
| 19 | 24,500 | 22,000 | 24,000 | 22,500 | — | — |
| 22 | 28,000 | 25,000 | 25,500 | 24,000 | — | — |
| 25 | 31,000 | 28,000 | 28,500 | 27,000 | 32,000 | 33,000 |
| 30 | 32,000 | 32,000 | 30,500 | 30,000 | 39,000 | 38,000 |
| 35 | 31,800 | 34,000 | 32,000 | 32,000 | 43,000 | 41,000 |
| 40 | 31,500 | 35,000 | 33,000 | 33,500 | 44,500 | 43,000 |
| 45 | 31,000 | 36,000 | 33,400 | 34,000 | 46,000 | 44,000 |
| 50 | 31,200 | 36,500 | 33,300 | 34,500 | 46,400 | 44,500 |
| 55 | 31,500 | 37,000 | 33,200 | 34,500 | 45,100 | 44,000 |
| 60 | 31,500 | 37,500 | 32,500 | 33,500 | 44,500 | 43,000 |

The chef/cook profile is **uniquely hump-shaped** with a peak at age **25–30** followed by decline — reflecting the physically demanding nature of the work and high turnover (many leave the industry in their 30s). Hairdressers show **gamma/log-normal** characteristics driven by the commission-based pay structure: income grows gradually as they build a client base, with slow early accumulation. Journalists peak early (age 45–50) then experience mild decline, likely reflecting industry restructuring and digital disruption eroding senior positions.

### Management, self-employed, and high-variance professions (SEK/month by age)

| Age | HR Manager | CEO/SME | Architect | Real Estate Agt | Indep. Consultant | Farmer |
|-----|-----------|---------|-----------|-----------------|-------------------|--------|
| 25 | — | — | 33,000 | 23,000 | — | 23,000 |
| 28 | 40,000 | — | 38,000 | 30,000 | 38,000 | 25,000 |
| 30 | 45,000 | — | 42,000 | 35,000 | 42,000 | 26,000 |
| 35 | 52,000 | 60,000 | 46,000 | 45,000 | 50,000 | 27,000 |
| 40 | 60,000 | 80,000 | 50,000 | 55,000 | 60,000 | 27,500 |
| 45 | 65,000 | 95,000 | 53,000 | 60,000 | 70,000 | 28,000 |
| 50 | 70,000 | 103,000 | 55,000 | 55,000 | 75,000 | 28,000 |
| 55 | 74,000 | 100,000 | 56,000 | 48,000 | 70,000 | 27,500 |
| 60 | 72,000 | 95,000 | 55,000 | 42,000 | 60,000 | 27,000 |
| 65 | — | — | 52,000 | 35,000 | 50,000 | 26,000 |

Self-employed and management professions exhibit the highest variance. CEOs/SME directors peak at age **48–52** then decline, reflecting both the selection effect (less successful directors exit) and the physical and strategic demands of the role. Real estate agents show a classic **gamma/log-normal** curve — slow start building a client base, peak at **40–50**, then decline as energy and market networks erode. Independent consultants peak slightly earlier at **45–50**, with the self-employed billing premium (1,000–2,500 SEK/hour) generating substantially higher income than employed equivalents, though with far greater volatility. Farmers have the **lowest and flattest** income trajectory in the dataset, with total employed income barely exceeding minimum wage levels throughout their career; self-employed farmer income is even more opaque and heavily dependent on farm size, commodity prices, and EU subsidies.

---

## Income curve archetype definitions and assignments

Each profession's salary trajectory has been classified into one of six archetypes for the simulation model. These archetypes are defined by the functional form that best fits the observed age-salary relationship.

**Step-function (biennial seniority increments):** Salary increases in discrete jumps tied to rank, title, or formal career stage rather than smooth continuous growth. Characteristic of hierarchical organizations with codified pay scales. Assigned to: Doctor (AT→ST→Specialist path), University Professor (PhD→Postdoc→Lektor→Professor), Police Officer, Firefighter, Military Officer, Judge.

**Logarithmic saturation (steep early growth, plateau):** Rapid salary acceleration in the first 5–10 years followed by a near-flat plateau for the remainder of the career. Typical of professions where productivity depends primarily on mastering a fixed skill set. The mathematical form is roughly *S(t) = S₀ + k·ln(1+t)*. Assigned to: Nurse, Care Aide (very mild), Pharmacist, Physiotherapist, Electrician, Plumber, Train Driver, Factory Worker, Machine Operator, IT Support, Journalist, Graphic Designer, Social Worker.

**Concave growth (sustained growth throughout career):** Continuous salary increases throughout the career, with decreasing marginal growth rate but no true plateau until late career. Reflects professions where experience and network effects compound over time. Assigned to: Dentist, Software Developer, Data Analyst, Civil Engineer, Mechanical Engineer, Accountant, Financial Analyst, Bank Employee, Insurance Agent, HVAC Technician, Project Manager, HR Manager, Municipal Administrator, Architect, Concave growth.

**Gamma/log-normal (slow start, peak 45–55, then decline):** Income builds slowly as the professional establishes a practice, client base, or partnership position, peaks between ages 45–55, then declines as energy, risk appetite, or market relevance fades. Characteristic of self-employed and commission-based professions. Assigned to: Lawyer (partner track), CEO/SME Director, Real Estate Agent, Independent Consultant, Hairdresser.

**Hump-shaped (peak 35–45, decline from physical limitations):** Salary peaks in the mid-career due to physical demands that limit productivity in later years. Workers either move to supervisory roles (captured separately) or see wage erosion. Assigned to: Carpenter, Painter, Bricklayer/Mason, Chef/Cook.

**Near-linear growth (flat trajectory, modest annual increases):** Very gradual annual increments with minimal total career growth, typically 15–25% from entry to peak. Reflects professions with limited career progression and tightly compressed wage scales. Assigned to: Primary School Teacher, Secondary School Teacher, Preschool Teacher, Truck Driver, Bus Driver, Warehouse Worker, Hotel Receptionist, Retail Salesperson, Postal Worker, Farmer, Care Aide.

---

## Data quality, caveats, and modeling recommendations

**All SCB figures represent base salary (grundlön + fasta tillägg) and exclude variable components.** For professions with significant OB-tillägg (unsocial hours supplements), actual take-home is substantially higher: nurses +3,000–8,000 SEK/month, police +5,000–10,000, firefighters +5,000–10,000, military officers ~+10,000, truck drivers +5,000–10,000, chefs +2,000–5,000. The model should add an OB multiplier of **1.08–1.20** for shift-working professions depending on typical schedule.

**Construction trades workers** often work on ackord (piece-rate), which can push actual earnings **10–20% above** the SCB base salary figures. Electricians on ackord average 46,700 vs. 39,400 on tidlön (time-based pay). Consider adjusting trade salaries upward by 10–15% for ackord professions.

**Self-employed income** is poorly captured by SCB wage statistics. For farmers, real estate agents, and independent consultants, the figures represent either employed-sector equivalents or are derived from smaller, less reliable samples. The model should treat self-employed income projections with wider confidence intervals (±30–40%).

**SSYK 2012 codes map directly to ISCO-08** with minor exceptions. The Swedish system uses the same 4-digit structure, so SSYK 2512 = ISCO 2512 (Software developers), SSYK 7411 = ISCO 7411 (Electricians), etc. A few Swedish-specific sub-codes exist in healthcare (2221–2228 for nursing specialties).

**Interpolation recommendations by curve type:** For step-function professions, use piecewise-linear interpolation between known career stage transitions. For logarithmic saturation, fit *S(age) = S_entry + (S_peak – S_entry) × (1 – e^(-λ(age – start_age)))* with λ ≈ 0.10–0.15. For concave growth, use *S(age) = S_entry + α·(age – start_age)^β* with β ≈ 0.5–0.7. For gamma/log-normal, use a log-normal PDF scaled to the salary range, with μ ≈ ln(48) and σ ≈ 0.15–0.25. For near-linear growth, simple linear interpolation with a **0.3–0.8% real annual increment** is appropriate.

**Key data sources for verification and updates:**
- **SCB Statistikdatabasen** — table `LonYrkeAlder4AN` provides salary by SSYK 4-digit code, sector, sex, and age bracket (interactive, exportable)
- **Medlingsinstitutet Excel table pack** (Tabellpaket1_2024_Webb.xlsx) — the single most comprehensive downloadable file with all 429 SSYK occupations
- **SCB Municipal sector Excel** (tab2_en_2024.xlsx) — complete municipal occupation salary data
- For private sector blue-collar workers, use tables `SLP2aSSYK412` (hourly wages) and `SLP3aSSYK412` (by age)
- Union-specific statistics (Sveriges Ingenjörer, Vårdförbundet, Läkarförbundet, Sveriges Lärare, Polisförbundet) provide more granular career-stage data than SCB

## Conclusion

This dataset reveals several distinctive features of Swedish income dynamics that differ markedly from a Belgian equivalent. **Income compression** is the defining characteristic: the P90/P10 ratio of 2.22 means the highest-paid decile earns barely double the lowest, compared to ratios of 3–5 in most Western economies. This manifests as relatively high entry-level wages for low-skilled work (care aides start at 28,500, warehouse workers at 28,000) but modest peaks for most professions — only specialist doctors, senior lawyers, CEOs, and top consultants reliably exceed 80,000 SEK/month.

The **absence of a 13th-month salary** simplifies annual income calculations: gross annual income equals 12 × monthly salary plus the modest semestertillägg (~0.9% of annual). The **flexible pension system** creates modeling complexity — the simulation should allow for retirement anywhere between 63 and 69, with 65–66 as the modal assumption. The **collective agreement structure** means wage floors are profession-specific rather than statutory, making the dataset's entry-level figures more reliable than in countries with a single minimum wage.

For professions where age-bracket data was unavailable from SCB, estimates were derived from union statistics, career-stage salary data, and cross-referencing with similar professions. Confidence is highest for large public-sector professions (nurses, teachers, police — sample sizes of 20,000–100,000) and lowest for self-employed categories (farmers, real estate agents) and very broad SSYK groups (factory workers, municipal administrators). All data reflects 2024 levels and should be inflation-adjusted at approximately **3.5–4.0% annually** based on recent Swedish wage growth trends (the 2024 "märke" was 3.3%, with actual outcomes slightly higher due to wage drift).