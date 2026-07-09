"""
test_make_pilot_params.py — guard for pilot config derivation (2026-07-06).

Contract: a derived pilot file (a) always has the rent flag ON unless
explicitly overridden, (b) never mutates the shipped config, (c) carries
full provenance, (d) is directly consumable by backtest_runner (countries/
resolvable, load_parameters succeeds), and (e) flags typo'd override keys.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import importlib.util as _ilu

_ROOT = Path(__file__).resolve().parents[1]
_BT = _ROOT / "backend" / "data" / "back-test"
_SHIPPED = _ROOT / "config" / "parameters.json"


def _load(name: str, path: Path):
    spec = _ilu.spec_from_file_location(name, path)
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


mpp = _load("make_pilot_params_under_test", _BT / "make_pilot_params.py")
runner = _load("backtest_runner_for_pilot_test", _BT / "backtest_runner.py")


class TestMakePilotParams(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import tempfile
        cls._tmp = tempfile.TemporaryDirectory()
        cls.tmp = Path(cls._tmp.name)
        cls.shipped_before = _SHIPPED.read_bytes()

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_flag_on_by_default_and_shipped_config_untouched(self):
        out = self.tmp / "a" / "parameters.json"
        mpp.build(out, {})
        derived = json.loads(out.read_text(encoding="utf-8"))
        self.assertIs(derived["OwnerOccupiedImputedRentEnabled"], True)
        self.assertEqual(_SHIPPED.read_bytes(), self.shipped_before,
                         msg="Derivation must never touch the shipped config.")

    def test_provenance_records_overrides(self):
        out = self.tmp / "b" / "parameters.json"
        mpp.build(out, {"OwnerOccupiedImputedRentMultiplier": 445})
        derived = json.loads(out.read_text(encoding="utf-8"))
        prov = derived["_pilot_provenance"]
        self.assertEqual(prov["overrides"]["OwnerOccupiedImputedRentMultiplier"], 445)
        self.assertIn("derived_from", prov)
        self.assertEqual(derived["OwnerOccupiedImputedRentMultiplier"], 445)

    def test_unknown_override_key_is_flagged(self):
        out = self.tmp / "c" / "parameters.json"
        result = mpp.build(out, {"OwnerOccupiedImputedRentEnabld": True})  # typo
        self.assertIn("OwnerOccupiedImputedRentEnabld", result["unknown"])

    def test_derived_file_is_consumable_by_the_runner(self):
        out = self.tmp / "d" / "parameters.json"
        mpp.build(out, {})
        self.assertTrue((out.parent / "countries").exists(),
                        msg="countries/ must be resolvable next to the output")
        params = runner.load_parameters(out, "BE")
        self.assertTrue(params.owner_occupied_imputed_rent_enabled)
        # And the BE life table actually loaded (the failure mode found
        # 2026-07-06: params outside config/ silently missing country data).
        self.assertIsNotNone(getattr(params, "cost_to_live_in_month_minimum",
                                     None))

    def test_explicit_off_override_wins(self):
        out = self.tmp / "e" / "parameters.json"
        mpp.build(out, {"OwnerOccupiedImputedRentEnabled": False})
        derived = json.loads(out.read_text(encoding="utf-8"))
        self.assertIs(derived["OwnerOccupiedImputedRentEnabled"], False)


if __name__ == "__main__":
    unittest.main()
