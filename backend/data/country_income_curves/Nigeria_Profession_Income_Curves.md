# Empirical Dataset of ~50 Nigerian Professions for the Intertemporal Capital Model (ICM)

**Reference year for all figures: 2025–2026, current nominal Nigerian Naira (NGN), gross monthly income (before PAYE).** Public-sector figures reflect the salary structures as adjusted after the July 2024 ₦70,000 minimum-wage review; private/informal figures reflect 2025–2026 market data.

## TL;DR
- This dataset covers 56 Nigerian professions across 12 sectors, each classified as CIVILSERVANT, EMPLOYEESALARY, or SELFEMPLOYEDINCOME, with start/retirement ages, an income-curve archetype, and gross monthly NGN income at 5-year age anchors; public-sector pay follows rigid grade-and-step structures (CONPSS, CONMESS, CONHESS, CONUASS, CONPASS, police/military scales), while the informal sector — which employs 80.4% of Nigeria's workforce per the World Bank — is dominated by volatile, hump-shaped self-employment income.
- Six mathematical archetypes are used: step-function (civil service/military/police/teachers), logarithmic saturation (skilled salaried trades), concave sustained growth (white-collar professionals), gamma/log-normal (self-employed professionals), hump-shaped (physical-labour trades), and near-linear (low-wage flat roles).
- Confidence is HIGH for public-sector roles (official NSIWC structures) and formal banking/telecom/oil; MODERATE for aggregator-based white-collar roles; and LOW (±30–50% variance) for informal trades, transport, farming, and trading, where income is undeclared and triangulated from Punch, Guardian Nigeria, Moniepoint/Jobberman reports, and salary aggregators.

## Key Findings

### Structural parameters for Nigeria
- **National minimum wage:** ₦70,000/month. President Bola Tinubu signed the National Minimum Wage (Amendment) Act 2024 on 29 July 2024, raising the wage from ₦30,000 to ₦70,000, effective 1 May 2024, with the review cycle shortened from five to three years (next due 2027).
- **Statutory retirement ages:** Core civil service — 60 years of age OR 35 years of service, whichever comes first (Public Service Rules 2008). Teachers — 65 years / 40 years of service (2022 Act). University lecturers/professors — 70 years. Judges — 65 (lower courts) to 70 (appellate/Supreme Court). Health workers — 65, consultants 70 (2021). Informal/self-employed workers typically work far longer (effective retirement 65–75+).
- **PAYE/tax context:** The Nigeria Tax Act 2025 (signed June 2025, effective 1 January 2026) sets progressive personal income tax from 0% to 25%; annual income up to ₦800,000 is fully exempt, the Consolidated Relief Allowance is abolished and replaced by a Rent Relief (20% of rent, capped ₦500,000/yr), and minimum-wage earners (₦70,000/month) are exempt from PAYE. The gross figures below are the standard model input (before PAYE).
- **Informal economy:** 80.4% of Nigeria's employment is informal per the World Bank's *Long Shadow of Informality* report. The NESG report *From Hustle to Decent Work* states 93% of workers are in informal employment (NBS, 2024) — with 18+ states exceeding 94% and Kebbi reaching 98%; the 80% vs 93% range reflects differing definitions (employment vs. all workers). Per Moniepoint's Informal Economy Report 2024 (launched in Abuja July 2024 with SMEDAN, based on 2 million+ businesses): 79.4% of businesses make about ₦250,000 in monthly profits, ~90% make less than ₦500,000 profit monthly, only 1.3% of small businesses earn more than ₦2.5m monthly in profits, while 72.3% have monthly revenue over ₦1m.
- **Allowance conventions:** Public-sector base pay is supplemented by housing, transport, hazard, call-duty and "peculiar" allowances (often 40–50% of basic). Formal private firms (banks, telecoms, oil) commonly pay a 13th-month salary and performance bonuses. CONUASS academics receive Earned Academic Allowances (EAA).
- **Inflation context:** Headline inflation peaked at 34.80% in December 2024 per the NBS (food inflation 39.84% y/y), having risen from 29.90% in January 2024, then eased to 15.06% by February 2026 following CPI rebasing. All figures here are nominal.

### Income-curve archetypes (mathematical forms)
1. **Step-function** (seniority grade/step): I(age) = B₀ + Σ Δₖ·𝟙(age ≥ tₖ) — discrete jumps at promotion/step years. Applies to CIVILSERVANT roles, military, police, teachers.
2. **Logarithmic saturation:** I(age) = a + b·ln(age − age_start + 1) — steep early growth, plateau. Skilled salaried trades and many salaried roles.
3. **Concave sustained growth:** I(age) = I_max·(1 − e^(−k(age−age_start))) — white-collar professionals rising throughout career.
4. **Gamma / log-normal:** I(age) = A·(age−age_start)^k·e^(−λ(age−age_start)) — self-employed professionals; slow build, mid-to-late peak, slight decline.
5. **Hump-shaped (quadratic):** I(age) = a + b·age − c·age² — physical-labour trades/informal; peak in 40s then decline.
6. **Near-linear:** I(age) = a + b·(age−age_start) — flat-trajectory low-wage roles.

## Details — Profession entries grouped by sector

Income tables give gross monthly NGN at age anchors. "Conf." = confidence level.

### HEALTHCARE
**1. Doctor (public, CONMESS)** — CIVILSERVANT — start 26, retire 65 (consultants 70) — Gamma/step hybrid — Conf. HIGH (NSIWC CONMESS).
House Officer (CONMESS 1) ~₦263,000; Medical Officer (CONMESS 2) ~₦380,000; Senior Registrar (CONMESS 3) ~₦475,000; Consultant (CONMESS 4–6) ₦562,000–₦1,230,000. Anchors: 26: ₦263k; 30: ₦400k; 35: ₦500k; 40: ₦650k; 45: ₦850k; 50: ₦1.05m; 55: ₦1.15m; 60: ₦1.2m; 65: ₦1.23m. (Source: revised CONMESS 2026 per ClinikEHR; NSIWC.)
**2. Doctor (private practice / own clinic)** — SELFEMPLOYEDINCOME — start 30, retire 70 — Gamma/log-normal — Conf. MODERATE.
Private/locum income ₦1.5m–₦5m+/month for established consultants. Anchors: 30: ₦400k; 35: ₦800k; 40: ₦1.5m; 45: ₦2.5m; 50: ₦3.5m; 55: ₦4m; 60: ₦3.8m; 65: ₦3.2m; 70: ₦2.5m.
**3. Nurse / Registered Nurse (public, CONHESS)** — CIVILSERVANT — start 23, retire 65 — Step-function — Conf. MODERATE-HIGH (NSIWC CONHESS, secondary).
Entry CONHESS 7 basic ~₦80,000–₦100,000 (take-home with allowances ₦150k–₦220k); senior/Chief Nursing Officer CONHESS 13–14 ₦340k–₦500k. Anchors (take-home incl. allowances): 23: ₦170k; 30: ₦230k; 35: ₦280k; 40: ₦330k; 45: ₦380k; 50: ₦430k; 55: ₦470k; 60: ₦490k; 65: ₦500k.
**4. Midwife (public, CONHESS)** — CIVILSERVANT — start 23, retire 65 — Step-function — Conf. MODERATE. Same CONHESS scale as RN; anchors as nurse.
**5. Pharmacist (public/private)** — EMPLOYEESALARY/CIVILSERVANT — start 24, retire 65 — Concave/log — Conf. MODERATE.
Entry ₦100k–₦150k (public) / ₦200k–₦300k (private); mid ₦180k–₦300k; senior ₦329k–₦720k. Anchors: 24: ₦150k; 30: ₦230k; 35: ₦300k; 40: ₦380k; 45: ₦450k; 50: ₦520k; 55: ₦580k; 60: ₦620k; 65: ₦650k.
**6. Lab Technician / Medical Laboratory Scientist (CONHESS)** — CIVILSERVANT — start 24, retire 65 — Step-function — Conf. MODERATE.
Entry CONHESS 7 ₦130k–₦200k (take-home); senior/chief ₦228k–₦363k; private/oil&gas higher. Anchors: 24: ₦160k; 30: ₦210k; 35: ₦250k; 40: ₦300k; 45: ₦330k; 50: ₦350k; 55: ₦360k; 60: ₦363k.
**7. Dentist (public, CONMESS)** — CIVILSERVANT — start 26, retire 65 — Gamma/step — Conf. MODERATE. Same CONMESS scale as doctors; anchors as doctor (public).

### EDUCATION
**8. Primary/Secondary School Teacher (public)** — CIVILSERVANT — start 23, retire 65 (40 yrs service) — Step-function — Conf. MODERATE.
Entry GL07-08 ~₦80,000–₦120,000; mid ₦150k–₦250k; senior principal ₦300k–₦400k. Anchors: 23: ₦90k; 30: ₦140k; 35: ₦180k; 40: ₦230k; 45: ₦280k; 50: ₦330k; 55: ₦370k; 60: ₦400k; 65: ₦420k.
**9. University Lecturer (CONUASS)** — CIVILSERVANT — start 28, retire 70 — Step-function — Conf. HIGH (CONUASS, Univ. of Ibadan).
Graduate Assistant ~₦120k basic (₦250k take-home); Lecturer II/I; Senior Lecturer; Professor basic ₦500k–₦600k (CONUASS II Professor band ₦4.58m–₦5.49m/yr). Anchors (take-home incl. allowances): 28: ₦250k; 35: ₦400k; 40: ₦550k; 45: ₦700k; 50: ₦850k; 55: ₦1.0m; 60: ₦1.1m; 65: ₦1.2m; 70: ₦1.25m.
**10. Private Tutor / Lesson Teacher** — SELFEMPLOYEDINCOME — start 22, retire 65 — Hump-shaped — Conf. LOW.
Anchors: 22: ₦60k; 30: ₦120k; 40: ₦200k; 50: ₦220k; 60: ₦180k.

### PUBLIC SECTOR / SECURITY
**11. Civil Servant (general, CONPSS)** — CIVILSERVANT — start 25, retire 60 (35 yrs) — Step-function — Conf. HIGH (NSIWC CONPSS).
GL07 entry (graduate) ~₦80,000–₦108,000/month basic (₦1.28m–₦1.65m/yr); GL08 ₦123k–₦160k; GL10 ₦150k–₦196k; GL15 management ₦251k–₦320k/month basic. Anchors: 25: ₦90k; 30: ₦130k; 35: ₦170k; 40: ₦210k; 45: ₦250k; 50: ₦290k; 55: ₦320k; 60: ₦340k.
**12. Police Officer (NPF)** — CIVILSERVANT — start 22, retire 60 (35 yrs) — Step-function — Conf. MODERATE.
Constable ~₦43,000–₦90,000 basic (recruits raised toward ₦70k floor); Inspector ~₦87k; ASP ₦120k–₦150k; senior officers ₦300k–₦900k+. Anchors: 22: ₦75k; 30: ₦110k; 35: ₦140k; 40: ₦180k; 45: ₦230k; 50: ₦300k; 55: ₦400k; 60: ₦500k.
**13. Soldier / Army Officer** — CIVILSERVANT — start 20, retire 60 (rank-dependent) — Step-function — Conf. MODERATE.
Non-commissioned ₦58k–₦90k; commissioned officers ₦120k–₦1.5m by rank. Anchors (officer track): 22: ₦120k; 30: ₦200k; 35: ₦300k; 40: ₦450k; 45: ₦650k; 50: ₦900k; 55: ₦1.2m; 60: ₦1.4m.
**14. Customs Officer (NCS, CONPASS)** — CIVILSERVANT — start 23, retire 60 — Step-function — Conf. MODERATE.
SSCE entry Customs Assistant ~₦30k–₦38k; ND/NCE ₦45k–₦70k; graduate ASC II ₦75k–₦95k (basic); allowances can nearly double take-home. Anchors: 23: ₦90k; 30: ₦130k; 35: ₦170k; 40: ₦220k; 45: ₦280k; 50: ₦350k; 55: ₦430k; 60: ₦500k.
**15. Tax Officer (FIRS/State IRS)** — CIVILSERVANT/EMPLOYEESALARY — start 24, retire 60 — Step-function — Conf. LOW-MODERATE. FIRS pays above standard CONPSS. Anchors: 24: ₦150k; 30: ₦250k; 35: ₦350k; 40: ₦450k; 45: ₦550k; 50: ₦650k; 55: ₦750k; 60: ₦850k.
**16. Security Guard** — EMPLOYEESALARY — start 25, retire 60 — Near-linear/flat — Conf. MODERATE. ₦40k–₦100k/month. Anchors: 25: ₦60k; 30: ₦70k; 35: ₦80k; 40: ₦85k; 45: ₦90k; 50: ₦95k; 55: ₦100k; 60: ₦100k.

### ENGINEERING & TECH
**17. Software Developer** — EMPLOYEESALARY — start 23, retire 60 — Concave sustained growth — Conf. MODERATE-HIGH.
Entry ₦150k–₦400k; junior ₦300k–₦500k; mid ₦500k–₦800k; senior ₦800k–₦3m+; remote (USD) ₦1m–₦5m+. Anchors: 23: ₦250k; 30: ₦600k; 35: ₦900k; 40: ₦1.3m; 45: ₦1.6m; 50: ₦1.8m; 55: ₦1.9m; 60: ₦2.0m.
**18. Data Analyst** — EMPLOYEESALARY — start 23, retire 60 — Concave — Conf. MODERATE. Anchors: 23: ₦200k; 30: ₦450k; 35: ₦650k; 40: ₦850k; 45: ₦1.0m; 50: ₦1.1m; 55: ₦1.2m; 60: ₦1.25m.
**19. Oil & Gas / Petroleum Engineer (IOC)** — EMPLOYEESALARY — start 24, retire 60 — Concave/log — Conf. HIGH.
IOC base ₦700k–₦2.5m+; NNPC ₦300k–₦700k; offshore ₦900k–₦3m. Anchors (IOC track): 24: ₦700k; 30: ₦1.2m; 35: ₦1.8m; 40: ₦2.5m; 45: ₦3.2m; 50: ₦3.8m; 55: ₦4.2m; 60: ₦4.5m.
**20. Telecom Engineer (MTN/Airtel/Glo)** — EMPLOYEESALARY — start 23, retire 60 — Concave/log — Conf. MODERATE-HIGH.
Entry/graduate trainee ₦120k–₦220k; specialist ₦390k; manager ₦775k; network architect ₦1.2m–₦2m. Over 84% of MTN staff earn ₦1m+/month. Anchors: 23: ₦200k; 30: ₦500k; 35: ₦775k; 40: ₦1.0m; 45: ₦1.3m; 50: ₦1.6m; 55: ₦1.8m; 60: ₦2.0m.
**21. Civil Engineer** — EMPLOYEESALARY/SELFEMPLOYEDINCOME — start 24, retire 60 — Concave — Conf. MODERATE.
Entry ₦100k–₦250k; mid ₦150k–₦350k; senior ₦700k–₦1.5m. Anchors: 24: ₦150k; 30: ₦300k; 35: ₦450k; 40: ₦650k; 45: ₦850k; 50: ₦1.1m; 55: ₦1.3m; 60: ₦1.4m.
**22. Mechanical / Electrical Engineer** — EMPLOYEESALARY — start 24, retire 60 — Concave — Conf. LOW-MODERATE. Anchors as civil engineer.

### FINANCE
**23. Bank Officer / Banking Officer** — EMPLOYEESALARY — start 23, retire 60 — Concave sustained growth — Conf. HIGH.
Graduate trainee ₦120k–₦250k; entry ₦209k (GTBank); assistant banking officer ₦250k–₦720k; banking officer ₦350k; senior banking officer ₦500k; assistant manager ₦650k; senior management ₦900k+. Anchors: 23: ₦220k; 30: ₦450k; 35: ₦650k; 40: ₦900k; 45: ₦1.2m; 50: ₦1.5m; 55: ₦1.8m; 60: ₦2.0m.
**24. Bank Teller** — EMPLOYEESALARY — start 23, retire 60 — Log saturation — Conf. MODERATE. Contract/entry ₦70k–₦150k. Anchors: 23: ₦100k; 30: ₦180k; 35: ₦230k; 40: ₦270k; 45: ₦300k; 50: ₦320k; 55: ₦340k; 60: ₦350k.
**25. Accountant** — EMPLOYEESALARY — start 24, retire 60 — Concave — Conf. MODERATE-HIGH.
Entry ₦101k–₦170k; mid ₦200k–₦400k; senior/chartered ICAN ₦500k–₦1m+. Anchors: 24: ₦140k; 30: ₦280k; 35: ₦400k; 40: ₦550k; 45: ₦700k; 50: ₦850k; 55: ₦950k; 60: ₦1.0m.
**26. Insurance Agent** — SELFEMPLOYEDINCOME/EMPLOYEESALARY — start 25, retire 60 — Hump/concave — Conf. LOW. Commission-driven. Anchors: 25: ₦120k; 30: ₦200k; 35: ₦300k; 40: ₦400k; 45: ₦450k; 50: ₦450k; 55: ₦420k; 60: ₦400k.
**27. Marketing Executive** — EMPLOYEESALARY — start 23, retire 60 — Concave — Conf. LOW-MODERATE. Anchors: 23: ₦150k; 30: ₦300k; 35: ₦450k; 40: ₦600k; 45: ₦750k; 50: ₦850k; 55: ₦900k; 60: ₦950k.
**28. Human Resources Officer** — EMPLOYEESALARY — start 24, retire 60 — Concave — Conf. LOW-MODERATE. Anchors: 24: ₦150k; 30: ₦300k; 35: ₦450k; 40: ₦600k; 45: ₦750k; 50: ₦850k; 55: ₦920k; 60: ₦950k.

### LEGAL
**29. Lawyer (private practice / firm associate)** — SELFEMPLOYEDINCOME/EMPLOYEESALARY — start 26, retire 65 — Gamma/log-normal — Conf. MODERATE.
NYSC/intern ₦33k–₦50k; junior associate ₦50k–₦120k; mid (3-5 yrs) ₦200k–₦500k; senior/partner ₦500k–₦1m+; SAN much higher. Anchors: 26: ₦80k; 30: ₦250k; 35: ₦500k; 40: ₦800k; 45: ₦1.2m; 50: ₦1.5m; 55: ₦1.7m; 60: ₦1.8m; 65: ₦1.7m.
**30. Magistrate / Judge** — CIVILSERVANT — start 35, retire 65–70 — Step-function — Conf. LOW-MODERATE. Anchors: 35: ₦400k; 40: ₦600k; 45: ₦800k; 50: ₦1.0m; 55: ₦1.2m; 60: ₦1.4m; 65: ₦1.5m; 70: ₦1.6m.

### CONSTRUCTION & TRADES
**31. Bricklayer / Mason** — SELFEMPLOYEDINCOME — start 18, retire 60 — Hump-shaped — Conf. LOW-MODERATE.
Skilled ~₦5,000/day (Punch 2024), ₦120k–₦262k/month range. Anchors: 18: ₦70k; 25: ₦130k; 30: ₦160k; 35: ₦180k; 40: ₦190k; 45: ₦180k; 50: ₦160k; 55: ₦130k; 60: ₦100k.
**32. Carpenter** — SELFEMPLOYEDINCOME — start 18, retire 60 — Hump-shaped — Conf. LOW. ~₦5,000/day skilled. Anchors as bricklayer.
**33. Welder** — SELFEMPLOYEDINCOME/EMPLOYEESALARY — start 18, retire 60 — Hump-shaped — Conf. LOW. ~₦63k–₦123k/month (WorldSalaries). Anchors: 18: ₦60k; 25: ₦100k; 30: ₦120k; 35: ₦140k; 40: ₦150k; 45: ₦140k; 50: ₦120k; 55: ₦100k; 60: ₦85k.
**34. Electrician** — SELFEMPLOYEDINCOME — start 20, retire 60 — Hump/log — Conf. LOW-MODERATE. ~₦100k–₦155k/month; ~₦5,000/day skilled. Anchors: 20: ₦80k; 25: ₦120k; 30: ₦150k; 35: ₦170k; 40: ₦180k; 45: ₦175k; 50: ₦160k; 55: ₦140k; 60: ₦120k.
**35. Plumber** — SELFEMPLOYEDINCOME — start 20, retire 60 — Hump/log — Conf. LOW. Comparable to electrician. Anchors as electrician.
**36. Construction Worker (labourer)** — EMPLOYEESALARY/SELFEMPLOYEDINCOME — start 18, retire 55 — Hump-shaped — Conf. LOW. Unskilled ~₦2,000/day, ₦50k–₦60k/month. Anchors: 18: ₦50k; 25: ₦70k; 30: ₦80k; 35: ₦85k; 40: ₦80k; 45: ₦75k; 50: ₦65k; 55: ₦55k.
**37. Architect** — EMPLOYEESALARY/SELFEMPLOYEDINCOME — start 25, retire 65 — Concave/gamma — Conf. MODERATE.
Entry ₦80k–₦200k; mid (ARCON) ₦250k–₦600k; senior/principal ₦700k–₦1.2m+. (Young Architects Forum 2025 survey: among 0–2 yr MSc holders, 37% earn under ₦100k/month, 38% earn ₦150k–₦200k.) Anchors: 25: ₦150k; 30: ₦350k; 35: ₦550k; 40: ₦750k; 45: ₦950k; 50: ₦1.1m; 55: ₦1.2m; 60: ₦1.25m; 65: ₦1.2m.

### MANUFACTURING
**38. Factory Worker** — EMPLOYEESALARY — start 20, retire 60 — Near-linear — Conf. LOW. ₦70k–₦150k. Anchors: 20: ₦70k; 30: ₦100k; 40: ₦130k; 50: ₦150k; 60: ₦160k.
**39. Factory Supervisor / Production Officer** — EMPLOYEESALARY — start 25, retire 60 — Log saturation — Conf. LOW. Anchors: 25: ₦150k; 30: ₦250k; 35: ₦350k; 40: ₦430k; 45: ₦480k; 50: ₦520k; 55: ₦540k; 60: ₦550k.

### TRANSPORT
**40. Commercial Driver (bus/taxi)** — SELFEMPLOYEDINCOME — start 22, retire 65 — Hump-shaped — Conf. LOW. Anchors: 22: ₦90k; 30: ₦150k; 35: ₦180k; 40: ₦190k; 45: ₦180k; 50: ₦160k; 55: ₦140k; 60: ₦120k; 65: ₦90k.
**41. Keke (Tricycle) / Okada Rider** — SELFEMPLOYEDINCOME — start 18, retire 60 — Hump-shaped — Conf. LOW-MODERATE. ₦8,000–₦15,000/day gross; ~₦100k–₦350k/month profit by city. Anchors: 18: ₦120k; 25: ₦180k; 30: ₦220k; 35: ₦230k; 40: ₦220k; 45: ₦200k; 50: ₦170k; 55: ₦140k; 60: ₦110k.
**42. Truck / Haulage Driver** — EMPLOYEESALARY/SELFEMPLOYEDINCOME — start 25, retire 60 — Hump — Conf. LOW. Anchors: 25: ₦120k; 30: ₦180k; 35: ₦220k; 40: ₦250k; 45: ₦240k; 50: ₦220k; 55: ₦190k; 60: ₦160k.

### INFORMAL / RETAIL
**43. Market Trader** — SELFEMPLOYEDINCOME — start 20, retire 70 — Hump-shaped — Conf. LOW. Most informal businesses make ~₦250k/month profit individually (Moniepoint 2024). Anchors: 20: ₦80k; 25: ₦150k; 30: ₦200k; 35: ₦230k; 40: ₦250k; 45: ₦240k; 50: ₦220k; 55: ₦190k; 60: ₦160k; 65: ₦130k.
**44. Shop Attendant / Retail Salesperson** — EMPLOYEESALARY — start 19, retire 60 — Near-linear/flat — Conf. LOW. ₦40k–₦100k. Anchors: 19: ₦55k; 25: ₦70k; 30: ₦85k; 35: ₦95k; 40: ₦100k; 50: ₦110k; 60: ₦110k.
**45. Tailor / Seamstress** — SELFEMPLOYEDINCOME — start 20, retire 65 — Hump-shaped — Conf. LOW. ₦80k–₦500k/month for established; among lowest-paid per Paylab. Anchors: 20: ₦70k; 25: ₦120k; 30: ₦160k; 35: ₦190k; 40: ₦200k; 45: ₦190k; 50: ₦170k; 55: ₦150k; 60: ₦130k; 65: ₦110k.
**46. Hairdresser** — SELFEMPLOYEDINCOME — start 19, retire 60 — Hump-shaped — Conf. LOW. Salon gross ₦300k–₦1m+/month before costs. Anchors: 19: ₦80k; 25: ₦150k; 30: ₦200k; 35: ₦230k; 40: ₦240k; 45: ₦230k; 50: ₦200k; 55: ₦170k; 60: ₦140k.
**47. Barber** — SELFEMPLOYEDINCOME — start 18, retire 60 — Hump-shaped — Conf. LOW. ₦120k–₦250k/month busy. Anchors: 18: ₦90k; 25: ₦160k; 30: ₦200k; 35: ₦220k; 40: ₦220k; 45: ₦200k; 50: ₦180k; 55: ₦150k; 60: ₦130k.
**48. Auto Mechanic** — SELFEMPLOYEDINCOME — start 18, retire 60 — Hump-shaped — Conf. LOW. ₦45k–₦200k/month. Anchors: 18: ₦60k; 25: ₦120k; 30: ₦160k; 35: ₦190k; 40: ₦200k; 45: ₦190k; 50: ₦170k; 55: ₦140k; 60: ₦120k.
**49. POS Agent / Mobile Money Operator** — SELFEMPLOYEDINCOME — start 20, retire 60 — Hump — Conf. LOW. (Over 1.3 million registered POS agents in Nigeria.) Anchors: 20: ₦80k; 25: ₦130k; 30: ₦160k; 35: ₦170k; 40: ₦170k; 45: ₦160k; 50: ₦140k; 55: ₦120k; 60: ₦100k.

### AGRICULTURE
**50. Farmer (smallholder)** — SELFEMPLOYEDINCOME — start 20, retire 70 — Hump-shaped — Conf. LOW. Agriculture sector pay ₦140k–₦348k/month gross (Paylab, includes commercial farm employees); smallholder net far lower and seasonal. Anchors: 20: ₦70k; 25: ₦110k; 30: ₦140k; 35: ₦160k; 40: ₦170k; 45: ₦165k; 50: ₦150k; 55: ₦130k; 60: ₦110k; 65: ₦90k; 70: ₦70k.
**51. Fisherman** — SELFEMPLOYEDINCOME — start 18, retire 65 — Hump-shaped — Conf. LOW. Anchors: 18: ₦70k; 25: ₦120k; 30: ₦150k; 35: ₦165k; 40: ₦170k; 45: ₦160k; 50: ₦145k; 55: ₦125k; 60: ₦105k; 65: ₦85k.
**52. Chef / Cook** — EMPLOYEESALARY/SELFEMPLOYEDINCOME — start 20, retire 60 — Log/hump — Conf. LOW. Hotel chefs ₦100k–₦400k. Anchors: 20: ₦90k; 25: ₦150k; 30: ₦220k; 35: ₦280k; 40: ₦330k; 45: ₦360k; 50: ₦370k; 55: ₦370k; 60: ₦360k.

### PROFESSIONAL SERVICES / OTHER
**53. Journalist** — EMPLOYEESALARY — start 23, retire 60 — Log saturation — Conf. LOW. ₦80k–₦400k. Anchors: 23: ₦100k; 30: ₦200k; 35: ₦280k; 40: ₦330k; 45: ₦370k; 50: ₦400k; 55: ₦420k; 60: ₦430k.
**54. Pilot (commercial airline)** — EMPLOYEESALARY — start 25, retire 60 — Step/concave — Conf. MODERATE.
First Officer ₦500k–₦1.2m; domestic Captain ₦1.5m–₦3m; international Captain ₦3m–₦5m+. Anchors: 25: ₦700k; 30: ₦1.2m; 35: ₦2.0m; 40: ₦3.0m; 45: ₦3.8m; 50: ₦4.3m; 55: ₦4.6m; 60: ₦4.8m.
**55. Flight Attendant / Air Hostess** — EMPLOYEESALARY — start 22, retire 55 — Log saturation — Conf. LOW-MODERATE. ₦100k–₦300k/month. Anchors: 22: ₦120k; 30: ₦200k; 35: ₦250k; 40: ₦280k; 45: ₦300k; 50: ₦310k; 55: ₦320k.
**56. Real Estate Agent** — SELFEMPLOYEDINCOME — start 25, retire 65 — Gamma/hump — Conf. LOW. Commission-driven, volatile. Anchors: 25: ₦120k; 30: ₦250k; 35: ₦400k; 40: ₦550k; 45: ₦650k; 50: ₦650k; 55: ₦600k; 60: ₦520k; 65: ₦450k.

## Recommendations
1. **Build the JSON in staged tiers by confidence.** Populate Tier 1 (HIGH confidence: CONPSS, CONMESS, CONHESS, CONUASS civil servants; banking; oil & gas; telecom) first with the official salary-structure anchors; these can be fitted directly to step-functions and concave curves. Tier 2 (MODERATE: professional aggregator roles) and Tier 3 (LOW: informal/self-employed) should carry explicit ±30–50% variance bands.
2. **Use the archetype as the curve-fitting prior.** Fit step-functions to grade/step tables (civil service, military, police, teachers); concave-saturation to white-collar salaried; gamma/log-normal to self-employed professionals (doctors, lawyers, real estate); hump-shaped quadratics to physical trades and informal workers; near-linear to low-wage flat roles.
3. **Encode the correct retirement age per profession type** rather than a single national value: 60/35yrs (civil service, police, customs, military), 65/40yrs (teachers), 70 (lecturers, judges, medical consultants), and 65–75+ effective for informal/self-employed.
4. **Apply PAYE downstream, not in the gross curve.** Store gross monthly NGN; apply the Nigeria Tax Act 2025 progressive bands (0% up to ₦800k/yr; up to 25%) at the simulation layer, exempting minimum-wage earners.
5. **Re-baseline annually for inflation.** Given headline inflation that peaked at 34.80% (Dec 2024) before easing to ~15% by early 2026, tag every figure with reference year 2025–2026 and plan a nominal re-baselining when the 2027 minimum-wage review lands.
6. **Thresholds that would change the classification/curve:** if the minimum wage is revised (2027), re-anchor all step-functions; if a profession's informal share or self-employment dominance changes, switch archetype between hump-shaped and concave.

## Caveats
- **Informal-sector figures are estimates, not declared income.** 80.4% of Nigerian employment is informal (World Bank), rising to 93% of all workers per NESG/NBS (2024); income is undeclared, seasonal, and volatile. Trade/transport/farming/trading figures are triangulated from Punch (daily artisan wages ~₦5,000/day), Guardian Nigeria, Moniepoint's 2024 Informal Economy report (79.4% of businesses ~₦250k/month profit; only 1.3% above ₦2.5m), Jobberman, and salary aggregators, and carry ±30–50% variance.
- **Aggregator inconsistency.** Glassdoor's annual NGN figures for several roles (teacher, civil engineer, lab scientist, tailor) appear implausibly low or mis-scaled and were down-weighted; MySalaryScale/PayScale crowd-sourced figures have thin samples.
- **Public-sector naira step values** were largely retrieved from secondary sites citing the NSIWC July-2024 structures rather than directly from nsiwc.gov.ng PDFs; broad bands agree but exact step figures should be verified against NSIWC if precision is critical.
- **Take-home vs basic.** Public-sector "basic" salary excludes allowances that can add 40–50%; some anchors above use take-home (incl. allowances) and are labelled as such — modellers should standardize.
- **Geographic skew.** Lagos, Abuja and Port Harcourt pay materially more than other states; figures lean toward urban/national-average levels.
- **Remote tech earners** (paid in USD) can earn 2–4× local figures, widening the upper tail for software/data roles beyond the anchors shown.