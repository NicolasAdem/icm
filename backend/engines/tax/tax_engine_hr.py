"""
tax_engine_hr.py - Croatian Personal Income Tax Engine (placeholder)

ISO country code: HR
"""

COUNTRY_CODE: str = "HR"
COUNTRY_NAME: str = "Croatia"


def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """Placeholder for the Croatian tax engine."""
    raise NotImplementedError("tax_engine_hr is not implemented yet.")


def get_employer_social_contribution_rate(income_type: str) -> float:
    """Placeholder for employer-side social contribution rate."""
    raise NotImplementedError("tax_engine_hr is not implemented yet.")


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """Placeholder for detailed Croatian tax breakdown."""
    raise NotImplementedError("tax_engine_hr is not implemented yet.")
