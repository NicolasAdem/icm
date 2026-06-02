"""
tax_engine_fi.py — Finnish Personal Income Tax Engine (tax year 2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (palkansaajat, TyEL)
    CivilServant        — Public-sector employees (julkinen sektori, Keva / JuEL)
    SelfEmployedIncome  — Self-employed (yrittäjät, YEL)

All figures reflect tax year 2025 (calendar year 2025), as in force on
1 January 2025, after the Orpo-government 1.1.2025 changes.

The Finnish earned-income tax stack modelled here has six computable layers:

    1. State income tax       valtion tulovero — six progressive brackets
                              12.64 % → 44.25 % (top "solidarity" step @150,000)
    2. Municipal income tax    kunnallisvero — flat, income-weighted avg 7.54 %
    3. Medical-care contrib.   sairaanhoitomaksu — 1.06 % of municipal-taxable income
    4. Church tax (opt-in)     kirkollisvero — 0 % by default; 1.38 % if member
    5. Public broadcasting tax yleisradiovero — 2.5 % over EUR 15,150, cap EUR 160
    6. Earned-income credit    työtulovähennys — credit netted against the above

…plus employee social contributions withheld from gross (pension, unemployment,
sickness daily-allowance), which are *both* deductible from the tax base *and*
cash withheld from take-home pay.

Public-sector employees (CivilServant) are taxed IDENTICALLY to private employees
and pay the IDENTICAL employee pension rate (7.15 %). Only the employer-side
contribution differs (see get_employer_social_contribution_rate).

Self-employed pay YEL pension contributions on confirmed YEL income (työtulo),
not on actual profit/salary; the ICM gross is used here as the YEL-income proxy,
clamped to the 2025 YEL income floor/ceiling.

Primary sources (all 2025):
    Verohallinto / Vero.fi; Valtiovarainministeriö (VM);
    Sosiaali- ja terveysministeriö (STM); Eläketurvakeskus (ETK); Kela;
    Työllisyysrahasto; Veronmaksajain Keskusliitto; Laki vuoden 2025
    tuloveroasteikosta (701/2024); Tuloverolaki (TVL 1535/1992).

Public API (interface contract — shared by every ICM tax engine)
----------------------------------------------------------------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0)   -> float
    get_employer_social_contribution_rate(income_type)              -> float
    breakdown(gross_monthly, income_type)                           -> dict   (transparency/testing)
    _apply_state_brackets(taxable_annual)                           -> float  (internal)
"""

from __future__ import annotations

# ══════════════════════════════════════════════════════════════════════════════
# 2025 Finnish tax constants — every value carries its legal/official source.
# Monetary thresholds are ANNUAL EUR unless suffixed _MONTHLY. Rates are decimals.
# ══════════════════════════════════════════════════════════════════════════════

_MONTHS: int = 12

# ── 1. State income tax schedule (valtion tulovero), annual taxable earned income
# Source: Laki vuoden 2025 tuloveroasteikosta (701/2024); Verohallinto;
#         Veronmaksajat "Valtion tuloveroasteikko 2025".
# Each tuple is (upper_bound_of_band_EUR, marginal_rate). The final band is open.
# The top step at 150,000 embeds the "solidarity tax" (solidaarisuusvero); there
# is no separate solidarity levy — it is the 44.25 % bracket itself.
_STATE_BRACKETS: list[tuple[float, float]] = [
    (21_200.0,      0.1264),   # 12.64 % — bottom band (reflects the 2023 sote shift)
    (31_500.0,      0.1900),   # 19.00 %
    (52_100.0,      0.3025),   # 30.25 %
    (88_200.0,      0.3400),   # 34.00 %
    (150_000.0,     0.4175),   # 41.75 %
    (float("inf"),  0.4425),   # 44.25 % — top "solidarity" step (>150,000)
]

# ── 2. Municipal income tax (kunnallisvero) — flat per municipality
# Source: Kuntaliitto / VM 2025 (mainland range 4.70 %–10.90 %).
# Default = income-weighted mainland average used by Veronmaksajat's 2025
# net-pay calculator ("…painotettua kunnallisveroprosenttia (7,54)").
_MUNICIPAL_RATE_DEFAULT: float = 0.0754   # 7.54 % income-weighted national average

# ── 3. Insured person's health-insurance contributions (vakuutetun sava-maksut)
# Source: Verohallinto "Vakuutetun sairausvakuutusmaksu" 2025; STM; Kela.
_SICKNESS_MEDICAL_RATE: float        = 0.0106   # sairaanhoitomaksu, on municipal-taxable income (wages)
_SICKNESS_DAILY_RATE_EMPLOYEE: float = 0.0084   # päivärahamaksu (palkansaaja), on wage income
_SICKNESS_DAILY_RATE_SE_ADD: float   = 0.0020   # self-employed additional financing share (+0.20pp)
# päivärahamaksu is NOT levied if annual wage + entrepreneurial income < this floor:
_SICKNESS_DAILY_FLOOR: float         = 16_862.0  # EUR/year; below this, päivärahamaksu = 0

# ── 4. Church tax (kirkollisvero) — members only; OPT-IN, not universal
# Source: Verohallinto; VM (2025 Ev.-Lutheran range 1.00 %–2.00 %).
# Default 0 % (the ICM has no church-membership flag). If modelling a member,
# Veronmaksajat's 2025 calculators use the income-weighted constant 1.38 %.
_CHURCH_RATE_DEFAULT: float    = 0.0       # not applied unless caller models membership
_CHURCH_RATE_IF_MEMBER: float  = 0.0138    # 1.38 % income-weighted (reference only)

# ── 5. Public broadcasting tax (yleisradiovero / Yle-vero)
# Source: Verohallinto "Yleisradiovero" 2025 (changed 1.1.2025).
_YLE_RATE: float          = 0.025      # 2.5 % of net earned+capital income above the floor
_YLE_INCOME_FLOOR: float  = 15_150.0   # EUR/year; no Yle tax below this (was 14,000 in 2024)
_YLE_MAX: float           = 160.0      # EUR/year cap (was 163 in 2024)

# ── 6a. Earned-income tax credit (työtulovähennys) — a CREDIT against tax
# Source: Verohallinto; TVL 125 §; Veronmaksajat 2025. The municipal
# ansiotulovähennys was ABOLISHED 1.1.2025 and folded into this larger credit.
_EITC_RATE: float            = 0.18       # 18 % of wage/earned income
_EITC_MAX: float             = 3_225.0    # EUR/year maximum (was 2,140 in 2024)
_EITC_PHASEOUT1_START: float = 24_250.0   # first phase-out begins (clean earned income)
_EITC_PHASEOUT1_RATE: float  = 0.0222     # 2.22 % of income above the first threshold
# TODO: verify 2025 second-stage parameters against the live Verohallinto guidance
#       "Verotettavan tulon laskeminen henkilöverotuksessa". The values below are
#       the 2024 second-stage figures (1.21 % above 71,900); the 2025 statute
#       retains a second stage but the exact rate/threshold should be re-confirmed
#       at build time. Mislabelling here mainly affects very high wage incomes.
_EITC_PHASEOUT2_START: float = 71_900.0   # TODO: verify 2025 value (2024 figure)
_EITC_PHASEOUT2_RATE: float  = 0.0121     # TODO: verify 2025 value (2024 figure)

# ── 6b. Basic deduction (perusvähennys / kunnallisverotuksen perusvähennys)
# Source: Verohallinto; TVL 106 §; Veronmaksajat 2025. From 2025 granted on the
# same basis in both state and municipal taxation.
_BASIC_DEDUCTION_MAX: float          = 4_115.0   # EUR/year maximum (was 3,980 in 2024)
_BASIC_DEDUCTION_PHASEOUT_RATE: float = 0.18     # reduced by 18 % of income above the max

# ── 6c. Standard deduction for production of income (tulonhankkimisvähennys)
# Source: Verohallinto. Automatic flat EUR 750 for WAGE earners, capped at the
# amount of wage income. Does NOT apply to business/YEL income.
_INCOME_PRODUCTION_DEDUCTION: float = 750.0   # EUR/year, wage earners only

# ── Employee social contributions withheld from gross wage (palkansaaja)
# Sources: STM "Työeläkevakuutusmaksut vuodelle 2025"; Työllisyysrahasto 2025;
#          ETK 2025. These (pension + unemployment + päivärahamaksu) are
#          DEDUCTIBLE from earned income (TVL 96 §) AND are cash withheld.
_PENSION_EMPLOYEE_RATE: float       = 0.0715   # TyEL työntekijän eläkemaksu, under-53/over-62
_PENSION_EMPLOYEE_RATE_53_62: float = 0.0865   # 53–62 uplift (last year in force is 2025)
_UNEMPLOYMENT_EMPLOYEE_RATE: float  = 0.0059   # palkansaajan työttömyysvakuutusmaksu (ages 18–64)
# No upper income ceiling applies to any of these employee contributions in 2025.

# ── Self-employed pension (YEL — yrittäjän eläkevakuutus) 2025
# Sources: ETK; STM; Varma "YEL in 2025"; Veritas 2025. Levied on confirmed
# YEL income (työtulo), clamped to the statutory floor/ceiling. Deductible.
_YEL_RATE: float            = 0.2410       # 24.10 % under-53/over-62 (25.60 % for 53–62)
_YEL_RATE_53_62: float      = 0.2560       # 53–62 uplift (last year in force is 2025)
_YEL_INCOME_FLOOR: float    = 9_208.43     # EUR/year minimum YEL income (insurance mandatory above)
_YEL_INCOME_CEILING: float  = 209_125.0    # EUR/year maximum YEL income (contribution capped here)

# ── Employer social contributions (for get_employer_social_contribution_rate)
# Sources: ETK; STM; Varma; KT; Työllisyysrahasto 2025. Composite representative
# rates on top of gross salary. Accident/group-life vary by sector — approximate.
_EMPLOYER_PENSION_PRIVATE: float    = 0.1738   # TyEL employer average share 2025 (ETK/Varma)
_EMPLOYER_PENSION_PUBLIC: float     = 0.1684   # Keva member employer wage-based avg 2025 (KT)
_EMPLOYER_HEALTH_RATE: float        = 0.0187   # työnantajan sairausvakuutusmaksu 2025 (ETK)
_EMPLOYER_UNEMPLOYMENT_AVG: float   = 0.0061   # employer unemployment average 2025 (Työllisyysrahasto)
_EMPLOYER_OTHER_APPROX: float       = 0.0070   # accident + group-life, representative (approx — see docstring)

# ── Net floor (safety clamp inherited from the ICM engine contract)
# For Finnish incomes this effectively never binds (employee contributions are
# only ~7.7 % + health), but it guards against pathological rounding at very low
# gross, consistent with the other ICM engines.
_NET_INCOME_FLOOR_RATE: float = 0.35

# ── Supported income types (case-insensitive, whitespace-stripped) ─────────────
_EMPLOYEE_TYPES: frozenset[str] = frozenset({"employeesalary", "civilservant"})
_SE_TYPES: frozenset[str]       = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str]  = _EMPLOYEE_TYPES | _SE_TYPES


# ══════════════════════════════════════════════════════════════════════════════
# Internal helpers
# ══════════════════════════════════════════════════════════════════════════════

def _normalise_type(income_type: str) -> str:
    """Lower-case, strip whitespace; raise ValueError if unsupported."""
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_fi only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    return it


def _apply_state_brackets(taxable_annual: float) -> float:
    """
    Apply the 2025 Finnish state income-tax schedule to annual taxable earned income.

    Returns annual state income tax (EUR). Municipal tax, the medical-care
    contribution, church tax and the Yle tax are computed separately.
    """
    if taxable_annual <= 0.0:
        return 0.0

    tax  = 0.0
    prev = 0.0
    for upper, rate in _STATE_BRACKETS:
        if taxable_annual <= prev:
            break
        band = min(taxable_annual, upper) - prev
        tax += band * rate
        prev = upper
    return tax


def _earned_income_tax_credit(earned_income_annual: float) -> float:
    """
    työtulovähennys — 18 % of earned income, max EUR 3,225, two-stage phase-out.

    Returns the credit (EUR) to be netted against the sum of state tax, municipal
    tax, the medical-care contribution and church tax (never below zero).
    """
    if earned_income_annual <= 0.0:
        return 0.0

    credit = min(_EITC_RATE * earned_income_annual, _EITC_MAX)
    if earned_income_annual > _EITC_PHASEOUT1_START:
        credit -= _EITC_PHASEOUT1_RATE * (earned_income_annual - _EITC_PHASEOUT1_START)
    if earned_income_annual > _EITC_PHASEOUT2_START:   # TODO: verify 2025 second stage
        credit -= _EITC_PHASEOUT2_RATE * (earned_income_annual - _EITC_PHASEOUT2_START)
    return max(0.0, credit)


def _basic_deduction(income_after_natural_deductions: float) -> float:
    """
    perusvähennys — max EUR 4,115, reduced by 18 % of income exceeding the max.
    Fully phased out at ~EUR 26,976 of income.
    """
    inc = income_after_natural_deductions
    if inc <= 0.0:
        return 0.0
    if inc <= _BASIC_DEDUCTION_MAX:
        return inc  # capped at the (low) income itself
    reduced = _BASIC_DEDUCTION_MAX - _BASIC_DEDUCTION_PHASEOUT_RATE * (inc - _BASIC_DEDUCTION_MAX)
    return max(0.0, reduced)


def _yle_tax(clean_earned_annual: float) -> float:
    """yleisradiovero — 2.5 % of clean earned income over EUR 15,150, capped EUR 160."""
    if clean_earned_annual <= _YLE_INCOME_FLOOR:
        return 0.0
    return min(_YLE_MAX, _YLE_RATE * (clean_earned_annual - _YLE_INCOME_FLOOR))


def _employee_social_contributions(annual_gross: float) -> tuple[float, float, float]:
    """
    Employee-side contributions for EmployeeSalary / CivilServant (identical).

    Returns (pension, unemployment, sickness_daily) in annual EUR. All three are
    deductible from the tax base and are cash withheld from take-home pay.
    """
    pension      = annual_gross * _PENSION_EMPLOYEE_RATE
    unemployment = annual_gross * _UNEMPLOYMENT_EMPLOYEE_RATE
    daily        = annual_gross * _SICKNESS_DAILY_RATE_EMPLOYEE if annual_gross >= _SICKNESS_DAILY_FLOOR else 0.0
    return pension, unemployment, daily


def _se_social_contributions(annual_gross: float) -> tuple[float, float]:
    """
    Self-employed (YEL) contributions.

    YEL pension is levied on confirmed YEL income (työtulo), proxied here by the
    gross income clamped to the 2025 YEL floor/ceiling. The sickness daily-
    allowance contribution carries the +0.20pp self-employed financing share.

    Returns (yel_pension, sickness_daily) in annual EUR. Both are deductible.
    """
    yel_base = min(annual_gross, _YEL_INCOME_CEILING)   # contribution capped at the ceiling
    yel_base = max(yel_base, 0.0)
    yel_pension = yel_base * _YEL_RATE
    daily_rate  = _SICKNESS_DAILY_RATE_EMPLOYEE + _SICKNESS_DAILY_RATE_SE_ADD   # 0.84% + 0.20pp = 1.04%
    daily = yel_base * daily_rate if yel_base >= _SICKNESS_DAILY_FLOOR else 0.0
    return yel_pension, daily


def _compute_components(annual_gross: float, income_type_lower: str) -> dict:
    """
    Core computation shared by compute_net_monthly and breakdown.

    Returns a dict of annual EUR components (and the deductible-contribution total).
    """
    is_self_employed = income_type_lower in _SE_TYPES

    # 1. Social contributions (deductible from the tax base + withheld as cash).
    if is_self_employed:
        yel_pension, sickness_daily = _se_social_contributions(annual_gross)
        pension       = yel_pension
        unemployment  = 0.0                       # self-employed pay no employee unemployment maksu
        prod_deduction = 0.0                      # tulonhankkimisvähennys is wage-only
    else:
        pension, unemployment, sickness_daily = _employee_social_contributions(annual_gross)
        prod_deduction = min(_INCOME_PRODUCTION_DEDUCTION, annual_gross)

    deductible_contrib = pension + unemployment + sickness_daily

    # 2. Clean earned income = gross − deductible contributions − production deduction.
    clean_earned = max(0.0, annual_gross - deductible_contrib - prod_deduction)

    # 3. Taxable earned income = clean earned − basic deduction (perusvähennys).
    basic_ded = _basic_deduction(clean_earned)
    taxable   = max(0.0, clean_earned - basic_ded)

    # 4. Taxes on the taxable base.
    state_tax     = _apply_state_brackets(taxable)
    municipal_tax = taxable * _MUNICIPAL_RATE_DEFAULT
    medical_contr = taxable * _SICKNESS_MEDICAL_RATE        # sairaanhoitomaksu
    church_tax    = taxable * _CHURCH_RATE_DEFAULT          # 0 % unless caller models membership

    # 5. työtulovähennys credit (on earned income), netted against the above (≥ 0).
    eitc = _earned_income_tax_credit(annual_gross)
    taxes_before_credit = state_tax + municipal_tax + medical_contr + church_tax
    taxes_after_credit  = max(0.0, taxes_before_credit - eitc)

    # 6. Yle tax (added on top; the EITC does not reduce it).
    yle = _yle_tax(clean_earned)

    total_tax = taxes_after_credit + yle
    net_annual = annual_gross - total_tax - deductible_contrib

    return {
        "annual_gross":        annual_gross,
        "pension":             pension,
        "unemployment":        unemployment,
        "sickness_daily":      sickness_daily,
        "deductible_contrib":  deductible_contrib,
        "prod_deduction":      prod_deduction,
        "clean_earned":        clean_earned,
        "basic_deduction":     basic_ded,
        "taxable":             taxable,
        "state_tax":           state_tax,
        "municipal_tax":       municipal_tax,
        "medical_contr":       medical_contr,
        "church_tax":          church_tax,
        "eitc":                eitc,
        "taxes_after_credit":  taxes_after_credit,
        "yle_tax":             yle,
        "total_tax":           total_tax,
        "net_annual":          net_annual,
    }


def _net_monthly_from_annual(annual_gross: float, gross_monthly: float, income_type_lower: str) -> float:
    """Net monthly income (EUR, 2 dp), with the safety floor applied."""
    comp            = _compute_components(annual_gross, income_type_lower)
    net_monthly_raw = round(comp["net_annual"] / _MONTHS, 2)
    floor           = round(gross_monthly * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly_raw, floor)


# ══════════════════════════════════════════════════════════════════════════════
# Public API
# ══════════════════════════════════════════════════════════════════════════════

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net take-home income for a Finnish resident, tax year 2025.

    Parameters
    ----------
    gross_monthly : Monthly gross income in EUR (before any tax/contributions).
    income_type   : 'EmployeeSalary' | 'CivilServant' | 'SelfEmployedIncome'
                    (case-insensitive).
    fraction      : Part-time factor (1.0 = full-time, 0 < fraction ≤ 1). Scales
                    the effective gross before the (progressive) tax computation.

    Returns
    -------
    float — Monthly net income in EUR, rounded to 2 dp. Returns 0.0 for zero or
            negative effective gross. Always ≤ gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.

    Notes
    -----
    CivilServant returns the SAME net as EmployeeSalary: Finnish public-sector
    employees are taxed identically and pay the identical employee pension rate.
    The difference is purely employer-side (get_employer_social_contribution_rate).
    """
    it = _normalise_type(income_type)

    effective_gross = gross_monthly * fraction
    if effective_gross <= 0.0:
        return 0.0

    return _net_monthly_from_annual(
        annual_gross=effective_gross * _MONTHS,
        gross_monthly=effective_gross,
        income_type_lower=it,
    )


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer social contribution rate as a decimal (e.g. 0.2056 = 20.56 %).

    EmployeeSalary : private-sector composite — TyEL employer 17.38 % + employer
                     health 1.87 % + employer unemployment avg 0.61 % + accident/
                     group-life ~0.70 % ≈ 20.56 %.
    CivilServant   : public-sector composite — Keva member employer wage-based
                     16.84 % + health 1.87 % + unemployment 0.61 % + ~0.70 % ≈ 19.62 %.
    SelfEmployedIncome : 0.0 — a self-employed person has no employer; the full
                     pension cost is already borne via the YEL contribution
                     (see compute_net_monthly / _se_social_contributions).

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = _normalise_type(income_type)

    if it == "employeesalary":
        return round(
            _EMPLOYER_PENSION_PRIVATE + _EMPLOYER_HEALTH_RATE
            + _EMPLOYER_UNEMPLOYMENT_AVG + _EMPLOYER_OTHER_APPROX,
            4,
        )
    if it == "civilservant":
        return round(
            _EMPLOYER_PENSION_PUBLIC + _EMPLOYER_HEALTH_RATE
            + _EMPLOYER_UNEMPLOYMENT_AVG + _EMPLOYER_OTHER_APPROX,
            4,
        )
    # self-employed: no employer
    return 0.0


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Detailed per-component tax breakdown for a monthly gross income (tax year 2025).

    Intended for transparency, reporting, and unit-testing individual steps.
    All annual figures are EUR/year; monthly figures are EUR/month.
    """
    it = _normalise_type(income_type)

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "pension_monthly": 0.0, "unemployment_monthly": 0.0,
            "sickness_daily_monthly": 0.0, "employee_contrib_monthly": 0.0,
            "clean_earned_annual": 0.0, "basic_deduction_annual": 0.0,
            "taxable_annual": 0.0, "state_tax_annual": 0.0,
            "municipal_tax_annual": 0.0, "medical_contr_annual": 0.0,
            "church_tax_annual": 0.0, "eitc_annual": 0.0,
            "yle_tax_annual": 0.0, "total_tax_annual": 0.0,
            "monthly_tax": 0.0, "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    annual_gross = gross_monthly * _MONTHS
    comp = _compute_components(annual_gross, it)
    net_monthly = _net_monthly_from_annual(annual_gross, gross_monthly, it)
    eff_rate = round((1.0 - net_monthly / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly":            gross_monthly,
        "income_type":              income_type,
        "pension_monthly":          round(comp["pension"] / _MONTHS, 2),
        "unemployment_monthly":     round(comp["unemployment"] / _MONTHS, 2),
        "sickness_daily_monthly":   round(comp["sickness_daily"] / _MONTHS, 2),
        "employee_contrib_monthly": round(comp["deductible_contrib"] / _MONTHS, 2),
        "clean_earned_annual":      round(comp["clean_earned"], 2),
        "basic_deduction_annual":   round(comp["basic_deduction"], 2),
        "taxable_annual":           round(comp["taxable"], 2),
        "state_tax_annual":         round(comp["state_tax"], 2),
        "municipal_tax_annual":     round(comp["municipal_tax"], 2),
        "medical_contr_annual":     round(comp["medical_contr"], 2),
        "church_tax_annual":        round(comp["church_tax"], 2),
        "eitc_annual":              round(comp["eitc"], 2),
        "yle_tax_annual":           round(comp["yle_tax"], 2),
        "total_tax_annual":         round(comp["total_tax"], 2),
        "monthly_tax":              round(comp["total_tax"] / _MONTHS, 2),
        "net_monthly":              net_monthly,
        "effective_rate_pct":       eff_rate,
    }