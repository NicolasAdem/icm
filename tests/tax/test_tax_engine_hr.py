"""Placeholder tests for the Croatian tax engine."""

import pytest

from icm.backend.engines.tax import tax_engine_hr as engine


def test_country_metadata():
    assert engine.COUNTRY_CODE == "HR"
    assert engine.COUNTRY_NAME == "Croatia"


@pytest.mark.parametrize(
    ("func", "args"),
    [
        (engine.compute_net_monthly, (5000.0, "EmployeeSalary")),
        (engine.get_employer_social_contribution_rate, ("EmployeeSalary",)),
        (engine.breakdown, (5000.0, "EmployeeSalary")),
    ],
)
def test_placeholder_api_raises_not_implemented(func, args):
    with pytest.raises(NotImplementedError, match="tax_engine_hr is not implemented yet"):
        func(*args)
