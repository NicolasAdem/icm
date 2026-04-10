"""
simulator_finances_of_person.py
Converted from SimulatorFinancesOfPerson.java
"""

import math
from typing import List, Optional
from model.utils import Utils
from backend.simulators.simulator_income import SimulatorIncome
from backend.simulators.simulator_product import SimulatorProduct
from backend.simulators.simulator_cost_to_live import SimulatorCostToLive

# Enhancement 06 — Tax Engine (multi-country via registry)
# The registry is imported at the top level so import errors surface early.
# get_tax_engine(country_code) returns the correct engine module for BE, NL, DE, FR, LU, DK;
# falls back to the Belgian engine as proxy for any unsupported country code.
try:
    from engines.tax.tax_engine_registry import get_tax_engine as _get_tax_engine
    _TAX_ENGINE_AVAILABLE = True
except ImportError:  # pragma: no cover — only triggered if engines/ tree is missing
    _TAX_ENGINE_AVAILABLE = False
    _get_tax_engine = None  # type: ignore[assignment]

# Income types that all deployed tax engines support.
# The registry will raise ValueError for anything else → falls through to weight-based.
_TAX_ENGINE_INCOME_TYPES: frozenset[str] = frozenset({
    "employeesalary",
    "civilservant",
    "selfemployedincome",
})


class SimulatorFinancesOfPerson:
    """
    Manages the complete financial state of a person during a simulation:
    products (assets & liabilities), income streams, cost-to-live, and scoring.
    """

    def __init__(self):
        self.product_list: List[SimulatorProduct] = []
        self.income_list: List[SimulatorIncome] = []
        self.cost_to_live: SimulatorCostToLive = SimulatorCostToLive()
        # Monthly values (change each period)
        self.income_profession: float = 0.0
        self.income_other: float = 0.0
        self.cost_of_interest: float = 0.0
        self.cost_of_liabilities_that_cannot_be_carried_over: float = 0.0
        self.cost_of_liabilities_that_can_be_carried_over: float = 0.0
        self.income_available: float = 0.0
        self.fraction_current: float = 0.0
        self.fraction_savings: float = 0.0
        self.fraction_investment: float = 0.0
        self.income_that_was_put_in_current: float = 0.0
        self.income_that_was_put_in_savings: float = 0.0
        self.income_that_was_put_in_investment: float = 0.0
        self.group_insurance_employer: float = 0.0
        # Running totals
        self.income_profession_total: float = 0.0
        self.income_other_total: float = 0.0
        self.cost_to_live_total: float = 0.0
        self.income_available_total: float = 0.0
        self.income_that_was_put_in_current_total: float = 0.0
        self.income_that_was_put_in_savings_total: float = 0.0
        self.income_that_was_put_in_investment_total: float = 0.0
        self.group_insurance_employer_total: float = 0.0
        self.liabilities: float = 0.0
        self.score: float = 0.0
        self.tax_engine_fallbacks: List[dict] = []
        # Fixed for all periods
        self.current_account_liability_rate_per_year: float = 0.0
        self.discount_rate_per_month: float = 0.0

    # ------------------------------------------------------------------ #
    # Top-level initialisation entry points
    # ------------------------------------------------------------------ #

    def initialize_acquired(self, input_data, parameters) -> None:
        """Initialise for the 'acquired' (historical back-cast) simulation."""
        self._initialize_other(parameters)
        self._initialize_products_dummy(parameters, None)
        self._initialize_incomes_acquired(input_data, parameters)
        self._initialize_cost_to_live_acquired(input_data, parameters)

    def initialize(self, input_data, parameters, output_results_acquired) -> None:
        """Initialise for the main (forward-looking) simulation."""
        self._initialize_other(parameters)
        self._initialize_products_dummy(parameters, output_results_acquired)
        self._initialize_products_at_primary(input_data, parameters)
        self._initialize_products_elsewhere(input_data, parameters)
        self._initialize_incomes(input_data, parameters)
        self._initialize_cost_to_live(parameters)

    # ------------------------------------------------------------------ #
    # Initialisation helpers
    # ------------------------------------------------------------------ #

    def _initialize_other(self, parameters) -> None:
        self.current_account_liability_rate_per_year = Utils.to_usable_double(
            parameters.current_account_liability_rate_per_year, 0.0
        )
        self.discount_rate_per_month = Utils.to_usable_double(
            Utils.year_to_month(parameters.discount_rate_per_year), 0.0
        )

    def _initialize_products_dummy(self, parameters, output_results_acquired) -> None:
        """Create placeholder products for the three main primary bank accounts and group insurance."""

        def _get_params(name, search_fn):
            p = search_fn(name)
            group = Utils.to_usable_string(getattr(p, "group", None), "")
            weight = Utils.to_usable_double(getattr(p, "weight", None), 0.0)
            rate_per_year = Utils.to_usable_double(getattr(p, "rate_per_year", None), 0.0)
            growth_per_year = Utils.to_usable_double(getattr(p, "growth_per_year", None), 0.0)
            max_growth_time = Utils.to_usable_integer(getattr(p, "maximum_growth_time", None), 0)
            max_growth_event = Utils.to_usable_string(getattr(p, "maximum_growth_event", None), "")
            transfer_rate_per_year = Utils.to_usable_double(getattr(p, "transfer_rate_per_year", None), 0.0)
            fee_per_year = Utils.to_usable_double(getattr(p, "fee_per_year", None), 0.0)
            return rate_per_year, growth_per_year, max_growth_time, max_growth_event, transfer_rate_per_year, fee_per_year

        # Primary Current Account (asset + liability because it can go negative)
        name = "Primary Current Account"
        rate, growth, max_time, max_event, transfer, fee = _get_params(
            name, parameters.search_product_at_primary_using_name
        )
        p = SimulatorProduct()
        p.initialize_asset_and_liability(
            name, Utils.to_euro_amount(0.0),
            Utils.year_to_month(transfer), Utils.to_euro_amount(fee / 12.0),
            0, Utils.year_to_month(rate), Utils.year_to_month(growth),
            max_time, max_event,
            "PERPETUAL", Utils.year_to_month(self.current_account_liability_rate_per_year), 99999,
        )
        self.product_list.append(p)

        # Primary Savings Account
        name = "Primary Savings Account"
        rate, growth, max_time, max_event, transfer, fee = _get_params(
            name, parameters.search_product_at_primary_using_name
        )
        p = SimulatorProduct()
        p.initialize_asset(name, 0.0, Utils.year_to_month(transfer),
                           Utils.to_euro_amount(fee / 12.0), 0,
                           Utils.year_to_month(rate), Utils.year_to_month(growth),
                           max_time, max_event)
        self.product_list.append(p)

        # Primary Investment
        name = "Primary Investment"
        rate, growth, max_time, max_event, transfer, fee = _get_params(
            name, parameters.search_product_at_primary_using_name
        )
        p = SimulatorProduct()
        p.initialize_asset(name, 0.0, Utils.year_to_month(transfer),
                           Utils.to_euro_amount(fee / 12.0), 0,
                           Utils.year_to_month(rate), Utils.year_to_month(growth),
                           max_time, max_event)
        self.product_list.append(p)

        # Group Insurance Employer (balance taken from acquired results if available)
        name = "Group Insurance Employer"
        balance = 0.0
        if output_results_acquired is not None:
            balance = Utils.to_usable_double(
                output_results_acquired.total_balance_of_group_insurances_employer, 0.0
            )
        rate, growth, max_time, max_event, transfer, fee = _get_params(
            name, parameters.search_product_elsewhere_using_name
        )
        p = SimulatorProduct()
        p.initialize_asset(name, Utils.to_euro_amount(balance),
                           Utils.year_to_month(transfer), Utils.to_euro_amount(fee / 12.0),
                           0, Utils.year_to_month(rate), Utils.year_to_month(growth),
                           max_time, max_event)
        self.product_list.append(p)

        # S15 fix: the premature _merge_products("redit") call that existed here
        # has been removed.  At this point only the 4 dummy products exist and
        # none of them share a name, so the call was a no-op.  It was misleading
        # because it looked like a merge was needed here — it is not.  The real
        # merge calls happen at the end of _initialize_products_at_primary() and
        # _initialize_products_elsewhere() after client products have been added.

    def _initialize_products_at_primary(self, input_data, parameters) -> None:
        for input_product in input_data.product_at_primary_list:
            name = Utils.to_usable_string(input_product.name, "")
            balance = Utils.to_euro_amount(Utils.to_usable_double(input_product.balance, 0.0))
            number_of_holders = Utils.to_usable_integer(input_product.number_of_holders, 1)
            asset_rate_per_year = Utils.to_usable_double(input_product.asset_rate_per_year, 99999.99)
            liability_type = Utils.to_usable_string(input_product.liability_type, "Constant")
            # S16 fix: do not default to a hardcoded Belgian 0.02 rate when the
            # input omits liability_rate_per_year.  Use a sentinel (99999.99) and
            # resolve it from parameters.json after the product lookup below.
            liability_rate_per_year_input = input_product.liability_rate_per_year
            liability_remaining_maturity = Utils.to_usable_integer(
                input_product.liability_remaining_maturity_in_months, 180
            )
            pp = parameters.search_product_at_primary_using_name(name)
            growth_per_year = 0.0
            max_growth_time = 0
            max_growth_event = ""
            transfer_rate_per_year = 0.0
            fee_per_year = 0.0
            if pp is not None:
                if abs(asset_rate_per_year - 99999.99) < 0.0000001:
                    asset_rate_per_year = Utils.to_usable_double(pp.rate_per_year, 0.0)
                growth_per_year = Utils.to_usable_double(pp.growth_per_year, 0.0)
                max_growth_time = Utils.to_usable_integer(pp.maximum_growth_time, 0)
                max_growth_event = Utils.to_usable_string(pp.maximum_growth_event, "")
                transfer_rate_per_year = Utils.to_usable_double(pp.transfer_rate_per_year, 0.0)
                fee_per_year = Utils.to_usable_double(pp.fee_per_year, 0.0)
            # Resolve liability rate: prefer explicit client input, then
            # parameters.json RatePerYear for that product, then 0.0.
            # The old hardcoded 0.02 fallback has been removed.
            if liability_rate_per_year_input is not None:
                liability_rate_per_year = Utils.to_usable_double(liability_rate_per_year_input, 0.0)
            elif pp is not None:
                liability_rate_per_year = Utils.to_usable_double(
                    getattr(pp, "rate_per_year", 0.0), 0.0
                )
            else:
                liability_rate_per_year = 0.0
            sim_product = SimulatorProduct()
            sim_product.is_client_provided = True   # Enhancement 10: flag as real client data
            b = Utils.to_euro_amount(balance / number_of_holders)
            if Utils.is_asset(name):
                sim_product.initialize_asset(
                    name, b, Utils.year_to_month(transfer_rate_per_year),
                    Utils.to_euro_amount(fee_per_year / 12.0), 0,
                    Utils.year_to_month(asset_rate_per_year), Utils.year_to_month(growth_per_year),
                    max_growth_time, max_growth_event,
                )
                self.product_list.append(sim_product)
            elif Utils.is_liability(name):
                sim_product.initialize_liability(
                    name, b, Utils.year_to_month(transfer_rate_per_year),
                    Utils.to_euro_amount(fee_per_year / 12.0), 0,
                    liability_type, Utils.year_to_month(liability_rate_per_year),
                    liability_remaining_maturity,
                )
                self.product_list.append(sim_product)
            else:
                # F1: product name not recognised as asset or liability — log and skip.
                # Insurance products (e.g. "Primary Insurance") are a known example:
                # they appear in ProductAtPrimaryList but are not modelled as balance-
                # bearing instruments.  Any other unrecognised name is a data error
                # and must be visible in the audit trail.
                self.tax_engine_fallbacks.append({
                    "type": "unrecognised_product_at_primary",
                    "name": name,
                    "balance": balance,
                })
                print(
                    f"[SimulatorFinancesOfPerson] WARNING: product_at_primary '{name}' "
                    f"is neither an asset nor a liability — skipped.  "
                    f"Check Utils.is_asset / Utils.is_liability classification."
                )
        self._merge_products("redit")

    def _initialize_products_elsewhere(self, input_data, parameters) -> None:
        for input_product in input_data.product_elsewhere_list:
            name = Utils.to_usable_string(input_product.name, "")
            balance = Utils.to_euro_amount(Utils.to_usable_double(input_product.balance, 0.0))
            number_of_holders = Utils.to_usable_integer(input_product.number_of_holders, 1)
            asset_rate_per_year = Utils.to_usable_double(input_product.asset_rate_per_year, 99999.99)
            liability_type = Utils.to_usable_string(input_product.liability_type, "Constant")
            # S16 fix: same as _initialize_products_at_primary — do not default
            # to hardcoded 0.02; resolve from parameters.json instead.
            liability_rate_per_year_input = input_product.liability_rate_per_year
            liability_remaining_maturity = Utils.to_usable_integer(
                input_product.liability_remaining_maturity_in_months, 180
            )
            pp = parameters.search_product_elsewhere_using_name(name)
            growth_per_year = 0.0
            max_growth_time = 0
            max_growth_event = ""
            transfer_rate_per_year = 0.0
            fee_per_year = 0.0
            if pp is not None:
                if abs(asset_rate_per_year - 99999.99) < 0.0000001:
                    asset_rate_per_year = Utils.to_usable_double(pp.rate_per_year, 0.0)
                growth_per_year = Utils.to_usable_double(pp.growth_per_year, 0.0)
                max_growth_time = Utils.to_usable_integer(pp.maximum_growth_time, 0)
                max_growth_event = Utils.to_usable_string(pp.maximum_growth_event, "")
                transfer_rate_per_year = Utils.to_usable_double(pp.transfer_rate_per_year, 0.0)
                fee_per_year = Utils.to_usable_double(pp.fee_per_year, 0.0)
            if liability_rate_per_year_input is not None:
                liability_rate_per_year = Utils.to_usable_double(liability_rate_per_year_input, 0.0)
            elif pp is not None:
                liability_rate_per_year = Utils.to_usable_double(
                    getattr(pp, "rate_per_year", 0.0), 0.0
                )
            else:
                liability_rate_per_year = 0.0
            sim_product = SimulatorProduct()
            sim_product.is_client_provided = True   # Enhancement 10: flag as real client data
            b = Utils.to_euro_amount(balance / number_of_holders)
            if Utils.is_asset(name):
                sim_product.initialize_asset(
                    name, b, Utils.year_to_month(transfer_rate_per_year),
                    Utils.to_euro_amount(fee_per_year / 12.0), 0,
                    Utils.year_to_month(asset_rate_per_year), Utils.year_to_month(growth_per_year),
                    max_growth_time, max_growth_event,
                )
                self.product_list.append(sim_product)
            elif Utils.is_liability(name):
                sim_product.initialize_liability(
                    name, b, Utils.year_to_month(transfer_rate_per_year),
                    Utils.to_euro_amount(fee_per_year / 12.0), 0,
                    liability_type, Utils.year_to_month(liability_rate_per_year),
                    liability_remaining_maturity,
                )
                self.product_list.append(sim_product)
            else:
                # F1: same silent-drop guard as _initialize_products_at_primary.
                self.tax_engine_fallbacks.append({
                    "type": "unrecognised_product_elsewhere",
                    "name": name,
                    "balance": balance,
                })
                print(
                    f"[SimulatorFinancesOfPerson] WARNING: product_elsewhere '{name}' "
                    f"is neither an asset nor a liability — skipped.  "
                    f"Check Utils.is_asset / Utils.is_liability classification."
                )
        self._merge_products("redit")

    def _initialize_incomes(self, input_data, parameters, use_tax_engine: bool = True) -> None:
        growth_per_year_after_retirement = Utils.to_usable_double(
            parameters.income_retirement_growth_per_year, 0.0
        )
        growth_per_month_after_retirement = Utils.year_to_month(growth_per_year_after_retirement)
        income_retirement_fraction = Utils.to_usable_double(
            parameters.income_retirement_fraction, 0.0
        )
        for input_income in input_data.income_list:
            sim_income = SimulatorIncome()
            income_type = Utils.to_usable_string(input_income.type, "")
            params_income = parameters.search_income_using_name(income_type)
            weight = 0.0
            type_of_euro = 1
            if params_income is not None:
                weight = Utils.to_usable_double(params_income.weight, 0.0)
                type_of_euro = Utils.to_usable_integer(params_income.type_of_euro, 0)
            amount = Utils.to_euro_amount(Utils.to_usable_double(input_income.amount, 0.0))

            # ----------------------------------------------------------------
            # Enhancement 06 — Multi-country Tax Engine (Raichu)
            # For EmployeeSalary, CivilServant, and SelfEmployedIncome we
            # replace the flat weight-factor conversion with a full PIT +
            # social-contribution calculation via the country-appropriate
            # engine (resolved through the registry).
            #
            # All other income types (RentExisting, RentFuture, …) continue
            # to use the lookup-table weight from parameters.json because no
            # generic tax treatment applies to them.
            #
            # use_tax_engine is False for the acquired (historical back-cast)
            # simulation: applying today's tax law to income from 10-25 years
            # ago is semantically wrong, and the acquired stage uses the
            # weight-based approximation which was the calibration baseline.
            # ----------------------------------------------------------------
            country_code = getattr(input_data, "country", "BE")
            if (
                use_tax_engine
                and _TAX_ENGINE_AVAILABLE
                and _get_tax_engine is not None
                and income_type.strip().lower().replace(" ", "") in _TAX_ENGINE_INCOME_TYPES
            ):
                try:
                    engine_module = _get_tax_engine(country_code)
                    fraction = Utils.to_usable_double(
                        getattr(input_income, "fraction_of_time", 1.0), 1.0
                    )
                    engine_currency = getattr(engine_module, "ENGINE_CURRENCY", "EUR")
                    taxable_amount = (
                        Utils.convert_currency_amount(amount, "EUR", engine_currency)
                        if engine_currency != "EUR"
                        else amount
                    )
                    amount_weighted = engine_module.compute_net_monthly(
                        taxable_amount, income_type, fraction
                    )
                    if engine_currency != "EUR":
                        amount_weighted = Utils.convert_currency_amount(
                            amount_weighted, engine_currency, "EUR"
                        )
                    amount_weighted = Utils.to_euro_amount(amount_weighted)
                except Exception as exc:
                    self.tax_engine_fallbacks.append({
                        "country": country_code,
                        "income_type": income_type,
                        "error_type": type(exc).__name__,
                        "error_message": str(exc),
                    })
                    # Tax-engine failure should be visible in logs so model reviewers
                    # can distinguish validated tax treatment from a fallback path.
                    print(
                        f"[SimulatorFinancesOfPerson] WARNING: tax engine fallback for "
                        f"{country_code}/{income_type}: {type(exc).__name__}: {exc}"
                    )
                    # Unknown income type for this engine or registry error →
                    # fall through to weight-based conversion below.
                    amount_weighted = Utils.to_weighted_income_amount(amount, weight, type_of_euro)
            else:
                # All other income types (RentExisting, etc.) — weight-based.
                amount_weighted = Utils.to_weighted_income_amount(amount, weight, type_of_euro)

            if input_income.is_professional():
                profession = Utils.to_usable_string(input_income.profession, "")
                params_profession = parameters.search_profession_using_name(profession)
                fallback_profession = parameters.search_profession_using_name("UNKNOWN")
                profession_defaults = params_profession or fallback_profession

                growth_per_year = Utils.to_usable_double(
                    getattr(profession_defaults, "income_growth_per_year", 0.0), 0.0
                )
                income_when_retired = Utils.to_usable_double(
                    getattr(profession_defaults, "income_when_retired", 0.0), 0.0
                )
                group_insurance_employer_fraction = Utils.to_usable_double(
                    getattr(profession_defaults, "group_insurance_employer_fraction", 0.0), 0.0
                )

                # When the profession exists only in the curve dataset, use the
                # curve's average growth as the flat-growth fallback instead of
                # silently dropping to an uninitialised zero-income stream.
                if params_profession is None:
                    try:
                        from engines.profession_curve_engine import ProfessionCurveEngine  # noqa: PLC0415

                        curve_growth = ProfessionCurveEngine.instance(country_code).average_growth_per_year(
                            profession
                        )
                        if curve_growth is not None:
                            growth_per_year = Utils.to_usable_double(curve_growth, growth_per_year)
                    except Exception:
                        pass

                # N11 fix: curve mode must be suppressed during the acquired
                # (historical back-cast) pass, i.e. when use_tax_engine=False.
                #
                # If curve mode were active during acquired initialisation, the
                # ProfessionCurveEngine would scale the curve using the client's
                # CURRENT-AGE net income as _income_at_career_start.  That scaling
                # baseline is wrong for a back-cast: a 40-year-old's current income
                # is far above the career-start level, so the curve would evaluate
                # inflated gross monthly values for every month of the back-cast.
                # Those inflated values feed calculate_group_insurance_employer(),
                # which accumulates the employer group-insurance balance used as the
                # starting balance in _initialize_products_dummy() for the forward
                # simulation.  The result is an overstated group-insurance product
                # balance at simulation start for curve-mode professions.
                #
                # The acquired pass uses flat growth rates throughout (tax engine
                # also disabled for the same reason: applying 2025 PIT rules to
                # 15-year-old income is semantically incorrect).  Passing
                # profession_name=None keeps curve mode off and makes both decisions
                # consistent: weight-based net income + flat growth for back-cast.
                sim_income.initialize(
                    income_type, amount_weighted,
                    Utils.year_to_month(growth_per_year),
                    growth_per_month_after_retirement,
                    income_retirement_fraction, income_when_retired,
                    group_insurance_employer_fraction,
                    profession_name=None if not use_tax_engine else profession,
                    country_code=country_code,
                )
            else:
                growth_per_year = Utils.to_usable_double(parameters.income_other_growth_per_year, 0.0)
                sim_income.initialize(
                    income_type, amount_weighted,
                    Utils.year_to_month(growth_per_year),
                    Utils.year_to_month(growth_per_year),
                    1.0, 0.0, 0.0,
                )
            self.income_list.append(sim_income)

    def _initialize_incomes_acquired(self, input_data, parameters) -> None:
        """Initialise incomes and roll them back to age-of-start.

        The tax engine (Enhancement 06) is intentionally disabled here.
        Applying 2025 Belgian PIT rules to historical income would produce
        incorrect net figures and break regression golden outputs, which
        were calibrated against the weight-based approximation.

        C8 fix: the rollback must operate on the gross income amount, not the
        net-weighted amount produced by _initialize_incomes().  Previously the
        code rolled back sim_income.amount (net-weighted) using growth_per_month
        (a gross growth rate), which mixed net and gross figures and produced a
        systematically incorrect acquired income trajectory.

        The fix rolls back the raw gross amount from the input directly, then
        applies the weight-based net conversion to the rolled-back gross value.
        This keeps the gross/net conversion and the growth rollback on the same
        side of the equation.
        """
        date_of_birth = input_data.personalia.dat_of_birth
        age_in_months = Utils.calculate_age_in_months_at(date_of_birth, Utils.get_date_of_today())
        age_of_start = Utils.to_usable_integer(parameters.age_of_start, 0)
        months_to_roll_back = age_in_months - age_of_start * 12

        # Rebuild income list from scratch using rolled-back gross amounts.
        # We iterate the input list in parallel with the income_list produced
        # by _initialize_incomes so we have both the raw gross amount and the
        # initialised SimulatorIncome object available.
        self._initialize_incomes(input_data, parameters, use_tax_engine=False)

        for sim_income, input_income in zip(self.income_list, input_data.income_list):
            # Start from the gross input amount (same source _initialize_incomes uses).
            gross_amount = Utils.to_euro_amount(
                Utils.to_usable_double(input_income.amount, 0.0)
            )
            growth_per_month = sim_income.growth_per_month

            # Roll back the gross amount to age-of-start.
            rolled_gross = gross_amount
            for _ in range(months_to_roll_back):
                if rolled_gross > 0.0000001:
                    rolled_gross = rolled_gross / (1.0 + growth_per_month)
                    rolled_gross = Utils.to_euro_amount(rolled_gross)

            # Re-apply the weight-based net conversion to the rolled-back gross.
            income_type = Utils.to_usable_string(input_income.type, "")
            params_income = parameters.search_income_using_name(income_type)
            weight = 0.0
            type_of_euro = 1
            if params_income is not None:
                weight = Utils.to_usable_double(params_income.weight, 0.0)
                type_of_euro = Utils.to_usable_integer(params_income.type_of_euro, 0)

            sim_income.amount = Utils.to_weighted_income_amount(rolled_gross, weight, type_of_euro)

    def _initialize_cost_to_live(self, parameters) -> None:
        self.cost_to_live.initialize(parameters)

    def _initialize_cost_to_live_acquired(self, input_data, parameters) -> None:
        self.cost_to_live.initialize_acquired(input_data, parameters)

    # ------------------------------------------------------------------ #
    # Main monthly step
    # ------------------------------------------------------------------ #

    def move_to_next_month(
        self,
        index_of_month: int,
        definition_of_score: str,
        simulator_life_of_person,
        do_income_update: bool,
        parameters,
    ) -> None:
        # step 1: update incomes
        if do_income_update:
            for income in self.income_list:
                income.move_to_next_month(simulator_life_of_person)
        self.income_profession = self.calculate_income_professional()
        self.group_insurance_employer = self.calculate_group_insurance_employer(simulator_life_of_person)
        self.income_other = self.calculate_income_other()
        self.income_profession_total += self.income_profession
        self.group_insurance_employer_total += self.group_insurance_employer
        self.income_other_total += self.income_other

        # step 2a: cost-to-live
        # do_income_update doubles as do_minimum_update for SimulatorCostToLive:
        # both flags are False during the acquired (back-cast) pass and True
        # during the forward simulation, so a single flag governs both.
        total_income = self.income_profession + self.income_other
        self.cost_to_live.move_to_next_month(total_income, simulator_life_of_person, do_income_update)
        self.cost_to_live_total += self.cost_to_live.amount

        # step 2b: cost of liabilities
        # Note on current account (F2): the Primary Current Account is
        # initialised as both asset and liability (initialize_asset_and_liability)
        # with if_liability_type = "PERPETUAL" and maturity = 99 999.  When its
        # balance goes negative (overdraft), move_to_next_month_liability fires
        # the PERPETUAL branch, which charges the overdraft rate set from
        # CurrentAccountLiabilityRatePerYear — not the deposit RatePerYear.
        # This is the intended design; the two rates live in separate fields.
        self.cost_of_interest = 0.0
        self.cost_of_liabilities_that_cannot_be_carried_over = 0.0
        self.cost_of_liabilities_that_can_be_carried_over = 0.0
        for product in self.product_list:
            if product.has_balance_negative():
                result = product.move_to_next_month_liability(simulator_life_of_person)
                self.cost_of_interest += result.cost_of_interest
                self.cost_of_liabilities_that_cannot_be_carried_over += (
                    result.cost_of_liabilities_that_cannot_be_carried_over
                )
                self.cost_of_liabilities_that_can_be_carried_over += (
                    result.cost_of_liabilities_that_can_be_carried_over
                )

        # step 3: available income before deductions
        self.income_available = total_income

        # step 4a: subtract costs that cannot be carried over from income.
        # C9 note: reduction_to_do and reduction_done are both initialised to
        # 0.0 here and again at step 5.  reduction_done is passed into
        # _reduce_balance_of_assets as the starting "already reduced" value and
        # is used as an accumulator inside that method.  The two variables are
        # intentionally local to each step: step 4 handles cannot-carry-over
        # costs and step 5 handles can-carry-over costs independently.
        # Do NOT reuse or accumulate reduction_done across steps — doing so
        # would cause double-counting of asset reductions.
        reduction_to_do = 0.0
        reduction_done = 0.0
        if self.income_available >= self.cost_to_live.amount - 0.000001:
            self.income_available -= self.cost_to_live.amount
        else:
            reduction_to_do += self.cost_to_live.amount - self.income_available
            self.income_available = 0.0

        if self.cost_of_liabilities_that_cannot_be_carried_over > 0.000001:
            if self.income_available >= self.cost_of_liabilities_that_cannot_be_carried_over - 0.000001:
                self.income_available -= self.cost_of_liabilities_that_cannot_be_carried_over
            else:
                reduction_to_do += self.cost_of_liabilities_that_cannot_be_carried_over - self.income_available
                self.income_available = 0.0

        # step 4b: subtract from assets (can go negative on current account if needed)
        if reduction_to_do > 0.000001:
            reduction_done = self._reduce_balance_of_assets(reduction_to_do, reduction_done, True)

        # step 5a: subtract costs that can be carried over from income
        reduction_to_do = 0.0
        reduction_done = 0.0
        if self.cost_of_liabilities_that_can_be_carried_over > 0.000001:
            if self.income_available >= self.cost_of_liabilities_that_can_be_carried_over - 0.000001:
                reduction_to_do = 0.0
                reduction_done = self.cost_of_liabilities_that_can_be_carried_over
                self.income_available -= self.cost_of_liabilities_that_can_be_carried_over
            else:
                reduction_to_do = self.cost_of_liabilities_that_can_be_carried_over - self.income_available
                reduction_done = self.income_available
                self.income_available = 0.0

        # step 5b: subtract from assets (do NOT go negative on current account)
        if reduction_to_do > 0.000001:
            reduction_done = self._reduce_balance_of_assets(reduction_to_do, reduction_done, False)

        # step 5c: adjust perpetual balances
        if reduction_done > 0.000001:
            self._remove_balance_of_perpetuals(reduction_done)

        # step 6: bookkeeping
        self.income_available_total += self.income_available

        # step 7: split available income across accounts
        self.income_that_was_put_in_current = 0.0
        self.income_that_was_put_in_savings = 0.0
        self.income_that_was_put_in_investment = 0.0
        if self.income_available > 0.000001:
            self._calculate_profile(total_income, simulator_life_of_person, parameters)
            self.income_that_was_put_in_savings = Utils.to_euro_amount(
                max(Utils.to_euro_amount(self.income_available * self.fraction_savings), 0.0)
            )
            self.income_that_was_put_in_investment = Utils.to_euro_amount(
                max(Utils.to_euro_amount(self.income_available * self.fraction_investment), 0.0)
            )
            # F3: computed as a residual so the three fractions always sum exactly
            # to income_available.  Clamped to 0.0 to absorb any sub-cent floating-
            # point overshoot from the individual savings/investment calculations
            # (fraction_savings + fraction_investment can round to just above 1.0
            # after Utils.to_euro_amount, making the residual a tiny negative).
            self.income_that_was_put_in_current = max(
                self.income_available
                - self.income_that_was_put_in_savings
                - self.income_that_was_put_in_investment,
                0.0,
            )

        # Transfer group insurance balance to savings at retirement year
        if simulator_life_of_person.has_retired_for_how_many_years() == 0:
            self.income_that_was_put_in_savings += self.calculate_total_balance_of_group_insurances_employer()
            for product in self.product_list:
                if (product.name or "").upper() == "GROUP INSURANCE EMPLOYER":
                    product.balance = 0.0

        # step 8: update products
        for product in self.product_list:
            name_upper = (product.name or "").upper()
            if name_upper == "PRIMARY CURRENT ACCOUNT":
                product.move_to_next_month_asset(simulator_life_of_person, self.income_that_was_put_in_current, True)
            elif name_upper == "PRIMARY SAVINGS ACCOUNT":
                product.move_to_next_month_asset(simulator_life_of_person, self.income_that_was_put_in_savings, False)
            elif name_upper == "PRIMARY INVESTMENT":
                product.move_to_next_month_asset(simulator_life_of_person, self.income_that_was_put_in_investment, False)
            elif name_upper == "GROUP INSURANCE EMPLOYER":
                product.move_to_next_month_asset(simulator_life_of_person, self.group_insurance_employer, True)
            else:
                product.move_to_next_month_asset(simulator_life_of_person, 0.0, False)

        # step 9: score
        self.score = self._calculate_present_value(self.score, index_of_month, definition_of_score)

    # ------------------------------------------------------------------ #
    # Scoring / present-value
    # ------------------------------------------------------------------ #

    def _calculate_present_value(
        self, score: float, index_of_month: int, definition_of_score: str
    ) -> float:
        """
        Accumulate discounted profit contribution of all products.

        SUMOFPOTENTIALPROFIT scoring
        ----------------------------
        Assets  : (transfer_rate - asset_rate) × balance  +  fee
        Liabilities: (liability_rate - transfer_rate) × |balance|  +  fee

        F4 fix — fee double-count for dual products
        --------------------------------------------
        The Primary Current Account satisfies both is_asset() and is_liability()
        because it can run negative.  Without a guard, fee_per_month would be
        added once in the asset block and again in the liability block, doubling
        the fee contribution to the CLV score.

        Guard: in the liability block, fee_per_month is only added when the
        product is NOT also classified as an asset.  For pure liabilities
        (credit cards, credits) the fee is still counted exactly once.
        For the current account (dual product) the fee is counted once — in
        the asset block.
        """
        total = 0.0
        discount_factor = 1.0 / ((1.0 + self.discount_rate_per_month) ** index_of_month)
        for product in self.product_list:
            if product.is_asset():
                if definition_of_score.upper() == "SUMOFPOTENTIALPROFIT":
                    margin = product.transfer_rate_per_month - product.if_asset_rate_per_month
                    total += product.balance * margin * discount_factor
                    total += product.fee_per_month * discount_factor
                else:
                    total += product.balance * discount_factor
            if product.is_liability():
                if definition_of_score.upper() == "SUMOFPOTENTIALPROFIT":
                    margin = product.if_liability_rate_per_month - product.transfer_rate_per_month
                    total += abs(product.balance) * margin * discount_factor
                    # F4: only count the fee here for pure liabilities.
                    # Dual asset+liability products (current account) already had
                    # their fee counted in the asset block above.
                    if not product.is_asset():
                        total += product.fee_per_month * discount_factor
                else:
                    total += product.balance * discount_factor
        if definition_of_score.upper() == "SUMOFPOTENTIALPROFIT":
            return score + Utils.to_euro_amount(total)
        else:
            return Utils.to_euro_amount(total)

    # ------------------------------------------------------------------ #
    # Balance aggregation helpers
    # ------------------------------------------------------------------ #

    def calculate_total_balance_of_assets(self) -> float:
        return Utils.to_euro_amount(
            sum(p.balance for p in self.product_list if p.is_asset())
        )

    def calculate_total_balance_of_current_accounts(self) -> float:
        return Utils.to_euro_amount(
            sum(p.balance for p in self.product_list if p.is_current_account())
        )

    def calculate_total_balance_of_savings_accounts(self) -> float:
        return Utils.to_euro_amount(
            sum(p.balance for p in self.product_list if p.is_savings_account())
        )

    def calculate_total_balance_of_investments(self) -> float:
        return Utils.to_euro_amount(
            sum(p.balance for p in self.product_list if p.is_investment())
        )

    def calculate_total_balance_of_liabilities(self) -> float:
        return Utils.to_euro_amount(
            sum(p.balance for p in self.product_list if p.is_liability())
        )

    def calculate_total_balance_of_products_with_negative_balance(self) -> float:
        return Utils.to_euro_amount(
            sum(p.balance for p in self.product_list if p.has_balance_negative())
        )

    def calculate_total_balance_of_products_with_positive_balance(self) -> float:
        return Utils.to_euro_amount(
            sum(p.balance for p in self.product_list if p.has_balance_positive())
        )

    def calculate_total_balance_of_group_insurances_employer(self) -> float:
        return Utils.to_euro_amount(
            sum(p.balance for p in self.product_list if p.is_group_insurance_employer())
        )

    def calculate_income_professional(self) -> float:
        return Utils.to_euro_amount(
            sum(i.amount for i in self.income_list if i.is_professional())
        )

    def calculate_income_other(self) -> float:
        return Utils.to_euro_amount(
            sum(i.amount for i in self.income_list if not i.is_professional())
        )

    def calculate_group_insurance_employer(self, simulator_life_of_person) -> float:
        if simulator_life_of_person.has_retired():
            return 0.0
        return Utils.to_euro_amount(
            sum(
                Utils.to_euro_amount(i.amount * i.group_insurance_employer)
                for i in self.income_list
                if i.is_professional()
            )
        )

    # ------------------------------------------------------------------ #
    # Profile / allocation
    # ------------------------------------------------------------------ #

    def _calculate_profile(
        self, total_income: float, simulator_life_of_person, parameters
    ) -> None:
        profile = parameters.search_profile(simulator_life_of_person.age_in_years, total_income)
        if profile is not None:
            self.fraction_current = profile.fraction_current
            self.fraction_savings = profile.fraction_savings
            self.fraction_investment = profile.fraction_investment
        else:
            self.fraction_current = 0.0
            self.fraction_savings = 0.0
            self.fraction_investment = 0.0

    # ------------------------------------------------------------------ #
    # Balance adjustment helpers
    # ------------------------------------------------------------------ #

    def _reduce_balance_of_assets(
        self, reduction: float, reduction_done: float, can_go_negative_on_current_account: bool
    ) -> float:
        reduction = Utils.to_euro_amount(reduction)
        if reduction < 0.000001:
            return reduction_done
        reduction_for_one_product = 0.0

        # try 1: current accounts (no negative allowed yet)
        for product in self.product_list:
            if reduction > reduction_done + 0.000001 and product.is_current_account() and product.has_balance_positive():
                if product.balance > (reduction - reduction_done) - 0.000001:
                    reduction_for_one_product = reduction - reduction_done
                else:
                    reduction_for_one_product = product.balance
                reduction_done += reduction_for_one_product
                product.balance = Utils.to_euro_amount(product.balance - reduction_for_one_product)

        # try 2: savings accounts (no negative)
        for product in self.product_list:
            if reduction > reduction_done + 0.000001 and product.is_savings_account() and product.has_balance_positive():
                if product.balance > (reduction - reduction_done) - 0.000001:
                    reduction_for_one_product = reduction - reduction_done
                else:
                    reduction_for_one_product = product.balance
                reduction_done += reduction_for_one_product
                product.balance = Utils.to_euro_amount(product.balance - reduction_for_one_product)

        # try 3: investments (no negative)
        for product in self.product_list:
            if reduction > reduction_done + 0.000001 and product.is_investment() and product.has_balance_positive():
                if product.balance > (reduction - reduction_done) - 0.000001:
                    reduction_for_one_product = reduction - reduction_done
                else:
                    reduction_for_one_product = product.balance
                reduction_done += reduction_for_one_product
                product.balance = Utils.to_euro_amount(product.balance - reduction_for_one_product)

        # final: allow first current account to go negative if permitted
        if can_go_negative_on_current_account:
            for product in self.product_list:
                if reduction > reduction_done + 0.000001 and product.is_current_account():
                    reduction_for_one_product = reduction - reduction_done
                    reduction_done += reduction_for_one_product
                    product.balance = Utils.to_euro_amount(product.balance - reduction_for_one_product)
                    break

        return reduction_done

    def _remove_balance_of_perpetuals(self, reduction: float) -> None:
        reduction = Utils.to_euro_amount(reduction)
        if reduction < 0.000001:
            return
        reduction_done = 0.0
        for product in self.product_list:
            if reduction > reduction_done + 0.000001 and product.is_liability_perpetual() and product.has_balance_negative():
                if -product.balance > (reduction - reduction_done) - 0.000001:
                    reduction_for_one_product = reduction - reduction_done
                else:
                    reduction_for_one_product = -product.balance
                reduction_done += reduction_for_one_product
                product.balance = Utils.to_euro_amount(product.balance + reduction_for_one_product)

    def put_amount_on_current_account(self, amount: float) -> None:
        # Deposits a positive amount onto the current account → balance increases.
        amount = Utils.to_euro_amount(amount)
        if amount < 0.000001:
            return
        for product in self.product_list:
            if product.is_current_account():
                product.balance = Utils.to_euro_amount(product.balance + amount)
                break

    def put_amount_on_savings_account(self, amount: float) -> None:
        amount = Utils.to_euro_amount(amount)
        if amount < 0.000001:
            return
        for product in self.product_list:
            if product.is_savings_account():
                product.balance = Utils.to_euro_amount(product.balance + amount)
                break

    def put_amount_on_investment(self, amount: float) -> None:
        amount = Utils.to_euro_amount(amount)
        if amount < 0.000001:
            return
        for product in self.product_list:
            if product.is_investment():
                product.balance = Utils.to_euro_amount(product.balance + amount)
                break

    # ------------------------------------------------------------------ #
    # Product list management
    # ------------------------------------------------------------------ #

    def _merge_products(self, exclude_if_contains: str) -> None:
        """
        Merge duplicate products (same name) by summing their balances.
        Products whose name contains `exclude_if_contains` (case-insensitive) are skipped.

        Enhancement 10 — Rate-override fix
        ------------------------------------
        When two products with the same name are merged (a dummy placeholder at
        index2 and a client-provided product at index1), the client-provided
        product's rate fields take priority over the parameter defaults.
        Specifically:
          • if_asset_rate_per_month   — client rate wins
          • if_asset_growth_per_month — client rate wins (was previously ignored!)
          • if_liability_rate_per_month — client rate wins

        If neither product is flagged as client-provided (rare, e.g. two dummies
        with the same name), the legacy behaviour is preserved: index1's rate
        is copied into index2.

        The is_client_provided flag is set to True in:
          • _initialize_products_at_primary()
          • _initialize_products_elsewhere()
        and remains False for all products created by _initialize_products_dummy().
        """
        exclude_upper = exclude_if_contains.upper()
        index1 = len(self.product_list) - 1
        while index1 > 0:
            if exclude_upper not in (self.product_list[index1].name or "").upper():
                found = False
                index2 = index1 - 1
                while not found and index2 >= 0:
                    if (self.product_list[index1].name or "").upper() == (self.product_list[index2].name or "").upper():
                        found = True
                    else:
                        index2 -= 1
                if found:
                    p1 = self.product_list[index1]  # later-added product
                    p2 = self.product_list[index2]  # earlier product (dummy or first seen)

                    # Merge balances — always sum into p2
                    p2.balance += p1.balance

                    # Determine which product's rates take priority
                    if p1.is_client_provided:
                        # Client product (p1) overrides all rate fields on the dummy (p2)
                        p2.if_asset_rate_per_month    = p1.if_asset_rate_per_month
                        p2.if_asset_growth_per_month  = p1.if_asset_growth_per_month
                        p2.if_liability_rate_per_month = p1.if_liability_rate_per_month
                        # The surviving product inherits the client-provided flag
                        p2.is_client_provided = True
                    elif p2.is_client_provided:
                        # p2 is already the client product — p1 is a late-added dummy;
                        # keep p2's rates unchanged (no action needed).
                        pass
                    else:
                        # Legacy behaviour: neither is flagged — copy p1's asset rate
                        # into p2 (mirrors original Java behaviour for completeness).
                        p2.if_asset_rate_per_month = p1.if_asset_rate_per_month

                    del self.product_list[index1]
            index1 -= 1

    def does_product_exist(self, name: str) -> bool:
        return any((p.name or "").upper() == name.upper() for p in self.product_list)

    def get_audit_info(self) -> dict:
        return {
            "taxEngineFallbackCount": len(self.tax_engine_fallbacks),
            "taxEngineFallbacks": list(self.tax_engine_fallbacks),
        }