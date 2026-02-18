package com.ing.be.mortgages.v2.calculators.morecomplex;

import com.ing.be.mortgages.v2.calculators.morecomplex.model.*;
import com.ing.be.mortgages.v2.utils.Utils;
import lombok.Data;

import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.Locale;

@Data
public class SimulatorFinancesOfPerson {

    private List<SimulatorProduct> productList; //this variable can CHANGE in each period of a simulation
    private List<SimulatorIncome> incomeList; //this variable can CHANGE in each period of a simulation
    private double incomeProfession; //this variable can CHANGE in each period of a simulation
    private double incomeOther; //this variable can CHANGE in each period of a simulation
    private SimulatorCostToLive costToLive; //this variable can CHANGE in each period of a simulation
    private double costOfInterest; //this variable can CHANGE in each period of a simulation
    private double costOfLiabilitiesThatCannotBeCarriedOver; //this variable can CHANGE in each period of a simulation
    private double costOfLiabilitiesThatCanBeCarriedOver; //this variable can CHANGE in each period of a simulation
    private double incomeAvailable; //this variable can CHANGE in each period of a simulation
    private double fractionCurrent; //this variable can CHANGE in each period of a simulation
    private double fractionSavings; //this variable can CHANGE in each period of a simulation
    private double fractionInvestment; //this variable can CHANGE in each period of a simulation
    private double incomeThatWasPutInCurrent; //this variable can CHANGE in each period of a simulation
    private double incomeThatWasPutInSavings; //this variable can CHANGE in each period of a simulation
    private double incomeThatWasPutInInvestment; //this variable can CHANGE in each period of a simulation
    private double groupInsuranceEmployer; //this variable can CHANGE in each period of a simulation
    private double incomeProfessionTotal; //this variable can CHANGE in each period of a simulation
    private double incomeOtherTotal; //this variable can CHANGE in each period of a simulation
    private double costToLiveTotal; //this variable can CHANGE in each period of a simulation
    private double incomeAvailableTotal; //this variable can CHANGE in each period of a simulation
    private double incomeThatWasPutInCurrentTotal; //this variable can CHANGE in each period of a simulation
    private double incomeThatWasPutInSavingsTotal; //this variable can CHANGE in each period of a simulation
    private double incomeThatWasPutInInvestmentTotal; //this variable can CHANGE in each period of a simulation
    private double groupInsuranceEmployerTotal; //this variable can CHANGE in each period of a simulation
    private double liabilities; //this variable can CHANGE in each period of a simulation
    private double score; //this variable can CHANGE in each period of a simulation
    private double currentAccountLiabilityRatePerYear; //this variable can CHANGE in each period of a simulation
    private double discountRatePerMonth; //this variable is the SAME for all periods of a simulation

    public SimulatorFinancesOfPerson() {
        this.productList = new ArrayList<>();
        this.incomeList = new ArrayList<>();
        //this.incomeProfession = null;
        //this.incomeOther = null;
        this.costToLive = new SimulatorCostToLive();
        //this.costOfInterest = null;
        //this.costOfLiabilitiesThatCannotBeCarriedOver = null;
        //this.costOfLiabilitiesThatCanBeCarriedOver = null;
        //this.incomeAvailable = null;
        //this.fractionCurrent = null;
        //this.fractionSavings = null;
        //this.fractionInvestment = null;
        //this.incomeThatWasPutInCurrent = null;
        //this.incomeThatWasPutInSavings = null;
        //this.incomeThatWasPutInInvestment = null;
        //this.groupInsuranceEmployer = null;
        //this.incomeProfessionTotal = null;
        //this.incomeOtherTotal = null;
        //this.costToLiveTotal = null;
        //this.incomeAvailableTotal = null;
        //this.incomeThatWasPutInCurrentTotal = null;
        //this.incomeThatWasPutInSavingsTotal = null;
        //this.incomeThatWasPutInInvestmentTotal = null;
        //this.groupInsuranceEmployerTotal = null;
        //this.liabilities = null;
        //this.score = null;
        //this.currentAccountLiabilityRatePerYear = null;
        //this.discountRatePerMonth = null;
    }

    public void initializeAcquired(Input input, Parameters parameters) {
        this.initializeOther(parameters);
        this.initializeProductsDummy(parameters, null);
        this.initializeIncomesAcquired(input, parameters);
        this.initializeCostToLiveAcquired(input, parameters);
    }

    public void initialize(Input input, Parameters parameters, OutputResults outputResultsAcquired) {
        this.initializeOther(parameters);
        this.initializeProductsDummy(parameters, outputResultsAcquired);
        this.initializeProductsAtING(input, parameters);
        this.initializeProductsElsewhere(input, parameters);
        this.initializeIncomes(input, parameters);
        this.initializeCostToLive(parameters);
    }

    public void initializeOther(Parameters parameters) {
        this.currentAccountLiabilityRatePerYear = Utils.toUsableDouble(parameters.getCurrentAccountLiabilityRatePerYear(), 0.);
        this.discountRatePerMonth = Utils.toUsableDouble(Utils.yearToMonth(parameters.getDiscountRatePerYear()), 0.);
    }

    public void initializeProductsDummy(Parameters parameters, OutputResults outputResultsAcquired) {
        String name = "";
        double balance = 0.;
        int numberOfHolders = 1;
        ParametersProduct parametersProduct;
        String group = "";
        double weight = 0.;
        double ratePerYear = 0.;
        double growthPerYear = 0.;
        int maximumGrowthTime = 0;
        String maximumGrowthEvent = "";
        double transferRatePerYear = 0.;
        double feePerYear = 0.;
        //----------------- ING CURRENT ACCOUNT -----------------
        //step1: get input fields
        name = "ING Current Account";
        balance = 0.;
        numberOfHolders = 1;
        parametersProduct = parameters.searchProductAtINGUsingName(name);
        group = "";
        weight = 0.;
        ratePerYear = 0.;
        growthPerYear = 0.;
        maximumGrowthTime = 0;
        maximumGrowthEvent = "";
        transferRatePerYear = 0.;
        feePerYear = 0.;
        if (parametersProduct != null) {
            group = Utils.toUsableString(parametersProduct.getGroup(), "");
            weight = Utils.toUsableDouble(parametersProduct.getWeight(), 0.);
            ratePerYear = Utils.toUsableDouble(parametersProduct.getRatePerYear(), 0.);
            growthPerYear = Utils.toUsableDouble(parametersProduct.getGrowthPerYear(), 0.);
            maximumGrowthTime = Utils.toUsableInteger(parametersProduct.getMaximumGrowthTime(), 0);
            maximumGrowthEvent = Utils.toUsableString(parametersProduct.getMaximumGrowthEvent(), "");
            transferRatePerYear = Utils.toUsableDouble(parametersProduct.getTransferRatePerYear(), 0.);
            feePerYear = Utils.toUsableDouble(parametersProduct.getFeePerYear(), 0.);
        }
        //step2: create and add product
        SimulatorProduct simulatorProductCurrentAccount = new SimulatorProduct();
        simulatorProductCurrentAccount.initializeAssetAndLiability(name, Utils.toEuroAmount(balance / (double) numberOfHolders), Utils.yearToMonth(transferRatePerYear), Utils.toEuroAmount(feePerYear / 12.), 0, Utils.yearToMonth(ratePerYear), Utils.yearToMonth(growthPerYear), maximumGrowthTime, maximumGrowthEvent, "PERPETUAL", Utils.yearToMonth(this.currentAccountLiabilityRatePerYear), 99999);
        this.productList.add(simulatorProductCurrentAccount);
        //----------------- ING SAVINGS ACCOUNT -----------------
        //step1: get input fields
        name = "ING Savings Account";
        balance = 0.;
        numberOfHolders = 1;
        parametersProduct = parameters.searchProductAtINGUsingName(name);
        group = "";
        weight = 0.;
        ratePerYear = 0.;
        growthPerYear = 0.;
        maximumGrowthTime = 0;
        maximumGrowthEvent = "";
        transferRatePerYear = 0.;
        feePerYear = 0.;
        if (parametersProduct != null) {
            group = Utils.toUsableString(parametersProduct.getGroup(), "");
            weight = Utils.toUsableDouble(parametersProduct.getWeight(), 0.);
            ratePerYear = Utils.toUsableDouble(parametersProduct.getRatePerYear(), 0.);
            growthPerYear = Utils.toUsableDouble(parametersProduct.getGrowthPerYear(), 0.);
            maximumGrowthTime = Utils.toUsableInteger(parametersProduct.getMaximumGrowthTime(), 0);
            maximumGrowthEvent = Utils.toUsableString(parametersProduct.getMaximumGrowthEvent(), "");
            transferRatePerYear = Utils.toUsableDouble(parametersProduct.getTransferRatePerYear(), 0.);
            feePerYear = Utils.toUsableDouble(parametersProduct.getFeePerYear(), 0.);
        }
        //step2: create and add product
        SimulatorProduct simulatorProductSavingsAccount = new SimulatorProduct();
        simulatorProductSavingsAccount.initializeAsset(name, Utils.toEuroAmount(balance / (double) numberOfHolders), Utils.yearToMonth(transferRatePerYear), Utils.toEuroAmount(feePerYear / 12.), 0,  Utils.yearToMonth(ratePerYear), Utils.yearToMonth(growthPerYear), maximumGrowthTime, maximumGrowthEvent);
        this.productList.add(simulatorProductSavingsAccount);
        //----------------- ING INVESTMENT ACCOUNT -----------------
        //step1: get input fields
        name = "ING Investment";
        balance = 0.;
        numberOfHolders = 1;
        parametersProduct = parameters.searchProductAtINGUsingName(name);
        group = "";
        weight = 0.;
        ratePerYear = 0.;
        growthPerYear = 0.;
        maximumGrowthTime = 0;
        maximumGrowthEvent = "";
        transferRatePerYear = 0.;
        feePerYear = 0.;
        if (parametersProduct != null) {
            group = Utils.toUsableString(parametersProduct.getGroup(), "");
            weight = Utils.toUsableDouble(parametersProduct.getWeight(), 0.);
            ratePerYear = Utils.toUsableDouble(parametersProduct.getRatePerYear(), 0.);
            growthPerYear = Utils.toUsableDouble(parametersProduct.getGrowthPerYear(), 0.);
            maximumGrowthTime = Utils.toUsableInteger(parametersProduct.getMaximumGrowthTime(), 0);
            maximumGrowthEvent = Utils.toUsableString(parametersProduct.getMaximumGrowthEvent(), "");
            transferRatePerYear = Utils.toUsableDouble(parametersProduct.getTransferRatePerYear(), 0.);
            feePerYear = Utils.toUsableDouble(parametersProduct.getFeePerYear(), 0.);
        }
        //step2: create and add product
        SimulatorProduct simulatorProductInvestment = new SimulatorProduct();
        simulatorProductInvestment.initializeAsset(name, Utils.toEuroAmount(balance / (double) numberOfHolders), Utils.yearToMonth(transferRatePerYear), Utils.toEuroAmount(feePerYear / 12.), 0,  Utils.yearToMonth(ratePerYear), Utils.yearToMonth(growthPerYear), maximumGrowthTime, maximumGrowthEvent);
        this.productList.add(simulatorProductInvestment);
        //----------------- GROUP INSURANCE EMPLOYER -----------------
        //step1: get input fields
        name = "Group Insurance Employer";
        if (outputResultsAcquired != null) {
            balance = Utils.toUsableDouble(outputResultsAcquired.getTotalBalanceOfGroupInsurancesEmployer(), 0.);
        }
        else {
            balance = 0.;
        }
        numberOfHolders = 1;
        parametersProduct = parameters.searchProductElsewhereUsingName(name);
        group = "";
        weight = 0.;
        ratePerYear = 0.;
        growthPerYear = 0.;
        maximumGrowthTime = 0;
        maximumGrowthEvent = "";
        transferRatePerYear = 0.;
        feePerYear = 0.;
        if (parametersProduct != null) {
            group = Utils.toUsableString(parametersProduct.getGroup(), "");
            weight = Utils.toUsableDouble(parametersProduct.getWeight(), 0.);
            ratePerYear = Utils.toUsableDouble(parametersProduct.getRatePerYear(), 0.);
            growthPerYear = Utils.toUsableDouble(parametersProduct.getGrowthPerYear(), 0.);
            maximumGrowthTime = Utils.toUsableInteger(parametersProduct.getMaximumGrowthTime(), 0);
            maximumGrowthEvent = Utils.toUsableString(parametersProduct.getMaximumGrowthEvent(), "");
            transferRatePerYear = Utils.toUsableDouble(parametersProduct.getTransferRatePerYear(), 0.);
            feePerYear = Utils.toUsableDouble(parametersProduct.getFeePerYear(), 0.);
        }
        //step2: create and add product
        SimulatorProduct simulatorProductGroupInsuranceEmployer = new SimulatorProduct();
        simulatorProductGroupInsuranceEmployer.initializeAsset(name, Utils.toEuroAmount(balance / (double) numberOfHolders), Utils.yearToMonth(transferRatePerYear), Utils.toEuroAmount(feePerYear / 12.), 0,  Utils.yearToMonth(ratePerYear), Utils.yearToMonth(growthPerYear), maximumGrowthTime, maximumGrowthEvent);
        this.productList.add(simulatorProductGroupInsuranceEmployer);
        //----------------------------------
        this.mergeProducts("redit");
    }

    public void initializeProductsAtING(Input input, Parameters parameters) {
        for (InputProduct inputProduct : input.getProductAtINGList()) {
            //step1: get input fields
            String name = Utils.toUsableString(inputProduct.getName(), "");
            double balance = Utils.toEuroAmount(Utils.toUsableDouble(inputProduct.getBalance(), 0.));
            int numberOfHolders = Utils.toUsableInteger(inputProduct.getNumberOfHolders(), 1);
            double assetRatePerYear = Utils.toUsableDouble(inputProduct.getAssetRatePerYear(), 99999.99); //if not there, value will be 99999.99
            String liabilityType = Utils.toUsableString(inputProduct.getLiabilityType(), "Constant");
            double liabilityRatePerYear = Utils.toUsableDouble(inputProduct.getLiabilityRatePerYear(), 0.02);
            int liabilityRemainingMaturityInMonths = Utils.toUsableInteger(inputProduct.getLiabilityRemainingMaturityInMonths(), 180);
            ParametersProduct parametersProduct = parameters.searchProductAtINGUsingName(name);
            String group = "";
            double weight = 0.;
            //double ratePerYear = 0.; //the rate per year should be in the product itself
            double growthPerYear = 0.;
            int maximumGrowthTime = 0;
            String maximumGrowthEvent = "";
            double transferRatePerYear = 0.;
            double feePerYear = 0.;
            if (parametersProduct != null) {
                group = Utils.toUsableString(parametersProduct.getGroup(), "");
                weight = Utils.toUsableDouble(parametersProduct.getWeight(), 0.);
                if (Math.abs(assetRatePerYear - 99999.99) < 0.0000001) assetRatePerYear = Utils.toUsableDouble(parametersProduct.getRatePerYear(), 0.);
                growthPerYear = Utils.toUsableDouble(parametersProduct.getGrowthPerYear(), 0.);
                maximumGrowthTime = Utils.toUsableInteger(parametersProduct.getMaximumGrowthTime(), 0);
                maximumGrowthEvent = Utils.toUsableString(parametersProduct.getMaximumGrowthEvent(), "");
                transferRatePerYear = Utils.toUsableDouble(parametersProduct.getTransferRatePerYear(), 0.);
                feePerYear = Utils.toUsableDouble(parametersProduct.getFeePerYear(), 0.);
            }
            //step2: create and add product
            SimulatorProduct simulatorProduct = new SimulatorProduct();
            if (Utils.isAsset(name)) {
                simulatorProduct.initializeAsset(name, Utils.toEuroAmount(balance / (double) numberOfHolders), Utils.yearToMonth(transferRatePerYear), Utils.toEuroAmount(feePerYear / 12.), 0, Utils.yearToMonth(assetRatePerYear), Utils.yearToMonth(growthPerYear), maximumGrowthTime, maximumGrowthEvent);
                this.productList.add(simulatorProduct);
            }
            else if (Utils.isLiability(name)) {
                simulatorProduct.initializeLiability(name, Utils.toEuroAmount(balance / (double) numberOfHolders), Utils.yearToMonth(transferRatePerYear), Utils.toEuroAmount(feePerYear / 12.), 0, liabilityType, Utils.yearToMonth(liabilityRatePerYear), liabilityRemainingMaturityInMonths);
                this.productList.add(simulatorProduct);
            }
        }
        this.mergeProducts("redit");
    }

    public void initializeProductsElsewhere(Input input, Parameters parameters) {
        for (InputProduct inputProduct : input.getProductElsewhereList()) {
            //step1: get input fields
            String name = Utils.toUsableString(inputProduct.getName(), "");
            double balance = Utils.toEuroAmount(Utils.toUsableDouble(inputProduct.getBalance(), 0.));
            int numberOfHolders = Utils.toUsableInteger(inputProduct.getNumberOfHolders(), 1);
            double assetRatePerYear = Utils.toUsableDouble(inputProduct.getAssetRatePerYear(), 99999.99); //if not there, value will be 99999.99
            String liabilityType = Utils.toUsableString(inputProduct.getLiabilityType(), "Constant");
            double liabilityRatePerYear = Utils.toUsableDouble(inputProduct.getLiabilityRatePerYear(), 0.02);
            int liabilityRemainingMaturityInMonths = Utils.toUsableInteger(inputProduct.getLiabilityRemainingMaturityInMonths(), 180);
            ParametersProduct parametersProduct = parameters.searchProductElsewhereUsingName(name);
            String group = "";
            double weight = 0.;
            //double ratePerYear = 0.; //the rate per year should be in the product itself
            double growthPerYear = 0.;
            int maximumGrowthTime = 0;
            String maximumGrowthEvent = "";
            double transferRatePerYear = 0.;
            double feePerYear = 0.;
            if (parametersProduct != null) {
                group = Utils.toUsableString(parametersProduct.getGroup(), "");
                weight = Utils.toUsableDouble(parametersProduct.getWeight(), 0.);
                if (Math.abs(assetRatePerYear - 99999.99) < 0.0000001) assetRatePerYear = Utils.toUsableDouble(parametersProduct.getRatePerYear(), 0.);
                growthPerYear = Utils.toUsableDouble(parametersProduct.getGrowthPerYear(), 0.);
                maximumGrowthTime = Utils.toUsableInteger(parametersProduct.getMaximumGrowthTime(), 0);
                maximumGrowthEvent = Utils.toUsableString(parametersProduct.getMaximumGrowthEvent(), "");
                transferRatePerYear = Utils.toUsableDouble(parametersProduct.getTransferRatePerYear(), 0.);
                feePerYear = Utils.toUsableDouble(parametersProduct.getFeePerYear(), 0.);
            }
            //step2: create and add product
            SimulatorProduct simulatorProduct = new SimulatorProduct();
            if (Utils.isAsset(name)) {
                simulatorProduct.initializeAsset(name, Utils.toEuroAmount(balance / (double) numberOfHolders), Utils.yearToMonth(transferRatePerYear), Utils.toEuroAmount(feePerYear / 12.), 0, Utils.yearToMonth(assetRatePerYear), Utils.yearToMonth(growthPerYear), maximumGrowthTime, maximumGrowthEvent);
                this.productList.add(simulatorProduct);
            }
            else if (Utils.isLiability(name)) {
                simulatorProduct.initializeLiability(name, Utils.toEuroAmount(balance / (double) numberOfHolders), Utils.yearToMonth(transferRatePerYear), Utils.toEuroAmount(feePerYear / 12.),0, liabilityType, Utils.yearToMonth(liabilityRatePerYear), liabilityRemainingMaturityInMonths);
                this.productList.add(simulatorProduct);
            }
        }
        this.mergeProducts("redit");
    }

    public void initializeIncomes(Input input, Parameters parameters) {
        double growthPerYearAfterRetirement = Utils.toUsableDouble(parameters.getIncomeRetirementGrowthPerYear(), 0.);
        double growthPerMonthAfterRetirement = Utils.yearToMonth(growthPerYearAfterRetirement);
        double incomeRetirementFraction = Utils.toUsableDouble(parameters.getIncomeRetirementFraction(), 0.);
        for (InputIncome inputIncome : input.getIncomeList()) {
            SimulatorIncome simulatorIncome = new SimulatorIncome();
            //step1: weigh the amount
            String type = Utils.toUsableString(inputIncome.getType(), "");
            ParametersIncome parametersIncome = parameters.searchIncomeUsingName(type);
            double weight = 0.;
            int typeOfEuro = 1;
            if (parametersIncome != null) {
                weight = Utils.toUsableDouble(parametersIncome.getWeight(), 0.);
                typeOfEuro = Utils.toUsableInteger(parametersIncome.getTypeOfEuro(), 0);
            }
            double amount = Utils.toEuroAmount(Utils.toUsableDouble(inputIncome.getAmount(), 0.));
            double amountWeighted = Utils.toWeightedIncomeAmount(amount, weight, typeOfEuro);
            //step2: create income
            if (inputIncome.isProfessional()) {
                String profession = Utils.toUsableString(inputIncome.getProfession(), "");
                ParametersProfession parametersProfession = parameters.searchProfessionUsingName(profession);
                if (parametersProfession != null) {
                    double growthPerYear = Utils.toUsableDouble(parametersProfession.getIncomeGrowthPerYear(), 0.);
                    double incomeWhenRetired = Utils.toUsableDouble(parametersProfession.getIncomeWhenRetired(), 0.);
                    double groupInsuranceEmployerFraction = Utils.toUsableDouble(parametersProfession.getGroupInsuranceEmployerFraction(), 0.);
                    simulatorIncome.initialize(type, amountWeighted, Utils.yearToMonth(growthPerYear), growthPerMonthAfterRetirement, incomeRetirementFraction, incomeWhenRetired, groupInsuranceEmployerFraction);
                }

            }
            else {
                double growthPerYear = Utils.toUsableDouble(parameters.getIncomeOtherGrowthPerYear(), 0.);
                simulatorIncome.initialize(type, amountWeighted, Utils.yearToMonth(growthPerYear), Utils.yearToMonth(growthPerYear), 1., 0., 0.);
            }
            this.incomeList.add(simulatorIncome);
        }
    }

    public void initializeIncomesAcquired(Input input, Parameters parameters) {
        Date dateOfBirth = input.getPersonalia().getDatOfBirth();
        int ageInMonths = Utils.calculateAgeInMonthsAt(dateOfBirth, Utils.getDateOfToday());
        int ageOfStart = Utils.toUsableInteger(parameters.getAgeOfStart(), 0);
        this.initializeIncomes(input, parameters);
        //go back in time
        for (SimulatorIncome simulatorIncome : this.incomeList) {
            double amount = simulatorIncome.getAmount();
            double growthPerMonth = simulatorIncome.getGrowthPerMonth();
            for (int indexOfMonth = 1; indexOfMonth <= ageInMonths - ageOfStart * 12; indexOfMonth++) {
                if (amount > 0.0000001) {
                    amount = amount / (1. + growthPerMonth);
                    amount = Utils.toEuroAmount(amount);
                }
            }
            simulatorIncome.setAmount(amount);
        }
    }

    public void initializeCostToLive(Parameters parameters) {
        costToLive.initialize(parameters);
    }

    public void initializeCostToLiveAcquired(Input input, Parameters parameters) {
        costToLive.initializeAcquired(input, parameters);
    }

    public void moveToNextMonth(int indexOfMonth, String definitionOfScore, SimulatorLifeOfPerson simulatorLifeOfPerson, boolean doIncomeUpdate, Parameters parameters) {
        double reductionToDo = 0.;
        double reductionDone = 0.;
        //step1: calculate professional and other income
        if (doIncomeUpdate) {
            for (SimulatorIncome income :  this.incomeList) {
                income.moveToNextMonth(simulatorLifeOfPerson);
            }
        }
        this.incomeProfession = this.calculateIncomeProfessional();
        this.groupInsuranceEmployer = this.calculateGroupInsuranceEmployer(simulatorLifeOfPerson);
        this.incomeOther = this.calculateIncomeOther();
        this.incomeProfessionTotal = this.incomeProfessionTotal + this.incomeProfession;
        this.groupInsuranceEmployerTotal = this.groupInsuranceEmployerTotal + this.groupInsuranceEmployer;
        this.incomeOtherTotal = this.incomeOtherTotal + this.incomeOther;
        //step2a: calculate cost-to-live
        this.costToLive.moveToNextMonth(this.incomeProfession + this.incomeOther, simulatorLifeOfPerson, doIncomeUpdate);
        this.costToLiveTotal = costToLiveTotal + this.costToLive.getAmount();
        //step2b: calculate cost of liabilities
        this.costOfInterest = 0.;
        this.costOfLiabilitiesThatCannotBeCarriedOver = 0.;
        this.costOfLiabilitiesThatCanBeCarriedOver = 0.;
        for (SimulatorProduct simulatorProduct : this.productList) {
            if (simulatorProduct.hasBalanceNegative()) {
                HelpResultsLiability helpResultsLiability = simulatorProduct.moveToNextMonthLiability(simulatorLifeOfPerson);
                costOfInterest += helpResultsLiability.getCostOfInterest();
                costOfLiabilitiesThatCannotBeCarriedOver += helpResultsLiability.getCostOfLiabilitiesThatCannotBeCarriedOver();
                costOfLiabilitiesThatCanBeCarriedOver += helpResultsLiability.getCostOfLiabilitiesThatCanBeCarriedOver();
            }
        }
        //step3: calculate available income
        this.incomeAvailable = (this.incomeProfession + this.incomeOther);
        //step4a: subtract cost that cannot be carried over, from income
        reductionToDo = 0.;
        reductionDone = 0.;
        if (this.incomeAvailable >= costToLive.getAmount() - 0.000001) {
            this.incomeAvailable = this.incomeAvailable - costToLive.getAmount();
        }
        else {
            reductionToDo = reductionToDo + (costToLive.getAmount() - this.incomeAvailable);
            this.incomeAvailable = 0.;
        }
        if (this.costOfLiabilitiesThatCannotBeCarriedOver > 0.000001) {
            if (this.incomeAvailable >= this.costOfLiabilitiesThatCannotBeCarriedOver - 0.000001) {
                this.incomeAvailable = this.incomeAvailable - this.costOfLiabilitiesThatCannotBeCarriedOver;
            }
            else {
                reductionToDo = reductionToDo + (this.costOfLiabilitiesThatCannotBeCarriedOver - this.incomeAvailable);
                this.incomeAvailable = 0.;                
            }
        }
        //step4b: subtract cost that cannot be carried over, from assets, and go negative on current account if needed
        if (reductionToDo > 0.000001) {
            reductionDone = this.reduceBalanceOfAssets(reductionToDo, reductionDone, true);
        }
        //step5a: subtract cost that can be carried over, from income
        reductionToDo = 0.;
        reductionDone = 0.;
        if (this.costOfLiabilitiesThatCanBeCarriedOver > 0.000001) {
            if (this.incomeAvailable >= this.costOfLiabilitiesThatCanBeCarriedOver - 0.000001) {
                reductionToDo = 0.;
                reductionDone = this.costOfLiabilitiesThatCanBeCarriedOver;
                this.incomeAvailable = this.incomeAvailable - this.costOfLiabilitiesThatCanBeCarriedOver;
            } else {
                reductionToDo = this.costOfLiabilitiesThatCanBeCarriedOver - this.incomeAvailable;
                reductionDone = this.incomeAvailable;
                this.incomeAvailable = 0.;
            }
        }
        //step5b: subtract cost that can be carried over, from assets, but do NOT go negative on current account as the cost CAN be carried over
        if (reductionToDo > 0.000001) {
            reductionDone = this.reduceBalanceOfAssets(reductionToDo, reductionDone, false);
        }
        //step5c: adjust the balance of the perpetuals
        if (reductionDone > 0.000001) {
            this.removeBalanceOfPerpetuals(reductionDone);
        }
        //step6: do bookkeeping
        this.incomeAvailableTotal = this.incomeAvailableTotal + this.incomeAvailable;
        //step7: split available income
        this.incomeThatWasPutInCurrent = 0.;
        this.incomeThatWasPutInSavings = 0.;
        this.incomeThatWasPutInInvestment = 0.;
        if (this.incomeAvailable > 0.000001) {
            this.calculateProfile(this.incomeProfession + this.incomeOther, simulatorLifeOfPerson, parameters);
            this.incomeThatWasPutInSavings = Utils.toEuroAmount(Math.max(Utils.toEuroAmount(this.incomeAvailable * this.fractionSavings), 0.));
            this.incomeThatWasPutInInvestment = Utils.toEuroAmount(Math.max(Utils.toEuroAmount(this.incomeAvailable * this.fractionInvestment), 0.));
            this.incomeThatWasPutInCurrent = this.incomeAvailable - this.incomeThatWasPutInSavings - this.incomeThatWasPutInInvestment; //make sure that the sum is correct
        }
        if (simulatorLifeOfPerson.hasRetiredForHowManyYears() == 0) {
            this.incomeThatWasPutInSavings = this.incomeThatWasPutInSavings + this.calculateTotalBalanceOfGroupInsurancesEmployer();
            for (SimulatorProduct product : this.productList) {
                if (product.getName().equalsIgnoreCase("GROUP INSURANCE EMPLOYER")) {
                    product.setBalance(0.);
                }
            }
        }
        //step8: update products
        for (SimulatorProduct product : this.productList) {
            if (product.getName().equalsIgnoreCase("ING CURRENT ACCOUNT")) {
                product.moveToNextMonthAsset(simulatorLifeOfPerson, this.incomeThatWasPutInCurrent, true);
            }
            else if (product.getName().equalsIgnoreCase("ING SAVINGS ACCOUNT")) {
                product.moveToNextMonthAsset(simulatorLifeOfPerson, this.incomeThatWasPutInSavings, false);
            }
            else if (product.getName().equalsIgnoreCase("ING INVESTMENT")) {
                product.moveToNextMonthAsset(simulatorLifeOfPerson, this.incomeThatWasPutInInvestment, false);
            }
            else if (product.getName().equalsIgnoreCase("GROUP INSURANCE EMPLOYER")) {
                product.moveToNextMonthAsset(simulatorLifeOfPerson, this.groupInsuranceEmployer, true); //XXXXXX is the "true" correct?
            }
            else {
                product.moveToNextMonthAsset(simulatorLifeOfPerson, 0., false);
            }
        }
        //step9: calculate statistics of the month
        this.score = this.calculatePresentValue(this.score, indexOfMonth, definitionOfScore);
    }

    public double calculatePresentValue(double score, int indexOfMonth, String definitionOfScore) {
        double sum = 0.;
        double discountFactor = 1. / Math.pow((1. + this.discountRatePerMonth), (double) indexOfMonth);
        for (SimulatorProduct product : this.productList) {
            //Remark from Jan Adem: The term asset and liability in the variable names is from the viewpoint of the person! From the viewpoint of ING, of course, things are the other way around.
            if (product.isAsset()) { //GroupInsurancesEmployer is not an asset
                if (definitionOfScore.equalsIgnoreCase("SumOfPotentialProfit")) {
                    double margin = product.getTransferRatePerMonth() - product.getIfAssetRatePerMonth();
                    sum = sum + product.getBalance() * margin * discountFactor;
                    sum = sum + product.getFeePerMonth() * discountFactor; //TODO if desired, you could let the fee grow in time
                    }
                else {
                    sum = sum + product.getBalance() * discountFactor;
                }
            }
            if (product.isLiability()) {
                if (definitionOfScore.equalsIgnoreCase("SumOfPotentialProfit")) {
                    double margin = product.getIfLiabilityRatePerMonth() - product.getTransferRatePerMonth();
                    sum = sum + Math.abs(product.getBalance()) * margin * discountFactor;
                    sum = sum + product.getFeePerMonth() * discountFactor; //TODO if desired, you could let the fee grow in time
                }
                else {
                    sum = sum + product.getBalance() * discountFactor;
                }
            }
        }
        if (definitionOfScore.equalsIgnoreCase("SumOfPotentialProfit")) {
            return score + Utils.toEuroAmount(sum);
        }
        else {
            return Utils.toEuroAmount(sum);
        }
    }

    public double calculateTotalBalanceOfAssets() {
        double sum = 0.;
        for (SimulatorProduct product : this.productList) {
            if (product.isAsset()) { //GroupInsurancesEmployer is not an asset
                sum = sum + product.getBalance();
            }
        }
        return Utils.toEuroAmount(sum);
    }

    public double calculateTotalBalanceOfCurrentAccounts() {
        double sum = 0.;
        for (SimulatorProduct product : this.productList) {
            if (product.isCurrentAccount()) { //GroupInsurancesEmployer is not an asset
                sum = sum + product.getBalance();
            }
        }
        return Utils.toEuroAmount(sum);
    }

    public double calculateTotalBalanceOfSavingsAccounts() {
        double sum = 0.;
        for (SimulatorProduct product : this.productList) {
            if (product.isSavingsAccount()) { //GroupInsurancesEmployer is not an asset
                sum = sum + product.getBalance();
            }
        }
        return Utils.toEuroAmount(sum);
    }

    public double calculateTotalBalanceOfInvestments() {
        double sum = 0.;
        for (SimulatorProduct product : this.productList) {
            if (product.isInvestment()) { //GroupInsurancesEmployer is not an asset
                sum = sum + product.getBalance();
            }
        }
        return Utils.toEuroAmount(sum);
    }

    public double calculateTotalBalanceOfLiabilities() {
        double sum = 0.;
        for (SimulatorProduct product : this.productList) {
            if (product.isLiability()) {
                sum = sum + product.getBalance();
            }
        }
        return Utils.toEuroAmount(sum);
    }

    public double calculateTotalBalanceOfProductsWithNegativeBalance() {
        double sum = 0.;
        for (SimulatorProduct product : this.productList) {
            if (product.hasBalanceNegative()) {
                sum = sum + product.getBalance();
            }
        }
        return Utils.toEuroAmount(sum);
    }

    public double calculateTotalBalanceOfProductsWithPositiveBalance() {
        double sum = 0.;
        for (SimulatorProduct product : this.productList) {
            if (product.hasBalancePositive()) {
                sum = sum + product.getBalance();
            }
        }
        return Utils.toEuroAmount(sum);
    }

    public double calculateTotalBalanceOfGroupInsurancesEmployer() {
        double sum = 0.;
        for (SimulatorProduct product : this.productList) {
            if (product.isGroupInsuranceEmployer()) {
                sum = sum + product.getBalance();
            }
        }
        return Utils.toEuroAmount(sum);
    }

    public double calculateIncomeProfessional() {
        double sum = 0.;
        for (SimulatorIncome income : this.incomeList) {
            if (income.isProfessional()) {
                sum = sum + income.getAmount();
            }
        }
        return Utils.toEuroAmount(sum);
    }

    public double calculateIncomeOther() {
        double sum = 0.;
        for (SimulatorIncome income : this.incomeList) {
            if (!income.isProfessional()) {
                sum = sum + income.getAmount();
            }
        }
        return Utils.toEuroAmount(sum);
    }

    public double calculateGroupInsuranceEmployer(SimulatorLifeOfPerson simulatorLifeOfPerson) {
        double sum = 0.;
        if (!simulatorLifeOfPerson.hasRetired()) {
            for (SimulatorIncome income : this.incomeList) {
                if (income.isProfessional()) {
                    sum = sum + Utils.toEuroAmount(income.getAmount() * income.getGroupInsuranceEmployer());
                }
            }
        }
        return Utils.toEuroAmount(sum);
    }

    public void mergeProducts(String excludeIfConstains) {
        excludeIfConstains = excludeIfConstains.toUpperCase();
        for (int indexOfProduct1 = this.getProductList().size() - 1; indexOfProduct1 > 0; indexOfProduct1--) {
            if (!this.productList.get(indexOfProduct1).getName().toUpperCase(Locale.ENGLISH).contains(excludeIfConstains)) {
                boolean hasBeenFound = false;
                int indexOfProduct2 = indexOfProduct1 - 1;
                while (!hasBeenFound && (indexOfProduct2 >= 0)) {
                    if (this.productList.get(indexOfProduct1).getName().equalsIgnoreCase(this.productList.get(indexOfProduct2).getName())) {
                        hasBeenFound = true;
                    }
                    else {
                        indexOfProduct2 = indexOfProduct2 -1;
                    }
                }
                if (hasBeenFound) {
                    //step1: update fields of the product with lowest index
                    this.productList.get(indexOfProduct2).setBalance(this.productList.get(indexOfProduct1).getBalance() + this.productList.get(indexOfProduct2).getBalance());
                    this.productList.get(indexOfProduct2).setIfAssetRatePerMonth(this.productList.get(indexOfProduct1).getIfAssetRatePerMonth()); //the lowest index is the dummy and has the default rate per month
                    //step2: delete the product with highest index
                    this.productList.remove(indexOfProduct1);
                    //step3: if there, move the products with index higher than highest index
                    //TODO not sure if this is required
                }
            }
        }
    }

    public double reduceBalanceOfAssets(double reduction, double reductionDone, boolean canGoNegativeOnCurrentAccount) {
        reduction = Utils.toEuroAmount(reduction);
        if (reduction < 0.000001) return reductionDone;
        double reductionForOneProduct = 0.;
        //try 1: reduce current accounts, but don't go negative on balance
        for (SimulatorProduct product : this.productList) {
            if (reduction > reductionDone + 0.000001) {
                if (product.isCurrentAccount()) {
                    if (product.hasBalancePositive()) { //there is something to reduce
                        //step1: see how big the reduction can be
                        if (product.getBalance() > (reduction - reductionDone) - 0.000001) {
                            reductionForOneProduct = (reduction - reductionDone);
                        } else {
                            reductionForOneProduct = product.getBalance();
                        }
                        reductionDone = reductionDone + reductionForOneProduct;
                        //do the reduction
                        product.setBalance(Utils.toEuroAmount(product.getBalance() - reductionForOneProduct));
                    }
                }
            }
        }
        //try 2: reduce savings accounts, but don't go negative on balance
        for (SimulatorProduct product : this.productList) {
            if (reduction > reductionDone + 0.000001) {
                if (product.isSavingsAccount()) {
                    if (product.hasBalancePositive()) { //there is something to reduce
                        //step1: see how big the reduction can be
                        if (product.getBalance() > (reduction - reductionDone) - 0.000001) {
                            reductionForOneProduct = (reduction - reductionDone);
                        } else {
                            reductionForOneProduct = product.getBalance();
                        }
                        reductionDone = reductionDone + reductionForOneProduct;
                        //do the reduction
                        product.setBalance(Utils.toEuroAmount(product.getBalance() - reductionForOneProduct));
                    }
                }
            }
        }
        //try 3: reduce investments, but don't go negative on balance
        for (SimulatorProduct product : this.productList) {
            if (reduction > reductionDone + 0.000001) {
                if (product.isInvestment()) {
                    if (product.hasBalancePositive()) { //there is something to reduce
                        //step1: see how big the reduction can be
                        if (product.getBalance() > (reduction - reductionDone) - 0.000001) {
                            reductionForOneProduct = (reduction - reductionDone);
                        } else {
                            reductionForOneProduct = product.getBalance();
                        }
                        reductionDone = reductionDone + reductionForOneProduct;
                        //do the reduction
                        product.setBalance(Utils.toEuroAmount(product.getBalance() - reductionForOneProduct));
                    }
                }
            }
        }
        //try final: go negative on FIRST current account
        if (canGoNegativeOnCurrentAccount) {
            for (SimulatorProduct product : this.productList) {
                if (reduction > reductionDone + 0.000001) {
                    if (product.isCurrentAccount()) {
                        //step1: see how big the reduction can be
                        reductionForOneProduct = (reduction - reductionDone);
                        reductionDone = reductionDone + reductionForOneProduct;
                        //do the reduction
                        product.setBalance(Utils.toEuroAmount(product.getBalance() - reductionForOneProduct));
                        break;
                    }
                }
            }
        }
        return reductionDone;
    }

    public void removeBalanceOfPerpetuals(double reduction) {
        reduction = Utils.toEuroAmount(reduction);
        if (reduction < 0.000001) return;
        double reductionForOneProduct = 0.;
        double reductionDone = 0.;
        //try 1: reduce current accounts, but don't go negative on balance
        for (SimulatorProduct product : this.productList) {
            if (reduction > reductionDone + 0.000001) {
                if (product.isLiabilityPerpetual()) {
                    if (product.hasBalanceNegative()) { //there is something to reduce
                        //step1: see how big the reduction can be
                        if (-product.getBalance() > (reduction - reductionDone) - 0.000001) {
                            reductionForOneProduct = (reduction - reductionDone);
                        } else {
                            reductionForOneProduct = product.getBalance();
                        }
                        reductionDone = reductionDone + reductionForOneProduct;
                        //do the reduction
                        product.setBalance(Utils.toEuroAmount(product.getBalance() + reductionForOneProduct));
                    }
                }
            }
        }
    }

    public void putAmountOnCurrentAccount(double amount) {
        amount = Utils.toEuroAmount(amount);
        if (amount < 0.000001) return;
        for (SimulatorProduct product : this.productList) {
            if (product.isCurrentAccount()) {
                product.setBalance(Utils.toEuroAmount(product.getBalance() - amount));
                break;
            }
        }
    }

    public void putAmountOnSavingsAccount(double amount) {
        amount = Utils.toEuroAmount(amount);
        if (amount < 0.000001) return;
        for (SimulatorProduct product : this.productList) {
            if (product.isSavingsAccount()) {
                product.setBalance(Utils.toEuroAmount(product.getBalance() - amount));
                break;
            }
        }
    }

    public void putAmountOnInvestment(double amount) {
        amount = Utils.toEuroAmount(amount);
        if (amount < 0.000001) return;
        for (SimulatorProduct product : this.productList) {
            if (product.isInvestment()) {
                product.setBalance(Utils.toEuroAmount(product.getBalance() - amount));
                break;
            }
        }
    }

    public void calculateProfile(double totalIncome, SimulatorLifeOfPerson simulatorLifeOfPerson, Parameters parameters) {
        ParametersProfile parametersProfile = parameters.searchProfile(simulatorLifeOfPerson.getAgeInYears(), totalIncome);
        if (parametersProfile != null) {
            this.fractionCurrent = parametersProfile.getFractionCurrent();
            this.fractionSavings = parametersProfile.getFractionSavings();
            this.fractionInvestment = parametersProfile.getFractionInvestment();
        }
        else {
            this.fractionCurrent = 0.;
            this.fractionSavings = 0.;
            this.fractionInvestment = 0.;
        }
    }

    public boolean doesProductExist(String name) {
        for (SimulatorProduct product : this.productList) {
            if (product.getName().equalsIgnoreCase(name)) {
                return true;
            }
        }
        return false;
    }

}