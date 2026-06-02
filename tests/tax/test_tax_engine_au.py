"""
test_tax_engine_au.py
Unit tests for the Australian Tax Engine (FY2024-25).

Run with:
    python -m pytest icm/tests/tax/test_tax_engine_au.py -v

Coverage:
    TestSpecSuccessCriteria  — plausible-range checks per income type (low/mid/high)
    TestEdgeCases            — zero, negative, net ≤ gross, monotonicity, fraction
    TestTypeGuard            — unsupported income types raise ValueError
    TestEmployerSuper        — get_employer_social_contribution_rate() per type
    TestIncomeTypeEquivalence— net is identical across the three income types (AU-specific)
    TestBreakdown            — breakdown() internal consistency
    TestTaxBrackets          — _apply_tax_brackets() at every boundary
    TestMedicareLevy         — Medicare low-income shade-in boundaries
    TestLITO                 — Low Income Tax Offset taper boundaries
    TestGoldenValues         — deterministic golden values (regression anchors)

All amounts are FY2024-25 dollars, fraction=1.0 unless noted.

AU-SPECIFIC NOTE: Australia has no employee-side or self-employed social
contribution, so compute_net_monthly returns the SAME value for EmployeeSalary,
CivilServant and SelfEmployedIncome.  The income type only changes the EMPLOYER
super rate (get_employer_social_contribution_rate).  This is the key behavioural
difference from the Belgian reference engine, where the self-employed take home
strictly less than employees.
"""

import pytest
from icm.backend.engines.tax.tax_engine_au import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _apply_tax_brackets,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. Spec success criteria — one low / mid / high case per income type
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """Plausible-range checks at low, mid, and high gross for each income type."""

    # --- EmployeeSalary ---
    def test_employee_low_2150(self):
        net = compute_net_monthly(2150.0, "EmployeeSalary")
        assert 1950.0 <= net <= 2150.0, f"Employee $2,150 — net {net} outside [1950, 2150]"

    def test_employee_mid_5000(self):
        net = compute_net_monthly(5000.0, "EmployeeSalary")
        assert 3900.0 <= net <= 4400.0, f"Employee $5,000 — net {net} outside [3900, 4400]"

    def test_employee_high_12000(self):
        net = compute_net_monthly(12000.0, "EmployeeSalary")
        assert 7500.0 <= net <= 9000.0, f"Employee $12,000 — net {net} outside [7500, 9000]"

    # --- CivilServant ---
    def test_civil_servant_low_2150(self):
        net = compute_net_monthly(2150.0, "CivilServant")
        assert 1950.0 <= net <= 2150.0, f"CivilServant $2,150 — net {net} outside [1950, 2150]"

    def test_civil_servant_mid_5000(self):
        net = compute_net_monthly(5000.0, "CivilServant")
        assert 3900.0 <= net <= 4400.0, f"CivilServant $5,000 — net {net} outside [3900, 4400]"

    def test_civil_servant_high_12000(self):
        net = compute_net_monthly(12000.0, "CivilServant")
        assert 7500.0 <= net <= 9000.0, f"CivilServant $12,000 — net {net} outside [7500, 9000]"

    # --- SelfEmployedIncome ---
    def test_self_employed_low_2150(self):
        net = compute_net_monthly(2150.0, "SelfEmployedIncome")
        assert 1950.0 <= net <= 2150.0, f"SelfEmployed $2,150 — net {net} outside [1950, 2150]"

    def test_self_employed_mid_5000(self):
        net = compute_net_monthly(5000.0, "SelfEmployedIncome")
        assert 3900.0 <= net <= 4400.0, f"SelfEmployed $5,000 — net {net} outside [3900, 4400]"

    def test_self_employed_high_12000(self):
        net = compute_net_monthly(12000.0, "SelfEmployedIncome")
        assert 7500.0 <= net <= 9000.0, f"SelfEmployed $12,000 — net {net} outside [7500, 9000]"


# ─────────────────────────────────────────────────────────────────────────────
# 2. Edge cases and boundary conditions
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross(self):
        assert compute_net_monthly(0.0, "EmployeeSalary") == 0.0

    def test_negative_gross_treated_as_zero(self):
        assert compute_net_monthly(-100.0, "EmployeeSalary") == 0.0

    def test_below_tax_free_threshold_net_equals_gross(self):
        """Gross under $18,200/yr ($1,516.67/mo): no tax, no levy — net == gross."""
        gross = 1000.0
        assert compute_net_monthly(gross, "EmployeeSalary") == gross

    def test_net_never_exceeds_gross(self):
        for gross in [500.0, 1500.0, 3000.0, 7500.0, 15000.0, 30000.0]:
            for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
                net = compute_net_monthly(gross, it)
                assert net <= gross + 0.01, f"{it} net {net} exceeds gross {gross}"

    def test_monotonically_increasing_net(self):
        """Higher gross must always produce higher or equal net (each income type)."""
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            prev = 0.0
            for gross in [1000.0, 1500.0, 2000.0, 2150.0, 3000.0, 5000.0, 8000.0, 20000.0]:
                net = compute_net_monthly(gross, it)
                assert net >= prev - 0.01, f"{it} net {net} < previous {prev} (gross={gross})"
                prev = net

    def test_fraction_scales_gross(self):
        """A part-time fraction should approximate the equivalent lower full-time gross."""
        full = compute_net_monthly(6000.0, "EmployeeSalary", fraction=0.5)
        half = compute_net_monthly(3000.0, "EmployeeSalary", fraction=1.0)
        assert full == pytest.approx(half, abs=0.02)

    def test_fraction_out_of_range_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(3000.0, "EmployeeSalary", fraction=0.0)
        with pytest.raises(ValueError):
            compute_net_monthly(3000.0, "EmployeeSalary", fraction=1.5)


# ─────────────────────────────────────────────────────────────────────────────
# 3. Unsupported income type guard
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_rent_existing_raises(self):
        with pytest.raises(ValueError, match="tax_engine_au only handles"):
            compute_net_monthly(2000.0, "RentExisting")

    def test_management_fee_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(4000.0, "ManagementFee")

    def test_case_insensitive_employee_salary(self):
        a = compute_net_monthly(2150.0, "employeesalary")
        b = compute_net_monthly(2150.0, "EMPLOYEESALARY")
        c = compute_net_monthly(2150.0, "EmployeeSalary")
        assert a == b == c

    def test_case_insensitive_civil_servant(self):
        a = compute_net_monthly(2500.0, "civilservant")
        b = compute_net_monthly(2500.0, "CIVILSERVANT")
        c = compute_net_monthly(2500.0, "CivilServant")
        assert a == b == c

    def test_case_insensitive_self_employed(self):
        a = compute_net_monthly(3000.0, "selfemployedincome")
        b = compute_net_monthly(3000.0, "SelfEmployedIncome")
        assert a == b

    def test_employer_rate_rejects_bad_type(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("RentExisting")


# ─────────────────────────────────────────────────────────────────────────────
# 4. Employer superannuation rate
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerSuper:
    """SG 11.5 % (employee), PSSAP 15.4 % (civil servant), 0 % (self-employed)."""

    def test_employee_sg_rate(self):
        assert get_employer_social_contribution_rate("EmployeeSalary") == pytest.approx(0.115)

    def test_civil_servant_pssap_rate(self):
        assert get_employer_social_contribution_rate("CivilServant") == pytest.approx(0.154)

    def test_self_employed_no_compulsory_super(self):
        assert get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0

    def test_employer_rate_case_insensitive(self):
        assert get_employer_social_contribution_rate("employeesalary") == pytest.approx(0.115)


# ─────────────────────────────────────────────────────────────────────────────
# 5. Income-type equivalence (AU-specific — replaces BE's "SE < employee")
# ─────────────────────────────────────────────────────────────────────────────

class TestIncomeTypeEquivalence:
    """
    Australia has no employee- or self-employed-side social contribution, so the
    net take-home is IDENTICAL across all three income types at any gross.
    (Contrast Belgium, where the self-employed take home strictly less.)
    """

    def test_all_types_equal_net(self):
        for gross in [1500.0, 2500.0, 4000.0, 6000.0, 10000.0, 20000.0]:
            emp = compute_net_monthly(gross, "EmployeeSalary")
            cs  = compute_net_monthly(gross, "CivilServant")
            se  = compute_net_monthly(gross, "SelfEmployedIncome")
            assert emp == cs == se, (
                f"At gross {gross}: net differs across types "
                f"(emp={emp}, cs={cs}, se={se}) — should be identical in AU"
            )


# ─────────────────────────────────────────────────────────────────────────────
# 6. Breakdown helper internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_net_matches_compute(self):
        b = breakdown(5000.0)
        assert b["net_monthly"] == compute_net_monthly(5000.0, "EmployeeSalary")

    def test_breakdown_fields_present(self):
        required = {
            "gross_monthly", "income_type", "employer_super_rate", "employer_super_monthly",
            "annual_gross", "taxable_annual", "standard_deduction", "bracket_tax_annual",
            "lito_annual", "income_tax_annual", "medicare_levy_annual", "total_tax_annual",
            "monthly_tax", "net_monthly", "effective_rate_pct",
        }
        assert required.issubset(breakdown(5000.0).keys())

    def test_breakdown_no_standard_deduction(self):
        """Australia has no standard deduction — taxable equals annual gross."""
        b = breakdown(4000.0)
        assert b["standard_deduction"] == 0.0
        assert b["taxable_annual"] == b["annual_gross"]

    def test_breakdown_base_amount_at_45k(self):
        """Annual taxable $45,000 → bracket tax exactly $4,288 (ATO base amount)."""
        b = breakdown(45_000.0 / 12)
        assert b["bracket_tax_annual"] == pytest.approx(4288.0, abs=0.02)

    def test_breakdown_employer_super_on_top(self):
        """Employer super is shown on top of gross and does not reduce net."""
        b = breakdown(5000.0, "CivilServant")
        assert b["employer_super_rate"] == pytest.approx(0.154)
        assert b["employer_super_monthly"] == pytest.approx(5000.0 * 0.154, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 7. PIT bracket schedule unit tests (FY2024-25)
# ─────────────────────────────────────────────────────────────────────────────

class TestTaxBrackets:

    def test_zero_taxable(self):
        assert _apply_tax_brackets(0.0) == 0.0

    def test_within_tax_free_threshold(self):
        assert _apply_tax_brackets(18_200.0) == 0.0

    def test_at_45000_base_amount(self):
        """ATO base amount: $45,000 → $4,288."""
        assert _apply_tax_brackets(45_000.0) == pytest.approx(4288.0, abs=0.01)

    def test_at_135000_base_amount(self):
        """ATO base amount: $135,000 → $31,288."""
        assert _apply_tax_brackets(135_000.0) == pytest.approx(31_288.0, abs=0.01)

    def test_at_190000_base_amount(self):
        """ATO base amount: $190,000 → $51,638."""
        assert _apply_tax_brackets(190_000.0) == pytest.approx(51_638.0, abs=0.01)

    def test_spans_top_bracket(self):
        """$250,000 → $51,638 + 45% of $60,000."""
        expected = 51_638.0 + (250_000.0 - 190_000.0) * 0.45
        assert _apply_tax_brackets(250_000.0) == pytest.approx(expected, abs=0.01)


# ─────────────────────────────────────────────────────────────────────────────
# 8. Medicare levy low-income shade-in boundaries
# ─────────────────────────────────────────────────────────────────────────────

class TestMedicareLevy:
    """
    Single resident (no SAPTO/dependants): nil ≤ $27,222; shade-in at 10c per $1
    over the threshold; full 2 % from $34,028.  Boundary tests via breakdown().
    """

    def test_no_levy_at_lower_threshold(self):
        """Annual taxable exactly $27,222 → no Medicare levy."""
        b = breakdown(27_222.0 / 12)
        assert b["medicare_levy_annual"] == 0.0

    def test_shade_in_just_above_threshold(self):
        """Just above the threshold the levy is 10c per $1 of the excess."""
        b = breakdown(27_223.0 / 12)
        assert b["medicare_levy_annual"] == pytest.approx(0.10, abs=0.02)

    def test_full_levy_at_upper_boundary(self):
        """At $34,028 the shade-in meets the flat 2 % — full levy applies."""
        b = breakdown(34_028.0 / 12)
        assert b["medicare_levy_annual"] == pytest.approx(34_028.0 * 0.02, abs=0.10)

    def test_full_two_percent_well_above(self):
        b = breakdown(60_000.0 / 12)
        assert b["medicare_levy_annual"] == pytest.approx(1200.0, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 9. Low Income Tax Offset taper boundaries
# ─────────────────────────────────────────────────────────────────────────────

class TestLITO:
    """$700 ≤ $37,500; 5c taper to $325 at $45,000; 1.5c taper to $0 at $66,667."""

    def test_full_lito_at_37500(self):
        b = breakdown(37_500.0 / 12)
        assert b["lito_annual"] == pytest.approx(700.0, abs=0.02)

    def test_lito_325_at_45000(self):
        b = breakdown(45_000.0 / 12)
        assert b["lito_annual"] == pytest.approx(325.0, abs=0.02)

    def test_lito_zero_at_66667(self):
        b = breakdown(66_667.0 / 12)
        assert b["lito_annual"] == pytest.approx(0.0, abs=0.05)

    def test_lito_zero_above_taper(self):
        b = breakdown(80_000.0 / 12)
        assert b["lito_annual"] == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 10. Golden values — deterministic regression anchors (FY2024-25)
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values verified against the FY2024-25 ATO schedule.
    These must remain stable across all future refactors.  Identical for all
    three income types.
    """

    def test_2150_golden(self):
        """$2,150 gross/month ($25,800/yr) → net $2,107.00."""
        assert compute_net_monthly(2150.0, "EmployeeSalary") == pytest.approx(2107.00, abs=0.02)

    def test_2500_golden(self):
        """$2,500 gross/month ($30,000/yr) → net $2,377.85."""
        assert compute_net_monthly(2500.0, "CivilServant") == pytest.approx(2377.85, abs=0.02)

    def test_3000_golden(self):
        """$3,000 gross/month ($36,000/yr) → net $2,761.00."""
        assert compute_net_monthly(3000.0, "SelfEmployedIncome") == pytest.approx(2761.00, abs=0.02)

    def test_5000_golden(self):
        """$5,000 gross/month ($60,000/yr) → net $4,176.00 (tax $8,788, LITO $100, levy $1,200)."""
        assert compute_net_monthly(5000.0, "EmployeeSalary") == pytest.approx(4176.00, abs=0.02)

    def test_8000_golden(self):
        """$8,000 gross/month ($96,000/yr) → net $6,207.67."""
        assert compute_net_monthly(8000.0, "EmployeeSalary") == pytest.approx(6207.67, abs=0.02)