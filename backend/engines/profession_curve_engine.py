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

        # Synthesise generic archetype entries (e.g. "employee private sector")
        # as blends of the concrete professions.  Must run AFTER currency
        # conversion so the aggregates are computed from EUR figures.
        if self._professions:
            self._synthesise_aggregates()

    # ------------------------------------------------------------------
    # Generic archetype synthesis
    # ------------------------------------------------------------------
    #
    # WHY: real inputs (frontend dropdown, input1.json) frequently declare
    # generic professions such as "EMPLOYEE PRIVATE SECTOR".  The curve files
    # contain only concrete professions ("nurse", "electrician", ...), so
    # curve mode silently never fired for these — the single most common
    # client profile ran on flat growth while the model's flagship feature
    # sat idle (discovered 2026-04, root-caused and fixed 2026-07).
    #
    # HOW: each generic archetype is the normalised-shape average of its
    # constituent professions, grouped by the curve file's own
    # employment_type field.  "Normalised-shape" means every constituent
    # curve is first divided by its own income_at_start, the shapes are
    # averaged on a common age grid, and the result is re-anchored to the
    # constituents' mean starting income.  This is scale-invariant — exactly
    # matching how evaluate_income() consumes curves (it rescales to the
    # client's declared income anyway), so no profession's absolute salary
    # level biases the blend.  No numbers are invented: every figure is
    # derived from the empirical constituent curves.
    _AGGREGATE_SPECS: dict[str, tuple[str, str]] = {
        # synthetic_key: (employment_type filter, display name)
        "employee private sector": ("EMPLOYEESALARY",      "Employee Private Sector (aggregate)"),
        "employee public sector":  ("CIVILSERVANT",        "Employee Public Sector (aggregate)"),
        "independent":             ("SELFEMPLOYEDINCOME",  "Independent (aggregate)"),
    }

    # Alias -> canonical key (all normalised).  Covers the labels the
    # frontend and historical inputs are known to use, in EN/NL/FR.
    _ALIASES: dict[str, str] = {
        "employee":                    "employee private sector",
        "private sector employee":     "employee private sector",
        "bediende":                    "employee private sector",
        "employé":                     "employee private sector",
        "werknemer":                   "employee private sector",
        "civil servant":               "employee public sector",
        "public sector employee":      "employee public sector",
        "ambtenaar":                   "employee public sector",
        "fonctionnaire":               "employee public sector",
        "self-employed":               "independent",
        "self employed":               "independent",
        "zelfstandige":                "independent",
        "indépendant":                 "independent",
        "independant":                 "independent",
        "freelancer":                  "independent",
        # Item-B5 fix (2026-07-04): the frontend STATIC_PROFESSIONS fallback
        # list (frontend/js/state.js) — the classic Belgian bank taxonomy —
        # had 8 of 11 labels resolving NOWHERE (89 unresolved label×country
        # pairs across the 11 curve countries), silently degrading to flat
        # growth whenever the backend catalog endpoint was unavailable or a
        # historical payload used these labels. Aliases map to the three
        # synthesised aggregates because those are the only keys guaranteed
        # to exist in every country pack (concrete targets are patchy:
        # NL lacks "accountant", GB lacks "lawyer", etc.). Remember that a
        # concrete profession with the alias's literal name always wins, so
        # these are inert wherever a country pack defines the label itself.
        # Guard: tests/test_static_professions_fallback.py (parses state.js,
        # so frontend and engine cannot drift apart again).
        "executive private sector":    "employee private sector",
        "manual worker private sector": "employee private sector",
        "accountant or tax consultant": "independent",
        "practitioner":                "independent",
        "specialist":                  "independent",
        "company director (independent)": "independent",
        "businessman":                 "independent",
        "other liberal profession":    "independent",
        # GB has no "lawyer" (it has barrister/solicitor); everywhere else
        # the concrete "lawyer" entry wins and this alias never fires.
        "lawyer":                      "solicitor",
    }

    _AGE_GRID = list(range(20, 71, 5))

    def _synthesise_aggregates(self) -> None:
        for agg_key, (emp_type, display) in self._AGGREGATE_SPECS.items():
            if agg_key in self._professions:
                continue  # a concrete entry with this name wins — never overwrite
            members = [
                p for p in self._professions.values()
                if (p.get("employment_type") or "").upper() == emp_type
                and not p.get("_synthetic")
                and p.get("income_at_start")
                and p.get("income_curve", {}).get("anchor_points")
            ]
            if len(members) < 3:
                log.warning(
                    "Cannot synthesise aggregate profession '%s': only %d "
                    "constituent(s) with employment_type=%s. Generic inputs "
                    "using this archetype will fall back to flat growth.",
                    agg_key, len(members), emp_type,
                )
                continue

            mean_start = sum(p["income_at_start"] for p in members) / len(members)
            anchor_points = []
            for age in self._AGE_GRID:
                shapes = [
                    self._interpolate_anchor_points(
                        anchor_points=p["income_curve"]["anchor_points"], age=age
                    ) / p["income_at_start"]
                    for p in members
                ]
                anchor_points.append({
                    "age": age,
                    "gross_monthly": round(mean_start * sum(shapes) / len(shapes), 2),
                })

            mean_ratio_retired = sum(
                (p.get("income_when_retired") or 0.0) / p["income_at_start"]
                for p in members
            ) / len(members)
            growths = [
                p["income_growth_per_year"] for p in members
                if p.get("income_growth_per_year") is not None
            ]

            self._professions[agg_key] = {
                "name": display,
                "_synthetic": True,
                "_derived_from": sorted(p["name"] for p in members),
                "_derivation": (
                    "Normalised-shape mean of the constituent professions' "
                    "empirical anchor curves, re-anchored to their mean "
                    "starting income. Derived at engine load time; refreshes "
                    "automatically when the curve file changes."
                ),
                "sector": "Aggregate",
                "employment_type": emp_type,
                "income_at_start": round(mean_start, 2),
                "income_when_retired": round(mean_start * mean_ratio_retired, 2),
                "income_growth_per_year": (
                    sum(growths) / len(growths) if growths else None
                ),
                "income_curve": {
                    "archetype": "aggregate",
                    "anchor_points": anchor_points,
                },
            }
            log.info(
                "Synthesised aggregate profession '%s' from %d constituents "
                "(employment_type=%s).",
                agg_key, len(members), emp_type,
            )

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------
    def all_professions(self) -> list[dict]:
        """Return every loaded profession dict, including synthesised
        aggregates, in EUR.  Single source of truth for the API's
        profession catalog — do not re-read the curve file from disk."""
        return list(self._professions.values())

    def has_profession(self, name: str) -> bool:
        """Return True if name matches a known profession (case-insensitive)."""
        return self._resolve_key(name) in self._professions

    def get_profession(self, name: str) -> Optional[dict]:
        """Return the raw profession dict, or None if not matched."""
        return self._professions.get(self._resolve_key(name))

    def _resolve_key(self, name: str) -> str:
        """Normalise, then map known aliases to their canonical key.

        A concrete profession with the alias's literal name always wins:
        alias mapping only applies when the normalised name is NOT already
        a key in the loaded professions.
        """
        key = self._normalise(name)
        if key in self._professions:
            return key
        return self._ALIASES.get(key, key)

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

    def career_start_equivalent(
        self,
        profession_name: str,
        age_years: float,
        income_at_age: float,
    ) -> Optional[float]:
        """
        Map an income OBSERVED AT age_years back to its career-start
        equivalent on this profession's curve.

        This is the inverse of evaluate_income's scaling.  It exists because
        clients declare what they earn TODAY, at their current age — not what
        they earned at 22.  Feeding today's income directly into
        evaluate_income as the career-start baseline re-applies the entire
        career progression on top of it (a ~50-70% overstatement for a
        mid-career client, which compounds into a multi-hundred-thousand-euro
        net-worth explosion over a 40-year simulation — observed 2026-07 when
        curve mode first activated on the regression fixture).

        Returns None if the profession is unknown or the curve value at
        age_years is not positive.
        """
        prof = self.get_profession(profession_name)
        if prof is None:
            return None
        curve_at_age = self._interpolate_anchor_points(
            anchor_points=prof["income_curve"]["anchor_points"],
            age=age_years,
        )
        if curve_at_age is None or curve_at_age <= 0:
            return None
        anchor_start = prof.get("income_at_start") or 0.0
        if anchor_start <= 0:
            return None
        return income_at_age * anchor_start / curve_at_age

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