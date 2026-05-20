#!/usr/bin/env python3
"""
verify_crosssell_load.py
========================
Pass 1 verification for the Hypotheekwinkel cross-sell integration.

PURPOSE
-------
Confirms that the CrossSellPriorsBE block added to config/countries/be.json
loads correctly into the merged Parameters object, and prints the values that
were loaded.  At this stage (Pass 1) the data lives in the config but is NOT
yet consumed by the simulator -- this script exists purely to make sure the
config patch landed cleanly and nothing else broke.

WHAT IT CHECKS
--------------
  1. parameters.json + countries/be.json still load successfully
  2. The new CrossSellPriorsBE block is reachable from the merged dict
  3. All expected fields are present with sensible numeric values
  4. No existing be.json field was lost or corrupted by the patch

WHAT IT DOES NOT CHECK
----------------------
  - It does NOT run the simulator (Pass 2 will).
  - It does NOT verify that any product attach behaviour changed.
  - It does NOT replace `pytest -q`.  Run both.

USAGE
-----
  cd icm
  python verify_crosssell_load.py

  # OR from the repo root:
  python icm/verify_crosssell_load.py

EXPECTED OUTPUT (all lines)
---------------------------
  ✓ Loaded parameters.json
  ✓ Loaded config/countries/be.json
  ✓ Merged config has CrossSellPriorsBE
  ✓ All expected fields present
  ✓ All attach rates between 0 and 1
  ✓ Borrower-type breakdown present
  ✓ Existing be.json fields intact (sample check)

  CROSS-SELL PRIORS LOADED:
    Current account ............ 88.93%
    Salary domiciliation ....... 88.47%
    Mortgage life insurance .... 87.07%
    Home insurance ............. 90.33%
    Full bundle (all 4) ........ 79.77%

  By borrower type (mortgage life insurance):
    First Time Buyer ........... 93.48%
    Other primary residence .... 87.18%
    Buy-to-Let ................. 73.68%

  STATUS: Pass 1 OK -- ready for Pass 2 (simulator integration)
"""
import json
import sys
from pathlib import Path


def fail(msg: str) -> None:
    print(f"✗ {msg}")
    sys.exit(1)


def main() -> None:
    # Locate the icm directory the same way backtest_runner.py does
    here = Path(__file__).resolve().parent
    icm_dir = next(
        (p for p in [here, *here.parents] if (p / "app.py").exists()),
        here,
    )

    params_path = icm_dir / "config" / "parameters.json"
    bejson_path = icm_dir / "config" / "countries" / "be.json"

    if not params_path.exists():
        fail(f"Cannot find parameters.json at {params_path}")
    if not bejson_path.exists():
        fail(f"Cannot find be.json at {bejson_path}")

    # 1. Load both files
    try:
        with open(params_path, encoding="utf-8") as f:
            default_raw = json.load(f)
        print("✓ Loaded parameters.json")
    except json.JSONDecodeError as e:
        fail(f"parameters.json failed to parse: {e}")

    try:
        with open(bejson_path, encoding="utf-8") as f:
            country_raw = json.load(f)
        print("✓ Loaded config/countries/be.json")
    except json.JSONDecodeError as e:
        fail(f"be.json failed to parse: {e}")

    # 2. Merge same way load_parameters does
    country_filtered = {
        k: v for k, v in country_raw.items()
        if not k.startswith("_") and k != "README"
    }
    merged = {**default_raw, **country_filtered}

    if "CrossSellPriorsBE" not in merged:
        fail("CrossSellPriorsBE not found in merged config")
    print("✓ Merged config has CrossSellPriorsBE")

    block = merged["CrossSellPriorsBE"]

    # 3. Check fields
    expected_fields = [
        "CurrentAccountAttachRate",
        "SalaryDomiciliationAttachRate",
        "MortgageLifeInsuranceAttachRate",
        "HomeInsuranceAttachRate",
        "MortgageLifeInsuranceAttachRateByBorrowerType",
        "FullBundleAttachRate",
    ]
    missing = [f for f in expected_fields if f not in block]
    if missing:
        fail(f"Missing fields in CrossSellPriorsBE: {missing}")
    print("✓ All expected fields present")

    # 4. Sanity: all rates in [0, 1]
    rate_fields = [
        "CurrentAccountAttachRate", "SalaryDomiciliationAttachRate",
        "MortgageLifeInsuranceAttachRate", "HomeInsuranceAttachRate",
        "FullBundleAttachRate",
    ]
    for f in rate_fields:
        v = block[f]
        if not isinstance(v, (int, float)) or v < 0 or v > 1:
            fail(f"{f} = {v!r} is not a valid probability in [0, 1]")
    print("✓ All attach rates between 0 and 1")

    # 5. Borrower-type subdict
    bt = block["MortgageLifeInsuranceAttachRateByBorrowerType"]
    for sub in ("FirstTimeBuyer", "OtherPrimaryResidence", "BuyToLet"):
        if sub not in bt:
            fail(f"Borrower-type breakdown missing: {sub}")
        v = bt[sub]
        if v is not None and (not isinstance(v, (int, float)) or v < 0 or v > 1):
            fail(f"{sub} attach rate {v!r} not a valid probability")
    print("✓ Borrower-type breakdown present")

    # 6. Make sure existing fields didn't get lost.  Sample three known fields
    #    from be.json that have nothing to do with the patch.
    sample_existing = [
        "_country", "AgeOfRetirement", "DiscountRatePerYear",
        "ProfessionList", "AgeList",
    ]
    missing_existing = [
        k for k in sample_existing if k not in country_raw
    ]
    if missing_existing:
        fail(
            f"PATCH DAMAGED ORIGINAL FIELDS: {missing_existing}.  "
            "Revert be.json from git immediately."
        )
    print("✓ Existing be.json fields intact (sample check)")

    # 7. Print the loaded values for human eyeballing
    print()
    print("CROSS-SELL PRIORS LOADED:")
    print(f"  Current account ............ {block['CurrentAccountAttachRate']*100:>6.2f}%")
    print(f"  Salary domiciliation ....... {block['SalaryDomiciliationAttachRate']*100:>6.2f}%")
    print(f"  Mortgage life insurance .... {block['MortgageLifeInsuranceAttachRate']*100:>6.2f}%")
    print(f"  Home insurance ............. {block['HomeInsuranceAttachRate']*100:>6.2f}%")
    print(f"  Full bundle (all 4) ........ {block['FullBundleAttachRate']*100:>6.2f}%")

    print()
    print("By borrower type (mortgage life insurance):")
    bt = block["MortgageLifeInsuranceAttachRateByBorrowerType"]
    if bt.get("FirstTimeBuyer") is not None:
        print(f"  First Time Buyer ........... {bt['FirstTimeBuyer']*100:>6.2f}%")
    if bt.get("OtherPrimaryResidence") is not None:
        print(f"  Other primary residence .... {bt['OtherPrimaryResidence']*100:>6.2f}%")
    if bt.get("BuyToLet") is not None:
        print(f"  Buy-to-Let ................. {bt['BuyToLet']*100:>6.2f}%")

    print()
    print("STATUS: Pass 1 OK -- ready for Pass 2 (simulator integration)")


if __name__ == "__main__":
    main()