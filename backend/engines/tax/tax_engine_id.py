"""
tax_engine_id.py — Indonesian Personal Income Tax Engine (tax year 2025)

Computes monthly net take-home from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employee (pegawai swasta)
    CivilServant        — Public-sector employee (PNS / ASN)
    SelfEmployedIncome  — Self-employed individual (orang pribadi usaha)

CURRENCY NOTE — IMPORTANT
-------------------------
The ICM works in EUR-denominated monthly gross amounts, but Indonesian tax law
is entirely IDR-native (every statutory threshold is a round rupiah figure).
This engine therefore:

    1. converts the EUR input to IDR at the boundary (_EUR_TO_IDR),
    2. performs the whole computation in IDR using the statutory constants,
    3. converts the resulting net back to EUR before returning.

`_EUR_TO_IDR` is *not* a tax parameter and is the one figure that genuinely
changes daily.  It MUST be kept current (ideally injected by the ICM rather
than hard-coded).  See the TODO on that constant.

METHOD
------
Monthly PPh 21 in Indonesia is withheld via the TER mechanism (PP 58/2023) for
Jan–Nov and reconciled to the annual Article 17 progressive schedule in
December.  TER changes only the *timing* of withholding, never the annual total
(confirmed by DJP).  For a stable, deterministic monthly take-home figure this
engine uses the **annualized Article 17 method**: annualize the gross, apply the
statutory deductions and the Article 17 brackets, then divide by 12.  The TER
Category-A rate is also exposed (informationally) via breakdown() for callers
that want the Jan–Nov payslip figure.

Sources (all in force for tax year 2025; see inline citations on each constant):
    UU No. 7/2021 (UU HPP) amending UU No. 36/2008 (UU PPh) — Article 17 brackets
    PMK 168/2023                                            — biaya jabatan, TER
    PP 58/2023                                              — TER mechanism
    PMK 101/PMK.010/2016                                    — PTKP
    PP 80/2010 + PMK 262/PMK.03/2010                        — civil-servant DTP
    PP 45/2015, PP 46/2015, PP 44/2015                      — BPJS Ketenagakerjaan
    Perpres 64/2020 (amending Perpres 82/2018)              — BPJS Kesehatan
    SE BPJS Ketenagakerjaan No. B/726/022025 (27 Feb 2025)  — 2025 JP wage ceiling
    PP 20/2013 + Keppres 8/1988                             — TASPEN (civil servants)
    PP 55/2022 + PMK 164/2023                               — MSME 0.5% final tax
    PER-17/PJ/2015                                          — NPPN deemed-net norms

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0)   -> float
    get_employer_social_contribution_rate(income_type)              -> float
    breakdown(gross_monthly, income_type="EmployeeSalary", ...)     -> dict
"""

from __future__ import annotations

# Currency this engine computes in. The simulator reads this and applies
# EUR<->IDR conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "IDR"

import math

# ── Currency boundary ─────────────────────────────────────────────────────────
# TODO: verify / keep current. This is a *spot FX rate*, not a tax parameter, and
# changes every trading day. EUR/IDR traded roughly 17,000–18,500 across 2025.
# 17,500 is a documented placeholder mid-rate. The ICM should ideally inject the
# live rate rather than rely on this constant.
_EUR_TO_IDR: float = 17_500.0

_MONTHS: int = 12


# ── PPh 21 progressive brackets — Article 17(1)(a) UU PPh as amended by ────────
# UU No. 7/2021 (UU HPP), in force since tax year 2022, unchanged for 2025.
# Applied to annual Penghasilan Kena Pajak (PKP) = net income − PTKP.
# (upper_bound_annual_IDR_inclusive, marginal_rate)
_PIT_BRACKETS: list[tuple[float, float]] = [
    (60_000_000.0,    0.05),   # 5%  on PKP 0 .. 60,000,000
    (250_000_000.0,   0.15),   # 15% on PKP 60,000,001 .. 250,000,000
    (500_000_000.0,   0.25),   # 25% on PKP 250,000,001 .. 500,000,000
    (5_000_000_000.0, 0.30),   # 30% on PKP 500,000,001 .. 5,000,000,000
    (float("inf"),    0.35),   # 35% on PKP > 5,000,000,000
]

# Penghasilan Tidak Kena Pajak (non-taxable allowance), annual IDR.
# PMK 101/PMK.010/2016; unchanged through 2025 (confirmed by DJP, Dec 2025).
# DESIGN CHOICE: the ICM supplies no marital/dependent data, so the engine uses
# TK/0 (single, no dependents) as the conservative baseline — exactly analogous
# to the single flat personal allowance used by the Belgian reference engine.
_PTKP_TK0_ANNUAL: float = 54_000_000.0   # TK/0 building block (taxpayer self)

# Biaya jabatan (statutory occupational expense deduction) — PMK 168/2023 Art. 10(2).
# 5% of gross employment income, capped at IDR 6,000,000/yr (IDR 500,000/mo).
_BIAYA_JABATAN_RATE: float = 0.05
_BIAYA_JABATAN_CAP_ANNUAL: float = 6_000_000.0

# PKP is rounded DOWN to the nearest whole thousand rupiah before applying rates
# (long-standing DJP practice / Art. 17 application rules).
_PKP_ROUNDING_IDR: float = 1_000.0


# ── BPJS Ketenagakerjaan (employment social security) — employee side ──────────
# JHT (old age): employee 2% — PP 46/2015 Art. 16. No statutory wage ceiling.
_JHT_EMPLOYEE_RATE: float = 0.02
# JP (pension): employee 1% — PP 45/2015 Art. 28, on a wage capped at the JP ceiling.
_JP_EMPLOYEE_RATE: float = 0.01
# 2025 JP monthly wage ceiling — SE BPJS Ketenagakerjaan No. B/726/022025 (27 Feb 2025),
# effective 1 March 2025, based on 2024 GDP growth 5.03% (BPS BRS 17/02/Th.XXVIII).
# NOTE: this ceiling is re-set every March from BPS GDP data. Jan–Feb 2025 still used
# the Mar-2024 value (IDR 10,042,300); Mar-2025 onward = IDR 10,547,400. The annual
# engine uses the value in force for the bulk of 2025.
_JP_CEILING_MONTHLY: float = 10_547_400.0
# TODO: verify the Jan–Feb 2025 vs Mar–Dec 2025 split if month-level precision is
# required; this engine applies the Mar–Dec value for the whole year.

# ── BPJS Kesehatan (health insurance) — employee side ──────────────────────────
# Total 5% of wage: employee 1%, employer 4% — Perpres 64/2020 (amending Perpres 82/2018).
_KESEHATAN_EMPLOYEE_RATE: float = 0.01
# Monthly salary ceiling (batas atas upah) — Perpres 64/2020 Art. 30.
_KESEHATAN_CEILING_MONTHLY: float = 12_000_000.0


# ── BPJS / payroll — employer side (headline nominal rates) ────────────────────
# JHT employer 3.7% (PP 46/2015 Art. 16) + JP employer 2% (PP 45/2015, JP-capped)
# + JKK 0.24% (lowest risk class, PP 44/2015 Art. 16) + JKM 0.30%
# + BPJS Kesehatan employer 4% (Perpres 64/2020).
_JHT_EMPLOYER_RATE: float = 0.037
_JP_EMPLOYER_RATE: float = 0.02
# JKK is risk-based across 5 classes: 0.24 / 0.54 / 0.89 / 1.27 / 1.74 %.
# 0.24% is the lowest (office / low-risk: banking, insurance, consultancy, trade).
# TODO: verify against the employer's actual risk classification — this is an input,
# not a universal constant.
_JKK_RATE_LOWEST: float = 0.0024
_JKM_EMPLOYER_RATE: float = 0.003
_KESEHATAN_EMPLOYER_RATE: float = 0.04


# ── Civil servant (PNS / ASN) — TASPEN, PP 20/2013 + Keppres 8/1988 ────────────
# IWP = 8% of (gaji pokok + tunjangan keluarga): 4.75% pension + 3.25% THT.
# MODELLING SIMPLIFICATION: the true base excludes tunjangan kinerja (tukin); the
# ICM has only a single gross figure, so 8% is applied to the full gross. This
# slightly OVERSTATES the deduction for officials whose pay is mostly tukin.
# TODO: verify the gaji-pokok-only base if the ICM ever exposes a salary breakdown.
_TASPEN_EMPLOYEE_RATE: float = 0.08
# Civil-servant base-salary PPh 21 is borne by the government (ditanggung pemerintah)
# under PP 80/2010 Art. 2(1) / PMK 262/PMK.03/2010 — so the employee's regular-salary
# income tax is effectively ZERO for take-home purposes. (PPPK contract staff and
# non-regular honoraria are taxed normally — out of scope for this single-figure model.)
_CIVIL_SERVANT_PPH_IS_GOVERNMENT_BORNE: bool = True


# ── Self-employed — PP 55/2022 (MSME final tax) + PMK 164/2023 ─────────────────
# Final PPh = 0.5% of gross monthly turnover, for annual turnover ≤ IDR 4.8 billion.
_MSME_FINAL_RATE: float = 0.005
_MSME_TURNOVER_CEILING_ANNUAL: float = 4_800_000_000.0
# First IDR 500,000,000 of annual turnover is exempt for individuals — UU HPP Art. 7(2a),
# PP 55/2022 Art. 60(2).
_MSME_EXEMPT_TURNOVER_ANNUAL: float = 500_000_000.0
# DESIGN CHOICE: the 0.5% MSME final-tax regime is the engine default for the
# self-employed (it is the regime the large majority of individual MSMEs are on and
# it needs no personal data). It is technically time-limited (7 years per individual,
# from registration); an extension through 2029 was announced 15 Sep 2025 but the
# implementing PP revision was still being drafted in late 2025.
# TODO: verify post-2025 individual eligibility once the PP 55/2022 revision is issued.

# NPPN (Norma Penghitungan Penghasilan Neto) — used only for turnover ABOVE the MSME
# ceiling (deemed net income → Article 17). PER-17/PJ/2015. The norm % varies by KLU
# business type and region (1,435 KLU groups, 3 regional zones); a single universal
# value does not exist.
# TODO: verify the correct KLU/region norm for the taxpayer's activity. 50% is a
# common services norm (e.g. free-profession services in the 10 capital cities) and
# is used here only as a documented fallback for the above-ceiling case.
_NPPN_DEFAULT_NORM: float = 0.50


# ── Supported income types (case-insensitive) ─────────────────────────────────
_TYPE_EMPLOYEE: str = "employeesalary"
_TYPE_CIVIL: str = "civilservant"
_TYPE_SELF: str = "selfemployedincome"
_ALL_SUPPORTED: frozenset[str] = frozenset({_TYPE_EMPLOYEE, _TYPE_CIVIL, _TYPE_SELF})


# ── TER Category A (PP 58/2023 / PMK 168/2023) — TK/0, TK/1, K/0 ───────────────
# Monthly *withholding* rate applied to gross monthly income (Jan–Nov). Exposed
# informationally via breakdown(); the take-home computation uses Article 17.
# (upper_bound_monthly_IDR_inclusive, withholding_rate)
_TER_CATEGORY_A: list[tuple[float, float]] = [
    (5_400_000.0, 0.0000),   (5_650_000.0, 0.0025),   (5_950_000.0, 0.0050),
    (6_300_000.0, 0.0075),   (6_750_000.0, 0.0100),   (7_500_000.0, 0.0125),
    (8_550_000.0, 0.0150),   (9_650_000.0, 0.0175),   (10_050_000.0, 0.0200),
    (10_350_000.0, 0.0225),  (10_700_000.0, 0.0250),  (11_050_000.0, 0.0300),
    (11_600_000.0, 0.0350),  (12_500_000.0, 0.0400),  (13_750_000.0, 0.0500),
    (15_100_000.0, 0.0600),  (16_950_000.0, 0.0700),  (19_750_000.0, 0.0800),
    (24_150_000.0, 0.0900),  (26_450_000.0, 0.1000),  (28_000_000.0, 0.1100),
    (30_050_000.0, 0.1200),  (32_400_000.0, 0.1300),  (35_400_000.0, 0.1400),
    (39_100_000.0, 0.1500),  (43_850_000.0, 0.1600),  (47_800_000.0, 0.1700),
    (51_400_000.0, 0.1800),  (56_300_000.0, 0.1900),  (62_200_000.0, 0.2000),
    (68_600_000.0, 0.2100),  (77_500_000.0, 0.2200),  (89_000_000.0, 0.2300),
    (103_000_000.0, 0.2400), (125_000_000.0, 0.2500), (157_000_000.0, 0.2600),
    (206_000_000.0, 0.2700), (337_000_000.0, 0.2800), (454_000_000.0, 0.2900),
    (550_000_000.0, 0.3000), (695_000_000.0, 0.3100), (910_000_000.0, 0.3200),
    (1_400_000_000.0, 0.3300), (float("inf"), 0.3400),
]


# ── Internal helpers ──────────────────────────────────────────────────────────

def _validate_type(income_type: str) -> str:
    """Normalise and validate the income type; return the canonical lower form."""
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_id only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    return it


def _apply_pit_brackets(pkp_annual: float) -> float:
    """
    Apply the Article 17 (UU HPP) progressive schedule to annual PKP (IDR).

    Returns total annual PPh (IDR). Does not include the 20% no-NPWP surcharge
    or any regional levy.
    """
    if pkp_annual <= 0.0:
        return 0.0

    tax = 0.0
    prev = 0.0
    for upper, rate in _PIT_BRACKETS:
        if pkp_annual <= prev:
            break
        band = min(pkp_annual, upper) - prev
        tax += band * rate
        prev = upper
    return tax


def _round_pkp(taxable_net_annual: float) -> float:
    """Round annual PKP down to the nearest IDR 1,000 (floored at zero)."""
    if taxable_net_annual <= 0.0:
        return 0.0
    return math.floor(taxable_net_annual / _PKP_ROUNDING_IDR) * _PKP_ROUNDING_IDR


def _ter_category_a_rate(gross_monthly_idr: float) -> float:
    """Return the TER Category-A monthly withholding rate for a gross monthly IDR amount."""
    for upper, rate in _TER_CATEGORY_A:
        if gross_monthly_idr <= upper:
            return rate
    return _TER_CATEGORY_A[-1][1]  # pragma: no cover (inf bound guarantees a hit)


def _employee_components_idr(gross_monthly_idr: float) -> dict:
    """
    Compute all IDR-denominated components for a private-sector employee.

    Returns a dict of monthly/annual contribution figures plus the final
    net_monthly_idr (annualized Article 17 method).
    """
    annual_gross = gross_monthly_idr * _MONTHS

    # Employee social contributions (monthly, with statutory ceilings).
    jht_monthly = _JHT_EMPLOYEE_RATE * gross_monthly_idr                       # no ceiling
    jp_monthly  = _JP_EMPLOYEE_RATE * min(gross_monthly_idr, _JP_CEILING_MONTHLY)
    kes_monthly = _KESEHATAN_EMPLOYEE_RATE * min(gross_monthly_idr, _KESEHATAN_CEILING_MONTHLY)

    jht_annual = jht_monthly * _MONTHS
    jp_annual  = jp_monthly * _MONTHS
    kes_annual = kes_monthly * _MONTHS

    # Taxable-net build-up. Biaya jabatan, JHT and JP are pengurang (deductible);
    # BPJS Kesehatan employee contribution is NOT a PPh 21 deduction.
    biaya_jabatan = min(_BIAYA_JABATAN_RATE * annual_gross, _BIAYA_JABATAN_CAP_ANNUAL)
    net_income_annual = annual_gross - biaya_jabatan - jht_annual - jp_annual
    pkp = _round_pkp(net_income_annual - _PTKP_TK0_ANNUAL)
    annual_tax = _apply_pit_brackets(pkp)

    net_annual = annual_gross - annual_tax - jht_annual - jp_annual - kes_annual
    return {
        "annual_gross": annual_gross,
        "jht_monthly": jht_monthly, "jp_monthly": jp_monthly, "kes_monthly": kes_monthly,
        "jht_annual": jht_annual, "jp_annual": jp_annual, "kes_annual": kes_annual,
        "biaya_jabatan": biaya_jabatan,
        "pkp": pkp, "annual_tax": annual_tax,
        "net_monthly_idr": max(0.0, net_annual / _MONTHS),
    }


def _civil_servant_components_idr(gross_monthly_idr: float) -> dict:
    """
    Compute IDR components for a civil servant (PNS/ASN).

    Base-salary PPh 21 is government-borne (DTP) → income tax = 0 for take-home.
    Deductions are TASPEN (8%) + BPJS Kesehatan employee (1%, capped).
    """
    taspen_monthly = _TASPEN_EMPLOYEE_RATE * gross_monthly_idr
    kes_monthly = _KESEHATAN_EMPLOYEE_RATE * min(gross_monthly_idr, _KESEHATAN_CEILING_MONTHLY)
    annual_tax = 0.0 if _CIVIL_SERVANT_PPH_IS_GOVERNMENT_BORNE else None  # DTP
    net_monthly = gross_monthly_idr - taspen_monthly - kes_monthly
    return {
        "taspen_monthly": taspen_monthly, "kes_monthly": kes_monthly,
        "annual_tax": annual_tax, "net_monthly_idr": max(0.0, net_monthly),
    }


def _self_employed_components_idr(gross_monthly_idr: float) -> dict:
    """
    Compute IDR components for a self-employed individual.

    Default: PP 55/2022 MSME final tax — 0.5% of annual turnover above the
    IDR 500,000,000 individual exemption, for turnover ≤ IDR 4.8 billion.
    Above the MSME ceiling: fall back to NPPN deemed-net → Article 17.

    BPJS participation for the self-employed (Bukan Penerima Upah) is VOLUNTARY,
    so no mandatory social contribution is deducted by default.
    """
    annual_turnover = gross_monthly_idr * _MONTHS

    if annual_turnover <= _MSME_TURNOVER_CEILING_ANNUAL:
        taxable_turnover = max(0.0, annual_turnover - _MSME_EXEMPT_TURNOVER_ANNUAL)
        annual_tax = _MSME_FINAL_RATE * taxable_turnover
        regime = "PP55/2022-final-0.5%"
        pkp = None
    else:
        # Above the MSME threshold: NPPN deemed net income → progressive Article 17.
        net_income_annual = _NPPN_DEFAULT_NORM * annual_turnover
        pkp = _round_pkp(net_income_annual - _PTKP_TK0_ANNUAL)
        annual_tax = _apply_pit_brackets(pkp)
        regime = "NPPN+Article17"

    net_monthly = gross_monthly_idr - annual_tax / _MONTHS
    return {
        "regime": regime, "annual_turnover": annual_turnover,
        "annual_tax": annual_tax, "pkp": pkp,
        "net_monthly_idr": max(0.0, net_monthly),
    }


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net take-home income for an Indonesian resident, tax year 2025.

    Parameters
    ----------
    gross_monthly : Monthly gross income in EUR (ICM currency; converted to IDR
                    internally at _EUR_TO_IDR).
    income_type   : 'EmployeeSalary' | 'CivilServant' | 'SelfEmployedIncome'
                    (case-insensitive).
    fraction      : Part-time fraction, 0 < fraction ≤ 1 (1.0 = full-time).
                    Scales the effective gross before computation.

    Returns
    -------
    float — Monthly net income in EUR, rounded to 2 decimals.
            Returns 0.0 for zero or negative effective gross.

    Raises
    ------
    ValueError — If income_type is unsupported.
    """
    it = _validate_type(income_type)

    effective_gross_eur = gross_monthly * fraction
    if effective_gross_eur <= 0.0:
        return 0.0

    gross_monthly_idr = effective_gross_eur * _EUR_TO_IDR

    if it == _TYPE_EMPLOYEE:
        net_idr = _employee_components_idr(gross_monthly_idr)["net_monthly_idr"]
    elif it == _TYPE_CIVIL:
        net_idr = _civil_servant_components_idr(gross_monthly_idr)["net_monthly_idr"]
    else:  # _TYPE_SELF
        net_idr = _self_employed_components_idr(gross_monthly_idr)["net_monthly_idr"]

    return round(net_idr / _EUR_TO_IDR, 2)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer-side social contribution rate as a decimal.

    EmployeeSalary : JHT 3.7% + JP 2% + JKK 0.24% (lowest risk) + JKM 0.30%
                     + BPJS Kesehatan 4%  =  10.24% (headline nominal rate).
                     NOTE: JP and Kesehatan components are subject to wage ceilings,
                     so the *effective* rate on high salaries is lower than 10.24%.
    CivilServant   : Government-as-employer pays BPJS Kesehatan 4%. The TASPEN
                     employer/government share is funded via APBN and is not
                     published as a clean payroll percentage.
                     TODO: verify a precise government TASPEN employer rate.
    SelfEmployedIncome : No employer — returns 0.0.

    Raises
    ------
    ValueError — If income_type is unsupported.
    """
    it = _validate_type(income_type)

    if it == _TYPE_EMPLOYEE:
        return (
            _JHT_EMPLOYER_RATE + _JP_EMPLOYER_RATE + _JKK_RATE_LOWEST
            + _JKM_EMPLOYER_RATE + _KESEHATAN_EMPLOYER_RATE
        )
    if it == _TYPE_CIVIL:
        return _KESEHATAN_EMPLOYER_RATE  # government-borne health; TASPEN share excluded
    return 0.0  # self-employed: no employer


def breakdown(
    gross_monthly: float,
    income_type: str = "EmployeeSalary",
    fraction: float = 1.0,
) -> dict:
    """
    Detailed computation breakdown for transparency, reporting, and unit testing.

    Reports both EUR (ICM-facing) and IDR (statutory) figures, the social
    contribution components with the ceilings applied, and — for employees — the
    informational TER Category-A monthly withholding rate (Jan–Nov payslip view).

    Defaults to EmployeeSalary for backward compatibility with existing callers.
    """
    it = _validate_type(income_type)

    base = {
        "gross_monthly_eur": gross_monthly,
        "income_type": income_type,
        "fx_eur_to_idr": _EUR_TO_IDR,
    }

    effective_gross_eur = gross_monthly * fraction
    if effective_gross_eur <= 0.0:
        base.update({
            "gross_monthly_idr": 0.0, "net_monthly_idr": 0.0,
            "net_monthly_eur": 0.0, "annual_tax_idr": 0.0,
            "effective_rate_pct": 0.0,
        })
        return base

    gross_monthly_idr = effective_gross_eur * _EUR_TO_IDR
    base["gross_monthly_idr"] = round(gross_monthly_idr, 2)

    if it == _TYPE_EMPLOYEE:
        c = _employee_components_idr(gross_monthly_idr)
        base.update({
            "jht_monthly_idr": round(c["jht_monthly"], 2),
            "jp_monthly_idr": round(c["jp_monthly"], 2),
            "kesehatan_monthly_idr": round(c["kes_monthly"], 2),
            "biaya_jabatan_annual_idr": round(c["biaya_jabatan"], 2),
            "pkp_annual_idr": round(c["pkp"], 2),
            "annual_tax_idr": round(c["annual_tax"], 2),
            "monthly_tax_idr": round(c["annual_tax"] / _MONTHS, 2),
            "ter_category_a_rate": _ter_category_a_rate(gross_monthly_idr),
            "jp_ceiling_applied": gross_monthly_idr > _JP_CEILING_MONTHLY,
            "kesehatan_ceiling_applied": gross_monthly_idr > _KESEHATAN_CEILING_MONTHLY,
            "net_monthly_idr": round(c["net_monthly_idr"], 2),
        })
    elif it == _TYPE_CIVIL:
        c = _civil_servant_components_idr(gross_monthly_idr)
        base.update({
            "taspen_monthly_idr": round(c["taspen_monthly"], 2),
            "kesehatan_monthly_idr": round(c["kes_monthly"], 2),
            "annual_tax_idr": 0.0,           # ditanggung pemerintah (DTP)
            "monthly_tax_idr": 0.0,
            "pph_government_borne": True,
            "kesehatan_ceiling_applied": gross_monthly_idr > _KESEHATAN_CEILING_MONTHLY,
            "net_monthly_idr": round(c["net_monthly_idr"], 2),
        })
    else:  # _TYPE_SELF
        c = _self_employed_components_idr(gross_monthly_idr)
        base.update({
            "regime": c["regime"],
            "annual_turnover_idr": round(c["annual_turnover"], 2),
            "annual_tax_idr": round(c["annual_tax"], 2),
            "monthly_tax_idr": round(c["annual_tax"] / _MONTHS, 2),
            "pkp_annual_idr": (None if c["pkp"] is None else round(c["pkp"], 2)),
            "msme_exempt_turnover_idr": _MSME_EXEMPT_TURNOVER_ANNUAL,
            "net_monthly_idr": round(c["net_monthly_idr"], 2),
        })

    net_monthly_eur = round(base["net_monthly_idr"] / _EUR_TO_IDR, 2)
    base["net_monthly_eur"] = net_monthly_eur
    base["effective_rate_pct"] = (
        round((1.0 - net_monthly_eur / effective_gross_eur) * 100, 2)
        if effective_gross_eur > 0 else 0.0
    )
    return base