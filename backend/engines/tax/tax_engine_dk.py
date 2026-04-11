"""
tax_engine_dk.py — Danish Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income (DKK) for three income types:

    EmployeeSalary      — Private-sector employees (lønmodtagere / funktionærer)
    CivilServant        — Public-sector employees (offentligt ansatte / tjenestemænd)
    SelfEmployedIncome  — Self-employed (selvstændigt erhvervsdrivende)

All figures reflect Assessment Year 2025 (income year 2024) Danish tax parameters
as published by Skattestyrelsen (SKAT) and the Ministry of Taxation (Skatteministeriet):

    AM-bidrag:                   8 % of gross personal income (all income types)
    Beskæftigelsesfradrag:      10.65 %, capped at DKK 45,600/year
    Personfradrag:              DKK 49,700/year (adults aged 18+)
    Bundskat:                   12.01 %
    Kommuneskat (avg):          25.067 %  (weighted national average 2025)
    Topskat:                    15 % on personal income above DKK 588,900/year
    Skatteloft (tax ceiling):   52.07 % maximum marginal rate on personal income
    Net income floor:           33 % of gross (conservative floor; replaces BE's 35 %)

Architecture note — income type equivalence
-------------------------------------------
Unlike Belgium (where social contribution rates differ between employees and the
self-employed), Denmark applies AM-bidrag at a flat 8 % to all three income types.
Civil servants (tjenestemænd) pay the same taxes as private-sector employees.
Self-employed persons (selvstændige) also pay 8 % AM-bidrag on their gross business
income and receive the same beskæftigelsesfradrag on earned income under
Ligningslovens § 9J.  As a result, compute_net_monthly gives identical results for
all three income types at the same gross — this is an accurate feature of the
Danish system, not a simplification.  The three income types are retained in the
interface to preserve structural parity with the Belgian engine and to support
future differentiation (e.g. virksomhedsskatteordningen, ATP contributions).

Currency
--------
All monetary inputs and outputs are in Danish Kroner (DKK).
Callers in the ICM that operate in EUR must apply the DKK/EUR FX rate before
invoking this engine.

Reference: Skattestyrelsen — AJ 2025 (indkomstår 2024).
    https://skat.dk/data.aspx?oid=2244641

Changelog (initial release — AJ 2025 parameters)
-------------------------------------------------
    AM-bidrag rate:              8.00 %  (Arbejdsmarkedsbidragloven § 5, stk. 1)
    Beskæftigelsesfradrag rate: 10.65 %  (Ligningsloven § 9J, stk. 1, AJ 2025)
    Beskæftigelsesfradrag cap:  45,600 DKK/year  (Ligningsloven § 9J, stk. 2, AJ 2025)
    Personfradrag:              49,700 DKK/year  (Personskatteloven § 10, stk. 1, AJ 2025)
    Bundskat rate:              12.01 %  (Personskatteloven § 5, stk. 2, AJ 2025)
    Kommuneskat (average):      25.067 %  (KL/SKAT weighted national avg, AJ 2025)
    Topskat rate:               15.00 %  (Personskatteloven § 7, stk. 1)
    Topskat PI threshold:      588,900 DKK/year  (Personskatteloven § 7, stk. 2, AJ 2025)
    Skatteloft:                 52.07 %  (Personskatteloven § 19, AJ 2025)
    Net income floor:           33 %  (conservative minimum; no statutory minimum wage in DK)

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction_of_time) -> float
    breakdown(gross_monthly, income_type)                              -> dict
    _apply_pit_brackets(net_taxable_annual)                            -> float  (internal)
"""

# ── 2025 Danish tax constants ────────────────────────────────────────────────

# Social contribution — Arbejdsmarkedsbidrag (AM-bidrag)
# Source: Arbejdsmarkedsbidragloven § 5, stk. 1
_AM_BIDRAG_RATE: float = 0.08                    # 8 % flat rate, all income types

# Employment deduction — Beskæftigelsesfradrag
# Source: Ligningsloven § 9J, stk. 1–2 (AJ 2025)
_EMPLOYMENT_DEDUCTION_RATE: float = 0.1065       # 10.65 % of personal income
_EMPLOYMENT_DEDUCTION_CAP: float  = 45_600.0     # Annual cap in DKK (AJ 2025)

# Personal allowance — Personfradrag (adults aged 18+)
# Source: Personskatteloven § 10, stk. 1 (AJ 2025)
_PERSONFRADRAG: float = 49_700.0                 # DKK/year (AJ 2024 was DKK 48,000)

# Income tax rates
# Source: Personskatteloven §§ 5, 7, 19 (AJ 2025); KL kommuneskat statistics 2025
_BUNDSKAT_RATE: float     = 0.1201               # Bottom tax — Personskatteloven § 5
_KOMMUNESKAT_RATE: float  = 0.25067              # Municipal tax — weighted national avg
_TOPSKAT_RATE: float      = 0.15                 # Top tax — Personskatteloven § 7
_SKATTELOFT: float        = 0.5207               # Tax ceiling — Personskatteloven § 19

# Topskat personal-income threshold (annual gross minus AM-bidrag)
# Source: Personskatteloven § 7, stk. 2 (AJ 2025)
_TOPSKAT_THRESHOLD_PI: float = 588_900.0         # DKK/year

# Net income floor — Denmark has no statutory minimum wage (wages set by collective
# agreements); 33 % is used as a conservative rounding floor at very low incomes.
_NET_INCOME_FLOOR_RATE: float = 0.33

_MONTHS: int = 12

# Public metadata used by the simulator to convert EUR model inputs before
# invoking this non-EUR tax engine.
ENGINE_CURRENCY: str = "DKK"

# Derived bracket threshold ─────────────────────────────────────────────────
# The topskat applies to personal income (PI = gross - AM-bidrag) above DKK 588,900.
# To drive _apply_pit_brackets with net taxable income (PI − employment_deduction
# − personfradrag), we translate the PI threshold into net-taxable terms.
#
# Key assumption: at PI = DKK 588,900, the employment deduction is always at its cap.
# The cap is reached when PI × 10.65 % ≥ 45,600, i.e. PI ≥ 428,169 DKK.
# Since topskat fires only above 588,900 DKK, the cap is guaranteed to be in effect
# at and above the threshold. Therefore the derivation is exact, not an approximation:
#   net_taxable_threshold = 588,900 − 45,600 − 49,700 = 493,600
_TOPSKAT_NET_THRESHOLD: float = (
    _TOPSKAT_THRESHOLD_PI - _EMPLOYMENT_DEDUCTION_CAP - _PERSONFRADRAG
)  # = 493,600.0 DKK/year

# PIT bracket schedule — net taxable income bands and combined marginal rates.
# Bracket 1: combined bundskat + kommuneskat  (12.01 % + 25.067 % = 37.077 %)
# Bracket 2: above topskat threshold — capped at skatteloft of 52.07 %
_PIT_BRACKETS: list[tuple[float, float]] = [
    (_TOPSKAT_NET_THRESHOLD,  _BUNDSKAT_RATE + _KOMMUNESKAT_RATE),  # 37.077 %
    (float("inf"),             _SKATTELOFT),                          # 52.07 %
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
    Apply the 2025 Danish combined PIT bracket schedule to an annual net taxable
    income (after AM-bidrag, employment deduction, and personfradrag).

    Bracket 1 (DKK 0 – 493,600):  bundskat (12.01 %) + kommuneskat (25.067 %) = 37.077 %
    Bracket 2 (> DKK 493,600):    + topskat, capped at skatteloft of 52.07 %

    Returns the total annual income tax in DKK.

    Municipal tax surcharges (kirkeskat ~0.7 %) vary by municipality and are
    not modelled here; the average kommuneskat of 25.067 % already approximates
    the national average inclusive of church-tax-paying taxpayers.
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


def _am_bidrag_annual(annual_gross: float, income_type_lower: str) -> float:
    """
    Compute annual Arbejdsmarkedsbidrag (AM-bidrag, labor market contribution).

    In Denmark, AM-bidrag is a flat 8 % for all three supported income types:
      - EmployeeSalary: 8 % of gross salary (withheld by employer via PAYE).
      - CivilServant:   8 % of gross salary (same legal basis as EmployeeSalary).
      - SelfEmployedIncome: 8 % of net business income before income tax.

    Source: Arbejdsmarkedsbidragloven § 5, stk. 1.
    """
    return annual_gross * _AM_BIDRAG_RATE


def _net_monthly_from_annual(
    annual_gross: float,
    gross_monthly: float,
    income_type_lower: str,
) -> float:
    """
    Core tax computation — shared by compute_net_monthly and breakdown.

    Returns net monthly income in DKK, rounded to 2 decimal places.
    Floor is applied: net ≥ 33 % of gross_monthly.
    """
    am_bidrag      = _am_bidrag_annual(annual_gross, income_type_lower)
    personal_inc   = annual_gross - am_bidrag          # PI = gross after AM-bidrag
    empl_ded       = min(personal_inc * _EMPLOYMENT_DEDUCTION_RATE, _EMPLOYMENT_DEDUCTION_CAP)
    net_taxable    = max(0.0, personal_inc - empl_ded - _PERSONFRADRAG)
    annual_pit     = _apply_pit_brackets(net_taxable)
    net_annual     = annual_gross - am_bidrag - annual_pit
    net_monthly    = round(net_annual / _MONTHS, 2)
    floor          = round(gross_monthly * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly, floor)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float,
) -> float:
    """
    Compute monthly net income for a Danish resident (AJ 2025).

    Parameters
    ----------
    gross_monthly   : Monthly gross income in DKK (before any deductions).
                      For SelfEmployedIncome, this is the net business income
                      before AM-bidrag and personal income taxes.
    income_type     : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                      (case-insensitive).
    fraction_of_time: Part-time factor (1.0 = full-time).  Scales the effective
                      gross before the tax computation.

    Returns
    -------
    float — Monthly net income in DKK, rounded to 2 decimal places.
            Always ≥ 33 % of effective gross_monthly (floor clamping).
            Returns 0.0 for zero or negative effective gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.

    Notes
    -----
    AM-bidrag is 8 % for all income types.  Because Denmark applies the same
    beskæftigelsesfradrag and PIT schedule to both employees and the self-employed,
    the three income types yield identical net values at equal gross inputs.
    This is an accurate reflection of the Danish tax system (AJ 2025); see module
    docstring for discussion.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_dk only handles EmployeeSalary, CivilServant, and "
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
    Return a detailed tax computation breakdown for a given monthly gross income (DKK).

    Intended for transparency, reporting, and unit-testing individual steps.
    Defaults to EmployeeSalary for backward compatibility with existing callers.

    Returns a dict with keys:
        gross_monthly           — input gross income (DKK/month)
        income_type             — income type used
        am_bidrag_monthly       — AM-bidrag contribution (DKK/month)
        am_bidrag_annual        — AM-bidrag contribution (DKK/year)
        personal_income_annual  — gross after AM-bidrag (DKK/year); basis for PIT
        employment_deduction    — beskæftigelsesfradrag applied (DKK/year)
        personfradrag           — personal allowance (DKK/year)
        net_taxable             — annual net taxable after all deductions (DKK/year)
        annual_tax              — total PIT payable (DKK/year)
        monthly_tax             — total PIT payable (DKK/month)
        net_monthly             — final net income after all deductions (DKK/month)
        effective_rate_pct      — effective total deduction rate as a percentage
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_dk only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly":          gross_monthly,
            "income_type":            income_type,
            "am_bidrag_monthly":      0.0,
            "am_bidrag_annual":       0.0,
            "personal_income_annual": 0.0,
            "employment_deduction":   0.0,
            "personfradrag":          _PERSONFRADRAG,
            "net_taxable":            0.0,
            "annual_tax":             0.0,
            "monthly_tax":            0.0,
            "net_monthly":            0.0,
            "effective_rate_pct":     0.0,
        }

    annual_gross  = gross_monthly * _MONTHS
    am_annual     = _am_bidrag_annual(annual_gross, it)
    am_monthly    = round(am_annual / _MONTHS, 2)
    personal_inc  = annual_gross - am_annual
    empl_ded      = min(round(personal_inc * _EMPLOYMENT_DEDUCTION_RATE, 2), _EMPLOYMENT_DEDUCTION_CAP)
    net_taxable   = max(0.0, personal_inc - empl_ded - _PERSONFRADRAG)
    annual_pit    = _apply_pit_brackets(net_taxable)
    monthly_pit   = round(annual_pit / _MONTHS, 2)
    net_monthly   = _net_monthly_from_annual(annual_gross, gross_monthly, it)
    eff_rate      = round((1.0 - net_monthly / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly":          gross_monthly,
        "income_type":            income_type,
        "am_bidrag_monthly":      am_monthly,
        "am_bidrag_annual":       round(am_annual, 2),
        "personal_income_annual": round(personal_inc, 2),
        "employment_deduction":   empl_ded,
        "personfradrag":          _PERSONFRADRAG,
        "net_taxable":            round(net_taxable, 2),
        "annual_tax":             round(annual_pit, 2),
        "monthly_tax":            monthly_pit,
        "net_monthly":            net_monthly,
        "effective_rate_pct":     eff_rate,
    }