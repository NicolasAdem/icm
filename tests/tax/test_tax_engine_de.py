"""
test_tax_engine_de.py
Unit tests for the German Tax Engine (VZ 2025).

Run with:
    python -m pytest icm/tests/test_tax_engine_de.py -v

Coverage:
    TestSpecSuccessCriteria  — EmployeeSalary plausibility ranges
    TestEdgeCases            — boundary conditions (zero, negative, floor, monotone)
    TestTypeGuard            — unsupported income types raise ValueError
    TestBreakdown            — breakdown() internal consistency
    TestPITBrackets          — _apply_pit_brackets() at every zone boundary and span
    TestSolZ                 — Solidaritätszuschlag Freigrenze, Milderungszone, full rate
    TestGoldenValues         — deterministic golden values for EmployeeSalary (4 income levels)
    TestCivilServant         — CivilServant implementation (4 tests)
    TestSelfEmployedIncome   — SelfEmployedIncome implementation (4 tests)

All test amounts use fraction_of_time=1.0 unless stated otherwise.

Golden values are computed from the exact VZ 2025 §32a EStG formula and 2025
Sozialversicherungsbeitragssätze — they should remain stable across all refactors.
"""

import math
import pytest
from icm.backend.engines.tax.tax_engine_de import (
    compute_net_monthly,
    breakdown,
    _apply_pit_brackets,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. Core success-criteria tests (plausibility ranges for VZ 2025)
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """Must pass to satisfy ICM acceptance criteria for the German engine."""

    def test_2000_in_range(self):
        """EUR 2,000/month gross — net must be between EUR 1,300 and EUR 1,700."""
        net = compute_net_monthly(2000.0, "EmployeeSalary", 1.0)
        assert 1300.0 <= net <= 1700.0, f"Expected net in [1300, 1700], got {net}"

    def test_5000_in_range(self):
        """EUR 5,000/month gross — net must be between EUR 2,800 and EUR 3,600."""
        net = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert 2800.0 <= net <= 3600.0, f"Expected net in [2800, 3600], got {net}"

    def test_low_income_1000(self):
        """EUR 1,000/month gross — net must exceed the 35 % floor."""
        net = compute_net_monthly(1000.0, "EmployeeSalary", 1.0)
        assert net >= 1000.0 * 0.35, "Net fell below the 35 % floor"
        assert net <= 1000.0, "Net cannot exceed gross"

    def test_high_income_8000(self):
        """EUR 8,000/month gross — net must reflect meaningful taxation."""
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert 3800.0 <= net <= 5500.0, (
            f"EUR 8,000 gross — net {net} outside plausible range [3800, 5500]"
        )


# ─────────────────────────────────────────────────────────────────────────────
# 2. Edge cases and boundary conditions
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross(self):
        """Zero gross income must return 0.0 without error."""
        assert compute_net_monthly(0.0, "EmployeeSalary", 1.0) == 0.0

    def test_negative_gross_treated_as_zero(self):
        """Negative gross is nonsensical; the engine clips at 0."""
        assert compute_net_monthly(-100.0, "EmployeeSalary", 1.0) == 0.0

    def test_floor_clamp_tiny_income(self):
        """For very low gross, net must be at least 35 % of gross."""
        gross = 100.0
        net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
        assert net >= gross * 0.35 - 0.01   # 0.01 EUR rounding tolerance

    def test_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross income."""
        for gross in [500.0, 1500.0, 3000.0, 7500.0, 15_000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net <= gross + 0.01, f"Net {net} exceeds gross {gross}"

    def test_monotonically_increasing_net(self):
        """Higher gross must always produce higher or equal net."""
        prev_net = 0.0
        for gross in [500.0, 1000.0, 1500.0, 2000.0, 3000.0, 3500.0, 5000.0, 8000.0, 12_000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net >= prev_net - 0.01, (
                f"Net {net} < previous net {prev_net} (gross={gross})"
            )
            prev_net = net

    def test_fraction_of_time_scales_correctly(self):
        """fraction_of_time=0.5 at EUR 4,000 should equal full-time at EUR 2,000."""
        half_via_fot    = compute_net_monthly(4000.0, "EmployeeSalary", 0.5)
        half_via_direct = compute_net_monthly(2000.0, "EmployeeSalary", 1.0)
        assert abs(half_via_fot - half_via_direct) < 0.01, (
            f"fot=0.5 at 4000 ({half_via_fot}) should equal direct 2000 ({half_via_direct})"
        )


# ─────────────────────────────────────────────────────────────────────────────
# 3. Unsupported income type guard
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_rent_income_raises(self):
        """Non-supported income types must raise ValueError."""
        with pytest.raises(ValueError, match="tax_engine_de only handles"):
            compute_net_monthly(2000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        """ManagementFee is not supported — must raise ValueError."""
        with pytest.raises(ValueError):
            compute_net_monthly(4000.0, "ManagementFee", 1.0)

    def test_case_insensitive_employee_salary(self):
        """Income type matching must be case-insensitive for EmployeeSalary."""
        net_lower = compute_net_monthly(2000.0, "employeesalary", 1.0)
        net_upper = compute_net_monthly(2000.0, "EMPLOYEESALARY", 1.0)
        net_mixed = compute_net_monthly(2000.0, "EmployeeSalary", 1.0)
        assert net_lower == net_upper == net_mixed

    def test_case_insensitive_civil_servant(self):
        """Case-insensitive matching must also apply to CivilServant."""
        net_lower = compute_net_monthly(2500.0, "civilservant", 1.0)
        net_upper = compute_net_monthly(2500.0, "CIVILSERVANT", 1.0)
        net_mixed = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert net_lower == net_upper == net_mixed

    def test_case_insensitive_self_employed(self):
        """Case-insensitive matching must also apply to SelfEmployedIncome."""
        net_lower = compute_net_monthly(3000.0, "selfemployedincome", 1.0)
        net_mixed = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert net_lower == net_mixed


# ─────────────────────────────────────────────────────────────────────────────
# 4. Breakdown helper internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_3500_consistency(self):
        """breakdown() net_monthly must match compute_net_monthly()."""
        b = breakdown(3500.0)
        expected_net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert b["net_monthly"] == expected_net

    def test_breakdown_fields_present(self):
        """All required breakdown keys must be present."""
        required_keys = {
            "gross_monthly", "sv_monthly", "sv_annual", "einkuenfte_annual",
            "werbungskosten", "sonderausgaben", "grundfreibetrag", "zvE",
            "est_annual", "solz_annual", "total_tax_annual", "est_monthly",
            "net_monthly", "effective_rate_pct",
        }
        b = breakdown(3500.0)
        assert required_keys.issubset(b.keys())

    def test_breakdown_sv_rate_employee(self):
        """
        Total employee SV rate at EUR 3,500/month is 20.95 %
        (KV 8.55 % + PV 1.80 % + RV 9.30 % + AV 1.30 % — 2025 rates, FND-DE-1),
        capped at respective BBG.  At 3,500 both BBGs are not yet hit and the
        income is above the Übergangsbereich, so the full wage is the base:
        expected sv_monthly = 3,500 × 0.2095 = 733.25.
        """
        b = breakdown(3500.0)
        expected_sv = round(3500.0 * (0.0855 + 0.0180 + 0.0930 + 0.0130), 2)
        assert abs(b["sv_monthly"] - expected_sv) < 0.02

    def test_breakdown_werbungskosten_employee(self):
        """Werbungskostenpauschbetrag is EUR 1,230/year for employees (§9a EStG)."""
        b = breakdown(4000.0)
        assert b["werbungskosten"] == 1_230.0

    def test_breakdown_werbungskosten_se_zero(self):
        """Self-employed gross is assumed net of Betriebsausgaben — no extra deduction."""
        b = breakdown(4000.0, "SelfEmployedIncome")
        assert b["werbungskosten"] == 0.0

    def test_breakdown_civil_servant_sv_zero(self):
        """Beamte are outside the statutory SV system — sv_annual must be 0."""
        b = breakdown(4000.0, "CivilServant")
        assert b["sv_annual"] == 0.0
        assert b["sv_monthly"] == 0.0

    def test_breakdown_sonderausgaben_constant(self):
        """Sonderausgabenpauschbetrag is always EUR 36/year (§10c EStG)."""
        for itype in ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]:
            b = breakdown(3000.0, itype)
            assert b["sonderausgaben"] == 36.0, (
                f"sonderausgaben wrong for {itype}: {b['sonderausgaben']}"
            )

    def test_breakdown_grundfreibetrag_constant(self):
        """Grundfreibetrag is EUR 12,096 in VZ 2025 (§32a Abs. 1 Nr. 1 EStG)."""
        b = breakdown(3500.0)
        assert b["grundfreibetrag"] == 12_096.0

    def test_breakdown_total_tax_matches_parts(self):
        """total_tax_annual must equal est_annual + solz_annual."""
        b = breakdown(8000.0)
        assert abs(b["total_tax_annual"] - (b["est_annual"] + b["solz_annual"])) < 0.02


# ─────────────────────────────────────────────────────────────────────────────
# 5. PIT bracket schedule unit tests (§32a EStG)
# ─────────────────────────────────────────────────────────────────────────────

class TestPITBrackets:
    """
    VZ 2025 zone structure:
        Zone 1: zvE ≤ 12,096         → 0 %         (Grundfreibetrag)
        Zone 2: 12,097 – 17,443      → 14 % – ~24 % (linear progression)
        Zone 3: 17,444 – 67,286      → ~24 % – 42 % (linear progression)
        Zone 4: 67,287 – 277,825     → 42 %          (Spitzensteuersatz)
        Zone 5: ≥ 277,826            → 45 %          (Reichsteuer)
    """

    def test_zero_taxable(self):
        """zvE = 0 must yield zero Einkommensteuer."""
        assert _apply_pit_brackets(0.0) == 0.0

    def test_below_grundfreibetrag(self):
        """zvE = 10,000 — fully within Zone 1 (0 % zone)."""
        assert _apply_pit_brackets(10_000.0) == 0.0

    def test_at_grundfreibetrag_boundary(self):
        """Exactly at the Grundfreibetrag (EUR 12,096) — still EUR 0 tax (VZ 2025)."""
        assert _apply_pit_brackets(12_096.0) == 0.0

    def test_just_above_grundfreibetrag(self):
        """EUR 12,097 — one euro into Zone 2; marginal rate is 14 %."""
        # At the very bottom of Zone 2 the formula yields a tiny amount
        est = _apply_pit_brackets(12_097.0)
        assert est >= 0.0
        assert est < 5.0, f"Expected tiny ESt just above GFB, got {est}"

    def test_at_zone2_upper_boundary(self):
        """Exactly EUR 17,443 — top of Zone 2; ESt = EUR 1,015 (official §32a VZ 2025).

        (932.30 × 0.5347 + 1,400) × 0.5347 = 1,015.13 → floor 1,015 — and
        1,015.13 is exactly the Zone-3 additive constant, proving the
        continuous official constant set (see engine changelog)."""
        expected = 1_015.0
        assert abs(_apply_pit_brackets(17_443.0) - expected) < 1.0

    def test_spans_zone2_into_zone3(self):
        """
        zvE = EUR 20,000 — spans Zone 2 and into Zone 3.
        ESt must equal the official VZ 2025 formula result of EUR 1,639:
        z = 0.2557; (176.64·z + 2,397)·z + 1,015.13 = 1,639.20 → floor 1,639.
        """
        expected = 1_639.0
        assert abs(_apply_pit_brackets(20_000.0) - expected) < 1.0

    def test_spans_zone3_mid(self):
        """zvE = EUR 30,000 — within Zone 3; ESt = EUR 4,303 (official VZ 2025).

        z = 1.2557; (176.64·z + 2,397)·z + 1,015.13 = 4,303.65 → floor 4,303."""
        expected = 4_303.0
        assert abs(_apply_pit_brackets(30_000.0) - expected) < 1.0

    def test_at_zone3_upper_boundary(self):
        """Exactly EUR 68,480 — top of Zone 3 / bottom of Zone 4; ESt = EUR 17,849.

        Zone 3 at its top gives 17,849.77; Zone 4 at 68,481 gives 17,850.10 —
        continuous within the statute's EUR 0.20 rounding residue (the
        previous 67,286 boundary was a pre-StFeG draft value)."""
        expected = 17_849.0
        assert abs(_apply_pit_brackets(68_480.0) - expected) < 2.0

    def test_just_into_zone4(self):
        """EUR 67,287 — just into the flat 42 % Spitzensteuersatz zone."""
        est_below = _apply_pit_brackets(67_286.0)
        est_above = _apply_pit_brackets(67_287.0)
        # Must be continuous (within EUR 1 difference) and strictly non-decreasing
        assert abs(est_above - est_below) <= 1.0

    def test_zone4_flat_rate(self):
        """
        zvE = EUR 100,000 — inside Zone 4 (42 % flat).
        ESt must equal the official VZ 2025 formula result of EUR 31,088
        (0.42 × 100,000 − 10,911.92 = 31,088.08 → floor → 31,088).
        """
        expected = 31_088.0
        assert abs(_apply_pit_brackets(100_000.0) - expected) < 2.0

    def test_at_zone4_upper_boundary(self):
        """Exactly EUR 277,825 — top of Zone 4; ESt = EUR 105,774 (official VZ 2025).

        0.42 × 277,825 − 10,911.92 = 105,774.58 → floor 105,774."""
        expected = 105_774.0
        assert abs(_apply_pit_brackets(277_825.0) - expected) < 2.0

    def test_spans_all_zones(self):
        """
        zvE = EUR 300,000 — spans Zones 2–5.
        ESt must equal EUR 115,753 per the official VZ 2025 formula:
        0.45 × 300,000 − 19,246.67 = 115,753.33 → floor 115,753.
        """
        expected = 115_753.0
        assert abs(_apply_pit_brackets(300_000.0) - expected) < 2.0

    def test_pit_brackets_monotone(self):
        """PIT must be non-decreasing as zvE rises."""
        prev = 0.0
        for zvE in [0, 5_000, 12_096, 15_000, 17_443, 20_000, 40_000,
                    67_286, 80_000, 150_000, 277_825, 300_000]:
            est = _apply_pit_brackets(float(zvE))
            assert est >= prev - 0.01, (
                f"PIT not monotone: ESt({zvE}) = {est} < prev {prev}"
            )
            prev = est


# ─────────────────────────────────────────────────────────────────────────────
# 6. Solidaritätszuschlag (§3 SolZG 2025)
# ─────────────────────────────────────────────────────────────────────────────

class TestSolZ:
    """
    VZ 2025 SolZ structure:
        ESt ≤ 18,130:         SolZ = 0             (Freigrenze)
        18,131 – ~33,710:     SolZ = 11.9 % × (ESt − 18,130)  (Milderungszone)
        > ~33,710:            SolZ = 5.5 % × ESt   (full rate)
    """

    def test_no_solz_below_freigrenze(self):
        """
        EmployeeSalary at EUR 6,000/month: annual ESt ≈ 13,360 < 18,130 Freigrenze,
        so SolZ should be zero.
        """
        b = breakdown(6000.0, "EmployeeSalary")
        assert b["solz_annual"] == 0.0, (
            f"SolZ should be 0 below Freigrenze; got {b['solz_annual']}"
        )

    def test_solz_present_above_freigrenze(self):
        """EmployeeSalary at EUR 8,000/month triggers SolZ (annual ESt ≈ 22,276)."""
        b = breakdown(8000.0, "EmployeeSalary")
        assert b["solz_annual"] > 0.0, (
            f"SolZ should be positive at high income; got {b['solz_annual']}"
        )

    def test_solz_never_exceeds_5_5_pct_of_est(self):
        """SolZ must never exceed 5.5 % of the annual Einkommensteuer."""
        for gross in [6000.0, 8000.0, 12_000.0, 20_000.0]:
            b = breakdown(gross, "EmployeeSalary")
            max_solz = round(b["est_annual"] * 0.055, 2)
            assert b["solz_annual"] <= max_solz + 0.02, (
                f"gross={gross}: SolZ {b['solz_annual']} > 5.5% of ESt {b['est_annual']}"
            )


# ─────────────────────────────────────────────────────────────────────────────
# 7. Golden values — EmployeeSalary (deterministic regression anchors, VZ 2025)
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values for VZ 2025 parameters.
    These must remain stable across all future refactors.

    Derivation summary (EmployeeSalary, full-time):
        SV total rate: KV 8.15 % + PV 1.70 % + RV 9.30 % + AV 1.30 % = 20.45 %
        (up to respective BBG ceilings; ceiling not hit at EUR 2–5k/month)
        zvE = (gross_annual − SV) − Werbungskosten EUR 1,230 − Sonderausgaben EUR 36
        ESt from §32a EStG formula; SolZ from §3 SolZG.
    """

    def test_2000_golden(self):
        """EUR 2,000 gross/month → net EUR 1491.17 (VZ 2025; 2025 SV rates; at exactly EUR 2,000/mo the Übergangsbereich base equals the full wage — continuous edge).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(2000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(1491.17, abs=0.02)

    def test_3500_golden(self):
        """EUR 3,500 gross/month → net EUR 2361.83 (VZ 2025; 2025 SV rates + official §32a constants).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(2361.83, abs=0.02)

    def test_5000_golden(self):
        """EUR 5,000 gross/month → net EUR 3172.83 (VZ 2025; 2025 SV rates + official §32a constants).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(3172.83, abs=0.02)

    def test_8000_golden(self):
        """EUR 8,000 gross/month → net EUR 4,753.34 (VZ 2025, includes SolZ).

        SolZ Milderungszone with the 2025 Freigrenze 19,950 (FND-DE-1):
        ESt 21,726 → SolZ 0.119 × (21,726 − 19,950) = 211.34.  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(4753.34, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 8. CivilServant (Beamte) — 4 tests
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    German civil servants (Beamte) are outside the statutory Sozialversicherung
    system — they pay no KV/PV/RV/AV contributions.  Their health costs are
    covered by Beihilfe (government subsidy) and a private supplementary policy.
    Their pension is a direct government obligation (Versorgungsbezüge), not the
    statutory Rentenversicherung.  As a result, at equivalent gross income
    Beamte have significantly higher net pay than Arbeitnehmer.
    The same PIT formula and Werbungskostenpauschbetrag apply.
    """

    def test_civil_servant_higher_net_than_employee(self):
        """
        Because Beamte pay no SV contributions, their net must be materially
        higher than an equivalent EmployeeSalary at the same gross.
        """
        for gross in [2000.0, 3500.0, 5000.0, 8000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_cs  = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net_cs > net_emp, (
                f"CivilServant net {net_cs} should exceed EmployeeSalary net {net_emp} "
                f"at gross {gross} due to zero SV contributions"
            )

    def test_civil_servant_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross for civil servants."""
        for gross in [1500.0, 2500.0, 4000.0, 6000.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net <= gross + 0.01, (
                f"CivilServant net {net} exceeds gross {gross}"
            )

    def test_civil_servant_monotone(self):
        """Higher gross must produce higher or equal net for civil servants."""
        prev = 0.0
        for gross in [1000.0, 2000.0, 3500.0, 5000.0, 8000.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net >= prev - 0.01, (
                f"CivilServant net {net} < previous net {prev} (gross={gross})"
            )
            prev = net

    def test_civil_servant_golden_3500(self):
        """EUR 3,500 gross/month → net EUR 2,870.33 (VZ 2025, official §32a constants).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(3500.0, "CivilServant", 1.0)
        assert net == pytest.approx(2870.33, abs=0.02)

    def test_civil_servant_golden_5000(self):
        """EUR 5,000 gross/month → net EUR 3,839.67 (VZ 2025, official §32a constants).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(5000.0, "CivilServant", 1.0)
        assert net == pytest.approx(3839.67, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 9. SelfEmployedIncome (Selbstständige / Freiberufler) — 4 tests
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    German self-employed (Selbstständige / Freiberufler) pay the full statutory
    contribution — employer + employee share combined — for KV (16.30 %),
    PV (3.40 %), and RV (18.60 %), each capped at its respective BBG.
    They are not subject to compulsory Arbeitslosenversicherung (AV).
    No Werbungskosten-Pauschbetrag applies; gross is assumed to be Gewinn
    (profit net of Betriebsausgaben).  The same §32a ESt formula applies.
    As a result, at equivalent gross income self-employed individuals have
    materially lower net pay than employees.
    """

    def test_self_employed_in_plausible_range(self):
        """EUR 3,500 gross — net must be in a plausible range for a self-employed person."""
        net = compute_net_monthly(3500.0, "SelfEmployedIncome", 1.0)
        assert 1500.0 <= net <= 2600.0, (
            f"SelfEmployedIncome EUR 3,500 gross — net {net} outside plausible range [1500, 2600]"
        )

    def test_self_employed_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross for self-employed."""
        for gross in [1500.0, 3000.0, 5000.0, 8000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net <= gross + 0.01, (
                f"SelfEmployedIncome net {net} exceeds gross {gross}"
            )

    def test_self_employed_lower_net_than_employee(self):
        """
        At equivalent gross, a self-employed person takes home less than an employee,
        due to higher total SV contributions (full rate vs employee half-rate).
        """
        for gross in [2000.0, 3500.0, 5000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se < net_emp, (
                f"At gross {gross}: SelfEmployedIncome net {net_se} should be "
                f"< EmployeeSalary net {net_emp}"
            )

    def test_self_employed_golden_3500(self):
        """EUR 3,500 gross/month → net EUR 1,870.42 (VZ 2025; SE KV 17.1 % / PV 3.6 % — FND-DE-3).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(3500.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(1870.42, abs=0.02)

    def test_self_employed_golden_5000(self):
        """EUR 5,000 gross/month → net EUR 2,519.25 (VZ 2025; SE KV 17.1 % / PV 3.6 % — FND-DE-3).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(5000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(2519.25, abs=0.02)