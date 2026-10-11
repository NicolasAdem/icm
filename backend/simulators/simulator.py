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
        #
        # move_to_next_month is called for every month INCLUDING the final one
        # where has_reached_age_of_today() first becomes True.  The break must
        # come after the financial update so the last month's changes are captured;
        # breaking on the same tick as the age check would silently drop them.
        #
        # Discounting exponent:
        #   The month-0 call above is index 0.  This loop increments from 1 to N,
        #   so after the loop index_of_month equals the number of simulated months
        #   minus one (0-based count), which is the correct exponent for discounting
        #   all balances back to month 0.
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
        finances.initialize(
            input_data, parameters, output_results_acquired,
            scenario_label=label,
        )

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

        # Event-based snapshots are checked FIRST so that Retirement and Death
        # are never silently swallowed by the age-snapshot branch.
        # Retirement always falls on a birthday month (age_of_retirement * 12),
        # so if age snapshots were checked first, the age branch would fire and
        # return before the Retirement event was recorded — producing a
        # "BeforeAtAge65" snapshot instead of "BeforeAtEventRetirement", which
        # causes the retirement wealth display to show "—".
        for event in simulator_life_of_person.get_events_that_have_occurred_in_month():
            if input_data.expected_results.is_event_in_scope(event):
                help_label.add("AtEvent" + event)
                return True

        # Age-based snapshots: one per birthday year, guarded so the same age
        # is never recorded twice even if the loop passes through it again.
        # Checked after events so that the retirement birthday is labelled as
        # AtEventRetirement rather than AtAge<N>.
        if input_data.expected_results.is_age_in_scope(simulator_life_of_person.age_in_years):
            if simulator_life_of_person.has_anniversary_in_month():
                help_label.add("AtAge" + str(simulator_life_of_person.age_in_years))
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
        Equity = MortgageEquityFraction × credit amount.

        incremental_bank_profit = After.potential_score − Before.potential_score

        Using total After.potential_score alone produces ROE values dominated by
        non-mortgage product margins, making ROE insensitive to the mortgage rate
        and preventing bisection from converging.  Subtracting the Before baseline
        isolates the mortgage's own contribution so ROE is monotonically increasing
        with rate, which lets bisection converge correctly.

        before_potential_score must be computed once before the bisection loop
        (it does not change with rate) and passed in on each call.
        Defaults to 0.0 for backward compatibility with non-pricing callers.

        Note on discounting: output_results.potential_score is already a present
        value — each month's margin contribution is multiplied by 1/(1+r)^t before
        accumulating, so the numerator has the correct economic meaning.

        Equity fraction default: 1.7% for Belgian IRB banks (RWA density ~10% ×
        total CET1 ~16.6% incl. SyRB + CCyB ≈ 1.66% of notional; ESRB Opinion
        Jun 2017, NBB macroprudential measures Apr 2024).  SA banks should use
        0.037.  Configurable via MortgageEquityFraction in parameters.json.
        """
        incremental = (output_results.potential_score or 0.0) - before_potential_score
        r = incremental - self._get_operational_expenses(input_data, parameters)
        equity_fraction = getattr(parameters, 'mortgage_equity_fraction', None)
        if equity_fraction is None:
            equity_fraction = 0.017
        e = Utils.to_euro_amount(self._personal_credit(input_data) * float(equity_fraction))
        if abs(e) > 0.00000001:
            return r / e
        return 99999999.99

    def _get_operational_expenses(self, input_data, parameters) -> float:
        # Read the operational expense fraction from parameters.json
        # (key: MortgageOperationalExpenseFraction) so it can be tuned per
        # institution and country without a code change.  Falls back to 0.1%
        # of the credit amount — the calibrated Belgian default.
        fraction = getattr(parameters, "mortgage_operational_expense_fraction", None)
        if fraction is None:
            fraction = 0.001
        return Utils.to_euro_amount(self._personal_credit(input_data) * float(fraction))

    @staticmethod
    def _personal_credit(input_data) -> float:
        """Legacy equal borrower allocation; Stage 3 uses explicit shares."""
        borrowers = Utils.to_usable_integer(
            getattr(input_data.project, 'number_of_credit_takers', None), 1)
        return input_data.project.amount_credit / borrowers
