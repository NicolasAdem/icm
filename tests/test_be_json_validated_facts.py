"""B8 guard — pins every parameter value validated line-by-line against
docs/ICM_Parameter_Validation_2024-2025.md (re-verification of 2026-07-06,
logged in docs/PARAMETER_PROVENANCE.md).

Purpose: a silent edit to a doc-validated parameter must fail a NAMED test.
If a pin fires, either the edit was accidental (revert it) or it is a
deliberate recalibration — in which case update the validation doc and the
provenance log FIRST, then this file, in the same cause-named commit.

Complements (does not duplicate) tests/test_col_sigmoid_calibration_facts.py,
which pins the CoL floor/anchor *behaviour* through the simulator.
"""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BE = json.loads((ROOT / "config" / "countries" / "be.json").read_text(encoding="utf-8"))
PARAMS = json.loads((ROOT / "config" / "parameters.json").read_text(encoding="utf-8"))


class TestBeJsonValidatedFacts(unittest.TestCase):
    """Pins for be.json values validated against the doc (Params 4, 6, 7)."""

    def test_cost_to_live_floor_single_adult(self):
        # Validation doc Param 4: €1,450 (leefloon/CEBUD midpoint)
        self.assertEqual(BE["CostToLiveInMonthMinimum"], 1450.0)

    def test_cost_to_live_per_dependant(self):
        # Validation doc Param 4: €450 (AROP/leefloon differential)
        self.assertEqual(BE["CostToLiveInMonthMinimumPerDependantPerson"], 450.0)

    def test_cost_to_live_growth(self):
        # Empirically confirmed 2026-07-06: leefloon 1,314.20 (Feb-25)
        # -> 1,340.47 (Mar-26) ~= 2.0 %/yr realised indexation
        self.assertEqual(BE["CostToLiveInMonthMinimumGrowthPerYear"], 0.02)

    def test_discount_rate(self):
        # Validation doc Param 6: 10 % validated, keep
        self.assertEqual(BE["DiscountRatePerYear"], 0.10)
        self.assertEqual(PARAMS["DiscountRatePerYear"], 0.10)

    def test_mortgage_equity_fraction(self):
        # Validation doc Param 7: IRB ~1.66 % of notional.
        # WATCH: SyRB abolition Jul 2026 -> ~1.1 %; a post-Jul-2026 pilot
        # should override via make_pilot_params, not edit this value.
        self.assertEqual(BE["MortgageEquityFraction"], 0.017)

    def test_retirement_age(self):
        # Belgian statute: 66 from 1 Feb 2025 (67 from 1 Feb 2030 — update
        # deliberately when simulations anchor beyond 2030).
        self.assertEqual(BE["AgeOfRetirement"], 66)

    def test_sigmoid_income_anchor(self):
        # C13 recalibration (2026-07-06): anchor semantics corrected to the
        # NET income at which saving begins; 1840 FITTED on Statbel HBS 2024
        # (coincides with the BE net-minimum-wage band; gross GGMMI 2024:
        # 1,994.18 -> 2,029.88). Provenance: PARAMETER_PROVENANCE.md and
        # backend/data/hbs_2024/refit_report.json.
        self.assertEqual(BE["CostToLiveIncomeReference"], 1840.0)
        self.assertEqual(BE["CostToLiveSavingsFractionMax"], 0.67)
        self.assertEqual(BE["CostToLiveSavingsSlopePerEuro"], 0.000175)

    def test_current_account_liability_override(self):
        # BE override 7 % per parameters.json note; universal fallback 5 %.
        self.assertEqual(BE["CurrentAccountLiabilityRatePerYear"], 0.07)
        self.assertEqual(PARAMS["CurrentAccountLiabilityRatePerYear"], 0.05)


class TestBeLifeTableFacts(unittest.TestCase):
    """Consistency battery for the Statbel life table (verified 2026-07-06)."""

    AGES = BE["AgeList"]

    def test_ages_contiguous_0_to_105(self):
        self.assertEqual([e["AgeInYears"] for e in self.AGES], list(range(106)))

    def test_e0_matches_statbel_2024(self):
        e0 = self.AGES[0]
        self.assertAlmostEqual(e0["LifeExpectancyMale"], 80.1892, places=4)
        self.assertAlmostEqual(e0["LifeExpectancyFemale"], 84.3114, places=4)
        self.assertAlmostEqual(e0["LifeExpectancy"], 82.2857, places=4)

    def test_survivorship_structure(self):
        # Remaining LE decreases with age, but by less than one year per
        # year of age (conditional survival), and implied death age
        # (age + remaining LE) never decreases.
        for sex in ("LifeExpectancyMale", "LifeExpectancyFemale", "LifeExpectancy"):
            with self.subTest(sex=sex):
                prev = None
                prev_death = None
                for e in self.AGES:
                    v = e[sex]
                    age = e["AgeInYears"]
                    if prev is not None and age < 100:
                        self.assertLess(v, prev, f"non-decreasing at age {age}")
                        self.assertLessEqual(prev - v, 1.0001, f"drop >1yr at age {age}")
                    if prev_death is not None:
                        self.assertGreaterEqual(age + v, prev_death - 1e-9,
                                                f"implied death age decreases at {age}")
                    prev, prev_death = v, age + v

    def test_unisex_within_male_female_bounds(self):
        for e in self.AGES:
            lo = min(e["LifeExpectancyMale"], e["LifeExpectancyFemale"])
            hi = max(e["LifeExpectancyMale"], e["LifeExpectancyFemale"])
            self.assertTrue(lo - 1e-9 <= e["LifeExpectancy"] <= hi + 1e-9,
                            f"unisex outside M/F bounds at age {e['AgeInYears']}")


class TestParametersJsonValidatedFacts(unittest.TestCase):
    """Pins for parameters.json values the doc rules on (Params 1, 2, 3, 5).

    Product list order (both lists): 0 current, 1 savings, 2 investment,
    3 mortgage, 4 consumer credit, 5 term/other deposit, 6 MLI, 7 home ins.
    Pins assert by observed rate/fee signature rather than trusting order
    where feasible.
    """

    AT_PRIMARY = PARAMS["ProductAtPrimaryList"]

    def test_ftp_deposit_side(self):
        # Validation doc Param 1: FTP 2.75-3.00 % flat; shipped 2.75 %.
        for i in (0, 1, 2):
            self.assertEqual(self.AT_PRIMARY[i]["TransferRatePerYear"], 0.0275,
                             f"deposit-side FTP moved on product index {i}")

    def test_client_rates(self):
        # Validation doc Param 2.
        self.assertEqual(self.AT_PRIMARY[0]["RatePerYear"], 0.0)     # current: 0 %
        self.assertEqual(self.AT_PRIMARY[1]["RatePerYear"], 0.01)    # savings: 1 %
        self.assertEqual(self.AT_PRIMARY[2]["RatePerYear"], 0.0125)  # investment: 1.25 %

    def test_fees(self):
        # Validation doc Param 5: current 30, savings 0, investment 50 (custody).
        self.assertEqual(self.AT_PRIMARY[0]["FeePerYear"], 30.0)
        self.assertEqual(self.AT_PRIMARY[1]["FeePerYear"], 0.0)
        self.assertEqual(self.AT_PRIMARY[2]["FeePerYear"], 50.0)
        # Credit card €30 validated — the mortgage-adjacent product row
        # carrying FeePerYear 30 with TransferRatePerYear 0.01:
        self.assertEqual(self.AT_PRIMARY[3]["FeePerYear"], 30.0)

    def test_insurance_fees_sector_validated(self):
        # A1 CLOSED 2026-07-10: MLI 105 / Home 75 sector-validated (Test-Aankoop
        # / Assuralia / AFI ESCA envelopes — see _FeePerYear_source in
        # config/parameters.json for the full basis). Values unchanged from the
        # provisional estimates, so goldens were NOT regenerated. This pin now
        # guards the calibrated values; partner-provided per-policy revenue
        # supersedes them at backtest intake and WILL require a golden regen.
        fees = sorted(p["FeePerYear"] for p in self.AT_PRIMARY[6:8])
        self.assertEqual(fees, [75.0, 105.0])
        for i in (6, 7):
            self.assertTrue(
                self.AT_PRIMARY[i]["_FeePerYear_source"].startswith(
                    "SECTOR-VALIDATED"),
                "insurance fee provenance regressed to provisional")

    def test_fraction_current_is_fifteen_percent_everywhere(self):
        # Validation doc Param 3: 15 % (corrected from 20 %).
        for i, prof in enumerate(PARAMS["ProfileList"]):
            self.assertEqual(prof["FractionCurrent"], 0.15,
                             f"FractionCurrent moved on profile {i}")

    def test_savings_investment_age_gradient(self):
        # Validation doc Param 3: savings declines, investment rises with age.
        # Profiles are grouped in bands of 5 (wealth) x 8 (age); compare the
        # first and last band at matching wealth position.
        profiles = PARAMS["ProfileList"]
        n_bands = len(profiles) // 5
        for w in range(5):
            young = profiles[w]
            old = profiles[(n_bands - 1) * 5 + w]
            self.assertGreater(young["FractionSavings"], old["FractionSavings"])
            self.assertLess(young["FractionInvestment"], old["FractionInvestment"])


if __name__ == "__main__":
    unittest.main()
