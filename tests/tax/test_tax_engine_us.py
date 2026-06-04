"""
test_tax_engine_us.py — tests for the US federal tax engine (TY2025).

Mirrors the structure of test_tax_engine_be.py:
  * one test per income type at low / mid / high gross,
  * net never exceeds gross,
  * monotonic non-decreasing net as gross rises,
  * boundary tests at each social-contribution ceiling,
  * employer-rate and input-validation tests.

All assertions are FEDERAL ONLY (no state tax modelled).

Run:  pytest tests/tax/test_tax_engine_us.py -q
"""

import importlib

import pytest

us = importlib.import_module("backend.engines.tax.tax_engine_us")

INCOME_TYPES = ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]

# Annual ceilings expressed as monthly gross (annual / 12).
SS_WAGE_BASE_MONTHLY = 176_100.0 / 12        # ≈ 14_675.00  (OASDI cap)
ADDL_MEDICARE_MONTHLY = 200_000.0 / 12       # ≈ 16_666.67  (Additional Medicare)


# ── Per-income-type sanity at low / mid / high gross ─────────────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
@pytest.mark.parametrize("gross", [2_000.0, 6_000.0, 25_000.0])
def test_net_is_positive_and_below_gross(income_type, gross):
    net = us.compute_net_monthly(gross, income_type)
    assert 0.0 < net < gross


def test_low_income_employee_keeps_most_of_pay():
    # $2,000/mo single: below standard deduction annually only partially, low bracket.
    net = us.compute_net_monthly(2_000.0, "EmployeeSalary")
    # Federal+FICA only; should retain well over 80% at this level.
    assert net > 1_600.0


def test_mid_income_self_employed_pays_more_than_employee():
    # SE bears both halves of FICA, so net < employee net at the same gross.
    g = 6_000.0
    assert (
        us.compute_net_monthly(g, "SelfEmployedIncome")
        < us.compute_net_monthly(g, "EmployeeSalary")
    )


def test_civil_servant_differs_from_employee_by_fers_only():
    # Federal income tax identical; civil servant pays an extra 4.4% FERS-FRAE.
    g = 5_000.0
    emp = us.compute_net_monthly(g, "EmployeeSalary")
    cs = us.compute_net_monthly(g, "CivilServant")
    # The gap should equal ~4.4% of gross (the after-tax FERS contribution).
    assert cs < emp
    assert abs((emp - cs) - g * 0.044) < 0.05


def test_high_income_top_bracket_employee():
    # $60,000/mo = $720,000/yr crosses into the 37% bracket; effective rate high
    # but well under any 35%-of-gross net floor concept (federal+FICA only).
    b = us.breakdown(60_000.0, "EmployeeSalary")
    assert b["income_tax_annual"] > 0
    assert 30.0 < b["effective_rate_pct"] < 40.0


# ── net ≤ gross always holds ─────────────────────────────────────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
@pytest.mark.parametrize("gross", [1.0, 1_000.0, 4_000.0, 14_675.0, 16_667.0, 50_000.0, 250_000.0])
def test_net_never_exceeds_gross(income_type, gross):
    assert us.compute_net_monthly(gross, income_type) <= gross


# ── Monotonicity: higher gross → higher (or equal) net ───────────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_monotonic_non_decreasing(income_type):
    grosses = [0, 500, 1_000, 2_500, 5_000, 10_000, 14_675, 16_667,
               20_000, 50_000, 100_000, 300_000]
    nets = [us.compute_net_monthly(float(g), income_type) for g in grosses]
    for a, b in zip(nets, nets[1:]):
        assert b >= a, f"net decreased for {income_type}: {a} -> {b}"


# ── Boundary tests at each social-contribution ceiling ───────────────────────

@pytest.mark.parametrize("income_type", ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
def test_no_discontinuity_at_ss_wage_base(income_type):
    # Crossing the $176,100 OASDI cap: marginal social burden should DROP
    # (OASDI stops), so a dollar just above the cap yields at least as much net
    # as a dollar just below — net stays monotonic and continuous-ish.
    just_below = us.compute_net_monthly(SS_WAGE_BASE_MONTHLY - 50, income_type)
    just_above = us.compute_net_monthly(SS_WAGE_BASE_MONTHLY + 50, income_type)
    assert just_above >= just_below
    # And the jump should not be wild (no step discontinuity > the gross delta).
    assert (just_above - just_below) <= 100.0 + 1e-6


def test_employee_ss_caps_at_wage_base():
    # Employee OASDI should be capped: social_annual minus Medicare components
    # cannot exceed 6.2% × wage base = $10,918.20.
    b = us.breakdown(30_000.0, "EmployeeSalary")  # $360k/yr, well above cap
    # social_annual = OASDI(capped) + Medicare(all) + AddlMedicare(>200k)
    oasdi_max = 176_100.0 * 0.062
    medicare = 360_000.0 * 0.0145
    addl = (360_000.0 - 200_000.0) * 0.009
    expected = oasdi_max + medicare + addl
    assert abs(b["social_annual"] - expected) < 1.0


@pytest.mark.parametrize("income_type", ["EmployeeSalary", "SelfEmployedIncome"])
def test_additional_medicare_kicks_in_above_threshold(income_type):
    # Net effective rate must be strictly higher above the $200k threshold than
    # below it (Additional Medicare 0.9% applies on top), for the same engine.
    below = us.breakdown(ADDL_MEDICARE_MONTHLY - 1_000, income_type)["effective_rate_pct"]
    above = us.breakdown(ADDL_MEDICARE_MONTHLY + 5_000, income_type)["effective_rate_pct"]
    assert above > below


# ── Self-employed structure ──────────────────────────────────────────────────

def test_self_employed_half_se_tax_is_deductible():
    b = us.breakdown(8_000.0, "SelfEmployedIncome")
    # A positive pre-tax deduction (½ SE tax) must reduce taxable income.
    assert b["pre_tax_deduction_annual"] > 0
    assert b["taxable_annual"] < 8_000.0 * 12 - us._STANDARD_DEDUCTION_SINGLE + 1e-6


def test_self_employed_owes_se_tax_even_below_standard_deduction():
    # $1,000/mo = $12,000/yr < standard deduction → $0 income tax, but SE tax
    # is still owed (SECA does not use the income-tax standard deduction).
    b = us.breakdown(1_000.0, "SelfEmployedIncome")
    assert b["income_tax_annual"] == 0.0
    assert b["social_annual"] > 0.0


# ── Employer social contribution rate ────────────────────────────────────────

def test_employer_rate_employee_is_fica():
    assert us.get_employer_social_contribution_rate("EmployeeSalary") == pytest.approx(0.0765)


def test_employer_rate_civil_servant_includes_fers_agency():
    assert us.get_employer_social_contribution_rate("CivilServant") == pytest.approx(0.2425)


def test_employer_rate_self_employed_is_zero():
    assert us.get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0


def test_employer_rate_case_insensitive():
    assert (
        us.get_employer_social_contribution_rate("employee salary")
        == us.get_employer_social_contribution_rate("EmployeeSalary")
    )


# ── Part-time fraction ───────────────────────────────────────────────────────

def test_fraction_scales_gross():
    full = us.compute_net_monthly(10_000.0, "EmployeeSalary", fraction=1.0)
    half = us.compute_net_monthly(10_000.0, "EmployeeSalary", fraction=0.5)
    quarter = us.compute_net_monthly(10_000.0, "EmployeeSalary", fraction=0.25)
    # Lower fraction → lower net; and 0.5 fraction == full-time at half gross.
    assert quarter < half < full
    assert half == pytest.approx(us.compute_net_monthly(5_000.0, "EmployeeSalary"))


def test_fraction_default_is_full_time():
    assert (
        us.compute_net_monthly(7_000.0, "CivilServant")
        == us.compute_net_monthly(7_000.0, "CivilServant", fraction=1.0)
    )


# ── Edge cases & validation ──────────────────────────────────────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
@pytest.mark.parametrize("gross", [0.0, -100.0])
def test_zero_or_negative_gross_returns_zero(income_type, gross):
    assert us.compute_net_monthly(gross, income_type) == 0.0


def test_unsupported_income_type_raises():
    with pytest.raises(ValueError):
        us.compute_net_monthly(5_000.0, "CapitalGains")
    with pytest.raises(ValueError):
        us.get_employer_social_contribution_rate("Pension")


def test_breakdown_keys_present():
    b = us.breakdown(5_000.0, "EmployeeSalary")
    for key in (
        "gross_monthly", "income_type", "filing_status",
        "social_monthly", "social_annual", "retirement_extra_monthly",
        "pre_tax_deduction_annual", "standard_deduction", "taxable_annual",
        "income_tax_annual", "income_tax_monthly", "net_monthly",
        "effective_rate_pct", "scope_note",
    ):
        assert key in b
    assert b["net_monthly"] == us.compute_net_monthly(5_000.0, "EmployeeSalary")


# ── Anchored regression values (federal, single, TY2025) ─────────────────────
# Hand-computed and pinned so future edits that change the numbers are caught.

def test_regression_employee_5000():
    # $60,000/yr single: FICA 4,590 + fed income tax 5,071.50 → net/mo 4,194.88
    assert us.compute_net_monthly(5_000.0, "EmployeeSalary") == pytest.approx(4_194.88, abs=0.02)


def test_regression_self_employed_5000():
    # $60,000/yr SE profit → net/mo 3,913.29
    assert us.compute_net_monthly(5_000.0, "SelfEmployedIncome") == pytest.approx(3_913.29, abs=0.02)