"""
simulator.py
Converted from Simulator.java
"""

from utils import Utils
from simulator_life_of_person import SimulatorLifeOfPerson
from simulator_finances_of_person import SimulatorFinancesOfPerson


class HelpLabel:
    """Small helper to accumulate a label string during a simulation step."""

    def __init__(self, base_label: str):
        self._label = base_label

    def add(self, suffix: str) -> None:
        self._label = self._label + suffix

    @property
    def label(self) -> str:
        return self._label


class Simulator:
    """
    Orchestrates the life/financial simulation for a person.
    Produces 'acquired' (historical) and 'client potential' (forward-looking) scores.
    """

    # ------------------------------------------------------------------ #
    # Acquired (historical back-cast)
    # ------------------------------------------------------------------ #

    def get_acquired(self, input_data, parameters, output_results_acquired, output) -> None:
        """
        Simulate from age-of-start up to today, discounting the final balances
        back to the present.  Stores results in output_results_acquired.
        """
        # step 1: initialise
        life = SimulatorLifeOfPerson()
        life.initialize_for_acquired_calculation(input_data, parameters)
        finances = SimulatorFinancesOfPerson()
        finances.initialize_acquired(input_data, parameters)

        self._debug_print(-1, life, finances)

        # step 2: month 0 (no income update on first tick)
        finances.move_to_next_month(0, "Potential", life, False, parameters)
        self._debug_print(0, life, finances)

        # step 3: simulate forward until we reach today's age
        index_of_month = 0
        for index_of_month in range(1, 1201):
            life.move_to_next_month()
            if life.has_reached_age_of_today():
                break
            finances.move_to_next_month(index_of_month, "Potential", life, True, parameters)
            self._debug_print(index_of_month, life, finances)

        output_results_acquired.set_from("Acquired", finances)
        output_results_acquired.apply_discounting_to_all(
            Utils.year_to_month(parameters.discount_rate_per_year),
            -(index_of_month - 1),
        )
        output.results_list.append(output_results_acquired)

    # ------------------------------------------------------------------ #
    # Client potential (forward-looking)
    # ------------------------------------------------------------------ #

    def get_client_potential_score(
        self,
        input_data,
        parameters,
        output_results_acquired,
        output_results,
        output,
        label: str,
    ) -> None:
        """
        Simulate from today until the person dies, accumulating the discounted
        profit stream.  Stores results in output_results.
        """
        # step 1: initialise
        life = SimulatorLifeOfPerson()
        life.initialize(input_data, parameters)
        finances = SimulatorFinancesOfPerson()
        finances.initialize(input_data, parameters, output_results_acquired)

        self._debug_print(-1, life, finances)

        # step 2: month 0
        finances.move_to_next_month(0, "SumOfPotentialProfit", life, False, parameters)
        self._debug_print(0, life, finances)

        # step 3: simulate until death
        for index_of_month in range(1, 1201):
            life.move_to_next_month()
            if life.has_died():
                break
            finances.move_to_next_month(index_of_month, "SumOfPotentialProfit", life, True, parameters)
            self._debug_print(index_of_month, life, finances)

            help_label = HelpLabel(label)
            if self._add_the_results_to_output(input_data, life, index_of_month, help_label):
                output.add_results(help_label.label, finances)

        output_results.set_from(label, finances)
        output.results_list.append(output_results)

    # ------------------------------------------------------------------ #
    # Result-recording helper
    # ------------------------------------------------------------------ #

    def _add_the_results_to_output(
        self,
        input_data,
        simulator_life_of_person: SimulatorLifeOfPerson,
        index_of_month: int,
        help_label: HelpLabel,
    ) -> bool:
        if simulator_life_of_person is None:
            return False

        # Age-based snapshots
        if input_data.expected_results.is_age_in_scope(simulator_life_of_person.age_in_years):
            if simulator_life_of_person.has_anniversary_in_month():
                help_label.add("AtAge" + str(simulator_life_of_person.age_in_years))
                return True

        # Event-based snapshots
        for event in simulator_life_of_person.get_events_that_have_occurred_in_month():
            if input_data.expected_results.is_event_in_scope(event):
                if simulator_life_of_person.has_anniversary_in_month():
                    help_label.add("AtEvent" + event)
                    return True

        # Month-based snapshots
        if input_data.expected_results.is_months_from_now_in_scope(index_of_month):
            help_label.add("AtMonthsFromNow" + str(index_of_month))
            return True

        return False

    # ------------------------------------------------------------------ #
    # Return-on-equity (used for price iteration)
    # ------------------------------------------------------------------ #

    def get_return_on_equity(self, input_data, parameters, output_results) -> float:
        """
        Return-on-equity = (score - operational_expenses) / equity - 1
        Equity is assumed to be 15 % of the credit amount.
        """
        r = output_results.score - self._get_operational_expenses(input_data, parameters)
        e = Utils.to_euro_amount(input_data.project.amount_credit * 0.15)
        if abs(e) > 0.00000001:
            return r / e - 1.0
        return 99999999.99

    def _get_operational_expenses(self, input_data, parameters) -> float:
        return Utils.to_euro_amount(input_data.project.amount_credit * 0.001)

    # ------------------------------------------------------------------ #
    # Debug helper (mirrors the Java System.out.println DEBUG lines)
    # ------------------------------------------------------------------ #

    def _debug_print(self, index: int, life: SimulatorLifeOfPerson, finances: SimulatorFinancesOfPerson) -> None:
        print(
            f"DEBUG: {index};"
            f"{life.age_in_years};"
            f"{life.has_died()};"
            f"{life.has_retired()};"
            f"{finances.calculate_income_professional()};"
            f"{finances.calculate_income_other()};"
            f"{finances.cost_to_live.amount};"
            f"{finances.income_that_was_put_in_current};"
            f"{finances.income_that_was_put_in_savings};"
            f"{finances.income_that_was_put_in_investment};"
            f"{finances.calculate_total_balance_of_current_accounts()};"
            f"{finances.calculate_total_balance_of_savings_accounts()};"
            f"{finances.calculate_total_balance_of_investments()};"
            f"{finances.calculate_total_balance_of_assets()};"
            f"{finances.calculate_total_balance_of_liabilities()};"
            f"{finances.calculate_total_balance_of_group_insurances_employer()};"
            f"{finances.score}"
        )
