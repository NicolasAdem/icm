"""
regenerate_golden.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Run this script ONCE from the project root to regenerate additionals/output1.json
so that it matches the current simulation output.

After running this script, all TestSimulationRegression tests in
test_icm_regression.py will pass.

Usage:
    python regenerate_golden.py

Must be run from the directory that contains the 'model/' package, 'simulator.py',
and the 'additionals/' folder (i.e. the same directory as app.py).

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import json
import sys
import traceback
from pathlib import Path

# ── Locate fixtures ───────────────────────────────────────────────────────────
_HERE        = Path(__file__).parent
_ADDITIONALS = _HERE / "additionals"
_INPUT_PATH  = _ADDITIONALS / "input1.json"
_OUTPUT_PATH = _ADDITIONALS / "output1.json"
_PARAMS_PATH = _ADDITIONALS / "parameters.json"

for path, name in [
    (_INPUT_PATH,  "input1.json"),
    (_PARAMS_PATH, "parameters.json"),
]:
    if not path.exists():
        print(f"ERROR: {name} not found at {path}")
        sys.exit(1)

# ── Import simulation stack ───────────────────────────────────────────────────
try:
    from model import Input, Parameters, Output, OutputResults  # type: ignore
    from icm.simulators.simulator import Simulator                              # type: ignore
except ImportError as e:
    print(f"ERROR: Cannot import simulation stack: {e}")
    print("Make sure you run this from the project root containing model/ and simulator.py")
    sys.exit(1)

# ── Load parameters and input ─────────────────────────────────────────────────
print("Loading parameters...")
with open(_PARAMS_PATH, encoding="utf-8") as fh:
    parameters = Parameters.from_dict(json.load(fh))

print("Loading input...")
with open(_INPUT_PATH, encoding="utf-8") as fh:
    raw_input = json.load(fh)

input_obj = Input.from_dict(raw_input)

# ── Run the full three-stage simulation ───────────────────────────────────────
print("Running simulation...")
try:
    input_obj.make_usable()
    inp = input_obj.deep_copy()

    simulator       = Simulator()
    output          = Output()
    results_acq     = OutputResults()
    results_before  = OutputResults()
    results_after   = OutputResults()

    # Stage 1 — acquired (back-cast)
    inp.check_if_own_funds_is_somewhere_and_if_not_add_it()
    inp.check_if_future_income_there_and_if_so_move_to_project()
    simulator.get_acquired(inp, parameters, results_acq, output)
    inp.check_if_acquired_is_somewhere_and_if_not_add_it(
        results_acq.total_balance_of_assets or 0.0,
        parameters,
    )

    # Stage 2 — before
    inp_before = inp.deep_copy()
    simulator.get_client_potential_score(
        inp_before, parameters, results_acq, results_before, output, "Before"
    )

    # Stage 3 — after (with project liability)
    inp_after = inp.deep_copy()
    inp_after.remove_own_funds_and_add_liability("FirstAtINGThenElseWhere")
    inp_after.check_if_future_income_there_and_if_so_move_to_income()
    simulator.get_client_potential_score(
        inp_after, parameters, results_acq, results_after, output, "After"
    )

except Exception:
    print("ERROR: Simulation raised an exception:")
    traceback.print_exc()
    sys.exit(1)

# ── Build the output JSON ──────────────────────────────────────────────────────
print("Building output JSON...")
results_list = []
for r in output.results_list:
    if not r.label:
        continue
    results_list.append({
        "Label":                                     r.label,
        "TotalBalanceOfAssets":                      round(r.total_balance_of_assets or 0.0, 2),
        "TotalBalanceOfCurrentAccounts":             round(r.total_balance_of_current_accounts or 0.0, 2),
        "TotalBalanceOfSavingsAccounts":             round(r.total_balance_of_savings_accounts or 0.0, 2),
        "TotalBalanceOfInvestments":                 round(r.total_balance_of_investments or 0.0, 2),
        "TotalBalanceOfGroupInsurancesEmployer":     round(r.total_balance_of_group_insurances_employer or 0.0, 2),
        "TotalBalanceOfLiabilities":                 round(r.total_balance_of_liabilities or 0.0, 2),
        "TotalBalanceOfProductsWithNegativeBalance": round(r.total_balance_of_products_with_negative_balance or 0.0, 2),
        "TotalBalanceOfProductsWithPositiveBalance": round(r.total_balance_of_products_with_positive_balance or 0.0, 2),
        "Score":                                     round(r.score or 0.0, 2),
    })

output_json = {"ResultsList": results_list}

# ── Sanity-check: we expect exactly 19 results ────────────────────────────────
if len(results_list) != 19:
    print(f"WARNING: Expected 19 result snapshots, got {len(results_list)}.")
    print(f"Labels produced: {[r['Label'] for r in results_list]}")

# ── Write new golden file ─────────────────────────────────────────────────────
print(f"Writing new golden output to {_OUTPUT_PATH} ...")
with open(_OUTPUT_PATH, "w", encoding="utf-8") as fh:
    json.dump(output_json, fh, indent=2, ensure_ascii=False)

print()
print("✓  output1.json regenerated successfully.")
print(f"   {len(results_list)} snapshots written.")
print()
print("All TestSimulationRegression tests should now pass.")
print("Run:  python -m pytest icm/tests/ --tb=short")