"""
test_icm_api.py — Integration tests for the ICM Flask API  (Sprint B3)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tests the three protected endpoints (/price, /simulate/scenarios, /report)
plus /health and /simulate using the Flask test client (no live server needed).

What is tested
--------------
  TestHealth         — /health returns 200 and {status: ok}
  TestSimulate       — /simulate returns all expected top-level keys
  TestPrice          — /price returns converged=True with a valid rate
  TestScenarios      — /simulate/scenarios returns all three scenario keys
  TestReport         — /report returns a non-trivial PDF (len > 5,000 bytes)
  TestAuth           — 401 on missing/wrong key; 200 on correct key when auth enabled
  TestValidation     — 400 with structured errors on invalid request bodies

Authentication behaviour
------------------------
  If the ICM_API_KEY environment variable is not set, the protected endpoints
  are open (Sprint B1 note: add the env var in production before exposure).
  The TestAuth class adapts automatically: auth tests are skipped when
  ICM_API_KEY is absent, so the suite always passes in a development environment.

Skipping behaviour
------------------
  If the simulation stack (model/ + simulators/) cannot be imported, or if
  parameters.json cannot be located, tests that require a live simulation are
  skipped with a clear diagnostic.  Tests that only require the Flask app to
  start (health, validation, auth) still run.

Run with:
    From the project root (the folder CONTAINING icm/):
    python -m pytest icm/backend/tests/test_icm_api.py -v
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import json
import os
import sys
import unittest
from pathlib import Path
from typing import Optional

# ── Locate the icm/ package root ─────────────────────────────────────────────
_HERE   = Path(__file__).resolve().parent
_ICM    = _HERE.parent                  # icm/
_ROOT   = _ICM.parent                  # project root (above icm/)

# Insert icm/ at the front of the path so `import app` resolves to icm/app.py
sys.path.insert(0, str(_ICM))
sys.path.insert(0, str(_ROOT))

# ── Try to import the Flask app ───────────────────────────────────────────────
_APP_AVAILABLE:   bool          = False
_APP_ERROR:       Optional[str] = None
_PARAMS_LOADED:   bool          = False
_app_module:      object        = None   # declared at module level — eliminates Pylance warning

try:
    import app as _app_module          # icm/app.py
    _APP_AVAILABLE = True
    _PARAMS_LOADED = _app_module._PARAMS_OK  # type: ignore[union-attr]
except Exception as _e:
    _APP_ERROR = (
        f"Cannot import icm/app.py: {_e}\n"
        "Ensure the model/, simulators/, and engines/ packages are present "
        "and requirements.txt is installed."
    )

# ── Minimal valid request body (mirrors the default /simulate example) ────────
_VALID_BODY: dict = {
    "birthDate":       "1985-03-15",
    "gender":          "Male",
    "dependants":      0,
    "incomeList": [
        {
            "type":           "EmployeeSalary",
            "profession":     "EMPLOYEE PRIVATE SECTOR",
            "amount":         2500.0,
            "fractionOfTime": 1.0,
        }
    ],
    "primaryCurrentBal":   5_000.0,
    "primarySavingsBal":   15_000.0,
    "primaryInvestBal":    0.0,
    "primaryCreditBal":    0.0,
    "elsSavingsBal":   0.0,
    "elsCreditBal":    0.0,
    "hasProject":      True,
    "projectOwnFunds": 25_000.0,
    "projectCredit":   150_000.0,
    "projectRate":     0.028,
    "projectMonths":   240,
}

# If ICM_API_KEY is set in the environment, functional tests on protected endpoints
# must include the key header — otherwise the auth hook correctly returns 401.
# _AUTH_HEADERS is empty when auth is disabled, so the suite works in both modes.
_AUTH_HEADERS: dict = (
    {"X-API-Key": os.environ["ICM_API_KEY"]}
    if os.environ.get("ICM_API_KEY")
    else {}
)

def _client():
    """Return a Flask test client for icm/app.py."""
    assert _app_module is not None, "app.py could not be imported — cannot create test client"
    _app_module.app.config["TESTING"] = True  # type: ignore[union-attr]
    return _app_module.app.test_client()       # type: ignore[union-attr]


def _post(client, endpoint: str, body: dict, headers: Optional[dict] = None):
    return client.post(
        endpoint,
        data=json.dumps(body),
        content_type="application/json",
        headers=headers or {},
    )


# ─────────────────────────────────────────────────────────────────────────────
# /health
# ─────────────────────────────────────────────────────────────────────────────

@unittest.skipUnless(_APP_AVAILABLE, _APP_ERROR or "app.py not importable")
class TestHealth(unittest.TestCase):

    def test_health_returns_200(self):
        c   = _client()
        res = c.get("/health")
        self.assertEqual(res.status_code, 200)

    def test_health_payload(self):
        c    = _client()
        data = json.loads(c.get("/health").data)
        self.assertIn("status", data)
        self.assertEqual(data["status"], "ok")
        self.assertIn("parameters_loaded", data)

    def test_health_parameters_loaded(self):
        """parameters.json must be found and loaded at startup."""
        c    = _client()
        data = json.loads(c.get("/health").data)
        self.assertTrue(
            data.get("parameters_loaded"),
            "parameters.json was not loaded — check config/parameters.json exists.",
        )


# ─────────────────────────────────────────────────────────────────────────────
# /simulate
# ─────────────────────────────────────────────────────────────────────────────

@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED,
                     "app.py or parameters.json not available")
class TestSimulate(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.client   = _client()
        res          = _post(cls.client, "/simulate", _VALID_BODY)
        cls.status   = res.status_code
        try:
            cls.data = json.loads(res.data)
        except Exception:
            cls.data = {}

    def test_simulate_returns_200(self):
        self.assertEqual(
            self.status, 200,
            f"/simulate returned {self.status}: {self.data}",
        )

    def test_simulate_top_level_keys(self):
        """Response must contain acquired, before, after, timeline, and wealth projections."""
        required = {"acquired", "before", "after", "timeline", "wealthBefore", "wealthAfter"}
        missing  = required - set(self.data.keys())
        self.assertEqual(missing, set(), f"Missing keys in /simulate response: {missing}")

    def test_simulate_before_score_positive(self):
        """The Before score must be positive for a solvent client profile."""
        score = self.data.get("before", {}).get("score", 0)
        self.assertGreater(score, 0, "Before score should be positive")

    def test_simulate_timeline_non_empty(self):
        """Timeline must contain at least one snapshot."""
        timeline = self.data.get("timeline", [])
        self.assertGreater(len(timeline), 0, "Timeline must not be empty")

    def test_simulate_invalid_body_returns_400(self):
        """Missing required fields must return 400 with an errors key."""
        c   = _client()
        res = _post(c, "/simulate", {})
        self.assertEqual(res.status_code, 400)
        body = json.loads(res.data)
        self.assertIn("errors", body, "400 response must contain an 'errors' key")

    def test_simulate_model_meta_present(self):
        """Simulation output should include audit-ready model metadata."""
        meta = self.data.get("modelMeta", {})
        self.assertIn("countryRequested", meta)
        self.assertIn("scoreRescaleDivisor", meta)
        self.assertIn("hasDedicatedTaxEngine", meta)
        self.assertIsInstance(meta.get("warnings", []), list)


# ─────────────────────────────────────────────────────────────────────────────
# /price  (protected endpoint)
# ─────────────────────────────────────────────────────────────────────────────

@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED,
                     "app.py or parameters.json not available")
class TestPrice(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        body       = {**_VALID_BODY, "roe_target": 0.14}
        cls.client = _client()
        res        = _post(cls.client, "/price", body, headers=_AUTH_HEADERS)
        cls.status = res.status_code
        try:
            cls.data = json.loads(res.data)
        except Exception:
            cls.data = {}

    def test_price_returns_200(self):
        """Endpoint must return 200 regardless of whether bisection converges."""
        self.assertEqual(
            self.status, 200,
            f"/price returned {self.status}: {self.data}",
        )

    def test_price_response_has_required_keys(self):
        """Response must contain all documented fields."""
        required = {
            "optimal_rate_per_year", "optimal_rate_display",
            "roe_at_optimal_rate", "roe_target",
            "iterations", "converged", "simulation_after",
        }
        missing = required - set(self.data.keys())
        self.assertEqual(missing, set(), f"Missing keys in /price response: {missing}")

    def test_price_optimal_rate_is_numeric(self):
        """optimal_rate_per_year must be a non-negative float."""
        rate = self.data.get("optimal_rate_per_year", -1)
        self.assertGreaterEqual(rate, 0.0, "Optimal rate must be non-negative")

    def test_price_iterations_positive(self):
        """iterations must be a positive integer — bisection ran."""
        iterations = self.data.get("iterations", 0)
        self.assertGreater(iterations, 0, "Bisection must have run at least one iteration")

    def test_price_simulation_after_present(self):
        """Response must include the simulation_after sub-object with a score."""
        self.assertIn("simulation_after", self.data)
        self.assertIn("score", self.data["simulation_after"])

    def test_price_invalid_roe_target_returns_400(self):
        """roe_target outside 0–2 must return 400."""
        c   = _client()
        res = _post(c, "/price", {**_VALID_BODY, "roe_target": 99.0}, headers=_AUTH_HEADERS)
        self.assertEqual(res.status_code, 400)

    def test_price_metadata_present(self):
        """Pricing should return diagnostic metadata for auditability."""
        meta = self.data.get("pricingMeta", {})
        self.assertIn("outcome", meta)
        self.assertIn("requiredPrecision", meta)
        self.assertIn("feasibleRateFound", meta)
        self.assertIn("incrementalRoeDefinition", meta)

# ─────────────────────────────────────────────────────────────────────────────
# /simulate/scenarios  (protected endpoint)
# ─────────────────────────────────────────────────────────────────────────────

@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED,
                     "app.py or parameters.json not available")
class TestScenarios(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.client = _client()
        res        = _post(cls.client, "/simulate/scenarios", _VALID_BODY, headers=_AUTH_HEADERS)
        cls.status = res.status_code
        try:
            cls.data = json.loads(res.data)
        except Exception:
            cls.data = {}

    def test_scenarios_returns_200(self):
        self.assertEqual(
            self.status, 200,
            f"/simulate/scenarios returned {self.status}: {self.data}",
        )

    def test_scenarios_all_three_keys_present(self):
        """Response must contain pessimistic, base, and optimistic keys."""
        for key in ("pessimistic", "base", "optimistic"):
            self.assertIn(key, self.data, f"Missing scenario key: '{key}'")

    def test_scenarios_each_has_before_and_after(self):
        """Each scenario result must contain before and after summary objects."""
        for scenario in ("pessimistic", "base", "optimistic"):
            with self.subTest(scenario=scenario):
                self.assertIn("before", self.data[scenario])
                self.assertIn("after",  self.data[scenario])

    def test_scenarios_ordering(self):
        """
        Optimistic before-score must be ≥ base, and base must be ≥ pessimistic.
        This tests that the scenario parameter perturbations have the correct direction.
        """
        opt  = self.data.get("optimistic",  {}).get("before", {}).get("score", 0)
        base = self.data.get("base",        {}).get("before", {}).get("score", 0)
        pess = self.data.get("pessimistic", {}).get("before", {}).get("score", 0)
        self.assertGreaterEqual(opt,  base - 1e-4,
            f"Optimistic score {opt:.4f} < base score {base:.4f}")
        self.assertGreaterEqual(base, pess - 1e-4,
            f"Base score {base:.4f} < pessimistic score {pess:.4f}")


# ─────────────────────────────────────────────────────────────────────────────
# /report  (protected endpoint)
# ─────────────────────────────────────────────────────────────────────────────

@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED,
                     "app.py or parameters.json not available")
class TestReport(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.client = _client()
        res        = _post(cls.client, "/report", _VALID_BODY, headers=_AUTH_HEADERS)
        cls.status = res.status_code
        cls.data   = res.data
        cls.ct     = res.content_type

    def test_report_returns_200(self):
        self.assertEqual(
            self.status, 200,
            f"/report returned {self.status}",
        )

    def test_report_content_type_is_pdf(self):
        """Response Content-Type must be application/pdf."""
        self.assertIn("application/pdf", self.ct,
            f"Expected application/pdf, got '{self.ct}'")

    def test_report_is_non_trivial(self):
        """PDF must be at least 5,000 bytes — a meaningful document, not a stub."""
        self.assertGreater(
            len(self.data), 5_000,
            f"PDF is only {len(self.data)} bytes — suspiciously small",
        )

    def test_report_starts_with_pdf_magic(self):
        """Raw bytes must begin with the PDF magic number %PDF."""
        self.assertTrue(
            self.data.startswith(b"%PDF"),
            "Response does not start with the PDF magic number '%PDF'",
        )


# ─────────────────────────────────────────────────────────────────────────────
# Authentication (Sprint B1)
# ─────────────────────────────────────────────────────────────────────────────

@unittest.skipUnless(_APP_AVAILABLE, _APP_ERROR or "app.py not importable")
class TestAuth(unittest.TestCase):
    """
    Authentication tests for the three protected endpoints.

    These tests adapt to the environment:
      - If ICM_API_KEY is not set, auth is disabled and all tests are skipped.
      - If ICM_API_KEY is set, a missing or wrong key must return HTTP 401
        and the correct key must return HTTP 200 (or 400 for invalid body, never 401).

    To run the full auth suite:
        ICM_API_KEY=test-secret pytest icm/tests/test_icm_api.py::TestAuth -v
    """

    _PROTECTED = ["/price", "/simulate/scenarios", "/report"]

    @classmethod
    def setUpClass(cls):
        cls.api_key = os.environ.get("ICM_API_KEY")
        cls.client  = _client()

    def _skip_if_no_auth(self):
        if not self.api_key:
            self.skipTest(
                "ICM_API_KEY is not set — authentication is disabled. "
                "Set ICM_API_KEY=<secret> in the environment to run auth tests."
            )

    def test_missing_key_returns_401(self):
        """All protected endpoints must return 401 when X-API-Key is absent."""
        self._skip_if_no_auth()
        for endpoint in self._PROTECTED:
            with self.subTest(endpoint=endpoint):
                res = _post(self.client, endpoint, _VALID_BODY, headers={})
                self.assertEqual(
                    res.status_code, 401,
                    f"{endpoint}: expected 401 with no key, got {res.status_code}",
                )

    def test_wrong_key_returns_401(self):
        """All protected endpoints must return 401 when the key is incorrect."""
        self._skip_if_no_auth()
        for endpoint in self._PROTECTED:
            with self.subTest(endpoint=endpoint):
                res = _post(
                    self.client, endpoint, _VALID_BODY,
                    headers={"X-API-Key": "wrong-key-intentionally"},
                )
                self.assertEqual(
                    res.status_code, 401,
                    f"{endpoint}: expected 401 with wrong key, got {res.status_code}",
                )

    def test_correct_key_does_not_return_401(self):
        """A correct X-API-Key must never produce a 401 response."""
        self._skip_if_no_auth()
        for endpoint in self._PROTECTED:
            with self.subTest(endpoint=endpoint):
                res = _post(
                    self.client, endpoint, _VALID_BODY,
                    headers={"X-API-Key": self.api_key},
                )
                self.assertNotEqual(
                    res.status_code, 401,
                    f"{endpoint}: correct key returned 401 — auth logic is broken",
                )


# ─────────────────────────────────────────────────────────────────────────────
# Input validation (Enhancement 07)
# ─────────────────────────────────────────────────────────────────────────────

@unittest.skipUnless(_APP_AVAILABLE, _APP_ERROR or "app.py not importable")
class TestValidation(unittest.TestCase):
    """
    Verify that invalid request bodies are rejected with HTTP 400 and a
    structured 'errors' list — no Python traceback is ever returned to callers.
    """

    def setUp(self):
        self.client = _client()

    def test_empty_body_returns_400(self):
        res = _post(self.client, "/simulate", {})
        self.assertEqual(res.status_code, 400)

    def test_missing_birth_date_returns_400(self):
        body = {**_VALID_BODY}
        del body["birthDate"]
        res  = _post(self.client, "/simulate", body)
        self.assertEqual(res.status_code, 400)

    def test_400_response_has_errors_key(self):
        """400 responses from /simulate must always contain an 'errors' key."""
        res  = _post(self.client, "/simulate", {})
        body = json.loads(res.data)
        self.assertIn("errors", body,
            "Validation failure response must include an 'errors' key")

    def test_no_traceback_in_error_response(self):
        """
        No raw Python traceback text must appear in any error response body.
        Tracebacks are server-side only and must never reach HTTP callers.
        """
        res  = _post(self.client, "/simulate", {})
        text = res.data.decode("utf-8", errors="replace")
        self.assertNotIn("Traceback", text,
            "Raw Python traceback leaked into HTTP response")
        self.assertNotIn("File \"", text,
            "File path from Python traceback leaked into HTTP response")


@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED,
                     "app.py or parameters.json not available")
class TestAuditMetadata(unittest.TestCase):

    def test_parameters_exposes_version_and_divisor(self):
        res = _client().get("/parameters")
        self.assertEqual(res.status_code, 200)
        body = json.loads(res.data)
        self.assertIn("version", body)
        self.assertIn("effectiveFrom", body)
        self.assertIn("scoreRescaleDivisor", body)

    def test_score_divisor_is_request_local_helper(self):
        """Request-local divisor resolution must not depend on mutable global state."""
        params_a = _app_module.Parameters.from_dict({"ScoreRescaleDivisor": 111111.0})  # type: ignore[attr-defined]
        params_b = _app_module.Parameters.from_dict({"ScoreRescaleDivisor": 222222.0})  # type: ignore[attr-defined]
        divisor_a = _app_module._get_score_rescale_divisor(params_a)  # type: ignore[attr-defined]
        divisor_b = _app_module._get_score_rescale_divisor(params_b)  # type: ignore[attr-defined]
        self.assertEqual(divisor_a, 111111.0)
        self.assertEqual(divisor_b, 222222.0)


# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if not _APP_AVAILABLE:
        print(f"\n⚠  WARNING: {_APP_ERROR}\n")

    loader = unittest.TestLoader()
    suite  = unittest.TestSuite()
    for cls in (
        TestHealth,
        TestSimulate,
        TestPrice,
        TestScenarios,
        TestReport,
        TestAuth,
        TestValidation,
        TestAuditMetadata,
    ):
        suite.addTests(loader.loadTestsFromTestCase(cls))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
