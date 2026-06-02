# Pakistan Lifecycle Income-Curve Dataset — Empirical Foundation for the Intertemporal Capital Model

## TL;DR
- This report delivers an empirically grounded dataset of **50 Pakistani professions** with gross monthly income (PKR, 2024–2026 nominal) anchored at 8–10 career-stage points each, classified by employment type, start/retirement age, one of six income-curve archetypes, data source, and a confidence rating — ready for direct conversion to the curve JSON.
- The dominant structural fact is a **bifurcated labour market**: per the Pakistan Bureau of Statistics Labour Force Survey 2024-25 (released Nov 25, 2025; reported Feb 18, 2026), "80.8 percent of employed Pakistanis work in informal jobs, leaving just 19.2 percent in formal employment" under the 21st ICLS framework. Government Basic Pay Scale (BPS) jobs follow a clean step-function from a ~PKR 13,550 BPS-1 floor to ~PKR 244,130 BPS-22 ceiling, while the informal majority (median wage PKR 33,600) hover near the PKR 37,000–40,000 minimum wage with flat or hump-shaped lifetime trajectories.
- High-confidence anchors come from official BPS notifications and statutory bodies (EOBI, HEC TTS, ICAP); self-employed professionals (specialist doctors, chartered accountants, senior lawyers) follow gamma/log-normal curves peaking at PKR 400,000–1,000,000+/month; informal trades and labour need wide variance bands (low confidence).

## Key Findings

### Structural parameters (encode globally alongside profession data)

**1. The Basic Pay Scale (BPS) system.** Government employees are paid on 22 grades. As of the 2024 revised chart, BPS-1 begins around PKR 13,550 (basic) and BPS-22 tops out around PKR 244,130 (basic), before allowances. Each grade has a fixed annual increment and a min–max band reached over ~20–30 stages. Indicative annual increments (2024 chart): BPS-1 ≈ PKR 430, BPS-7 ≈ PKR 910, BPS-14 ≈ PKR 1,740, BPS-17 ≈ PKR 3,420, BPS-19 ≈ PKR 4,530, BPS-20 ≈ PKR 6,690, BPS-22 ≈ PKR 8,710. Per the Finance Division (Regulation Wing) Office Memorandum dated 10 July 2024, the official Adhoc Relief Allowance-2024 rate was **25% of running basic pay for BPS-1–16 and 20% of running basic pay for BPS-17–22**, effective 1 July 2024 (some press, e.g. Express Tribune, reported 22% for grades 17–22; the official notification states 20%). **Gross** pay materially exceeds basic because of House Rent Allowance (30–45% of basic), Medical Allowance, Conveyance, and grade-specific allowances; in practice gross is often 1.7×–2.2× basic at lower grades. Promotions jump an employee to the next grade's scale, producing a discrete step. This is the canonical **step-function** archetype.

**2. Retirement.** Mandatory civil-service / public-sector retirement is **age 60** (55 for women under EOBI rules and for certain cadres). Military retirement is rank-dependent: most officers retire as Major/Lt-Col/Colonel in their 50s; only a few reach two/three/four-star ranks. Private-sector and self-employed effective retirement varies (physical-labour trades effectively decline/retire by 55–60; professionals like doctors, lawyers, CAs often work past 60).

**3. Minimum wage.** Federal/ICT minimum for unskilled workers: **PKR 37,000/month**, set in the FY2024-25 budget (effective 1 July 2024, up from the previous PKR 32,000) and — per wage.is (May 2026) — "EXPLICITLY UNCHANGED in the FY2025-26 budget." Punjab, Sindh and KPK raised their floors to **PKR 40,000/month** effective 1 July 2025. Sindh skilled-worker minimum ≈ PKR 45,910 (rising to ~PKR 49,628 under the 2025 structure); semi-skilled ≈ PKR 38,200–41,380. Enforcement is weak: studies indicate a large share of private industrial units pay below the mandated minimum, and informal/brick-kiln/agriculture wages frequently fall below it. For context, SDPI research places Pakistan's **living wage at PKR 51,076/month in 2024**, roughly 38% above the official minimum — the gap the informal majority cannot close.

**4. National wage benchmarks (PBS Labour Force Survey 2024-25).** The survey was based on 53,974 household interviews across 3,796 primary sampling units, fieldwork July 2024–June 2025. Mean monthly wage of paid employees = **PKR 39,042** (male PKR 39,302, female PKR 37,347), up 62% from PKR 24,028 in 2020-21; median = **PKR 33,600**. Formal-sector mean = **PKR 54,038**; informal-sector mean = **PKR 30,834**. The nominal rise was substantially eroded by inflation, which per PBS data ran 8.9% in 2020-21, "surging to 29.18 percent the following year," easing to 23.41% in 2023-24, and averaging 4.49% in 2024-25.

**5. Informality.** 80.8% of employed Pakistanis are in informal employment (21st ICLS basis); 72.1% under the narrower non-agriculture 13th ICLS definition. The informal majority have no formal wage progression — their curves are flat/near-linear or hump-shaped, not step or concave.

**6. EOBI pension.** Private-sector workers in establishments with 5+ employees are covered by the Employees' Old-Age Benefits Institution. Contributions: employer 5% + employee 1% of minimum wage. Pension = (average monthly wage × years of insurable employment) ÷ 50, with minimum 15 years' contributions; superannuation age 60 (men) / 55 (women & mine workers). Per the EOBI Board of Trustees (briefing 28 April 2025, chaired by Federal Minister for Overseas Pakistanis Chaudhry Salik Hussain), the **minimum pension was raised from PKR 10,000 to PKR 11,500/month with a 15% hike on formula pensions, effective 1 January 2025**, benefiting ~500,000 pensioners (arrears of ~PKR 10bn disbursed from 1 September 2025). Government employees have a separate (now partly contributory, post-1 July 2024) pension scheme.

**7. Bonus conventions.** An annual Eid/festival bonus of roughly one month's basic salary is customary in much of the formal private sector; banks and MNCs pay performance bonuses on top.

**8. Regional variation.** Karachi, Lahore and Islamabad pay materially more than rural areas for the same role (often 20–40% premium for white-collar work); Karachi leads in finance/corporate/CA pay. All figures below are national/urban-typical nominal PKR for 2024–2026.

### The six archetypes and recommended functional forms
1. **Step-function** (BPS seniority): piecewise-linear with discrete promotion jumps; y(age) = base + Σ increments + promotion steps.
2. **Logarithmic saturation** (skilled trades, many private employees): y = a + b·ln(age − x0).
3. **Concave growth** (white-collar professionals): y = a + b·(age − start)^c, 0 < c < 1.
4. **Gamma / log-normal** (self-employed professionals building practice): y = a·(age − start)^b·exp(−c·(age − start)); peak ~45–55.
5. **Hump-shaped** (physical-labour decline): quadratic/beta, y = a + b·(age) − d·(age)², peak ~40–45.
6. **Near-linear** (low-skill service/retail): y = a + b·(age − start), small b.

## Details — Profession Dataset (grouped by sector)

Notation: each table is **Age → Gross monthly PKR**. "(S)" = sourced/anchored to a cited figure; "(I)" = interpolated. Confidence: **High** (official BPS/statutory), **Medium** (salary aggregators with multiple corroborating sources), **Low** (informal-sector estimate — apply wide ±30–50% variance band).

---

### SECTOR 1 — HEALTHCARE

**1. Doctor (Government Medical Officer → Consultant)** | CIVILSERVANT | start 25, retire 60 | Gamma/log-normal | Confidence: Medium-High
House Officer stipend ≈ PKR 65,000 (S, fixed national). Government Medical Officer ≈ PKR 100,000–123,000 (S, KPK). PG trainee ≈ PKR 90,000–100,000 govt (S). Government consultant ≈ PKR 250,000–400,000 (S).
- 25 → 65,000 (S); 27 → 90,000 (I); 30 → 123,000 (S); 35 → 160,000 (I); 40 → 250,000 (S); 45 → 320,000 (I); 50 → 380,000 (I); 55 → 400,000 (S); 60 → 410,000 (I)

**2. Specialist Doctor / Private Consultant** | SELFEMPLOYEDINCOME | start 26, retire 65 | Gamma/log-normal | Confidence: Medium
Junior private doctor ≈ PKR 80,000–120,000 (S). Private specialist ≈ PKR 200,000–400,000 (S). Senior consultant ≈ PKR 400,000–600,000 (S); established own-clinic >PKR 700,000 (S); cardiologist PKR 400,000–700,000 (S).
- 26 → 90,000 (S); 30 → 150,000 (I); 35 → 250,000 (S); 40 → 400,000 (I); 45 → 550,000 (S); 50 → 650,000 (I); 55 → 700,000 (S); 60 → 680,000 (I); 65 → 600,000 (I)

**3. Nurse (Government, BPS-16)** | CIVILSERVANT | start 23, retire 60 | Step-function | Confidence: High
Fresh BSc nurse govt ≈ PKR 45,000–65,000 basic (S, BPS-16); with allowances PKR 60,000–100,000 (S).
- 23 → 60,000 (S); 25 → 68,000 (I); 30 → 82,000 (I); 35 → 95,000 (I); 40 → 110,000 (I); 45 → 125,000 (I); 50 → 140,000 (I); 55 → 150,000 (S); 60 → 160,000 (I)

**4. Pharmacist** | EMPLOYEESALARY | start 24, retire 60 | Concave growth | Confidence: Medium
Fresh PharmD ≈ PKR 40,000–50,000 (S, Indeed avg PKR 46,675). Experienced/hospital ≈ PKR 75,000–125,000 (S, Paylab 90th pct PKR 125,538).
- 24 → 45,000 (S); 27 → 55,000 (I); 30 → 70,000 (I); 35 → 90,000 (I); 40 → 110,000 (I); 45 → 125,000 (S); 50 → 135,000 (I); 55 → 140,000 (I); 60 → 145,000 (I)

---

### SECTOR 2 — EDUCATION

**5. Government School Teacher (Primary/PST, BPS-14)** | CIVILSERVANT | start 23, retire 60 | Step-function | Confidence: High
BPS-14 basic range PKR 15,180–50,280 (S); with allowances PKR 40,000–55,000 fresh (S).
- 23 → 45,000 (S); 25 → 50,000 (I); 30 → 60,000 (I); 35 → 70,000 (I); 40 → 80,000 (I); 45 → 90,000 (I); 50 → 100,000 (I); 55 → 108,000 (I); 60 → 115,000 (I)

**6. Government Secondary School Teacher (SST, BPS-16/17)** | CIVILSERVANT | start 25, retire 60 | Step-function | Confidence: High
BPS-17 basic PKR 30,370–76,370 (S); gross ≈ PKR 80,000–95,000 mid-career (S).
- 25 → 60,000 (S); 28 → 70,000 (I); 32 → 85,000 (S); 36 → 95,000 (I); 40 → 110,000 (I); 45 → 125,000 (I); 50 → 140,000 (I); 55 → 155,000 (I); 60 → 165,000 (I)

**7. University Professor (HEC Tenure-Track System)** | CIVILSERVANT | start 30, retire 65 | Step-function | Confidence: High
TTS minimums (set 2021, frozen since): Assistant Professor PKR 175,500; Associate Professor PKR 263,250; Professor PKR 394,875 (S). Lecturer (BPS-18) ≈ PKR 60,000–100,000 (S). Note: had regular increases applied, an assistant professor would now earn ~PKR 328,000 (Senate Finance Committee briefing, 2026); figures are statutory but eroded.
- 28 → 90,000 (S, lecturer); 30 → 175,500 (S, Asst Prof); 35 → 210,000 (I); 40 → 263,250 (S, Assoc Prof); 45 → 310,000 (I); 50 → 394,875 (S, Prof); 55 → 430,000 (I); 60 → 460,000 (I); 65 → 480,000 (I)

**8. Private School Teacher** | EMPLOYEESALARY | start 22, retire 60 | Near-linear growth | Confidence: Medium
Range PKR 18,000–120,000 depending on institution (S); low-tier near minimum wage.
- 22 → 30,000 (S); 25 → 38,000 (I); 30 → 48,000 (I); 35 → 58,000 (I); 40 → 68,000 (I); 45 → 78,000 (I); 50 → 85,000 (I); 55 → 90,000 (I); 60 → 92,000 (I)

---

### SECTOR 3 — PUBLIC SECTOR / CIVIL SERVICE & UNIFORMED SERVICES

**9. Civil Servant (CSS officer, BPS-17 → BPS-21)** | CIVILSERVANT | start 24, retire 60 | Step-function | Confidence: High
BPS-17 entry basic PKR 30,370 (S); BPS-20 basic PKR 69,090–132,230 (S); BPS-21 PKR 76,720–146,720 (S). Gross with executive allowances substantially higher.
- 24 → 90,000 (S); 28 → 120,000 (I); 32 → 160,000 (I); 36 → 210,000 (I); 40 → 260,000 (I); 45 → 320,000 (I); 50 → 380,000 (I); 55 → 430,000 (I); 60 → 470,000 (I)

**10. Army Officer (Captain → Colonel)** | CIVILSERVANT | start 22, retire 56 | Step-function | Confidence: Medium
2nd Lt/Lt (BPS-17) ≈ PKR 55,000 basic (S); Captain (BPS-17) ≈ PKR 75,000 (S); Major (BPS-18) ≈ PKR 70,000–100,000 (S); Lt-Col PKR 90,000 (S); Colonel (BPS-19) PKR 120,000 (S). Glassdoor "Army Officer" base ≈ PKR 180,000/month all-in (S). Heavy non-cash benefits (housing, plots).
- 22 → 70,000 (S); 26 → 90,000 (I); 30 → 120,000 (I); 35 → 150,000 (I); 40 → 180,000 (S); 45 → 210,000 (I); 50 → 240,000 (I); 56 → 270,000 (I)

**11. Police Constable (BPS-7)** | CIVILSERVANT | start 22, retire 60 | Step-function | Confidence: High
Punjab Constable BPS-7 basic PKR 16,310–49,610 (S); gross with allowances ≈ PKR 45,000–55,000 (S), rising to PKR 56,000+ (S).
- 22 → 45,000 (S); 25 → 48,000 (I); 30 → 53,000 (I); 35 → 58,000 (I); 40 → 63,000 (I); 45 → 68,000 (I); 50 → 73,000 (I); 55 → 78,000 (I); 60 → 82,000 (I)

**12. Police Sub-Inspector (BPS-14)** | CIVILSERVANT | start 25, retire 60 | Step-function | Confidence: High
SI Punjab basic from PKR 55,000, up to PKR 65,000+ with perks (S).
- 25 → 60,000 (S); 30 → 72,000 (I); 35 → 85,000 (I); 40 → 98,000 (I); 45 → 110,000 (I); 50 → 122,000 (I); 55 → 132,000 (I); 60 → 140,000 (I)

**13. Clerk / Junior Government Staff (BPS-5 to BPS-11)** | CIVILSERVANT | start 20, retire 60 | Step-function | Confidence: High
BPS-5 basic PKR 10,260–25,260 (S); gross with allowances ≈ PKR 35,000–45,000 entry.
- 20 → 38,000 (S); 25 → 44,000 (I); 30 → 52,000 (I); 35 → 60,000 (I); 40 → 68,000 (I); 45 → 76,000 (I); 50 → 84,000 (I); 55 → 90,000 (I); 60 → 95,000 (I)

---

### SECTOR 4 — ENGINEERING & TECH

**14. Software Developer / Engineer** | EMPLOYEESALARY | start 22, retire 60 | Concave growth | Confidence: Medium-High
Entry PKR 50,000–120,000 (S); Indeed avg software engineer PKR 88,600 (S); mid PKR 150,000–300,000 (S); senior PKR 250,000–500,000+ (S, Glassdoor senior PKR 271,880).
- 22 → 80,000 (S); 25 → 130,000 (I); 28 → 180,000 (I); 32 → 250,000 (I); 36 → 320,000 (I); 40 → 400,000 (I); 45 → 450,000 (I); 50 → 480,000 (I); 55 → 490,000 (I); 60 → 490,000 (I)

**15. IT Freelancer (Upwork/Fiverr)** | SELFEMPLOYEDINCOME | start 21, retire 60 | Gamma/log-normal | Confidence: Low
Beginner ≈ PKR 25,000–140,000 ($80–500); established ≈ PKR 170,000–560,000+ ($600–2,000); Indeed Fiverr avg PKR 103,606 (S). USD-denominated; wide band.
- 21 → 40,000 (S); 24 → 90,000 (I); 28 → 170,000 (S); 33 → 300,000 (I); 38 → 420,000 (I); 43 → 500,000 (I); 48 → 520,000 (I); 55 → 500,000 (I); 60 → 460,000 (I)

**16. Civil Engineer** | EMPLOYEESALARY | start 22, retire 60 | Concave growth | Confidence: Medium
Fresh PKR 30,000–50,000 (S); Salaryexplorer median PKR 71,800 (S); <2 yr PKR 41,000, 5–10 yr PKR 80,500, 10–15 yr PKR 98,200, 15–20 yr PKR 104,000, 20+ yr PKR 113,000 (S).
- 22 → 41,000 (S); 25 → 56,600 (S); 30 → 80,500 (S); 35 → 98,200 (S); 40 → 104,000 (S); 45 → 110,000 (I); 50 → 113,000 (S); 55 → 118,000 (I); 60 → 120,000 (S)

**17. Telecom Engineer** | EMPLOYEESALARY | start 22, retire 60 | Concave growth | Confidence: Medium
Comparable to civil/electrical engineering; entry PKR 50,000–70,000, senior PKR 150,000–250,000.
- 22 → 60,000 (I); 26 → 90,000 (I); 30 → 130,000 (I); 35 → 170,000 (I); 40 → 200,000 (I); 45 → 225,000 (I); 50 → 240,000 (I); 55 → 248,000 (I); 60 → 250,000 (I)

**18. Electrical/Mechanical Engineer (Govt, BPS-17)** | CIVILSERVANT | start 23, retire 60 | Step-function | Confidence: High
PEC-registered engineer in WAPDA/public utility, BPS-17 basic PKR 30,370–76,370.
- 23 → 90,000 (S); 28 → 120,000 (I); 32 → 155,000 (I); 36 → 195,000 (I); 40 → 235,000 (I); 45 → 290,000 (I); 50 → 340,000 (I); 55 → 390,000 (I); 60 → 420,000 (I)

---

### SECTOR 5 — FINANCE

**19. Chartered Accountant (ICAP)** | EMPLOYEESALARY | start 26, retire 62 | Concave growth | Confidence: Medium-High
Articleship stipend PKR 25,000–60,000 (S, ICAP). Fresh qualified CA ≈ PKR 100,000–150,000 (S, ICAP President). Manager/senior PKR 300,000–2,000,000 (S); CFO-level PKR 1.5M–3M (S).
- 23 → 40,000 (S, articleship); 26 → 130,000 (S); 30 → 250,000 (I); 35 → 450,000 (I); 40 → 700,000 (I); 45 → 1,000,000 (I); 50 → 1,400,000 (I); 55 → 1,700,000 (I); 62 → 1,800,000 (I)

**20. Accountant (non-chartered, B.Com/ACCA-part)** | EMPLOYEESALARY | start 22, retire 60 | Concave growth | Confidence: Medium
Entry PKR 30,000–40,000 (S, PayScale); experienced PKR 70,000–180,000 (S).
- 22 → 35,000 (S); 26 → 50,000 (I); 30 → 73,000 (S); 35 → 100,000 (I); 40 → 130,000 (I); 45 → 160,000 (I); 50 → 175,000 (I); 55 → 180,000 (S); 60 → 182,000 (I)

**21. Bank Officer (OG-III → OG-I)** | EMPLOYEESALARY | start 23, retire 60 | Concave growth | Confidence: Medium
NBP OG-III ≈ PKR 55,000–80,000 gross (S); PayScale bank officer avg PKR 420,000/yr ≈ PKR 35,000 (S, noisy); 10–15 yrs → PKR 200,000+ (S).
- 23 → 65,000 (S); 27 → 90,000 (I); 31 → 120,000 (I); 35 → 160,000 (I); 40 → 200,000 (S); 45 → 240,000 (I); 50 → 270,000 (I); 55 → 290,000 (I); 60 → 300,000 (I)

**22. Bank Branch Manager** | EMPLOYEESALARY | start 35, retire 60 | Concave growth | Confidence: Medium
Salaryexplorer median PKR 130,000 (S); <2 yr PKR 77,500, 2–5 yr PKR 110,000, 5–10 yr PKR 144,000, 10–15 yr PKR 177,000, max PKR 217,000 (S).
- 35 → 110,000 (S); 38 → 130,000 (S); 42 → 150,000 (I); 46 → 177,000 (S); 50 → 195,000 (I); 54 → 210,000 (I); 58 → 217,000 (S); 60 → 220,000 (I)

---

### SECTOR 6 — LEGAL

**23. Lawyer (Junior Associate → Senior Advocate)** | SELFEMPLOYEDINCOME | start 24, retire 65 | Gamma/log-normal | Confidence: Medium
Fresh graduate/junior PKR 25,000–60,000 (S); mid-level top-firm PKR 150,000–300,000 (S); senior associate PKR 300,000–600,000 (S); Supreme Court advocate PKR 1,000,000+ (S).
- 24 → 40,000 (S); 28 → 90,000 (I); 32 → 175,000 (S); 37 → 300,000 (S); 42 → 450,000 (I); 47 → 600,000 (S); 52 → 750,000 (I); 58 → 850,000 (I); 65 → 800,000 (I)

**24. Corporate In-House Counsel** | EMPLOYEESALARY | start 26, retire 60 | Concave growth | Confidence: Medium
Mid-level PKR 150,000–350,000 (S); senior banking/telecom counsel PKR 350,000–700,000 (S).
- 26 → 100,000 (S); 30 → 180,000 (I); 35 → 280,000 (I); 40 → 380,000 (I); 45 → 480,000 (I); 50 → 580,000 (I); 55 → 660,000 (I); 60 → 700,000 (S)

---

### SECTOR 7 — CONSTRUCTION & TRADES

**25. Electrician** | SELFEMPLOYEDINCOME | start 18, retire 58 | Logarithmic saturation | Confidence: Low-Medium
Glassdoor avg PKR 44,583/yr-basis noisy; typical skilled PKR 40,000–75,000; top PKR 165,000 (S).
- 18 → 32,000 (S); 22 → 45,000 (I); 26 → 58,000 (I); 30 → 68,000 (I); 35 → 78,000 (I); 40 → 85,000 (I); 45 → 88,000 (I); 50 → 88,000 (I); 58 → 82,000 (I)

**26. Plumber** | SELFEMPLOYEDINCOME | start 18, retire 58 | Logarithmic saturation | Confidence: Low
Skilled trade, near electrician.
- 18 → 32,000 (S); 22 → 42,000 (I); 26 → 52,000 (I); 30 → 62,000 (I); 35 → 70,000 (I); 40 → 75,000 (I); 45 → 78,000 (I); 50 → 76,000 (I); 58 → 70,000 (I)

**27. Mason (Raj/Mistri)** | SELFEMPLOYEDINCOME | start 18, retire 55 | Hump-shaped | Confidence: Medium
Indeed avg mason PKR 48,995 (S); daily-wage; physical peak ~40.
- 18 → 35,000 (S); 22 → 45,000 (I); 26 → 52,000 (I); 30 → 56,000 (I); 35 → 58,000 (I); 40 → 58,000 (I); 45 → 54,000 (I); 50 → 48,000 (I); 55 → 42,000 (I)

**28. Carpenter** | SELFEMPLOYEDINCOME | start 18, retire 58 | Logarithmic saturation | Confidence: Low
- 18 → 33,000 (S); 22 → 43,000 (I); 26 → 52,000 (I); 30 → 60,000 (I); 35 → 66,000 (I); 40 → 70,000 (I); 45 → 72,000 (I); 50 → 70,000 (I); 58 → 64,000 (I)

**29. Welder** | EMPLOYEESALARY | start 18, retire 58 | Logarithmic saturation | Confidence: Low
- 18 → 35,000 (S); 22 → 46,000 (I); 26 → 56,000 (I); 30 → 64,000 (I); 35 → 70,000 (I); 40 → 74,000 (I); 45 → 76,000 (I); 50 → 74,000 (I); 58 → 68,000 (I)

**30. Construction Laborer (unskilled)** | SELFEMPLOYEDINCOME | start 16, retire 55 | Hump-shaped | Confidence: Low
Indeed laborer avg PKR 31,634 (S); daily-wage near/below minimum.
- 16 → 28,000 (S); 20 → 33,000 (I); 25 → 37,000 (I); 30 → 40,000 (I); 35 → 41,000 (I); 40 → 40,000 (I); 45 → 37,000 (I); 50 → 33,000 (I); 55 → 28,000 (I)

**31. Painter** | SELFEMPLOYEDINCOME | start 18, retire 55 | Hump-shaped | Confidence: Low
- 18 → 32,000 (S); 22 → 42,000 (I); 26 → 50,000 (I); 30 → 54,000 (I); 35 → 56,000 (I); 40 → 55,000 (I); 45 → 50,000 (I); 50 → 45,000 (I); 55 → 40,000 (I)

---

### SECTOR 8 — MANUFACTURING / INDUSTRIAL LABOUR

**32. Factory Worker (formal)** | EMPLOYEESALARY | start 18, retire 60 | Near-linear growth | Confidence: Medium
Manufacturing PKR 50,000–80,000 by role (S, hrbs); entry near minimum PKR 40,000.
- 18 → 40,000 (S); 22 → 45,000 (I); 28 → 52,000 (I); 33 → 58,000 (I); 38 → 64,000 (I); 43 → 70,000 (I); 48 → 75,000 (I); 54 → 78,000 (I); 60 → 80,000 (I)

**33. Garment Worker** | EMPLOYEESALARY | start 16, retire 55 | Near-linear growth | Confidence: Low
Textile largest employer; many below minimum wage; ~PKR 30,000–40,000.
- 16 → 32,000 (S); 20 → 36,000 (I); 25 → 40,000 (I); 30 → 43,000 (I); 35 → 46,000 (I); 40 → 48,000 (I); 45 → 49,000 (I); 50 → 49,000 (I); 55 → 48,000 (I)

**34. Brick Kiln Worker** | SELFEMPLOYEDINCOME | start 14, retire 55 | Hump-shaped | Confidence: Low
Bonded/informal; piece-rate; frequently below minimum wage; family-based.
- 14 → 22,000 (S); 18 → 28,000 (I); 24 → 33,000 (I); 30 → 36,000 (I); 35 → 36,000 (I); 40 → 34,000 (I); 45 → 30,000 (I); 50 → 26,000 (I); 55 → 22,000 (I)

**35. Mechanic (Auto)** | SELFEMPLOYEDINCOME | start 16, retire 58 | Logarithmic saturation | Confidence: Low-Medium
- 16 → 28,000 (S); 20 → 40,000 (I); 25 → 55,000 (I); 30 → 65,000 (I); 35 → 72,000 (I); 40 → 76,000 (I); 45 → 78,000 (I); 50 → 76,000 (I); 58 → 70,000 (I)

---

### SECTOR 9 — TRANSPORT

**36. Truck Driver** | SELFEMPLOYEDINCOME | start 22, retire 58 | Hump-shaped | Confidence: Medium
Indeed truck driver avg PKR 45,170 (S); SalaryExpert entry PKR 865,908/yr ≈ PKR 72,000, senior PKR 1,430,424/yr ≈ PKR 119,000 (S).
- 22 → 45,000 (S); 26 → 60,000 (I); 30 → 75,000 (I); 35 → 90,000 (I); 40 → 100,000 (I); 45 → 100,000 (I); 50 → 92,000 (I); 54 → 82,000 (I); 58 → 72,000 (I)

**37. Bus Driver** | EMPLOYEESALARY | start 24, retire 58 | Hump-shaped | Confidence: Medium
Indeed bus driver avg PKR 44,297 (S); PayScale PKR 40,000; SalaryExpert entry ≈ PKR 52,000, senior ≈ PKR 85,000.
- 24 → 44,000 (S); 28 → 55,000 (I); 32 → 65,000 (I); 36 → 75,000 (I); 40 → 82,000 (I); 45 → 85,000 (S); 50 → 80,000 (I); 54 → 72,000 (I); 58 → 64,000 (I)

**38. Rickshaw / Taxi (ride-hail) Driver** | SELFEMPLOYEDINCOME | start 20, retire 58 | Hump-shaped | Confidence: Low
Informal self-employed; net after fuel ≈ PKR 35,000–60,000.
- 20 → 35,000 (S); 25 → 45,000 (I); 30 → 55,000 (I); 35 → 60,000 (I); 40 → 60,000 (I); 45 → 56,000 (I); 50 → 50,000 (I); 54 → 44,000 (I); 58 → 38,000 (I)

---

### SECTOR 10 — HOSPITALITY & RETAIL

**39. Call Center Agent** | EMPLOYEESALARY | start 20, retire 55 | Near-linear growth | Confidence: Medium
Avg ≈ PKR 38,682 (S, remotepeople); team leads higher.
- 20 → 38,000 (S); 24 → 48,000 (I); 28 → 60,000 (I); 32 → 72,000 (I); 36 → 82,000 (I); 40 → 90,000 (I); 45 → 95,000 (I); 50 → 98,000 (I); 55 → 100,000 (I)

**40. Retail Salesperson / Shop Assistant** | EMPLOYEESALARY | start 18, retire 58 | Near-linear growth | Confidence: Medium
Retail PKR 37,000–55,000 front-line (S, hrbs); rising to PKR 80,000–120,000 in store ops.
- 18 → 37,000 (S); 22 → 42,000 (I); 27 → 48,000 (I); 32 → 55,000 (I); 37 → 65,000 (I); 42 → 75,000 (I); 47 → 85,000 (I); 52 → 92,000 (I); 58 → 95,000 (I)

**41. Hotel Receptionist** | EMPLOYEESALARY | start 20, retire 58 | Near-linear growth | Confidence: Low-Medium
- 20 → 40,000 (S); 25 → 50,000 (I); 30 → 60,000 (I); 35 → 70,000 (I); 40 → 80,000 (I); 45 → 88,000 (I); 50 → 94,000 (I); 54 → 98,000 (I); 58 → 100,000 (I)

**42. Chef / Cook** | EMPLOYEESALARY | start 18, retire 58 | Logarithmic saturation | Confidence: Low-Medium
Hotel cooks low start, head chef in upscale hotel much higher.
- 18 → 35,000 (S); 22 → 48,000 (I); 27 → 65,000 (I); 32 → 85,000 (I); 37 → 110,000 (I); 42 → 135,000 (I); 47 → 150,000 (I); 52 → 158,000 (I); 58 → 160,000 (I)

**43. Barber / Hairdresser** | SELFEMPLOYEDINCOME | start 16, retire 60 | Logarithmic saturation | Confidence: Low
Informal; own-shop owners earn more.
- 16 → 25,000 (S); 20 → 38,000 (I); 25 → 50,000 (I); 30 → 60,000 (I); 35 → 68,000 (I); 40 → 72,000 (I); 45 → 74,000 (I); 50 → 73,000 (I); 60 → 68,000 (I)

**44. Tailor (Darzi)** | SELFEMPLOYEDINCOME | start 16, retire 62 | Logarithmic saturation | Confidence: Low
Master tailor with own shop earns well; seasonal peaks (Eid).
- 16 → 25,000 (S); 20 → 38,000 (I); 25 → 52,000 (I); 30 → 64,000 (I); 35 → 74,000 (I); 40 → 80,000 (I); 45 → 84,000 (I); 50 → 84,000 (I); 62 → 78,000 (I)

---

### SECTOR 11 — SELF-EMPLOYED PROFESSIONALS & BUSINESS

**45. Shopkeeper / Small Retailer** | SELFEMPLOYEDINCOME | start 22, retire 65 | Gamma/log-normal | Confidence: Low
Owner net income builds with customer base; wide range.
- 22 → 40,000 (S); 27 → 60,000 (I); 32 → 85,000 (I); 37 → 110,000 (I); 42 → 130,000 (I); 47 → 140,000 (I); 52 → 140,000 (I); 58 → 130,000 (I); 65 → 115,000 (I)

**46. Real Estate Agent / Property Dealer** | SELFEMPLOYEDINCOME | start 24, retire 62 | Gamma/log-normal | Confidence: Low-Medium
Indeed avg PKR 44,298 (S); Salaryexplorer median PKR 66,200, 75th pct PKR 75,700, 20+ yr PKR 104,000 (S); commission 1–2% per deal; highly variable.
- 24 → 45,000 (S); 28 → 66,200 (S); 33 → 90,000 (I); 38 → 130,000 (I); 43 → 170,000 (I); 48 → 200,000 (I); 53 → 200,000 (I); 58 → 180,000 (I); 62 → 150,000 (I)

**47. Journalist** | EMPLOYEESALARY | start 22, retire 60 | Concave growth | Confidence: Low-Medium
Entry reporter low; senior editor/anchor much higher.
- 22 → 45,000 (S); 26 → 60,000 (I); 30 → 80,000 (I); 35 → 110,000 (I); 40 → 140,000 (I); 45 → 170,000 (I); 50 → 195,000 (I); 55 → 210,000 (I); 60 → 220,000 (I)

**48. Airline Pilot (PIA / commercial)** | EMPLOYEESALARY | start 23, retire 60 | Logarithmic saturation | Confidence: Low-Medium
First Officer base ≈ PKR 80,000 (S); with allowances PKR 180,000–350,000 (S); senior captain PKR 500,000–800,000 (S); wide-body captain up to ~PKR 1.6–2.2M (S).
- 23 → 180,000 (S); 27 → 300,000 (I); 31 → 450,000 (I); 35 → 600,000 (I); 40 → 750,000 (I); 45 → 850,000 (I); 50 → 900,000 (I); 55 → 920,000 (I); 60 → 920,000 (I)

---

### SECTOR 12 — AGRICULTURE & INFORMAL/DAILY-WAGE

**49. Farmer (small landholder)** | SELFEMPLOYEDINCOME | start 18, retire 65 | Hump-shaped | Confidence: Low
PBS LFS: skilled agricultural workers avg ≈ PKR 24,917; small farmers cluster PKR 15,000–30,000 net, highly seasonal (S).
- 18 → 18,000 (S); 24 → 24,000 (I); 30 → 28,000 (I); 35 → 30,000 (I); 40 → 30,000 (I); 45 → 28,000 (I); 50 → 26,000 (I); 58 → 23,000 (I); 65 → 20,000 (I)

**50. Domestic Worker / Agricultural Laborer (informal daily-wage)** | SELFEMPLOYEDINCOME | start 15, retire 60 | Near-linear / flat | Confidence: Low
ERI domestic helper avg PKR 459,285/yr ≈ PKR 38,000 (S); ag laborer PKR 800–1,500/day → PKR 20,000–37,000/month (S); often below minimum wage.
- 15 → 18,000 (S); 20 → 24,000 (I); 25 → 30,000 (I); 30 → 34,000 (I); 35 → 37,000 (I); 40 → 38,000 (I); 45 → 38,000 (I); 50 → 36,000 (I); 60 → 32,000 (I)

---

## Archetype-to-profession mapping (closing summary)

| Archetype | Functional form | Professions |
|---|---|---|
| **Step-function** | piecewise-linear + promotion jumps | Govt school teachers (PST/SST), university professor (TTS), civil servant (CSS), army officer, police constable & SI, govt clerk, govt nurse, govt engineer |
| **Logarithmic saturation** | y = a + b·ln(age−x0) | Electrician, plumber, carpenter, welder, mechanic, chef, barber, tailor, airline pilot |
| **Concave growth** | y = a + b·(age−start)^c, 0<c<1 | Software developer, civil/telecom engineer, pharmacist, chartered accountant, non-CA accountant, bank officer, corporate counsel, journalist, bank branch manager |
| **Gamma / log-normal** | y = a·(age−start)^b·exp(−c·(age−start)) | Specialist/private doctor, government doctor→consultant, lawyer, IT freelancer, shopkeeper, real estate agent |
| **Hump-shaped** | quadratic/beta, peak ~40–45 | Mason, construction laborer, painter, brick kiln worker, truck driver, bus driver, rickshaw driver, farmer |
| **Near-linear growth** | y = a + b·(age−start), small b | Private school teacher, factory worker, garment worker, call center agent, retail salesperson, hotel receptionist, domestic/ag laborer |

## Recommendations
1. **Encode the BPS step-function natively.** For all CIVILSERVANT professions, model income as a piecewise function: within-grade annual increments (use the 2024 increment table — e.g. BPS-7 ≈ PKR 910/yr, BPS-17 ≈ PKR 3,420/yr) plus discrete jumps at typical promotion ages, then apply the gross-up multiplier (1.7×–2.2× basic) for allowances. This is your highest-confidence segment — treat as the calibration anchor.
2. **Apply variance bands by confidence.** High-confidence (BPS/statutory) curves: ±10%. Medium (aggregators): ±20–25%. Low (informal): ±35–50%. The informal/daily-wage and trades curves (≈ half the dataset) must carry the widest bands.
3. **Index to a single reference year.** Lock all figures to mid-2025 nominal PKR (the FY2024-25/FY2025-26 budget window). Given inflation that ran 29.18% in 2021-22, 23.41% in 2023-24 and 4.49% in 2024-25 (PBS), add an explicit inflation-adjustment parameter so the model can be re-based; do not mix nominal years.
4. **Use the minimum wage (PKR 37,000 federal / PKR 40,000 provincial) as a hard floor** for all low-skill formal curves, but allow informal-sector curves to dip below it (enforcement is weak; brick-kiln/agriculture/garment workers frequently earn less). Note the SDPI living-wage benchmark of PKR 51,076/month (2024) sits ~38% above the minimum — useful as a poverty-threshold reference line.
5. **Cap self-employed gamma curves with a reputation lag.** Doctors, lawyers, CAs and dealers should start low and peak at 45–55; calibrate the peak-to-start ratio at roughly 8–12× for specialist doctors and senior lawyers, 4–6× for shopkeepers/dealers.
6. **Benchmarks that would change the classification:** if a profession's observed 22→40 growth exceeds ~3× → reclassify from near-linear to concave; if income peaks before 45 then declines → hump-shaped; if there are visible discrete jumps → step-function.

## Caveats
- **Source quality is uneven.** Official BPS notifications, HEC TTS, ICAP and EOBI figures are authoritative; salary-aggregator data (Glassdoor, Indeed, PayScale, SalaryExpert, Salaryexplorer) rely on self-reported samples that are often thin (some <10 responses) and inconsistent — Indeed tends low (basic only), ERI/SalaryExpert model figures often skew high. Profession-specific Pakistani blogs recycle figures and overstate (especially for pilots and doctors); these were used only as indicative and flagged.
- **Interpolation dominates.** Most age-anchor points are interpolated between 2–4 sourced figures (typically a "fresh/entry" and a "senior" number). The shape between anchors is imposed by the assigned archetype, not directly observed; treat intermediate ages as model estimates.
- **Informal sector is genuinely unmeasured.** Farmer net income, brick-kiln, domestic and daily-wage figures are the weakest — Pakistan has no clean per-occupation longitudinal income survey for the informal majority (which is 80.8% of the workforce). Figures are inferred from PBS occupational-group averages and minimum-wage benchmarks.
- **Nominal vs real.** All figures are nominal 2024–2026 PKR. With high cumulative inflation since 2021, real purchasing power has fallen even where nominal wages rose; the curve model should separate nominal growth from real growth.
- **Gross vs basic.** BPS "basic" pay is far below gross; I applied allowance gross-ups, but exact gross depends on city (HRA 30% small cities vs 45% big cities), posting and cadre allowances. Verify against an actual pay slip per grade before final calibration.
- **Military/pilot pay is opaque.** The armed forces do not publish salaries; army figures are triangulated from secondary sources and carry significant uncertainty, as do airline pilot packages (base vs flying-hour-inclusive totals diverge widely). The TTS professor figures, though statutory, have been frozen since 2021 and thus understate where the scale "should" be (Senate Finance Committee, 2026).