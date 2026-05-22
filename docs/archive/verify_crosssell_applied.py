#!/usr/bin/env python3
"""
verify_crosssell_applied.py
===========================
Pass A verification for the Hypotheekwinkel cross-sell integration (Option i).

PURPOSE
-------
Runs input1.json through ICM twice using the exact same simulation pipeline as
backtest_runner.run_simulation:
  Run 1: Parameters.cross_sell_priors_be = None   (calibration disabled in code,
                                                   simulator falls back to
                                                   current behaviour)
  Run 2: Parameters.cross_sell_priors_be = <block> (Hypotheekwinkel calibration
                                                    active — production setting)

This is the same pipeline pytest exercises, so what we see here is a true preview
of how the test suite will react after the patch lands.

WHAT YOU SHOULD SEE
-------------------
A small downward shift in the Acquired and Before scores when the calibration is
active.  The After score may shift slightly in either direction depending on
mortgage interactions, but in all cases total absolute shift > 0 means
calibration is firing correctly.

If the delta is exactly zero across all three labels: the patch isn't being
read — most likely because Parameters.cross_sell_priors_be didn't load from
be.json (check that model_parameters.py was replaced).

USAGE
-----
  cd icm
  python verify_crosssell_applied.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import NoReturn


def fail(msg: str) -> NoReturn:
    print(f"\u2717 {msg}")
    sys.exit(1)


def main() -> None:
    # Locate icm/ the same way backtest_runner.py does
    here = Path(__file__).resolve().parent
    icm_dir = next(
        (p for p in [here, *here.parents] if (p / "app.py").exists()),
        here,
    )
    backend = icm_dir / "backend"
    for p in [str(icm_dir), str(backend)]:
        if p not in sys.path:
            sys.path.insert(0, p)

    params_path = icm_dir / "config" / "parameters.json"
    bejson_path = icm_dir / "config" / "countries" / "be.json"
    input_path = icm_dir / "tests" / "fixtures" / "input1.json"

    for p, label in [(params_path, "parameters.json"),
                     (bejson_path, "be.json"),
                     (input_path, "input1.json")]:
        if not p.exists():
            fail(f"Cannot find {label} at {p}")

    # Imports — the sys.path bootstrap above makes these resolvable at runtime
    # but Pylance can't statically follow it, so we suppress the warnings.
    try:
        from model.model_io import Input, Output, OutputResults  # type: ignore[import-not-found]
        from model.model_parameters import Parameters             # type: ignore[import-not-found]
        from model.utils import Utils                             # type: ignore[import-not-found]
        from simulators.simulator import Simulator                # type: ignore[import-not-found]
    except ImportError as exc:
        fail(f"Cannot import ICM stack: {exc}.  Run from icm/ or repo root.")

    # ── Build params from on-disk config ───────────────────────────────────
    with open(params_path, encoding="utf-8") as f:
        default_raw = json.load(f)
    with open(bejson_path, encoding="utf-8") as f:
        country_raw = json.load(f)
    country_filtered = {
        k: v for k, v in country_raw.items()
        if not k.startswith("_") and k != "README"
    }
    merged = {**default_raw, **country_filtered}
    Utils.load_from_parameters(default_raw)
    params = Parameters.from_dict(merged)

    # ── Verify Parameters carries CrossSellPriorsBE ────────────────────────
    csb = getattr(params, "cross_sell_priors_be", None)
    if not isinstance(csb, dict):
        fail(
            "Parameters.cross_sell_priors_be is not loaded — Pass 1 incomplete.  "
            "Confirm model_parameters.py was replaced and be.json contains the "
            "CrossSellPriorsBE block."
        )
    ca_rate = csb.get("CurrentAccountAttachRate")
    if ca_rate is None:
        fail("CurrentAccountAttachRate missing from cross_sell_priors_be block.")
    print(f"\u2713 Parameters loaded CrossSellPriorsBE")
    print(f"\u2713 Current Account attach rate: {ca_rate*100:.2f}%")

    # ── Load the input fixture ─────────────────────────────────────────────
    with open(input_path, encoding="utf-8") as f:
        input_raw = json.load(f)
    input_obj = Input.from_dict(input_raw)

    # Default country to BE (matches the convention documented in be.json:
    # "any request with country=BE (the default)")
    if not getattr(input_obj, "country", None):
        input_obj.country = "BE"

    # ── Helper: full simulation, returns the three named OutputResults ─────
    def run_three_stage(p: Parameters) -> dict:
        divisor = max(
            float(getattr(p, "score_rescale_divisor", None) or Utils.SCORE_RESCALE_DIVISOR),
            1.0,
        )
        inp = input_obj.deep_copy()
        inp.make_usable()
        inp.check_if_own_funds_is_somewhere_and_if_not_add_it()
        inp.check_if_future_income_there_and_if_so_move_to_project()

        sim = Simulator()
        res_acq    = OutputResults()
        res_before = OutputResults()
        res_after  = OutputResults()
        sim.get_acquired(inp, p, res_acq, Output())
        inp.check_if_acquired_is_somewhere_and_if_not_add_it(
            res_acq.total_balance_of_assets or 0.0, p
        )
        inp_b = inp.deep_copy()
        sim.get_client_potential_score(inp_b, p, res_acq, res_before, Output(), "Before")
        inp_a = inp.deep_copy()
        inp_a.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
        inp_a.check_if_future_income_there_and_if_so_move_to_income()
        sim.get_client_potential_score(inp_a, p, res_acq, res_after, Output(), "After")

        return {
            "Acquired": float(res_acq.calculate_score_rescaled(divisor) or 0.0),
            "Before":   float(res_before.calculate_score_rescaled(divisor) or 0.0),
            "After":    float(res_after.calculate_score_rescaled(divisor)  or 0.0),
        }

    # ── Run twice: once with calibration disabled, once with it active ─────
    print()
    print("Running input1.json with calibration DISABLED (baseline)...")
    saved = params.cross_sell_priors_be
    params.cross_sell_priors_be = None   # disables the in-simulator lookup
    baseline = run_three_stage(params)
    params.cross_sell_priors_be = saved  # restore

    print("Running input1.json with calibration ACTIVE (Hypotheekwinkel)...")
    calibrated = run_three_stage(params)

    # ── Report ─────────────────────────────────────────────────────────────
    print()
    print("=" * 68)
    print("  HYPOTHEEKWINKEL CALIBRATION IMPACT — input1.json")
    print("=" * 68)
    print(f"  {'Label':<10} {'Baseline':>14} {'Calibrated':>14} {'Delta':>12} {'%':>8}")
    print(f"  {'-'*10} {'-'*14} {'-'*14} {'-'*12} {'-'*8}")
    for label in ("Acquired", "Before", "After"):
        b = baseline[label]
        c = calibrated[label]
        d = c - b
        pct = (d / b * 100) if abs(b) > 1e-9 else float("nan")
        print(f"  {label:<10} {b:>14,.2f} {c:>14,.2f} {d:>12,.2f} {pct:>7.2f}%")
    print("=" * 68)

    clv_baseline   = baseline["After"]   - baseline["Before"]
    clv_calibrated = calibrated["After"] - calibrated["Before"]
    clv_shift      = clv_calibrated - clv_baseline
    print()
    print(f"  CLV delta (After − Before):")
    print(f"    Baseline   : {clv_baseline:>14,.4f}")
    print(f"    Calibrated : {clv_calibrated:>14,.4f}")
    print(f"    Shift      : {clv_shift:>14,.4f}")

    total_shift = sum(abs(calibrated[k] - baseline[k]) for k in ("Acquired", "Before", "After"))
    print()
    if total_shift < 1e-9:
        print("\u26a0  No detectable shift.  Calibration is NOT active.  Diagnose:")
        print("   - simulator_finances_of_person.py was not replaced, OR")
        print("   - the simulator's country lookup didn't resolve to 'BE'")
        sys.exit(1)

    print(f"\u2713 Calibration is active (total absolute shift across 3 scores: {total_shift:,.4f})")
    print()
    print("INTERPRETATION:")
    print(f"  The Primary Current Account's revenue contribution is now scaled by")
    print(f"  {ca_rate*100:.2f}% — the empirical attach rate from 3,930 closed Belgian")
    print(f"  mortgage deals.  Previously it was implicitly weighted at 100%.")
    print()
    print("NEXT STEP:")
    print("  Run `pytest -q`.  Golden-fixture tests that depend on input1/input2")
    print("  output values WILL FAIL because behaviour intentionally changed.")
    print("  Once you confirm the failures are limited to score-comparison tests,")
    print("  regenerate the goldens with `python regenerate_golden.py`.")


if __name__ == "__main__":
    main()