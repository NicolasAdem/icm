"""
test_tax_engine_jp.py
Unit tests for the Japanese Tax Engine (Tax Year 2025 / 令和7年).

Run with:
    python -m pytest icm/tests/tax/test_tax_engine_jp.py -v

Coverage:
    TestSpecSuccessCriteria   — EmployeeSalary plausibility ranges
    TestEdgeCases             — boundary conditions (zero, negative, floor, monotone)
    TestTypeGuard             — unsupported income types raise ValueError
    TestBreakdown             — breakdown() internal consistency
    TestPITBrackets           — _apply_pit_brackets() at every bracket boundary
    TestGoldenValues          — deterministic golden values for EmployeeSalary
    TestCivilServant          — CivilServant (kyosai) behaviour
    TestSelfEmployedIncome    — SelfEmployedIncome behaviour
    TestEmployerRates         — get_employer_social_contribution_rate()
    TestSocialContributionCeilings — boundary tests at the 厚生年金 and 健康保険 ceilings
    TestPartTime              — fraction parameter behaviour

All amounts are in JPY (Japan's tax system is JPY-native; FX conversion to
EUR is performed at the ICM presentation layer, NOT inside the engine).
"""

import pytest
from icm.backend.engines.tax.tax_engine_jp import (
    compute_net_monthly,
    breakdown,
    get_employer_social_contribution_rate,
    _apply_pit_brackets,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. Core success-criteria tests — EmployeeSalary plausibility ranges
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """Plausibility ranges anchored to published Japanese net-income calculators."""

    def test_low_gross_300k(self):
        """¥300,000/month gross (~¥3.6M annual) — net must be ¥225k–¥250k."""
        net = compute_net_monthly(300_000.0, "EmployeeSalary", 1.0)
        assert 225_000.0 <= net <= 250_000.0, f"Expected net in [225k, 250k], got {net}"

    def test_mid_gross_500k(self):
        """¥500,000/month gross (~¥6M annual) — net must be ¥370k–¥400k."""
        net = compute_net_monthly(500_000.0, "EmployeeSalary", 1.0)
        assert 370_000.0 <= net <= 400_000.0, f"Expected net in [370k, 400k], got {net}"

    def test_high_gross_1m(self):
        """¥1,000,000/month gross (~¥12M annual) — net must reflect meaningful taxation."""
        net = compute_net_monthly(1_000_000.0, "EmployeeSalary", 1.0)
        assert 680_000.0 <= net <= 730_000.0, (
            f"¥1M gross — net {net} outside plausible range [680k, 730k]"
        )

    def test_low_income_100k(self):
        """¥100,000/month gross — net must exceed the 25% floor and not exceed gross."""
        net = compute_net_monthly(100_000.0, "EmployeeSalary", 1.0)
        assert net >= 100_000.0 * 0.25, "Net fell below the 25% floor"
        assert net <= 100_000.0, "Net cannot exceed gross"


# ─────────────────────────────────────────────────────────────────────────────
# 2. Edge cases and boundary conditions
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross(self):
        """Zero gross income must return 0.0 without error."""
        assert compute_net_monthly(0.0, "EmployeeSalary", 1.0) == 0.0

    def test_negative_gross_treated_as_zero(self):
        """Negative gross is nonsensical; the engine clips at 0."""
        assert compute_net_monthly(-100_000.0, "EmployeeSalary", 1.0) == 0.0

    def test_floor_clamp_tiny_income(self):
        """For very low gross, net must be at least 25% of gross."""
        gross = 10_000.0
        net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
        assert net >= gross * 0.25 - 1.0   # ¥1 rounding tolerance

    def test_net_never_exceeds_gross_employee(self):
        """Net income must always be ≤ gross income for EmployeeSalary."""
        for gross in [50_000.0, 200_000.0, 500_000.0, 1_500_000.0, 5_000_000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net <= gross + 0.01, f"Net {net} exceeds gross {gross}"

    def test_net_never_exceeds_gross_all_types(self):
        """Net ≤ gross must hold for ALL income types at ALL income levels."""
        for it in ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]:
            for gross in [50_000.0, 150_000.0, 400_000.0, 800_000.0, 2_000_000.0]:
                net = compute_net_monthly(gross, it, 1.0)
                assert net <= gross + 0.01, (
                    f"{it} net {net} exceeds gross {gross}"
                )

    def test_monotonically_non_decreasing_employee(self):
        """Higher gross must always produce higher or equal net (EmployeeSalary)."""
        prev_net = 0.0
        for gross in [100_000.0, 200_000.0, 300_000.0, 500_000.0, 700_000.0,
                      1_000_000.0, 1_500_000.0, 3_000_000.0, 5_000_000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net >= prev_net - 0.01, (
                f"Net {net} < previous net {prev_net} (gross={gross})"
            )
            prev_net = net

    def test_monotonically_non_decreasing_all_types(self):
        """Monotonicity must hold for all income types."""
        for it in ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]:
            prev = 0.0
            for gross in [100_000.0, 250_000.0, 500_000.0, 800_000.0, 1_500_000.0]:
                net = compute_net_monthly(gross, it, 1.0)
                assert net >= prev - 0.01, (
                    f"{it} non-monotone at gross={gross}: net={net} prev={prev}"
                )
                prev = net


# ─────────────────────────────────────────────────────────────────────────────
# 3. Unsupported income type guard
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_rent_existing_raises(self):
        """Non-supported income types must raise ValueError."""
        with pytest.raises(ValueError, match="tax_engine_jp only handles"):
            compute_net_monthly(300_000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        """ManagementFee is not supported — must raise ValueError."""
        with pytest.raises(ValueError):
            compute_net_monthly(500_000.0, "ManagementFee", 1.0)

    def test_empty_string_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(300_000.0, "", 1.0)

    def test_case_insensitive_employee_salary(self):
        """Income type matching must be case-insensitive for EmployeeSalary."""
        net_lower = compute_net_monthly(300_000.0, "employeesalary", 1.0)
        net_upper = compute_net_monthly(300_000.0, "EMPLOYEESALARY", 1.0)
        net_mixed = compute_net_monthly(300_000.0, "EmployeeSalary", 1.0)
        assert net_lower == net_upper == net_mixed

    def test_case_insensitive_civil_servant(self):
        net_lower = compute_net_monthly(400_000.0, "civilservant", 1.0)
        net_mixed = compute_net_monthly(400_000.0, "CivilServant", 1.0)
        assert net_lower == net_mixed

    def test_case_insensitive_self_employed(self):
        net_lower = compute_net_monthly(400_000.0, "selfemployedincome", 1.0)
        net_mixed = compute_net_monthly(400_000.0, "SelfEmployedIncome", 1.0)
        assert net_lower == net_mixed

    def test_employer_rate_guard(self):
        """get_employer_social_contribution_rate must also raise on bad input."""
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("NotAnIncomeType")


# ─────────────────────────────────────────────────────────────────────────────
# 4. Breakdown helper internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_consistency_employee(self):
        """breakdown() must return a net_monthly consistent with compute_net_monthly()."""
        b = breakdown(500_000.0, "EmployeeSalary")
        expected_net = compute_net_monthly(500_000.0, "EmployeeSalary", 1.0)
        assert b["net_monthly"] == expected_net

    def test_breakdown_consistency_civil_servant(self):
        b = breakdown(500_000.0, "CivilServant")
        expected_net = compute_net_monthly(500_000.0, "CivilServant", 1.0)
        assert b["net_monthly"] == expected_net

    def test_breakdown_consistency_self_employed(self):
        b = breakdown(400_000.0, "SelfEmployedIncome")
        expected_net = compute_net_monthly(400_000.0, "SelfEmployedIncome", 1.0)
        assert b["net_monthly"] == expected_net

    def test_breakdown_required_fields(self):
        required_keys = {
            "gross_monthly", "income_type", "social_monthly", "social_annual",
            "employment_deduction", "basic_deduction", "net_taxable",
            "national_tax_annual", "inhabitant_tax_annual", "total_tax_annual",
            "net_monthly", "effective_rate_pct",
        }
        b = breakdown(500_000.0, "EmployeeSalary")
        assert required_keys.issubset(b.keys())

    def test_breakdown_zero_gross(self):
        """breakdown of zero gross returns the zero-form dict without errors."""
        b = breakdown(0.0, "EmployeeSalary")
        assert b["net_monthly"] == 0.0
        assert b["social_monthly"] == 0.0
        assert b["national_tax_annual"] == 0.0

    def test_breakdown_social_rate_employee(self):
        """At ¥400,000 (well below all ceilings), employee social ≈ 15.30%."""
        # 厚生年金 9.15% + 健保 4.955% + 介護 0.795% + 雇用 0.55% = 15.45%
        b = breakdown(400_000.0, "EmployeeSalary")
        expected = 400_000.0 * (0.0915 + 0.04955 + 0.00795 + 0.0055)
        assert abs(b["social_monthly"] - expected) < 1.0

    def test_breakdown_no_employment_deduction_for_se(self):
        """Self-employed have NO 給与所得控除 — it must be 0."""
        b = breakdown(400_000.0, "SelfEmployedIncome")
        assert b["employment_deduction"] == 0.0

    def test_breakdown_employment_deduction_capped(self):
        """At very high incomes, 給与所得控除 is capped at ¥1,950,000/year."""
        b = breakdown(1_000_000.0, "EmployeeSalary")    # ¥12M annual > ¥8.5M
        assert b["employment_deduction"] == 1_950_000.0

    def test_breakdown_basic_deduction_tiers(self):
        """The 2025 tiered 基礎控除 schedule must produce different values per tier."""
        # Tier ≤ ¥1.32M employment income: ¥950,000
        b_low = breakdown(150_000.0, "EmployeeSalary")
        # ~¥1.8M annual salary → after ¥650k deduction → ¥1.15M employment income → tier 1
        assert b_low["basic_deduction"] == 950_000.0

        # Tier > ¥6.55M employment income → ¥580,000
        b_high = breakdown(1_000_000.0, "EmployeeSalary")
        assert b_high["basic_deduction"] == 580_000.0


# ─────────────────────────────────────────────────────────────────────────────
# 5. PIT bracket schedule unit tests
# ─────────────────────────────────────────────────────────────────────────────

class TestPITBrackets:
    """Test the base 7-bracket schedule (excludes the 2.1% surtax)."""

    def test_zero_taxable(self):
        assert _apply_pit_brackets(0.0) == 0.0

    def test_negative_taxable(self):
        assert _apply_pit_brackets(-100.0) == 0.0

    def test_within_first_bracket(self):
        """Income fully within the 5% bracket."""
        taxable = 1_000_000.0
        assert abs(_apply_pit_brackets(taxable) - 1_000_000.0 * 0.05) < 0.01

    def test_at_first_bracket_boundary(self):
        """Exactly ¥1,950,000 — only the 5% bracket applies."""
        expected = 1_950_000.0 * 0.05
        assert abs(_apply_pit_brackets(1_950_000.0) - expected) < 0.01

    def test_at_second_bracket_boundary(self):
        """Exactly ¥3,300,000 — 5% and 10% brackets only."""
        expected = 1_950_000.0 * 0.05 + (3_300_000.0 - 1_950_000.0) * 0.10
        assert abs(_apply_pit_brackets(3_300_000.0) - expected) < 0.01

    def test_at_top_bracket_boundary(self):
        """Exactly ¥40,000,000 — all but the 45% bracket apply."""
        expected = (
            1_950_000.0 * 0.05
            + (3_300_000.0 - 1_950_000.0) * 0.10
            + (6_950_000.0 - 3_300_000.0) * 0.20
            + (9_000_000.0 - 6_950_000.0) * 0.23
            + (18_000_000.0 - 9_000_000.0) * 0.33
            + (40_000_000.0 - 18_000_000.0) * 0.40
        )
        assert abs(_apply_pit_brackets(40_000_000.0) - expected) < 0.01

    def test_in_top_bracket(self):
        """¥50M taxable — top 45% bracket applies on ¥10M excess."""
        expected = (
            1_950_000.0 * 0.05
            + (3_300_000.0 - 1_950_000.0) * 0.10
            + (6_950_000.0 - 3_300_000.0) * 0.20
            + (9_000_000.0 - 6_950_000.0) * 0.23
            + (18_000_000.0 - 9_000_000.0) * 0.33
            + (40_000_000.0 - 18_000_000.0) * 0.40
            + (50_000_000.0 - 40_000_000.0) * 0.45
        )
        assert abs(_apply_pit_brackets(50_000_000.0) - expected) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 6. Golden values — deterministic regression anchors
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values for tax year 2025 parameters.
    These must remain stable across all future refactors. Any change here
    requires a documented rationale (e.g. a tax-law update).

    Anchors validated against published 2025 Japanese net-income calculators
    and the engine's own breakdown decomposition.
    """

    def test_300k_golden_employee(self):
        """¥300,000 gross/month → net ¥236,858.07 (Tax Year 2025)."""
        net = compute_net_monthly(300_000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(236_858.07, abs=1.0)

    def test_500k_golden_employee(self):
        """¥500,000 gross/month → net ¥382,180.52 (Tax Year 2025)."""
        net = compute_net_monthly(500_000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(382_180.52, abs=1.0)

    def test_1m_golden_employee(self):
        """¥1,000,000 gross/month → net ¥706,751.33 (Tax Year 2025)."""
        net = compute_net_monthly(1_000_000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(706_751.33, abs=1.0)


# ─────────────────────────────────────────────────────────────────────────────
# 7. CivilServant — kyosai (共済組合) behaviour
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    Japanese civil servants (公務員) pay social contributions through 共済組合
    (kyosai) at ~15.65% employee share (FY2025 一般組合員, age 40–64).
    Income tax brackets, employment deduction, and basic deduction are
    IDENTICAL to private-sector employees — only the social-insurance
    vehicle differs.
    """

    def test_civil_servant_low(self):
        """¥250,000 gross — net must be in plausible range."""
        net = compute_net_monthly(250_000.0, "CivilServant", 1.0)
        assert 180_000.0 <= net <= 220_000.0, (
            f"CivilServant ¥250k — net {net} outside plausible range"
        )

    def test_civil_servant_mid(self):
        """¥500,000 gross — net in plausible range."""
        net = compute_net_monthly(500_000.0, "CivilServant", 1.0)
        assert 365_000.0 <= net <= 400_000.0, (
            f"CivilServant ¥500k — net {net} outside plausible range"
        )

    def test_civil_servant_high(self):
        """¥1,000,000 gross — net in plausible range."""
        net = compute_net_monthly(1_000_000.0, "CivilServant", 1.0)
        assert 680_000.0 <= net <= 750_000.0, (
            f"CivilServant ¥1M — net {net} outside plausible range"
        )

    def test_civil_servant_golden_500k(self):
        """¥500,000 gross/month → net ¥381,407.62 (Tax Year 2025)."""
        net = compute_net_monthly(500_000.0, "CivilServant", 1.0)
        assert net == pytest.approx(381_407.62, abs=1.0)

    def test_civil_servant_close_to_employee_at_low_income(self):
        """
        At low income (well below all ceilings), CivilServant and EmployeeSalary
        nets are similar — both lose ~15-16% to social insurance.
        Within ¥2,000/month of each other.
        """
        for gross in [200_000.0, 350_000.0, 500_000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_cs  = compute_net_monthly(gross, "CivilServant", 1.0)
            assert abs(net_emp - net_cs) <= 2_000.0, (
                f"At ¥{gross:,.0f}: EmployeeSalary={net_emp:,.0f} vs "
                f"CivilServant={net_cs:,.0f} differ by more than ¥2,000"
            )


# ─────────────────────────────────────────────────────────────────────────────
# 8. SelfEmployedIncome — 国民年金 + 国民健康保険 behaviour
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    Japanese self-employed (個人事業主 / 第1号被保険者) pay:
        - 国民年金: flat ¥17,510/month (FY2025)
        - 国民健康保険: ~10% of taxable income, capped at ¥1,090,000/year/household

    They have NO 給与所得控除 (the engine treats their gross as already net of
    必要経費), only the tiered 基礎控除. They are NOT covered by 雇用保険,
    労災保険, 厚生年金, or 健康保険.

    Net income is generally LOWER than an employee at the same gross because:
      - 国民年金 ¥17,510 is regressive at low incomes
      - No 給与所得控除 reduces taxable income
      - 国民健康保険 ~10% > 健康保険 4.955%
    """

    def test_self_employed_low(self):
        """¥200,000 gross — net in plausible range."""
        net = compute_net_monthly(200_000.0, "SelfEmployedIncome", 1.0)
        assert 130_000.0 <= net <= 160_000.0, (
            f"SelfEmployed ¥200k — net {net} outside plausible range"
        )

    def test_self_employed_mid(self):
        """¥500,000 gross — net in plausible range."""
        net = compute_net_monthly(500_000.0, "SelfEmployedIncome", 1.0)
        assert 330_000.0 <= net <= 370_000.0, (
            f"SelfEmployed ¥500k — net {net} outside plausible range"
        )

    def test_self_employed_high(self):
        """¥1,000,000 gross — net in plausible range."""
        net = compute_net_monthly(1_000_000.0, "SelfEmployedIncome", 1.0)
        assert 620_000.0 <= net <= 690_000.0, (
            f"SelfEmployed ¥1M — net {net} outside plausible range"
        )

    def test_self_employed_lower_net_than_employee(self):
        """
        At equivalent gross above the part-time floor, a self-employed person
        takes home less than an employee.
        """
        for gross in [400_000.0, 600_000.0, 1_000_000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se < net_emp, (
                f"At gross ¥{gross:,.0f}: SelfEmployed net {net_se:,.2f} "
                f"should be < EmployeeSalary net {net_emp:,.2f}"
            )

    def test_self_employed_golden_500k(self):
        """¥500,000 gross/month → net ¥351,209.14 (Tax Year 2025)."""
        net = compute_net_monthly(500_000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(351_209.14, abs=1.0)


# ─────────────────────────────────────────────────────────────────────────────
# 9. Employer social contribution rates
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRates:
    """
    get_employer_social_contribution_rate() returns the total employer-side
    rate. Validates the contract for each income type.
    """

    def test_employer_rate_employee(self):
        """
        EmployeeSalary: 厚年 9.15% + 健保 4.955% + 介護 0.795% + 雇用 0.90%
                       + 労災 0.30% + 子ども 0.36% = 16.46%
        """
        rate = get_employer_social_contribution_rate("EmployeeSalary")
        assert rate == pytest.approx(0.1646, abs=0.001)

    def test_employer_rate_civil_servant(self):
        """
        CivilServant: kyosai employer share 15.645% + 子ども 0.36% = 16.005%.
        Civil servants are NOT covered by 雇用 or 労災.
        """
        rate = get_employer_social_contribution_rate("CivilServant")
        assert rate == pytest.approx(0.16005, abs=0.001)

    def test_employer_rate_self_employed(self):
        """SelfEmployedIncome: no employer, rate = 0."""
        rate = get_employer_social_contribution_rate("SelfEmployedIncome")
        assert rate == 0.0

    def test_employer_rate_case_insensitive(self):
        r1 = get_employer_social_contribution_rate("EMPLOYEESALARY")
        r2 = get_employer_social_contribution_rate("EmployeeSalary")
        r3 = get_employer_social_contribution_rate("employeesalary")
        assert r1 == r2 == r3

    def test_employer_rate_positive_for_workers(self):
        """Sanity: employer rate must be > 0 for both worker types."""
        assert get_employer_social_contribution_rate("EmployeeSalary") > 0.1
        assert get_employer_social_contribution_rate("CivilServant") > 0.1


# ─────────────────────────────────────────────────────────────────────────────
# 10. Social contribution ceiling boundary tests
# ─────────────────────────────────────────────────────────────────────────────

class TestSocialContributionCeilings:
    """
    Japan has two distinct social-insurance ceilings:
        - 厚生年金 cap: 標準報酬月額 ¥650,000/month
        - 健康保険 cap (also applies to 介護): 標準報酬月額 ¥1,390,000/month
    Above each cap, the corresponding contribution stops growing.
    雇用保険 has NO ceiling.
    """

    def test_kosei_nenkin_ceiling_below(self):
        """Just BELOW the ¥650,000 厚生年金 ceiling — full rate still applies."""
        b = breakdown(640_000.0, "EmployeeSalary")
        # 厚生年金 portion ≈ 640,000 × 0.0915 = ¥58,560
        # Total social ≈ 640k × (0.0915 + 0.04955 + 0.00795 + 0.0055)
        expected_total = 640_000.0 * (0.0915 + 0.04955 + 0.00795 + 0.0055)
        assert abs(b["social_monthly"] - expected_total) < 1.0

    def test_kosei_nenkin_ceiling_above(self):
        """ABOVE the ¥650,000 厚生年金 ceiling — pension portion fixed at ceiling."""
        b = breakdown(800_000.0, "EmployeeSalary")
        # Pension capped at 650k × 9.15% = ¥59,475
        # Health/care/employment still scale with gross (under ¥1.39M cap, no 雇用 cap)
        expected = (
            650_000.0 * 0.0915
            + 800_000.0 * 0.04955
            + 800_000.0 * 0.00795
            + 800_000.0 * 0.0055
        )
        assert abs(b["social_monthly"] - expected) < 1.0

    def test_kenpo_ceiling_below(self):
        """Just BELOW the ¥1,390,000 健康保険 ceiling."""
        b = breakdown(1_300_000.0, "EmployeeSalary")
        # Pension already capped at 650k; health/care still scales.
        expected = (
            650_000.0 * 0.0915
            + 1_300_000.0 * 0.04955
            + 1_300_000.0 * 0.00795
            + 1_300_000.0 * 0.0055
        )
        assert abs(b["social_monthly"] - expected) < 1.0

    def test_kenpo_ceiling_above(self):
        """ABOVE the ¥1,390,000 健康保険 ceiling — health portion capped."""
        b = breakdown(2_000_000.0, "EmployeeSalary")
        # Both pension and health are capped; only 雇用 (uncapped) scales.
        expected = (
            650_000.0 * 0.0915
            + 1_390_000.0 * 0.04955
            + 1_390_000.0 * 0.00795
            + 2_000_000.0 * 0.0055
        )
        assert abs(b["social_monthly"] - expected) < 1.0

    def test_ceiling_continuity(self):
        """
        Net at gross-just-above-ceiling must be HIGHER than gross-at-ceiling
        (because the marginal social burden drops to ~0.55% for 雇用 only).
        """
        net_at = compute_net_monthly(650_000.0, "EmployeeSalary", 1.0)
        net_above = compute_net_monthly(660_000.0, "EmployeeSalary", 1.0)
        assert net_above > net_at

    def test_kyosai_ceiling_civil_servant(self):
        """CivilServant kyosai contributions also cap at ¥650,000."""
        # Below ceiling: kyosai = gross × 15.645%
        b_below = breakdown(600_000.0, "CivilServant")
        assert abs(b_below["social_monthly"] - 600_000.0 * 0.15645) < 1.0
        # Above ceiling: kyosai = 650,000 × 15.645%
        b_above = breakdown(1_000_000.0, "CivilServant")
        assert abs(b_above["social_monthly"] - 650_000.0 * 0.15645) < 1.0


# ─────────────────────────────────────────────────────────────────────────────
# 11. Part-time fraction parameter
# ─────────────────────────────────────────────────────────────────────────────

class TestPartTime:
    """
    The `fraction` argument scales effective gross before tax computation.
    A 0.5 part-time worker at ¥600k gross should be equivalent (modulo rounding)
    to a full-time worker at ¥300k gross.
    """

    def test_part_time_equivalent_to_lower_full_time(self):
        net_full = compute_net_monthly(300_000.0, "EmployeeSalary", 1.0)
        net_half = compute_net_monthly(600_000.0, "EmployeeSalary", 0.5)
        assert abs(net_full - net_half) < 1.0

    def test_fraction_one_is_identity(self):
        net_no_arg = compute_net_monthly(400_000.0, "EmployeeSalary")
        net_explicit = compute_net_monthly(400_000.0, "EmployeeSalary", 1.0)
        assert net_no_arg == net_explicit

    def test_fraction_zero_returns_zero(self):
        assert compute_net_monthly(500_000.0, "EmployeeSalary", 0.0) == 0.0