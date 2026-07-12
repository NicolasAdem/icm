"""
test_golden_clock_pin.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Guards for the golden-clock pin introduced 2026-07-12.

Background: the simulators compute month-precise age from
Utils.get_date_of_today().  The golden fixtures therefore encode the date
they were generated on, and without a pinned clock the regression suite
breaks on any day-of-month >= a fixture DOB's day-of-month (first observed
2026-07-12: fixture 2, DOB day 12, 134 subtest failures from calendar drift
alone — zero code change involved).

The mechanism under guard:
  1. tests/fixtures/golden_reference_date.txt holds the goldens' date.
  2. conftest.py exports it as ICM_TODAY_OVERRIDE for the test session.
  3. Utils.get_date_of_today() honours the override.
  4. regenerate_golden.py rewrites the pin file on every regeneration.
"""

import os
import unittest
from datetime import date
from pathlib import Path

from model.utils import Utils

_HERE = Path(__file__).resolve().parent
_PIN_FILE = _HERE / "fixtures" / "golden_reference_date.txt"


class TestGoldenClockPin(unittest.TestCase):
    def test_pin_file_exists_and_parses(self):
        self.assertTrue(
            _PIN_FILE.is_file(),
            "golden_reference_date.txt missing — goldens are calendar-fragile "
            "without it (see module docstring).",
        )
        pinned = date.fromisoformat(_PIN_FILE.read_text(encoding="utf-8").strip())
        self.assertGreaterEqual(pinned, date(2026, 1, 1))

    def test_conftest_exported_the_pin(self):
        self.assertEqual(
            os.environ.get("ICM_TODAY_OVERRIDE"),
            _PIN_FILE.read_text(encoding="utf-8").strip(),
            "conftest.py did not export the golden reference date — the "
            "regression goldens will drift with the calendar.",
        )

    def test_utils_honours_the_override(self):
        pinned = date.fromisoformat(_PIN_FILE.read_text(encoding="utf-8").strip())
        self.assertEqual(Utils.get_date_of_today(), pinned)

    def test_invalid_override_falls_back_to_real_today(self):
        original = os.environ.get("ICM_TODAY_OVERRIDE")
        try:
            os.environ["ICM_TODAY_OVERRIDE"] = "not-a-date"
            self.assertEqual(Utils.get_date_of_today(), date.today())
        finally:
            if original is not None:
                os.environ["ICM_TODAY_OVERRIDE"] = original

    def test_unset_override_uses_real_today(self):
        original = os.environ.pop("ICM_TODAY_OVERRIDE", None)
        try:
            self.assertEqual(Utils.get_date_of_today(), date.today())
        finally:
            if original is not None:
                os.environ["ICM_TODAY_OVERRIDE"] = original


if __name__ == "__main__":
    unittest.main()
