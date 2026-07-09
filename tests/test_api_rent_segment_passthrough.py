"""
test_api_rent_segment_passthrough.py — Guards for the 2026-07-09 fixes.

Three defects are pinned here so they cannot silently return:

1. LIVE-PIPELINE RENT/SEGMENT GAP. InputProject has carried
   `current_monthly_rent` (item-11 priority-1 rent source) and
   `borrower_type` (explicit NBB segment) since the counterfactual-rent
   audit, and the back-test CSV path sets both — but app.py's
   _build_input never read them from the HTTP request and the frontend
   never sent them. Through the web UI, FTBs could only ever get the
   imputed rent, the OTHER segment silently got NO offset (the exact
   bias class item 11 removed), and BTL could not be declared.
   Fix: `currentMonthlyRent` and `borrowerType` are now accepted by the
   API (validated in input_validator.py, parsed in _build_input) and
   sent by frontend/js/payload.js.

2. BTL-BY-DEFAULT FORM BUG. frontend/icm_frontend.html shipped
   projectRentFuture with value="375", so every default-form client
   declared rental income and _resolve_borrower_segment inferred BTL —
   disabling the counterfactual rent offset and applying BTL attach
   rates for what users believed was an owner-occupied simulation.
   Fix: the default is 0 (owner-occupied), matching input_validator's
   documented default.

3. regenerate_golden.py ARGV FOOTGUN. The script ignored argv, so
   `--help` silently regenerated BOTH golden fixtures (a documented
   environment gotcha since the 2026-07-07 handover). Fix: any argument
   now prints usage and exits without touching fixtures.

Tests 1a-1d exercise the Flask test client end-to-end (request JSON →
validator → _build_input → InputProject), the same layering as
test_icm_api.py. Tests in classes 2 and 3 parse the shipped frontend
files / run the script as a subprocess, following the pattern of
test_static_professions_fallback.py (frontend files are parsed at run
time so drift fails a named test).
"""

import hashlib
import re
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Optional

_HERE = Path(__file__).resolve().parent   # icm/tests/
_ICM = _HERE.parent                       # icm/

for _p in (str(_ICM), str(_ICM / "backend")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

_APP_AVAILABLE: bool = False
_APP_ERROR: Optional[str] = None
_app_module: object = None

try:
    import app as _app_module  # type: ignore[no-redef]

    _APP_AVAILABLE = True
except Exception as _e:  # pragma: no cover - environment guard
    _APP_ERROR = f"app.py could not be imported: {_e}"

_FRONTEND_HTML = _ICM / "frontend" / "icm_frontend.html"
_PAYLOAD_JS = _ICM / "frontend" / "js" / "payload.js"
_REGEN_SCRIPT = _ICM / "regenerate_golden.py"
_FIXTURES = _HERE / "fixtures"


def _valid_body(**overrides) -> dict:
    """A minimal valid /simulate body with an owner-occupied project."""
    body = {
        "birthDate": "1990-05-10",
        "gender": "Male",
        "dependants": 0,
        "incomeList": [
            {
                "type": "EmployeeSalary",
                "profession": "EMPLOYEE PRIVATE SECTOR",
                "amount": 3400.0,
                "fractionOfTime": 1.0,
            }
        ],
        "primaryCurrentBal": 5000.0,
        "primarySavingsBal": 15000.0,
        "hasProject": True,
        "projectOwnFunds": 25000.0,
        "projectCredit": 150000.0,
        "projectRate": 0.028,
        "projectMonths": 240,
    }
    body.update(overrides)
    return body


@unittest.skipUnless(_APP_AVAILABLE, _APP_ERROR or "app import failed")
class TestRentAndSegmentPassthrough(unittest.TestCase):
    """1a-1d: currentMonthlyRent / borrowerType flow through _build_input."""

    @classmethod
    def setUpClass(cls):
        # _get_parameters_for_request reads flask.g (institution overrides),
        # so it needs an active request context even in tests.
        with _app_module.app.test_request_context("/simulate"):  # type: ignore[union-attr]
            cls.params = _app_module._get_parameters_for_request()  # type: ignore[union-attr]

    def _build(self, body):
        input_obj, _warnings = _app_module._build_input(body, self.params)  # type: ignore[union-attr]
        return input_obj

    def test_current_monthly_rent_reaches_project(self):
        """1a: an explicit stated rent lands on InputProject verbatim."""
        input_obj = self._build(_valid_body(currentMonthlyRent=925.0))
        self.assertAlmostEqual(
            input_obj.project.current_monthly_rent, 925.0, places=2,
            msg="currentMonthlyRent from the request must reach "
                "InputProject.current_monthly_rent — this is item-11's "
                "priority-1 rent source for the live pipeline.",
        )

    def test_absent_rent_stays_none(self):
        """1a-bis: no stated rent → attribute stays None (imputation path)."""
        input_obj = self._build(_valid_body())
        self.assertIsNone(input_obj.project.current_monthly_rent)

    def test_borrower_type_explicit_wins(self):
        """1b: an explicit segment is honoured and normalised."""
        for raw, expected in (("BTL", "BTL"), ("ftb", "FTB"), (" other ", "OTHER")):
            with self.subTest(raw=raw):
                input_obj = self._build(_valid_body(borrowerType=raw))
                self.assertEqual(input_obj.project.borrower_type, expected)

    def test_empty_borrower_type_means_infer(self):
        """1b-bis: empty string = "Auto (infer)" → left for inference."""
        input_obj = self._build(_valid_body(borrowerType=""))
        # _build_input must not stamp anything; segment stamping happens
        # later in Input.transform (segment-stamping fix, 2026-07-04).
        self.assertIsNone(input_obj.project.borrower_type)

    def test_validator_rejects_bad_values(self):
        """1c: negative rent and unknown segment are 400-level errors."""
        from engines.input_validator import validate_simulate_request

        errors = validate_simulate_request(
            _valid_body(currentMonthlyRent=-5), age_of_start=25
        )
        self.assertTrue(
            any("currentMonthlyRent" in e for e in errors),
            f"negative currentMonthlyRent must be rejected, got: {errors}",
        )
        errors = validate_simulate_request(
            _valid_body(borrowerType="LANDLORD"), age_of_start=25
        )
        self.assertTrue(
            any("borrowerType" in e for e in errors),
            f"unknown borrowerType must be rejected, got: {errors}",
        )

    def test_simulate_endpoint_accepts_new_fields(self):
        """1d: end-to-end 200 through the Flask test client."""
        _app_module.app.config["TESTING"] = True  # type: ignore[union-attr]
        client = _app_module.app.test_client()  # type: ignore[union-attr]
        resp = client.post(
            "/simulate",
            json=_valid_body(currentMonthlyRent=850.0, borrowerType="FTB"),
        )
        self.assertEqual(
            resp.status_code, 200,
            f"/simulate with the new fields must succeed, "
            f"got {resp.status_code}: {resp.get_data(as_text=True)[:300]}",
        )


class TestFrontendShipsTheFields(unittest.TestCase):
    """2: parse the shipped frontend so UI drift fails a named test."""

    def test_payload_js_sends_both_fields(self):
        src = _PAYLOAD_JS.read_text(encoding="utf-8")
        self.assertIn("currentMonthlyRent", src,
                      "payload.js no longer sends currentMonthlyRent — "
                      "the live pipeline loses item-11's stated-rent source.")
        self.assertIn("borrowerType", src,
                      "payload.js no longer sends borrowerType.")

    def test_form_has_both_inputs(self):
        html = _FRONTEND_HTML.read_text(encoding="utf-8")
        self.assertIn('id="currentMonthlyRent"', html)
        self.assertIn('id="borrowerType"', html)

    def test_rent_future_defaults_to_owner_occupied(self):
        """The BTL-by-default bug: projectRentFuture must default to 0."""
        html = _FRONTEND_HTML.read_text(encoding="utf-8")
        m = re.search(
            r'id="projectRentFuture"[^>]*\bvalue="([^"]*)"', html
        )
        self.assertIsNotNone(m, "projectRentFuture input not found in form")
        self.assertEqual(
            m.group(1), "0",
            "projectRentFuture must default to 0 (owner-occupied). A "
            "positive default makes _resolve_borrower_segment infer BTL "
            "for every default-form client, silently disabling the "
            "counterfactual rent offset and applying BTL attach rates.",
        )


class TestRegenerateGoldenArgvGuard(unittest.TestCase):
    """3: `regenerate_golden.py --help` must NOT touch the fixtures."""

    @staticmethod
    def _fixture_hashes() -> dict:
        return {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(_FIXTURES.glob("output*.json"))
        }

    def test_help_flag_is_safe(self):
        if not _REGEN_SCRIPT.exists():
            self.skipTest(f"{_REGEN_SCRIPT} not found")
        before = self._fixture_hashes()
        self.assertTrue(before, "no golden output fixtures found to guard")
        proc = subprocess.run(
            [sys.executable, str(_REGEN_SCRIPT), "--help"],
            capture_output=True, text=True, timeout=120, cwd=str(_ICM),
        )
        after = self._fixture_hashes()
        self.assertEqual(
            before, after,
            "`regenerate_golden.py --help` modified the golden fixtures — "
            "the argv footgun is back. The script must exit without "
            "regenerating when ANY argument is passed.",
        )
        self.assertEqual(proc.returncode, 0,
                         "--help should exit 0 after printing usage")

    def test_unknown_arg_refuses(self):
        if not _REGEN_SCRIPT.exists():
            self.skipTest(f"{_REGEN_SCRIPT} not found")
        before = self._fixture_hashes()
        proc = subprocess.run(
            [sys.executable, str(_REGEN_SCRIPT), "--surprise"],
            capture_output=True, text=True, timeout=120, cwd=str(_ICM),
        )
        self.assertEqual(before, self._fixture_hashes(),
                         "an unknown argument must not regenerate fixtures")
        self.assertNotEqual(proc.returncode, 0,
                            "unknown arguments should exit non-zero")


class TestScoringModeWhitelist(unittest.TestCase):
    """4: _calculate_present_value must reject unknown scoring modes.

    Backlog item (current-state.txt, closed 2026-07-09): any unrecognised
    definition_of_score used to fall through silently to the legacy
    total-balance branch, so a typo would score discounted balances
    instead of bank profit with no error anywhere.
    """

    def _finances(self):
        from simulators.simulator_finances_of_person import (
            SimulatorFinancesOfPerson,
        )
        fin = SimulatorFinancesOfPerson()
        fin.discount_rate_per_month = 0.008
        fin.product_list = []
        return fin

    def test_unknown_mode_raises(self):
        fin = self._finances()
        for bad in ("SumOfPotentialProfits", "networth", "TotalBalance",
                    "", None):
            with self.subTest(mode=bad):
                with self.assertRaises(ValueError, msg=(
                    f"definition_of_score={bad!r} must raise, not silently "
                    f"fall through to the balance branch")):
                    fin._calculate_present_value(0.0, 1, bad)

    def test_known_modes_accepted_case_insensitively(self):
        fin = self._finances()
        # "SumOfPotentialProfit" = forward CLV pass; "Potential" =
        # acquired balance pass — the two modes simulator.py actually uses.
        for good in ("SumOfPotentialProfit", "SUMOFPOTENTIALPROFIT",
                     "Potential", "POTENTIAL"):
            with self.subTest(mode=good):
                # Empty product list → 0.0 either way; no exception is the point.
                result = fin._calculate_present_value(0.0, 1, good)
                self.assertEqual(result, 0.0)


if __name__ == "__main__":
    unittest.main()
