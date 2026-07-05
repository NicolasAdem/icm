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
  7. N11      — Acquired back-cast does not inflate balance via curve-mode leak.
  8. F4       — Score does not implausibly exceed assets (fee double-count guard).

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
  conftest.py adds icm/ and icm/backend/ to sys.path before collection,
  so the imports below resolve without any path manipulation in this file.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import json
import sys
import traceback
import unittest
from pathlib import Path
from typing import Optional

# ── Locate fixtures and config relative to this file ─────────────────────────
_HERE        = Path(__file__).resolve().parent                   # icm/tests/
_ICM         = next(p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists())
# FIX C14: fixtures live alongside this test file in icm/tests/,
# NOT in icm/fixtures/ — the original path was wrong.
_INPUT_PATH  = _HERE / "fixtures" / "input1.json"
_OUTPUT_PATH = _HERE / "fixtures" / "output1.json"
# Fixture 2 (rebuilt 2026-07-04, handover item B4): first-time-buyer civil
# servant — a genuinely different profile after the original input2.json was
# found byte-identical to input1.json AND unconsumed by any test.
_INPUT2_PATH  = _HERE / "fixtures" / "input2.json"
_OUTPUT2_PATH = _HERE / "fixtures" / "output2.json"
_PARAMS_PATH = _ICM  / "config"   / "parameters.json"

# ── Tolerance (euros) ─────────────────────────────────────────────────────────
TOLERANCE_EUR = 1.00


# ── Try to import the simulation stack ───────────────────────────────────────
#
# conftest.py is responsible for sys.path — do NOT insert paths here.
# All imports use the package-qualified form that matches the real directory
# structure under icm/backend/.
#
Input:         Optional[type] = None
Parameters:    Optional[type] = None
Output:        Optional[type] = None
OutputResults: Optional[type] = None
Simulator:     Optional[type] = None
Utils:         Optional[type] = None

_IMPORT_ERROR:    Optional[str] = None
_STACK_AVAILABLE: bool = False

try:
    # FIX T-1: use package-qualified imports matching icm/backend/ structure.
    # conftest.py adds icm/backend/ to sys.path, so these resolve correctly.
    from model.model_io import Input, Output, OutputResults          # type: ignore[assignment]
    from model.model_parameters import Parameters                    # type: ignore[assignment]
    from simulators.simulator import Simulator                       # type: ignore[assignment]
    from model.utils import Utils                                    # type: ignore[assignment]
    _STACK_AVAILABLE = True
except ImportError as _e:
    _STACK_AVAILABLE = False
    _IMPORT_ERROR = (
        f"Cannot import simulation stack: {_e}\n"
        "Make sure conftest.py has run and icm/backend/ is on sys.path.\n"
        "Simulation tests will be skipped; fixture-schema tests will still run."
    )


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _load_expected(path: Path = _OUTPUT_PATH) -> dict[str, dict]:
    """Return a dict keyed by Label from a golden output fixture
    (defaults to output1.json; pass _OUTPUT2_PATH for fixture 2)."""
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    return {r["Label"]: r for r in raw["ResultsList"]}


def _load_input_json(path: Path = _INPUT_PATH) -> dict:
    with open(path, encoding="utf-8") as fh:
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

    input_obj.make_usable()                                          # type: ignore[union-attr]
    input_preprocessed = input_obj.deep_copy()                      # type: ignore[union-attr]

    simulator      = Simulator()
    output         = Output()
    results_acq    = OutputResults()
    results_before = OutputResults()
    results_after  = OutputResults()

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
                "Label":                                     r.label,
                "TotalBalanceOfAssets":                      r.total_balance_of_assets                      if r.total_balance_of_assets                      is not None else 0.0,
                "TotalBalanceOfCurrentAccounts":             r.total_balance_of_current_accounts             if r.total_balance_of_current_accounts             is not None else 0.0,
                "TotalBalanceOfSavingsAccounts":             r.total_balance_of_savings_accounts             if r.total_balance_of_savings_accounts             is not None else 0.0,
                "TotalBalanceOfInvestments":                 r.total_balance_of_investments                  if r.total_balance_of_investments                  is not None else 0.0,
                "TotalBalanceOfGroupInsurancesEmployer":     r.total_balance_of_group_insurances_employer    if r.total_balance_of_group_insurances_employer    is not None else 0.0,
                "TotalBalanceOfLiabilities":                 r.total_balance_of_liabilities                  if r.total_balance_of_liabilities                  is not None else 0.0,
                "TotalBalanceOfProductsWithNegativeBalance": r.total_balance_of_products_with_negative_balance if r.total_balance_of_products_with_negative_balance is not None else 0.0,
                "TotalBalanceOfProductsWithPositiveBalance": r.total_balance_of_products_with_positive_balance if r.total_balance_of_products_with_positive_balance is not None else 0.0,
                # FIX M35: use explicit None-guard instead of 'or 0.0' which
                # silently maps a legitimate 0.0 score to 0.0 but, more
                # importantly, masks None differently from a genuine zero.
                "Score":                                     r.score if r.score is not None else 0.0,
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

    def test_fixture_before_trajectory_shape(self):
        """
        The golden fixture itself must show the known-correct Before shape:
        accumulation while working, strictly decreasing drawdown after
        retirement, and no ruin.  Mirrors
        TestSimulationRegression.test_before_wealth_trajectory_after_retirement
        (see its docstring for the economics) so a bad regeneration of
        output1.json is caught even when the model stack is not importable.
        """
        expected = _load_expected()
        assets = lambda label: expected[label]["TotalBalanceOfAssets"]
        self.assertLess(assets("BeforeAtAge60"), assets("BeforeAtEventRetirement"))
        seq = ["BeforeAtEventRetirement", "BeforeAtAge70",
               "BeforeAtAge80", "BeforeAtEventDeath"]
        for earlier, later in zip(seq, seq[1:]):
            with self.subTest(from_=earlier, to=later):
                self.assertGreater(assets(earlier), assets(later))
        for label, row in expected.items():
            if label.startswith("Before"):
                with self.subTest(label=label):
                    self.assertGreater(row["TotalBalanceOfAssets"], 0.0)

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
                # FIX T-4: corrected path in message
                "Place it at config/parameters.json relative to the icm/ root."
            )
        assert Parameters is not None, "Parameters class not imported"
        assert Utils is not None, "Utils class not imported"
        # Use Utils.retrieve_parameters() rather than Parameters.from_dict(json.load(...))
        # directly — this ensures the country file (config/countries/be.json) is
        # automatically merged in, which is required now that AgeList, ProfessionList
        # and ProfileList live in the country file rather than in parameters.json.
        cls.parameters = Utils().retrieve_parameters(str(_PARAMS_PATH))

        raw_input = _load_input_json()

        # FIX T-3: do NOT wrap the simulation in try/except-to-SkipTest.
        # A crash here is a genuine ERROR, not a reason to skip silently.
        # Let the exception propagate so pytest reports it as ERROR (red),
        # not as a skip (which looks green in CI).
        input_obj = _build_input_from_json(raw_input, cls.parameters)
        cls.actual_rows = _run_full_simulation(input_obj, cls.parameters)

        # Index actual results by label for O(1) lookup
        cls.actual   = {r["Label"]: r for r in cls.actual_rows}
        cls.expected = _load_expected()

    # ── Structure tests ──────────────────────────────────────────────────────

    def test_simulation_produces_21_results(self):
        # NOTE S42: the exact count of 21 requires that Retirement and Death
        # event snapshots fire, which only happens when those events fall on a
        # monthly anniversary boundary.  For the golden fixture client (born
        # Oct 1978, retiring Oct 2043) this alignment holds by coincidence.
        # We assert ≥ 19 (all non-event snapshots) and separately verify the
        # full label set via test_all_expected_labels_present, which is the
        # more robust structural check.
        self.assertGreaterEqual(
            len(self.actual), 19,
            f"Expected at least 19 result snapshots, got {len(self.actual)}.\n"
            f"Labels produced: {sorted(self.actual.keys())}"
        )
        self.assertLessEqual(
            len(self.actual), 21,
            f"Expected at most 21 result snapshots, got {len(self.actual)}.\n"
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
        """
        TotalBalanceOfAssets can be negative when the current account is in
        overdraft — this is an explicitly supported model behaviour
        (see current_account_liability_rate_per_year in parameters.json).
        We assert only that it does not fall below a catastrophic floor.
        """
        for label, row in self.actual.items():
            with self.subTest(label=label):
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

    def test_before_wealth_trajectory_after_retirement(self):
        """
        Trajectory-shape invariant for the golden client.

        REPLACES the former test_before_wealth_grows_after_retirement, whose
        premise ("no new liabilities, savings continue to compound, therefore
        wealth grows") was wrong twice over:

        1.  It contradicted this very suite.  test_total_balance_of_assets_all_snapshots
            pins BeforeAtAge70 = 157,258.41 and BeforeAtAge80 = 95,676.59 to
            within +/- 1 EUR -- the golden trajectory it enforces IS a drawdown.
            With both tests present the suite could never be fully green.
        2.  It ignored that the ICM simulates consumption.  The golden client
            (Belgian private-sector employee, EUR 2,150 gross/month) has a
            pension below his inflation-compounded (~2 %/yr) cost of living,
            so post-retirement the model must show a steady, bounded drawdown
            of savings (~EUR 440/month at 68 rising to ~EUR 510/month by 80)
            while untouched investments keep compounding (15,767.36 -> 22,241.46
            over age 70->80 matches pure 3.5 %/yr compounding to 4 cents).
            A retiree whose wealth always grows regardless of pension adequacy
            would be the actual model defect.

        What we assert instead -- the known-correct shape for this client:
          * Accumulation while working: Age60 < AtEventRetirement.
          * Steady drawdown afterwards: Retirement > Age70 > Age80 > Death.
          * No ruin: every Before* snapshot stays strictly positive (the
            client dies with assets remaining).  A sign error in pension or
            cost-to-live handling breaches this immediately.
        Event snapshots (Retirement/Death) are skipped if absent -- see NOTE
        S42 on conditional event-snapshot emission.
        """
        def assets(label):
            row = self.actual.get(label)
            return None if row is None else row.get("TotalBalanceOfAssets")

        # Accumulation while still working (Age60 -> retirement event).
        at_60, at_retirement = assets("BeforeAtAge60"), assets("BeforeAtEventRetirement")
        if at_60 is not None and at_retirement is not None:
            with self.subTest(phase="accumulation", from_="BeforeAtAge60",
                              to="BeforeAtEventRetirement"):
                self.assertLess(
                    at_60, at_retirement,
                    "Wealth must grow while the client is still working: "
                    f"Age60={at_60:.2f} -> Retirement={at_retirement:.2f}",
                )

        # Drawdown after retirement: strictly decreasing along available checkpoints.
        checkpoints: list[tuple[str, float]] = []
        for label in ("BeforeAtEventRetirement", "BeforeAtAge70",
                      "BeforeAtAge80", "BeforeAtEventDeath"):
            value = assets(label)
            if value is not None:
                checkpoints.append((label, value))
        self.assertGreaterEqual(
            len(checkpoints), 2,
            "Not enough post-retirement snapshots to test the drawdown shape: "
            f"{[label for label, _ in checkpoints]}",
        )
        for (earlier_label, earlier), (later_label, later) in zip(checkpoints, checkpoints[1:]):
            with self.subTest(phase="drawdown", from_=earlier_label, to=later_label):
                self.assertGreater(
                    earlier, later,
                    "Post-retirement the golden client's pension is below his "
                    "inflation-adjusted cost of living, so wealth must draw down: "
                    f"{earlier_label}={earlier:.2f} -> {later_label}={later:.2f}",
                )

        # No ruin: the client must die with assets remaining.
        for label, row in self.actual.items():
            if label.startswith("Before"):
                with self.subTest(phase="no_ruin", label=label):
                    self.assertGreater(
                        row["TotalBalanceOfAssets"], 0.0,
                        f"[{label}] golden client must never be ruined: "
                        f"assets={row['TotalBalanceOfAssets']:.2f}",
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

        NOTE (T-7): this also reflects that the perpetual credit card balance
        (LiabilityRemainingMaturityInMonths=99999) is zero at month 240 in the
        current golden fixture.  If that changes (e.g. the card balance is no
        longer zeroed at mortgage maturity), split this into two assertions.
        """
        label = "AfterAtMonthsFromNow240"
        if label not in self.actual:
            self.skipTest(f"'{label}' not produced")
        liab = self.actual[label]["TotalBalanceOfLiabilities"]
        self.assertAlmostEqual(
            liab, 0.0, delta=TOLERANCE_EUR,
            msg=f"[{label}] Credit should be repaid (liabilities=0), got {liab:.2f}"
        )

    # ── Fix-targeted: N11 (curve-mode suppression in acquired back-cast) ──────

    def test_n11_acquired_balance_not_inflated_by_curve_mode(self):
        """
        N11 regression guard: during the acquired (back-cast) phase, income-curve
        projection must be suppressed.  If curve mode leaks into the back-cast,
        the acquired TotalBalanceOfAssets would be unrealistically large relative
        to a near-term forward snapshot.

        We compare Acquired against BeforeAtMonthsFromNow120 (10-year forward).
        The back-cast result (today's inferred wealth, working backwards from
        current product balances) must not exceed the 10-year forward projection
        by more than a factor of 3.  A real N11 regression would produce a ratio
        of 10× or more because curve-mode applies the full 40-year income ramp
        during the short back-cast period.
        """
        acquired     = self.actual.get("Acquired", {}).get("TotalBalanceOfAssets", 0.0)
        before_10yr  = self.actual.get("BeforeAtMonthsFromNow120", {}).get("TotalBalanceOfAssets", 0.0)

        # Only assert when the 10-year balance is meaningfully positive
        if before_10yr <= 0:
            self.skipTest("BeforeAtMonthsFromNow120 is non-positive — cannot test N11 ratio")

        ratio = acquired / before_10yr
        # Threshold rationale (updated from 3.0 → 4.5):
        # The acquired back-cast uses gross income (no tax engine: applying 2025
        # PIT rules to 15-year-old income is semantically wrong).  The 10-year
        # forward uses the tax engine, which reduces gross to net (~€1 737 from
        # €2 150 gross for a Belgian EmployeeSalary).  This gross/net asymmetry
        # structurally raises the ratio above 3.0 — a ratio of ~3.7 is the correct
        # expected value for a typical Belgian mortgage client.  A genuine N11
        # regression (curve mode leaking into the back-cast) would produce ratios
        # of 10× or more because the full 40-year income ramp is applied to a
        # short back-cast period.  4.5 catches the real failure mode while
        # tolerating the expected asymmetry.
        self.assertLessEqual(
            ratio, 4.5,
            f"Acquired balance ({acquired:.2f}) is more than 4.5× the 10-year forward "
            f"balance ({before_10yr:.2f}, ratio={ratio:.2f}).  "
            "Possible N11 regression: curve mode may be active during the back-cast."
        )

    # ── Fix-targeted: F4 (fee double-count in CLV scoring) ───────────────────

    def test_f4_score_does_not_implausibly_exceed_assets(self):
        """
        F4 regression guard: the fee double-count fix in _calculate_present_value
        (simulator_finances_of_person.py) reduced scores for Before snapshots
        where there are no liabilities.  If the fix regresses, Score will exceed
        TotalBalanceOfAssets by a large margin on clean Before snapshots.

        For Before snapshots with zero liabilities, Score is an NPV-discounted
        figure and will typically be at most equal to TotalBalanceOfAssets (it
        may be lower due to discounting, but should not exceed it by more than
        50% — that would indicate fee revenue is being double-counted).
        """
        for label, row in self.actual.items():
            if not label.startswith("Before"):
                continue
            if abs(row["TotalBalanceOfLiabilities"]) >= 1.0:
                continue  # skip snapshots with active liabilities

            assets = row["TotalBalanceOfAssets"]
            score  = row["Score"]

            if assets <= 0:
                continue  # cannot form a meaningful ratio on non-positive assets

            with self.subTest(label=label):
                self.assertLessEqual(
                    score, assets * 1.5,
                    f"[{label}] Score ({score:.2f}) implausibly exceeds assets "
                    f"({assets:.2f}) by more than 50%.  "
                    "Possible F4 regression: fee double-count in _calculate_present_value."
                )


# ─────────────────────────────────────────────────────────────────────────────
# Fixture 2 — first-time-buyer civil servant (rebuilt 2026-07-04, item B4)
# ─────────────────────────────────────────────────────────────────────────────

_NUMERIC_FIELDS = (
    "TotalBalanceOfAssets",
    "TotalBalanceOfCurrentAccounts",
    "TotalBalanceOfSavingsAccounts",
    "TotalBalanceOfInvestments",
    "TotalBalanceOfGroupInsurancesEmployer",
    "TotalBalanceOfLiabilities",
    "TotalBalanceOfProductsWithNegativeBalance",
    "TotalBalanceOfProductsWithPositiveBalance",
    "Score",
)


class TestSecondFixtureSchema(unittest.TestCase):
    """Structural guards for fixture 2. The most important one is
    distinctness: the original input2.json was byte-identical to input1.json
    (and unconsumed), so the second regression case added zero coverage.
    That failure mode must never silently return."""

    def test_fixture2_files_exist(self):
        self.assertTrue(_INPUT2_PATH.exists(), f"input2.json not found at {_INPUT2_PATH}")
        self.assertTrue(_OUTPUT2_PATH.exists(), f"output2.json not found at {_OUTPUT2_PATH}")

    def test_fixture2_input_differs_from_fixture1(self):
        raw1 = _load_input_json(_INPUT_PATH)
        raw2 = _load_input_json(_INPUT2_PATH)
        raw2.pop("_note", None)
        self.assertNotEqual(
            raw1, raw2,
            "input2.json is semantically identical to input1.json — the "
            "second regression case adds zero coverage (handover item B4). "
            "Keep the fixtures materially different.",
        )

    def test_fixture2_golden_differs_from_fixture1(self):
        self.assertNotEqual(
            _load_expected(_OUTPUT_PATH), _load_expected(_OUTPUT2_PATH),
            "output2.json is identical to output1.json — regenerate it from "
            "the real input2.json (python regenerate_golden.py).",
        )

    def test_fixture2_is_ftb_profile(self):
        """Fixture 2 deliberately complements fixture 1 (BTL): no declared
        credit product and no RentFuture project income, so the After
        transformation must infer and stamp segment FTB."""
        raw = _load_input_json(_INPUT2_PATH)
        self.assertEqual(raw["Project"].get("IncomeList"), [])
        names = [
            (p.get("Name") or "").upper()
            for p in raw.get("ProductAtPrimaryList", [])
            + raw.get("ProductElsewhereList", [])
        ]
        self.assertFalse(
            [n for n in names if "CREDIT" in n and "CARD" not in n],
            "Fixture 2 must not declare a credit product: it exists to "
            "exercise the FTB inference path in regression.",
        )


@unittest.skipUnless(_STACK_AVAILABLE, _IMPORT_ERROR or "stack unavailable")
class TestSecondFixtureRegression(unittest.TestCase):
    """End-to-end regression on fixture 2, mirroring
    TestSimulationRegression: every numeric field of every snapshot within
    ±1 € of output2.json, plus the sign invariants and the FTB stamp."""

    @classmethod
    def setUpClass(cls):
        if not _PARAMS_PATH.exists():
            raise unittest.SkipTest(f"parameters.json not found at {_PARAMS_PATH}")
        assert Parameters is not None and Utils is not None
        cls.parameters = Utils().retrieve_parameters(str(_PARAMS_PATH))
        input_obj = _build_input_from_json(_load_input_json(_INPUT2_PATH), cls.parameters)
        cls.actual_rows = _run_full_simulation(input_obj, cls.parameters)
        cls.actual = {r["Label"]: r for r in cls.actual_rows}
        cls.expected = _load_expected(_OUTPUT2_PATH)

    def test_all_expected_labels_present(self):
        for label in self.expected:
            with self.subTest(label=label):
                self.assertIn(
                    label, self.actual,
                    f"Expected label '{label}' not in simulation output. "
                    f"Labels produced: {sorted(self.actual.keys())}",
                )

    def test_all_numeric_fields_all_snapshots(self):
        for label, exp_row in self.expected.items():
            if label not in self.actual:
                self.fail(f"Label '{label}' missing from simulation output")
            for field in _NUMERIC_FIELDS:
                with self.subTest(label=label, field=field):
                    act = self.actual[label][field]
                    exp = exp_row[field]
                    self.assertAlmostEqual(
                        act, exp, delta=TOLERANCE_EUR,
                        msg=(
                            f"[{label}] {field}: got {act:.2f}, expected "
                            f"{exp:.2f}, delta {act - exp:+.2f} "
                            f"(tolerance ±{TOLERANCE_EUR:.2f})"
                        ),
                    )

    def test_assets_non_negative_everywhere(self):
        """Fixture 2 was calibrated to an affordable loan: the After world
        must never go insolvent (a structural-deficit profile is not a
        plausible approved borrower and would mask sign regressions)."""
        for label, row in self.actual.items():
            with self.subTest(label=label):
                self.assertGreaterEqual(
                    row["TotalBalanceOfAssets"], -TOLERANCE_EUR,
                    f"[{label}] negative TotalBalanceOfAssets "
                    f"({row['TotalBalanceOfAssets']:.2f}) — fixture-2 client "
                    "has become insolvent; recalibrate the profile or find "
                    "the regression.",
                )

    def test_liabilities_non_positive_everywhere(self):
        for label, row in self.actual.items():
            with self.subTest(label=label):
                self.assertLessEqual(row["TotalBalanceOfLiabilities"], TOLERANCE_EUR)

    def test_acquired_score_equals_assets(self):
        row = self.actual.get("Acquired")
        self.assertIsNotNone(row, "Acquired snapshot missing")
        self.assertAlmostEqual(
            row["Score"], row["TotalBalanceOfAssets"], delta=TOLERANCE_EUR
        )

    def test_after_transformation_stamps_ftb(self):
        """Ties fixture 2 to the segment-stamping fix: with no declared
        credit and no RentFuture, the live After transformation must yield
        an explicit FTB stamp (pre-fix, inference returned OTHER because the
        appended mortgage counted as existing credit)."""
        input_obj = _build_input_from_json(_load_input_json(_INPUT2_PATH), self.parameters)
        input_obj.make_usable()
        pre = input_obj.deep_copy()
        pre.check_if_own_funds_is_somewhere_and_if_not_add_it()
        pre.check_if_future_income_there_and_if_so_move_to_project()
        after = pre.deep_copy()
        after.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
        self.assertEqual(after.project.borrower_type, "FTB")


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
    suite.addTests(loader.loadTestsFromTestCase(TestSecondFixtureSchema))
    suite.addTests(loader.loadTestsFromTestCase(TestSecondFixtureRegression))

    runner  = unittest.TextTestRunner(verbosity=2)
    result  = runner.run(suite)

    # Exit with non-zero code if any test failed (useful for CI pipelines)
    sys.exit(0 if result.wasSuccessful() else 1)