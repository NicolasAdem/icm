"""
test_tax_engine_pk.py — tests for the Pakistan TY2025 (Finance Act 2024) engine.

All amounts are PKR (this engine is PKR-native; see tax_engine_pk module docstring).
Hand-computed expected values follow the ITO 2001 First Schedule slabs as amended
by the Finance Act 2024, plus the Section 4AB surcharge and EOBI (EOB Act 1976).
"""

import pytest

from backend.engines.tax import tax_engine_pk as pk


# ── shared figures ────────────────────────────────────────────────────────────
EOBI_MONTHLY = 370.0          # 1% x PKR 37,000 minimum wage, flat per month
INCOME_TYPES = ["EmployeeSalary", "CivilServant", "SelfEmployedIncome"]


# ══════════════════════════════════════════════════════════════════════════════
# Per-income-type spot checks at low / mid / high gross
# ══════════════════════════════════════════════════════════════════════════════

# ---- EmployeeSalary (private, EOBI applies) ----------------------------------

def test_employee_low_zero_rate_band():
    # 50,000/mo -> 600,000/yr -> exactly the top of the 0% band -> no income tax.
    # Net = gross - flat EOBI (370/mo).
    assert pk.compute_net_monthly(50_000, "EmployeeSalary") == pytest.approx(
        50_000 - EOBI_MONTHLY, abs=0.01
    )


def test_employee_mid():
    # 150,000/mo -> 1,800,000/yr.
    # Tax = 5%*600k + 15%*600k = 30,000 + 90,000 = 120,000/yr -> 10,000/mo.
    # Net = 150,000 - 10,000 - 370 = 139,630/mo.
    assert pk.compute_net_monthly(150_000, "EmployeeSalary") == pytest.approx(
        139_630.0, abs=0.01
    )


def test_employee_high():
    # 500,000/mo -> 6,000,000/yr. Tax = 700,000 + 35%*(6,000,000-4,100,000)
    #            = 700,000 + 665,000 = 1,365,000/yr. Below 10m -> no surcharge.
    # Net annual = 6,000,000 - 1,365,000 - 4,440 = 4,630,560 -> 385,880/mo.
    assert pk.compute_net_monthly(500_000, "EmployeeSalary") == pytest.approx(
        385_880.0, abs=0.01
    )


# ---- CivilServant (same slabs, NO EOBI) --------------------------------------

def test_civil_servant_low():
    # No income tax, and no EOBI for government servants -> net == gross.
    assert pk.compute_net_monthly(50_000, "CivilServant") == pytest.approx(
        50_000.0, abs=0.01
    )


def test_civil_servant_mid():
    # Same 120,000/yr tax as the employee, but no EOBI deduction.
    # Net = 150,000 - 10,000 = 140,000/mo.
    assert pk.compute_net_monthly(150_000, "CivilServant") == pytest.approx(
        140_000.0, abs=0.01
    )


def test_civil_servant_differs_from_employee_only_by_eobi():
    # The sole modelled difference between the two salaried types is the flat
    # EOBI deduction (370/mo), at every salary level.
    for g in (80_000, 150_000, 500_000, 900_000):
        emp = pk.compute_net_monthly(g, "EmployeeSalary")
        civ = pk.compute_net_monthly(g, "CivilServant")
        assert civ - emp == pytest.approx(EOBI_MONTHLY, abs=0.01)


# ---- SelfEmployedIncome (business slabs, no EOBI) ----------------------------

def test_self_employed_low():
    # 50,000/mo -> 600,000/yr -> 0% band, no tax, no mandatory social.
    assert pk.compute_net_monthly(50_000, "SelfEmployedIncome") == pytest.approx(
        50_000.0, abs=0.01
    )


def test_self_employed_mid():
    # 150,000/mo -> 1,800,000/yr business slabs.
    # Tax = 15%*600k + 20%*400k + 30%*200k = 90,000 + 80,000 + 60,000 = 230,000/yr.
    # Net annual = 1,570,000 -> 130,833.33/mo.
    assert pk.compute_net_monthly(150_000, "SelfEmployedIncome") == pytest.approx(
        130_833.33, abs=0.01
    )


def test_self_employed_high():
    # 500,000/mo -> 6,000,000/yr business.
    # Tax = 1,610,000 + 45%*(6,000,000-5,600,000) = 1,610,000 + 180,000 = 1,790,000/yr.
    # Net annual = 4,210,000 -> 350,833.33/mo.
    assert pk.compute_net_monthly(500_000, "SelfEmployedIncome") == pytest.approx(
        350_833.33, abs=0.01
    )


# ══════════════════════════════════════════════════════════════════════════════
# Invariants
# ══════════════════════════════════════════════════════════════════════════════

@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_net_never_exceeds_gross(income_type):
    for g in (1_000, 50_000, 100_000, 250_000, 500_000, 1_000_000, 5_000_000):
        net = pk.compute_net_monthly(g, income_type)
        assert net <= g + 1e-9, f"net>{g} gross for {income_type} at {g}"


@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_monotonic_non_decreasing_below_surcharge_cliff(income_type):
    # Higher gross -> higher (or equal) net, swept BELOW the PKR 10m/yr annual
    # taxable income point. We deliberately stop at 800,000/mo (= 9.6m/yr) so the
    # sweep never crosses the Section 4AB surcharge cliff (see the explicit cliff
    # test below, which documents the one place monotonicity genuinely breaks).
    prev = -1.0
    g = 20_000
    while g <= 800_000:
        net = pk.compute_net_monthly(g, income_type)
        assert net >= prev - 1e-6, f"non-monotonic for {income_type} at {g}"
        prev = net
        g += 20_000


# ══════════════════════════════════════════════════════════════════════════════
# Section 4AB surcharge boundary (PKR 10,000,000 annual taxable income)
# ══════════════════════════════════════════════════════════════════════════════

def test_surcharge_not_applied_at_or_below_threshold():
    # Annual taxable income of exactly 10,000,000 must NOT trigger the surcharge
    # (statute: applies where income *exceeds* 10m). 10,000,000 / 12 per month.
    monthly = 10_000_000 / 12
    net = pk.compute_net_monthly(monthly, "CivilServant")  # civil servant: no EOBI noise
    tax = pk._apply_pit_brackets(10_000_000, pk._PIT_BRACKETS_SALARIED)
    expected = round((10_000_000 - tax) / 12, 2)
    assert net == pytest.approx(expected, abs=0.01)


def test_surcharge_applied_above_threshold():
    # Just above 10m/yr the 10% surcharge applies.
    annual = 10_120_000.0
    monthly = annual / 12
    net = pk.compute_net_monthly(monthly, "CivilServant")
    tax = pk._apply_pit_brackets(annual, pk._PIT_BRACKETS_SALARIED)
    surcharge = tax * 0.10
    expected = round((annual - tax - surcharge) / 12, 2)
    assert net == pytest.approx(expected, abs=0.01)


def test_surcharge_creates_real_cliff():
    # Faithful-to-law discontinuity: crossing 10m/yr taxable income drops net
    # take-home even though gross rose, because the 10% surcharge has no marginal
    # relief. This is intentional (see module TODO on _HIGH_INCOME_SURCHARGE_RATE).
    below = pk.compute_net_monthly(10_000_000 / 12, "CivilServant")
    above = pk.compute_net_monthly((10_000_000 + 1_200) / 12, "CivilServant")
    assert above < below


# ══════════════════════════════════════════════════════════════════════════════
# EOBI is flat (its "ceiling" is the minimum wage, so it never scales with pay)
# ══════════════════════════════════════════════════════════════════════════════

def test_eobi_employee_deduction_is_flat_across_salaries():
    # The employee EOBI deduction is a fixed 1% x 37,000 = 370/mo regardless of
    # salary (the contribution base is capped at the minimum wage). We verify the
    # employee-vs-civil-servant gap stays constant from low to very high pay.
    gaps = [
        pk.compute_net_monthly(g, "CivilServant") - pk.compute_net_monthly(g, "EmployeeSalary")
        for g in (40_000, 200_000, 1_500_000)
    ]
    assert all(gap == pytest.approx(EOBI_MONTHLY, abs=0.01) for gap in gaps)
    assert pk._EOBI_EMPLOYEE_MONTHLY == pytest.approx(370.0, abs=0.01)


# ══════════════════════════════════════════════════════════════════════════════
# Employer social contribution rate
# ══════════════════════════════════════════════════════════════════════════════

def test_employer_rate_employee_is_eobi_5pct():
    assert pk.get_employer_social_contribution_rate("EmployeeSalary") == pytest.approx(0.05)


def test_employer_rate_civil_servant_zero():
    # Government servants are outside the EOB Act.
    assert pk.get_employer_social_contribution_rate("CivilServant") == 0.0


def test_employer_rate_self_employed_zero():
    assert pk.get_employer_social_contribution_rate("SelfEmployedIncome") == 0.0


# ══════════════════════════════════════════════════════════════════════════════
# Misc: fraction scaling, zero/negative, validation
# ══════════════════════════════════════════════════════════════════════════════

def test_fraction_scales_gross():
    full = pk.compute_net_monthly(200_000, "EmployeeSalary", fraction=1.0)
    half = pk.compute_net_monthly(200_000, "EmployeeSalary", fraction=0.5)
    # Half-time is equivalent to a 100,000/mo full-time worker.
    assert half == pytest.approx(pk.compute_net_monthly(100_000, "EmployeeSalary"), abs=0.01)
    assert half < full


@pytest.mark.parametrize("income_type", INCOME_TYPES)
def test_zero_and_negative_gross_returns_zero(income_type):
    assert pk.compute_net_monthly(0, income_type) == 0.0
    assert pk.compute_net_monthly(-5_000, income_type) == 0.0


def test_income_type_is_case_and_space_insensitive():
    a = pk.compute_net_monthly(150_000, "EmployeeSalary")
    b = pk.compute_net_monthly(150_000, "  employee salary ")
    assert a == pytest.approx(b, abs=0.01)


def test_unsupported_income_type_raises():
    with pytest.raises(ValueError):
        pk.compute_net_monthly(150_000, "Freelancer")
    with pytest.raises(ValueError):
        pk.get_employer_social_contribution_rate("Pensioner")