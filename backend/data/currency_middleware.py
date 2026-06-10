"""
ICM Currency Conversion Middleware
====================================
Provides live EUR conversion rates for all non-EUR profession curve files
(CH/CHF, DK/DKK, GB/GBP, NO/NOK, SE/SEK, plus AU/AUD, CN/CNY, JP/JPY,
NZ/NZD, PL/PLN, RU/RUB, TR/TRY, US/USD, plus ID/IDR, IN/INR, BR/BRL,
MX/MXN, NG/NGN, PK/PKR, BD/BDT) via the ECB-backed Frankfurter API,
with hardcoded fallback rates when the API is unreachable.

RUB note: the ECB suspended publication of the EUR/RUB reference rate on
1 March 2022 and Frankfurter inherits that suspension, so the live-rate
fetch will silently leave the RUB entry at its hardcoded fallback value.
This is intentional — uniform fallback handling, with the rate accepted as
less reliable than the other currencies. Refresh the RUB entry from a
non-ECB source (e.g. Russian Central Bank / Wise / exchange-rates.org)
when updating the fallback snapshot.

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
# Snapshot: 2026-05-08 from the ECB euro foreign exchange reference rates
# (https://www.ecb.europa.eu/stats/shared/pdf/eurofxref.pdf).
# RUB is not published by the ECB (suspended 2022-03-01) — its value here
# comes from non-ECB sources (Wise / exchange-rates.org, ~mid-May 2026) and
# should be treated as approximate. Refresh these periodically if the live
# API is unreliable or the snapshot drifts more than ~5%.
# ─────────────────────────────────────────────────────────────────────────────
FALLBACK_RATES_PER_EUR = {
    # Original five — ECB-published
    "CHF": 0.9156,    # 1 EUR = 0.9156 CHF  →  1 CHF ≈ 1.092 EUR
    "DKK": 7.4726,    # 1 EUR = 7.4726 DKK  →  1 DKK ≈ 0.134 EUR  (quasi-fixed peg)
    "GBP": 0.8641,    # 1 EUR = 0.8641 GBP  →  1 GBP ≈ 1.157 EUR
    "NOK": 10.8215,   # 1 EUR = 10.8215 NOK →  1 NOK ≈ 0.0924 EUR
    "SEK": 10.8420,   # 1 EUR = 10.8420 SEK →  1 SEK ≈ 0.0922 EUR
    # Added 2026-05 — ECB-published
    "AUD": 1.6259,    # 1 EUR = 1.6259 AUD  →  1 AUD ≈ 0.615 EUR
    "CNY": 7.9989,    # 1 EUR = 7.9989 CNY  →  1 CNY ≈ 0.125 EUR
    "JPY": 184.37,    # 1 EUR = 184.37 JPY  →  1 JPY ≈ 0.00542 EUR
    "NZD": 1.9735,    # 1 EUR = 1.9735 NZD  →  1 NZD ≈ 0.507 EUR
    "PLN": 4.2318,    # 1 EUR = 4.2318 PLN  →  1 PLN ≈ 0.236 EUR
    "TRY": 53.3534,   # 1 EUR = 53.3534 TRY →  1 TRY ≈ 0.0187 EUR
    "USD": 1.1761,    # 1 EUR = 1.1761 USD  →  1 USD ≈ 0.850 EUR
    # Added 2026-05 — NOT ECB-published (suspended 2022-03-01); approximate
    "RUB": 85.00,     # 1 EUR ≈ 85 RUB     →  1 RUB ≈ 0.0118 EUR  (non-ECB source)
    # Added 2026-06 — ECB-published (live-refreshed by _fetch_live_rates)
    "IDR": 20850.0,   # 1 EUR = 20,850 IDR   ->  1 IDR ~ 0.0000480 EUR
    "INR": 111.0,     # 1 EUR = 111.00 INR    ->  1 INR ~ 0.00901 EUR
    "BRL": 5.9,       # 1 EUR = 5.9000 BRL    ->  1 BRL ~ 0.1695 EUR
    "MXN": 20.41,     # 1 EUR = 20.4100 MXN   ->  1 MXN ~ 0.0490 EUR
    # Added 2026-06 — NOT ECB-published; static fallback only
    "NGN": 1595.0,    # 1 EUR ~ 1,595 NGN     ->  1 NGN ~ 0.000627 EUR  (CBN official; non-ECB; parallel rate differs)
    "PKR": 323.0,     # 1 EUR ~ 323.00 PKR    ->  1 PKR ~ 0.003096 EUR  (non-ECB source)
    "BDT": 142.84,    # 1 EUR ~ 142.84 BDT    ->  1 BDT ~ 0.007001 EUR  (non-ECB source)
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
            # Exact reciprocal — to_eur() divides by the EUR→native rate at
            # full precision, so the annotated rate must be its exact inverse.
            # (round(..., 6) here understated IDR/NGN-class rates by up to 0.4 %.)
            p["income_curve"]["fx_rate_used"] = 1.0 / self._rates_per_eur[source_currency]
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
        """Return current rates and metadata for inspection.

        ``_rates_per_eur`` (EUR→native) is the single source of truth;
        ``rates_native_to_eur`` is derived as its *exact* reciprocal so that
        ``fwd * inv == 1.0`` holds by construction for every currency.
        Do NOT round the reciprocal to a fixed number of decimal places:
        for high-denomination currencies (e.g. IDR ≈ 20 850/EUR) the
        reciprocal is ~4.8e-5, and rounding to 6 dp leaves only two
        significant digits — a 0.4 % error that broke the invariant.
        """
        return {
            "source": self._rate_source,
            "date": self._rate_date,
            "rates_eur_to_native": dict(self._rates_per_eur),
            "rates_native_to_eur": {
                k: 1.0 / v for k, v in self._rates_per_eur.items()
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
            self._rate_source = "fallback (hardcoded 2026-05)"
            self._last_fetch = time.time()
            print(f"[CurrencyConverter] WARNING: Live rate fetch failed ({exc}). "
                  f"Using hardcoded fallback rates from 2026-05.")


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