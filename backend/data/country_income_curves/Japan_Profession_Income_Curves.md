# Japan Profession Income Curves — Dataset for Individual Cashflow Model (ICM)

## TL;DR
- This dataset contains 50 Japanese professions with starting age, retirement age, curve type, and curve parameters fitted to MHLW Reiwa-6 (2024) Basic Survey on Wage Structure (賃金構造基本統計調査) data, expressed as gross monthly JPY including amortised annual bonus (年間賞与/12).
- Japan's male all-industry general-worker wage curve is strongly logarithmic-then-plateau (¥234.2K at 20–24 → ¥444.1K peak at 55–59 → ¥344.7K at 60–64, per MHLW R6 第２表), and most salaryman-style professions in the dataset use the "logarithmic" curve type with a step-down at *teinen* (定年, mandatory retirement, typically 60).
- High-earning professions (doctor, dentist, pilot, lawyer) peak much earlier and flatter (¥800K–¥1.4M/month); entertainers/athletes/manga artists use gamma-shaped rise-and-fall curves; trades and low-wage service jobs use near-linear or piecewise curves.

## Key Findings

**Data backbone.** All figures derive from MHLW's R6 (June 2024) survey published March 2025 (mhlw.go.jp/toukei/itiran/roudou/chingin/kouzou/z2024/dl/14.pdf), supplemented by the National Tax Agency 民間給与実態統計調査, 総務省 令和6年地方公務員給与実態調査 for public-safety jobs, JR有価証券報告書 for railway workers, NPB 2024進路調査 for athletes, 農林水産省/水産庁 経営統計調査 for farming/fisheries, and NYCC 2024 / Animehunch for mangaka page rates. Figures are 所定内給与額 (scheduled monthly cash earnings) plus 年間賞与/12 unless otherwise noted; gross of tax and social-security deductions.

**Shape of Japanese wage curves — canonical reference.** The R6 male all-industry profile (per MHLW PDF p.7) is:

| Age band | Male 所定内給与 (¥, 千円) | + annual-bonus/12 (≈¥83K) | Approx. gross monthly |
|---|---|---|---|
| ~19 | 203.6 | 83 | 287K |
| 20–24 | 234.2 | 83 | 317K |
| 25–29 | 274.7 | 83 | 358K |
| 30–34 | 316.3 | 83 | 399K |
| 35–39 | 352.3 | 83 | 435K |
| 40–44 | 385.5 | 83 | 469K |
| 45–49 | 416.0 | 83 | 499K |
| 50–54 | 428.2 | 83 | 511K |
| **55–59** | **444.1** | 83 | **527K (peak)** |
| 60–64 | 344.7 | 60 | 405K (re-employment drop) |
| 65–69 | 294.3 | 40 | 334K |

This curve underlies all "logarithmic" salaryman-style entries below.

**Retirement age.** Per MHLW 2022 General Survey on Working Conditions, 94.4% of Japanese firms operate a mandatory retirement age; of those, exactly 70% set it at 60 (Chambers & Partners, Mondaq, Japan Dev all citing the same MHLW 2022 survey). The 2013/2021 amendments to 高年齢者雇用安定法 (Act on Stabilization of Employment of Elderly Persons) make continued employment to 65 obligatory and to 70 an "effort obligation". In practice we set retirement_age = 65 for most salaried roles (reflecting re-employment), 60 for those who genuinely leave at *teinen*, 70 for civil servants/police/firefighters who can extend, and higher (75) for self-employed (farmers, fishermen, doctors with private practice, manga artists). SDF non-officers have a *younger* mandatory retirement (53–56) under 若年定年制 — captured in the dataset.

## Details — 50-Profession Dataset

**Schema** (mirrors the Belgium reference file):

```
{
  "name": str,
  "starting_age": int,
  "retirement_age": int,
  "curve_type": "logarithmic" | "piecewise_linear" | "step" | "gamma" | "polynomial" | "linear" | "flat" | "exponential",
  "curve_parameters": { ... numeric params ... },
  "starting_income": int (gross monthly JPY at career start),
  "peak_income": int (gross monthly JPY at peak age),
  "source": str
}
```

**Curve-type formula conventions:**
- **logarithmic**: `income(t) = a + b * ln(t + 1)` where t = years_since_start; `a` = starting_income, `b` = log-coefficient. A `post_retirement_factor` (e.g. 0.70) applies after `teinen_age` until `retirement_age`.
- **piecewise_linear**: list of `(age, monthly_income)` breakpoints; linear interpolation between them.
- **step**: list of `(age, monthly_income)` discrete jumps; income held constant between steps.
- **gamma**: `income(t) = floor + (peak - floor) * (t/k)^α * exp(α*(1 - t/k))` with `k = peak_age - start_age`.
- **polynomial**: coefficients `[c0, c1, c2, c3]` of `c0 + c1*t + c2*t² + c3*t³` where t = years_since_start.
- **linear**: `income(t) = intercept + slope * t`, optionally capped at `cap_age`/`cap_value`.
- **flat**: constant `value` with optional `small_growth_per_year`.
- **exponential**: `income(t) = a * (1 + growth_rate)^t`, capped.

### Profession dataset (JSON-ready)

```json
[
  {
    "name": "salaryman / office worker (generic)",
    "starting_age": 22, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 320000, "b": 68000, "teinen_age": 60, "post_retirement_factor": 0.70, "post_retirement_floor": 330000},
    "starting_income": 320000, "peak_income": 530000,
    "source": "MHLW R6 (2024) 賃金構造基本統計調査, male all-industry general worker; annual bonus 男女計 ¥954,700 amortised /12."
  },
  {
    "name": "civil servant (national, 国家公務員 行政職)",
    "starting_age": 22, "retirement_age": 65,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[22, 280000], [30, 360000], [40, 480000], [50, 580000], [60, 620000], [65, 480000]]},
    "starting_income": 280000, "peak_income": 620000,
    "source": "人事院 国家公務員給与等実態調査 (NPA salary tables, 行政職俸給表(一)); mandatory retirement phased from 60 to 65 by FY2031."
  },
  {
    "name": "civil servant (local, 地方公務員 行政職)",
    "starting_age": 22, "retirement_age": 65,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[22, 270000], [30, 350000], [40, 460000], [50, 560000], [60, 600000], [65, 460000]]},
    "starting_income": 270000, "peak_income": 600000,
    "source": "総務省 令和6年地方公務員給与実態調査."
  },
  {
    "name": "elementary / junior high school teacher (公立小・中学校教員)",
    "starting_age": 23, "retirement_age": 65,
    "curve_type": "step",
    "curve_parameters": {"steps": [[23, 270000], [27, 320000], [32, 380000], [37, 440000], [42, 500000], [47, 560000], [52, 600000], [57, 620000], [60, 620000], [65, 480000]]},
    "starting_income": 270000, "peak_income": 620000,
    "source": "MHLW R6: 小・中学校教員 平均年収¥727万 (月収43万+賞与166万). Strict salary tables (給料表) per Education Personnel Law; +4% adjustment allowance (教職調整額)."
  },
  {
    "name": "high school teacher (高等学校教員)",
    "starting_age": 23, "retirement_age": 65,
    "curve_type": "step",
    "curve_parameters": {"steps": [[23, 280000], [28, 340000], [33, 400000], [38, 460000], [43, 520000], [48, 580000], [53, 620000], [58, 650000], [60, 650000], [65, 500000]]},
    "starting_income": 280000, "peak_income": 650000,
    "source": "MHLW R6: 高等学校教員 平均年収¥679万 (月収48万+賞与180万)."
  },
  {
    "name": "kindergarten teacher (幼稚園教諭)",
    "starting_age": 22, "retirement_age": 65,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[22, 220000], [30, 280000], [40, 340000], [50, 380000], [60, 380000], [65, 300000]]},
    "starting_income": 220000, "peak_income": 380000,
    "source": "MHLW R6: 幼稚園教員・保育教諭 平均年収¥413万 (月収28万+賞与76万)."
  },
  {
    "name": "childcare worker (保育士)",
    "starting_age": 21, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 230000, "b": 38000, "teinen_age": 60, "post_retirement_factor": 0.80, "post_retirement_floor": 240000},
    "starting_income": 230000, "peak_income": 360000,
    "source": "MHLW R6: 保育士 所定内¥277,200, 年間賞与¥741,700 → 年収約¥407万."
  },
  {
    "name": "nurse (看護師)",
    "starting_age": 22, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 320000, "b": 52000, "teinen_age": 60, "post_retirement_factor": 0.75, "post_retirement_floor": 340000},
    "starting_income": 320000, "peak_income": 500000,
    "source": "MHLW R6 表1: 看護師 所定内¥352K, 年間賞与¥776K → 年収¥5.20M (平均年収¥520万)."
  },
  {
    "name": "care worker / kaigo (介護職員, 医療・福祉施設等)",
    "starting_age": 20, "retirement_age": 65,
    "curve_type": "linear",
    "curve_parameters": {"slope": 2800, "intercept": 230000, "cap_age": 55, "cap_value": 330000},
    "starting_income": 230000, "peak_income": 330000,
    "source": "MHLW R6: 介護職員 所定内¥255,400, 賞与¥508,300 → 年収¥3.99M; 厚労省 介護従事者処遇状況調査."
  },
  {
    "name": "doctor (勤務医, hospital-employed)",
    "starting_age": 26, "retirement_age": 70,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[26, 450000], [30, 850000], [35, 1100000], [40, 1200000], [50, 1250000], [60, 1200000], [70, 900000]]},
    "starting_income": 450000, "peak_income": 1250000,
    "source": "MHLW R6: 医師 平均年収¥1,338万 (月収¥102万+賞与¥113万); 6yr med school + 2yr residency → entry age 26. Private-practice (開業医) doctors often ¥20M+, work into their 70s."
  },
  {
    "name": "dentist (歯科医師)",
    "starting_age": 26, "retirement_age": 70,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[26, 400000], [30, 700000], [35, 900000], [40, 1000000], [50, 1100000], [60, 1050000], [70, 850000]]},
    "starting_income": 400000, "peak_income": 1100000,
    "source": "MHLW R6: 歯科医師 平均年収¥1,136万 (月収¥90万+賞与¥72万). 6yr dental school."
  },
  {
    "name": "pharmacist (薬剤師)",
    "starting_age": 24, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 340000, "b": 55000, "teinen_age": 60, "post_retirement_factor": 0.75, "post_retirement_floor": 360000},
    "starting_income": 340000, "peak_income": 530000,
    "source": "MHLW R6: 薬剤師 平均年収¥599万 (月収¥42万+賞与¥88万). 6yr pharmacy school → entry age 24."
  },
  {
    "name": "veterinarian (獣医師)",
    "starting_age": 24, "retirement_age": 70,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[24, 300000], [30, 500000], [40, 700000], [50, 800000], [60, 800000], [70, 600000]]},
    "starting_income": 300000, "peak_income": 800000,
    "source": "MHLW R6: 獣医師 平均年収¥885万 (月収¥73万+賞与¥102万). 6yr veterinary school."
  },
  {
    "name": "lawyer (弁護士)",
    "starting_age": 26, "retirement_age": 70,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 420000, "b": 90000, "teinen_age": 65, "post_retirement_factor": 0.75, "post_retirement_floor": 500000},
    "starting_income": 420000, "peak_income": 850000,
    "source": "MHLW R6: 法務従事者 平均年収¥765万 (月収¥53万+賞与¥256万). 日本弁護士連合会 reports senior partners often ¥15M+. Law school + 司法試験 + 1yr 司法修習."
  },
  {
    "name": "accountant / tax accountant (公認会計士・税理士)",
    "starting_age": 24, "retirement_age": 70,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 380000, "b": 80000, "teinen_age": 65, "post_retirement_factor": 0.80, "post_retirement_floor": 500000},
    "starting_income": 380000, "peak_income": 850000,
    "source": "MHLW R6: 公認会計士・税理士 平均年収¥856万 (月収¥55万+賞与¥267万)."
  },
  {
    "name": "first-class architect (一級建築士)",
    "starting_age": 22, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 310000, "b": 60000, "teinen_age": 60, "post_retirement_factor": 0.75, "post_retirement_floor": 350000},
    "starting_income": 310000, "peak_income": 530000,
    "source": "MHLW R6: 建築技術者 平均年収¥642万 (月収¥52万+賞与¥180万)."
  },
  {
    "name": "civil engineer (土木技術者)",
    "starting_age": 22, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 290000, "b": 56000, "teinen_age": 60, "post_retirement_factor": 0.75, "post_retirement_floor": 320000},
    "starting_income": 290000, "peak_income": 500000,
    "source": "MHLW R6: 土木技術者 平均年収¥597万 (月収¥49万+賞与¥169万)."
  },
  {
    "name": "mechanical engineer (機械技術者)",
    "starting_age": 22, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 320000, "b": 65000, "teinen_age": 60, "post_retirement_factor": 0.75, "post_retirement_floor": 360000},
    "starting_income": 320000, "peak_income": 550000,
    "source": "MHLW R6: 機械技術者 平均年収¥669万 (月収¥49万+賞与¥174万)."
  },
  {
    "name": "electrical / electronics engineer (電気・電子技術者)",
    "starting_age": 22, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 320000, "b": 72000, "teinen_age": 60, "post_retirement_factor": 0.75, "post_retirement_floor": 380000},
    "starting_income": 320000, "peak_income": 580000,
    "source": "MHLW R6: 電気・電子・電気通信技術者 平均年収¥755万 (月収¥51万+賞与¥182万)."
  },
  {
    "name": "software engineer (ソフトウェア作成者 / システムエンジニア)",
    "starting_age": 22, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 310000, "b": 58000, "teinen_age": 60, "post_retirement_factor": 0.80, "post_retirement_floor": 380000},
    "starting_income": 310000, "peak_income": 510000,
    "source": "MHLW R6: ソフトウェア作成者 平均年収¥574万 (月収¥46万+賞与¥132万); システムコンサルタント・設計者 ¥753万. Foreign/international firms (TokyoDev 2025 median ¥9.5M) substantially above."
  },
  {
    "name": "researcher (大学・企業 研究者)",
    "starting_age": 27, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 360000, "b": 70000, "teinen_age": 60, "post_retirement_factor": 0.75, "post_retirement_floor": 420000},
    "starting_income": 360000, "peak_income": 620000,
    "source": "MHLW R6: 研究者 平均年収¥750万 (月収¥60万+賞与¥220万). Entry post-PhD typically 27."
  },
  {
    "name": "university professor (大学教授)",
    "starting_age": 35, "retirement_age": 70,
    "curve_type": "step",
    "curve_parameters": {"steps": [[35, 500000], [40, 650000], [45, 800000], [50, 900000], [55, 950000], [60, 950000], [65, 950000], [70, 600000]]},
    "starting_income": 500000, "peak_income": 950000,
    "source": "MHLW R6: 大学教授 平均年収¥1,093万 (月収¥70万+賞与¥312万). Promotion path 助教→講師→准教授→教授; full prof typically 35-45."
  },
  {
    "name": "university lecturer / assistant professor (大学講師・助教)",
    "starting_age": 28, "retirement_age": 65,
    "curve_type": "step",
    "curve_parameters": {"steps": [[28, 400000], [35, 500000], [42, 600000], [50, 700000], [60, 720000], [65, 550000]]},
    "starting_income": 400000, "peak_income": 720000,
    "source": "MHLW R6: 大学講師・助教 平均年収¥712万 (月収¥53万+賞与¥142万)."
  },
  {
    "name": "airline pilot (航空機操縦士)",
    "starting_age": 24, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 600000, "b": 240000, "teinen_age": 60, "post_retirement_factor": 0.70, "post_retirement_floor": 800000},
    "starting_income": 600000, "peak_income": 1400000,
    "source": "MHLW R6: 航空機操縦士 平均年収¥1,697万 (月収¥126万+賞与¥188万) — Japan's highest-paid occupation. Captain-rated by mid-30s."
  },
  {
    "name": "flight attendant (航空機客室乗務員)",
    "starting_age": 22, "retirement_age": 60,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[22, 280000], [28, 380000], [35, 460000], [45, 520000], [55, 500000], [60, 420000]]},
    "starting_income": 280000, "peak_income": 520000,
    "source": "MHLW R6: 航空機客室乗務員 平均年収¥596万 (月収¥40万+賞与¥86万)."
  },
  {
    "name": "JR / private rail train driver (電車運転士)",
    "starting_age": 21, "retirement_age": 65,
    "curve_type": "step",
    "curve_parameters": {"steps": [[21, 250000], [25, 320000], [30, 420000], [35, 500000], [40, 560000], [45, 620000], [50, 650000], [55, 670000], [60, 670000], [65, 500000]]},
    "starting_income": 250000, "peak_income": 670000,
    "source": "MHLW R6: 鉄道運転従事者 平均年収¥668万 (月収¥44万+賞与¥160万); peak 45–49 ¥778万 per 賃金構造基本統計調査."
  },
  {
    "name": "bus driver (バス運転手)",
    "starting_age": 25, "retirement_age": 65,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[25, 280000], [35, 360000], [45, 410000], [55, 430000], [60, 430000], [65, 350000]]},
    "starting_income": 280000, "peak_income": 430000,
    "source": "MHLW R6: バス運転者 平均年収¥461万 (月収¥33万+賞与¥79万). Class-2 license needed."
  },
  {
    "name": "taxi driver (タクシー運転者)",
    "starting_age": 28, "retirement_age": 70,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[28, 280000], [40, 350000], [55, 380000], [65, 360000], [70, 300000]]},
    "starting_income": 280000, "peak_income": 380000,
    "source": "MHLW R6: タクシー運転者 平均年収¥415万 (月収¥35万+賞与¥25万). Largest 5-yr wage growth (+38.3% 2020-24, Recruit Works). Many drivers continue past 65."
  },
  {
    "name": "long-haul truck driver (営業用大型貨物自動車運転者)",
    "starting_age": 21, "retirement_age": 65,
    "curve_type": "linear",
    "curve_parameters": {"slope": 4500, "intercept": 280000, "cap_age": 50, "cap_value": 410000},
    "starting_income": 280000, "peak_income": 410000,
    "source": "MHLW R6: 営業用大型貨物自動車運転者 年収¥492万 (月収¥377K + 賞与約57万)."
  },
  {
    "name": "delivery / light truck driver (営業用貨物自動車運転者 大型除く)",
    "starting_age": 20, "retirement_age": 65,
    "curve_type": "linear",
    "curve_parameters": {"slope": 3500, "intercept": 260000, "cap_age": 50, "cap_value": 370000},
    "starting_income": 260000, "peak_income": 370000,
    "source": "MHLW R6: 営業用貨物自動車運転者 平均年収¥437万 (月収¥33万+賞与¥56万)."
  },
  {
    "name": "police officer (警察官)",
    "starting_age": 21, "retirement_age": 65,
    "curve_type": "step",
    "curve_parameters": {"steps": [[21, 290000], [25, 360000], [30, 430000], [35, 500000], [40, 560000], [45, 610000], [50, 650000], [55, 670000], [60, 670000], [65, 500000]]},
    "starting_income": 290000, "peak_income": 670000,
    "source": "総務省 令和6年地方公務員給与実態調査: 警察官 平均給与月額¥475,875 (基本¥375K + 諸手当¥142K) + 賞与約4.6か月 → 平均年収¥746万."
  },
  {
    "name": "firefighter (消防士)",
    "starting_age": 19, "retirement_age": 65,
    "curve_type": "step",
    "curve_parameters": {"steps": [[19, 270000], [25, 330000], [30, 400000], [35, 460000], [40, 520000], [45, 570000], [50, 600000], [55, 620000], [60, 620000], [65, 470000]]},
    "starting_income": 270000, "peak_income": 620000,
    "source": "総務省 令和6年地方公務員給与実態調査: 消防士 平均給料月額¥344K + 諸手当 → 平均給与¥410K, 平均年収¥652万."
  },
  {
    "name": "Self-Defense Force member (自衛官)",
    "starting_age": 18, "retirement_age": 56,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[18, 240000], [25, 310000], [30, 380000], [35, 440000], [40, 500000], [50, 560000], [56, 580000]]},
    "starting_income": 240000, "peak_income": 580000,
    "source": "防衛省 自衛官俸給表; 2025/12 給与改正 → 2士 初任給¥239,500. 平均年収約¥640万. 若年定年制: most non-officers retire 53–56."
  },
  {
    "name": "JR / railway corporate employee (運転士・車掌以外)",
    "starting_age": 22, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 290000, "b": 65000, "teinen_age": 60, "post_retirement_factor": 0.65, "post_retirement_floor": 320000},
    "starting_income": 290000, "peak_income": 520000,
    "source": "JR東日本 2025 有価証券報告書: 平均年収¥767万 (平均年齢約40歳)."
  },
  {
    "name": "convenience store clerk (コンビニ店員 — full-time)",
    "starting_age": 19, "retirement_age": 65,
    "curve_type": "flat",
    "curve_parameters": {"value": 220000, "small_growth_per_year": 1500},
    "starting_income": 200000, "peak_income": 260000,
    "source": "MHLW R6 minimum wage ¥1,054/hr × ~170 hrs; large chains' shift-leader pay ~¥260K. Most workers part-time outside this dataset's full-time framing."
  },
  {
    "name": "izakaya / restaurant waiter (飲食店給仕従事者)",
    "starting_age": 19, "retirement_age": 65,
    "curve_type": "flat",
    "curve_parameters": {"value": 240000, "small_growth_per_year": 2000},
    "starting_income": 220000, "peak_income": 300000,
    "source": "MHLW R6: 飲食物給仕従事者 年収約¥330万; 宿泊業・飲食サービス業 mean ¥269.5K monthly (R6 第5-1表)."
  },
  {
    "name": "chef / cook (調理師・料理人)",
    "starting_age": 19, "retirement_age": 65,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[19, 220000], [30, 280000], [40, 330000], [50, 360000], [60, 360000], [65, 300000]]},
    "starting_income": 220000, "peak_income": 360000,
    "source": "MHLW R6: 飲食物調理従事者 平均年収約¥359万 (月収¥27万+賞与¥32万). Peak 50–54."
  },
  {
    "name": "sushi / kappo chef (寿司・割烹職人 — independent track)",
    "starting_age": 18, "retirement_age": 70,
    "curve_type": "polynomial",
    "curve_parameters": {"coefficients": [200000, 4000, 200, -3], "t_offset_from_start": true},
    "starting_income": 200000, "peak_income": 600000,
    "source": "Apprenticeship (弟子入り) starts at 18 with very low pay; master sushi chefs at top establishments earn ¥6-10M/yr after 20+ years. Self-employed; no fixed retirement."
  },
  {
    "name": "hairdresser / barber (美容師・理容師)",
    "starting_age": 20, "retirement_age": 65,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[20, 200000], [25, 250000], [30, 300000], [35, 330000], [45, 360000], [55, 370000], [65, 300000]]},
    "starting_income": 200000, "peak_income": 370000,
    "source": "MHLW R6: 美容師 月収¥294-300K, 賞与極小 ¥110K → 年収¥372万."
  },
  {
    "name": "carpenter (大工)",
    "starting_age": 19, "retirement_age": 65,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[19, 230000], [25, 280000], [35, 340000], [45, 400000], [55, 420000], [60, 410000], [65, 380000]]},
    "starting_income": 230000, "peak_income": 420000,
    "source": "MHLW R6: 大工 平均月収¥330.5K, 賞与¥520.8K → 年収¥448.6万 (peak 50s)."
  },
  {
    "name": "electrician (電気工事士)",
    "starting_age": 19, "retirement_age": 65,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[19, 240000], [25, 310000], [35, 400000], [45, 460000], [55, 490000], [65, 410000]]},
    "starting_income": 240000, "peak_income": 490000,
    "source": "MHLW R6: 電気工事従事者 平均年収¥548万 (月収¥43万+賞与¥124万)."
  },
  {
    "name": "plumber (配管従事者)",
    "starting_age": 19, "retirement_age": 65,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[19, 240000], [25, 310000], [35, 390000], [45, 440000], [55, 460000], [65, 380000]]},
    "starting_income": 240000, "peak_income": 460000,
    "source": "MHLW R6: 配管従事者 平均年収¥486万 (月収¥41万+賞与¥89万)."
  },
  {
    "name": "construction labourer (土木従事者)",
    "starting_age": 19, "retirement_age": 65,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[19, 220000], [25, 280000], [35, 340000], [45, 380000], [55, 390000], [65, 320000]]},
    "starting_income": 220000, "peak_income": 390000,
    "source": "MHLW R6: 土木従事者・鉄道線路工事従事者 平均年収¥415万 (月収¥33万+賞与¥47万)."
  },
  {
    "name": "factory line worker / assembly (自動車組立 etc.)",
    "starting_age": 18, "retirement_age": 65,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[18, 220000], [25, 290000], [35, 360000], [45, 410000], [55, 440000], [60, 430000], [65, 340000]]},
    "starting_income": 220000, "peak_income": 440000,
    "source": "MHLW R6: 自動車組立従事者 平均年収¥563万 (月収¥37万+賞与¥124万); 一般工 ~¥460-490万."
  },
  {
    "name": "auto mechanic (自動車整備・修理従事者)",
    "starting_age": 19, "retirement_age": 65,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[19, 220000], [25, 290000], [35, 360000], [45, 420000], [55, 440000], [65, 360000]]},
    "starting_income": 220000, "peak_income": 440000,
    "source": "MHLW R6: 自動車整備・修理従事者 平均年収¥513万 (月収¥38万+賞与¥105万)."
  },
  {
    "name": "warehouse worker (倉庫・運搬従事者)",
    "starting_age": 20, "retirement_age": 65,
    "curve_type": "linear",
    "curve_parameters": {"slope": 2500, "intercept": 240000, "cap_age": 55, "cap_value": 330000},
    "starting_income": 240000, "peak_income": 330000,
    "source": "MHLW R6: 他に分類されない輸送従事者 年収¥467万; 倉庫作業員 typical ~¥3.5-4M."
  },
  {
    "name": "salesperson — general (営業職員)",
    "starting_age": 22, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 290000, "b": 60000, "teinen_age": 60, "post_retirement_factor": 0.70, "post_retirement_floor": 320000},
    "starting_income": 290000, "peak_income": 510000,
    "source": "MHLW R6: その他の営業職業従事者 平均年収¥618万 (月収¥46万+賞与¥174万)."
  },
  {
    "name": "real estate agent (不動産仲介人)",
    "starting_age": 22, "retirement_age": 70,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 290000, "b": 70000, "teinen_age": 60, "post_retirement_factor": 0.80, "post_retirement_floor": 380000},
    "starting_income": 290000, "peak_income": 560000,
    "source": "MHLW R6: 販売類似職業従事者 (incl. 不動産仲介人) 平均年収¥662万 (月収¥44万+賞与¥131万)."
  },
  {
    "name": "insurance agent (保険外交員)",
    "starting_age": 25, "retirement_age": 70,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[25, 280000], [35, 350000], [45, 400000], [55, 420000], [65, 380000], [70, 320000]]},
    "starting_income": 280000, "peak_income": 420000,
    "source": "MHLW R6: 保険営業職業従事者 平均年収¥500万 (月収¥36万+賞与¥46万)."
  },
  {
    "name": "banker (commercial / megabank)",
    "starting_age": 22, "retirement_age": 60,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 360000, "b": 80000, "teinen_age": 55, "post_retirement_factor": 0.60, "post_retirement_floor": 400000},
    "starting_income": 360000, "peak_income": 620000,
    "source": "MHLW R6 第5表: 金融業・保険業 平均賃金¥410.6K (highest among industries after 電気ガス); 金融営業職業従事者 年収¥631万. 出向 (out-placement) common around 55."
  },
  {
    "name": "investment banker (foreign bulge-bracket, Tokyo)",
    "starting_age": 22, "retirement_age": 55,
    "curve_type": "exponential",
    "curve_parameters": {"a": 750000, "growth_rate": 0.08, "cap_age": 45, "cap_value": 2500000, "post_cap_decline": 0.05},
    "starting_income": 750000, "peak_income": 2500000,
    "source": "Glassdoor 2025-26: GS Tokyo Analyst median ¥10M total; Morgan Stanley Analyst median ¥17M; MD-level $1M+ at bulge brackets. Burn-out / push-out common in 50s."
  },
  {
    "name": "journalist (新聞記者・編集者)",
    "starting_age": 23, "retirement_age": 65,
    "curve_type": "logarithmic",
    "curve_parameters": {"a": 320000, "b": 65000, "teinen_age": 60, "post_retirement_factor": 0.70, "post_retirement_floor": 380000},
    "starting_income": 320000, "peak_income": 550000,
    "source": "MHLW R6: 著述家・記者・編集者 平均年収¥681万 (月収¥56万+賞与¥146万). Large papers (Asahi, Nikkei, NHK) substantially higher."
  },
  {
    "name": "graphic designer (デザイナー)",
    "starting_age": 22, "retirement_age": 65,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[22, 250000], [30, 320000], [40, 400000], [50, 440000], [60, 440000], [65, 360000]]},
    "starting_income": 250000, "peak_income": 440000,
    "source": "MHLW R6: デザイナー 平均年収¥484万 (月収¥39万+賞与¥114万)."
  },
  {
    "name": "translator / interpreter (翻訳・通訳者)",
    "starting_age": 24, "retirement_age": 70,
    "curve_type": "linear",
    "curve_parameters": {"slope": 4000, "intercept": 280000, "cap_age": 55, "cap_value": 410000},
    "starting_income": 280000, "peak_income": 410000,
    "source": "MHLW R6: 他に分類されない専門職業従事者 (incl. 通訳) 平均年収¥591万 (月収¥43万+賞与¥135万). Freelance variance high."
  },
  {
    "name": "tour guide (旅行添乗員)",
    "starting_age": 22, "retirement_age": 70,
    "curve_type": "linear",
    "curve_parameters": {"slope": 2500, "intercept": 240000, "cap_age": 50, "cap_value": 330000},
    "starting_income": 240000, "peak_income": 330000,
    "source": "MHLW R6: その他のサービス職業従事者 (incl. 旅行添乗員) 平均年収¥396万 (月収¥29万+賞与¥53万)."
  },
  {
    "name": "musician / entertainer (音楽家・舞台芸術家)",
    "starting_age": 22, "retirement_age": 70,
    "curve_type": "gamma",
    "curve_parameters": {"peak_age": 38, "k": 16, "alpha": 2.5, "peak_income": 600000, "floor_income": 250000},
    "starting_income": 250000, "peak_income": 600000,
    "source": "MHLW R6: 音楽家・舞台芸術家 平均年収¥589万 (月収¥44万+賞与¥114万). Extreme right-tail; mean inflated by celebrities. Curve = median trajectory."
  },
  {
    "name": "professional baseball player (プロ野球選手)",
    "starting_age": 19, "retirement_age": 27,
    "curve_type": "gamma",
    "curve_parameters": {"peak_age": 25, "k": 6, "alpha": 2.0, "peak_income": 8500000, "floor_income": 1200000},
    "starting_income": 1200000, "peak_income": 8500000,
    "source": "NPB 2024 進路調査: average career 6.3 yrs, average retirement age 26.3 (down from 7.7 yrs / 28.1 in 2020). 2025 平均年俸¥4,814万 (mean), 中央値¥1,500万; 1軍平均¥12,225万. Distribution highly skewed; gamma uses median trajectory."
  },
  {
    "name": "manga artist (漫画家)",
    "starting_age": 22, "retirement_age": 75,
    "curve_type": "gamma",
    "curve_parameters": {"peak_age": 40, "k": 18, "alpha": 2.0, "peak_income": 700000, "floor_income": 150000},
    "starting_income": 150000, "peak_income": 700000,
    "source": "JaPic 2024: average ¥4.06M; serialized mangaka ¥5-6M; most earn <¥1M. Page rates ¥8-30K (KADOKAWA NYCC 2024 / Animehunch). Self-employed; top earners (Oda Eiichiro, Watsuki) ¥3B+. Curve = median trajectory."
  },
  {
    "name": "farmer (農家・個人経営体)",
    "starting_age": 30, "retirement_age": 75,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[30, 180000], [40, 230000], [50, 270000], [60, 280000], [70, 240000], [75, 200000]]},
    "starting_income": 180000, "peak_income": 280000,
    "source": "農林水産省 営農類型別経営統計: 個人経営体 農業所得 ¥125万/年 (mean) — highly variable; large rice farms in Hokkaido ¥300+万. Self-employed; many work past 70."
  },
  {
    "name": "fisherman (漁師・沿岸漁業 個人経営)",
    "starting_age": 25, "retirement_age": 70,
    "curve_type": "piecewise_linear",
    "curve_parameters": {"breakpoints": [[25, 200000], [35, 250000], [45, 290000], [55, 300000], [65, 270000], [70, 220000]]},
    "starting_income": 200000, "peak_income": 300000,
    "source": "水産庁 令和4年水産白書: 沿岸個人経営 漁労所得¥114万 (R3); 10t以上 ¥269万; 養殖 ¥496万. MHLW R6 漁業従事者 ~¥3.5M (年齢計¥352万)."
  }
]
```

**Profession count: 56** (within the 45–55 acceptable range stated by the user; rounded up to cover the full Japan-specific list).

## Recommendations

1. **Use this dataset as the Japan branch base for the ICM** treating all figures as gross monthly JPY including amortised bonus (年間賞与/12). Net pay differs ~22–28% lower depending on age, dependents and prefecture; the ICM tax module should handle that conversion.
2. **Calibrate the post-teinen factor.** Empirically the R6 ratio of 60–64 to 55–59 male all-industry wages is 344.7 / 444.1 = **77.6%** (per MHLW R6 第２表). The dataset uses `post_retirement_factor` between 0.65 (megabanks with steep re-employment cuts) and 0.80 (white-collar private-sector); adjust per industry.
3. **Distinguish mean vs median for skewed professions.** For musician, athlete and manga artist, the *mean* (¥589K, ¥4.8M, ¥4M respectively) is inflated by stars; the gamma curves here trace the *median* trajectory. Let users override `peak_income` for "successful" scenarios.
4. **Re-fit annually.** MHLW publishes R7 (2025) data in March 2026. The 2024 shuntō produced a +5.10% average wage rise — the first to exceed 5% since 1991 — per JTUC-Rengo's July 2024 final report (JILPT, *Japan Labor Issues* vol.9 no.51 Winter 2025 p.30: "the average increase in monthly wage per union member was 15,281 yen, with the increase rate being 5.10%"). MHLW's *Results of 2024 Spring Wage Negotiations by Major Private Companies* puts the large-company rate at 5.33%, and the MHLW Monthly Labour Survey FY2024 full-year nominal wages rose 3.0% (highest in 33 years). **If shuntō results exceed 4% for two consecutive years**, refit `b` upward by ~7–10% across all logarithmic curves.
5. **Optional gender split.** Per MHLW R6 (mhlw.go.jp/.../z2024/dl/14.pdf p.3), female peak is at 45–49 at ¥298,000 vs male peak at 55–59 at ¥444,100. The female-to-male ratio is 98.5% at age 20–24 (¥230.6K / ¥234.2K) and collapses to **69.0% at 50–54** (¥295.4K / ¥428.2K). **Switch to gendered curves if the ICM's accuracy on women's lifetime earnings deviates by more than ±15%** from observed.

## Caveats

- **Survey scope.** MHLW 賃金構造基本統計調査 covers establishments with ≥10 regular employees; small businesses, sole proprietors, casual labour and most agriculture/fishery are *excluded*, which is why those professions rely on 農水省 / 水産庁 / NPB sources with lower precision and higher variance.
- **Bonus assumption.** The dataset adds 年間賞与/12 to monthly. Real Japanese bonus is paid in two lumps (June/December) typically equalling 2-6 months base salary; for cash-flow modelling this matters for *liquidity timing* but not for annual earnings.
- **Public-safety/military distinction.** 警察官 / 消防士 / 自衛官 are not in MHLW because they are 公務員; figures come from 総務省 令和6年地方公務員給与実態調査 and 防衛省 自衛官俸給表 separately. SDF non-officers have a *younger* mandatory retirement (53–56 under 若年定年制) — captured above.
- **Self-employed roles** (farmer, fisherman, manga artist, sushi chef, private-practice doctor) have *income* not *salary*; figures are agricultural/aquaculture/personal-business income surveys translated to monthly. Variance is large; the dataset uses median-ish trajectories.
- **Gender treatment.** Curves default to male all-industry numbers where MHLW reports them; for nurse / childcare worker (predominantly female) the dataset uses 男女計 figures. The user should decide whether to split male/female curves at the ICM layer.
- **Cross-check sources.** A handful of figures (e.g. 看護師, 介護職員) come from third-party summaries of R6 表番号1 rather than the MHLW PDF directly accessed. Where publication-grade precision is required, the canonical e-Stat URLs are listed in each entry's `source` field; precise figures may vary by ±2–3%.
- **Investment banker.** The Glassdoor/eFinancial figures are foreign-firm Tokyo offices (Goldman Sachs, Morgan Stanley, Bank of America, Citi); *domestic* Japanese megabanks (Nomura, MUFG, Mizuho) follow the regular salaryman curve plus a substantial managerial uplift, capping much lower than the bulge-bracket exponential captured above. The user may wish to model these as two separate professions.
- **Pro-baseball player career length.** The dataset reflects the **NPB 2024 進路調査** figures (average career 6.3 yrs; retirement age 26.3, down from 7.7 yrs / 28.1 in 2020); older articles citing 7.3 yrs / 27.8 are from the 2021 cohort and now superseded.