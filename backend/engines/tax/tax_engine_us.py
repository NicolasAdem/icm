"""
tax_engine_us.py - United States Personal Income Tax Engine (placeholder)

ISO country code: US
"""

COUNTRY_CODE: str = "US"
COUNTRY_NAME: str = "United States"


def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """Placeholder for the United States tax engine."""
    raise NotImplementedError("tax_engine_us is not implemented yet.")


def get_employer_social_contribution_rate(income_type: str) -> float:
    """Placeholder for employer-side social contribution rate."""
    raise NotImplementedError("tax_engine_us is not implemented yet.")


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """Placeholder for detailed United States tax breakdown."""
    raise NotImplementedError("tax_engine_us is not implemented yet.")
