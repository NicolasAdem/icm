"""
tests/test_currency_middleware.py

Test suite for backend/data/currency_middleware.py

Coverage
--------
Unit tests (no network):
  - to_eur: EUR passthrough, known conversions, unknown currency error
  - convert_profession: monetary fields converted, dimensionless params untouched,
    metadata annotated, original dict not mutated — one test per supported archetype
  - convert_file: metadata block populated, all professions converted, EUR passthrough
  - Fallback path: _fetch_live_rates failure leaves hardcoded rates intact
  - Singleton: get_converter() returns the same instance across calls

Integration tests (real network — marked with pytest.mark.integration):
  - Live Frankfurter/ECB path: rates are fetched, annotated as live source,
    and are numerically close to the hardcoded fallback (within 10%)

Run unit tests only (default, no network required):
    pytest tests/test_currency_middleware.py -v

Run everything including live network call:
    pytest tests/test_currency_middleware.py -v -m "integration or not integration"
    # or simply:
    pytest tests/test_currency_middleware.py -v --run-integration

To add the --run-integration flag, ensure conftest.py registers it or just use -m integration.
"""

from __future__ import annotations

import json
import threading
import time
from copy import deepcopy
from unittest.mock import patch, MagicMock

import pytest

# ---------------------------------------------------------------------------
# Import the module under test.
# When run from the icm/ root (where pytest.ini lives), backend/ is on sys.path
# via conftest.py.  The currency_middleware module lives at:
#   backend/data/currency_middleware.py
# ---------------------------------------------------------------------------
from data.currency_middleware import (
    CurrencyConverter,
    FALLBACK_RATES_PER_EUR,
    INCOME_FIELDS,
    get_converter,
)


# ===========================================================================
# Helpers / fixtures
# ===========================================================================

def _make_converter_no_network() -> CurrencyConverter:
    """
    Return a CurrencyConverter with all network access blocked at the socket
    level so tests are fully deterministic regardless of environment.

    Blocks urllib.request.urlopen entirely — this is more robust than patching
    _fetch_live_rates because it also prevents _maybe_refresh() from firing
    a live fetch mid-test when the network happens to be reachable.
    """
    with patch("urllib.request.urlopen", side_effect=OSError("network blocked by test")):
        c = CurrencyConverter()
    # Explicitly install hardcoded fallback rates and freeze the refresh clock
    c._rates_per_eur = dict(FALLBACK_RATES_PER_EUR)
    c._rate_source = "fallback (hardcoded 2026-04)"
    c._rate_date = None
    c._last_fetch = time.time() + 86400  # prevent _maybe_refresh firing mid-test
    return c


def _profession_gbp() -> dict:
    """Minimal GBP profession fixture covering all convertible field types."""
    return {
        "name": "Software Engineer",
        "code": "SW_ENG",
        "income_at_start": 3_000.0,        # monetary → must convert
        "income_at_peak": 7_000.0,          # monetary → must convert
        "income_at_retirement": 4_500.0,    # monetary → must convert
        "income_when_retired": 1_200.0,     # monetary → must convert
        "average_gross_monthly": 5_000.0,   # monetary → must convert
        "income_curve": {
            "archetype": "logarithmic",
            "currency": "GBP",
            "anchor_points": [
                {"age": 25, "gross_monthly": 3_000.0},
                {"age": 45, "gross_monthly": 6_500.0},
            ],
            "fitted_curve": {
                "parameters": {
                    "y_max": 8_000.0,   # monetary → must convert
                    "c":     1_500.0,   # monetary → must convert
                    "k":     0.08,      # dimensionless → must NOT convert
                },
            },
        },
    }


def _profession_chf_step() -> dict:
    """CHF profession with step_function archetype — exercises the extra inline fields."""
    return {
        "name": "Notary",
        "code": "NOTARY",
        "income_at_start": 4_000.0,
        "income_curve": {
            "archetype": "step_function",
            "currency": "CHF",
            "anchor_points": [
                {"age": 30, "gross_monthly": 4_000.0},
                {"age": 50, "gross_monthly": 9_000.0},
            ],
            "fitted_curve": {
                "ceiling_income": 12_000.0,          # monetary → must convert
                "breakpoints": [
                    {"age": 30, "gross_monthly": 4_000.0},
                    {"age": 50, "gross_monthly": 9_000.0},
                ],
                "parameters": {
                    "y_max": 12_000.0,  # monetary → must convert
                    "c":     500.0,     # monetary → must convert
                },
                "logarithmic_approximation": {
                    "y_max": 11_500.0,  # monetary → must convert
                    "c":     450.0,     # monetary → must convert
                },
            },
        },
    }


def _profession_nok_gamma() -> dict:
    """NOK profession with gamma_lognormal archetype."""
    return {
        "name": "Nurse",
        "code": "NURSE",
        "income_at_start": 35_000.0,
        "income_curve": {
            "archetype": "gamma_lognormal",
            "currency": "NOK",
            "anchor_points": [{"age": 28, "gross_monthly": 35_000.0}],
            "fitted_curve": {
                "parameters": {
                    "baseline":  20_000.0,  # monetary → must convert
                    "amplitude": 25_000.0,  # monetary → must convert
                    "shape":     2.5,       # dimensionless → must NOT convert
                    "scale":     8.0,       # dimensionless → must NOT convert
                },
            },
        },
    }


def _profession_sek_concave() -> dict:
    """SEK profession with concave_growth archetype."""
    return {
        "name": "Teacher",
        "code": "TEACHER",
        "income_at_start": 28_000.0,
        "income_curve": {
            "archetype": "concave_growth",
            "currency": "SEK",
            "anchor_points": [{"age": 26, "gross_monthly": 28_000.0}],
            "fitted_curve": {
                "parameters": {
                    "a":    28_000.0,  # monetary → must convert
                    "b":    50_000.0,  # monetary → must convert
                    "k":    0.05,      # dimensionless → must NOT convert
                    "alpha": 1.2,      # dimensionless → must NOT convert
                },
            },
        },
    }


def _profession_dkk_hump() -> dict:
    """DKK profession with hump_shaped archetype."""
    return {
        "name": "Architect",
        "code": "ARCH",
        "income_at_start": 35_000.0,
        "income_curve": {
            "archetype": "hump_shaped",
            "currency": "DKK",
            "anchor_points": [{"age": 30, "gross_monthly": 35_000.0}],
            "fitted_curve": {
                "parameters": {
                    "baseline":  25_000.0,  # monetary → must convert
                    "amplitude": 40_000.0,  # monetary → must convert
                    "span":      30.0,      # dimensionless → must NOT convert
                    "beta":      0.3,       # dimensionless → must NOT convert
                },
            },
        },
    }


# ===========================================================================
# 1. to_eur — basic conversion arithmetic
# ===========================================================================

class TestToEur:

    def test_eur_passthrough(self):
        """EUR input must be returned unchanged (no division)."""
        c = _make_converter_no_network()
        assert c.to_eur(1_000.0, "EUR") == 1_000.0

    def test_eur_passthrough_lowercase(self):
        c = _make_converter_no_network()
        assert c.to_eur(500.0, "eur") == 500.0

    @pytest.mark.parametrize("currency", ["CHF", "DKK", "GBP", "NOK", "SEK"])
    def test_supported_currencies_return_float(self, currency):
        c = _make_converter_no_network()
        result = c.to_eur(1_000.0, currency)
        assert isinstance(result, float)
        assert result > 0

    def test_gbp_to_eur_value(self):
        """1 GBP → 1 / 0.838 EUR ≈ 1.1933 EUR at fallback rate."""
        c = _make_converter_no_network()
        result = c.to_eur(1_000.0, "GBP")
        expected = round(1_000.0 / FALLBACK_RATES_PER_EUR["GBP"], 2)
        assert result == pytest.approx(expected, rel=1e-4)

    def test_chf_to_eur_value(self):
        c = _make_converter_no_network()
        result = c.to_eur(1_000.0, "CHF")
        expected = round(1_000.0 / FALLBACK_RATES_PER_EUR["CHF"], 2)
        assert result == pytest.approx(expected, rel=1e-4)

    def test_unknown_currency_raises(self):
        c = _make_converter_no_network()
        with pytest.raises(ValueError, match="Unknown currency"):
            c.to_eur(500.0, "USD")

    def test_unknown_currency_error_lists_supported(self):
        c = _make_converter_no_network()
        with pytest.raises(ValueError) as exc_info:
            c.to_eur(500.0, "JPY")
        assert "CHF" in str(exc_info.value)

    def test_result_is_rounded_to_2dp(self):
        c = _make_converter_no_network()
        result = c.to_eur(1_234.56789, "GBP")
        # round() to 2 dp means at most 2 decimal places
        assert result == round(result, 2)


# ===========================================================================
# 2. convert_profession — field-level conversion
# ===========================================================================

class TestConvertProfession:

    # ── Immutability ──────────────────────────────────────────────────────

    def test_original_dict_not_mutated(self):
        c = _make_converter_no_network()
        original = _profession_gbp()
        original_copy = deepcopy(original)
        c.convert_profession(original, "GBP")
        assert original == original_copy

    def test_eur_source_returns_deep_copy(self):
        c = _make_converter_no_network()
        p = _profession_gbp()
        p["income_curve"]["currency"] = "EUR"
        result = c.convert_profession(p, "EUR")
        assert result is not p
        assert result == p

    # ── Top-level income fields ───────────────────────────────────────────

    @pytest.mark.parametrize("field", INCOME_FIELDS)
    def test_top_level_income_fields_converted(self, field):
        c = _make_converter_no_network()
        p = {field: 5_000.0, "income_curve": {"archetype": "logarithmic",
             "anchor_points": [], "fitted_curve": {"parameters": {}}}}
        result = c.convert_profession(p, "GBP")
        expected = c.to_eur(5_000.0, "GBP")
        assert result[field] == pytest.approx(expected, rel=1e-4)

    def test_none_income_fields_skipped(self):
        c = _make_converter_no_network()
        p = {"income_at_start": None, "income_curve": {"archetype": "logarithmic",
             "anchor_points": [], "fitted_curve": {"parameters": {}}}}
        result = c.convert_profession(p, "GBP")
        assert result["income_at_start"] is None  # must not crash or convert None

    # ── Anchor points ─────────────────────────────────────────────────────

    def test_anchor_points_converted(self):
        c = _make_converter_no_network()
        p = _profession_gbp()
        result = c.convert_profession(p, "GBP")
        for original_anchor, converted_anchor in zip(
            p["income_curve"]["anchor_points"],
            result["income_curve"]["anchor_points"],
        ):
            expected = c.to_eur(original_anchor["gross_monthly"], "GBP")
            assert converted_anchor["gross_monthly"] == pytest.approx(expected, rel=1e-4)

    def test_anchor_age_not_converted(self):
        """Age is not a monetary field — must pass through unchanged."""
        c = _make_converter_no_network()
        p = _profession_gbp()
        result = c.convert_profession(p, "GBP")
        for orig, conv in zip(
            p["income_curve"]["anchor_points"],
            result["income_curve"]["anchor_points"],
        ):
            assert conv["age"] == orig["age"]

    # ── Archetype: logarithmic ────────────────────────────────────────────

    def test_logarithmic_monetary_params_converted(self):
        c = _make_converter_no_network()
        p = _profession_gbp()
        result = c.convert_profession(p, "GBP")
        params = result["income_curve"]["fitted_curve"]["parameters"]
        assert params["y_max"] == pytest.approx(c.to_eur(8_000.0, "GBP"), rel=1e-4)
        assert params["c"]     == pytest.approx(c.to_eur(1_500.0, "GBP"), rel=1e-4)

    def test_logarithmic_dimensionless_k_not_converted(self):
        c = _make_converter_no_network()
        p = _profession_gbp()
        result = c.convert_profession(p, "GBP")
        assert result["income_curve"]["fitted_curve"]["parameters"]["k"] == pytest.approx(0.08)

    # ── Archetype: step_function (CHF) ────────────────────────────────────

    def test_step_function_ceiling_income_converted(self):
        c = _make_converter_no_network()
        p = _profession_chf_step()
        result = c.convert_profession(p, "CHF")
        fc = result["income_curve"]["fitted_curve"]
        assert fc["ceiling_income"] == pytest.approx(c.to_eur(12_000.0, "CHF"), rel=1e-4)

    def test_step_function_breakpoints_converted(self):
        c = _make_converter_no_network()
        p = _profession_chf_step()
        result = c.convert_profession(p, "CHF")
        bps = result["income_curve"]["fitted_curve"]["breakpoints"]
        expected_0 = c.to_eur(4_000.0, "CHF")
        expected_1 = c.to_eur(9_000.0, "CHF")
        assert bps[0]["gross_monthly"] == pytest.approx(expected_0, rel=1e-4)
        assert bps[1]["gross_monthly"] == pytest.approx(expected_1, rel=1e-4)

    def test_step_function_logarithmic_approximation_converted(self):
        c = _make_converter_no_network()
        p = _profession_chf_step()
        result = c.convert_profession(p, "CHF")
        log_approx = result["income_curve"]["fitted_curve"]["logarithmic_approximation"]
        assert log_approx["y_max"] == pytest.approx(c.to_eur(11_500.0, "CHF"), rel=1e-4)
        assert log_approx["c"]     == pytest.approx(c.to_eur(450.0,    "CHF"), rel=1e-4)

    # ── Archetype: gamma_lognormal (NOK) ─────────────────────────────────

    def test_gamma_lognormal_monetary_params_converted(self):
        c = _make_converter_no_network()
        p = _profession_nok_gamma()
        result = c.convert_profession(p, "NOK")
        params = result["income_curve"]["fitted_curve"]["parameters"]
        assert params["baseline"]  == pytest.approx(c.to_eur(20_000.0, "NOK"), rel=1e-4)
        assert params["amplitude"] == pytest.approx(c.to_eur(25_000.0, "NOK"), rel=1e-4)

    def test_gamma_lognormal_dimensionless_params_not_converted(self):
        c = _make_converter_no_network()
        p = _profession_nok_gamma()
        result = c.convert_profession(p, "NOK")
        params = result["income_curve"]["fitted_curve"]["parameters"]
        assert params["shape"] == pytest.approx(2.5)
        assert params["scale"] == pytest.approx(8.0)

    # ── Archetype: concave_growth (SEK) ──────────────────────────────────

    def test_concave_growth_monetary_params_converted(self):
        c = _make_converter_no_network()
        p = _profession_sek_concave()
        result = c.convert_profession(p, "SEK")
        params = result["income_curve"]["fitted_curve"]["parameters"]
        assert params["a"] == pytest.approx(c.to_eur(28_000.0, "SEK"), rel=1e-4)
        assert params["b"] == pytest.approx(c.to_eur(50_000.0, "SEK"), rel=1e-4)

    def test_concave_growth_dimensionless_params_not_converted(self):
        c = _make_converter_no_network()
        p = _profession_sek_concave()
        result = c.convert_profession(p, "SEK")
        params = result["income_curve"]["fitted_curve"]["parameters"]
        assert params["k"]     == pytest.approx(0.05)
        assert params["alpha"] == pytest.approx(1.2)

    # ── Archetype: hump_shaped (DKK) ─────────────────────────────────────

    def test_hump_shaped_monetary_params_converted(self):
        c = _make_converter_no_network()
        p = _profession_dkk_hump()
        result = c.convert_profession(p, "DKK")
        params = result["income_curve"]["fitted_curve"]["parameters"]
        assert params["baseline"]  == pytest.approx(c.to_eur(25_000.0, "DKK"), rel=1e-4)
        assert params["amplitude"] == pytest.approx(c.to_eur(40_000.0, "DKK"), rel=1e-4)

    def test_hump_shaped_dimensionless_params_not_converted(self):
        c = _make_converter_no_network()
        p = _profession_dkk_hump()
        result = c.convert_profession(p, "DKK")
        params = result["income_curve"]["fitted_curve"]["parameters"]
        assert params["span"] == pytest.approx(30.0)
        assert params["beta"] == pytest.approx(0.3)

    # ── Metadata annotation ───────────────────────────────────────────────

    def test_converted_to_eur_flag_set(self):
        c = _make_converter_no_network()
        result = c.convert_profession(_profession_gbp(), "GBP")
        assert result.get("converted_to_eur") is True

    def test_income_curve_currency_updated_to_eur(self):
        c = _make_converter_no_network()
        result = c.convert_profession(_profession_gbp(), "GBP")
        assert result["income_curve"]["currency"] == "EUR"

    def test_original_currency_preserved_in_metadata(self):
        c = _make_converter_no_network()
        result = c.convert_profession(_profession_gbp(), "GBP")
        assert result["income_curve"]["original_currency"] == "GBP"

    def test_fx_rate_used_is_positive_float(self):
        c = _make_converter_no_network()
        result = c.convert_profession(_profession_gbp(), "GBP")
        rate = result["income_curve"]["fx_rate_used"]
        assert isinstance(rate, float)
        assert rate > 0

    def test_fx_rate_source_present(self):
        c = _make_converter_no_network()
        result = c.convert_profession(_profession_gbp(), "GBP")
        assert "fx_rate_source" in result["income_curve"]

    def test_fx_rate_date_present(self):
        c = _make_converter_no_network()
        result = c.convert_profession(_profession_gbp(), "GBP")
        assert "fx_rate_date" in result["income_curve"]


# ===========================================================================
# 3. convert_file — whole-file conversion
# ===========================================================================

def _make_file(currency: str, professions: list) -> dict:
    return {
        "metadata": {"currency": currency, "country": "GB", "version": "1.0"},
        "professions": professions,
    }


class TestConvertFile:

    def test_eur_file_returned_as_deep_copy_unchanged(self):
        c = _make_converter_no_network()
        data = _make_file("EUR", [{"name": "Test", "income_at_start": 3_000.0}])
        result = c.convert_file(data)
        assert result is not data
        assert result["metadata"]["currency"] == "EUR"

    def test_all_professions_converted(self):
        c = _make_converter_no_network()
        p1 = _profession_gbp()
        p2 = _profession_gbp()
        p2["name"] = "Product Manager"
        data = _make_file("GBP", [p1, p2])
        result = c.convert_file(data)
        assert len(result["professions"]) == 2
        for p in result["professions"]:
            assert p.get("converted_to_eur") is True

    def test_metadata_currency_updated(self):
        c = _make_converter_no_network()
        data = _make_file("GBP", [_profession_gbp()])
        result = c.convert_file(data)
        assert result["metadata"]["currency"] == "EUR"

    def test_metadata_original_currency_preserved(self):
        c = _make_converter_no_network()
        data = _make_file("GBP", [_profession_gbp()])
        result = c.convert_file(data)
        assert result["metadata"]["currency_original"] == "GBP"

    def test_fx_conversion_block_present(self):
        c = _make_converter_no_network()
        data = _make_file("GBP", [_profession_gbp()])
        result = c.convert_file(data)
        fx = result["metadata"].get("fx_conversion")
        assert fx is not None
        assert fx["source_currency"] == "GBP"
        assert fx["target_currency"] == "EUR"
        assert "converted_at" in fx
        assert "rate_source" in fx

    def test_original_file_not_mutated(self):
        c = _make_converter_no_network()
        data = _make_file("GBP", [_profession_gbp()])
        original = deepcopy(data)
        c.convert_file(data)
        assert data == original

    def test_empty_professions_list(self):
        c = _make_converter_no_network()
        data = _make_file("GBP", [])
        result = c.convert_file(data)
        assert result["professions"] == []


# ===========================================================================
# 4. Fallback path — network failure leaves hardcoded rates intact
# ===========================================================================

class TestFallbackPath:

    def test_network_failure_does_not_raise(self):
        """Constructor must not propagate network errors to the caller."""
        with patch("urllib.request.urlopen", side_effect=OSError("network unreachable")):
            c = CurrencyConverter()
        assert c is not None

    def test_fallback_rates_active_after_network_failure(self):
        with patch("urllib.request.urlopen", side_effect=OSError("network unreachable")):
            c = CurrencyConverter()
        for currency, rate in FALLBACK_RATES_PER_EUR.items():
            assert c._rates_per_eur[currency] == pytest.approx(rate, rel=1e-6)

    def test_fallback_source_label_set(self):
        with patch("urllib.request.urlopen", side_effect=OSError("network unreachable")):
            c = CurrencyConverter()
        assert "fallback" in c._rate_source.lower()

    def test_to_eur_works_after_network_failure(self):
        with patch("urllib.request.urlopen", side_effect=OSError("network unreachable")):
            c = CurrencyConverter()
        result = c.to_eur(1_000.0, "GBP")
        expected = round(1_000.0 / FALLBACK_RATES_PER_EUR["GBP"], 2)
        assert result == pytest.approx(expected, rel=1e-4)

    def test_live_rates_overwrite_fallback_on_success(self):
        """When the API responds, its rates must replace the fallback values."""
        fake_response = json.dumps({
            "date": "2026-04-09",
            "rates": {
                "CHF": 0.920,
                "DKK": 7.450,
                "GBP": 0.825,
                "NOK": 11.50,
                "SEK": 11.20,
            },
        }).encode()
        mock_resp = MagicMock()
        mock_resp.read.return_value = fake_response
        mock_resp.__enter__ = lambda s: s
        mock_resp.__exit__ = MagicMock(return_value=False)

        with patch("urllib.request.urlopen", return_value=mock_resp):
            c = CurrencyConverter()

        assert c._rates_per_eur["GBP"] == pytest.approx(0.825, rel=1e-6)
        assert c._rate_source == "frankfurter.app (ECB)"
        assert c._rate_date == "2026-04-09"

    def test_partial_api_response_fills_missing_from_fallback(self):
        """If the API only returns some currencies, the rest keep fallback values."""
        fake_response = json.dumps({
            "date": "2026-04-09",
            "rates": {"GBP": 0.825},   # only GBP returned
        }).encode()
        mock_resp = MagicMock()
        mock_resp.read.return_value = fake_response
        mock_resp.__enter__ = lambda s: s
        mock_resp.__exit__ = MagicMock(return_value=False)

        with patch("urllib.request.urlopen", return_value=mock_resp):
            c = CurrencyConverter()

        assert c._rates_per_eur["GBP"] == pytest.approx(0.825, rel=1e-6)
        # CHF was not in the API response — must still be the fallback value
        assert c._rates_per_eur["CHF"] == pytest.approx(FALLBACK_RATES_PER_EUR["CHF"], rel=1e-6)


# ===========================================================================
# 5. Singleton — get_converter() returns the same instance
# ===========================================================================

class TestSingleton:

    def test_get_converter_returns_same_instance(self):
        """Two calls to get_converter() must return the identical object."""
        import data.currency_middleware as _mod

        # Reset the module-level singleton so the test is self-contained
        original = _mod._singleton
        _mod._singleton = None

        try:
            with patch.object(CurrencyConverter, "_fetch_live_rates", return_value=None):
                a = get_converter()
                b = get_converter()
            assert a is b
        finally:
            _mod._singleton = original

    def test_get_converter_is_currency_converter_instance(self):
        import data.currency_middleware as _mod
        original = _mod._singleton
        _mod._singleton = None
        try:
            with patch.object(CurrencyConverter, "_fetch_live_rates", return_value=None):
                instance = get_converter()
            assert isinstance(instance, CurrencyConverter)
        finally:
            _mod._singleton = original

    def test_singleton_thread_safety(self):
        """Concurrent first-access from multiple threads must produce one instance."""
        import data.currency_middleware as _mod

        original = _mod._singleton
        _mod._singleton = None
        instances = []

        def _grab():
            with patch.object(CurrencyConverter, "_fetch_live_rates", return_value=None):
                instances.append(get_converter())

        try:
            threads = [threading.Thread(target=_grab) for _ in range(10)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()

            assert len(instances) == 10
            assert all(i is instances[0] for i in instances)
        finally:
            _mod._singleton = original


# ===========================================================================
# 6. rates_summary — inspection helper
# ===========================================================================

class TestRatesSummary:

    def test_summary_keys_present(self):
        c = _make_converter_no_network()
        summary = c.rates_summary()
        assert "source" in summary
        assert "date" in summary
        assert "rates_eur_to_native" in summary
        assert "rates_native_to_eur" in summary

    def test_native_to_eur_are_reciprocals(self):
        c = _make_converter_no_network()
        summary = c.rates_summary()
        for currency in FALLBACK_RATES_PER_EUR:
            fwd = summary["rates_eur_to_native"][currency]
            inv = summary["rates_native_to_eur"][currency]
            assert fwd * inv == pytest.approx(1.0, rel=1e-4)

    def test_all_supported_currencies_in_summary(self):
        c = _make_converter_no_network()
        summary = c.rates_summary()
        for currency in FALLBACK_RATES_PER_EUR:
            assert currency in summary["rates_eur_to_native"]
            assert currency in summary["rates_native_to_eur"]


# ===========================================================================
# 7. Integration tests — real Frankfurter/ECB network call
#    Skipped by default; run with: pytest -m integration
# ===========================================================================

@pytest.mark.integration
class TestLiveNetwork:

    def test_live_rates_fetched_successfully(self):
        """Live path: rates are fetched, source is annotated as ECB, date is set."""
        c = CurrencyConverter()
        summary = c.rates_summary()
        if "fallback" in summary["source"].lower():
            pytest.skip(
                f"Frankfurter API unreachable in this environment "
                f"(got source: {summary['source']!r}). Skipping live-path assertion."
            )
        assert summary["source"] == "frankfurter.app (ECB)"
        assert summary["date"] is not None

    def test_live_rates_close_to_fallback(self):
        """Live rates should be within 10% of the hardcoded fallback (sanity check)."""
        c = CurrencyConverter()
        if "fallback" in c._rate_source.lower():
            pytest.skip("Live rates not available — skipping proximity check.")
        for currency, fallback_rate in FALLBACK_RATES_PER_EUR.items():
            live_rate = c._rates_per_eur[currency]
            assert live_rate == pytest.approx(fallback_rate, rel=0.10), (
                f"{currency}: live rate {live_rate} differs from fallback "
                f"{fallback_rate} by more than 10%."
            )

    def test_live_convert_profession_gbp(self):
        """End-to-end: convert a GBP profession using live ECB rates."""
        c = CurrencyConverter()
        p = _profession_gbp()
        result = c.convert_profession(p, "GBP")
        assert result.get("converted_to_eur") is True
        assert result["income_curve"]["currency"] == "EUR"
        # Income values must be higher than GBP originals (GBP > EUR)
        assert result["income_at_start"] > p["income_at_start"]