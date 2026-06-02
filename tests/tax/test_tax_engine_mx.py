"""
test_tax_engine_mx.py
Unit tests for the Mexican Tax Engine (tax year 2025).

Run with:
    python -m pytest tests/tax/test_tax_engine_mx.py -v

CURRENCY: all amounts are MXN (this engine is MXN-native, like tax_engine_jp).

Coverage:
    TestPerIncomeType        — low / mid / high gross per income type
    TestNetNeverExceedsGross — net ≤ gross invariant
    TestMonotonic            — monotonic non-decreasing (spaced points)
    TestSubsidyCliff         — documents the legal non-monotonic subsidy cliff
    TestCeilingBoundaries    — IMSS 25-UMA, ISSSTE 10-UMA, especie 3-UMA, RESICO cap
    TestTypeGuard            — unsupported income types / bad fraction raise ValueError
    TestEmployerRate         — get_employer_social_contribution_rate per type
    TestISRBrackets          — _apply_isr_monthly at boundaries
    TestBreakdown            — breakdown() internal consistency
    TestGoldenValues         — deterministic golden anchors per income type

All test amounts use fraction=1.0 unless noted.
"""

import pytest
from icm.backend.engines.tax.tax_engine_mx import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _apply_isr_monthly,
    _UMA_MONTHLY,
)

# UMA-derived boundary constants (MXN/month), for readability in tests.
_IMSS_CAP   = 25.0 * _UMA_MONTHLY   # 85,986.50  — IMSS SBC ceiling
_ISSSTE_CAP = 10.0 * _UMA_MONTHLY   # 34,394.60  — ISSSTE Sueldo Básico ceiling
_ESPECIE    = 3.0 * _UMA_MONTHLY    # 10,318.38  — IMSS especie-adicional threshold
_RESICO_CAP = 3_500_000.0 / 12.0    # 291,666.67 — RESICO monthly income cap


# ─────────────────────────────────────────────────────────────────────────────
# 1. Per-income-type: low / mid / high gross
# ─────────────────────────────────────────────────────────────────────────────

class TestPerIncomeType:
    """One assertion per income type at a low, mid, and high monthly gross."""

    @pytest.mark.parametrize("gross,lo,hi", [
        (8_000.0,   7_400.0,  7_900.0),   # low
        (30_000.0, 23_000.0, 26_000.0),   # mid
        (120_000.0, 82_000.0, 90_000.0),  # high
    ])
    def test_employee_salary(self, gross, lo, hi):
        net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
        assert lo <= net <= hi, f"EmployeeSalary {gross} → net {net} outside [{lo}, {hi}]"

    @pytest.mark.parametrize("gross,lo,hi", [
        (8_000.0,   6_800.0,  7_400.0),   # low
        (30_000.0, 21_000.0, 24_000.0),   # mid
        (120_000.0, 82_000.0, 89_000.0),  # high (ISSSTE base capped at 10 UMA)
    ])
    def test_civil_servant(self, gross, lo, hi):
        net = compute_net_monthly(gross, "CivilServant", 1.0)
        assert lo <= net <= hi, f"CivilServant {gross} → net {net} outside [{lo}, {hi}]"

    @pytest.mark.parametrize("gross,lo,hi", [
        (8_000.0,   7_800.0,  8_000.0),   # low  — RESICO 1.0 %
        (30_000.0, 29_000.0, 30_000.0),   # mid  — RESICO 1.1 %
        (120_000.0, 116_000.0, 120_000.0),# high — RESICO 2.0 %
    ])
    def test_self_employed(self, gross, lo, hi):
        net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
        assert lo <= net <= hi, f"SelfEmployed {gross} → net {net} outside [{lo}, {hi}]"


# ─────────────────────────────────────────────────────────────────────────────
# 2. Invariants: net ≤ gross, monotonicity
# ─────────────────────────────────────────────────────────────────────────────

class TestNetNeverExceedsGross:

    @pytest.mark.parametrize("income_type", ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    def test_net_le_gross(self, income_type):
        for gross in [3_000.0, 8_000.0, 30_000.0, 86_000.0, 120_000.0, 400_000.0]:
            net = compute_net_monthly(gross, income_type, 1.0)
            assert net <= gross + 0.01, f"{income_type} net {net} exceeds gross {gross}"

    def test_zero_gross_is_zero(self):
        assert compute_net_monthly(0.0, "EmployeeSalary", 1.0) == 0.0

    def test_negative_gross_treated_as_zero(self):
        assert compute_net_monthly(-500.0, "SelfEmployedIncome", 1.0) == 0.0


class TestMonotonic:
    """
    Monotonic non-decreasing on widely spaced sample points.

    NOTE: the Subsidio para el Empleo creates a genuine local non-monotonicity
    at the MXN 10,171 income cap (see TestSubsidyCliff). These spaced points do
    not straddle that narrow zone, so monotonicity holds — as it does for the
    overwhelming majority of the income domain.
    """

    @pytest.mark.parametrize("income_type", ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    def test_monotonic_spaced(self, income_type):
        prev = 0.0
        for gross in [5_000.0, 8_000.0, 12_000.0, 20_000.0, 50_000.0, 120_000.0, 300_000.0]:
            net = compute_net_monthly(gross, income_type, 1.0)
            assert net >= prev - 0.01, f"{income_type} net {net} < previous {prev} (gross={gross})"
            prev = net


class TestSubsidyCliff:
    """
    The Subsidio para el Empleo (MXN 475/month) is withdrawn entirely once
    monthly income exceeds MXN 10,171 (Decreto DOF 31-Dec-2024). This produces a
    deliberate, legally-faithful net-income cliff: a peso more of gross just
    above the cap costs ~475 pesos of net. This test pins that behaviour so it
    is documented rather than silently "fixed".
    """

    def test_subsidy_cliff_exists(self):
        net_at_cap = compute_net_monthly(10_171.00, "EmployeeSalary", 1.0)
        net_above  = compute_net_monthly(10_171.01, "EmployeeSalary", 1.0)
        assert net_above < net_at_cap, "Expected the legal subsidy cliff at MXN 10,171"
        assert (net_at_cap - net_above) == pytest.approx(475.0, abs=1.0)

    def test_subsidy_applied_below_cap(self):
        # At a low salary the subsidy reduces ISR payable (often to zero).
        b = breakdown(8_000.0, "EmployeeSalary")
        assert b["subsidio"] == 475.0

    def test_no_subsidy_above_cap(self):
        b = breakdown(30_000.0, "EmployeeSalary")
        assert b["subsidio"] == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 3. Social-contribution ceiling boundaries
# ─────────────────────────────────────────────────────────────────────────────

class TestCeilingBoundaries:

    def test_imss_sbc_ceiling_25_uma(self):
        """IMSS employee contribution must stop growing above the 25-UMA SBC cap."""
        b_at  = breakdown(_IMSS_CAP, "EmployeeSalary")
        b_abv = breakdown(_IMSS_CAP + 20_000.0, "EmployeeSalary")
        assert b_at["social_monthly"] == b_abv["social_monthly"]
        assert b_abv["social_base"] == pytest.approx(_IMSS_CAP, abs=0.01)

    def test_imss_especie_threshold_3_uma(self):
        """Below 3 UMA the especie-adicional (0.40 %) does not apply."""
        b = breakdown(_ESPECIE - 1_000.0, "EmployeeSalary")
        base = b["social_base"]
        # flat rate only: 0.375 + 0.25 + 0.625 + 1.125 = 2.375 %
        assert b["social_monthly"] == pytest.approx(round(base * 0.02375, 2), abs=0.02)

    def test_issste_ceiling_10_uma(self):
        """ISSSTE employee contribution must stop growing above the 10-UMA cap."""
        b_at  = breakdown(_ISSSTE_CAP, "CivilServant")
        b_abv = breakdown(_ISSSTE_CAP + 20_000.0, "CivilServant")
        assert b_at["social_monthly"] == b_abv["social_monthly"]
        assert b_abv["social_base"] == pytest.approx(_ISSSTE_CAP, abs=0.01)

    def test_resico_cap_switches_to_general_regime(self):
        """At/below the RESICO monthly cap the flat rate applies; above it, Art. 96."""
        below = breakdown(250_000.0, "SelfEmployedIncome")   # RESICO 2.5 %
        assert below["isr_payable"] == pytest.approx(round(250_000.0 * 0.025, 2), abs=0.02)
        above = breakdown(300_000.0, "SelfEmployedIncome")   # general regime fallback
        assert above["isr_payable"] == pytest.approx(round(_apply_isr_monthly(300_000.0), 2), abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 4. Type guard and fraction validation
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError, match="tax_engine_mx only handles"):
            compute_net_monthly(20_000.0, "RentExisting", 1.0)

    def test_case_insensitive_matching(self):
        a = compute_net_monthly(30_000.0, "selfemployedincome", 1.0)
        b = compute_net_monthly(30_000.0, "SelfEmployedIncome", 1.0)
        c = compute_net_monthly(30_000.0, "SELF EMPLOYED INCOME", 1.0)
        assert a == b == c

    def test_fraction_out_of_range_raises(self):
        with pytest.raises(ValueError, match="fraction must be in"):
            compute_net_monthly(20_000.0, "EmployeeSalary", 0.0)
        with pytest.raises(ValueError, match="fraction must be in"):
            compute_net_monthly(20_000.0, "EmployeeSalary", 1.5)

    def test_part_time_scales_gross(self):
        full = compute_net_monthly(40_000.0, "EmployeeSalary", 1.0)
        half = compute_net_monthly(40_000.0, "EmployeeSalary", 0.5)
        same = compute_net_monthly(20_000.0, "EmployeeSalary", 1.0)
        assert half == same          # 40k @ 0.5 == 20k @ 1.0
        assert half < full


# ─────────────────────────────────────────────────────────────────────────────
# 5. Employer social-contribution rate
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRate:

    def test_employee_rate(self):
        assert get_employer_social_contribution_rate("EmployeeSalary") == pytest.approx(0.33)

    def test_civil_servant_rate(self):
        assert get_employer_social_contribution_rate("CivilServant") == pytest.approx(0.22)

    def test_self_employed_has_no_employer(self):
        assert get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0

    def test_unsupported_raises(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("Nonsense")


# ─────────────────────────────────────────────────────────────────────────────
# 6. ISR bracket schedule unit tests (Art. 96, monthly)
# ─────────────────────────────────────────────────────────────────────────────

class TestISRBrackets:

    def test_zero(self):
        assert _apply_isr_monthly(0.0) == 0.0

    def test_first_bracket(self):
        """Within the 1.92 % bracket: ISR = base × 0.0192 (cuota fija 0)."""
        assert _apply_isr_monthly(500.0) == pytest.approx(500.0 * 0.0192, abs=0.01)

    def test_mid_bracket_uses_cuota_fija(self):
        """At MXN 30,000: bracket (15,487.72; 1,640.18; 21.36 %)."""
        expected = 1_640.18 + (30_000.0 - 15_487.72) * 0.2136
        assert _apply_isr_monthly(30_000.0) == pytest.approx(expected, abs=0.01)

    def test_top_bracket(self):
        """At MXN 400,000: top bracket (375,975.62; 117,912.32; 35 %)."""
        expected = 117_912.32 + (400_000.0 - 375_975.62) * 0.35
        assert _apply_isr_monthly(400_000.0) == pytest.approx(expected, abs=0.01)


# ─────────────────────────────────────────────────────────────────────────────
# 7. breakdown() consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    @pytest.mark.parametrize("income_type", ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    def test_breakdown_matches_compute(self, income_type):
        b = breakdown(30_000.0, income_type)
        assert b["net_monthly"] == compute_net_monthly(30_000.0, income_type, 1.0)

    def test_breakdown_fields_present(self):
        required = {
            "gross_monthly", "income_type", "isr_causado", "subsidio",
            "isr_payable", "social_monthly", "social_base",
            "net_monthly", "effective_rate_pct",
        }
        assert required.issubset(breakdown(30_000.0, "EmployeeSalary").keys())

    def test_breakdown_zero_gross(self):
        b = breakdown(0.0, "EmployeeSalary")
        assert b["net_monthly"] == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 8. Golden values — deterministic regression anchors (tax year 2025)
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values under the 2025 Mexican parameters. These must
    remain stable across refactors. Recompute only if a parameter changes
    (new UMA, new ISR Anexo 8, new subsidy decree).
    """

    @pytest.mark.parametrize("gross,income_type,expected", [
        (8_000.0,   "EmployeeSalary",     7_731.70),
        (30_000.0,  "EmployeeSalary",    24_468.77),
        (120_000.0, "EmployeeSalary",    86_668.03),
        (8_000.0,   "CivilServant",       7_121.70),
        (30_000.0,  "CivilServant",      22_260.00),
        (120_000.0, "CivilServant",      85_573.42),
        (8_000.0,   "SelfEmployedIncome", 7_920.00),
        (30_000.0,  "SelfEmployedIncome", 29_670.00),
        (120_000.0, "SelfEmployedIncome", 117_600.00),
    ])
    def test_golden(self, gross, income_type, expected):
        assert compute_net_monthly(gross, income_type, 1.0) == pytest.approx(expected, abs=0.02)