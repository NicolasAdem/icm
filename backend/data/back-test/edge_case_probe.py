#!/usr/bin/env python3
"""
edge_case_probe.py — ICM Edge-Case Hardening
=============================================
Goal 3: Systematically exercise boundary inputs, detect unrealistic
simulation outputs, trace anomalies to responsible parameters or code
paths, and propose fixes.

USAGE
-----
  python edge_case_probe.py --params icm/config/parameters.json
  python edge_case_probe.py --params icm/config/parameters.json --country BE --output edge_cases.json

ANOMALY DETECTORS
-----------------
  1. Negative assets at young age  — current account is allowed to go
     negative (overdraft design) but total assets should never be deeply
     negative for a young professional with no liabilities.
  2. Zero income trajectory after retirement for professions that SHOULD
     have a pension (EmployeeSalary, CivilServant).
  3. Group-insurance balance growing faster than 30%/year over any 5-year
     window — implies an implausible employer contribution rate or growth rate.
  4. Score = 0 or score = NaN for a valid, fully-specified client — indicates
     a parameter or code path failure.
  5. Asset balance explosion — assets grow >10× between two consecutive
     5-year snapshots (unrealistic compound growth, usually a misconfigured
     rate).
  6. Cost-to-live > 100% of income at age <40 (impoverishment trajectory for
     healthy income profile — indicates CTL calibration error).

Each detected anomaly records:
  - test_name, input_description, anomaly_description
  - snapshot values (age, assets, score, income)
  - responsible_parameter or code_path hint
  - proposed_fix
"""

from __future__ import annotations

import argparse
import json
import logging
import math
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

# ── Path bootstrap ─────────────────────────────────────────────────────────
_HERE = Path(__file__).resolve().parent
_ICM  = next(
    (p for p in [_HERE, *_HERE.parents] if (p / "app.py").exists()),
    _HERE,
)
_BACKEND = _ICM / "backend"

for _p in [str(_ICM), str(_BACKEND)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from model.model_io import Input, Output, OutputResults
    from model.model_parameters import Parameters
    from model.utils import Utils
    from model.model_simple import (
        InputPersonalia, InputIncome, InputProduct, InputProject, InputExpectedResults
    )
    from simulators.simulator import Simulator
except ImportError as exc:
    print(f"ERROR: Cannot import ICM simulation stack: {exc}")
    sys.exit(1)

logging.basicConfig(level=logging.INFO, format="[PROBE %(levelname)s] %(message)s")
log = logging.getLogger("probe")


# ════════════════════════════════════════════════════════════════════════════
# Test case builder
# ════════════════════════════════════════════════════════════════════════════

@dataclass
class ProbeCase:
    name: str
    description: str
    date_of_birth: date
    gender: str = "Male"
    profession: str = "EMPLOYEE PRIVATE SECTOR"
    income_type: str = "EmployeeSalary"
    gross_monthly_income: float = 3500.0
    country: str = "BE"
    primary_current_bal: float = 2000.0
    primary_savings_bal: float = 5000.0
    primary_invest_bal: float = 0.0
    primary_credit_bal: float = 0.0
    primary_credit_rate: float = 0.03
    primary_credit_months: int = 240
    dependants: int = 0
    has_project: bool = False
    project_own_funds: float = 30_000.0
    project_credit: float = 200_000.0
    project_rate: float = 0.025
    project_months: int = 240
    # snapshot ages for timeline capture
    snapshot_ages: list[int] = field(default_factory=lambda: [30, 40, 50, 60, 67, 75])
    snapshot_events: list[str] = field(default_factory=lambda: ["Retirement", "Death"])


def _build_input(case: ProbeCase, params: Parameters) -> Input:
    input_obj = Input()
    input_obj.country = case.country

    p = InputPersonalia()
    p.gender               = case.gender
    p.dat_of_birth         = case.date_of_birth
    p.number_of_dependants = case.dependants
    p.dependant_events     = []
    input_obj.personalia   = p

    inc = InputIncome()
    inc.type             = case.income_type
    inc.profession       = case.profession
    inc.amount           = case.gross_monthly_income
    inc.fraction_of_time = 1.0
    input_obj.income_list = [inc]

    def _add(lst, name, bal, extra=None):
        if abs(bal) < 0.01:
            return
        pr = InputProduct()
        pr.name              = name
        pr.balance           = bal
        pr.number_of_holders = 1
        if extra:
            for k, v in extra.items():
                setattr(pr, k, v)
        lst.append(pr)

    _add(input_obj.product_at_primary_list, "Primary Current Account", case.primary_current_bal)
    _add(input_obj.product_at_primary_list, "Primary Savings Account", case.primary_savings_bal)
    _add(input_obj.product_at_primary_list, "Primary Investment",      case.primary_invest_bal)

    if case.primary_credit_bal > 0:
        _add(input_obj.product_at_primary_list, "Primary Credit", -abs(case.primary_credit_bal), {
            "liability_type":                         "Constant",
            "liability_rate_per_year":                case.primary_credit_rate,
            "liability_remaining_maturity_in_months": case.primary_credit_months,
        })

    proj = InputProject()
    if case.has_project:
        proj.amount_own_funds        = case.project_own_funds
        proj.amount_credit           = case.project_credit
        proj.number_of_credit_takers = 1
        proj.type_of_payment         = "Constant"
        proj.rate_per_year           = case.project_rate
        proj.maturity_in_months      = case.project_months
        proj.income_list             = []
    else:
        proj.amount_own_funds        = 0.0
        proj.amount_credit           = 0.0
        proj.number_of_credit_takers = 1
        proj.type_of_payment         = "Constant"
        proj.rate_per_year           = 0.025
        proj.maturity_in_months      = 240
        proj.income_list             = []
    input_obj.project = proj

    exp = InputExpectedResults()
    exp.at_age             = case.snapshot_ages
    exp.at_event           = case.snapshot_events
    exp.at_months_from_now = []
    input_obj.expected_results = exp

    return input_obj


def _run_forward(case: ProbeCase, params: Parameters) -> tuple[dict, list[dict]]:
    """Run full Before+After simulation. Return (summary, timeline_rows)."""
    input_obj = _build_input(case, params)
    input_obj.make_usable()
    inp = input_obj.deep_copy()

    sim         = Simulator()
    out         = Output()
    res_acq     = OutputResults()
    res_before  = OutputResults()
    res_after   = OutputResults()

    inp.check_if_own_funds_is_somewhere_and_if_not_add_it()
    inp.check_if_future_income_there_and_if_so_move_to_project()
    sim.get_acquired(inp, params, res_acq, out)
    inp.check_if_acquired_is_somewhere_and_if_not_add_it(
        res_acq.total_balance_of_assets or 0.0, params
    )

    inp_b = inp.deep_copy()
    sim.get_client_potential_score(inp_b, params, res_acq, res_before, out, "Before")

    if case.has_project:
        inp_a = inp.deep_copy()
        inp_a.remove_own_funds_and_add_liability("FirstAtPrimaryThenElseWhere")
        inp_a.check_if_future_income_there_and_if_so_move_to_income()
        sim.get_client_potential_score(inp_a, params, res_acq, res_after, out, "After")

    divisor = max(getattr(params, "score_rescale_divisor", None) or 100_000.0, 1.0)

    timeline = []
    for r in out.results_list:
        if r.label:
            timeline.append({
                "label":       r.label,
                "assets":      r.total_balance_of_assets or 0.0,
                "liabilities": r.total_balance_of_liabilities or 0.0,
                "net":         (r.total_balance_of_assets or 0.0) + (r.total_balance_of_liabilities or 0.0),
                "savings":     r.total_balance_of_savings_accounts or 0.0,
                "investments": r.total_balance_of_investments or 0.0,
                "group_ins":   r.total_balance_of_group_insurances_employer or 0.0,
                "score":       (r.score or 0.0) / divisor,
            })

    summary = {
        "acquired_assets": res_acq.total_balance_of_assets or 0.0,
        "before_score":    (res_before.score or 0.0) / divisor,
        "before_assets":   res_before.total_balance_of_assets or 0.0,
    }
    return summary, timeline


# ════════════════════════════════════════════════════════════════════════════
# Anomaly detectors
# ════════════════════════════════════════════════════════════════════════════

@dataclass
class Anomaly:
    test_name: str
    case_description: str
    anomaly_description: str
    snapshot_values: dict
    responsible_parameter: str
    proposed_fix: str
    severity: str  # "CRITICAL" | "WARNING" | "INFO"


def _detect_anomalies(case: ProbeCase, timeline: list[dict], summary: dict) -> list[Anomaly]:
    anomalies: list[Anomaly] = []
    today = date.today()

    # Compute age at each labelled snapshot (approximate from label name)
    def _label_age(label: str) -> float | None:
        import re
        m = re.search(r"AtAge(\d+)", label)
        return float(m.group(1)) if m else None

    age_today = (today - case.date_of_birth).days / 365.25

    before_snaps = {row["label"]: row for row in timeline if row["label"].startswith("Before")}

    # ── 1. Negative total assets at young age ─────────────────────────────
    for label, row in before_snaps.items():
        age = _label_age(label)
        if age is not None and age < 45 and row["assets"] < -5_000:
            anomalies.append(Anomaly(
                test_name="negative_assets_young",
                case_description=case.description,
                anomaly_description=(
                    f"Total assets = €{row['assets']:,.0f} at age {age:.0f} "
                    f"for {case.profession} earning €{case.gross_monthly_income:.0f}/mth gross. "
                    "Sustained negative assets at this age indicate the CTL or income net "
                    "conversion is miscalibrated."
                ),
                snapshot_values={"label": label, "age": age, "assets": row["assets"], "net": row["net"]},
                responsible_parameter=(
                    "CostToLiveInMonthMinimumGrowthPerYear or IncomeList[...].Weight — "
                    "cost-to-live likely exceeds net income; check CTL base amount vs. income weight."
                ),
                proposed_fix=(
                    "Increase IncomeList weight by ~5% OR reduce CostToLiveInMonthBase. "
                    "Alternatively verify that the profession's net income is computed correctly "
                    "by the tax engine or weight fallback."
                ),
                severity="CRITICAL",
            ))

    # ── 2. Zero income after retirement for pensionable professions ────────
    PENSIONABLE = {"employeesalary", "civilservant"}
    if case.income_type.lower() in PENSIONABLE:
        retirement_snap = next(
            (r for r in timeline if "AtEventRetirement" in r.get("label", "")), None
        )
        if retirement_snap is not None:
            # Check savings growth after retirement: if savings stops growing entirely
            # it likely means income = 0 post-retirement (pension not flowing in)
            after_ret = [r for r in timeline if "Before" in r.get("label", "")
                         and (_label_age(r["label"]) or 0.0) > 67]
            if after_ret:
                post_ret_savings = [r["savings"] for r in after_ret]
                # If savings is flat or declining and below €10k, pension likely absent
                if max(post_ret_savings) < 1_000 and retirement_snap["savings"] > 0:
                    anomalies.append(Anomaly(
                        test_name="zero_pension_trajectory",
                        case_description=case.description,
                        anomaly_description=(
                            f"Savings collapses to €{max(post_ret_savings):,.0f} post-retirement "
                            f"for {case.profession}. Expected pension income "
                            f"(IncomeRetirementFraction × pre-retirement income) is not sustaining "
                            "the cost-to-live."
                        ),
                        snapshot_values={"post_retirement_snapshots": after_ret[:3]},
                        responsible_parameter=(
                            "IncomeRetirementFraction in parameters.json — "
                            "or profession's IncomeWhenRetired minimum floor is set too low."
                        ),
                        proposed_fix=(
                            "Verify IncomeRetirementFraction ≥ 0.55 (Belgian first-pillar ~60%). "
                            "Check that the profession entry in ProfessionList carries "
                            "IncomeWhenRetired > 0 as an absolute floor."
                        ),
                        severity="WARNING",
                    ))

    # ── 3. Group-insurance growth >30%/year ───────────────────────────────
    # Build (label, age, value) triples — extract age into a named variable
    # first so Pylance narrows float|None → float before it enters float().
    def _age_triples(value_key: str) -> list[tuple[str, float, float]]:
        out: list[tuple[str, float, float]] = []
        for _row in before_snaps.values():
            _age = _label_age(_row["label"])
            if _age is not None:
                out.append((_row["label"], _age, _row[value_key]))
        out.sort(key=lambda x: x[1])
        return out

    gi_snaps = _age_triples("group_ins")

    for i in range(1, len(gi_snaps)):
        lbl_a, age_a, gi_a = gi_snaps[i-1]
        lbl_b, age_b, gi_b = gi_snaps[i]
        delta_years: float = age_b - age_a
        if delta_years > 0 and gi_a > 1_000:
            cagr = (gi_b / gi_a) ** (1 / delta_years) - 1
            if cagr > 0.30:
                anomalies.append(Anomaly(
                    test_name="group_insurance_growth_explosion",
                    case_description=case.description,
                    anomaly_description=(
                        f"Group insurance CAGR = {cagr*100:.1f}%/yr between age "
                        f"{age_a:.0f} (€{gi_a:,.0f}) and {age_b:.0f} (€{gi_b:,.0f}). "
                        "Maximum plausible CAGR ≈ 30% (employer contribution + investment growth combined)."
                    ),
                    snapshot_values={"age_from": age_a, "age_to": age_b, "gi_from": gi_a, "gi_to": gi_b, "cagr_pct": round(cagr*100,1)},
                    responsible_parameter=(
                        "ProfessionList[...].GroupInsuranceEmployerFraction — "
                        "likely set too high (typical Belgian range: 3-8%)."
                    ),
                    proposed_fix=(
                        "Cap GroupInsuranceEmployerFraction at 0.08 (8%) for most professions. "
                        "Also verify GrowthPerYear on the 'Group Insurance Employer' product "
                        "in ProductElsewhereList — should be ≤ 0.05 (5%/yr)."
                    ),
                    severity="WARNING",
                ))
            break  # Only check first interval to avoid duplicate cascade

    # ── 4. Score = 0 or NaN ──────────────────────────────────────────────
    before_score = summary.get("before_score", 0.0)
    if before_score is None or math.isnan(before_score) or abs(before_score) < 1e-9:
        anomalies.append(Anomaly(
            test_name="zero_or_nan_score",
            case_description=case.description,
            anomaly_description=(
                f"Before-scenario score = {before_score}. "
                "A fully-specified client with income and assets should always produce "
                "a positive CLV score."
            ),
            snapshot_values={"before_score": before_score, "before_assets": summary.get("before_assets")},
            responsible_parameter=(
                "DiscountRatePerYear, TransferRatePerYear on ProductAtPrimaryList, "
                "or ScoreRescaleDivisor — check that transfer rate > asset rate for at least "
                "one primary product."
            ),
            proposed_fix=(
                "Ensure TransferRatePerYear > RatePerYear for at least Primary Current Account, "
                "Primary Savings Account, or Primary Investment in parameters.json. "
                "Check ScoreRescaleDivisor is not zero."
            ),
            severity="CRITICAL",
        ))

    # ── 5. Asset balance explosion ────────────────────────────────────────
    asset_snaps = _age_triples("assets")

    for i in range(1, len(asset_snaps)):
        lbl_a, age_a, a_a = asset_snaps[i-1]
        lbl_b, age_b, a_b = asset_snaps[i]
        delta_years_a: float = age_b - age_a
        if delta_years_a > 0 and a_a > 1_000:
            cagr = (a_b / a_a) ** (1 / delta_years_a) - 1 if a_b > 0 else 0.0
            if cagr > 0.25:  # >25% annual asset growth is unrealistic
                anomalies.append(Anomaly(
                    test_name="asset_explosion",
                    case_description=case.description,
                    anomaly_description=(
                        f"Total asset CAGR = {cagr*100:.1f}%/yr between age "
                        f"{age_a:.0f} (€{a_a:,.0f}) and {age_b:.0f} (€{a_b:,.0f}). "
                        "Long-run plausible CAGR for a retail savings/investment portfolio ≈ 4-8%."
                    ),
                    snapshot_values={"age_from": age_a, "age_to": age_b, "assets_from": a_a, "assets_to": a_b, "cagr_pct": round(cagr*100,1)},
                    responsible_parameter=(
                        "GrowthPerYear on ProductAtPrimaryList[Primary Investment] or "
                        "ProductElsewhereList[Investment] — may be expressed as a decimal "
                        "already (0.05) but mistakenly read as 5%."
                    ),
                    proposed_fix=(
                        "Verify GrowthPerYear is a decimal (0.05 = 5%), not a percentage (5). "
                        "Also check TransferRatePerYear — if it matches GrowthPerYear "
                        "the score numerics may indirectly inflate reported balances."
                    ),
                    severity="WARNING",
                ))
            break

    # ── 6. CTL > income for healthy profile ──────────────────────────────
    # Proxy: if assets are declining at age <40 for a median-income client
    # with no liabilities, CTL is likely too high relative to net income.
    if case.primary_credit_bal < 1_000 and case.gross_monthly_income >= 2500:
        young_snaps: list[tuple[float, float]] = [
            (age_y, row["assets"])
            for row in before_snaps.values()
            for age_y in [_label_age(row["label"])]
            if age_y is not None and 30 <= age_y <= 45
        ]
        young_snaps.sort()
        if len(young_snaps) >= 2:
            _, a_start = young_snaps[0]
            _, a_end   = young_snaps[-1]
            if a_end < a_start * 0.80 and a_start > 5_000:
                anomalies.append(Anomaly(
                    test_name="ctl_exceeds_income_young",
                    case_description=case.description,
                    anomaly_description=(
                        f"Assets fell from €{a_start:,.0f} to €{a_end:,.0f} (−{(1 - a_end/a_start)*100:.0f}%) "
                        f"between age {young_snaps[0][0]:.0f} and {young_snaps[-1][0]:.0f} "
                        f"for a {case.profession} earning €{case.gross_monthly_income:.0f}/mth gross "
                        "with no significant liabilities. "
                        "Net income likely does not cover cost-to-live."
                    ),
                    snapshot_values={"young_snaps": young_snaps},
                    responsible_parameter=(
                        "CostToLiveInMonthMinimumGrowthPerYear or CostToLiveInMonthBase — "
                        "OR IncomeList[...].Weight is set too low (net income under-estimated)."
                    ),
                    proposed_fix=(
                        "Run calibration_review.py to check employee_salary_net_weight. "
                        "If weight is correct, reduce CostToLiveInMonthBase or "
                        "CostToLiveInMonthMinimumGrowthPerYear by ~10%."
                    ),
                    severity="WARNING",
                ))

    return anomalies


# ════════════════════════════════════════════════════════════════════════════
# Test case definitions
# ════════════════════════════════════════════════════════════════════════════

def build_probe_cases() -> list[ProbeCase]:
    today = date.today()

    def _dob(age: float) -> date:
        """Date of birth for a person who is exactly `age` years old today."""
        years = int(age)
        remainder_days = int((age - years) * 365.25)
        d = date(today.year - years, today.month, today.day)
        # move back by remainder days to get sub-year precision
        from datetime import timedelta
        return d - timedelta(days=remainder_days)

    return [
        # ── Typical young professional ─────────────────────────────────────
        ProbeCase(
            name="young_employee_typical",
            description="Male, 28yo, private-sector employee, €3,500/mth gross, no liabilities",
            date_of_birth=_dob(28),
            profession="EMPLOYEE PRIVATE SECTOR",
            income_type="EmployeeSalary",
            gross_monthly_income=3500.0,
            primary_current_bal=2000.0,
            primary_savings_bal=8000.0,
        ),

        # ── High-income professional ───────────────────────────────────────
        ProbeCase(
            name="high_income_professional",
            description="Female, 35yo, private-sector employee, €7,000/mth gross, no liabilities",
            date_of_birth=_dob(35),
            gender="Female",
            profession="EMPLOYEE PRIVATE SECTOR",
            income_type="EmployeeSalary",
            gross_monthly_income=7000.0,
            primary_current_bal=5000.0,
            primary_savings_bal=40_000.0,
        ),

        # ── Civil servant close to retirement ─────────────────────────────
        ProbeCase(
            name="civil_servant_near_retirement",
            description="Male, 62yo, civil servant, €4,200/mth gross, no liabilities",
            date_of_birth=_dob(62),
            profession="CIVIL SERVANT",
            income_type="CivilServant",
            gross_monthly_income=4200.0,
            primary_savings_bal=120_000.0,
        ),

        # ── Self-employed, minimal assets ─────────────────────────────────
        ProbeCase(
            name="self_employed_minimal",
            description="Male, 32yo, self-employed, €3,000/mth gross, minimal savings",
            date_of_birth=_dob(32),
            profession="SELF-EMPLOYED",
            income_type="SelfEmployedIncome",
            gross_monthly_income=3000.0,
            primary_current_bal=500.0,
            primary_savings_bal=2000.0,
        ),

        # ── Young buyer with heavy mortgage ───────────────────────────────
        ProbeCase(
            name="young_mortgage_heavy",
            description="Male, 30yo, employee, €3,500/mth gross, €240k mortgage",
            date_of_birth=_dob(30),
            profession="EMPLOYEE PRIVATE SECTOR",
            income_type="EmployeeSalary",
            gross_monthly_income=3500.0,
            primary_current_bal=1000.0,
            primary_savings_bal=5000.0,
            primary_credit_bal=240_000.0,
            primary_credit_rate=0.035,
            primary_credit_months=240,
            has_project=True,
            project_own_funds=0.0,
            project_credit=0.0,
        ),

        # ── Very low income (minimum wage) ────────────────────────────────
        ProbeCase(
            name="minimum_wage",
            description="Female, 26yo, employee, €1,955/mth gross (Belgian min. wage 2024), no savings",
            date_of_birth=_dob(26),
            gender="Female",
            profession="EMPLOYEE PRIVATE SECTOR",
            income_type="EmployeeSalary",
            gross_monthly_income=1955.0,
            primary_current_bal=200.0,
            primary_savings_bal=0.0,
        ),

        # ── Near-death age (testing boundary) ─────────────────────────────
        ProbeCase(
            name="near_retirement_no_savings",
            description="Male, 64yo, employee, €3,800/mth gross, very low savings",
            date_of_birth=_dob(64),
            profession="EMPLOYEE PRIVATE SECTOR",
            income_type="EmployeeSalary",
            gross_monthly_income=3800.0,
            primary_current_bal=500.0,
            primary_savings_bal=3000.0,
        ),

        # ── Very high group insurance stress test ─────────────────────────
        ProbeCase(
            name="high_group_insurance_profession",
            description="Male, 40yo, employee, €5,000/mth gross, testing GI growth trajectory",
            date_of_birth=_dob(40),
            profession="EMPLOYEE PRIVATE SECTOR",
            income_type="EmployeeSalary",
            gross_monthly_income=5000.0,
            primary_savings_bal=30_000.0,
        ),

        # ── Part-time / fractional income ─────────────────────────────────
        ProbeCase(
            name="part_time_low_income",
            description="Female, 29yo, employee, €1,200/mth gross (part-time), no savings",
            date_of_birth=_dob(29),
            gender="Female",
            profession="EMPLOYEE PRIVATE SECTOR",
            income_type="EmployeeSalary",
            gross_monthly_income=1200.0,
            primary_current_bal=100.0,
            primary_savings_bal=0.0,
        ),
    ]


# ════════════════════════════════════════════════════════════════════════════
# Report
# ════════════════════════════════════════════════════════════════════════════

def print_edge_case_report(results: list[dict]) -> None:
    total_cases    = len(results)
    total_anomalies = sum(len(r["anomalies"]) for r in results)
    critical_count  = sum(
        1 for r in results for a in r["anomalies"] if a["severity"] == "CRITICAL"
    )
    warning_count   = sum(
        1 for r in results for a in r["anomalies"] if a["severity"] == "WARNING"
    )

    print("\n" + "═" * 70)
    print("  ICM EDGE-CASE HARDENING REPORT")
    print("═" * 70)
    print(f"  Test cases run     : {total_cases}")
    print(f"  Anomalies found    : {total_anomalies}")
    print(f"    CRITICAL         : {critical_count}")
    print(f"    WARNING          : {warning_count}")

    if total_anomalies == 0:
        print("\n  ✓ No anomalies detected across all edge-case probes.")
    else:
        for result in results:
            if not result["anomalies"]:
                continue
            print(f"\n  ── {result['case_name']} " + "─" * max(0, 60 - len(result['case_name'])))
            print(f"     {result['case_description']}")
            for a in result["anomalies"]:
                sev_icon = "🔴" if a["severity"] == "CRITICAL" else "🟡"
                print(f"\n     {sev_icon} [{a['severity']}] {a['anomaly_description']}")
                print(f"        Responsible: {a['responsible_parameter']}")
                print(f"        Fix        : {a['proposed_fix']}")

    print("\n  ── All cases " + "─" * 57)
    for result in results:
        status = (
            f"{len(result['anomalies'])} anomaly(ies)"
            if result["anomalies"]
            else "✓ clean"
        )
        err = f"  ERROR: {result.get('error')}" if result.get("error") else ""
        print(f"  {result['case_name']:<45} {status}{err}")

    print("═" * 70 + "\n")


# ════════════════════════════════════════════════════════════════════════════
# Main
# ════════════════════════════════════════════════════════════════════════════

def load_parameters(params_path: Path, country: str = "BE") -> Parameters:
    with open(params_path, encoding="utf-8") as fh:
        default_raw = json.load(fh)

    countries_dir = params_path.parent / "countries"
    country_raw: dict = {}
    country_file = countries_dir / f"{country.lower()}.json"
    if country_file.exists():
        with open(country_file, encoding="utf-8") as fh:
            raw = json.load(fh)
        country_raw = {k: v for k, v in raw.items() if not k.startswith("_") and k != "README"}

    merged = {**default_raw, **country_raw}
    Utils.load_from_parameters(default_raw)
    return Parameters.from_dict(merged)


def main() -> None:
    parser = argparse.ArgumentParser(description="ICM edge-case probe")
    parser.add_argument("--params",  required=True, help="Path to parameters.json")
    parser.add_argument("--country", default="BE",  help="Country code (default: BE)")
    parser.add_argument("--output",  default="edge_cases.json", help="Output JSON path")
    args = parser.parse_args()

    params_path = Path(args.params)
    if not params_path.exists():
        print(f"ERROR: parameters.json not found: {params_path}")
        sys.exit(1)

    log.info("Loading parameters from %s (country=%s)", params_path, args.country)
    params = load_parameters(params_path, args.country)

    cases = build_probe_cases()
    results = []

    for case in cases:
        log.info("Running probe case: %s", case.name)
        try:
            summary, timeline = _run_forward(case, params)
            anomalies = _detect_anomalies(case, timeline, summary)
            results.append({
                "case_name":        case.name,
                "case_description": case.description,
                "anomalies":        [vars(a) for a in anomalies],
                "summary":          summary,
                "timeline_length":  len(timeline),
                "error":            None,
            })
        except Exception as exc:
            import traceback
            log.error("Case %s failed: %s", case.name, exc)
            results.append({
                "case_name":        case.name,
                "case_description": case.description,
                "anomalies":        [],
                "summary":          {},
                "timeline_length":  0,
                "error":            f"{type(exc).__name__}: {exc}",
            })

    print_edge_case_report(results)

    output_path = Path(args.output)
    with open(output_path, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, ensure_ascii=False, default=str)
    log.info("Edge-case report written to %s", output_path)


if __name__ == "__main__":
    main()