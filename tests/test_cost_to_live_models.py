"""
test_cost_to_live_models.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Unit tests for the dual-model SimulatorCostToLive (sigmoid + aspects).

Place in icm/tests/ — conftest.py adds icm/ and icm/backend/ to sys.path,
so the package-qualified imports below resolve without path manipulation.

What is tested
--------------
  1. ROUND-TRIP — CostToLiveModel / CostOfLifeAspects survive the
     Parameters.to_dict()/from_dict() cycle used by scenario analysis.
  2. SIGMOID    — default mode reproduces frozen known-good values
     (generated from the pre-change production implementation, verified
     bit-identical over 479 months).
  3. ASPECTS    — aspects mode reproduces a frozen 12-month series
     (verified to-the-cent against the standalone prototype over 479 months
     before freezing).
  4. BACK-CAST  — initialize_acquired deflates the price level and a replay
     with do_minimum_update=False holds it constant.
  5. VALIDATION — missing/invalid configuration raises ValueError with an
     actionable message.
  6. INTERP     — pure-Python interpolation: flat extrapolation, unsorted keys.

Run from the project root (the folder that CONTAINS icm/):
    python -m pytest icm/tests/test_cost_to_live_models.py -v
"""

import datetime
import json
import unittest
from pathlib import Path

from backend.model.model_parameters import Parameters
from backend.model.utils import Utils
from backend.simulators.simulator_cost_to_live import SimulatorCostToLive, _interpolate_from_table

_HERE = Path(__file__).resolve().parent                                  # icm/tests/
_ICM = next(p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists())
_PARAMS_PATH = _ICM / "config" / "parameters.json"
_BLOCK_FIXTURE = _HERE / "fixtures" / "cost_of_life_aspects.json"


def _fixture_block() -> dict:
    """Frozen CostOfLifeAspects calibration shipped with the tests.

    The aspect-model unit tests use this fixture rather than the live
    config/parameters.json so that (a) the frozen expected series stay valid
    even after the production block is recalibrated, and (b) the unit tests
    pass regardless of deployment state. TestDeploymentWiring (below) is the
    one test that checks the live configuration.
    """
    with open(_BLOCK_FIXTURE, encoding="utf-8") as fh:
        return json.load(fh)["CostOfLifeAspects"]


class _LifeStub:
    def __init__(self, age_in_months: int, number_of_dependants: int):
        self.age_in_months = age_in_months
        self.age_in_years = age_in_months // 12
        self.age_in_years_decimal = age_in_months / 12.0
        self.number_of_dependants = number_of_dependants


class _InputStub:
    class _Personalia:
        def __init__(self, dob):
            self.dat_of_birth = dob

    def __init__(self, dob):
        self.personalia = self._Personalia(dob)


def _load_parameters(model: str | None = None) -> Parameters:
    params = Utils().retrieve_parameters(str(_PARAMS_PATH), country_code="BE")
    if model is not None:
        params.cost_to_live_model = model
    if model == "aspects":
        # Unit tests run on the frozen fixture calibration (see _fixture_block).
        params.cost_of_life_aspects = _fixture_block()
    return params


# ─────────────────────────────────────────────────────────────────────────────
# 1. Round-trip
# ─────────────────────────────────────────────────────────────────────────────

class TestParameterRoundTrip(unittest.TestCase):
    def test_new_fields_survive_round_trip(self):
        params = Parameters.from_dict({
            "CostToLiveModel": "aspects",
            "CostOfLifeAspects": _fixture_block(),
        })
        self.assertIsNotNone(params.cost_of_life_aspects)
        round_tripped = Parameters.from_dict(params.to_dict())
        self.assertEqual(round_tripped.cost_to_live_model, "aspects")
        self.assertEqual(round_tripped.cost_of_life_aspects, params.cost_of_life_aspects)


class TestDeploymentWiring(unittest.TestCase):
    """The ONE test that inspects the live configuration files.

    If this fails, the delivered config/parameters.json was not copied into
    place (or was overwritten): it must contain the keys CostToLiveModel and
    CostOfLifeAspects. All other tests in this file are independent of
    deployment state.
    """

    def test_parameters_json_carries_cost_of_life_keys(self):
        with open(_PARAMS_PATH, encoding="utf-8") as fh:
            raw = json.load(fh)
        self.assertIn(
            "CostToLiveModel", raw,
            "config/parameters.json is missing 'CostToLiveModel' — copy the "
            "delivered parameters.json into icm/config/ (or merge the two new "
            "keys into your existing file).",
        )
        self.assertIn(
            "CostOfLifeAspects", raw,
            "config/parameters.json is missing the 'CostOfLifeAspects' block — "
            "copy the delivered parameters.json into icm/config/ (or merge the "
            "block from docs cost_of_life_aspects_block.json).",
        )
        params = Utils().retrieve_parameters(str(_PARAMS_PATH), country_code="BE")
        self.assertIsNotNone(params.cost_of_life_aspects,
                             "Parameters.from_dict dropped CostOfLifeAspects — "
                             "icm/backend/model/model_parameters.py was not replaced "
                             "with the delivered version.")


# ─────────────────────────────────────────────────────────────────────────────
# 2. Sigmoid (legacy default) — frozen known-good values
# ─────────────────────────────────────────────────────────────────────────────

class TestSigmoidModel(unittest.TestCase):
    def test_default_model_is_sigmoid(self):
        sim = SimulatorCostToLive()
        sim.initialize(_load_parameters())
        self.assertEqual(sim._model, "sigmoid")

    def test_frozen_value(self):
        # Frozen values, C13 recalibration (2026-07-06): the savings-fraction
        # curve is f(y) = 0.67*(1-exp(-0.000175*(y-1840))), fitted on Statbel
        # HBS 2024 (see backend/data/hbs_2024/refit_report.json). At net
        # 3554.26 with 1 dependant: f = 0.1736495586, consumption
        # 3554.26*(1-f) = 2937.06 > floor 1903.13 — the sigmoid branch is
        # LIVE at mid incomes now (pre-C13 it was dead below ~3.9k and the
        # floor always bound; that defect is documented in
        # docs/ICM_CoL_Sigmoid_Audit.md). Depends on be.json:
        # CostToLiveInMonthMinimum=1450, PerDependant=450, Growth=0.02
        # (month-1 floor = 1900*1.0016516 = 1903.13) and the three C13 curve
        # parameters. Update alongside any recalibration, cause-named.
        sim = SimulatorCostToLive()
        sim.initialize(_load_parameters())
        sim.move_to_next_month(3554.26, _LifeStub(420, 1), True)
        self.assertAlmostEqual(sim.amount, 2937.06, places=2)
        self.assertAlmostEqual(sim.amount_minimum, 1903.13, places=2)
        self.assertAlmostEqual(sim.fraction_available_in_month, 0.1736495586, places=9)


# ─────────────────────────────────────────────────────────────────────────────
# 3. Aspects — frozen series (prototype-parity verified before freezing)
# ─────────────────────────────────────────────────────────────────────────────

class TestAspectsModel(unittest.TestCase):
    SERIES_SINGLE = [1122.79, 1123.72, 1124.60, 1125.54, 1126.44, 1127.34,
                     1128.31, 1129.23, 1130.17, 1131.11, 1132.06, 1133.94]
    SERIES_TWO_DEPENDANTS = [2074.95, 2076.57, 2078.29, 2079.95, 2081.71, 2083.46,
                             2085.15, 2086.92, 2088.66, 2090.48, 2092.33, 2095.69]

    def test_single_adult_series(self):
        sim = SimulatorCostToLive()
        sim.initialize(_load_parameters("aspects"))
        for month, expected in enumerate(self.SERIES_SINGLE, start=1):
            sim.move_to_next_month(3554.26, _LifeStub(257 + month, 0), True)
            self.assertAlmostEqual(sim.amount, expected, places=2,
                                   msg=f"month {month}")

    def test_two_dependants_series(self):
        sim = SimulatorCostToLive()
        sim.initialize(_load_parameters("aspects"))
        for month, expected in enumerate(self.SERIES_TWO_DEPENDANTS, start=1):
            sim.move_to_next_month(3554.26, _LifeStub(420 + month, 2), True)
            self.assertAlmostEqual(sim.amount, expected, places=2,
                                   msg=f"month {month}")

    def test_dependants_increase_cost(self):
        params = _load_parameters("aspects")
        alone, with_deps = SimulatorCostToLive(), SimulatorCostToLive()
        alone.initialize(params)
        with_deps.initialize(params)
        alone.move_to_next_month(3500.0, _LifeStub(420, 0), True)
        with_deps.move_to_next_month(3500.0, _LifeStub(420, 2), True)
        self.assertGreater(with_deps.amount, alone.amount)

    def test_fraction_available_populated(self):
        sim = SimulatorCostToLive()
        sim.initialize(_load_parameters("aspects"))
        sim.move_to_next_month(3500.0, _LifeStub(420, 0), True)
        self.assertGreater(sim.fraction_available_in_month, 0.0)
        self.assertLess(sim.fraction_available_in_month, 1.0)
        self.assertAlmostEqual(
            sim.fraction_available_in_month, 1.0 - sim.amount / 3500.0, places=9
        )

    def test_thresholds_cap_at_income(self):
        # fraction_of_income_max = 1.0 in the default block
        sim = SimulatorCostToLive()
        sim.initialize(_load_parameters("aspects"))
        sim.move_to_next_month(100.0, _LifeStub(420, 5), True)
        self.assertLessEqual(sim.amount, 100.0)


# ─────────────────────────────────────────────────────────────────────────────
# 4. Back-cast
# ─────────────────────────────────────────────────────────────────────────────

class TestAcquiredBackcast(unittest.TestCase):
    def test_deflation_and_constant_replay(self):
        params = _load_parameters("aspects")
        dob = datetime.date(1990, 1, 1)

        forward = SimulatorCostToLive()
        forward.initialize(params)
        acquired = SimulatorCostToLive()
        acquired.initialize_acquired(_InputStub(dob), params)

        housing_fwd = next(a for a in forward._aspects if a.id == "housing")
        housing_acq = next(a for a in acquired._aspects if a.id == "housing")
        self.assertLess(housing_acq.family_minimum, housing_fwd.family_minimum)

        life = _LifeStub(Utils.to_usable_integer(params.age_of_start, 25) * 12, 0)
        acquired.move_to_next_month(2000.0, life, False)
        level = housing_acq.family_minimum
        for _ in range(24):
            acquired.move_to_next_month(2000.0, life, False)
        self.assertEqual(housing_acq.family_minimum, level)
        self.assertGreater(acquired.amount, 0.0)

    def test_sigmoid_backcast_unchanged(self):
        params = _load_parameters()  # sigmoid
        acquired = SimulatorCostToLive()
        acquired.initialize_acquired(_InputStub(datetime.date(1990, 1, 1)), params)
        forward = SimulatorCostToLive()
        forward.initialize(params)
        self.assertLess(acquired.minimum, forward.minimum)


# ─────────────────────────────────────────────────────────────────────────────
# 5. Validation
# ─────────────────────────────────────────────────────────────────────────────

class TestValidation(unittest.TestCase):
    def test_unknown_model_raises(self):
        params = _load_parameters("nonsense")
        with self.assertRaises(ValueError):
            SimulatorCostToLive().initialize(params)

    def test_aspects_without_block_raises(self):
        params = _load_parameters("aspects")
        params.cost_of_life_aspects = None
        with self.assertRaises(ValueError):
            SimulatorCostToLive().initialize(params)

    def test_aspect_missing_key_raises(self):
        params = _load_parameters("aspects")
        block = json.loads(json.dumps(_fixture_block()))
        del block["aspects"]["housing"]["weight"]
        params.cost_of_life_aspects = block
        with self.assertRaises(ValueError):
            SimulatorCostToLive().initialize(params)


# ─────────────────────────────────────────────────────────────────────────────
# 6. Interpolation
# ─────────────────────────────────────────────────────────────────────────────

class TestInterpolation(unittest.TestCase):
    TABLE = {"1000": 0.1, "3000": 0.3, "2000": 0.2}  # deliberately unsorted

    def test_midpoint(self):
        self.assertAlmostEqual(_interpolate_from_table(self.TABLE, 1500.0), 0.15)

    def test_flat_extrapolation(self):
        self.assertAlmostEqual(_interpolate_from_table(self.TABLE, 0.0), 0.1)
        self.assertAlmostEqual(_interpolate_from_table(self.TABLE, 99999.0), 0.3)

    def test_unsorted_keys_are_handled(self):
        self.assertAlmostEqual(_interpolate_from_table(self.TABLE, 2500.0), 0.25)

    def test_empty_table(self):
        self.assertEqual(_interpolate_from_table({}, 5.0), 0.0)


if __name__ == "__main__":
    unittest.main()