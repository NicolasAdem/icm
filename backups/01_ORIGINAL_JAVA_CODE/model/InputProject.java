package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Data;

import java.util.ArrayList;
import java.util.List;

@Data
@JsonIgnoreProperties(ignoreUnknown=true) //ignores any unknown properties in JSON input without throwing exception
public class InputProject {

    @JsonProperty("AmountOwnFunds")
    private Double amountOwnFunds;
    @JsonProperty("AmountCredit")
    private Double amountCredit;
    @JsonProperty("NumberOfCreditTakers")
    private Integer numberOfCreditTakers;
    @JsonProperty("TypeOfPayment")
    private String typeOfPayment;
    @JsonProperty("RatePerYear")
    private Double ratePerYear;
    @JsonProperty("MaturityInMonths")
    private Integer maturityInMonths;
    @JsonProperty("IncomeList")
    private List<InputIncome> incomeList;

    public InputProject() {
        //aim: avoid to have null
        this.incomeList = new ArrayList<>();
    }

    public InputProject deepCopy() {
        InputProject inputProject = new InputProject();
        if (this.amountOwnFunds != null) inputProject.amountOwnFunds = this.amountOwnFunds;
        if (this.amountCredit != null) inputProject.amountCredit = this.amountCredit;
        if (this.numberOfCreditTakers != null) inputProject.numberOfCreditTakers = this.numberOfCreditTakers;
        if (this.typeOfPayment != null) inputProject.typeOfPayment = this.typeOfPayment;
        if (this.ratePerYear != null) inputProject.ratePerYear = this.ratePerYear;
        if (this.maturityInMonths != null) inputProject.maturityInMonths = this.maturityInMonths;
        for (InputIncome inputIncome: this.incomeList) {
            inputProject.getIncomeList().add(inputIncome.deepCopy());
        }
        return inputProject;
    }

}
