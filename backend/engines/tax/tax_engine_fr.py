"""
tax_engine_fr.py — French Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (salariés du secteur privé)
    CivilServant        — Public-sector employees (fonctionnaires de l'État)
    SelfEmployedIncome  — Self-employed artisans/commerçants (TNS, régime réel, SSI)

All figures reflect 2025 French tax parameters (revenus 2024 / IR 2025):

    IR brackets:              0 % / 11 % / 30 % / 41 % / 45 %
    Décote (single):          IR < EUR 1,965 → IR −= max(0, 889 − 45.25 %·IR)
    PASS (plafond annuel SS): EUR 47,100
    Employee secu ≤ PASS:     20.980 % total (18.131 % deductible)
    Employee secu > PASS:     19.790 % on excess (16.941 % deductible)
    Civil servant secu:       20.630 % flat (17.781 % deductible, no PASS ceiling)
    SE secu ≤ PASS:           32.720 % on gross (30.770 % deductible) — derived
    SE secu > PASS:           24.520 % on gross excess (22.330 % deductible) — derived
    Professional deduction:   10 %, min EUR 495, cap EUR 14,426 (employees/CS only)
    Personal allowance:       EUR 11,497 (built into IR bracket schedule)
    Net income floor:         35 % of gross (computational safeguard only — SMIC net
                              is ~77 % of SMIC gross, so this never triggers in practice)

Sources
-------
    IR brackets:        Art. 197 CGI; Loi de finances pour 2025; DGFiP barème IR 2025
    PASS 2025:          Arrêté du 19 décembre 2024, JORF n°0296 du 20 décembre 2024
    Employee secu:      URSSAF taux 2025 — régime général; AGIRC-ARRCO accord 2019
                        Components below PASS: vieillesse plafonné 6.90 %, vieillesse
                        déplafonné 0.40 %, ARRCO T1 3.15 %, CEG T1 0.86 %, CET 0.14 %,
                        CSG déductible 6.80 %×98.25 % = 6.681 %, CSG non-déductible
                        2.40 %×98.25 % = 2.358 %, CRDS 0.50 %×98.25 % = 0.491 %
                        Above PASS: vieillesse déplafonné 0.40 %, ARRCO T2 8.64 %,
                        CEG T2 1.08 %, CET 0.14 %, + same CSG/CRDS
    Civil servant secu: pension civile État 11.10 % (décret 2010-1749) + CSG/CRDS at
                        same rates as employees; no PASS ceiling on pension civile
    SE secu:            URSSAF/SSI taux 2025 artisans-commerçants régime réel; rates
                        expressed on net income and converted to gross-equivalent via
                        rate_gross = rate_net / (1 + rate_net).  Components ≤ PASS:
                        maladie-maternité 7.35 %, retraite base 17.75 %, retraite
                        complémentaire T1 7.00 %, invalidité-décès 1.30 %, allocations
                        familiales 5.25 % (flat, simplified above 1.4×SMIC), formation
                        0.29 %, CSG-CRDS 9.70 % → total 48.64 % net = 32.72 % gross.
                        Above PASS: retraite base 0.60 % uncapped, complémentaire T2
                        8.00 %, others unchanged → total 32.49 % net = 24.52 % gross.
                        Non-deductible portion (CSG non-ded 2.40 % + CRDS 0.50 % of
                        net income): 2.90 % net → converted to 1.95 % / 2.19 % gross.
    Professional ded:   Art. 83-3° CGI; BOI-RSA-BASE-20-50-20250101
    SE tax treatment:   Art. 154 bis CGI — TNS deduct mandatory secu contributions
                        (excluding non-deductible CSG/CRDS) from professional income;
                        no forfait 10 % deduction (régime réel only)

Changelog (Calibration release — FND-FR-1, 2026-06)
----------------------------------------------------
External calibration (VALIDATION_FINDINGS.md): engine matched the statutory
derivation to the cent at EUR 3,500+ but breached at EUR 1,800/mo (−EUR 40.50)
because the décote (Art. 197 I-4-a CGI) was not modelled.  Added _apply_decote
for the single-taxpayer case; affects roughly the EUR 1,400–2,800/mo band and
changes nothing above it.

Changelog (initial release — AJ 2025 / revenus 2024)
-----------------------------------------------------
Tax year: revenus 2024, imposition 2025 (barème indexé +1.8 % sur l'inflation).
Key constants:
    IR bracket 1 upper: EUR 29,315  (AJ 2024 was EUR 28,797)
    IR bracket 2 upper: EUR 83,823  (AJ 2024 was EUR 82,341)
    IR bracket 3 upper: EUR 180,294 (AJ 2024 was EUR 177,106)
    Personal allowance: EUR 11,497  (AJ 2024 was EUR 11,294)
    PASS 2025:          EUR 47,100  (2024 was EUR 46,368)
    Prof deduction cap: EUR 14,426  (2024 was EUR 14,171)
    Prof deduction min: EUR 495     (unchanged)

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction_of_time) -> float
    breakdown(gross_monthly, income_type)                              -> dict
    _apply_pit_brackets(net_taxable_annual)                           -> float  (internal)
"""

# ── 2025 French tax constants ─────────────────────────────────────────────────
# Social security ceiling (Plafond Annuel de la Sécurité Sociale)
_PASS_ANNUAL: float = 47_100.0        # Arrêté 19 déc. 2024 — JORF 20 déc. 2024

# Employee (régime général) contribution rates — URSSAF 2025 / AGIRC-ARRCO 2025
# Rates are expressed as a fraction of annual gross salary.
# Two tiers: below and above the PASS.  CSG/CRDS base = 98.25 % of gross.
_EMP_TOTAL_BELOW_PASS: float      = 0.20980   # total employee contributions ≤ PASS
_EMP_DEDUCTIBLE_BELOW_PASS: float = 0.18131   # deductible portion ≤ PASS (for PIT base)
_EMP_TOTAL_ABOVE_PASS: float      = 0.19790   # total on gross excess > PASS
_EMP_DEDUCTIBLE_ABOVE_PASS: float = 0.16941   # deductible portion on gross excess > PASS

# Civil servant (fonctionnaire État) contribution rates — décret 2010-1749 + URSSAF
# Pension civile 11.10 % applies to full salary (no PASS ceiling).
_CS_TOTAL_RATE: float      = 0.20630   # total flat rate on annual gross
_CS_DEDUCTIBLE_RATE: float = 0.17781   # deductible portion (pension civile + CSG ded.)

# Self-employed (artisan/commerçant, SSI régime réel) — URSSAF/SSI 2025
# Published rates are on net income; converted to gross-equivalent:
#   rate_on_gross = rate_on_net / (1 + rate_on_net)
# PASS threshold used as the gross ceiling (slight approximation vs. net PASS).
_SE_TOTAL_RATE_BELOW: float      = 0.32720   # 48.64% net → 32.72% gross (≤ PASS)
_SE_DEDUCTIBLE_RATE_BELOW: float = 0.30770   # 45.74% net → 30.77% gross (≤ PASS)
_SE_TOTAL_RATE_ABOVE: float      = 0.24520   # 32.49% net → 24.52% gross (> PASS)
_SE_DEDUCTIBLE_RATE_ABOVE: float = 0.22330   # 29.59% net → 22.33% gross (> PASS)

# Professional expense deduction — Art. 83-3° CGI
# Applies to employees and civil servants only (SE uses actual expenses, régime réel).
_PROF_DEDUCTION_RATE: float = 0.10       # 10 % of gross after deductible secu
_PROF_DEDUCTION_MIN: float  = 495.0      # EUR/year minimum (AJ 2025)
_PROF_DEDUCTION_CAP: float  = 14_426.0   # EUR/year cap (AJ 2025) — Art. 83-3° CGI

# Personal allowance — already embedded in bracket schedule (0 % band up to EUR 11,497)
_PERSONAL_ALLOWANCE: float    = 11_497.0   # DGFiP barème IR 2025 / Art. 197 CGI

# Décote (FND-FR-1) — Art. 197 I-4-a CGI; BOFiP BOI-IR-LIQ-20-20-30 (2025-04-14).
# Single taxpayer (1 part): when the barème IR is below EUR 1,965, it is
# reduced by (889 − 45.25 % × IR), floored at zero.  Zeroes the IR around
# EUR 1,800/mo gross and tapers to nothing by ~EUR 2,800/mo.
_DECOTE_THRESHOLD_SINGLE: float = 1_965.0
_DECOTE_BASE_SINGLE: float      = 889.0
_DECOTE_RATE: float             = 0.4525

_NET_INCOME_FLOOR_RATE: float = 0.35       # computational floor only
_MONTHS: int                  = 12

# PIT bracket boundaries (annual net taxable income AFTER personal allowance, EUR)
# IR 2025 (revenus 2024) — DGFiP / Art. 197 CGI / Loi de finances 2025
# net_taxable = gross_after_secu_deductible − prof_deduction − EUR 11,497
# Bracket edges: EUR 29,315 − 11,497 = 17,818 ; 83,823 − 11,497 = 72,326 ;
#               180,294 − 11,497 = 168,797
_PIT_BRACKETS: list[tuple[float, float]] = [
    (17_818.0,      0.11),
    (72_326.0,      0.30),
    (168_797.0,     0.41),
    (float("inf"),  0.45),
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
    Apply the 2025 French IR bracket schedule to annual net taxable income.

    The personal allowance of EUR 11,497 must already be deducted before calling
    this function.  Returns total annual income tax (EUR).  Municipal surcharges
    (taxes additionnelles) are not modelled.

    Bracket schedule (revenus 2024 / IR 2025 — Art. 197 CGI):
        0 %  on the first EUR 11,497 (personal allowance — pre-deducted)
        11 % on EUR 0        to EUR 17,818  (i.e. EUR 11,497 to EUR 29,315)
        30 % on EUR 17,818   to EUR 72,326  (i.e. EUR 29,315 to EUR 83,823)
        41 % on EUR 72,326   to EUR 168,797 (i.e. EUR 83,823 to EUR 180,294)
        45 % above EUR 168,797              (i.e. above EUR 180,294)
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


def _apply_decote(annual_ir: float) -> float:
    """
    Apply the décote (Art. 197 I-4-a CGI; BOFiP BOI-IR-LIQ-20-20-30) for a
    single taxpayer: if barème IR < EUR 1,965, IR is reduced by
    max(0, 889 − 45.25 % × IR), floored at zero.  Continuous at the threshold
    (the reduction reaches zero at IR = 889 / 0.4525 ≈ 1,964.6).
    """
    if annual_ir <= 0.0 or annual_ir >= _DECOTE_THRESHOLD_SINGLE:
        return annual_ir
    decote = max(0.0, _DECOTE_BASE_SINGLE - _DECOTE_RATE * annual_ir)
    return max(0.0, annual_ir - decote)


def _social_contributions_annual(
    annual_gross: float,
    income_type_lower: str,
) -> tuple[float, float]:
    """
    Compute annual social security contributions.

    Returns (total_annual, deductible_annual) as a tuple.

    total_annual      — amount withheld / paid (reduces take-home pay)
    deductible_annual — portion deductible for IR purposes (reduces taxable base)

    Non-deductible = total − deductible  (CSG non-déductible + CRDS, ~2.85 % gross).

    Employee / CivilServant:
        Employees use the two-tier régime général structure split at the PASS.
        Civil servants pay a flat rate (pension civile, no PASS ceiling).

    SelfEmployedIncome (artisan/commerçant, SSI régime réel):
        Rates published by SSI/URSSAF on net income; converted here to gross-equivalent
        rates via rate_gross = rate_net / (1 + rate_net).  The PASS threshold is used
        as the gross-income split point (approximate — French law uses a net-income PASS
        which corresponds to ~EUR 70,000 gross, but the PASS value of EUR 47,100 is used
        here for consistency with the employee structure).
    """
    if income_type_lower == "civilservant":
        total      = annual_gross * _CS_TOTAL_RATE
        deductible = annual_gross * _CS_DEDUCTIBLE_RATE
        return total, deductible

    if income_type_lower == "employeesalary":
        gross_below = min(annual_gross, _PASS_ANNUAL)
        gross_above = max(0.0, annual_gross - _PASS_ANNUAL)
        total = (
            gross_below * _EMP_TOTAL_BELOW_PASS
            + gross_above * _EMP_TOTAL_ABOVE_PASS
        )
        deductible = (
            gross_below * _EMP_DEDUCTIBLE_BELOW_PASS
            + gross_above * _EMP_DEDUCTIBLE_ABOVE_PASS
        )
        return total, deductible

    # SelfEmployedIncome — SSI/URSSAF artisan-commerçant régime réel
    gross_below = min(annual_gross, _PASS_ANNUAL)
    gross_above = max(0.0, annual_gross - _PASS_ANNUAL)
    total = (
        gross_below * _SE_TOTAL_RATE_BELOW
        + gross_above * _SE_TOTAL_RATE_ABOVE
    )
    deductible = (
        gross_below * _SE_DEDUCTIBLE_RATE_BELOW
        + gross_above * _SE_DEDUCTIBLE_RATE_ABOVE
    )
    return total, deductible


def _net_monthly_from_annual(
    annual_gross: float,
    gross_monthly: float,
    income_type_lower: str,
) -> float:
    """
    Core tax computation — shared by compute_net_monthly and breakdown.

    Returns net monthly income (EUR, rounded to 2 decimal places).
    Floor is applied: net ≥ 35 % of gross_monthly.

    Tax logic:
        1. Compute total and deductible social contributions.
        2. Professional deduction (10 %, min EUR 495, cap EUR 14,426) applies only
           to employees and civil servants (Art. 83-3° CGI).  SE uses régime réel
           (actual expenses deducted upstream; no forfait here).
        3. Apply personal allowance of EUR 11,497 to reach net taxable income.
        4. Apply progressive IR bracket schedule.
        5. Net annual = gross − total secu − annual PIT.
    """
    secu_total, secu_deductible = _social_contributions_annual(annual_gross, income_type_lower)
    after_social_ded = annual_gross - secu_deductible

    if income_type_lower in _SE_TYPES:
        prof_deduction = 0.0
    else:
        raw_ded        = after_social_ded * _PROF_DEDUCTION_RATE
        prof_deduction = min(max(raw_ded, _PROF_DEDUCTION_MIN), _PROF_DEDUCTION_CAP)

    net_taxable  = max(0.0, after_social_ded - prof_deduction - _PERSONAL_ALLOWANCE)
    annual_pit   = _apply_decote(_apply_pit_brackets(net_taxable))
    net_annual   = annual_gross - secu_total - annual_pit
    net_monthly_raw = round(net_annual / _MONTHS, 2)
    floor           = round(gross_monthly * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly_raw, floor)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float,
) -> float:
    """
    Compute monthly net income for a French resident in 2025.

    Parameters
    ----------
    gross_monthly   : Monthly gross income in EUR (before any deductions).
                      For SelfEmployedIncome this is declared professional income
                      before social contributions but after professional expenses.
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
            f"tax_engine_fr only handles EmployeeSalary, CivilServant, and "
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
    Defaults to EmployeeSalary for backward compatibility.

    Returns a dict with keys:
        gross_monthly           — input gross income (EUR/month)
        income_type             — income type used
        secu_monthly            — total social contributions (EUR/month)
        secu_annual             — total social contributions (EUR/year)
        secu_deductible_annual  — deductible portion of social contributions (EUR/year)
        annual_taxable          — gross after deductible secu (EUR/year)
        prof_deduction          — professional expense deduction (EUR/year; 0 for SE)
        personal_allowance      — tax-free allowance (EUR/year)
        net_taxable             — annual net taxable income after all deductions (EUR/year)
        annual_tax              — IR payable (EUR/year)
        monthly_tax             — IR payable (EUR/month)
        net_monthly             — final net income after all deductions (EUR/month)
        effective_rate_pct      — effective total deduction rate as a percentage
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_fr only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "secu_monthly": 0.0, "secu_annual": 0.0,
            "secu_deductible_annual": 0.0, "annual_taxable": 0.0,
            "prof_deduction": 0.0, "personal_allowance": _PERSONAL_ALLOWANCE,
            "net_taxable": 0.0, "annual_tax": 0.0,
            "monthly_tax": 0.0, "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    annual_gross            = gross_monthly * _MONTHS
    secu_total, secu_ded    = _social_contributions_annual(annual_gross, it)
    secu_monthly            = round(secu_total / _MONTHS, 2)
    after_social_ded        = annual_gross - secu_ded

    if it in _SE_TYPES:
        prof_deduction = 0.0
    else:
        raw_ded        = round(after_social_ded * _PROF_DEDUCTION_RATE, 2)
        prof_deduction = min(max(raw_ded, _PROF_DEDUCTION_MIN), _PROF_DEDUCTION_CAP)

    net_taxable  = max(0.0, after_social_ded - prof_deduction - _PERSONAL_ALLOWANCE)
    annual_tax   = _apply_decote(_apply_pit_brackets(net_taxable))
    monthly_tax  = round(annual_tax / _MONTHS, 2)
    net_monthly  = _net_monthly_from_annual(annual_gross, gross_monthly, it)
    eff_rate     = round((1.0 - net_monthly / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly":          gross_monthly,
        "income_type":            income_type,
        "secu_monthly":           secu_monthly,
        "secu_annual":            round(secu_total, 2),
        "secu_deductible_annual": round(secu_ded, 2),
        "annual_taxable":         round(after_social_ded, 2),
        "prof_deduction":         prof_deduction,
        "personal_allowance":     _PERSONAL_ALLOWANCE,
        "net_taxable":            round(net_taxable, 2),
        "annual_tax":             round(annual_tax, 2),
        "monthly_tax":            monthly_tax,
        "net_monthly":            net_monthly,
        "effective_rate_pct":     eff_rate,
    }