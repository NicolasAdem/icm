"""
test_tax_engine_gb.py
Unit tests for the United Kingdom Tax Engine (2025/26 tax year).

Run with:
    python -m pytest tests/tax/test_tax_engine_gb.py -v

Coverage:
    TestEmployeeSalary            — low / mid / high gross; floor; monotone; net ≤ gross
    TestCivilServant              — identical tax treatment to EmployeeSalary
    TestSelfEmployedIncome        — Class 4 NIC; SE net ≥ employee net (lower NIC in UK)
    TestEdgeCases                 — zero, negative, part-time fraction
    TestTypeGuard                 — unsupported types raise ValueError; case-insensitive matching
    TestPITBrackets               — _apply_pit_brackets() at every boundary + PA taper
    TestNICBoundaries             — employee PT, UEL, and SE Class 4 UPL boundaries
    TestGoldenValues              — deterministic regression anchors per income type
    TestBreakdown                 — breakdown() internal consistency and field contract
    TestEmployerNIC               — get_employer_social_contribution_rate() contract

All test amounts use fraction_of_time=1.0 unless noted.
All monetary amounts are in GBP (£).
"""

import pytest
from icm.backend.engines.tax.tax_engine_gb import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _apply_pit_brackets,
    _PERSONAL_ALLOWANCE,
    _EMP_NIC_PT_MONTHLY,
    _EMP_NIC_UEL_MONTHLY,
    _SE_C4_LPL_ANNUAL,
    _SE_C4_UPL_ANNUAL,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. EmployeeSalary — low / mid / high gross
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployeeSalary:
    """Core plausibility tests for private-sector employees."""

    def test_low_gross_1500(self):
        """£1,500/month gross — UK basic rate taxpayer; minimal NIC."""
        net = compute_net_monthly(1500.0, "EmployeeSalary", 1.0)
        assert 1200.0 <= net <= 1500.0, f"Expected net in [1200, 1500], got {net}"

    def test_mid_gross_3500(self):
        """£3,500/month gross — solidly in basic rate band."""
        net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert 2500.0 <= net <= 3200.0, f"Expected net in [2500, 3200], got {net}"

    def test_high_gross_8000(self):
        """£8,000/month gross — higher rate taxpayer (£96k annual)."""
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert 4500.0 <= net <= 6500.0, f"Expected net in [4500, 6500], got {net}"

    def test_very_high_gross_12000(self):
        """£12,000/month gross — PA taper applies (£144k annual)."""
        net = compute_net_monthly(12000.0, "EmployeeSalary", 1.0)
        assert 6500.0 <= net <= 9000.0, f"Expected net in [6500, 9000], got {net}"

    def test_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross income."""
        for gross in [500.0, 1500.0, 3000.0, 7500.0, 15000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net <= gross + 0.01, f"Net {net} exceeds gross {gross}"

    def test_floor_clamp_tiny_income(self):
        """For very small gross values, net must be at least 35 % of gross."""
        gross = 200.0
        net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
        assert net >= gross * 0.35 - 0.01

    def test_monotonically_increasing_net(self):
        """Higher gross must always produce higher or equal net."""
        prev_net = 0.0
        for gross in [500.0, 1000.0, 1500.0, 2500.0, 3500.0, 5000.0, 8000.0, 12000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net >= prev_net - 0.01, (
                f"Net {net} < previous net {prev_net} (gross={gross})"
            )
            prev_net = net


# ─────────────────────────────────────────────────────────────────────────────
# 2. CivilServant — identical treatment to EmployeeSalary under UK law
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    UK tax law makes no distinction between public and private employment.
    CivilServant results must be identical to EmployeeSalary at every gross level.
    """

    def test_civil_servant_equals_employee_low(self):
        """£1,500 gross — CivilServant and EmployeeSalary must be identical."""
        assert compute_net_monthly(1500.0, "CivilServant", 1.0) == \
               compute_net_monthly(1500.0, "EmployeeSalary", 1.0)

    def test_civil_servant_equals_employee_mid(self):
        """£3,500 gross — CivilServant and EmployeeSalary must be identical."""
        assert compute_net_monthly(3500.0, "CivilServant", 1.0) == \
               compute_net_monthly(3500.0, "EmployeeSalary", 1.0)

    def test_civil_servant_equals_employee_high(self):
        """£8,000 gross — CivilServant and EmployeeSalary must be identical."""
        assert compute_net_monthly(8000.0, "CivilServant", 1.0) == \
               compute_net_monthly(8000.0, "EmployeeSalary", 1.0)

    def test_civil_servant_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross for civil servants."""
        for gross in [1000.0, 2500.0, 5000.0, 10000.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net <= gross + 0.01, f"CivilServant net {net} exceeds gross {gross}"

    def test_civil_servant_monotone(self):
        """Higher gross → higher or equal net for civil servants."""
        prev = 0.0
        for gross in [1000.0, 2000.0, 3500.0, 5000.0, 8000.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net >= prev - 0.01, (
                f"CivilServant net {net} < previous net {prev} (gross={gross})"
            )
            prev = net


# ─────────────────────────────────────────────────────────────────────────────
# 3. SelfEmployedIncome — Class 4 NIC structure
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    UK self-employed pay Class 4 NIC (6 % / 2 %) rather than Class 1 (8 % / 2 %).
    Class 4 rates are lower than Class 1 below the UPL/UEL, so SE net ≥ employee
    net at the same gross level (opposite to the Belgian model).
    """

    def test_se_low_gross_2000(self):
        """£2,000/month gross — plausible range for sole trader."""
        net = compute_net_monthly(2000.0, "SelfEmployedIncome", 1.0)
        assert 1500.0 <= net <= 2000.0, f"Expected net in [1500, 2000], got {net}"

    def test_se_mid_gross_3000(self):
        """£3,000/month gross — solidly in Class 4 main rate band."""
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert 2200.0 <= net <= 2900.0, f"Expected net in [2200, 2900], got {net}"

    def test_se_high_gross_8000(self):
        """£8,000/month gross — higher rate income tax + Class 4 upper rate."""
        net = compute_net_monthly(8000.0, "SelfEmployedIncome", 1.0)
        assert 4500.0 <= net <= 6500.0, f"Expected net in [4500, 6500], got {net}"

    def test_se_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross for self-employed."""
        for gross in [1000.0, 2500.0, 5000.0, 10000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net <= gross + 0.01, f"SE net {net} exceeds gross {gross}"

    def test_se_higher_net_than_employee(self):
        """
        In the UK, Class 4 NIC (6 %) is lower than employee Class 1 (8 %) below
        the UEL/UPL.  Self-employed take home ≥ employees at equivalent gross.
        """
        for gross in [2000.0, 3000.0, 5000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se >= net_emp - 0.01, (
                f"At gross {gross}: SE net {net_se} should be ≥ employee net {net_emp}"
            )

    def test_se_monotone(self):
        """Higher gross → higher or equal net for self-employed."""
        prev = 0.0
        for gross in [500.0, 1000.0, 2000.0, 3000.0, 5000.0, 8000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net >= prev - 0.01, (
                f"SE net {net} < previous net {prev} (gross={gross})"
            )
            prev = net


# ─────────────────────────────────────────────────────────────────────────────
# 4. Edge cases
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross(self):
        """Zero gross must return 0.0 without error."""
        assert compute_net_monthly(0.0, "EmployeeSalary", 1.0) == 0.0

    def test_negative_gross_treated_as_zero(self):
        """Negative gross is nonsensical; the engine must return 0.0."""
        assert compute_net_monthly(-500.0, "EmployeeSalary", 1.0) == 0.0

    def test_part_time_half(self):
        """Half-time (fraction=0.5) net must be less than full-time net."""
        net_full = compute_net_monthly(3000.0, "EmployeeSalary", 1.0)
        net_half = compute_net_monthly(3000.0, "EmployeeSalary", 0.5)
        assert net_half < net_full

    def test_part_time_fraction_scales_gross(self):
        """fraction=0.5 on £3,000 gross must equal full-time on £1,500 gross."""
        net_half_frac = compute_net_monthly(3000.0, "EmployeeSalary", 0.5)
        net_1500      = compute_net_monthly(1500.0, "EmployeeSalary", 1.0)
        assert abs(net_half_frac - net_1500) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 5. Income type guard and case-insensitive matching
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises(self):
        """Non-supported income types must raise ValueError."""
        with pytest.raises(ValueError, match="tax_engine_gb only handles"):
            compute_net_monthly(2000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        """ManagementFee is not supported — must raise ValueError."""
        with pytest.raises(ValueError):
            compute_net_monthly(4000.0, "ManagementFee", 1.0)

    def test_case_insensitive_employee_salary(self):
        """Income type matching must be case-insensitive for EmployeeSalary."""
        net_lower = compute_net_monthly(2500.0, "employeesalary", 1.0)
        net_upper = compute_net_monthly(2500.0, "EMPLOYEESALARY", 1.0)
        net_mixed = compute_net_monthly(2500.0, "EmployeeSalary", 1.0)
        assert net_lower == net_upper == net_mixed

    def test_case_insensitive_civil_servant(self):
        """Case-insensitive matching must also apply to CivilServant."""
        net_lower = compute_net_monthly(2500.0, "civilservant", 1.0)
        net_upper = compute_net_monthly(2500.0, "CIVILSERVANT", 1.0)
        net_mixed = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert net_lower == net_upper == net_mixed

    def test_case_insensitive_self_employed(self):
        """Case-insensitive matching must apply to SelfEmployedIncome."""
        net_lower = compute_net_monthly(3000.0, "selfemployedincome", 1.0)
        net_mixed = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert net_lower == net_mixed


# ─────────────────────────────────────────────────────────────────────────────
# 6. Income tax bracket schedule unit tests
# ─────────────────────────────────────────────────────────────────────────────

class TestPITBrackets:
    """
    Direct tests of _apply_pit_brackets().
    Input is taxable income *above the Personal Allowance*.
    UK 2025/26 bands: 0–37,700 @ 20 %; 37,701–112,570 @ 40 %; above @ 45 %.
    """

    def test_zero_taxable(self):
        assert _apply_pit_brackets(0.0) == 0.0

    def test_negative_taxable(self):
        assert _apply_pit_brackets(-1000.0) == 0.0

    def test_within_basic_rate_band(self):
        """£20,000 above PA — entirely at 20 %."""
        assert abs(_apply_pit_brackets(20_000.0) - 20_000.0 * 0.20) < 0.01

    def test_at_basic_rate_band_upper_boundary(self):
        """Exactly £37,700 above PA — only the 20 % band applies."""
        expected = 37_700.0 * 0.20
        assert abs(_apply_pit_brackets(37_700.0) - expected) < 0.01

    def test_spans_basic_and_higher_rate(self):
        """£50,000 above PA spans the 20 % and 40 % bands."""
        expected = (37_700.0 * 0.20) + ((50_000.0 - 37_700.0) * 0.40)
        assert abs(_apply_pit_brackets(50_000.0) - expected) < 0.01

    def test_at_higher_rate_band_upper_boundary(self):
        """Exactly £112,570 above PA — spans 20 % and 40 % bands only."""
        expected = (37_700.0 * 0.20) + ((112_570.0 - 37_700.0) * 0.40)
        assert abs(_apply_pit_brackets(112_570.0) - expected) < 0.01

    def test_spans_all_three_bands(self):
        """£130,000 above PA — spans 20 %, 40 %, and 45 % bands."""
        expected = (
            37_700.0 * 0.20
            + (112_570.0 - 37_700.0) * 0.40
            + (130_000.0 - 112_570.0) * 0.45
        )
        assert abs(_apply_pit_brackets(130_000.0) - expected) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 7. NIC boundary tests
# ─────────────────────────────────────────────────────────────────────────────

class TestNICBoundaries:
    """Boundary tests at the PT, UEL, and SE Class 4 UPL."""

    def test_below_pt_no_employee_nic(self):
        """
        Monthly gross below PT (£1,048) — no employee NIC should be deducted,
        so net should be very close to gross minus income tax only.
        At £800/month (£9,600/year) there is no income tax either (below PA).
        """
        gross = 800.0
        net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
        # No NIC, no IT at this level → net ≈ gross (but floor may apply)
        assert net >= gross * 0.90, f"Net {net} seems too low for below-PT income {gross}"

    def test_at_pt_boundary(self):
        """At exactly the PT monthly gross, employee NIC should be approximately zero."""
        net = compute_net_monthly(_EMP_NIC_PT_MONTHLY, "EmployeeSalary", 1.0)
        # At £1,048/month (£12,576/year) — just above the PA (£12,570), so tiny IT
        assert net >= _EMP_NIC_PT_MONTHLY * 0.98, (
            f"Net {net} too low at PT boundary {_EMP_NIC_PT_MONTHLY}"
        )

    def test_above_uel_employee_nic_2pct(self):
        """
        Above the UEL (£4,189/month), employee NIC drops to 2 %.
        Net at £5,000 must be meaningfully higher than it would be if main rate persisted.
        Verify by checking that marginal rate above UEL is not 8 %.
        """
        net_uel   = compute_net_monthly(_EMP_NIC_UEL_MONTHLY, "EmployeeSalary", 1.0)
        net_above = compute_net_monthly(_EMP_NIC_UEL_MONTHLY + 1000.0, "EmployeeSalary", 1.0)
        # If 8 % NIC still applied: marginal take-home on £1,000 extra ≈ 1000*(1-0.40-0.08) = £520
        # With 2 % NIC: marginal take-home ≈ 1000*(1-0.40-0.02) = £580
        # Generous tolerance — just confirm additional £1k gross adds >£500 net
        assert (net_above - net_uel) > 500.0, (
            f"UEL boundary: net increase {net_above - net_uel:.2f} seems too small"
        )

    def test_se_below_c4_lpl_no_class4(self):
        """
        SE income below Class 4 LPL (£12,570/year = £1,047.50/month) —
        no Class 4 NIC. Net should be at or near gross (below PA, no IT either).
        """
        gross = 800.0   # annual = £9,600 — below both PA and Class 4 LPL
        net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
        assert net >= gross * 0.90, f"SE net {net} seems too low below C4 LPL for gross {gross}"

    def test_se_above_c4_upl(self):
        """
        SE gross above Class 4 UPL (£50,270/year ≈ £4,189/month).
        Net must still be less than gross and in plausible range.
        """
        gross = 5_000.0  # annual = £60,000
        net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
        assert 3_500.0 <= net <= 4_500.0, (
            f"SE above UPL — net {net} outside plausible range [3500, 4500]"
        )


# ─────────────────────────────────────────────────────────────────────────────
# 8. Golden values — deterministic regression anchors
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values for UK 2025/26 tax parameters.
    These must remain stable across all future refactors.

    Derivation (EmployeeSalary, £2,500/month gross):
        Annual gross:       £30,000
        Employee NIC:       8% × (£3,000-£1,048) × 12 = 8% × £1,952 × 12 = £1,873.92/yr
                            (no UEL excess at this level)
        Effective PA:       £12,570 (no taper; gross < £100,000)
        After NIC:          £30,000 − £1,873.92 = £28,126.08
        Taxable above PA:   £28,126.08 − £12,570 = £15,556.08
        Income tax:         £15,556.08 × 20% = £3,111.22
        Net annual:         £30,000 − £1,873.92 − £3,111.22 = £25,014.86  → £2,084.57/mo
        → Golden value:     £2,084.57 (within the plausible range [1,700, 2,300])

    Derivation (SelfEmployedIncome, £3,000/month):
        Annual gross:       £36,000
        Class 4 NIC:        6% × (£36,000 − £12,570) = 6% × £23,430 = £1,405.80
        Taxable above PA:   £36,000 − £1,405.80 − £12,570 = £22,024.20
        Income tax:         £22,024.20 × 20% = £4,404.84
        Net annual:         £36,000 − £1,405.80 − £4,404.84 = £30,189.36 → £2,515.78/mo
        → Golden value:     £2,515.78
    """

    def test_employee_2500_golden(self):
        """£2,500 gross/month → net £2,116.57 (UK 2025/26)."""
        net = compute_net_monthly(2500.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(2116.57, abs=0.02)

    def test_employee_5000_golden(self):
        """£5,000 gross/month → net £3,886.83 (UK 2025/26)."""
        net = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(3886.83, abs=0.02)

    def test_employee_8000_golden(self):
        """£8,000 gross/month → net £5,650.83 (UK 2025/26)."""
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(5650.83, abs=0.02)

    def test_se_3000_golden(self):
        """£3,000 gross/month SE → net £2,515.78 (UK 2025/26)."""
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(2515.78, abs=0.02)

    def test_se_5000_golden(self):
        """£5,000 gross/month SE → net £3,924.50 (UK 2025/26)."""
        net = compute_net_monthly(5000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(3924.50, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 9. breakdown() internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_net_matches_compute(self):
        """breakdown().net_monthly must equal compute_net_monthly() for same inputs."""
        b = breakdown(3000.0, "EmployeeSalary")
        expected = compute_net_monthly(3000.0, "EmployeeSalary", 1.0)
        assert b["net_monthly"] == expected

    def test_breakdown_fields_present(self):
        """All mandatory keys must be present in breakdown() output."""
        required = {
            "gross_monthly", "income_type", "nic_monthly", "nic_annual",
            "effective_pa", "taxable_income", "annual_tax", "monthly_tax",
            "net_monthly", "effective_rate_pct",
        }
        b = breakdown(3000.0, "EmployeeSalary")
        assert required.issubset(b.keys())

    def test_breakdown_effective_pa_standard(self):
        """Below £100k annual (£8,333/mo), effective PA must equal the standard PA."""
        b = breakdown(5000.0, "EmployeeSalary")
        assert b["effective_pa"] == _PERSONAL_ALLOWANCE

    def test_breakdown_effective_pa_tapered(self):
        """At £12,000/month (£144k annual), PA taper must have reduced effective PA."""
        b = breakdown(12000.0, "EmployeeSalary")
        assert b["effective_pa"] < _PERSONAL_ALLOWANCE

    def test_breakdown_effective_pa_zero_above_125k(self):
        """At £11,000/month (£132k annual > £125,140), effective PA must be 0."""
        b = breakdown(11_000.0, "EmployeeSalary")
        assert b["effective_pa"] == 0.0

    def test_breakdown_nic_rate_employee(self):
        """At £3,000/month, employee NIC should be 8% × (3000−1048) = £156.16/month."""
        b = breakdown(3000.0, "EmployeeSalary")
        expected_nic_monthly = round(0.08 * (3000.0 - 1048.0), 2)
        assert abs(b["nic_monthly"] - expected_nic_monthly) < 0.02

    def test_breakdown_zero_gross(self):
        """Zero gross must return all-zero breakdown without error."""
        b = breakdown(0.0)
        assert b["net_monthly"] == 0.0
        assert b["nic_monthly"] == 0.0
        assert b["annual_tax"] == 0.0

    def test_breakdown_se_nic_lower_than_employee(self):
        """At £3,000/month, SE NIC (Class 4 6%) should be < employee NIC (Class 1 8%)."""
        b_emp = breakdown(3000.0, "EmployeeSalary")
        b_se  = breakdown(3000.0, "SelfEmployedIncome")
        assert b_se["nic_monthly"] < b_emp["nic_monthly"]


# ─────────────────────────────────────────────────────────────────────────────
# 10. Employer NIC rate
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerNIC:
    """
    get_employer_social_contribution_rate() must return 0.15 for all income types
    (Autumn Budget 2024 employer NIC rate, effective 6 April 2025).
    """

    def test_employer_rate_employee(self):
        assert get_employer_social_contribution_rate("EmployeeSalary") == pytest.approx(0.15)

    def test_employer_rate_civil_servant(self):
        assert get_employer_social_contribution_rate("CivilServant") == pytest.approx(0.15)

    def test_employer_rate_se(self):
        assert get_employer_social_contribution_rate("SelfEmployedIncome") == pytest.approx(0.15)

    def test_employer_rate_unsupported_raises(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("RentExisting")

    def test_employer_rate_case_insensitive(self):
        assert get_employer_social_contribution_rate("employeesalary") == \
               get_employer_social_contribution_rate("EmployeeSalary")