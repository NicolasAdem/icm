"""
model_bisection.py
Converted from BiSection.java

Full bisection algorithm with history tracking, convergence check,
and suggestion of the next candidate X value.
"""

from __future__ import annotations
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Optional
from .model_simple import PairXY

class BiSection:
    """
    Tracks (rate, is_feasible) pairs and converges on the highest rate
    that is still considered feasible (e.g. ROE ≤ 14 %).
    """

    def __init__(self):
        self.history: List[PairXY] = []
        self.suggestions: List[str] = []
        self.lowest_x_that_is_not_ok: Optional[Decimal] = None
        self.highest_x_that_is_ok: Optional[Decimal] = None

    def add_new_result(self, pair: PairXY) -> None:
        """Record one (x, y) result and update the tracked bounds."""
        if pair.x is None or pair.y is None:
            return
        self.history.append(pair)
        if pair.y:  # feasible / OK
            if self.highest_x_that_is_ok is None or self.highest_x_that_is_ok < pair.x:
                self.highest_x_that_is_ok = pair.x
        else:       # not OK
            if self.lowest_x_that_is_not_ok is None or self.lowest_x_that_is_not_ok > pair.x:
                self.lowest_x_that_is_not_ok = pair.x

    def has_converged_sufficiently(self, required_precision_for_x: Decimal) -> bool:
        """True when |lowest_not_ok - highest_ok| ≤ required_precision_for_x."""
        if self.lowest_x_that_is_not_ok is not None and self.highest_x_that_is_ok is not None:
            gap = abs(self.lowest_x_that_is_not_ok - self.highest_x_that_is_ok)
            return gap <= required_precision_for_x
        return False

    def get_best_x(self) -> Optional[Decimal]:
        """Midpoint of [highest_ok, lowest_not_ok], or None if either bound is missing.

        Fix S7: quantize is applied to the final midpoint, not to the sum
        before halving.  Quantizing the sum introduced a systematic rounding
        error of up to 0.5 × 10⁻¹⁰ in the returned midpoint.
        """
        if self.lowest_x_that_is_not_ok is not None and self.highest_x_that_is_ok is not None:
            midpoint = (self.lowest_x_that_is_not_ok + self.highest_x_that_is_ok) / Decimal("2")
            return midpoint.quantize(Decimal("0.0000000001"), rounding=ROUND_HALF_UP)
        return None

    def get_highest_x_that_is_ok(self) -> Optional[Decimal]:
        return self.highest_x_that_is_ok

    def suggest_new_x_value(self) -> Decimal:
        """
        Suggest the next rate to try:
        - If no 'not OK' value yet  → double the current OK value.
        - If no 'OK' value yet      → halve the current not-OK value.
        - Otherwise                 → return the midpoint (getBestX).

        Raises
        ------
        ValueError
            If no data points have been recorded yet.

        Caller responsibility — B1
        --------------------------
        The "no not-OK value yet" branch doubles the last OK value
        unconditionally.  If the feasibility boundary is very high (e.g. a
        small mortgage relative to income), successive doublings race upward
        before a "not OK" result is found.  The calling loop in app.py MUST
        cap iterations (e.g. max_iterations=50) to prevent a pathological
        run producing an astronomically large rate suggestion.
        """
        if self.lowest_x_that_is_not_ok is None:
            if self.highest_x_that_is_ok is None:
                raise ValueError(
                    "BiSection.suggest_new_x_value() called with no data points.  "
                    "Call add_new_result() with at least one PairXY before requesting a suggestion."
                )
            # Fix M7: do NOT round via to_euro_amount (2 d.p.) — interest rates
            # are not euro amounts.  Rounding 0.003 → 0.00 destroys the seed
            # precision and makes the bisection algorithm degenerate on sub-1% rates.
            return self.highest_x_that_is_ok * Decimal("2.0")
        if self.highest_x_that_is_ok is None:
            # Fix M7: same reasoning — preserve full Decimal precision.
            return self.lowest_x_that_is_not_ok * Decimal("0.5")
        best = self.get_best_x()
        if best is None:
            raise ValueError(
                "BiSection.suggest_new_x_value() could not compute midpoint.  "
                "Both bounds are set but get_best_x() returned None — this indicates an internal error."
            )
        return best

    def are_last_results_the_same(self, number_of_results_to_check: int) -> bool:
        """True when the last N history entries all have the same X value.

        Parameters
        ----------
        number_of_results_to_check : int
            Minimum meaningful value is 2 (comparing one entry to itself is
            always trivially true).  For n == 1 this method returns True when
            at least one result exists — a single-entry history is vacuously
            "all the same".  For n < 1 or an empty history, False is returned.

        Note — M8
        ---------
        This method is not called anywhere in the current codebase.  It was
        present in the Java original as a convergence guard but the Python
        port's calling loop in app.py uses has_converged_sufficiently() and
        an iteration cap instead.  Retained for API compatibility; remove if
        the Java parity requirement is ever dropped.
        """
        if number_of_results_to_check < 1:
            return False
        if number_of_results_to_check == 1:
            return len(self.history) >= 1
        if number_of_results_to_check <= len(self.history):
            tail = self.history[-number_of_results_to_check:]
            return all(tail[i].x == tail[i - 1].x for i in range(1, len(tail)))
        return False