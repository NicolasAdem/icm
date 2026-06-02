"""
tax_engine_ie.py - Irish Personal Income Tax Engine (placeholder)

ISO country code: IE
"""

COUNTRY_CODE: str = "IE"
COUNTRY_NAME: str = "Ireland"


def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """Placeholder for the Irish tax engine."""
    raise NotImplementedError("tax_engine_ie is not implemented yet.")


def get_employer_social_contribution_rate(income_type: str) -> float:
    """Placeholder for employer-side social contribution rate."""
    raise NotImplementedError("tax_engine_ie is not implemented yet.")


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """Placeholder for detailed Irish tax breakdown."""
    raise NotImplementedError("tax_engine_ie is not implemented yet.")
