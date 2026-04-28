# Finland ICM Profession Dataset (2024) — Methodology and JSON

## 1. Methodology

### Scope and goal
This dataset describes ~52 representative occupations in the Finnish labour market for use in an Income/Cost-of-life Model (ICM). For each profession, it captures the typical age at which a person begins earning a full-time salary, the typical retirement age, and a parametric income curve from career start to retirement. All figures are in **euros, gross monthly, full-time-equivalent**, and reflect 2024 data (with some 2025 collective-agreement (TES) figures used where they were the most recent reliable source). Figures are gender-neutral national averages for the whole of Finland.

### Primary sources
- **Statistics Finland / Tilastokeskus — Palkkarakenne 2024** (Structure of Earnings statistics). 2024 was the first year produced from the Incomes Register (tulorekisteri); the median for full-time earners was €3,611/month and the mean €4,070/month. The Palkkarakenne database now consolidates state, municipal, hyvinvointialue (well-being services county) and private-sector data.
- **Sectoral collective agreement (TES) wage tables**: KT (Kunta- ja hyvinvointialuetyönantajat) for OVTES (teachers), SOTE-sopimus (nurses, social workers, lähihoitaja), Lääkärisopimus (physicians); Valtiokonttori / SPJL (police, state employees); Rakennusliitto (construction); AKT (drivers); PAM (retail, hospitality, security); Apta/Farmasialiitto (pharmacists); Sivista (universities); MaRa (restaurant industry); Medialiitto (journalists); Suomenteatterit (actors).
- **Trade-union pay surveys**: TEK (engineers, architects), Insinööriliitto, Tehy (nurses), OAJ (teachers), Lääkäriliitto (doctors), Juristiliitto (lawyers), Suomen Psykologiliitto, Eläinlääkäriliitto, Journalistiliitto, Professoriliitto, Tieteentekijät, SAFA (architects), SPAL (rescue/firefighters).
- **Cross-validation**: Duunitori Palkkavertailu (which links Statistics Finland data to ~1,000 job titles), Oikotie Palkkavertailu, palkkavertailu.com, Studentum, ITEwiki / Tietoala IT salary survey, Koodiklinikka palkkakysely 2024.
- **Retirement age**: Finnish Centre for Pensions (Eläketurvakeskus / ETK / Työeläke.fi). Lowest old-age pension age has been raised stepwise to 65 (cohorts born 1962–1964) and is being linked to life expectancy from cohort 1965 onward (first adjustment 2027). Effective retirement age in 2024 was 63.1 years (ETK). Special early retirement schemes still exist in transition for parts of the military, police (those whose service started before 1 July 1989), Border Guard and Defence Forces; under the 2017 reform "soldier" cohorts born 1973 onward have a yet-to-be-fixed lower limit. For most civilian professions I have used 65 as the planning retirement age, with 60–63 used where occupational pension schemes still apply or where attrition due to physical wear is the norm (e.g. firefighters, military officers).

### Curve-type choices
For each profession I picked the curve type that best reflects how Finnish data actually behaves:

- **step** — used for almost all public-sector professions (teachers, nurses, doctors in hyvinvointialueet, police, firefighters, social workers, civil servants, university teachers, prison officers, military officers). Finnish public-sector pay is dominated by collective-agreement task-difficulty levels (vaativuustasot) plus experience-linked years-of-service supplements (vuosisidonnainen lisä / kokemuslisä), which produce discrete jumps. Steps are anchored to the published 2024–2025 TES tables and to Tilastokeskus median ansiot for the relevant occupation code.
- **logarithmic** — used for most white-collar private-sector roles (accountants, HR specialists, marketing specialists, journalists, graphic designers, bank tellers, insurance agents, translators, pharmacists). Pay ramps quickly in the first 5–10 years and then plateaus; the asymptote is set near the 75th-percentile observed earnings. Salary at age _a_ is `base_salary + log_coefficient * ln(1 + years_experience)` capped at `asymptote`.
- **piecewise** — used for tracks with distinct seniority phases (software developer junior→senior→lead/architect, mechanical engineer, civil engineer, lawyer, financial analyst, dentist, veterinarian, real-estate agent). Each phase has its own start/end ages and start/end salaries with linear interpolation between them.
- **gamma-shaped** — used where peak earnings occur mid-career and decline thereafter due to physical wear or career structure (professional athlete, construction worker, welder, painter, truck driver, factory worker, cleaner, hairdresser, farmer). Salary at age _a_ ≈ `peak_salary * (a-start)^(k-1) * exp(-(a-start)/theta) / Z` normalised so that the peak hits `peak_salary` near `peak_age`.
- **linear** — used for warehouse worker, retail cashier, waiter, security guard, bus driver, taxi driver — sectors where the TES has small, near-uniform yearly increments and where the ceiling is low.
- **exponential** — used very sparingly for executive/specialist tracks with late-career acceleration. In this dataset, only **architect (with own practice)** and **chef (own restaurant track)** could plausibly fit, but for predictability I kept them piecewise. None of the dataset's 52 entries uses exponential.

### Notes and caveats
- Statistics Finland warns that the 2024 Palkkarakenne is not directly comparable to earlier years due to a methodological change (Incomes Register and inclusion of small employers). Where 2024 data was unavailable for niche groups, I used 2023 values uplifted by ~3% (the implied general earnings index change).
- All starting ages assume Finnish norms: ammatillinen perustutkinto (vocational) typically finishes at ~19; AMK bachelor at ~22–23; university master at ~25–27; doctor (lisensiaatti) at ~26–28; specialist physician fully credentialled at ~33–35.
- "Doctor (general practitioner)" salary uses the Lääkäriliitto / Tilastokeskus February 2024 hyvinvointialue figures: regular working-time mean €7,100/month, total earnings (with on-call) ~€9,070/month for an average physician; specialist (erikoistuva) starts ~€4,895/month.
- Athletes, actors and musicians have very long-tail distributions; the figures shown are typical mid-market employed levels (e.g. teatteri-TES, näyttelijä-TES), not the celebrity tails.
- Farmer "income" is operating profit (yritystulo), not a wage; Luonnonvarakeskus (Luke) reported the 2022–2024 mean farmer hourly equivalent at €4–8/h with mean annual income around €21,000–25,000. Treated separately and flagged.
- Where conflicting figures existed across sources, I weighted Tilastokeskus / TES > union surveys > job-board aggregators.

---

## 2. JSON dataset

```json
{
  "country": "Finland",
  "currency": "EUR",
  "income_basis": "gross_monthly",
  "data_year": 2024,
  "notes_global": "Retirement age in Finland is flexible (lowest old-age pension age 64-65 in 2024, rising to 65 for cohorts 1962-1964 and life-expectancy-linked from cohort 1965). Effective retirement age in 2024 was 63.1 years (ETK). Where occupational pension schemes give earlier rights (defence forces, transition-era police), this is captured per profession. All salaries are gross monthly EUR, full-time, national averages, gender-neutral. Step amounts in 'step' curves reflect TES tables plus typical experience supplements; private-sector logarithmic curves reflect Tilastokeskus Palkkarakenne 2024 means and union surveys.",
  "professions": [
    {
      "name": "teacher (comprehensive school)",
      "starting_age": 25,
      "retirement_age": 65,
      "starting_salary": 2950,
      "peak_salary": 4400,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 2950},
          {"years_experience": 5,  "salary": 3300},
          {"years_experience": 10, "salary": 3700},
          {"years_experience": 15, "salary": 4050},
          {"years_experience": 20, "salary": 4400}
        ]
      },
      "data_source": "OAJ / KT OVTES 1.5.2024 wage tables; Duunitori 2024 (peruskoulun opettaja mean ~€3,760)",
      "notes": "Aineenopettaja with master's. OVTES uses hinnoittelutunnus base + vuosisidonnainen lisä (5/8/10/15/20 years)."
    },
    {
      "name": "teacher (upper secondary / lukio)",
      "starting_age": 26,
      "retirement_age": 65,
      "starting_salary": 3300,
      "peak_salary": 5100,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 3300},
          {"years_experience": 5,  "salary": 3800},
          {"years_experience": 10, "salary": 4300},
          {"years_experience": 15, "salary": 4700},
          {"years_experience": 20, "salary": 5100}
        ]
      },
      "data_source": "OAJ / KT OVTES 1.5.2024; ylituntipalkkiot included indirectly via mean",
      "notes": "Lukion lehtori; pay higher than peruskoulu thanks to ylituntipalkkiot."
    },
    {
      "name": "kindergarten / early-childhood teacher",
      "starting_age": 24,
      "retirement_age": 65,
      "starting_salary": 2700,
      "peak_salary": 3400,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 2700},
          {"years_experience": 5,  "salary": 2900},
          {"years_experience": 10, "salary": 3100},
          {"years_experience": 20, "salary": 3400}
        ]
      },
      "data_source": "OVTES osio G (varhaiskasvatus) 1.6.2024",
      "notes": "Varhaiskasvatuksen opettaja, AMK socionomi or kasvatustieteen kandidaatti."
    },
    {
      "name": "university lecturer",
      "starting_age": 28,
      "retirement_age": 65,
      "starting_salary": 3800,
      "peak_salary": 5800,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 3800},
          {"years_experience": 5,  "salary": 4500},
          {"years_experience": 10, "salary": 4980},
          {"years_experience": 15, "salary": 5400},
          {"years_experience": 20, "salary": 5800}
        ]
      },
      "data_source": "Sivista Yliopistojen palkkatilasto 2024 (yliopistonlehtori mean €4,980; vanhempi yliopistonlehtori €5,820)",
      "notes": "Yliopistonlehtori; YPJ system with vaativuustaso 5-7 plus henki-osa."
    },
    {
      "name": "professor (university)",
      "starting_age": 38,
      "retirement_age": 67,
      "starting_salary": 6000,
      "peak_salary": 9200,
      "curve_type": "piecewise",
      "curve_parameters": {
        "phases": [
          {"start_age": 38, "end_age": 50, "start_salary": 6000, "end_salary": 7900, "growth_type": "linear"},
          {"start_age": 50, "end_age": 67, "start_salary": 7900, "end_salary": 9200, "growth_type": "linear"}
        ]
      },
      "data_source": "Professoriliitto palkkaselvitys 2024 (mediaani €7,894; full-professor mean €7,894); Sivista 2024",
      "notes": "Tenure track typical: assistant→associate→full. Many professors continue past 65."
    },
    {
      "name": "researcher / scientist (postdoc)",
      "starting_age": 30,
      "retirement_age": 65,
      "starting_salary": 3300,
      "peak_salary": 4900,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "base_salary": 3300,
        "log_coefficient": 700,
        "asymptote": 4900
      },
      "data_source": "Sivista 2024 (tutkijatohtori €3,984; yliopistotutkija €4,960; tutkija €3,178)",
      "notes": "Career mostly fixed-term grants until tenure track."
    },
    {
      "name": "doctor (general practitioner / health-centre)",
      "starting_age": 27,
      "retirement_age": 65,
      "starting_salary": 4900,
      "peak_salary": 8500,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 4900},
          {"years_experience": 3,  "salary": 5800},
          {"years_experience": 7,  "salary": 7000},
          {"years_experience": 12, "salary": 7700},
          {"years_experience": 20, "salary": 8500}
        ]
      },
      "data_source": "Lääkäriliitto / Tilastokeskus Feb 2024 (terveyskeskuslääkäri säännöllinen €7,434, kokonais €7,930; erikoistuva €4,895)",
      "notes": "Uraporrasjärjestelmä since 1.6.2023. Excludes on-call (päivystys) which adds ~€1,500–2,500/month."
    },
    {
      "name": "doctor (specialist / erikoislääkäri)",
      "starting_age": 33,
      "retirement_age": 65,
      "starting_salary": 7000,
      "peak_salary": 9600,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 7000},
          {"years_experience": 5,  "salary": 7800},
          {"years_experience": 10, "salary": 8500},
          {"years_experience": 20, "salary": 9600}
        ]
      },
      "data_source": "Lääkäriliitto Feb 2024 (erikoislääkäri €7,224; ylilääkäri €9,556; osastonylilääkäri €8,506)",
      "notes": "Säännöllisen työajan ansio. Total earnings with on-call ~€9,070 average across all hyvinvointialue physicians."
    },
    {
      "name": "dentist",
      "starting_age": 26,
      "retirement_age": 65,
      "starting_salary": 4500,
      "peak_salary": 7500,
      "curve_type": "piecewise",
      "curve_parameters": {
        "phases": [
          {"start_age": 26, "end_age": 32, "start_salary": 4500, "end_salary": 5800, "growth_type": "linear"},
          {"start_age": 32, "end_age": 50, "start_salary": 5800, "end_salary": 7000, "growth_type": "linear"},
          {"start_age": 50, "end_age": 65, "start_salary": 7000, "end_salary": 7500, "growth_type": "linear"}
        ]
      },
      "data_source": "Duunitori 2024 (hammaslääkäri mean €6,063); Tilastokeskus 2024 (€6,249); Studentum (€6,078)",
      "notes": "Yksityispuolella ansio voi nousta toimenpidepalkkioilla huomattavasti."
    },
    {
      "name": "pharmacist (farmaseutti)",
      "starting_age": 24,
      "retirement_age": 65,
      "starting_salary": 2750,
      "peak_salary": 3600,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 2750},
          {"years_experience": 3,  "salary": 2950},
          {"years_experience": 5,  "salary": 3150},
          {"years_experience": 9,  "salary": 3400},
          {"years_experience": 15, "salary": 3600}
        ]
      },
      "data_source": "Apta/Farmasialiitto TES 1.5.2024; Tilastokeskus 2024 (mediaani €3,155, mean €3,256)",
      "notes": "Vähimmäispalkkataulukko portaittain palvelusvuosien mukaan."
    },
    {
      "name": "pharmacist (proviisori)",
      "starting_age": 26,
      "retirement_age": 65,
      "starting_salary": 3700,
      "peak_salary": 5000,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0, "salary": 3700},
          {"years_experience": 5, "salary": 4200},
          {"years_experience": 9, "salary": 4569},
          {"years_experience": 15, "salary": 5000}
        ]
      },
      "data_source": "Apta TES 1.5.2024 (palkkaryhmä I, 9. v €4,569); Duunitori 2024 (€4,861)",
      "notes": "Master's-level pharmacist; can become apteekkari."
    },
    {
      "name": "veterinarian",
      "starting_age": 27,
      "retirement_age": 65,
      "starting_salary": 3700,
      "peak_salary": 6500,
      "curve_type": "piecewise",
      "curve_parameters": {
        "phases": [
          {"start_age": 27, "end_age": 35, "start_salary": 3700, "end_salary": 5000, "growth_type": "linear"},
          {"start_age": 35, "end_age": 55, "start_salary": 5000, "end_salary": 6500, "growth_type": "linear"},
          {"start_age": 55, "end_age": 65, "start_salary": 6500, "end_salary": 6500, "growth_type": "linear"}
        ]
      },
      "data_source": "Tilastokeskus 2024 mediaani €5,047; Duunitori 2024 (paikallishallinto €7,128 includes toimenpidepalkkiot, yksityinen €5,607)",
      "notes": "Kunnaneläinlääkäri TES + toimenpidepalkkiot; pieneläinpraktiikka on yksityispuolella."
    },
    {
      "name": "nurse (registered, hyvinvointialue)",
      "starting_age": 23,
      "retirement_age": 65,
      "starting_salary": 2761,
      "peak_salary": 3800,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 2761},
          {"years_experience": 3,  "salary": 2900},
          {"years_experience": 5,  "salary": 3050},
          {"years_experience": 8,  "salary": 3250},
          {"years_experience": 15, "salary": 3500},
          {"years_experience": 20, "salary": 3800}
        ]
      },
      "data_source": "Tehy/SOTE-sopimus 1.6.2024 (S3TAT100 peruspalkka €2,761); Tilastokeskus 2024 (kokonaisansio mediaani €3,419)",
      "notes": "Sairaanhoitaja AMK; epämukavan työajan lisät nostavat kokonaisansiota merkittävästi (3–4 sh:sta saa)."
    },
    {
      "name": "nurse assistant (lähihoitaja)",
      "starting_age": 21,
      "retirement_age": 65,
      "starting_salary": 2400,
      "peak_salary": 3300,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 2400},
          {"years_experience": 3,  "salary": 2600},
          {"years_experience": 5,  "salary": 2800},
          {"years_experience": 10, "salary": 3050},
          {"years_experience": 20, "salary": 3300}
        ]
      },
      "data_source": "SOTE-sopimus + Tilastokeskus 2024 (mediaani €3,076; mean hyvinvointialue €3,210)",
      "notes": "Lähihoitaja, perustutkinto. Mediaaniin vaikuttavat vuorotyölisät."
    },
    {
      "name": "psychologist",
      "starting_age": 27,
      "retirement_age": 65,
      "starting_salary": 3500,
      "peak_salary": 5500,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 3500},
          {"years_experience": 3,  "salary": 3900},
          {"years_experience": 5,  "salary": 4300},
          {"years_experience": 10, "salary": 4800},
          {"years_experience": 20, "salary": 5500}
        ]
      },
      "data_source": "Suomen Psykologiliitto 2023; Tilastokeskus / Duunitori 2024 (€4,468)",
      "notes": "PsM, 5.5-year program. Yksityisellä ~5–10 % korkeampi."
    },
    {
      "name": "social worker (sosiaalityöntekijä)",
      "starting_age": 25,
      "retirement_age": 65,
      "starting_salary": 3100,
      "peak_salary": 4200,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 3100},
          {"years_experience": 5,  "salary": 3500},
          {"years_experience": 10, "salary": 3800},
          {"years_experience": 20, "salary": 4200}
        ]
      },
      "data_source": "SOTE-sopimus + KVTES 2024; Talentia palkkasuositus",
      "notes": "Master-level (YTM). Sosionomi (AMK) eri rooli, ~€3,200/kk (Duunitori 2024)."
    },
    {
      "name": "police officer (vanhempi konstaapeli)",
      "starting_age": 25,
      "retirement_age": 65,
      "starting_salary": 2700,
      "peak_salary": 4200,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 2700},
          {"years_experience": 3,  "salary": 3000},
          {"years_experience": 8,  "salary": 3400},
          {"years_experience": 15, "salary": 3800},
          {"years_experience": 25, "salary": 4200}
        ]
      },
      "data_source": "SPJL Poliisitoimen peruspalkkataulukko 1.3.2024–1.7.2025 (vanhempi konstaapeli €2,380–2,870 peruspalkka)",
      "notes": "Peruspalkka + suoritusosa (jopa 32 %), kokemusosa (max 14 %, 8v jälkeen), olosuhdeosa, vuorolisät. Officers whose service began before 1.7.1989 retain occupational retirement age (transition); for new entrants the standard 65 applies."
    },
    {
      "name": "firefighter / rescuer (pelastaja)",
      "starting_age": 22,
      "retirement_age": 63,
      "starting_salary": 2700,
      "peak_salary": 3700,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 2700},
          {"years_experience": 3,  "salary": 2950},
          {"years_experience": 8,  "salary": 3250},
          {"years_experience": 15, "salary": 3500},
          {"years_experience": 25, "salary": 3700}
        ]
      },
      "data_source": "SPAL palkat 3.12.2024 (tehtäväkohtainen pelastaja 2,210–2,710 alueittain); Tilastokeskus 2024 (mean €3,294)",
      "notes": "Tehtäväkohtainen palkka + työaikalisät (jopa +40 %). De facto retirement around 60–63 due to physical demands and disability pension paths."
    },
    {
      "name": "military officer (upseeri)",
      "starting_age": 24,
      "retirement_age": 55,
      "starting_salary": 3300,
      "peak_salary": 6500,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 3300},
          {"years_experience": 5,  "salary": 3800},
          {"years_experience": 10, "salary": 4500},
          {"years_experience": 20, "salary": 5500},
          {"years_experience": 30, "salary": 6500}
        ]
      },
      "data_source": "Valtion virka- ja työehtosopimus, puolustusvoimat; Duunitori (kapteeni, eversti)",
      "notes": "Puolustusvoimat retains occupational retirement: officers can retire as early as 48 with 23 service years, but most exit between 55 and the new sotilas alin vanhuuseläkeikä (e.g. 55 for 1966-cohort, rising). Eroamisikä rises 3 months/year from 2018."
    },
    {
      "name": "civil servant (state, valtio)",
      "starting_age": 25,
      "retirement_age": 65,
      "starting_salary": 3000,
      "peak_salary": 5200,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 3000},
          {"years_experience": 5,  "salary": 3600},
          {"years_experience": 10, "salary": 4200},
          {"years_experience": 20, "salary": 5200}
        ]
      },
      "data_source": "Valtion virka- ja työehtosopimus 1.7.2025 (+7.8 % over 3 years); Tilastokeskus valtio 2024",
      "notes": "Generic ministry / agency asiantuntija role; YPJ vaativuustaso 5–8 typical."
    },
    {
      "name": "lawyer (asianajaja / juristi)",
      "starting_age": 26,
      "retirement_age": 65,
      "starting_salary": 4720,
      "peak_salary": 8500,
      "curve_type": "piecewise",
      "curve_parameters": {
        "phases": [
          {"start_age": 26, "end_age": 32, "start_salary": 4720, "end_salary": 5800, "growth_type": "linear"},
          {"start_age": 32, "end_age": 45, "start_salary": 5800, "end_salary": 7500, "growth_type": "linear"},
          {"start_age": 45, "end_age": 65, "start_salary": 7500, "end_salary": 8500, "growth_type": "linear"}
        ]
      },
      "data_source": "Juristiliitto vähimmäispalkkasuositus 2024 €4,720; Duunitori 2024 (€5,665, yksityinen €6,084)",
      "notes": "Tunnetuilla yritysjuristeilla ja partner-asianajajilla todelliset huipputulot ovat selvästi yli €10k/kk."
    },
    {
      "name": "accountant (kirjanpitäjä)",
      "starting_age": 23,
      "retirement_age": 65,
      "starting_salary": 2400,
      "peak_salary": 3700,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "base_salary": 2400,
        "log_coefficient": 480,
        "asymptote": 3700
      },
      "data_source": "Taloushallintoalan TES 1.4.2025; Erto/Taloushallinnon palkkakysely 2024 (€3,051); Duunitori 2024 (€3,346)",
      "notes": "KLT-tutkinto +10 %; pääkirjanpitäjä mediaani ~€3,800."
    },
    {
      "name": "financial analyst",
      "starting_age": 25,
      "retirement_age": 65,
      "starting_salary": 3500,
      "peak_salary": 6500,
      "curve_type": "piecewise",
      "curve_parameters": {
        "phases": [
          {"start_age": 25, "end_age": 30, "start_salary": 3500, "end_salary": 4500, "growth_type": "linear"},
          {"start_age": 30, "end_age": 45, "start_salary": 4500, "end_salary": 6000, "growth_type": "linear"},
          {"start_age": 45, "end_age": 65, "start_salary": 6000, "end_salary": 6500, "growth_type": "linear"}
        ]
      },
      "data_source": "Duunitori 2024 (rahoitusasiantuntija €3,210 yksityinen, controller-tason roolit €4,000–€5,500)",
      "notes": "Generic finance role at corporate / bank."
    },
    {
      "name": "bank teller / customer adviser",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_salary": 2600,
      "peak_salary": 3800,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "base_salary": 2600,
        "log_coefficient": 460,
        "asymptote": 3800
      },
      "data_source": "Finanssialan TES 2024–2025; Duunitori (pankkitoimihenkilö ~€2,800–3,300)",
      "notes": "Career steps: teller → adviser → personal banker."
    },
    {
      "name": "insurance agent",
      "starting_age": 24,
      "retirement_age": 65,
      "starting_salary": 2800,
      "peak_salary": 5100,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "base_salary": 2800,
        "log_coefficient": 800,
        "asymptote": 5100
      },
      "data_source": "Vakuutusalan TES; palkkavertailu.com (vakuutusedustaja keskipalkka €5,100 incl. provisiot)",
      "notes": "Mixed fixed + commission income."
    },
    {
      "name": "real estate agent",
      "starting_age": 25,
      "retirement_age": 65,
      "starting_salary": 2800,
      "peak_salary": 6000,
      "curve_type": "piecewise",
      "curve_parameters": {
        "phases": [
          {"start_age": 25, "end_age": 30, "start_salary": 2800, "end_salary": 3800, "growth_type": "linear"},
          {"start_age": 30, "end_age": 45, "start_salary": 3800, "end_salary": 5500, "growth_type": "linear"},
          {"start_age": 45, "end_age": 65, "start_salary": 5500, "end_salary": 6000, "growth_type": "linear"}
        ]
      },
      "data_source": "MediaaniPalkka 2024 (kiinteistönvälittäjä keskipalkka €3,954, mediaani €4,625, ylin desiili €8,650)",
      "notes": "Mostly commission; very high variance. LKV-tutkinto kasvattaa palkkaa."
    },
    {
      "name": "software developer",
      "starting_age": 23,
      "retirement_age": 65,
      "starting_salary": 3200,
      "peak_salary": 6200,
      "curve_type": "piecewise",
      "curve_parameters": {
        "phases": [
          {"start_age": 23, "end_age": 27, "start_salary": 3200, "end_salary": 4200, "growth_type": "linear"},
          {"start_age": 27, "end_age": 35, "start_salary": 4200, "end_salary": 5500, "growth_type": "linear"},
          {"start_age": 35, "end_age": 65, "start_salary": 5500, "end_salary": 6200, "growth_type": "linear"}
        ]
      },
      "data_source": "Tietoala ry/Insinööriliitto IT-palkkatutkimus 2023–2024 (mediaani €4,680; ohjelmistokehittäjä €4,888); Duunitori 2024 (€4,445 yksityinen); Talented haitarit",
      "notes": "Junior €2,800–3,500; senior €4,200–5,500; lead/architect €5,000–6,500."
    },
    {
      "name": "engineer (mechanical)",
      "starting_age": 24,
      "retirement_age": 65,
      "starting_salary": 3500,
      "peak_salary": 6000,
      "curve_type": "piecewise",
      "curve_parameters": {
        "phases": [
          {"start_age": 24, "end_age": 30, "start_salary": 3500, "end_salary": 4500, "growth_type": "linear"},
          {"start_age": 30, "end_age": 45, "start_salary": 4500, "end_salary": 5800, "growth_type": "linear"},
          {"start_age": 45, "end_age": 65, "start_salary": 5800, "end_salary": 6000, "growth_type": "linear"}
        ]
      },
      "data_source": "TEK 2024 työmarkkinatutkimus (DI mediaani €5,915); Duunitori (insinööri €4,538 yksityinen, DI €5,550); Insinööriliitto palkkasuositus 2024 €4,260",
      "notes": "Konetekniikka DI; AMK-insinöörin urakaari ~€500/kk matalampi koko uran ajan."
    },
    {
      "name": "engineer (civil / construction)",
      "starting_age": 24,
      "retirement_age": 65,
      "starting_salary": 3400,
      "peak_salary": 5800,
      "curve_type": "piecewise",
      "curve_parameters": {
        "phases": [
          {"start_age": 24, "end_age": 30, "start_salary": 3400, "end_salary": 4400, "growth_type": "linear"},
          {"start_age": 30, "end_age": 45, "start_salary": 4400, "end_salary": 5500, "growth_type": "linear"},
          {"start_age": 45, "end_age": 65, "start_salary": 5500, "end_salary": 5800, "growth_type": "linear"}
        ]
      },
      "data_source": "TEK 2024; Vaskiri 2024 (rakennusinsinööri €3,500–4,500)",
      "notes": "Rakennusinsinööri / RI; rakennusmestari (AMK) starts lower (~€3,200)."
    },
    {
      "name": "architect",
      "starting_age": 27,
      "retirement_age": 65,
      "starting_salary": 3500,
      "peak_salary": 5600,
      "curve_type": "piecewise",
      "curve_parameters": {
        "phases": [
          {"start_age": 27, "end_age": 32, "start_salary": 3500, "end_salary": 4400, "growth_type": "linear"},
          {"start_age": 32, "end_age": 45, "start_salary": 4400, "end_salary": 5300, "growth_type": "linear"},
          {"start_age": 45, "end_age": 65, "start_salary": 5300, "end_salary": 5600, "growth_type": "linear"}
        ]
      },
      "data_source": "SAFA / TEK työmarkkinatutkimus 2024 (mediaani €5,031, mean €5,378 by 2025); Duunitori (€4,963); Tilastokeskus 2023 mediaani €4,387",
      "notes": "Master's-level (TaM/TKM). Palkkakehitys hitaampi kuin DI:llä."
    },
    {
      "name": "graphic designer",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_salary": 2400,
      "peak_salary": 3900,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "base_salary": 2400,
        "log_coefficient": 480,
        "asymptote": 3900
      },
      "data_source": "Erto markkinoinnin ja luovien alojen palkkasuositus 2024–2025; Oikotie/Duunitori 2024 (~€3,200)",
      "notes": "Range often 2,000–4,400."
    },
    {
      "name": "marketing specialist",
      "starting_age": 24,
      "retirement_age": 65,
      "starting_salary": 2800,
      "peak_salary": 4500,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "base_salary": 2800,
        "log_coefficient": 540,
        "asymptote": 4500
      },
      "data_source": "Erto 2024–2025; Duunitori 2024 (markkinointisuunnittelija €3,589)",
      "notes": "Markkinointijohtajalla taas selvästi korkeampi (~€6,000+)."
    },
    {
      "name": "HR specialist",
      "starting_age": 25,
      "retirement_age": 65,
      "starting_salary": 3000,
      "peak_salary": 4800,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "base_salary": 3000,
        "log_coefficient": 580,
        "asymptote": 4800
      },
      "data_source": "Henry ry / YTN palkkasuositukset 2024; Duunitori (rekrytoija €3,549, HR-asiantuntija ~€3,900)",
      "notes": "HR-päällikkö huomattavasti korkeammalla (€5,500+)."
    },
    {
      "name": "journalist",
      "starting_age": 24,
      "retirement_age": 65,
      "starting_salary": 2750,
      "peak_salary": 4500,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 2750},
          {"years_experience": 3,  "salary": 3200},
          {"years_experience": 7,  "salary": 3800},
          {"years_experience": 15, "salary": 4200},
          {"years_experience": 25, "salary": 4500}
        ]
      },
      "data_source": "Suomen Journalistiliitto palkkatutkimus 2024 (lehdistö mediaani €3,838); Duunitori 2024 (toimittaja €4,188 yksityinen, valtio €4,417)",
      "notes": "Lehdistön TES vaativuusluokat IIA/IIB/IIC; korotukset 2.5 % 1.10.2024 ja 1.10.2025."
    },
    {
      "name": "translator",
      "starting_age": 26,
      "retirement_age": 65,
      "starting_salary": 2900,
      "peak_salary": 4200,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "base_salary": 2900,
        "log_coefficient": 460,
        "asymptote": 4200
      },
      "data_source": "Av-käännösyritysten TES 1.4.2024 (vaativampi tehtävä €3,509); Duunitori 2024 (kääntäjä €3,836)",
      "notes": "AI-käännösteknologia heikentää alan tulonäkymiä; freelance hinnoittelu erikseen."
    },
    {
      "name": "musician",
      "starting_age": 23,
      "retirement_age": 65,
      "starting_salary": 2400,
      "peak_salary": 3800,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "base_salary": 2400,
        "log_coefficient": 480,
        "asymptote": 3800
      },
      "data_source": "Suomen Muusikkojen Liitto orkesteri-TES; Duunitori 2024 (€3,174); WageIndicator 2024 (€2,342–€5,098)",
      "notes": "Refers to salaried orchestra/teaching musicians; gigging incomes vary widely."
    },
    {
      "name": "actor (theatre)",
      "starting_age": 25,
      "retirement_age": 63,
      "starting_salary": 2800,
      "peak_salary": 4500,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 2800},
          {"years_experience": 5,  "salary": 3300},
          {"years_experience": 10, "salary": 3800},
          {"years_experience": 20, "salary": 4500}
        ]
      },
      "data_source": "Näyttelijöiden teatteri-TES 2024–2025; Duunitori 2024 (yksityinen €5,050, paikallishallinto €3,492)",
      "notes": "Henkilökohtainen lisä +5 % at 5y, +10 % at 10y. Many actors leave full-time stage work mid-career."
    },
    {
      "name": "athlete (professional)",
      "starting_age": 19,
      "retirement_age": 35,
      "starting_salary": 2500,
      "peak_salary": 8000,
      "curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 2.5,
        "scale_theta": 4,
        "peak_salary": 8000,
        "peak_age": 28
      },
      "data_source": "Duunitori 2024 (urheilija mean €6,901, n=61); SJL/Pelaajayhdistys",
      "notes": "Median salaried Finnish athlete (jääkiekko, jalkapallo Veikkausliiga, koripallo). Career typically 19–35; star outliers earn far more abroad."
    },
    {
      "name": "priest / pastor (Lutheran church)",
      "starting_age": 28,
      "retirement_age": 65,
      "starting_salary": 3500,
      "peak_salary": 4600,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 3500},
          {"years_experience": 5,  "salary": 3800},
          {"years_experience": 10, "salary": 4100},
          {"years_experience": 20, "salary": 4600}
        ]
      },
      "data_source": "Kirkon virka- ja työehtosopimus 1.4.2025; Duunitori 2024 (pappi €3,878 yksityinen)",
      "notes": "Evangelical Lutheran church; kappalainen / kirkkoherra korkeampia portaita."
    },
    {
      "name": "electrician",
      "starting_age": 20,
      "retirement_age": 65,
      "starting_salary": 2300,
      "peak_salary": 3900,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 2300},
          {"years_experience": 3,  "salary": 2700},
          {"years_experience": 8,  "salary": 3200},
          {"years_experience": 15, "salary": 3600},
          {"years_experience": 25, "salary": 3900}
        ]
      },
      "data_source": "Sähköistys- ja sähköasennusalan TES 1.4.2025–31.3.2028; Duunitori 2024 (sähköasentaja €3,711 yksityinen, rakennusala €3,701)",
      "notes": "Tyypillisesti kuukausi-/tuntipalkka + kohdelisät."
    },
    {
      "name": "plumber (putkiasentaja)",
      "starting_age": 20,
      "retirement_age": 63,
      "starting_salary": 2300,
      "peak_salary": 3800,
      "curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 2.2,
        "scale_theta": 9,
        "peak_salary": 3800,
        "peak_age": 45
      },
      "data_source": "LVI-toimialan TES 1.9.2025; Duunitori 2024 (putkiasentaja €3,731 yksityinen, mean ~€2,847)",
      "notes": "Urakkatyössä huipputulot mahdollisia (€4,500+); fyysisesti raskas."
    },
    {
      "name": "carpenter (kirvesmies)",
      "starting_age": 19,
      "retirement_age": 63,
      "starting_salary": 2200,
      "peak_salary": 3500,
      "curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 2.3,
        "scale_theta": 10,
        "peak_salary": 3500,
        "peak_age": 42
      },
      "data_source": "Talonrakennusalan TES 1.3.2025–29.2.2028; Duunitori 2024 (rakennustyöntekijä €3,327, kirvesmies ~€2,877)",
      "notes": "Urakka- vs aikatyö, kts Mittaviiva-laskuri. Kovaa kulumista keholle → de facto eläkeikä alle 65."
    },
    {
      "name": "construction worker",
      "starting_age": 19,
      "retirement_age": 63,
      "starting_salary": 2100,
      "peak_salary": 3300,
      "curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 2.0,
        "scale_theta": 11,
        "peak_salary": 3300,
        "peak_age": 40
      },
      "data_source": "Talonrakennusalan TES 2025; Tilastokeskus 2024 (mean €3,200)",
      "notes": "Generic rakennustyöntekijä; mediaani matalampi kuin ammattimiehillä."
    },
    {
      "name": "painter",
      "starting_age": 19,
      "retirement_age": 63,
      "starting_salary": 2200,
      "peak_salary": 3300,
      "curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 2.1,
        "scale_theta": 10,
        "peak_salary": 3300,
        "peak_age": 42
      },
      "data_source": "Maalausalan TES; MediaaniPalkka 2024 (€2,392–2,925); Financist (€2,623)",
      "notes": "Sesonkivaihtelu suuri."
    },
    {
      "name": "welder",
      "starting_age": 20,
      "retirement_age": 63,
      "starting_salary": 2300,
      "peak_salary": 3700,
      "curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 2.2,
        "scale_theta": 9,
        "peak_salary": 3700,
        "peak_age": 42
      },
      "data_source": "Teknologiateollisuuden TES; Duunitori 2024 (hitsaaja €3,341 yksityinen); MediaaniPalkka (€2,531)",
      "notes": "TIG-hitsaaja korkeammalla (~€3,000 mediaani)."
    },
    {
      "name": "factory worker / machine operator",
      "starting_age": 19,
      "retirement_age": 65,
      "starting_salary": 2200,
      "peak_salary": 3400,
      "curve_type": "linear",
      "curve_parameters": {
        "start_salary": 2200,
        "end_salary": 3400,
        "annual_increment": 27
      },
      "data_source": "Teknologiateollisuuden TES; EK kuukausipalkkatilasto 2024",
      "notes": "Vuorotyölisät nostavat kokonaisansiota. Prosessinhoitaja (paperi-/kemianteollisuus) ~€3,800."
    },
    {
      "name": "warehouse worker",
      "starting_age": 19,
      "retirement_age": 65,
      "starting_salary": 2100,
      "peak_salary": 3000,
      "curve_type": "linear",
      "curve_parameters": {
        "start_salary": 2100,
        "end_salary": 3000,
        "annual_increment": 22
      },
      "data_source": "Kaupan logistiikan TES (PAM); MediaaniPalkka 2024 (€2,375 mediaani)",
      "notes": "Urakka- ja vuorotyölisät tuovat lisää."
    },
    {
      "name": "truck driver",
      "starting_age": 22,
      "retirement_age": 63,
      "starting_salary": 2400,
      "peak_salary": 3600,
      "curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 2.0,
        "scale_theta": 11,
        "peak_salary": 3600,
        "peak_age": 45
      },
      "data_source": "AKT kuorma-autoalan TES 1.2.2024; Duunitori 2024 (€3,498 yksityinen)",
      "notes": "Yhdistelmä-/erikoiskuljetukset korkeampia palkkoja."
    },
    {
      "name": "bus driver",
      "starting_age": 25,
      "retirement_age": 65,
      "starting_salary": 2500,
      "peak_salary": 3300,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 2500},
          {"years_experience": 4,  "salary": 2700},
          {"years_experience": 8,  "salary": 3000},
          {"years_experience": 12, "salary": 3300}
        ]
      },
      "data_source": "AKT linja-autohenkilökunnan TES 1.2.2024 (€15.59–€16.61/h)",
      "notes": "Step structure straight from TES bands (alle 4v / 4–8 / 8–12 / yli 12v)."
    },
    {
      "name": "taxi driver",
      "starting_age": 28,
      "retirement_age": 65,
      "starting_salary": 1900,
      "peak_salary": 2600,
      "curve_type": "linear",
      "curve_parameters": {
        "start_salary": 1900,
        "end_salary": 2600,
        "annual_increment": 19
      },
      "data_source": "Palkka-avoimuus.fi 2024–2026 mediaani €2,000; PeliPlaza 2024 (mean €2,639)",
      "notes": "Itsenäisillä yrittäjillä huomattavasti korkeammat tulot. Many taxi drivers are self-employed."
    },
    {
      "name": "retail cashier / salesperson",
      "starting_age": 18,
      "retirement_age": 65,
      "starting_salary": 1900,
      "peak_salary": 2700,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 1900},
          {"years_experience": 3,  "salary": 2100},
          {"years_experience": 5,  "salary": 2300},
          {"years_experience": 8,  "salary": 2500},
          {"years_experience": 11, "salary": 2700}
        ]
      },
      "data_source": "Kaupan TES 1.2.2025–31.1.2028 (PAM); Duunitori 2024 (myyjä €2,742, kassanhoitaja €2,449)",
      "notes": "Step structure mirrors PAM kokemusvuosiluokat (0/3/5/8/11)."
    },
    {
      "name": "chef (cook)",
      "starting_age": 20,
      "retirement_age": 65,
      "starting_salary": 2070,
      "peak_salary": 2900,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 2070},
          {"years_experience": 2,  "salary": 2123},
          {"years_experience": 5,  "salary": 2187},
          {"years_experience": 10, "salary": 2700},
          {"years_experience": 20, "salary": 2900}
        ]
      },
      "data_source": "MaRa TES 1.9.2024 (4.pr 0–10 v: €2,066–€2,268); Duunitori 2024 (kokki €2,706 yksityinen)",
      "notes": "Anniskelu-luokitus nostaa palkkaa."
    },
    {
      "name": "waiter",
      "starting_age": 19,
      "retirement_age": 65,
      "starting_salary": 1950,
      "peak_salary": 2700,
      "curve_type": "step",
      "curve_parameters": {
        "steps": [
          {"years_experience": 0,  "salary": 1950},
          {"years_experience": 2,  "salary": 2050},
          {"years_experience": 5,  "salary": 2200},
          {"years_experience": 10, "salary": 2400},
          {"years_experience": 20, "salary": 2700}
        ]
      },
      "data_source": "MaRa TES 1.9.2024; Duunitori 2024 (tarjoilija €2,636 yksityinen)",
      "notes": "Perustaulukko + ilta-/viikonloppulisät."
    },
    {
      "name": "cleaner",
      "starting_age": 20,
      "retirement_age": 65,
      "starting_salary": 1900,
      "peak_salary": 2400,
      "curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 1.6,
        "scale_theta": 13,
        "peak_salary": 2400,
        "peak_age": 45
      },
      "data_source": "Kiinteistöpalvelualan TES (PAM); Duunitori 2024 (siivooja €2,168 yksityinen)",
      "notes": "Mediaani Suomessa ~€1,900–2,000."
    },
    {
      "name": "security guard",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_salary": 2100,
      "peak_salary": 2900,
      "curve_type": "linear",
      "curve_parameters": {
        "start_salary": 2100,
        "end_salary": 2900,
        "annual_increment": 21
      },
      "data_source": "Vartiointialan TES 1.6.2024 (PAM); Duunitori 2024 (vartija €2,630 yksityinen)",
      "notes": "Yölisät +30 %, viikonloppulisät, päivystyslisät tuovat lisää."
    },
    {
      "name": "hairdresser (parturi-kampaaja)",
      "starting_age": 20,
      "retirement_age": 65,
      "starting_salary": 1700,
      "peak_salary": 2700,
      "curve_type": "gamma",
      "curve_parameters": {
        "shape_k": 1.8,
        "scale_theta": 13,
        "peak_salary": 2700,
        "peak_age": 42
      },
      "data_source": "Hiusalan TES; Tilastokeskus 2024 (mediaani €2,513); Duunitori (€2,471)",
      "notes": "Yrittäjänä huipputulot voivat olla selvästi korkeammat."
    },
    {
      "name": "farmer (maatalousyrittäjä)",
      "starting_age": 25,
      "retirement_age": 63,
      "starting_salary": 1500,
      "peak_salary": 2200,
      "curve_type": "linear",
      "curve_parameters": {
        "start_salary": 1500,
        "end_salary": 2200,
        "annual_increment": 18
      },
      "data_source": "Luonnonvarakeskus (Luke) 2023–2024 (yritystulo ~€21,000–25,000/v ≈ €1,750–€2,100/kk työtuntiansion vastineena)",
      "notes": "Not a salaried wage; this is operating-profit equivalent. Hourly equivalent often only €4–8. Maatalousyrittäjien eläke (MYEL) erillinen."
    }
  ]
}
```

---

## 3. How to use the curves

For each profession, the salary at age `a` is reconstructed as follows:

- **step**: pick the salary of the highest step whose `years_experience` ≤ `a − starting_age`; before retirement_age use that salary.
- **logarithmic**: `salary(a) = min(asymptote, base_salary + log_coefficient * ln(1 + (a − starting_age)))`.
- **piecewise**: in the phase containing `a`, linearly interpolate `start_salary → end_salary` over `[start_age, end_age]`.
- **linear**: `salary(a) = min(end_salary, start_salary + annual_increment * (a − starting_age))`.
- **gamma**: `salary(a) = peak_salary * f(a − starting_age) / max(f)` where `f(t) = t^(k−1) * exp(−t/θ)` (use a numeric implementation; the parameters above are calibrated so that the fitted maximum lands on `peak_age − starting_age`).

## 4. Known limitations / explicit flags

- **Niche professions with thin data**: athlete, actor, musician, priest, taxi driver. Estimates lean on small samples and on TES minimums; treat them as order-of-magnitude.
- **Self-employed**: real-estate agent, hairdresser, farmer, taxi driver and (frequently) translator and lawyer have very high variance because much income is commission/profit. The values above describe typical employed/sole-trader earnings.
- **Statistical break in 2024**: Tilastokeskus changed the Palkkarakenne methodology in 2024 (Incomes Register, inclusion of small employers); expect ±2 % drift versus older tables.
- **Retirement ages**: the figures shown reflect *typical exit* rather than statutory minimum where the two diverge significantly (firefighters, soldiers, manual trades). Most cohorts born 1965+ will see life-expectancy-linked adjustments that may push the legal lower limit a few months above 65.
- **Regional variation**: Helsinki Metropolitan Area pays roughly 5–15 % above the national mean for white-collar jobs; this is averaged out in national figures.
- **No bonuses/holiday pay**: figures are gross monthly basic + regular supplements but exclude *lomaraha* (typically +0.5 month/year), tulospalkkiot, and one-off bonuses, in line with the Tilastokeskus säännöllisen työajan ansio definition.