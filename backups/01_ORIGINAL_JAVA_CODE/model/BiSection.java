package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.ing.be.mortgages.engine.v2.utilities.Help;
import lombok.Data;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;

@Data
public class BiSection {

    ArrayList<PairXY> history;
    ArrayList<String> suggestions;
    BigDecimal lowestXThatIsNotOk;
    BigDecimal highestXThatIsOk;

    public BiSection() {
        this.history = new ArrayList<>();
        this.suggestions = new ArrayList<>();
    }

    public void addNewResult(PairXY pairXY) {
        if ((pairXY.getX() != null) && (pairXY.getY() != null)) {
            this.history.add(pairXY);
            if (pairXY.getY()) { //feasible
                if (this.highestXThatIsOk == null) {
                    this.highestXThatIsOk = pairXY.getX();
                }
                else {
                    if (this.highestXThatIsOk.compareTo(pairXY.getX()) < 0) {
                        this.highestXThatIsOk = pairXY.getX();
                    }
                }
            }
            else { //not ok
                if (this.lowestXThatIsNotOk == null) {
                    this.lowestXThatIsNotOk = pairXY.getX();
                }
                else {
                    if (this.lowestXThatIsNotOk.compareTo(pairXY.getX()) > 0) {
                        this.lowestXThatIsNotOk = pairXY.getX();
                    }
                }
            }
        }
    }

    public boolean hasConvergedSufficiently(BigDecimal requiredPrecisionForX) {
        if ((this.lowestXThatIsNotOk != null) && (this.highestXThatIsOk != null)) {
            if (this.lowestXThatIsNotOk.subtract(this.highestXThatIsOk).abs().compareTo(requiredPrecisionForX) <= 0) {
                return true;
            }
        }
        return false;
    }

    public BigDecimal getBestX() {
        if ((this.lowestXThatIsNotOk != null) && (this.highestXThatIsOk != null)) {
            return this.lowestXThatIsNotOk.add(this.highestXThatIsOk).divide(new BigDecimal("2"), 10, RoundingMode.HALF_UP);
        }
        return null;
    }

    public BigDecimal suggestNewXValue() {
        BigDecimal suggestion;
        if (this.lowestXThatIsNotOk == null) {
            BigDecimal multiplier = new BigDecimal("2.0");
            suggestion = this.highestXThatIsOk.multiply(multiplier);
            suggestion = Help.toEuroAmount(suggestion);
            return suggestion;
        }
        else if (this.highestXThatIsOk == null) {
            BigDecimal multiplier = new BigDecimal("0.5");
            suggestion =  this.lowestXThatIsNotOk.multiply(multiplier);
            suggestion = Help.toEuroAmount(suggestion);
            return suggestion;
        }
        return new BigDecimal(this.getBestX().toString());
    }

    public boolean areLastResultsTheSame(int numberOfResultsToCheck) {
        if (numberOfResultsToCheck > 1) {
            if (numberOfResultsToCheck <= history.size()) {
                boolean areTheSame = true;
                for (int index = 1; index < numberOfResultsToCheck; index++) {
                    areTheSame = areTheSame && (history.get((history.size() - 1) - (index - 1)).getX().compareTo(history.get((history.size() - 1) - index).getX()) == 0);
                }
                return areTheSame;
            }
        }
        return false;
    }

}
