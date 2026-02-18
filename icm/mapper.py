"""
mapper.py
Converted from Mapper.java
"""

from datetime import date
from typing import List, Optional
from model.utils import Utils


class Mapper:
    """
    Maps between the internal complex-model structures (Input / OutputResults)
    and the external API models (CustomerPotential, Income, Product, etc.).
    """

    def __init__(self):
        self._utils = Utils()

    # ------------------------------------------------------------------ #
    # Input mapping
    # ------------------------------------------------------------------ #

    def map_to_input(
        self,
        gender: int,
        birth_date: date,
        number_of_children: int,
        income_list: list,
        mapped_product_list: list,
        project_data,
        parameters,
    ):
        """
        Build an Input object from the raw API-level fields.

        :param gender:              1 = Male, 2 = Female, other = unknown
        :param birth_date:          date of birth
        :param number_of_children:  number of dependent children
        :param income_list:         list of Income objects (API model)
        :param mapped_product_list: list of Product objects (API model)
        :param project_data:        ProjectData object (API model)
        :param parameters:          Parameters object
        :return:                    populated Input object
        """
        from model import (
            Input, InputPersonalia, InputIncome, InputProduct, InputProject,
            InputExpectedResults,
        )

        input_obj = Input()

        # --- personalia ---
        personalia = InputPersonalia()
        if gender == 1:
            personalia.gender = "Male"
        elif gender == 2:
            personalia.gender = "Female"
        else:
            personalia.gender = "?"
        personalia.dat_of_birth = birth_date
        personalia.number_of_dependants = number_of_children
        input_obj.personalia = personalia

        # --- incomes ---
        for income in income_list:
            if income.amount is not None and income.amount > 0.0:
                if income.type and len(income.type) > 0:
                    if parameters.search_income_using_name(income.type) is not None:
                        input_income = InputIncome()
                        input_income.type = income.type
                        if Utils.is_professional(input_income.type):
                            input_income.profession = income.profession
                            input_income.fraction_of_time = income.percentage_of_time
                        input_income.amount = income.amount
                        input_obj.income_list.append(input_income)

        # --- products at ING ---
        for product in mapped_product_list:
            input_product = InputProduct()
            if product.product_name and len(product.product_name) > 0:
                if parameters.search_product_at_ing_using_name(product.product_name) is not None:
                    input_product.name = product.product_name
                    if Utils.is_asset(input_product.name):
                        balance = float(product.balance)
                        input_product.balance = abs(balance)  # assets have positive balance
                        input_product.number_of_holders = product.number_of_holder
                    if Utils.is_liability(input_product.name):
                        balance = float(product.balance)
                        input_product.balance = -abs(balance)  # liabilities have negative balance
                        input_product.liability_type = None          # replaced by default later
                        input_product.liability_rate_per_year = None # replaced by default later
                        input_product.liability_remaining_maturity_in_months = None  # replaced by default later
                    input_obj.product_at_ing_list.append(input_product)

        # --- project ---
        project = InputProject()
        project.amount_own_funds = 0.0
        project.amount_credit = 0.0
        for product in project_data.product_list:
            if product.product_name.lower() == "ing liability 1":
                balance = float(product.balance)
                project.amount_credit = -abs(balance)  # liabilities are negative
        project.number_of_credit_takers = 1
        project.type_of_payment = "Constant"
        project.rate_per_year = 0.02
        project.maturity_in_months = 240
        project.income_list = []
        input_obj.project = project

        input_obj.expected_results = InputExpectedResults()  # make_usable() will add defaults

        return input_obj

    # ------------------------------------------------------------------ #
    # Output mapping
    # ------------------------------------------------------------------ #

    def map_to_output_results(self, output_results) -> Optional[object]:
        """
        Map an OutputResults object to a CustomerPotential object (API model).
        Returns None if output_results is None or mapping fails.
        """
        if output_results is None:
            return None
        try:
            parameters = self._utils.retrieve_parameters()
            score_rescaled = output_results.calculate_score_rescaled()
            return {
                "id": output_results.label,
                "value": score_rescaled,
                "category": self._utils.get_client_potential_label(score_rescaled),
                "percentile": self._utils.get_percentile(
                    parameters.observed_values, int(score_rescaled)
                ),
                "asset_value": output_results.total_balance_of_assets,
                "liabilities_value": output_results.total_balance_of_liabilities,
                "messages": [],
            }
        except Exception:
            return None