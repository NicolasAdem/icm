# Bangladesh Profession Income-Curve Dataset for the Intertemporal Capital Model

## TL;DR
- This dataset covers ~58 Bangladeshi professions with gross monthly income (BDT) at age anchors, mapped to six curve archetypes. The dominant fact: per the ILO citing the BBS Labour Force Survey 2022, "close to 6 crore (60 million) people, 84.9% of total working population in Bangladesh, are in informal employment," so most lifetime income curves are flat or hump-shaped, not the rising white-collar curves typical of developed economies.
- Two structural anchors discipline the whole dataset: the government National Pay Scale 2015 (20 grades, Tk 8,250–78,000 basic, 5% annual increment, retirement at 59) drives all CIVILSERVANT curves; the RMG minimum wage of Tk 12,500/month (effective December 2023, with a 5%/yr increment) anchors the garment and informal floor.
- White-collar professionals (IT, banking, medicine, law) show ~4–8× lifetime wage growth, while informal/manual workers (garment, rickshaw, agriculture) show only ~1.5–2.5× growth and decline after age ~45 due to physical limits — a gap the model must capture.

## Key Findings

### Structural Parameters (calibration layer)

**Retirement ages.** Government/public-sector mandatory retirement is 59 (Public Servants (Retirement) Act 1974, raised from 57 to 59 in 2011). Exceptions: freedom-fighter quota 60; public university teachers 65; Supreme Court judges 67; army soldiers retire by service length, officers ~58. Private formal sector ~60. Self-employed and informal workers (85% of the workforce) have no mandatory retirement and work until health fails — typically into the 60s, with physical-labor jobs (rickshaw, construction, agriculture) effectively ending around 55–60 as bodies wear out. Government entry age is capped at 30 (32 for freedom fighters); a proposal to raise entry to 35 and retirement to 65 was under discussion in 2025–2026 but not enacted.

**National Pay Scale (NPS) 2015 — the "8th Pay Scale."** 20 grades. Basic pay: Grade 20 = Tk 8,250 (lowest staff); Grade 16 = Tk 9,300; Grade 13 = Tk 11,000; Grade 10 = Tk 16,000 (entry officer); Grade 9 = Tk 22,000 (BCS cadre entry); Grade 1 = Tk 78,000 (secretary). Annual increment: 5% of running basic for Grades 6–20, 4.5% for Grade 5, 4% for Grades 3–4, 3.75% for Grade 2, none for Grade 1. Increments apply on 1 July each fiscal year automatically (via iBAS++) until the grade ceiling, then promotion to a higher grade. Gross = basic + house rent (45–65% of basic by area) + medical (Tk 1,500) + others. A FY2025–26 special allowance (~10% of basic) was added to offset inflation; a 9th Pay Scale was under consideration by the National Pay Commission in 2026 but not implemented. This makes CIVILSERVANT curves a textbook **step-function**: salary roughly doubles over ~15 years of service through compounding 5% increments plus periodic grade promotions.

**Festival / 13th-month practice.** Under the Bangladesh Labour Act 2006 and Labour Rules 2015 (Rule 111), workers with ≥1 year of service are entitled to **two festival bonuses per year**, each capped at one month's basic salary (Eid-ul-Fitr and Eid-ul-Adha for Muslims; equivalents for other faiths). Government employees additionally receive a Pohela Boishakh (Bengali New Year) allowance of 20% of basic. Practically, annual income ≈ 13–14× monthly gross for formal employees; for the garment sector the bonus is calculated on basic (~Tk 6,700), not gross, so RMG bonuses are roughly half a month's take-home pay. The informal sector (85%) generally receives no bonus.

**National wage levels.** Per The Business Standard on the Labour Force Survey 2024: "salaried employees in Bangladesh earn an average monthly income of Tk15,554… men earn more on average, taking home Tk16,106, while women earn Tk12,681," classified per BSCO-2020. PiHR aggregator data puts the broader average higher: "The average salary in Bangladesh is approximately 26,100 BDT per month… The median monthly salary in Bangladesh is 24,100 BDT" (the gap reflects that LFS captures lower-paid salaried workers while aggregators skew toward urban/formal respondents). RMG minimum wage: per BSS, State Minister for Labour Monnujan Sufian announced (Nov 7, 2023) that "the minimum wage will increase by 56.25 percent… from Taka 8,000 to Taka 12,500 with annual 5% increment," effective December 2023, with basic pay set at Tk 6,700. No statutory minimum wage exists for agriculture or domestic work.

**Informal sector magnitude.** Per the ILO citing BBS LFS 2022, "close to 6 crore (60 million) people, 84.9% of total working population in Bangladesh, are in informal employment"; 96.6% of employed women and 92.7% of youth (15–27) are informal. Per Yeasin (2021, cited in ScienceDirect), "around 49 to 64 percent of total GDP comes from informal sector activities in Bangladesh." Informal workers have no pension, no bonus, no increment structure, and flat or declining lifetime earnings.

**Inflation/indexation.** Bangladesh annual CPI inflation was 9.88% in 2023 and ~10.05% in 2025 (IMF/Statista), reaching 9.13% in February 2026 (Trading Economics, citing BBS) — "the highest reading since April 2025." This erodes real wages; the RMG 5% annual increment and NPS 5% increment both lag inflation, so real lifetime curves are flatter than nominal. All figures below are nominal 2025–2026 BDT.

**Regional variation.** Dhaka average ~Tk 29,700/month vs Chittagong ~Tk 28,700 and Rajshahi ~Tk 28,400; rural wages markedly lower. House-rent allowances and informal earnings are 20–50% higher in Dhaka/Chittagong than in district towns.

**Exchange rate used:** ~Tk 120 = USD 1 (2025–2026, Bangladesh Bank reference range Tk 118–122).

### Lifetime growth by collar type (model headline)
- **Informal/manual (garment, rickshaw, agriculture, domestic):** entry-to-peak growth ~1.5–2.5×; peak at 40–45; decline thereafter. Garment operator: ~Tk 13k → ~Tk 25k peak.
- **Civil servant (step-function):** ~2–2.5× over career via increments + promotions; hard stop at 59.
- **White-collar professional (IT, banking, medicine, law, engineering):** ~4–8× from entry to senior; sustained concave growth, peak 45–55.

## Details — Professions by Sector

Income figures are gross monthly BDT at age anchors. Confidence: **H** = anchored to official/legal source (NPS, minimum wage, BBS); **M** = triangulated from multiple salary surveys/news; **L** = sparse data, reasoned estimate.

### 1. Garment / RMG

**Garment sewing operator** — EMPLOYEESALARY — ISCO 8153 — Start 18, Retire ~55 (informal, physical) — Archetype: Logarithmic saturation. Anchored to Tk 12,500 min wage (Dec 2023, entry basic Tk 6,700) + 5% annual increment; OT/production bonuses push take-home to Tk 16,000–22,000.
Ages: 18→13,000; 20→14,500; 25→17,000; 30→19,500; 35→21,000; 40→22,000; 45→22,000; 50→20,000; 55→18,000. Confidence H (floor)/M (curve).

**Garment supervisor / line chief** — EMPLOYEESALARY — ISCO 3122 — Start 25 (after ~7 yrs as operator), Retire 58 — Archetype: Concave sustained growth. Supervisor Tk 12,000–16,000 base in older grades but modern line chiefs Tk 20,000–30,000.
Ages: 25→18,000; 30→24,000; 35→30,000; 40→36,000; 45→40,000; 50→42,000; 55→42,000; 58→42,000. Confidence M.

**Textile mill worker** — EMPLOYEESALARY — ISCO 8152 — Start 18, Retire ~55 — Archetype: Logarithmic saturation. Slightly below garment operator; min-wage adjacent.
Ages: 18→12,500; 25→15,500; 35→18,500; 45→19,000; 55→16,500. Confidence M.

**Garment quality inspector** — EMPLOYEESALARY — ISCO 7543 — Start 20, Retire 57 — Archetype: Logarithmic saturation. Paylab: Tk 9,624–28,373 (80% band), 5-yr ~Tk 19,002.
Ages: 20→13,000; 25→16,000; 30→19,000; 35→22,000; 40→24,000; 45→25,000; 50→25,000; 55→24,000. Confidence M.

### 2. Agriculture / Rural

**Farmer (smallholder)** — SELFEMPLOYEDINCOME — ISCO 6111 — Start 18, Retire ~65 — Archetype: Gamma/log-normal. Income tied to land and harvest; builds with land/capital, peaks 45–55, declines.
Ages: 20→8,000; 25→10,000; 30→12,000; 35→14,000; 40→16,000; 45→17,000; 50→16,000; 55→15,000; 60→12,000; 65→9,000. Confidence L.

**Agricultural day laborer** — EMPLOYEESALARY (casual) — ISCO 9211 — Start 15, Retire ~58 — Archetype: Hump-shaped. BBS Quarterly Report (Jul–Sep 2024, published Mar 2025): male daily wage Tk 583 without food (Tk 425 female); with three meals Tk 487 (male). Seasonal, ~15–20 working days/month → ~Tk 9,000–12,000/month, peak-season harvest spikes much higher.
Ages: 18→9,000; 25→11,000; 35→12,000; 40→12,000; 45→11,000; 50→10,000; 55→8,500. Confidence H (daily rate)/M (monthly).

**Fisherman** — SELFEMPLOYEDINCOME — ISCO 6222 — Start 16, Retire ~60 — Archetype: Hump-shaped. Highly seasonal/variable.
Ages: 18→9,000; 25→12,000; 35→15,000; 45→15,000; 55→12,000; 60→9,000. Confidence L.

**Poultry / livestock farmer** — SELFEMPLOYEDINCOME — ISCO 6121 — Start 22, Retire ~62 — Archetype: Gamma/log-normal. Small enterprise, capital-dependent.
Ages: 25→12,000; 30→16,000; 35→20,000; 40→24,000; 45→26,000; 50→25,000; 55→22,000; 60→18,000. Confidence L.

**Tea garden worker** — EMPLOYEESALARY — ISCO 9211 — Start 16, Retire ~58 — Archetype: Near-linear (very flat, low). Tea workers earn among the lowest wages, around Tk 170/day cash plus rations.
Ages: 18→6,000; 25→6,500; 35→7,000; 45→7,000; 55→6,500. Confidence M.

### 3. Informal Urban

**Rickshaw puller** — SELFEMPLOYEDINCOME — ISCO 9331 — Start 20, Retire ~55 — Archetype: Hump-shaped. BILS survey: average Tk 13,382/month in Dhaka; income declines 5–10% over a 15-year span as physical capacity falls; average age 37.
Ages: 20→12,000; 25→13,500; 30→14,000; 35→14,000; 40→13,000; 45→12,000; 50→10,000; 55→8,000. Confidence H (level)/M (curve).

**CNG / auto-rickshaw driver** — SELFEMPLOYEDINCOME — ISCO 8322 — Start 22, Retire ~58 — Archetype: Hump-shaped. ~Tk 500/day net after vehicle deposit/fuel (Dhaka Tribune) → ~Tk 12,000–15,000/month.
Ages: 22→12,000; 30→15,000; 40→15,000; 50→13,000; 58→10,000. Confidence M.

**Bus driver** — EMPLOYEESALARY — ISCO 8331 — Start 25, Retire ~58 — Archetype: Hump-shaped. Minimum Wage Board transport gazette: heavy-with-PSV driver total ~Tk 20,200 (city); light ~Tk 15,440.
Ages: 25→15,000; 30→18,000; 35→20,000; 40→21,000; 45→21,000; 50→20,000; 55→18,000. Confidence M.

**Truck driver** — EMPLOYEESALARY — ISCO 8332 — Start 25, Retire ~58 — Archetype: Hump-shaped. Heavy driver total ~Tk 17,800 (city)/16,680 (other); intercity earn more with trip allowances.
Ages: 25→16,000; 30→19,000; 35→22,000; 40→23,000; 45→22,000; 50→20,000; 55→18,000. Confidence M.

**Street vendor / hawker** — SELFEMPLOYEDINCOME — ISCO 9520 — Start 18, Retire ~60 — Archetype: Gamma/log-normal. Builds with capital/location.
Ages: 20→9,000; 25→12,000; 30→15,000; 35→17,000; 40→18,000; 45→18,000; 50→16,000; 55→14,000; 60→11,000. Confidence L.

**Domestic worker / housemaid** — EMPLOYEESALARY (informal) — ISCO 9111 — Start 14, Retire ~60 — Archetype: Near-linear (very flat). Live-out part-time historically ~Tk 1,000–3,000; full-time live-out now ~Tk 5,000–10,000; very low growth. ~90% of the 10.5 million domestic workforce is female.
Ages: 16→4,000; 20→5,500; 25→7,000; 30→8,000; 35→9,000; 40→9,500; 45→9,500; 50→9,000; 55→8,000. Confidence M.

**Construction laborer (helper)** — EMPLOYEESALARY (casual) — ISCO 9313 — Start 16, Retire ~55 — Archetype: Hump-shaped. Daily ~Tk 500–650 unskilled → ~Tk 13,000–16,000/month when work is steady.
Ages: 18→12,000; 25→15,000; 30→16,000; 35→16,000; 40→15,000; 45→14,000; 50→12,000; 55→10,000. Confidence M.

**Mason / bricklayer** — SELFEMPLOYEDINCOME (skilled, often self-organized) — ISCO 7112 — Start 18, Retire ~58 — Archetype: Hump-shaped. Skilled daily wage well above helper; ~Tk 700–900/day → Tk 18,000–23,000/month.
Ages: 20→15,000; 25→19,000; 30→22,000; 35→24,000; 40→24,000; 45→23,000; 50→21,000; 55→18,000. Confidence M.

**Day laborer (general informal)** — EMPLOYEESALARY (casual) — ISCO 9329 — Start 15, Retire ~58 — Archetype: Hump-shaped.
Ages: 18→9,000; 25→11,000; 35→12,000; 45→11,000; 55→9,000. Confidence M.

### 4. Skilled Trades

**Electrician** — SELFEMPLOYEDINCOME / EMPLOYEESALARY — ISCO 7411 — Start 18, Retire ~60 — Archetype: Logarithmic saturation. Builds skill premium then plateaus.
Ages: 20→14,000; 25→18,000; 30→23,000; 35→27,000; 40→30,000; 45→31,000; 50→30,000; 55→28,000; 60→25,000. Confidence M.

**Plumber** — SELFEMPLOYEDINCOME — ISCO 7126 — Start 18, Retire ~60 — Archetype: Logarithmic saturation.
Ages: 20→13,000; 25→17,000; 30→21,000; 35→25,000; 40→27,000; 45→28,000; 50→27,000; 55→25,000. Confidence L.

**Carpenter** — SELFEMPLOYEDINCOME — ISCO 7115 — Start 17, Retire ~60 — Archetype: Hump-shaped.
Ages: 20→14,000; 25→18,000; 30→22,000; 35→24,000; 40→25,000; 45→24,000; 50→22,000; 55→20,000. Confidence L.

**Welder** — EMPLOYEESALARY — ISCO 7212 — Start 18, Retire ~58 — Archetype: Logarithmic saturation.
Ages: 20→15,000; 25→19,000; 30→24,000; 35→28,000; 40→30,000; 45→30,000; 50→28,000; 55→26,000. Confidence L.

**Mechanic / auto repair** — SELFEMPLOYEDINCOME — ISCO 7231 — Start 16, Retire ~60 — Archetype: Logarithmic saturation. Apprentice low, then workshop owner.
Ages: 18→10,000; 25→18,000; 30→24,000; 35→28,000; 40→30,000; 45→31,000; 50→30,000; 55→28,000; 60→24,000. Confidence L.

**Tailor** — SELFEMPLOYEDINCOME — ISCO 7531 — Start 16, Retire ~62 — Archetype: Gamma/log-normal. Note: an informal weaver case (Md Bilal Hussain, ILO) earned only Tk 6,200/month after 57 years on piece rates — illustrating how informal trades can stay flat for a lifetime; the curve below assumes a more typical urban tailor.
Ages: 18→8,000; 25→14,000; 30→18,000; 35→21,000; 40→22,000; 45→22,000; 50→20,000; 55→18,000; 60→15,000. Confidence L.

### 5. Services / Retail

**Shopkeeper / small business owner** — SELFEMPLOYEDINCOME — ISCO 5221 — Start 22, Retire ~65 — Archetype: Gamma/log-normal. Capital-and-reputation dependent.
Ages: 22→12,000; 25→16,000; 30→22,000; 35→28,000; 40→33,000; 45→35,000; 50→34,000; 55→31,000; 60→26,000; 65→20,000. Confidence L.

**Restaurant waiter** — EMPLOYEESALARY — ISCO 5131 — Start 16, Retire ~55 — Archetype: Logarithmic saturation (low). Often Tk 8,000–14,000 + tips/meals.
Ages: 16→7,000; 20→9,000; 25→11,000; 30→13,000; 35→14,000; 40→14,000; 45→13,000; 50→12,000. Confidence L.

**Cook / chef** — EMPLOYEESALARY — ISCO 5120 — Start 18, Retire ~58 — Archetype: Logarithmic saturation. Hotel chefs far higher than street cooks.
Ages: 18→9,000; 25→15,000; 30→20,000; 35→25,000; 40→28,000; 45→30,000; 50→30,000; 55→28,000. Confidence L.

**Hotel staff** — EMPLOYEESALARY — ISCO 5151 — Start 18, Retire ~58 — Archetype: Concave growth (modest).
Ages: 18→10,000; 25→14,000; 30→18,000; 35→22,000; 40→25,000; 45→26,000; 50→26,000; 55→25,000. Confidence L.

**Security guard** — EMPLOYEESALARY — ISCO 5414 — Start 20, Retire ~60 — Archetype: Near-linear (flat). Start Tk 10,000–14,000; experienced/supervisor Tk 15,000–22,000. (Bangladesh Bank circular set support-staff floor at Tk 24,000 for banks.)
Ages: 20→11,000; 25→13,000; 30→15,000; 35→17,000; 40→18,000; 45→19,000; 50→19,000; 55→18,000; 60→17,000. Confidence M.

**Barber / hairdresser** — SELFEMPLOYEDINCOME — ISCO 5141 — Start 16, Retire ~62 — Archetype: Gamma/log-normal.
Ages: 18→9,000; 25→14,000; 30→18,000; 35→21,000; 40→22,000; 45→22,000; 50→20,000; 55→18,000; 60→15,000. Confidence L.

**Salesperson (retail)** — EMPLOYEESALARY — ISCO 5223 — Start 20, Retire ~58 — Archetype: Logarithmic saturation. ~Tk 12,000–25,000 + commission.
Ages: 20→12,000; 25→16,000; 30→20,000; 35→24,000; 40→26,000; 45→27,000; 50→27,000; 55→25,000. Confidence L.

### 6. Healthcare

**Doctor (MBBS general physician)** — Govt entry CIVILSERVANT (Grade 9, ~Tk 22,000 basic / ~Tk 30,000+ gross); private + private practice SELFEMPLOYEDINCOME — ISCO 2211 — Start 26 (after MBBS+internship), Retire 59 (govt) / 65+ (private practice) — Archetype: Concave sustained growth. Govt salary modest but private chamber practice multiplies income 5–10×.
Ages: 26→35,000; 30→50,000; 35→70,000; 40→95,000; 45→120,000; 50→140,000; 55→150,000; 60→140,000; 65→120,000. Confidence M.

**Specialist doctor (post-graduate)** — SELFEMPLOYEDINCOME / EMPLOYEESALARY — ISCO 2212 — Start 32, Retire ~68 — Archetype: Concave sustained growth (steep). Chamber + surgery fees dominate.
Ages: 32→90,000; 35→130,000; 40→200,000; 45→280,000; 50→350,000; 55→380,000; 60→360,000; 65→300,000. Confidence L.

**Nurse** — CIVILSERVANT (govt, Grade 10) / EMPLOYEESALARY (private) — ISCO 2221 — Start 23, Retire 59 — Archetype: Step-function (govt scale). Govt entry ~Tk 16,000 basic / ~Tk 26,000 gross.
Ages: 23→24,000; 28→30,000; 33→37,000; 38→44,000; 43→52,000; 48→58,000; 53→63,000; 59→68,000. Confidence M.

**Pharmacist** — EMPLOYEESALARY — ISCO 2262 — Start 24, Retire ~60 — Archetype: Concave growth.
Ages: 24→22,000; 30→32,000; 35→42,000; 40→52,000; 45→60,000; 50→65,000; 55→68,000; 60→68,000. Confidence L.

**Community health worker** — EMPLOYEESALARY (NGO/govt) — ISCO 3253 — Start 20, Retire ~58 — Archetype: Near-linear (modest).
Ages: 20→12,000; 25→15,000; 30→18,000; 35→21,000; 40→23,000; 45→24,000; 50→24,000; 55→23,000. Confidence L.

### 7. Education

**Primary school teacher (govt)** — CIVILSERVANT (Grade 13, recently upgraded from 15) — ISCO 2341 — Start 25, Retire 59 — Archetype: Step-function. Entry basic ~Tk 11,000 / gross ~Tk 17,000–20,000; entry-level basic pay ~$103/month is among the lowest in South Asia (TBS).
Ages: 25→18,000; 30→22,000; 35→27,000; 40→32,000; 45→37,000; 50→42,000; 55→47,000; 59→50,000. Confidence H (grade)/M (curve).

**Secondary school teacher (MPO non-govt)** — EMPLOYEESALARY (govt-subsidized MPO) — ISCO 2330 — Start 26, Retire 60 — Archetype: Step-function (flat). MPO basic Tk 12,500–16,000; demands to raise floor to Tk 30,000 unmet.
Ages: 26→20,000; 30→23,000; 35→28,000; 40→33,000; 45→37,000; 50→41,000; 55→44,000; 60→46,000. Confidence M.

**College / university lecturer → professor** — CIVILSERVANT — ISCO 2310 — Start 28, Retire 65 — Archetype: Step-function / concave. Lecturer Grade 9 (~Tk 22,000 basic) rising to professor Grade 3–4.
Ages: 28→35,000; 32→45,000; 36→55,000; 40→68,000; 45→85,000; 50→100,000; 55→115,000; 60→125,000; 65→130,000. Confidence M.

**Madrasa teacher** — EMPLOYEESALARY / SELFEMPLOYEDINCOME — ISCO 2330 — Start 24, Retire ~62 — Archetype: Near-linear (low). MPO madrasas like secondary; qawmi (private) much lower.
Ages: 24→12,000; 30→16,000; 35→20,000; 40→24,000; 45→27,000; 50→29,000; 55→30,000; 60→30,000. Confidence L.

### 8. Government / Public

**Government clerk (NPS Grade 14–16)** — CIVILSERVANT — ISCO 4110 — Start 25, Retire 59 — Archetype: Step-function. Grade 16 basic Tk 9,300 → gross ~Tk 16,000–18,000 with allowances.
Ages: 25→16,000; 30→19,000; 35→23,000; 40→27,000; 45→31,000; 50→35,000; 55→39,000; 59→42,000. Confidence H (grade)/M (curve).

**Police constable** — CIVILSERVANT (Grade 17, basic Tk 9,000, scale 9,000–21,800) — ISCO 5412 — Start 20, Retire 59 — Archetype: Step-function. Entry gross ~Tk 15,285 incl. allowances + rations; +5%/yr.
Ages: 20→15,300; 25→18,000; 30→22,000; 35→26,000; 40→30,000; 45→34,000; 50→38,000; 55→42,000; 59→45,000. Confidence H (entry)/M (curve).

**Army soldier (sepoy)** — CIVILSERVANT — ISCO 0110 — Start 18, Retire ~45–50 (service-length based) — Archetype: Step-function. Soldier basic ~Tk 9,500; gross with rations/allowances higher; promotion to NCO ranks (sergeant Tk 17,000, warrant officer Tk 25,000 basic).
Ages: 18→14,000; 22→17,000; 26→20,000; 30→24,000; 35→29,000; 40→34,000; 45→40,000; 50→45,000. Confidence M.

**Bank officer (state-owned)** — CIVILSERVANT-equivalent (own pay scale) — ISCO 3312 — Start 25, Retire 59 — Archetype: Step-function/concave.
Ages: 25→30,000; 30→40,000; 35→52,000; 40→65,000; 45→80,000; 50→95,000; 55→110,000; 59→120,000. Confidence L.

**Railway worker** — CIVILSERVANT (NPS grades) — ISCO 8312 — Start 22, Retire 59 — Archetype: Step-function. Mirrors clerk/technician NPS grades.
Ages: 22→15,000; 30→20,000; 35→25,000; 40→30,000; 45→35,000; 50→39,000; 55→43,000; 59→46,000. Confidence L.

### 9. White-Collar / Professional

**Bank officer (private)** — EMPLOYEESALARY — ISCO 3312 — Start 24, Retire 60 — Archetype: Concave sustained growth. Bangladesh Bank-mandated entry floor: trainee assistant officer Tk 28,000 (probation), Tk 39,000 regularized.
Ages: 24→39,000; 28→55,000; 32→75,000; 36→95,000; 40→120,000; 45→150,000; 50→180,000; 55→200,000; 60→210,000. Confidence H (entry)/M (curve).

**Accountant** — EMPLOYEESALARY — ISCO 2411 — Start 23, Retire 60 — Archetype: Concave growth. Entry Tk 14,000–23,000; senior Tk 28,000–100,000.
Ages: 23→18,000; 28→28,000; 33→40,000; 38→55,000; 43→70,000; 48→85,000; 53→95,000; 58→100,000. Confidence M.

**Lawyer** — SELFEMPLOYEDINCOME (chamber practice) / EMPLOYEESALARY (firm) — ISCO 2611 — Start 25, Retire ~68 — Archetype: Gamma/log-normal. Fresh advocate Tk 30,000–60,000; 3–7 yrs Tk 60,000–150,000; senior counsel Tk 150,000–400,000.
Ages: 25→35,000; 30→70,000; 35→120,000; 40→180,000; 45→240,000; 50→290,000; 55→310,000; 60→300,000; 65→260,000. Confidence M.

**Engineer (civil / mechanical)** — EMPLOYEESALARY — ISCO 2142 — Start 24, Retire 60 — Archetype: Concave sustained growth. Entry Tk 29,000–35,000; mid Tk 50,000–90,000.
Ages: 24→32,000; 28→45,000; 32→60,000; 36→78,000; 40→95,000; 45→115,000; 50→130,000; 55→145,000; 60→150,000. Confidence M.

**Architect** — EMPLOYEESALARY / SELFEMPLOYEDINCOME — ISCO 2161 — Start 24, Retire ~63 — Archetype: Concave/gamma. Fresh grad Tk 15,000–30,000 (BUET grads to Tk 40,000); mid Tk 40,000–80,000; senior Tk 100,000–200,000.
Ages: 24→22,000; 28→40,000; 32→60,000; 36→80,000; 40→100,000; 45→130,000; 50→160,000; 55→180,000; 60→180,000. Confidence M.

**IT / software developer** — EMPLOYEESALARY — ISCO 2512 — Start 23, Retire 60 — Archetype: Concave sustained growth (steep early). Junior Tk 20,000–45,000; mid ~Tk 50,000–100,000; senior Tk 80,000–150,000+; remote/multinational far higher.
Ages: 23→30,000; 27→55,000; 31→85,000; 35→120,000; 40→160,000; 45→190,000; 50→210,000; 55→220,000; 60→220,000. Confidence M.

**Graphic designer** — EMPLOYEESALARY / SELFEMPLOYEDINCOME — ISCO 2166 — Start 21, Retire ~60 — Archetype: Logarithmic saturation.
Ages: 21→18,000; 25→28,000; 30→40,000; 35→52,000; 40→60,000; 45→65,000; 50→68,000; 55→68,000. Confidence L.

**NGO worker / development professional** — EMPLOYEESALARY — ISCO 2422 — Start 23, Retire 60 — Archetype: Concave growth. BRAC Young Professional Trainee ~Tk 41,000; sector average ~Tk 56,000.
Ages: 23→30,000; 28→45,000; 33→62,000; 38→80,000; 43→100,000; 48→120,000; 53→135,000; 58→145,000. Confidence M.

**Journalist** — EMPLOYEESALARY — ISCO 2642 — Start 24, Retire ~60 — Archetype: Concave growth (modest). Wage-board structure exists but widely under-paid.
Ages: 24→20,000; 28→30,000; 33→42,000; 38→55,000; 43→68,000; 48→80,000; 53→88,000; 58→92,000. Confidence L.

**Telecom / call center worker** — EMPLOYEESALARY — ISCO 4222 — Start 21, Retire ~58 — Archetype: Logarithmic saturation. Entry Tk 15,000–25,000.
Ages: 21→18,000; 25→26,000; 30→35,000; 35→42,000; 40→47,000; 45→50,000; 50→50,000; 55→48,000. Confidence L.

### 10. Business / Self-Employed Professional

**Chartered accountant** — SELFEMPLOYEDINCOME / EMPLOYEESALARY — ISCO 2411 — Start 27, Retire ~65 — Archetype: Concave/gamma. Average ~Tk 70,000/month; top >Tk 150,000.
Ages: 27→55,000; 32→90,000; 37→140,000; 42→190,000; 47→230,000; 52→260,000; 57→270,000; 62→260,000. Confidence M.

**Real estate agent** — SELFEMPLOYEDINCOME — ISCO 3334 — Start 24, Retire ~62 — Archetype: Gamma/log-normal (commission-driven, volatile).
Ages: 24→18,000; 30→35,000; 35→55,000; 40→75,000; 45→90,000; 50→95,000; 55→90,000; 60→75,000. Confidence L.

**Pharmacy owner** — SELFEMPLOYEDINCOME — ISCO 5221 — Start 25, Retire ~65 — Archetype: Gamma/log-normal.
Ages: 25→20,000; 30→32,000; 35→45,000; 40→58,000; 45→68,000; 50→72,000; 55→70,000; 60→62,000; 65→52,000. Confidence L.

**Freelancer (online / IT freelancing)** — SELFEMPLOYEDINCOME — ISCO 2512/2166 — Start 20, Retire ~55 (self-determined) — Archetype: Logarithmic saturation (fast early ramp). ~650,000 active freelancers (Oxford Internet Institute / ICT Division), avg ~$500–700/month (Tk 60,000–84,000, Payoneer 2025); beginners Tk 22,000–88,000, intermediate Tk 88,000–275,000.
Ages: 20→30,000; 24→70,000; 28→110,000; 32→150,000; 36→170,000; 40→180,000; 45→175,000; 50→160,000; 55→140,000. Confidence M.

### 11. Migrant / Remittance Context
Overseas migrant workers (Gulf/Malaysia construction, domestic, semi-skilled) are not a domestic income curve but a major economic flow: remittances are one of Bangladesh's largest forex sources (alongside RMG). A typical migrant laborer earns the equivalent of Tk 30,000–60,000/month abroad, far above domestic informal wages, which is the primary pull factor. For lifecycle modeling, migrants can be treated as a SELFEMPLOYEDINCOME/EMPLOYEESALARY hybrid with a sharp income step at departure (~age 22–25), a plateau of 5–15 years abroad, and a return to lower domestic self-employment income.

## Curve Archetype Summary

1. **Step-function (seniority pay scales):** ALL civil servants — govt clerk, police constable, army soldier, govt primary/secondary teacher, university lecturer→professor, nurse (govt), railway worker, state-owned bank officer. Driven by NPS 5% annual increments + grade promotions, hard stop at 59.
2. **Logarithmic saturation (steep early, then plateau):** garment operator, textile worker, quality inspector, electrician, plumber, welder, mechanic, graphic designer, telecom/call-center, salesperson, restaurant cook, freelancer (fast ramp).
3. **Concave sustained growth (white-collar steady):** private bank officer, accountant, engineer, IT developer, NGO professional, pharmacist, journalist, doctor (govt+practice), hotel staff.
4. **Gamma / log-normal (self-employed: slow start, peak 45–55, late decline):** farmer, poultry farmer, street vendor, shopkeeper, tailor, barber, lawyer, chartered accountant, real estate agent, pharmacy owner, architect, specialist doctor.
5. **Hump-shaped (manual: peak ~40–45, physical decline):** agricultural day laborer, fisherman, rickshaw puller, CNG driver, bus driver, truck driver, construction laborer, mason, carpenter, general day laborer.
6. **Near-linear (flat, low growth):** tea garden worker, domestic worker, community health worker, madrasa teacher, security guard.

## Recommendations

1. **Calibrate the model in two tiers.** Tier 1 (formal, ~15% of workforce): use confirmed anchors — NPS grades for civil servants, Bangladesh Bank Tk 39,000 floor for private bankers, Tk 12,500 RMG minimum. Tier 2 (informal, ~85%): use flat/hump curves with the LFS 2024 Tk 15,554 average as the gravitational center, since precise age-disaggregated data does not exist.
2. **Use the archetype, not the point estimates, as the primary model object.** Most age-by-age figures here are triangulated; the *shape* (step / log / concave / gamma / hump / linear) and the *entry and peak anchors* are the robust elements. Fit curves to (entry wage, peak wage, peak age, retirement age) per archetype.
3. **Apply the festival-bonus multiplier separately:** annual income ≈ 13–14× monthly gross for formal employees with ≥1 year service; ~12× for informal workers (no bonus). Do not bake the bonus into the monthly curve.
4. **Model retirement as a hard discontinuity at 59 for all CIVILSERVANT curves** and as a gradual health-driven decline (starting ~45–50) for manual/informal curves. Use 60 for private formal, 65 for academics/judges/self-employed professionals.
5. **Thresholds that would change the calibration:** (a) implementation of the 9th National Pay Scale (would shift all civil-servant curves up ~30–50%); (b) a new RMG minimum-wage revision (next due ~2028) — would re-anchor the entire informal floor; (c) release of BBS age- or occupation-disaggregated wage tables from LFS 2024 (would let Tier-2 curves move from "L" to "M/H" confidence).
6. **For the JSON build:** store per profession `{name, isco08, employment_type, start_age, retirement_age, archetype, anchor_points:[{age, gross_monthly_bdt}], confidence, source}`. Flag every "L" confidence curve so downstream users know it is a reasoned estimate, not measured data.

## Caveats
- **Sparse official age-disaggregated data.** Bangladesh has no public age×occupation wage matrix. BBS LFS reports give occupation and sector averages but not earnings-by-age. Every income *curve* here is a reasoned reconstruction; only the entry/floor anchors (NPS grades, minimum wages, the BBS agricultural daily wage of Tk 583 male / Tk 425 female without food, Jul–Sep 2024) and sector averages are directly sourced.
- **Crowd-sourced aggregators are unreliable.** Glassdoor, SalaryExplorer, PayScale, Paylab figures often have tiny samples (sometimes n=1–14) and internally inconsistent monthly-vs-annual labeling (e.g., Glassdoor "Senior Software Engineer BDT 136,250 per year" is clearly mislabeled). They are used here only for triangulation, not as primary anchors. The subagent specifically flagged SalaryExplorer bus/truck-driver figures (~Tk 8,000–9,000) as implausibly low versus the official transport minimum-wage gazette (Tk 16,680–20,200); the official figures were used instead.
- **Informal income is volatile and cash-based**, varying by season, location, and health; single-point monthly figures mask high variance. Rickshaw/agriculture/fishing especially.
- **Self-employed professional ceilings are wide.** Doctors, lawyers, CAs, and architects have very long right tails (private practice, firm partnership); the curves represent typical practitioners, not the elite tail.
- **Nominal vs real.** All figures are nominal 2025–2026 BDT. With CPI inflation of ~9–10% (9.13% in February 2026 per BBS/Trading Economics), real lifetime growth is materially flatter, particularly for the 5%-increment civil-servant and RMG curves, which lose real value year-on-year.
- **2026 policy flux.** A 9th Pay Scale and civil-service retirement-age changes were under active discussion in 2026 but not enacted as of this report; figures reflect the still-current 2015 NPS plus the FY2025–26 ~10% special allowance.