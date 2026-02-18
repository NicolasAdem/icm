package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Data;

@Data
@JsonIgnoreProperties(ignoreUnknown=true) //ignores any unknown properties in JSON input without throwing exception
public class ParametersProfile {

    @JsonProperty("AgeInYears")
    private Integer ageInYears;
    @JsonProperty("TotalIncome")
    private Double totalIncome;
    @JsonProperty("FractionAvailable")
    private Double fractionAvailable;
    @JsonProperty("FractionCurrent")
    private Double fractionCurrent;
    @JsonProperty("FractionSavings")
    private Double fractionSavings;
    @JsonProperty("FractionInvestment")
    private Double fractionInvestment;

}
