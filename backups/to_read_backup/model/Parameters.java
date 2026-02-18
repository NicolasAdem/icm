package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Data;

import java.util.List;

@Data
@JsonIgnoreProperties(ignoreUnknown=true) //ignores any unknown properties in JSON input without throwing exception
public class Parameters {

    @JsonProperty("ProfessionList")
    private List<ParametersProfession> professionList;
    @JsonProperty("IncomeList")
    private List<ParametersIncome> incomeList;
    @JsonProperty("ProductAtINGList")
    private List<ParametersProduct> productAtINGList;
    @JsonProperty("ProductElsewhereList")
    private List<ParametersProduct> productElsewhereList;
    @JsonProperty("AgeList")
    private List<ParametersAge> ageList;
    @JsonProperty("ProfileList")
    private List<ParametersProfile> profileList;
    @JsonProperty("AgeOfStart")
    private Integer ageOfStart; //same for all is quick solution, field also exists in ParametersProfession
    @JsonProperty("AgeOfRetirement")
    private Integer ageOfRetirement; //same for all is quick solution, field also exists in ParametersProfession
    @JsonProperty("DiscountRatePerYear")
    private Double discountRatePerYear;
    @JsonProperty("IncomeOtherGrowthPerYear")
    private Double incomeOtherGrowthPerYear;
    @JsonProperty("IncomeRetirementFraction")
    private Double incomeRetirementFraction;
    @JsonProperty("IncomeRetirementMinimum")
    private Double incomeRetirementMinimum;
    @JsonProperty("IncomeRetirementGrowthPerYear")
    private Double IncomeRetirementGrowthPerYear;
    @JsonProperty("CostToLiveInMonthMinimum")
    private Double costToLiveInMonthMinimum;
    @JsonProperty("CostToLiveInMonthMinimumPerDependantPerson")
    private Double costToLiveInMonthMinimumPerDependantPerson;
    @JsonProperty("CostToLiveInMonthMinimumGrowthPerYear")
    private Double costToLiveInMonthMinimumGrowthPerYear;
    @JsonProperty("UncertaintyFactor")
    private Double uncertaintyFactor;
    @JsonProperty("CurrentAccountLiabilityRatePerYear")
    private Double currentAccountLiabilityRatePerYear;
    @JsonProperty("AcquiredFactor")
    private Double acquiredFactor;
    @JsonProperty("ObservedValuesList")
    private List<Double> observedValuesList;

    public ParametersProfession searchProfessionUsingName(String name) {
        for (ParametersProfession profession : this.professionList) {
            if (profession.getName().equalsIgnoreCase(name)) return profession;
        }
        return null;
    }

    public ParametersProfession searchProfessionUsingCode(String code) {
        for (ParametersProfession profession : this.professionList) {
            if (profession.getCode().equalsIgnoreCase(code)) return profession;
        }
        return null;
    }

    public ParametersIncome searchIncomeUsingName(String name) {
        for (ParametersIncome income : this.incomeList) {
            if (income.getName().equalsIgnoreCase(name)) return income;
        }
        return null;
    }

    public ParametersProduct searchProductAtINGUsingName(String name) {
        for (ParametersProduct product : this.productAtINGList) {
            if (product.getName().equalsIgnoreCase(name)) return product;
        }
        return null;
    }

    public ParametersProduct searchProductElsewhereUsingName(String name) {
        for (ParametersProduct product : this.productElsewhereList) {
            if (product.getName().equalsIgnoreCase(name)) return product;
        }
        return null;
    }

    public ParametersAge searchAgeUsingAgeInYears(Integer ageInYears) {
        for (ParametersAge age : this.ageList) {
            if (age.getAgeInYears() == ageInYears) return age;
        }
        return null;
    }

    public ParametersProfile searchProfile(Integer ageInYears, double totalIncome) {
        for (ParametersProfile profile : this.profileList) {
            if (profile.getAgeInYears() >= ageInYears) {
                if (profile.getTotalIncome() >= totalIncome) {
                    return profile;
                }
            }
        }
        return null;
    }

}
