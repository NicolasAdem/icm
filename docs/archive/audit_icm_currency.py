#!/usr/bin/env python3
"""
audit_icm_currency.py — ICM currency integration auditor (tax engines + JSON curves)

Run from the icm/ folder:   python audit_icm_currency.py

SECTION 1 — Tax engines
  For every SUPPORTED_COUNTRY, replicates the simulator's currency path and uses
  a dual-path scale test (feed 3000 and 3000*rate) to classify each engine as
  OK / NATIVE-UNMARKED (broken) / EUR-based / etc. This is the corrected
  detector — the old eff%>60 heuristic missed native engines whose flat levies
  kept the effective rate in a 'sane' band, so it is NOT used here.

SECTION 2 — Profession-curve JSON
  For every backend/data/profession_curves/professions_*.json, checks that:
    - metadata.currency is present and matches the country's expected currency
    - that currency is convertible (in the rate tables) so convert_file() works
    - converted EUR income magnitudes are plausible
    - the file is not MISLABELLED (currency=EUR but values look native, or vice-versa)
  Uses the live CurrencyConverter.convert_file(), i.e. the real production path.

Run this AFTER fix_icm_currency.py --apply to confirm everything is green.
"""
from __future__ import annotations
import glob
import json
import os
import statistics
import sys

CWD = os.getcwd()
for _p in (CWD, os.path.join(CWD, "backend")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

EUROZONE = {"BE", "NL", "DE", "FR", "LU", "AT", "ES", "IT", "IE", "FI", "HR"}
EXPECTED = {
    "GB": "GBP", "SE": "SEK", "NO": "NOK", "DK": "DKK", "CH": "CHF",
    "JP": "JPY", "US": "USD", "AU": "AUD", "CN": "CNY", "PL": "PLN",
    "TR": "TRY", "RU": "RUB", "NZ": "NZD", "ID": "IDR", "BD": "BDT",
    "BR": "BRL", "IN": "INR", "MX": "MXN", "NG": "NGN", "PK": "PKR",
}

def expected_ccy(code: str) -> str:
    return "EUR" if code.upper() in EUROZONE else EXPECTED.get(code.upper(), "?")

# Engines that take EUR and return EUR, converting internally with a fixed
# tax-year rate (confirmed by source review). They must NOT carry ENGINE_CURRENCY
# and are correct precisely because they are unmarked.
EUR_INTERFACE = {"SE", "NO"}

# Plausible monthly EUR gross bands for a profession-curve median.
#   < EUR_HARD_MIN  : implausibly low even for the poorest economies -> real error
#   EUR_HARD_MIN..EUR_SOFT_MIN : low but plausible for a low-income economy -> soft note
#   EUR_SOFT_MIN..EUR_MAX : normal
#   > EUR_MAX : implausibly high -> real error (likely a mislabel)
EUR_HARD_MIN, EUR_SOFT_MIN, EUR_MAX = 80.0, 400.0, 80_000.0


# ── SECTION 1: tax engines ────────────────────────────────────────────────────

def audit_engines():
    print(f"\n{'='*100}\nSECTION 1 — TAX ENGINES\n{'='*100}")
    try:
        from engines.tax.tax_engine_registry import SUPPORTED_COUNTRIES, get_tax_engine
        from model.utils import Utils
    except Exception as exc:
        print(f"  cannot import registry/Utils: {exc}")
        return
    print(f"{'CC':<3}{'ccy':<5}{'marker':<7}{'cur€':>8}{'correct€':>10}  verdict")
    print("-" * 100)
    problems = 0
    for code in SUPPORTED_COUNTRIES:
        ccy = expected_ccy(code)
        try:
            eng = get_tax_engine(code)
        except Exception as exc:
            print(f"{code:<3}{ccy:<5}{'-':<7}{'-':>8}{'-':>10}  IMPORT ERROR: {type(exc).__name__}")
            problems += 1
            continue
        marker = getattr(eng, "ENGINE_CURRENCY", None)
        try:
            cur = eng.compute_net_monthly(3000.0, "EmployeeSalary", 1.0)
        except Exception as exc:
            print(f"{code:<3}{ccy:<5}{str(marker or '-'):<7}{'FAIL':>8}{'-':>10}  compute error: {type(exc).__name__}")
            problems += 1
            continue
        # corrected path via the production converter
        correct = None
        if ccy != "EUR":
            try:
                amt = Utils.convert_currency_amount(3000.0, "EUR", ccy)
                net = eng.compute_net_monthly(amt, "EmployeeSalary", 1.0)
                correct = Utils.convert_currency_amount(net, ccy, "EUR")
            except Exception:
                correct = None
        cur_s = f"{cur:8.0f}"
        cor_s = f"{correct:10.0f}" if correct is not None else f"{'n/a':>10}"

        if code in EUROZONE:
            verdict = "OK (eurozone)"
        elif marker == ccy:
            verdict = "OK (native, marker present)"
        elif marker and marker != ccy:
            verdict = f"MARKER MISMATCH: declares {marker}, expected {ccy}"; problems += 1
        else:  # no marker, non-eurozone
            if code in EUR_INTERFACE:
                verdict = "OK (EUR-interface, internal conversion by design)"
            else:
                is_native = (correct is not None and 1200 <= correct <= 2800 and abs(correct - cur) > 75)
                if is_native:
                    verdict = f"NATIVE-UNMARKED (BROKEN) -> needs ENGINE_CURRENCY='{ccy}'"; problems += 1
                elif correct is None:
                    verdict = f"no rate for {ccy} -> would fall back (currency missing?)"; problems += 1
                else:
                    verdict = "EUR-based (no marker) — review if intended"
        print(f"{code:<3}{ccy:<5}{str(marker or '-'):<7}{cur_s}{cor_s}  {verdict}")
    print("-" * 100)
    print(f"Section 1 problems: {problems}")
    return problems


# ── SECTION 2: profession-curve JSON ──────────────────────────────────────────

def _income_values(profession: dict, income_fields, anchor_field) -> list[float]:
    vals = []
    for f in income_fields:
        v = profession.get(f)
        if isinstance(v, (int, float)) and v > 0:
            vals.append(float(v))
    for a in profession.get("income_curve", {}).get("anchor_points", []):
        v = a.get(anchor_field)
        if isinstance(v, (int, float)) and v > 0:
            vals.append(float(v))
    return vals


def audit_json():
    print(f"\n{'='*100}\nSECTION 2 — PROFESSION-CURVE JSON\n{'='*100}")
    try:
        from data.currency_middleware import (
            get_converter, INCOME_FIELDS, ANCHOR_FIELD,
        )
        conv = get_converter()
    except Exception as exc:
        print(f"  cannot import currency_middleware: {exc}")
        return 0

    paths = sorted(glob.glob(os.path.join("backend", "data", "profession_curves", "professions_*.json")))
    if not paths:
        print("  no professions_*.json files found under backend/data/profession_curves/")
        return 0

    print(f"{'file':<22}{'meta':<5}{'exp':<5}{'rawMed':>10}{'eurMed':>9}  verdict")
    print("-" * 100)
    problems = 0
    for path in paths:
        fname = os.path.basename(path)
        code = fname.replace("professions_", "").replace(".json", "").upper()
        exp = expected_ccy(code)
        try:
            data = json.load(open(path, encoding="utf-8"))
        except Exception as exc:
            print(f"{fname:<22}{'?':<5}{exp:<5}{'-':>10}{'-':>9}  UNREADABLE: {type(exc).__name__}"); problems += 1
            continue
        meta_ccy = (data.get("metadata", {}).get("currency") or "EUR").upper().strip()
        profs = data.get("professions", [])
        raw_vals = [v for p in profs for v in _income_values(p, INCOME_FIELDS, ANCHOR_FIELD)]
        raw_med = statistics.median(raw_vals) if raw_vals else 0.0

        # convert via production path
        eur_med, conv_err = None, None
        try:
            converted = conv.convert_file(data)
            eur_vals = [v for p in converted.get("professions", [])
                        for v in _income_values(p, INCOME_FIELDS, ANCHOR_FIELD)]
            eur_med = statistics.median(eur_vals) if eur_vals else 0.0
        except Exception as exc:
            conv_err = f"{type(exc).__name__}: {exc}"

        verdicts = []
        if data.get("metadata", {}).get("currency") is None:
            verdicts.append("no metadata.currency (assumed EUR)")
        if meta_ccy != exp:
            verdicts.append(f"CCY MISMATCH meta={meta_ccy} expected={exp}"); problems += 1
        if conv_err:
            verdicts.append(f"CONVERT FAILS ({conv_err.split(':')[0]})"); problems += 1
        # mislabel: tagged EUR but raw magnitudes look native
        if meta_ccy == "EUR" and raw_med > 25_000:
            verdicts.append(f"LIKELY MISLABELLED native (rawMed={raw_med:,.0f} too big for EUR)"); problems += 1
        # converted magnitude sanity (tiered: low-income economies are not errors)
        if eur_med is not None and eur_med > 0:
            if eur_med < EUR_HARD_MIN or eur_med > EUR_MAX:
                verdicts.append(f"EUR median {eur_med:,.0f} implausible (likely error)"); problems += 1
            elif eur_med < EUR_SOFT_MIN:
                verdicts.append(f"LOW €{eur_med:,.0f}/mo — plausible for a low-income economy, verify")
        if not verdicts:
            verdicts.append("OK")

        raw_s = f"{raw_med:,.0f}" if raw_med else "-"
        eur_s = f"{eur_med:,.0f}" if eur_med else ("ERR" if conv_err else "-")
        print(f"{fname:<22}{meta_ccy:<5}{exp:<5}{raw_s:>10}{eur_s:>9}  {'; '.join(verdicts)}")
    print("-" * 100)
    print(f"Section 2 problems: {problems}")
    return problems


if __name__ == "__main__":
    p1 = audit_engines() or 0
    p2 = audit_json() or 0
    print(f"\n{'='*100}\nTOTAL PROBLEMS: {p1 + p2}   (0 = fully integrated)\n{'='*100}\n")