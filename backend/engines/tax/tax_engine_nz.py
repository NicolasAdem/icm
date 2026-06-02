"""
tax_engine_nz.py - New Zealand Personal Income Tax Engine (placeholder)

ISO country code: NZ
"""

COUNTRY_CODE: str = "NZ"
COUNTRY_NAME: str = "New Zealand"


def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """Placeholder for the New Zealand tax engine."""
    raise NotImplementedError("tax_engine_nz is not implemented yet.")


def get_employer_social_contribution_rate(income_type: str) -> float:
    """Placeholder for employer-side social contribution rate."""
    raise NotImplementedError("tax_engine_nz is not implemented yet.")


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """Placeholder for detailed New Zealand tax breakdown."""
    raise NotImplementedError("tax_engine_nz is not implemented yet.")
