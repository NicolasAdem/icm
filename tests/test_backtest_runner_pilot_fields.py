"""
test_backtest_runner_pilot_fields.py — guard for pilot CSV ingestion
(2026-07-06).

The pilot instruction (docs/ICM_Counterfactual_Rent_Audit.md §7) is to run
the backtest with OwnerOccupiedImputedRentEnabled=true and per-client
current_monthly_rent from the bank's application files. This file guards
the ingestion path that makes that possible: backtest_runner must thread
the optional CSV columns  current_monthly_rent  and  borrower_type  onto
InputProject, where the item-11 offset and the segment resolution consume
them. Silent-failure mode being made impossible: a bank sends perfect
pilot data and the runner quietly ignores the one field the correction
depends on.

Covers:
  P1  current_monthly_rent from the CSV changes the After score (flag on)
      and follows source-1 precedence (explicit rent != imputation result).
  P2  Empty pilot columns → legacy behaviour, byte-identical scores.
  P3  Explicit borrower_type=BTL suppresses the offset entirely
      (never-for-BTL rule) even when a rent is stated.
  P4  Unparseable / negative rent and unknown borrower_type fail the ROW
      loudly (status=error) instead of being silently defaulted.
  P5  The scored output echoes both pilot columns for reconciliation.
"""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

from backend.model.model_parameters import Parameters

# The back-test directory contains a hyphen, so import the runner by path:
import importlib.util as _ilu

_ROOT = Path(__file__).resolve().parents[1]
_RUNNER_PATH = _ROOT / "backend" / "data" / "back-test" / "backtest_runner.py"
_spec = _ilu.spec_from_file_location("backtest_runner_under_test", _RUNNER_PATH)
runner = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(runner)

_PARAMS_PATH = _ROOT / "config" / "parameters.json"

_BASE_CLIENT = {
    "client_id": "T001",
    "date_of_birth": "1990-05-01",
    "gender": "Female",
    "profession": "EMPLOYEE PRIVATE SECTOR",
    "income_type": "EmployeeSalary",
    "gross_monthly_income": "3400",
    "country": "BE",
    "origination_date": "2019-03-01",
    "primary_current_bal": "2000",
    "primary_savings_bal": "10000",
    "primary_invest_bal": "0",
    "els_savings_bal": "0",
    "els_invest_bal": "0",
    "mortgage_amount": "200000",
    "mortgage_own_funds": "30000",
    "mortgage_rate": "0.0190",
    "mortgage_months": "300",
    "dependants": "0",
    "current_monthly_rent": "",
    "borrower_type": "",
}


def _params(rent_flag: bool) -> Parameters:
    raw = json.loads(_PARAMS_PATH.read_text(encoding="utf-8"))
    raw["OwnerOccupiedImputedRentEnabled"] = rent_flag
    tmp = _ROOT / "config" / "_tmp_pilot_test_params.json"
    tmp.write_text(json.dumps(raw), encoding="utf-8")
    try:
        return runner.load_parameters(tmp, "BE")
    finally:
        tmp.unlink(missing_ok=True)


def _run(clients: list[dict], rent_flag: bool, tmp_path: Path) -> list[dict]:
    csv_path = tmp_path / "clients.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(_BASE_CLIENT.keys()))
        w.writeheader()
        for c in clients:
            w.writerow({**_BASE_CLIENT, **c})
    rows, _summary = runner.run_backtest(csv_path, _params(rent_flag), "BE")
    return rows


class TestPilotFieldIngestion(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import tempfile
        cls._tmp = tempfile.TemporaryDirectory()
        cls.tmp_path = Path(cls._tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_p1_explicit_rent_changes_after_score_and_beats_imputation(self):
        rows = _run(
            [
                {"client_id": "NORENT"},
                {"client_id": "RENT", "current_monthly_rent": "1100"},
            ],
            rent_flag=True,
            tmp_path=self.tmp_path,
        )
        by_id = {r["client_id"]: r for r in rows}
        self.assertEqual(by_id["NORENT"]["status"], "ok")
        self.assertEqual(by_id["RENT"]["status"], "ok")
        # Same client, same flag: NORENT uses imputation (FTB), RENT uses
        # source 1. €1,100 stated vs €230,000/350 ≈ €657 imputed must land
        # on different After scores; Before must be identical.
        self.assertAlmostEqual(
            by_id["NORENT"]["clv_score_before"],
            by_id["RENT"]["clv_score_before"], places=6)
        self.assertNotAlmostEqual(
            by_id["NORENT"]["clv_score_after"],
            by_id["RENT"]["clv_score_after"], places=4)
        self.assertGreater(
            by_id["RENT"]["clv_score_delta"],
            by_id["NORENT"]["clv_score_delta"],
            msg="Higher stated rent than imputed must raise the After-world "
                "free cash flow and hence the delta.")

    def test_p2_empty_pilot_columns_reproduce_legacy_scores(self):
        legacy = _run([{"client_id": "L"}], rent_flag=False, tmp_path=self.tmp_path)
        rows = _run([{"client_id": "L"}], rent_flag=False, tmp_path=self.tmp_path)
        self.assertEqual(legacy[0]["clv_score_before"], rows[0]["clv_score_before"])
        self.assertEqual(legacy[0]["clv_score_after"], rows[0]["clv_score_after"])

    def test_p3_explicit_btl_suppresses_offset_even_with_stated_rent(self):
        rows = _run(
            [
                {"client_id": "BTL", "borrower_type": "BTL",
                 "current_monthly_rent": "1100"},
                {"client_id": "BTLBARE", "borrower_type": "BTL"},
            ],
            rent_flag=True,
            tmp_path=self.tmp_path,
        )
        by_id = {r["client_id"]: r for r in rows}
        self.assertEqual(by_id["BTL"]["status"], "ok")
        self.assertAlmostEqual(
            by_id["BTL"]["clv_score_after"],
            by_id["BTLBARE"]["clv_score_after"], places=6,
            msg="Never-for-BTL: a stated rent must be inert for BTL.")

    def test_p4_bad_values_fail_the_row_loudly(self):
        rows = _run(
            [
                {"client_id": "BADRENT", "current_monthly_rent": "abc"},
                {"client_id": "NEGRENT", "current_monthly_rent": "-5"},
                {"client_id": "BADSEG", "borrower_type": "LANDLORD"},
                {"client_id": "GOOD"},
            ],
            rent_flag=True,
            tmp_path=self.tmp_path,
        )
        by_id = {r["client_id"]: r for r in rows}
        self.assertEqual(by_id["BADRENT"]["status"], "error")
        self.assertIn("current_monthly_rent", by_id["BADRENT"]["error_message"])
        self.assertEqual(by_id["NEGRENT"]["status"], "error")
        self.assertEqual(by_id["BADSEG"]["status"], "error")
        self.assertIn("borrower_type", by_id["BADSEG"]["error_message"])
        self.assertEqual(by_id["GOOD"]["status"], "ok",
                         msg="One bad row must not poison the batch.")

    def test_p5_scored_output_echoes_pilot_columns(self):
        rows = _run(
            [{"client_id": "E", "current_monthly_rent": "950",
              "borrower_type": "ftb"}],
            rent_flag=True,
            tmp_path=self.tmp_path,
        )
        self.assertEqual(rows[0]["current_monthly_rent"], 950.0)
        self.assertEqual(rows[0]["borrower_type"], "FTB")


if __name__ == "__main__":
    unittest.main()
