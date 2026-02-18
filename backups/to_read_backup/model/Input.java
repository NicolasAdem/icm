package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.ing.be.mortgages.v2.utils.Utils;
import lombok.Data;

import java.util.*;

@Data
@JsonIgnoreProperties(ignoreUnknown=true) //ignores any unknown properties in JSON input without throwing exception
public class Input {

    @JsonProperty("Personalia")
    private InputPersonalia personalia;
    @JsonProperty("IncomeList")
    private List<InputIncome> incomeList;
    @JsonProperty("ProductAtINGList")
    private List<InputProduct> productAtINGList;
    @JsonProperty("ProductElsewhereList")
    private List<InputProduct> productElsewhereList;
    @JsonProperty("Project")
    private InputProject project;
    @JsonProperty("ExpectedResults")
    private InputExpectedResults expectedResults;

    public Input() {
        //aim: avoid to have null
        this.personalia = new InputPersonalia();
        this.incomeList = new ArrayList<>();
        this.productAtINGList = new ArrayList<>();
        this.productElsewhereList = new ArrayList<>();
        this.project = new InputProject();
        this.expectedResults = new InputExpectedResults();
    }

    public Input deepCopy() {
        Input input = new Input();
        if (this.personalia != null) input.personalia = this.personalia.deepCopy();
        for (InputIncome income: this.incomeList) {
            input.getIncomeList().add(income.deepCopy());
        }
        for (InputProduct product: this.productAtINGList) {
            input.getProductAtINGList().add(product.deepCopy());
        }
        for (InputProduct product: this.productElsewhereList) {
            input.getProductElsewhereList().add(product.deepCopy());
        }
        if (this.project != null) input.project = this.project.deepCopy();
        if (this.expectedResults != null) input.expectedResults = this.expectedResults.deepCopy();
        return input;
    }

    public void makeUsable() {
        if (!this.expectedResults.isUsable()) {
            this.expectedResults.initializeWithDefaults();
        }
    }

    public void checkIfOwnFundsIsSomewhereAndIfNotAddIt() {
        double assetsAtINGUnweighted = 0.;
        double assetsElsewhereUnweighted = 0.;
        double assetsUnweighted = 0.;
        double missing = 0.;
        //step0: get own funds
        double ownFunds = Utils.toUsableDouble(this.project.getAmountOwnFunds(), 0.);
        int numberOfCreditTakers = Utils.toUsableInteger(this.project.getNumberOfCreditTakers(), 1);
        if (ownFunds > 0.000001) {
            ownFunds = ownFunds / (double) numberOfCreditTakers; //very important!
            ownFunds = Utils.toEuroAmount(ownFunds);
            //step1: calculate missing own funds
            for (InputProduct product : this.productAtINGList) {
                double balance = Utils.toUsableDouble(product.getBalance(), 0.);
                int numberOfHolders = Utils.toUsableInteger(product.getNumberOfHolders(), 1);
                if (product.isAsset()) {
                    assetsAtINGUnweighted += Utils.toEuroAmount(balance / (double) numberOfHolders);
                }
            }
            for (InputProduct product : this.productElsewhereList) {
                double balance = Utils.toUsableDouble(product.getBalance(), 0.);
                int numberOfHolders = Utils.toUsableInteger(product.getNumberOfHolders(), 1);
                if (product.isAsset()) {
                    assetsElsewhereUnweighted += Utils.toEuroAmount(balance / (double) numberOfHolders);
                }
            }
            assetsUnweighted = assetsAtINGUnweighted + assetsElsewhereUnweighted;
            missing = - Math.min(assetsUnweighted - ownFunds, 0.);
            //step2: add missing own funds
            if (missing > 0.000001) {
                InputProduct product = new InputProduct();
                product.setName("Savings account");
                product.setBalance(missing);
                product.setNumberOfHolders(1);
                this.productElsewhereList.add(product);
            }
        }
    }

    public void checkIfFutureIncomeThereAndIfSoMoveToProject() {
        Iterator<InputIncome> it = this.incomeList.iterator();
        while (it.hasNext()) {
            InputIncome income = it.next();
            String name = Utils.toUsableString(income.getType(), "");
            if (name.equalsIgnoreCase("RentFuture")) {
                this.project.getIncomeList().add(income.deepCopy());
                it.remove();

            }
        }
    }

    public void checkIfAcquiredIsSomewherendIfNotAddIt(double acquiredAmount, Parameters parameters) {
        double assetsAtINGUnweighted = 0.;
        double assetsElsewhereUnweighted = 0.;
        double assetsUnweighted = 0.;
        double missing = 0.;
        //step0: get acquired
        acquiredAmount = acquiredAmount * Utils.toUsableDouble(parameters.getAcquiredFactor(), 1.);
        acquiredAmount = Utils.toEuroAmount(acquiredAmount);
        if (acquiredAmount > 0.000001) {
            //step1a: calculate missing acquired
            for (InputProduct product : this.productAtINGList) {
                double balance = Utils.toUsableDouble(product.getBalance(), 0.);
                int numberOfHolders = Utils.toUsableInteger(product.getNumberOfHolders(), 1);
                if (product.isAsset()) {
                    assetsAtINGUnweighted += Utils.toEuroAmount(balance / (double) numberOfHolders);
                }
            }
            for (InputProduct product : this.productElsewhereList) {
                double balance = Utils.toUsableDouble(product.getBalance(), 0.);
                int numberOfHolders = Utils.toUsableInteger(product.getNumberOfHolders(), 1);
                if (product.isAsset()) {
                    assetsElsewhereUnweighted += Utils.toEuroAmount(balance / (double) numberOfHolders);
                }
            }
            assetsUnweighted = assetsAtINGUnweighted + assetsElsewhereUnweighted;
            missing = - Math.min(assetsUnweighted - acquiredAmount, 0.);
            //step1b: calculate rent existing
            double rentExisting = 0.;
            for (InputIncome income : this.incomeList) {
                String name = Utils.toUsableString(income.getType(), "");
                if (name.equalsIgnoreCase("RentExisting")) {
                    double amount = Utils.toUsableDouble(income.getAmount(), 0.);
                    ParametersIncome parametersIncome = parameters.searchIncomeUsingName(name);
                    if (income != null) {
                        double weight = Utils.toUsableDouble(parametersIncome.getWeight(), 0.);
                        int typeOfEuro = Utils.toUsableInteger(parametersIncome.getTypeOfEuro(), 0);
                        amount = Utils.toWeightedIncomeAmount(amount, weight, typeOfEuro);
                        rentExisting = rentExisting + amount;
                    }
                }
            }
            double valueOfAssetThatIsRented = Utils.toEuroAmount(rentExisting * (350000. / 1000.));
            missing = -Math.min(valueOfAssetThatIsRented - missing, 0.);
            //step2: add missing acquired
            if (missing > 0.000001) {
                InputProduct product = new InputProduct();
                product.setName("Savings account");
                product.setBalance(missing);
                product.setNumberOfHolders(1);
                this.productElsewhereList.add(product);
            }
        }
    }

    public void checkIfFutureIncomeThereAndIfSoMoveToIncome() {
        Iterator<InputIncome> it = this.project.getIncomeList().iterator();
        while (it.hasNext()) {
            InputIncome income = it.next();
            String name = Utils.toUsableString(income.getType(), "");
            if (name.equalsIgnoreCase("RentFuture")) {
                this.getIncomeList().add(income.deepCopy());
                it.remove();

            }
        }
    }

    public void removeOwnFundsAndAddLiability(String tactics) {
        //step0: get own funds and liability
        double ownFunds = Utils.toUsableDouble(this.project.getAmountOwnFunds(), 0.);
        double amountCredit = Utils.toUsableDouble(this.project.getAmountCredit(), 0.);
        int numberOfCreditTakers = Utils.toUsableInteger(this.project.getNumberOfCreditTakers(), 1);
        String typeOfPayment  = Utils.toUsableString(this.project.getTypeOfPayment(), "");
        double ratePerYear = Utils.toUsableDouble(this.project.getRatePerYear(), 0.);
        int maturityInMonths = Utils.toUsableInteger(this.project.getMaturityInMonths(), 0);
        //step1: remove own funds
        double amountToRemove = ownFunds / (double) numberOfCreditTakers; //very important!
        if (tactics.equalsIgnoreCase("FirstAtINGThenElseWhere")) {
            if (amountToRemove > 0.000001) amountToRemove = this.removeAmountFromAssetsAtING("urrent", amountToRemove);
            if (amountToRemove > 0.000001) amountToRemove = this.removeAmountFromAssetsAtING("avings", amountToRemove);
            if (amountToRemove > 0.000001) amountToRemove = this.removeAmountFromAssetsAtING("nvestment", amountToRemove);
            if (amountToRemove > 0.000001) amountToRemove = this.removeAmountFromAssetsElsewhere( "urrent", amountToRemove);
            if (amountToRemove > 0.000001) amountToRemove = this.removeAmountFromAssetsElsewhere( "avings", amountToRemove);
            if (amountToRemove > 0.000001) amountToRemove = this.removeAmountFromAssetsElsewhere( "nvestment", amountToRemove);
        }
        else if (tactics.equalsIgnoreCase("FirstAtINGThenElseWhere")) {
            if (amountToRemove > 0.000001) amountToRemove = this.removeAmountFromAssetsElsewhere( "urrent", amountToRemove);
            if (amountToRemove > 0.000001) amountToRemove = this.removeAmountFromAssetsElsewhere( "avings", amountToRemove);
            if (amountToRemove > 0.000001) amountToRemove = this.removeAmountFromAssetsElsewhere( "nvestment", amountToRemove);
            if (amountToRemove > 0.000001) amountToRemove = this.removeAmountFromAssetsAtING("urrent", amountToRemove);
            if (amountToRemove > 0.000001) amountToRemove = this.removeAmountFromAssetsAtING("avings", amountToRemove);
            if (amountToRemove > 0.000001) amountToRemove = this.removeAmountFromAssetsAtING("nvestment", amountToRemove);
        }
        //step2: add liability
        if (amountCredit > 0.000001) {
            InputProduct product = new InputProduct();
            product.setName("ING Credit");
            product.setBalance(-amountCredit);
            product.setNumberOfHolders(numberOfCreditTakers);
            product.setLiabilityType(typeOfPayment);
            product.setLiabilityRatePerYear(ratePerYear);
            product.setLiabilityRemainingMaturityInMonths(maturityInMonths);
            this.productAtINGList.add(product);
        }
    }

    private double removeAmountFromAssetsAtING(String productNameToMatch, double amountToRemove) {
        productNameToMatch = productNameToMatch.toUpperCase(Locale.ENGLISH);
        for (InputProduct product : this.productAtINGList) {
            if (amountToRemove > 0.000001) {
                String name  = Utils.toUsableString(product.getName(), "");
                double balance = Utils.toUsableDouble(product.getBalance(), 0.);
                if (name.toUpperCase(Locale.ENGLISH).contains(productNameToMatch)) {
                    if (balance >= amountToRemove - 0.000001) {
                        balance = balance - amountToRemove;
                        amountToRemove = 0.;
                    }
                    else {
                        amountToRemove = amountToRemove - balance;
                        balance = 0.;
                    }
                }
                product.setBalance(balance);
            }
        }
        return amountToRemove;
    }

    private double removeAmountFromAssetsElsewhere(String productNameToMatch, double amountToRemove) {
        productNameToMatch = productNameToMatch.toUpperCase(Locale.ENGLISH);
        for (InputProduct product : this.productElsewhereList) {
            if (amountToRemove > 0.000001) {
                String name  = Utils.toUsableString(product.getName(), "");
                double balance = Utils.toUsableDouble(product.getBalance(), 0.);
                if (name.toUpperCase(Locale.ENGLISH).contains(productNameToMatch)) {
                    if (balance >= amountToRemove - 0.000001) {
                        balance = balance - amountToRemove;
                        amountToRemove = 0.;
                    }
                    else {
                        amountToRemove = amountToRemove - balance;
                        balance = 0.;
                    }
                }
                product.setBalance(balance);
            }
        }
        return amountToRemove;
    }

    public void initializeWithDefaults() {
        this.personalia.setGender("Male");
        this.personalia.setDatOfBirth(new Date(1978, Calendar.OCTOBER, 21));
        this.personalia.setNumberOfDependants(0);
        InputIncome incomeEmployeeSalary = new InputIncome();
        incomeEmployeeSalary.setType("EmployeeSalary");
        incomeEmployeeSalary.setProfession("EMPLOYEE PRIVATE SECTOR");
        incomeEmployeeSalary.setFractionOfTime(1.0);
        incomeEmployeeSalary.setAmount(2150.00);
        this.incomeList.add(incomeEmployeeSalary);
        this.project.setAmountOwnFunds(30000.00);
        this.project.setAmountCredit(200000.00);
        this.project.setNumberOfCreditTakers(1);
        this.project.setTypeOfPayment("Constant");
        this.project.setRatePerYear(0.025);
        this.project.setMaturityInMonths(240);
        InputIncome incomeRentFuture = new InputIncome();
        incomeRentFuture.setType("RentFuture");
        incomeRentFuture.setProfession(null);
        incomeRentFuture.setFractionOfTime(null);
        incomeRentFuture.setAmount(375.00); //750/2 as family income
        this.project.getIncomeList().add(incomeRentFuture);
        InputProduct productINGCurrentAccount = new InputProduct();
        productINGCurrentAccount.setName("ING Current Account");
        productINGCurrentAccount.setBalance(2000.00);
        productINGCurrentAccount.setNumberOfHolders(2);
        this.productAtINGList.add(productINGCurrentAccount);
        InputProduct productINGLiability = new InputProduct();
        productINGLiability.setName("ING Credit");
        productINGLiability.setBalance(-215268.70);
        productINGLiability.setNumberOfHolders(2);
        productINGLiability.setLiabilityType("Constant");
        productINGLiability.setLiabilityRatePerYear(0.03);
        productINGLiability.setLiabilityRemainingMaturityInMonths(87);
        this.productAtINGList.add(productINGLiability);
        InputProduct productSavingsAccount = new InputProduct();
        productSavingsAccount.setName("Savings Account");
        productSavingsAccount.setBalance(12000.00);
        productSavingsAccount.setNumberOfHolders(2);
        this.productElsewhereList.add(productSavingsAccount);
        InputProduct productCreditCard = new InputProduct();
        productCreditCard.setName("Credit Card");
        productCreditCard.setBalance(-3485.42);
        productCreditCard.setNumberOfHolders(1);
        productINGLiability.setLiabilityType("Perpetual");
        productINGLiability.setLiabilityRatePerYear(0.05);
        productINGLiability.setLiabilityRemainingMaturityInMonths(99999);
        this.productElsewhereList.add(productCreditCard);
    }

}
