"""
test_tax_engine_id.py
Unit tests for the Indonesian Tax Engine (tax year 2025).

Run with:
    python -m pytest tests/tax/test_tax_engine_id.py -v

Coverage:
    TestSpecSuccessCriteria  — per-income-type low / mid / high plausibility ranges
    TestEdgeCases            — zero, negative, net ≤ gross, monotonicity, part-time
    TestTypeGuard            — unsupported types raise ValueError; case-insensitivity
    TestEmployerRate         — get_employer_social_contribution_rate() per income type
    TestPITBrackets          — _apply_pit_brackets() at every Article 17 boundary
    TestCeilings             — boundary tests at the JP and BPJS Kesehatan ceilings
    TestSelfEmployedRegime   — MSME 500m exemption + 0.5% final-tax behaviour
    TestCivilServantDTP      — civil-servant income tax is government-borne (DTP)
    TestGoldenValues         — deterministic regression anchors (all three types)

All amounts are EUR/month (ICM currency), fraction=1.0 unless noted.
NOTE: golden values are tied to the documented placeholder FX rate _EUR_TO_IDR.
If that constant changes, the golden anchors and ceiling-in-EUR points move with it.
"""

import pytest
from backend.engines.tax.tax_engine_id import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _apply_pit_brackets,
    _EUR_TO_IDR,
    _JP_CEILING_MONTHLY,
    _KESEHATAN_CEILING_MONTHLY,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. Per-income-type low / mid / high plausibility ranges
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """Low, mid, and high gross for each of the three income types."""

    # --- EmployeeSalary ---
    def test_employee_low(self):
        net = compute_net_monthly(800.0, "EmployeeSalary", 1.0)
        assert 600.0 <= net <= 800.0, f"Employee low: net {net} outside [600, 800]"

    def test_employee_mid(self):
        net = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
        assert 1500.0 <= net <= 2000.0, f"Employee mid: net {net} outside [1500, 2000]"

    def test_employee_high(self):
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert 5000.0 <= net <= 6500.0, f"Employee high: net {net} outside [5000, 6500]"

    # --- CivilServant ---
    def test_civil_low(self):
        net = compute_net_monthly(800.0, "CivilServant", 1.0)
        assert 650.0 <= net <= 800.0, f"Civil low: net {net} outside [650, 800]"

    def test_civil_mid(self):
        net = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert 2100.0 <= net <= 2400.0, f"Civil mid: net {net} outside [2100, 2400]"

    def test_civil_high(self):
        net = compute_net_monthly(8000.0, "CivilServant", 1.0)
        assert 7000.0 <= net <= 7600.0, f"Civil high: net {net} outside [7000, 7600]"

    # --- SelfEmployedIncome ---
    def test_self_low(self):
        # Below the IDR 500m annual-turnover exemption → no final tax → net == gross.
        net = compute_net_monthly(800.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(800.0, abs=0.01)

    def test_self_mid(self):
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert 2900.0 <= net <= 3000.0, f"Self mid: net {net} outside [2900, 3000]"

    def test_self_high(self):
        net = compute_net_monthly(8000.0, "SelfEmployedIncome", 1.0)
        assert 7800.0 <= net <= 8000.0, f"Self high: net {net} outside [7800, 8000]"


# ─────────────────────────────────────────────────────────────────────────────
# 2. Edge cases and invariants
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    @pytest.mark.parametrize("it", ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    def test_zero_gross(self, it):
        assert compute_net_monthly(0.0, it, 1.0) == 0.0

    @pytest.mark.parametrize("it", ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    def test_negative_gross_treated_as_zero(self, it):
        assert compute_net_monthly(-100.0, it, 1.0) == 0.0

    @pytest.mark.parametrize("it", ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    def test_net_never_exceeds_gross(self, it):
        """Net must always be ≤ gross income for every type and level."""
        for gross in [500.0, 1500.0, 3000.0, 7500.0, 15000.0]:
            net = compute_net_monthly(gross, it, 1.0)
            assert net <= gross + 0.01, f"{it}: net {net} exceeds gross {gross}"

    @pytest.mark.parametrize("it", ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    def test_monotonically_increasing_net(self, it):
        """Higher gross must always produce higher-or-equal net.

        (Self-employed test points stay below the IDR 4.8bn MSME-regime ceiling,
        which is ~EUR 22,857/month — above that an inherent statutory cliff exists.)
        """
        prev = -1.0
        for gross in [800.0, 1500.0, 2150.0, 3000.0, 5000.0, 8000.0, 12000.0]:
            net = compute_net_monthly(gross, it, 1.0)
            assert net >= prev - 0.01, f"{it}: net {net} < previous {prev} (gross={gross})"
            prev = net

    def test_part_time_scales_gross(self):
        """fraction simply scales the effective gross (0.5×5000 == full 2500)."""
        assert compute_net_monthly(5000.0, "EmployeeSalary", 0.5) == \
               compute_net_monthly(2500.0, "EmployeeSalary", 1.0)


# ─────────────────────────────────────────────────────────────────────────────
# 3. Unsupported income type guard + case-insensitivity
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError, match="tax_engine_id only handles"):
            compute_net_monthly(2000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(4000.0, "ManagementFee", 1.0)

    def test_employer_rate_unsupported_raises(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("NotAType")

    def test_case_insensitive_employee(self):
        a = compute_net_monthly(2150.0, "employeesalary", 1.0)
        b = compute_net_monthly(2150.0, "EMPLOYEESALARY", 1.0)
        c = compute_net_monthly(2150.0, "EmployeeSalary", 1.0)
        assert a == b == c

    def test_case_insensitive_civil_servant(self):
        a = compute_net_monthly(2500.0, "civilservant", 1.0)
        b = compute_net_monthly(2500.0, "CIVILSERVANT", 1.0)
        assert a == b

    def test_case_insensitive_self_employed(self):
        a = compute_net_monthly(3000.0, "selfemployedincome", 1.0)
        b = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert a == b


# ─────────────────────────────────────────────────────────────────────────────
# 4. Employer social contribution rate
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRate:

    def test_employee_employer_rate(self):
        """JHT 3.7 + JP 2 + JKK 0.24 + JKM 0.30 + Kesehatan 4 = 10.24%."""
        assert get_employer_social_contribution_rate("EmployeeSalary") == \
               pytest.approx(0.1024, abs=1e-9)

    def test_civil_servant_employer_rate(self):
        """Government-borne BPJS Kesehatan 4% (TASPEN gov share excluded)."""
        assert get_employer_social_contribution_rate("CivilServant") == \
               pytest.approx(0.04, abs=1e-9)

    def test_self_employed_employer_rate(self):
        """No employer for the self-employed."""
        assert get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 5. PPh 21 Article 17 bracket schedule
# ─────────────────────────────────────────────────────────────────────────────

class TestPITBrackets:

    def test_zero_taxable(self):
        assert _apply_pit_brackets(0.0) == 0.0

    def test_within_first_bracket(self):
        """Wholly inside the 5% band."""
        assert _apply_pit_brackets(40_000_000.0) == pytest.approx(40_000_000.0 * 0.05, abs=0.01)

    def test_at_first_boundary(self):
        """Exactly IDR 60,000,000 — only the 5% band applies."""
        assert _apply_pit_brackets(60_000_000.0) == pytest.approx(60_000_000.0 * 0.05, abs=0.01)

    def test_spans_two_brackets(self):
        taxable = 100_000_000.0
        expected = 60_000_000.0 * 0.05 + (100_000_000.0 - 60_000_000.0) * 0.15
        assert _apply_pit_brackets(taxable) == pytest.approx(expected, abs=0.01)

    def test_spans_all_brackets(self):
        taxable = 6_000_000_000.0
        expected = (
            60_000_000.0 * 0.05
            + (250_000_000.0 - 60_000_000.0) * 0.15
            + (500_000_000.0 - 250_000_000.0) * 0.25
            + (5_000_000_000.0 - 500_000_000.0) * 0.30
            + (6_000_000_000.0 - 5_000_000_000.0) * 0.35
        )
        assert _apply_pit_brackets(taxable) == pytest.approx(expected, abs=0.01)


# ─────────────────────────────────────────────────────────────────────────────
# 6. Social contribution ceiling boundary tests
# ─────────────────────────────────────────────────────────────────────────────

class TestCeilings:
    """
    Indonesia caps JP (pension) contributions at IDR 10,547,400/month of wage and
    BPJS Kesehatan at IDR 12,000,000/month. Below the ceiling, the contribution is
    1% of actual gross; at/above it, the contribution is frozen at 1% of the ceiling.
    Tests probe just below and just above each ceiling (expressed in EUR via the FX).
    """

    def test_jp_below_ceiling(self):
        eur_below = (_JP_CEILING_MONTHLY / _EUR_TO_IDR) * 0.8   # safely below
        b = breakdown(eur_below, "EmployeeSalary")
        assert b["jp_ceiling_applied"] is False
        assert b["jp_monthly_idr"] == pytest.approx(b["gross_monthly_idr"] * 0.01, abs=1.0)

    def test_jp_above_ceiling_is_frozen(self):
        eur_above = (_JP_CEILING_MONTHLY / _EUR_TO_IDR) * 1.2   # safely above
        b = breakdown(eur_above, "EmployeeSalary")
        assert b["jp_ceiling_applied"] is True
        assert b["jp_monthly_idr"] == pytest.approx(_JP_CEILING_MONTHLY * 0.01, abs=1.0)

    def test_kesehatan_below_ceiling(self):
        eur_below = (_KESEHATAN_CEILING_MONTHLY / _EUR_TO_IDR) * 0.8
        b = breakdown(eur_below, "EmployeeSalary")
        assert b["kesehatan_ceiling_applied"] is False
        assert b["kesehatan_monthly_idr"] == pytest.approx(b["gross_monthly_idr"] * 0.01, abs=1.0)

    def test_kesehatan_above_ceiling_is_frozen(self):
        eur_above = (_KESEHATAN_CEILING_MONTHLY / _EUR_TO_IDR) * 1.2
        b = breakdown(eur_above, "EmployeeSalary")
        assert b["kesehatan_ceiling_applied"] is True
        assert b["kesehatan_monthly_idr"] == pytest.approx(_KESEHATAN_CEILING_MONTHLY * 0.01, abs=1.0)


# ─────────────────────────────────────────────────────────────────────────────
# 7. Self-employed MSME final-tax regime
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedRegime:

    def test_below_exemption_zero_tax(self):
        """Annual turnover below IDR 500m → no final tax → net == gross."""
        # EUR 2000/mo → 2000*12*17500 = 420m/yr < 500m exemption.
        net = compute_net_monthly(2000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(2000.0, abs=0.01)

    def test_above_exemption_applies_half_percent(self):
        """Above the exemption, 0.5% final tax applies to turnover beyond IDR 500m."""
        b = breakdown(4000.0, "SelfEmployedIncome")
        taxable_turnover = b["annual_turnover_idr"] - b["msme_exempt_turnover_idr"]
        assert b["annual_tax_idr"] == pytest.approx(taxable_turnover * 0.005, abs=1.0)
        assert b["regime"] == "PP55/2022-final-0.5%"

    def test_self_employed_uses_msme_regime_in_range(self):
        """Typical ICM salaries keep the self-employed on the MSME regime."""
        b = breakdown(8000.0, "SelfEmployedIncome")
        assert b["regime"] == "PP55/2022-final-0.5%"


# ─────────────────────────────────────────────────────────────────────────────
# 8. Civil servant — income tax is government-borne (DTP)
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServantDTP:

    def test_no_income_tax_withheld(self):
        """PP 80/2010: regular-salary PPh 21 is ditanggung pemerintah → 0 tax."""
        b = breakdown(5000.0, "CivilServant")
        assert b["annual_tax_idr"] == 0.0
        assert b["monthly_tax_idr"] == 0.0
        assert b["pph_government_borne"] is True

    def test_civil_servant_nets_more_than_employee(self):
        """With no income tax, a civil servant nets more than a private employee
        at the same gross (the DTP structural difference)."""
        for gross in [2500.0, 5000.0, 8000.0]:
            net_civ = compute_net_monthly(gross, "CivilServant", 1.0)
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net_civ > net_emp, f"At {gross}: civil {net_civ} should exceed employee {net_emp}"


# ─────────────────────────────────────────────────────────────────────────────
# 9. Golden values — deterministic regression anchors
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form anchors for the 2025 Indonesian parameters at _EUR_TO_IDR = 17,500.
    These must remain stable across refactors (update only if the FX constant or a
    statutory parameter changes).
    """

    def test_employee_2150_golden(self):
        assert compute_net_monthly(2150.0, "EmployeeSalary", 1.0) == pytest.approx(1787.92, abs=0.02)

    def test_employee_5000_golden(self):
        assert compute_net_monthly(5000.0, "EmployeeSalary", 1.0) == pytest.approx(3771.31, abs=0.02)

    def test_civil_2500_golden(self):
        assert compute_net_monthly(2500.0, "CivilServant", 1.0) == pytest.approx(2293.14, abs=0.02)

    def test_self_5000_golden(self):
        assert compute_net_monthly(5000.0, "SelfEmployedIncome", 1.0) == pytest.approx(4986.90, abs=0.02)