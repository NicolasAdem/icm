"""
test_tax_engine_pl.py
Unit tests for the Polish Tax Engine (income year 2025).

Run with:
    python -m pytest icm/tests/tax/test_tax_engine_pl.py -v

Coverage:
    TestSpecSuccessCriteria  — plausible-range checks per income type (low/mid/high)
    TestEdgeCases            — zero, negative, floor, net ≤ gross, monotone
    TestTypeGuard            — unsupported types raise; case-insensitive matching
    TestPITScale             — _apply_pit_scale() at every bracket boundary
    TestEmployerRate         — get_employer_social_contribution_rate() contract
    TestSocialCeiling        — boundary behaviour at the 30× ZUS cap
    TestSelfEmployedStructure— Poland-specific fixed-ZUS structural properties
    TestBreakdown            — breakdown() internal consistency
    TestGoldenValues         — deterministic regression anchors (all three types)

All amounts are EUR-monthly, fraction=1.0 unless noted.  Net figures depend on
the module's PLN/EUR constant (_PLN_PER_EUR); golden values are pinned to it and
must be regenerated if that rate is revised.
"""

import pytest
from icm.backend.engines.tax.tax_engine_pl import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _apply_pit_scale,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. Success criteria — one low / mid / high test per income type
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """Net must land in a plausible band for Polish 2025 parameters."""

    # EmployeeSalary
    def test_employee_low_1000(self):
        net = compute_net_monthly(1000.0, "EmployeeSalary")
        assert 650.0 <= net <= 850.0, f"Employee EUR 1,000 -> net {net} outside [650, 850]"

    def test_employee_mid_3500(self):
        net = compute_net_monthly(3500.0, "EmployeeSalary")
        assert 2000.0 <= net <= 2700.0, f"Employee EUR 3,500 -> net {net} outside [2000, 2700]"

    def test_employee_high_8000(self):
        net = compute_net_monthly(8000.0, "EmployeeSalary")
        assert 4200.0 <= net <= 5400.0, f"Employee EUR 8,000 -> net {net} outside [4200, 5400]"

    # CivilServant (identical regime to EmployeeSalary in Poland)
    def test_civil_servant_low_1000(self):
        net = compute_net_monthly(1000.0, "CivilServant")
        assert 650.0 <= net <= 850.0, f"CivilServant EUR 1,000 -> net {net} outside [650, 850]"

    def test_civil_servant_mid_3500(self):
        net = compute_net_monthly(3500.0, "CivilServant")
        assert 2000.0 <= net <= 2700.0, f"CivilServant EUR 3,500 -> net {net} outside [2000, 2700]"

    def test_civil_servant_high_8000(self):
        net = compute_net_monthly(8000.0, "CivilServant")
        assert 4200.0 <= net <= 5400.0, f"CivilServant EUR 8,000 -> net {net} outside [4200, 5400]"

    # SelfEmployedIncome (scale basis, fixed "duży ZUS")
    def test_self_employed_low_1500(self):
        net = compute_net_monthly(1500.0, "SelfEmployedIncome")
        assert 700.0 <= net <= 1100.0, f"SelfEmployed EUR 1,500 -> net {net} outside [700, 1100]"

    def test_self_employed_mid_3500(self):
        net = compute_net_monthly(3500.0, "SelfEmployedIncome")
        assert 2000.0 <= net <= 2800.0, f"SelfEmployed EUR 3,500 -> net {net} outside [2000, 2800]"

    def test_self_employed_high_8000(self):
        net = compute_net_monthly(8000.0, "SelfEmployedIncome")
        assert 4400.0 <= net <= 5600.0, f"SelfEmployed EUR 8,000 -> net {net} outside [4400, 5600]"


# ─────────────────────────────────────────────────────────────────────────────
# 2. Edge cases and boundary conditions
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross(self):
        assert compute_net_monthly(0.0, "EmployeeSalary") == 0.0

    def test_negative_gross_treated_as_zero(self):
        assert compute_net_monthly(-100.0, "EmployeeSalary") == 0.0

    def test_zero_gross_self_employed(self):
        assert compute_net_monthly(0.0, "SelfEmployedIncome") == 0.0

    def test_floor_clamp_tiny_income(self):
        """Very low gross must never fall below 35% of gross (esp. self-employed)."""
        for ty in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            gross = 100.0
            net = compute_net_monthly(gross, ty)
            assert net >= gross * 0.35 - 0.01, f"{ty} floor breached: {net}"

    def test_net_never_exceeds_gross(self):
        for ty in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            for gross in [200.0, 1500.0, 3000.0, 7500.0, 15000.0, 30000.0]:
                net = compute_net_monthly(gross, ty)
                assert net <= gross + 0.01, f"{ty}: net {net} exceeds gross {gross}"

    def test_monotonically_non_decreasing_net(self):
        for ty in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            prev = -1.0
            for gross in [200.0, 800.0, 1500.0, 2150.0, 3500.0, 5000.0,
                          5066.0, 8000.0, 12000.0, 25000.0]:
                net = compute_net_monthly(gross, ty)
                assert net >= prev - 0.01, f"{ty}: net {net} < prev {prev} (gross={gross})"
                prev = net

    def test_fraction_scales_gross(self):
        """fraction=0.5 at gross G equals fraction=1.0 at gross G/2."""
        assert compute_net_monthly(4000.0, "EmployeeSalary", 0.5) == \
               compute_net_monthly(2000.0, "EmployeeSalary", 1.0)

    def test_fraction_zero_returns_zero(self):
        assert compute_net_monthly(3000.0, "EmployeeSalary", 0.0) == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 3. Unsupported income-type guard & case-insensitivity
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError, match="tax_engine_pl only handles"):
            compute_net_monthly(2000.0, "RentalIncome")

    def test_management_fee_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(4000.0, "ManagementFee")

    def test_employer_rate_unsupported_raises(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("RentalIncome")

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


# ─────────────────────────────────────────────────────────────────────────────
# 4. PIT scale schedule — _apply_pit_scale()
# ─────────────────────────────────────────────────────────────────────────────

class TestPITScale:
    """
    Polish 2025 scale: 12% to PLN 120,000, 32% above, with the tax-free amount
    realised via the PLN 3,600/year tax-reducing amount (kwota zmniejszająca).
    """

    def test_zero_taxable(self):
        assert _apply_pit_scale(0.0) == 0.0

    def test_below_tax_free_amount_yields_zero(self):
        """Base of PLN 20,000: 12% = 2,400 < 3,600 reducer -> tax floored at 0."""
        assert _apply_pit_scale(20_000.0) == 0.0

    def test_at_tax_free_boundary(self):
        """PLN 30,000 base: 12% = 3,600 exactly equals the reducer -> ~0 tax."""
        assert abs(_apply_pit_scale(30_000.0)) < 0.01

    def test_within_first_bracket(self):
        """PLN 50,000: 12% - 3,600 reducer."""
        expected = 50_000.0 * 0.12 - 3_600.0
        assert abs(_apply_pit_scale(50_000.0) - expected) < 0.01

    def test_at_first_bracket_threshold(self):
        """PLN 120,000: 14,400 - 3,600 = 10,800."""
        assert abs(_apply_pit_scale(120_000.0) - 10_800.0) < 0.01

    def test_spans_both_brackets(self):
        """PLN 200,000: 12% on first 120k + 32% on next 80k - 3,600 reducer."""
        expected = 120_000.0 * 0.12 + 80_000.0 * 0.32 - 3_600.0
        assert abs(_apply_pit_scale(200_000.0) - expected) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 5. Employer social-contribution rate — mandated contract function
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRate:

    def test_employee_rate_is_2048(self):
        """9.76 + 6.50 + 1.67 + 2.45 + 0.10 = 20.48%."""
        assert get_employer_social_contribution_rate("EmployeeSalary") == pytest.approx(0.2048, abs=1e-6)

    def test_civil_servant_same_as_employee(self):
        assert get_employer_social_contribution_rate("CivilServant") == \
               get_employer_social_contribution_rate("EmployeeSalary")

    def test_self_employed_rate_is_zero(self):
        """A sole trader has no employer; own ZUS is inside compute_net_monthly."""
        assert get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0

    def test_case_insensitive(self):
        assert get_employer_social_contribution_rate("employeesalary") == \
               get_employer_social_contribution_rate("EmployeeSalary")


# ─────────────────────────────────────────────────────────────────────────────
# 6. 30× ZUS social-contribution ceiling — boundary test
# ─────────────────────────────────────────────────────────────────────────────

class TestSocialCeiling:
    """
    Pension + disability are capped at the 30× annual base (PLN 260,190 in 2025).
    Above the cap, less social is withheld, so the marginal take-home RATE rises:
    the net increment for a gross step just above the cap must exceed the net
    increment for an equal step just below it.
    """

    # PLN 260,190 / 12 months / 4.28 PLN-per-EUR  ≈ EUR 5,066 monthly gross.
    CAP_EUR = 260_190.0 / 12 / 4.28

    def test_marginal_net_rate_rises_above_cap(self):
        step = 200.0
        below_lo = compute_net_monthly(self.CAP_EUR - step, "EmployeeSalary")
        below_hi = compute_net_monthly(self.CAP_EUR, "EmployeeSalary")
        above_hi = compute_net_monthly(self.CAP_EUR + step, "EmployeeSalary")
        marginal_below = below_hi - below_lo
        marginal_above = above_hi - below_hi
        assert marginal_above > marginal_below, (
            f"Expected higher marginal net above the 30x cap; "
            f"below={marginal_below:.2f} above={marginal_above:.2f}"
        )

    def test_net_still_monotone_across_cap(self):
        prev = -1.0
        for g in [self.CAP_EUR - 300, self.CAP_EUR - 100, self.CAP_EUR,
                  self.CAP_EUR + 100, self.CAP_EUR + 300]:
            net = compute_net_monthly(g, "EmployeeSalary")
            assert net >= prev - 0.01
            prev = net


# ─────────────────────────────────────────────────────────────────────────────
# 7. Self-employed structural properties (Poland-specific)
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedStructure:
    """
    Polish self-employed pay a FIXED monthly ZUS ("duży ZUS"), not a percentage.
    Consequence (and the key difference from the Belgian engine): the fixed cost
    dominates at low income but not at high income.  So self-employed net is
    BELOW employee net when gross is low, and ABOVE it when gross is high.
    """

    def test_self_employed_below_employee_at_low_income(self):
        for gross in [1000.0, 1500.0]:
            se = compute_net_monthly(gross, "SelfEmployedIncome")
            emp = compute_net_monthly(gross, "EmployeeSalary")
            assert se < emp, f"At gross {gross}: SE {se} should be < employee {emp}"

    def test_self_employed_above_employee_at_high_income(self):
        for gross in [6000.0, 8000.0]:
            se = compute_net_monthly(gross, "SelfEmployedIncome")
            emp = compute_net_monthly(gross, "EmployeeSalary")
            assert se > emp, f"At gross {gross}: SE {se} should be > employee {emp}"

    def test_self_employed_net_never_exceeds_gross(self):
        for gross in [1500.0, 3000.0, 5000.0, 8000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome")
            assert net <= gross + 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 8. breakdown() internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_net_matches_compute(self):
        for ty in ("EmployeeSalary", "CivilServant", "SelfEmployedIncome"):
            b = breakdown(3500.0, ty)
            assert b["net_monthly_eur"] == compute_net_monthly(3500.0, ty)

    def test_breakdown_fields_present(self):
        required = {
            "gross_monthly_eur", "gross_monthly_pln", "income_type", "pln_per_eur",
            "social_monthly_pln", "health_monthly_pln", "pit_monthly_pln",
            "net_monthly_pln", "net_monthly_eur", "effective_rate_pct", "employer_rate",
        }
        assert required.issubset(breakdown(3500.0).keys())

    def test_breakdown_zero_gross(self):
        b = breakdown(0.0, "EmployeeSalary")
        assert b["net_monthly_eur"] == 0.0

    def test_breakdown_self_employed_fixed_social(self):
        """Self-employed social is the fixed monthly duży ZUS amount in PLN."""
        b = breakdown(3500.0, "SelfEmployedIncome")
        assert b["social_monthly_pln"] == pytest.approx(1773.96, abs=0.01)

    def test_breakdown_employer_rate_field(self):
        assert breakdown(3500.0, "EmployeeSalary")["employer_rate"] == pytest.approx(0.2048, abs=1e-6)


# ─────────────────────────────────────────────────────────────────────────────
# 9. Golden values — deterministic regression anchors
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form anchors for the 2025 Polish parameters at _PLN_PER_EUR = 4.28.
    These must remain stable across refactors; regenerate only if a constant
    (rate, threshold, or the FX rate) is deliberately revised.
    """

    def test_employee_2150_golden(self):
        assert compute_net_monthly(2150.0, "EmployeeSalary") == pytest.approx(1542.74, abs=0.02)

    def test_employee_5000_golden(self):
        assert compute_net_monthly(5000.0, "EmployeeSalary") == pytest.approx(3101.63, abs=0.02)

    def test_civil_servant_2500_golden(self):
        assert compute_net_monthly(2500.0, "CivilServant") == pytest.approx(1781.33, abs=0.02)

    def test_self_employed_3000_golden(self):
        assert compute_net_monthly(3000.0, "SelfEmployedIncome") == pytest.approx(2062.84, abs=0.02)

    def test_self_employed_6000_golden(self):
        assert compute_net_monthly(6000.0, "SelfEmployedIncome") == pytest.approx(3832.84, abs=0.02)