package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.ing.be.mortgages.v2.utils.Utils;
import lombok.Data;

@Data
@JsonIgnoreProperties(ignoreUnknown=true) //ignores any unknown properties in JSON input without throwing exception
public class InputIncome {

    @JsonProperty("Type")
    private String type;
    @JsonProperty("Profession")
    private String profession;
    @JsonProperty("FractionOfTime")
    private Double fractionOfTime;
    @JsonProperty("Amount")
    private Double amount;

    public InputIncome() {
    }

    public InputIncome deepCopy() {
        InputIncome inputIncome = new InputIncome();
        if (this.type != null) inputIncome.type = this.type;
        if (this.profession != null) inputIncome.profession = this.profession;
        if (this.fractionOfTime != null) inputIncome.fractionOfTime = this.fractionOfTime;
        if (this.amount != null) inputIncome.amount = this.amount;
        return inputIncome;
    }

    public boolean isProfessional() {
        return Utils.isProfessional(this.type);
    }

}
