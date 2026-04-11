"""
tax_engine_at.py — Austrian Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (Arbeiter / Angestellte)
    CivilServant        — Public-sector employees (Beamte / Vertragsbedienstete)
    SelfEmployedIncome  — Self-employed (Selbständige / Gewerbetreibende)

All figures reflect 2025 Austrian tax parameters effective 1 January 2025:

    PIT brackets:           0 % / 20 % / 30 % / 40 % / 48 % / 50 % / 55 %
    ASVG employee rate:     15.12 % base + income-banded ALV (0–2.95 %)
    ASVG ceiling:           EUR 6,450 / month (EUR 77,400 / year)
    Civil servant SV:       17.65 % flat (pension 12.55 % + health 4.10 % +
                            WBF 0.50 % + AK 0.50 %)
    GSVG self-employed:     26.83 % on income capped at EUR 7,525 / month
                            + EUR 12.07 / month UV fixed
    Standard deductions:    Werbungskostenpauschale EUR 132 / year (§16 Abs. 3 EStG)
                            Sonderausgabenpauschale EUR 60 / year (§18 EStG)
                            Verkehrsabsetzbetrag EUR 487 / year credit (§33 Abs. 5 EStG)
    SE Gewinnfreibetrag:    15 % of first EUR 33,000 net profit (§10 EStG)
    Net income floor:       35 % of gross (avoids rounding artefacts at low incomes)

Key 2025 legislative changes vs 2024:
    All PIT thresholds raised +3.83 % via Progressionsabgeltungsverordnung 2025
    (BGBl. II Nr. 232/2024) — automatic cold-progression offset.
    FLAF/DB rate cut from 3.9 % to 3.7 % (employer-side only; not modelled here).
    55 % top bracket extended to 2029 via BGBl. I Nr. 7/2025.

Sources:
    §33 EStG 1988 (RIS, in force 1.1.2025)
    Progressionsabgeltungsverordnung 2025 — BGBl. II Nr. 232/2024
    §51 ASVG, BGBl. II Nr. 417/2024 (SV-Werte 2025)
    §22 GehG 1956 (Pensionsbeitrag Beamte)
    §20 B-KUVG (Krankenversicherung Beamte)
    GSVG / SVS — BGBl. II Nr. 417/2024
    WKO Beitragswesen Dienstnehmer 2025 (wko.at, retrieved Jan 2025)
    BDO Sozialversicherungswerte 2025 (bdo.at, retrieved Jan 2025)
    BVAEB Beitragsrechtliche Werte 2025 (bvaeb.at, retrieved Jan 2025)
    BMF Steuerabsetzbeträge 2025 (bmf.gv.at, retrieved Jan 2025)
    KPMG Tarifstufen Einkommensteuer 2025 (kpmg.com/at, Dec 2024)

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction_of_time) -> float
    get_employer_social_contribution_rate(income_type)                -> float
    _apply_pit_brackets(annual_taxable)                               -> float  (internal)
"""

from __future__ import annotations

# ── 2025 Austrian tax constants ───────────────────────────────────────────────

_MONTHS: int = 12

# ── PIT bracket schedule — §33 Abs. 1 EStG 1988, adjusted for 2025 by
#    Progressionsabgeltungsverordnung 2025 (BGBl. II Nr. 232/2024, +3.83 %)
#    Tuple: (upper bound inclusive, marginal rate)
#    Note: 0 % band terminates at 13,308; all income above is taxable at the
#    bracket rate. The 55 % band (>EUR 1,000,000) is extended to 2029 by
#    BGBl. I Nr. 7/2025 (Budgetsanierungsmaßnahmengesetz 2025).
_PIT_BRACKETS: list[tuple[float, float]] = [
    (13_308.0,    0.00),   # 0 %  — §33 Abs. 1 Z 1 EStG
    (21_617.0,    0.20),   # 20 % — §33 Abs. 1 Z 2 EStG
    (35_836.0,    0.30),   # 30 % — §33 Abs. 1 Z 3 EStG
    (69_166.0,    0.40),   # 40 % — §33 Abs. 1 Z 4 EStG
    (103_072.0,   0.48),   # 48 % — §33 Abs. 1 Z 5 EStG
    (1_000_000.0, 0.50),   # 50 % — §33 Abs. 1 Z 6 EStG
    (float("inf"), 0.55),  # 55 % — §33 Abs. 1 Z 7 EStG (extended to 2029)
]

# ── ASVG employee social contributions — §51 ASVG, BGBl. II Nr. 417/2024
#    Breakdown: PV 10.25 % + KV 3.87 % + WBF 0.50 % + AK 0.50 % = 15.12 %
#    ALV (Arbeitslosenversicherung) is income-banded and added separately below.
_ASVG_BASE_RATE: float       = 0.1512   # PV + KV + WBF + AK; excludes ALV
_ASVG_CEILING_MONTHLY: float = 6_450.0  # Höchstbeitragsgrundlage — §45 ASVG, BGBl. II Nr. 417/2024

# ALV income-dependent employee rates — §2a Arbeitsmarktpolitik-Finanzierungsgesetz (AMPFG)
# Brackets apply to the capped monthly contribution basis (min(gross, ceiling)):
_ALV_THRESHOLD_0: float    = 2_074.0   # ≤ this: 0 % ALV (§2a AMPFG Abs. 1 Z 1)
_ALV_THRESHOLD_1: float    = 2_262.0   # ≤ this: 1 % ALV (§2a AMPFG Abs. 1 Z 2)
_ALV_THRESHOLD_2: float    = 2_451.0   # ≤ this: 2 % ALV (§2a AMPFG Abs. 1 Z 3)
_ALV_RATE_FULL: float      = 0.0295    # > 2,451: full 2.95 % ALV (§2a AMPFG Abs. 1 Z 4)

# ── Civil servant social contributions — §22 GehG 1956; §20 B-KUVG
#    Applies to harmonized and non-harmonized Beamte as a combined rate.
#    Total: PV 12.55 % + KV 4.10 % + WBF 0.50 % + AK 0.50 % = 17.65 %
#    Unemployment insurance (ALV) does not apply — Beamte are unkündbar.
#    NOTE: Non-harmonized Beamte (born <1955, appointed <2005) pay PV on full
#    salary with no ceiling; this engine applies the rate to full gross for
#    conservatism/simplicity. Ceiling difference is <1 % for most salaries.
_CS_PENSION_RATE: float = 0.1255   # §22 GehG — Pensionsbeitrag Dienstnehmer
_CS_HEALTH_RATE: float  = 0.0410   # §20 B-KUVG — Krankenversicherungsbeitrag
_CS_WBF_RATE: float     = 0.0050   # Wohnbauförderungsbeitrag (same as ASVG)
_CS_AK_RATE: float      = 0.0050   # AK-Umlage (same as ASVG)
_CS_SV_TOTAL: float     = _CS_PENSION_RATE + _CS_HEALTH_RATE + _CS_WBF_RATE + _CS_AK_RATE
# = 17.65 %

# ── Self-employed (GSVG) contributions — GSVG, BGBl. II Nr. 417/2024
#    PV 18.50 % + KV 6.80 % + SV-Vorsorge 1.53 % = 26.83 % on capped basis
_GSVG_RATE: float           = 0.2683   # §25 GSVG (PV) + §26 GSVG (KV) + §23b GSVG (Vorsorge)
_GSVG_UV_MONTHLY: float     = 12.07    # Unfallversicherung fixed amount — §25 GSVG
_GSVG_MIN_MONTHLY: float    = 551.10   # Mindestbeitragsgrundlage = Geringfügigkeitsgrenze 2025
_GSVG_MAX_MONTHLY: float    = 7_525.0  # Höchstbeitragsgrundlage GSVG — §25 GSVG

# ── Standard employee/civil-servant deductions — §16 Abs. 3 & §18 EStG 1988
_WERBUNGSKOSTEN_ANNUAL: float = 132.0  # Werbungskostenpauschale — §16 Abs. 3 EStG
_SONDERAUSGABEN_ANNUAL: float = 60.0   # Sonderausgabenpauschale — §18 Abs. 2 Z 1 EStG

# ── Verkehrsabsetzbetrag — §33 Abs. 5 Z 1 EStG 1988, AJ 2025
#    A tax credit (subtracted from computed tax, not from taxable income).
#    Applied automatically in payroll; income-independent at base amount.
_VERKEHRSABSETZBETRAG: float = 487.0   # EUR/year (confirmed: WKO, BMF, USP — all 2025)

# ── Self-employed Gewinnfreibetrag — §10 EStG 1988
#    Automatic 15 % deduction on the first EUR 33,000 of net profit.
_GFB_RATE: float = 0.15          # §10 Abs. 1 Z 1 EStG — Grundfreibetrag
_GFB_CAP_BASE: float = 33_000.0  # §10 Abs. 1 Z 1 EStG — basis ceiling for Grundfreibetrag

# ── Net income floor (avoids nonsensical results at very low incomes) ─────────
_NET_INCOME_FLOOR_RATE: float = 0.35  # minimum net = 35 % of gross_monthly

# ── Employer social contribution rates — §51 ASVG + §41 FLAG + §9 KommStG
#    Used by get_employer_social_contribution_rate() only; not in net calculation.
_EMPLOYER_SV_EMPLOYEE: float      = 0.2098   # PV 12.55 + KV 3.78 + UV 1.10 + ALV 2.95
                                              # + IESG 0.10 + WBF 0.50 — §51 ASVG
_EMPLOYER_FLAF_DB: float          = 0.0370   # Dienstgeberbeitrag FLAF — §41 FLAG (reduced
                                              # from 3.9 % to 3.7 % effective 1.1.2025)
_EMPLOYER_DZ_WIEN: float          = 0.0036   # Dienstgeberzuschlag Wien — §129 WKG
                                              # (varies by Bundesland: 0.31–0.40 %)
_EMPLOYER_KOMMST: float           = 0.0300   # Kommunalsteuer — §9 KommStG 1993
_EMPLOYER_BVK: float              = 0.0153   # Mitarbeitervorsorgekasse — §6 BMSVG (no ceiling)
_EMPLOYER_TOTAL_EMPLOYEE: float   = (
    _EMPLOYER_SV_EMPLOYEE + _EMPLOYER_FLAF_DB + _EMPLOYER_DZ_WIEN
    + _EMPLOYER_KOMMST + _EMPLOYER_BVK
)  # ≈ 29.57 % (Wien reference Bundesland)

# Civil servant employer side is minimal: KV 3.535 % + UV 0.47 % + WBF 0.50 %
# (pension is unfunded — paid from Bundesbudget, not via SV)
_EMPLOYER_SV_CIVIL_SERVANT: float = 0.0400  # approximate B-KUVG + WBF; DB/DZ/KommSt
                                             # apply normally; BVK does not apply
_EMPLOYER_TOTAL_CIVIL_SERVANT: float = (
    _EMPLOYER_SV_CIVIL_SERVANT + _EMPLOYER_FLAF_DB + _EMPLOYER_DZ_WIEN + _EMPLOYER_KOMMST
)  # ≈ 11.06 % (pension not included)

# Self-employed have no employer — return 0.0
_EMPLOYER_TOTAL_SE: float = 0.0

# Supported income types
_EMPLOYEE_TYPES: frozenset[str] = frozenset({"employeesalary"})
_CIVIL_SERVANT_TYPES: frozenset[str] = frozenset({"civilservant"})
_SE_TYPES: frozenset[str] = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str] = _EMPLOYEE_TYPES | _CIVIL_SERVANT_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _alv_rate(monthly_basis: float) -> float:
    """
    Return the employee-side ALV rate for a given capped monthly contribution basis.
    §2a Arbeitsmarktpolitik-Finanzierungsgesetz (AMPFG), in force 1.1.2025.
    """
    if monthly_basis <= _ALV_THRESHOLD_0:
        return 0.0
    elif monthly_basis <= _ALV_THRESHOLD_1:
        return 0.01
    elif monthly_basis <= _ALV_THRESHOLD_2:
        return 0.02
    return _ALV_RATE_FULL


def _apply_pit_brackets(annual_taxable: float) -> float:
    """
    Apply the 2025 Austrian PIT bracket schedule (§33 Abs. 1 EStG 1988) to
    the annual net taxable income and return the gross annual income tax.

    Austria has no municipal surcharge on income tax (unlike Belgium).
    The Verkehrsabsetzbetrag is a credit applied after this calculation.

    Returns 0.0 for zero or negative taxable income.
    """
    if annual_taxable <= 0.0:
        return 0.0
    tax = 0.0
    prev = 0.0
    for upper, rate in _PIT_BRACKETS:
        if annual_taxable <= prev:
            break
        band = min(annual_taxable, upper) - prev
        tax += band * rate
        prev = upper
    return tax


def _social_contributions_annual(annual_gross: float, income_type_lower: str) -> float:
    """
    Compute annual social security contributions for the given income type.

    EmployeeSalary:
        ASVG base rate (15.12 %) + income-banded ALV (0–2.95 %) applied to
        min(monthly_gross, EUR 6,450), then annualised.

    CivilServant:
        GehG/B-KUVG flat rate (17.65 %) applied to full annual gross.
        No ceiling is applied (conservative; non-harmonized Beamte have none).
        Components: PV 12.55 % + KV 4.10 % + WBF 0.50 % + AK 0.50 % = 17.65 %.

    SelfEmployedIncome:
        GSVG rate (26.83 %) applied to capped monthly basis
        [EUR 551.10, EUR 7,525] + EUR 12.07/month UV fixed.
    """
    if income_type_lower in _EMPLOYEE_TYPES:
        monthly_gross = annual_gross / _MONTHS
        capped = min(monthly_gross, _ASVG_CEILING_MONTHLY)
        total_rate = _ASVG_BASE_RATE + _alv_rate(capped)
        return capped * total_rate * _MONTHS

    if income_type_lower in _CIVIL_SERVANT_TYPES:
        return annual_gross * _CS_SV_TOTAL

    # SelfEmployedIncome
    monthly_gross = annual_gross / _MONTHS
    capped = max(_GSVG_MIN_MONTHLY, min(monthly_gross, _GSVG_MAX_MONTHLY))
    return (capped * _GSVG_RATE + _GSVG_UV_MONTHLY) * _MONTHS


def _income_tax_annual(
    annual_gross: float,
    sv_annual: float,
    income_type_lower: str,
) -> float:
    """
    Compute the annual income tax after social contributions and standard deductions.

    For EmployeeSalary / CivilServant:
        Taxable income = gross − SV − Werbungskostenpauschale − Sonderausgabenpauschale
        Tax = PIT(taxable) − Verkehrsabsetzbetrag (tax credit, §33 Abs. 5 EStG)

    For SelfEmployedIncome:
        Taxable income = (gross − SV) × (1 − Gewinnfreibetragssatz on first €33k)
        No Verkehrsabsetzbetrag (employee credit, not applicable to SE income).
    """
    after_sv = annual_gross - sv_annual

    if income_type_lower in (_EMPLOYEE_TYPES | _CIVIL_SERVANT_TYPES):
        std_ded = _WERBUNGSKOSTEN_ANNUAL + _SONDERAUSGABEN_ANNUAL
        taxable = max(0.0, after_sv - std_ded)
        pit = _apply_pit_brackets(taxable)
        pit = max(0.0, pit - _VERKEHRSABSETZBETRAG)
        return pit

    # SelfEmployedIncome — §10 EStG Grundfreibetrag (Gewinnfreibetrag)
    gfb = min(after_sv * _GFB_RATE, _GFB_CAP_BASE * _GFB_RATE)
    taxable = max(0.0, after_sv - gfb)
    return _apply_pit_brackets(taxable)


def _net_monthly_from_annual(
    annual_gross: float,
    gross_monthly: float,
    income_type_lower: str,
) -> float:
    """
    Core net income computation shared by compute_net_monthly().
    Returns net monthly income (EUR, rounded to 2 decimal places).
    Floor of 35 % of gross_monthly is enforced.
    """
    sv_annual = _social_contributions_annual(annual_gross, income_type_lower)
    pit_annual = _income_tax_annual(annual_gross, sv_annual, income_type_lower)
    net_annual = annual_gross - sv_annual - pit_annual
    net_monthly = round(net_annual / _MONTHS, 2)
    floor = round(gross_monthly * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly, floor)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """
    Compute monthly net income for an Austrian resident in 2025.

    Parameters
    ----------
    gross_monthly    : Monthly gross income in EUR (before any deductions).
    income_type      : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                       (case-insensitive).
    fraction_of_time : Part-time factor (1.0 = full-time). Scales the effective
                       gross before tax computation.

    Returns
    -------
    float — Monthly net income in EUR, rounded to 2 decimal places.
            Always ≥ 35 % of gross_monthly (floor clamping).
            Returns 0.0 for zero or negative gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.

    Notes
    -----
    The Jahressechstel preferential taxation of 13th/14th month salary (§67 EStG)
    is not modelled here — the ICM operates on regular monthly amounts. Callers
    working with 14-payment salary structures should pass the regular monthly
    component (gross / 14) and handle special payments separately.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_at only handles EmployeeSalary, CivilServant, and "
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
    Return a detailed tax computation breakdown for a given monthly gross income.

    Intended for transparency, reporting, and unit-testing individual steps.
    Defaults to EmployeeSalary for backward compatibility with ICM callers.

    Returns a dict with keys:
        gross_monthly       — input gross income (EUR/month)
        income_type         — income type used
        sv_monthly          — social contributions (EUR/month)
        sv_annual           — social contributions (EUR/year)
        annual_taxable      — gross after social contributions (EUR/year)
        std_deductions      — Werbungskosten + Sonderausgaben, or GFB for SE (EUR/year)
        net_taxable         — annual net taxable after all deductions (EUR/year)
        annual_tax          — PIT payable (EUR/year)
        monthly_tax         — PIT payable (EUR/month)
        net_monthly         — final net income after all deductions (EUR/month)
        effective_rate_pct  — effective total deduction rate as a percentage
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_at only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "sv_monthly": 0.0, "sv_annual": 0.0,
            "annual_taxable": 0.0, "std_deductions": 0.0,
            "net_taxable": 0.0, "annual_tax": 0.0,
            "monthly_tax": 0.0, "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    annual_gross = gross_monthly * _MONTHS
    sv_annual    = _social_contributions_annual(annual_gross, it)
    sv_monthly   = round(sv_annual / _MONTHS, 2)
    after_sv     = annual_gross - sv_annual

    if it in (_EMPLOYEE_TYPES | _CIVIL_SERVANT_TYPES):
        std_deductions = _WERBUNGSKOSTEN_ANNUAL + _SONDERAUSGABEN_ANNUAL
        net_taxable    = max(0.0, after_sv - std_deductions)
        pit            = _apply_pit_brackets(net_taxable)
        annual_tax     = max(0.0, pit - _VERKEHRSABSETZBETRAG)
    else:
        gfb            = min(after_sv * _GFB_RATE, _GFB_CAP_BASE * _GFB_RATE)
        std_deductions = gfb
        net_taxable    = max(0.0, after_sv - gfb)
        annual_tax     = _apply_pit_brackets(net_taxable)

    monthly_tax = round(annual_tax / _MONTHS, 2)
    net_monthly = _net_monthly_from_annual(annual_gross, gross_monthly, it)
    eff_rate    = round((1.0 - net_monthly / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly":      gross_monthly,
        "income_type":        income_type,
        "sv_monthly":         sv_monthly,
        "sv_annual":          round(sv_annual, 2),
        "annual_taxable":     round(after_sv, 2),
        "std_deductions":     round(std_deductions, 2),
        "net_taxable":        round(net_taxable, 2),
        "annual_tax":         round(annual_tax, 2),
        "monthly_tax":        monthly_tax,
        "net_monthly":        net_monthly,
        "effective_rate_pct": eff_rate,
    }


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer-side total social contribution rate as a decimal.

    For EmployeeSalary:
        ~29.57 % (Wien reference Bundesland; varies ±0.05 % by Bundesland
        due to differing DZ rates). Includes ASVG SV (20.98 %), FLAF DB
        (3.70 %), DZ Wien (0.36 %), Kommunalsteuer (3.00 %), and BVK (1.53 %).

    For CivilServant:
        ~11.06 % — ASVG SV equivalent (B-KUVG, 4.0 %) + FLAF DB (3.70 %) +
        DZ Wien (0.36 %) + KommSt (3.00 %). Pension is funded from the state
        budget rather than via an employer SV contribution; BVK does not apply.

    For SelfEmployedIncome:
        0.0 — self-employed persons have no employer counterpart.

    Parameters
    ----------
    income_type : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                  (case-insensitive).

    Returns
    -------
    float — Employer contribution rate as a decimal (e.g. 0.2957 for 29.57 %).

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_at only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    if it in _EMPLOYEE_TYPES:
        return _EMPLOYER_TOTAL_EMPLOYEE
    if it in _CIVIL_SERVANT_TYPES:
        return _EMPLOYER_TOTAL_CIVIL_SERVANT
    return _EMPLOYER_TOTAL_SE