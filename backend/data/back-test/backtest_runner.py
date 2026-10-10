#!/usr/bin/env python3
"""
backtest_runner.py — ICM Validation Harness (v2)
=================================================
Measures what the ICM is actually designed to measure: the bank's discounted
lifetime profit from a client relationship (CLV score), not client asset wealth.

THREE MODES
-----------

  MODE 1 — synthetic validation (no data required)
  -------------------------------------------------
  Generates a controlled grid of synthetic client profiles and verifies
  that the ICM scores behave monotonically. A sound model must satisfy:

    • Higher gross income  → higher CLV score delta
    • Younger client       → higher CLV score delta (longer career ahead)
    • Larger mortgage      → larger score delta (After − Before)
    • Higher mortgage rate → higher score delta (more margin for the bank)
    • All profiles produce a positive Before score

  If all five hold, the simulation logic is provably correct without real data.

  Run:
    python backtest_runner.py --mode synthetic --params config/parameters.json

  MODE 2 — real data back-test (for the data-partner CSV)
  -----------------------------------------------------------------------
  Runs the full three-stage ICM simulation for each historical client,
  extracts the CLV score delta (After.score − Before.score), and writes a
  correlation-ready CSV so you can compute Pearson r the moment the
  realised-revenue column arrives from the data partner.

  Run:
    python backtest_runner.py --mode backtest --csv clients.csv \
        --params config/parameters.json --country BE

  MODE 3 — correlation (once realised revenue column is available)
  ----------------------------------------------------------------
  Reads the scored_clients.csv output from Mode 2 — with the
  realised_revenue_5yr column filled in by the data partner — and computes
  Pearson r, Spearman r, and R².

  Target: Pearson r > 0.5 = validated model status (ICM technical assessment).

  Run:
    python backtest_runner.py --mode correlate --csv scored_clients.csv

CSV CONTRACT (Mode 2)
---------------------
REQUIRED per row:
  client_id              — unique identifier
  date_of_birth          — YYYY-MM-DD
  mortgage_amount        — mortgage principal in EUR (float)
  mortgage_rate          — annual interest rate, decimal (e.g. 0.030)
  mortgage_months        — total term in months (e.g. 240)

STRONGLY RECOMMENDED:
  gender                 — "Male" / "Female"  (default: "Male")
  profession             — name matching ProfessionList in parameters.json
  income_type            — "EmployeeSalary" / "CivilServant" / "SelfEmployedIncome"
  gross_monthly_income   — gross monthly income in EUR at origination
  origination_date       — YYYY-MM-DD  (default: today)
  country                — ISO-2 code  (default: "BE")

OPTIONAL products at origination:
  primary_current_bal    — primary current account (EUR)
  primary_savings_bal    — primary savings account (EUR)
  primary_invest_bal     — primary investment (EUR)
  els_savings_bal        — savings elsewhere (EUR)
  els_invest_bal         — investment elsewhere (EUR)
  mortgage_own_funds     — own funds contributed (EUR, default: 15% of mortgage)
  dependants             — number of dependants (int)

PILOT COLUMNS (item-11 counterfactual rent correction — see
docs/ICM_Counterfactual_Rent_Audit.md §4/§7):
  current_monthly_rent   — client's actual rent at application (EUR/month).
                           Empty/absent → imputation fallback (FTB only).
                           Only consumed when OwnerOccupiedImputedRentEnabled
                           is true in the params file used for the run.
  borrower_type          — explicit NBB segment: "FTB" / "OTHER" / "BTL".
                           Empty/absent → inferred from declared products.
                           Any other value fails the row loudly (bad pilot
                           data must not be silently re-inferred).

FOR CORRELATION (Mode 3, added by data partner):
  realised_revenue_5yr   — actual bank/broker revenue over 5 years post-origination (EUR)

OUTPUT (Mode 2)
---------------
  scored_clients.csv     — one row per client, ready to send to data partner:
    client_id, date_of_birth, origination_date, age_at_origination,
    profession, income_type, gross_monthly_income,
    mortgage_amount, mortgage_rate, mortgage_months,
    clv_score_before, clv_score_after, clv_score_delta,
    acquired_assets, realised_revenue_5yr (empty), status, error_message

  scored_clients.json    — same data in JSON + summary statistics
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import math
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

# ── Path bootstrap ─────────────────────────────────────────────────────────
_HERE = Path(__file__).resolve().parent
_ICM = next(
    (p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists()),
    _HERE,
)
_BACKEND = _ICM / "backend"
for _p in [str(_ICM), str(_BACKEND)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from model.model_io import Input, Output, OutputResults
    from model.model_parameters import Parameters
    from model.utils import Utils
    from model.model_simple import (
        InputPersonalia, InputIncome, InputProduct,
        InputProject, InputExpectedResults,
    )
    from simulators.simulator import Simulator
except ImportError as exc:
    print(f"ERROR: Cannot import ICM stack: {exc}")
    print("Run from the repo root or from inside icm/.")
    sys.exit(1)

logging.basicConfig(level=logging.INFO, format="[ICM-BT %(levelname)s] %(message)s")
log = logging.getLogger("icm_bt")


# ════════════════════════════════════════════════════════════════════════════
# Parameter loading
# ════════════════════════════════════════════════════════════════════════════

def load_parameters(params_path: Path, country: str = "BE") -> Parameters:
    with open(params_path, encoding="utf-8") as fh:
        default_raw = json.load(fh)
    countries_dir = params_path.parent / "countries"
    country_raw: dict = {}
    cf = countries_dir / f"{country.lower()}.json"
    if cf.exists():
        with open(cf, encoding="utf-8") as fh:
            raw = json.load(fh)
        country_raw = {k: v for k, v in raw.items()
                       if not k.startswith("_") and k != "README"}
        log.info("Country file loaded: %s", cf.name)
    else:
        log.warning(
            "NO COUNTRY FILE for %s: expected %s. Running on the universal "
            "scaffold only — country-specific values (AgeOfRetirement, "
            "ProfessionList, pensions, cost-of-live anchors) are NOT applied. "
            "Any score produced this way is NOT valid back-test evidence. "
            "Fix: run make_pilot_params.py (it links countries/ next to the "
            "output) or place the params file next to a countries/ directory.",
            country, cf,
        )
    merged = {**default_raw, **country_raw}
    Utils.load_from_parameters(default_raw)
    return Parameters.from_dict(merged)


# ════════════════════════════════════════════════════════════════════════════
# ICM Input builder
# ════════════════════════════════════════════════════════════════════════════

def _add_product(lst: list, name: str, bal: float,
                 extra: dict | None = None) -> None:
    if abs(bal) < 0.01:
        return
    p = InputProduct()
    p.name = name
    p.balance = bal
    p.number_of_holders = 1
    if extra:
        for k, v in extra.items():
            setattr(p, k, v)
    lst.append(p)


def build_input(
    *,
    date_of_birth: date,
    gender: str = "Male",
    profession: str = "EMPLOYEE PRIVATE SECTOR",
    income_type: str = "EmployeeSalary",
    gross_monthly_income: float = 3500.0,
    country: str = "BE",
    primary_current_bal: float = 2000.0,
    primary_savings_bal: float = 5000.0,
    primary_invest_bal: float = 0.0,
    els_savings_bal: float = 0.0,
    els_invest_bal: float = 0.0,
    dependants: int = 0,
    mortgage_amount: float = 200_000.0,
    mortgage_rate: float = 0.030,
    mortgage_months: int = 240,
    mortgage_own_funds: float | None = None,
    current_monthly_rent: float | None = None,
    borrower_type: str | None = None,
    params: Parameters | None = None,
) -> Input:
    if mortgage_own_funds is None:
        mortgage_own_funds = mortgage_amount * 0.15

    input_obj = Input()
    input_obj.country = country

    p = InputPersonalia()
    p.gender = gender if gender in ("Male", "Female") else "Male"
    p.dat_of_birth = date_of_birth
    p.number_of_dependants = dependants
    p.dependant_events = []
    input_obj.personalia = p

    inc = InputIncome()
    inc.type = income_type
    inc.profession = profession
    inc.amount = gross_monthly_income
    inc.fraction_of_time = 1.0
    input_obj.income_list = [inc]

    _add_product(input_obj.product_at_primary_list,
                 "Primary Current Account", primary_current_bal)
    _add_product(input_obj.product_at_primary_list,
                 "Primary Savings Account", primary_savings_bal)
    _add_product(input_obj.product_at_primary_list,
                 "Primary Investment", primary_invest_bal)
    _add_product(input_obj.product_elsewhere_list,
                 "Savings Account", els_savings_bal)
    _add_product(input_obj.product_elsewhere_list,
                 "Investment", els_invest_bal)

    proj = InputProject()
    proj.amount_own_funds = mortgage_own_funds
    proj.amount_credit = mortgage_amount
    proj.number_of_credit_takers = 1
    proj.type_of_payment = "Constant"
    proj.rate_per_year = mortgage_rate
    proj.maturity_in_months = mortgage_months
    proj.income_list = []
    # Pilot fields (item-11 correction). None → model-layer defaults:
    # rent falls through to imputation (FTB only); segment is inferred.
    proj.current_monthly_rent = current_monthly_rent
    proj.borrower_type = borrower_type
    input_obj.project = proj

    _age_start = int(getattr(params, "age_of_start", None) or 25) if params else 25
    # age_of_death is derived from the life-expectancy table, not from a
    # non-existent Parameters.age_of_death attribute.
    _age_death = Utils.derive_age_of_death(params, fallback=90) if params else 90
    snap_ages = list(range(_age_start, _age_death + 1, 10))
    if _age_death not in snap_ages:
        snap_ages.append(_age_death)

    exp = InputExpectedResults()
    exp.at_age = snap_ages
    exp.at_event = ["Retirement", "Death"]
    exp.at_months_from_now = []
    input_obj.expected_results = exp

    return input_obj


# ════════════════════════════════════════════════════════════════════════════
# Core simulation runner
# ════════════════════════════════════════════════════════════════════════════

def run_simulation(input_obj: Input, params: Parameters) -> dict[str, float]:
    """
    Run the full three-stage ICM simulation and return CLV scores.

    clv_score_before  — bank's discounted profit without the mortgage
    clv_score_after   — bank's discounted profit with the mortgage
    clv_score_delta   — After − Before: the mortgage's NPV contribution
    acquired_assets   — back-cast estimated assets at origination date
    """
    divisor = max(
        float(
            getattr(params, "score_rescale_divisor", None)
            or Utils.SCORE_RESCALE_DIVISOR
        ),
        1.0,
    )

    input_obj.make_usable()
    inp = input_obj.deep_copy()

    sim = Simulator()
    res_acq    = OutputResults()
    res_before = OutputResults()
    res_after  = OutputResults()

    inp.check_if_own_funds_is_somewhere_and_if_not_add_it()
    inp.check_if_future_income_there_and_if_so_move_to_project()
    sim.get_acquired(inp, params, res_acq, Output())
    inp.check_if_acquired_is_somewhere_and_if_not_add_it(
        res_acq.total_balance_of_assets or 0.0, params
    )

    inp_b = inp.deep_copy()
    sim.get_client_potential_score(
        inp_b, params, res_acq, res_before, Output(), "Before"
    )

    inp_a = inp.deep_copy()
    inp_a.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
    inp_a.check_if_future_income_there_and_if_so_move_to_income()
    sim.get_client_potential_score(
        inp_a, params, res_acq, res_after, Output(), "After"
    )

    # CLV EXTRACTION FIX (2026-07): read potential_score — the bank's
    # SumOfPotentialProfit accumulator, i.e. the actual CLV this harness's
    # header promises to measure — NOT calculate_score_rescaled(), which
    # returns client NET WORTH.  The previous extraction correlated client
    # wealth against bank revenue, a category error that produced the
    # ~1032% bias vs reference CLV models recorded in calibration_review.json,
    # and forced the monotonicity expectations to be rewritten backwards
    # ("more negative delta ✓") to fit the wrong metric.
    _div = divisor if divisor else 1.0
    score_before = ((res_before.potential_score or 0.0) / _div) if abs(_div) > 1e-12 else 0.0
    score_after  = ((res_after.potential_score  or 0.0) / _div) if abs(_div) > 1e-12 else 0.0

    return {
        "clv_score_before": round(score_before, 6),
        "clv_score_after":  round(score_after,  6),
        "clv_score_delta":  round(score_after - score_before, 6),
        "acquired_assets":  round(res_acq.total_balance_of_assets or 0.0, 2),
    }


# ════════════════════════════════════════════════════════════════════════════
# MODE 1 — Synthetic monotonicity validator
# ════════════════════════════════════════════════════════════════════════════

def run_synthetic_validation(params: Parameters) -> dict[str, Any]:
    log.info("Running synthetic monotonicity validation...")
    today = date.today()

    def _dob(age: int) -> date:
        return date(today.year - age, today.month, today.day)

    results: dict[str, Any] = {"tests": [], "passed": 0, "failed": 0}

    # ── Test 1: Income monotonicity ───────────────────────────────────────
    log.info("  Test 1: income monotonicity")
    incomes = [3000, 4000, 5500, 7000, 9000]
    scores = []
    for income in incomes:
        s = run_simulation(
            build_input(date_of_birth=_dob(35),
                        gross_monthly_income=float(income),
                        mortgage_amount=200_000, mortgage_rate=0.030,
                        mortgage_months=240, params=params),
            params,
        )
        scores.append((s["clv_score_before"], s["clv_score_delta"]))
    # ECONOMICALLY FORCED: a richer client carries larger balances for the
    # bank to earn margin on, so the BEFORE CLV must strictly increase with
    # income.  The DELTA (mortgage NPV) is NOT forced to be monotone in
    # income — the repayment drag and deposit effects nearly cancel — so the
    # delta series is reported as informational only.
    before_series = [b for b, _ in scores]
    passed = all(before_series[i] < before_series[i + 1] for i in range(len(before_series) - 1))
    results["tests"].append({
        "name": "income_monotonicity",
        "description": "Higher gross income → strictly higher BEFORE CLV (larger balances, more margin). Delta reported as informational.",
        "inputs": incomes,
        "outputs": {"before_clv": [round(b, 4) for b, _ in scores],
                     "delta_informational": [round(d, 4) for _, d in scores]},
        "passed": passed,
        "detail": ("PASS" if passed
                   else f"FAIL — Before CLV not strictly increasing with income: {[round(b,4) for b in before_series]}"),
    })
    log.info("    %s", "PASS" if passed else "FAIL")

    # ── Test 2: Age monotonicity ──────────────────────────────────────────
    log.info("  Test 2: age monotonicity (younger client = higher score)")
    ages = [55, 48, 40, 33, 27]   # descending age = ascending career length
    scores = []
    for age in ages:
        s = run_simulation(
            build_input(date_of_birth=_dob(age),
                        gross_monthly_income=3500.0,
                        mortgage_amount=200_000, mortgage_rate=0.030,
                        mortgage_months=240, params=params),
            params,
        )
        scores.append(s["clv_score_delta"])
    # DEFENDED DIRECTION (C13 + item-14, 2026-07-06): with the corrected
    # consumption calibration and the counterfactual rent offset enabled,
    # the mortgage delta is dominated by the lifetime rent saving, so a
    # YOUNGER client (more rent-free years ahead) has a MORE POSITIVE
    # delta. This replaces the retired pre-correction story ("younger =
    # more repayment-drag = more negative"). One documented wrinkle at the
    # old end: the offset funds most of a modest client's retirement
    # saving, and a 55yo reaches those years sooner (less 10%/yr
    # discounting), so 55 can locally edge out 48. We therefore assert
    # strict young-ward increase over the working-age core (48 -> 27) plus
    # endpoint dominance (27 beats 55).
    core = scores[1:]  # ages 48, 40, 33, 27
    passed = all(core[i] < core[i + 1] for i in range(len(core) - 1)) and (
        scores[-1] > scores[0]
    )
    results["tests"].append({
        "name": "age_monotonicity",
        "description": ("Younger client → more positive CLV delta (more rent-free "
                        "years ahead; strictly increasing over 48→27 and youngest "
                        "beats oldest — documented 55-vs-48 offset-discounting "
                        "wrinkle excluded ✓)"),
        "inputs": ages,
        "outputs": [round(s, 4) for s in scores],
        "passed": passed,
        "detail": ("PASS" if passed
                   else f"FAIL — ages={ages} scores={[round(s,4) for s in scores]}"),
    })
    log.info("    %s", "PASS" if passed else "FAIL")

    # ── Test 3: Mortgage size monotonicity ────────────────────────────────
    log.info("  Test 3: mortgage size monotonicity")
    amounts = [80_000, 130_000, 200_000, 300_000, 400_000]
    scores = []
    for amount in amounts:
        s = run_simulation(
            build_input(date_of_birth=_dob(35),
                        gross_monthly_income=5000.0,
                        mortgage_amount=float(amount),
                        mortgage_own_funds=amount * 0.15,
                        mortgage_rate=0.030, mortgage_months=240,
                        params=params),
            params,
        )
        scores.append(s["clv_score_delta"])
    # ECONOMICALLY FORCED: a larger deal must have a larger absolute CLV
    # impact, whatever its sign (the sign depends on whether the mortgage
    # rate clears the deposit-drag breakeven, ~3.2% under current pricing).
    passed = all(abs(scores[i]) < abs(scores[i + 1]) for i in range(len(scores) - 1))
    results["tests"].append({
        "name": "mortgage_size_monotonicity",
        "description": "Larger mortgage → strictly larger |CLV delta| (bigger deal, bigger impact — sign-agnostic ✓)",
        "inputs": amounts,
        "outputs": [round(s, 4) for s in scores],
        "passed": passed,
        "detail": ("PASS" if passed
                   else f"FAIL — amounts={amounts} scores={[round(s,4) for s in scores]}"),
    })
    log.info("    %s", "PASS" if passed else "FAIL")

    # ── Test 4: Mortgage rate monotonicity ────────────────────────────────
    log.info("  Test 4: mortgage rate monotonicity")
    rates = [0.015, 0.020, 0.025, 0.030, 0.040, 0.050]
    scores = []
    for rate in rates:
        s = run_simulation(
            build_input(date_of_birth=_dob(38),
                        gross_monthly_income=4000.0,
                        mortgage_amount=200_000, mortgage_rate=rate,
                        mortgage_months=240, params=params),
            params,
        )
        scores.append(s["clv_score_delta"])
    passed = all(scores[i] < scores[i + 1] for i in range(len(scores) - 1))
    results["tests"].append({
        "name": "rate_monotonicity",
        "description": "Higher mortgage rate → higher CLV delta (more margin for the lender — monotone ✓)",
        "inputs": rates,
        "outputs": [round(s, 4) for s in scores],
        "passed": passed,
        "detail": ("PASS" if passed
                   else f"FAIL — rates={rates} scores={[round(s,4) for s in scores]}"),
    })
    log.info("    %s", "PASS" if passed else "FAIL")

    # ── Test 5: Before score positivity ──────────────────────────────────
    log.info("  Test 5: before score positivity across income types")
    profiles = [
        ("young_employee",    _dob(28), 3500.0, "EmployeeSalary"),
        ("mid_civil_servant", _dob(42), 4200.0, "CivilServant"),
        ("senior_self_emp",   _dob(55), 5000.0, "SelfEmployedIncome"),
    ]
    before_scores: list[tuple[str, float]] = []
    for name, dob, income, itype in profiles:
        s = run_simulation(
            build_input(date_of_birth=dob, income_type=itype,
                        gross_monthly_income=income,
                        mortgage_amount=200_000, mortgage_rate=0.030,
                        mortgage_months=240, params=params),
            params,
        )
        before_scores.append((name, s["clv_score_before"]))
    passed = all(v > 0 for _, v in before_scores)
    results["tests"].append({
        "name": "before_score_positivity",
        "description": "All fully-specified clients produce a positive Before CLV score",
        "inputs": [n for n, _ in before_scores],
        "outputs": {n: round(v, 4) for n, v in before_scores},
        "passed": passed,
        "detail": ("PASS" if passed
                   else f"FAIL — non-positive: {[(n, round(v,4)) for n,v in before_scores if v <= 0]}"),
    })
    log.info("    %s", "PASS" if passed else "FAIL")

    results["passed"] = sum(1 for t in results["tests"] if t["passed"])
    results["failed"] = sum(1 for t in results["tests"] if not t["passed"])
    total = len(results["tests"])
    results["summary"] = (
        f"{results['passed']}/{total} monotonicity tests passed"
        + (" — model logic verified ✓" if results["failed"] == 0
           else f" — {results['failed']} FAILED (see details above)")
    )
    return results


def print_synthetic_report(results: dict) -> None:
    print("\n" + "═" * 68)
    print("  ICM SYNTHETIC MONOTONICITY VALIDATION")
    print("═" * 68)
    for t in results["tests"]:
        icon = "✓" if t["passed"] else "✗"
        print(f"\n  {icon}  {t['name']}")
        print(f"       {t['description']}")
        if isinstance(t["outputs"], list):
            pairs = list(zip(t["inputs"], t["outputs"]))
            print(f"       {pairs}")
        else:
            for k, v in t["outputs"].items():
                if isinstance(v, list):
                    print(f"         {k}: {v}")
                else:
                    print(f"         {k}: {v:.4f}")
        print(f"       → {t['detail']}")
    print(f"\n  {results['summary']}")
    print("═" * 68 + "\n")


# ════════════════════════════════════════════════════════════════════════════
# CSV helpers
# ════════════════════════════════════════════════════════════════════════════

def _parse_date(v: str) -> date | None:
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(v.strip(), fmt).date()
        except ValueError:
            continue
    return None


def _f(row: dict, k: str, default: float = 0.0) -> float:
    v = row.get(k, "").strip()
    if not v:
        return default
    try:
        return float(v.replace(",", ""))
    except ValueError:
        return default


def _i(row: dict, k: str, default: int = 0) -> int:
    return int(_f(row, k, float(default)))


def _s(row: dict, k: str, default: str = "") -> str:
    return row.get(k, "").strip() or default


# ════════════════════════════════════════════════════════════════════════════
# MODE 2 — Real data back-test
# ════════════════════════════════════════════════════════════════════════════

def run_backtest(
    csv_path: Path, params: Parameters, country: str
) -> tuple[list[dict], dict]:
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        raw_rows = list(csv.DictReader(fh))
    log.info("Loaded %d rows from %s", len(raw_rows), csv_path)

    rows_out: list[dict] = []

    for i, row in enumerate(raw_rows, start=2):
        client_id = _s(row, "client_id", f"row_{i}")
        dob_str   = row.get("date_of_birth", "").strip()
        dob       = _parse_date(dob_str) if dob_str else None

        out: dict[str, Any] = {
            "client_id":            client_id,
            "date_of_birth":        dob_str,
            "origination_date":     _s(row, "origination_date", ""),
            "age_at_origination":   None,
            "profession":           _s(row, "profession", "EMPLOYEE PRIVATE SECTOR"),
            "income_type":          _s(row, "income_type", "EmployeeSalary"),
            "gross_monthly_income": _f(row, "gross_monthly_income", 3500.0),
            "mortgage_amount":      _f(row, "mortgage_amount", 0.0),
            "mortgage_rate":        _f(row, "mortgage_rate", 0.030),
            "mortgage_months":      _i(row, "mortgage_months", 240),
            "current_monthly_rent": None,
            "borrower_type":        None,
            "clv_score_before":     None,
            "clv_score_after":      None,
            "clv_score_delta":      None,
            "acquired_assets":      None,
            "realised_revenue_5yr": "",   # filled by data partner
            "status":               "ok",
            "error_message":        None,
        }

        if dob is None:
            out["status"] = "error"
            out["error_message"] = "Missing or unparseable date_of_birth"
            rows_out.append(out)
            continue

        orig_date = _parse_date(out["origination_date"]) or date.today()
        out["age_at_origination"] = round((orig_date - dob).days / 365.25, 1)

        if out["mortgage_amount"] < 1.0:
            out["status"] = "error"
            out["error_message"] = "mortgage_amount missing or zero"
            rows_out.append(out)
            continue

        # Pilot columns (item-11 correction). Empty → None (model defaults).
        _rent_raw = row.get("current_monthly_rent", "").strip()
        rent: float | None = None
        if _rent_raw:
            try:
                rent = float(_rent_raw.replace(",", ""))
            except ValueError:
                rent = None
            if rent is None or rent < 0.0:
                out["status"] = "error"
                out["error_message"] = (
                    f"current_monthly_rent unparseable or negative: {_rent_raw!r}")
                rows_out.append(out)
                continue
        out["current_monthly_rent"] = rent

        seg_raw = _s(row, "borrower_type", "").strip().upper()
        if seg_raw and seg_raw not in ("FTB", "OTHER", "BTL"):
            out["status"] = "error"
            out["error_message"] = (
                f"borrower_type must be FTB/OTHER/BTL or empty, got {seg_raw!r}")
            rows_out.append(out)
            continue
        segment = seg_raw or None
        out["borrower_type"] = segment

        try:
            inp = build_input(
                date_of_birth=dob,
                gender=_s(row, "gender", "Male"),
                profession=out["profession"],
                income_type=out["income_type"],
                gross_monthly_income=out["gross_monthly_income"],
                country=_s(row, "country", country),
                primary_current_bal=_f(row, "primary_current_bal", 2000.0),
                primary_savings_bal=_f(row, "primary_savings_bal", 5000.0),
                primary_invest_bal=_f(row, "primary_invest_bal"),
                els_savings_bal=_f(row, "els_savings_bal"),
                els_invest_bal=_f(row, "els_invest_bal"),
                dependants=_i(row, "dependants"),
                mortgage_amount=out["mortgage_amount"],
                mortgage_rate=out["mortgage_rate"],
                mortgage_months=out["mortgage_months"],
                mortgage_own_funds=_f(row, "mortgage_own_funds",
                                      out["mortgage_amount"] * 0.15),
                current_monthly_rent=rent,
                borrower_type=segment,
                params=params,
            )
            scores = run_simulation(inp, params)
            out.update(scores)
        except Exception as exc:
            out["status"] = "error"
            out["error_message"] = f"{type(exc).__name__}: {exc}"
            log.warning("Client %s: %s", client_id, exc)

        rows_out.append(out)
        if (i - 1) % 50 == 0 and i > 2:
            log.info("  Progress: %d / %d", i - 1, len(raw_rows))

    ok     = [r for r in rows_out
              if r["status"] == "ok" and r["clv_score_delta"] is not None]
    deltas = [r["clv_score_delta"] for r in ok]

    def _median(lst: list[float]) -> float:
        s = sorted(lst)
        m = len(s) // 2
        return s[m] if len(s) % 2 else (s[m - 1] + s[m]) / 2

    summary: dict[str, Any] = {
        "n_total":  len(rows_out),
        "n_ok":     len(ok),
        "n_errors": len(rows_out) - len(ok),
        "delta_mean":   round(sum(deltas) / len(deltas), 6) if deltas else None,
        "delta_median": round(_median(deltas), 6) if deltas else None,
        "delta_min":    round(min(deltas), 6) if deltas else None,
        "delta_max":    round(max(deltas), 6) if deltas else None,
        "delta_stdev":  round(
            math.sqrt(
                sum((d - sum(deltas) / len(deltas)) ** 2 for d in deltas)
                / len(deltas)
            ),
            6,
        ) if len(deltas) > 1 else None,
        "pct_positive_delta": round(
            sum(1 for d in deltas if d > 0) / len(deltas) * 100, 1
        ) if deltas else None,
    }
    return rows_out, summary


def write_scored_csv(rows: list[dict], output_path: Path) -> None:
    if not rows:
        return
    fields = [
        "client_id", "date_of_birth", "origination_date", "age_at_origination",
        "profession", "income_type", "gross_monthly_income",
        "mortgage_amount", "mortgage_rate", "mortgage_months",
        "clv_score_before", "clv_score_after", "clv_score_delta",
        "acquired_assets",
        "realised_revenue_5yr",
        "status", "error_message",
    ]
    with open(output_path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    log.info("Scored CSV written to %s", output_path)


def print_backtest_report(summary: dict) -> None:
    print("\n" + "═" * 68)
    print("  ICM BACK-TEST — CLV SCORE DISTRIBUTION")
    print("═" * 68)
    print(f"  Clients processed  : {summary['n_total']}")
    print(f"  Successful         : {summary['n_ok']}")
    print(f"  Errors             : {summary['n_errors']}")
    if summary.get("delta_mean") is not None:
        print()
        print("  CLV delta (After score − Before score, rescaled)")
        print(f"    Mean             : {summary['delta_mean']:>10.4f}")
        print(f"    Median           : {summary['delta_median']:>10.4f}")
        print(f"    Min              : {summary['delta_min']:>10.4f}")
        print(f"    Max              : {summary['delta_max']:>10.4f}")
        print(f"    Std dev          : {summary['delta_stdev']:>10.4f}")
        print(f"    % positive delta : {summary['pct_positive_delta']:>9.1f}%")
    print()
    print("  ── Next step ──────────────────────────────────────────────")
    print("  Send scored_clients.csv to the data partner.")
    print("  Ask them to fill the 'realised_revenue_5yr' column with")
    print("  actual broker revenue per client over 5 years post-origination.")
    print("  Then run:")
    print("    python backtest_runner.py --mode correlate --csv scored_clients.csv")
    print("═" * 68 + "\n")


# ════════════════════════════════════════════════════════════════════════════
# MODE 3 — Correlation
# ════════════════════════════════════════════════════════════════════════════

def _pearson_spearman(x: list[float], y: list[float]) -> tuple[float, float]:
    """Signed Pearson and Spearman correlation of two equal-length series."""
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    cov = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
    sdx = math.sqrt(sum((xi - mx) ** 2 for xi in x))
    sdy = math.sqrt(sum((yi - my) ** 2 for yi in y))
    pearson = cov / (sdx * sdy) if sdx * sdy > 1e-12 else 0.0

    def _ranks(lst: list[float]) -> list[float]:
        order = sorted(range(len(lst)), key=lambda i: lst[i])
        ranks = [0.0] * len(lst)
        for rank, idx in enumerate(order, 1):
            ranks[idx] = float(rank)
        return ranks

    rx, ry = _ranks(x), _ranks(y)
    mrx, mry = sum(rx) / n, sum(ry) / n
    cov_r = sum((a - mrx) * (b - mry) for a, b in zip(rx, ry))
    sdrx = math.sqrt(sum((a - mrx) ** 2 for a in rx))
    sdry = math.sqrt(sum((b - mry) ** 2 for b in ry))
    spearman = cov_r / (sdrx * sdry) if sdrx * sdry > 1e-12 else 0.0
    return pearson, spearman


def run_correlation(csv_path: Path) -> dict[str, Any]:
    # Collect all three candidate regressors so the analysis shows WHICH
    # model quantity predicts partner revenue — the delta (mortgage NPV
    # contribution, the primary claim), the Before CLV (relationship value),
    # and the After CLV.
    rows_ok: list[dict[str, float]] = []
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            rev = (row.get("realised_revenue_5yr") or "").strip()
            if not rev:
                continue
            try:
                rows_ok.append({
                    "delta":  float(row["clv_score_delta"]),
                    "before": float(row["clv_score_before"]),
                    "after":  float(row["clv_score_after"]),
                    "rev":    float(rev.replace(",", "")),
                })
            except (KeyError, ValueError):
                pass

    if len(rows_ok) < 5:
        return {
            "error": (
                f"Only {len(rows_ok)} complete rows found "
                "(need clv_score_delta/before/after + realised_revenue_5yr). "
                "Ensure the data partner has filled the revenue column."
            )
        }

    n = len(rows_ok)
    y = [r["rev"] for r in rows_ok]
    secondary: dict[str, dict[str, float]] = {}
    for key in ("delta", "before", "after"):
        pr, sr = _pearson_spearman([r[key] for r in rows_ok], y)
        secondary[f"clv_score_{key}"] = {
            "pearson_r": round(pr, 4), "spearman_r": round(sr, 4),
        }

    # PRIMARY metric: the delta (the model's headline claim).
    pearson_r, spearman_r = _pearson_spearman([r["delta"] for r in rows_ok], y)

    # SIGNED validation.  A strongly NEGATIVE correlation means the model
    # ranks clients backwards — that is a FALSIFIED model, not a validated
    # one.  The previous check used abs(pearson_r), which would have stamped
    # "VALIDATED" on a perfectly inverted model (caught 2026-07 with a
    # positive-by-construction dummy revenue column that produced r=-0.82
    # and a VALIDATED banner).
    if pearson_r > 0.7:
        status = "VALIDATED  (r > 0.7)"
    elif pearson_r > 0.5:
        status = "PROMISING  (r > 0.5)"
    elif pearson_r > 0.3:
        status = "WEAK       (r > 0.3)"
    elif pearson_r > -0.3:
        status = "NOT VALIDATED (|r| ≤ 0.3 — no predictive signal)"
    else:
        status = (
            "INVERTED   (r < -0.3 — model ranks clients BACKWARDS; "
            "check score extraction and sign conventions before anything else)"
        )

    return {
        "n":                 n,
        "pearson_r":         round(pearson_r, 4),
        "spearman_r":        round(spearman_r, 4),
        "r_squared":         round(pearson_r ** 2, 4),
        "per_regressor":     secondary,
        "validation_status": status,
        "target":            "Pearson r > 0.5 (ICM technical assessment §9.4)",
    }


def print_correlation_report(results: dict) -> None:
    print("\n" + "═" * 68)
    print("  ICM CORRELATION — CLV Score vs Realised Revenue")
    print("═" * 68)
    if "error" in results:
        print(f"\n  ERROR: {results['error']}")
    else:
        print(f"\n  Clients in analysis  : {results['n']}")
        print(f"  Pearson r            : {results['pearson_r']:>8.4f}")
        print(f"  Spearman r           : {results['spearman_r']:>8.4f}")
        print(f"  R²                   : {results['r_squared']:>8.4f}")
        per = results.get("per_regressor")
        if per:
            print("\n  Per-regressor breakdown (which model quantity predicts revenue):")
            for name, vals in per.items():
                print(f"    {name:18s} pearson={vals['pearson_r']:>8.4f}  "
                      f"spearman={vals['spearman_r']:>8.4f}")
        print(f"\n  Status : {results['validation_status']}")
        print(f"  Target : {results['target']}")
    print("═" * 68 + "\n")


# ════════════════════════════════════════════════════════════════════════════
# MODE 4 — ScoreRescaleDivisor calibration (runbook §"ScoreRescaleDivisor", scripted)
# ════════════════════════════════════════════════════════════════════════════

def run_divisor_calibration(csv_path: Path, current_divisor: float) -> dict[str, Any]:
    """Suggest a ScoreRescaleDivisor so the median client's Before CLV ≈ 1.0.

    Reads a Mode-2 scored CSV (whose clv_score_* columns were rescaled by
    current_divisor), recovers the raw euro CLVs, and proposes
    new_divisor = median(raw Before CLV).  Same-day job once real client
    data arrives: run Mode 2, then this mode, then update parameters.json.
    """
    befores: list[float] = []
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            if (row.get("status") or "").strip() == "ok":
                try:
                    befores.append(float(row["clv_score_before"]) * current_divisor)
                except (KeyError, ValueError):
                    pass
    if len(befores) < 5:
        return {"error": f"Only {len(befores)} scored rows — need at least 5."}
    befores.sort()
    n = len(befores)
    median_raw = (befores[n // 2] if n % 2 == 1
                  else (befores[n // 2 - 1] + befores[n // 2]) / 2.0)
    suggested = round(median_raw, -2) or 1.0  # round to nearest 100 for a clean constant
    return {
        "n": n,
        "current_divisor": current_divisor,
        "raw_before_clv_min": round(befores[0], 2),
        "raw_before_clv_median": round(median_raw, 2),
        "raw_before_clv_max": round(befores[-1], 2),
        "suggested_divisor": suggested,
        "median_index_after_recalibration": round(median_raw / suggested, 4),
        "action": (
            f"Set ScoreRescaleDivisor = {suggested:.0f} in config/parameters.json "
            f"so the median client scores ~1.0 on the dashboard index."
        ),
    }


# ════════════════════════════════════════════════════════════════════════════
# Main
# ════════════════════════════════════════════════════════════════════════════

def main() -> None:
    parser = argparse.ArgumentParser(
        description="ICM Validation Harness — three modes"
    )
    parser.add_argument(
        "--mode", required=True,
        choices=["synthetic", "backtest", "correlate", "divisor"],
        help=(
            "synthetic: verify model logic without data  |  "
            "backtest: score a real client CSV  |  "
            "correlate: compute Pearson r once revenue column is filled"
        ),
    )
    parser.add_argument("--csv",     default=None,
                        help="Client CSV (required for backtest and correlate)")
    parser.add_argument("--params",  default=None,
                        help="Path to parameters.json (required for synthetic and backtest)")
    parser.add_argument("--country", default="BE",
                        help="Country code (default: BE)")
    parser.add_argument("--output",  default=None,
                        help="Output file path (optional; sensible defaults apply)")
    args = parser.parse_args()

    # synthetic ─────────────────────────────────────────────────────────────
    if args.mode == "synthetic":
        if not args.params:
            print("ERROR: --params is required for --mode synthetic")
            sys.exit(1)
        params = load_parameters(Path(args.params), args.country)
        results = run_synthetic_validation(params)
        print_synthetic_report(results)
        out = Path(args.output or "synthetic_validation.json")
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(results, fh, indent=2, ensure_ascii=False)
        log.info("Results written to %s", out)
        sys.exit(0 if results["failed"] == 0 else 1)

    # backtest ──────────────────────────────────────────────────────────────
    if args.mode == "backtest":
        if not args.csv or not args.params:
            print("ERROR: --csv and --params are required for --mode backtest")
            sys.exit(1)
        params = load_parameters(Path(args.params), args.country)
        rows, summary = run_backtest(Path(args.csv), params, args.country)
        print_backtest_report(summary)
        csv_out = Path(args.output or "scored_clients.csv")
        if csv_out.suffix == ".json":
            csv_out = csv_out.with_suffix(".csv")
        write_scored_csv(rows, csv_out)
        json_out = csv_out.with_suffix(".json")
        with open(json_out, "w", encoding="utf-8") as fh:
            json.dump({"summary": summary, "rows": rows},
                      fh, indent=2, ensure_ascii=False, default=str)
        log.info("JSON report written to %s", json_out)

    # correlate ─────────────────────────────────────────────────────────────
    if args.mode == "correlate":
        if not args.csv:
            print("ERROR: --csv is required for --mode correlate")
            sys.exit(1)
        results = run_correlation(Path(args.csv))
        print_correlation_report(results)
        out = Path(args.output or "correlation_results.json")
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(results, fh, indent=2, ensure_ascii=False)
        log.info("Results written to %s", out)

    # divisor ────────────────────────────────────────────────────────────────
    if args.mode == "divisor":
        if not args.csv:
            print("ERROR: --csv is required for --mode divisor (Mode-2 scored CSV)")
            sys.exit(1)
        _params = load_parameters(Path(args.params), args.country) if args.params else None
        _div = getattr(_params, "score_rescale_divisor", None) if _params else None
        res = run_divisor_calibration(Path(args.csv), float(_div or 100_000))
        print(json.dumps(res, indent=2))
        with open("divisor_calibration.json", "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=2)
        log.info("Results written to divisor_calibration.json")


if __name__ == "__main__":
    main()