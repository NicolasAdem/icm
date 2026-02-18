"""
utils.py
--------
Static utility methods referenced throughout the simulation.
Converted from Utils.java (not provided directly, but all call sites are known).

NOTE: The classification helpers (is_asset, is_liability, etc.) use the
product-name conventions observed throughout the Java source.
Adjust the name sets if your parameters.json uses different names.
"""

from __future__ import annotations
import math
import re
from datetime import date, datetime
from typing import Optional


class Utils:
    """All methods are static; instantiate Utils() only if needed for compatibility."""

    # ------------------------------------------------------------------ #
    # Rounding / conversion
    # ------------------------------------------------------------------ #

    @staticmethod
    def to_euro_amount(value: float) -> float:
        """Round to 2 decimal places (cent-level precision)."""
        if value is None:
            return 0.0
        return round(float(value), 2)

    @staticmethod
    def round_value(value: float, decimals: int) -> float:
        return round(float(value), decimals)

    @staticmethod
    def year_to_month(rate_per_year: Optional[float]) -> float:
        """Convert an annual rate to an equivalent monthly rate: (1+r)^(1/12) - 1."""
        if rate_per_year is None:
            return 0.0
        r = float(rate_per_year)
        if abs(r) < 1e-10:
            return 0.0
        return (1.0 + r) ** (1.0 / 12.0) - 1.0

    @staticmethod
    def get_constant_periodic_amount(
        principal: float, rate_per_period: float, number_of_periods: int
    ) -> float:
        """
        Annuity formula: the constant periodic payment (capital + interest)
        for a loan of `principal` at `rate_per_period` over `number_of_periods`.
        Falls back to simple division when the rate is (near) zero.
        """
        if principal <= 0 or number_of_periods <= 0:
            return 0.0
        if abs(rate_per_period) < 1e-12:
            return principal / number_of_periods
        return principal * rate_per_period / (1.0 - (1.0 + rate_per_period) ** -number_of_periods)

    # ------------------------------------------------------------------ #
    # Null-safe coercions
    # ------------------------------------------------------------------ #

    @staticmethod
    def to_usable_double(value, default: float) -> float:
        if value is None:
            return default
        return float(value)

    @staticmethod
    def to_usable_integer(value, default: int) -> int:
        if value is None:
            return default
        return int(value)

    @staticmethod
    def to_usable_string(value, default: str) -> str:
        if value is None:
            return default
        return str(value)

    # ------------------------------------------------------------------ #
    # Date / age helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_date_of_today() -> date:
        return date.today()

    @staticmethod
    def calculate_age_in_months_at(date_of_birth: date, reference_date: date) -> int:
        """Number of complete months between date_of_birth and reference_date."""
        if date_of_birth is None or reference_date is None:
            return 0
        years = reference_date.year - date_of_birth.year
        months = reference_date.month - date_of_birth.month
        total_months = years * 12 + months
        # Subtract one if we haven't yet reached the birth day in the current month
        if reference_date.day < date_of_birth.day:
            total_months -= 1
        return max(total_months, 0)

    @staticmethod
    def map_age_in_months_to_age_in_years(age_in_months: int) -> int:
        """Integer division: 23 months → 1 year, 24 months → 2 years, etc."""
        return age_in_months // 12

    # ------------------------------------------------------------------ #
    # Income helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def to_weighted_income_amount(amount: float, weight: float, type_of_euro: int) -> float:
        """
        Apply a weighting factor to an income amount.

        type_of_euro:
            0 or 1  → gross amount   (multiply by weight)
            2       → net amount     (the weight maps net→gross, so divide)
        The exact semantics depend on your parameters.json weight definitions.
        This implementation treats weight as a simple multiplier for type 1,
        and as a net-to-gross divisor for type 2.
        """
        if type_of_euro == 2:
            # net income: weight is the net-fraction, so gross = net / weight
            if abs(weight) > 1e-10:
                return Utils.to_euro_amount(amount / weight)
            return 0.0
        else:
            # gross income: weight scales down to usable amount
            return Utils.to_euro_amount(amount * weight)

    # ------------------------------------------------------------------ #
    # Product / income classification helpers
    # ------------------------------------------------------------------ #
    # These mirror the Utils.java methods referenced throughout the codebase.
    # Name matching is case-insensitive substring / equality checks.

    @staticmethod
    def is_ing_product(name: Optional[str]) -> bool:
        if name is None:
            return False
        return name.upper().startswith("ING ")

    @staticmethod
    def is_asset(name: Optional[str]) -> bool:
        """Assets: current accounts, savings accounts, investments, ING insurance."""
        if name is None:
            return False
        n = name.upper()
        return (
            "CURRENT ACCOUNT" in n
            or "SAVINGS ACCOUNT" in n
            or "INVESTMENT" in n
            or (n == "ING INSURANCE")
        )

    @staticmethod
    def is_current_account(name: Optional[str]) -> bool:
        if name is None:
            return False
        return "CURRENT ACCOUNT" in name.upper()

    @staticmethod
    def is_savings_account(name: Optional[str]) -> bool:
        if name is None:
            return False
        return "SAVINGS ACCOUNT" in name.upper()

    @staticmethod
    def is_investment(name: Optional[str]) -> bool:
        if name is None:
            return False
        return "INVESTMENT" in name.upper()

    @staticmethod
    def is_liability(name: Optional[str]) -> bool:
        """Liabilities: credit cards, credits, and perpetual liabilities."""
        if name is None:
            return False
        n = name.upper()
        return (
            "CREDIT CARD" in n
            or ("CREDIT" in n and "CARD" not in n)
        )

    @staticmethod
    def is_credit_card(name: Optional[str]) -> bool:
        if name is None:
            return False
        return "CREDIT CARD" in name.upper()

    @staticmethod
    def is_credit(name: Optional[str]) -> bool:
        if name is None:
            return False
        n = name.upper()
        return "CREDIT" in n and "CARD" not in n

    @staticmethod
    def is_liability_perpetual(name: Optional[str]) -> bool:
        """Perpetual liabilities are credit cards (revolving) in this model."""
        if name is None:
            return False
        return "CREDIT CARD" in name.upper()

    @staticmethod
    def is_group_insurance_employer(name: Optional[str]) -> bool:
        if name is None:
            return False
        return "GROUP INSURANCE EMPLOYER" in name.upper()

    @staticmethod
    def is_professional(income_type: Optional[str]) -> bool:
        """
        Professional income types in this model:
        EmployeeSalary, SelfEmployedIncome, ManagementFee, etc.
        Expand this set to match your parameters.json IncomeList.
        """
        if income_type is None:
            return False
        professional_types = {
            "EMPLOYEESALARY",
            "SELFEMPLOYEDINCOME",
            "MANAGEMENTFEE",
            "CIVILSERVANT",
            "FREELANCE",
        }
        return income_type.upper().replace(" ", "") in professional_types

    @staticmethod
    def is_professional_with_retirement_part(income_type: Optional[str]) -> bool:
        """
        Professional income types that continue (at a reduced rate) after retirement.
        Typically employee salary types that convert to a pension.
        """
        if income_type is None:
            return False
        types_with_retirement = {
            "EMPLOYEESALARY",
            "CIVILSERVANT",
        }
        return income_type.upper().replace(" ", "") in types_with_retirement

    # ------------------------------------------------------------------ #
    # External service stubs (implement when integrating with your backend)
    # ------------------------------------------------------------------ #

    def retrieve_parameters(self):
        """
        Stub: load and return the external Parameters object used by Mapper.
        Replace with your actual data-loading logic.
        """
        raise NotImplementedError(
            "Utils.retrieve_parameters() must be implemented for your environment. "
            "It should return a parameters object with .observed_values."
        )

    def get_client_potential_label(self, score_rescaled: float) -> str:
        """
        Stub: return a category label for a rescaled score.
        Replace with your actual bucketing logic.
        """
        raise NotImplementedError("Utils.get_client_potential_label() must be implemented.")

    def get_percentile(self, observed_values: list, score: int) -> float:
        """
        Stub: return the percentile of `score` within `observed_values`.
        Replace with your actual percentile logic.
        """
        raise NotImplementedError("Utils.get_percentile() must be implemented.")
