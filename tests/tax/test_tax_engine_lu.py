"""
test_tax_engine_lu.py
Unit tests for the Luxembourg Tax Engine (ICM international expansion — LU module).

Run with:
    python -m pytest icm/tests/test_tax_engine_lu.py -v

Coverage:
    TestSpecSuccessCriteria  — EmployeeSalary spec-mandated plausibility ranges
    TestEdgeCases            — boundary conditions (zero, negative, floor, monotone)
    TestTypeGuard            — unsupported income types raise ValueError
    TestBreakdown            — breakdown() internal consistency and LU-specific keys
    TestPITBrackets          — _apply_pit_brackets() at every significant boundary
    TestGoldenValues         — deterministic golden values for EmployeeSalary
    TestCivilServant         — CivilServant implementation (4 tests)
    TestSelfEmployedIncome   — SelfEmployedIncome implementation (4 tests)

All test amounts use fraction_of_time=1.0 and Tax Class 1 (single) unless noted.

Golden values verified by hand computation against:
    ACD barème 2025, CCSS contribution rates 2025, STATEC SSM October 2024.

Key parameters under test:
    CSS employee:   12.45 %  (pension 8 % + sickness 3.05 % + dependency 1.4 %)
    CSS SE:         23.5  %  (pension 16 % + sickness 6.1 % + dependency 1.4 %)
    Prof deduction: 25 %, floor EUR 540, cap EUR 2,970 / yr
    Solidarity:     7 % of base PIT
    PIT:            23-band schedule, 0 %–42 %, Tax Class 1 (ACD 2025)
"""

import pytest
from icm.backend.engines.tax.tax_engine_lu import compute_net_monthly, breakdown, _apply_pit_brackets


# ─────────────────────────────────────────────────────────────────────────────
# 1. Core success-criteria tests
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """
    Plausibility ranges for a Luxembourg Tax Class 1 single taxpayer.
    Luxembourg's lower social contribution rate (12.45 % vs BE 13.07 %) and
    more gradual bracket schedule yield materially higher net pay than Belgium
    at equivalent gross levels.
    """

    def test_2150_in_range(self):
        """EUR 2,150/month gross — net must be between EUR 1,700 and EUR 1,900."""
        net = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
        assert 1700.0 <= net <= 1900.0, f"Expected net in [1700, 1900], got {net}"

    def test_5000_in_range(self):
        """EUR 5,000/month gross — net must be between EUR 3,400 and EUR 4,100."""
        net = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert 3400.0 <= net <= 4100.0, f"Expected net in [3400, 4100], got {net}"

    def test_low_income_1000(self):
        """EUR 1,000/month gross — net must exceed the 35 % floor."""
        net = compute_net_monthly(1000.0, "EmployeeSalary", 1.0)
        assert net >= 1000.0 * 0.35, "Net fell below the 35 % floor"
        assert net <= 1000.0, "Net cannot exceed gross"

    def test_high_income_8000(self):
        """EUR 8,000/month gross — net must reflect meaningful progression."""
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert 4500.0 <= net <= 6000.0, (
            f"EUR 8,000 gross — net {net} outside plausible range [4500, 6000]"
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

    def test_part_time_half(self):
        """
        fraction_of_time=0.5 must produce the same net as a full-timer
        earning half the gross, because it scales effective_gross before
        all bracket computations.
        """
        net_half_fte  = compute_net_monthly(4000.0, "EmployeeSalary", 0.5)
        net_half_base = compute_net_monthly(2000.0, "EmployeeSalary", 1.0)
        assert abs(net_half_fte - net_half_base) < 0.01, (
            f"Part-time net {net_half_fte} differs from half-time base {net_half_base}"
        )


# ─────────────────────────────────────────────────────────────────────────────
# 3. Unsupported income type guard
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises(self):
        """Non-supported income types must raise ValueError."""
        with pytest.raises(ValueError, match="tax_engine_lu only handles"):
            compute_net_monthly(2000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        """ManagementFee is not supported — must raise ValueError."""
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
# 4. Breakdown helper — internal consistency and LU-specific keys
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_2150_consistency(self):
        """breakdown() must return a net_monthly consistent with compute_net_monthly()."""
        b = breakdown(2150.0)
        expected_net = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
        assert b["net_monthly"] == expected_net

    def test_breakdown_lu_fields_present(self):
        """All Luxembourg-specific keys must be present in the breakdown dict."""
        required_keys = {
            "gross_monthly", "css_monthly", "css_annual", "annual_taxable",
            "prof_deduction", "personal_allowance", "net_taxable",
            "annual_pit", "solidarity_annual", "annual_tax", "monthly_tax",
            "net_monthly", "effective_rate_pct",
        }
        b = breakdown(2150.0)
        assert required_keys.issubset(b.keys()), (
            f"Missing keys: {required_keys - b.keys()}"
        )

    def test_breakdown_no_nsso_keys(self):
        """Belgian NSSO keys must NOT appear in the Luxembourg breakdown."""
        b = breakdown(3500.0)
        assert "nsso_monthly" not in b
        assert "nsso_annual"  not in b

    def test_breakdown_css_rate_employee(self):
        """CSS monthly should be 12.45 % of gross for EmployeeSalary."""
        b = breakdown(4000.0)
        expected_css = round(4000.0 * 0.1245, 2)
        assert abs(b["css_monthly"] - expected_css) < 0.01

    def test_breakdown_solidarity_equals_seven_pct_of_pit(self):
        """solidarity_annual must equal 7 % of annual_pit (within rounding)."""
        b = breakdown(5000.0)
        assert abs(b["solidarity_annual"] - round(b["annual_pit"] * 0.07, 2)) <= 0.01

    def test_breakdown_annual_tax_sum(self):
        """annual_tax must equal annual_pit + solidarity_annual."""
        b = breakdown(5000.0)
        assert abs(b["annual_tax"] - (b["annual_pit"] + b["solidarity_annual"])) <= 0.01

    def test_breakdown_prof_deduction_capped(self):
        """Professional expense deduction is capped at EUR 2,970 for mid/high incomes."""
        b = breakdown(4000.0)
        assert b["prof_deduction"] == 2_970.0

    def test_breakdown_prof_deduction_below_cap(self):
        """
        At EUR 500/month the deduction sits between floor and cap (25 % × after_social
        ≈ EUR 1,313, which is above the EUR 540 forfait floor but below the EUR 2,970 cap).
        The 25 % rate must be used rather than either boundary.
        """
        b_mid = breakdown(500.0)
        assert b_mid["prof_deduction"] < 2_970.0          # below cap
        assert b_mid["prof_deduction"] > 540.0             # above floor
        assert abs(b_mid["prof_deduction"] - b_mid["annual_taxable"] * 0.25) < 0.02

    def test_breakdown_prof_deduction_at_floor(self):
        """
        For very low gross (EUR 150/month) the 25 % of after-social income falls
        below the EUR 540 annual forfait floor, so the floor is applied instead.
        Annual after-social ≈ EUR 1,576; 25 % = EUR 394 < 540 → floor of 540.
        """
        b_low = breakdown(150.0)
        assert b_low["prof_deduction"] == 540.0

    def test_breakdown_personal_allowance_is_zero(self):
        """personal_allowance must be 0 — the Grundfreibetrag is handled by the 0 % bracket."""
        b = breakdown(3000.0)
        assert b["personal_allowance"] == 0.0

    def test_breakdown_zero_gross(self):
        """Zero gross income must return all-zero breakdown without error."""
        b = breakdown(0.0)
        assert b["net_monthly"] == 0.0
        assert b["css_monthly"] == 0.0
        assert b["annual_tax"]  == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 5. PIT bracket schedule — _apply_pit_brackets() unit tests
# ─────────────────────────────────────────────────────────────────────────────

class TestPITBrackets:
    """
    Bracket boundaries (annual net taxable income, Tax Class 1, ACD 2025):
        Grundfreibetrag:        0 – 11,265  @  0 %
        First non-zero band: 11,265 – 13,173  @  8 %  (width 1,908)
        Bands of 1,908 continue at 9 %, 10 %, 11 %, 12 % up to 20,805
        Bands of 3,816 from 20,805 to 66,597 @ 14 %–36 %
        38 % band from 66,597 to 110,403
        Higher bands 39 %–42 % above 110,403
    """

    def test_zero_taxable(self):
        assert _apply_pit_brackets(0.0) == 0.0

    def test_within_grundfreibetrag(self):
        """Income fully within the 0 % band — no tax."""
        assert _apply_pit_brackets(8_000.0) == 0.0

    def test_at_grundfreibetrag_upper_boundary(self):
        """Exactly EUR 11,265 — still entirely in the 0 % bracket."""
        assert _apply_pit_brackets(11_265.0) == 0.0

    def test_at_first_nonzero_bracket_boundary(self):
        """Exactly EUR 13,173 — 0 % on first 11,265; 8 % on 1,908 (ACD 2025)."""
        expected = 11_265.0 * 0.00 + 1_908.0 * 0.08
        assert abs(_apply_pit_brackets(13_173.0) - expected) < 0.01

    def test_spans_two_nonzero_brackets(self):
        """Income EUR 16,000 spans 0 %, 8 %, 9 %, and 10 % bands."""
        taxable  = 16_000.0
        expected = (
            11_265.0 * 0.00
            + (13_173.0 - 11_265.0) * 0.08
            + (15_081.0 - 13_173.0) * 0.09
            + (16_000.0  - 15_081.0) * 0.10
        )
        assert abs(_apply_pit_brackets(taxable) - expected) < 0.01

    def test_at_36_pct_bracket_upper(self):
        """
        EUR 66,597 — last boundary before the 38 % band.
        Cumulative base PIT on all bands 0 %–36 % = EUR 12,402.00.
        """
        assert abs(_apply_pit_brackets(66_597.0) - 12_402.00) < 0.01

    def test_into_38_pct_bracket(self):
        """Income EUR 100,000 extends into the 38 % band."""
        taxable  = 100_000.0
        expected = 12_402.00 + (100_000.0 - 66_597.0) * 0.38
        assert abs(_apply_pit_brackets(taxable) - expected) < 0.01

    def test_spans_all_brackets_to_38(self):
        """Full verification of all band contributions up to EUR 100,000."""
        taxable  = 100_000.0
        pit      = _apply_pit_brackets(taxable)
        manual   = (
            11_265.0 * 0.00
            + 1_908.0 * 0.08
            + 1_908.0 * 0.09
            + 1_908.0 * 0.10
            + 1_908.0 * 0.11
            + 1_908.0 * 0.12
            + 3_816.0 * 0.14
            + 3_816.0 * 0.16
            + 3_816.0 * 0.18
            + 3_816.0 * 0.20
            + 3_816.0 * 0.22
            + 3_816.0 * 0.24
            + 3_816.0 * 0.26
            + 3_816.0 * 0.28
            + 3_816.0 * 0.30
            + 3_816.0 * 0.32
            + 3_816.0 * 0.34
            + 3_816.0 * 0.36
            + (100_000.0 - 66_597.0) * 0.38
        )
        assert abs(pit - manual) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 6. Golden values — EmployeeSalary (deterministic regression anchors)
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values for 2025 Luxembourg tax parameters, Tax Class 1.
    Hand-verified against ACD barème 2025 and CCSS contribution schedule.
    These must remain stable across all future refactors.

    Computation summary for EUR 3,500/month:
        Annual gross:     42,000.00
        CSS (12.45 %):     5,229.00
        After CSS:        36,771.00
        Prof. deduction:   2,970.00  (cap reached; 25 % × 36,771 > 2,970)
        Net taxable:      33,801.00
        Base PIT:          3,095.28
        Solidarity (7 %):    216.67
        Net annual:       33,459.05
        Net monthly:       2,788.25
    """

    def test_2000_golden(self):
        """EUR 2,000 gross/month → net EUR 1,694.74 (ACD/CCSS 2025, Tax Class 1)."""
        net = compute_net_monthly(2000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(1694.74, abs=0.02)

    def test_3500_golden(self):
        """EUR 3,500 gross/month → net EUR 2,788.25 (ACD/CCSS 2025, Tax Class 1)."""
        net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(2788.25, abs=0.02)

    def test_5000_golden(self):
        """EUR 5,000 gross/month → net EUR 3,765.06 (ACD/CCSS 2025, Tax Class 1)."""
        net = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(3765.06, abs=0.02)

    def test_8000_golden(self):
        """EUR 8,000 gross/month → net EUR 5,407.49 (ACD/CCSS 2025, Tax Class 1)."""
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(5407.49, abs=0.02)

    def test_lu_nets_exceed_be_equivalents(self):
        """
        Luxembourg net pay must exceed Belgian net pay at the same gross level.
        Lower social contributions (12.45 % vs 13.07 %) and a more gradual
        bracket schedule produce structurally higher take-home in Luxembourg.
        """
        try:
            from icm.backend.engines.tax.tax_engine_be import compute_net_monthly as be_net
            for gross in [2000.0, 3500.0, 5000.0, 8000.0]:
                lu = compute_net_monthly(gross, "EmployeeSalary", 1.0)
                be = be_net(gross, "EmployeeSalary", 1.0)
                assert lu > be, (
                    f"LU net {lu} should exceed BE net {be} at gross {gross}"
                )
        except ImportError:
            pytest.skip("tax_engine_be not available for cross-country comparison")


# ─────────────────────────────────────────────────────────────────────────────
# 7. CivilServant — (4 tests)
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    Luxembourg civil servants (fonctionnaires de l'État) are affiliated with
    the same CSS scheme as private-sector employees: 12.45 % contribution rate
    (pension 8 % + sickness 3.05 % + dependency 1.4 %).  The same PIT brackets,
    professional expense deduction, and solidarity surcharge apply.
    """

    def test_civil_servant_in_plausible_range(self):
        """EUR 2,500 gross — net must be in a plausible range for a civil servant."""
        net = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert 1800.0 <= net <= 2300.0, (
            f"CivilServant EUR 2,500 gross — net {net} outside plausible range [1800, 2300]"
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
        """
        EUR 2,500 gross/month → net EUR 2,072.60 (ACD/CCSS 2025, Tax Class 1).

        Verification:
            Annual gross:     30,000.00
            CSS (12.45 %):     3,735.00
            After CSS:        26,265.00
            Prof. deduction:   2,970.00  (cap)
            Net taxable:      23,295.00
            Base PIT:          1,302.60
            Solidarity (7 %):     91.18
            Net annual:       24,871.22
            Net monthly:       2,072.60
        """
        net = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert net == pytest.approx(2072.60, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 8. SelfEmployedIncome — (4 tests)
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    Luxembourg self-employed (travailleurs indépendants) pay combined employer +
    employee CSS contributions: 23.5 % (pension 16 % + sickness 6.1 % +
    dependency 1.4 %) up to the annual ceiling of EUR 158,244, and 1.4 %
    (dependency only) above it.  The same PIT brackets, professional expense
    deduction, and solidarity surcharge apply.

    Self-employed pay ~11 percentage points more in social contributions than
    employees at equivalent gross income levels, producing materially lower net.
    """

    def test_self_employed_in_plausible_range(self):
        """EUR 3,000 gross — net must be in a plausible range for self-employed."""
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert 1800.0 <= net <= 2500.0, (
            f"SelfEmployed EUR 3,000 gross — net {net} outside plausible range [1800, 2500]"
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
        due to higher social contributions (23.5 % vs 12.45 %).
        """
        for gross in [2500.0, 4000.0, 6000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se < net_emp, (
                f"At gross {gross}: SelfEmployed net {net_se} should be "
                f"< EmployeeSalary net {net_emp}"
            )

    def test_self_employed_golden_3000(self):
        """
        EUR 3,000 gross/month → net EUR 2,162.94 (ACD/CCSS 2025, Tax Class 1).

        Verification:
            Annual gross:     36,000.00
            CSS (23.5 %):      8,460.00
            After CSS:        27,540.00
            Prof. deduction:   2,970.00  (cap)
            Net taxable:      24,570.00
            Base PIT:          1,481.10
            Solidarity (7 %):    103.68
            Net annual:       25,955.22
            Net monthly:       2,162.94
        """
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(2162.94, abs=0.02)