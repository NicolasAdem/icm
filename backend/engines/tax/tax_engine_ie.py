"""
tax_engine_ie.py — Irish Personal Income Tax Engine (tax year 2025)

Computes monthly net (take-home) income from gross monthly income for three
income types:

    EmployeeSalary      — Private-sector PAYE employees
    CivilServant        — Public-sector employees (post-1995 entrants, Class A)
    SelfEmployedIncome  — Self-employed / sole traders (Schedule D, Class S)

All figures reflect tax year 2025 (calendar year), as legislated by Finance
Act 2024 (Act No. 43 of 2024) and the Social Welfare (Miscellaneous Provisions)
Act 2024, and as published in Revenue's 2025 rate/credit/USC tables.

Headline 2025 parameters (single taxpayer, the modelled case)
-------------------------------------------------------------
    Income tax:             20 % up to EUR 44,000 (SRCOP); 40 % on the balance
    Tax credits:            Personal EUR 2,000 + Employee(PAYE) EUR 2,000
                            (employees / civil servants)
                            Personal EUR 2,000 + Earned Income EUR 2,000
                            (self-employed)
    USC bands:              0.5 % / 2 % / 3 % / 8 %  (exempt if income <= 13,000)
    USC SE surcharge:       +3 % on self-employment income over EUR 100,000
    PRSI Class A employee:  4.125 % blended 2025 (4.1 % to 30-Sep, 4.2 % from 1-Oct)
    PRSI Class S (SE):      4.125 % blended; minimum EUR 650; exempt under 5,000
    ASC (civil servants):   exempt to 34,500; 10 % to 60,000; 10.5 % above
                            (standard-accrual scheme; pensionable pay only)

Modelling scope / deliberate simplifications
---------------------------------------------
  * Single taxpayer, under 70, no medical card (standard USC rates).
  * Ireland has NO universal flat professional-expense deduction (unlike BE);
    occupation-specific flat-rate expenses must be claimed and are NOT applied.
  * Only automatic, universal items are modelled: the three statutory credits,
    USC, PRSI, and (for civil servants) the mandatory ASC pension levy.
  * The mid-year 1 October 2025 PRSI rate change is handled via Revenue/DSP
    "blended" full-year rates (4.125 %), the official approach for an
    annualised calculation. See _PRSI_*_RATE constants.

Public API (mandatory interface)
--------------------------------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0)      -> float
    get_employer_social_contribution_rate(income_type)                 -> float

Additional (registry/breakdown parity, mirrors tax_engine_be.breakdown)
    breakdown(gross_monthly, income_type="EmployeeSalary")             -> dict

Reference: Revenue Commissioners (revenue.ie); Dept. of Social Protection
(gov.ie); Dept. of Public Expenditure (DPER Circular 06/2025); Citizens
Information (citizensinformation.ie). All as in force for tax year 2025.
"""

from __future__ import annotations

# ── Calendar / conversion constants ───────────────────────────────────────────
_MONTHS: int        = 12
_WEEKS_PER_YEAR: int = 52          # PRSI thresholds are weekly; 52-week convention

# ── Income tax — Finance Act 2024 / Revenue "Tax rates, bands and reliefs" 2025 ─
_SRCOP_SINGLE_ANNUAL: float = 44_000.0   # Standard Rate Cut-Off Point, single, 2025
                                         # (up from 42,000 in 2024) — Finance Act 2024
_PIT_RATE_STANDARD: float   = 0.20       # Standard rate band (Schedule E / D)
_PIT_RATE_HIGHER: float     = 0.40       # Higher rate above SRCOP

# Refundable/non-transferable income-tax credits — Budget 2025 / FA 2024.
# All three main credits raised by +125 to 2,000 for 2025.
_PERSONAL_CREDIT: float        = 2_000.0  # Personal Tax Credit (single)
_EMPLOYEE_PAYE_CREDIT: float   = 2_000.0  # Employee (PAYE) Credit — PAYE income only
_EARNED_INCOME_CREDIT: float   = 2_000.0  # Earned Income Credit — self-employed only
# The PAYE and Earned-Income credits are each capped at 20 % of the relevant
# income (matters only at very low incomes). Revenue, credit conditions 2025.
_PAYE_CREDIT_INCOME_CAP_RATE: float = 0.20
_EARNED_CREDIT_INCOME_CAP_RATE: float = 0.20

# ── Universal Social Charge (USC) — Revenue "Standard rates and thresholds" 2025 ─
# Exemption: total income of 13,000 or less pays no USC. This is a hard CLIFF
# (no marginal relief): once income exceeds 13,000, USC applies from euro one.
_USC_EXEMPTION_ANNUAL: float = 13_000.0
# Progressive bands as cumulative annual upper bounds (EUR), with marginal rate.
#   First 12,012 @ 0.5 %
#   Next 15,370 (-> 27,382) @ 2 %
#   Next 42,662 (-> 70,044) @ 3 %   (cut from 4 % in Budget 2025)
#   Balance @ 8 %
_USC_BANDS: list[tuple[float, float]] = [
    (12_012.0, 0.005),
    (27_382.0, 0.02),
    (70_044.0, 0.03),
    (float("inf"), 0.08),
]
# Self-employed USC surcharge: additional 3 % on SE income over 100,000
# (so the top marginal USC rate on that portion is 11 %). Citizens Information 2025.
_USC_SE_SURCHARGE_THRESHOLD_ANNUAL: float = 100_000.0
_USC_SE_SURCHARGE_RATE: float             = 0.03

# ── PRSI — DSP / Citizens Information 2025; mid-year change on 1 October 2025 ────
# Employee Class A and self-employed Class S both rose from 4.1 % to 4.2 % on
# 1 Oct 2025. For a full-year annualised calculation the official blended rate
# is 4.125 % (= 4.1 % x 9/12 + 4.2 % x 3/12). Social Welfare (Misc. Prov.) Act 2024.
_PRSI_CLASS_A_EMPLOYEE_RATE: float = 0.04125   # blended full-year 2025 employee rate
_PRSI_CLASS_S_RATE: float          = 0.04125   # blended full-year 2025 Class S rate

# Class A employee is exempt where weekly earnings are 352 or less (employer
# still pays). No annual earnings ceiling for PRSI (confirmed, DSP 2025).
_PRSI_CLASS_A_WEEKLY_EXEMPTION: float = 352.0
# Tapered employee PRSI credit: max 12/week for weekly earnings 352.01–424.
# Reduced by one-sixth of weekly earnings over 352.01; nil at/above 424.
_PRSI_CREDIT_MAX_WEEKLY: float        = 12.0
_PRSI_CREDIT_FLOOR_WEEKLY: float      = 352.01   # credit starts just above exemption
_PRSI_CREDIT_CEILING_WEEKLY: float    = 424.0    # credit fully tapered out here
_PRSI_CREDIT_TAPER_DIVISOR: float     = 6.0      # one-sixth of the excess

# Class S (self-employed): minimum annual contribution and small-income exemption.
_PRSI_CLASS_S_MIN_ANNUAL: float       = 650.0    # 2025 minimum (was 500 pre-Oct-2024)
_PRSI_CLASS_S_EXEMPTION_ANNUAL: float = 5_000.0  # exempt if SE income under 5,000

# Employer Class A PRSI (returned by get_employer_social_contribution_rate).
# Two rates apply by weekly pay; blended full-year 2025 values:
#   Lower  (<= 527/week): 8.9 % to 30-Sep, 9.0 % from 1-Oct  -> 8.925 % blended
#   Higher ( > 527/week): 11.15 % to 30-Sep, 11.25 % from 1-Oct -> 11.175 % blended
# The function takes only income_type, so the representative HIGHER rate is
# returned for employees (the lower rate applies only to low weekly earnings).
_PRSI_EMPLOYER_CLASS_A_HIGHER_BLENDED: float = 0.11175
_PRSI_EMPLOYER_CLASS_A_LOWER_BLENDED: float  = 0.08925   # informational
_PRSI_EMPLOYER_LOWER_RATE_WEEKLY_THRESHOLD: float = 527.0  # 2025 threshold
_PRSI_EMPLOYER_SELF_EMPLOYED: float          = 0.0       # no employer for Class S

# ── ASC — Public Service Pay and Pensions Act 2017, Part 4; DPER Circular 06/2025 ─
# Standard-accrual scheme (the main public-service case). Charged on pensionable
# pay only; qualifies for income-tax relief but NOT USC relief. 2025 rates
# unchanged from prior year. Cumulative annual upper bounds with marginal rate.
_ASC_BANDS: list[tuple[float, float]] = [
    (34_500.0, 0.0),     # exempt up to 34,500
    (60_000.0, 0.10),    # 34,500 -> 60,000 @ 10 %
    (float("inf"), 0.105),  # balance @ 10.5 %
]

# ── Supported income types (case-insensitive, whitespace-insensitive) ──────────
_EMPLOYEE_TYPES: frozenset[str] = frozenset({"employeesalary"})
_CIVIL_SERVANT_TYPES: frozenset[str] = frozenset({"civilservant"})
_SE_TYPES: frozenset[str] = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str] = _EMPLOYEE_TYPES | _CIVIL_SERVANT_TYPES | _SE_TYPES


# ── Internal helpers ───────────────────────────────────────────────────────────

def _normalise(income_type: str) -> str:
    """Lower-case, strip spaces; raise ValueError if unsupported."""
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_ie only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    return it


def _apply_income_tax(taxable_annual: float) -> float:
    """Gross income tax (pre-credits) under the 2025 single-person bands."""
    if taxable_annual <= 0.0:
        return 0.0
    if taxable_annual <= _SRCOP_SINGLE_ANNUAL:
        return taxable_annual * _PIT_RATE_STANDARD
    return (
        _SRCOP_SINGLE_ANNUAL * _PIT_RATE_STANDARD
        + (taxable_annual - _SRCOP_SINGLE_ANNUAL) * _PIT_RATE_HIGHER
    )


def _apply_usc(income_annual: float, self_employed: bool = False) -> float:
    """
    Annual USC. Returns 0 when income is within the 13,000 exemption.
    Above the exemption, USC applies to all income from the first euro (cliff).
    """
    if income_annual <= _USC_EXEMPTION_ANNUAL:
        return 0.0

    usc  = 0.0
    prev = 0.0
    for upper, rate in _USC_BANDS:
        if income_annual <= prev:
            break
        band = min(income_annual, upper) - prev
        usc += band * rate
        prev = upper

    if self_employed and income_annual > _USC_SE_SURCHARGE_THRESHOLD_ANNUAL:
        usc += (income_annual - _USC_SE_SURCHARGE_THRESHOLD_ANNUAL) * _USC_SE_SURCHARGE_RATE
    return usc


def _prsi_employee_credit_annual(weekly_earnings: float) -> float:
    """Annualised tapered employee PRSI credit (Class A)."""
    if weekly_earnings < _PRSI_CREDIT_FLOOR_WEEKLY or weekly_earnings >= _PRSI_CREDIT_CEILING_WEEKLY:
        return 0.0
    credit_weekly = _PRSI_CREDIT_MAX_WEEKLY - (
        (weekly_earnings - _PRSI_CREDIT_FLOOR_WEEKLY) / _PRSI_CREDIT_TAPER_DIVISOR
    )
    return max(0.0, credit_weekly) * _WEEKS_PER_YEAR


def _prsi_class_a_annual(annual_gross: float) -> float:
    """Employee Class A PRSI (private employees and post-1995 civil servants)."""
    weekly = annual_gross / _WEEKS_PER_YEAR
    if weekly <= _PRSI_CLASS_A_WEEKLY_EXEMPTION:
        return 0.0
    prsi   = annual_gross * _PRSI_CLASS_A_EMPLOYEE_RATE
    credit = _prsi_employee_credit_annual(weekly)
    return max(0.0, prsi - credit)


def _prsi_class_s_annual(annual_income: float) -> float:
    """Self-employed Class S PRSI: percentage charge subject to a minimum."""
    if annual_income < _PRSI_CLASS_S_EXEMPTION_ANNUAL:
        return 0.0
    return max(annual_income * _PRSI_CLASS_S_RATE, _PRSI_CLASS_S_MIN_ANNUAL)


def _apply_asc(pensionable_annual: float) -> float:
    """Additional Superannuation Contribution (civil servants, standard accrual)."""
    if pensionable_annual <= 0.0:
        return 0.0
    asc  = 0.0
    prev = 0.0
    for upper, rate in _ASC_BANDS:
        if pensionable_annual <= prev:
            break
        band = min(pensionable_annual, upper) - prev
        asc += band * rate
        prev = upper
    return asc


def _net_taxable_credit_for_income(it: str, annual_gross: float) -> float:
    """Total income-tax credit available for the income type (capped where applicable)."""
    if it in _SE_TYPES:
        earned = min(_EARNED_INCOME_CREDIT, annual_gross * _EARNED_CREDIT_INCOME_CAP_RATE)
        return _PERSONAL_CREDIT + earned
    # Employee + civil servant: PAYE credit, capped at 20 % of PAYE income.
    paye = min(_EMPLOYEE_PAYE_CREDIT, annual_gross * _PAYE_CREDIT_INCOME_CAP_RATE)
    return _PERSONAL_CREDIT + paye


def _components_annual(annual_gross: float, it: str) -> dict:
    """Compute all annual tax/contribution components for a given income type."""
    is_se          = it in _SE_TYPES
    is_civil       = it in _CIVIL_SERVANT_TYPES

    # ASC (civil servants only) — pre-tax pension levy on pensionable pay.
    asc = _apply_asc(annual_gross) if is_civil else 0.0

    # Income tax: ASC qualifies for income-tax relief, so it reduces the PIT base.
    taxable_for_pit = max(0.0, annual_gross - asc)
    gross_tax       = _apply_income_tax(taxable_for_pit)
    credits         = _net_taxable_credit_for_income(it, annual_gross)
    income_tax      = max(0.0, gross_tax - credits)

    # USC: charged on gross income; NOT reduced by ASC, pension, or credits.
    usc = _apply_usc(annual_gross, self_employed=is_se)

    # PRSI: Class S for self-employed, else Class A employee.
    prsi = _prsi_class_s_annual(annual_gross) if is_se else _prsi_class_a_annual(annual_gross)

    total_deductions = income_tax + usc + prsi + asc
    net_annual       = annual_gross - total_deductions
    # Defensive clamp: net is non-negative and never exceeds gross.
    net_annual       = max(0.0, min(net_annual, annual_gross))

    return {
        "annual_gross": annual_gross,
        "asc": asc,
        "gross_income_tax": gross_tax,
        "credits": credits,
        "income_tax": income_tax,
        "usc": usc,
        "prsi": prsi,
        "total_deductions": total_deductions,
        "net_annual": net_annual,
    }


# ── Public API ─────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net (take-home) income for an Irish resident, tax year 2025.

    Parameters
    ----------
    gross_monthly : Monthly gross income in EUR (before any deductions).
    income_type   : 'EmployeeSalary' | 'CivilServant' | 'SelfEmployedIncome'
                    (case-insensitive).
    fraction      : Part-time factor in (0, 1]. Scales effective gross before tax.

    Returns
    -------
    float — Monthly net income in EUR, rounded to 2 decimals. 0.0 for zero or
            negative effective gross. Always 0 <= net <= effective gross.

    Raises
    ------
    ValueError — If income_type is unsupported, or fraction not in (0, 1].
    """
    it = _normalise(income_type)
    if not (0.0 < fraction <= 1.0):
        raise ValueError(f"fraction must be in (0, 1] — got {fraction}.")

    effective_gross = gross_monthly * fraction
    if effective_gross <= 0.0:
        return 0.0

    comp = _components_annual(effective_gross * _MONTHS, it)
    return round(comp["net_annual"] / _MONTHS, 2)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer social contribution rate as a decimal for the income type.

    EmployeeSalary / CivilServant: Class A employer PRSI. The representative
    HIGHER-band blended 2025 rate (11.175 %) is returned; the lower rate
    (8.925 %) applies only where weekly pay is <= EUR 527, which this
    income-type-only signature cannot distinguish.

    SelfEmployedIncome: 0.0 — the self-employed pay only their own Class S PRSI;
    there is no employer contribution.
    """
    it = _normalise(income_type)
    if it in _SE_TYPES:
        return _PRSI_EMPLOYER_SELF_EMPLOYED
    return _PRSI_EMPLOYER_CLASS_A_HIGHER_BLENDED


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Detailed monthly/annual computation breakdown (transparency & unit testing).

    Mirrors the role of tax_engine_be.breakdown so the engine slots into the
    registry's documented interface. Defaults to EmployeeSalary.
    """
    it = _normalise(income_type)

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "income_tax_monthly": 0.0, "usc_monthly": 0.0, "prsi_monthly": 0.0,
            "asc_monthly": 0.0, "income_tax_annual": 0.0, "usc_annual": 0.0,
            "prsi_annual": 0.0, "asc_annual": 0.0, "credits_annual": 0.0,
            "net_monthly": 0.0, "net_annual": 0.0, "effective_rate_pct": 0.0,
            "employer_social_rate": get_employer_social_contribution_rate(income_type),
        }

    annual_gross = gross_monthly * _MONTHS
    c            = _components_annual(annual_gross, it)
    net_monthly  = round(c["net_annual"] / _MONTHS, 2)
    eff_rate     = round((1.0 - net_monthly / gross_monthly) * 100, 2)

    return {
        "gross_monthly":        gross_monthly,
        "income_type":          income_type,
        "income_tax_monthly":   round(c["income_tax"] / _MONTHS, 2),
        "usc_monthly":          round(c["usc"] / _MONTHS, 2),
        "prsi_monthly":         round(c["prsi"] / _MONTHS, 2),
        "asc_monthly":          round(c["asc"] / _MONTHS, 2),
        "income_tax_annual":    round(c["income_tax"], 2),
        "usc_annual":           round(c["usc"], 2),
        "prsi_annual":          round(c["prsi"], 2),
        "asc_annual":           round(c["asc"], 2),
        "credits_annual":       round(c["credits"], 2),
        "net_monthly":          net_monthly,
        "net_annual":           round(c["net_annual"], 2),
        "effective_rate_pct":   eff_rate,
        "employer_social_rate": get_employer_social_contribution_rate(income_type),
    }