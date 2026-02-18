package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.ing.be.mortgages.v2.calculators.morecomplex.SimulatorFinancesOfPerson;
import lombok.Data;

import java.util.ArrayList;
import java.util.List;

@Data
@JsonIgnoreProperties(ignoreUnknown=true) //ignores any unknown properties in JSON input without throwing exception
public class Output {

    @JsonProperty("ResultsList")
    private List<OutputResults> resultsList;

    public Output() {
        this.resultsList = new ArrayList<>();
    }

    public void addResults(String label, SimulatorFinancesOfPerson simulatorFinancesOfPerson) {
        OutputResults outputResults = new OutputResults();
        outputResults.setFrom(label, simulatorFinancesOfPerson);
        this.resultsList.add(outputResults);
    }

}
