import datetime
import json
import os
import random

from enum import Enum
from typing import Any
from utilities import calculate_age_in_months, calculate_age_in_years, map_to_number_in_months

# ----------------------------------------------------------------------------------------------------
# globals
# ----------------------------------------------------------------------------------------------------

g_parameters_cost_of_life: dict = {}
g_parameters_person: dict = {}

# ----------------------------------------------------------------------------------------------------
# enumerations
# ----------------------------------------------------------------------------------------------------

class GenderPerson(str, Enum):

    MALE = 'MALE'
    FEMALE = 'FEMALE'
    OTHER = 'OTHER'

class TypeOfPerson(str, Enum):

    PARENT = 'PARENT'
    CHILD = 'CHILD'
    OTHER = 'OTHER'

class TypeOfFamily(str, Enum):

    FOREVER_SINGLE = 'foreverSingle'
    JUST_THE_TWO_OF_US = 'justTheTwoOfUs'
    SINGLE_PARENT = 'singleParent'
    PERFECT_FAMILY = 'perfectFamily'
    THE_MORE_THE_MERRIER = 'theMoreTheMerrier'

class FamilyEvents(str, Enum):

    BIRTH_OF_CHILD = 'BIRTH_OF_CHILD'
    CHILD_GOES_TO_LIVE_ALONE = 'CHILD_GOES_TO_LIVE_ALONE'
    DEATH = 'DEATH'

# ----------------------------------------------------------------------------------------------------
# classes
# ----------------------------------------------------------------------------------------------------

class PersonError(Exception):

    def __init__(self, contents: Any) -> None:
        self.contents = contents

    def extract_contents(self) -> Any:
        return self.contents

class Person:

    name: str
    gender: GenderPerson
    type_of_person: TypeOfPerson
    date_of_birth: datetime.date
    age_in_months: int
    age_in_months_of_death: int
    weight: float
    has_gone_to_live_alone: bool
    has_died: bool

    def __init__(self, name: str, gender: GenderPerson, type_of_person: TypeOfPerson, date_of_birth: datetime.date, weight: float) -> None:
        self.name = name
        self.gender = gender
        self.type_of_person = type_of_person
        self.date_of_birth = date_of_birth
        self.age_in_months = calculate_age_in_months(self.date_of_birth)
        # BUGFIX (2026-06): the lifeExpectancy table holds the REMAINING life expectancy
        # at each age (e.g. at age 21 a male has ~59.7 years LEFT, total ~80.7).
        # The previous code used the table value directly as the absolute age of death,
        # which killed anyone not born today far too early (a 21-year-old died at 59.7).
        # Correct: age of death = current age + remaining life expectancy.
        # For a newborn (age_in_months == 0) this reduces to the old behaviour.
        self.age_in_months_of_death = self.age_in_months + map_to_number_in_months(calculate_age_of_death(calculate_age_in_years(self.date_of_birth), self.gender))
        self.weight = weight
        self.has_gone_to_live_alone = False
        self.has_died = False

    def __str__(self):
        s: str = 'Person(' + self.name.__str__() + ',' + self.type_of_person.__str__() + ',' +  self.age_in_months.__str__() + ',' +  self.weight.__str__() + ')'
        return s

    def move_to_next_month(self) -> None:
        self.age_in_months += 1

class Family:

    index_of_month: int
    main_person: Person
    other_persons: list[Person]
    events_of_month: list[FamilyEvents]
    type_of_family: TypeOfFamily

    def __init__(self) -> None:
        self.index_of_month = 0
        # self.main_person = Person()
        self.other_persons = []
        self.events_of_month = []

    def __str__(self):
        s: str = 'Family(' + self.main_person.__str__()
        for other_person in self.other_persons:
            s = s + ',' + other_person.__str__()
        s = s + ',' + ''.join(self.events_of_month) + ')'
        return s

    def initialize_from_request(self) -> None:
        # self.main_person = Person(GenderPerson.MALE, TypeOfPerson.PARENT, datetime.date(year=1980, month=1, day=1), 1.0)
        # self.other_persons.append(Person(GenderPerson.MALE, TypeOfPerson.CHILD, datetime.date(year=2010, month=5, day=15), 1.0))
        # self.other_persons.append(Person(GenderPerson.MALE, TypeOfPerson.CHILD, datetime.date(year=2012, month=5, day=15), 0.8))
        # self.type_of_family = TypeOfFamily.PERFECT_FAMILY
        # ---
        # self.main_person = Person('Main', GenderPerson.MALE, TypeOfPerson.PARENT, datetime.date(year=2005, month=1, day=1), 1.0)
        # self.other_persons.append(Person('Partner', GenderPerson.FEMALE, TypeOfPerson.PARENT, datetime.date(year=2006, month=5, day=15), 1.0))
        # self.type_of_family = TypeOfFamily.PERFECT_FAMILY
        # ---
        # self.main_person = Person('Main', GenderPerson.MALE, TypeOfPerson.PARENT, datetime.date(year=2005, month=1, day=1), 1.0)
        # self.other_persons.append(Person('Partner', GenderPerson.FEMALE, TypeOfPerson.PARENT, datetime.date(year=2006, month=5, day=15), 1.0))
        # self.type_of_family = TypeOfFamily.THE_MORE_THE_MERRIER
        # ---
        self.main_person = Person('Main', GenderPerson.MALE, TypeOfPerson.PARENT, datetime.date(year=2005, month=1, day=1), 1.0)
        self.type_of_family = TypeOfFamily.SINGLE_PARENT

    def move_to_next_month(self) -> None:
        self.index_of_month += 1
        self.events_of_month = []
        # step: move age
        self.main_person.move_to_next_month()
        for other_person in self.other_persons:
            other_person.move_to_next_month()
        # step: new children?
        if 'numberOfChildren' in g_parameters_person['typeOfFamily'][self.type_of_family].keys():
            if g_parameters_person['typeOfFamily'][self.type_of_family]['numberOfChildren'] > 0:
                number_of_children_in_family: int = self.calculate_number_of_children()
                if number_of_children_in_family == 0:
                    if self.main_person.age_in_months == g_parameters_person['typeOfFamily'][self.type_of_family]['ageInMonthsOfHavingFirstChild']:
                        self.add_new_child(
                            name='Child'+str(number_of_children_in_family+1),
                            gender=get_gender_at_random(),
                            date_of_birth=datetime.date.today(),
                            weight=1. / self.calculate_number_of_parents_living_in_family())
                        self.events_of_month.append(FamilyEvents.BIRTH_OF_CHILD)
                elif number_of_children_in_family < g_parameters_person['typeOfFamily'][self.type_of_family]['numberOfChildren']:
                    if self.calculate_number_of_months_since_last_child_was_born() >= g_parameters_person['typeOfFamily'][self.type_of_family]['timeInMonthsBetweenChildren']:
                        self.add_new_child(
                            name='Child' + str(number_of_children_in_family + 1),
                            gender=get_gender_at_random(),
                            date_of_birth=datetime.date.today(),
                            weight=1. / self.calculate_number_of_parents_living_in_family())
                        self.events_of_month.append(FamilyEvents.BIRTH_OF_CHILD)
        # step: child goes to live alone?
        if self.calculate_number_of_children_living_in_family() > 0:
            for child in [person for person in self.other_persons if person.type_of_person == TypeOfPerson.CHILD]:
                if child.age_in_months == g_parameters_person['typeOfFamily'][self.type_of_family]['ageInMonthsOfChildLivingAlone']:
                    child.weight = 0.
                    child.has_gone_to_live_alone = True
                    self.events_of_month.append(FamilyEvents.CHILD_GOES_TO_LIVE_ALONE)
        # step: someone dies?
        for person in [person for person in [self.main_person] + self.other_persons if person.age_in_months == person.age_in_months_of_death]:
            person.weight = 0.
            person.has_died = True
            self.events_of_month.append(FamilyEvents.DEATH)

    def add_new_child(self, name: str, gender: GenderPerson, date_of_birth: datetime.date, weight: float = 1.) -> None:
        self.other_persons.append(Person(name, gender, TypeOfPerson.CHILD, date_of_birth, weight))

    def remove_child(self, name: str) -> None:
        self.other_persons = [person for person in self.other_persons if person.name != name]

    def calculate_number_of_persons_living_in_family(self) -> int:
        return 1 + self.calculate_number_of_children_living_in_family()

    def calculate_number_of_persons_living_in_family_weighted(self) -> float:
        return self.main_person.weight + self.calculate_number_of_children_living_in_family_weighted()

    def calculate_number_of_parents_living_in_family(self) -> int:
        return 1 + len([person.weight for person in self.other_persons if person.type_of_person == TypeOfPerson.PARENT and person.has_gone_to_live_alone == False and person.has_died == False])

    def calculate_number_of_children(self) -> int:
        return len([person.weight for person in self.other_persons if person.type_of_person == TypeOfPerson.CHILD])

    def calculate_number_of_children_living_in_family(self) -> int:
        return len([person.weight for person in self.other_persons if person.type_of_person == TypeOfPerson.CHILD and person.has_gone_to_live_alone == False and person.has_died == False])

    def calculate_number_of_children_living_in_family_weighted(self) -> float:
        return sum([person.weight for person in self.other_persons if person.type_of_person == TypeOfPerson.CHILD and person.has_gone_to_live_alone == False and person.has_died == False])

    def calculate_number_of_months_since_last_child_was_born(self) -> int:
        return min([person.age_in_months for person in self.other_persons if person.type_of_person == TypeOfPerson.CHILD])

# ----------------------------------------------------------------------------------------------------
# routines
# ----------------------------------------------------------------------------------------------------

def load_parameters_person():
    with open('person.json') as json_file:
        global g_parameters_person
        g_parameters_person = json.load(json_file)
        validate_parameters_person()

def validate_parameters_person():
    global g_parameters_person
    if g_parameters_person is None:
        raise PersonError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_person()'], 'msg': ['parameters are missing']})
    if len(g_parameters_person) < 1:
        raise PersonError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_person()'], 'msg': ['parameters are empty']})
    if 'lifeExpectancy' not in g_parameters_person.keys():
        raise PersonError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_person()'], 'msg': ['expecting key "lifeExpectancy"']})
    if len(g_parameters_person['lifeExpectancy']) < 1:
        raise PersonError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_person()'], 'msg': ['expecting at least one item in "lifeExpectancy"']})
    for life_expectancy in g_parameters_person['lifeExpectancy']:
        if 'male' not in g_parameters_person['lifeExpectancy'][life_expectancy].keys():
            raise PersonError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_person()'], 'msg': ['expecting key "male" in each item of "lifeExpectancy"']})
        if 'female' not in g_parameters_person['lifeExpectancy'][life_expectancy].keys():
            raise PersonError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_person()'], 'msg': ['expecting key "female" in each item of "lifeExpectancy"']})
        if 'other' not in g_parameters_person['lifeExpectancy'][life_expectancy].keys():
            raise PersonError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_person()'], 'msg': ['expecting key "other" in each item of "lifeExpectancy"']})
    if 'typeOfFamily' in g_parameters_person.keys():
        for key in g_parameters_person['typeOfFamily']:
            if 'numberOfChildren' not in g_parameters_person['typeOfFamily'][key].keys():
                raise PersonError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_person()'], 'msg': ['expecting key "numberOfChildren" in each item of "typeOfFamily"']})
            if 'numberOfPets' not in g_parameters_person['typeOfFamily'][key].keys():
                raise PersonError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_person()'], 'msg': ['expecting key "numberOfPets" in each item of "typeOfFamily"']})
            if g_parameters_person['typeOfFamily'][key]['numberOfChildren'] > 0:
                if 'ageInMonthsOfHavingFirstChild' not in g_parameters_person['typeOfFamily'][key].keys():
                    raise PersonError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_person()'], 'msg': ['expecting key "ageInMonthsOfHavingFirstChild" in each item of "typeOfFamily" if "numberOfChildren" > 0']})
                if 'ageInMonthsOfChildLivingAlone' not in g_parameters_person['typeOfFamily'][key].keys():
                    raise PersonError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_person()'], 'msg': ['expecting key "ageInMonthsOfChildLivingAlone" in each item of "typeOfFamily" if "numberOfChildren" > 0']})
            if g_parameters_person['typeOfFamily'][key]['numberOfChildren'] > 1:
                if 'timeInMonthsBetweenChildren' not in g_parameters_person['typeOfFamily'][key].keys():
                    raise PersonError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_person()'], 'msg': ['expecting key "timeInMonthsBetweenChildren" in each item of "typeOfFamily" if "numberOfChildren" > 0']})

def calculate_age_of_death(age_in_years: int, gender: GenderPerson) -> float:
    if str(age_in_years) in g_parameters_person['lifeExpectancy']:
        return g_parameters_person['lifeExpectancy'][str(age_in_years)][gender.value.lower()]
    return 0.

def get_gender_at_random() -> GenderPerson:
    if random.randint(1, 2) == 1:
        return GenderPerson.MALE
    else:
        return GenderPerson.FEMALE

# ----------------------------------------------------------------------------------------------------
# tests
# ----------------------------------------------------------------------------------------------------

# ----------------------------------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------------------------------

def main() -> None:
    pass

if __name__ == '__main__':
    main()