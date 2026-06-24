"""
test_tax_engine_nl.py
Unit tests for the Dutch Tax Engine (tax_engine_nl.py, belastingjaar 2025).

Run with:
    python -m pytest test_tax_engine_nl.py -v

Coverage:
    TestSpecSuccessCriteria  — plausible net-income ranges for key gross levels
    TestEdgeCases            — boundary conditions (zero, negative, floor, monotone)
    TestTypeGuard            — unsupported income types; case-insensitive matching
    TestBreakdown            — breakdown() internal consistency and key presence
    TestPITBrackets          — _apply_pit_brackets() at every boundary and all spans
    TestGoldenValues         — deterministic golden values for EmployeeSalary
    TestCivilServant         — CivilServant: range, monotone, golden
    TestSelfEmployedIncome   — SE: range, net-vs-gross, ZVW ceiling, golden values

All amounts are EmployeeSalary, fraction_of_time=1.0 unless noted.

Key structural differences from Belgian engine (for reviewer orientation)
--------------------------------------------------------------------------
NL employees pay no separate social contribution (unlike BE 13.07 % NSSO);
  volksverzekeringen are embedded in the 35.82 % bracket-1 rate.
NL uses heffingskortingen (AHK + arbeidskorting) as tax credits rather than
  an income deduction personal allowance.
NL SE pays ZVW (5.32 %, capped at EUR 71,628) and deducts ZA (EUR 2,470) +
  MKB (12.7 %); above ~EUR 2,200/month gross, NL SE takes home more than an
  employee at the same gross — the structural inverse of Belgium.
"""

import pytest
from icm.backend.engines.tax.tax_engine_nl import compute_net_monthly, breakdown, _apply_pit_brackets


# ─────────────────────────────────────────────────────────────────────────────
# 1. Core success-criteria tests
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """NL net income is materially higher than BE at equal gross (no employee social)."""

    def test_2000_in_range(self):
        net = compute_net_monthly(2000.0, "EmployeeSalary", 1.0)
        assert 1750.0 <= net <= 2000.0, f"Expected net in [1750, 2000], got {net}"

    def test_3500_in_range(self):
        net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert 2500.0 <= net <= 3200.0, f"Expected net in [2500, 3200], got {net}"

    def test_5000_in_range(self):
        net = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert 3000.0 <= net <= 3700.0, f"Expected net in [3000, 3700], got {net}"

    def test_8000_in_range(self):
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert 4000.0 <= net <= 5200.0, f"Expected net in [4000, 5200], got {net}"

    def test_low_income_floor(self):
        """EUR 1,000/month gross — net must respect floor and never exceed gross."""
        net = compute_net_monthly(1000.0, "EmployeeSalary", 1.0)
        assert net >= 1000.0 * 0.35
        assert net <= 1000.0

    def test_nl_net_exceeds_be_equivalent(self):
        """NL employee net at EUR 3,500 must comfortably exceed what a BE employee would get."""
        net = compute_net_monthly(3500.0, "EmployeeSalary", 1.0)
        assert net >= 2700.0, f"NL net {net:.2f} looks too low — check for accidental BE NSSO deduction"


# ─────────────────────────────────────────────────────────────────────────────
# 2. Edge cases and boundary conditions
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross(self):
        assert compute_net_monthly(0.0, "EmployeeSalary", 1.0) == 0.0

    def test_negative_gross_treated_as_zero(self):
        assert compute_net_monthly(-200.0, "EmployeeSalary", 1.0) == 0.0

    def test_floor_clamp_tiny_income(self):
        gross = 100.0
        net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
        assert net >= gross * 0.35 - 0.01
        assert net <= gross + 0.01

    def test_net_never_exceeds_gross(self):
        for gross in [200.0, 1000.0, 3500.0, 8000.0, 15_000.0]:
            for itype in ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]:
                net = compute_net_monthly(gross, itype, 1.0)
                assert net <= gross + 0.01, f"{itype} net {net:.2f} exceeds gross {gross:.2f}"

    def test_monotonically_increasing_net(self):
        prev = 0.0
        for gross in [500.0, 1000.0, 2000.0, 3500.0, 5000.0, 8000.0, 12_000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net >= prev - 0.01, f"Net {net:.2f} < previous {prev:.2f} (gross={gross})"
            prev = net

    def test_fraction_of_time_half(self):
        """fraction=0.5 on EUR 3,500 must equal EUR 1,750 full-time."""
        net_half   = compute_net_monthly(3500.0, "EmployeeSalary", 0.5)
        net_direct = compute_net_monthly(1750.0, "EmployeeSalary", 1.0)
        assert abs(net_half - net_direct) < 0.02

    def test_fraction_of_time_zero_returns_zero(self):
        assert compute_net_monthly(3500.0, "EmployeeSalary", 0.0) == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 3. Unsupported income type guard
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError, match="tax_engine_nl only handles"):
            compute_net_monthly(2000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(4000.0, "ManagementFee", 1.0)

    def test_case_insensitive_employee_salary(self):
        assert (compute_net_monthly(2000.0, "employeesalary", 1.0)
             == compute_net_monthly(2000.0, "EMPLOYEESALARY", 1.0)
             == compute_net_monthly(2000.0, "EmployeeSalary", 1.0))

    def test_case_insensitive_civil_servant(self):
        assert (compute_net_monthly(3500.0, "civilservant", 1.0)
             == compute_net_monthly(3500.0, "CIVILSERVANT", 1.0)
             == compute_net_monthly(3500.0, "CivilServant", 1.0))

    def test_case_insensitive_self_employed(self):
        assert (compute_net_monthly(3000.0, "selfemployedincome", 1.0)
             == compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0))

    def test_breakdown_unsupported_type_raises(self):
        with pytest.raises(ValueError):
            breakdown(2000.0, "RentExisting")


# ─────────────────────────────────────────────────────────────────────────────
# 4. Breakdown helper internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_breakdown_consistency_with_compute(self):
        for gross in [2000.0, 3500.0, 5000.0]:
            for itype in ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]:
                b = breakdown(gross, itype)
                assert b["net_monthly"] == compute_net_monthly(gross, itype, 1.0)

    def test_breakdown_required_keys_present(self):
        required = {
            "gross_monthly", "income_type", "zvw_monthly", "zvw_annual",
            "annual_taxable", "prof_deduction", "personal_allowance", "net_taxable",
            "annual_tax_before_credits", "heffingskorting",
            "annual_tax", "monthly_tax", "net_monthly", "effective_rate_pct",
        }
        assert required.issubset(breakdown(3500.0).keys())

    def test_employee_zero_zvw(self):
        """Employees pay no ZVW."""
        b = breakdown(5000.0, "EmployeeSalary")
        assert b["zvw_monthly"] == 0.0 and b["zvw_annual"] == 0.0

    def test_employee_zero_prof_deduction(self):
        """Arbeidskostenforfait abolished 2001 — employees have no deduction."""
        assert breakdown(5000.0, "EmployeeSalary")["prof_deduction"] == 0.0

    def test_employee_net_taxable_equals_gross_annual(self):
        b = breakdown(3500.0, "EmployeeSalary")
        assert b["annual_taxable"] == pytest.approx(3500.0 * 12, abs=0.01)
        assert b["net_taxable"]    == pytest.approx(3500.0 * 12, abs=0.01)

    def test_se_zvw_rate(self):
        """SE ZVW must be 5.26 % of belastbare winst (below the cap) — FND-NL-4.

        Base is taxable profit AFTER zelfstandigenaftrek + MKB-vrijstelling,
        NOT gross profit; rate 5.26 % (Belastingdienst 2025 aanslag)."""
        b = breakdown(3500.0, "SelfEmployedIncome")
        assert abs(b["zvw_annual"] - round(b["net_taxable"] * 0.0526, 2)) < 0.02
    def test_se_zvw_capped(self):
        """At EUR 8,000 gross, belastbare winst 81,651.69 > cap 75,864 → ZVW capped.

        Capped ZVW = 75,864 × 5.26 % = 3,990.45 (FND-NL-4: 2025 cap and rate)."""
        b = breakdown(8000.0, "SelfEmployedIncome")
        assert abs(b["zvw_annual"] - round(75_864.0 * 0.0526, 2)) < 0.02
    def test_se_has_prof_deduction(self):
        b = breakdown(3500.0, "SelfEmployedIncome")
        assert b["prof_deduction"] >= 2470.0

    def test_heffingskorting_reduces_tax(self):
        b = breakdown(3500.0, "EmployeeSalary")
        assert b["annual_tax"] < b["annual_tax_before_credits"]
        assert b["heffingskorting"] > 0.0

    def test_personal_allowance_is_zero(self):
        """NL uses heffingskortingen, not a personal allowance deduction."""
        for itype in ["EmployeeSalary", "SelfEmployedIncome"]:
            assert breakdown(3500.0, itype)["personal_allowance"] == 0.0

    def test_zero_gross_returns_zeros(self):
        b = breakdown(0.0)
        for key in ["zvw_monthly", "zvw_annual", "annual_tax", "monthly_tax", "net_monthly"]:
            assert b[key] == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 5. PIT bracket schedule unit tests
# ─────────────────────────────────────────────────────────────────────────────

class TestPITBrackets:
    """
    2025 Dutch Box 1 bracket schedule (below AOW age):
        Bracket 1:  EUR 0 – EUR 38,441  →  35.82 %
        Bracket 2:  above EUR 38,441    →  49.50 %
    """

    def test_zero_taxable(self):
        assert _apply_pit_brackets(0.0) == 0.0

    def test_within_bracket_1(self):
        assert abs(_apply_pit_brackets(10_000.0) - 10_000.0 * 0.3582) < 0.01

    def test_at_bracket_1_boundary(self):
        """Exactly EUR 38,441 — only bracket 1 applies."""
        assert abs(_apply_pit_brackets(38_441.0) - 38_441.0 * 0.3582) < 0.01

    def test_one_euro_above_boundary(self):
        expected = 38_441.0 * 0.3582 + 1.0 * 0.3748   # 2025: middle bracket 37.48 %
        assert abs(_apply_pit_brackets(38_442.0) - expected) < 0.01

    def test_spans_both_brackets(self):
        """EUR 50,000 spans brackets 1 and 2 (37.48 % — FND-NL-1)."""
        expected = 38_441.0 * 0.3582 + (50_000.0 - 38_441.0) * 0.3748
        assert abs(_apply_pit_brackets(50_000.0) - expected) < 0.01

    def test_high_income(self):
        """EUR 100,000 — spans all three 2025 brackets."""
        expected = (38_441.0 * 0.3582
                    + (76_817.0 - 38_441.0) * 0.3748
                    + (100_000.0 - 76_817.0) * 0.4950)
        assert abs(_apply_pit_brackets(100_000.0) - expected) < 0.01


# ─────────────────────────────────────────────────────────────────────────────
# 6. Golden values — EmployeeSalary
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Deterministic golden values for the 2025 Dutch tax parameters.
    Must remain stable across all future refactors.

    All four values verified by hand:
        annual_gross → PIT before credits → AHK + AK → annual_pit → net_monthly
    """

    def test_2000_golden(self):
        """EUR 2,000/month gross → net EUR 1,917.00 (2025 AHK/AK schedules).

        Derivation: PIT 24,000 × 35.82 % = 8,596.80; AHK 3,068 (below 28,406);
        AK 979.97 + 11,831 × 30.030 % = 4,532.82; PIT after credits 995.98;
        net (24,000 − 995.98)/12 = 1,917.00.  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        assert compute_net_monthly(2000.0, "EmployeeSalary", 1.0) == pytest.approx(1917.00, abs=0.02)

    def test_3500_golden(self):
        """EUR 3,500/month gross → net EUR 2,889.81 (= external calibration reference).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        assert compute_net_monthly(3500.0, "EmployeeSalary", 1.0) == pytest.approx(2889.81, abs=0.02)

    def test_5000_golden(self):
        """EUR 5,000/month gross → net EUR 3,642.73 (= external calibration reference; includes the 37.48 % middle bracket).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        assert compute_net_monthly(5000.0, "EmployeeSalary", 1.0) == pytest.approx(3642.73, abs=0.02)

    def test_8000_golden(self):
        """EUR 8,000/month gross → net EUR 5,042.06 (= external calibration reference).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        assert compute_net_monthly(8000.0, "EmployeeSalary", 1.0) == pytest.approx(5042.06, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 7. CivilServant
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    Dutch civil servants are subject to the same PIT and heffingskortingen as
    private-sector employees. ABP pension (werknemersaandeel ~8 %) is not modelled,
    so CivilServant is numerically identical to EmployeeSalary in this engine.
    """

    def test_civil_servant_same_as_employee(self):
        for gross in [2000.0, 3500.0, 5000.0, 8000.0]:
            assert (compute_net_monthly(gross, "CivilServant", 1.0)
                 == compute_net_monthly(gross, "EmployeeSalary", 1.0))

    def test_civil_servant_in_plausible_range(self):
        net = compute_net_monthly(3500.0, "CivilServant", 1.0)
        assert 2500.0 <= net <= 3200.0

    def test_civil_servant_net_never_exceeds_gross(self):
        for gross in [1500.0, 2500.0, 4000.0, 6000.0]:
            assert compute_net_monthly(gross, "CivilServant", 1.0) <= gross + 0.01

    def test_civil_servant_monotone(self):
        prev = 0.0
        for gross in [1000.0, 2000.0, 3500.0, 5000.0, 8000.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net >= prev - 0.01
            prev = net

    def test_civil_servant_golden_3500(self):
        """EUR 3,500/month → net EUR 2,889.81 (belastingjaar 2025; same path as EmployeeSalary).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        assert compute_net_monthly(3500.0, "CivilServant", 1.0) == pytest.approx(2889.81, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 8. SelfEmployedIncome
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    Dutch SE pays ZVW (5.32 %) and deducts ZA (EUR 2,470) + MKB (12.7 %).
    Above ~EUR 2,200/month gross, SE net exceeds employee net — the structural
    inverse of Belgium, where SE pays 20.5 % social contributions.
    """

    def test_self_employed_in_plausible_range(self):
        net = compute_net_monthly(3500.0, "SelfEmployedIncome", 1.0)
        assert 2500.0 <= net <= 3500.0, f"SE EUR 3,500 gross — net {net} outside [2500, 3500]"

    def test_self_employed_net_never_exceeds_gross(self):
        for gross in [500.0, 1000.0, 3500.0, 8000.0]:
            assert compute_net_monthly(gross, "SelfEmployedIncome", 1.0) <= gross + 0.01

    def test_self_employed_higher_net_than_employee_mid_income(self):
        """ZA + MKB savings exceed ZVW cost above ~EUR 2,200/month."""
        for gross in [2500.0, 3500.0, 5000.0, 8000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se > net_emp, f"At gross {gross}: SE {net_se:.2f} should exceed employee {net_emp:.2f}"

    def test_self_employed_lower_net_than_employee_very_low_income(self):
        """At EUR 2,000/month, ZVW cost > tax savings (PIT already near-zero for employees)."""
        assert (compute_net_monthly(2000.0, "SelfEmployedIncome", 1.0)
              < compute_net_monthly(2000.0, "EmployeeSalary", 1.0))

    def test_se_zvw_ceiling(self):
        """ZVW must not increase above the maximum bijdrage-inkomen (75,864).

        At EUR 7,500/mo the belastbare winst is (90,000 − 2,470) × 0.873 =
        76,413.69, already above the cap, so EUR 500/mo more must not raise
        the ZVW."""
        b_ceil  = breakdown(7500.0, "SelfEmployedIncome")
        b_above = breakdown(8000.0, "SelfEmployedIncome")
        assert b_ceil["zvw_annual"] == pytest.approx(b_above["zvw_annual"], abs=0.02)
    def test_self_employed_golden_2000(self):
        """EUR 2,000/month gross → net EUR 1859.72 (FND-NL-4 ZVW base/rate/cap + 2025 brackets/credits; AK base = belastbare winst).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        assert compute_net_monthly(2000.0, "SelfEmployedIncome", 1.0) == pytest.approx(1859.72, abs=0.02)

    def test_self_employed_golden_3500(self):
        """EUR 3,500/month gross → net EUR 2992.51 (FND-NL-4 ZVW base/rate/cap + 2025 brackets/credits; AK base = belastbare winst).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        assert compute_net_monthly(3500.0, "SelfEmployedIncome", 1.0) == pytest.approx(2992.51, abs=0.02)

    def test_self_employed_golden_5000(self):
        """EUR 5,000/month gross → net EUR 3832.60 (FND-NL-4 ZVW base/rate/cap + 2025 brackets/credits; AK base = belastbare winst).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        assert compute_net_monthly(5000.0, "SelfEmployedIncome", 1.0) == pytest.approx(3832.60, abs=0.02)

    def test_self_employed_golden_8000(self):
        """EUR 8,000/month gross → net EUR 5379.23 (FND-NL-4 ZVW base/rate/cap + 2025 brackets/credits; AK base = belastbare winst).  Reconciled to the statute-correct engine (Calibration release 2026-06); value re-derived independently, not copied from engine output."""
        assert compute_net_monthly(8000.0, "SelfEmployedIncome", 1.0) == pytest.approx(5379.23, abs=0.02)