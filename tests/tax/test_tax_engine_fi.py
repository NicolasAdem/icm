"""
test_tax_engine_fi.py
Unit tests for the Finnish Tax Engine (tax year 2025).

Run with:
    python -m pytest icm/tests/tax/test_tax_engine_fi.py -v

Coverage:
    TestSpecSuccessCriteria  — EmployeeSalary plausible-range checks (low/mid/high)
    TestEdgeCases            — boundary conditions (zero, negative, floor, monotone, net<=gross)
    TestTypeGuard            — unsupported income types raise ValueError; case-insensitivity
    TestBreakdown            — breakdown() internal consistency
    TestStateBrackets        — _apply_state_brackets() at every 2025 boundary
    TestEmployerRates        — get_employer_social_contribution_rate() per income type
    TestGoldenValues         — deterministic golden values for EmployeeSalary
    TestCivilServant         — CivilServant taxed identically to EmployeeSalary
    TestSelfEmployedIncome   — SelfEmployedIncome (YEL): low net, YEL ceiling boundary
    TestContributionCeilings — social-contribution boundary tests (YEL ceiling, päivärahamaksu floor)

All test amounts are EmployeeSalary, fraction=1.0 unless noted.

NB: Finland taxes public-sector employees identically to private-sector employees
and they pay the identical employee pension rate, so CivilServant net == EmployeeSalary
net. The two diverge only on the employer-side rate.
"""

import pytest
from icm.backend.engines.tax.tax_engine_fi import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _apply_state_brackets,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. Core success-criteria tests (low / mid / high, per income type)
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """Plausible 2025 net ranges, validated against Veronmaksajat's 2025 calculator."""

    def test_employee_low_1500(self):
        """EUR 1,500/month gross (low) — lightly taxed; net in [1,300, 1,450]."""
        net = compute_net_monthly(1500.0, "EmployeeSalary", 1.0)
        assert 1300.0 <= net <= 1450.0, f"Expected net in [1300, 1450], got {net}"

    def test_employee_mid_3500(self):
        """EUR 3,500/month gross (mid) — net in [2,400, 2,800]."""
        net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert 2400.0 <= net <= 2800.0, f"Expected net in [2400, 2800], got {net}"

    def test_employee_high_8000(self):
        """EUR 8,000/month gross (high) — meaningful taxation; net in [4,400, 5,400]."""
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert 4400.0 <= net <= 5400.0, f"Expected net in [4400, 5400], got {net}"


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
        """For very low gross, net must be at least the 35 % safety floor."""
        gross = 100.0
        net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
        assert net >= gross * 0.35 - 0.01   # 0.01 EUR rounding tolerance

    def test_fraction_scales_gross(self):
        """A part-time fraction must scale the effective gross before taxation."""
        full = compute_net_monthly(4000.0, "EmployeeSalary", 1.0)
        half = compute_net_monthly(4000.0, "EmployeeSalary", 0.5)
        # Half-time net equals full-time net computed on half the gross.
        assert half == pytest.approx(compute_net_monthly(2000.0, "EmployeeSalary", 1.0), abs=0.02)
        assert half < full

    def test_net_never_exceeds_gross(self):
        """Net income must always be <= gross income, for every income type."""
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            for gross in [500.0, 1500.0, 3000.0, 7500.0, 15000.0, 25000.0]:
                net = compute_net_monthly(gross, it, 1.0)
                assert net <= gross + 0.01, f"{it}: net {net} exceeds gross {gross}"

    def test_monotonically_increasing_net(self):
        """Higher gross must always produce higher or equal net (all income types)."""
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            prev_net = -1.0
            for gross in [500.0, 1000.0, 1500.0, 2150.0, 3000.0, 5000.0,
                          8000.0, 12000.0, 18000.0, 25000.0]:
                net = compute_net_monthly(gross, it, 1.0)
                assert net >= prev_net - 0.01, (
                    f"{it}: net {net} < previous net {prev_net} (gross={gross})"
                )
                prev_net = net


# ─────────────────────────────────────────────────────────────────────────────
# 3. Unsupported income type guard + case-insensitivity
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_rent_existing_raises(self):
        """Non-supported income types must raise ValueError."""
        with pytest.raises(ValueError, match="tax_engine_fi only handles"):
            compute_net_monthly(2000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        """ManagementFee is not supported — must raise ValueError."""
        with pytest.raises(ValueError):
            compute_net_monthly(4000.0, "ManagementFee", 1.0)

    def test_employer_rate_unsupported_raises(self):
        """The employer-rate function must also guard the income type."""
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("RentExisting")

    def test_case_insensitive_employee_salary(self):
        net_lower = compute_net_monthly(2150.0, "employeesalary", 1.0)
        net_upper = compute_net_monthly(2150.0, "EMPLOYEESALARY", 1.0)
        net_mixed = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
        assert net_lower == net_upper == net_mixed

    def test_case_insensitive_civil_servant(self):
        net_lower = compute_net_monthly(2500.0, "civilservant", 1.0)
        net_upper = compute_net_monthly(2500.0, "CIVILSERVANT", 1.0)
        net_mixed = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert net_lower == net_upper == net_mixed

    def test_case_insensitive_self_employed(self):
        net_lower = compute_net_monthly(3000.0, "selfemployedincome", 1.0)
        net_mixed = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert net_lower == net_mixed


# ─────────────────────────────────────────────────────────────────────────────
# 4. Breakdown helper internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_net_matches_compute(self):
        """breakdown() net_monthly must equal compute_net_monthly()."""
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            b = breakdown(3000.0, it)
            assert b["net_monthly"] == compute_net_monthly(3000.0, it, 1.0)

    def test_breakdown_fields_present(self):
        required_keys = {
            "gross_monthly", "income_type", "employee_contrib_monthly",
            "clean_earned_annual", "basic_deduction_annual", "taxable_annual",
            "state_tax_annual", "municipal_tax_annual", "medical_contr_annual",
            "church_tax_annual", "eitc_annual", "yle_tax_annual",
            "total_tax_annual", "monthly_tax", "net_monthly", "effective_rate_pct",
        }
        b = breakdown(2150.0)
        assert required_keys.issubset(b.keys())

    def test_breakdown_employee_pension_rate(self):
        """Employee pension should be 7.15 % of gross for EmployeeSalary."""
        b = breakdown(4000.0, "EmployeeSalary")
        expected_pension_monthly = round(4000.0 * 0.0715, 2)
        assert abs(b["pension_monthly"] - expected_pension_monthly) < 0.02

    def test_breakdown_church_tax_zero_by_default(self):
        """Church tax is opt-in; default model must levy 0."""
        b = breakdown(5000.0, "EmployeeSalary")
        assert b["church_tax_annual"] == 0.0

    def test_breakdown_yle_capped(self):
        """Yle tax must be capped at EUR 160/year for a high earner."""
        b = breakdown(6000.0, "EmployeeSalary")
        assert b["yle_tax_annual"] == 160.0

    def test_breakdown_zero_gross(self):
        """Zero gross returns an all-zero breakdown without error."""
        b = breakdown(0.0, "EmployeeSalary")
        assert b["net_monthly"] == 0.0
        assert b["total_tax_annual"] == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 5. State income-tax bracket schedule unit tests (2025)
# ─────────────────────────────────────────────────────────────────────────────

class TestStateBrackets:

    def test_zero_taxable(self):
        assert _apply_state_brackets(0.0) == 0.0

    def test_within_first_bracket(self):
        """Income fully within the 12.64 % bottom band."""
        taxable = 10_000.0
        assert abs(_apply_state_brackets(taxable) - 10_000.0 * 0.1264) < 0.01

    def test_at_first_boundary_21200(self):
        """Exactly EUR 21,200 — only the 12.64 % band applies."""
        expected = 21_200.0 * 0.1264
        assert abs(_apply_state_brackets(21_200.0) - expected) < 0.01

    def test_spans_two_brackets(self):
        """Income spanning the 12.64 % and 19.00 % bands."""
        taxable = 25_000.0
        expected = (21_200.0 * 0.1264) + ((25_000.0 - 21_200.0) * 0.1900)
        assert abs(_apply_state_brackets(taxable) - expected) < 0.01

    def test_at_solidarity_boundary_150000(self):
        """Exactly EUR 150,000 — top 'solidarity' step not yet entered."""
        expected = (
            21_200.0 * 0.1264
            + (31_500.0 - 21_200.0) * 0.1900
            + (52_100.0 - 31_500.0) * 0.3025
            + (88_200.0 - 52_100.0) * 0.3400
            + (150_000.0 - 88_200.0) * 0.4175
        )
        assert abs(_apply_state_brackets(150_000.0) - expected) < 0.01

    def test_spans_all_brackets(self):
        """Income into the top 44.25 % 'solidarity' step."""
        taxable = 200_000.0
        expected = (
            21_200.0 * 0.1264
            + (31_500.0 - 21_200.0) * 0.1900
            + (52_100.0 - 31_500.0) * 0.3025
            + (88_200.0 - 52_100.0) * 0.3400
            + (150_000.0 - 88_200.0) * 0.4175
            + (200_000.0 - 150_000.0) * 0.4425
        )
        assert abs(_apply_state_brackets(taxable) - expected) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 6. Employer social contribution rates
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRates:

    def test_employee_employer_rate(self):
        """Private-sector composite ~20.56 % (TyEL 17.38 + health 1.87 + unemp 0.61 + other 0.70)."""
        rate = get_employer_social_contribution_rate("EmployeeSalary")
        assert rate == pytest.approx(0.2056, abs=0.0001)

    def test_civil_servant_employer_rate(self):
        """Public-sector composite ~20.02 % (Keva 16.84 + health 1.87 + unemp 0.61 + other 0.70)."""
        rate = get_employer_social_contribution_rate("CivilServant")
        assert rate == pytest.approx(0.2002, abs=0.0001)

    def test_self_employed_employer_rate_zero(self):
        """A self-employed person has no employer — rate is 0."""
        assert get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0

    def test_employer_rate_case_insensitive(self):
        assert (
            get_employer_social_contribution_rate("employeesalary")
            == get_employer_social_contribution_rate("EmployeeSalary")
        )


# ─────────────────────────────────────────────────────────────────────────────
# 7. Golden values — EmployeeSalary (deterministic regression anchors, 2025 params)
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values for the 2025 Finnish tax parameters.
    These must remain stable across all future refactors. They are produced by the
    engine's own deterministic computation; the plausible-range tests above provide
    the independent external sanity check against Veronmaksajat's 2025 calculator.
    """

    def test_2150_golden(self):
        net = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(1822.34, abs=0.02)

    def test_3500_golden(self):
        net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(2611.15, abs=0.02)

    def test_5000_golden(self):
        net = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(3410.14, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 8. CivilServant — taxed identically to EmployeeSalary (employee side)
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    Finnish public-sector employees (Keva / JuEL) are taxed identically to private
    employees and pay the identical 7.15 % employee pension rate. Net take-home
    therefore equals EmployeeSalary; only the employer-side rate differs.
    """

    def test_civil_servant_low_1500(self):
        net = compute_net_monthly(1500.0, "CivilServant", 1.0)
        assert 1300.0 <= net <= 1450.0, f"CivilServant 1500 net {net} outside [1300,1450]"

    def test_civil_servant_mid_3500(self):
        net = compute_net_monthly(3500.0, "CivilServant", 1.0)
        assert 2400.0 <= net <= 2800.0, f"CivilServant 3500 net {net} outside [2400,2800]"

    def test_civil_servant_high_8000(self):
        net = compute_net_monthly(8000.0, "CivilServant", 1.0)
        assert 4400.0 <= net <= 5400.0, f"CivilServant 8000 net {net} outside [4400,5400]"

    def test_civil_servant_equals_employee(self):
        """Net must be IDENTICAL to EmployeeSalary at every gross."""
        for gross in [1000.0, 2000.0, 2500.0, 3500.0, 5000.0, 8000.0]:
            emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            civ = compute_net_monthly(gross, "CivilServant", 1.0)
            assert civ == emp, f"CivilServant {civ} != EmployeeSalary {emp} at gross {gross}"

    def test_civil_servant_golden_2500(self):
        net = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert net == pytest.approx(2030.33, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 9. SelfEmployedIncome — YEL system
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    Finnish self-employed pay YEL pension at 24.10 % of confirmed YEL income
    (työtulo), clamped to the 2025 floor (EUR 9,208.43) and ceiling
    (EUR 209,125.00). Because YEL (24.10 %) far exceeds the employee contribution
    burden (~7.74 % + health), net income is materially lower at equivalent gross.
    """

    def test_self_employed_low_1500(self):
        net = compute_net_monthly(1500.0, "SelfEmployedIncome", 1.0)
        assert 1000.0 <= net <= 1250.0, f"SE 1500 net {net} outside [1000,1250]"

    def test_self_employed_mid_3000(self):
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert 1700.0 <= net <= 2200.0, f"SE 3000 net {net} outside [1700,2200]"

    def test_self_employed_high_8000(self):
        net = compute_net_monthly(8000.0, "SelfEmployedIncome", 1.0)
        assert 3600.0 <= net <= 4600.0, f"SE 8000 net {net} outside [3600,4600]"

    def test_self_employed_net_never_exceeds_gross(self):
        for gross in [1500.0, 3000.0, 5000.0, 8000.0, 25000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net <= gross + 0.01, f"SE net {net} exceeds gross {gross}"

    def test_self_employed_lower_net_than_employee(self):
        """At equivalent gross, SE takes home less than an employee (24.10 % YEL vs 7.74 %)."""
        for gross in [2500.0, 4000.0, 6000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se < net_emp, (
                f"At gross {gross}: SE net {net_se} should be < EmployeeSalary net {net_emp}"
            )

    def test_self_employed_golden_3000(self):
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(1972.11, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 10. Social-contribution ceiling / floor boundary tests
# ─────────────────────────────────────────────────────────────────────────────

class TestContributionCeilings:
    """
    Boundary tests at the 2025 social-contribution thresholds:
      • YEL income ceiling: EUR 209,125/year = EUR 17,427.08/month (SE pension cap)
      • Sickness daily-allowance (päivärahamaksu) floor: EUR 16,862/year
        = EUR 1,405.17/month (below this the 0.84 % maksu is not levied)
    """

    YEL_CEILING_MONTHLY = 209_125.0 / 12.0   # 17,427.08

    def test_yel_contribution_caps_at_ceiling(self):
        """
        Above the YEL income ceiling the pension contribution stops growing:
        the marginal net change per extra euro of gross becomes larger above the
        ceiling than just below it (no more 24.10 % YEL on the excess).
        """
        below = compute_net_monthly(self.YEL_CEILING_MONTHLY - 500.0, "SelfEmployedIncome", 1.0)
        at    = compute_net_monthly(self.YEL_CEILING_MONTHLY, "SelfEmployedIncome", 1.0)
        above = compute_net_monthly(self.YEL_CEILING_MONTHLY + 500.0, "SelfEmployedIncome", 1.0)

        marginal_below = at - below        # net gained over the last 500 below the cap
        marginal_above = above - at        # net gained over the first 500 above the cap
        # Above the cap, no further YEL is charged, so each euro yields more net.
        assert marginal_above > marginal_below, (
            f"Expected higher marginal net above the YEL ceiling: "
            f"below={marginal_below:.2f}, above={marginal_above:.2f}"
        )
        # Still monotone and still net <= gross at the boundary.
        assert below <= at <= above
        assert above <= self.YEL_CEILING_MONTHLY + 500.0 + 0.01

    def test_yel_base_clamped_at_ceiling(self):
        """The YEL contribution at any gross above the ceiling equals ceiling x rate."""
        from icm.backend.engines.tax.tax_engine_fi import _se_social_contributions
        yel_high, _ = _se_social_contributions(300_000.0)   # well above ceiling
        assert yel_high == pytest.approx(209_125.0 * 0.2410, abs=0.01)

    def test_daily_allowance_floor(self):
        """
        päivärahamaksu (0.84 %) is not levied below EUR 16,862/year and applies
        to full income at/above it (step function).
        """
        # 1,400/mo = 16,800/yr < floor -> no daily contribution
        b_below = breakdown(1400.0, "EmployeeSalary")
        assert b_below["sickness_daily_monthly"] == 0.0
        # 1,500/mo = 18,000/yr >= floor -> 0.84 % of gross
        b_above = breakdown(1500.0, "EmployeeSalary")
        assert b_above["sickness_daily_monthly"] == pytest.approx(round(1500.0 * 0.0084, 2), abs=0.02)