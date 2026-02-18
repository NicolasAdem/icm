package com.ing.be.mortgages.v2.calculators.morecomplex;

import com.ing.be.mortgages.v2.utils.Utils;
import lombok.Data;

@Data
public class SimulatorIncome {

    private String name; //this variable is the SAME for all periods of a simulation
    private double amount; //this variable can change in each period of a simulation
    private double amountAfterRetirement; //this variable can change in each period of a simulation
    private boolean hasRetired; //this variable can change in each period of a simulation
    private double amountTotal; //this variable can change in each period of a simulation
    private double growthPerMonth; //this variable is the SAME for all periods of a simulation
    private double growthPerMonthAfterRetirement; //this variable is the SAME for all periods of a simulation
    private double incomeRetirementFraction; //this variable is the SAME for all periods of a simulation
    private double incomeWhenRetired; //this variable can change in each period of a simulation
    private double groupInsuranceEmployer; //this variable can change in each period of a simulation

    public SimulatorIncome() {
        this.name = null;
        //this.amount = null;
        //this.amountAfterRetirement;
        //this.hasRetired;
        //this.amountTotal;
        //this.growthPerMonth;
        //this.growthPerMonthAfterRetirement;
        //this.incomeRetirementFraction;
        //this.incomeWhenRetired;
        //this.groupInsuranceEmployer;
    }

    public void initialize(String name, double amount, double growthPerMonth, double growthPerMonthAfterRetirement, double incomeRetirementFraction, double incomeWhenRetired, double groupInsuranceEmployer) {
        this.name = name;
        this.amount = amount;
        this.amountAfterRetirement = 0.;
        this.hasRetired = false;
        this.amountTotal = 0.;
        this.growthPerMonth = growthPerMonth;
        this.growthPerMonthAfterRetirement = growthPerMonthAfterRetirement;
        this.incomeRetirementFraction = incomeRetirementFraction;
        this.incomeWhenRetired = incomeWhenRetired;
        this.groupInsuranceEmployer = groupInsuranceEmployer;
    }

    public boolean isValid() {
        return true;
    }

    public boolean isProfessional() {
        return Utils.isProfessional(this.name);
    }

    public boolean isProfessionalWithRetirementPart() {
        return Utils.isProfessionalWithRetirementPart(this.name);
    }

    public void moveToNextMonth(SimulatorLifeOfPerson situationPerson) {
        //step1: check retirement situation
        if (!this.hasRetired) {
            if (situationPerson.hasRetired()) {
                this.amountAfterRetirement = this.calculateIncomeWhenRetired();
                this.amountAfterRetirement = Utils.toEuroAmount(this.amountAfterRetirement);
                this.hasRetired = true;
            }
        }
        //step2: let income grow
        double amountToAddDueToGrowth = 0.;
        if (!this.hasRetired) {
            //all incomes grow
            amountToAddDueToGrowth = this.amount * this.growthPerMonth;
            amountToAddDueToGrowth = Utils.toEuroAmount(amountToAddDueToGrowth);
            this.amount += amountToAddDueToGrowth;
        }
        else {
            //some professional incomes stop, some professional incomes grow differently, other incomes grow
            if (this.isProfessional()) {
                if (this.isProfessionalWithRetirementPart()) {
                    amountToAddDueToGrowth = this.amountAfterRetirement * this.growthPerMonthAfterRetirement;
                    amountToAddDueToGrowth = Utils.toEuroAmount(amountToAddDueToGrowth);
                    this.amountAfterRetirement += amountToAddDueToGrowth;
                    this.amount = this.amountAfterRetirement;
                }
                else {
                    this.amount = 0;
                }
            }
            else {
                amountToAddDueToGrowth = this.amount * this.growthPerMonth;
                amountToAddDueToGrowth = Utils.toEuroAmount(amountToAddDueToGrowth);
                this.amount += amountToAddDueToGrowth;
            }
        }
        this.amountTotal += this.amount;
    }

    private double calculateIncomeWhenRetired() {
        return Math.max(this.amount * this.incomeRetirementFraction, this.incomeWhenRetired);
    }

}