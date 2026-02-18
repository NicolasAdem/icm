package com.ing.be.mortgages.v2.calculators.morecomplex.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Data;

import java.util.ArrayList;
import java.util.List;

@Data
@JsonIgnoreProperties(ignoreUnknown=true) //ignores any unknown properties in JSON input without throwing exception
public class InputExpectedResults {

    @JsonProperty("AtAge")
    private List<Integer> atAge;
    @JsonProperty("AtEvent")
    private List<String> atEvent;
    @JsonProperty("AtMonthsFromNow")
    private List<Integer> atMonthsFromNow;

    public InputExpectedResults() {
        //aim: avoid to have null
        this.atAge = new ArrayList<>();
        this.atEvent = new ArrayList<>();
        this.atMonthsFromNow = new ArrayList<>();
    }

    public InputExpectedResults deepCopy() {
        InputExpectedResults inputExpectedResults = new InputExpectedResults();
        for (Integer age: this.atAge) {
            inputExpectedResults.getAtAge().add(age);
        }
        for (String event: this.atEvent) {
            inputExpectedResults.getAtEvent().add(event);
        }
        for (Integer monthsFromNow: this.atMonthsFromNow) {
            inputExpectedResults.getAtMonthsFromNow().add(monthsFromNow);
        }
        return inputExpectedResults;
    }

    public boolean isUsable() {
        if (this.atAge != null) {
            if (this.atAge.size() > 0) {
                return true;
            }
        }
        if (this.atEvent != null) {
            if (this.atEvent.size() > 0) {
                return true;
            }
        }
        if (this.atMonthsFromNow != null) {
            if (this.atMonthsFromNow.size() > 0) {
                return true;
            }
        }
        return false;
    }

    public void initializeWithDefaults() {
        this.atEvent.add("Death");
    }

    public boolean isAgeInScope(int age) {
        return this.atAge.contains(age);
    }

    public boolean isEventInScope(String event) {
        return this.atEvent.contains(event);
    }

    public boolean isMonthsFromNowInScope(int monthsFromNowInScope) {
        return this.atMonthsFromNow.contains(monthsFromNowInScope);
    }

}
