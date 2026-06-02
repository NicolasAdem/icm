"""
test_tax_engine_in.py
Unit tests for the Indian Tax Engine (FY 2025-26 / AY 2026-27, new regime, INR-native).

Run with:
    python -m pytest icm/tests/tax/test_tax_engine_in.py -v

Coverage:
    TestIncomeTypeRanges        — low / mid / high gross per income type, plausible bands
    TestEdgeCases               — zero, negative, net<=gross, monotonicity
    TestMarginalReliefQuirk     — documented sub-rupee-25 dip in 87A/surcharge relief zones
    TestTypeGuard               — unsupported types & bad fractions raise; case-insensitivity
    TestPartTime                — fraction scaling
    TestSlabs                   — _apply_income_tax_slabs at every boundary
    TestRebateAndCess           — 87A rebate, marginal relief, 4% cess anchors
    TestSocialContributions     — EPF / ESI / NPS / Professional Tax + ceiling boundaries
    TestEmployerRate            — get_employer_social_contribution_rate per type
    TestBreakdown               — breakdown() internal consistency
    TestGoldenValues            — deterministic regression anchors (INR)

All amounts are INR. fraction=1.0 unless noted.
"""

import pytest
from icm.backend.engines.tax.tax_engine_in import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _apply_income_tax_slabs,
)

# The 4% Health & Education Cess is levied ON TOP of marginally-relieved tax, so
# in the Section 87A rebate band (taxable 12,00,001-~12,75,000) and at the three
# surcharge thresholds (50L / 1cr / 2cr) the effective marginal rate is ~104%.
# This produces a real, bounded, downward wrinkle in net income — a documented
# feature of the relief mechanism, not an engine bug (matches the CBDT example,
# where 10,000 of marginal-relief tax becomes 10,400 after cess).
#
# Because each marginal rupee in these zones is taxed at ~104%, net DECREASES
# inside a relief zone. Two effects stack for CivilServant: ~0.04/rupee from the
# cess-on-relieved-tax (104% effective rate) PLUS ~0.05/rupee from the uncapped
# NPS contribution (10% of basic+DA = 5% of gross) that keeps growing through the
# band — together ~0.09/rupee. The permissible per-step dip is therefore
# proportional to the sampling step; we use 0.10/rupee (0.09 + rounding headroom).
_CESS_RELIEF_DIP_PER_INR = 0.10  # max net dip per INR of gross step inside a relief zone


# ─────────────────────────────────────────────────────────────────────────────
# 1. Per-income-type plausible ranges (low / mid / high)
# ─────────────────────────────────────────────────────────────────────────────

class TestIncomeTypeRanges:

    # -- EmployeeSalary --
    def test_employee_low_20000(self):
        """INR 20,000/mo — tax-free income; only EPF/ESI/PT deducted (~8%)."""
        net = compute_net_monthly(20000.0, "EmployeeSalary", 1.0)
        assert 18000.0 <= net <= 19500.0, f"got {net}"

    def test_employee_mid_60000(self):
        """INR 60,000/mo (7.2L/yr) — still tax-free under 87A; small social deductions."""
        net = compute_net_monthly(60000.0, "EmployeeSalary", 1.0)
        assert 56500.0 <= net <= 59000.0, f"got {net}"

    def test_employee_high_150000(self):
        """INR 1,50,000/mo (18L/yr) — meaningful slab tax applies."""
        net = compute_net_monthly(150000.0, "EmployeeSalary", 1.0)
        assert 125000.0 <= net <= 142000.0, f"got {net}"

    # -- CivilServant --
    def test_civil_servant_low_25000(self):
        """INR 25,000/mo — tax-free; NPS (10% basic+DA) + PT only."""
        net = compute_net_monthly(25000.0, "CivilServant", 1.0)
        assert 22500.0 <= net <= 24500.0, f"got {net}"

    def test_civil_servant_mid_70000(self):
        """INR 70,000/mo (8.4L/yr) — tax-free under 87A; NPS deduction larger than EPF."""
        net = compute_net_monthly(70000.0, "CivilServant", 1.0)
        assert 64000.0 <= net <= 68000.0, f"got {net}"

    def test_civil_servant_high_150000(self):
        """INR 1,50,000/mo — slab tax + NPS; net below employee due to 10% NPS on basic+DA."""
        net = compute_net_monthly(150000.0, "CivilServant", 1.0)
        assert 120000.0 <= net <= 137000.0, f"got {net}"

    # -- SelfEmployedIncome --
    def test_self_employed_low_30000(self):
        """INR 30,000/mo — no EPF/ESI, no standard deduction; tax-free under 87A; PT only."""
        net = compute_net_monthly(30000.0, "SelfEmployedIncome", 1.0)
        assert 29000.0 <= net <= 30000.0, f"got {net}"

    def test_self_employed_mid_80000(self):
        """INR 80,000/mo (9.6L/yr) — below 12L total income, tax-free; PT only."""
        net = compute_net_monthly(80000.0, "SelfEmployedIncome", 1.0)
        assert 79000.0 <= net <= 80000.0, f"got {net}"

    def test_self_employed_high_150000(self):
        """INR 1,50,000/mo (18L/yr) — full slab tax, no standard deduction."""
        net = compute_net_monthly(150000.0, "SelfEmployedIncome", 1.0)
        assert 128000.0 <= net <= 142000.0, f"got {net}"


# ─────────────────────────────────────────────────────────────────────────────
# 2. Edge cases and global invariants
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross(self):
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            assert compute_net_monthly(0.0, it, 1.0) == 0.0

    def test_negative_gross_treated_as_zero(self):
        assert compute_net_monthly(-100.0, "EmployeeSalary", 1.0) == 0.0

    def test_net_never_exceeds_gross(self):
        """Net must always be <= gross, for every income type, at any level."""
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            for gross in [5000.0, 20000.0, 60000.0, 150000.0, 500000.0, 2_500_000.0]:
                net = compute_net_monthly(gross, it, 1.0)
                assert net <= gross + 0.01, f"{it} net {net} exceeds gross {gross}"

    def test_net_never_negative(self):
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            for gross in [500.0, 5000.0, 60000.0, 5_000_000.0]:
                assert compute_net_monthly(gross, it, 1.0) >= 0.0

    def test_monotonically_non_decreasing(self):
        """
        Higher gross -> higher (or near-equal) net. A small downward tolerance is
        permitted ONLY to absorb the documented ~104% effective marginal rate in
        the 87A-rebate and surcharge marginal-relief zones (cess on relieved tax);
        see TestMarginalReliefQuirk and _CESS_RELIEF_DIP_PER_INR.
        """
        step = 1000
        tol = _CESS_RELIEF_DIP_PER_INR * step
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            prev = -1.0
            for gi in range(2000, 3_000_001, step):
                net = compute_net_monthly(float(gi), it, 1.0)
                assert net >= prev - tol, (
                    f"{it}: net {net} dropped > tolerance below {prev} at gross {gi}"
                )
                prev = net


# ─────────────────────────────────────────────────────────────────────────────
# 3. Marginal-relief quirk — explicit characterisation (documented behaviour)
# ─────────────────────────────────────────────────────────────────────────────

class TestMarginalReliefQuirk:
    """
    The 4% Health & Education Cess applies on top of marginally-relieved tax, so
    net income has a tiny downward wrinkle in the relief zones. We assert it is
    REAL but BOUNDED (never more than the tolerance), rather than pretending the
    real tax code is strictly monotonic here.
    """

    def test_dip_is_bounded(self):
        step = 250
        tol = _CESS_RELIEF_DIP_PER_INR * step
        worst = 0.0
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            prev = -1.0
            for gi in range(90000, 1_800_001, step):
                net = compute_net_monthly(float(gi), it, 1.0)
                if prev >= 0.0:
                    worst = max(worst, prev - net)
                prev = net
        assert worst <= tol, f"max net dip {worst} exceeds tolerance {tol}"

    def test_strictly_monotone_outside_relief_zones(self):
        """Below 50L/yr and clear of the 87A band, net is strictly non-decreasing."""
        # gross/mo grid kept below the 87A relief band (<= ~1,00,000/mo total-income side)
        grid = [5000.0, 20000.0, 40000.0, 60000.0, 80000.0, 99000.0]
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            nets = [compute_net_monthly(g, it, 1.0) for g in grid]
            assert all(b >= a - 0.01 for a, b in zip(nets, nets[1:])), f"{it}: {nets}"


# ─────────────────────────────────────────────────────────────────────────────
# 4. Type guard, fraction validation, case-insensitivity
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError, match="tax_engine_in only handles"):
            compute_net_monthly(50000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(50000.0, "ManagementFee", 1.0)

    def test_fraction_zero_raises(self):
        with pytest.raises(ValueError, match="fraction"):
            compute_net_monthly(50000.0, "EmployeeSalary", 0.0)

    def test_fraction_above_one_raises(self):
        with pytest.raises(ValueError, match="fraction"):
            compute_net_monthly(50000.0, "EmployeeSalary", 1.5)

    def test_case_insensitive_all_types(self):
        assert compute_net_monthly(50000.0, "employeesalary", 1.0) == \
               compute_net_monthly(50000.0, "EMPLOYEESALARY", 1.0) == \
               compute_net_monthly(50000.0, "EmployeeSalary", 1.0)
        assert compute_net_monthly(50000.0, "civilservant", 1.0) == \
               compute_net_monthly(50000.0, "CivilServant", 1.0)
        assert compute_net_monthly(50000.0, "self employed income", 1.0) == \
               compute_net_monthly(50000.0, "SelfEmployedIncome", 1.0)


# ─────────────────────────────────────────────────────────────────────────────
# 5. Part-time fraction
# ─────────────────────────────────────────────────────────────────────────────

class TestPartTime:

    def test_half_time_equals_half_gross(self):
        """fraction=0.5 on 1,20,000 must equal full-time on 60,000."""
        assert compute_net_monthly(120000.0, "EmployeeSalary", 0.5) == \
               compute_net_monthly(60000.0, "EmployeeSalary", 1.0)

    def test_fraction_reduces_net(self):
        full = compute_net_monthly(150000.0, "EmployeeSalary", 1.0)
        part = compute_net_monthly(150000.0, "EmployeeSalary", 0.6)
        assert part < full


# ─────────────────────────────────────────────────────────────────────────────
# 6. Slab schedule unit tests (Section 115BAC(1A), new regime)
# ─────────────────────────────────────────────────────────────────────────────

class TestSlabs:

    def test_zero(self):
        assert _apply_income_tax_slabs(0.0) == 0.0

    def test_within_nil_band(self):
        assert _apply_income_tax_slabs(400000.0) == 0.0

    def test_at_8L_boundary(self):
        """5% on the 4L-8L band = 20,000."""
        assert _apply_income_tax_slabs(800000.0) == pytest.approx(20000.0, abs=0.01)

    def test_at_12L_boundary(self):
        """20,000 + 10% of (12L-8L) = 60,000 (= the 87A rebate ceiling)."""
        assert _apply_income_tax_slabs(1200000.0) == pytest.approx(60000.0, abs=0.01)

    def test_at_24L_boundary(self):
        """Sum across all bands up to 24L = 3,00,000."""
        expected = (0.05 * 400000 + 0.10 * 400000 + 0.15 * 400000
                    + 0.20 * 400000 + 0.25 * 400000)
        assert _apply_income_tax_slabs(2400000.0) == pytest.approx(expected, abs=0.01)
        assert _apply_income_tax_slabs(2400000.0) == pytest.approx(300000.0, abs=0.01)

    def test_above_top_band(self):
        """30% on the slice above 24L."""
        expected = 300000.0 + 0.30 * (3000000.0 - 2400000.0)
        assert _apply_income_tax_slabs(3000000.0) == pytest.approx(expected, abs=0.01)


# ─────────────────────────────────────────────────────────────────────────────
# 7. Rebate, marginal relief, cess anchors
# ─────────────────────────────────────────────────────────────────────────────

class TestRebateAndCess:

    def test_income_up_to_12L_is_tax_free(self):
        """A self-employed person at exactly 12L taxable pays zero tax (full 87A rebate)."""
        b = breakdown(100000.0, "SelfEmployedIncome")   # 12,00,000/yr, no standard deduction
        assert b["taxable_annual"] == pytest.approx(1200000.0, abs=0.01)
        assert b["income_tax_annual"] == 0.0

    def test_salaried_12_75L_is_tax_free(self):
        """Salaried gross 1,06,250/mo => taxable 12L after standard deduction => nil tax."""
        b = breakdown(106250.0, "EmployeeSalary")
        assert b["taxable_annual"] == pytest.approx(1200000.0, abs=0.01)
        assert b["income_tax_annual"] == 0.0

    def test_marginal_relief_just_above_12L(self):
        """
        Taxable 12,10,000: slab tax 61,500, but marginal relief caps tax at the
        10,000 excess; +4% cess => 10,400 (matches the CBDT illustration).
        Modelled via self-employed (no standard deduction) at 1,00,833.33/mo.
        """
        b = breakdown(1210000.0 / 12.0, "SelfEmployedIncome")
        assert b["taxable_annual"] == pytest.approx(1210000.0, abs=1.0)
        assert b["income_tax_annual"] == pytest.approx(10400.0, abs=5.0)

    def test_cess_is_four_percent(self):
        """Above the relief band, cess must be exactly 4% of (tax + surcharge)."""
        b = breakdown(150000.0, "SelfEmployedIncome")   # 18L taxable, no relief
        base = b["slab_tax_annual"] - b["rebate_87a"] + b["surcharge_annual"]
        assert b["cess_annual"] == pytest.approx(0.04 * base, abs=0.5)


# ─────────────────────────────────────────────────────────────────────────────
# 8. Social contributions + ceiling boundaries
# ─────────────────────────────────────────────────────────────────────────────

class TestSocialContributions:

    def test_epf_below_ceiling(self):
        """basic+DA = 50% of gross; below the 15,000 wage cap EPF = 12% of basic."""
        b = breakdown(20000.0, "EmployeeSalary")        # basic+DA = 10,000
        assert b["epf_monthly"] == pytest.approx(0.12 * 10000.0, abs=0.01)

    def test_epf_ceiling_boundary(self):
        """
        EPF wage caps at 15,000 basic+DA. With basic = 50% gross, the cap binds at
        gross = 30,000; EPF = 12% of 15,000 = 1,800 and stays flat above.
        """
        assert breakdown(30000.0, "EmployeeSalary")["epf_monthly"] == pytest.approx(1800.0, abs=0.01)
        assert breakdown(60000.0, "EmployeeSalary")["epf_monthly"] == pytest.approx(1800.0, abs=0.01)
        assert breakdown(29000.0, "EmployeeSalary")["epf_monthly"] < 1800.0

    def test_esi_applies_at_or_below_21000(self):
        """ESI employee 0.75% of gross applies only when gross <= 21,000."""
        assert breakdown(21000.0, "EmployeeSalary")["esi_monthly"] == pytest.approx(0.0075 * 21000.0, abs=0.01)

    def test_esi_ceiling_boundary(self):
        """At gross 21,001 ESI no longer applies (drops to zero)."""
        assert breakdown(21000.0, "EmployeeSalary")["esi_monthly"] > 0.0
        assert breakdown(21001.0, "EmployeeSalary")["esi_monthly"] == 0.0

    def test_civil_servant_nps_not_epf(self):
        """Civil servant has NPS (10% of basic+DA, no cap) and zero EPF/ESI."""
        b = breakdown(150000.0, "CivilServant")          # basic+DA = 75,000
        assert b["epf_monthly"] == 0.0
        assert b["esi_monthly"] == 0.0
        assert b["nps_monthly"] == pytest.approx(0.10 * 75000.0, abs=0.01)

    def test_self_employed_no_epf_esi_nps(self):
        b = breakdown(120000.0, "SelfEmployedIncome")
        assert b["epf_monthly"] == 0.0
        assert b["esi_monthly"] == 0.0
        assert b["nps_monthly"] == 0.0

    def test_professional_tax_slabs(self):
        """Maharashtra PT: nil <=7,500; 175 up to 10,000; 200 above."""
        assert breakdown(7000.0, "EmployeeSalary")["professional_tax_monthly"] == 0.0
        assert breakdown(9000.0, "EmployeeSalary")["professional_tax_monthly"] == 175.0
        assert breakdown(50000.0, "EmployeeSalary")["professional_tax_monthly"] == 200.0


# ─────────────────────────────────────────────────────────────────────────────
# 9. Employer social contribution rate
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRate:

    def test_employee_rate(self):
        assert get_employer_social_contribution_rate("EmployeeSalary") == pytest.approx(0.13)

    def test_civil_servant_rate(self):
        assert get_employer_social_contribution_rate("CivilServant") == pytest.approx(0.14)

    def test_self_employed_rate(self):
        assert get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("ManagementFee")


# ─────────────────────────────────────────────────────────────────────────────
# 10. breakdown() internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_net_matches_compute(self):
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            b = breakdown(95000.0, it)
            assert b["net_monthly"] == compute_net_monthly(95000.0, it, 1.0)

    def test_required_fields_present(self):
        required = {
            "gross_monthly", "income_type", "basic_da_monthly",
            "epf_monthly", "esi_monthly", "nps_monthly", "professional_tax_monthly",
            "social_monthly", "social_annual", "standard_deduction", "taxable_annual",
            "slab_tax_annual", "rebate_87a", "surcharge_annual", "cess_annual",
            "income_tax_annual", "income_tax_monthly", "net_monthly", "effective_rate_pct",
        }
        assert required.issubset(breakdown(95000.0).keys())

    def test_zero_gross_breakdown(self):
        b = breakdown(0.0, "EmployeeSalary")
        assert b["net_monthly"] == 0.0 and b["income_tax_annual"] == 0.0

    def test_standard_deduction_only_for_salaried(self):
        assert breakdown(95000.0, "EmployeeSalary")["standard_deduction"] == 75000.0
        assert breakdown(95000.0, "CivilServant")["standard_deduction"] == 75000.0
        assert breakdown(95000.0, "SelfEmployedIncome")["standard_deduction"] == 0.0

    def test_components_sum_to_social(self):
        b = breakdown(20000.0, "EmployeeSalary")
        total = b["epf_monthly"] + b["esi_monthly"] + b["nps_monthly"] + b["professional_tax_monthly"]
        assert b["social_monthly"] == pytest.approx(total, abs=0.01)


# ─────────────────────────────────────────────────────────────────────────────
# 11. Golden values — deterministic regression anchors (INR, FY 2025-26)
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values for the FY 2025-26 new-regime parameters.
    These must remain stable across refactors. (basic+DA assumed 50% of gross.)
    """

    def test_employee_golden(self):
        assert compute_net_monthly(20000.0, "EmployeeSalary", 1.0) == pytest.approx(18450.0, abs=0.02)
        assert compute_net_monthly(60000.0, "EmployeeSalary", 1.0) == pytest.approx(58000.0, abs=0.02)
        assert compute_net_monthly(150000.0, "EmployeeSalary", 1.0) == pytest.approx(135433.33, abs=0.02)

    def test_civil_servant_golden(self):
        assert compute_net_monthly(25000.0, "CivilServant", 1.0) == pytest.approx(23550.0, abs=0.02)
        assert compute_net_monthly(70000.0, "CivilServant", 1.0) == pytest.approx(66300.0, abs=0.02)
        assert compute_net_monthly(150000.0, "CivilServant", 1.0) == pytest.approx(129733.33, abs=0.02)

    def test_self_employed_golden(self):
        assert compute_net_monthly(30000.0, "SelfEmployedIncome", 1.0) == pytest.approx(29791.67, abs=0.02)
        assert compute_net_monthly(80000.0, "SelfEmployedIncome", 1.0) == pytest.approx(79791.67, abs=0.02)
        assert compute_net_monthly(150000.0, "SelfEmployedIncome", 1.0) == pytest.approx(135925.0, abs=0.02)