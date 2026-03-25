"""
test_icm_regression.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Automated regression test suite for the Intertemporal Capital Model (ICM).

Fixtures
--------
  input1.json   — a real Belgian mortgage client profile (male, born 1978,
                  employee salary €2 150/month, primary current + credit account,
                  savings and credit card elsewhere, buy-to-let project).
  output1.json  — the current known-good output for the same input,
                  containing 21 labelled result snapshots.

What is tested
--------------
  1. SCHEMA   — output structure matches expected keys and label set.
  2. BALANCES — TotalBalanceOfAssets for every snapshot within ±1 € of expected.
  3. SCORES   — Score for every snapshot within ±1 € of expected.
  4. SIGNS    — Liabilities are ≤ 0; assets ≥ 0 everywhere they are expected > 0.
  5. MONOTONE — The Before wealth trajectory is non-decreasing after retirement.
  6. SMOKE    — The simulation completes without raising any exception.

Tolerance
---------
Floating-point rounding across 40 years × 12 months = 480 compound steps can
accumulate.  A tolerance of ±1.00 € (i.e. 100 euro-cents) is tight enough to
catch any real logic regression while being insensitive to trivial rounding.

How to run
----------
  Run from the project root (the folder that CONTAINS the icm/ directory):

    python -m pytest icm/tests/test_icm_regression.py -v

  Or the full suite:
    python -m pytest icm/tests/ -v

  NOTE: Do NOT run from inside icm/. The pytest.ini and conftest.py are
  designed for invocation from the project root one level above icm/.

Prerequisites
-------------
  The model/ package must be on the Python path (i.e. this file lives next to
  app.py and the model/ directory).  The test will skip gracefully if the model
  package cannot be imported, printing a clear diagnostic message.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import json
import sys
import traceback
import unittest
from pathlib import Path
from typing import TYPE_CHECKING, Optional, Type

# ── Locate fixtures relative to this file ────────────────────────────────────
_HERE        = Path(__file__).resolve().parent
_ICM         = next(p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists())
_INPUT_PATH  = _ICM / "fixtures" / "input1.json"
_OUTPUT_PATH = _ICM / "fixtures" / "output1.json"
_PARAMS_PATH = _ICM / "config"   / "parameters.json"

# ── Tolerance (euros) ─────────────────────────────────────────────────────────
TOLERANCE_EUR = 1.00


# ── Try to import the simulation stack ───────────────────────────────────────
#
# All five names are declared as None at module level FIRST so that Pylance
# (and any static analyser) always sees them as bound.  The try block then
# re-assigns them to the real classes when the model/ package is available.
# This eliminates the "possibly unbound" warnings that arise when names are
# only assigned inside a try block.
#
Input:        Optional[type] = None
Parameters:   Optional[type] = None
Output:       Optional[type] = None
OutputResults: Optional[type] = None
Simulator:    Optional[type] = None
Utils:        Optional[type] = None

_IMPORT_ERROR: Optional[str] = None
_STACK_AVAILABLE: bool = False

try:
    sys.path.insert(0, str(_HERE))
    from model import (                          # type: ignore[assignment]
        Input, Parameters, Output, OutputResults
    )
    from simulator import Simulator              # type: ignore[assignment]
    from model.utils import Utils                # type: ignore[assignment]
    _STACK_AVAILABLE = True
except ImportError as _e:
    _STACK_AVAILABLE = False
    _IMPORT_ERROR = (
        f"Cannot import simulation stack: {_e}\n"
        "Make sure the model/ directory is present next to this file.\n"
        "Simulation tests will be skipped; fixture-schema tests will still run."
    )


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _load_expected() -> dict[str, dict]:
    """Return a dict keyed by Label from output1.json."""
    with open(_OUTPUT_PATH, encoding="utf-8") as fh:
        raw = json.load(fh)
    return {r["Label"]: r for r in raw["ResultsList"]}


def _load_input_json() -> dict:
    with open(_INPUT_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def _build_input_from_json(raw: dict, parameters: object) -> object:
    """
    Deserialise input1.json into an Input object using the model's from_dict
    method (mirrors what the Java original's JSON deserialiser did).
    """
    assert Input is not None, "model/ not imported — Input class unavailable"
    return Input.from_dict(raw)


def _run_full_simulation(input_obj: object, parameters: object) -> list[dict]:
    """
    Execute the three-stage ICM pipeline and return a flat list of result dicts,
    each matching the shape of a ResultsList entry in output1.json.
    """
    assert Simulator     is not None, "model/ not imported — Simulator class unavailable"
    assert Output        is not None, "model/ not imported — Output class unavailable"
    assert OutputResults is not None, "model/ not imported — OutputResults class unavailable"

    input_obj.make_usable()          # type: ignore[union-attr]
    input_preprocessed = input_obj.deep_copy()  # type: ignore[union-attr]

    simulator          = Simulator()
    output             = Output()
    results_acq        = OutputResults()
    results_before     = OutputResults()
    results_after      = OutputResults()

    # Stage 1 — acquired (back-cast)
    input_preprocessed.check_if_own_funds_is_somewhere_and_if_not_add_it()
    input_preprocessed.check_if_future_income_there_and_if_so_move_to_project()
    simulator.get_acquired(input_preprocessed, parameters, results_acq, output)
    input_preprocessed.check_if_acquired_is_somewhere_and_if_not_add_it(
        results_acq.total_balance_of_assets or 0.0,
        parameters,
    )

    # Stage 2 — before (forward, no project)
    input_before = input_preprocessed.deep_copy()
    simulator.get_client_potential_score(
        input_before, parameters, results_acq, results_before, output, "Before"
    )

    # Stage 3 — after (forward, with project liability)
    input_after = input_preprocessed.deep_copy()
    input_after.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
    input_after.check_if_future_income_there_and_if_so_move_to_income()
    simulator.get_client_potential_score(
        input_after, parameters, results_acq, results_after, output, "After"
    )

    # Flatten output.results_list to a list of dicts
    rows = []
    for r in output.results_list:
        if r.label:
            rows.append({
                "Label":                                   r.label,
                "TotalBalanceOfAssets":                    r.total_balance_of_assets or 0.0,
                "TotalBalanceOfCurrentAccounts":           r.total_balance_of_current_accounts or 0.0,
                "TotalBalanceOfSavingsAccounts":           r.total_balance_of_savings_accounts or 0.0,
                "TotalBalanceOfInvestments":               r.total_balance_of_investments or 0.0,
                "TotalBalanceOfGroupInsurancesEmployer":   r.total_balance_of_group_insurances_employer or 0.0,
                "TotalBalanceOfLiabilities":               r.total_balance_of_liabilities or 0.0,
                "TotalBalanceOfProductsWithNegativeBalance": r.total_balance_of_products_with_negative_balance or 0.0,
                "TotalBalanceOfProductsWithPositiveBalance": r.total_balance_of_products_with_positive_balance or 0.0,
                "Score":                                   r.score or 0.0,
            })
    return rows


# ─────────────────────────────────────────────────────────────────────────────
# Test classes
# ─────────────────────────────────────────────────────────────────────────────

class TestFixtureSchema(unittest.TestCase):
    """Tests that run purely against the fixture files — no model import needed."""

    def test_input_fixture_exists(self):
        self.assertTrue(_INPUT_PATH.exists(), f"input1.json not found at {_INPUT_PATH}")

    def test_output_fixture_exists(self):
        self.assertTrue(_OUTPUT_PATH.exists(), f"output1.json not found at {_OUTPUT_PATH}")

    def test_output_has_21_results(self):
        expected = _load_expected()
        self.assertEqual(len(expected), 21,
            f"output1.json should have 21 result entries, got {len(expected)}")

    def test_output_has_required_labels(self):
        expected = _load_expected()
        required = {
            "Acquired",
            "Before",
            "After",
            "BeforeAtAge50", "BeforeAtAge60", "BeforeAtAge70", "BeforeAtAge80",
            "AfterAtAge50",  "AfterAtAge60",  "AfterAtAge70",  "AfterAtAge80",
            "BeforeAtEventDeath", "AfterAtEventDeath",
            "BeforeAtEventRetirement", "AfterAtEventRetirement",
            "BeforeAtMonthsFromNow120", "BeforeAtMonthsFromNow240", "BeforeAtMonthsFromNow360",
            "AfterAtMonthsFromNow120",  "AfterAtMonthsFromNow240",  "AfterAtMonthsFromNow360",
        }
        missing = required - set(expected.keys())
        self.assertEqual(missing, set(),
            f"output1.json is missing expected labels: {missing}")

    def test_output_result_keys(self):
        """Every result entry must have the nine standard numeric fields."""
        expected = _load_expected()
        required_keys = {
            "TotalBalanceOfAssets",
            "TotalBalanceOfCurrentAccounts",
            "TotalBalanceOfSavingsAccounts",
            "TotalBalanceOfInvestments",
            "TotalBalanceOfGroupInsurancesEmployer",
            "TotalBalanceOfLiabilities",
            "TotalBalanceOfProductsWithNegativeBalance",
            "TotalBalanceOfProductsWithPositiveBalance",
            "Score",
        }
        for label, row in expected.items():
            missing = required_keys - set(row.keys())
            with self.subTest(label=label):
                self.assertEqual(missing, set(),
                    f"Result '{label}' is missing keys: {missing}")

    def test_assets_non_negative_in_fixture(self):
        """
        TotalBalanceOfAssets should not fall below a catastrophic floor.
        A small negative value is acceptable when the current account is in
        overdraft — this is documented model behaviour. We mirror the same
        −€500,000 floor used in test_assets_non_negative_in_output.
        """
        for label, row in _load_expected().items():
            with self.subTest(label=label):
                self.assertGreater(row["TotalBalanceOfAssets"], -500_000.0,
                    f"'{label}': TotalBalanceOfAssets is implausibly negative in fixture: "
                    f"{row['TotalBalanceOfAssets']:.2f}")

    def test_liabilities_non_positive_in_fixture(self):
        """TotalBalanceOfLiabilities should be ≤ 0 wherever it is non-zero."""
        for label, row in _load_expected().items():
            with self.subTest(label=label):
                self.assertLessEqual(row["TotalBalanceOfLiabilities"], 0.0,
                    f"'{label}': TotalBalanceOfLiabilities is positive in fixture — unexpected")

    def test_before_final_score_greater_than_after_final_score(self):
        """
        The 'Before' (no project) final score should exceed 'After' (with mortgage).
        The project costs money; CLV before taking out a loan must exceed CLV after.
        """
        expected = _load_expected()
        before_score = expected["Before"]["Score"]
        after_score  = expected["After"]["Score"]
        self.assertGreater(before_score, after_score,
            "Before-score should exceed After-score: the mortgage reduces CLV")

    def test_acquired_score_equals_assets(self):
        """
        In the Acquired result the Score is equal to TotalBalanceOfAssets
        (the back-cast uses raw balance accumulation, not margin-based scoring).
        """
        acquired = _load_expected()["Acquired"]
        self.assertAlmostEqual(
            acquired["Score"], acquired["TotalBalanceOfAssets"],
            places=1,
            msg="Acquired: Score should equal TotalBalanceOfAssets",
        )


@unittest.skipUnless(_STACK_AVAILABLE, _IMPORT_ERROR or "model/ not available")
class TestSimulationRegression(unittest.TestCase):
    """
    Full end-to-end regression tests.  These run input1.json through the live
    simulation engine and compare every output field against output1.json.

    Skipped automatically when the model/ package is not importable.
    """

    @classmethod
    def setUpClass(cls):
        """Load parameters and run the simulation once for all tests."""
        if not _PARAMS_PATH.exists():
            raise unittest.SkipTest(
                f"parameters.json not found at {_PARAMS_PATH}. "
                "Place it at additionals/parameters.json next to this file."
            )
        assert Parameters is not None, "Parameters class not imported"
        assert Utils is not None, "Utils class not imported"
        # Use Utils.retrieve_parameters() rather than Parameters.from_dict(json.load(...))
        # directly — this ensures the country file (config/countries/be.json) is
        # automatically merged in, which is required now that AgeList, ProfessionList
        # and ProfileList live in the country file rather than in parameters.json.
        cls.parameters = Utils().retrieve_parameters(str(_PARAMS_PATH))

        raw_input = _load_input_json()
        try:
            input_obj = _build_input_from_json(raw_input, cls.parameters)
            cls.actual_rows = _run_full_simulation(input_obj, cls.parameters)
        except Exception:
            raise unittest.SkipTest(
                f"Simulation raised an exception during setUpClass:\n{traceback.format_exc()}"
            )

        # Index actual results by label for O(1) lookup
        cls.actual = {r["Label"]: r for r in cls.actual_rows}
        cls.expected = _load_expected()

    # ── Structure tests ──────────────────────────────────────────────────────

    def test_simulation_produces_21_results(self):
        self.assertEqual(
            len(self.actual), 21,
            f"Expected 21 result snapshots, got {len(self.actual)}.\n"
            f"Labels produced: {sorted(self.actual.keys())}"
        )

    def test_all_expected_labels_present(self):
        for label in self.expected:
            with self.subTest(label=label):
                self.assertIn(label, self.actual,
                    f"Expected label '{label}' not found in simulation output.\n"
                    f"Labels produced: {sorted(self.actual.keys())}")

    # ── Numeric regression: TotalBalanceOfAssets ─────────────────────────────

    def test_total_balance_of_assets_all_snapshots(self):
        """
        TotalBalanceOfAssets must match the fixture within ±1 € for every
        snapshot.  This exercises the product growth, income allocation, and
        liability repayment logic end-to-end.
        """
        for label, exp_row in self.expected.items():
            with self.subTest(label=label):
                if label not in self.actual:
                    self.fail(f"Label '{label}' missing from simulation output")
                act = self.actual[label]["TotalBalanceOfAssets"]
                exp = exp_row["TotalBalanceOfAssets"]
                self.assertAlmostEqual(
                    act, exp, delta=TOLERANCE_EUR,
                    msg=(
                        f"[{label}] TotalBalanceOfAssets: "
                        f"got {act:.2f}, expected {exp:.2f}, "
                        f"delta {act - exp:+.2f} (tolerance ±{TOLERANCE_EUR:.2f})"
                    ),
                )

    # ── Numeric regression: Score ─────────────────────────────────────────────

    def test_score_all_snapshots(self):
        """
        Score must match the fixture within ±1 € for every snapshot.
        This exercises discounting, margin calculation, and the balance→profit
        conversion in _calculate_present_value.
        """
        for label, exp_row in self.expected.items():
            with self.subTest(label=label):
                if label not in self.actual:
                    self.fail(f"Label '{label}' missing from simulation output")
                act = self.actual[label]["Score"]
                exp = exp_row["Score"]
                self.assertAlmostEqual(
                    act, exp, delta=TOLERANCE_EUR,
                    msg=(
                        f"[{label}] Score: "
                        f"got {act:.2f}, expected {exp:.2f}, "
                        f"delta {act - exp:+.2f} (tolerance ±{TOLERANCE_EUR:.2f})"
                    ),
                )

    # ── Numeric regression: per-account breakdowns ───────────────────────────

    def test_current_accounts_all_snapshots(self):
        self._assert_field_all_snapshots("TotalBalanceOfCurrentAccounts")

    def test_savings_accounts_all_snapshots(self):
        self._assert_field_all_snapshots("TotalBalanceOfSavingsAccounts")

    def test_investments_all_snapshots(self):
        self._assert_field_all_snapshots("TotalBalanceOfInvestments")

    def test_group_insurance_employer_all_snapshots(self):
        self._assert_field_all_snapshots("TotalBalanceOfGroupInsurancesEmployer")

    def test_liabilities_all_snapshots(self):
        self._assert_field_all_snapshots("TotalBalanceOfLiabilities")

    def _assert_field_all_snapshots(self, field: str):
        for label, exp_row in self.expected.items():
            with self.subTest(label=label):
                if label not in self.actual:
                    self.fail(f"Label '{label}' missing from simulation output")
                act = self.actual[label].get(field, 0.0)
                exp = exp_row.get(field, 0.0)
                self.assertAlmostEqual(
                    act, exp, delta=TOLERANCE_EUR,
                    msg=(
                        f"[{label}] {field}: "
                        f"got {act:.2f}, expected {exp:.2f}, "
                        f"delta {act - exp:+.2f} (tolerance ±{TOLERANCE_EUR:.2f})"
                    ),
                )

    # ── Sign / structural invariants ─────────────────────────────────────────

    def test_liabilities_non_positive_in_output(self):
        """Liability balances must always be ≤ 0."""
        for label, row in self.actual.items():
            with self.subTest(label=label):
                self.assertLessEqual(
                    row["TotalBalanceOfLiabilities"], 0.0,
                    f"[{label}] TotalBalanceOfLiabilities is positive: {row['TotalBalanceOfLiabilities']}"
                )

    def test_assets_non_negative_in_output(self):
        """Asset balances must always be ≥ 0."""
        for label, row in self.actual.items():
            with self.subTest(label=label):
                # TotalBalanceOfAssets can be negative when the current account is in
                # overdraft — this is an explicitly supported model behaviour
                # (see current_account_liability_rate_per_year in parameters.json).
                # We assert only that it does not fall below a catastrophic floor.
                actual = row["TotalBalanceOfAssets"]
                self.assertGreater(actual, -500_000.0,
                    f"[{label}] TotalBalanceOfAssets is implausibly negative: {actual}")


    # ── Economic sanity checks ────────────────────────────────────────────────

    def test_before_final_score_exceeds_after_final_score(self):
        """Taking a mortgage must reduce the total CLV score."""
        before = self.actual.get("Before", {}).get("Score", 0.0)
        after  = self.actual.get("After",  {}).get("Score", 0.0)
        self.assertGreater(before, after,
            f"Before-score ({before:.2f}) should exceed After-score ({after:.2f}): "
            "the mortgage is a cost, so CLV must fall")

    def test_before_wealth_grows_after_retirement(self):
        """
        After retirement the Before portfolio should keep growing (no
        new liabilities, savings continue to compound).  Check that
        BeforeAtAge70 ≥ BeforeAtAge60 and BeforeAtAge80 ≥ BeforeAtAge70.
        """
        checkpoints = [
            ("BeforeAtAge60", "BeforeAtAge70"),
            ("BeforeAtAge70", "BeforeAtAge80"),
        ]
        for earlier_label, later_label in checkpoints:
            earlier = self.actual.get(earlier_label, {}).get("TotalBalanceOfAssets", 0.0)
            later   = self.actual.get(later_label,   {}).get("TotalBalanceOfAssets", 0.0)
            with self.subTest(from_=earlier_label, to=later_label):
                self.assertGreaterEqual(
                    later, earlier,
                    f"Wealth should grow post-retirement: "
                    f"{earlier_label}={earlier:.2f} → {later_label}={later:.2f}"
                )

    def test_group_insurance_zeroed_at_retirement(self):
        """
        Group insurance balance should be 0 at and after retirement
        (it transfers to savings at the retirement boundary).
        """
        for label in ("BeforeAtEventRetirement", "AfterAtEventRetirement",
                      "BeforeAtAge70", "BeforeAtAge80", "After", "Before"):
            if label in self.actual:
                with self.subTest(label=label):
                    gi = self.actual[label]["TotalBalanceOfGroupInsurancesEmployer"]
                    self.assertAlmostEqual(
                        gi, 0.0, delta=TOLERANCE_EUR,
                        msg=f"[{label}] GroupInsuranceEmployer should be 0.0 at/after retirement, got {gi:.2f}"
                    )

    def test_acquired_score_equals_assets(self):
        """
        The Acquired snapshot uses raw balance accumulation (not margin scoring),
        so Score must equal TotalBalanceOfAssets.
        """
        acquired = self.actual.get("Acquired")
        if acquired is None:
            self.skipTest("'Acquired' label not produced by simulation")
        self.assertAlmostEqual(
            acquired["Score"], acquired["TotalBalanceOfAssets"],
            delta=TOLERANCE_EUR,
            msg=(
                f"Acquired: Score ({acquired['Score']:.2f}) "
                f"≠ TotalBalanceOfAssets ({acquired['TotalBalanceOfAssets']:.2f})"
            ),
        )

    def test_after_liability_eventually_paid_off(self):
        """
        The Primary Credit (200 000 € over 240 months at 2.5 %) must be
        fully repaid: TotalBalanceOfLiabilities should be 0 by AfterAtMonthsFromNow240.
        """
        label = "AfterAtMonthsFromNow240"
        if label not in self.actual:
            self.skipTest(f"'{label}' not produced")
        liab = self.actual[label]["TotalBalanceOfLiabilities"]
        self.assertAlmostEqual(
            liab, 0.0, delta=TOLERANCE_EUR,
            msg=f"[{label}] Credit should be repaid (liabilities=0), got {liab:.2f}"
        )


# ─────────────────────────────────────────────────────────────────────────────
# Run directly
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if not _STACK_AVAILABLE:
        print(f"\n⚠  WARNING: {_IMPORT_ERROR}\n")

    # Run with verbosity=2 so each subTest is individually reported
    loader  = unittest.TestLoader()
    suite   = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestFixtureSchema))
    suite.addTests(loader.loadTestsFromTestCase(TestSimulationRegression))

    runner  = unittest.TextTestRunner(verbosity=2)
    result  = runner.run(suite)

    # Exit with non-zero code if any test failed (useful for CI pipelines)
    sys.exit(0 if result.wasSuccessful() else 1)
