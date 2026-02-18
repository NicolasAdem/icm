package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Data;

@Data
@JsonIgnoreProperties(ignoreUnknown=true) //ignores any unknown properties in JSON input without throwing exception
public class ParametersAge {

    @JsonProperty("AgeInYears")
    private Integer ageInYears;
    @JsonProperty("LifeExpectancyMale")
    private Double lifeExpectancyMale;
    @JsonProperty("LifeExpectancyFemale")
    private Double lifeExpectancyFemale;
    @JsonProperty("LifeExpectancy")
    private Double lifeExpectancy;

}
