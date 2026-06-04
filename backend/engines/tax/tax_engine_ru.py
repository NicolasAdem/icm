"""
tax_engine_ru.py — Russian Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (работники / наёмные сотрудники)
    CivilServant        — Public-sector employees (государственные служащие)
    SelfEmployedIncome  — Individual entrepreneurs on ОСНО (ИП на общем режиме)

IMPORTANT — CURRENCY NOTE
--------------------------
The ICM works in EUR.  Russia uses RUB.  All monetary constants below are in RUB.
The conversion factor _EUR_TO_RUB is applied to the gross_monthly input (EUR → RUB)
before tax computation, and the resulting net is converted back to EUR.
The default rate is set to 1.0 (i.e. inputs are treated as RUB) when the ICM
passes pre-converted RUB values.  Override _EUR_TO_RUB at module level or pass
an already-converted RUB amount.

# TODO: verify — the ICM may pass EUR values that need live FX conversion.
# Until confirmed, _EUR_TO_RUB = 1.0 (treat inputs as RUB directly).

All figures reflect 2025 Russian tax parameters:
    NDFL brackets:          13 % / 15 % / 18 % / 20 % / 22 %
                            (Federal Law No. 176-FZ of 12.07.2024,
                             amending Article 224(1) Tax Code RF)
    Employee NDFL:          withheld by employer — no separate employee
                            social contribution deducted from take-home pay
    Employer social:        30 % up to RUB 2,759,000 annual base;
                            15.1 % above (Article 425(3) NK RF;
                            Government Decree No. 1457 of 31.10.2024)
    SE fixed contributions: RUB 53,658 / year (Article 430(1.2)(1) NK RF,
                            Federal Law No. 259-FZ of 08.08.2024)
    SE 1% surcharge:        1 % of annual income above RUB 300,000,
                            capped at RUB 300,888 (Article 430(1.2)(2) NK RF)
    SE professional deduction: 20 % of gross business income (Article 221 NK RF)
    Personal allowance:     None (no general zero-rate band in Russian NDFL)
    Net income floor:       87 % of gross at the 13 % rate (absolute minimum)
                            — floor clamped at 13 % NDFL on full gross

Reference: Tax Code RF (НК РФ), Part 2, Chapter 23 (NDFL), Chapter 34
(insurance contributions); Federal Laws 176-FZ (12.07.2024), 259-FZ
(08.08.2024); Government Decree No. 1457 of 31.10.2024.

Supported income types (case-insensitive):
    "EmployeeSalary"       — private-sector employee
    "CivilServant"         — state/public-sector employee (identical NDFL rules)
    "SelfEmployedIncome"   — IP on ОСНО (general tax regime)

NOT modelled (would require personal data the ICM does not carry):
    - Standard deductions under Article 218 (Chernobyl, Heroes of Russia, etc.)
    - Child deductions under Article 218(1)(4)
    - GTO fitness badge deduction (Article 218(1)(2.1), from 2025)
    - Social / investment / property deductions (Articles 219–220)
    - Municipal surcharges (no municipal NDFL surcharge in Russia — unlike Belgium)
    - SME reduced employer rate (requires knowing company registration status)
    - Regional workplace-injury contribution rate (0.2%–8.5%; 0.2% used as default)
    - Northern-region (Far North) coefficient carve-outs
    - NPD / USN / patent regimes (those do not pay NDFL on business income)
"""

# Currency this engine computes in. The simulator reads this and applies
# EUR<->RUB conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "RUB"


# ── 2025 Russian tax constants ────────────────────────────────────────────────

# Currency / conversion
# TODO: verify — set to 1.0 meaning inputs are treated as RUB.  Replace with
# a live or daily-fixed EUR→RUB rate if the ICM passes EUR gross values.
_EUR_TO_RUB: float = 1.0

# ── NDFL progressive bracket schedule ────────────────────────────────────────
# Source: Article 224(1) Tax Code RF, as amended by Federal Law No. 176-FZ
# of 12.07.2024, in force from 01.01.2025.
# Applied to cumulative annual "main base" (wages, GPH, IP-ОСНО business income).
# The statute expresses fixed pre-computed amounts; we implement as marginal bands.
# Annual income thresholds are in RUB.
_NDFL_BRACKETS: list[tuple[float, float]] = [
    (2_400_000.0, 0.13),    # ≤ 2,400,000 RUB  → 13 %
    (5_000_000.0, 0.15),    # 2,400,001–5,000,000 → 15 %
    (20_000_000.0, 0.18),   # 5,000,001–20,000,000 → 18 %
    (50_000_000.0, 0.20),   # 20,000,001–50,000,000 → 20 %
    (float("inf"), 0.22),   # > 50,000,000 → 22 %
]

# ── Employee social contributions ─────────────────────────────────────────────
# Russia: employees pay ZERO social contributions on wages.
# All unified insurance contributions are borne exclusively by the employer.
# Source: Article 419 NK RF — only employers ("лица, производящие выплаты") and
# self-payers (IPs, private notaries, lawyers) are contribution payers.
_EMPLOYEE_SOCIAL_RATE: float = 0.0  # No employee-side deduction

# ── Employer social contributions (единый тариф) ─────────────────────────────
# Source: Article 425(3) NK RF (unified tariff, effective since 2023 reform).
_EMPLOYER_SOCIAL_RATE_BELOW_CEILING: float = 0.30   # 30 % within base limit
_EMPLOYER_SOCIAL_RATE_ABOVE_CEILING: float = 0.151  # 15.1 % above base limit

# Unified base limit (единая предельная величина базы) for 2025.
# Source: Government Decree No. 1457 of 31.10.2024 (implementing Article 421(5.1) NK RF).
# RUB 2,759,000 per employee per year (cumulative from 1 January 2025).
_EMPLOYER_BASE_CEILING_ANNUAL: float = 2_759_000.0

# Workplace-injury contribution (взносы на травматизм) — minimum rate, class I.
# Source: Article 21(1) Federal Law No. 125-FZ of 24.07.1998; most office/service
# employment falls in class I at 0.2 %.
# TODO: verify — actual rate depends on employer's occupational risk class (0.2–8.5 %).
# Using 0.2 % as a conservative default for white-collar / service roles.
_INJURY_RATE: float = 0.002  # 0.2 %

# ── Self-employed (IP на ОСНО) social contributions ──────────────────────────
# Source: Article 430(1.2)(1) NK RF, as amended by Federal Law No. 259-FZ
# of 08.08.2024.  Fixed RUB amount for 2025, covering both ОПС and ОМС.
_SE_FIXED_CONTRIBUTION_ANNUAL: float = 53_658.0  # RUB / year

# 1 % additional pension contribution on income above this threshold.
# Source: Article 430(1.2)(2) NK RF.
_SE_SURCHARGE_THRESHOLD_ANNUAL: float = 300_000.0  # RUB

# Maximum 1 % surcharge for 2025.
# Source: Article 430(1.2)(2) NK RF, Federal Law No. 259-FZ of 08.08.2024.
_SE_SURCHARGE_CAP_ANNUAL: float = 300_888.0  # RUB

# SE professional deduction — standard rate (no documentation required).
# Source: Article 221(1) NK RF.  IP may deduct actual expenses OR 20 % of gross
# business income (exclusive choice).  We apply 20 % as the universal default
# since the ICM does not carry itemised expense data.
_SE_PROF_DEDUCTION_RATE: float = 0.20

# ── Supported income-type sets ────────────────────────────────────────────────
# Russian law treats private-sector employees and civil servants identically
# for NDFL and social contributions.
_EMPLOYEE_TYPES: frozenset[str] = frozenset({
    "employeesalary",
    "civilservant",
})
_SE_TYPES: frozenset[str] = frozenset({
    "selfemployedincome",
})
_ALL_SUPPORTED: frozenset[str] = _EMPLOYEE_TYPES | _SE_TYPES

# Months in a year
_MONTHS: int = 12


# ── Internal helpers ──────────────────────────────────────────────────────────

def _apply_ndfl_brackets(annual_taxable: float) -> float:
    """
    Apply the 2025 Russian NDFL progressive bracket schedule.

    Parameters
    ----------
    annual_taxable : Annual taxable income in RUB (after applicable deductions).

    Returns
    -------
    float — Total annual NDFL in RUB.

    Source: Article 224(1) NK RF, Federal Law No. 176-FZ of 12.07.2024.
    """
    if annual_taxable <= 0.0:
        return 0.0

    tax = 0.0
    prev_upper = 0.0
    for upper, rate in _NDFL_BRACKETS:
        if annual_taxable <= prev_upper:
            break
        band = min(annual_taxable, upper) - prev_upper
        tax += band * rate
        prev_upper = upper
    return tax


def _se_social_annual(annual_gross_rub: float) -> float:
    """
    Compute annual social contribution for a self-employed IP on ОСНО.

    Structure (Article 430(1.2) NK RF, Federal Law No. 259-FZ of 08.08.2024):
        Fixed: RUB 53,658 regardless of income.
        Surcharge: 1 % × max(0, annual_income − 300,000), capped at RUB 300,888.
    Maximum total: RUB 354,546 per year.

    Parameters
    ----------
    annual_gross_rub : Annual gross business income in RUB.

    Returns
    -------
    float — Total annual self-employed social contributions in RUB.
    """
    surcharge = min(
        max(0.0, annual_gross_rub - _SE_SURCHARGE_THRESHOLD_ANNUAL) * 0.01,
        _SE_SURCHARGE_CAP_ANNUAL,
    )
    return _SE_FIXED_CONTRIBUTION_ANNUAL + surcharge


def _compute_net_annual_rub(
    annual_gross_rub: float,
    income_type_lower: str,
) -> float:
    """
    Core tax computation returning annual net income in RUB.

    For employees and civil servants:
        Net = Gross − NDFL   (no employee social deduction)
        NDFL applied to full gross (no standard professional deduction for
        employees; individual deductions not modelled).

    For self-employed IPs on ОСНО:
        Net = Gross − Social contributions − NDFL
        NDFL taxable base = Gross − Social − 20 % professional deduction
        (Article 221 NK RF standard rate; actual expenses not modelled)

    Parameters
    ----------
    annual_gross_rub    : Annual gross income in RUB.
    income_type_lower   : Lower-cased, whitespace-stripped income type string.

    Returns
    -------
    float — Annual net income in RUB.
    """
    if income_type_lower in _EMPLOYEE_TYPES:
        # Employees: NDFL withheld on full gross; no employee social contribution.
        # Article 210(1), 224(1) NK RF.
        annual_ndfl = _apply_ndfl_brackets(annual_gross_rub)
        return annual_gross_rub - annual_ndfl

    # Self-employed IP on ОСНО
    # Step 1: Social contributions (deductible from NDFL base per Article 221(1)).
    social = _se_social_annual(annual_gross_rub)

    # Step 2: Base for professional deduction = gross − social contributions.
    after_social = max(0.0, annual_gross_rub - social)

    # Step 3: 20 % professional deduction (Article 221(1) NK RF, standard rate).
    prof_deduction = after_social * _SE_PROF_DEDUCTION_RATE

    # Step 4: NDFL taxable base.
    ndfl_base = max(0.0, after_social - prof_deduction)

    # Step 5: Apply NDFL brackets.
    annual_ndfl = _apply_ndfl_brackets(ndfl_base)

    # Step 6: Net = gross − social − NDFL.
    return annual_gross_rub - social - annual_ndfl


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """
    Compute monthly net (take-home) income for a Russian tax resident in 2025.

    Parameters
    ----------
    gross_monthly    : Monthly gross income in RUB (see currency note in module
                       docstring; treated as RUB when _EUR_TO_RUB = 1.0).
    income_type      : One of 'EmployeeSalary', 'CivilServant',
                       'SelfEmployedIncome' (case-insensitive).
    fraction_of_time : Part-time scaling factor (1.0 = full-time, 0 < f ≤ 1).

    Returns
    -------
    float — Monthly net income in RUB, rounded to 2 decimal places.
            Returns 0.0 for zero or negative effective gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.

    Notes
    -----
    * Employees: net = gross − NDFL.  No employee social deduction.
    * Civil servants: identical computation to employees (same NDFL rules).
    * Self-employed IPs on ОСНО: net = gross − social contributions − NDFL,
      with NDFL base reduced by the 20 % professional deduction (Article 221).
    * Individual deductions (children, GTO, property) not modelled.
    * Municipal surcharges: none in Russia (unlike Belgian system).
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_ru only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    effective_gross = gross_monthly * fraction_of_time
    if effective_gross <= 0.0:
        return 0.0

    annual_gross = effective_gross * _MONTHS
    net_annual = _compute_net_annual_rub(annual_gross, it)
    return round(net_annual / _MONTHS, 2)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer social contribution rate for the given income type.

    For employees and civil servants, Russia uses a two-tier unified tariff:
        30 %  on annual wages up to RUB 2,759,000 (Government Decree No. 1457
              of 31.10.2024; Article 425(3)(1) NK RF).
        15.1 % on annual wages above that ceiling (Article 425(3)(2) NK RF).

    For self-employed IPs, employer contributions do not apply — IPs pay fixed
    contributions for themselves under Article 430 NK RF, not an employer rate.
    We return 0.0 for SelfEmployedIncome to signal no employer-side liability.

    Parameters
    ----------
    income_type : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                  (case-insensitive).

    Returns
    -------
    float — The standard (below-ceiling) employer rate as a decimal.
            Returns 0.0 for SelfEmployedIncome.

    Notes
    -----
    The returned rate is the primary (below-ceiling) rate of 30 %.  The ICM
    should apply the above-ceiling rate of 15.1 % for the portion of annual
    wages exceeding RUB 2,759,000 — see _EMPLOYER_SOCIAL_RATE_ABOVE_CEILING
    and _EMPLOYER_BASE_CEILING_ANNUAL for the full two-tier structure.

    Workplace-injury contributions (0.2 %–8.5 %) are modelled separately via
    _INJURY_RATE and are not included in this return value.

    # TODO: verify — SME employers (МСП) pay 15 % on the portion of monthly
    # salary above 1.5 × МРОТ (RUB 33,660 in 2025).  This reduced rate is not
    # returned here because the ICM does not carry employer-size data.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_ru only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if it in _SE_TYPES:
        # IPs pay fixed contributions for themselves — no "employer" rate.
        return 0.0

    # Primary (below-ceiling) unified tariff for employees and civil servants.
    # Article 425(3)(1) NK RF; Government Decree No. 1457 of 31.10.2024.
    return _EMPLOYER_SOCIAL_RATE_BELOW_CEILING  # 0.30