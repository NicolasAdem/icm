"""
tax_engine_lu.py — Luxembourg Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (salariés du secteur privé)
    CivilServant        — Public-sector employees (fonctionnaires de l'État)
    SelfEmployedIncome  — Self-employed (travailleurs indépendants)

All figures reflect 2025 Luxembourg tax parameters (revenue year 2024):
    PIT brackets:           0 % – 42 % (23-band progressive schedule, Tax Class 1)
    Solidarity surcharge:   7 % of income tax (impôt de solidarité)
    CSS employee rate:      12.45 % (pension 8 % + sickness 3.05 % + dependency 1.4 %)
    CSS SE rate:            23.5  % (pension 16 % + sickness 6.1 % + dependency 1.4 %)
    CSS ceiling:            EUR 158,244 / year  (5 × SSM 2025 × 12)
    Above ceiling:          1.4 % (dependency only; pension + sickness are capped)
    Professional deduction: 25 %, floor EUR 540, cap EUR 2,970 per year
    Personal allowance:     EUR 0  (Grundfreibetrag / quotité de base is the 0 % bracket)
    Net income floor:       35 % of gross (avoids rounding artefacts at low incomes)

References:
    ACD — Administration des contributions directes, Barème de l'impôt 2025
          https://impotsdirects.public.lu/fr/baremes.html
    CCSS — Centre commun de la sécurité sociale, taux de cotisations 2025
           https://www.ccss.lu
    STATEC, SSM indexé octobre 2024 — EUR 2,637.40 / month (non-qualified)

Scope limitations:
    • Tax Class 1 (single taxpayer) only.  Classes 1a and 2 require
      a separate quotient-familial calculation not modelled here.
    • Solidarity surcharge IS included (7 % of base PIT, uniform rate).
    • Communal surcharges are not applicable to Luxembourg individuals
      in the same way as Belgian opcentiemen; no separate adjustment needed.
    • Credit d'impôt salarié (CIS) and other personal credits are excluded;
      including them would lower effective tax by up to EUR 78/month for
      low-to-middle earners and requires income-specific phase-out logic.

Changelog (initial release — 2025 ACD parameters)
--------------------------------------------------
First production release for the ICM international expansion (LU module).
All constants sourced from ACD and CCSS publications for assessment year
2025 (income year 2024):
    PIT brackets:       23-band schedule, 0 %–42 %, Tax Class 1
    Solidarity:         7 % flat surcharge on income tax
    CSS employee:       12.45 % (8 % CNAP + 3.05 % CNS + 1.4 % dep.)
    CSS SE:             23.5  % (16 % CNAP + 6.1 % CNS + 1.4 % dep.)
    CSS ceiling:        EUR 158,244 / yr  (5 × EUR 2,637.40/mo × 12)
    Prof. deduction:    25 %, floor EUR 540, cap EUR 2,970
    SSM 2025 (non-qualified): EUR 2,637.40 / month (October 2024 index)

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction_of_time) -> float
    breakdown(gross_monthly, income_type)                              -> dict
    _apply_pit_brackets(net_taxable_annual)                            -> float  (internal)
"""

# ── 2025 Luxembourg tax constants ─────────────────────────────────────────────

# CSS (cotisations de sécurité sociale) — CCSS 2025
# Employee / civil servant rates (Tax Class 1):
#   Pension insurance  (CNAP): 8.00 %
#   Sickness insurance (CNS):  3.05 %
#   Dependency insurance:      1.40 %   ← no ceiling; always applied to full income
#   Total:                    12.45 %
_CSS_RATE_EMPLOYEE: float      = 0.1245   # CCSS — combined employee CSS rate

# Self-employed rates (CNAP + CNS, both employee + employer portions):
#   Pension  (CNAP): 16.00 % (8 % + 8 % employer equiv.)
#   Sickness (CNS):   6.10 % (3.05 % × 2)
#   Dependency:       1.40 %
#   Total:           23.50 %
_CSS_RATE_SE: float             = 0.2350   # CCSS — combined SE CSS rate

# Capped portions (pension + sickness only; dependency continues above ceiling)
_CSS_CAPPED_RATE_EMPLOYEE: float = 0.1105  # 8.00 % + 3.05 %
_CSS_CAPPED_RATE_SE: float       = 0.2210  # 16.00 % + 6.10 %
_CSS_DEPENDENCY_RATE: float      = 0.0140  # 1.40 %, no upper ceiling

# Annual CSS ceiling = 5 × SSM × 12
# SSM 2025 (non-qualified, October 2024 STATEC index): EUR 2,637.40 / month
# Ceiling: 5 × 2,637.40 × 12 = EUR 158,244.00 — CCSS 2025
_CSS_CEILING_ANNUAL: float      = 158_244.0

# Professional expense deduction (frais d'obtention / Werbungskosten)
# ACD: 25 % of income after CSS contributions, minimum forfait EUR 540/yr,
# capped at EUR 2,970 / yr (Art. 107 L-IMP, ACD guidance 2025).
_PROF_DEDUCTION_RATE: float    = 0.25
_PROF_DEDUCTION_CAP: float     = 2_970.0   # Annual cap — ACD 2025
_PROF_DEDUCTION_FLOOR: float   =   540.0   # Annual minimum forfait — ACD 2025

# Personal allowance: EUR 0 — the Grundfreibetrag / quotité de base is fully
# captured by the 0 % bracket (0 – EUR 11,265).  No separate subtraction needed.
_PERSONAL_ALLOWANCE: float     = 0.0

# Solidarity surcharge (impôt de solidarité / Solidaritätszuschlag)
# Flat 7 % on income tax for Tax Class 1 — ACD 2025
_SOLIDARITY_SURCHARGE: float   = 0.07

# Floor: 35 % of gross (same calibration as BE; SSM ≈ EUR 2,637/mo implies
# ~82 % effective net at minimum wage, so 35 % is a conservative safety net)
_NET_INCOME_FLOOR_RATE: float  = 0.35

_MONTHS: int                   = 12

# PIT bracket schedule (annual net taxable income, EUR, Tax Class 1)
# Source: ACD — Barème de l'impôt sur le revenu des personnes physiques 2025
# Revenue year 2024.  First band is the Grundfreibetrag (0 % up to EUR 11,265).
# Bands of EUR 1,908 from 11,265 to 20,805; bands of EUR 3,816 above that.
_PIT_BRACKETS: list[tuple[float, float]] = [
    (11_265.0, 0.00),   # Grundfreibetrag / quotité de base
    (13_173.0, 0.08),
    (15_081.0, 0.09),
    (16_989.0, 0.10),
    (18_897.0, 0.11),
    (20_805.0, 0.12),
    (24_621.0, 0.14),
    (28_437.0, 0.16),
    (32_253.0, 0.18),
    (36_069.0, 0.20),
    (39_885.0, 0.22),
    (43_701.0, 0.24),
    (47_517.0, 0.26),
    (51_333.0, 0.28),
    (55_149.0, 0.30),
    (58_965.0, 0.32),
    (62_781.0, 0.34),
    (66_597.0, 0.36),
    (110_403.0, 0.38),
    (165_600.0, 0.39),
    (220_785.0, 0.40),
    (275_970.0, 0.41),
    (float("inf"), 0.42),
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
    Apply the 2025 Luxembourg PIT bracket schedule (Tax Class 1) to an annual
    net taxable income.

    Returns the base annual income tax in EUR before solidarity surcharge.
    The 7 % solidarity surcharge (impôt de solidarité) is applied separately
    by _net_monthly_from_annual(); it is NOT included in this return value.

    Municipal / communal surcharges do not apply to Luxembourg personal income
    tax in the way they do in Belgium; no further adjustment is needed.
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
    Compute annual CSS (cotisations de sécurité sociale) — CCSS 2025.

    EmployeeSalary / CivilServant:
        12.45 % on income ≤ EUR 158,244 ceiling (pension + sickness + dependency).
        Above ceiling: 1.4 % dependency-only on full income; pension + sickness
        contributions stop at the ceiling.

    SelfEmployedIncome:
        23.5 % on income ≤ EUR 158,244 ceiling (employer + employee equivalents).
        Above ceiling: 1.4 % dependency-only on full income.
    """
    if income_type_lower in _EMPLOYEE_TYPES:
        if annual_gross <= _CSS_CEILING_ANNUAL:
            return annual_gross * _CSS_RATE_EMPLOYEE
        return (
            _CSS_CEILING_ANNUAL * _CSS_CAPPED_RATE_EMPLOYEE
            + annual_gross * _CSS_DEPENDENCY_RATE
        )

    # Self-employed two-tier structure
    if annual_gross <= _CSS_CEILING_ANNUAL:
        return annual_gross * _CSS_RATE_SE
    return (
        _CSS_CEILING_ANNUAL * _CSS_CAPPED_RATE_SE
        + annual_gross * _CSS_DEPENDENCY_RATE
    )


def _net_monthly_from_annual(
    annual_gross: float,
    gross_monthly: float,
    income_type_lower: str,
) -> float:
    """
    Core tax computation — shared by compute_net_monthly and breakdown.

    Deduction pipeline:
        1. CSS contributions (CCSS two-tier schedule)
        2. Professional expense deduction  (25 %, floor 540, cap 2,970 / yr)
        3. PIT brackets (base tax, before solidarity)
        4. Solidarity surcharge (7 % of base PIT)

    Returns net monthly income (EUR, rounded to 2 decimal places).
    Floor is applied: net ≥ 35 % of gross_monthly.
    """
    social_annual     = _social_contributions_annual(annual_gross, income_type_lower)
    after_social      = annual_gross - social_annual
    raw_deduction     = after_social * _PROF_DEDUCTION_RATE
    prof_deduction    = max(_PROF_DEDUCTION_FLOOR, min(raw_deduction, _PROF_DEDUCTION_CAP))
    net_taxable       = max(0.0, after_social - prof_deduction - _PERSONAL_ALLOWANCE)
    annual_pit        = _apply_pit_brackets(net_taxable)
    solidarity        = annual_pit * _SOLIDARITY_SURCHARGE
    net_annual        = annual_gross - social_annual - annual_pit - solidarity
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
    Compute monthly net income for a Luxembourg resident in 2025 (Tax Class 1).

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

    Notes
    -----
    Result is for Tax Class 1 (single taxpayer, no dependants).
    The crédit d'impôt salarié (CIS) and other personal credits are not
    modelled; actual take-home may be EUR 30–80 / month higher for lower
    earners who qualify for the CIS.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_lu only handles EmployeeSalary, CivilServant, and "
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
        css_monthly         — CSS social contributions (EUR/month)
        css_annual          — CSS social contributions (EUR/year)
        annual_taxable      — gross after CSS contributions (EUR/year)
        prof_deduction      — professional expense deduction (EUR/year)
        personal_allowance  — tax-free allowance (EUR/year; always 0, see 0 % bracket)
        net_taxable         — annual net taxable income after all deductions (EUR/year)
        annual_pit          — base PIT before solidarity surcharge (EUR/year)
        solidarity_annual   — solidarity surcharge = 7 % × annual_pit (EUR/year)
        annual_tax          — total income tax incl. solidarity (EUR/year)
        monthly_tax         — total income tax incl. solidarity (EUR/month)
        net_monthly         — final net income after all deductions (EUR/month)
        effective_rate_pct  — effective total deduction rate as a percentage
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_lu only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "css_monthly": 0.0, "css_annual": 0.0,
            "annual_taxable": 0.0, "prof_deduction": 0.0,
            "personal_allowance": _PERSONAL_ALLOWANCE, "net_taxable": 0.0,
            "annual_pit": 0.0, "solidarity_annual": 0.0,
            "annual_tax": 0.0, "monthly_tax": 0.0,
            "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    annual_gross   = gross_monthly * _MONTHS
    social_annual  = _social_contributions_annual(annual_gross, it)
    css_monthly    = round(social_annual / _MONTHS, 2)
    after_social   = annual_gross - social_annual
    raw_deduction  = round(after_social * _PROF_DEDUCTION_RATE, 2)
    prof_deduction = max(_PROF_DEDUCTION_FLOOR, min(raw_deduction, _PROF_DEDUCTION_CAP))
    net_taxable    = max(0.0, after_social - prof_deduction - _PERSONAL_ALLOWANCE)
    annual_pit     = _apply_pit_brackets(net_taxable)
    solidarity     = round(annual_pit * _SOLIDARITY_SURCHARGE, 2)
    annual_tax     = round(annual_pit + solidarity, 2)
    monthly_tax    = round(annual_tax / _MONTHS, 2)
    net_monthly    = _net_monthly_from_annual(annual_gross, gross_monthly, it)
    eff_rate       = round((1.0 - net_monthly / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly":      gross_monthly,
        "income_type":        income_type,
        "css_monthly":        css_monthly,
        "css_annual":         round(social_annual, 2),
        "annual_taxable":     round(after_social, 2),
        "prof_deduction":     prof_deduction,
        "personal_allowance": _PERSONAL_ALLOWANCE,
        "net_taxable":        round(net_taxable, 2),
        "annual_pit":         round(annual_pit, 2),
        "solidarity_annual":  solidarity,
        "annual_tax":         annual_tax,
        "monthly_tax":        monthly_tax,
        "net_monthly":        net_monthly,
        "effective_rate_pct": eff_rate,
    }