#!/usr/bin/env python3
"""
fix_icm_currency.py — one-shot, idempotent fixer for the ICM currency defects.

Run from the icm/ folder:

    python fix_icm_currency.py            # DRY RUN: shows every change, writes nothing
    python fix_icm_currency.py --apply    # writes changes (creates .bak backups first)

It performs three edits, each independently idempotent (safe to re-run):

  1. backend/data/currency_middleware.py
       - adds IDR, INR, BRL, MXN, NGN, PKR, BDT to FALLBACK_RATES_PER_EUR
       - extends the module-docstring currency list
  2. backend/model/utils.py
       - adds the same 7 keys to Utils.CURRENCY_PER_EUR (kept in sync)
  3. backend/engines/tax/tax_engine_*.py
       - adds  ENGINE_CURRENCY = "<ccy>"  to every NATIVE engine that lacks it
       - SKIPS engines that already declare it
       - SKIPS engines that EUR sanity-test as EUR-based (won't mislabel them)
       - SKIPS + flags engines carrying an explicit "do NOT add ENGINE_CURRENCY"
         note (se/no), leaving that human decision to you

Detection of native-vs-EUR is done by the same dual-path scale test as the
audit: feed 3000 and 3000*rate, see which interpretation yields a sane EUR net.
"""
from __future__ import annotations
import argparse
import importlib
import os
import sys
import shutil

CWD = os.getcwd()
for _p in (CWD, os.path.join(CWD, "backend")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

# Verified mid-market rates, early June 2026 (units of currency per 1 EUR).
NEW_RATES = [
    # code,   rate,       ecb,   comment
    ("IDR", 20850.0,   True,  "1 EUR = 20,850 IDR   ->  1 IDR ~ 0.0000480 EUR"),
    ("INR", 111.00,    True,  "1 EUR = 111.00 INR    ->  1 INR ~ 0.00901 EUR"),
    ("BRL", 5.9000,    True,  "1 EUR = 5.9000 BRL    ->  1 BRL ~ 0.1695 EUR"),
    ("MXN", 20.4100,   True,  "1 EUR = 20.4100 MXN   ->  1 MXN ~ 0.0490 EUR"),
    ("NGN", 1595.00,   False, "1 EUR ~ 1,595 NGN     ->  1 NGN ~ 0.000627 EUR  (CBN official; non-ECB; parallel rate differs)"),
    ("PKR", 323.00,    False, "1 EUR ~ 323.00 PKR    ->  1 PKR ~ 0.003096 EUR  (non-ECB source)"),
    ("BDT", 142.84,    False, "1 EUR ~ 142.84 BDT    ->  1 BDT ~ 0.007001 EUR  (non-ECB source)"),
]
NEW_CODES = [r[0] for r in NEW_RATES]

# Country -> native currency for the engine-marker step.
EXPECTED_CCY = {
    "GB": "GBP", "SE": "SEK", "NO": "NOK", "DK": "DKK", "CH": "CHF",
    "JP": "JPY", "US": "USD", "AU": "AUD", "CN": "CNY", "PL": "PLN",
    "TR": "TRY", "RU": "RUB", "NZ": "NZD", "ID": "IDR", "BD": "BDT",
    "BR": "BRL", "IN": "INR", "MX": "MXN", "NG": "NGN", "PK": "PKR",
}
EUROZONE = {"BE", "NL", "DE", "FR", "LU", "AT", "ES", "IT", "IE", "FI", "HR"}

# Engines confirmed NATIVE by source review but invisible to the scale test:
#   US — USD~EUR near-parity makes 3000 and 3000*rate land in the same brackets
#   RU — flat ~13% tax is scale-invariant, so current ~= correct at any denomination
# Both hold native brackets with NO internal FX, so they must be marked.
FORCE_NATIVE = {"US": "USD", "RU": "RUB"}
# Rates used purely for native-vs-EUR detection (the 13 already-known + our 7).
DETECT_RATES = {
    "CHF": 0.9156, "DKK": 7.4726, "GBP": 0.8641, "NOK": 10.8215, "SEK": 10.8420,
    "AUD": 1.6259, "CNY": 7.9989, "JPY": 184.37, "NZD": 1.9735, "PLN": 4.2318,
    "TRY": 53.3534, "USD": 1.1761, "RUB": 85.00,
    **{c: r for c, r, *_ in NEW_RATES},
}

CHANGES: list[str] = []
WARNINGS: list[str] = []


def backup_and_write(path: str, new_text: str, apply: bool):
    if not apply:
        return
    shutil.copy2(path, path + ".bak")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(new_text)


# ── 1 & 2: rate tables ────────────────────────────────────────────────────────

def patch_middleware(apply: bool):
    path = os.path.join("backend", "data", "currency_middleware.py")
    if not os.path.exists(path):
        WARNINGS.append(f"middleware not found at {path} — skipped")
        return
    txt = open(path, encoding="utf-8").read()

    if all(f'"{c}"' in txt.split("FALLBACK_RATES_PER_EUR")[1].split("}")[0] for c in NEW_CODES):
        CHANGES.append(f"[ ok ] {path}: FALLBACK_RATES_PER_EUR already has all 7 — no change")
    else:
        anchor = '    "RUB": 85.00,     # 1 EUR ≈ 85 RUB     →  1 RUB ≈ 0.0118 EUR  (non-ECB source)\n'
        if anchor not in txt:
            # tolerate minor formatting drift: anchor on the RUB key only
            cand = [ln for ln in txt.splitlines(keepends=True) if '"RUB"' in ln and "85" in ln]
            if not cand:
                WARNINGS.append(f"{path}: could not find RUB anchor line; FALLBACK table NOT patched")
                anchor = None
            else:
                anchor = cand[0]
        if anchor:
            ecb_block, non_ecb_block = "", ""
            for code, rate, ecb, comment in NEW_RATES:
                line = f'    "{code}": {rate},'.ljust(22) + f"# {comment}\n"
                if ecb:
                    ecb_block += line
                else:
                    non_ecb_block += line
            insert = (
                "    # Added 2026-06 — ECB-published (live-refreshed by _fetch_live_rates)\n"
                + ecb_block
                + "    # Added 2026-06 — NOT ECB-published; static fallback only\n"
                + non_ecb_block
            )
            txt = txt.replace(anchor, anchor + insert, 1)
            CHANGES.append(f"[EDIT] {path}: added {', '.join(NEW_CODES)} to FALLBACK_RATES_PER_EUR")

    # docstring currency list
    doc_anchor = "NZ/NZD, PL/PLN, RU/RUB, TR/TRY, US/USD) via the ECB-backed Frankfurter API,"
    if "ID/IDR" in txt:
        CHANGES.append(f"[ ok ] {path}: docstring currency list already extended")
    elif doc_anchor in txt:
        doc_new = ("NZ/NZD, PL/PLN, RU/RUB, TR/TRY, US/USD, plus ID/IDR, IN/INR, BR/BRL,\n"
                   "MX/MXN, NG/NGN, PK/PKR, BD/BDT) via the ECB-backed Frankfurter API,")
        txt = txt.replace(doc_anchor, doc_new, 1)
        CHANGES.append(f"[EDIT] {path}: extended docstring currency list")
    else:
        WARNINGS.append(f"{path}: docstring anchor not found; list NOT updated (cosmetic)")

    backup_and_write(path, txt, apply)


def patch_utils(apply: bool):
    path = os.path.join("backend", "model", "utils.py")
    if not os.path.exists(path):
        WARNINGS.append(f"utils not found at {path} — skipped")
        return
    txt = open(path, encoding="utf-8").read()
    table_region = txt.split("CURRENCY_PER_EUR")[1].split("}")[0] if "CURRENCY_PER_EUR" in txt else ""
    if all(f'"{c}"' in table_region for c in NEW_CODES):
        CHANGES.append(f"[ ok ] {path}: CURRENCY_PER_EUR already has all 7 — no change")
        backup_and_write(path, txt, apply)
        return
    cand = [ln for ln in txt.splitlines(keepends=True)
            if '"RUB"' in ln and "85" in ln and "approximate" in ln]
    if not cand:
        cand = [ln for ln in txt.splitlines(keepends=True) if '"RUB"' in ln and "85" in ln]
    if not cand:
        WARNINGS.append(f"{path}: RUB anchor not found; CURRENCY_PER_EUR NOT patched")
        return
    anchor = cand[0]
    block = "        # Added 2026-06 (keep in sync with currency_middleware.FALLBACK_RATES_PER_EUR)\n"
    for code, rate, ecb, _ in NEW_RATES:
        tag = "" if ecb else "    # non-ECB; approximate"
        block += f'        "{code}": {rate},{tag}\n'
    txt = txt.replace(anchor, anchor + block, 1)
    CHANGES.append(f"[EDIT] {path}: added {', '.join(NEW_CODES)} to Utils.CURRENCY_PER_EUR")
    backup_and_write(path, txt, apply)


# ── 3: engine markers ─────────────────────────────────────────────────────────

def detect_native(engine, ccy: str):
    """Return (is_native, current_eur, correct_eur) via the dual-path scale test."""
    R = DETECT_RATES.get(ccy)
    try:
        current = engine.compute_net_monthly(3000.0, "EmployeeSalary", 1.0)
    except Exception:
        return None, None, None
    if not R:
        return None, current, None
    try:
        correct = engine.compute_net_monthly(3000.0 * R, "EmployeeSalary", 1.0) / R
    except Exception:
        return None, current, None
    is_native = (1200 <= correct <= 2800) and abs(correct - current) > 75
    return is_native, current, correct


def insert_marker(path: str, ccy: str, apply: bool) -> bool:
    txt = open(path, encoding="utf-8").read()
    if "ENGINE_CURRENCY" in txt:
        return False  # already present or explicitly noted — caller handles messaging
    line = f'\n# Currency this engine computes in. The simulator reads this and applies\n# EUR<->{ccy} conversion around compute_net_monthly (see Utils.convert_currency_amount).\nENGINE_CURRENCY: str = "{ccy}"\n'
    fut = "from __future__ import annotations\n"
    if fut in txt:
        txt = txt.replace(fut, fut + line, 1)
    else:
        # insert after the module docstring (first closing triple-quote)
        end = txt.find('"""', txt.find('"""') + 3)
        if end == -1:
            txt = line.lstrip("\n") + "\n" + txt
        else:
            end += 3
            txt = txt[:end] + "\n" + line + txt[end:]
    backup_and_write(path, txt, apply)
    return True


def patch_engines(apply: bool):
    try:
        from engines.tax.tax_engine_registry import SUPPORTED_COUNTRIES
    except Exception as exc:
        WARNINGS.append(f"could not import registry ({exc}); engine markers SKIPPED")
        return
    tax_dir = os.path.join("backend", "engines", "tax")
    for code in SUPPORTED_COUNTRIES:
        if code in EUROZONE:
            continue
        ccy = EXPECTED_CCY.get(code)
        path = os.path.join(tax_dir, f"tax_engine_{code.lower()}.py")
        if not os.path.exists(path):
            WARNINGS.append(f"{code}: {path} not found — skipped")
            continue
        src = open(path, encoding="utf-8").read()
        try:
            eng = importlib.import_module(f"engines.tax.tax_engine_{code.lower()}")
        except Exception as exc:
            WARNINGS.append(f"{code}: import failed ({type(exc).__name__}: {exc}) — skipped")
            continue
        if getattr(eng, "ENGINE_CURRENCY", None):
            CHANGES.append(f"[ ok ] {code}: already declares ENGINE_CURRENCY='{eng.ENGINE_CURRENCY}'")
            continue
        if "do NOT add ENGINE_CURRENCY" in src or "do not add ENGINE_CURRENCY" in src:
            CHANGES.append(f"[ ok ] {code}: EUR-interface engine (internal conversion); "
                           f"correctly left unmarked per its architecture note")
            continue
        if code in FORCE_NATIVE:
            insert_marker(path, FORCE_NATIVE[code], apply)
            CHANGES.append(f"[EDIT] {code}: native confirmed by source review (scale-test blind) "
                           f"-> add ENGINE_CURRENCY='{FORCE_NATIVE[code]}'")
            continue
        is_native, cur, cor = detect_native(eng, ccy)
        if is_native is True:
            insert_marker(path, ccy, apply)
            CHANGES.append(f"[EDIT] {code}: NATIVE (current€{cur:.0f} vs correct€{cor:.0f}) "
                           f"-> add ENGINE_CURRENCY='{ccy}'")
        elif is_native is False:
            WARNINGS.append(f"{code}: scale-test says EUR-based (current€{cur:.0f}); "
                            f"NOT marking — review manually")
        else:
            WARNINGS.append(f"{code}: could not run detection — review manually (expected {ccy})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="write changes (default is dry-run)")
    args = ap.parse_args()

    patch_middleware(args.apply)
    patch_utils(args.apply)
    patch_engines(args.apply)

    mode = "APPLIED" if args.apply else "DRY RUN (no files written)"
    print(f"\n{'='*88}\nICM currency fixer — {mode}\n{'='*88}")
    print("\nChanges:")
    for c in CHANGES:
        print(f"  {c}")
    if WARNINGS:
        print("\nNeeds your attention:")
        for w in WARNINGS:
            print(f"  [!] {w}")
    if not args.apply:
        print("\nRe-run with --apply to write these changes (a .bak backup is made per file).")
    print()


if __name__ == "__main__":
    main()