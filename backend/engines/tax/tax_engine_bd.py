"""
tax_engine_bd.py — Bangladesh Personal Income Tax Engine (FY2024-25 / AY2025-26)

Computes monthly net take-home income from gross monthly income for three income
types, working natively in Bangladeshi Taka (BDT) — like the JP engine works in JPY:

    EmployeeSalary      — Private-sector employees
    CivilServant        — Government employees (subject to GPF)
    SelfEmployedIncome  — Self-employed / business / professional income

All figures reflect the FY2024-25 income year (1 July 2024 – 30 June 2025),
i.e. Assessment Year 2025-26, under the Income Tax Act 2023 (Act No. 12 of 2023)
as amended by the Finance Act 2024 (assented 30 June 2024). Payroll items
(Provident Fund, GPF, WPPF, gratuity) derive from separate legislation noted
inline.

KEY STRUCTURAL FACTS ABOUT BANGLADESH (these shape the model)
-------------------------------------------------------------
1. There is NO broad-based mandatory social-security payroll tax in Bangladesh —
   no NSSO/FICA-style universal deduction. (Income Tax Act 2023; Bangladesh
   Labour Act 2006.) This is the single most important difference from the
   Belgian reference engine.
2. Private-sector Provident Fund is CONDITIONAL, not universal: it exists only
   where an employer operates a recognised fund and ≥75% of workers demand it
   in writing (Bangladesh Labour Act 2006, s.264(10)). It is therefore NOT an
   automatic/universal deduction and is excluded from the EmployeeSalary
   mandatory withholding by default (see _EMPLOYEE_PF_RATE_ON_BASIC).
3. Government employees pay General Provident Fund (GPF) at a minimum of 5% of
   *basic* pay — employee-only, the government does not match (GPF Rules 1979).
4. Employer "social contributions" in the Belgian sense do not exist as a
   statutory salary percentage. PF matching is conditional; WPPF is profit-based
   (5% of net profit), not salary-based. get_employer_social_contribution_rate()
   therefore returns 0.0 by default — see its docstring and the # TODO there.
5. The salaried standard deduction (replacing the old house-rent / medical /
   conveyance exemptions, all abolished by the Income Tax Act 2023) is the LOWER
   of one-third of employment income or BDT 450,000 per year (FY2024-25).
6. A location-based MINIMUM TAX (BDT 5,000 / 4,000 / 3,000) applies to anyone
   whose income exceeds the tax-free threshold. The ICM has no location data, so
   the Dhaka/Chattogram default (BDT 5,000) is used — see # TODO: verify.

NOT MODELLED (require personal data the ICM does not have — per the task brief,
opt-in / means-tested items are intentionally excluded):
    - Investment tax rebate (lower of BDT 1,000,000 / 15% of actual investment /
      3% of taxable income — Income Tax Act 2023, s.78). Requires real investment
      amounts; assuming any investment would overstate net income. Excluded.
    - Higher tax-free thresholds for women, senior citizens (65+), persons with
      disabilities, third-gender taxpayers and freedom fighters. Requires
      demographic data. The general BDT 350,000 threshold is used for all.
    - Net-wealth surcharge (10%–35% of tax payable above BDT 40m net wealth).
      Requires a wealth balance the ICM does not track. Excluded.

Public API (task interface contract)
------------------------------------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0) -> float
    get_employer_social_contribution_rate(income_type)            -> float

Also provided for parity with the ICM registry / test harness:
    breakdown(gross_monthly, income_type="EmployeeSalary")        -> dict
    _apply_pit_slabs(annual_taxable_income)                       -> float (internal)

Currency: BDT throughout. Annual figures are converted to monthly by /12.
Sources: Income Tax Act 2023 (Act 12/2023); Finance Act 2024; NBR "Income Tax
at a Glance" AY2025-26; Bangladesh Labour Act 2006; GPF Rules 1979; corroborated
via PwC Worldwide Tax Summaries (Bangladesh, AY2025-26).
"""

from __future__ import annotations

# Currency this engine computes in. The simulator reads this and applies
# EUR<->BDT conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "BDT"

import math

# ── Calendar ─────────────────────────────────────────────────────────────────
_MONTHS: int = 12  # ICM works in monthly gross; annualise by *12, de-annualise by /12

# ── 1. Personal income tax slabs — FY2024-25 / AY2025-26 ─────────────────────
# Income Tax Act 2023 (Act No. 12 of 2023) as amended by the Finance Act 2024.
# Seven progressive bands; the first BDT 350,000 is the general tax-free band.
# A new top rate of 30% was introduced for FY2024-25 (was 25% previously).
# Expressed as cumulative ANNUAL upper bounds (BDT) with the marginal rate that
# applies up to that bound. The 0% first band encodes the tax-free threshold.
_PIT_SLABS: list[tuple[float, float]] = [
    (350_000.0, 0.00),    # First 350,000 — tax free (general taxpayer)
    (450_000.0, 0.05),    # Next 100,000  @ 5%
    (850_000.0, 0.10),    # Next 400,000  @ 10%
    (1_350_000.0, 0.15),  # Next 500,000  @ 15%
    (1_850_000.0, 0.20),  # Next 500,000  @ 20%
    (3_850_000.0, 0.25),  # Next 2,000,000 @ 25%
    (math.inf, 0.30),     # Remainder      @ 30%  (new top rate, Finance Act 2024)
]

# General tax-free threshold (BDT/year). Equal to the top of the 0% band above.
# Higher category thresholds exist but are NOT modelled (no demographic data):
_TAX_FREE_THRESHOLD_GENERAL: float = 350_000.0   # general taxpayer
_TAX_FREE_THRESHOLD_WOMEN_SENIOR65: float = 400_000.0  # women & age 65+ (not modelled)
_TAX_FREE_THRESHOLD_DISABLED: float = 475_000.0  # persons w/ disability / third gender (not modelled)
_TAX_FREE_THRESHOLD_FREEDOM_FIGHTER: float = 500_000.0  # war-wounded freedom fighters (not modelled)

# ── 2. Salaried standard deduction — FY2024-25 ───────────────────────────────
# Income Tax Act 2023, 6th Schedule (Part 1) as amended by Finance Act 2024.
# Exempt portion of employment income = LOWER of one-third of employment income
# or BDT 450,000/year. Replaced the abolished house-rent/medical/conveyance
# exemptions. Applies to EmployeeSalary and CivilServant (employment income only).
# NB: raised to BDT 500,000 from FY2025-26 — see # TODO if re-targeting that year.
_SALARY_EXEMPTION_RATE: float = 1.0 / 3.0   # one-third of employment income
_SALARY_EXEMPTION_CAP_ANNUAL: float = 450_000.0  # BDT/year cap (FY2024-25)

# ── 3. Minimum tax (location-based) — FY2024-25 ──────────────────────────────
# Income Tax Act 2023, s.163 / NBR. Applies where total income exceeds the
# tax-free threshold; payable tax = max(computed tax, location minimum).
_MIN_TAX_DHAKA_CHATTOGRAM: float = 5_000.0  # Dhaka N/S & Chattogram city corp.
_MIN_TAX_OTHER_CITY_CORP: float = 4_000.0   # other city corporations
_MIN_TAX_ELSEWHERE: float = 3_000.0         # any other area
# ICM has no taxpayer location → default to the highest/most common band.
# TODO: verify — location is unknown; Dhaka/Chattogram (5,000) assumed. From
# FY2025-26 this becomes a flat BDT 5,000 nationwide regardless of location.
_DEFAULT_MIN_TAX_ANNUAL: float = _MIN_TAX_DHAKA_CHATTOGRAM

# ── 4. Employee-side mandatory contributions ─────────────────────────────────
# Private-sector Provident Fund: employee 7–8% of *basic* (Bangladesh Labour Act
# 2006, s.264(9)). CONDITIONAL — only where a recognised fund exists and ≥75% of
# workers demand it (s.264(10)). Because it is neither automatic nor universal,
# it is NOT withheld for EmployeeSalary by default. The rate is retained as a
# named constant so a caller with fund-specific data can opt in.
_EMPLOYEE_PF_RATE_ON_BASIC: float = 0.08  # 8% of basic where a recognised PF exists
_EMPLOYEE_PF_IS_UNIVERSAL: bool = False   # NOT mandatory across the private sector

# Civil-servant GPF: minimum 5% of *basic* pay, employee-only, compulsory after
# 2 years' service (General Provident Fund Rules, 1979). Reduces take-home cash.
# It is a savings contribution (not a tax) and is NOT a deduction from taxable
# income (it only feeds the investment rebate, which the ICM does not model).
_GPF_RATE_ON_BASIC: float = 0.05  # minimum statutory GPF rate (5% of basic)

# Basic pay as a fraction of gross. Bangladeshi private and public pay structures
# conventionally set basic ≈ 50% of gross (remainder = house-rent/medical/other
# allowances). Used to convert basic-pay-based PF/GPF rates to a share of gross.
# TODO: verify — 50% is the prevailing convention, not a statutory figure; actual
# basic share varies by employer and pay scale.
_BASIC_FRACTION_OF_GROSS: float = 0.50

# ── 5. Employer-side contributions ───────────────────────────────────────────
# Bangladesh has NO statutory employer social-security charge expressed as a % of
# salary. Employer PF matching (7–8% of basic) is conditional on a recognised fund
# existing; WPPF (5% of net profit, Bangladesh Labour Act 2006, s.234) is
# profit-based, not salary-based; gratuity is event-based. The mandatory, universal
# employer social-contribution rate on salary is therefore 0.0.
_EMPLOYER_SOCIAL_RATE_DEFAULT: float = 0.0
# For reference only (NOT applied automatically): employer PF match where a
# recognised fund exists, expressed on basic pay.
_EMPLOYER_PF_MATCH_ON_BASIC: float = 0.08  # 8% of basic, conditional

# ── Income-type sets (case-insensitive, spaces stripped) ─────────────────────
_EMPLOYMENT_TYPES: frozenset[str] = frozenset({"employeesalary", "civilservant"})
_SE_TYPES: frozenset[str] = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str] = _EMPLOYMENT_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _normalise_type(income_type: str) -> str:
    """Lower-case, strip surrounding/internal spaces for case-insensitive matching."""
    return income_type.strip().lower().replace(" ", "")


def _apply_pit_slabs(annual_taxable_income: float) -> float:
    """
    Apply the FY2024-25 Bangladesh PIT slab schedule to annual taxable income (BDT).

    Returns the gross annual income tax BEFORE the minimum-tax floor, the
    investment rebate (not modelled), and the net-wealth surcharge (not modelled).
    The 0% first band encodes the BDT 350,000 general tax-free threshold.
    """
    if annual_taxable_income <= 0.0:
        return 0.0

    tax = 0.0
    prev = 0.0
    for upper, rate in _PIT_SLABS:
        if annual_taxable_income <= prev:
            break
        band = min(annual_taxable_income, upper) - prev
        tax += band * rate
        prev = upper
    return tax


def _salary_standard_exemption(annual_employment_income: float) -> float:
    """
    Exempt portion of employment income (FY2024-25): lower of one-third of
    employment income or BDT 450,000/year. Employment income only.
    """
    return min(
        annual_employment_income * _SALARY_EXEMPTION_RATE,
        _SALARY_EXEMPTION_CAP_ANNUAL,
    )


def _annual_income_tax(annual_gross: float, income_type_norm: str) -> float:
    """
    Annual income tax (BDT) including the location-based minimum-tax floor.

    EmployeeSalary / CivilServant: taxable = gross − salaried standard exemption.
    SelfEmployedIncome: the ICM input is treated as net professional income
        (already after business expenses, which the ICM does not itemise), so the
        slabs apply directly with no salaried standard exemption.
    """
    if income_type_norm in _EMPLOYMENT_TYPES:
        taxable = max(0.0, annual_gross - _salary_standard_exemption(annual_gross))
    else:  # self-employed
        taxable = max(0.0, annual_gross)

    computed = _apply_pit_slabs(taxable)

    # Minimum tax bites only when total income exceeds the tax-free threshold.
    # NOTE: this creates a small, legally-mandated non-monotonic "cliff" in net
    # income in the narrow band just above the threshold (income just over
    # 350,000/yr pays the full 5,000 minimum). This is a feature of Bangladeshi
    # law, not a bug; realistic salary sampling away from that band is monotone.
    if annual_gross > _TAX_FREE_THRESHOLD_GENERAL:
        return max(computed, _DEFAULT_MIN_TAX_ANNUAL)
    return computed


def _employee_mandatory_contribution_annual(
    annual_gross: float, income_type_norm: str
) -> float:
    """
    Mandatory employee-side cash contribution (BDT/year) that reduces take-home.

    EmployeeSalary      : 0 — private-sector PF is conditional, not universal.
    CivilServant        : GPF at 5% of basic (basic ≈ 50% of gross).
    SelfEmployedIncome  : 0 — no mandatory scheme (Universal Pension is voluntary).
    """
    if income_type_norm == "civilservant":
        return annual_gross * _BASIC_FRACTION_OF_GROSS * _GPF_RATE_ON_BASIC
    if income_type_norm == "employeesalary" and _EMPLOYEE_PF_IS_UNIVERSAL:
        return annual_gross * _BASIC_FRACTION_OF_GROSS * _EMPLOYEE_PF_RATE_ON_BASIC
    return 0.0


def _net_monthly_core(annual_gross: float, income_type_norm: str) -> float:
    """
    Core computation shared by compute_net_monthly and breakdown.
    Returns net monthly take-home (BDT, rounded to 2 dp).
    net = gross − income tax − mandatory employee contribution (e.g. GPF).
    """
    annual_tax = _annual_income_tax(annual_gross, income_type_norm)
    annual_contrib = _employee_mandatory_contribution_annual(annual_gross, income_type_norm)
    net_annual = annual_gross - annual_tax - annual_contrib
    return round(net_annual / _MONTHS, 2)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net take-home income (BDT) for a Bangladeshi resident, FY2024-25.

    Parameters
    ----------
    gross_monthly : Monthly gross income in BDT (before tax / contributions).
                    For SelfEmployedIncome this is treated as net professional
                    income (already after deductible business expenses).
    income_type   : 'EmployeeSalary' | 'CivilServant' | 'SelfEmployedIncome'
                    (case-insensitive).
    fraction      : Part-time fraction (0 < fraction ≤ 1). Scales effective gross.

    Returns
    -------
    float — Monthly net take-home in BDT, rounded to 2 dp.
            Returns 0.0 for zero or negative effective gross.
            Always ≤ gross (tax and contributions are non-negative).

    Raises
    ------
    ValueError — if income_type is not one of the three supported types.
    """
    it = _normalise_type(income_type)
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_bd only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    effective_gross = gross_monthly * fraction
    if effective_gross <= 0.0:
        return 0.0

    return _net_monthly_core(effective_gross * _MONTHS, it)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer social contribution rate as a decimal of gross salary.

    Bangladesh has NO statutory employer social-security charge expressed as a
    percentage of salary, for any of the three income types:
        - Employer Provident Fund matching (7–8% of basic) is CONDITIONAL on a
          recognised fund existing and ≥75% of workers demanding it
          (Bangladesh Labour Act 2006, s.264).
        - WPPF (5% of net profit, s.234) is profit-based, not salary-based.
        - Gratuity is event-based (≥30 days' wages per year of service on exit).
        - GPF (civil servants) is employee-only; the government does not match.
    The mandatory, universal employer rate on salary is therefore 0.0.

    # TODO: verify per deployment — if the ICM later models companies that operate
    # a recognised provident fund, the employer match is _EMPLOYER_PF_MATCH_ON_BASIC
    # (8%) of basic pay, i.e. ≈ _EMPLOYER_PF_MATCH_ON_BASIC * _BASIC_FRACTION_OF_GROSS
    # (≈ 4%) of gross. It is omitted here because it is not statutory/universal.

    Raises
    ------
    ValueError — if income_type is not one of the three supported types.
    """
    it = _normalise_type(income_type)
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_bd only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    return _EMPLOYER_SOCIAL_RATE_DEFAULT


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Detailed FY2024-25 computation breakdown for a given monthly gross (BDT).
    Provided for transparency, reporting, and unit-testing individual steps;
    parity with the ICM registry interface. Defaults to EmployeeSalary.

    Returns a dict with keys:
        gross_monthly, income_type,
        salary_exemption_annual, annual_taxable, annual_tax, monthly_tax,
        employee_contribution_annual, employee_contribution_monthly,
        employer_social_rate, net_monthly, effective_rate_pct
    """
    it = _normalise_type(income_type)
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_bd only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly,
            "income_type": income_type,
            "salary_exemption_annual": 0.0,
            "annual_taxable": 0.0,
            "annual_tax": 0.0,
            "monthly_tax": 0.0,
            "employee_contribution_annual": 0.0,
            "employee_contribution_monthly": 0.0,
            "employer_social_rate": get_employer_social_contribution_rate(income_type),
            "net_monthly": 0.0,
            "effective_rate_pct": 0.0,
        }

    annual_gross = gross_monthly * _MONTHS

    if it in _EMPLOYMENT_TYPES:
        exemption = _salary_standard_exemption(annual_gross)
        taxable = max(0.0, annual_gross - exemption)
    else:
        exemption = 0.0
        taxable = max(0.0, annual_gross)

    annual_tax = _annual_income_tax(annual_gross, it)
    annual_contrib = _employee_mandatory_contribution_annual(annual_gross, it)
    net_monthly = _net_monthly_core(annual_gross, it)
    eff_rate = round((1.0 - net_monthly / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly": gross_monthly,
        "income_type": income_type,
        "salary_exemption_annual": round(exemption, 2),
        "annual_taxable": round(taxable, 2),
        "annual_tax": round(annual_tax, 2),
        "monthly_tax": round(annual_tax / _MONTHS, 2),
        "employee_contribution_annual": round(annual_contrib, 2),
        "employee_contribution_monthly": round(annual_contrib / _MONTHS, 2),
        "employer_social_rate": get_employer_social_contribution_rate(income_type),
        "net_monthly": net_monthly,
        "effective_rate_pct": eff_rate,
    }