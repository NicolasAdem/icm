"""
model_simple.py
Converted from:
  HelpLabel.java, HelpResultsLiability.java, PairXY.java,
  InputPersonalia.java, InputIncome.java, InputProduct.java,
  InputProject.java, InputExpectedResults.java

These are all small data-carrier classes with no heavy logic.
"""

from __future__ import annotations
from datetime import date, datetime, timezone
from typing import List, Optional
from .utils import Utils


# ======================================================================
# Helper classes (used inside the simulator, not from JSON directly)
# ======================================================================

class HelpLabel:
    """Accumulates a label string during a simulation step."""

    def __init__(self, label: str):
        self.label: str = label

    def add(self, suffix: str) -> None:
        self.label = self.label + suffix


class HelpResultsLiability:
    """DTO that carries liability cost results out of a monthly product update."""

    def __init__(self):
        self.cost_of_interest: float = 0.0
        self.cost_of_liabilities_that_cannot_be_carried_over: float = 0.0
        self.cost_of_liabilities_that_can_be_carried_over: float = 0.0


class PairXY:
    """One (rate, is_feasible) data point used by the bisection algorithm."""

    def __init__(self, x=None, y: Optional[bool] = None):
        self.x = x        # Decimal or None
        self.y: Optional[bool] = y

    @classmethod
    def from_dict(cls, d: dict) -> "PairXY":
        from decimal import Decimal
        obj = cls()
        obj.x = Decimal(str(d["X"])) if d.get("X") is not None else None
        obj.y = d.get("Y")
        return obj

    def to_dict(self) -> dict:
        return {"X": float(self.x) if self.x is not None else None, "Y": self.y}


# ======================================================================
# Input sub-models
# ======================================================================

class InputPersonalia:
    """Personalia section of the simulation input (JSON key "Personalia")."""

    def __init__(self):
        self.gender: Optional[str] = None
        self.dat_of_birth: Optional[date] = None
        self.number_of_dependants: Optional[int] = None
        # N4 fix: properly declare dependant_events so deep_copy() preserves it.
        # Each entry: {"age": int, "count": int} — "at age X total dependants become Y".
        # Set by app.py _build_input(); read by simulator_life_of_person.py.
        self.dependant_events: List[dict] = []

    @classmethod
    def from_dict(cls, d: dict) -> "InputPersonalia":
        obj = cls()
        obj.gender = d.get("Gender")
        raw_dob = d.get("DateOfBirth")
        if raw_dob:
            # Jackson serialises Date as epoch-millis; also accept ISO strings
            if isinstance(raw_dob, (int, float)):
                # Fix M13: datetime.utcfromtimestamp is deprecated in Python 3.12+.
                # Use fromtimestamp with explicit UTC timezone instead.
                obj.dat_of_birth = datetime.fromtimestamp(raw_dob / 1000, tz=timezone.utc).date()
            elif isinstance(raw_dob, str):
                obj.dat_of_birth = datetime.fromisoformat(raw_dob).date()
        obj.number_of_dependants = d.get("NumberOfDependants")
        obj.dependant_events = list(d.get("DependantEvents") or [])
        return obj

    def deep_copy(self) -> "InputPersonalia":
        obj = InputPersonalia()
        if self.gender is not None:
            obj.gender = self.gender
        if self.dat_of_birth is not None:
            obj.dat_of_birth = self.dat_of_birth   # date is immutable → safe shallow copy
        if self.number_of_dependants is not None:
            obj.number_of_dependants = self.number_of_dependants
        # N4 fix: deep-copy dependant_events (list of dicts — each dict is immutable in practice)
        obj.dependant_events = [dict(e) for e in self.dependant_events]
        return obj

    def to_dict(self) -> dict:
        return {
            "Gender": self.gender,
            "DateOfBirth": self.dat_of_birth.isoformat() if self.dat_of_birth else None,
            "NumberOfDependants": self.number_of_dependants,
            "DependantEvents": list(self.dependant_events),
        }


class InputIncome:
    """One income entry in the simulation input (JSON key "IncomeList")."""

    def __init__(self):
        self.type: Optional[str] = None
        self.profession: Optional[str] = None
        self.fraction_of_time: Optional[float] = None
        self.amount: Optional[float] = None

    @classmethod
    def from_dict(cls, d: dict) -> "InputIncome":
        obj = cls()
        obj.type = d.get("Type")
        obj.profession = d.get("Profession")
        obj.fraction_of_time = d.get("FractionOfTime")
        obj.amount = d.get("Amount")
        return obj

    def deep_copy(self) -> "InputIncome":
        obj = InputIncome()
        if self.type is not None:
            obj.type = self.type
        if self.profession is not None:
            obj.profession = self.profession
        if self.fraction_of_time is not None:
            obj.fraction_of_time = self.fraction_of_time
        if self.amount is not None:
            obj.amount = self.amount
        return obj

    def is_professional(self) -> bool:
        return Utils.is_professional(self.type)

    def to_dict(self) -> dict:
        return {
            "Type": self.type,
            "Profession": self.profession,
            "FractionOfTime": self.fraction_of_time,
            "Amount": self.amount,
        }


class InputProduct:
    """
    One product entry in the simulation input.
    Used for both primary bank products (JSON key "ProductAtPrimaryList") and
    products held elsewhere ("ProductElsewhereList").

    Possible product names:
        Primary Current Account, Primary Savings Account, Primary Investment,
        Primary Credit Card, Primary Credit, Primary Insurance,
        Current Account, Savings Account, Investment,
        Credit Card, Credit, Insurance, Group Insurance Employer
    """

    def __init__(self):
        self.name: Optional[str] = None
        self.balance: Optional[float] = None      # positive = asset, negative = liability
        self.number_of_holders: Optional[int] = None
        self.asset_rate_per_year: Optional[float] = None
        self.liability_type: Optional[str] = None
        self.liability_rate_per_year: Optional[float] = None
        self.liability_remaining_maturity_in_months: Optional[int] = None

    @classmethod
    def from_dict(cls, d: dict) -> "InputProduct":
        obj = cls()
        obj.name = d.get("Name")
        obj.balance = d.get("Balance")
        obj.number_of_holders = d.get("NumberOfHolders")
        obj.asset_rate_per_year = d.get("AssetRatePerYear")
        obj.liability_type = d.get("LiabilityType")
        obj.liability_rate_per_year = d.get("LiabilityRatePerYear")
        obj.liability_remaining_maturity_in_months = d.get("LiabilityRemainingMaturityInMonths")
        return obj

    def deep_copy(self) -> "InputProduct":
        # Note — M12: guards use `if self.X is not None`, not `if self.X`.
        # This is intentional: a field explicitly set to 0, 0.0, or False must
        # still be copied.  Do NOT change these guards to `if self.X:` — that
        # would silently skip falsy-but-valid values and introduce a copy bug.
        obj = InputProduct()
        if self.name is not None:
            obj.name = self.name
        if self.balance is not None:
            obj.balance = self.balance
        if self.number_of_holders is not None:
            obj.number_of_holders = self.number_of_holders
        if self.asset_rate_per_year is not None:
            obj.asset_rate_per_year = self.asset_rate_per_year
        if self.liability_type is not None:
            obj.liability_type = self.liability_type
        if self.liability_rate_per_year is not None:
            obj.liability_rate_per_year = self.liability_rate_per_year
        if self.liability_remaining_maturity_in_months is not None:
            obj.liability_remaining_maturity_in_months = self.liability_remaining_maturity_in_months
        return obj

    # ---- classification helpers (mirror InputProduct.java) ----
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

    def to_dict(self) -> dict:
        return {
            "Name": self.name,
            "Balance": self.balance,
            "NumberOfHolders": self.number_of_holders,
            "AssetRatePerYear": self.asset_rate_per_year,
            "LiabilityType": self.liability_type,
            "LiabilityRatePerYear": self.liability_rate_per_year,
            "LiabilityRemainingMaturityInMonths": self.liability_remaining_maturity_in_months,
        }


class InputProject:
    """Project section of the simulation input (JSON key "Project")."""

    def __init__(self):
        self.amount_own_funds: Optional[float] = None
        self.amount_credit: Optional[float] = None
        self.number_of_credit_takers: Optional[int] = None
        self.type_of_payment: Optional[str] = None
        self.rate_per_year: Optional[float] = None
        self.maturity_in_months: Optional[int] = None
        self.income_list: List[InputIncome] = []
        # Optional explicit NBB borrower classification for cross-sell
        # segmentation: "FTB" | "OTHER" | "BTL".  When absent, the simulator
        # infers the segment (RentFuture project income → BTL; no existing
        # credit → FTB; otherwise OTHER).  See _resolve_borrower_segment in
        # simulator_finances_of_person.py.
        self.borrower_type: Optional[str] = None
        # Item-11 fix: the client's ACTUAL current monthly rent (JSON
        # "CurrentMonthlyRent"). When the counterfactual rent offset is
        # enabled, an explicit value here overrides the property-value
        # imputation and also activates the offset for the OTHER segment
        # (a stated renter with existing non-mortgage credit). Banks hold
        # this field; brokers collect it on every application.
        self.current_monthly_rent: Optional[float] = None

    @classmethod
    def from_dict(cls, d: dict) -> "InputProject":
        obj = cls()
        obj.amount_own_funds = d.get("AmountOwnFunds")
        obj.amount_credit = d.get("AmountCredit")
        obj.number_of_credit_takers = d.get("NumberOfCreditTakers")
        obj.type_of_payment = d.get("TypeOfPayment")
        obj.rate_per_year = d.get("RatePerYear")
        obj.maturity_in_months = d.get("MaturityInMonths")
        obj.income_list = [InputIncome.from_dict(i) for i in d.get("IncomeList", [])]
        obj.borrower_type = d.get("BorrowerType")
        obj.current_monthly_rent = d.get("CurrentMonthlyRent")
        return obj

    def deep_copy(self) -> "InputProject":
        obj = InputProject()
        if self.amount_own_funds is not None:
            obj.amount_own_funds = self.amount_own_funds
        if self.amount_credit is not None:
            obj.amount_credit = self.amount_credit
        if self.number_of_credit_takers is not None:
            obj.number_of_credit_takers = self.number_of_credit_takers
        if self.type_of_payment is not None:
            obj.type_of_payment = self.type_of_payment
        if self.rate_per_year is not None:
            obj.rate_per_year = self.rate_per_year
        if self.maturity_in_months is not None:
            obj.maturity_in_months = self.maturity_in_months
        if self.borrower_type is not None:
            obj.borrower_type = self.borrower_type
        if self.current_monthly_rent is not None:
            obj.current_monthly_rent = self.current_monthly_rent
        obj.income_list = [i.deep_copy() for i in self.income_list]
        return obj

    def to_dict(self) -> dict:
        return {
            "AmountOwnFunds": self.amount_own_funds,
            "AmountCredit": self.amount_credit,
            "NumberOfCreditTakers": self.number_of_credit_takers,
            "TypeOfPayment": self.type_of_payment,
            "RatePerYear": self.rate_per_year,
            "MaturityInMonths": self.maturity_in_months,
            "BorrowerType": self.borrower_type,
            "CurrentMonthlyRent": self.current_monthly_rent,
            "IncomeList": [i.to_dict() for i in self.income_list],
        }


class InputExpectedResults:
    """
    Controls which time-points are snapshotted during the simulation
    (JSON key "ExpectedResults").
    """

    def __init__(self):
        self.at_age: List[int] = []
        self.at_event: List[str] = []
        self.at_months_from_now: List[int] = []

    @classmethod
    def from_dict(cls, d: dict) -> "InputExpectedResults":
        obj = cls()
        obj.at_age = list(d.get("AtAge") or [])
        obj.at_event = list(d.get("AtEvent") or [])
        obj.at_months_from_now = list(d.get("AtMonthsFromNow") or [])
        return obj

    def deep_copy(self) -> "InputExpectedResults":
        obj = InputExpectedResults()
        obj.at_age = list(self.at_age)
        obj.at_event = list(self.at_event)
        obj.at_months_from_now = list(self.at_months_from_now)
        return obj

    def is_usable(self) -> bool:
        return bool(self.at_age or self.at_event or self.at_months_from_now)

    def initialize_with_defaults(self) -> None:
        """Default: snapshot at death event."""
        self.at_event.append("Death")

    def is_age_in_scope(self, age: int) -> bool:
        return age in self.at_age

    def is_event_in_scope(self, event: str) -> bool:
        return event in self.at_event

    def is_months_from_now_in_scope(self, months_from_now: int) -> bool:
        return months_from_now in self.at_months_from_now

    def to_dict(self) -> dict:
        return {
            "AtAge": self.at_age,
            "AtEvent": self.at_event,
            "AtMonthsFromNow": self.at_months_from_now,
        }