#!/usr/bin/env python3
"""
engine_integration_audit.py — ICM tax-engine / currency integration auditor

Run from the `icm/` folder:

    python engine_integration_audit.py

For every country in SUPPORTED_COUNTRIES it replicates the EXACT currency path
that simulator_finances_of_person._initialize_incomes uses, and classifies the
result. No model state is touched; this only imports the engines and the FX
helper, so it is safe to run against the live tree.

What each verdict means
-----------------------
  OK                  engine runs and returns a sane net for a 3,000 EUR input
  SILENT MISREAD      engine is native-currency but declares no ENGINE_CURRENCY,
                      so the simulator feeds it raw EUR -> wrong by the FX factor,
                      with NO exception raised (the dangerous case)
  FX MISSING          engine/marker is fine but the currency is absent from the
                      rate tables -> convert raises -> permanent weight fallback
  IMPORT ERROR        engine module does not import at all -> not integrated
  CHECK               heuristic could not decide; eyeball the eff% column
"""

from __future__ import annotations

import os
import sys
import traceback

# --- make the icm/ and icm/backend/ roots importable ------------------------
CWD = os.getcwd()
for _p in (CWD, os.path.join(CWD, "backend")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from model.utils import Utils
    from engines.tax.tax_engine_registry import (
        SUPPORTED_COUNTRIES,
        get_tax_engine,
    )
except Exception as exc:  # noqa: BLE001
    print("FATAL: could not import the registry / Utils.")
    print("Are you running this from the icm/ folder? Underlying error:")
    print(f"  {type(exc).__name__}: {exc}")
    sys.exit(1)

# Ground truth: what currency each country *should* compute in, and which
# countries are eurozone (so EUR is correct, not a missing marker).
EUROZONE = {"BE", "NL", "DE", "FR", "LU", "AT", "ES", "IT", "IE", "FI", "HR"}
EXPECTED_CCY = {
    "GB": "GBP", "SE": "SEK", "NO": "NOK", "DK": "DKK", "CH": "CHF",
    "JP": "JPY", "US": "USD", "AU": "AUD", "CN": "CNY", "PL": "PLN",
    "TR": "TRY", "RU": "RUB", "NZ": "NZD", "ID": "IDR", "BD": "BDT",
    "BR": "BRL", "IN": "INR", "MX": "MXN", "NG": "NGN", "PK": "PKR",
}

PROBE_GROSS_EUR = 3000.0          # a normal mid-range monthly gross
INCOME_TYPE = "EmployeeSalary"


def fx_pair_supported(target_ccy: str) -> bool:
    """True if Utils can convert EUR -> target without raising."""
    if target_ccy == "EUR":
        return True
    try:
        Utils.convert_currency_amount(1.0, "EUR", target_ccy)
        return True
    except Exception:  # noqa: BLE001
        return False


def production_net_eur(engine, declared_ccy: str):
    """
    Replicate simulator_finances_of_person._initialize_incomes EXACTLY:
        convert EUR->native, compute_net_monthly, convert native->EUR.
    Returns (net_eur, None) on success or (None, error_string) on the path
    that the simulator would treat as a fallback.
    """
    try:
        amt = (
            Utils.convert_currency_amount(PROBE_GROSS_EUR, "EUR", declared_ccy)
            if declared_ccy != "EUR"
            else PROBE_GROSS_EUR
        )
        net_native = engine.compute_net_monthly(amt, INCOME_TYPE, 1.0)
        net_eur = (
            Utils.convert_currency_amount(net_native, declared_ccy, "EUR")
            if declared_ccy != "EUR"
            else net_native
        )
        return Utils.to_euro_amount(net_eur), None
    except Exception as exc:  # noqa: BLE001
        return None, f"{type(exc).__name__}: {exc}"


def classify(code, declared, expected, eurozone, fx_ok, net_eur, err):
    if err is not None:
        return f"FX MISSING / FALLBACK ({err.split(':')[0]})"
    eff = (1.0 - net_eur / PROBE_GROSS_EUR) * 100.0 if net_eur is not None else None
    # Eurozone: EUR is the correct, expected behaviour.
    if eurozone:
        if eff is not None and 10 <= eff <= 60:
            return "OK (eurozone, EUR)"
        return "CHECK (eurozone, odd eff%)"
    # Non-eurozone with a declared native currency that matches expectation.
    if declared == expected and declared != "EUR":
        if not fx_ok:
            return f"FX MISSING (no {expected} rate)"
        if eff is not None and 10 <= eff <= 65:
            return "OK (native, converted)"
        return "CHECK (declared native, odd eff%)"
    # Non-eurozone but engine defaulted to EUR (no marker).
    if declared == "EUR":
        if eff is not None and eff > 60:
            return f"SILENT MISREAD -> add ENGINE_CURRENCY='{expected}'"
        return f"EUR-based? verify vs native {expected} (se/no intend this)"
    # Declared something, but not the expected currency.
    return f"MISLABELED: declares {declared}, expected {expected}"


def main():
    rows = []
    for code in SUPPORTED_COUNTRIES:
        expected = "EUR" if code in EUROZONE else EXPECTED_CCY.get(code, "?")
        eurozone = code in EUROZONE
        try:
            engine = get_tax_engine(code)
        except Exception as exc:  # noqa: BLE001
            rows.append((code, "<import error>", "-", expected, "-", "-", "-",
                         f"IMPORT ERROR: {type(exc).__name__}: {exc}"))
            continue

        module_short = getattr(engine, "__name__", "?").replace(
            "engines.tax.tax_engine_", ""
        )
        declared = getattr(engine, "ENGINE_CURRENCY", "EUR")
        fx_ok = fx_pair_supported(expected if expected != "?" else declared)
        net_eur, err = production_net_eur(engine, declared)
        eff = (
            f"{(1.0 - net_eur / PROBE_GROSS_EUR) * 100.0:5.1f}"
            if net_eur is not None else "  -  "
        )
        net_str = f"{net_eur:8.2f}" if net_eur is not None else "   FAIL "
        verdict = classify(code, declared, expected, eurozone, fx_ok, net_eur, err)
        rows.append((code, module_short, declared, expected,
                     "yes" if fx_ok else "NO", net_str, eff, verdict))

    # ---- print -------------------------------------------------------------
    hdr = ("CC", "engine", "decl", "exp", "fx?", "net(EUR3000)", "eff%", "verdict")
    print(f"\n{'='*108}")
    print(f"ICM tax-engine / currency integration audit  (probe: {PROBE_GROSS_EUR:.0f} "
          f"EUR/mo {INCOME_TYPE})")
    print(f"{'='*108}")
    print(f"{hdr[0]:<3}{hdr[1]:<8}{hdr[2]:<6}{hdr[3]:<5}{hdr[4]:<5}"
          f"{hdr[5]:<14}{hdr[6]:<7}{hdr[7]}")
    print("-" * 108)
    for r in rows:
        print(f"{r[0]:<3}{r[1]:<8}{r[2]:<6}{r[3]:<5}{r[4]:<5}{r[5]:<14}{r[6]:<7}{r[7]}")
    print("-" * 108)

    # ---- summary -----------------------------------------------------------
    def count(pred):
        return sum(1 for r in rows if pred(r[7]))

    print("\nSummary")
    print(f"  total countries        : {len(rows)}")
    print(f"  clean (OK ...)         : {count(lambda v: v.startswith('OK'))}")
    print(f"  SILENT MISREAD         : {count(lambda v: v.startswith('SILENT'))}")
    print(f"  FX MISSING / FALLBACK  : {count(lambda v: 'FX MISSING' in v or 'FALLBACK' in v)}")
    print(f"  IMPORT ERROR           : {count(lambda v: v.startswith('IMPORT'))}")
    print(f"  needs eyeball (CHECK / verify / MISLABELED): "
          f"{count(lambda v: v.startswith('CHECK') or 'verify' in v or v.startswith('MISLABELED'))}")
    print()


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001
        print("Unexpected failure:")
        traceback.print_exc()