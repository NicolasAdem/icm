"""
tax_engine_us.py — United States Federal Personal Income Tax Engine (Tax Year 2025)

Computes monthly net (take-home) income from gross monthly income for three
income types:

    EmployeeSalary      — Private-sector W-2 employees
    CivilServant        — Federal civil servants under FERS-FRAE (hired 2014+)
    SelfEmployedIncome  — Self-employed / sole proprietors (Schedule C / SE tax)

All figures reflect United States *federal* tax parameters for tax year 2025
(returns filed in early 2026).

╔══════════════════════════════════════════════════════════════════════════╗
║  SCOPE LIMITATION — FEDERAL ONLY (read before trusting any output)         ║
╠══════════════════════════════════════════════════════════════════════════╣
║  The United States has NO single national income tax. Total tax = federal  ║
║  + state (+ sometimes city/county/local). This engine models the FEDERAL   ║
║  layer ONLY, because the ICM passes no state/residence field.              ║
║                                                                            ║
║   • Roughly correct for no-income-tax states: AK, FL, NV, NH, SD, TN, TX,  ║
║     WA, WY (NH/WA tax only some investment income, not wages).             ║
║   • OVERESTIMATES net income for residents of income-tax states. Top       ║
║     marginal state rates range from ~3% to ~13.3% (California). A high      ║
║     earner in CA/NY/NJ/HI/OR could see net overstated by 5–10 percentage   ║
║     points of gross.                                                       ║
║                                                                            ║
║  # TODO: verify — if the ICM ever gains a US state field, layer a          ║
║  state-tax module on top of this federal engine. Until then, treat all     ║
║  outputs as a FEDERAL-ONLY upper bound on net income.                      ║
╚══════════════════════════════════════════════════════════════════════════╝

Modelling assumptions (forced by the ICM's data model)
------------------------------------------------------
    * Filing status: SINGLE. US brackets, the standard deduction, and the
      Additional-Medicare / NIIT thresholds all depend on filing status, which
      the ICM does not provide. Single is the most conservative individual
      default. Married-filing-jointly would widen brackets (~2x) and the
      standard deduction, lowering tax. See _FILING_STATUS_NOTE.
    * Only universal, automatic deductions are applied: the standard deduction
      and (for the self-employed) the deductible half of SE tax. Opt-in or
      means-tested items the ICM cannot supply data for are deliberately
      EXCLUDED and flagged below (QBI/§199A, itemized deductions, OBBBA
      tip/overtime/senior deductions, EITC, Child Tax Credit, HSA, etc.).
    * For SelfEmployedIncome, `gross_monthly` is interpreted as monthly NET
      business profit (gross receipts already net of business expenses) —
      i.e. Schedule C net profit / 12. This mirrors how the Belgian reference
      engine treats self-employed gross.
    * US employee social contributions (FICA) are NOT deductible from federal
      taxable income (unlike Belgian NSSO). Federal taxable income is therefore
      gross minus the standard deduction; FICA is subtracted from take-home
      separately. (The self-employed get an above-the-line deduction for HALF
      their SE tax — that one IS deductible.)

Primary sources (legislation / official publications in force for TY 2025)
--------------------------------------------------------------------------
    * IRS Rev. Proc. 2024-40 (Oct 22 2024) — 2025 inflation-adjusted brackets,
      thresholds. https://www.irs.gov (KPMG/Tax Foundation summaries cross-checked).
    * One Big Beautiful Bill Act (OBBBA), Pub. L. No. 119-21 (Jul 4 2025) —
      made TCJA rate schedule permanent; raised the TY2025 standard deduction
      to $15,750 (single) / $31,500 (MFJ) / $23,625 (HoH).
    * 26 U.S.C. §1 (rate schedule), §63 (standard deduction), §3101 (employee
      FICA), §3111 (employer FICA), §1401 (SECA), §164(f) (½-SE-tax deduction),
      §3121(a) (Social Security wage base), §3101(b)(2) / §1401(b)(2)
      (Additional Medicare Tax, ACA Pub. L. 111-148).
    * Social Security Administration — 2025 OASDI contribution & benefit base
      = $176,100. https://www.ssa.gov/oact/cola/cbb.html
    * Bipartisan Budget Act of 2013, Pub. L. No. 113-67 §401; 5 U.S.C. ch. 84
      — FERS-FRAE employee contribution 4.4% (federal employees hired 2014+).
    * OPM FY2025 Congressional Budget Justification — FERS-FRAE non-postal
      normal cost (agency share).

Public API (matches the ICM tax-engine interface contract)
-----------------------------------------------------------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0)  -> float
    get_employer_social_contribution_rate(income_type)             -> float
    breakdown(gross_monthly, income_type)                          -> dict   (transparency)
"""

from __future__ import annotations

# Currency this engine computes in. The simulator reads this and applies
# EUR<->USD conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "USD"

# ══════════════════════════════════════════════════════════════════════════
#  CONSTANTS — every figure cited to its legal / official source
# ══════════════════════════════════════════════════════════════════════════

_MONTHS: int = 12  # ICM works in monthly gross; annualise by ×12.

# Filing status is fixed to SINGLE — see module docstring.
_FILING_STATUS: str = "single"
_FILING_STATUS_NOTE: str = (
    "Single-filer assumption. MFJ would roughly double bracket widths and the "
    "standard deduction; HoH falls between. ICM supplies no filing status."
)

# ── Federal income tax brackets — TY2025, SINGLE filer ───────────────────────
# Source: IRS Rev. Proc. 2024-40 §2.01, Table 3 (rate schedule unchanged by
# OBBBA for 2025). Thresholds are TAXABLE income (after the standard deduction).
# Each tuple is (upper_bound_of_band_USD_annual, marginal_rate).
_FEDERAL_BRACKETS_SINGLE: list[tuple[float, float]] = [
    (11_925.0,        0.10),   # 10% on first $11,925
    (48_475.0,        0.12),   # 12% to $48,475
    (103_350.0,       0.22),   # 22% to $103,350
    (197_300.0,       0.24),   # 24% to $197,300
    (250_525.0,       0.32),   # 32% to $250,525
    (626_350.0,       0.35),   # 35% to $626,350
    (float("inf"),    0.37),   # 37% above $626,350
]

# ── Standard deduction — TY2025, SINGLE ──────────────────────────────────────
# CONFLICT FLAGGED:
#   • IRS Rev. Proc. 2024-40 (as of Jan 1 2025): single = $15,000.
#   • OBBBA, Pub. L. 119-21 (enacted Jul 4 2025), retroactive to TY2025:
#       single = $15,750, MFJ = $31,500, HoH = $23,625.
# We use the OBBBA figure because it is the law actually governing the full
# 2025 tax year and the 2025 return. The accuracy standard's "in force as of
# 1 Jan 2025" wording predates OBBBA's enactment, hence this explicit flag.
_STANDARD_DEDUCTION_SINGLE: float = 15_750.0   # OBBBA Pub. L. 119-21, TY2025
# Reference values for other statuses (NOT used unless filing status changes):
_STANDARD_DEDUCTION_MFJ: float = 31_500.0      # OBBBA — married filing jointly
_STANDARD_DEDUCTION_HOH: float = 23_625.0      # OBBBA — head of household
# Personal exemption is $0 for 2025 (suspended by TCJA, made permanent by OBBBA;
# 26 U.S.C. §151(d)(5)).

# ── Employee FICA (W-2) — 26 U.S.C. §3101 ────────────────────────────────────
_SS_RATE_EMPLOYEE: float        = 0.062         # OASDI employee share, §3101(a)
_SS_WAGE_BASE_ANNUAL: float     = 176_100.0     # SSA 2025 contribution base
_MEDICARE_RATE_EMPLOYEE: float  = 0.0145        # HI employee share, §3101(b)(1); no cap
_ADDL_MEDICARE_RATE: float      = 0.009         # Additional Medicare, §3101(b)(2)
_ADDL_MEDICARE_THRESHOLD: float = 200_000.0     # SINGLE threshold (annual wages)
#   NOTE: Additional Medicare threshold is $250,000 for MFJ, $125,000 for MFS.
#   $200,000 is the single-filer / employer-withholding trigger.

# ── Employer FICA — 26 U.S.C. §3111 ──────────────────────────────────────────
_SS_RATE_EMPLOYER: float        = 0.062         # OASDI employer share, §3111(a)
_MEDICARE_RATE_EMPLOYER: float  = 0.0145        # HI employer share, §3111(b)
#   There is NO employer match for the 0.9% Additional Medicare Tax.
#   FUTA (26 U.S.C. §3301): 6.0% on first $7,000 of wages, reduced to an
#   effective 0.6% by the §3302 state-credit; deliberately EXCLUDED from the
#   returned rate because it applies only to the first $7,000 (not a flat rate)
#   and SUTA (state unemployment) varies by state. See get_employer_*.

# ── Self-employed (SECA) — 26 U.S.C. §1401, §1402 ────────────────────────────
_SE_NET_EARNINGS_FACTOR: float  = 0.9235        # §1402(a)(12): net earnings = profit × 92.35%
_SE_SS_RATE: float              = 0.124         # OASDI, §1401(a) — both halves
_SE_MEDICARE_RATE: float        = 0.029         # HI, §1401(b) — both halves; no cap
_SE_ADDL_MEDICARE_RATE: float   = 0.009         # Additional Medicare on SE income, §1401(b)(2)
#   SS portion capped at the same _SS_WAGE_BASE_ANNUAL; Additional Medicare uses
#   the same _ADDL_MEDICARE_THRESHOLD. Half of the 15.3% portion (NOT the 0.9%)
#   is deductible above the line — 26 U.S.C. §164(f).
_SE_HALF_DEDUCTION_RATE: float  = 0.5           # §164(f): deduct ½ of SE tax (excl. addl Medicare)

# ── Federal civil servant (FERS-FRAE) — Pub. L. 113-67 §401; 5 U.S.C. ch. 84 ─
# Federal income tax is IDENTICAL to EmployeeSalary (same §1 schedule, same
# standard deduction). The difference is social/retirement contributions:
#   • FERS employees ARE covered by Social Security (full FICA above), unlike
#     legacy CSRS employees.
#   • Employees first hired 2014+ (FERS-FRAE) contribute 4.4% of basic pay to
#     the FERS defined-benefit annuity. This is made with AFTER-TAX dollars
#     (not deductible from federal taxable income), so it reduces take-home but
#     not the income-tax base.
_FERS_FRAE_EMPLOYEE_RATE: float = 0.044         # Pub. L. 113-67 §401 (hired 2014+)
_FERS_FRAE_AGENCY_RATE: float   = 0.166         # Agency normal-cost share, FERS-FRAE non-postal
#   # TODO: verify — OPM normal-cost rates are re-set periodically and differ
#   for postal vs non-postal and special categories (e.g. LEO/firefighter 4.9%).
#   FY2025 OPM CBJ gives FERS-FRAE non-postal employer share ≈16.5–16.6%; we use
#   16.6%. Legacy hires (FERS-Regular 0.8%, FERS-RAE 3.1%, or CSRS) are NOT
#   modelled — FRAE is the standard for anyone hired in the last decade.
#   2025 proposals to standardise all FERS at 4.4% had not taken effect for
#   pre-2014 hires as of this writing.

# ── Income-type matching (case-insensitive, whitespace-stripped) ─────────────
_EMPLOYEE_TYPES: frozenset[str]      = frozenset({"employeesalary"})
_CIVIL_SERVANT_TYPES: frozenset[str] = frozenset({"civilservant"})
_SE_TYPES: frozenset[str]            = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str]       = _EMPLOYEE_TYPES | _CIVIL_SERVANT_TYPES | _SE_TYPES


# ══════════════════════════════════════════════════════════════════════════
#  INTERNAL HELPERS  (pure functions, no side effects, no global state)
# ══════════════════════════════════════════════════════════════════════════

def _normalise_income_type(income_type: str) -> str:
    """Lower-case, strip whitespace; raise ValueError if unsupported."""
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_us only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    return it


def _apply_federal_brackets(taxable_annual: float) -> float:
    """
    Apply the TY2025 single-filer federal rate schedule to annual taxable income.

    Returns annual federal income tax (USD). Excludes state/local tax, AMT,
    NIIT, and any credits. Marginal: each rate applies only within its band.
    """
    if taxable_annual <= 0.0:
        return 0.0

    tax = 0.0
    prev = 0.0
    for upper, rate in _FEDERAL_BRACKETS_SINGLE:
        if taxable_annual <= prev:
            break
        band = min(taxable_annual, upper) - prev
        tax += band * rate
        prev = upper
    return tax


def _employee_fica_annual(annual_wages: float) -> float:
    """
    Annual employee-side FICA: Social Security (capped) + Medicare (uncapped)
    + Additional Medicare Tax above the single threshold.
    26 U.S.C. §3101.
    """
    ss = min(annual_wages, _SS_WAGE_BASE_ANNUAL) * _SS_RATE_EMPLOYEE
    medicare = annual_wages * _MEDICARE_RATE_EMPLOYEE
    addl = max(0.0, annual_wages - _ADDL_MEDICARE_THRESHOLD) * _ADDL_MEDICARE_RATE
    return ss + medicare + addl


def _se_tax_annual(annual_net_profit: float) -> tuple[float, float]:
    """
    Self-employment tax (SECA) on annual net business profit.

    Returns (total_se_tax, deductible_half).
      • Net earnings from SE = profit × 92.35%  (26 U.S.C. §1402(a)(12)).
      • 12.4% OASDI on net earnings up to the SS wage base.
      • 2.9% Medicare on all net earnings.
      • 0.9% Additional Medicare on net earnings above the single threshold.
      • Deductible half = 50% of the (12.4% + 2.9%) portion ONLY — the 0.9%
        Additional Medicare Tax is NOT deductible (26 U.S.C. §164(f)).
    """
    if annual_net_profit <= 0.0:
        return 0.0, 0.0

    net_earnings = annual_net_profit * _SE_NET_EARNINGS_FACTOR
    ss = min(net_earnings, _SS_WAGE_BASE_ANNUAL) * _SE_SS_RATE
    medicare = net_earnings * _SE_MEDICARE_RATE
    addl = max(0.0, net_earnings - _ADDL_MEDICARE_THRESHOLD) * _SE_ADDL_MEDICARE_RATE

    total_se_tax = ss + medicare + addl
    deductible_half = (ss + medicare) * _SE_HALF_DEDUCTION_RATE  # excludes addl
    return total_se_tax, deductible_half


def _net_components_annual(
    annual_gross: float,
    income_type_lower: str,
) -> dict[str, float]:
    """
    Core annual computation shared by compute_net_monthly and breakdown.

    `annual_gross` is annual wages (employee/civil servant) or annual net
    business profit (self-employed). Returns a dict of annual USD components.
    """
    if income_type_lower in _SE_TYPES:
        se_tax, deductible_half = _se_tax_annual(annual_gross)
        taxable = max(0.0, annual_gross - deductible_half - _STANDARD_DEDUCTION_SINGLE)
        income_tax = _apply_federal_brackets(taxable)
        # QBI / §199A 20% deduction deliberately EXCLUDED (means-tested: SSTB
        # rules + income phase-outs need data the ICM lacks).  # TODO: verify
        # whether ICM should model QBI for non-SSTB SE income under thresholds.
        net = annual_gross - se_tax - income_tax
        return {
            "social": se_tax,
            "retirement_extra": 0.0,
            "deduction_pre_tax": deductible_half,
            "taxable": taxable,
            "income_tax": income_tax,
            "net": max(0.0, net),
        }

    # Employee or civil servant (W-2 wages)
    fica = _employee_fica_annual(annual_gross)
    taxable = max(0.0, annual_gross - _STANDARD_DEDUCTION_SINGLE)
    income_tax = _apply_federal_brackets(taxable)

    fers_extra = 0.0
    if income_type_lower in _CIVIL_SERVANT_TYPES:
        # 4.4% FERS-FRAE pension contribution — after-tax, reduces take-home
        # only (does NOT reduce the income-tax base).
        fers_extra = annual_gross * _FERS_FRAE_EMPLOYEE_RATE

    net = annual_gross - fica - fers_extra - income_tax
    return {
        "social": fica,
        "retirement_extra": fers_extra,
        "deduction_pre_tax": 0.0,  # FICA not deductible from federal taxable income
        "taxable": taxable,
        "income_tax": income_tax,
        "net": max(0.0, net),
    }


# ══════════════════════════════════════════════════════════════════════════
#  PUBLIC API
# ══════════════════════════════════════════════════════════════════════════

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net (take-home) income for a US resident, tax year 2025.

    FEDERAL ONLY — state/local income tax is not modelled (see module docstring).

    Parameters
    ----------
    gross_monthly : Monthly gross income in USD. For EmployeeSalary/CivilServant
                    this is gross wages; for SelfEmployedIncome it is monthly
                    net business profit (gross receipts less business expenses).
    income_type   : 'EmployeeSalary' | 'CivilServant' | 'SelfEmployedIncome'
                    (case-insensitive).
    fraction      : Part-time factor, 0 < fraction ≤ 1 (1.0 = full-time).
                    Scales effective gross before tax computation.

    Returns
    -------
    float — Monthly net income in USD, rounded to 2 decimals. Returns 0.0 for
            zero or negative effective gross. Never negative.

    Raises
    ------
    ValueError — If income_type is unsupported.
    """
    it = _normalise_income_type(income_type)

    effective_gross = gross_monthly * fraction
    if effective_gross <= 0.0:
        return 0.0

    comp = _net_components_annual(
        annual_gross=effective_gross * _MONTHS,
        income_type_lower=it,
    )
    return round(comp["net"] / _MONTHS, 2)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer-side social contribution rate as a decimal.

    EmployeeSalary : 0.0765  — employer FICA (6.2% OASDI + 1.45% Medicare,
                     26 U.S.C. §3111). The OASDI portion is capped at the
                     $176,100 wage base, so the EFFECTIVE rate falls below
                     7.65% once annual wages exceed the base. FUTA (~0.6%
                     effective on the first $7,000) and state SUTA are excluded.
    CivilServant   : 0.2425 — employer FICA (7.65%) plus the agency FERS-FRAE
                     normal-cost share (16.6%). # TODO: verify OPM normal-cost
                     rate (varies by year, postal status, employee category).
    SelfEmployedIncome : 0.0 — no employer; the worker pays both halves via
                     SECA (already captured in compute_net_monthly).

    Note: This returns a single headline rate per the interface contract, which
    cannot express the OASDI wage-base cap (the function takes no gross). Treat
    the employee/civil-servant figures as the BELOW-cap rate.
    """
    it = _normalise_income_type(income_type)

    if it in _EMPLOYEE_TYPES:
        return round(_SS_RATE_EMPLOYER + _MEDICARE_RATE_EMPLOYER, 4)          # 0.0765
    if it in _CIVIL_SERVANT_TYPES:
        return round(
            _SS_RATE_EMPLOYER + _MEDICARE_RATE_EMPLOYER + _FERS_FRAE_AGENCY_RATE, 4
        )                                                                      # 0.2425
    # Self-employed: no employer.
    return 0.0


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Detailed federal tax computation breakdown for a monthly gross income.

    For transparency, reporting, and unit testing. Defaults to EmployeeSalary.
    All monetary values in USD; *_annual are yearly, *_monthly are per-month.

    Keys:
        gross_monthly, income_type, filing_status,
        social_monthly, social_annual,          (FICA or SE tax)
        retirement_extra_monthly,                (FERS-FRAE 4.4%, civil servant only)
        pre_tax_deduction_annual,                (½ SE-tax deduction, SE only)
        standard_deduction, taxable_annual,
        income_tax_annual, income_tax_monthly,
        net_monthly, effective_rate_pct,
        scope_note
    """
    it = _normalise_income_type(income_type)
    scope = "FEDERAL ONLY — excludes state/local income tax. Single filer."

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "filing_status": _FILING_STATUS,
            "social_monthly": 0.0, "social_annual": 0.0,
            "retirement_extra_monthly": 0.0,
            "pre_tax_deduction_annual": 0.0,
            "standard_deduction": _STANDARD_DEDUCTION_SINGLE,
            "taxable_annual": 0.0,
            "income_tax_annual": 0.0, "income_tax_monthly": 0.0,
            "net_monthly": 0.0, "effective_rate_pct": 0.0,
            "scope_note": scope,
        }

    annual_gross = gross_monthly * _MONTHS
    comp = _net_components_annual(annual_gross, it)
    net_monthly = round(comp["net"] / _MONTHS, 2)
    eff_rate = round((1.0 - net_monthly / gross_monthly) * 100, 2)

    return {
        "gross_monthly":            gross_monthly,
        "income_type":              income_type,
        "filing_status":            _FILING_STATUS,
        "social_monthly":           round(comp["social"] / _MONTHS, 2),
        "social_annual":            round(comp["social"], 2),
        "retirement_extra_monthly": round(comp["retirement_extra"] / _MONTHS, 2),
        "pre_tax_deduction_annual": round(comp["deduction_pre_tax"], 2),
        "standard_deduction":       _STANDARD_DEDUCTION_SINGLE,
        "taxable_annual":           round(comp["taxable"], 2),
        "income_tax_annual":        round(comp["income_tax"], 2),
        "income_tax_monthly":       round(comp["income_tax"] / _MONTHS, 2),
        "net_monthly":              net_monthly,
        "effective_rate_pct":       eff_rate,
        "scope_note":               scope,
    }