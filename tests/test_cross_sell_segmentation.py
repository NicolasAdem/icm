"""
test_cross_sell_segmentation.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Guard suite for Session C: NBB borrower-segmented cross-sell and the two
fee-only ancillary insurance products (Mortgage Life Insurance, Home
Insurance).

Design invariants protected here:
  1. SEGMENT RESOLUTION — the real on-disk priors resolve segment-specific
     rates (FTB 0.9348 / Other 0.8718 / BTL 0.7368 for MLI) with fallback
     to the unsegmented rate.
  2. INFERENCE — RentFuture project income → BTL; no existing credit → FTB;
     existing credit → OTHER; explicit Project.BorrowerType wins.
  3. PRODUCTS — insurance products exist iff the client holds a mortgage,
     their fee equals FeePerYear x segment attach rate, and MLI expires at
     mortgage maturity.
  4. SEPARATION — insurance products carry no balance and never move
     net-worth scores or balance fields (fee revenue is CLV-only).
"""

import json
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ICM = next(p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists())
_PARAMS_PATH = _ICM / "config" / "parameters.json"
_INPUT_PATH = _HERE / "fixtures" / "input1.json"

try:
    from model.model_io import Input, Output, OutputResults          # type: ignore
    from simulators.simulator import Simulator                       # type: ignore
    from model.utils import Utils                                    # type: ignore
    from simulators.simulator_finances_of_person import (            # type: ignore
        SimulatorFinancesOfPerson,
        _get_segmented_attach_rate,
        _resolve_borrower_segment,
    )
    _STACK = True
except ImportError:
    _STACK = False


def _load_input(params):
    with open(_INPUT_PATH, encoding="utf-8") as fh:
        raw = json.load(fh)
    inp = Input.from_dict(raw)
    inp.make_usable()
    return inp


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestSegmentedRateResolution(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.params = Utils().retrieve_parameters(str(_PARAMS_PATH))

    def test_segment_specific_rates_from_disk_config(self):
        cases = {
            ("MortgageLifeInsuranceAttachRate", "FTB"):   0.9348,
            ("MortgageLifeInsuranceAttachRate", "OTHER"): 0.8718,
            ("MortgageLifeInsuranceAttachRate", "BTL"):   0.7368,
            ("HomeInsuranceAttachRate",         "FTB"):   0.9591,
            ("CurrentAccountAttachRate",        "BTL"):   0.8105,
        }
        for (key, seg), expected in cases.items():
            with self.subTest(key=key, segment=seg):
                rate = _get_segmented_attach_rate(self.params, "BE", key, seg)
                self.assertIsNotNone(rate, f"{key}/{seg} resolved to None")
                self.assertAlmostEqual(rate, expected, delta=0.02)

    def test_unknown_segment_falls_back_to_overall(self):
        overall = _get_segmented_attach_rate(
            self.params, "BE", "MortgageLifeInsuranceAttachRate", None
        )
        self.assertIsNotNone(overall)
        self.assertAlmostEqual(overall, 0.8707, delta=0.02)

    def test_non_be_country_returns_none(self):
        self.assertIsNone(_get_segmented_attach_rate(
            self.params, "NL", "MortgageLifeInsuranceAttachRate", "FTB"
        ))


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestBorrowerSegmentInference(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.params = Utils().retrieve_parameters(str(_PARAMS_PATH))

    def test_input1_infers_btl_from_rentfuture(self):
        inp = _load_input(self.params)
        self.assertEqual(_resolve_borrower_segment(inp), "BTL")

    def test_explicit_borrower_type_wins(self):
        inp = _load_input(self.params)
        inp.project.borrower_type = "FTB"
        self.assertEqual(_resolve_borrower_segment(inp), "FTB")

    def test_no_rent_no_existing_credit_infers_ftb(self):
        inp = _load_input(self.params)
        inp.project.income_list = []
        inp.product_at_primary_list = [
            p for p in inp.product_at_primary_list
            if "CREDIT" not in (p.name or "").upper()
        ]
        inp.product_elsewhere_list = [
            p for p in inp.product_elsewhere_list
            if "CREDIT" not in (p.name or "").upper()
            or "CARD" in (p.name or "").upper()
        ]
        self.assertEqual(_resolve_borrower_segment(inp), "FTB")

    def test_existing_credit_infers_other(self):
        inp = _load_input(self.params)
        inp.project.income_list = []   # not BTL; existing Primary Credit stays
        self.assertEqual(_resolve_borrower_segment(inp), "OTHER")


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestInsuranceProducts(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.params = Utils().retrieve_parameters(str(_PARAMS_PATH))

    def _init_finances(self, inp):
        fin = SimulatorFinancesOfPerson()
        fin.initialize(inp, self.params, None)
        return fin

    def test_insurance_products_created_for_mortgage_client(self):
        fin = self._init_finances(_load_input(self.params))
        names = {(p.name or "") for p in fin.product_list}
        self.assertIn("Mortgage Life Insurance", names)
        self.assertIn("Home Insurance", names)

    def test_no_insurance_without_credit(self):
        inp = _load_input(self.params)
        inp.product_at_primary_list = [
            p for p in inp.product_at_primary_list
            if "CREDIT" not in (p.name or "").upper()
        ]
        inp.product_elsewhere_list = [
            p for p in inp.product_elsewhere_list
            if "CREDIT" not in (p.name or "").upper()
        ]
        fin = self._init_finances(inp)
        names = {(p.name or "") for p in fin.product_list}
        self.assertNotIn("Mortgage Life Insurance", names)
        self.assertNotIn("Home Insurance", names)

    def test_fee_equals_parameter_times_segment_attach(self):
        fin = self._init_finances(_load_input(self.params))   # BTL client
        mli = next(p for p in fin.product_list if p.name == "Mortgage Life Insurance")
        pp = self.params.search_product_at_primary_using_name("Mortgage Life Insurance")
        fee_year = getattr(pp, "fee_per_year", 0.0)
        attach_btl = _get_segmented_attach_rate(
            self.params, "BE", "MortgageLifeInsuranceAttachRate", "BTL"
        )
        self.assertAlmostEqual(
            mli.fee_per_month, fee_year * attach_btl / 12.0, delta=0.02,
            msg="MLI monthly fee must equal FeePerYear x BTL attach / 12",
        )

    def test_mli_carries_credit_maturity_home_is_perpetual(self):
        fin = self._init_finances(_load_input(self.params))
        mli = next(p for p in fin.product_list if p.name == "Mortgage Life Insurance")
        home = next(p for p in fin.product_list if p.name == "Home Insurance")
        self.assertLess(mli.if_asset_maximum_growth_time_in_months, 99999)
        self.assertEqual(home.if_asset_maximum_growth_time_in_months, 99999)

    def test_insurance_has_zero_balance_and_zero_rates(self):
        fin = self._init_finances(_load_input(self.params))
        for name in ("Mortgage Life Insurance", "Home Insurance"):
            p = next(x for x in fin.product_list if x.name == name)
            self.assertEqual(p.balance, 0.0)
            self.assertEqual(p.transfer_rate_per_month, 0.0)
            self.assertEqual(p.if_asset_rate_per_month, 0.0)


@unittest.skipUnless(_STACK, "simulation stack not importable")
class TestClvEffectAndNetWorthSeparation(unittest.TestCase):
    """Insurance revenue must raise CLV and leave net worth untouched."""

    @staticmethod
    def _pipeline(params):
        with open(_INPUT_PATH, encoding="utf-8") as fh:
            raw = json.load(fh)
        inp = Input.from_dict(raw)
        inp.make_usable()
        ip = inp.deep_copy()
        sim = Simulator(); out = Output()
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

    def _run(self, zero_insurance_fees: bool):
        params = Utils().retrieve_parameters(str(_PARAMS_PATH))
        if zero_insurance_fees:
            for name in ("Mortgage Life Insurance", "Home Insurance"):
                pp = params.search_product_at_primary_using_name(name)
                if pp is not None:
                    pp.fee_per_year = 0.0
        return self._pipeline(params)

    def test_insurance_revenue_raises_clv(self):
        rb_off, rf_off = self._run(zero_insurance_fees=True)
        rb_on, rf_on = self._run(zero_insurance_fees=False)
        self.assertGreater(
            (rb_on.potential_score or 0.0), (rb_off.potential_score or 0.0),
            "Before CLV did not increase when insurance fees were enabled.",
        )
        self.assertGreater(
            (rf_on.potential_score or 0.0), (rf_off.potential_score or 0.0),
            "After CLV did not increase when insurance fees were enabled.",
        )

    def test_insurance_revenue_never_touches_net_worth(self):
        rb_off, rf_off = self._run(zero_insurance_fees=True)
        rb_on, rf_on = self._run(zero_insurance_fees=False)
        for off, on, label in ((rb_off, rb_on, "Before"), (rf_off, rf_on, "After")):
            with self.subTest(label=label):
                self.assertAlmostEqual(
                    off.score or 0.0, on.score or 0.0, delta=0.01,
                    msg=f"[{label}] net worth moved when insurance fees toggled.",
                )
                self.assertAlmostEqual(
                    off.total_balance_of_assets or 0.0,
                    on.total_balance_of_assets or 0.0, delta=0.01,
                )

    def test_ftb_attach_yields_higher_clv_with_identical_household_cash(self):
        def run_with_segment(seg):
            params = Utils().retrieve_parameters(str(_PARAMS_PATH))
            # B4: isolate attach fees. Segment-dependent rent relief otherwise
            # changes overdraft exposure and can reverse total lender margin.
            params.owner_occupied_imputed_rent_enabled = False
            with open(_INPUT_PATH, encoding="utf-8") as fh:
                raw = json.load(fh)
            inp = Input.from_dict(raw)
            inp.make_usable()
            inp.project.borrower_type = seg
            ip = inp.deep_copy()
            sim = Simulator(); out = Output()
            ra, rf = OutputResults(), OutputResults()
            ip.check_if_own_funds_is_somewhere_and_if_not_add_it()
            ip.check_if_future_income_there_and_if_so_move_to_project()
            sim.get_acquired(ip, params, ra, out)
            ip.check_if_acquired_is_somewhere_and_if_not_add_it(
                ra.total_balance_of_assets or 0.0, params
            )
            ia = ip.deep_copy()
            ia.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
            ia.check_if_future_income_there_and_if_so_move_to_income()
            sim.get_client_potential_score(ia, params, ra, rf, out, "After")
            return rf.potential_score or 0.0

        self.assertGreater(
            run_with_segment("FTB"), run_with_segment("BTL"),
            "With the same cash path, FTB ancillary fees must exceed BTL.",
        )


if __name__ == "__main__":
    unittest.main()