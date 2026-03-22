# Luxembourg Profession Income Data for ICM Lifecycle Model

**Luxembourg's extraordinarily high wage structure, automatic indexation system, and sector-specific collective agreements make it a unique case for income curve modeling.** This report provides gross monthly salary data across 53 professions at 8–10 career stages, drawn from official Luxembourg sources including STATEC's 2022 Structure of Earnings Survey, the civil service point indiciaire system (€24.46/point), CCT collective agreements (FHL, SAS, ABBL-ALEBA, Bâtiment, Bus), and cross-referenced with Hays, Robert Half, and Morgan Philips salary guides for 2024–2026. Data quality varies by sector: civil servant barema and CCT-governed professions carry **high confidence**, while self-employed income estimates (doctors, notaries, lawyers) carry **medium to low confidence** due to inherent variability.

---

## Part I: Luxembourg macro parameters for ICM calibration

### Wage indexation (échelle mobile des salaires)

Luxembourg's automatic wage indexation triggers a **2.5% increase on all salaries, pensions, and social benefits** when the 6-month moving average of the IPCN crosses the threshold. The current index stands at **968.04** (since 1 May 2025). The next trigger point is 992.24, forecast by STATEC for **Q3 2026**. Recent tranches fired in February 2023, April 2023, September 2023, and May 2025. No indexation occurred in 2024.

### Social minimum wage (SSM) — effective 1 May 2025

| Category | Monthly Gross | Hourly |
|----------|-------------|--------|
| Non-qualified (18+) | **€2,703.74** | €15.63 |
| Qualified (18+) | **€3,244.48** | €18.75 |
| Adolescent 17–18 | €2,162.99 | — |
| Adolescent 15–17 | €2,027.80 | — |

### Retirement system

| Parameter | Value |
|-----------|-------|
| Legal retirement age | **65** |
| Early retirement at 57 | 480 months mandatory contributions |
| Early retirement at 60 | 480 months total contributions |
| Effective average retirement age (2024) | **60.2 years** |
| % taking early retirement | **76%** |
| Minimum pension (40 yrs) | €2,244.82/month |
| Maximum pension | €10,392.67/month |

**2026 Reform**: Pension contribution rate rises from 24% to **25.5%** total (8.5% employee + 8.5% employer + 8.5% state). Early retirement at 60 will require progressively longer careers (+1 to +8 months by 2030).

### Employee social security contributions (2025→2026)

| Contribution | Rate 2025 | Rate from Jan 2026 |
|-------------|-----------|-------------------|
| Pension | 8.00% | **8.50%** |
| Health insurance | 3.05% | 3.05% |
| Dependency insurance | 1.40% | 1.40% |
| **Total employee** | **12.45%** | **12.95%** |
| Contribution ceiling | €13,518.70/month (5×SSM) | Adjusted with SSM |

### 13th month salary

Not legally required, but **standard in most collective agreements** (banking, hospitals, insurance, construction, cleaning, security). STATEC estimates non-regular bonuses represent approximately **15% of total annual remuneration**. Nearly all declared-generally-binding CCTs provide year-end bonuses.

### STATEC 2022 Structure of Earnings Survey — key benchmarks

| Metric | Annual Gross | Monthly Equivalent |
|--------|-------------|-------------------|
| Overall mean | €75,919 | €6,327 |
| Overall median | €58,126 | €4,844 |
| P10 | €33,110 | €2,759 |
| P90 | €135,797 | €11,316 |
| Finance & insurance mean | €113,018 | €9,418 |
| Construction mean | €49,587 | €4,132 |
| HORECA mean | €40,461 | €3,372 |

Luxembourg nationals earn on average **€92,093/year** vs cross-border workers at **€65,487** (71% of resident nationals). All profession-level figures below target the overall workforce average (residents + frontaliers combined at P50 where possible).

---

## Part II: Civil service salary system

Luxembourg civil servants use a **point indiciaire** system. Current pensionable point value: **€24.45588/month**. Gross monthly = index points × €24.46. Civil servants receive a **13th month** (December allocation), meal allowances (€204/month net), and automatic biennial step increases.

| Grade Group | Education | Entry Points | Entry Gross |
|-------------|-----------|-------------|-------------|
| A1 | Master's | 340 | €8,315 |
| A2 | Bachelor's | 278 | €6,799 |
| B1 | Secondary diploma | 203 | €4,965 |
| C1 | Lower secondary/DAP | 168 | €4,109 |

---

## Part III: All 53 professions — income curves

### HEALTHCARE SECTOR

**1. Nurse (Infirmier/ère) — Krankenschwester/Krankenpfleger**
- ISCO: 2221 | Type: EMPLOYEESALARY | Start: 22 | Retire: 62 | Curve: concave_growth | Confidence: HIGH
- Source: CCT FHL career CS7, point value ~€23.40; 227→443 points over 37 years

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 5,312 | 5,733 | 6,412 | 7,090 | 7,769 | 8,447 | 9,149 | 9,828 | 10,366 |

Note: Base salary only. Total annual compensation with 13th month + vacation bonus + shift premiums ~1.3× base.

**2. Care Aide (Aide-soignant/e) — Pflegehilfskraft**
- ISCO: 5321 | Type: EMPLOYEESALARY | Start: 19 | Retire: 62 | Curve: near_linear | Confidence: HIGH
- Source: CCT SAS career C3, point value €23.40; 167→355 points over 39 years

| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,908 | 4,610 | 5,195 | 5,780 | 6,365 | 6,950 | 7,535 | 8,073 | 8,307 |

**3. General Practitioner (Médecin généraliste) — Allgemeinmediziner**
- ISCO: 2211 | Type: SELFEMPLOYEDINCOME | Start: 28 | Retire: 65 | Curve: logarithmic_saturation | Confidence: MEDIUM
- Source: IGSS 2014 data (€164,247/yr) extrapolated +3.6%/yr; Lohnspiegel cross-ref
- ⚠️ Gross revenue before ~22% practice overhead

| Age | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|--------|--------|--------|--------|--------|--------|--------|
| €/mo | 6,667 | 10,000 | 14,167 | 16,667 | 18,333 | 19,167 | 18,333 | 16,667 |

**4. Specialist Doctor (Médecin spécialiste) — Facharzt**
- ISCO: 2212 | Type: SELFEMPLOYEDINCOME | Start: 30 | Retire: 65 | Curve: logarithmic_saturation | Confidence: MEDIUM
- Source: IGSS 2014 (€343,000/yr average), OECD data; enormous variation by specialty
- ⚠️ Gross revenue before ~24% practice overhead

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|--------|--------|--------|--------|--------|--------|
| €/mo | 8,333 | 20,833 | 31,667 | 35,833 | 37,500 | 35,833 | 31,667 |

**5. Pharmacist (Pharmacien/ne) — Apotheker/in** (employee)
- ISCO: 2262 | Type: EMPLOYEESALARY | Start: 24 | Retire: 65 | Curve: concave_growth | Confidence: MEDIUM-LOW
- Source: Lohnspiegel.lu, CCT SAS C6 extrapolation

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 4,500 | 4,650 | 5,500 | 6,500 | 7,300 | 8,000 | 8,500 | 9,000 | 9,500 |

**6. Physiotherapist (Kinésithérapeute) — Physiotherapeut/in** (employee)
- ISCO: 2264 | Type: EMPLOYEESALARY | Start: 23 | Retire: 65 | Curve: concave_growth | Confidence: MEDIUM
- Source: Lohnspiegel.lu, SalaryExpert, appines.fr

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 4,200 | 4,500 | 5,200 | 5,900 | 6,500 | 7,000 | 7,400 | 7,700 | 7,900 |

**7. Dentist (Dentiste/Médecin-dentiste) — Zahnarzt/Zahnärztin**
- ISCO: 2261 | Type: SELFEMPLOYEDINCOME | Start: 26 | Retire: 65 | Curve: logarithmic_saturation | Confidence: MEDIUM
- Source: IGSS 2014 (€193,868/yr) extrapolated; Indeed.fr cross-ref
- ⚠️ Gross revenue before ~22% overhead

| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|--------|--------|--------|--------|--------|--------|--------|
| €/mo | 6,667 | 13,333 | 19,167 | 22,500 | 24,167 | 24,583 | 23,333 | 20,833 |

---

### EDUCATION SECTOR

**8. Primary School Teacher (Instituteur/rice) — Grundschullehrer/in**
- ISCO: 2341 | Type: CIVILSERVANT | Grade: A2 | Start: 22 | Retire: 65 | Curve: concave_growth | Confidence: HIGH
- Source: fonction-publique.public.lu; A2 barema 278→~480 points

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|-------|-------|-------|
| €/mo | 6,799 | 7,092 | 7,973 | 8,853 | 9,782 | 10,516 | 11,127 | 11,494 | 11,739 |

**9. Secondary School Teacher (Professeur de lycée) — Sekundarschullehrer/in**
- ISCO: 2330 | Type: CIVILSERVANT | Grade: A1 | Start: 24 | Retire: 65 | Curve: concave_growth | Confidence: HIGH
- Source: fonction-publique.public.lu; A1 barema 340→~560 points

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|--------|--------|--------|--------|--------|--------|
| €/mo | 8,315 | 8,315 | 9,660 | 10,394 | 11,494 | 12,228 | 12,962 | 13,451 | 13,695 |

Note: Luxembourg secondary school teachers are among the highest-paid in the world.

**10. University Professor (Professeur universitaire) — Universitätsprofessor/in**
- ISCO: 2310 | Type: EMPLOYEESALARY | Start: 32 | Retire: 65 | Curve: concave_growth | Confidence: MEDIUM
- Source: Glassdoor Uni.lu, SalaryExpert, Academic Positions. Private contract, not civil servant.

| Age | 32 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|-------|-------|-------|-------|-------|
| €/mo | 7,500 | 8,500 | 9,500 | 10,500 | 11,500 | 12,500 | 13,000 |

---

### PUBLIC SECTOR / CIVIL SERVICE

**11. Police Officer (Agent de police) — Polizeibeamter** (B1 Inspector track)
- ISCO: 5412 | Type: CIVILSERVANT | Grade: B1 police | Start: 21 | Retire: 62 | Curve: concave_growth | Confidence: HIGH
- Source: fonction-publique.public.lu; B1 barema + 15 p.i. military regime prime

| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 4,965 | 5,405 | 5,845 | 6,505 | 7,092 | 7,581 | 8,070 | 8,437 | 8,682 |

Note: Excludes shift premiums (prime d'astreinte) which can add €300–600/month.

**12. Firefighter (Pompier professionnel CGDIS) — Berufsfeuerwehrmann**
- ISCO: 5411 | Type: CIVILSERVANT | Grade: C1 | Start: 20 | Retire: 62 | Curve: concave_growth | Confidence: HIGH
- Source: fonction-publique.public.lu; C1 barema 168→~290 points

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 4,109 | 4,477 | 5,062 | 5,451 | 5,992 | 6,358 | 6,725 | 6,970 | 7,092 |

**13. Military (Armée luxembourgeoise) — Soldat** (enlisted → NCO track)
- ISCO: 0210 | Type: CIVILSERVANT | Grade: C2→B1 | Start: 18 | Retire: 62 | Curve: step_function | Confidence: MEDIUM
- Source: fonction-publique.public.lu; Paperjam 2020 scaled

| Age | 18 | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 2,550 | 3,668 | 4,100 | 4,800 | 5,400 | 6,000 | 6,500 | 7,000 | 7,200 |

**14. Municipal Clerk (Fonctionnaire communal/Secrétaire) — Gemeindebeamter** (B1)
- ISCO: 3343 | Type: CIVILSERVANT | Grade: B1 communal | Start: 22 | Retire: 65 | Curve: concave_growth | Confidence: HIGH
- Source: fonction-publique.public.lu; B1 barema parallel to state

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 4,965 | 5,185 | 5,845 | 6,505 | 7,092 | 7,581 | 8,070 | 8,437 | 8,804 |

**15. Judge / Magistrate (Magistrat) — Richter/in**
- ISCO: 2612 | Type: CIVILSERVANT | Special M-grades | Start: 28 | Retire: 65 | Curve: concave_growth | Confidence: MEDIUM-HIGH
- Source: Paperjam 2020 scaled ×1.212 to current point value

| Age | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|--------|--------|--------|--------|--------|--------|
| €/mo | 8,315 | 8,800 | 10,000 | 11,500 | 12,500 | 13,500 | 14,500 | 15,500 |

Note: Top magistrates (Président Cour suprême) can reach ~€17,100/month.

**16. Postal Worker (POST Luxembourg facteur) — Postbote**
- ISCO: 4412 | Type: EMPLOYEESALARY | Start: 19 | Retire: 62 | Curve: concave_growth | Confidence: MEDIUM
- Source: OGBL/LCGB CCT POST 2025–2027; Paperjam 2020 scaled

| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 2,960 | 3,200 | 3,450 | 3,700 | 3,900 | 4,050 | 4,150 | 4,200 | 4,200 |

Note: POST Luxembourg is a société anonyme since 1992; employees are not civil servants.

---

### FINANCE AND BANKING

**17. Bank Employee — Junior/Teller (Employé de banque) — Bankangestellter**
- ISCO: 4211 | Type: EMPLOYEESALARY | Start: 20 | Retire: 62 | Curve: concave_growth | Confidence: HIGH
- Source: CCT ABBL-ALEBA 2024–2026; Group A minimum €3,640

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,640 | 3,900 | 4,300 | 4,700 | 5,050 | 5,400 | 5,700 | 5,900 | 6,050 |

Note: CCT guarantees 1%/yr skill acquisition for first 10 years. 13th month mandatory.

**18. Financial Analyst / Fund Analyst — Finanzanalyst**
- ISCO: 2413 | Type: EMPLOYEESALARY | Start: 23 | Retire: 63 | Curve: concave_growth | Confidence: MEDIUM-HIGH
- Source: Glassdoor (172 salaries), Robert Half 2025, Hays 2024

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,750 | 4,200 | 5,400 | 6,600 | 7,500 | 8,300 | 8,800 | 9,200 | 9,400 |

Note: Bonuses typically 10–20% of base. Fund sector (UCITS/AIF) pays premium.

**19. Private Banker / Wealth Manager — Privatbankier**
- ISCO: 2412 | Type: EMPLOYEESALARY | Start: 25 | Retire: 63 | Curve: concave_growth | Confidence: MEDIUM
- Source: Glassdoor (median €93K), PayScale, Robert Walters

| Age | 25 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|--------|--------|--------|
| €/mo | 5,000 | 5,800 | 6,500 | 7,700 | 8,700 | 9,500 | 10,200 | 10,700 | 10,900 |

Note: **Bonuses of 20–50% of base** are standard. Total comp for senior PBs can reach €180K–250K+.

**20. Compliance Officer — Compliance-Beauftragter**
- ISCO: 2421 | Type: EMPLOYEESALARY | Start: 24 | Retire: 63 | Curve: concave_growth | Confidence: HIGH
- Source: Hays Luxembourg 2024 (detailed by experience), Robert Half 2025

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|--------|--------|
| €/mo | 4,100 | 4,500 | 5,700 | 6,800 | 7,800 | 8,700 | 9,500 | 10,500 | 11,000 |

Note: Very high demand. CCO roles can reach €200K. Bonuses 15–30%.

**21. Risk Manager — Risikomanager**
- ISCO: 2413 | Type: EMPLOYEESALARY | Start: 24 | Retire: 63 | Curve: concave_growth | Confidence: HIGH
- Source: Hays Luxembourg 2024, Glassdoor (29 salaries), Morgan Philips 2025

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|--------|--------|--------|
| €/mo | 4,300 | 4,600 | 5,800 | 7,000 | 8,200 | 9,300 | 10,200 | 11,000 | 11,500 |

**22. Accountant (Comptable) — Buchhalter/in**
- ISCO: 2411 | Type: EMPLOYEESALARY | Start: 22 | Retire: 63 | Curve: concave_growth | Confidence: HIGH
- Source: Robert Half 2025 (detailed percentiles), Glassdoor (65+ salaries)

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 2,900 | 3,500 | 4,400 | 5,200 | 5,800 | 6,400 | 7,000 | 7,400 | 7,600 |

Note: Alternative fund sector pays ~15–20% premium over commercial/industrial accounting.

**23. Auditor — Big 4 (Auditeur) — Wirtschaftsprüfer**
- ISCO: 2411 | Type: EMPLOYEESALARY | Start: 23 | Retire: 60 | Curve: gamma_lognormal | Confidence: HIGH (junior–manager), MEDIUM (partner)
- Source: Robert Half 2025, Glassdoor (KPMG, PwC, Deloitte, EY data)

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|--------|--------|--------|--------|--------|
| €/mo | 3,400 | 4,300 | 6,200 | 8,500 | 11,000 | 15,000 | 17,000 | 18,000 | 18,000 |

Note: Partner compensation (age 38+) is profit-sharing, not salary. PwC Luxembourg ~3,000 staff. Fund audit dominance. Many exit to industry at manager level for 30–50% pay increase.

---

### TECHNOLOGY AND IT

**24. Software Developer (Développeur IT) — Softwareentwickler**
- ISCO: 2512 | Type: EMPLOYEESALARY | Start: 23 | Retire: 63 | Curve: concave_growth | Confidence: MEDIUM-HIGH
- Source: Glassdoor (140–164 salaries), Hays IT, Levels.fyi

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,500 | 3,900 | 5,200 | 6,200 | 7,000 | 7,500 | 7,800 | 8,000 | 8,200 |

Note: Financial sector IT roles command 15–25% premium above these figures.

**25. IT Project Manager (Chef de projet IT) — IT-Projektleiter**
- ISCO: 1330 | Type: EMPLOYEESALARY | Start: 27 | Retire: 63 | Curve: concave_growth | Confidence: MEDIUM
- Source: Glassdoor (53 salaries), Hays (IT PM 8+yrs €95–120K), BGL.lu

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|
| €/mo | 4,700 | 5,600 | 6,800 | 7,800 | 8,500 | 9,000 | 9,300 | 9,500 |

**26. Data Analyst — Datenanalyst**
- ISCO: 2511 | Type: EMPLOYEESALARY | Start: 23 | Retire: 63 | Curve: concave_growth | Confidence: MEDIUM
- Source: Glassdoor (22–26 salaries), SalaryExplorer

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,400 | 3,800 | 4,800 | 5,600 | 6,300 | 6,800 | 7,100 | 7,300 | 7,400 |

**27. Cybersecurity Analyst — Cybersicherheitsanalyst**
- ISCO: 2529 | Type: EMPLOYEESALARY | Start: 24 | Retire: 63 | Curve: concave_growth | Confidence: LOW-MEDIUM
- Source: Glassdoor (5 salaries), SalaryExpert, Hays (CISO track)

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,800 | 4,100 | 5,500 | 6,800 | 7,800 | 8,500 | 9,000 | 9,200 | 9,400 |

Note: CISO roles reach €150–250K. Luxembourg Cybersecurity Board reports 8% salary growth.

---

### ENGINEERING AND INDUSTRY

**28. Civil Engineer (Ingénieur civil) — Bauingenieur**
- ISCO: 2142 | Type: EMPLOYEESALARY | Start: 24 | Retire: 63 | Curve: concave_growth | Confidence: MEDIUM
- Source: AlleyesOnMe.jobs (median €65K), Hays BTP, Glassdoor

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,800 | 4,100 | 5,000 | 5,800 | 6,400 | 6,800 | 7,000 | 7,200 | 7,300 |

**29. Mechanical/Industrial Engineer (Ingénieur mécanique) — Maschinenbauingenieur**
- ISCO: 2144 | Type: EMPLOYEESALARY | Start: 24 | Retire: 63 | Curve: concave_growth | Confidence: MEDIUM
- Source: Glassdoor (25 salaries, avg €58.45K), WorldSalaries, AlleyesOnMe

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,800 | 4,200 | 5,100 | 5,800 | 6,400 | 6,800 | 7,100 | 7,300 | 7,400 |

Note: ArcelorMittal CBA roles likely 5–10% above market.

**30. Electrical Engineer (Ingénieur électricien) — Elektroingenieur**
- ISCO: 2151 | Type: EMPLOYEESALARY | Start: 24 | Retire: 63 | Curve: concave_growth | Confidence: LOW-MEDIUM
- Source: Glassdoor (3 salaries, avg €66K), TalentUp

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,700 | 4,000 | 5,000 | 5,700 | 6,300 | 6,700 | 7,000 | 7,200 | 7,300 |

**31. Construction Project Manager (Conducteur de travaux) — Bauleiter**
- ISCO: 1323 | Type: EMPLOYEESALARY | Start: 27 | Retire: 62 | Curve: concave_growth | Confidence: MEDIUM
- Source: Hays BTP (detailed by experience), Glassdoor (9 salaries), Les Frontaliers

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|
| €/mo | 3,200 | 3,800 | 4,600 | 5,300 | 5,600 | 5,800 | 6,000 | 6,100 |

Note: German language proficiency strongly valued for site roles.

**32. Quality Controller (Contrôleur qualité) — Qualitätskontrolleur**
- ISCO: 2141 | Type: EMPLOYEESALARY | Start: 23 | Retire: 63 | Curve: concave_growth | Confidence: LOW-MEDIUM
- Source: SalaryExpert (QA Manager), WorldSalaries, Hays Industry

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,000 | 3,400 | 4,200 | 4,900 | 5,500 | 5,900 | 6,200 | 6,400 | 6,500 |

---

### LEGAL AND ADVISORY

**33. Lawyer (Avocat) — Rechtsanwalt** 
- ISCO: 2611 | Type: SELFEMPLOYEDINCOME | Start: 25 | Retire: 62 | Curve: concave_growth | Confidence: MEDIUM-HIGH
- Source: Glassdoor (mean €91K), CJBL survey, Les Frontaliers Salairoscope

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|--------|--------|--------|--------|
| €/mo | 3,500 | 5,500 | 7,500 | 9,500 | 11,000 | 13,000 | 14,500 | 15,000 |

Note: Enormous disparity between small contentious practices and top business law firms. 42% of independent juniors under €2,500/month per CJBL survey.

**34. Notary (Notaire) — Notar**
- ISCO: 2619 | Type: SELFEMPLOYEDINCOME | Start: 32 | Retire: 65 | Curve: logarithmic_saturation | Confidence: LOW-MEDIUM
- Source: French notary income data as proxy, Luxembourg market context. Only 36 notaries nationwide.
- ⚠️ Very limited Luxembourg-specific income data

| Age | 32 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|--------|--------|--------|--------|--------|--------|--------|
| €/mo | 12,000 | 16,000 | 20,000 | 22,000 | 23,000 | 22,000 | 20,000 |

**35. Management Consultant — Unternehmensberater**
- ISCO: 2421 | Type: EMPLOYEESALARY | Start: 24 | Retire: 63 | Curve: gamma_lognormal | Confidence: MEDIUM-HIGH
- Source: Levels.fyi (Deloitte LU median €57K), Glassdoor, Hays

| Age | 24 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|--------|--------|--------|--------|--------|
| €/mo | 4,200 | 5,200 | 6,500 | 9,000 | 12,000 | 15,000 | 17,000 | 18,000 | 17,000 |

Note: Many consultants exit to industry by age 30–35. Partner level (40+) is profit-sharing. Bonuses 10–30%.

---

### CONSTRUCTION AND TRADES

All trades use the **CCT Bâtiment et Génie Civil** salary grid. Classification B2 (DAP-holder) starts at **€19.87/h = ~€3,445/month**. Progression: Bd→B1→B2→B3→G (team leader). The grid provides the **floor**; actual salaries typically 5–15% above.

**36. Electrician (Électricien) — Elektriker**
- ISCO: 7411 | Type: EMPLOYEESALARY | Start: 18 | Retire: 60 | Curve: concave_growth | Confidence: MEDIUM-HIGH
- Source: CCT Bâtiment 2025, Luxtoday, Lohnspiegel.lu

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,300 | 3,750 | 4,100 | 4,400 | 4,600 | 4,800 | 4,900 | 5,000 | 5,000 |

**37. Plumber (Plombier/Installateur sanitaire) — Klempner/Installateur**
- ISCO: 7126 | Type: EMPLOYEESALARY | Start: 18 | Retire: 60 | Curve: concave_growth | Confidence: MEDIUM-HIGH
- Source: Lohnspiegel.lu (€3,569–5,223 range), CCT Bâtiment

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,350 | 3,850 | 4,200 | 4,500 | 4,750 | 4,950 | 5,100 | 5,150 | 5,100 |

**38. Carpenter (Menuisier) — Schreiner/Tischler**
- ISCO: 7115 | Type: EMPLOYEESALARY | Start: 18 | Retire: 60 | Curve: concave_growth | Confidence: MEDIUM
- Source: CCT Bâtiment, tack.lu market data

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,250 | 3,650 | 3,950 | 4,200 | 4,400 | 4,550 | 4,650 | 4,650 | 4,600 |

**39. Bricklayer / Mason (Maçon) — Maurer**
- ISCO: 7112 | Type: EMPLOYEESALARY | Start: 18 | Retire: 58 | Curve: concave_growth | Confidence: MEDIUM-HIGH
- Source: CCT Bâtiment (core profession), tack.lu

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,200 | 3,550 | 3,850 | 4,050 | 4,250 | 4,350 | 4,400 | 4,400 | 4,300 |

Note: Overtime adds ~10–20% to base. Physically demanding — shorter careers.

**40. HVAC Technician (Technicien CVC) — HLK-Techniker**
- ISCO: 7127 | Type: EMPLOYEESALARY | Start: 19 | Retire: 62 | Curve: concave_growth | Confidence: MEDIUM
- Source: CCT Bâtiment, tack.lu, AtoZ (€3,000–5,000)

| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,400 | 3,950 | 4,350 | 4,700 | 5,000 | 5,200 | 5,300 | 5,400 | 5,350 |

Note: Highest-paid trade due to energy transition demand (heat pumps, near-zero energy buildings).

---

### TRANSPORT AND LOGISTICS

**41. Truck Driver (Chauffeur poids lourd) — LKW-Fahrer**
- ISCO: 8332 | Type: EMPLOYEESALARY | Start: 21 | Retire: 60 | Curve: concave_growth | Confidence: MEDIUM-HIGH
- Source: CCT Transport, Randstad.lu (€3,250 avg), Mobilecube

| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,085 | 3,200 | 3,400 | 3,600 | 3,850 | 4,050 | 4,250 | 4,400 | 4,500 |

Note: ADR (hazardous goods) and citerne specializations command premiums. Tax-exempt overtime at 40%.

**42. Train Conductor CFL (Conducteur de train) — Zugführer**
- ISCO: 8311 | Type: EMPLOYEESALARY | Start: 22 | Retire: 58 | Curve: near_linear | Confidence: MEDIUM
- Source: Lohnspiegel.lu (€3,664–7,187), CFL point system (Grade I→B), forums

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,800 | 4,100 | 4,500 | 5,000 | 5,400 | 5,800 | 6,100 | 6,350 | 6,400 |

Note: CFL is Luxembourg's largest employer (5,000+ staff). Semi-state with strong job security and public-sector-like progression.

**43. Bus Driver (Conducteur de bus) — Busfahrer**
- ISCO: 8331 | Type: EMPLOYEESALARY | Start: 22 | Retire: 60 | Curve: step_function | Confidence: VERY HIGH
- Source: **LCGB official CCT Bus salary grid (Feb 2025)** — exact figures

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,724 | 3,847 | 4,091 | 4,274 | 4,397 | 4,458 | 4,519 | 4,519 | 4,519 |

Note: Plateau at year 25+ (€4,519). Plus 13th month, €10.80 meal vouchers, amplitude premiums.

**44. Warehouse Worker (Magasinier) — Lagerarbeiter**
- ISCO: 9321 | Type: EMPLOYEESALARY | Start: 18 | Retire: 62 | Curve: near_linear | Confidence: MEDIUM
- Source: Randstad.lu (€2,800 avg), Glassdoor (€2,838 median)

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 2,704 | 2,900 | 3,050 | 3,200 | 3,350 | 3,450 | 3,500 | 3,550 | 3,550 |

Note: Starts at SSM non-qualifié. CACES forklift certification adds value. Major employers: CFL Multimodal, Cargolux.

---

### HOSPITALITY AND SERVICES

**45. Chef / Cook (Cuisinier) — Koch/Köchin**
- ISCO: 5120 | Type: EMPLOYEESALARY | Start: 19 | Retire: 60 | Curve: concave_growth | Confidence: MEDIUM
- Source: Glassdoor (€3,650 median), Catering CCT, HORECA sector data

| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 2,850 | 3,300 | 3,700 | 4,100 | 4,400 | 4,600 | 4,800 | 4,900 | 4,900 |

Note: HORECA sector average is €40,461/year (lowest major sector). Special working time rules: up to 10h/day, 48h/week.

**46. Hotel Receptionist (Réceptionniste) — Hotelrezeptionist/in**
- ISCO: 4224 | Type: EMPLOYEESALARY | Start: 19 | Retire: 63 | Curve: concave_growth | Confidence: MEDIUM-LOW
- Source: Lohnspiegel.lu (€3,411–4,062 start range), Moovijob ads

| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 2,704 | 3,000 | 3,300 | 3,550 | 3,750 | 3,900 | 4,000 | 4,100 | 4,100 |

**47. Hairdresser (Coiffeur/Coiffeuse) — Friseur/in**
- ISCO: 5141 | Type: EMPLOYEESALARY | Start: 18 | Retire: 63 | Curve: near_linear | Confidence: MEDIUM-LOW
- Source: Lohnspiegel.lu (€3,389–4,623 start), CCT Coiffure

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 2,704 | 3,300 | 3,500 | 3,700 | 3,900 | 4,050 | 4,150 | 4,200 | 4,200 |

Note: With DAP Coiffure, qualifies for SSM qualifié (€3,244). One of the lower-paid professions.

**48. Retail Salesperson (Vendeur) — Verkäufer/in**
- ISCO: 5223 | Type: EMPLOYEESALARY | Start: 18 | Retire: 63 | Curve: near_linear | Confidence: MEDIUM
- Source: Randstad.lu (€30K–40K/yr), Paperjam (boutique manager >8yr: €40–60K)

| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 2,704 | 2,900 | 3,200 | 3,500 | 3,700 | 3,850 | 3,950 | 4,000 | 4,000 |

Note: Luxury retail and automotive sales offer substantial commissions above base.

---

### MANAGEMENT

**49. HR Manager (Directeur RH) — Personalleiter/in**
- ISCO: 1212 | Type: EMPLOYEESALARY | Start: 30 | Retire: 63 | Curve: concave_growth | Confidence: MEDIUM-HIGH
- Source: Paperjam/Badenoch+Clark (DRH €90K–180K), Glassdoor (avg €76.5K), Hays 2024

| Age | 24 | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|--------|--------|--------|--------|
| €/mo | 3,200 | 3,800 | 5,000 | 7,000 | 9,000 | 10,500 | 11,500 | 12,000 | 12,000 |

Note: Pre-manager roles (HR Officer/Generalist) from age 24 at €3,200. Full HR Manager from ~30.

**50. CEO / Director SME (Directeur général PME) — Geschäftsführer KMU**
- ISCO: 1120 | Type: EMPLOYEESALARY | Start: 37 | Retire: 63 | Curve: step_function | Confidence: LOW
- Source: Paperjam (CEO €150K–300K), Glassdoor (avg €161K), WorldSalaries
- ⚠️ Enormous variability by company size, sector, and negotiation

| Age | 37 | 40 | 45 | 50 | 55 | 60 |
|-----|--------|--------|--------|--------|--------|--------|
| €/mo | 11,000 | 14,000 | 17,000 | 20,000 | 22,000 | 20,000 |

Note: Variable compensation (bonus 30–50%, car, pension plan) often exceeds base salary. Financial sector CEOs significantly higher.

---

### BONUS PROFESSIONS

**51. Real Estate Agent (Agent immobilier) — Immobilienmakler**
- ISCO: 3334 | Type: SELFEMPLOYEDINCOME | Start: 23 | Retire: 65 | Curve: hump_shaped | Confidence: LOW-MEDIUM
- Source: Glassdoor (avg €77.5K), RE/MAX commission structure

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 2,500 | 3,500 | 5,500 | 7,000 | 7,500 | 7,500 | 7,000 | 6,500 | 6,000 |

Note: Commission-based (3–5% of property price, avg property >€700K). Highly market-cycle sensitive.

**52. Graphic Designer (Graphiste) — Grafikdesigner/in**
- ISCO: 2166 | Type: EMPLOYEESALARY | Start: 22 | Retire: 65 | Curve: near_linear | Confidence: MEDIUM
- Source: WorldSalaries (experience-based progression), PayScale, Talent.com

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 2,800 | 3,200 | 3,800 | 4,300 | 4,700 | 5,000 | 5,200 | 5,300 | 5,300 |

**53. Insurance Agent (Conseiller en assurances) — Versicherungsberater**
- ISCO: 3321 | Type: EMPLOYEESALARY | Start: 22 | Retire: 65 | Curve: concave_growth | Confidence: MEDIUM
- Source: Lohnspiegel.lu (€3,614–7,111 range), SalaryExplorer

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|------|------|------|------|------|------|------|------|------|
| €/mo | 3,500 | 3,800 | 4,500 | 5,200 | 5,800 | 6,300 | 6,700 | 6,800 | 6,800 |

Note: Major Luxembourg insurers: Foyer, AXA Luxembourg, Lalux, Bâloise.

---

## Part IV: Source hierarchy and data quality assessment

The data in this report comes from sources of varying reliability. For production use, the following hierarchy should guide confidence weighting:

**Tier 1 — Official barema/CCT grids (highest confidence):**
- fonction-publique.public.lu (civil service point tables, current point value €24.46)
- CCT Bâtiment et Génie Civil salary grid (Groupement des Entrepreneurs)
- LCGB/OGBL official CCT Bus salary grid (exact figures by seniority)
- CCT ABBL-ALEBA (banking sector minimums by group)
- CCT FHL and CCT SAS (healthcare point grids)
- STATEC Enquête sur la Structure des Salaires 2022

**Tier 2 — Professional salary guides (high confidence for ranges):**
- Hays Luxembourg Salary Guide 2024 (291 professions, experience-bracketed)
- Robert Half Luxembourg 2025 (detailed percentile data via Delano.lu)
- Morgan Philips Banking Salary Guide 2025

**Tier 3 — Survey/aggregator data (moderate confidence):**
- Lohnspiegel.lu (WageIndicator, self-reported, Luxembourg-specific)
- Glassdoor (sample size varies: 3–172 per role)
- Paperjam/Delano salary reporting

**Tier 4 — Extrapolated/modeled data (lower confidence):**
- SalaryExpert/ERI (often inflated vs market reality)
- Self-employed income estimates (doctors, dentists, notaries, lawyers)
- IGSS 2014 data projected forward at 3.6%/year

### Key uncertainties flagged

Self-employed professions (GP, specialist, dentist, notary, lawyer, real estate agent) carry the **widest confidence intervals** — income varies by 2–5× between practitioners. All self-employed figures represent gross revenue before practice overhead (typically 20–25% for medical, higher for law firms). The civil servant and CCT-governed professions carry the **narrowest uncertainty** due to codified barema. For private-sector salaried roles without a binding CCT (IT, engineering, management), the estimates represent P50 median; actual dispersion is typically ±20%.

### Adjustments needed for 2026 modeling

The STATEC SES data is from 2022. Given cumulative wage growth of approximately **3.6%/year** (indexation + real increases), 2025/2026 equivalent figures are roughly **12–15% higher** than 2022 benchmarks. The profession-level data in this report already incorporates these adjustments where possible, using the current index 968.04 (May 2025) as the baseline.

---

## Part V: Curve shape recommendations summary

| Shape | Professions | Rationale |
|-------|------------|-----------|
| **concave_growth** | Nurse, care aide, teachers, police, firefighter, municipal clerk, engineers, compliance, risk, accountant, most trades | Steeper early progression decelerating over career — the dominant pattern for salaried workers |
| **logarithmic_saturation** | GP, specialist doctor, dentist, notary | Self-employed with practice-building phase then revenue plateau and pre-retirement decline |
| **gamma_lognormal** | Auditor (Big 4), management consultant | Slow start, exponential growth at manager/partner level, then plateau |
| **step_function** | Military, bus driver, CEO/Director | Distinct rank/grade jumps rather than smooth curves |
| **near_linear** | Care aide, warehouse worker, hairdresser, retail, graphic designer | Modest steady progression with limited upside |
| **hump_shaped** | Real estate agent, specialist doctor | Peak in mid-career with meaningful pre-retirement decline |

---

## Conclusion

Luxembourg's wage structure for ICM modeling differs fundamentally from Belgium's in three ways. First, **absolute wage levels are 40–100% higher** across nearly all professions due to Luxembourg's unique economic position as Europe's financial hub and highest-GDP-per-capita nation. Second, **automatic wage indexation** creates a baseline growth layer that doesn't exist in most Belgian sectors — every salary in the model should incorporate a ~2.5% step roughly every 18–24 months. Third, the **civil service dominance** (teachers, police, firefighters, judges all follow rigid point-based barema) means roughly a third of the professions have highly predictable, codifiable income curves with near-zero uncertainty, while the other extreme — self-employed medical professionals and notaries — has among the widest income dispersions in the EU.

The highest-confidence data points are the CCT-governed and civil servant professions, where official grids enable exact calculation. The weakest data points are self-employed medical income (relying on 2014 IGSS data extrapolated forward) and senior executive compensation (CEO/Director), which varies enormously by company size. For professions where multiple sources disagree, this report privileges Hays and Robert Half placement data over Glassdoor self-reports and SalaryExpert algorithmic estimates, based on observed reliability in the Luxembourg market.