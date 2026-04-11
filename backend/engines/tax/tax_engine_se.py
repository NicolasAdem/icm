"""
tax_engine_se.py — Swedish Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (anställda i privat sektor)
    CivilServant        — Public-sector employees (statsanställda / kommunanställda)
    SelfEmployedIncome  — Self-employed sole traders (enskild näringsverksamhet)

All figures reflect inkomstår 2025 (taxeringsår 2026) Swedish tax parameters:

    Kommunalskatt (avg):  32.41 %        (SCB weighted national average, 2025)
    Statlig inkomstskatt: 20 %           (above 625,800 SEK / ~EUR 4,841/mo)
    Allmän pensionsavgift (employee): 7 % up to 650,442 SEK (8.07 × IBB)
    Egenavgifter (SE):    28.97 %        (7-day karenstid; on 75 % of gross)
    Jobbskatteavdrag:     4-segment formula, no phase-out from 2025
    Grundavdrag:          5-segment sliding scale (24,900–45,300–17,300 SEK)
    Arbetsgivaravgifter:  31.42 %        (standard rate, all employer categories)
    SEK/EUR rate:         11.07          (ECB annual average 2025)
    Net income floor:     35 % of gross  (guards against rounding artefacts)

All monetary thresholds stored in SEK; all public API inputs/outputs in EUR.

Key 2025 changes vs 2024
-------------------------
    Jobbskatteavdrag (JSA) high-income phase-out abolished from 1 Jan 2025 by
    SFS 2024:1131 (Budget proposition 2024/25:1, Prop 2024/25:1, ch. 4.1).
    Prisbasbelopp (PBB) raised 57,300 → 58,800 SEK (SFS 2024:663).
    Inkomstbasbelopp (IBB) raised 76,200 → 80,600 SEK (SFS 2024:987).
    Skiktgräns raised from 598,500 → 625,800 SEK (SFS 2024:1009).

Employer and employee social contribution notes
-----------------------------------------------
    CivilServant (public sector): statutory arbetsgivaravgifter are identical
    to private sector at 31.42 % — confirmed by SKR (skr.se).  Occupational
    pension scheme differences (PA 16 vs ITP vs AKAP-KR) are collective-
    agreement costs, not statutory contributions; they are not modelled here.
    EmployeeSalary and CivilServant income tax computation is identical.

References
----------
    PBB 2025:        SFS 2024:663 (Förordning om prisbasbelopp 2025), 2024-09-17
    IBB 2025:        SFS 2024:987 (Förordning om inkomstbasbelopp 2025), 2024-11-xx
    Skiktgräns 2025: SFS 2024:1009 (Förordning om skiktgräns 2025), 2024-11-14
    JSA abolition:   SFS 2024:1131, IL (1999:1229) 67 kap. 7 §
    Grundavdrag:     IL (1999:1229) 63 kap. 3 §
    Kommunalskatt:   SCB Statistiknyhet "Kommunalskatterna 2025", 2024-12-16
    Arbetsgivaravgifter: SAL (2000:980) 2 kap.; Skatteverket rättslig vägledning 2025.1
    Egenavgifter:    SAL (2000:980) 3 kap.; Skatteverket skatteverket.se/egenavgifter
    Allmän pensionsavgift: APL (1994:1744) §§ 1, 4; IL 67 kap. 4 §
    Skattereduktion: IL (1999:1229) 67 kap. 2, 4, 7, 9d §§
    SEK/EUR rate:    ECB annual average reference rate 2025 (Bundesbank publication)
    Skatteverket:    skatteverket.se/privat/skatter/beloppochprocent/2025 (2025-01-16)

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction_of_time) -> float
    get_employer_social_contribution_rate(income_type)                 -> float
    breakdown(gross_monthly, income_type)                              -> dict
    _grundavdrag_sek(ffi_annual_sek)                                   -> float  (internal)
    _jobbskatteavdrag_sek(ai_annual_sek, ga_sek)                       -> float  (internal)
    _apply_kommunalskatt(beskattningsbar_annual_sek)                   -> float  (internal)
    _apply_statlig_skatt(beskattningsbar_annual_sek)                   -> float  (internal)
"""

from __future__ import annotations
import math

# ── 2025 Swedish tax constants ────────────────────────────────────────────────

# Base amounts — both set annually by government ordinance
_PBB: float = 58_800.0
# Prisbasbelopp 2025 — SFS 2024:663; SCB KPI-bastal × jämförelsetal = 36,396 × 1.6157

_IBB: float = 80_600.0
# Inkomstbasbelopp 2025 — SFS 2024:987; inkomstindex 220.23

_MONTHS: int = 12

# ── ARCHITECTURE NOTE — do NOT add ENGINE_CURRENCY to this module ────────────
# This engine accepts EUR inputs and returns EUR outputs.  All SEK ↔ EUR
# conversion happens internally (see _SEK_PER_EUR below).
#
# Contrast with tax_engine_dk.py, which declares ENGINE_CURRENCY = "DKK",
# signalling simulator_finances_of_person.py to perform EUR ↔ DKK conversion
# externally before and after calling the engine.
#
# The two approaches are architecturally equivalent but must NOT be mixed:
#   • Adding ENGINE_CURRENCY = "SEK" here would cause the simulator to convert
#     EUR → SEK before calling the engine AND the engine would convert again
#     internally, resulting in a ~122× (SEK/EUR²) magnitude error on net income.
#   • NO/SE/CH use internal conversion to keep each engine fully self-contained.
#   • DK uses external conversion because its profession curve JSON is in DKK
#     and the FX step is already happening for that data layer anyway.
#
# If you ever refactor to standardise on one approach, update BOTH this comment
# AND simulator_finances_of_person.py's _initialize_incomes() FX block together.
# ─────────────────────────────────────────────────────────────────────────────
# Currency conversion — all public API amounts in EUR; internal calc in SEK
_SEK_PER_EUR: float = 11.07
# ECB annual average reference rate for income year 2025 (Bundesbank, 2026-03-27).
# NOTE: The shared CurrencyConverter singleton uses 11.62 as its April 2026 spot
# fallback, creating an apparent ~5 % inconsistency (S28).  This is intentional:
# the profession curve data was calibrated against 2025 income levels in SEK, so
# the same 2025 annual average should be used here for bracket-lookup consistency.
# The CurrencyConverter rate is only used for EUR↔SEK on profession curve monetary
# fields; the tax engine uses its own rate for the tax bracket calculation.
# If the architecture is ever unified, ensure both layers use the same rate for
# the same tax year — do NOT simply adopt the CurrencyConverter spot rate here.

# Municipal + county (region) income tax
_KOMMUNALSKATT: float = 0.3241
# SCB Statistiknyhet "Kommunalskatterna 2025" (2024-12-16): weighted national
# average kommunal + regional skattesats across 290 municipalities.
# Range 2025: 28.98 % (Österåker) – 35.30 % (Degerfors).
# Does NOT include begravningsavgift (burial fee, avg ~0.27 %); not modelled.

# State income tax (statlig inkomstskatt)
_STATLIG_RATE: float = 0.20
# IL (1999:1229) 65 kap. 5 §: 20 % on beskattningsbar förvärvsinkomst above skiktgräns.
# Single bracket only — the 5 % värnskatt was abolished from beskattningsår 2020.

_SKIKTGRANS_ANNUAL_SEK: float = 625_800.0
# SFS 2024:1009 (Förordning om skiktgräns för statlig inkomstskatt, 2024-11-14).
# This is the threshold on BESKATTNINGSBAR inkomst (after grundavdrag).
# Gross income breakpoint (before grundavdrag) ≈ 643,100 SEK/yr (≈ EUR 4,841/mo).

# Allmän pensionsavgift (employee / civil servant)
_PENSION_FEE_RATE: float = 0.07
# APL (1994:1744) § 3: 7 % of pensionsgrundande inkomst below the ceiling.

_PENSION_FEE_CEILING_SEK: float = 8.07 * _IBB  # = 650,442 SEK
# APL (1994:1744) § 4: ceiling at 8.07 × inkomstbasbeloppet.
# Maximum pension fee ≈ 45,531 SEK/yr. Fully offset by skattereduktion per IL 67:4.
# Persons born 1937 or earlier: exempt (5 § APL transitional provision).

# Employer social contributions (arbetsgivaravgifter)
_EMPLOYER_RATE_STANDARD: float = 0.3142
# SAL (2000:980) 2 kap., component breakdown (inkomstår 2025):
#   Ålderspensionsavgift     10.21 %
#   Efterlevandepensionsavgift 0.60 %
#   Sjukförsäkringsavgift     3.55 %
#   Föräldraförsäkringsavgift 2.60 %
#   Arbetsskadeavgift         0.20 %
#   Arbetsmarknadsavgift      2.64 %
#   Allmän löneavgift (1994:1920) 11.62 %
#   Total                    31.42 %
# Rate is IDENTICAL for private-sector (EmployeeSalary) and public-sector (CivilServant)
# employers. Source: Skatteverket rättslig vägledning 2025.1, section 1333.
# Age-based reductions (born 1938-1958 pay only 10.21 %; born 1937- pay 0 %) are
# not modelled — the ICM does not receive birth-year data.

_EMPLOYER_RATE_SE: float = 0.0
# Self-employed persons have no employer; egenavgifter replace arbetsgivaravgifter.
# The "employer" rate for SE is 0.0 for get_employer_social_contribution_rate() purposes.

# Self-employed social contributions (egenavgifter)
_SE_EGENAAVGIFT_RATE: float = 0.2897
# SAL (2000:980) 3 kap., with 7-day karenstid (default), income ≤ 10 × PBB (588,000 SEK):
#   Sjukförsäkringsavgift     3.64 %   (3 kap. 17 § SAL; FKFS 2023:12)
#   Föräldraförsäkringsavgift 2.60 %
#   Ålderspensionsavgift     10.21 %
#   Efterlevandepensionsavgift 0.60 %
#   Arbetsmarknadsavgift      0.10 %   (lower than employer rate; 3 kap. 14 § SAL)
#   Arbetsskadeavgift         0.20 %
#   Allmän löneavgift        11.62 %
#   Total                    28.97 %
# Sjukförsäkringsavgift varies by karenstid (1d=3.75%, 7d=3.64%, 30d=3.34% etc.)

_SE_SCHABLON_RATE: float = 0.25
# IL (1999:1229) 16 kap. 29 §: schablonavdrag.  Active self-employed (born 1959+) deduct
# 25 % of the contribution base as provisional deduction from income before income tax.
# This prevents double taxation — egenavgifter are effectively pre-tax.
# Applied here as: contribution base = gross × (1 − 0.25) = 0.75 × gross.

# Net income floor (guards against edge cases at very low incomes)
_NET_INCOME_FLOOR_RATE: float = 0.35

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

def _grundavdrag_sek(ffi_annual_sek: float) -> float:
    """
    Compute the grundavdrag (basic personal allowance) in SEK for persons under 66.

    Governed by IL (1999:1229) 63 kap. 3 §.  The allowance is a piecewise linear
    function of fastställd förvärvsinkomst (FFI).  It rises from a minimum of
    0.423 × PBB (~24,900 SEK), peaks at 0.770 × PBB (~45,300 SEK), then tapers
    to a floor of 0.293 × PBB (~17,300 SEK) for high earners.

    Rounding: IL 63 kap. 2 § requires rounding UP to nearest 100 SEK.

    Note: The enhanced grundavdrag for persons 66+ (63 kap. 3a § IL, as amended
    by SFS 2024:1131) is not implemented in this engine.  The simulator does pass
    age_in_years_decimal and the ICM therefore has the data needed to support it
    (M29).  Implementing it requires the engine to accept an optional age parameter
    and branch between the standard (under-66) and enhanced (66+) schedules.
    Until then, Swedish clients over 66 receive a systematically lower net income
    estimate than the tax law provides — typically EUR 50–150/month underestimate.

    Parameters
    ----------
    ffi_annual_sek : Fastställd förvärvsinkomst in SEK.

    Returns
    -------
    float — Grundavdrag in SEK (rounded up to nearest 100).
    """
    pbb = _PBB
    if ffi_annual_sek <= 0.99 * pbb:
        ga = 0.423 * pbb
    elif ffi_annual_sek <= 2.72 * pbb:
        # Rising segment: +20 % of income above 0.99 PBB
        ga = 0.423 * pbb + 0.20 * (ffi_annual_sek - 0.99 * pbb)
    elif ffi_annual_sek <= 3.11 * pbb:
        # Plateau at maximum allowance
        ga = 0.770 * pbb
    elif ffi_annual_sek <= 7.88 * pbb:
        # Tapering segment: −10 % of income above 3.11 PBB
        ga = 0.770 * pbb - 0.10 * (ffi_annual_sek - 3.11 * pbb)
    else:
        # Floor at high incomes
        ga = 0.293 * pbb

    return math.ceil(ga / 100.0) * 100.0


def _jobbskatteavdrag_sek(ai_annual_sek: float, ga_sek: float) -> float:
    """
    Compute the jobbskatteavdrag (earned income tax credit) in SEK.

    Governed by IL (1999:1229) 67 kap. 7 § (persons under 66).  The credit is
    applied against kommunal inkomstskatt only (67 kap. 2 § IL).

    The high-income phase-out (avtrappning) was abolished from 1 January 2025
    by SFS 2024:1131; segment 4 is now a flat ceiling.

    Applies to both employees/civil servants (on gross annual income) AND
    self-employed (on FFI = gross minus egenavgifter), as both constitute
    "arbetsinkomst" per IL 67 kap. 6 §.

    Note: The higher credit for persons 66+ (67 kap. 8 § IL) is not implemented
    in this version (M29 — see _grundavdrag_sek docstring for context).

    Parameters
    ----------
    ai_annual_sek : Arbetsinkomst in SEK (gross annual for employees; FFI for SE).
    ga_sek        : Grundavdrag in SEK (from _grundavdrag_sek).

    Returns
    -------
    float — Jobbskatteavdrag in SEK (≥ 0).
    """
    pbb = _PBB
    s   = _KOMMUNALSKATT

    if ai_annual_sek <= 0.91 * pbb:
        # Segment 1: very low income — credit equals (AI − GA) × municipal rate
        jsa = (ai_annual_sek - ga_sek) * s
    elif ai_annual_sek <= 3.24 * pbb:
        # Segment 2: rising credit, 38.74 % marginal contribution rate
        jsa = (0.91 * pbb + 0.3874 * (ai_annual_sek - 0.91 * pbb) - ga_sek) * s
    elif ai_annual_sek <= 8.08 * pbb:
        # Segment 3: still rising, lower 19.9 % marginal rate
        jsa = (1.813 * pbb + 0.199 * (ai_annual_sek - 3.24 * pbb) - ga_sek) * s
    else:
        # Segment 4: flat ceiling — no phase-out from 2025 (SFS 2024:1131)
        jsa = (2.776 * pbb - ga_sek) * s

    return max(0.0, jsa)


def _apply_kommunalskatt(beskattningsbar_annual_sek: float) -> float:
    """Return annual kommunal inkomstskatt (municipal + regional tax) in SEK."""
    if beskattningsbar_annual_sek <= 0.0:
        return 0.0
    return beskattningsbar_annual_sek * _KOMMUNALSKATT


def _apply_statlig_skatt(beskattningsbar_annual_sek: float) -> float:
    """Return annual statlig inkomstskatt (20 % above skiktgränsen) in SEK."""
    excess = beskattningsbar_annual_sek - _SKIKTGRANS_ANNUAL_SEK
    if excess <= 0.0:
        return 0.0
    return excess * _STATLIG_RATE


def _pension_fee_annual_sek(annual_gross_sek: float) -> float:
    """
    Compute annual allmän pensionsavgift in SEK.

    APL (1994:1744) § 3–4: 7 % on pensionable income up to 8.07 × IBB.
    The fee is 100 % offset by skattereduktion (IL 67 kap. 4 §).
    """
    base = min(annual_gross_sek, _PENSION_FEE_CEILING_SEK)
    return base * _PENSION_FEE_RATE


def _egenavgifter_annual_sek(annual_gross_sek: float) -> float:
    """
    Compute annual egenavgifter for a self-employed person in SEK.

    The 25 % schablonavdrag (IL 16 kap. 29 §) reduces the contribution base
    to 75 % of gross before applying the 28.97 % rate.  This reflects that
    egenavgifter are an operating cost deductible against income tax.
    """
    contribution_base = annual_gross_sek * (1.0 - _SE_SCHABLON_RATE)
    return contribution_base * _SE_EGENAAVGIFT_RATE


def _net_monthly_from_annual(
    annual_gross_sek: float,
    gross_monthly_sek: float,
    income_type_lower: str,
) -> float:
    """
    Core tax computation — shared by compute_net_monthly and breakdown.

    Returns net monthly income in SEK, rounded to 2 decimal places.
    Floor is applied: net ≥ 35 % of gross_monthly_sek.

    Computation sequence:
        1. Social deductions  — pension fee (employee) or egenavgifter (SE)
        2. FFI                — income available for tax deductions
        3. Grundavdrag        — personal allowance (IL 63:3)
        4. Beskattningsbar    — FFI minus grundavdrag
        5. Gross taxes        — kommunalskatt + statlig skatt
        6. Tax reductions     — jobbskatteavdrag (on kommunalskatt only) +
                                pension_fee reduction (employee only)
        7. Net income         — gross minus social deductions minus net taxes
    """
    if income_type_lower in _SE_TYPES:
        social_annual_sek = _egenavgifter_annual_sek(annual_gross_sek)
        pension_fee_sek   = 0.0
        ffi               = annual_gross_sek - social_annual_sek
        # Jobbskatteavdrag for SE applies on FFI (överskott av aktiv näring;
        # IL 67 kap. 6 § definition of "arbetsinkomst")
        ai_for_jsa        = ffi
    else:
        pension_fee_sek   = _pension_fee_annual_sek(annual_gross_sek)
        social_annual_sek = 0.0
        ffi               = annual_gross_sek - pension_fee_sek
        # Jobbskatteavdrag for employees applies on gross annual income (IL 67:6)
        ai_for_jsa        = annual_gross_sek

    ga_sek              = _grundavdrag_sek(ffi)
    beskattningsbar     = max(0.0, ffi - ga_sek)

    kommunal_tax        = _apply_kommunalskatt(beskattningsbar)
    statlig_tax         = _apply_statlig_skatt(beskattningsbar)
    total_gross_tax     = kommunal_tax + statlig_tax

    # Apply tax reductions (67 kap. 2 § IL)
    jsa                 = _jobbskatteavdrag_sek(ai_for_jsa, ga_sek)
    if income_type_lower in _EMPLOYEE_TYPES:
        # Reduction order per 67:2: pension_red then JSA (both against kommunalskatt)
        total_reductions = min(jsa + pension_fee_sek, kommunal_tax)
    else:
        # SE: JSA on kommunalskatt only; no separate pension fee reduction
        total_reductions = min(jsa, kommunal_tax)

    net_tax             = total_gross_tax - total_reductions
    net_annual_sek      = annual_gross_sek - pension_fee_sek - social_annual_sek - net_tax
    net_monthly_sek_raw = round(net_annual_sek / _MONTHS, 2)
    floor_sek           = round(gross_monthly_sek * _NET_INCOME_FLOOR_RATE, 2)
    # The floor in SEK is equivalent to gross_eur × 0.35 because the same
    # _SEK_PER_EUR is used for both the incoming EUR→SEK conversion and the
    # outgoing division.  This holds ONLY as long as a single rate is used
    # consistently within one compute call (S31).  If a refactor ever applies
    # different rates for the two conversions, move the floor to EUR instead:
    #   floor_eur = round(gross_monthly_eur * _NET_INCOME_FLOOR_RATE, 2)
    #   return max(round(net_monthly_sek_raw / _SEK_PER_EUR, 2), floor_eur)
    return max(net_monthly_sek_raw, floor_sek)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float,
) -> float:
    """
    Compute monthly net take-home income for a Swedish resident in 2025.

    Parameters
    ----------
    gross_monthly   : Monthly gross income in EUR (before any deductions).
    income_type     : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                      (case-insensitive).
    fraction_of_time: Part-time factor (1.0 = full-time).  Scales effective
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
    All thresholds are applied against SEK gross income converted at
    11.07 SEK/EUR (ECB annual average 2025).  The returned net is converted
    back to EUR at the same rate.

    EmployeeSalary and CivilServant use identical income tax rules; both receive
    the jobbskatteavdrag and the pension-fee skattereduktion.

    The förhöjt grundavdrag for persons 66+ and the higher jobbskatteavdrag for
    persons 66+ are not applied in this version (M29 — see _grundavdrag_sek
    docstring). Age is available in the simulator; a future enhancement should
    pass it through to enable the age-differentiated schedules.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_se only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    effective_gross_eur = gross_monthly * fraction_of_time
    if effective_gross_eur <= 0.0:
        return 0.0

    gross_monthly_sek = effective_gross_eur * _SEK_PER_EUR
    annual_gross_sek  = gross_monthly_sek * _MONTHS

    net_monthly_sek = _net_monthly_from_annual(
        annual_gross_sek  = annual_gross_sek,
        gross_monthly_sek = gross_monthly_sek,
        income_type_lower = it,
    )
    return round(net_monthly_sek / _SEK_PER_EUR, 2)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer social contribution rate as a decimal for the given income type.

    Parameters
    ----------
    income_type : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                  (case-insensitive).

    Returns
    -------
    float — Employer contribution rate (e.g. 0.3142 for 31.42 %).
            Returns 0.0 for SelfEmployedIncome (no employer).

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.

    Notes
    -----
    The 31.42 % standard rate applies equally to private-sector (EmployeeSalary)
    and public-sector (CivilServant) employers under SAL (2000:980) 2 kap.
    Age-based reductions (persons born 1938+ pay only 10.21 %) are not applied
    as the ICM does not receive birth-year data.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_se only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    if it in _SE_TYPES:
        return _EMPLOYER_RATE_SE
    return _EMPLOYER_RATE_STANDARD


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Return a detailed tax computation breakdown for a given monthly gross income.

    Intended for transparency, reporting, and unit-testing individual steps.
    Defaults to EmployeeSalary for backward compatibility with existing callers.

    Returns a dict with keys:
        gross_monthly_eur       — input gross income (EUR/month)
        gross_monthly_sek       — input gross income (SEK/month)
        income_type             — income type used
        pension_fee_monthly_sek — allmän pensionsavgift (SEK/month; 0 for SE)
        egenavgifter_monthly_sek— egenavgifter (SEK/month; 0 for employees)
        ffi_annual_sek          — förvärvsinkomst after social deductions (SEK/year)
        grundavdrag_sek         — personal allowance (SEK/year)
        beskattningsbar_sek     — net taxable income (SEK/year)
        kommunalskatt_sek       — municipal tax before reductions (SEK/year)
        statlig_skatt_sek       — state income tax (SEK/year)
        jobbskatteavdrag_sek    — earned income tax credit (SEK/year)
        pension_skattereduktion_sek — pension fee tax credit (SEK/year; 0 for SE)
        total_reductions_sek    — total applied tax reductions (SEK/year)
        net_tax_sek             — total income tax after reductions (SEK/year)
        net_monthly_sek         — final net income (SEK/month)
        net_monthly_eur         — final net income (EUR/month)
        effective_rate_pct      — effective total deduction rate (%)
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_se only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    gross_monthly_sek = gross_monthly * _SEK_PER_EUR
    annual_gross_sek  = gross_monthly_sek * _MONTHS

    if gross_monthly <= 0.0:
        ga_sek = _grundavdrag_sek(0.0)
        return {
            "gross_monthly_eur": gross_monthly, "gross_monthly_sek": gross_monthly_sek,
            "income_type": income_type, "pension_fee_monthly_sek": 0.0,
            "egenavgifter_monthly_sek": 0.0, "ffi_annual_sek": 0.0,
            "grundavdrag_sek": ga_sek, "beskattningsbar_sek": 0.0,
            "kommunalskatt_sek": 0.0, "statlig_skatt_sek": 0.0,
            "jobbskatteavdrag_sek": 0.0, "pension_skattereduktion_sek": 0.0,
            "total_reductions_sek": 0.0, "net_tax_sek": 0.0,
            "net_monthly_sek": 0.0, "net_monthly_eur": 0.0,
            "effective_rate_pct": 0.0,
        }

    if it in _SE_TYPES:
        social_annual_sek = _egenavgifter_annual_sek(annual_gross_sek)
        pension_fee_sek   = 0.0
        ffi               = annual_gross_sek - social_annual_sek
        ai_for_jsa        = ffi
    else:
        pension_fee_sek   = _pension_fee_annual_sek(annual_gross_sek)
        social_annual_sek = 0.0
        ffi               = annual_gross_sek - pension_fee_sek
        ai_for_jsa        = annual_gross_sek

    ga_sek          = _grundavdrag_sek(ffi)
    beskattningsbar = max(0.0, ffi - ga_sek)
    kommunal_tax    = _apply_kommunalskatt(beskattningsbar)
    statlig_tax     = _apply_statlig_skatt(beskattningsbar)
    jsa             = _jobbskatteavdrag_sek(ai_for_jsa, ga_sek)

    if it in _EMPLOYEE_TYPES:
        pension_red      = pension_fee_sek
        total_reductions = min(jsa + pension_red, kommunal_tax)
    else:
        pension_red      = 0.0
        total_reductions = min(jsa, kommunal_tax)

    net_tax         = kommunal_tax + statlig_tax - total_reductions
    net_monthly_sek = _net_monthly_from_annual(annual_gross_sek, gross_monthly_sek, it)
    net_monthly_eur = round(net_monthly_sek / _SEK_PER_EUR, 2)
    eff_rate        = round((1.0 - net_monthly_eur / gross_monthly) * 100, 2)

    return {
        "gross_monthly_eur":            gross_monthly,
        "gross_monthly_sek":            round(gross_monthly_sek, 2),
        "income_type":                  income_type,
        "pension_fee_monthly_sek":      round(pension_fee_sek / _MONTHS, 2),
        "egenavgifter_monthly_sek":     round(social_annual_sek / _MONTHS, 2),
        "ffi_annual_sek":               round(ffi, 2),
        "grundavdrag_sek":              ga_sek,
        "beskattningsbar_sek":          round(beskattningsbar, 2),
        "kommunalskatt_sek":            round(kommunal_tax, 2),
        "statlig_skatt_sek":            round(statlig_tax, 2),
        "jobbskatteavdrag_sek":         round(jsa, 2),
        "pension_skattereduktion_sek":  round(pension_red, 2),
        "total_reductions_sek":         round(total_reductions, 2),
        "net_tax_sek":                  round(net_tax, 2),
        "net_monthly_sek":              net_monthly_sek,
        "net_monthly_eur":              net_monthly_eur,
        "effective_rate_pct":           eff_rate,
    }