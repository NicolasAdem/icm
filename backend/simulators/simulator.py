"""
simulator.py
Converted from Simulator.java
"""

from model.utils import Utils
from model.model_simple import HelpLabel
from backend.simulators.simulator_life_of_person import SimulatorLifeOfPerson
from backend.simulators.simulator_finances_of_person import SimulatorFinancesOfPerson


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

        # step 2: month 0 (no income update on first tick)
        finances.move_to_next_month(0, "Potential", life, False, parameters)

        # step 3: simulate forward until we reach today's age.
        # C6 fix: finances.move_to_next_month must be called for every month
        # including the final one where has_reached_age_of_today() first fires.
        # Previously the break fired on the same tick as the age check, so the
        # last month's financial update was silently skipped.
        # The discounting exponent is now -index_of_month (not -(index_of_month-1))
        # because index_of_month counts how many times finances.move_to_next_month
        # has been called (month-0 call at step 2 is index 0; this loop runs from
        # 1 to N inclusive), so the total number of simulated months is
        # index_of_month + 1 (0-based), meaning the last simulated index is
        # index_of_month — the correct exponent for discounting back to month 0.
        index_of_month = 0
        for index_of_month in range(1, 1201):
            life.move_to_next_month()
            finances.move_to_next_month(index_of_month, "Potential", life, True, parameters)
            if life.has_reached_age_of_today():
                break

        output_results_acquired.set_from("Acquired", finances, use_net_balance=False)
        output_results_acquired.apply_discounting_to_all(
            Utils.year_to_month(parameters.discount_rate_per_year),
            -index_of_month,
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

        # step 2: month 0
        finances.move_to_next_month(0, "SumOfPotentialProfit", life, False, parameters)

        # step 3: simulate until death
        for index_of_month in range(1, 1201):
            life.move_to_next_month()
            if life.has_died():
                break
            finances.move_to_next_month(index_of_month, "SumOfPotentialProfit", life, True, parameters)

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
        # S14 fix: the has_anniversary_in_month() guard is intentionally absent
        # here.  Retirement and Death are threshold events that fire at a specific
        # month which is almost never the person's birthday month.  Requiring an
        # anniversary caused these snapshots to be silently dropped for the vast
        # majority of clients.  Age-based snapshots above still use the guard
        # (correct: one snapshot per age-year); event snapshots fire on the exact
        # month the event occurs, regardless of birth month.
        for event in simulator_life_of_person.get_events_that_have_occurred_in_month():
            if input_data.expected_results.is_event_in_scope(event):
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

    def get_return_on_equity(
        self,
        input_data,
        parameters,
        output_results,
        before_potential_score: float = 0.0,
    ) -> float:
        """
        Return-on-equity = (incremental_bank_profit - operational_expenses) / equity
        Equity is assumed to be 15 % of the credit amount.

        incremental_bank_profit = After.potential_score - Before.potential_score

        Using only After.potential_score (total relationship profit) produces
        ROE values that are dominated by non-mortgage product margins and are
        therefore insensitive to the mortgage rate — bisection never converges.
        Subtracting the Before baseline isolates the mortgage's own contribution,
        making ROE monotonically increasing with rate and allowing the bisection
        to converge correctly.

        before_potential_score must be computed once before the bisection loop
        (it does not depend on the mortgage rate) and passed in on every call.
        Defaults to 0.0 for backward compatibility with non-pricing callers.

        Design note — potential_score is already discounted inline
        -----------------------------------------------------------
        output_results.potential_score holds the value of
        SimulatorFinancesOfPerson.score, which is the running sum produced by
        _calculate_present_value().  That method multiplies each month's margin
        contribution by 1/(1+r)^t before accumulating, so the sum IS already a
        present value.  It is NOT the raw undiscounted accumulation the word
        "score" might suggest.  The ROE numerator therefore has the correct
        economic meaning: it is the discounted incremental bank profit from
        adding the mortgage.  The docstring previously described this as
        "actual NPV of bank profit", which was ambiguous; the implementation
        was always correct.
        """
        incremental = (output_results.potential_score or 0.0) - before_potential_score
        r = incremental - self._get_operational_expenses(input_data, parameters)
        # Equity = MortgageEquityFraction × credit amount.
        # Research-validated default: 1.7% for Belgian IRB banks (RWA density ~10%
        # × total CET1 requirement ~16.6% incl. SyRB + CCyB = ~1.66% of notional).
        # Source: ESRB Opinion Jun 2017, NBB macroprudential measures Apr 2024.
        # SA banks should use 0.037. Configurable via MortgageEquityFraction in parameters.json.
        equity_fraction = getattr(parameters, 'mortgage_equity_fraction', None)
        if equity_fraction is None:
            equity_fraction = 0.017
        e = Utils.to_euro_amount(input_data.project.amount_credit * float(equity_fraction))
        if abs(e) > 0.00000001:
            return r / e
        return 99999999.99

    def _get_operational_expenses(self, input_data, parameters) -> float:
        # S13 fix: read fraction from MortgageOperationalExpenseFraction in
        # parameters.json so it can be institution- and country-tuned.
        # The historic default of 0.001 (0.1% of credit) is the fallback for
        # any deployment that does not yet include this key.
        fraction = getattr(parameters, "mortgage_operational_expense_fraction", None)
        if fraction is None:
            fraction = 0.001
        return Utils.to_euro_amount(input_data.project.amount_credit * float(fraction))