"""
tax_engine_jp.py — Japanese Personal Income Tax Engine (令和7年 / Tax Year 2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (会社員)
    CivilServant        — Public-sector employees (公務員 / 共済組合員)
    SelfEmployedIncome  — Self-employed (個人事業主 / 第1号被保険者)

CURRENCY CONVENTION
-------------------
Japan's tax and social-insurance system is JPY-native: every threshold,
bracket, and ceiling is defined as an integer JPY amount, and the entire
withholding/年末調整 machinery operates in whole yen.  This engine therefore
operates in JPY throughout — `gross_monthly` is interpreted as JPY per month,
and the returned net is JPY per month.

The ICM as a whole presents figures in EUR; FX conversion (JPY ↔ EUR) is a
presentation-layer concern and is NOT performed inside this engine.  Callers
that need EUR figures must apply a spot rate before/after invoking this engine.
Mixing FX inside the tax engine would (a) make the engine non-deterministic,
(b) corrupt the JPY-integer rounding rules baked into Japanese withholding
tables, and (c) defeat the purpose of having a country-specific module.

All figures reflect Tax Year 2025 parameters as established by:
    - 令和7年度税制改正法 (NTA / Ministry of Finance, 公布 March 2025;
      basic-deduction reform 施行 1 Dec 2025, applied retroactively to all
      令和7年分 income)
    - Reference: https://www.nta.go.jp/users/gensen/2025kiso/index.htm
    - 令和7年分 年末調整のしかた (NTA pamphlet, nencho2025/pdf/102.pdf, .../115.pdf)

CALENDAR-YEAR vs FISCAL-YEAR
----------------------------
Japan's income tax operates on the calendar year (Jan–Dec 2025).
Social insurance operates on the fiscal year (April 2025 – March 2026).
The engine uses FY2025 social-insurance rates (effective Apr 2025) throughout,
which slightly overstates contributions for Jan–Mar 2025 income but matches
the standard 年末調整 reconciliation methodology (NTA does not pro-rate).

Reference parameters
--------------------
National income tax brackets:   5% / 10% / 20% / 23% / 33% / 40% / 45%
Reconstruction surtax:          2.1% on base national tax (復興特別所得税)
Inhabitant tax (住民税):        flat 10% (6% municipal + 4% prefectural) + ¥5,000 per-capita
Employee 厚生年金 rate:         9.15% (capped at 標準報酬月額 ¥650,000)
Employee 健康保険 (Tokyo):     4.955%  (capped at 標準報酬月額 ¥1,390,000)
Employee 介護保険 (40-64):     0.795%  (national flat; included in this engine)
Employee 雇用保険 (一般事業):   0.55%   (no ceiling)
Self-employed 国民年金:        ¥17,510/month flat (FY2025)
Self-employed 国民健康保険:    ~10% effective rate on taxable income (national-avg proxy;
                                actual rate is municipality-specific — see CAVEATS below)
Civil servant 共済 (40-64):    ~15.65% total employee share (地方職員共済 一般組合員)

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction) -> float
    get_employer_social_contribution_rate(income_type)        -> float
    breakdown(gross_monthly, income_type)                     -> dict
    _apply_pit_brackets(net_taxable_annual)                   -> float  (internal)

CAVEATS
-------
1. The engine ASSUMES the worker is aged 40–64 (so 介護保険 applies). For
   workers <40, the effective rate is ~0.8 percentage points lower; for
   workers ≥65 employed but enrolled in 後期高齢者医療, contributions differ
   substantially. The ICM does not currently carry an age field at the
   tax-engine boundary; if this becomes available, parameterize via a new
   argument rather than mutating the constants here.

2. 国民健康保険 is genuinely municipality-specific (~1,700 distinct
   parameter sets nationwide). This engine uses a national-average effective
   rate of 10% capped at the FY2025 statutory household maximum of
   ¥1,090,000/year. For high-net-worth scenarios in specific municipalities,
   this may diverge by ±20%.

3. 健康保険 rates differ by prefecture (協会けんぽ has 47 prefectural rates
   ranging from 9.44% in 沖縄県 to 10.78% in 佐賀県 in FY2025) and by
   insurer (健康保険組合 set their own rates, typically 8–10%). This engine
   uses the Tokyo 協会けんぽ rate of 9.91% (employee share 4.955%) as a
   reasonable national-representative value.

4. The 2025 reforms to 基礎控除 (basic deduction) and 給与所得控除
   (employment income deduction) were enacted with 施行 date 1 Dec 2025 but
   applied retroactively to all 令和7年分 income — confirmed by NTA. This
   engine uses the post-reform values throughout 2025.

5. The new ¥1.78M non-taxable threshold (年収の壁) agreed politically in
   late 2025 takes effect from 2026 income onward (令和8年度税制改正) and
   is NOT applied to 2025 figures.

6. The minimum-tax regime for taxable income > ¥330M (22.5% floor) is
   modelled. Per Daiwa Institute analysis it affects only ~200-300 taxpayers
   nationally per year; included for completeness.
"""

from __future__ import annotations

# Currency this engine computes in. The simulator reads this and applies
# EUR<->JPY conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "JPY"

# ── 2025 Japan tax constants ─────────────────────────────────────────────────
# Source citations are inline at each constant. Primary sources:
#   NTA   = 国税庁 (National Tax Agency)
#   MHLW  = 厚生労働省 (Ministry of Health, Labour and Welfare)
#   MOF   = 財務省 (Ministry of Finance)
#   JPS   = 日本年金機構 (Japan Pension Service)
#   AKK   = 全国健康保険協会 (協会けんぽ / Japan Health Insurance Association)

_MONTHS: int = 12

# Floor: net cannot drop below 25% of gross. Japanese tax never produces such
# extreme effective rates organically (max marginal ~55% top-end), so this is
# purely a guard against pathological inputs / future bracket changes. The
# Belgian engine uses 35%; Japan's lower bound here reflects the higher peak
# marginal rate (45% PIT × 1.021 + 10% 住民税 + ~20% social ≈ 75% in extremis).
_NET_INCOME_FLOOR_RATE: float = 0.25


# ── National Income Tax brackets (所得税) ─────────────────────────────────────
# Source: NTA 令和7年分 年末調整の算出所得税額の速算表
# https://www.nta.go.jp/publication/pamph/gensen/nencho2025/pdf/115.pdf
# Schedule unchanged from prior years — only deductions changed in 令和7.
# Format: (upper_bound_annual_jpy, marginal_rate). Use float('inf') for top bracket.
_PIT_BRACKETS: list[tuple[float, float]] = [
    (1_950_000.0,  0.05),   # 5%   on first ¥1.95M
    (3_300_000.0,  0.10),   # 10%  to ¥3.30M
    (6_950_000.0,  0.20),   # 20%  to ¥6.95M
    (9_000_000.0,  0.23),   # 23%  to ¥9.00M
    (18_000_000.0, 0.33),   # 33%  to ¥18.00M
    (40_000_000.0, 0.40),   # 40%  to ¥40.00M
    (float("inf"), 0.45),   # 45%  above ¥40.00M
]

# Reconstruction surtax (復興特別所得税) — Special Reconstruction Measures Act,
# in force 2013-2037. Applied as a 2.1% surcharge on base national tax.
# Source: 復興財源確保法 第13条 / NTA. https://www.nta.go.jp/taxes/shiraberu/shinkoku/tokubetsu/.
_RECONSTRUCTION_SURTAX_RATE: float = 0.021

# Minimum-tax regime for ultra-high earners. Taxable income > ¥330M triggers
# a 22.5% floor on the excess. Source: 令和5年度税制改正 / 租税特別措置法 第41条の19.
# https://www.nta.go.jp/publication/pamph/shotoku/2025/pdf/04.pdf
_MIN_TAX_THRESHOLD_ANNUAL: float = 330_000_000.0
_MIN_TAX_RATE: float = 0.225


# ── Inhabitant Tax (住民税) ───────────────────────────────────────────────────
# Flat 10% income-proportional (所得割) + ¥5,000 per-capita (均等割).
# The 10% splits 6% municipal (市町村民税) + 4% prefectural (都道府県民税).
# Per-capita ¥5,000 = ¥3,000 municipal + ¥1,000 prefectural + ¥1,000 forest tax (森林環境税).
# Sources: 地方税法 第31条・第314条; 総務省 個人住民税.
# https://www.soumu.go.jp/main_sosiki/jichi_zeisei/czaisei/czaisei_seido/individual-inhabitant-tax.html
_INHABITANT_TAX_RATE: float = 0.10              # 所得割 combined
_INHABITANT_PER_CAPITA_ANNUAL: float = 5_000.0  # 均等割 + 森林環境税

# 住民税 basic deduction — NOT raised by the 2025 reform (which only touched
# national tax). Remains ¥430,000. Source: 地方税法 第34条第1項第30号.
_INHABITANT_BASIC_DEDUCTION: float = 430_000.0


# ── Employment Income Deduction (給与所得控除) ───────────────────────────────
# 令和7年分 schedule. Source: NTA 令和7年分 年末調整のしかた, p.102.
# https://www.nta.go.jp/publication/pamph/gensen/nencho2025/pdf/102.pdf
# Note: minimum raised from ¥550,000 (2024) to ¥650,000 (2025) — part of the
# 178万円の壁 reform package.
# Format: (upper_bound_salary_income, rate_above_prev, intercept_addend)
# For salary S in band: deduction = S * rate + addend, subject to floor/cap.
_EMPLOYMENT_DEDUCTION_MIN: float = 650_000.0
_EMPLOYMENT_DEDUCTION_MAX: float = 1_950_000.0
# Threshold-based slabs for income > ¥1.9M:
# (upper, slope, intercept) — applied as max(salary*slope + intercept, _MIN)
_EMPLOYMENT_DEDUCTION_SLABS: list[tuple[float, float, float]] = [
    (1_900_000.0,  0.00,  650_000.0),     # ≤ ¥1.9M: flat ¥650,000 minimum
    (3_600_000.0,  0.30,   80_000.0),     # ¥1.9M – ¥3.6M: 30% + ¥80,000
    (6_600_000.0,  0.20,  440_000.0),     # ¥3.6M – ¥6.6M: 20% + ¥440,000
    (8_500_000.0,  0.10, 1_100_000.0),    # ¥6.6M – ¥8.5M: 10% + ¥1,100,000
    (float("inf"), 0.00, 1_950_000.0),    # > ¥8.5M: flat ¥1,950,000 cap
]


# ── Basic Deduction (基礎控除) — TIERED, NEW IN 2025 ─────────────────────────
# Source: NTA 令和7年度税制改正による所得税の基礎控除の見直し等について
# https://www.nta.go.jp/users/gensen/2025kiso/index.htm
# Tiered by 合計所得金額 (total income after employment deduction).
# Notes:
#   ¥1.32M / ¥3.36M / ¥4.89M / ¥6.55M tiers above ¥580,000 are 令和7・8年限定;
#   they revert to ¥580,000 from 令和9 onward. We use the 令和7 values.
#   Format: (upper_bound_total_income, deduction_amount)
_BASIC_DEDUCTION_TIERS: list[tuple[float, float]] = [
    (1_320_000.0,   950_000.0),    # Permanent
    (3_360_000.0,   880_000.0),    # 令和7-8 boosted; reverts to ¥580k from 令和9
    (4_890_000.0,   680_000.0),    # 令和7-8 boosted; reverts to ¥580k from 令和9
    (6_550_000.0,   630_000.0),    # 令和7-8 boosted; reverts to ¥580k from 令和9
    (23_500_000.0,  580_000.0),    # Permanent (replaces former ¥480k flat)
    (24_000_000.0,  480_000.0),    # Unchanged from pre-2025
    (24_500_000.0,  320_000.0),    # Unchanged
    (25_000_000.0,  160_000.0),    # Unchanged
    (float("inf"),       0.0),     # No basic deduction above ¥25M
]


# ── Social Insurance — Employees (会社員) — FY2025 ──────────────────────────
# All rates effective April 2025. Source citations follow each constant.

# 厚生年金 (Employees' Pension) — fixed at 18.30% total since Sep 2017.
# Half employee (9.15%) / half employer (9.15%).
# Standard remuneration ceiling: ¥650,000/month (32-level grid).
# Source: 厚生年金保険法 第81条 / MHLW.
# https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000147284_00024.html
_KOSEI_NENKIN_EMPLOYEE_RATE: float = 0.0915
_KOSEI_NENKIN_EMPLOYER_RATE: float = 0.0915
_KOSEI_NENKIN_CEILING_MONTHLY: float = 650_000.0   # 標準報酬月額 上限

# 健康保険 — 協会けんぽ Tokyo FY2025 rate.
# Source: 協会けんぽ 令和7年度 都道府県単位保険料率 (2025-02-14 公表)
# https://www.kyoukaikenpo.or.jp/g7/cat330/sb3130/r07/250214/
# Tokyo total 9.91% → employee 4.955%, employer 4.955%.
# Standard remuneration ceiling: ¥1,390,000/month (50-level grid).
_KENPO_EMPLOYEE_RATE: float = 0.04955
_KENPO_EMPLOYER_RATE: float = 0.04955
_KENPO_CEILING_MONTHLY: float = 1_390_000.0

# 介護保険 (LTC insurance) — national flat rate for 協会けんぽ enrollees age 40-64.
# FY2025 total 1.59% → employee 0.795%, employer 0.795%. Down from 1.60% in FY2024.
# Applies to the same standard remuneration as 健康保険 (¥1,390,000 ceiling).
# Source: 協会けんぽ 令和7年度 介護保険料率.
_KAIGO_EMPLOYEE_RATE: float = 0.00795
_KAIGO_EMPLOYER_RATE: float = 0.00795

# 雇用保険 (Employment Insurance) — 一般事業 FY2025.
# Effective 1 April 2025 — first reduction since FY2017.
# Total 1.45% → employee 0.55%, employer 0.90%. NO ceiling.
# Source: MHLW 令和7年度の雇用保険料率について, LL070207保01.
# https://www.mhlw.go.jp/content/001401966.pdf
_KOYO_EMPLOYEE_RATE: float = 0.0055
_KOYO_EMPLOYER_RATE: float = 0.0090

# 労災保険 (Workers' Accident Compensation) — employer-only, varies by industry.
# Rate range: 0.25% (office work, communications) to 8.8% (mining).
# 一般事業 (office workers, "その他の各種事業") = 0.30%.
# Source: MHLW 令和7年度労災保険率表 (= 令和6年度, unchanged).
# https://www.mhlw.go.jp/content/roumuhiritu_r05.pdf
_ROSAI_EMPLOYER_RATE: float = 0.0030

# 子ども・子育て拠出金 (Child-rearing levy) — employer-only on 厚生年金 standard remuneration.
# FY2025 rate: 0.36%. Source: 子ども・子育て拠出金率 政令.
_KODOMO_EMPLOYER_RATE: float = 0.0036


# ── Self-employed Social Contributions ───────────────────────────────────────

# 国民年金 (National Pension) — flat monthly premium for 第1号被保険者.
# FY2025 (Apr 2025 - Mar 2026): ¥17,510/month. Up from ¥16,980 in FY2024.
# Source: 日本年金機構 国民年金保険料.
# https://www.nenkin.go.jp/service/kokunen/hokenryo/hokenryo.html
_KOKUMIN_NENKIN_MONTHLY: float = 17_510.0

# 国民健康保険 (National Health Insurance) — municipality-specific.
# This engine uses a national-average effective rate of 10% of taxable income,
# capped at the FY2025 statutory household annual maximum of ¥1,090,000:
#   - 医療分 ¥660,000 + 後期支援分 ¥260,000 + 介護分 ¥170,000 = ¥1,090,000
# Source: 国民健康保険法施行令 / 令和7年度 賦課限度額.
# This is a deliberate simplification — see CAVEATS in the module docstring.
_KOKUMIN_KENPO_RATE: float = 0.10
_KOKUMIN_KENPO_CEILING_ANNUAL: float = 1_090_000.0


# ── Civil Servants — 共済組合 (Kyosai) FY2025 ────────────────────────────────
# Tax treatment of civil-servant *income* is IDENTICAL to private-sector
# (same brackets, same 給与所得控除, same 基礎控除). Only the social-insurance
# vehicle differs: kyosai replaces 厚生年金 + 健康保険.
#
# Source: 地方職員共済組合 令和7年度掛金率表
# https://www.nagasaki.chikyosai.or.jp/wp-content/uploads/2025/05/R7_ritsuhyo.pdf
# Equivalent published rates from 東京都職員共済, 神奈川県市町村職員共済.
# (国家公務員共済 and 公立学校共済 use very similar rates.)
#
# Total kyosai employee burden (age 40-64, 一般組合員):
#   短期分 (health):           4.798%
#   福祉事業:                 0.138%
#   介護分 (40-64 only):       0.809%
#   厚生年金保険料 (一元化):    9.150%
#   退職等年金掛金 (3rd-tier): 0.750%
#   ─────────────────────────────────
#   Total:                    15.645%
# 厚生年金 portion has been harmonized at 18.3% total (9.15% employee)
# since the 被用者年金一元化 of October 2015.
_KYOSAI_EMPLOYEE_RATE: float = 0.15645    # Total employee kyosai share
_KYOSAI_EMPLOYER_RATE: float = 0.15645    # Employer matches symmetrically
# Same standard-remuneration ceilings as 厚生年金:
_KYOSAI_CEILING_MONTHLY: float = 650_000.0


# ── Supported income types (case-insensitive matching) ──────────────────────
_EMPLOYEE_TYPES: frozenset[str] = frozenset({"employeesalary"})
_CIVIL_TYPES: frozenset[str]    = frozenset({"civilservant"})
_SE_TYPES: frozenset[str]       = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str]  = _EMPLOYEE_TYPES | _CIVIL_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _apply_pit_brackets(net_taxable_annual: float) -> float:
    """
    Apply the 2025 Japanese national income tax bracket schedule.

    Returns the BASE annual income tax (所得税本体), before the 2.1%
    reconstruction surtax and before the minimum-tax floor.

    Computed by walking brackets bottom-up to keep the schedule data-driven
    (rather than using the closed-form quick-calc deductions, which would
    duplicate the bracket information).
    """
    if net_taxable_annual <= 0.0:
        return 0.0

    tax = 0.0
    prev = 0.0
    for upper, rate in _PIT_BRACKETS:
        if net_taxable_annual <= prev:
            break
        band = min(net_taxable_annual, upper) - prev
        tax += band * rate
        prev = upper
    return tax


def _employment_income_deduction(salary_annual: float) -> float:
    """
    Compute the 給与所得控除 for a given annual salary income.

    Returns the deduction amount in JPY. Applies the 令和7年分 schedule with
    a ¥650,000 floor and ¥1,950,000 cap.
    """
    if salary_annual <= 0.0:
        return 0.0

    for upper, slope, intercept in _EMPLOYMENT_DEDUCTION_SLABS:
        if salary_annual <= upper:
            deduction = salary_annual * slope + intercept
            # Apply floor and cap defensively.
            return max(_EMPLOYMENT_DEDUCTION_MIN,
                       min(deduction, _EMPLOYMENT_DEDUCTION_MAX))

    # Unreachable (last slab has upper=inf) but keep for safety.
    return _EMPLOYMENT_DEDUCTION_MAX


def _basic_deduction(total_income_annual: float) -> float:
    """
    Compute the 令和7年分 基礎控除 for a given total income.

    Returns the deduction amount in JPY based on the new tiered schedule.
    """
    if total_income_annual <= 0.0:
        return _BASIC_DEDUCTION_TIERS[0][1]   # ¥950,000 for nil income

    for upper, amount in _BASIC_DEDUCTION_TIERS:
        if total_income_annual <= upper:
            return amount
    return 0.0   # Unreachable — last tier is inf.


def _social_contributions_monthly(gross_monthly: float, income_type_lower: str) -> float:
    """
    Compute total monthly employee social-insurance contributions in JPY.

    Branches by income type:
        EmployeeSalary      — 厚生年金 (capped) + 健康保険 (capped) + 介護 + 雇用
        CivilServant        — kyosai (capped)
        SelfEmployedIncome  — 国民年金 (flat) + 国民健康保険 (capped per-household)

    Self-employed contributions are derived from ANNUAL income but expressed
    as a monthly figure for consistency with the other branches.
    """
    if income_type_lower in _EMPLOYEE_TYPES:
        # Pension and health insurance use *standard remuneration* — a discrete
        # 32/50-level bin lookup. For an aggregate engine without per-employee
        # payroll data, we approximate by capping the actual monthly gross at
        # the ceiling and applying the percentage rate directly. This matches
        # the average behaviour to within ~¥1,000/month per bin.
        kosei_base = min(gross_monthly, _KOSEI_NENKIN_CEILING_MONTHLY)
        kenpo_base = min(gross_monthly, _KENPO_CEILING_MONTHLY)
        koyo_base  = gross_monthly    # 雇用保険 — no ceiling

        return (
            kosei_base * _KOSEI_NENKIN_EMPLOYEE_RATE
            + kenpo_base * _KENPO_EMPLOYEE_RATE
            + kenpo_base * _KAIGO_EMPLOYEE_RATE     # 介護 shares the 健康保険 ceiling
            + koyo_base  * _KOYO_EMPLOYEE_RATE
        )

    if income_type_lower in _CIVIL_TYPES:
        kyosai_base = min(gross_monthly, _KYOSAI_CEILING_MONTHLY)
        # Civil servants also pay 雇用保険? — NO. 共済組合員 are exempt from
        # 雇用保険 (their unemployment-equivalent is handled by 退職手当 system).
        return kyosai_base * _KYOSAI_EMPLOYEE_RATE

    # SelfEmployedIncome
    # 国民年金 is a flat monthly premium independent of income.
    nenkin_monthly = _KOKUMIN_NENKIN_MONTHLY

    # 国民健康保険 — approximate as a % of annualized income, capped at the
    # statutory household maximum, then expressed monthly.
    annual_income = gross_monthly * _MONTHS
    kenpo_annual = min(annual_income * _KOKUMIN_KENPO_RATE,
                       _KOKUMIN_KENPO_CEILING_ANNUAL)
    kenpo_monthly = kenpo_annual / _MONTHS

    return nenkin_monthly + kenpo_monthly


def _net_taxable_income(annual_salary: float,
                        annual_social_contribution: float) -> float:
    """
    Compute 課税所得 (taxable income) for the national income tax.

    Stack:
        1. salary_income = annual_salary
        2. employment_income = salary_income - 給与所得控除
        3. social_deduction = annual_social_contribution (社会保険料控除, no cap)
        4. basic_deduction = 基礎控除 (tiered on 合計所得金額)
        5. taxable_income = max(0, employment_income - social_deduction - basic_deduction)

    Note: 課税所得 is rounded DOWN to the nearest ¥1,000 in actual filings
    (国税通則法 第118条). We preserve that rounding for fidelity.
    """
    if annual_salary <= 0.0:
        return 0.0

    employment_deduction = _employment_income_deduction(annual_salary)
    employment_income    = max(0.0, annual_salary - employment_deduction)

    basic_ded = _basic_deduction(employment_income)

    taxable = employment_income - annual_social_contribution - basic_ded
    if taxable <= 0.0:
        return 0.0

    # Round down to nearest ¥1,000 per 国税通則法 第118条.
    return float(int(taxable // 1_000) * 1_000)


def _national_income_tax(net_taxable_annual: float) -> float:
    """
    Compute the annual national income tax including the 2.1% reconstruction
    surtax and the minimum-tax floor (if applicable).
    """
    base_tax = _apply_pit_brackets(net_taxable_annual)

    # Minimum-tax check (租税特別措置法 第41条の19): triggered only above ¥330M.
    if net_taxable_annual > _MIN_TAX_THRESHOLD_ANNUAL:
        minimum_required = (net_taxable_annual - _MIN_TAX_THRESHOLD_ANNUAL) * _MIN_TAX_RATE
        if minimum_required > base_tax:
            base_tax = minimum_required

    # Reconstruction surtax — 2.1% on base. Net effective top rate becomes 45.945%.
    return base_tax * (1.0 + _RECONSTRUCTION_SURTAX_RATE)


def _inhabitant_tax(annual_salary: float,
                    annual_social_contribution: float) -> float:
    """
    Compute the annual inhabitant tax (住民税).

    Inhabitant tax has its OWN deduction stack:
        - Same 給与所得控除 as national tax
        - Same 社会保険料控除 (full, uncapped)
        - DIFFERENT basic deduction: flat ¥430,000 (NOT raised in 2025)
        - Flat 10% rate (所得割) + ¥5,000 per-capita (均等割)

    The basic-deduction differential is a deliberate policy feature of the
    2025 reform: it creates a gap where national tax = ¥0 but 住民税 > ¥0.

    Inhabitant tax is billed in ARREARS — 2025 income → assessed and paid
    June 2026 to May 2027. The engine returns the accrued annual amount;
    cash-flow timing is the ICM's responsibility.
    """
    if annual_salary <= 0.0:
        return 0.0

    employment_deduction = _employment_income_deduction(annual_salary)
    employment_income = max(0.0, annual_salary - employment_deduction)

    taxable = employment_income - annual_social_contribution - _INHABITANT_BASIC_DEDUCTION
    if taxable <= 0.0:
        # Still owe the per-capita levy if employment income > non-taxable threshold.
        # For simplicity (and to avoid under-collection), we always include it
        # when there is positive salary income. Some municipalities exempt very
        # low earners; the ~¥45,000 income threshold is below the engine's
        # operating range and is ignored.
        return _INHABITANT_PER_CAPITA_ANNUAL

    # Round down to nearest ¥1,000 (same rule as national tax).
    taxable = float(int(taxable // 1_000) * 1_000)
    income_proportional = taxable * _INHABITANT_TAX_RATE
    return income_proportional + _INHABITANT_PER_CAPITA_ANNUAL


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net income for a Japanese resident in tax year 2025.

    Parameters
    ----------
    gross_monthly : Monthly gross income in JPY (before any deductions).
    income_type   : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                    (case-insensitive).
    fraction      : Part-time factor (1.0 = full-time). Scales the effective
                    gross before tax computation. Must be in (0, 1].

    Returns
    -------
    float — Monthly net income in JPY, rounded to 2 decimal places.
            Always ≥ 25% of gross_monthly (floor clamping).
            Returns 0.0 for zero or negative gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_jp only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    effective_gross = gross_monthly * fraction
    if effective_gross <= 0.0:
        return 0.0

    # 1. Social contributions
    social_monthly = _social_contributions_monthly(effective_gross, it)
    social_annual  = social_monthly * _MONTHS

    # 2. National income tax
    if it in _SE_TYPES:
        # Self-employed: there is no 給与所得控除. Their analogue is 必要経費
        # (actual expenses), which is highly individual and OUTSIDE the scope
        # of this engine. For the ICM, we treat the gross as already-net-of-
        # expenses (i.e. 事業所得 = 売上 - 必要経費), which is the standard
        # convention for financial-planning tools. The 65万円 青色申告控除 is
        # also omitted (opt-in / requires bookkeeping).
        annual_income = effective_gross * _MONTHS
        basic_ded = _basic_deduction(annual_income)
        taxable = max(0.0, annual_income - social_annual - basic_ded)
        taxable = float(int(taxable // 1_000) * 1_000)
        national_tax = _national_income_tax(taxable)
        # Inhabitant tax for SE uses the same simplified stack.
        ih_taxable = max(0.0, annual_income - social_annual - _INHABITANT_BASIC_DEDUCTION)
        ih_taxable = float(int(ih_taxable // 1_000) * 1_000)
        inhabitant_tax = ih_taxable * _INHABITANT_TAX_RATE + _INHABITANT_PER_CAPITA_ANNUAL
    else:
        annual_salary = effective_gross * _MONTHS
        taxable = _net_taxable_income(annual_salary, social_annual)
        national_tax = _national_income_tax(taxable)
        inhabitant_tax = _inhabitant_tax(annual_salary, social_annual)

    # 3. Total annual deductions and net
    total_deductions_annual = social_annual + national_tax + inhabitant_tax
    annual_gross = effective_gross * _MONTHS
    net_annual = annual_gross - total_deductions_annual
    net_monthly_raw = round(net_annual / _MONTHS, 2)

    # 4. Floor clamp
    floor = round(effective_gross * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly_raw, floor)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the total employer-side social-contribution rate for a given income
    type, as a decimal (e.g. 0.165 = 16.5%).

    Returns 0.0 for SelfEmployedIncome (no employer).

    Parameters
    ----------
    income_type : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                  (case-insensitive).

    Returns
    -------
    float — Employer rate as decimal. Note this is an effective rate over
            *standard remuneration*; for an aggregate engine it can be applied
            to gross monthly pay to within ~1% of true cost.

    Raises
    ------
    ValueError — If income_type is not supported.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_jp only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if it in _EMPLOYEE_TYPES:
        # 厚生年金 + 健康保険 + 介護 + 雇用 + 労災 + 子ども・子育て拠出金
        return (
            _KOSEI_NENKIN_EMPLOYER_RATE
            + _KENPO_EMPLOYER_RATE
            + _KAIGO_EMPLOYER_RATE
            + _KOYO_EMPLOYER_RATE
            + _ROSAI_EMPLOYER_RATE
            + _KODOMO_EMPLOYER_RATE
        )

    if it in _CIVIL_TYPES:
        # Government matches kyosai symmetrically; no 雇用 / 労災 for 公務員.
        # 子ども・子育て拠出金 is paid by the government employer on the
        # 厚生年金 portion of standard remuneration (post-一元化, 2015).
        return _KYOSAI_EMPLOYER_RATE + _KODOMO_EMPLOYER_RATE

    # SelfEmployedIncome — no employer.
    return 0.0


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Return a detailed tax computation breakdown for a given monthly gross income.

    Intended for transparency, reporting, and unit-testing individual steps.
    All monetary values in JPY.

    Returns a dict with keys:
        gross_monthly             — input gross income (JPY/month)
        income_type               — income type used
        social_monthly            — total social contributions (JPY/month)
        social_annual             — total social contributions (JPY/year)
        employment_deduction      — 給与所得控除 (JPY/year), 0 for SE
        basic_deduction           — 基礎控除 (JPY/year)
        net_taxable               — annual taxable income for national tax (JPY/year)
        national_tax_annual       — national income tax incl. 2.1% surtax (JPY/year)
        inhabitant_tax_annual     — 住民税 (JPY/year)
        total_tax_annual          — national + inhabitant tax (JPY/year)
        net_monthly               — final net income after all deductions (JPY/month)
        effective_rate_pct        — effective total deduction rate as a percentage
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_jp only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "social_monthly": 0.0, "social_annual": 0.0,
            "employment_deduction": 0.0, "basic_deduction": 0.0,
            "net_taxable": 0.0,
            "national_tax_annual": 0.0, "inhabitant_tax_annual": 0.0,
            "total_tax_annual": 0.0,
            "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    annual_gross   = gross_monthly * _MONTHS
    social_monthly = _social_contributions_monthly(gross_monthly, it)
    social_annual  = social_monthly * _MONTHS

    if it in _SE_TYPES:
        employment_ded = 0.0
        basic_ded      = _basic_deduction(annual_gross)
        net_taxable    = max(0.0, annual_gross - social_annual - basic_ded)
        net_taxable    = float(int(net_taxable // 1_000) * 1_000)
        national_tax   = _national_income_tax(net_taxable)
        ih_taxable = max(0.0, annual_gross - social_annual - _INHABITANT_BASIC_DEDUCTION)
        ih_taxable = float(int(ih_taxable // 1_000) * 1_000)
        inhabitant_tax = ih_taxable * _INHABITANT_TAX_RATE + _INHABITANT_PER_CAPITA_ANNUAL
    else:
        employment_ded = _employment_income_deduction(annual_gross)
        emp_income     = max(0.0, annual_gross - employment_ded)
        basic_ded      = _basic_deduction(emp_income)
        net_taxable    = _net_taxable_income(annual_gross, social_annual)
        national_tax   = _national_income_tax(net_taxable)
        inhabitant_tax = _inhabitant_tax(annual_gross, social_annual)

    net_monthly = compute_net_monthly(gross_monthly, income_type, 1.0)
    eff_rate = (
        round((1.0 - net_monthly / gross_monthly) * 100, 2)
        if gross_monthly > 0 else 0.0
    )

    return {
        "gross_monthly":         gross_monthly,
        "income_type":           income_type,
        "social_monthly":        round(social_monthly, 2),
        "social_annual":         round(social_annual, 2),
        "employment_deduction":  round(employment_ded, 2),
        "basic_deduction":       round(basic_ded, 2),
        "net_taxable":           round(net_taxable, 2),
        "national_tax_annual":   round(national_tax, 2),
        "inhabitant_tax_annual": round(inhabitant_tax, 2),
        "total_tax_annual":      round(national_tax + inhabitant_tax, 2),
        "net_monthly":           net_monthly,
        "effective_rate_pct":    eff_rate,
    }