"""
test_col_sigmoid_calibration_facts.py — C13 audit guard (2026-07-06).

PINS THE DIAGNOSED (KNOWN-WRONG) BEHAVIOUR of the shipped sigmoid
cost-to-live calibration, so that:

  1. it cannot drift silently (any change to the sigmoid, its anchor, or
     the BE floor breaks this file and must be cause-named, per the
     working agreement), and
  2. the diagnosis in docs/ICM_CoL_Sigmoid_Audit.md stays verifiable
     against the code it describes.

THESE TESTS DO NOT ASSERT THE BEHAVIOUR IS CORRECT. They assert it is
*present*. When C13 recalibration lands, this file MUST be updated in the
same commit, together with regenerated goldens and a named cause.

Diagnosed facts pinned here (see the audit doc for evidence):
  F1  At the income anchor (net == CostToLiveIncomeReference = 2000) the
      sigmoid yields fraction_available == 1.0 → zero model consumption.
  F2  The savings fraction DECREASES with income (inverted vs. reality).
  F3  Under the shipped BE calibration the household floor is the binding
      branch for representative Belgian net incomes (1 800–3 600 EUR,
      ages 25–55, single) — the sigmoid branch is economically dead there.
  F4  The floor equals the validated BE values: 1 450 EUR single adult
      + 450 EUR per dependant (leefloon/CEBUD-sourced, be.json).
"""

from __future__ import annotations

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


class TestF1AnchorYieldsZeroModelConsumption(unittest.TestCase):
    def test_fraction_available_is_one_at_the_anchor(self):
        params = _params()
        ref = float(params.cost_to_live_income_reference or 2000.0)
        ctl = _step(params, ref, age=30, dependants=0)
        self.assertAlmostEqual(ctl.fraction_available_in_month, 1.0, places=9,
                               msg="Sigmoid no longer yields f=1.0 at the anchor — "
                                   "recalibration detected. Update this guard file, the "
                                   "audit doc, and goldens together, with a named cause.")


class TestF2SavingsFractionInvertedInIncome(unittest.TestCase):
    def test_savings_fraction_decreases_as_income_rises(self):
        params = _params()
        fractions = []
        for net in (2500.0, 4000.0, 6000.0, 8000.0):
            ctl = _step(params, net, age=30, dependants=0)
            fractions.append(ctl.fraction_available_in_month)
        self.assertEqual(fractions, sorted(fractions, reverse=True),
                         msg="Savings fraction is no longer strictly decreasing in "
                             "income — the documented inversion has been changed. "
                             "Cause-name the recalibration and update the audit doc.")


class TestF3FloorIsBindingForRepresentativeIncomes(unittest.TestCase):
    def test_floor_binds_for_single_adults_at_normal_net_incomes(self):
        params = _params()
        for age in (25, 30, 38, 45, 55):
            for net in (1800.0, 2400.0, 3000.0, 3600.0):
                ctl = _step(params, net, age=age, dependants=0)
                self.assertLessEqual(
                    ctl.amount, ctl.amount_minimum + 0.01,
                    msg=f"Sigmoid branch overtook the floor at age={age}, "
                        f"net={net} — the dead zone documented in the C13 audit "
                        f"has moved. Update guard, audit doc, and goldens together.")


class TestF4FloorMatchesValidatedBelgianValues(unittest.TestCase):
    def test_floor_components(self):
        params = _params()
        ctl_single = _step(params, 2400.0, age=40, dependants=0)
        ctl_family = _step(params, 2400.0, age=40, dependants=2)
        per_dependant = (ctl_family.amount_minimum - ctl_single.amount_minimum) / 2.0
        # One live forward month of indexation is applied by move_to_next_month,
        # so compare against the configured bases with a generous tolerance.
        self.assertAlmostEqual(ctl_single.amount_minimum, 1450.0, delta=1450.0 * 0.005)
        self.assertAlmostEqual(per_dependant, 450.0, delta=450.0 * 0.005)


if __name__ == "__main__":
    unittest.main()