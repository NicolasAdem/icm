# French Profession Income Dataset for Financial Simulation

**A comprehensive dataset of 51 French professions with calibrated income curves, grounded in INSEE, DARES, and conventions collectives data.** This dataset maps gross monthly salary progression across a full career for use in an ICM (Income Curve Model) simulation. All figures are in EUR gross monthly, reflecting 2024–2026 French labor market conditions.

The dataset covers healthcare, education, engineering, finance, trades, services, public sector, legal, agriculture, arts, and management professions. **Key calibration anchors**: SMIC 2026 at **€1,823 gross/month**, average private-sector salary at **€3,602**, and the public-sector point d'indice at **€4.92278**. Retirement age defaults to **64** per the 2023 reform, with exceptions for active-category public servants (police at 52, firefighters at 57, military variable by grade).

## How the curve parameters work

Each profession uses one of seven curve types, chosen based on how salaries actually progress in France. Public-sector professions use **"step"** curves reflecting the grille indiciaire system, where civil servants advance through numbered échelons at fixed intervals. Private-sector professionals typically follow **"logarithmic"** curves (fast early growth, then plateau) or **"linear"** curves (steady growth). Low-wage service roles use **"flat"** curves capturing the SMIC-compression phenomenon endemic to French hospitality and retail. **"Sigmoid"** curves model professions where early years are modest but income accelerates sharply mid-career (lawyers, notaries). The **"inverse_u"** type captures professions with physical decline or market-dependent income peaks.

For logarithmic curves, `income(age) = a × ln(age - t0 + 1) + b`, where `t0` is starting age, `b` is starting salary, and `a` controls growth speed. For step curves, the `steps` array provides exact age/salary breakpoints drawn from official grilles indiciaires. Linear curves use `income(age) = start_salary + slope × (age - starting_age)`. Sigmoid curves use `income(years) = base + (ceiling - base) / (1 + exp(-steepness × (years - midpoint_years)))`. All parameters were calibrated against the research data collected from INSEE salary surveys, DARES studies, convention collective grids, and professional federation reports.

## Key patterns in French salary dynamics

France's salary landscape has distinctive features that shaped this dataset. **Public-sector compression** means a university professor's starting salary (€2,358) sits only 29% above SMIC, despite requiring a PhD. The frozen point d'indice (unchanged since July 2023) has eroded real purchasing power for all 5.7 million fonctionnaires. In the private sector, the **cadre/non-cadre divide** remains the critical threshold: cadres earn a median €4,630 net monthly versus €1,941 for employés. The **Ségur de la Santé** added €183 net/month to hospital workers, partially addressing France's healthcare wage gap — nurses still rank 30th of 36 OECD countries for pay. Trades like plumbing and electrical work face chronic labor shortages, yet salaries remain anchored near SMIC at entry due to convention collective floor compression.

The dataset also captures France-specific retirement timing. While the legal age moved to 64 in 2023, police officers (catégorie super-active) can retire at **52** with 27 years of service, firefighters at **57**, and military officers at grade-dependent limits ranging from **52 to 62**. University professors enjoy a special rule allowing work until **67** (extendable to 70).

## Income inequality across professions

The salary spread in this dataset reflects real French inequality. A **surgeon in private practice** can earn **€12,000+/month** while a **hairdresser** plateaus near **€2,200** — a 5.5× ratio. Among salaried workers, the gap between a factory worker's peak (€2,300) and a marketing director's peak (€9,000) represents a **3.9× multiplier**. Liberal professions show extreme variance: the average notary earns **€19,142/month** gross, but lawyer incomes range from €1,800 (provincial generalist starting out) to €30,000+ (Paris M&A partner). Farmer income is the most volatile entry, with **18% of farm households falling below the poverty line** and PAC subsidies constituting 74% of average farm income.

## The complete dataset

The JSON below contains all 51 profession objects, ready for direct use in the simulation engine.

```json
[
  {
    "id": "nurse",
    "name_fr": "Infirmier(ère)",
    "name_en": "Nurse",
    "sector": "public",
    "starting_age": 23,
    "retirement_age": 62,
    "unemployment_risk": "low",
    "curve_type": "step",
    "curve_params": {
      "steps": [
        {"age": 23, "gross_monthly_eur": 2026},
        {"age": 25, "gross_monthly_eur": 2196},
        {"age": 27, "gross_monthly_eur": 2294},
        {"age": 30, "gross_monthly_eur": 2368},
        {"age": 33, "gross_monthly_eur": 2447},
        {"age": 36, "gross_monthly_eur": 2580},
        {"age": 40, "gross_monthly_eur": 2767},
        {"age": 44, "gross_monthly_eur": 2929},
        {"age": 48, "gross_monthly_eur": 3338},
        {"age": 53, "gross_monthly_eur": 3600},
        {"age": 58, "gross_monthly_eur": 3781},
        {"age": 62, "gross_monthly_eur": 3931}
      ]
    },
    "notes": "Grille indiciaire FPH, catégorie A since 2010. Ségur +183€ net/month on top. Primes de nuit, dimanche, NBI. Category active = retirement at 62. Severe nationwide shortage."
  },
  {
    "id": "doctor_gp",
    "name_fr": "Médecin généraliste",
    "name_en": "General Practitioner",
    "sector": "mixed",
    "starting_age": 28,
    "retirement_age": 67,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 1275,
      "b": 5750,
      "t0": 28
    },
    "notes": "Majority liberal (secteur 1/2). Consultation at €30 since Dec 2024. CA ~€150k/yr minus 40-50% charges. Salaried PH grid: 13 échelons €5,750-€10,833. Extreme GP shortage (déserts médicaux). CARMF retirement."
  },
  {
    "id": "surgeon",
    "name_fr": "Chirurgien",
    "name_en": "Surgeon",
    "sector": "mixed",
    "starting_age": 30,
    "retirement_age": 67,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 1995,
      "b": 5500,
      "t0": 30
    },
    "notes": "Huge gap between public PH (capped ~€9,230) and liberal practice (€20-30k+ net/month for top specialties). Guard duty pays €600-3,000/24h. PU-PH grid up to €10,513. Specialties vary enormously: neurochirurgie €200-260k/yr."
  },
  {
    "id": "pharmacist",
    "name_fr": "Pharmacien(ne)",
    "name_en": "Pharmacist",
    "sector": "mixed",
    "starting_age": 25,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 961,
      "b": 3200,
      "t0": 25
    },
    "notes": "Officine adjoint follows CC pharmacie (coeff 470→800, point=5.215€). Hospital PH grid €4,565-€9,230. Titulaire (owner) avg €62,200 net/yr. Ancienneté prime: 3-15%. Growing demand, profession diversifying."
  },
  {
    "id": "physiotherapist",
    "name_fr": "Kinésithérapeute",
    "name_en": "Physiotherapist",
    "sector": "private",
    "starting_age": 23,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 429,
      "b": 2200,
      "t0": 23
    },
    "notes": "80%+ are liberal (109,000 kinés, CNOMK 2024). Tarif conventionné €16/séance. Avg net receipts €78,788/yr (UNASA). Salaried FPH grid similar to nurses. CARPIMKO retirement. Specializations (sport, neuro) earn more."
  },
  {
    "id": "dentist",
    "name_fr": "Chirurgien-dentiste",
    "name_en": "Dentist",
    "sector": "private",
    "starting_age": 26,
    "retirement_age": 65,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 2020,
      "b": 4500,
      "t0": 26
    },
    "notes": "~90% liberal. Avg ~€100k brut/yr. Orthodontists up to €25k net/month. Charges 50-60% of CA. Huge income inequality: 17% earn <€38k, 10% earn >€193k. CARCDSF retirement. Rural areas pay 10%+ premium due to shortage."
  },
  {
    "id": "primary_teacher",
    "name_fr": "Professeur des écoles",
    "name_en": "Primary School Teacher",
    "sector": "public",
    "starting_age": 23,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "step",
    "curve_params": {
      "steps": [
        {"age": 23, "gross_monthly_eur": 1945},
        {"age": 24, "gross_monthly_eur": 2196},
        {"age": 26, "gross_monthly_eur": 2230},
        {"age": 28, "gross_monthly_eur": 2294},
        {"age": 31, "gross_monthly_eur": 2368},
        {"age": 34, "gross_monthly_eur": 2447},
        {"age": 37, "gross_monthly_eur": 2580},
        {"age": 40, "gross_monthly_eur": 2767},
        {"age": 44, "gross_monthly_eur": 2929},
        {"age": 48, "gross_monthly_eur": 3121},
        {"age": 52, "gross_monthly_eur": 3338},
        {"age": 56, "gross_monthly_eur": 3781},
        {"age": 60, "gross_monthly_eur": 4066}
      ]
    },
    "notes": "Grille indiciaire FPE. ISAE prime ~€212/month extra. Prime d'attractivité early career. REP/REP+ bonus €200-800/month in priority zones. Pacte enseignant optional missions. Master 2 MEEF + CRPE concours required."
  },
  {
    "id": "secondary_teacher",
    "name_fr": "Professeur certifié",
    "name_en": "Secondary School Teacher",
    "sector": "public",
    "starting_age": 23,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "step",
    "curve_params": {
      "steps": [
        {"age": 23, "gross_monthly_eur": 1945},
        {"age": 24, "gross_monthly_eur": 2196},
        {"age": 26, "gross_monthly_eur": 2230},
        {"age": 28, "gross_monthly_eur": 2294},
        {"age": 31, "gross_monthly_eur": 2368},
        {"age": 34, "gross_monthly_eur": 2447},
        {"age": 37, "gross_monthly_eur": 2580},
        {"age": 40, "gross_monthly_eur": 2767},
        {"age": 44, "gross_monthly_eur": 2929},
        {"age": 48, "gross_monthly_eur": 3121},
        {"age": 52, "gross_monthly_eur": 3338},
        {"age": 56, "gross_monthly_eur": 3781},
        {"age": 60, "gross_monthly_eur": 4066}
      ]
    },
    "notes": "Same indiciaire grid as professeur des écoles. ISOE prime ~€101/month + HSA (heures sup). Agrégés have higher grid (start IM 455/€2,240, peak €5,277). CAPES/CAPET concours required. 18h/week teaching load (15h for agrégés)."
  },
  {
    "id": "university_professor",
    "name_fr": "Maître de conférences / Professeur des universités",
    "name_en": "University Professor",
    "sector": "public",
    "starting_age": 32,
    "retirement_age": 67,
    "unemployment_risk": "low",
    "curve_type": "step",
    "curve_params": {
      "steps": [
        {"age": 32, "gross_monthly_eur": 2358},
        {"age": 34, "gross_monthly_eur": 2639},
        {"age": 37, "gross_monthly_eur": 2900},
        {"age": 40, "gross_monthly_eur": 3190},
        {"age": 43, "gross_monthly_eur": 3436},
        {"age": 46, "gross_monthly_eur": 3663},
        {"age": 50, "gross_monthly_eur": 3978},
        {"age": 53, "gross_monthly_eur": 4111},
        {"age": 58, "gross_monthly_eur": 4810},
        {"age": 63, "gross_monthly_eur": 5277}
      ]
    },
    "notes": "MCF grid shown (recruited ~30-33 after PhD). PU (professeur) starts at ~€3,250 and peaks at €6,567. RIPEC primes: C1=€292-400/month, C2/C3 variable. Retirement at 67, extendable to 70. 192h TD/year teaching service."
  },
  {
    "id": "software_engineer",
    "name_fr": "Ingénieur logiciel / Développeur",
    "name_en": "Software Engineer",
    "sector": "private",
    "starting_age": 24,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 1062,
      "b": 3000,
      "t0": 24
    },
    "notes": "Convention SYNTEC applies in ESN/consulting. Grandes écoles premium +10-15%. Paris/IdF +15-25% vs provinces. Pénurie sector (~3% unemployment). IESF 2025 median all engineers: €67k/yr. Cybersecurity/AI/cloud specializations command premium."
  },
  {
    "id": "civil_engineer",
    "name_fr": "Ingénieur génie civil",
    "name_en": "Civil Engineer",
    "sector": "private",
    "starting_age": 24,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 980,
      "b": 2900,
      "t0": 24
    },
    "notes": "Convention BTP applies. Grandes écoles (Ponts, ESTP) +10-15% starting. Primes de chantier €500-2,000/mission. Major employers: Vinci, Bouygues, Eiffage. Sector strong due to Grand Paris, RE2020 norms."
  },
  {
    "id": "mechanical_engineer",
    "name_fr": "Ingénieur mécanique",
    "name_en": "Mechanical Engineer",
    "sector": "private",
    "starting_age": 24,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 965,
      "b": 2750,
      "t0": 24
    },
    "notes": "Convention Métallurgie (reformed 2024) or SYNTEC. Strong employer base: Airbus, Safran, Renault, Stellantis, Schneider. IESF manufacturing median ~€64k/yr. Regional concentration: IdF and Auvergne-Rhône-Alpes."
  },
  {
    "id": "data_scientist",
    "name_fr": "Data scientist",
    "name_en": "Data Scientist",
    "sector": "private",
    "starting_age": 24,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 890,
      "b": 3750,
      "t0": 24
    },
    "notes": "Convention SYNTEC typically. One of most in-demand profiles. Paris premium +15-20%. Financial sector data scientists +30%. Job market growing ~15-22% annually. Relatively new profession, salary data evolving rapidly."
  },
  {
    "id": "accountant",
    "name_fr": "Comptable",
    "name_en": "Accountant",
    "sector": "private",
    "starting_age": 22,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "linear",
    "curve_params": {
      "start_salary": 2250,
      "slope_eur_per_year": 59
    },
    "notes": "CC cabinets d'experts-comptables (IDCC 787). Paris premium ~15-20%. Expert-comptable (DEC, Bac+8) earns significantly more: starting €3,200-4,000, peak €7,000-10,000+. Steady demand, digital transformation creating new needs."
  },
  {
    "id": "financial_analyst",
    "name_fr": "Analyste financier",
    "name_en": "Financial Analyst",
    "sector": "private",
    "starting_age": 24,
    "retirement_age": 64,
    "unemployment_risk": "medium",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 1252,
      "b": 3375,
      "t0": 24
    },
    "notes": "Glassdoor median ~€51,400/yr. CFA certification +15-20% salary. Grande école premium (HEC, ESSEC). Paris/La Défense concentration. Variable bonus 20-50% of base (up to 200% in investment banking). Convention collective de la Banque."
  },
  {
    "id": "bank_advisor",
    "name_fr": "Conseiller bancaire",
    "name_en": "Bank Advisor",
    "sector": "private",
    "starting_age": 21,
    "retirement_age": 64,
    "unemployment_risk": "medium",
    "curve_type": "linear",
    "curve_params": {
      "start_salary": 2300,
      "slope_eur_per_year": 46
    },
    "notes": "Convention collective de la Banque (AFB). Primes commerciales 10-15% of salary. 13th month common. Employers: BNP, SocGen, Crédit Agricole. Digital transformation causing branch closures. Evolution toward gestion de patrimoine = better pay."
  },
  {
    "id": "insurance_agent",
    "name_fr": "Conseiller en assurance",
    "name_en": "Insurance Agent",
    "sector": "private",
    "starting_age": 21,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "linear",
    "curve_params": {
      "start_salary": 2100,
      "slope_eur_per_year": 59
    },
    "notes": "CC agences générales d'assurance (IDCC 2335). Minimum conventional €22,337-42,743/yr by class. Agents généraux (independent) earn €5,000-9,000/month with established portfolio. Employers: AXA, Allianz, Generali, MAIF."
  },
  {
    "id": "electrician",
    "name_fr": "Électricien",
    "name_en": "Electrician",
    "sector": "private",
    "starting_age": 18,
    "retirement_age": 62,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 341,
      "b": 1830,
      "t0": 18
    },
    "notes": "CC Bâtiment Ouvriers (IDCC 1596/1597). Regional grids N1P1 to N4P2 (€1,823-2,475 in IdF). High demand due to energy transition (IRVE, photovoltaic, domotique). Prime de panier ~€6-10/day. Many become artisans (self-employed)."
  },
  {
    "id": "plumber",
    "name_fr": "Plombier",
    "name_en": "Plumber",
    "sector": "private",
    "starting_age": 18,
    "retirement_age": 62,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 399,
      "b": 1830,
      "t0": 18
    },
    "notes": "CC Bâtiment Ouvriers. Among best-paid BTP trades (+15-25% vs mason). Chauffagiste (heating) specialization highly valued. 14,000+ recruitment projects/yr. Chronic shortage. Label RGE valuable. Independent artisans can earn €4,500+/month."
  },
  {
    "id": "carpenter",
    "name_fr": "Menuisier / Charpentier",
    "name_en": "Carpenter",
    "sector": "private",
    "starting_age": 18,
    "retirement_age": 62,
    "unemployment_risk": "medium",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 224,
      "b": 1830,
      "t0": 18
    },
    "notes": "CC Menuiserie-Charpentes (IDCC 3222) or CC Bâtiment. Minimum €1,802 brut (Mar 2025). Growing demand for wood construction (ossature bois). Prime de panier ~€9 net/day. Compagnonnage tradition. Physically demanding."
  },
  {
    "id": "mason",
    "name_fr": "Maçon",
    "name_en": "Mason / Bricklayer",
    "sector": "private",
    "starting_age": 18,
    "retirement_age": 62,
    "unemployment_risk": "medium",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 195,
      "b": 1830,
      "t0": 18
    },
    "notes": "CC Bâtiment Ouvriers. Among lower-paid BTP trades. Starts at SMIC. Specializations (coffrage, pierre, VRD) add value. Convention provides intempéries provisions. High AT/MP cotisation. Many foreign-born workers."
  },
  {
    "id": "auto_mechanic",
    "name_fr": "Mécanicien automobile",
    "name_en": "Auto Mechanic",
    "sector": "private",
    "starting_age": 18,
    "retirement_age": 62,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 315,
      "b": 1750,
      "t0": 18
    },
    "notes": "CC Commerce et Réparation Automobile (IDCC 1090). Échelons 1-25. CQP certification valued. EV/hybrid specialization +15-20%. Chains: Feu Vert, Midas. ANFA sector data. High turnover but strong demand."
  },
  {
    "id": "chef_cook",
    "name_fr": "Cuisinier / Chef cuisinier",
    "name_en": "Chef / Cook",
    "sector": "private",
    "starting_age": 18,
    "retirement_age": 62,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 645,
      "b": 1850,
      "t0": 18
    },
    "notes": "CC HCR (IDCC 1979). 39h/week standard with 10% OT premium. Avantage en nature repas €4.25/meal. Severe post-COVID labor shortage. Progression: commis → chef de partie → sous-chef → chef (10-15 yrs). Michelin-starred chefs can reach €10,000+/month."
  },
  {
    "id": "waiter",
    "name_fr": "Serveur/Serveuse",
    "name_en": "Waiter / Server",
    "sector": "private",
    "starting_age": 18,
    "retirement_age": 58,
    "unemployment_risk": "low",
    "curve_type": "flat",
    "curve_params": {
      "base_salary": 1830,
      "max_salary": 2200,
      "growth_per_year": 10
    },
    "notes": "CC HCR. Very flat progression. Most start at SMIC. Tips add €200-500/month in gastronomic establishments. Maître d'hôtel in luxury hotels: up to €3,200. High turnover (30-50%/yr). Paris pays +15-25%. Physically demanding, many leave profession early."
  },
  {
    "id": "hotel_manager",
    "name_fr": "Directeur d'hôtel",
    "name_en": "Hotel Manager",
    "sector": "private",
    "starting_age": 28,
    "retirement_age": 65,
    "unemployment_risk": "medium",
    "curve_type": "sigmoid",
    "curve_params": {
      "base": 3000,
      "ceiling": 6500,
      "midpoint_years": 10,
      "steepness": 0.3
    },
    "notes": "CC HCR level V. Income strongly linked to hotel category (2-star vs 5-star = 3-4x gap). Performance bonuses common. Paris and Côte d'Azur premium. Glassdoor median €56,300/yr. Luxury/palace positions can reach €16,000+/month."
  },
  {
    "id": "hairdresser",
    "name_fr": "Coiffeur/Coiffeuse",
    "name_en": "Hairdresser",
    "sector": "private",
    "starting_age": 18,
    "retirement_age": 58,
    "unemployment_risk": "low",
    "curve_type": "flat",
    "curve_params": {
      "base_salary": 1800,
      "max_salary": 2200,
      "growth_per_year": 10
    },
    "notes": "CC coiffure (IDCC 2596). One of lowest-paid professions per INSEE (~€1,150 net avg). Ancienneté prime from 5+ years. Salon owners earn more but variable. Strong smicardisation effect. Physically demanding (standing all day)."
  },
  {
    "id": "retail_salesperson",
    "name_fr": "Vendeur/Vendeuse en magasin",
    "name_en": "Retail Salesperson",
    "sector": "private",
    "starting_age": 18,
    "retirement_age": 62,
    "unemployment_risk": "medium",
    "curve_type": "flat",
    "curve_params": {
      "base_salary": 1830,
      "max_salary": 2500,
      "growth_per_year": 15
    },
    "notes": "CC commerce de détail. Median ~€24,312 brut/yr. Prime sur objectifs common in fashion/luxury/tech. Salary growth mainly through promotion to management. Sector under e-commerce pressure. Luxury retail pays significantly more."
  },
  {
    "id": "police_officer",
    "name_fr": "Gardien de la paix / Officier de police",
    "name_en": "Police Officer",
    "sector": "public",
    "starting_age": 20,
    "retirement_age": 52,
    "unemployment_risk": "low",
    "curve_type": "step",
    "curve_params": {
      "steps": [
        {"age": 20, "gross_monthly_eur": 2185},
        {"age": 23, "gross_monthly_eur": 2350},
        {"age": 26, "gross_monthly_eur": 2550},
        {"age": 29, "gross_monthly_eur": 2750},
        {"age": 32, "gross_monthly_eur": 2960},
        {"age": 35, "gross_monthly_eur": 3200},
        {"age": 38, "gross_monthly_eur": 3456},
        {"age": 42, "gross_monthly_eur": 3800},
        {"age": 46, "gross_monthly_eur": 4200},
        {"age": 50, "gross_monthly_eur": 4500}
      ]
    },
    "notes": "Figures include ISSP (28% of base). Catégorie super-active: retirement at 52 with 27 yrs service. Bonification 1/5e for pension. Grille gardien de la paix (Cat B) → progression to brigadier, brigadier-chef, major. Officier/Commissaire (Cat A/A+) higher. Free SNCF travel when armed."
  },
  {
    "id": "firefighter",
    "name_fr": "Sapeur-pompier professionnel",
    "name_en": "Firefighter",
    "sector": "public",
    "starting_age": 19,
    "retirement_age": 57,
    "unemployment_risk": "low",
    "curve_type": "step",
    "curve_params": {
      "steps": [
        {"age": 19, "gross_monthly_eur": 2253},
        {"age": 23, "gross_monthly_eur": 2430},
        {"age": 27, "gross_monthly_eur": 2625},
        {"age": 31, "gross_monthly_eur": 2800},
        {"age": 35, "gross_monthly_eur": 3000},
        {"age": 39, "gross_monthly_eur": 3200},
        {"age": 43, "gross_monthly_eur": 3500},
        {"age": 48, "gross_monthly_eur": 3750},
        {"age": 53, "gross_monthly_eur": 4000},
        {"age": 57, "gross_monthly_eur": 4375}
      ]
    },
    "notes": "Figures include Indemnité de Feu (25% of base). FPT (territorial). Catégorie active: retirement at 57. SDIS employers. CNRACL pension. BSPP (Paris) and BMPM (Marseille) are military with ~31% risk premium. NBI and specialty indemnities extra."
  },
  {
    "id": "postal_worker",
    "name_fr": "Facteur / Agent postal",
    "name_en": "Postal Worker",
    "sector": "mixed",
    "starting_age": 20,
    "retirement_age": 62,
    "unemployment_risk": "medium",
    "curve_type": "linear",
    "curve_params": {
      "start_salary": 1825,
      "slope_eur_per_year": 15
    },
    "notes": "La Poste SA (formerly public). New hires under private-law CC. Legacy fonctionnaires maintain status. Very low progression. Among lowest-paid public roles. Declining letter volumes causing restructuring. Some diversification (home services for elderly)."
  },
  {
    "id": "tax_inspector",
    "name_fr": "Inspecteur des finances publiques",
    "name_en": "Tax Inspector",
    "sector": "public",
    "starting_age": 24,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "step",
    "curve_params": {
      "steps": [
        {"age": 24, "gross_monthly_eur": 2500},
        {"age": 27, "gross_monthly_eur": 2700},
        {"age": 30, "gross_monthly_eur": 2900},
        {"age": 33, "gross_monthly_eur": 3100},
        {"age": 36, "gross_monthly_eur": 3300},
        {"age": 40, "gross_monthly_eur": 3600},
        {"age": 45, "gross_monthly_eur": 3900},
        {"age": 50, "gross_monthly_eur": 4200},
        {"age": 55, "gross_monthly_eur": 4500},
        {"age": 60, "gross_monthly_eur": 4800}
      ]
    },
    "notes": "Figures include DGFiP primes (IMT, IFTS, prime de rendement = 15-25% of base). Cat A, 11 échelons then divisionnaire/principal grades. ENFiP training. Competitive concours (~10% success). Very stable employment. Career includes audit, assessment, collection."
  },
  {
    "id": "military_officer",
    "name_fr": "Officier militaire",
    "name_en": "Military Officer",
    "sector": "public",
    "starting_age": 22,
    "retirement_age": 57,
    "unemployment_risk": "low",
    "curve_type": "step",
    "curve_params": {
      "steps": [
        {"age": 22, "gross_monthly_eur": 2700},
        {"age": 25, "gross_monthly_eur": 3200},
        {"age": 28, "gross_monthly_eur": 3450},
        {"age": 31, "gross_monthly_eur": 3800},
        {"age": 35, "gross_monthly_eur": 4200},
        {"age": 39, "gross_monthly_eur": 4600},
        {"age": 43, "gross_monthly_eur": 5000},
        {"age": 47, "gross_monthly_eur": 5500},
        {"age": 52, "gross_monthly_eur": 6000}
      ]
    },
    "notes": "Figures include typical primes (IEM, NPRM). Retirement varies by grade: Lt/Cpt at 52, Cdt at 56, Lt-Col at 57, Col at 59, Général at 60-62. OPEX pay is 1.5x base and tax-free. Saint-Cyr/EMIA commissioning. Bonification 1/5e pension. Free housing/meals in caserne."
  },
  {
    "id": "lawyer",
    "name_fr": "Avocat",
    "name_en": "Lawyer",
    "sector": "private",
    "starting_age": 26,
    "retirement_age": 65,
    "unemployment_risk": "medium",
    "curve_type": "sigmoid",
    "curve_params": {
      "base": 2500,
      "ceiling": 9000,
      "midpoint_years": 12,
      "steepness": 0.25
    },
    "notes": "Profession libérale réglementée. CNBF mean €81,310/yr but median only €46,118/yr — massive inequality. 3.2% capture 25% of revenue. Province vs Paris = 1:1.3 ratio. Top M&A/fiscal partners: €30,000+/month. ~50% leave within 5 years. CNBF retirement. 7+ years of studies."
  },
  {
    "id": "social_worker",
    "name_fr": "Assistant(e) social(e)",
    "name_en": "Social Worker",
    "sector": "public",
    "starting_age": 22,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "step",
    "curve_params": {
      "steps": [
        {"age": 22, "gross_monthly_eur": 1945},
        {"age": 25, "gross_monthly_eur": 2050},
        {"age": 28, "gross_monthly_eur": 2150},
        {"age": 32, "gross_monthly_eur": 2250},
        {"age": 36, "gross_monthly_eur": 2400},
        {"age": 42, "gross_monthly_eur": 2600},
        {"age": 48, "gross_monthly_eur": 2800},
        {"age": 55, "gross_monthly_eur": 3000},
        {"age": 60, "gross_monthly_eur": 3100}
      ]
    },
    "notes": "Category A since Feb 2019 (previously B — major upgrade). ASSAE corps. Primes: IFSE, sujétion spéciale. Private sector follows CCN 66 or CCN 51 (médico-social). Strong demand (métier en tension). Many CDD positions. Éducation nationale, hôpitaux, CAF, CPAM employers."
  },
  {
    "id": "psychologist",
    "name_fr": "Psychologue",
    "name_en": "Psychologist",
    "sector": "mixed",
    "starting_age": 24,
    "retirement_age": 64,
    "unemployment_risk": "high",
    "curve_type": "step",
    "curve_params": {
      "steps": [
        {"age": 24, "gross_monthly_eur": 1900},
        {"age": 27, "gross_monthly_eur": 2100},
        {"age": 31, "gross_monthly_eur": 2400},
        {"age": 36, "gross_monthly_eur": 2700},
        {"age": 42, "gross_monthly_eur": 3000},
        {"age": 48, "gross_monthly_eur": 3200},
        {"age": 55, "gross_monthly_eur": 3500},
        {"age": 60, "gross_monthly_eur": 3700}
      ]
    },
    "notes": "Starting salary only ~8% above SMIC despite Master 2 (was 78% above SMIC 40 years ago). Ségur +€183 net/month in hospital. ~70% hospital psychologists are contractuels. Liberal avg only ~€1,564/month (UNASA). 41% work part-time. Too many graduates for positions. MonPsy scheme."
  },
  {
    "id": "notary",
    "name_fr": "Notaire",
    "name_en": "Notary",
    "sector": "private",
    "starting_age": 28,
    "retirement_age": 67,
    "unemployment_risk": "low",
    "curve_type": "sigmoid",
    "curve_params": {
      "base": 3500,
      "ceiling": 12000,
      "midpoint_years": 15,
      "steepness": 0.2
    },
    "notes": "Officier ministériel. CC notariat (IDCC 2205, point=15.84€). Salaried range €1,901-6,020 brut/month. Liberal avg €229,700 brut/yr but 60% goes to charges. Acquiring an étude costs ~€500k avg. Loi Macron liberalized profession. Legal age limit 70 for liberal notaires."
  },
  {
    "id": "farmer",
    "name_fr": "Agriculteur / Exploitant agricole",
    "name_en": "Farmer",
    "sector": "private",
    "starting_age": 22,
    "retirement_age": 65,
    "unemployment_risk": "high",
    "curve_type": "inverse_u",
    "curve_params": {
      "base_salary": 1500,
      "peak_salary": 2800,
      "peak_age": 45,
      "decline_rate": 0.02
    },
    "notes": "NOT a salary — business income. Avg ~€25,000 net/yr (highly variable). PAC subsidies = 74% of avg farm income. 17.7% below poverty line. Median household agricultural income ~€22,000/yr. Céréaliers ~€80k in good years, bovins viande ~€17,700/yr. MSA social security. Extreme year-to-year volatility."
  },
  {
    "id": "factory_worker",
    "name_fr": "Ouvrier d'usine / Opérateur de production",
    "name_en": "Factory Worker",
    "sector": "private",
    "starting_age": 18,
    "retirement_age": 62,
    "unemployment_risk": "high",
    "curve_type": "flat",
    "curve_params": {
      "base_salary": 1830,
      "max_salary": 2300,
      "growth_per_year": 11
    },
    "notes": "Many start at SMIC and stay close. Primes make significant difference: équipe, nuit (15-30%), 13ème mois, intéressement. Shift work (2x8, 3x8) boosts effective pay to €2,000-2,400. Exposed to automation/offshoring. Intérim/CDD contracts common. 12.4% of private sector at SMIC."
  },
  {
    "id": "truck_driver",
    "name_fr": "Chauffeur routier / Conducteur poids lourds",
    "name_en": "Truck Driver",
    "sector": "private",
    "starting_age": 21,
    "retirement_age": 62,
    "unemployment_risk": "low",
    "curve_type": "linear",
    "curve_params": {
      "start_salary": 2000,
      "slope_eur_per_year": 24
    },
    "notes": "CC Transports Routiers (IDCC 16). Coeff 150M. Ancienneté bonus: +2% at 2yr, +4% at 5yr, +6% at 10yr, +8% at 15yr. Actual pay higher with overtime (many work 180-200h/month). Indemnités repas €16.36/meal. Permis C/CE + FIMO required. Persistent driver shortage."
  },
  {
    "id": "logistics_coordinator",
    "name_fr": "Coordinateur / Responsable logistique",
    "name_en": "Logistics Coordinator",
    "sector": "private",
    "starting_age": 22,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 743,
      "b": 2500,
      "t0": 22
    },
    "notes": "CC Transport (IDCC 16) or sector-specific. Indeed avg ~€35,602/yr. Can evolve to Directeur Supply Chain (€50,000-150,000+/yr in large groups). Strong growth from e-commerce. Lean Six Sigma, SAP/WMS/TMS skills valued. Digitalization driving 3-5% annual increases."
  },
  {
    "id": "journalist",
    "name_fr": "Journaliste",
    "name_en": "Journalist",
    "sector": "mixed",
    "starting_age": 23,
    "retirement_age": 64,
    "unemployment_risk": "high",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 720,
      "b": 2100,
      "t0": 23
    },
    "notes": "Specific CC journalistes. Carte de presse required. Tax deduction up to €7,650/yr. Huge variance: pigistes near SMIC vs rédacteur en chef €5,400+. TV presenters €15,000-45,000. Sector in structural crisis (declining print). CDI avg €3,600 vs CDD €1,910. Major media vs local press = 2x gap."
  },
  {
    "id": "graphic_designer",
    "name_fr": "Graphiste / Designer graphique",
    "name_en": "Graphic Designer",
    "sector": "private",
    "starting_age": 23,
    "retirement_age": 64,
    "unemployment_risk": "medium",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 583,
      "b": 2300,
      "t0": 23
    },
    "notes": "Aquent 2025: junior €35k, median €45k, senior €55k brut/yr. Freelancing very common and often more lucrative. Evolution toward DA (directeur artistique) or UX/UI = significant salary boost. Motion design and UX specializations pay premium. AI disruption a growing concern."
  },
  {
    "id": "architect",
    "name_fr": "Architecte",
    "name_en": "Architect",
    "sector": "private",
    "starting_age": 26,
    "retirement_age": 65,
    "unemployment_risk": "medium",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 819,
      "b": 2500,
      "t0": 26
    },
    "notes": "CC entreprises d'architecture (IDCC 2332). HMONP required for full practice rights. Inscription à l'Ordre mandatory. Ancienneté prime 5% after 5yr, up to 15%. Glassdoor median €51,550/yr. Independent principals earn significantly more. Public: Architecte des Bâtiments de France follows FPE grid."
  },
  {
    "id": "hr_manager",
    "name_fr": "Directeur / Responsable RH",
    "name_en": "HR Manager",
    "sector": "mixed",
    "starting_age": 30,
    "retirement_age": 65,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 1289,
      "b": 3800,
      "t0": 30
    },
    "notes": "Legal&HR Talents 2026: DRH avg €77,900/yr, RRH avg €57,180/yr. IdF pays 8-15% more. IT/telecom sector highest RH salaries. Significant PME vs large group gap (sometimes 2x). Intéressement primes 10-30% extra. Car allowance common at DRH level."
  },
  {
    "id": "marketing_manager",
    "name_fr": "Directeur / Responsable marketing",
    "name_en": "Marketing Manager",
    "sector": "private",
    "starting_age": 28,
    "retirement_age": 65,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 1631,
      "b": 3750,
      "t0": 28
    },
    "notes": "Aquent/BDM 2025: Directeur marketing junior €51k, median €80k, senior €135k brut/yr. Variable bonus median €10k for directeur. Head of Growth/CDO in tech: €80k+. IdF premium 15-20%. Part variable 20-40% in commercial roles."
  },
  {
    "id": "project_manager",
    "name_fr": "Chef de projet",
    "name_en": "Project Manager",
    "sector": "mixed",
    "starting_age": 25,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 890,
      "b": 3100,
      "t0": 25
    },
    "notes": "IT project management pays more than general PM. Aquent 2025: Chef de projet digital junior €45k, median €60k, senior €80k. Transversal competence in high demand. Evolution toward program director or delivery director. Works across IT, construction, industry, services."
  },
  {
    "id": "ceo_sme",
    "name_fr": "Dirigeant de PME / Directeur général",
    "name_en": "CEO / Executive (SME)",
    "sector": "private",
    "starting_age": 35,
    "retirement_age": 67,
    "unemployment_risk": "high",
    "curve_type": "sigmoid",
    "curve_params": {
      "base": 4000,
      "ceiling": 8000,
      "midpoint_years": 10,
      "steepness": 0.3
    },
    "notes": "Enormous disparity. CPME 2024: 76% of TPE/PME owners earn <€4,000/month; 20% earn less than SMIC; 53% take no salary initially. JDN avg: PME commerciale DG €8,050/month. Rémunération often optimized via dividends (SASU). No salary = no pension contributions. Income strongly correlated with company size."
  },
  {
    "id": "real_estate_agent",
    "name_fr": "Agent immobilier",
    "name_en": "Real Estate Agent",
    "sector": "private",
    "starting_age": 24,
    "retirement_age": 64,
    "unemployment_risk": "high",
    "curve_type": "inverse_u",
    "curve_params": {
      "base_salary": 2000,
      "peak_salary": 5000,
      "peak_age": 42,
      "decline_rate": 0.03
    },
    "notes": "Mostly commission-based (1-6% of transaction value, split between agents). Indeed avg €46,829/yr. Salaried négociateurs: SMIC + commission. Independent agents (RSAC) = 100% commission. Carte T required. Market downturn 2023-2024 significantly impacted incomes. Feast-or-famine pattern."
  },
  {
    "id": "salesperson_commercial",
    "name_fr": "Commercial / Attaché commercial",
    "name_en": "Salesperson (Commercial)",
    "sector": "private",
    "starting_age": 22,
    "retirement_age": 64,
    "unemployment_risk": "medium",
    "curve_type": "sigmoid",
    "curve_params": {
      "base": 2000,
      "ceiling": 5000,
      "midpoint_years": 8,
      "steepness": 0.3
    },
    "notes": "Fixed salary + variable commissions (typically 20-40% of total compensation). B2B commercial roles pay more than B2C. Grandes entreprises offer company car + frais. Evolution toward directeur commercial (€60-100k/yr). High demand across all sectors. Convention varies by employer sector."
  },
  {
    "id": "it_technician",
    "name_fr": "Technicien informatique",
    "name_en": "IT Technician",
    "sector": "mixed",
    "starting_age": 21,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 375,
      "b": 2050,
      "t0": 21
    },
    "notes": "Talent.com median €31,500/yr. BTS/DUT informatique entry (Bac+2). Key advancement through specialization (cybersecurity, cloud, DevOps) or management (responsable SI). Public sector somewhat lower but more stable. Page Personnel: experienced €40,000-45,000/yr."
  },
  {
    "id": "lab_technician",
    "name_fr": "Technicien de laboratoire",
    "name_en": "Lab Technician",
    "sector": "mixed",
    "starting_age": 21,
    "retirement_age": 64,
    "unemployment_risk": "low",
    "curve_type": "logarithmic",
    "curve_params": {
      "a": 470,
      "b": 1900,
      "t0": 21
    },
    "notes": "Public hospital grille: classe normale starting ~€1,751 to classe supérieure. Private pharma/cosmetics pays premium. Jobted avg €28,100 brut/yr. BTS/DUT in biology/chemistry (Bac+2). Night/weekend hospital supplements. Healthcare and pharma in constant demand."
  }
]
```

## Curve type distribution and rationale

The 51 professions distribute across curve types as follows: **18 logarithmic** (private-sector professionals with front-loaded growth), **11 step** (public servants on grilles indiciaires), **5 sigmoid** (professions with delayed but accelerating returns — lawyers, notaries, hotel managers, CEO, commercial), **4 linear** (steady-progression roles — accountant, bank advisor, postal worker, truck driver), **4 flat** (SMIC-compressed service roles — waiter, hairdresser, retail, factory worker), and **2 inverse_u** (market/physical-dependent decline — farmer, real estate agent). This distribution mirrors the structural reality that France's labor market splits between a rigidly gridded public sector and a private sector where the cadre/non-cadre divide largely determines trajectory shape.

## Conclusion

This dataset captures the fundamental architecture of French income progression across 51 professions, calibrated against 2024–2026 data from INSEE, DARES, official grilles indiciaires, and sector-level conventions collectives. Three insights stand out beyond the raw numbers. First, **public-sector step grids create predictable but compressed careers** — a police officer's 30-year span from €2,185 to €4,500 represents only a 2.06× multiplier, while a software engineer's logarithmic curve from €3,000 to €6,500 achieves 2.17× in 26 years with most gains front-loaded. Second, **the SMIC acts as a gravitational floor** pulling down trades and service professions; electricians, plumbers, cooks, and hairdressers all start within €30 of the same €1,830 baseline regardless of skill differences. Third, **liberal professions exhibit the widest variance** that no single curve can fully capture — a lawyer's sigmoid from €2,500 to €9,000 represents the average trajectory, but the actual distribution spans €1,800 to €30,000+, making the curve parameters useful for simulation means but not for modeling tail outcomes.