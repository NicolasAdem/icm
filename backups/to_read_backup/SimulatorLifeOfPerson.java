package com.ing.be.mortgages.v2.calculators.morecomplex;

import com.ing.be.mortgages.v2.calculators.morecomplex.model.Input;
import com.ing.be.mortgages.v2.calculators.morecomplex.model.Parameters;
import com.ing.be.mortgages.v2.calculators.morecomplex.model.ParametersAge;
import com.ing.be.mortgages.v2.utils.Utils;
import lombok.Data;

import java.util.ArrayList;
import java.util.Date;
import java.util.List;

@Data
public class SimulatorLifeOfPerson {

    private String gender; //this variable is the SAME for all periods of a simulation
    private Date dateOfBirth; //this variable is the SAME for all periods of a simulation
    private int ageInMonths; //this variable can CHANGE in each period of a simulation
    private int ageInYears; //this variable can CHANGE in each period of a simulation
    private int ageOfStart; //this variable is the SAME for all periods of a simulation
    private int ageOfRetirement; //this variable is the SAME for all periods of a simulation
    private int ageOfDeath; //this variable is the SAME for all periods of a simulation
    private int numberOfDependants; //this variable can CHANGE in each period of a simulation

    public SimulatorLifeOfPerson() {
        this.gender = null;
        this.dateOfBirth = null;
        //this.ageInMonths = null;
        //this.ageInYears = null;
        //this.ageOfStart = null;
        //this.ageOfRetirement = null;
        //this.ageOfDeath = null;
        //this.numberOfDependants = null;
    }

    public void initialize(Input input, Parameters parameters) {
        this.gender = Utils.toUsableString(input.getPersonalia().getGender(), "X");
        this.dateOfBirth = input.getPersonalia().getDatOfBirth();
        this.ageInMonths = Utils.calculateAgeInMonthsAt(this.dateOfBirth, Utils.getDateOfToday());
        this.ageInYears = Utils.mapAgeInMonthsToAgeInYears(this.ageInMonths);
        this.ageOfStart = parameters.getAgeOfStart(); //just some fun modeling
        this.ageOfRetirement = parameters.getAgeOfRetirement(); //just some fun modeling  > we could make this depend on the professions
        this.ageOfDeath = getExpectedAgeOfDeath(this.ageInYears, this.gender, parameters); //just some fun modeling > we could make this depend on the professions, or, income as rich persons live longer
        this.numberOfDependants = Utils.toUsableInteger(input.getPersonalia().getNumberOfDependants(), 0);
    }

    public void initializeForAcquiredCalculation(Input input, Parameters parameters) {
        this.initialize(input, parameters);
        //go back in time
        this.ageInMonths = this.ageOfStart * 12;
        this.ageInYears = Utils.mapAgeInMonthsToAgeInYears(this.ageInMonths);
    }

    public void moveToNextMonth() {
        this.ageInMonths++;
        this.ageInYears = Utils.mapAgeInMonthsToAgeInYears(this.ageInMonths);
        //extra: model having children
        if (this.numberOfDependants == 0) {
            if (this.ageInYears == 30) {
                this.numberOfDependants = 1;
            }
        }
    }

    public boolean hasRetired() {
        return (this.ageInYears >= this.ageOfRetirement);
    }

    public int hasRetiredForHowManyYears() {
        return this.ageInYears - this.ageOfRetirement; //if return = 0, then person retired in that year
    }

    public int hasRetiredForHowManyMonths() {
        return this.ageInMonths - this.ageOfRetirement * 12; //if return = 0, then person retired in that month
    }

    public boolean hasDied() {
        return (this.ageInYears >= this.ageOfDeath);
    }

    public int hasDiedForHowManyYears() {
        return this.ageInYears - this.ageOfDeath; //if return = 0, then person died in that year
    }

    public int hasDiedForHowManyMonths() {
        return this.ageInMonths - this.ageOfDeath * 12; //if return = 0, then person died in that month
    }

    public boolean hasStartedWorking() {
        return (this.ageInYears >= this.ageOfStart);
    }

    public int hasStartedWorkingForHowManyYears() {
        return this.ageInYears - this.ageOfStart; //if return = 0, then person has started working in that year
    }

    public boolean hasReachedAgeOfToday() {
        return (this.ageInMonths >= Utils.calculateAgeInMonthsAt(this.dateOfBirth, Utils.getDateOfToday()));
    }

    public boolean hasAnniversaryInMonth() {
        return (this.ageInMonths % 12 == 0);
    }

    public List<String> getEventsThatHaveOccurredInMonth() {
        List<String> events = new ArrayList<>();
        if (this.hasDiedForHowManyYears() == 0) {
            events.add("StartedWorking");
        }
        if (this.hasRetiredForHowManyYears() == 0) {
            events.add("Retirement");
        }
        if (this.hasDiedForHowManyYears() == 0) {
            events.add("Death");
        }
        return events;
    }

    private int getExpectedAgeOfDeath(int age, String gender, Parameters parameters) {
        double lifeExpectancy = 0.;
        if (age < 0) {age = 0;}
        ParametersAge parametersAge = parameters.searchAgeUsingAgeInYears(age);
        if (gender.equalsIgnoreCase("Male")) {
            lifeExpectancy = parametersAge.getLifeExpectancyMale();
        }
        else if (gender.equalsIgnoreCase("Female")) {
            lifeExpectancy = parametersAge.getLifeExpectancyFemale();
        }
        else {
            lifeExpectancy = parametersAge.getLifeExpectancy();
        }
        lifeExpectancy = Math.max(lifeExpectancy, 0.000001); //avoid negative numbers
        return age + (int) lifeExpectancy; //only count full years, so if 35.64 years > 35 years
    }

}
