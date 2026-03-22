# Danish Profession Income Curve Dataset

**This dataset contains income curve models for 57 Danish professions**, built from official Danish salary statistics (Danmarks Statistik/DST), union collective agreements (overenskomster), IDA engineering salary surveys, and sector-specific salary data from 2024–2026. Each profession includes a mathematically consistent curve that models gross monthly income in DKK from career entry to retirement. The curve parameters are calibrated so that the formula reproduces both the stated starting and peak incomes.

All income figures are **gross monthly salary in DKK** (before tax), generally inclusive of standard pension contributions and basic supplements (tillæg), reflecting the Danish "standardberegnet månedsfortjeneste" concept where possible. Denmark's national average gross monthly salary was approximately **DKK 48,572–51,675** in 2024. The statutory retirement age is **67** (rising to 68 in 2030).

---

```json
[
  {
    "id": "nurse",
    "name": "Nurse",
    "sector": "healthcare",
    "starting_age": 25,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 30000,
      "peak_monthly_gross_dkk": 42000,
      "curve_parameters": {
        "a": 3190.0,
        "b": 30000.0
      }
    },
    "notes": "Logarithmic curve fits nurse salary well: fast early growth from anciennitet steps (4yr, 8yr, 10yr tillæg), then flattening. Based on DSR overenskomst 2024/2025 and CEPOS/DST 2024 avg of 45,300 incl. full pension. Base reflects nyuddannet grundløn ~30,000; peak reflects experienced specialist nurse."
  },
  {
    "id": "doctor_gp",
    "name": "Doctor (GP)",
    "sector": "healthcare",
    "starting_age": 28,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "s_curve",
      "base_monthly_gross_dkk": 42000,
      "peak_monthly_gross_dkk": 90000,
      "curve_parameters": {
        "L": 48000.0,
        "k": 0.40,
        "x0": 10.0
      }
    },
    "notes": "S-curve captures slow early years as KBU/reservelæge, rapid growth during specialization, and plateau as established GP. Starting salary from Yngre Læger overenskomst; peak from PLO data (self-employed GP avg ~116,000, employed specialist ~68,000; 90,000 as blended estimate)."
  },
  {
    "id": "surgeon",
    "name": "Surgeon",
    "sector": "healthcare",
    "starting_age": 28,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "s_curve",
      "base_monthly_gross_dkk": 45000,
      "peak_monthly_gross_dkk": 90000,
      "curve_parameters": {
        "L": 45000.0,
        "k": 0.35,
        "x0": 12.0
      }
    },
    "notes": "S-curve reflects long surgical training period before overlæge appointment at ~12 years. Base from reservelæge salary on surgical ward incl. vagttillæg; peak from Overlægeforeningen data (overlæge 75,000-95,000 incl. tillæg and pension)."
  },
  {
    "id": "dentist",
    "name": "Dentist",
    "sector": "healthcare",
    "starting_age": 27,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 45000,
      "peak_monthly_gross_dkk": 70000,
      "curve_parameters": {
        "a": 6731.0,
        "b": 45000.0
      }
    },
    "notes": "Logarithmic growth fits employed dentists well: strong early income growth as experience accumulates, then gradual leveling. Base from nyuddannet ansat tandlæge; peak for experienced employed dentist. Klinikejere (practice owners) earn substantially more (80,000-150,000). CEPOS/DST 2022 avg 66,400."
  },
  {
    "id": "physiotherapist",
    "name": "Physiotherapist",
    "sector": "healthcare",
    "starting_age": 25,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 30000,
      "peak_monthly_gross_dkk": 40000,
      "curve_parameters": {
        "a": 2659.0,
        "b": 30000.0
      }
    },
    "notes": "Modest logarithmic growth. Public sector dominant with anciennitet-based increases. Based on Danske Fysioterapeuter overenskomst and CEPOS 2022 avg of 40,400 incl. pension. Limited salary ceiling compared to other healthcare professions."
  },
  {
    "id": "pharmacist",
    "name": "Pharmacist",
    "sector": "healthcare",
    "starting_age": 27,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 38000,
      "peak_monthly_gross_dkk": 65000,
      "curve_parameters": {
        "a": 7270.0,
        "b": 38000.0
      }
    },
    "notes": "Logarithmic curve captures steady growth boosted by pharma industry salaries. Base from Pharma Danmark nyuddannet data; peak reflects experienced industry pharmacist. Hospital/apotek pharmacists earn less (~55,000). CEPOS 2022 avg 69,500 incl. pension skewed by industry roles."
  },
  {
    "id": "psychologist",
    "name": "Psychologist",
    "sector": "healthcare",
    "starting_age": 28,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "s_curve",
      "base_monthly_gross_dkk": 35000,
      "peak_monthly_gross_dkk": 55000,
      "curve_parameters": {
        "L": 20000.0,
        "k": 0.40,
        "x0": 8.0
      }
    },
    "notes": "S-curve reflects slow initial growth then significant jump at autorisation (~2-3 years) and further growth to specialkonsulent/chefkonsulent level. Based on Dansk Psykolog Forening overenskomst and CEPOS 2022 avg of 49,400."
  },
  {
    "id": "primary_school_teacher",
    "name": "Primary School Teacher",
    "sector": "education",
    "starting_age": 25,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "stepwise",
      "base_monthly_gross_dkk": 33000,
      "peak_monthly_gross_dkk": 48000,
      "curve_parameters": {
        "steps": [
          {"year": 0, "income": 33000},
          {"year": 4, "income": 37000},
          {"year": 8, "income": 40000},
          {"year": 12, "income": 43000},
          {"year": 20, "income": 46000},
          {"year": 30, "income": 48000}
        ]
      }
    },
    "notes": "Stepwise curve matches Danmarks Lærerforening salary scale with automatic trin increases at 4, 8, and 12 years plus undervisertillæg. Base incl. grundbeløb and basic tillæg; peak incl. kvalifikationstillæg. CEPOS 2024 avg ~48,400 incl. pension."
  },
  {
    "id": "high_school_teacher",
    "name": "High School Teacher",
    "sector": "education",
    "starting_age": 27,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "stepwise",
      "base_monthly_gross_dkk": 39000,
      "peak_monthly_gross_dkk": 52000,
      "curve_parameters": {
        "steps": [
          {"year": 0, "income": 39000},
          {"year": 3, "income": 42000},
          {"year": 4, "income": 44000},
          {"year": 7, "income": 48000},
          {"year": 15, "income": 50000},
          {"year": 25, "income": 52000}
        ]
      }
    },
    "notes": "Stepwise from GL (Gymnasieskolernes Lærerforening) salary scales. Steps correspond to adjunkt/lektor promotion and annual increments for first 7 years. Average local tillæg ~10.7% adds to central minimums. CEPOS avg ~51,900."
  },
  {
    "id": "university_professor",
    "name": "University Professor",
    "sector": "education",
    "starting_age": 30,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "stepwise",
      "base_monthly_gross_dkk": 43000,
      "peak_monthly_gross_dkk": 85000,
      "curve_parameters": {
        "steps": [
          {"year": 0, "income": 43000},
          {"year": 5, "income": 50000},
          {"year": 10, "income": 62000},
          {"year": 15, "income": 75000},
          {"year": 20, "income": 85000}
        ]
      }
    },
    "notes": "Stepwise career modeled from postdoc through academic ranks: postdoc (43,000) → adjunkt (50,000) → lektor (62,000) → professor MSO (75,000) → full professor (85,000). Based on University of Copenhagen 2024 salary data and DM.dk tables. Lønramme 37 for professors."
  },
  {
    "id": "kindergarten_teacher",
    "name": "Kindergarten Teacher",
    "sector": "education",
    "starting_age": 25,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 29000,
      "peak_monthly_gross_dkk": 40000,
      "curve_parameters": {
        "a": 2925.0,
        "b": 29000.0
      }
    },
    "notes": "Logarithmic growth with grundløn increases at 6 and 10 years per BUPL overenskomst. Trepartsaftale 2024 added ~1,800 kr/month lønløft. CEPOS 2024 avg ~40,100 incl. pension. Base excl. Copenhagen tillæg."
  },
  {
    "id": "electrician",
    "name": "Electrician",
    "sector": "trades",
    "starting_age": 21,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 30000,
      "peak_monthly_gross_dkk": 45000,
      "curve_parameters": {
        "a": 3896.0,
        "b": 30000.0
      }
    },
    "notes": "Logarithmic growth typical for skilled trades: rapid initial increases then plateau. Base from nyuddannet svend; peak reflects experienced/specialized electrician. CEPOS/DST 2024 total compensation avg 45,300. Akkordløn can push higher. Overenskomst: TEKNIQ/Dansk El-Forbund."
  },
  {
    "id": "plumber",
    "name": "Plumber",
    "sector": "trades",
    "starting_age": 21,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 30000,
      "peak_monthly_gross_dkk": 45000,
      "curve_parameters": {
        "a": 3896.0,
        "b": 30000.0
      }
    },
    "notes": "Similar to electrician trajectory. VVS-installatører among highest-paid trades. Based on Blik og Rør union 2025 data (avg svend timeløn ~243 kr/hr) and DST LONS30. Overenskomst: TEKNIQ/Blik og Rør/Dansk Metal."
  },
  {
    "id": "carpenter",
    "name": "Carpenter",
    "sector": "trades",
    "starting_age": 21,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 28000,
      "peak_monthly_gross_dkk": 40000,
      "curve_parameters": {
        "a": 3117.0,
        "b": 28000.0
      }
    },
    "notes": "Standard trades logarithmic curve. Base from UG.dk nyuddannet tømrer (~32,743 avg, lower without akkord). Bygningsoverenskomsten 3F/Dansk Byggeri minimalløn 142.40 kr/hr (2024). Akkordarbejde can significantly increase earnings."
  },
  {
    "id": "bricklayer",
    "name": "Bricklayer",
    "sector": "trades",
    "starting_age": 21,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 28000,
      "peak_monthly_gross_dkk": 40000,
      "curve_parameters": {
        "a": 3117.0,
        "b": 28000.0
      }
    },
    "notes": "Similar trajectory to carpenter. Akkord earnings can push higher. Based on DA StrukturStatistik 2023 (median employer cost 313 kr/hr) and Randstad avg ~34,000. Overenskomst: DI/3F."
  },
  {
    "id": "welder",
    "name": "Welder",
    "sector": "trades",
    "starting_age": 20,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 27000,
      "peak_monthly_gross_dkk": 38000,
      "curve_parameters": {
        "a": 2841.0,
        "b": 27000.0
      }
    },
    "notes": "Slightly lower than other trades due to shorter training. Offshore/specialized welders can earn significantly more. Based on lontjek.dk 2026 data and Dansk Metal/3F overenskomst. Range 23,151-39,904."
  },
  {
    "id": "auto_mechanic",
    "name": "Auto Mechanic",
    "sector": "trades",
    "starting_age": 21,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 27000,
      "peak_monthly_gross_dkk": 38000,
      "curve_parameters": {
        "a": 2857.0,
        "b": 27000.0
      }
    },
    "notes": "Standard trades logarithmic. Based on indkomsten.dk 2025 avg 32,500 and Dansk Metal overenskomst. Brand specialization and heavy vehicle certification can boost salary. Værkfører roles reach 42,000+."
  },
  {
    "id": "software_developer",
    "name": "Software Developer",
    "sector": "technology",
    "starting_age": 25,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 38000,
      "peak_monthly_gross_dkk": 70000,
      "curve_parameters": {
        "a": 8508.0,
        "b": 38000.0
      }
    },
    "notes": "Steep logarithmic growth driven by high demand and rapid skill accumulation. Base from PROSA/IDA nyuddannet data; peak for senior developer/architect level. Lead/CTO roles exceed 80,000-120,000. Very low unemployment (~2-3%) driving salary growth."
  },
  {
    "id": "it_sysadmin",
    "name": "IT Systems Administrator",
    "sector": "technology",
    "starting_age": 23,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 33000,
      "peak_monthly_gross_dkk": 50000,
      "curve_parameters": {
        "a": 4467.0,
        "b": 33000.0
      }
    },
    "notes": "Moderate logarithmic growth. Lower paid than software developers; more operational/support focused. Based on lontjek.dk 2026 and CA løntjek (range 35,970-53,280). Indkomsten.dk 2025 avg ~41,500."
  },
  {
    "id": "data_scientist",
    "name": "Data Scientist",
    "sector": "technology",
    "starting_age": 26,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 42000,
      "peak_monthly_gross_dkk": 75000,
      "curve_parameters": {
        "a": 8828.0,
        "b": 42000.0
      }
    },
    "notes": "Strong logarithmic growth driven by high demand in pharma (Novo Nordisk) and finance sectors. Base from IDA cand.scient. minimalløn 2026 (47,400) adjusted for actual starting; peak from senior data scientist roles (75,000-108,000). Djøf/Randstad avg 55,000-63,000 incl. pension."
  },
  {
    "id": "ux_designer",
    "name": "UX Designer",
    "sector": "technology",
    "starting_age": 25,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 33000,
      "peak_monthly_gross_dkk": 55000,
      "curve_parameters": {
        "a": 5850.0,
        "b": 33000.0
      }
    },
    "notes": "Moderate-to-strong logarithmic growth. Wide salary spread depending on education level (bootcamp vs. master's). Base from Randstad entry-level; peak reflects experienced specialist/head of design. Levels.fyi Denmark median ~47,600/month."
  },
  {
    "id": "accountant",
    "name": "Accountant",
    "sector": "finance",
    "starting_age": 24,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "s_curve",
      "base_monthly_gross_dkk": 35000,
      "peak_monthly_gross_dkk": 65000,
      "curve_parameters": {
        "L": 30000.0,
        "k": 0.40,
        "x0": 8.0
      }
    },
    "notes": "S-curve captures the significant salary jump at statsautoriseret revisor certification (~5-8 years). Base from registreret revisor/bogholder entry; peak for experienced statsautoriseret revisor. Partners at Big 4 firms earn substantially more. Based on Randstad, lontjek.dk, and DST data."
  },
  {
    "id": "financial_analyst",
    "name": "Financial Analyst",
    "sector": "finance",
    "starting_age": 26,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 38000,
      "peak_monthly_gross_dkk": 65000,
      "curve_parameters": {
        "a": 7225.0,
        "b": 38000.0
      }
    },
    "notes": "Logarithmic growth with strong initial increases. Finance sector pays well with 5-10% bonus typical. Based on Finansforbundet data, lontjek.dk 2025, and sector salary guides. Investment banking roles can exceed 80,000."
  },
  {
    "id": "bank_clerk",
    "name": "Bank Clerk",
    "sector": "finance",
    "starting_age": 21,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 28000,
      "peak_monthly_gross_dkk": 45000,
      "curve_parameters": {
        "a": 4416.0,
        "b": 28000.0
      }
    },
    "notes": "Logarithmic growth from entry bankrådgiver to senior positions. Base from post-finansøkonom entry level; peak for experienced rådgiver. Filialdirektør roles reach 67,000-100,000. Based on BlivFinanselev.dk, Finansforbundet, and lontjek.dk."
  },
  {
    "id": "hr_manager",
    "name": "HR Manager",
    "sector": "finance",
    "starting_age": 27,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "s_curve",
      "base_monthly_gross_dkk": 38000,
      "peak_monthly_gross_dkk": 70000,
      "curve_parameters": {
        "L": 32000.0,
        "k": 0.35,
        "x0": 12.0
      }
    },
    "notes": "S-curve models slow konsulent-level start, then acceleration through HRBP to HR-chef/direktør roles. Base from HR-konsulent entry; peak for HR-chef. CA Løntjek range: 57,366-108,978 for HR-chef. Indkomsten.dk 2025 avg ~63,000."
  },
  {
    "id": "marketing_manager",
    "name": "Marketing Manager",
    "sector": "finance",
    "starting_age": 26,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "s_curve",
      "base_monthly_gross_dkk": 32000,
      "peak_monthly_gross_dkk": 65000,
      "curve_parameters": {
        "L": 33000.0,
        "k": 0.35,
        "x0": 10.0
      }
    },
    "notes": "S-curve captures progression from coordinator to marketingchef. Base from nyuddannet cand.merc. marketing entry; peak for senior marketingchef. Business Danmark 2022 avg ~55,068 for marketingchef. CA Løntjek: 40,145-77,478."
  },
  {
    "id": "lawyer",
    "name": "Lawyer",
    "sector": "legal",
    "starting_age": 27,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "s_curve",
      "base_monthly_gross_dkk": 37000,
      "peak_monthly_gross_dkk": 80000,
      "curve_parameters": {
        "L": 43000.0,
        "k": 0.50,
        "x0": 8.0
      }
    },
    "notes": "S-curve with steep mid-career transition at advokatbestalling (after 3 years as fuldmægtig). Base from advokatfuldmægtig 1st year (Djøf data); peak for experienced advokat (not partner). Partners at top firms earn 150,000-200,000+. Jobindex avg ~65,582."
  },
  {
    "id": "judge",
    "name": "Judge",
    "sector": "legal",
    "starting_age": 42,
    "retirement_age": 70,
    "income_curve": {
      "curve_type": "stepwise",
      "base_monthly_gross_dkk": 70000,
      "peak_monthly_gross_dkk": 95000,
      "curve_parameters": {
        "steps": [
          {"year": 0, "income": 70000},
          {"year": 5, "income": 78000},
          {"year": 10, "income": 85000},
          {"year": 20, "income": 95000}
        ]
      }
    },
    "notes": "Stepwise progression through judicial ranks: byretsdommer (70,000) → landsdommer (85,000) → højesteretsdommer (95,000+). Late career entry after 15-20 years legal experience. Based on Danmarks Domstole lønramme 37-40 data and dommerbystaal.dk. Judges may serve to age 70."
  },
  {
    "id": "civil_servant",
    "name": "Civil Servant (Mid-Level)",
    "sector": "legal",
    "starting_age": 27,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "stepwise",
      "base_monthly_gross_dkk": 36000,
      "peak_monthly_gross_dkk": 60000,
      "curve_parameters": {
        "steps": [
          {"year": 0, "income": 36000},
          {"year": 3, "income": 40000},
          {"year": 6, "income": 44000},
          {"year": 10, "income": 50000},
          {"year": 15, "income": 55000},
          {"year": 20, "income": 60000}
        ]
      }
    },
    "notes": "Stepwise AC fuldmægtig → specialkonsulent → chefkonsulent → kontorchef path. Based on Djøf.dk 2025 salary tables and SDU budget data. Includes rådighedstillæg (~5,000-7,000 extra). Pension 18.07% paid on top by employer. OK24 delivered ~5.9% increase."
  },
  {
    "id": "secretary",
    "name": "Secretary / Administrative Assistant",
    "sector": "legal",
    "starting_age": 20,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "linear",
      "base_monthly_gross_dkk": 25500,
      "peak_monthly_gross_dkk": 35000,
      "curve_parameters": {
        "slope": 202.1,
        "intercept": 25500.0
      }
    },
    "notes": "Slow linear growth characteristic of administrative roles with limited promotion pathways. Based on HK overenskomst løngrupper and lontjek.dk 2026. Range 25,000-41,000 with most clustering at lower end. Pension ~12-15%."
  },
  {
    "id": "retail_salesperson",
    "name": "Retail Salesperson",
    "sector": "retail",
    "starting_age": 18,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "linear",
      "base_monthly_gross_dkk": 22000,
      "peak_monthly_gross_dkk": 28000,
      "curve_parameters": {
        "slope": 122.4,
        "intercept": 22000.0
      }
    },
    "notes": "Very slow linear growth. HK Handel overenskomst 2024 minimums: ufaglært 134.92 kr/hr (~21,627/month), faglært 139.78 kr/hr (~22,411/month). Minimal geographic variation. Most workers near minimum rates. Afdelingsleder roles offer modest uplift."
  },
  {
    "id": "cashier",
    "name": "Cashier",
    "sector": "retail",
    "starting_age": 18,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "linear",
      "base_monthly_gross_dkk": 22000,
      "peak_monthly_gross_dkk": 26000,
      "curve_parameters": {
        "slope": 81.6,
        "intercept": 22000.0
      }
    },
    "notes": "Near-flat linear growth, the lowest slope in this dataset. Similar to retail salesperson. Covered by HK Handel overenskomst. Often part-time roles. Based on Dagens.dk and HK.dk data. Kasseassistentarbejde avg ~22,679 nyuddannet."
  },
  {
    "id": "waiter",
    "name": "Waiter / Waitress",
    "sector": "retail",
    "starting_age": 18,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "linear",
      "base_monthly_gross_dkk": 23000,
      "peak_monthly_gross_dkk": 30000,
      "curve_parameters": {
        "slope": 142.9,
        "intercept": 23000.0
      }
    },
    "notes": "Slow linear growth. 3F/HORESTA overenskomst 2025: ufaglært 147.02 kr/hr, tillært 172.26 kr/hr, faglært 178.20 kr/hr. Provisionsløn (commission-based) tjenere may earn more. Tips supplement income. OK25 added 10.75 kr/hr over agreement period."
  },
  {
    "id": "chef",
    "name": "Chef / Cook",
    "sector": "retail",
    "starting_age": 22,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 26000,
      "peak_monthly_gross_dkk": 42000,
      "curve_parameters": {
        "a": 4178.0,
        "b": 26000.0
      }
    },
    "notes": "Logarithmic growth as skills develop and promotions to souschef/køkkenchef occur. Base from nyuddannet kok; peak for experienced køkkenchef. CEPOS/DST 2024 avg 33,900. Fine dining / Michelin chefs earn significantly more. 3F hotel/restaurant overenskomst."
  },
  {
    "id": "hotel_receptionist",
    "name": "Hotel Receptionist",
    "sector": "retail",
    "starting_age": 21,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 24000,
      "peak_monthly_gross_dkk": 35000,
      "curve_parameters": {
        "a": 2857.0,
        "b": 24000.0
      }
    },
    "notes": "Moderate logarithmic growth. Indkomsten.dk 2025 avg 28,500. Lontjek.dk: entry 24,742-30,521, after 5 years 27,617-33,747. Front Office Manager roles at upper end. 3F Privat Service overenskomst."
  },
  {
    "id": "social_worker",
    "name": "Social Worker",
    "sector": "social",
    "starting_age": 25,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 30000,
      "peak_monthly_gross_dkk": 45000,
      "curve_parameters": {
        "a": 3987.0,
        "b": 30000.0
      }
    },
    "notes": "Logarithmic growth through løntrin system (trin 30-55+). Based on socialraadgiverne.dk and CEPOS 2022 avg 41,200. Specialization (children, psychiatry, hospital) commands higher salary. Diplom/master tillæg adds 2,000-5,000 extra."
  },
  {
    "id": "childcare_worker",
    "name": "Childcare Worker",
    "sector": "social",
    "starting_age": 20,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "linear",
      "base_monthly_gross_dkk": 21000,
      "peak_monthly_gross_dkk": 25000,
      "curve_parameters": {
        "slope": 85.1,
        "intercept": 21000.0
      }
    },
    "notes": "Very slow linear growth; one of the lowest-paid professions in Denmark. Ufaglært position (no formal education required). FOA overenskomst løntrin 13-19. OK24 increased grundlønstillæg by 5,267 kr/year from April 2025. Pension rising to ~15.29%."
  },
  {
    "id": "elderly_care_worker",
    "name": "Elderly Care Worker",
    "sector": "social",
    "starting_age": 20,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "linear",
      "base_monthly_gross_dkk": 25000,
      "peak_monthly_gross_dkk": 32000,
      "curve_parameters": {
        "slope": 148.9,
        "intercept": 25000.0
      }
    },
    "notes": "Slow linear growth for SOSU-hjælper. OK24 delivered historically large increases (6.5% general + trepartsmidler). Vagttillæg can add significantly for aften/nat/weekend shifts. Based on FOA data and DST. SOSU-assistenter (1 step up) earn ~34,000 avg."
  },
  {
    "id": "truck_driver",
    "name": "Truck Driver",
    "sector": "transport",
    "starting_age": 21,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "linear",
      "base_monthly_gross_dkk": 28000,
      "peak_monthly_gross_dkk": 35000,
      "curve_parameters": {
        "slope": 152.2,
        "intercept": 28000.0
      }
    },
    "notes": "Slow linear growth. 3F Transport overenskomst (normalløn). Base for ufaglært; faglært chauffører earn more from start. Jobindex avg 30,109. DST standardberegnet ~36,300. 2023 overenskomst added ~3,150 kr/month (~11-12% total increase)."
  },
  {
    "id": "bus_driver",
    "name": "Bus Driver",
    "sector": "transport",
    "starting_age": 21,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "linear",
      "base_monthly_gross_dkk": 28500,
      "peak_monthly_gross_dkk": 34000,
      "curve_parameters": {
        "slope": 119.6,
        "intercept": 28500.0
      }
    },
    "notes": "Slow linear growth through 13 anciennitetstrin over career. AKT/3F overenskomst. DST avg ~34,290 incl. pension. Tillæg for ledbuskørsel, delt tjeneste, and uddannelse. Pension: 12% (10% employer, 2% employee)."
  },
  {
    "id": "airline_pilot",
    "name": "Airline Pilot",
    "sector": "transport",
    "starting_age": 24,
    "retirement_age": 65,
    "income_curve": {
      "curve_type": "s_curve",
      "base_monthly_gross_dkk": 35000,
      "peak_monthly_gross_dkk": 110000,
      "curve_parameters": {
        "L": 75000.0,
        "k": 0.35,
        "x0": 12.0
      }
    },
    "notes": "S-curve reflects transition from co-pilot to captain at ~10-15 years. Enormous salary variation by airline: budget carriers start at 19,000-25,000, SAS starts at ~58,000. Peak for experienced captain at major airline. SAS avg ~108,000. Mandatory retirement at 65 per aviation regulations."
  },
  {
    "id": "ship_captain",
    "name": "Ship Captain",
    "sector": "transport",
    "starting_age": 25,
    "retirement_age": 65,
    "income_curve": {
      "curve_type": "s_curve",
      "base_monthly_gross_dkk": 32000,
      "peak_monthly_gross_dkk": 75000,
      "curve_parameters": {
        "L": 43000.0,
        "k": 0.35,
        "x0": 10.0
      }
    },
    "notes": "S-curve models progression from junior officer through ranks to captain. Based on ansogningshjaelpen.dk 2026 comprehensive maritime salary guide. By ship type: container 60-85k, tanker 65-90k, offshore 70-100k. DIS tax benefit makes effective income higher. Søtillæg 8,000-15,000 extra."
  },
  {
    "id": "journalist",
    "name": "Journalist",
    "sector": "creative",
    "starting_age": 26,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 34000,
      "peak_monthly_gross_dkk": 52000,
      "curve_parameters": {
        "a": 4816.0,
        "b": 34000.0
      }
    },
    "notes": "Logarithmic growth. DJ Lønstatistik 2024: avg ~45,000 incl. pension, 3.0% annual growth. Base from starting overenskomst normalløn; peak for redaktør/pressechef level. DR journalists start higher (~52,500). Kommunikationschefer at top end (51,000-57,000)."
  },
  {
    "id": "graphic_designer",
    "name": "Graphic Designer",
    "sector": "creative",
    "starting_age": 23,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 30000,
      "peak_monthly_gross_dkk": 48000,
      "curve_parameters": {
        "a": 4729.0,
        "b": 30000.0
      }
    },
    "notes": "Logarithmic growth; among the lower-paid creative professions. CA løntjek range 35,738-52,520. Indkomsten.dk 2024 avg 32,000-33,000. Art directors and specialized digital designers earn more. Wide variation between print and digital roles."
  },
  {
    "id": "architect",
    "name": "Architect",
    "sector": "creative",
    "starting_age": 27,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 35000,
      "peak_monthly_gross_dkk": 60000,
      "curve_parameters": {
        "a": 6690.0,
        "b": 35000.0
      }
    },
    "notes": "Logarithmic growth. Architects earn ~8-12% less than engineers at equivalent experience. Sustainability/BIM credentials command 10-20% premium. Based on Arkitektforbundet/FAOD data and Jobindex 2024 avg ~47,500. Partner/director roles reach 55,000-75,000."
  },
  {
    "id": "civil_engineer",
    "name": "Civil Engineer",
    "sector": "engineering",
    "starting_age": 26,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 46000,
      "peak_monthly_gross_dkk": 70000,
      "curve_parameters": {
        "a": 6423.0,
        "b": 46000.0
      }
    },
    "notes": "Logarithmic growth per IDA Lønstatistik 2024/2025. IDA minimalløn 2026: civilingeniør 48,200 kr, diplomingeniør 45,300 kr. IDA new grad avg 45,492. IDA peak (~33yr experience) ~82,000. Private sector 15-20% higher than public. High demand."
  },
  {
    "id": "mechanical_engineer",
    "name": "Mechanical Engineer",
    "sector": "engineering",
    "starting_age": 26,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 45000,
      "peak_monthly_gross_dkk": 70000,
      "curve_parameters": {
        "a": 6690.0,
        "b": 45000.0
      }
    },
    "notes": "Very similar trajectory to civil engineer. Ranked 3rd-highest among engineering specializations in IDA data. Based on IDA Lønstatistik 2024/2025 with 27,851 responses. Broad industrial application creates stable demand."
  },
  {
    "id": "chemical_engineer",
    "name": "Chemical Engineer",
    "sector": "engineering",
    "starting_age": 27,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 45000,
      "peak_monthly_gross_dkk": 68000,
      "curve_parameters": {
        "a": 6155.0,
        "b": 45000.0
      }
    },
    "notes": "Logarithmic growth. IDA ranked kemi/biologi/biotek engineers as 2nd-highest paid specialization. Pharma sector (Novo Nordisk etc.) offers premium salaries. Based on IDA data and ansogningshjaelpen.dk 2026. Diplomingeniør food/chem starting ~49,000-50,500."
  },
  {
    "id": "farmer",
    "name": "Farmer",
    "sector": "agriculture",
    "starting_age": 21,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "gamma",
      "base_monthly_gross_dkk": 25000,
      "peak_monthly_gross_dkk": 38000,
      "curve_parameters": {
        "peak_year": 20,
        "alpha": 2.5,
        "beta": 0.125,
        "scale": 88.52
      }
    },
    "notes": "Gamma/hump curve reflects physical demands and income peaking mid-career. Formula: income(t) = base + scale * t^alpha * exp(-beta*t). Base for employed farmworker (3F agricultural overenskomst); self-employed farm owners have highly variable income. DST excludes agriculture from standard lønstatistik."
  },
  {
    "id": "factory_worker",
    "name": "Factory Worker",
    "sector": "agriculture",
    "starting_age": 18,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "linear",
      "base_monthly_gross_dkk": 25000,
      "peak_monthly_gross_dkk": 30000,
      "curve_parameters": {
        "slope": 102.0,
        "intercept": 25000.0
      }
    },
    "notes": "Slow linear growth. Industriens Overenskomst DI/CO-Industri mindsteløn 124.65 kr/hr. Randstad avg 26,645 (produktionsmedarbejder). Shift tillæg (aften/nat/weekend) can significantly increase total pay. Pension 11% employer-paid. Fritvalgsordning rising to 11%."
  },
  {
    "id": "warehouse_worker",
    "name": "Warehouse Worker",
    "sector": "agriculture",
    "starting_age": 18,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "linear",
      "base_monthly_gross_dkk": 24000,
      "peak_monthly_gross_dkk": 28000,
      "curve_parameters": {
        "slope": 81.6,
        "intercept": 24000.0
      }
    },
    "notes": "Near-flat linear growth. Ufaglært position. Randstad avg 25,000; DEKRA avg ~27,000; juuldanmark avg 26,434. Truckcertifikat and specialized logistics skills provide modest uplift. Covered by 3F/DI overenskomster. Pension ~12%."
  },
  {
    "id": "fisherman",
    "name": "Fisherman",
    "sector": "agriculture",
    "starting_age": 20,
    "retirement_age": 65,
    "income_curve": {
      "curve_type": "gamma",
      "base_monthly_gross_dkk": 25000,
      "peak_monthly_gross_dkk": 38000,
      "curve_parameters": {
        "peak_year": 15,
        "alpha": 2.0,
        "beta": 0.1333,
        "scale": 427.0
      }
    },
    "notes": "Gamma/hump curve reflects physically demanding work with peak earnings mid-career and decline as physical capacity reduces. Formula: income(t) = base + scale * t^alpha * exp(-beta*t). Many work as partsfiskere (share of catch value). Income is extremely variable by season and catch. DST excludes fishery from standard lønstatistik. Earlier retirement due to physical toll."
  },
  {
    "id": "police_officer",
    "name": "Police Officer",
    "sector": "public_safety",
    "starting_age": 23,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "stepwise",
      "base_monthly_gross_dkk": 30000,
      "peak_monthly_gross_dkk": 50000,
      "curve_parameters": {
        "steps": [
          {"year": 0, "income": 30000},
          {"year": 3, "income": 33000},
          {"year": 7, "income": 36000},
          {"year": 12, "income": 40000},
          {"year": 20, "income": 45000},
          {"year": 30, "income": 50000}
        ]
      }
    },
    "notes": "Stepwise progression through police ranks with anciennitet-based increases. Politiforbundet salary data Nov 2025. Significant extra income from shift work (nights/weekends add 15-25%). Higher ranks (politikommissær) at 48,000-58,000. CEPOS avg 43,300 incl. pension. Tjenestemandspension ~18%."
  },
  {
    "id": "firefighter",
    "name": "Firefighter",
    "sector": "public_safety",
    "starting_age": 28,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "linear",
      "base_monthly_gross_dkk": 30000,
      "peak_monthly_gross_dkk": 38000,
      "curve_parameters": {
        "slope": 205.1,
        "intercept": 30000.0
      }
    },
    "notes": "Slow linear growth. Most Danish firefighters are part-time (deltidsbrandmænd). Fulltime positions are rare. DST avg ~34,564. Holdleder/specialist roles add tillæg. Based on joblexia.com (DST data) and FOA/Falck overenskomst. Later career entry as many start after other training."
  },
  {
    "id": "soldier",
    "name": "Soldier (Military)",
    "sector": "public_safety",
    "starting_age": 20,
    "retirement_age": 35,
    "income_curve": {
      "curve_type": "flat",
      "base_monthly_gross_dkk": 26000,
      "peak_monthly_gross_dkk": 26000,
      "curve_parameters": {
        "income": 26000.0
      }
    },
    "notes": "Flat curve — the most controversial wage issue in Danish military. HKKF data shows a konstabel with 17 years earns only ~1,000 kr more in grundløn than new hire. Actual entry salary ~24,159 + militærtillæg 2,035 = ~26,194. Konstabler classified as ufaglærte. Most leave military by age 35. Short career span modeled here. Korporal/sergent ranks offer modest uplift."
  },
  {
    "id": "middle_manager",
    "name": "Middle Manager",
    "sector": "management",
    "starting_age": 33,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 45000,
      "peak_monthly_gross_dkk": 75000,
      "curve_parameters": {
        "a": 8372.0,
        "b": 45000.0
      }
    },
    "notes": "Logarithmic growth from first management position. Entry varies hugely by sector and prior experience. Lederne avg 60,439 (private sector). DM 2024: afdelingsleder median 62,431-74,224 (public, incl. pension). Sektionsleder/larger departments at upper end."
  },
  {
    "id": "ceo_director",
    "name": "CEO / Director (Large Company)",
    "sector": "management",
    "starting_age": 45,
    "retirement_age": 67,
    "income_curve": {
      "curve_type": "logarithmic",
      "base_monthly_gross_dkk": 100000,
      "peak_monthly_gross_dkk": 180000,
      "curve_parameters": {
        "a": 25515.0,
        "b": 100000.0
      }
    },
    "notes": "Logarithmic growth for a director of a large (non-C25) company. Enormous variation in CEO pay. C25 listed company CEOs earn avg ~2.5 million/month (62x avg employee salary). Data here represents a typical director of a company with 200-1000 employees. Based on DM 2024, Lederstof.dk, and Økonomisk Ugebrev data."
  }
]
```

---

## Methodology note

### Data sources and reliability hierarchy

This dataset draws on a tiered hierarchy of Danish salary sources. **Tier 1 (highest reliability):** Danmarks Statistik (DST) register-based "standardberegnet månedsfortjeneste" covering all employees; DA StrukturStatistik (employer-reported payroll data from Dansk Arbejdsgiverforening); and specific union overenskomst salary scales from DSR (nurses), Danmarks Lærerforening (teachers), GL (high school teachers), Dansk Metal (metalworkers), IDA (engineers), Politiforbundet (police), HKKF (soldiers), and FOA (care workers). **Tier 2:** CEPOS cross-profession analyses based on DST 2022–2024 data; IDA Lønstatistik 2024/2025 (27,851 responses); DJ Lønstatistik 2024 (journalists); Pharma Danmark; and Finansforbundet sector data. **Tier 3:** Aggregation sites including lontjek.dk (WageIndicator/ILO methodology), indkomsten.dk, Jobindex/Pengehjoernet, CA Løntjek, and Randstad salary guides. When sources conflicted, DST and union overenskomst data were prioritized. All figures target 2024–2025 values.

### Income definition

"Gross monthly DKK" in this dataset corresponds as closely as possible to the Danish concept of **standardberegnet månedsfortjeneste** — the standardized monthly earnings for a full-time 37-hour work week (160.33 hours/month). This includes base salary (grundløn), qualification and function supplements (tillæg), employer pension contributions, holiday pay accrual, and fringe benefits, but **excludes** overtime pay. For some lower-paid professions where only basic grundløn data was available, figures may slightly understate total compensation. For self-employed professions (GP, dentist, farmer), figures represent typical gross personal income before tax, not business revenue.

### Curve type selection logic

Each profession was assigned a curve type based on the empirical salary trajectory observed in the data:

- **Logarithmic** (28 professions) — chosen when salary data showed rapid early growth that progressively flattened over the career. This is the most common pattern in Danish salary data, driven by experience-based pay increases that deliver diminishing marginal returns. The formula `income(t) = a × ln(t + 1) + b` naturally produces this shape. Parameter `b` equals the starting salary; `a` is computed as `(peak − base) / ln(career_years + 1)`, ensuring the curve reaches peak income at retirement.

- **S-curve / logistic** (9 professions) — chosen for careers with a distinct transition point (certification, specialization, rank change) that creates slow-fast-slow dynamics. The formula `income(t) = base + L / (1 + exp(−k × (t − x0)))` was used. `L = peak − base` (the total salary range), `x0` is the midpoint year (when the steepest growth occurs), and `k` controls steepness. **Note:** The logistic function produces a small positive offset at t=0 (typically 1–5% above the stated base), which is an inherent property of the sigmoid shape.

- **Stepwise** (6 professions) — chosen for public-sector careers with formally defined salary scales (løntrin, lønrammer). Step values were derived from actual overenskomst tables and represent the gross monthly salary at each career milestone year.

- **Linear** (11 professions) — chosen for lower-paid or hourly-wage professions with slow, steady, approximately constant annual growth. The formula `income(t) = slope × t + intercept` is used, with `slope = (peak − base) / career_years` and `intercept = base`.

- **Gamma / hump** (2 professions) — chosen for physically demanding professions where earning capacity peaks mid-career and then declines. The formula `income(t) = base + scale × t^alpha × exp(−beta × t)` creates a hump shape peaking at `t = alpha / beta`. The `scale` parameter is computed to ensure `income(peak_year) = peak_monthly_gross_dkk`.

- **Flat** (1 profession) — used only for military soldier (konstabel), where HKKF data explicitly documents near-zero salary progression over a 15+ year career. The single `income` parameter represents the career-constant gross salary.

### Parameter computation

All curve parameters were computed analytically to ensure mathematical consistency between the `base_monthly_gross_dkk`, `peak_monthly_gross_dkk`, and the curve formula:

For **logarithmic** curves: `a = (peak − base) / ln(career_years + 1)` and `b = base`. The curve reaches exactly the peak income at the final career year.

For **s_curve** curves: `L = peak − base`. The `k` (steepness) and `x0` (midpoint) parameters were chosen to match the observed career trajectory shape: professions with sharp transitions (e.g., lawyer's advokatbestalling) use higher `k` (0.50); professions with gradual transitions use lower `k` (0.30–0.35).

For **gamma** curves: `beta = alpha / peak_year` and `scale = (peak − base) / (peak_year^alpha × exp(−alpha))`. This ensures `income(peak_year) = peak_monthly_gross_dkk` exactly.

For **linear** curves: `slope = (peak − base) / career_years` and `intercept = base`.

### Known limitations

1. **Pension inclusion varies**: DST/CEPOS "standardberegnet" figures include employer pension (typically 12–22%), while some union grundløn figures exclude it. We attempted to use pension-inclusive figures throughout but some inconsistency may remain.

2. **Geographic variation**: Copenhagen/Sjælland salaries are typically 8–15% higher than national averages. This dataset uses national averages.

3. **Self-employed professions**: GP, dentist, farmer, and fisherman income data is inherently more variable and less reliable than salaried employment data.

4. **Curve type simplification**: Real salary trajectories have more complexity (inflation adjustments, job changes, part-time transitions) than any single mathematical curve can capture. These models represent a stylized median career path.

5. **Temporal currency**: Most data reflects 2024–2025 salary levels. OK24 (2024 overenskomst) delivered ~6.5% increases plus targeted trepartsmidler for care workers, making some 2022 baseline data slightly outdated.

6. **S-curve boundary offset**: The logistic function produces income(0) slightly above the stated base (typically 1–5%). For precise simulation at t=0, subtract `L / (1 + exp(k × x0))` from the base to get an exact match, or accept the small offset as within data uncertainty.