"""
tax_engine_br.py — Brazilian Personal Income Tax Engine (tax year 2025)

Computes monthly net (take-home) income from gross monthly income for three
income types, following the same interface contract as tax_engine_be.py:

    EmployeeSalary      — Private-sector CLT employee (INSS + IRRF)
    CivilServant        — Federal statutory civil servant / servidor público
                          federal estatutário (RPPS da União + IRRF)
    SelfEmployedIncome  — Self-employed contribuinte individual / autônomo
                          (INSS art. 21 + carnê-leão IRRF)

CURRENCY
--------
This engine is **BRL-native** (Brazilian reais per month). It performs NO
foreign-exchange conversion. This mirrors the JPY-native engine already in the
registry (tax_engine_jp). Callers in the ICM that work in EUR must convert to
BRL *before* calling this engine; do not bake a volatile FX rate into a tax
engine. (See registry note for Japan.)

SCOPE / DESIGN DECISIONS (made explicitly, documented for auditors)
-------------------------------------------------------------------
1. IRPF dual-table year. 2025 carried TWO monthly IRPF tables:
       Jan–Apr 2025 : isenção up to R$ 2.259,20 (Lei nº 14.848/2024)
       May–Dec 2025 : isenção up to R$ 2.428,80 (MP nº 1.294/2025,
                      converted into Lei nº 15.191, de 11/08/2025)
   The ICM interface passes no competência (pay-period) date, so this engine
   uses the **May–Dec 2025 table** as the canonical 2025 schedule: it was in
   force for 8 of 12 months, was made permanent by Lei 15.191/2025, and is the
   version carried forward. The Jan–Apr table is retained below as constants and
   can be activated via _ACTIVE_IRPF_TABLE for period-accurate back-calculation.

2. The R$ 5.000 monthly exemption (Lei nº 15.270, de 26/11/2025) takes effect
   1 January 2026 and is **deliberately NOT applied** to tax year 2025.

3. "SelfEmployedIncome" models the general contribuinte individual at the
   standard 20% rate on the contribution base (floored at one minimum wage,
   capped at the INSS teto). MEI (5% of min wage) and Simples Nacional are
   distinct opt-in regimes and are intentionally out of scope (documented in
   _SE_REGIME_NOTE).

4. Only automatic / universal deductions are applied: employee social
   contributions (deductible from the IR base) and the desconto simplificado
   (standard simplified deduction). The ICM holds no personal data, so per-
   dependent deductions, livro-caixa expenses, alimony, and medical/education
   deductions are NOT applied. Dependent count defaults to 0.

5. No "net income floor" is used (the Belgian engine's 35% floor was a local
   rounding artefact and has no Brazilian legal basis). Net is clamped to ≥ 0
   only to avoid a negative take-home in the degenerate case where a self-
   employed person earning below one minimum wage still owes the minimum
   contribution.

Reference: Receita Federal do Brasil (gov.br/receitafederal, "Tributação de
2025"); INSS / Previdência (gov.br/previdencia); Planalto (planalto.gov.br).

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction=1.0)   -> float
    get_employer_social_contribution_rate(income_type)              -> float
    breakdown(gross_monthly, income_type="EmployeeSalary")          -> dict
    civil_servant_employer_contribution_monthly(gross_monthly)      -> float  (aux)
"""

from __future__ import annotations

# Currency this engine computes in. The simulator reads this and applies
# EUR<->BRL conversion around compute_net_monthly (see Utils.convert_currency_amount).
ENGINE_CURRENCY: str = "BRL"

import math

# ── Indexation anchors ────────────────────────────────────────────────────────
_MIN_WAGE_MONTHLY: float = 1_518.00   # Salário mínimo 2025 — Decreto nº 12.342, de 30/12/2024 (DOU 31/12/2024)
_MONTHS: int             = 12         # Annual ↔ monthly conversion factor

# ── INSS employee contribution (CLT) — progressive, slice-by-slice ────────────
# Source: Portaria Interministerial MPS/MF nº 6, de 10/01/2025 (DOU 13/01/2025),
#         Anexo II; framework EC 103/2019 + Lei nº 8.212/1991, art. 20.
# Each tuple = (upper bound of band in R$/month, marginal rate on the slice).
_INSS_EMPLOYEE_BANDS: list[tuple[float, float]] = [
    (1_518.00, 0.075),   # 1st band: up to 1 minimum wage
    (2_793.88, 0.090),   # 2nd band
    (4_190.83, 0.120),   # 3rd band
    (8_157.41, 0.140),   # 4th band, up to the teto
]
_INSS_CEILING_MONTHLY: float = 8_157.41   # Teto do INSS 2025 — Portaria MPS/MF nº 6/2025, art. 2º
_INSS_MAX_CONTRIB_MONTHLY: float = 951.62  # Max employee contribution at the teto (progressive sum)

# ── RPPS — federal statutory civil servants (servidores federais) ─────────────
# Source: EC 103/2019, art. 11; Lei nº 10.887/2004; Portaria Interministerial
#         MPS/MF nº 6/2025, Anexo III. Progressive over 8 bands on FULL salary
#         (no teto for non-Funpresp servants). (upper bound R$/month, rate).
# NOTE: Anexo III publishes bands+rates but not a deduction column; rates below
#       are applied slice-by-slice, which is exact and table-independent.
_RPPS_BANDS: list[tuple[float, float]] = [
    (1_518.00,           0.075),   # = min wage
    (2_793.88,           0.090),
    (4_190.83,           0.120),
    (8_157.41,           0.140),   # = INSS teto
    (13_969.49,          0.145),
    (27_938.95,          0.165),
    (54_480.97,          0.190),
    (float("inf"),       0.220),
]
# União employer/government RPPS contribution = 2× the active servant's own
# contribution. Source: Lei nº 10.887/2004, art. 8º (redação pós-EC 103/2019):
# "A contribuição da União... será o dobro da contribuição do servidor ativo."
_RPPS_EMPLOYER_MULTIPLIER: float = 2.0

# ── Self-employed (contribuinte individual / autônomo) — Lei nº 8.212/1991, art. 21 ──
_SE_INSS_RATE_STANDARD: float = 0.20   # Plano normal: 20% of the contribution base
# Contribution base floored at 1 minimum wage, capped at the INSS teto.
# (11% "plano simplificado" on 1 min wage exists but excludes time-based
#  retirement; the standard 20% plan is modelled as the general case.)
_SE_REGIME_NOTE: str = (
    "Out of scope: MEI pays 5% of the minimum wage (R$ 75,90/mo in 2025, "
    "Lei Complementar nº 123/2006); Simples Nacional bundles taxes in the DAS. "
    "This engine models the general contribuinte individual at 20% (art. 21)."
)

# ── Employer social contributions (private sector) — Lei nº 8.212/1991, art. 22 ──
_EMPLOYER_CPP_RATE: float        = 0.200   # Contribuição patronal (INSS patronal), art. 22, I
_EMPLOYER_RAT_RATE: float        = 0.020   # RAT/SAT (GIIL-RAT), art. 22, II — typical medium-risk grade
                                           # TODO: verify — RAT is 1%/2%/3% by CNAE risk grade and is
                                           # multiplied by the firm-specific FAP (0,5–2,0). 2% × FAP 1,0
                                           # is used as a representative default; set per employer.
_EMPLOYER_FAP: float             = 1.000   # Fator Acidentário de Prevenção (neutral default)
_EMPLOYER_TERCEIROS_RATE: float  = 0.058   # Terceiros / Sistema S (SESI/SENAI/SESC/SENAC/SEBRAE/INCRA/
                                           # salário-educação) — common 5,8%; varies by FPAS code.
_FGTS_RATE: float                = 0.080   # FGTS deposit (Lei nº 8.036/1990) — an employer deposit, NOT
                                           # a social contribution; exposed for reference, excluded from
                                           # get_employer_social_contribution_rate().

# ── IRPF / IRRF monthly progressive tables (tabela progressiva mensal) ────────
# Method: official "parcela a deduzir" form — tax = base*rate − deduction.
# (upper bound of base in R$/month, marginal rate, parcela a deduzir R$/month).
# Source: Receita Federal, "Tributação de 2025".

# May–Dec 2025 — MP nº 1.294/2025, convertida na Lei nº 15.191, de 11/08/2025.
_IRPF_TABLE_MAY_DEC_2025: list[tuple[float, float, float]] = [
    (2_428.80,      0.000,   0.00),    # isento
    (2_826.65,      0.075, 182.16),
    (3_751.05,      0.150, 394.16),
    (4_664.68,      0.225, 675.49),
    (float("inf"),  0.275, 908.73),
]
_IRPF_SIMPLIFIED_DEDUCTION_MAY_DEC: float = 607.20   # Desconto simplificado mensal (25% × 2.428,80)

# Jan–Apr 2025 — Lei nº 14.848, de 01/05/2024 (retained for period-accurate use).
_IRPF_TABLE_JAN_APR_2025: list[tuple[float, float, float]] = [
    (2_259.20,      0.000,   0.00),
    (2_826.65,      0.075, 169.44),
    (3_751.05,      0.150, 381.44),
    (4_664.68,      0.225, 662.77),
    (float("inf"),  0.275, 896.00),
]
_IRPF_SIMPLIFIED_DEDUCTION_JAN_APR: float = 564.80

# Canonical 2025 table used by this engine (see design decision #1).
_ACTIVE_IRPF_TABLE: list[tuple[float, float, float]] = _IRPF_TABLE_MAY_DEC_2025
_ACTIVE_SIMPLIFIED_DEDUCTION: float = _IRPF_SIMPLIFIED_DEDUCTION_MAY_DEC

_DEPENDENT_DEDUCTION_MONTHLY: float = 189.59   # Dedução mensal por dependente — Lei nº 9.250/1995
                                               # (not applied: ICM has no dependent data; default 0)

# ── Income-type sets (case-insensitive matching) ──────────────────────────────
_EMPLOYEE_TYPE: str     = "employeesalary"
_CIVIL_TYPE: str        = "civilservant"
_SE_TYPE: str           = "selfemployedincome"
_ALL_SUPPORTED: frozenset[str] = frozenset({_EMPLOYEE_TYPE, _CIVIL_TYPE, _SE_TYPE})


# ── Internal helpers ──────────────────────────────────────────────────────────

def _normalise_type(income_type: str) -> str:
    """Lower-case, strip spaces; raise ValueError if unsupported."""
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_br only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )
    return it


def _progressive_contribution(base: float, bands: list[tuple[float, float]]) -> float:
    """
    Apply a progressive (slice-by-slice) contribution schedule to `base`.

    Each band's rate applies only to the portion of `base` within that band.
    Returns the total contribution (R$/month).
    """
    if base <= 0.0:
        return 0.0
    contribution = 0.0
    prev = 0.0
    for upper, rate in bands:
        if base <= prev:
            break
        slice_amount = min(base, upper) - prev
        contribution += slice_amount * rate
        prev = upper
    return contribution


def _inss_employee_monthly(gross_monthly: float) -> float:
    """INSS employee contribution (CLT), progressive, capped at the teto."""
    base = min(gross_monthly, _INSS_CEILING_MONTHLY)
    contribution = round(_progressive_contribution(base, _INSS_EMPLOYEE_BANDS), 2)
    # Clamp to the officially published maximum (Portaria MPS/MF nº 6/2025):
    # slice-by-slice summation yields 951.63; the legal published cap is 951.62
    # (per-band rounding). The published figure governs.
    return min(contribution, _INSS_MAX_CONTRIB_MONTHLY)


def _rpps_monthly(gross_monthly: float) -> float:
    """RPPS contribution for a federal statutory servant — progressive, full salary."""
    return round(_progressive_contribution(gross_monthly, _RPPS_BANDS), 2)


def _se_inss_monthly(gross_monthly: float) -> float:
    """
    Self-employed (contribuinte individual) INSS at 20% of the contribution base.
    Base is floored at one minimum wage and capped at the INSS teto
    (Lei nº 8.212/1991, art. 21 + art. 28, §5º).
    """
    base = min(max(gross_monthly, _MIN_WAGE_MONTHLY), _INSS_CEILING_MONTHLY)
    return round(base * _SE_INSS_RATE_STANDARD, 2)


def _irpf_monthly(taxable_base: float) -> float:
    """
    Monthly IRRF via the official parcela-a-deduzir method on the active 2025 table.
    tax = taxable_base * rate − parcela_a_deduzir, for the band containing the base.
    """
    if taxable_base <= 0.0:
        return 0.0
    for upper, rate, deduction in _ACTIVE_IRPF_TABLE:
        if taxable_base <= upper:
            return round(max(0.0, taxable_base * rate - deduction), 2)
    return 0.0  # unreachable: last band upper is +inf


def _irpf_with_best_deduction(gross_monthly: float, social_contribution: float) -> float:
    """
    Compute monthly IRRF choosing the more favourable of:
      (a) legal/itemised base  = gross − social contribution − dependents(=0)
      (b) simplified base       = gross − desconto simplificado
    The desconto simplificado is min(25% of gross, monthly cap).
    Returns the lower of the two resulting taxes (taxpayer's right to elect).
    """
    base_legal = max(0.0, gross_monthly - social_contribution)
    simplified = min(0.25 * gross_monthly, _ACTIVE_SIMPLIFIED_DEDUCTION)
    base_simplified = max(0.0, gross_monthly - simplified)
    return min(_irpf_monthly(base_legal), _irpf_monthly(base_simplified))


def _social_contribution_monthly(gross_monthly: float, income_type_lower: str) -> float:
    """Dispatch to the correct social-contribution schedule for the income type."""
    if income_type_lower == _EMPLOYEE_TYPE:
        return _inss_employee_monthly(gross_monthly)
    if income_type_lower == _CIVIL_TYPE:
        return _rpps_monthly(gross_monthly)
    return _se_inss_monthly(gross_monthly)  # self-employed


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction: float = 1.0,
) -> float:
    """
    Compute monthly net (take-home) income for a Brazilian resident, tax year 2025.

    Parameters
    ----------
    gross_monthly : Monthly gross income in **BRL** (before deductions).
    income_type   : 'EmployeeSalary' | 'CivilServant' | 'SelfEmployedIncome'
                    (case-insensitive).
    fraction      : Part-time factor in (0, 1]. Scales the effective gross.

    Returns
    -------
    float — Monthly net income in BRL, rounded to 2 decimals. 0.0 for zero/negative
            effective gross. Clamped to ≥ 0.

    Raises
    ------
    ValueError — If income_type is unsupported, or fraction ∉ (0, 1].
    """
    it = _normalise_type(income_type)
    if not (0.0 < fraction <= 1.0):
        raise ValueError(f"fraction must be in (0, 1] — got {fraction}.")

    effective_gross = gross_monthly * fraction
    if effective_gross <= 0.0:
        return 0.0

    social = _social_contribution_monthly(effective_gross, it)
    irpf   = _irpf_with_best_deduction(effective_gross, social)
    net    = effective_gross - social - irpf
    return round(max(net, 0.0), 2)


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer-side social contribution rate as a decimal.

    EmployeeSalary : CPP (20%) + RAT·FAP (2%·1.0) + terceiros (5.8%) = 0.278.
                     FGTS (8%) is a separate employer DEPOSIT, not a social
                     contribution, and is excluded here (see _FGTS_RATE).
    SelfEmployedIncome : 0.0 — a contribuinte individual has no employer. (A
                     company that hires one pays its own 20% patronal on the
                     contractor's fee, but that is the company's rate, not part
                     of the self-employed person's own payroll.)
    CivilServant : returns NaN by design. The União's RPPS contribution is
                   **2× the servant's own progressive contribution**
                   (Lei nº 10.887/2004, art. 8º), so it is NOT a flat rate of
                   salary — it varies from ~15% (low pay) to ~44% (very high
                   pay). Use civil_servant_employer_contribution_monthly() to
                   obtain the actual BRL amount for a given salary.

    Raises
    ------
    ValueError — If income_type is unsupported.
    """
    it = _normalise_type(income_type)
    if it == _EMPLOYEE_TYPE:
        return round(
            _EMPLOYER_CPP_RATE + _EMPLOYER_RAT_RATE * _EMPLOYER_FAP + _EMPLOYER_TERCEIROS_RATE,
            4,
        )
    if it == _SE_TYPE:
        return 0.0
    # CivilServant — no single flat rate exists; see docstring.
    return float("nan")


def civil_servant_employer_contribution_monthly(gross_monthly: float) -> float:
    """
    Auxiliary: the União's monthly RPPS employer contribution for a federal
    statutory servant = 2× the servant's own progressive RPPS contribution.
    Source: Lei nº 10.887/2004, art. 8º. Returns BRL/month.
    """
    if gross_monthly <= 0.0:
        return 0.0
    return round(_rpps_monthly(gross_monthly) * _RPPS_EMPLOYER_MULTIPLIER, 2)


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Detailed monthly computation breakdown (transparency / reporting / testing).
    All monetary values in BRL/month. Defaults to EmployeeSalary for
    compatibility with the registry's breakdown(gross_monthly, income_type) call.
    """
    it = _normalise_type(income_type)

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "currency": "BRL",
            "social_contribution": 0.0, "irpf_monthly": 0.0,
            "net_monthly": 0.0, "effective_rate_pct": 0.0,
            "employer_social_rate": get_employer_social_contribution_rate(it),
        }

    social = _social_contribution_monthly(gross_monthly, it)
    irpf   = _irpf_with_best_deduction(gross_monthly, social)
    net    = round(max(gross_monthly - social - irpf, 0.0), 2)
    eff    = round((1.0 - net / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    result = {
        "gross_monthly":        round(gross_monthly, 2),
        "income_type":          income_type,
        "currency":             "BRL",
        "social_contribution":  social,
        "irpf_monthly":         irpf,
        "net_monthly":          net,
        "effective_rate_pct":   eff,
        "employer_social_rate": get_employer_social_contribution_rate(it),
    }
    if it == _CIVIL_TYPE:
        result["employer_contribution_monthly"] = (
            civil_servant_employer_contribution_monthly(gross_monthly)
        )
    return result