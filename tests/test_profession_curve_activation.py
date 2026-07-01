"""
test_profession_curve_activation.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Guard suite: profession curve mode must actually ACTIVATE for real inputs.

WHY THIS FILE EXISTS
--------------------
Discovered 2026-04, root-caused 2026-07: real inputs declare generic
archetypes ("EMPLOYEE PRIVATE SECTOR") while the curve files contain only
concrete professions ("nurse", ...).  Curve mode silently never fired for
the most common client profile — income ran on flat growth with zero
visible symptom, because the fallback was silent.

The fix has three parts, each guarded here:
  1. AGGREGATES — the engine synthesises generic archetypes as
     normalised-shape blends of constituent professions (by employment_type).
  2. ALIASES   — common EN/NL/FR generic labels resolve to the aggregates.
  3. LOUDNESS  — an income stream whose declared profession matches nothing
     appends to SimulatorIncome.unmatched_professions and logs a warning.

Plus the end-to-end assertion that matters most: the profession declared in
the regression fixture input1.json activates curve mode.
"""

import json
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ICM = next(p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists())
_INPUT_PATH = _HERE / "fixtures" / "input1.json"

try:
    from engines.profession_curve_engine import ProfessionCurveEngine  # type: ignore
    from simulators.simulator_income import SimulatorIncome            # type: ignore
    _STACK = True
except ImportError:
    _STACK = False


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestAggregateSynthesis(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.engine = ProfessionCurveEngine.instance("BE")

    def test_all_three_archetypes_exist(self):
        for name in ("employee private sector", "employee public sector", "independent"):
            with self.subTest(archetype=name):
                self.assertTrue(
                    self.engine.has_profession(name),
                    f"Aggregate archetype '{name}' was not synthesised — "
                    f"generic client profiles will silently run on flat growth.",
                )

    def test_aggregate_is_marked_synthetic_with_provenance(self):
        agg = self.engine.get_profession("employee private sector")
        self.assertTrue(agg.get("_synthetic"))
        self.assertGreaterEqual(len(agg.get("_derived_from", [])), 3)

    def test_aggregate_shape_inside_constituent_envelope(self):
        """At every anchor age, the aggregate's normalised value must lie
        within the min..max envelope of its constituents' normalised values.
        A value outside the envelope means the blend maths is wrong."""
        agg = self.engine.get_profession("employee private sector")
        members = [
            p for p in self.engine._professions.values()
            if (p.get("employment_type") or "").upper() == "EMPLOYEESALARY"
            and not p.get("_synthetic")
        ]
        for ap in agg["income_curve"]["anchor_points"]:
            age = ap["age"]
            agg_norm = ap["gross_monthly"] / agg["income_at_start"]
            member_norms = [
                self.engine._interpolate_anchor_points(
                    anchor_points=m["income_curve"]["anchor_points"], age=age
                ) / m["income_at_start"]
                for m in members
            ]
            with self.subTest(age=age):
                self.assertGreaterEqual(agg_norm, min(member_norms) - 1e-9)
                self.assertLessEqual(agg_norm, max(member_norms) + 1e-9)

    def test_aggregate_income_is_increasing_through_career(self):
        agg = self.engine.get_profession("employee private sector")
        pts = agg["income_curve"]["anchor_points"]
        career = [p for p in pts if 22 <= p["age"] <= 60]
        for earlier, later in zip(career, career[1:]):
            self.assertGreaterEqual(
                later["gross_monthly"], earlier["gross_monthly"] - 0.01,
                f"Aggregate income decreases between age {earlier['age']} "
                f"and {later['age']} — implausible for a blended career curve.",
            )

    def test_concrete_profession_still_wins_over_alias(self):
        """'nurse' must resolve to the real nurse entry, never an aggregate."""
        prof = self.engine.get_profession("Nurse")
        self.assertFalse(prof.get("_synthetic", False))


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestAliasResolution(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.engine = ProfessionCurveEngine.instance("BE")

    def test_generic_labels_resolve(self):
        cases = {
            "EMPLOYEE PRIVATE SECTOR": "employee private sector",
            "  employee   private sector ": "employee private sector",
            "Zelfstandige": "independent",
            "indépendant": "independent",
            "self-employed": "independent",
            "Civil Servant": "employee public sector",
            "AMBTENAAR": "employee public sector",
            "fonctionnaire": "employee public sector",
            "werknemer": "employee private sector",
        }
        for label, canonical in cases.items():
            with self.subTest(label=label):
                self.assertTrue(self.engine.has_profession(label))
                resolved = self.engine.get_profession(label)
                expected = self.engine.get_profession(canonical)
                self.assertIs(resolved, expected)

    def test_unknown_profession_still_returns_none(self):
        self.assertFalse(self.engine.has_profession("astronaut"))
        self.assertIsNone(self.engine.get_profession("astronaut"))


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestLoudFallback(unittest.TestCase):

    def setUp(self):
        SimulatorIncome.unmatched_professions.clear()

    def test_unmatched_profession_is_audited(self):
        inc = SimulatorIncome()
        inc.initialize(
            "EmployeeSalary", 2500.0, 0.0, 0.0, 0.0, 0.0, 0.0,
            profession_name="astronaut", country_code="BE",
        )
        self.assertFalse(inc._use_curve)
        self.assertEqual(len(SimulatorIncome.unmatched_professions), 1)
        self.assertEqual(
            SimulatorIncome.unmatched_professions[0]["profession"], "astronaut"
        )

    def test_matched_profession_is_not_audited(self):
        inc = SimulatorIncome()
        inc.initialize(
            "EmployeeSalary", 2500.0, 0.0, 0.0, 0.0, 0.0, 0.0,
            profession_name="EMPLOYEE PRIVATE SECTOR", country_code="BE",
        )
        self.assertTrue(inc._use_curve)
        self.assertEqual(len(SimulatorIncome.unmatched_professions), 0)


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestRegressionFixtureActivatesCurveMode(unittest.TestCase):
    """The single most important assertion in this file: the profession the
    regression fixture (and the frontend's default profile) declares must
    activate curve mode.  If this fails, the model's income projection is
    running in silently-degraded flat-growth mode for its main test case."""

    def test_input1_profession_activates_curve_mode(self):
        with open(_INPUT_PATH, encoding="utf-8") as fh:
            raw = json.load(fh)
        professions = [
            inc.get("Profession")
            for inc in raw.get("IncomeList", [])
            if inc.get("Profession")
        ]
        self.assertTrue(professions, "input1.json declares no profession — fixture changed?")
        engine = ProfessionCurveEngine.instance("BE")
        for name in professions:
            with self.subTest(profession=name):
                self.assertTrue(
                    engine.has_profession(name),
                    f"input1.json declares profession '{name}' but the BE "
                    f"curve engine cannot resolve it — curve mode is dead "
                    f"for the regression fixture.",
                )


if __name__ == "__main__":
    unittest.main()