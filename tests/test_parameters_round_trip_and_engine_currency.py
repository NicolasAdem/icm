"""
test_parameters_round_trip_and_engine_currency.py

Regression tests for the two correctness issues identified in the April 2026
full-codebase review:

  1. Parameters.to_dict / from_dict must preserve CostToLiveIncomeReference and
     MortgageOperationalExpenseFraction through a JSON round-trip.  These two
     keys flow through the scenario deep-copy path in app.py
     (_apply_scenario_overrides), which uses
     `Parameters.from_dict(json.loads(json.dumps(p.to_dict())))`.  If either
     field is absent from to_dict / from_dict, the scenario copy silently
     reverts to the Belgian scaffold defaults for all non-BE countries.

  2. The Swiss and UK tax engines must declare a module-level ENGINE_CURRENCY
     constant.  The tax-engine dispatcher in simulator_finances_of_person.py
     reads `getattr(engine_module, "ENGINE_CURRENCY", "EUR")` and uses it to
     convert EUR ↔ local-currency around compute_net_monthly.  Without the
     constant the dispatcher feeds EUR into engines that expect CHF / GBP,
     silently producing wrong net income for every Swiss or UK client.

Both issues were confirmed to be silent failures that kept the simulation
running with incorrect output — they produce no error, no log line, no
fallback marker.  These tests guarantee they cannot silently regress.
"""

from __future__ import annotations

import json

import pytest

from backend.model.model_parameters import Parameters
from backend.engines.tax import tax_engine_ch, tax_engine_gb


# ======================================================================
# Issue 1 — Parameters round-trip preserves country / institution overrides
# ======================================================================


def _minimal_raw(**overrides) -> dict:
    """Build a minimal scaffold dict sufficient for Parameters.from_dict.

    All list keys are empty; scalar keys default to None-ish sensible values.
    Test-specific fields are layered on via **overrides.
    """
    base = {
        "ProfessionList": [],
        "IncomeList": [],
        "ProductAtPrimaryList": [],
        "ProductElsewhereList": [],
        "AgeList": [],
        "ProfileList": [],
        "AgeOfStart": 25,
        "AgeOfRetirement": 67,
    }
    base.update(overrides)
    return base


def test_cost_to_live_income_reference_survives_round_trip():
    """CostToLiveIncomeReference must survive a to_dict → json → from_dict cycle.

    This is the exact path used by app.py::_apply_scenario_overrides to deep-
    copy the parameters object before applying scenario deltas.  A regression
    here silently reverts every non-BE country to the Belgian €2 000 anchor
    for cost-to-live, inflating the savings fraction for high-income markets.
    """
    raw = _minimal_raw(CostToLiveIncomeReference=3500.0)
    p = Parameters.from_dict(raw)
    assert p.cost_to_live_income_reference == 3500.0

    p_cloned = Parameters.from_dict(json.loads(json.dumps(p.to_dict())))
    assert p_cloned.cost_to_live_income_reference == 3500.0


def test_mortgage_operational_expense_fraction_survives_round_trip():
    """MortgageOperationalExpenseFraction must survive the same round-trip.

    A regression here silently reverts the ROE mortgage-pricing model to the
    0.001 fallback for every scenario run.
    """
    raw = _minimal_raw(MortgageOperationalExpenseFraction=0.0025)
    p = Parameters.from_dict(raw)
    assert p.mortgage_operational_expense_fraction == 0.0025

    p_cloned = Parameters.from_dict(json.loads(json.dumps(p.to_dict())))
    assert p_cloned.mortgage_operational_expense_fraction == 0.0025


def test_round_trip_preserves_absent_values_as_none():
    """Absent keys must round-trip as None (not be auto-defaulted).

    Auto-defaulting here would hide the very regression we're guarding
    against: a country file forgetting to set CostToLiveIncomeReference
    would silently become indistinguishable from a country file that
    explicitly set it to the Belgian anchor.
    """
    raw = _minimal_raw()  # no CTL anchor, no mortgage op-ex
    p = Parameters.from_dict(raw)
    assert p.cost_to_live_income_reference is None
    assert p.mortgage_operational_expense_fraction is None

    p_cloned = Parameters.from_dict(json.loads(json.dumps(p.to_dict())))
    assert p_cloned.cost_to_live_income_reference is None
    assert p_cloned.mortgage_operational_expense_fraction is None


def test_to_dict_emits_both_override_keys():
    """Explicit check that to_dict() emits both keys (not just accepts them in from_dict).

    A subtle regression could be adding the field to from_dict but forgetting
    to_dict — the Parameters instance would look correct in memory but lose
    the override on every JSON serialisation.
    """
    p = Parameters.from_dict(
        _minimal_raw(
            CostToLiveIncomeReference=3500.0,
            MortgageOperationalExpenseFraction=0.0025,
        )
    )
    d = p.to_dict()
    assert "CostToLiveIncomeReference" in d
    assert "MortgageOperationalExpenseFraction" in d
    assert d["CostToLiveIncomeReference"] == 3500.0
    assert d["MortgageOperationalExpenseFraction"] == 0.0025


# ======================================================================
# Issue 2 — CH / GB tax engines declare ENGINE_CURRENCY
# ======================================================================


@pytest.mark.parametrize(
    "engine_module, expected_currency",
    [
        (tax_engine_ch, "CHF"),
        (tax_engine_gb, "GBP"),
    ],
)
def test_tax_engine_declares_local_currency(engine_module, expected_currency):
    """Engines whose compute_net_monthly expects a non-EUR currency MUST declare it.

    The dispatcher in simulator_finances_of_person.py reads this constant
    via getattr(..., "ENGINE_CURRENCY", "EUR").  An engine that expects
    local currency but forgets to declare it will silently be fed EUR.

    If a future engine rewrite moves to internal EUR conversion (the NO / SE
    pattern), this test should be updated in tandem — the invariant being
    protected is "the dispatcher's currency assumption matches the engine's
    actual expectation," not "this specific constant must exist."
    """
    declared = getattr(engine_module, "ENGINE_CURRENCY", None)
    assert declared is not None, (
        f"{engine_module.__name__} must declare ENGINE_CURRENCY at module level; "
        f"the simulator dispatcher otherwise assumes EUR and feeds EUR amounts "
        f"to an engine that expects {expected_currency}."
    )
    assert declared == expected_currency, (
        f"{engine_module.__name__}.ENGINE_CURRENCY is {declared!r}, "
        f"expected {expected_currency!r}."
    )


def test_dispatcher_getattr_contract_returns_declared_value():
    """Mirror of the exact dispatcher expression in simulator_finances_of_person.py.

    This pins the contract the simulator relies on: a plain module-level
    constant, retrievable via getattr on the imported module, defaulting to
    'EUR' when absent.  A refactor that moved ENGINE_CURRENCY into a function
    or a class attribute would break the dispatcher without breaking
    test_tax_engine_declares_local_currency above.
    """
    assert getattr(tax_engine_ch, "ENGINE_CURRENCY", "EUR") == "CHF"
    assert getattr(tax_engine_gb, "ENGINE_CURRENCY", "EUR") == "GBP"