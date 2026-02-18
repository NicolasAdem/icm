package com.ing.be.mortgages.v2.calculators.morecomplex;

import com.ing.be.mortgages.engine.v2.utilities.Help;
import com.ing.be.mortgages.v2.calculators.morecomplex.model.*;
import com.ing.be.mortgages.v2.utils.Utils;
import lombok.Data;

import java.math.BigDecimal;
import java.util.List;

@Data
public class Simulator {

    public void getAcquired(Input input, Parameters parameters, OutputResults outputResultsAcquired, Output output) {
        //Remark from Jan Adem: the key idea is that we make a NORMAL simulation where
        // 1. we reset the age of the person to the age at start
        // 2. we reset the incomes of the person to the age at start
        // 3. we reset the cost-to-live parameters to the age at start
        // 4. we assume that the person has no products at ING with balance <> 0 at the age of start
        // 5. we stop the simulation at a special event
        // 6. we discount all final results
        //step1: initialize
        SimulatorLifeOfPerson simulatorLifeOfPerson = new SimulatorLifeOfPerson();
        simulatorLifeOfPerson.initializeForAcquiredCalculation(input, parameters);
        SimulatorFinancesOfPerson simulatorFinancesOfPerson = new SimulatorFinancesOfPerson();
        simulatorFinancesOfPerson.initializeAcquired(input, parameters);
        System.out.println("DEBUG: " + "-1" + ";"
                + simulatorLifeOfPerson.getAgeInYears() + ";"
                + simulatorLifeOfPerson.hasDied() + ";"
                + simulatorLifeOfPerson.hasRetired() + ";"
                + simulatorFinancesOfPerson.calculateIncomeProfessional() + ";"
                + simulatorFinancesOfPerson.calculateIncomeOther() + ";"
                + simulatorFinancesOfPerson.getCostToLive().getAmount() + ";"
                + simulatorFinancesOfPerson.getIncomeThatWasPutInCurrent() + ";"
                + simulatorFinancesOfPerson.getIncomeThatWasPutInSavings() + ";"
                + simulatorFinancesOfPerson.getIncomeThatWasPutInInvestment() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfCurrentAccounts() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfSavingsAccounts() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfInvestments() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfAssets() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfLiabilities() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfGroupInsurancesEmployer() + ";"
                + simulatorFinancesOfPerson.getScore());
        //step2: simulate
        simulatorFinancesOfPerson.moveToNextMonth(0, "Potential", simulatorLifeOfPerson, false, parameters);
        System.out.println("DEBUG: " + "0" + ";"
                + simulatorLifeOfPerson.getAgeInYears() + ";"
                + simulatorLifeOfPerson.hasDied() + ";"
                + simulatorLifeOfPerson.hasRetired() + ";"
                + simulatorFinancesOfPerson.calculateIncomeProfessional() + ";"
                + simulatorFinancesOfPerson.calculateIncomeOther() + ";"
                + simulatorFinancesOfPerson.getCostToLive().getAmount() + ";"
                + simulatorFinancesOfPerson.getIncomeThatWasPutInCurrent() + ";"
                + simulatorFinancesOfPerson.getIncomeThatWasPutInSavings() + ";"
                + simulatorFinancesOfPerson.getIncomeThatWasPutInInvestment() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfCurrentAccounts() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfSavingsAccounts() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfInvestments() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfAssets() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfLiabilities() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfGroupInsurancesEmployer() + ";"
                + simulatorFinancesOfPerson.getScore());
        int indexOfMonth = 0; //not defined inside the for loop as I want to use the value at which the for loop has stopped
        for (indexOfMonth = 1; indexOfMonth <= 1200; indexOfMonth++) {
            simulatorLifeOfPerson.moveToNextMonth();
            if (simulatorLifeOfPerson.hasReachedAgeOfToday()) {
                break;
            }
            simulatorFinancesOfPerson.moveToNextMonth(indexOfMonth, "Potential", simulatorLifeOfPerson, true, parameters);
            System.out.println("DEBUG: " + indexOfMonth + ";"
                    + simulatorLifeOfPerson.getAgeInYears() + ";"
                    + simulatorLifeOfPerson.hasDied() + ";"
                    + simulatorLifeOfPerson.hasRetired() + ";"
                    + simulatorFinancesOfPerson.calculateIncomeProfessional() + ";"
                    + simulatorFinancesOfPerson.calculateIncomeOther() + ";"
                    + simulatorFinancesOfPerson.getCostToLive().getAmount() + ";"
                    + simulatorFinancesOfPerson.getIncomeThatWasPutInCurrent() + ";"
                    + simulatorFinancesOfPerson.getIncomeThatWasPutInSavings() + ";"
                    + simulatorFinancesOfPerson.getIncomeThatWasPutInInvestment() + ";"
                    + simulatorFinancesOfPerson.calculateTotalBalanceOfCurrentAccounts() + ";"
                    + simulatorFinancesOfPerson.calculateTotalBalanceOfSavingsAccounts() + ";"
                    + simulatorFinancesOfPerson.calculateTotalBalanceOfInvestments() + ";"
                    + simulatorFinancesOfPerson.calculateTotalBalanceOfAssets() + ";"
                    + simulatorFinancesOfPerson.calculateTotalBalanceOfLiabilities() + ";"
                    + simulatorFinancesOfPerson.calculateTotalBalanceOfGroupInsurancesEmployer() + ";"
                    + simulatorFinancesOfPerson.getScore());
        }
        outputResultsAcquired.setFrom("Acquired", simulatorFinancesOfPerson);
        outputResultsAcquired.applyDiscountingToAll(Utils.yearToMonth(parameters.getDiscountRatePerYear()), -(indexOfMonth-1));
        output.getResultsList().add(outputResultsAcquired);
        return;
    }

    public void getClientPotentialScore(Input input, Parameters parameters, OutputResults outputResultsAcquired, OutputResults outputResults, Output output, String label) {
        //step1: initialize
        SimulatorLifeOfPerson simulatorLifeOfPerson = new SimulatorLifeOfPerson();
        simulatorLifeOfPerson.initialize(input, parameters);
        SimulatorFinancesOfPerson simulatorFinancesOfPerson = new SimulatorFinancesOfPerson();
        simulatorFinancesOfPerson.initialize(input, parameters, outputResultsAcquired);
        System.out.println("DEBUG: " + "-1" + ";"
                + simulatorLifeOfPerson.getAgeInYears() + ";"
                + simulatorLifeOfPerson.hasDied() + ";"
                + simulatorLifeOfPerson.hasRetired() + ";"
                + simulatorFinancesOfPerson.calculateIncomeProfessional() + ";"
                + simulatorFinancesOfPerson.calculateIncomeOther() + ";"
                + simulatorFinancesOfPerson.getCostToLive().getAmount() + ";"
                + simulatorFinancesOfPerson.getIncomeThatWasPutInCurrent() + ";"
                + simulatorFinancesOfPerson.getIncomeThatWasPutInSavings() + ";"
                + simulatorFinancesOfPerson.getIncomeThatWasPutInInvestment() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfCurrentAccounts() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfSavingsAccounts() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfInvestments() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfAssets() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfLiabilities() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfGroupInsurancesEmployer() + ";"
                + simulatorFinancesOfPerson.getScore());
        //step2: simulate
        simulatorFinancesOfPerson.moveToNextMonth(0, "SumOfPotentialProfit", simulatorLifeOfPerson, false, parameters);
        System.out.println("DEBUG: " + "0" + ";"
                + simulatorLifeOfPerson.getAgeInYears() + ";"
                + simulatorLifeOfPerson.hasDied() + ";"
                + simulatorLifeOfPerson.hasRetired() + ";"
                + simulatorFinancesOfPerson.calculateIncomeProfessional() + ";"
                + simulatorFinancesOfPerson.calculateIncomeOther() + ";"
                + simulatorFinancesOfPerson.getCostToLive().getAmount() + ";"
                + simulatorFinancesOfPerson.getIncomeThatWasPutInCurrent() + ";"
                + simulatorFinancesOfPerson.getIncomeThatWasPutInSavings() + ";"
                + simulatorFinancesOfPerson.getIncomeThatWasPutInInvestment() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfCurrentAccounts() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfSavingsAccounts() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfInvestments() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfAssets() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfLiabilities() + ";"
                + simulatorFinancesOfPerson.calculateTotalBalanceOfGroupInsurancesEmployer() + ";"
                + simulatorFinancesOfPerson.getScore());
        for (int indexOfMonth = 1; indexOfMonth <= 1200; indexOfMonth++) {
            simulatorLifeOfPerson.moveToNextMonth();
            if (simulatorLifeOfPerson.hasDied()) {
                break;
            }
            simulatorFinancesOfPerson.moveToNextMonth(indexOfMonth, "SumOfPotentialProfit", simulatorLifeOfPerson, true, parameters);
            System.out.println("DEBUG: " + indexOfMonth + ";"
                    + simulatorLifeOfPerson.getAgeInYears() + ";"
                    + simulatorLifeOfPerson.hasDied() + ";"
                    + simulatorLifeOfPerson.hasRetired() + ";"
                    + simulatorFinancesOfPerson.calculateIncomeProfessional() + ";"
                    + simulatorFinancesOfPerson.calculateIncomeOther() + ";"
                    + simulatorFinancesOfPerson.getCostToLive().getAmount() + ";"
                    + simulatorFinancesOfPerson.getIncomeThatWasPutInCurrent() + ";"
                    + simulatorFinancesOfPerson.getIncomeThatWasPutInSavings() + ";"
                    + simulatorFinancesOfPerson.getIncomeThatWasPutInInvestment() + ";"
                    + simulatorFinancesOfPerson.calculateTotalBalanceOfCurrentAccounts() + ";"
                    + simulatorFinancesOfPerson.calculateTotalBalanceOfSavingsAccounts() + ";"
                    + simulatorFinancesOfPerson.calculateTotalBalanceOfInvestments() + ";"
                    + simulatorFinancesOfPerson.calculateTotalBalanceOfAssets() + ";"
                    + simulatorFinancesOfPerson.calculateTotalBalanceOfLiabilities() + ";"
                    + simulatorFinancesOfPerson.calculateTotalBalanceOfGroupInsurancesEmployer() + ";"
                    + simulatorFinancesOfPerson.getScore());
            HelpLabel helpLabel = new HelpLabel(label);
            if (this.addTheResultsToOutput(input, simulatorLifeOfPerson, indexOfMonth, helpLabel)) {
                output.addResults(helpLabel.getLabel(), simulatorFinancesOfPerson);
            }
        }
        outputResults.setFrom(label, simulatorFinancesOfPerson);
        output.getResultsList().add(outputResults);
        return;
    }

    public boolean addTheResultsToOutput(Input input, SimulatorLifeOfPerson simulatorLifeOfPerson, int indexOfMonth, HelpLabel helpLabel) {
        if (simulatorLifeOfPerson != null) {
            if (input.getExpectedResults().isAgeInScope(simulatorLifeOfPerson.getAgeInYears())) {
                if (simulatorLifeOfPerson.hasAnniversaryInMonth()) {
                    helpLabel.add("AtAge" + simulatorLifeOfPerson.getAgeInYears());
                    return true;
                }
            }
            List<String> events = simulatorLifeOfPerson.getEventsThatHaveOccurredInMonth();
            for (String event: events) {
                if (input.getExpectedResults().isEventInScope(event)) {
                    if (simulatorLifeOfPerson.hasAnniversaryInMonth()) {
                        helpLabel.add("AtEvent" + event);
                        return true;
                    }
                }
            }
            if (input.getExpectedResults().isMonthsFromNowInScope(indexOfMonth)) {
                helpLabel.add("AtMonthsFromNow" + indexOfMonth);
                return true;
            }
        }
        return false;
    }

    public double getReturnOnEquity(Input input, Parameters parameters, OutputResults outputResults) {
        double returnOnEquity = 0.;
        //step1: calculate return
        double r = 0.;
        r = outputResults.getScore() - this.getOperationalExpenses(input, parameters);
        //step2: calculate equity
        double e = 0.;
        e = Help.toEuroAmount(BigDecimal.valueOf(input.getProject().getAmountCredit() * 0.15)).doubleValue();
        //step3: merge
        if (Math.abs(e) > 0.00000001) {
            returnOnEquity = r  /e - 1.;
        }
        else {
            returnOnEquity = 99999999.99;
        }
        return returnOnEquity;
    }

    public double getOperationalExpenses(Input input, Parameters parameters) {
        double operationalExpenses = 0.;
        operationalExpenses = Help.toEuroAmount(BigDecimal.valueOf(input.getProject().getAmountCredit() * 0.001)).doubleValue();
        return operationalExpenses;
    }

}