"""
test_round2_correctness_fixes.py

Regression tests for the six correctness issues addressed in Round 2 of the
April 2026 full-codebase review:

  1. /price must return `clvScore` in its simulation_after block so the UI
     doesn't display net-worth under a "CLV Score" label.
  2. chart.js's score-view multiplier must come from modelMeta.scoreRescaleDivisor
     rather than a hardcoded 100000 constant.  (Python side: no test — this is
     a JS-only change, covered by a node --check syntax gate at build time.)
  3. input_validator must reject non-numeric values for primaryCreditMonths,
     elsCreditMonths, and projectRentFuture before they reach the raw int()
     and float() casts in app.py::_build_input.
  4. Utils.retrieve_parameters must NOT silently fall back to the base
     scaffold when a country file exists but fails to parse.  The default
     behaviour is to raise; opt-in strict=False keeps the legacy behaviour
     for tooling scripts.
  5. Utils.derive_age_of_death must resolve the snapshot-grid upper bound
     from the life-expectancy table (params.age_list) rather than from a
     non-existent Parameters.age_of_death attribute.
  6. api.js's _throwIfError helper must apply the structured-errors[] parse
     to /price and /scenarios as well as /simulate.  (JS-only; covered by
     node --check and by manual smoke — not tested here from Python.)
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from backend.model.utils import Utils
from backend.model.model_parameters import Parameters, ParametersAge
from backend.engines.input_validator import validate_simulate_request


# ======================================================================
# Issue 3 — Validator catches bad month/rent inputs before raw int/float casts
# ======================================================================


def _minimum_valid_payload(**overrides) -> dict:
    """Build a minimum valid payload.  Overrides are layered on top."""
    base = {
        "birthDate": "1985-06-15",
        "gender": "M",
        "country": "BE",
        "dependants": 0,
        "incomeAmount": 4000,
    }
    base.update(overrides)
    return base


def _err_field(errors, field) -> bool:
    """Return True if any error message mentions the given field name."""
    return any(f"'{field}'" in e for e in errors)


@pytest.mark.parametrize("bad_value", ["abc", "", "nope", "3.14.15"])
def test_primary_credit_months_rejects_non_numeric(bad_value):
    """Bad primaryCreditMonths must surface as a structured validation error,
    not as a generic 'invalid literal for int()' from the raw cast in _build_input."""
    payload = _minimum_valid_payload(primaryCreditMonths=bad_value)
    errors = validate_simulate_request(payload)
    assert _err_field(errors, "primaryCreditMonths"), errors


@pytest.mark.parametrize("bad_value", [0, -5, 601, 10_000])
def test_primary_credit_months_rejects_out_of_bounds(bad_value):
    """primaryCreditMonths must be between 1 and 600 (1 month – 50 years)."""
    payload = _minimum_valid_payload(primaryCreditMonths=bad_value)
    errors = validate_simulate_request(payload)
    assert _err_field(errors, "primaryCreditMonths"), errors


@pytest.mark.parametrize("good_value", [12, 240, 360, 600])
def test_primary_credit_months_accepts_valid_values(good_value):
    payload = _minimum_valid_payload(primaryCreditMonths=good_value)
    errors = validate_simulate_request(payload)
    assert not _err_field(errors, "primaryCreditMonths"), errors


@pytest.mark.parametrize("bad_value", ["abc", -1, 100_000])
def test_els_credit_months_rejects_invalid(bad_value):
    payload = _minimum_valid_payload(elsCreditMonths=bad_value)
    errors = validate_simulate_request(payload)
    assert _err_field(errors, "elsCreditMonths"), errors


@pytest.mark.parametrize("good_value", [1, 12, 99999])
def test_els_credit_months_accepts_valid_values(good_value):
    payload = _minimum_valid_payload(elsCreditMonths=good_value)
    errors = validate_simulate_request(payload)
    assert not _err_field(errors, "elsCreditMonths"), errors


def test_project_rent_future_rejects_non_numeric():
    """projectRentFuture is only meaningful when hasProject=True (it's the
    monthly rent the project will generate)."""
    payload = _minimum_valid_payload(
        hasProject=True,
        projectCredit=200_000,
        projectOwnFunds=30_000,
        projectRate=0.03,
        projectMonths=240,
        projectRentFuture="abc",
    )
    errors = validate_simulate_request(payload)
    assert _err_field(errors, "projectRentFuture"), errors


def test_project_rent_future_rejects_negative():
    payload = _minimum_valid_payload(
        hasProject=True,
        projectCredit=200_000,
        projectOwnFunds=30_000,
        projectRate=0.03,
        projectMonths=240,
        projectRentFuture=-50,
    )
    errors = validate_simulate_request(payload)
    assert _err_field(errors, "projectRentFuture"), errors


def test_project_rent_future_accepts_zero_and_positive():
    """0 is valid (owner-occupied); positive is valid (rental)."""
    for v in (0, 0.0, 1200, 3500.50):
        payload = _minimum_valid_payload(
            hasProject=True,
            projectCredit=200_000,
            projectOwnFunds=30_000,
            projectRate=0.03,
            projectMonths=240,
            projectRentFuture=v,
        )
        errors = validate_simulate_request(payload)
        assert not _err_field(errors, "projectRentFuture"), (v, errors)


# ======================================================================
# Issue 4 — Country-file fallback is loud, not silent
# ======================================================================


def test_retrieve_parameters_strict_raises_on_broken_country_file(tmp_path):
    """A country file that exists but fails to parse must raise in strict mode.

    Silently falling back to the base (Belgian) scaffold produced a simulation
    run on the wrong tax engine, life table, and calibration with no signal
    at all — the exact failure mode this regression test guards against.
    """
    # Minimal valid base parameters file.
    base_path = tmp_path / "parameters.json"
    base_path.write_text(json.dumps({"AgeOfStart": 25, "AgeOfRetirement": 67}))

    # Broken country file — valid path, invalid JSON.
    (tmp_path / "countries").mkdir()
    (tmp_path / "countries" / "ch.json").write_text("{not valid json")

    utils = Utils()
    with pytest.raises(ValueError, match="ch.json"):
        utils.retrieve_parameters(str(base_path), country_code="CH")


def test_retrieve_parameters_non_strict_logs_and_continues(tmp_path, caplog):
    """Non-strict mode preserves the legacy fallback but emits an ERROR log."""
    base_path = tmp_path / "parameters.json"
    base_path.write_text(json.dumps({"AgeOfStart": 25, "AgeOfRetirement": 67}))

    (tmp_path / "countries").mkdir()
    (tmp_path / "countries" / "ch.json").write_text("{not valid json")

    utils = Utils()
    with caplog.at_level("ERROR"):
        result = utils.retrieve_parameters(
            str(base_path), country_code="CH", strict=False
        )
    assert result is not None
    assert result.age_of_start == 25
    # The error must have been logged — no silent fallback allowed.
    assert any("ch.json" in rec.message for rec in caplog.records)


def test_retrieve_parameters_missing_country_file_is_not_an_error(tmp_path):
    """A missing country file is a supported soft case (the base covers BE)."""
    base_path = tmp_path / "parameters.json"
    base_path.write_text(json.dumps({"AgeOfStart": 25, "AgeOfRetirement": 67}))

    utils = Utils()
    # countries/ directory doesn't exist at all; must not raise even in strict.
    result = utils.retrieve_parameters(str(base_path), country_code="ZZ")
    assert result is not None
    assert result.age_of_start == 25


# ======================================================================
# Issue 5 — derive_age_of_death reads age_list, not a ghost attribute
# ======================================================================


def _params_with_age_list(ages):
    """Build a Parameters object whose age_list contains the given year values."""
    p = Parameters()
    p.age_list = []
    for y in ages:
        a = ParametersAge()
        a.age_in_years = y
        p.age_list.append(a)
    return p


def test_derive_age_of_death_returns_max_entry():
    p = _params_with_age_list([25, 65, 95, 105, 80])
    assert Utils.derive_age_of_death(p) == 105


def test_derive_age_of_death_handles_none_entries():
    p = _params_with_age_list([None, 90, None, 85])
    assert Utils.derive_age_of_death(p) == 90


def test_derive_age_of_death_fallback_on_empty_list():
    p = Parameters()
    p.age_list = []
    assert Utils.derive_age_of_death(p, fallback=90) == 90


def test_derive_age_of_death_fallback_on_all_none():
    p = _params_with_age_list([None, None, None])
    assert Utils.derive_age_of_death(p, fallback=85) == 85


def test_derive_age_of_death_fallback_on_missing_attribute():
    """An object without age_list at all must return the fallback, not crash."""
    class Empty:
        pass

    assert Utils.derive_age_of_death(Empty(), fallback=90) == 90


# ======================================================================
# Issue 1 — /price response contains clvScore (light contract check)
# ======================================================================
#
# A full integration test of /price requires the Flask app, which has a much
# heavier setup (tax registry, profession curves, country files, API key).
# The contract we care about here is simple: the _fmt-style block in
# /price's simulation_after must emit a clvScore key alongside score.
# A string-level check is enough to catch a regression that drops the
# field from the response dict literal.


def test_price_endpoint_literal_exposes_clv_score():
    """Guardrail: the /price response literal includes `clvScore`.

    This is a fast contract test — it protects against the specific regression
    where a refactor drops the field from the response dict, which is exactly
    how the original bug arose (the /simulate _fmt() helper added clvScore
    but /price's inline dict was never updated).
    """
    app_py = Path(__file__).resolve().parents[1] / "app.py"
    content = app_py.read_text(encoding="utf-8")
    # The full After snapshot at the optimal rate is the simulation_after block
    # in the /price response. It must contain clvScore.
    idx = content.find('"simulation_after":')
    assert idx != -1, "simulation_after block not found in app.py"
    # Inspect a window large enough to cover the block's body.
    window = content[idx : idx + 1200]
    assert '"clvScore"' in window, (
        "The /price simulation_after block is missing the clvScore field. "
        "Without it, the UI falls back to displaying `score` (net worth) "
        "under the 'CLV Score' label."
    )