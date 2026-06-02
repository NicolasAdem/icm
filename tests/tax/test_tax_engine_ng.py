"""
test_tax_engine_ng.py
Unit tests for the Nigerian Tax Engine (PITA 2025 regime).

Run with:
    python -m pytest icm/tests/tax/test_tax_engine_ng.py -v

Coverage:
    TestIncomeTypeRanges     — low/mid/high plausibility per income type
    TestEdgeCases            — zero, negative, net<=gross, monotonicity
    TestTypeGuard            — unsupported types raise; case-insensitivity
    TestPITBrackets          — _apply_pit_brackets() at every PITA 2025 boundary
    TestSocialContributions  — employee + employer contribution rules
    TestBreakdown            — breakdown() internal consistency
    TestGoldenValues         — deterministic regression anchors (NGN)

NOTE ON CURRENCY: all amounts are NGN (Naira). This engine is NGN-native; the
ICM's generic "EUR" template comment does not apply (as with the JPY engine).

NOTE ON SELF-EMPLOYED: unlike the Belgian engine, Nigerian self-employed have NO
mandatory employee-side social contribution (pension is voluntary; NSITF/ITF are
employer-only). So SE take-home is HIGHER than an employee's at equal gross —
the inverse of the Belgian relationship. Tests assert the Nigerian behaviour.
"""

import pytest
from icm.backend.engines.tax.tax_engine_ng import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _apply_pit_brackets,
)

# Shared boundaries (mirror the engine constants; kept literal so the test is an
# independent check, not a tautology against the module).
_MIN_WAGE_MONTHLY = 70_000.0


# ─────────────────────────────────────────────────────────────────────────────
# 1. Per-income-type plausibility at low / mid / high gross
# ─────────────────────────────────────────────────────────────────────────────

class TestIncomeTypeRanges:

    # ---- EmployeeSalary ----
    def test_employee_low(self):
        """NGN 100,000/mo — modest PAYE, net comfortably above 80% of gross."""
        net = compute_net_monthly(100_000.0, "EmployeeSalary", 1.0)
        assert 80_000.0 <= net <= 100_000.0

    def test_employee_mid(self):
        """NGN 500,000/mo — effective rate roughly 18-25%."""
        net = compute_net_monthly(500_000.0, "EmployeeSalary", 1.0)
        assert 375_000.0 <= net <= 410_000.0

    def test_employee_high(self):
        """NGN 2,000,000/mo — top-band taxation, net well below gross."""
        net = compute_net_monthly(2_000_000.0, "EmployeeSalary", 1.0)
        assert 1_400_000.0 <= net <= 1_600_000.0

    # ---- CivilServant ----
    def test_civil_servant_low(self):
        net = compute_net_monthly(100_000.0, "CivilServant", 1.0)
        assert 78_000.0 <= net <= 100_000.0

    def test_civil_servant_mid(self):
        net = compute_net_monthly(500_000.0, "CivilServant", 1.0)
        assert 365_000.0 <= net <= 400_000.0

    def test_civil_servant_high(self):
        net = compute_net_monthly(2_000_000.0, "CivilServant", 1.0)
        assert 1_380_000.0 <= net <= 1_580_000.0

    # ---- SelfEmployedIncome ----
    def test_self_employed_low(self):
        net = compute_net_monthly(100_000.0, "SelfEmployedIncome", 1.0)
        assert 88_000.0 <= net <= 100_000.0

    def test_self_employed_mid(self):
        net = compute_net_monthly(500_000.0, "SelfEmployedIncome", 1.0)
        assert 405_000.0 <= net <= 440_000.0

    def test_self_employed_high(self):
        net = compute_net_monthly(2_000_000.0, "SelfEmployedIncome", 1.0)
        assert 1_500_000.0 <= net <= 1_700_000.0


# ─────────────────────────────────────────────────────────────────────────────
# 2. Edge cases & invariants
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross(self):
        assert compute_net_monthly(0.0, "EmployeeSalary", 1.0) == 0.0

    def test_negative_gross_treated_as_zero(self):
        assert compute_net_monthly(-100.0, "EmployeeSalary", 1.0) == 0.0

    def test_net_never_exceeds_gross_all_types(self):
        """Net must always be <= gross for every income type."""
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            for gross in [50_000.0, 150_000.0, 500_000.0, 1_500_000.0, 5_000_000.0]:
                net = compute_net_monthly(gross, it, 1.0)
                assert net <= gross + 0.01, f"{it} net {net} exceeds gross {gross}"
                assert net >= 0.0, f"{it} net {net} negative at gross {gross}"

    def test_monotonically_increasing_all_types(self):
        """Higher gross must always produce higher-or-equal net."""
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            prev = -1.0
            for gross in [70_000.0, 100_000.0, 200_000.0, 500_000.0,
                          1_000_000.0, 2_000_000.0, 5_000_000.0]:
                net = compute_net_monthly(gross, it, 1.0)
                assert net >= prev - 0.01, f"{it}: net {net} < prev {prev} (gross={gross})"
                prev = net

    def test_part_time_fraction_scales_down(self):
        """A 0.5 fraction must yield strictly less net than full-time."""
        full = compute_net_monthly(400_000.0, "EmployeeSalary", 1.0)
        half = compute_net_monthly(400_000.0, "EmployeeSalary", 0.5)
        assert half < full


# ─────────────────────────────────────────────────────────────────────────────
# 3. Type guard & case-insensitivity
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError, match="tax_engine_ng only handles"):
            compute_net_monthly(200_000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(400_000.0, "ManagementFee", 1.0)

    def test_case_insensitive_employee(self):
        a = compute_net_monthly(300_000.0, "employeesalary", 1.0)
        b = compute_net_monthly(300_000.0, "EMPLOYEESALARY", 1.0)
        c = compute_net_monthly(300_000.0, "Employee Salary", 1.0)
        assert a == b == c

    def test_case_insensitive_civil_servant(self):
        a = compute_net_monthly(300_000.0, "civilservant", 1.0)
        b = compute_net_monthly(300_000.0, "CivilServant", 1.0)
        assert a == b

    def test_employer_rate_rejects_bad_type(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("Nonsense")


# ─────────────────────────────────────────────────────────────────────────────
# 4. PITA 2025 bracket schedule (7/11/15/19/21/24)
# ─────────────────────────────────────────────────────────────────────────────

class TestPITBrackets:

    def test_zero_chargeable(self):
        assert _apply_pit_brackets(0.0) == 0.0

    def test_within_first_band(self):
        """Wholly within the 7% band."""
        assert abs(_apply_pit_brackets(200_000.0) - 200_000.0 * 0.07) < 0.01

    def test_at_first_boundary(self):
        """Exactly NGN 300,000 — only the 7% band applies."""
        assert abs(_apply_pit_brackets(300_000.0) - 300_000.0 * 0.07) < 0.01

    def test_spans_two_bands(self):
        """NGN 500,000 — 7% on first 300k, 11% on next 200k."""
        expected = 300_000.0 * 0.07 + 200_000.0 * 0.11
        assert abs(_apply_pit_brackets(500_000.0) - expected) < 0.01

    def test_at_top_band_floor(self):
        """Exactly NGN 3,200,000 — sum of the first five bands, no 24% yet."""
        expected = (
            300_000.0 * 0.07
            + 300_000.0 * 0.11
            + 500_000.0 * 0.15
            + 500_000.0 * 0.19
            + 1_600_000.0 * 0.21
        )
        assert abs(_apply_pit_brackets(3_200_000.0) - expected) < 0.01

    def test_spans_all_bands(self):
        """NGN 5,000,000 — into the 24% top band."""
        expected = (
            300_000.0 * 0.07
            + 300_000.0 * 0.11
            + 500_000.0 * 0.15
            + 500_000.0 * 0.19
            + 1_600_000.0 * 0.21
            + (5_000_000.0 - 3_200_000.0) * 0.24
        )
        assert abs(_apply_pit_brackets(5_000_000.0) - expected) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 5. Social contributions — employee side and employer side
# ─────────────────────────────────────────────────────────────────────────────

class TestSocialContributions:

    def test_min_wage_exemption_no_paye(self):
        """At/below the NGN 70,000/mo minimum wage, an employee owes no PAYE.

        Net = gross - 8% pension only (pension still applies); no income tax.
        """
        b = breakdown(_MIN_WAGE_MONTHLY, "EmployeeSalary")
        assert b["monthly_tax"] == 0.0
        # only pension (8%) deducted -> net = 70,000 * 0.92
        assert b["net_monthly"] == pytest.approx(_MIN_WAGE_MONTHLY * 0.92, abs=0.01)

    def test_just_above_min_wage_has_paye(self):
        """Just above the floor, PAYE becomes payable (subject to minimum tax)."""
        b = breakdown(_MIN_WAGE_MONTHLY + 1_000.0, "EmployeeSalary")
        assert b["monthly_tax"] > 0.0

    def test_employee_pays_8pct_pension(self):
        """EmployeeSalary employee-side social = 8% pension (private NHF off)."""
        b = breakdown(400_000.0, "EmployeeSalary")
        assert b["social_monthly"] == pytest.approx(400_000.0 * 0.08, abs=0.01)

    def test_civil_servant_pays_pension_plus_nhf(self):
        """CivilServant adds mandatory 2.5% NHF on top of 8% pension = 10.5%."""
        b = breakdown(400_000.0, "CivilServant")
        assert b["social_monthly"] == pytest.approx(400_000.0 * 0.105, abs=0.01)

    def test_self_employed_no_mandatory_social(self):
        """Self-employed have no mandatory employee social contribution."""
        b = breakdown(400_000.0, "SelfEmployedIncome")
        assert b["social_monthly"] == 0.0

    def test_self_employed_nets_more_than_employee(self):
        """
        Nigerian-specific: at equal gross, self-employed take home MORE than an
        employee, because employees lose 8% to mandatory pension while the
        self-employed have no compulsory contribution. (Inverse of Belgium.)
        """
        for gross in [200_000.0, 500_000.0, 1_000_000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se > net_emp

    def test_employer_rate_employee_types(self):
        """Employer burden = 10% pension + 1% NSITF + 1% ITF = 12% for employees."""
        assert get_employer_social_contribution_rate("EmployeeSalary") == pytest.approx(0.12)
        assert get_employer_social_contribution_rate("CivilServant") == pytest.approx(0.12)

    def test_employer_rate_self_employed_zero(self):
        """No employer exists for a sole self-employed person → 0%."""
        assert get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 6. breakdown() consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_matches_compute(self):
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            b = breakdown(500_000.0, it)
            assert b["net_monthly"] == compute_net_monthly(500_000.0, it, 1.0)

    def test_breakdown_fields_present(self):
        required = {
            "gross_monthly", "income_type", "currency", "social_monthly",
            "social_annual", "gross_income", "cra", "chargeable",
            "annual_tax", "monthly_tax", "net_monthly",
            "effective_rate_pct", "employer_rate",
        }
        assert required.issubset(breakdown(500_000.0).keys())

    def test_breakdown_currency_is_ngn(self):
        assert breakdown(500_000.0)["currency"] == "NGN"

    def test_breakdown_components_reconcile(self):
        """gross - social - tax (monthly) must equal net_monthly (within rounding)."""
        b = breakdown(750_000.0, "EmployeeSalary")
        recon = b["gross_monthly"] - b["social_monthly"] - b["monthly_tax"]
        assert b["net_monthly"] == pytest.approx(recon, abs=0.05)


# ─────────────────────────────────────────────────────────────────────────────
# 7. Golden values — deterministic regression anchors (NGN, PITA 2025)
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form anchors for the PITA 2025 parameters. Must remain stable across
    refactors. Derived from the engine's documented computation order.
    """

    def test_employee_150k_golden(self):
        """NGN 150,000/mo EmployeeSalary → net NGN 126,857.33."""
        assert compute_net_monthly(150_000.0, "EmployeeSalary", 1.0) == pytest.approx(126_857.33, abs=0.02)

    def test_employee_500k_golden(self):
        """NGN 500,000/mo EmployeeSalary → net NGN 393,013.33."""
        assert compute_net_monthly(500_000.0, "EmployeeSalary", 1.0) == pytest.approx(393_013.33, abs=0.02)

    def test_civil_servant_150k_golden(self):
        """NGN 150,000/mo CivilServant → net NGN 123,640.00."""
        assert compute_net_monthly(150_000.0, "CivilServant", 1.0) == pytest.approx(123_640.00, abs=0.02)

    def test_self_employed_150k_golden(self):
        """NGN 150,000/mo SelfEmployedIncome → net NGN 137,033.33."""
        assert compute_net_monthly(150_000.0, "SelfEmployedIncome", 1.0) == pytest.approx(137_033.33, abs=0.02)