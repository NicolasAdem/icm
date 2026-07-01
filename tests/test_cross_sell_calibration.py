"""
test_cross_sell_calibration.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Behavioural guard for the Hypotheekwinkel cross-sell calibration (Belgium).

WHY THIS FILE EXISTS
--------------------
In June 2026 a rebuild of config/countries/be.json switched the
CrossSellPriorsBE block from the flat key schema the simulator reads
("CurrentAccountAttachRate": 0.8893, ...) to the dataset-native nested
schema ("overall": {"CurrentAccount": {"attach_rate": ...}}, ...).
Every lookup silently returned None and the calibration was disabled for
weeks without a single test failing, because the regression fixtures only
check net-worth scores — which the calibration intentionally never touches
(it feeds potential_score, the CLV accumulator).

These tests close that gap in two ways:
  1. SCHEMA  — the block in the REAL on-disk be.json must resolve to a valid
               rate for every integrated attach key.  A future schema change
               fails here loudly instead of no-opping.
  2. EFFECT  — running the real pipeline on input1.json with calibration on
               vs off must produce a nonzero shift in potential_score.
               This proves the rates are not just readable but actually
               reach the CLV computation.
"""

import json
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent                      # icm/tests/
_ICM = next(p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists())
_PARAMS_PATH = _ICM / "config" / "parameters.json"
_INPUT_PATH = _HERE / "fixtures" / "input1.json"

try:
    from model.model_io import Input, Output, OutputResults      # type: ignore
    from simulators.simulator import Simulator                   # type: ignore
    from model.utils import Utils                                # type: ignore
    from simulators.simulator_finances_of_person import (        # type: ignore
        _get_cross_sell_attach_rate,
    )
    _STACK = True
except ImportError:
    _STACK = False


# The three attach rates integrated into the simulator, with the empirical
# values from the Hypotheekwinkel dataset (n=3,930 closed BE deals,
# vintage 2024-2026).  Tolerance allows minor re-derivation drift if the
# dataset is ever refreshed, while catching unit errors (e.g. 88.93 vs 0.8893).
_EXPECTED_RATES = {
    "CurrentAccountAttachRate":      0.8893,
    "SalaryDomiciliationAttachRate": 0.8847,
    "FullBundleAttachRate":          0.7977,
}
_RATE_TOLERANCE = 0.05


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestCrossSellSchemaResolution(unittest.TestCase):
    """The REAL config on disk must resolve every integrated attach key."""

    @classmethod
    def setUpClass(cls):
        cls.parameters = Utils().retrieve_parameters(str(_PARAMS_PATH))

    def test_block_is_loaded(self):
        block = getattr(self.parameters, "cross_sell_priors_be", None)
        self.assertIsInstance(
            block, dict,
            "Parameters.cross_sell_priors_be did not load from be.json. "
            "Check the CrossSellPriorsBE block and model_parameters.from_dict.",
        )

    def test_every_integrated_rate_resolves_from_disk_config(self):
        for key, expected in _EXPECTED_RATES.items():
            with self.subTest(rate_key=key):
                rate = _get_cross_sell_attach_rate(self.parameters, "BE", key)
                self.assertIsNotNone(
                    rate,
                    f"{key} resolved to None from the on-disk CrossSellPriorsBE "
                    f"block. The calibration is silently DISABLED. Either the "
                    f"block schema changed (again) or the block is missing — "
                    f"fix be.json or extend _get_cross_sell_attach_rate.",
                )
                self.assertAlmostEqual(
                    rate, expected, delta=_RATE_TOLERANCE,
                    msg=f"{key} = {rate}, expected ~{expected}. "
                        f"Possible unit error (percent vs fraction) or wrong field.",
                )

    def test_unknown_country_returns_none(self):
        self.assertIsNone(
            _get_cross_sell_attach_rate(self.parameters, "NL", "CurrentAccountAttachRate"),
            "Non-BE countries have no empirical data and must return None.",
        )

    def test_unknown_key_returns_none(self):
        self.assertIsNone(
            _get_cross_sell_attach_rate(self.parameters, "BE", "NoSuchRate"),
        )


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestCrossSellEffectOnClv(unittest.TestCase):
    """Calibration on vs off must measurably shift the CLV accumulator."""

    @staticmethod
    def _run_pipeline(calibration_on: bool):
        params = Utils().retrieve_parameters(str(_PARAMS_PATH))
        if not calibration_on:
            params.cross_sell_priors_be = None
        with open(_INPUT_PATH, encoding="utf-8") as fh:
            raw = json.load(fh)
        inp = Input.from_dict(raw)
        inp.make_usable()
        ip = inp.deep_copy()
        sim = Simulator()
        out = Output()
        ra, rb, rf = OutputResults(), OutputResults(), OutputResults()
        ip.check_if_own_funds_is_somewhere_and_if_not_add_it()
        ip.check_if_future_income_there_and_if_so_move_to_project()
        sim.get_acquired(ip, params, ra, out)
        ip.check_if_acquired_is_somewhere_and_if_not_add_it(
            ra.total_balance_of_assets or 0.0, params
        )
        ib = ip.deep_copy()
        sim.get_client_potential_score(ib, params, ra, rb, out, "Before")
        ia = ip.deep_copy()
        ia.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
        ia.check_if_future_income_there_and_if_so_move_to_income()
        sim.get_client_potential_score(ia, params, ra, rf, out, "After")
        return rb, rf

    def test_calibration_shifts_potential_score(self):
        rb_off, rf_off = self._run_pipeline(calibration_on=False)
        rb_on, rf_on = self._run_pipeline(calibration_on=True)
        shift = abs((rb_on.potential_score or 0.0) - (rb_off.potential_score or 0.0)) + \
                abs((rf_on.potential_score or 0.0) - (rf_off.potential_score or 0.0))
        self.assertGreater(
            shift, 1.0,
            "Enabling the Hypotheekwinkel calibration produced no shift in "
            "potential_score (CLV). The attach rates are being read but not "
            "applied — check _initialize_products_dummy / _at_primary and the "
            "merge in simulator_finances_of_person.py.",
        )

    def test_calibration_does_not_touch_net_worth_scores(self):
        """Attach rates scale REVENUE (transfer/fee), never client balances.

        Net-worth Score and all balance fields must be identical with the
        calibration on and off.  If this fails, someone applied an attach
        rate to a balance — that corrupts the client's real money with a
        probability, which is a modelling error.
        """
        rb_off, rf_off = self._run_pipeline(calibration_on=False)
        rb_on, rf_on = self._run_pipeline(calibration_on=True)
        for off, on, label in ((rb_off, rb_on, "Before"), (rf_off, rf_on, "After")):
            with self.subTest(label=label):
                self.assertAlmostEqual(
                    off.score or 0.0, on.score or 0.0, delta=0.01,
                    msg=f"[{label}] net-worth Score moved when calibration "
                        f"was toggled — attach rates must not touch balances.",
                )
                self.assertAlmostEqual(
                    off.total_balance_of_assets or 0.0,
                    on.total_balance_of_assets or 0.0, delta=0.01,
                    msg=f"[{label}] TotalBalanceOfAssets moved when calibration "
                        f"was toggled — attach rates must not touch balances.",
                )


if __name__ == "__main__":
    unittest.main()