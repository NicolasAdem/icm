"""
main.py
Converted from Main.java

Entry point for the customer-potential simulation.
Reads input and parameters from JSON files, runs the three-step simulation
(acquired → before → after), and prints pretty-printed JSON results.
"""

import json
import sys
from pathlib import Path

# Adjust the import path as needed so the local modules are found.
# In a real package layout these would be proper package imports.

from model import Input, Parameters, Output, OutputResults
from simulator import Simulator
from mapper import Mapper


def main():
    # ------------------------------------------------------------------ #
    # 1. Read input and parameters from JSON files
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

    print("input =", json.dumps(input_data.to_dict(), indent=2))
    print("parameters =", json.dumps(parameters.to_dict(), indent=2))

    # ------------------------------------------------------------------ #
    # 2. Run the simulation
    # ------------------------------------------------------------------ #
    simulator = Simulator()
    output = Output()
    output_results_acquired = OutputResults()
    output_results_before = OutputResults()
    output_results_after = OutputResults()

    # Pre-process
    input_data.make_usable()
    input_preprocessed = input_data.deep_copy()

    # step 1: acquired (historical back-cast)
    input_preprocessed.check_if_own_funds_is_somewhere_and_if_not_add_it()
    input_preprocessed.check_if_future_income_there_and_if_so_move_to_project()
    simulator.get_acquired(input_preprocessed, parameters, output_results_acquired, output)
    input_preprocessed.check_if_acquired_is_somewhere_and_if_not_add_it(
        output_results_acquired.total_balance_of_assets or 0.0, parameters
    )

    # step 2: before (current situation)
    input_before = input_preprocessed.deep_copy()
    simulator.get_client_potential_score(
        input_before, parameters, output_results_acquired,
        output_results_before, output, "Before"
    )

    # step 3: after (post-project situation)
    input_after = input_preprocessed.deep_copy()
    input_after.remove_own_funds_and_add_liability("FirstAtINGThenElseWhere")
    input_after.check_if_future_income_there_and_if_so_move_to_income()
    simulator.get_client_potential_score(
        input_after, parameters, output_results_acquired,
        output_results_after, output, "After"
    )

    # ------------------------------------------------------------------ #
    # 3. Print results
    # ------------------------------------------------------------------ #
    print("inputPreprocessed =", json.dumps(input_preprocessed.to_dict(), indent=2))
    print("inputBefore =", json.dumps(input_before.to_dict(), indent=2))
    print("inputAfter =", json.dumps(input_after.to_dict(), indent=2))
    print("output =", json.dumps(output.to_dict(), indent=2))
    print("outputResultsAcquired =", json.dumps(output_results_acquired.to_dict(), indent=2))
    print("outputResultsBefore =", json.dumps(output_results_before.to_dict(), indent=2))
    print("outputResultsAfter =", json.dumps(output_results_after.to_dict(), indent=2))

    mapper = Mapper()
    print("customerPotentialAcquired =", json.dumps(mapper.map_to_output_results(output_results_acquired), indent=2))
    print("customerPotentialBefore =",   json.dumps(mapper.map_to_output_results(output_results_before), indent=2))
    print("customerPotentialAfter =",    json.dumps(mapper.map_to_output_results(output_results_after), indent=2))


if __name__ == "__main__":
    main()