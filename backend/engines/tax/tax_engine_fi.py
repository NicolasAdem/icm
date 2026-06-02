"""
tax_engine_fi.py - Finnish Personal Income Tax Engine (placeholder)

ISO country code: FI
"""

COUNTRY_CODE: str = "FI"
COUNTRY_NAME: str = "Finland"


def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """Placeholder for the Finnish tax engine."""
    raise NotImplementedError("tax_engine_fi is not implemented yet.")


def get_employer_social_contribution_rate(income_type: str) -> float:
    """Placeholder for employer-side social contribution rate."""
    raise NotImplementedError("tax_engine_fi is not implemented yet.")


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """Placeholder for detailed Finnish tax breakdown."""
    raise NotImplementedError("tax_engine_fi is not implemented yet.")
