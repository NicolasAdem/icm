"""
test_tax_engine_nz.py
Unit tests for the New Zealand Tax Engine (Tax Year 2025).

Run with:
    python -m pytest icm/tests/tax/test_tax_engine_nz.py -v

Coverage:
    TestSpecSuccessCriteria   — plausible-range checks per income type (low/mid/high)
    TestEdgeCases             — zero, negative, net≤gross, monotonicity
    TestTypeGuard             — unsupported types raise; case-insensitive matching
    TestPAYEBrackets          — _apply_paye_brackets() at every boundary (2025-26)
    TestACCEarnersLevy        — earners' levy and its $152,790 ceiling boundary
    TestIETC                  — Independent Earner Tax Credit income test/abatement
    TestEmployerRate          — get_employer_social_contribution_rate() per type
    TestCivilServant          — CivilServant == EmployeeSalary (NZ: same PAYE regime)
    TestSelfEmployedIncome    — self-employed bears Work/Working Safer levies (lower net)
    TestBreakdown             — breakdown() internal consistency
    TestGoldenValues          — deterministic golden values (all three income types)

All amounts are NZD, fraction=1.0 unless noted. NZ has no tax-free threshold
and no standard employment-expense deduction, so taxable income == gross.
"""

import math
import pytest

from icm.backend.engines.tax.tax_engine_nz import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _apply_paye_brackets,
    _ietc_annual,
    _ACC_EARNERS_MAX_LIABLE_ANNUAL,
    _ACC_EARNERS_MAX_LEVY_ANNUAL,
    _ACC_EARNERS_LEVY_RATE,
    _ACC_WORK_LEVY_AVG_RATE,
    _ACC_WORKING_SAFER_RATE,
)

# ACC earners' annual ceiling expressed as a monthly gross (for boundary tests).
_ACC_CAP_MONTHLY = _ACC_EARNERS_MAX_LIABLE_ANNUAL / 12  # = 12,732.50


# ─────────────────────────────────────────────────────────────────────────────
# 1. Plausible-range success criteria — low / mid / high per income type
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """Net take-home must land in a sane band at low, mid, and high gross."""

    # EmployeeSalary
    def test_employee_low_3500(self):
        net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert 2700.0 <= net <= 3100.0, f"Employee 3500 -> {net}"

    def test_employee_mid_6500(self):
        net = compute_net_monthly(6500.0, "EmployeeSalary", 1.0)
        assert 4800.0 <= net <= 5300.0, f"Employee 6500 -> {net}"

    def test_employee_high_13000(self):
        net = compute_net_monthly(13000.0, "EmployeeSalary", 1.0)
        assert 8800.0 <= net <= 9700.0, f"Employee 13000 -> {net}"

    # CivilServant (identical regime to EmployeeSalary in NZ)
    def test_civil_low_3500(self):
        net = compute_net_monthly(3500.0, "CivilServant", 1.0)
        assert 2700.0 <= net <= 3100.0, f"CivilServant 3500 -> {net}"

    def test_civil_mid_6500(self):
        net = compute_net_monthly(6500.0, "CivilServant", 1.0)
        assert 4800.0 <= net <= 5300.0, f"CivilServant 6500 -> {net}"

    def test_civil_high_13000(self):
        net = compute_net_monthly(13000.0, "CivilServant", 1.0)
        assert 8800.0 <= net <= 9700.0, f"CivilServant 13000 -> {net}"

    # SelfEmployedIncome
    def test_self_employed_low_3500(self):
        net = compute_net_monthly(3500.0, "SelfEmployedIncome", 1.0)
        assert 2650.0 <= net <= 3050.0, f"SelfEmployed 3500 -> {net}"

    def test_self_employed_mid_6500(self):
        net = compute_net_monthly(6500.0, "SelfEmployedIncome", 1.0)
        assert 4750.0 <= net <= 5250.0, f"SelfEmployed 6500 -> {net}"

    def test_self_employed_high_13000(self):
        net = compute_net_monthly(13000.0, "SelfEmployedIncome", 1.0)
        assert 8700.0 <= net <= 9600.0, f"SelfEmployed 13000 -> {net}"


# ─────────────────────────────────────────────────────────────────────────────
# 2. Edge cases and boundary conditions
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross(self):
        assert compute_net_monthly(0.0, "EmployeeSalary", 1.0) == 0.0

    def test_negative_gross_treated_as_zero(self):
        assert compute_net_monthly(-100.0, "EmployeeSalary", 1.0) == 0.0

    def test_part_time_fraction_scales_down(self):
        full = compute_net_monthly(6000.0, "EmployeeSalary", 1.0)
        half = compute_net_monthly(6000.0, "EmployeeSalary", 0.5)
        assert half < full

    @pytest.mark.parametrize("income_type", ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    def test_net_never_exceeds_gross(self, income_type):
        for gross in [200.0, 1000.0, 3500.0, 6500.0, 13000.0, 25000.0]:
            net = compute_net_monthly(gross, income_type, 1.0)
            assert net <= gross + 0.01, f"{income_type} net {net} exceeds gross {gross}"

    @pytest.mark.parametrize("income_type", ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    def test_net_non_negative(self, income_type):
        for gross in [50.0, 500.0, 5000.0, 50000.0]:
            assert compute_net_monthly(gross, income_type, 1.0) >= 0.0

    @pytest.mark.parametrize("income_type", ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    def test_monotonically_non_decreasing_net(self, income_type):
        prev = -1.0
        for gross in [500.0, 1000.0, 2000.0, 3500.0, 5000.0, 6500.0,
                      9000.0, 13000.0, 16000.0, 20000.0, 30000.0]:
            net = compute_net_monthly(gross, income_type, 1.0)
            assert net >= prev - 0.01, f"{income_type} net {net} < prev {prev} (gross={gross})"
            prev = net


# ─────────────────────────────────────────────────────────────────────────────
# 3. Unsupported income type guard + case-insensitivity
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError, match="tax_engine_nz only handles"):
            compute_net_monthly(5000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(4000.0, "ManagementFee", 1.0)

    def test_employer_rate_unsupported_raises(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("Dividend")

    def test_case_insensitive_employee(self):
        a = compute_net_monthly(5000.0, "employeesalary", 1.0)
        b = compute_net_monthly(5000.0, "EMPLOYEESALARY", 1.0)
        c = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert a == b == c

    def test_case_insensitive_civil_servant(self):
        a = compute_net_monthly(5000.0, "civilservant", 1.0)
        b = compute_net_monthly(5000.0, "Civil Servant", 1.0)  # space stripped
        c = compute_net_monthly(5000.0, "CivilServant", 1.0)
        assert a == b == c

    def test_case_insensitive_self_employed(self):
        a = compute_net_monthly(5000.0, "selfemployedincome", 1.0)
        b = compute_net_monthly(5000.0, "SelfEmployedIncome", 1.0)
        assert a == b


# ─────────────────────────────────────────────────────────────────────────────
# 4. PAYE bracket schedule (2025-26) — boundary unit tests
# ─────────────────────────────────────────────────────────────────────────────

class TestPAYEBrackets:

    def test_zero_taxable(self):
        assert _apply_paye_brackets(0.0) == 0.0

    def test_no_tax_free_threshold(self):
        """NZ taxes from the first dollar at 10.5% (no tax-free band)."""
        assert _apply_paye_brackets(1000.0) == pytest.approx(1000.0 * 0.105, abs=0.01)

    def test_at_first_boundary_15600(self):
        assert _apply_paye_brackets(15_600.0) == pytest.approx(15_600.0 * 0.105, abs=0.01)

    def test_at_second_boundary_53500(self):
        expected = 15_600.0 * 0.105 + (53_500.0 - 15_600.0) * 0.175
        assert _apply_paye_brackets(53_500.0) == pytest.approx(expected, abs=0.01)

    def test_at_third_boundary_78100(self):
        expected = (15_600.0 * 0.105
                    + (53_500.0 - 15_600.0) * 0.175
                    + (78_100.0 - 53_500.0) * 0.30)
        assert _apply_paye_brackets(78_100.0) == pytest.approx(expected, abs=0.01)

    def test_at_top_boundary_180000(self):
        expected = (15_600.0 * 0.105
                    + (53_500.0 - 15_600.0) * 0.175
                    + (78_100.0 - 53_500.0) * 0.30
                    + (180_000.0 - 78_100.0) * 0.33)
        assert _apply_paye_brackets(180_000.0) == pytest.approx(expected, abs=0.01)

    def test_spans_all_brackets(self):
        taxable = 250_000.0
        expected = (15_600.0 * 0.105
                    + (53_500.0 - 15_600.0) * 0.175
                    + (78_100.0 - 53_500.0) * 0.30
                    + (180_000.0 - 78_100.0) * 0.33
                    + (250_000.0 - 180_000.0) * 0.39)
        assert _apply_paye_brackets(taxable) == pytest.approx(expected, abs=0.01)


# ─────────────────────────────────────────────────────────────────────────────
# 5. ACC Earners' Levy + ceiling boundary
# ─────────────────────────────────────────────────────────────────────────────

class TestACCEarnersLevy:

    def test_earners_levy_below_cap(self):
        """At $60,000/yr ($5,000/mo) the earners' levy is the flat 1.67%."""
        b = breakdown(5000.0, "EmployeeSalary")
        assert b["acc_earners_annual"] == pytest.approx(60_000.0 * _ACC_EARNERS_LEVY_RATE, abs=0.01)

    def test_earners_levy_exactly_at_ceiling(self):
        """At exactly $152,790/yr the levy equals the published maximum."""
        b = breakdown(_ACC_CAP_MONTHLY, "EmployeeSalary")
        assert b["acc_earners_annual"] == pytest.approx(_ACC_EARNERS_MAX_LEVY_ANNUAL, abs=0.05)

    def test_earners_levy_capped_above_ceiling(self):
        """Above the ceiling the levy stays at the maximum (no further charge)."""
        b = breakdown(20_000.0, "EmployeeSalary")  # 240k/yr, well above cap
        assert b["acc_earners_annual"] == pytest.approx(_ACC_EARNERS_MAX_LEVY_ANNUAL, abs=0.05)

    def test_earners_levy_does_not_grow_past_cap(self):
        """Earners' levy at 2× the cap equals the levy at the cap."""
        at_cap = breakdown(_ACC_CAP_MONTHLY, "EmployeeSalary")["acc_earners_annual"]
        above  = breakdown(_ACC_CAP_MONTHLY * 2, "EmployeeSalary")["acc_earners_annual"]
        assert at_cap == pytest.approx(above, abs=0.05)


# ─────────────────────────────────────────────────────────────────────────────
# 6. Independent Earner Tax Credit (IETC)
# ─────────────────────────────────────────────────────────────────────────────

class TestIETC:

    def test_no_credit_below_24000(self):
        assert _ietc_annual(23_999.0) == 0.0

    def test_full_credit_at_24000(self):
        assert _ietc_annual(24_000.0) == pytest.approx(520.0, abs=0.01)

    def test_full_credit_mid_range(self):
        assert _ietc_annual(50_000.0) == pytest.approx(520.0, abs=0.01)

    def test_full_credit_at_66000(self):
        assert _ietc_annual(66_000.0) == pytest.approx(520.0, abs=0.01)

    def test_abatement_at_68000(self):
        """13c/$ over $66,000: at $68,000, credit = 520 - 2000*0.13 = 260."""
        assert _ietc_annual(68_000.0) == pytest.approx(260.0, abs=0.01)

    def test_zero_credit_at_70000(self):
        assert _ietc_annual(70_000.0) == 0.0

    def test_zero_credit_above_70000(self):
        assert _ietc_annual(85_000.0) == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 7. Employer social/statutory contribution rate
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRate:

    def test_employee_rate_is_acc_employer_levies(self):
        rate = get_employer_social_contribution_rate("EmployeeSalary")
        assert rate == pytest.approx(_ACC_WORK_LEVY_AVG_RATE + _ACC_WORKING_SAFER_RATE, abs=1e-9)

    def test_civil_servant_same_as_employee(self):
        assert (get_employer_social_contribution_rate("CivilServant")
                == get_employer_social_contribution_rate("EmployeeSalary"))

    def test_self_employed_has_no_employer(self):
        assert get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0

    def test_rate_is_small_decimal(self):
        """NZ has no large European-style employer charge; rate well under 1%."""
        assert 0.0 < get_employer_social_contribution_rate("EmployeeSalary") < 0.02


# ─────────────────────────────────────────────────────────────────────────────
# 8. CivilServant — identical to EmployeeSalary in New Zealand
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:

    @pytest.mark.parametrize("gross", [1000.0, 3500.0, 6500.0, 13000.0, 20000.0])
    def test_civil_servant_equals_employee(self, gross):
        assert (compute_net_monthly(gross, "CivilServant", 1.0)
                == compute_net_monthly(gross, "EmployeeSalary", 1.0))

    def test_civil_servant_monotone(self):
        prev = -1.0
        for gross in [1000.0, 2500.0, 5000.0, 8000.0, 15000.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net >= prev - 0.01
            prev = net


# ─────────────────────────────────────────────────────────────────────────────
# 9. SelfEmployedIncome — bears Work + Working Safer levies (lower net)
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    NZ self-employed pay the same PAYE schedule and the same ACC Earners' Levy
    as employees, but ALSO pay the ACC Work levy and Working Safer levy on their
    own account (an employee's employer pays those). So self-employed net is
    lower than employee net at equal gross.
    """

    @pytest.mark.parametrize("gross", [3500.0, 6500.0, 13000.0])
    def test_self_employed_lower_net_than_employee(self, gross):
        net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
        net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
        assert net_se < net_emp, f"gross {gross}: SE {net_se} should be < employee {net_emp}"

    def test_self_employed_extra_levy_magnitude(self):
        """
        The employee↔SE gap (below the ACC cap) ≈ Work+Working Safer levy
        on gross = (0.66% + 0.08%) of annual gross.
        """
        gross = 6500.0
        gap_monthly = (compute_net_monthly(gross, "EmployeeSalary", 1.0)
                       - compute_net_monthly(gross, "SelfEmployedIncome", 1.0))
        expected_monthly = gross * 12 * (_ACC_WORK_LEVY_AVG_RATE + _ACC_WORKING_SAFER_RATE) / 12
        assert gap_monthly == pytest.approx(expected_monthly, abs=0.02)

    def test_self_employed_net_never_exceeds_gross(self):
        for gross in [1500.0, 3500.0, 6500.0, 13000.0, 20000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net <= gross + 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 10. breakdown() internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_net_matches_compute(self):
        for it in ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]:
            b = breakdown(6500.0, it)
            assert b["net_monthly"] == compute_net_monthly(6500.0, it, 1.0)

    def test_breakdown_fields_present(self):
        required = {
            "gross_monthly", "income_type", "paye_monthly", "paye_annual",
            "acc_earners_monthly", "acc_earners_annual",
            "acc_work_safer_monthly", "acc_work_safer_annual",
            "ietc_monthly", "ietc_annual", "employee_kiwisaver_monthly",
            "taxable_annual", "personal_allowance", "net_monthly",
            "effective_rate_pct", "employer_acc_rate",
        }
        assert required.issubset(breakdown(6500.0).keys())

    def test_breakdown_no_personal_allowance(self):
        """NZ has no tax-free threshold / personal allowance."""
        assert breakdown(6500.0)["personal_allowance"] == 0.0

    def test_breakdown_employee_has_no_self_employed_levy(self):
        assert breakdown(6500.0, "EmployeeSalary")["acc_work_safer_annual"] == 0.0

    def test_breakdown_self_employed_has_work_safer_levy(self):
        assert breakdown(6500.0, "SelfEmployedIncome")["acc_work_safer_annual"] > 0.0

    def test_breakdown_zero_gross(self):
        b = breakdown(0.0)
        assert b["net_monthly"] == 0.0 and b["paye_annual"] == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 11. Golden values — deterministic regression anchors (TY2025, 1 Apr 2025 schedule)
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values for the 1 April 2025 NZ schedule. Hand-verified;
    must remain stable across refactors. (NZD/month, fraction=1.0.)
    """

    # EmployeeSalary (== CivilServant)
    def test_employee_golden_3500(self):
        # 42,000/yr: PAYE 6,258 + earners 701.40 - IETC 520 -> net 35,560.60/yr
        assert compute_net_monthly(3500.0, "EmployeeSalary", 1.0) == pytest.approx(2963.38, abs=0.02)

    def test_employee_golden_6500(self):
        # 78,000/yr: PAYE 15,620.50 + earners 1,302.60, no IETC -> 61,076.90/yr
        assert compute_net_monthly(6500.0, "EmployeeSalary", 1.0) == pytest.approx(5089.74, abs=0.02)

    def test_employee_golden_13000(self):
        # 156,000/yr: PAYE 41,357.50 + earners capped 2,551.59 -> 112,090.91/yr
        assert compute_net_monthly(13000.0, "EmployeeSalary", 1.0) == pytest.approx(9340.91, abs=0.02)

    def test_civil_servant_golden_6500(self):
        assert compute_net_monthly(6500.0, "CivilServant", 1.0) == pytest.approx(5089.74, abs=0.02)

    # SelfEmployedIncome
    def test_self_employed_golden_3500(self):
        # 42,000/yr: + Work/Safer 310.80 vs employee -> net 35,249.80/yr
        assert compute_net_monthly(3500.0, "SelfEmployedIncome", 1.0) == pytest.approx(2937.48, abs=0.02)

    def test_self_employed_golden_6500(self):
        # 78,000/yr: + Work/Safer 577.20 -> net 60,499.70/yr
        assert compute_net_monthly(6500.0, "SelfEmployedIncome", 1.0) == pytest.approx(5041.64, abs=0.02)

    def test_self_employed_golden_13000(self):
        # 156,000/yr: Work/Safer on capped 152,790 -> net 110,960.26/yr
        assert compute_net_monthly(13000.0, "SelfEmployedIncome", 1.0) == pytest.approx(9246.69, abs=0.02)