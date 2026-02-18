package com.ing.be.mortgages.v2.calculators.morecomplex;

import com.ing.be.mortgages.v2.calculators.morecomplex.model.*;
import com.ing.be.mortgages.v2.models.CustomerPotential;
import com.ing.be.mortgages.v2.models.Income;
import com.ing.be.mortgages.v2.models.Product;
import com.ing.be.mortgages.v2.models.ProjectData;
import com.ing.be.mortgages.v2.utils.Utils;

import java.util.ArrayList;
import java.util.Date;
import java.util.List;

public class Mapper {

    private final Utils utils = new Utils();

    public Input mapToInput(int gender, Date birthDate, int numberOfChildren, List<Income> incomeList, List<Product> mappedProductList, ProjectData projectData, Parameters parameters) {
        Input input = new Input();
        //---
        InputPersonalia personalia = new InputPersonalia();
        if (gender == 1) {
            personalia.setGender("Male");
        }
        else if (gender == 2) {
            personalia.setGender("Female");
        }
        else {
            personalia.setGender("?");
        }
        personalia.setDatOfBirth(birthDate);
        personalia.setNumberOfDependants(numberOfChildren);
        input.setPersonalia(personalia);
        //---
        for (Income income: incomeList) {
            if (income.getAmount() != null) {
                if (income.getAmount().doubleValue() > 0.) {
                    if (income.getType() != null) {
                        if (income.getType().length() > 0) {
                            if (parameters.searchIncomeUsingName(income.getType()) != null) {
                                InputIncome inputIncome = new InputIncome();
                                inputIncome.setType(income.getType());
                                if (Utils.isProfessional(inputIncome.getType())) {
                                    inputIncome.setProfession(income.getProfession());
                                    inputIncome.setFractionOfTime(income.getPercentageOfTime());
                                }
                                inputIncome.setAmount(income.getAmount());
                                input.getIncomeList().add(inputIncome);
                            }
                        }
                    }
                }
            }
        }
        //---
        for (Product product: mappedProductList) {
            InputProduct inputProduct = new InputProduct();
            if (product.getProductName() != null) {
                if (product.getProductName().length() > 0) {
                    if (parameters.searchProductAtINGUsingName(product.getProductName()) != null) {
                        inputProduct.setName(product.getProductName());
                        if (Utils.isAsset(inputProduct.getName())) {
                            if (product.getBalance().doubleValue() >= 0.) {
                                inputProduct.setBalance(product.getBalance()); //assets (normally) have positive number, liabilities (normally) have negative number
                            } else {
                                inputProduct.setBalance(-product.getBalance()); //assets (normally) have positive number, liabilities (normally) have negative number
                            }
                            inputProduct.setNumberOfHolders(product.getNumberOfHolder());
                        }
                        if (Utils.isLiability(inputProduct.getName())) {
                            if (product.getBalance().doubleValue() >= 0.) {
                                inputProduct.setBalance(-product.getBalance()); //assets (normally) have positive number, liabilities (normally) have negative number
                            } else {
                                inputProduct.setBalance(product.getBalance()); //assets (normally) have positive number, liabilities (normally) have negative number
                            }
                            inputProduct.setLiabilityType(null); //will be replaced by default further
                            inputProduct.setLiabilityRatePerYear(null); //will be replaced by default further
                            inputProduct.setLiabilityRemainingMaturityInMonths(null); //will be replaced by default further
                        }
                        input.getProductAtINGList().add(inputProduct);
                    }
                }
            }
        }
        //---
        //input.getProductElsewhereList()
        //---
        InputProject project = new InputProject();
        project.setAmountOwnFunds(0.0);
        project.setAmountCredit(0.0);
        for (Product product : projectData.getProductList()) {
            if (product.getProductName().equalsIgnoreCase("ING Liability 1")) {
                if (product.getBalance().doubleValue() >= 0.) {
                    project.setAmountCredit(-product.getBalance()); //assets (normally) have positive number, liabilities (normally) have negative number
                } else {
                    project.setAmountCredit(product.getBalance()); //assets (normally) have positive number, liabilities (normally) have negative number
                }
            }
        }
        project.setNumberOfCreditTakers(1);
        project.setTypeOfPayment("Constant");
        project.setRatePerYear(0.02);
        project.setMaturityInMonths(240);
        project.setIncomeList(new ArrayList<>());
        input.setProject(project);
        //---
        input.setExpectedResults(null); //will use the default
        //---
        return input;
    }

    public CustomerPotential mapToOutputResults(OutputResults outputResults) {
        if (outputResults != null) {
            try {
                com.ing.be.mortgages.v2.models.Parameters parameters = utils.retrieveParameters();
                return CustomerPotential.builder()
                        .id(outputResults.getLabel())
                        .value(outputResults.calculateScoreRescaled())
                        .category(utils.getClientPotentialLabel(outputResults.calculateScoreRescaled()))
                        //.intermediaryResult()
                        .percentile(utils.getPercentile(parameters.getObservedValues(), outputResults.calculateScoreRescaled().intValue()))
                        .assetValue(outputResults.getTotalBalanceOfAssets())
                        .liabilitiesValue(outputResults.getTotalBalanceOfLiabilities())
                        .messages(new ArrayList<>())
                        .build();
            }
            catch (Exception e) {
                //do nothing
            }
        }
        return null;
    }

}
