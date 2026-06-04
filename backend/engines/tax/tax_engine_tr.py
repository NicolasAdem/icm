"""
tax_engine_tr.py — Turkish Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (SGK 4/a — işçi)
    CivilServant        — Public-sector employees (SGK 4/c — memur)
    SelfEmployedIncome  — Self-employed (SGK 4/b — Bağ-Kur — serbest meslek erbabı)

All figures reflect 2025 Turkish tax parameters published in the Resmi Gazete
(Official Gazette) in late December 2024 and effective from 1 January 2025.

Engine internals work in Turkish Lira (TRY) because Turkish tax law is
denominated in TRY.  The ICM passes monthly gross in EUR; we convert at a
documented 2025 reference rate (TCMB annual average) and convert net back to
EUR before returning.  This is a deliberate simplification — the lira is
volatile and the "true" net for a Turkish resident depends on when income is
received during the year.  A single reference rate keeps the engine
deterministic and reproducible.

Legal sources
-------------
    Gelir Vergisi Kanunu (Income Tax Law No. 193), Article 103 — PIT brackets
    Gelir Vergisi Genel Tebliği No. 327, Resmi Gazete 30.12.2024 No. 32768 —
        2025 indexed bracket thresholds and exemption amounts
    Sosyal Sigortalar ve Genel Sağlık Sigortası Kanunu No. 5510 — SGK contribution
        rates and ceiling/floor mechanism (Articles 80–82)
    Damga Vergisi Kanunu No. 488, sayılı tarife I/IV-1-b — wage stamp duty 7.59‰
    Law No. 7349 (25.12.2021) — minimum wage exemption from income tax & stamp duty
        (introduced 2022, in force 2025; replaced the abolished AGI allowance)
    2025 minimum wage: TRY 26,005.50/month gross — set by Asgari Ücret Tespit
        Komisyonu, announced 25.12.2024, effective 01.01.2025

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0) -> float
    get_employer_social_contribution_rate(income_type)            -> float
    breakdown(gross_monthly, income_type)                         -> dict
    _apply_pit_brackets_employment(annual_taxable)                -> float (internal)
    _apply_pit_brackets_nonemployment(annual_taxable)             -> float (internal)
"""

from __future__ import annotations

# Currency this engine computes in. The simulator reads this and applies
# EUR<->TRY conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "TRY"

# ── Currency conversion ───────────────────────────────────────────────────────
# The ICM works in EUR; Turkish tax law is in TRY.  We use the TCMB (Turkish
# Central Bank) 2025 indicative annual average EUR/TRY rate.
#
# TODO: verify — the actual 2025 annual average will only be known retrospectively.
# Reasonable Q1 2025 reference is ~36–38 TRY/EUR.  Using 36.0 as a deterministic
# anchor; this should be revisited when the TCMB publishes 2025 averages.
# Source: Türkiye Cumhuriyet Merkez Bankası (TCMB) günlük döviz kurları,
#         https://www.tcmb.gov.tr/kurlar/
_EUR_TRY_REFERENCE_RATE: float = 36.0   # TRY per 1 EUR — 2025 reference

# ── Calendar ──────────────────────────────────────────────────────────────────
_MONTHS: int = 12

# ── 2025 Minimum wage (asgari ücret) — TRY/month gross ────────────────────────
# Set by Asgari Ücret Tespit Komisyonu, announced 25.12.2024, effective 01.01.2025.
# 2025 was a single-step increase (no mid-year revision announced as of writing).
# Source: Resmi Gazete 25.12.2024, Asgari Ücret Tespit Komisyonu Kararı.
_MIN_WAGE_GROSS_MONTHLY_TRY: float = 26_005.50

# ── 2025 PIT brackets (Gelir Vergisi) — TRY annual taxable income ─────────────
# Indexed under GVK Art. 103 via Gelir Vergisi Genel Tebliği No. 327,
# Resmi Gazete 30.12.2024.
# Two separate schedules apply:
#   - Ücret geliri (employment income) — applies to EmployeeSalary, CivilServant
#   - Ücret dışı gelirler (non-employment income) — applies to SelfEmployedIncome
# The first two bands are identical; the 27% band is narrower for non-employment
# income (800k vs 1.2M).
#
# TODO: verify — 4,300,000 TRY upper boundary of the 35% band. Some 2025 sources
# state 4,300,000 (Communiqué No. 327); double-check against the gazetted text
# before going to production.

# Employment-income schedule (ücret geliri)
_PIT_BRACKETS_EMPLOYMENT_TRY: list[tuple[float, float]] = [
    (   158_000.0, 0.15),
    (   330_000.0, 0.20),
    ( 1_200_000.0, 0.27),
    ( 4_300_000.0, 0.35),
    (float("inf"), 0.40),
]

# Non-employment-income schedule (ücret dışı — applies to self-employed)
_PIT_BRACKETS_NONEMPLOYMENT_TRY: list[tuple[float, float]] = [
    (   158_000.0, 0.15),
    (   330_000.0, 0.20),
    (   800_000.0, 0.27),
    ( 4_300_000.0, 0.35),
    (float("inf"), 0.40),
]

# ── Employee-side SGK / social security rates ─────────────────────────────────
# Source: Law No. 5510, Art. 81 (rates), Art. 82 (ceiling).

# Private-sector employee (4/a — işçi)
_SGK_RATE_EMPLOYEE_4A: float       = 0.14    # Long-term insurance (pension) — employee share
_UNEMPLOYMENT_RATE_4A_EMPLOYEE: float = 0.01 # İşsizlik Sigortası — employee share
# Total employee deduction at source = 15% of SGK-eligible earnings (capped at ceiling)
_TOTAL_EMPLOYEE_SS_RATE_4A: float = (
    _SGK_RATE_EMPLOYEE_4A + _UNEMPLOYMENT_RATE_4A_EMPLOYEE
)  # 0.15

# Civil servant (4/c — memur)
# Memurlar contribute under a different scheme; the personal SGK deduction is
# 16% of the pensionable base (emekli keseneği matrahı).  Memurlar do NOT pay
# unemployment insurance.
# Source: Law 5510 transitional Art. 4 and Devlet Memurları Kanunu No. 657.
_SGK_RATE_EMPLOYEE_4C: float = 0.16   # 16% personal contribution for memur
# TODO: verify — civil servant SGK is on a "pensionable base" (gösterge × katsayı
# + ek gösterge contributions etc.), NOT on the full gross salary.  Using the full
# gross as a proxy for the engine inputs slightly overstates contributions for
# real memur, but is the closest defensible approximation when the only input is
# a single monthly gross figure.

# Self-employed (4/b — Bağ-Kur)
# Total contribution 34.5% of declared earnings, between SGK floor and ceiling.
#   20.0% long-term (malullük, yaşlılık, ölüm)
#   12.5% general health insurance
#    2.0% short-term work-accident & occupational-illness
# Source: Law 5510 Art. 81 + applicable Bağ-Kur tariff.
_SE_LONGTERM_RATE: float       = 0.20
_SE_HEALTH_RATE: float         = 0.125
_SE_SHORTTERM_RATE: float      = 0.02
_TOTAL_SE_SS_RATE: float       = _SE_LONGTERM_RATE + _SE_HEALTH_RATE + _SE_SHORTTERM_RATE  # 0.345

# ── SGK ceiling and floor (2025) ──────────────────────────────────────────────
# Floor = monthly minimum wage gross.
# Ceiling = 7.5 × floor.  This applies to BOTH 4/a employees and 4/b self-employed
# declared earnings.
# Source: Law 5510 Art. 82.
_SGK_FLOOR_MONTHLY_TRY: float   = _MIN_WAGE_GROSS_MONTHLY_TRY
_SGK_CEILING_MONTHLY_TRY: float = _MIN_WAGE_GROSS_MONTHLY_TRY * 7.5  # 195,041.25

# ── Employer-side social contribution rates ───────────────────────────────────
# These are returned by get_employer_social_contribution_rate().
# Source: Law 5510 Art. 81 + İşsizlik Sigortası Kanunu No. 4447 Art. 49.

# Private-sector employer (4/a):
#   20.5% long-term insurance + general health insurance employer share
#    2.0% unemployment insurance employer share
#  = 22.5% headline
# A 5-puanlık indirim (5-point discount under Law 5510 Art. 81(ı)) reduces this
# to 17.5% for employers in good standing with timely payments.  Most ongoing
# employees benefit from the discount; we use the discounted rate as the
# default and note the headline as a comment.
#
# TODO: verify — whether the ICM context expects the discounted (17.5%) or
# headline (22.5%) employer rate.  Returning the discounted rate matches the
# rate observed in real Turkish payslips for the majority of employers.
_EMPLOYER_RATE_4A_HEADLINE: float    = 0.225   # 20.5% + 2.0%
_EMPLOYER_DISCOUNT_4A: float         = 0.05    # 5-point discount (Law 5510 Art. 81(ı))
_EMPLOYER_RATE_4A_EFFECTIVE: float   = _EMPLOYER_RATE_4A_HEADLINE - _EMPLOYER_DISCOUNT_4A  # 0.175

# Public-sector employer (4/c — the State as employer):
# Employer (kurum) share is 20% of the pensionable base.
# Source: Law 5510 transitional Art. 4 implementing rates.
_EMPLOYER_RATE_4C: float = 0.20

# Self-employed (4/b): there is no separate employer — the self-employed pays
# the entire 34.5% themselves.  By convention, the "employer share" returned for
# SelfEmployedIncome is 0.0 (no separate employer entity).
_EMPLOYER_RATE_4B: float = 0.0

# ── Stamp duty (Damga Vergisi) on wages ───────────────────────────────────────
# Wage payments are subject to stamp duty at binde 7.59 (0.759%) of gross wages.
# Source: Damga Vergisi Kanunu No. 488, sayılı tarife I/IV-1-b.
# Applies to: EmployeeSalary and CivilServant (wage-type payments).
# Does NOT apply at this rate to professional service income (serbest meslek
# kazancı), which is governed by different stamp duty rules at the payment
# voucher level and which we omit for self-employed in the ICM context.
_STAMP_DUTY_RATE_WAGES: float = 0.00759

# ── Minimum wage exemption (Asgari Ücret İstisnası) ───────────────────────────
# Law No. 7349 (25.12.2021) exempts from income tax AND stamp duty the portion
# of any wage up to the gross minimum wage.  This applies to wages of every
# employee regardless of their actual salary level — high earners also benefit
# from the exemption on the first TRY 26,005.50/month of gross.  In force 2025.
# Replaced the abolished AGI (Asgari Geçim İndirimi).
# Source: GVK Art. 23/18 and Art. 32 (amended by Law 7349).
_MIN_WAGE_EXEMPTION_ENABLED: bool = True   # Always true in 2025

# ── Income type matching (case-insensitive) ───────────────────────────────────
_EMPLOYEE_TYPE: str       = "employeesalary"
_CIVIL_SERVANT_TYPE: str  = "civilservant"
_SELF_EMPLOYED_TYPE: str  = "selfemployedincome"
_ALL_SUPPORTED: frozenset[str] = frozenset({
    _EMPLOYEE_TYPE, _CIVIL_SERVANT_TYPE, _SELF_EMPLOYED_TYPE,
})

# ── Net income floor — guards against tax-engine artefacts at very low income
# Same pattern as tax_engine_be.py: net is never less than 35% of gross.
_NET_INCOME_FLOOR_RATE: float = 0.35


# ── Internal helpers ──────────────────────────────────────────────────────────

def _apply_pit_brackets(
    annual_taxable_try: float,
    brackets: list[tuple[float, float]],
) -> float:
    """
    Apply a progressive bracket schedule to an annual taxable amount (TRY).
    Returns the total annual income tax in TRY.
    """
    if annual_taxable_try <= 0.0:
        return 0.0

    tax  = 0.0
    prev = 0.0
    for upper, rate in brackets:
        if annual_taxable_try <= prev:
            break
        band  = min(annual_taxable_try, upper) - prev
        tax  += band * rate
        prev  = upper
    return tax


def _apply_pit_brackets_employment(annual_taxable_try: float) -> float:
    """PIT on employment income (ücret geliri) — EmployeeSalary, CivilServant."""
    return _apply_pit_brackets(annual_taxable_try, _PIT_BRACKETS_EMPLOYMENT_TRY)


def _apply_pit_brackets_nonemployment(annual_taxable_try: float) -> float:
    """PIT on non-employment income (ücret dışı) — SelfEmployedIncome."""
    return _apply_pit_brackets(annual_taxable_try, _PIT_BRACKETS_NONEMPLOYMENT_TRY)


def _normalize_income_type(income_type: str) -> str:
    """Lowercase + strip spaces; raise ValueError if unknown."""
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_tr only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    return it


def _employee_social_contributions_monthly_try(
    gross_monthly_try: float,
    income_type_lc: str,
) -> float:
    """
    Compute the employee-side monthly social contribution in TRY, applying the
    SGK ceiling.  For 4/a workers the ceiling caps SGK + unemployment combined.
    For 4/c memur, no unemployment insurance; we still apply the ceiling for
    consistency with the engine's treatment of the input gross.
    """
    capped_base = min(gross_monthly_try, _SGK_CEILING_MONTHLY_TRY)

    if income_type_lc == _EMPLOYEE_TYPE:
        return capped_base * _TOTAL_EMPLOYEE_SS_RATE_4A  # 15%
    if income_type_lc == _CIVIL_SERVANT_TYPE:
        return capped_base * _SGK_RATE_EMPLOYEE_4C       # 16% — no unemployment
    # Self-employed handled via _se_social_contributions_monthly_try
    raise ValueError(f"Internal: _employee_social called with {income_type_lc}")


def _se_social_contributions_monthly_try(declared_monthly_try: float) -> float:
    """
    Self-employed (4/b — Bağ-Kur): 34.5% of declared earnings, bounded by floor
    and ceiling.  The self-employed declares a monthly earning between the SGK
    floor and ceiling; for the ICM we treat the input gross_monthly as that
    declared base.
    """
    base = max(_SGK_FLOOR_MONTHLY_TRY, min(declared_monthly_try, _SGK_CEILING_MONTHLY_TRY))
    return base * _TOTAL_SE_SS_RATE  # 34.5%


def _stamp_duty_monthly_try(
    gross_monthly_try: float,
    income_type_lc: str,
) -> float:
    """
    Wage stamp duty at 0.759% with the minimum-wage exemption applied.
    The exempt portion is min(gross, min_wage_gross).  Applies to wages only
    (EmployeeSalary, CivilServant); returns 0 for self-employed.
    """
    if income_type_lc == _SELF_EMPLOYED_TYPE:
        return 0.0

    exempt_portion = min(gross_monthly_try, _MIN_WAGE_GROSS_MONTHLY_TRY) \
                     if _MIN_WAGE_EXEMPTION_ENABLED else 0.0
    taxable_portion = max(0.0, gross_monthly_try - exempt_portion)
    return taxable_portion * _STAMP_DUTY_RATE_WAGES


def _min_wage_exemption_annual_pit_try(income_type_lc: str) -> float:
    """
    Compute the annual income tax that would apply to a person earning exactly
    the gross minimum wage.  This is the amount exempted from PIT for every
    wage earner under Law 7349.  Returns 0 for self-employed (no exemption).
    """
    if income_type_lc == _SELF_EMPLOYED_TYPE or not _MIN_WAGE_EXEMPTION_ENABLED:
        return 0.0

    # Minimum-wage employee's annual taxable base = annual gross − employee SGK.
    annual_min_wage = _MIN_WAGE_GROSS_MONTHLY_TRY * _MONTHS
    if income_type_lc == _EMPLOYEE_TYPE:
        ss_rate = _TOTAL_EMPLOYEE_SS_RATE_4A
    else:  # CivilServant
        ss_rate = _SGK_RATE_EMPLOYEE_4C
    annual_min_wage_taxable = annual_min_wage * (1.0 - ss_rate)
    return _apply_pit_brackets_employment(annual_min_wage_taxable)


def _compute_net_monthly_try(
    gross_monthly_try: float,
    income_type_lc: str,
) -> float:
    """
    Core TRY-domain computation.  Returns net monthly in TRY, rounded to 2 dp.
    Applies the 35% floor.
    """
    if gross_monthly_try <= 0.0:
        return 0.0

    # 1) Employee/civil-servant path: wage + SGK + stamp duty + PIT
    if income_type_lc in (_EMPLOYEE_TYPE, _CIVIL_SERVANT_TYPE):
        # Monthly social contributions
        ss_monthly = _employee_social_contributions_monthly_try(
            gross_monthly_try, income_type_lc,
        )
        # Annual taxable base = annual gross − annual SGK
        annual_taxable_pit = (gross_monthly_try - ss_monthly) * _MONTHS

        # Apply employment-income brackets
        annual_pit_gross = _apply_pit_brackets_employment(annual_taxable_pit)

        # Subtract the minimum-wage exemption (PIT exemption equivalent)
        annual_pit_after_exemption = max(
            0.0,
            annual_pit_gross - _min_wage_exemption_annual_pit_try(income_type_lc),
        )
        monthly_pit = annual_pit_after_exemption / _MONTHS

        # Stamp duty — already net of the min-wage exemption inside the helper
        monthly_stamp = _stamp_duty_monthly_try(gross_monthly_try, income_type_lc)

        net_monthly = gross_monthly_try - ss_monthly - monthly_pit - monthly_stamp

    # 2) Self-employed path: 34.5% Bağ-Kur + non-employment PIT brackets
    elif income_type_lc == _SELF_EMPLOYED_TYPE:
        ss_monthly = _se_social_contributions_monthly_try(gross_monthly_try)
        # Bağ-Kur contributions are deductible from professional income before PIT
        annual_taxable = max(0.0, (gross_monthly_try - ss_monthly) * _MONTHS)
        annual_pit = _apply_pit_brackets_nonemployment(annual_taxable)
        monthly_pit = annual_pit / _MONTHS
        net_monthly = gross_monthly_try - ss_monthly - monthly_pit
        # Note: no stamp duty applied here.  Real self-employed pay 20% stopaj
        # when invoicing companies, creditable against annual tax — net result
        # over the year is the same.

    else:
        raise ValueError(f"Internal: unknown income_type_lc {income_type_lc}")

    # 35% floor (matches BE engine convention — guards against weird outputs)
    floor = gross_monthly_try * _NET_INCOME_FLOOR_RATE
    return round(max(net_monthly, floor), 2)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net take-home for a Turkish resident in 2025.

    Parameters
    ----------
    gross_monthly : EUR/month gross income (the ICM works in EUR).
    income_type   : 'EmployeeSalary' | 'CivilServant' | 'SelfEmployedIncome'
                    (case-insensitive).
    fraction      : Part-time factor in (0, 1].  Default 1.0 = full-time.

    Returns
    -------
    float — EUR/month net, rounded to 2 dp.  Always ≥ 35% of gross_monthly.
            Returns 0.0 for zero/negative gross.

    Raises
    ------
    ValueError — Unknown income_type.
    """
    income_type_lc = _normalize_income_type(income_type)

    effective_gross_eur = gross_monthly * fraction
    if effective_gross_eur <= 0.0:
        return 0.0

    # Convert EUR → TRY, compute net in TRY, convert TRY → EUR
    gross_monthly_try = effective_gross_eur * _EUR_TRY_REFERENCE_RATE
    net_monthly_try   = _compute_net_monthly_try(gross_monthly_try, income_type_lc)
    net_monthly_eur   = net_monthly_try / _EUR_TRY_REFERENCE_RATE

    # Floor relative to the EUR input (defensive — protects against FX rounding)
    floor_eur = effective_gross_eur * _NET_INCOME_FLOOR_RATE
    return round(max(net_monthly_eur, floor_eur), 2)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer-side social contribution rate as a decimal.

    For 4/a private-sector employees we return the EFFECTIVE rate after the
    5-point discount (17.5%).  The headline 22.5% rate applies only to
    employers not benefiting from Law 5510 Art. 81(ı) — uncommon in practice.

    For 4/c civil servants the State pays a 20% kurum payı.
    For 4/b self-employed there is no separate employer (returns 0.0).

    TODO: verify — whether ICM consumers want the discounted (17.5%) or
    headline (22.5%) 4/a rate.  Switch _EMPLOYER_RATE_4A_EFFECTIVE for
    _EMPLOYER_RATE_4A_HEADLINE here if the headline is preferred.
    """
    income_type_lc = _normalize_income_type(income_type)
    if income_type_lc == _EMPLOYEE_TYPE:
        return _EMPLOYER_RATE_4A_EFFECTIVE
    if income_type_lc == _CIVIL_SERVANT_TYPE:
        return _EMPLOYER_RATE_4C
    if income_type_lc == _SELF_EMPLOYED_TYPE:
        return _EMPLOYER_RATE_4B
    raise ValueError(f"Internal: unknown income_type_lc {income_type_lc}")


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Detailed tax breakdown for a given monthly gross (EUR).  Intended for
    transparency, reporting, and unit-testing individual computation steps.

    All monetary fields are returned in EUR (after FX conversion) to keep the
    surface area consistent with the ICM's EUR-only data layer.  TRY-domain
    intermediate values are exposed via the *_try keys for debugging.
    """
    income_type_lc = _normalize_income_type(income_type)

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly,
            "income_type": income_type,
            "currency": "EUR",
            "fx_rate_eur_try": _EUR_TRY_REFERENCE_RATE,
            "ss_monthly": 0.0,
            "ss_annual": 0.0,
            "stamp_duty_monthly": 0.0,
            "min_wage_exemption_annual_try": 0.0,
            "annual_taxable_try": 0.0,
            "annual_tax_try": 0.0,
            "monthly_tax": 0.0,
            "net_monthly": 0.0,
            "effective_rate_pct": 0.0,
        }

    gross_try = gross_monthly * _EUR_TRY_REFERENCE_RATE

    # Compute each component in TRY, then convert back to EUR for display.
    if income_type_lc in (_EMPLOYEE_TYPE, _CIVIL_SERVANT_TYPE):
        ss_monthly_try    = _employee_social_contributions_monthly_try(gross_try, income_type_lc)
        annual_taxable_try = (gross_try - ss_monthly_try) * _MONTHS
        annual_pit_gross_try = _apply_pit_brackets_employment(annual_taxable_try)
        mw_exempt_try     = _min_wage_exemption_annual_pit_try(income_type_lc)
        annual_pit_try    = max(0.0, annual_pit_gross_try - mw_exempt_try)
        monthly_stamp_try = _stamp_duty_monthly_try(gross_try, income_type_lc)
    else:  # SelfEmployedIncome
        ss_monthly_try    = _se_social_contributions_monthly_try(gross_try)
        annual_taxable_try = (gross_try - ss_monthly_try) * _MONTHS
        annual_pit_try    = _apply_pit_brackets_nonemployment(annual_taxable_try)
        mw_exempt_try     = 0.0
        monthly_stamp_try = 0.0

    monthly_pit_try = annual_pit_try / _MONTHS
    net_monthly_eur = compute_net_monthly(gross_monthly, income_type, 1.0)

    return {
        "gross_monthly":              round(gross_monthly, 2),
        "income_type":                income_type,
        "currency":                   "EUR",
        "fx_rate_eur_try":            _EUR_TRY_REFERENCE_RATE,
        "ss_monthly":                 round(ss_monthly_try / _EUR_TRY_REFERENCE_RATE, 2),
        "ss_annual":                  round(ss_monthly_try * _MONTHS / _EUR_TRY_REFERENCE_RATE, 2),
        "stamp_duty_monthly":         round(monthly_stamp_try / _EUR_TRY_REFERENCE_RATE, 2),
        "min_wage_exemption_annual_try": round(mw_exempt_try, 2),
        "annual_taxable_try":         round(annual_taxable_try, 2),
        "annual_tax_try":             round(annual_pit_try, 2),
        "monthly_tax":                round(monthly_pit_try / _EUR_TRY_REFERENCE_RATE, 2),
        "net_monthly":                net_monthly_eur,
        "effective_rate_pct":         round((1.0 - net_monthly_eur / gross_monthly) * 100, 2),
    }