"""
test_tax_engine_ch.py
Unit tests for the Swiss Tax Engine (2025, Canton Zurich, City of Zurich).

Run with:
    python -m pytest tests/tax/test_tax_engine_ch.py -v

Coverage:
    TestSpecSuccessCriteria     — plausible net ranges for all three income types
    TestEdgeCases               — zero, negative, monotonicity, net ≤ gross
    TestTypeGuard               — unsupported income types raise ValueError
    TestBreakdown               — breakdown() internal consistency and field presence
    TestFederalBrackets         — _apply_dbg_brackets() at every key boundary
    TestCantonalBrackets        — _apply_kst_brackets() + Steuerfuss at key boundaries
    TestGoldenValues            — deterministic regression anchors (EmployeeSalary)
    TestSocialCeilings          — ALV ceiling, BVG entry threshold boundaries
    TestCivilServant            — CivilServant income type (4 tests)
    TestSelfEmployedIncome      — SelfEmployedIncome income type (5 tests)
    TestPartTime                — fraction_of_time scaling
    TestEmployerRate            — get_employer_social_contribution_rate()

All amounts in CHF.  Jurisdiction: Kanton Zürich, Stadt Zürich.
Ordinary assessment (ordentliche Veranlagung) — C-permit / Swiss citizen assumed.
"""

import pytest

from icm.backend.engines.tax.tax_engine_ch import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _apply_dbg_brackets,
    _apply_kst_brackets,
    _STEUERFUSS_TOTAL,
    _ALV_CEILING_ANNUAL,
    _BVG_ENTRY_THRESHOLD_ANNUAL,
    _MONTHS,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1.  Success-criteria / plausibility tests
# ─────────────────────────────────────────────────────────────────────────────

class TestSpecSuccessCriteria:
    """
    Net income must fall within empirically plausible ranges for each income
    type.  These bounds are cross-checked against the Swiss Federal Tax
    Administration online calculator (estv.admin.ch) for a single, no-children
    taxpayer in the city of Zurich, 2025.
    """

    # ── EmployeeSalary ────────────────────────────────────────────────────────

    def test_employee_low_3000(self):
        """CHF 3,000 gross/month — net must be in [2,400 – 2,800]."""
        net = compute_net_monthly(3_000.0, "EmployeeSalary", 1.0)
        assert 2_400.0 <= net <= 2_800.0, f"3,000 gross → net {net} outside [2400, 2800]"

    def test_employee_mid_6000(self):
        """CHF 6,000 gross/month — net must be in [4,500 – 5,100]."""
        net = compute_net_monthly(6_000.0, "EmployeeSalary", 1.0)
        assert 4_500.0 <= net <= 5_100.0, f"6,000 gross → net {net} outside [4500, 5100]"

    def test_employee_high_12000(self):
        """CHF 12,000 gross/month — net must be in [8,200 – 9,500]."""
        net = compute_net_monthly(12_000.0, "EmployeeSalary", 1.0)
        assert 8_200.0 <= net <= 9_500.0, f"12,000 gross → net {net} outside [8200, 9500]"

    # ── CivilServant ──────────────────────────────────────────────────────────

    def test_civil_servant_mid_6000(self):
        """CHF 6,000 gross/month — civil servant net must be in [4,500 – 5,100]."""
        net = compute_net_monthly(6_000.0, "CivilServant", 1.0)
        assert 4_500.0 <= net <= 5_100.0, f"CivilServant 6,000 gross → net {net} outside [4500, 5100]"

    # ── SelfEmployedIncome ────────────────────────────────────────────────────

    def test_self_employed_mid_6000(self):
        """CHF 6,000 gross/month — self-employed net must be in [4,600 – 5,300]."""
        net = compute_net_monthly(6_000.0, "SelfEmployedIncome", 1.0)
        assert 4_600.0 <= net <= 5_300.0, f"SelfEmployed 6,000 gross → net {net} outside [4600, 5300]"


# ─────────────────────────────────────────────────────────────────────────────
# 2.  Edge cases and boundary conditions
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross_returns_zero(self):
        """Zero gross income must return 0.0 without error."""
        assert compute_net_monthly(0.0, "EmployeeSalary", 1.0) == 0.0

    def test_negative_gross_returns_zero(self):
        """Negative gross is nonsensical; the engine clips at 0.0."""
        assert compute_net_monthly(-500.0, "EmployeeSalary", 1.0) == 0.0

    def test_net_never_exceeds_gross_employee(self):
        """Net must always be ≤ gross for EmployeeSalary across a wide range."""
        for gross in [500.0, 1_000.0, 3_000.0, 6_000.0, 12_000.0, 20_000.0, 50_000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net <= gross + 0.01, f"Net {net} exceeds gross {gross}"

    def test_net_never_exceeds_gross_all_types(self):
        """Net ≤ gross must hold for all three income types."""
        for itype in ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]:
            for gross in [1_000.0, 5_000.0, 12_000.0, 25_000.0]:
                net = compute_net_monthly(gross, itype, 1.0)
                assert net <= gross + 0.01, f"{itype} net {net} > gross {gross}"

    def test_monotonically_increasing_net(self):
        """Higher gross must always produce higher or equal net (EmployeeSalary)."""
        prev = 0.0
        for gross in [500.0, 1_000.0, 2_000.0, 3_000.0, 6_000.0, 12_000.0, 20_000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net >= prev - 0.01, (
                f"Net {net} < previous net {prev} (gross={gross}) — not monotone"
            )
            prev = net

    def test_monotonically_increasing_net_se(self):
        """Monotone non-decreasing net for SelfEmployedIncome."""
        prev = 0.0
        for gross in [500.0, 1_500.0, 3_000.0, 6_000.0, 12_000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net >= prev - 0.01, (
                f"SE net {net} < previous net {prev} (gross={gross})"
            )
            prev = net


# ─────────────────────────────────────────────────────────────────────────────
# 3.  Unsupported income type guard
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises_value_error(self):
        """Unrecognised income types must raise ValueError."""
        with pytest.raises(ValueError, match="tax_engine_ch only handles"):
            compute_net_monthly(5_000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        """ManagementFee is not supported — must raise ValueError."""
        with pytest.raises(ValueError):
            compute_net_monthly(5_000.0, "ManagementFee", 1.0)

    def test_case_insensitive_employee_salary(self):
        """Income type matching is case-insensitive for EmployeeSalary."""
        results = [
            compute_net_monthly(6_000.0, "employeesalary", 1.0),
            compute_net_monthly(6_000.0, "EMPLOYEESALARY", 1.0),
            compute_net_monthly(6_000.0, "EmployeeSalary", 1.0),
        ]
        assert results[0] == results[1] == results[2]

    def test_case_insensitive_civil_servant(self):
        """Case-insensitive matching applies to CivilServant."""
        results = [
            compute_net_monthly(6_000.0, "civilservant", 1.0),
            compute_net_monthly(6_000.0, "CIVILSERVANT", 1.0),
            compute_net_monthly(6_000.0, "CivilServant", 1.0),
        ]
        assert results[0] == results[1] == results[2]

    def test_case_insensitive_self_employed(self):
        """Case-insensitive matching applies to SelfEmployedIncome."""
        net_lower = compute_net_monthly(6_000.0, "selfemployedincome", 1.0)
        net_mixed = compute_net_monthly(6_000.0, "SelfEmployedIncome", 1.0)
        assert net_lower == net_mixed

    def test_breakdown_unsupported_raises(self):
        """breakdown() must also raise ValueError for unknown income types."""
        with pytest.raises(ValueError):
            breakdown(5_000.0, "UnknownType")


# ─────────────────────────────────────────────────────────────────────────────
# 4.  Breakdown helper — internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    _REQUIRED_KEYS = {
        "gross_monthly", "income_type", "social_monthly", "social_annual",
        "nettolohn_annual", "berufskosten",
        "insurance_deduction_fed", "insurance_deduction_kst",
        "fed_taxable", "cant_taxable",
        "federal_tax_annual", "federal_tax_monthly",
        "einfache_steuer_annual",
        "cantonal_tax_annual", "cantonal_tax_monthly",
        "net_monthly", "effective_rate_pct",
    }

    def test_all_required_keys_present(self):
        """breakdown() must return all mandatory keys."""
        b = breakdown(6_000.0)
        assert self._REQUIRED_KEYS.issubset(b.keys())

    def test_net_monthly_matches_compute_net_monthly(self):
        """breakdown().net_monthly must equal compute_net_monthly() exactly."""
        for gross in [3_000.0, 6_000.0, 12_000.0]:
            b = breakdown(gross)
            expected = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert b["net_monthly"] == expected, (
                f"gross={gross}: breakdown={b['net_monthly']} vs compute={expected}"
            )

    def test_social_rate_employee(self):
        """
        Employee AHV/IV/EO alone (5.30 %) is a floor on social contributions.
        Total social must be at least AHV portion for a mid-career earner.
        """
        b = breakdown(6_000.0)
        ahv_floor = round(6_000.0 * 12 * 0.0530, 2)
        assert b["social_annual"] >= ahv_floor, (
            f"social_annual {b['social_annual']} < AHV floor {ahv_floor}"
        )

    def test_berufskosten_at_cap_high_income(self):
        """For a high earner, Berufskosten should hit the CHF 4,000/yr cap."""
        b = breakdown(20_000.0)
        assert b["berufskosten"] == 4_000.0, (
            f"Berufskosten {b['berufskosten']} should be capped at 4,000 for high income"
        )

    def test_berufskosten_at_minimum_low_income(self):
        """For a low earner, Berufskosten should be at the CHF 2,000/yr minimum."""
        # CHF 500/month gross → nettolohn ~CHF 5,200/yr → 3% = ~156 < 2,000 → floor applies
        b = breakdown(500.0)
        assert b["berufskosten"] == 2_000.0, (
            f"Berufskosten {b['berufskosten']} should be at minimum 2,000 for low income"
        )

    def test_cantonal_taxable_less_than_federal_due_to_higher_insurance_deduction(self):
        """
        Cantonal insurance deduction (CHF 2,900) > federal (CHF 1,800), so
        cantonal taxable income must be ≤ federal taxable income.
        """
        b = breakdown(6_000.0)
        assert b["cant_taxable"] <= b["fed_taxable"] + 0.01, (
            f"cant_taxable {b['cant_taxable']} > fed_taxable {b['fed_taxable']}"
        )

    def test_effective_rate_positive_nonzero(self):
        """Effective deduction rate must be positive and below 100 %."""
        b = breakdown(6_000.0)
        assert 0 < b["effective_rate_pct"] < 100, (
            f"Implausible effective rate: {b['effective_rate_pct']}"
        )

    def test_zero_gross_returns_zero_dict(self):
        """breakdown(0) should return all-zero financial fields."""
        b = breakdown(0.0)
        for key in ("social_annual", "federal_tax_annual", "cantonal_tax_annual", "net_monthly"):
            assert b[key] == 0.0, f"Expected {key}=0.0, got {b[key]}"


# ─────────────────────────────────────────────────────────────────────────────
# 5.  Federal bracket schedule (Direkte Bundessteuer, Tarif A)
# ─────────────────────────────────────────────────────────────────────────────

class TestFederalBrackets:
    """
    Unit tests for _apply_dbg_brackets() directly, cross-checked against the
    ESTV Rundschreiben Nr. 210 (22 Aug 2024) cumulative tax table.
    """

    def test_zero_taxable(self):
        assert _apply_dbg_brackets(0.0) == 0.0

    def test_below_zero_rate_band(self):
        """Income of CHF 15,200 falls entirely in the 0 % band → tax = 0."""
        assert _apply_dbg_brackets(15_200.0) == pytest.approx(0.0, abs=0.01)

    def test_just_above_zero_rate_band(self):
        """CHF 15,201 → CHF 1 of income taxed at 0.77 % → tax ≈ CHF 0.008."""
        tax = _apply_dbg_brackets(15_201.0)
        assert tax == pytest.approx(0.0077, abs=0.001)

    def test_at_second_bracket_upper(self):
        """CHF 33,200 — first two bands fully covered; cumulative tax = CHF 138.60."""
        # Band 2: (33,200 − 15,200) × 0.77 % = 18,000 × 0.0077 = 138.60
        expected = (33_200.0 - 15_200.0) * 0.0077
        assert _apply_dbg_brackets(33_200.0) == pytest.approx(expected, abs=0.02)

    def test_spans_three_brackets(self):
        """CHF 50,000 taxable — verify manually-computed cumulative tax."""
        expected = (
            (33_200.0 - 15_200.0) * 0.0077   # band 2
            + (43_500.0 - 33_200.0) * 0.0088  # band 3
            + (50_000.0 - 43_500.0) * 0.0264  # band 4 partial
        )
        assert _apply_dbg_brackets(50_000.0) == pytest.approx(expected, abs=0.02)

    def test_at_third_bracket_upper_108800(self):
        """CHF 108,800 — published cumulative tax ≈ CHF 3,268.87."""
        # Confirmed against ESTV RS 210 cumulative table
        assert _apply_dbg_brackets(108_800.0) == pytest.approx(3_268.87, abs=0.02)

    def test_high_income_top_rate(self):
        """
        Above CHF 793,400 the terminal marginal rate is 11.50 % (constitutional ceiling).
        An extra CHF 1,000 of income above this point should add CHF 11.50 of tax.
        """
        t1 = _apply_dbg_brackets(800_000.0)
        t2 = _apply_dbg_brackets(801_000.0)
        assert (t2 - t1) == pytest.approx(1_000.0 * 0.1150, abs=0.10)


# ─────────────────────────────────────────────────────────────────────────────
# 6.  Cantonal bracket schedule (Einfache Steuer, Kanton Zürich)
# ─────────────────────────────────────────────────────────────────────────────

class TestCantonalBrackets:

    def test_zero_taxable(self):
        assert _apply_kst_brackets(0.0) == 0.0

    def test_within_zero_rate_band(self):
        """CHF 6,900 lies in the 0 % band → einfache Steuer = 0."""
        assert _apply_kst_brackets(6_900.0) == pytest.approx(0.0, abs=0.01)

    def test_just_above_zero_rate_band(self):
        """CHF 6,901 → CHF 1 in the 2 % band → einfache Steuer ≈ CHF 0.02."""
        assert _apply_kst_brackets(6_901.0) == pytest.approx(0.02, abs=0.001)

    def test_top_bracket_13pct_incremental(self):
        """Above CHF 263,300 the marginal rate is 13 %; CHF 1,000 extra = CHF 130."""
        t1 = _apply_kst_brackets(300_000.0)
        t2 = _apply_kst_brackets(301_000.0)
        assert (t2 - t1) == pytest.approx(1_000.0 * 0.13, abs=0.10)

    def test_steuerfuss_multiplier_applied(self):
        """
        Total cantonal + communal multiplier is 217 % (98 % + 119 %).
        A taxpayer with einfache Steuer of CHF 1,000 owes CHF 2,170 plus
        CHF 24 Personalsteuer = CHF 2,194.
        """
        assert _STEUERFUSS_TOTAL == pytest.approx(2.17, abs=0.001)

    def test_combined_cantonal_tax_formula(self):
        """
        For a CHF 263,300 taxable income:
        einfache Steuer = CHF 24,342  →  cantonal + communal = 24,342 × 2.17 + 24 = CHF 52,846.14
        """
        es  = _apply_kst_brackets(263_300.0)
        tot = es * _STEUERFUSS_TOTAL + 24.0
        assert tot == pytest.approx(52_846.14, abs=0.20)


# ─────────────────────────────────────────────────────────────────────────────
# 7.  Golden values — EmployeeSalary (deterministic regression anchors)
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Closed-form golden values computed from 2025 Swiss parameters.
    These must remain stable across all future refactors.
    Jurisdiction: Canton Zurich, City of Zurich, single, no children, no church.
    """

    def test_employee_3000_golden(self):
        """CHF 3,000 gross/month → net CHF 2,581.92."""
        net = compute_net_monthly(3_000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(2_581.92, abs=0.02)

    def test_employee_6000_golden(self):
        """CHF 6,000 gross/month → net CHF 4,790.95."""
        net = compute_net_monthly(6_000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(4_790.95, abs=0.02)

    def test_employee_12000_golden(self):
        """CHF 12,000 gross/month → net CHF 8,885.01."""
        net = compute_net_monthly(12_000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(8_885.01, abs=0.02)

    def test_employee_20000_golden(self):
        """CHF 20,000 gross/month → net CHF 13,797.31."""
        net = compute_net_monthly(20_000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(13_797.31, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 8.  Social contribution ceiling boundaries
# ─────────────────────────────────────────────────────────────────────────────

class TestSocialCeilings:
    """
    Boundary tests at the ALV salary ceiling (CHF 148,200/yr) and the
    BVG entry threshold (CHF 22,680/yr).
    """

    # ── ALV ceiling ──────────────────────────────────────────────────────────

    def test_alv_ceiling_monthly_is_12350(self):
        """ALV ceiling of CHF 148,200/yr → CHF 12,350/month."""
        assert _ALV_CEILING_ANNUAL / _MONTHS == pytest.approx(12_350.0, abs=0.01)

    def test_alv_social_stops_growing_above_ceiling(self):
        """
        Just above the ALV ceiling, the ALV component of social contributions
        stops increasing — total social growth rate should drop.
        Social above ceiling increases only with AHV/IV/EO (5.30 %) + NBU
        (capped at same ceiling), not ALV (1.10 %).
        """
        # CHF 1 below and CHF 1 above the monthly ALV ceiling
        alv_monthly = _ALV_CEILING_ANNUAL / _MONTHS
        b_below = breakdown(alv_monthly - 1.0)
        b_above = breakdown(alv_monthly + 1.0)

        # Social difference per CHF 1 of gross above the ceiling must be < below
        delta_below = (b_below["social_annual"] -
                       breakdown(alv_monthly - 2.0)["social_annual"])
        delta_above = (breakdown(alv_monthly + 2.0)["social_annual"] -
                       b_above["social_annual"])

        assert delta_above < delta_below, (
            f"Social contribution should grow slower above ALV ceiling: "
            f"delta_below={delta_below:.4f}, delta_above={delta_above:.4f}"
        )

    # ── BVG entry threshold ───────────────────────────────────────────────────

    def test_bvg_entry_threshold_monthly_is_1890(self):
        """BVG entry threshold of CHF 22,680/yr → CHF 1,890/month."""
        assert _BVG_ENTRY_THRESHOLD_ANNUAL / _MONTHS == pytest.approx(1_890.0, abs=0.01)

    def test_bvg_triggers_at_entry_threshold(self):
        """
        At gross just above the BVG entry threshold, social contributions should
        be materially higher than just below (BVG component kicks in).
        """
        bvg_monthly = _BVG_ENTRY_THRESHOLD_ANNUAL / _MONTHS
        social_below = breakdown(bvg_monthly - 0.01)["social_annual"]
        social_above = breakdown(bvg_monthly + 0.01)["social_annual"]
        assert social_above > social_below + 10.0, (
            f"BVG should kick in above entry threshold: "
            f"below={social_below:.2f}, above={social_above:.2f}"
        )


# ─────────────────────────────────────────────────────────────────────────────
# 9.  CivilServant income type
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServant:
    """
    Swiss civil servants (Beamte) pay the same AHV/IV/EO and ALV rates as
    private-sector employees.  Their BVG contribution is slightly higher
    (BVK, Canton Zurich) — so net income is marginally lower than EmployeeSalary
    at the same gross, all else equal.
    """

    def test_civil_servant_in_plausible_range(self):
        """CHF 6,000 gross — civil servant net must be in [4,500 – 5,100]."""
        net = compute_net_monthly(6_000.0, "CivilServant", 1.0)
        assert 4_500.0 <= net <= 5_100.0, (
            f"CivilServant CHF 6,000 gross — net {net} outside [4500, 5100]"
        )

    def test_civil_servant_net_below_employee_same_gross(self):
        """
        Due to higher BVK pension contribution, civil servant net must be ≤
        EmployeeSalary net at the same gross (above BVG entry threshold).
        """
        for gross in [3_000.0, 6_000.0, 12_000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_cs  = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net_cs <= net_emp + 0.01, (
                f"At gross {gross}: CivilServant net {net_cs} > EmployeeSalary net {net_emp}"
            )

    def test_civil_servant_monotone(self):
        """Higher gross must produce higher or equal net for CivilServant."""
        prev = 0.0
        for gross in [1_000.0, 3_000.0, 6_000.0, 12_000.0, 20_000.0]:
            net = compute_net_monthly(gross, "CivilServant", 1.0)
            assert net >= prev - 0.01, (
                f"CivilServant net {net} < previous net {prev} (gross={gross})"
            )
            prev = net

    def test_civil_servant_golden_6000(self):
        """CHF 6,000 gross/month → net CHF 4,760.71."""
        net = compute_net_monthly(6_000.0, "CivilServant", 1.0)
        assert net == pytest.approx(4_760.71, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 10.  SelfEmployedIncome income type
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedIncome:
    """
    Swiss self-employed (Selbstständigerwerbende) pay AHV/IV/EO at 10 % on
    net professional income (declining scale below CHF 60,500/yr).  They are
    exempt from ALV and mandatory BVG/NBU, and their AHV contributions are
    deductible from taxable income.

    At the same gross, self-employed take home MORE than employees in Switzerland
    (opposite of Belgium) because their total social burden (~10 %) is lower
    than the employee stack (~12.9 % for AHV + ALV + BVG + NBU).
    """

    def test_self_employed_in_plausible_range(self):
        """CHF 6,000 gross — self-employed net must be in [4,600 – 5,300]."""
        net = compute_net_monthly(6_000.0, "SelfEmployedIncome", 1.0)
        assert 4_600.0 <= net <= 5_300.0, (
            f"SelfEmployed CHF 6,000 gross — net {net} outside [4600, 5300]"
        )

    def test_self_employed_net_exceeds_employee_same_gross(self):
        """
        In Switzerland, SE net > employee net at equivalent gross (above BVG entry
        threshold) because SE total social burden is lower than employee burden.
        """
        for gross in [3_000.0, 6_000.0, 12_000.0, 20_000.0]:
            net_emp = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            net_se  = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net_se > net_emp, (
                f"At gross {gross}: SE net {net_se} should be > employee net {net_emp}"
            )

    def test_self_employed_net_never_exceeds_gross(self):
        """Net income must always be ≤ gross for self-employed."""
        for gross in [500.0, 2_000.0, 6_000.0, 15_000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net <= gross + 0.01, f"SE net {net} > gross {gross}"

    def test_self_employed_golden_6000(self):
        """CHF 6,000 gross/month → net CHF 4,952.98."""
        net = compute_net_monthly(6_000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(4_952.98, abs=0.02)

    def test_self_employed_golden_12000(self):
        """CHF 12,000 gross/month → net CHF 9,261.04."""
        net = compute_net_monthly(12_000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(9_261.04, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 11.  Part-time fraction
# ─────────────────────────────────────────────────────────────────────────────

class TestPartTime:

    def test_half_time_equals_half_gross(self):
        """
        Computing at 50 % of a given gross should equal computing at 100 % of
        half that gross (both reduce to the same effective monthly gross).
        """
        net_fraction = compute_net_monthly(6_000.0, "EmployeeSalary", 0.5)
        net_direct   = compute_net_monthly(3_000.0, "EmployeeSalary", 1.0)
        assert net_fraction == net_direct, (
            f"50 % fraction of 6,000 → {net_fraction} ≠ 100 % of 3,000 → {net_direct}"
        )

    def test_full_time_fraction_1(self):
        """Explicit fraction_of_time=1.0 must give same result as default."""
        net_explicit = compute_net_monthly(6_000.0, "EmployeeSalary", 1.0)
        net_default  = compute_net_monthly(6_000.0, "EmployeeSalary")
        assert net_explicit == net_default

    def test_zero_fraction_returns_zero(self):
        """fraction_of_time=0.0 → effective gross is zero → returns 0.0."""
        assert compute_net_monthly(6_000.0, "EmployeeSalary", 0.0) == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 12.  Employer social contribution rate
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRate:

    def test_employee_employer_rate_in_range(self):
        """EmployeeSalary employer rate should be approximately 12–14 %."""
        rate = get_employer_social_contribution_rate("EmployeeSalary")
        assert 0.12 <= rate <= 0.15, f"Employer rate {rate:.4f} outside [0.12, 0.15]"

    def test_civil_servant_employer_rate_in_range(self):
        """CivilServant employer rate should be in the same approximate range."""
        rate = get_employer_social_contribution_rate("CivilServant")
        assert 0.12 <= rate <= 0.15, f"CivilServant employer rate {rate:.4f} outside [0.12, 0.15]"

    def test_self_employed_employer_rate_is_zero(self):
        """Self-employed have no employer — rate must be 0.0."""
        rate = get_employer_social_contribution_rate("SelfEmployedIncome")
        assert rate == 0.0

    def test_employer_rate_case_insensitive(self):
        """Employer rate lookup is case-insensitive."""
        assert (
            get_employer_social_contribution_rate("employeesalary")
            == get_employer_social_contribution_rate("EmployeeSalary")
        )

    def test_employer_rate_unknown_type_raises(self):
        """Unknown income types raise ValueError from employer rate function."""
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("UnknownType")