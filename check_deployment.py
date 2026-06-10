#!/usr/bin/env python3
"""
check_deployment.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Verifies that every file of the cost-of-life upgrade is in the right place,
then runs a functional smoke test of both models.

Where to put THIS file:  icm/  (next to app.py)
How to run:              python check_deployment.py     (from inside icm/)
                    or:  python icm/check_deployment.py (from the project root)

Output: one PASS/FAIL line per item. Every FAIL line states exactly which
file from the delivered icm_upgrade package to copy, and to where.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import importlib.util
import json
import sys
import traceback
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ICM = next((p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists()), None)
if _ICM is None:
    print("FAIL  Cannot find the icm/ folder (no app.py in the parent chain).")
    print("      Put check_deployment.py inside icm/, next to app.py.")
    sys.exit(1)

PASS = "PASS "
FAIL = "FAIL "
results: list[bool] = []


def report(ok: bool, what: str, fix: str = "") -> None:
    results.append(ok)
    print((PASS if ok else FAIL) + what)
    if not ok and fix:
        print("      → " + fix)


print(f"Checking deployment under: {_ICM}\n")

# ── 1. simulator_cost_to_live.py ─────────────────────────────────────────────
sim_path = _ICM / "backend" / "simulators" / "simulator_cost_to_live.py"
sim_src = sim_path.read_text(encoding="utf-8") if sim_path.exists() else ""
report(
    sim_path.exists() and "_initialize_aspects" in sim_src and "CostToLiveModel" in sim_src,
    f"1. dual-model simulator at {sim_path.relative_to(_ICM)}",
    "Copy icm_upgrade/icm/backend/simulators/simulator_cost_to_live.py "
    "over icm/backend/simulators/simulator_cost_to_live.py",
)

# ── 2. model_parameters.py ───────────────────────────────────────────────────
mp_path = _ICM / "backend" / "model" / "model_parameters.py"
mp_src = mp_path.read_text(encoding="utf-8") if mp_path.exists() else ""
report(
    mp_path.exists() and "cost_of_life_aspects" in mp_src and "CostOfLifeAspects" in mp_src,
    f"2. extended Parameters at {mp_path.relative_to(_ICM)}",
    "Copy icm_upgrade/icm/model/model_parameters.py "
    "over icm/backend/model/model_parameters.py",
)

# ── 3. parameters.json ───────────────────────────────────────────────────────
pj_path = _ICM / "config" / "parameters.json"
pj = {}
if pj_path.exists():
    try:
        pj = json.loads(pj_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        report(False, f"3. config/parameters.json is valid JSON", f"JSON error: {e}")
        pj = None
if pj is not None:
    report(
        bool(pj) and "CostToLiveModel" in pj and "CostOfLifeAspects" in pj,
        "3. config/parameters.json carries CostToLiveModel + CostOfLifeAspects",
        "Copy icm_upgrade/icm/config/parameters.json over icm/config/parameters.json "
        "(or merge those two keys into your existing file)",
    )
    if pj and pj.get("CostToLiveModel") not in (None, "sigmoid", "aspects"):
        report(False, "3b. CostToLiveModel has a valid value",
               "Set it to 'sigmoid' (safe default) or 'aspects'")

# ── 4. countries/be.json ─────────────────────────────────────────────────────
be_path = _ICM / "config" / "countries" / "be.json"
be_ok, be_msg = False, ""
if be_path.exists():
    try:
        be = json.loads(be_path.read_text(encoding="utf-8"))
        be_ok = isinstance(be.get("AgeList"), list) and len(be["AgeList"]) >= 100
        be_msg = "" if be_ok else "be.json exists but AgeList is missing/short"
    except json.JSONDecodeError as e:
        be_msg = f"JSON error: {e}"
report(
    be_ok,
    "4. config/countries/be.json present with full AgeList",
    be_msg or "Copy icm_upgrade/icm/config/countries/be.json into icm/config/countries/ "
              "— better: restore the ORIGINAL be.json from version control "
              "(the delivered one contains _RECONSTRUCTED_PLACEHOLDER values)",
)

# ── 5. test file + fixture ───────────────────────────────────────────────────
tf_path = _ICM / "tests" / "test_cost_to_live_models.py"
fx_path = _ICM / "tests" / "fixtures" / "cost_of_life_aspects.json"
report(
    tf_path.exists(),
    f"5a. unit tests at {tf_path.relative_to(_ICM)}",
    "Copy icm_upgrade/icm/tests_test_cost_to_live_models.py to "
    "icm/tests/test_cost_to_live_models.py (note the rename)",
)
report(
    fx_path.exists(),
    f"5b. test fixture at {fx_path.relative_to(_ICM)}",
    "Copy icm_upgrade/icm/tests_fixtures/cost_of_life_aspects.json to "
    "icm/tests/fixtures/cost_of_life_aspects.json",
)

# ── 6. standalone col package ────────────────────────────────────────────────
col_dir = _ICM / "backend" / "simulators" / "col"
loc = col_dir if col_dir.exists() else _ICM / "backend" / "simulators"
needed = ["cost_of_life.py", "person.py", "income.py", "utilities.py"]
missing = [f for f in needed if not (loc / f).exists()]
col_ok = not missing
detail = f" (found in {loc.relative_to(_ICM)})" if col_ok else ""
report(
    col_ok,
    "6a. standalone col package converted to .py" + detail,
    f"Missing {missing} — copy the whole icm_upgrade/col_python/ folder to "
    f"icm/backend/simulators/col/",
)
if col_ok:
    col_src = (loc / "cost_of_life.py").read_text(encoding="utf-8")
    report(
        "from scipy" not in col_src and "import numpy" not in col_src,
        "6b. col package is the dependency-free version (no scipy/numpy imports)",
        "Replace it with the updated icm_upgrade/col_python/ contents",
    )
    person_src = (loc / "person.py").read_text(encoding="utf-8")
    report(
        "self.age_in_months + map_to_number_in_months" in person_src,
        "6c. col person.py carries the death-age bugfix",
        "Replace it with the updated icm_upgrade/col_python/person.py",
    )

# ── 7. functional smoke test ─────────────────────────────────────────────────
print()
try:
    sys.path.insert(0, str(_ICM))
    sys.path.insert(0, str(_ICM / "backend"))
    from backend.model.utils import Utils                                   # noqa: E402
    from backend.model.model_parameters import Parameters                   # noqa: E402

    spec = importlib.util.spec_from_file_location("ctl_check", sim_path)
    assert spec is not None and spec.loader is not None
    ctl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ctl)

    class _Life:
        age_in_months = 420
        age_in_years = 35
        age_in_years_decimal = 35.0
        number_of_dependants = 1

    params = Utils().retrieve_parameters(str(pj_path), country_code="BE")
    sim = ctl.SimulatorCostToLive()
    sim.initialize(params)
    sim.move_to_next_month(3500.0, _Life(), True)
    report(sim.amount > 0, f"7a. sigmoid model runs (amount = {sim.amount:.2f})")

    if getattr(params, "cost_of_life_aspects", None):
        params.cost_to_live_model = "aspects"
        sim2 = ctl.SimulatorCostToLive()
        sim2.initialize(params)
        sim2.move_to_next_month(3500.0, _Life(), True)
        report(sim2.amount > 0,
               f"7b. aspects model runs (amount = {sim2.amount:.2f}, "
               f"complexity = {sim2.complexity}, luxury = {sim2.luxury})")
    else:
        report(False, "7b. aspects model runs",
               "Blocked by item 3 — parameters.json has no CostOfLifeAspects block")
except Exception:
    report(False, "7. functional smoke test")
    traceback.print_exc()

# ── Summary ──────────────────────────────────────────────────────────────────
ok = sum(results)
print(f"\n{ok}/{len(results)} checks passed."
      + ("  Deployment looks good — run the test suite next:" if ok == len(results)
         else "  Fix the FAIL items above, then re-run this script."))
print("    python -m pytest icm/tests/ -v      (from the project root)")
sys.exit(0 if ok == len(results) else 1)