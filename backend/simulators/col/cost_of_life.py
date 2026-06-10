import json
import os

from typing import Any
from income import Income
from person import Family
from utilities import to_euro_amount, to_rounded_float, map_rate_per_year_rate_per_period, NUMBER_OF_DIGITS_FOR_FLOAT

# ----------------------------------------------------------------------------------------------------
# globals
# ----------------------------------------------------------------------------------------------------

g_parameters_cost_of_life: dict = {}

# ----------------------------------------------------------------------------------------------------
# classes
# ----------------------------------------------------------------------------------------------------

class CostOfLifeError(Exception):

    def __init__(self, contents: Any) -> None:
        self.contents = contents

    def extract_contents(self) -> Any:
        return self.contents

class CostOfLifeAspect:

    id: str
    weight: float
    family_minimum: float
    family_add_on_if_complexity_is_max: float
    family_add_on_if_luxury_is_max: float
    person_minimum: float
    person_add_on_if_complexity_is_max: float
    person_add_on_if_luxury_is_max: float
    person_age_in_months_min: int
    person_age_in_months_max: int
    expenses_family: float
    expenses_persons: float
    expenses: float

    def __init__(self) -> None:
        self.person_age_in_months_min = 0
        self.person_age_in_months_max = 120 * 12
        self.expenses_family = 0.
        self.expenses_persons = 0.
        self.expenses = 0.

    def __str__(self):
        s: str = 'Aspect(' + self.id.__str__() + ',' + self.expenses_family.__str__() + ',' + self.expenses_persons.__str__() + ',' + self.expenses.__str__() + ')'
        return s

    def initialize_from_parameters(self, aspect: str):
        global g_parameters_cost_of_life
        self.id = aspect
        self.weight = g_parameters_cost_of_life['aspects'][aspect]['weight']
        self.family_minimum = g_parameters_cost_of_life['aspects'][aspect]['familyMinimum']
        self.family_add_on_if_complexity_is_max = g_parameters_cost_of_life['aspects'][aspect]['familyAddOnIfComplexityIsMax']
        self.family_add_on_if_luxury_is_max = g_parameters_cost_of_life['aspects'][aspect]['familyAddOnIfLuxuryIsMax']
        self.person_minimum = g_parameters_cost_of_life['aspects'][aspect]['personMinimum']
        self.person_add_on_if_complexity_is_max = g_parameters_cost_of_life['aspects'][aspect]['personParameterIfComplexityIsMax']
        self.person_add_on_if_luxury_is_max = g_parameters_cost_of_life['aspects'][aspect]['personParameterIfLuxuryIsMax']
        if 'personAgeInMonthsMin' in g_parameters_cost_of_life['aspects'][aspect].keys():
            self.person_age_in_months_min = g_parameters_cost_of_life['aspects'][aspect]['personAgeInMonthsMin']
        if 'personAgeInMonthsMax' in g_parameters_cost_of_life['aspects'][aspect].keys():
            self.person_age_in_months_max = g_parameters_cost_of_life['aspects'][aspect]['personAgeInMonthsMax']

    def adjust_for_inflation(self, rate_per_month: float):
        self.family_minimum = to_euro_amount(self.family_minimum * (1. + rate_per_month))
        self.family_add_on_if_complexity_is_max = to_euro_amount(self.family_add_on_if_complexity_is_max * (1. + rate_per_month))
        self.person_minimum = to_euro_amount(self.person_minimum * (1. + rate_per_month))
        self.person_add_on_if_complexity_is_max = to_euro_amount(self.person_add_on_if_complexity_is_max * (1. + rate_per_month))

    def calculate_expenses(self, family: Family, complexity: float, luxury: float) -> float:
        self.expenses_family = to_euro_amount(self.family_minimum + to_euro_amount(complexity * self.family_add_on_if_complexity_is_max))
        self.expenses_family = to_euro_amount(self.expenses_family * (1. + luxury * self.family_add_on_if_luxury_is_max))
        self.expenses_persons = 0.
        for person_in_family in [family.main_person] + family.other_persons:
            if self.person_age_in_months_min <= person_in_family.age_in_months <= self.person_age_in_months_max:
                expenses_person: float = to_euro_amount(self.person_minimum + to_euro_amount(complexity * self.person_add_on_if_complexity_is_max))
                expenses_person = to_euro_amount(expenses_person * (1. + luxury * self.person_add_on_if_luxury_is_max))
                expenses_person = to_euro_amount(expenses_person * person_in_family.weight)
                self.expenses_persons = to_euro_amount(self.expenses_persons + expenses_person)
        self.expenses = to_euro_amount(self.expenses_family + self.expenses_persons)
        self.expenses = to_euro_amount(self.weight * self.expenses)
        return self.expenses

class CostOfLifeThresholds:

    fraction_of_income_max: float | None = None
    fraction_of_income_min: float | None = None
    amount_max: float | None = None
    amount_min: float | None = None

    def initialize_from_parameters(self) -> None:
        global g_parameters_cost_of_life
        if 'thresholds' in g_parameters_cost_of_life.keys():
            if 'fraction_of_income_max' in g_parameters_cost_of_life['thresholds'].keys():
                self.fraction_of_income_max = g_parameters_cost_of_life['thresholds']['fraction_of_income_max']
            if 'fraction_of_income_min' in g_parameters_cost_of_life['thresholds'].keys():
                self.fraction_of_income_min = g_parameters_cost_of_life['thresholds']['fraction_of_income_min']
            if 'amount_max' in g_parameters_cost_of_life['thresholds'].keys():
                self.amount_max = g_parameters_cost_of_life['thresholds']['amount_max']
            if 'amount_min' in g_parameters_cost_of_life['thresholds'].keys():
                self.amount_min = g_parameters_cost_of_life['thresholds']['amount_min']

    def adjust_for_inflation(self, rate_per_month: float) -> None:
        if self.amount_max is not None:
            self.amount_max = to_euro_amount(self.amount_max * (1. + rate_per_month))
        if self.amount_min is not None:
            self.amount_min = to_euro_amount(self.amount_min * (1. + rate_per_month))

    def apply(self, expenses: float, income: float) -> float:
        if self.fraction_of_income_max is not None:
            expenses = min(expenses, self.fraction_of_income_max * income)
        if self.fraction_of_income_min is not None:
            expenses = max(expenses, self.fraction_of_income_min * income)
        if self.amount_max is not None:
            expenses = min(expenses, self.amount_max)
        if self.amount_min is not None:
            expenses = max(expenses, self.amount_min)
        return to_euro_amount(expenses)

class CostOfLife:

    index_of_month: int
    complexity: float|None
    luxury: float|None
    aspects: list[CostOfLifeAspect]
    expenses: float
    thresholds: CostOfLifeThresholds

    def __init__(self) -> None:
        self.index_of_month = 0
        self.complexity = None
        self.luxury = None
        self.aspects = []
        self.expenses = 0.
        self.thresholds = CostOfLifeThresholds()

    def __str__(self):
        s: str = 'CostOfLife('
        # s = s + self.complexity.__str__()
        # s = s + ',' + self.luxury.__str__()
        for aspect in self.aspects:
            s = s + ',' + aspect.__str__()
        s = s + ',' + self.expenses.__str__() + ')'
        return s

    def initialize_from_parameters(self) -> None:
        global g_parameters_cost_of_life
        for aspect in g_parameters_cost_of_life['aspects']:
            cost_of_life_aspect: CostOfLifeAspect = CostOfLifeAspect()
            cost_of_life_aspect.initialize_from_parameters(aspect)
            self.aspects.append(cost_of_life_aspect)
        self.thresholds.initialize_from_parameters()

    def move_to_next_month(self, income: Income, family: Family):
        self.index_of_month += 1
        # step: prepare
        self.complexity = calculate_complexity(income, family)
        self.luxury = calculate_luxury(income, family)
        # step: apply inflation
        rate_per_month: float = to_rounded_float(map_rate_per_year_rate_per_period(get_inflation_rate_per_year(self.index_of_month), 12), NUMBER_OF_DIGITS_FOR_FLOAT)
        for aspect in self.aspects:
            aspect.adjust_for_inflation(rate_per_month)
        self.thresholds.adjust_for_inflation(rate_per_month)
        # step: calculate expenses
        expenses: float = 0.
        for aspect in self.aspects:
            expenses = to_euro_amount(expenses + aspect.calculate_expenses(family, self.complexity, self.luxury))
        # step: apply thresholds
        expenses = self.thresholds.apply(expenses, income.net_amount_per_month)
        self.expenses = expenses

    def to_excel_line(self) -> str:
        s: str = ''
        for aspect in self.aspects:
            s = s + aspect.expenses.__str__() + '\t'
        return s

# ----------------------------------------------------------------------------------------------------
# routines
# ----------------------------------------------------------------------------------------------------

def load_parameters_cost_of_life():
    with open('cost_of_life.json') as json_file:
        global g_parameters_cost_of_life
        g_parameters_cost_of_life = json.load(json_file)
        validate_parameters_cost_of_life()

def validate_parameters_cost_of_life():
    global g_parameters_cost_of_life
    if g_parameters_cost_of_life is None:
        raise CostOfLifeError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_cost_of_life()'], 'msg': ['parameters are missing']})
    if len(g_parameters_cost_of_life) < 1:
        raise CostOfLifeError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_cost_of_life()'], 'msg': ['parameters are empty']})
    if 'aspects' not in g_parameters_cost_of_life.keys():
        raise CostOfLifeError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_cost_of_life()'], 'msg': ['expecting key "aspects"']})
    if len(g_parameters_cost_of_life['aspects']) < 1:
        raise CostOfLifeError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_cost_of_life()'], 'msg': ['expecting at least one item in "expenses"']})
    for aspect in g_parameters_cost_of_life['aspects']:
        if 'weight' not in g_parameters_cost_of_life['aspects'][aspect].keys():
            raise CostOfLifeError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_cost_of_life()'], 'msg': ['expecting key "weight" in each item of "expenses"']})
        if 'familyMinimum' not in g_parameters_cost_of_life['aspects'][aspect].keys():
            raise CostOfLifeError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_cost_of_life()'], 'msg': ['expecting key "familyMinimum" in each item of "expenses"']})
        if 'familyAddOnIfComplexityIsMax' not in g_parameters_cost_of_life['aspects'][aspect].keys():
            raise CostOfLifeError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_cost_of_life()'], 'msg': ['expecting key "familyAddOnIfComplexityIsMax" in each item of "expenses"']})
        if 'familyAddOnIfLuxuryIsMax' not in g_parameters_cost_of_life['aspects'][aspect].keys():
            raise CostOfLifeError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_cost_of_life()'], 'msg': ['expecting key "familyAddOnIfLuxuryIsMax" in each item of "expenses"']})
        if 'personMinimum' not in g_parameters_cost_of_life['aspects'][aspect].keys():
            raise CostOfLifeError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_cost_of_life()'], 'msg': ['expecting key "personMinimum" in each item of "expenses"']})
        if 'personParameterIfComplexityIsMax' not in g_parameters_cost_of_life['aspects'][aspect].keys():
            raise CostOfLifeError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_cost_of_life()'], 'msg': ['expecting key "personParameterIfComplexityIsMax" in each item of "expenses"']})
        if 'personParameterIfLuxuryIsMax' not in g_parameters_cost_of_life['aspects'][aspect].keys():
            raise CostOfLifeError({'type': 'parameter', 'loc': [os.path.basename(__file__), 'validate_parameters_cost_of_life()'], 'msg': ['expecting key "personParameterIfLuxuryIsMax" in each item of "expenses"']})

def get_inflation_rate_per_year(number_of_months: int) -> float:
    global g_parameters_cost_of_life
    if 'economicEnvironment' in g_parameters_cost_of_life.keys():
        if 'inflation' in g_parameters_cost_of_life['economicEnvironment'].keys():
            key_best: int = -9999999
            for key in g_parameters_cost_of_life['economicEnvironment']['inflation'].keys():
                if int(key) == number_of_months:
                    return g_parameters_cost_of_life['economicEnvironment']['inflation'][key]
                elif int(key) <  number_of_months:
                    if int(key) > key_best:
                        key_best = int(key)
            if key_best > -9999999:
                return g_parameters_cost_of_life['economicEnvironment']['inflation'][str(key_best)]
    return 0.

def calculate_complexity(income: Income, family: Family) -> float:
    complexity: float = 0.
    # if income goes up, complexity goes up
    complexity += interpolate_value_from_parameters( 'complexity', 'income', income.net_amount_per_month)
    # if number of persons goes up, complexity goes up
    number_of_persons_in_family: float = family.calculate_number_of_persons_living_in_family()
    complexity += interpolate_value_from_parameters( 'complexity', 'number_of_persons_in_family', number_of_persons_in_family)
    complexity = max(0., complexity)
    complexity = min(complexity, 1.)
    return to_rounded_float(complexity, 6)

def calculate_luxury(income: Income, family: Family) -> float:
    luxury: float = 0.
    # if income goes up, luxury goes up
    luxury += interpolate_value_from_parameters('luxury', 'income', income.net_amount_per_month)
    # if number of persons goes up, luxury goes down
    number_of_persons_in_family: float = family.calculate_number_of_persons_living_in_family()
    luxury += interpolate_value_from_parameters( 'luxury', 'number_of_persons_in_family', number_of_persons_in_family)
    luxury = max(0., luxury)
    luxury = min(luxury, 1.)
    return to_rounded_float(luxury, 6)

def interpolate_value_from_parameters(key1: str, key2: str, x_to_interpolate_for: float) -> float:
    # Pure-Python piecewise-linear interpolation with flat extrapolation beyond the
    # smallest/largest x (same behaviour as the previous scipy interp1d with
    # fill_value=(y[0], y[-1])), with keys sorted numerically so correctness no
    # longer depends on JSON key order. Removes the numpy/scipy dependency.
    global g_parameters_cost_of_life
    if key1 not in g_parameters_cost_of_life.keys():
        return 0.
    if key2 not in g_parameters_cost_of_life[key1].keys():
        return 0.
    table: dict = g_parameters_cost_of_life[key1][key2]
    if len(table) == 0:
        return 0.
    points: list[tuple[float, float]] = sorted((float(k), float(v)) for k, v in table.items())
    if x_to_interpolate_for <= points[0][0]:
        return points[0][1]
    if x_to_interpolate_for >= points[-1][0]:
        return points[-1][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x_to_interpolate_for <= x1:
            if x1 == x0:
                return y0
            return y0 + (y1 - y0) * (x_to_interpolate_for - x0) / (x1 - x0)
    return points[-1][1]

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