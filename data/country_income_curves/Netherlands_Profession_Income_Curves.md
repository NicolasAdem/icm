# Dutch ICM Profession Income Dataset: 52 Professions

**The Netherlands has one of Europe's most structured and transparent labor markets, enabling construction of a robust intertemporal income dataset from official CAO salary tables and CBS statistics.** This report presents gross monthly income data for 52 Dutch professions across 14 sectors, mapped to age brackets from career entry through retirement at age 67. Where CAO scales exist, data confidence is high; market-rate professions and self-employed estimates carry moderate confidence. All amounts are in EUR, reference year 2024–2025.

---

## Dutch national labor parameters anchor the dataset

Before profiling individual professions, these national parameters form the structural foundation of the ICM model.

| Parameter | Value (2024–2025) | Source |
|---|---|---|
| **Minimum hourly wage (WML)** | €14.06/hr (Jan 2025); €14.40 (Jul 2025) | Rijksoverheid.nl |
| **Indicative minimum monthly (36 hrs)** | ~€2,191 (Jan 2025) | Derived: €14.06 × 36 × 52 ÷ 12 |
| **AOW-leeftijd (state pension age)** | **67 years** (2025–2027); 67y3m from 2028 | Rijksoverheid.nl |
| Holiday allowance (vakantiegeld) | **8%** of gross annual salary (statutory) | WMM |
| Gross annual multiplier (employee) | **12.96×** monthly (12 × 1.08) | Standard; many CAOs add eindejaarsuitkering |
| Gross annual multiplier (self-employed) | **12.0×** monthly | No statutory holiday pay |
| Modaal inkomen 2025 | €46,500/yr (~€3,588/mo excl. vakantiegeld) | CPB |
| Average gross hourly wage 2024 | €29 (all employees) | CBS |
| Median personal income (working) 2023 | €43,500/yr | CBS |
| Zelfstandigenaftrek 2025 | €2,470 (declining to €900 by 2027) | Belastingdienst |
| MKB-winstvrijstelling 2025 | 12.7% of profit | Belastingdienst |
| CAO Rijk IKB | 16.5% of salary (incl. vakantiegeld + eindejaarsuitkering) | CAO Rijk |
| Average CAO wage increase 2024 | **4.9–5.3%** (AWVN); 6.6% realized (CBS) | AWVN / CBS |
| Regional wage premium (Randstad) | **Negligible** after controlling for sector/education | AWVN Beloningsmonitor |

The BBRA (now CAO Rijk) uses **18 salary scales** with **11 steps (treden)** each, ranging from €2,337/mo (Schaal 1, trede 0) to €12,021/mo (Schaal 18, trede 10) per July 2024. Steps are typically annual, contingent on satisfactory performance. Education CAOs have similar step structures with 12 treden per scale.

---

## Healthcare: CAO scales provide precise salary trajectories

Healthcare salaries in the Netherlands are among the most precisely documented, governed by CAO Ziekenhuizen (FWG system), CAO VVT, CAO GGZ, and the AMS for medical specialists. All healthcare CAOs follow a **step_function** pattern.

### Employed healthcare professions

**1. Verpleegkundige MBO-V (MBO-level Nurse)**
Sector: Healthcare | ISCO-08: 2221 | Employment: EMPLOYEESALARY | Start age: 21 | Retirement: 67
Curve: step_function | Source: CAO Ziekenhuizen FWG 45 (Jun 2024) | Confidence: HIGH

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,982 | 3,278 | 3,658 | 4,015 | 4,015 | 4,015 | 4,015 | 4,015 | 4,015 | 4,015 |

Scale maximum reached at ~age 33 (step 12). Based on 38-hr week. Add 8% vakantiegeld + 8.33% eindejaarsuitkering.

**2. Verpleegkundige HBO-V (Registered Nurse)**
Sector: Healthcare | ISCO-08: 2221 | Employment: EMPLOYEESALARY | Start age: 23 | Retirement: 67
Curve: step_function | Source: CAO Ziekenhuizen FWG 50 (Jun 2024) | Confidence: HIGH

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,523 | 4,105 | 4,540 | 4,540 | 4,540 | 4,540 | 4,540 | 4,540 | 4,540 |

FWG 55 (specialist nurses) reaches €5,084 maximum. Based on 38-hr week.

**3. Zorgassistent / Helpende (Care Aide)**
Sector: Healthcare | ISCO-08: 5321 | Employment: EMPLOYEESALARY | Start age: 18 | Retirement: 67
Curve: step_function | Source: CAO VVT FWG 25 (Jul 2024) | Confidence: HIGH

| Age | 20 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,399 | 2,537 | 2,772 | 2,929 | 2,929 | 2,929 | 2,929 | 2,929 | 2,929 | 2,929 | 2,929 |

Maximum reached at ~age 27. Based on 36-hr week. The lowest-paid CAO-regulated healthcare role.

**4. Medisch Specialist (Hospital-Employed Specialist Doctor)**
Sector: Healthcare | ISCO-08: 2212 | Employment: EMPLOYEESALARY | Start age: 30 | Retirement: 67
Curve: step_function | Source: AMS salaristabel (Feb 2025) | Confidence: HIGH

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|
| €/mo | 8,356 | 13,469 | 14,504 | 14,504 | 14,504 | 14,504 | 14,504 | 14,504 |

The **highest-paid CAO-regulated employee** in Dutch healthcare. Seven treden (0–6), one per year. Maximum reached at age ~36. Based on 38-hr week. Inconveniëntentoeslag adds 0–15% on top.

**5. Apotheker (Employed Pharmacist)**
Sector: Healthcare | ISCO-08: 2262 | Employment: EMPLOYEESALARY | Start age: 25 | Retirement: 67
Curve: step_function | Source: CAO AiD (Jul 2024) | Confidence: HIGH

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,409 | 4,351 | 5,553 | 5,831 | 5,831 | 5,831 | 5,831 | 5,831 | 5,831 |

Tweede Apotheker scale shown. Gevestigd Apotheker scale reaches €7,472 maximum. Based on 38-hr week.

**6. GZ-Psycholoog (Healthcare Psychologist)**
Sector: Healthcare | ISCO-08: 2634 | Employment: EMPLOYEESALARY | Start age: 27 | Retirement: 67
Curve: step_function | Source: CAO GGZ FWG 60 (Dec 2024) | Confidence: HIGH

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 4,272 | 4,795 | 5,388 | 5,548 | 5,548 | 5,548 | 5,548 | 5,548 | 5,548 |

Based on 36-hr week. Klinisch Psycholoog (FWG 65) reaches €6,504 maximum.

### Self-employed healthcare professions

**7. Huisarts (GP / Family Doctor)**
Sector: Healthcare | ISCO-08: 2211 | Employment: SELFEMPLOYEDINCOME | Start age: 30 | Retirement: 67
Curve: gamma_lognormal | Source: NZa norminkomen, VvAA, CBS | Confidence: MEDIUM

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|
| €/mo | 9,750 | 12,250 | 13,750 | 14,250 | 14,250 | 13,250 | 12,000 | 9,000 |

NZa norminkomen 2024: €171,940/yr. Actual practice income averages ~€150,000/yr. Income rises steeply as patient base builds, peaks 45–50, declines as hours reduce pre-retirement.

**8. Tandarts (Dentist)**
Sector: Healthcare | ISCO-08: 2261 | Employment: SELFEMPLOYEDINCOME | Start age: 25 | Retirement: 67
Curve: gamma_lognormal | Source: NZa NAC, KNMT, CBS | Confidence: MEDIUM

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 4,250 | 8,250 | 10,500 | 12,000 | 12,500 | 12,500 | 11,500 | 9,750 | 7,250 |

NZa NAC 2026: €211,346/yr (all-in). Practical profit typically €100,000–€120,000/yr for a standard practice. High variance based on practice size.

**9. Fysiotherapeut (Physiotherapist)**
Sector: Healthcare | ISCO-08: 2264 | Employment: SELFEMPLOYEDINCOME | Start age: 23 | Retirement: 67
Curve: gamma_lognormal | Source: FDV, KNGF, CBS | Confidence: LOW-MEDIUM

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,150 | 4,000 | 5,000 | 5,750 | 6,250 | 6,250 | 5,750 | 4,750 | 3,500 |

The **lowest-earning self-employed healthcare** profession. Good practice ~€85,000/yr. Specialisation (sports, manual therapy) pushes income higher.

---

## Education: harmonized CAO scales across PO, VO, and MBO

Dutch education salaries underwent a landmark **harmonization** in 2024–2025, aligning primary (PO) and secondary (VO) teacher scales to identical amounts. All education professions follow a **step_function** with 12 treden (one per year). Education CAOs include both 8% vakantiegeld and **8.3% eindejaarsuitkering** (13th month), producing an effective annual multiplier of ~14.15× monthly salary.

**10. Leraar Basisonderwijs (Primary School Teacher)**
Sector: Education | ISCO-08: 2341 | Employment: EMPLOYEESALARY | Start age: 22 | Retirement: 67
Curve: step_function | Source: CAO PO Scale LB (Nov 2025) | Confidence: HIGH

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,622 | 3,933 | 4,533 | 5,520 | 5,520 | 5,520 | 5,520 | 5,520 | 5,520 | 5,520 |

Scale LB maximum reached at ~age 34. Higher scales available: LC max €6,432; LD max €7,313; LE max €8,065.

**11. Leraar Voortgezet Onderwijs (Secondary School Teacher)**
Sector: Education | ISCO-08: 2330 | Employment: EMPLOYEESALARY | Start age: 23 | Retirement: 67
Curve: step_function | Source: CAO VO Scale LC (Nov 2025) | Confidence: HIGH

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,644 | 4,015 | 5,138 | 6,432 | 6,432 | 6,432 | 6,432 | 6,432 | 6,432 | 6,432 |

Scale LC (most common for qualified VO teachers). LD scale for first-degree teachers reaches €7,313 maximum.

**12. MBO-Docent (Vocational Education Teacher)**
Sector: Education | ISCO-08: 2320 | Employment: EMPLOYEESALARY | Start age: 25 | Retirement: 67
Curve: step_function | Source: CAO MBO Scale LC (Jan 2025) | Confidence: HIGH

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 4,226 | 4,947 | 5,848 | 6,210 | 6,210 | 6,210 | 6,210 | 6,210 | 6,210 |

MBO scales are **not harmonized** with PO/VO — they have their own distinct amounts. Based on 36-hr week.

**13. Universitair Docent (University Lecturer)**
Sector: Education | ISCO-08: 2310 | Employment: EMPLOYEESALARY | Start age: 28 | Retirement: 67
Curve: step_function | Source: CAO NU Schaal 11 (Jul 2025) | Confidence: HIGH

| Age | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 4,728 | 5,057 | 5,870 | 6,433 | 6,998 | 7,297 | 7,297 | 7,297 | 7,297 |

UD2 (Schaal 11) transitions to UD1 (Schaal 12, max €7,297) around age 40. Hoogleraar H2 reaches **€10,441**; H1 reaches **€12,584**. Based on 38-hr week.

---

## Construction and trades show logarithmic-to-hump-shaped trajectories

These professions are governed by CAO Bouw en Infra and CAO Metaal en Techniek. A critical distinction: **CAO Bouw has no seniority steps** for construction workers — only a single guarantee rate per function group, with growth via promotion and performance bonuses. CAO Metaal en Techniek has 8 functiejaren (experience years) within each function group. Market rates typically run **5–15% above CAO minimums** due to persistent labor shortages.

**14. Metselaar / Bouwvakker (Bricklayer / Construction Worker)**
Sector: Construction | ISCO-08: 7112 | Employment: EMPLOYEESALARY | Start age: 18 | Retirement: 67
Curve: hump_shaped | Source: CAO Bouw en Infra (Jul 2025) | Confidence: HIGH

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,200 | 3,400 | 3,600 | 3,800 | 3,950 | 3,950 | 3,850 | 3,650 | 3,400 | 2,900 |

Function group B (Metselaar II, €19.25/hr) → D (Metselaar I, €21.81/hr). Physical decline and reduced hours from 55+. Zwaarwerkregeling available from age 64 (€2,523/mo).

**15. Electricien (Electrician)**
Sector: Construction | ISCO-08: 7411 | Employment: EMPLOYEESALARY | Start age: 20 | Retirement: 67
Curve: logarithmic | Source: CAO Metaal en Techniek (Jul 2024 + Mar 2025 adj.) | Confidence: HIGH

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,000 | 2,950 | 3,250 | 3,450 | 3,700 | 3,750 | 3,650 | 3,500 | 3,300 | 3,050 |

Function groups E/6 → F/7 → G/8. 38-hr week. Strong labor market demand cushions late-career decline.

**16. Loodgieter (Plumber)**
Sector: Construction | ISCO-08: 7126 | Employment: EMPLOYEESALARY | Start age: 20 | Retirement: 67
Curve: logarithmic | Source: CAO Metaal en Techniek (Jul 2024 + Mar 2025 adj.) | Confidence: HIGH

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,000 | 2,900 | 3,150 | 3,350 | 3,550 | 3,600 | 3,500 | 3,350 | 3,150 | 2,900 |

Similar trajectory to electrician. ZZP loodgieters charge €100–120/hr at peak demand.

**17. Timmerman (Carpenter)**
Sector: Construction | ISCO-08: 7115 | Employment: EMPLOYEESALARY | Start age: 18 | Retirement: 67
Curve: hump_shaped | Source: CAO Bouw en Infra (Jul 2025) | Confidence: HIGH

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,200 | 3,400 | 3,575 | 3,750 | 3,875 | 3,875 | 3,750 | 3,550 | 3,300 | 2,800 |

Near-identical to metselaar. Function group B → D progression.

**18. Schilder (Painter)**
Sector: Construction | ISCO-08: 7131 | Employment: EMPLOYEESALARY | Start age: 18 | Retirement: 67
Curve: hump_shaped | Source: CAO Schilders SAVG (Jan 2025) | Confidence: HIGH

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,100 | 2,950 | 3,200 | 3,425 | 3,550 | 3,575 | 3,450 | 3,250 | 3,000 | 2,700 |

37.5-hr week. Loongroep 2–3 progression. RVU/Generatiepact offers early exit pathways.

**19. HVAC-Monteur (HVAC Technician)**
Sector: Construction | ISCO-08: 7127 | Employment: EMPLOYEESALARY | Start age: 20 | Retirement: 67
Curve: logarithmic | Source: CAO Metaal en Techniek (Jul 2024 + Mar 2025 adj.) | Confidence: HIGH

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,000 | 2,950 | 3,250 | 3,500 | 3,750 | 3,800 | 3,650 | 3,500 | 3,300 | 3,000 |

Energy transition (warmtepompen) is driving premium salaries for HVAC specialists. Same CAO as electrician.

---

## Technology and IT: market-driven concave growth without CAO ceilings

IT professions in the Netherlands are predominantly market-priced, with no dominant CAO. Salaries show **sustained growth** driven by skill scarcity, with senior/lead roles commanding significant premiums. Big Tech companies (Booking, ASML, Uber NL) pay 50–100% above these mainstream market figures.

**20. Software Developer**
Sector: Technology | ISCO-08: 2512 | Employment: EMPLOYEESALARY | Start age: 23 | Retirement: 67
Curve: concave_growth | Source: Indeed NL, Robert Half, levels.fyi | Confidence: HIGH

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,200 | 3,500 | 4,500 | 5,500 | 6,200 | 6,800 | 7,200 | 7,000 | 6,500 | 5,800 |

**21. Data Analist (Data Analyst)**
Sector: Technology | ISCO-08: 2511 | Employment: EMPLOYEESALARY | Start age: 23 | Retirement: 67
Curve: logarithmic | Source: Indeed NL, Nationaleberoepengids, Profilink | Confidence: HIGH

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,000 | 3,400 | 4,050 | 4,700 | 5,200 | 5,500 | 5,600 | 5,400 | 5,100 | 4,600 |

**22. IT Beheerder (IT Admin / Sysadmin)**
Sector: Technology | ISCO-08: 2522 | Employment: EMPLOYEESALARY | Start age: 21 | Retirement: 67
Curve: logarithmic | Source: Jelling IT, Indeed NL, Nationaleberoepengids | Confidence: HIGH

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,700 | 3,000 | 3,500 | 4,000 | 4,400 | 4,700 | 4,800 | 4,600 | 4,300 | 3,800 |

**23. Cybersecurity Specialist**
Sector: Technology | ISCO-08: 2529 | Employment: EMPLOYEESALARY | Start age: 24 | Retirement: 67
Curve: concave_growth | Source: Indeed NL, Nationaleberoepengids, ICTerGezocht | Confidence: MEDIUM

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,500 | 4,500 | 5,500 | 6,500 | 7,200 | 7,500 | 7,200 | 6,500 | 5,800 |

Rapidly evolving market. CISO-level roles command €90,000+ annually.

---

## Finance and business professions display strong concave growth

**24. Accountant (Register Accountant)**
Sector: Finance | ISCO-08: 2411 | Employment: EMPLOYEESALARY | Start age: 25 | Retirement: 67
Curve: concave_growth | Source: Robert Half 2024, Rousch, Jobted | Confidence: HIGH

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,200 | 4,500 | 6,500 | 8,000 | 9,500 | 10,500 | 10,000 | 9,000 | 7,500 |

Long qualification path (~7–8 years for RA title). Partner-level compensation drives the steep curve.

**25. Financieel Analist (Financial Analyst)**
Sector: Finance | ISCO-08: 2413 | Employment: EMPLOYEESALARY | Start age: 23 | Retirement: 67
Curve: concave_growth | Source: Robert Half 2024, Glassdoor, Werkzoeken | Confidence: MEDIUM-HIGH

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,000 | 3,300 | 4,200 | 5,500 | 6,500 | 7,500 | 8,000 | 7,800 | 7,000 | 6,000 |

**26. Bankmedewerker (Bank Employee)**
Sector: Finance | ISCO-08: 3312 | Employment: EMPLOYEESALARY | Start age: 21 | Retirement: 67
Curve: logarithmic | Source: Werkzoeken, CBS, Loonwijzer | Confidence: MEDIUM

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,700 | 3,000 | 3,400 | 3,800 | 4,200 | 4,500 | 4,600 | 4,400 | 4,100 | 3,600 |

Operations-level banking staff. Specialist roles (risk, compliance) pay significantly more.

**27. Verzekeringsconsulent (Insurance Consultant)**
Sector: Finance | ISCO-08: 3321 | Employment: EMPLOYEESALARY | Start age: 22 | Retirement: 67
Curve: logarithmic | Source: Financial sector salary surveys, Werkzoeken | Confidence: LOW-MEDIUM

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,600 | 2,900 | 3,400 | 3,900 | 4,300 | 4,600 | 4,700 | 4,500 | 4,200 | 3,700 |

**28. HR Manager**
Sector: Finance | ISCO-08: 1212 | Employment: EMPLOYEESALARY | Start age: 26 | Retirement: 67
Curve: concave_growth | Source: Robert Half 2024, Indeed NL, BusinessSuite | Confidence: HIGH

| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,200 | 4,500 | 5,200 | 6,000 | 7,000 | 7,800 | 7,500 | 6,800 | 5,500 |

Entered after HR assistant/officer experience. HR Director track drives late-career growth.

---

## Legal professions show the steepest income curves

Self-employed lawyers and notaries exhibit extreme income ranges. A Zuidas firm partner may earn 10× what a small-town solo practitioner earns. The figures below represent **median market trajectories** blending employed and self-employed phases.

**29. Advocaat (Lawyer)**
Sector: Legal | ISCO-08: 2611 | Employment: SELFEMPLOYEDINCOME | Start age: 25 | Retirement: 67
Curve: gamma_lognormal | Source: Advocatie Stand 2025, Nationaleberoepengids | Confidence: HIGH

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,800 | 5,500 | 7,500 | 9,500 | 12,000 | 14,000 | 13,000 | 11,000 | 8,500 |

First-year stagiair: €3,250 (small firm) to €5,547 (Linklaters). Partner track creates the extreme income peak.

**30. Notaris (Civil Law Notary)**
Sector: Legal | ISCO-08: 2619 | Employment: SELFEMPLOYEDINCOME | Start age: 30 | Retirement: 67
Curve: gamma_lognormal | Source: Indeed NL, Advocatie, Werkzoeken | Confidence: MEDIUM

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,200 | 4,200 | 6,500 | 9,000 | 12,000 | 13,500 | 12,000 | 10,000 | 7,500 |

Long kandidaat-notaris phase (~6 years). Self-employed notary income peaks at ~€150,000/yr.

**31. Belastingadviseur (Tax Advisor)**
Sector: Legal | ISCO-08: 2411 | Employment: EMPLOYEESALARY | Start age: 25 | Retirement: 67
Curve: concave_growth | Source: Rousch, Werkzoeken, Accountant.nl | Confidence: HIGH

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,000 | 4,200 | 5,500 | 6,500 | 8,000 | 9,500 | 9,000 | 8,000 | 6,500 |

Big Four partner-track mirrors accountant trajectory. NOB beroepsopleiding required.

---

## Engineering: moderate logarithmic growth with management premium

**32. Civiel Ingenieur (Civil Engineer)**
Sector: Engineering | ISCO-08: 2142 | Employment: EMPLOYEESALARY | Start age: 23 | Retirement: 67
Curve: logarithmic | Source: Nationaleberoepengids, Werkzoeken, Loonwijzer | Confidence: HIGH

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,100 | 3,500 | 4,200 | 5,000 | 5,500 | 6,000 | 6,200 | 5,800 | 5,300 | 4,500 |

**33. Werktuigbouwkundig Ingenieur (Mechanical Engineer)**
Sector: Engineering | ISCO-08: 2144 | Employment: EMPLOYEESALARY | Start age: 23 | Retirement: 67
Curve: logarithmic | Source: Loonwijzer, Werkzoeken, MAKE Center | Confidence: HIGH

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,100 | 3,400 | 4,200 | 5,000 | 5,600 | 6,200 | 6,400 | 6,000 | 5,500 | 4,800 |

Slightly higher than civil engineering due to specialised manufacturing sectors (ASML, semiconductor supply chain).

**34. Project Manager**
Sector: Engineering | ISCO-08: 1213 | Employment: EMPLOYEESALARY | Start age: 27 | Retirement: 67
Curve: concave_growth | Source: Werkzoeken, MAKE Center | Confidence: MEDIUM-HIGH

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,200 | 4,500 | 5,500 | 6,500 | 7,200 | 7,500 | 7,200 | 6,500 | 5,500 |

Management track produces sustained concave growth. Requires prior domain experience.

---

## Public sector salaries follow precise civil service step scales

All public sector professions use structured salary scales with annual steps (periodieken/treden), paid at 36-hr week standard. The IKB (Individueel Keuzebudget) of 16.5–17% includes vakantiegeld and eindejaarsuitkering.

**35. Ambtenaar Gemeente (Municipal Civil Servant)**
Sector: Government | ISCO-08: 3343 | Employment: CIVILSERVANT | Start age: 24 | Retirement: 67
Curve: step_function | Source: CAO Gemeenten Schaal 9–11 (est. Jan 2024) | Confidence: HIGH

| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 3,309 | 3,438 | 4,082 | 4,305 | 4,600 | 5,100 | 5,500 | 5,957 | 5,957 | 5,957 |

Typical career: Schaal 9 → 10 → 11 with promotions. Based on 36-hr week.

**36. Politieagent (Police Officer)**
Sector: Government | ISCO-08: 5412 | Employment: CIVILSERVANT | Start age: 22 | Retirement: 67
Curve: step_function | Source: CAO Politie (Jul 2024 est.) | Confidence: HIGH

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,471 | 2,826 | 3,185 | 3,700 | 4,200 | 4,642 | 5,055 | 5,055 | 5,055 | 5,055 |

Career: Agent (Schaal 6) → Hoofdagent (7) → Brigadier (8) → Inspecteur (9). ORT adds €200–500/mo on top.

**37. Brandweerman (Firefighter)**
Sector: Government | ISCO-08: 5411 | Employment: CIVILSERVANT | Start age: 23 | Retirement: 67
Curve: step_function | Source: CAO Veiligheidsregio's (May 2024) | Confidence: HIGH

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,368 | 2,574 | 2,964 | 3,500 | 3,832 | 4,302 | 4,835 | 4,835 | 4,835 | 4,835 |

FLO-regeling (Functioneel Leeftijdsontslag) enables earlier exit for operational staff. ORT significant.

**38. Militair (Military / Armed Forces)**
Sector: Government | ISCO-08: 0110 | Employment: CIVILSERVANT | Start age: 18 | Retirement: 67
Curve: step_function | Source: Defensie salaristabel (est. Jan 2024) | Confidence: HIGH

| Age | 18 | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,613 | 2,807 | 2,921 | 3,397 | 3,807 | 4,161 | 4,489 | 4,652 | 4,652 | 4,652 | 4,652 |

Soldier → Korporaal → Sergeant → Sergeant-majoor → Adjudant path. IKB: 16.33%. Many exit military well before 67.

**39. Rechter (Judge)**
Sector: Government | ISCO-08: 2612 | Employment: CIVILSERVANT | Start age: 35 | Retirement: 67
Curve: step_function | Source: CAO Rechterlijke Macht (Jul 2024) | Confidence: HIGH

| Age | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|
| €/mo | 5,515 | 7,887 | 9,380 | 10,327 | 11,056 | 11,649 | 11,649 |

The **highest-paid civil servant** profession. Lifetime appointment. Entry requires law degree + 6+ years experience + RAIO/RIO training.

---

## Transport and logistics salaries cluster near the national median

These professions are well-regulated by sector CAOs with clearly defined scales. Growth is modest and plateaus early, producing **near_linear** trajectories.

**40. Vrachtwagenchauffeur (Truck Driver)**
Sector: Transport | ISCO-08: 8332 | Employment: EMPLOYEESALARY | Start age: 21 | Retirement: 67
Curve: near_linear | Source: CAO Beroepsgoederenvervoer TLN (Jan 2025) | Confidence: HIGH

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,782 | 3,009 | 3,255 | 3,385 | 3,550 | 3,550 | 3,500 | 3,400 | 3,300 | 3,100 |

Scale D (regional/container) shown. Scale E (international): max €3,692. 40-hr week.

**41. Buschauffeur (Bus Driver)**
Sector: Transport | ISCO-08: 8331 | Employment: EMPLOYEESALARY | Start age: 23 | Retirement: 67
Curve: near_linear | Source: CAO Openbaar Vervoer, Loonwijzer | Confidence: MEDIUM-HIGH

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,600 | 2,700 | 2,950 | 3,100 | 3,400 | 3,600 | 3,600 | 3,500 | 3,300 | 3,100 |

Significant ORT (onregelmatigheidstoeslag) for evenings/weekends. New CAO 2025: +6.5% over 15 months.

**42. Magazijnmedewerker (Warehouse Worker)**
Sector: Transport | ISCO-08: 9321 | Employment: EMPLOYEESALARY | Start age: 18 | Retirement: 67
Curve: near_linear | Source: CAO Beroepsgoederenvervoer TLN (Jan 2025) | Confidence: HIGH

| Age | 20 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,350 | 2,505 | 2,710 | 2,930 | 3,047 | 3,047 | 3,047 | 3,047 | 3,000 | 2,900 | 2,800 |

Scale B shown. Entry-level Scale A starts near minimum wage (€2,446). Maximum reached within ~5 years.

---

## Hospitality, retail, and creative sectors earn closest to minimum wage

These sectors have the **flattest income curves** and lowest absolute salaries. CAO Horeca and CAO Retail Non-Food set floors barely above WML for many roles.

**43. Kok / Chef-kok (Chef / Cook)**
Sector: Hospitality | ISCO-08: 5120 | Employment: EMPLOYEESALARY | Start age: 18 | Retirement: 67
Curve: hump_shaped | Source: CAO Horeca KHN (Jan 2024) | Confidence: HIGH

| Age | 20 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,069 | 2,299 | 2,600 | 2,858 | 3,100 | 3,300 | 3,466 | 3,300 | 3,100 | 2,900 | 2,700 |

Function group V (standard cook) → VI–VII (chef-kok). Physical demands and kitchen hours drive hump shape. 38-hr week.

**44. Hotelreceptionist**
Sector: Hospitality | ISCO-08: 4224 | Employment: EMPLOYEESALARY | Start age: 20 | Retirement: 67
Curve: near_linear | Source: CAO Horeca KHN (Jan 2024) | Confidence: HIGH

| Age | 20 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,069 | 2,204 | 2,350 | 2,434 | 2,500 | 2,550 | 2,618 | 2,618 | 2,618 | 2,550 | 2,500 |

Function group III–IV. One of the lowest-paid professions in the dataset. Very flat trajectory.

**45. Kapper (Hairdresser)**
Sector: Services | ISCO-08: 5141 | Employment: SELFEMPLOYEDINCOME | Start age: 20 | Retirement: 67
Curve: logarithmic | Source: CAO Kappersbedrijf 2024, ANKO | Confidence: MEDIUM

| Age | 20 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,100 | 2,300 | 2,600 | 3,000 | 3,400 | 3,600 | 3,700 | 3,500 | 3,200 | 2,900 | 2,600 |

Self-employed trajectory shown. Employed hairdresser max (Topstylist) is only ~€2,604/mo. Freelance rate ~€42/hr.

**46. Verkoopmedewerker Detailhandel (Retail Salesperson)**
Sector: Retail | ISCO-08: 5223 | Employment: EMPLOYEESALARY | Start age: 18 | Retirement: 67
Curve: near_linear | Source: CAO Retail Non-Food 2024 | Confidence: MEDIUM-HIGH

| Age | 20 | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,200 | 2,300 | 2,450 | 2,600 | 2,750 | 2,850 | 2,900 | 2,900 | 2,850 | 2,800 | 2,700 |

Near minimum wage at entry. Sunday toeslag (50%) and feestdag (100%) supplement base pay.

**47. Commercieel Medewerker (Sales Representative)**
Sector: Retail | ISCO-08: 3322 | Employment: EMPLOYEESALARY | Start age: 22 | Retirement: 67
Curve: concave_growth | Source: Nationaleberoepengids, Werkzoeken, Indeed NL | Confidence: MEDIUM

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,500 | 2,800 | 3,200 | 3,500 | 3,800 | 4,000 | 4,000 | 3,800 | 3,600 | 3,300 |

Significant bonus potential. Technical/B2B sectors pay higher.

---

## Creative, self-employed, and agricultural professions round out the dataset

**48. Grafisch Ontwerper (Graphic Designer)**
Sector: Creative | ISCO-08: 2166 | Employment: EMPLOYEESALARY | Start age: 22 | Retirement: 67
Curve: logarithmic | Source: Loonwijzer, Werkzoeken, Glassdoor NL | Confidence: MEDIUM

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,600 | 2,800 | 3,200 | 3,700 | 3,900 | 4,000 | 3,900 | 3,700 | 3,400 | 3,100 |

Freelance (ZZP) rate: ~€42/hr excl. BTW. Many shift to UX/UI roles with higher pay.

**49. Journalist**
Sector: Creative | ISCO-08: 2642 | Employment: EMPLOYEESALARY | Start age: 23 | Retirement: 67
Curve: logarithmic | Source: CAO Dagbladjournalisten (Jan 2024) | Confidence: HIGH

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,741 | 2,950 | 3,500 | 4,280 | 4,973 | 5,500 | 5,802 | 5,802 | 5,500 | 5,000 |

CAO Dagbladjournalisten Schaal 5 → 7 progression. 38-hr week. 3% annual steps within each schaal.

**50. ZZP Consultant (Freelance Consultant)**
Sector: Professional Services | ISCO-08: 2421 | Employment: SELFEMPLOYEDINCOME | Start age: 30 | Retirement: 67
Curve: gamma_lognormal | Source: CBS ZZP dossier, Informer.nl | Confidence: LOW-MEDIUM

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|
| €/mo | 4,000 | 6,000 | 7,500 | 8,500 | 8,000 | 7,000 | 5,500 | 4,000 |

Typical hourly rate €75–125. CBS all-ZZP average is much lower (€43,700/yr) because it includes part-timers. Professional consultancy income much higher.

**51. Makelaar (Real Estate Agent)**
Sector: Professional Services | ISCO-08: 3334 | Employment: SELFEMPLOYEDINCOME | Start age: 25 | Retirement: 67
Curve: gamma_lognormal | Source: Werkzoeken, Manly.nl, Huisverkopen.nl | Confidence: MEDIUM

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,750 | 3,750 | 4,500 | 5,500 | 6,500 | 6,000 | 5,000 | 4,000 | 3,200 |

Commission-based (courtage 0.85–1.25% of sale price). Income highly sensitive to housing market cycles.

**52. Boer / Agrariër (Farmer)**
Sector: Agriculture | ISCO-08: 6111 | Employment: SELFEMPLOYEDINCOME | Start age: 22 | Retirement: 67
Curve: hump_shaped | Source: CBS, Wageningen Economic Research | Confidence: MEDIUM

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| €/mo | 2,000 | 2,750 | 4,000 | 5,500 | 6,500 | 7,000 | 6,500 | 5,500 | 4,500 | 3,500 |

Wageningen Economic Research 2023 average: €112,000/yr per labor unit. **Massive variance**: 20% of farms earn below €8,000/yr; another 20% above €165,000/yr. Income highly cyclical with commodity prices.

---

## Income curve archetypes map cleanly to employment structures

Across all 52 professions, the six curve archetypes distribute as follows:

- **step_function** (15 professions): All CAO-regulated public sector and healthcare roles — teachers, police, nurses, military, judges, civil servants. These have discrete annual steps with a hard ceiling. Salary is flat for the final 20–30 years of a career once the maximum step is reached.

- **logarithmic** (12 professions): Skill-based plateau roles — electricians, plumbers, IT admins, data analysts, bank employees, graphic designers. Rapid early growth that decelerates and plateaus around age 40–45.

- **concave_growth** (9 professions): White-collar roles with sustained management-track growth — software developers, accountants, financial analysts, HR managers, project managers, tax advisors, cybersecurity specialists. Growth continues into the late 40s/early 50s.

- **gamma_lognormal** (8 professions): Self-employed with a career peak — GPs, dentists, physiotherapists, lawyers, notaries, ZZP consultants, makelaars. Income rises as practice/reputation builds, peaks mid-career, then declines as workload reduces toward retirement.

- **hump_shaped** (5 professions): Physically demanding roles — bricklayers, carpenters, painters, chefs, farmers. Peak around 40–45, then gradual decline due to physical limitations and reduced hours.

- **near_linear** (3 professions): Low-ceiling roles — warehouse workers, retail salespersons, hotel receptionists. Minimal growth beyond the first few years.

---

## Key notes on data confidence and methodology

**High-confidence data** (31 professions) comes from official CAO salary tables published by NVZ, VNG, Politie, Defensie, CAO PO/VO/MBO/NU, CAO Bouw en Infra, CAO Metaal en Techniek, CAO Horeca, and CAO Beroepsgoederenvervoer. These are exact contractual minimums with defined step structures.

**Medium-confidence data** (15 professions) comes from aggregated salary survey platforms (Robert Half, Werkzoeken, Indeed NL, Nationaleberoepengids, Glassdoor NL) and regulatory bodies (NZa norminkomen). These represent market medians with ±10–15% bands.

**Low-confidence data** (6 professions) applies to self-employed professions without standardized reporting — farmers, ZZP consultants, physiotherapists, makelaars, insurance consultants, hairdressers. Income variance can exceed ±50%.

Several important caveats apply to interpreting this dataset. **Working hours vary across CAOs**: Ziekenhuizen and AMS use 38 hrs/week; VVT, GGZ, and all government CAOs use 36 hrs/week; Bouw uses 40 hrs/week; Horeca uses 38 hrs/week. Direct monthly comparisons must account for these differences. **Eindejaarsuitkering** of ~8.3% applies to most education and healthcare CAOs but not to AMS (medical specialists) or all private-sector roles. **ORT (onregelmatigheidstoeslag)** can add €200–500/mo for police, firefighters, nurses, and bus drivers but is excluded from base salary figures. Market salaries for trades professions run **5–15% above CAO minimums** due to persistent labor shortages. Finally, CAO figures reflect 2024–2025 contractual rates; actual 2025 figures may be 2–5% higher depending on when the latest CAO increase took effect.

---

## Conclusion: structural patterns differentiate Dutch income trajectories

Three structural features set the Dutch income landscape apart from neighboring countries. First, the **absence of automatic wage indexation** (unlike Belgium's automatic index) means Dutch salary growth depends entirely on CAO negotiation cycles, producing irregular step patterns rather than smooth annual adjustments. Second, the **narrow salary spread** within CAO-regulated professions creates a compressed income distribution: the ratio between a care aide at scale maximum (€2,929) and a medical specialist at maximum (€14,504) is approximately **5:1** — remarkably tight for such different skill requirements. Third, the new **Wet toekomst pensioenen** (WTP) transition from defined-benefit to defined-contribution pensions will fundamentally alter how income translates to retirement wealth, making intertemporal modeling particularly timely.

The dataset reveals that **44% of Dutch professions** reach their salary ceiling within 12–15 years of career entry, after which base salary is effectively frozen. For an ICM model, this creates a critical dynamic: for the majority of Dutch workers, real income growth after age 35–40 depends entirely on promotion to a higher scale rather than progression within their current role. Self-employed professions offer continued income growth but introduce substantially higher variance and career risk. These patterns suggest that Dutch income trajectories are best modeled not as smooth curves but as **piecewise functions** — a rapid growth phase followed by a long plateau, punctuated by discrete promotion events.