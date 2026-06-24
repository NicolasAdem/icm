"""
test_tax_engine_validation.py — Independent external calibration of the five
commercially critical ICM tax engines (BE, NL, DE, FR, LU), tax year 2025.

WHY THIS FILE EXISTS
--------------------
The tax engines and many of their unit tests were LLM-generated, so the unit
suite verifies that the engine matches the author's belief, not the law
(circular validation — proven real by the RU incident, where a test encoded a
false statutory premise with a legal citation attached).  This file breaks the
circle: every reference value below is either

  (a) an EXTERNAL published 2025 gross→net value (Germany), or
  (b) a value derived from OFFICIAL statutory parameters (bracket schedules,
      contribution rates, ceilings, credits) that were individually verified
      against primary sources on 2026-06-11, via an independent re-implementation
      kept in the model-validation dossier (NOT the engine code).

All reference values are HARDCODED — nothing is fetched at test time.

NORMALISATION — references match each engine's *documented* scope:
  single taxpayer, no children, no church tax, full-time, no 13th month.
  BE: no municipal surcharge, no werkbonus, no special social contribution
      (engine docstring excludes municipal tax; werkbonus/BBSZ not modelled).
  DE: no Kirchensteuer; statutory 2025 employee PV rate 1.8 % WITHOUT the
      childless surcharge ("Keine Kinderfreibeträge" rows of the source table).
  LU: tax class 1, crédit d'impôt salarié (CIS) excluded (engine scope).

TOLERANCE POLICY (per case): |engine − reference| ≤ max(2 % of reference, €40).
  Justification per country in each class docstring.  Cases breaching the
  tolerance are marked xfail(strict=True) with a finding ID (FND-*) pointing to
  VALIDATION_FINDINGS.md.  Do NOT silently widen tolerances and do NOT patch an
  engine to clear an xfail without sign-off: BE engine changes invalidate the
  golden regression fixtures (input1/output1 are Belgian) and require a
  coordinated golden regeneration.  strict=True means the xfail itself will
  fail the suite the moment the engine is fixed, forcing the marker (and the
  golden decision) to be revisited explicitly.

Run only these tests:    pytest -m external_calibration
Exclude them:            pytest -m "not external_calibration"

RESOLUTION LOG
--------------
2026-06-12 — Calibration release: FND-BE-1/2/3, FND-NL-1/2/3/4, FND-FR-1 and
FND-LU-1/2/3 fixed in their engines (see each engine's changelog); all xfail
markers for those findings removed — every BE/NL/FR/LU case below now passes
with the engines matching the reference derivations to the cent.  BE fix
requires golden regeneration (regenerate_golden.py) — see engine changelog.
Still open: FND-DE-1/2/3 (Germany passes all points within tolerance; its SV
rates are stale and must be fixed TOGETHER with Übergangsbereich modelling,
since the two errors currently cancel at EUR 1,800/mo).
"""

from __future__ import annotations

from typing import Callable, Optional

import pytest
from _pytest.mark import ParameterSet

# ── Engine imports (same guard pattern as the per-country unit suites) ───────
try:
    from icm.backend.engines.tax import tax_engine_be as be
    from icm.backend.engines.tax import tax_engine_de as de
    from icm.backend.engines.tax import tax_engine_fr as fr
    from icm.backend.engines.tax import tax_engine_lu as lu
    from icm.backend.engines.tax import tax_engine_nl as nl
except ImportError:  # pragma: no cover - conftest puts both forms on sys.path
    import tax_engine_be as be  # type: ignore[no-redef]
    import tax_engine_de as de  # type: ignore[no-redef]
    import tax_engine_fr as fr  # type: ignore[no-redef]
    import tax_engine_lu as lu  # type: ignore[no-redef]
    import tax_engine_nl as nl  # type: ignore[no-redef]

RETRIEVED = "2026-06-11"

TOL_PCT: float = 0.02   # ±2 % of the reference value …
TOL_EUR: float = 40.0   # … or ±€40, whichever is LARGER.


def _assert_within_tolerance(
    compute: Callable[[float, str, float], float],
    gross_monthly: float,
    income_type: str,
    reference_net: float,
) -> None:
    engine_net = compute(gross_monthly, income_type, 1.0)
    tolerance = max(TOL_PCT * reference_net, TOL_EUR)
    delta = engine_net - reference_net
    assert abs(delta) <= tolerance, (
        f"{income_type} @ €{gross_monthly:,.0f}/mo: engine €{engine_net:,.2f} vs "
        f"reference €{reference_net:,.2f} (Δ {delta:+,.2f}, tolerance ±€{tolerance:,.2f}). "
        f"See VALIDATION_FINDINGS.md before touching the engine."
    )


def _case(
    gross: float,
    ref: float,
    fnd: Optional[str] = None,
) -> "ParameterSet":
    """Build a pytest.param; attach strict xfail if a finding ID is given."""
    marks = (
        [pytest.mark.xfail(strict=True, reason=f"{fnd} — see VALIDATION_FINDINGS.md")]
        if fnd
        else []
    )
    return pytest.param(gross, ref, id=f"{int(gross)}eur", marks=marks)


# ═════════════════════════════════════════════════════════════════════════════
@pytest.mark.external_calibration
class TestBelgiumEmployeeCalibration2025:
    """BE EmployeeSalary vs statutory derivation, income year 2025 (AJ 2026).

    Reference derivation (single, no children, scope-matched: no municipal
    surcharge / werkbonus / BBSZ):
      net = gross·12 − NSSO 13.07 % − PIT, where PIT = brackets(taxable) −
      max-0 credit 25 %·€10,910; taxable = (gross·12 − NSSO) − min(30 %, €5,930).

    Sources (retrieved 2026-06-11):
      Brackets/tax-free sum income 2025: €16,310/€28,790/€49,840 @ 25/40/45/50 %,
        belastingvrije som €10,910 applied as a bottom-rate credit (post-AJ2017
        rule) — https://www.accountable.eu/nl-be/blog/progressieve-belastingschijven/
        (worked example 50,000 → 18,620 gross tax − 2,727.50 credit), cross-checked
        https://billy.tech/nl/de-belastingschijven-en-de-belastingvrije-som-in-belgie/
      Forfait beroepskosten income 2025: 30 % cap €5,930 — FOD Financiën,
        https://fin.belgium.be/nl/particulieren/belastingaangifte/inkomsten/beroepsinkomen

    Tolerance ±2 % ∨ ±€40: covers annual-vs-monthly rounding and the €10
    forfait-cap discrepancy; it deliberately does NOT absorb the tax-free-sum
    mechanism error or the bracket vintage (FND-BE-1/2).
    """

    @pytest.mark.parametrize(
        ("gross", "ref"),
        [
            _case(1800, 1518.20),
            _case(2500, 1932.78),
            _case(3500, 2446.90),
            _case(5000, 3164.08),
            _case(8000, 4483.07),
            _case(15000, 7525.62),
        ],
    )
    def test_employee_net(self, gross: float, ref: float) -> None:
        _assert_within_tolerance(be.compute_net_monthly, gross, "EmployeeSalary", ref)


# ═════════════════════════════════════════════════════════════════════════════
@pytest.mark.external_calibration
class TestNetherlandsCalibration2025:
    """NL EmployeeSalary + SelfEmployedIncome vs statutory derivation, 2025.

    Employee reference: IB = three-bracket Box 1 on gross (no employee
    deductions) − AHK − arbeidskorting; no employee-side social contributions.
    SE reference: taxable = (winst − ZA €2,470)·(1 − 12.7 % MKB); IB as above on
    taxable; ZVW 5.26 % on min(taxable, €75,864) — ZVW base is belastbare winst.

    Sources (retrieved 2026-06-11):
      Box 1 2025: 35.82 % ≤ €38,441; 37.48 % to €76,817; 49.50 % above —
        Rijksoverheid "Belangrijkste wijzigingen belastingen 2025"
        (open.overheid.nl, dcbb490f-d406-4842-ac33-b5c397e19df0) and
        https://www.mkbservicedesk.nl/belastingen/inkomstenbelasting/belastingschijven-box-1
      AHK 2025: max €3,068, phase-out 6.337 % above €28,406 (nil at €76,817) —
        https://www.rijksoverheid.nl/onderwerpen/inkomstenbelasting/vraag-en-antwoord/wat-is-een-heffingskorting-en-welke-heffingskortingen-zijn-er
      Arbeidskorting 2025: 8.053 % to €12,169; +30.030 % to €26,288; +2.258 %
        to €43,071 (max €5,599); −6.51 % above; nil ≥ €129,078 —
        https://belastinghelden.nl/bruto-netto/heffingskortingen (worked
        examples), cross-checked https://www.vermetten.nl/nieuws/tarieven-heffingskortingen-en-bedragen-inkomstenbelasting-2025
      ZA €2,470 / MKB 12.7 %: same Rijksoverheid document.
      ZVW 2025 (aanslag): 5.26 %, max bijdrage-inkomen €75,864 — Belastingdienst,
        https://www.belastingdienst.nl/wps/wcm/connect/bldcontentnl/belastingdienst/prive/werk_en_inkomen/zorgverzekeringswet/veranderingen-bijdrage-zvw/percentages-zvw

    Tolerance ±2 % ∨ ±€40: covers whole-euro credit rounding and the
    loonheffing-vs-annual-assessment gap; it does NOT absorb the missing
    37.48 % bracket or the 2024-vintage credits (FND-NL-1/2/3).
    """

    @pytest.mark.parametrize(
        ("gross", "ref"),
        [
            _case(1800, 1728.58),
            _case(2500, 2293.73),
            _case(3500, 2889.81),
            _case(5000, 3642.73),
            _case(8000, 5042.06),
            _case(15000, 8397.63),
        ],
    )
    def test_employee_net(self, gross: float, ref: float) -> None:
        _assert_within_tolerance(nl.compute_net_monthly, gross, "EmployeeSalary", ref)

    @pytest.mark.parametrize(
        ("gross", "ref"),
        [
            _case(2500, 2311.49),
            _case(3500, 2992.51),
            _case(5000, 3832.60),
            _case(8000, 5379.23),
        ],
    )
    def test_self_employed_net(self, gross: float, ref: float) -> None:
        _assert_within_tolerance(
            nl.compute_net_monthly, gross, "SelfEmployedIncome", ref
        )


# ═════════════════════════════════════════════════════════════════════════════
@pytest.mark.external_calibration
class TestGermanyEmployeeCalibration2025:
    """DE EmployeeSalary vs published 2025 gross→net table (Steuerklasse 1).

    Reference values 1,800–5,000 are EXTERNAL published values from
    netto-brutto-rechner.net (computed per the official BMF Programmablaufplan
    2025), rows: Steuerklasse 1, "Keine Kinderfreibeträge", 0 % Kirchensteuer,
    KV Zusatzbeitrag 2.5 % (2025 statutory average), PV without childless
    surcharge. URLs (all retrieved 2026-06-11):
      https://netto-brutto-rechner.net/Steuerklasse1/1800/  → €1,378.95
      https://netto-brutto-rechner.net/Steuerklasse1/2500/  → €1,777.42
      https://netto-brutto-rechner.net/Steuerklasse1/3500/  → €2,345.09
      https://netto-brutto-rechner.net/Steuerklasse1/5000/  → €3,144.92
    8,000 / 15,000: no published 2025 row was available; values derived from
    statute (§32a EStG i.d.F. JStG 2024/StFeG: GFB €12,096, zone 3 to €68,480,
    42 % zone offset 10,911.92; SolZ-Freigrenze 2025 €19,950; SV 2025: KV 8.55 %
    + PV 1.8 % capped €66,150; RV 9.3 % + AV 1.3 % capped €96,600).  The
    derivation reproduces the four published points within +€2.3…+€4.6/month.

    Tolerance ±2 % ∨ ±€40: covers (a) the ≤€5/mo derivation residual,
    (b) monthly Lohnsteuer-table vs annual-assessment rounding, (c) the
    Vorsorgepauschale-vs-actual-SV deduction gap the engine simplifies away.
    NOTE: at €1,800 the statutory Übergangsbereich (midijob ≤ €2,000/mo)
    reduces employee SV; the engine does not model it, and currently passes
    there only because its stale (too-low) SV rates offset — FND-DE-2.
    """

    @pytest.mark.parametrize(
        ("gross", "ref"),
        [
            _case(1800, 1378.95),
            _case(2500, 1777.42),
            _case(3500, 2345.09),
            _case(5000, 3144.92),
            _case(8000, 4704.48),
            _case(15000, 8520.33),
        ],
    )
    def test_employee_net(self, gross: float, ref: float) -> None:
        _assert_within_tolerance(de.compute_net_monthly, gross, "EmployeeSalary", ref)


# ═════════════════════════════════════════════════════════════════════════════
@pytest.mark.external_calibration
class TestFranceEmployeeCalibration2025:
    """FR EmployeeSalary vs statutory derivation, revenus 2024 / IR 2025.

    Reference: cotisations two-tier at the PASS (total 20.980 %/19.790 %,
    deductible 18.131 %/16.941 % — engine's own URSSAF/AGIRC-ARRCO component
    decomposition was independently re-summed and confirmed); 10 % frais
    professionnels (min €495 / cap €14,426); barème €11,497/€29,315/€83,823/
    €180,294 @ 0/11/30/41/45 %; décote = €889 − 45.25 %·IR when IR < €1,965.

    Sources (retrieved 2026-06-11):
      Décote revenus 2024: BOFiP BOI-IR-LIQ-20-20-30 (2025-04-14),
        https://bofip.impots.gouv.fr/bofip/2495-PGP.html/identifiant=BOI-IR-LIQ-20-20-30-20250414
      Barème/PASS: engine docstring values cross-checked against
        https://www.legifiscal.fr/actualites-fiscales/4102-ir-bareme-2024-quotient-familial-decote.html
        (Loi de finances 2025, +1.8 % indexation) — CONFIRMED CORRECT.

    Tolerance ±2 % ∨ ±€40: covers PAS withholding-vs-assessment rounding.
    Engine matches the derivation to the cent for €3,500+ (parameters are
    right); the only breach is at €1,800 where the missing décote zeroes the
    real IR — FND-FR-1 (−€40.50, a knife-edge breach of the €40 bound).
    """

    @pytest.mark.parametrize(
        ("gross", "ref"),
        [
            _case(1800, 1422.36),
            _case(2500, 1908.35),
            _case(3500, 2561.58),
            _case(5000, 3424.65),
            _case(8000, 5158.17),
            _case(15000, 8726.62),
        ],
    )
    def test_employee_net(self, gross: float, ref: float) -> None:
        _assert_within_tolerance(fr.compute_net_monthly, gross, "EmployeeSalary", ref)


# ═════════════════════════════════════════════════════════════════════════════
@pytest.mark.external_calibration
class TestLuxembourgEmployeeCalibration2025:
    """LU EmployeeSalary vs statutory derivation, 2025, tax class 1.

    Reference: CSS 12.45 % (pension+sickness 11.05 % capped at 5×SSM×12 ≈
    €158,267 with SSM Jan-2025 €2,637.79; dependency 1.4 % uncapped); taxable =
    gross − CSS − €540 frais d'obtention forfait − €480 dépenses spéciales
    forfait; ACD barème 2025 class 1 (0 % to €13,230 … 42 % above €234,870);
    +7 % fonds pour l'emploi (9 % when taxable > €150,000, class 1).

    Sources (retrieved 2026-06-11):
      Barème 2025: ACD (official), https://impotsdirects.public.lu/fr/az/t/tarif_pers.html
        ("tarif de base applicable à partir de l'année d'imposition 2025"),
        landing page https://impotsdirects.public.lu/fr/baremes.html confirms
        "la dernière adaptation tarifaire est celle en vigueur à partir du
        1er janvier 2025".
      Income points start at €2,700 ≈ SSM (full-time gross below the social
      minimum wage is not a meaningful LU salary point).

    Known reference bias: the dependency-insurance abattement (¼ SSM/month) is
    not modelled here, so the reference understates net by ≈ €9/month — inside
    tolerance and conservative (it shrinks, not inflates, observed deltas).

    Tolerance ±2 % ∨ ±€40: covers the abattement bias, the May-2025 SSM
    indexation (ceiling timing), and barème rounding to the euro.  It does NOT
    absorb the pre-2024 bracket table or the unsupported 25 %/€2,970
    professional-deduction model — FND-LU-1/2.
    """

    @pytest.mark.parametrize(
        ("gross", "ref"),
        [
            _case(2700, 2225.54),
            _case(3500, 2781.32),
            _case(5000, 3674.43),
            _case(6500, 4442.47),
            _case(8000, 5207.70),
            _case(15000, 8774.73),
        ],
    )
    def test_employee_net(self, gross: float, ref: float) -> None:
        _assert_within_tolerance(lu.compute_net_monthly, gross, "EmployeeSalary", ref)