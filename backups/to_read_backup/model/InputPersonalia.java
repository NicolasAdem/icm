package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Data;

import java.util.Date;

@Data
@JsonIgnoreProperties(ignoreUnknown=true) //ignores any unknown properties in JSON input without throwing exception
public class InputPersonalia {

    @JsonProperty("Gender")
    private String gender;
    @JsonProperty("DateOfBirth")
    private Date datOfBirth;
    @JsonProperty("NumberOfDependants")
    private Integer numberOfDependants;

    public InputPersonalia() {
    }

    public InputPersonalia deepCopy() {
        InputPersonalia inputPersonalia = new InputPersonalia();
        if (this.gender != null) inputPersonalia.gender = this.gender;
        if (this.datOfBirth != null) inputPersonalia.datOfBirth = this.datOfBirth; //this is a deep copy!
        if (this.numberOfDependants != null) inputPersonalia.numberOfDependants = this.numberOfDependants;
        return inputPersonalia;
    }

}
