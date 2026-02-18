package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.ing.be.mortgages.v2.utils.Utils;
import lombok.Data;

@Data
@JsonIgnoreProperties(ignoreUnknown=true) //ignores any unknown properties in JSON input without throwing exception
public class InputProduct {

    //list of possible product names
    // "ING CURRENT ACCOUNT"
    // "ING SAVINGS ACCOUNT"
    // "ING INVESTMENT"
    // "ING CREDIT CARD"
    // "ING CREDIT"
    // "ING INSURANCE"
    // "CURRENT ACCOUNT"
    // "SAVINGS ACCOUNT"
    // "INVESTMENT"
    // "CREDIT CARD"
    // "CREDIT"
    // "INSURANCE"
    // "GROUP INSURANCE EMPLOYER"

    @JsonProperty("Name")
    private String name;
    @JsonProperty("Balance")
    private Double balance; //assets (normally) have positive number, liabilities (normally) have negative number
    @JsonProperty("NumberOfHolders")
    private Integer numberOfHolders;
    @JsonProperty("AssetRatePerYear")
    private Double assetRatePerYear;
    @JsonProperty("LiabilityType")
    private String liabilityType;
    @JsonProperty("LiabilityRatePerYear")
    private Double liabilityRatePerYear;
    @JsonProperty("LiabilityRemainingMaturityInMonths")
    private Integer liabilityRemainingMaturityInMonths;

    public InputProduct deepCopy() {
        InputProduct inputProduct = new InputProduct();
        if (this.name != null) inputProduct.name = this.name;
        if (this.balance != null) inputProduct.balance = this.balance;
        if (this.numberOfHolders != null) inputProduct.numberOfHolders = this.numberOfHolders;
        if (this.assetRatePerYear != null) inputProduct.assetRatePerYear = this.assetRatePerYear;
        if (this.liabilityType != null) inputProduct.liabilityType = this.liabilityType;
        if (this.liabilityRatePerYear != null) inputProduct.liabilityRatePerYear = this.liabilityRatePerYear;
        if (this.liabilityRemainingMaturityInMonths != null) inputProduct.liabilityRemainingMaturityInMonths = this.liabilityRemainingMaturityInMonths;
        return inputProduct;
    }

    public boolean isAsset() {
        return Utils.isAsset(this.name);
    }

    public boolean isCurrentAccount() {
        return Utils.isCurrentAccount(this.name);
    }

    public boolean isSavingsAccount() {
        return Utils.isSavingsAccount(this.name);
    }

    public boolean isInvestment() {
        return Utils.isInvestment(this.name);
    }

    public boolean isLiability() {
        return Utils.isLiability(this.name);
    }

    public boolean isCreditCard() {
        return Utils.isCreditCard(this.name);
    }

    public boolean isCredit() {
        return Utils.isCredit(this.name);
    }

    public boolean isLiabilityPerpetual() {
        return Utils.isLiabilityPerpetual(this.name);
    }

    public boolean isGroupInsuranceEmployer() {
        return Utils.isGroupInsuranceEmployer(this.name);
    }

}
