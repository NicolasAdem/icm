"""
tax_engine_be.py — Belgian Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (werknemers / salariés)
    CivilServant        — Public-sector employees (ambtenaren / fonctionnaires)
    SelfEmployedIncome  — Self-employed (zelfstandigen / indépendants)

All figures reflect 2025 Belgian tax parameters:
    PIT brackets:           25/40/45/50 % at 16,310 / 28,790 / 49,840 (income 2025)
    NSSO employee rate:     13.07 %  (EmployeeSalary, CivilServant)
    Self-employed social:   20.5 % up to EUR 73,367 annual; 14.16 % above
    Professional deduction: 30 %, capped at EUR 5,930 per year (income 2025)
    Belastingvrije som:     EUR 10,910/yr as a bottom-rate TAX CREDIT (2,727.50)
    Net income floor:       35 % of gross (avoids rounding artefacts at low incomes)

Reference: FOD Financiën — income year 2025 / AJ 2026; accountable.eu AJ-2026
bracket table; externally calibrated in tests/tax/test_tax_engine_validation.py.
Scope exclusions (documented): municipal surcharge (~7 % avg of PIT), werkbonus
+ fiscal werkbonus, special social contribution (BBSZ).

Changelog (Calibration release — FND-BE-1/2/3, 2026-06)
---------------------------------------------------------
External calibration (VALIDATION_FINDINGS.md) showed +4.0..+4.6 % net error at
EUR 3,500-15,000/mo.  Three root causes fixed together:
    FND-BE-1 (mechanism): belastingvrije som converted from base deduction to
        bottom-rate tax credit (post-AJ2017 law) — base deduction saved tax at
        the marginal rate, worth up to (50-25)% x 10,910 of undue net.
    FND-BE-2 (vintage): brackets 15,820/27,920/48,320 -> 16,310/28,790/49,840
        and allowance 10,160 -> 10,910 (income-2025 values).
    FND-BE-3: forfait cap 5,940 -> 5,930 (income 2025).
NOTE: this change alters every Belgian simulation -> golden fixtures
(output1.json/output2.json) must be regenerated via regenerate_golden.py.

Changelog (Pikachu release — bracket/allowance corrections)
------------------------------------------------------------
Previous version contained AJ 2024 values mislabelled as AJ 2025:
    PIT bracket 1 upper:  15,200 → 15,820  (+620 after annual indexation)
    PIT bracket 2 upper:  26,830 → 27,920  (+1,090)
    PIT bracket 3 upper:  46,440 → 48,320  (+1,880)
    Personal allowance:    9,270 → 10,160  (+890; belastingvrije som / quotité exemptée)
    SE social ceiling:    68,695 → 73,367  (+4,672; indexed primary-status ceiling)
    Professional deduction cap 5,940: already correct (AJ 2025) — unchanged.
Net effect: systematic underestimate of ~EUR 37/month net for a EUR 3,500/mo employee.

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction_of_time) -> float
    breakdown(gross_monthly)                                           -> dict
    _apply_pit_brackets(net_taxable_annual)                           -> float  (internal)
"""

# ── 2025 Belgian tax constants ────────────────────────────────────────────────
_NSSO_RATE_EMPLOYEE: float     = 0.1307          # Employee + civil servant personal NSSO
_NSSO_RATE_SE_LOW: float       = 0.2050          # Self-employed, income ≤ ceiling
_NSSO_RATE_SE_HIGH: float      = 0.1416          # Self-employed, income > ceiling
_SE_SOCIAL_CEILING_ANNUAL: float = 73_367.0      # Annual ceiling for SE social contributions (AJ 2025 indexed)
_PROF_DEDUCTION_RATE: float    = 0.30            # Professional expense deduction rate
_PROF_DEDUCTION_CAP: float     = 5_930.0         # Annual cap — income year 2025 (FND-BE-3; 5,940 matched no year)
_PERSONAL_ALLOWANCE: float     = 10_910.0        # Belastingvrije som, income year 2025 — applied as a TAX CREDIT
                                                 # at the bottom bracket rate(s), NOT deducted from the taxable
                                                 # base (rule since AJ 2017 — FND-BE-1).  Credit here:
                                                 # 25 % x 10,910 = EUR 2,727.50/yr, computed generally as
                                                 # _apply_pit_brackets(_PERSONAL_ALLOWANCE).
_NET_INCOME_FLOOR_RATE: float  = 0.35            # Minimum net as fraction of gross
_MONTHS: int                   = 12

# PIT bracket boundaries (annual net taxable income, EUR)
# AJ 2025 (income year 2024) — SPF Finances / FOD Financiën
# AJ 2024 values were: 15,200 / 26,830 / 46,440 (corrected in Pikachu release)
# Income year 2025 / AJ 2026 (FND-BE-2; the previous 15,820/27,920/48,320 were
# income-2024 values mislabelled 2025).  Source: accountable.eu AJ-2026 table
# (worked example 50,000 -> 18,620 gross tax), cross-checked billy.tech.
_PIT_BRACKETS: list[tuple[float, float]] = [
    (16_310.0, 0.25),
    (28_790.0, 0.40),
    (49_840.0, 0.45),
    (float("inf"), 0.50),
]

# Supported income types (case-insensitive matching)
_EMPLOYEE_TYPES: frozenset[str] = frozenset({
    "employeesalary",
    "civilservant",
})
_SE_TYPES: frozenset[str] = frozenset({
    "selfemployedincome",
})
_ALL_SUPPORTED: frozenset[str] = _EMPLOYEE_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _apply_pit_brackets(net_taxable_annual: float) -> float:
    """
    Apply the 2025 Belgian PIT bracket schedule to an annual net taxable income.

    Returns the total annual income tax (EUR).  Does not include municipal tax
    surcharges (additionnelle communale / opcentiemen), which vary by municipality
    and are not modelled here.
    """
    if net_taxable_annual <= 0.0:
        return 0.0

    tax  = 0.0
    prev = 0.0
    for upper, rate in _PIT_BRACKETS:
        if net_taxable_annual <= prev:
            break
        band  = min(net_taxable_annual, upper) - prev
        tax  += band * rate
        prev  = upper
    return tax


def _social_contributions_annual(annual_gross: float, income_type_lower: str) -> float:
    """
    Compute annual social security / NSSO contributions.

    EmployeeSalary / CivilServant: flat 13.07 % of annual gross.
    SelfEmployedIncome:            20.5 % up to EUR 73,367 annual; 14.16 % above.
    """
    if income_type_lower in _EMPLOYEE_TYPES:
        return annual_gross * _NSSO_RATE_EMPLOYEE

    # Self-employed two-tier structure
    if annual_gross <= _SE_SOCIAL_CEILING_ANNUAL:
        return annual_gross * _NSSO_RATE_SE_LOW
    return (
        _SE_SOCIAL_CEILING_ANNUAL * _NSSO_RATE_SE_LOW
        + (annual_gross - _SE_SOCIAL_CEILING_ANNUAL) * _NSSO_RATE_SE_HIGH
    )


def _net_monthly_from_annual(
    annual_gross: float,
    gross_monthly: float,
    income_type_lower: str,
) -> float:
    """
    Core tax computation — shared by compute_net_monthly and breakdown.

    Returns net monthly income (EUR, rounded to 2 decimal places).
    Floor is applied: net ≥ 35 % of gross_monthly.
    """
    social_annual     = _social_contributions_annual(annual_gross, income_type_lower)
    after_social      = annual_gross - social_annual
    prof_deduction    = min(after_social * _PROF_DEDUCTION_RATE, _PROF_DEDUCTION_CAP)
    # FND-BE-1: the belastingvrije som is NOT deducted from the taxable base.
    # Since AJ 2017 it is a tax reduction computed at the bottom of the scale:
    # gross PIT on the full taxable base, minus the tax the brackets would
    # charge on the allowance itself (flat 25 % while the allowance sits
    # entirely inside bracket 1).  Deducting it from the base instead saves
    # tax at the MARGINAL rate and understates PIT by up to (50-25)% x 10,910.
    net_taxable       = max(0.0, after_social - prof_deduction)
    allowance_credit  = _apply_pit_brackets(_PERSONAL_ALLOWANCE)
    annual_pit        = max(0.0, _apply_pit_brackets(net_taxable) - allowance_credit)
    net_annual        = annual_gross - social_annual - annual_pit
    net_monthly_raw   = round(net_annual / _MONTHS, 2)
    floor             = round(gross_monthly * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly_raw, floor)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float,
) -> float:
    """
    Compute monthly net income for a Belgian resident in 2025.

    Parameters
    ----------
    gross_monthly   : Monthly gross income in EUR (before any deductions).
    income_type     : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                      (case-insensitive).
    fraction_of_time: Part-time factor (1.0 = full-time).  Scales the effective
                      gross before tax computation.

    Returns
    -------
    float — Monthly net income in EUR, rounded to 2 decimal places.
            Always ≥ 35 % of gross_monthly (floor clamping).
            Returns 0.0 for zero or negative gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_be only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    effective_gross = gross_monthly * fraction_of_time
    if effective_gross <= 0.0:
        return 0.0

    return _net_monthly_from_annual(
        annual_gross=effective_gross * _MONTHS,
        gross_monthly=effective_gross,
        income_type_lower=it,
    )


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Return a detailed tax computation breakdown for a given monthly gross income.

    Intended for transparency, reporting, and unit-testing individual steps.
    Defaults to EmployeeSalary for backward compatibility with existing callers.

    Returns a dict with keys:
        gross_monthly       — input gross income (EUR/month)
        income_type         — income type used
        nsso_monthly        — social contributions (EUR/month)
        nsso_annual         — social contributions (EUR/year)
        annual_taxable      — gross after social contributions (EUR/year)
        prof_deduction      — professional expense deduction (EUR/year)
        personal_allowance  — tax-free allowance (EUR/year)
        net_taxable         — annual net taxable income after all deductions (EUR/year)
        annual_tax          — PIT payable (EUR/year)
        monthly_tax         — PIT payable (EUR/month)
        net_monthly         — final net income after all deductions (EUR/month)
        effective_rate_pct  — effective total deduction rate as a percentage
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_be only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "nsso_monthly": 0.0, "nsso_annual": 0.0,
            "annual_taxable": 0.0, "prof_deduction": 0.0,
            "personal_allowance": _PERSONAL_ALLOWANCE, "net_taxable": 0.0,
            "annual_tax": 0.0, "monthly_tax": 0.0,
            "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    annual_gross   = gross_monthly * _MONTHS
    social_annual  = _social_contributions_annual(annual_gross, it)
    nsso_monthly   = round(social_annual / _MONTHS, 2)
    after_social   = annual_gross - social_annual
    prof_deduction = min(round(after_social * _PROF_DEDUCTION_RATE, 2), _PROF_DEDUCTION_CAP)
    net_taxable    = max(0.0, after_social - prof_deduction)  # allowance is a credit, not a base deduction
    allowance_credit = _apply_pit_brackets(_PERSONAL_ALLOWANCE)
    annual_tax     = max(0.0, _apply_pit_brackets(net_taxable) - allowance_credit)
    monthly_tax    = round(annual_tax / _MONTHS, 2)
    net_monthly    = _net_monthly_from_annual(annual_gross, gross_monthly, it)
    eff_rate       = round((1.0 - net_monthly / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly":      gross_monthly,
        "income_type":        income_type,
        "nsso_monthly":       nsso_monthly,
        "nsso_annual":        round(social_annual, 2),
        "annual_taxable":     round(after_social, 2),
        "prof_deduction":     prof_deduction,
        "personal_allowance": _PERSONAL_ALLOWANCE,
        "allowance_tax_credit": round(allowance_credit, 2),
        "net_taxable":        round(net_taxable, 2),
        "annual_tax":         round(annual_tax, 2),
        "monthly_tax":        monthly_tax,
        "net_monthly":        net_monthly,
        "effective_rate_pct": eff_rate,
    }