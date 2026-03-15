#!/usr/bin/env python3
"""
regenerate_golden.py
--------------------
Regenerates additionals/output1.json (and output2.json) using the current
simulation engine.  Run this once after any model change that intentionally
alters simulation output (such as the AJ 2025 tax engine correction in
Sprint E) to update the regression test golden files.

Usage — run from the project root (one level above icm/):
    python regenerate_golden.py

Or from inside icm/:
    python ../regenerate_golden.py

The script prints a diff summary so you can confirm the changes are expected
before committing the new golden files.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# ── Path setup ────────────────────────────────────────────────────────────────
_HERE = Path(__file__).resolve().parent

# Support running from project root OR from inside icm/
if (_HERE / "icm").exists():
    _ICM = _HERE / "icm"
elif (_HERE / "model").exists():
    _ICM = _HERE
else:
    print("ERROR: Cannot locate icm/ directory. Run from the project root.")
    sys.exit(1)

sys.path.insert(0, str(_ICM))

_ADDITIONALS = _ICM / "additionals"

# ── Import simulation stack ───────────────────────────────────────────────────
try:
    from model import Input, Parameters, Output, OutputResults
    from simulators.simulator import Simulator
except ImportError as e:
    print(f"ERROR: Cannot import simulation stack: {e}")
    print("Make sure you are running from the correct directory.")
    sys.exit(1)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _load_parameters() -> Parameters:
    path = _ADDITIONALS / "parameters.json"
    with open(path, encoding="utf-8") as fh:
        return Parameters.from_dict(json.load(fh))


def _run(input_path: Path, parameters: Parameters) -> list[dict]:
    """Run the full three-stage simulation and return a ResultsList."""
    with open(input_path, encoding="utf-8") as fh:
        raw = json.load(fh)

    input_obj: Input = Input.from_dict(raw)
    input_obj.make_usable()
    input_preprocessed = input_obj.deep_copy()

    simulator    = Simulator()
    output       = Output()
    results_acq  = OutputResults()
    results_bef  = OutputResults()
    results_aft  = OutputResults()

    input_preprocessed.check_if_own_funds_is_somewhere_and_if_not_add_it()
    input_preprocessed.check_if_future_income_there_and_if_so_move_to_project()
    simulator.get_acquired(input_preprocessed, parameters, results_acq, output)
    input_preprocessed.check_if_acquired_is_somewhere_and_if_not_add_it(
        results_acq.total_balance_of_assets or 0.0, parameters
    )

    input_before = input_preprocessed.deep_copy()
    simulator.get_client_potential_score(
        input_before, parameters, results_acq, results_bef, output, "Before"
    )

    input_after = input_preprocessed.deep_copy()
    input_after.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
    input_after.check_if_future_income_there_and_if_so_move_to_income()
    simulator.get_client_potential_score(
        input_after, parameters, results_acq, results_aft, output, "After"
    )

    rows = []
    for r in output.results_list:
        if r.label:
            rows.append({
                "Label":                                     r.label,
                "TotalBalanceOfAssets":                      r.total_balance_of_assets or 0.0,
                "TotalBalanceOfCurrentAccounts":             r.total_balance_of_current_accounts or 0.0,
                "TotalBalanceOfSavingsAccounts":             r.total_balance_of_savings_accounts or 0.0,
                "TotalBalanceOfInvestments":                 r.total_balance_of_investments or 0.0,
                "TotalBalanceOfGroupInsurancesEmployer":     r.total_balance_of_group_insurances_employer or 0.0,
                "TotalBalanceOfLiabilities":                 r.total_balance_of_liabilities or 0.0,
                "TotalBalanceOfProductsWithNegativeBalance": r.total_balance_of_products_with_negative_balance or 0.0,
                "TotalBalanceOfProductsWithPositiveBalance": r.total_balance_of_products_with_positive_balance or 0.0,
                "Score":                                     r.score or 0.0,
            })
    return rows


def _diff_summary(old_path: Path, new_rows: list[dict]) -> None:
    """Print a human-readable summary of what changed."""
    if not old_path.exists():
        print(f"  (no existing file to compare against)")
        return
    with open(old_path, encoding="utf-8") as fh:
        old_rows = {r["Label"]: r for r in json.load(fh)["ResultsList"]}
    new_rows_by_label = {r["Label"]: r for r in new_rows}

    FIELDS = [
        "TotalBalanceOfAssets", "TotalBalanceOfSavingsAccounts",
        "TotalBalanceOfCurrentAccounts", "TotalBalanceOfInvestments",
        "TotalBalanceOfGroupInsurancesEmployer", "Score",
    ]

    changed = 0
    for label in sorted(new_rows_by_label):
        old = old_rows.get(label)
        new = new_rows_by_label[label]
        if old is None:
            print(f"  NEW label: {label}")
            continue
        for field in FIELDS:
            ov = old.get(field, 0.0)
            nv = new.get(field, 0.0)
            delta = nv - ov
            if abs(delta) >= 0.01:
                print(f"  [{label}] {field}: {ov:.2f} → {nv:.2f}  ({delta:+.2f})")
                changed += 1

    if changed == 0:
        print("  No changes detected.")
    else:
        print(f"\n  {changed} field(s) changed.")


def _write(output_path: Path, rows: list[dict]) -> None:
    payload = {"ResultsList": rows}
    with open(output_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    print("Loading parameters ...")
    parameters = _load_parameters()

    fixtures = [
        ("input1.json", "output1.json"),
        ("input2.json", "output2.json"),
    ]

    for input_name, output_name in fixtures:
        input_path  = _ADDITIONALS / input_name
        output_path = _ADDITIONALS / output_name

        if not input_path.exists():
            print(f"\nSkipping {output_name} — {input_path} not found.")
            continue

        print(f"\nRegenerating {output_name} from {input_name} ...")
        new_rows = _run(input_path, parameters)

        print(f"  {len(new_rows)} result rows produced.")
        print("  Diff vs existing golden file:")
        _diff_summary(output_path, new_rows)

        _write(output_path, new_rows)
        print(f"  Written: {output_path}")

    print("\nDone. Run pytest to confirm all regression tests pass.")


if __name__ == "__main__":
    main()