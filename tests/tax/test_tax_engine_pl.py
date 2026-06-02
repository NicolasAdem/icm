"""Placeholder tests for the Polish tax engine."""

import pytest

from icm.backend.engines.tax import tax_engine_pl as engine


def test_country_metadata():
    assert engine.COUNTRY_CODE == "PL"
    assert engine.COUNTRY_NAME == "Poland"


@pytest.mark.parametrize(
    ("func", "args"),
    [
        (engine.compute_net_monthly, (5000.0, "EmployeeSalary")),
        (engine.get_employer_social_contribution_rate, ("EmployeeSalary",)),
        (engine.breakdown, (5000.0, "EmployeeSalary")),
    ],
)
def test_placeholder_api_raises_not_implemented(func, args):
    with pytest.raises(NotImplementedError, match="tax_engine_pl is not implemented yet"):
        func(*args)
