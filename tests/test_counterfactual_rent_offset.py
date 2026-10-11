"""
test_counterfactual_rent_offset.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Guard suite for the item-11 counterfactual housing fix (2026-07-04) and the
segment-stamping fix it uncovered.

Defects protected against (both were SILENT):

  1. SEGMENT INFERENCE DEAD IN THE LIVE PIPELINE — Input.remove_own_funds_
     and_add_liability appends the project mortgage as "Primary Credit"
     BEFORE the simulator resolves the NBB borrower segment; the inference
     scans product names for "CREDIT", so the project's own mortgage counted
     as existing credit and every genuine first-time buyer was inferred as
     OTHER in the After world. FTB attach rates (Session C) could never fire
     through inference. Fix: the segment is resolved and stamped onto
     Project.BorrowerType at transformation time, while the input still
     holds only declared products. Explicit BorrowerType always wins.

  2. IMPLICIT RENT IN THE COUNTERFACTUAL — the sigmoid cost-to-live is
     fitted on total household expenditure (housing included) and charged
     identically in Before and After, while After also pays the mortgage
     annuity: an owner-occupier buyer kept paying the implicit rent for
     life, biasing the CLV delta negative (sample book: −1.30 → +0.58 when
     corrected; 9/10 spurious negatives flip). Fix: opt-in After-world CoL
     offset (OwnerOccupiedImputedRentEnabled), rent from
     Project.CurrentMonthlyRent or property-value imputation. See
     docs/ICM_Counterfactual_Rent_Audit.md.

Invariants guarded here:
  A. Segment stamping at the transformation choke point (incl. explicit-wins,
     BTL, and declared-credit → OTHER).
  B. Offset activation matrix: scenario, segment, flag, and rent source.
  C. Pipeline separation: Before is invariant to the flag; rent relief
     raises FTB After wealth; BTL is untouched.
  D. Default-off: the shipped config keeps the flag disabled so golden
     fixtures remain valid; Parameters round-trips the new keys.
"""

import json
import sys
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ICM = next(p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists())
_PARAMS_PATH = _ICM / "config" / "parameters.json"
_BACKTEST_DIR = _ICM / "backend" / "data" / "back-test"
if str(_BACKTEST_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKTEST_DIR))

try:
    from model.model_io import Input                                  # type: ignore
    from model.model_simple import (                                  # type: ignore
        InputIncome,
        InputProduct,
        InputProject,
    )
    from model.model_parameters import Parameters                     # type: ignore
    from model.utils import Utils                                     # type: ignore
    from simulators.simulator_finances_of_person import (             # type: ignore
        SimulatorFinancesOfPerson,
        _resolve_borrower_segment,
    )
    from backtest_runner import (                                     # type: ignore
        build_input,
        load_parameters,
        run_simulation,
    )
    _STACK = True
except ImportError:
    _STACK = False


from datetime import date

_DOB = date(1985, 6, 15)


def _params(**overrides):
    """Merged BE parameters with optional top-level JSON-key overrides."""
    if not overrides:
        return load_parameters(_PARAMS_PATH, "BE")
    raw = json.loads(_PARAMS_PATH.read_text(encoding="utf-8"))
    raw.update(overrides)
    tmp = _PARAMS_PATH.parent / "_tmp_test_counterfactual_rent.json"
    tmp.write_text(json.dumps(raw), encoding="utf-8")
    try:
        return load_parameters(tmp, "BE")
    finally:
        tmp.unlink()


def _ftb_input(**kwargs):
    """A first-time-buyer input: project credit, no declared credit."""
    defaults = dict(
        date_of_birth=_DOB,
        gross_monthly_income=3800.0,
        primary_current_bal=2500.0,
        primary_savings_bal=18000.0,
        primary_invest_bal=5000.0,
        mortgage_amount=220_000.0,
        mortgage_own_funds=33_000.0,
        mortgage_rate=0.0185,
        mortgage_months=300,
    )
    defaults.update(kwargs)
    return build_input(**defaults)


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestSegmentStampedBeforeTransformation(unittest.TestCase):
    """Invariant A — remove_own_funds_and_add_liability stamps the segment
    while the input still contains only declared products."""

    def test_ftb_inferred_and_stamped(self):
        inp = _ftb_input()
        inp.make_usable()
        self.assertIsNone(inp.project.borrower_type)
        inp.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
        self.assertEqual(inp.project.borrower_type, "FTB")
        # And the post-transformation resolver now agrees (explicit wins),
        # despite the freshly appended "Primary Credit" product.
        self.assertEqual(_resolve_borrower_segment(inp), "FTB")

    def test_declared_credit_stamps_other(self):
        inp = _ftb_input()
        credit = InputProduct()
        credit.name = "Consumer Credit"
        credit.balance = -8_000.0
        credit.liability_type = "Constant"
        credit.liability_rate_per_year = 0.06
        credit.liability_remaining_maturity_in_months = 36
        inp.product_at_primary_list.append(credit)
        inp.make_usable()
        inp.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
        self.assertEqual(inp.project.borrower_type, "OTHER")

    def test_rentfuture_stamps_btl(self):
        inp = _ftb_input()
        rent = InputIncome()
        rent.type = "RentFuture"
        rent.amount = 900.0
        inp.project.income_list.append(rent)
        inp.make_usable()
        inp.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
        self.assertEqual(inp.project.borrower_type, "BTL")

    def test_explicit_borrower_type_is_never_overwritten(self):
        inp = _ftb_input()
        inp.project.borrower_type = "BTL"
        inp.make_usable()
        inp.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
        self.assertEqual(inp.project.borrower_type, "BTL")

    def test_regression_pretransformation_ftb_was_other_without_stamp(self):
        """Documents the original defect: resolving on the TRANSFORMED input
        without a stamp yields OTHER for a genuine FTB."""
        inp = _ftb_input()
        inp.make_usable()
        inp.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
        inp.project.borrower_type = None  # simulate the pre-fix world
        self.assertEqual(_resolve_borrower_segment(inp), "OTHER")


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestOffsetActivationMatrix(unittest.TestCase):
    """Invariant B — the offset activates for exactly the right
    (flag, scenario, segment, rent source) combinations."""

    @classmethod
    def setUpClass(cls):
        # C13+item-14 (2026-07-06): shipped default is now TRUE, so the
        # 'off' fixture must disable explicitly.
        cls.p_off = _params(OwnerOccupiedImputedRentEnabled=False)
        cls.p_on = _params(OwnerOccupiedImputedRentEnabled=True)

    def _offset(self, params, label, borrower_type=None, explicit_rent=None):
        inp = _ftb_input()
        if borrower_type is not None:
            inp.project.borrower_type = borrower_type
        if explicit_rent is not None:
            inp.project.current_monthly_rent = explicit_rent
        inp.make_usable()
        fin = SimulatorFinancesOfPerson()
        fin._initialize_counterfactual_rent_offset(inp, params, label)
        return fin._counterfactual_rent_offset

    def test_disabled_flag_is_inert(self):
        self.assertEqual(self._offset(self.p_off, "After"), 0.0)

    def test_before_scenario_never_offsets(self):
        self.assertEqual(self._offset(self.p_on, "Before"), 0.0)

    def test_legacy_callers_without_label_never_offset(self):
        self.assertEqual(self._offset(self.p_on, None), 0.0)

    def test_ftb_after_imputes_property_value_over_multiplier(self):
        mult = float(
            getattr(self.p_on, "owner_occupied_imputed_rent_multiplier", None)
            or getattr(self.p_on, "rental_property_multiplier", None)
            or Utils.RENTAL_PROPERTY_MULTIPLIER
        )
        expected = Utils.to_euro_amount((220_000.0 + 33_000.0) / mult)
        self.assertAlmostEqual(
            self._offset(self.p_on, "After", borrower_type="FTB"),
            expected, places=2,
        )

    def test_btl_never_offsets(self):
        self.assertEqual(
            self._offset(self.p_on, "After", borrower_type="BTL",
                         explicit_rent=850.0),
            0.0,
        )

    def test_other_without_stated_rent_does_not_impute(self):
        self.assertEqual(
            self._offset(self.p_on, "After", borrower_type="OTHER"), 0.0
        )

    def test_other_with_stated_rent_uses_it(self):
        self.assertAlmostEqual(
            self._offset(self.p_on, "After", borrower_type="OTHER",
                         explicit_rent=850.0),
            850.0, places=2,
        )

    def test_explicit_rent_overrides_imputation_for_ftb(self):
        self.assertAlmostEqual(
            self._offset(self.p_on, "After", borrower_type="FTB",
                         explicit_rent=1_234.0),
            1_234.0, places=2,
        )


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestPipelineSeparation(unittest.TestCase):
    """Invariant C — full-pipeline behaviour of the flag."""

    @classmethod
    def setUpClass(cls):
        # C13+item-14 (2026-07-06): shipped default is now TRUE, so the
        # 'off' fixture must disable explicitly.
        cls.p_off = _params(OwnerOccupiedImputedRentEnabled=False)
        cls.p_on = _params(OwnerOccupiedImputedRentEnabled=True)
        cls.r_off = run_simulation(_ftb_input(), cls.p_off)
        cls.r_on = run_simulation(_ftb_input(), cls.p_on)

    def test_before_clv_is_invariant_to_the_flag(self):
        self.assertEqual(
            self.r_off["clv_score_before"], self.r_on["clv_score_before"]
        )

    def test_ftb_rent_relief_increases_after_wealth(self):
        # Restored overdraft revenue means client welfare and lender margin
        # need not move together. Capture the actual cash-side After result.
        from unittest.mock import patch
        from backtest_runner import Simulator
        original = Simulator.get_client_potential_score
        wealth = []
        def capture(sim, inp, params, acquired, result, output, label):
            original(sim, inp, params, acquired, result, output, label)
            if label == 'After':
                wealth.append(result.total_balance_of_assets)
        with patch.object(Simulator, 'get_client_potential_score', capture):
            run_simulation(_ftb_input(), self.p_off)
            run_simulation(_ftb_input(), self.p_on)
        self.assertEqual(len(wealth), 2)
        self.assertGreater(wealth[1], wealth[0])

    def test_btl_client_is_untouched_by_the_flag(self):
        def _btl():
            inp = _ftb_input()
            rent = InputIncome()
            rent.type = "RentFuture"
            rent.amount = 900.0
            inp.project.income_list.append(rent)
            return inp
        r_off = run_simulation(_btl(), self.p_off)
        r_on = run_simulation(_btl(), self.p_on)
        self.assertEqual(r_off, r_on)


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestDefaultsAndRoundTrip(unittest.TestCase):
    """Invariant D — shipped config stays off; new keys survive the
    to_dict/from_dict round-trip used by scenario deep-copying."""

    def test_shipped_config_has_flag_enabled(self):
        # C13+item-14 (2026-07-06): the corrected housing counterfactual is
        # the defended commercial story, so the flag ships ON. Goldens were
        # regenerated once for the combined C13 recalibration + this flip
        # (cause-named). Disabling is now the deliberate act (A/B runs via
        # make_pilot_params --set OwnerOccupiedImputedRentEnabled=false).
        raw = json.loads(_PARAMS_PATH.read_text(encoding="utf-8"))
        self.assertIn("OwnerOccupiedImputedRentEnabled", raw)
        self.assertTrue(
            raw["OwnerOccupiedImputedRentEnabled"],
            "Flipping OwnerOccupiedImputedRentEnabled back to false changes "
            "After scores and reverts the defended narrative: regenerate "
            "golden fixtures together with any flip, per the working "
            "agreement.",
        )

    def test_parameters_default_is_falsy(self):
        p = Parameters.from_dict({})
        self.assertFalse(getattr(p, "owner_occupied_imputed_rent_enabled"))

    def test_parameters_round_trip(self):
        p = Parameters.from_dict({
            "OwnerOccupiedImputedRentEnabled": True,
            "OwnerOccupiedImputedRentMultiplier": 400.0,
        })
        d = p.to_dict()
        self.assertTrue(d["OwnerOccupiedImputedRentEnabled"])
        self.assertEqual(d["OwnerOccupiedImputedRentMultiplier"], 400.0)
        q = Parameters.from_dict(d)
        self.assertTrue(q.owner_occupied_imputed_rent_enabled)
        self.assertEqual(q.owner_occupied_imputed_rent_multiplier, 400.0)

    def test_project_current_monthly_rent_round_trip(self):
        proj = InputProject.from_dict(
            {"AmountCredit": 100_000.0, "CurrentMonthlyRent": 850.0}
        )
        copy = proj.deep_copy()
        self.assertEqual(copy.current_monthly_rent, 850.0)
        self.assertEqual(copy.to_dict()["CurrentMonthlyRent"], 850.0)


if __name__ == "__main__":
    unittest.main()