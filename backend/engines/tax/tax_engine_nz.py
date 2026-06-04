"""
tax_engine_nz.py — New Zealand Personal Income Tax Engine (Tax Year 2025)

Computes monthly net (take-home) income from gross monthly income for three
income types, mirroring the interface of the Belgian reference engine
(tax_engine_be.py):

    EmployeeSalary      — PAYE wage/salary earner (private sector)
    CivilServant        — PAYE wage/salary earner (public sector)
    SelfEmployedIncome  — Sole trader / contractor taxed on net profit

────────────────────────────────────────────────────────────────────────────
CURRENCY: NZD (New Zealand dollars), NOT EUR.
────────────────────────────────────────────────────────────────────────────
New Zealand legislates every threshold in NZD and has no EUR-denominated
figures. This engine is therefore NZD-native, exactly as the registry already
documents for the JPY-native (JP) and IDR-native (ID) engines. The ICM
front-end / FX layer is responsible for any NZD↔display-currency conversion;
this module never converts currency. The ICM's "all thresholds in EUR" note in
the task brief does not apply to New Zealand and would produce wrong numbers if
forced — see the MODELLING NOTES block below.

────────────────────────────────────────────────────────────────────────────
STRUCTURAL DIFFERENCES FROM A EUROPEAN ("Belgian-style") ENGINE
────────────────────────────────────────────────────────────────────────────
New Zealand has NO general employee/employer social-security contribution
system comparable to Belgian NSSO. There is:
    • no salary-funded state pension contribution (NZ Super is funded from
      general taxation),
    • no mandatory health contribution (health is tax-funded),
    • no unemployment-insurance contribution.

The only mandatory salary-linked levies are the ACC (accident compensation)
levies under the Accident Compensation Act 2001:
    • ACC Earners' Levy   — employee-side, deducted via PAYE (also paid by the
                            self-employed on their own account).
    • ACC Work Levy       — EMPLOYER-side, industry/occupation specific (paid by
                            the self-employed on their own account too).
    • Working Safer Levy  — EMPLOYER-side, flat rate (also self-employed).

KiwiSaver (retirement savings) is opt-out/auto-enrolment with an EMPLOYEE-
elected contribution rate (3/4/6/8/10 %) plus a compulsory 3 % employer
contribution. Because the employee rate and enrolment status are personal data
the ICM does not hold, employee KiwiSaver is NOT deducted from take-home by
default (see _EMPLOYEE_KIWISAVER_RATE). KiwiSaver is the worker's own savings,
not a tax.

CivilServant is taxed IDENTICALLY to EmployeeSalary in New Zealand: public
servants are ordinary PAYE earners with no separate tax regime. The two types
are kept distinct only for interface parity with the ICM.

────────────────────────────────────────────────────────────────────────────
TAX-YEAR SELECTION
────────────────────────────────────────────────────────────────────────────
NZ tax year = 1 April → 31 March. The 31 July 2024 Budget-2024 threshold
increase took effect mid-year, so the strict "2024-25" year (1 Apr 2024–31 Mar
2025) used IRD *composite* PAYE rates (extra 12.82 / 21.64 / 30.99 % bands).
This engine implements the CLEAN full-year schedule in force from 1 April 2025
(the 2025-26 year), which is the correct schedule for a forward-looking
lifetime simulator and the one that applies to any full year at/after 1 Apr
2025. The transitional composite table is recorded in comments below for
reference but is not used (the interface has no effective-date parameter).

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0)   -> float
    get_employer_social_contribution_rate(income_type)              -> float
    breakdown(gross_monthly, income_type="EmployeeSalary")          -> dict
        (breakdown is provided for parity with tax_engine_be and for
         tax_engine_registry.get_tax_engine() consumers; the two functions
         named in the ICM interface contract are the first two.)

Primary sources (all official / authority publications, in force for TY2025):
    • Inland Revenue (IRD), "Tax rates for individuals" — PAYE schedule
      (1 Apr 2025 table + 2024-25 composite table). ird.govt.nz, upd. 2025-06-03.
    • Income Tax Act 2007, sch 1 pt A (basic tax rates).
    • IRD, "Independent earner tax credit (IETC)" — Budget 2024 settings.
    • Accident Compensation (Earners' Levy) Regulations 2025 (legislation.govt.nz)
      + ACC "Levy results" (Cabinet-confirmed 2 Dec 2024) — earners' levy / cap.
    • ACC Work Account Pricing Report 2026-2028 + ACC Levy Guidebook 2025/2026 —
      average Work levy and Working Safer levy.
    • KiwiSaver Act 2006; IRD "KiwiSaver" + Taxation (Budget Measures) Act 2025 —
      employer 3 % minimum; ESCT thresholds (1 Apr 2025).
"""

from __future__ import annotations

# Currency this engine computes in. The simulator reads this and applies
# EUR<->NZD conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "NZD"

# ── Constants: New Zealand tax parameters, Tax Year 2025 ──────────────────────
# Every figure below is a named constant citing its specific legal source.

_MONTHS: int = 12  # NZ tax year is 1 Apr–31 Mar; engine annualises monthly gross by ×12.

# ── PAYE income tax — schedule in force from 1 April 2025 (2025-26 year) ──────
# Source: IRD "Tax rates for individuals"; Income Tax Act 2007 sch 1 pt A,
# as amended by the Taxation (Budget Measures) Act 2024 (thresholds lifted on
# 31 Jul 2024; clean full-year schedule from 1 Apr 2025).
# Marginal/progressive: each rate applies only to the income slice in its band.
# (upper_bound_NZD_annual, marginal_rate)
_PAYE_BRACKETS_2025_26: list[tuple[float, float]] = [
    (15_600.0, 0.105),    # 10.5% on 0 – 15,600
    (53_500.0, 0.175),    # 17.5% on 15,601 – 53,500
    (78_100.0, 0.300),    # 30%   on 53,501 – 78,100
    (180_000.0, 0.330),   # 33%   on 78,101 – 180,000  (180k top threshold since 1 Apr 2021)
    (float("inf"), 0.390),  # 39%  on 180,001 +
]

# Transitional COMPOSITE schedule for the strict 2024-25 year (1 Apr 2024–31 Mar
# 2025), recorded for reference ONLY — not used by this engine. IRD blends the
# pre/post-31-Jul-2024 rates: 0–14,000 @10.5; 14,001–15,600 @12.82;
# 15,601–48,000 @17.5; 48,001–53,500 @21.64; 53,501–70,000 @30;
# 70,001–78,100 @30.99; 78,101–180,000 @33; 180,001+ @39. Source: IRD (same page).
# To model a full 2024-25 annual assessment, swap _PAYE_BRACKETS_2025_26 for this.

_PAYE_BRACKETS: list[tuple[float, float]] = _PAYE_BRACKETS_2025_26

# ── Independent Earner Tax Credit (IETC) — Budget 2024 settings ───────────────
# Source: IRD "Independent earner tax credit (IETC)". Range raised on 31 Jul 2024.
# Automatic for independent earners via the ME tax code or at year-end (IR3).
_IETC_MAX_ANNUAL: float        = 520.0        # $520/yr ($10/week) maximum credit
_IETC_MIN_INCOME: float        = 24_000.0     # No IETC below $24,000 taxable income
_IETC_FULL_UP_TO: float        = 66_000.0     # Full $520 up to $66,000
_IETC_ABATE_TO: float          = 70_000.0     # Phases to $0 at $70,000
_IETC_ABATEMENT_RATE: float    = 0.13         # 13c reduction per $1 over $66,000
# Whether to apply the IETC automatically. The IETC is income-tested on data the
# ICM HAS, but is excluded if the person receives Working for Families, a main
# benefit, NZ Super, or a student allowance — personal data the ICM does NOT
# have. We apply it for working-age earners on the income test alone, which is
# the common case; set False to model a beneficiary/superannuitant.
# TODO: verify — assumes earner does NOT receive WfF / benefit / NZ Super /
#       student allowance (IRD IETC exclusions); ICM cannot check these.
_APPLY_IETC: bool              = True

# ── ACC Earners' Levy (employee-side; also paid by self-employed) ─────────────
# Source: Accident Compensation (Earners' Levy) Regulations 2025; ACC "Levy
# results" (Cabinet-confirmed 2 Dec 2024). Deducted through PAYE for employees.
# The rate employers/IRD actually deduct is the GST-INCLUSIVE figure.
# 2025/26 levy year (1 Apr 2025–31 Mar 2026):
_ACC_EARNERS_LEVY_RATE: float        = 0.0167     # 1.67% GST-incl (= $1.45/$100 GST-excl)
_ACC_EARNERS_MAX_LIABLE_ANNUAL: float = 152_790.0  # Max liable earnings, reg 5 of the 2025 regs
_ACC_EARNERS_MAX_LEVY_ANNUAL: float  = 2_551.59   # = 152,790 × 1.67%, capped (ACC-published max)
# Prior year (2024/25) for reference: 1.60%, cap $142,283, max $2,276.52.
# Next year (2026/27, from 1 Apr 2026): 1.75%, cap $156,641, max $2,741.22.

# ── ACC Work Levy + Working Safer Levy (employer-side; self-employed pay own) ──
# Source: ACC Work Account Pricing Report 2026-2028 (avg rates Cabinet-confirmed
# 2 Dec 2024); ACC Levy Guidebook 2025/2026. The Work levy is per-industry
# (Classification Unit / CU). We use the published AVERAGE as a fallback only.
# TODO: verify per CU — actual employer/self-employed Work levy is CU-specific
#       (range ≈ $0.10/$100 low-risk office to ≈ $3.11/$100 highest-risk) and is
#       Experience-Rated after ~3 years. $0.66/$100 is the 2025/26 scheme AVERAGE.
_ACC_WORK_LEVY_AVG_RATE: float    = 0.0066    # $0.66 per $100 liable earnings (2025/26 average, GST-excl)
_ACC_WORKING_SAFER_RATE: float    = 0.0008    # $0.08 per $100 liable earnings (flat, WorkSafe NZ)
# Self-employed ACC liable earnings have a published MINIMUM ($49,365 full-time,
# 2025/26) and the same MAXIMUM ($152,790). The minimum is NOT enforced here
# (it would over-levy low/part-time earners and the ICM lacks hours data).
# TODO: verify — self-employed minimum liable earnings $49,365 (2025/26) not applied.
_ACC_SELF_EMPLOYED_MIN_LIABLE_ANNUAL: float = 49_365.0  # reference only; not enforced

# ── KiwiSaver (retirement savings) ────────────────────────────────────────────
# Source: KiwiSaver Act 2006; IRD "KiwiSaver"; Taxation (Budget Measures) Act 2025.
# Compulsory employer minimum is 3% for TY2025 (rises to 3.5% from 1 Apr 2026).
# Employee rate is elected (3/4/6/8/10%, default 3%) and enrolment is opt-out —
# both are personal data the ICM does not hold, so employee KiwiSaver is NOT
# deducted from take-home by default. Set >0 to model a contributing employee.
_KIWISAVER_EMPLOYER_MIN_RATE: float = 0.03   # 3% compulsory employer contribution (TY2025)
_EMPLOYEE_KIWISAVER_RATE: float     = 0.00   # Default: not modelled (opt-out, elected rate unknown)

# ── ESCT (Employer Superannuation Contribution Tax) — 1 Apr 2025 thresholds ───
# Source: IRD ESCT rates (thresholds raised 1 Apr 2025 to track the PIT change).
# ESCT is withheld from the EMPLOYER's KiwiSaver contribution; it does not affect
# the employee's take-home and is recorded here for completeness / employer-cost
# modelling only. (threshold_upper_NZD, esct_rate)
_ESCT_THRESHOLDS_2025: list[tuple[float, float]] = [
    (18_720.0, 0.105),
    (64_200.0, 0.175),
    (93_720.0, 0.300),
    (216_000.0, 0.330),
    (float("inf"), 0.390),
]

# ── Income-type sets (case-insensitive matching) ──────────────────────────────
# EmployeeSalary and CivilServant are taxed identically (both PAYE earners).
_EMPLOYEE_TYPES: frozenset[str] = frozenset({"employeesalary", "civilservant"})
_SE_TYPES: frozenset[str]       = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str]  = _EMPLOYEE_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _normalise_income_type(income_type: str) -> str:
    """Lower-case, strip, and remove spaces for case-insensitive matching."""
    return income_type.strip().lower().replace(" ", "")


def _apply_paye_brackets(taxable_annual: float) -> float:
    """
    Apply the 2025-26 NZ PAYE marginal-rate schedule to annual taxable income.

    Returns annual PAYE income tax (NZD). NZ has NO tax-free threshold — the
    first dollar is taxed at 10.5%. Each marginal rate applies only to the
    income within its band. Excludes ACC levies and the IETC (applied elsewhere).

    Source: IRD "Tax rates for individuals"; Income Tax Act 2007 sch 1 pt A.
    """
    if taxable_annual <= 0.0:
        return 0.0

    tax  = 0.0
    prev = 0.0
    for upper, rate in _PAYE_BRACKETS:
        if taxable_annual <= prev:
            break
        band = min(taxable_annual, upper) - prev
        tax += band * rate
        prev = upper
    return tax


def _acc_earners_levy_annual(liable_annual: float) -> float:
    """
    ACC Earners' Levy (employee-side) on annual liable earnings, capped.

    1.67% (GST-incl) on liable earnings up to $152,790; max $2,551.59 (2025/26).
    Paid by employees (via PAYE) and by the self-employed (on own account).
    Source: Accident Compensation (Earners' Levy) Regulations 2025; ACC.
    """
    if liable_annual <= 0.0:
        return 0.0
    levied = min(liable_annual, _ACC_EARNERS_MAX_LIABLE_ANNUAL)
    return min(levied * _ACC_EARNERS_LEVY_RATE, _ACC_EARNERS_MAX_LEVY_ANNUAL)


def _self_employed_work_levies_annual(liable_annual: float) -> float:
    """
    Employer-side ACC levies borne PERSONALLY by the self-employed.

    Self-employed people pay, on their own account, the Work levy (industry
    average $0.66/$100 used as fallback) plus the flat Working Safer levy
    ($0.08/$100), on liable earnings up to the $152,790 cap. Employees do NOT
    pay these — their employer does — which is why self-employed net is lower.
    Source: ACC Work Account Pricing Report 2026-2028; ACC Levy Guidebook 2025/26.
    """
    if liable_annual <= 0.0:
        return 0.0
    levied = min(liable_annual, _ACC_EARNERS_MAX_LIABLE_ANNUAL)
    return levied * (_ACC_WORK_LEVY_AVG_RATE + _ACC_WORKING_SAFER_RATE)


def _ietc_annual(taxable_annual: float) -> float:
    """
    Independent Earner Tax Credit (annual), income-tested only.

    $520/yr full credit for taxable income $24,000–$66,000; abates 13c per $1
    from $66,000, reaching $0 at $70,000; nil below $24,000 or above $70,000.
    Returns 0.0 if _APPLY_IETC is False. Source: IRD "Independent earner tax
    credit (IETC)" (Budget 2024 settings, in force from 31 Jul 2024).
    """
    if not _APPLY_IETC:
        return 0.0
    if taxable_annual < _IETC_MIN_INCOME or taxable_annual >= _IETC_ABATE_TO:
        return 0.0
    if taxable_annual <= _IETC_FULL_UP_TO:
        return _IETC_MAX_ANNUAL
    # Abatement zone: 66,000 < income < 70,000
    reduction = (taxable_annual - _IETC_FULL_UP_TO) * _IETC_ABATEMENT_RATE
    return max(0.0, _IETC_MAX_ANNUAL - reduction)


def _esct_rate(prior_year_gross_plus_super_annual: float) -> float:
    """
    ESCT flat rate for an employee's ESCT threshold amount (1 Apr 2025 table).

    Provided for employer-cost modelling; does not affect employee take-home.
    Source: IRD ESCT rates (thresholds from 1 Apr 2025).
    """
    for upper, rate in _ESCT_THRESHOLDS_2025:
        if prior_year_gross_plus_super_annual <= upper:
            return rate
    return _ESCT_THRESHOLDS_2025[-1][1]


def _net_monthly_from_annual(
    annual_gross: float,
    gross_monthly: float,
    income_type_lower: str,
) -> float:
    """
    Core computation shared by compute_net_monthly and breakdown.

    take-home = gross − PAYE − ACC earners' levy (+ self-employed Work/Working
    Safer levies) + IETC. NZ has no standard expense deduction or personal
    allowance, so taxable income == annual gross (employees) / net profit
    (self-employed, modelled as the gross passed in). Returns net monthly (NZD,
    2 dp). No artificial floor: NZ effective rates never approach the gross.
    """
    taxable_annual = annual_gross  # No tax-free threshold; no standard deduction (IRD/PwC).

    paye          = _apply_paye_brackets(taxable_annual)
    earners_levy  = _acc_earners_levy_annual(annual_gross)
    ietc          = _ietc_annual(taxable_annual)

    if income_type_lower in _SE_TYPES:
        # Self-employed bear the Work + Working Safer levies personally.
        se_work_levies = _self_employed_work_levies_annual(annual_gross)
    else:
        se_work_levies = 0.0

    # Optional employee KiwiSaver (0 by default — opt-out, elected rate unknown).
    employee_kiwisaver = (
        annual_gross * _EMPLOYEE_KIWISAVER_RATE
        if income_type_lower in _EMPLOYEE_TYPES else 0.0
    )

    net_annual  = annual_gross - paye - earners_levy - se_work_levies + ietc - employee_kiwisaver
    net_monthly = round(net_annual / _MONTHS, 2)
    return max(net_monthly, 0.0)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net (take-home) income for a New Zealand resident, TY2025.

    Parameters
    ----------
    gross_monthly : Monthly gross income in NZD (salary/wages before deductions,
                    or net business profit for the self-employed).
    income_type   : 'EmployeeSalary' | 'CivilServant' | 'SelfEmployedIncome'
                    (case-insensitive). EmployeeSalary and CivilServant are
                    taxed identically in NZ.
    fraction      : Part-time factor in (0, 1]; scales effective gross before
                    annualisation. Defaults to 1.0 (full-time).

    Returns
    -------
    float — Monthly net income in NZD, rounded to 2 dp. Always ≤ gross.
            Returns 0.0 for zero or negative effective gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.

    Notes
    -----
    Deductions modelled: PAYE income tax; ACC Earners' Levy (capped); plus, for
    the self-employed, the ACC Work + Working Safer levies. The Independent
    Earner Tax Credit is added where the income test is met. Employee KiwiSaver
    is NOT deducted by default (opt-out savings, elected rate unknown). Municipal
    or other surcharges do not exist in NZ. Currency is NZD throughout.
    """
    it = _normalise_income_type(income_type)
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_nz only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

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
    Return the employer social/statutory contribution rate as a decimal.

    New Zealand has NO general employer social-security contribution. The
    employer's only unconditional statutory on-cost is the ACC employer levies:
        Work levy (2025/26 scheme average $0.66/$100) + Working Safer levy
        ($0.08/$100) = 0.74% of liable payroll.
    This is what the function returns for EmployeeSalary and CivilServant.

    SelfEmployedIncome has no employer, so the rate is 0.0 (the self-employed
    person pays the equivalent levies themselves — see compute_net_monthly).

    EXCLUDED from this figure (by design, because each is conditional/variable):
      • Compulsory KiwiSaver employer contribution — 3% (TY2025), but only for
        employees who are KiwiSaver members (opt-out). See _KIWISAVER_EMPLOYER_MIN_RATE.
      • ESCT on that employer KiwiSaver contribution (rate per _esct_rate()).
    To model the all-in employer cost for a KiwiSaver-enrolled employee, add
    _KIWISAVER_EMPLOYER_MIN_RATE (the ACC Work levy is also CU-specific — the
    0.66% used here is the scheme average).

    TODO: verify — the Work-levy component is the 2025/26 scheme AVERAGE; actual
          employer liability is Classification-Unit specific (≈0.10%–3.11%).
    """
    it = _normalise_income_type(income_type)
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_nz only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    if it in _SE_TYPES:
        return 0.0
    return _ACC_WORK_LEVY_AVG_RATE + _ACC_WORKING_SAFER_RATE


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Return a detailed computation breakdown for a given monthly gross income.

    Provided for transparency, reporting, unit-testing, and compatibility with
    tax_engine_registry.get_tax_engine() consumers (which call breakdown()).
    Field names mirror tax_engine_be where meaningful; NZ-specific lines are
    added (acc_*_monthly, ietc_*). All amounts NZD. 'personal_allowance' is 0.0
    because NZ has no tax-free threshold.

    Keys:
        gross_monthly, income_type,
        paye_monthly, paye_annual,
        acc_earners_monthly, acc_earners_annual,
        acc_work_safer_monthly, acc_work_safer_annual,   (self-employed only; else 0)
        ietc_monthly, ietc_annual,
        employee_kiwisaver_monthly,
        taxable_annual, personal_allowance,
        net_monthly, effective_rate_pct,
        employer_acc_rate
    """
    it = _normalise_income_type(income_type)
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_nz only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "paye_monthly": 0.0, "paye_annual": 0.0,
            "acc_earners_monthly": 0.0, "acc_earners_annual": 0.0,
            "acc_work_safer_monthly": 0.0, "acc_work_safer_annual": 0.0,
            "ietc_monthly": 0.0, "ietc_annual": 0.0,
            "employee_kiwisaver_monthly": 0.0,
            "taxable_annual": 0.0, "personal_allowance": 0.0,
            "net_monthly": 0.0, "effective_rate_pct": 0.0,
            "employer_acc_rate": get_employer_social_contribution_rate(income_type),
        }

    annual_gross   = gross_monthly * _MONTHS
    taxable_annual = annual_gross  # no allowance / standard deduction in NZ
    paye_annual    = _apply_paye_brackets(taxable_annual)
    earners_annual = _acc_earners_levy_annual(annual_gross)
    ietc_annual    = _ietc_annual(taxable_annual)

    if it in _SE_TYPES:
        work_safer_annual = _self_employed_work_levies_annual(annual_gross)
        employee_ks       = 0.0
    else:
        work_safer_annual = 0.0
        employee_ks       = annual_gross * _EMPLOYEE_KIWISAVER_RATE

    net_monthly = _net_monthly_from_annual(annual_gross, gross_monthly, it)
    eff_rate    = round((1.0 - net_monthly / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly":              gross_monthly,
        "income_type":                income_type,
        "paye_monthly":               round(paye_annual / _MONTHS, 2),
        "paye_annual":                round(paye_annual, 2),
        "acc_earners_monthly":        round(earners_annual / _MONTHS, 2),
        "acc_earners_annual":         round(earners_annual, 2),
        "acc_work_safer_monthly":     round(work_safer_annual / _MONTHS, 2),
        "acc_work_safer_annual":      round(work_safer_annual, 2),
        "ietc_monthly":               round(ietc_annual / _MONTHS, 2),
        "ietc_annual":                round(ietc_annual, 2),
        "employee_kiwisaver_monthly": round(employee_ks / _MONTHS, 2),
        "taxable_annual":             round(taxable_annual, 2),
        "personal_allowance":         0.0,
        "net_monthly":                net_monthly,
        "effective_rate_pct":         eff_rate,
        "employer_acc_rate":          get_employer_social_contribution_rate(income_type),
    }