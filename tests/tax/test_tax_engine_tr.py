"""
test_tax_engine_tr.py
Unit tests for the Turkish Tax Engine (tax year 2025).

Run with:
    python -m pytest tests/tax/test_tax_engine_tr.py -v

Coverage:
    TestPublicAPI            — interface contract (return types, defaults, errors)
    TestEmployeeSalary       — 4/a private-sector employees (low/mid/high gross)
    TestCivilServant         — 4/c public-sector memur (low/mid/high gross)
    TestSelfEmployedIncome   — 4/b Bağ-Kur self-employed (low/mid/high gross)
    TestInvariants           — net ≤ gross, monotonicity, floor, fraction scaling
    TestSGKBoundaries        — ceiling continuity (4/a and 4/c) and floor (4/b)
    TestMinWageExemption     — Law 7349 zero-PIT at min wage
    TestPITBrackets          — both employment and non-employment bracket schedules
    TestEmployerRates        — get_employer_social_contribution_rate() for all 3 types
    TestBreakdown            — internal consistency of breakdown() vs compute_net_monthly()

The engine works in EUR at its interface but computes in TRY internally; a fixed
2025 reference rate (TRY/EUR) is used.  All assertions are in EUR.
"""

import pytest

from icm.backend.engines.tax.tax_engine_tr import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _apply_pit_brackets_employment,
    _apply_pit_brackets_nonemployment,
    _MIN_WAGE_GROSS_MONTHLY_TRY,
    _SGK_CEILING_MONTHLY_TRY,
    _SGK_FLOOR_MONTHLY_TRY,
    _EUR_TRY_REFERENCE_RATE,
    _PIT_BRACKETS_EMPLOYMENT_TRY,
    _PIT_BRACKETS_NONEMPLOYMENT_TRY,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. Public API contract
# ─────────────────────────────────────────────────────────────────────────────

class TestPublicAPI:
    """Interface contract — return types, defaults, error handling."""

    def test_returns_float(self):
        assert isinstance(compute_net_monthly(2000.0, "EmployeeSalary"), float)

    def test_fraction_default_is_one(self):
        """compute_net_monthly must accept the fraction default."""
        net_default  = compute_net_monthly(3000.0, "EmployeeSalary")
        net_explicit = compute_net_monthly(3000.0, "EmployeeSalary", 1.0)
        assert net_default == net_explicit

    def test_case_insensitive_income_type(self):
        for variant in ["employeesalary", "EmployeeSalary", "EMPLOYEESALARY",
                        "Employee Salary", " employeesalary "]:
            assert compute_net_monthly(2000.0, variant) > 0.0

    def test_unsupported_income_type_raises(self):
        with pytest.raises(ValueError, match="tax_engine_tr only handles"):
            compute_net_monthly(2000.0, "RentExisting")

    def test_unsupported_income_type_for_employer_rate_raises(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("Bitcoin")

    def test_zero_gross_returns_zero(self):
        assert compute_net_monthly(0.0, "EmployeeSalary") == 0.0
        assert compute_net_monthly(0.0, "CivilServant")   == 0.0
        assert compute_net_monthly(0.0, "SelfEmployedIncome") == 0.0

    def test_negative_gross_returns_zero(self):
        assert compute_net_monthly(-500.0, "EmployeeSalary") == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 2. EmployeeSalary — low / mid / high gross
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployeeSalary:
    """4/a private-sector employees: 15% SGK + min-wage-exempt PIT + 0.759% stamp."""

    def test_low_gross_1000(self):
        net = compute_net_monthly(1000.0, "EmployeeSalary")
        # EUR 1,000 ≈ TRY 36,000 — well above min wage (~722 EUR), modest PIT applies.
        # Effective deduction should be moderate (~20–30%).
        assert 700.0 <= net <= 900.0, f"EUR 1000 gross — net {net} outside [700, 900]"

    def test_mid_gross_2150(self):
        net = compute_net_monthly(2150.0, "EmployeeSalary")
        # EUR 2,150 is squarely in the 20-27% bracket territory after FX.
        assert 1300.0 <= net <= 1700.0, f"EUR 2150 gross — net {net} outside [1300, 1700]"

    def test_mid_gross_5000(self):
        net = compute_net_monthly(5000.0, "EmployeeSalary")
        # Approaching SGK ceiling, mid-to-upper brackets.
        assert 2900.0 <= net <= 3400.0, f"EUR 5000 gross — net {net} outside [2900, 3400]"

    def test_high_gross_15000(self):
        net = compute_net_monthly(15000.0, "EmployeeSalary")
        # Well above SGK ceiling — SGK now capped, top PIT brackets active.
        assert 8500.0 <= net <= 10500.0, f"EUR 15000 gross — net {net} outside [8500, 10500]"


# ─────────────────────────────────────────────────────────────────────────────
# 3. CivilServant — low / mid / high gross
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """4/c memur: 16% SGK (no unemployment), same employment PIT brackets, same stamp duty."""

    def test_low_gross_1000(self):
        net = compute_net_monthly(1000.0, "CivilServant")
        assert 700.0 <= net <= 900.0, f"EUR 1000 gross — net {net} outside [700, 900]"

    def test_mid_gross_2500(self):
        net = compute_net_monthly(2500.0, "CivilServant")
        assert 1600.0 <= net <= 2000.0, f"EUR 2500 gross — net {net} outside [1600, 2000]"

    def test_high_gross_10000(self):
        net = compute_net_monthly(10000.0, "CivilServant")
        assert 5800.0 <= net <= 7200.0, f"EUR 10000 gross — net {net} outside [5800, 7200]"

    def test_civil_servant_close_to_employee(self):
        """CivilServant and EmployeeSalary nets should be close (16% vs 15% SS, no unemp)."""
        for gross in [2000.0, 4000.0]:
            emp = compute_net_monthly(gross, "EmployeeSalary")
            cs  = compute_net_monthly(gross, "CivilServant")
            # The 1% difference (no unemployment) is partly offset by the higher SS rate.
            assert abs(emp - cs) < 0.05 * gross, (
                f"Gross {gross}: EmployeeSalary {emp} vs CivilServant {cs} diverge too much"
            )


# ─────────────────────────────────────────────────────────────────────────────
# 4. SelfEmployedIncome — low / mid / high gross
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """4/b Bağ-Kur: 34.5% on declared (floor-bounded), non-employment PIT, no stamp."""

    def test_low_gross_1000(self):
        net = compute_net_monthly(1000.0, "SelfEmployedIncome")
        # Bağ-Kur contributions are much heavier than 4/a; the floor mechanism kicks in.
        assert 350.0 <= net <= 700.0, f"EUR 1000 gross — net {net} outside [350, 700]"

    def test_mid_gross_3000(self):
        net = compute_net_monthly(3000.0, "SelfEmployedIncome")
        assert 1200.0 <= net <= 1800.0, f"EUR 3000 gross — net {net} outside [1200, 1800]"

    def test_high_gross_10000(self):
        net = compute_net_monthly(10000.0, "SelfEmployedIncome")
        # Above SGK ceiling, contributions plateau; net should be substantial.
        assert 5500.0 <= net <= 7500.0, f"EUR 10000 gross — net {net} outside [5500, 7500]"

    def test_self_employed_lower_than_employee(self):
        """At equivalent gross above the SGK floor, SE takes home less than EMP."""
        for gross in [3000.0, 5000.0, 8000.0]:
            emp = compute_net_monthly(gross, "EmployeeSalary")
            se  = compute_net_monthly(gross, "SelfEmployedIncome")
            assert se < emp, (
                f"Gross {gross}: SE net {se} should be < EmployeeSalary net {emp}"
            )


# ─────────────────────────────────────────────────────────────────────────────
# 5. Universal invariants
# ─────────────────────────────────────────────────────────────────────────────

class TestInvariants:

    @pytest.mark.parametrize("itype",
        ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    def test_net_never_exceeds_gross(self, itype):
        for gross in [500.0, 1000.0, 2500.0, 5000.0, 10000.0, 25000.0]:
            net = compute_net_monthly(gross, itype)
            assert net <= gross + 0.01, f"{itype} gross {gross}: net {net} > gross"

    @pytest.mark.parametrize("itype",
        ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    def test_monotone_non_decreasing(self, itype):
        prev = -1.0
        for gross in [500.0, 800.0, 1200.0, 2000.0, 3500.0, 5000.0, 7500.0,
                      10000.0, 15000.0, 30000.0]:
            net = compute_net_monthly(gross, itype)
            assert net >= prev - 0.01, (
                f"{itype} gross {gross}: net {net} < previous {prev}"
            )
            prev = net

    @pytest.mark.parametrize("itype",
        ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    def test_floor_clamp_low_income(self, itype):
        """Net ≥ 35% of gross for very low inputs."""
        gross = 100.0
        net = compute_net_monthly(gross, itype)
        assert net >= gross * 0.35 - 0.01

    def test_fraction_half_time(self):
        """Half-time should produce net ≈ 50% of full-time net for the same nominal gross."""
        full = compute_net_monthly(4000.0, "EmployeeSalary", 1.0)
        half = compute_net_monthly(4000.0, "EmployeeSalary", 0.5)
        # Half-time scales the effective gross to 2000, not the net of 4000.
        # So half_full = compute_net_monthly(2000, ..., 1.0).
        equivalent = compute_net_monthly(2000.0, "EmployeeSalary", 1.0)
        assert half == pytest.approx(equivalent, abs=0.02), (
            f"fraction=0.5 of 4000 ({half}) ≠ fraction=1.0 of 2000 ({equivalent})"
        )

    def test_fraction_zero_returns_zero(self):
        assert compute_net_monthly(5000.0, "EmployeeSalary", 0.0) == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 6. SGK ceiling and floor boundaries
# ─────────────────────────────────────────────────────────────────────────────

class TestSGKBoundaries:
    """The SGK ceiling/floor mechanism must be continuous and well-behaved."""

    def test_ceiling_continuity_employee(self):
        """4/a employee: net should be continuous and monotone across the SGK ceiling."""
        ceiling_eur = _SGK_CEILING_MONTHLY_TRY / _EUR_TRY_REFERENCE_RATE
        below = compute_net_monthly(ceiling_eur - 1.0, "EmployeeSalary")
        at    = compute_net_monthly(ceiling_eur,        "EmployeeSalary")
        above = compute_net_monthly(ceiling_eur + 1.0, "EmployeeSalary")
        assert below <= at <= above
        # Above the ceiling, the marginal take-home rate jumps (SGK no longer
        # applies on the marginal EUR), so the curve becomes locally steeper.
        # The difference (above − at) should exceed (at − below).
        assert (above - at) >= (at - below) - 0.02

    def test_ceiling_continuity_civil_servant(self):
        ceiling_eur = _SGK_CEILING_MONTHLY_TRY / _EUR_TRY_REFERENCE_RATE
        below = compute_net_monthly(ceiling_eur - 10.0, "CivilServant")
        above = compute_net_monthly(ceiling_eur + 10.0, "CivilServant")
        assert above > below

    def test_floor_continuity_self_employed(self):
        """4/b self-employed: floor (≈ min wage) is the contribution base lower bound."""
        floor_eur = _SGK_FLOOR_MONTHLY_TRY / _EUR_TRY_REFERENCE_RATE
        below = compute_net_monthly(floor_eur - 10.0, "SelfEmployedIncome")
        above = compute_net_monthly(floor_eur + 10.0, "SelfEmployedIncome")
        # Below the floor, the entire gross is consumed by floor-based SGK and
        # the engine floor (35%) kicks in.  Above, contributions track declared
        # income and net grows steadily.
        assert above > below


# ─────────────────────────────────────────────────────────────────────────────
# 7. Minimum wage exemption (Law 7349)
# ─────────────────────────────────────────────────────────────────────────────

class TestMinWageExemption:
    """Law 7349: income tax & stamp duty on the min-wage portion of wages are exempt."""

    def test_min_wage_employee_pays_only_sgk(self):
        """At exactly the gross minimum wage, an employee owes only SGK — no PIT, no stamp."""
        mw_eur = _MIN_WAGE_GROSS_MONTHLY_TRY / _EUR_TRY_REFERENCE_RATE
        b = breakdown(mw_eur, "EmployeeSalary")
        assert b["monthly_tax"]        == pytest.approx(0.0, abs=0.02)
        assert b["stamp_duty_monthly"] == pytest.approx(0.0, abs=0.02)
        # Effective rate ≈ 15% (just the SGK employee share).
        assert 14.5 <= b["effective_rate_pct"] <= 15.5

    def test_min_wage_civil_servant_pays_only_sgk(self):
        """At the gross min wage, a memur owes only the 16% SGK — no PIT, no stamp."""
        mw_eur = _MIN_WAGE_GROSS_MONTHLY_TRY / _EUR_TRY_REFERENCE_RATE
        b = breakdown(mw_eur, "CivilServant")
        assert b["monthly_tax"]        == pytest.approx(0.0, abs=0.02)
        assert b["stamp_duty_monthly"] == pytest.approx(0.0, abs=0.02)
        assert 15.5 <= b["effective_rate_pct"] <= 16.5

    def test_high_earner_still_benefits(self):
        """A high earner still gets the exemption on the first min-wage portion."""
        # Without the exemption, PIT on the min-wage band of a high earner would
        # be 27%+ × min wage taxable.  With exemption, it's zero.
        # We confirm the exemption amount is reported and positive.
        b = breakdown(10_000.0, "EmployeeSalary")
        assert b["min_wage_exemption_annual_try"] > 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 8. PIT bracket schedules (employment vs non-employment)
# ─────────────────────────────────────────────────────────────────────────────

class TestPITBrackets:

    def test_zero_taxable_employment(self):
        assert _apply_pit_brackets_employment(0.0) == 0.0

    def test_zero_taxable_nonemployment(self):
        assert _apply_pit_brackets_nonemployment(0.0) == 0.0

    def test_within_first_bracket(self):
        """Both schedules: 15% rate up to TRY 158,000."""
        taxable = 100_000.0
        expected = taxable * 0.15
        assert abs(_apply_pit_brackets_employment(taxable)    - expected) < 0.01
        assert abs(_apply_pit_brackets_nonemployment(taxable) - expected) < 0.01

    def test_first_bracket_boundary(self):
        """At TRY 158,000 exactly — first bracket fully consumed."""
        expected = 158_000.0 * 0.15
        assert abs(_apply_pit_brackets_employment(158_000.0)    - expected) < 0.01
        assert abs(_apply_pit_brackets_nonemployment(158_000.0) - expected) < 0.01

    def test_employment_vs_nonemployment_divergence(self):
        """At TRY 1,000,000 taxable, employment and non-employment diverge in the 27% band.

        Employment 27% band runs to TRY 1,200,000; non-employment 27% band runs only
        to TRY 800,000. So at 1,000,000 taxable, non-employment has paid 35% on the
        last 200,000 TRY while employment is still in the 27% band.
        """
        taxable = 1_000_000.0
        tax_emp = _apply_pit_brackets_employment(taxable)
        tax_se  = _apply_pit_brackets_nonemployment(taxable)
        assert tax_se > tax_emp, (
            f"Non-employment tax {tax_se} should exceed employment tax {tax_emp} at TRY 1M"
        )

    def test_spans_all_brackets_employment(self):
        """TRY 5,000,000 employment — spans all five bands."""
        taxable = 5_000_000.0
        expected = (
              158_000.0                    * 0.15
            + (330_000.0   -   158_000.0)  * 0.20
            + (1_200_000.0 -   330_000.0)  * 0.27
            + (4_300_000.0 - 1_200_000.0)  * 0.35
            + (5_000_000.0 - 4_300_000.0)  * 0.40
        )
        assert abs(_apply_pit_brackets_employment(taxable) - expected) < 0.01

    def test_spans_all_brackets_nonemployment(self):
        """TRY 5,000,000 non-employment — spans all five bands; 27% band narrower."""
        taxable = 5_000_000.0
        expected = (
              158_000.0                    * 0.15
            + (330_000.0   -   158_000.0)  * 0.20
            + (800_000.0   -   330_000.0)  * 0.27
            + (4_300_000.0 -   800_000.0)  * 0.35
            + (5_000_000.0 - 4_300_000.0)  * 0.40
        )
        assert abs(_apply_pit_brackets_nonemployment(taxable) - expected) < 0.01

    def test_bracket_schedules_have_five_bands(self):
        """Sanity: each schedule has exactly five bands (15/20/27/35/40)."""
        assert len(_PIT_BRACKETS_EMPLOYMENT_TRY)    == 5
        assert len(_PIT_BRACKETS_NONEMPLOYMENT_TRY) == 5

    def test_top_rate_is_forty_percent(self):
        """The top rate must be 40% (2025) for both schedules."""
        assert _PIT_BRACKETS_EMPLOYMENT_TRY[-1][1]    == 0.40
        assert _PIT_BRACKETS_NONEMPLOYMENT_TRY[-1][1] == 0.40


# ─────────────────────────────────────────────────────────────────────────────
# 9. Employer social contribution rates
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRates:

    def test_employee_salary_employer_rate(self):
        """4/a effective employer rate: 22.5% headline − 5pt discount = 17.5%."""
        rate = get_employer_social_contribution_rate("EmployeeSalary")
        assert rate == pytest.approx(0.175, abs=0.001)

    def test_civil_servant_employer_rate(self):
        """4/c State employer rate: 20%."""
        rate = get_employer_social_contribution_rate("CivilServant")
        assert rate == pytest.approx(0.20, abs=0.001)

    def test_self_employed_no_employer(self):
        """4/b: no separate employer entity → returns 0.0."""
        rate = get_employer_social_contribution_rate("SelfEmployedIncome")
        assert rate == 0.0

    def test_employer_rate_is_a_float(self):
        for itype in ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]:
            r = get_employer_social_contribution_rate(itype)
            assert isinstance(r, float)
            assert 0.0 <= r <= 1.0

    def test_employer_rate_case_insensitive(self):
        assert (
            get_employer_social_contribution_rate("employeesalary")
            == get_employer_social_contribution_rate("EmployeeSalary")
        )


# ─────────────────────────────────────────────────────────────────────────────
# 10. Breakdown internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_matches_compute_net(self):
        for gross, itype in [
            (2000.0, "EmployeeSalary"),
            (3500.0, "CivilServant"),
            (4500.0, "SelfEmployedIncome"),
        ]:
            b = breakdown(gross, itype)
            expected = compute_net_monthly(gross, itype, 1.0)
            assert b["net_monthly"] == expected

    def test_breakdown_required_fields(self):
        required = {
            "gross_monthly", "income_type", "currency", "fx_rate_eur_try",
            "ss_monthly", "ss_annual", "stamp_duty_monthly",
            "min_wage_exemption_annual_try", "annual_taxable_try",
            "annual_tax_try", "monthly_tax", "net_monthly", "effective_rate_pct",
        }
        b = breakdown(3000.0, "EmployeeSalary")
        assert required.issubset(b.keys())

    def test_breakdown_self_employed_no_stamp_duty(self):
        """Self-employed do not pay wage stamp duty in this engine."""
        b = breakdown(3000.0, "SelfEmployedIncome")
        assert b["stamp_duty_monthly"] == 0.0
        assert b["min_wage_exemption_annual_try"] == 0.0

    def test_breakdown_zero_gross(self):
        b = breakdown(0.0, "EmployeeSalary")
        assert b["net_monthly"] == 0.0
        assert b["monthly_tax"] == 0.0
        assert b["ss_monthly"]  == 0.0

    def test_breakdown_effective_rate_in_range(self):
        for gross in [1500.0, 4000.0, 10000.0]:
            b = breakdown(gross, "EmployeeSalary")
            assert 0.0 <= b["effective_rate_pct"] <= 65.0