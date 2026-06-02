"""
tax_engine_pl.py - Polish Personal Income Tax Engine (placeholder)

ISO country code: PL
"""

COUNTRY_CODE: str = "PL"
COUNTRY_NAME: str = "Poland"


def compute_net_monthly(
    gross_monthly: float,
    income_type: str,
    fraction_of_time: float = 1.0,
) -> float:
    """Placeholder for the Polish tax engine."""
    raise NotImplementedError("tax_engine_pl is not implemented yet.")


def get_employer_social_contribution_rate(income_type: str) -> float:
    """Placeholder for employer-side social contribution rate."""
    raise NotImplementedError("tax_engine_pl is not implemented yet.")


def breakdown(gross_monthly: float, income_type: str = "EmployeeSalary") -> dict:
    """Placeholder for detailed Polish tax breakdown."""
    raise NotImplementedError("tax_engine_pl is not implemented yet.")
