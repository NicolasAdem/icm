"""
tax_engine_au.py - Australian Personal Income Tax Engine (placeholder)

ISO country code: AU
"""

COUNTRY_CODE: str = "AU"
COUNTRY_NAME: str = "Australia"


def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """Placeholder for the Australian tax engine."""
    raise NotImplementedError("tax_engine_au is not implemented yet.")


def get_employer_social_contribution_rate(income_type: str) -> float:
    """Placeholder for employer-side social contribution rate."""
    raise NotImplementedError("tax_engine_au is not implemented yet.")


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """Placeholder for detailed Australian tax breakdown."""
    raise NotImplementedError("tax_engine_au is not implemented yet.")
