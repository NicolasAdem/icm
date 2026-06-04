"""
tax_engine_ng.py — Nigerian Personal Income Tax Engine (tax year 2025)

Computes monthly net (take-home) income from gross monthly income for three
income types:

    EmployeeSalary      — Private-sector employees
    CivilServant        — Public-sector employees
    SelfEmployedIncome  — Self-employed (sole traders / professionals)

CURRENCY
--------
This engine is **NGN-native** (Nigerian Naira), NOT EUR.  Nigeria does not use
the euro, and all statutory thresholds are denominated in NGN.  The ICM template
comment "all thresholds in EUR monthly" does not apply here — exactly as the
Japanese engine (tax_engine_jp) is JPY-native.  `gross_monthly` is interpreted
as NGN/month and the return value is NGN/month.

WHICH LAW APPLIES TO TAX YEAR 2025
----------------------------------
Income earned in calendar/tax year 2025 is governed by the **Personal Income
Tax Act (PITA) Cap P8 LFN 2004, as amended** (notably by the Finance Acts 2019
and 2020).  The graduated PAYE scale is 7% / 11% / 15% / 19% / 21% / 24%, with
the Consolidated Relief Allowance (CRA) and a 1%-of-gross minimum tax.

The **Nigeria Tax Act 2025 (NTA)** was signed 26 June 2025 but takes effect
**1 January 2026** — it does NOT apply to 2025 income.  It replaces the above
with a 0%–25% scale, abolishes the CRA (substituting a rent relief), and removes
the 1% minimum tax.  Those parameters are recorded below in a SEPARATE, inactive
constants block (`_NTA_2026_*`) for the 2026 successor engine and are NOT used
by any 2025 computation here.

Reference sources are cited inline against every constant.

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0) -> float
    get_employer_social_contribution_rate(income_type)           -> float
    breakdown(gross_monthly, income_type)                        -> dict   (registry-compat)
    _apply_pit_brackets(chargeable_annual)                       -> float  (internal)

MODELLING ASSUMPTIONS (read before relying on outputs)
------------------------------------------------------
The ICM supplies only a single `gross_monthly` figure.  Nigerian pension and
NHF contributions are legally computed on sub-components of pay (basic + housing
+ transport for pension; basic salary for NHF), which the ICM does not provide.
Absent a component breakdown we treat the whole gross as the contribution base
(`_PENSIONABLE_FRACTION_OF_GROSS = 1.0`).  This is transparent and slightly
CONSERVATIVE (it maximises contributions, marginally understating net).  The
fraction is a single named constant — override it if component data becomes
available.  See the `# TODO: verify` flag on that constant.
"""

from __future__ import annotations

# Currency this engine computes in. The simulator reads this and applies
# EUR<->NGN conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "NGN"

# ─────────────────────────────────────────────────────────────────────────────
# CURRENCY
# ─────────────────────────────────────────────────────────────────────────────
_CURRENCY: str = "NGN"          # Nigerian Naira. Engine is NGN-native (not EUR).
_MONTHS: int   = 12

# ─────────────────────────────────────────────────────────────────────────────
# PERSONAL INCOME TAX — PITA 2025 graduated scale (the regime in force for 2025)
# Source: Personal Income Tax Act (PITA) Cap P8 LFN 2004, Sixth Schedule, as
#         amended by the PIT (Amendment) Act 2011 and the Finance Acts 2019/2020.
#         Confirmed against PwC Worldwide Tax Summaries — Nigeria (reviewed
#         29 Sep 2025) and the Chartered Institute of Taxation of Nigeria (CITN).
# Bands are (upper bound of band on ANNUAL chargeable income in NGN, marginal rate).
# ─────────────────────────────────────────────────────────────────────────────
_PIT_BRACKETS_2025: list[tuple[float, float]] = [
    (300_000.0,        0.07),   # first  NGN 300,000            @  7%
    (600_000.0,        0.11),   # next   NGN 300,000 (300k–600k)@ 11%
    (1_100_000.0,      0.15),   # next   NGN 500,000            @ 15%
    (1_600_000.0,      0.19),   # next   NGN 500,000            @ 19%
    (3_200_000.0,      0.21),   # next   NGN 1,600,000          @ 21%
    (float("inf"),     0.24),   # above  NGN 3,200,000          @ 24%
]

# Consolidated Relief Allowance (CRA) — PITA s.33(1) as amended.
# CRA = higher of (NGN 200,000 OR 1% of gross income) + 20% of gross income.
# Source: PITA s.33(1); FCT-IRS / PwC / Andersen Nigeria CRA guidance.
_CRA_FIXED_FLOOR: float        = 200_000.0   # NGN — the flat-amount limb of the "higher of" test
_CRA_GROSS_PCT_FLOOR: float    = 0.01        # 1% of gross income — alternative limb
_CRA_GROSS_PCT_VARIABLE: float = 0.20        # plus 20% of gross income

# Minimum tax — PITA s.37 as amended by Finance Act 2020.
# Where reliefs reduce computed tax below 1% of total income, 1% of total
# income is payable instead.  Source: PITA s.37; PwC; CITN.
_MINIMUM_TAX_RATE: float = 0.01              # 1% of total (gross) income

# PAYE exemption floor — employees earning no more than the national minimum
# wage are not liable to PAYE.  National Minimum Wage (Amendment) Act 2024
# (assented 29 Jul 2024; effective 1 May 2024) set the wage at NGN 70,000/month.
# Source: National Minimum Wage (Amendment) Act 2024.
_MIN_WAGE_MONTHLY: float = 70_000.0          # NGN/month — PAYE-exempt at or below this

# ─────────────────────────────────────────────────────────────────────────────
# EMPLOYEE-SIDE SOCIAL CONTRIBUTIONS (deducted from gross, reduce take-home)
# ─────────────────────────────────────────────────────────────────────────────
# Contributory Pension Scheme — Pension Reform Act (PRA) 2014.
#   Employee minimum 8%, employer minimum 10%, of "monthly emolument"
#   (= basic + housing + transport, PRA 2014 s.120).  Mandatory for the public
#   service and for private-sector organisations with 3+ employees (PRA s.2(1)).
#   Source: PRA 2014 ss.4(1), 120, 2(1); PenCom.
_PENSION_EMPLOYEE_RATE: float = 0.08         # employee share of pensionable pay
_PENSION_EMPLOYER_RATE: float = 0.10         # employer share of pensionable pay

# National Housing Fund (NHF) — NHF Act No. 3 of 1992 s.4: 2.5% of monthly basic.
#   Business Facilitation Act 2022 s.45 made NHF VOLUNTARY for private-sector
#   employees but it remains MANDATORY for the public sector and self-employed.
#   Source: NHF Act 1992 s.4; Business Facilitation Act 2022 s.45.
_NHF_RATE: float = 0.025                      # 2.5% of basic salary
# Default applicability per income type (whether the employee-side NHF is deducted):
_NHF_MANDATORY_EMPLOYEESALARY: bool = False   # private sector — voluntary post-BFA 2022 → off
_NHF_MANDATORY_CIVILSERVANT: bool   = True    # public sector  — mandatory

# National Health Insurance — NHIA Act 2022.
#   Mandatory enrolment for employers with 5+ staff (NHIA Act s.14(2)(a)), BUT
#   the Act does NOT fix a national contribution rate: s.31 delegates rate-setting
#   to State scheme Councils, so rates are scheme-dependent and frequently
#   EMPLOYER-FUNDED (employee net deduction = 0).  We therefore default the
#   EMPLOYEE NHIA deduction to 0% and expose it as a constant to override.
#   Source: NHIA Act 2022 ss.14(2)(a), 31; NHIA FAQ; KPMG Nigeria commentary.
# TODO: verify — NHIA employee rate is scheme-set, not statutory, and NHIA's own
#       pages are internally inconsistent (employer 3.25% vs 3.5%; employee
#       1.75% vs 1.5% for the Federal public scheme; 10%/5% of basic for private).
#       Defaulted to 0 (employer-funded) as the most common formal-sector reality.
_NHIA_EMPLOYEE_RATE: float = 0.0              # employee-side health deduction (employer-funded default)

# Contribution base assumption: fraction of GROSS treated as the pensionable /
# NHF base, since the ICM provides no basic/housing/transport split.
# TODO: verify against real payroll component data — Nigerian pension is legally
#       on basic+housing+transport and NHF on basic only; using 1.0 (full gross)
#       is a conservative simplification that slightly overstates contributions.
_PENSIONABLE_FRACTION_OF_GROSS: float = 1.0

# ─────────────────────────────────────────────────────────────────────────────
# EMPLOYER-SIDE SOCIAL CONTRIBUTIONS (returned by get_employer_social_contribution_rate)
# ─────────────────────────────────────────────────────────────────────────────
# Pension employer share: 10% (see _PENSION_EMPLOYER_RATE above).
# NSITF / Employee Compensation Scheme — Employee Compensation Act 2010:
#   1% of total monthly payroll, EMPLOYER-ONLY, for employers with 5+ employees.
#   Source: Employee Compensation Act 2010; NSITF.
_NSITF_EMPLOYER_RATE: float = 0.01
# Industrial Training Fund levy — ITF Act as amended by ITF (Amendment) Act 2011:
#   1% of total ANNUAL payroll, EMPLOYER-ONLY, for employers with 5+ employees OR
#   turnover >= NGN 50,000,000 p.a.  Expressed here as a 1%-of-payroll rate.
#   Source: ITF Act s.6(1); ITF (Amendment) Act 2011.
_ITF_EMPLOYER_RATE: float = 0.01
# NHIA employer share is scheme-set (see employee note) and excluded from the
# aggregate rate below because it is non-statutory and varies by scheme.

# Aggregate mandatory recurring employer rate by income type.
#   Employee / CivilServant: pension 10% + NSITF 1% + ITF 1% = 12% of payroll.
#   SelfEmployedIncome: there is no employer — the person IS the taxpayer — so 0%.
_EMPLOYER_RATE_EMPLOYEE: float = (
    _PENSION_EMPLOYER_RATE + _NSITF_EMPLOYER_RATE + _ITF_EMPLOYER_RATE
)  # = 0.12
_EMPLOYER_RATE_SELF_EMPLOYED: float = 0.0

# ─────────────────────────────────────────────────────────────────────────────
# NIGERIA TAX ACT 2025 — INACTIVE (effective 1 Jan 2026; recorded, NOT applied)
# Source: Nigeria Tax Act 2025 (assented 26 Jun 2025), Fourth Schedule; EY/PwC.
# Kept here so the 2026 successor engine has sourced values; no 2025 path uses them.
# ─────────────────────────────────────────────────────────────────────────────
_NTA_2026_BRACKETS: list[tuple[float, float]] = [
    (800_000.0,     0.00),    # first  NGN 800,000     @  0%  (tax-free)
    (3_000_000.0,   0.15),    # next   NGN 2,200,000   @ 15%
    (12_000_000.0,  0.18),    # next   NGN 9,000,000   @ 18%
    (25_000_000.0,  0.21),    # next   NGN 13,000,000  @ 21%
    (50_000_000.0,  0.23),    # next   NGN 25,000,000  @ 23%
    (float("inf"),  0.25),    # above  NGN 50,000,000  @ 25%
]
_NTA_2026_RENT_RELIEF_CAP: float = 500_000.0   # lower of NGN 500,000 or 20% of annual rent
_NTA_2026_RENT_RELIEF_PCT: float = 0.20

# ─────────────────────────────────────────────────────────────────────────────
# Income-type sets (case-insensitive, space-insensitive matching)
# ─────────────────────────────────────────────────────────────────────────────
_EMPLOYEE_TYPES: frozenset[str] = frozenset({"employeesalary", "civilservant"})
_SE_TYPES: frozenset[str]       = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str]  = _EMPLOYEE_TYPES | _SE_TYPES


# ─────────────────────────────────────────────────────────────────────────────
# Internal helpers
# ─────────────────────────────────────────────────────────────────────────────

def _normalise_type(income_type: str) -> str:
    """Lower-case and strip spaces; raise ValueError if unsupported."""
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_ng only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    return it


def _apply_pit_brackets(chargeable_annual: float) -> float:
    """
    Apply the PITA 2025 graduated PAYE scale to an annual chargeable income.

    Returns the gross annual income tax (NGN) BEFORE the minimum-tax floor and
    BEFORE the minimum-wage exemption are considered.  Does not include any State
    development levy; PITA PAYE only.
    """
    if chargeable_annual <= 0.0:
        return 0.0

    tax  = 0.0
    prev = 0.0
    for upper, rate in _PIT_BRACKETS_2025:
        if chargeable_annual <= prev:
            break
        band = min(chargeable_annual, upper) - prev
        tax += band * rate
        prev = upper
    return tax


def _consolidated_relief_allowance(gross_income_annual: float) -> float:
    """
    CRA per PITA s.33(1): higher of (NGN 200,000 or 1% of gross income),
    plus 20% of gross income.  `gross_income_annual` must already have statutory
    deductions removed (PITA s.33(2) definition of "gross income").
    """
    if gross_income_annual <= 0.0:
        return 0.0
    fixed_or_pct = max(_CRA_FIXED_FLOOR, _CRA_GROSS_PCT_FLOOR * gross_income_annual)
    return fixed_or_pct + _CRA_GROSS_PCT_VARIABLE * gross_income_annual


def _employee_social_annual(annual_gross: float, income_type_lower: str) -> float:
    """
    Annual EMPLOYEE-side mandatory social contributions deducted from pay.

    EmployeeSalary / CivilServant:
        pension 8% of pensionable base
        + NHF 2.5% of base   (CivilServant only by default; private = voluntary/off)
        + NHIA employee share (default 0 — employer-funded)
    SelfEmployedIncome:
        0 — pension (Personal/Micro Pension Plan) is VOLUNTARY and NSITF/ITF are
        employer-only payroll levies that do not apply to a sole self-employed
        person.  Source: PRA 2014 s.2(3) (voluntary); Employee Compensation Act
        / ITF Act (employer-only).
    """
    if income_type_lower in _SE_TYPES:
        return 0.0

    base = annual_gross * _PENSIONABLE_FRACTION_OF_GROSS
    pension = base * _PENSION_EMPLOYEE_RATE

    nhf_applies = (
        _NHF_MANDATORY_CIVILSERVANT if income_type_lower == "civilservant"
        else _NHF_MANDATORY_EMPLOYEESALARY
    )
    nhf  = base * _NHF_RATE if nhf_applies else 0.0
    nhia = base * _NHIA_EMPLOYEE_RATE
    return pension + nhf + nhia


def _annual_pit(annual_gross: float, income_type_lower: str) -> float:
    """
    Full PITA 2025 income-tax computation for one annual gross figure.

    Order (PITA, post Finance Act 2020):
        1. statutory deductions (pension/NHF/NHIA) removed
        2. "gross income" = annual_gross - statutory deductions
        3. CRA computed on gross income
        4. chargeable income = gross income - CRA
        5. graduated bands applied
        6. minimum-wage PAYE exemption (employees only)
        7. minimum tax floor (1% of total income)
    Returns annual tax payable (NGN).
    """
    if annual_gross <= 0.0:
        return 0.0

    statutory      = _employee_social_annual(annual_gross, income_type_lower)
    gross_income   = max(0.0, annual_gross - statutory)
    cra            = _consolidated_relief_allowance(gross_income)
    chargeable     = max(0.0, gross_income - cra)
    bracket_tax    = _apply_pit_brackets(chargeable)

    # Minimum-wage PAYE exemption applies to EMPLOYEES only (not self-employed
    # direct-assessment taxpayers).
    is_employee = income_type_lower in _EMPLOYEE_TYPES
    if is_employee and annual_gross <= _MIN_WAGE_MONTHLY * _MONTHS:
        return 0.0

    minimum_tax = _MINIMUM_TAX_RATE * annual_gross
    return max(bracket_tax, minimum_tax)


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net (take-home) income for a Nigerian resident, tax year 2025.

    Parameters
    ----------
    gross_monthly : Monthly gross income in NGN (before any deductions).
    income_type   : 'EmployeeSalary', 'CivilServant', or 'SelfEmployedIncome'
                    (case-insensitive).
    fraction      : Part-time factor in (0, 1].  Scales the effective gross
                    before tax computation.  Defaults to 1.0 (full-time).

    Returns
    -------
    float — Monthly net income in NGN, rounded to 2 decimal places.
            Net = effective_gross - employee_social - PAYE.
            Returns 0.0 for zero or non-positive effective gross.
            Always 0 <= net <= effective_gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = _normalise_type(income_type)

    effective_gross = gross_monthly * fraction
    if effective_gross <= 0.0:
        return 0.0

    annual_gross   = effective_gross * _MONTHS
    social_annual  = _employee_social_annual(annual_gross, it)
    pit_annual     = _annual_pit(annual_gross, it)
    net_annual     = annual_gross - social_annual - pit_annual
    return round(net_annual / _MONTHS, 2)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the aggregate mandatory recurring EMPLOYER social contribution rate
    as a decimal of payroll, tax year 2025.

    EmployeeSalary / CivilServant:
        0.12  =  pension 10% (PRA 2014) + NSITF 1% (Employee Compensation Act
                 2010) + ITF 1% (ITF Act).  NHIA employer share is scheme-set
                 (NHIA Act 2022 s.31) and excluded as non-statutory/variable.
    SelfEmployedIncome:
        0.0   =  no employer exists; pension is voluntary and NSITF/ITF are
                 employer-only levies that do not apply to a sole proprietor.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = _normalise_type(income_type)
    if it in _SE_TYPES:
        return _EMPLOYER_RATE_SELF_EMPLOYED
    return _EMPLOYER_RATE_EMPLOYEE


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Detailed per-step computation breakdown (registry-compat helper).

    The ICM registry documents `breakdown(gross_monthly, income_type)` as part of
    the minimum engine interface, so it is provided here in addition to the two
    mandated public functions.  Intended for transparency, reporting and testing.

    Keys (annual figures unless suffixed _monthly):
        gross_monthly, income_type, currency,
        social_monthly, social_annual,
        gross_income (CRA base), cra,
        chargeable, annual_tax, monthly_tax,
        net_monthly, effective_rate_pct,
        employer_rate
    """
    it = _normalise_type(income_type)

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "currency": _CURRENCY,
            "social_monthly": 0.0, "social_annual": 0.0,
            "gross_income": 0.0, "cra": 0.0, "chargeable": 0.0,
            "annual_tax": 0.0, "monthly_tax": 0.0,
            "net_monthly": 0.0, "effective_rate_pct": 0.0,
            "employer_rate": get_employer_social_contribution_rate(income_type),
        }

    annual_gross   = gross_monthly * _MONTHS
    social_annual  = _employee_social_annual(annual_gross, it)
    gross_income   = max(0.0, annual_gross - social_annual)
    cra            = _consolidated_relief_allowance(gross_income)
    chargeable     = max(0.0, gross_income - cra)
    annual_tax     = _annual_pit(annual_gross, it)
    net_monthly    = compute_net_monthly(gross_monthly, income_type, 1.0)
    eff_rate       = round((1.0 - net_monthly / gross_monthly) * 100, 2)

    return {
        "gross_monthly":      gross_monthly,
        "income_type":        income_type,
        "currency":           _CURRENCY,
        "social_monthly":     round(social_annual / _MONTHS, 2),
        "social_annual":      round(social_annual, 2),
        "gross_income":       round(gross_income, 2),
        "cra":                round(cra, 2),
        "chargeable":         round(chargeable, 2),
        "annual_tax":         round(annual_tax, 2),
        "monthly_tax":        round(annual_tax / _MONTHS, 2),
        "net_monthly":        net_monthly,
        "effective_rate_pct": eff_rate,
        "employer_rate":      get_employer_social_contribution_rate(income_type),
    }