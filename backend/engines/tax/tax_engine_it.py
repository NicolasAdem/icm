"""
tax_engine_it.py — Italian Personal Income Tax Engine (2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (lavoratori dipendenti del settore privato)
    CivilServant        — Public-sector employees (dipendenti pubblici / statali)
    SelfEmployedIncome  — Self-employed (lavoratori autonomi, Gestione Separata INPS,
                           regime ordinario — NOT regime forfettario)

All figures reflect tax year 2025 (anno d'imposta 2025) — i.e. income earned in
calendar year 2025, withheld monthly and reconciled in dichiarazione dei redditi
(Modello 730/Redditi PF) presented in 2026.

Legal references in force on 1 January 2025
--------------------------------------------
IRPEF brackets (3-bracket schedule, structural from 2025):
    Art. 11, c. 1 TUIR (DPR 917/1986) as modified by L. 30 dicembre 2024 n. 207
    (Legge di Bilancio 2025), art. 1, commi 2–9.
    The provisional 3-bracket schedule of D.Lgs. 30 dicembre 2023 n. 216 art. 1 c. 1
    (originally valid for tax year 2024 only) is rendered structural from 2025.

    23%  on income 0 – 28,000 EUR
    35%  on income 28,000 – 50,000 EUR
    43%  on income above 50,000 EUR

Detrazioni lavoro dipendente / lavoro autonomo:
    Art. 13 TUIR — comma 1 (employees) raised to 1,955 EUR by L. 207/2024 art. 1
    c. 2 lett. b); comma 1.1 (+65 EUR) and comma 5 (autonomi) unchanged.

Bonus cuneo fiscale (tax-exempt cash add-back for employees, RC ≤ 20,000 EUR):
    L. 207/2024 art. 1 c. 4 (replaces the 2024 employee contribution rebate).

Ulteriore detrazione (employees, RC 20,000 – 40,000 EUR):
    L. 207/2024 art. 1 c. 6.

Trattamento integrativo (ex "bonus Renzi", 1,200 EUR/year, RC ≤ 15,000 EUR):
    D.L. 5 febbraio 2020 n. 3 art. 1 c. 1, as amended by L. 207/2024 art. 1 c. 3
    (75 EUR structural corrective preserves pre-2024 eligibility cut-off).

INPS employee contributions (FPLD, private sector):
    L. 8 agosto 1995 n. 335 (riforma Dini); rates published in INPS Circolare
    n. 26 del 30 gennaio 2025.

INPS employee contributions (CTPS, dipendenti statali):
    INPS Gestione Pubblica (ex INPDAP). Total CTPS 33% = 24.20% datore di lavoro
    + 8.80% dipendente.

INPS Gestione Separata (self-employed, no other coverage):
    L. 335/1995 art. 2 c. 26; aliquote 2025 in INPS Circolare n. 27 del 30
    gennaio 2025. Total 26.07% = 25% IVS + 0.50% maternità/famiglia/malattia
    + 0.22% maternità + 0.35% ISCRO.

INPS contributions deductibility:
    Art. 10 c. 1 lett. e) TUIR — fully deductible from reddito complessivo.

Addizionale regionale IRPEF:
    D.Lgs. 15 dicembre 1997 n. 446 art. 50; D.Lgs. 6 maggio 2011 n. 68 art. 6
    (aliquota base statale 1.23%). National operative span: 0.70% (Friuli-Venezia
    Giulia, redditi ≤ 15k, L.R. FVG 14/2012) to 3.33% (deficit-sanitario regions).
    This engine uses a configurable default representative of major capoluoghi.

Addizionale comunale IRPEF:
    D.Lgs. 28 settembre 1998 n. 360 art. 1 (cap 0.80% generale; 0.90% Roma
    Capitale per D.L. 78/2010 art. 14 c. 14).

Net income floor:
    40% of gross — defensive guard against rounding artefacts at very low
    incomes (slightly higher than BE's 35% because Italian INPS rates are lower
    than Belgian NSSO).

Annualisation convention
------------------------
For consistency with the rest of the ICM (e.g. the Belgian reference engine),
this module treats annual gross as `12 × gross_monthly`. Italian payroll
convention typically uses RAL = 13 × monthly (tredicesima mandatory) or
14 × monthly (some CCNLs: commercio, turismo). A user entering "2,500/month"
is therefore treated as having RAL = 30,000 EUR (NOT 32,500 EUR). This
simplification is documented for transparency; downstream consumers may set
`_MENSILITA_PER_ANNO` to 13 or 14 to align with a specific CCNL if desired.

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction_of_time) -> float
    get_employer_social_contribution_rate(income_type)                -> float
    breakdown(gross_monthly, income_type)                             -> dict
    _apply_irpef_brackets(net_taxable_annual)                         -> float (internal)
"""

# ── 2025 Italian tax constants ─────────────────────────────────────────────────

# IRPEF bracket boundaries (annual reddito complessivo net of deductions, EUR)
# Art. 11 c. 1 TUIR as modified by L. 207/2024 art. 1 c. 2 lett. a)
# Confirmed by Agenzia delle Entrate scheda "Aliquote e calcolo dell'Irpef"
_IRPEF_BRACKETS: list[tuple[float, float]] = [
    (28_000.0, 0.23),       # TUIR art. 11 c. 1 lett. a)
    (50_000.0, 0.35),       # TUIR art. 11 c. 1 lett. b)
    (float("inf"), 0.43),   # TUIR art. 11 c. 1 lett. c)
]

# INPS contribution rates — employee side
_INPS_RATE_EMP_PRIVATE: float    = 0.0919        # FPLD lavoratore, INPS Circ. n. 26/2025
_INPS_RATE_EMP_PUBLIC: float     = 0.0880        # CTPS statali, INPS Gestione Pubblica
_INPS_RATE_EMP_ADDITIONAL: float = 0.01          # +1% on income above prima fascia
                                                  # DL 384/1992 art. 3-ter, L. 438/1992
_INPS_PRIMA_FASCIA_ANNUAL: float = 55_448.0      # Annual prima fascia retribuzione
                                                  # pensionabile 2025 (INPS Circ. 26/2025;
                                                  # 4,621 EUR/month)
_INPS_MASSIMALE_ANNUAL: float    = 120_607.0     # Massimale base contributiva 2025
                                                  # for post-1996 workers
                                                  # (L. 335/1995 art. 2 c. 18; INPS Circ. 26/2025)

# INPS Gestione Separata (self-employed, no other coverage) — INPS Circ. n. 27/2025
# Composition: 25.00% IVS + 0.50% mat/famiglia/malattia + 0.22% maternità + 0.35% ISCRO
_INPS_RATE_GS_PROFESSIONAL: float = 0.2607       # Total contribution rate
_INPS_GS_MASSIMALE_ANNUAL: float  = 120_607.0    # Same massimale as FPLD (L. 335/1995)

# Employer-side INPS rates (returned by get_employer_social_contribution_rate)
# Private: FPLD 23.81% datore + NASpI ~1.61% + CUAF 0.68% + malattia ~2.22% +
#         maternità 0.46% + minor items + INAIL (variable). Typical all-in ~30%.
# Public:  CTPS 24.20% datore + 2% opera previdenza + 5.68% TFS/TFR + ~0.35% FIA.
_EMPLOYER_RATE_PRIVATE: float    = 0.30          # All-in approximation; INPS Circ. 26/2025
_EMPLOYER_RATE_PUBLIC: float     = 0.2420        # CTPS quota datore; INPS Gestione Pubblica
_EMPLOYER_RATE_SELF_EMPLOYED: float = 0.0        # Self-employed have no employer

# Addizionali IRPEF (regional and municipal surcharges)
# Defaults are representative of major Italian capoluoghi; actual rates vary
# materially (regional 0.70%–3.33%; municipal 0%–0.90%).
_ADD_REGIONALE_DEFAULT: float    = 0.0173        # Representative urban default
                                                  # D.Lgs. 68/2011 art. 6 (base statale 1.23%)
_ADD_COMUNALE_DEFAULT: float     = 0.0080        # Capoluogo-level default
                                                  # D.Lgs. 360/1998 art. 1 (cap 0.80% generale)

# Detrazione lavoro dipendente — Art. 13 c. 1 TUIR (modified by L. 207/2024 art. 1 c. 2 lett. b)
_DET_LAV_DIP_MAX_BASSI: float    = 1_955.0       # lett. a) — RC ≤ 15,000
_DET_LAV_DIP_BASE_MEDI: float    = 1_910.0       # lett. b) and lett. c) base
_DET_LAV_DIP_TAPER_MEDI: float   = 1_190.0       # lett. b) tapering coefficient
_DET_LAV_DIP_RC_INIZIO_MEDI: float = 15_000.0    # lett. b) lower bound
_DET_LAV_DIP_RC_FINE_MEDI: float  = 28_000.0     # lett. b) upper bound / lett. c) lower bound
_DET_LAV_DIP_RC_FINE_ALTI: float  = 50_000.0     # lett. c) upper bound (full phase-out)
_DET_LAV_DIP_BONUS_65: float     = 65.0          # comma 1.1 — RC in (25,000; 35,000]
_DET_LAV_DIP_RC_BONUS_65_INIZIO: float = 25_000.0
_DET_LAV_DIP_RC_BONUS_65_FINE: float = 35_000.0

# Detrazione lavoro autonomo — Art. 13 c. 5 TUIR (regime ordinario)
_DET_LAV_AUT_MAX_BASSI: float    = 1_265.0       # lett. a) — RC ≤ 5,500
_DET_LAV_AUT_BASE_MEDI: float    = 500.0         # lett. b) and lett. b-bis) base
_DET_LAV_AUT_TAPER_MEDI: float   = 765.0         # lett. b) tapering coefficient
_DET_LAV_AUT_RC_INIZIO_MEDI: float = 5_500.0     # lett. b) lower bound
_DET_LAV_AUT_RC_FINE_MEDI: float  = 28_000.0     # lett. b) upper bound / lett. b-bis) lower
_DET_LAV_AUT_RC_FINE_ALTI: float  = 50_000.0     # lett. b-bis) upper bound (full phase-out)
_DET_LAV_AUT_BONUS_50: float     = 50.0          # comma 5-ter — RC in (11,000; 17,000]
_DET_LAV_AUT_RC_BONUS_50_INIZIO: float = 11_000.0
_DET_LAV_AUT_RC_BONUS_50_FINE: float = 17_000.0

# Bonus cuneo fiscale — Art. 1 c. 4 L. 207/2024 (tax-exempt cash add-back)
# Eligibility threshold: reddito complessivo ≤ 20,000 EUR (employees only)
_BONUS_CUNEO_RC_MAX: float       = 20_000.0
_BONUS_CUNEO_RATE_BASSO: float   = 0.071         # redd. lav. dip. ≤ 8,500
_BONUS_CUNEO_RATE_MEDIO: float   = 0.053         # 8,500 < redd. lav. dip. ≤ 15,000
_BONUS_CUNEO_RATE_ALTO: float    = 0.048         # 15,000 < redd. lav. dip. ≤ 20,000
_BONUS_CUNEO_SOGLIA_BASSO: float = 8_500.0
_BONUS_CUNEO_SOGLIA_MEDIO: float = 15_000.0
_BONUS_CUNEO_SOGLIA_ALTO: float  = 20_000.0

# Ulteriore detrazione — Art. 1 c. 6 L. 207/2024 (credit against imposta lorda)
_ULTERIORE_DET_AMOUNT: float     = 1_000.0       # Fixed amount in (20k; 32k]
_ULTERIORE_DET_RC_INIZIO: float  = 20_000.0
_ULTERIORE_DET_RC_PIENA: float   = 32_000.0      # Full credit up to this RC
_ULTERIORE_DET_RC_FINE: float    = 40_000.0      # Linear phase-out endpoint

# Trattamento integrativo — D.L. 3/2020 art. 1 c. 1 (modified by L. 207/2024 art. 1 c. 3)
_TRATT_INT_AMOUNT: float         = 1_200.0       # Annual amount (100 EUR/month × 12)
_TRATT_INT_RC_MAX: float         = 15_000.0      # Primary eligibility threshold
_TRATT_INT_CORRETTIVO: float     = 75.0          # Structural corrective preserving
                                                  # pre-2024 eligibility cut-off

# Net income floor — defensive guard at very low incomes (engine-specific)
_NET_INCOME_FLOOR_RATE: float    = 0.40

# Annualisation convention (see module docstring)
_MENSILITA_PER_ANNO: int         = 12

# Income type matching (case-insensitive)
_EMPLOYEE_TYPES: frozenset[str]  = frozenset({"employeesalary"})
_CIVIL_SERVANT_TYPES: frozenset[str] = frozenset({"civilservant"})
_SE_TYPES: frozenset[str]        = frozenset({"selfemployedincome"})
_ALL_SUPPORTED: frozenset[str]   = _EMPLOYEE_TYPES | _CIVIL_SERVANT_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _apply_irpef_brackets(net_taxable_annual: float) -> float:
    """
    Apply the 2025 Italian IRPEF bracket schedule to an annual reddito imponibile.

    Returns the annual gross IRPEF (imposta lorda) in EUR. Does NOT include
    regional or municipal addizionali — those are computed separately by the
    main pipeline. Does NOT subtract detrazioni — those reduce imposta lorda
    to imposta netta downstream.
    """
    if net_taxable_annual <= 0.0:
        return 0.0

    tax  = 0.0
    prev = 0.0
    for upper, rate in _IRPEF_BRACKETS:
        if net_taxable_annual <= prev:
            break
        band  = min(net_taxable_annual, upper) - prev
        tax  += band * rate
        prev  = upper
    return tax


def _inps_employee_annual(annual_gross: float, rate_base: float) -> float:
    """
    Annual INPS contributions for an employee (private or public sector).

    Applies the base rate (9.19% private or 8.80% public) on the imponibile
    capped at the massimale, plus the +1% IVS on the portion exceeding the
    prima fascia retribuzione pensionabile (up to the same massimale).

    For workers exceeding the post-1996 massimale (120,607 EUR/year, INPS
    Circ. 26/2025), no further IVS contributions are due on the excess.
    """
    if annual_gross <= 0.0:
        return 0.0

    # Base contribution: capped at massimale
    base_imponibile = min(annual_gross, _INPS_MASSIMALE_ANNUAL)
    base_contrib    = base_imponibile * rate_base

    # Additional +1% on portion above prima fascia, also capped at massimale
    if annual_gross > _INPS_PRIMA_FASCIA_ANNUAL:
        extra_imponibile = min(annual_gross, _INPS_MASSIMALE_ANNUAL) - _INPS_PRIMA_FASCIA_ANNUAL
        extra_contrib    = extra_imponibile * _INPS_RATE_EMP_ADDITIONAL
    else:
        extra_contrib = 0.0

    return base_contrib + extra_contrib


def _inps_self_employed_annual(annual_gross: float) -> float:
    """
    Annual INPS contributions for a self-employed worker under Gestione Separata
    (liberi professionisti without their own cassa di previdenza obbligatoria).

    Flat 26.07% applied on professional income, capped at the same massimale
    of 120,607 EUR (INPS Circ. 27/2025). The minimale di accredito of
    18,555 EUR is NOT enforced here because it relates to the FLOOR for
    pension-credit accrual, not the contribution computation itself — for a
    take-home-pay engine, applying 26.07% on the full reddito professionale
    is the correct treatment.
    """
    if annual_gross <= 0.0:
        return 0.0
    imponibile = min(annual_gross, _INPS_GS_MASSIMALE_ANNUAL)
    return imponibile * _INPS_RATE_GS_PROFESSIONAL


def _detrazione_lavoro_dipendente(rc: float) -> float:
    """
    Art. 13 c. 1 TUIR as modified by L. 207/2024 art. 1 c. 2 lett. b).

    Returns the annual detrazione (tax credit against imposta lorda) for
    employees (lavoro dipendente). RC = reddito complessivo (= annual gross
    minus INPS contributions for a pure-employee taxpayer).

    NOTE: the TUIR text creates a small upward discontinuity at RC = 15,000
    (from 1,955 to ~3,100 at RC = 15,001). This is the law as written; it is
    partially smoothed in practice by the trattamento integrativo and the
    minimum-credit floor of comma 1 lett. a) ("non inferiore a 690 euro").
    The engine preserves the law-as-written.
    """
    if rc <= 0.0:
        return 0.0

    if rc <= _DET_LAV_DIP_RC_INIZIO_MEDI:
        det = _DET_LAV_DIP_MAX_BASSI
    elif rc <= _DET_LAV_DIP_RC_FINE_MEDI:
        # 1,910 + 1,190 × (28,000 − rc) / 13,000
        det = _DET_LAV_DIP_BASE_MEDI + _DET_LAV_DIP_TAPER_MEDI * (
            (_DET_LAV_DIP_RC_FINE_MEDI - rc) / 13_000.0
        )
    elif rc <= _DET_LAV_DIP_RC_FINE_ALTI:
        # 1,910 × (50,000 − rc) / 22,000
        det = _DET_LAV_DIP_BASE_MEDI * (
            (_DET_LAV_DIP_RC_FINE_ALTI - rc) / 22_000.0
        )
    else:
        det = 0.0

    # Comma 1.1: +65 EUR for RC in (25,000; 35,000]
    if _DET_LAV_DIP_RC_BONUS_65_INIZIO < rc <= _DET_LAV_DIP_RC_BONUS_65_FINE:
        det += _DET_LAV_DIP_BONUS_65

    return det


def _detrazione_lavoro_autonomo(rc: float) -> float:
    """
    Art. 13 c. 5 TUIR — detrazione for redditi di lavoro autonomo (regime
    ordinario, NOT regime forfettario). The TUIR also lists "altri redditi"
    in c. 5 lett. a) etc.; this engine treats self-employed professional
    income exclusively.
    """
    if rc <= 0.0:
        return 0.0

    if rc <= _DET_LAV_AUT_RC_INIZIO_MEDI:
        det = _DET_LAV_AUT_MAX_BASSI
    elif rc <= _DET_LAV_AUT_RC_FINE_MEDI:
        # 500 + 765 × (28,000 − rc) / 22,500
        det = _DET_LAV_AUT_BASE_MEDI + _DET_LAV_AUT_TAPER_MEDI * (
            (_DET_LAV_AUT_RC_FINE_MEDI - rc) / 22_500.0
        )
    elif rc <= _DET_LAV_AUT_RC_FINE_ALTI:
        # 500 × (50,000 − rc) / 22,000
        det = _DET_LAV_AUT_BASE_MEDI * (
            (_DET_LAV_AUT_RC_FINE_ALTI - rc) / 22_000.0
        )
    else:
        det = 0.0

    # Comma 5-ter: +50 EUR for RC in (11,000; 17,000]
    if _DET_LAV_AUT_RC_BONUS_50_INIZIO < rc <= _DET_LAV_AUT_RC_BONUS_50_FINE:
        det += _DET_LAV_AUT_BONUS_50

    return det


def _bonus_cuneo_fiscale(redd_lav_dip: float, rc: float) -> float:
    """
    Art. 1 c. 4 L. 207/2024 — somma non imponibile (tax-exempt cash add-back).

    Eligibility: RC ≤ 20,000 EUR AND income from employment.
    Rate (applied to reddito di lavoro dipendente, NOT to RC):
        7.1%  if redd. lav. dip. ≤ 8,500
        5.3%  if 8,500 < redd. lav. dip. ≤ 15,000
        4.8%  if 15,000 < redd. lav. dip. ≤ 20,000
    Excluded for redditi diversi (pensioni, lavoro autonomo).

    This is a NET ADD-BACK — it is added to take-home pay AFTER IRPEF,
    NOT a deduction from imponibile.
    """
    if rc > _BONUS_CUNEO_RC_MAX or redd_lav_dip <= 0.0:
        return 0.0

    if redd_lav_dip <= _BONUS_CUNEO_SOGLIA_BASSO:
        pct = _BONUS_CUNEO_RATE_BASSO
    elif redd_lav_dip <= _BONUS_CUNEO_SOGLIA_MEDIO:
        pct = _BONUS_CUNEO_RATE_MEDIO
    elif redd_lav_dip <= _BONUS_CUNEO_SOGLIA_ALTO:
        pct = _BONUS_CUNEO_RATE_ALTO
    else:
        pct = 0.0

    return pct * redd_lav_dip


def _ulteriore_detrazione(rc: float) -> float:
    """
    Art. 1 c. 6 L. 207/2024 — additional employee credit against imposta lorda.

        20,000 < RC ≤ 32,000 → 1,000 EUR (fixed)
        32,000 < RC ≤ 40,000 → 1,000 × (40,000 − RC) / 8,000 (linear phase-out)
        otherwise            → 0
    """
    if rc <= _ULTERIORE_DET_RC_INIZIO:
        return 0.0
    if rc <= _ULTERIORE_DET_RC_PIENA:
        return _ULTERIORE_DET_AMOUNT
    if rc <= _ULTERIORE_DET_RC_FINE:
        return _ULTERIORE_DET_AMOUNT * (
            (_ULTERIORE_DET_RC_FINE - rc) / 8_000.0
        )
    return 0.0


def _net_monthly_from_annual(
    annual_gross: float,
    gross_monthly: float,
    income_type_lower: str,
) -> float:
    """
    Core tax computation — shared by compute_net_monthly and breakdown.

    Returns net monthly income (EUR), rounded to 2 decimal places.
    Floor is applied: net ≥ _NET_INCOME_FLOOR_RATE × gross_monthly.

    Computation pipeline (employee/civil servant):
        1. Annual INPS (9.19% private / 8.80% public, +1% above prima fascia).
        2. Imponibile IRPEF = annual_gross − INPS (TUIR art. 51 c. 2 lett. a)).
        3. IRPEF lorda = brackets applied to imponibile.
        4. Detrazione art. 13 c. 1 + ulteriore detrazione (if applicable),
           subject to capienza (cannot exceed IRPEF lorda).
        5. IRPEF netta = max(0, lorda − detrazioni).
        6. Addizionali regionale + comunale on imponibile.
        7. Bonus cuneo fiscale added BACK (not a deduction; tax-exempt cash).
        8. Trattamento integrativo (currently default 0; see helper docstring).
        9. Net annual = gross − INPS − IRPEF netta − addizionali + bonus + tratt. int.

    Self-employed pipeline:
        1. Annual INPS Gestione Separata (26.07%, capped at massimale).
        2. Imponibile IRPEF = annual_gross − INPS (art. 10 c. 1 lett. e) TUIR).
        3. IRPEF lorda = brackets applied to imponibile.
        4. Detrazione art. 13 c. 5.
        5. IRPEF netta = max(0, lorda − detrazione).
        6. Addizionali regionale + comunale on imponibile.
        7. NO bonus cuneo, NO ulteriore detrazione, NO trattamento integrativo
           (employee-only measures).
        8. Net annual = gross − INPS − IRPEF netta − addizionali.
    """
    is_employee     = income_type_lower in _EMPLOYEE_TYPES
    is_civil_servant = income_type_lower in _CIVIL_SERVANT_TYPES
    is_self_employed = income_type_lower in _SE_TYPES

    # ── 1. Social contributions ────────────────────────────────────────────
    if is_employee:
        inps_annual = _inps_employee_annual(annual_gross, _INPS_RATE_EMP_PRIVATE)
    elif is_civil_servant:
        inps_annual = _inps_employee_annual(annual_gross, _INPS_RATE_EMP_PUBLIC)
    else:  # self-employed
        inps_annual = _inps_self_employed_annual(annual_gross)

    # ── 2. Imponibile IRPEF (= reddito complessivo for a single-income worker)
    imponibile = max(0.0, annual_gross - inps_annual)

    # ── 3. IRPEF lorda ─────────────────────────────────────────────────────
    irpef_lorda = _apply_irpef_brackets(imponibile)

    # ── 4. Detrazioni against imposta lorda ────────────────────────────────
    if is_self_employed:
        detrazione_base = _detrazione_lavoro_autonomo(imponibile)
        ulteriore       = 0.0  # employee-only
    else:
        detrazione_base = _detrazione_lavoro_dipendente(imponibile)
        ulteriore       = _ulteriore_detrazione(imponibile)

    # Total credit against imposta lorda, subject to capienza
    credit_total = min(detrazione_base + ulteriore, irpef_lorda)
    irpef_netta  = max(0.0, irpef_lorda - credit_total)

    # ── 5. Addizionali regionale e comunale on imponibile ──────────────────
    addizionali_annual = imponibile * (_ADD_REGIONALE_DEFAULT + _ADD_COMUNALE_DEFAULT)

    # ── 6. Bonus cuneo fiscale (tax-exempt cash add-back, employees only) ──
    if is_employee or is_civil_servant:
        # redd_lav_dip = imponibile for a pure-employee taxpayer with no other
        # sources of income; in the absence of multi-source modeling, RC = imp.
        bonus_cuneo = _bonus_cuneo_fiscale(redd_lav_dip=imponibile, rc=imponibile)
    else:
        bonus_cuneo = 0.0

    # ── 7. Trattamento integrativo ─────────────────────────────────────────
    # Default 0: the 15k-28k band requires summing "qualified detrazioni"
    # (family carichi art. 12, certain 19% oneri detraibili) which the ICM
    # does not have; the ≤15k band requires capienza test that an isolated
    # employee at very low income generally fails. Conservative default 0.
    # See _trattamento_integrativo helper for the full eligibility logic.
    trattamento_integrativo = 0.0

    # ── 8. Net annual ──────────────────────────────────────────────────────
    net_annual = (
        annual_gross
        - inps_annual
        - irpef_netta
        - addizionali_annual
        + bonus_cuneo
        + trattamento_integrativo
    )

    net_monthly_raw = round(net_annual / _MENSILITA_PER_ANNO, 2)
    floor           = round(gross_monthly * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly_raw, floor)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """
    Compute monthly net income for an Italian resident in 2025.

    Parameters
    ----------
    gross_monthly    : Monthly gross income in EUR (before any deductions).
                       Conceptually RAL / 12 (see module docstring on the
                       12-vs-13 mensilità annualisation choice). For
                       self-employed, this is the reddito professionale
                       NETTO delle spese (Italian tax law does not provide
                       a standard 30% flat expense deduction; expenses must
                       be itemized under TUIR art. 54).
    income_type      : One of 'EmployeeSalary', 'CivilServant',
                       'SelfEmployedIncome' (case-insensitive).
    fraction_of_time : Part-time factor (1.0 = full-time). Scales the
                       effective gross before tax computation.

    Returns
    -------
    float — Monthly net income in EUR, rounded to 2 decimal places.
            Always ≥ 40% of gross_monthly (defensive floor clamping).
            Returns 0.0 for zero or negative gross.

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_it only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    effective_gross = gross_monthly * fraction_of_time
    if effective_gross <= 0.0:
        return 0.0

    return _net_monthly_from_annual(
        annual_gross=effective_gross * _MENSILITA_PER_ANNO,
        gross_monthly=effective_gross,
        income_type_lower=it,
    )


def get_employer_social_contribution_rate(income_type: str) -> float:
    """
    Return the employer-side social contribution rate (decimal) for the given
    income type, used by the ICM to compute "costo azienda" (employer cost).

    Rates 2025
    ----------
    EmployeeSalary      : 0.30  (private FPLD all-in: 23.81% pension + NASpI +
                                 CUAF + malattia + maternità + minor items;
                                 INAIL excluded as it varies by ATECO sector).
    CivilServant        : 0.2420 (CTPS quota datore di lavoro; INPS Gestione
                                  Pubblica). Note: this excludes the additional
                                  2% opera previdenza and 5.68% TFS/TFR which
                                  the employer also funds for civil servants.
    SelfEmployedIncome  : 0.0   (no employer; the self-employed pay both sides
                                 of INPS Gestione Separata themselves).

    Raises
    ------
    ValueError — If income_type is not one of the three supported types.
    """
    it = income_type.strip().lower().replace(" ", "")
    if it in _EMPLOYEE_TYPES:
        return _EMPLOYER_RATE_PRIVATE
    if it in _CIVIL_SERVANT_TYPES:
        return _EMPLOYER_RATE_PUBLIC
    if it in _SE_TYPES:
        return _EMPLOYER_RATE_SELF_EMPLOYED
    raise ValueError(
        f"tax_engine_it only handles EmployeeSalary, CivilServant, and "
        f"SelfEmployedIncome — got '{income_type}'."
    )


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """
    Return a detailed tax computation breakdown for a given monthly gross income.

    Intended for transparency, reporting, and unit testing individual steps.
    Defaults to EmployeeSalary for backward compatibility with the BE engine
    breakdown signature.

    Returns a dict with keys:
        gross_monthly       — input gross income (EUR/month)
        income_type         — income type used
        inps_monthly        — INPS contributions (EUR/month)
        inps_annual         — INPS contributions (EUR/year)
        imponibile_annual   — taxable income after INPS (EUR/year)
        irpef_lorda_annual  — gross IRPEF before detrazioni (EUR/year)
        detrazione_annual   — Art. 13 detrazione + ulteriore (EUR/year)
        irpef_netta_annual  — IRPEF after detrazioni (EUR/year)
        irpef_netta_monthly — IRPEF after detrazioni (EUR/month)
        addizionali_annual  — regional + municipal surcharges (EUR/year)
        bonus_cuneo_annual  — Art. 1 c. 4 L. 207/2024 add-back (EUR/year)
        ulteriore_det_annual — Art. 1 c. 6 L. 207/2024 (EUR/year)
        net_monthly         — final net income (EUR/month)
        effective_rate_pct  — effective total burden as a percentage of gross
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_it only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "inps_monthly": 0.0, "inps_annual": 0.0,
            "imponibile_annual": 0.0,
            "irpef_lorda_annual": 0.0, "detrazione_annual": 0.0,
            "irpef_netta_annual": 0.0, "irpef_netta_monthly": 0.0,
            "addizionali_annual": 0.0,
            "bonus_cuneo_annual": 0.0, "ulteriore_det_annual": 0.0,
            "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    annual_gross = gross_monthly * _MENSILITA_PER_ANNO

    # Re-compute the components for transparency (mirroring _net_monthly_from_annual)
    is_employee      = it in _EMPLOYEE_TYPES
    is_civil_servant = it in _CIVIL_SERVANT_TYPES
    is_self_employed = it in _SE_TYPES

    if is_employee:
        inps_annual = _inps_employee_annual(annual_gross, _INPS_RATE_EMP_PRIVATE)
    elif is_civil_servant:
        inps_annual = _inps_employee_annual(annual_gross, _INPS_RATE_EMP_PUBLIC)
    else:
        inps_annual = _inps_self_employed_annual(annual_gross)

    imponibile  = max(0.0, annual_gross - inps_annual)
    irpef_lorda = _apply_irpef_brackets(imponibile)

    if is_self_employed:
        det_base = _detrazione_lavoro_autonomo(imponibile)
        ulteriore = 0.0
    else:
        det_base = _detrazione_lavoro_dipendente(imponibile)
        ulteriore = _ulteriore_detrazione(imponibile)

    credit_total = min(det_base + ulteriore, irpef_lorda)
    irpef_netta  = max(0.0, irpef_lorda - credit_total)
    addizionali  = imponibile * (_ADD_REGIONALE_DEFAULT + _ADD_COMUNALE_DEFAULT)

    if is_self_employed:
        bonus_cuneo = 0.0
    else:
        bonus_cuneo = _bonus_cuneo_fiscale(redd_lav_dip=imponibile, rc=imponibile)

    net_monthly = _net_monthly_from_annual(annual_gross, gross_monthly, it)
    eff_rate    = round((1.0 - net_monthly / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly":         gross_monthly,
        "income_type":           income_type,
        "inps_monthly":          round(inps_annual / _MENSILITA_PER_ANNO, 2),
        "inps_annual":           round(inps_annual, 2),
        "imponibile_annual":     round(imponibile, 2),
        "irpef_lorda_annual":    round(irpef_lorda, 2),
        "detrazione_annual":     round(credit_total, 2),
        "irpef_netta_annual":    round(irpef_netta, 2),
        "irpef_netta_monthly":   round(irpef_netta / _MENSILITA_PER_ANNO, 2),
        "addizionali_annual":    round(addizionali, 2),
        "bonus_cuneo_annual":    round(bonus_cuneo, 2),
        "ulteriore_det_annual":  round(min(ulteriore, max(0.0, irpef_lorda - det_base)), 2),
        "net_monthly":           net_monthly,
        "effective_rate_pct":    eff_rate,
    }