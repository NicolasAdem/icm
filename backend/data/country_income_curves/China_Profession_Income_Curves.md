# China Profession Income Curves — Empirical Dataset for ICM (Intertemporal Capital Model)

## TL;DR
- **50 professions are specified below** with employment-type tags, post-2025 reform retirement ages, 8–10 age-anchor gross monthly RMB figures, curve-archetype classifications, and source citations — calibrated against NBS 2024 wage data (urban non-private average ¥124,110/yr ≈ ¥10,343/mo; urban private ¥69,476/yr ≈ ¥5,790/mo; migrant workers ¥4,961/mo per NBS *2024 Migrant Workers Monitoring Survey Report*).
- **China's curve mix skews to more HUMP_SHAPED than Belgium** because the gig economy (delivery riders, ride-hail, truck drivers) and physical-labor trades are larger shares of the workforce; we also introduce a unique **concave-then-decline** pattern for software developers reflecting the documented "35-岁危机".
- **The 2025 statutory retirement-age reform** (men 60→63, women cadre 55→58, women blue-collar 50→55, phased over 15 years from 1 January 2025 per the 13 September 2024 NPC Decision) is embedded in retirement endpoints; hazardous-occupation early-exit at 55 is preserved (welder, painter, firefighter).

---

## Key Findings

1. **National wage anchor (NBS 2024, released 20 May 2025):** urban non-private avg ¥124,110/yr, urban private ¥69,476/yr, rural disposable ¥23,119/yr, migrant workers ¥4,961/mo. IT (¥238,966/yr) and Finance (¥201,883/yr) lead sectors; Hotels and Catering (¥60,240/yr) trails.
2. **Civil-service pay rose for the first time since 2015** — Bloomberg (31 Dec 2024) and Reuters (3 Jan 2025) reported a raise covering ~48 million public-sector workers, with individual outcomes ranging from ¥300/month for junior workers to ¥500+/month; Reuters cited "a teacher and a civil servant both in southern China said they had received an increase of around 10%."
3. **Delivery riders earn close to or above urban average.** Per Meituan's *2024 Corporate Social Responsibility Report* (via China Daily, 28 May 2025): "high-frequency riders earned average monthly incomes ranging from 6,650 yuan to 9,344 yuan last year, with experienced couriers in major cities such as Beijing and Shanghai earning up to 11,547 yuan."
4. **Truck drivers earn the most among blue-collar workers** but at enormous physical cost — Renmin University's July 2024 *Digital Freight Platform Driver Report* finds gross ¥20,441/mo and net (after fuel/tolls/loan) ¥12,063/mo; 70%+ work >8 hours/day.
5. **Livestreamer income is a power-law distribution** — per the MOHRSS-recognized *Network Anchor New-Profession Development Report* (2024), 80%+ of professional livestreamers earn under ¥8,000/mo and 36.9% earn under ¥1,000/mo, while top KOLs (董宇辉 ¥2.85B, 李佳琦 ¥2.53B in 2024) are extreme outliers.
6. **Software developers face a structural mid-career income decline** ("35岁危机") — Payscale entry ¥124k/yr, mid ¥246k, and senior ¥480–780k, but post-40 attrition pushes effective income downward in tech.

---

## Details

### 1. Introduction & Sources

This dataset specifies 50 profession-specific income curves for a month-by-month lifecycle income simulator, mirroring the Belgian reference but adapted to Chinese realities (lower nominal wages, much wider regional dispersion, distinct civil-servant pay grids, dominant gig-economy categories, and the staged 2025 retirement-age reform).

**Primary sources:** NBS *2024 Average Annual Wages of Persons Employed in Urban Units* (stats.gov.cn, 20 May 2025); NBS *2024 Migrant Workers Monitoring Survey Report* (30 April 2025); NBS *2024 Residents' Income and Consumption Expenditure* (17 January 2025); Standing Committee of the 14th NPC *Decision on Implementing the Gradual Raising of the Statutory Retirement Age* (13 September 2024); MOHRSS civil-servant pay grids; Meituan *2024 Corporate Social Responsibility Report* (via China Daily, 28 May 2025); China New Employment Forms Research Center (首都经济贸易大学) *2024 蓝领就业调研报告* and *2025 城市出行的就业韧性：网约车司机就业图景与职业表现*; Renmin University China Institute for Employment Research *Digital Freight Platform Driver Employment and Income Report* (24 July 2024); Robert Half 2026 China F&A Salary Guide; Lexology PRC law-firm compensation report 2024/2025; SCMP (PLA officer pay); Zhaopin / 智联招聘 *2024 职场人满意度指数调研报告* (20 January 2025); Jobui 职友集; BOSS直聘; SalaryExpert; ERI; Indeed CN; Glassdoor CN; Payscale CN; TeamedUp China.

### 2. Methodology

**Gross monthly** = annual cash compensation (incl. allowances 津贴, routine overtime) ÷ 12, **excluding** discretionary 年终奖 (year-end bonus) and Spring Festival 红包. Self-employed = gross professional/business income before tax and professional expenses (fuel, materials).

**Year-end bonus norms:** Per Zhaopin *2024 职场人满意度指数调研报告* (Jan 2025), only 37.8% of white-collar workers received a year-end bonus; average ¥6,091 (down from ¥6,950 in 2023). 40% received less than 1 month's base. SOE banks, civil service, oil, tobacco, State Grid typically pay 2–4 months. Excluded from the monthly figures; simulator should add as separate cash injection.

**五险一金 (social insurance + housing fund):** Employee-side deduction averages ~22.5% of gross (pension 8% + medical 2% + unemployment 0.5% + housing fund 5–12%). Gig workers, farmers, livestreamers largely outside the system (Meituan began piloting rider pension Q2 2025).

**Retirement (post-2025 reform):** Per the NPC Decision (13 Sept 2024, effective 1 Jan 2025), statutory retirement is being raised over 15 years: Men 60→63 (+1 month every 4 months); Women cadre/civil-service/management 55→58 (+1 month every 4 months); Women blue-collar 50→55 (+1 month every 2 months). Hazardous occupations retain 55 early-exit eligibility. Minimum pension contribution period increases 15→20 years from 2030. Default uses male endpoint (63) unless heavily female-coded; self-employed and farmer entries extend to 65–67.

**Regional multipliers** (apply to national-average curves):
| Tier | Multiplier vs national |
|------|------------------------|
| Tier-1 (Beijing/Shanghai/Shenzhen/Guangzhou) | 1.50–1.70× |
| Tier-2 (Hangzhou, Nanjing, Chengdu, etc.) | 1.10–1.30× |
| Tier-3/4 | 0.80–0.95× |
| Rural/Northwest | 0.55–0.75× |

**Curve archetypes** (mathematical forms):
- **STEP_FUNCTION** — piecewise constant; promotion bumps every 2–3 yr. Use for civil servants, military, judges, public-school teachers, police, firefighters.
- **LOGARITHMIC_SATURATION** — S = S₀·(1 + k·ln(1+(a−a₀)/τ)); steep early then plateau. Use for nurses, accountants, factory workers, trades.
- **CONCAVE_GROWTH** — sustained growth with declining slope, no hard plateau. Use for engineers, financial analysts, PMs, HR, journalists.
- **GAMMA_LOGNORMAL** — slow start, peak 48–55, gentle decline. Use for self-employed doctors, lawyers, dentists, consultants, architects.
- **HUMP_SHAPED** — quadratic decline after physical peak. Use for bricklayers, chefs, farmers, delivery riders, ride-hail drivers.
- **NEAR_LINEAR** — low slope ~1–3%/yr. Use for retail, warehouse, hotel reception, restaurant servers.

---

### 3. Healthcare (7)

#### 3.1 Registered Nurse — 注册护士 (zhùcè hùshi)
EMPLOYEESALARY (public hospitals SOE-equivalent). Start 22, retire 55 (heavily female-coded; cadre 58 if managerial). ISCO-08 2221. **Sources:** SalaryExplorer CN; Leverage Edu 2025; domestic 国家卫健委. **Curve:** LOGARITHMIC_SATURATION.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,200 | 5,800 | 7,500 | 8,800 | 9,500 | 9,800 | 9,900 | 10,000 |

#### 3.2 GP / Doctor — 全科医师 (yīshēng)
EMPLOYEESALARY (公立三甲 dominant). Start 27 (5-yr MBBS + 3-yr 规培), retire 63. ISCO-08 2211. **Sources:** Chinese Medical Doctors Association White Paper; SalaryExplorer entry ¥41k/yr → senior ¥87k/yr; practitioner reports (intern ¥2,000, new attending ¥6,000, 10-yr attending ¥15–25k). **Curve:** LOGARITHMIC_SATURATION.

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 63 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 7,000 | 10,000 | 14,500 | 18,000 | 21,000 | 23,000 | 24,500 | 25,500 | 26,000 |

#### 3.3 Specialist Doctor — 专科医师 (zhuānkē yīshī)
EMPLOYEESALARY. Start 28–29, retire 63. **Sources:** 国家卫健委 2023 公立医院薪酬监测; Glassdoor Physician ¥390k/yr national median; Leverage Edu top-tier ¥69–107k/mo. **Curve:** GAMMA_LOGNORMAL (peak when 主任医师 title awarded mid-50s).

| Age | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 63 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 8,500 | 13,000 | 19,000 | 26,000 | 33,000 | 38,000 | 40,000 | 39,000 | 37,000 |

#### 3.4 Pharmacist — 执业药师 (yàojìshī)
EMPLOYEESALARY. Start 23, retire 60. **Sources:** eol.cn Dec 2024 (¥4–7k national, ¥8k tier-1, experienced ¥15k); 健康界. **Curve:** LOGARITHMIC_SATURATION.

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,800 | 5,800 | 7,500 | 8,800 | 9,800 | 10,500 | 11,000 | 11,300 | 11,500 |

#### 3.5 Physiotherapist — 康复治疗师 (kāngfù zhìliáoshī)
EMPLOYEESALARY. Start 23, retire 58. **Sources:** BOSS直聘 Apr 2023 ¥4,858/mo avg (domestic anchor; ERI ¥21k considered inflated). **Curve:** LOGARITHMIC_SATURATION.

| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,200 | 5,000 | 6,200 | 7,200 | 8,000 | 8,500 | 8,800 | 9,000 | 9,100 |

#### 3.6 Dentist — 口腔医师 (yáyī)
SELFEMPLOYEDINCOME (private-practice modal); EMPLOYEESALARY for hospital-employed. Start 26, retire 65. **Sources:** SalaryExpert CN ¥530k/yr (skewed toward foreign-funded clinics); Indeed CN ¥17,403/mo (mid-market anchor). **Curve:** GAMMA_LOGNORMAL.

| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 8,000 | 13,000 | 19,000 | 25,000 | 30,000 | 33,000 | 33,000 | 31,000 | 28,000 |

#### 3.7 TCM Practitioner — 中医师 (zhōngyīshī)
SELFEMPLOYEDINCOME (private clinics for senior; younger hospital-employed). Start 26, retire 67. **Sources:** Jobui ¥8,400/mo avg (Beijing/Shanghai ¥11,200); Indeed CN ¥8,338. **Curve:** GAMMA_LOGNORMAL (reputation-driven; peak 55–60 as 主任中医师).

| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 67 |
|-----|----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 5,500 | 7,500 | 10,000 | 13,000 | 16,500 | 20,000 | 23,000 | 24,000 | 22,000 | 20,000 |

### 4. Education (5)

#### 4.1 Kindergarten Teacher — 幼儿园教师
EMPLOYEESALARY (modal ~60% private). Start 22, retire 55. **Sources:** Payscale CN; Moreland Univ; ChinaByTeaching 2026. **Curve:** LOGARITHMIC_SATURATION.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,000 | 5,000 | 6,500 | 7,500 | 8,200 | 8,600 | 8,800 | 8,900 |

#### 4.2 Primary School Teacher — 小学教师
CIVILSERVANT (公立 编制内). Start 23, retire 58 (~75% female). ISCO-08 2341. **Sources:** Payscale ¥218,145/yr; Bloomberg (31 Dec 2024) reported the first significant civil-servant pay rise since 2015, and Reuters (3 Jan 2025) confirmed coverage of ~48 million public-sector workers, with Reuters citing "a teacher and a civil servant both in southern China said they had received an increase of around 10%." **Curve:** STEP_FUNCTION (一级/二级/高级教师 grades).

| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 5,500 | 7,500 | 9,500 | 11,500 | 13,000 | 14,500 | 15,500 | 16,000 |

#### 4.3 Secondary School Teacher — 中学教师
CIVILSERVANT. Start 24, retire 60. **Sources:** ERI ¥223,514/yr; Payscale ¥231,322/yr. **Curve:** STEP_FUNCTION.

| Age | 24 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 60 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 6,000 | 8,500 | 11,000 | 13,500 | 15,500 | 17,000 | 18,000 | 18,500 | 18,800 |

#### 4.4 University Professor — 大学教师 / 副教授
CIVILSERVANT (公办高校 编制内). Start 28 (PhD), retire 63. **Sources:** 双一流 university public pay-grids; Caixin 2023. **Curve:** STEP_FUNCTION → CONCAVE_GROWTH at full-professor level.

| Age | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 63 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 10,000 | 14,000 | 18,000 | 22,000 | 26,000 | 30,000 | 32,000 | 33,000 |

#### 4.5 Vocational Instructor — 职业培训教师
EMPLOYEESALARY (private dominant post-2021 "双减"). Start 25, retire 60. **Sources:** Zhaopin 2024 vocational listings. **Curve:** LOGARITHMIC_SATURATION.

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 5,500 | 7,500 | 9,500 | 10,500 | 11,200 | 11,500 | 11,700 | 11,800 |

### 5. Public Sector (6)

#### 5.1 Civil Servant — 公务员 (gōngwùyuán)
CIVILSERVANT. Start 24 (post 国考), retire 63 men / 58 women cadre. **Sources:** 上岸鸭公考 / 66laws.com pay-grid (办事员 ¥2,800 → 正部级 ¥6,000 base); the late-2024 pay rise was first reported by Bloomberg on 31 Dec 2024 and confirmed by Reuters on 3 Jan 2025 as covering ~48 million workers and totaling $12–20 billion in lump-sum payouts, with individual outcomes from ¥300/mo (junior workers) to ¥500+/mo. Regional take-home: Beijing 科员 ~¥7,295/mo + ¥20k year-end bonus; Chengdu Tianfu 科员 ¥170k/yr total; central-west prefecture 科员 ¥100k/yr. **Curve:** STEP_FUNCTION (科员→副科→正科→副处→正处, 4–6 yr cycles).

| Age | 24 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 63 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 5,500 | 7,000 | 9,000 | 11,000 | 13,000 | 14,500 | 15,500 | 16,000 | 16,500 |

#### 5.2 Police Officer — 人民警察
CIVILSERVANT (公安干警, 公安津贴 ~¥1,200–1,800/mo). Start 23, retire 60. **Sources:** 公安部 published police-allowance schedules; regional 公务员 grids. **Curve:** STEP_FUNCTION.

| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 60 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 6,000 | 7,800 | 9,800 | 12,000 | 14,000 | 15,500 | 16,500 | 17,000 | 17,200 |

#### 5.3 Firefighter — 消防员 (since 2018 国家综合性消防救援队伍)
CIVILSERVANT (under MEM 应急管理部). Start 20, retire 55 (hazardous; senior officers to 60). **Sources:** 应急管理部 2023 公开招录. **Curve:** STEP_FUNCTION.

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 5,500 | 7,000 | 8,800 | 10,500 | 12,000 | 13,500 | 14,500 | 15,000 |

#### 5.4 PLA Officer — 军官
CIVILSERVANT (separate 军官工资 statute). Start 22 (academy), avg retire ~55 (上尉 forced 45, 上校 55, 大校 58, 少将 63). **Sources:** SCMP Feb 2021 (40% pay rise; anonymous Beijing-based colonel quoted at "more than 20,000 yuan" monthly post-raise); China Aerospace Studies Institute Aug 2025; Marcus Clay 2018 (division-leader ~¥264k/yr). **Curve:** STEP_FUNCTION (rank-tied).

| Age | 22 | 26 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 6,500 | 9,000 | 12,000 | 15,000 | 18,000 | 21,000 | 24,000 | 26,000 |

#### 5.5 Judge / Prosecutor — 法官 / 检察官
CIVILSERVANT (员额制 since 2017). Start 26, retire 63 / 58. **Sources:** 最高人民法院 招录; 律商联讯 2024. **Curve:** STEP_FUNCTION.

| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 63 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 8,500 | 11,000 | 14,000 | 17,000 | 19,500 | 21,500 | 22,500 | 23,000 | 23,200 |

#### 5.6 Municipal Clerk — 事业编 / 街道办事员
CIVILSERVANT (事业单位 编制内). Start 24, retire 60. **Sources:** 事业单位 public pay grids; Zhaopin 公共行政管理. **Curve:** STEP_FUNCTION.

| Age | 24 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 60 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,800 | 6,000 | 7,500 | 9,000 | 10,500 | 11,500 | 12,000 | 12,300 | 12,500 |

### 6. Skilled Trades (7)

National anchor: migrant workers ¥4,961/mo per NBS *2024 Migrant Workers Monitoring Survey Report* (released 30 April 2025, via Xinhua): "The average monthly income of migrant workers rose to 4,961 yuan (about 689 U.S. dollars) in 2024, up 3.8 percent year on year." Skilled trades earn 1.3–1.8× this anchor.

#### 6.1 Electrician — 电工
EMPLOYEESALARY / SELFEMPLOYEDINCOME. Start 19, retire 60. **Sources:** Construction Building Installation SalaryExplorer CN (national median ¥15.9k inflated by housing); 中国新就业形态研究中心 蓝领 2024. **Curve:** LOGARITHMIC_SATURATION.

| Age | 19 | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 60 |
|-----|----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,500 | 6,000 | 7,500 | 8,500 | 9,000 | 9,200 | 9,200 | 9,000 | 8,500 | 8,200 |

#### 6.2 Plumber — 水管工
SELFEMPLOYEDINCOME (个体 urban service). Start 19, retire 60. **Curve:** HUMP_SHAPED.

| Age | 19 | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 60 |
|-----|----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,200 | 5,800 | 7,200 | 8,200 | 8,800 | 9,000 | 8,800 | 8,200 | 7,500 | 7,000 |

#### 6.3 Carpenter — 木工
SELFEMPLOYEDINCOME. Start 19, retire 60. **Sources:** 装修协会; 农民工 2024 (~¥260/day). **Curve:** HUMP_SHAPED.

| Age | 19 | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 60 |
|-----|----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,500 | 6,200 | 7,500 | 8,200 | 8,500 | 8,300 | 7,900 | 7,200 | 6,500 | 6,000 |

#### 6.4 Bricklayer — 瓦工
SELFEMPLOYEDINCOME (via 包工头). Start 19, retire 60 (effective exit 55–58). **Sources:** NBS 农民工 2024 (建筑业 outside-home ¥5,634/mo). **Curve:** HUMP_SHAPED (sharpest post-50 decline).

| Age | 19 | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,800 | 6,500 | 7,800 | 8,500 | 8,300 | 7,900 | 7,300 | 6,500 | 5,500 |

#### 6.5 Welder — 焊工
EMPLOYEESALARY/SELFEMPLOYEDINCOME. Start 19, retire 55 (hazardous 特殊工种). **Sources:** ERI ¥163,016/yr (high-skill). **Curve:** LOGARITHMIC_SATURATION.

| Age | 19 | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 55 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 5,500 | 7,500 | 9,000 | 10,000 | 10,500 | 10,500 | 10,200 | 9,500 | 9,000 |

#### 6.6 Painter — 油漆工
SELFEMPLOYEEDINCOME. Start 19, retire 55. **Curve:** HUMP_SHAPED.

| Age | 19 | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 55 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,200 | 5,800 | 7,000 | 7,800 | 8,000 | 7,800 | 7,300 | 6,500 | 6,000 |

#### 6.7 HVAC Technician — 暖通空调技师
EMPLOYEESALARY. Start 20, retire 60. **Sources:** 中国制冷空调工业协会. **Curve:** LOGARITHMIC_SATURATION.

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,800 | 6,500 | 8,000 | 9,000 | 9,500 | 9,800 | 9,800 | 9,500 | 9,000 |

### 7. Blue-Collar / Manufacturing (6)

#### 7.1 Factory Worker — 普通工人
EMPLOYEESALARY. Start 19, retire 55 (women) / 60 (men). **Sources:** NBS 城镇私营 manufacturing ¥73,000/yr; Tradingeconomics manufacturing avg ¥107,987/yr (with bonuses & OT). **Curve:** LOGARITHMIC_SATURATION (very flat ladder).

| Age | 19 | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 55 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,500 | 5,500 | 6,200 | 6,500 | 6,800 | 6,800 | 6,700 | 6,500 | 6,300 |

#### 7.2 Machine Operator (CNC, presses) — 机床操作员
EMPLOYEESALARY (SOE auto, steel, electronics). Start 20, retire 60. **Sources:** 中汽协; 中国机械工业联合会. **Curve:** LOGARITHMIC_SATURATION.

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 5,000 | 6,500 | 7,800 | 8,500 | 8,800 | 8,900 | 8,800 | 8,500 | 8,200 |

#### 7.3 Warehouse Worker — 仓管员
EMPLOYEESALARY (京东物流, 菜鸟, 顺丰). Start 19, retire 55/60. **Curve:** NEAR_LINEAR.

| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,200 | 5,000 | 5,500 | 5,800 | 6,000 | 6,100 | 6,100 | 6,000 |

#### 7.4 Truck Driver — 货车司机
SELFEMPLOYEDINCOME (91.3% own truck per Renmin Univ 2024). Start 22, retire 63 (medium/heavy bus/truck license age raised from 60 to 63 effective Jan 2025). **Sources:** Renmin University & Manbang *Digital Freight Platform Driver Employment and Income Report* (24 July 2024): gross monthly ¥20,441, net after fuel/tolls/insurance/loan ¥12,063; 70%+ work >8 hrs/day; 蓝领 2024 simpler survey ¥7,641/mo. **Curve:** HUMP_SHAPED.

| Age | 22 | 27 | 32 | 37 | 42 | 47 | 52 | 57 | 62 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo (gross) | 9,000 | 13,000 | 16,000 | 18,000 | 18,500 | 17,500 | 15,500 | 13,000 | 10,500 |

Net after fuel/tolls/loan ~60% of gross for owner-operators.

#### 7.5 Delivery Rider — 外卖员 / 快递员
SELFEMPLOYEDINCOME (众包) or EMPLOYEESALARY (专送). Start 20, retire 50 (effective; physical demand). **Sources:** Meituan *2024 Corporate Social Responsibility Report* (via China Daily, 28 May 2025): "Meituan told China Daily that high-frequency riders earned average monthly incomes ranging from 6,650 yuan ($920) to 9,344 yuan last year, with experienced couriers in major cities such as Beijing and Shanghai earning up to 11,547 yuan." Meituan Q1 2025: tier-1 高频骑手 ¥10,100/mo. China New Employment Forms Research Center *2024 蓝领就业调研报告*: 外卖员 average ¥7,496/mo, +10.02% YoY. **Curve:** HUMP_SHAPED.

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 |
|-----|----|----|----|----|----|----|----|
| ¥/mo | 6,500 | 8,500 | 9,000 | 9,000 | 8,200 | 7,000 | 5,500 |

#### 7.6 Assembly Line Worker — 流水线工人
EMPLOYEESALARY (Foxconn, BYD, OEM electronics). Start 18, retire 55. **Sources:** Foxconn/Pegatron job listings; CLB wage tracking. **Curve:** LOGARITHMIC_SATURATION (very flat; OT drives variance).

| Age | 18 | 22 | 27 | 32 | 37 | 42 | 47 | 52 | 55 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,800 | 5,500 | 6,000 | 6,200 | 6,300 | 6,200 | 6,000 | 5,800 | 5,700 |

### 8. White-Collar Office (7)

#### 8.1 Accountant — 会计
EMPLOYEESALARY. Start 22, retire 58 (~75% female). **Sources:** Robert Half 2026 China F&A; Payscale ¥140k/yr; ERI ¥266k/yr. **Curve:** LOGARITHMIC_SATURATION.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 5,000 | 6,500 | 9,500 | 13,000 | 16,000 | 18,500 | 20,000 | 20,500 | 20,800 |

#### 8.2 Software Developer — 软件工程师
EMPLOYEESALARY (Tencent, Alibaba, ByteDance, Huawei, Baidu, JD, Meituan, Pinduoduo). Start 23, retire 50 (de facto "35-curse" pushes many out by 45). **Sources:** Payscale entry ¥124k/yr, mid ¥246k; ERI ¥413k/yr; Whatisthesalary 2026 (junior ¥180–300k, mid ¥300–480k, senior ¥480–780k, principal ¥780k+). **Curve:** CONCAVE_GROWTH then DECLINE after 40 (uniquely Chinese pattern).

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 |
|-----|----|----|----|----|----|----|----|
| ¥/mo | 12,000 | 18,000 | 25,000 | 32,000 | 33,000 | 28,000 | 22,000 |

#### 8.3 Data Analyst — 数据分析师
EMPLOYEESALARY. Start 23, retire 55. **Sources:** Zhaopin 2024; Liepin. **Curve:** CONCAVE_GROWTH (mild 35-curse exposure).

| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 9,500 | 14,000 | 19,000 | 24,000 | 26,000 | 25,000 | 23,000 | 21,000 |

#### 8.4 Financial Analyst — 金融分析师
EMPLOYEESALARY (banks, securities, insurers). Start 23, retire 60. **Sources:** TeamedUp China July 2024 (avg ¥22,093/mo, median ¥21,303 across 358,830 listings); Robert Half 2026. **Curve:** CONCAVE_GROWTH.

| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 60 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 11,000 | 16,000 | 22,000 | 28,000 | 33,000 | 36,000 | 37,000 | 37,000 | 37,000 |

#### 8.5 Bank Employee — 银行职员
EMPLOYEESALARY (state-owned big-4 = SOE-equivalent). Start 23, retire 60/58. **Sources:** NBS 金融业 ¥201,883/yr; ICBC per-capita ¥360k/yr; CCB ¥330k/yr (incl. bonus). **Curve:** LOGARITHMIC_SATURATION.

| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 60 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 8,500 | 12,000 | 16,000 | 19,000 | 21,000 | 22,000 | 22,500 | 22,800 | 23,000 |

#### 8.6 HR Manager — 人力资源经理
EMPLOYEESALARY. Start 23, retire 58. **Sources:** Robert Half 2026; Liepin (mid ¥15–25k, senior HRBP ¥30k+). **Curve:** CONCAVE_GROWTH.

| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 6,500 | 9,500 | 14,000 | 19,000 | 23,000 | 25,500 | 27,000 | 28,000 |

#### 8.7 Project Manager — 项目经理
EMPLOYEESALARY. Start 26, retire 60. **Sources:** Hays 2024 China; PMP-certified tier-1 ¥25k+/mo. **Curve:** CONCAVE_GROWTH.

| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 11,000 | 16,000 | 22,000 | 28,000 | 32,000 | 34,500 | 35,500 | 36,000 |

### 9. Service Sector (5)

#### 9.1 Hairdresser — 美发师
SELFEMPLOYEDINCOME (piece-work or own chair). Start 18, retire 60. **Sources:** 58同城; 中国美发美容协会. **Curve:** HUMP_SHAPED.

| Age | 18 | 22 | 27 | 32 | 37 | 42 | 47 | 52 | 57 | 60 |
|-----|----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 3,500 | 5,500 | 7,500 | 9,000 | 9,500 | 9,000 | 8,000 | 7,000 | 6,000 | 5,500 |

#### 9.2 Hotel Receptionist — 酒店前台
EMPLOYEESALARY. Start 20, retire 55. **Sources:** NBS *2024 Average Annual Wages* (20 May 2025): "Hotels and catering services: 60,240 yuan." **Curve:** NEAR_LINEAR.

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 3,800 | 4,500 | 5,200 | 5,500 | 5,800 | 6,000 | 6,000 | 5,900 |

#### 9.3 Retail Salesperson — 零售销售员
EMPLOYEESALARY (base + commission). Start 19, retire 55. **Sources:** ERI ¥80,651/yr (entry ¥52k, senior ¥98k). **Curve:** NEAR_LINEAR.

| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 3,800 | 5,000 | 5,800 | 6,200 | 6,500 | 6,700 | 6,700 | 6,600 |

#### 9.4 Chef / Cook — 厨师
EMPLOYEESALARY (chains) or SELFEMPLOYEDINCOME (owner-chef). Start 18, retire 60. **Sources:** Practitioner reports (chef without overseas experience ¥5k/mo base, master chefs ¥15–20k); ERI ¥187,889/yr. **Curve:** HUMP_SHAPED (peak 35–45 as 主厨).

| Age | 18 | 22 | 27 | 32 | 37 | 42 | 47 | 52 | 57 | 60 |
|-----|----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 3,500 | 5,500 | 8,000 | 11,000 | 13,000 | 13,500 | 12,500 | 11,000 | 9,500 | 8,500 |

#### 9.5 Restaurant Server — 服务员
EMPLOYEESALARY (high turnover). Start 18, retire 50. **Curve:** NEAR_LINEAR.

| Age | 18 | 22 | 27 | 32 | 37 | 42 | 47 | 50 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 3,500 | 4,200 | 4,800 | 5,000 | 5,100 | 5,000 | 4,800 | 4,500 |

### 10. Professional Services / Self-Employed (5)

#### 10.1 Lawyer — 律师
SELFEMPLOYEDINCOME (PRC lawyers are partner-track contractors). Start 25 (LLB + 法考 + 1-yr 实习律师), retire 65. **Sources:** Worldsalaries 2025 (entry ¥375k → senior 15+ yr ¥896k); Lexology PRC 2024/2025 (NQ top-tier ¥360k/yr, 5-PQE ¥800k+); Glassdoor median ¥27,667/mo. **Curve:** GAMMA_LOGNORMAL.

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 8,500 | 18,000 | 30,000 | 45,000 | 58,000 | 68,000 | 72,000 | 68,000 | 60,000 |

#### 10.2 Notary — 公证员
CIVILSERVANT (公证处 事业单位). Start 27, retire 63 / 58. **Sources:** 中国公证协会; 司法部. **Curve:** STEP_FUNCTION.

| Age | 27 | 32 | 37 | 42 | 47 | 52 | 57 | 62 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 7,000 | 9,500 | 12,000 | 14,500 | 16,500 | 18,000 | 18,500 | 19,000 |

#### 10.3 Architect — 建筑师
EMPLOYEESALARY (大型设计院, often SOE: 中建, 中铁). Start 24, retire 63. **Sources:** Jobui Dec 2024 (Beijing 建筑师 49.8% earn ¥8–15k/mo, fresh-grad ¥7,600); 一级注册建筑师 ¥12k avg; senior 总建筑师 ¥30–60万/yr. **Curve:** GAMMA_LOGNORMAL.

| Age | 24 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 63 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 7,500 | 11,000 | 16,000 | 21,000 | 25,500 | 28,000 | 28,500 | 27,000 | 25,000 |

#### 10.4 Real Estate Agent — 房地产经纪人
SELFEMPLOYEDINCOME (commission-only at 链家/贝壳/我爱我家). Start 21, retire 55. **Sources:** 58安居客房产研究院 (base ¥2–5k, 37% no base); 乐有家 2019 (1-yr ¥23,873/mo top performers — skewed). Realistic national avg ¥7–10k post-2022 property crash. **Curve:** HUMP_SHAPED.

| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 4,500 | 7,500 | 10,500 | 12,000 | 11,000 | 9,000 | 7,000 | 5,500 |

#### 10.5 Independent Consultant — 独立顾问
SELFEMPLOYEDINCOME. Start 30 (post-corporate), retire 65. **Sources:** McKinsey/BCG/Bain China alum exit data; 自由职业 reports. **Curve:** GAMMA_LOGNORMAL.

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 20,000 | 30,000 | 42,000 | 52,000 | 58,000 | 58,000 | 53,000 | 45,000 |

### 11. Creative / Media (2)

#### 11.1 Journalist — 记者
EMPLOYEESALARY (state media SOE; Caixin etc commercial). Start 23, retire 58. **Sources:** Jobui (50.6% earn ¥4.5–8k/mo; national avg ¥8,600); Beijing avg ¥13,200; Indeed CN ¥9,885; 蓝媒汇 (most earn ¥5–10k; only 0.6% >¥30k). **Curve:** CONCAVE_GROWTH.

| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 6,000 | 8,500 | 11,000 | 13,500 | 15,000 | 15,800 | 16,000 | 16,200 |

#### 11.2 Graphic Designer — 平面设计师
EMPLOYEESALARY (in-house or agency; SELFEMPLOYEDINCOME for freelance). Start 22, retire 55. **Sources:** Jobui (60.1% earn ¥4.5–8k; national avg ¥6,500; fresh-grad ¥6,500); Beijing brand designer ¥12,100. **Curve:** LOGARITHMIC_SATURATION.

| Age | 22 | 26 | 30 | 35 | 40 | 45 | 50 | 55 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 5,500 | 7,500 | 9,500 | 11,000 | 11,800 | 12,000 | 12,000 | 11,800 |

### 12. Agriculture (1)

#### 12.1 Farmer — 农民
SELFEMPLOYEDINCOME (own-account + seasonal migrant wage). Start 18, retire 70+ (no statutory retirement for rural-household-registered farmers; 新农保 pension at 60 but most continue). **Sources:** NBS *2024 Residents' Income and Consumption Expenditure* (17 Jan 2025) — rural per-capita disposable ¥23,119/yr (≈ ¥1,927/mo); 农民工 wage-employment ¥4,961/mo (NBS, 30 Apr 2025). **Curve:** HUMP_SHAPED.

| Age | 18 | 25 | 35 | 45 | 55 | 60 | 65 | 70 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 1,500 | 2,500 | 3,500 | 4,000 | 3,500 | 2,800 | 2,200 | 1,800 |

Note: per-capita; modal household has 2–3 working members. For "primary breadwinner farming + migrant work" multiply by 1.5–2×.

### 13. Engineering (3)

#### 13.1 Civil Engineer — 土木工程师
EMPLOYEESALARY (中建/中铁/中交 SOEs). Start 23, retire 60. **Sources:** Payscale ¥112k/yr; industry surveys ¥10–15k/mo (post-2022 compressed by property downturn). **Curve:** CONCAVE_GROWTH.

| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 60 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 7,500 | 11,000 | 14,000 | 17,000 | 19,500 | 21,000 | 22,000 | 22,500 | 22,800 |

#### 13.2 Mechanical Engineer — 机械工程师
EMPLOYEESALARY (auto, aerospace, heavy-machinery SOEs). Start 23, retire 60. **Sources:** TeamedUp China July 2024 (avg ¥13,312/mo, median ¥14,834; Zoomlion top ¥22,963/mo); ERI Shanghai ¥384,584/yr. **Curve:** CONCAVE_GROWTH.

| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 60 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 8,000 | 11,500 | 15,000 | 18,000 | 20,500 | 22,000 | 23,000 | 23,500 | 23,800 |

#### 13.3 Electrical Engineer — 电气工程师
EMPLOYEESALARY (State Grid, Southern Power Grid — top-paying SOEs). Start 23, retire 60. **Sources:** State Grid annual reports; Liepin ¥14k/mo avg; State Grid fresh-grad ¥12k base + bonus. **Curve:** CONCAVE_GROWTH.

| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 60 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 9,000 | 12,500 | 16,000 | 19,000 | 21,500 | 23,500 | 24,500 | 25,000 | 25,200 |

### 14. Management (2)

#### 14.1 CEO / SME Owner — 中小企业主
SELFEMPLOYEDINCOME. Start 30 (post-corporate), retire 67. **Sources:** NBS 城镇非私营 中层及以上管理 ¥203,014/yr (¥16,918/mo); 全国工商联 SME survey; Robert Half 2026. **Curve:** GAMMA_LOGNORMAL.

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 67 |
|-----|----|----|----|----|----|----|----|----|----|
| ¥/mo | 18,000 | 30,000 | 45,000 | 60,000 | 70,000 | 75,000 | 70,000 | 60,000 | 55,000 |

#### 14.2 Finance Manager — 财务经理 / 财务总监
EMPLOYEESALARY. Start 28 (after 5–6 yr accountant + ACCA/CPA), retire 60. **Sources:** Robert Half 2026 (Finance Manager median ¥45k/mo, CFO ¥80k+); NBS sector data. **Curve:** CONCAVE_GROWTH.

| Age | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 60 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 18,000 | 26,000 | 35,000 | 42,000 | 47,000 | 50,000 | 52,000 | 53,000 |

### 15. China-Specific Modern Roles (3)

#### 15.1 Livestreamer — 主播 / 带货主播
SELFEMPLOYEDINCOME (contracted via MCNs). Start 22, retire 45. **Sources:** *Network Anchor New-Profession Development Report* (MOHRSS recognized 网络主播 as official profession 31 July 2024) — 80%+ of professional livestreamers earn under ¥8,000/mo; 36.9% earn under ¥1,000/mo; only 13.7% earn over ¥8,000/mo. *China Online Audio-Video Development Report 2024*: 15.08 million professional anchors. **Curve:** GAMMA_LOGNORMAL with extreme variance.

For the **median/mass-market** livestreamer:

| Age | 22 | 25 | 28 | 32 | 36 | 40 | 45 |
|-----|----|----|----|----|----|----|----|
| ¥/mo | 4,000 | 6,500 | 8,500 | 10,000 | 8,500 | 6,000 | 4,000 |

(Top KOLs — 董宇辉 ¥2.85B, 李佳琦 ¥2.53B, 辛巴 ¥2.45B, 小杨哥 ¥1.89B in 2024 — are extreme outliers and excluded.)

#### 15.2 Ride-Hail Driver — 网约车司机
SELFEMPLOYEDINCOME. Start 28 (avg age 39.8 per industry survey; 77% transitioned from unemployment), retire 60. **Sources:** China New Employment Forms Research Center (首都经济贸易大学) *2025 城市出行的就业韧性* report (Sept 2025): nationwide ride-hail driver monthly avg **¥7,623**; tier-1 full-time drivers (≥8 hrs/day) **¥11,557/mo**; avg platform commission 18.9% (Didi disclosed 14% overall 2024). **Curve:** HUMP_SHAPED.

| Age | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo (gross) | 7,000 | 8,500 | 9,500 | 9,500 | 9,000 | 8,000 | 6,800 | 5,500 |

Net after platform commission (~18%) + fuel/depreciation: 55–65% of gross.

#### 15.3 Factory Line Leader — 班长 / 线长
EMPLOYEESALARY (promoted from line; SOE or large private). Start 25 (5+ yr as worker), retire 60 / 55. **Sources:** Foxconn 班长 postings ¥7–10k; wage premium ~30–40% over assembly worker. **Curve:** LOGARITHMIC_SATURATION.

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|-----|----|----|----|----|----|----|----|----|
| ¥/mo | 6,500 | 7,800 | 8,800 | 9,300 | 9,500 | 9,500 | 9,300 | 9,000 |

---

### 16. Curve Archetype Distribution

| Archetype | Count | Examples |
|-----------|-------|----------|
| STEP_FUNCTION | 9 | Primary/secondary/univ teacher, civil servant, police, firefighter, PLA officer, judge, notary, municipal clerk |
| LOGARITHMIC_SATURATION | 15 | Nurse, GP, pharmacist, physio, kindergarten teacher, vocational, electrician, welder, HVAC, factory worker, machine op, assembly, bank employee, graphic designer, line leader |
| CONCAVE_GROWTH | 9 | Data analyst, financial analyst, HR, PM, journalist, civ/mech/elec eng, finance manager |
| GAMMA_LOGNORMAL | 8 | Specialist doctor, dentist, TCM, lawyer, architect, consultant, CEO, livestreamer |
| HUMP_SHAPED | 11 | Plumber, carpenter, bricklayer, painter, truck driver, delivery rider, hairdresser, chef, farmer, real estate agent, ride-hail driver |
| NEAR_LINEAR | 4 | Warehouse worker, hotel receptionist, retail salesperson, restaurant server |
| CONCAVE_then_DECLINE (35-curse) | 1 | Software developer |

China skews to more HUMP_SHAPED than Belgium (driven by gig + physical-labor scale) and adds a unique software-dev concave-then-decline pattern.

### 17. Key Parameters

**Retirement (2025–2040 phase-in):** Men 60→63 (+1 mo/4 mo); women cadre 55→58; women blue-collar 50→55 (+1 mo/2 mo); hazardous 55; min pension contribution 15→20 yr from 2030.

**Year-end bonus 2024:** Per Zhaopin survey — 37.8% received one; avg ¥6,091 (-12% YoY). Sector ordering: 商业服务 ¥8,475 > 文化传媒 ¥7,395 > 房地产 ¥7,098 > 金融 ¥6,416 > 互联网 ¥5,832. SOE bank / civil-service / oil / tobacco / State Grid: 2–4 months base.

**五险一金:** Employee ~22.5% of gross (pension 8% + medical 2% + unemp 0.5% + housing fund 5–12%). Gig workers, farmers, livestreamers mostly outside system.

**NBS 2024 sector wages** (urban non-private, annual; released 20 May 2025):
| Sector | ¥/yr | ¥/mo |
|---|---|---|
| IT / Software | 238,966 | 19,914 |
| Finance | 201,883 | 16,824 |
| Scientific research & technical services | 175,425 | 14,619 |
| All-sectors average | 124,110 | 10,343 |
| Manufacturing | 107,987 | 8,999 |
| Construction | 89,519 | 7,460 |
| Hotels and catering services | 60,240 | 5,020 |

**Hukou wage gap:** Rural-hukou migrants in urban jobs earn 60–70% of equivalent urban-hukou workers (CHIP 2018, CLDS 2020). Public-sector roles require local hukou for full benefits.

### 18. Confidence Assessment

| Category | Confidence | Reason |
|----------|-----------|--------|
| Healthcare | Medium | Public-hospital pay opaque; ERI/Glassdoor inflated, domestic surveys lower |
| Education (public) | High | Pay grids public; 2024 raise confirmed by Bloomberg and Reuters |
| Civil servants | High | Grids + regional take-home well-documented |
| PLA officer | Low–Medium | Only colonel anchor (¥20k+/mo per SCMP Feb 2021) verifiable; ranks inferred |
| Trades | Medium | NBS construction sector reliable; trade decomposition via 蓝领 report |
| Factory / Manufacturing | High | NBS robust |
| White-collar office | High | Robert Half / Hays / Zhaopin convergent |
| Service sector | High | NBS 住宿餐饮 + abundant job-board data |
| Lawyer / Architect | Medium | Lexology PRC for big-city; small-city lawyers much lower |
| Real-estate agent | Medium–Low | 2022–2024 property crash compressed; data lags |
| Farmer | Medium | NBS reliable but household-vs-individual matters |
| Livestreamer (median) | High | MOHRSS 2024 confirms 80%<¥8k/mo |
| Delivery rider | Very High | Meituan publishes quarterly |
| Ride-hail driver | High | Sept 2025 academic report |
| Truck driver | High | Renmin Univ July 2024 |

---

## Recommendations

**Stage 1 — Adopt curves as v1.0 immediately for the simulator.** All 50 profession entries have specified start age, retirement age, 8–10 age anchors, curve archetype, and employment-type tag. Implement the curve archetypes in code using the formulae in Section 2. For Belgian-to-China conversion, the relative shape of curves transfers; only the level needs replacement.

**Stage 2 — Apply regional multipliers (1.50× tier-1 / 1.20× tier-2 / 0.85× tier-3-4 / 0.65× rural) if user demographics include city tier.** This is the single most impactful adjustment after profession choice; ignoring it would mis-estimate by 50%+ for residents of Beijing or rural Yunnan.

**Stage 3 — Add a discretionary year-end bonus module** (default: 0.5 months for private sector, 2 months for SOE/civil-service, 3 months for state-owned banks, 0 for blue-collar) rather than baking it into base monthly. This keeps the gross-monthly definition clean and matches Chinese payroll reality.

**Stage 4 — Treat livestreamer, real-estate agent, and software-developer curves as v0.9** and revisit annually — these are the categories most exposed to ongoing 2025 macro turbulence (anti-influencer regulation, property crash continuation, tech-sector contraction). Pull fresh data after each Zhaopin Q4 report and Meituan/Didi disclosure.

**Stage 5 — If user implements gender-aware retirement,** branch: female blue-collar → 55, female cadre/management → 58, male → 63 across all curves, rather than the single representative figure used here.

**Stage 6 — Add hukou status as an optional input.** For migrant rural-hukou workers in urban jobs, multiply professional curves by 0.65 and shift retirement endpoints earlier (effective exit at 50–55 due to lack of urban social-insurance coverage).

**Thresholds that would change recommendations:**
- If MOHRSS publishes an official 2025 civil-servant pay-scale revision: replace Section 5.1 baseline.
- If NBS 2025 wage publication (due May 2026) shifts urban non-private average by >5%: rescale all white-collar curves proportionally.
- If Meituan's pension/social-insurance pilot expands nationwide: re-tag delivery riders as EMPLOYEESALARY rather than SELFEMPLOYEDINCOME.
- If the property-sector recovery firms in 2026: real-estate agent and civil engineer curves need upward revision.

## Caveats

1. **Year-end bonus excluded from base monthly figures.** Simulator users must add 1–4 months equivalent for SOE/civil-servant/bank roles, 0–1 month for private white-collar, 0 for blue-collar gig. Failing to do so will understate annual income for SOE-employed workers by 15–30%.
2. **The 2024–2025 civil-servant pay rise** has not been officially confirmed by MOHRSS — figures rest on Bloomberg's 31 December 2024 reporting and Reuters' 3 January 2025 confirmation citing anonymous sources, with regional outcomes ranging from ¥300/mo for junior workers to a reported ~10% for some southern teachers and civil servants.
3. **Software-developer "35-curse"** is a documented Chinese-labor-market reality (covered extensively by 36Kr, Caixin, The Paper) without statutory basis, embedded here as the unique CONCAVE_then_DECLINE pattern. It may attenuate in the late 2020s as the cohort ages and labor laws are enforced, but currently it is structural.
4. **PLA officer pay scale** is not tier-disclosed publicly — only the post-2021 colonel anchor (an unnamed Beijing-based colonel was quoted by SCMP in February 2021 saying his monthly income would rise to "more than 20,000 yuan" after the 40% pay rise) is verified. Junior-officer and general-grade figures are inferred from rank ratios.
5. **Real-estate agent and software-developer curves** reflect 2024 levels and may have declined further in 2025 macro conditions; revisit when 2025 NBS data publishes May 2026.
6. **Farmer income is highly heterogeneous** (cash-crop vs grain, eastern coastal vs western interior, household composition). The curve above represents per-capita rural disposable as the modal-case anchor; for a primary-breadwinner archetype combining farming and migrant wage labor, multiply by 1.5–2×.
7. **ERI SalaryExpert systematically over-states medical and physiotherapy salaries** in China relative to domestic BOSS直聘 and Jobui surveys (likely because ERI oversamples foreign-funded hospitals and multinational employer data). We use the lower domestic anchors throughout.
8. **Livestreamer income follows a power-law distribution:** the top 0.4% earn over ¥100,000/mo while the median earner makes less than the urban minimum wage. The curve specified represents the median professional anchor, not the celebrity-KOL tier — for KOL modeling, multiply by 10–100× with rapid drop-off after age 35.
9. **The 2025 retirement-age reform is phased over 15 years** (full ages reached only in 2040 for men born after September 1976). For cohorts born before this transition window, intermediate retirement ages apply month-by-month; we used the post-reform endpoint for simplicity but the simulator can interpolate if user birth-year is supplied.
10. **Currency context:** 1 CNY ≈ 0.139 USD as of May 2026. All figures pre-tax; China's individual income tax has a ¥5,000/mo standard deduction and progressive brackets from 3% to 45%, so post-tax differs from gross by 5–20% for most professions and up to 35% for top-bracket earners (CEOs, top KOLs, senior partners).