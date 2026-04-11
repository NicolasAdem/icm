"""
engines/profession_curve_engine.py

Loads a country's profession income curve JSON once per country at first access,
then serves age-indexed income evaluations for all professions in that dataset.

Public interface
----------------
ProfessionCurveEngine.instance(country_code="BE")  -> engine
engine.has_profession(name)                         -> bool
engine.evaluate_income(name, age, start)            -> float
engine.get_profession(name)                         -> dict | None
engine.income_when_retired(name, start)             -> float
engine.average_growth_per_year(name)                -> float | None

Country awareness
-----------------
instance() accepts an optional country_code parameter (default "BE").
One engine instance is cached per country code.  File path resolution is
delegated to profession_curve_registry.py.

All existing callers that call ProfessionCurveEngine.instance() with no
arguments continue to receive the Belgian engine — zero behaviour change.

Currency conversion
-------------------
Non-EUR files (CH/CHF, DK/DKK, GB/GBP, NO/NOK, SE/SEK) are converted to EUR
in-memory during __init__, immediately after the JSON is loaded.  Every public
method therefore always returns EUR regardless of the source file's currency.
Conversion uses the shared CurrencyConverter singleton from data/currency_middleware.py,
which fetches live ECB rates on startup and falls back to hardcoded 2026-04 rates
if the network is unavailable.  The source JSON files are never modified.

JSON schema
-----------
{
  "professions": [
    {
      "name": "EMPLOYEE PRIVATE SECTOR",
      "income_at_start": 2800.0,
      "income_when_retired": 1400.0,
      "income_growth_per_year": 0.021,
      "income_curve": {
        "anchor_points": [
          {"age": 23, "gross_monthly": 2800.0},
          {"age": 28, "gross_monthly": 3197.6},
          ...
        ]
      }
    },
    ...
  ]
}

Stub files (data/profession_curves/professions_XX.json for non-BE countries)
contain "professions": [] — the engine loads them without error; has_profession()
returns False for every name; the simulator falls back to flat growth.  This is
correct documented behaviour until per-country data is sourced.

Design notes
------------
* Piecewise-linear interpolation over anchor_points is used for all archetypes.
* Proportional scaling: every curve value is multiplied by
      scale = user_income_at_career_start / profession_income_at_start
  so the growth shape comes from the data and the level from the user's input.
* Thread safety: each per-country instance is built once, then read-only.
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Optional

from model.utils import Utils

log = logging.getLogger("icm")


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------
class ProfessionCurveEngine:
    """
    Per-country engine that serves age-indexed income values.

    One instance is created and cached per country code.
    All monetary values returned by this engine are always in EUR.
    """

    # Per-country instance cache
    _instances: dict[str, "ProfessionCurveEngine"] = {}

    # ------------------------------------------------------------------
    # Singleton access
    # ------------------------------------------------------------------
    @classmethod
    def instance(cls, country_code: str = "BE") -> "ProfessionCurveEngine":
        """
        Return the cached engine for country_code, creating it on first access.

        Parameters
        ----------
        country_code : str
            ISO 3166-1 alpha-2 code.  Defaults to "BE" so existing callers
            that pass no argument are completely unaffected.
        """
        code = (country_code or "BE").upper().strip()
        if code not in cls._instances:
            path = cls._resolve_path(code)
            cls._instances[code] = cls(path)
        return cls._instances[code]

    @classmethod
    def _resolve_path(cls, country_code: str) -> Path:
        """
        Delegate path resolution to the registry.

        Import is deferred to avoid a circular-import risk at module load time.
        """
        try:
            from engines.profession_curve_registry import get_curve_path  # noqa: PLC0415
            return get_curve_path(country_code)
        except ImportError:
            # Registry not yet installed — fall back to legacy BE path so the
            # engine degrades gracefully on older installations.
            return Path(__file__).parent.parent / "data" / "ICM_Professions_BE.json"

    @classmethod
    def clear_cache(cls) -> None:
        """
        Flush the per-country instance cache.

        TESTING ONLY.  This method must not be called in production: it forces
        all engines to be rebuilt on the next request, causing a cold-start
        latency spike.  It is guarded by the ICM_TESTING environment variable.

        Raises
        ------
        RuntimeError — if called outside a testing environment.
        """
        import os
        if not os.environ.get("ICM_TESTING"):
            raise RuntimeError(
                "ProfessionCurveEngine.clear_cache() may only be called in "
                "test environments (set ICM_TESTING=1 to enable)."
            )
        cls._instances.clear()

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------
    def __init__(self, json_path: Path) -> None:
        self._professions: dict[str, dict] = {}  # normalised_name -> profession dict

        if not json_path.exists():
            log.warning(
                "Profession curve data file not found at %s. "
                "Income curve mode disabled; flat growth rate will be used for all professions.",
                json_path,
            )
            return

        with open(json_path, encoding="utf-8") as fh:
            payload = json.load(fh)

        for prof in payload.get("professions", []):
            key = self._normalise(prof["name"])
            # Sort anchor points once at load time so _interpolate_anchor_points
            # can iterate without re-sorting on every evaluation call.
            curve = prof.get("income_curve", {})
            if "anchor_points" in curve:
                curve["anchor_points"] = sorted(
                    curve["anchor_points"], key=lambda p: p["age"]
                )
            self._professions[key] = prof

        # If the file's native currency is not EUR, convert all monetary fields
        # to EUR in-memory right now.  Every public method therefore always
        # speaks EUR, making the rest of the codebase fully currency-agnostic.
        source_currency = payload.get("metadata", {}).get("currency", "EUR").upper()
        if source_currency != "EUR" and self._professions:
            self._apply_eur_conversion(source_currency)

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------
    def has_profession(self, name: str) -> bool:
        """Return True if name matches a known profession (case-insensitive)."""
        return self._normalise(name) in self._professions

    def get_profession(self, name: str) -> Optional[dict]:
        """Return the raw profession dict, or None if not matched."""
        return self._professions.get(self._normalise(name))

    def evaluate_income(
        self,
        profession_name: str,
        age_years: float,
        income_at_career_start: float,
    ) -> float:
        """
        Return gross monthly income (EUR) for profession_name at age_years,
        scaled to income_at_career_start.

        Returns income_at_career_start unchanged if the profession is unknown.
        """
        prof = self.get_profession(profession_name)
        if prof is None:
            return income_at_career_start

        anchor_at_career_start: float = prof["income_at_start"]
        scale = (
            income_at_career_start / anchor_at_career_start
            if anchor_at_career_start > 0
            else 1.0
        )

        curve_value = self._interpolate_anchor_points(
            anchor_points=prof["income_curve"]["anchor_points"],
            age=age_years,
        )

        return Utils.to_euro_amount(curve_value * scale)

    def income_when_retired(
        self,
        profession_name: str,
        income_at_career_start: float,
    ) -> float:
        """Return the scaled retirement income (EUR) for profession_name."""
        prof = self.get_profession(profession_name)
        if prof is None:
            return 0.0

        anchor_at_career_start: float = prof["income_at_start"]
        scale = (
            income_at_career_start / anchor_at_career_start
            if anchor_at_career_start > 0
            else 1.0
        )

        return Utils.to_euro_amount(prof["income_when_retired"] * scale)

    def average_growth_per_year(self, profession_name: str) -> Optional[float]:
        """
        Return the profession's average annual growth rate, or None if unknown.
        Useful for fallback initialisation when curve mode is disabled.
        """
        prof = self.get_profession(profession_name)
        if prof is None:
            return None
        return prof.get("income_growth_per_year")

    # ------------------------------------------------------------------
    # Currency conversion — called once in __init__ for non-EUR files
    # ------------------------------------------------------------------
    def _apply_eur_conversion(self, source_currency: str) -> None:
        """
        Convert all monetary fields in self._professions to EUR in-place.

        Called once at construction time for non-EUR countries:
            CH → CHF,  DK → DKK,  GB → GBP,  NO → NOK,  SE → SEK

        After this method returns, the engine always speaks EUR and the
        conversion is fully transparent to all callers.

        Fields converted per profession
        ────────────────────────────────
        income_at_start, income_at_peak, income_at_retirement,
        income_when_retired, average_gross_monthly,
        income_curve.anchor_points[*].gross_monthly

        Fields NOT converted (dimensionless ratios / ages)
        ────────────────────────────────────────────────────
        income_growth_per_year, total_growth_percent, career_span_years,
        age_of_start, age_of_retirement, group_insurance_employer_fraction
        """
        _MONETARY_FIELDS = (
            "income_at_start",
            "income_at_peak",
            "income_at_retirement",
            "income_when_retired",
            "average_gross_monthly",
        )

        try:
            from data.currency_middleware import get_converter  # noqa: PLC0415
            converter = get_converter()
        except Exception as exc:
            raise RuntimeError(
                f"[ProfessionCurveEngine] Currency converter unavailable for "
                f"{source_currency} → EUR conversion ({exc}). "
                f"Cannot construct engine: income_at_start and anchor points would "
                f"remain in {source_currency} while evaluate_income callers supply EUR, "
                f"producing scale errors of up to {source_currency}/EUR magnitude. "
                f"Check that currency_middleware.py is present in backend/data/."
            ) from exc

        for prof in self._professions.values():
            # Top-level monetary fields
            for field in _MONETARY_FIELDS:
                v = prof.get(field)
                if v is not None:
                    prof[field] = converter.to_eur(v, source_currency)
            # Anchor points
            for anchor in prof.get("income_curve", {}).get("anchor_points", []):
                v = anchor.get("gross_monthly")
                if v is not None:
                    anchor["gross_monthly"] = converter.to_eur(v, source_currency)

        log.info(
            "%d professions converted %s → EUR (source: %s, date: %s).",
            len(self._professions),
            source_currency,
            converter._rate_source,
            converter._rate_date or "fallback",
        )

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _normalise(name: str) -> str:
        """Lowercase, collapse whitespace — makes matching forgiving."""
        return re.sub(r"\s+", " ", name.strip().lower())

    @staticmethod
    def _interpolate_anchor_points(anchor_points: list[dict], age: float) -> float:
        """
        Piecewise-linear interpolation over anchor_points.
        Each point: {"age": int, "gross_monthly": float}.
        Clamps at both ends.

        Anchor points are guaranteed to be sorted by age (ascending) at
        construction time — do NOT sort here.
        """
        if not anchor_points:
            return 0.0

        points = anchor_points  # pre-sorted in __init__

        if age <= points[0]["age"]:
            return points[0]["gross_monthly"]
        if age >= points[-1]["age"]:
            return points[-1]["gross_monthly"]

        for i in range(len(points) - 1):
            lo, hi = points[i], points[i + 1]
            if lo["age"] <= age <= hi["age"]:
                span = hi["age"] - lo["age"]
                if span == 0:
                    return lo["gross_monthly"]
                t = (age - lo["age"]) / span
                return lo["gross_monthly"] + t * (hi["gross_monthly"] - lo["gross_monthly"])

        return points[-1]["gross_monthly"]