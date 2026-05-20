#!/usr/bin/env python3
"""
diagnose_crosssell.py
=====================
Prints exactly what the calibration helper sees when called inside the
simulator.  Run this if verify_crosssell_applied.py reports zero shift.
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

    print("=" * 70)
    print("  DIAGNOSTIC 1 — Parameters object inspection")
    print("=" * 70)
    print(f"  type(params)                  : {type(params).__name__}")
    print(f"  hasattr cross_sell_priors_be  : {hasattr(params, 'cross_sell_priors_be')}")
    block = getattr(params, "cross_sell_priors_be", "MISSING")
    print(f"  type of cross_sell_priors_be  : {type(block).__name__}")
    if isinstance(block, dict):
        print(f"  isinstance(block, dict)       : True")
        print(f"  block keys (first 6)          : {list(block.keys())[:6]}")
        print(f"  block['CurrentAccountAttachRate'] = {block.get('CurrentAccountAttachRate')}")
    else:
        print(f"  isinstance(block, dict)       : False  <-- PROBLEM IF NOT DICT")
        print(f"  repr(block)                   : {block!r}")

    # Call the helper directly
    print()
    print("=" * 70)
    print("  DIAGNOSTIC 2 — Direct helper invocation")
    print("=" * 70)
    helper = getattr(sfp_module, "_get_cross_sell_attach_rate", None)
    if helper is None:
        print("  \u2717 sfp_module._get_cross_sell_attach_rate not found.")
        print("    simulator_finances_of_person.py was probably NOT replaced.")
        sys.exit(1)
    print("  Helper found: _get_cross_sell_attach_rate")

    for cc in ("BE", "be", None, ""):
        rate = helper(params, cc, "CurrentAccountAttachRate")
        print(f"  helper(params, {cc!r:8s}, 'CurrentAccountAttachRate') = {rate}")

    # Verify that _initialize_products_dummy now has the input_data parameter
    print()
    print("=" * 70)
    print("  DIAGNOSTIC 3 — Method signature inspection")
    print("=" * 70)
    import inspect
    sfp_class = sfp_module.SimulatorFinancesOfPerson
    sig_dummy = inspect.signature(sfp_class._initialize_products_dummy)
    sig_init = inspect.signature(sfp_class.initialize)
    sig_init_acq = inspect.signature(sfp_class.initialize_acquired)
    print(f"  initialize_acquired{sig_init_acq}")
    print(f"  initialize{sig_init}")
    print(f"  _initialize_products_dummy{sig_dummy}")
    if "input_data" not in sig_dummy.parameters:
        print()
        print("  \u2717 _initialize_products_dummy is missing the input_data parameter.")
        print("    simulator_finances_of_person.py was probably NOT replaced.")
        sys.exit(1)
    else:
        print(f"  \u2713 input_data parameter present (Pass A patch is in place)")

    # Now: actually run initialize() with an input and intercept the helper.
    # Monkey-patch the helper to log each invocation.
    print()
    print("=" * 70)
    print("  DIAGNOSTIC 4 — Instrumented simulator run")
    print("=" * 70)

    input_path = icm_dir / "tests" / "fixtures" / "input1.json"
    with open(input_path, encoding="utf-8") as f:
        input_raw = json.load(f)
    input_obj = Input.from_dict(input_raw)
    if not getattr(input_obj, "country", None):
        input_obj.country = "BE"
    print(f"  input_obj.country = {input_obj.country!r}")

    invocations: list = []
    real_helper = helper

    def spy(params_arg, country_code, rate_key):
        result = real_helper(params_arg, country_code, rate_key)
        invocations.append((country_code, rate_key, result))
        return result

    sfp_module._get_cross_sell_attach_rate = spy
    try:
        input_obj.make_usable()
        finances = sfp_class()
        finances.initialize_acquired(input_obj, params)
    except Exception as exc:
        print(f"  \u26a0  initialize_acquired raised: {type(exc).__name__}: {exc}")
    finally:
        sfp_module._get_cross_sell_attach_rate = real_helper

    print(f"  helper was invoked {len(invocations)} time(s):")
    for cc, rk, result in invocations:
        print(f"    country={cc!r}, key={rk!r}, returned={result}")

    print()
    print("=" * 70)
    if invocations and any(r is not None for _, _, r in invocations):
        print("  CONCLUSION: Helper IS firing and returning real rates.")
        print("  If verify_crosssell_applied.py still shows zero shift, the issue")
        print("  is elsewhere -- possibly that transfer_rate or fee was 0 to start")
        print("  with for the Primary Current Account, so multiplying by 0.8893")
        print("  changes nothing.  Run DIAGNOSTIC 5 below.")
    elif invocations:
        print("  CONCLUSION: Helper IS being called but always returns None.")
        print("  This means the lookup path inside the helper is failing.")
        print("  Most likely: cross_sell_priors_be is not actually a dict on")
        print("  the Parameters object, despite from_dict assigning it.")
    else:
        print("  CONCLUSION: Helper is NEVER called during initialize_acquired.")
        print("  This means simulator_finances_of_person.py was NOT replaced --")
        print("  the old version (without the helper call site) is being imported.")
    print("=" * 70)

    # Diagnostic 5 — inspect Primary Current Account parameter values
    print()
    print("=" * 70)
    print("  DIAGNOSTIC 5 — Primary Current Account parameter values")
    print("=" * 70)
    ca_params = params.search_product_at_primary_using_name("Primary Current Account")
    if ca_params is None:
        print("  \u26a0  Primary Current Account not found in product list -- unexpected.")
    else:
        print(f"  transfer_rate_per_year : {getattr(ca_params, 'transfer_rate_per_year', None)}")
        print(f"  fee_per_year           : {getattr(ca_params, 'fee_per_year', None)}")
        print(f"  rate_per_year          : {getattr(ca_params, 'rate_per_year', None)}")
        tr = getattr(ca_params, 'transfer_rate_per_year', 0) or 0
        fee = getattr(ca_params, 'fee_per_year', 0) or 0
        if abs(tr) < 1e-9 and abs(fee) < 1e-9:
            print()
            print("  \u26a0  Both transfer_rate and fee are 0.  Multiplying by 0.8893 produces 0.")
            print("    The patch IS active but has no observable effect on this product.")
            print("    This is the most likely cause of zero shift.")


if __name__ == "__main__":
    main()