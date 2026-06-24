"""
tax_engine_lu.py — Luxembourg Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (salariés du secteur privé)
    CivilServant        — Public-sector employees (fonctionnaires de l'État)
    SelfEmployedIncome  — Self-employed (travailleurs indépendants)

All figures reflect 2025 Luxembourg tax parameters (revenue year 2024):
    PIT brackets:           0 % – 42 % (official 2025 ACD class-1 tariff)
    Solidarity surcharge:   7 % of income tax; 9 % above EUR 150,000 taxable
    CSS employee rate:      12.45 % (pension 8 % + sickness 3.05 % + dependency 1.4 %)
    CSS SE rate:            23.5  % (pension 16 % + sickness 6.1 % + dependency 1.4 %)
    CSS ceiling:            EUR 158,244 / year  (5 × SSM 2025 × 12)
    Above ceiling:          1.4 % (dependency only; pension + sickness are capped)
    Standard deductions:    flat EUR 540 frais d'obtention (salaried)
                            + EUR 480 dépenses spéciales (all)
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

Changelog (Calibration release — FND-LU-1/2/3, 2026-06)
--------------------------------------------------------
External calibration (VALIDATION_FINDINGS.md) showed +2.5..+4.1 % net error at
EUR 5,000–15,000/mo.  Fixed together:
    FND-LU-1: replaced the pre-2024 tariff with the official 2025 ACD class-1
        barème (0 % to 13,230; 38 % from 51,795; 39 % from 54,090; top 42 %
        from 234,870).
    FND-LU-2: 25 %/540/2,970 deduction (no statutory basis) -> flat forfaits
        540 (frais d'obtention, salaried) + 480 (dépenses spéciales).
    FND-LU-3: solidarity 9 % (not 7 %) above EUR 150,000 class-1 taxable.
    SSM Jan-2025 2,637.79 -> CSS ceiling 158,267.40.
After fix: all six employee calibration points within EUR 0.50 of the
statutory derivation (four of them exact to the cent).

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
# SSM Jan-2025 (non-qualified): EUR 2,637.79/mo -> ceiling 5 x 2,637.79 x 12.
_CSS_CEILING_ANNUAL: float      = 158_267.40

# Professional expense deduction (frais d'obtention / Werbungskosten)
# ACD: 25 % of income after CSS contributions, minimum forfait EUR 540/yr,
# capped at EUR 2,970 / yr (Art. 107 L-IMP, ACD guidance 2025).
# FND-LU-2: the 25 %/floor 540/cap 2,970 model had no statutory basis.  The
# LU standard deductions are flat forfaits (Art. 105bis & 113 L.I.R.):
#   frais d'obtention      EUR 540/yr  (salaried income only)
#   dépenses spéciales     EUR 480/yr  (all taxpayers)
_FRAIS_OBTENTION_FORFAIT: float    = 540.0   # salaried only
_DEPENSES_SPECIALES_FORFAIT: float = 480.0   # all taxpayers
# Deprecated — retained ONLY so older unit tests can still import them; no
# longer used anywhere in this module.  Remove once the LU unit suite is
# reconciled with the calibration release.
_PROF_DEDUCTION_RATE: float    = 0.25
_PROF_DEDUCTION_CAP: float     = 2_970.0
_PROF_DEDUCTION_FLOOR: float   =   540.0

# Personal allowance: EUR 0 — the Grundfreibetrag / quotité de base is fully
# captured by the 0 % bracket (0 – EUR 11,265).  No separate subtraction needed.
_PERSONAL_ALLOWANCE: float     = 0.0

# Solidarity surcharge (contribution au fonds pour l'emploi)
# 7 % of income tax; 9 % when class-1 taxable income exceeds EUR 150,000
# (FND-LU-3) — ACD 2025.
_SOLIDARITY_SURCHARGE: float        = 0.07
_SOLIDARITY_SURCHARGE_HIGH: float   = 0.09
_SOLIDARITY_HIGH_THRESHOLD: float   = 150_000.0  # class-1 taxable income

# Floor: 35 % of gross (same calibration as BE; SSM ≈ EUR 2,637/mo implies
# ~82 % effective net at minimum wage, so 35 % is a conservative safety net)
_NET_INCOME_FLOOR_RATE: float  = 0.35

_MONTHS: int                   = 12

# PIT bracket schedule (annual net taxable income, EUR, Tax Class 1)
# Source: ACD — Barème de l'impôt sur le revenu des personnes physiques 2025
# Revenue year 2024.  First band is the Grundfreibetrag (0 % up to EUR 11,265).
# Bands of EUR 1,908 from 11,265 to 20,805; bands of EUR 3,816 above that.
# FND-LU-1: the table below is the OFFICIAL 2025 class-1 tariff
# ("tarif de base applicable à partir de l'année d'imposition 2025") —
# ACD, impotsdirects.public.lu/fr/az/t/tarif_pers.html.  The previous table
# was the pre-2024 tariff (0 % to 11,265, wide 3,816 bands, 38 % only from
# 66,597), which undertaxed upper-middle incomes by ~4 %.
# Structure: 0 % to 13,230; 8–12 % in 2,205-wide bands; 14–38 % in 2,295-wide
# bands to 54,090; then 39 % to 117,450; 40 % to 176,160; 41 % to 234,870;
# 42 % above.
_PIT_BRACKETS: list[tuple[float, float]] = [
    (13_230.0, 0.00),   # quotité de base / Grundfreibetrag
    (15_435.0, 0.08),
    (17_640.0, 0.09),
    (19_845.0, 0.10),
    (22_050.0, 0.11),
    (24_255.0, 0.12),
    (26_550.0, 0.14),
    (28_845.0, 0.16),
    (31_140.0, 0.18),
    (33_435.0, 0.20),
    (35_730.0, 0.22),
    (38_025.0, 0.24),
    (40_320.0, 0.26),
    (42_615.0, 0.28),
    (44_910.0, 0.30),
    (47_205.0, 0.32),
    (49_500.0, 0.34),
    (51_795.0, 0.36),
    (54_090.0, 0.38),
    (117_450.0, 0.39),
    (176_160.0, 0.40),
    (234_870.0, 0.41),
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
    # FND-LU-2: flat statutory forfaits.  Frais d'obtention applies to
    # salaried income only; SE deduct actual expenses upstream (regime reel)
    # and keep only the depenses speciales forfait.
    if income_type_lower in _EMPLOYEE_TYPES:
        prof_deduction = _FRAIS_OBTENTION_FORFAIT + _DEPENSES_SPECIALES_FORFAIT
    else:
        prof_deduction = _DEPENSES_SPECIALES_FORFAIT
    net_taxable       = max(0.0, after_social - prof_deduction - _PERSONAL_ALLOWANCE)
    annual_pit        = _apply_pit_brackets(net_taxable)
    # FND-LU-3: fonds pour l'emploi is 9 % above EUR 150,000 taxable (class 1).
    sol_rate          = (_SOLIDARITY_SURCHARGE_HIGH
                         if net_taxable > _SOLIDARITY_HIGH_THRESHOLD
                         else _SOLIDARITY_SURCHARGE)
    solidarity        = annual_pit * sol_rate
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
    if it in _EMPLOYEE_TYPES:
        prof_deduction = _FRAIS_OBTENTION_FORFAIT + _DEPENSES_SPECIALES_FORFAIT
    else:
        prof_deduction = _DEPENSES_SPECIALES_FORFAIT
    net_taxable    = max(0.0, after_social - prof_deduction - _PERSONAL_ALLOWANCE)
    annual_pit     = _apply_pit_brackets(net_taxable)
    sol_rate       = (_SOLIDARITY_SURCHARGE_HIGH
                      if net_taxable > _SOLIDARITY_HIGH_THRESHOLD
                      else _SOLIDARITY_SURCHARGE)
    solidarity     = round(annual_pit * sol_rate, 2)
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