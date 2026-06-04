"""
tax_engine_au.py — Australian Personal Income Tax Engine (FY2024-25)

Computes monthly net (take-home) income from gross monthly income for three
income types used across the ICM codebase:

    EmployeeSalary      — Private-sector employees
    CivilServant        — Public-sector / Commonwealth employees
    SelfEmployedIncome  — Self-employed sole traders

Tax-year basis
--------------
Australia's income year runs 1 July – 30 June.  This engine implements
**FY2024-25** (1 July 2024 – 30 June 2025), i.e. the schedule in force as of
1 January 2025, reflecting the revised "Stage 3" cuts that took effect
1 July 2024 (Treasury Laws Amendment (Cost of Living Tax Cuts) Act 2024).
The resident bracket schedule and LITO are *identical* in FY2025-26; only the
Superannuation Guarantee rate, the SG maximum contribution base, and the
Medicare low-income thresholds change (see FY2025-26 notes inline).

IMPORTANT STRUCTURAL NOTE — net take-home is identical across all three types
-----------------------------------------------------------------------------
Unlike Belgium (where employees pay 13.07 % NSSO and the self-employed pay
20.5 %/14.16 %), **Australia has no employee-side social security contribution
and no self-employed social contribution.**  The only mandatory imposts on an
individual's income are (a) income tax at the resident marginal rates and
(b) the 2 % Medicare levy — both identical regardless of income type.

Consequently `compute_net_monthly` returns the SAME value for EmployeeSalary,
CivilServant and SelfEmployedIncome at a given gross.  The differences between
the three types live entirely on the EMPLOYER side (the Superannuation
Guarantee / public-sector super), which is paid *on top of* salary and does
NOT reduce take-home pay.  That employer-side difference is exposed via
`get_employer_social_contribution_rate`, not via the net calculation.

What is modelled
----------------
    Resident PIT brackets   16 % / 30 % / 37 % / 45 % (tax-free to $18,200)
    Medicare levy           2 % flat, with low-income shade-in
    Low Income Tax Offset   max $700, automatic, non-refundable
    Employer super (SG)      11.5 % (FY2024-25); 15.4 % for Commonwealth public
                            servants (PSSAP); 0 % for the self-employed

What is deliberately NOT modelled
---------------------------------
    Medicare Levy Surcharge — means-tested, depends on private hospital cover.
    Standard / professional-expense deduction — Australia has NONE; all
        work-related deductions must be itemised and substantiated (ITAA 1997
        Div 900), so with no personal data the correct default is zero.
    SAPTO, family/dependant Medicare thresholds, HELP/HECS repayments,
        Division 293 tax, and any means-tested or opt-in offsets.
    The proposed $1,000 instant work-deduction (draft ITAA97 s25-130) — NOT
        enacted as of mid-2026 and, if passed, applies only from FY2026-27.

Reference: Australian Taxation Office (ATO) — "Tax rates – Australian resident",
"Medicare levy reduction for low-income earners", "Low income tax offset",
"Super guarantee" (current as of 1 January 2025).

Public API (mandated ICM interface)
-----------------------------------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0)        -> float
    get_employer_social_contribution_rate(income_type)                   -> float

Supplementary (transparency / unit-testing, mirrors tax_engine_be.breakdown)
    breakdown(gross_monthly, income_type="EmployeeSalary")               -> dict
    _apply_tax_brackets(taxable_annual)                                  -> float  (internal)
"""

# Currency this engine computes in. The simulator reads this and applies
# EUR<->AUD conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "AUD"


# ── FY2024-25 Australian tax constants ────────────────────────────────────────
# Every figure cites its statutory / ATO source inline.  No magic numbers below.

_MONTHS: int = 12

# Resident personal income tax brackets — FY2024-25 (and FY2025-26, unchanged).
# Source: Income Tax Rates Act 1986, Sch 7, Pt I, as amended by the Treasury Laws
# Amendment (Cost of Living Tax Cuts) Act 2024; ATO "Tax rates – Australian
# resident" (rates 2024-25).  Tax-free threshold $18,200.
# Stored as (upper_bound_annual, marginal_rate); the final band is open-ended.
# The band-sum form reproduces the ATO base amounts exactly:
#   $45,000 -> $4,288 ; $135,000 -> $31,288 ; $190,000 -> $51,638.
_TAX_FREE_THRESHOLD: float = 18_200.0     # ATO: first $18,200 taxed at nil
_PIT_BRACKETS: list[tuple[float, float]] = [
    (18_200.0,        0.00),              # $0       – $18,200 : nil
    (45_000.0,        0.16),              # $18,201  – $45,000 : 16c per $1 over $18,200
    (135_000.0,       0.30),              # $45,001  – $135,000: 30c per $1 over $45,000
    (190_000.0,       0.37),              # $135,001 – $190,000: 37c per $1 over $135,000
    (float("inf"),    0.45),              # $190,001 +         : 45c per $1 over $190,000
]

# Medicare levy — Medicare Levy Act 1986, s6 (rate) and s7 (low-income reduction).
# Source: ATO "Medicare levy reduction for low-income earners" (2024-25, single,
# no SAPTO/dependants).
_MEDICARE_LEVY_RATE: float        = 0.02          # 2 % of taxable income (since 1 Jul 2014)
_MEDICARE_LOWER_THRESHOLD: float  = 27_222.0      # FY2024-25 single: no levy at/below this
_MEDICARE_SHADE_IN_RATE: float    = 0.10          # MLA 1986 s7(2): levy ≤ 10c per $1 over threshold
# Upper (full-levy) point is the lower threshold ÷ 0.8 = $34,027.50; full 2 % applies from $34,028.
# FY2025-26 note: single lower threshold rises to $28,011 (upper ≈ $35,014). Rate unchanged.  # TODO: verify $35,014 upper against the updated ATO page / gazetted amendment.

# Low Income Tax Offset (LITO) — ITAA 1997 s61-115; ATO "Low income tax offset"
# (2024-25, unchanged for 2025-26).  Non-refundable; reduces income tax only,
# never the Medicare levy; cannot create a refund.  LMITO was abolished after
# FY2021-22 and is intentionally absent.
_LITO_MAX: float                  = 700.0         # maximum offset
_LITO_FULL_UP_TO: float           = 37_500.0      # full $700 at/below this taxable income
_LITO_TAPER1_RATE: float          = 0.05          # 5c per $1 over $37,500 ...
_LITO_TAPER1_UP_TO: float         = 45_000.0      # ... up to $45,000 (offset there = $325)
_LITO_TAPER2_RATE: float          = 0.015         # 1.5c per $1 over $45,000 ...
_LITO_TAPER2_UP_TO: float         = 66_667.0      # ... reaching nil at $66,667
_LITO_AT_TAPER2_START: float      = 325.0         # offset value at $45,000 (700 - 0.05*7,500)

# Standard deduction: Australia has NONE.  All work-related deductions are
# itemised and substantiated (ITAA 1997 Div 900).  With no personal data the
# default is zero, so taxable income == gross assessable income.
_STANDARD_DEDUCTION: float        = 0.0           # ATO: there is no automatic/standard deduction

# Employer Superannuation Guarantee — Superannuation Guarantee (Administration)
# Act 1992, s19(2).  Paid by the employer ON TOP of salary; does NOT reduce the
# employee's take-home pay.  Source: ATO "Super guarantee" (Table 21).
_SG_RATE_EMPLOYEE: float          = 0.115         # FY2024-25: 11.5 % of ordinary time earnings
# FY2025-26 note: SG rises to 12.0 % from 1 July 2025 (final scheduled increase).
_SG_RATE_FY2025_26: float         = 0.12          # for reference / forward toggle

# Commonwealth public-sector default accumulation super (PSSAP): employer
# contributes 15.4 % of super salary.  Source: Dept of Finance "PSSAP".
# State/territory and legacy defined-benefit schemes (PSS/CSS) differ; 15.4 %
# is the standard Commonwealth accumulation rate.
_SG_RATE_CIVIL_SERVANT: float     = 0.154         # PSSAP employer rate, Commonwealth public servants

# Self-employed sole traders are NOT subject to compulsory SG for themselves.
# Source: ATO "Super for sole traders and partnerships".
_SG_RATE_SELF_EMPLOYED: float     = 0.0           # no compulsory employer super

# SG maximum contribution base — SGAA 1992 s15; ATO "Maximum contributions base".
# Quarterly cap on ordinary time earnings for which SG is compulsory.  Documented
# here for completeness; it caps the employer's super liability, not the headline
# rate, so it does not enter get_employer_social_contribution_rate().
_SG_MAX_CONTRIB_BASE_QUARTERLY: float = 65_070.0  # FY2024-25 ($21,690/month equiv.)
_SG_MAX_CONTRIB_BASE_FY2025_26: float = 62_500.0  # FY2025-26 (recalculated from $30k concessional cap)

# Supported income types (case-insensitive matching, spaces stripped).
_EMPLOYEE_TYPES: frozenset[str] = frozenset({
    "employeesalary",
    "civilservant",
})
_SE_TYPES: frozenset[str] = frozenset({
    "selfemployedincome",
})
_ALL_SUPPORTED: frozenset[str] = _EMPLOYEE_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _normalise_income_type(income_type: str) -> str:
    """Lower-case, strip whitespace; raise ValueError if unsupported."""
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_au only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    return it


def _apply_tax_brackets(taxable_annual: float) -> float:
    """
    Apply the FY2024-25 resident PIT bracket schedule to an annual taxable income.

    Returns the gross income tax (EUR-equivalent dollars/year) BEFORE the Medicare
    levy and BEFORE the Low Income Tax Offset.  Uses the marginal band-sum form,
    which reproduces the ATO base amounts ($4,288 / $31,288 / $51,638) exactly.
    """
    if taxable_annual <= 0.0:
        return 0.0

    tax  = 0.0
    prev = 0.0
    for upper, rate in _PIT_BRACKETS:
        if taxable_annual <= prev:
            break
        band  = min(taxable_annual, upper) - prev
        tax  += band * rate
        prev  = upper
    return tax


def _medicare_levy_annual(taxable_annual: float) -> float:
    """
    Annual Medicare levy for a single resident (no SAPTO / dependants).

    Nil at/below $27,222; shade-in at 10c per $1 over the threshold; full 2 %
    once the shade-in catches the flat rate (from $34,028).  Source: MLA 1986 s7.
    """
    if taxable_annual <= _MEDICARE_LOWER_THRESHOLD:
        return 0.0
    full_levy = taxable_annual * _MEDICARE_LEVY_RATE
    shade_in  = (taxable_annual - _MEDICARE_LOWER_THRESHOLD) * _MEDICARE_SHADE_IN_RATE
    return min(full_levy, shade_in)


def _lito_annual(taxable_annual: float) -> float:
    """
    Low Income Tax Offset for the year (ATO 2024-25 taper).

    $700 up to $37,500; less 5c per $1 to $45,000 (=$325); less 1.5c per $1 to
    $66,667 (=$0).  Returned as a positive offset amount to subtract from income
    tax (non-refundable; clamped to ≥ 0).
    """
    if taxable_annual <= _LITO_FULL_UP_TO:
        return _LITO_MAX
    if taxable_annual <= _LITO_TAPER1_UP_TO:
        return _LITO_MAX - _LITO_TAPER1_RATE * (taxable_annual - _LITO_FULL_UP_TO)
    if taxable_annual <= _LITO_TAPER2_UP_TO:
        return max(
            0.0,
            _LITO_AT_TAPER2_START - _LITO_TAPER2_RATE * (taxable_annual - _LITO_TAPER1_UP_TO),
        )
    return 0.0


def _income_tax_annual(taxable_annual: float) -> float:
    """
    Net income tax for the year: bracket tax less LITO, floored at 0.

    The Medicare levy is computed and added separately (LITO cannot reduce it).
    """
    bracket_tax = _apply_tax_brackets(taxable_annual)
    lito        = _lito_annual(taxable_annual)
    return max(0.0, bracket_tax - lito)


def _net_monthly_from_annual(annual_gross: float) -> float:
    """
    Core computation shared by compute_net_monthly and breakdown.

    Net is identical for all three income types (no employee/self-employed
    social contributions in Australia), so income_type is not a parameter here.
    Returns net monthly take-home (rounded to 2 dp).
    """
    taxable      = max(0.0, annual_gross - _STANDARD_DEDUCTION)
    income_tax   = _income_tax_annual(taxable)
    medicare     = _medicare_levy_annual(taxable)
    net_annual   = annual_gross - income_tax - medicare
    return round(net_annual / _MONTHS, 2)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net (take-home) income for an Australian resident, FY2024-25.

    Parameters
    ----------
    gross_monthly : Monthly gross income in dollars (before income tax / levy).
    income_type   : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                    (case-insensitive).  Note: the net result is identical across
                    all three — Australia has no employee- or self-employed-side
                    social contribution.  The type only affects the employer
                    superannuation rate (see get_employer_social_contribution_rate).
    fraction      : Part-time factor in (0, 1].  Scales the effective gross before
                    tax.  Defaults to 1.0 (full-time).

    Returns
    -------
    float — Monthly net income in dollars, rounded to 2 dp.  Always ≤ gross.
            Returns 0.0 for zero or negative effective gross.

    Raises
    ------
    ValueError — If income_type is unsupported, or fraction is outside (0, 1].
    """
    _normalise_income_type(income_type)  # validates type (raises if unsupported)

    if not (0.0 < fraction <= 1.0):
        raise ValueError(f"fraction must be in (0, 1] — got {fraction}.")

    effective_gross = gross_monthly * fraction
    if effective_gross <= 0.0:
        return 0.0

    return _net_monthly_from_annual(effective_gross * _MONTHS)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer social contribution (superannuation) rate as a decimal.

    Australia has no employer payroll-style social tax comparable to Belgium's
    NSSO; the mandatory employer contribution is the Superannuation Guarantee,
    paid on top of salary (it does not reduce employee take-home pay).

        EmployeeSalary      -> 0.115  (SG, FY2024-25; 0.12 from 1 Jul 2025)
        CivilServant        -> 0.154  (Commonwealth PSSAP employer rate)
        SelfEmployedIncome  -> 0.0    (no compulsory SG for sole traders)

    Note: the SG maximum contribution base ($65,070/quarter, FY2024-25) caps the
    employer's liability above that earnings level but does not change this rate.

    Raises
    ------
    ValueError — If income_type is unsupported.
    """
    it = _normalise_income_type(income_type)
    if it == "civilservant":
        return _SG_RATE_CIVIL_SERVANT
    if it == "selfemployedincome":
        return _SG_RATE_SELF_EMPLOYED
    return _SG_RATE_EMPLOYEE  # employeesalary


# ── Supplementary transparency helper (mirrors tax_engine_be.breakdown) ────────

def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Return a detailed computation breakdown for a given monthly gross income.

    Intended for transparency, reporting, and unit-testing individual steps.
    Defaults to EmployeeSalary for parity with the Belgian reference engine.

    Keys:
        gross_monthly            input gross income ($/month)
        income_type              income type used
        employer_super_rate      employer SG / PSSAP rate (decimal)
        employer_super_monthly   employer super paid on top ($/month, uncapped)
        annual_gross             gross income ($/year)
        taxable_annual           taxable income after (zero) standard deduction
        standard_deduction       always 0.0 in Australia
        bracket_tax_annual       PIT before LITO ($/year)
        lito_annual              Low Income Tax Offset applied ($/year)
        income_tax_annual        PIT after LITO, floored at 0 ($/year)
        medicare_levy_annual     Medicare levy ($/year)
        total_tax_annual         income tax + Medicare levy ($/year)
        monthly_tax              total tax ($/month)
        net_monthly              final net take-home ($/month)
        effective_rate_pct       total deductions as % of gross
    """
    it = _normalise_income_type(income_type)

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "employer_super_rate": get_employer_social_contribution_rate(income_type),
            "employer_super_monthly": 0.0,
            "annual_gross": 0.0, "taxable_annual": 0.0, "standard_deduction": _STANDARD_DEDUCTION,
            "bracket_tax_annual": 0.0, "lito_annual": 0.0, "income_tax_annual": 0.0,
            "medicare_levy_annual": 0.0, "total_tax_annual": 0.0,
            "monthly_tax": 0.0, "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    annual_gross   = gross_monthly * _MONTHS
    taxable        = max(0.0, annual_gross - _STANDARD_DEDUCTION)
    bracket_tax    = _apply_tax_brackets(taxable)
    lito           = _lito_annual(taxable)
    income_tax     = max(0.0, bracket_tax - lito)
    medicare       = _medicare_levy_annual(taxable)
    total_tax      = income_tax + medicare
    net_monthly    = _net_monthly_from_annual(annual_gross)
    super_rate     = get_employer_social_contribution_rate(income_type)
    eff_rate       = round((1.0 - net_monthly / gross_monthly) * 100, 2)

    return {
        "gross_monthly":          gross_monthly,
        "income_type":            income_type,
        "employer_super_rate":    super_rate,
        "employer_super_monthly": round(gross_monthly * super_rate, 2),
        "annual_gross":           round(annual_gross, 2),
        "taxable_annual":         round(taxable, 2),
        "standard_deduction":     _STANDARD_DEDUCTION,
        "bracket_tax_annual":     round(bracket_tax, 2),
        "lito_annual":            round(lito, 2),
        "income_tax_annual":      round(income_tax, 2),
        "medicare_levy_annual":   round(medicare, 2),
        "total_tax_annual":       round(total_tax, 2),
        "monthly_tax":            round(total_tax / _MONTHS, 2),
        "net_monthly":            net_monthly,
        "effective_rate_pct":     eff_rate,
    }