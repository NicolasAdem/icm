#!/usr/bin/env python3
"""
diagnose_delta.py
-----------------
Diagnoses why the CLV delta (After - Before) is negative by printing
the product-level margin breakdown for one representative client.

Run from the repo root:
  python icm\backend\data\back-test\diagnose_delta.py --params icm\config\parameters.json
"""
from __future__ import annotations
import json, sys, argparse
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ICM  = next((p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists()), _HERE)
_BACKEND = _ICM / "backend"
for _p in [str(_ICM), str(_BACKEND)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

from model.model_io import Input, Output, OutputResults
from model.model_parameters import Parameters
from model.utils import Utils
from model.model_simple import (
    InputPersonalia, InputIncome, InputProduct,
    InputProject, InputExpectedResults,
)
from simulators.simulator import Simulator
from simulators.simulator_finances_of_person import SimulatorFinancesOfPerson
from simulators.simulator_life_of_person import SimulatorLifeOfPerson

def load_params(path: Path, country: str = "BE") -> Parameters:
    with open(path) as f:
        raw = json.load(f)
    cf = path.parent / "countries" / f"{country.lower()}.json"
    if cf.exists():
        with open(cf) as f:
            cr = json.load(f)
        raw = {**raw, **{k: v for k, v in cr.items() if not k.startswith("_")}}
    Utils.load_from_parameters(raw)
    return Parameters.from_dict(raw)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--params",  required=True)
    parser.add_argument("--country", default="BE")
    args = parser.parse_args()

    params = load_params(Path(args.params), args.country)

    # ── Print key rate parameters ──────────────────────────────────────────
    print("\n═══ KEY RATE PARAMETERS ═══")
    print(f"  DiscountRatePerYear            : {params.discount_rate_per_year}")
    print(f"  IncomeRetirementFraction       : {params.income_retirement_fraction}")
    print(f"  ScoreRescaleDivisor            : {getattr(params, 'score_rescale_divisor', None) or Utils.SCORE_RESCALE_DIVISOR}")

    print("\n  ProductAtPrimaryList (name | rate | growth | transfer | fee):")
    for p in params.product_at_primary_list:
        print(f"    {p.name:<35} rate={p.rate_per_year}  growth={p.growth_per_year}"
              f"  transfer={p.transfer_rate_per_year}  fee={p.fee_per_year}")

    print("\n  ProductElsewhereList (name | rate | growth | transfer | fee):")
    for p in params.product_elsewhere_list:
        print(f"    {p.name:<35} rate={p.rate_per_year}  growth={p.growth_per_year}"
              f"  transfer={p.transfer_rate_per_year}  fee={p.fee_per_year}")

    # ── Run one client, Before and After, print terminal balance breakdown ──
    print("\n═══ SINGLE CLIENT DIAGNOSTIC (35yo, €3,500/mth, €200k mortgage @ 3%) ═══")
    today = date.today()
    dob   = date(today.year - 35, today.month, today.day)

    def _make_input(with_mortgage: bool) -> Input:
        obj = Input(); obj.country = args.country
        p = InputPersonalia()
        p.gender = "Male"; p.dat_of_birth = dob
        p.number_of_dependants = 0; p.dependant_events = []
        obj.personalia = p

        inc = InputIncome()
        inc.type = "EmployeeSalary"; inc.profession = "EMPLOYEE PRIVATE SECTOR"
        inc.amount = 3500.0; inc.fraction_of_time = 1.0
        obj.income_list = [inc]

        def _add(lst, name, bal):
            if abs(bal) < 0.01: return
            pr = InputProduct(); pr.name = name
            pr.balance = bal; pr.number_of_holders = 1
            lst.append(pr)
        _add(obj.product_at_primary_list, "Primary Current Account", 2000)
        _add(obj.product_at_primary_list, "Primary Savings Account", 5000)

        proj = InputProject()
        proj.amount_own_funds = 30000 if with_mortgage else 30000
        proj.amount_credit    = 200000 if with_mortgage else 0
        proj.number_of_credit_takers = 1
        proj.type_of_payment  = "Constant"
        proj.rate_per_year    = 0.030
        proj.maturity_in_months = 240
        proj.income_list = []
        obj.project = proj

        exp = InputExpectedResults()
        exp.at_age = [35, 45, 55, 65, 75, 85, 90]
        exp.at_event = ["Retirement", "Death"]
        exp.at_months_from_now = []
        obj.expected_results = exp
        return obj

    sim = Simulator()
    divisor = max(float(getattr(params, "score_rescale_divisor", None)
                        or Utils.SCORE_RESCALE_DIVISOR), 1.0)

    for label, with_mortgage in [("BEFORE (no mortgage)", False),
                                   ("AFTER  (with mortgage)", True)]:
        inp = _make_input(with_mortgage)
        inp.make_usable()
        inp_prep = inp.deep_copy()

        res_acq    = OutputResults()
        res_result = OutputResults()

        inp_prep.check_if_own_funds_is_somewhere_and_if_not_add_it()
        inp_prep.check_if_future_income_there_and_if_so_move_to_project()
        sim.get_acquired(inp_prep, params, res_acq, Output())
        inp_prep.check_if_acquired_is_somewhere_and_if_not_add_it(
            res_acq.total_balance_of_assets or 0.0, params)

        if with_mortgage:
            inp_prep.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
            inp_prep.check_if_future_income_there_and_if_so_move_to_income()

        sim.get_client_potential_score(
            inp_prep, params, res_acq, res_result, Output(), label
        )

        raw_score = res_result.score or 0.0
        rescaled  = raw_score / divisor

        print(f"\n  ── {label} ──")
        print(f"     raw score    : {raw_score:>14.2f}")
        print(f"     rescaled     : {rescaled:>14.6f}")
        print(f"     final assets : {res_result.total_balance_of_assets or 0:>14.2f}")
        print(f"     liabilities  : {res_result.total_balance_of_liabilities or 0:>14.2f}")
        print(f"     savings      : {res_result.total_balance_of_savings_accounts or 0:>14.2f}")
        print(f"     investments  : {res_result.total_balance_of_investments or 0:>14.2f}")

    print("\n═══ PRODUCT RATE MARGIN CHECK ═══")
    print("  For SumOfPotentialProfit, the bank earns:")
    print("    Assets:      (TransferRate - AssetRate) × balance  [positive when transfer > rate]")
    print("    Liabilities: (LiabilityRate - TransferRate) × |balance|  [positive when liability > transfer]")
    print()
    for p in params.product_at_primary_list:
        tr  = p.transfer_rate_per_year or 0
        r   = p.rate_per_year or 0
        margin = tr - r
        print(f"    {p.name:<40} transfer={tr:.4f}  rate={r:.4f}  margin={margin:+.4f}"
              f"  {'✓' if margin > 0 else '✗ NO MARGIN'}")

    print()
    print("  For the mortgage (liability):")
    mortgage_rate = 0.030
    for p in params.product_at_primary_list:
        if "credit" in (p.name or "").lower() or "mortgage" in (p.name or "").lower():
            tr = p.transfer_rate_per_year or 0
            margin = mortgage_rate - tr
            print(f"    {p.name:<40} mortgage_rate=0.030  transfer={tr:.4f}  margin={margin:+.4f}")
    print()

if __name__ == "__main__":
    main()