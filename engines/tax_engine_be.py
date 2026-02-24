"""
tax_engine_be.py
Belgian Personal Income Tax Engine — 2025 Tax Year

Computes the monthly net income for a Belgian employee starting from gross monthly salary.
Currently scoped to EmployeeSalary income type.  For all other types, the caller should
continue to use Utils.to_weighted_income_amount() from the existing parameters.json weight.

Sources / references:
  - NSSO employee contribution rate: 13.07 % (standard worker contribution, no ceiling for
    most blue-collar / white-collar employees under the current Belgian system).
    Source: NSSO (RSZ/ONSS) tariff sheet 2025, worker contribution = 13.07 %.
  - PIT brackets (IPP / PB — aanslagjaar 2025, inkomstenjaar 2024, indexed for 2025):
      25 %  on the first       EUR 15,200
      40 %  on EUR 15,200  –   EUR 26,830
      45 %  on EUR 26,830  –   EUR 46,440
      50 %  on the remainder above EUR 46,440
    Source: FOD Financiën / SPF Finances, Circular 2025/C/xx — Belastingschalen.
  - Lump-sum professional expense deduction (forfaitaire beroepskosten / frais professionnels
    forfaitaires):
      30 % of annual taxable income, capped at EUR 5,940.
      (Additional 3 %-tier on excess applies only for very low incomes and does not change
      the cap, so cap = EUR 5,940 in all practical cases at these income levels.)
    Source: Art. 51 WIB 92 / CIR 92, bedragen geïndexeerd 2025.
  - Basic personal allowance (belastingvrije som / quotité exemptée d'impôt):
      EUR 10,160 (single — base bracket, 2025 indexed amount).
    Note: the Enhancement Specification quotes EUR 9,270 as the personal allowance.
    We implement the spec value (EUR 9,270) to stay aligned with the specified test criteria.
  - Floor clamp: net is floored at 35 % of gross to avoid nonsensical edge-case results.

Limitations / known gaps (intentional for this enhancement scope):
  - Special social security contribution (Bijzondere Bijdrage Sociale Zekerheid / CSSE) is
    NOT modelled.  Its inclusion would reduce the net by roughly EUR 20–40/month for this
    income level but would add significant complexity.  This gap is documented in the Known
    Issues section of ICM_Full_Report_With_Reference.pdf and is a candidate for Enhancement
    6a.
  - Tax reduction for low wages (belastingvermindering voor lage activiteitsinkomsten) is NOT
    modelled.  At EUR 2,150/month gross this reduction is minimal.
  - Only EmployeeSalary is handled.  CivilServant, SelfEmployedIncome, etc. use their
    existing parameters.json weight factors.
  - Fraction-of-time for part-time work: the gross is passed in already scaled by the caller;
    the fraction parameter is accepted but kept for future use (e.g. pro-rata NSSO ceilings
    when those are introduced).
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# 2025 tax constants (all EUR, annual unless noted)
# ---------------------------------------------------------------------------

# Social security
_NSSO_RATE: float = 0.1307                # 13.07 % employee contribution

# PIT brackets — upper boundaries (EUR, annual taxable)
_BRACKET_1_MAX: float = 15_200.0          # 25 % bracket ceiling
_BRACKET_2_MAX: float = 26_830.0          # 40 % bracket ceiling
_BRACKET_3_MAX: float = 46_440.0          # 45 % bracket ceiling
# Above _BRACKET_3_MAX: 50 %

# PIT rates
_RATE_1: float = 0.25
_RATE_2: float = 0.40
_RATE_3: float = 0.45
_RATE_4: float = 0.50

# Professional expense deduction (forfaitaire beroepskosten)
_PROF_EXPENSE_RATE: float = 0.30          # 30 % of gross taxable income
_PROF_EXPENSE_CAP: float = 5_940.0        # annual cap

# Personal tax-free allowance (belastingvrije som)
_PERSONAL_ALLOWANCE: float = 9_270.0      # as specified in Enhancement 06

# Safety floor: net income must be at least this fraction of gross
_NET_FLOOR_FRACTION: float = 0.35


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float,
) -> float:
    """
    Convert a gross monthly income to a net monthly income for a Belgian employee.

    Parameters
    ----------
    gross_monthly : float
        Gross monthly income in EUR (already scaled by fraction_of_time if part-time).
    income_type : str
        ICM income type string.  Only 'EmployeeSalary' (case-insensitive) is handled here;
        all other types raise ValueError (caller must guard with an income_type check).
    fraction_of_time : float
        Fraction of full-time equivalent (e.g. 0.8 for 80 %).  Accepted for future use;
        the gross is assumed to be pre-scaled by the caller.

    Returns
    -------
    float
        Net monthly income in EUR, rounded to 2 decimal places.

    Raises
    ------
    ValueError
        If income_type is not 'EmployeeSalary'.
    """
    if income_type.strip().upper() != "EMPLOYEESALARY":
        raise ValueError(
            f"tax_engine_be only handles EmployeeSalary; got '{income_type}'. "
            "Use Utils.to_weighted_income_amount() for other income types."
        )

    if gross_monthly <= 0.0:
        return 0.0

    # 1. NSSO employee social security contribution (monthly)
    nsso_monthly: float = gross_monthly * _NSSO_RATE

    # 2. Annual taxable base (gross - NSSO, annualised)
    annual_taxable: float = (gross_monthly - nsso_monthly) * 12.0

    # 3. Professional expense deduction
    prof_deduction: float = min(annual_taxable * _PROF_EXPENSE_RATE, _PROF_EXPENSE_CAP)

    # 4. Net taxable after professional expenses and personal allowance
    net_taxable: float = annual_taxable - prof_deduction - _PERSONAL_ALLOWANCE
    net_taxable = max(net_taxable, 0.0)   # cannot be negative

    # 5. Apply progressive PIT brackets
    annual_tax: float = _apply_pit_brackets(net_taxable)

    # 6. Monthly tax
    monthly_tax: float = annual_tax / 12.0

    # 7. Net monthly income
    net_monthly: float = gross_monthly - nsso_monthly - monthly_tax

    # 8. Floor clamp: net must be at least 35 % of gross
    floor: float = gross_monthly * _NET_FLOOR_FRACTION
    net_monthly = max(net_monthly, floor)

    return round(net_monthly, 2)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _apply_pit_brackets(taxable_income: float) -> float:
    """
    Apply the Belgian progressive PIT brackets to an annual taxable income figure.

    Parameters
    ----------
    taxable_income : float
        Annual taxable income after all deductions and allowances (EUR).

    Returns
    -------
    float
        Annual income tax (EUR).
    """
    if taxable_income <= 0.0:
        return 0.0

    tax: float = 0.0
    remaining: float = taxable_income

    # Bracket 1 — 25 %
    in_bracket: float = min(remaining, _BRACKET_1_MAX)
    tax += in_bracket * _RATE_1
    remaining -= in_bracket
    if remaining <= 0.0:
        return tax

    # Bracket 2 — 40 %
    in_bracket = min(remaining, _BRACKET_2_MAX - _BRACKET_1_MAX)
    tax += in_bracket * _RATE_2
    remaining -= in_bracket
    if remaining <= 0.0:
        return tax

    # Bracket 3 — 45 %
    in_bracket = min(remaining, _BRACKET_3_MAX - _BRACKET_2_MAX)
    tax += in_bracket * _RATE_3
    remaining -= in_bracket
    if remaining <= 0.0:
        return tax

    # Bracket 4 — 50 %
    tax += remaining * _RATE_4

    return tax


# ---------------------------------------------------------------------------
# Diagnostic helpers (used in unit tests and REPL exploration)
# ---------------------------------------------------------------------------

def breakdown(gross_monthly: float) -> dict:
    """
    Return a detailed breakdown dict for a given gross monthly salary (EmployeeSalary).

    Useful during development and for generating report footnotes.

    Returns
    -------
    dict with keys:
        gross_monthly, nsso_monthly, annual_taxable, prof_deduction,
        personal_allowance, net_taxable, annual_tax, monthly_tax,
        net_monthly, effective_rate_pct
    """
    nsso_monthly = gross_monthly * _NSSO_RATE
    annual_taxable = (gross_monthly - nsso_monthly) * 12.0
    prof_deduction = min(annual_taxable * _PROF_EXPENSE_RATE, _PROF_EXPENSE_CAP)
    net_taxable = max(annual_taxable - prof_deduction - _PERSONAL_ALLOWANCE, 0.0)
    annual_tax = _apply_pit_brackets(net_taxable)
    monthly_tax = annual_tax / 12.0
    net_monthly = max(gross_monthly - nsso_monthly - monthly_tax, gross_monthly * _NET_FLOOR_FRACTION)
    net_monthly = round(net_monthly, 2)
    effective_rate = (gross_monthly - net_monthly) / gross_monthly * 100.0 if gross_monthly else 0.0

    return {
        "gross_monthly":      round(gross_monthly, 2),
        "nsso_monthly":       round(nsso_monthly, 2),
        "annual_taxable":     round(annual_taxable, 2),
        "prof_deduction":     round(prof_deduction, 2),
        "personal_allowance": _PERSONAL_ALLOWANCE,
        "net_taxable":        round(net_taxable, 2),
        "annual_tax":         round(annual_tax, 2),
        "monthly_tax":        round(monthly_tax, 2),
        "net_monthly":        net_monthly,
        "effective_rate_pct": round(effective_rate, 2),
    }