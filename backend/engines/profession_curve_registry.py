"""
profession_curve_registry.py — ICM Profession Curve Path Registry

Resolves ISO country codes to their profession income curve JSON file paths.
This registry does NOT load or cache JSON — that is entirely the engine's job.
Its sole responsibility is telling the engine WHERE to look for data.

Resolution order for any country code
--------------------------------------
1. data/profession_curves/professions_XX.json   (new per-country standardised location)
2. data/ICM_Professions_BE.json                 (legacy BE file — backward compat)
3. Fall back to BE (step 1 or 2) with a logged warning

This means:
  • Existing installations are unchanged — BE still loads ICM_Professions_BE.json.
  • New per-country files are dropped into data/profession_curves/ as they are
    sourced. The registry picks them up automatically; no code change needed.
  • Setting stub: true in a country file marks it as proxy data (BE curves);
    has_dedicated_curves() returns False for those. The engine still loads them
    so there is no crash — professions: [] means has_profession() returns False
    for every name, which triggers flat-growth fallback in the simulator.

Public API
----------
    get_curve_path(country_code)           -> Path
    has_dedicated_curves(country_code)     -> bool
    list_countries_with_dedicated_curves() -> list[str]
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

log = logging.getLogger("icm")

# Data roots
_ROOT           = Path(__file__).parent.parent
_CURVES_DIR     = _ROOT / "data" / "profession_curves"
_BE_LEGACY_PATH = _ROOT / "data" / "ICM_Professions_BE.json"
_FALLBACK_CODE  = "BE"

_SUPPORTED: frozenset[str] = frozenset({
    "BE", "NL", "DE", "FR", "LU", "DK",
    "GB", "SE", "NO", "AT", "CH",
    # "ES", "IT", "PL", "IE", "US",
})

_STUB_COUNTRIES: frozenset[str] = frozenset()
# Countries whose profession curve file exists on disk but is not yet calibrated.
# has_dedicated_curves() returns False for these regardless of the file's stub flag,
# keeping them out of list_countries_with_dedicated_curves() and /parameters
# supportedCountries.  Add a code here to hold a country back from production;
# remove it once its professions_XX.json has been sourced and reviewed.

# Cache the stub-flag result per country so the JSON file is opened and parsed
# at most once per process lifetime rather than on every /simulate request.
# Keys are normalised country codes; values are bool (True = has real curves).
_DEDICATED_CURVES_CACHE: dict[str, bool] = {}


def _clear_dedicated_curves_cache() -> None:
    """
    Flush the has_dedicated_curves result cache.

    TESTING ONLY — do not call in production.  Exists so tests that modify
    profession curve files on disk can force re-evaluation.
    """
    import os
    if not os.environ.get("ICM_TESTING"):
        raise RuntimeError(
            "_clear_dedicated_curves_cache() may only be called in test "
            "environments (set ICM_TESTING=1 to enable)."
        )
    _DEDICATED_CURVES_CACHE.clear()


def get_curve_path(country_code: str) -> Path:
    """
    Return the Path to the profession curve JSON for country_code.

    Resolution order:
      1. data/profession_curves/professions_XX.json  (standardised location)
      2. data/ICM_Professions_BE.json                (legacy BE, backward compat)
      3. Fallback to whichever BE path exists        (logged proxy warning)
    """
    code = (country_code or _FALLBACK_CODE).upper().strip()

    # 1. Standard location
    standard = _CURVES_DIR / f"professions_{code.lower()}.json"
    if standard.exists():
        return standard

    # 2. Legacy BE location
    if code == _FALLBACK_CODE and _BE_LEGACY_PATH.exists():
        return _BE_LEGACY_PATH

    # 3. Fall back to BE
    if code != _FALLBACK_CODE:
        log.info(
            "No profession curve file for '%s' — falling back to BE reference (proxy).",
            code,
        )
    return _get_be_fallback_path()


def has_dedicated_curves(country_code: str) -> bool:
    """
    Return True if the country has a real (non-stub) profession curve file.

    The legacy BE file (ICM_Professions_BE.json) is always treated as real data.
    Any other file is considered a stub if its JSON contains "stub": true,
    or if the country code appears in _STUB_COUNTRIES.

    Results are cached per country after the first call so that the JSON file
    is opened and parsed at most once per process lifetime.
    """
    code = (country_code or _FALLBACK_CODE).upper().strip()

    if code in _DEDICATED_CURVES_CACHE:
        return _DEDICATED_CURVES_CACHE[code]

    result = _compute_has_dedicated_curves(code)
    _DEDICATED_CURVES_CACHE[code] = result
    return result


def _compute_has_dedicated_curves(code: str) -> bool:
    """Internal: compute the has_dedicated_curves result without caching."""
    if code in _STUB_COUNTRIES:
        return False

    path = get_curve_path(code)

    if not path.exists():
        return False

    # Legacy BE is always real
    if path == _BE_LEGACY_PATH:
        return code == _FALLBACK_CODE

    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return not data.get("stub", False)
    except (OSError, json.JSONDecodeError) as exc:
        log.warning("Could not read curve file at %s: %s", path, exc)
        return False


def list_countries_with_dedicated_curves() -> list[str]:
    """Return ISO codes with validated (non-stub) profession curve data."""
    return [c for c in sorted(_SUPPORTED) if has_dedicated_curves(c)]


def _get_be_fallback_path() -> Path:
    """Return whichever BE path exists, preferring the standardised location."""
    standard_be = _CURVES_DIR / "professions_be.json"
    if standard_be.exists():
        return standard_be
    return _BE_LEGACY_PATH