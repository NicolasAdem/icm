"""
test_tax_engine_br.py — tests for the Brazilian tax engine (tax year 2025).

Mirrors the structure of test_tax_engine_be.py:
    * one test per income type at low / mid / high gross
    * net ≤ gross always holds
    * monotonic non-decreasing (higher gross → higher net)
    * boundary tests at the INSS / RPPS contribution ceilings
    * employer-rate contract tests

All amounts are in BRL/month (the engine is BRL-native — no FX).
"""

import math

import pytest

from backend.engines.tax import tax_engine_br as br

INCOME_TYPES = ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]

# Reference anchors from official 2025 sources.
MIN_WAGE = 1_518.00          # Decreto nº 12.342/2024
INSS_CEILING = 8_157.41      # Portaria MPS/MF nº 6/2025
INSS_MAX_CONTRIB = 951.62    # published maximum employee contribution
RPPS_TOP_BAND_EDGE = 54_480.97


# ── Basic validity: net is a positive float, 0 ≤ net ≤ gross ──────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
@pytest.mark.parametrize("gross", [1_500.0, 3_500.0, 9_000.0])
def test_returns_float_in_range(income_type, gross):
    net = br.compute_net_monthly(gross, income_type)
    assert isinstance(net, float)
    assert 0.0 <= net <= gross


# ── One test per income type at low / mid / high gross ────────────────────────

@pytest.mark.parametrize("gross", [1_600.0, 4_000.0, 12_000.0])
def test_employee_salary(gross):
    net = br.compute_net_monthly(gross, "EmployeeSalary")
    # Employee pays INSS (capped) + IRRF; net must sit strictly below gross
    # for any taxable income above the IRRF/INSS exemption floor.
    assert 0.0 < net < gross


@pytest.mark.parametrize("gross", [1_600.0, 4_000.0, 12_000.0])
def test_civil_servant(gross):
    net = br.compute_net_monthly(gross, "CivilServant")
    assert 0.0 < net < gross


@pytest.mark.parametrize("gross", [1_600.0, 4_000.0, 12_000.0])
def test_self_employed(gross):
    net = br.compute_net_monthly(gross, "SelfEmployedIncome")
    assert 0.0 < net < gross


# ── Net ≤ gross always holds (broad sweep) ────────────────────────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
@pytest.mark.parametrize("gross", [500, 1_518, 2_500, 5_000, 8_157.41, 15_000, 60_000])
def test_net_never_exceeds_gross(income_type, gross):
    net = br.compute_net_monthly(float(gross), income_type)
    assert net <= gross
    assert net >= 0.0


# ── Monotonicity: higher gross → higher (or equal) net ────────────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_monotonic_non_decreasing(income_type):
    grosses = [1_518, 2_000, 2_800, 3_500, 4_200, 5_000, 8_000,
               8_157.41, 9_000, 14_000, 28_000, 55_000]
    nets = [br.compute_net_monthly(float(g), income_type) for g in grosses]
    for earlier, later in zip(nets, nets[1:]):
        assert later >= earlier, f"net decreased for {income_type}: {nets}"


# ── Boundary tests at the social-contribution ceilings ────────────────────────

def test_inss_ceiling_caps_employee_contribution():
    """Employee INSS is flat at the published maximum at and above the teto."""
    at = br.breakdown(INSS_CEILING, "EmployeeSalary")["social_contribution"]
    above = br.breakdown(INSS_CEILING + 5_000, "EmployeeSalary")["social_contribution"]
    assert at == pytest.approx(INSS_MAX_CONTRIB, abs=0.01)
    assert above == pytest.approx(INSS_MAX_CONTRIB, abs=0.01)


def test_self_employed_base_floored_and_capped():
    """SE 20% contribution: floored at 1 min wage, capped at the teto base."""
    low = br.breakdown(800.0, "SelfEmployedIncome")["social_contribution"]
    high = br.breakdown(20_000.0, "SelfEmployedIncome")["social_contribution"]
    assert low == pytest.approx(round(MIN_WAGE * 0.20, 2), abs=0.01)      # 303.60
    assert high == pytest.approx(round(INSS_CEILING * 0.20, 2), abs=0.01)  # 1631.48


def test_rpps_progressive_above_inss_ceiling():
    """RPPS keeps rising past the INSS teto (extra bands), unlike employee INSS."""
    below = br.breakdown(8_000.0, "CivilServant")["social_contribution"]
    above = br.breakdown(30_000.0, "CivilServant")["social_contribution"]
    assert above > below
    # At/above the top band edge the marginal rate is 22% — contribution keeps climbing.
    top1 = br.breakdown(RPPS_TOP_BAND_EDGE, "CivilServant")["social_contribution"]
    top2 = br.breakdown(RPPS_TOP_BAND_EDGE + 10_000, "CivilServant")["social_contribution"]
    assert top2 > top1


# ── Employer social contribution rate contract ───────────────────────────────

def test_employer_rate_employee():
    # CPP 20% + RAT·FAP 2% + terceiros 5.8% = 27.8%
    assert br.get_employer_social_contribution_rate("EmployeeSalary") == pytest.approx(0.278)


def test_employer_rate_self_employed_is_zero():
    assert br.get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0


def test_employer_rate_civil_servant_is_nan_by_design():
    # The União pays 2× the servant's progressive contribution — not a flat rate.
    rate = br.get_employer_social_contribution_rate("CivilServant")
    assert math.isnan(rate)


def test_civil_servant_employer_amount_is_double_employee_rpps():
    gross = 12_000.0
    own = br.breakdown(gross, "CivilServant")["social_contribution"]
    employer = br.civil_servant_employer_contribution_monthly(gross)
    assert employer == pytest.approx(round(own * 2.0, 2), abs=0.01)


# ── fraction (part-time) handling ─────────────────────────────────────────────

def test_fraction_scales_gross():
    full = br.compute_net_monthly(8_000.0, "EmployeeSalary", fraction=1.0)
    half = br.compute_net_monthly(8_000.0, "EmployeeSalary", fraction=0.5)
    quarter_gross = br.compute_net_monthly(4_000.0, "EmployeeSalary", fraction=1.0)
    # fraction 0.5 of 8000 must equal full-time on 4000
    assert half == pytest.approx(quarter_gross, abs=0.01)
    assert half < full


@pytest.mark.parametrize("bad_fraction", [0.0, -0.5, 1.5, 2.0])
def test_invalid_fraction_raises(bad_fraction):
    with pytest.raises(ValueError):
        br.compute_net_monthly(5_000.0, "EmployeeSalary", fraction=bad_fraction)


# ── Edge cases & input validation ─────────────────────────────────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_zero_and_negative_gross_returns_zero(income_type):
    assert br.compute_net_monthly(0.0, income_type) == 0.0
    assert br.compute_net_monthly(-1_000.0, income_type) == 0.0


def test_unsupported_income_type_raises():
    with pytest.raises(ValueError):
        br.compute_net_monthly(5_000.0, "Pensioner")
    with pytest.raises(ValueError):
        br.get_employer_social_contribution_rate("Pensioner")


def test_income_type_case_insensitive():
    a = br.compute_net_monthly(5_000.0, "employeesalary")
    b = br.compute_net_monthly(5_000.0, "EMPLOYEE SALARY")
    c = br.compute_net_monthly(5_000.0, "EmployeeSalary")
    assert a == b == c


# ── Low-income exemption: gross at two minimum wages owes ~no IRRF ────────────

def test_low_income_irrf_exempt():
    """At R$ 3.036 (≈2× min wage) the May–Dec 2025 simplified deduction zeroes IRRF."""
    bd = br.breakdown(3_036.00, "EmployeeSalary")
    assert bd["irpf_monthly"] == pytest.approx(0.0, abs=0.01)


# ── breakdown structure ───────────────────────────────────────────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_breakdown_keys(income_type):
    bd = br.breakdown(6_000.0, income_type)
    for key in ("gross_monthly", "income_type", "currency",
                "social_contribution", "irpf_monthly", "net_monthly",
                "effective_rate_pct", "employer_social_rate"):
        assert key in bd
    assert bd["currency"] == "BRL"
    # net in the breakdown matches compute_net_monthly
    assert bd["net_monthly"] == pytest.approx(
        br.compute_net_monthly(6_000.0, income_type), abs=0.01
    )