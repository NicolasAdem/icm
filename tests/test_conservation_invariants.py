"""
tests/test_conservation_invariants.py

Money-conservation property tests for SimulatorFinancesOfPerson.

Derived per-month ledger identity
=================================
Derived from the code of SimulatorFinancesOfPerson.move_to_next_month (steps
1-8) and SimulatorProduct.move_to_next_month_asset/liability — NOT from the
design sketch.  With

    B           = sum of product.balance over the whole product_list (signed),
    I           = income_profession + income_other          (step 1/3),
    GI          = group_insurance_employer                  (step 1, deposited step 8),
    CTL         = cost_to_live.amount                       (step 2a),
    INT         = cost_of_interest                          (step 2b, all liability types),
    GROWTH      = sum over products of the balance change credited by
                  move_to_next_month_asset beyond the explicit allocation
                  (if_asset_growth_per_month on the pre-update balance,
                  including the max(balance, 0) clamp correction)   (step 8),

the identity that must hold for EVERY month of EVERY client is:

    delta(B)  ==  I + GI + GROWTH - CTL - INT                       (+/- rounding)

Why the other flows cancel (the derivation):

* Amortizing liabilities (CONSTANT / DEGRESSIVE / BULLET, step 2b): the
  principal portion `capital` is added to the liability balance (+capital to B)
  AND booked into cost_of_liabilities_that_cannot_be_carried_over together
  with `interest`.  Step 4 pays that cost in full from income and, for any
  shortfall, from assets via _reduce_balance_of_assets(..., True) — the current
  account may go negative, so the shortfall is always fully drained (-NCC to B
  net of the income part).  NCC - sum(capital) = interest, hence only -INT
  survives.
* Carryable (PERPETUAL) costs (steps 5a-5c): the amount actually paid
  (reduction_done = income part + asset drains) must be re-credited onto the
  perpetual liability balances by _remove_balance_of_perpetuals, so step 5 is
  internally conserving when that re-credit happens.
* Residual income R (step 7) re-enters B through the current/savings/
  investment allocations in step 8, and paid4 + paid5 + R == I exactly.
* The group-insurance retirement transfer (step 7) is internal: the GI product
  balance is zeroed (-T) and T is added to the savings allocation (+T).
* Asset growth and the GI employer contribution are genuine inflows credited
  in step 8 (note: if_asset_RATE_per_month and fee_per_month exist only in the
  CLV score, never in client balances — they are correctly absent from the
  client ledger).

Tolerance (counted from the code, not hand-tuned)
=================================================
Euro-cent rounding (Utils.to_euro_amount) allows at most +/- 0.005 EUR per
rounding site.  Most rounding sites CANCEL exactly because the identical
rounded value appears on both sides of the ledger (e.g. `interest` is the same
rounded float added to the cost AND subtracted from income/assets; CTL is the
same rounded float consumed and accounted).  The sites that can put the two
sides of the identity apart are:

  1. round(income_available * fraction_savings)      — savings allocation (step 7)
  2. round(income_available * fraction_investment)   — investment allocation (step 7)
  3. the max(..., 0.0) clamp on the current-account residual absorbing the
     allocation overshoot when fractions round to just over 1.0 (step 7)
  4. round(reduction) at entry of _reduce_balance_of_assets — step 4b call
  5. round(reduction) at entry of _reduce_balance_of_assets — step 5b call
  6. round(reduction) at entry of _remove_balance_of_perpetuals — step 5c
  7. round(sum of GI balances) in the retirement-year transfer vs. the exact
     balances zeroed (step 7)
  8. the three 1e-6 epsilon comparisons in steps 4a/5a (bundled: <= 3e-6,
     counted conservatively as one full site)

  => 8 sites x 0.005 EUR  =  0.04 EUR per-month tolerance.

GROWTH is measured per product inside the instrumentation wrapper as
(balance_after - balance_before - balance_to_add), so step-8 rounding sites
cancel by construction; a separate per-product sanity bound (|growth| <=
|balance_before| * 0.05 + 0.005) guards against a runaway step-8 regression.

Additional invariants asserted every month
==========================================
* no NaN / inf anywhere (balances and all exposed flow fields);
* every pure liability (is_liability() and not is_asset()) has
  balance <= +0.011 EUR.  The 1.1-cent allowance is itself derived: in the
  final amortization month `capital = round(a) - round(interest)` can differ
  from the outstanding balance by two half-cent roundings, after which
  maturity hits 0 and the residual is frozen;
* savings, investment and group-insurance balances are never negative.

Failure protocol (per task instructions)
========================================
If the property fails, the test does NOT loosen the tolerance and the
simulator is NOT patched.  Hypothesis shrinks to the minimal failing client
and the assertion message prints the complete month ledger (every flow and
every product balance before/after) so the root cause can be located in the
code arithmetically.  See test_overdraft_carryover_payment_is_conserved for
the deterministic reproduction of the defect found this way.

Hermeticity: urllib.request.urlopen is blocked module-wide; no network access
can occur regardless of environment.
"""

from __future__ import annotations

import math
from datetime import date
from pathlib import Path
from typing import Any, Callable, Iterator, List, Tuple
from unittest.mock import patch

import pytest

try:
    from hypothesis import HealthCheck, given, settings
    from hypothesis import strategies as st
    _HYPOTHESIS_AVAILABLE = True
except ImportError:  # pragma: no cover - exercised only where hypothesis is absent
    _HYPOTHESIS_AVAILABLE = False

from backend.model.utils import Utils
from backend.model.model_io import Input, OutputResults
from backend.simulators.simulator_finances_of_person import SimulatorFinancesOfPerson
from backend.simulators.simulator_life_of_person import SimulatorLifeOfPerson
from backend.simulators.simulator_product import SimulatorProduct

# ---------------------------------------------------------------------------
# Constants derived in the module docstring
# ---------------------------------------------------------------------------
_ROUNDING_SITES_PER_MONTH = 8
_PER_MONTH_TOLERANCE_EUR = _ROUNDING_SITES_PER_MONTH * 0.005          # = 0.04
_LIABILITY_OVERSHOOT_TOLERANCE_EUR = 0.011   # two half-cent roundings + dust
_MAX_MONTHS = 600
_TESTS_DIR = Path(__file__).resolve().parent
_PARAMETERS_PATH = _TESTS_DIR.parent / "config" / "parameters.json"


# ---------------------------------------------------------------------------
# Hermeticity + shared fixtures
# ---------------------------------------------------------------------------
@pytest.fixture(autouse=True)
def _no_network() -> Iterator[None]:
    """Block all urllib network access for every test in this module."""
    with patch("urllib.request.urlopen", side_effect=OSError("network blocked by test")):
        yield


@pytest.fixture(scope="module")
def parameters() -> Any:
    """Load the merged BE parameter set once for the whole module."""
    if not _PARAMETERS_PATH.exists():
        pytest.skip(
            f"parameters.json not found at {_PARAMETERS_PATH} - cannot build "
            f"the simulation parameter set in this environment."
        )
    with patch("urllib.request.urlopen", side_effect=OSError("network blocked by test")):
        return Utils().retrieve_parameters(str(_PARAMETERS_PATH), "BE")


# ---------------------------------------------------------------------------
# Client construction
# ---------------------------------------------------------------------------
def _date_of_birth_for_age(age_years: int) -> str:
    """ISO date string putting the client at exactly `age_years` (to the month)."""
    today = Utils.get_date_of_today()
    year = today.year - age_years
    day = min(today.day, 28)  # safe in every month
    return date(year, today.month, day).isoformat()


def _build_input(client: dict) -> Input:
    """Build a real Input object through the production JSON path."""
    payload = {
        "Personalia": {
            "Gender": client["gender"],
            "DateOfBirth": _date_of_birth_for_age(client["age"]),
            "NumberOfDependants": client["dependants"],
            "DependantEvents": client["dependant_events"],
        },
        "IncomeList": client["incomes"],
        "ProductAtPrimaryList": client["products_at_primary"],
        "ProductElsewhereList": client["products_elsewhere"],
        "ExpectedResults": {"AtEvent": ["Death"]},
    }
    return Input.from_dict(payload)


def _initialize_simulators(
    client: dict, parameters: Any
) -> Tuple[SimulatorLifeOfPerson, SimulatorFinancesOfPerson]:
    input_data = _build_input(client)

    # Retirement age is a Parameters field; override the loaded default per
    # client without mutating the shared module-scoped object permanently.
    original_retirement = parameters.age_of_retirement
    parameters.age_of_retirement = client["retirement_age"]
    try:
        life = SimulatorLifeOfPerson()
        life.initialize(input_data, parameters)

        acquired = OutputResults()
        acquired.total_balance_of_group_insurances_employer = client["group_insurance_balance"]

        finances = SimulatorFinancesOfPerson()
        finances.initialize(input_data, parameters, acquired)
    finally:
        parameters.age_of_retirement = original_retirement
    return life, finances


# ---------------------------------------------------------------------------
# Instrumentation
# ---------------------------------------------------------------------------
class _AssetUpdateRecord:
    __slots__ = ("name", "balance_before", "balance_to_add", "balance_after", "growth")

    def __init__(
        self, name: str, balance_before: float, balance_to_add: float, balance_after: float
    ) -> None:
        self.name = name
        self.balance_before = balance_before
        self.balance_to_add = balance_to_add
        self.balance_after = balance_after
        # Everything the product credited beyond the explicit allocation:
        # the if_asset_growth_per_month accrual plus any clamp correction.
        self.growth = balance_after - balance_before - balance_to_add


class _MonthLedger:
    """Captured flows and balances for a single move_to_next_month call."""

    def __init__(self, month: int) -> None:
        self.month = month
        self.balances_before: List[Tuple[str, float]] = []
        self.balances_after: List[Tuple[str, float]] = []
        self.income_profession = 0.0
        self.income_other = 0.0
        self.group_insurance_employer = 0.0
        self.cost_to_live = 0.0
        self.cost_of_interest = 0.0
        self.cost_cannot_carry_over = 0.0
        self.cost_can_carry_over = 0.0
        self.income_available_residual = 0.0
        self.put_in_current = 0.0
        self.put_in_savings = 0.0
        self.put_in_investment = 0.0
        self.asset_updates: List[_AssetUpdateRecord] = []

    @property
    def total_before(self) -> float:
        return sum(b for _, b in self.balances_before)

    @property
    def total_after(self) -> float:
        return sum(b for _, b in self.balances_after)

    @property
    def growth(self) -> float:
        return sum(r.growth for r in self.asset_updates)

    @property
    def expected_delta(self) -> float:
        return (
            self.income_profession
            + self.income_other
            + self.group_insurance_employer
            + self.growth
            - self.cost_to_live
            - self.cost_of_interest
        )

    @property
    def measured_delta(self) -> float:
        return self.total_after - self.total_before

    @property
    def residual(self) -> float:
        return self.measured_delta - self.expected_delta

    def format(self) -> str:
        lines = [
            f"=== month {self.month} ledger ===",
            f"  income_profession        = {self.income_profession:14.2f}",
            f"  income_other             = {self.income_other:14.2f}",
            f"  group_insurance_employer = {self.group_insurance_employer:14.2f}",
            f"  asset growth (measured)  = {self.growth:14.6f}",
            f"  cost_to_live             = {self.cost_to_live:14.2f}",
            f"  cost_of_interest         = {self.cost_of_interest:14.2f}",
            f"  cost cannot-carry-over   = {self.cost_cannot_carry_over:14.2f}",
            f"  cost can-carry-over      = {self.cost_can_carry_over:14.2f}",
            f"  residual income          = {self.income_available_residual:14.2f}",
            f"  allocations cur/sav/inv  = {self.put_in_current:.2f} / "
            f"{self.put_in_savings:.2f} / {self.put_in_investment:.2f}",
            f"  expected delta(B)        = {self.expected_delta:14.6f}",
            f"  measured delta(B)        = {self.measured_delta:14.6f}",
            f"  RESIDUAL (measured-exp.) = {self.residual:14.6f}",
            "  product balances (before -> after):",
        ]
        after = dict(self.balances_after)
        for name, before in self.balances_before:
            lines.append(f"    {name:32s} {before:14.2f} -> {after.get(name, float('nan')):14.2f}")
        return "\n".join(lines)


def _wrap_asset_updates(records: List[_AssetUpdateRecord]) -> Callable[[], None]:
    """
    Wrap SimulatorProduct.move_to_next_month_asset at class level, recording
    (balance_before, balance_to_add, balance_after) per call.  The original
    method is always invoked - the simulator itself is never modified.
    Returns a restore() callable - invoke it in a finally block.
    """
    original = SimulatorProduct.move_to_next_month_asset

    def wrapper(
        self: SimulatorProduct,
        situation_person: Any,
        balance_to_add: float,
        can_balance_become_negative: bool,
    ) -> None:
        before = self.balance
        original(self, situation_person, balance_to_add, can_balance_become_negative)
        records.append(
            _AssetUpdateRecord(self.name or "?", before, balance_to_add, self.balance)
        )

    def restore() -> None:
        SimulatorProduct.move_to_next_month_asset = original  # type: ignore[method-assign]

    SimulatorProduct.move_to_next_month_asset = wrapper  # type: ignore[method-assign]
    return restore


def _capture_month(
    month: int,
    life: SimulatorLifeOfPerson,
    finances: SimulatorFinancesOfPerson,
    parameters: Any,
    do_income_update: bool,
) -> _MonthLedger:
    ledger = _MonthLedger(month)
    ledger.balances_before = [(p.name or "?", p.balance) for p in finances.product_list]

    records: List[_AssetUpdateRecord] = []
    restore = _wrap_asset_updates(records)
    try:
        finances.move_to_next_month(month, "SumOfPotentialProfit", life, do_income_update, parameters)
    finally:
        restore()

    ledger.asset_updates = records
    ledger.balances_after = [(p.name or "?", p.balance) for p in finances.product_list]
    ledger.income_profession = finances.income_profession
    ledger.income_other = finances.income_other
    ledger.group_insurance_employer = finances.group_insurance_employer
    ledger.cost_to_live = finances.cost_to_live.amount
    ledger.cost_of_interest = finances.cost_of_interest
    ledger.cost_cannot_carry_over = finances.cost_of_liabilities_that_cannot_be_carried_over
    ledger.cost_can_carry_over = finances.cost_of_liabilities_that_can_be_carried_over
    ledger.income_available_residual = finances.income_available
    ledger.put_in_current = finances.income_that_was_put_in_current
    ledger.put_in_savings = finances.income_that_was_put_in_savings
    ledger.put_in_investment = finances.income_that_was_put_in_investment
    return ledger


def _assert_month_invariants(client: dict, ledger: _MonthLedger, finances: SimulatorFinancesOfPerson) -> None:
    context = f"client={client!r}\n{ledger.format()}"

    # 1. No NaN / inf anywhere.
    flow_values = [
        ledger.income_profession, ledger.income_other, ledger.group_insurance_employer,
        ledger.cost_to_live, ledger.cost_of_interest, ledger.cost_cannot_carry_over,
        ledger.cost_can_carry_over, ledger.income_available_residual,
        ledger.put_in_current, ledger.put_in_savings, ledger.put_in_investment,
    ] + [b for _, b in ledger.balances_after]
    for v in flow_values:
        assert math.isfinite(v), f"non-finite value {v!r} in month {ledger.month}\n{context}"

    # 2. Per-product growth sanity bound (guards step 8 without re-deriving it).
    for r in ledger.asset_updates:
        bound = abs(r.balance_before) * 0.05 + 0.005
        assert abs(r.growth) <= bound, (
            f"month {ledger.month}: product '{r.name}' credited {r.growth:.6f} beyond its "
            f"allocation, exceeding the 5%/month sanity bound {bound:.6f}\n{context}"
        )

    # 3. Pure liabilities stay <= 0 (+ derived 1.1-cent amortization allowance).
    for p in finances.product_list:
        if p.is_liability() and not p.is_asset():
            assert p.balance <= _LIABILITY_OVERSHOOT_TOLERANCE_EUR, (
                f"month {ledger.month}: liability '{p.name}' has positive balance "
                f"{p.balance:.4f}\n{context}"
            )
        if p.is_savings_account() or p.is_investment() or p.is_group_insurance_employer():
            assert p.balance >= -1e-9, (
                f"month {ledger.month}: '{p.name}' went negative: {p.balance:.6f}\n{context}"
            )

    # 4. The conservation identity itself.
    assert abs(ledger.residual) <= _PER_MONTH_TOLERANCE_EUR, (
        f"MONEY NOT CONSERVED in month {ledger.month}: residual "
        f"{ledger.residual:.6f} EUR exceeds tolerance {_PER_MONTH_TOLERANCE_EUR} EUR "
        f"({_ROUNDING_SITES_PER_MONTH} rounding sites x 0.005).\n{context}"
    )


def _run_client(client: dict, parameters: Any, max_months: int = _MAX_MONTHS) -> None:
    life, finances = _initialize_simulators(client, parameters)

    # Mirror Simulator.get_client_potential_score: month 0 without income
    # update, then monthly steps; the loop stops at death BEFORE the financial
    # update, exactly as the production loop does.
    ledger = _capture_month(0, life, finances, parameters, do_income_update=False)
    _assert_month_invariants(client, ledger, finances)
    for month in range(1, max_months + 1):
        life.move_to_next_month()
        if life.has_died():
            break
        ledger = _capture_month(month, life, finances, parameters, do_income_update=True)
        _assert_month_invariants(client, ledger, finances)


# ---------------------------------------------------------------------------
# Hypothesis strategies — randomized but realistic clients
# ---------------------------------------------------------------------------
if _HYPOTHESIS_AVAILABLE:

    _PROFESSIONS = st.sampled_from(
        ["EMPLOYEE PRIVATE SECTOR", "CIVIL SERVANT", "NURSE", "SOFTWARE DEVELOPER", "UNKNOWN"]
    )
    _INCOME_TYPES = st.sampled_from(["EmployeeSalary", "CivilServant", "SelfEmployedIncome"])
    _EURO = st.integers  # draw integers of cents/euros for clean shrinking

    @st.composite
    def _income_list(draw: st.DrawFn) -> List[dict]:
        incomes: List[dict] = [{
            "Type": draw(_INCOME_TYPES),
            "Profession": draw(_PROFESSIONS),
            "FractionOfTime": draw(st.sampled_from([0.5, 0.8, 1.0])),
            "Amount": float(draw(_EURO(min_value=800, max_value=15_000))),
        }]
        if draw(st.booleans()):
            incomes.append({
                "Type": "RentExisting",
                "Profession": None,
                "FractionOfTime": 0.0,
                "Amount": float(draw(_EURO(min_value=0, max_value=2_000))),
            })
        return incomes

    @st.composite
    def _client(draw: st.DrawFn) -> dict:
        age = draw(st.integers(min_value=20, max_value=60))

        n_dependants = draw(st.integers(min_value=0, max_value=3))
        dependant_events: List[dict] = []
        if draw(st.booleans()):
            event_age = draw(st.integers(min_value=age + 1, max_value=70))
            dependant_events.append(
                {"age": event_age, "count": draw(st.integers(min_value=0, max_value=4))}
            )

        # --- portfolio: realistic combinations, including overdraft starts ---
        at_primary: List[dict] = [{
            "Name": "Primary Current Account",
            "Balance": float(draw(_EURO(min_value=-2_000, max_value=20_000))),
            "NumberOfHolders": draw(st.integers(min_value=1, max_value=2)),
            "AssetRatePerYear": 0.005,
        }]
        if draw(st.booleans()):
            at_primary.append({
                "Name": "Primary Savings Account",
                "Balance": float(draw(_EURO(min_value=0, max_value=50_000))),
                "NumberOfHolders": 1,
            })
        if draw(st.booleans()):
            at_primary.append({
                "Name": "Primary Credit",
                "Balance": float(-draw(_EURO(min_value=5_000, max_value=300_000))),
                "NumberOfHolders": draw(st.integers(min_value=1, max_value=2)),
                "LiabilityType": "Constant",
                "LiabilityRatePerYear": draw(st.sampled_from([0.01, 0.025, 0.04, 0.06])),
                "LiabilityRemainingMaturityInMonths": draw(st.integers(min_value=12, max_value=360)),
            })

        elsewhere: List[dict] = []
        if draw(st.booleans()):
            elsewhere.append({
                "Name": "Savings Account",
                "Balance": float(draw(_EURO(min_value=0, max_value=50_000))),
                "NumberOfHolders": draw(st.integers(min_value=1, max_value=2)),
            })
        if draw(st.booleans()):
            elsewhere.append({
                "Name": "Investment",
                "Balance": float(draw(_EURO(min_value=0, max_value=100_000))),
                "NumberOfHolders": 1,
            })
        if draw(st.booleans()):
            elsewhere.append({
                "Name": "Credit Card",
                "Balance": float(-draw(_EURO(min_value=100, max_value=15_000))),
                "NumberOfHolders": 1,
                "LiabilityType": "Perpetual",
                "LiabilityRatePerYear": draw(st.sampled_from([0.05, 0.09, 0.12])),
                "LiabilityRemainingMaturityInMonths": 99_999,
            })

        return {
            "gender": draw(st.sampled_from(["Male", "Female", "X"])),
            "age": age,
            "retirement_age": draw(st.integers(min_value=60, max_value=67)),
            "dependants": n_dependants,
            "dependant_events": dependant_events,
            "incomes": draw(_income_list()),
            "products_at_primary": at_primary,
            "products_elsewhere": elsewhere,
            "group_insurance_balance": float(draw(_EURO(min_value=0, max_value=50_000))),
        }

    # Deterministic, bounded run-time: derandomize + capped examples/months
    # keep the test well under the 30 s budget.
    # function_scoped_fixture is suppressed deliberately: the only function-
    # scoped fixture is the idempotent _no_network patch, which is safe (and
    # required for hermeticity) across Hypothesis examples.
    settings.register_profile(
        "icm_conservation",
        max_examples=60,
        deadline=None,
        derandomize=True,
        suppress_health_check=[HealthCheck.too_slow, HealthCheck.function_scoped_fixture],
    )

    @pytest.mark.slow
    @settings(settings.get_profile("icm_conservation"))
    @given(client=_client())
    def _conservation_property(client: dict, parameters: Any) -> None:
        """Property: the derived ledger identity holds for every month of any client."""
        _run_client(client, parameters)

    test_money_is_conserved_every_month = _conservation_property

else:  # pragma: no cover - exercised only where hypothesis is absent

    @pytest.mark.slow
    @pytest.mark.skip(reason="hypothesis is not installed")
    def _conservation_property_placeholder() -> None:
        """Placeholder so the property test is visibly skipped, never silently lost."""

    test_money_is_conserved_every_month = _conservation_property_placeholder


def test_conservation_holds_for_asset_only_client(parameters: Any) -> None:
    """
    Deterministic harness sanity check: a client whose income always covers
    cost-to-live, with no liabilities at all, must satisfy the identity for
    the full horizon.  Proves the harness/identity are not trivially broken
    before the property test is trusted.
    """
    client = {
        "gender": "Female",
        "age": 35,
        "retirement_age": 65,
        "dependants": 1,
        "dependant_events": [{"age": 48, "count": 0}],
        "incomes": [{
            "Type": "EmployeeSalary",
            "Profession": "EMPLOYEE PRIVATE SECTOR",
            "FractionOfTime": 1.0,
            "Amount": 4_200.0,
        }],
        "products_at_primary": [
            {"Name": "Primary Current Account", "Balance": 5_000.0,
             "NumberOfHolders": 1, "AssetRatePerYear": 0.005},
            {"Name": "Primary Savings Account", "Balance": 20_000.0, "NumberOfHolders": 1},
        ],
        "products_elsewhere": [
            {"Name": "Investment", "Balance": 30_000.0, "NumberOfHolders": 1},
        ],
        "group_insurance_balance": 12_000.0,
    }
    _run_client(client, parameters)


def test_overdraft_carryover_payment_is_conserved(parameters: Any) -> None:
    """
    Deterministic minimal reproduction of the conservation defect found by the
    property test (kept as a focused regression target).

    Scenario: the Primary Current Account starts in overdraft (-500.00 EUR);
    income comfortably covers cost-to-live.  Step 2b fires the PERPETUAL
    liability branch on the current account (it is initialised with
    if_liability_type="PERPETUAL"), booking the full overdraft (500.00) as a
    carryable cost.  Step 5a debits the 500.00 from income.  Step 5c then
    calls _remove_balance_of_perpetuals, which selects products via the
    NAME-based Utils.is_liability_perpetual ("CREDIT CARD" in name) — the
    current account never matches, so the 500.00 that was debited is credited
    to no balance: the money is destroyed.  Expected residual under the
    identity: -500.00 EUR in month 0 (>> 0.04 tolerance).
    """
    client = {
        "gender": "Male",
        "age": 40,
        "retirement_age": 65,
        "dependants": 0,
        "dependant_events": [],
        "incomes": [{
            "Type": "EmployeeSalary",
            "Profession": "EMPLOYEE PRIVATE SECTOR",
            "FractionOfTime": 1.0,
            "Amount": 6_000.0,
        }],
        "products_at_primary": [
            {"Name": "Primary Current Account", "Balance": -500.0,
             "NumberOfHolders": 1, "AssetRatePerYear": 0.005},
        ],
        "products_elsewhere": [],
        "group_insurance_balance": 0.0,
    }
    _run_client(client, parameters, max_months=3)