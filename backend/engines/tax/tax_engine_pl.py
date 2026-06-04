"""
tax_engine_pl.py — Polish Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (pracownicy)
    CivilServant        — Public-sector employees (urzędnicy / pracownicy budżetówki)
    SelfEmployedIncome  — Self-employed sole traders (działalność gospodarcza)

All figures reflect Poland's *income year 2025* parameters, in force as of
1 January 2025.  Every constant carries an inline citation to the governing
statute or official announcement.

Reference law
-------------
    PIT scale / brackets / tax-free amount      Ustawa z dnia 26.07.1991 o PIT,
                                                art. 27 (consolidated text
                                                Dz.U. 2025 poz. 163).
    Solidarity levy (danina solidarnościowa)    art. 30h–30i PIT Act.
    Employee deductible costs (koszty)          art. 22 ust. 2 PIT Act.
    ZUS social-insurance rates & 30× cap        Ustawa z dnia 13.10.1998 o
                                                systemie ubezpieczeń społecznych;
                                                30× cap M.P. 2024 poz. 1051.
    Health contribution (składka zdrowotna)     Ustawa z dnia 27.08.2004 o
                                                świadczeniach opieki zdrowotnej.
    Minimum wage 2025 (PLN 4,666)               Rozp. RM z 12.09.2024,
                                                Dz.U. 2024 poz. 1362.
    Flat-tax health-deduction cap (PLN 12,900)  Obwieszczenie MF z 17.12.2024,
                                                M.P. 2024 poz. 1084.

Currency model
--------------
Polish tax law is denominated in PLN; the ICM operates in EUR-monthly.  This
engine keeps every legal threshold in its **native PLN** value (so the figures
remain directly auditable against the statute) and converts EUR→PLN on input
and PLN→EUR on output through a single FX constant.  See _PLN_PER_EUR.

Interface contract (ICM standard, identical signature to every other engine)
---------------------------------------------------------------------------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0)   -> float
    get_employer_social_contribution_rate(income_type)             -> float

`breakdown(gross_monthly, income_type)` is also provided as a transparency /
unit-testing helper (mirrors tax_engine_be.breakdown); it is not part of the
two-function contract but is convenient for reporting and regression anchors.

Modelling notes & simplifications
---------------------------------
  * EmployeeSalary and CivilServant are computed identically: ordinary public
    employees in Poland are subject to the same PIT scale and the same ZUS
    rules as private employees (only uniformed services / judges differ, which
    is out of scope).  The two types are kept distinct in the public API for
    interface parity with the rest of the ICM.
  * SelfEmployedIncome uses the *scale* (skala) basis by default — the flat 19%
    (podatek liniowy) and lump-sum (ryczałt) regimes are taxpayer elections the
    ICM cannot infer.  Standard "duży ZUS" social contributions are a *fixed
    declared monthly amount* (not a percentage of income), which is the defining
    structural difference from employees.
  * The "middle-class relief" (ulga dla klasy średniej) was abolished from
    1 July 2022 and is intentionally NOT implemented.
  * Means-tested / opt-in reliefs (joint filing, child relief, IP-Box, etc.)
    require personal data the ICM does not have and are NOT implemented.
"""

# Currency this engine computes in. The simulator reads this and applies
# EUR<->PLN conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "PLN"


# ── Currency conversion ───────────────────────────────────────────────────────
# The ICM works in EUR-monthly; Polish law is in PLN.  Convert at the boundary.
# TODO: verify — PLN/EUR floats daily; this is a representative 2025 average.
#       NBP fixing ranged roughly 4.23–4.34 PLN/EUR through 2025.  A production
#       deployment should source a dated FX rate (e.g. NBP table A) rather than
#       hard-coding it.  Recorded rate date: nominal CY2025 average.
_PLN_PER_EUR: float = 4.28              # EUR 1 = PLN 4.28 (TODO: verify / source dated rate)

_MONTHS: int = 12


# ── PIT scale — art. 27 PIT Act (Dz.U. 2025 poz. 163) ─────────────────────────
_PIT_RATE_1: float            = 0.12         # 12% on the first bracket
_PIT_RATE_2: float            = 0.32         # 32% on income above the threshold
_PIT_BRACKET_THRESHOLD: float = 120_000.0    # PLN/year — boundary between 12% and 32%
_PIT_TAX_REDUCING_AMOUNT: float = 3_600.0    # PLN/year — kwota zmniejszająca podatek
                                             #   (= 30,000 kwota wolna × 12%); art. 27 ust. 1a–1b

# Solidarity levy — danina solidarnościowa, art. 30h PIT Act
_SOLIDARITY_RATE: float       = 0.04         # 4% surcharge
_SOLIDARITY_THRESHOLD: float  = 1_000_000.0  # PLN/year — on the surplus above this

# ── Employee social-insurance (ZUS) — Ustawa o systemie ubezpieczeń społ. ─────
_ZUS_EMP_PENSION: float       = 0.0976       # emerytalne, employee share
_ZUS_EMP_DISABILITY: float    = 0.0150       # rentowe, employee share
_ZUS_EMP_SICKNESS: float      = 0.0245       # chorobowe, employee (uncapped)
# Combined employee ZUS social rate = 13.71%.

# 30× cap (roczne ograniczenie / "30-krotność") — M.P. 2024 poz. 1051.
# Pension + disability are collected only until the cumulative annual base
# reaches this ceiling; sickness, accident and health remain uncapped.
_ZUS_ANNUAL_BASE_CAP: float   = 260_190.0    # PLN/year = 30 × 8,673 projected avg wage
_PROJECTED_AVG_WAGE: float    = 8_673.0      # PLN/month — basis for the 30× cap (M.P. 2024 poz. 1051)

# Health contribution — Ustawa z 27.08.2004 o świadczeniach opieki zdrowotnej.
_HEALTH_RATE_EMPLOYEE: float  = 0.09         # 9% of (gross − social); NOT PIT-deductible since 2022

# ── Employer social-insurance (ZUS) — employer-financed share ─────────────────
_ZUS_ER_PENSION: float        = 0.0976       # emerytalne, employer share
_ZUS_ER_DISABILITY: float     = 0.0650       # rentowe, employer share
_ZUS_ER_ACCIDENT: float       = 0.0167       # wypadkowe — DEFAULT for payers ≤9 insured
                                             #   (statutory range 0.67%–3.33%).
                                             # TODO: verify — ZUS materials quote 1.67% "to 31.03.2025";
                                             #       confirm continuity Apr–Dec 2025 / per-employer rate.
_ZUS_ER_LABOUR_FUND: float    = 0.0245       # Fundusz Pracy + Fundusz Solidarnościowy (1.00% + 1.45%)
_ZUS_ER_FGSP: float           = 0.0010       # Fundusz Gwarantowanych Świadczeń Pracowniczych (0.10%)
# Representative employer total (with default accident) = 20.48% of gross.

# ── Employee deductible costs (koszty uzyskania przychodu) — art. 22 ust. 2 ──
_EMPLOYEE_COSTS_MONTHLY: float = 250.0       # PLN/month — basic, single employer, same locality
_EMPLOYEE_COSTS_ANNUAL: float  = 3_000.0     # PLN/year  — 12 × 250 (basic standard)

# ── Self-employed ("duży ZUS") 2025 — fixed declared monthly amounts ──────────
# Standard (non-preferential) basis = 60% × 8,673 = PLN 5,203.80; the resulting
# social contributions are a FIXED monthly amount, independent of actual income.
_SE_SOCIAL_MONTHLY: float     = 1_773.96     # PLN/month — pension+disability+sickness+accident+FP,
                                             #   incl. voluntary chorobowe (Zielona Linia / gov.pl 2025).
                                             # Excludes the health contribution (handled separately).
_SE_HEALTH_RATE_SCALE: float  = 0.09         # 9% of income (dochód) under the scale basis
_SE_HEALTH_MIN_MONTHLY: float = 314.96       # PLN/month — minimum health, Feb 2025–Jan 2026
                                             #   (9% × 75% × 4,666 min wage).
                                             # TODO: verify — January 2025 minimum was PLN 381.78
                                             #       under the prior 100%-of-min-wage rule.
_MIN_WAGE_MONTHLY: float      = 4_666.0      # PLN/month — 2025 minimum wage (Dz.U. 2024 poz. 1362)

# Flat-tax (podatek liniowy) health-deduction cap — informational only; the
# default SE regime here is the scale, under which health is NOT deductible.
_SE_FLAT_HEALTH_DEDUCT_CAP: float = 12_900.0  # PLN/year (M.P. 2024 poz. 1084) — not used by scale path

# ── Net-income floor — ICM convention (mirrors tax_engine_be) ─────────────────
# Guards against rounding artefacts and the self-employed fixed-ZUS case where a
# very low gross would otherwise drive net negative.
_NET_INCOME_FLOOR_RATE: float = 0.35         # net ≥ 35% of gross

# ── Income-type matching (case-insensitive) ───────────────────────────────────
_EMPLOYEE_TYPES: frozenset[str] = frozenset({"employeesalary", "civilservant"})
_SE_TYPES: frozenset[str]       = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str]  = _EMPLOYEE_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _normalise(income_type: str) -> str:
    """Lower-case, strip spaces — case-insensitive type matching."""
    return income_type.strip().lower().replace(" ", "")


def _apply_pit_scale(annual_taxable_pln: float) -> float:
    """
    Apply the 2025 Polish PIT *scale* to an annual taxable base (PLN) and return
    the annual income tax (PLN), with the tax-free amount already realised via
    the tax-reducing amount (kwota zmniejszająca podatek, PLN 3,600/year).

    Does NOT include the solidarity levy (applied separately) nor any
    means-tested credits.  Returns 0.0 for a non-positive base.
    """
    if annual_taxable_pln <= 0.0:
        return 0.0

    if annual_taxable_pln <= _PIT_BRACKET_THRESHOLD:
        tax = annual_taxable_pln * _PIT_RATE_1
    else:
        tax = (
            _PIT_BRACKET_THRESHOLD * _PIT_RATE_1
            + (annual_taxable_pln - _PIT_BRACKET_THRESHOLD) * _PIT_RATE_2
        )

    tax -= _PIT_TAX_REDUCING_AMOUNT          # kwota wolna realised here
    return max(0.0, tax)


def _solidarity_levy_annual(annual_income_pln: float) -> float:
    """4% danina solidarnościowa on the surplus of annual income over PLN 1,000,000."""
    if annual_income_pln <= _SOLIDARITY_THRESHOLD:
        return 0.0
    return (annual_income_pln - _SOLIDARITY_THRESHOLD) * _SOLIDARITY_RATE


def _employee_social_annual(annual_gross_pln: float) -> float:
    """
    Annual employee ZUS social contributions (PLN).

    Pension + disability are charged only on the base up to the 30× cap
    (PLN 260,190); sickness is uncapped.
    """
    capped_base = min(annual_gross_pln, _ZUS_ANNUAL_BASE_CAP)
    pension     = capped_base * _ZUS_EMP_PENSION
    disability  = capped_base * _ZUS_EMP_DISABILITY
    sickness    = annual_gross_pln * _ZUS_EMP_SICKNESS      # uncapped
    return pension + disability + sickness


def _employee_net_monthly_pln(annual_gross_pln: float, gross_monthly_pln: float) -> float:
    """
    Core employee / civil-servant computation, entirely in PLN.

    Returns net monthly income (PLN), with the 35% floor applied.
    """
    social_annual = _employee_social_annual(annual_gross_pln)

    # Health: 9% of (gross − social); not deductible from PIT.
    health_base   = max(0.0, annual_gross_pln - social_annual)
    health_annual = health_base * _HEALTH_RATE_EMPLOYEE

    # PIT base: gross − social − standard employee costs (health NOT deductible).
    pit_base      = max(0.0, annual_gross_pln - social_annual - _EMPLOYEE_COSTS_ANNUAL)
    pit_annual    = _apply_pit_scale(pit_base)
    pit_annual   += _solidarity_levy_annual(annual_gross_pln - social_annual)

    net_annual    = annual_gross_pln - social_annual - health_annual - pit_annual
    net_monthly   = round(net_annual / _MONTHS, 2)
    floor         = round(gross_monthly_pln * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly, floor)


def _self_employed_net_monthly_pln(gross_monthly_pln: float) -> float:
    """
    Core self-employed computation (scale basis), entirely in PLN.

    Social contributions are the fixed monthly "duży ZUS" amount; health is 9%
    of income (dochód) with a statutory monthly minimum; PIT is the scale with
    the tax-free amount.  Returns net monthly income (PLN), 35% floor applied.
    """
    social_monthly = _SE_SOCIAL_MONTHLY                    # fixed declared amount

    # dochód (taxable income before health) = revenue − deductible social.
    dochod_monthly = max(0.0, gross_monthly_pln - social_monthly)

    # Health: 9% of dochód, never below the statutory minimum; NOT deductible (scale).
    health_monthly = max(dochod_monthly * _SE_HEALTH_RATE_SCALE, _SE_HEALTH_MIN_MONTHLY)

    # PIT on the annualised dochód (already net of social).
    pit_annual  = _apply_pit_scale(dochod_monthly * _MONTHS)
    pit_annual += _solidarity_levy_annual(dochod_monthly * _MONTHS)

    net_monthly = round(
        gross_monthly_pln - social_monthly - health_monthly - (pit_annual / _MONTHS), 2
    )
    floor       = round(gross_monthly_pln * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly, floor)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Return the net monthly take-home amount (EUR) after all Polish taxes and
    social contributions, income year 2025.

    Parameters
    ----------
    gross_monthly : Monthly gross income in EUR (before any deductions).
    income_type   : 'EmployeeSalary' | 'CivilServant' | 'SelfEmployedIncome'
                    (case-insensitive).
    fraction      : Part-time factor, 0 < fraction ≤ 1 (1.0 = full-time).
                    Scales the effective gross before the computation.

    Returns
    -------
    float — Net monthly income in EUR, rounded to 2 decimal places.
            Always ≥ 35% of effective gross (floor clamping).
            Returns 0.0 for zero/negative effective gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = _normalise(income_type)
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_pl only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    effective_gross_eur = gross_monthly * fraction
    if effective_gross_eur <= 0.0:
        return 0.0

    # EUR → PLN at the boundary; compute in native PLN; PLN → EUR on return.
    gross_monthly_pln = effective_gross_eur * _PLN_PER_EUR

    if it in _EMPLOYEE_TYPES:
        net_pln = _employee_net_monthly_pln(
            annual_gross_pln=gross_monthly_pln * _MONTHS,
            gross_monthly_pln=gross_monthly_pln,
        )
    else:  # self-employed
        net_pln = _self_employed_net_monthly_pln(gross_monthly_pln)

    return round(net_pln / _PLN_PER_EUR, 2)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer social-contribution rate as a decimal.

    EmployeeSalary / CivilServant: pension 9.76% + disability 6.50% +
        accident 1.67% (default) + Labour/Solidarity Fund 2.45% + FGŚP 0.10%
        = 0.2048 (20.48%).
    SelfEmployedIncome: 0.0 — a sole trader has no employer; their own ZUS is
        modelled inside compute_net_monthly, not as an employer-side cost.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = _normalise(income_type)
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_pl only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if it in _SE_TYPES:
        return 0.0

    return round(
        _ZUS_ER_PENSION + _ZUS_ER_DISABILITY + _ZUS_ER_ACCIDENT
        + _ZUS_ER_LABOUR_FUND + _ZUS_ER_FGSP,
        4,
    )


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Detailed computation breakdown for one monthly gross income (transparency /
    unit-testing helper).  Intermediate values are reported in native PLN; the
    final net figure is given in both PLN and EUR.

    Keys
    ----
        gross_monthly_eur, gross_monthly_pln, income_type, pln_per_eur,
        social_monthly_pln, health_monthly_pln, pit_monthly_pln,
        net_monthly_pln, net_monthly_eur, effective_rate_pct,
        employer_rate
    """
    it = _normalise(income_type)
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_pl only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    empty = {
        "gross_monthly_eur": gross_monthly, "gross_monthly_pln": 0.0,
        "income_type": income_type, "pln_per_eur": _PLN_PER_EUR,
        "social_monthly_pln": 0.0, "health_monthly_pln": 0.0,
        "pit_monthly_pln": 0.0, "net_monthly_pln": 0.0,
        "net_monthly_eur": 0.0, "effective_rate_pct": 0.0,
        "employer_rate": get_employer_social_contribution_rate(income_type),
    }
    if gross_monthly <= 0.0:
        return empty

    gross_pln = gross_monthly * _PLN_PER_EUR

    if it in _EMPLOYEE_TYPES:
        annual_gross  = gross_pln * _MONTHS
        social_annual = _employee_social_annual(annual_gross)
        health_annual = max(0.0, annual_gross - social_annual) * _HEALTH_RATE_EMPLOYEE
        pit_base      = max(0.0, annual_gross - social_annual - _EMPLOYEE_COSTS_ANNUAL)
        pit_annual    = _apply_pit_scale(pit_base) + _solidarity_levy_annual(annual_gross - social_annual)
        social_m      = round(social_annual / _MONTHS, 2)
        health_m      = round(health_annual / _MONTHS, 2)
        pit_m         = round(pit_annual / _MONTHS, 2)
        net_pln       = _employee_net_monthly_pln(annual_gross, gross_pln)
    else:
        social_m      = _SE_SOCIAL_MONTHLY
        dochod_m      = max(0.0, gross_pln - social_m)
        health_m      = round(max(dochod_m * _SE_HEALTH_RATE_SCALE, _SE_HEALTH_MIN_MONTHLY), 2)
        pit_annual    = _apply_pit_scale(dochod_m * _MONTHS) + _solidarity_levy_annual(dochod_m * _MONTHS)
        pit_m         = round(pit_annual / _MONTHS, 2)
        net_pln       = _self_employed_net_monthly_pln(gross_pln)

    net_eur  = round(net_pln / _PLN_PER_EUR, 2)
    eff_rate = round((1.0 - net_eur / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly_eur":  round(gross_monthly, 2),
        "gross_monthly_pln":  round(gross_pln, 2),
        "income_type":        income_type,
        "pln_per_eur":        _PLN_PER_EUR,
        "social_monthly_pln": round(social_m, 2),
        "health_monthly_pln": round(health_m, 2),
        "pit_monthly_pln":    round(pit_m, 2),
        "net_monthly_pln":    round(net_pln, 2),
        "net_monthly_eur":    net_eur,
        "effective_rate_pct": eff_rate,
        "employer_rate":      get_employer_social_contribution_rate(income_type),
    }