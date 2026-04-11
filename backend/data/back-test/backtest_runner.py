#!/usr/bin/env python3
"""
backtest_runner.py — ICM Model Validation: Back-Test Harness
=============================================================
Goal 1: Run the acquired simulation for each client in a CSV of historical
records, compare predicted end-of-period asset balance against actual
observed balance, and produce a summary report with MAE, median error,
and breakdowns by profession and age bracket.

CSV CONTRACT
------------
The runner expects a CSV with the following columns (all columns optional
unless marked REQUIRED). The runner is resilient: it logs warnings for
missing columns and skips rows with critical missing values.

REQUIRED:
  client_id              — unique identifier (string/int)
  date_of_birth          — ISO date string YYYY-MM-DD
  actual_total_assets    — observed total asset balance at snapshot date (EUR float)

STRONGLY RECOMMENDED:
  gender                 — "Male" / "Female" (default: "Male")
  profession             — profession name matching parameters.json ProfessionList
  income_type            — "EmployeeSalary" / "SelfEmployedIncome" / "CivilServant"
  gross_monthly_income   — gross monthly income in EUR at snapshot date
  country                — ISO 2-letter country code (default: "BE")
  snapshot_date          — ISO date string YYYY-MM-DD (default: today)

OPTIONAL PRODUCTS (assets at snapshot date, EUR):
  primary_current_bal    — primary current account balance
  primary_savings_bal    — primary savings account balance
  primary_invest_bal     — primary investment balance
  els_savings_bal        — savings account elsewhere
  els_invest_bal         — investment elsewhere

OPTIONAL LIABILITIES:
  primary_credit_bal     — outstanding credit/mortgage balance (positive = debt)
  primary_credit_rate    — annual interest rate on primary credit (decimal, e.g. 0.03)
  primary_credit_months  — remaining months on primary credit

OPTIONAL EXTRA:
  dependants             — number of dependants (int, default: 0)
  number_of_holders      — number of product holders (int, default: 1)

USAGE
-----
  python backtest_runner.py --csv clients.csv --params icm/config/parameters.json
  python backtest_runner.py --csv clients.csv --params icm/config/parameters.json \\
      --output report.json --country BE

REPORT OUTPUT
-------------
Writes a JSON report to --output (default: backtest_report.json) and prints
a human-readable summary to stdout.

The report contains:
  summary:
    n_clients             — total rows processed
    n_errors              — rows that raised exceptions
    mae                   — mean absolute error (EUR)
    median_error          — median signed error (EUR)
    median_absolute_error — median absolute error (EUR)
    mean_pct_error        — mean percentage error (%)
    rmse                  — root mean square error (EUR)
    r_squared             — R² of predicted vs actual
  by_profession:   {profession: {n, mae, median_error, mean_pct_error}}
  by_age_bracket:  {"25-34": {n, mae, ...}, "35-44": {...}, ...}
  rows:            list of per-client results (for debugging / drill-down)
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import math
import os
import sys
import traceback
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Any

# ── Path bootstrap ─────────────────────────────────────────────────────────────
# Allow running from the repo root or from inside icm/.
_HERE = Path(__file__).resolve().parent
_ICM = next(
    (p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists()),
    _HERE,  # fallback: assume we're already inside icm/
)
_BACKEND = _ICM / "backend"

for _p in [str(_ICM), str(_BACKEND)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

# ── ICM imports ─────────────────────────────────────────────────────────────
try:
    from model.model_io import Input, Output, OutputResults
    from model.model_parameters import Parameters
    from model.utils import Utils
    from model.model_simple import (
        InputPersonalia, InputIncome, InputProduct, InputProject, InputExpectedResults
    )
    from simulators.simulator import Simulator
except ImportError as exc:
    print(f"ERROR: Cannot import ICM simulation stack: {exc}")
    print("Ensure you are running from the repo root and that backend/ is reachable.")
    sys.exit(1)

# ── Logging ─────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO, format="[BACKTEST %(levelname)s] %(message)s")
log = logging.getLogger("backtest")


# ════════════════════════════════════════════════════════════════════════════
# CSV → InputRow dataclass
# ════════════════════════════════════════════════════════════════════════════

class InputRow:
    """Parsed, validated representation of one CSV row."""
    __slots__ = [
        "client_id", "date_of_birth", "gender", "profession", "income_type",
        "gross_monthly_income", "country", "snapshot_date",
        "primary_current_bal", "primary_savings_bal", "primary_invest_bal",
        "els_savings_bal", "els_invest_bal",
        "primary_credit_bal", "primary_credit_rate", "primary_credit_months",
        "dependants", "actual_total_assets",
    ]

    def __init__(self, row: dict[str, str], row_num: int):
        def _f(k: str, default: float = 0.0) -> float:
            v = row.get(k, "").strip()
            if not v:
                return default
            try:
                return float(v.replace(",", ""))
            except ValueError:
                log.warning("Row %d: cannot parse '%s' as float for column '%s'", row_num, v, k)
                return default

        def _i(k: str, default: int = 0) -> int:
            return int(_f(k, float(default)))

        def _s(k: str, default: str = "") -> str:
            return row.get(k, "").strip() or default

        def _d(k: str) -> date | None:
            v = row.get(k, "").strip()
            if not v:
                return None
            for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y"):
                try:
                    return datetime.strptime(v, fmt).date()
                except ValueError:
                    continue
            log.warning("Row %d: cannot parse date '%s' for column '%s'", row_num, v, k)
            return None

        self.client_id           = _s("client_id", f"row_{row_num}")
        self.date_of_birth       = _d("date_of_birth")
        self.gender              = _s("gender", "Male")
        self.profession          = _s("profession", "EMPLOYEE PRIVATE SECTOR")
        self.income_type         = _s("income_type", "EmployeeSalary")
        self.gross_monthly_income = _f("gross_monthly_income", 3000.0)
        self.country             = _s("country", "BE").upper()
        self.snapshot_date       = _d("snapshot_date") or date.today()
        self.primary_current_bal = _f("primary_current_bal")
        self.primary_savings_bal = _f("primary_savings_bal")
        self.primary_invest_bal  = _f("primary_invest_bal")
        self.els_savings_bal     = _f("els_savings_bal")
        self.els_invest_bal      = _f("els_invest_bal")
        self.primary_credit_bal  = _f("primary_credit_bal")
        self.primary_credit_rate = _f("primary_credit_rate", 0.03)
        self.primary_credit_months = _i("primary_credit_months", 180)
        self.dependants          = _i("dependants")
        self.actual_total_assets = _f("actual_total_assets")

    def validate(self) -> list[str]:
        """Return a list of validation error strings (empty = valid)."""
        errors = []
        if self.date_of_birth is None:
            errors.append("Missing or unparseable date_of_birth")
        if self.actual_total_assets is None:
            errors.append("Missing actual_total_assets")
        return errors


# ════════════════════════════════════════════════════════════════════════════
# Build ICM Input from InputRow
# ════════════════════════════════════════════════════════════════════════════

def build_icm_input(row: InputRow, params: Parameters) -> Input:
    """Convert a parsed CSV row into an ICM Input object."""
    input_obj = Input()
    input_obj.country = row.country

    # ── Personalia ────────────────────────────────────────────────────────
    p = InputPersonalia()
    p.gender               = row.gender if row.gender in ("Male", "Female") else "Male"
    p.dat_of_birth         = row.date_of_birth
    p.number_of_dependants = row.dependants
    p.dependant_events     = []
    input_obj.personalia   = p

    # ── Income ────────────────────────────────────────────────────────────
    inc = InputIncome()
    inc.type             = row.income_type
    inc.profession       = row.profession
    inc.amount           = row.gross_monthly_income
    inc.fraction_of_time = 1.0
    input_obj.income_list = [inc]

    # ── Products ─────────────────────────────────────────────────────────
    def _add(lst, name, bal, extra=None):
        if abs(bal) < 0.01:
            return
        pr = InputProduct()
        pr.name              = name
        pr.balance           = bal
        pr.number_of_holders = 1
        if extra:
            for k, v in extra.items():
                setattr(pr, k, v)
        lst.append(pr)

    _add(input_obj.product_at_primary_list, "Primary Current Account", row.primary_current_bal)
    _add(input_obj.product_at_primary_list, "Primary Savings Account", row.primary_savings_bal)
    _add(input_obj.product_at_primary_list, "Primary Investment",      row.primary_invest_bal)
    _add(input_obj.product_elsewhere_list,  "Savings Account",         row.els_savings_bal)
    _add(input_obj.product_elsewhere_list,  "Investment",              row.els_invest_bal)

    if row.primary_credit_bal > 0:
        _add(input_obj.product_at_primary_list, "Primary Credit", -abs(row.primary_credit_bal), {
            "liability_type":                         "Constant",
            "liability_rate_per_year":                row.primary_credit_rate,
            "liability_remaining_maturity_in_months": row.primary_credit_months,
        })

    # ── Project (none for back-test) ──────────────────────────────────────
    proj = InputProject()
    proj.amount_own_funds        = 0.0
    proj.amount_credit           = 0.0
    proj.number_of_credit_takers = 1
    proj.type_of_payment         = "Constant"
    proj.rate_per_year           = 0.025
    proj.maturity_in_months      = 240
    proj.income_list             = []
    input_obj.project = proj

    # ── Expected results (minimal — we only care about the acquired total) ──
    exp = InputExpectedResults()
    exp.at_age             = []
    exp.at_event           = []
    exp.at_months_from_now = []
    input_obj.expected_results = exp

    return input_obj


# ════════════════════════════════════════════════════════════════════════════
# Run one client
# ════════════════════════════════════════════════════════════════════════════

def run_client(row: InputRow, params: Parameters) -> dict[str, Any]:
    """
    Run the acquired simulation for one client row.

    Returns a dict with keys:
      client_id, predicted_assets, actual_assets, error, abs_error, pct_error
      age_bracket, profession, country, status, error_message
    """
    result: dict[str, Any] = {
        "client_id":         row.client_id,
        "actual_assets":     row.actual_total_assets,
        "predicted_assets":  None,
        "error":             None,   # predicted - actual (signed)
        "abs_error":         None,
        "pct_error":         None,
        "age_at_snapshot":   None,
        "age_bracket":       None,
        "profession":        row.profession,
        "country":           row.country,
        "status":            "ok",
        "error_message":     None,
    }

    try:
        # Age at snapshot
        if row.date_of_birth and row.snapshot_date:
            dob = row.date_of_birth
            snap = row.snapshot_date
            age = (snap - dob).days / 365.25
            result["age_at_snapshot"] = round(age, 1)
            result["age_bracket"] = _age_bracket(age)

        input_obj = build_icm_input(row, params)
        input_obj.make_usable()
        input_prep = input_obj.deep_copy()

        sim   = Simulator()
        out   = Output()
        res_acq = OutputResults()

        input_prep.check_if_own_funds_is_somewhere_and_if_not_add_it()
        input_prep.check_if_future_income_there_and_if_so_move_to_project()
        sim.get_acquired(input_prep, params, res_acq, out)

        # apply discounting back to today so we compare on the same basis
        # (get_acquired already does this internally — res_acq is in present-value terms)
        predicted = res_acq.total_balance_of_assets or 0.0
        actual    = row.actual_total_assets

        result["predicted_assets"] = round(predicted, 2)
        result["error"]            = round(predicted - actual, 2)
        result["abs_error"]        = round(abs(predicted - actual), 2)
        result["pct_error"]        = (
            round((predicted - actual) / actual * 100, 2) if abs(actual) > 1 else None
        )

    except Exception as exc:
        result["status"]        = "error"
        result["error_message"] = f"{type(exc).__name__}: {exc}"
        log.warning("Client %s failed: %s", row.client_id, exc)

    return result


def _age_bracket(age: float) -> str:
    brackets = [(25, "18-24"), (35, "25-34"), (45, "35-44"),
                (55, "45-54"), (65, "55-64"), (75, "65-74"), (float("inf"), "75+")]
    for upper, label in brackets:
        if age < upper:
            return label
    return "75+"


# ════════════════════════════════════════════════════════════════════════════
# Aggregate statistics
# ════════════════════════════════════════════════════════════════════════════

def _stats(errors: list[float], actuals: list[float]) -> dict:
    if not errors:
        return {"n": 0, "mae": None, "median_error": None,
                "median_absolute_error": None, "mean_pct_error": None, "rmse": None}
    n      = len(errors)
    mae    = sum(abs(e) for e in errors) / n
    abs_e  = sorted(abs(e) for e in errors)
    sorted_e = sorted(errors)
    mid    = n // 2
    median = sorted_e[mid] if n % 2 else (sorted_e[mid-1] + sorted_e[mid]) / 2
    med_abs = abs_e[mid] if n % 2 else (abs_e[mid-1] + abs_e[mid]) / 2
    rmse   = math.sqrt(sum(e**2 for e in errors) / n)
    pct_errors = [e / a * 100 for e, a in zip(errors, actuals) if abs(a) > 1]
    mean_pct = sum(pct_errors) / len(pct_errors) if pct_errors else None

    return {
        "n":                    n,
        "mae":                  round(mae, 2),
        "median_error":         round(median, 2),
        "median_absolute_error": round(med_abs, 2),
        "mean_pct_error":       round(mean_pct, 2) if mean_pct is not None else None,
        "rmse":                 round(rmse, 2),
    }


def _r_squared(predicted: list[float], actual: list[float]) -> float | None:
    if len(predicted) < 2:
        return None
    mean_a = sum(actual) / len(actual)
    ss_tot = sum((a - mean_a) ** 2 for a in actual)
    ss_res = sum((p - a) ** 2 for p, a in zip(predicted, actual))
    if ss_tot < 1e-10:
        return None
    return round(1 - ss_res / ss_tot, 4)


def aggregate(rows: list[dict]) -> dict:
    ok = [r for r in rows if r["status"] == "ok" and r["error"] is not None]

    errors   = [r["error"]          for r in ok]
    actuals  = [r["actual_assets"]  for r in ok]
    preds    = [r["predicted_assets"] for r in ok]

    summary = _stats(errors, actuals)
    summary["n_clients"]  = len(rows)
    summary["n_ok"]       = len(ok)
    summary["n_errors"]   = len(rows) - len(ok)
    summary["r_squared"]  = _r_squared(preds, actuals)

    # ── By profession ─────────────────────────────────────────────────────
    by_prof: dict[str, dict[str, list]] = defaultdict(lambda: {"errors": [], "actuals": []})
    for r in ok:
        prof = r["profession"] or "UNKNOWN"
        by_prof[prof]["errors"].append(r["error"])
        by_prof[prof]["actuals"].append(r["actual_assets"])

    by_profession = {
        prof: _stats(d["errors"], d["actuals"])
        for prof, d in sorted(by_prof.items())
    }

    # ── By age bracket ────────────────────────────────────────────────────
    by_age: dict[str, dict[str, list]] = defaultdict(lambda: {"errors": [], "actuals": []})
    for r in ok:
        bracket = r["age_bracket"] or "UNKNOWN"
        by_age[bracket]["errors"].append(r["error"])
        by_age[bracket]["actuals"].append(r["actual_assets"])

    by_age_bracket = {
        bracket: _stats(d["errors"], d["actuals"])
        for bracket, d in sorted(by_age.items())
    }

    return {
        "summary":        summary,
        "by_profession":  by_profession,
        "by_age_bracket": by_age_bracket,
        "rows":           rows,
    }


# ════════════════════════════════════════════════════════════════════════════
# Report printing
# ════════════════════════════════════════════════════════════════════════════

def print_report(report: dict) -> None:
    s = report["summary"]
    print("\n" + "═" * 64)
    print("  ICM BACK-TEST REPORT")
    print("═" * 64)
    print(f"  Clients processed : {s['n_clients']}")
    print(f"  Successful runs   : {s['n_ok']}")
    print(f"  Errors            : {s['n_errors']}")
    print()
    print(f"  MAE               : €{s['mae']:>12,.2f}" if s['mae'] is not None else "  MAE               : N/A")
    print(f"  Median abs error  : €{s['median_absolute_error']:>12,.2f}" if s['median_absolute_error'] is not None else "  Median abs error  : N/A")
    print(f"  Median error      : €{s['median_error']:>+12,.2f}" if s['median_error'] is not None else "  Median error      : N/A")
    print(f"  Mean % error      : {s['mean_pct_error']:>+10.2f}%" if s['mean_pct_error'] is not None else "  Mean % error      : N/A")
    print(f"  RMSE              : €{s['rmse']:>12,.2f}" if s['rmse'] is not None else "  RMSE              : N/A")
    print(f"  R²                : {s['r_squared']:.4f}" if s['r_squared'] is not None else "  R²                : N/A")

    print("\n  ── By profession " + "─" * 47)
    print(f"  {'Profession':<40} {'n':>5} {'MAE':>12} {'Med%Err':>9}")
    print("  " + "─" * 69)
    for prof, st in report["by_profession"].items():
        mae_s   = f"€{st['mae']:>10,.0f}" if st['mae'] is not None else "        N/A"
        pct_s   = f"{st['mean_pct_error']:>+7.1f}%" if st['mean_pct_error'] is not None else "    N/A"
        print(f"  {prof:<40} {st['n']:>5} {mae_s} {pct_s}")

    print("\n  ── By age bracket " + "─" * 46)
    print(f"  {'Bracket':<12} {'n':>5} {'MAE':>12} {'Med%Err':>9}")
    print("  " + "─" * 41)
    for bracket, st in report["by_age_bracket"].items():
        mae_s = f"€{st['mae']:>10,.0f}" if st['mae'] is not None else "        N/A"
        pct_s = f"{st['mean_pct_error']:>+7.1f}%" if st['mean_pct_error'] is not None else "    N/A"
        print(f"  {bracket:<12} {st['n']:>5} {mae_s} {pct_s}")

    print("═" * 64 + "\n")


# ════════════════════════════════════════════════════════════════════════════
# CSV loader
# ════════════════════════════════════════════════════════════════════════════

def load_csv(path: Path) -> list[InputRow]:
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for i, raw_row in enumerate(reader, start=2):   # row 2 = first data row
            row = InputRow(raw_row, i)
            errors = row.validate()
            if errors:
                log.warning("Row %d (id=%s): validation errors %s — skipping", i, row.client_id, errors)
                continue
            rows.append(row)
    log.info("Loaded %d valid rows from %s", len(rows), path)
    return rows


# ════════════════════════════════════════════════════════════════════════════
# Parameter loading
# ════════════════════════════════════════════════════════════════════════════

def load_parameters(params_path: Path, country: str = "BE") -> Parameters:
    """
    Load parameters.json and optionally merge the country file.
    Mirrors the three-layer merge logic from app.py.
    """
    with open(params_path, encoding="utf-8") as fh:
        default_raw = json.load(fh)

    # Try loading country-specific file from config/countries/
    countries_dir = params_path.parent / "countries"
    country_raw: dict = {}
    country_file = countries_dir / f"{country.lower()}.json"
    if country_file.exists():
        with open(country_file, encoding="utf-8") as fh:
            raw = json.load(fh)
        country_raw = {k: v for k, v in raw.items() if not k.startswith("_") and k != "README"}
        log.info("Country file loaded: %s", country_file.name)
    else:
        log.info("No country file found for %s — using default parameters only", country)

    merged = {**default_raw, **country_raw}
    Utils.load_from_parameters(default_raw)
    return Parameters.from_dict(merged)


# ════════════════════════════════════════════════════════════════════════════
# Main
# ════════════════════════════════════════════════════════════════════════════

def main() -> None:
    parser = argparse.ArgumentParser(description="ICM back-test harness")
    parser.add_argument("--csv",     required=True, help="Path to client CSV file")
    parser.add_argument("--params",  required=True, help="Path to parameters.json")
    parser.add_argument("--output",  default="backtest_report.json", help="Output JSON path")
    parser.add_argument("--country", default="BE", help="Default country code (BE, NL, DE...)")
    parser.add_argument("--limit",   type=int, default=None, help="Process at most N clients (for testing)")
    parser.add_argument("--verbose", action="store_true", help="Log each client's result")
    args = parser.parse_args()

    csv_path    = Path(args.csv)
    params_path = Path(args.params)

    if not csv_path.exists():
        print(f"ERROR: CSV file not found: {csv_path}")
        sys.exit(1)
    if not params_path.exists():
        print(f"ERROR: parameters.json not found: {params_path}")
        sys.exit(1)

    log.info("Loading parameters from %s (country=%s)", params_path, args.country)
    params = load_parameters(params_path, args.country)

    log.info("Loading client CSV from %s", csv_path)
    input_rows = load_csv(csv_path)

    if args.limit:
        input_rows = input_rows[:args.limit]
        log.info("Limited to first %d rows", args.limit)

    results = []
    for i, row in enumerate(input_rows, start=1):
        if i % 100 == 0:
            log.info("Progress: %d / %d", i, len(input_rows))
        result = run_client(row, params)
        results.append(result)
        if args.verbose:
            status = result["status"]
            pred   = result.get("predicted_assets")
            actual = result.get("actual_assets")
            err    = result.get("error")
            log.info(
                "  %s: predicted=€%.0f actual=€%.0f error=€%+.0f [%s]",
                row.client_id,
                pred or 0, actual or 0, err or 0, status,
            )

    report = aggregate(results)
    print_report(report)

    output_path = Path(args.output)
    with open(output_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False, default=str)
    log.info("Report written to %s", output_path)


if __name__ == "__main__":
    main()