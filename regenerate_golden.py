#!/usr/bin/env python3
"""
regenerate_golden.py
--------------------
Regenerates fixtures/output1.json (and output2.json) using the current
simulation engine.  Run this once after any model change that intentionally
alters simulation output to update the regression test golden files.

Usage — run from the icm/ project root:
    python regenerate_golden.py

The script prints a diff summary so you can confirm the changes are expected
before committing the new golden files.

REMINDER (working agreement): goldens are never regenerated without a named
cause. Name the cause in the commit message.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# ── Argv guard (footgun fix, 2026-07-09) ─────────────────────────────────────
# This script historically ignored argv entirely, so `--help` (or any typo'd
# flag) silently regenerated BOTH golden fixtures. It takes no flags by
# design; any argument now prints usage and exits WITHOUT touching fixtures.
if len(sys.argv) > 1:
    print(__doc__)
    print(f"This script takes no arguments (got: {' '.join(sys.argv[1:])}).")
    print("No fixtures were regenerated. Run with no arguments to regenerate.")
    sys.exit(0 if sys.argv[1] in ("-h", "--help") else 2)

# ── Path setup ────────────────────────────────────────────────────────────────
_HERE = Path(__file__).resolve().parent  # icm/ project root

# Walk up until we find the icm/ root (identified by app.py)
_ICM = next(
    (p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists()),
    None,
)
if _ICM is None:
    print("ERROR: Cannot locate icm/ directory (no app.py found in parent chain).")
    print("Run from the project root or from inside icm/.")
    sys.exit(1)

# Fixtures live in icm/tests/fixtures/ alongside the test files that consume them.
_FIXTURES = _ICM / "tests" / "fixtures"
# parameters.json lives at icm/config/parameters.json
_CONFIG   = _ICM / "config"

# Add icm/ and icm/backend/ to sys.path so all internal imports resolve correctly
# regardless of the working directory from which this script is invoked.
sys.path.insert(0, str(_ICM))
sys.path.insert(0, str(_ICM / "backend"))

# ── Import simulation stack ───────────────────────────────────────────────────
try:
    from model.model_io import Input, Output, OutputResults          # type: ignore[import]
    from model.model_parameters import Parameters                    # type: ignore[import]
    from model.utils import Utils                                    # type: ignore[import]
    from simulators.simulator import Simulator                       # type: ignore[import]
except ImportError as e:
    print(f"ERROR: Cannot import simulation stack: {e}")
    print("Make sure you are running from the correct directory and that")
    print("requirements.txt dependencies are installed.")
    sys.exit(1)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _load_parameters() -> Parameters:
    path = _CONFIG / "parameters.json"
    if not path.exists():
        print(f"ERROR: parameters.json not found at {path}")
        sys.exit(1)
    # Use Utils.retrieve_parameters() so the country file (be.json) is merged in,
    # matching the behaviour of the live app and the test suite's setUpClass.
    return Utils().retrieve_parameters(str(path))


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
        print("  (no existing file to compare against)")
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

    # Report labels present in old but missing from new
    for label in sorted(old_rows):
        if label not in new_rows_by_label:
            print(f"  REMOVED label: {label}")
            changed += 1

    if changed == 0:
        print("  No changes detected.")
    else:
        print(f"\n  {changed} field(s)/label(s) changed.")


def _write(output_path: Path, rows: list[dict]) -> None:
    payload = {"ResultsList": rows}
    with open(output_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    # ── Golden-clock pin (added 2026-07-12) ──────────────────────────────
    # Age is month-precise relative to Utils.get_date_of_today(), so goldens
    # encode their generation date.  Pin the clock for this regeneration and
    # record the date in tests/fixtures/golden_reference_date.txt; conftest
    # reads that file and pins the test suite to the same date.  This keeps
    # goldens valid on every calendar day instead of silently breaking when
    # a fixture DOB's day-of-month passes (observed 2026-07-12).
    import os
    from datetime import date as _date

    _pin_path = _FIXTURES / "golden_reference_date.txt"
    _pin = os.environ.get("ICM_TODAY_OVERRIDE") or _date.today().isoformat()
    os.environ["ICM_TODAY_OVERRIDE"] = _pin
    print(f"Simulation clock pinned to {_pin} for this regeneration.")

    print("Loading parameters ...")
    parameters = _load_parameters()

    fixtures = [
        ("input1.json", "output1.json"),
        ("input2.json", "output2.json"),
    ]

    for input_name, output_name in fixtures:
        input_path  = _FIXTURES / input_name
        output_path = _FIXTURES / output_name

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

    # Record the reference date only after every golden wrote successfully,
    # so a crash mid-regeneration never leaves the pin ahead of the goldens.
    _pin_path.write_text(_pin + "\n", encoding="utf-8")
    print(f"\nReference date {_pin} written to {_pin_path.name}.")
    print("Done. Run pytest to confirm all regression tests pass.")


if __name__ == "__main__":
    main()