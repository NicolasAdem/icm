"""
ICM Currency Conversion Middleware
====================================
Provides live EUR conversion rates for all non-EUR profession curve files
(CH/CHF, DK/DKK, GB/GBP, NO/NOK, SE/SEK) via the ECB-backed Frankfurter API,
with hardcoded fallback rates when the API is unreachable.

Conversion covers every monetary value in a profession entry: top-level income
summary fields, income_curve anchor points, and fitted_curve parameters that
are denominated in the source currency (y_max, c, a, b, baseline, amplitude,
ceiling_income, breakpoints).  Dimensionless shape/rate parameters (k, alpha,
beta, shape, scale, span) are left unchanged.

ARCHITECTURE NOTE
─────────────────
Profession income values are intentionally stored in their native national
currency. Converting them permanently would make the JSON files dependent on
a snapshot exchange rate and would mislead users comparing nominal salaries
(a Swiss bricklayer at CHF 5,000 is correct; converting it to EUR at today's
rate would make the figure volatile and deceptive over time).

This middleware belongs in the request pipeline — it converts at query time so
the frontend always shows EUR-equivalent figures without corrupting the
source-of-truth JSON.

USAGE (Python backend — Flask route)
──────────────────────────────────────
    from currency_middleware import CurrencyConverter

    converter = CurrencyConverter()          # auto-fetches live rates on first use

    # Convert a single value
    eur_value = converter.to_eur(5000, "CHF")   # → ~5,300 EUR

    # Convert an entire profession dict (creates new dict, does not mutate)
    prof_eur = converter.convert_profession(profession_dict, source_currency="CHF")

    # Attach converter to Flask app
    app.converter = CurrencyConverter(auto_refresh_hours=6)

USAGE (standalone — inject into profession JSON before sending to frontend)
────────────────────────────────────────────────────────────────────────────
    python currency_middleware.py --file professions_gb.json --output professions_gb_eur.json

API
────
    Primary:  https://api.frankfurter.app/latest?from=EUR   (ECB rates, free, no key)
    Fallback: hardcoded rates (updated 2026-04, accurate to ~1%)
"""

import json
import os
import time
import argparse
import threading
import urllib.request
from datetime import datetime
from copy import deepcopy

# ─────────────────────────────────────────────────────────────────────────────
# Hardcoded fallback rates (amount of native currency per 1 EUR)
# Updated: 2026-04 — refresh these periodically if API is unreliable
# ─────────────────────────────────────────────────────────────────────────────
FALLBACK_RATES_PER_EUR = {
    "CHF": 0.934,    # 1 EUR = 0.934 CHF  →  1 CHF = 1.071 EUR
    "DKK": 7.461,    # 1 EUR = 7.461 DKK  →  1 DKK = 0.134 EUR  (quasi-fixed peg)
    "GBP": 0.838,    # 1 EUR = 0.838 GBP  →  1 GBP = 1.193 EUR
    "NOK": 11.62,    # 1 EUR = 11.62 NOK  →  1 NOK = 0.0860 EUR
    "SEK": 11.38,    # 1 EUR = 11.38 SEK  →  1 SEK = 0.0879 EUR
}

# Income fields that contain monetary values and should be converted
INCOME_FIELDS = [
    "income_at_start",
    "income_at_peak",
    "income_at_retirement",
    "income_when_retired",
    "average_gross_monthly",
]

ANCHOR_FIELD = "gross_monthly"

# Monetary parameters per fitted-curve archetype.
# These are in native currency units and must be scaled on conversion.
# Parameters NOT listed (k, shape, scale, alpha, beta, span, c-exponent in
# concave_growth) are dimensionless rates or time spans — they must NOT be scaled.
_ARCHETYPE_MONETARY_PARAMS: dict[str, list[str]] = {
    "logarithmic":    ["y_max", "c"],
    "concave_growth": ["a", "b"],
    "near_linear":    ["a", "b"],
    "gamma_lognormal": ["baseline", "amplitude"],
    "hump_shaped":    ["baseline", "amplitude"],
    "step_function":  ["y_max", "c"],   # also ceiling_income + breakpoints — handled inline
}

FRANKFURTER_API = "https://api.frankfurter.app/latest?from=EUR"


class CurrencyConverter:
    """
    Thread-safe currency converter with live rate fetching and fallback.

    Parameters
    ----------
    auto_refresh_hours : float
        How often to re-fetch live rates (default: 6 hours).
    """

    def __init__(self, auto_refresh_hours: float = 6.0):
        self._rates_per_eur: dict = dict(FALLBACK_RATES_PER_EUR)
        self._rate_date: str | None = None
        self._rate_source: str = "fallback"
        self._last_fetch: float = 0.0
        self._refresh_interval: float = auto_refresh_hours * 3600
        self._refresh_lock = threading.Lock()
        self._fetch_live_rates()

    # ── Public API ────────────────────────────────────────────────────────────

    def to_eur(self, value: float, currency: str) -> float:
        """Convert a value in `currency` to EUR. Returns value unchanged for EUR."""
        currency_code = (currency or "EUR").upper().strip()
        if currency_code == "EUR":
            return value
        self._maybe_refresh()
        rate = self._rates_per_eur.get(currency_code)
        if rate is None:
            raise ValueError(
                f"Unknown currency '{currency}'. "
                f"Supported: EUR, {', '.join(sorted(self._rates_per_eur))}"
            )
        return round(value / rate, 2)

    def convert_profession(self, profession: dict, source_currency: str) -> dict:
        """
        Return a deep copy of `profession` with all income values converted to EUR.
        Adds a `converted_to_eur` metadata flag. Does not mutate the original.
        """
        source_currency = (source_currency or "EUR").upper().strip()
        if source_currency == "EUR":
            return deepcopy(profession)

        p = deepcopy(profession)

        # Convert top-level income fields
        for field in INCOME_FIELDS:
            if field in p and p[field] is not None:
                p[field] = self.to_eur(p[field], source_currency)

        # Convert anchor points
        for anchor in p.get("income_curve", {}).get("anchor_points", []):
            if ANCHOR_FIELD in anchor:
                anchor[ANCHOR_FIELD] = self.to_eur(anchor[ANCHOR_FIELD], source_currency)

        # Convert fitted_curve monetary parameters.
        # Only the parameters that represent income levels are scaled; dimensionless
        # shape/rate/exponent parameters (k, alpha, beta, shape, scale, span, c in
        # concave_growth) are left untouched because they describe curve shape, not
        # currency-denominated magnitudes.
        if "income_curve" in p:
            fc = p["income_curve"].get("fitted_curve", {})
            archetype = p["income_curve"].get("archetype", "")
            monetary_params = _ARCHETYPE_MONETARY_PARAMS.get(archetype, [])

            if monetary_params and fc:
                params = fc.get("parameters", {})
                for param in monetary_params:
                    if param in params:
                        params[param] = self.to_eur(params[param], source_currency)

            if archetype == "step_function" and fc:
                # ceiling_income is a standalone monetary field
                if "ceiling_income" in fc:
                    fc["ceiling_income"] = self.to_eur(fc["ceiling_income"], source_currency)
                # breakpoints duplicate the anchor_points in CHF
                for bp in fc.get("breakpoints", []):
                    if ANCHOR_FIELD in bp:
                        bp[ANCHOR_FIELD] = self.to_eur(bp[ANCHOR_FIELD], source_currency)
                # logarithmic_approximation is a secondary fit also in native currency
                log_approx = fc.get("logarithmic_approximation", {})
                for param in ["y_max", "c"]:
                    if param in log_approx:
                        log_approx[param] = self.to_eur(log_approx[param], source_currency)

        # Update curve currency annotation
        if "income_curve" in p:
            p["income_curve"]["currency"] = "EUR"
            p["income_curve"]["original_currency"] = source_currency
            p["income_curve"]["fx_rate_used"] = round(1 / self._rates_per_eur[source_currency.upper()], 6)
            p["income_curve"]["fx_rate_date"] = self._rate_date or "fallback"
            p["income_curve"]["fx_rate_source"] = self._rate_source

        p["converted_to_eur"] = True
        return p

    def convert_file(self, data: dict) -> dict:
        """
        Return a deep copy of an entire profession JSON file with all income
        values converted to EUR. Adds a conversion note to metadata.
        """
        source_currency = (data.get("metadata", {}).get("currency", "EUR") or "EUR").upper().strip()
        if source_currency == "EUR":
            return deepcopy(data)

        result = deepcopy(data)
        result["metadata"]["currency_original"] = source_currency
        result["metadata"]["currency"] = "EUR"
        result["metadata"]["fx_conversion"] = {
            "converted_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "source_currency": source_currency,
            "target_currency": "EUR",
            "rate_source": self._rate_source,
            "rate_date": self._rate_date or "fallback",
            "note": (
                "All income_* fields, anchor_points, and fitted_curve monetary "
                "parameters have been converted to EUR at the rate shown. "
                "Source JSON files retain original native-currency values as "
                "the authoritative data source."
            ),
        }

        result["professions"] = [
            self.convert_profession(p, source_currency)
            for p in result.get("professions", [])
        ]
        return result

    def rates_summary(self) -> dict:
        """Return current rates and metadata for inspection."""
        return {
            "source": self._rate_source,
            "date": self._rate_date,
            "rates_eur_to_native": dict(self._rates_per_eur),
            "rates_native_to_eur": {
                k: round(1 / v, 6) for k, v in self._rates_per_eur.items()
            },
        }

    # ── Internal ──────────────────────────────────────────────────────────────

    def _maybe_refresh(self):
        if time.time() - self._last_fetch > self._refresh_interval:
            with self._refresh_lock:
                if time.time() - self._last_fetch > self._refresh_interval:
                    self._fetch_live_rates()

    def _fetch_live_rates(self):
        try:
            req = urllib.request.Request(FRANKFURTER_API, headers={"User-Agent": "ICM/1.0"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                raw = json.loads(resp.read())
            rates = raw.get("rates", {})
            # Frankfurter returns how much native currency per 1 EUR
            for currency in FALLBACK_RATES_PER_EUR:
                if currency in rates:
                    self._rates_per_eur[currency] = rates[currency]
            self._rate_date = raw.get("date")
            self._rate_source = "frankfurter.app (ECB)"
            self._last_fetch = time.time()
            print(f"[CurrencyConverter] Live rates fetched: {self._rate_date} via {self._rate_source}")
        except Exception as exc:
            self._rate_source = "fallback (hardcoded 2026-04)"
            self._last_fetch = time.time()
            print(f"[CurrencyConverter] WARNING: Live rate fetch failed ({exc}). "
                  f"Using hardcoded fallback rates from 2026-04.")


# ─────────────────────────────────────────────────────────────────────────────
# Flask integration helper
# ─────────────────────────────────────────────────────────────────────────────

def init_app(app, auto_refresh_hours: float = 6.0):
    """
    Attach a CurrencyConverter to a Flask app instance.

    Usage in app.py:
        from currency_middleware import init_app as init_currency
        init_currency(app)

    Usage in a route:
        eur_value = app.converter.to_eur(gross_monthly, country_currency)
    """
    app.converter = CurrencyConverter(auto_refresh_hours=auto_refresh_hours)
    return app.converter


# ─────────────────────────────────────────────────────────────────────────────
# CLI — convert a single JSON file to EUR
# ─────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Convert a profession JSON file's income values to EUR."
    )
    parser.add_argument("--file",   help="Input professions_XX.json path")
    parser.add_argument("--output", help="Output path for EUR-converted file")
    parser.add_argument(
        "--rates",
        action="store_true",
        help="Print current exchange rates and exit",
    )
    args = parser.parse_args()

    converter = CurrencyConverter()

    if args.rates:
        print(json.dumps(converter.rates_summary(), indent=2))
        return

    if not args.file or not args.output:
        parser.error("--file and --output are required unless --rates is specified")

    with open(args.file, encoding="utf-8") as fh:
        data = json.load(fh)

    source_currency = (data.get("metadata", {}).get("currency", "EUR") or "EUR").upper().strip()
    if source_currency == "EUR":
        print(f"File is already in EUR. No conversion needed.")
        return

    converted = converter.convert_file(data)

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as fh:
        json.dump(converted, fh, indent=2, ensure_ascii=False)

    n_profs = len(converted["professions"])
    rate = 1 / converter._rates_per_eur[source_currency]
    print(
        f"Converted {n_profs} professions from {source_currency} → EUR "
        f"(rate: 1 {source_currency} = {rate:.4f} EUR, source: {converter._rate_source})\n"
        f"Output: {args.output}"
    )


# ─────────────────────────────────────────────────────────────────────────────
# Module-level singleton
#
# Allows ProfessionCurveEngine (and any other module) to share one
# CurrencyConverter instance — and therefore one rate-fetch lifecycle —
# across the entire process lifetime.
#
# Usage:
#     from data.currency_middleware import get_converter
#     eur = get_converter().to_eur(5000, "CHF")
#
# Call get_converter() once at app startup (e.g. in app.py) to pre-warm
# the ECB rate cache before the first request arrives.
# ─────────────────────────────────────────────────────────────────────────────
_singleton: "CurrencyConverter | None" = None
_singleton_lock = threading.Lock()


def get_converter() -> "CurrencyConverter":
    """
    Return the shared module-level CurrencyConverter instance.
    Created (and live rates fetched) on first call; reused on all subsequent
    calls.  Thread-safe via double-checked locking.
    """
    global _singleton
    if _singleton is None:
        with _singleton_lock:
            if _singleton is None:
                _singleton = CurrencyConverter()
    return _singleton


if __name__ == "__main__":
    main()