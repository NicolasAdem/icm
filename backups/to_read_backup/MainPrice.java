package com.ing.be.mortgages.v2.calculators.morecomplex;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.util.DefaultIndenter;
import com.fasterxml.jackson.core.util.DefaultPrettyPrinter;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.ing.be.mortgages.engine.v2.utilities.Help;
import com.ing.be.mortgages.v2.calculators.morecomplex.model.*;

import java.io.File;
import java.math.BigDecimal;

public class MainPrice {

    public static void main(String[] args) throws JsonProcessingException {

        ObjectMapper mapper = new ObjectMapper();

        //------- READ FROM FILES ---------------

        Input input;
        Parameters parameters;
        try {
            input = mapper.readValue(new File("C:/Users/MS33NQ/IdeaProjects/P00201-be-customer-potential-api/web/src/main/resources/parameters/v2/morecomplex/input2.json"), Input.class); //to debug
            parameters = mapper.readValue(new File("C:/Users/MS33NQ/IdeaProjects/P00201-be-customer-potential-api/web/src/main/resources/parameters/v2/morecomplex/parameters.json"), Parameters.class); //to debug
        }
        catch (Exception e) {
            System.out.println("Unexpected error when deserializing jsonText. This should not happen.");
            return;
        }

        System.out.println("input = " + input);

        DefaultPrettyPrinter prettyPrinter = new DefaultPrettyPrinter();
        prettyPrinter.indentArraysWith(DefaultIndenter.SYSTEM_LINEFEED_INSTANCE);

        System.out.println("input = " + mapper.writer(prettyPrinter).writeValueAsString(input));
        System.out.println("parameters = " + mapper.writer(prettyPrinter).writeValueAsString(parameters));

        //------- DO THE SIMULATION ---------------

        Input inputPreprocessed = new Input();
        Input inputBefore = new Input();
        Input inputAfter = new Input();
        Simulator simulator = new Simulator();
        Output output = new Output();
        OutputResults outputResultsAcquired = new OutputResults();
        OutputResults outputResultsBefore = new OutputResults();
        OutputResults outputResultsAfter = new OutputResults();

        input.makeUsable();
        inputPreprocessed = input.deepCopy();
        //step1: preprocess
        inputPreprocessed.checkIfOwnFundsIsSomewhereAndIfNotAddIt();
        inputPreprocessed.checkIfFutureIncomeThereAndIfSoMoveToProject();
        simulator.getAcquired(inputPreprocessed, parameters, outputResultsAcquired, output);
        inputPreprocessed.checkIfAcquiredIsSomewherendIfNotAddIt(outputResultsAcquired.getTotalBalanceOfAssets(), parameters);
        //step2: prepare after
        inputAfter = inputPreprocessed.deepCopy();
        inputAfter.removeOwnFundsAndAddLiability("FirstAtINGThenElseWhere");
        inputAfter.checkIfFutureIncomeThereAndIfSoMoveToIncome();
        //step3: do iterations
        BiSection biSection = new BiSection();
        boolean doIteration = true;
        int indexOfIteration = 0;
        int maximumNumberOfIterations = 50; //typically, around 30 iterations are needed
        while (doIteration) {
            indexOfIteration++;
            System.out.println("INFO: iteration " + indexOfIteration);
            simulator.getClientPotentialScore(inputAfter, parameters, outputResultsAcquired, outputResultsAfter, output, "After");
            System.out.println("outputResultsAfter = " + mapper.writer(prettyPrinter).writeValueAsString(outputResultsAfter));
            double returnOnEquity = simulator.getReturnOnEquity(inputAfter, parameters, outputResultsAfter);
            PairXY pairXY = new PairXY();
            pairXY.setX(BigDecimal.valueOf(inputAfter.getProject().getRatePerYear()));
            pairXY.setY(returnOnEquity <= 0.14);
            biSection.addNewResult(pairXY);
            if (biSection.hasConvergedSufficiently(new BigDecimal("0.0001"))) {
                doIteration = false;
                System.out.println("INFO: iterations have converged");
                BigDecimal x = biSection.getHighestXThatIsOk();
                System.out.println("INFO: ROE rate: " + Help.toRateAsDecimal(x));
            }
            else {
                if (!(indexOfIteration < maximumNumberOfIterations)) {
                    doIteration = false;
                    System.out.println("ERROR: maximum number of iterations done...");
                }
                else {
                    BigDecimal x = biSection.suggestNewXValue();
                    inputPreprocessed.getProject().setRatePerYear(x.doubleValue());
                    inputAfter = inputPreprocessed.deepCopy();
                    inputAfter.removeOwnFundsAndAddLiability("FirstAtINGThenElseWhere");
                    inputAfter.checkIfFutureIncomeThereAndIfSoMoveToIncome();
                }
            }
        }
    }

}
