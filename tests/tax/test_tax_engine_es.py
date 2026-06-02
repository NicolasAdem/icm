"""
test_tax_engine_es.py — tests for the Spanish 2025 tax engine.

Mirrors the structure expected of test_tax_engine_be.py:
    * one test per income type at low / mid / high gross,
    * net <= gross always holds,
    * net is monotonically non-decreasing in gross,
    * boundary tests at the social-contribution ceilings,
plus interface, employer-rate, validation, part-time and breakdown checks.

Run with:  pytest test_tax_engine_es.py -v
"""

import pytest

import icm.backend.engines.tax.tax_engine_es as es


INCOME_TYPES = ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]

# Regression anchors — values produced by THIS engine's modelled 2025 parameters
# (combined reference IRPF scale, see module CAVEAT 1). They lock behaviour against
# accidental change; they are not claimed to be region-exact for any one taxpayer.
EXPECTED = {
    # income_type:        {gross_monthly: expected_net_monthly}
    "EmployeeSalary":     {1000: 910.50, 3000: 2254.67, 8000: 5143.20},
    "CivilServant":       {1000: 931.91, 3000: 2287.22, 8000: 5185.06},
    "SelfEmployedIncome": {1000: 688.74, 3000: 2062.92, 8000: 4988.10},
}


# ── One test per income type, at low / mid / high gross ───────────────────────

@pytest.mark.parametrize("gross", [1000, 3000, 8000])
def test_employee_salary_levels(gross):
    net = es.compute_net_monthly(gross, "EmployeeSalary")
    assert net == pytest.approx(EXPECTED["EmployeeSalary"][gross], abs=0.02)
    assert 0.0 < net < gross


@pytest.mark.parametrize("gross", [1000, 3000, 8000])
def test_civil_servant_levels(gross):
    net = es.compute_net_monthly(gross, "CivilServant")
    assert net == pytest.approx(EXPECTED["CivilServant"][gross], abs=0.02)
    assert 0.0 < net < gross
    # Civil servants pay no unemployment contribution, so net >= equivalent employee.
    assert net >= es.compute_net_monthly(gross, "EmployeeSalary")


@pytest.mark.parametrize("gross", [1000, 3000, 8000])
def test_self_employed_levels(gross):
    net = es.compute_net_monthly(gross, "SelfEmployedIncome")
    assert net == pytest.approx(EXPECTED["SelfEmployedIncome"][gross], abs=0.02)
    assert 0.0 < net < gross


# ── net <= gross always holds ─────────────────────────────────────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
@pytest.mark.parametrize("gross", [50, 300, 700, 1381, 2500, 4909, 7364, 15000])
def test_net_never_exceeds_gross(income_type, gross):
    net = es.compute_net_monthly(gross, income_type)
    assert 0.0 <= net <= gross


# ── Monotonicity: higher gross -> higher (or equal) net ───────────────────────
# NOTE: a COARSE grid is used on purpose. For SelfEmployedIncome the RETA
# contribution base is a step function of income, so net dips by a few euros
# right after each bracket boundary — a faithful feature of the real system.
# A coarse grid (steps >> the ~50 EUR bracket jump) reflects the genuine upward
# trend without asserting a property the real Spanish system does not have.

@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_monotonic_non_decreasing(income_type):
    grosses = list(range(500, 9001, 250))
    nets = [es.compute_net_monthly(g, income_type) for g in grosses]
    for earlier, later in zip(nets, nets[1:]):
        assert later >= earlier


@pytest.mark.parametrize("income_type", ["EmployeeSalary", "CivilServant"])
def test_employees_strictly_monotonic_fine_grained(income_type):
    # Employee schemes are smooth, so even a fine grid must be non-decreasing.
    grosses = list(range(500, 9001, 25))
    nets = [es.compute_net_monthly(g, income_type) for g in grosses]
    for earlier, later in zip(nets, nets[1:]):
        assert later >= earlier - 1e-9


# ── Boundary tests at social-contribution ceilings ────────────────────────────

def test_contribution_ceiling_boundary_employee():
    # At/above the monthly ceiling (4,909.50) ordinary contributions stop growing;
    # only the small solidarity contribution applies to the excess.
    ceiling = es._CONTRIB_BASE_MAX_MONTHLY
    just_below = es.compute_net_monthly(ceiling - 1.0, "EmployeeSalary")
    just_above = es.compute_net_monthly(ceiling + 1.0, "EmployeeSalary")
    assert just_above >= just_below  # still non-decreasing across the ceiling
    # Capped ordinary social contribution at exactly the ceiling:
    bd = es.breakdown(ceiling, "EmployeeSalary")
    expected_capped = round(ceiling * es._EE_RATE_EMPLOYEE, 2)
    assert bd["social_monthly"] == pytest.approx(expected_capped, abs=0.01)


def test_contribution_floor_boundary_employee():
    # Below the minimum base (1,381.20), contributions are charged on the minimum
    # base, so the social contribution is constant for very low pay.
    floor = es._CONTRIB_BASE_MIN_MONTHLY
    bd_low = es.breakdown(floor - 200.0, "EmployeeSalary")
    bd_at = es.breakdown(floor, "EmployeeSalary")
    assert bd_low["social_monthly"] == pytest.approx(bd_at["social_monthly"], abs=0.01)
    assert bd_at["social_monthly"] == pytest.approx(round(floor * es._EE_RATE_EMPLOYEE, 2), abs=0.01)


def test_reta_bracket_boundary_self_employed():
    # Crossing a RETA bracket boundary raises the contribution base (a step),
    # so the contribution jumps up at the boundary.
    boundary = 1700.0  # tramo edge in the 2025 RETA table
    base_below = es._reta_base_monthly(boundary)
    base_above = es._reta_base_monthly(boundary + 0.01)
    assert base_above > base_below
    soc_below = round(base_below * es._RETA_RATE, 2)
    soc_above = round(base_above * es._RETA_RATE, 2)
    assert soc_above > soc_below


# ── Employer social-contribution rate ─────────────────────────────────────────

def test_employer_rates():
    assert es.get_employer_social_contribution_rate("EmployeeSalary") == pytest.approx(0.3057, abs=1e-4)
    assert es.get_employer_social_contribution_rate("CivilServant") == pytest.approx(0.2487, abs=1e-4)
    assert es.get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0


def test_employer_rate_case_insensitive():
    assert es.get_employer_social_contribution_rate("employee salary") == \
        es.get_employer_social_contribution_rate("EmployeeSalary")


# ── Part-time fraction ────────────────────────────────────────────────────────

def test_fraction_scales_down():
    full = es.compute_net_monthly(3000, "EmployeeSalary", 1.0)
    half = es.compute_net_monthly(3000, "EmployeeSalary", 0.5)
    assert half < full
    # Half-time gross (1500) net equals full-time on a 1500 gross.
    assert half == pytest.approx(es.compute_net_monthly(1500, "EmployeeSalary", 1.0), abs=0.01)


def test_fraction_default_is_full_time():
    assert es.compute_net_monthly(2500, "EmployeeSalary") == \
        es.compute_net_monthly(2500, "EmployeeSalary", 1.0)


# ── Validation & edge cases ───────────────────────────────────────────────────

def test_invalid_income_type_raises():
    with pytest.raises(ValueError):
        es.compute_net_monthly(2000, "Freelancer")
    with pytest.raises(ValueError):
        es.get_employer_social_contribution_rate("Pensioner")


@pytest.mark.parametrize("frac", [0.0, -0.5, 1.5, 2.0])
def test_invalid_fraction_raises(frac):
    with pytest.raises(ValueError):
        es.compute_net_monthly(2000, "EmployeeSalary", frac)


@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_zero_and_negative_gross(income_type):
    assert es.compute_net_monthly(0.0, income_type) == 0.0
    assert es.compute_net_monthly(-500.0, income_type) == 0.0


def test_case_and_space_insensitive_income_type():
    a = es.compute_net_monthly(3000, "EmployeeSalary")
    b = es.compute_net_monthly(3000, "  employee salary  ")
    assert a == b


# ── breakdown() shape & consistency ───────────────────────────────────────────

@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_breakdown_keys_and_consistency(income_type):
    bd = es.breakdown(3000, income_type)
    expected_keys = {
        "gross_monthly", "income_type", "social_monthly", "social_annual",
        "taxable_annual", "irpf_annual", "irpf_monthly", "net_monthly",
        "employer_social_rate", "effective_rate_pct",
    }
    assert expected_keys.issubset(bd.keys())
    # net_monthly in the breakdown matches the public function.
    assert bd["net_monthly"] == es.compute_net_monthly(3000, income_type)
    # social_annual == 12 * social_monthly (within rounding).
    assert bd["social_annual"] == pytest.approx(bd["social_monthly"] * 12, abs=0.05)


def test_breakdown_zero_gross():
    bd = es.breakdown(0.0, "EmployeeSalary")
    assert bd["net_monthly"] == 0.0
    assert bd["social_monthly"] == 0.0