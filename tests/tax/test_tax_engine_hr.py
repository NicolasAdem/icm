"""
test_tax_engine_hr.py — tests for the Croatian tax engine (tax year 2025).

Mirrors the structure of test_tax_engine_be.py:
    * one test per income type at low / mid / high gross
    * net never exceeds gross
    * net is monotonically non-decreasing in gross
    * boundary tests at each social-contribution ceiling / kink
plus engine-specific checks (Art. 21a relief, employer rates, validation).

Run with:  pytest tests/tax/test_tax_engine_hr.py -v
"""

import importlib

import pytest

hr = importlib.import_module("backend.engines.tax.tax_engine_hr")

INCOME_TYPES = ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]

# Gross levels (EUR/month) spanning the relevant regimes.
LOW, MID, HIGH = 970.0, 3_000.0, 12_000.0
PIT_THRESHOLD = hr._PIT_THRESHOLD_MONTHLY          # 5,000
PENSION_CAP = hr._PENSION_MAX_BASE_MONTHLY         # 10,788
SE_MIN_BASE = hr._SE_MIN_BASE_MONTHLY              # 1,168.70


# ── Per-income-type sanity at low / mid / high ────────────────────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
@pytest.mark.parametrize("gross", [LOW, MID, HIGH])
def test_net_is_positive_and_bounded(income_type, gross):
    net = hr.compute_net_monthly(gross, income_type)
    assert 0.0 <= net <= gross


def test_employee_mid_known_value():
    # gross 3000, Zagreb: pension 600, tax base 1800, PIT 414 → net 1986.
    assert hr.compute_net_monthly(3_000.0, "EmployeeSalary") == pytest.approx(1_986.0, abs=0.01)


def test_civil_servant_equals_employee():
    # Civil servants are taxed identically to private employees (Art. 21(6)).
    for gross in [LOW, MID, HIGH, 750.0, 5_000.0]:
        assert hr.compute_net_monthly(gross, "CivilServant") == \
               hr.compute_net_monthly(gross, "EmployeeSalary")


def test_self_employed_mid_known_value():
    # gross 3000: pension 600 + health 495 = 1095; tax base 1305; PIT 300.15 → 1604.85.
    assert hr.compute_net_monthly(3_000.0, "SelfEmployedIncome") == pytest.approx(1_604.85, abs=0.01)


def test_self_employed_pays_more_than_employee():
    # Self-employed bear the 16.5 % health themselves, so net is lower at equal gross.
    for gross in [MID, HIGH]:
        assert hr.compute_net_monthly(gross, "SelfEmployedIncome") < \
               hr.compute_net_monthly(gross, "EmployeeSalary")


# ── Universal invariants ──────────────────────────────────────────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_net_never_exceeds_gross(income_type):
    for gross in range(0, 20_001, 250):
        net = hr.compute_net_monthly(float(gross), income_type)
        assert net <= float(gross) + 1e-9


@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_monotonic_non_decreasing(income_type):
    prev = -1.0
    for gross in range(0, 20_001, 100):
        net = hr.compute_net_monthly(float(gross), income_type)
        assert net >= prev - 1e-9, f"net dropped at gross={gross} ({income_type})"
        prev = net


@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_zero_and_negative_gross_return_zero(income_type):
    assert hr.compute_net_monthly(0.0, income_type) == 0.0
    assert hr.compute_net_monthly(-500.0, income_type) == 0.0


# ── Boundary tests at ceilings and kinks ──────────────────────────────────────

@pytest.mark.parametrize("income_type", ["EmployeeSalary", "SelfEmployedIncome"])
def test_continuity_at_pension_cap(income_type):
    # Net must be continuous across the EUR 10,788 pension-base ceiling.
    eps = 0.01
    below = hr.compute_net_monthly(PENSION_CAP - eps, income_type)
    above = hr.compute_net_monthly(PENSION_CAP + eps, income_type)
    assert abs(above - below) < 1.0


def test_pension_capped_above_ceiling():
    # Above the ceiling, employee pension is frozen at 20 % × 10,788 = 2,157.60.
    b = hr.breakdown(15_000.0, "EmployeeSalary")
    assert b["pension_base"] == pytest.approx(PENSION_CAP, abs=0.01)
    assert b["social_monthly"] == pytest.approx(PENSION_CAP * 0.20, abs=0.01)


def test_continuity_at_pit_threshold():
    eps = 0.01
    below = hr.compute_net_monthly(PIT_THRESHOLD - eps, "EmployeeSalary")
    above = hr.compute_net_monthly(PIT_THRESHOLD + eps, "EmployeeSalary")
    assert abs(above - below) < 1.0


@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_continuity_at_art21a_kinks(income_type):
    # Pension relief has kinks at gross 700 and 1300; net must stay continuous.
    eps = 0.01
    for kink in (hr._PENSION_RELIEF_LOWER_GROSS, hr._PENSION_RELIEF_UPPER_GROSS):
        below = hr.compute_net_monthly(kink - eps, income_type)
        above = hr.compute_net_monthly(kink + eps, income_type)
        assert abs(above - below) < 1.0


def test_art21a_flat_relief_low_wage():
    # gross 700: pension base = 700 − 300 = 400 → pension 80.
    b = hr.breakdown(700.0, "EmployeeSalary")
    assert b["pension_base"] == pytest.approx(400.0, abs=0.01)
    assert b["social_monthly"] == pytest.approx(80.0, abs=0.01)


def test_se_minimum_base_floor():
    # Below the SE minimum base, contributions are computed on EUR 1,168.70.
    b = hr.breakdown(800.0, "SelfEmployedIncome")
    assert b["social_monthly"] == pytest.approx(SE_MIN_BASE * 0.365, abs=0.01)


# ── Employer social contribution rate ─────────────────────────────────────────

def test_employer_rate_employee_and_civil_servant():
    assert hr.get_employer_social_contribution_rate("EmployeeSalary") == pytest.approx(0.165)
    assert hr.get_employer_social_contribution_rate("CivilServant") == pytest.approx(0.165)


def test_employer_rate_self_employed_is_zero():
    assert hr.get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0


def test_employer_rate_case_insensitive():
    assert hr.get_employer_social_contribution_rate("employee salary") == pytest.approx(0.165)


# ── Part-time fraction ────────────────────────────────────────────────────────

def test_fraction_scales_gross():
    full = hr.breakdown(3_000.0, "EmployeeSalary")["gross_monthly"]
    half_net = hr.compute_net_monthly(3_000.0, "EmployeeSalary", fraction=0.5)
    direct_net = hr.compute_net_monthly(1_500.0, "EmployeeSalary")
    assert full == 3_000.0
    assert half_net == pytest.approx(direct_net, abs=0.01)


@pytest.mark.parametrize("bad", [0.0, -0.1, 1.5, 2.0])
def test_invalid_fraction_raises(bad):
    with pytest.raises(ValueError):
        hr.compute_net_monthly(3_000.0, "EmployeeSalary", fraction=bad)


# ── Input validation ──────────────────────────────────────────────────────────

@pytest.mark.parametrize("bad_type", ["Pensioner", "Freelance", "", "Capital"])
def test_unsupported_income_type_raises(bad_type):
    with pytest.raises(ValueError):
        hr.compute_net_monthly(3_000.0, bad_type)
    with pytest.raises(ValueError):
        hr.get_employer_social_contribution_rate(bad_type)


def test_income_type_case_and_space_insensitive():
    a = hr.compute_net_monthly(3_000.0, "employeesalary")
    b = hr.compute_net_monthly(3_000.0, "Employee Salary")
    c = hr.compute_net_monthly(3_000.0, "EMPLOYEESALARY")
    assert a == b == c


# ── Breakdown internal consistency ────────────────────────────────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
@pytest.mark.parametrize("gross", [LOW, MID, HIGH])
def test_breakdown_reconciles_with_net(income_type, gross):
    b = hr.breakdown(gross, income_type)
    assert b["net_monthly"] == hr.compute_net_monthly(gross, income_type)
    # gross − social − pit == net (within rounding)
    assert b["gross_monthly"] - b["social_monthly"] - b["pit_monthly"] == \
           pytest.approx(b["net_monthly"], abs=0.02)