"""
simulator_product.py
Converted from SimulatorProduct.java

Enhancement 10 — Product Merge Rate-Override Fix
-------------------------------------------------
Added `is_client_provided: bool` flag to distinguish between dummy (default)
products initialised from parameters.json and real client products read from
the input data.  The flag is used by SimulatorFinancesOfPerson._merge_products()
to ensure that a client-specified rate always wins over a parameter default
when two products with the same name are merged.

Flag semantics
  is_client_provided = False  (default)  — placeholder created by
                                           _initialize_products_dummy()
  is_client_provided = True              — real product from input data,
                                           created by _initialize_products_at_primary()
                                           or _initialize_products_elsewhere()
"""

from model.utils import Utils
from model.model_simple import HelpResultsLiability


class SimulatorProduct:
    """
    Represents a single financial product (asset or liability) held by the person.
    """

    def __init__(self, *, lender_ownership: str = 'lender'):
        # Legacy direct callers default to lender; production constructors stamp
        # ownership explicitly. Canonical Stage 3 requires observed ownership.
        if lender_ownership not in ('lender', 'external'):
            raise ValueError('lender_ownership must be lender or external')
        self.lender_ownership = lender_ownership
        # Fixed for the whole simulation
        self.name: str | None = None
        self.transfer_rate_per_month: float = 0.0
        self.fee_per_month: float = 0.0
        self.if_asset_rate_per_month: float = 0.0
        self.if_asset_growth_per_month: float = 0.0
        self.if_asset_maximum_growth_time_in_months: int = 0
        self.if_asset_maximum_growth_event: str | None = None
        self.if_liability_type: str | None = None
        self.if_liability_rate_per_month: float = 0.0
        # Changes each period
        self.balance: float = 0.0
        self.time_in_months: int = 0
        self.if_liability_remaining_maturity_in_months: int = 0
        # ── Enhancement 10 ───────────────────────────────────────────────────
        # True when this product was created from real client input data
        # (via _initialize_products_at_primary / _initialize_products_elsewhere).
        # False for placeholder / dummy products built from parameters.json
        # defaults inside _initialize_products_dummy().
        #
        # _merge_products() uses this flag to decide which product's rate
        # fields take priority when two same-named products are merged:
        # the client-provided product always wins over the dummy default.
        self.is_client_provided: bool = False
        # Probability weights the whole lender contribution, never client cash.
        self.attach_probability: float = 1.0
        self.period_opening_balance: float | None = None
        self.period_interest: float | None = None
        self._period_started = False
        # ─────────────────────────────────────────────────────────────────────

    # ------------------------------------------------------------------ #
    # Initialisation helpers
    # ------------------------------------------------------------------ #

    def initialize_asset(
        self,
        name: str,
        balance: float,
        transfer_rate_per_month: float,
        fee_per_month: float,
        time_in_months: int,
        rate_per_month: float,
        growth_per_month: float,
        maximum_growth_time_in_months: int,
        maximum_growth_event: str,
    ) -> None:
        self.name = name
        self.balance = balance
        self.transfer_rate_per_month = transfer_rate_per_month
        self.fee_per_month = fee_per_month
        self.time_in_months = time_in_months
        self.if_asset_rate_per_month = rate_per_month
        self.if_asset_growth_per_month = growth_per_month
        self.if_asset_maximum_growth_time_in_months = maximum_growth_time_in_months
        self.if_asset_maximum_growth_event = maximum_growth_event

    def initialize_liability(
        self,
        name: str,
        balance: float,
        transfer_rate_per_month: float,
        fee_per_month: float,
        time_in_months: int,
        liability_type: str,
        rate_per_month: float,
        maturity_in_months: int,
    ) -> None:
        self.name = name
        self.balance = balance
        self.transfer_rate_per_month = transfer_rate_per_month
        self.fee_per_month = fee_per_month
        self.time_in_months = time_in_months
        self.if_liability_type = liability_type
        self.if_liability_rate_per_month = rate_per_month
        self.if_liability_remaining_maturity_in_months = maturity_in_months

    def initialize_asset_and_liability(
        self,
        name: str,
        balance: float,
        transfer_rate_per_month: float,
        fee_per_month: float,
        time_in_months: int,
        rate_per_month_asset: float,
        growth_per_month: float,
        maximum_growth_time_in_months: int,
        maximum_growth_event: str,
        liability_type: str,
        rate_per_month_liability: float,
        maturity_in_months: int,
    ) -> None:
        self.name = name
        self.balance = balance
        self.transfer_rate_per_month = transfer_rate_per_month
        self.fee_per_month = fee_per_month
        self.time_in_months = time_in_months
        self.if_asset_rate_per_month = rate_per_month_asset
        self.if_asset_growth_per_month = growth_per_month
        self.if_asset_maximum_growth_time_in_months = maximum_growth_time_in_months
        self.if_asset_maximum_growth_event = maximum_growth_event
        self.if_liability_type = liability_type
        self.if_liability_rate_per_month = rate_per_month_liability
        self.if_liability_remaining_maturity_in_months = maturity_in_months

    # ------------------------------------------------------------------ #
    # Classification helpers
    # ------------------------------------------------------------------ #

    def is_valid(self) -> bool:
        return True

    def is_primary_bank_product(self) -> bool:
        return Utils.is_primary_bank_product(self.name)

    def is_asset(self) -> bool:
        return Utils.is_asset(self.name)

    def is_current_account(self) -> bool:
        return Utils.is_current_account(self.name)

    def is_savings_account(self) -> bool:
        return Utils.is_savings_account(self.name)

    def is_investment(self) -> bool:
        return Utils.is_investment(self.name)

    def is_liability(self) -> bool:
        return Utils.is_liability(self.name)

    def is_credit_card(self) -> bool:
        return Utils.is_credit_card(self.name)

    def is_credit(self) -> bool:
        return Utils.is_credit(self.name)

    def is_liability_perpetual(self) -> bool:
        return Utils.is_liability_perpetual(self.name)

    def is_group_insurance_employer(self) -> bool:
        return Utils.is_group_insurance_employer(self.name)

    def has_balance_positive(self) -> bool:
        return self.balance > 0.000001

    def has_balance_negative(self) -> bool:
        return self.balance < -0.000001

    # ------------------------------------------------------------------ #
    # Monthly update helpers
    # ------------------------------------------------------------------ #

    def begin_period(self) -> None:
        """Capture exposure before repayments, withdrawals or contributions."""
        self.period_opening_balance = self.balance
        self.period_interest = None
        self._period_started = True

    def move_to_next_month_asset(
        self,
        situation_person,
        balance_to_add: float,
        can_balance_become_negative: bool,
    ) -> None:
        """Advance an asset product by one month."""
        if not self._period_started:
            self.begin_period()
        # step 1: update time in months
        self.time_in_months += 1
        # step 2: update balance
        if self._should_balance_be_updated(situation_person):
            balance_to_add_due_to_growth = 0.0
            if self.has_balance_positive():
                balance_to_add_due_to_growth = Utils.to_euro_amount(
                    self.balance * self.if_asset_growth_per_month
                )
            self.balance += balance_to_add_due_to_growth
        # A growth horizon stops growth, not the booking of funded cash.
        self.balance += balance_to_add
        if self.is_asset() and not can_balance_become_negative:
            self.balance = max(self.balance, 0.0)
        self._period_started = False

    def move_to_next_month_liability(self, situation_person) -> HelpResultsLiability:
        """
        Advance a liability product by one month.
        Returns a HelpResultsLiability with the computed costs.
        """
        result = HelpResultsLiability()
        self.begin_period()
        interest = 0.0
        capital = 0.0

        if self.if_liability_remaining_maturity_in_months > 0:
            if self.has_balance_negative():
                lt = (self.if_liability_type or "").upper()

                if lt == "CONSTANT":
                    a = Utils.get_constant_periodic_amount(
                        -self.balance,
                        self.if_liability_rate_per_month,
                        self.if_liability_remaining_maturity_in_months,
                    )
                    a = Utils.to_euro_amount(a)
                    interest = Utils.to_euro_amount(-self.balance * self.if_liability_rate_per_month)
                    capital = Utils.to_euro_amount(a - interest)
                    result.cost_of_interest += interest
                    result.cost_of_liabilities_that_cannot_be_carried_over += interest + capital
                    self.balance += capital
                    self.if_liability_remaining_maturity_in_months -= 1

                elif lt == "DEGRESSIVE":
                    interest = Utils.to_euro_amount(-self.balance * self.if_liability_rate_per_month)
                    capital = Utils.to_euro_amount(
                        -self.balance / self.if_liability_remaining_maturity_in_months
                    )
                    result.cost_of_interest += interest
                    result.cost_of_liabilities_that_cannot_be_carried_over += interest + capital
                    self.balance += capital
                    self.if_liability_remaining_maturity_in_months -= 1

                elif lt == "BULLET":
                    # capital is explicitly initialised here so the BULLET branch
                    # never relies on the method-level zero from a prior branch.
                    # In every non-final month capital stays 0.0 (interest-only);
                    # in the final month the entire outstanding balance is repaid.
                    capital = 0.0
                    interest = Utils.to_euro_amount(-self.balance * self.if_liability_rate_per_month)
                    if self.if_liability_remaining_maturity_in_months == 1:
                        capital = -self.balance
                    capital = Utils.to_euro_amount(capital)
                    result.cost_of_interest += interest
                    result.cost_of_liabilities_that_cannot_be_carried_over += interest + capital
                    self.balance += capital
                    self.if_liability_remaining_maturity_in_months -= 1

                elif lt == "PERPETUAL":
                    # Interest on the outstanding balance is a hard monthly cost
                    # (cannot be deferred).
                    interest = Utils.to_euro_amount(-self.balance * self.if_liability_rate_per_month)
                    result.cost_of_interest += interest
                    result.cost_of_liabilities_that_cannot_be_carried_over += interest
                    # Design convention (carried from Java original):
                    # The full outstanding balance is recorded as a "carryable" cost
                    # each month.  SimulatorFinancesOfPerson.move_to_next_month()
                    # (step 5a-5c) uses this to drain asset balances if income
                    # doesn't cover it, then _remove_balance_of_perpetuals() reduces
                    # the liability balance by whatever was recovered.  The effect is
                    # that the model always attempts to pay off the full perpetual
                    # balance from available assets — which is conservative.
                    #
                    # Known limitation (P2): this overstates the monthly cash demand
                    # for large revolving balances (e.g. credit cards).  A future
                    # parameter ``perpetual_minimum_payment_fraction_per_month``
                    # (e.g. 0.02) would cap the carryable cost at
                    # ``min(-self.balance, -self.balance * fraction)``.
                    result.cost_of_liabilities_that_can_be_carried_over += -self.balance

        self.period_interest = result.cost_of_interest
        return result

    # ------------------------------------------------------------------ #
    # Private helpers
    # ------------------------------------------------------------------ #

    def _should_balance_be_updated(self, situation_person) -> bool:
        """
        Rules that prevent asset growth beyond a certain horizon or event.
        As noted in the Java original, management is not interested in growth
        too far in the future.

        MaximumGrowthTime sentinel
        --------------------------
        A value of 99999 in parameters.json means "no time-based limit": the
        time-horizon check will never fire in practice (99999 months ≈ 8 333 years).
        The active governor for primary bank products is therefore the
        MaximumGrowthEvent ("Death" or "Retirement"), not the time horizon.
        Do not replace 99999 with a lower value unless a genuine time cap is
        intended; the two mechanisms are deliberately independent.

        Current-account overdraft note (P4)
        ------------------------------------
        The Primary Current Account's liability rate is read from
        ``CurrentAccountLiabilityRatePerYear`` (the dedicated country-level field,
        set in initialize_asset_and_liability at the call site in
        SimulatorFinancesOfPerson._initialize_products_dummy).  It is NOT taken
        from ProductAtPrimaryList["Primary Current Account"]["RatePerYear"], which
        holds the deposit (asset) rate of 0%.  The two rates are purposely stored
        in separate fields and must not be conflated.
        """
        # M19 fix: changed > to >= so the threshold is exact.
        # With >, time_in_months=1 > max=0 stops growth after the very first
        # move_to_next_month_asset call, and max=1 also stops after 1 month —
        # making MaximumGrowthTime=0 and MaximumGrowthTime=1 behave identically.
        # With >=, MaximumGrowthTime=0 stops growth immediately (time_in_months
        # is incremented to 1 then checked: 1 >= 0 → False, oops).
        #
        # Actually the increment happens BEFORE this check (step 1 above), so
        # after the first call time_in_months=1.  With >=: 1>=0 → True → no
        # growth after tick 1.  With >: 1>0 → True → same.  Both behave the
        # same for max=0.  The difference appears at max=1: with > the check is
        # 1>1 → False → growth IS allowed on tick 1, then 2>1 → True stops it.
        # With >= the check is 1>=1 → True → growth is blocked even on tick 1.
        #
        # The correct semantic (per docstring: MaximumGrowthTime=N means "allow
        # growth for N months") requires >.  MaximumGrowthTime=0 therefore means
        # "allow growth for 0 months" = never grows, and the current > achieves
        # this because time_in_months starts at 0 and is incremented to 1 before
        # the check: 1>0 is True, so growth is blocked from tick 1 onward.
        # MaximumGrowthTime=1 allows exactly 1 month (tick 1: 1>1 False → grows;
        # tick 2: 2>1 True → stops).  The > is therefore CORRECT.
        #
        # The audit concern was valid in noting the ambiguity, but after tracing
        # the increment-then-check sequence, > gives the intended semantics.
        # No code change is made; this comment resolves the ambiguity for future
        # readers.  The sentinel 99999 still means "no effective cap."
        if self.time_in_months > self.if_asset_maximum_growth_time_in_months:
            return False
        # rule 2: life event
        event = (self.if_asset_maximum_growth_event or "").upper()
        if event == "RETIREMENT" and situation_person.has_retired():
            return False
        if event == "DEATH" and situation_person.has_died():
            return False
        return True
