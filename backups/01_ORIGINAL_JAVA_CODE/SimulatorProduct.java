package com.ing.be.mortgages.v2.calculators.morecomplex;

import com.ing.be.mortgages.v2.calculators.morecomplex.model.HelpResultsLiability;
import com.ing.be.mortgages.v2.utils.Utils;
import lombok.Data;

@Data
public class SimulatorProduct {
    
    private String name; //this variable is the SAME for all periods of a simulation
    private double balance; //this variable can CHANGE in each period of a simulation
    private double transferRatePerMonth; //this variable is the SAME for all periods of a simulation
    private double feePerMonth; //this variable is the SAME for all periods of a simulation
    private int timeInMonths; //this variable can CHANGE in each period of a simulation
    private double ifAssetRatePerMonth; //this variable is the SAME for all periods of a simulation
    private double ifAssetGrowthPerMonth; //this variable is the SAME for all periods of a simulation
    private int ifAssetMaximumGrowthTimeInMonths; //this variable is the SAME for all periods of a simulation
    private String ifAssetMaximumGrowthEvent; //this variable is the SAME for all periods of a simulation
    private String ifLiabilityType; //this variable is the SAME for all periods of a simulation
    private double ifLiabilityRatePerMonth; //this variable is the SAME for all periods of a simulation
    private int ifLiabilityRemainingMaturityInMonths; //this variable can CHANGE in each period of a simulation
    
    public SimulatorProduct() {
        this.name = null;
        //this.balance = null;
        //this.marginPerMonth = null;
        //this.feePerMonth = null;
        //this.timeInMonths = null;
        //this.ifAssetRatePerMonth = null;
        //this.ifAssetGrowthPerMonth = null;
        //this.ifAssetMaximumGrowthTimeInMonths = null;
        this.ifAssetMaximumGrowthEvent = null;
        this.ifLiabilityType = null;
        //this.ifAssetRatePerMonth = null;
        //this.ifLiabilityRatePerMonth = null;
        //this.ifLiabilityRemainingMaturityInMonths = null;
    }

    public void initializeAsset(String name, double balance, double transferRatePerMonth, double feePerMonth, int timeInMonths, double ratePerMonth, double growthPerMonth, int maximumGrowthTimeInMonths, String maximumGrowthEvent) {
        this.name = name;
        this.balance = balance;
        this.transferRatePerMonth = transferRatePerMonth;
        this.feePerMonth = feePerMonth;
        this.timeInMonths = timeInMonths;
        this.ifAssetRatePerMonth = ratePerMonth;
        this.ifAssetGrowthPerMonth = growthPerMonth;
        this.ifAssetMaximumGrowthTimeInMonths = maximumGrowthTimeInMonths;
        this.ifAssetMaximumGrowthEvent = maximumGrowthEvent;
    }

    public void initializeLiability(String name, double balance, double transferRatePerMonth, double feePerMonth, int timeInMonths, String type, double ratePerMonth, int maturityInMonths) {
        this.name = name;
        this.balance = balance;
        this.transferRatePerMonth = transferRatePerMonth;
        this.feePerMonth = feePerMonth;
        this.timeInMonths = timeInMonths;
        this.ifLiabilityType = type;
        this.ifLiabilityRatePerMonth = ratePerMonth;
        this.ifLiabilityRemainingMaturityInMonths = maturityInMonths;
    }

    public void initializeAssetAndLiability(String name, double balance, double transferRatePerMonth, double feePerMonth, int timeInMonths, double ratePerMonthAsset, double growthPerMonth, int maximumGrowthTimeInMonths, String maximumGrowthEvent, String type, double ratePerMonthLiability, int maturityInMonths) {
        this.name = name;
        this.balance = balance;
        this.transferRatePerMonth = transferRatePerMonth;
        this.feePerMonth = feePerMonth;
        this.timeInMonths = timeInMonths;
        this.ifAssetRatePerMonth = ratePerMonthAsset;
        this.ifAssetGrowthPerMonth = growthPerMonth;
        this.ifAssetMaximumGrowthTimeInMonths = maximumGrowthTimeInMonths;
        this.ifAssetMaximumGrowthEvent = maximumGrowthEvent;
        this.ifLiabilityType = type;
        this.ifLiabilityRatePerMonth = ratePerMonthLiability;
        this.ifLiabilityRemainingMaturityInMonths = maturityInMonths;
    }

    public boolean isValid() {
        return true;
    }

    public boolean isINGProduct() {
        return Utils.isINGProduct(this.name);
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

    public boolean hasBalancePositive(){
        return (this.balance > 0.000001);
    }

    public boolean hasBalanceNegative(){
        return (this.balance < -0.000001);
    }

    public void moveToNextMonthAsset(SimulatorLifeOfPerson situationPerson, double balanceToAdd, boolean canBalanceBecomeNegative) {
        //step1: update time in months
        this.timeInMonths++;
        //step2: update balance
        double balanceToAddDueToGrowth = 0.;
        if (this.shouldBalanceBeUpdated(situationPerson)) {
           if (this.hasBalancePositive())  {
               balanceToAddDueToGrowth = this.balance * this.ifAssetGrowthPerMonth;
               balanceToAddDueToGrowth = Utils.toEuroAmount(balanceToAddDueToGrowth);
           }
            this.balance += balanceToAddDueToGrowth;
            this.balance += balanceToAdd;
            if (!canBalanceBecomeNegative) {
                this.balance = Math.max(this.balance, 0.);
            }
        }
    }

    public HelpResultsLiability moveToNextMonthLiability(SimulatorLifeOfPerson situationPerson) {
        HelpResultsLiability helpResultsLiability = new HelpResultsLiability();
        double interest = 0.;
        double capital = 0.;
        if (this.ifLiabilityRemainingMaturityInMonths > 0) {
            if (this.hasBalanceNegative()) { //remark: this could be a current account too!
                if (this.ifLiabilityType.equalsIgnoreCase("CONSTANT")) {
                    double a = 0.;
                    a = Utils.getConstantPeriodicAmount(-this.balance, this.ifLiabilityRatePerMonth, this.ifLiabilityRemainingMaturityInMonths);
                    a = Utils.toEuroAmount(a);
                    interest = -this.balance * this.ifLiabilityRatePerMonth;
                    interest = Utils.toEuroAmount(interest);
                    capital = a - interest;
                    capital = Utils.toEuroAmount(capital);
                    helpResultsLiability.setCostOfInterest(helpResultsLiability.getCostOfInterest() + interest);
                    helpResultsLiability.setCostOfLiabilitiesThatCannotBeCarriedOver(helpResultsLiability.getCostOfLiabilitiesThatCannotBeCarriedOver() + interest + capital);
                    this.balance += capital; //e.g. -120000.00 + 1200
                    this.ifLiabilityRemainingMaturityInMonths--;
                }
                else if (this.ifLiabilityType.equalsIgnoreCase("DEGRESSIVE")) {
                    interest = -this.balance * this.ifLiabilityRatePerMonth;
                    interest = Utils.toEuroAmount(interest);
                    capital = -this.balance / this.ifLiabilityRemainingMaturityInMonths;
                    capital = Utils.toEuroAmount(capital);
                    helpResultsLiability.setCostOfInterest(helpResultsLiability.getCostOfInterest() + interest);
                    helpResultsLiability.setCostOfLiabilitiesThatCannotBeCarriedOver(helpResultsLiability.getCostOfLiabilitiesThatCannotBeCarriedOver() + interest + capital);
                    this.balance += capital; //e.g. -120000.00 + 1200
                    this.ifLiabilityRemainingMaturityInMonths--;
                }
                else if (this.ifLiabilityType.equalsIgnoreCase("BULLET")) {
                    interest = -this.balance * this.ifLiabilityRatePerMonth;
                    interest = Utils.toEuroAmount(interest);
                    if (this.ifLiabilityRemainingMaturityInMonths == 1) {
                        capital = -this.balance;
                    }
                    capital = Utils.toEuroAmount(capital);
                    helpResultsLiability.setCostOfInterest(helpResultsLiability.getCostOfInterest() + interest);
                    helpResultsLiability.setCostOfLiabilitiesThatCannotBeCarriedOver(helpResultsLiability.getCostOfLiabilitiesThatCannotBeCarriedOver() + interest + capital);
                    this.balance += capital; //e.g. -120000.00 + 1200
                    this.ifLiabilityRemainingMaturityInMonths--;
                }
                else if (this.ifLiabilityType.equalsIgnoreCase("PERPETUAL")) {
                    interest = -this.balance * this.ifLiabilityRatePerMonth;
                    interest = Utils.toEuroAmount(interest);
                    helpResultsLiability.setCostOfInterest(helpResultsLiability.getCostOfInterest() + interest);
                    helpResultsLiability.setCostOfLiabilitiesThatCannotBeCarriedOver(helpResultsLiability.getCostOfLiabilitiesThatCannotBeCarriedOver() + interest);
                    helpResultsLiability.setCostOfLiabilitiesThatCanBeCarriedOver(helpResultsLiability.getCostOfLiabilitiesThatCanBeCarriedOver() + (-this.balance));
                }

            }
        }
        return helpResultsLiability;
    }

    private boolean shouldBalanceBeUpdated(SimulatorLifeOfPerson situationPerson) {
        boolean shouldBeUpdated = true;
        //rule1: don't update assets too long; Matthijs Oosterlinck claims that management is "not interested in growth too far in the future"
        if (shouldBeUpdated) {
            if (this.timeInMonths > this.ifAssetMaximumGrowthTimeInMonths) {
                shouldBeUpdated = false;
            }
        }
        //rule2: don't update assets too long; Matthijs Oosterlinck claims that management is "not interested in growth too far in the future"
        if (shouldBeUpdated) {
            if (this.ifAssetMaximumGrowthEvent.equalsIgnoreCase("RETIREMENT")) {
                if (situationPerson.hasRetired()) {
                    shouldBeUpdated = false;
                }
            }
            else if (this.ifAssetMaximumGrowthEvent.equalsIgnoreCase("DEATH")) {
                if (situationPerson.hasDied()) {
                    shouldBeUpdated = false;
                }
            }
        }
        return shouldBeUpdated;
    }

}
