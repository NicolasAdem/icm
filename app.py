"""
app.py — ICM Flask API server

Wraps the simulation engine as a REST API and serves the single-page frontend.
The frontend (icm_frontend.html) POSTs user data here and receives
simulation results as JSON.

Run:
    python app.py

Then open http://localhost:5000 in your browser,
OR open icm_frontend.html directly (file://) — CORS headers are set.
"""

import json
import sys
import traceback
from datetime import date
from pathlib import Path
from typing import Optional

from flask import Flask, request, jsonify, Response, send_from_directory

# ── Make sure local modules are importable regardless of working directory ──
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from model import Input, Parameters, Output, OutputResults
from model.model_simple import (
    InputPersonalia, InputIncome, InputProduct, InputProject, InputExpectedResults
)
from simulator import Simulator


# ══════════════════════════════════════════════════════════════════════════════
# Load parameters once at startup — fail loudly so the user knows immediately.
# ══════════════════════════════════════════════════════════════════════════════

def _find_and_load_parameters() -> Parameters:
    """
    Search several candidate paths for parameters.json and return a
    fully parsed Parameters object.  Raises FileNotFoundError if none found.
    """
    candidates = [
        ROOT / "additionals" / "parameters.json",
        ROOT / "parameters.json",
    ]
    for path in candidates:
        if path.exists():
            with open(path, "r", encoding="utf-8") as fh:
                obj = Parameters.from_dict(json.load(fh))
            print(f"[ICM] Parameters loaded from {path}")
            return obj
    raise FileNotFoundError(
        f"parameters.json not found. Tried: {[str(c) for c in candidates]}"
    )


try:
    PARAMETERS: Parameters = _find_and_load_parameters()
    _PARAMS_OK = True
except FileNotFoundError as _e:
    print(f"[ICM] FATAL: {_e}")
    # Keep PARAMETERS typed as Parameters for the type-checker; set a flag instead.
    # The /simulate route checks _PARAMS_OK and returns 500 before touching PARAMETERS.
    PARAMETERS = None  # type: ignore[assignment]
    _PARAMS_OK = False


# ══════════════════════════════════════════════════════════════════════════════
# Flask app
# ══════════════════════════════════════════════════════════════════════════════

app = Flask(__name__)


def _add_cors(response: Response) -> Response:
    """Allow the HTML file to call us from file:// or any origin."""
    response.headers["Access-Control-Allow-Origin"]  = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@app.after_request
def after_request(response: Response) -> Response:
    return _add_cors(response)


@app.route("/simulate", methods=["OPTIONS"])
@app.route("/parameters", methods=["OPTIONS"])
def preflight() -> Response:
    return jsonify({}), 200  # type: ignore[return-value]


# ══════════════════════════════════════════════════════════════════════════════
# /parameters  — expose profession & income lists to the frontend
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/parameters", methods=["GET"])
def get_parameters():
    if not _PARAMS_OK:
        return jsonify({"error": "parameters.json not loaded"}), 500

    professions = [
        {"name": p.name, "code": p.code, "incomeAtStart": p.income_at_start}
        for p in PARAMETERS.profession_list
        if p.name and p.income_at_start is not None
    ]
    income_types = [
        {"name": i.name, "weight": i.weight, "typeOfEuro": i.type_of_euro}
        for i in PARAMETERS.income_list
        if i.name
    ]
    products_at_ing = [
        {"name": p.name, "rate": p.rate_per_year, "growth": p.growth_per_year,
         "type": p.type, "group": p.group}
        for p in PARAMETERS.product_at_ing_list
        if p.name
    ]
    products_elsewhere = [
        {"name": p.name, "rate": p.rate_per_year, "growth": p.growth_per_year,
         "type": p.type, "group": p.group}
        for p in PARAMETERS.product_elsewhere_list
        if p.name
    ]
    return jsonify({
        "professions":        professions,
        "incomeTypes":        income_types,
        "productsAtING":      products_at_ing,
        "productsElsewhere":  products_elsewhere,
        "ageOfRetirement":    PARAMETERS.age_of_retirement,
        "ageOfStart":         PARAMETERS.age_of_start,
        "discountRatePerYear": PARAMETERS.discount_rate_per_year,
    })


# ══════════════════════════════════════════════════════════════════════════════
# Input builder
# ══════════════════════════════════════════════════════════════════════════════

def _build_input(data: dict) -> Input:
    """
    Convert the JSON body sent by the frontend into an Input object.

    Expected keys (all optional with sensible defaults):
        birthYear, gender, dependants,
        incomeType, profession, incomeAmount, fractionOfTime,
        ingCurrentBal, ingSavingsBal, ingInvestmentBal,
        ingCreditBal, ingCreditRate, ingCreditMonths,
        elsSavingsBal, elsCreditBal, elsCreditRate, elsCreditMonths,
        hasProject, projectCredit, projectOwnFunds,
        projectRate, projectMonths, projectRentFuture
    """
    input_obj = Input()

    # ── Personalia ────────────────────────────────────────────────────────
    personalia = InputPersonalia()
    gender_raw = data.get("gender", "Male")
    personalia.gender = gender_raw if gender_raw in ("Male", "Female") else "?"
    birth_year = int(data.get("birthYear", 1985))
    personalia.dat_of_birth = date(birth_year, 1, 1)
    personalia.number_of_dependants = int(data.get("dependants", 0))
    input_obj.personalia = personalia

    # ── Income ────────────────────────────────────────────────────────────
    income_type   = data.get("incomeType", "EmployeeSalary")
    income_amount = data.get("incomeAmount")
    fraction      = float(data.get("fractionOfTime", 1.0))
    profession    = data.get("profession", "EMPLOYEE PRIVATE SECTOR")

    # If the caller sent no explicit amount, fall back to the profession default.
    if income_amount is None and _PARAMS_OK:
        prof_params = PARAMETERS.search_profession_using_name(profession)
        income_amount = prof_params.income_at_start if prof_params else 2500.0

    if income_amount is not None and float(income_amount) > 0:
        inc = InputIncome()
        inc.type             = income_type
        inc.profession       = profession
        inc.fraction_of_time = fraction
        inc.amount           = float(income_amount)
        input_obj.income_list.append(inc)

    # ── Helper: add a product only when balance is meaningful ────────────
    def _add_product(
        product_list: list,
        name: str,
        balance: float,
        extra: Optional[dict] = None,
    ) -> None:
        if abs(balance) < 0.01:
            return
        p = InputProduct()
        p.name = name
        p.balance = balance
        p.number_of_holders = 1
        if extra:
            for k, v in extra.items():
                setattr(p, k, v)
        product_list.append(p)

    # ── ING assets ───────────────────────────────────────────────────────
    _add_product(input_obj.product_at_ing_list, "ING Current Account",
                 float(data.get("ingCurrentBal", 0)),
                 {"asset_rate_per_year": 0.005})
    _add_product(input_obj.product_at_ing_list, "ING Savings Account",
                 float(data.get("ingSavingsBal", 0)),
                 {"asset_rate_per_year": 0.010})
    _add_product(input_obj.product_at_ing_list, "ING Investment",
                 float(data.get("ingInvestmentBal", 0)),
                 {"asset_rate_per_year": 0.020})

    # ── ING liability (credit) ────────────────────────────────────────────
    crd_bal = float(data.get("ingCreditBal", 0))
    if crd_bal > 0:
        _add_product(input_obj.product_at_ing_list, "ING Credit", -abs(crd_bal), {
            "liability_type":                         "Constant",
            "liability_rate_per_year":                float(data.get("ingCreditRate", 0.03)),
            "liability_remaining_maturity_in_months": int(data.get("ingCreditMonths", 87)),
        })

    # ── Products elsewhere ────────────────────────────────────────────────
    _add_product(input_obj.product_elsewhere_list, "Savings Account",
                 float(data.get("elsSavingsBal", 0)))

    els_crd = float(data.get("elsCreditBal", 0))
    if els_crd > 0:
        _add_product(input_obj.product_elsewhere_list, "Credit Card", -abs(els_crd), {
            "liability_type":                         "Perpetual",
            "liability_rate_per_year":                float(data.get("elsCreditRate", 0.05)),
            "liability_remaining_maturity_in_months": int(data.get("elsCreditMonths", 99999)),
        })

    # ── Project ───────────────────────────────────────────────────────────
    project = InputProject()
    if data.get("hasProject"):
        project.amount_own_funds        = float(data.get("projectOwnFunds", 30_000))
        project.amount_credit           = float(data.get("projectCredit",  200_000))
        project.number_of_credit_takers = 1
        project.type_of_payment         = "Constant"
        project.rate_per_year           = float(data.get("projectRate", 0.025))
        project.maturity_in_months      = int(data.get("projectMonths", 240))
        rent = float(data.get("projectRentFuture", 0))
        if rent > 0:
            rent_income = InputIncome()
            rent_income.type             = "RentFuture"
            rent_income.amount           = rent
            rent_income.fraction_of_time = 0.0
            project.income_list          = [rent_income]
    else:
        project.amount_own_funds        = 0.0
        project.amount_credit           = 0.0
        project.number_of_credit_takers = 1
        project.type_of_payment         = "Constant"
        project.rate_per_year           = 0.025
        project.maturity_in_months      = 240
        project.income_list             = []
    input_obj.project = project

    # ── Expected results ──────────────────────────────────────────────────
    exp = InputExpectedResults()
    exp.at_age             = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    exp.at_event           = ["Retirement", "Death"]
    exp.at_months_from_now = [0, 120, 240, 360]
    input_obj.expected_results = exp

    return input_obj


# ══════════════════════════════════════════════════════════════════════════════
# Simulation runner
# ══════════════════════════════════════════════════════════════════════════════

# ── Score rescaling constant ──────────────────────────────────────────────────
# The raw simulation score is an accumulated discounted-profit figure expressed
# in euros, accumulated across ~40 years of monthly steps at a ~10 % discount
# rate.  For a typical Belgian mortgage client this sum lands in the tens of
# thousands of euros.  Dividing by SCORE_RESCALE_DIVISOR converts it to a
# dimensionless index in the range [0, ~10] that is easier to display and
# compare across products and clients.
#
# This constant must stay consistent with three locations:
#   1. OutputResults.calculate_score_rescaled() in the model layer (divides here)
#   2. The frontend getVal() in icm_frontend.html (multiplies by 100_000 to undo
#      the scaling before charting raw euro values in the score view)
#   3. Simulator.get_return_on_equity() which uses the raw score directly and
#      must NOT apply this divisor.
#
# If the monetary units of the simulation ever change, update all three locations.
SCORE_RESCALE_DIVISOR: float = 100_000.0


def _run_simulation(input_obj: Input) -> dict:
    """Run the three-step ICM simulation and return a rich result dict."""
    # PARAMETERS is guaranteed non-None here (checked by the /simulate route).
    assert _PARAMS_OK and PARAMETERS is not None

    input_obj.make_usable()
    input_preprocessed = input_obj.deep_copy()

    simulator             = Simulator()
    output                = Output()
    output_results_acq    = OutputResults()
    output_results_before = OutputResults()
    output_results_after  = OutputResults()

    # Step 1: acquired (back-cast to today)
    input_preprocessed.check_if_own_funds_is_somewhere_and_if_not_add_it()
    input_preprocessed.check_if_future_income_there_and_if_so_move_to_project()
    simulator.get_acquired(input_preprocessed, PARAMETERS, output_results_acq, output)
    input_preprocessed.check_if_acquired_is_somewhere_and_if_not_add_it(
        output_results_acq.total_balance_of_assets or 0.0,
        PARAMETERS,          # ← always Parameters here (not None)
    )

    # Step 2: before (current situation, forward from today)
    input_before = input_preprocessed.deep_copy()
    simulator.get_client_potential_score(
        input_before, PARAMETERS, output_results_acq,
        output_results_before, output, "Before",
    )

    # Step 3: after (post-project situation)
    input_after = input_preprocessed.deep_copy()
    input_after.remove_own_funds_and_add_liability("FirstAtINGThenElseWhere")
    input_after.check_if_future_income_there_and_if_so_move_to_income()
    simulator.get_client_potential_score(
        input_after, PARAMETERS, output_results_acq,
        output_results_after, output, "After",
    )

    # ── Build timeline from all intermediate snapshots ────────────────────
    timeline = []
    for r in output.results_list:
        if r.label and r.total_balance_of_assets is not None:
            timeline.append({
                "label":      r.label,
                "assets":     r.total_balance_of_assets,
                "liabilities": r.total_balance_of_liabilities or 0.0,
                "current":    r.total_balance_of_current_accounts or 0.0,
                "savings":    r.total_balance_of_savings_accounts or 0.0,
                "investments":r.total_balance_of_investments or 0.0,
                "groupIns":   r.total_balance_of_group_insurances_employer or 0.0,
                "score":      (r.score or 0.0) / SCORE_RESCALE_DIVISOR,
            })

    def _fmt(r: OutputResults) -> Optional[dict]:
        if r is None:
            return None
        return {
            "score":       round(r.calculate_score_rescaled() or 0.0, 4),
            "assets":      r.total_balance_of_assets,
            "liabilities": r.total_balance_of_liabilities,
            "current":     r.total_balance_of_current_accounts,
            "savings":     r.total_balance_of_savings_accounts,
            "investments": r.total_balance_of_investments,
            "groupIns":    r.total_balance_of_group_insurances_employer,
        }

    return {
        "acquired": _fmt(output_results_acq),
        "before":   _fmt(output_results_before),
        "after":    _fmt(output_results_after),
        "timeline": timeline,
    }


# ══════════════════════════════════════════════════════════════════════════════
# Routes
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/", methods=["GET"])
def index():
    """Serve icm_frontend.html so that http://localhost:5000 opens the UI."""
    html_path = ROOT / "icm_frontend.html"
    if html_path.exists():
        return send_from_directory(str(ROOT), "icm_frontend.html")
    return (
        "<h2 style='font-family:monospace;padding:40px'>"
        "ICM server is running &#10003;<br><br>"
        "<span style='font-size:14px;color:#888'>"
        "Place <code>icm_frontend.html</code> next to <code>app.py</code> and refresh.<br><br>"
        "Quick checks: "
        "<a href='/health'>/health</a> &nbsp; "
        "<a href='/parameters'>/parameters</a>"
        "</span></h2>"
    )


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "parameters_loaded": _PARAMS_OK})


@app.route("/simulate", methods=["POST"])
def simulate():
    if not _PARAMS_OK:
        return jsonify({"error": "parameters.json not loaded — check server startup logs"}), 500

    data = request.get_json(force=True, silent=True) or {}
    try:
        input_obj = _build_input(data)
        result    = _run_simulation(input_obj)
        return jsonify(result)
    except Exception as exc:
        tb = traceback.format_exc()
        print(f"[ICM] Simulation error:\n{tb}")
        return jsonify({"error": str(exc), "trace": tb}), 500


if __name__ == "__main__":
    print("[ICM] Starting server on http://localhost:5000")
    print("[ICM] Open icm_frontend.html in your browser (or navigate to http://localhost:5000)")
    app.run(host="0.0.0.0", port=5000, debug=True)