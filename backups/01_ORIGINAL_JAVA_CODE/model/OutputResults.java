package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.ing.be.mortgages.v2.calculators.morecomplex.SimulatorFinancesOfPerson;
import com.ing.be.mortgages.v2.utils.Utils;
import lombok.Data;

@Data
@JsonIgnoreProperties(ignoreUnknown=true) //ignores any unknown properties in JSON input without throwing exception
public class OutputResults {

    @JsonProperty("Label")
    private String label;
    @JsonProperty("TotalBalanceOfAssets")
    private Double totalBalanceOfAssets;
    @JsonProperty("TotalBalanceOfCurrentAccounts")
    private Double totalBalanceOfCurrentAccounts;
    @JsonProperty("TotalBalanceOfSavingsAccounts")
    private Double totalBalanceOfSavingsAccounts;
    @JsonProperty("TotalBalanceOfInvestments")
    private Double totalBalanceOfInvestments;
    @JsonProperty("TotalBalanceOfGroupInsurancesEmployer")
    private Double totalBalanceOfGroupInsurancesEmployer;
    @JsonProperty("TotalBalanceOfLiabilities")
    private Double totalBalanceOfLiabilities;
    @JsonProperty("TotalBalanceOfProductsWithNegativeBalance")
    private Double totalBalanceOfProductsWithNegativeBalance;
    @JsonProperty("TotalBalanceOfProductsWithPositiveBalance")
    private Double totalBalanceOfProductsWithPositiveBalance;
    @JsonProperty("Score")
    private Double score;
 
    public OutputResults() {
    }
    
    public void setFrom(String label, SimulatorFinancesOfPerson simulatorFinancesOfPerson) {
        if (label != null) {
            this.label = label;
            if (simulatorFinancesOfPerson != null) {
                this.totalBalanceOfAssets = simulatorFinancesOfPerson.calculateTotalBalanceOfAssets(); //GroupInsurancesEmployer is not an asset
                this.totalBalanceOfCurrentAccounts = simulatorFinancesOfPerson.calculateTotalBalanceOfCurrentAccounts();
                this.totalBalanceOfSavingsAccounts = simulatorFinancesOfPerson.calculateTotalBalanceOfSavingsAccounts();
                this.totalBalanceOfInvestments = simulatorFinancesOfPerson.calculateTotalBalanceOfInvestments();
                this.totalBalanceOfGroupInsurancesEmployer = simulatorFinancesOfPerson.calculateTotalBalanceOfGroupInsurancesEmployer();
                this.totalBalanceOfLiabilities = simulatorFinancesOfPerson.calculateTotalBalanceOfLiabilities();
                this.totalBalanceOfProductsWithNegativeBalance = simulatorFinancesOfPerson.calculateTotalBalanceOfProductsWithNegativeBalance();
                this.totalBalanceOfProductsWithPositiveBalance = simulatorFinancesOfPerson.calculateTotalBalanceOfProductsWithPositiveBalance();
                this.score = simulatorFinancesOfPerson.getScore();
            }
        }
    }

    public Double calculateScoreRescaled() {
        if (this.score != null) {
            return Double.valueOf(this.score / 100000.0);
        }
        return null;
    }

    public void applyDiscountingToAll(double discountRatePerMonth, int numberOfMonths) {
        //this.totalBalanceOfAssets = this.totalBalanceOfAssets / Math.pow((1. + discountRatePerMonth), (double) numberOfMonths);
        //this.totalBalanceOfCurrentAccounts = this.totalBalanceOfCurrentAccounts / Math.pow((1. + discountRatePerMonth), (double) numberOfMonths);
        //this.totalBalanceOfSavingsAccounts = this.totalBalanceOfSavingsAccounts / Math.pow((1. + discountRatePerMonth), (double) numberOfMonths);
        //this.totalBalanceOfInvestments = this.totalBalanceOfInvestments / Math.pow((1. + discountRatePerMonth), (double) numberOfMonths);
        //this.totalBalanceOfGroupInsurancesEmployer = this.totalBalanceOfGroupInsurancesEmployer / Math.pow((1. + discountRatePerMonth), (double) numberOfMonths);
        //this.totalBalanceOfLiabilities = this.totalBalanceOfLiabilities / Math.pow((1. + discountRatePerMonth), (double) numberOfMonths);
        //this.totalBalanceOfProductsWithNegativeBalance = this.totalBalanceOfProductsWithNegativeBalance / Math.pow((1. + discountRatePerMonth), (double) numberOfMonths);
        //this.totalBalanceOfProductsWithPositiveBalance = this.totalBalanceOfProductsWithPositiveBalance / Math.pow((1. + discountRatePerMonth), (double) numberOfMonths);
        this.score = this.score / Math.pow((1. + discountRatePerMonth), (double) numberOfMonths);
        //this.totalBalanceOfAssets = Utils.toEuroAmount(this.totalBalanceOfAssets);
        //this.totalBalanceOfCurrentAccounts = Utils.toEuroAmount(this.totalBalanceOfCurrentAccounts);
        //this.totalBalanceOfSavingsAccounts = Utils.toEuroAmount(this.totalBalanceOfSavingsAccounts);
        //this.totalBalanceOfInvestments = Utils.toEuroAmount(this.totalBalanceOfInvestments);
        //this.totalBalanceOfGroupInsurancesEmployer = Utils.toEuroAmount(this.totalBalanceOfGroupInsurancesEmployer);
        //this.totalBalanceOfLiabilities = Utils.toEuroAmount(this.totalBalanceOfLiabilities);
        //this.totalBalanceOfProductsWithNegativeBalance = Utils.toEuroAmount(this.totalBalanceOfProductsWithNegativeBalance);
        //this.totalBalanceOfProductsWithPositiveBalance = Utils.toEuroAmount(this.totalBalanceOfProductsWithPositiveBalance);
        this.score = Utils.toEuroAmount(this.score);
    }

}