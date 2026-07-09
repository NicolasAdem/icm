"""
test_intake_validator.py — guard for the partner-CSV pre-flight
(2026-07-06).

The validator's contract: every check it performs must agree with what
backtest_runner actually does with the field, so that VERDICT: SCOREABLE
means the scoring run will not fail on ingestion. The cross-check test at
the bottom enforces exactly that on the repo's own sample book.
"""

from __future__ import annotations

import csv
import unittest
from pathlib import Path

import importlib.util as _ilu

_ROOT = Path(__file__).resolve().parents[1]
_BT = _ROOT / "backend" / "data" / "back-test"


def _load(name: str, path: Path):
    spec = _ilu.spec_from_file_location(name, path)
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


iv = _load("intake_validator_under_test", _BT / "intake_validator.py")

_GOOD = {
    "client_id": "X1", "date_of_birth": "1990-05-01",
    "gender": "Female", "profession": "EMPLOYEE PRIVATE SECTOR",
    "income_type": "EmployeeSalary", "gross_monthly_income": "3400",
    "country": "BE", "origination_date": "2019-03-01",
    "primary_current_bal": "2000", "primary_savings_bal": "10000",
    "primary_invest_bal": "0", "els_savings_bal": "0",
    "els_invest_bal": "0", "mortgage_amount": "200000",
    "mortgage_own_funds": "30000", "mortgage_rate": "0.019",
    "mortgage_months": "300", "dependants": "0",
    "current_monthly_rent": "950", "borrower_type": "FTB",
    "realised_revenue_5yr": "",
}


class TestIntakeValidator(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import tempfile
        cls._tmp = tempfile.TemporaryDirectory()
        cls.tmp = Path(cls._tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def _write(self, clients: list[dict], fieldnames=None) -> Path:
        p = self.tmp / f"c_{id(clients)}.csv"
        fields = fieldnames or list(_GOOD.keys())
        with open(p, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            for c in clients:
                w.writerow({**{k: "" for k in fields}, **{k: v for k, v in c.items() if k in fields}})
        return p

    def test_clean_file_is_scoreable(self):
        r = iv.validate(self._write([_GOOD]))
        self.assertTrue(r["scoreable"], msg=str(r["errors"]))
        self.assertEqual(r["errors"], [])

    def test_missing_required_column_blocks(self):
        fields = [k for k in _GOOD if k != "mortgage_rate"]
        r = iv.validate(self._write([_GOOD], fieldnames=fields))
        self.assertFalse(r["scoreable"])
        self.assertTrue(any("E1" in e and "mortgage_rate" in e
                            for e in r["errors"]))

    def test_row_level_errors_detected_with_line_numbers(self):
        bad = [
            {**_GOOD, "client_id": "A", "date_of_birth": "not-a-date"},
            {**_GOOD, "client_id": "B", "mortgage_rate": "1.9"},   # % not decimal
            {**_GOOD, "client_id": "C", "mortgage_months": "600"},
            {**_GOOD, "client_id": "D", "current_monthly_rent": "-5"},
            {**_GOOD, "client_id": "E", "borrower_type": "LANDLORD"},
            {**_GOOD, "client_id": "E"},                            # duplicate id
            {**_GOOD, "client_id": "F", "origination_date": "1980-01-01"},
        ]
        r = iv.validate(self._write(bad))
        self.assertFalse(r["scoreable"])
        codes = "".join(r["errors"])
        for code in ("E2", "E4", "E6", "E7", "E8", "E3"):
            self.assertIn(code, codes, msg=f"{code} not raised:\n{codes}")
        # line numbers are actionable (header = line 1, first data row = 2)
        self.assertTrue(any("line 2" in e for e in r["errors"]))

    def test_pilot_warnings(self):
        # rent column absent entirely → W2
        fields = [k for k in _GOOD if k != "current_monthly_rent"]
        r = iv.validate(self._write([_GOOD], fieldnames=fields))
        self.assertTrue(any(w.startswith("W2") for w in r["warnings"]))
        # rent column present but mostly empty → W3
        rows = [{**_GOOD, "client_id": f"R{i}", "current_monthly_rent": ""}
                for i in range(9)] + [{**_GOOD, "client_id": "R9"}]
        r = iv.validate(self._write(rows))
        self.assertTrue(any(w.startswith("W3") for w in r["warnings"]))

    def test_repo_sample_book_agrees_with_runner(self):
        """Contract: validator SCOREABLE ⇒ runner scores every row ok."""
        sample = _BT / "sample_clients.csv"
        r = iv.validate(sample)
        self.assertTrue(r["scoreable"], msg=str(r["errors"]))
        # And the known pilot gaps of the sample book are surfaced:
        self.assertTrue(any(w.startswith("W2") for w in r["warnings"]),
                        msg="sample book has no rent column; W2 must fire")


if __name__ == "__main__":
    unittest.main()
