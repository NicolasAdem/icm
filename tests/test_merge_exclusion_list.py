"""
Guards for the _merge_products explicit exclusion list (2026-07-10).

_merge_products historically excluded products by the substring rule
`exclude_if_contains="redit"` (a Java-port artefact). It now uses the
explicit frozenset _MERGE_EXCLUDED_PRODUCT_NAMES. These tests prove the
refactor is behaviour-preserving over the entire configured and
runtime product-name universe, and force a deliberate decision if a
future product name would have been silently excluded by the old rule.

If test_explicit_list_matches_legacy_substring_rule fails after you add
a new product to a config file: either the new product is a credit
product (add its upper-cased name to _MERGE_EXCLUDED_PRODUCT_NAMES) or
it merely contains the letters "redit" and SHOULD merge (leave the list
alone; the old rule would have been wrong for it — document why here).
"""

import glob
import json
import os
import re

import pytest

from backend.simulators.simulator_finances_of_person import (  # noqa: E402
    SimulatorFinancesOfPerson,
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

EXCLUDED = SimulatorFinancesOfPerson._MERGE_EXCLUDED_PRODUCT_NAMES


def _configured_product_names():
    """Every Name of a product-like object in every config file."""
    names = set()
    files = (
        [os.path.join(ROOT, "config", "parameters.json")]
        + glob.glob(os.path.join(ROOT, "config", "countries", "*.json"))
        + glob.glob(os.path.join(ROOT, "config", "institutions", "*.json"))
    )

    def walk(obj):
        if isinstance(obj, dict):
            name = obj.get("Name")
            if isinstance(name, str) and ("Weight" in obj or "Type" in obj):
                names.add(name)
            for value in obj.values():
                walk(value)
        elif isinstance(obj, list):
            for value in obj:
                walk(value)

    for path in files:
        text = open(path, encoding="utf-8-sig").read().strip()
        if not text:  # empty placeholder (e.g. institutions/crelan.json)
            continue
        walk(json.loads(text))
    return names


def _runtime_product_name_literals():
    """Every string literal assigned to a product `name` in backend/app code."""
    names = set()
    pattern = re.compile(r'\bname\s*=\s*"([^"]+)"')
    py_files = (
        glob.glob(os.path.join(ROOT, "backend", "**", "*.py"), recursive=True)
        + [os.path.join(ROOT, "app.py")]
    )
    for path in py_files:
        if os.sep + "tests" + os.sep in path or "__pycache__" in path:
            continue
        source = open(path, encoding="utf-8", errors="replace").read()
        for match in pattern.finditer(source):
            names.add(match.group(1))
    return names


def test_explicit_list_matches_legacy_substring_rule():
    """The frozenset == exactly the configured names the old rule matched."""
    configured = _configured_product_names()
    assert configured, "config scan found no products — scan is broken"
    legacy_matches = {n.upper() for n in configured if "REDIT" in n.upper()}
    assert legacy_matches == EXCLUDED, (
        f"Configured product universe diverged from the explicit merge-"
        f"exclusion list. Legacy substring rule would match {sorted(legacy_matches)}, "
        f"explicit list is {sorted(EXCLUDED)}. See module docstring for how "
        f"to resolve."
    )


def test_runtime_name_literals_covered():
    """Every runtime credit-name literal is in the exclusion list."""
    runtime = _runtime_product_name_literals()
    assert runtime, "source scan found no name literals — scan is broken"
    runtime_credit = {n.upper() for n in runtime if "REDIT" in n.upper()}
    missing = runtime_credit - EXCLUDED
    assert not missing, (
        f"Runtime-assigned credit product names not in the exclusion list: "
        f"{sorted(missing)}"
    )


def test_exclusion_list_is_uppercase():
    """The membership check upper-cases names; the list must be uppercase."""
    assert all(n == n.upper() for n in EXCLUDED)


def test_merge_behaviour_functional():
    """Same-named non-credit products merge; credit products never do."""

    class _P:
        lender_ownership = 'lender'
        def __init__(self, name, balance):
            self.name = name
            self.balance = balance
            self.is_client_provided = False
            self.if_asset_rate_per_month = 0.0
            self.if_asset_growth_per_month = 0.0
            self.if_liability_rate_per_month = 0.0

    fin = SimulatorFinancesOfPerson.__new__(SimulatorFinancesOfPerson)

    # Two savings accounts with the same name -> merged into one
    fin.product_list = [_P("Primary Savings Account", 100.0),
                        _P("Primary Savings Account", 50.0)]
    fin._merge_products()
    assert len(fin.product_list) == 1
    assert fin.product_list[0].balance == pytest.approx(150.0)

    # Two credits with the same name -> NOT merged (independent schedules)
    fin.product_list = [_P("Primary Credit", 100000.0),
                        _P("Primary Credit", 50000.0)]
    fin._merge_products()
    assert len(fin.product_list) == 2
