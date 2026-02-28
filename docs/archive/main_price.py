"""
main_price.py
Converted from MainPrice.java

Entry point for the interest-rate pricing iteration.
Uses bisection to find the highest rate-per-year that satisfies
a Return-on-Equity target of ≤ 14 %.
"""

import json
from decimal import Decimal
from pathlib import Path

from model import Input, Parameters, Output, OutputResults, BiSection, PairXY
from icm.simulators.simulator import Simulator


def _to_rate_as_decimal(x: Decimal) -> str:
    """Format a decimal rate as a percentage string (mirrors Help.toRateAsDecimal)."""
    return f"{float(x) * 100:.4f} %"


def main():
    # ------------------------------------------------------------------ #
    # 1. Read JSON inputs
    # ------------------------------------------------------------------ #
    input_path = Path(
        "C:/Users/MS33NQ/IdeaProjects/P00201-be-customer-potential-api"
        "/web/src/main/resources/parameters/v2/morecomplex/input2.json"
    )
    parameters_path = Path(
        "C:/Users/MS33NQ/IdeaProjects/P00201-be-customer-potential-api"
        "/web/src/main/resources/parameters/v2/morecomplex/parameters.json"
    )

    try:
        with open(input_path, "r", encoding="utf-8") as fh:
            input_data = Input.from_dict(json.load(fh))
        with open(parameters_path, "r", encoding="utf-8") as fh:
            parameters = Parameters.from_dict(json.load(fh))
    except Exception as exc:
        print(f"Unexpected error when deserialising JSON: {exc}")
        return

    # ------------------------------------------------------------------ #
    # 2. Pre-process (same as Main.main up to the 'after' setup)
    # ------------------------------------------------------------------ #
    simulator = Simulator()
    output = Output()
    output_results_acquired = OutputResults()
    output_results_after = OutputResults()

    input_data.make_usable()
    input_preprocessed = input_data.deep_copy()

    # step 1: acquired
    input_preprocessed.check_if_own_funds_is_somewhere_and_if_not_add_it()
    input_preprocessed.check_if_future_income_there_and_if_so_move_to_project()
    simulator.get_acquired(input_preprocessed, parameters, output_results_acquired, output)
    input_preprocessed.check_if_acquired_is_somewhere_and_if_not_add_it(
        output_results_acquired.total_balance_of_assets or 0.0, parameters
    )

    # step 2: prepare 'after' input
    input_after = input_preprocessed.deep_copy()
    input_after.remove_own_funds_and_add_liability("FirstAtINGThenElseWhere")
    input_after.check_if_future_income_there_and_if_so_move_to_income()

    # ------------------------------------------------------------------ #
    # 3. Bisection loop
    # ------------------------------------------------------------------ #
    bi_section = BiSection()
    maximum_iterations = 50   # typically ~30 iterations suffice
    ROE_TARGET = 0.14

    for iteration in range(1, maximum_iterations + 1):
        print(f"INFO: iteration {iteration}")

        simulator.get_client_potential_score(
            input_after, parameters, output_results_acquired,
            output_results_after, output, "After"
        )
        print("outputResultsAfter =", json.dumps(output_results_after.to_dict(), indent=2))

        roe = simulator.get_return_on_equity(input_after, parameters, output_results_after)
        pair = PairXY(
            x=Decimal(str(input_after.project.rate_per_year)),
            y=(roe <= ROE_TARGET),
        )
        bi_section.add_new_result(pair)

        if bi_section.has_converged_sufficiently(Decimal("0.0001")):
            print("INFO: iterations have converged")
            best_rate = bi_section.get_highest_x_that_is_ok()
            if best_rate is not None:
                print(f"INFO: ROE rate: {_to_rate_as_decimal(best_rate)}")
            break
        else:
            if iteration >= maximum_iterations:
                print("ERROR: maximum number of iterations done...")
                break
            new_rate = bi_section.suggest_new_x_value()
            input_preprocessed.project.rate_per_year = float(new_rate)
            input_after = input_preprocessed.deep_copy()
            input_after.remove_own_funds_and_add_liability("FirstAtINGThenElseWhere")
            input_after.check_if_future_income_there_and_if_so_move_to_income()


if __name__ == "__main__":
    main()