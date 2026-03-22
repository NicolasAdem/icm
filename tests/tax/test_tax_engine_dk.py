"""
test_tax_engine_dk.py
Unit tests for the Danish Tax Engine (AJ 2025 — income year 2024).

Run with:
    python -m pytest icm/tests/test_tax_engine_dk.py -v

Coverage:
    TestSpecSuccessCriteria  — EmployeeSalary spec-mandated plausibility ranges (DKK)
    TestEdgeCases            — boundary conditions (zero, negative, floor, monotone)
    TestTypeGuard            — unsupported income types raise ValueError
    TestBreakdown            — breakdown() internal consistency
    TestPITBrackets          — _apply_pit_brackets() at every boundary
    TestGoldenValues         — deterministic golden values for EmployeeSalary (DKK)
    TestCivilServant         — CivilServant implementation (4 tests)
    TestSelfEmployedIncome   — SelfEmployedIncome implementation (4 tests)

Currency note:
    All gross / net amounts are in Danish Kroner (DKK).
    The EUR reference amounts used in the ICM spec translate approximately as:
        EUR 2,000 ≈ DKK 15,000   (@ ~7.46 DKK/EUR, AJ 2025 reference rate)
        EUR 3,500 ≈ DKK 26,000
        EUR 5,000 ≈ DKK 37,300
        EUR 8,000 ≈ DKK 59,680

Architecture note — income type equivalence in Denmark:
    Unlike Belgium, Denmark applies a flat 8 % AM-bidrag to all three income
    types, and the same beskæftigelsesfradrag applies to both employees and the
    self-employed under Ligningsloven § 9J.  Therefore compute_net_monthly
    produces identical results for EmployeeSalary, CivilServant, and
    SelfEmployedIncome at the same gross.  The tests in TestSelfEmployedIncome
    verify this equality and document it as an accurate property of the Danish
    system, not a defect.

All test amounts use fraction_of_time=1.0 unless noted.
"""

import pytest
from icm.backend.engines.tax.tax_engine_dk import compute_net_monthly, breakdown, _apply_pit_brackets


# ─────────────────────────────────────────────────────────────────────────────
# 1. Core success-criteria tests (spec-mandated plausibility ranges)
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """Must pass to satisfy ICM Danish expansion acceptance criteria."""

    def test_15000_in_range(self):
        """DKK 15,000/month gross (≈ EUR 2,000) — net must be in [10,000; 13,500]."""
        net = compute_net_monthly(15_000.0, "EmployeeSalary", 1.0)
        assert 10_000.0 <= net <= 13_500.0, (
            f"Expected net in [10,000; 13,500], got {net}"
        )

    def test_37300_in_range(self):
        """DKK 37,300/month gross (≈ EUR 5,000) — net must be in [21,000; 28,000]."""
        net = compute_net_monthly(37_300.0, "EmployeeSalary", 1.0)
        assert 21_000.0 <= net <= 28_000.0, (
            f"Expected net in [21,000; 28,000], got {net}"
        )

    def test_low_income_8000(self):
        """DKK 8,000/month gross — net must exceed the 33 % floor."""
        net = compute_net_monthly(8_000.0, "EmployeeSalary", 1.0)
        assert net >= 8_000.0 * 0.33, "Net fell below the 33 % floor"
        assert net <= 8_000.0, "Net cannot exceed gross"

    def test_high_income_59680(self):
        """DKK 59,680/month gross (≈ EUR 8,000) — net must reflect meaningful taxation."""
        net = compute_net_monthly(59_680.0, "EmployeeSalary", 1.0)
        assert 28_000.0 <= net <= 46_000.0, (
            f"DKK 59,680 gross — net {net} outside plausible range [28,000; 46,000]"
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
        assert compute_net_monthly(-500.0, "EmployeeSalary", 1.0) == 0.0

    def test_floor_clamp_tiny_income(self):
        """For very low gross, net must be at least 33 % of gross."""
        gross = 500.0
        net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
        assert net >= gross * 0.33 - 0.01  # 0.01 DKK rounding tolerance

    def test_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross income."""
        for gross in [5_000.0, 15_000.0, 26_000.0, 37_300.0, 59_680.0, 100_000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net <= gross + 0.01, f"Net {net} exceeds gross {gross}"

    def test_monotonically_increasing_net(self):
        """Higher gross must always produce higher or equal net."""
        prev_net = 0.0
        for gross in [8_000.0, 15_000.0, 20_000.0, 26_000.0, 37_300.0, 53_342.0, 59_680.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net >= prev_net - 0.01, (
                f"Net {net} < previous net {prev_net} (gross={gross})"
            )
            prev_net = net

    def test_fraction_of_time_half(self):
        """Half-time DKK 30,000 must equal full-time DKK 15,000 (same effective gross)."""
        net_half = compute_net_monthly(30_000.0, "EmployeeSalary", 0.5)
        net_full = compute_net_monthly(15_000.0, "EmployeeSalary", 1.0)
        assert net_half == net_full, (
            f"half-time 30k ({net_half}) != full-time 15k ({net_full})"
        )

    def test_fraction_of_time_zero(self):
        """fraction_of_time=0.0 must return 0.0 (zero effective income)."""
        assert compute_net_monthly(30_000.0, "EmployeeSalary", 0.0) == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 3. Unsupported income type guard
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_rent_income_raises(self):
        """Non-supported income types must raise ValueError."""
        with pytest.raises(ValueError, match="tax_engine_dk only handles"):
            compute_net_monthly(20_000.0, "RentIncome", 1.0)

    def test_capital_income_raises(self):
        """CapitalIncome is not supported — must raise ValueError."""
        with pytest.raises(ValueError):
            compute_net_monthly(30_000.0, "CapitalIncome", 1.0)

    def test_case_insensitive_employee_salary(self):
        """Income type matching must be case-insensitive for EmployeeSalary."""
        net_lower = compute_net_monthly(15_000.0, "employeesalary", 1.0)
        net_upper = compute_net_monthly(15_000.0, "EMPLOYEESALARY", 1.0)
        net_mixed = compute_net_monthly(15_000.0, "EmployeeSalary", 1.0)
        assert net_lower == net_upper == net_mixed

    def test_case_insensitive_civil_servant(self):
        """Case-insensitive matching must also apply to CivilServant."""
        net_lower = compute_net_monthly(26_000.0, "civilservant", 1.0)
        net_upper = compute_net_monthly(26_000.0, "CIVILSERVANT", 1.0)
        net_mixed = compute_net_monthly(26_000.0, "CivilServant", 1.0)
        assert net_lower == net_upper == net_mixed

    def test_case_insensitive_self_employed(self):
        """Case-insensitive matching must also apply to SelfEmployedIncome."""
        net_lower = compute_net_monthly(37_300.0, "selfemployedincome", 1.0)
        net_mixed = compute_net_monthly(37_300.0, "SelfEmployedIncome", 1.0)
        assert net_lower == net_mixed


# ─────────────────────────────────────────────────────────────────────────────
# 4. Breakdown helper internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_26000_consistency(self):
        """breakdown() must return a net_monthly consistent with compute_net_monthly()."""
        b = breakdown(26_000.0)
        expected_net = compute_net_monthly(26_000.0, "EmployeeSalary", 1.0)
        assert b["net_monthly"] == expected_net

    def test_breakdown_fields_present(self):
        """All mandatory breakdown keys must be present."""
        required_keys = {
            "gross_monthly", "am_bidrag_monthly", "personal_income_annual",
            "employment_deduction", "personfradrag", "net_taxable",
            "annual_tax", "monthly_tax", "net_monthly", "effective_rate_pct",
        }
        b = breakdown(26_000.0)
        assert required_keys.issubset(b.keys())

    def test_breakdown_am_bidrag_rate(self):
        """AM-bidrag must be exactly 8 % of gross for EmployeeSalary."""
        b = breakdown(30_000.0)
        expected_am = round(30_000.0 * 0.08, 2)
        assert abs(b["am_bidrag_monthly"] - expected_am) < 0.01

    def test_breakdown_employment_deduction_capped(self):
        """Beskæftigelsesfradrag must be at the DKK 45,600 cap for high incomes."""
        b = breakdown(59_680.0)
        assert b["employment_deduction"] == 45_600.0

    def test_breakdown_employment_deduction_below_cap(self):
        """For lower incomes the deduction is 10.65 % of PI without hitting the cap."""
        b = breakdown(15_000.0)
        assert b["employment_deduction"] < 45_600.0
        # PI at 15,000/month = 15,000 * 12 * 0.92 = 165,600
        expected_ded = round(165_600.0 * 0.1065, 2)
        assert abs(b["employment_deduction"] - expected_ded) < 0.02

    def test_breakdown_personal_income_equals_gross_minus_am(self):
        """personal_income_annual must equal annual gross minus annual AM-bidrag."""
        gross = 26_000.0
        b = breakdown(gross)
        expected_pi = round(gross * 12 * (1.0 - 0.08), 2)
        assert abs(b["personal_income_annual"] - expected_pi) < 0.01

    def test_breakdown_zero_gross(self):
        """Zero gross must return all-zero breakdown without error."""
        b = breakdown(0.0)
        assert b["net_monthly"] == 0.0
        assert b["annual_tax"] == 0.0
        assert b["am_bidrag_monthly"] == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 5. PIT bracket schedule unit tests
# ─────────────────────────────────────────────────────────────────────────────

class TestPITBrackets:
    """
    Denmark has two effective brackets (AJ 2025):
      Bracket 1  DKK 0 – 493,600:   bundskat + kommuneskat = 37.077 %
      Bracket 2  > DKK 493,600:     capped at skatteloft   = 52.07 %

    The net-taxable threshold for the second bracket derives from:
        588,900 (PI topskat threshold) − 45,600 (employment deduction cap)
        − 49,700 (personfradrag) = 493,600
    """

    def test_zero_taxable(self):
        assert _apply_pit_brackets(0.0) == 0.0

    def test_negative_taxable(self):
        """Negative net taxable must return 0, not a refund."""
        assert _apply_pit_brackets(-10_000.0) == 0.0

    def test_fully_within_first_bracket(self):
        """DKK 100,000 — entirely within the 37.077 % band."""
        expected = 100_000.0 * 0.37077
        assert abs(_apply_pit_brackets(100_000.0) - expected) < 0.01

    def test_at_first_bracket_boundary(self):
        """Exactly DKK 493,600 — only the 37.077 % bracket applies (AJ 2025)."""
        expected = 493_600.0 * 0.37077            # = 183,012.072
        assert abs(_apply_pit_brackets(493_600.0) - expected) < 0.01

    def test_one_dkk_above_bracket_boundary(self):
        """DKK 493,601 — the top DKK 1 is taxed at 52.07 %."""
        expected = 493_600.0 * 0.37077 + 1.0 * 0.5207
        assert abs(_apply_pit_brackets(493_601.0) - expected) < 0.01

    def test_spans_both_brackets(self):
        """DKK 600,000 — spans the 37.077 % and 52.07 % brackets (AJ 2025)."""
        expected = (
            493_600.0 * 0.37077
            + (600_000.0 - 493_600.0) * 0.5207
        )
        assert abs(_apply_pit_brackets(600_000.0) - expected) < 0.01

    def test_large_income_bracket_split(self):
        """DKK 1,000,000 — second bracket accounts for the bulk of the tax."""
        expected = (
            493_600.0 * 0.37077
            + (1_000_000.0 - 493_600.0) * 0.5207
        )
        assert abs(_apply_pit_brackets(1_000_000.0) - expected) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 6. Golden values — EmployeeSalary (deterministic regression anchors)
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values for the AJ 2025 Danish tax parameters.
    Computation trace for DKK 26,000/month:
        Annual gross:           312,000  DKK
        AM-bidrag (8 %):         24,960  DKK  → PI = 287,040
        Employment deduction:    30,570  DKK  (287,040 × 10.65 %, below cap)
        Personfradrag:           49,700  DKK
        Net taxable:            206,770  DKK  (287,040 − 30,570 − 49,700)
        Annual PIT (37.077 %):   76,664  DKK
        Net annual:             210,376  DKK  (312,000 − 24,960 − 76,664)
        Net monthly:             17,531.32 DKK
        Effective deduction:      32.57 %

    These values must remain stable across all future refactors.
    """

    def test_15000_golden(self):
        """DKK 15,000 gross/month (≈ EUR 2,000) → net DKK 10,763.90 (AJ 2025)."""
        net = compute_net_monthly(15_000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(10_763.90, abs=0.02)

    def test_26000_golden(self):
        """DKK 26,000 gross/month (≈ EUR 3,500) → net DKK 17,531.32 (AJ 2025)."""
        net = compute_net_monthly(26_000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(17_531.32, abs=0.02)

    def test_37300_golden(self):
        """DKK 37,300 gross/month (≈ EUR 5,000) → net DKK 24,483.30 (AJ 2025)."""
        net = compute_net_monthly(37_300.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(24_483.30, abs=0.02)

    def test_59680_golden(self):
        """DKK 59,680 gross/month (≈ EUR 8,000) → net DKK 36,618.60 (AJ 2025).
        Topskat applies: PI = DKK 658,867 > threshold DKK 588,900."""
        net = compute_net_monthly(59_680.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(36_618.60, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 7. CivilServant (4 tests)
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    Danish civil servants (offentligt ansatte / tjenestemænd) pay AM-bidrag at the
    same flat 8 % rate as private-sector employees and are subject to the same
    beskæftigelsesfradrag, personfradrag, and PIT bracket schedule.  Their
    tjenestemandspension (civil-service pension) is an employer-funded scheme and
    does not affect the employee's gross-to-net computation modelled here.
    Accordingly, CivilServant and EmployeeSalary yield identical net values.
    """

    def test_civil_servant_in_plausible_range(self):
        """DKK 26,000 gross — net must be in a plausible range for a civil servant."""
        net = compute_net_monthly(26_000.0, "CivilServant", 1.0)
        assert 15_000.0 <= net <= 22_000.0, (
            f"CivilServant DKK 26,000 gross — net {net} outside [15,000; 22,000]"
        )

    def test_civil_servant_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross for civil servants."""
        for gross in [15_000.0, 26_000.0, 37_300.0, 59_680.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net <= gross + 0.01, (
                f"CivilServant net {net} exceeds gross {gross}"
            )

    def test_civil_servant_monotone(self):
        """Higher gross must produce higher or equal net for civil servants."""
        prev = 0.0
        for gross in [8_000.0, 15_000.0, 26_000.0, 37_300.0, 59_680.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net >= prev - 0.01, (
                f"CivilServant net {net} < previous net {prev} (gross={gross})"
            )
            prev = net

    def test_civil_servant_golden_26000(self):
        """DKK 26,000 gross/month → net DKK 17,531.32 (AJ 2025).
        Identical to EmployeeSalary: same AM-bidrag rate and PIT treatment in Denmark."""
        net = compute_net_monthly(26_000.0, "CivilServant", 1.0)
        assert net == pytest.approx(17_531.32, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 8. SelfEmployedIncome (4 tests)
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    Danish self-employed persons (selvstændigt erhvervsdrivende) pay AM-bidrag at
    the same flat 8 % rate as employees (Arbejdsmarkedsbidragloven § 5, stk. 1) and
    are entitled to the same beskæftigelsesfradrag on earned income under
    Ligningsloven § 9J.  As a result, the gross-to-net computation for
    SelfEmployedIncome is identical to EmployeeSalary in this engine.

    This design correctly reflects the AJ 2025 Danish tax system.  It differs from
    the Belgian engine where SE social contributions (20.5 %) substantially exceed
    the employee rate (13.07 %), producing materially lower SE net income.
    Advanced SE tax regimes (virksomhedsskatteordningen, kapitalafkastordningen)
    are not modelled here.
    """

    def test_self_employed_in_plausible_range(self):
        """DKK 37,300 gross — net must be in a plausible range for a self-employed person."""
        net = compute_net_monthly(37_300.0, "SelfEmployedIncome", 1.0)
        assert 20_000.0 <= net <= 30_000.0, (
            f"SelfEmployed DKK 37,300 gross — net {net} outside [20,000; 30,000]"
        )

    def test_self_employed_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross for the self-employed."""
        for gross in [15_000.0, 26_000.0, 37_300.0, 59_680.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net <= gross + 0.01, (
                f"SelfEmployed net {net} exceeds gross {gross}"
            )

    def test_self_employed_equals_employee(self):
        """
        Denmark-specific: SE net must equal EmployeeSalary net at the same gross.

        Both income types pay AM-bidrag at 8 % and receive the same
        beskæftigelsesfradrag.  This equality is an accurate feature of the
        Danish tax system (AJ 2025) — contrast with Belgium where SE < Employee.
        """
        for gross in [15_000.0, 26_000.0, 37_300.0, 59_680.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se == net_emp, (
                f"At DKK {gross}: SelfEmployed net {net_se} should equal "
                f"EmployeeSalary net {net_emp} (Denmark AJ 2025)"
            )

    def test_self_employed_golden_37300(self):
        """DKK 37,300 gross/month (≈ EUR 5,000) → net DKK 24,483.30 (AJ 2025)."""
        net = compute_net_monthly(37_300.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(24_483.30, abs=0.02)