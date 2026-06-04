"""
tax_engine_in.py — Indian Personal Income Tax Engine (FY 2025-26 / AY 2026-27)

Computes monthly net (take-home) income from gross monthly income for three
income types:

    EmployeeSalary      — Private-sector salaried employees
    CivilServant        — Government employees (NPS-based social security)
    SelfEmployedIncome  — Self-employed / professionals (no mandatory EPF/ESI)

CURRENCY: INR-native (like the JP engine). All thresholds, ceilings and outputs
are in Indian Rupees (INR). The ICM works in monthly gross amounts; annual
figures from statute are divided by 12 where a monthly figure is needed.

REGIME: Implements the NEW TAX REGIME (the statutory *default* under
Section 115BAC(1A) of the Income-tax Act 1961, as amended by the Finance Act
2025). The Old Regime is intentionally NOT modelled: it depends on opt-in,
means-tested deductions (80C, HRA, home-loan interest, etc.) that require
personal data the ICM does not have. Income up to INR 12,00,000 total income is
effectively tax-free under the new regime via the Section 87A rebate.

INCOME-TYPE TAX TREATMENT
    Income tax itself is IDENTICAL for government and private employees —
    "salary is salary" under the Income-tax Act. The three income types differ
    ONLY in (a) the standard deduction eligibility and (b) the social-security
    architecture:
        EmployeeSalary  : standard deduction INR 75,000; EPF + ESI + Professional Tax
        CivilServant    : standard deduction INR 75,000; NPS (10% employee) + Professional Tax
        SelfEmployedIncome : NO standard deduction; NO mandatory EPF/ESI; Professional Tax (enrolment)

KEY MODELLING ASSUMPTION (flagged)
    The ICM supplies a single "gross_monthly" figure. EPF and NPS are levied on
    "basic wages + dearness allowance" (basic+DA), NOT on gross. Indian payroll
    has no universal basic:gross ratio. We assume basic+DA = 50% of gross
    (_BASIC_DA_FRACTION_OF_GROSS). This is the most common payroll convention
    and is the new-Wage-Code floor, but it is an assumption — see the constant.

SCOPE / NOT MODELLED
    - Old Regime and all opt-in deductions (80C/80D/HRA/24(b)/80CCD(1B), etc.).
    - Presumptive taxation (44AD / 44ADA): the engine receives a single income
      figure, not turnover, so self-employed gross is treated as taxable
      professional income directly. Callers wanting presumptive treatment must
      pre-process.
    - Capital-gains special rates (111A/112/112A) and the 15% surcharge cap that
      applies to them — the engine assumes ordinary (slab) income only.
    - State variation in Professional Tax: only the Maharashtra schedule is
      built in (PT is a state subject). See _professional_tax_monthly.

Reference: Income-tax Act 1961 as amended by the Finance Act 2025 (Act No. 7 of
2025); EPF & MP Act 1952; ESI Act 1948; Maharashtra State Tax on Professions,
Trades, Callings and Employments Act 1975. Figures in force for FY 2025-26.

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0)      -> float
    get_employer_social_contribution_rate(income_type)                -> float
    breakdown(gross_monthly, income_type="EmployeeSalary")            -> dict
    _apply_income_tax_slabs(taxable_annual)                          -> float  (internal)
"""
from __future__ import annotations

# Currency this engine computes in. The simulator reads this and applies
# EUR<->INR conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "INR"

# ── Income-tax constants — NEW REGIME, FY 2025-26 (AY 2026-27) ───────────────
# Section 115BAC(1A) of the Income-tax Act 1961, Table substituted by the
# Finance Act 2025 (Act No. 7 of 2025). Slabs on TOTAL income, in INR/year.
# Confirmed by the Income Tax Department Budget 2025 FAQ.
_PIT_SLABS_ANNUAL: list[tuple[float, float]] = [
    (400_000.0,        0.00),   # up to  4,00,000 — Nil
    (800_000.0,        0.05),   #  4,00,001 –  8,00,000 — 5%
    (1_200_000.0,      0.10),   #  8,00,001 – 12,00,000 — 10%
    (1_600_000.0,      0.15),   # 12,00,001 – 16,00,000 — 15%
    (2_000_000.0,      0.20),   # 16,00,001 – 20,00,000 — 20%
    (2_400_000.0,      0.25),   # 20,00,001 – 24,00,000 — 25%
    (float("inf"),     0.30),   # above 24,00,000 — 30%
]

# Section 87A rebate (new regime), 1st & 2nd provisos, as amended by Finance Act 2025.
_REBATE_87A_INCOME_LIMIT: float = 1_200_000.0   # Total income up to which tax becomes nil
_REBATE_87A_MAX_AMOUNT: float   = 60_000.0      # Max rebate (= slab tax at 12,00,000)

# Standard deduction for salaried/pension income, Section 16(ia) (new regime).
_STANDARD_DEDUCTION_SALARIED: float = 75_000.0  # INR/year; salary & pension only (NOT self-employed)

# Health and Education Cess — 4% on (income tax + surcharge). Finance Act 2025.
_HEALTH_EDUCATION_CESS_RATE: float = 0.04

# Surcharge on income tax (new regime), First Schedule to the Finance Act 2025.
# (lower_threshold_of_total_income, surcharge_rate). Highest rate CAPPED at 25%
# under the new regime (the old-regime 37% slab is abolished for 115BAC opt-ins).
_SURCHARGE_TIERS: list[tuple[float, float]] = [
    (5_000_000.0,  0.10),   # > 50,00,000  (50 lakh)   — 10%
    (10_000_000.0, 0.15),   # > 1,00,00,000 (1 crore)  — 15%
    (20_000_000.0, 0.25),   # > 2,00,00,000 (2 crore)  — 25% (also applies above 5 crore: capped)
]

_MONTHS: int = 12

# ── EPF (Employees' Provident Fund) — EPF & MP Act 1952 ──────────────────────
# Employee contribution 12% of basic+DA (Para 29, EPF Scheme 1952; the 12% rate
# is fixed by Central Government notification, statutory base in s.6 is 10%).
_EPF_EMPLOYEE_RATE: float = 0.12
# Statutory wage ceiling for mandatory EPF/EPS: INR 15,000/month basic+DA.
# G.S.R. 609(E) dated 22 Aug 2014, effective 1 Sep 2014.
_EPF_WAGE_CEILING_MONTHLY: float = 15_000.0

# Fraction of GROSS assumed to be basic+DA for EPF/NPS purposes. ASSUMPTION:
# the ICM gives only gross; Indian payroll has no universal ratio. 50% is the
# common convention and the new Wage-Code floor.
# TODO: verify — if the ICM is later extended to pass a basic:gross split,
#       replace this assumption with the actual basic+DA figure.
_BASIC_DA_FRACTION_OF_GROSS: float = 0.50

# ── ESI (Employees' State Insurance) — ESI Act 1948 ──────────────────────────
# Employee 0.75% of GROSS wages; applicable only when gross <= ceiling.
# Rates: G.S.R. 423(E) dated 13 Jun 2019, effective 1 Jul 2019 (Rule 51).
# Ceiling: gross INR 21,000/month (Rule 50, ESI (Central) Rules 1950, since 1 Jan 2017).
_ESI_EMPLOYEE_RATE: float        = 0.0075
_ESI_WAGE_CEILING_MONTHLY: float = 21_000.0   # ESI does NOT apply above this gross

# ── NPS (National Pension System) — for CivilServant ─────────────────────────
# Government employees (joined on/after 1 Jan 2004) contribute 10% of basic+DA;
# no wage ceiling. (Central employer pays 14% — see get_employer_social_contribution_rate.)
# A government employee is NOT covered by EPF/ESI (they have NPS + CGHS).
_NPS_EMPLOYEE_RATE: float = 0.10

# ── Professional Tax (Maharashtra) — Maharashtra State Tax on Professions,
#    Trades, Callings and Employments Act 1975, Schedule I (amended 2023). ─────
# State subject; Maharashtra used as the built-in representative schedule.
# Constitutional cap (Art. 276): INR 2,500/year. Monthly slabs (general schedule):
#   gross <= 7,500            : Nil
#   7,501 – 10,000            : INR 175/month
#   > 10,000                  : INR 200/month (INR 300 in February → 11*200 + 300 = 2,500/yr)
# NOTE: Maharashtra exempts women earning <= 25,000/month (Amendment Act 2023),
#       but the ICM has no gender field, so the general schedule is applied.
# TODO: verify per-state — Professional Tax varies by state (Karnataka, WB, TN, etc.).
_PT_THRESHOLD_NIL: float        = 7_500.0
_PT_THRESHOLD_MID: float        = 10_000.0
_PT_MONTHLY_MID: float          = 175.0
_PT_MONTHLY_HIGH: float         = 200.0
# Self-employed pay PT as a flat annual enrolment amount (max INR 2,500/year).
_PT_SELF_EMPLOYED_ANNUAL: float = 2_500.0

# ── Employer social contribution rates (returned as decimals) ────────────────
# EmployeeSalary employer EPF-side load on PF wages:
#   EPF/EPS 12% + EDLI 0.5% (s.6C) + EPF admin 0.5% (Para 30, EPF Scheme) = 13%.
#   (ESI 3.25% on gross applies additionally only when gross <= 21,000 — NOT
#    folded into this headline rate because it has a different base/condition.)
_EMPLOYER_RATE_EMPLOYEE: float    = 0.13
# CivilServant: Central Government NPS employer contribution = 14% of basic+DA.
# MoF/DFS Notification F. No. 1/3/2016-PR dated 31 Jan 2019, effective 1 Apr 2019.
# (Under the optional Unified Pension Scheme, effective 1 Apr 2025, the aggregate
#  government contribution is ~18.5%; NPS 14% is used as the default here.)
# TODO: verify — set to 0.185 if modelling UPS opt-in rather than default NPS.
_EMPLOYER_RATE_CIVIL_SERVANT: float = 0.14
# SelfEmployedIncome: no employer.
_EMPLOYER_RATE_SELF_EMPLOYED: float = 0.0

# ── Supported income types (case-insensitive matching) ───────────────────────
_TYPE_EMPLOYEE: str      = "employeesalary"
_TYPE_CIVIL_SERVANT: str = "civilservant"
_TYPE_SELF_EMPLOYED: str = "selfemployedincome"
_ALL_SUPPORTED: frozenset[str] = frozenset({
    _TYPE_EMPLOYEE, _TYPE_CIVIL_SERVANT, _TYPE_SELF_EMPLOYED,
})


# ── Internal helpers ──────────────────────────────────────────────────────────

def _normalise_type(income_type: str) -> str:
    """Lower-case, strip whitespace; raise ValueError for unsupported types."""
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_in only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    return it


def _apply_income_tax_slabs(taxable_annual: float) -> float:
    """
    Apply the FY 2025-26 NEW-REGIME slab schedule (Section 115BAC(1A)) to an
    annual total income. Returns slab tax in INR, BEFORE rebate, surcharge and
    cess. Does not include the Section 87A rebate.
    """
    if taxable_annual <= 0.0:
        return 0.0

    tax  = 0.0
    prev = 0.0
    for upper, rate in _PIT_SLABS_ANNUAL:
        if taxable_annual <= prev:
            break
        band = min(taxable_annual, upper) - prev
        tax += band * rate
        prev = upper
    return tax


def _tax_after_87a(slab_tax: float, taxable_annual: float) -> float:
    """
    Return income tax AFTER the Section 87A rebate and its marginal relief
    (new regime). Input is the raw slab tax; output is the tax actually payable
    before surcharge and cess.

    - Total income <= 12,00,000: full rebate (rebate = min(slab_tax, 60,000),
      and slab_tax <= 60,000 in this band) → tax nil.
    - Just above 12,00,000: NO rebate, but marginal relief caps tax payable at
      (income - 12,00,000) — additional tax cannot exceed income above the
      threshold. This is exactly min(slab_tax, income - 12,00,000); once
      slab_tax falls below that gap (above ~12,75,000) the normal slab tax
      naturally prevails.
    """
    if taxable_annual <= _REBATE_87A_INCOME_LIMIT:
        rebate = min(slab_tax, _REBATE_87A_MAX_AMOUNT)
        return slab_tax - rebate                      # → 0 in this band
    return min(slab_tax, taxable_annual - _REBATE_87A_INCOME_LIMIT)


def _apply_surcharge(tax_after_rebate: float, taxable_annual: float) -> float:
    """
    Compute surcharge on income tax (new regime) with marginal relief.

    Surcharge is levied on the income-tax amount once total income crosses
    50 lakh / 1 crore / 2 crore. Highest rate capped at 25% under the new regime.
    Marginal relief ensures (tax + surcharge) on income just above a threshold
    does not exceed [tax + surcharge at the threshold] + [income above threshold].
    """
    rate = 0.0
    threshold = 0.0
    prev_rate = 0.0
    for lower, r in _SURCHARGE_TIERS:
        if taxable_annual > lower:
            prev_rate = rate
            rate = r
            threshold = lower
    if rate == 0.0:
        return 0.0

    surcharge = tax_after_rebate * rate

    # Marginal relief: 87A never applies at these income levels, so the tax at
    # the threshold equals the slab tax at the threshold.
    tax_at_threshold = _apply_income_tax_slabs(threshold)
    surcharge_at_threshold = tax_at_threshold * prev_rate
    total_here = tax_after_rebate + surcharge
    total_at_threshold = tax_at_threshold + surcharge_at_threshold
    excess_income = taxable_annual - threshold
    relief = max(0.0, total_here - total_at_threshold - excess_income)
    return surcharge - relief


def _income_tax_annual(taxable_annual: float) -> float:
    """
    Full annual income tax under the new regime: slab tax → 87A rebate →
    surcharge (with marginal relief) → 4% Health & Education Cess.
    Returns INR/year.
    """
    if taxable_annual <= 0.0:
        return 0.0
    slab_tax         = _apply_income_tax_slabs(taxable_annual)
    tax_after_rebate = _tax_after_87a(slab_tax, taxable_annual)
    surcharge        = _apply_surcharge(tax_after_rebate, taxable_annual)
    cess             = (tax_after_rebate + surcharge) * _HEALTH_EDUCATION_CESS_RATE
    return tax_after_rebate + surcharge + cess


def _taxable_annual(annual_gross: float, income_type_lower: str) -> float:
    """Total taxable income: salaried/civil-servant get the standard deduction."""
    if income_type_lower in (_TYPE_EMPLOYEE, _TYPE_CIVIL_SERVANT):
        return max(0.0, annual_gross - _STANDARD_DEDUCTION_SALARIED)
    return max(0.0, annual_gross)  # self-employed: no standard deduction


def _professional_tax_monthly(gross_monthly: float, income_type_lower: str) -> float:
    """Maharashtra Professional Tax (representative state schedule), INR/month."""
    if income_type_lower == _TYPE_SELF_EMPLOYED:
        return round(_PT_SELF_EMPLOYED_ANNUAL / _MONTHS, 2)  # flat enrolment, monthly-averaged
    if gross_monthly <= _PT_THRESHOLD_NIL:
        return 0.0
    if gross_monthly <= _PT_THRESHOLD_MID:
        return _PT_MONTHLY_MID
    return _PT_MONTHLY_HIGH


def _employee_social_monthly(gross_monthly: float, income_type_lower: str) -> dict:
    """
    Employee-side mandatory social contributions, INR/month, broken out by component.

    EmployeeSalary : EPF (12% of capped basic+DA) + ESI (0.75% gross if <= 21,000) + PT
    CivilServant   : NPS (10% of basic+DA, no cap) + PT   (no EPF, no ESI)
    SelfEmployed   : PT only (no EPF, no ESI)
    """
    basic_da = gross_monthly * _BASIC_DA_FRACTION_OF_GROSS
    epf = esi = nps = 0.0

    if income_type_lower == _TYPE_EMPLOYEE:
        epf_wage = min(basic_da, _EPF_WAGE_CEILING_MONTHLY)
        epf = epf_wage * _EPF_EMPLOYEE_RATE
        if gross_monthly <= _ESI_WAGE_CEILING_MONTHLY:
            esi = gross_monthly * _ESI_EMPLOYEE_RATE
    elif income_type_lower == _TYPE_CIVIL_SERVANT:
        nps = basic_da * _NPS_EMPLOYEE_RATE  # NPS has no statutory wage ceiling

    pt = _professional_tax_monthly(gross_monthly, income_type_lower)

    return {
        "epf": round(epf, 2),
        "esi": round(esi, 2),
        "nps": round(nps, 2),
        "professional_tax": round(pt, 2),
        "total": round(epf + esi + nps + pt, 2),
    }


def _net_monthly_core(effective_gross_monthly: float, income_type_lower: str) -> float:
    """
    Core computation shared by compute_net_monthly and breakdown.
    Returns net monthly income (INR, 2 dp), clamped to [0, gross].
    """
    if effective_gross_monthly <= 0.0:
        return 0.0

    annual_gross   = effective_gross_monthly * _MONTHS
    taxable        = _taxable_annual(annual_gross, income_type_lower)
    tax_annual     = _income_tax_annual(taxable)
    tax_monthly    = tax_annual / _MONTHS
    social_monthly = _employee_social_monthly(effective_gross_monthly, income_type_lower)["total"]

    net = effective_gross_monthly - tax_monthly - social_monthly
    net = min(net, effective_gross_monthly)   # net never exceeds gross
    net = max(net, 0.0)
    return round(net, 2)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net (take-home) income for an Indian resident, FY 2025-26.

    Parameters
    ----------
    gross_monthly : Monthly gross income in INR (before any deductions).
    income_type   : 'EmployeeSalary' | 'CivilServant' | 'SelfEmployedIncome'
                    (case-insensitive).
    fraction      : Part-time factor, 0 < fraction <= 1 (1.0 = full-time).
                    Scales the effective gross before tax computation.

    Returns
    -------
    float — Monthly net income in INR (2 dp). 0.0 for zero/negative gross.
            Always 0 <= net <= gross.

    Raises
    ------
    ValueError — If income_type is unsupported, or fraction is not in (0, 1].
    """
    it = _normalise_type(income_type)
    if not (0.0 < fraction <= 1.0):
        raise ValueError(f"fraction must be in (0, 1], got {fraction}.")

    effective_gross = gross_monthly * fraction
    if effective_gross <= 0.0:
        return 0.0

    return _net_monthly_core(effective_gross, it)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer-side mandatory social contribution rate (decimal).

    EmployeeSalary     : 0.13  — EPF/EPS 12% + EDLI 0.5% + EPF admin 0.5%, on
                         basic+DA capped at INR 15,000/month. (ESI 3.25% of gross
                         applies *additionally* only when gross <= 21,000/month;
                         it is NOT folded in here because of its different base
                         and conditional applicability — handle separately if needed.)
    CivilServant       : 0.14  — Central Government NPS employer contribution on
                         basic+DA (no ceiling). Use 0.185 instead if modelling the
                         optional Unified Pension Scheme (effective 1 Apr 2025).
    SelfEmployedIncome : 0.0   — no employer.

    NOTE (flagged): a single scalar cannot fully capture India's employer cost,
    which mixes a capped basic+DA base (EPF/NPS) with a conditional gross base
    (ESI). The returned figure is the dominant EPF/NPS-side headline rate.

    Raises
    ------
    ValueError — If income_type is unsupported.
    """
    it = _normalise_type(income_type)
    if it == _TYPE_EMPLOYEE:
        return _EMPLOYER_RATE_EMPLOYEE
    if it == _TYPE_CIVIL_SERVANT:
        return _EMPLOYER_RATE_CIVIL_SERVANT
    return _EMPLOYER_RATE_SELF_EMPLOYED


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Detailed computation breakdown for a given monthly gross income.

    Provided for transparency, reporting, registry compatibility (the registry's
    get_tax_engine documents breakdown as part of the standard engine interface),
    and unit-testing individual steps. Defaults to EmployeeSalary.

    Returns a dict with keys:
        gross_monthly, income_type,
        basic_da_monthly, epf_monthly, esi_monthly, nps_monthly,
        professional_tax_monthly, social_monthly, social_annual,
        standard_deduction, taxable_annual,
        slab_tax_annual, rebate_87a, surcharge_annual, cess_annual,
        income_tax_annual, income_tax_monthly,
        net_monthly, effective_rate_pct
    """
    it = _normalise_type(income_type)

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "basic_da_monthly": 0.0, "epf_monthly": 0.0, "esi_monthly": 0.0,
            "nps_monthly": 0.0, "professional_tax_monthly": 0.0,
            "social_monthly": 0.0, "social_annual": 0.0,
            "standard_deduction": (
                _STANDARD_DEDUCTION_SALARIED
                if it in (_TYPE_EMPLOYEE, _TYPE_CIVIL_SERVANT) else 0.0
            ),
            "taxable_annual": 0.0, "slab_tax_annual": 0.0, "rebate_87a": 0.0,
            "surcharge_annual": 0.0, "cess_annual": 0.0,
            "income_tax_annual": 0.0, "income_tax_monthly": 0.0,
            "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    annual_gross = gross_monthly * _MONTHS
    social       = _employee_social_monthly(gross_monthly, it)
    taxable      = _taxable_annual(annual_gross, it)

    slab_tax         = _apply_income_tax_slabs(taxable)
    tax_after_rebate = _tax_after_87a(slab_tax, taxable)
    rebate           = slab_tax - tax_after_rebate
    surcharge        = _apply_surcharge(tax_after_rebate, taxable)
    cess             = (tax_after_rebate + surcharge) * _HEALTH_EDUCATION_CESS_RATE
    income_tax_ann   = tax_after_rebate + surcharge + cess

    net_monthly = _net_monthly_core(gross_monthly, it)
    eff_rate    = round((1.0 - net_monthly / gross_monthly) * 100, 2)

    return {
        "gross_monthly":            gross_monthly,
        "income_type":              income_type,
        "basic_da_monthly":         round(gross_monthly * _BASIC_DA_FRACTION_OF_GROSS, 2),
        "epf_monthly":              social["epf"],
        "esi_monthly":              social["esi"],
        "nps_monthly":              social["nps"],
        "professional_tax_monthly": social["professional_tax"],
        "social_monthly":           social["total"],
        "social_annual":            round(social["total"] * _MONTHS, 2),
        "standard_deduction": (
            _STANDARD_DEDUCTION_SALARIED
            if it in (_TYPE_EMPLOYEE, _TYPE_CIVIL_SERVANT) else 0.0
        ),
        "taxable_annual":           round(taxable, 2),
        "slab_tax_annual":          round(slab_tax, 2),
        "rebate_87a":               round(rebate, 2),
        "surcharge_annual":         round(surcharge, 2),
        "cess_annual":              round(cess, 2),
        "income_tax_annual":        round(income_tax_ann, 2),
        "income_tax_monthly":       round(income_tax_ann / _MONTHS, 2),
        "net_monthly":              net_monthly,
        "effective_rate_pct":       eff_rate,
    }