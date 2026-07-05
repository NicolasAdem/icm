"""
model_io.py
Converted from: Input.java, Output.java, OutputResults.java

Contains the root input model (with all its pre-processing logic) and the
output models that hold simulation results.
"""

from __future__ import annotations
import math
from typing import List, Optional
from .utils import Utils
from .model_simple import (
    InputPersonalia, InputIncome, InputProduct,
    InputProject, InputExpectedResults,
)
from .model_parameters import Parameters


# ======================================================================
# Input
# ======================================================================

class Input:
    """
    Root input object for the simulation (loaded from input.json).
    Also contains the pre-processing business logic originally in Input.java.
    """

    def __init__(self):
        self.personalia: InputPersonalia = InputPersonalia()
        self.income_list: List[InputIncome] = []
        self.product_at_primary_list: List[InputProduct] = []
        self.product_elsewhere_list: List[InputProduct] = []
        self.project: InputProject = InputProject()
        self.expected_results: InputExpectedResults = InputExpectedResults()
        self.country: str = "BE"   # ISO 3166-1 alpha-2; default Belgium

    @classmethod
    def from_dict(cls, d: dict) -> "Input":
        obj = cls()
        obj.country = str(d.get("country", "BE") or "BE").upper().strip()
        if d.get("Personalia"):
            obj.personalia = InputPersonalia.from_dict(d["Personalia"])
        obj.income_list = [InputIncome.from_dict(i) for i in d.get("IncomeList") or []]
        obj.product_at_primary_list = [InputProduct.from_dict(p) for p in d.get("ProductAtPrimaryList") or []]
        obj.product_elsewhere_list = [InputProduct.from_dict(p) for p in d.get("ProductElsewhereList") or []]
        if d.get("Project"):
            obj.project = InputProject.from_dict(d["Project"])
        if d.get("ExpectedResults"):
            obj.expected_results = InputExpectedResults.from_dict(d["ExpectedResults"])
        return obj

    def deep_copy(self) -> "Input":
        obj = Input()
        obj.country = self.country  # must be copied before anything else uses it
        if self.personalia is not None:
            obj.personalia = self.personalia.deep_copy()
        obj.income_list = [i.deep_copy() for i in self.income_list]
        obj.product_at_primary_list = [p.deep_copy() for p in self.product_at_primary_list]
        obj.product_elsewhere_list = [p.deep_copy() for p in self.product_elsewhere_list]
        if self.project is not None:
            obj.project = self.project.deep_copy()
        if self.expected_results is not None:
            obj.expected_results = self.expected_results.deep_copy()
        return obj

    def to_dict(self) -> dict:
        return {
            "country": self.country,
            "Personalia": self.personalia.to_dict() if self.personalia else None,
            "IncomeList": [i.to_dict() for i in self.income_list],
            "ProductAtPrimaryList": [p.to_dict() for p in self.product_at_primary_list],
            "ProductElsewhereList": [p.to_dict() for p in self.product_elsewhere_list],
            "Project": self.project.to_dict() if self.project else None,
            "ExpectedResults": self.expected_results.to_dict() if self.expected_results else None,
        }

    # ------------------------------------------------------------------ #
    # Pre-processing methods (mirror Input.java)
    # ------------------------------------------------------------------ #

    def make_usable(self) -> None:
        """Ensure expected_results has at least a default event to snapshot."""
        if not self.expected_results.is_usable():
            self.expected_results.initialize_with_defaults()

    def check_if_own_funds_is_somewhere_and_if_not_add_it(self) -> None:
        """
        If the project specifies own funds, check whether sufficient assets
        already exist in the product lists.  If not, add the gap as a
        synthetic Savings Account in the elsewhere list.

        Fix S8
        ------
        The original code divided own_funds by number_of_credit_takers and
        then compared against _sum_assets() which divides each product's
        balance by its number_of_holders.  This is only consistent when
        number_of_holders == number_of_credit_takers for every product — a
        coincidence that does not hold for joint savings accounts on a solo
        mortgage.

        Correct approach: own_funds is a project-level total, so it must be
        compared against the project-level total of available assets (i.e.
        without dividing by holders).  _sum_assets_total() does this.
        The per-credit-taker split of own_funds is irrelevant for the
        sufficiency check — we only care whether the household has enough.
        """
        own_funds = Utils.to_usable_double(self.project.amount_own_funds, 0.0)
        if own_funds > Utils.EPSILON:
            own_funds = Utils.to_euro_amount(own_funds)
            assets_at_primary = self._sum_assets_total(self.product_at_primary_list)
            assets_elsewhere = self._sum_assets_total(self.product_elsewhere_list)
            assets_total = assets_at_primary + assets_elsewhere
            missing = -min(assets_total - own_funds, 0.0)
            if missing > Utils.EPSILON:
                product = InputProduct()
                product.name = "Savings account"
                product.balance = missing
                product.number_of_holders = 1
                self.product_elsewhere_list.append(product)

    def check_if_future_income_there_and_if_so_move_to_project(self) -> None:
        """Move any 'RentFuture' income entries from the main income list into the project."""
        to_keep = []
        for income in self.income_list:
            name = Utils.to_usable_string(income.type, "")
            if name.lower() == "rentfuture":
                self.project.income_list.append(income.deep_copy())
            else:
                to_keep.append(income)
        self.income_list = to_keep

    def check_if_acquired_is_somewhere_and_if_not_add_it(
        self, acquired_amount: float, parameters: Parameters
    ) -> None:
        """
        After running the acquired simulation, check that the person's
        current assets at least match the simulated acquired amount
        (scaled by acquired_factor).  Add a synthetic Savings Account
        for any shortfall, after accounting for rental-property wealth.
        """
        acquired_amount = acquired_amount * Utils.to_usable_double(parameters.acquired_factor, 1.0)
        acquired_amount = Utils.to_euro_amount(acquired_amount)
        if acquired_amount > Utils.EPSILON:
            assets_at_primary = self._sum_assets(self.product_at_primary_list)
            assets_elsewhere = self._sum_assets(self.product_elsewhere_list)
            assets_total = assets_at_primary + assets_elsewhere
            missing = -min(assets_total - acquired_amount, 0.0)

            # Offset missing by the estimated value of any rented property
            rent_existing = 0.0
            for income in self.income_list:
                name = Utils.to_usable_string(income.type, "")
                if name.lower() == "rentexisting":
                    amount = Utils.to_usable_double(income.amount, 0.0)
                    params_income = parameters.search_income_using_name(name)
                    if params_income is not None:
                        weight = Utils.to_usable_double(params_income.weight, 0.0)
                        type_of_euro = Utils.to_usable_integer(params_income.type_of_euro, 0)
                        amount = Utils.to_weighted_income_amount(amount, weight, type_of_euro)
                        rent_existing += amount
            # N1 fix: use per-request country multiplier from Parameters object.
            # parameters.rental_property_multiplier is Optional[float]; we use
            # Utils.to_usable_double() which accepts None and returns the fallback.
            # The fallback is Utils.RENTAL_PROPERTY_MULTIPLIER (class-level constant
            # loaded from parameters.json at startup), so behaviour is identical to
            # the pre-fix path when rental_property_multiplier is None.
            _rental_multiplier: float = Utils.to_usable_double(
                parameters.rental_property_multiplier,
                Utils.RENTAL_PROPERTY_MULTIPLIER,
            )
            value_of_asset_that_is_rented = Utils.to_euro_amount(
                rent_existing * _rental_multiplier
            )
            missing = -min(value_of_asset_that_is_rented - missing, 0.0)

            if missing > Utils.EPSILON:
                product = InputProduct()
                product.name = "Savings account"
                product.balance = missing
                product.number_of_holders = 1
                self.product_elsewhere_list.append(product)

    def check_if_future_income_there_and_if_so_move_to_income(self) -> None:
        """Inverse of check_if_future_income_there_and_if_so_move_to_project.
        Moves 'RentFuture' income back from the project into the main income list."""
        to_keep = []
        for income in self.project.income_list:
            name = Utils.to_usable_string(income.type, "")
            if name.lower() == "rentfuture":
                self.income_list.append(income.deep_copy())
            else:
                to_keep.append(income)
        self.project.income_list = to_keep

    def remove_own_funds_and_add_liability(self, tactics: str) -> None:
        """
        Remove own-funds amounts from asset products and add the credit as
        a new primary bank liability product.

        tactics == "FirstAtPrimaryThenElseWhere"  → drain primary bank assets first,
                                                then elsewhere assets.
        Any other value → drain elsewhere first, then primary bank assets.
        (Note: the Java original has a copy-paste bug where both branches
        use equalsIgnoreCase("FirstAtPrimaryThenElseWhere"), so the else branch
        was never reachable.  We preserve the same behaviour here.)
        """
        own_funds = Utils.to_usable_double(self.project.amount_own_funds, 0.0)
        amount_credit = Utils.to_usable_double(self.project.amount_credit, 0.0)
        number_of_credit_takers = Utils.to_usable_integer(self.project.number_of_credit_takers, 1)
        type_of_payment = Utils.to_usable_string(self.project.type_of_payment, "")
        rate_per_year = Utils.to_usable_double(self.project.rate_per_year, 0.0)
        maturity_in_months = Utils.to_usable_integer(self.project.maturity_in_months, 0)

        # Segment-stamping fix (2026-07-04): resolve the NBB borrower segment
        # NOW, while the input still contains only the client's DECLARED
        # products, and persist it as the explicit Project.BorrowerType.
        # Rationale: this method appends the project mortgage as a product
        # named "Primary Credit"; _resolve_borrower_segment's inference scans
        # the product lists for "CREDIT" in the name, so on the transformed
        # After input the project's own mortgage counted as "existing credit"
        # and every genuine first-time buyer was inferred as OTHER. Result:
        # FTB attach rates (Session C cross-sell segmentation) could never
        # fire through inference in the live pipeline, and downstream
        # consumers (counterfactual rent offset) inherited the wrong segment.
        # Explicit BorrowerType wins as documented — we only fill when empty.
        # Guard: tests/test_counterfactual_rent_offset.py
        # (TestSegmentStampedBeforeTransformation).
        if not getattr(self.project, "borrower_type", None):
            from backend.simulators.simulator_finances_of_person import (
                _resolve_borrower_segment,
            )
            _segment = _resolve_borrower_segment(self)
            if _segment is not None:
                self.project.borrower_type = _segment

        # step 1: remove own funds from assets
        amount_to_remove = own_funds / number_of_credit_takers
        if tactics.lower() == "firstatprimarythenelsewhere":
            if amount_to_remove > Utils.EPSILON:
                amount_to_remove = self._remove_amount_from_assets_at_primary("urrent", amount_to_remove)
            if amount_to_remove > Utils.EPSILON:
                amount_to_remove = self._remove_amount_from_assets_at_primary("avings", amount_to_remove)
            if amount_to_remove > Utils.EPSILON:
                amount_to_remove = self._remove_amount_from_assets_at_primary("nvestment", amount_to_remove)
            if amount_to_remove > Utils.EPSILON:
                amount_to_remove = self._remove_amount_from_assets_elsewhere("urrent", amount_to_remove)
            if amount_to_remove > Utils.EPSILON:
                amount_to_remove = self._remove_amount_from_assets_elsewhere("avings", amount_to_remove)
            if amount_to_remove > Utils.EPSILON:
                amount_to_remove = self._remove_amount_from_assets_elsewhere("nvestment", amount_to_remove)
        else:
            # Preserved Java behaviour (else branch was unreachable due to copy-paste bug)
            if amount_to_remove > Utils.EPSILON:
                amount_to_remove = self._remove_amount_from_assets_elsewhere("urrent", amount_to_remove)
            if amount_to_remove > Utils.EPSILON:
                amount_to_remove = self._remove_amount_from_assets_elsewhere("avings", amount_to_remove)
            if amount_to_remove > Utils.EPSILON:
                amount_to_remove = self._remove_amount_from_assets_elsewhere("nvestment", amount_to_remove)
            if amount_to_remove > Utils.EPSILON:
                amount_to_remove = self._remove_amount_from_assets_at_primary("urrent", amount_to_remove)
            if amount_to_remove > Utils.EPSILON:
                amount_to_remove = self._remove_amount_from_assets_at_primary("avings", amount_to_remove)
            if amount_to_remove > Utils.EPSILON:
                amount_to_remove = self._remove_amount_from_assets_at_primary("nvestment", amount_to_remove)

        # step 2: add the credit as a new liability
        if amount_credit > Utils.EPSILON:
            product = InputProduct()
            product.name = "Primary Credit"
            product.balance = -amount_credit
            product.number_of_holders = number_of_credit_takers
            product.liability_type = type_of_payment
            product.liability_rate_per_year = rate_per_year
            product.liability_remaining_maturity_in_months = maturity_in_months
            self.product_at_primary_list.append(product)

    def initialize_with_defaults(self) -> None:
        """Populate the object with a hard-coded example (mirrors Java initializeWithDefaults).

        Warning — M9
        ------------
        This method adds a "Primary Credit" product directly to
        product_at_primary_list as part of the example data.
        If remove_own_funds_and_add_liability() is subsequently called (as it
        is in Step 3 of the normal simulation pipeline), a *second* "Primary
        Credit" entry will be appended, resulting in two entries with the same
        name.  The simulator likely aggregates by name, which would double the
        mortgage liability in the After simulation.

        This method is intended for isolated tests and demonstrations only.
        Do NOT call it followed by the full simulation pipeline without first
        removing the pre-existing "Primary Credit" entry, or without guarding
        against duplicates in the product list.
        """
        from datetime import date
        self.personalia.gender = "Male"
        self.personalia.dat_of_birth = date(1978, 10, 21)
        self.personalia.number_of_dependants = 0

        income = InputIncome()
        income.type = "EmployeeSalary"
        income.profession = "EMPLOYEE PRIVATE SECTOR"
        income.fraction_of_time = 1.0
        income.amount = 2150.00
        self.income_list.append(income)

        self.project.amount_own_funds = 30000.00
        self.project.amount_credit = 200000.00
        self.project.number_of_credit_takers = 1
        self.project.type_of_payment = "Constant"
        self.project.rate_per_year = 0.025
        self.project.maturity_in_months = 240

        rent_future = InputIncome()
        rent_future.type = "RentFuture"
        rent_future.profession = None
        rent_future.fraction_of_time = None
        rent_future.amount = 375.00
        self.project.income_list.append(rent_future)

        current = InputProduct()
        current.name = "Primary Current Account"
        current.balance = 2000.00
        current.number_of_holders = 2
        self.product_at_primary_list.append(current)

        credit = InputProduct()
        credit.name = "Primary Credit"
        credit.balance = -215268.70
        credit.number_of_holders = 2
        credit.liability_type = "Constant"
        credit.liability_rate_per_year = 0.03
        credit.liability_remaining_maturity_in_months = 87
        self.product_at_primary_list.append(credit)

        savings = InputProduct()
        savings.name = "Savings Account"
        savings.balance = 12000.00
        savings.number_of_holders = 2
        self.product_elsewhere_list.append(savings)

        credit_card = InputProduct()
        credit_card.name = "Credit Card"
        credit_card.balance = -3485.42
        credit_card.number_of_holders = 1
        credit_card.liability_type = "Perpetual"
        credit_card.liability_rate_per_year = 0.05
        credit_card.liability_remaining_maturity_in_months = 99999
        self.product_elsewhere_list.append(credit_card)

    # ------------------------------------------------------------------ #
    # Private helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _sum_assets(product_list: List[InputProduct]) -> float:
        total = 0.0
        for product in product_list:
            balance = Utils.to_usable_double(product.balance, 0.0)
            holders = Utils.to_usable_integer(product.number_of_holders, 1)
            if product.is_asset():
                total += Utils.to_euro_amount(balance / holders)
        return total

    @staticmethod
    def _sum_assets_total(product_list: List[InputProduct]) -> float:
        """
        Sum of asset balances without dividing by number_of_holders.

        Used by check_if_own_funds_is_somewhere_and_if_not_add_it() (Fix S8)
        where own_funds is a household-level total and must be compared against
        the household's total assets, not a per-holder share.
        """
        total = 0.0
        for product in product_list:
            balance = Utils.to_usable_double(product.balance, 0.0)
            if product.is_asset():
                total += Utils.to_euro_amount(balance)
        return total

    def _remove_amount_from_assets_at_primary(
        self, product_name_to_match: str, amount_to_remove: float
    ) -> float:
        return self._remove_amount_from_list(
            self.product_at_primary_list, product_name_to_match, amount_to_remove
        )

    def _remove_amount_from_assets_elsewhere(
        self, product_name_to_match: str, amount_to_remove: float
    ) -> float:
        return self._remove_amount_from_list(
            self.product_elsewhere_list, product_name_to_match, amount_to_remove
        )

    @staticmethod
    def _remove_amount_from_list(
        product_list: List[InputProduct],
        product_name_to_match: str,
        amount_to_remove: float,
    ) -> float:
        """
        Drain `amount_to_remove` from matching asset products in `product_list`,
        returning whatever could not be removed (the leftover).

        Fix C4
        ------
        Two latent bugs in the original Java translation are corrected here:

        1. The method previously called ``product.balance = balance`` for every
           iteration, including products whose name did *not* match.  On a
           non-matching product, ``balance`` held the product's original balance
           (read at the top of the loop body), so the assignment was technically
           a no-op — but only because the variable was always re-read from
           ``product.balance`` at the start of the loop.  If any future refactor
           moves that read outside the loop, the bug would silently corrupt all
           non-matching products.  The assignment is now inside the name-match
           block only.

        2. No is_asset() guard existed.  A product with a negative balance
           (liability) whose name happens to contain the match string (e.g. a
           "Primary Credit" whose name contains "urrent" — it does not, but a
           future product could) would have its balance made more negative,
           silently increasing the client's debt.  The guard is now explicit:
           only asset products are touched.
        """
        match_upper = product_name_to_match.upper()
        for product in product_list:
            if amount_to_remove <= Utils.EPSILON:
                break
            # Fix C4(2): only drain asset products — never touch liabilities.
            if not product.is_asset():
                continue
            name = Utils.to_usable_string(product.name, "")
            if match_upper in name.upper():
                balance = Utils.to_usable_double(product.balance, 0.0)
                if balance >= amount_to_remove - Utils.EPSILON:
                    balance -= amount_to_remove
                    amount_to_remove = 0.0
                else:
                    amount_to_remove -= balance
                    balance = 0.0
                # Fix C4(1): only write back when the product was actually matched.
                product.balance = balance
        return amount_to_remove


# ======================================================================
# Output
# ======================================================================

class OutputResults:
    """
    Holds a single set of simulation results (snapshot at one point in time).
    """

    def __init__(self):
        self.label: Optional[str] = None
        self.total_balance_of_assets: Optional[float] = None
        self.total_balance_of_current_accounts: Optional[float] = None
        self.total_balance_of_savings_accounts: Optional[float] = None
        self.total_balance_of_investments: Optional[float] = None
        self.total_balance_of_group_insurances_employer: Optional[float] = None
        self.total_balance_of_liabilities: Optional[float] = None
        self.total_balance_of_products_with_negative_balance: Optional[float] = None
        self.total_balance_of_products_with_positive_balance: Optional[float] = None
        self.score: Optional[float] = None
        self.audit_info: dict = {}
        # Bank profit accumulator (SumOfPotentialProfit) — always the raw
        # finances.score value regardless of use_net_balance.  Used by
        # Simulator.get_return_on_equity() to compute ROE correctly.
        # Distinct from self.score, which holds net worth for display purposes.
        self.potential_score: Optional[float] = None

    def set_from(
        self,
        label: str,
        simulator_finances,
        use_net_balance: bool = True,
    ) -> None:
        """
        Populate this object from a SimulatorFinancesOfPerson snapshot.

        Parameters
        ----------
        label : str
            The snapshot label (e.g. 'Before', 'Acquired', 'BeforeAtAge60').
        simulator_finances : SimulatorFinancesOfPerson
            The finances object at the moment of the snapshot.
        use_net_balance : bool, default True
            When True  — the Score is set to (TotalBalanceOfAssets +
                         TotalBalanceOfLiabilities), i.e. net worth at
                         this moment.  This is correct for all Before/After
                         results (final and intermediate snapshots) because
                         the Java original stores net worth as the Score in
                         those cases.
            When False — the Score is set to simulator_finances.score, the
                         raw SumOfPotentialProfit / Potential accumulator.
                         This is only correct for the Acquired final result,
                         where apply_discounting_to_all() subsequently
                         amplifies the small discounted balance sum back to
                         net worth via the cancellation:
                             [balance × (1+r)^(−n)] / (1+r)^(−n) = balance.

        Background
        ----------
        In the Java original, every Score in the output equals
        TotalBalanceOfAssets + TotalBalanceOfLiabilities (net worth) at the
        snapshot moment.  For the Acquired result this equality is achieved
        indirectly through the Potential accumulator + discounting trick
        described above.  For all other results it must be set directly.
        """
        if label is not None:
            self.label = label
            if simulator_finances is not None:
                self.total_balance_of_assets = (
                    simulator_finances.calculate_total_balance_of_assets()
                )
                self.total_balance_of_current_accounts = (
                    simulator_finances.calculate_total_balance_of_current_accounts()
                )
                self.total_balance_of_savings_accounts = (
                    simulator_finances.calculate_total_balance_of_savings_accounts()
                )
                self.total_balance_of_investments = (
                    simulator_finances.calculate_total_balance_of_investments()
                )
                self.total_balance_of_group_insurances_employer = (
                    simulator_finances.calculate_total_balance_of_group_insurances_employer()
                )
                self.total_balance_of_liabilities = (
                    simulator_finances.calculate_total_balance_of_liabilities()
                )
                self.total_balance_of_products_with_negative_balance = (
                    simulator_finances.calculate_total_balance_of_products_with_negative_balance()
                )
                self.total_balance_of_products_with_positive_balance = (
                    simulator_finances.calculate_total_balance_of_products_with_positive_balance()
                )

                if use_net_balance:
                    # Score = net worth (assets + liabilities) at this moment.
                    # This is what the Java original stores for all Before/After
                    # results — both final and intermediate snapshots.
                    self.score = Utils.to_euro_amount(
                        (self.total_balance_of_assets or 0.0)
                        + (self.total_balance_of_liabilities or 0.0)
                    )
                else:
                    # Store the raw profit/balance accumulator so that
                    # apply_discounting_to_all() can amplify it back to net worth.
                    # Only correct for the Acquired final result.
                    self.score = simulator_finances.score

                # potential_score: meaning depends on the calling context.
                #
                # When use_net_balance=False (Acquired result only):
                #   This equals the raw SumOfPotentialProfit / Potential accumulator
                #   from the back-cast simulation.  After apply_discounting_to_all()
                #   amplifies self.score, potential_score retains the pre-amplification
                #   value.  Simulator.get_return_on_equity() MUST use this value —
                #   not self.score — to compute ROE correctly.
                #
                # When use_net_balance=True (Before / After / intermediate snapshots):
                #   potential_score equals simulator_finances.score which at these
                #   snapshots holds net worth, NOT bank profit.  It must NOT be used
                #   for ROE on these snapshot types.  ROE is only computed on the
                #   Acquired result; callers should guard on the snapshot label.
                #
                # Fix S9: the comment in the original code implied potential_score was
                # always the "NPV of bank profit", which is only true for Acquired.
                # The field assignment is unchanged; the contract is now explicit.
                self.potential_score = simulator_finances.score
                if hasattr(simulator_finances, "get_audit_info"):
                    self.audit_info = simulator_finances.get_audit_info()

    def calculate_score_rescaled(self, divisor: Optional[float] = None) -> Optional[float]:
        """
        Rescale the raw score to a human-readable index by dividing by
        Utils.SCORE_RESCALE_DIVISOR (default 100,000).

        The Score field holds net worth in euros (typically tens of thousands
        to low millions for a Belgian retail mortgage client).  Dividing by
        the rescale divisor produces an index that is easier to display in
        dashboards and compare across products and clients.

        The divisor is now a configurable constant in Utils rather than a
        hardcoded magic number.  Institutions can adjust it to match their
        target population's net-worth distribution.
        """
        if self.score is not None:
            score_divisor = divisor if divisor is not None else Utils.SCORE_RESCALE_DIVISOR
            if abs(score_divisor) < Utils.EPSILON:
                return None
            return self.score / score_divisor
        return None

    def apply_discounting_to_all(
        self, discount_rate_per_month: float, number_of_months: int
    ) -> None:
        """
        Adjust the Score by `number_of_months` months of discounting.

        For the Acquired result this is called with a negative number_of_months
        (e.g. −351 for a 47-year-old who started working at 18).  Dividing
        by (1+r)^(−351) is equivalent to multiplying by (1+r)^351, which
        amplifies the small Potential accumulator stored in set_from(...,
        use_net_balance=False) back to the person's net worth today.

        Note — M10 (naming)
        -------------------
        The method name says "to_all" but only self.score is discounted.
        Balance fields (TotalBalanceOfAssets etc.) are intentionally left
        un-discounted — they represent actual euro values at that point in
        time, not present-value estimates.  "to_all" refers to "all results
        objects in a collection" from the Java call site, not "all fields
        within this object".  Do not add discounting of balance fields here.
        """
        if self.score is not None:
            self.score = self.score / math.pow(
                1.0 + discount_rate_per_month, float(number_of_months)
            )
            self.score = Utils.to_euro_amount(self.score)

    def to_dict(self) -> dict:
        return {
            "Label": self.label,
            "TotalBalanceOfAssets": self.total_balance_of_assets,
            "TotalBalanceOfCurrentAccounts": self.total_balance_of_current_accounts,
            "TotalBalanceOfSavingsAccounts": self.total_balance_of_savings_accounts,
            "TotalBalanceOfInvestments": self.total_balance_of_investments,
            "TotalBalanceOfGroupInsurancesEmployer": self.total_balance_of_group_insurances_employer,
            "TotalBalanceOfLiabilities": self.total_balance_of_liabilities,
            "TotalBalanceOfProductsWithNegativeBalance": self.total_balance_of_products_with_negative_balance,
            "TotalBalanceOfProductsWithPositiveBalance": self.total_balance_of_products_with_positive_balance,
            "Score": self.score,
        }


class Output:
    """
    Aggregates all OutputResults snapshots produced during a simulation run.
    """

    def __init__(self):
        self.results_list: List[OutputResults] = []

    def add_results(self, label: str, simulator_finances) -> None:
        """
        Record an intermediate snapshot.  The Score is always net worth
        (use_net_balance=True) because these snapshots are not subsequently
        processed by apply_discounting_to_all().
        """
        result = OutputResults()
        result.set_from(label, simulator_finances, use_net_balance=True)
        self.results_list.append(result)

    def to_dict(self) -> dict:
        return {"ResultsList": [r.to_dict() for r in self.results_list]}