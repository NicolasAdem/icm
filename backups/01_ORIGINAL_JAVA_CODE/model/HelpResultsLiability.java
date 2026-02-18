package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import lombok.Data;

@Data
public class HelpResultsLiability {

    private double costOfInterest;
    private double costOfLiabilitiesThatCannotBeCarriedOver;
    private double costOfLiabilitiesThatCanBeCarriedOver;

}
