"""
test_tax_engine_se.py
Unit tests for the Swedish Tax Engine (inkomstår 2025).

Run with:
    python -m pytest tests/tax/test_tax_engine_se.py -v

Coverage:
    TestEmployeeSalary        — low / mid / high gross; plausible range assertions
    TestCivilServant          — identical tax rules to EmployeeSalary; 3 gross levels
    TestSelfEmployedIncome    — egenavgifter + JSA path; 3 gross levels
    TestEdgeCases             — zero, negative, floor, net ≤ gross
    TestMonotonicity          — strictly non-decreasing net across all types
    TestTypeGuard             — unsupported types raise ValueError; case-insensitive OK
    TestEmployerRate          — get_employer_social_contribution_rate() per type
    TestSocialCeilings        — boundary at pension-fee ceiling (~EUR 4,897/mo)
    TestStateTaxBoundary      — boundary at skiktgräns (~EUR 4,841/mo)
    TestBreakdown             — breakdown() fields, consistency, correctness
    TestGoldenValues          — deterministic regression anchors for all three types
    TestCivilServantEquality  — CivilServant == EmployeeSalary at every gross level
    TestFractionOfTime        — part-time factor scales correctly

All amounts are gross EUR, fraction_of_time=1.0 unless noted.

Golden values were computed from the reference implementation on 2025-04-03.
"""

import pytest
from icm.backend.engines.tax.tax_engine_se import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _grundavdrag_sek,
    _jobbskatteavdrag_sek,
    _apply_kommunalskatt,
    _apply_statlig_skatt,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. EmployeeSalary — three salary levels
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployeeSalary:
    """
    Plausibility ranges for private-sector employees.
    Sweden's effective marginal rate below the state-tax threshold is ~20–25 %
    (kommunalskatt minus jobbskatteavdrag); it jumps ~20 pp above it.
    """

    def test_low_gross_1500(self):
        """EUR 1,500/mo gross — Sweden has generous JSA at low incomes, net should be high."""
        net = compute_net_monthly(1500.0, "EmployeeSalary", 1.0)
        assert 1200.0 <= net <= 1500.0, f"Low salary: net {net} outside [1200, 1500]"

    def test_mid_gross_3500(self):
        """EUR 3,500/mo gross — below state-tax threshold, effective rate ~19–22 %."""
        net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert 2600.0 <= net <= 3100.0, f"Mid salary: net {net} outside [2600, 3100]"

    def test_high_gross_6000(self):
        """EUR 6,000/mo gross — above state-tax threshold, effective rate ~26–30 %."""
        net = compute_net_monthly(6000.0, "EmployeeSalary", 1.0)
        assert 4000.0 <= net <= 4900.0, f"High salary: net {net} outside [4000, 4900]"

    def test_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross income."""
        for gross in [500.0, 1500.0, 3500.0, 6000.0, 12000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net <= gross + 0.01, f"Net {net} exceeds gross {gross}"


# ─────────────────────────────────────────────────────────────────────────────
# 2. CivilServant — identical tax rules to EmployeeSalary
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    Swedish civil servants (statsanställda / kommunanställda) pay the same
    kommunalskatt, statlig skatt, allmän pensionsavgift, and receive the same
    jobbskatteavdrag as private-sector employees.  The only differences are in
    occupational pension schemes (PA 16 vs ITP), which are not modelled here.
    """

    def test_low_gross_2000(self):
        """EUR 2,000/mo gross — plausibility range for a civil servant."""
        net = compute_net_monthly(2000.0, "CivilServant", 1.0)
        assert 1600.0 <= net <= 1900.0, f"CivilServant low: net {net} outside [1600, 1900]"

    def test_mid_gross_2500(self):
        """EUR 2,500/mo gross — mid-range civil servant salary."""
        net = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert 2000.0 <= net <= 2300.0, f"CivilServant mid: net {net} outside [2000, 2300]"

    def test_high_gross_4500(self):
        """EUR 4,500/mo gross — senior civil servant."""
        net = compute_net_monthly(4500.0, "CivilServant", 1.0)
        assert 3300.0 <= net <= 3900.0, f"CivilServant high: net {net} outside [3300, 3900]"


# ─────────────────────────────────────────────────────────────────────────────
# 3. SelfEmployedIncome — egenavgifter + JSA path
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    Swedish self-employed pay egenavgifter at 28.97 % on 75 % of gross (SAL 3 kap.),
    but also receive jobbskatteavdrag on their net business income (FFI).  Effective
    rates are higher than for employees due to higher social contributions.
    """

    def test_low_gross_1500(self):
        """EUR 1,500/mo gross — floor may apply at very low SE income."""
        net = compute_net_monthly(1500.0, "SelfEmployedIncome", 1.0)
        assert net >= 1500.0 * 0.35, f"SE low: net {net} fell below 35 % floor"
        assert net <= 1500.0, f"SE low: net {net} exceeds gross"

    def test_mid_gross_3000(self):
        """EUR 3,000/mo gross — plausible range after egenavgifter + income tax."""
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert 1600.0 <= net <= 2200.0, f"SE mid: net {net} outside [1600, 2200]"

    def test_high_gross_7000(self):
        """EUR 7,000/mo gross — above state-tax threshold, effective rate ~40–48 %."""
        net = compute_net_monthly(7000.0, "SelfEmployedIncome", 1.0)
        assert 3300.0 <= net <= 4500.0, f"SE high: net {net} outside [3300, 4500]"

    def test_se_lower_net_than_employee(self):
        """
        At equivalent gross, SE net is lower than EmployeeSalary due to higher
        social contributions (28.97 % effective on 75 % of gross vs 0 % employee-side).
        """
        for gross in [2500.0, 4000.0, 6000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se < net_emp, (
                f"At gross {gross}: SE net {net_se} should be < employee net {net_emp}"
            )


# ─────────────────────────────────────────────────────────────────────────────
# 4. Edge cases and boundary conditions
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross_employee(self):
        assert compute_net_monthly(0.0, "EmployeeSalary", 1.0) == 0.0

    def test_zero_gross_se(self):
        assert compute_net_monthly(0.0, "SelfEmployedIncome", 1.0) == 0.0

    def test_negative_gross_clipped(self):
        """Negative gross must return 0.0 without error."""
        assert compute_net_monthly(-500.0, "EmployeeSalary", 1.0) == 0.0

    def test_floor_clamp_tiny_income(self):
        """For very low gross, net must be at least 35 % of gross."""
        for gross in [50.0, 100.0, 300.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net >= gross * 0.35 - 0.01, (
                f"Net {net} fell below 35 % floor for gross {gross}"
            )

    def test_net_never_exceeds_gross_all_types(self):
        """Net ≤ gross must hold for all three income types."""
        for itype in ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]:
            for gross in [500.0, 2000.0, 5000.0, 10000.0]:
                net = compute_net_monthly(gross, itype, 1.0)
                assert net <= gross + 0.01, (
                    f"{itype} gross={gross}: net {net} exceeds gross"
                )


# ─────────────────────────────────────────────────────────────────────────────
# 5. Monotonicity — higher gross must never produce lower net
# ─────────────────────────────────────────────────────────────────────────────

class TestMonotonicity:

    @pytest.mark.parametrize("income_type", [
        "EmployeeSalary", "CivilServant", "SelfEmployedIncome"
    ])
    def test_monotonically_non_decreasing(self, income_type):
        """Net income must be non-decreasing as gross income increases."""
        gross_levels = [500.0, 1000.0, 1500.0, 2000.0, 2500.0, 3000.0,
                        3500.0, 4000.0, 4500.0, 5000.0, 6000.0, 8000.0, 12000.0]
        prev_net = 0.0
        for gross in gross_levels:
            net = compute_net_monthly(gross, income_type, 1.0)
            assert net >= prev_net - 0.01, (
                f"{income_type} gross={gross}: net {net} < previous net {prev_net}"
            )
            prev_net = net


# ─────────────────────────────────────────────────────────────────────────────
# 6. Type guard — unsupported types and case-insensitivity
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError, match="tax_engine_se only handles"):
            compute_net_monthly(3000.0, "RentExisting", 1.0)

    def test_another_unsupported_type_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(3000.0, "ManagementFee", 1.0)

    def test_case_insensitive_employee_salary(self):
        ref = compute_net_monthly(2500.0, "EmployeeSalary", 1.0)
        assert compute_net_monthly(2500.0, "employeesalary", 1.0) == ref
        assert compute_net_monthly(2500.0, "EMPLOYEESALARY", 1.0) == ref
        assert compute_net_monthly(2500.0, "employee salary", 1.0) == ref

    def test_case_insensitive_civil_servant(self):
        ref = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert compute_net_monthly(2500.0, "civilservant", 1.0) == ref
        assert compute_net_monthly(2500.0, "CIVILSERVANT", 1.0) == ref

    def test_case_insensitive_self_employed(self):
        ref = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert compute_net_monthly(3000.0, "selfemployedincome", 1.0) == ref

    def test_employer_rate_unsupported_raises(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("RentExisting")


# ─────────────────────────────────────────────────────────────────────────────
# 7. Employer social contribution rate
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRate:
    """
    SAL (2000:980) 2 kap.: standard arbetsgivaravgifter = 31.42 % for both
    private-sector and public-sector employers.  SE has no employer → 0.0.
    """

    def test_employee_rate_is_3142(self):
        rate = get_employer_social_contribution_rate("EmployeeSalary")
        assert abs(rate - 0.3142) < 1e-9, f"Expected 0.3142, got {rate}"

    def test_civil_servant_rate_is_3142(self):
        """Public-sector employer rate is identical to private-sector."""
        rate = get_employer_social_contribution_rate("CivilServant")
        assert abs(rate - 0.3142) < 1e-9, f"Expected 0.3142, got {rate}"

    def test_se_rate_is_zero(self):
        """Self-employed have no employer — rate must be 0.0."""
        rate = get_employer_social_contribution_rate("SelfEmployedIncome")
        assert rate == 0.0

    def test_case_insensitive(self):
        assert get_employer_social_contribution_rate("employeesalary") == pytest.approx(0.3142)
        assert get_employer_social_contribution_rate("CIVILSERVANT") == pytest.approx(0.3142)
        assert get_employer_social_contribution_rate("selfemployedincome") == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 8. Social contribution ceiling boundaries
# ─────────────────────────────────────────────────────────────────────────────

class TestSocialCeilings:
    """
    Allmän pensionsavgift ceiling: 8.07 × IBB = 8.07 × 80,600 = 650,442 SEK/yr
    ≈ 58,757 EUR/yr ≈ EUR 4,897/mo gross (APL 1994:1744 § 4).

    Below ceiling: pension fee increases with gross (7 % marginal rate).
    Above ceiling: pension fee is flat (no additional fee).
    """

    def test_pension_fee_increases_below_ceiling(self):
        """Below the ceiling, higher gross → higher pension fee → slightly different net."""
        # Two points below the ceiling
        net_4000 = compute_net_monthly(4000.0, "EmployeeSalary", 1.0)
        net_4800 = compute_net_monthly(4800.0, "EmployeeSalary", 1.0)
        assert net_4800 > net_4000, "Net should be higher at 4800 than at 4000"

    def test_above_ceiling_pension_fee_flat(self):
        """
        Well above the pension ceiling (EUR 4,897/mo), the pension fee is capped.
        The marginal increment of net should reflect this.
        """
        # At EUR 6,000 and EUR 7,000 — both well above the ceiling
        # The difference in net should be purely from income tax, not pension fee
        net_6000 = compute_net_monthly(6000.0, "EmployeeSalary", 1.0)
        net_7000 = compute_net_monthly(7000.0, "EmployeeSalary", 1.0)
        delta = net_7000 - net_6000
        # Delta should be positive and reflect post-state-tax net marginal rate
        assert 0 < delta < 1000.0, f"Unexpected delta {delta} above pension ceiling"

    def test_net_at_ceiling_boundary(self):
        """At the pension-fee ceiling (~EUR 4,897/mo), net must be in plausible range."""
        # Ceiling in EUR: 650,442 SEK / 12 months / 11.07 SEK·EUR⁻¹ ≈ 4,897 EUR/mo
        gross_at_ceiling = 4897.0
        net = compute_net_monthly(gross_at_ceiling, "EmployeeSalary", 1.0)
        assert 3600.0 <= net <= 4200.0, (
            f"At pension ceiling: net {net} outside [3600, 4200]"
        )


# ─────────────────────────────────────────────────────────────────────────────
# 9. State tax boundary (skiktgräns)
# ─────────────────────────────────────────────────────────────────────────────

class TestStateTaxBoundary:
    """
    Statlig inkomstskatt (20 %) kicks in when beskattningsbar förvärvsinkomst
    exceeds 625,800 SEK/yr (SFS 2024:1009).  The gross income breakpoint is
    ~643,100 SEK/yr ≈ EUR 4,841/mo.
    """

    def test_below_state_tax_threshold(self):
        """Just below threshold: no statlig skatt should be assessed."""
        b = breakdown(4841.0, "EmployeeSalary")
        assert b["statlig_skatt_sek"] == 0.0, (
            f"Expected 0 statlig skatt just below threshold, got {b['statlig_skatt_sek']}"
        )

    def test_above_state_tax_threshold(self):
        """Well above threshold: statlig skatt must be positive."""
        b = breakdown(6000.0, "EmployeeSalary")
        assert b["statlig_skatt_sek"] > 0.0, "Expected positive statlig skatt above threshold"

    def test_state_tax_increases_with_income(self):
        """Statlig skatt must be higher at EUR 8,000 than at EUR 6,000."""
        stat_6000 = breakdown(6000.0, "EmployeeSalary")["statlig_skatt_sek"]
        stat_8000 = breakdown(8000.0, "EmployeeSalary")["statlig_skatt_sek"]
        assert stat_8000 > stat_6000, "Statlig skatt should increase with income above threshold"


# ─────────────────────────────────────────────────────────────────────────────
# 10. Breakdown helper — fields, consistency, and internal correctness
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    REQUIRED_KEYS = {
        "gross_monthly_eur", "gross_monthly_sek", "income_type",
        "pension_fee_monthly_sek", "egenavgifter_monthly_sek",
        "ffi_annual_sek", "grundavdrag_sek", "beskattningsbar_sek",
        "kommunalskatt_sek", "statlig_skatt_sek", "jobbskatteavdrag_sek",
        "pension_skattereduktion_sek", "total_reductions_sek", "net_tax_sek",
        "net_monthly_sek", "net_monthly_eur", "effective_rate_pct",
    }

    def test_required_fields_present(self):
        b = breakdown(3000.0, "EmployeeSalary")
        assert self.REQUIRED_KEYS.issubset(b.keys())

    def test_net_monthly_consistent_with_compute(self):
        """breakdown().net_monthly_eur must match compute_net_monthly() exactly."""
        for gross in [1500.0, 3000.0, 5000.0]:
            for itype in ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]:
                b   = breakdown(gross, itype)
                net = compute_net_monthly(gross, itype, 1.0)
                assert b["net_monthly_eur"] == net, (
                    f"{itype} gross={gross}: breakdown={b['net_monthly_eur']} vs compute={net}"
                )

    def test_pension_fee_rate_employee(self):
        """Employee pension fee must be 7 % of gross (up to ceiling)."""
        b = breakdown(3000.0, "EmployeeSalary")
        expected_monthly = round(3000.0 * 11.07 * 0.07, 2)
        assert abs(b["pension_fee_monthly_sek"] - expected_monthly) < 0.05, (
            f"Pension fee: expected ~{expected_monthly}, got {b['pension_fee_monthly_sek']}"
        )

    def test_pension_fee_zero_for_se(self):
        """Self-employed have no pension fee (egenavgifter include pension component)."""
        b = breakdown(3000.0, "SelfEmployedIncome")
        assert b["pension_fee_monthly_sek"] == 0.0

    def test_egenavgifter_zero_for_employee(self):
        """Employees have no egenavgifter."""
        b = breakdown(3000.0, "EmployeeSalary")
        assert b["egenavgifter_monthly_sek"] == 0.0

    def test_egenavgifter_positive_for_se(self):
        """Self-employed must have positive egenavgifter."""
        b = breakdown(3000.0, "SelfEmployedIncome")
        assert b["egenavgifter_monthly_sek"] > 0.0

    def test_jobbskatteavdrag_capped_by_kommunalskatt(self):
        """Total reductions can never exceed kommunalskatt."""
        for gross in [1000.0, 2500.0, 5000.0]:
            b = breakdown(gross, "EmployeeSalary")
            assert b["total_reductions_sek"] <= b["kommunalskatt_sek"] + 0.01, (
                f"Reductions {b['total_reductions_sek']} exceed kommunalskatt "
                f"{b['kommunalskatt_sek']} at gross {gross}"
            )

    def test_zero_gross_returns_zeros(self):
        b = breakdown(0.0, "EmployeeSalary")
        assert b["net_monthly_eur"] == 0.0
        assert b["net_monthly_sek"] == 0.0

    def test_effective_rate_in_range(self):
        """Effective rate must be between 0 % and 70 % for all income types."""
        for gross in [1000.0, 3000.0, 8000.0]:
            for itype in ["EmployeeSalary", "SelfEmployedIncome"]:
                b = breakdown(gross, itype)
                assert 0.0 <= b["effective_rate_pct"] < 70.0, (
                    f"{itype} gross={gross}: effective rate {b['effective_rate_pct']} out of range"
                )


# ─────────────────────────────────────────────────────────────────────────────
# 11. Grundavdrag unit tests
# ─────────────────────────────────────────────────────────────────────────────

class TestGrundavdrag:
    """
    IL (1999:1229) 63 kap. 3 §.  PBB = 58,800.
    Segment boundaries (FFI in SEK): 58,212 | 159,936 | 182,868 | 463,344
    GA floors/ceilings: 24,900 / 45,300 / 17,300 (rounded up to nearest 100).
    """

    def test_minimum_allowance_below_099_pbb(self):
        """Below 0.99 × 58,800 = 58,212 SEK → GA = 0.423 × 58,800 = 24,884.4 → 24,900."""
        ga = _grundavdrag_sek(50_000.0)
        assert ga == pytest.approx(24_900.0, abs=200.0), f"GA below min threshold: {ga}"

    def test_maximum_allowance_at_plateau(self):
        """Between 2.72 and 3.11 × PBB (159,936–182,868 SEK) → GA = 0.770 × 58,800 ≈ 45,300."""
        ga = _grundavdrag_sek(170_000.0)
        assert ga == pytest.approx(45_300.0, abs=200.0), f"GA at plateau: {ga}"

    def test_floor_allowance_above_788_pbb(self):
        """Above 7.88 × 58,800 = 463,344 SEK → GA = 0.293 × 58,800 = 17,228.4 → 17,300."""
        ga = _grundavdrag_sek(600_000.0)
        assert ga == pytest.approx(17_300.0, abs=200.0), f"GA at high income: {ga}"

    def test_rounded_up_to_nearest_100(self):
        """Result must be a multiple of 100 (IL 63:2 rounding rule)."""
        for ffi in [30_000.0, 100_000.0, 200_000.0, 400_000.0, 700_000.0]:
            ga = _grundavdrag_sek(ffi)
            assert ga % 100 == 0.0, f"GA {ga} is not a multiple of 100 at FFI {ffi}"

    def test_non_decreasing_then_decreasing(self):
        """GA rises to its plateau then tapers — it should not be monotone overall."""
        ga_low  = _grundavdrag_sek(50_000.0)
        ga_peak = _grundavdrag_sek(170_000.0)
        ga_high = _grundavdrag_sek(700_000.0)
        assert ga_peak > ga_low,  "Peak GA should exceed low-income GA"
        assert ga_peak > ga_high, "Peak GA should exceed high-income GA"


# ─────────────────────────────────────────────────────────────────────────────
# 12. Jobbskatteavdrag unit tests
# ─────────────────────────────────────────────────────────────────────────────

class TestJobbskatteavdrag:
    """
    IL (1999:1229) 67 kap. 7 §, as amended by SFS 2024:1131.
    PBB = 58,800.  Kommunalskatt s = 0.3241.
    Segment boundaries (AI in SEK): 0.91 PBB = 53,508 | 3.24 PBB = 190,512 |
                                     8.08 PBB = 475,104
    """

    def test_zero_ai(self):
        ga = _grundavdrag_sek(0.0)
        assert _jobbskatteavdrag_sek(0.0, ga) == 0.0

    def test_segment4_is_flat(self):
        """Above 8.08 × PBB, the credit is a flat ceiling (no phase-out from 2025)."""
        ga_high = _grundavdrag_sek(700_000.0)
        jsa_just_above = _jobbskatteavdrag_sek(480_000.0, ga_high)
        jsa_well_above = _jobbskatteavdrag_sek(1_000_000.0, ga_high)
        # Both should be the same flat ceiling (same GA assumed for simplicity)
        assert abs(jsa_just_above - jsa_well_above) < 50.0, (
            f"Segment 4 should be flat: {jsa_just_above} vs {jsa_well_above}"
        )

    def test_credit_non_negative(self):
        """JSA must never be negative."""
        for ai in [0.0, 10_000.0, 100_000.0, 500_000.0, 1_000_000.0]:
            ga = _grundavdrag_sek(ai)
            assert _jobbskatteavdrag_sek(ai, ga) >= 0.0, f"Negative JSA at AI={ai}"


# ─────────────────────────────────────────────────────────────────────────────
# 13. CivilServant == EmployeeSalary at every gross level
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServantEquality:
    """
    Swedish civil servants and private-sector employees are subject to identical
    income tax rules and statutory social contributions.  compute_net_monthly()
    must return the same value for both.
    """

    def test_identical_at_low_gross(self):
        assert compute_net_monthly(1500.0, "EmployeeSalary", 1.0) == \
               compute_net_monthly(1500.0, "CivilServant", 1.0)

    def test_identical_at_mid_gross(self):
        assert compute_net_monthly(3500.0, "EmployeeSalary", 1.0) == \
               compute_net_monthly(3500.0, "CivilServant", 1.0)

    def test_identical_at_high_gross(self):
        assert compute_net_monthly(6000.0, "EmployeeSalary", 1.0) == \
               compute_net_monthly(6000.0, "CivilServant", 1.0)

    def test_identical_above_state_tax(self):
        assert compute_net_monthly(8000.0, "EmployeeSalary", 1.0) == \
               compute_net_monthly(8000.0, "CivilServant", 1.0)


# ─────────────────────────────────────────────────────────────────────────────
# 14. Fraction of time (part-time scaling)
# ─────────────────────────────────────────────────────────────────────────────

class TestFractionOfTime:

    def test_full_time_equals_unit_fraction(self):
        assert compute_net_monthly(3000.0, "EmployeeSalary", 1.0) == \
               compute_net_monthly(3000.0, "EmployeeSalary", 1.0)

    def test_half_time_lower_net(self):
        """50 % fraction must produce lower net than 100 %."""
        net_full = compute_net_monthly(3000.0, "EmployeeSalary", 1.0)
        net_half = compute_net_monthly(3000.0, "EmployeeSalary", 0.5)
        assert net_half < net_full, "Half-time net should be lower than full-time net"

    def test_zero_fraction_returns_zero(self):
        assert compute_net_monthly(3000.0, "EmployeeSalary", 0.0) == 0.0

    def test_half_time_equivalent_to_half_gross(self):
        """compute(gross, _, 0.5) must equal compute(gross × 0.5, _, 1.0)."""
        net_fraction  = compute_net_monthly(4000.0, "EmployeeSalary", 0.5)
        net_half_gross = compute_net_monthly(2000.0, "EmployeeSalary", 1.0)
        assert net_fraction == net_half_gross, (
            f"fraction=0.5 result {net_fraction} != half-gross result {net_half_gross}"
        )


# ─────────────────────────────────────────────────────────────────────────────
# 15. Golden values — deterministic regression anchors
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values for the 2025 Swedish tax parameters.
    These must remain stable across all future refactors.

    Values computed from the reference implementation (2025-04-03) using:
        PBB = 58,800 SEK  |  IBB = 80,600 SEK  |  SEK/EUR = 11.07
        Kommunalskatt = 32.41 %  |  Skiktgräns = 625,800 SEK
        Egenavgifter 28.97 % on 75 % of SE gross
        Jobbskatteavdrag: 4-segment, no phase-out (SFS 2024:1131)
    """

    # ── EmployeeSalary ────────────────────────────────────────────────────────

    def test_employee_2150_golden(self):
        """EUR 2,150 gross/mo → net EUR 1,808.22."""
        net = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(1808.22, abs=0.05)

    def test_employee_3500_golden(self):
        """EUR 3,500 gross/mo → net EUR 2,838.38."""
        net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(2838.38, abs=0.05)

    def test_employee_6000_golden(self):
        """EUR 6,000 gross/mo → net EUR 4,401.51 (above state-tax threshold)."""
        net = compute_net_monthly(6000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(4401.51, abs=0.05)

    # ── CivilServant ─────────────────────────────────────────────────────────

    def test_civil_servant_2500_golden(self):
        """EUR 2,500 gross/mo → net EUR 2,075.30."""
        net = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert net == pytest.approx(2075.30, abs=0.05)

    def test_civil_servant_4500_golden(self):
        """EUR 4,500 gross/mo → net EUR 3,541.88."""
        net = compute_net_monthly(4500.0, "CivilServant", 1.0)
        assert net == pytest.approx(3541.88, abs=0.05)

    # ── SelfEmployedIncome ────────────────────────────────────────────────────

    def test_se_1500_golden(self):
        """EUR 1,500 gross/mo → net EUR 1,020.95."""
        net = compute_net_monthly(1500.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(1020.95, abs=0.05)

    def test_se_3000_golden(self):
        """EUR 3,000 gross/mo → net EUR 1,906.17."""
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(1906.17, abs=0.05)

    def test_se_7000_golden(self):
        """EUR 7,000 gross/mo → net EUR 3,973.97."""
        net = compute_net_monthly(7000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(3973.97, abs=0.05)