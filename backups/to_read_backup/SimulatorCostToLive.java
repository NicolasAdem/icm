package com.ing.be.mortgages.v2.calculators.morecomplex;

import com.ing.be.mortgages.v2.calculators.morecomplex.model.Input;
import com.ing.be.mortgages.v2.calculators.morecomplex.model.Parameters;
import com.ing.be.mortgages.v2.utils.Utils;
import lombok.Data;

import java.util.Date;

@Data
public class SimulatorCostToLive {

    private double minimum; //this variable can change in each period of a simulation
    private double minimumPerDependantPerson; //this variable can change in each period of a simulation
    private double amountMinimum; //this variable can change in each period of a simulation
    private double amount; //this variable can change in each period of a simulation
    private double minimumGrowthPerYear; //this variable is the SAME for all periods of a simulation
    private double minimumGrowthPerMonth; //this variable is the SAME for all periods of a simulation
    private double fractionAvailableInMonth; //this variable is the SAME for all periods of a simulation

    public SimulatorCostToLive() {
        //this.minimum = null;
        //this.minimumPerDependantPerson = null;
        //this.amountMinimum = null;
        //this.amount = null;
        //this.minimumGrowthPerYear = null;
        //this.minimumGrowthPerMonth = null;
        //this.fractionAvailableInMonth = null;
    }

    public void initialize(Parameters parameters) {
        //this variable can change in each period of a simulation, but always starts with these values
        this.minimum = Utils.toEuroAmount(Utils.toUsableDouble(parameters.getCostToLiveInMonthMinimum(), 0.));
        this.minimumPerDependantPerson = Utils.toEuroAmount(Utils.toUsableDouble(parameters.getCostToLiveInMonthMinimumPerDependantPerson(), 0.));
        this.amountMinimum = 0.;
        this.amount = 0.;
        //this variable is the same for all periods of a simulation
        this.minimumGrowthPerYear = Utils.toUsableDouble(parameters.getCostToLiveInMonthMinimumGrowthPerYear(), 0.);
        this.minimumGrowthPerMonth = Utils.yearToMonth(this.minimumGrowthPerYear);
        this.fractionAvailableInMonth = 0.;
    }

    public void initializeAcquired(Input input, Parameters parameters) {
        Date dateOfBirth = input.getPersonalia().getDatOfBirth();
        int ageInMonths = Utils.calculateAgeInMonthsAt(dateOfBirth, Utils.getDateOfToday());
        int ageOfStart = Utils.toUsableInteger(parameters.getAgeOfStart(), 0);
        this.initialize(parameters);
        //go back in time
        for (int indexOfMonth = 1; indexOfMonth <= ageInMonths - ageOfStart * 12; indexOfMonth++) {
            if (this.minimum > 0.0000001) {
                this.minimum = this.minimum / (1. + this.minimumGrowthPerMonth);
                this.minimum = Utils.toEuroAmount(this.minimum);
            }
            if (this.minimumPerDependantPerson > 0.0000001) {
                this.minimumPerDependantPerson = this.minimumPerDependantPerson / (1. + this.minimumGrowthPerMonth);
                this.minimumPerDependantPerson = Utils.toEuroAmount(this.minimumPerDependantPerson);
            }
        }
    }

    public void moveToNextMonth(double totalIncome, SimulatorLifeOfPerson simulatorLifeOfPerson, boolean doMinimumUpdate) {
        double minimumAmount = 0.;
        this.fractionAvailableInMonth = this.calculatefractionAvailable(totalIncome, simulatorLifeOfPerson);
        if (doMinimumUpdate) {
            double amountToAddDueToGrowth = 0.;
            if (this.minimum > 0.0000001) {
                amountToAddDueToGrowth = this.minimum * this.minimumGrowthPerMonth;
                amountToAddDueToGrowth = Utils.toEuroAmount(amountToAddDueToGrowth);
                this.minimum += amountToAddDueToGrowth;
            }
            if (this.minimumPerDependantPerson > 0.0000001) {
                amountToAddDueToGrowth = this.minimumPerDependantPerson * this.minimumGrowthPerMonth;
                amountToAddDueToGrowth = Utils.toEuroAmount(amountToAddDueToGrowth);
                this.minimumPerDependantPerson += amountToAddDueToGrowth;
            }
        }
        //step1a: calculate minimum amount
        this.amountMinimum = this.minimum + simulatorLifeOfPerson.getNumberOfDependants() * this.minimumPerDependantPerson;
        //step1b: calculate amount based on personal situation
        this.amount =  Utils.toEuroAmount(totalIncome * (1. - fractionAvailableInMonth));
        //step2: take highest
        this.amount = Math.max(this.amount, this.amountMinimum);
    }

    private double calculatefractionAvailable(double totalIncome, SimulatorLifeOfPerson simulatorLifeOfPerson) {
        double fractionAvailable = 0.;
        int ageInYears = simulatorLifeOfPerson.getAgeInYears();
        //step1: look for x's and y's by hand
        //x  y
        //30 0,000217
        //35 0,0001765
        //40 0,000136
        //45 0,0000955
        //70 0,000055
        //and then fit a curve on them
        double d = 0.00005231186 + (0.0002439659 - 0.00005231186) / (1. + Math.pow(((double) ageInYears) / 38.29575, 7.300792)); //https://mycurvefit.com/
        d = Utils.round(d,8);
        fractionAvailable = Math.exp(-d * (totalIncome - 2000.));
        fractionAvailable = Math.max(fractionAvailable, 0.);
        fractionAvailable = Math.min(fractionAvailable, 1.);
        return fractionAvailable;
    }

    /*private double calculatefractionAvailable(double totalIncome, SimulatorLifeOfPerson simulatorLifeOfPerson, Parameters parameters) {
        double fractionAvailable = 0.;
        int ageInYears = simulatorLifeOfPerson.getAgeInYears();
        ParametersProfile parametersProfile = parameters.searchProfile(ageInYears, totalIncome);
        if (parametersProfile != null) {
            fractionAvailable = parametersProfile.getFractionAvailable();
        }
        fractionAvailable = Math.max(fractionAvailable, 0.);
        fractionAvailable = Math.min(fractionAvailable, 1.);
        return fractionAvailable;
    }*/

}
