"""
model_parameters.py
Converted from:
  Parameters.java, ParametersAge.java, ParametersIncome.java,
  ParametersProduct.java, ParametersProfession.java, ParametersProfile.java
"""

from __future__ import annotations
from typing import List, Optional


# ======================================================================
# Parameters sub-models
# ======================================================================

class ParametersProfession:
    """One entry in Parameters.profession_list (JSON key "ProfessionList")."""

    def __init__(self):
        self.name: Optional[str] = None
        self.code: Optional[str] = None
        self.age_of_start: Optional[int] = None
        self.income_growth_per_year: Optional[float] = None
        self.income_at_start: Optional[float] = None
        self.income_at_retirement: Optional[float] = None
        self.income_when_retired: Optional[float] = None
        self.group_insurance_employer_fraction: Optional[float] = None

    @classmethod
    def from_dict(cls, d: dict) -> "ParametersProfession":
        obj = cls()
        obj.name = d.get("Name")
        obj.code = d.get("Code")
        # Fix M11: always cast to int — JSON may deliver 25.0 (float) which
        # crashes range() calls downstream with TypeError.
        raw_aos = d.get("AgeOfStart")
        obj.age_of_start = int(raw_aos) if raw_aos is not None else None
        obj.income_growth_per_year = d.get("IncomeGrowthPerYear")
        obj.income_at_start = d.get("IncomeAtStart")
        obj.income_at_retirement = d.get("IncomeAtRetirement")
        obj.income_when_retired = d.get("IncomeWhenRetired")
        obj.group_insurance_employer_fraction = d.get("GroupInsuranceEmployerFraction")
        return obj

    def to_dict(self) -> dict:
        return {
            "Name": self.name,
            "Code": self.code,
            "AgeOfStart": self.age_of_start,
            "IncomeGrowthPerYear": self.income_growth_per_year,
            "IncomeAtStart": self.income_at_start,
            "IncomeAtRetirement": self.income_at_retirement,
            "IncomeWhenRetired": self.income_when_retired,
            "GroupInsuranceEmployerFraction": self.group_insurance_employer_fraction,
        }


class ParametersIncome:
    """One entry in Parameters.income_list (JSON key "IncomeList")."""

    def __init__(self):
        self.name: Optional[str] = None
        self.weight: Optional[float] = None
        self.type_of_euro: Optional[int] = None

    @classmethod
    def from_dict(cls, d: dict) -> "ParametersIncome":
        obj = cls()
        obj.name = d.get("Name")
        obj.weight = d.get("Weight")
        obj.type_of_euro = d.get("TypeOfEuro")
        return obj

    def to_dict(self) -> dict:
        return {"Name": self.name, "Weight": self.weight, "TypeOfEuro": self.type_of_euro}


class ParametersProduct:
    """One entry in Parameters.product_at_primary_list or product_elsewhere_list."""

    def __init__(self):
        self.name: Optional[str] = None
        self.type: Optional[str] = None
        self.sub_type: Optional[str] = None
        self.group: Optional[str] = None
        self.weight: Optional[float] = None
        self.growth_per_year: Optional[float] = None
        self.maximum_growth_time: Optional[int] = None
        self.maximum_growth_event: Optional[str] = None
        self.rate_per_year: Optional[float] = None
        self.transfer_rate_per_year: Optional[float] = None
        self.fee_per_year: Optional[float] = None

    @classmethod
    def from_dict(cls, d: dict) -> "ParametersProduct":
        obj = cls()
        obj.name = d.get("Name")
        obj.type = d.get("Type")
        obj.sub_type = d.get("SubType")
        obj.group = d.get("Group")
        obj.weight = d.get("Weight")
        obj.growth_per_year = d.get("GrowthPerYear")
        obj.maximum_growth_time = d.get("MaximumGrowthTime")
        obj.maximum_growth_event = d.get("MaximumGrowthEvent")
        obj.rate_per_year = d.get("RatePerYear")
        obj.transfer_rate_per_year = d.get("TransferRatePerYear")
        obj.fee_per_year = d.get("FeePerYear")
        return obj

    def to_dict(self) -> dict:
        return {
            "Name": self.name,
            "Type": self.type,
            "SubType": self.sub_type,
            "Group": self.group,
            "Weight": self.weight,
            "GrowthPerYear": self.growth_per_year,
            "MaximumGrowthTime": self.maximum_growth_time,
            "MaximumGrowthEvent": self.maximum_growth_event,
            "RatePerYear": self.rate_per_year,
            "TransferRatePerYear": self.transfer_rate_per_year,
            "FeePerYear": self.fee_per_year,
        }


class ParametersAge:
    """One entry in Parameters.age_list (JSON key "AgeList")."""

    def __init__(self):
        self.age_in_years: Optional[int] = None
        self.life_expectancy_male: Optional[float] = None
        self.life_expectancy_female: Optional[float] = None
        self.life_expectancy: Optional[float] = None

    @classmethod
    def from_dict(cls, d: dict) -> "ParametersAge":
        obj = cls()
        obj.age_in_years = d.get("AgeInYears")
        obj.life_expectancy_male = d.get("LifeExpectancyMale")
        obj.life_expectancy_female = d.get("LifeExpectancyFemale")
        obj.life_expectancy = d.get("LifeExpectancy")
        return obj

    def to_dict(self) -> dict:
        return {
            "AgeInYears": self.age_in_years,
            "LifeExpectancyMale": self.life_expectancy_male,
            "LifeExpectancyFemale": self.life_expectancy_female,
            "LifeExpectancy": self.life_expectancy,
        }


class ParametersProfile:
    """
    One entry in Parameters.profile_list (JSON key "ProfileList").
    Determines how available monthly income is split across account types,
    keyed on (age_in_years, total_income).
    """

    def __init__(self):
        self.age_in_years: Optional[int] = None
        self.total_income: Optional[float] = None
        self.fraction_available: Optional[float] = None
        self.fraction_current: Optional[float] = None
        self.fraction_savings: Optional[float] = None
        self.fraction_investment: Optional[float] = None

    @classmethod
    def from_dict(cls, d: dict) -> "ParametersProfile":
        obj = cls()
        obj.age_in_years = d.get("AgeInYears")
        obj.total_income = d.get("TotalIncome")
        obj.fraction_available = d.get("FractionAvailable")
        obj.fraction_current = d.get("FractionCurrent")
        obj.fraction_savings = d.get("FractionSavings")
        obj.fraction_investment = d.get("FractionInvestment")
        return obj

    def to_dict(self) -> dict:
        return {
            "AgeInYears": self.age_in_years,
            "TotalIncome": self.total_income,
            "FractionAvailable": self.fraction_available,
            "FractionCurrent": self.fraction_current,
            "FractionSavings": self.fraction_savings,
            "FractionInvestment": self.fraction_investment,
        }


# ======================================================================
# Main Parameters class
# ======================================================================

class Parameters:
    """
    Root parameters object loaded from parameters.json.
    Contains all configuration lists and scalar knobs for the simulation.
    """

    def __init__(self):
        self.profession_list: List[ParametersProfession] = []
        self.income_list: List[ParametersIncome] = []
        self.product_at_primary_list: List[ParametersProduct] = []
        self.product_elsewhere_list: List[ParametersProduct] = []
        self.age_list: List[ParametersAge] = []
        self.profile_list: List[ParametersProfile] = []
        # Scalar parameters
        self.age_of_start: Optional[int] = None
        self.age_of_retirement: Optional[int] = None
        self.discount_rate_per_year: Optional[float] = None
        self.income_other_growth_per_year: Optional[float] = None
        self.income_retirement_fraction: Optional[float] = None
        self.income_retirement_minimum: Optional[float] = None
        self.income_retirement_growth_per_year: Optional[float] = None
        self.cost_to_live_in_month_minimum: Optional[float] = None
        self.cost_to_live_in_month_minimum_per_dependant_person: Optional[float] = None
        self.cost_to_live_in_month_minimum_growth_per_year: Optional[float] = None
        self.uncertainty_factor: Optional[float] = None
        self.current_account_liability_rate_per_year: Optional[float] = None
        self.acquired_factor: Optional[float] = None
        self.observed_values: Optional[list] = None
        self.score_rescale_divisor: Optional[float] = None
        self.version: Optional[str] = None
        self.effective_from: Optional[str] = None
        # Research-validated equity fraction for ROE calculation.
        # Default: 1.7% (Belgian IRB bank — ESRB/NBB 2024 macroprudential data).
        # SA banks should use 0.037. Configurable via MortgageEquityFraction in parameters.json.
        # Falls back to 0.017 in simulator.py if absent from parameters.
        self.mortgage_equity_fraction: Optional[float] = None
        # N1 fix: rental property multiplier — monthly_rent × multiplier = property value.
        # Derived from gross rental yield: multiplier = 1200 / yield_pct.
        # Default: 350 (Belgian ~3.4%). Configurable per country/institution.
        # Must be a proper field so to_dict()/from_dict() preserve it across the
        # scenario-analysis JSON round-trip (_apply_scenario_overrides in app.py).
        self.rental_property_multiplier: Optional[float] = None
        # Item-11 fix (2026-07-02): counterfactual housing treatment.
        # The sigmoid cost-to-live is fitted on TOTAL Belgian household
        # expenditure (housing included) and is charged identically in the
        # Before and After worlds, while After additionally pays the mortgage
        # annuity — i.e. an owner-occupier buyer keeps paying the implicit
        # rent embedded in CoL forever. When enabled, the After scenario
        # reduces monthly CoL by an imputed rent (see
        # _initialize_counterfactual_rent_offset in
        # simulator_finances_of_person.py). The attribute default is None
        # (= disabled) but the SHIPPED config sets it TRUE since item 14
        # (2026-07-06, config/parameters.json); goldens were regenerated
        # once for the combined C13 + item-14 commit. Disabling is the
        # deliberate act (make_pilot_params --set ...Enabled=false).
        self.owner_occupied_imputed_rent_enabled: Optional[bool] = None
        # Rent imputation multiplier: imputed monthly rent =
        # (own funds + credit) / multiplier. None → falls back to
        # RentalPropertyMultiplier (350, Belgian ~3.4% gross yield).
        self.owner_occupied_imputed_rent_multiplier: Optional[float] = None
        # Country-calibrated monthly income anchor for the cost-to-live sigmoid
        # in simulator_cost_to_live.py. Default €2,000 (BE minimum-wage
        # reference) is applied by the simulator when this is None. Must be a
        # proper field so country overrides survive the JSON round-trip used
        # for scenario deep-copying (_apply_scenario_overrides in app.py);
        # otherwise non-BE countries silently revert to the Belgian anchor on
        # every scenario call.
        self.cost_to_live_income_reference: Optional[float] = None
        # C13 recalibration (2026-07-06): parameters of the refitted
        # savings-fraction curve f(y) = f_max*(1-exp(-k*(y - y0))), fitted
        # against Statbel HBS 2024 cash consumption by income quartile.
        # y0 is CostToLiveIncomeReference (semantics corrected: NET income
        # at which household saving begins). BE-calibrated; other countries
        # inherit the defaults as uncalibrated placeholders.
        self.cost_to_live_savings_fraction_max: Optional[float] = None
        self.cost_to_live_savings_slope_per_euro: Optional[float] = None
        # Mortgage operational-expense fraction used in the ROE calculation
        # (backend/simulators/simulator.py). Default 0.001 is applied by the
        # simulator when this is None. Must be a proper field so country- or
        # institution-level overrides survive the JSON round-trip used for
        # scenario deep-copying (_apply_scenario_overrides in app.py).
        self.mortgage_operational_expense_fraction: Optional[float] = None
        # Belgian cross-sell attach-rate priors derived from the Hypotheekwinkel
        # broker dataset (3,930 closed Belgian mortgage deals, vintage 2024-2026).
        # Stored as a raw dict because the block is a structured collection of
        # attach rates per product and per borrower-type segment, not a single
        # scalar.  Read by simulator_finances_of_person._get_cross_sell_attach_rate
        # to scale the Primary Current Account's revenue-side fields.  Must be a
        # proper field so country overrides survive the JSON round-trip used for
        # scenario deep-copying (_apply_scenario_overrides in app.py); otherwise
        # the calibration silently reverts to uncalibrated on every scenario call.
        # See config/countries/be.json → CrossSellPriorsBE for the full schema
        # and provenance.
        self.cross_sell_priors_be: Optional[dict] = None
        # Cost-to-live model selector: "sigmoid" (legacy, default) or "aspects"
        # (structural v2 in simulator_cost_to_live.py). Must be a proper field
        # so country/institution overrides survive the JSON round-trip used for
        # scenario deep-copying (_apply_scenario_overrides in app.py).
        self.cost_to_live_model: Optional[str] = None
        # Parameter block for the aspect-based cost-of-life model. Stored as a
        # raw dict because it is a structured collection (aspects, complexity,
        # luxury, thresholds, economicEnvironment.inflation) — schema identical
        # to the standalone prototype's cost_of_life.json so calibration files
        # drop in unchanged. Read by SimulatorCostToLive._initialize_aspects.
        # Must be a proper field for the same round-trip reason as above.
        self.cost_of_life_aspects: Optional[dict] = None

    @classmethod
    def from_dict(cls, d: dict) -> "Parameters":
        obj = cls()
        obj.profession_list = [ParametersProfession.from_dict(p) for p in d.get("ProfessionList") or []]
        obj.income_list = [ParametersIncome.from_dict(i) for i in d.get("IncomeList") or []]
        obj.product_at_primary_list = [ParametersProduct.from_dict(p) for p in d.get("ProductAtPrimaryList") or []]
        obj.product_elsewhere_list = [ParametersProduct.from_dict(p) for p in d.get("ProductElsewhereList") or []]
        obj.age_list = [ParametersAge.from_dict(a) for a in d.get("AgeList") or []]
        obj.profile_list = [ParametersProfile.from_dict(p) for p in d.get("ProfileList") or []]
        obj.age_of_start = d.get("AgeOfStart")
        obj.age_of_retirement = d.get("AgeOfRetirement")
        obj.discount_rate_per_year = d.get("DiscountRatePerYear")
        obj.income_other_growth_per_year = d.get("IncomeOtherGrowthPerYear")
        obj.income_retirement_fraction = d.get("IncomeRetirementFraction")
        obj.income_retirement_minimum = d.get("IncomeRetirementMinimum")
        obj.income_retirement_growth_per_year = d.get("IncomeRetirementGrowthPerYear")
        obj.cost_to_live_in_month_minimum = d.get("CostToLiveInMonthMinimum")
        obj.cost_to_live_in_month_minimum_per_dependant_person = d.get("CostToLiveInMonthMinimumPerDependantPerson")
        obj.cost_to_live_in_month_minimum_growth_per_year = d.get("CostToLiveInMonthMinimumGrowthPerYear")
        obj.uncertainty_factor = d.get("UncertaintyFactor")
        obj.current_account_liability_rate_per_year = d.get("CurrentAccountLiabilityRatePerYear")
        obj.acquired_factor = d.get("AcquiredFactor")
        obj.observed_values = d.get("ObservedValuesList")
        obj.score_rescale_divisor = d.get("ScoreRescaleDivisor")
        obj.version = d.get("version")
        obj.effective_from = d.get("effective_from")
        obj.mortgage_equity_fraction = d.get("MortgageEquityFraction")
        obj.rental_property_multiplier = d.get("RentalPropertyMultiplier")
        obj.owner_occupied_imputed_rent_enabled = d.get("OwnerOccupiedImputedRentEnabled")
        obj.owner_occupied_imputed_rent_multiplier = d.get("OwnerOccupiedImputedRentMultiplier")
        obj.cost_to_live_income_reference = d.get("CostToLiveIncomeReference")
        obj.cost_to_live_savings_fraction_max = d.get("CostToLiveSavingsFractionMax")
        obj.cost_to_live_savings_slope_per_euro = d.get("CostToLiveSavingsSlopePerEuro")
        obj.mortgage_operational_expense_fraction = d.get("MortgageOperationalExpenseFraction")
        obj.cross_sell_priors_be = d.get("CrossSellPriorsBE")
        obj.cost_to_live_model = d.get("CostToLiveModel")
        obj.cost_of_life_aspects = d.get("CostOfLifeAspects")
        return obj

    def to_dict(self) -> dict:
        return {
            "ProfessionList": [p.to_dict() for p in self.profession_list],
            "IncomeList": [i.to_dict() for i in self.income_list],
            "ProductAtPrimaryList": [p.to_dict() for p in self.product_at_primary_list],
            "ProductElsewhereList": [p.to_dict() for p in self.product_elsewhere_list],
            "AgeList": [a.to_dict() for a in self.age_list],
            "ProfileList": [p.to_dict() for p in self.profile_list],
            "AgeOfStart": self.age_of_start,
            "AgeOfRetirement": self.age_of_retirement,
            "DiscountRatePerYear": self.discount_rate_per_year,
            "IncomeOtherGrowthPerYear": self.income_other_growth_per_year,
            "IncomeRetirementFraction": self.income_retirement_fraction,
            "IncomeRetirementMinimum": self.income_retirement_minimum,
            "IncomeRetirementGrowthPerYear": self.income_retirement_growth_per_year,
            "CostToLiveInMonthMinimum": self.cost_to_live_in_month_minimum,
            "CostToLiveInMonthMinimumPerDependantPerson": self.cost_to_live_in_month_minimum_per_dependant_person,
            "CostToLiveInMonthMinimumGrowthPerYear": self.cost_to_live_in_month_minimum_growth_per_year,
            "UncertaintyFactor": self.uncertainty_factor,
            "CurrentAccountLiabilityRatePerYear": self.current_account_liability_rate_per_year,
            "AcquiredFactor": self.acquired_factor,
            "ObservedValuesList": self.observed_values,
            "ScoreRescaleDivisor": self.score_rescale_divisor,
            "version": self.version,
            "effective_from": self.effective_from,
            "MortgageEquityFraction": self.mortgage_equity_fraction,
            "RentalPropertyMultiplier": self.rental_property_multiplier,
            "OwnerOccupiedImputedRentEnabled": self.owner_occupied_imputed_rent_enabled,
            "OwnerOccupiedImputedRentMultiplier": self.owner_occupied_imputed_rent_multiplier,
            "CostToLiveIncomeReference": self.cost_to_live_income_reference,
            "CostToLiveSavingsFractionMax": self.cost_to_live_savings_fraction_max,
            "CostToLiveSavingsSlopePerEuro": self.cost_to_live_savings_slope_per_euro,
            "MortgageOperationalExpenseFraction": self.mortgage_operational_expense_fraction,
            "CrossSellPriorsBE": self.cross_sell_priors_be,
            "CostToLiveModel": self.cost_to_live_model,
            "CostOfLifeAspects": self.cost_of_life_aspects,
        }

    # ------------------------------------------------------------------ #
    # Search helpers (mirror Parameters.java)
    # ------------------------------------------------------------------ #

    def search_profession_using_name(self, name: str) -> Optional[ParametersProfession]:
        name_upper = (name or "").upper()
        for p in self.profession_list:
            if (p.name or "").upper() == name_upper:
                return p
        return None

    def search_profession_using_code(self, code: str) -> Optional[ParametersProfession]:
        code_upper = (code or "").upper()
        for p in self.profession_list:
            if (p.code or "").upper() == code_upper:
                return p
        return None

    def search_income_using_name(self, name: str) -> Optional[ParametersIncome]:
        name_upper = (name or "").upper()
        for i in self.income_list:
            if (i.name or "").upper() == name_upper:
                return i
        return None

    def search_product_at_primary_using_name(self, name: str) -> Optional[ParametersProduct]:
        name_upper = (name or "").upper()
        for p in self.product_at_primary_list:
            if (p.name or "").upper() == name_upper:
                return p
        return None

    def search_product_elsewhere_using_name(self, name: str) -> Optional[ParametersProduct]:
        name_upper = (name or "").upper()
        for p in self.product_elsewhere_list:
            if (p.name or "").upper() == name_upper:
                return p
        return None

    def search_age_using_age_in_years(self, age_in_years: int) -> Optional[ParametersAge]:
        # Exact match first (covers be.json which has every year 0-105)
        for a in self.age_list:
            if a.age_in_years == age_in_years:
                return a
        # Nearest lower entry (covers sparse tables like nl.json with 5-year intervals)
        # Without this, a Dutch client aged 32 would return None and crash the simulation.
        best = None
        for a in self.age_list:
            if a.age_in_years is not None and a.age_in_years <= age_in_years:
                if best is None or (best.age_in_years is not None and a.age_in_years > best.age_in_years):
                    best = a
        return best

    def search_profile(self, age_in_years: int, total_income: float) -> Optional[ParametersProfile]:
        """
        Return the smallest bracket that contains the person's age and income —
        i.e. the profile whose (age_in_years, total_income) values are the
        lowest values that are still >= the person's actual values.

        Fix S10
        -------
        The original implementation returned the *first* matching entry in list
        order, which silently produced a wrong result whenever profile_list was
        not sorted ascending by (age_in_years, total_income).  The new
        implementation explicitly finds the minimum-bracket entry using a
        two-key sort, making correctness independent of JSON ordering.
        """
        candidates = [
            p for p in self.profile_list
            if p.age_in_years is not None
            and p.total_income is not None
            and p.age_in_years >= age_in_years
            and p.total_income >= total_income
        ]
        if not candidates:
            return None
        # Minimum bracket: smallest age first, then smallest income.
        return min(candidates, key=lambda p: (p.age_in_years, p.total_income))