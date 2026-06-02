"""
test_tax_engine_bd.py
Unit tests for the Bangladesh Tax Engine (FY2024-25 / AY2025-26).

Run with:
    python -m pytest icm/tests/tax/test_tax_engine_bd.py -v

Currency: all amounts are BDT (Bangladeshi Taka), monthly unless stated.

Coverage:
    TestSpecSuccessCriteria  — low/mid/high gross per income type
    TestEdgeCases            — zero, negative, net ≤ gross, monotonicity
    TestTypeGuard            — unsupported types raise; case-insensitivity
    TestPITSlabs             — _apply_pit_slabs() at every FY2024-25 boundary
    TestMinimumTax           — location-based minimum-tax floor
    TestEmployerRate         — get_employer_social_contribution_rate()
    TestBreakdown            — breakdown() internal consistency
    TestGoldenValues         — deterministic golden anchors per income type
"""

import pytest
from icm.backend.engines.tax.tax_engine_bd import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _apply_pit_slabs,
)

# Tax-free threshold is BDT 350,000/year = 29,166.67/month. Test points are
# chosen to sit clearly below the threshold or well above the narrow minimum-tax
# "cliff" just above it (a legally-mandated discontinuity, see engine docs).


# ─────────────────────────────────────────────────────────────────────────────
# 1. Success-criteria tests — low / mid / high per income type
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:

    # ── EmployeeSalary ──
    def test_employee_low_below_threshold(self):
        """BDT 25,000/mo (< tax-free threshold) — no tax, net == gross."""
        net = compute_net_monthly(25_000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(25_000.0, abs=0.01)

    def test_employee_mid(self):
        """BDT 60,000/mo — modest effective rate, net in plausible range."""
        net = compute_net_monthly(60_000.0, "EmployeeSalary", 1.0)
        assert 57_000.0 <= net <= 60_000.0, f"net {net} outside [57000, 60000]"

    def test_employee_high(self):
        """BDT 400,000/mo — meaningful progressive taxation."""
        net = compute_net_monthly(400_000.0, "EmployeeSalary", 1.0)
        assert 300_000.0 <= net <= 360_000.0, f"net {net} outside [300000, 360000]"

    # ── CivilServant ──
    def test_civil_servant_low(self):
        """BDT 25,000/mo — below threshold; only GPF (2.5% of gross) reduces net."""
        net = compute_net_monthly(25_000.0, "CivilServant", 1.0)
        # GPF = 25000 * 0.50 * 0.05 = 625/mo → net 24,375
        assert net == pytest.approx(24_375.0, abs=0.01)

    def test_civil_servant_mid(self):
        """BDT 60,000/mo — tax plus GPF."""
        net = compute_net_monthly(60_000.0, "CivilServant", 1.0)
        assert 55_000.0 <= net <= 59_000.0, f"net {net} outside [55000, 59000]"

    def test_civil_servant_high(self):
        """BDT 400,000/mo — progressive tax plus GPF."""
        net = compute_net_monthly(400_000.0, "CivilServant", 1.0)
        assert 290_000.0 <= net <= 350_000.0, f"net {net} outside [290000, 350000]"

    def test_civil_servant_lower_net_than_employee(self):
        """At equal gross a civil servant nets less than an employee (GPF withheld)."""
        for gross in [40_000.0, 80_000.0, 150_000.0]:
            assert (
                compute_net_monthly(gross, "CivilServant", 1.0)
                < compute_net_monthly(gross, "EmployeeSalary", 1.0)
            )

    # ── SelfEmployedIncome ──
    def test_self_employed_low_below_threshold(self):
        """BDT 25,000/mo (< threshold) — no tax, net == gross."""
        net = compute_net_monthly(25_000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(25_000.0, abs=0.01)

    def test_self_employed_mid(self):
        """BDT 60,000/mo — no salaried standard deduction, so more tax than an employee."""
        net = compute_net_monthly(60_000.0, "SelfEmployedIncome", 1.0)
        assert 55_000.0 <= net <= 59_000.0, f"net {net} outside [55000, 59000]"

    def test_self_employed_high(self):
        """BDT 400,000/mo — full progressive taxation, no salary exemption."""
        net = compute_net_monthly(400_000.0, "SelfEmployedIncome", 1.0)
        assert 270_000.0 <= net <= 340_000.0, f"net {net} outside [270000, 340000]"

    def test_self_employed_lower_net_than_employee(self):
        """
        At equal gross a self-employed person nets less than an employee, because
        the salaried one-third / BDT 450,000 standard exemption does not apply.
        """
        for gross in [60_000.0, 100_000.0, 200_000.0]:
            assert (
                compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
                < compute_net_monthly(gross, "EmployeeSalary", 1.0)
            )


# ─────────────────────────────────────────────────────────────────────────────
# 2. Edge cases and boundary conditions
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross(self):
        for t in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            assert compute_net_monthly(0.0, t, 1.0) == 0.0

    def test_negative_gross_treated_as_zero(self):
        assert compute_net_monthly(-5_000.0, "EmployeeSalary", 1.0) == 0.0

    def test_fraction_scales_gross(self):
        """Half-time should scale the effective gross before tax."""
        full = compute_net_monthly(60_000.0, "EmployeeSalary", 1.0)
        half = compute_net_monthly(60_000.0, "EmployeeSalary", 0.5)
        assert half == compute_net_monthly(30_000.0, "EmployeeSalary", 1.0)
        assert half < full

    def test_net_never_exceeds_gross(self):
        for t in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            for gross in [5_000.0, 25_000.0, 60_000.0, 150_000.0, 500_000.0]:
                net = compute_net_monthly(gross, t, 1.0)
                assert net <= gross + 0.01, f"{t} net {net} exceeds gross {gross}"

    def test_monotonically_increasing_net(self):
        """
        Higher gross → higher (or equal) net, for points sampled away from the
        narrow minimum-tax cliff just above the BDT 350,000/yr threshold.
        """
        points = [10_000.0, 25_000.0, 40_000.0, 60_000.0,
                  100_000.0, 200_000.0, 400_000.0]
        for t in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            prev = 0.0
            for gross in points:
                net = compute_net_monthly(gross, t, 1.0)
                assert net >= prev - 0.01, f"{t} net {net} < prev {prev} (gross={gross})"
                prev = net


# ─────────────────────────────────────────────────────────────────────────────
# 3. Unsupported income type guard + case-insensitivity
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError, match="tax_engine_bd only handles"):
            compute_net_monthly(50_000.0, "RentExisting", 1.0)

    def test_employer_rate_unsupported_raises(self):
        with pytest.raises(ValueError, match="tax_engine_bd only handles"):
            get_employer_social_contribution_rate("ManagementFee")

    def test_case_insensitive_employee(self):
        a = compute_net_monthly(60_000.0, "employeesalary", 1.0)
        b = compute_net_monthly(60_000.0, "EMPLOYEE SALARY", 1.0)
        c = compute_net_monthly(60_000.0, "EmployeeSalary", 1.0)
        assert a == b == c

    def test_case_insensitive_civil_servant(self):
        a = compute_net_monthly(60_000.0, "civilservant", 1.0)
        b = compute_net_monthly(60_000.0, "Civil Servant", 1.0)
        assert a == b

    def test_case_insensitive_self_employed(self):
        a = compute_net_monthly(60_000.0, "selfemployedincome", 1.0)
        b = compute_net_monthly(60_000.0, "SelfEmployedIncome", 1.0)
        assert a == b


# ─────────────────────────────────────────────────────────────────────────────
# 4. PIT slab schedule — every FY2024-25 boundary
# ─────────────────────────────────────────────────────────────────────────────

class TestPITSlabs:

    def test_zero_and_below_threshold(self):
        assert _apply_pit_slabs(0.0) == 0.0
        assert _apply_pit_slabs(350_000.0) == 0.0  # exactly at the tax-free top

    def test_first_taxable_band_5pct(self):
        """Top of the 5% band (taxable 450,000) → 5% * 100,000 = 5,000."""
        assert _apply_pit_slabs(450_000.0) == pytest.approx(5_000.0, abs=0.01)

    def test_through_10pct_band(self):
        """Top of the 10% band (850,000) → 5,000 + 10% * 400,000 = 45,000."""
        assert _apply_pit_slabs(850_000.0) == pytest.approx(45_000.0, abs=0.01)

    def test_through_15pct_band(self):
        """Top of the 15% band (1,350,000) → 45,000 + 15% * 500,000 = 120,000."""
        assert _apply_pit_slabs(1_350_000.0) == pytest.approx(120_000.0, abs=0.01)

    def test_through_20pct_band(self):
        """Top of the 20% band (1,850,000) → 120,000 + 20% * 500,000 = 220,000."""
        assert _apply_pit_slabs(1_850_000.0) == pytest.approx(220_000.0, abs=0.01)

    def test_through_25pct_band(self):
        """Top of the 25% band (3,850,000) → 220,000 + 25% * 2,000,000 = 720,000."""
        assert _apply_pit_slabs(3_850_000.0) == pytest.approx(720_000.0, abs=0.01)

    def test_into_30pct_top_band(self):
        """4,850,000 taxable → 720,000 + 30% * 1,000,000 = 1,020,000 (new 30% rate)."""
        assert _apply_pit_slabs(4_850_000.0) == pytest.approx(1_020_000.0, abs=0.01)


# ─────────────────────────────────────────────────────────────────────────────
# 5. Minimum tax (location-based floor)
# ─────────────────────────────────────────────────────────────────────────────

class TestMinimumTax:

    def test_minimum_tax_applies_just_above_threshold(self):
        """
        Income just above the threshold pays the BDT 5,000/yr minimum even though
        the computed slab tax is lower. 30,000/mo = 360,000/yr employment income;
        after the standard exemption the slab tax is ~0, so the 5,000 floor binds.
        """
        b = breakdown(30_000.0, "EmployeeSalary")
        assert b["annual_tax"] == pytest.approx(5_000.0, abs=0.01)

    def test_no_minimum_tax_below_threshold(self):
        """Below the threshold there is no tax at all (minimum tax does not apply)."""
        b = breakdown(25_000.0, "EmployeeSalary")
        assert b["annual_tax"] == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 6. Employer social contribution rate
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRate:

    def test_employer_rate_zero_all_types(self):
        """
        Bangladesh has no statutory employer social-security rate on salary
        (PF matching is conditional; WPPF is profit-based). Rate is 0.0.
        """
        for t in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            assert get_employer_social_contribution_rate(t) == 0.0

    def test_employer_rate_is_decimal(self):
        rate = get_employer_social_contribution_rate("EmployeeSalary")
        assert isinstance(rate, float)
        assert 0.0 <= rate < 1.0


# ─────────────────────────────────────────────────────────────────────────────
# 7. breakdown() internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_net_matches_compute(self):
        for t in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            b = breakdown(60_000.0, t)
            assert b["net_monthly"] == compute_net_monthly(60_000.0, t, 1.0)

    def test_breakdown_fields_present(self):
        required = {
            "gross_monthly", "income_type", "salary_exemption_annual",
            "annual_taxable", "annual_tax", "monthly_tax",
            "employee_contribution_annual", "employee_contribution_monthly",
            "employer_social_rate", "net_monthly", "effective_rate_pct",
        }
        assert required.issubset(breakdown(60_000.0).keys())

    def test_breakdown_salary_exemption_capped(self):
        """At high gross the one-third exemption is capped at BDT 450,000/yr."""
        b = breakdown(200_000.0, "EmployeeSalary")  # 2.4m/yr; one-third = 800k > cap
        assert b["salary_exemption_annual"] == pytest.approx(450_000.0, abs=0.01)

    def test_breakdown_salary_exemption_one_third_below_cap(self):
        """At lower gross the exemption is one-third of employment income."""
        b = breakdown(60_000.0, "EmployeeSalary")  # 720k/yr; one-third = 240k < cap
        assert b["salary_exemption_annual"] == pytest.approx(240_000.0, abs=0.01)

    def test_breakdown_self_employed_no_salary_exemption(self):
        """Self-employed income gets no salaried standard exemption."""
        b = breakdown(60_000.0, "SelfEmployedIncome")
        assert b["salary_exemption_annual"] == 0.0

    def test_breakdown_civil_servant_gpf(self):
        """Civil servant GPF = 5% of basic (basic = 50% of gross) = 2.5% of gross."""
        b = breakdown(60_000.0, "CivilServant")
        assert b["employee_contribution_monthly"] == pytest.approx(1_500.0, abs=0.01)

    def test_breakdown_employee_no_mandatory_contribution(self):
        """Private-sector PF is not universal → no mandatory employee contribution."""
        b = breakdown(60_000.0, "EmployeeSalary")
        assert b["employee_contribution_monthly"] == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 8. Golden values — deterministic regression anchors (FY2024-25)
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values for the FY2024-25 Bangladesh parameters.
    These must remain stable across future refactors.
    """

    def test_employee_60000_golden(self):
        """60,000/mo EmployeeSalary → net 59,333.33 (tax 8,000/yr)."""
        assert compute_net_monthly(60_000.0, "EmployeeSalary", 1.0) == pytest.approx(59_333.33, abs=0.02)

    def test_employee_100000_golden(self):
        """100,000/mo EmployeeSalary → net 96,666.67."""
        assert compute_net_monthly(100_000.0, "EmployeeSalary", 1.0) == pytest.approx(96_666.67, abs=0.02)

    def test_civil_servant_60000_golden(self):
        """60,000/mo CivilServant → net 57,833.33 (tax 8,000 + GPF 18,000/yr)."""
        assert compute_net_monthly(60_000.0, "CivilServant", 1.0) == pytest.approx(57_833.33, abs=0.02)

    def test_self_employed_60000_golden(self):
        """60,000/mo SelfEmployedIncome → net 57,333.33 (tax 32,000/yr, no exemption)."""
        assert compute_net_monthly(60_000.0, "SelfEmployedIncome", 1.0) == pytest.approx(57_333.33, abs=0.02)

    def test_self_employed_100000_golden(self):
        """100,000/mo SelfEmployedIncome → net 91,875.00."""
        assert compute_net_monthly(100_000.0, "SelfEmployedIncome", 1.0) == pytest.approx(91_875.00, abs=0.02)