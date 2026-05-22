#!/usr/bin/env python3
"""
diagnose_crosssell_v2.py
========================
Extended diagnostic.  Tests whether the at_primary patch is firing AND whether
toggling params.cross_sell_priors_be actually changes simulator behaviour.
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
    here = Path(__file__).resolve().parent
    icm_dir = next(
        (p for p in [here, *here.parents] if (p / "app.py").exists()),
        here,
    )
    backend = icm_dir / "backend"
    for p in [str(icm_dir), str(backend)]:
        if p not in sys.path:
            sys.path.insert(0, p)

    try:
        from model.model_io import Input            # type: ignore[import-not-found]
        from model.model_parameters import Parameters  # type: ignore[import-not-found]
        from model.utils import Utils                # type: ignore[import-not-found]
        from simulators import simulator_finances_of_person as sfp_module  # type: ignore[import-not-found]
    except ImportError as exc:
        fail(f"Cannot import ICM stack: {exc}")

    # Build params from disk
    params_path = icm_dir / "config" / "parameters.json"
    bejson_path = icm_dir / "config" / "countries" / "be.json"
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

    input_path = icm_dir / "tests" / "fixtures" / "input1.json"
    with open(input_path, encoding="utf-8") as f:
        input_raw = json.load(f)
    input_obj = Input.from_dict(input_raw)
    if not getattr(input_obj, "country", None):
        input_obj.country = "BE"
    input_obj.make_usable()

    # ────────────────────────────────────────────────────────────────────
    # TEST: instrument the helper to log EVERY invocation, then run all
    # three initialisation methods, and dump the resulting product list
    # for both "calibration on" and "calibration off" scenarios.
    # ────────────────────────────────────────────────────────────────────
    sfp_class = sfp_module.SimulatorFinancesOfPerson

    def run_initialisation_and_capture(label: str, kill_calibration: bool) -> dict:
        invocations: list = []
        real_helper = sfp_module._get_cross_sell_attach_rate

        def spy(params_arg, country_code, rate_key):
            r = real_helper(params_arg, country_code, rate_key)
            invocations.append((country_code, rate_key, r))
            return r

        # Toggle
        saved = params.cross_sell_priors_be
        if kill_calibration:
            params.cross_sell_priors_be = None

        sfp_module._get_cross_sell_attach_rate = spy
        try:
            finances = sfp_class()
            inp = input_obj.deep_copy()
            inp.make_usable()
            inp.check_if_own_funds_is_somewhere_and_if_not_add_it()
            inp.check_if_future_income_there_and_if_so_move_to_project()
            # Acquired path
            finances.initialize_acquired(inp, params)
            # Then forward path
            finances2 = sfp_class()
            finances2.initialize(inp, params, None)
        finally:
            sfp_module._get_cross_sell_attach_rate = real_helper
            params.cross_sell_priors_be = saved

        # Find Primary Current Account in finances2.product_list
        ca = None
        for p in finances2.product_list:
            if getattr(p, "name", "") == "Primary Current Account":
                ca = p
                break
        return {
            "invocations": invocations,
            "ca_product": ca,
        }

    print("=" * 70)
    print("  TEST A — Calibration ACTIVE (params.cross_sell_priors_be present)")
    print("=" * 70)
    result_on = run_initialisation_and_capture("ON", kill_calibration=False)
    print(f"  Helper invocations: {len(result_on['invocations'])}")
    for cc, rk, r in result_on["invocations"]:
        print(f"    country={cc!r}, key={rk!r}, returned={r}")
    ca = result_on["ca_product"]
    if ca:
        print(f"  Primary Current Account on simulator:")
        print(f"    transfer_rate_per_month (asset side) : {getattr(ca, 'transfer_rate_per_month', None)}")
        print(f"    fee_per_month (asset side)           : {getattr(ca, 'fee_per_month', None)}")
        # Try other attribute names
        for attr in ("balance", "asset_balance", "rate_per_month", "asset_rate_per_month"):
            if hasattr(ca, attr):
                print(f"    {attr:34s} : {getattr(ca, attr)}")

    print()
    print("=" * 70)
    print("  TEST B — Calibration DISABLED (params.cross_sell_priors_be = None)")
    print("=" * 70)
    result_off = run_initialisation_and_capture("OFF", kill_calibration=True)
    print(f"  Helper invocations: {len(result_off['invocations'])}")
    for cc, rk, r in result_off["invocations"]:
        print(f"    country={cc!r}, key={rk!r}, returned={r}")
    ca_off = result_off["ca_product"]
    if ca_off:
        print(f"  Primary Current Account on simulator:")
        print(f"    transfer_rate_per_month (asset side) : {getattr(ca_off, 'transfer_rate_per_month', None)}")
        print(f"    fee_per_month (asset side)           : {getattr(ca_off, 'fee_per_month', None)}")

    print()
    print("=" * 70)
    print("  COMPARISON")
    print("=" * 70)
    if ca and ca_off:
        on_tr = getattr(ca, 'transfer_rate_per_month', 0)
        off_tr = getattr(ca_off, 'transfer_rate_per_month', 0)
        on_fee = getattr(ca, 'fee_per_month', 0)
        off_fee = getattr(ca_off, 'fee_per_month', 0)
        print(f"  transfer_rate_per_month  ON={on_tr}  OFF={off_tr}  diff={on_tr - off_tr}")
        print(f"  fee_per_month            ON={on_fee} OFF={off_fee} diff={on_fee - off_fee}")
        if abs(on_tr - off_tr) < 1e-12 and abs(on_fee - off_fee) < 1e-12:
            print()
            print("  \u2717 BUG: transfer and fee are IDENTICAL between ON and OFF.")
            print("    Calibration is not being applied to the product that survives.")
            print()
            print("  Most likely cause: the merge step in _initialize_products_at_primary")
            print("  picks the dummy product (uncalibrated in OFF, calibrated in ON)")
            print("  vs the client-provided product, but the SAME merge result happens")
            print("  both ways.  We need to print the merged product list to know which.")
        else:
            print()
            print("  \u2713 Calibration successfully changes the product values.")
            print(f"    transfer ratio: {on_tr / off_tr if off_tr else 'N/A'}")

    # Also dump the entire product list count for both
    print()
    print(f"  Total products in finances list:  ON={len(result_on.get('invocations', []))} invocations")
    # Let's also show how many Primary Current Account products exist before merge
    print()
    print("=" * 70)
    print("  TEST C — Product list dump (after full init, calibration ON)")
    print("=" * 70)
    saved = params.cross_sell_priors_be
    finances3 = sfp_class()
    inp3 = input_obj.deep_copy()
    inp3.make_usable()
    inp3.check_if_own_funds_is_somewhere_and_if_not_add_it()
    inp3.check_if_future_income_there_and_if_so_move_to_project()
    finances3.initialize(inp3, params, None)
    for i, p in enumerate(finances3.product_list):
        nm = getattr(p, "name", "?")
        tr = getattr(p, "transfer_rate_per_month", None)
        fee = getattr(p, "fee_per_month", None)
        bal = getattr(p, "balance", None)
        cli = getattr(p, "is_client_provided", "?")
        print(f"  [{i}] name={nm!r:35s} bal={bal} transfer_pm={tr} fee_pm={fee} client={cli}")


if __name__ == "__main__":
    main()