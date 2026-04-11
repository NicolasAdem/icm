"""
tax_engine_no.py — Norwegian Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (arbeidstakere / lønnsmottakere)
    CivilServant        — Public-sector employees (statsansatte / offentlig ansatte)
    SelfEmployedIncome  — Sole proprietors (enkeltpersonforetak / ENK)

Norwegian tax operates in NOK.  The ICM works in EUR.  All monetary constants
are stored in NOK; gross inputs (EUR) are converted to NOK on entry and net
outputs are converted back to EUR on exit, using a fixed representative rate.

Currency convention
-------------------
    _EUR_TO_NOK = 11.25  — Representative EUR/NOK rate (April 2026; see note below)
    # TODO: verify — production deployments should parameterise this with a live
    # Norges Bank annual average rate for the relevant tax year.  The 2025 annual
    # average (publisert av Norges Bank) was not yet available at engine-authoring
    # time.  The rate 11.25 is consistent with Q1-2026 Norges Bank mid-rates.

Tax system overview (income year 2025)
---------------------------------------
Norway levies three layers on personal income:

  1. Trinnskatt (step/bracket tax) — applied to gross *personinntekt* (before any
     deductions).  Five progressive steps.
     Source: Stortingets skattevedtak for inntektsåret 2025 § 3-1,
             Forskrift 2024-12-13-3203 (Lovdata).

  2. Skatt på alminnelig inntekt (general income tax at 22 %) — applied to income
     after the standard deductions (minstefradrag + personfradrag).
     Source: Stortingets skattevedtak 2025 § 3-2.

  3. Trygdeavgift (national insurance contribution) — applied to gross personinntekt.
     Rate differs by income type; subject to a lower threshold with a 25 % phase-in
     cap so that low earners are not suddenly hit by the full rate.
     Source: Stortingets skattevedtak 2025 § 5, Skatteloven § 5-12.

Civil servants (CivilServant) are taxed identically to private employees under
Norwegian law.  There is no tax differentiation by sector of employment.

Self-employed (SelfEmployedIncome) pay a higher trygdeavgift rate (10.9 % vs 7.7 %)
and cannot claim minstefradrag on næringsinntekt (business income).  They do not
owe arbeidsgiveravgift on their own drawings.

Deductions modelled (universal and automatic)
----------------------------------------------
    Minstefradrag:  Standard deduction at 46 % of gross, capped at NOK 92,000 per year.
                    Applied only to EmployeeSalary and CivilServant.
                    Source: Skatteloven § 6-32; Stortingets skattevedtak 2025 § 6-1.
    Personfradrag:  Personal allowance of NOK 108,550 per year.
                    Applied to all income types.
                    Source: Skatteloven § 15-4; Stortingets skattevedtak 2025 § 6-3.

Deductions NOT modelled (require personal data the ICM does not have)
----------------------------------------------------------------------
    - Fagforeningsfradrag (union dues)
    - BSU (housing savings for young people)
    - Reisefradrag (commuting deduction)
    - Gjeldsrentefradrag (mortgage interest)
    - Seafarer / fisher special deductions

Municipal tax surcharge
-----------------------
    Not modelled.  Norway's general 22 % rate already incorporates the combined
    municipal and county share.  The 18.5 % reduced rate for Troms/Finnmark
    (tiltakssonen) is not modelled; Zone I / standard Norway is assumed.

Reference
---------
    Primary:  Stortingets skattevedtak for inntektsåret 2025
              (Lovdata: lovdata.no/dokument/STV/forskrift/2024-12-13-3203)
    Primary:  Regjeringen Skattesatser 2025
              (regjeringen.no/no/tema/…/skattesatser-2025/id3056727/)
    Primary:  Skatteetaten rate tables (skatteetaten.no/en/rates/)
    Secondary: Skatteetaten Forskuddsmeldingen 2025
              (skatteetaten.no/en/rettskilder/…/forskuddsmeldingen-2025/)
    Secondary: RSM Norway, Sentrale skattesatser 2025
              (rsm.global/norway/nb/news/sentrale-skattesatser-grenser-og-fradrag-2025)
"""

# ── Currency conversion ───────────────────────────────────────────────────────

# ── ARCHITECTURE NOTE — do NOT add ENGINE_CURRENCY to this module ────────────
# This engine accepts EUR inputs and returns EUR outputs.  All NOK ↔ EUR
# conversion happens internally (see _EUR_TO_NOK / _NOK_TO_EUR below).
#
# contrast with tax_engine_dk.py, which stores DKK constants AND declares
# ENGINE_CURRENCY = "DKK", signalling simulator_finances_of_person.py to
# perform the EUR ↔ DKK conversion externally before and after the call.
#
# The two approaches are architecturally equivalent but must NOT be mixed:
#   • Adding ENGINE_CURRENCY = "NOK" here would cause the simulator to convert
#     EUR → NOK before calling the engine AND the engine would convert again
#     internally, resulting in a ~126× (NOK/EUR²) magnitude error on net income.
#   • DK chose external conversion because its profession curve JSON uses DKK
#     and the FX step is already happening for that data anyway.
#   • NO/SE/CH chose internal conversion to keep each engine fully self-contained.
#
# If you ever refactor to standardise on one approach, update BOTH this comment
# AND simulator_finances_of_person.py's _initialize_incomes() FX block together.
# ─────────────────────────────────────────────────────────────────────────────
_EUR_TO_NOK: float = 11.25
# NOTE: This rate is a Q1-2026 Norges Bank representative rate.  The shared
# CurrencyConverter singleton uses 11.62 as its April 2026 fallback, creating
# a ~3 % systematic inconsistency (S28).  Production deployments should replace
# this with the official Norges Bank annual average for the relevant tax year.
# TODO: replace with CurrencyConverter.to_nok() once a per-engine FX injection
# mechanism is added (see S28 in the Layer 4 audit).

_NOK_TO_EUR: float = 1.0 / _EUR_TO_NOK
_MONTHS: int = 12

# Model-stability floor — mirrors all other ICM engines.  Norway has no
# statutory minimum net income; this is an ICM internal guard only (S29).
_NET_INCOME_FLOOR_RATE: float = 0.35

# ── Trygdeavgift (national insurance contributions — employee/taxpayer side) ──

_TRYGDEAVGIFT_WAGE_RATE: float = 0.077
# 7.7 % on lønnsinntekt (wages) for ages 17–69.
# Reduced from 7.8 % in 2024.
# Source: Stortingets skattevedtak 2025 § 5-1, Skatteetaten (en/rates/national-insurance-contributions/)

_TRYGDEAVGIFT_SE_RATE: float = 0.109
# 10.9 % on næringsinntekt (self-employment income).
# Reduced from 11.0 % in 2024.  Higher rate compensates for absence of
# arbeidsgiveravgift on own drawings.
# Source: Stortingets skattevedtak 2025 § 5-1

_TRYGDEAVGIFT_LOWER_ANNUAL_NOK: float = 99_650.0
# Annual lower threshold.  Below this, no trygdeavgift is owed.
# Above it, trygdeavgift is calculated on the full personinntekt but is
# capped at 25 % of the amount exceeding this threshold (phase-in rule).
# Source: Skatteloven § 5-12 (4); Skatteetaten Forskuddsmeldingen 2025

_TRYGDEAVGIFT_PHASE_IN_RATE: float = 0.25
# Phase-in cap rate: trygdeavgift ≤ 25 % × (personinntekt − lower_threshold)
# This prevents a discontinuous jump at the threshold.
# Source: Skatteloven § 5-12 (4)

# ── Arbeidsgiveravgift (employer national insurance contributions) ─────────────

_ARBEIDSGIVERAVGIFT_ZONE_I: float = 0.141
# 14.1 % — standard rate for Zone I (all central / urban areas).
# The 5 % surcharge on salaries exceeding NOK 850,000 per employee was
# abolished from 1 January 2025.
# Source: Stortingets skattevedtak 2025 § 4-1;
#         Skatteetaten (en/rates/employers-national-insurance-contributions/)
# Note: self-employed persons do NOT owe arbeidsgiveravgift on their own drawings.

# ── General income tax (skatt på alminnelig inntekt) ──────────────────────────

_GENERAL_INCOME_TAX_RATE: float = 0.22
# 22 % flat rate for all Norwegian residents (standard / Zone I).
# Reduced rate of 18.5 % applies in Troms and Finnmark (not modelled here).
# Source: Stortingets skattevedtak 2025 § 3-2

# ── Trinnskatt (step tax / bracket tax) on personinntekt ─────────────────────
# Applied to gross personinntekt (before any deductions).
# Brackets are inclusive lower bounds; the rate applies to income at and above
# the threshold up to the next threshold.
# Source: Stortingets skattevedtak 2025 § 3-1
#         (Lovdata: forskrift/2024-12-13-3203/KAPITTEL_3)

_TRINNSKATT_STEPS: list[tuple[float, float]] = [
    (217_400.0, 0.017),   # Step 1: NOK 217,400 →  1.7%  (was 208,050 in 2024)
    (306_050.0, 0.040),   # Step 2: NOK 306,050 →  4.0%  (was 292,850 in 2024)
    (697_150.0, 0.137),   # Step 3: NOK 697,150 → 13.7%  (rate +0.1pp from 2024)
    (942_400.0, 0.167),   # Step 4: NOK 942,400 → 16.7%  (rate +0.1pp from 2024; threshold barely moved)
    (float("inf"), 0.177),# Step 5: above NOK 1,410,750 → 17.7%  (rate +0.1pp from 2024)
]
# Note: each tuple is (lower_threshold, marginal_rate_above_that_threshold).
# Income below NOK 217,400 attracts 0 % trinnskatt.
# The step-5 threshold of NOK 1,410,750 is represented as float("inf") for
# the upper boundary so that the bracket loop terminates naturally; the
# threshold itself is encoded in the step-4 upper bound logic below.

_TRINNSKATT_STEP5_LOWER: float = 1_410_750.0
# NOK 1,410,750 annual — lower boundary of step 5.
# Stored separately because _TRINNSKATT_STEPS uses (lower_bound, rate) pairs
# and the last entry uses float("inf") as upper sentinel.
# Source: Stortingets skattevedtak 2025 § 3-1

# ── Standard deductions ───────────────────────────────────────────────────────

_MINSTEFRADRAG_RATE: float = 0.46
# 46 % of gross wage/civil-servant income.
# Source: Skatteloven § 6-32; Stortingets skattevedtak 2025 § 6-1

_MINSTEFRADRAG_CAP_ANNUAL_NOK: float = 92_000.0
# Upper cap on minstefradrag.  Unchanged from 2024.
# Source: Stortingets skattevedtak 2025 § 6-1

_PERSONFRADRAG_ANNUAL_NOK: float = 108_550.0
# Personal allowance for all taxpayers (Class 1 — the only class since 2018).
# Major increase from NOK 88,250 in 2024 (+23 %).
# Source: Skatteloven § 15-4; Stortingets skattevedtak 2025 § 6-3

# ── Supported income types ────────────────────────────────────────────────────

_EMPLOYEE_TYPES: frozenset[str] = frozenset({"employeesalary", "civilservant"})
_SE_TYPES: frozenset[str]       = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str]  = _EMPLOYEE_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _apply_trinnskatt(personinntekt_annual_nok: float) -> float:
    """
    Compute trinnskatt on annual personinntekt (NOK).

    The step tax is levied on *gross* personinntekt — it is not reduced by
    minstefradrag or personfradrag.  Income below the first threshold
    (NOK 217,400) attracts zero trinnskatt.

    Returns total annual trinnskatt in NOK.
    """
    if personinntekt_annual_nok <= 0.0:
        return 0.0

    # Rebuild as proper bracket list: (lower, upper, rate)
    brackets = [
        (0.0,           217_400.0,       0.000),
        (217_400.0,     306_050.0,       0.017),
        (306_050.0,     697_150.0,       0.040),
        (697_150.0,     942_400.0,       0.137),
        (942_400.0,     _TRINNSKATT_STEP5_LOWER, 0.167),
        (_TRINNSKATT_STEP5_LOWER, float("inf"),  0.177),
    ]
    tax  = 0.0
    for lower, upper, rate in brackets:
        if personinntekt_annual_nok <= lower:
            break
        band = min(personinntekt_annual_nok, upper) - lower
        tax += band * rate
    return tax


def _apply_trygdeavgift(personinntekt_annual_nok: float, rate: float) -> float:
    """
    Compute trygdeavgift on annual personinntekt (NOK).

    Below NOK 99,650: zero trygdeavgift.
    Above threshold: min(rate × income, 25 % × (income − threshold)).
    This phase-in rule prevents a discontinuous jump at the threshold.

    Returns total annual trygdeavgift in NOK.
    Source: Skatteloven § 5-12 (4).
    """
    if personinntekt_annual_nok <= 0.0:
        return 0.0
    if personinntekt_annual_nok <= _TRYGDEAVGIFT_LOWER_ANNUAL_NOK:
        return 0.0
    full_amount  = personinntekt_annual_nok * rate
    phase_in_cap = _TRYGDEAVGIFT_PHASE_IN_RATE * (
        personinntekt_annual_nok - _TRYGDEAVGIFT_LOWER_ANNUAL_NOK
    )
    return min(full_amount, phase_in_cap)


def _net_monthly_eur_from_annual_nok(
    annual_gross_nok: float,
    gross_monthly_eur: float,
    income_type_lower: str,
) -> float:
    """
    Core tax computation — shared by compute_net_monthly and breakdown.

    Steps:
      1. Trygdeavgift on gross personinntekt (rate varies by income type).
      2. Trinnskatt on gross personinntekt.
      3. Minstefradrag (wage/civil-servant only) + personfradrag → alminnelig inntekt.
      4. General income tax (22 %) on alminnelig inntekt.
      5. Net = gross − trygdeavgift − trinnskatt − general_tax.
      6. Convert to EUR/month and round to 2 decimal places.

    # A 35 % gross floor is applied for model stability — not a legal minimum.
    """
    if annual_gross_nok <= 0.0:
        return 0.0

    # ── Social contributions (trygdeavgift) ──────────────────────────────────
    if income_type_lower in _EMPLOYEE_TYPES:
        tryg_rate = _TRYGDEAVGIFT_WAGE_RATE
    else:
        tryg_rate = _TRYGDEAVGIFT_SE_RATE
    trygdeavgift_annual = _apply_trygdeavgift(annual_gross_nok, tryg_rate)

    # ── Trinnskatt (on gross personinntekt, before deductions) ───────────────
    trinn_annual = _apply_trinnskatt(annual_gross_nok)

    # ── Alminnelig inntekt (ordinary income after standard deductions) ────────
    if income_type_lower in _EMPLOYEE_TYPES:
        minstefradrag = min(annual_gross_nok * _MINSTEFRADRAG_RATE,
                            _MINSTEFRADRAG_CAP_ANNUAL_NOK)
    else:
        # Self-employed deduct actual business costs; minstefradrag does not apply
        # to næringsinntekt.  The ICM works from gross and applies no proxy deduction.
        minstefradrag = 0.0

    alm_inntekt  = max(0.0, annual_gross_nok - minstefradrag - _PERSONFRADRAG_ANNUAL_NOK)
    general_tax  = alm_inntekt * _GENERAL_INCOME_TAX_RATE

    # ── Net income ────────────────────────────────────────────────────────────
    net_annual_nok = annual_gross_nok - trygdeavgift_annual - trinn_annual - general_tax
    net_monthly_eur = round(net_annual_nok / _MONTHS * _NOK_TO_EUR, 2)

    # Model-stability floor: 35 % of gross monthly.
    # Norway has no statutory minimum net income (unlike BE/NL/SE which have
    # legal floors or near-floor conventions).  This floor is an ICM model
    # guard ONLY — it prevents zero-income months from producing a 100 %
    # "available fraction" in the sigmoid and cascading into unrealistic
    # product trajectories for distressed clients.  It has no legal basis
    # and should not be cited in client-facing output.
    floor_eur = round(gross_monthly_eur * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly_eur, floor_eur)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """
    Compute monthly net income for a Norwegian resident in 2025.

    Parameters
    ----------
    gross_monthly   : Monthly gross income in EUR (before any deductions).
    income_type     : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                      (case-insensitive).  CivilServant is taxed identically to
                      EmployeeSalary under Norwegian law.
    fraction_of_time: Part-time factor (1.0 = full-time).  Scales effective
                      gross before tax computation.

    Returns
    -------
    float — Monthly net income in EUR, rounded to 2 decimal places.
            Returns 0.0 for zero or negative gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.

    Notes
    -----
    - Gross input is converted to NOK at _EUR_TO_NOK = 11.25.
    - No municipal tax surcharge is modelled.
    - The 18.5 % reduced rate for Troms/Finnmark is not modelled.
    - A 35 % gross floor is applied for ICM model stability (not a legal minimum).
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_no only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    effective_gross_eur = gross_monthly * fraction_of_time
    if effective_gross_eur <= 0.0:
        return 0.0

    annual_gross_nok = effective_gross_eur * _EUR_TO_NOK * _MONTHS
    return _net_monthly_eur_from_annual_nok(annual_gross_nok, effective_gross_eur, it)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer social contribution rate as a decimal.

    For EmployeeSalary and CivilServant: arbeidsgiveravgift Zone I = 14.1 %.
    For SelfEmployedIncome: 0.0 % — sole proprietors owe no arbeidsgiveravgift
    on their own drawings (their higher trygdeavgift rate partially compensates).

    Parameters
    ----------
    income_type : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                  (case-insensitive).

    Returns
    -------
    float — Employer contribution rate as a decimal (e.g. 0.141 for 14.1 %).

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_no only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    if it in _EMPLOYEE_TYPES:
        return _ARBEIDSGIVERAVGIFT_ZONE_I   # 14.1 %
    return 0.0                              # self-employed: no arbeidsgiveravgift


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Return a detailed tax computation breakdown for a given monthly gross (EUR).

    Intended for transparency, reporting, and unit-testing individual steps.
    All intermediate NOK amounts are also exposed for cross-checking.

    Returns a dict with keys:
        gross_monthly_eur       — input gross income (EUR/month)
        gross_annual_nok        — input gross income (NOK/year)
        income_type             — income type used
        trygdeavgift_annual_nok — national insurance contribution (NOK/year)
        trygdeavgift_monthly_eur— national insurance contribution (EUR/month)
        trinnskatt_annual_nok   — step/bracket tax (NOK/year)
        trinnskatt_monthly_eur  — step/bracket tax (EUR/month)
        minstefradrag_nok       — standard deduction (NOK/year; 0 for self-employed)
        personfradrag_nok       — personal allowance (NOK/year)
        alm_inntekt_nok         — ordinary taxable income after deductions (NOK/year)
        general_tax_annual_nok  — 22 % income tax (NOK/year)
        general_tax_monthly_eur — 22 % income tax (EUR/month)
        net_monthly_eur         — final net income (EUR/month)
        effective_rate_pct      — total effective deduction rate (%)
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_no only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly_eur":        gross_monthly,
            "gross_annual_nok":         0.0,
            "income_type":              income_type,
            "trygdeavgift_annual_nok":  0.0,
            "trygdeavgift_monthly_eur": 0.0,
            "trinnskatt_annual_nok":    0.0,
            "trinnskatt_monthly_eur":   0.0,
            "minstefradrag_nok":        0.0,
            "personfradrag_nok":        _PERSONFRADRAG_ANNUAL_NOK,
            "alm_inntekt_nok":          0.0,
            "general_tax_annual_nok":   0.0,
            "general_tax_monthly_eur":  0.0,
            "net_monthly_eur":          0.0,
            "effective_rate_pct":       0.0,
        }

    annual_nok = gross_monthly * _EUR_TO_NOK * _MONTHS

    tryg_rate           = _TRYGDEAVGIFT_WAGE_RATE if it in _EMPLOYEE_TYPES else _TRYGDEAVGIFT_SE_RATE
    trygdeavgift_annual = _apply_trygdeavgift(annual_nok, tryg_rate)
    trinnskatt_annual   = _apply_trinnskatt(annual_nok)

    if it in _EMPLOYEE_TYPES:
        minstefradrag = min(annual_nok * _MINSTEFRADRAG_RATE, _MINSTEFRADRAG_CAP_ANNUAL_NOK)
    else:
        minstefradrag = 0.0

    alm_inntekt       = max(0.0, annual_nok - minstefradrag - _PERSONFRADRAG_ANNUAL_NOK)
    general_tax_annual = alm_inntekt * _GENERAL_INCOME_TAX_RATE

    net_monthly_eur = _net_monthly_eur_from_annual_nok(annual_nok, gross_monthly, it)
    eff_rate        = round((1.0 - net_monthly_eur / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly_eur":        gross_monthly,
        "gross_annual_nok":         round(annual_nok, 2),
        "income_type":              income_type,
        "trygdeavgift_annual_nok":  round(trygdeavgift_annual, 2),
        "trygdeavgift_monthly_eur": round(trygdeavgift_annual / _MONTHS * _NOK_TO_EUR, 2),
        "trinnskatt_annual_nok":    round(trinnskatt_annual, 2),
        "trinnskatt_monthly_eur":   round(trinnskatt_annual / _MONTHS * _NOK_TO_EUR, 2),
        "minstefradrag_nok":        round(minstefradrag, 2),
        "personfradrag_nok":        _PERSONFRADRAG_ANNUAL_NOK,
        "alm_inntekt_nok":          round(alm_inntekt, 2),
        "general_tax_annual_nok":   round(general_tax_annual, 2),
        "general_tax_monthly_eur":  round(general_tax_annual / _MONTHS * _NOK_TO_EUR, 2),
        "net_monthly_eur":          net_monthly_eur,
        "effective_rate_pct":       eff_rate,
    }