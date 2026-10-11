"""Immutable per-record clock for the restricted Stage 3 path."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .validate import anniversary


@dataclass(frozen=True)
class Period:
    number: int
    start: date
    end: date


@dataclass(frozen=True)
class OriginationContext:
    origin: date
    date_of_birth: date

    def period(self, number):
        if type(number) is not int or not 1 <= number <= 60:
            raise ValueError('Stage 3 requires forward periods 1 through 60')
        return Period(number, anniversary(self.origin, number - 1),
                      anniversary(self.origin, number))

    def age_on(self, when):
        """ACT/ACT birthday age; independent of the wall clock and other records."""
        years = when.year - self.date_of_birth.year
        birthday = anniversary(self.date_of_birth, years * 12)
        if when < birthday:
            years -= 1
            birthday = anniversary(self.date_of_birth, years * 12)
        next_birthday = anniversary(self.date_of_birth, (years + 1) * 12)
        return Decimal(years) + Decimal((when - birthday).days) / (next_birthday - birthday).days
