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
        self.age_of_retirement_in_months: int = 0
        self.age_of_death_in_months: int = 0
        # Changes each period
        self.age_in_months: int = 0
        self.age_in_years: int = 0
        self.age_in_years_decimal: float = 0.0
        self.number_of_dependants: int = 0
        # Dependant events are supplied by the caller as a sorted list.
        # Each entry is {"age": int, "count": int}. When the simulation reaches
        # the listed age, number_of_dependants is updated to the listed count.
        # An empty list means the initial number_of_dependants stays constant
        # throughout the simulation (no automatic rules applied).
        self.dependant_events: List[dict] = []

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
        self.age_in_years_decimal = Utils.map_age_in_months_to_decimal_years(self.age_in_months)
        self.age_of_start = parameters.age_of_start
        self.age_of_retirement = parameters.age_of_retirement
        self.age_of_retirement_in_months = self.age_of_retirement * 12
        self.age_of_death_in_months = self._get_expected_age_of_death_in_months(
            self.age_in_months, self.age_in_years, self.gender, parameters
        )
        self.age_of_death = max(
            self.age_in_years,
            Utils.map_age_in_months_to_age_in_years(self.age_of_death_in_months),
        )
        self.number_of_dependants = Utils.to_usable_integer(
            input_data.personalia.number_of_dependants, 0
        )
        # Load and sort the dependant event list; last-write-wins on duplicate ages.
        # getattr with [] default ensures backward compatibility with input objects
        # built before dependant_events was introduced.
        raw_events = getattr(input_data.personalia, "dependant_events", []) or []
        # Validate and sort; silently skip any malformed entries.
        valid_events = []
        for ev in raw_events:
            if isinstance(ev, dict) and "age" in ev and "count" in ev:
                try:
                    valid_events.append({"age": int(ev["age"]), "count": int(ev["count"])})
                except (TypeError, ValueError):
                    pass
        self.dependant_events = sorted(valid_events, key=lambda e: e["age"])

    def initialize_for_acquired_calculation(self, input_data, parameters) -> None:
        """Initialise and then roll the age back to age_of_start for the 'acquired' run."""
        self.initialize(input_data, parameters)
        self.age_in_months = self.age_of_start * 12
        self.age_in_years = Utils.map_age_in_months_to_age_in_years(self.age_in_months)
        self.age_in_years_decimal = Utils.map_age_in_months_to_decimal_years(self.age_in_months)

    # ------------------------------------------------------------------ #
    # Monthly step
    # ------------------------------------------------------------------ #

    def move_to_next_month(self) -> None:
        self.age_in_months += 1
        self.age_in_years = Utils.map_age_in_months_to_age_in_years(self.age_in_months)
        self.age_in_years_decimal = Utils.map_age_in_months_to_decimal_years(self.age_in_months)

        # Advance the dependant timeline using the client-supplied event list.
        # Sorting is guaranteed at initialise time. Iterating the full list handles
        # the rare case of duplicate-age entries by keeping the last listed value —
        # consistent with last-write-wins semantics.
        #
        # Note: no automatic dependant rule is applied. The former hard-coded rule
        # (any person with 0 dependants was given 1 at age 30) has been removed.
        # Pass dependantEvents:[{age:30, count:1}] in the API request to reproduce
        # that behaviour explicitly.
        for event in self.dependant_events:
            if self.age_in_years == event["age"]:
                self.number_of_dependants = event["count"]

    # ------------------------------------------------------------------ #
    # State queries
    # ------------------------------------------------------------------ #

    def has_retired(self) -> bool:
        return self.age_in_months >= self.age_of_retirement_in_months

    def has_retired_for_how_many_years(self) -> int:
        """0 means the person retired this year."""
        return self.age_in_years - self.age_of_retirement

    def has_retired_for_how_many_months(self) -> int:
        """0 means the person retired this month."""
        return self.age_in_months - self.age_of_retirement * 12

    def has_died(self) -> bool:
        return self.age_in_months >= self.age_of_death_in_months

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
        # M17 fix: the original check was has_started_working_for_how_many_years() == 0,
        # which is true for all 12 months of the first working year, producing 12
        # consecutive StartedWorking events.  The correct check is whether the person
        # started working THIS month specifically (months-since-start == 0), which fires
        # exactly once — on the first month of work.
        if self.has_started_working() and self.age_in_months - self.age_of_start * 12 == 0:
            events.append("StartedWorking")
        # M17-equivalent fix for Retirement and Death:
        # has_retired_for_how_many_years() == 0 is true for all 12 months of
        # the first retirement year, producing up to 12 consecutive Retirement
        # snapshots.  The correct check is whether the person retired THIS month
        # specifically (months-since-retirement == 0), which fires exactly once.
        # Same logic applies to Death.
        if self.has_retired_for_how_many_months() == 0:
            events.append("Retirement")
        if self.has_died_for_how_many_months() == 0:
            events.append("Death")
        return events

    # ------------------------------------------------------------------ #
    # Private helpers
    # ------------------------------------------------------------------ #

    def _get_expected_age_of_death_in_months(
        self, age_in_months: int, age_in_years: int, gender: str, parameters
    ) -> int:
        if age_in_years < 0:
            age_in_years = 0
        parameters_age = parameters.search_age_using_age_in_years(age_in_years)
        # S18 fix: search_age_using_age_in_years can return None when the
        # parameters age_list is empty or does not cover the client's age (e.g.
        # a country file whose list starts at 25 and a client aged 24 slips
        # through validation).  Guard with an explicit ValueError rather than
        # letting the next attribute access crash with an opaque AttributeError.
        if parameters_age is None:
            raise ValueError(
                f"_get_expected_age_of_death_in_months: no life-expectancy entry found "
                f"for age_in_years={age_in_years}.  Check that the country parameters "
                f"file's AgeList covers this age."
            )
        gender_upper = (gender or "").upper()
        if gender_upper == "MALE":
            life_expectancy = parameters_age.life_expectancy_male
        elif gender_upper == "FEMALE":
            life_expectancy = parameters_age.life_expectancy_female
        else:
            life_expectancy = parameters_age.life_expectancy
        life_expectancy = max(life_expectancy, 0.000001)
        remaining_months = max(1, int(round(float(life_expectancy) * 12.0)))
        return age_in_months + remaining_months