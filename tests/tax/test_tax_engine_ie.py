"""
test_tax_engine_ie.py — pytest suite for the Irish 2025 tax engine.

Mirrors the structure used by test_tax_engine_be.py:
  * one test per income type at low / mid / high gross,
  * net <= gross always holds,
  * compute_net_monthly is monotonically non-decreasing in gross
    (tested above the USC exemption cliff — see test_usc_exemption_cliff
    for the one documented, legally-correct discontinuity),
  * boundary tests at each social-contribution ceiling / threshold,
  * employer social contribution rates,
  * input validation and part-time scaling.

All expected values are derived from the constants in tax_engine_ie.py and
Ireland's tax year 2025 rules; assertions use tolerances rather than hard
equality where rounding/blending is involved.
"""

import os
import sys

import pytest

# Make the engine importable both as a package path (engines.tax.tax_engine_ie,
# as the registry references it) and standalone when running the tests directly.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))
from engines.tax import tax_engine_ie as ie  # noqa: E402

EMPLOYEE = "EmployeeSalary"
CIVIL    = "CivilServant"
SE       = "SelfEmployedIncome"
ALL_TYPES = (EMPLOYEE, CIVIL, SE)

# Representative monthly gross points (EUR/month).
LOW  = 1_800.0    # ~21.6k/yr — above USC cliff, below PRSI taper ceiling
MID  = 3_500.0    # ~42k/yr   — straddles the standard-rate band
HIGH = 9_000.0    # ~108k/yr  — well into the higher rate + 8 % USC band


# ── Per income type: low / mid / high ──────────────────────────────────────────

@pytest.mark.parametrize("income_type", ALL_TYPES)
@pytest.mark.parametrize("gross", [LOW, MID, HIGH])
def test_net_is_plausible(income_type, gross):
    net = ie.compute_net_monthly(gross, income_type)
    # Net must be positive, below gross, and within a sane effective-rate window.
    assert 0.0 < net < gross
    eff_rate = 1.0 - net / gross
    assert 0.0 <= eff_rate < 0.55  # Ireland's all-in effective rate stays under ~55 %


def test_known_value_employee_mid():
    # 3,000/month employee = 36,000/yr.
    # IT: 36,000*20% = 7,200 − credits 4,000 = 3,200
    # USC: 60.06 + 307.40 + 258.54 = 626.00
    # PRSI: 36,000 * 4.125% = 1,485.00
    # net annual = 36,000 − 3,200 − 626 − 1,485 = 30,689 -> 2,557.42/month
    net = ie.compute_net_monthly(3_000.0, EMPLOYEE)
    assert net == pytest.approx(2_557.42, abs=0.05)


def test_civil_servant_pays_asc_versus_employee():
    # Identical income tax/USC/PRSI, but ASC makes the civil servant's net lower
    # once pensionable pay exceeds the 34,500 ASC exemption.
    gross = 4_000.0  # 48,000/yr > 34,500 ASC threshold
    emp = ie.compute_net_monthly(gross, EMPLOYEE)
    cs  = ie.compute_net_monthly(gross, CIVIL)
    assert cs < emp


def test_civil_servant_equals_employee_below_asc_threshold():
    # Below 34,500/yr pensionable, ASC is zero -> civil servant == employee.
    gross = 2_500.0  # 30,000/yr < 34,500
    assert ie.compute_net_monthly(gross, CIVIL) == ie.compute_net_monthly(gross, EMPLOYEE)


# ── net <= gross always ─────────────────────────────────────────────────────────

@pytest.mark.parametrize("income_type", ALL_TYPES)
def test_net_never_exceeds_gross(income_type):
    for monthly in range(0, 20_001, 250):
        g = float(monthly)
        net = ie.compute_net_monthly(g, income_type)
        assert net <= g + 1e-9
        assert net >= 0.0


# ── Monotonicity (above the USC exemption cliff) ────────────────────────────────

@pytest.mark.parametrize("income_type", ALL_TYPES)
def test_monotonic_non_decreasing(income_type):
    # Start at 1,200/month (14,400/yr) — above the 13,000 USC cliff — so the
    # function is genuinely monotonic from here up.
    prev = -1.0
    for monthly in range(1_200, 15_001, 100):
        net = ie.compute_net_monthly(float(monthly), income_type)
        assert net >= prev - 1e-9, f"net decreased at {monthly} for {income_type}"
        prev = net


def test_usc_exemption_cliff():
    # Documented, legally-correct discontinuity: crossing 13,000/yr (≈1,083.33/mo)
    # brings the whole income into USC, so net steps DOWN by ~76. This is the
    # single point where monotonicity intentionally does not hold.
    below = ie.compute_net_monthly(1_083.0, EMPLOYEE)   # 12,996/yr — USC exempt
    above = ie.compute_net_monthly(1_084.0, EMPLOYEE)   # 13,008/yr — USC applies
    assert below > above  # net actually drops across the cliff
    # The drop is roughly the USC now due on the previously-exempt income.
    assert (below - above) == pytest.approx(6.4, abs=1.5)


# ── Boundary tests at social-contribution ceilings / thresholds ─────────────────

def test_prsi_class_a_weekly_exemption_boundary():
    # 352/week = 18,304/yr -> 1,525.33/month. At/below 352/week: no employee PRSI.
    just_under = ie.breakdown(1_525.0, EMPLOYEE)   # ~351.92/week
    assert just_under["prsi_annual"] == 0.0
    just_over = ie.breakdown(1_600.0, EMPLOYEE)    # ~369.23/week -> PRSI applies
    assert just_over["prsi_annual"] > 0.0


def test_prsi_class_a_credit_taper_region():
    # Within 352.01–424/week the tapered credit reduces PRSI; confirm PRSI is
    # positive but reduced (net of credit) in that band.
    # 400/week ≈ 20,800/yr ≈ 1,733.33/month.
    b = ie.breakdown(1_733.33, EMPLOYEE)
    annual = 1_733.33 * 12
    raw = annual * ie._PRSI_CLASS_A_EMPLOYEE_RATE
    assert 0.0 < b["prsi_annual"] < raw  # credit applied -> less than raw charge


def test_usc_self_employed_surcharge_boundary():
    # SE income over 100,000/yr carries an extra 3 % USC on the excess.
    # 100,000/yr = 8,333.33/month. Compare USC just below vs just above.
    below = ie.breakdown(8_333.0, SE)["usc_annual"]      # ~99,996/yr
    above = ie.breakdown(8_400.0, SE)["usc_annual"]      # 100,800/yr
    # The marginal USC rate jumps from 8 % to 11 % above the threshold.
    extra_income = (8_400.0 - 8_333.0) * 12
    marginal = (above - below) / extra_income
    assert marginal == pytest.approx(0.11, abs=0.005)


def test_prsi_class_s_minimum_contribution():
    # Low SE income: percentage charge < 650 minimum -> exactly 650 applies.
    # 12,000/yr * 4.125% = 495 < 650.  (12,000/yr = 1,000/month)
    b = ie.breakdown(1_000.0, SE)
    assert b["prsi_annual"] == pytest.approx(ie._PRSI_CLASS_S_MIN_ANNUAL, abs=0.01)


def test_prsi_class_s_small_income_exemption():
    # SE income under 5,000/yr is PRSI-exempt. 4,800/yr = 400/month.
    b = ie.breakdown(400.0, SE)
    assert b["prsi_annual"] == 0.0


def test_asc_civil_servant_band_boundaries():
    # ASC: exempt <=34,500; 10 % to 60,000; 10.5 % above.
    # Below threshold -> no ASC.
    assert ie.breakdown(2_800.0, CIVIL)["asc_annual"] == 0.0  # 33,600/yr
    # Between 34,500 and 60,000 -> 10 % on the slice above 34,500.
    b_mid = ie.breakdown(4_000.0, CIVIL)  # 48,000/yr
    assert b_mid["asc_annual"] == pytest.approx((48_000 - 34_500) * 0.10, abs=0.5)
    # Above 60,000 -> 10 % on (60,000−34,500) plus 10.5 % on the balance.
    b_hi = ie.breakdown(6_000.0, CIVIL)   # 72,000/yr
    expected = (60_000 - 34_500) * 0.10 + (72_000 - 60_000) * 0.105
    assert b_hi["asc_annual"] == pytest.approx(expected, abs=0.5)


def test_income_tax_srcop_boundary():
    # At/below SRCOP (44,000/yr) all income tax is at 20 %; above, the excess is 40 %.
    b_at = ie.breakdown(44_000.0 / 12, EMPLOYEE)
    # gross tax should be 44,000*20% = 8,800 before credits
    assert b_at["income_tax_annual"] == pytest.approx(max(0.0, 8_800 - 4_000), abs=1.0)


# ── Employer social contribution rate ───────────────────────────────────────────

def test_employer_rates():
    assert ie.get_employer_social_contribution_rate(EMPLOYEE) == pytest.approx(0.11175)
    assert ie.get_employer_social_contribution_rate(CIVIL) == pytest.approx(0.11175)
    assert ie.get_employer_social_contribution_rate(SE) == 0.0


def test_employer_rate_case_insensitive():
    assert ie.get_employer_social_contribution_rate("employee salary") == pytest.approx(0.11175)
    assert ie.get_employer_social_contribution_rate("  SELFEMPLOYEDINCOME ") == 0.0


# ── Input validation & edge cases ───────────────────────────────────────────────

def test_zero_and_negative_gross_returns_zero():
    for it in ALL_TYPES:
        assert ie.compute_net_monthly(0.0, it) == 0.0
        assert ie.compute_net_monthly(-500.0, it) == 0.0


def test_invalid_income_type_raises():
    with pytest.raises(ValueError):
        ie.compute_net_monthly(3_000.0, "DividendIncome")
    with pytest.raises(ValueError):
        ie.get_employer_social_contribution_rate("Pension")


def test_invalid_fraction_raises():
    with pytest.raises(ValueError):
        ie.compute_net_monthly(3_000.0, EMPLOYEE, fraction=0.0)
    with pytest.raises(ValueError):
        ie.compute_net_monthly(3_000.0, EMPLOYEE, fraction=1.5)


def test_part_time_fraction_reduces_net():
    full = ie.compute_net_monthly(4_000.0, EMPLOYEE, fraction=1.0)
    half = ie.compute_net_monthly(4_000.0, EMPLOYEE, fraction=0.5)
    # Half-time gross (2,000/month) -> strictly lower net, and not more than full.
    assert 0.0 < half < full
    # Sanity: half-time net should equal computing on the reduced gross directly.
    assert half == ie.compute_net_monthly(2_000.0, EMPLOYEE)


def test_case_insensitive_income_type():
    a = ie.compute_net_monthly(3_500.0, "employeesalary")
    b = ie.compute_net_monthly(3_500.0, "Employee Salary")
    c = ie.compute_net_monthly(3_500.0, "  EMPLOYEESALARY ")
    assert a == b == c


def test_breakdown_components_sum_to_net():
    g = 5_000.0
    b = ie.breakdown(g, CIVIL)
    total_ded_monthly = (
        b["income_tax_monthly"] + b["usc_monthly"]
        + b["prsi_monthly"] + b["asc_monthly"]
    )
    assert b["net_monthly"] == pytest.approx(g - total_ded_monthly, abs=0.05)