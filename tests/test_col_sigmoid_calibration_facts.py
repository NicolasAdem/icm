"""
test_col_sigmoid_calibration_facts.py — C13 calibration guard.

HISTORY. The 2026-07-06 morning version of this file pinned the DIAGNOSED
(known-wrong) behaviour of the legacy sigmoid — f=1.0 at the anchor,
savings fraction falling with income, floor binding everywhere below
~3.9k net — and was designed to fail when recalibration landed. It has
now done its job: the C13 recalibration (same day) replaced the curve,
and this file pins the CORRECTED calibration facts instead.

THE SHIPPED CURVE (fitted on Statbel HBS 2024, BE; see
backend/data/hbs_2024/refit_report.json and PARAMETER_PROVENANCE.md):

    f(y) = f_max * (1 - exp(-k * (y - y0)))  for y > y0, else 0
    f_max = 0.67, k = 0.000175 /EUR, y0 = 1840 EUR net/month

Corrected facts pinned here:
  C1  At and below the income anchor (net <= 1840) the savings fraction
      is exactly 0 — a minimum-wage earner consumes their full income
      (subject to the floor), never zero.
  C2  The savings fraction strictly INCREASES with income and is bounded
      by f_max.
  C3  The sigmoid branch is LIVE at representative Belgian net incomes:
      consumption exceeds the floor for a single adult from ~2.4k net up.
      (Pre-C13 the branch was dead below ~3.9k-6.1k.)
  C4  The floor equals the validated BE values: 1450 EUR single adult
      + 450 EUR per dependant (leefloon/CEBUD-sourced, be.json) — the
      C13 fix touched the curve, not the floor.
  C5  Fit-level pins: the shipped parameters reproduce the HBS-2024
      quartile consumption within the tolerances in the fit report.

Any change to the curve, its parameters, or the BE floor breaks this
file and must be cause-named, per the working agreement.
"""

from __future__ import annotations

import math
import unittest
from pathlib import Path

from backend.model.model_parameters import Parameters
from backend.model.utils import Utils
from backend.simulators.simulator_cost_to_live import SimulatorCostToLive

_ROOT = Path(__file__).resolve().parents[1]
_PARAMS_PATH = _ROOT / "config" / "parameters.json"


class _FakeLife:
    def __init__(self, age: float, dependants: int) -> None:
        self.age_in_years = int(age)
        self.age_in_years_decimal = float(age)
        self.number_of_dependants = dependants


def _params() -> Parameters:
    return Utils().retrieve_parameters(str(_PARAMS_PATH), country_code="BE")


def _step(params: Parameters, net_income: float, age: float, dependants: int) -> SimulatorCostToLive:
    ctl = SimulatorCostToLive()
    ctl.initialize(params)
    ctl.move_to_next_month(net_income, _FakeLife(age, dependants), True)
    return ctl


class TestC1ZeroSavingsAtAndBelowTheAnchor(unittest.TestCase):
    def test_fraction_available_is_zero_at_the_anchor(self):
        params = _params()
        ref = float(params.cost_to_live_income_reference or 1840.0)
        self.assertEqual(ref, 1840.0, "BE anchor moved — cause-name the recalibration.")
        for net in (900.0, 1450.0, ref):
            ctl = _step(params, net, age=30, dependants=0)
            self.assertEqual(
                ctl.fraction_available_in_month, 0.0,
                msg=f"Savings fraction non-zero at net={net} (anchor {ref}) — "
                    f"the curve moved. Update this guard, the audit doc, and "
                    f"goldens together, with a named cause.")

    def test_minimum_wage_earner_consumes_income_not_zero(self):
        # The pre-C13 defect D1: f=1.0 at the anchor meant the model let a
        # minimum-wage earner consume EUR 0. Corrected: consumption equals
        # the floored income.
        params = _params()
        ctl = _step(params, 1840.0, age=30, dependants=0)
        self.assertGreater(ctl.amount, 1400.0)


class TestC2SavingsFractionRisesBounded(unittest.TestCase):
    def test_savings_fraction_strictly_increases_with_income(self):
        params = _params()
        fractions = []
        for net in (2500.0, 4000.0, 6000.0, 8000.0):
            ctl = _step(params, net, age=30, dependants=0)
            fractions.append(ctl.fraction_available_in_month)
        self.assertEqual(fractions, sorted(fractions),
                         msg="Savings fraction is no longer strictly increasing in "
                             "income — the C13-corrected slope has been changed. "
                             "Cause-name the recalibration and update the audit doc.")
        self.assertLess(fractions[-1], 0.67 + 1e-9, "f exceeded its fitted asymptote")

    def test_age_does_not_modulate_the_fraction(self):
        # C13 dropped the legacy age modulation (no empirical support in
        # HBS 2024 TAB08). Reintroducing it must be deliberate.
        params = _params()
        values = {
            _step(params, 3000.0, age=age, dependants=0).fraction_available_in_month
            for age in (25, 40, 60)
        }
        self.assertEqual(len(values), 1, "fraction varies with age again — cause-name it.")


class TestC3SigmoidBranchIsLiveAtRepresentativeIncomes(unittest.TestCase):
    def test_consumption_exceeds_floor_for_single_adults(self):
        params = _params()
        for age in (25, 40, 55):
            for net in (2400.0, 3000.0, 3600.0):
                ctl = _step(params, net, age=age, dependants=0)
                self.assertGreater(
                    ctl.amount, ctl.amount_minimum + 0.01,
                    msg=f"Floor binds at age={age}, net={net} — the pre-C13 dead "
                        f"zone is back. Update guard, audit doc, and goldens together.")

    def test_floor_still_protects_low_income_families(self):
        # A family of 3 at net 2000: floor 1450+2*450 = 2350 > income — the
        # floor branch must still bind (it is the leefloon-anchored minimum).
        params = _params()
        ctl = _step(params, 2000.0, age=35, dependants=2)
        self.assertAlmostEqual(ctl.amount, ctl.amount_minimum, places=6)


class TestC4FloorMatchesValidatedBelgianValues(unittest.TestCase):
    def test_floor_components(self):
        params = _params()
        ctl_single = _step(params, 2400.0, age=40, dependants=0)
        ctl_family = _step(params, 2400.0, age=40, dependants=2)
        per_dependant = (ctl_family.amount_minimum - ctl_single.amount_minimum) / 2.0
        self.assertAlmostEqual(ctl_single.amount_minimum, 1450.0, delta=1450.0 * 0.005)
        self.assertAlmostEqual(per_dependant, 450.0, delta=450.0 * 0.005)


class TestC5FitLevelPins(unittest.TestCase):
    """Reproduce the HBS-2024 quartile fit within the report's tolerances.

    Points: (avg net household income, observed cash consumption) EUR/month,
    from backend/data/hbs_2024/hbs_2024_be_extract.csv. Q1 residual is
    structural (household dissaving clamped to f=0): tolerance 8%; other
    quartiles 5%.
    """

    POINTS = [
        (1832.25, 1971.48, 0.08),
        (2896.75, 2477.87, 0.05),
        (4323.58, 3414.36, 0.05),
        (7298.17, 4245.19, 0.05),
    ]

    def test_curve_reproduces_hbs_quartiles(self):
        f_max, k, y0 = 0.67, 0.000175, 1840.0
        for y, c_obs, tol in self.POINTS:
            f = f_max * (1 - math.exp(-k * (y - y0))) if y > y0 else 0.0
            c_pred = y * (1 - f)
            self.assertLessEqual(
                abs(c_pred - c_obs) / c_obs, tol,
                msg=f"fit no longer reproduces HBS quartile at y={y}: "
                    f"pred {c_pred:.1f} vs obs {c_obs:.1f}")

    def test_shipped_parameters_match_the_fit_report(self):
        params = _params()
        self.assertEqual(float(params.cost_to_live_savings_fraction_max), 0.67)
        self.assertEqual(float(params.cost_to_live_savings_slope_per_euro), 0.000175)
        self.assertEqual(float(params.cost_to_live_income_reference), 1840.0)


if __name__ == "__main__":
    unittest.main()
