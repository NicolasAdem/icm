"""
simulator_finances_of_person.py
Converted from SimulatorFinancesOfPerson.java
"""

import logging
import math
from typing import List, Optional
from model.utils import Utils
from backend.simulators.simulator_income import SimulatorIncome
from backend.simulators.simulator_product import SimulatorProduct
from backend.simulators.simulator_cost_to_live import SimulatorCostToLive

# Multi-country tax engine (registry pattern).
# Imported at module level so import errors surface at startup rather than
# silently at runtime.  get_tax_engine(country_code) returns the correct engine
# for BE, NL, DE, FR, LU, DK; falls back to the Belgian engine for any
# unsupported country code.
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

log = logging.getLogger("icm")


# ────────────────────────────────────────────────────────────────────────────
# Cross-sell attach rate lookup (broker-dataset calibration, Pass A)
# ────────────────────────────────────────────────────────────────────────────
#
# The cross-sell attach rate is the empirical probability that a mortgage
# client also holds a given ancillary product at the primary bank.  Pass A
# applies only the Current Account rate, weighting the Primary Current
# Account's revenue-side fields (transfer_rate and fee) by the empirical
# attach probability.  Balance is NOT weighted — that represents the
# client's actual money, which doesn't shrink just because the model
# acknowledges uncertainty about whether the account exists.
#
# Source: Belgian mortgage broker dataset (anonymised), 3,930 closed deals
# across 18 lenders, vintage 2024-2026.  See config/countries/be.json →
# CrossSellPriorsBE block.
#
# This function returns None when no calibration data is available for the
# given country, so the call site can fall back to current model behaviour.
# Per-country gating is intentional: Belgium has empirical data, other
# countries do not.  See each non-Belgian country file's
# _cross_sell_priors_status field for the documented gap.
def _get_cross_sell_attach_rate(
    parameters,
    country_code: Optional[str],
    rate_key: str,
) -> Optional[float]:
    """
    Read CrossSellPriors{COUNTRY}.{rate_key} off the Parameters object.

    Currently only Belgium ("BE") has empirical calibration data; for any
    other country code the function returns None and the caller falls back
    to current model behaviour.  When additional countries gain calibration
    data, add the matching field to Parameters and extend this lookup.
    """
    if not country_code:
        return None
    cc = country_code.upper()

    # Map country code -> attribute name on Parameters.  Belgium is the
    # reference implementation; other countries are gated until empirical
    # data exists for them.
    block_attr = {
        "BE": "cross_sell_priors_be",
    }.get(cc)
    if block_attr is None:
        return None
    block = getattr(parameters, block_attr, None)
    if not isinstance(block, dict):
        return None

    # Schema resolution — two supported layouts for CrossSellPriors{XX}:
    #
    #   (1) FLAT (legacy, 2026-05 integration):
    #         {"CurrentAccountAttachRate": 0.8893, "FullBundleAttachRate": 0.7977, ...}
    #
    #   (2) NESTED (dataset-native, be.json "2026-06-rebuilt-v2" onwards):
    #         {"overall": {"CurrentAccount": {"attach_rate": 0.8893, "n": 3930}, ...},
    #          "full_bundle_attach": {"all_four_products": 0.7977, ...}, ...}
    #
    # The 2026-06 rebuild of be.json switched to layout (2) without updating
    # this reader, which silently disabled the broker-dataset calibration
    # (every lookup returned None).  Both layouts are now supported; the flat
    # key wins when both are present.  test_cross_sell_calibration.py asserts
    # the on-disk country file resolves to non-None rates so a future schema
    # change fails loudly instead of no-opping.
    value = block.get(rate_key)

    if value is None:
        _NESTED_OVERALL = {
            "CurrentAccountAttachRate":       "CurrentAccount",
            "SalaryDomiciliationAttachRate":  "SalaryDomiciliation",
            "MortgageLifeInsuranceAttachRate": "MortgageLifeInsurance",
            "HomeInsuranceAttachRate":        "HomeInsurance",
        }
        if rate_key == "FullBundleAttachRate":
            fb = block.get("full_bundle_attach")
            if isinstance(fb, dict):
                value = fb.get("all_four_products")
        elif rate_key in _NESTED_OVERALL:
            overall = block.get("overall")
            if isinstance(overall, dict):
                entry = overall.get(_NESTED_OVERALL[rate_key])
                if isinstance(entry, dict):
                    value = entry.get("attach_rate")

    if value is None:
        return None
    try:
        rate = float(value)
    except (TypeError, ValueError):
        return None
    if not (0.0 <= rate <= 1.0):
        return None
    return rate


# NBB borrower classification segments as they appear in the broker-partner
# priors' by_nbb_classification block.  Short codes are accepted on the input
# (Project.BorrowerType) and mapped here.
_NBB_SEGMENT_NAMES: dict[str, str] = {
    "FTB":   "Eigen bewoning - First Time Buyer",
    "OTHER": "Eigen bewoning - Other",
    "BTL":   "Buy to Let",
}

# Maps the simulator's flat rate keys to the product keys used inside the
# nested by_nbb_classification / overall blocks of the priors dataset.
_SEGMENT_PRODUCT_KEYS: dict[str, str] = {
    "CurrentAccountAttachRate":        "CurrentAccount",
    "SalaryDomiciliationAttachRate":   "SalaryDomiciliation",
    "MortgageLifeInsuranceAttachRate": "MortgageLifeInsurance",
    "HomeInsuranceAttachRate":         "HomeInsurance",
}


def _get_segmented_attach_rate(
    parameters,
    country_code: Optional[str],
    rate_key: str,
    borrower_segment: Optional[str],
) -> Optional[float]:
    """
    Attach rate for rate_key, preferring the borrower-segment-specific value
    from by_nbb_classification (FTB 93.5% vs BTL 73.7% for mortgage life
    insurance is a 20-point spread — material to CLV), falling back to the
    unsegmented rate from _get_cross_sell_attach_rate.
    """
    if borrower_segment and country_code and country_code.upper() == "BE":
        block = getattr(parameters, "cross_sell_priors_be", None)
        product_key = _SEGMENT_PRODUCT_KEYS.get(rate_key)
        segment_name = _NBB_SEGMENT_NAMES.get(borrower_segment.upper(), borrower_segment)
        if isinstance(block, dict) and product_key:
            nbb = block.get("by_nbb_classification")
            if isinstance(nbb, dict):
                entry = (nbb.get(segment_name) or {}).get(product_key)
                if isinstance(entry, dict):
                    try:
                        rate = float(entry.get("attach_rate"))
                        if 0.0 <= rate <= 1.0:
                            return rate
                    except (TypeError, ValueError):
                        pass
    return _get_cross_sell_attach_rate(parameters, country_code, rate_key)


def _resolve_borrower_segment(input_data) -> Optional[str]:
    """
    Resolve the NBB borrower segment for cross-sell segmentation.

    Priority:
      1. Explicit Project.BorrowerType ("FTB" | "OTHER" | "BTL") from input.
      2. Inference:
         - project income list contains RentFuture with a positive amount
           → the financed property produces rent → "BTL"
         - no existing credit product among the client's declared products
           → first property purchase → "FTB"
         - otherwise → "OTHER"
    Returns the short code, or None when there is no project at all.
    """
    project = getattr(input_data, "project", None)
    if project is None:
        return None
    explicit = getattr(project, "borrower_type", None)
    if explicit and str(explicit).upper() in _NBB_SEGMENT_NAMES:
        return str(explicit).upper()
    if not getattr(project, "amount_credit", None):
        return None

    for inc in list(getattr(project, "income_list", []) or []):
        inc_type = (getattr(inc, "type", None) or "").upper()
        amount = getattr(inc, "amount", None) or 0.0
        if "RENT" in inc_type and amount > 0:
            return "BTL"

    for plist_attr in ("product_at_primary_list", "product_elsewhere_list"):
        for prod in list(getattr(input_data, plist_attr, []) or []):
            name = (getattr(prod, "name", None) or "").upper()
            if "CREDIT" in name and "CARD" not in name:
                return "OTHER"
    return "FTB"


class SimulatorFinancesOfPerson:
    """
    Manages the complete financial state of a person during a simulation:
    products (assets & liabilities), income streams, cost-to-live, and scoring.
    """

    def __init__(self):
        self.product_list: List[SimulatorProduct] = []
        self.income_list: List[SimulatorIncome] = []
        self.cost_to_live: SimulatorCostToLive = SimulatorCostToLive()
        # Item-11 fix: counterfactual rent offset (After scenario only).
        # 0.0 (default) → CoL consumed exactly as computed; feature inert.
        self._counterfactual_rent_offset: float = 0.0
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
        self._initialize_products_dummy(parameters, None, input_data)
        self._initialize_incomes_acquired(input_data, parameters)
        self._initialize_cost_to_live_acquired(input_data, parameters)

    def initialize(
        self, input_data, parameters, output_results_acquired,
        scenario_label: Optional[str] = None,
    ) -> None:
        """Initialise for the main (forward-looking) simulation.

        scenario_label — "Before" | "After" | None. Threaded from
        Simulator.get_client_potential_score so the counterfactual rent
        offset (item-11 fix) can activate in the After world only.
        None (legacy callers) behaves exactly as before the fix.
        """
        self._initialize_other(parameters)
        self._initialize_products_dummy(parameters, output_results_acquired, input_data)
        self._initialize_products_at_primary(input_data, parameters)
        self._initialize_products_elsewhere(input_data, parameters)
        self._initialize_incomes(input_data, parameters)
        self._initialize_cost_to_live(parameters)
        self._initialize_counterfactual_rent_offset(input_data, parameters, scenario_label)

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

    def _initialize_products_dummy(self, parameters, output_results_acquired, input_data=None) -> None:
        """Create placeholder products for the three main primary bank accounts and group insurance.

        Cross-sell attach-rate weighting (Pass A, Belgium only)
        --------------------------------------------------------
        For countries with empirical cross-sell calibration data (see
        CrossSellPriors{XX} blocks in country JSON files), the Primary Current
        Account's revenue-side fields (transfer_rate and fee) are scaled by the
        empirical probability that a mortgage client actually holds this product
        at the primary bank.  This replaces the implicit assumption that 100% of
        mortgage clients hold a Primary Current Account.

        Balance is NOT weighted — it represents the client's real money in the
        model, which doesn't shrink because we acknowledge uncertainty.  Only
        the bank's revenue from this product is scaled.

        Countries without calibration data are unaffected (current behaviour
        preserved).  Belgium uses 88.93% as of the 2024-2026 vintage; see
        config/countries/be.json → CrossSellPriorsBE.
        """

        # Determine country code for cross-sell lookup.  Defaults to "BE"
        # when input_data.country is missing — this matches the existing ICM
        # convention documented in config/countries/be.json: "Belgian
        # country-specific parameters. Merged on top of parameters.json at
        # request time for any request with country=BE (the default)."
        country_code: Optional[str] = "BE"
        if input_data is not None:
            explicit_country = getattr(input_data, "country", None)
            if explicit_country:
                country_code = explicit_country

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

        # Apply cross-sell attach-rate weighting to revenue-side fields only.
        # When the country file provides a CrossSellPriors{XX} block (Belgium does;
        # other countries don't yet), the empirical attach rate scales the Primary
        # Current Account's transfer_rate and fee.  Balance is intentionally NOT
        # scaled — it represents the client's real money, not a probability.
        # Countries without calibration data are unaffected.
        # See _get_cross_sell_attach_rate docstring for the full rationale.
        ca_attach = _get_cross_sell_attach_rate(
            parameters, country_code, "CurrentAccountAttachRate"
        )
        if ca_attach is not None:
            transfer = transfer * ca_attach
            fee = fee * ca_attach
            log.debug(
                "Applied CurrentAccount attach rate %.4f for country %s "
                "(transfer and fee scaled).",
                ca_attach, country_code,
            )

        p = SimulatorProduct(lender_ownership='lender')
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
        # Same broker-dataset calibration as in _initialize_products_at_primary.
        # Defensive duplication: keeps dummy and merged product consistent so
        # that any code path that ends up using the dummy (e.g. when no
        # client-provided Primary Savings Account is present in the input)
        # still uses the calibrated rates.
        sav_attach = _get_cross_sell_attach_rate(
            parameters, country_code, "SalaryDomiciliationAttachRate"
        )
        if sav_attach is not None:
            transfer = transfer * sav_attach
            fee = fee * sav_attach
        p = SimulatorProduct(lender_ownership='lender')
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
        p = SimulatorProduct(lender_ownership='lender')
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
        p = SimulatorProduct(lender_ownership='external')
        p.initialize_asset(name, Utils.to_euro_amount(balance),
                           Utils.year_to_month(transfer), Utils.to_euro_amount(fee / 12.0),
                           0, Utils.year_to_month(rate), Utils.year_to_month(growth),
                           max_time, max_event)
        self.product_list.append(p)

        # No merge call here: at this point only the 4 placeholder products exist
        # and none share a name, so merging would be a no-op.  The real merge
        # calls happen at the end of _initialize_products_at_primary() and
        # _initialize_products_elsewhere() once client products have been added.

    def _initialize_products_at_primary(self, input_data, parameters) -> None:
        for input_product in input_data.product_at_primary_list:
            name = Utils.to_usable_string(input_product.name, "")
            balance = Utils.to_euro_amount(Utils.to_usable_double(input_product.balance, 0.0))
            number_of_holders = Utils.to_usable_integer(input_product.number_of_holders, 1)
            asset_rate_per_year = Utils.to_usable_double(input_product.asset_rate_per_year, 99999.99)
            liability_type = Utils.to_usable_string(input_product.liability_type, "Constant")
            # Do not default to a hardcoded Belgian rate when the input omits
            # liability_rate_per_year.  Capture None here and resolve it below
            # from parameters.json so each institution/country uses its own value.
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
                # ── Broker-dataset cross-sell calibration (Pass A) ──────
                # Scale the bank's revenue-side fields (transfer rate and fee)
                # by the empirical probability that this client actually holds
                # this product at the primary bank.  Balance is NOT scaled —
                # it represents real money that the client owns, not a
                # probability of relationship.
                #
                # The dummy product created in _initialize_products_dummy is
                # replaced by this client-provided product via _merge_products,
                # so the weighting has to happen HERE to survive the merge.
                #
                # Attach-rate sources (CrossSellPriorsBE, derived from 3,930
                # closed Belgian mortgage deals across 18 lenders, 2024-2026):
                #
                #   "Primary Current Account"  →  CurrentAccountAttachRate
                #                                  (88.93%, measured directly)
                #
                #   "Primary Savings Account"  →  SalaryDomiciliationAttachRate
                #                                  (88.47%, proxy: salary-
                #                                  domiciliated clients hold
                #                                  their main savings at the
                #                                  same bank)
                #
                #   "Primary Credit"           →  FullBundleAttachRate
                #                                  (79.77%, measured directly:
                #                                  probability that the
                #                                  ancillary product bundle is
                #                                  fully attached.  The mortgage
                #                                  margin in the simulator
                #                                  implicitly assumes the
                #                                  client takes the full
                #                                  relationship; in reality
                #                                  ~20% of mortgage clients do
                #                                  not, so the expected bank
                #                                  revenue per mortgage is
                #                                  scaled down accordingly.
                #                                  This is the empirically-
                #                                  grounded replacement for
                #                                  the prior implicit 100%
                #                                  bundle assumption.)
                # NOTE (2026-07): "Primary Credit" was removed from this map.
                # Applying FullBundleAttachRate to the mortgage scaled its
                # TransferRatePerYear (funding cost) DOWN, which INCREASED
                # the mortgage margin by ~22bp — an attach probability is
                # not a funding discount, and the anchor product being
                # priced is certain in the After world.  Attach weighting
                # belongs exclusively on ancillary products.  FullBundle
                # is reserved for bundle-level products (Session C:
                # mortgage life insurance, home insurance).
                _attach_rate_map = {
                    "Primary Current Account": "CurrentAccountAttachRate",
                    "Primary Savings Account": "SalaryDomiciliationAttachRate",
                }
                attach_key = _attach_rate_map.get(name)
                if attach_key is not None:
                    country_code = getattr(input_data, "country", None) or "BE"
                    attach_rate = _get_segmented_attach_rate(
                        parameters, country_code, attach_key,
                        _resolve_borrower_segment(input_data),
                    )
                    if attach_rate is not None:
                        transfer_rate_per_year = transfer_rate_per_year * attach_rate
                        fee_per_year = fee_per_year * attach_rate
                        log.debug(
                            "Applied %s attach rate %.4f to client product '%s' "
                            "(country %s).",
                            attach_key, attach_rate, name, country_code,
                        )
            # Liability rate resolution order:
            #   1. Explicit client value (from the request).
            #   2. RatePerYear from parameters.json for this product.
            #   3. 0.0 as a safe default.
            if liability_rate_per_year_input is not None:
                liability_rate_per_year = Utils.to_usable_double(liability_rate_per_year_input, 0.0)
            elif pp is not None:
                liability_rate_per_year = Utils.to_usable_double(
                    getattr(pp, "rate_per_year", 0.0), 0.0
                )
            else:
                liability_rate_per_year = 0.0
            sim_product = SimulatorProduct(lender_ownership='lender')
            sim_product.is_client_provided = True   # marks as real client data for merge priority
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
                # Product name is not recognised as an asset or liability.
                # Insurance products (e.g. "Primary Insurance") are a known example:
                # they appear in ProductAtPrimaryList but carry no balance in the model.
                # Any other unrecognised name is a data error and must be visible
                # in the audit trail.
                self.tax_engine_fallbacks.append({
                    "type": "unrecognised_product_at_primary",
                    "name": name,
                    "balance": balance,
                })
                log.warning(
                    "product_at_primary '%s' is neither an asset nor a liability — skipped. "
                    "Check Utils.is_asset / Utils.is_liability classification.",
                    name,
                )
        # ── Ancillary insurance products (Session C, 2026-07) ────────────
        # Mortgage Life Insurance (schuldsaldoverzekering) and Home Insurance
        # (brandverzekering) are fee-only revenue products conditional on the
        # client holding a mortgage.  They carry no balance (client net worth
        # and all balance fields are untouched); their FeePerYear — the
        # bank's expected annual distribution revenue per policy, from
        # parameters.json — flows into the CLV margin loop weighted by the
        # empirical attach rate for the client's NBB borrower segment
        # (FTB 93.5% / Other 87.2% / BTL 73.7% for MLI — a 20-point spread).
        # Missing parameters entry → FeePerYear 0.0 → product contributes
        # nothing (safe default, no silent invention of revenue).
        _has_credit = any(
            p.is_liability() and "CREDIT" in (p.name or "").upper()
            and "CARD" not in (p.name or "").upper()
            for p in self.product_list
        )
        if _has_credit:
            _country = getattr(input_data, "country", None) or "BE"
            _segment = _resolve_borrower_segment(input_data)
            _credit_maturities = [
                getattr(p, "if_liability_remaining_maturity", 0) or 0
                for p in self.product_list
                if p.is_liability() and "CREDIT" in (p.name or "").upper()
                and "CARD" not in (p.name or "").upper()
            ]
            _mli_months = max(_credit_maturities) if any(_credit_maturities) else 240
            for _ins_name, _rate_key, _months in (
                ("Mortgage Life Insurance", "MortgageLifeInsuranceAttachRate", _mli_months),
                ("Home Insurance",          "HomeInsuranceAttachRate",          99999),
            ):
                _attach = _get_segmented_attach_rate(
                    parameters, _country, _rate_key, _segment
                )
                if _attach is None:
                    continue  # no calibration data for this country — no product
                _pp = parameters.search_product_at_primary_using_name(_ins_name)
                _fee_year = Utils.to_usable_double(
                    getattr(_pp, "fee_per_year", 0.0) if _pp else 0.0, 0.0
                )
                if _fee_year <= 0.0:
                    log.debug(
                        "%s: no FeePerYear configured — skipping (attach %.4f unused).",
                        _ins_name, _attach,
                    )
                    continue
                _ins = SimulatorProduct(lender_ownership='lender')
                _ins.initialize_asset(
                    _ins_name, 0.0,
                    0.0,                                              # no transfer margin — fee-only
                    Utils.to_euro_amount(_fee_year * _attach / 12.0), # attach-weighted revenue
                    0, 0.0, 0.0,
                    _months, "NONE",
                )
                self.product_list.append(_ins)
                log.debug(
                    "Added %s: fee %.2f/yr x attach %.4f (segment=%s) for %d months.",
                    _ins_name, _fee_year, _attach, _segment or "overall", _months,
                )

        self._merge_products()

    def _initialize_products_elsewhere(self, input_data, parameters) -> None:
        for input_product in input_data.product_elsewhere_list:
            name = Utils.to_usable_string(input_product.name, "")
            balance = Utils.to_euro_amount(Utils.to_usable_double(input_product.balance, 0.0))
            number_of_holders = Utils.to_usable_integer(input_product.number_of_holders, 1)
            asset_rate_per_year = Utils.to_usable_double(input_product.asset_rate_per_year, 99999.99)
            liability_type = Utils.to_usable_string(input_product.liability_type, "Constant")
            # Same sentinel pattern as _initialize_products_at_primary: capture None
            # and resolve from parameters.json rather than hardcoding a default rate.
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
            sim_product = SimulatorProduct(lender_ownership='external')
            sim_product.is_client_provided = True   # marks as real client data for merge priority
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
                # Same silent-drop guard as _initialize_products_at_primary.
                self.tax_engine_fallbacks.append({
                    "type": "unrecognised_product_elsewhere",
                    "name": name,
                    "balance": balance,
                })
                log.warning(
                    "product_elsewhere '%s' is neither an asset nor a liability — skipped. "
                    "Check Utils.is_asset / Utils.is_liability classification.",
                    name,
                )
        self._merge_products()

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
            # Multi-country tax engine
            # For EmployeeSalary, CivilServant, and SelfEmployedIncome we
            # replace the flat weight-factor conversion with a full PIT +
            # social-contribution calculation via the country-appropriate engine.
            #
            # All other income types (RentExisting, RentFuture, …) continue
            # to use the lookup-table weight from parameters.json because no
            # generic tax treatment applies to them.
            #
            # use_tax_engine is False for the acquired (historical back-cast)
            # simulation: applying today's tax law to income from 10–25 years
            # ago is semantically wrong, and the acquired stage was calibrated
            # against the weight-based approximation.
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
                    # Log tax-engine failures so model reviewers can distinguish
                    # validated tax treatment from a weight-based fallback path.
                    log.warning(
                        "Tax engine fallback for %s/%s: %s: %s",
                        country_code, income_type, type(exc).__name__, exc,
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

                # When the profession exists only in the curve dataset (not in parameters.json
                # ProfessionList), use the curve's average annual growth as the flat-growth
                # fallback so the income stream is not silently initialised with zero growth.
                if params_profession is None:
                    try:
                        from engines.profession_curve_engine import ProfessionCurveEngine  # noqa: PLC0415
                        curve_growth = ProfessionCurveEngine.instance(country_code).average_growth_per_year(
                            profession
                        )
                        if curve_growth is not None:
                            growth_per_year = Utils.to_usable_double(curve_growth, growth_per_year)
                    except Exception as exc:
                        # Engine failure at this point means a missing/corrupt curve file.
                        # Log it so model reviewers can investigate; fall through to the
                        # growth_per_year already resolved from profession_defaults above.
                        log.warning(
                            "Could not read average growth from profession curve engine "
                            "for '%s' (%s: %s). Using parameters.json fallback growth.",
                            profession, type(exc).__name__, exc,
                        )

                # Curve mode is suppressed during the acquired (historical back-cast) pass
                # (use_tax_engine=False).  If curve mode were active here, the engine would
                # scale the curve using the client's current-age income as the career-start
                # baseline — which is far above the actual start-of-career level, producing
                # systematically inflated back-cast incomes and an overstated group-insurance
                # starting balance in the forward simulation.
                #
                # The acquired pass uses flat growth + weight-based net conversion throughout
                # (consistent: applying 2025 PIT rules to 15-year-old income is also wrong).
                # Passing profession_name=None keeps curve mode off for back-cast.
                #
                # For the forward pass (use_tax_engine=True), the raw gross amount is passed
                # as income_at_career_start_gross so the curve scales gross-to-gross rather
                # than net-to-gross (which would underestimate income by ~20% for employed types).
                # Current age anchors the curve-mode scaling: the declared
                # gross is the client's income TODAY, and the profession curve
                # supplies only the shape around that point (see
                # SimulatorIncome.initialize, SEMANTIC ANCHOR FIX 2026-07).
                current_age_years = None
                try:
                    dob = input_data.personalia.dat_of_birth
                    if dob is not None:
                        months = Utils.calculate_age_in_months_at(
                            dob, Utils.get_date_of_today()
                        )
                        current_age_years = Utils.map_age_in_months_to_decimal_years(months)
                except (AttributeError, TypeError):
                    current_age_years = None
                sim_income.initialize(
                    income_type, amount_weighted,
                    Utils.year_to_month(growth_per_year),
                    growth_per_month_after_retirement,
                    income_retirement_fraction, income_when_retired,
                    group_insurance_employer_fraction,
                    profession_name=None if not use_tax_engine else profession,
                    country_code=country_code,
                    income_at_career_start_gross=amount,
                    current_age_years=current_age_years,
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

        The tax engine is intentionally disabled here.  Applying today's PIT rules
        to historical income (from 10–25 years ago) would produce incorrect net
        figures and break regression golden outputs calibrated against the
        weight-based approximation.

        The rollback operates on the raw gross amount from the input, not on the
        post-tax net amount produced by _initialize_incomes().  Rolling back the
        net figure using a gross growth rate mixes two different bases and produces
        a systematically incorrect acquired income trajectory.  The correct
        approach is: roll back the gross amount to age-of-start, then apply the
        weight-based net conversion to the rolled-back gross value.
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

    def _initialize_counterfactual_rent_offset(
        self, input_data, parameters, scenario_label: Optional[str]
    ) -> None:
        """
        Item-11 fix (2026-07-02) — counterfactual housing treatment.

        THE BIAS. The sigmoid cost-to-live is fitted on total Belgian
        household expenditure, housing included, and is charged identically
        in the Before and After worlds. The After world additionally pays
        the full mortgage annuity, so an owner-occupier buyer keeps paying
        the implicit rent embedded in CoL for life. Measured on the 10
        sample clients this biased the CLV delta by −1.59 in aggregate
        (−1.31 → +0.28) and produced 6 spurious negative deltas; see
        docs/ICM_Counterfactual_Rent_Audit.md.

        THE FIX. In the After scenario only, monthly CoL is reduced by the
        rent the client no longer pays, floored at zero. The offset grows
        at the CoL minimum-growth rate (Belgian rents are index-linked).

        ACTIVATION — all of the following must hold:
          - parameters.OwnerOccupiedImputedRentEnabled is true
            (SHIPS TRUE since item 14, 2026-07-06 — config/parameters.json;
            goldens were regenerated once for the C13 + item-14 commit.
            Disabling is now the deliberate act, via make_pilot_params
            --set OwnerOccupiedImputedRentEnabled=false);
          - scenario_label == "After";
          - the project carries credit (amount_credit > 0);
          - the borrower segment is not BTL (a buy-to-let purchase does not
            change the client's own housing situation).

        RENT SOURCE, in priority order:
          1. Project.CurrentMonthlyRent — the client's actual rent (banks
             hold this; brokers collect it). Activates for FTB and OTHER.
          2. Imputation (own funds + credit) / OwnerOccupiedImputedRentMultiplier
             (fallback: RentalPropertyMultiplier, 350 ≈ 3.4% gross yield).
             FTB only: for OTHER (existing credit) the tenure transition is
             ambiguous, so imputation without a stated rent is not assumed.
        """
        self._counterfactual_rent_offset = 0.0
        if not getattr(parameters, "owner_occupied_imputed_rent_enabled", None):
            return
        if (scenario_label or "").upper() != "AFTER":
            return
        segment = _resolve_borrower_segment(input_data)
        if segment is None or segment == "BTL":
            return
        project = getattr(input_data, "project", None)

        explicit_rent = Utils.to_usable_double(
            getattr(project, "current_monthly_rent", None), 0.0
        )
        if explicit_rent > Utils.EPSILON:
            self._counterfactual_rent_offset = Utils.to_euro_amount(explicit_rent)
            return
        if segment != "FTB":
            return
        multiplier = Utils.to_usable_double(
            getattr(parameters, "owner_occupied_imputed_rent_multiplier", None),
            Utils.to_usable_double(
                getattr(parameters, "rental_property_multiplier", None),
                Utils.RENTAL_PROPERTY_MULTIPLIER,
            ),
        )
        if multiplier <= Utils.EPSILON:
            return
        property_value = (
            Utils.to_usable_double(getattr(project, "amount_own_funds", None), 0.0)
            + Utils.to_usable_double(getattr(project, "amount_credit", None), 0.0)
        )
        if property_value <= Utils.EPSILON:
            return
        self._counterfactual_rent_offset = Utils.to_euro_amount(
            property_value / multiplier
        )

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
        # do_income_update doubles as the minimum-update flag for SimulatorCostToLive:
        # both are False during the acquired (back-cast) pass and True during the
        # forward simulation, so a single flag governs both correctly.
        total_income = self.income_profession + self.income_other
        self.cost_to_live.move_to_next_month(total_income, simulator_life_of_person, do_income_update)
        # Item-11 fix: in the After world an owner-occupier no longer pays
        # rent, but the sigmoid CoL (fitted on total household expenditure,
        # housing included) still charges it. Subtract the counterfactual
        # rent, floored at zero. The offset grows at the CoL minimum-growth
        # rate on live forward steps only (Belgian rents are index-linked),
        # mirroring the semantics of the sigmoid's own minimum.
        # _counterfactual_rent_offset is 0.0 unless explicitly enabled via
        # OwnerOccupiedImputedRentEnabled — this line is then exactly the
        # legacy behaviour.
        if self._counterfactual_rent_offset > Utils.EPSILON and do_income_update:
            self._counterfactual_rent_offset = Utils.to_euro_amount(
                self._counterfactual_rent_offset
                * (1.0 + getattr(self.cost_to_live, "minimum_growth_per_month", 0.0))
            )
        cost_to_live_amount = max(
            Utils.to_euro_amount(
                self.cost_to_live.amount - self._counterfactual_rent_offset
            ),
            0.0,
        )
        self.cost_to_live_total += cost_to_live_amount

        # step 2b: cost of liabilities
        # The Primary Current Account is initialised as both asset and liability
        # (initialize_asset_and_liability) with if_liability_type = "PERPETUAL" and
        # maturity = 99,999.  When its balance goes negative (overdraft),
        # move_to_next_month_liability fires the PERPETUAL branch, which charges the
        # overdraft rate (CurrentAccountLiabilityRatePerYear) — not the deposit rate.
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
        # Steps 4 and 5 each use their own independent reduction_to_do / reduction_done
        # pair.  Do NOT accumulate reduction_done across steps — doing so would cause
        # double-counting of asset reductions.  Step 4 handles cannot-carry-over costs;
        # step 5 handles can-carry-over costs independently.
        reduction_to_do = 0.0
        reduction_done = 0.0
        if self.income_available >= cost_to_live_amount - 0.000001:
            self.income_available -= cost_to_live_amount
        else:
            reduction_to_do += cost_to_live_amount - self.income_available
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
            # Current account receives the residual so the three allocations sum
            # exactly to income_available.  Clamped to 0.0 to absorb any sub-cent
            # floating-point overshoot from the savings/investment rounding above
            # (fraction_savings + fraction_investment can round to just over 1.0 after
            # Utils.to_euro_amount, making the residual a tiny negative).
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

        Fee counting for dual asset+liability products (Primary Current Account)
        -------------------------------------------------------------------------
        The Primary Current Account satisfies both is_asset() and is_liability()
        because it can run negative.  Without a guard, fee_per_month would be
        added once in the asset block and again in the liability block, doubling
        the fee contribution to the CLV score.

        Guard: in the liability block, fee_per_month is only added when the
        product is NOT also classified as an asset.  For pure liabilities
        (credit cards, credits) the fee is still counted exactly once.
        For the current account (dual product) the fee is counted once — in
        the asset block.

        Scoring-mode whitelist (2026-07-09)
        -----------------------------------
        Historically any unrecognised definition_of_score silently fell
        through to the balance branch — a typo (e.g.
        "SumOfPotentialProfits") would silently score discounted balances
        instead of bank profit, corrupting the CLV without any error.
        The mode is now validated against the two modes the codebase
        actually uses (both callers in simulator.py):
          - "SumOfPotentialProfit" — forward CLV pass: discounted bank
            profit stream (margins + fees);
          - "Potential"            — acquired back-cast pass: discounted
            total product balances (the branch previously reached only
            by fallthrough).
        Anything else raises ValueError.
        """
        _KNOWN_MODES = ("SUMOFPOTENTIALPROFIT", "POTENTIAL")
        mode = (definition_of_score or "").upper()
        if mode not in _KNOWN_MODES:
            raise ValueError(
                f"_calculate_present_value: unknown definition_of_score "
                f"'{definition_of_score}'. Accepted values: "
                f"'SumOfPotentialProfit' (forward CLV pass), "
                f"'Potential' (acquired balance pass). "
                f"Refusing to fall through silently — a typo here would "
                f"score the wrong quantity."
            )
        total = 0.0
        discount_factor = 1.0 / ((1.0 + self.discount_rate_per_month) ** index_of_month)
        for product in self.product_list:
            if mode == 'SUMOFPOTENTIALPROFIT' and product.lender_ownership == 'external':
                continue
            if product.is_asset():
                if mode == "SUMOFPOTENTIALPROFIT":
                    margin = product.transfer_rate_per_month - product.if_asset_rate_per_month
                    total += product.balance * margin * discount_factor
                    # Fee-only ancillary insurance products expire with the
                    # underlying contract: Mortgage Life Insurance stops at
                    # mortgage maturity (max_growth_time carries the active
                    # lifetime), Home Insurance runs while alive (99999).
                    # All other assets keep the legacy behaviour: fee for life.
                    _name_upper = (product.name or "").upper()
                    if _name_upper in ("MORTGAGE LIFE INSURANCE", "HOME INSURANCE"):
                        if product.time_in_months < product.if_asset_maximum_growth_time_in_months:
                            total += product.fee_per_month * discount_factor
                    else:
                        total += product.fee_per_month * discount_factor
                else:
                    total += product.balance * discount_factor
            if product.is_liability():
                if mode == "SUMOFPOTENTIALPROFIT":
                    margin = product.if_liability_rate_per_month - product.transfer_rate_per_month
                    total += abs(product.balance) * margin * discount_factor
                    # Only count the fee for pure liabilities.  Dual asset+liability products
                    # (current account) already had their fee counted in the asset block above.
                    if not product.is_asset():
                        total += product.fee_per_month * discount_factor
                else:
                    total += product.balance * discount_factor
        if mode == "SUMOFPOTENTIALPROFIT":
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
            # C1 fix (conservation): select perpetuals by TYPE, not by name.
            #
            # The carryable cost that this method repays is generated in
            # SimulatorProduct.move_to_next_month_liability by the branch
            #     if_liability_type == "PERPETUAL"
            # which also fires for the Primary Current Account in overdraft
            # (it is initialised with if_liability_type="PERPETUAL").  The old
            # predicate here was product.is_liability_perpetual(), which is
            # NAME-based ("CREDIT CARD" in name) — the current account never
            # matched, so any payment debited in steps 5a/5b for the overdraft
            # portion was credited to no balance: the money was destroyed.
            # Proven arithmetically and by property test
            # (tests/test_conservation_invariants.py): a client with CA at
            # -500.00 lost exactly 500.00 in month 0; deficit clients had
            # their entire savings drained monthly into the void.
            #
            # Using the identical type-based predicate makes cost creation and
            # cost repayment symmetric by construction, which restores the
            # per-month ledger identity
            #     delta(B) = income + GI + growth - cost_to_live - interest.
            # SimulatorProduct.is_liability_perpetual() itself is left
            # unchanged (name-based) because other callers rely on the
            # name-based classification semantics.
            is_type_perpetual = (product.if_liability_type or "").upper() == "PERPETUAL"
            if reduction > reduction_done + 0.000001 and is_type_perpetual and product.has_balance_negative():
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

    # Products that must NEVER be merged, even when duplicated by name.
    # Credit products are excluded because merging two liabilities by summing
    # balances would corrupt their independent amortisation schedules and
    # rates. This explicit list replaces the historical substring rule
    # `exclude_if_contains="redit"` (a Java-port artefact that would also
    # have silently excluded any future product whose name merely contained
    # the letters "redit", e.g. "Accredited ..."). The list below is exactly
    # the set of names the substring rule matched across every configured
    # product in config/parameters.json, config/countries/*.json and
    # config/institutions/*.json (verified 2026-07-10, pinned by
    # tests/test_merge_exclusion_list.py), so the refactor is
    # behaviour-preserving by construction.
    _MERGE_EXCLUDED_PRODUCT_NAMES = frozenset({
        "CREDIT",
        "CREDIT CARD",
        "PRIMARY CREDIT",
        "PRIMARY CREDIT CARD",
    })

    def _merge_products(self) -> None:
        """
        Merge duplicate products (same name) by summing their balances.
        Products whose upper-cased name is in _MERGE_EXCLUDED_PRODUCT_NAMES
        (credit products) are skipped and keep their independent schedules.

        Rate priority on merge
        ----------------------
        When a dummy placeholder (added by _initialize_products_dummy) and a
        client-provided product (added by _initialize_products_at_primary or
        _initialize_products_elsewhere) share the same name, the client-provided
        product's rate fields take priority over the parameter defaults:
          • if_asset_rate_per_month   — client rate wins
          • if_asset_growth_per_month — client rate wins
          • if_liability_rate_per_month — client rate wins

        If neither product is client-provided (e.g. two dummies with the same
        name), the legacy behaviour is preserved: the later product's asset rate
        is copied into the earlier one.

        The is_client_provided flag is set to True in:
          • _initialize_products_at_primary()
          • _initialize_products_elsewhere()
        and remains False for all products created by _initialize_products_dummy().
        """
        index1 = len(self.product_list) - 1
        while index1 > 0:
            if (self.product_list[index1].name or "").upper() not in self._MERGE_EXCLUDED_PRODUCT_NAMES:
                found = False
                index2 = index1 - 1
                while not found and index2 >= 0:
                    if ((self.product_list[index1].name or "").upper() == (self.product_list[index2].name or "").upper()
                            and self.product_list[index1].lender_ownership == self.product_list[index2].lender_ownership):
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
