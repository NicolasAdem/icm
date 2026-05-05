# Croatia — Profession Income Curves Dataset for ICM Model

## 1. Methodology

This dataset compiles approximately 50 colloquial professions for use in an Individual Cost Model / income simulation tailored to **Croatia (Hrvatska)**. It mirrors the structural conventions of the existing Belgium dataset: each profession is a JSON object keyed by colloquial English profession name, with the same field set (`profession`, `profession_hr`, `average_starting_age`, `average_retirement_age`, `starting_gross_monthly_income_eur`, `peak_gross_monthly_income_eur`, `peak_age`, `end_career_gross_monthly_income_eur`, `income_curve_type`, `curve_parameters`, `notes`). The curve-type vocabulary (`linear`, `logarithmic`, `gamma`, `step`, `piecewise_linear`, `plateau`, `early_peak_decline`) is reused unchanged so the schemas are interchangeable.

**Sources used (in order of priority):**
- **Državni zavod za statistiku (DZS / Croatian Bureau of Statistics)** — RAD-2025 series for monthly gross/net earnings, decile distributions, sectoral activity (NACE) breakdowns, and county-level wages.
- **Hrvatski zavod za mirovinsko osiguranje (HZMO)** — for retirement age schedule, beneficial pension scheme (`staž osiguranja s povećanim trajanjem`), early retirement penalties, and pension calculation methodology.
- **Hrvatski zavod za zapošljavanje (HZZ)** — for shortage occupations, seasonal employment patterns and regional labour-market signals.
- **Eurostat / Eurofound / OECD Reviews of Croatia 2025** for cross-country wage comparators.
- **Salary aggregators**: MojaPlaca.hr (Paylab — surveys cleaned of outliers, expressed in NET EUR; converted to gross at ~1.40 net→gross multiplier reflecting Croatian payroll burden of pension 20% + health 16.5% + income tax 15–25%), ERI SalaryExpert, Glassdoor, Worldsalaries.com, Adorio.hr, place-hrvatska.com, mojposao.hr.
- **Sector-specific sources**: Eurydice (teachers), Council of Europe CEPEJ (judges), EPSU (firefighters' collective bargaining), Hrvatska odvjetnička komora (lawyer tariffs), Croatia Week (highest-paid athletes; trades shortages), Total Croatia News (tourism wages).

**Currency conventions:** Croatia adopted the Euro on 1 January 2023 at the irrevocably fixed rate **1 EUR = 7.53450 HRK**. All historic HRK figures from pre-2023 surveys were converted at this rate. All values in the dataset are **gross monthly income in EUR (€)**.

**Net→gross conversion:** MojaPlaca.hr publishes net values. Croatian employee-side deductions are 20% (pension pillars 1+2) plus progressive personal income tax 15–25% on a base reduced by a personal allowance (~€600/month). For typical full-time wages a reasonable bruto multiplier on neto is **~1.39–1.43**. The dataset uses ~1.40 unless a profession-specific gross figure was directly available (e.g., DZS sectoral, EUR-denominated job listings).

**National anchors used (verified during research):**
- Average gross monthly wage Croatia, Jan–Oct 2025: **€2,002**; Nov 2025: **€2,093** (DZS).
- Median gross monthly wage Nov 2025: **€1,744** (DZS).
- Statutory minimum wage 2025: **€970 gross**; 2026: **€1,050 gross** (Government Decree).
- Highest-paid sector (gross): Air transport ~€3,370–3,557; Programming and broadcasting ~€5,000+. Lowest: Manufacture of wearing apparel ~€1,200–1,277.
- Statutory retirement age 2025: **65 (men) / 63y 9m (women)**, women's age rises 3 months/year to 65 by 2030. From 2031, both rise 3 months/year to **67 by 2038**.
- Early retirement: 60 (men) / 58y 9m (women in 2025) with sufficient pensionable service; permanent reduction 0.2%/month (max 12% over 5 years).
- Long-service ("dugogodišnji osiguranik") pension: age 60 with 41 qualifying years.
- Beneficial pension (`staž osiguranja s povećanim trajanjem`, "beneficirani staž"): 12 months of work counts as 14, 15, 16, or 18 months. Lowers retirement age by 1 year per 3–6 actual years worked, depending on degree.

**Caveats / data quality notes:**
- Croatia's labour market is small (~1.5m insured employees, 4M people), so granular publicly available wage data by occupation is thinner than for Belgium. Several professions rely on triangulation between MojaPlaca survey ranges, ERI modelled estimates and government collective-agreement coefficients rather than official DZS occupation-level series (DZS publishes mainly by NACE activity).
- Public-sector wages are highly structured by **koeficijent složenosti poslova** (job-complexity coefficients) multiplied by a basic wage base (osnovica) defined in collective agreements; these naturally produce **step** curves with seniority increments of 0.5%/year of service (capped at 20%).
- Tourism, construction and IT are heavily exposed to seasonality, EU-fund cycles, and brain drain, respectively; the curves try to reflect these dynamics rather than purely averaged historical earnings.
- For self-employed liberal professions (notaries, lawyers in private practice, dentists with private clinics, farmers), reported "salaries" understate true income — these are flagged in `notes`.
- "End-career" income may be at or slightly below peak, especially in physically demanding trades where wage actually declines after age 50–55 due to reduced hours, supervisory rather than productive work, or shifting to less heavy tasks.

## 2. Croatia-Specific Context Informing the Curves

**Retirement system.** The Croatian three-pillar pension system (Pillar 1 PAYG via HZMO; Pillar 2 mandatory individual capitalised savings; Pillar 3 voluntary) determines the practical end of working life. The statutory age is rising — currently 65/63y9m (M/W), reaching 65/65 by 2030 and 67/67 by 2038. However, **effective retirement ages diverge from statutory** for a large share of the workforce:

- **Beneficial pension scheme professions** (firefighters, professional military, police on operational duty, classical-ballet dancers, air traffic controllers, miners, foundry workers, divers, pilots, chimney sweeps for industrial chimneys, etc.) can retire 4–10 years earlier; the dataset reflects this with lower `average_retirement_age`.
- **Physically demanding manual trades** (masons, roofers, fishermen, construction labourers, forestry workers, warehouse handlers) often retire on disability or partial pension by 60–62 even without formal beneficial-staff status — reflected as effective retirement at 60–62 with `early_peak_decline` curves.
- **Liberal professions** (notaries, lawyers in private practice, doctors in private clinics, university professors emeritus, judges) often work past statutory age — reflected in retirement ages of 67–70 and `logarithmic` or `plateau` curves.
- **Long-service pension at 60 with 41 years of service** is a common exit route for those who entered manual or trade work at 18–20.

**Public/private wage gap and pay grades.** Civil-service, judicial, healthcare, education, police and military pay is calculated as `osnovica × koeficijent složenosti × (1 + 0.005 × years_of_service)`. The seniority bonus is capped at 20% (40 years × 0.5%). This produces near-**step** or **piecewise-linear** curves with mechanical, age-driven progression and small terminal differentials (top-of-scale to start-of-scale ratio is among the lowest in OECD: ~1.19 for primary teachers, per OECD EAG 2025). Private-sector wages are more dispersed and typically follow `logarithmic` or `gamma` shapes with steeper early growth.

**Tourism and seasonality.** Tourism contributes ~20% of Croatian GDP. Coastal hospitality (waiters, cooks, receptionists, hotel staff, tour guides, captains/skippers of small vessels) has compressed annual earnings into ~6 months but with monthly highs that can exceed Zagreb white-collar levels in peak season. The dataset reports averaged annualised gross monthly income; tip-heavy roles like waiters in Dubrovnik or Hvar can substantially exceed reported averages but are also highly volatile. In 2025, tourism-sector wages rose ~25% over two years and 11% in 2025 alone (HUP data).

**Brain drain.** Since Croatia joined the EU (2013) and especially the Eurozone (2023), out-migration of doctors, nurses, IT professionals and engineers to Germany, Austria, Ireland and Scandinavia has tightened domestic labour markets. Employers respond with rapid early-career pay rises to retain talent; this is most visible in IT (junior→senior salary doubles within 5–7 years) and medicine (specialist salaries rose sharply post-2022 doctors' protests/agreements). The curves for these professions use `gamma` with relatively short rise time (peak by mid-30s for IT) followed by long plateaus.

**Regional dispersion.** City of Zagreb gross average Q3 2025: €2,376/month. Virovitica-Podravina: €1,728/month. Coastal counties (Istria, Primorje-Gorski kotar) are mid-to-high. The curves reflect a national average; Zagreb-specific roles (banking, IT, top management) skew higher.

**EU funds impact.** Civil engineering, architecture, construction trades and some agricultural roles (rural development) get a tailwind from EU cohesion funds and the Recovery and Resilience Plan. This sustains private-sector engineering wages above what national wage statistics alone would predict, and is reflected in the engineer/architect curves.

**Minimum wage floor.** With minimum wage at €970 (2025) → €1,050 (2026) gross, lowest-paid professions (cleaners, kitchen assistants, low-end retail, agricultural labour) have a hard wage floor of approximately that level, and low ceilings — naturally producing **plateau** curves.

## 3. JSON Dataset

```json
{
  "country": "Croatia",
  "country_code": "HR",
  "currency": "EUR",
  "data_year_reference": "2024-2025",
  "average_gross_monthly_wage_national_eur": 2002,
  "median_gross_monthly_wage_national_eur": 1744,
  "minimum_gross_monthly_wage_eur_2025": 970,
  "minimum_gross_monthly_wage_eur_2026": 1050,
  "statutory_retirement_age_men_2025": 65,
  "statutory_retirement_age_women_2025": 63.75,
  "statutory_retirement_age_target_2038": 67,
  "professions": [
    {
      "profession": "general practitioner doctor",
      "profession_hr": "liječnik opće prakse / obiteljski liječnik",
      "average_starting_age": 26,
      "average_retirement_age": 67,
      "starting_gross_monthly_income_eur": 1900,
      "peak_gross_monthly_income_eur": 4200,
      "peak_age": 55,
      "end_career_gross_monthly_income_eur": 4000,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1900,
        "b": 720,
        "formula": "income(age) = a + b * ln(age - 26 + 1)"
      },
      "notes": "Long medical education (6 yrs + 1 yr internship + license) means late entry. Public-sector pay is coefficient-driven and fairly flat; private GPs and concession-holders earn more. Brain drain to Germany/Austria/Ireland keeps starting salaries rising. Doctors' 2022-2024 collective agreements significantly increased pay. Many doctors continue working past 65 in private practice."
    },
    {
      "profession": "specialist doctor",
      "profession_hr": "liječnik specijalist",
      "average_starting_age": 31,
      "average_retirement_age": 67,
      "starting_gross_monthly_income_eur": 2800,
      "peak_gross_monthly_income_eur": 6500,
      "peak_age": 55,
      "end_career_gross_monthly_income_eur": 6300,
      "income_curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 3.0,
        "scale_theta": 9.0,
        "amplitude": 4200,
        "baseline": 2800,
        "formula": "income(age) = baseline + amplitude * gamma_pdf(age - 31, k, theta) / gamma_pdf_max"
      },
      "notes": "Specialisation adds 4-6 years of residency. Top public-sector earners in Croatia are hospital specialists (top published gross plates exceeded €11,000/month in 2024 due to overtime, on-call duty, and complexity coefficients). Heavy on-call (dežurstvo) earnings push peak high. Surgeons and anaesthesiologists at the top end of the range."
    },
    {
      "profession": "nurse",
      "profession_hr": "medicinska sestra / medicinski tehničar",
      "average_starting_age": 21,
      "average_retirement_age": 63,
      "starting_gross_monthly_income_eur": 1250,
      "peak_gross_monthly_income_eur": 1950,
      "peak_age": 55,
      "end_career_gross_monthly_income_eur": 1900,
      "income_curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"age_threshold": 21, "income": 1250},
          {"age_threshold": 26, "income": 1400},
          {"age_threshold": 32, "income": 1550},
          {"age_threshold": 40, "income": 1750},
          {"age_threshold": 50, "income": 1900},
          {"age_threshold": 58, "income": 1950}
        ]
      },
      "notes": "Public-hospital pay driven by job-complexity coefficient + 0.5%/year-of-service. Shift work, weekends and night work add allowances. Heavy emigration to Germany/Austria; chronic shortage. Some categories (ICU, operating-theatre nurses) qualify for limited beneficial-staff status, allowing earlier retirement around 60-62."
    },
    {
      "profession": "dentist",
      "profession_hr": "doktor dentalne medicine / stomatolog",
      "average_starting_age": 25,
      "average_retirement_age": 67,
      "starting_gross_monthly_income_eur": 1700,
      "peak_gross_monthly_income_eur": 4500,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 4200,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1700,
        "b": 950,
        "formula": "income(age) = a + b * ln(age - 25 + 1)"
      },
      "notes": "Most dentists work in private practice (concession or pure private). Dental tourism (especially Istria, Zagreb, Split) raises top-end income. Public salaries are coefficient-driven; private earnings much higher. Peak earlier than GPs because of practice ownership."
    },
    {
      "profession": "pharmacist",
      "profession_hr": "magistar farmacije / ljekarnik",
      "average_starting_age": 25,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1700,
      "peak_gross_monthly_income_eur": 2900,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 2750,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1700,
        "b": 480,
        "formula": "income(age) = a + b * ln(age - 25 + 1)"
      },
      "notes": "5-year integrated MPharm. Chain pharmacies (Salvus, BENU) pay better than independents. Pharmaceutical-industry positions (Pliva, JGL, Belupo) pay above retail pharmacy."
    },
    {
      "profession": "physiotherapist",
      "profession_hr": "fizioterapeut",
      "average_starting_age": 22,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1150,
      "peak_gross_monthly_income_eur": 1900,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 1850,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1150,
        "b": 350,
        "formula": "income(age) = a + b * ln(age - 22 + 1)"
      },
      "notes": "3-year bachelor common entry. Public hospitals follow standard health-sector coefficient. Private clinics and sports physio (especially in Zagreb and on the coast) earn more."
    },
    {
      "profession": "primary school teacher",
      "profession_hr": "učitelj/učiteljica razredne nastave",
      "average_starting_age": 24,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1450,
      "peak_gross_monthly_income_eur": 1900,
      "peak_age": 60,
      "end_career_gross_monthly_income_eur": 1900,
      "income_curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"age_threshold": 24, "income": 1450},
          {"age_threshold": 29, "income": 1550},
          {"age_threshold": 34, "income": 1650},
          {"age_threshold": 40, "income": 1750},
          {"age_threshold": 50, "income": 1850},
          {"age_threshold": 60, "income": 1900}
        ]
      },
      "notes": "Civil servant. Pay = osnovica × coefficient + 0.5%/year (max 20%). Top-of-scale to start ratio is only ~1.19 (OECD EAG 2025: one of the lowest in OECD). 5-year integrated MA in primary education is the standard credential. Mentor and advisor titles add small percentage bonuses."
    },
    {
      "profession": "secondary school teacher",
      "profession_hr": "profesor srednje škole / nastavnik",
      "average_starting_age": 25,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1500,
      "peak_gross_monthly_income_eur": 2000,
      "peak_age": 60,
      "end_career_gross_monthly_income_eur": 2000,
      "income_curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"age_threshold": 25, "income": 1500},
          {"age_threshold": 30, "income": 1600},
          {"age_threshold": 35, "income": 1700},
          {"age_threshold": 42, "income": 1820},
          {"age_threshold": 52, "income": 1950},
          {"age_threshold": 60, "income": 2000}
        ]
      },
      "notes": "Same coefficient mechanism as primary teachers, slightly higher coefficient for full subject-teaching qualifications. Gymnasium vs vocational school pay similar. Vocational-school teachers in technical fields often supplement with private-sector consulting."
    },
    {
      "profession": "kindergarten teacher",
      "profession_hr": "odgojitelj/odgojiteljica predškolske djece",
      "average_starting_age": 22,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1300,
      "peak_gross_monthly_income_eur": 1750,
      "peak_age": 55,
      "end_career_gross_monthly_income_eur": 1750,
      "income_curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"age_threshold": 22, "income": 1300},
          {"age_threshold": 28, "income": 1400},
          {"age_threshold": 35, "income": 1550},
          {"age_threshold": 45, "income": 1680},
          {"age_threshold": 55, "income": 1750}
        ]
      },
      "notes": "Pre-primary teachers (odgojitelji) are NOT formal civil servants but are paid through municipal collective agreements that broadly mirror civil-service progression. City of Zagreb pays slightly above national average. 3-year bachelor degree minimum."
    },
    {
      "profession": "university professor",
      "profession_hr": "sveučilišni profesor (redoviti)",
      "average_starting_age": 28,
      "average_retirement_age": 67,
      "starting_gross_monthly_income_eur": 1700,
      "peak_gross_monthly_income_eur": 3800,
      "peak_age": 60,
      "end_career_gross_monthly_income_eur": 3700,
      "income_curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"age_threshold": 28, "income": 1700, "rank": "asistent / assistant"},
          {"age_threshold": 33, "income": 2000, "rank": "poslijedoktorand / postdoc"},
          {"age_threshold": 38, "income": 2400, "rank": "docent / assistant prof"},
          {"age_threshold": 45, "income": 2900, "rank": "izvanredni / associate prof"},
          {"age_threshold": 52, "income": 3500, "rank": "redoviti / full prof"},
          {"age_threshold": 60, "income": 3800, "rank": "redoviti u trajnom zvanju / full prof tenure"}
        ]
      },
      "notes": "Habilitation-style ranks (asistent → docent → izvanredni → redoviti → redoviti u trajnom zvanju) drive sharp step increases. Many professors continue with emeritus status and external consulting after 67."
    },
    {
      "profession": "police officer",
      "profession_hr": "policajac / policijski službenik",
      "average_starting_age": 22,
      "average_retirement_age": 60,
      "starting_gross_monthly_income_eur": 1500,
      "peak_gross_monthly_income_eur": 2400,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 2350,
      "income_curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"age_threshold": 22, "income": 1500},
          {"age_threshold": 27, "income": 1700},
          {"age_threshold": 33, "income": 1900},
          {"age_threshold": 40, "income": 2150},
          {"age_threshold": 50, "income": 2400}
        ]
      },
      "notes": "Operational police benefit from 'staž s povećanim trajanjem' (12 months counted as 14-16). Special early retirement for active uniformed service is common at age 55-60. Add-ons for night work, hazardous duty, special units (Lučko, antiterrorism)."
    },
    {
      "profession": "firefighter",
      "profession_hr": "vatrogasac (profesionalni)",
      "average_starting_age": 22,
      "average_retirement_age": 57,
      "starting_gross_monthly_income_eur": 1450,
      "peak_gross_monthly_income_eur": 2200,
      "peak_age": 48,
      "end_career_gross_monthly_income_eur": 2150,
      "income_curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"age_threshold": 22, "income": 1450},
          {"age_threshold": 28, "income": 1650},
          {"age_threshold": 35, "income": 1850},
          {"age_threshold": 45, "income": 2100},
          {"age_threshold": 52, "income": 2200}
        ]
      },
      "notes": "Beneficial pension scheme: each 12 months of operational firefighting credited as 16 months. New 2024 collective agreement raised base coefficients in Zagreb and other JLS. Effective retirement around 55-58 is typical. Heavy summer wildfire season on the coast adds overtime."
    },
    {
      "profession": "military officer",
      "profession_hr": "časnik Hrvatske vojske",
      "average_starting_age": 23,
      "average_retirement_age": 55,
      "starting_gross_monthly_income_eur": 1700,
      "peak_gross_monthly_income_eur": 3000,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 3000,
      "income_curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"age_threshold": 23, "income": 1700, "rank": "poručnik / lieutenant"},
          {"age_threshold": 30, "income": 2000, "rank": "satnik / captain"},
          {"age_threshold": 38, "income": 2400, "rank": "bojnik / major"},
          {"age_threshold": 45, "income": 2700, "rank": "pukovnik / colonel"},
          {"age_threshold": 50, "income": 3000, "rank": "brigadir+ / general officer"}
        ]
      },
      "notes": "Beneficial pension: every 12 months counts as 14-18. Mandatory retirement ages fixed by rank (typically 53-60). NATO and KFOR/UN deployments add deployment allowances. War-veteran pension supplements possible."
    },
    {
      "profession": "judge",
      "profession_hr": "sudac",
      "average_starting_age": 32,
      "average_retirement_age": 70,
      "starting_gross_monthly_income_eur": 2700,
      "peak_gross_monthly_income_eur": 4800,
      "peak_age": 60,
      "end_career_gross_monthly_income_eur": 4700,
      "income_curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"age_threshold": 32, "income": 2700, "court": "općinski / municipal"},
          {"age_threshold": 40, "income": 3300, "court": "županijski / county"},
          {"age_threshold": 50, "income": 4000, "court": "Visoki sud / high court"},
          {"age_threshold": 58, "income": 4800, "court": "Vrhovni / supreme"}
        ]
      },
      "notes": "Per Judges' Salary Act: salary = base × coefficient × (1 + 0.005 × years_of_service, max 20%). 2021 EU comparison: starting gross ~€29,020/year, ratio to national average ~1.9 (in line with EU median). Mandatory retirement at 70."
    },
    {
      "profession": "public administrator",
      "profession_hr": "državni / javni službenik (administrator)",
      "average_starting_age": 24,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1400,
      "peak_gross_monthly_income_eur": 2200,
      "peak_age": 55,
      "end_career_gross_monthly_income_eur": 2200,
      "income_curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"age_threshold": 24, "income": 1400},
          {"age_threshold": 30, "income": 1550},
          {"age_threshold": 38, "income": 1750},
          {"age_threshold": 48, "income": 2000},
          {"age_threshold": 55, "income": 2200}
        ]
      },
      "notes": "State/civil service; coefficient-driven. February 2025 collective-agreement update raised base by 3% + another 3% in September. 50% night-work uplift, retirement severance 2.5x base. Significantly compressed pay scale."
    },
    {
      "profession": "software developer",
      "profession_hr": "programer / softverski inženjer",
      "average_starting_age": 22,
      "average_retirement_age": 60,
      "starting_gross_monthly_income_eur": 1700,
      "peak_gross_monthly_income_eur": 5200,
      "peak_age": 38,
      "end_career_gross_monthly_income_eur": 4800,
      "income_curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 2.4,
        "scale_theta": 7.0,
        "amplitude": 3700,
        "baseline": 1700,
        "formula": "income(age) = baseline + amplitude * gamma_pdf(age - 22, k, theta) / gamma_pdf_max"
      },
      "notes": "IT is highest-paying private sector. Levels.fyi: avg total comp €33.5k; top firms (Microblink, Infobip, Rimac, Span, Five) up to €60k+ gross. Junior-to-senior in 5-7 years. Brain drain to Germany/Ireland; many work remotely for foreign employers via paušalni obrt or doo. Many leave the field by 50 (move to management or lifestyle change)."
    },
    {
      "profession": "IT support technician",
      "profession_hr": "IT tehnička podrška",
      "average_starting_age": 21,
      "average_retirement_age": 63,
      "starting_gross_monthly_income_eur": 1300,
      "peak_gross_monthly_income_eur": 2700,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 2500,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1300,
        "b": 700,
        "formula": "income(age) = a + b * ln(age - 21 + 1)"
      },
      "notes": "Often vocational-school entry (3-year IT technician). Wide range; senior sysadmins/cloud admins at upper end. MojaPlaca: 80% of IT support specialists earn €1,400–€3,700 gross."
    },
    {
      "profession": "data analyst",
      "profession_hr": "analitičar podataka",
      "average_starting_age": 24,
      "average_retirement_age": 62,
      "starting_gross_monthly_income_eur": 1700,
      "peak_gross_monthly_income_eur": 4500,
      "peak_age": 40,
      "end_career_gross_monthly_income_eur": 4200,
      "income_curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 2.2,
        "scale_theta": 7.5,
        "amplitude": 3000,
        "baseline": 1700,
        "formula": "income(age) = baseline + amplitude * gamma_pdf(age - 24, k, theta) / gamma_pdf_max"
      },
      "notes": "Banking and telecom (Erste, RBA, Hrvatski Telekom, A1) heavy users. Steeper progression than support roles; ML/AI specialists at top end. ERI: €47.5k gross/yr average."
    },
    {
      "profession": "network engineer",
      "profession_hr": "mrežni inženjer",
      "average_starting_age": 23,
      "average_retirement_age": 62,
      "starting_gross_monthly_income_eur": 1600,
      "peak_gross_monthly_income_eur": 3800,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 3600,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1600,
        "b": 950,
        "formula": "income(age) = a + b * ln(age - 23 + 1)"
      },
      "notes": "Telecom operators (HT, A1, Telemach), financial sector, datacenters. Cisco/Juniper certifications drive premia. Less sharp peak than software dev."
    },
    {
      "profession": "civil engineer",
      "profession_hr": "građevinski inženjer",
      "average_starting_age": 24,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1700,
      "peak_gross_monthly_income_eur": 3700,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 3500,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1700,
        "b": 950,
        "formula": "income(age) = a + b * ln(age - 24 + 1)"
      },
      "notes": "EU funds (NRRP, cohesion) drive demand; Pelješac bridge, post-earthquake reconstruction (Zagreb 2020, Petrinja 2020). Licensed engineers (ovlašteni inženjer) command premium; many own consultancies/projektni biroi."
    },
    {
      "profession": "mechanical engineer",
      "profession_hr": "strojarski inženjer",
      "average_starting_age": 24,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1650,
      "peak_gross_monthly_income_eur": 3500,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 3300,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1650,
        "b": 880,
        "formula": "income(age) = a + b * ln(age - 24 + 1)"
      },
      "notes": "Automotive (Rimac), defense (HS Produkt), shipbuilding (Brodosplit, Uljanik successors), HVAC (Klima Oprema). Strong demand; relatively flat senior pay vs. IT due to less brain drain pressure."
    },
    {
      "profession": "electrical engineer",
      "profession_hr": "elektrotehnički inženjer",
      "average_starting_age": 24,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1700,
      "peak_gross_monthly_income_eur": 3700,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 3500,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1700,
        "b": 920,
        "formula": "income(age) = a + b * ln(age - 24 + 1)"
      },
      "notes": "HEP (electricity utility), Končar, telecoms. Power-systems engineers heavily in demand. Worldsalaries/MojaPlaca: senior €2,000-2,300 gross/month, top-end above €3,500."
    },
    {
      "profession": "architect",
      "profession_hr": "arhitekt",
      "average_starting_age": 25,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1500,
      "peak_gross_monthly_income_eur": 3200,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 3000,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1500,
        "b": 850,
        "formula": "income(age) = a + b * ln(age - 25 + 1)"
      },
      "notes": "5-year integrated programme. Self-employment (vlastiti biro) common. Coastal-tourism construction boom and reconstruction work drive demand. Licensed architect (ovlašteni arhitekt) status required for most stamps."
    },
    {
      "profession": "plumber",
      "profession_hr": "vodoinstalater",
      "average_starting_age": 19,
      "average_retirement_age": 62,
      "starting_gross_monthly_income_eur": 1100,
      "peak_gross_monthly_income_eur": 2200,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 2000,
      "income_curve_type": "early_peak_decline",
      "curve_parameters": {
        "rise_slope": 45,
        "peak_age": 45,
        "decline_slope": -12,
        "baseline": 1100,
        "peak_value": 2200
      },
      "notes": "HZZ shortage occupation (Pannonian, Adriatic, Zagreb regions). Many self-employed via obrt. Coastal high-season earnings substantially above national average. Physical wear after 50; long-service pension at 60+41yrs common."
    },
    {
      "profession": "electrician",
      "profession_hr": "elektroinstalater",
      "average_starting_age": 19,
      "average_retirement_age": 62,
      "starting_gross_monthly_income_eur": 1150,
      "peak_gross_monthly_income_eur": 2400,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 2150,
      "income_curve_type": "early_peak_decline",
      "curve_parameters": {
        "rise_slope": 50,
        "peak_age": 45,
        "decline_slope": -10,
        "baseline": 1150,
        "peak_value": 2400
      },
      "notes": "MojaPlaca: 80% of electricians €975–€2,284 net (~€1,400-€3,200 gross). HZZ shortage occupation. Solar-PV boom + EU funds driving renewables work. Master craftsman (majstor) status increases earnings."
    },
    {
      "profession": "carpenter",
      "profession_hr": "tesar / stolar",
      "average_starting_age": 19,
      "average_retirement_age": 62,
      "starting_gross_monthly_income_eur": 1050,
      "peak_gross_monthly_income_eur": 1900,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1700,
      "income_curve_type": "early_peak_decline",
      "curve_parameters": {
        "rise_slope": 38,
        "peak_age": 45,
        "decline_slope": -15,
        "baseline": 1050,
        "peak_value": 1900
      },
      "notes": "Croatia Week (2025): carpenter range €905–€1,590 net. Construction-phase carpenters (tesari) and joiners (stolari) treated together. HZZ shortage occupation. Construction sector counts as beneficial-staff trade in some hazardous roles."
    },
    {
      "profession": "mason / bricklayer",
      "profession_hr": "zidar",
      "average_starting_age": 19,
      "average_retirement_age": 60,
      "starting_gross_monthly_income_eur": 1050,
      "peak_gross_monthly_income_eur": 1850,
      "peak_age": 42,
      "end_career_gross_monthly_income_eur": 1500,
      "income_curve_type": "early_peak_decline",
      "curve_parameters": {
        "rise_slope": 40,
        "peak_age": 42,
        "decline_slope": -22,
        "baseline": 1050,
        "peak_value": 1850
      },
      "notes": "Major shortage post-2020 earthquakes (Zagreb, Petrinja). Heavy reliance on imported labour from BiH and third countries. Construction trade qualifies for beneficial pension (12 months → 14 months) for most physical roles. Effective retirement around 60 due to physical strain."
    },
    {
      "profession": "welder",
      "profession_hr": "zavarivač",
      "average_starting_age": 20,
      "average_retirement_age": 60,
      "starting_gross_monthly_income_eur": 1100,
      "peak_gross_monthly_income_eur": 2200,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1900,
      "income_curve_type": "early_peak_decline",
      "curve_parameters": {
        "rise_slope": 45,
        "peak_age": 45,
        "decline_slope": -20,
        "baseline": 1100,
        "peak_value": 2200
      },
      "notes": "Shipbuilding, metallurgy, oil/gas. Heavy beneficial-staff coverage in shipyards and foundries (12 months → 15-16 months). Certified TIG/MIG welders earn premium. Many work abroad (Germany, Norway, Netherlands)."
    },
    {
      "profession": "auto mechanic",
      "profession_hr": "automehaničar",
      "average_starting_age": 19,
      "average_retirement_age": 63,
      "starting_gross_monthly_income_eur": 1100,
      "peak_gross_monthly_income_eur": 1950,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1850,
      "income_curve_type": "early_peak_decline",
      "curve_parameters": {
        "rise_slope": 35,
        "peak_age": 45,
        "decline_slope": -8,
        "baseline": 1100,
        "peak_value": 1950
      },
      "notes": "Adorio.hr: avg net €1,170 (~€1,650 gross). HZZ shortage occupation. Brand-authorised dealerships (Mercedes, Porsche Inter Auto, Auto Hrvatska) pay better than independent shops. Senior diagnostic technicians the top earners."
    },
    {
      "profession": "painter / decorator",
      "profession_hr": "soboslikar / ličilac",
      "average_starting_age": 19,
      "average_retirement_age": 62,
      "starting_gross_monthly_income_eur": 1000,
      "peak_gross_monthly_income_eur": 1700,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1500,
      "income_curve_type": "early_peak_decline",
      "curve_parameters": {
        "rise_slope": 30,
        "peak_age": 45,
        "decline_slope": -18,
        "baseline": 1000,
        "peak_value": 1700
      },
      "notes": "Often self-employed (obrt); cash-economy element underreported. Construction shortage occupation. Effective retirement around 62 for physical reasons."
    },
    {
      "profession": "waiter",
      "profession_hr": "konobar",
      "average_starting_age": 19,
      "average_retirement_age": 63,
      "starting_gross_monthly_income_eur": 950,
      "peak_gross_monthly_income_eur": 1700,
      "peak_age": 40,
      "end_career_gross_monthly_income_eur": 1500,
      "income_curve_type": "early_peak_decline",
      "curve_parameters": {
        "rise_slope": 35,
        "peak_age": 40,
        "decline_slope": -10,
        "baseline": 950,
        "peak_value": 1700
      },
      "notes": "Heavy seasonality: coastal high-season (June-Sept) earnings can double winter levels. Tips not formally captured in salary data — actual income in Dubrovnik/Hvar/Rovinj substantially higher. HZZ shortage occupation; growing reliance on Filipino, Nepali, Indian workers."
    },
    {
      "profession": "chef / cook",
      "profession_hr": "kuhar",
      "average_starting_age": 20,
      "average_retirement_age": 63,
      "starting_gross_monthly_income_eur": 1100,
      "peak_gross_monthly_income_eur": 2400,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 2200,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1100,
        "b": 600,
        "formula": "income(age) = a + b * ln(age - 20 + 1)"
      },
      "notes": "Wide spread: line cooks at €1,100-€1,400, head chefs in 4*/5* hotels and Michelin-recommended restaurants €3,000-€5,000+. MojaPlaca: chef gross €1,044–€2,747 net. Chef shortage particularly acute on coast."
    },
    {
      "profession": "hairdresser",
      "profession_hr": "frizer",
      "average_starting_age": 19,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 950,
      "peak_gross_monthly_income_eur": 1600,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1500,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 950,
        "b": 380,
        "formula": "income(age) = a + b * ln(age - 19 + 1)"
      },
      "notes": "Predominantly self-employed (obrt) or small salons. Reported gross often understates true earnings (cash + tips). Salon owners earn well above employed hairdressers."
    },
    {
      "profession": "beautician",
      "profession_hr": "kozmetičar",
      "average_starting_age": 20,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 950,
      "peak_gross_monthly_income_eur": 1550,
      "peak_age": 42,
      "end_career_gross_monthly_income_eur": 1450,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 950,
        "b": 350,
        "formula": "income(age) = a + b * ln(age - 20 + 1)"
      },
      "notes": "Similar profile to hairdressers; mostly self-employed. Coastal wellness/spa demand drives higher earnings in season."
    },
    {
      "profession": "retail salesperson",
      "profession_hr": "prodavač",
      "average_starting_age": 19,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1000,
      "peak_gross_monthly_income_eur": 1500,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 1500,
      "income_curve_type": "plateau",
      "curve_parameters": {
        "rise_end_age": 30,
        "rise_slope": 45,
        "plateau_value": 1500,
        "baseline": 1000
      },
      "notes": "Floor in minimum wage (€970-€1,050 gross). Major retailers (Konzum, Lidl, Spar, Plodine, Kaufland) pay near minimum, with limited progression. Store managers earn €1,800-€2,400."
    },
    {
      "profession": "cashier",
      "profession_hr": "blagajnik (na blagajni u trgovini)",
      "average_starting_age": 19,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 970,
      "peak_gross_monthly_income_eur": 1350,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1350,
      "income_curve_type": "plateau",
      "curve_parameters": {
        "rise_end_age": 30,
        "rise_slope": 30,
        "plateau_value": 1350,
        "baseline": 970
      },
      "notes": "Compressed wage, often at minimum wage. Limited progression. Wikipedia/MoF data: ~50,000 workers received minimum wage in 2025."
    },
    {
      "profession": "truck driver",
      "profession_hr": "vozač kamiona",
      "average_starting_age": 24,
      "average_retirement_age": 62,
      "starting_gross_monthly_income_eur": 1300,
      "peak_gross_monthly_income_eur": 2300,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 2150,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1300,
        "b": 500,
        "formula": "income(age) = a + b * ln(age - 24 + 1)"
      },
      "notes": "International drivers earn premium (per-diem allowances, tax-favoured). Long-haul transport in EU cohort qualifies for partial beneficial-staff status. ERI: avg €17.8k gross/yr (~€2,000/mo with allowances)."
    },
    {
      "profession": "bus driver",
      "profession_hr": "vozač autobusa",
      "average_starting_age": 26,
      "average_retirement_age": 62,
      "starting_gross_monthly_income_eur": 1200,
      "peak_gross_monthly_income_eur": 2000,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 1950,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1200,
        "b": 380,
        "formula": "income(age) = a + b * ln(age - 26 + 1)"
      },
      "notes": "Public urban transport (ZET in Zagreb) pays via collective agreement; intercity (Autotrans, Arriva, Čazmatrans) similar. Beneficial-staff coverage (12 months → 14 months) for revenue traffic."
    },
    {
      "profession": "taxi driver",
      "profession_hr": "taksist",
      "average_starting_age": 30,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1100,
      "peak_gross_monthly_income_eur": 1800,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 1700,
      "income_curve_type": "plateau",
      "curve_parameters": {
        "rise_end_age": 40,
        "rise_slope": 70,
        "plateau_value": 1800,
        "baseline": 1100
      },
      "notes": "Ride-hailing (Bolt, Uber via local partners) reshaped market. Mostly self-employed / paušalni obrt. Reported income understates; coastal/Zagreb summer earnings significantly higher."
    },
    {
      "profession": "ship captain / maritime officer",
      "profession_hr": "pomorski časnik / kapetan broda",
      "average_starting_age": 25,
      "average_retirement_age": 60,
      "starting_gross_monthly_income_eur": 2500,
      "peak_gross_monthly_income_eur": 7500,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 7000,
      "income_curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 2.6,
        "scale_theta": 8.0,
        "amplitude": 5500,
        "baseline": 2500,
        "formula": "income(age) = baseline + amplitude * gamma_pdf(age - 25, k, theta) / gamma_pdf_max"
      },
      "notes": "Croatian seafarers heavily employed on foreign-flag merchant fleet (German, Greek, Norwegian operators). Pomorski (seafarer) tax regime: very favourable, near tax-free if 183+ days at sea. Maritime fishing & merchant work qualifies for beneficial-staff scheme. Captain's pay above is rough average; large vessels and tankers pay $8k-15k/month. Effective retirement around 55-60."
    },
    {
      "profession": "farmer",
      "profession_hr": "poljoprivrednik / OPG",
      "average_starting_age": 25,
      "average_retirement_age": 67,
      "starting_gross_monthly_income_eur": 900,
      "peak_gross_monthly_income_eur": 1500,
      "peak_age": 55,
      "end_career_gross_monthly_income_eur": 1400,
      "income_curve_type": "plateau",
      "curve_parameters": {
        "rise_end_age": 45,
        "rise_slope": 30,
        "plateau_value": 1500,
        "baseline": 900
      },
      "notes": "OPG (obiteljsko poljoprivredno gospodarstvo) family-farm structure dominant. Large variance: livestock and viticulture in Istria/Slavonia higher; subsistence smallholders much lower. Reported income understated. EU CAP subsidies a major income component (€2,000-€20,000/year typical). Farmer becomes profit-tax payer above €1M turnover. Continue working past statutory age routinely."
    },
    {
      "profession": "fisherman",
      "profession_hr": "ribar (pomorski)",
      "average_starting_age": 22,
      "average_retirement_age": 58,
      "starting_gross_monthly_income_eur": 1100,
      "peak_gross_monthly_income_eur": 1900,
      "peak_age": 42,
      "end_career_gross_monthly_income_eur": 1600,
      "income_curve_type": "early_peak_decline",
      "curve_parameters": {
        "rise_slope": 40,
        "peak_age": 42,
        "decline_slope": -25,
        "baseline": 1100,
        "peak_value": 1900
      },
      "notes": "Maritime fishing (pomorski ribar) explicitly listed in beneficial-staff scheme: 12 months → 14-15 months. Effective retirement around 55-58. Boat owners/captains do better than crew. Heavy seasonal variation; many also do tourism (charter fishing) on the side."
    },
    {
      "profession": "forestry worker",
      "profession_hr": "šumski radnik",
      "average_starting_age": 21,
      "average_retirement_age": 60,
      "starting_gross_monthly_income_eur": 1100,
      "peak_gross_monthly_income_eur": 1850,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1650,
      "income_curve_type": "early_peak_decline",
      "curve_parameters": {
        "rise_slope": 35,
        "peak_age": 45,
        "decline_slope": -18,
        "baseline": 1100,
        "peak_value": 1850
      },
      "notes": "Hrvatske šume d.o.o. (state forestry) is the main employer. Forestry work explicitly in beneficial-staff scheme (12 months → 14-15 months). Effective retirement well below statutory."
    },
    {
      "profession": "hotel manager",
      "profession_hr": "voditelj hotela / direktor hotela",
      "average_starting_age": 28,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 2000,
      "peak_gross_monthly_income_eur": 4500,
      "peak_age": 48,
      "end_career_gross_monthly_income_eur": 4200,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 2000,
        "b": 1100,
        "formula": "income(age) = a + b * ln(age - 28 + 1)"
      },
      "notes": "Major chains (Valamar, Maistra, Aminess, Plava Laguna, Jadran, Falkensteiner) pay best. Performance bonuses tied to RevPAR. Coastal cluster — heavy seasonal pressure. Senior managers in 5* properties at top of range."
    },
    {
      "profession": "tour guide",
      "profession_hr": "turistički vodič",
      "average_starting_age": 25,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1100,
      "peak_gross_monthly_income_eur": 2000,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1900,
      "income_curve_type": "plateau",
      "curve_parameters": {
        "rise_end_age": 40,
        "rise_slope": 60,
        "plateau_value": 2000,
        "baseline": 1100
      },
      "notes": "Annualised — actual reality is intense seasonal earnings (June-Oct €3,000-€5,000/month) with low/zero winter income. Self-employed as obrt or paušalni obrt. License required (državni ispit). Most concentrated in Dubrovnik, Split, Plitvice, Zagreb, Pula."
    },
    {
      "profession": "hotel receptionist",
      "profession_hr": "hotelski recepcionar",
      "average_starting_age": 22,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1100,
      "peak_gross_monthly_income_eur": 1700,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1650,
      "income_curve_type": "plateau",
      "curve_parameters": {
        "rise_end_age": 35,
        "rise_slope": 55,
        "plateau_value": 1700,
        "baseline": 1100
      },
      "notes": "MojaPlaca: 80% of receptionists earn €884–€1,288 net (~€1,250-€1,800 gross). Foreign-language proficiency premium. Front-desk → reservations supervisor → front-office manager career path lifts to €2,200-€2,800."
    },
    {
      "profession": "accountant",
      "profession_hr": "računovođa",
      "average_starting_age": 23,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1300,
      "peak_gross_monthly_income_eur": 2700,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 2600,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1300,
        "b": 700,
        "formula": "income(age) = a + b * ln(age - 23 + 1)"
      },
      "notes": "Certified accountants and tax advisors above range. Lots of self-employed bookkeepers serving SMEs (knjigovodstveni servisi). Big-4 (Deloitte, KPMG, PwC, EY) Zagreb offices pay 30-50% above local market."
    },
    {
      "profession": "banker",
      "profession_hr": "bankar / zaposlenik banke",
      "average_starting_age": 23,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1400,
      "peak_gross_monthly_income_eur": 3000,
      "peak_age": 48,
      "end_career_gross_monthly_income_eur": 2800,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1400,
        "b": 850,
        "formula": "income(age) = a + b * ln(age - 23 + 1)"
      },
      "notes": "Big banks (Zagrebačka, PBZ/Intesa, Erste, OTP, RBA) dominate. Branch teller floor low; corporate banking, treasury, risk management at top end. Top corporate banking executives reach €7,500/month gross."
    },
    {
      "profession": "financial analyst",
      "profession_hr": "financijski analitičar",
      "average_starting_age": 24,
      "average_retirement_age": 63,
      "starting_gross_monthly_income_eur": 1600,
      "peak_gross_monthly_income_eur": 4000,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 3700,
      "income_curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 2.3,
        "scale_theta": 7.5,
        "amplitude": 2700,
        "baseline": 1600,
        "formula": "income(age) = baseline + amplitude * gamma_pdf(age - 24, k, theta) / gamma_pdf_max"
      },
      "notes": "ERI: avg €39k gross/yr. Banking, asset management (HANFA-supervised funds), corporate finance. CFA premium. Heavy concentration in Zagreb."
    },
    {
      "profession": "lawyer",
      "profession_hr": "odvjetnik",
      "average_starting_age": 27,
      "average_retirement_age": 70,
      "starting_gross_monthly_income_eur": 1500,
      "peak_gross_monthly_income_eur": 5000,
      "peak_age": 55,
      "end_career_gross_monthly_income_eur": 4800,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1500,
        "b": 1450,
        "formula": "income(age) = a + b * ln(age - 27 + 1)"
      },
      "notes": "Path: 5-yr law degree → odvjetnički vježbenik (3 yrs trainee, low pay) → bar exam → odvjetnik. Self-employed earnings (own practice) often well above reported salary survey. Tariffs set by Hrvatska odvjetnička komora. Top commercial lawyers in Zagreb earn far above peak figure."
    },
    {
      "profession": "notary",
      "profession_hr": "javni bilježnik",
      "average_starting_age": 35,
      "average_retirement_age": 70,
      "starting_gross_monthly_income_eur": 3000,
      "peak_gross_monthly_income_eur": 8000,
      "peak_age": 55,
      "end_career_gross_monthly_income_eur": 7500,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 3000,
        "b": 2400,
        "formula": "income(age) = a + b * ln(age - 35 + 1)"
      },
      "notes": "Highly regulated profession — fixed number of notarial offices per Ministry of Justice decree. Income comes from regulated tariffs (real estate, succession, corporate authentication). Rarely retire before 70. One of the highest-earning self-employed professions; salary surveys severely understate actual income."
    },
    {
      "profession": "journalist",
      "profession_hr": "novinar",
      "average_starting_age": 23,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1100,
      "peak_gross_monthly_income_eur": 2300,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 2100,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1100,
        "b": 530,
        "formula": "income(age) = a + b * ln(age - 23 + 1)"
      },
      "notes": "MojaPlaca: 80% earn €805-€1,530 net (~€1,150-€2,150 gross). HRT (public broadcaster) pays via civil-service-like coefficients. Print media stagnant; online and TV (Nova, RTL) better paid. Editorial roles top of range."
    },
    {
      "profession": "graphic designer",
      "profession_hr": "grafički dizajner",
      "average_starting_age": 23,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1200,
      "peak_gross_monthly_income_eur": 2500,
      "peak_age": 42,
      "end_career_gross_monthly_income_eur": 2400,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1200,
        "b": 700,
        "formula": "income(age) = a + b * ln(age - 23 + 1)"
      },
      "notes": "MojaPlaca: 80% €1,008-€1,786 net (~€1,400-€2,500 gross). Digital agencies (Bruketa&Žinić&Grey, Imago Ogilvy) top end; in-house at gaming/IT companies (Croteam, Five) higher."
    },
    {
      "profession": "musician",
      "profession_hr": "glazbenik",
      "average_starting_age": 22,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 900,
      "peak_gross_monthly_income_eur": 2200,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1800,
      "income_curve_type": "early_peak_decline",
      "curve_parameters": {
        "rise_slope": 50,
        "peak_age": 45,
        "decline_slope": -15,
        "baseline": 900,
        "peak_value": 2200
      },
      "notes": "Symphony-orchestra musicians (HNK, Zagrebačka filharmonija) are public servants on coefficient pay scale; performers and session musicians more variable. Coastal-summer gig market substantial. Highly skewed distribution — top performers earn far more, most far less."
    },
    {
      "profession": "actor",
      "profession_hr": "glumac",
      "average_starting_age": 24,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1100,
      "peak_gross_monthly_income_eur": 2500,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 2300,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1100,
        "b": 600,
        "formula": "income(age) = a + b * ln(age - 24 + 1)"
      },
      "notes": "HNK Zagreb, HNK Split, ZeKaeM, etc. permanent ensemble actors paid by coefficient. TV/film work and dubbing (sinkronizacija) supplements income. Highly skewed — celebrities far above this curve."
    },
    {
      "profession": "warehouse worker",
      "profession_hr": "skladišni radnik / skladištar",
      "average_starting_age": 20,
      "average_retirement_age": 63,
      "starting_gross_monthly_income_eur": 1000,
      "peak_gross_monthly_income_eur": 1500,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1450,
      "income_curve_type": "plateau",
      "curve_parameters": {
        "rise_end_age": 35,
        "rise_slope": 35,
        "plateau_value": 1500,
        "baseline": 1000
      },
      "notes": "Rapid growth sector with logistics hubs (Lidl, dm, Plodine warehouses; cargo at Pleso, Rijeka port). Forklift operators slightly above. Limited progression for non-supervisors."
    },
    {
      "profession": "delivery driver",
      "profession_hr": "dostavljač",
      "average_starting_age": 22,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1050,
      "peak_gross_monthly_income_eur": 1500,
      "peak_age": 40,
      "end_career_gross_monthly_income_eur": 1450,
      "income_curve_type": "plateau",
      "curve_parameters": {
        "rise_end_age": 32,
        "rise_slope": 45,
        "plateau_value": 1500,
        "baseline": 1050
      },
      "notes": "Wolt/Glovo couriers — many on paušalni obrt or service contract. Parcel delivery (DPD, GLS, HP-Express, Overseas Express). Limited career progression."
    },
    {
      "profession": "factory worker",
      "profession_hr": "tvornički radnik",
      "average_starting_age": 19,
      "average_retirement_age": 62,
      "starting_gross_monthly_income_eur": 1000,
      "peak_gross_monthly_income_eur": 1500,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1450,
      "income_curve_type": "plateau",
      "curve_parameters": {
        "rise_end_age": 35,
        "rise_slope": 35,
        "plateau_value": 1500,
        "baseline": 1000
      },
      "notes": "Wide variation across sectors. Wearing-apparel manufacturing pays lowest in Croatia (DZS Nov 2025: gross €1,277). Pharma manufacturing pays much higher (Pliva, Belupo, JGL). Heavy industry workers may qualify for beneficial pension."
    },
    {
      "profession": "machine operator",
      "profession_hr": "operater stroja",
      "average_starting_age": 20,
      "average_retirement_age": 62,
      "starting_gross_monthly_income_eur": 1100,
      "peak_gross_monthly_income_eur": 1900,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1800,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1100,
        "b": 380,
        "formula": "income(age) = a + b * ln(age - 20 + 1)"
      },
      "notes": "CNC and other skilled operators above range. Automotive parts (Yazaki, AD Plastik, Cimos), pharma packaging, food processing. Heavy-industry operators may have beneficial-staff status."
    },
    {
      "profession": "quality control inspector",
      "profession_hr": "kontrolor kvalitete",
      "average_starting_age": 23,
      "average_retirement_age": 63,
      "starting_gross_monthly_income_eur": 1300,
      "peak_gross_monthly_income_eur": 2200,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 2150,
      "income_curve_type": "logarithmic",
      "curve_parameters": {
        "a": 1300,
        "b": 470,
        "formula": "income(age) = a + b * ln(age - 23 + 1)"
      },
      "notes": "ISO/IATF certifications drive premium. Pharma and automotive QC at top end."
    },
    {
      "profession": "professional footballer",
      "profession_hr": "profesionalni nogometaš (HNL)",
      "average_starting_age": 18,
      "average_retirement_age": 35,
      "starting_gross_monthly_income_eur": 1500,
      "peak_gross_monthly_income_eur": 12000,
      "peak_age": 28,
      "end_career_gross_monthly_income_eur": 5000,
      "income_curve_type": "early_peak_decline",
      "curve_parameters": {
        "rise_slope": 1100,
        "peak_age": 28,
        "decline_slope": -1000,
        "baseline": 1500,
        "peak_value": 12000
      },
      "notes": "Heavily skewed distribution — most HNL players earn €1,500-€5,000/month gross. Dinamo and Hajduk top earners reach €40,000-€80,000/month for star players. Croatian internationals abroad (Modrić, Brozović, Kovačić) earn millions but are not representative. Effective career end at ~33-37; second careers (coaching, media) fill remaining working life."
    },
    {
      "profession": "cleaner",
      "profession_hr": "spremačica / čistač",
      "average_starting_age": 25,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 970,
      "peak_gross_monthly_income_eur": 1300,
      "peak_age": 50,
      "end_career_gross_monthly_income_eur": 1300,
      "income_curve_type": "plateau",
      "curve_parameters": {
        "rise_end_age": 35,
        "rise_slope": 25,
        "plateau_value": 1300,
        "baseline": 970
      },
      "notes": "Almost always at minimum wage. Limited progression unless to supervisory/team-leader role. Heavy reliance on third-country labour in coastal hospitality housekeeping."
    },
    {
      "profession": "security guard",
      "profession_hr": "zaštitar",
      "average_starting_age": 25,
      "average_retirement_age": 63,
      "starting_gross_monthly_income_eur": 1050,
      "peak_gross_monthly_income_eur": 1500,
      "peak_age": 45,
      "end_career_gross_monthly_income_eur": 1450,
      "income_curve_type": "plateau",
      "curve_parameters": {
        "rise_end_age": 35,
        "rise_slope": 30,
        "plateau_value": 1500,
        "baseline": 1050
      },
      "notes": "Licensed via MUP. Major firms (Securitas, Sokol Marić, Klemm Sigurnost). Armed-guard, money-transport and bank-vault roles pay premium."
    },
    {
      "profession": "social worker",
      "profession_hr": "socijalni radnik",
      "average_starting_age": 24,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1300,
      "peak_gross_monthly_income_eur": 2000,
      "peak_age": 55,
      "end_career_gross_monthly_income_eur": 2000,
      "income_curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"age_threshold": 24, "income": 1300},
          {"age_threshold": 30, "income": 1450},
          {"age_threshold": 38, "income": 1650},
          {"age_threshold": 48, "income": 1850},
          {"age_threshold": 55, "income": 2000}
        ]
      },
      "notes": "Public social-care system (Centri za socijalnu skrb, now reorganised into HZSR). Civil-service coefficients. Shortage profession; pay rises in 2024-2025 collective agreement."
    },
    {
      "profession": "librarian",
      "profession_hr": "knjižničar",
      "average_starting_age": 25,
      "average_retirement_age": 65,
      "starting_gross_monthly_income_eur": 1300,
      "peak_gross_monthly_income_eur": 1900,
      "peak_age": 55,
      "end_career_gross_monthly_income_eur": 1900,
      "income_curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"age_threshold": 25, "income": 1300},
          {"age_threshold": 32, "income": 1450},
          {"age_threshold": 42, "income": 1650},
          {"age_threshold": 52, "income": 1850},
          {"age_threshold": 60, "income": 1900}
        ]
      },
      "notes": "Public-library and university-library positions are civil-servant equivalents; school libraries follow education collective agreement. MA in Library Science required for full diplomirani knjižničar status."
    },
    {
      "profession": "scientist / researcher",
      "profession_hr": "znanstvenik / istraživač",
      "average_starting_age": 26,
      "average_retirement_age": 67,
      "starting_gross_monthly_income_eur": 1500,
      "peak_gross_monthly_income_eur": 3200,
      "peak_age": 55,
      "end_career_gross_monthly_income_eur": 3100,
      "income_curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"age_threshold": 26, "income": 1500, "rank": "asistent"},
          {"age_threshold": 32, "income": 1900, "rank": "viši asistent / postdoc"},
          {"age_threshold": 38, "income": 2300, "rank": "znanstveni suradnik"},
          {"age_threshold": 48, "income": 2800, "rank": "viši znanstveni suradnik"},
          {"age_threshold": 55, "income": 3200, "rank": "znanstveni savjetnik"}
        ]
      },
      "notes": "Institut Ruđer Bošković, IRB Split, IFS, etc. Career follows public scientific titles (asistent → znanstveni novak → znanstveni suradnik → viši znanstveni suradnik → znanstveni savjetnik). EU project participation (Horizon Europe) supplements via project bonuses. Worldsalaries: average research scientist €271k HRK/yr (~€36k EUR ~€3,000/mo)."
    }
  ]
}
```

## 4. Notes on Curve-Type Rationale

The dataset uses a curve typology consistent with the Belgium reference. The choice for each profession reflects how Croatian institutional features (collective agreements, public-sector coefficients, beneficial pension scheme, brain drain, tourism seasonality) shape lifetime earnings.

- **`step`** — Used for civil-service and quasi-civil-service careers where pay is fixed by `osnovica × koeficijent složenosti` plus an automatic 0.5%/year-of-service bonus capped at 20%, and where promotion to formal ranks (docent, judge of higher court, znanstveni savjetnik) creates discontinuous jumps. Examples: judges, military officers, university professors, primary/secondary teachers, social workers, librarians, nurses, public administrators, scientists/researchers, police officers, firefighters. The OECD note that Croatia has one of the lowest top-of-scale-to-start-of-scale ratios for teachers (~1.19) is what makes step the right shape rather than a smooth curve — increments are small and infrequent, so the real wage path is "flat with discrete jumps".

- **`logarithmic`** — Used where private-sector skill premium accumulates roughly with diminishing returns in age/experience: most engineers, accountants, chefs, IT support, network engineers, civil engineers, mechanical engineers, electrical engineers, architects, lawyers, notaries, dentists, GP doctors, pharmacists, physiotherapists, journalists, graphic designers, actors, hotel managers, machine operators, quality controllers, bus drivers, truck drivers. Formula: `income(age) = a + b·ln(age − start_age + 1)`.

- **`gamma`** — Used where there is a clear early peak followed by a long plateau or modest decline, but without the dramatic post-peak crash typical of physical trades. Captures the "rapid early career rise → mid-career peak → flat" arc characteristic of Croatian IT (driven by brain-drain retention) and high-skill private specialist work. Examples: software developer, data analyst, specialist doctor, financial analyst, ship captain. Parameters: shape `k`, scale `θ`, amplitude (peak above baseline), baseline (entry-level floor).

- **`piecewise_linear`** — Reserved as an option for any profession where the user wants to fit explicit (age, income) breakpoints; not heavily used in this Croatia dataset since most progressions fit `step` or `logarithmic` better, but the schema field is reserved.

- **`plateau`** — Used where income rises quickly to a low ceiling then flattens for the rest of the career. Typical of minimum-wage-anchored roles and small-scale self-employment with limited scale: cleaner, cashier, retail salesperson, taxi driver, warehouse worker, delivery driver, factory worker, security guard, farmer, tour guide (annualised), hotel receptionist.

- **`early_peak_decline`** — Used where physical wear genuinely reduces capacity (and therefore earnings) after a mid-career peak, or where market value depends on physical/biological factors. Examples: most manual trades (plumber, electrician, carpenter, mason, welder, painter), fisherman, forestry worker, auto mechanic, waiter, musician, professional footballer. The footballer is the canonical case — earnings collapse after age ~33. Parameters: rise slope (€/year up to peak), peak age, decline slope (€/year after peak, negative), baseline (entry), peak value.

The `notes` field for each profession explains the choice and any Croatia-specific factors — collective-agreement coefficients, beneficial pension scheme, brain drain effects, tourism seasonality, EU-fund tailwinds, regional Zagreb-vs-rural differentials, public/private-sector dynamics — that justify the curve shape and parameter values.

This dataset is calibrated for the **2024–2025 Croatian wage reality** and should be re-anchored every 1–2 years given that nominal Croatian wages are growing 9–13% year-on-year (DZS 2025) and the minimum wage is rising at a similar clip. For long-horizon ICM projections, applying a 4–6% annual nominal growth assumption to all incomes is reasonable absent further information.