package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Data;

@Data
@JsonIgnoreProperties(ignoreUnknown=true) //ignores any unknown properties in JSON input without throwing exception
public class ParametersProduct {

    @JsonProperty("Name")
    private String name;
    @JsonProperty("Type")
    private String type;
    @JsonProperty("SubType")
    private String subType;
    @JsonProperty("Group")
    private String group;
    @JsonProperty("Weight")
    private Double weight;
    @JsonProperty("GrowthPerYear")
    private Double growthPerYear;
    @JsonProperty("MaximumGrowthTime")
    private Integer maximumGrowthTime;
    @JsonProperty("MaximumGrowthEvent")
    private String maximumGrowthEvent;
    @JsonProperty("RatePerYear")
    private Double ratePerYear;
    @JsonProperty("TransferRatePerYear")
    private Double transferRatePerYear;
    @JsonProperty("FeePerYear")
    private Double feePerYear;

}
