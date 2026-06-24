"""
test_tax_engine_ru.py
Unit tests for the Russian Tax Engine (2025).

Run with:
    python -m pytest tests/tax/test_tax_engine_ru.py -v

Coverage:
    TestNDFLBrackets          — _apply_ndfl_brackets() at every boundary
    TestEmployeeSalary        — EmployeeSalary: low / mid / high gross
    TestCivilServant          — CivilServant: low / mid / high gross + parity
    TestSelfEmployedIncome    — SelfEmployedIncome: low / mid / high gross
    TestSEContributions       — SE social contribution ceiling and 1 % surcharge
    TestEdgeCases             — zero, negative, net ≤ gross, monotonicity
    TestTypeGuard             — unsupported income types raise ValueError
    TestEmployerRate          — get_employer_social_contribution_rate()
    TestPartTime              — fraction_of_time scaling

All gross amounts are in RUB (consistent with _EUR_TO_RUB = 1.0 default).
"""

import math
import pytest

from icm.backend.engines.tax.tax_engine_ru import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    _apply_ndfl_brackets,
    _se_social_annual,
    _NDFL_BRACKETS,
    _SE_FIXED_CONTRIBUTION_ANNUAL,
    _SE_SURCHARGE_THRESHOLD_ANNUAL,
    _SE_SURCHARGE_CAP_ANNUAL,
    _EMPLOYER_SOCIAL_RATE_BELOW_CEILING,
    _EMPLOYER_SOCIAL_RATE_ABOVE_CEILING,
    _EMPLOYER_BASE_CEILING_ANNUAL,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. NDFL bracket schedule unit tests
# ─────────────────────────────────────────────────────────────────────────────

class TestNDFLBrackets:
    """
    Verify _apply_ndfl_brackets() against hand-calculated values at each
    bracket boundary and across spanning ranges.
    Source: Article 224(1) NK RF, Federal Law No. 176-FZ of 12.07.2024.
    """

    def test_zero_taxable(self):
        """Zero income → zero tax."""
        assert _apply_ndfl_brackets(0.0) == 0.0

    def test_negative_taxable(self):
        """Negative base → zero tax (clamped)."""
        assert _apply_ndfl_brackets(-50_000.0) == 0.0

    def test_bracket_1_midpoint(self):
        """RUB 1,200,000 — fully in 13 % bracket."""
        expected = 1_200_000.0 * 0.13
        assert abs(_apply_ndfl_brackets(1_200_000.0) - expected) < 1.0

    def test_bracket_1_upper_boundary(self):
        """Exactly RUB 2,400,000 — only 13 % bracket applies."""
        expected = 2_400_000.0 * 0.13
        assert abs(_apply_ndfl_brackets(2_400_000.0) - expected) < 1.0

    def test_bracket_2_spans(self):
        """RUB 3,000,000 — spans bracket 1 (13 %) and bracket 2 (15 %)."""
        expected = (
            2_400_000.0 * 0.13
            + (3_000_000.0 - 2_400_000.0) * 0.15
        )
        assert abs(_apply_ndfl_brackets(3_000_000.0) - expected) < 1.0

    def test_bracket_2_upper_boundary(self):
        """Exactly RUB 5,000,000 — spans brackets 1 and 2."""
        expected = (
            2_400_000.0 * 0.13
            + (5_000_000.0 - 2_400_000.0) * 0.15
        )
        assert abs(_apply_ndfl_brackets(5_000_000.0) - expected) < 1.0

    def test_bracket_3_spans(self):
        """RUB 10,000,000 — spans brackets 1, 2, and 3 (18 %)."""
        expected = (
            2_400_000.0 * 0.13
            + (5_000_000.0 - 2_400_000.0) * 0.15
            + (10_000_000.0 - 5_000_000.0) * 0.18
        )
        assert abs(_apply_ndfl_brackets(10_000_000.0) - expected) < 1.0

    def test_bracket_4_spans(self):
        """RUB 30,000,000 — spans brackets 1–4 (20 %)."""
        expected = (
            2_400_000.0 * 0.13
            + (5_000_000.0 - 2_400_000.0) * 0.15
            + (20_000_000.0 - 5_000_000.0) * 0.18
            + (30_000_000.0 - 20_000_000.0) * 0.20
        )
        assert abs(_apply_ndfl_brackets(30_000_000.0) - expected) < 1.0

    def test_all_brackets(self):
        """RUB 60,000,000 — spans all five brackets including 22 %."""
        expected = (
            2_400_000.0 * 0.13
            + (5_000_000.0 - 2_400_000.0) * 0.15
            + (20_000_000.0 - 5_000_000.0) * 0.18
            + (50_000_000.0 - 20_000_000.0) * 0.20
            + (60_000_000.0 - 50_000_000.0) * 0.22
        )
        assert abs(_apply_ndfl_brackets(60_000_000.0) - expected) < 1.0


# ─────────────────────────────────────────────────────────────────────────────
# 2. EmployeeSalary — low / mid / high gross
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployeeSalary:
    """
    Private-sector employees: NDFL withheld on full gross, zero employee social.
    Net = gross − NDFL.  At 13 % flat rate (below RUB 200k/month), net = 87 % of gross.
    """

    def test_low_gross_50k(self):
        """RUB 50,000/month — annual RUB 600,000, fully in 13 % bracket."""
        net = compute_net_monthly(50_000.0, "EmployeeSalary", 1.0)
        expected = 50_000.0 * (1 - 0.13)
        assert abs(net - expected) < 1.0, f"Expected ~{expected:.2f}, got {net}"

    def test_mid_gross_250k(self):
        """RUB 250,000/month — annual RUB 3,000,000, crosses into 15 % bracket."""
        net = compute_net_monthly(250_000.0, "EmployeeSalary", 1.0)
        annual_ndfl = (
            2_400_000.0 * 0.13
            + (3_000_000.0 - 2_400_000.0) * 0.15
        )
        expected_net_monthly = (3_000_000.0 - annual_ndfl) / 12
        assert abs(net - expected_net_monthly) < 1.0

    def test_high_gross_600k(self):
        """RUB 600,000/month — annual RUB 7,200,000, crosses into 18 % bracket."""
        net = compute_net_monthly(600_000.0, "EmployeeSalary", 1.0)
        annual_ndfl = (
            2_400_000.0 * 0.13
            + (5_000_000.0 - 2_400_000.0) * 0.15
            + (7_200_000.0 - 5_000_000.0) * 0.18
        )
        expected_net_monthly = (7_200_000.0 - annual_ndfl) / 12
        assert abs(net - expected_net_monthly) < 1.0

    def test_net_never_exceeds_gross(self):
        for gross in [30_000.0, 100_000.0, 300_000.0, 700_000.0, 2_000_000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net <= gross + 0.01, f"Net {net} exceeds gross {gross}"

    def test_monotonically_increasing(self):
        prev_net = 0.0
        for gross in [30_000.0, 100_000.0, 250_000.0, 500_000.0, 1_000_000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net >= prev_net - 0.01, (
                f"Monotonicity violated: net {net} < prev {prev_net} at gross {gross}"
            )
            prev_net = net


# ─────────────────────────────────────────────────────────────────────────────
# 3. CivilServant — taxed identically to EmployeeSalary
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    Civil servants and private-sector employees are taxed identically under
    Article 224(1) NK RF — same NDFL scale, no employee social deduction.
    """

    def test_low_gross_40k(self):
        """RUB 40,000/month — typical civil servant salary, 13 % NDFL."""
        net = compute_net_monthly(40_000.0, "CivilServant", 1.0)
        expected = 40_000.0 * 0.87
        assert abs(net - expected) < 1.0

    def test_mid_gross_150k(self):
        """RUB 150,000/month — annual RUB 1,800,000, fully in 13 % bracket."""
        net = compute_net_monthly(150_000.0, "CivilServant", 1.0)
        expected = 150_000.0 * 0.87
        assert abs(net - expected) < 1.0

    def test_high_gross_500k(self):
        """RUB 500,000/month — annual RUB 6,000,000, in 18 % bracket."""
        net = compute_net_monthly(500_000.0, "CivilServant", 1.0)
        annual_ndfl = (
            2_400_000.0 * 0.13
            + (5_000_000.0 - 2_400_000.0) * 0.15
            + (6_000_000.0 - 5_000_000.0) * 0.18
        )
        expected = (6_000_000.0 - annual_ndfl) / 12
        assert abs(net - expected) < 1.0

    def test_civil_servant_equals_employee_salary(self):
        """
        CivilServant and EmployeeSalary must produce identical net for any gross —
        Russian tax law makes no distinction between the two.
        Source: Article 224(1) NK RF applies to all employment income.
        """
        for gross in [50_000.0, 200_000.0, 500_000.0, 1_500_000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_cs = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net_emp == net_cs, (
                f"CivilServant net {net_cs} ≠ EmployeeSalary net {net_emp} at gross {gross}"
            )

    def test_net_never_exceeds_gross(self):
        for gross in [40_000.0, 150_000.0, 500_000.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net <= gross + 0.01

    def test_monotonically_increasing(self):
        prev_net = 0.0
        for gross in [40_000.0, 100_000.0, 250_000.0, 500_000.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net >= prev_net - 0.01
            prev_net = net


# ─────────────────────────────────────────────────────────────────────────────
# 4. SelfEmployedIncome — IP на ОСНО
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    Self-employed IPs on ОСНО:
        - Pay fixed social contributions of RUB 53,658/year + 1 % on income
          above RUB 300,000 (capped at RUB 300,888).
        - NDFL applied to gross minus social minus 20 % professional deduction.
        - Net = gross − social − NDFL.

    At low incomes (annual < 300,000 RUB) the fixed contribution dominates and
    net may be substantially lower than for an equivalent employee.
    """

    def test_low_gross_25k(self):
        """
        RUB 25,000/month — annual RUB 300,000.
        Social = RUB 53,658 (fixed; no 1 % surcharge at exactly the threshold).
        """
        net = compute_net_monthly(25_000.0, "SelfEmployedIncome", 1.0)
        annual_gross = 300_000.0
        social = _SE_FIXED_CONTRIBUTION_ANNUAL  # no 1 % at boundary
        after_social = annual_gross - social
        prof_ded = after_social * 0.20
        ndfl_base = max(0.0, after_social - prof_ded)
        ndfl = _apply_ndfl_brackets(ndfl_base)
        expected_monthly = (annual_gross - social - ndfl) / 12
        assert abs(net - expected_monthly) < 1.0

    def test_mid_gross_150k(self):
        """
        RUB 150,000/month — annual RUB 1,800,000.
        Social = RUB 53,658 + 1 % × (1,800,000 − 300,000) = 53,658 + 15,000.
        """
        net = compute_net_monthly(150_000.0, "SelfEmployedIncome", 1.0)
        annual_gross = 1_800_000.0
        social = _SE_FIXED_CONTRIBUTION_ANNUAL + (1_800_000.0 - 300_000.0) * 0.01
        after_social = annual_gross - social
        prof_ded = after_social * 0.20
        ndfl_base = max(0.0, after_social - prof_ded)
        ndfl = _apply_ndfl_brackets(ndfl_base)
        expected_monthly = (annual_gross - social - ndfl) / 12
        assert abs(net - expected_monthly) < 1.0

    def test_high_gross_500k(self):
        """
        RUB 500,000/month — annual RUB 6,000,000.
        Surcharge: 1 % × (6,000,000 − 300,000) = RUB 57,000 — the RUB 300,888
        cap does NOT bind here.  (The previous version of this test hardcoded
        social = fixed + CAP on the false premise that the cap binds at 6M;
        per Article 430(1.2)(2) NK RF — and per this file's own
        TestSEContributions.test_surcharge_cap_threshold_income — the cap only
        binds above RUB 30,388,800 annual.  The engine was correct; the
        expected value was overstating social by RUB 243,888/yr, which
        cascaded through the 20 % professional deduction and the NDFL
        brackets to a 17,885.12 RUB/month discrepancy.)
        """
        net = compute_net_monthly(500_000.0, "SelfEmployedIncome", 1.0)
        annual_gross = 6_000_000.0
        surcharge = min(
            _SE_SURCHARGE_CAP_ANNUAL,
            0.01 * max(0.0, annual_gross - _SE_SURCHARGE_THRESHOLD_ANNUAL),
        )
        social = _SE_FIXED_CONTRIBUTION_ANNUAL + surcharge
        after_social = annual_gross - social
        prof_ded = after_social * 0.20
        ndfl_base = max(0.0, after_social - prof_ded)
        ndfl = _apply_ndfl_brackets(ndfl_base)
        expected_monthly = (annual_gross - social - ndfl) / 12
        assert abs(net - expected_monthly) < 1.0

    def test_very_high_gross_3m_surcharge_cap_binds(self):
        """
        RUB 3,000,000/month — annual RUB 36,000,000, above the RUB 30,388,800
        threshold where the 1 % surcharge cap genuinely binds:
        1 % × (36,000,000 − 300,000) = 357,000 → capped at RUB 300,888.
        Exercises the capped branch of the min() end-to-end through
        compute_net_monthly (TestSEContributions covers it only at the
        _se_social_annual level), including the upper NDFL brackets.
        """
        net = compute_net_monthly(3_000_000.0, "SelfEmployedIncome", 1.0)
        annual_gross = 36_000_000.0
        surcharge = min(
            _SE_SURCHARGE_CAP_ANNUAL,
            0.01 * max(0.0, annual_gross - _SE_SURCHARGE_THRESHOLD_ANNUAL),
        )
        assert surcharge == _SE_SURCHARGE_CAP_ANNUAL  # premise: cap binds here
        social = _SE_FIXED_CONTRIBUTION_ANNUAL + surcharge
        after_social = annual_gross - social
        prof_ded = after_social * 0.20
        ndfl_base = max(0.0, after_social - prof_ded)
        ndfl = _apply_ndfl_brackets(ndfl_base)
        expected_monthly = (annual_gross - social - ndfl) / 12
        assert abs(net - expected_monthly) < 1.0

    def test_self_employed_lower_net_at_low_income(self):
        """
        At low gross levels (below ~RUB 230,000/month) the IP fixed social
        contribution (RUB 53,658/year) dominates and produces a lower net than
        for an equivalent employee who pays zero social contributions.

        At higher gross levels the 20 % professional deduction (Article 221 NK RF)
        reduces the NDFL base enough that SE net can exceed employee net — this is
        economically correct behaviour and is tested separately below.
        """
        for gross in [50_000.0, 100_000.0, 200_000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se < net_emp, (
                f"At low gross {gross}: SE net {net_se} should be < Employee net {net_emp}"
            )

    def test_self_employed_higher_net_at_high_income(self):
        """
        Above ~RUB 230,000/month the 20 % professional deduction (Article 221 NK RF)
        reduces the NDFL base enough to offset the fixed social contribution.
        At these levels SE net exceeds employee net — a deliberate feature of
        Russian tax law, not a bug.

        Crossover verified empirically at ~RUB 225,000/month gross (2025 parameters).
        """
        for gross in [300_000.0, 500_000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se > net_emp, (
                f"At high gross {gross}: SE net {net_se} should exceed Employee net {net_emp} "
                f"due to 20 %% professional deduction (Article 221 NK RF)"
            )

    def test_net_never_exceeds_gross(self):
        for gross in [25_000.0, 150_000.0, 500_000.0, 1_000_000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net <= gross + 0.01

    def test_monotonically_increasing(self):
        prev_net = 0.0
        for gross in [25_000.0, 100_000.0, 200_000.0, 500_000.0, 1_000_000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net >= prev_net - 0.01, (
                f"SE monotonicity violated: net {net} < prev {prev_net} at gross {gross}"
            )
            prev_net = net


# ─────────────────────────────────────────────────────────────────────────────
# 5. SE social contribution ceiling and 1 % surcharge boundary tests
# ─────────────────────────────────────────────────────────────────────────────

class TestSEContributions:
    """Boundary tests for the IP fixed contribution and 1 % surcharge."""

    def test_below_surcharge_threshold(self):
        """
        Annual income ≤ RUB 300,000 → only fixed contribution applies.
        Source: Article 430(1.2)(2) NK RF.
        """
        social = _se_social_annual(250_000.0)
        assert social == _SE_FIXED_CONTRIBUTION_ANNUAL

    def test_at_surcharge_threshold(self):
        """
        Exactly RUB 300,000 → no 1 % surcharge (threshold is exclusive).
        """
        social = _se_social_annual(300_000.0)
        assert social == _SE_FIXED_CONTRIBUTION_ANNUAL

    def test_just_above_surcharge_threshold(self):
        """
        RUB 400,000 → 1 % × (400,000 − 300,000) = RUB 1,000 surcharge.
        """
        social = _se_social_annual(400_000.0)
        expected = _SE_FIXED_CONTRIBUTION_ANNUAL + 1_000.0
        assert abs(social - expected) < 0.01

    def test_surcharge_cap_applied(self):
        """
        Very high income (RUB 50,000,000) → surcharge capped at RUB 300,888.
        Source: Article 430(1.2)(2) NK RF, Federal Law No. 259-FZ of 08.08.2024.
        """
        social = _se_social_annual(50_000_000.0)
        expected = _SE_FIXED_CONTRIBUTION_ANNUAL + _SE_SURCHARGE_CAP_ANNUAL
        assert abs(social - expected) < 0.01

    def test_surcharge_cap_threshold_income(self):
        """
        The 1 % surcharge hits its cap of RUB 300,888 at income
        = RUB 300,000 + 300,888 / 0.01 = RUB 30,388,800.
        Above this point total social stays constant.
        """
        cap_income = _SE_SURCHARGE_THRESHOLD_ANNUAL + _SE_SURCHARGE_CAP_ANNUAL / 0.01
        social_at_cap = _se_social_annual(cap_income)
        social_above_cap = _se_social_annual(cap_income + 1_000_000.0)
        expected_total = _SE_FIXED_CONTRIBUTION_ANNUAL + _SE_SURCHARGE_CAP_ANNUAL
        assert abs(social_at_cap - expected_total) < 0.01
        assert abs(social_above_cap - expected_total) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 6. General edge cases
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross_employee(self):
        assert compute_net_monthly(0.0, "EmployeeSalary", 1.0) == 0.0

    def test_zero_gross_se(self):
        assert compute_net_monthly(0.0, "SelfEmployedIncome", 1.0) == 0.0

    def test_negative_gross_returns_zero(self):
        assert compute_net_monthly(-100_000.0, "EmployeeSalary", 1.0) == 0.0

    def test_net_never_exceeds_gross_all_types(self):
        """Net ≤ gross for all income types across a range of amounts."""
        for income_type in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            for gross in [10_000.0, 100_000.0, 500_000.0, 5_000_000.0]:
                net = compute_net_monthly(gross, income_type, 1.0)
                assert net <= gross + 0.01, (
                    f"{income_type}: net {net} > gross {gross}"
                )

    def test_monotone_all_types(self):
        """Higher gross → higher or equal net for all income types."""
        for income_type in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            prev = 0.0
            for gross in [20_000.0, 50_000.0, 200_000.0, 600_000.0, 2_000_000.0]:
                net = compute_net_monthly(gross, income_type, 1.0)
                assert net >= prev - 0.01, (
                    f"{income_type} monotonicity failed: {net} < {prev} at gross {gross}"
                )
                prev = net

    def test_fraction_scales_proportionally(self):
        """
        50 % fraction_of_time at RUB 200,000 gross should equal
        full-time at RUB 100,000 gross (same effective income).
        """
        net_half = compute_net_monthly(200_000.0, "EmployeeSalary", 0.5)
        net_full = compute_net_monthly(100_000.0, "EmployeeSalary", 1.0)
        assert abs(net_half - net_full) < 0.01, (
            f"Fraction scaling error: half-time {net_half} vs full-time {net_full}"
        )

    def test_fraction_zero_returns_zero(self):
        """fraction_of_time=0 → effective gross=0 → net=0."""
        assert compute_net_monthly(200_000.0, "EmployeeSalary", 0.0) == 0.0

    def test_result_is_finite(self):
        """Output must be a finite float for any valid input."""
        for gross in [1.0, 100_000.0, 10_000_000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert math.isfinite(net)


# ─────────────────────────────────────────────────────────────────────────────
# 7. Type guard — unsupported income types
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_rent_raises(self):
        with pytest.raises(ValueError, match="tax_engine_ru only handles"):
            compute_net_monthly(100_000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(200_000.0, "ManagementFee", 1.0)

    def test_empty_string_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(50_000.0, "", 1.0)

    def test_case_insensitive_employee(self):
        """Income type matching must be case-insensitive."""
        net_lower = compute_net_monthly(100_000.0, "employeesalary", 1.0)
        net_upper = compute_net_monthly(100_000.0, "EMPLOYEESALARY", 1.0)
        net_mixed = compute_net_monthly(100_000.0, "EmployeeSalary", 1.0)
        assert net_lower == net_upper == net_mixed

    def test_case_insensitive_civil_servant(self):
        net_lower = compute_net_monthly(100_000.0, "civilservant", 1.0)
        net_upper = compute_net_monthly(100_000.0, "CIVILSERVANT", 1.0)
        assert net_lower == net_upper

    def test_case_insensitive_se(self):
        net_lower = compute_net_monthly(100_000.0, "selfemployedincome", 1.0)
        net_mixed = compute_net_monthly(100_000.0, "SelfEmployedIncome", 1.0)
        assert net_lower == net_mixed


# ─────────────────────────────────────────────────────────────────────────────
# 8. get_employer_social_contribution_rate()
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRate:
    """
    Employer unified insurance contribution: 30 % below ceiling, 15.1 % above.
    Source: Article 425(3) NK RF; Government Decree No. 1457 of 31.10.2024.
    """

    def test_employee_salary_rate(self):
        rate = get_employer_social_contribution_rate("EmployeeSalary")
        assert rate == pytest.approx(0.30)

    def test_civil_servant_rate(self):
        """Civil servants are covered by the same unified tariff."""
        rate = get_employer_social_contribution_rate("CivilServant")
        assert rate == pytest.approx(0.30)

    def test_se_rate_is_zero(self):
        """
        Self-employed IPs pay their own fixed contributions — no employer rate.
        """
        rate = get_employer_social_contribution_rate("SelfEmployedIncome")
        assert rate == 0.0

    def test_invalid_type_raises(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("Freelancer")

    def test_case_insensitive(self):
        assert get_employer_social_contribution_rate("employeesalary") == pytest.approx(0.30)
        assert get_employer_social_contribution_rate("CIVILSERVANT") == pytest.approx(0.30)


# ─────────────────────────────────────────────────────────────────────────────
# 9. Part-time fraction
# ─────────────────────────────────────────────────────────────────────────────

class TestPartTime:

    def test_full_time_fraction_one(self):
        """fraction_of_time=1.0 is the default baseline."""
        net = compute_net_monthly(100_000.0, "EmployeeSalary", 1.0)
        assert net > 0.0

    def test_half_time_halves_effective_gross(self):
        """50 % fraction produces same net as 50 % of the gross at full-time."""
        net_half = compute_net_monthly(100_000.0, "EmployeeSalary", 0.5)
        net_full = compute_net_monthly(50_000.0, "EmployeeSalary", 1.0)
        assert abs(net_half - net_full) < 0.01

    def test_quarter_time(self):
        net_quarter = compute_net_monthly(200_000.0, "CivilServant", 0.25)
        net_full = compute_net_monthly(50_000.0, "CivilServant", 1.0)
        assert abs(net_quarter - net_full) < 0.01

    def test_se_part_time(self):
        """Part-time scaling also applies to SelfEmployedIncome."""
        net_half = compute_net_monthly(300_000.0, "SelfEmployedIncome", 0.5)
        net_full = compute_net_monthly(150_000.0, "SelfEmployedIncome", 1.0)
        assert abs(net_half - net_full) < 0.01