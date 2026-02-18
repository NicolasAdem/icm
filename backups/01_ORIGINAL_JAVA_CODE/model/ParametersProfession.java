package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Data;

@Data
@JsonIgnoreProperties(ignoreUnknown=true) //ignores any unknown properties in JSON input without throwing exception
public class ParametersProfession {

    @JsonProperty("Name")
    private String name;
    @JsonProperty("Code")
    private String code;
    @JsonProperty("AgeOfStart")
    private Integer ageOfStart;
    @JsonProperty("IncomeGrowthPerYear")
    private Double incomeGrowthPerYear;
    @JsonProperty("IncomeAtStart")
    private Double incomeAtStart;
    @JsonProperty("IncomeAtRetirement")
    private Double incomeAtRetirement;
    @JsonProperty("IncomeWhenRetired")
    private Double incomeWhenRetired;
    @JsonProperty("GroupInsuranceEmployerFraction")
    private Double groupInsuranceEmployerFraction;
}
