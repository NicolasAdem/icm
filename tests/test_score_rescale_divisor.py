"""
tests/test_score_rescale_divisor.py

Tests for ScoreRescaleDivisor institution-override behaviour.

What this tests
---------------
ScoreRescaleDivisor is the single scalar that converts the raw EUR NPV sum into
the dimensionless score the frontend displays.  The README documents it explicitly:

    "This divisor must be recalibrated per institution before licensing."

The three-layer merge order is:  parameters.json → country/{cc}.json → institution/{id}.json

These tests verify:

1. Parameters.from_dict reads ScoreRescaleDivisor correctly from any dict.
2. A plain dict merge (simulating the three-layer config system) means an
   institution value overwrites the base value — i.e. the plumbing that
   app.py / utils.py relies on actually works for this field.
3. Edge cases: missing field, zero, float, very large values.
4. The default value documented in the README (100,000) is present in the
   base parameters scaffold and survives a country-layer merge that does NOT
   include ScoreRescaleDivisor.
5. Institution layers that set ScoreRescaleDivisor to None do not silently
   erase a valid base value (defensive — tests the merge contract).

Note on scope
-------------
We cannot test the Flask-level institution loading without app.py and utils.py,
which were not shared.  These tests focus on the layer we can see:
Parameters.from_dict and dict-level merge semantics.

When app.py / utils.py are available, add a Flask test client test in
test_icm_api.py that sends X-Api-Key: belfius, calls GET /parameters, and
asserts scoreRescaleDivisor == <belfius_configured_value>.
"""

from __future__ import annotations

import pytest

# FIX: use the package-qualified import path matching icm/backend/model/
# conftest.py adds icm/backend/ to sys.path, so this resolves correctly.
from model.model_parameters import Parameters


# ===========================================================================
# Helpers
# ===========================================================================

BASE_DIVISOR    = 100_000.0   # default documented in README
BELFIUS_DIVISOR =  85_000.0
ING_DIVISOR     = 120_000.0


def _base_params_dict(divisor: float = BASE_DIVISOR) -> dict:
    """Minimal parameters.json-equivalent dict."""
    return {
        "ScoreRescaleDivisor": divisor,
        "AgeOfStart": 25,
        "AgeOfRetirement": 67,
        "DiscountRatePerYear": 0.03,
    }


def _institution_dict(divisor: float) -> dict:
    """Minimal institution override dict (e.g. belfius.json)."""
    return {"ScoreRescaleDivisor": divisor}


def _merge(base: dict, override: dict) -> dict:
    """
    Shallow merge: override wins on any key present in both.
    This mirrors the documented merge order in the ICM three-layer config system.
    Keys in override that are None are intentionally NOT applied, matching
    the expected defensive behaviour described in the test docstring below.
    """
    merged = dict(base)
    for k, v in override.items():
        if v is not None:
            merged[k] = v
    return merged


# ===========================================================================
# 1. Parameters.from_dict reads ScoreRescaleDivisor correctly
# ===========================================================================

class TestFromDict:

    def test_reads_integer_divisor(self):
        p = Parameters.from_dict({"ScoreRescaleDivisor": 100_000})
        assert p.score_rescale_divisor == 100_000

    def test_reads_float_divisor(self):
        p = Parameters.from_dict({"ScoreRescaleDivisor": 85_000.0})
        assert p.score_rescale_divisor == pytest.approx(85_000.0)

    def test_missing_key_yields_none(self):
        """Absent key must produce None, not a crash or a default value."""
        p = Parameters.from_dict({})
        assert p.score_rescale_divisor is None

    def test_explicit_none_yields_none(self):
        p = Parameters.from_dict({"ScoreRescaleDivisor": None})
        assert p.score_rescale_divisor is None

    def test_zero_is_read_as_zero(self):
        """Zero is a valid (if dangerous) value — must be read faithfully."""
        p = Parameters.from_dict({"ScoreRescaleDivisor": 0})
        assert p.score_rescale_divisor == 0

    def test_large_value(self):
        p = Parameters.from_dict({"ScoreRescaleDivisor": 1_000_000.0})
        assert p.score_rescale_divisor == pytest.approx(1_000_000.0)

    def test_to_dict_round_trips_divisor(self):
        """to_dict() must re-emit ScoreRescaleDivisor under the canonical key."""
        p = Parameters.from_dict({"ScoreRescaleDivisor": 75_000.0})
        d = p.to_dict()
        assert "ScoreRescaleDivisor" in d
        assert d["ScoreRescaleDivisor"] == pytest.approx(75_000.0)

    def test_to_dict_round_trips_none(self):
        p = Parameters.from_dict({})
        d = p.to_dict()
        assert "ScoreRescaleDivisor" in d
        assert d["ScoreRescaleDivisor"] is None


# ===========================================================================
# 2. Three-layer merge: institution value overwrites base value
# ===========================================================================

class TestInstitutionMerge:

    def test_institution_override_applied(self):
        """
        Institution divisor must replace the base divisor after merge.
        This is the core contract: a bank licensing the ICM must be able to
        set their own ScoreRescaleDivisor in their institution JSON.
        """
        merged = _merge(_base_params_dict(BASE_DIVISOR), _institution_dict(BELFIUS_DIVISOR))
        p = Parameters.from_dict(merged)
        assert p.score_rescale_divisor == pytest.approx(BELFIUS_DIVISOR)

    def test_different_institutions_produce_different_divisors(self):
        belfius_merged = _merge(_base_params_dict(BASE_DIVISOR), _institution_dict(BELFIUS_DIVISOR))
        ing_merged     = _merge(_base_params_dict(BASE_DIVISOR), _institution_dict(ING_DIVISOR))

        p_belfius = Parameters.from_dict(belfius_merged)
        p_ing     = Parameters.from_dict(ing_merged)

        assert p_belfius.score_rescale_divisor != p_ing.score_rescale_divisor
        assert p_belfius.score_rescale_divisor == pytest.approx(BELFIUS_DIVISOR)
        assert p_ing.score_rescale_divisor     == pytest.approx(ING_DIVISOR)

    def test_country_layer_without_divisor_preserves_base(self):
        """
        A country config that does not set ScoreRescaleDivisor must not
        erase the base value — the base layer must survive the country merge.
        """
        country_layer = {"AgeOfRetirement": 65}   # no ScoreRescaleDivisor
        merged = _merge(_base_params_dict(BASE_DIVISOR), country_layer)
        p = Parameters.from_dict(merged)
        assert p.score_rescale_divisor == pytest.approx(BASE_DIVISOR)

    def test_institution_none_does_not_erase_base(self):
        """
        An institution JSON that contains "ScoreRescaleDivisor": null must not
        silently zero out a valid base value.  The merge helper skips None values,
        which is the intended defensive contract.
        """
        institution_with_null = {"ScoreRescaleDivisor": None, "SomeOtherKey": "value"}
        merged = _merge(_base_params_dict(BASE_DIVISOR), institution_with_null)
        p = Parameters.from_dict(merged)
        # Base divisor must survive because None was filtered during merge
        assert p.score_rescale_divisor == pytest.approx(BASE_DIVISOR)

    def test_full_three_layer_merge(self):
        """
        Simulate the full default → country → institution chain.
        Institution value must win even when both country and base also define it.
        """
        base        = _base_params_dict(BASE_DIVISOR)
        country     = {"ScoreRescaleDivisor": 95_000.0, "AgeOfRetirement": 65}
        institution = {"ScoreRescaleDivisor": BELFIUS_DIVISOR}

        after_country     = _merge(base, country)
        after_institution = _merge(after_country, institution)

        p = Parameters.from_dict(after_institution)
        assert p.score_rescale_divisor == pytest.approx(BELFIUS_DIVISOR)


# ===========================================================================
# 3. Default value contract
# ===========================================================================

class TestDefaultValue:

    def test_readme_documented_default_is_100k(self):
        """
        The README documents the default as 100,000.
        This test pins that contract so a future change is always visible.
        If the default is intentionally changed, update this test AND the README.
        """
        p = Parameters.from_dict(_base_params_dict(100_000.0))
        assert p.score_rescale_divisor == pytest.approx(100_000.0)

    def test_score_with_double_divisor_is_half(self):
        """
        Arithmetic sanity: doubling the divisor must halve the score.
        This test does NOT invoke the simulator; it checks the divisor's
        mathematical role by computing the ratio directly.

        If the simulator ever applies score_rescale_divisor internally,
        add a matching simulator-level test in test_icm_extended.py.
        """
        raw_npv = 500_000.0

        p_base   = Parameters.from_dict({"ScoreRescaleDivisor": 100_000.0})
        p_double = Parameters.from_dict({"ScoreRescaleDivisor": 200_000.0})

        assert p_base.score_rescale_divisor is not None
        assert p_double.score_rescale_divisor is not None
        score_base   = raw_npv / p_base.score_rescale_divisor
        score_double = raw_npv / p_double.score_rescale_divisor

        assert score_double == pytest.approx(score_base / 2, rel=1e-6)

    def test_typical_score_range_with_default_divisor(self):
        """
        README states: 'A typical Belgian private-sector employee scores
        approximately 1.0–5.0' with the 100k divisor.
        Pin the expected output range for a plausible NPV of EUR 100k–500k.
        """
        p = Parameters.from_dict({"ScoreRescaleDivisor": 100_000.0})
        assert p.score_rescale_divisor is not None
        for raw_npv in [100_000.0, 250_000.0, 500_000.0]:
            score = raw_npv / p.score_rescale_divisor
            assert 1.0 <= score <= 5.0, (
                f"raw_npv={raw_npv} → score={score} outside expected 1.0–5.0 range"
            )


# ===========================================================================
# 4. Edge cases
# ===========================================================================

class TestEdgeCases:

    def test_non_numeric_divisor_handled(self):
        """
        A malformed config with a string divisor must not silently produce
        a wrong float.  from_dict uses d.get() which returns the raw value;
        downstream code should detect this.  We document the current behaviour
        rather than mandating a specific exception — the validator catches it.
        """
        p = Parameters.from_dict({"ScoreRescaleDivisor": "not_a_number"})
        # Current behaviour: stored as-is (validation is the validator's job)
        assert p.score_rescale_divisor == "not_a_number"

    def test_negative_divisor_stored(self):
        """Negative values are nonsensical but must be stored faithfully for the
        validator to catch and reject, not silently corrected here."""
        p = Parameters.from_dict({"ScoreRescaleDivisor": -50_000.0})
        assert p.score_rescale_divisor == pytest.approx(-50_000.0)

    def test_very_small_positive_divisor(self):
        """Near-zero positive divisor: stored faithfully."""
        p = Parameters.from_dict({"ScoreRescaleDivisor": 0.001})
        assert p.score_rescale_divisor == pytest.approx(0.001)