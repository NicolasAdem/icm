package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import lombok.Data;

@Data
public class HelpLabel {

    private String label;

    public HelpLabel(String label) {
        this.label = label;
    }

    public void add(String suffix) {
        this.label = this.label + suffix;
    }

}
