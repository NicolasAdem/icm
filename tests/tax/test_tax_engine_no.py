"""
test_tax_engine_no.py
Unit tests for the Norwegian Tax Engine (income year 2025).

Run with:
    python -m pytest icm/tests/tax/test_tax_engine_no.py -v

Coverage:
    TestEmployeeSalaryRanges    — plausibility ranges at low / mid / high gross
    TestCivilServantRanges      — civil servants taxed identically to employees
    TestSelfEmployedRanges      — SE income at low / mid / high gross
    TestEdgeCases               — zero/negative gross, net ≤ gross, monotonicity
    TestTypeGuard               — unsupported income types raise ValueError
    TestTrygdeavgiftThreshold   — boundary behaviour at the NOK 99,650 lower threshold
    TestTrinnskattBrackets      — _apply_trinnskatt() at each step boundary
    TestBreakdown               — breakdown() field presence and internal consistency
    TestGoldenValues            — deterministic regression anchors (all three types)
    TestSEvsEmployee            — self-employed net < employee net at equal gross
    TestEmployerRate            — get_employer_social_contribution_rate() correctness

All amounts in EUR/month at fraction_of_time=1.0 unless noted.
EUR/NOK conversion rate used internally: 11.25.
"""

import pytest
from icm.backend.engines.tax.tax_engine_no import (
    compute_net_monthly,
    get_employer_social_contribution_rate,
    breakdown,
    _apply_trinnskatt,
    _apply_trygdeavgift,
    _TRYGDEAVGIFT_LOWER_ANNUAL_NOK,
    _TRYGDEAVGIFT_WAGE_RATE,
    _EUR_TO_NOK,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. EmployeeSalary — plausibility ranges
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployeeSalaryRanges:
    """Net must fall in a plausible range for each gross level."""

    def test_low_gross_1500(self):
        """EUR 1,500/month — typical entry-level salary."""
        net = compute_net_monthly(1500.0, "EmployeeSalary", 1.0)
        assert 1200.0 <= net <= 1600.0, f"Expected net in [1200, 1600], got {net}"

    def test_mid_gross_2500(self):
        """EUR 2,500/month — median Norwegian wage in EUR terms."""
        net = compute_net_monthly(2500.0, "EmployeeSalary", 1.0)
        assert 1800.0 <= net <= 2400.0, f"Expected net in [1800, 2400], got {net}"

    def test_high_gross_8000(self):
        """EUR 8,000/month — senior professional / step-3 trinnskatt territory."""
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert 4500.0 <= net <= 6200.0, f"Expected net in [4500, 6200], got {net}"

    def test_very_high_gross_10000(self):
        """EUR 10,000/month — step-4 trinnskatt territory."""
        net = compute_net_monthly(10000.0, "EmployeeSalary", 1.0)
        assert 6000.0 <= net <= 8000.0, f"Expected net in [6000, 8000], got {net}"


# ─────────────────────────────────────────────────────────────────────────────
# 2. CivilServant — identical to EmployeeSalary under Norwegian law
# ─────────────────────────────────────────────────────────────────────────────

class TestCivilServantRanges:
    """
    Norwegian tax law does not differentiate between public and private employees.
    CivilServant must produce exactly the same net as EmployeeSalary at all levels.
    """

    def test_civil_servant_equals_employee_1500(self):
        net_emp = compute_net_monthly(1500.0, "EmployeeSalary", 1.0)
        net_cs  = compute_net_monthly(1500.0, "CivilServant", 1.0)
        assert net_emp == net_cs

    def test_civil_servant_equals_employee_3000(self):
        net_emp = compute_net_monthly(3000.0, "EmployeeSalary", 1.0)
        net_cs  = compute_net_monthly(3000.0, "CivilServant", 1.0)
        assert net_emp == net_cs

    def test_civil_servant_equals_employee_8000(self):
        net_emp = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        net_cs  = compute_net_monthly(8000.0, "CivilServant", 1.0)
        assert net_emp == net_cs

    def test_civil_servant_in_plausible_range_2500(self):
        net = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert 1800.0 <= net <= 2400.0


# ─────────────────────────────────────────────────────────────────────────────
# 3. SelfEmployedIncome — plausibility ranges
# ─────────────────────────────────────────────────────────────────────────────

class TestSelfEmployedRanges:

    def test_se_low_gross_1500(self):
        """EUR 1,500/month — trygdeavgift at 10.9 %, no minstefradrag."""
        net = compute_net_monthly(1500.0, "SelfEmployedIncome", 1.0)
        assert 1000.0 <= net <= 1500.0, f"Expected net in [1000, 1500], got {net}"

    def test_se_mid_gross_3000(self):
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert 1800.0 <= net <= 2600.0, f"Expected net in [1800, 2600], got {net}"

    def test_se_high_gross_8000(self):
        net = compute_net_monthly(8000.0, "SelfEmployedIncome", 1.0)
        assert 4000.0 <= net <= 5800.0, f"Expected net in [4000, 5800], got {net}"


# ─────────────────────────────────────────────────────────────────────────────
# 4. Edge cases and boundary conditions
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:

    def test_zero_gross(self):
        assert compute_net_monthly(0.0, "EmployeeSalary", 1.0) == 0.0

    def test_negative_gross(self):
        assert compute_net_monthly(-500.0, "EmployeeSalary", 1.0) == 0.0

    def test_net_never_exceeds_gross_employee(self):
        for gross in [500.0, 1000.0, 2500.0, 5000.0, 10000.0, 15000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net <= gross + 0.01, f"Net {net} > gross {gross}"

    def test_net_never_exceeds_gross_se(self):
        for gross in [500.0, 1500.0, 5000.0, 12000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net <= gross + 0.01, f"SelfEmployed net {net} > gross {gross}"

    def test_monotonically_increasing_employee(self):
        """Higher gross must produce higher or equal net (EmployeeSalary)."""
        prev = 0.0
        for gross in [500.0, 1000.0, 1500.0, 2500.0, 3000.0, 5000.0, 8000.0, 12000.0]:
            net = compute_net_monthly(gross, "EmployeeSalary", 1.0)
            assert net >= prev - 0.01, f"Not monotone: net={net} < prev={prev} at gross={gross}"
            prev = net

    def test_monotonically_increasing_se(self):
        """Higher gross must produce higher or equal net (SelfEmployedIncome)."""
        prev = 0.0
        for gross in [500.0, 1000.0, 2000.0, 3000.0, 5000.0, 10000.0]:
            net = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
            assert net >= prev - 0.01, f"SE not monotone: net={net} < prev={prev} at gross={gross}"
            prev = net

    def test_fraction_scales_net(self):
        """A 50 % part-time worker should take home less than full-time."""
        net_full = compute_net_monthly(3000.0, "EmployeeSalary", 1.0)
        net_half = compute_net_monthly(3000.0, "EmployeeSalary", 0.5)
        assert net_half < net_full


# ─────────────────────────────────────────────────────────────────────────────
# 5. Income type guard
# ─────────────────────────────────────────────────────────────────────────────

class TestTypeGuard:

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError, match="tax_engine_no only handles"):
            compute_net_monthly(2000.0, "RentExisting", 1.0)

    def test_management_fee_raises(self):
        with pytest.raises(ValueError):
            compute_net_monthly(4000.0, "ManagementFee", 1.0)

    def test_case_insensitive_employee(self):
        n1 = compute_net_monthly(2500.0, "employeesalary", 1.0)
        n2 = compute_net_monthly(2500.0, "EMPLOYEESALARY", 1.0)
        n3 = compute_net_monthly(2500.0, "EmployeeSalary", 1.0)
        assert n1 == n2 == n3

    def test_case_insensitive_civil_servant(self):
        n1 = compute_net_monthly(2500.0, "civilservant", 1.0)
        n2 = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert n1 == n2

    def test_case_insensitive_se(self):
        n1 = compute_net_monthly(3000.0, "selfemployedincome", 1.0)
        n2 = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert n1 == n2

    def test_employer_rate_raises_on_bad_type(self):
        with pytest.raises(ValueError):
            get_employer_social_contribution_rate("RentExisting")


# ─────────────────────────────────────────────────────────────────────────────
# 6. Trygdeavgift threshold boundary
#    Lower threshold: NOK 99,650 annual ≈ EUR 738.15/month at 11.25 NOK/EUR
# ─────────────────────────────────────────────────────────────────────────────

class TestTrygdeavgiftThreshold:
    """
    The trygdeavgift phase-in rule must be verified around the NOK 99,650 threshold.

    At exactly the threshold: zero trygdeavgift.
    Slightly above: trygdeavgift capped at 25 % × (income − threshold).
    Well above: full rate applies.
    """

    def test_zero_below_threshold(self):
        """Annual income exactly at lower threshold → zero trygdeavgift."""
        income_at_threshold = _TRYGDEAVGIFT_LOWER_ANNUAL_NOK
        assert _apply_trygdeavgift(income_at_threshold, _TRYGDEAVGIFT_WAGE_RATE) == 0.0

    def test_zero_just_below_threshold(self):
        """One NOK below threshold → zero trygdeavgift."""
        assert _apply_trygdeavgift(_TRYGDEAVGIFT_LOWER_ANNUAL_NOK - 1.0, _TRYGDEAVGIFT_WAGE_RATE) == 0.0

    def test_phase_in_just_above_threshold(self):
        """
        At NOK 105,000 annual (wage), full rate = 7.7 % × 105,000 = 8,085.
        Phase-in cap = 25 % × (105,000 − 99,650) = 1,337.50.
        Phase-in cap is binding; result must equal 1,337.50.
        """
        income = 105_000.0
        full   = income * _TRYGDEAVGIFT_WAGE_RATE                        # 8,085
        cap    = 0.25 * (income - _TRYGDEAVGIFT_LOWER_ANNUAL_NOK)        # 1,337.50
        assert full > cap, "Test precondition: full rate must exceed phase-in cap here"
        result = _apply_trygdeavgift(income, _TRYGDEAVGIFT_WAGE_RATE)
        assert abs(result - cap) < 0.01, f"Expected phase-in result {cap:.2f}, got {result:.2f}"

    def test_full_rate_applies_above_phase_in_zone(self):
        """
        At NOK 200,000 annual (wage), full rate = 7.7 % × 200,000 = 15,400.
        Phase-in cap = 25 % × (200,000 − 99,650) = 25,087.50.
        Full rate is binding; result must equal 15,400.
        """
        income = 200_000.0
        full   = income * _TRYGDEAVGIFT_WAGE_RATE                        # 15,400
        cap    = 0.25 * (income - _TRYGDEAVGIFT_LOWER_ANNUAL_NOK)        # 25,087.50
        assert full < cap, "Test precondition: full rate must be less than phase-in cap here"
        result = _apply_trygdeavgift(income, _TRYGDEAVGIFT_WAGE_RATE)
        assert abs(result - full) < 0.01

    def test_monthly_eur_below_threshold_no_trygdeavgift_effect(self):
        """
        EUR 730/month ≈ NOK 98,550 annual — below threshold.
        Gross-to-net should only reflect trinnskatt and general tax (none at this level).
        """
        net = compute_net_monthly(730.0, "EmployeeSalary", 1.0)
        # Verify net is positive and close to gross (low tax at this income level)
        assert net > 0.0
        assert net <= 730.0


# ─────────────────────────────────────────────────────────────────────────────
# 7. Trinnskatt bracket schedule unit tests
# ─────────────────────────────────────────────────────────────────────────────

class TestTrinnskattBrackets:
    """
    Direct tests of _apply_trinnskatt() at and around each step threshold.
    All amounts in NOK annual.
    2025 thresholds: 217,400 / 306,050 / 697,150 / 942,400 / 1,410,750.
    """

    def test_zero_taxable(self):
        assert _apply_trinnskatt(0.0) == 0.0

    def test_below_step1(self):
        """NOK 100,000 — entirely below step 1: zero trinnskatt."""
        assert _apply_trinnskatt(100_000.0) == 0.0

    def test_at_step1_threshold(self):
        """Exactly NOK 217,400 — still zero trinnskatt (threshold is exclusive lower bound)."""
        # Income up to but not exceeding the threshold → 0
        assert _apply_trinnskatt(217_400.0) == pytest.approx(0.0, abs=0.01)

    def test_just_above_step1(self):
        """NOK 217,401 — one krone into step 1 at 1.7 %."""
        t = _apply_trinnskatt(217_401.0)
        assert t == pytest.approx(1.0 * 0.017, abs=0.01)

    def test_spans_step1_and_step2(self):
        """NOK 350,000 — spans steps 1 (1.7 %) and 2 (4.0 %)."""
        expected = (
            (306_050.0 - 217_400.0) * 0.017    # step 1 band
            + (350_000.0 - 306_050.0) * 0.040  # step 2 band
        )
        assert _apply_trinnskatt(350_000.0) == pytest.approx(expected, abs=0.01)

    def test_spans_first_three_steps(self):
        """NOK 800,000 — spans steps 1 through 3."""
        expected = (
            (306_050.0 - 217_400.0) * 0.017
            + (697_150.0 - 306_050.0) * 0.040
            + (800_000.0 - 697_150.0) * 0.137
        )
        assert _apply_trinnskatt(800_000.0) == pytest.approx(expected, abs=0.01)

    def test_spans_all_five_steps(self):
        """NOK 2,000,000 — spans all five trinnskatt steps."""
        expected = (
            (306_050.0  - 217_400.0)   * 0.017
            + (697_150.0  - 306_050.0) * 0.040
            + (942_400.0  - 697_150.0) * 0.137
            + (1_410_750.0 - 942_400.0) * 0.167
            + (2_000_000.0 - 1_410_750.0) * 0.177
        )
        assert _apply_trinnskatt(2_000_000.0) == pytest.approx(expected, abs=0.01)


# ─────────────────────────────────────────────────────────────────────────────
# 8. Breakdown helper — field presence and internal consistency
# ─────────────────────────────────────────────────────────────────────────────

class TestBreakdown:

    def test_required_fields_present(self):
        required = {
            "gross_monthly_eur", "gross_annual_nok", "income_type",
            "trygdeavgift_annual_nok", "trygdeavgift_monthly_eur",
            "trinnskatt_annual_nok", "trinnskatt_monthly_eur",
            "minstefradrag_nok", "personfradrag_nok", "alm_inntekt_nok",
            "general_tax_annual_nok", "general_tax_monthly_eur",
            "net_monthly_eur", "effective_rate_pct",
        }
        b = breakdown(3000.0)
        assert required.issubset(b.keys())

    def test_breakdown_net_matches_compute(self):
        """breakdown().net_monthly_eur must equal compute_net_monthly()."""
        gross = 3000.0
        b = breakdown(gross, "EmployeeSalary")
        expected = compute_net_monthly(gross, "EmployeeSalary", 1.0)
        assert b["net_monthly_eur"] == expected

    def test_breakdown_se_net_matches_compute(self):
        gross = 4000.0
        b = breakdown(gross, "SelfEmployedIncome")
        expected = compute_net_monthly(gross, "SelfEmployedIncome", 1.0)
        assert b["net_monthly_eur"] == expected

    def test_minstefradrag_capped_at_high_income(self):
        """At EUR 8,000/month, minstefradrag must hit the NOK 92,000 cap."""
        b = breakdown(8000.0, "EmployeeSalary")
        assert b["minstefradrag_nok"] == 92_000.0

    def test_minstefradrag_below_cap_at_low_income(self):
        """At EUR 1,400/month, minstefradrag (46 % × NOK 189,000 = NOK 86,940) stays below the cap.
        Note: EUR 1,500/month already exceeds the cap (NOK 93,150 > 92,000), so 1,400 is used."""
        b = breakdown(1400.0, "EmployeeSalary")
        annual_nok = 1400.0 * 11.25 * 12
        expected   = annual_nok * 0.46
        assert b["minstefradrag_nok"] < 92_000.0
        assert abs(b["minstefradrag_nok"] - expected) < 1.0

    def test_se_minstefradrag_is_zero(self):
        """Self-employed receive no minstefradrag on næringsinntekt."""
        b = breakdown(3000.0, "SelfEmployedIncome")
        assert b["minstefradrag_nok"] == 0.0

    def test_trygdeavgift_rate_employee(self):
        """Employee trygdeavgift rate should approximate 7.7 % when above threshold."""
        gross = 5000.0
        b = breakdown(gross, "EmployeeSalary")
        annual_nok = gross * 11.25 * 12
        implied_rate = b["trygdeavgift_annual_nok"] / annual_nok
        assert abs(implied_rate - 0.077) < 0.001

    def test_zero_gross_returns_zeros(self):
        b = breakdown(0.0, "EmployeeSalary")
        assert b["net_monthly_eur"] == 0.0
        assert b["trygdeavgift_annual_nok"] == 0.0
        assert b["trinnskatt_annual_nok"] == 0.0


# ─────────────────────────────────────────────────────────────────────────────
# 9. Golden values — deterministic regression anchors
# ─────────────────────────────────────────────────────────────────────────────

class TestGoldenValues:
    """
    Exact expected outputs computed from the 2025 Norwegian tax parameters at
    EUR/NOK = 11.25.  These must remain stable across all future refactors.

    Derivation:
        annual_nok = gross_eur * 12 * 11.25
        trygdeavgift = min(rate*annual, 0.25*(annual-99650)) or 0 if below threshold
        trinnskatt   = sum of each step band
        minstefradrag = min(0.46*annual, 92000) [employees; 0 for SE]
        alm_inntekt  = max(0, annual - minstefradrag - 108550)
        general_tax  = alm_inntekt * 0.22
        net_monthly_eur = round((annual - tryg - trinn - gen) / 12 / 11.25, 2)
    """

    # ── EmployeeSalary ────────────────────────────────────────────────────────

    def test_employee_1500_golden(self):
        """EUR 1,500 gross/month → EUR 1,381.32 net."""
        net = compute_net_monthly(1500.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(1381.32, abs=0.02)

    def test_employee_2500_golden(self):
        """EUR 2,500 gross/month → EUR 2,063.84 net."""
        net = compute_net_monthly(2500.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(2063.84, abs=0.02)

    def test_employee_3000_golden(self):
        """EUR 3,000 gross/month → EUR 2,395.34 net."""
        net = compute_net_monthly(3000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(2395.34, abs=0.02)

    def test_employee_5000_golden(self):
        """EUR 5,000 gross/month → EUR 3,721.34 net (step-2 trinnskatt territory)."""
        net = compute_net_monthly(5000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(3721.34, abs=0.02)

    def test_employee_8000_golden(self):
        """EUR 8,000 gross/month → EUR 5,404.68 net (step-3 trinnskatt territory)."""
        net = compute_net_monthly(8000.0, "EmployeeSalary", 1.0)
        assert net == pytest.approx(5404.68, abs=0.02)

    # ── CivilServant (identical to EmployeeSalary) ────────────────────────────

    def test_civil_servant_2500_golden(self):
        """EUR 2,500 gross/month → EUR 2,063.84 net (same as employee)."""
        net = compute_net_monthly(2500.0, "CivilServant", 1.0)
        assert net == pytest.approx(2063.84, abs=0.02)

    def test_civil_servant_5000_golden(self):
        net = compute_net_monthly(5000.0, "CivilServant", 1.0)
        assert net == pytest.approx(3721.34, abs=0.02)

    # ── SelfEmployedIncome ────────────────────────────────────────────────────

    def test_se_1500_golden(self):
        """EUR 1,500 gross/month → EUR 1,183.40 net."""
        net = compute_net_monthly(1500.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(1183.40, abs=0.02)

    def test_se_3000_golden(self):
        """EUR 3,000 gross/month → EUR 2,149.41 net."""
        net = compute_net_monthly(3000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(2149.41, abs=0.02)

    def test_se_5000_golden(self):
        """EUR 5,000 gross/month → EUR 3,411.41 net."""
        net = compute_net_monthly(5000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(3411.41, abs=0.02)

    def test_se_8000_golden(self):
        """EUR 8,000 gross/month → EUR 4,998.75 net."""
        net = compute_net_monthly(8000.0, "SelfEmployedIncome", 1.0)
        assert net == pytest.approx(4998.75, abs=0.02)


# ─────────────────────────────────────────────────────────────────────────────
# 10. SE net < Employee net at same gross
# ─────────────────────────────────────────────────────────────────────────────

class TestSEvsEmployee:
    """
    Self-employed pay higher trygdeavgift (10.9 % vs 7.7 %) and lose the
    minstefradrag, so net income must be materially lower than for an employee
    at the same gross level (above the trygdeavgift threshold).
    """

    def test_se_lower_than_employee_2500(self):
        emp = compute_net_monthly(2500.0, "EmployeeSalary", 1.0)
        se  = compute_net_monthly(2500.0, "SelfEmployedIncome", 1.0)
        assert se < emp, f"SE net {se} should be < employee net {emp} at EUR 2,500"

    def test_se_lower_than_employee_4000(self):
        emp = compute_net_monthly(4000.0, "EmployeeSalary", 1.0)
        se  = compute_net_monthly(4000.0, "SelfEmployedIncome", 1.0)
        assert se < emp

    def test_se_lower_than_employee_6000(self):
        emp = compute_net_monthly(6000.0, "EmployeeSalary", 1.0)
        se  = compute_net_monthly(6000.0, "SelfEmployedIncome", 1.0)
        assert se < emp


# ─────────────────────────────────────────────────────────────────────────────
# 11. Employer social contribution rate
# ─────────────────────────────────────────────────────────────────────────────

class TestEmployerRate:
    """
    Zone I arbeidsgiveravgift = 14.1 % for employees and civil servants.
    Self-employed pay 0 % (no employer above them; higher trygdeavgift compensates).
    """

    def test_employee_rate(self):
        rate = get_employer_social_contribution_rate("EmployeeSalary")
        assert rate == pytest.approx(0.141, abs=1e-6)

    def test_civil_servant_rate(self):
        rate = get_employer_social_contribution_rate("CivilServant")
        assert rate == pytest.approx(0.141, abs=1e-6)

    def test_se_rate_is_zero(self):
        rate = get_employer_social_contribution_rate("SelfEmployedIncome")
        assert rate == 0.0

    def test_case_insensitive_employee(self):
        assert get_employer_social_contribution_rate("employeesalary") == pytest.approx(0.141)

    def test_case_insensitive_se(self):
        assert get_employer_social_contribution_rate("SELFEMPLOYEDINCOME") == 0.0