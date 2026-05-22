#!/usr/bin/env python3
"""diagnose_credit.py - one-shot: does the patch reach Primary Credit?"""
import json, sys
from pathlib import Path

here = Path(__file__).resolve().parent
icm_dir = next((p for p in [here, *here.parents] if (p / "app.py").exists()), here)
for p in [str(icm_dir), str(icm_dir / "backend")]:
    if p not in sys.path: sys.path.insert(0, p)

from model.model_io import Input            # type: ignore
from model.model_parameters import Parameters  # type: ignore
from model.utils import Utils                # type: ignore
from simulators import simulator_finances_of_person as sfp_module  # type: ignore

with open(icm_dir / "config" / "parameters.json", encoding="utf-8") as f:
    default_raw = json.load(f)
with open(icm_dir / "config" / "countries" / "be.json", encoding="utf-8") as f:
    country_raw = json.load(f)
merged = {**default_raw, **{k: v for k, v in country_raw.items() if not k.startswith("_") and k != "README"}}
Utils.load_from_parameters(default_raw)
params = Parameters.from_dict(merged)

with open(icm_dir / "tests" / "fixtures" / "input1.json", encoding="utf-8") as f:
    input_raw = json.load(f)
input_obj = Input.from_dict(input_raw)
if not getattr(input_obj, "country", None):
    input_obj.country = "BE"
input_obj.make_usable()

# Log every product the helper is asked about
seen = []
real_helper = sfp_module._get_cross_sell_attach_rate
def spy(p, cc, k):
    r = real_helper(p, cc, k)
    seen.append((k, r))
    return r
sfp_module._get_cross_sell_attach_rate = spy

def run(label, kill):
    saved = params.cross_sell_priors_be
    if kill: params.cross_sell_priors_be = None
    seen.clear()
    finances = sfp_module.SimulatorFinancesOfPerson()
    inp = input_obj.deep_copy()
    inp.make_usable()
    inp.check_if_own_funds_is_somewhere_and_if_not_add_it()
    inp.check_if_future_income_there_and_if_so_move_to_project()
    # Mortgage flow - AFTER state
    inp.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
    inp.check_if_future_income_there_and_if_so_move_to_income()
    finances.initialize(inp, params, None)
    params.cross_sell_priors_be = saved
    print(f"--- {label} ---")
    print(f"  helper called for keys: {seen}")
    for i, p in enumerate(finances.product_list):
        nm = getattr(p, "name", "?")
        tr = getattr(p, "transfer_rate_per_month", None)
        fee = getattr(p, "fee_per_month", None)
        bal = getattr(p, "balance", None)
        print(f"  [{i}] {nm:30s} bal={bal:>15,.2f} tr_pm={tr} fee_pm={fee}")

run("ON  (calibration active)", kill=False)
print()
run("OFF (calibration disabled)", kill=True)

sfp_module._get_cross_sell_attach_rate = real_helper