"""
simulator_cost_to_live.py
Converted from SimulatorCostToLive.java — extended with the aspect-based
structural cost-of-life model (v2).

Two models are available, selected by Parameters.cost_to_live_model
(JSON key "CostToLiveModel"):

  "sigmoid"  (default) — the original top-down model: monthly expenses are
             income × (1 − fraction_available) where fraction_available is an
             empirical sigmoid of age and income, floored by a household-size
             minimum. Behaviour is bit-for-bit identical to the previous
             implementation, so all existing golden outputs remain valid
             until the switch is flipped.

  "aspects"  — the bottom-up structural model: expenses are built from seven
             configurable aspects (housing, dailyLife, health, mobility,
             communication, leisureTime, education), each with family-level
             and per-person components scaled by two behavioural indices:
             complexity (rises with income and household size) and luxury
             (rises with income, falls with household size). Aspect base
             amounts follow a configurable inflation schedule, and the total
             is clamped by absolute and fraction-of-income thresholds.
             Parameters come from Parameters.cost_of_life_aspects (JSON key
             "CostOfLifeAspects"), whose schema is identical to the
             standalone prototype's cost_of_life.json, so existing
             calibration files drop in unchanged — and can be overridden per
             country via config/countries/{cc}.json.

Country-calibration note (sigmoid model)
----------------------------------------
_calculate_fraction_available() uses a bounded-exponential savings-fraction
curve anchored at a reference income level (self._income_reference): the NET
monthly income at which household saving begins (f = 0). The default of
€1,840/month was fitted against Statbel HBS 2024 Belgian data (C13
recalibration, 2026-07-06; see backend/data/hbs_2024/refit_report.json).
Countries with structurally different income scales (NO, CH, LU, DK, GB)
should override this via CostToLiveIncomeReference in their country JSON
file; note only Belgium is empirically calibrated.
"""

import math
import warnings

from model.utils import Utils

# Monthly rates are rounded to this precision before compounding, mirroring
# the standalone prototype (utilities.NUMBER_OF_DIGITS_FOR_FLOAT) so the
# aspect model reproduces its reference outputs to the cent.
_NUMBER_OF_DIGITS_FOR_RATE = 8

_REQUIRED_ASPECT_KEYS = (
    "weight",
    "familyMinimum",
    "familyAddOnIfComplexityIsMax",
    "familyAddOnIfLuxuryIsMax",
    "personMinimum",
    "personParameterIfComplexityIsMax",
    "personParameterIfLuxuryIsMax",
)


def _interpolate_from_table(table: dict, x_value: float) -> float:
    """
    Piecewise-linear interpolation over a {str(x): y} table with flat
    extrapolation beyond the smallest/largest x.

    Pure-Python replacement for the prototype's scipy.interpolate.interp1d:
    no numpy/scipy dependency, and keys are sorted numerically so correctness
    no longer depends on JSON key order.
    """
    if not table:
        return 0.0
    points = sorted((float(k), float(v)) for k, v in table.items())
    if x_value <= points[0][0]:
        return points[0][1]
    if x_value >= points[-1][0]:
        return points[-1][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x_value <= x1:
            if x1 == x0:
                return y0
            return y0 + (y1 - y0) * (x_value - x0) / (x1 - x0)
    return points[-1][1]  # unreachable, defensive


class _CostOfLifeAspect:
    """One expense aspect (housing, dailyLife, ...) of the structural model."""

    def __init__(self, aspect_id: str, config: dict) -> None:
        self.id: str = aspect_id
        self.weight: float = float(config["weight"])
        self.family_minimum: float = float(config["familyMinimum"])
        self.family_add_on_if_complexity_is_max: float = float(config["familyAddOnIfComplexityIsMax"])
        self.family_add_on_if_luxury_is_max: float = float(config["familyAddOnIfLuxuryIsMax"])
        self.person_minimum: float = float(config["personMinimum"])
        self.person_add_on_if_complexity_is_max: float = float(config["personParameterIfComplexityIsMax"])
        self.person_add_on_if_luxury_is_max: float = float(config["personParameterIfLuxuryIsMax"])
        self.person_age_in_months_min: int = int(config.get("personAgeInMonthsMin", 0))
        self.person_age_in_months_max: int = int(config.get("personAgeInMonthsMax", 120 * 12))
        self.expenses_family: float = 0.0
        self.expenses_persons: float = 0.0
        self.expenses: float = 0.0

    def adjust_for_inflation(self, rate_per_month: float) -> None:
        self.family_minimum = Utils.to_euro_amount(self.family_minimum * (1.0 + rate_per_month))
        self.family_add_on_if_complexity_is_max = Utils.to_euro_amount(
            self.family_add_on_if_complexity_is_max * (1.0 + rate_per_month)
        )
        self.person_minimum = Utils.to_euro_amount(self.person_minimum * (1.0 + rate_per_month))
        self.person_add_on_if_complexity_is_max = Utils.to_euro_amount(
            self.person_add_on_if_complexity_is_max * (1.0 + rate_per_month)
        )

    def deflate(self, rate_per_month: float) -> None:
        """Inverse of adjust_for_inflation — used by the acquired back-cast."""
        self.family_minimum = Utils.to_euro_amount(self.family_minimum / (1.0 + rate_per_month))
        self.family_add_on_if_complexity_is_max = Utils.to_euro_amount(
            self.family_add_on_if_complexity_is_max / (1.0 + rate_per_month)
        )
        self.person_minimum = Utils.to_euro_amount(self.person_minimum / (1.0 + rate_per_month))
        self.person_add_on_if_complexity_is_max = Utils.to_euro_amount(
            self.person_add_on_if_complexity_is_max / (1.0 + rate_per_month)
        )

    def calculate_expenses(
        self, person_ages_and_weights: list, complexity: float, luxury: float
    ) -> float:
        """
        person_ages_and_weights: list of (age_in_months, weight) tuples for
        every person in the household. Rounding order replicates the
        standalone prototype exactly (cent-level parity with its reference
        outputs).
        """
        self.expenses_family = Utils.to_euro_amount(
            self.family_minimum + Utils.to_euro_amount(complexity * self.family_add_on_if_complexity_is_max)
        )
        self.expenses_family = Utils.to_euro_amount(
            self.expenses_family * (1.0 + luxury * self.family_add_on_if_luxury_is_max)
        )
        self.expenses_persons = 0.0
        for age_in_months, weight in person_ages_and_weights:
            if self.person_age_in_months_min <= age_in_months <= self.person_age_in_months_max:
                expenses_person = Utils.to_euro_amount(
                    self.person_minimum
                    + Utils.to_euro_amount(complexity * self.person_add_on_if_complexity_is_max)
                )
                expenses_person = Utils.to_euro_amount(
                    expenses_person * (1.0 + luxury * self.person_add_on_if_luxury_is_max)
                )
                expenses_person = Utils.to_euro_amount(expenses_person * weight)
                self.expenses_persons = Utils.to_euro_amount(self.expenses_persons + expenses_person)
        self.expenses = Utils.to_euro_amount(self.expenses_family + self.expenses_persons)
        self.expenses = Utils.to_euro_amount(self.weight * self.expenses)
        return self.expenses


class _CostOfLifeThresholds:
    """Absolute and fraction-of-income clamps on total monthly expenses."""

    def __init__(self, config: dict) -> None:
        self.fraction_of_income_max = config.get("fraction_of_income_max")
        self.fraction_of_income_min = config.get("fraction_of_income_min")
        self.amount_max = config.get("amount_max")
        self.amount_min = config.get("amount_min")

    def adjust_for_inflation(self, rate_per_month: float) -> None:
        if self.amount_max is not None:
            self.amount_max = Utils.to_euro_amount(self.amount_max * (1.0 + rate_per_month))
        if self.amount_min is not None:
            self.amount_min = Utils.to_euro_amount(self.amount_min * (1.0 + rate_per_month))

    def deflate(self, rate_per_month: float) -> None:
        if self.amount_max is not None:
            self.amount_max = Utils.to_euro_amount(self.amount_max / (1.0 + rate_per_month))
        if self.amount_min is not None:
            self.amount_min = Utils.to_euro_amount(self.amount_min / (1.0 + rate_per_month))

    def apply(self, expenses: float, income: float) -> float:
        if self.fraction_of_income_max is not None:
            expenses = min(expenses, self.fraction_of_income_max * income)
        if self.fraction_of_income_min is not None:
            expenses = max(expenses, self.fraction_of_income_min * income)
        if self.amount_max is not None:
            expenses = min(expenses, self.amount_max)
        if self.amount_min is not None:
            expenses = max(expenses, self.amount_min)
        return Utils.to_euro_amount(expenses)


class SimulatorCostToLive:
    """
    Models the monthly cost-to-live for a person.

    Public interface (unchanged from the previous version — callers in
    simulator_finances_of_person.py require no modification):

        initialize(parameters)
        initialize_acquired(input_data, parameters)
        move_to_next_month(total_income, simulator_life_of_person, do_minimum_update)
        .amount                      — the monthly cost-to-live result
        .amount_minimum              — the household-size floor (sigmoid model)
                                       / threshold-clamped floor (aspect model)
        .fraction_available_in_month — fraction of income left after expenses
    """

    def __init__(self):
        # These can change each period
        self.minimum: float = 0.0
        self.minimum_per_dependant_person: float = 0.0
        self.amount_minimum: float = 0.0
        self.amount: float = 0.0
        # These are fixed for all periods
        self.minimum_growth_per_year: float = 0.0
        self.minimum_growth_per_month: float = 0.0
        self.fraction_available_in_month: float = 0.0
        # C13 recalibration (2026-07-06): income anchor for the savings-
        # fraction curve — the NET monthly income at which saving begins
        # (f = 0). Default 1840.0, fitted on Statbel HBS 2024 (BE).
        # Override via CostToLiveIncomeReference in the country JSON.
        # NOTE the semantics changed vs the legacy sigmoid (which pinned
        # f = 1.0 at the anchor — diagnosed defective, see
        # docs/ICM_CoL_Sigmoid_Audit.md).
        self._income_reference: float = 1840.0
        # C13: asymptotic maximum savings fraction and per-euro slope of
        # f(y) = f_max * (1 - exp(-k * (y - y0))). BE-fitted defaults;
        # override via CostToLiveSavingsFractionMax /
        # CostToLiveSavingsSlopePerEuro.
        self._savings_fraction_max: float = 0.67
        self._savings_slope_per_euro: float = 0.000175
        # Model selector: "sigmoid" (legacy, default) or "aspects" (structural v2)
        self._model: str = "sigmoid"
        # Aspect-model state
        self._aspects: list = []
        self._thresholds: _CostOfLifeThresholds = _CostOfLifeThresholds({})
        self._inflation_schedule: dict = {}
        self._aspects_month_index: int = 0
        self.complexity: float = 0.0
        self.luxury: float = 0.0
        self._complexity_tables: dict = {}
        self._luxury_tables: dict = {}
        self._dependant_assumed_age_in_months: int | None = None

    # ------------------------------------------------------------------ #
    # Initialization
    # ------------------------------------------------------------------ #

    def initialize(self, parameters) -> None:
        """Initialise using today's parameters (for a normal simulation)."""
        self.minimum = Utils.to_euro_amount(
            Utils.to_usable_double(parameters.cost_to_live_in_month_minimum, 0.0)
        )
        self.minimum_per_dependant_person = Utils.to_euro_amount(
            Utils.to_usable_double(parameters.cost_to_live_in_month_minimum_per_dependant_person, 0.0)
        )
        self.amount_minimum = 0.0
        self.amount = 0.0
        self.minimum_growth_per_year = Utils.to_usable_double(
            parameters.cost_to_live_in_month_minimum_growth_per_year, 0.0
        )
        self.minimum_growth_per_month = Utils.year_to_month(self.minimum_growth_per_year)
        self.fraction_available_in_month = 0.0

        # Model selection — default to the legacy sigmoid so behaviour (and
        # golden outputs) only change when CostToLiveModel is set explicitly.
        self._model = str(
            Utils.to_usable_string(getattr(parameters, "cost_to_live_model", None), "sigmoid")
        ).lower()
        if self._model not in ("sigmoid", "aspects"):
            raise ValueError(
                f"SimulatorCostToLive: unknown CostToLiveModel '{self._model}'. "
                f"Expected 'sigmoid' or 'aspects'."
            )

        if self._model == "aspects":
            self._initialize_aspects(parameters)
            return

        # ----- sigmoid model path (C13-recalibrated curve) -----
        # S20 fix: load country-specific income anchor (falls back to the BE
        # fit, 1840.0, if absent) and emit a warning when the default is used
        # for a non-BE country.
        override = getattr(parameters, "cost_to_live_income_reference", None)
        if override is not None:
            self._income_reference = Utils.to_usable_double(override, 1840.0)
        else:
            self._income_reference = 1840.0
            country_code = getattr(parameters, "country_code", "BE")
            if (country_code or "BE").upper() != "BE":
                warnings.warn(
                    f"SimulatorCostToLive: CostToLiveIncomeReference not set for country "
                    f"'{country_code}'.  Falling back to the Belgian-fitted default of "
                    f"€1,840/month (net income where saving begins). For countries with "
                    f"higher structural income levels this will overstate the available "
                    f"savings fraction.  Add CostToLiveIncomeReference to the country "
                    f"parameters file to suppress this warning.",
                    stacklevel=3,
                )
        # C13: curve shape parameters (BE-fitted defaults when absent).
        self._savings_fraction_max = Utils.to_usable_double(
            getattr(parameters, "cost_to_live_savings_fraction_max", None), 0.67
        )
        self._savings_slope_per_euro = Utils.to_usable_double(
            getattr(parameters, "cost_to_live_savings_slope_per_euro", None), 0.000175
        )

    def _initialize_aspects(self, parameters) -> None:
        block: dict = self._validated_aspects_block(
            getattr(parameters, "cost_of_life_aspects", None)
        )
        self._aspects = [
            _CostOfLifeAspect(aspect_id, config)
            for aspect_id, config in block["aspects"].items()
        ]
        self._thresholds = _CostOfLifeThresholds(block.get("thresholds", {}))
        self._complexity_tables = block.get("complexity", {})
        self._luxury_tables = block.get("luxury", {})
        economic = block.get("economicEnvironment", {})
        self._inflation_schedule = economic.get("inflation", {}) or block.get("inflation", {})
        self._aspects_month_index = 0
        # Optional: assumed age of dependants for age-gated aspects (e.g.
        # education). ICM tracks the NUMBER of dependants, not their ages; when
        # this is None, dependants are included in every age-gated aspect
        # (treated as in-range children). See CostOfLifeDependantAssumedAgeInMonths.
        raw = block.get("dependantAssumedAgeInMonths")
        self._dependant_assumed_age_in_months = int(raw) if raw is not None else None

    @staticmethod
    def _validated_aspects_block(block) -> dict:
        """Validate the CostOfLifeAspects block and return it with a narrowed type."""
        if not isinstance(block, dict) or not block:
            raise ValueError(
                "SimulatorCostToLive: CostToLiveModel is 'aspects' but the "
                "CostOfLifeAspects parameter block is missing or empty. Add it "
                "to config/parameters.json or the country file."
            )
        if "aspects" not in block or not block["aspects"]:
            raise ValueError(
                "SimulatorCostToLive: CostOfLifeAspects must contain a non-empty "
                "'aspects' object."
            )
        for aspect_id, config in block["aspects"].items():
            for key in _REQUIRED_ASPECT_KEYS:
                if key not in config:
                    raise ValueError(
                        f"SimulatorCostToLive: aspect '{aspect_id}' is missing "
                        f"required key '{key}'."
                    )
        return block

    def initialize_acquired(self, input_data, parameters) -> None:
        """
        Initialise as if we are at the person's age-of-start rather than today.
        We roll back the cost-to-live base amounts in time.

        initialize() is called first, which also sets self._income_reference
        (sigmoid) or the aspect tables (aspects) from the parameters object.
        """
        date_of_birth = input_data.personalia.dat_of_birth
        age_in_months = Utils.calculate_age_in_months_at(date_of_birth, Utils.get_date_of_today())
        age_of_start = Utils.to_usable_integer(parameters.age_of_start, 0)
        self.initialize(parameters)

        months_to_roll_back = age_in_months - age_of_start * 12

        if self._model == "aspects":
            # Deflate every aspect's monetary base values (and the absolute
            # amount thresholds) back to the age-of-start level. The rollback
            # predates the forward inflation schedule, so the schedule's
            # earliest rate is used as the constant deflation rate — the exact
            # mirror of the legacy model's constant-rate rollback.
            rate_per_month = self._inflation_rate_per_month(month_index=1)
            if abs(rate_per_month) > 1e-12:
                for _ in range(months_to_roll_back):
                    for aspect in self._aspects:
                        aspect.deflate(rate_per_month)
                    self._thresholds.deflate(rate_per_month)
            return

        # ----- sigmoid model (unchanged legacy path) -----
        for _ in range(months_to_roll_back):
            if self.minimum > 0.0000001:
                self.minimum = self.minimum / (1.0 + self.minimum_growth_per_month)
                self.minimum = Utils.to_euro_amount(self.minimum)
            if self.minimum_per_dependant_person > 0.0000001:
                self.minimum_per_dependant_person = (
                    self.minimum_per_dependant_person / (1.0 + self.minimum_growth_per_month)
                )
                self.minimum_per_dependant_person = Utils.to_euro_amount(
                    self.minimum_per_dependant_person
                )

    # ------------------------------------------------------------------ #
    # Monthly step
    # ------------------------------------------------------------------ #

    def move_to_next_month(
        self, total_income: float, simulator_life_of_person, do_minimum_update: bool
    ) -> None:
        """Advance cost-to-live by one month.

        Parameters
        ----------
        total_income : float
            Combined professional + other income this month.
        simulator_life_of_person :
            Provides age and household-size information.
        do_minimum_update : bool
            When True the base amounts are grown by one month's inflation.
            Set to False during the acquired (back-cast) pass: the base is
            already rolled back to age-of-start by initialize_acquired(), so it
            must not grow forward again during that pass.
            The caller (SimulatorFinancesOfPerson.move_to_next_month) passes its
            own ``do_income_update`` flag here because the two flags are always
            identical — both govern whether the current simulation step is a live
            forward step or a back-cast replay step.
        """
        if self._model == "aspects":
            self._move_to_next_month_aspects(total_income, simulator_life_of_person, do_minimum_update)
            return

        # ----- sigmoid model (unchanged legacy path) -----
        self.fraction_available_in_month = self._calculate_fraction_available(
            total_income, simulator_life_of_person
        )

        if do_minimum_update:
            if self.minimum > 0.0000001:
                amount_to_add = Utils.to_euro_amount(self.minimum * self.minimum_growth_per_month)
                self.minimum += amount_to_add
            if self.minimum_per_dependant_person > 0.0000001:
                amount_to_add = Utils.to_euro_amount(
                    self.minimum_per_dependant_person * self.minimum_growth_per_month
                )
                self.minimum_per_dependant_person += amount_to_add

        # step 1a: minimum amount based on household size
        self.amount_minimum = (
            self.minimum
            + simulator_life_of_person.number_of_dependants * self.minimum_per_dependant_person
        )
        # step 1b: amount based on personal situation (fraction of income consumed)
        self.amount = Utils.to_euro_amount(total_income * (1.0 - self.fraction_available_in_month))
        # step 2: take the higher of the two
        self.amount = max(self.amount, self.amount_minimum)

    def _move_to_next_month_aspects(
        self, total_income: float, simulator_life_of_person, do_minimum_update: bool
    ) -> None:
        # The inflation month index only advances on live forward steps so the
        # acquired (back-cast) replay runs at the rolled-back price level —
        # the same semantics the legacy model applies to its minimum.
        if do_minimum_update:
            self._aspects_month_index += 1

        # step 1: behavioural indices from income and household size
        number_of_persons = 1 + self._number_of_dependants(simulator_life_of_person)
        self.complexity = self._calculate_index(self._complexity_tables, total_income, number_of_persons)
        self.luxury = self._calculate_index(self._luxury_tables, total_income, number_of_persons)

        # step 2: apply inflation to aspect base values and thresholds
        if do_minimum_update:
            rate_per_year = self._inflation_rate_per_year(self._aspects_month_index)
            rate_per_month = Utils.round_value(
                Utils.year_to_month(rate_per_year), _NUMBER_OF_DIGITS_FOR_RATE
            )
            for aspect in self._aspects:
                aspect.adjust_for_inflation(rate_per_month)
            self._thresholds.adjust_for_inflation(rate_per_month)

        # step 3: aspect-by-aspect expenses
        persons = self._build_household(simulator_life_of_person)
        expenses = 0.0
        for aspect in self._aspects:
            expenses = Utils.to_euro_amount(
                expenses + aspect.calculate_expenses(persons, self.complexity, self.luxury)
            )

        # step 4: thresholds
        self.amount = self._thresholds.apply(expenses, total_income)
        self.amount_minimum = self._thresholds.apply(0.0, total_income)

        # Keep the legacy convenience field populated for any downstream reader.
        if total_income > 0.0000001:
            self.fraction_available_in_month = max(0.0, min(1.0, 1.0 - self.amount / total_income))
        else:
            self.fraction_available_in_month = 0.0

    # ------------------------------------------------------------------ #
    # Aspect-model helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _number_of_dependants(simulator_life_of_person) -> int:
        return int(Utils.to_usable_integer(
            getattr(simulator_life_of_person, "number_of_dependants", 0), 0
        ))

    @staticmethod
    def _age_in_months(simulator_life_of_person) -> int:
        """Best available age of the main person, in months."""
        age_in_months = getattr(simulator_life_of_person, "age_in_months", None)
        if age_in_months is not None:
            return int(age_in_months)
        age_decimal = getattr(simulator_life_of_person, "age_in_years_decimal", None)
        if age_decimal is not None:
            return int(round(age_decimal * 12.0))
        return int(getattr(simulator_life_of_person, "age_in_years", 0)) * 12

    def _build_household(self, simulator_life_of_person) -> list:
        """
        Map ICM household state to (age_in_months, weight) tuples.

        The main person uses their actual age. ICM tracks only the COUNT of
        dependants, not their ages; each dependant is therefore included with
        either the configured assumed age (dependantAssumedAgeInMonths) or —
        when not configured — an age placed inside every aspect's age window,
        i.e. dependants always participate in age-gated aspects such as
        education. This is the conservative (higher-cost) assumption for a
        credit model.
        """
        persons = [(self._age_in_months(simulator_life_of_person), 1.0)]
        n_dependants = self._number_of_dependants(simulator_life_of_person)
        if n_dependants <= 0:
            return persons
        if self._dependant_assumed_age_in_months is not None:
            dependant_age = self._dependant_assumed_age_in_months
            persons.extend([(dependant_age, 1.0)] * n_dependants)
        else:
            # No assumed age configured: give dependants an age that satisfies
            # the widest common window across aspects, so they participate in
            # every age-gated aspect (e.g. education) — the conservative,
            # higher-cost assumption for a credit model.
            age_low = max(a.person_age_in_months_min for a in self._aspects)
            age_high = min(a.person_age_in_months_max for a in self._aspects)
            dependant_age = age_low if age_low <= age_high else age_high
            persons.extend([(dependant_age, 1.0)] * n_dependants)
        return persons

    def _calculate_index(self, tables: dict, total_income: float, number_of_persons: int) -> float:
        value = 0.0
        value += _interpolate_from_table(tables.get("income", {}), total_income)
        value += _interpolate_from_table(
            tables.get("number_of_persons_in_family", {}), float(number_of_persons)
        )
        value = max(0.0, min(value, 1.0))
        return Utils.round_value(value, 6)

    def _inflation_rate_per_year(self, month_index: int) -> float:
        """
        Step-function lookup: the schedule maps a starting month index to an
        annual rate; the most recent entry at or before month_index applies.
        Falls back to the legacy CostToLiveInMonthMinimumGrowthPerYear when no
        schedule is configured.
        """
        if not self._inflation_schedule:
            return self.minimum_growth_per_year
        best_key = None
        for key in self._inflation_schedule:
            k = int(key)
            if k == month_index:
                return float(self._inflation_schedule[key])
            if k < month_index and (best_key is None or k > best_key):
                best_key = k
        if best_key is not None:
            return float(self._inflation_schedule[str(best_key)])
        return 0.0

    def _inflation_rate_per_month(self, month_index: int) -> float:
        return Utils.round_value(
            Utils.year_to_month(self._inflation_rate_per_year(month_index)),
            _NUMBER_OF_DIGITS_FOR_RATE,
        )

    # ------------------------------------------------------------------ #
    # Sigmoid model internals (unchanged)
    # ------------------------------------------------------------------ #

    def _calculate_fraction_available(
        self, total_income: float, simulator_life_of_person
    ) -> float:
        """
        Savings fraction of monthly income — C13 recalibration (2026-07-06).

        f(y) = f_max * (1 - exp(-k * (y - y0)))   for y > y0, else 0

        with y the NET monthly income, y0 = self._income_reference (the net
        income at which household saving begins; BE fit: €1,840), f_max =
        self._savings_fraction_max (BE fit: 0.67) and k =
        self._savings_slope_per_euro (BE fit: 0.000175 per EUR).

        Fitted against Statbel HBS 2024 cash consumption (total consumption
        minus imputed rent) by income-quartile group; fit report:
        backend/data/hbs_2024/refit_report.json, provenance:
        docs/PARAMETER_PROVENANCE.md. Replaces the legacy mycurvefit sigmoid
        whose three defects (f = 1.0 at the anchor, savings falling with
        income, gross anchor fed net income) are documented in
        docs/ICM_CoL_Sigmoid_Audit.md.

        The legacy age modulation is dropped: HBS 2024 TAB08 shows
        per-consumption-unit spending nearly flat across age bands and
        provides no income-by-age data that could support an age-varying
        savings fraction. ``simulator_life_of_person`` stays in the
        signature for call-site compatibility.
        """
        del simulator_life_of_person  # age modulation dropped (C13)
        if total_income <= self._income_reference:
            return 0.0
        fraction_available = self._savings_fraction_max * (
            1.0
            - math.exp(
                -self._savings_slope_per_euro
                * (total_income - self._income_reference)
            )
        )
        fraction_available = max(fraction_available, 0.0)
        fraction_available = min(fraction_available, 1.0)
        return fraction_available