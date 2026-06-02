"""Placeholder tests for the New Zealand tax engine."""

import pytest

from icm.backend.engines.tax import tax_engine_nz as engine


def test_country_metadata():
    assert engine.COUNTRY_CODE == "NZ"
    assert engine.COUNTRY_NAME == "New Zealand"


@pytest.mark.parametrize(
    ("func", "args"),
    [
        (engine.compute_net_monthly, (5000.0, "EmployeeSalary")),
        (engine.get_employer_social_contribution_rate, ("EmployeeSalary",)),
        (engine.breakdown, (5000.0, "EmployeeSalary")),
    ],
)
def test_placeholder_api_raises_not_implemented(func, args):
    with pytest.raises(NotImplementedError, match="tax_engine_nz is not implemented yet"):
        func(*args)
