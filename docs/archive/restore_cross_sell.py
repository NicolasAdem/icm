#!/usr/bin/env python3
"""
restore_cross_sell.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
The original config/countries/be.json carried a CrossSellPriorsBE block that
was lost with that file. A copy of the underlying data survives in your tree:

    icm/backend/data/back-test/hypotheekwinkel/cross_sell_priors_be.json

This script injects that data into config/countries/be.json under the
CrossSellPriorsBE key, restoring the Belgian cross-sell calibration.

Where to put THIS file:  icm/  (next to app.py and check_deployment.py)
How to run:              python restore_cross_sell.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ICM = next((p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists()), None)
if _ICM is None:
    print("ERROR: cannot locate icm/ (no app.py in the parent chain). "
          "Put this script inside icm/, next to app.py.")
    sys.exit(1)

_PRIORS = _ICM / "backend" / "data" / "back-test" / "hypotheekwinkel" / "cross_sell_priors_be.json"
_BE = _ICM / "config" / "countries" / "be.json"

if not _PRIORS.exists():
    print(f"ERROR: {_PRIORS} not found — the surviving priors file is missing too.")
    print("Search your backups/version control for cross_sell_priors_be.json.")
    sys.exit(1)
if not _BE.exists():
    print(f"ERROR: {_BE} not found — deploy be.json first (see DEPLOYMENT.md).")
    sys.exit(1)

with open(_PRIORS, encoding="utf-8") as fh:
    priors = json.load(fh)
with open(_BE, encoding="utf-8") as fh:
    be = json.load(fh)

already = "CrossSellPriorsBE" in be
be["CrossSellPriorsBE"] = priors
be["_cross_sell_priors_status"] = (
    "Restored by restore_cross_sell.py from "
    "backend/data/back-test/hypotheekwinkel/cross_sell_priors_be.json."
)

with open(_BE, "w", encoding="utf-8") as fh:
    json.dump(be, fh, indent=2, ensure_ascii=False)
    fh.write("\n")

print(("Updated" if already else "Injected") + f" CrossSellPriorsBE into {_BE}.")
print("Re-run: python check_deployment.py, then the test suite.")