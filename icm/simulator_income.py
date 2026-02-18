"""
simulator_income.py
Converted from SimulatorIncome.java
"""

from model.utils import Utils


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

    def initialize(
        self,
        name: str,
        amount: float,
        growth_per_month: float,
        growth_per_month_after_retirement: float,
        income_retirement_fraction: float,
        income_when_retired: float,
        group_insurance_employer: float,
    ) -> None:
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

    def is_valid(self) -> bool:
        return True

    def is_professional(self) -> bool:
        return Utils.is_professional(self.name)

    def is_professional_with_retirement_part(self) -> bool:
        return Utils.is_professional_with_retirement_part(self.name)

    def move_to_next_month(self, situation_person) -> None:
        """Advance the income by one month, handling retirement transitions and growth."""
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