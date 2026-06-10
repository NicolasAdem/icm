from typing import Sequence, Any
from utilities import map_rate_per_year_rate_per_period, NUMBER_OF_DIGITS_FOR_FLOAT, to_rounded_float, to_euro_amount

# ----------------------------------------------------------------------------------------------------
# classes
# ----------------------------------------------------------------------------------------------------

class IncomeError(Exception):

    def __init__(self, contents: Sequence[Any]) -> None:
        self.contents = contents

    def extract_contents(self) -> Sequence[Any]:
        return self.contents

class Income:

    index_of_month: int
    growth_rate_per_year: float
    growth_rate_per_month: float
    net_amount_per_month: float

    def __init__(self) -> None:
        self.index_of_month = 0
        self.growth_rate_per_month = 0.0
        self.net_amount_per_month = 0.

    def __str__(self):
        s: str = 'Income(' + self.net_amount_per_month.__str__() + ')'
        return s

    def initialize_from_parameters(self) -> None:
        self.growth_rate_per_year = 0.02
        self.growth_rate_per_month = to_rounded_float(map_rate_per_year_rate_per_period(self.growth_rate_per_year, 12), NUMBER_OF_DIGITS_FOR_FLOAT)

    def initialize_from_request(self) -> None:
        self.net_amount_per_month = 3554.26

    def move_to_next_month(self) -> None:
        self.index_of_month += 1
        self.net_amount_per_month = to_euro_amount(self.net_amount_per_month * (1. + self.growth_rate_per_month))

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
