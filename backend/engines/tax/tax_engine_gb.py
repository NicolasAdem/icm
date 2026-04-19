"""
tax_engine_gb.py — United Kingdom Personal Income Tax Engine (2025/26)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees
    CivilServant        — Public-sector employees (taxed identically to employees
                          under UK law; no separate PAYE regime exists)
    SelfEmployedIncome  — Self-employed (sole traders)

All figures reflect the 2025/26 UK tax year (6 April 2025 – 5 April 2026).

Tax parameters
--------------
    Income Tax (England, Wales & Northern Ireland):
        Personal Allowance:     £12,570           (frozen until April 2028)
        Basic rate:             20 %  on £0–£37,700 above PA
        Higher rate:            40 %  on £37,701–£112,570 above PA
                                      (i.e. gross £50,271–£125,140)
        Additional rate:        45 %  on income above £125,140
        PA taper:               PA reduces £1 per £2 of income over £100,000;
                                reaches zero at £125,140

    Employee National Insurance (Class 1 primary):
        Primary Threshold:      £1,048/month  (£12,570/year — frozen)
        Upper Earnings Limit:   £4,189/month  (£50,270/year — frozen)
        Main rate (PT→UEL):     8 %
        Upper rate (>UEL):      2 %

    Self-Employed National Insurance:
        Class 2:                compulsorily abolished April 2024; treated as
                                paid at no cost if profits ≥ Small Profits
                                Threshold (£6,845). Not modelled as a cash cost.
        Class 4 lower limit:    £12,570/year  (= PT, frozen)
        Class 4 upper limit:    £50,270/year  (= UEL, frozen)
        Class 4 main rate:      6 %  on profits £12,570–£50,270
        Class 4 upper rate:     2 %  on profits above £50,270

    Employer National Insurance (Class 1 secondary — Autumn Budget 2024):
        Rate (from 6 April 2025): 15 %  (was 13.8 %)
        Secondary Threshold:    £5,000/year  (was £9,100 — frozen until April 2028)

    Standard deductions:
        There is no Belgian-style percentage professional expense deduction for
        employees in the UK. The Personal Allowance is the only universal
        deduction applied here. Flat-rate job expenses (ITEPA 2003 s.336)
        are occupation-specific and opt-in; not modelled.

    Net income floor:   35 % of gross (avoids rounding artefacts at low incomes;
                        consistent with other ICM engines)

Note on Scottish taxpayers
--------------------------
Scotland operates a six-band income tax structure (19 %/20 %/21 %/42 %/45 %/48 %)
that diverges from the rest of the UK above the Basic rate. This engine models
England/Wales/Northern Ireland rates only, which is appropriate for a UK-wide
default. A future `tax_engine_gb_scotland.py` can extend this for S-code taxpayers.

Sources
-------
    GOV.UK — "Income Tax rates and Personal Allowances"
             https://www.gov.uk/income-tax-rates  (accessed 2025-04)
    GOV.UK — "Rates and thresholds for employers 2025 to 2026"
             https://www.gov.uk/guidance/rates-and-thresholds-for-employers-2025-to-2026
    GOV.UK — "Self-employed National Insurance rates"
             https://www.gov.uk/self-employed-national-insurance-rates
    GOV.UK — "Changes to Class 1 NICs Secondary Threshold and Employment Allowance"
             https://www.gov.uk/government/publications/changes-to-the-class-1-...
    HMRC   — "Rates and allowances: National Insurance contributions"
             https://www.gov.uk/government/publications/rates-and-allowances-national-insurance-contributions
    House of Commons Library — CBP-10237 "Direct taxes: Rates and allowances 2025/26"
    Scottish Government — "Scottish Income Tax 2025 to 2026: factsheet"
             https://www.gov.scot/publications/scottish-income-tax-2025-2026-factsheet
"""

# Module-level currency declaration consumed by the tax-engine dispatcher in
# backend/simulators/simulator_finances_of_person.py. The dispatcher reads
# getattr(engine_module, "ENGINE_CURRENCY", "EUR") and converts EUR ↔ GBP
# around the compute_net_monthly call. Without this constant the dispatcher
# would pass EUR amounts into an engine that expects GBP, producing wrong
# net-income figures for every UK client.
ENGINE_CURRENCY: str = "GBP"

# ── 2025/26 UK tax constants ──────────────────────────────────────────────────

# Income Tax — England, Wales & Northern Ireland
# Source: GOV.UK "Income Tax rates and Personal Allowances"; frozen by HMRC
#         through April 2028 (Autumn Budget 2022, maintained in Autumn Budget 2024)
_PERSONAL_ALLOWANCE: float    = 12_570.0    # Annual tax-free personal allowance (£)
_BASIC_RATE_BAND: float       = 37_700.0    # Width of the basic rate band above PA (£)
_HIGHER_RATE_THRESHOLD: float = 50_270.0    # Gross income where 40 % kicks in (PA + band, £)
_ADDITIONAL_RATE_THRESHOLD: float = 125_140.0  # Gross income where 45 % kicks in (£)
_PA_TAPER_START: float        = 100_000.0   # PA taper begins at this gross income (£)
                                            # PA reduces £1/£2 above this; zero at £125,140

# PIT brackets expressed as (width of taxable band above PA, rate).
# "Taxable above PA" = annual_gross − effective_PA (after taper).
# Source: ITEPA 2003 ss.10–12; Finance Act 2022 (threshold freeze); Budget 2024
_HIGHER_RATE_BAND: float = (
    _ADDITIONAL_RATE_THRESHOLD - _PERSONAL_ALLOWANCE - _BASIC_RATE_BAND
)  # Width of the 40 % band above PA: 125,140 − 12,570 − 37,700 = 74,870

# PIT brackets expressed as (WIDTH of band above PA, rate).
# The loop accumulates prev += width, so each entry is a width, not an upper bound.
# Band 1 covers taxable £0–£37,700        (gross £12,570–£50,270)  → 20 %
# Band 2 covers taxable £37,701–£112,570  (gross £50,271–£125,140) → 40 %
# Band 3 covers taxable above £112,570    (gross above £125,140)   → 45 %
_PIT_BRACKETS: list[tuple[float, float]] = [
    (_BASIC_RATE_BAND,    0.20),   # width £37,700  → 20 %
    (_HIGHER_RATE_BAND,   0.40),   # width £74,870  → 40 %
    (float("inf"),        0.45),   # unbounded      → 45 %
]

# Employee National Insurance — Class 1 primary contributions
# Source: GOV.UK "Rates and thresholds for employers 2025 to 2026";
#         Social Security Contributions and Benefits Act 1992; NIC rates frozen
_EMP_NIC_PT_MONTHLY: float    = 1_048.0    # Primary Threshold (monthly, £) — £12,570/yr
_EMP_NIC_UEL_MONTHLY: float   = 4_189.0    # Upper Earnings Limit (monthly, £) — £50,270/yr
_EMP_NIC_MAIN_RATE: float     = 0.08       # 8 % main rate (PT to UEL); cut from 10 % Apr 2024
_EMP_NIC_UPPER_RATE: float    = 0.02       # 2 % upper rate (above UEL)

# Employer National Insurance — Class 1 secondary contributions
# Source: GOV.UK policy paper on Autumn Budget 2024 employer NIC changes;
#         effective 6 April 2025
_EMPLOYER_NIC_RATE: float     = 0.15       # 15 % from April 2025 (was 13.8 %)
_EMPLOYER_NIC_ST_ANNUAL: float = 5_000.0   # Secondary Threshold (annual, £); frozen Apr 2028
_EMPLOYER_NIC_ST_MONTHLY: float = round(_EMPLOYER_NIC_ST_ANNUAL / 12, 4)  # ≈ £416.67/month

# Self-Employed National Insurance — Class 4
# Source: GOV.UK "Self-employed National Insurance rates"; NICA 2015 s.5 (Class 2
#         abolition effective April 2024); Class 4 rates per Finance Act 2024
_SE_C4_LPL_ANNUAL: float      = 12_570.0   # Lower Profits Limit (= employee PT, £/yr)
_SE_C4_UPL_ANNUAL: float      = 50_270.0   # Upper Profits Limit (= employee UEL, £/yr)
_SE_C4_MAIN_RATE: float       = 0.06       # 6 % on profits £12,570–£50,270; cut from 9 % Apr 2024
_SE_C4_UPPER_RATE: float      = 0.02       # 2 % on profits above £50,270

# Miscellaneous
_NET_INCOME_FLOOR_RATE: float = 0.35       # Minimum net as fraction of gross (ICM convention)
_MONTHS: int                  = 12

# Supported income types (case-insensitive matching)
_EMPLOYEE_TYPES: frozenset[str] = frozenset({"employeesalary", "civilservant"})
_SE_TYPES: frozenset[str]       = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str]  = _EMPLOYEE_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _effective_personal_allowance(annual_gross: float) -> float:
    """
    Return the effective Personal Allowance after the £100,000 income taper.

    The PA reduces by £1 for every £2 of adjusted net income above £100,000,
    reaching zero at £125,140.

    Source: ICTA 1988 s.35 as amended; ITA 2007 s.35; confirmed in Finance
    Act 2021 (freeze) and Autumn Budget 2024 (no change to taper).
    """
    if annual_gross <= _PA_TAPER_START:
        return _PERSONAL_ALLOWANCE
    reduction = (annual_gross - _PA_TAPER_START) / 2.0
    return max(0.0, _PERSONAL_ALLOWANCE - reduction)


def _apply_pit_brackets(taxable_above_pa: float) -> float:
    """
    Apply the 2025/26 UK Income Tax bracket schedule.

    Parameters
    ----------
    taxable_above_pa : Annual income above the effective Personal Allowance (£).

    Returns
    -------
    Annual income tax liability (£).  Excludes Scottish income tax surcharges and
    devolved Welsh rates (identical to England rates in 2025/26).
    """
    if taxable_above_pa <= 0.0:
        return 0.0

    tax  = 0.0
    prev = 0.0
    for width, rate in _PIT_BRACKETS:
        upper = prev + width
        if taxable_above_pa <= prev:
            break
        band  = min(taxable_above_pa, upper) - prev
        tax  += band * rate
        prev  = upper
    return tax


def _employee_nic_annual(annual_gross: float) -> float:
    """
    Compute annual Class 1 primary (employee) National Insurance contributions.

    Calculated on a monthly basis (as HMRC applies the thresholds per pay period)
    then annualised.  Rates: 8 % on monthly earnings between PT and UEL; 2 % above UEL.

    Source: Social Security Contributions and Benefits Act 1992 (as amended);
    GOV.UK "Rates and thresholds for employers 2025 to 2026".
    """
    monthly_gross = annual_gross / _MONTHS
    nic_monthly = (
        _EMP_NIC_MAIN_RATE  * max(0.0, min(monthly_gross, _EMP_NIC_UEL_MONTHLY) - _EMP_NIC_PT_MONTHLY)
        + _EMP_NIC_UPPER_RATE * max(0.0, monthly_gross - _EMP_NIC_UEL_MONTHLY)
    )
    return nic_monthly * _MONTHS


def _se_nic_annual(annual_gross: float) -> float:
    """
    Compute annual self-employed National Insurance contributions (Class 4 only).

    Class 2 NIC was compulsorily abolished from 6 April 2024 (NICA 2015 s.5).
    Class 4 is levied on net profits: 6 % on profits £12,570–£50,270; 2 % above.

    Source: GOV.UK "Self-employed National Insurance rates"; Finance Act 2024.
    """
    c4 = (
        _SE_C4_MAIN_RATE  * max(0.0, min(annual_gross, _SE_C4_UPL_ANNUAL) - _SE_C4_LPL_ANNUAL)
        + _SE_C4_UPPER_RATE * max(0.0, annual_gross - _SE_C4_UPL_ANNUAL)
    )
    return c4


def _net_monthly_from_annual(
    annual_gross: float,
    gross_monthly: float,
    income_type_lower: str,
) -> float:
    """
    Core tax computation — shared by compute_net_monthly and breakdown.

    Returns net monthly income (£, rounded to 2 decimal places).
    Floor is applied: net ≥ 35 % of gross_monthly.
    """
    if income_type_lower in _EMPLOYEE_TYPES:
        nic_annual = _employee_nic_annual(annual_gross)
    else:
        nic_annual = _se_nic_annual(annual_gross)

    eff_pa         = _effective_personal_allowance(annual_gross)
    after_nic      = annual_gross - nic_annual
    taxable        = max(0.0, after_nic - eff_pa)
    annual_tax     = _apply_pit_brackets(taxable)
    net_annual     = annual_gross - nic_annual - annual_tax
    net_monthly    = round(net_annual / _MONTHS, 2)
    floor          = round(gross_monthly * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly, floor)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """
    Compute monthly net take-home pay for a UK resident in 2025/26.

    Parameters
    ----------
    gross_monthly   : Monthly gross income in GBP (before any deductions).
    income_type     : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                      (case-insensitive).  CivilServant and EmployeeSalary are
                      treated identically — UK tax law does not distinguish them.
    fraction_of_time: Part-time factor (1.0 = full-time).  Scales the effective
                      gross before tax computation.

    Returns
    -------
    float — Monthly net income in GBP, rounded to 2 decimal places.
            Always ≥ 35 % of gross_monthly (floor clamping).
            Returns 0.0 for zero or negative gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_gb only handles EmployeeSalary, CivilServant, and "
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


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer-side National Insurance contribution rate as a decimal.

    For all three income types the Class 1 secondary (employer) NIC rate is 15 %,
    introduced by the Autumn Budget 2024 and effective from 6 April 2025.

    Note: self-employed workers have no employer per se; 15 % is returned as the
    notional rate for ICM modelling consistency (represents the market rate a
    client/employer would face if the work were on a payroll basis).

    Source: GOV.UK policy paper "Changes to the Class 1 NICs Secondary Threshold
    and the Employment Allowance from 6 April 2025" (published October 2024).

    Returns
    -------
    float — 0.15 for all income types.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_gb only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    return _EMPLOYER_NIC_RATE   # 0.15 for all types


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Return a detailed tax computation breakdown for a given monthly gross income.

    Intended for transparency, reporting, and unit-testing individual steps.

    Returns a dict with keys:
        gross_monthly        — input gross income (GBP/month)
        income_type          — income type used
        nic_monthly          — employee/SE NIC (GBP/month)
        nic_annual           — employee/SE NIC (GBP/year)
        effective_pa         — personal allowance after taper (GBP/year)
        taxable_income       — annual income subject to income tax (GBP/year)
        annual_tax           — income tax payable (GBP/year)
        monthly_tax          — income tax payable (GBP/month)
        net_monthly          — final net take-home (GBP/month)
        effective_rate_pct   — effective total deduction rate as a percentage
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_gb only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "nic_monthly": 0.0, "nic_annual": 0.0,
            "effective_pa": _PERSONAL_ALLOWANCE, "taxable_income": 0.0,
            "annual_tax": 0.0, "monthly_tax": 0.0,
            "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    annual_gross   = gross_monthly * _MONTHS

    if it in _EMPLOYEE_TYPES:
        nic_annual = _employee_nic_annual(annual_gross)
    else:
        nic_annual = _se_nic_annual(annual_gross)

    nic_monthly    = round(nic_annual / _MONTHS, 2)
    eff_pa         = _effective_personal_allowance(annual_gross)
    after_nic      = annual_gross - nic_annual
    taxable        = max(0.0, after_nic - eff_pa)
    annual_tax     = _apply_pit_brackets(taxable)
    monthly_tax    = round(annual_tax / _MONTHS, 2)
    net_monthly    = _net_monthly_from_annual(annual_gross, gross_monthly, it)
    eff_rate       = round((1.0 - net_monthly / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly":      gross_monthly,
        "income_type":        income_type,
        "nic_monthly":        nic_monthly,
        "nic_annual":         round(nic_annual, 2),
        "effective_pa":       round(eff_pa, 2),
        "taxable_income":     round(taxable, 2),
        "annual_tax":         round(annual_tax, 2),
        "monthly_tax":        monthly_tax,
        "net_monthly":        net_monthly,
        "effective_rate_pct": eff_rate,
    }