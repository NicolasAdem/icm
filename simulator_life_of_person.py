"""
simulator_life_of_person.py
Converted from SimulatorLifeOfPerson.java
"""

from datetime import date
from typing import List
from model.utils import Utils


class SimulatorLifeOfPerson:
    """
    Tracks the biographical state of a person (age, retirement, death, dependants)
    as it evolves month by month during a simulation.
    """

    def __init__(self):
        # Fixed for all periods
        self.gender: str | None = None
        self.date_of_birth: date | None = None
        self.age_of_start: int = 0
        self.age_of_retirement: int = 0
        self.age_of_death: int = 0
        # Changes each period
        self.age_in_months: int = 0
        self.age_in_years: int = 0
        self.number_of_dependants: int = 0

    # ------------------------------------------------------------------ #
    # Initialisation
    # ------------------------------------------------------------------ #

    def initialize(self, input_data, parameters) -> None:
        self.gender = Utils.to_usable_string(input_data.personalia.gender, "X")
        self.date_of_birth = input_data.personalia.dat_of_birth
        if self.date_of_birth is None:
            raise ValueError("InputPersonalia.dat_of_birth is required but was not set.")
        self.age_in_months = Utils.calculate_age_in_months_at(
            self.date_of_birth, Utils.get_date_of_today()
        )
        self.age_in_years = Utils.map_age_in_months_to_age_in_years(self.age_in_months)
        self.age_of_start = parameters.age_of_start
        self.age_of_retirement = parameters.age_of_retirement
        self.age_of_death = self._get_expected_age_of_death(
            self.age_in_years, self.gender, parameters
        )
        self.number_of_dependants = Utils.to_usable_integer(
            input_data.personalia.number_of_dependants, 0
        )

    def initialize_for_acquired_calculation(self, input_data, parameters) -> None:
        """Initialise and then roll the age back to age_of_start for the 'acquired' run."""
        self.initialize(input_data, parameters)
        self.age_in_months = self.age_of_start * 12
        self.age_in_years = Utils.map_age_in_months_to_age_in_years(self.age_in_months)

    # ------------------------------------------------------------------ #
    # Monthly step
    # ------------------------------------------------------------------ #

    def move_to_next_month(self) -> None:
        self.age_in_months += 1
        self.age_in_years = Utils.map_age_in_months_to_age_in_years(self.age_in_months)
        # Simplified dependant model (mirrors Java original):
        # If the person has NO dependants and turns 30 during the simulation,
        # they automatically acquire 1 dependant.  This affects cost-to-live.
        #
        # Known limitation (reported, medium priority):
        # - Does not apply if the person is already past age 30 at simulation start.
        # - Cannot model multiple children, different ages, or children leaving the home.
        # - For a person starting the simulation before age 30 with 0 dependants,
        #   1 dependant will always be added at 30 regardless of user intent.
        # Future improvement: accept child_birth_years as an explicit input parameter.
        if self.number_of_dependants == 0 and self.age_in_years == 30:
            self.number_of_dependants = 1

    # ------------------------------------------------------------------ #
    # State queries
    # ------------------------------------------------------------------ #

    def has_retired(self) -> bool:
        return self.age_in_years >= self.age_of_retirement

    def has_retired_for_how_many_years(self) -> int:
        """0 means the person retired this year."""
        return self.age_in_years - self.age_of_retirement

    def has_retired_for_how_many_months(self) -> int:
        """0 means the person retired this month."""
        return self.age_in_months - self.age_of_retirement * 12

    def has_died(self) -> bool:
        return self.age_in_years >= self.age_of_death

    def has_died_for_how_many_years(self) -> int:
        return self.age_in_years - self.age_of_death

    def has_died_for_how_many_months(self) -> int:
        return self.age_in_months - self.age_of_death * 12

    def has_started_working(self) -> bool:
        return self.age_in_years >= self.age_of_start

    def has_started_working_for_how_many_years(self) -> int:
        return self.age_in_years - self.age_of_start

    def has_reached_age_of_today(self) -> bool:
        if self.date_of_birth is None:
            return False
        return self.age_in_months >= Utils.calculate_age_in_months_at(
            self.date_of_birth, Utils.get_date_of_today()
        )

    def has_anniversary_in_month(self) -> bool:
        return self.age_in_months % 12 == 0

    def get_events_that_have_occurred_in_month(self) -> List[str]:
        events = []
        # Checks whether the person started working THIS year (years-since-start == 0).
        # NOTE: The Java original had a copy-paste error here, calling
        # has_died_for_how_many_years() == 0 instead of the correct check below.
        # That bug has been corrected in this Python translation.
        if self.has_started_working_for_how_many_years() == 0:
            events.append("StartedWorking")
        if self.has_retired_for_how_many_years() == 0:
            events.append("Retirement")
        if self.has_died_for_how_many_years() == 0:
            events.append("Death")
        return events

    # ------------------------------------------------------------------ #
    # Private helpers
    # ------------------------------------------------------------------ #

    def _get_expected_age_of_death(self, age: int, gender: str, parameters) -> int:
        if age < 0:
            age = 0
        parameters_age = parameters.search_age_using_age_in_years(age)
        gender_upper = (gender or "").upper()
        if gender_upper == "MALE":
            life_expectancy = parameters_age.life_expectancy_male
        elif gender_upper == "FEMALE":
            life_expectancy = parameters_age.life_expectancy_female
        else:
            life_expectancy = parameters_age.life_expectancy
        life_expectancy = max(life_expectancy, 0.000001)
        return age + int(life_expectancy)  # only full years