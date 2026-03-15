"""
engines/profession_curve_engine.py

Loads ICM_Professions_BE.json once at startup and provides age-indexed income
evaluation for all 54 Belgian professions.

Public interface
----------------
ProfessionCurveEngine.instance()          -> singleton
engine.has_profession(name)               -> bool
engine.evaluate_income(name, age, start)  -> float  (gross monthly, scaled)
engine.get_profession(name)               -> dict | None
engine.income_when_retired(name, start)   -> float  (scaled retirement income)

Design notes
------------
* Piecewise-linear interpolation over anchor_points is used for ALL archetypes.
  This is archetype-agnostic, accurate to the empirical data, and robust at the
  curve boundaries without any special-casing per formula.

* Proportional scaling: the user's declared income at career start may differ
  from the profession average.  Every curve value is multiplied by
      scale = user_income_at_career_start / profession_income_at_start
  so the growth *shape* comes from the data while the absolute level comes from
  the user's input.

* Thread safety: the singleton is built once; after that it is read-only.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional

from model.utils import Utils


# ---------------------------------------------------------------------------
# Path resolution
# ---------------------------------------------------------------------------
_DATA_PATH = Path(__file__).parent.parent / "data" / "ICM_Professions_BE.json"


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------
class ProfessionCurveEngine:
    """
    Singleton that serves age-indexed income values for Belgian professions.

    Usage
    -----
    engine = ProfessionCurveEngine.instance()
    if engine.has_profession("Software Developer"):
        gross = engine.evaluate_income("Software Developer", age=34.5, income_at_career_start=3200.0)
    """

    _instance: Optional["ProfessionCurveEngine"] = None

    # ------------------------------------------------------------------
    # Singleton access
    # ------------------------------------------------------------------
    @classmethod
    def instance(cls) -> "ProfessionCurveEngine":
        if cls._instance is None:
            cls._instance = cls(_DATA_PATH)
        return cls._instance

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------
    def __init__(self, json_path: Path) -> None:
        self._professions: dict[str, dict] = {}  # normalised_name -> profession dict

        if not json_path.exists():
            # Graceful degradation: engine is empty; all callers fall back to
            # flat-growth mode.  A warning is printed once so it is visible in
            # server logs without raising.
            print(
                f"[ProfessionCurveEngine] WARNING: data file not found at {json_path}. "
                "Income curve mode disabled; flat growth rate will be used for all professions."
            )
            return

        with open(json_path, encoding="utf-8") as fh:
            payload = json.load(fh)

        for prof in payload.get("professions", []):
            key = self._normalise(prof["name"])
            self._professions[key] = prof

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------
    def has_profession(self, name: str) -> bool:
        """Return True if *name* matches a known profession (case-insensitive)."""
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
        Return the gross monthly income for *profession_name* at *age_years*,
        scaled so that the profession's career-start income maps to
        *income_at_career_start*.

        Parameters
        ----------
        profession_name     : matches a known profession name (case-insensitive)
        age_years           : current age in decimal years, e.g. 34.5
        income_at_career_start : user's declared gross monthly at career start

        Returns
        -------
        Gross monthly income in EUR, rounded to the nearest euro cent.
        Returns *income_at_career_start* unchanged if the profession is unknown.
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
        """
        Return the scaled retirement income for *profession_name*.

        This is the profession's empirical post-retirement income
        (pension + group insurance), scaled by the same factor used for
        in-career income.
        """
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
        Return the profession's average annual income growth rate (decimal),
        or None if the profession is not matched.

        Useful for fallback initialisation when curve mode is disabled.
        """
        prof = self.get_profession(profession_name)
        if prof is None:
            return None
        return prof.get("income_growth_per_year")

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _normalise(name: str) -> str:
        """Lowercase, collapse whitespace, strip — makes matching forgiving."""
        return re.sub(r"\s+", " ", name.strip().lower())

    @staticmethod
    def _interpolate_anchor_points(anchor_points: list[dict], age: float) -> float:
        """
        Piecewise-linear interpolation over anchor_points.

        Each anchor point is {"age": <int>, "gross_monthly": <float>}.
        Ages below the first anchor clamp to the first value.
        Ages above the last anchor clamp to the last value.
        """
        if not anchor_points:
            return 0.0

        # Sort defensively (they should already be ordered, but be safe).
        points = sorted(anchor_points, key=lambda p: p["age"])

        if age <= points[0]["age"]:
            return points[0]["gross_monthly"]

        if age >= points[-1]["age"]:
            return points[-1]["gross_monthly"]

        # Find the bracket [p_lo, p_hi] that contains age.
        for i in range(len(points) - 1):
            lo = points[i]
            hi = points[i + 1]
            if lo["age"] <= age <= hi["age"]:
                span = hi["age"] - lo["age"]
                if span == 0:
                    return lo["gross_monthly"]
                t = (age - lo["age"]) / span
                return lo["gross_monthly"] + t * (hi["gross_monthly"] - lo["gross_monthly"])

        # Should never reach here.
        return points[-1]["gross_monthly"]