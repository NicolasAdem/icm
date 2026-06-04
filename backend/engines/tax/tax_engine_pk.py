"""
tax_engine_pk.py — Pakistan Personal Income Tax Engine (Tax Year 2025)

Computes monthly net (take-home) income from monthly gross income for three
income types:

    EmployeeSalary      — Private-sector salaried individuals
    CivilServant        — Government / public-sector salaried individuals
    SelfEmployedIncome  — Self-employed / business individuals & sole proprietors

═══════════════════════════════════════════════════════════════════════════════
IMPORTANT — CURRENCY IS PKR, NOT EUR
═══════════════════════════════════════════════════════════════════════════════
Pakistan's tax base is denominated in Pakistani Rupees (PKR). Every bracket,
ceiling and threshold below is a PKR figure taken verbatim from the statute.
This engine is therefore PKR-NATIVE — gross_monthly is interpreted as PKR/month
and the return value is PKR/month. This matches the established pattern of the
other non-EUR engines already in the registry (JP = JPY-native, ID = IDR-native).
The ICM front-end / caller is responsible for any FX presentation; converting
Pakistani statutory brackets into EUR would be both meaningless and unstable.

═══════════════════════════════════════════════════════════════════════════════
IMPORTANT — "TAX YEAR 2025" MEANS FINANCE ACT 2024
═══════════════════════════════════════════════════════════════════════════════
Pakistan's tax year ends 30 June. "Tax Year 2025" (TY2025) therefore covers
income earned 1 July 2024 – 30 June 2025 and is governed by the **Finance Act
2024**, which amended the Income Tax Ordinance, 2001 (ITO 2001) and took effect
on 1 July 2024 — i.e. the law in force on 1 January 2025.

It is NOT the Finance Act 2025 (which governs TY2026 and, among other things,
cut the second salaried slab to 1% and reduced the high-income surcharge to 9%).
Those TY2026 numbers are deliberately NOT used here.

Reference: Federal Board of Revenue (FBR), ITO 2001 as amended by the Finance
Act 2024; First Schedule, Part I, Division I, clauses (1) [salaried] and
(2) [non-salaried/AOP]; Section 4AB [surcharge]. Employees' Old-Age Benefits
Act, 1976 (EOB Act) and the EOBI minimum-wage notification effective 1 Jul 2024.

═══════════════════════════════════════════════════════════════════════════════
MODELLING ASSUMPTIONS & SCOPE (read before trusting a number)
═══════════════════════════════════════════════════════════════════════════════
1. SALARIED vs CIVIL SERVANT: Pakistan has NO separate tax schedule for civil
   servants — government salary is taxed on the *same* salaried slabs as private
   employees. The only modelled difference is social contributions: government
   servants are excluded from the EOB Act (they have the General Provident Fund
   and a separate pension), so CivilServant carries NO EOBI deduction. GP-Fund
   contributions are refundable savings, not a tax, and are not modelled.

2. SELF-EMPLOYED INPUT = NET PROFESSIONAL INCOME. Pakistani business tax applies
   to *net* taxable income (gross receipts minus admissible business expenses).
   The ICM supplies a single gross figure, so for SelfEmployedIncome the input
   `gross_monthly` is interpreted as monthly NET TAXABLE professional income
   (i.e. already net of business expenses). Callers feeding raw turnover will
   over-state the tax. See `compute_net_monthly` docstring.

3. UNIVERSAL ITEMS ONLY. Only automatic, universal relief is applied: the
   PKR 600,000/yr zero-rate band built into both slab schedules (this is
   Pakistan's de-facto basic exemption). Opt-in / means-tested items the ICM
   has no data for are NOT applied: medical-allowance exemption (10% of basic),
   teacher/researcher 25% rebate, pension-fund (s.63) & Zakat (s.60) credits,
   tax-credit for disabled/senior persons, etc.

4. NO ARTIFICIAL NET FLOOR. The Belgian reference clamps net to ≥35% of gross to
   hide rounding artefacts. That is a Belgium-specific kludge and is intentionally
   omitted here: Pakistani effective rates are far below the gross, so net ≤ gross
   holds naturally and no floor is needed.

5. SURCHARGE CLIFF IS REAL. The Section 4AB surcharge is a clean 10% of tax once
   annual taxable income exceeds PKR 10,000,000, with no statutory marginal
   relief. This produces a genuine discontinuity ("cliff") at exactly PKR 10m/yr:
   net take-home can drop slightly as gross rises across that single point. This
   is faithful to the law, not a bug — see the TODO on _HIGH_INCOME_SURCHARGE_RATE.

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0)       -> float
    get_employer_social_contribution_rate(income_type)                  -> float
"""

from __future__ import annotations

# Currency this engine computes in. The simulator reads this and applies
# EUR<->PKR conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "PKR"

# ══════════════════════════════════════════════════════════════════════════════
# 2025 (TY2025 / Finance Act 2024) Pakistan tax constants — all amounts in PKR
# ══════════════════════════════════════════════════════════════════════════════

_MONTHS: int = 12

# ── Personal income tax: SALARIED individuals ─────────────────────────────────
# ITO 2001, First Schedule, Part I, Division I, clause (1), as substituted by the
# Finance Act 2024 (effective 1 Jul 2024, TY2025). Applies where salary income is
# > 75% of total taxable income. Same schedule applies to CivilServant.
# Brackets are (annual_upper_bound_PKR, marginal_rate). Each band is taxed only on
# the portion of income falling within it (progressive / marginal).
_PIT_BRACKETS_SALARIED: list[tuple[float, float]] = [
    (600_000.0,        0.00),   # up to 600,000           : 0%
    (1_200_000.0,      0.05),   # 600,001 – 1,200,000     : 5%
    (2_200_000.0,      0.15),   # 1,200,001 – 2,200,000   : 15%
    (3_200_000.0,      0.25),   # 2,200,001 – 3,200,000   : 25%
    (4_100_000.0,      0.30),   # 3,200,001 – 4,100,000   : 30%
    (float("inf"),     0.35),   # above 4,100,000         : 35%
]

# ── Personal income tax: NON-SALARIED / business individuals & AOPs ───────────
# ITO 2001, First Schedule, Part I, Division I, clause (2), as substituted by the
# Finance Act 2024 (effective 1 Jul 2024, TY2025). Applies where salary income is
# ≤ 75% of total taxable income (i.e. business/professional income predominates).
# Note: a professional-firm AOP barred by law from incorporating is capped at a
# 40% top rate instead of 45% — that is an entity-level distinction the ICM has
# no flag for, so the general 45% top rate is used for SelfEmployedIncome.
_PIT_BRACKETS_BUSINESS: list[tuple[float, float]] = [
    (600_000.0,        0.00),   # up to 600,000           : 0%
    (1_200_000.0,      0.15),   # 600,001 – 1,200,000     : 15%
    (1_600_000.0,      0.20),   # 1,200,001 – 1,600,000   : 20%
    (3_200_000.0,      0.30),   # 1,600,001 – 3,200,000   : 30%
    (5_600_000.0,      0.40),   # 3,200,001 – 5,600,000   : 40%
    (float("inf"),     0.45),   # above 5,600,000         : 45%
]

# ── High-income surcharge ─────────────────────────────────────────────────────
# Section 4AB of the ITO 2001, inserted by the Finance Act 2024. A surcharge of
# 10% of the income tax charged applies to every individual and AOP (salaried and
# non-salaried alike) whose annual taxable income exceeds PKR 10,000,000.
# (The Finance Act 2025 later cut this to 9% for salaried persons — that is TY2026
#  and is NOT applied here.)
_HIGH_INCOME_SURCHARGE_RATE: float      = 0.10          # 10% of income tax
_HIGH_INCOME_SURCHARGE_THRESHOLD: float = 10_000_000.0  # annual taxable income, PKR
# TODO: verify whether any administrative "marginal relief" softens the s.4AB
#       cliff at exactly PKR 10m. The statute text (s.4AB) and the FBR Finance
#       Act 2024 explanatory circular describe a flat 10% with NO marginal relief,
#       so a true discontinuity is implemented. Confirm against an FBR illustration
#       before relying on the engine within ±PKR ~280k of the 10m boundary.

# ── EOBI (Employees' Old-Age Benefits) — the only mandatory federal employee
#    social contribution ────────────────────────────────────────────────────────
# EOB Act, 1976. Contributions are computed on the government-NOTIFIED MINIMUM
# WAGE, NOT on the worker's actual salary, and do not scale with pay. For TY2025
# the EOBI minimum-wage base is PKR 37,000/month (raised from 32,000 effective
# 1 Jul 2024). Source: EOBI notification (B&C-III) / minimum-wage 2024-25;
# eobi.gov.pk ("Employer 5%, Employee 1% of minimum wages").
_EOBI_MINIMUM_WAGE_MONTHLY: float = 37_000.0   # PKR/month, effective 1 Jul 2024
_EOBI_EMPLOYEE_RATE: float        = 0.01        # employee share: 1% of min wage
_EOBI_EMPLOYER_RATE: float        = 0.05        # employer share: 5% of min wage

# Flat monthly employee EOBI deduction (PKR/month) — same for every covered
# private-sector worker regardless of salary: 1% × 37,000 = PKR 370/month.
_EOBI_EMPLOYEE_MONTHLY: float = _EOBI_MINIMUM_WAGE_MONTHLY * _EOBI_EMPLOYEE_RATE
# NOTE: Provincial Employees' Social Security (PESSI/SESSI/etc.) is an additional
#       ~6% EMPLOYER-only contribution, capped at a low province-specific wage
#       ceiling. It does not reduce employee take-home and varies by province, so
#       it is NOT included in the employee net calculation. See
#       get_employer_social_contribution_rate() for how the employer side is
#       reported (and its TODO).

# ── Income-type routing (case/space-insensitive matching) ─────────────────────
_SALARIED_TYPES: frozenset[str] = frozenset({"employeesalary", "civilservant"})
_SE_TYPES: frozenset[str]       = frozenset({"selfemployedincome"})
_EOBI_COVERED_TYPES: frozenset[str] = frozenset({"employeesalary"})  # NOT civil servants
_ALL_SUPPORTED: frozenset[str]  = _SALARIED_TYPES | _SE_TYPES


# ══════════════════════════════════════════════════════════════════════════════
# Internal helpers
# ══════════════════════════════════════════════════════════════════════════════

def _normalise_type(income_type: str) -> str:
    """Lower-case, strip spaces, and validate an income_type string."""
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_pk only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    return it


def _apply_pit_brackets(
    annual_taxable: float,
    schedule: list[tuple[float, float]],
) -> float:
    """
    Apply a Pakistani progressive slab schedule to annual taxable income (PKR).

    Returns annual income tax in PKR, BEFORE the s.4AB surcharge. Each band is
    taxed only on the portion of income falling inside it (marginal rates).
    """
    if annual_taxable <= 0.0:
        return 0.0

    tax  = 0.0
    prev = 0.0
    for upper, rate in schedule:
        if annual_taxable <= prev:
            break
        band = min(annual_taxable, upper) - prev
        tax += band * rate
        prev = upper
    return tax


def _surcharge_annual(income_tax_annual: float, annual_taxable: float) -> float:
    """
    Section 4AB high-income surcharge: 10% of income tax when annual taxable
    income exceeds PKR 10,000,000. Flat (no marginal relief — see module TODO).
    """
    if annual_taxable > _HIGH_INCOME_SURCHARGE_THRESHOLD:
        return income_tax_annual * _HIGH_INCOME_SURCHARGE_RATE
    return 0.0


def _employee_social_annual(income_type_lower: str) -> float:
    """
    Mandatory annual employee-side social contribution (PKR/year).

    Only EOBI applies, and only to private-sector employees — a flat
    1% × PKR 37,000 = PKR 370/month, INDEPENDENT of actual salary. Civil
    servants are outside the EOB Act (GP Fund / pension instead) and the
    self-employed have no mandatory contribution (EOBI self-employment cover
    is voluntary), so both return 0.
    """
    if income_type_lower in _EOBI_COVERED_TYPES:
        return _EOBI_EMPLOYEE_MONTHLY * _MONTHS
    return 0.0


def _schedule_for(income_type_lower: str) -> list[tuple[float, float]]:
    """Pick the salaried or business slab schedule for an income type."""
    if income_type_lower in _SALARIED_TYPES:
        return _PIT_BRACKETS_SALARIED
    return _PIT_BRACKETS_BUSINESS


def _net_annual(annual_gross: float, income_type_lower: str) -> float:
    """
    Core annual computation shared by the public API.

    annual_gross is annual taxable income in PKR (for SelfEmployedIncome this is
    net professional income — see module note 2). Returns net annual PKR.
    """
    schedule       = _schedule_for(income_type_lower)
    income_tax     = _apply_pit_brackets(annual_gross, schedule)
    surcharge      = _surcharge_annual(income_tax, annual_gross)
    social         = _employee_social_annual(income_type_lower)
    return annual_gross - income_tax - surcharge - social


# ══════════════════════════════════════════════════════════════════════════════
# Public API
# ══════════════════════════════════════════════════════════════════════════════

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net (take-home) income for a Pakistani resident, TY2025.

    Parameters
    ----------
    gross_monthly : float
        Monthly gross income in PKR.
        • EmployeeSalary / CivilServant: gross monthly salary (taxable salary).
        • SelfEmployedIncome: monthly NET TAXABLE professional income, i.e.
          already net of admissible business expenses (see module note 2).
    income_type : str
        One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
        (case- and space-insensitive).
    fraction : float, default 1.0
        Part-time factor, 0 < fraction ≤ 1. Scales the effective gross before tax.
        (NB: the deployed BE reference and the registry docstring name this
        parameter `fraction_of_time`; this engine follows the task's mandated
        `fraction` name. Callers that pass it positionally are unaffected; a
        maintainer should reconcile the keyword name across engines. # TODO)

    Returns
    -------
    float
        Monthly net income in PKR, rounded to 2 decimals. 0.0 for zero/negative
        effective gross. net ≤ gross always holds.

    Raises
    ------
    ValueError
        If income_type is unsupported.

    Notes
    -----
    Net = gross − income tax (progressive slabs) − s.4AB surcharge (if annual
    taxable > PKR 10m) − employee EOBI (private employees only). Municipal/other
    local levies do not exist for personal income tax in Pakistan.
    """
    it = _normalise_type(income_type)

    effective_monthly = gross_monthly * fraction
    if effective_monthly <= 0.0:
        return 0.0

    annual_gross = effective_monthly * _MONTHS
    net_annual   = _net_annual(annual_gross, it)
    return round(net_annual / _MONTHS, 2)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer-side mandatory social contribution rate as a decimal.

    Parameters
    ----------
    income_type : str
        One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'.

    Returns
    -------
    float
        • EmployeeSalary → 0.05  (EOBI employer share, EOB Act 1976).
        • CivilServant   → 0.0   (government servants are outside the EOB Act).
        • SelfEmployedIncome → 0.0 (no employer).

    ⚠ STRUCTURAL CAVEAT — the 0.05 is NOT 5% of gross salary.
    Pakistani EOBI is 5% of the government-NOTIFIED MINIMUM WAGE
    (PKR 37,000/month → PKR 1,850/month), a flat capped amount that does NOT
    scale with pay. A caller that multiplies this 0.05 by an actual gross salary
    will badly over-state the employer cost for anyone earning above the minimum
    wage. To obtain the true employer cash cost use the minimum-wage base:
        employer_eobi_monthly = _EOBI_EMPLOYER_RATE * _EOBI_MINIMUM_WAGE_MONTHLY
    The 0.05 is returned to satisfy the engine interface's "rate as decimal"
    contract; treat it as the statutory rate, not an effective rate on salary.

    # TODO: verify provincial Employees' Social Security. Provinces (PESSI/SESSI/
    #        KPESSI/BESSI) levy a further ~6% EMPLOYER-only contribution, but only
    #        up to a low, province-specific wage ceiling and with varying coverage
    #        rules. It is omitted here (employer-only, does not affect employee
    #        net, and is not uniform nationwide). Add a province parameter if the
    #        ICM ever needs the fully-loaded employer cost.
    """
    it = _normalise_type(income_type)
    if it in _EOBI_COVERED_TYPES:
        return _EOBI_EMPLOYER_RATE
    return 0.0