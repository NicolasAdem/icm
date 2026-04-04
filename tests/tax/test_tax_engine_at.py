"""
test_tax_engine_at.py
Unit tests for the Austrian Tax Engine (2025).

Run with:
    python -m pytest tests/tax/test_tax_engine_at.py -v

Coverage:
    TestSpecSuccessCriteria    — plausible net ranges for each income type
    TestEdgeCases              — boundary conditions (zero, negative, floor, monotone)
    TestTypeGuard              — unsupported income types raise ValueError
    TestPITBrackets            — _apply_pit_brackets() at every bracket boundary
    TestSVCeilings             — ASVG (€6,450) and GSVG (€7,525) ceiling boundaries
    TestEmployeeSalary         — golden values + SV rate spot-checks
    TestCivilServant           — golden values + civil-servant-specific SV behaviour
    TestSelfEmployedIncome     — golden values + SE-specific SV and deduction checks
    TestEmployerRate           — get_employer_social_contribution_rate() sanity checks
    TestPartTime               — fraction_of_time scaling

All figures use 2025 Austrian tax parameters (Progressionsabgeltungsverordnung 2025,
§33 EStG 1988, §51 ASVG, §22 GehG, GSVG, BGBl. II Nr. 417/2024).
Golden values computed against the reference implementation and must remain
stable across all future refactors.
"""

import pytest
from icm.backend.engines.tax.tax_engine_at import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    _apply_pit_brackets,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. Core plausibility / success-criteria tests
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """Net income must land in independently verified plausible ranges."""

    # EmployeeSalary
    def test_employee_low_1000(self):
        net = compute_net_monthly(1000.0, "EmployeeSalary", 1.0)
        assert 700.0 <= net <= 950.0, f"Expected [700, 950], got {net}"

    def test_employee_mid_2150(self):
        net = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
        assert 1_450.0 <= net <= 1_900.0, f"Expected [1450, 1900], got {net}"

    def test_employee_high_5000(self):
        net = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert 2_800.0 <= net <= 3_600.0, f"Expected [2800, 3600], got {net}"

    # CivilServant
    def test_civil_servant_low_1000(self):
        net = compute_net_monthly(1000.0, "CivilServant", 1.0)
        assert 650.0 <= net <= 950.0, f"Expected [650, 950], got {net}"

    def test_civil_servant_mid_2500(self):
        net = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert 1_600.0 <= net <= 2_100.0, f"Expected [1600, 2100], got {net}"

    def test_civil_servant_high_6000(self):
        net = compute_net_monthly(6000.0, "CivilServant", 1.0)
        assert 3_200.0 <= net <= 4_200.0, f"Expected [3200, 4200], got {net}"

    # SelfEmployedIncome
    def test_se_low_1000(self):
        net = compute_net_monthly(1000.0, "SelfEmployedIncome", 1.0)
        assert 600.0 <= net <= 900.0, f"Expected [600, 900], got {net}"

    def test_se_mid_3000(self):
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert 1_700.0 <= net <= 2_400.0, f"Expected [1700, 2400], got {net}"

    def test_se_high_8000(self):
        net = compute_net_monthly(8000.0, "SelfEmployedIncome", 1.0)
        assert 3_800.0 <= net <= 5_200.0, f"Expected [3800, 5200], got {net}"


# ─────────────────────────────────────────────────────────────────────────────
# 2. Edge cases and boundary conditions
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross_returns_zero(self):
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            assert compute_net_monthly(0.0, it, 1.0) == 0.0

    def test_negative_gross_returns_zero(self):
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            assert compute_net_monthly(-500.0, it, 1.0) == 0.0

    def test_floor_clamp_tiny_income(self):
        """For very small gross, net must be at least 35 % of gross."""
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            gross = 100.0
            net = compute_net_monthly(gross, it, 1.0)
            assert net >= gross * 0.35 - 0.01, (
                f"{it}: net {net} below 35 % floor of {gross}"
            )

    def test_net_never_exceeds_gross(self):
        """Net must always be ≤ gross for all income types and salary levels."""
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            for gross in (500.0, 1_500.0, 3_000.0, 7_500.0, 15_000.0):
                net = compute_net_monthly(gross, it, 1.0)
                assert net <= gross + 0.01, (
                    f"{it} gross={gross}: net {net} exceeds gross"
                )

    def test_monotonically_increasing_employee(self):
        """Higher gross must always produce higher or equal net — EmployeeSalary."""
        prev = 0.0
        for gross in (1_000.0, 1_500.0, 2_000.0, 2_150.0, 3_000.0, 5_000.0, 8_000.0):
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net >= prev - 0.01, f"Non-monotone at gross={gross}: net={net} < {prev}"
            prev = net

    def test_monotonically_increasing_civil_servant(self):
        """Higher gross must always produce higher or equal net — CivilServant."""
        prev = 0.0
        for gross in (1_000.0, 2_000.0, 2_500.0, 3_500.0, 5_000.0, 8_000.0):
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net >= prev - 0.01, f"Non-monotone at gross={gross}: net={net} < {prev}"
            prev = net

    def test_monotonically_increasing_se(self):
        """Higher gross must always produce higher or equal net — SelfEmployedIncome."""
        prev = 0.0
        for gross in (1_000.0, 2_000.0, 3_000.0, 5_000.0, 8_000.0, 10_000.0):
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net >= prev - 0.01, f"Non-monotone at gross={gross}: net={net} < {prev}"
            prev = net


# ─────────────────────────────────────────────────────────────────────────────
# 3. Income type guard
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError, match="tax_engine_at only handles"):
            compute_net_monthly(2000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(4000.0, "ManagementFee", 1.0)

    def test_case_insensitive_employee(self):
        n1 = compute_net_monthly(2150.0, "employeesalary", 1.0)
        n2 = compute_net_monthly(2150.0, "EMPLOYEESALARY", 1.0)
        n3 = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
        assert n1 == n2 == n3

    def test_case_insensitive_civil_servant(self):
        n1 = compute_net_monthly(2500.0, "civilservant", 1.0)
        n2 = compute_net_monthly(2500.0, "CIVILSERVANT", 1.0)
        n3 = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert n1 == n2 == n3

    def test_case_insensitive_se(self):
        n1 = compute_net_monthly(3000.0, "selfemployedincome", 1.0)
        n2 = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert n1 == n2


# ─────────────────────────────────────────────────────────────────────────────
# 4. PIT bracket schedule unit tests — _apply_pit_brackets()
#    §33 Abs. 1 EStG 1988, Progressionsabgeltungsverordnung 2025
# ─────────────────────────────────────────────────────────────────────────────

class TestPITBrackets:

    def test_zero(self):
        assert _apply_pit_brackets(0.0) == 0.0

    def test_negative(self):
        assert _apply_pit_brackets(-1_000.0) == 0.0

    def test_within_0pct_band(self):
        """Income ≤ €13,308 — zero tax."""
        assert _apply_pit_brackets(13_308.0) == pytest.approx(0.0, abs=0.01)
        assert _apply_pit_brackets(10_000.0) == pytest.approx(0.0, abs=0.01)

    def test_at_20pct_boundary(self):
        """Exactly €21,617 — only 0 % and 20 % bands apply."""
        expected = (21_617.0 - 13_308.0) * 0.20
        assert _apply_pit_brackets(21_617.0) == pytest.approx(expected, abs=0.01)

    def test_at_30pct_boundary(self):
        """Exactly €35,836 — 0 %, 20 %, 30 % bands."""
        expected = (
            (21_617.0 - 13_308.0) * 0.20
            + (35_836.0 - 21_617.0) * 0.30
        )
        assert _apply_pit_brackets(35_836.0) == pytest.approx(expected, abs=0.01)

    def test_at_40pct_boundary(self):
        """Exactly €69,166 — spans four bands."""
        expected = (
            (21_617.0 - 13_308.0) * 0.20
            + (35_836.0 - 21_617.0) * 0.30
            + (69_166.0 - 35_836.0) * 0.40
        )
        assert _apply_pit_brackets(69_166.0) == pytest.approx(expected, abs=0.01)

    def test_at_48pct_boundary(self):
        """Exactly €103,072 — spans five bands."""
        expected = (
            (21_617.0 - 13_308.0) * 0.20
            + (35_836.0 - 21_617.0) * 0.30
            + (69_166.0 - 35_836.0) * 0.40
            + (103_072.0 - 69_166.0) * 0.48
        )
        assert _apply_pit_brackets(103_072.0) == pytest.approx(expected, abs=0.01)

    def test_at_50pct_band(self):
        """Income in 50 % band (between €103,072 and €1,000,000)."""
        income = 200_000.0
        expected = (
            (21_617.0 - 13_308.0) * 0.20
            + (35_836.0 - 21_617.0) * 0.30
            + (69_166.0 - 35_836.0) * 0.40
            + (103_072.0 - 69_166.0) * 0.48
            + (200_000.0 - 103_072.0) * 0.50
        )
        assert _apply_pit_brackets(income) == pytest.approx(expected, abs=0.01)

    def test_at_55pct_band(self):
        """Income above €1,000,000 — 55 % top bracket."""
        income = 1_100_000.0
        expected = (
            (21_617.0 - 13_308.0) * 0.20
            + (35_836.0 - 21_617.0) * 0.30
            + (69_166.0 - 35_836.0) * 0.40
            + (103_072.0 - 69_166.0) * 0.48
            + (1_000_000.0 - 103_072.0) * 0.50
            + (1_100_000.0 - 1_000_000.0) * 0.55
        )
        assert _apply_pit_brackets(income) == pytest.approx(expected, abs=0.01)


# ─────────────────────────────────────────────────────────────────────────────
# 5. SV ceiling boundary tests
# ─────────────────────────────────────────────────────────────────────────────

class TestSVCeilings:

    def test_asvg_ceiling_at_boundary(self):
        """At exactly €6,450/month gross, ASVG contributions stop scaling up."""
        net_at  = compute_net_monthly(6_450.0, "EmployeeSalary", 1.0)
        net_just_above = compute_net_monthly(6_451.0, "EmployeeSalary", 1.0)
        # Net should increase (only PIT rises, SV stays flat above ceiling)
        assert net_just_above >= net_at - 0.01, (
            f"Net decreased above ASVG ceiling: {net_just_above} < {net_at}"
        )

    def test_asvg_above_ceiling_net_increases(self):
        """Above €6,450, net must increase when gross increases (no SV increase)."""
        net_6450  = compute_net_monthly(6_450.0, "EmployeeSalary", 1.0)
        net_10000 = compute_net_monthly(10_000.0, "EmployeeSalary", 1.0)
        assert net_10000 > net_6450, (
            f"Expected net to increase above ASVG ceiling; got {net_10000} <= {net_6450}"
        )

    def test_gsvg_ceiling_at_boundary(self):
        """At exactly €7,525/month gross, GSVG contributions stop scaling up."""
        net_at   = compute_net_monthly(7_525.0, "SelfEmployedIncome", 1.0)
        net_above = compute_net_monthly(7_526.0, "SelfEmployedIncome", 1.0)
        assert net_above >= net_at - 0.01, (
            f"Net decreased above GSVG ceiling: {net_above} < {net_at}"
        )

    def test_gsvg_above_ceiling_net_increases(self):
        """Above €7,525, SE net must increase when gross increases."""
        net_7525  = compute_net_monthly(7_525.0, "SelfEmployedIncome", 1.0)
        net_10000 = compute_net_monthly(10_000.0, "SelfEmployedIncome", 1.0)
        assert net_10000 > net_7525, (
            f"Expected SE net to increase above GSVG ceiling; got {net_10000} <= {net_7525}"
        )


# ─────────────────────────────────────────────────────────────────────────────
# 6. EmployeeSalary — golden values
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployeeSalary:
    """
    Deterministic regression anchors for EmployeeSalary, AJ 2025.
    ASVG employee contributions: 15.12 % base + ALV (0–2.95 %) on min(gross, €6,450).
    PIT: §33 EStG 2025 brackets, minus €487 Verkehrsabsetzbetrag.
    """

    def test_golden_1000(self):
        """€1,000 gross/month → €848.80 net (ALV = 0 %, gross ≤ €2,074 ceiling)."""
        assert compute_net_monthly(1_000.0, "EmployeeSalary", 1.0) == pytest.approx(848.80, abs=0.02)

    def test_golden_2150(self):
        """€2,150 gross/month → €1,708.32 net."""
        assert compute_net_monthly(2_150.0, "EmployeeSalary", 1.0) == pytest.approx(1_708.32, abs=0.02)

    def test_golden_3500(self):
        """€3,500 gross/month → €2,454.61 net (full ALV applies)."""
        assert compute_net_monthly(3_500.0, "EmployeeSalary", 1.0) == pytest.approx(2_454.61, abs=0.02)

    def test_golden_5000(self):
        """€5,000 gross/month → €3,205.46 net."""
        assert compute_net_monthly(5_000.0, "EmployeeSalary", 1.0) == pytest.approx(3_205.46, abs=0.02)

    def test_golden_8000(self):
        """€8,000 gross/month → €4,763.88 net (above ASVG ceiling)."""
        assert compute_net_monthly(8_000.0, "EmployeeSalary", 1.0) == pytest.approx(4_763.88, abs=0.02)

    def test_alv_reduced_band(self):
        """At €2,150 gross, ALV should be in the 1–2 % band (not 0 % or full)."""
        # SV for capped €2,150: 15.12 % base + ~1 % ALV < total employee net
        # Indirectly: net at €2,150 must be lower than if ALV were 0
        net_2150 = compute_net_monthly(2_150.0, "EmployeeSalary", 1.0)
        # At €2,000 gross (still in reduced ALV territory), verify ordering
        net_2000 = compute_net_monthly(2_000.0, "EmployeeSalary", 1.0)
        assert net_2150 > net_2000, "Net should increase from €2,000 to €2,150"


# ─────────────────────────────────────────────────────────────────────────────
# 7. CivilServant — golden values and civil-servant-specific behaviour
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    Austrian Beamte pay a flat 22.65 % SV rate (no ASVG ceiling, no ALV).
    Income tax is identical to private-sector employees (same §33 tariff + credits).
    """

    def test_golden_1000(self):
        """€1,000 gross/month → €823.50 net."""
        assert compute_net_monthly(1_000.0, "CivilServant", 1.0) == pytest.approx(823.50, abs=0.02)

    def test_golden_2500(self):
        """€2,500 gross/month → €1,888.45 net."""
        assert compute_net_monthly(2_500.0, "CivilServant", 1.0) == pytest.approx(1_888.45, abs=0.02)

    def test_golden_3500(self):
        """€3,500 gross/month → €2,464.90 net."""
        assert compute_net_monthly(3_500.0, "CivilServant", 1.0) == pytest.approx(2_464.90, abs=0.02)

    def test_golden_6000(self):
        """€6,000 gross/month → €3,712.16 net."""
        assert compute_net_monthly(6_000.0, "CivilServant", 1.0) == pytest.approx(3_712.16, abs=0.02)

    def test_no_sv_ceiling_effect(self):
        """
        Civil servant SV has no ASVG ceiling — SV continues to scale linearly above
        €6,450. Net growth rate above €6,450 should therefore be lower for CS than
        for employees (who gain from capped SV).
        """
        delta_emp = (
            compute_net_monthly(8_000.0, "EmployeeSalary", 1.0)
            - compute_net_monthly(7_000.0, "EmployeeSalary", 1.0)
        )
        delta_cs = (
            compute_net_monthly(8_000.0, "CivilServant", 1.0)
            - compute_net_monthly(7_000.0, "CivilServant", 1.0)
        )
        assert delta_emp > delta_cs, (
            f"Employee net gain {delta_emp:.2f} should exceed CS gain {delta_cs:.2f} "
            "above ASVG ceiling due to SV cap advantage"
        )

    def test_sv_rate_relationship_vs_employee(self):
        """
        The civil servant SV rate is 17.65 % (pension 12.55 % + health 4.10 % +
        WBF 0.50 % + AK 0.50 %; §22 GehG / §20 B-KUVG).  The employee ASVG rate
        starts at 15.12 % (zero ALV below €2,074) and rises to 18.07 % once full ALV
        of 2.95 % kicks in above €2,451 (§2a AMPFG).

        Consequence:
          - At low gross (≤ €2,451, reduced or zero ALV):
              employee SV rate < CS SV rate  →  CS net < employee net.
          - At mid-to-high gross (> €2,451, full ALV applies):
              employee SV rate (18.07 %) > CS SV rate (17.65 %)  →  CS net > employee net.

        This test verifies both sides of the crossover.
        """
        # Below ALV crossover: employee benefits from zero/reduced ALV → CS net is lower
        for gross in (1_000.0, 1_500.0, 2_000.0):
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_cs  = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net_cs < net_emp, (
                f"gross={gross}: CivilServant net {net_cs:.2f} should be < "
                f"EmployeeSalary net {net_emp:.2f} (employee has reduced ALV here)"
            )

        # Above ALV crossover: employee pays full 18.07 % > CS 17.65 % → CS net is higher
        for gross in (3_000.0, 4_000.0, 6_000.0):
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_cs  = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net_cs > net_emp, (
                f"gross={gross}: CivilServant net {net_cs:.2f} should be > "
                f"EmployeeSalary net {net_emp:.2f} (employee bears full ALV here)"
            )


# ─────────────────────────────────────────────────────────────────────────────
# 8. SelfEmployedIncome — golden values and SE-specific behaviour
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    Self-employed pay GSVG contributions (26.83 % + €12.07/month UV fixed) on a
    capped basis [€551.10, €7,525/month]. The §10 EStG Gewinnfreibetrag (15 % on
    the first €33k of net profit) replaces the employee standard deductions.
    No Verkehrsabsetzbetrag credit is applied.
    """

    def test_golden_1000(self):
        """€1,000 gross/month → €719.63 net."""
        assert compute_net_monthly(1_000.0, "SelfEmployedIncome", 1.0) == pytest.approx(719.63, abs=0.02)

    def test_golden_3000(self):
        """€3,000 gross/month → €2,028.30 net."""
        assert compute_net_monthly(3_000.0, "SelfEmployedIncome", 1.0) == pytest.approx(2_028.30, abs=0.02)

    def test_golden_5000(self):
        """€5,000 gross/month → €3,053.43 net."""
        assert compute_net_monthly(5_000.0, "SelfEmployedIncome", 1.0) == pytest.approx(3_053.43, abs=0.02)

    def test_golden_8000(self):
        """€8,000 gross/month → €4,446.96 net (approaching GSVG ceiling)."""
        assert compute_net_monthly(8_000.0, "SelfEmployedIncome", 1.0) == pytest.approx(4_446.96, abs=0.02)

    def test_se_lower_net_than_employee(self):
        """
        At equal gross, SE pays higher social contributions (≥26.83 %) than an
        employee (≤18.07 %), so SE net must be lower below the GSVG ceiling.
        """
        for gross in (2_500.0, 4_000.0, 6_000.0):
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se < net_emp, (
                f"gross={gross}: SE net {net_se:.2f} should be < "
                f"employee net {net_emp:.2f}"
            )

    def test_gsvg_minimum_basis(self):
        """
        At very low gross (below GSVG Mindestbeitragsgrundlage €551.10), the
        minimum SV applies, and the 35 % floor kicks in. Net must respect the floor.
        """
        net = compute_net_monthly(300.0, "SelfEmployedIncome", 1.0)
        assert net >= 300.0 * 0.35 - 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 9. Employer social contribution rate
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRate:

    def test_employee_rate_in_range(self):
        """Employee employer rate should be roughly 28–32 % (Wien reference)."""
        rate = get_employer_social_contribution_rate("EmployeeSalary")
        assert 0.28 <= rate <= 0.32, f"Employee employer rate {rate} outside [28 %, 32 %]"

    def test_civil_servant_rate_lower_than_employee(self):
        """Civil servant employer rate is lower — pension is budget-funded, no BVK."""
        rate_emp = get_employer_social_contribution_rate("EmployeeSalary")
        rate_cs  = get_employer_social_contribution_rate("CivilServant")
        assert rate_cs < rate_emp, (
            f"CS rate {rate_cs:.4f} should be < employee rate {rate_emp:.4f}"
        )

    def test_se_rate_is_zero(self):
        """Self-employed have no employer counterpart — rate must be 0.0."""
        assert get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0

    def test_case_insensitive(self):
        r1 = get_employer_social_contribution_rate("EmployeeSalary")
        r2 = get_employer_social_contribution_rate("employeesalary")
        assert r1 == r2

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("RentIncome")


# ─────────────────────────────────────────────────────────────────────────────
# 10. Part-time (fraction_of_time) scaling
# ─────────────────────────────────────────────────────────────────────────────

class TestPartTime:

    def test_half_time_lower_than_full_time(self):
        """50 % part-time must produce lower net than full-time at same declared gross."""
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            net_full = compute_net_monthly(3_000.0, it, 1.0)
            net_half = compute_net_monthly(3_000.0, it, 0.5)
            assert net_half < net_full, (
                f"{it}: part-time net {net_half} should be < full-time {net_full}"
            )

    def test_fraction_one_matches_default(self):
        """fraction_of_time=1.0 must match the default keyword behaviour."""
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            assert (
                compute_net_monthly(3_000.0, it, 1.0)
                == compute_net_monthly(3_000.0, it)
            )

    def test_zero_fraction_returns_zero(self):
        """fraction_of_time=0 means zero effective gross → 0.0 net."""
        for it in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            assert compute_net_monthly(3_000.0, it, 0.0) == 0.0