"""
tax_engine_mx.py — Mexican Personal Income Tax Engine (tax year 2025)

Computes monthly net (take-home) income from gross monthly income for three
income types:

    EmployeeSalary      — Private-sector employees (asalariados, IMSS-insured)
    CivilServant        — Public-sector employees (servidores públicos, ISSSTE-insured)
    SelfEmployedIncome  — Self-employed (personas físicas con actividad
                          empresarial y profesional)

CURRENCY CONVENTION — IMPORTANT
-------------------------------
This engine is **MXN-native**: every constant, threshold, ceiling and the
`gross_monthly` argument are denominated in Mexican pesos (MXN), NOT euros.
This mirrors the Japanese engine (tax_engine_jp, "JPY-native") rather than the
euro-denominated reference engine (tax_engine_be). Callers that work in EUR must
convert before/after calling this module. The ICM registry routes "MX" here and
the value is interpreted as MXN.

All figures reflect tax year 2025 (ejercicio fiscal 2025) parameters in force as
of 1 January 2025. Annual figures from source are converted to monthly by /12.

Reference summary (full citations inline in the constants block)
----------------------------------------------------------------
    ISR monthly tariff:     Ley del ISR Art. 96 via Anexo 8 RMF 2025
                            (DOF 30-Dec-2024) — UNCHANGED from 2024, no
                            inflation indexation applied for 2025.
    Subsidio para el Empleo: fixed MXN 475.00/month for monthly income
                            ≤ MXN 10,171.00 (Decreto DOF 31-Dec-2024).
    IMSS employee:          per-branch on Salario Base de Cotización (SBC),
                            base capped at 25 UMA.
    ISSSTE employee:        per-branch on Sueldo Básico, base capped at 10 UMA.
    Self-employed:          RESICO (Art. 113-E LISR) 1.0%–2.5% on gross
                            collected income; IMSS voluntary → 0 by default.
    UMA 2025:               MXN 113.14/day, MXN 3,439.46/month
                            (INEGI, DOF 10-Jan-2025, effective 1-Feb-2025).

Public API (interface contract — do not deviate)
------------------------------------------------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0)  -> float
    get_employer_social_contribution_rate(income_type)             -> float

Transparency / testing helpers (not part of the registry contract)
-------------------------------------------------------------------
    breakdown(gross_monthly, income_type)                          -> dict
    _apply_isr_monthly(monthly_base)                               -> float  (internal)
"""

from __future__ import annotations

# Currency this engine computes in. The simulator reads this and applies
# EUR<->MXN conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "MXN"

# ── UMA 2025 — master constant for all UMA-linked caps ────────────────────────
# Unidad de Medida y Actualización. INEGI, "Valor de la UMA 2025", published in
# the Diario Oficial de la Federación on 10-Jan-2025; effective 1-Feb-2025
# through 31-Jan-2026 (Ley para Determinar el Valor de la UMA, Arts. 4–5).
# NOTE: January 2025 legally used the 2024 UMA (MXN 108.57/day). This engine
# uses the Feb–Dec value as the single annual value; see module docstring.
_UMA_DAILY: float            = 113.14          # MXN/day  (DOF 10-Jan-2025)
_UMA_MONTHLY: float          = 3_439.46        # MXN/month (= 113.14 × 30.4, INEGI)

# ── ISR — monthly withholding tariff (Tarifa mensual) ─────────────────────────
# Ley del ISR Art. 96. Values from Anexo 8 of the Resolución Miscelánea Fiscal
# 2025, published in the DOF on 30-Dec-2024 (Segunda Sección).
# These brackets were CARRIED OVER UNCHANGED from 2024 — Art. 152 LISR only
# re-indexes when cumulative inflation since the last update (Nov-2022) exceeds
# 10 %, which had not occurred for 2025 (AMCP / SAT confirmation).
# Each tuple: (límite_inferior, cuota_fija, tasa_sobre_excedente).
_ISR_MONTHLY_BRACKETS: list[tuple[float, float, float]] = [
    (0.01,        0.00,       0.0192),   # 1.92 %
    (746.05,      14.32,      0.0640),   # 6.40 %
    (6_332.06,    371.83,     0.1088),   # 10.88 %
    (11_128.02,   893.63,     0.1600),   # 16.00 %
    (12_935.83,   1_182.88,   0.1792),   # 17.92 %
    (15_487.72,   1_640.18,   0.2136),   # 21.36 %
    (31_236.50,   5_004.12,   0.2352),   # 23.52 %
    (49_233.01,   9_236.89,   0.3000),   # 30.00 %
    (93_993.91,   22_665.17,  0.3200),   # 32.00 %
    (125_325.21,  32_691.18,  0.3400),   # 34.00 %
    (375_975.62,  117_912.32, 0.3500),   # 35.00 %
]

# ── Subsidio para el Empleo (employment subsidy) 2025 ─────────────────────────
# "Decreto por el que se modifica el diverso que otorga el subsidio para el
# empleo", DOF 31-Dec-2024 (in force 1-Jan-2025). Fixed monthly amount =
# 13.8 % of monthly UMA, stated in the decree as MXN 475.00, for workers whose
# monthly income does not exceed MXN 10,171.00. Above that cap the subsidy is 0.
# Applied against ISR causado, floored at 0, and is NON-REFUNDABLE.
# NOTE: 13.8 % × 3,439.46 = 474.65; the decree's stated figure (475.00) is used.
_SUBSIDIO_MONTHLY: float     = 475.00          # MXN/month  (Decreto DOF 31-Dec-2024)
_SUBSIDIO_INCOME_CAP: float  = 10_171.00       # MXN/month  (Decreto DOF 31-Dec-2024)

# ── IMSS employee-side contributions (EmployeeSalary) ─────────────────────────
# Base = Salario Base de Cotización (SBC), capped at 25 UMA (LSS Art. 28, read
# as UMA per the 2016 constitutional reform). Rates verified against the Ley del
# Seguro Social text (diputados.gob.mx). All apply to the full SBC except the
# "especie adicional", which applies only to the portion of SBC above 3 UMA.
_IMSS_SBC_CEILING_UMA: float        = 25.0     # LSS Art. 28
_IMSS_EE_GMP: float                 = 0.00375  # Gastos médicos pensionados — LSS Art. 25 ¶2
_IMSS_EE_DINERO: float              = 0.0025   # Prest. en dinero (enf./mat.) — LSS Art. 107-II
_IMSS_EE_INVALIDEZ_VIDA: float      = 0.00625  # Invalidez y Vida — LSS Art. 147
_IMSS_EE_CEAV: float                = 0.01125  # Cesantía y Vejez (empleado) — LSS Art. 168-II-b
_IMSS_EE_ESPECIE_ADICIONAL: float   = 0.0040   # Especie adicional — LSS Art. 106-II,
#   final rate since 1-Jan-2008 per Décimo Noveno Transitorio (statute body says
#   2 %; the operative transitional rate is 0.40 %). Applies to SBC above 3 UMA.
_IMSS_ESPECIE_THRESHOLD_UMA: float  = 3.0      # LSS Art. 106-II

# ── ISSSTE employee-side contributions (CivilServant) ─────────────────────────
# Base = Sueldo Básico de Cotización, capped at 10 UMA (Ley del ISSSTE Art. 17).
# Employee (trabajador) rates per Ley del ISSSTE Arts. 42-I and 102.
# TODO: verify — the 10-UMA Sueldo-Básico cap (LISSSTE Art. 17) and the
#   servicios-sociales (0.50 %) and invalidez-y-vida (0.625 %) employee splits
#   should be re-confirmed against the current LISSSTE text and any state-level
#   ISSSTE variations before production deployment. Health (2.75 %, Art. 42-I)
#   and RCV cesantía-y-vejez (6.125 %, Art. 102) are confirmed.
_ISSSTE_SBC_CEILING_UMA: float      = 10.0     # LISSSTE Art. 17
_ISSSTE_EE_SALUD: float             = 0.0275   # Seguro de salud — LISSSTE Art. 42-I
_ISSSTE_EE_RCV_CV: float            = 0.06125  # RCV cesantía y vejez — LISSSTE Art. 102
_ISSSTE_EE_INVALIDEZ_VIDA: float    = 0.00625  # Invalidez y vida — LISSSTE  # TODO: verify
_ISSSTE_EE_SERVICIOS: float         = 0.0050   # Servicios sociales y culturales  # TODO: verify

# ── Self-employed — RESICO (Régimen Simplificado de Confianza) ────────────────
# Ley del ISR Art. 113-E (monthly) / 113-F (annual). Flat progressive rate on
# gross collected income (no deductions). Annual income cap MXN 3,500,000;
# monthly cap = 3,500,000 / 12 = 291,666.67. Each tuple: (monthly_upper, rate).
# Above the cap the taxpayer is RESICO-ineligible → general regime fallback.
_RESICO_ANNUAL_CAP: float    = 3_500_000.0     # LISR Art. 113-E
_RESICO_MONTHLY_BRACKETS: list[tuple[float, float]] = [
    (25_000.00,   0.0100),   # 1.00 %  — LISR Art. 113-E
    (50_000.00,   0.0110),   # 1.10 %
    (83_333.33,   0.0150),   # 1.50 %
    (208_333.33,  0.0200),   # 2.00 %
    (291_666.67,  0.0250),   # 2.50 %  (= 3,500,000 / 12)
]
# Self-employed IMSS is VOLUNTARY (Incorporación Voluntaria / Modalidad 40),
# not mandatory, so the engine defaults the self-employed social contribution to
# zero. (IMSS Consejo Técnico acuerdo, DOF 28-May-2024.)
_SE_SOCIAL_RATE: float       = 0.0             # Voluntary → 0 by default

# ── Employer-side total contribution rates (get_employer_social_contribution_rate)
# These are REPRESENTATIVE single-figure approximations. The true employer rate
# is salary-dependent (the fixed 20.40 %-of-UMA Enf./Mat. cuota and the
# salary-banded CEAV rate both vary with SBC) and employer-specific (the Riesgos
# de Trabajo prima ranges 0.50 %–15 % by claims history, LSS Art. 73).
# EmployeeSalary (IMSS): sum of Enf./Mat. (especie cuota fija + adicional +
#   dinero + GMP), Invalidez y Vida (1.75 %), Guarderías (1.00 %), Retiro
#   (2.00 %), CEAV employer top band (6.422 % for >4 UMA, 2025 transition table,
#   DOF 16-Dec-2020), INFONAVIT (5.00 %, Ley INFONAVIT Art. 29), and a
#   conservative RT prima. Commonly cited all-in ≈ 30–35 % of SBC.
# TODO: verify — replace this single figure with a salary-aware computation if
#   the ICM later needs per-salary employer cost; CEAV band and RT prima are the
#   variable terms. Default assumes salary > 4 UMA and minimum RT prima (0.5 %).
_EMPLOYER_RATE_EMPLOYEE: float   = 0.33        # Representative IMSS employer rate (>4 UMA)
# CivilServant (ISSSTE): dependencia-side ≈ salud 7.375 % + RCV retiro 2.00 % +
#   cesantía/vejez 3.175 % + RT 0.75 % + invalidez/vida 0.625 % + servicios
#   0.50 % + FOVISSSTE 5.00 % ≈ 19.4–22 % of Sueldo Básico (LISSSTE Arts. 42, 102).
# TODO: verify — dependencia splits drawn from LISSSTE + CONSAR compilations;
#   re-confirm against current LISSSTE text and state ISSSTE variants.
_EMPLOYER_RATE_CIVIL_SERVANT: float = 0.22     # Representative ISSSTE employer rate
# SelfEmployedIncome: no employer exists.
_EMPLOYER_RATE_SELF_EMPLOYED: float = 0.0

_MONTHS: int = 12

# ── Supported income types (case-insensitive matching) ────────────────────────
_EMPLOYEE_TYPE: str      = "employeesalary"
_CIVIL_SERVANT_TYPE: str = "civilservant"
_SELF_EMPLOYED_TYPE: str = "selfemployedincome"
_ALL_SUPPORTED: frozenset[str] = frozenset({
    _EMPLOYEE_TYPE, _CIVIL_SERVANT_TYPE, _SELF_EMPLOYED_TYPE,
})


# ── Internal helpers ──────────────────────────────────────────────────────────

def _normalise(income_type: str) -> str:
    """Lower-case, strip whitespace, drop internal spaces (case-insensitive match)."""
    return income_type.strip().lower().replace(" ", "")


def _apply_isr_monthly(monthly_base: float) -> float:
    """
    Apply the 2025 monthly ISR tariff (Ley del ISR Art. 96, Anexo 8 RMF 2025).

    Returns ISR causado (before the employment subsidy) in MXN for the month.
    Does NOT subtract the Subsidio para el Empleo — see _subsidio_para_el_empleo.
    """
    if monthly_base <= 0.0:
        return 0.0

    # Select the bracket whose lower limit is the greatest not exceeding the base.
    lower, fixed, rate = _ISR_MONTHLY_BRACKETS[0]
    for b_lower, b_fixed, b_rate in _ISR_MONTHLY_BRACKETS:
        if monthly_base >= b_lower:
            lower, fixed, rate = b_lower, b_fixed, b_rate
        else:
            break
    return fixed + (monthly_base - lower) * rate


def _subsidio_para_el_empleo(monthly_income: float) -> float:
    """
    Monthly Subsidio para el Empleo (Decreto DOF 31-Dec-2024).

    Fixed MXN 475.00 for monthly income ≤ MXN 10,171.00; otherwise 0.
    """
    return _SUBSIDIO_MONTHLY if monthly_income <= _SUBSIDIO_INCOME_CAP else 0.0


def _imss_employee_monthly(gross_monthly: float) -> float:
    """
    Monthly IMSS employee-side contributions on the SBC (capped at 25 UMA).

    The monthly gross is treated as the Salario Base de Cotización. The "especie
    adicional" (0.40 %) applies only to the SBC portion above 3 UMA.
    """
    sbc = min(gross_monthly, _IMSS_SBC_CEILING_UMA * _UMA_MONTHLY)
    if sbc <= 0.0:
        return 0.0

    flat_rate = (
        _IMSS_EE_GMP
        + _IMSS_EE_DINERO
        + _IMSS_EE_INVALIDEZ_VIDA
        + _IMSS_EE_CEAV
    )
    contrib = sbc * flat_rate

    especie_floor = _IMSS_ESPECIE_THRESHOLD_UMA * _UMA_MONTHLY
    if sbc > especie_floor:
        contrib += (sbc - especie_floor) * _IMSS_EE_ESPECIE_ADICIONAL
    return contrib


def _issste_employee_monthly(gross_monthly: float) -> float:
    """
    Monthly ISSSTE employee-side contributions on the Sueldo Básico (capped at
    10 UMA, LISSSTE Art. 17).
    """
    base = min(gross_monthly, _ISSSTE_SBC_CEILING_UMA * _UMA_MONTHLY)
    if base <= 0.0:
        return 0.0
    rate = (
        _ISSSTE_EE_SALUD
        + _ISSSTE_EE_RCV_CV
        + _ISSSTE_EE_INVALIDEZ_VIDA
        + _ISSSTE_EE_SERVICIOS
    )
    return base * rate


def _resico_isr_monthly(gross_monthly: float) -> float:
    """
    Monthly RESICO ISR (Ley del ISR Art. 113-E): flat progressive rate on gross
    collected income. Above the monthly RESICO cap the taxpayer is ineligible,
    and the general regime (Art. 96 tariff on gross, as a conservative proxy for
    net profit absent deduction data) is applied instead.
    """
    if gross_monthly <= 0.0:
        return 0.0

    monthly_cap = _RESICO_ANNUAL_CAP / _MONTHS
    if gross_monthly > monthly_cap:
        # RESICO-ineligible → general regime fallback.
        # TODO: verify — the ICM has no authorised-deduction data, so the Art. 96
        #   tariff is applied to gross as a conservative upper-bound proxy for the
        #   tax on net professional profit. Replace with a net-profit input when
        #   the model supports business expenses.
        return _apply_isr_monthly(gross_monthly)

    rate = _RESICO_MONTHLY_BRACKETS[-1][1]
    for upper, b_rate in _RESICO_MONTHLY_BRACKETS:
        if gross_monthly <= upper:
            rate = b_rate
            break
    return gross_monthly * rate


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net (take-home) income for a Mexican resident, tax year 2025.

    Parameters
    ----------
    gross_monthly : Monthly gross income in MXN (before any deductions).
    income_type   : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                    (case-insensitive).
    fraction      : Part-time factor in (0, 1]. Scales the effective gross before
                    the tax computation. Defaults to 1.0 (full-time).

    Returns
    -------
    float — Monthly net income in MXN, rounded to 2 decimals. Returns 0.0 for
            zero or negative effective gross.

    Raises
    ------
    ValueError — If income_type is unsupported, or fraction is outside (0, 1].
    """
    it = _normalise(income_type)
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_mx only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    if not (0.0 < fraction <= 1.0):
        raise ValueError(f"fraction must be in (0, 1] — got {fraction}.")

    gross = gross_monthly * fraction
    if gross <= 0.0:
        return 0.0

    if it == _SELF_EMPLOYED_TYPE:
        # RESICO: ISR on gross collected income; social security voluntary (0).
        isr = _resico_isr_monthly(gross)
        social = gross * _SE_SOCIAL_RATE
        net = gross - isr - social
        return round(net, 2)

    # Employee / civil servant: ISR (Art. 96) less employment subsidy, plus the
    # corresponding mandatory social-security branch (IMSS or ISSSTE).
    isr_causado = _apply_isr_monthly(gross)
    isr_payable = max(0.0, isr_causado - _subsidio_para_el_empleo(gross))

    if it == _EMPLOYEE_TYPE:
        social = _imss_employee_monthly(gross)
    else:  # _CIVIL_SERVANT_TYPE
        social = _issste_employee_monthly(gross)

    net = gross - isr_payable - social
    return round(net, 2)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer-side social contribution rate (decimal) for the income type.

    EmployeeSalary      → representative IMSS employer rate (≈ 0.33 of SBC).
    CivilServant        → representative ISSSTE dependencia rate (≈ 0.22).
    SelfEmployedIncome  → 0.0 (no employer).

    These are representative single figures; the true employer rate is salary-
    dependent (CEAV band, fixed Enf./Mat. cuota) and employer-specific (Riesgos
    de Trabajo prima, 0.50 %–15 %). See the constants block for the component
    breakdown and the assumptions encoded.

    Raises
    ------
    ValueError — If income_type is unsupported.
    """
    it = _normalise(income_type)
    if it == _EMPLOYEE_TYPE:
        return _EMPLOYER_RATE_EMPLOYEE
    if it == _CIVIL_SERVANT_TYPE:
        return _EMPLOYER_RATE_CIVIL_SERVANT
    if it == _SELF_EMPLOYED_TYPE:
        return _EMPLOYER_RATE_SELF_EMPLOYED
    raise ValueError(
        f"tax_engine_mx only handles EmployeeSalary, CivilServant, and "
        f"SelfEmployedIncome — got '{income_type}'."
    )


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Return a detailed computation breakdown for transparency and unit testing.

    Not part of the registry interface contract. Keys:
        gross_monthly, income_type, isr_causado, subsidio, isr_payable,
        social_monthly, social_base, net_monthly, effective_rate_pct.
    """
    it = _normalise(income_type)
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_mx only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "isr_causado": 0.0, "subsidio": 0.0, "isr_payable": 0.0,
            "social_monthly": 0.0, "social_base": 0.0,
            "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    if it == _SELF_EMPLOYED_TYPE:
        isr_causado = _resico_isr_monthly(gross_monthly)
        subsidio    = 0.0
        isr_payable = isr_causado
        social      = gross_monthly * _SE_SOCIAL_RATE
        social_base = gross_monthly
    else:
        isr_causado = _apply_isr_monthly(gross_monthly)
        subsidio    = _subsidio_para_el_empleo(gross_monthly)
        isr_payable = max(0.0, isr_causado - subsidio)
        if it == _EMPLOYEE_TYPE:
            social      = _imss_employee_monthly(gross_monthly)
            social_base = min(gross_monthly, _IMSS_SBC_CEILING_UMA * _UMA_MONTHLY)
        else:
            social      = _issste_employee_monthly(gross_monthly)
            social_base = min(gross_monthly, _ISSSTE_SBC_CEILING_UMA * _UMA_MONTHLY)

    net = round(gross_monthly - isr_payable - social, 2)
    eff = round((1.0 - net / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly":      gross_monthly,
        "income_type":        income_type,
        "isr_causado":        round(isr_causado, 2),
        "subsidio":           round(subsidio, 2),
        "isr_payable":        round(isr_payable, 2),
        "social_monthly":     round(social, 2),
        "social_base":        round(social_base, 2),
        "net_monthly":        net,
        "effective_rate_pct": eff,
    }