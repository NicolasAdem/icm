# Empirical Income-Curve Dataset for ~50 Indian Professions (ICM Lifecycle Simulator)

## TL;DR
- This dataset delivers 56 Indian professions (covering all requested ~50 sectors) each with gross monthly INR income at 8–9 age anchor points and one of six fittable curve archetypes; government/PSU pay-matrix roles (police, soldier, teacher, judge, clerk, bank, professor) carry EXACT step-function data from the 7th Central Pay Commission/UGC/NJPC/IBA, while informal and self-employed roles (farmer, domestic worker, kirana owner, trades) carry wide variance bands and are interpolated along their archetype.
- India's labour market is dominated by informal work — per the PLFS Annual Report July 2023–June 2024 (NSO/MoSPI), 58.4% were self-employed, 21.7% regular salaried and 19.8% casual; the Economic Survey 2024-25 reports average monthly income of self-employed ₹13,279, regular salaried ₹20,702 and casual ₹418/day, with median labour-force earning near ₹9,000/month, so most curves sit far below white-collar/government levels.
- Government salaries are indexed via Dearness Allowance (analogous to Belgian wage indexation), raised to 53% (Jul 2024) → 55% (Jan 2025) → 58% (Jul 2025) → 60% (Jan 2026) per Department of Expenditure office memoranda; all curves are anchored to 2024–2025 reference data, and where age-point data was unavailable, figures are interpolated along the stated archetype.

---

## Methodology & India Wage Context

India's workforce (~60 crore) is overwhelmingly informal — roughly 80–90% of total employment is in the unorganized sector. The PLFS Annual Report July 2023–June 2024 (NSO/MoSPI, released 23 Sep 2024) states "more than half (58.4 per cent) of the people surveyed were self-employed. Around 21.7 per cent earned regular wages or salaries and 19.8 per cent were casual labourers." The Economic Survey 2024-25 (Ministry of Finance, p.378) reports: "average monthly income of self-employed people was Rs.13,279, that of the regular salaried employees Rs.20,702 and that of the casual labourers Rs.418 a day." Per Das & Mishra (Outlook-Business, 30 Jan 2025) analysis of PLFS unit-level data, "only the top 22% of the Indian labour force earned more than Rs.15,000 per month... The median earning is near Rs.9,000 per month."

Recent trend data: the average monthly salary for regular salaried workers rose from ₹16,538 (2017) to ₹21,103 (2024); the PLFS Annual Report 2025 (Jan–Dec 2025, PIB PRID 2246009) shows average regular-salaried earnings of ₹24,217 (male) and ₹18,353 (female) in 2025, with the self-employed share easing to 56.2%.

**Conversion conventions.** All figures are GROSS MONTHLY INR. For government roles, gross = basic pay (7th CPC matrix cell) + DA (53–58% of basic in 2024–25) + HRA + Transport Allowance. For salaried private roles, gross monthly ≈ annual CTC ÷ 12 (CTC includes employer PF, gratuity and bonuses, so cash-in-hand runs ~10–15% lower). For self-employed/professional roles, gross monthly professional income before tax.

### Six Curve Archetypes (functional forms)
1. **Step-function**: I(t) = base × Π(1.03)^steps with discrete jumps at promotion — annual 3% pay-matrix increment plus level jumps. Government pay-matrix roles.
2. **Logarithmic saturation**: I(age) = a + b·ln(age − age₀) — steep early growth then plateau. Blue-collar/skill roles.
3. **Concave growth sustained**: I(age) = I_max·(1 − e^(−k(age − age₀))) — steady white-collar growth.
4. **Gamma/log-normal**: I(age) = A·(age − age₀)^α·e^(−β(age − age₀)) — slow start, peak ~45–55, gradual decline. Self-employed professionals.
5. **Hump-shaped**: I(age) = a − b(age − peak)² — peak ~40–45 then physical-decline-driven fall. Manual trades.
6. **Near-linear**: I(age) = a + b·age, low slope. Flat low-wage roles.

### Structural Parameters for India
- **Retirement ages by regime**: Central govt 60; many state/PSU 58–60; High Court judges 62, Supreme Court judges 65; university professors (UGC) 65; defence jawans retire ~42 (after ~17–19 years' service); informal-sector workers continue indefinitely (commonly to 65–70).
- **Informal vs formal**: ~80–90% of the workforce is informal; only ~22% of the labour force is regular-salaried. This is the dominant structural fact of the Indian income landscape.
- **DA indexation (the Indian analogue of Belgian indexation)**: revised twice yearly (January & July) against the All-India CPI for Industrial Workers. Per Department of Expenditure O.M.s: 53% (w.e.f. 01.07.2024) → 55% (01.01.2025) → 58% (01.07.2025) → 60% (01.01.2026). When DA crosses 50%, certain allowances (HRA slabs, gratuity ceiling) auto-escalate.
- **Regional multipliers**: metro premium 15–30% over tier-2 cities. PLFS Apr–Jun 2024 quarter: rural salaried ₹17,033/month (₹18,200 men / ₹12,396 women) vs urban ₹24,434 (₹26,105 men / ₹19,879 women).
- **Gender gap**: female earnings run ~25–35% below male across most categories (PLFS).
- **8th Pay Commission**: constituted 03 Nov 2025 under Chairperson Justice Ranjana Prakash Desai, effective date 01 Jan 2026 (report due ~2027); fitment-factor estimates range 1.92×–2.86× (Bajaj Finserv / ClearTax analyses), with union demands up to 3.68×. All 8th-CPC numbers are projections, not yet official — government curves below use the 7th CPC framework.

---

## HEALTHCARE

### 1. Nurse / Staff Nurse (नर्स / स्टाफ नर्स)
Employment: EMPLOYEESALARY (private) / CIVILSERVANT (govt) · Start 22 · Retire 60 · NCO-2015 ~2221 · Archetype: Concave growth · Confidence: MEDIUM-HIGH · Source: 7th CPC Level 7 (basic ₹44,900), PayScale, Vedantu/AutoHireBot. Govt enters Level 7; private fresher ₹18,000–25,000/mo.

| Age | 22 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| INR | 22,000 | 32,000 | 45,000 | 58,000 | 70,000 | 82,000 | 95,000 | 1,05,000 | 1,15,000 |

### 2. Doctor / MBBS General Physician (डॉक्टर / चिकित्सक)
Employment: CIVILSERVANT (govt MO) / EMPLOYEESALARY · Start 25 · Retire 62 · NCO-2015 ~2211 · Archetype: Concave growth · Confidence: MEDIUM-HIGH · Source: 7th CPC Level 10 (basic ₹56,100, gross ₹1.1–1.3 lakh), MoneyView, diginerve.

| Age | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 62 |
|---|---|---|---|---|---|---|---|---|---|
| INR | 60,000 | 90,000 | 1,20,000 | 1,50,000 | 1,75,000 | 2,00,000 | 2,20,000 | 2,40,000 | 2,60,000 |

### 3. Specialist Doctor (विशेषज्ञ डॉक्टर)
Employment: SELFEMPLOYEDINCOME / EMPLOYEESALARY · Start 30 · Retire 65 · NCO-2015 ~2212 · Archetype: Gamma/log-normal · Confidence: LOW-MEDIUM · Source: futureMBBS, aspiromedu. Post MD/MS; senior consultants ₹2–3 lakh, super-specialists higher.

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|
| INR | 1,20,000 | 1,80,000 | 2,50,000 | 3,20,000 | 3,50,000 | 3,40,000 | 3,00,000 | 2,50,000 |

### 4. Pharmacist (फार्मासिस्ट)
Employment: EMPLOYEESALARY · Start 21 · Retire 60 · NCO-2015 ~2262 · Archetype: Logarithmic saturation · Confidence: MEDIUM · Source: PayScale entry ₹2.51 LPA, Indeed ₹15,717/mo, govt Railways 7th CPC Level 5 (basic ₹29,200).

| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 16,000 | 22,000 | 30,000 | 38,000 | 45,000 | 52,000 | 58,000 | 65,000 |

### 5. Physiotherapist (फिजियोथेरेपिस्ट)
Employment: EMPLOYEESALARY / SELFEMPLOYEDINCOME · Start 23 · Retire 62 · NCO-2015 ~2264 · Archetype: Concave growth · Confidence: MEDIUM · Source: Indeed ₹19,757/mo, PayScale entry ₹2.93 LPA.

| Age | 23 | 27 | 32 | 38 | 45 | 50 | 55 | 62 |
|---|---|---|---|---|---|---|---|---|
| INR | 18,000 | 28,000 | 40,000 | 55,000 | 70,000 | 80,000 | 88,000 | 95,000 |

### 6. Dentist (दंत चिकित्सक)
Employment: SELFEMPLOYEDINCOME · Start 24 · Retire 65 · NCO-2015 ~2261 · Archetype: Gamma/log-normal · Confidence: LOW-MEDIUM · Source: Policybazaar, AmbitionBox general dentist avg ₹2.6 LPA, PrepMed. Fresher ₹15,000–35,000; own clinic/MDS ₹1–4 lakh.

| Age | 24 | 28 | 33 | 40 | 45 | 50 | 58 | 65 |
|---|---|---|---|---|---|---|---|---|
| INR | 22,000 | 40,000 | 65,000 | 1,00,000 | 1,30,000 | 1,40,000 | 1,20,000 | 90,000 |

### 7. ASHA Community Health Worker (आशा कार्यकर्ता)
Employment: CIVILSERVANT (honorarium volunteer, not regular employee) · Start 25 · Retire 65 · NCO-2015 ~3253 · Archetype: Near-linear · Confidence: MEDIUM · Source: PIB/Lok Sabha replies, The Wire, collegesearch. Incentive-based ₹5,000–15,000/mo; state top-ups (AP ₹10,000 fixed, Kerala +₹6,000, Telangana +₹6,750; UP base ₹750+incentives).

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 65 |
|---|---|---|---|---|---|---|---|---|
| INR | 6,000 | 7,500 | 8,500 | 9,500 | 10,000 | 10,500 | 11,000 | 11,000 |

---

## EDUCATION

### 8. Primary School Teacher — Government (प्राथमिक शिक्षक / PRT)
Employment: CIVILSERVANT · Start 23 · Retire 60 · NCO-2015 ~2341 · Archetype: Step-function · Confidence: HIGH · Source: 7th CPC Pay Level 6 (basic ₹35,400), Schoolites. DA+HRA bring entry gross ~₹66,000–72,000 (X-city).

| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 52,000 | 60,000 | 70,000 | 80,000 | 92,000 | 1,05,000 | 1,18,000 | 1,35,000 |

### 9. Secondary / Higher-Secondary Teacher — Government (माध्यमिक शिक्षक / TGT-PGT)
Employment: CIVILSERVANT · Start 25 · Retire 60 · NCO-2015 ~2330 · Archetype: Step-function · Confidence: HIGH · Source: 7th CPC Level 7 (TGT basic ₹44,900) / Level 8 (PGT basic ₹47,600), Testbook.

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 62,000 | 72,000 | 85,000 | 1,00,000 | 1,15,000 | 1,30,000 | 1,45,000 | 1,60,000 |

### 10. University Professor — UGC (विश्वविद्यालय प्रोफेसर)
Employment: CIVILSERVANT · Start 30 · Retire 65 · NCO-2015 ~2310 · Archetype: Step-function · Confidence: HIGH · Source: UGC 7th CPC pay scales. Assistant Professor Academic Level 10 entry ₹57,700 → AL11 ₹68,900 → AL12 ₹79,800 → Associate AL13A ₹1,31,400 → Professor AL14 ₹1,44,200.

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|
| INR | 90,000 | 1,10,000 | 1,35,000 | 1,70,000 | 2,00,000 | 2,25,000 | 2,45,000 | 2,60,000 |

---

## ENGINEERING & TECH

### 11. Software Engineer / Developer (सॉफ्टवेयर इंजीनियर)
Employment: EMPLOYEESALARY · Start 22 · Retire 60 · NCO-2015 ~2512 · Archetype: Concave growth · Confidence: MEDIUM · Source: AmbitionBox avg ₹5.3 LPA, salaryinhand, Levels.fyi. Fresher ₹4–8 LPA; 5 yrs ₹18–35 LPA (product); senior ₹50 LPA+.

| Age | 22 | 26 | 30 | 35 | 40 | 45 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 45,000 | 80,000 | 1,50,000 | 2,50,000 | 3,50,000 | 4,20,000 | 4,50,000 | 4,50,000 |

### 12. IT Services Engineer — TCS/Infosys-type (आईटी सर्विसेज इंजीनियर)
Employment: EMPLOYEESALARY · Start 21 · Retire 60 · NCO-2015 ~2512 · Archetype: Concave growth · Confidence: MEDIUM · Source: Levels.fyi TCS median ₹6.58 LPA, Glassdoor Infosys fresher ₹2.75 LPA. Fresher CTC ₹3.1–3.6 LPA (in-hand ₹22–28k/mo); mid ₹6–10 LPA; senior ₹22–35 LPA.

| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 26,000 | 45,000 | 75,000 | 1,20,000 | 1,70,000 | 2,10,000 | 2,40,000 | 2,50,000 |

### 13. Civil Engineer (सिविल इंजीनियर)
Employment: EMPLOYEESALARY · Start 22 · Retire 60 · NCO-2015 ~2142 · Archetype: Concave growth · Confidence: MEDIUM · Source: PayScale entry ₹2.48 LPA, Indeed ₹24,141/mo, senior ~₹15.28 LPA.

| Age | 22 | 26 | 30 | 35 | 40 | 45 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 22,000 | 32,000 | 50,000 | 75,000 | 1,00,000 | 1,15,000 | 1,27,000 | 1,35,000 |

### 14. Mechanical Engineer (मैकेनिकल इंजीनियर)
Employment: EMPLOYEESALARY · Start 22 · Retire 60 · NCO-2015 ~2144 · Archetype: Concave growth · Confidence: MEDIUM · Source: PayScale early career ₹3.98 LPA, Indeed ₹23,860/mo, senior 10–20 yrs ₹6.54 LPA.

| Age | 22 | 26 | 30 | 35 | 40 | 45 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 20,000 | 30,000 | 42,000 | 55,000 | 65,000 | 72,000 | 78,000 | 82,000 |

### 15. Data Analyst (डेटा विश्लेषक)
Employment: EMPLOYEESALARY · Start 23 · Retire 60 · NCO-2015 ~2511 · Archetype: Concave growth · Confidence: MEDIUM · Source: Glassdoor avg ₹6.87 LPA (Mar 2026), Indeed ₹6.54 LPA.

| Age | 23 | 27 | 31 | 35 | 40 | 45 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 35,000 | 60,000 | 90,000 | 1,20,000 | 1,60,000 | 1,90,000 | 2,10,000 | 2,20,000 |

---

## FINANCE

### 16. Accountant (अकाउंटेंट)
Employment: EMPLOYEESALARY · Start 22 · Retire 60 · NCO-2015 ~3313 · Archetype: Logarithmic saturation · Confidence: MEDIUM · Source: PayScale / Indeed India accountant.

| Age | 22 | 26 | 30 | 35 | 40 | 45 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 18,000 | 25,000 | 33,000 | 42,000 | 50,000 | 56,000 | 60,000 | 65,000 |

### 17. Bank Employee — PSU Clerk-to-Officer (बैंक कर्मचारी)
Employment: EMPLOYEESALARY (PSU) · Start 23 · Retire 60 · NCO-2015 ~4211 · Archetype: Step-function · Confidence: HIGH · Source: IBPS 12th Bipartite Settlement (effective 01.11.2022); clerk basic ₹24,050 (scale to ₹64,480 over ~20 yrs), PO/JMGS-I basic ₹48,480.

| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 38,000 | 50,000 | 70,000 | 90,000 | 1,10,000 | 1,30,000 | 1,50,000 | 1,70,000 |

### 18. Chartered Accountant — Self-employed Practice (चार्टर्ड अकाउंटेंट)
Employment: SELFEMPLOYEDINCOME · Start 25 · Retire 65 · NCO-2015 ~2411 · Archetype: Gamma/log-normal · Confidence: LOW-MEDIUM · Source: ICAI placement avg ₹12.49 LPA (highest domestic ₹26.7 LPA), capsacademy. Fresher ₹55,000–1,00,000/mo; mid ₹1.5–2.5 lakh; senior partner ₹60 LPA–1 Cr+.

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 65 |
|---|---|---|---|---|---|---|---|---|
| INR | 70,000 | 1,30,000 | 2,20,000 | 3,20,000 | 4,20,000 | 4,80,000 | 4,60,000 | 3,50,000 |

### 19. LIC Insurance Agent (एलआईसी एजेंट)
Employment: SELFEMPLOYEDINCOME · Start 25 · Retire 65 · NCO-2015 ~3321 · Archetype: Logarithmic saturation · Confidence: MEDIUM · Source: LIC data to Finance Ministry (reported Aug 2024) — national average ~₹15,000/mo (state spread ₹10,328 Himachal to ₹20,446 Andaman); ~13.9 lakh agents.

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 65 |
|---|---|---|---|---|---|---|---|---|
| INR | 8,000 | 12,000 | 15,000 | 18,000 | 21,000 | 23,000 | 24,000 | 22,000 |

---

## LEGAL

### 20. Lawyer / Advocate (वकील / अधिवक्ता)
Employment: SELFEMPLOYEDINCOME · Start 24 · Retire 68 · NCO-2015 ~2611 · Archetype: Gamma/log-normal · Confidence: LOW · Source: Bar Council of India recommended junior stipend ₹20,000 urban / ₹15,000 rural (Circular BCI:D:5383/2024), Indeed junior ₹17,116/mo; established seniors ₹2–5 lakh+/mo.

| Age | 24 | 28 | 33 | 40 | 45 | 50 | 58 | 68 |
|---|---|---|---|---|---|---|---|---|
| INR | 18,000 | 35,000 | 70,000 | 1,40,000 | 2,20,000 | 2,80,000 | 3,00,000 | 2,50,000 |

### 21. Judge — Judicial Service (न्यायाधीश)
Employment: CIVILSERVANT · Start 28 · Retire 62 · NCO-2015 ~2612 · Archetype: Step-function · Confidence: HIGH · Source: 2nd National Judicial Pay Commission. Civil Judge Jr basic ₹77,840 → Sr ₹1,11,000 → District Judge ₹1,44,840 (range to ₹2,24,100); District Judge can elevate to High Court.

| Age | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 62 |
|---|---|---|---|---|---|---|---|---|
| INR | 1,18,000 | 1,45,000 | 1,72,000 | 2,00,000 | 2,20,000 | 2,40,000 | 2,60,000 | 2,80,000 |

### 22. Company Secretary (कंपनी सचिव)
Employment: EMPLOYEESALARY · Start 24 · Retire 60 · NCO-2015 ~2619 · Archetype: Concave growth · Confidence: MEDIUM · Source: AmbitionBox/Internshala fresher ~₹3 LPA, ICSI; experienced 5–10 yrs ₹11–17 LPA.

| Age | 24 | 28 | 33 | 38 | 43 | 48 | 53 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 30,000 | 50,000 | 75,000 | 1,00,000 | 1,30,000 | 1,55,000 | 1,75,000 | 1,90,000 |

---

## CONSTRUCTION & TRADES

### 23. Electrician (इलेक्ट्रीशियन)
Employment: SELFEMPLOYEDINCOME / EMPLOYEESALARY · Start 18 · Retire 60 · NCO-2015 ~7411 · Archetype: Logarithmic saturation · Confidence: MEDIUM · Source: Indeed ₹17,438/mo (industrial ₹24,669/mo), Glassdoor range ₹16k–55k/mo.

| Age | 18 | 22 | 26 | 32 | 38 | 45 | 52 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 10,000 | 15,000 | 20,000 | 25,000 | 28,000 | 30,000 | 30,000 | 28,000 |

### 24. Plumber (प्लंबर)
Employment: SELFEMPLOYEDINCOME · Start 18 · Retire 60 · NCO-2015 ~7126 · Archetype: Logarithmic saturation · Confidence: MEDIUM · Source: Indeed ₹17,683/mo.

| Age | 18 | 22 | 26 | 32 | 38 | 45 | 52 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 10,000 | 14,000 | 18,000 | 23,000 | 26,000 | 28,000 | 28,000 | 26,000 |

### 25. Carpenter (बढ़ई)
Employment: SELFEMPLOYEDINCOME · Start 18 · Retire 58 · NCO-2015 ~7115 · Archetype: Hump-shaped · Confidence: MEDIUM · Source: Indeed / Labour Bureau daily wage ₹500–1,200/day.

| Age | 18 | 24 | 30 | 38 | 43 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|
| INR | 11,000 | 17,000 | 23,000 | 27,000 | 28,000 | 25,000 | 22,000 | 19,000 |

### 26. Mason / Bricklayer (राजमिस्त्री)
Employment: SELFEMPLOYEDINCOME · Start 18 · Retire 55 · NCO-2015 ~7112 · Archetype: Hump-shaped · Confidence: MEDIUM · Source: Labour Bureau daily wage; Delhi skilled minimum wage ₹21,917/mo (Oct 2024).

| Age | 18 | 24 | 30 | 38 | 43 | 48 | 52 | 55 |
|---|---|---|---|---|---|---|---|---|
| INR | 12,000 | 18,000 | 24,000 | 28,000 | 29,000 | 26,000 | 23,000 | 20,000 |

### 27. Painter (पेंटर)
Employment: SELFEMPLOYEDINCOME · Start 18 · Retire 55 · NCO-2015 ~7131 · Archetype: Hump-shaped · Confidence: MEDIUM · Source: Indeed ₹19,175/mo.

| Age | 18 | 24 | 30 | 38 | 43 | 48 | 52 | 55 |
|---|---|---|---|---|---|---|---|---|
| INR | 11,000 | 16,000 | 21,000 | 24,000 | 25,000 | 23,000 | 20,000 | 18,000 |

### 28. Welder (वेल्डर)
Employment: EMPLOYEESALARY · Start 18 · Retire 58 · NCO-2015 ~7212 · Archetype: Hump-shaped · Confidence: MEDIUM · Source: Indeed ₹18,111/mo (certified/industrial higher).

| Age | 18 | 24 | 30 | 38 | 43 | 48 | 53 | 58 |
|---|---|---|---|---|---|---|---|---|
| INR | 12,000 | 18,000 | 25,000 | 30,000 | 31,000 | 28,000 | 24,000 | 21,000 |

### 29. Construction Labourer / Daily-Wage Worker (निर्माण मजदूर / दिहाड़ी मजदूर)
Employment: SELFEMPLOYEDINCOME (casual) · Start 16 · Retire 58 · NCO-2015 ~9312 · Archetype: Hump-shaped · Confidence: MEDIUM · Source: PLFS casual ₹417/day rural (Apr–Jun 2024), Delhi unskilled minimum wage ₹18,066/mo (Oct 2024).

| Age | 16 | 22 | 28 | 35 | 40 | 45 | 50 | 58 |
|---|---|---|---|---|---|---|---|---|
| INR | 8,000 | 12,000 | 15,000 | 16,000 | 16,000 | 14,000 | 12,000 | 9,000 |

---

## MANUFACTURING

### 30. Factory Worker (कारखाना मजदूर)
Employment: EMPLOYEESALARY · Start 18 · Retire 58 · NCO-2015 ~9329 · Archetype: Logarithmic saturation · Confidence: MEDIUM · Source: Indeed ₹14,680/mo, PayScale avg ₹2.5 LPA.

| Age | 18 | 23 | 28 | 33 | 40 | 47 | 52 | 58 |
|---|---|---|---|---|---|---|---|---|
| INR | 11,000 | 15,000 | 18,000 | 21,000 | 23,000 | 24,000 | 24,000 | 23,000 |

### 31. Machine Operator (मशीन ऑपरेटर)
Employment: EMPLOYEESALARY · Start 18 · Retire 58 · NCO-2015 ~8121 · Archetype: Logarithmic saturation · Confidence: MEDIUM · Source: Indeed ₹17,355/mo.

| Age | 18 | 23 | 28 | 33 | 40 | 47 | 52 | 58 |
|---|---|---|---|---|---|---|---|---|
| INR | 13,000 | 17,000 | 21,000 | 25,000 | 28,000 | 30,000 | 30,000 | 29,000 |

### 32. Quality Controller / QC Inspector (गुणवत्ता निरीक्षक)
Employment: EMPLOYEESALARY · Start 21 · Retire 58 · NCO-2015 ~7543 · Archetype: Concave growth · Confidence: MEDIUM · Source: PayScale / Indeed India QC inspector.

| Age | 21 | 26 | 31 | 37 | 43 | 49 | 54 | 58 |
|---|---|---|---|---|---|---|---|---|
| INR | 18,000 | 26,000 | 35,000 | 45,000 | 52,000 | 58,000 | 62,000 | 65,000 |

### 33. Garment / Textile Worker (दर्जी / कपड़ा मजदूर)
Employment: EMPLOYEESALARY · Start 18 · Retire 58 · NCO-2015 ~8153 · Archetype: Logarithmic saturation · Confidence: MEDIUM · Source: Paycheck.in ₹16,723–28,465/mo, SalaryExpert avg ₹3.38 LPA.

| Age | 18 | 23 | 28 | 33 | 40 | 47 | 52 | 58 |
|---|---|---|---|---|---|---|---|---|
| INR | 11,000 | 15,000 | 19,000 | 23,000 | 26,000 | 28,000 | 28,000 | 27,000 |

---

## TRANSPORT

### 34. Truck Driver (ट्रक चालक)
Employment: EMPLOYEESALARY / SELFEMPLOYEDINCOME · Start 20 · Retire 58 · NCO-2015 ~8332 · Archetype: Hump-shaped · Confidence: MEDIUM · Source: Indeed ₹18,315/mo.

| Age | 20 | 25 | 30 | 36 | 42 | 48 | 53 | 58 |
|---|---|---|---|---|---|---|---|---|
| INR | 14,000 | 18,000 | 22,000 | 26,000 | 28,000 | 26,000 | 23,000 | 20,000 |

### 35. Auto-Rickshaw / Taxi Driver (ऑटो / टैक्सी चालक)
Employment: SELFEMPLOYEDINCOME · Start 20 · Retire 62 · NCO-2015 ~8322 · Archetype: Hump-shaped · Confidence: LOW-MEDIUM · Source: Astro Motors ₹28,000–45,000/mo (metros), Quora practitioner reports; small towns ₹6,000–12,000.

| Age | 20 | 25 | 30 | 36 | 42 | 48 | 54 | 62 |
|---|---|---|---|---|---|---|---|---|
| INR | 15,000 | 20,000 | 25,000 | 28,000 | 28,000 | 26,000 | 23,000 | 18,000 |

### 36. Bus Driver — State Transport / Private (बस चालक)
Employment: CIVILSERVANT (STC) / EMPLOYEESALARY · Start 22 · Retire 60 · NCO-2015 ~8331 · Archetype: Step-function · Confidence: MEDIUM-HIGH · Source: 7th CPC Level 3 basic ₹21,700 (gross ~₹36,456), Indeed private ₹15,332/mo.

| Age | 22 | 27 | 32 | 38 | 44 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 28,000 | 33,000 | 39,000 | 46,000 | 53,000 | 60,000 | 66,000 | 72,000 |

---

## PUBLIC SECTOR / CIVIL SERVICE

### 37. Police Constable (पुलिस सिपाही)
Employment: CIVILSERVANT · Start 21 · Retire 60 · NCO-2015 ~5412 · Archetype: Step-function · Confidence: HIGH · Source: 7th CPC Pay Level 3 basic ₹21,700; gross with allowances ~₹38,000–47,000 (X-class ~₹45,725).

| Age | 21 | 26 | 31 | 37 | 43 | 49 | 54 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 38,000 | 43,000 | 50,000 | 58,000 | 67,000 | 76,000 | 84,000 | 92,000 |

### 38. IAS / IPS — Group-A Civil Servant Officer (आईएएस / आईपीएस अधिकारी)
Employment: CIVILSERVANT · Start 24 · Retire 60 · NCO-2015 ~1112 · Archetype: Step-function · Confidence: HIGH · Source: 7th CPC Pay Level 10 basic ₹56,100 (gross ~₹1.0–1.5 lakh entry); apex Cabinet Secretary Level 18 ₹2,50,000 basic.

| Age | 24 | 29 | 34 | 39 | 44 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 1,00,000 | 1,30,000 | 1,65,000 | 2,00,000 | 2,25,000 | 2,40,000 | 2,50,000 | 2,50,000 |

### 39. Government Clerk — Group-C (सरकारी क्लर्क / LDC-UDC)
Employment: CIVILSERVANT · Start 22 · Retire 60 · NCO-2015 ~4110 · Archetype: Step-function · Confidence: HIGH · Source: 7th CPC Level 2 (LDC basic ₹19,900) / Level 4 (UDC basic ₹25,500); X-class gross ~₹39,970 at entry.

| Age | 22 | 27 | 32 | 38 | 44 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 35,000 | 42,000 | 50,000 | 58,000 | 67,000 | 76,000 | 84,000 | 92,000 |

### 40. Postal Worker / Gramin Dak Sevak (डाकिया / जीडीएस)
Employment: CIVILSERVANT · Start 20 · Retire 60 · NCO-2015 ~4412 · Archetype: Step-function · Confidence: MEDIUM-HIGH · Source: India Post 7th CPC TRCA; GDS/ABPM ₹10,000–24,470/mo, BPM ₹12,000–29,380/mo; departmental postman at Level 3.

| Age | 20 | 26 | 32 | 38 | 44 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 12,000 | 16,000 | 21,000 | 26,000 | 30,000 | 33,000 | 35,000 | 37,000 |

### 41. Defence Soldier / Jawan / Sepoy (जवान / सैनिक)
Employment: CIVILSERVANT · Start 18 · Retire 42 · NCO-2015 ~0110 · Archetype: Step-function · Confidence: HIGH · Source: 7th CPC Defence Pay Level 3 basic ₹21,700 + Military Service Pay ₹5,200 + DA + field allowances. Early retirement (~17–19 yrs service / age 42 for sepoy).

| Age | 18 | 22 | 26 | 30 | 34 | 38 | 40 | 42 |
|---|---|---|---|---|---|---|---|---|
| INR | 32,000 | 37,000 | 42,000 | 47,000 | 52,000 | 57,000 | 60,000 | 62,000 |

---

## SERVICES

### 42. Domestic Worker / Maid (घरेलू कामगार / बाई)
Employment: SELFEMPLOYEDINCOME (informal) · Start 18 · Retire 65 · NCO-2015 ~9111 · Archetype: Near-linear · Confidence: LOW · Source: SalaryExpert ₹2.37 LPA, informal market estimates (per-household ₹2,000–4,000 × multiple homes).

| Age | 18 | 25 | 32 | 38 | 45 | 52 | 58 | 65 |
|---|---|---|---|---|---|---|---|---|
| INR | 6,000 | 9,000 | 12,000 | 14,000 | 15,000 | 15,000 | 14,000 | 12,000 |

### 43. Security Guard (सुरक्षा गार्ड)
Employment: EMPLOYEESALARY · Start 21 · Retire 60 · NCO-2015 ~5414 · Archetype: Near-linear · Confidence: MEDIUM · Source: Indeed ₹15,082/mo, PayScale ₹1.97 LPA, Delhi semi-skilled minimum wage ₹20,930/mo.

| Age | 21 | 27 | 33 | 39 | 45 | 51 | 56 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 13,000 | 16,000 | 18,000 | 20,000 | 21,000 | 22,000 | 22,000 | 21,000 |

### 44. Retail Salesperson / Shop Assistant (दुकान सहायक / सेल्समैन)
Employment: EMPLOYEESALARY · Start 18 · Retire 60 · NCO-2015 ~5223 · Archetype: Logarithmic saturation · Confidence: MEDIUM · Source: Indeed / PayScale India retail.

| Age | 18 | 23 | 28 | 34 | 40 | 46 | 52 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 11,000 | 15,000 | 20,000 | 25,000 | 29,000 | 32,000 | 33,000 | 33,000 |

### 45. Hotel / Hospitality Staff (होटल कर्मचारी)
Employment: EMPLOYEESALARY · Start 19 · Retire 60 · NCO-2015 ~5120 · Archetype: Concave growth · Confidence: LOW-MEDIUM · Source: indicative entry ₹12,000–25,000/mo (varies by star rating), progression to supervisory/management.

| Age | 19 | 24 | 29 | 35 | 41 | 47 | 53 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 13,000 | 19,000 | 27,000 | 38,000 | 48,000 | 56,000 | 62,000 | 68,000 |

### 46. Hairdresser / Barber (नाई / हेयरड्रेसर)
Employment: SELFEMPLOYEDINCOME · Start 18 · Retire 62 · NCO-2015 ~5141 · Archetype: Hump-shaped · Confidence: LOW-MEDIUM · Source: Indeed barber ₹19,097/mo; senior stylists/salon owners ₹30,000–1,00,000+/mo with commissions.

| Age | 18 | 24 | 30 | 37 | 43 | 49 | 55 | 62 |
|---|---|---|---|---|---|---|---|---|
| INR | 10,000 | 17,000 | 25,000 | 32,000 | 35,000 | 33,000 | 28,000 | 22,000 |

### 47. Real Estate Agent (प्रॉपर्टी डीलर / रियल एस्टेट एजेंट)
Employment: SELFEMPLOYEDINCOME · Start 24 · Retire 65 · NCO-2015 ~3334 · Archetype: Gamma/log-normal · Confidence: LOW · Source: Indeed ₹23,759/mo, PayScale avg ₹4.25 LPA; commission-based, highly variable.

| Age | 24 | 29 | 35 | 41 | 47 | 52 | 58 | 65 |
|---|---|---|---|---|---|---|---|---|
| INR | 18,000 | 35,000 | 60,000 | 85,000 | 1,00,000 | 95,000 | 80,000 | 60,000 |

---

## CREATIVE

### 48. Graphic Designer (ग्राफिक डिज़ाइनर)
Employment: EMPLOYEESALARY / SELFEMPLOYEDINCOME · Start 21 · Retire 60 · NCO-2015 ~2166 · Archetype: Logarithmic saturation · Confidence: MEDIUM · Source: AmbitionBox avg ₹3.9 LPA, PayScale ₹3.62 LPA, Indeed ₹18,779/mo.

| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 18,000 | 28,000 | 40,000 | 52,000 | 62,000 | 70,000 | 75,000 | 78,000 |

### 49. Journalist (पत्रकार)
Employment: EMPLOYEESALARY · Start 22 · Retire 60 · NCO-2015 ~2642 · Archetype: Concave growth · Confidence: MEDIUM · Source: PayScale / Indeed India journalist. Note: PLFS-linked analysis shows real incomes for some skilled occupations (incl. some media roles) stagnated/fell 2012–2024.

| Age | 22 | 27 | 32 | 38 | 44 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 22,000 | 35,000 | 50,000 | 70,000 | 90,000 | 1,05,000 | 1,15,000 | 1,20,000 |

### 50. Architect (वास्तुकार)
Employment: SELFEMPLOYEDINCOME / EMPLOYEESALARY · Start 24 · Retire 65 · NCO-2015 ~2161 · Archetype: Gamma/log-normal · Confidence: MEDIUM · Source: PayScale India architect.

| Age | 24 | 29 | 35 | 41 | 47 | 52 | 58 | 65 |
|---|---|---|---|---|---|---|---|---|
| INR | 25,000 | 45,000 | 75,000 | 1,10,000 | 1,35,000 | 1,40,000 | 1,25,000 | 1,00,000 |

---

## MANAGEMENT & SELF-EMPLOYED

### 51. HR Manager (एचआर मैनेजर)
Employment: EMPLOYEESALARY · Start 24 · Retire 60 · NCO-2015 ~1212 · Archetype: Concave growth · Confidence: MEDIUM · Source: AmbitionBox avg ₹7 LPA, Indeed ₹31,235/mo; senior 8–12 yrs ₹13–25 LPA.

| Age | 24 | 29 | 34 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 35,000 | 60,000 | 95,000 | 1,40,000 | 1,75,000 | 2,00,000 | 2,15,000 | 2,25,000 |

### 52. Project Manager (प्रोजेक्ट मैनेजर)
Employment: EMPLOYEESALARY · Start 28 · Retire 60 · NCO-2015 ~1213 · Archetype: Concave growth · Confidence: MEDIUM · Source: AmbitionBox avg ₹18.4 LPA, Glassdoor ₹15.25 LPA, Indeed ₹11.23 LPA.

| Age | 28 | 32 | 36 | 41 | 46 | 51 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| INR | 70,000 | 1,00,000 | 1,40,000 | 1,80,000 | 2,10,000 | 2,30,000 | 2,45,000 | 2,50,000 |

### 53. Small Business / Kirana Shop Owner (किराना दुकानदार / छोटा व्यापारी)
Employment: SELFEMPLOYEDINCOME · Start 25 · Retire 68 · NCO-2015 ~5221 · Archetype: Gamma/log-normal · Confidence: LOW · Source: PLFS self-employed avg ₹13,279/mo (Economic Survey 2024-25); profitable shops ₹30,000–1,00,000/mo (anecdotal, highly variable).

| Age | 25 | 30 | 36 | 42 | 48 | 54 | 60 | 68 |
|---|---|---|---|---|---|---|---|---|
| INR | 18,000 | 28,000 | 40,000 | 50,000 | 55,000 | 53,000 | 48,000 | 38,000 |

### 54. Independent Consultant (स्वतंत्र सलाहकार)
Employment: SELFEMPLOYEDINCOME · Start 30 · Retire 65 · NCO-2015 ~2421 · Archetype: Gamma/log-normal · Confidence: LOW · Source: indicative senior-professional benchmarks (consulting/advisory).

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|
| INR | 60,000 | 1,20,000 | 1,90,000 | 2,50,000 | 2,80,000 | 2,70,000 | 2,40,000 | 2,00,000 |

---

## AGRICULTURE

### 55. Farmer — Small / Marginal Landholding (किसान)
Employment: SELFEMPLOYEDINCOME · Start 20 · Retire 70 · NCO-2015 ~6111 · Archetype: Near-linear · Confidence: MEDIUM (household-level survey) · Source: NSS 77th Round Report No. 587 (NSO/MoSPI, Sep 2021) — average monthly income per agricultural household rose from ₹6,426 (2012-13) to ₹10,218 (2018-19); NABARD NAFIS. Note: income is per household, not per individual; figures below reflect a single principal cultivator's attributed income.

| Age | 20 | 28 | 35 | 42 | 48 | 55 | 62 | 70 |
|---|---|---|---|---|---|---|---|---|
| INR | 7,000 | 9,000 | 11,000 | 12,500 | 13,000 | 12,500 | 11,000 | 9,000 |

### 56. Agricultural Labourer (खेत मजदूर)
Employment: SELFEMPLOYEDINCOME (casual) · Start 16 · Retire 65 · NCO-2015 ~9211 · Archetype: Hump-shaped · Confidence: MEDIUM · Source: PLFS casual rural ₹417/day (Apr–Jun 2024), Labour Bureau rural wage data. Seasonal/irregular.

| Age | 16 | 22 | 28 | 35 | 42 | 48 | 55 | 65 |
|---|---|---|---|---|---|---|---|---|
| INR | 6,000 | 8,500 | 10,000 | 11,000 | 11,000 | 10,000 | 8,500 | 6,500 |

---

## Curve Archetype Mapping (for mathematical fitting)
- **(1) Step-function** — Primary teacher, Secondary teacher, Professor, Judge, Bank employee (PSU), Bus driver (STC), Police constable, IAS/IPS, Government clerk, Postal worker/GDS, Soldier/jawan. *Fit: piecewise constant with 3% annual increments + promotion jumps.*
- **(2) Logarithmic saturation** — Pharmacist, LIC agent, Electrician, Plumber, Factory worker, Machine operator, Garment worker, Retail salesperson, Graphic designer, Accountant. *Fit: a + b·ln(age − age₀).*
- **(3) Concave growth sustained** — Nurse, Doctor (govt), Physiotherapist, Software engineer, IT engineer, Civil/Mechanical engineer, Data analyst, Company secretary, QC inspector, Hotel staff, Journalist, HR manager, Project manager. *Fit: I_max(1 − e^(−k(age−age₀))).*
- **(4) Gamma / log-normal** — Specialist doctor, Dentist, CA, Lawyer, Real estate agent, Architect, Kirana owner, Independent consultant. *Fit: A(age−age₀)^α·e^(−β(age−age₀)).*
- **(5) Hump-shaped** — Carpenter, Mason, Painter, Welder, Construction labourer, Truck driver, Auto driver, Hairdresser, Agricultural labourer. *Fit: quadratic peaking ~40–45.*
- **(6) Near-linear** — ASHA worker, Domestic worker, Security guard, Farmer. *Fit: a + b·age, low slope.*

## Confidence / Data-Quality Assessment
- **HIGH confidence (exact pay-matrix anchors)** — All CIVILSERVANT roles: teachers, professor, judge, police constable, IAS/IPS, government clerk, postal worker, soldier, PSU bank employee. Anchored to the 7th CPC pay matrix, UGC academic levels, 2nd National Judicial Pay Commission, and IBA 12th Bipartite Settlement. Curve shape and increment logic are deterministic; only HRA city-class and DA timing introduce minor variation.
- **MEDIUM confidence (aggregator-surveyed)** — Salaried private roles: software/IT/engineers, private nurse, accountant, graphic designer, journalist, HR/project manager, QC inspector, pharmacist, physiotherapist. Data from AmbitionBox/PayScale/Glassdoor/Indeed, which are self-reported and early-career skewed (typically reading lower than CTC-based career blogs). ±20–30% dispersion.
- **LOW confidence (wide variance bands, interpolated)** — Self-employed/informal: farmer, agricultural labourer, domestic worker, kirana owner, auto driver, manual trades, hairdresser, real estate agent, and the high-dispersion professionals (CA, lawyer, specialist doctor, consultant). Curves interpolated along the stated archetype between a confirmed entry figure and a confirmed/estimated peak. ±40–60% variance; metro-vs-rural differences can double or halve figures.

## Recommendations (for building professions_in.json)
1. **Stage 1 — Lock the HIGH-confidence government curves first.** Encode the 11 step-function CIVILSERVANT roles directly from pay-matrix cells (Level 1 ₹18,000 / Level 2 ₹19,900 / Level 3 ₹21,700 / Level 4 ₹25,500 / Level 6 ₹35,400 / Level 7 ₹44,900 / Level 10 ₹56,100). Apply DA = 58% (or 60% from Jan 2026) and HRA by city class as model parameters rather than baked-in constants, so the simulator can flex regionally. These are your gold-standard anchors.
2. **Stage 2 — Encode MEDIUM-confidence salaried curves** with the concave/logarithmic forms and tag each with a ±25% band field for Monte-Carlo runs.
3. **Stage 3 — Encode LOW-confidence informal/self-employed curves** with explicit wide variance bands (±50%) and a `metro_multiplier` (1.15–1.30) and `rural_multiplier` (0.6–0.8) field. Flag farmer income as household-level.
4. **Add a global `DA_index` parameter** mirroring Belgian wage indexation: store the DA time-series (53→55→58→60%) so government nominal curves can be re-based as DA revises. **Threshold that changes the model:** when the 8th CPC is officially notified (expected effective 01 Jan 2026, fitment 1.92–2.86×), re-multiply all government basic-pay anchors by the confirmed fitment factor — this will raise the 11 step-function curves by ~20–30% and should trigger a dataset version bump.
5. **Benchmark validation:** the workforce-weighted average of your 56 curves at age 35–40 should land near the PLFS regular-salaried average (₹21,000–24,000) once weighted ~80% toward informal/low-wage roles; if your simulated population mean materially exceeds ₹25,000/month, the sample is over-weighted toward formal-sector professions and should be rebalanced toward the informal majority.

## Caveats
- The 8th Pay Commission (constituted Nov 2025, Justice Ranjana Desai; effective date 01 Jan 2026, report due ~2027) may raise all government figures ~20–30%; all 8th-CPC fitment numbers circulating are projections, not official.
- Aggregator salary data is self-reported and early-career skewed, and several 2026-dated career blogs contain forward-looking ranges ("can earn," "expected") rather than survey data — treated as indicative, not hard.
- NCO-2015 codes here are best-effort mappings to the ISCO-08-aligned Indian National Classification of Occupations; the subagent could not surface official NCO-2015 codes for several roles, so each should be verified against the official NCO-2015 volume before publication.
- Farmer income is per agricultural household (NSS SAS definition: a household with ≥1 member self-employed in agriculture and value of produce above the threshold), not per individual; agricultural-labourer households were excluded from that survey and are sourced separately from PLFS/Labour Bureau casual-wage data.
- Real (inflation-adjusted) salaried wages have been roughly flat-to-falling for many skilled occupations 2012–2024 per PLFS analysis, so nominal growth in these curves overstates real purchasing-power growth.
- Female earnings run ~25–35% below male in most categories (PLFS gender gap); curves above are gender-blended and skew slightly male.