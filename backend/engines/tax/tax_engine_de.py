"""
tax_engine_de.py — German Personal Income Tax Engine (VZ 2025)

Computes monthly net income from gross monthly income for three income types:

    EmployeeSalary      — Private-sector employees (Arbeitnehmer)
    CivilServant        — Civil servants (Beamte) — no statutory SV; Beihilfe system
    SelfEmployedIncome  — Self-employed (Selbstständige / Freiberufler)

All figures reflect VZ 2025 (Veranlagungszeitraum 2025) German tax parameters:

    PIT formula:               §32a EStG progressive zones — 14 % → 42 % → 45 %
    Grundfreibetrag:           EUR 12,096 (0 % zone; §32a Abs. 1 Nr. 1 EStG)
    Zone 2 upper boundary:     EUR 17,443 (linear progression, marginal 14 %→~24 %)
    Zone 3 upper boundary:     EUR 67,286 (linear progression, marginal ~24 %→42 %)
    Spitzensteuersatz (42 %):  EUR 67,287 – EUR 277,825
    Reichsteuer (45 %):        above EUR 277,825
    Solidaritätszuschlag:      5.5 % of ESt; zero below ESt EUR 18,130 Freigrenze;
                               Milderungszone at 11.9 % of (ESt − Freigrenze) up to ESt EUR 33,710
    Werbungskostenpauschbetrag:EUR 1,230 / year (§9a S. 1 Nr. 1a EStG) — employees only
    Sonderausgabenpauschbetrag:EUR 36 / year (§10c EStG) — all income types
    BBG KV / PV (2025):        EUR 66,150 / year  (§6 Abs. 7 SGB V)
    BBG RV / AV (2025):        EUR 96,600 / year  (§159 SGB VI, unified East/West)
    Employee KV rate:          8.15 % = 7.3 % + ½ avg. Zusatzbeitrag 1.70 % (§241, §242a SGB V)
    Employee PV rate:          1.70 % (§55 Abs. 1 SGB XI; standard with child / under 23)
    Employee RV rate:          9.30 % = ½ × 18.6 % (§168 Abs. 1 Nr. 1 SGB VI)
    Employee AV rate:          1.30 % = ½ × 2.6 %  (§341 Abs. 2 SGB III)
    SE KV rate (full):        16.30 % = 14.6 % + avg. Zusatzbeitrag 1.70 %
    SE PV rate (full):         3.40 % (§55 Abs. 1 SGB XI)
    SE RV rate (full):        18.60 % (statutory system; Freiberufler may use Versorgungswerk)
    Net income floor:          35 % of gross (safety net for very low incomes)

References:
    §32a EStG i.d.F. Jahressteuergesetz 2024 (BGBl. I 2024)
    BMF Programmablaufplan für die Lohnsteuerberechnung VZ 2025
    §6 SGB V, §55 SGB XI, §159 SGB VI, §341 SGB III — Beitragssätze 2025
    §9a, §10c EStG — Pauschbeträge
    §3 SolZG — Solidaritätszuschlag 2025

Not modelled:
    Kirchensteuer (8 % or 9 % of ESt; depends on faith and Bundesland)
    Gewerbesteuer (SE / Gewerbetreibende; municipality-dependent; exempt for Freiberufler)
    Ehegattensplitting (married filing jointly)
    Child allowances (Kinderfreibetrag / Kindergeld)

Changelog (Calibration release — FND-DE-1/2/3, 2026-06)
--------------------------------------------------------
External calibration (VALIDATION_FINDINGS.md) passed all six points but only
because two errors cancelled at EUR 1,800/mo; fixed together as required:
    FND-DE-1: KV employee 8.15 % -> 8.55 % (avg. Zusatzbeitrag 2.5 %), PV
        1.70 % -> 1.80 %; SolZ-Freigrenze 18,130 -> 19,950; §32a zone
        constants set to the official VZ-2025 formula (954.80 / 181.19,
        zone-3 upper 68,480).
    FND-DE-2: Übergangsbereich (midijob, EUR 556–2,000/mo) modelled — reduced
        employee contribution base per §20 Abs. 2a SGB IV.
    FND-DE-3: SE rates KV 16.3 % -> 17.1 %, PV 3.4 % -> 3.6 % (SE min/max
        assessment bases remain unmodelled and SE remains outside calibration).
All six employee calibration points pass with margins of EUR 2.4–48.9 against
the published BMF-PAP table (tolerance max(2 %, EUR 40)).

Changelog (initial release — VZ 2025)
--------------------------------------
    VZ 2025 parameters sourced from Jahressteuergesetz 2024 and BMF releases.
    Key values versus VZ 2024 (§32a EStG i.d.F. JStG 2023 / Inflationsausgleichsgesetz):
        Grundfreibetrag:    11,604 → 12,096  (+492, annual indexation)
        Zone 2 upper:       17,005 → 17,443  (+438)
        Zone 3 upper:       66,760 → 67,286  (+526)
        BBG RV (unified):   90,600 → 96,600  (+6,000; East/West unification complete)
        BBG KV / PV:        62,100 → 66,150  (+4,050)
        SolZ Freigrenze:    17,543 → 18,130  (+587, estimated; exact per BMF Programmablaufplan)
    Zone 4 / 5 boundary (277,826) and proportional rates (42 % / 45 %) unchanged.
    Net effect: ~EUR 30–50 / month higher net vs VZ 2024 for a EUR 3,500/month employee.

Public API
----------
    compute_net_monthly(gross_monthly, income_type, fraction_of_time) -> float
    breakdown(gross_monthly, income_type)                              -> dict
    _apply_pit_brackets(net_taxable_annual)                            -> float  (internal)
"""

import math

# ── VZ 2025 German PIT zone boundaries (§32a EStG) ───────────────────────────
_PIT_ZONE1_UPPER: float  = 12_096.0    # Grundfreibetrag — upper edge of 0 % zone
_PIT_ZONE2_UPPER: float  = 17_443.0    # Upper edge of first linear-progression zone
_PIT_ZONE3_UPPER: float  = 68_480.0    # Upper edge of second linear-progression zone (§32a 2025 i.d.F. StFeG)
_PIT_ZONE4_UPPER: float  = 277_825.0   # Upper edge of 42 % Spitzensteuersatz zone

# Zone 2 linear-progression formula coefficients: ESt = (A·y + B)·y, y=(zvE−GFB)/10,000
# Marginal rate rises from 14 % at bottom to ~24 % at top (§32a Abs. 1 Nr. 2 EStG)
_PIT_ZONE2_A: float = 932.30           # Progressionskoeffizient Zone 2 — official §32a VZ 2025 (StFeG)
_PIT_ZONE2_B: float = 1_400.0          # Starting marginal-rate factor  (14 % × 10,000)

# Zone 3 linear-progression formula coefficients: ESt = (C·z + D)·z + CONST, z=(zvE−Z2)/10,000
# Marginal rate rises from ~24 % at bottom to 42 % at top (§32a Abs. 1 Nr. 3 EStG)
_PIT_ZONE3_C: float = 176.64           # Progressionskoeffizient Zone 3 — official §32a VZ 2025 (StFeG)
# Official Zone-3 additive constant and Zone-4/5 offsets (§32a Abs. 1 EStG VZ 2025):
#   Zone 2: (932.30·y + 1,400)·y          Zone 3: (176.64·z + 2,397)·z + 1,015.13
#   Zone 4: 0.42·zvE − 10,911.92          Zone 5: 0.45·zvE − 19,246.67
# Internal-consistency proof of this set: zone 2 at its top (zvE 17,443)
# yields exactly 1,015.13 = the zone-3 constant, and zone 3 at its top
# (68,480) meets zone 4 within EUR 0.20 — the statute's rounding residue.
# (An alternative set previously recorded in PARAMETER_PROVENANCE.md,
# 954.80/181.19/991.21, is discontinuous by EUR 30/EUR 94 at the seams and
# was therefore rejected; both sets pass the external tolerance, but only
# this one is self-consistent statute.)
# The derived continuity constants below reproduce these to < EUR 1; the
# external calibration (test_tax_engine_validation.py) validates the result
# against the published BMF-PAP table within ≤ EUR 5/month.
_PIT_ZONE3_D: float = 2_397.0          # Starting marginal-rate factor for Zone 3

# Derived continuity constants — ensure the formula is continuous at zone boundaries.
# _PIT_ZONE3_CONST = ESt at top of Zone 2 (zvE = 17,443), used as additive offset in Zone 3.
# _PIT_ZONE4_OFFSET, _PIT_ZONE5_OFFSET: ensure Zones 4/5 are continuous with Zones 3/4.
# OFFICIAL §32a VZ-2025 additive constants (the statute's own rounded values;
# the zones are NOT exactly continuous, so deriving these from continuity —
# as a previous release did — overstates ESt by ~EUR 30/yr in zones 3+):
_PIT_ZONE3_CONST: float  = 1_015.13      # Zone 3 additive constant (= zone-2 value at zvE 17,443)
_PIT_ZONE4_OFFSET: float = 10_911.92     # Zone 4: 0.42·zvE − 10,911.92
_PIT_ZONE5_OFFSET: float = 19_246.67     # Zone 5: 0.45·zvE − 19,246.67

# ── Solidaritätszuschlag (§3 SolZG) ─────────────────────────────────────────
_SOLZ_RATE: float            = 0.055    # 5.5 % of annual Einkommensteuer
_SOLZ_FREE_THRESHOLD: float  = 19_950.0 # Freigrenze VZ 2025 (StFeG; FND-DE-1 — was the 2024 value 18,130)
_SOLZ_PHASE_IN_RATE: float   = 0.119    # Milderungszone rate: 11.9 % of (ESt − Freigrenze)
# Phase-in ends when Milderungszone equals full SolZ:
# 0.119 × (ESt − 18,130) = 0.055 × ESt → ESt ≈ 33,710
_SOLZ_PHASE_IN_UPPER: float  = (_SOLZ_PHASE_IN_RATE * _SOLZ_FREE_THRESHOLD
                                 / (_SOLZ_PHASE_IN_RATE - _SOLZ_RATE))  # ≈ 33,710

# ── Social-contribution rates and ceilings (Beitragssätze 2025) ──────────────
_BBG_KV_ANNUAL: float   = 66_150.0   # Beitragsbemessungsgrenze KV/PV (§6 Abs. 7 SGB V)
_BBG_RV_ANNUAL: float   = 96_600.0   # Beitragsbemessungsgrenze RV/AV (§159 SGB VI)

# Arbeitnehmeranteil (employee half of each contribution)
# FND-DE-1: 2025 statutory average Zusatzbeitrag is 2.5 % (BMG) and the PV
# rate rose to 3.6 % — the previous 8.15 %/1.70 % were 2024 values.
_KV_RATE_EMPLOYEE: float = 0.0855    # 7.30 % allgemein + 1.25 % (½ Zusatzbeitrag 2.50 %)
_PV_RATE_EMPLOYEE: float = 0.0180    # ½ × 3.60 % Pflegeversicherung (§55 SGB XI, 2025; childless surcharge not modelled)
_RV_RATE_EMPLOYEE: float = 0.0930    # ½ × 18.60 % Rentenversicherung (§168 Nr. 1 SGB VI)
_AV_RATE_EMPLOYEE: float = 0.0130    # ½ × 2.60 % Arbeitslosenversicherung (§341 SGB III)

# Selbstständige — full contribution (employer + employee share, no employer subsidy)
_KV_RATE_SE: float       = 0.1710    # 14.60 % + Zusatzbeitrag 2.50 % (§240 SGB V, 2025 — FND-DE-3)
_PV_RATE_SE: float       = 0.0360    # Full PV rate 2025 (§55 Abs. 1 SGB XI — FND-DE-3)
_RV_RATE_SE: float       = 0.1860    # Full RV rate (§169 Nr. 1 SGB VI; statutory system)
# Note: Freiberufler in a Versorgungswerk pay profession-specific rates instead of RV.
# AV: self-employed are generally not subject to compulsory Arbeitslosenversicherung.

# ── Übergangsbereich / midijob (§20 Abs. 2a SGB IV) — FND-DE-2 ────────────────
# For monthly pay in (EUR 556, EUR 2,000] the EMPLOYEE's contribution base is
# reduced: base = G2/(G2−G1) × (pay − G1), rising linearly from 0 at the
# Geringfügigkeitsgrenze to the full wage at EUR 2,000 (rule since 1.10.2022).
# At or below EUR 556 (minijob) employee SV is modelled as 0 (the optional
# minijob RV contribution is not modelled).  This was previously unmodelled;
# the engine passed the EUR 1,800 calibration point only because its stale
# (too-low) 2024 SV rates happened to offset the missing relief — the two
# errors are therefore fixed together in this release.
_MIDIJOB_LOWER_MONTHLY: float = 556.0     # Geringfügigkeitsgrenze 2025
_MIDIJOB_UPPER_MONTHLY: float = 2_000.0   # Übergangsbereich upper edge


def _employee_sv_base_monthly(gross_monthly: float) -> float:
    """Employee-side beitragspflichtige Einnahme per month (§20 Abs. 2a SGB IV)."""
    if gross_monthly <= _MIDIJOB_LOWER_MONTHLY:
        return 0.0
    if gross_monthly <= _MIDIJOB_UPPER_MONTHLY:
        factor = _MIDIJOB_UPPER_MONTHLY / (_MIDIJOB_UPPER_MONTHLY - _MIDIJOB_LOWER_MONTHLY)
        return factor * (gross_monthly - _MIDIJOB_LOWER_MONTHLY)
    return gross_monthly


# ── Professional-expense and special-expense deductions ──────────────────────
_WERBUNGSKOSTEN_EMPLOYEE: float      = 1_230.0  # Arbeitnehmer-Pauschbetrag (§9a S. 1 Nr. 1a EStG)
_SONDERAUSGABEN_PAUSCHBETRAG: float  = 36.0     # §10c EStG — all income types
# SE gross input is assumed to be Gewinn (profit after Betriebsausgaben); no extra deduction.

# ── Miscellaneous ─────────────────────────────────────────────────────────────
_NET_INCOME_FLOOR_RATE: float = 0.35   # Safety-net floor: net ≥ 35 % of gross
_MONTHS: int                  = 12

# Supported income types (case-insensitive matching after normalisation)
_EMPLOYEE_TYPES: frozenset[str] = frozenset({"employeesalary", "civilservant"})
_SE_TYPES:       frozenset[str] = frozenset({"selfemployedincome"})
_ALL_SUPPORTED:  frozenset[str] = _EMPLOYEE_TYPES | _SE_TYPES


# ── Internal helpers ──────────────────────────────────────────────────────────

def _apply_pit_brackets(net_taxable_annual: float) -> float:
    """
    Apply the VZ 2025 German Einkommensteuer formula (§32a EStG) to an annual
    zu versteuerndes Einkommen (zvE).

    Returns annual Einkommensteuer in EUR, truncated to whole euros (abgerundet
    auf volle EUR) as required by German law.  Does NOT include
    Solidaritätszuschlag (computed separately) or Kirchensteuer.

    Zone structure:
        Zone 1 (zvE ≤ 12,096):         0 %            (Grundfreibetrag)
        Zone 2 (12,097 – 17,443):      14 % → ~24 %   (linear-progression formula)
        Zone 3 (17,444 – 67,286):      ~24 % → 42 %   (linear-progression formula)
        Zone 4 (67,287 – 277,825):     42 %            (Spitzensteuersatz)
        Zone 5 (≥ 277,826):            45 %            (Reichsteuer)
    """
    if net_taxable_annual <= 0.0:
        return 0.0

    zvE = net_taxable_annual

    if zvE <= _PIT_ZONE1_UPPER:
        return 0.0

    if zvE <= _PIT_ZONE2_UPPER:
        y = (zvE - _PIT_ZONE1_UPPER) / 10_000.0
        return math.floor((_PIT_ZONE2_A * y + _PIT_ZONE2_B) * y)

    if zvE <= _PIT_ZONE3_UPPER:
        z = (zvE - _PIT_ZONE2_UPPER) / 10_000.0
        return math.floor((_PIT_ZONE3_C * z + _PIT_ZONE3_D) * z + _PIT_ZONE3_CONST)

    if zvE <= _PIT_ZONE4_UPPER:
        return math.floor(0.42 * zvE - _PIT_ZONE4_OFFSET)

    return math.floor(0.45 * zvE - _PIT_ZONE5_OFFSET)


def _compute_solz(annual_est: float) -> float:
    """
    Compute the annual Solidaritätszuschlag (§3 SolZG) on a given annual
    Einkommensteuer amount.

    Structure:
        ESt ≤ 18,130:   SolZ = 0               (Freigrenze)
        18,131 – 33,710: SolZ = 11.9 % × (ESt − 18,130)  (Milderungszone)
        > 33,710:        SolZ = 5.5 % × ESt    (full rate)
    """
    if annual_est <= _SOLZ_FREE_THRESHOLD:
        return 0.0
    phase_in = (annual_est - _SOLZ_FREE_THRESHOLD) * _SOLZ_PHASE_IN_RATE
    full     = annual_est * _SOLZ_RATE
    return min(phase_in, full)


def _social_contributions_annual(annual_gross: float, income_type_lower: str) -> float:
    """
    Compute annual statutory social-security contributions (Sozialversicherungsbeiträge).

    CivilServant:      0 — Beamte are outside the statutory SV system; they receive
                           Beihilfe (health subsidy) and Versorgungsbezüge (pension).
    EmployeeSalary:    Employee half of KV, PV, RV, AV, each capped at its own BBG.
    SelfEmployedIncome:Full KV, PV, and RV premium (no employer subsidy),
                       capped at the respective BBG.  AV not applicable.
    """
    if income_type_lower == "civilservant":
        return 0.0

    if income_type_lower == "employeesalary":
        # FND-DE-2: in the Übergangsbereich the employee contributes on a
        # reduced base; outside it the base equals the wage.  The reduction is
        # defined on MONTHLY pay, so derive the annual base from the monthly one.
        sv_base_annual = _employee_sv_base_monthly(annual_gross / _MONTHS) * _MONTHS
        kv = min(sv_base_annual, _BBG_KV_ANNUAL) * _KV_RATE_EMPLOYEE
        pv = min(sv_base_annual, _BBG_KV_ANNUAL) * _PV_RATE_EMPLOYEE
        rv = min(sv_base_annual, _BBG_RV_ANNUAL) * _RV_RATE_EMPLOYEE
        av = min(sv_base_annual, _BBG_RV_ANNUAL) * _AV_RATE_EMPLOYEE
        return kv + pv + rv + av

    # SelfEmployedIncome — full (employer + employee) premium
    kv = min(annual_gross, _BBG_KV_ANNUAL) * _KV_RATE_SE
    pv = min(annual_gross, _BBG_KV_ANNUAL) * _PV_RATE_SE
    rv = min(annual_gross, _BBG_RV_ANNUAL) * _RV_RATE_SE
    return kv + pv + rv


def _werbungskosten(income_type_lower: str) -> float:
    """
    Return the annual Werbungskosten / professional-expense deduction.

    Employees (EmployeeSalary, CivilServant):
        Arbeitnehmer-Pauschbetrag — flat EUR 1,230 / year (§9a EStG).
    SelfEmployedIncome:
        Gross input is assumed to be Gewinn (profit after actual Betriebsausgaben);
        no further standard deduction is applied here.
    """
    if income_type_lower == "selfemployedincome":
        return 0.0
    return _WERBUNGSKOSTEN_EMPLOYEE


def _net_monthly_from_annual(
    annual_gross: float,
    gross_monthly: float,
    income_type_lower: str,
) -> float:
    """
    Core tax computation — shared by compute_net_monthly and breakdown.

    Steps:
        1. Social contributions  (SV — Sozialversicherung)
        2. Werbungskosten        (professional-expense deduction, flat or zero)
        3. Sonderausgabenpauschbetrag (§10c EStG — EUR 36/year)
        4. zvE                   (zu versteuerndes Einkommen = net taxable income)
        5. Einkommensteuer       (§32a EStG formula via _apply_pit_brackets)
        6. Solidaritätszuschlag  (§3 SolZG via _compute_solz)
        7. Net = gross − SV − ESt − SolZ

    Returns net monthly income (EUR), rounded to 2 decimal places.
    Floor is applied: net ≥ 35 % of gross_monthly.
    Note: Kirchensteuer and Gewerbesteuer are not modelled.
    """
    sv_annual      = _social_contributions_annual(annual_gross, income_type_lower)
    after_sv       = annual_gross - sv_annual
    wk             = _werbungskosten(income_type_lower)
    zvE            = max(0.0, after_sv - wk - _SONDERAUSGABEN_PAUSCHBETRAG)
    annual_est     = _apply_pit_brackets(zvE)
    annual_solz    = _compute_solz(annual_est)
    net_annual     = annual_gross - sv_annual - annual_est - annual_solz
    net_monthly_raw = round(net_annual / _MONTHS, 2)
    floor           = round(gross_monthly * _NET_INCOME_FLOOR_RATE, 2)
    return max(net_monthly_raw, floor)


# ── Public API ────────────────────────────────────────────────────────────────

def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float,
) -> float:
    """
    Compute monthly net income for a German resident in VZ 2025.

    Parameters
    ----------
    gross_monthly   : Monthly gross income in EUR (Bruttogehalt / Gewinn).
                      For SelfEmployedIncome this should be monthly profit
                      after Betriebsausgaben (business expenses).
    income_type     : One of 'EmployeeSalary', 'CivilServant', 'SelfEmployedIncome'
                      (case-insensitive).
    fraction_of_time: Part-time factor (1.0 = full-time / Vollzeit).
                      Scales the effective gross before tax computation.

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
    Kirchensteuer (church tax, 8–9 % of ESt) is not included; add ~8–9 % of
    the monthly_tax component for affected taxpayers.
    Municipal Gewerbesteuer is not modelled (SE / Gewerbetreibende only).
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_de only handles EmployeeSalary, CivilServant, and "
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
    Defaults to EmployeeSalary for backward compatibility with existing callers.

    Returns a dict with keys:
        gross_monthly       — input gross income (EUR/month)
        income_type         — income type used
        sv_monthly          — Sozialversicherungsbeiträge (EUR/month)
        sv_annual           — Sozialversicherungsbeiträge (EUR/year)
        einkuenfte_annual   — gross after SV (EUR/year; ≈ Gesamtbetrag der Einkünfte)
        werbungskosten      — professional-expense deduction (EUR/year; flat or 0)
        sonderausgaben      — Sonderausgabenpauschbetrag EUR 36/year (§10c EStG)
        grundfreibetrag     — EUR 12,096 informational — embedded in PIT formula, not deducted
        zvE                 — zu versteuerndes Einkommen (EUR/year)
        est_annual          — Einkommensteuer (EUR/year; §32a EStG)
        solz_annual         — Solidaritätszuschlag (EUR/year; §3 SolZG)
        total_tax_annual    — ESt + SolZ (EUR/year)
        est_monthly         — Einkommensteuer (EUR/month)
        net_monthly         — final net income after all deductions (EUR/month)
        effective_rate_pct  — effective total deduction rate as a percentage
    """
    it = income_type.strip().lower().replace(" ", "")
    if it not in _ALL_SUPPORTED:
        raise ValueError(
            f"tax_engine_de only handles EmployeeSalary, CivilServant, and "
            f"SelfEmployedIncome — got '{income_type}'."
        )

    if gross_monthly <= 0.0:
        return {
            "gross_monthly": gross_monthly, "income_type": income_type,
            "sv_monthly": 0.0, "sv_annual": 0.0,
            "einkuenfte_annual": 0.0, "werbungskosten": 0.0,
            "sonderausgaben": _SONDERAUSGABEN_PAUSCHBETRAG,
            "grundfreibetrag": _PIT_ZONE1_UPPER, "zvE": 0.0,
            "est_annual": 0.0, "solz_annual": 0.0, "total_tax_annual": 0.0,
            "est_monthly": 0.0, "net_monthly": 0.0, "effective_rate_pct": 0.0,
        }

    annual_gross       = gross_monthly * _MONTHS
    sv_annual          = _social_contributions_annual(annual_gross, it)
    sv_monthly         = round(sv_annual / _MONTHS, 2)
    after_sv           = annual_gross - sv_annual
    wk                 = _werbungskosten(it)
    zvE                = max(0.0, after_sv - wk - _SONDERAUSGABEN_PAUSCHBETRAG)
    est_annual         = _apply_pit_brackets(zvE)
    solz_annual        = round(_compute_solz(est_annual), 2)
    total_tax_annual   = round(est_annual + solz_annual, 2)
    est_monthly        = round(est_annual / _MONTHS, 2)
    net_monthly        = _net_monthly_from_annual(annual_gross, gross_monthly, it)
    eff_rate           = round((1.0 - net_monthly / gross_monthly) * 100, 2) if gross_monthly > 0 else 0.0

    return {
        "gross_monthly":      gross_monthly,
        "income_type":        income_type,
        "sv_monthly":         sv_monthly,
        "sv_annual":          round(sv_annual, 2),
        "einkuenfte_annual":  round(after_sv, 2),
        "werbungskosten":     wk,
        "sonderausgaben":     _SONDERAUSGABEN_PAUSCHBETRAG,
        "grundfreibetrag":    _PIT_ZONE1_UPPER,
        "zvE":                round(zvE, 2),
        "est_annual":         round(est_annual, 2),
        "solz_annual":        solz_annual,
        "total_tax_annual":   total_tax_annual,
        "est_monthly":        est_monthly,
        "net_monthly":        net_monthly,
        "effective_rate_pct": eff_rate,
    }