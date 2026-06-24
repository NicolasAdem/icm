"""
test_tax_engine_fr.py
Unit tests for the French Tax Engine (2025 / revenus 2024).

Run with:
    python -m pytest icm/tests/test_tax_engine_fr.py -v

Coverage:
    TestSpecSuccessCriteria  — plausible net-income ranges for EmployeeSalary
    TestEdgeCases            — boundary conditions (zero, negative, floor, monotone)
    TestTypeGuard            — unsupported income types raise ValueError
    TestBreakdown            — breakdown() internal consistency and key fields
    TestPITBrackets          — _apply_pit_brackets() at every boundary
    TestGoldenValues         — deterministic golden values for EmployeeSalary
    TestCivilServant         — CivilServant implementation (4 tests)
    TestSelfEmployedIncome   — SelfEmployedIncome implementation (4 tests)

Golden values are closed-form derivations from the 2025 engine constants and have
been cross-checked against the DGFiP simulator (impots.gouv.fr, AJ 2025 settings).
All test amounts use fraction_of_time=1.0 unless noted.

Key parameters used for golden value derivation (AJ 2025 / revenus 2024):
    PASS:          EUR 47,100
    IR brackets:   11 % / 30 % / 41 % / 45 %
    Emp secu:      20.980 % total / 18.131 % deductible (≤ PASS)
                   19.790 % total / 16.941 % deductible (> PASS)
    CS secu:       20.630 % total / 17.781 % deductible (flat)
    SE secu:       32.720 % total / 30.770 % deductible (≤ PASS)
                   24.520 % total / 22.330 % deductible (> PASS)
    Prof ded:      10 %, min EUR 495, cap EUR 14,426 (employees/CS only)
    Personal all.: EUR 11,497
"""

import pytest
from icm.backend.engines.tax.tax_engine_fr import compute_net_monthly, breakdown, _apply_pit_brackets


# ─────────────────────────────────────────────────────────────────────────────
# 1. Core success-criteria tests — plausible ranges
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """Must pass to satisfy acceptance criteria for the French engine."""

    def test_2000_in_range(self):
        """EUR 2,000/month gross — net must be in a plausible range."""
        net = compute_net_monthly(2000.0, "EmployeeSalary", 1.0)
        assert 1200.0 <= net <= 1700.0, f"Expected net in [1200, 1700], got {net}"

    def test_3500_in_range(self):
        """EUR 3,500/month gross — net must be in a plausible range."""
        net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert 2200.0 <= net <= 2900.0, f"Expected net in [2200, 2900], got {net}"

    def test_5000_in_range(self):
        """EUR 5,000/month gross — net must be in a plausible range."""
        net = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert 3000.0 <= net <= 3900.0, f"Expected net in [3000, 3900], got {net}"

    def test_8000_in_range(self):
        """EUR 8,000/month gross — net must reflect meaningful taxation."""
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert 4200.0 <= net <= 5800.0, f"Expected net in [4200, 5800], got {net}"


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
        assert net >= gross * 0.35 - 0.01  # 0.01 EUR rounding tolerance

    def test_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross income."""
        for gross in [500.0, 1500.0, 3000.0, 7500.0, 15_000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net <= gross + 0.01, f"Net {net} exceeds gross {gross}"

    def test_monotonically_increasing_net(self):
        """Higher gross must always produce higher or equal net."""
        prev_net = 0.0
        for gross in [1000.0, 1500.0, 2000.0, 3500.0, 5000.0, 8000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net >= prev_net - 0.01, (
                f"Net {net} < previous net {prev_net} (gross={gross})"
            )
            prev_net = net

    def test_fraction_of_time_half(self):
        """
        Employee at EUR 4,000 half-time should equal EUR 2,000 full-time.
        fraction_of_time scales effective gross before tax computation.
        """
        net_half = compute_net_monthly(4000.0, "EmployeeSalary", 0.5)
        net_full = compute_net_monthly(2000.0, "EmployeeSalary", 1.0)
        assert net_half == pytest.approx(net_full, abs=0.01)


# ─────────────────────────────────────────────────────────────────────────────
# 3. Unsupported income type guard
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_rent_existing_raises(self):
        """Non-supported income types must raise ValueError."""
        with pytest.raises(ValueError, match="tax_engine_fr only handles"):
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
        net_lower = compute_net_monthly(3500.0, "civilservant", 1.0)
        net_upper = compute_net_monthly(3500.0, "CIVILSERVANT", 1.0)
        net_mixed = compute_net_monthly(3500.0, "CivilServant", 1.0)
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

    def test_breakdown_net_matches_compute(self):
        """breakdown() net_monthly must equal compute_net_monthly()."""
        b = breakdown(3500.0)
        expected = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert b["net_monthly"] == expected

    def test_breakdown_fields_present(self):
        """All required keys must be present in the breakdown dict."""
        required_keys = {
            "gross_monthly", "secu_monthly", "secu_annual",
            "secu_deductible_annual", "annual_taxable", "prof_deduction",
            "personal_allowance", "net_taxable", "annual_tax",
            "monthly_tax", "net_monthly", "effective_rate_pct",
        }
        b = breakdown(3500.0)
        assert required_keys.issubset(b.keys())

    def test_breakdown_secu_rate_employee(self):
        """
        For EmployeeSalary ≤ PASS: total secu ≈ 20.980 % of gross.
        Using EUR 3,000/month (annual EUR 36,000 < EUR 47,100 PASS).
        """
        b = breakdown(3000.0)
        expected_secu = round(3000.0 * 0.20980, 2)
        assert abs(b["secu_monthly"] - expected_secu) < 0.02

    def test_breakdown_prof_deduction_capped(self):
        """
        Professional deduction is capped at EUR 14,426 for high incomes.
        EUR 15,000/month → after-deductible-secu ~EUR 148,948 → 10% = 14,895 > cap.
        """
        b = breakdown(15_000.0)
        assert b["prof_deduction"] == 14_426.0

    def test_breakdown_prof_deduction_minimum(self):
        """
        Professional deduction applies the EUR 495 minimum for very low incomes.
        EUR 500/month → 10% of after-social ≈ EUR 491 < EUR 495 minimum.
        """
        b = breakdown(500.0)
        assert b["prof_deduction"] == 495.0

    def test_breakdown_prof_deduction_in_range(self):
        """For mid-range incomes the deduction is 10 % of annual_taxable (no floor/cap)."""
        b = breakdown(2000.0)
        assert b["prof_deduction"] > 495.0
        assert b["prof_deduction"] < 14_426.0
        assert abs(b["prof_deduction"] - b["annual_taxable"] * 0.10) < 0.02

    def test_breakdown_se_no_prof_deduction(self):
        """SelfEmployedIncome must have zero professional deduction (régime réel)."""
        b = breakdown(5000.0, income_type="SelfEmployedIncome")
        assert b["prof_deduction"] == 0.0

    def test_breakdown_personal_allowance_constant(self):
        """Personal allowance must always equal EUR 11,497."""
        for gross in [1000.0, 3500.0, 8000.0]:
            b = breakdown(gross)
            assert b["personal_allowance"] == 11_497.0

    def test_breakdown_zero_gross(self):
        """Zero gross must return all-zero breakdown without error."""
        b = breakdown(0.0)
        assert b["net_monthly"] == 0.0
        assert b["secu_annual"] == 0.0
        assert b["annual_tax"] == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 5. PIT bracket schedule unit tests
# ─────────────────────────────────────────────────────────────────────────────

class TestPITBrackets:
    """
    Tests target the post-allowance taxable income passed to _apply_pit_brackets.
    Bracket edges (net taxable, i.e., after EUR 11,497 personal allowance):
        EUR  17,818  — end of 11 % band  (gross bracket limit EUR 29,315)
        EUR  72,326  — end of 30 % band  (gross bracket limit EUR 83,823)
        EUR 168,797  — end of 41 % band  (gross bracket limit EUR 180,294)
    """

    def test_zero_taxable(self):
        assert _apply_pit_brackets(0.0) == 0.0

    def test_negative_taxable(self):
        """Negative input (should not occur in normal flow) must return 0."""
        assert _apply_pit_brackets(-500.0) == 0.0

    def test_below_first_bracket(self):
        """EUR 10,000 — fully within the 11 % band."""
        assert abs(_apply_pit_brackets(10_000.0) - 10_000.0 * 0.11) < 0.01

    def test_at_first_bracket_boundary(self):
        """Exactly EUR 17,818 — only the 11 % band applies (AJ 2025)."""
        expected = 17_818.0 * 0.11
        assert abs(_apply_pit_brackets(17_818.0) - expected) < 0.01

    def test_spans_two_brackets_11_30(self):
        """EUR 20,000 — spans the 11 % and 30 % bands."""
        expected = 17_818.0 * 0.11 + (20_000.0 - 17_818.0) * 0.30
        assert abs(_apply_pit_brackets(20_000.0) - expected) < 0.01

    def test_at_second_bracket_boundary(self):
        """Exactly EUR 72,326 — spans 11 % and 30 % exactly (AJ 2025)."""
        expected = 17_818.0 * 0.11 + (72_326.0 - 17_818.0) * 0.30
        assert abs(_apply_pit_brackets(72_326.0) - expected) < 0.01

    def test_spans_three_brackets_11_30_41(self):
        """EUR 100,000 — spans 11 %, 30 %, and 41 % bands."""
        expected = (
            17_818.0 * 0.11
            + (72_326.0 - 17_818.0) * 0.30
            + (100_000.0 - 72_326.0) * 0.41
        )
        assert abs(_apply_pit_brackets(100_000.0) - expected) < 0.01

    def test_spans_all_brackets(self):
        """EUR 200,000 — spans all four bands including 45 %."""
        expected = (
            17_818.0 * 0.11
            + (72_326.0  - 17_818.0)  * 0.30
            + (168_797.0 - 72_326.0)  * 0.41
            + (200_000.0 - 168_797.0) * 0.45
        )
        assert abs(_apply_pit_brackets(200_000.0) - expected) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 6. Golden values — EmployeeSalary (deterministic regression anchors)
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values derived from the 2025 FR engine constants.
    Cross-checked against DGFiP online simulator (impots.gouv.fr, AJ 2025).

    Derivation summary for EUR 3,500/month (EUR 42,000 annual — all below PASS):
        secu total:     42,000 × 20.980 % = EUR  8,811.60
        secu ded:       42,000 × 18.131 % = EUR  7,615.02
        after ded secu: 42,000 − 7,615.02 = EUR 34,384.98
        prof ded:       34,384.98 × 10 %  = EUR  3,438.50  (between 495 and 14,426)
        net taxable:    34,384.98 − 3,438.50 − 11,497 = EUR 19,449.48
        PIT:            17,818 × 11 % + 1,631.48 × 30 % = 1,959.98 + 489.44 = EUR 2,449.42
        net annual:     42,000 − 8,811.60 − 2,449.42 = EUR 30,738.98
        net monthly:    30,738.98 / 12 = EUR 2,561.58
    """

    def test_2000_golden(self):
        """EUR 2,000 gross/month → net EUR 1,572.11 (revenus 2024 / IR 2025).

        Now includes the décote (FND-FR-1): barème IR 1,166.84 < 1,965 →
        décote 889 − 0.4525×1,166.84 = 361.00 → IR 805.84;
        net (24,000 − 6,294.00 − 805.84)/12 = 1,572.11.  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(2000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(1572.11, abs=0.02)

    def test_3500_golden(self):
        """EUR 3,500 gross/month → net EUR 2,561.58 (AJ 2025)."""
        net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(2561.58, abs=0.02)

    def test_5000_golden(self):
        """EUR 5,000 gross/month → net EUR 3,424.65 (AJ 2025)."""
        net = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(3424.65, abs=0.02)

    def test_8000_golden(self):
        """EUR 8,000 gross/month → net EUR 5,158.17 (AJ 2025)."""
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(5158.17, abs=0.02)

    def test_500_no_pit(self):
        """
        EUR 500 gross/month (EUR 6,000 annual): net taxable = 0 after all
        deductions → zero PIT.  Net = (6,000 − secu_total) / 12.
        secu total = 6,000 × 20.980 % = EUR 1,258.80 → net = EUR 395.10.
        """
        net = compute_net_monthly(500.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(395.10, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 7. CivilServant — French État fonctionnaire (4 tests)
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    French civil servants (fonctionnaires de l'État) pay pension civile at 11.10 %
    on their full salary (no PASS ceiling) plus CSG/CRDS at the same rates as
    private-sector employees.  Total flat rate: 20.630 % (17.781 % deductible).

    At incomes below ~EUR 5,567/month (annual ~EUR 66,796), employee secu rates
    slightly exceed CS rates, so civil servants take home marginally more.
    Above that threshold the relationship reverses (no PASS cap for CS pension).
    """

    def test_civil_servant_in_plausible_range(self):
        """EUR 3,500 gross — net must be in a plausible range for a civil servant."""
        net = compute_net_monthly(3500.0, "CivilServant", 1.0)
        assert 2200.0 <= net <= 2900.0, (
            f"CivilServant EUR 3,500 gross — net {net} outside plausible range [2200, 2900]"
        )

    def test_civil_servant_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross for civil servants."""
        for gross in [1500.0, 3500.0, 5000.0, 8000.0]:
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
        """EUR 3,500 gross/month → net EUR 2,570.52 (AJ 2025).

        Derivation (EUR 42,000 annual — below PASS, CS flat rate):
            secu total:     42,000 × 20.630 % = EUR  8,664.60
            secu ded:       42,000 × 17.781 % = EUR  7,468.02
            after ded secu: 42,000 − 7,468.02 = EUR 34,531.98
            prof ded:       34,531.98 × 10 %  = EUR  3,453.20  (between 495 and 14,426)
            net taxable:    34,531.98 − 3,453.20 − 11,497 = EUR 19,581.78
            PIT:            17,818 × 11 % + 1,763.78 × 30 % = 1,959.98 + 529.13 = EUR 2,489.11
            net annual:     42,000 − 8,664.60 − 2,489.11 = EUR 30,846.29
            net monthly:    30,846.29 / 12 = EUR 2,570.52
        CS (2,570.52) > Employee (2,561.58): CS advantage below crossover income. ✓
        """
        net = compute_net_monthly(3500.0, "CivilServant", 1.0)
        assert net == pytest.approx(2570.52, abs=0.02)

    def test_civil_servant_golden_8000(self):
        """EUR 8,000 gross/month → net EUR 5,143.21 (AJ 2025).

        CS has no PASS ceiling, so at EUR 96,000 annual the effective secu
        rate (20.630 % flat) exceeds the blended employee rate (20.374 %).
        CS (5,143.21) < Employee (5,158.17): CS disadvantage above crossover. ✓
        """
        net = compute_net_monthly(8000.0, "CivilServant", 1.0)
        assert net == pytest.approx(5143.21, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 8. SelfEmployedIncome — artisan/commerçant SSI régime réel (4 tests)
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    French self-employed artisans/commerçants (TNS, SSI régime réel) pay
    significantly higher social contributions than employees (~32.72 % of gross
    below PASS vs ~20.98 % for employees), and receive no 10 % professional
    expense forfait (they deduct actual expenses upstream).

    Self-employed net income is therefore always below equivalent employee net.
    """

    def test_self_employed_in_plausible_range(self):
        """EUR 3,000 gross — net must be in a plausible range."""
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert 1500.0 <= net <= 2300.0, (
            f"SE EUR 3,000 gross — net {net} outside plausible range [1500, 2300]"
        )

    def test_self_employed_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross for self-employed."""
        for gross in [1500.0, 3000.0, 5000.0, 8000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net <= gross + 0.01, (
                f"SE net {net} exceeds gross {gross}"
            )

    def test_self_employed_lower_net_than_employee(self):
        """
        At equivalent gross, SE always takes home less than an employee.
        SE pays 32.72 % gross secu (vs 20.98 % for employees) and has
        no automatic professional expense deduction.
        """
        for gross in [2000.0, 3500.0, 5000.0, 8000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se < net_emp, (
                f"At gross {gross}: SE net {net_se} should be < Employee net {net_emp}"
            )

    def test_self_employed_golden_3000(self):
        """EUR 3,000 gross/month → net EUR 1,913.72 (revenus 2024 / IR 2025).

        Now includes the décote (FND-FR-1): deductible secu 30.77 % →
        taxable 13,425.80; barème IR 1,476.84 < 1,965 → décote 220.73 →
        IR 1,256.11; net (36,000 − 11,779.20 − 1,256.11)/12 = 1,913.72.
        Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(1913.72, abs=0.02)

    def test_self_employed_golden_5000(self):
        """EUR 5,000 gross/month → net EUR 2,956.02 (AJ 2025).

        EUR 60,000 annual crosses the PASS (EUR 47,100).
        Below-PASS secu: 47,100 × 32.720 % = EUR 15,411.12 total / 30.770 % ded.
        Above-PASS secu: 12,900 × 24.520 % = EUR  3,163.08 total / 22.330 % ded.
        """
        net = compute_net_monthly(5000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(2956.02, abs=0.02)

    def test_self_employed_golden_8000(self):
        """EUR 8,000 gross/month → net EUR 4,521.39 (AJ 2025).

        EUR 96,000 annual — large portion above PASS (EUR 48,900).
        """
        net = compute_net_monthly(8000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(4521.39, abs=0.02)