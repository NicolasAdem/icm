"""
simulator_income.py
Converted from SimulatorIncome.java

Sprint E / Raichu: age-indexed income trajectories via ProfessionCurveEngine,
with per-country curve selection via profession_curve_registry.

Backward compatibility
----------------------
All existing call sites that do NOT pass profession_name or country_code to
initialize() are completely unaffected.  country_code defaults to "BE".

Curve mode activation
---------------------
Pass profession_name (and optionally country_code) to initialize().  If the name
matches a profession in the country's curve file, income will be derived from the
empirical age-indexed curve each month rather than from a flat growth multiplier.

The user's declared income at career start is the scaling baseline: the curve's
shape comes from the data; the level from the user's input.

Caller responsibility
---------------------
Wherever SimulatorIncome.initialize() is called for each income stream, pass:

    sim_income.initialize(
        ...,
        profession_name = income.profession,
        country_code    = getattr(input_obj, "country", "BE"),
    )

Assumption on situation_person
-------------------------------
Curve mode reads situation_person.age_in_years (float property).
This must be provided by SimulatorLifeOfPerson.  If the attribute is absent
(AttributeError), income falls back to flat growth for that tick and a
one-time warning is logged.
"""

import logging

from model.utils import Utils
from engines.profession_curve_engine import ProfessionCurveEngine

log = logging.getLogger("icm")


class SimulatorIncome:
    """
    Tracks a single income stream for a person over time.
    Some fields are fixed for the whole simulation; others update each month.
    """

    # Class-level audit trail: every (profession, country) that was declared
    # on an income stream but did NOT activate curve mode.  Appended in
    # initialize(); tests and diagnostics can inspect or clear it.  Bounded
    # in practice by the number of income streams per process; cleared by
    # test fixtures between cases.
    unmatched_professions: list[dict] = []

    def __init__(self):
        self.name: str | None = None                    # fixed for all periods
        self.amount: float = 0.0                        # changes each period
        self.amount_after_retirement: float = 0.0       # changes each period
        self.has_retired: bool = False                  # changes each period
        self.amount_total: float = 0.0                  # changes each period
        self.growth_per_month: float = 0.0              # fixed for all periods
        self.growth_per_month_after_retirement: float = 0.0  # fixed for all periods
        self.income_retirement_fraction: float = 0.0    # fixed for all periods
        self.income_when_retired: float = 0.0           # changes each period
        self.group_insurance_employer: float = 0.0      # changes each period

        # --- curve mode (Sprint E) ---
        # Set during initialize() when a matching profession is found.
        self._use_curve: bool = False
        self._profession_name: str | None = None
        self._income_at_career_start: float = 0.0       # user's declared start income
        self._curve_engine: ProfessionCurveEngine | None = None
        self._curve_mode_warning_issued: bool = False   # guard for one-time warning

    def initialize(
        self,
        name: str,
        amount: float,
        growth_per_month: float,
        growth_per_month_after_retirement: float,
        income_retirement_fraction: float,
        income_when_retired: float,
        group_insurance_employer: float,
        profession_name: str | None = None,
        country_code: str = "BE",
        income_at_career_start_gross: float | None = None,
        current_age_years: float | None = None,
    ) -> None:
        """
        Initialise the income stream.

        Parameters
        ----------
        name, amount, growth_per_month, growth_per_month_after_retirement,
        income_retirement_fraction, income_when_retired, group_insurance_employer
            — identical to the original interface; unchanged callers work as before.

        profession_name : str | None
            When provided, the engine attempts to match this name against the
            country's profession curve file.  On a successful match, income will
            follow the empirical age-indexed curve instead of the flat growth rate.
            Pass None (default) to retain legacy flat-growth behaviour.

        country_code : str
            ISO 3166-1 alpha-2 code (default "BE").  Selects which country's
            curve file the engine loads.  Callers that do not pass this parameter
            receive the Belgian engine — zero behaviour change.

        income_at_career_start_gross : float | None
            The client's declared gross income at the start of the simulation,
            before any tax-engine or weight-based conversion.  Used exclusively
            as the scaling baseline for ProfessionCurveEngine.evaluate_income().

            Profession curve anchor points are expressed in gross monthly income.
            Using the post-tax net amount as the scaling baseline would produce a
            scale factor of net/gross rather than gross/gross, systematically
            underestimating curve-derived income for all professions where
            gross > net (i.e. all employed/SE types).

            Pass the raw declared gross amount when curve mode may activate
            (i.e. whenever profession_name is not None).  Passing None (default)
            falls back to ``amount`` for full backward compatibility with callers
            that do not pass profession_name.
        """
        self.name = name
        self.amount = amount
        self.amount_after_retirement = 0.0
        self.has_retired = False
        self.amount_total = 0.0
        self.growth_per_month = growth_per_month
        self.growth_per_month_after_retirement = growth_per_month_after_retirement
        self.income_retirement_fraction = income_retirement_fraction
        self.income_when_retired = income_when_retired
        self.group_insurance_employer = group_insurance_employer

        # --- curve mode setup ---
        self._use_curve = False
        self._profession_name = None
        # Profession curve anchor points are gross monthly figures.  Use the
        # declared gross amount as the scaling baseline so the scale is
        # gross/gross rather than net/gross (which would underestimate income
        # by ~20% for employed/SE types).  Falls back to `amount` when no
        # gross figure is provided, preserving backward compatibility.
        self._income_at_career_start = (
            income_at_career_start_gross
            if income_at_career_start_gross is not None
            else amount
        )
        self._curve_mode_warning_issued = False

        if profession_name is not None:
            engine = ProfessionCurveEngine.instance(country_code)
            if engine.has_profession(profession_name):
                self._use_curve = True
                self._profession_name = profession_name
                self._curve_engine = engine
                # SEMANTIC ANCHOR FIX (2026-07): the declared gross income is
                # what the client earns TODAY, at current_age_years — not at
                # career start.  Recalibrate the scaling baseline so the curve
                # reproduces the declared income at the current age and only
                # supplies the SHAPE of past/future progression.  Without
                # this, a mid-career client's income is inflated by the full
                # career progression from month 0 (~+60% for a 48-year-old),
                # exploding simulated net worth several-fold.
                if current_age_years is not None:
                    # Anchor on the NET amount, not the gross.  The curve's
                    # anchor points are gross figures, but only the SHAPE
                    # (curve(age)/curve(current_age)) is used once we
                    # recalibrate — and the shape is scale-invariant.
                    # Anchoring on gross would make every subsequent monthly
                    # evaluation return gross-scale income into a pipeline
                    # that runs on net, silently granting the client the
                    # gross/net gap (~+23%) as free income (observed 2026-07:
                    # +27% income jump within 5 sim-years on input1).
                    # Approximation note: this applies today's average
                    # net/gross ratio across the whole trajectory; exact
                    # progressive-tax netting per age would require running
                    # the tax engine every month.
                    recalibrated = engine.career_start_equivalent(
                        profession_name,
                        current_age_years,
                        amount,
                    )
                    if recalibrated is not None:
                        self._income_at_career_start = recalibrated
                    else:
                        log.warning(
                            "career_start_equivalent returned None for "
                            "profession '%s' at age %.1f — declared income "
                            "will be treated as career-start income (may "
                            "overstate mid-career trajectories).",
                            profession_name, current_age_years,
                        )
            else:
                # A profession was declared but matched nothing — income will
                # silently run on flat growth, which degrades the model's core
                # value proposition without any visible symptom.  This exact
                # failure mode hid for months ("EMPLOYEE PRIVATE SECTOR" was
                # not in the BE curve file).  Warn loudly so it can never
                # hide again; the audit list makes it machine-checkable.
                log.warning(
                    "Profession '%s' (country=%s) not found in curve file — "
                    "curve mode NOT active for this income stream; falling "
                    "back to flat growth. If this is a generic archetype, "
                    "add it to ProfessionCurveEngine._ALIASES or "
                    "_AGGREGATE_SPECS.",
                    profession_name, country_code,
                )
                SimulatorIncome.unmatched_professions.append(
                    {"profession": profession_name, "country": country_code}
                )

    def is_valid(self) -> bool:
        return True

    def is_professional(self) -> bool:
        return Utils.is_professional(self.name)

    def is_professional_with_retirement_part(self) -> bool:
        return Utils.is_professional_with_retirement_part(self.name)

    # ------------------------------------------------------------------
    # Core monthly step
    # ------------------------------------------------------------------
    def move_to_next_month(self, situation_person) -> None:
        """Advance the income by one month, handling retirement transitions and growth."""
        if self._use_curve:
            self._move_to_next_month_curve(situation_person)
        else:
            self._move_to_next_month_flat(situation_person)

    # ------------------------------------------------------------------
    # Curve mode
    # ------------------------------------------------------------------
    def _move_to_next_month_curve(self, situation_person) -> None:
        """
        Curve-mode monthly step.

        Income is set each month by evaluating the profession's age-indexed
        curve at the person's current age, scaled to the user's career-start
        income.  This replaces the flat growth-rate multiply entirely.

        Retirement handling mirrors the flat-growth logic:
        - On the first retired month: record amount_after_retirement from the
          profession's scaled retirement income (with a floor of income_when_retired).
        - Post-retirement: apply growth_per_month_after_retirement as before
          for professions that have a retirement income component; otherwise
          set amount to 0.
        """
        # Guard against a broken initialisation state: _use_curve should only
        # be True when both _curve_engine and _profession_name are set.  Using
        # assert would be silently disabled under python -O, so we raise explicitly.
        if self._curve_engine is None:
            raise ValueError(
                "SimulatorIncome._move_to_next_month_curve: _curve_engine is None "
                "but _use_curve is True.  This is an initialisation bug."
            )
        if self._profession_name is None:
            raise ValueError(
                "SimulatorIncome._move_to_next_month_curve: _profession_name is None "
                "but _use_curve is True.  This is an initialisation bug."
            )

        # Step 1: retirement transition
        if not self.has_retired:
            if situation_person.has_retired():
                self._transition_to_retirement_curve()
                self.has_retired = True

        # Step 2: determine this month's income
        if not self.has_retired:
            # Read current age from situation_person.
            # SimulatorLifeOfPerson must expose age_in_years as a property or attribute.
            age = self._get_age_years(situation_person)
            if age is not None:
                self.amount = self._curve_engine.evaluate_income(
                    self._profession_name,
                    age,
                    self._income_at_career_start,
                )
            else:
                # Age unavailable — fall back to flat growth for this tick only.
                self._apply_flat_growth_pre_retirement()

        else:
            # Post-retirement: mirror flat-growth logic exactly.
            if self.is_professional():
                if self.is_professional_with_retirement_part():
                    amount_to_add = (
                        self.amount_after_retirement * self.growth_per_month_after_retirement
                    )
                    amount_to_add = Utils.to_euro_amount(amount_to_add)
                    self.amount_after_retirement += amount_to_add
                    self.amount = self.amount_after_retirement
                else:
                    self.amount = 0.0
            else:
                amount_to_add = self.amount * self.growth_per_month
                amount_to_add = Utils.to_euro_amount(amount_to_add)
                self.amount += amount_to_add

        self.amount_total += self.amount

    def _transition_to_retirement_curve(self) -> None:
        """
        Set amount_after_retirement using the profession's empirical retirement
        income (scaled), with the user-provided income_when_retired as a floor.

        This replaces _calculate_income_when_retired() in curve mode.
        """
        if self._curve_engine is None:
            raise ValueError(
                "SimulatorIncome._transition_to_retirement_curve: _curve_engine is None."
            )
        if self._profession_name is None:
            raise ValueError(
                "SimulatorIncome._transition_to_retirement_curve: _profession_name is None."
            )

        scaled_retirement = self._curve_engine.income_when_retired(
            self._profession_name,
            self._income_at_career_start,
        )
        # Apply the same floor logic as the original: max of scaled curve value
        # and the user-declared minimum retirement income.
        self.amount_after_retirement = Utils.to_euro_amount(
            max(scaled_retirement, self.income_when_retired)
        )

    def _get_age_years(self, situation_person) -> float | None:
        """
        Extract the person's current age (decimal years) from situation_person.

        Tries the month-precise age attribute first, then falls back to
        age_in_years (SimulatorLifeOfPerson convention).  Emits a one-time
        warning and returns None if unavailable, which triggers a flat-growth
        fallback for that month only.
        """
        try:
            return float(situation_person.age_in_years_decimal)
        except AttributeError:
            pass
        try:
            return float(situation_person.age_in_years)
        except AttributeError:
            if not self._curve_mode_warning_issued:
                log.warning(
                    "situation_person has no 'age_in_years_decimal' or 'age_in_years' "
                    "attribute.  Curve mode for '%s' falling back to flat growth for "
                    "this tick.  Add age_in_years to SimulatorLifeOfPerson to resolve.",
                    self._profession_name,
                )
                self._curve_mode_warning_issued = True
            return None

    def _apply_flat_growth_pre_retirement(self) -> None:
        """Apply the original flat-growth multiply (used only as a fallback)."""
        amount_to_add = self.amount * self.growth_per_month
        amount_to_add = Utils.to_euro_amount(amount_to_add)
        self.amount += amount_to_add

    # ------------------------------------------------------------------
    # Original flat-growth mode (unchanged)
    # ------------------------------------------------------------------
    def _move_to_next_month_flat(self, situation_person) -> None:
        """Original flat-growth logic, untouched."""
        # step 1: check retirement situation
        if not self.has_retired:
            if situation_person.has_retired():
                self.amount_after_retirement = self._calculate_income_when_retired()
                self.amount_after_retirement = Utils.to_euro_amount(self.amount_after_retirement)
                self.has_retired = True

        # step 2: let income grow
        amount_to_add_due_to_growth = 0.0
        if not self.has_retired:
            # all incomes grow
            amount_to_add_due_to_growth = self.amount * self.growth_per_month
            amount_to_add_due_to_growth = Utils.to_euro_amount(amount_to_add_due_to_growth)
            self.amount += amount_to_add_due_to_growth
        else:
            # some professional incomes stop, some grow differently, others grow
            if self.is_professional():
                if self.is_professional_with_retirement_part():
                    amount_to_add_due_to_growth = (
                        self.amount_after_retirement * self.growth_per_month_after_retirement
                    )
                    amount_to_add_due_to_growth = Utils.to_euro_amount(amount_to_add_due_to_growth)
                    self.amount_after_retirement += amount_to_add_due_to_growth
                    self.amount = self.amount_after_retirement
                else:
                    self.amount = 0.0
            else:
                amount_to_add_due_to_growth = self.amount * self.growth_per_month
                amount_to_add_due_to_growth = Utils.to_euro_amount(amount_to_add_due_to_growth)
                self.amount += amount_to_add_due_to_growth

        self.amount_total += self.amount

    def _calculate_income_when_retired(self) -> float:
        return max(self.amount * self.income_retirement_fraction, self.income_when_retired)