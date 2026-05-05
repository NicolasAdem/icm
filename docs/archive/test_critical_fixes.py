"""
test_critical_fixes.py
======================

Regression tests that pin the two CRITICAL fixes applied 2026-04-28:

  Fix #1 — incomeList silent-fallback closure
      A non-empty but malformed incomeList (e.g. [{}], [{"profession": "X"}],
      entries with zero/negative amounts) used to silently fall through to the
      legacy path and fabricate a default salary.  The validator now rejects
      such payloads at the API boundary; the parser raises ValueError as
      defense in depth if the validator is somehow bypassed.

  Fix #2 — Unbounded-above pricing case
      When bisection never finds an infeasible rate within MAX_ITERATIONS
      (suggest_new_x_value keeps doubling the upper bound), the route used
      to return the last absurd doubling probe as the optimum.  The route
      now detects this case and returns optimal_rate_per_year=null with
      pricingMeta.outcome="unbounded_above".

These tests are deliberately decoupled from the existing golden-fixture
regression suite so they can be added without rebaselining.
"""
from __future__ import annotations

import json
import os
import pytest

from app import app, _parse_income_list  # type: ignore
from backend.engines.input_validator import validate_simulate_request  # type: ignore


# ─────────────────────────────────────────────────────────────────────────────
# Shared minimal valid payload — any test below mutates a copy of this.
# Values here are intentionally trivial; the goal is to isolate the fields
# under test, not to exercise realistic financial scenarios.
# ─────────────────────────────────────────────────────────────────────────────

def _base_payload() -> dict:
    return {
        "birthDate": "1990-01-15",
        "gender": "Male",
        "country": "BE",
        "dependants": 0,
        "profession": "EMPLOYEE PRIVATE SECTOR",
        "incomeAmount": 4000,
        "fractionOfTime": 1.0,
        "primaryCurrentBal": 5000,
        "primarySavingsBal": 10000,
        "primaryInvestBal": 0,
        "primaryCreditBal": 0,
        "elsSavingsBal": 0,
        "elsInvestmentBal": 0,
        "elsCreditBal": 0,
        "hasProject": True,
        "projectCredit": 200000,
        "projectOwnFunds": 50000
    }


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def _auth_headers() -> dict:
    """
    Build headers for protected endpoints (/price, etc.).

    The server reads ICM_API_KEY from the environment at import time and
    requires X-API-Key on protected routes when that variable is set.
    Returning an empty dict in dev mode (no key configured) is fine —
    check_api_key() falls through and lets the request pass.
    """
    key = os.environ.get("ICM_API_KEY", "")
    return {"X-API-Key": key} if key else {}


# ═════════════════════════════════════════════════════════════════════════════
# Fix #1 — incomeList silent-fallback closure
# ═════════════════════════════════════════════════════════════════════════════

class TestIncomeListValidation:
    """Validator-level tests: malformed incomeList must be rejected before
    _build_input is ever called, so the fabricated-default fallback can never
    be reached via the HTTP boundary."""

    def test_empty_object_entry_is_rejected(self):
        payload = _base_payload()
        payload.pop("incomeAmount")
        payload["incomeList"] = [{}]
        errors = validate_simulate_request(payload)
        assert errors, "Expected validation errors for incomeList=[{}]"
        assert any("amount" in e.lower() for e in errors), errors

    def test_entry_with_zero_amount_is_rejected(self):
        payload = _base_payload()
        payload.pop("incomeAmount")
        payload["incomeList"] = [{"amount": 0, "profession": "DOCTOR"}]
        errors = validate_simulate_request(payload)
        assert errors
        assert any("positive" in e.lower() for e in errors), errors

    def test_entry_with_negative_amount_is_rejected(self):
        payload = _base_payload()
        payload.pop("incomeAmount")
        payload["incomeList"] = [{"amount": -100}]
        errors = validate_simulate_request(payload)
        assert errors

    def test_entry_with_non_numeric_amount_is_rejected(self):
        payload = _base_payload()
        payload.pop("incomeAmount")
        payload["incomeList"] = [{"amount": "not-a-number"}]
        errors = validate_simulate_request(payload)
        assert errors

    def test_one_good_one_bad_entry_is_rejected(self):
        """Strict mode: a single bad entry fails the whole list, even when
        another entry is valid.  Rationale: silent partial acceptance is the
        exact silent-correction pattern this fix is closing."""
        payload = _base_payload()
        payload.pop("incomeAmount")
        payload["incomeList"] = [
            {"amount": 4000, "profession": "EMPLOYEE PRIVATE SECTOR"},
            {},
        ]
        errors = validate_simulate_request(payload)
        assert errors
        assert any("[1]" in e for e in errors), errors

    def test_well_formed_list_still_passes(self):
        """Sanity check: well-formed incomeList must NOT trigger any errors."""
        payload = _base_payload()
        payload.pop("incomeAmount")
        payload["incomeList"] = [
            {"amount": 4000, "profession": "EMPLOYEE PRIVATE SECTOR",
             "fractionOfTime": 1.0},
        ]
        errors = validate_simulate_request(payload)
        assert not errors, f"Unexpected errors on well-formed payload: {errors}"


class TestParseIncomeListDefenseInDepth:
    """Parser-level tests: even if the validator is bypassed (non-HTTP caller),
    _parse_income_list must refuse to silently fabricate a default salary."""

    def test_parser_raises_on_no_usable_entries(self):
        """Calling _parse_income_list directly with a malformed incomeList
        and no incomeAmount must raise ValueError, not return a fabricated
        EmployeeSalary."""
        data = {"incomeList": [{}], "country": "BE"}
        with pytest.raises(ValueError, match="usable"):
            _parse_income_list(data, "BE", None)

    def test_parser_returns_valid_entries_normally(self):
        """When the list is well-formed, the parser returns an InputIncome
        list of the right length and amount."""
        data = {
            "incomeList": [
                {"amount": 4000, "profession": "EMPLOYEE PRIVATE SECTOR"},
            ],
            "country": "BE",
        }
        result, warnings = _parse_income_list(data, "BE", None)
        assert len(result) == 1
        assert result[0].amount == 4000.0
        assert warnings == []


class TestSimulateRouteRejectsMalformedIncomeList:
    """End-to-end through the Flask route: confirm the /simulate endpoint
    returns 400 (not a 200 with fabricated salary) when incomeList is bad."""

    def test_simulate_rejects_empty_object_entry(self, client):
        payload = _base_payload()
        payload.pop("incomeAmount")
        payload["incomeList"] = [{}]
        resp = client.post("/simulate", json=payload, headers=_auth_headers())
        assert resp.status_code == 400, (
            f"Expected 400, got {resp.status_code}. Body: {resp.get_data(as_text=True)}"
        )
        body = resp.get_json()
        assert "errors" in body or "error" in body


# ═════════════════════════════════════════════════════════════════════════════
# Fix #2 — Unbounded-above pricing
# ═════════════════════════════════════════════════════════════════════════════
#
# The unbounded-above scenario is hard to reproduce deterministically through
# the Flask route without a carefully crafted input that makes ROE never
# exceed the target.  Rather than depending on a fragile end-to-end fixture,
# we test the response-shape contract directly by exercising _run_pricing with
# a stubbed BiSection that simulates the "always feasible" trajectory.
#
# This pins the externally observable contract:
#   - optimal_rate_per_year:    null
#   - optimal_rate_display:     "N/A"
#   - converged:                false
#   - pricingMeta.outcome:      "unbounded_above"
#   - pricingMeta.lowestInfeasibleRate: null
#   - pricingMeta.highestFeasibleRate:  not null (last doubling probe)

from unittest.mock import patch, MagicMock
from decimal import Decimal


class TestUnboundedAbovePricing:
    """Pricing must report unbounded_above when bisection never brackets above."""

    def test_response_shape_when_no_infeasible_rate_is_ever_found(self, client):
        """
        Use unittest.mock to force get_return_on_equity to always return a
        value below the ROE target, simulating the pathological "ROE stays
        feasible regardless of rate" case.
        """
        payload = _base_payload()

        # Patch get_return_on_equity to always return 0.0 (well below 14%).
        # This guarantees bi_section.lowest_x_that_is_not_ok stays None and
        # the doubling branch keeps firing for all MAX_ITERATIONS.
        with patch(
            "app.Simulator.get_return_on_equity",
            return_value=0.0,
        ):
            resp = client.post("/price", json=payload, headers=_auth_headers())

        assert resp.status_code == 200, resp.get_data(as_text=True)
        body = resp.get_json()

        # Headline contract: no fabricated rate.
        assert body["optimal_rate_per_year"] is None, (
            f"Expected null optimal_rate_per_year for unbounded_above, "
            f"got {body['optimal_rate_per_year']}"
        )
        assert body["optimal_rate_display"] == "N/A"
        assert body["roe_at_optimal_rate"] is None
        assert body["converged"] is False

        # Metadata must explicitly call out the unbounded case so callers
        # who want to handle it specifically can branch on outcome.
        meta = body["pricingMeta"]
        assert meta["outcome"] == "unbounded_above", meta
        assert meta["lowestInfeasibleRate"] is None, meta
        # highestFeasibleRate IS set — it's the last doubling probe — but
        # the response makes clear via outcome that it is not the answer.
        assert meta["highestFeasibleRate"] is not None