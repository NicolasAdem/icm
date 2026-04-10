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

    Country-calibration note
    ------------------------
    _calculate_fraction_available() uses a sigmoid that is anchored at a
    reference income level (self._income_reference).  The default of €2 000/month
    was fitted against Belgian household data.  Countries with structurally
    different income scales (NO, CH, LU, DK, GB) should override this via
    CostToLiveIncomeReference in their country JSON file so the sigmoid evaluates
    in the correct region of its curve.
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
        # C1: country-calibrated income anchor for the savings-fraction sigmoid.
        # Default 2000.0 (Belgian minimum-wage reference, 2024).
        # Override via CostToLiveIncomeReference in the country JSON.
        self._income_reference: float = 2000.0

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
        # S20 fix: load country-specific income anchor (falls back to 2000.0 if absent)
        # and emit a warning when the default is used for a non-BE country.
        # Countries with structurally higher income levels (NO, CH, LU, DK, GB, SE)
        # must set CostToLiveIncomeReference in their country JSON; without it the
        # sigmoid evaluates in the wrong region and overstates the savings fraction.
        override = getattr(parameters, "cost_to_live_income_reference", None)
        if override is not None:
            self._income_reference = Utils.to_usable_double(override, 2000.0)
        else:
            self._income_reference = 2000.0
            country_code = getattr(parameters, "country_code", "BE")
            if (country_code or "BE").upper() != "BE":
                import warnings
                warnings.warn(
                    f"SimulatorCostToLive: CostToLiveIncomeReference not set for country "
                    f"'{country_code}'.  Falling back to Belgian default of €2,000/month. "
                    f"For countries with higher structural income levels this will overstate "
                    f"the available savings fraction.  Add CostToLiveIncomeReference to the "
                    f"country parameters file to suppress this warning.",
                    stacklevel=3,
                )

    def initialize_acquired(self, input_data, parameters) -> None:
        """
        Initialise as if we are at the person's age-of-start rather than today.
        We roll back the minimum cost-to-live in time.

        initialize() is called first, which also sets self._income_reference from
        the parameters object, so the sigmoid anchor is correct for the back-cast.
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
        """Advance cost-to-live by one month.

        Parameters
        ----------
        total_income : float
            Combined professional + other income this month.
        simulator_life_of_person :
            Provides age and household-size information.
        do_minimum_update : bool
            When True the minimum threshold is grown by one month's inflation.
            Set to False during the acquired (back-cast) pass: the threshold is
            already rolled back to age-of-start by initialize_acquired(), so it
            must not grow forward again during that pass.
            The caller (SimulatorFinancesOfPerson.move_to_next_month) passes its
            own ``do_income_update`` flag here because the two flags are always
            identical — both govern whether the current simulation step is a live
            forward step or a back-cast replay step.
        """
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

        The income anchor ``self._income_reference`` is the monthly gross income
        at which the sigmoid is centred.  It defaults to €2 000 (Belgian
        minimum-wage reference, 2024) and should be overridden per country via
        ``CostToLiveIncomeReference`` in the country JSON.  Countries with higher
        structural income levels (NO, CH, LU, DK, GB) need a higher anchor so
        the sigmoid evaluates in the correct region of its curve; without the
        override those clients would be assigned an inflated cost-to-live fraction.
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
        fraction_available = math.exp(-d * (total_income - self._income_reference))
        fraction_available = max(fraction_available, 0.0)
        fraction_available = min(fraction_available, 1.0)
        return fraction_available