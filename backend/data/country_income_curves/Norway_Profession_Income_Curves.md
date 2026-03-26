# Norwegian profession income curves for lifecycle simulation

**Norway's 53 most common professions mapped with age-indexed gross monthly income data in NOK, calibrated to SSB 2024/2025 statistics, tariff agreements, and union surveys.** The dataset below covers healthcare, education, public sector, engineering, finance, legal, trades, industrial, logistics, retail/service, creative, management, self-employed, and maritime professions — each with career start age, effective retirement age, curve type, and 8–10 salary anchor points for piecewise-linear interpolation. Norway's national average gross monthly wage stands at **NOK 59,370** (SSB, November 2024), with a median of **NOK 53,490**. All figures represent gross monthly salary including irregular supplements but excluding overtime.

---

## Structural parameters for the Norwegian model

Norway's retirement system differs fundamentally from most European models. The **AFP (Avtalefestet pensjon)** scheme allows early retirement from **age 62** for workers in companies with collective agreements (covers ~50% of private sector and nearly all public sector). Full state pension (alderspensjon) is available from **age 67**, though the 2011 pension reform allows flexible drawdown from 62 if sufficient pension accrual exists. Certain professions carry **særaldersgrense** (special retirement ages): police, firefighters, and military officers at **60**, with the "85-year rule" allowing exit up to 3 years earlier when age plus years of service equals 85.

The effective average retirement age in Norway is **65.8 years** (2024), with men averaging 65.2 and women 66.4. The most common single exit age is 67. About 28% of 62–66-year-olds draw early pension. Public sector workers historically retired earlier, but this gap is narrowing.

Norway has **no statutory national minimum wage**. Instead, nine sectors have legally binding minimum rates through *allmenngjøring* (universal application of collective agreements): construction skilled workers at **NOK 264/hour** (~43,000/month), electricians at **NOK 270/hour** (~44,000/month), hospitality workers at **NOK 198/hour** (~32,000/month), and agriculture at **NOK 176/hour** (~29,000/month). These floors are substantially higher than Belgium's statutory minimum.

Norwegian wage compression is among the strongest globally. The **90:10 earnings ratio is approximately 3.5**, and coordinated collective bargaining — centered on the *frontfag* model where export industry negotiations set the norm — accounts for roughly **two-thirds** of the inequality gap versus the US. The Gini coefficient for pre-tax earnings among workers aged 25–60 is approximately **0.23**, compared to Belgium's ~0.25 for disposable income. Both countries achieve compressed wage structures, but through different mechanisms: Belgium through automatic indexation and statutory minimums, Norway through coordinated bargaining. Norway's wage spread between professions is somewhat less compressed than Belgium's at the top end (oil sector, finance, and medicine create larger upside outliers), but the floor is higher.

Public sector salaries follow **ansiennitetsstiger** (seniority ladders) with defined steps at 0, 2, 4, 6, 8, 10, and 16 years in the KS (municipal) system. After 16 years, no further automatic increments exist — growth depends entirely on local negotiations. This creates a distinctive **step-function curve that flattens after roughly 16 years of experience**. Private sector curves are more continuous and concave, with growth persisting longer but decelerating. In both sectors, wage growth generally plateaus in the mid-50s.

---

## Healthcare professions

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 1 | **Nurse** (sykepleier) | CIVILSERVANT | 24 | 65 | step_function | 24→43,000 · 26→44,000 · 28→45,500 · 30→47,000 · 34→49,500 · 38→51,000 · 40→52,500 · 45→54,000 · 50→55,000 · 55→55,500 · 60→56,000 · 65→56,500 |
| 2 | **GP / family doctor** (fastlege) | SELFEMPLOYEDINCOME | 29 | 67 | logarithmic_saturation | 29→46,000 · 31→60,000 · 33→75,000 · 35→95,000 · 38→110,000 · 42→125,000 · 47→135,000 · 52→140,000 · 57→138,000 · 62→132,000 · 67→125,000 |
| 3 | **Specialist doctor** (overlege) | EMPLOYEESALARY | 28 | 67 | logarithmic_saturation | 28→46,000 · 30→58,000 · 33→68,000 · 36→82,000 · 39→92,000 · 42→100,000 · 46→108,000 · 50→112,000 · 55→115,000 · 60→117,000 · 65→118,000 |
| 4 | **Care aide** (helsefagarbeider) | CIVILSERVANT | 20 | 64 | step_function | 20→36,500 · 22→37,500 · 24→38,500 · 26→39,500 · 28→41,500 · 30→43,000 · 35→45,000 · 40→47,000 · 45→48,000 · 50→48,500 · 55→49,000 · 60→49,500 |
| 5 | **Physiotherapist** (fysioterapeut) | CIVILSERVANT | 24 | 67 | step_function | 24→42,500 · 26→43,500 · 28→44,500 · 30→46,000 · 34→48,500 · 38→50,000 · 40→51,000 · 45→52,500 · 50→53,500 · 55→54,000 · 60→54,500 · 65→55,000 |
| 6 | **Dentist** (tannlege) | SELFEMPLOYEDINCOME | 26 | 67 | logarithmic_saturation | 26→48,000 · 28→52,000 · 30→58,000 · 33→68,000 · 36→78,000 · 40→90,000 · 45→100,000 · 50→108,000 · 55→110,000 · 60→108,000 · 65→105,000 |
| 7 | **Pharmacist** (farmasøyt) | EMPLOYEESALARY | 25 | 67 | step_function | 25→46,000 · 27→47,500 · 30→49,500 · 33→52,000 · 36→54,500 · 40→57,000 · 45→59,000 · 50→61,000 · 55→62,000 · 60→63,000 · 65→63,500 |

Nurses follow the KS 3-year bachelor seniority scale: guaranteed NOK 507,400/year at 0 years rising to 596,400 at 16 years ansiennitet (2024 tariff), with shift supplements (turnustillegg) adding **15–20%** above guarantee levels for the ~66% who work rotating shifts. The SSB average of ~56,000/month for nurses reflects this blended figure. GPs are predominantly self-employed with gross practice income averaging ~1.6 million NOK/year, though 30–40% goes to practice costs. Hospital specialist doctors (overleger) have structured base pay plus UTA (extended working time) and call duty supplements, with SSB averages around **106,000/month** across all experience levels.

---

## Education professions

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 8 | **Primary school teacher** (grunnskolelærer) | CIVILSERVANT | 25 | 66 | step_function | 25→49,000 · 27→50,000 · 29→51,000 · 31→52,000 · 33→53,500 · 35→55,000 · 40→57,500 · 45→60,000 · 50→62,000 · 55→63,000 · 60→64,000 · 65→64,500 |
| 9 | **Secondary school teacher** (lektor, VGS) | CIVILSERVANT | 26 | 66 | step_function | 26→52,000 · 28→53,000 · 30→54,000 · 32→55,000 · 34→56,500 · 36→58,000 · 40→60,000 · 42→62,500 · 46→65,000 · 50→66,000 · 55→67,000 · 60→68,000 |
| 10 | **University professor** (track: lektor→professor) | CIVILSERVANT | 30 | 67 | step_function | 30→52,000 · 33→55,000 · 36→60,000 · 40→65,000 · 44→70,000 · 48→76,000 · 52→80,000 · 56→82,000 · 60→83,000 · 65→84,000 |

Since 2017, all new primary school teachers complete a **5-year master's degree** and enter as adjunkt med tillegg or lektor, commanding higher salaries than the old 4-year system. KS guarantee for lektor at 0 years: NOK 614,100/year (51,175/month), rising to 745,100 (62,092/month) at 16 years. The biggest single jump occurs at the 16-year step, with an increase of ~72,000 NOK/year. The university professor track involves rank transitions (universitetslektor → førsteamanuensis → professor) with each transition adding **NOK 80,000–200,000/year** — the promotion to full professor at approximately age 45–50 represents the largest salary jump.

---

## Public sector professions

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 11 | **Police officer** (politibetjent) | CIVILSERVANT | 23 | 60 | step_function | 23→42,500 · 25→44,500 · 28→47,000 · 31→52,000 · 34→56,000 · 37→60,000 · 40→64,000 · 45→68,000 · 50→72,000 · 55→76,000 · 58→78,000 |
| 12 | **Firefighter** (brannkonstabel) | CIVILSERVANT | 23 | 60 | step_function | 23→40,000 · 25→42,500 · 28→46,000 · 31→49,000 · 34→52,000 · 37→55,000 · 40→58,000 · 45→62,000 · 50→64,000 · 55→65,000 · 58→66,000 |
| 13 | **Military officer** (offiser) | CIVILSERVANT | 23 | 60 | step_function | 23→40,000 · 25→43,000 · 28→48,000 · 31→55,000 · 34→62,000 · 37→68,000 · 40→73,000 · 45→78,000 · 50→84,000 · 55→90,000 · 58→92,000 |
| 14 | **Municipal clerk** (saksbehandler/rådgiver) | CIVILSERVANT | 25 | 67 | step_function | 25→42,000 · 27→43,500 · 29→45,500 · 31→48,000 · 35→52,000 · 39→56,000 · 43→60,000 · 47→63,000 · 51→65,000 · 55→66,000 · 60→67,000 · 65→68,000 |

Police officers received a significant pay boost in 2025, with the minimum for bachelor-required positions rising to **NOK 510,000/year** (42,500/month). The SSB average for all police is ~62,000/month, reflecting mid-career officers with shift supplements that add 15–25% to base pay. Police, firefighters, and military all carry the **særaldersgrense at 60**, with the 85-year rule allowing even earlier departure. Military officer income includes substantial activity-based allowances (exercises, duty watches, sea service) that push total compensation 15–30% above base regulativlønn — FFI reports median total income of **860,000/year** for officers.

---

## Engineering and technology professions

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 15 | **Civil engineer** (sivilingeniør bygg) | EMPLOYEESALARY | 25 | 67 | concave_sustained | 25→54,000 · 28→60,000 · 30→65,000 · 33→72,000 · 36→78,000 · 40→85,000 · 45→91,000 · 50→95,000 · 55→98,000 · 60→99,000 · 65→100,000 |
| 16 | **Software developer** (utvikler) | EMPLOYEESALARY | 24 | 67 | concave_sustained | 24→54,000 · 26→60,000 · 28→67,000 · 30→74,000 · 33→82,000 · 36→88,000 · 40→94,000 · 45→100,000 · 50→104,000 · 55→107,000 · 60→109,000 · 65→110,000 |
| 17 | **Electrical engineer** (elektroingeniør) | EMPLOYEESALARY | 25 | 67 | concave_sustained | 25→54,000 · 28→60,000 · 30→66,000 · 33→73,000 · 36→80,000 · 40→88,000 · 45→95,000 · 50→100,000 · 55→103,000 · 60→104,000 · 65→105,000 |
| 18 | **Mechanical engineer** (maskiningeniør) | EMPLOYEESALARY | 25 | 67 | concave_sustained | 25→54,000 · 28→59,000 · 30→64,000 · 33→71,000 · 36→78,000 · 40→85,000 · 45→92,000 · 50→97,000 · 55→100,000 · 60→101,000 · 65→102,000 |
| 19 | **Data scientist** (dataanalytiker/dataforsker) | EMPLOYEESALARY | 25 | 67 | concave_sustained | 25→54,000 · 28→60,000 · 30→66,000 · 33→73,000 · 36→80,000 · 40→88,000 · 45→96,000 · 50→102,000 · 55→106,000 · 60→107,000 · 65→108,000 |

Engineering salaries in Norway follow a clear concave pattern. Tekna reports 2024 starting salaries (begynnerlønn) for masters at **NOK 645,334/year** (~54,000/month), with ~9% annual growth for the youngest cohorts declining to ~4% by mid-career. Software developers command the steepest curves: the kode24 annual survey (2,000+ respondents) shows masters hitting **millionlønn** (1,000,000 NOK/year = 83,333/month) after approximately 7 years. Electrical engineers benefit from strong energy sector demand (grid expansion, renewables), while mechanical engineers — despite the lowest bachelor-level pay among engineering specializations — earn substantial premiums in oil and gas. The bachelor-master salary gap across engineering is **10–15%** at career start, widening to **15–20%** by mid-career.

---

## Finance professions

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 20 | **Accountant** (regnskapsfører) | EMPLOYEESALARY | 24 | 67 | concave_sustained | 24→42,000 · 27→46,000 · 30→51,000 · 33→56,000 · 36→60,000 · 40→65,000 · 45→69,000 · 50→72,000 · 55→74,000 · 60→75,000 · 65→76,000 |
| 21 | **Financial analyst** (finansanalytiker) | EMPLOYEESALARY | 25 | 67 | concave_sustained | 25→52,000 · 27→58,000 · 30→68,000 · 33→78,000 · 36→86,000 · 40→95,000 · 45→105,000 · 50→112,000 · 55→118,000 · 60→122,000 · 65→125,000 |
| 22 | **Bank employee** (bankrådgiver) | EMPLOYEESALARY | 23 | 67 | step_function | 23→42,000 · 25→44,000 · 28→48,000 · 31→53,000 · 35→60,000 · 39→66,000 · 43→72,000 · 47→76,000 · 51→79,000 · 55→82,000 · 60→83,000 · 65→84,000 |

Financial analysts represent Norway's steepest non-medical salary curves, with SSB 2025 averages at **NOK 79,720/month** and strong bonus components adding 20–50% at senior levels. The Finansforbundet's formal *lønnstrinn* (step) system in banking creates a more structured progression for bank employees, with two-thirds receiving at least one salary step annually. Accountants authorized as *statsautorisert regnskapsfører* earn approximately **15–20%** more than general bookkeepers, and Big 4 audit partners far exceed these averages.

---

## Legal and professional professions

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 23 | **Lawyer** (advokat) | EMPLOYEESALARY | 26 | 67 | concave_sustained | 26→58,000 · 28→65,000 · 30→73,000 · 33→85,000 · 36→96,000 · 40→110,000 · 45→125,000 · 50→135,000 · 55→142,000 · 60→145,000 · 65→145,000 |
| 24 | **Architect** (arkitekt) | EMPLOYEESALARY | 26 | 67 | concave_sustained | 26→40,000 · 28→44,000 · 30→50,000 · 33→58,000 · 36→65,000 · 40→72,000 · 45→80,000 · 50→87,000 · 55→92,000 · 60→95,000 · 65→96,000 |

The legal profession exhibits Norway's widest intra-profession salary spread. The Advokatforeningen 2024 survey reports average employed lawyer salary at **NOK 1,347,000/year** (112,000/month) and advokatfullmektiger (junior associates) at 788,000/year (66,000/month). Public sector lawyers (statsforvalter, NAV, kommuneadvokat) earn 700,000–900,000/year — roughly 40% less than private sector peers at equivalent seniority. The figures above represent a private-sector-weighted blend. Partners and firm owners are excluded from salary statistics and can earn 2–5+ million NOK/year. Architects start notably lower than other 5-year master's professions: SSB reports an average of **63,000/month** across all experience levels.

---

## Trades and construction professions

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 25 | **Electrician** (elektriker) | EMPLOYEESALARY | 20 | 64 | logarithmic_saturation | 20→39,500 · 23→43,000 · 25→46,000 · 28→49,500 · 30→51,000 · 35→54,000 · 40→56,000 · 45→57,500 · 50→58,500 · 55→59,000 · 60→58,500 · 64→58,000 |
| 26 | **Plumber** (rørlegger) | EMPLOYEESALARY | 20 | 64 | logarithmic_saturation | 20→38,500 · 23→42,000 · 25→45,000 · 28→48,500 · 30→50,000 · 35→53,000 · 40→55,000 · 45→56,500 · 50→57,000 · 55→57,500 · 60→57,000 · 64→56,500 |
| 27 | **Carpenter** (tømrer/snekker) | EMPLOYEESALARY | 20 | 64 | logarithmic_saturation | 20→36,500 · 23→39,500 · 25→41,500 · 28→44,000 · 30→45,500 · 35→47,500 · 40→49,000 · 45→50,000 · 50→50,500 · 55→50,500 · 60→50,000 · 64→49,500 |
| 28 | **Bricklayer** (murer) | EMPLOYEESALARY | 20 | 63 | hump_shaped | 20→35,500 · 23→38,500 · 25→40,500 · 28→43,000 · 30→44,500 · 35→46,500 · 40→47,500 · 45→47,000 · 50→46,000 · 55→45,000 · 60→43,500 |
| 29 | **Painter** (maler) | EMPLOYEESALARY | 20 | 64 | logarithmic_saturation | 20→34,500 · 23→37,500 · 25→39,500 · 28→42,000 · 30→43,500 · 35→46,000 · 40→48,000 · 45→49,000 · 50→49,500 · 55→49,500 · 60→49,000 · 64→48,500 |
| 30 | **HVAC technician** (VVS-montør) | EMPLOYEESALARY | 20 | 64 | logarithmic_saturation | 20→36,500 · 23→40,000 · 25→42,500 · 28→45,500 · 30→47,000 · 35→49,500 · 40→51,500 · 45→52,500 · 50→53,000 · 55→53,500 · 60→53,000 · 64→52,500 |

Norwegian trades workers obtain their **fagbrev** (trade certificate) at age 19–20 after 2 years of upper secondary plus 2 years of apprenticeship. Wages are anchored by the *Fellesoverenskomsten for byggfag* (FOB), with allmenngjort minimums of **NOK 264/hour** for skilled construction workers (June 2025) — translating to ~43,000/month as a hard floor. Electricians and plumbers consistently earn the most among trades at SSB averages of **51,950 and 50,830/month** respectively. Unlike public sector, trades have **no formal seniority ladders** — progression comes through local negotiations, productivity, and akkord (piecework) systems that can boost construction earnings 15–25% above time rates. Physical demands drive earlier effective retirement, with AFP at 62 plus the *Slitertillegget* providing additional support for those leaving at 62–65. Bricklayers face the steepest late-career physical decline.

---

## Industrial professions

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 31 | **Factory worker** (industrioperatør) | EMPLOYEESALARY | 20 | 64 | logarithmic_saturation | 20→35,000 · 23→38,500 · 25→41,000 · 28→44,000 · 30→46,000 · 35→49,000 · 40→51,500 · 45→53,000 · 50→53,500 · 55→54,000 · 60→53,500 · 64→53,000 |
| 32 | **Machine operator** (maskinoperatør) | EMPLOYEESALARY | 20 | 64 | logarithmic_saturation | 20→34,000 · 23→37,500 · 25→40,000 · 28→43,000 · 30→44,500 · 35→47,000 · 40→49,000 · 45→50,500 · 50→51,000 · 55→51,500 · 60→51,000 · 64→50,500 |
| 33 | **Welder** (sveiser) | EMPLOYEESALARY | 20 | 64 | logarithmic_saturation | 20→36,000 · 23→39,500 · 25→42,000 · 28→45,000 · 30→47,000 · 35→50,000 · 40→52,000 · 45→53,500 · 50→54,000 · 55→54,500 · 60→54,000 · 64→53,500 |

Industrial workers are governed by the **Industrioverenskomsten**, which serves as Norway's *frontfag* — the benchmark agreement whose settlement sets the norm for all subsequent wage negotiations economy-wide. The NHO weighted average for industrial workers reached **NOK 50,552/month** in 2024 (~311 NOK/hour). Shift supplements are critical: 2-shift schedules add 17–20% and 3-shift schedules add 25–27% above base pay. Process industry operators (oil refining, chemicals, metals) earn considerably more than food industry workers, creating wide variation within this category.

---

## Logistics and transport professions

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 34 | **Truck driver** (lastebilsjåfør) | EMPLOYEESALARY | 21 | 65 | logarithmic_saturation | 21→36,000 · 24→39,000 · 27→42,000 · 30→44,500 · 33→46,500 · 36→48,000 · 40→49,500 · 45→51,000 · 50→52,000 · 55→52,500 · 60→52,000 · 65→51,500 |
| 35 | **Warehouse worker** (lagermedarbeider) | EMPLOYEESALARY | 19 | 65 | linear | 19→34,000 · 22→37,000 · 25→39,500 · 28→41,500 · 31→43,500 · 35→46,000 · 40→48,500 · 45→50,000 · 50→51,000 · 55→51,500 · 60→51,500 · 65→51,000 |
| 36 | **Train conductor** (konduktør) | EMPLOYEESALARY | 24 | 65 | step_function | 24→38,000 · 26→41,000 · 28→43,500 · 30→46,000 · 33→49,000 · 36→51,500 · 40→54,000 · 45→57,000 · 50→59,000 · 55→60,000 · 60→61,000 · 65→61,500 |
| 37 | **Bus driver** (bussjåfør) | EMPLOYEESALARY | 23 | 64 | step_function | 23→35,000 · 25→36,500 · 28→38,500 · 30→40,000 · 33→41,500 · 36→43,000 · 40→44,500 · 45→46,000 · 50→47,000 · 55→47,500 · 60→48,000 · 64→48,000 |

Train conductors benefit from strong union agreements and shift supplements that push SSB averages to **62,910/month** — though base salaries are considerably lower (~43,000–51,000 grunnlønn range). The discrepancy reflects night, weekend, and holiday premiums built into the rotating roster. Bus drivers follow the *Bussbransjeavtalen* with explicit seniority steps, and the 2025 agreement delivered a notable **9.50 NOK/hour** total increase. Truck drivers gained an allmenngjort minimum of **NOK 229/hour** from June 2025, while warehouse workers follow the HK/Virke Landsoverenskomsten with tariff steps starting at 35,860/month.

---

## Retail and service professions

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 38 | **Retail salesperson** (butikkmedarbeider) | EMPLOYEESALARY | 19 | 67 | linear | 19→31,000 · 22→34,000 · 24→36,500 · 27→38,500 · 30→40,000 · 33→41,000 · 36→41,500 · 40→42,000 · 45→42,500 · 50→43,000 · 55→43,000 · 60→43,000 · 67→43,000 |
| 39 | **Hairdresser** (frisør) | EMPLOYEESALARY | 20 | 65 | linear | 20→29,000 · 23→31,500 · 25→33,000 · 28→35,000 · 30→36,500 · 35→38,500 · 40→40,000 · 45→41,000 · 50→41,500 · 55→41,500 · 60→41,000 · 65→40,500 |
| 40 | **Hotel receptionist** (resepsjonist) | EMPLOYEESALARY | 20 | 67 | linear | 20→33,000 · 22→34,000 · 24→35,500 · 26→37,000 · 28→37,500 · 30→38,000 · 35→39,000 · 40→40,000 · 45→41,000 · 50→41,500 · 55→42,000 · 60→42,000 · 67→42,000 |
| 41 | **Chef / cook** (kokk) | EMPLOYEESALARY | 20 | 64 | step_function | 20→35,000 · 22→36,000 · 24→37,500 · 26→38,500 · 28→39,000 · 30→39,500 · 35→41,000 · 40→43,000 · 45→44,000 · 50→44,500 · 55→44,500 · 60→44,000 |
| 42 | **Waiter** (servitør) | EMPLOYEESALARY | 20 | 67 | linear | 20→33,000 · 22→34,000 · 24→35,500 · 26→37,000 · 28→37,500 · 30→38,000 · 35→39,000 · 40→40,000 · 45→40,500 · 50→41,000 · 55→41,000 · 60→41,000 · 67→41,000 |

Service and hospitality represent Norway's lowest-paid sector despite the country's compressed wage structure. The **Riksavtalen** tariff (Fellesforbundet/NHO Reiseliv) sets minimum progression with explicit steps at 0, 2, 4, 6, 8, and 10 years — after which no further tariff steps exist. With fagbrev: start at **35,703/month** rising to 39,180 at 10 years. The allmenngjort hospitality minimum of ~198 NOK/hour (workers ≥20) translates to ~32,000/month — the lowest sectoral minimum in Norway. Hairdressers are among Norway's lowest-paid professions overall, with SSB averages around **33,000–40,000/month** depending on whether commission (provisjon) is included. Retail follows the Virke Landsoverenskomsten with a long-service guarantee (*Trinn 6*) at **41,623/month** and the NHO Standardoverenskomsten offering somewhat higher floors.

---

## Creative and media professions

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 43 | **Graphic designer** (grafisk designer) | EMPLOYEESALARY | 24 | 67 | concave_sustained | 24→40,000 · 26→42,000 · 28→44,500 · 30→47,000 · 33→50,500 · 36→54,000 · 40→58,000 · 45→62,000 · 50→64,000 · 55→66,000 · 60→67,000 · 65→67,500 |
| 44 | **Journalist** (journalist) | EMPLOYEESALARY | 24 | 67 | step_function | 24→42,000 · 26→44,000 · 28→47,000 · 30→50,500 · 33→55,000 · 36→59,000 · 40→63,000 · 45→66,000 · 50→69,000 · 55→72,000 · 60→74,000 · 65→75,000 |

Journalists benefit from strong collective agreements through Norsk Journalistlag (NJ), with clearly defined minstelønn steps by seniority year. The NJ/MBL 2024 salary survey reports an average of **787,877 NOK/year** (65,657/month) at an average seniority of 21.6 years. The 2025 settlement delivered a **13,500 NOK** general increase plus substantial minstelønn lifts, pushing the starting minimum above 500,000/year. Journalism education years count toward seniority credit. Graphic designers span a wide range — the SSB broader category of "grafiske- og multimediadesignere" averages **61,410/month**, but this is pulled up by UX/UI designers who command premiums; traditional print-focused graphic designers earn less.

---

## Management professions

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 45 | **HR manager** (HR-leder) | EMPLOYEESALARY | 29 | 67 | concave_sustained | 29→45,000 · 32→52,000 · 35→60,000 · 38→67,000 · 41→73,000 · 45→79,000 · 50→85,000 · 55→89,000 · 60→90,000 · 65→90,000 |
| 46 | **Project manager** (prosjektleder) | EMPLOYEESALARY | 29 | 67 | concave_sustained | 29→50,000 · 32→56,000 · 35→63,000 · 38→70,000 · 41→76,000 · 45→82,000 · 50→87,000 · 55→89,000 · 60→90,000 · 65→90,000 |
| 47 | **CEO / company manager** (daglig leder, SME) | EMPLOYEESALARY | 36 | 67 | concave_sustained | 36→58,000 · 38→65,000 · 40→72,000 · 43→80,000 · 46→87,000 · 50→95,000 · 54→102,000 · 58→108,000 · 62→110,000 · 67→110,000 |

CEO compensation in Norway varies enormously by company size. SSB reports an average of **NOK 112,360/month** for administrative directors (code 1120), but this is heavily skewed by listed-company executives. The more representative SSB code 1439 "andre daglige ledere" (other managing directors in service sectors) shows **63,590/month**. The figures above model a typical SME trajectory (10–100 employees) with a median around **85,000/month** at peak. Project managers' pay is highly sector-dependent: oil and gas project managers earn 85,000–105,000/month versus 55,000–70,000 in general industry.

---

## Self-employed professions

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 48 | **Independent consultant** (selvstendig konsulent) | SELFEMPLOYEDINCOME | 33 | 67 | gamma_lognormal | 33→42,000 · 36→58,000 · 39→72,000 · 42→85,000 · 45→95,000 · 48→100,000 · 52→95,000 · 56→85,000 · 60→72,000 · 64→60,000 · 67→50,000 |
| 49 | **Real estate agent** (eiendomsmegler) | EMPLOYEESALARY | 24 | 65 | gamma_lognormal | 24→35,000 · 27→45,000 · 30→58,000 · 33→68,000 · 36→76,000 · 40→83,000 · 44→85,000 · 48→80,000 · 52→72,000 · 56→65,000 · 60→58,000 · 65→50,000 |
| 50 | **Farmer** (bonde/gårdbruker) | SELFEMPLOYEDINCOME | 23 | 70 | linear | 23→18,000 · 26→22,000 · 29→25,000 · 32→27,000 · 35→29,000 · 40→31,000 · 45→32,000 · 50→32,000 · 55→31,000 · 60→29,000 · 65→27,000 · 70→24,000 |

Self-employed income in Norway is reported as *næringsinntekt* (business income) and requires a **15–25% deduction** for pension, insurance, sick-pay reserves, and administrative costs that employees don't bear. IT freelance consultants average ~1,370,000 NOK/year gross per emagine/kode24 data, but general consultants earn considerably less. The gamma/hump-shaped curve reflects the pattern of building a client base, reaching peak billing capacity at ages 42–52, then gradually reducing workload. Real estate agents show similar hump dynamics driven by network effects and commission structures — SSB reports an average of **88,680/month** (2025), but this average is pulled up by top performers in Oslo.

Farming income is strikingly low. SSB 2024 data shows average *jordbruksinntekt* of just **295,700/year** (24,642/month), though total household income averages 829,900/year because **85% of farmers have significant off-farm income**. Full-time dairy and livestock farmers are the exceptions, earning 800,000–860,000/year from farming alone. The figures above model a dedicated mid-scale farmer, recognizing that 47% of all farmers earn under 100,000/year from farming.

---

## Maritime professions — Norway's distinctive sector

| # | Profession | Type | Start | Retire | Curve | Age→NOK/month data points |
|---|-----------|------|-------|--------|-------|--------------------------|
| 51 | **Offshore oil worker / petroleum engineer** | EMPLOYEESALARY | 25 | 64 | concave_sustained | 25→55,000 · 27→60,000 · 30→72,000 · 33→82,000 · 36→90,000 · 40→98,000 · 44→105,000 · 48→110,000 · 52→113,000 · 56→115,000 · 60→115,000 · 64→114,000 |
| 52 | **Merchant marine officer** (sjøoffiser) | EMPLOYEESALARY | 23 | 64 | concave_sustained | 23→35,000 · 25→45,000 · 28→55,000 · 31→63,000 · 34→70,000 · 38→78,000 · 42→85,000 · 46→90,000 · 50→93,000 · 55→95,000 · 60→95,000 · 64→94,000 |
| 53 | **Fisherman** (fisker) | SELFEMPLOYEDINCOME | 19 | 65 | hump_shaped | 19→25,000 · 22→33,000 · 25→40,000 · 28→47,000 · 32→53,000 · 36→58,000 · 40→62,000 · 44→63,000 · 48→60,000 · 52→55,000 · 56→48,000 · 60→42,000 · 65→35,000 |

Norway's petroleum sector commands the country's most significant wage premium. SSB code 2146 (petroleum/geoscience engineers) averages **103,010/month**, while offshore managers (code 1322) reach **133,140/month**. The 2-weeks-on/4-weeks-off rotation schedule includes *sokkelkompensasjon* (~47% premium), night/shift premiums, and offshore allowances all baked into total compensation. The 2024 NOR-oppgjøret delivered a **6.3% general increase** for maritime officers.

Merchant marine officers follow strict seniority-based tariff tables through Norsk Sjøoffisersforbund, with certificate progression (D4→D3→D2→D1) driving major salary steps. SSB reports dekksoffiserer averaging **84,150/month** and maskinister **85,310/month**. The 1:1 rotation (equal time on/off) effectively doubles the hourly rate compared to shore-based equivalents.

Fishermen's income is fundamentally different — based on the *lott* system (share of catch proceeds after expenses). The SSB average of **49,760/month** (2025) masks extreme variation: coastal small-boat fishermen may earn 300,000–400,000/year while skippers of large pelagic vessels (*ringnotsnurpere*) exceed 1,000,000+/year. Income is highly seasonal and fluctuates with fish prices and quota access.

---

## How Norway differs from Belgium in curve shape and wage dynamics

Norway's income curves differ from Belgium's in several structural ways that matter for simulation fidelity. First, Norway's wage floor is **substantially higher in absolute terms** — the lowest-paid full-time profession (hairdresser at ~33,000 NOK/month ≈ €2,850) exceeds Belgium's guaranteed average minimum monthly income (GGMMI of €2,070 gross). However, Norway's top earners stretch further above the median: **petroleum engineers at 115,000 NOK** and financial analysts at 125,000 NOK create wider absolute spreads than Belgium's more tightly bounded upper range.

Second, Norwegian public sector curves are more genuinely step-shaped than Belgium's. The KS ansiennitetsstige has explicit jumps at defined year marks with flat periods between them, and then a hard ceiling at 16 years — beyond which progression stops unless locally negotiated. Belgian barema scales are more granular with annual increments. This means Norwegian public sector curves should use a true **step_function** with 7 defined steps, while Belgian curves may approximate better as smoother logarithmic functions.

Third, Norway's private sector tech and engineering curves are **steeper and higher-ceiling** than Belgium's, reflecting the oil sector's gravitational pull on technical salaries. A Norwegian software developer at mid-career earns **NOK 94,000** (~€8,100/month gross), compared to Belgian equivalents earning approximately €4,500–5,500. Even Norway's lowest-paid trades workers earn more than Belgium's median.

Fourth, self-employed income curves in Norway show more pronounced hump shapes for consultants and real estate agents, partly because Norway's flat corporate and personal tax structure (22% corporate, marginal personal rates peaking at ~47%) creates stronger incentives for peak earning years followed by gradual wind-down. Farmers in both countries earn below national averages, but Norwegian farmers' low farming income is offset more by generous agricultural subsidies (*jordbruksavtalen*) and side employment.

---

## Quick-reference calibration table

| Parameter | Value |
|-----------|-------|
| National average gross monthly (2024) | **59,370 NOK** |
| National median gross monthly (2024) | **53,490 NOK** |
| National average gross monthly (2025 est.) | **~62,000 NOK** |
| AFP eligibility age | **62** |
| Full pension age (alderspensjon) | **67** |
| Special retirement age (police/fire/military) | **60** |
| Effective average retirement age | **65.8** |
| Grunnbeløpet (G, 2025) | **130,160 NOK** |
| Max pensionable income | **7.1G = ~924,000 NOK/yr** |
| 90:10 earnings ratio | **~3.5** |
| Gini (pre-tax earnings, workers 25-60) | **~0.23** |
| Highest-paid profession avg (ship/trade brokers) | **155,120 NOK/mo** |
| Lowest-paid profession avg (hairdresser/retail) | **~33,000 NOK/mo** |
| Annual wage growth norm (2024-2025) | **4.5–5.3%** |

All 53 profession entries use the schema: employment_type (EMPLOYEESALARY / CIVILSERVANT / SELFEMPLOYEDINCOME), start_age, retirement_age, curve_type (logarithmic_saturation / step_function / concave_sustained / gamma_lognormal / hump_shaped / linear), and an array of {age, gross_monthly_nok} data points suitable for piecewise-linear interpolation. Figures represent 2024/2025 wage levels triangulated from SSB official statistics, KS/state tariff agreements, union salary surveys (Tekna, NITO, NJ, Finansforbundet, Industri Energi, Fellesforbundet), and supplementary sources. Where ranges existed, midpoints weighted toward SSB averages were selected to maintain internal calibration against the national average.