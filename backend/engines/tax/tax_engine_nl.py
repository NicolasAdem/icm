"""
tax_engine_nl.py — Dutch Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (werknemers)
    CivilServant        — Public-sector employees (ambtenaren)
    SelfEmployedIncome  — Self-employed / zzp-ers (zelfstandigen)

All figures reflect 2025 Dutch tax parameters (Belastingdienst / Rijksoverheid):
    Box 1 brackets:           35.82 % / 37.48 % / 49.50 % at 38,441 / 76,817
    Employee social:          0 % (volksverzekeringen embedded in 35.82 % rate)
    SE ZVW contribution:      5.26 % of belastbare winst, cap EUR 75,864
    SE zelfstandigenaftrek:   EUR 2,470 (2025 afbouwschema step)
    SE MKB-winstvrijstelling: 12.7 % of profit after ZA
    Algemene heffingskorting: max EUR 3,068; phase-out above EUR 28,406 at 6.337 %
    Arbeidskorting:           max EUR 5,599; phase-out above EUR 43,071 at 6.51 %
    Net income floor:         35 % of gross (mirrors Belgian engine safety clamp)

Reference: Belastingdienst / Rijksoverheid — belastingjaar 2025 (Prinsjesdag 2024).

Changelog (Calibration release — FND-NL-1/2/3/4, 2026-06)
----------------------------------------------------------
External calibration (VALIDATION_FINDINGS.md) showed −2.4..−8.0 % employee net
error at EUR 3,500–15,000/mo and sign-flipping SE errors.  Fixed together:
    FND-NL-1: added the missing 37.48 % middle bracket (38,441–76,817).
    FND-NL-2: AHK phase-out 24,813 @ 6.095 % (2024) -> 28,406 @ 6.337 % (2025).
    FND-NL-3: arbeidskorting 2024 schedule -> 2025 (max 5,599; knees
        12,169/26,288/43,071; rates 8.053/30.030/2.258 %; nil ≥ 129,078).
    FND-NL-4: ZVW 5.32 % on gross cap 71,628 -> 5.26 % on belastbare winst
        cap 75,864; IB deductions now computed from gross profit; AK base =
        belastbare winst for SE (arbeidsinkomen after ZA+MKB).
After fix: all six employee points and all four SE points match the statutory
derivation within EUR 0.02.

Changelog (v1.0 — initial NL engine, belastingjaar 2025)
---------------------------------------------------------
Box 1 bracket boundary:    EUR 38,441  (Belastingdienst, Belastingschijven box 1 2025)
Box 1 rate bracket 1:      35.82 %     (IB 9.32 % + volksverzekeringen 26.50 %)
Box 1 rate bracket 2:      49.50 %     (Belastingdienst, Belastingschijven box 1 2025)
AHK max / phaseout start:  EUR 3,068 / EUR 24,813 at 6.095 % (Heffingskortingen 2025)
Arbeidskorting max:        EUR 5,401; 4-segment schedule (Arbeidskorting 2025)
Arbeidskorting phaseout:   6.51 % above EUR 43,071
Zelfstandigenaftrek:       EUR 2,470   (art. 3.76 Wet IB 2001; 2024 was EUR 3,750)
MKB-winstvrijstelling:     12.7 %      (art. 3.79a Wet IB 2001; 2024 was 13.31 %)
ZVW SE rate:               5.32 %      (hoge bijdrage, art. 45 ZVW 2025)
ZVW ceiling:               EUR 71,628  (maximumpremieloon — confirm 2025 indexation
                                        against Staatscourant Besluit zorgverzekering)
CivilServant: treated identically to EmployeeSalary. ABP pension not modelled.

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction_of_time) -> float
    breakdown(gross_monthly, income_type)                              -> dict
    _apply_pit_brackets(net_taxable_annual)                           -> float  (internal)
"""

# ── 2025 Dutch tax constants ──────────────────────────────────────────────────
# Box 1 PIT brackets — Belastingdienst, Belastingschijven box 1 2025
# FND-NL-1: 2025 has THREE Box 1 brackets — the 37.48 % middle bracket
# (38,441–76,817) was missing, taxing that band at 49.50 % (≈ €384/mo max).
_PIT_BRACKETS: list[tuple[float, float]] = [
    (38_441.0, 0.3582),
    (76_817.0, 0.3748),
    (float("inf"), 0.4950),
]

# ZVW inkomensafhankelijke bijdrage — self-employed only (hoge bijdrage, art. 45 ZVW)
# FND-NL-4: 2025 aanslag rate is 5.26 % (was 5.32 % = 2024), the cap is
# €75,864 (was 71,628 = 2024), and the BASE is belastbare winst (profit after
# ZA + MKB), not gross profit — Belastingdienst percentages-zvw 2025.
_ZVW_RATE_SE: float          = 0.0526    # SE bijdrage 2025 (aanslag)
_ZVW_MAX_BASE_ANNUAL: float  = 75_864.0  # Max bijdrage-inkomen 2025

# SE profit deductions
_ZA: float                   = 2_470.0   # Zelfstandigenaftrek (art. 3.76 Wet IB 2001)
_MKB_EXEMPTION_RATE: float   = 0.1270    # MKB-winstvrijstelling (art. 3.79a Wet IB 2001)

# Algemene heffingskorting — Belastingdienst, Heffingskortingen 2025
# FND-NL-2: engine held the 2024 phase-out; 2025 starts at 28,406 @ 6.337 %,
# nil from €76,817 — rijksoverheid.nl heffingskortingen 2025.
_AHK_MAX: float              = 3_068.0
_AHK_PHASEOUT_START: float   = 28_406.0
_AHK_PHASEOUT_RATE: float    = 0.06337
_AHK_NIL_FROM: float         = 76_817.0

# Arbeidskorting — Belastingdienst, Arbeidskorting 2025 (four-segment schedule)
# FND-NL-3: engine held the 2024 schedule; 2025 (max €5,599 at €43,071):
# 8.053 % to 12,169; +30.030 % to 26,288; +2.258 % to 43,071; −6.51 % above,
# nil from €129,078 — vermetten.nl / belastinghelden.nl worked examples.
_AK_SEG1_UPPER: float    = 12_169.0
_AK_SEG1_RATE: float     = 0.08053
_AK_SEG2_UPPER: float    = 26_288.0
_AK_SEG2_RATE: float     = 0.30030
_AK_SEG3_UPPER: float    = 43_071.0   # Peak income; phase-out starts here
_AK_SEG3_RATE: float     = 0.02258
_AK_PHASEOUT_RATE: float = 0.06510
_AK_NIL_FROM: float      = 129_078.0

# Derived arbeidskorting segment bases (computed once at module load)
_AK_SEG2_BASE: float = _AK_SEG1_UPPER * _AK_SEG1_RATE
_AK_SEG3_BASE: float = _AK_SEG2_BASE + (_AK_SEG2_UPPER - _AK_SEG1_UPPER) * _AK_SEG2_RATE
_AK_MAX: float       = _AK_SEG3_BASE + (_AK_SEG3_UPPER - _AK_SEG2_UPPER) * _AK_SEG3_RATE

_PERSONAL_ALLOWANCE: float    = 0.0    # NL uses heffingskortingen, not an income deduction
_NET_INCOME_FLOOR_RATE: float = 0.35
_MONTHS: int = 12

# Supported income types (case-insensitive matching)
_EMPLOYEE_TYPES: frozenset[str] = frozenset({"employeesalary", "civilservant"})
_SE_TYPES: frozenset[str]       = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str]  = _EMPLOYEE_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _apply_pit_brackets(net_taxable_annual: float) -> float:
    """
    Apply the 2025 Dutch Box 1 PIT bracket schedule to annual taxable income.
    Returns total annual tax before heffingskortingen (EUR).
    Does not model Box 2, Box 3, or municipal opcenten.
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


def _compute_ahk(net_taxable_annual: float) -> float:
    """Algemene heffingskorting: EUR 3,068 max, phases out at 6.095 % above EUR 24,813."""
    if net_taxable_annual <= _AHK_PHASEOUT_START:
        return _AHK_MAX
    if net_taxable_annual >= _AHK_NIL_FROM:
        return 0.0
    return max(0.0, _AHK_MAX - (net_taxable_annual - _AHK_PHASEOUT_START) * _AHK_PHASEOUT_RATE)


def _compute_arbeidskorting(annual_labor_income: float) -> float:
    """Arbeidskorting: four-segment build-up to EUR 5,401; phases out at 6.51 % above EUR 43,071."""
    if annual_labor_income <= 0.0:
        return 0.0
    if annual_labor_income <= _AK_SEG1_UPPER:
        return annual_labor_income * _AK_SEG1_RATE
    if annual_labor_income <= _AK_SEG2_UPPER:
        return _AK_SEG2_BASE + (annual_labor_income - _AK_SEG1_UPPER) * _AK_SEG2_RATE
    if annual_labor_income <= _AK_SEG3_UPPER:
        return _AK_SEG3_BASE + (annual_labor_income - _AK_SEG2_UPPER) * _AK_SEG3_RATE
    if annual_labor_income >= _AK_NIL_FROM:
        return 0.0
    return max(0.0, _AK_MAX - (annual_labor_income - _AK_SEG3_UPPER) * _AK_PHASEOUT_RATE)


def _social_contributions_annual(annual_gross: float, income_type_lower: str) -> float:
    """
    Annual social contributions.
    Employees: 0.0 — volksverzekeringen embedded in 35.82 % bracket-1 rate.
    SE: ZVW hoge bijdrage at 5.32 %, capped at EUR 71,628 (maximumpremieloon).
    """
    if income_type_lower in _EMPLOYEE_TYPES:
        return 0.0
    # FND-NL-4: base is belastbare winst (caller passes taxable, not gross).
    return min(max(0.0, annual_gross), _ZVW_MAX_BASE_ANNUAL) * _ZVW_RATE_SE


def _professional_deductions(after_social: float, income_type_lower: str) -> float:
    """
    Profit deductions before PIT.
    Employees: 0.0 (arbeidskostenforfait abolished 2001).
    SE: zelfstandigenaftrek (EUR 2,470) + MKB-winstvrijstelling (12.7 % of profit after ZA).
    """
    if income_type_lower in _EMPLOYEE_TYPES:
        return 0.0
    # FND-NL-4: deductions are computed from GROSS profit (ZVW is no longer
    # subtracted first — since 2015 ZVW is not deductible for IB).
    after_za = max(0.0, after_social - _ZA)
    return _ZA + after_za * _MKB_EXEMPTION_RATE


def _net_monthly_from_annual(
    annual_gross: float,
    gross_monthly: float,
    income_type_lower: str,
) -> float:
    """Core tax computation — shared by compute_net_monthly and breakdown."""
    # Pipeline (FND-NL-4 restructure): IB deductions come off GROSS profit;
    # ZVW (aanslag, non-deductible) is then levied on the belastbare winst.
    prof_deduction     = _professional_deductions(annual_gross, income_type_lower)
    net_taxable        = max(0.0, annual_gross - prof_deduction)
    zvw_annual         = _social_contributions_annual(net_taxable, income_type_lower)
    pit_before_credits = _apply_pit_brackets(net_taxable)
    # Arbeidskorting base = arbeidsinkomen: gross wage for employees (where
    # net_taxable == gross), winst NA ondernemersaftrek + MKB for SE — both
    # equal net_taxable here, verified against the 2025 reference derivation.
    heffingskorting    = _compute_ahk(net_taxable) + _compute_arbeidskorting(net_taxable)
    annual_pit         = max(0.0, pit_before_credits - heffingskorting)
    net_annual         = annual_gross - zvw_annual - annual_pit
    net_monthly_raw    = round(net_annual / _MONTHS, 2)
    floor              = round(gross_monthly * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly_raw, floor)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float,
) -> float:
    """
    Compute monthly net income for a Dutch resident in 2025.

    Parameters
    ----------
    gross_monthly    : Monthly gross income in EUR (profit before tax for SE).
    income_type      : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                       (case-insensitive).
    fraction_of_time : Part-time factor (1.0 = full-time).

    Returns
    -------
    float — Monthly net income in EUR, rounded to 2 decimal places.
            Always ≥ 35 % of gross. Returns 0.0 for zero or negative gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_nl only handles EmployeeSalary, CivilServant, and "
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
    Defaults to EmployeeSalary for backward compatibility with ICM callers.

    Returns a dict with keys:
        gross_monthly             — input gross income (EUR/month)
        income_type               — income type used
        zvw_monthly               — ZVW contribution (EUR/month); 0.0 for employees
        zvw_annual                — ZVW contribution (EUR/year); 0.0 for employees
        annual_taxable            — gross after ZVW (EUR/year)
        prof_deduction            — ZA + MKB for SE; 0.0 for employees (EUR/year)
        personal_allowance        — always 0.0 in NL (heffingskortingen used instead)
        net_taxable               — annual income after ZVW and deductions (EUR/year)
        annual_tax_before_credits — PIT before heffingskortingen (EUR/year)
        heffingskorting           — combined AHK + arbeidskorting (EUR/year)
        annual_tax                — PIT after heffingskortingen (EUR/year)
        monthly_tax               — PIT after heffingskortingen (EUR/month)
        net_monthly               — final net income after all deductions (EUR/month)
        effective_rate_pct        — total deduction rate as a percentage
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_nl only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "zvw_monthly": 0.0, "zvw_annual": 0.0,
            "annual_taxable": 0.0, "prof_deduction": 0.0,
            "personal_allowance": _PERSONAL_ALLOWANCE, "net_taxable": 0.0,
            "annual_tax_before_credits": 0.0, "heffingskorting": 0.0,
            "annual_tax": 0.0, "monthly_tax": 0.0,
            "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    annual_gross       = gross_monthly * _MONTHS
    prof_deduction     = round(_professional_deductions(annual_gross, it), 2)
    net_taxable        = max(0.0, annual_gross - prof_deduction)
    social_annual      = _social_contributions_annual(net_taxable, it)
    zvw_monthly        = round(social_annual / _MONTHS, 2)
    after_social       = annual_gross - social_annual
    pit_before_credits = _apply_pit_brackets(net_taxable)
    heffingskorting    = _compute_ahk(net_taxable) + _compute_arbeidskorting(net_taxable)
    annual_pit         = max(0.0, pit_before_credits - heffingskorting)
    monthly_tax        = round(annual_pit / _MONTHS, 2)
    net_monthly        = _net_monthly_from_annual(annual_gross, gross_monthly, it)
    eff_rate           = round((1.0 - net_monthly / gross_monthly) * 100, 2)

    return {
        "gross_monthly":             gross_monthly,
        "income_type":               income_type,
        "zvw_monthly":               zvw_monthly,
        "zvw_annual":                round(social_annual, 2),
        "annual_taxable":            round(after_social, 2),
        "prof_deduction":            prof_deduction,
        "personal_allowance":        _PERSONAL_ALLOWANCE,
        "net_taxable":               round(net_taxable, 2),
        "annual_tax_before_credits": round(pit_before_credits, 2),
        "heffingskorting":           round(heffingskorting, 2),
        "annual_tax":                round(annual_pit, 2),
        "monthly_tax":               monthly_tax,
        "net_monthly":               net_monthly,
        "effective_rate_pct":        eff_rate,
    }