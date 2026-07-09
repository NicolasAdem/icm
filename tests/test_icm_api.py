"""
test_icm_api.py - Integration tests for the ICM Flask API.

Tests the protected endpoints (/price, /simulate/scenarios) plus /health and
/simulate using the Flask test client, without requiring a live server.
"""

import json
import os
import sys
import unittest
from pathlib import Path
from typing import Optional

_HERE = Path(__file__).resolve().parent   # icm/tests/
_ICM  = _HERE.parent                      # icm/
_ROOT = _ICM.parent                       # project root

# FIX: insert icm/ and icm/backend/ so app.py and its imports resolve.
# Do NOT insert _ROOT alone — app.py lives in icm/, not the project root.
for _p in (str(_ICM), str(_ICM / "backend")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

_APP_AVAILABLE: bool = False
_APP_ERROR: Optional[str] = None
_PARAMS_LOADED: bool = False
_app_module: object = None

try:
    import app as _app_module

    _APP_AVAILABLE = True
    _PARAMS_LOADED = _app_module._PARAMS_OK  # type: ignore[union-attr]
except Exception as _e:
    _APP_ERROR = (
        f"Cannot import icm/app.py: {_e}\n"
        "Ensure the backend packages are present and requirements.txt is installed."
    )


_VALID_BODY: dict = {
    "birthDate": "1985-03-15",
    "gender": "Male",
    "dependants": 0,
    "incomeList": [
        {
            "type": "EmployeeSalary",
            "profession": "EMPLOYEE PRIVATE SECTOR",
            # C13 recalibration (2026-07-06): raised 2500 -> 3400 gross. Under
            # the HBS-2024-fitted consumption curve a single earner at gross
            # 2500 (net ~1970) sits at the zero-savings anchor and legitimately
            # ends with negative lifetime net worth; the Before-score-positive
            # invariant is about a viable representative borrower, so the
            # fixture uses one (empirical viability frontier: ~2900 gross).
            "amount": 3400.0,
            "fractionOfTime": 1.0,
        }
    ],
    "primaryCurrentBal": 5000.0,
    "primarySavingsBal": 15000.0,
    "primaryInvestBal": 0.0,
    "primaryCreditBal": 0.0,
    "elsSavingsBal": 0.0,
    "elsCreditBal": 0.0,
    "hasProject": True,
    "projectOwnFunds": 25000.0,
    "projectCredit": 150000.0,
    "projectRate": 0.028,
    "projectMonths": 240,
}

_AUTH_HEADERS: dict = (
    {"X-API-Key": os.environ["ICM_API_KEY"]} if os.environ.get("ICM_API_KEY") else {}
)


def _client():
    assert _app_module is not None, "app.py could not be imported - cannot create test client"
    _app_module.app.config["TESTING"] = True  # type: ignore[union-attr]
    return _app_module.app.test_client()  # type: ignore[union-attr]


def _post(client, endpoint: str, body: dict, headers: Optional[dict] = None):
    return client.post(
        endpoint,
        data=json.dumps(body),
        content_type="application/json",
        headers=headers or {},
    )


@unittest.skipUnless(_APP_AVAILABLE, _APP_ERROR or "app.py not importable")
class TestHealth(unittest.TestCase):
    def test_health_returns_200(self):
        self.assertEqual(_client().get("/health").status_code, 200)

    def test_health_payload(self):
        data = json.loads(_client().get("/health").data)
        self.assertEqual(data.get("status"), "ok")
        self.assertIn("parameters_loaded", data)

    def test_health_parameters_loaded(self):
        data = json.loads(_client().get("/health").data)
        self.assertTrue(
            data.get("parameters_loaded"),
            "parameters.json was not loaded - check config/parameters.json exists.",
        )


@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED, "app.py or parameters.json not available")
class TestParameters(unittest.TestCase):
    def test_parameters_default_to_belgium(self):
        data = json.loads(_client().get("/parameters").data)
        self.assertEqual(data.get("countryRequested"), "BE")
        self.assertEqual(data.get("countryResolved"), "BE")
        self.assertGreater(len(data.get("professions", [])), 50)
        self.assertIn("employmentType", data["professions"][0])

    def test_parameters_honor_country_query_string(self):
        data = json.loads(_client().get("/parameters?country=NL").data)
        self.assertEqual(data.get("countryRequested"), "NL")
        self.assertEqual(data.get("countryResolved"), "NL")
        self.assertEqual(data.get("ageOfRetirement"), 67)
        self.assertGreater(len(data.get("professions", [])), 40)
        self.assertIn("SE", data.get("supportedCountries", []))
        self.assertIn("DK", data.get("supportedCountries", []))


@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED, "app.py or parameters.json not available")
class TestSimulate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = _client()
        res = _post(cls.client, "/simulate", _VALID_BODY)
        cls.status = res.status_code
        try:
            cls.data = json.loads(res.data)
        except Exception:
            cls.data = {}

    def test_simulate_returns_200(self):
        self.assertEqual(self.status, 200, f"/simulate returned {self.status}: {self.data}")

    def test_simulate_top_level_keys(self):
        required = {"acquired", "before", "after", "timeline", "wealthBefore", "wealthAfter"}
        self.assertEqual(required - set(self.data.keys()), set())

    def test_simulate_before_score_positive(self):
        self.assertGreater(self.data.get("before", {}).get("score", 0), 0)

    def test_simulate_timeline_non_empty(self):
        self.assertGreater(len(self.data.get("timeline", [])), 0)

    def test_simulate_invalid_body_returns_400(self):
        res = _post(_client(), "/simulate", {})
        self.assertEqual(res.status_code, 400)
        self.assertIn("errors", json.loads(res.data))

    def test_simulate_rejects_country_without_full_model(self):
        # Use a Phase 3 country (IT) that has no tax engine, country config, or
        # profession curves. If IT is ever promoted, update this to another
        # unsupported country from the same set (ES, PL, IE, US).
        res = _post(_client(), "/simulate", {**_VALID_BODY, "country": "IT"})
        self.assertEqual(res.status_code, 400)
        body = json.loads(res.data)
        self.assertIn("errors", body)
        self.assertIn("not fully calibrated", body["errors"][0])

    def test_simulate_model_meta_present(self):
        meta = self.data.get("modelMeta", {})
        self.assertIn("countryRequested", meta)
        self.assertIn("scoreRescaleDivisor", meta)
        self.assertIn("hasDedicatedTaxEngine", meta)
        self.assertIsInstance(meta.get("warnings", []), list)


@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED, "app.py or parameters.json not available")
class TestPrice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        body = {**_VALID_BODY, "roe_target": 0.14}
        cls.client = _client()
        res = _post(cls.client, "/price", body, headers=_AUTH_HEADERS)
        cls.status = res.status_code
        try:
            cls.data = json.loads(res.data)
        except Exception:
            cls.data = {}

    def test_price_returns_200(self):
        self.assertEqual(self.status, 200, f"/price returned {self.status}: {self.data}")

    def test_price_response_has_required_keys(self):
        required = {
            "optimal_rate_per_year",
            "optimal_rate_display",
            "roe_at_optimal_rate",
            "roe_target",
            "iterations",
            "converged",
            "simulation_after",
        }
        self.assertEqual(required - set(self.data.keys()), set())

    def test_price_optimal_rate_is_numeric(self):
        self.assertGreaterEqual(self.data.get("optimal_rate_per_year", -1), 0.0)

    def test_price_iterations_positive(self):
        self.assertGreater(self.data.get("iterations", 0), 0)

    def test_price_simulation_after_present(self):
        self.assertIn("simulation_after", self.data)
        self.assertIn("score", self.data["simulation_after"])

    def test_price_invalid_roe_target_returns_400(self):
        res = _post(_client(), "/price", {**_VALID_BODY, "roe_target": 99.0}, headers=_AUTH_HEADERS)
        self.assertEqual(res.status_code, 400)

    def test_price_metadata_present(self):
        meta = self.data.get("pricingMeta", {})
        self.assertIn("outcome", meta)
        self.assertIn("requiredPrecision", meta)
        self.assertIn("feasibleRateFound", meta)
        self.assertIn("incrementalRoeDefinition", meta)


@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED, "app.py or parameters.json not available")
class TestScenarios(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = _client()
        res = _post(cls.client, "/simulate/scenarios", _VALID_BODY, headers=_AUTH_HEADERS)
        cls.status = res.status_code
        try:
            cls.data = json.loads(res.data)
        except Exception:
            cls.data = {}

    def test_scenarios_returns_200(self):
        self.assertEqual(
            self.status,
            200,
            f"/simulate/scenarios returned {self.status}: {self.data}",
        )

    def test_scenarios_all_three_keys_present(self):
        for key in ("pessimistic", "base", "optimistic"):
            self.assertIn(key, self.data)

    def test_scenarios_each_has_before_and_after(self):
        for scenario in ("pessimistic", "base", "optimistic"):
            with self.subTest(scenario=scenario):
                self.assertIn("before", self.data[scenario])
                self.assertIn("after", self.data[scenario])

    def test_scenarios_ordering(self):
        opt  = self.data.get("optimistic",  {}).get("before", {}).get("score", 0)
        base = self.data.get("base",        {}).get("before", {}).get("score", 0)
        pess = self.data.get("pessimistic", {}).get("before", {}).get("score", 0)
        self.assertGreaterEqual(opt,  base - 1e-4)
        self.assertGreaterEqual(base, pess - 1e-4)


@unittest.skipUnless(_APP_AVAILABLE, _APP_ERROR or "app.py not importable")
class TestAuth(unittest.TestCase):
    """Authentication tests for the protected endpoints."""

    _PROTECTED = ["/price", "/simulate/scenarios"]

    @classmethod
    def setUpClass(cls):
        cls.api_key = os.environ.get("ICM_API_KEY")
        cls.client = _client()

    def _skip_if_no_auth(self):
        if not self.api_key:
            self.skipTest(
                "ICM_API_KEY is not set - authentication is disabled. "
                "Set ICM_API_KEY=<secret> in the environment to run auth tests."
            )

    def test_missing_key_returns_401(self):
        self._skip_if_no_auth()
        for endpoint in self._PROTECTED:
            with self.subTest(endpoint=endpoint):
                res = _post(self.client, endpoint, _VALID_BODY, headers={})
                self.assertEqual(res.status_code, 401)

    def test_wrong_key_returns_401(self):
        self._skip_if_no_auth()
        for endpoint in self._PROTECTED:
            with self.subTest(endpoint=endpoint):
                res = _post(
                    self.client,
                    endpoint,
                    _VALID_BODY,
                    headers={"X-API-Key": "wrong-key-intentionally"},
                )
                self.assertEqual(res.status_code, 401)

    def test_correct_key_does_not_return_401(self):
        self._skip_if_no_auth()
        for endpoint in self._PROTECTED:
            with self.subTest(endpoint=endpoint):
                res = _post(
                    self.client,
                    endpoint,
                    _VALID_BODY,
                    headers={"X-API-Key": self.api_key},
                )
                self.assertNotEqual(res.status_code, 401)


@unittest.skipUnless(_APP_AVAILABLE, _APP_ERROR or "app.py not importable")
class TestValidation(unittest.TestCase):
    def setUp(self):
        self.client = _client()

    def test_empty_body_returns_400(self):
        self.assertEqual(_post(self.client, "/simulate", {}).status_code, 400)

    def test_missing_birth_date_returns_400(self):
        body = {**_VALID_BODY}
        del body["birthDate"]
        self.assertEqual(_post(self.client, "/simulate", body).status_code, 400)

    def test_400_response_has_errors_key(self):
        self.assertIn("errors", json.loads(_post(self.client, "/simulate", {}).data))

    def test_no_traceback_in_error_response(self):
        text = _post(self.client, "/simulate", {}).data.decode("utf-8", errors="replace")
        self.assertNotIn("Traceback", text)
        self.assertNotIn('File "', text)


@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED, "app.py or parameters.json not available")
class TestAuditMetadata(unittest.TestCase):
    def test_parameters_exposes_version_and_divisor(self):
        res = _client().get("/parameters")
        self.assertEqual(res.status_code, 200)
        body = json.loads(res.data)
        self.assertIn("version", body)
        self.assertIn("effectiveFrom", body)
        self.assertIn("scoreRescaleDivisor", body)

    def test_score_divisor_is_request_local_helper(self):
        # FIX: use the package-qualified class from the imported app module,
        # not a bare 'Parameters' name which would require a separate import.
        assert _app_module is not None
        params_a = _app_module.Parameters.from_dict({"ScoreRescaleDivisor": 111111.0})  # type: ignore[attr-defined]
        params_b = _app_module.Parameters.from_dict({"ScoreRescaleDivisor": 222222.0})  # type: ignore[attr-defined]
        divisor_a = _app_module._get_score_rescale_divisor(params_a)                    # type: ignore[attr-defined]
        divisor_b = _app_module._get_score_rescale_divisor(params_b)                    # type: ignore[attr-defined]
        self.assertEqual(divisor_a, 111111.0)
        self.assertEqual(divisor_b, 222222.0)


if __name__ == "__main__":
    if not _APP_AVAILABLE:
        print(f"\nWARNING: {_APP_ERROR}\n")

    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for cls in (
        TestHealth,
        TestSimulate,
        TestPrice,
        TestScenarios,
        TestAuth,
        TestValidation,
        TestAuditMetadata,
    ):
        suite.addTests(loader.loadTestsFromTestCase(cls))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)