import math
import datetime
import re

from enum import Enum
from typing import Final

# ----------------------------------------------------------------------------------------------------
# constants
# ----------------------------------------------------------------------------------------------------

SMALLER_THAN_THIS_IS_CONSIDERED_ZER0: Final = 0.000000000001
NUMBER_OF_DIGITS_FOR_FLOAT: Final = 8

# ----------------------------------------------------------------------------------------------------
# enumerations
# ----------------------------------------------------------------------------------------------------

class EuroRoundingMethod(str, Enum):

    DOWN = 'DOWN'
    STANDARD = 'STANDARD' # bankers
    STANDARD_BUT_HALF_UP = 'STANDARD_BUT_HALF_UP'
    STANDARD_BUT_HALF_DOWN = 'STANDARD_BUT_HALF_DOWN'

# ----------------------------------------------------------------------------------------------------
# routines
# ----------------------------------------------------------------------------------------------------

def to_euro_amount(euro_amount: float, euro_rounding_method: EuroRoundingMethod = EuroRoundingMethod.STANDARD) -> float:
    f: float = to_rounded_float(euro_amount, 2,  euro_rounding_method)
    if abs(f) < SMALLER_THAN_THIS_IS_CONSIDERED_ZER0: # without this, he could print 0.00 as -0.00
        f = 0.
    return f

def to_rounded_float(f: float, number_of_digits_to_keep: int, euro_rounding_method: EuroRoundingMethod = EuroRoundingMethod.STANDARD) -> float:
    if  euro_rounding_method == EuroRoundingMethod.DOWN:
        multiplicator = 10 ** number_of_digits_to_keep
        f = f * multiplicator
        f = f + SMALLER_THAN_THIS_IS_CONSIDERED_ZER0
        f = int(f // 1)  # divide with integral result
        f = f / multiplicator
        return f
    elif euro_rounding_method == EuroRoundingMethod.STANDARD_BUT_HALF_UP:
        multiplicator = 10 ** number_of_digits_to_keep
        return math.floor(f * multiplicator + 0.5) / multiplicator
    elif euro_rounding_method == EuroRoundingMethod.STANDARD_BUT_HALF_DOWN:
        multiplicator = 10 ** number_of_digits_to_keep
        return math.ceil(f * multiplicator - 0.5) / multiplicator
    else: # euro_rounding_method == EuroRoundingMethod.STANDARD
        return round(f, number_of_digits_to_keep)

def is_leap_year(year: int) -> bool:
    if year % 4 == 0:
        if year % 100 == 0:
            if year % 400 == 0:
                return False
            else:
                return True
        else:
            return True
    else:
        return False

def goto_end_of_month(date_to_change: datetime.date) -> datetime.date:
    date_new: datetime.date
    if date_to_change.month in (1,3,5,7,8,10,12):
        date_new = date_to_change.replace(day=31)
    elif date_to_change.month == 2:
        if is_leap_year(date_to_change.year):
            date_new = date_to_change.replace(day=29)
        else:
            date_new = date_to_change.replace(day=28)
    else:
        date_new = date_to_change.replace(day=30)
    return date_new

def get_number_of_days_in_month(dt: datetime.date) -> int:
    if dt.month in (1,3,5,7,8,10,12):
        return 31
    elif dt.month == 2:
        if is_leap_year(dt.year):
            return 29
        else:
            return 28
    else:
        return 30

def get_time_between(dt_start: datetime.date, dt_end: datetime.date) -> tuple[int, int, int]:
    # step: maybe swap
    if dt_start > dt_end:
        dt_start, dt_end = dt_end, dt_start
    # step: number of years
    number_of_years_between: int = 1
    dt_temp: datetime.date = add_years(dt_start, number_of_years_between)
    while dt_temp <= dt_end:
        number_of_years_between += 1
        dt_temp = add_years(dt_start, number_of_years_between)
    number_of_years_between = number_of_years_between - 1
    # dt_temp = add_years(dt_start, number_of_years_between)
    # step: number of months
    number_of_months_between: int = number_of_years_between * 12 + 1
    dt_temp = add_months(dt_start, number_of_months_between)
    while dt_temp <= dt_end:
        number_of_months_between += 1
        dt_temp = add_months(dt_start, number_of_months_between)
    number_of_months_between = number_of_months_between - 1
    dt_temp = add_months(dt_start, number_of_months_between)
    # step: number of days
    number_of_days_between: int = 1
    dt_temp = add_days(dt_temp, 1)
    while dt_temp <= dt_end:
        number_of_days_between += 1
        dt_temp = add_days(dt_temp, 1)
    number_of_days_between = number_of_days_between - 1
    dt_temp = add_days(dt_temp, -1)
    # step: correction to avoid that time between 2028-01-30 and 2031-04-30 = time between 2028-01-31 and 2031-04-30
    if is_end_of_month(dt_temp):
        if dt_start.day >= dt_temp.day:
            if not is_end_of_month(dt_start):
                number_of_days_between += get_number_of_days_in_month(dt_start) - dt_start.day
    return number_of_years_between, number_of_months_between - 12 * number_of_years_between, number_of_days_between

def get_time_between_in_months(dt_start: datetime.date, dt_end: datetime.date) -> int:
    number_of_years, number_of_months, number_of_days = get_time_between(dt_start, dt_end)
    return number_of_years * 12 + number_of_months

def is_end_of_month(date_current: datetime.date) -> bool:
    month_current: int = date_current.month
    month_current_plus_one_day: int = (date_current + datetime.timedelta(days=1)).month
    return month_current != month_current_plus_one_day

def add_years(date_current: datetime.date, years_to_add: int) -> datetime.date:
    # watch out for adding years to 29/02/2024
    if date_current.month == 2 and date_current.day == 29:
        if is_leap_year(date_current.year + years_to_add):
            new_date: datetime.date = datetime.date(date_current.year + years_to_add, date_current.month, 29)
        else:
            new_date: datetime.date = datetime.date(date_current.year + years_to_add, date_current.month, 28)
    else:
        new_date: datetime.date = datetime.date(date_current.year + years_to_add, date_current.month, date_current.day)
    return new_date

def add_months(date_current: datetime.date, months_to_add: int, day_to_go_to: int = 0) -> datetime.date:
    # watch out for adding months to 29/01/2024, 30/01/2024, 31/01/2024, 29/02/2024
    year_new: int = date_current.year + (date_current.month + months_to_add - 1) // 12
    month_new: int = (date_current.month + months_to_add - 1) % 12 + 1
    day_new: int = date_current.day
    if day_to_go_to > 0:
        day_new = day_to_go_to
    if month_new in [4,6,9,11] and day_new in [31]:
        day_new = 30
    elif month_new in [2]:
        if is_leap_year(year_new):
            if day_new in [30, 31]:
                day_new = 29
        elif day_new in [29, 30, 31]:
            day_new = 28
    new_date: datetime.date = datetime.date(year_new, month_new, day_new)
    return new_date

def add_days(date_current: datetime.date, days_to_add: int) -> datetime.date:
    new_date: datetime.date = date_current + datetime.timedelta(days=days_to_add)
    return new_date

def add_days_to_datetime(date_current: datetime.datetime, days_to_add: int) -> datetime.datetime:
    new_date: datetime.datetime = date_current + datetime.timedelta(days=days_to_add)
    return new_date

def build_list_of_dates(dt_start: datetime.date, step: str = 'm', number_of_dates_required: int = 9999999, dt_end: datetime.date = datetime.date(year=3000,month=1,day=1), always_have_dt_end: bool = False, day_to_go_to: int = 0) -> list[datetime.date]:
    # noinspection PyBroadException
    try:
        # step: validate
        if len(step) == 0:
            return []
        reg_ex = '-?\\d*[dmy]'
        if not re.match(reg_ex, step):
            return []
        if number_of_dates_required == 9999999 and dt_end == datetime.date(year=3000,month=1,day=1):
            return []
        # step: d, -3d, 5w, 4m, -y
        if len(step) == 1: # d, m, y
            step_period: str = step
            step_number = 1
        else:
            step_period: str = step[len(step)-1:] # d, m, y
            step_number = step[:len(step)-1] # -, 0, +0, -0, 1, -1, 10, -10,
            if step_number == '-':
                step_number = -1
            else:
                step_number = int(step_number)
        # step: validate more
        if number_of_dates_required == 9999999:
            if step_number == 0:
                return []
            elif step_number > 0:
                if dt_end < dt_start:
                    return []
            elif step_number < 0:
                if dt_end > dt_start:
                    return []
        # step: build list
        dt_new: datetime.date = dt_start
        list_of_dates: list[datetime.date] = []
        number_of_dates_added: int = 0
        do_one_more: bool = number_of_dates_added < number_of_dates_required
        if step_number > 0:
            do_one_more = do_one_more and dt_new <= dt_end
        else:
            do_one_more = do_one_more and dt_new >= dt_end
        while do_one_more:
            list_of_dates.append(dt_new)
            number_of_dates_added += 1
            if step_period == 'd':
                dt_new = add_days(date_current=dt_start, days_to_add=number_of_dates_added * step_number)
            if step_period == 'm':
                dt_new = add_months(date_current=dt_start, months_to_add=number_of_dates_added * step_number, day_to_go_to=day_to_go_to)
            if step_period == 'y':
                dt_new = add_years(date_current=dt_start, years_to_add=number_of_dates_added * step_number)
            do_one_more = number_of_dates_added < number_of_dates_required
            if step_number > 0:
                do_one_more = do_one_more and dt_new <= dt_end
            else:
                do_one_more = do_one_more and dt_new >= dt_end
        if always_have_dt_end:
            if not dt_end in list_of_dates:
                list_of_dates.append(dt_end)
        return list_of_dates
    except Exception: # INFO: not the best design but ok for now
        return []

def map_rate_per_year_rate_per_period(rate_per_year: float, number_of_periods_per_year: int) -> float:
    return pow(1. + rate_per_year, 1./float(number_of_periods_per_year)) - 1.

def map_rate_per_period_rate_per_year(rate_per_period: float, number_of_periods_per_year: int) -> float:
    return pow(1. + rate_per_period, float(number_of_periods_per_year)) - 1.

def calculate_age_in_years(date_of_birth: datetime.date, date_at: datetime.date = datetime.date.today()) -> int:
    age_in_months: int = get_time_between_in_months(date_of_birth, date_at)
    return age_in_months // 12

def calculate_age_in_months(date_of_birth: datetime.date, date_at: datetime.date = datetime.date.today()) -> int:
    age_in_months: int = get_time_between_in_months(date_of_birth, date_at)
    return age_in_months

def map_to_number_in_months(number_of_years: float) -> int:
    return int(round(number_of_years * 12., 0))