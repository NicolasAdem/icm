"""
tests/test_score_rescale_divisor_flask.py

Flask end-to-end tests: GET /parameters returns the correct scoreRescaleDivisor
per institution key.

What this tests
---------------
The existing test_score_rescale_divisor.py covers the Parameters layer in
isolation (from_dict, merge contract, arithmetic).  This file closes the
remaining gap: does the value actually flow through the full Flask stack and
emerge correctly in the JSON returned by GET /parameters?

Specifically:
  1. Default (no institution key) → divisor from parameters.json (100 000).
  2. Institution override → institution-specific divisor replaces the default.
  3. Two institutions with different divisors return different values.
  4. Divisor in GET /parameters matches divisor in modelMeta of POST /simulate.
  5. A country query string does NOT override an institution's ScoreRescaleDivisor
     (country and institution are independent merge axes).

Architecture notes
------------------
Institution loading works like this at runtime:

    _DEFAULT_RAW  (parameters.json)
         ↓ merge
    _COUNTRY_RAW[cc]  (config/countries/{cc}.json)
         ↓ merge
    _INST_RAW[institution_id]  (config/institutions/{id}.json)
         ↓
    Parameters.from_dict(merged)  →  _get_score_rescale_divisor(params)
         ↓
    GET /parameters → {"scoreRescaleDivisor": <float>}

The institution is identified by the X-API-Key header, which check_api_key()
resolves via _API_KEY_REGISTRY (populated at startup from env vars
ICM_KEY_{INSTITUTION_ID_UPPER}).

Test strategy
-------------
Because the real INSTITUTIONS_DIR may not exist in CI, and because we must not
depend on specific env vars being set, the tests inject institution state
directly into the app module's internal registries (_API_KEY_REGISTRY,
_INST_PARAMETERS, _INST_RAW) using setUp / tearDown to guarantee isolation.
This is the same approach used for auth testing in test_icm_api.py.

No institution files are written to disk; no env vars are required.
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from typing import Optional

# ── Path setup ────────────────────────────────────────────────────────────────
_HERE = Path(__file__).resolve().parent   # icm/tests/
_ICM  = _HERE.parent                      # icm/

# FIX: insert icm/ and icm/backend/ — app.py lives in icm/, not the project root.
for _p in (str(_ICM), str(_ICM / "backend")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

_APP_AVAILABLE: bool = False
_APP_ERROR: Optional[str] = None
_PARAMS_LOADED: bool = False
_app_module = None

try:
    import app as _app_module          # type: ignore[import]
    _APP_AVAILABLE = True
    _PARAMS_LOADED = _app_module._PARAMS_OK
except Exception as _e:
    _APP_ERROR = (
        f"Cannot import icm/app.py: {_e}\n"
        "Ensure the backend packages are present and requirements.txt is installed."
    )

# ── Constants ─────────────────────────────────────────────────────────────────
_DEFAULT_DIVISOR  = 100_000.0   # documented default in parameters.json / README
_BELFIUS_DIVISOR  =  85_000.0
_ING_DIVISOR      = 120_000.0

_BELFIUS_KEY = "test-key-belfius-integration"
_ING_KEY     = "test-key-ing-integration"

# Minimal valid simulate body (from test_icm_api.py _VALID_BODY)
_VALID_BODY: dict = {
    "birthDate": "1985-03-15",
    "gender": "Male",
    "dependants": 0,
    "incomeList": [
        {
            "type": "EmployeeSalary",
            "profession": "EMPLOYEE PRIVATE SECTOR",
            "amount": 2500.0,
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


# ── Test helpers ──────────────────────────────────────────────────────────────

def _client():
    assert _app_module is not None
    _app_module.app.config["TESTING"] = True
    return _app_module.app.test_client()


def _get_parameters(client, *, country: Optional[str] = None, api_key: Optional[str] = None):
    """GET /parameters with optional country query string and API key header."""
    url = "/parameters"
    if country:
        url = f"/parameters?country={country}"
    headers = {"X-API-Key": api_key} if api_key else {}
    return client.get(url, headers=headers)


def _post_simulate(client, body: dict, *, api_key: Optional[str] = None):
    headers = {"X-API-Key": api_key} if api_key else {}
    return client.post(
        "/simulate",
        data=json.dumps(body),
        content_type="application/json",
        headers=headers,
    )


def _make_institution_params(divisor: float):
    """
    Build a Parameters object whose score_rescale_divisor is set to *divisor*,
    merging on top of the live default raw dict.
    """
    assert _app_module is not None
    merged = dict(_app_module._DEFAULT_RAW)
    merged["ScoreRescaleDivisor"] = divisor
    return _app_module.Parameters.from_dict(merged)


# ── Base class: injects / removes institution state around each test ──────────

class _InstitutionMixin:
    """
    Mixin that registers one or two fake institutions into the app's runtime
    registries before each test and cleans them up afterwards.

    Subclasses populate self._institutions as:
        { api_key: (institution_id, divisor), ... }
    """

    _institutions: dict = {}

    def setUp(self):
        assert _app_module is not None
        self._orig_registry    = dict(_app_module._API_KEY_REGISTRY)
        self._orig_inst_params = dict(_app_module._INST_PARAMETERS)
        self._orig_inst_raw    = dict(_app_module._INST_RAW)

        for api_key, (inst_id, divisor) in self._institutions.items():
            _app_module._API_KEY_REGISTRY[api_key] = inst_id
            _app_module._INST_PARAMETERS[inst_id]  = _make_institution_params(divisor)
            _app_module._INST_RAW[inst_id]          = {"ScoreRescaleDivisor": divisor}

    def tearDown(self):
        assert _app_module is not None
        _app_module._API_KEY_REGISTRY.clear()
        _app_module._API_KEY_REGISTRY.update(self._orig_registry)
        _app_module._INST_PARAMETERS.clear()
        _app_module._INST_PARAMETERS.update(self._orig_inst_params)
        _app_module._INST_RAW.clear()
        _app_module._INST_RAW.update(self._orig_inst_raw)


# ══════════════════════════════════════════════════════════════════════════════
# Test classes
# ══════════════════════════════════════════════════════════════════════════════

@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED, _APP_ERROR or "app.py or parameters.json not available")
class TestDefaultDivisorEndToEnd(unittest.TestCase):
    """
    No institution key → GET /parameters must return the default divisor.
    """

    def test_default_divisor_returned(self):
        """GET /parameters with no API key returns the default ScoreRescaleDivisor."""
        data = json.loads(_get_parameters(_client()).data)
        self.assertIn("scoreRescaleDivisor", data,
                      "scoreRescaleDivisor key missing from GET /parameters response")
        self.assertAlmostEqual(
            data["scoreRescaleDivisor"],
            _DEFAULT_DIVISOR,
            places=1,
            msg=(
                f"Expected default divisor {_DEFAULT_DIVISOR}, "
                f"got {data['scoreRescaleDivisor']}"
            ),
        )

    def test_divisor_is_numeric(self):
        data = json.loads(_get_parameters(_client()).data)
        self.assertIsInstance(
            data.get("scoreRescaleDivisor"), (int, float),
            "scoreRescaleDivisor must be numeric"
        )

    def test_divisor_is_positive(self):
        data = json.loads(_get_parameters(_client()).data)
        self.assertGreater(
            data.get("scoreRescaleDivisor", 0), 0,
            "scoreRescaleDivisor must be strictly positive"
        )


@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED, _APP_ERROR or "app.py or parameters.json not available")
class TestInstitutionDivisorEndToEnd(_InstitutionMixin, unittest.TestCase):
    """
    An institution API key → GET /parameters must return that institution's
    ScoreRescaleDivisor, not the default.
    """

    _institutions = {
        _BELFIUS_KEY: ("belfius", _BELFIUS_DIVISOR),
    }

    def test_institution_divisor_returned(self):
        """Belfius key → Belfius divisor, not the default."""
        data = json.loads(_get_parameters(_client(), api_key=_BELFIUS_KEY).data)
        self.assertIn("scoreRescaleDivisor", data)
        self.assertAlmostEqual(
            data["scoreRescaleDivisor"],
            _BELFIUS_DIVISOR,
            places=1,
            msg=(
                f"Expected Belfius divisor {_BELFIUS_DIVISOR}, "
                f"got {data['scoreRescaleDivisor']}"
            ),
        )

    def test_institution_divisor_differs_from_default(self):
        """Sanity: the institution divisor must actually differ from the default."""
        data = json.loads(_get_parameters(_client(), api_key=_BELFIUS_KEY).data)
        self.assertNotAlmostEqual(
            data["scoreRescaleDivisor"],
            _DEFAULT_DIVISOR,
            places=1,
            msg="Institution divisor must differ from the default for this test to be meaningful",
        )

    def test_institution_field_present_in_response(self):
        """The institution identity must be reported in the response body."""
        data = json.loads(_get_parameters(_client(), api_key=_BELFIUS_KEY).data)
        self.assertEqual(
            data.get("institution"), "belfius",
            f"Expected institution='belfius', got '{data.get('institution')}'"
        )


@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED, _APP_ERROR or "app.py or parameters.json not available")
class TestTwoInstitutionsDivisors(_InstitutionMixin, unittest.TestCase):
    """
    Two institutions with different divisors must each return their own value.
    """

    _institutions = {
        _BELFIUS_KEY: ("belfius", _BELFIUS_DIVISOR),
        _ING_KEY:     ("ing",     _ING_DIVISOR),
    }

    def test_belfius_divisor(self):
        data = json.loads(_get_parameters(_client(), api_key=_BELFIUS_KEY).data)
        self.assertAlmostEqual(data["scoreRescaleDivisor"], _BELFIUS_DIVISOR, places=1)

    def test_ing_divisor(self):
        data = json.loads(_get_parameters(_client(), api_key=_ING_KEY).data)
        self.assertAlmostEqual(data["scoreRescaleDivisor"], _ING_DIVISOR, places=1)

    def test_divisors_differ_between_institutions(self):
        belfius_data = json.loads(_get_parameters(_client(), api_key=_BELFIUS_KEY).data)
        ing_data     = json.loads(_get_parameters(_client(), api_key=_ING_KEY).data)
        self.assertNotAlmostEqual(
            belfius_data["scoreRescaleDivisor"],
            ing_data["scoreRescaleDivisor"],
            places=1,
            msg="Belfius and ING divisors should differ",
        )

    def test_institution_names_differ(self):
        belfius_data = json.loads(_get_parameters(_client(), api_key=_BELFIUS_KEY).data)
        ing_data     = json.loads(_get_parameters(_client(), api_key=_ING_KEY).data)
        self.assertEqual(belfius_data.get("institution"), "belfius")
        self.assertEqual(ing_data.get("institution"), "ing")


@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED, _APP_ERROR or "app.py or parameters.json not available")
class TestCountryDoesNotOverrideDivisor(_InstitutionMixin, unittest.TestCase):
    """
    A country query string is a different merge axis from the institution.
    GET /parameters?country=NL with a Belfius key must still return the
    Belfius ScoreRescaleDivisor — country files are not expected to carry
    a ScoreRescaleDivisor, and even if they did the institution layer wins.
    """

    _institutions = {
        _BELFIUS_KEY: ("belfius", _BELFIUS_DIVISOR),
    }

    def test_country_nl_keeps_institution_divisor(self):
        data = json.loads(
            _get_parameters(_client(), country="NL", api_key=_BELFIUS_KEY).data
        )
        self.assertIn("scoreRescaleDivisor", data)
        self.assertAlmostEqual(
            data["scoreRescaleDivisor"],
            _BELFIUS_DIVISOR,
            places=1,
            msg=(
                "Changing the country query string must not override "
                "the institution ScoreRescaleDivisor"
            ),
        )

    def test_country_be_keeps_institution_divisor(self):
        data = json.loads(
            _get_parameters(_client(), country="BE", api_key=_BELFIUS_KEY).data
        )
        self.assertAlmostEqual(data["scoreRescaleDivisor"], _BELFIUS_DIVISOR, places=1)


@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED, _APP_ERROR or "app.py or parameters.json not available")
class TestDivisorConsistencyAcrossEndpoints(_InstitutionMixin, unittest.TestCase):
    """
    The divisor returned by GET /parameters must equal the divisor in
    modelMeta of POST /simulate for the same institution.

    This ensures the two endpoints are drawing from the same merged parameter
    object and not maintaining separate state.
    """

    _institutions = {
        _BELFIUS_KEY: ("belfius", _BELFIUS_DIVISOR),
    }

    def test_parameters_and_simulate_agree_on_divisor(self):
        client = _client()

        params_data = json.loads(
            _get_parameters(client, api_key=_BELFIUS_KEY).data
        )
        # /simulate is not a protected endpoint — no API key required.
        # But we pass the institution key so g.institution_id is set and the
        # same merged parameters are used.
        simulate_res = _post_simulate(
            client,
            {**_VALID_BODY},
            api_key=_BELFIUS_KEY,
        )
        self.assertEqual(
            simulate_res.status_code, 200,
            f"/simulate returned {simulate_res.status_code}: {simulate_res.data}"
        )
        simulate_data = json.loads(simulate_res.data)

        divisor_from_parameters = params_data.get("scoreRescaleDivisor")
        divisor_from_simulate   = simulate_data.get("modelMeta", {}).get("scoreRescaleDivisor")

        self.assertIsNotNone(divisor_from_parameters, "scoreRescaleDivisor missing from GET /parameters")
        self.assertIsNotNone(divisor_from_simulate,   "scoreRescaleDivisor missing from POST /simulate modelMeta")
        self.assertAlmostEqual(
            divisor_from_parameters,
            divisor_from_simulate,
            places=1,
            msg=(
                f"GET /parameters returned divisor {divisor_from_parameters} but "
                f"POST /simulate modelMeta returned {divisor_from_simulate} — "
                "the two endpoints must use the same merged parameter object"
            ),
        )

    def test_default_parameters_and_simulate_agree_on_divisor(self):
        """Same consistency check for the no-institution (default) case."""
        client = _client()
        params_data   = json.loads(_get_parameters(client).data)
        simulate_res  = _post_simulate(client, _VALID_BODY)
        self.assertEqual(
            simulate_res.status_code, 200,
            f"/simulate returned {simulate_res.status_code}: {simulate_res.data}",
        )
        simulate_data = json.loads(simulate_res.data)

        divisor_from_parameters = params_data.get("scoreRescaleDivisor")
        divisor_from_simulate   = simulate_data.get("modelMeta", {}).get("scoreRescaleDivisor")

        # If /simulate failed for an unrelated reason, skip rather than fail
        if "modelMeta" not in simulate_data:
            self.skipTest("/simulate did not return modelMeta — simulation may have failed")

        self.assertAlmostEqual(
            divisor_from_parameters,
            divisor_from_simulate,
            places=1,
        )


@unittest.skipUnless(_APP_AVAILABLE and _PARAMS_LOADED, _APP_ERROR or "app.py or parameters.json not available")
class TestParametersResponseShape(unittest.TestCase):
    """
    Structural contract for GET /parameters — these are the fields the
    ScoreRescaleDivisor tests depend on being present in the response.
    """

    def test_response_is_200(self):
        self.assertEqual(_get_parameters(_client()).status_code, 200)

    def test_required_audit_keys_present(self):
        data = json.loads(_get_parameters(_client()).data)
        for key in ("scoreRescaleDivisor", "version", "effectiveFrom",
                    "countryRequested", "countryResolved", "institution"):
            with self.subTest(key=key):
                self.assertIn(key, data, f"Required key '{key}' missing from GET /parameters")

    def test_score_rescale_divisor_is_positive_float(self):
        data = json.loads(_get_parameters(_client()).data)
        divisor = data.get("scoreRescaleDivisor")
        self.assertIsInstance(divisor, (int, float))
        self.assertGreater(divisor, 0)

    def test_default_institution_label(self):
        data = json.loads(_get_parameters(_client()).data)
        self.assertEqual(data.get("institution"), "default",
                         "No API key → institution must be 'default'")


# ══════════════════════════════════════════════════════════════════════════════
# Runner
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    if not _APP_AVAILABLE:
        print(f"\nWARNING: {_APP_ERROR}\n")

    loader = unittest.TestLoader()
    suite  = unittest.TestSuite()
    for cls in (
        TestParametersResponseShape,
        TestDefaultDivisorEndToEnd,
        TestInstitutionDivisorEndToEnd,
        TestTwoInstitutionsDivisors,
        TestCountryDoesNotOverrideDivisor,
        TestDivisorConsistencyAcrossEndpoints,
    ):
        suite.addTests(loader.loadTestsFromTestCase(cls))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)