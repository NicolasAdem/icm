"""
test_tax_engine_be.py
Unit tests for the Belgian Tax Engine (Enhancement 06 + Sprint B2).

Run with:
    python -m pytest icm/tests/test_tax_engine_be.py -v

Coverage:
    TestSpecSuccessCriteria  — EmployeeSalary spec-mandated ranges
    TestEdgeCases            — boundary conditions (zero, negative, floor, monotone)
    TestTypeGuard            — unsupported income types raise ValueError
    TestBreakdown            — breakdown() internal consistency
    TestPITBrackets          — _apply_pit_brackets() at every boundary
    TestGoldenValues         — deterministic golden values for EmployeeSalary
    TestCivilServant         — Sprint B2: CivilServant implementation (4 tests)
    TestSelfEmployedIncome   — Sprint B2: SelfEmployedIncome implementation (4 tests)

All test amounts are EmployeeSalary, fraction_of_time=1.0 unless noted.
"""

import pytest
from icm.backend.engines.tax.tax_engine_be import compute_net_monthly, breakdown, _apply_pit_brackets


# ─────────────────────────────────────────────────────────────────────────────
# 1. Core success-criteria tests (Enhancement 06 spec)
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """Must pass to satisfy Enhancement 06 acceptance criteria."""

    def test_2150_in_range(self):
        """EUR 2,150/month gross — net must be between EUR 1,650 and EUR 1,800.

        Band re-centred 2026-06: the original [1600, 1750] was calibrated
        around the pre-calibration engine; the statute-correct income-2025
        value is EUR 1,750.23 (externally validated derivation), which
        breached the old upper bound by EUR 0.23."""
        net = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
        assert 1650.0 <= net <= 1800.0, f"Expected net in [1650, 1800], got {net}"

    def test_5000_in_range(self):
        """EUR 5,000/month gross — net must be between EUR 3,000 and EUR 3,400."""
        net = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert 3000.0 <= net <= 3400.0, f"Expected net in [3000, 3400], got {net}"

    def test_low_income_1000(self):
        """EUR 1,000/month gross — net must exceed the 35 % floor."""
        net = compute_net_monthly(1000.0, "EmployeeSalary", 1.0)
        assert net >= 1000.0 * 0.35, "Net fell below the 35 % floor"
        assert net <= 1000.0, "Net cannot exceed gross"

    def test_high_income_8000(self):
        """EUR 8,000/month gross — net must reflect meaningful taxation."""
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert 3500.0 <= net <= 5500.0, (
            f"EUR 8,000 gross — net {net} outside plausible range [3500, 5500]"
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
        for gross in [500.0, 1500.0, 3000.0, 7500.0, 15000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net <= gross + 0.01, f"Net {net} exceeds gross {gross}"

    def test_monotonically_increasing_net(self):
        """Higher gross must always produce higher or equal net."""
        prev_net = 0.0
        for gross in [1000.0, 1500.0, 2000.0, 2150.0, 3000.0, 5000.0, 8000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net >= prev_net - 0.01, (
                f"Net {net} < previous net {prev_net} (gross={gross})"
            )
            prev_net = net


# ─────────────────────────────────────────────────────────────────────────────
# 3. Unsupported income type guard
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_rent_existing_raises(self):
        """Non-supported income types must raise ValueError."""
        with pytest.raises(ValueError, match="tax_engine_be only handles"):
            compute_net_monthly(2000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        """ManagementFee is not yet supported — must raise ValueError."""
        with pytest.raises(ValueError):
            compute_net_monthly(4000.0, "ManagementFee", 1.0)

    def test_case_insensitive_employee_salary(self):
        """Income type matching must be case-insensitive for EmployeeSalary."""
        net_lower = compute_net_monthly(2150.0, "employeesalary", 1.0)
        net_upper = compute_net_monthly(2150.0, "EMPLOYEESALARY", 1.0)
        net_mixed = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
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

    def test_breakdown_2150_consistency(self):
        """breakdown() must return a net_monthly consistent with compute_net_monthly()."""
        b = breakdown(2150.0)
        expected_net = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
        assert b["net_monthly"] == expected_net

    def test_breakdown_fields_present(self):
        required_keys = {
            "gross_monthly", "nsso_monthly", "annual_taxable", "prof_deduction",
            "personal_allowance", "net_taxable", "annual_tax", "monthly_tax",
            "net_monthly", "effective_rate_pct",
        }
        b = breakdown(2150.0)
        assert required_keys.issubset(b.keys())

    def test_breakdown_nsso_rate(self):
        """NSSO should be 13.07 % of gross for EmployeeSalary."""
        b = breakdown(4000.0)
        expected_nsso = round(4000.0 * 0.1307, 2)
        assert abs(b["nsso_monthly"] - expected_nsso) < 0.01

    def test_breakdown_prof_deduction_capped(self):
        """Professional expense deduction is capped at EUR 5,930 (income 2025; FND-BE-3)."""
        b = breakdown(5000.0)
        assert b["prof_deduction"] == 5930.0

    def test_breakdown_prof_deduction_below_cap(self):
        """For low incomes the deduction is 30 % of annual_taxable without hitting the cap."""
        b = breakdown(1500.0)
        assert b["prof_deduction"] < 5930.0
        assert abs(b["prof_deduction"] - b["annual_taxable"] * 0.30) < 0.02


# ─────────────────────────────────────────────────────────────────────────────
# 5. PIT bracket schedule unit tests
# ─────────────────────────────────────────────────────────────────────────────

class TestPITBrackets:

    def test_zero_taxable(self):
        assert _apply_pit_brackets(0.0) == 0.0

    def test_below_first_bracket(self):
        """Income fully within the 25 % bracket."""
        taxable = 10_000.0
        assert abs(_apply_pit_brackets(taxable) - 10_000.0 * 0.25) < 0.01

    def test_at_first_bracket_boundary(self):
        """Exactly EUR 16,310 — only the 25 % bracket applies (income 2025)."""
        expected = 16_310.0 * 0.25
        assert abs(_apply_pit_brackets(16_310.0) - expected) < 0.01

    def test_spans_two_brackets(self):
        """Income spanning the 25 % and 40 % brackets (income 2025)."""
        taxable = 20_000.0
        expected = (16_310.0 * 0.25) + ((20_000.0 - 16_310.0) * 0.40)
        assert abs(_apply_pit_brackets(taxable) - expected) < 0.01

    def test_spans_all_brackets(self):
        """Income spanning all four brackets (income 2025)."""
        taxable = 60_000.0
        expected = (
            16_310.0 * 0.25
            + (28_790.0 - 16_310.0) * 0.40
            + (49_840.0 - 28_790.0) * 0.45
            + (60_000.0 - 49_840.0) * 0.50
        )
        assert abs(_apply_pit_brackets(taxable) - expected) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 6. Golden values — EmployeeSalary (deterministic regression anchors)
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values for the 2025 Belgian tax parameters.
    These must remain stable across all future refactors.
    """

    def test_2150_golden(self):
        """EUR 2,150 gross/month → net EUR 1,750.23 (income 2025).

        Derivation: 25,800 − NSSO 3,372.06 = 22,427.94; forfait 5,930 →
        taxable 16,497.94; PIT 4,152.68 − credit 2,727.50 = 1,425.18;
        net (25,800 − 3,372.06 − 1,425.18)/12 = 1,750.23.  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(1750.23, abs=0.02)

    def test_5000_golden(self):
        """EUR 5,000 gross/month → net EUR 3,164.08 (income 2025).

        Equals the external calibration reference in
        test_tax_engine_validation.py to the cent.  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(3164.08, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 7. CivilServant — Sprint B2 (4 tests)
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    Belgian civil servants (ambtenaren / fonctionnaires) pay the same 13.07 %
    personal NSSO rate as private-sector employees and are subject to the same
    PIT brackets and professional expense deduction rules.
    """

    def test_civil_servant_in_plausible_range(self):
        """EUR 2,500 gross — net must be in a plausible range for a civil servant."""
        net = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert 1700.0 <= net <= 2200.0, (
            f"CivilServant EUR 2,500 gross — net {net} outside plausible range [1700, 2200]"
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
        for gross in [1000.0, 2000.0, 2500.0, 3500.0, 5000.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net >= prev - 0.01, (
                f"CivilServant net {net} < previous net {prev} (gross={gross})"
            )
            prev = net

    def test_civil_servant_golden_2500(self):
        """EUR 2,500 gross/month → net EUR 1,932.78 (income 2025).

        Same path as EmployeeSalary; equals the external calibration
        reference to the cent.  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert net == pytest.approx(1932.78, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 8. SelfEmployedIncome — Sprint B2 (4 tests)
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    Belgian self-employed (zelfstandigen / indépendants) pay social contributions
    at 20.5 % up to an annual income ceiling of EUR 73,367, and 14.16 % above it.
    The same PIT brackets and professional expense deduction rules apply.

    Self-employed pay higher social contributions than employees, so net income
    is materially lower at equivalent gross levels.
    """

    def test_self_employed_in_plausible_range(self):
        """EUR 3,000 gross — net must be in a plausible range for a self-employed person."""
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert 1500.0 <= net <= 2500.0, (
            f"SelfEmployed EUR 3,000 gross — net {net} outside plausible range [1500, 2500]"
        )

    def test_self_employed_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross for self-employed."""
        for gross in [1500.0, 3000.0, 5000.0, 8000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net <= gross + 0.01, (
                f"SelfEmployed net {net} exceeds gross {gross}"
            )

    def test_self_employed_lower_net_than_employee(self):
        """
        At equivalent gross, a self-employed person takes home less than an employee,
        due to higher social contributions (20.5 % vs 13.07 %).
        """
        for gross in [2500.0, 4000.0, 6000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se < net_emp, (
                f"At gross {gross}: SelfEmployed net {net_se} should be < EmployeeSalary net {net_emp}"
            )

    def test_self_employed_golden_3000(self):
        """EUR 3,000 gross/month → net EUR 2,059.83 (income 2025).

        Derivation: 36,000 − SE social 7,380 = 28,620; forfait 5,930 →
        taxable 22,690; PIT 6,629.50 − credit 2,727.50 = 3,902.00;
        net (36,000 − 7,380 − 3,902)/12 = 2,059.83.  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(2059.83, abs=0.02)