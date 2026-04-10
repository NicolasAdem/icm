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
one-time warning is printed.
"""

from model.utils import Utils
from engines.profession_curve_engine import ProfessionCurveEngine


class SimulatorIncome:
    """
    Tracks a single income stream for a person over time.
    Some fields are fixed for the whole simulation; others update each month.
    """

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
        self._income_at_career_start = amount
        self._curve_mode_warning_issued = False

        if profession_name is not None:
            engine = ProfessionCurveEngine.instance(country_code)
            if engine.has_profession(profession_name):
                self._use_curve = True
                self._profession_name = profession_name
                self._curve_engine = engine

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
        # M16 fix: replaced assert statements with explicit raises.
        # assert is silently disabled under python -O (common in production
        # Flask deployments), which would cause a confusing AttributeError
        # later rather than a clear error here.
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
                print(
                    f"[SimulatorIncome] WARNING: situation_person has no "
                    f"'age_in_years_decimal' or 'age_in_years' "
                    f"attribute.  Curve mode for '{self._profession_name}' falling back "
                    f"to flat growth rate for this tick.  Add age_in_years to "
                    f"SimulatorLifeOfPerson to resolve."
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