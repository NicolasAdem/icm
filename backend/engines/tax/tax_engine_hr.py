"""
tax_engine_hr.py — Croatian Personal Income Tax Engine (tax year 2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (radnici)
    CivilServant        — Public-sector employees (državni službenici i namještenici)
    SelfEmployedIncome  — Self-employed, income-tax payer (obrt "dohodaš")

Croatia adopted the euro on 1 January 2023, so all figures are EUR-native — no
currency conversion is performed.

All parameters reflect the law in force for tax year 2025:
    PIT:                two municipal rates — lower up to EUR 5,000/mo, higher above.
                        Default (no municipal decision) is 20 % / 30 %; this engine
                        defaults to the City of Zagreb 2025 rates (23 % / 33 %).
    Employee pension:   20 % of gross (15 % Pillar I + 5 % Pillar II), capped.
    Employer health:    16.5 % of gross (employer-side only; not in employee net).
    Self-employed:      36.5 % (20 % pension + 16.5 % health) borne by the person,
                        on a prescribed base (min EUR 1,168.70/mo for 2025).
    Personal allowance: EUR 600/month (osnovni osobni odbitak).
    Art. 21a relief:    low-wage pension-base reduction (≤ EUR 1,300 gross).

Legal sources (all in force as of 1 January 2025):
    Zakon o porezu na dohodak (Income Tax Act), consolidated NN 115/16 … 152/24.
    Zakon o doprinosima (Contributions Act), consolidated NN 84/08 … 152/24.
    Naredba o iznosima osnovica za obračun doprinosa … za 2025., NN 137/2024.
    Odluka o visini poreznih stopa … Grada Zagreba, NN 28/2025.
    Uredba o visini minimalne plaće za 2025., NN 124/2024.

Public API (mandatory ICM interface)
------------------------------------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0)      -> float
    get_employer_social_contribution_rate(income_type)                 -> float
    breakdown(gross_monthly, income_type)                              -> dict   (parity helper)
"""

# ── 2025 Croatian tax constants ───────────────────────────────────────────────
# Every value below cites the specific statute/article or official publication.

_MONTHS: int = 12

# --- Personal income tax (porez na dohodak) -----------------------------------
# Two-rate municipal schedule. Lower rate applies to the monthly tax base up to
# the threshold; higher rate to the portion above.
# Threshold: EUR 60,000/year = EUR 5,000/month
#   (Zakon o porezu na dohodak, Art. 19; threshold raised from 50,400 to 60,000
#    by amendment NN 152/2024, Art. 4, effective 1 January 2025).
_PIT_THRESHOLD_MONTHLY: float = 5_000.0          # EUR/month boundary lower↔higher rate

# Municipal rates. Statutory bands (Art. 19.a(2), NN 152/2024):
#   default if no municipal decision .... 20 % / 30 %  (Art. 19.a(5))
#   City of Zagreb 2025 ................. 23 % / 33 %  (NN 28/2025, applied 1 Mar 2025)
# This engine defaults to Zagreb, the most populous unit and the ICM default city.
# To model the national default (used by ~536 of 556 units in 2025), set these to
# 0.20 / 0.30.  # TODO: verify per-municipality if the ICM ever passes a JOPPD code.
_PIT_RATE_LOW: float  = 0.23                     # Zagreb lower rate  (NN 28/2025)
_PIT_RATE_HIGH: float = 0.33                     # Zagreb higher rate (NN 28/2025)

# PIT bracket schedule (monthly tax base, EUR) — derived from the two constants
# above so there is a single source of truth for rates and threshold.
_PIT_BRACKETS: list[tuple[float, float]] = [
    (_PIT_THRESHOLD_MONTHLY, _PIT_RATE_LOW),
    (float("inf"),           _PIT_RATE_HIGH),
]

# Basic personal allowance (osnovni osobni odbitak), monthly.
#   EUR 600/month, raised from 560 by NN 152/2024, effective 1 January 2025
#   (Zakon o porezu na dohodak, Art. 14).  Dependants are NOT modelled — the ICM
#   carries no household data, so only the universal basic allowance is applied.
_PERSONAL_ALLOWANCE_MONTHLY: float = 600.0

# --- Employee social contributions (doprinosi iz plaće) -----------------------
# Pension only; health is employer-side (see below). Total employee rate 20 %.
#   Zakon o doprinosima, Art. 13 — Pillar I 15 % + Pillar II 5 % = 20 %.
_PENSION_RATE_PILLAR_I: float  = 0.15            # generacijska solidarnost
_PENSION_RATE_PILLAR_II: float = 0.05            # individualna kapitalizirana štednja
_PENSION_RATE_EMPLOYEE: float  = _PENSION_RATE_PILLAR_I + _PENSION_RATE_PILLAR_II  # 0.20

# Monthly maximum pension contribution base for 2025.
#   EUR 10,788.00 = average salary 1,798 × coefficient 6 (Naredba NN 137/2024).
_PENSION_MAX_BASE_MONTHLY: float = 10_788.0

# Art. 21a low-wage pension-base relief (Zakon o doprinosima, Art. 21a):
#   gross ≤ 700        → base reduced by a flat 300
#   700 < gross ≤ 1300 → base reduced by 0.5 × (1300 − gross)
#   gross > 1300       → no reduction
_PENSION_RELIEF_FLAT: float        = 300.0       # flat reduction up to lower bound
_PENSION_RELIEF_LOWER_GROSS: float = 700.0       # EUR/month, flat-relief ceiling
_PENSION_RELIEF_UPPER_GROSS: float = 1_300.0     # EUR/month, taper ceiling
_PENSION_RELIEF_TAPER: float       = 0.5         # taper coefficient on (upper − gross)

# --- Employer social contributions (doprinosi na plaću) -----------------------
# Health insurance only, 16.5 %, no ceiling (Zakon o doprinosima, Art. 14(1)).
# Unemployment (1.7 %) and injury (0.5 %) contributions were abolished 1 Jan 2019.
_HEALTH_RATE_EMPLOYER: float = 0.165             # employer health, employee net unaffected

# --- Self-employed social contributions (obrt "dohodaš", main occupation) -----
# The self-employed person bears BOTH pension (20 %) and health (16.5 %) = 36.5 %,
# computed on a prescribed statutory base, not on monthly receipts.
#   Pension 20 %  (Zakon o doprinosima, Art. 13)
#   Health  16.5 % (Zakon o doprinosima, Art. 14)
#   Minimum monthly base 2025: EUR 1,168.70 = 1,798 × coefficient 0.65
#     (Naredba NN 137/2024; HOK 2025 contribution table).
_SE_PENSION_RATE: float        = _PENSION_RATE_EMPLOYEE   # 0.20 (Pillar I 15 % + II 5 %)
_SE_HEALTH_RATE: float         = _HEALTH_RATE_EMPLOYER    # 0.165
_SE_TOTAL_RATE: float          = _SE_PENSION_RATE + _SE_HEALTH_RATE  # 0.365
_SE_MIN_BASE_MONTHLY: float    = 1_168.70                 # prescribed minimum base
# Pension portion shares the EUR 10,788 monthly cap; health is uncapped.

# --- Income type routing ------------------------------------------------------
# Civil servants are taxed and assessed for contributions identically to private
# employees — the Income Tax Act (Art. 21(6)) defines "radnici" to include
# državni službenici i namještenici. So CivilServant routes to the employee path.
_EMPLOYEE_TYPES: frozenset[str] = frozenset({
    "employeesalary",
    "civilservant",
})
_SE_TYPES: frozenset[str] = frozenset({
    "selfemployedincome",
})
_ALL_SUPPORTED: frozenset[str] = _EMPLOYEE_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _apply_pit_brackets(monthly_tax_base: float) -> float:
    """
    Apply the two-rate municipal PIT schedule to a monthly tax base (EUR).

    Returns monthly income tax (EUR). The tax base is the income remaining after
    employee/self-employed contributions and the personal allowance. There is no
    separate prirez (municipal surtax) — it was abolished from 1 January 2024 and
    folded into the municipal PIT rates above.
    """
    if monthly_tax_base <= 0.0:
        return 0.0

    tax  = 0.0
    prev = 0.0
    for upper, rate in _PIT_BRACKETS:
        if monthly_tax_base <= prev:
            break
        band  = min(monthly_tax_base, upper) - prev
        tax  += band * rate
        prev  = upper
    return tax


def _pension_base_after_relief(gross_monthly: float) -> float:
    """
    Apply the Art. 21a low-wage relief to obtain the monthly pension base.

    The base is then capped at the 2025 monthly maximum (EUR 10,788). Relief never
    pushes the base below zero.
    """
    if gross_monthly <= _PENSION_RELIEF_LOWER_GROSS:
        base = gross_monthly - _PENSION_RELIEF_FLAT
    elif gross_monthly <= _PENSION_RELIEF_UPPER_GROSS:
        base = gross_monthly - _PENSION_RELIEF_TAPER * (_PENSION_RELIEF_UPPER_GROSS - gross_monthly)
    else:
        base = gross_monthly

    base = max(0.0, base)
    return min(base, _PENSION_MAX_BASE_MONTHLY)


def _employee_contributions_monthly(gross_monthly: float) -> float:
    """
    Monthly employee social contributions (EUR): 20 % pension on the relieved,
    capped base. Health is employer-side and excluded from the employee's net.
    """
    pension_base = _pension_base_after_relief(gross_monthly)
    return pension_base * _PENSION_RATE_EMPLOYEE


def _self_employed_contributions_monthly(gross_monthly: float) -> float:
    """
    Monthly self-employed social contributions (EUR): 36.5 % on the prescribed
    base. The base is at least the statutory minimum (EUR 1,168.70). The pension
    portion (20 %) is capped at the monthly maximum base; health (16.5 %) is
    uncapped.

    Note: the real obrt regime fixes the base administratively rather than from
    monthly receipts. For a lifetime simulator the base is taken as the greater of
    monthly gross and the statutory minimum, which is the faithful behaviour at and
    above the minimum and a conservative (minimum-floored) estimate below it.
    """
    contrib_base   = max(gross_monthly, _SE_MIN_BASE_MONTHLY)
    pension_base   = min(contrib_base, _PENSION_MAX_BASE_MONTHLY)
    pension        = pension_base * _SE_PENSION_RATE
    health         = contrib_base * _SE_HEALTH_RATE
    return pension + health


def _net_monthly(gross_monthly: float, income_type_lower: str) -> float:
    """
    Core net computation shared by compute_net_monthly and breakdown.

    Net = gross − employee/self-employed contributions − PIT.
    Floored at 0.0 (a self-employed person on the minimum base can owe more in
    contributions than a sub-minimum monthly income).
    Returns EUR, rounded to 2 decimal places.
    """
    if income_type_lower in _SE_TYPES:
        social = _self_employed_contributions_monthly(gross_monthly)
    else:
        social = _employee_contributions_monthly(gross_monthly)

    tax_base    = max(0.0, gross_monthly - social - _PERSONAL_ALLOWANCE_MONTHLY)
    pit         = _apply_pit_brackets(tax_base)
    net_monthly = gross_monthly - social - pit
    return round(max(0.0, net_monthly), 2)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net take-home income for a Croatian resident in 2025.

    Parameters
    ----------
    gross_monthly : Monthly gross income in EUR (before any deductions).
    income_type   : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                    (case-insensitive).
    fraction      : Part-time factor in (0, 1]. Scales the effective gross before
                    tax computation.

    Returns
    -------
    float — Monthly net income in EUR, rounded to 2 decimals. Always 0 ≤ net ≤
            effective gross. Returns 0.0 for zero or negative effective gross.

    Raises
    ------
    ValueError — If income_type is unsupported, or fraction is outside (0, 1].
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_hr only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    if not (0.0 < fraction <= 1.0):
        raise ValueError(f"fraction must be in (0, 1] — got {fraction}.")

    effective_gross = gross_monthly * fraction
    if effective_gross <= 0.0:
        return 0.0

    return _net_monthly(effective_gross, it)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer social contribution rate as a decimal.

    EmployeeSalary / CivilServant : 0.165 (health insurance, Zakon o doprinosima
        Art. 14(1)). Unemployment and injury contributions were abolished 1 Jan 2019.
    SelfEmployedIncome            : 0.0 — a self-employed person has no employer;
        their own contributions (36.5 %) are returned via the net calculation, not
        as an employer-side rate.

    Raises
    ------
    ValueError — If income_type is unsupported.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it in _EMPLOYEE_TYPES:
        return _HEALTH_RATE_EMPLOYER
    if it in _SE_TYPES:
        return 0.0
    raise ValueError(
        f"tax_engine_hr only handles EmployeeSalary, CivilServant, and "
        f"SelfEmployedIncome — got '{income_type}'."
    )


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Detailed monthly tax breakdown — parity with the ICM registry interface and
    the Belgian reference engine. Intended for transparency and unit testing.

    Returns a dict with keys:
        gross_monthly        — input gross income (EUR/month)
        income_type          — income type used
        social_monthly       — employee/self-employed social contributions (EUR/month)
        pension_base         — pension contribution base after Art. 21a relief / SE min
        personal_allowance   — basic personal allowance applied (EUR/month)
        tax_base             — monthly PIT base after contributions and allowance
        pit_monthly          — personal income tax (EUR/month)
        employer_social      — employer-side social contribution (EUR/month)
        net_monthly          — final net income (EUR/month)
        effective_rate_pct   — (gross − net) / gross as a percentage
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_hr only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "social_monthly": 0.0, "pension_base": 0.0,
            "personal_allowance": _PERSONAL_ALLOWANCE_MONTHLY, "tax_base": 0.0,
            "pit_monthly": 0.0, "employer_social": 0.0,
            "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    if it in _SE_TYPES:
        social       = _self_employed_contributions_monthly(gross_monthly)
        pension_base = min(max(gross_monthly, _SE_MIN_BASE_MONTHLY), _PENSION_MAX_BASE_MONTHLY)
        employer     = 0.0
    else:
        social       = _employee_contributions_monthly(gross_monthly)
        pension_base = _pension_base_after_relief(gross_monthly)
        employer     = gross_monthly * _HEALTH_RATE_EMPLOYER

    tax_base    = max(0.0, gross_monthly - social - _PERSONAL_ALLOWANCE_MONTHLY)
    pit         = _apply_pit_brackets(tax_base)
    net_monthly = _net_monthly(gross_monthly, it)
    eff_rate    = round((1.0 - net_monthly / gross_monthly) * 100, 2)

    return {
        "gross_monthly":      round(gross_monthly, 2),
        "income_type":        income_type,
        "social_monthly":     round(social, 2),
        "pension_base":       round(pension_base, 2),
        "personal_allowance": _PERSONAL_ALLOWANCE_MONTHLY,
        "tax_base":           round(tax_base, 2),
        "pit_monthly":        round(pit, 2),
        "employer_social":    round(employer, 2),
        "net_monthly":        net_monthly,
        "effective_rate_pct": eff_rate,
    }