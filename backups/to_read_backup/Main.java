package com.ing.be.mortgages.v2.calculators.morecomplex;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.util.DefaultIndenter;
import com.fasterxml.jackson.core.util.DefaultPrettyPrinter;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.ing.be.mortgages.v2.calculators.morecomplex.model.Input;
import com.ing.be.mortgages.v2.calculators.morecomplex.model.Output;
import com.ing.be.mortgages.v2.calculators.morecomplex.model.OutputResults;
import com.ing.be.mortgages.v2.calculators.morecomplex.model.Parameters;

import java.io.File;

public class Main {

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
        //step2: before
        inputBefore = inputPreprocessed.deepCopy();
        simulator.getClientPotentialScore(inputBefore, parameters, outputResultsAcquired, outputResultsBefore, output, "Before");
        //step3: after
        inputAfter = inputPreprocessed.deepCopy();
        inputAfter.removeOwnFundsAndAddLiability("FirstAtINGThenElseWhere");
        inputAfter.checkIfFutureIncomeThereAndIfSoMoveToIncome();
        simulator.getClientPotentialScore(inputAfter, parameters, outputResultsAcquired, outputResultsAfter, output, "After");

        System.out.println("inputPreprocessed = " + mapper.writer(prettyPrinter).writeValueAsString(inputPreprocessed));
        System.out.println("inputBefore = " + mapper.writer(prettyPrinter).writeValueAsString(inputBefore));
        System.out.println("inputAfter = " + mapper.writer(prettyPrinter).writeValueAsString(inputAfter));
        System.out.println("output = " + mapper.writer(prettyPrinter).writeValueAsString(output));
        System.out.println("outputResultsAcquired = " + mapper.writer(prettyPrinter).writeValueAsString(outputResultsAcquired));
        System.out.println("outputResultsBefore = " + mapper.writer(prettyPrinter).writeValueAsString(outputResultsBefore));
        System.out.println("outputResultsAfter = " + mapper.writer(prettyPrinter).writeValueAsString(outputResultsAfter));

        Mapper mapComplexToBasic = new Mapper();

        System.out.println("customerPotentialAcquired = " + mapper.writer(prettyPrinter).writeValueAsString(mapComplexToBasic.mapToOutputResults(outputResultsAcquired)));
        System.out.println("customerPotentialBefore = " + mapper.writer(prettyPrinter).writeValueAsString(mapComplexToBasic.mapToOutputResults(outputResultsBefore)));
        System.out.println("customerPotentialAfter = " + mapper.writer(prettyPrinter).writeValueAsString(mapComplexToBasic.mapToOutputResults(outputResultsAfter)));

    }

}
