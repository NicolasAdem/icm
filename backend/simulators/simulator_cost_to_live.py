"""
simulator_cost_to_live.py
Converted from SimulatorCostToLive.java
"""

import math
from model.utils import Utils


class SimulatorCostToLive:
    """
    Models the monthly cost-to-live for a person, including minimum thresholds
    and a behavioural fraction based on age and income.
    """

    def __init__(self):
        # These can change each period
        self.minimum: float = 0.0
        self.minimum_per_dependant_person: float = 0.0
        self.amount_minimum: float = 0.0
        self.amount: float = 0.0
        # These are fixed for all periods
        self.minimum_growth_per_year: float = 0.0
        self.minimum_growth_per_month: float = 0.0
        self.fraction_available_in_month: float = 0.0

    def initialize(self, parameters) -> None:
        """Initialise using today's parameters (for a normal simulation)."""
        self.minimum = Utils.to_euro_amount(
            Utils.to_usable_double(parameters.cost_to_live_in_month_minimum, 0.0)
        )
        self.minimum_per_dependant_person = Utils.to_euro_amount(
            Utils.to_usable_double(parameters.cost_to_live_in_month_minimum_per_dependant_person, 0.0)
        )
        self.amount_minimum = 0.0
        self.amount = 0.0
        self.minimum_growth_per_year = Utils.to_usable_double(
            parameters.cost_to_live_in_month_minimum_growth_per_year, 0.0
        )
        self.minimum_growth_per_month = Utils.year_to_month(self.minimum_growth_per_year)
        self.fraction_available_in_month = 0.0

    def initialize_acquired(self, input_data, parameters) -> None:
        """
        Initialise as if we are at the person's age-of-start rather than today.
        We roll back the minimum cost-to-live in time.
        """
        date_of_birth = input_data.personalia.dat_of_birth
        age_in_months = Utils.calculate_age_in_months_at(date_of_birth, Utils.get_date_of_today())
        age_of_start = Utils.to_usable_integer(parameters.age_of_start, 0)
        self.initialize(parameters)

        # Roll back in time
        months_to_roll_back = age_in_months - age_of_start * 12
        for _ in range(months_to_roll_back):
            if self.minimum > 0.0000001:
                self.minimum = self.minimum / (1.0 + self.minimum_growth_per_month)
                self.minimum = Utils.to_euro_amount(self.minimum)
            if self.minimum_per_dependant_person > 0.0000001:
                self.minimum_per_dependant_person = (
                    self.minimum_per_dependant_person / (1.0 + self.minimum_growth_per_month)
                )
                self.minimum_per_dependant_person = Utils.to_euro_amount(
                    self.minimum_per_dependant_person
                )

    def move_to_next_month(
        self, total_income: float, simulator_life_of_person, do_minimum_update: bool
    ) -> None:
        """Advance cost-to-live by one month."""
        self.fraction_available_in_month = self._calculate_fraction_available(
            total_income, simulator_life_of_person
        )

        if do_minimum_update:
            if self.minimum > 0.0000001:
                amount_to_add = Utils.to_euro_amount(self.minimum * self.minimum_growth_per_month)
                self.minimum += amount_to_add
            if self.minimum_per_dependant_person > 0.0000001:
                amount_to_add = Utils.to_euro_amount(
                    self.minimum_per_dependant_person * self.minimum_growth_per_month
                )
                self.minimum_per_dependant_person += amount_to_add

        # step 1a: minimum amount based on household size
        self.amount_minimum = (
            self.minimum
            + simulator_life_of_person.number_of_dependants * self.minimum_per_dependant_person
        )
        # step 1b: amount based on personal situation (fraction of income consumed)
        self.amount = Utils.to_euro_amount(total_income * (1.0 - self.fraction_available_in_month))
        # step 2: take the higher of the two
        self.amount = max(self.amount, self.amount_minimum)

    def _calculate_fraction_available(
        self, total_income: float, simulator_life_of_person
    ) -> float:
        """
        Empirical sigmoid that gives the fraction of income left over after
        basic living expenses, parameterised by age and income level.
        Fitted curve from mycurvefit.com.
        """
        age_in_years = getattr(
            simulator_life_of_person,
            "age_in_years_decimal",
            simulator_life_of_person.age_in_years,
        )
        d = 0.00005231186 + (0.0002439659 - 0.00005231186) / (
            1.0 + (age_in_years / 38.29575) ** 7.300792
        )
        d = Utils.round_value(d, 8)
        fraction_available = math.exp(-d * (total_income - 2000.0))
        fraction_available = max(fraction_available, 0.0)
        fraction_available = min(fraction_available, 1.0)
        return fraction_available
