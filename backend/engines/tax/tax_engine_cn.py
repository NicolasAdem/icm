"""
tax_engine_cn.py — China Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (企业职工)
    CivilServant        — Public-sector / government employees (机关事业单位职工)
    SelfEmployedIncome  — Individual business owners / sole proprietors (个体工商户)

All monetary amounts are in CNY (Chinese Yuan Renminbi).  The ICM frontend
is responsible for EUR/CNY conversion; the exchange rate constant below is
provided for reference only and is not used inside this engine.

Reference jurisdiction: Beijing (北京市) — used for all social-insurance base
ceilings/floors and housing-fund parameters, which vary by city.

Key legal sources
-----------------
    IIT Law       《中华人民共和国个人所得税法》, 7th amendment, NPC Standing
                  Committee, 31 August 2018; effective 1 January 2019.
                  ("IIT Law")
    IIT Regs      《个人所得税法实施条例》, State Council Order No. 707,
                  18 December 2018.  ("IIT Regs")
    SI Law        《中华人民共和国社会保险法》, 2010 (amended 2018).
    CS Pension    Guofa [2015] No. 2 — civil-servant / public-institution
                  pension reform effective 1 October 2014.
    Maternity     Guobanfa [2019] No. 10 — maternity merged into medical
                  insurance for employees.
    HF Regs       State Council Order No. 350 (2002, amended 2019) —
                  Housing Provident Fund Regulations.
    HF Tax        Caishui [2006] No. 10 — housing-fund contributions are
                  deductible against IIT (pre-tax treatment).
    SE Relief     MOF/STA Announcement 2023 No. 12 — 50 % IIT reduction on
                  annual business income ≤ CNY 2,000,000; in force
                  1 January 2023 – 31 December 2027.
    BJ SI 2025    北京市人力资源和社会保障局等《关于2025年度各项社会保险
                  缴费工资基数上下限的通告》, 18 September 2025.
                  (rsj.beijing.gov.cn — "BJ SI 2025")
    BJ HF 2025    北京住房公积金管理中心《关于2025住房公积金年度缴存有关
                  问题的通知》— Beijing Housing Fund 2025 annual notice.

Tax-year / rate-year note
--------------------------
    IIT is assessed on the calendar year (1 January – 31 December 2025).
    Beijing social-insurance bases run on a *rate year* (1 July 2025 –
    30 June 2026) announced each September.  This engine uses the BJ SI 2025
    bases throughout; a new version will be required when BJ SI 2026 is
    published (~September 2026).

Changelog
---------
    v1.0  Initial implementation covering tax year 2025 / Beijing SI 2025.
"""

from __future__ import annotations

# Currency this engine computes in. The simulator reads this and applies
# EUR<->CNY conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "CNY"

# ── Reference exchange rate (informational only — not used in calculations) ──
# 2025 calendar-year average: 1 EUR = 8.1234 CNY (exchange-rates.org, 2025).
# ICM converts currency externally; do not use this inside the engine.
_EUR_CNY_REFERENCE: float = 8.1234

# ── IIT constants (IIT Law, Articles 3 & 6; IIT Regs, Articles 13–15) ────────
# Standard basic deduction (基本减除费用): CNY 5,000/month = 60,000/year.
# IIT Law Art. 6(1); IIT Regs Art. 13.
_IIT_STANDARD_DEDUCTION_MONTHLY: float = 5_000.0
_IIT_STANDARD_DEDUCTION_ANNUAL: float  = 60_000.0

# ── Comprehensive-income PIT brackets (IIT Law, Rate Table I, Annex) ─────────
# Applied to annual *taxable* income (after all deductions).
# Formula: IIT = taxable_income × rate − quick_deduction
# Unchanged since effective date of 1 January 2019; confirmed for 2025.
_IIT_BRACKETS: list[tuple[float, float, float]] = [
    #  upper_bound   rate    quick_deduction
    (  36_000.0,    0.03,       0.0),
    ( 144_000.0,    0.10,   2_520.0),
    ( 300_000.0,    0.20,  16_920.0),
    ( 420_000.0,    0.25,  31_920.0),
    ( 660_000.0,    0.30,  52_920.0),
    ( 960_000.0,    0.35,  85_920.0),
    (float("inf"),  0.45, 181_920.0),
]

# ── Business-income PIT brackets (IIT Law, Rate Table II, Annex) ─────────────
# Applies to SelfEmployedIncome (个体工商户经营所得).
# Annual taxable business income after costs, expenses, and CNY 60k deduction.
_BUSINESS_INCOME_BRACKETS: list[tuple[float, float, float]] = [
    #  upper_bound    rate    quick_deduction
    (  30_000.0,     0.05,      0.0),
    (  90_000.0,     0.10,  1_500.0),
    ( 300_000.0,     0.20, 10_500.0),
    ( 500_000.0,     0.30, 40_500.0),
    (float("inf"),   0.35, 65_500.0),
]

# MOF/STA Announcement 2023 No. 12: annual taxable business income up to this
# threshold qualifies for a 50 % IIT reduction (in force to 31 Dec 2027).
_SE_HALF_TAX_CEILING_ANNUAL: float = 2_000_000.0

# ── Beijing 2025 social-insurance base limits (BJ SI 2025) ───────────────────
# Monthly contribution base ceiling: 300 % of 2024 Beijing average wage
# (CNY 11,937/month × 3 = 35,811).  BJ SI 2025.
_BJ_SI_BASE_CEILING_MONTHLY: float = 35_811.0
# Monthly contribution base floor: 60 % of 2024 Beijing average wage
# (CNY 11,937/month × 0.60 = 7,162.2, truncated).  BJ SI 2025.
_BJ_SI_BASE_FLOOR_MONTHLY: float    =  7_162.0

# ── Employee social-insurance rates (企业/机关事业单位职工个人缴费比例) ────────
# Pension (基本养老保险) — employee side: 8 %.  IIT Law Art. 6; SI Law Art. 12.
_EMP_PENSION_RATE: float      = 0.08
# Medical (职工基本医疗保险含生育) — employee side: 2 % of base.  BJ SI 2025.
_EMP_MEDICAL_RATE: float      = 0.02
# Medical flat surcharge (大额医疗互助基金): CNY 3/month.  BJ SI 2025.
_EMP_MEDICAL_FLAT_MONTHLY: float = 3.0
# Unemployment (失业保险) — employee side: 0.5 %.  BJ SI 2025.
_EMP_UNEMPLOYMENT_RATE: float = 0.005
# Work injury — employee pays 0 %.  SI Law Art. 33.
_EMP_WORK_INJURY_RATE: float  = 0.0
# Maternity — merged into medical in Beijing since Guobanfa [2019] No. 10.
_EMP_MATERNITY_RATE: float    = 0.0

# Civil-servant occupational annuity (职业年金) — employee side: 4 %.
# Guofa [2015] No. 2; mandatory for all 机关事业单位 employees since 2014.
# Pre-tax treatment: contributions are excluded from IIT at the contribution
# stage (taxed on withdrawal — EET system).
_CS_OCCUPATIONAL_ANNUITY_RATE: float = 0.04

# ── Employer social-insurance rates (单位缴费比例, Beijing 2025) ─────────────
# Pension: 16 %.  IIT Regs; BJ SI 2025.
_ER_PENSION_RATE: float       = 0.16
# Medical (incl. maternity, 大额医疗互助): 9.8 % total.
# Reduced from 10.8 % effective 1 January 2021 by Beijing Medical Insurance
# Bureau notice; unchanged in 2025.  BJ SI 2025.
_ER_MEDICAL_RATE: float       = 0.098
# Unemployment: 0.5 %.  BJ SI 2025.
_ER_UNEMPLOYMENT_RATE: float  = 0.005
# Work injury: 0.2 % baseline (Beijing HRSS illustrative rate, lowest risk
# class).  Actual rate varies by industry (0.2–1.9 %) per Renshebufa [2015]
# No. 71.  # TODO: verify — pass employer's actual industry classification
# for production payroll; 0.2 % is the baseline for risk class 1.
_ER_WORK_INJURY_RATE: float   = 0.002

# Employer total rate (used by get_employer_social_contribution_rate).
# = pension + medical + unemployment + work_injury (maternity merged into medical)
_ER_TOTAL_RATE_EMPLOYEE: float = (
    _ER_PENSION_RATE + _ER_MEDICAL_RATE + _ER_UNEMPLOYMENT_RATE + _ER_WORK_INJURY_RATE
)  # 0.265 (26.5 %) at the 0.2 % work-injury baseline

# Civil servant employer rates are structurally identical to enterprise rates
# for the five main insurances.  The occupational annuity adds 8 % employer.
_CS_OCCUPATIONAL_ANNUITY_ER_RATE: float = 0.08
_ER_TOTAL_RATE_CIVIL_SERVANT: float = (
    _ER_TOTAL_RATE_EMPLOYEE + _CS_OCCUPATIONAL_ANNUITY_ER_RATE
)  # 0.345 (34.5 %)

# ── Beijing 2025 housing provident fund (住房公积金, BJ HF 2025) ──────────────
# Contribution rate (employer = employee): 5–12 %; default 12 % for Beijing.
# HF Regs Art. 18; BJ HF 2025.
_HF_RATE_DEFAULT: float        = 0.12        # 12 % each side (typical Beijing)
_HF_RATE_MIN: float            = 0.05        # statutory minimum
# HF base ceiling: same as SI ceiling.  BJ HF 2025.
_HF_BASE_CEILING_MONTHLY: float = 35_811.0
# HF base floor (updated 1 September 2025 to align with revised minimum wage).
# BJ HF 2025.
_HF_BASE_FLOOR_MONTHLY: float  =  2_540.0

# ── Self-employed voluntary social insurance (灵活就业人员, Beijing 2025) ──────
# Flexible-employment individuals choose their own SI base (7,162–35,811).
# Pension rate (all employee-paid, no employer): 20 %.  BJ SI 2025.
_SE_FLEX_PENSION_RATE: float        = 0.20
# Medical: flat CNY 584.92/month regardless of chosen base.  BJ SI 2025.
_SE_FLEX_MEDICAL_FLAT_MONTHLY: float = 584.92
# Unemployment: 1 %.  BJ SI 2025.
_SE_FLEX_UNEMPLOYMENT_RATE: float   = 0.01
# Work injury and maternity: not available to self-enrolled individuals.

# ── Supported income-type tokens ─────────────────────────────────────────────
_EMPLOYEE_TYPES: frozenset[str]     = frozenset({"employeesalary"})
_CIVIL_SERVANT_TYPES: frozenset[str]= frozenset({"civilservant"})
_SE_TYPES: frozenset[str]           = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str]      = _EMPLOYEE_TYPES | _CIVIL_SERVANT_TYPES | _SE_TYPES

_MONTHS: int = 12


# ── Internal helpers ──────────────────────────────────────────────────────────

def _apply_iit_brackets(
    annual_taxable: float,
    brackets: list[tuple[float, float, float]],
) -> float:
    """
    Apply a bracket schedule to *annual_taxable* income.

    Uses the Chinese quick-deduction formula:
        IIT = annual_taxable × rate − quick_deduction
    for the bracket that annual_taxable falls into.

    Works for both the 7-bracket comprehensive-income schedule and the
    5-bracket business-income schedule.

    Returns 0.0 for non-positive taxable income.
    """
    if annual_taxable <= 0.0:
        return 0.0
    for upper, rate, qd in brackets:
        if annual_taxable <= upper:
            return annual_taxable * rate - qd
    # Should never reach here given float("inf") sentinel, but be safe.
    _, rate, qd = brackets[-1]
    return annual_taxable * rate - qd


def _si_base_monthly(gross_monthly: float) -> float:
    """Clamp gross monthly to the Beijing 2025 SI contribution base."""
    return min(max(gross_monthly, _BJ_SI_BASE_FLOOR_MONTHLY), _BJ_SI_BASE_CEILING_MONTHLY)


def _hf_base_monthly(gross_monthly: float) -> float:
    """Clamp gross monthly to the Beijing 2025 housing-fund contribution base."""
    return min(max(gross_monthly, _HF_BASE_FLOOR_MONTHLY), _HF_BASE_CEILING_MONTHLY)


def _employee_deductions_monthly(gross_monthly: float) -> float:
    """
    Total monthly pre-tax deductions for an EmployeeSalary worker (Beijing 2025).

    Includes five social-insurance branches and housing fund (at default 12 %).
    All deductions are pre-tax per IIT Law Art. 6 and Caishui [2006] No. 10.

    Returns the combined monthly deduction amount in CNY.
    """
    base = _si_base_monthly(gross_monthly)
    pension      = base * _EMP_PENSION_RATE
    medical      = base * _EMP_MEDICAL_RATE + _EMP_MEDICAL_FLAT_MONTHLY
    unemployment = base * _EMP_UNEMPLOYMENT_RATE
    hf_base      = _hf_base_monthly(gross_monthly)
    housing_fund = hf_base * _HF_RATE_DEFAULT
    return pension + medical + unemployment + housing_fund


def _civil_servant_deductions_monthly(gross_monthly: float) -> float:
    """
    Total monthly pre-tax deductions for a CivilServant worker (Beijing 2025).

    Identical to EmployeeSalary for the five main insurances and housing fund,
    plus a mandatory occupational annuity (职业年金) of 4 % of gross.
    Guofa [2015] No. 2.  The occupational annuity base is not capped at the
    SI ceiling for IIT purposes (# TODO: verify — some sources apply the SI
    ceiling to annuity base; others use actual salary.  Using SI-capped base
    here for conservatism.)
    """
    base = _si_base_monthly(gross_monthly)
    pension           = base * _EMP_PENSION_RATE
    medical           = base * _EMP_MEDICAL_RATE + _EMP_MEDICAL_FLAT_MONTHLY
    unemployment      = base * _EMP_UNEMPLOYMENT_RATE
    hf_base           = _hf_base_monthly(gross_monthly)
    housing_fund      = hf_base * _HF_RATE_DEFAULT
    occup_annuity     = base * _CS_OCCUPATIONAL_ANNUITY_RATE
    return pension + medical + unemployment + housing_fund + occup_annuity


def _se_voluntary_si_monthly(se_base_monthly: float) -> float:
    """
    Voluntary social-insurance contributions for a self-employed individual
    enrolled as 灵活就业人员 in Beijing 2025 (BJ SI 2025).

    se_base_monthly: chosen contribution base, clamped to [7,162, 35,811].
    Returns total monthly SI contribution in CNY.
    """
    base         = min(max(se_base_monthly, _BJ_SI_BASE_FLOOR_MONTHLY),
                       _BJ_SI_BASE_CEILING_MONTHLY)
    pension      = base * _SE_FLEX_PENSION_RATE
    medical      = _SE_FLEX_MEDICAL_FLAT_MONTHLY
    unemployment = base * _SE_FLEX_UNEMPLOYMENT_RATE
    return pension + medical + unemployment


def _compute_employee_net_monthly(
    gross_monthly: float,
    income_type_lower: str,
) -> float:
    """
    Core IIT computation for EmployeeSalary and CivilServant.

    Monthly withholding uses the annualised approach (multiply monthly amounts
    by 12 to get annual taxable, apply brackets, divide result by 12) which
    is equivalent to the cumulative withholding formula for steady income.
    IIT Regs Art. 25; STA Announcement 2018 No. 61.

    Returns net monthly take-home in CNY.
    """
    if income_type_lower in _CIVIL_SERVANT_TYPES:
        deductions_monthly = _civil_servant_deductions_monthly(gross_monthly)
    else:
        deductions_monthly = _employee_deductions_monthly(gross_monthly)

    # Annual taxable income
    annual_gross     = gross_monthly * _MONTHS
    annual_deductions= deductions_monthly * _MONTHS
    annual_taxable   = max(
        0.0,
        annual_gross - annual_deductions - _IIT_STANDARD_DEDUCTION_ANNUAL,
    )
    annual_iit = _apply_iit_brackets(annual_taxable, _IIT_BRACKETS)
    monthly_iit = annual_iit / _MONTHS

    return round(gross_monthly - deductions_monthly - monthly_iit, 2)


def _compute_se_net_monthly(gross_monthly: float) -> float:
    """
    Core IIT computation for SelfEmployedIncome (个体工商户经营所得).

    Model assumptions (documented for transparency):
    1.  gross_monthly is treated as gross business revenue before expenses.
        A standard cost ratio is applied: deductible costs = 35 % of revenue
        (a conservative proxy for the deemed-cost-deduction rate applied by
        Beijing tax bureaux under approved assessment — 核定征收.  For audit-
        collection taxpayers, actual costs would differ).
        # TODO: verify — the deemed cost rate varies by industry (20–92 %)
        per STA Announcement 2012 No. 13; 35 % is the Beijing service-sector
        default.  Consider exposing this as a parameter.
    2.  Voluntary SI contributions are computed using the SI floor base
        (CNY 7,162/month) — a common choice for sole proprietors.
        These are pre-tax per IIT Law Art. 6(3).
    3.  No housing-fund deduction is applied (HF is voluntary for self-employed
        and requires agency registration; omitted for conservatism).
    4.  The standard CNY 60,000/year personal deduction is applied once
        (assumes no other comprehensive income using the same deduction).
    5.  MOF/STA Announcement 2023 No. 12 50 % reduction applies to annual
        taxable business income ≤ CNY 2,000,000.

    Returns net monthly take-home in CNY.
    """
    # Step 1: Deductible costs (35 % deemed)
    annual_revenue      = gross_monthly * _MONTHS
    annual_costs        = annual_revenue * 0.35          # deemed expenses

    # Step 2: Voluntary SI contributions (at floor base)
    si_monthly          = _se_voluntary_si_monthly(_BJ_SI_BASE_FLOOR_MONTHLY)
    annual_si           = si_monthly * _MONTHS

    # Step 3: Annual taxable business income
    annual_taxable_raw  = max(
        0.0,
        annual_revenue - annual_costs - annual_si - _IIT_STANDARD_DEDUCTION_ANNUAL,
    )

    # Step 4: Apply 50 % reduction (Announcement 2023 No. 12)
    taxable_at_half = min(annual_taxable_raw, _SE_HALF_TAX_CEILING_ANNUAL)
    taxable_above   = max(0.0, annual_taxable_raw - _SE_HALF_TAX_CEILING_ANNUAL)

    annual_iit  = (
        _apply_iit_brackets(taxable_at_half, _BUSINESS_INCOME_BRACKETS) * 0.50
        + _apply_iit_brackets(taxable_above, _BUSINESS_INCOME_BRACKETS)
    )

    monthly_iit = annual_iit / _MONTHS
    net_monthly = gross_monthly - (annual_costs / _MONTHS) - si_monthly - monthly_iit
    return round(net_monthly, 2)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """
    Compute monthly net take-home income for a China resident in 2025.

    All amounts in CNY.  The ICM is responsible for EUR/CNY conversion.

    Parameters
    ----------
    gross_monthly   : Monthly gross income in CNY (before any deductions).
                      For SelfEmployedIncome this is treated as gross revenue.
    income_type     : One of 'EmployeeSalary', 'CivilServant',
                      'SelfEmployedIncome' (case-insensitive).
    fraction_of_time: Part-time factor (1.0 = full-time).  Scales the effective
                      gross before all computations.

    Returns
    -------
    float — Monthly net income in CNY, rounded to 2 decimal places.
            Returns 0.0 for zero or negative effective gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.

    Notes
    -----
    - Social insurance uses Beijing 2025 base limits (BJ SI 2025).
    - Housing fund defaults to 12 % (typical Beijing employer).
    - Special additional deductions (专项附加扣除) are set to zero (opt-in;
      require personal data not available to the ICM).
    - No local/municipal IIT surcharge exists in China (IIT is a national tax).
    - Civil servants include mandatory occupational annuity (职业年金) of 4 %.
    - Self-employed: 35 % deemed-cost ratio, voluntary SI at floor base,
      50 % IIT reduction on taxable income ≤ CNY 2,000,000 (Announcement
      2023 No. 12, in force through 31 December 2027).
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_cn only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    effective_gross = gross_monthly * fraction_of_time
    if effective_gross <= 0.0:
        return 0.0

    if it in _SE_TYPES:
        return _compute_se_net_monthly(effective_gross)
    return _compute_employee_net_monthly(effective_gross, it)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer social contribution rate as a decimal for Beijing 2025.

    Covers the five statutory insurances (pension 16 % + medical/maternity
    9.8 % + unemployment 0.5 % + work injury 0.2 % baseline).
    Civil servants additionally carry an 8 % occupational annuity.
    Self-employed have no employer-side; returns 0.0.

    Parameters
    ----------
    income_type : One of 'EmployeeSalary', 'CivilServant',
                  'SelfEmployedIncome' (case-insensitive).

    Returns
    -------
    float — Employer contribution rate as a decimal (e.g. 0.265 for 26.5 %).

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.

    Notes
    -----
    Work injury rate is the 0.2 % baseline (risk class 1).  For production
    payroll use the employer's actual classified rate (0.2–1.9 %).
    # TODO: verify — expose industry-class parameter once ICM supports it.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_cn only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    if it in _EMPLOYEE_TYPES:
        return _ER_TOTAL_RATE_EMPLOYEE          # 0.265
    if it in _CIVIL_SERVANT_TYPES:
        return _ER_TOTAL_RATE_CIVIL_SERVANT     # 0.345
    return 0.0                                  # SelfEmployedIncome


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Return a detailed tax-computation breakdown for transparency and testing.

    Returns a dict with keys:
        gross_monthly            — input gross (CNY/month)
        income_type              — income type used
        si_base_monthly          — clamped social-insurance base (CNY/month)
        si_employee_monthly      — total employee SI contribution (CNY/month)
        housing_fund_monthly     — employee housing-fund contribution (CNY/month)
        occupational_annuity_monthly — civil-servant annuity deduction (0 for others)
        total_pretax_deductions  — all pre-tax deductions (CNY/month)
        standard_deduction_monthly — basic allowance portion (CNY/month)
        annual_taxable           — net taxable income after all deductions (CNY/year)
        annual_iit               — IIT payable (CNY/year)
        monthly_iit              — IIT payable (CNY/month)
        net_monthly              — final take-home (CNY/month)
        effective_rate_pct       — total effective deduction rate (%)
        employer_rate            — employer social contribution rate (decimal)
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_cn only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    net = compute_net_monthly(gross_monthly, income_type) if gross_monthly > 0 else 0.0
    eff = round((1.0 - net / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    if it in _SE_TYPES:
        annual_revenue  = gross_monthly * _MONTHS
        annual_costs    = annual_revenue * 0.35
        si_monthly      = _se_voluntary_si_monthly(_BJ_SI_BASE_FLOOR_MONTHLY)
        annual_taxable_raw = max(
            0.0,
            annual_revenue - annual_costs - si_monthly * _MONTHS
            - _IIT_STANDARD_DEDUCTION_ANNUAL,
        )
        taxable_at_half = min(annual_taxable_raw, _SE_HALF_TAX_CEILING_ANNUAL)
        taxable_above   = max(0.0, annual_taxable_raw - _SE_HALF_TAX_CEILING_ANNUAL)
        annual_iit = (
            _apply_iit_brackets(taxable_at_half, _BUSINESS_INCOME_BRACKETS) * 0.50
            + _apply_iit_brackets(taxable_above, _BUSINESS_INCOME_BRACKETS)
        )
        return {
            "gross_monthly":              gross_monthly,
            "income_type":                income_type,
            "deemed_cost_rate":           0.35,
            "deemed_costs_monthly":       round(annual_costs / _MONTHS, 2),
            "si_base_monthly":            _BJ_SI_BASE_FLOOR_MONTHLY,
            "si_employee_monthly":        round(si_monthly, 2),
            "housing_fund_monthly":       0.0,
            "occupational_annuity_monthly": 0.0,
            "total_pretax_deductions":    round(annual_costs / _MONTHS + si_monthly, 2),
            "standard_deduction_monthly": _IIT_STANDARD_DEDUCTION_MONTHLY,
            "annual_taxable":             round(annual_taxable_raw, 2),
            "annual_iit":                 round(annual_iit, 2),
            "monthly_iit":                round(annual_iit / _MONTHS, 2),
            "net_monthly":                net,
            "effective_rate_pct":         eff,
            "employer_rate":              get_employer_social_contribution_rate(income_type),
        }

    # EmployeeSalary / CivilServant
    base = _si_base_monthly(gross_monthly)
    pension      = base * _EMP_PENSION_RATE
    medical      = base * _EMP_MEDICAL_RATE + _EMP_MEDICAL_FLAT_MONTHLY
    unemployment = base * _EMP_UNEMPLOYMENT_RATE
    si_total     = pension + medical + unemployment
    hf_base      = _hf_base_monthly(gross_monthly)
    hf           = hf_base * _HF_RATE_DEFAULT
    annuity      = base * _CS_OCCUPATIONAL_ANNUITY_RATE if it in _CIVIL_SERVANT_TYPES else 0.0
    total_ded    = si_total + hf + annuity

    annual_taxable = max(
        0.0,
        (gross_monthly - total_ded) * _MONTHS - _IIT_STANDARD_DEDUCTION_ANNUAL,
    )
    annual_iit = _apply_iit_brackets(annual_taxable, _IIT_BRACKETS)

    return {
        "gross_monthly":               gross_monthly,
        "income_type":                 income_type,
        "si_base_monthly":             round(base, 2),
        "si_employee_monthly":         round(si_total, 2),
        "housing_fund_monthly":        round(hf, 2),
        "occupational_annuity_monthly": round(annuity, 2),
        "total_pretax_deductions":     round(total_ded, 2),
        "standard_deduction_monthly":  _IIT_STANDARD_DEDUCTION_MONTHLY,
        "annual_taxable":              round(annual_taxable, 2),
        "annual_iit":                  round(annual_iit, 2),
        "monthly_iit":                 round(annual_iit / _MONTHS, 2),
        "net_monthly":                 net,
        "effective_rate_pct":          eff,
        "employer_rate":               get_employer_social_contribution_rate(income_type),
    }