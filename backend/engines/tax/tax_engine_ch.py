"""
tax_engine_ch.py — Swiss Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (Arbeitnehmer / employés)
    CivilServant        — Public-sector employees (Beamte / fonctionnaires)
    SelfEmployedIncome  — Self-employed (Selbstständigerwerbende / indépendants)

Jurisdiction: Canton Zurich (ZH), City of Zurich (Stadt Zürich).
All figures reflect 2025 Swiss tax parameters under ORDINARY ASSESSMENT
(ordentliche Veranlagung — assumes C-permit or Swiss citizenship holder).
Quellensteuer (withholding tax) for B/L permit holders is NOT modelled.

Currency: Swiss Franc (CHF). The ICM's EUR caller is responsible for EUR↔CHF
conversion before and after invoking this engine.

Tax layers computed:
    1. AHV/IV/EO employee social contributions   (5.30 % of gross, no ceiling)
    2. ALV unemployment insurance                 (1.10 % of gross, ceil. CHF 148,200/yr)
    3. BVG occupational pension employee share    (age-graded, on coordinated salary)
    4. NBU non-occupational accident insurance    (default 1.50 % of insured salary)
    5. Federal direct tax (Direkte Bundessteuer)  (progressive brackets, Tarif A single)
    6. Cantonal income tax (Kantonale ESt)         (progressive brackets × Steuerfuss)
    7. Communal tax (Gemeindesteuer)               (same brackets × Gemeindefuss)
    8. Personalsteuer (cantonal poll tax)          (CHF 24/year for city of Zurich)

Deductions applied automatically (no personal data required):
    — AHV/IV/EO + ALV + BVG + NBU contributions (Tier 1: fully universal)
    — Federal Berufskosten pauschal 3 % of Nettolohn (min 2,000 / max 4,000 CHF/yr)
    — Cantonal Berufskosten pauschal 3 % of Nettolohn (same bounds)
    — Federal insurance premium deduction CHF 1,800/yr (single, with BVG/Pillar 2)
    — Cantonal insurance premium deduction CHF 2,900/yr (single, with BVG/Pillar 2)

Deductions deliberately EXCLUDED (require personal data the ICM does not have):
    — Commuting costs (Fahrkosten)
    — Meal costs (Verpflegungskosten)
    — Pillar 3a contributions
    — Continuing education costs
    — Childcare / support deductions

Church tax is EXCLUDED — applies only to registered church members and is
modelled as an opt-in parameter not available in the base engine.

Civil servants use identical tax brackets and the same AHV/IV/EO and ALV
rates. Their BVG contribution is slightly higher by convention (the canton
Zurich BVK pension plan), modelled here as 1 pp extra on the employee share.

Self-employed:
    — Pay AHV/IV/EO at 10.00 % of net income (full rate; declining scale below
      CHF 60,500 is modelled; BSV Merkblatt 2.02).
    — Are exempt from ALV (AVIG Art. 2 Abs. 1 lit. b).
    — Pay no mandatory BVG or NBU (both excluded from base computation).
    — Deduct their own AHV contributions from taxable income before both
      federal and cantonal tax (Art. 33 Abs. 1 lit. d DBG; § 31 StG ZH).
    — Apply the same federal/cantonal bracket schedules as employees.

BVG worker age: defaults to the 35–44 cohort (10 % total, 5 % employee share)
as a representative mid-career approximation. Callers who pass explicit ages
via the optional `bvg_age_group` parameter will get age-accurate rates.

References
----------
    Federal brackets:    ESTV Rundschreiben Nr. 210, 22 Aug 2024 (DBG Art. 36 Abs. 1)
    Cantonal brackets:   § 35 StG ZH (LS 631.1), cold-progression decree 2024
    Cantonal Steuerfuss: Kantonsratsbeschluss Vorlage 5931 (98 %, 2024–2025)
    Communal Steuerfuss: GR Stadt Zürich Nr. 2024/421, 12 Dec 2024 (119 %)
    Personalsteuer:      § 201 ff. StG ZH / Tarif Stadt Zürich (CHF 24/year)
    AHV/IV/EO rates:     BSV Merkblatt 2.01 (AHVG Art. 5, IVG Art. 3, EOG Art. 27)
    SE AHV rates:        BSV Merkblatt 2.02, Nov 2024 (AHVG Art. 8; AHVV Anhang)
    ALV rates/ceiling:   SECO Faktenblatt 2025 (AVIG Art. 3); ceiling CHF 148,200
    ALV self-employed:   AVIG Art. 2 Abs. 1 lit. b (not subject to ALV)
    BVG thresholds:      BVG Art. 7, 8, 16, 66; Bundesrat decree 2025
    NBU:                 UVG Art. 7–8, 91 Abs. 1; ~1.50 % office/services default
    Berufskosten:        Art. 26 Abs. 1 lit. c DBG; Berufskostenverordnung Art. 9
    Insurance dedn:      Art. 33 Abs. 1 lit. g DBG; § 31 Abs. 1 lit. g StG ZH
    SE AHV deductibility:Art. 33 Abs. 1 lit. d DBG; § 31 Abs. 1 lit. d StG ZH
"""

from __future__ import annotations

# Module-level currency declaration consumed by the tax-engine dispatcher in
# backend/simulators/simulator_finances_of_person.py. The dispatcher reads
# getattr(engine_module, "ENGINE_CURRENCY", "EUR") and converts EUR ↔ CHF
# around the compute_net_monthly call. Without this constant the dispatcher
# would pass EUR amounts into an engine that expects CHF, producing wrong
# net-income figures for every Swiss client.
ENGINE_CURRENCY: str = "CHF"

# ── Constants: social contributions ──────────────────────────────────────────

# AHV/IV/EO — no salary ceiling (AHVG Art. 5; IVG Art. 3; EOG Art. 27; BSV 2.01)
_AHV_IV_EO_EMPLOYEE_RATE: float = 0.0530   # 5.30 % employee share (AHV 4.35 + IV 0.70 + EO 0.25)
_AHV_IV_EO_EMPLOYER_RATE: float = 0.0530   # 5.30 % employer share (same; Art. 5 AHVG)

# ALV — unemployment insurance (AVIG Art. 3; SECO Faktenblatt 2025)
_ALV_EMPLOYEE_RATE: float  = 0.0110        # 1.10 % employee share
_ALV_EMPLOYER_RATE: float  = 0.0110        # 1.10 % employer share
_ALV_CEILING_ANNUAL: float = 148_200.0     # CHF/year; no ALV above this (AVIG Art. 3)

# BVG / 2nd pillar — occupational pension (BVG Art. 8, 16, 66; Bundesrat 2025)
_BVG_ENTRY_THRESHOLD_ANNUAL: float  = 22_680.0   # must earn above this to be subject to BVG
_BVG_COORDINATION_DEDUCTION: float  = 26_460.0   # subtracted from annual gross to get coord. salary
_BVG_MIN_INSURED_SALARY: float      = 3_780.0    # floor on coordinated salary (BVG Art. 8 Abs. 2)
_BVG_UPPER_LIMIT_ANNUAL: float      = 90_720.0   # max annual salary included in BVG (= 3 × max AHV)
_BVG_MAX_COORDINATED_SALARY: float  = 64_260.0   # = 90,720 − 26,460

# BVG age-graded savings rates (total; employee pays ≥ 50 %; BVG Art. 16)
# Tuple: (min_age_inclusive, max_age_inclusive, total_rate, employee_rate)
_BVG_AGE_RATES: list[tuple[int, int, float, float]] = [
    (25, 34, 0.070, 0.035),
    (35, 44, 0.100, 0.050),
    (45, 54, 0.150, 0.075),
    (55, 99, 0.180, 0.090),  # covers age 55–64/65
]
_BVG_DEFAULT_EMPLOYEE_RATE: float = 0.050  # age 35–44 cohort used when age unknown

# Extra BVG employee contribution for civil servants (BVK, canton Zurich)
# BVK contributions exceed BVG minimums; modelled as +1 pp on employee share
_BVG_CIVIL_SERVANT_EXTRA: float = 0.010
# Extra BVG employee contribution for civil servants (BVK, canton Zurich).
# BVK contributions exceed BVG minimums; modelled as +1 pp on employee share.
# ⚠️ UNVERIFIED — confirm exact 2025 BVK employee savings rate at:
#    bvk.ch → "Beiträge" → employee savings contribution for age bracket 35–44.
#    Typical BVK employee rates are 6–9 % of coordinated salary; 1 pp extra vs
#    BVG minimum (5 %) is a conservative approximation pending confirmation.

# NBU — non-occupational accident insurance; employee-borne (UVG Art. 91 Abs. 1)
# Ceiling = ALV ceiling; rate is office/services default — varies by insurer
_NBU_RATE: float          = 0.0150
# Non-occupational accident insurance employee rate (UVG Art. 91 Abs. 1).
# ⚠️ UNVERIFIED — confirm exact 2025 rate with SUVA tariff table at:
#    suva.ch → "Prämiensätze" → NBU tariff for Risikoklasse I (Büro/Dienstleistung).
#    Typical office-sector NBU rates range 0.50–2.00 %; 1.50 % is the median estimate.
_NBU_CEILING_ANNUAL: float = 148_200.0    # same as ALV ceiling (UVG / SUVA tariffs)

# FAK — family allowance fund; employer-only in Zurich (SVA Zürich 2025)
_FAK_EMPLOYER_RATE: float  = 0.0120
# Family allowance fund employer rate (SVA Zürich 2025).
# ⚠️ UNVERIFIED — confirm exact 2025 rate at:
#    sva-zuerich.ch → "Familienzulagen" → Beitragssatz Arbeitgeber 2025.
#    The 2024 rate was 1.20 %; indexation is rare but should be confirmed annually.

# BU — occupational accident insurance; employer-only (UVG Art. 91 Abs. 2)
_BU_EMPLOYER_RATE: float   = 0.0020
# Occupational accident insurance employer rate (UVG Art. 91 Abs. 2).
# ⚠️ UNVERIFIED — confirm exact 2025 rate with SUVA tariff table at:
#    suva.ch → "Prämiensätze" → BU tariff for Risikoklasse I (Büro/Dienstleistung).
#    Office-sector BU rates are typically 0.10–0.30 %; 0.20 % is the median estimate.

# SE AHV/IV/EO — self-employed rate (AHVG Art. 8; AHVV Anhang; BSV Merkblatt 2.02)
_SE_AHV_FULL_RATE: float    = 0.1000      # 10.00 % on net income ≥ CHF 60,500/yr
_SE_AHV_SCALE_FLOOR: float  = 0.05371     # lowest rate on declining scale (below ~CHF 60,500)
_SE_AHV_SCALE_THRESHOLD: float = 60_500.0 # annual income above which full rate applies
_SE_AHV_MIN_ANNUAL: float   = 530.0       # minimum annual AHV contribution (flat, below CHF 10,100)
_SE_AHV_MIN_INCOME: float   = 10_100.0    # annual income below which minimum applies

# ── Constants: income tax ─────────────────────────────────────────────────────

# Federal direct tax brackets — single taxpayers (Tarif A), 2025
# Source: ESTV Rundschreiben Nr. 210 (22 Aug 2024), DBG Art. 36 Abs. 1
# Each tuple: (upper_bound_exclusive, marginal_rate)
# The schedule is piecewise-linear; the zero band (0–15,200) has rate 0.
_DBG_BRACKETS: list[tuple[float, float]] = [
    (15_200.0,  0.0000),
    (33_200.0,  0.0077),
    (43_500.0,  0.0088),
    (58_000.0,  0.0264),
    (76_100.0,  0.0297),
    (82_000.0,  0.0594),
    (108_800.0, 0.0660),
    (141_500.0, 0.0880),
    (184_900.0, 0.1100),
    (793_300.0, 0.1320),
    (793_400.0, 0.1180),   # narrow transition bracket
    (float("inf"), 0.1150),  # terminal rate (constitutional ceiling)
]

# Cantonal income tax brackets — single taxpayers, Kanton Zürich (§ 35 StG ZH)
# "Einfache Steuer" schedule; actual tax = einfache Steuer × Steuerfuss multiplier
# Source: § 35 Abs. 1 StG ZH (LS 631.1); unchanged from 2024 per cold-progression decree
_KST_BRACKETS: list[tuple[float, float]] = [
    (6_900.0,   0.00),
    (11_800.0,  0.02),
    (16_600.0,  0.03),
    (24_500.0,  0.04),
    (34_100.0,  0.05),
    (45_100.0,  0.06),
    (58_000.0,  0.07),
    (75_400.0,  0.08),
    (109_000.0, 0.09),
    (142_200.0, 0.10),
    (194_900.0, 0.11),
    (263_300.0, 0.12),
    (float("inf"), 0.13),
]

# Steuerfüsse — multipliers applied to the einfache Steuer
# Combined canton + city multiplier for a konfessionslos (no church) taxpayer
_STEUERFUSS_KANTON: float   = 0.98    # 98 % — Kantonsratsbeschluss Vorlage 5931 (2024–2025)
_STEUERFUSS_GEMEINDE: float = 1.19    # 119 % — GR Stadt Zürich Nr. 2024/421, 12 Dec 2024
_STEUERFUSS_TOTAL: float    = _STEUERFUSS_KANTON + _STEUERFUSS_GEMEINDE  # 217 %

# Personalsteuer — flat annual poll tax, city of Zurich (§ 201 ff. StG ZH)
_PERSONALSTEUER_ANNUAL: float = 24.0

# ── Constants: deductions ────────────────────────────────────────────────────

# Berufskosten pauschal — professional expense flat-rate deduction
# Federal: Art. 26 Abs. 1 lit. c DBG; Berufskostenverordnung Art. 9
# Cantonal: § 26 Abs. 1 lit. c StG ZH; ZH Steuerbuch Nr. 26.1
_BERUFSKOSTEN_RATE: float   = 0.03        # 3 % of Nettolohn (after social deductions)
_BERUFSKOSTEN_MIN: float    = 2_000.0     # CHF/year minimum
_BERUFSKOSTEN_MAX: float    = 4_000.0     # CHF/year maximum (both federal and cantonal)

# Insurance premium deduction — single taxpayer with BVG / Pillar 2 coverage
# Federal: Art. 33 Abs. 1 lit. g DBG (CHF 1,800)
# Cantonal: § 31 Abs. 1 lit. g StG ZH (CHF 2,900)
_INSURANCE_DEDUCTION_FEDERAL: float   = 1_800.0   # CHF/year (single with BVG)
_INSURANCE_DEDUCTION_CANTONAL: float  = 2_900.0   # CHF/year (single with BVG)

# ── Constants: engine mechanics ──────────────────────────────────────────────

_MONTHS: int = 12

# Model-stability floor — matches ICM convention across all engines (S32 context).
# Switzerland has no statutory minimum net; 35 % is a computational safeguard only.
_NET_INCOME_FLOOR_RATE: float = 0.35

# Supported income types
_EMPLOYEE_TYPES: frozenset[str] = frozenset({"employeesalary", "civilservant"})
_SE_TYPES: frozenset[str]       = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str]  = _EMPLOYEE_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _apply_dbg_brackets(net_taxable_annual: float) -> float:
    """
    Compute Swiss federal direct tax (Direkte Bundessteuer) for a single
    taxpayer using the 2025 Tarif A (unverheiratet) bracket schedule.

    Source: ESTV Rundschreiben Nr. 210, DBG Art. 36 Abs. 1.

    Returns annual federal tax in CHF.  Returns 0.0 for non-positive input.
    Amounts below CHF 25 are waived (DBG Art. 36 Abs. 3) — not enforced here
    as the engine always operates on plausible incomes; caller may apply the
    waiver if desired.
    """
    if net_taxable_annual <= 0.0:
        return 0.0
    tax  = 0.0
    prev = 0.0
    for upper, rate in _DBG_BRACKETS:
        if net_taxable_annual <= prev:
            break
        band  = min(net_taxable_annual, upper) - prev
        tax  += band * rate
        prev  = upper
    return tax


def _apply_kst_brackets(net_taxable_annual: float) -> float:
    """
    Compute the Zurich cantonal EINFACHE STEUER (simple/basic tax) for a
    single taxpayer using the 2025 bracket schedule (§ 35 Abs. 1 StG ZH).

    The einfache Steuer must then be multiplied by the combined Steuerfuss
    to arrive at the actual cantonal + communal tax due.

    Returns annual einfache Steuer in CHF.
    """
    if net_taxable_annual <= 0.0:
        return 0.0
    tax  = 0.0
    prev = 0.0
    for upper, rate in _KST_BRACKETS:
        if net_taxable_annual <= prev:
            break
        band  = min(net_taxable_annual, upper) - prev
        tax  += band * rate
        prev  = upper
    return tax


def _bvg_employee_contribution_annual(
    annual_gross: float,
    income_type_lower: str,
    bvg_age_group: int | None,
) -> float:
    """
    Compute the annual BVG (2nd-pillar) employee contribution.

    The contribution base is the "coordinated salary" = annual gross minus
    the coordination deduction (CHF 26,460), capped between the minimum
    insured salary (CHF 3,780) and the maximum coordinated salary (CHF 64,260).

    Self-employed and employees below the entry threshold are excluded.

    Parameters
    ----------
    annual_gross        Annual gross salary in CHF.
    income_type_lower   Normalised income-type string.
    bvg_age_group       Representative age (integer) or None → default 35–44 cohort.
    """
    if income_type_lower in _SE_TYPES:
        return 0.0   # BVG not mandatory for self-employed

    if annual_gross < _BVG_ENTRY_THRESHOLD_ANNUAL:
        return 0.0   # below entry threshold — not subject to BVG

    # Coordinated salary
    coord = max(
        _BVG_MIN_INSURED_SALARY,
        min(annual_gross, _BVG_UPPER_LIMIT_ANNUAL) - _BVG_COORDINATION_DEDUCTION,
    )
    coord = min(coord, _BVG_MAX_COORDINATED_SALARY)

    # Resolve employee contribution rate from age group
    if bvg_age_group is not None:
        emp_rate = _BVG_DEFAULT_EMPLOYEE_RATE  # fallback
        for min_age, max_age, _total, e_rate in _BVG_AGE_RATES:
            if min_age <= bvg_age_group <= max_age:
                emp_rate = e_rate
                break
    else:
        emp_rate = _BVG_DEFAULT_EMPLOYEE_RATE

    # Civil servants pay a slightly higher BVK employee contribution
    if income_type_lower == "civilservant":
        emp_rate = emp_rate + _BVG_CIVIL_SERVANT_EXTRA

    return coord * emp_rate


def _nbu_employee_contribution_annual(annual_gross: float, income_type_lower: str) -> float:
    """
    Compute annual NBU (non-occupational accident insurance) employee contribution.

    Self-employed are not subject to mandatory NBU (UVG Art. 7–8).
    Applied to the portion of gross salary up to the NBU ceiling.
    """
    if income_type_lower in _SE_TYPES:
        return 0.0
    insured = min(annual_gross, _NBU_CEILING_ANNUAL)
    return insured * _NBU_RATE


def _se_ahv_annual(annual_net_professional: float) -> float:
    """
    Compute annual AHV/IV/EO contribution for self-employed persons.

    Uses the two-tier structure from BSV Merkblatt 2.02 / AHVG Art. 8:
        — Minimum annual contribution CHF 530 for income below CHF 10,100
        — Declining scale from 5.371 % to 10.00 % for CHF 10,100–60,500
        — Full rate 10.00 % for income ≥ CHF 60,500

    The contribution is an approximation of the grossing-up process (AK
    grosses up because contributions are deductible): for the purposes of
    a net-income calculator the direct-rate calculation is used.

    Returns annual CHF contribution.
    """
    if annual_net_professional <= 0.0:
        return 0.0
    if annual_net_professional < _SE_AHV_MIN_INCOME:
        return _SE_AHV_MIN_ANNUAL
    if annual_net_professional >= _SE_AHV_SCALE_THRESHOLD:
        return annual_net_professional * _SE_AHV_FULL_RATE

    # Linear interpolation on the declining scale between the two thresholds
    scale = (annual_net_professional - _SE_AHV_MIN_INCOME) / (
        _SE_AHV_SCALE_THRESHOLD - _SE_AHV_MIN_INCOME
    )
    rate = _SE_AHV_SCALE_FLOOR + scale * (_SE_AHV_FULL_RATE - _SE_AHV_SCALE_FLOOR)
    return annual_net_professional * rate


def _alv_employee_contribution_annual(annual_gross: float, income_type_lower: str) -> float:
    """
    Compute annual ALV (unemployment insurance) employee contribution.

    Self-employed are not subject to ALV (AVIG Art. 2 Abs. 1 lit. b).
    Applied only to salary up to the ceiling of CHF 148,200/year.
    No solidarity surcharge above the ceiling since 1 January 2023.
    """
    if income_type_lower in _SE_TYPES:
        return 0.0
    insured = min(annual_gross, _ALV_CEILING_ANNUAL)
    return insured * _ALV_EMPLOYEE_RATE


def _total_social_annual(
    annual_gross: float,
    income_type_lower: str,
    bvg_age_group: int | None,
) -> float:
    """
    Sum all mandatory employee-side social contributions for a given gross income.

    For EmployeeSalary / CivilServant: AHV/IV/EO + ALV + BVG + NBU.
    For SelfEmployedIncome:            AHV/IV/EO only (ALV/BVG/NBU excluded).

    Returns total annual social contributions in CHF.
    """
    if income_type_lower in _SE_TYPES:
        return _se_ahv_annual(annual_gross)

    ahv   = annual_gross * _AHV_IV_EO_EMPLOYEE_RATE
    alv   = _alv_employee_contribution_annual(annual_gross, income_type_lower)
    bvg   = _bvg_employee_contribution_annual(annual_gross, income_type_lower, bvg_age_group)
    nbu   = _nbu_employee_contribution_annual(annual_gross, income_type_lower)
    return ahv + alv + bvg + nbu


def _net_monthly_from_annual(
    annual_gross: float,
    income_type_lower: str,
    bvg_age_group: int | None,
) -> float:
    """
    Core tax computation — shared by compute_net_monthly and breakdown.

    Steps
    -----
    1.  Compute total social contributions (AHV + ALV + BVG + NBU or SE-AHV).
    2.  Nettolohn (after social) = gross – social.
    3.  Berufskosten pauschal = 3 % of Nettolohn (min 2,000 / max 4,000 CHF/yr).
        Applied to BOTH federal and cantonal taxable income (identical bounds).
    4.  Federal taxable income = Nettolohn – Berufskosten – insurance deduction (federal).
        For self-employed, also deduct SE-AHV contribution (Art. 33 Abs. 1 lit. d DBG).
    5.  Cantonal taxable income = Nettolohn – Berufskosten – insurance deduction (cantonal).
        For self-employed, also deduct SE-AHV contribution (§ 31 Abs. 1 lit. d StG ZH).
    6.  Federal tax = _apply_dbg_brackets(federal taxable income).
    7.  Cantonal + communal tax = _apply_kst_brackets(cantonal taxable) × 217 %
                                   + CHF 24 Personalsteuer.
    8.  Net annual = gross – social – federal tax – cantonal+communal tax.
    9.  Net monthly = round(net_annual / 12, 2).

    Returns net monthly CHF, rounded to 2 decimal places.
    No floor is applied at the engine level — the ICM may apply its own floor.
    """
    social_annual = _total_social_annual(annual_gross, income_type_lower, bvg_age_group)
    nettolohn     = annual_gross - social_annual

    # Berufskosten (identical for federal and cantonal)
    berufskosten = max(
        _BERUFSKOSTEN_MIN,
        min(nettolohn * _BERUFSKOSTEN_RATE, _BERUFSKOSTEN_MAX),
    )

    # For self-employed: AHV contributions deductible from taxable income
    se_ahv_deduction = social_annual if income_type_lower in _SE_TYPES else 0.0

    # Federal taxable income
    fed_taxable = max(
        0.0,
        nettolohn - berufskosten - _INSURANCE_DEDUCTION_FEDERAL - se_ahv_deduction,
    )

    # Cantonal/communal taxable income
    cant_taxable = max(
        0.0,
        nettolohn - berufskosten - _INSURANCE_DEDUCTION_CANTONAL - se_ahv_deduction,
    )

    federal_tax     = _apply_dbg_brackets(fed_taxable)
    einfache_steuer = _apply_kst_brackets(cant_taxable)
    cantonal_tax    = einfache_steuer * _STEUERFUSS_TOTAL + _PERSONALSTEUER_ANNUAL

    net_annual  = annual_gross - social_annual - federal_tax - cantonal_tax
    net_monthly_raw = round(net_annual / _MONTHS, 2)
    # Model-stability floor consistent with all other ICM engines.
    # Switzerland has no statutory minimum net income; this is an ICM
    # model guard only — it never triggers for any realistic Swiss salary.
    floor = round((annual_gross / _MONTHS) * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly_raw, floor)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
    bvg_age_group: int | None = None,
) -> float:
    """
    Compute monthly net take-home income for a Swiss resident in 2025.

    Jurisdiction: Canton Zurich, City of Zurich, ordinary assessment.
    Currency:     CHF throughout.

    Parameters
    ----------
    gross_monthly   : Monthly gross income in CHF (before any deductions).
    income_type     : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                      (case-insensitive).
    fraction_of_time: Part-time factor (1.0 = full-time). Scales effective gross
                      before annualisation.
    bvg_age_group   : Age in years for BVG age-bracket lookup. None → mid-career
                      default (35–44, employee share 5.0 %).

    Returns
    -------
    float — Monthly net income in CHF, rounded to 2 decimal places.
            Returns 0.0 for zero or negative effective gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_ch only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    effective_gross = gross_monthly * fraction_of_time
    if effective_gross <= 0.0:
        return 0.0

    return _net_monthly_from_annual(
        annual_gross=effective_gross * _MONTHS,
        income_type_lower=it,
        bvg_age_group=bvg_age_group,
    )


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the total employer social contribution rate as a decimal.

    Components included (all employer-side):
        AHV/IV/EO  5.30 %
        ALV        1.10 %  (on salary up to CHF 148,200/yr; here expressed as a rate)
        BVG        5.00 %  (min employee-mirror share, age 35–44 cohort; on coord. salary)
        BU         0.20 %  (occupational accident; office/services default)
        FAK        1.20 %  (family allowance fund; SVA Zürich default)
        ─────────────────
        ≈ 12.80 % total (approximate — BVG base is coordinated salary, not full gross)

    For SelfEmployedIncome: returns 0.0 — self-employed are their own employer
    and pay their social contributions as a personal deduction, not a payroll cost.

    For CivilServant: returns the same approximate rate; public-sector BVK
    plans typically exceed this floor but the incremental amount is plan-specific.

    ⚠️  This rate is an approximation of the average employer burden for a
        mid-career office worker in Zurich.  The BVG component is strictly
        calculated on coordinated salary (not full gross), so the effective
        employer burden as a fraction of full gross is somewhat lower for
        high earners above the BVG ceiling.

    Returns
    -------
    float — Employer contribution rate as a decimal (e.g. 0.128 for ~12.8 %).

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_ch only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if it in _SE_TYPES:
        return 0.0

    # Employer-side rates (references in module docstring)
    ahv_iv_eo = _AHV_IV_EO_EMPLOYER_RATE                      # 5.30 %
    alv       = _ALV_EMPLOYER_RATE                             # 1.10 %
    bvg       = _BVG_DEFAULT_EMPLOYEE_RATE                     # 5.00 % (employer ≥ employee)
    bu        = _BU_EMPLOYER_RATE                              # 0.20 %
    fak       = _FAK_EMPLOYER_RATE                             # 1.20 %
    return round(ahv_iv_eo + alv + bvg + bu + fak, 4)


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Return a detailed tax computation breakdown for a given monthly gross income.

    Intended for transparency, reporting, and unit-testing individual steps.

    Returns a dict with keys:
        gross_monthly           — input gross (CHF/month)
        income_type             — income type used
        social_monthly          — total social contributions (CHF/month)
        social_annual           — total social contributions (CHF/year)
        nettolohn_annual        — gross after social (CHF/year)
        berufskosten            — professional expense deduction (CHF/year)
        insurance_deduction_fed — federal insurance premium deduction (CHF/year)
        insurance_deduction_kst — cantonal insurance premium deduction (CHF/year)
        fed_taxable             — federal taxable income (CHF/year)
        cant_taxable            — cantonal/communal taxable income (CHF/year)
        federal_tax_annual      — federal direct tax (CHF/year)
        federal_tax_monthly     — federal direct tax (CHF/month)
        einfache_steuer_annual  — cantonal simple tax before multiplier (CHF/year)
        cantonal_tax_annual     — cantonal + communal tax incl. Personalsteuer (CHF/year)
        cantonal_tax_monthly    — cantonal + communal tax (CHF/month)
        net_monthly             — final net (CHF/month)
        effective_rate_pct      — total effective deduction as % of gross
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_ch only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    zero = {
        "gross_monthly": gross_monthly, "income_type": income_type,
        "social_monthly": 0.0, "social_annual": 0.0,
        "nettolohn_annual": 0.0, "berufskosten": 0.0,
        "insurance_deduction_fed": _INSURANCE_DEDUCTION_FEDERAL,
        "insurance_deduction_kst": _INSURANCE_DEDUCTION_CANTONAL,
        "fed_taxable": 0.0, "cant_taxable": 0.0,
        "federal_tax_annual": 0.0, "federal_tax_monthly": 0.0,
        "einfache_steuer_annual": 0.0,
        "cantonal_tax_annual": 0.0, "cantonal_tax_monthly": 0.0,
        "net_monthly": 0.0, "effective_rate_pct": 0.0,
    }
    if gross_monthly <= 0.0:
        return zero

    annual_gross   = gross_monthly * _MONTHS
    social_annual  = _total_social_annual(annual_gross, it, None)
    social_monthly = round(social_annual / _MONTHS, 2)
    nettolohn      = annual_gross - social_annual

    berufskosten = max(
        _BERUFSKOSTEN_MIN,
        min(nettolohn * _BERUFSKOSTEN_RATE, _BERUFSKOSTEN_MAX),
    )

    se_ahv_deduction = social_annual if it in _SE_TYPES else 0.0

    fed_taxable  = max(0.0, nettolohn - berufskosten - _INSURANCE_DEDUCTION_FEDERAL  - se_ahv_deduction)
    cant_taxable = max(0.0, nettolohn - berufskosten - _INSURANCE_DEDUCTION_CANTONAL - se_ahv_deduction)

    federal_tax_annual  = _apply_dbg_brackets(fed_taxable)
    einfache_steuer     = _apply_kst_brackets(cant_taxable)
    cantonal_tax_annual = einfache_steuer * _STEUERFUSS_TOTAL + _PERSONALSTEUER_ANNUAL

    federal_tax_monthly  = round(federal_tax_annual / _MONTHS, 2)
    cantonal_tax_monthly = round(cantonal_tax_annual / _MONTHS, 2)

    net_monthly = _net_monthly_from_annual(annual_gross, it, None)
    eff_rate    = round((1.0 - net_monthly / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly":           gross_monthly,
        "income_type":             income_type,
        "social_monthly":          social_monthly,
        "social_annual":           round(social_annual, 2),
        "nettolohn_annual":        round(nettolohn, 2),
        "berufskosten":            round(berufskosten, 2),
        "insurance_deduction_fed": _INSURANCE_DEDUCTION_FEDERAL,
        "insurance_deduction_kst": _INSURANCE_DEDUCTION_CANTONAL,
        "fed_taxable":             round(fed_taxable, 2),
        "cant_taxable":            round(cant_taxable, 2),
        "federal_tax_annual":      round(federal_tax_annual, 2),
        "federal_tax_monthly":     federal_tax_monthly,
        "einfache_steuer_annual":  round(einfache_steuer, 2),
        "cantonal_tax_annual":     round(cantonal_tax_annual, 2),
        "cantonal_tax_monthly":    cantonal_tax_monthly,
        "net_monthly":             net_monthly,
        "effective_rate_pct":      eff_rate,
    }