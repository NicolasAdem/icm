"""
tax_engine_es.py — Spanish Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (Régimen General, RGSS)
    CivilServant        — Career civil servants (funcionarios de carrera)
    SelfEmployedIncome  — Self-employed (autónomos / RETA)

All figures reflect the 2025 Spanish tax year (declaration filed in 2026) and the
social-security rules in force from 1 January 2025.

Headline parameters
-------------------
    IRPF general scale:     19 / 24 / 30 / 37 / 45 / 47 %  (state + reference autonomous)
    RGSS employee total:    6.48 %  (EmployeeSalary, indefinite contract)
    Civil-servant employee: 4.93 %  (no unemployment contribution — see notes)
    RETA (self-employed):   31.40 % of the contribution base (income-bracket driven)
    Personal minimum:       EUR 5,550 / year (taxed at the lowest rate and subtracted)
    Work-income reduction:  up to EUR 7,302 / year (Art. 20 LIRPF, RDL 4/2024)
    Min / max contrib base:  EUR 1,381.20 / EUR 4,909.50 per month

============================  IMPORTANT CAVEATS  =============================
1. REGIONAL IRPF. Spanish IRPF is the sum of a STATE scale and an AUTONOMOUS-
   COMMUNITY scale. The autonomous half varies a lot by region (top combined
   marginal rate runs from ~43.5 % in Madrid to ~54 % in Valencia/Cataluña).
   This engine uses the *reference* combined scale (state scale + the supplementary
   scale applied to non-residents / used as the cession reference), whose top rate
   is 47 %. This is the standard "national" approximation. The ICM does not carry
   the taxpayer's region, so a region-specific result is not possible here.
   # TODO: verify — if the ICM later exposes the residence region, replace
   #        _IRPF_SCALE_GENERAL with the per-CCAA combined scale. The foral regimes
   #        of País Vasco and Navarra are entirely separate and NOT modelled.

2. CIVIL SERVANTS. Tax (IRPF) on civil-servant pay is IDENTICAL to employee pay —
   it is all "rendimiento del trabajo", so the same scale, the same work-income
   reduction (Art. 20 LIRPF) and the same EUR 2,000 expense allowance apply. The
   ONLY difference modelled here is the social-contribution side: career
   funcionarios integrated into the RGSS (everyone who entered service on/after
   1-1-2011, per Ley 26/2009) and covered by MUFACE do NOT pay the unemployment
   contribution, so their employee rate is 4.93 % instead of 6.48 %.
   # TODO: verify — funcionarios who entered BEFORE 1-1-2011 are under the
   #        Régimen de Clases Pasivas: 3.86 % "derechos pasivos" + a MUFACE cuota,
   #        both levied on a group-based "haber regulador" (NOT on actual salary).
   #        That scheme is structurally different and is NOT modelled, because it
   #        needs the entry date and the corps/group, which the ICM does not have.

3. SELF-EMPLOYED INPUT SEMANTICS. For SelfEmployedIncome, both the RETA
   contribution and the IRPF base are computed on NET professional income, not on
   turnover. This engine therefore interprets `gross_monthly` for SE as the
   monthly NET professional income (rendimiento neto de la actividad, before
   social contributions). This mirrors how the Spanish system actually works and
   keeps the single-number ICM interface usable. Documented again at the call site.

4. ACCIDENT-AT-WORK (AT/EP) EMPLOYER PREMIUM. The employer rates returned here
   EXCLUDE the AT/EP premium (tarifa de primas, DA 4ª Ley 42/2006), which is
   activity-specific (CNAE) and cannot be set without knowing the occupation.

Sources
-------
    IRPF scale ................ Arts. 63 & 65 Ley 35/2006 (LIRPF); state scale unchanged for 2025.
    Personal minimum .......... Art. 57 LIRPF — EUR 5,550 general.
    Work-income reduction ..... Art. 20 LIRPF as amended by RDL 4/2024 (BOE 27-6-2024), effect 1-1-2024+.
    Employment expense allow. . Art. 19.2.f LIRPF — EUR 2,000/yr "otros gastos".
    SS rates & bases 2025 ..... Orden PJC/178/2025 (BOE 25-2-2025); MEI per RDL 1/2025 (0.80 %).
    RETA brackets 2025 ........ Orden PJC/178/2025; rate 31.40 % on the chosen base.

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction_of_time=1.0) -> float
    get_employer_social_contribution_rate(income_type)                    -> float
    breakdown(gross_monthly, income_type)                                 -> dict

INTERFACE NOTE: the task brief named the part-time parameter `fraction`, but every
engine already in the codebase (see tax_engine_be.py) and the registry contract in
tax_engine_registry.get_tax_engine() use `fraction_of_time`. This engine keeps
`fraction_of_time` (default 1.0) for drop-in compatibility, AND exposes the
`breakdown(...)` function the registry requires, AND adds the
`get_employer_social_contribution_rate(...)` function the brief requested. If a
caller really passes `fraction=`, it will raise — reconcile the contract upstream.
"""

from __future__ import annotations

# ── Generic constants ─────────────────────────────────────────────────────────
_MONTHS: int = 12

# ── IRPF — general base scale, tax year 2025 ──────────────────────────────────
# Combined STATE + reference AUTONOMOUS scale (Arts. 63 & 65 LIRPF). Annual
# taxable base (base liquidable general), EUR. See CAVEAT 1 on regional variation.
# (upper_bound_annual_EUR, marginal_rate)
_IRPF_SCALE_GENERAL: list[tuple[float, float]] = [
    (12_450.0, 0.19),     # 9.5 % state + 9.5 % autonomous
    (20_200.0, 0.24),     # 12.0 % + 12.0 %
    (35_200.0, 0.30),     # 15.0 % + 15.0 %
    (60_000.0, 0.37),     # 18.5 % + 18.5 %
    (300_000.0, 0.45),    # 22.5 % + 22.5 %
    (float("inf"), 0.47), # 24.5 % + 22.5 %
]

# Personal minimum — Art. 57 LIRPF, general amount (under 65, no dependants).
# Applied the Spanish way: taxed at the scale and SUBTRACTED from the gross quota.
_PERSONAL_MINIMUM_ANNUAL: float = 5_550.0

# Employment income deductible expense — Art. 19.2.f LIRPF ("otros gastos").
_EMPLOYMENT_OTHER_EXPENSES_ANNUAL: float = 2_000.0

# Work-income reduction — Art. 20 LIRPF (redacc. RDL 4/2024, effect 1-1-2024).
# Piecewise on the net work income (after deductible expenses, before this reduction):
_WORK_RED_MAX: float          = 7_302.0      # full reduction if RN <= _WORK_RED_T1
_WORK_RED_T1: float           = 14_852.0     # EUR/yr — first knee
_WORK_RED_T2: float           = 17_673.52    # EUR/yr — second knee
_WORK_RED_CEILING: float      = 19_747.50    # EUR/yr — reduction is 0 at/above this
_WORK_RED_SLOPE_1: float      = 1.75         # decay in band (T1, T2]
_WORK_RED_BASE_2: float       = 2_364.34     # reduction value at the start of band (T2, ceiling)
_WORK_RED_SLOPE_2: float      = 1.14         # decay in band (T2, ceiling)

# Self-employment "gastos de difícil justificación" — estimación directa simplificada.
# Art. 30 LIRPF / Art. 30 RIRPF: 5 % of net income, capped at EUR 2,000/yr.
_SE_HARD_EXPENSE_RATE: float  = 0.05
_SE_HARD_EXPENSE_CAP_ANNUAL: float = 2_000.0
# TODO: verify — this rate was temporarily 7 % for fiscal year 2023 (Ley 31/2022)
#        and reverted to the general 5 % for 2024–2025. Some 2023-era calculators
#        still show 7 %. If a 2025 norm re-raises it, update _SE_HARD_EXPENSE_RATE.

# ── Social-security contribution bases (RGSS & RETA), 2025 ────────────────────
# Orden PJC/178/2025 (BOE 25-2-2025).
_CONTRIB_BASE_MIN_MONTHLY: float = 1_381.20   # general minimum monthly base
_CONTRIB_BASE_MAX_MONTHLY: float = 4_909.50   # monthly ceiling (all groups)

# ── RGSS employee-side rates, 2025 (indefinite contract) ──────────────────────
_RGSS_EE_COMMON: float        = 0.0470        # contingencias comunes (employee)
_RGSS_EE_UNEMPLOYMENT: float  = 0.0155        # desempleo, indefinite (employee)
_RGSS_EE_TRAINING: float      = 0.0010        # formación profesional (employee)
_RGSS_EE_MEI: float           = 0.0013        # MEI (employee) — RDL 1/2025
# EmployeeSalary employee total = 6.48 %
_EE_RATE_EMPLOYEE: float = (
    _RGSS_EE_COMMON + _RGSS_EE_UNEMPLOYMENT + _RGSS_EE_TRAINING + _RGSS_EE_MEI
)
# CivilServant employee total = 4.93 % (no unemployment — see CAVEAT 2)
_EE_RATE_CIVIL: float = (
    _RGSS_EE_COMMON + _RGSS_EE_TRAINING + _RGSS_EE_MEI
)

# ── RGSS employer-side rates, 2025 (indefinite contract) ──────────────────────
# AT/EP premium EXCLUDED (activity-specific — see CAVEAT 4).
_RGSS_ER_COMMON: float        = 0.2360        # contingencias comunes (employer)
_RGSS_ER_UNEMPLOYMENT: float  = 0.0550        # desempleo, indefinite (employer)
_RGSS_ER_FOGASA: float        = 0.0020        # FOGASA (employer only)
_RGSS_ER_TRAINING: float      = 0.0060        # formación profesional (employer)
_RGSS_ER_MEI: float           = 0.0067        # MEI (employer) — RDL 1/2025
# EmployeeSalary employer total = 30.57 %
_ER_RATE_EMPLOYEE: float = (
    _RGSS_ER_COMMON + _RGSS_ER_UNEMPLOYMENT + _RGSS_ER_FOGASA
    + _RGSS_ER_TRAINING + _RGSS_ER_MEI
)
# CivilServant employer total = 24.87 % (no unemployment, no FOGASA — see CAVEAT 2)
_ER_RATE_CIVIL: float = (
    _RGSS_ER_COMMON + _RGSS_ER_TRAINING + _RGSS_ER_MEI
)

# ── Solidarity contribution on pay above the ceiling, 2025 ────────────────────
# Orden PJC/178/2025. Applies to the monthly pay band ABOVE _CONTRIB_BASE_MAX_MONTHLY.
# Each tuple: (upper_bound_monthly_EUR, employee_rate). Employer share omitted here
# (it is reported via get_employer_social_contribution_rate's documentation only).
_SOLIDARITY_BANDS_EE: list[tuple[float, float]] = [
    (5_400.45, 0.0015),     # band 4,909.51–5,400.45 : 0.15 % employee
    (7_364.25, 0.0017),     # band 5,400.46–7,364.25 : 0.17 % employee
    (float("inf"), 0.0019), # above 7,364.25         : 0.19 % employee
]

# ── RETA (self-employed) 2025 ─────────────────────────────────────────────────
_RETA_RATE: float = 0.3140    # total 2025 rate on the chosen base
# Breakdown (Orden PJC/178/2025): 28.30 common + 1.30 professional + 0.90 cese
#   + 0.10 training + 0.80 MEI = 31.40 %. Whole rate borne by the self-employed.

# Monthly-net-income brackets → default (minimum) monthly contribution base, 2025.
# (net_income_upper_bound_monthly_EUR, monthly_contribution_base_EUR).
# The system lets the worker pick any base within the bracket's min/max; this engine
# uses the bracket MINIMUM base (the most common, default choice).
_RETA_BRACKETS: list[tuple[float, float]] = [
    (670.00,    653.59),    # reduced table, tramo 1
    (900.00,    718.95),    # reduced table, tramo 2
    (1_166.70,  849.67),    # reduced table, tramo 3
    (1_300.00,  950.98),    # general table, tramo 1
    (1_500.00,  960.78),    # general table, tramo 2
    (1_700.00,  960.78),    # general table, tramo 3
    (1_850.00, 1_143.79),   # general table, tramo 4
    (2_030.00, 1_209.15),   # general table, tramo 5
    (2_330.00, 1_274.51),   # general table, tramo 6
    (2_760.00, 1_356.21),   # general table, tramo 7
    (3_190.00, 1_437.91),   # general table, tramo 8
    (3_620.00, 1_519.61),   # general table, tramo 9
    (4_050.00, 1_601.31),   # general table, tramo 10
    (6_000.00, 1_732.03),   # general table, tramo 11
    (float("inf"), 1_928.10),  # general table, tramo 12 (> 6,000)
]

# Supported income types (case/space-insensitive matching, as in tax_engine_be.py)
_EMPLOYEE_TYPES: frozenset[str] = frozenset({"employeesalary"})
_CIVIL_TYPES: frozenset[str]    = frozenset({"civilservant"})
_SE_TYPES: frozenset[str]       = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str]  = _EMPLOYEE_TYPES | _CIVIL_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _normalise_type(income_type: str) -> str:
    """Lower-case, strip spaces; validate against the three supported types."""
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_es only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    return it


def _apply_irpf_scale(taxable_annual: float) -> float:
    """
    Apply the 2025 IRPF general scale to an annual taxable base (EUR).

    Returns the gross annual quota (cuota íntegra) BEFORE subtracting the
    personal-minimum credit. Does not model the savings base, regional credits,
    or any opt-in deductions.
    """
    if taxable_annual <= 0.0:
        return 0.0
    tax  = 0.0
    prev = 0.0
    for upper, rate in _IRPF_SCALE_GENERAL:
        if taxable_annual <= prev:
            break
        band = min(taxable_annual, upper) - prev
        tax += band * rate
        prev = upper
    return tax


def _work_income_reduction(net_work_annual: float) -> float:
    """
    Art. 20 LIRPF reduction (2025), as a function of net work income
    (rendimiento neto del trabajo: gross minus deductible expenses,
    before applying this reduction). EUR/year.
    """
    if net_work_annual <= _WORK_RED_T1:
        return _WORK_RED_MAX
    if net_work_annual <= _WORK_RED_T2:
        return _WORK_RED_MAX - _WORK_RED_SLOPE_1 * (net_work_annual - _WORK_RED_T1)
    if net_work_annual < _WORK_RED_CEILING:
        return max(0.0, _WORK_RED_BASE_2 - _WORK_RED_SLOPE_2 * (net_work_annual - _WORK_RED_T2))
    return 0.0


def _solidarity_employee_monthly(effective_gross_monthly: float) -> float:
    """Employee solidarity contribution on the monthly pay above the ceiling."""
    excess = effective_gross_monthly - _CONTRIB_BASE_MAX_MONTHLY
    if excess <= 0.0:
        return 0.0
    contribution = 0.0
    prev = _CONTRIB_BASE_MAX_MONTHLY
    for upper, rate in _SOLIDARITY_BANDS_EE:
        if effective_gross_monthly <= prev:
            break
        band = min(effective_gross_monthly, upper) - prev
        contribution += band * rate
        prev = upper
    return contribution


def _rgss_employee_social_monthly(effective_gross_monthly: float, income_type: str) -> float:
    """
    Monthly employee social contribution for RGSS-covered workers
    (EmployeeSalary, CivilServant). EUR/month.
    """
    base = min(max(effective_gross_monthly, _CONTRIB_BASE_MIN_MONTHLY), _CONTRIB_BASE_MAX_MONTHLY)
    rate = _EE_RATE_CIVIL if income_type in _CIVIL_TYPES else _EE_RATE_EMPLOYEE
    return base * rate + _solidarity_employee_monthly(effective_gross_monthly)
    # TODO: verify — for part-time work the minimum base is itself prorated by the
    #        fraction. Here the minimum base is applied to the already part-time-
    #        scaled monthly pay, which is a close but not exact approximation.


def _reta_base_monthly(net_income_monthly: float) -> float:
    """Map monthly NET professional income to the default (minimum) RETA base."""
    inc = max(0.0, net_income_monthly)
    for upper, base in _RETA_BRACKETS:
        if inc <= upper:
            return base
    return _RETA_BRACKETS[-1][1]  # unreachable (last bound is inf)


def _net_annual_employee(effective_gross_monthly: float, income_type: str) -> float:
    """Net annual income for RGSS-covered workers (EmployeeSalary / CivilServant)."""
    social_monthly = _rgss_employee_social_monthly(effective_gross_monthly, income_type)
    social_annual  = social_monthly * _MONTHS
    gross_annual   = effective_gross_monthly * _MONTHS

    # Net work income (before Art. 20 reduction): gross − SS − EUR 2,000 expenses.
    net_work = gross_annual - social_annual - _EMPLOYMENT_OTHER_EXPENSES_ANNUAL
    net_work = max(0.0, net_work)

    reduction      = _work_income_reduction(net_work)
    taxable        = max(0.0, net_work - reduction)

    quota_gross    = _apply_irpf_scale(taxable)
    quota_minimum  = _apply_irpf_scale(_PERSONAL_MINIMUM_ANNUAL)  # personal-minimum credit
    irpf_annual    = max(0.0, quota_gross - quota_minimum)

    return gross_annual - social_annual - irpf_annual


def _net_annual_self_employed(net_income_monthly: float) -> float:
    """
    Net annual income for self-employed (autónomos / RETA).

    `net_income_monthly` is the monthly NET professional income (see CAVEAT 3).
    """
    base_monthly   = _reta_base_monthly(net_income_monthly)
    social_monthly = base_monthly * _RETA_RATE
    social_annual  = social_monthly * _MONTHS
    gross_annual   = net_income_monthly * _MONTHS

    # IRPF net activity income: net − SS − "gastos de difícil justificación" (5 %, cap 2,000).
    after_social   = max(0.0, gross_annual - social_annual)
    hard_expense   = min(after_social * _SE_HARD_EXPENSE_RATE, _SE_HARD_EXPENSE_CAP_ANNUAL)
    taxable        = max(0.0, after_social - hard_expense)
    # NOTE: the Art. 20 work-income reduction does NOT apply to self-employment income.

    quota_gross    = _apply_irpf_scale(taxable)
    quota_minimum  = _apply_irpf_scale(_PERSONAL_MINIMUM_ANNUAL)
    irpf_annual    = max(0.0, quota_gross - quota_minimum)

    return gross_annual - social_annual - irpf_annual


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """
    Compute monthly net take-home income for a Spanish resident in 2025.

    Parameters
    ----------
    gross_monthly    : Monthly gross income in EUR. For EmployeeSalary/CivilServant
                       this is gross salary; for SelfEmployedIncome it is monthly
                       NET professional income (see module CAVEAT 3).
    income_type      : 'EmployeeSalary' | 'CivilServant' | 'SelfEmployedIncome'
                       (case-insensitive).
    fraction_of_time : Part-time factor in (0, 1]. Scales the effective gross
                       before the tax computation. (The task brief called this
                       `fraction`; the codebase uses `fraction_of_time`.)

    Returns
    -------
    float — Monthly net income in EUR, rounded to 2 decimals. Always 0 <= net <=
            effective gross. Returns 0.0 for zero/negative effective gross.

    Raises
    ------
    ValueError — On an unsupported income_type or a fraction_of_time outside (0, 1].
    """
    it = _normalise_type(income_type)

    if not (0.0 < fraction_of_time <= 1.0):
        raise ValueError(
            f"fraction_of_time must be in (0, 1] — got {fraction_of_time}."
        )

    effective_gross = gross_monthly * fraction_of_time
    if effective_gross <= 0.0:
        return 0.0

    if it in _SE_TYPES:
        net_annual = _net_annual_self_employed(effective_gross)
    else:
        net_annual = _net_annual_employee(effective_gross, it)

    net_monthly = net_annual / _MONTHS
    net_monthly = max(0.0, min(net_monthly, effective_gross))  # 0 <= net <= gross
    return round(net_monthly, 2)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer social-contribution rate as a decimal, 2025.

    EmployeeSalary : 0.3057  (common 23.60 + unemployment 5.50 + FOGASA 0.20
                              + training 0.60 + MEI 0.67); AT/EP premium EXCLUDED.
    CivilServant   : 0.2487  (common 23.60 + training 0.60 + MEI 0.67); no
                              unemployment, no FOGASA — see module CAVEAT 2.
    SelfEmployed   : 0.0     (no employer; the autónomo bears the full RETA rate).

    Raises
    ------
    ValueError — On an unsupported income_type.
    """
    it = _normalise_type(income_type)
    if it in _SE_TYPES:
        return 0.0
    if it in _CIVIL_TYPES:
        return round(_ER_RATE_CIVIL, 4)
    return round(_ER_RATE_EMPLOYEE, 4)


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Detailed computation breakdown for a given monthly gross (full-time).

    Provided for transparency, reporting, and unit tests, and to satisfy the
    registry interface contract (tax_engine_registry.get_tax_engine).
    """
    it = _normalise_type(income_type)

    empty = {
        "gross_monthly": gross_monthly, "income_type": income_type,
        "social_monthly": 0.0, "social_annual": 0.0,
        "taxable_annual": 0.0, "irpf_annual": 0.0, "irpf_monthly": 0.0,
        "net_monthly": 0.0, "employer_social_rate": get_employer_social_contribution_rate(it),
        "effective_rate_pct": 0.0,
    }
    if gross_monthly <= 0.0:
        return empty

    gross_annual = gross_monthly * _MONTHS

    if it in _SE_TYPES:
        base_monthly   = _reta_base_monthly(gross_monthly)
        social_monthly = base_monthly * _RETA_RATE
        social_annual  = social_monthly * _MONTHS
        after_social   = max(0.0, gross_annual - social_annual)
        hard_expense   = min(after_social * _SE_HARD_EXPENSE_RATE, _SE_HARD_EXPENSE_CAP_ANNUAL)
        taxable        = max(0.0, after_social - hard_expense)
    else:
        social_monthly = _rgss_employee_social_monthly(gross_monthly, it)
        social_annual  = social_monthly * _MONTHS
        net_work       = max(0.0, gross_annual - social_annual - _EMPLOYMENT_OTHER_EXPENSES_ANNUAL)
        taxable        = max(0.0, net_work - _work_income_reduction(net_work))

    quota_gross   = _apply_irpf_scale(taxable)
    quota_minimum = _apply_irpf_scale(_PERSONAL_MINIMUM_ANNUAL)
    irpf_annual   = max(0.0, quota_gross - quota_minimum)
    net_monthly   = compute_net_monthly(gross_monthly, income_type, 1.0)
    eff_rate      = round((1.0 - net_monthly / gross_monthly) * 100, 2)

    return {
        "gross_monthly":        gross_monthly,
        "income_type":          income_type,
        "social_monthly":       round(social_monthly, 2),
        "social_annual":        round(social_annual, 2),
        "taxable_annual":       round(taxable, 2),
        "irpf_annual":          round(irpf_annual, 2),
        "irpf_monthly":         round(irpf_annual / _MONTHS, 2),
        "net_monthly":          net_monthly,
        "employer_social_rate": get_employer_social_contribution_rate(it),
        "effective_rate_pct":   eff_rate,
    }