# Ireland Income & Cost-of-Life Model (ICM) — 50-Profession Dataset

## TL;DR
- This dataset compiles 2025/2026 gross monthly income trajectories for 50 professions covering Ireland's full labour market, anchored to authoritative pay scales (gov.ie circulars, HSE consolidated salary scales 1 March 2025 and 1 August 2025, INMO, INTO, ASTI, Garda pay scales August 2025, Defence Forces pay info, SEO Construction Sector 2024, WRC ERO Early Years 2025) and recruiter salary guides (Morgan McKinley 2026, Engineers Ireland, Brightwater, Connect Trade Union).
- Ireland's State Pension age remains **66** — the previously planned increase to 67/68 was scrapped in 2021; deferral up to age 70 is permitted from 2024 in exchange for a higher rate. Mandatory retirement was raised from 60 to 62 in September 2024 for Gardaí, Defence Forces, firefighters and prison officers.
- Public-sector roles use **"step"** curves (published incremental scales); trades use **"piecewise"** (apprentice → qualified → senior); most private-sector roles fit **"logarithmic"** curves; commission/equity-heavy roles (investment banking, sales, surgical consultants, barristers) trend **"exponential"**.

## Key Findings
- **Public-sector pay scales** (teachers, nurses, gardaí, civil servants, defence forces, HSE clinicians) are published point-by-point and best modelled as STEP functions. The Public Service Agreement 2024-2026 applied increases of +2.25% (Jan 2024), +1% (Jun 2024), +1% (Oct 2024), +2% or €1,000 whichever greater (Mar 2025), +1% (Aug 2025), and +1% or €500 (Feb 2026).
- **Trades** (electrician, plumber, carpenter, welder, mechanic) follow a piecewise apprentice rate (years 1-4 ≈ 33%/50%/75%/90% of qualified rate) then a logarithmic curve to a craftsperson ceiling (~€48-56k full-time). The Sectoral Employment Order (Construction Sector) 2024 sets statutory minima from 1 August 2025: Craftsperson €22.84/hr; Category A operative €20.86/hr; Category B operative €19.96/hr.
- **High-value private sector** (software, finance, tech) shows logarithmic growth that plateaus around 8-12 years' experience (€90-120k for senior IC), with a smaller exponential tail for those who reach VP/Director.
- **Verified retirement age framework (May 2026)**: State Pension Age = 66 (Citizens Information / gov.ie). Pre-2013 public servants: typical retirement 65; post-2013 (Single Public Service Pension Scheme): aligned with State Pension age 66. Uniformed services (Gardaí, Defence Forces enlisted ≤ Captain, firefighters, prison officers): mandatory **62**, with extensions to 64 now being granted to retain experienced Garda investigators (Irish Times, March 2026).
- **HSE Consultant POCC23 scale is 6-point, not 9**: confirmed against HSE Consolidated Salary Scales 1 Aug 2025 (Grade 1101 Regional Director Clinical scale: €233,527 → €280,513).

## Details — JSON Dataset (50 professions)

```json
{
  "country": "Ireland",
  "currency": "EUR",
  "year_of_data": 2025,
  "income_basis": "gross_monthly",
  "state_pension_age": 66,
  "notes": "State Pension age remains 66; planned increase to 67/68 scrapped. Deferral to age 70 permitted from 2024 for higher rate. Mandatory retirement raised from 60 to 62 in Sept 2024 for Gardaí, Defence Forces, firefighters, prison officers. Pre-2013 public servants typically retire 65; post-2013 (Single Public Service Pension Scheme) align with State Pension age 66.",
  "professions": [
    {
      "name": "primary_school_teacher",
      "display_name": "Primary School Teacher",
      "sector": "public_education",
      "starting_age": 23,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 3270,
      "midcareer_monthly_gross_eur": 4900,
      "endcareer_monthly_gross_eur": 6500,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 39255},
          {"point": 2, "annual_eur": 41478},
          {"point": 4, "annual_eur": 45036},
          {"point": 8, "annual_eur": 51852},
          {"point": 12, "annual_eur": 58906},
          {"point": 16, "annual_eur": 65060},
          {"point": 22, "annual_eur": 72915},
          {"point": 25, "annual_eur": 76048, "note": "First long-service increment"},
          {"point": 27, "annual_eur": 78105, "note": "Second LSI"}
        ],
        "increment_frequency_years": 1,
        "long_service_increments_at_points": [25, 27]
      },
      "sources": ["INTO Circular 0050/2025 (1 Aug 2025)", "Department of Education Circular 0015/2025 (1 March 2025)", "gov.ie pay scales"],
      "confidence": "high",
      "notes": "Post-2012 entrant common basic scale, includes PME allowance. Excludes principal/post-of-responsibility allowances."
    },
    {
      "name": "secondary_school_teacher",
      "display_name": "Secondary (Post-Primary) School Teacher",
      "sector": "public_education",
      "starting_age": 23,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 3270,
      "midcareer_monthly_gross_eur": 4900,
      "endcareer_monthly_gross_eur": 6500,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 39255},
          {"point": 5, "annual_eur": 47286},
          {"point": 10, "annual_eur": 56006},
          {"point": 15, "annual_eur": 63059},
          {"point": 20, "annual_eur": 70074},
          {"point": 25, "annual_eur": 76048},
          {"point": 27, "annual_eur": 78105}
        ],
        "increment_frequency_years": 1
      },
      "sources": ["ASTI Post-2011 Common Basic Scale", "Circular 0015/2025 and 0051/2025", "Circular 0005/2026 (Feb 2026)"],
      "confidence": "high",
      "notes": "Identical common basic scale to primary post-2012. Most enter age 23-24 after 4-year subject degree + 2-year PME."
    },
    {
      "name": "early_childhood_educator",
      "display_name": "Early Childhood Educator",
      "sector": "private_education",
      "starting_age": 19,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 2535,
      "midcareer_monthly_gross_eur": 2785,
      "endcareer_monthly_gross_eur": 2960,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "type": "logarithmic",
        "formula": "monthly_eur = a + b * ln(years + 1)",
        "a": 2535,
        "b": 130,
        "ero_floors_2025_hourly_eur": {"educator": 15.00, "lead_educator": 16.00, "graduate_lead": 17.50, "deputy_manager": 17.85, "manager": 18.50, "graduate_manager": 20.25}
      },
      "sources": ["WRC Employment Regulation Order (Early Learning and Childcare Sector) 2025, effective 13 Oct 2025", "SIPTU 2025"],
      "confidence": "high",
      "notes": "Statutory minimum hourly rates. Limited career ceiling at room-leader/manager levels."
    },
    {
      "name": "university_lecturer",
      "display_name": "University Lecturer / Assistant Professor",
      "sector": "public_education",
      "starting_age": 30,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 4000,
      "midcareer_monthly_gross_eur": 5450,
      "endcareer_monthly_gross_eur": 8450,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": "AsstProf 1", "annual_eur": 47955},
          {"point": "AsstProf 5", "annual_eur": 56803},
          {"point": "AsstProf 10", "annual_eur": 65244},
          {"point": "AssocProf 1 (above bar)", "annual_eur": 63310},
          {"point": "AssocProf 5", "annual_eur": 85307},
          {"point": "AssocProf 9", "annual_eur": 101461}
        ],
        "increment_frequency_years": 1,
        "merit_bar_at_point": 10
      },
      "sources": ["University of Limerick HR salary scales 1 March 2025", "TCD academic pay scales 1 Feb 2026", "IFUT/TUI third level"],
      "confidence": "high",
      "notes": "PhD typically required. Promotion above 'bar' requires committee review."
    },
    {
      "name": "staff_nurse",
      "display_name": "Staff Nurse / Midwife",
      "sector": "public_healthcare",
      "starting_age": 23,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 3076,
      "midcareer_monthly_gross_eur": 3950,
      "endcareer_monthly_gross_eur": 4445,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 36919},
          {"point": 2, "annual_eur": 38871},
          {"point": 5, "annual_eur": 43200},
          {"point": 8, "annual_eur": 47000},
          {"point": 12, "annual_eur": 53340}
        ],
        "increment_frequency_years": 1,
        "location_allowance_range_eur": [2716, 4121],
        "specialist_qualification_allowance_eur": 2716
      },
      "sources": ["INMO Nursing/Midwifery Salary Scales 1 March 2025 and 1 Aug 2025 (+1%)", "HSE Consolidated Salary Scales 1 Aug 2025"],
      "confidence": "high",
      "notes": "Excludes night/weekend premia, on-call, location allowances. CNM 1/2 €60-72k; ANP €85k+."
    },
    {
      "name": "consultant_doctor",
      "display_name": "Hospital Consultant Doctor (POCC23)",
      "sector": "public_healthcare",
      "starting_age": 36,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 19460,
      "midcareer_monthly_gross_eur": 21500,
      "endcareer_monthly_gross_eur": 23375,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 233527},
          {"point": 2, "annual_eur": 246150},
          {"point": 3, "annual_eur": 259475},
          {"point": 4, "annual_eur": 266489},
          {"point": 5, "annual_eur": 273501},
          {"point": 6, "annual_eur": 280513}
        ],
        "increment_frequency_years": 1,
        "additional_earnings_note": "On-call, allowances and overtime can add €100k-€500k+ for senior consultants in understaffed Model 3 hospitals; one HSE consultant earned €909,608 total in 2025 (RTÉ, April 2026)."
      },
      "sources": ["HSE Consolidated Salary Scales 1 Aug 2025 (Grade 1101)", "IMO Consultant Salary Scales March 2025", "HSE HR Circular 008/2023 (POCC23)"],
      "confidence": "high",
      "notes": "Public-Only Consultant Contract 2023 (POCC23) is a 6-point scale. Entry typically age 35-40 after 5-year medical degree + intern + 3 BST + 5-6 HST + fellowships."
    },
    {
      "name": "intern_doctor",
      "display_name": "Intern Doctor (NCHD year 1)",
      "sector": "public_healthcare",
      "starting_age": 24,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 3847,
      "midcareer_monthly_gross_eur": 3847,
      "endcareer_monthly_gross_eur": 3847,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [{"point": 1, "annual_eur": 46160}],
        "increment_frequency_years": 1
      },
      "sources": ["HSE Consolidated Salary Scales 1 Aug 2025 (Grade 1554)"],
      "confidence": "high",
      "notes": "Single intern year before SHO. Excludes overtime/on-call (often 30-50% on top)."
    },
    {
      "name": "registrar_doctor",
      "display_name": "Registrar / Specialist Registrar (NCHD)",
      "sector": "public_healthcare",
      "starting_age": 27,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 5740,
      "midcareer_monthly_gross_eur": 7200,
      "endcareer_monthly_gross_eur": 8013,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": "Reg 1", "annual_eur": 68891},
          {"point": "Reg 6", "annual_eur": 81126},
          {"point": "SpR 1", "annual_eur": 77234},
          {"point": "SpR 4", "annual_eur": 84092},
          {"point": "SpR 7", "annual_eur": 96158}
        ],
        "increment_frequency_years": 1
      },
      "sources": ["HSE Consolidated Salary Scales 1 Aug 2025 (Grade 1538 Registrar, 1628 Specialist Registrar)"],
      "confidence": "high",
      "notes": "Combined trajectory through Registrar then Specialist Registrar grades."
    },
    {
      "name": "general_practitioner",
      "display_name": "General Practitioner (GP)",
      "sector": "private_healthcare",
      "starting_age": 30,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 7000,
      "midcareer_monthly_gross_eur": 9500,
      "endcareer_monthly_gross_eur": 11000,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "type": "logarithmic",
        "formula": "monthly_eur = a + b * ln(years + 1)",
        "a": 7000,
        "b": 1500,
        "ceiling_monthly_eur": 11500
      },
      "sources": ["IMG Connect HSE pay 2025", "Superprof Doctor Salary Ireland 2025"],
      "confidence": "medium",
      "notes": "Salaried GPs €76-91k; principals/partners can exceed €130k. Self-employed GMS contractors often work past 66."
    },
    {
      "name": "dentist",
      "display_name": "Dentist (general practice)",
      "sector": "private_healthcare",
      "starting_age": 24,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 5500,
      "midcareer_monthly_gross_eur": 8070,
      "endcareer_monthly_gross_eur": 10000,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "type": "logarithmic",
        "formula": "monthly_eur = a + b * ln(years + 1)",
        "a": 5500,
        "b": 1300,
        "hse_scale_min_eur": 74080,
        "hse_scale_max_eur": 107389
      },
      "sources": ["Dentistry Jobs Ireland 2025", "HSE Dental Surgeon scale"],
      "confidence": "medium",
      "notes": "Private associates often commission-based (35-45% of billings)."
    },
    {
      "name": "pharmacist",
      "display_name": "Pharmacist (community/hospital)",
      "sector": "healthcare",
      "starting_age": 23,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 3700,
      "midcareer_monthly_gross_eur": 6160,
      "endcareer_monthly_gross_eur": 7000,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "type": "logarithmic",
        "formula": "monthly_eur = a + b * ln(years + 1)",
        "a": 3700,
        "b": 1100,
        "ceiling_monthly_eur": 8500
      },
      "sources": ["Jobted Ireland 2025", "Glassdoor Pharmacist Ireland Mar 2026 (€74,000 avg)", "HSE pharmacist scales"],
      "confidence": "high",
      "notes": "Supervising/Chief Pharmacist tops €100-120k. PSI registration required."
    },
    {
      "name": "physiotherapist",
      "display_name": "Physiotherapist",
      "sector": "public_healthcare",
      "starting_age": 22,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 3755,
      "midcareer_monthly_gross_eur": 4775,
      "endcareer_monthly_gross_eur": 5370,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 45063},
          {"point": 6, "annual_eur": 53316},
          {"point": 12, "annual_eur": 61670},
          {"point": 14, "annual_eur": 64424, "note": "LSI1"}
        ],
        "increment_frequency_years": 1,
        "senior_min_eur": 64551,
        "senior_max_eur": 76007
      },
      "sources": ["HSE Consolidated Salary Scales 1 Aug 2025"],
      "confidence": "high",
      "notes": "Senior Physiotherapist scale begins at €64,551."
    },
    {
      "name": "paramedic",
      "display_name": "Paramedic / Advanced Paramedic (NAS)",
      "sector": "public_healthcare",
      "starting_age": 22,
      "retirement_age": 62,
      "starting_monthly_gross_eur": 3050,
      "midcareer_monthly_gross_eur": 4400,
      "endcareer_monthly_gross_eur": 5100,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 36600},
          {"point": 6, "annual_eur": 52800},
          {"point": 11, "annual_eur": 61200}
        ],
        "increment_frequency_years": 1
      },
      "sources": ["HSE Consolidated Salary Scales 1 Aug 2025 (NAS grades)"],
      "confidence": "medium",
      "notes": "Pension fast-accrual to age 62. Significant shift premia and overtime."
    },
    {
      "name": "garda",
      "display_name": "Garda (Police Officer)",
      "sector": "public_safety",
      "starting_age": 22,
      "retirement_age": 62,
      "starting_monthly_gross_eur": 3225,
      "midcareer_monthly_gross_eur": 4500,
      "endcareer_monthly_gross_eur": 4980,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": "Trainee", "annual_eur": 18408, "note": "€354/wk × 52, residential 36 weeks"},
          {"point": "Probationer 1", "annual_eur": 38694},
          {"point": 4, "annual_eur": 45000},
          {"point": 8, "annual_eur": 59736},
          {"point": "LSI1 (after 25 yrs)", "annual_eur": 62000}
        ],
        "increment_frequency_years": 1,
        "rent_allowance_eur": 4655,
        "unsocial_hours_premium_pct": 25
      },
      "sources": ["Garda Pay Scales August 2025 (garda.ie)", "Courts, Civil Law, Criminal Law and Superannuation (Misc Provisions) Act 2024"],
      "confidence": "high",
      "notes": "Mandatory retirement raised from 60 to 62 in Sept 2024; extensions to 64 now granted (Irish Times, Mar 2026). Sergeants/Inspectors/Superintendents have separate higher scales."
    },
    {
      "name": "defence_forces_private",
      "display_name": "Defence Forces — Private 3-Star",
      "sector": "public_safety",
      "starting_age": 19,
      "retirement_age": 50,
      "starting_monthly_gross_eur": 3455,
      "midcareer_monthly_gross_eur": 3900,
      "endcareer_monthly_gross_eur": 4250,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": "Recruit", "annual_eur": 31500},
          {"point": "3-Star qualified", "annual_eur": 41465, "note": "€27,759 in 2019 + 49% rise"},
          {"point": "Year 5", "annual_eur": 47000},
          {"point": "Year 12", "annual_eur": 51000}
        ],
        "increment_frequency_years": 1,
        "military_service_allowance_included": true,
        "overseas_deployment_tax_free_min_eur": 15000
      },
      "sources": ["military.ie Defence Forces Rates of Pay 2025", "Oireachtas Parliamentary Questions 8 May 2025"],
      "confidence": "high",
      "notes": "Mandatory retirement for enlisted ranks 50 (private/corporal). Officers/cadets retire at 60. Maximum recruit age increased to 39."
    },
    {
      "name": "defence_forces_officer",
      "display_name": "Defence Forces — Officer (Cadet/Lieutenant/Captain)",
      "sector": "public_safety",
      "starting_age": 22,
      "retirement_age": 60,
      "starting_monthly_gross_eur": 3780,
      "midcareer_monthly_gross_eur": 5750,
      "endcareer_monthly_gross_eur": 7500,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": "2nd Lt (school leaver)", "annual_eur": 45341},
          {"point": "Lieutenant", "annual_eur": 50677},
          {"point": "Captain mid", "annual_eur": 70500},
          {"point": "Commandant", "annual_eur": 90000}
        ],
        "increment_frequency_years": 1
      },
      "sources": ["Oireachtas PQ 8 May 2025", "Glassdoor Defence Forces Ireland 2026"],
      "confidence": "high",
      "notes": "Cadet pay rose from €30,884 (2019) to €45,341 (Mar 2025). Officer mandatory retirement now 60 (rising to 62)."
    },
    {
      "name": "firefighter",
      "display_name": "Firefighter / Firefighter-Paramedic (Dublin Fire Brigade)",
      "sector": "public_safety",
      "starting_age": 22,
      "retirement_age": 62,
      "starting_monthly_gross_eur": 3095,
      "midcareer_monthly_gross_eur": 4400,
      "endcareer_monthly_gross_eur": 4760,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 37133, "note": "€1,428.18/fortnight"},
          {"point": 4, "annual_eur": 47057},
          {"point": 7, "annual_eur": 53384},
          {"point": "Max", "annual_eur": 57130}
        ],
        "increment_frequency_years": 1
      },
      "sources": ["Dublin City Council Firefighter-Paramedic 2025 booklet"],
      "confidence": "high",
      "notes": "Mandatory retirement raised to 62 (Aug 2024). Shift, Sunday/PH premia ~25-50% uplift on top."
    },
    {
      "name": "civil_servant_eo",
      "display_name": "Civil Servant — Executive Officer (EO)",
      "sector": "public_administration",
      "starting_age": 23,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 2950,
      "midcareer_monthly_gross_eur": 4200,
      "endcareer_monthly_gross_eur": 4970,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 35417},
          {"point": 5, "annual_eur": 43200},
          {"point": 10, "annual_eur": 54850},
          {"point": "LSI1", "annual_eur": 57890},
          {"point": "LSI2", "annual_eur": 59650}
        ],
        "increment_frequency_years": 1
      },
      "sources": ["DPER Circular 16/2025 (1 Aug 2025)", "Circular 03/2026 local-bargaining skip points (1 Sept 2025)"],
      "confidence": "high",
      "notes": "PPC scale (post-1995). Local-bargaining skip-point at point 9 from Sept 2025."
    },
    {
      "name": "civil_servant_heo",
      "display_name": "Civil Servant — Higher Executive Officer (HEO)",
      "sector": "public_administration",
      "starting_age": 28,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 4630,
      "midcareer_monthly_gross_eur": 5640,
      "endcareer_monthly_gross_eur": 6240,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 55557},
          {"point": 4, "annual_eur": 62478},
          {"point": 7, "annual_eur": 67617},
          {"point": "LSI1", "annual_eur": 70720},
          {"point": "LSI2", "annual_eur": 74880}
        ],
        "increment_frequency_years": 1
      },
      "sources": ["DPER Circular 16/2025", "Forsa Civil Service Salary Scales"],
      "confidence": "high"
    },
    {
      "name": "civil_servant_ao",
      "display_name": "Civil Servant — Administrative Officer (AO, graduate entry)",
      "sector": "public_administration",
      "starting_age": 24,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 3145,
      "midcareer_monthly_gross_eur": 5400,
      "endcareer_monthly_gross_eur": 6240,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 37733},
          {"point": 5, "annual_eur": 50730},
          {"point": 10, "annual_eur": 64841},
          {"point": "LSI1", "annual_eur": 70720}
        ],
        "increment_frequency_years": 1
      },
      "sources": ["DPER Circular 16/2025", "Forsa Civil Service AO Standard Scale"],
      "confidence": "high"
    },
    {
      "name": "social_worker",
      "display_name": "Social Worker (HSE / Tusla)",
      "sector": "public_healthcare",
      "starting_age": 24,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 4070,
      "midcareer_monthly_gross_eur": 5260,
      "endcareer_monthly_gross_eur": 6010,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 48830},
          {"point": 6, "annual_eur": 58550},
          {"point": 12, "annual_eur": 70030},
          {"point": "LSI1", "annual_eur": 72100}
        ],
        "increment_frequency_years": 1
      },
      "sources": ["HSE Consolidated Salary Scales 1 Aug 2025 (Grade 3870)"],
      "confidence": "medium"
    },
    {
      "name": "psychologist",
      "display_name": "Clinical Psychologist (HSE)",
      "sector": "public_healthcare",
      "starting_age": 28,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 5570,
      "midcareer_monthly_gross_eur": 7400,
      "endcareer_monthly_gross_eur": 8430,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 66860},
          {"point": 5, "annual_eur": 79550},
          {"point": 10, "annual_eur": 95680},
          {"point": "LSI1", "annual_eur": 101100}
        ],
        "increment_frequency_years": 1
      },
      "sources": ["HSE Consolidated Salary Scales 1 Aug 2025"],
      "confidence": "medium",
      "notes": "Doctoral-level training (D.Clin.Psych.) so later starting age."
    },
    {
      "name": "solicitor",
      "display_name": "Solicitor",
      "sector": "professional_services",
      "starting_age": 25,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 6000,
      "midcareer_monthly_gross_eur": 9170,
      "endcareer_monthly_gross_eur": 12500,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "type": "logarithmic",
        "formula": "monthly_eur = a + b * ln(years + 1)",
        "a": 6000,
        "b": 2400,
        "top_5_firm_nq_eur": 80000,
        "top_5_firm_3pqe_eur": 110000
      },
      "sources": ["Spencer Lennox Legal Salaries Report 2025", "Morgan McKinley 2026 Solicitor", "Glassdoor NQ Solicitor Dublin Aug 2025 €72,006"],
      "confidence": "high",
      "notes": "Top-5 Dublin firms NQ rate €80k; mid-tier €60-65k; regional €45-55k."
    },
    {
      "name": "barrister",
      "display_name": "Barrister",
      "sector": "professional_services",
      "starting_age": 25,
      "retirement_age": 70,
      "starting_monthly_gross_eur": 1500,
      "midcareer_monthly_gross_eur": 7000,
      "endcareer_monthly_gross_eur": 14000,
      "curve_type": "exponential",
      "curve_parameters": {
        "type": "exponential",
        "formula": "monthly_eur = a * exp(k * years)",
        "a": 1500,
        "k": 0.17,
        "ceiling_monthly_eur": 30000
      },
      "sources": ["GradIreland Barrister 2025", "Bar of Ireland"],
      "confidence": "low",
      "notes": "Self-employed; first 3-5 years often very lean. Senior counsel €300k+."
    },
    {
      "name": "accountant_aca",
      "display_name": "Chartered Accountant (ACA / ACCA / CIMA)",
      "sector": "professional_services",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2700,
      "midcareer_monthly_gross_eur": 5420,
      "endcareer_monthly_gross_eur": 9170,
      "curve_type": "piecewise",
      "curve_parameters": {
        "type": "piecewise",
        "segments": [
          {"years": "0-3 (trainee)", "annual_eur_start": 32000, "annual_eur_end": 50000},
          {"years": "3-4 (NQ)", "annual_eur": 65000},
          {"years": "5-8 (FC/SFA)", "annual_eur_start": 70000, "annual_eur_end": 90000},
          {"years": "8-15 (FC/Director)", "annual_eur_start": 90000, "annual_eur_end": 140000},
          {"years": "15+ (CFO)", "annual_eur": 200000}
        ]
      },
      "sources": ["Morgan McKinley 2026 NQ Accountant €60-65k", "Barden NQ benchmark H1 2024 €65k"],
      "confidence": "high"
    },
    {
      "name": "financial_analyst",
      "display_name": "Financial Analyst (industry / IFSC)",
      "sector": "finance",
      "starting_age": 23,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3750,
      "midcareer_monthly_gross_eur": 6250,
      "endcareer_monthly_gross_eur": 9170,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 3750, "b": 1900},
      "sources": ["Morgan McKinley 2026 Accounting & Finance Ireland"],
      "confidence": "medium"
    },
    {
      "name": "investment_banker",
      "display_name": "Investment Banker (Dublin IFSC)",
      "sector": "finance",
      "starting_age": 23,
      "retirement_age": 60,
      "starting_monthly_gross_eur": 5800,
      "midcareer_monthly_gross_eur": 14000,
      "endcareer_monthly_gross_eur": 30000,
      "curve_type": "exponential",
      "curve_parameters": {"type": "exponential", "formula": "monthly_eur = a * exp(k * years)", "a": 5800, "k": 0.13, "bonus_multiplier_at_VP": "50-150% of base"},
      "sources": ["Morgan McKinley 2026 Banking & Markets", "Brightwater Salary Survey 2025"],
      "confidence": "medium"
    },
    {
      "name": "data_scientist",
      "display_name": "Data Scientist",
      "sector": "tech",
      "starting_age": 24,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 4400,
      "midcareer_monthly_gross_eur": 7100,
      "endcareer_monthly_gross_eur": 9580,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 4400, "b": 2100, "ceiling_monthly_eur": 11500},
      "sources": ["Morgan McKinley 2026 Data Scientist Dublin €65-80k mid", "Glassdoor Senior Data Scientist Dublin €85-103k"],
      "confidence": "high",
      "notes": "MNC tech employers (Google, Meta, AWS) push high end €100-150k+ TC."
    },
    {
      "name": "software_developer",
      "display_name": "Software Developer / Engineer",
      "sector": "tech",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3750,
      "midcareer_monthly_gross_eur": 6700,
      "endcareer_monthly_gross_eur": 9170,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 3750, "b": 1850, "FAANG_premium_multiplier": 1.6},
      "sources": ["Morgan McKinley 2026 Software Engineer Ireland €50-70k", "Levels.fyi Dublin €81-141k"],
      "confidence": "high",
      "notes": "Indigenous Irish SME pays €45-65k; US MNC base €75-110k + RSU."
    },
    {
      "name": "it_support",
      "display_name": "IT Support Technician / Helpdesk",
      "sector": "tech",
      "starting_age": 20,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2500,
      "midcareer_monthly_gross_eur": 3700,
      "endcareer_monthly_gross_eur": 4400,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2500, "b": 800},
      "sources": ["Morgan McKinley IT Support 2026", "Indeed IT support Ireland"],
      "confidence": "medium"
    },
    {
      "name": "civil_engineer",
      "display_name": "Civil Engineer",
      "sector": "engineering",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3170,
      "midcareer_monthly_gross_eur": 4500,
      "endcareer_monthly_gross_eur": 5830,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 3170, "b": 1100},
      "sources": ["Engineers Ireland Salary Survey", "Morgan McKinley Civil Engineer €50-65k"],
      "confidence": "high"
    },
    {
      "name": "mechanical_engineer",
      "display_name": "Mechanical Engineer",
      "sector": "engineering",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3300,
      "midcareer_monthly_gross_eur": 5500,
      "endcareer_monthly_gross_eur": 7080,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 3300, "b": 1500},
      "sources": ["Vickerstock Engineering Salary Ireland 2025", "Engineers Ireland", "Breagh Recruitment 2025"],
      "confidence": "high"
    },
    {
      "name": "architect",
      "display_name": "Architect",
      "sector": "professional_services",
      "starting_age": 24,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3000,
      "midcareer_monthly_gross_eur": 5000,
      "endcareer_monthly_gross_eur": 6700,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 3000, "b": 1300},
      "sources": ["RIAI Salary Survey 2024", "Morgan McKinley Architect Ireland"],
      "confidence": "medium"
    },
    {
      "name": "pharmaceutical_researcher",
      "display_name": "Pharmaceutical / Biotech Scientist",
      "sector": "life_sciences",
      "starting_age": 23,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3300,
      "midcareer_monthly_gross_eur": 5400,
      "endcareer_monthly_gross_eur": 7500,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 3300, "b": 1500},
      "sources": ["Morgan McKinley Life Sciences Ireland 2026", "Sigmar Salary Survey 2025"],
      "confidence": "medium"
    },
    {
      "name": "marketing_manager",
      "display_name": "Marketing Manager",
      "sector": "professional_services",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2900,
      "midcareer_monthly_gross_eur": 5800,
      "endcareer_monthly_gross_eur": 8330,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2900, "b": 1900},
      "sources": ["Morgan McKinley Marketing 2026"],
      "confidence": "medium"
    },
    {
      "name": "sales_representative",
      "display_name": "Sales Representative (B2B/SaaS)",
      "sector": "sales",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3000,
      "midcareer_monthly_gross_eur": 6700,
      "endcareer_monthly_gross_eur": 9200,
      "curve_type": "exponential",
      "curve_parameters": {"type": "exponential", "formula": "monthly_eur (OTE) = a * exp(k * years)", "a": 3000, "k": 0.10, "OTE_at_AE_eur": 90000, "OTE_at_Senior_AE_eur": 130000},
      "sources": ["Brightwater Sales Salary 2025"],
      "confidence": "medium"
    },
    {
      "name": "hr_specialist",
      "display_name": "HR Specialist / Manager",
      "sector": "professional_services",
      "starting_age": 23,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2800,
      "midcareer_monthly_gross_eur": 5000,
      "endcareer_monthly_gross_eur": 7000,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2800, "b": 1500},
      "sources": ["Morgan McKinley HR 2026", "CIPD Ireland survey"],
      "confidence": "medium"
    },
    {
      "name": "office_administrator",
      "display_name": "Office Administrator",
      "sector": "professional_services",
      "starting_age": 20,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2400,
      "midcareer_monthly_gross_eur": 3200,
      "endcareer_monthly_gross_eur": 3700,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2400, "b": 500},
      "sources": ["Morgan McKinley Office Support 2026"],
      "confidence": "medium"
    },
    {
      "name": "graphic_designer",
      "display_name": "Graphic Designer",
      "sector": "creative",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2600,
      "midcareer_monthly_gross_eur": 4000,
      "endcareer_monthly_gross_eur": 5000,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2600, "b": 850},
      "sources": ["IADT salary outcomes survey", "Indeed Graphic Designer Ireland 2025"],
      "confidence": "medium"
    },
    {
      "name": "journalist",
      "display_name": "Journalist",
      "sector": "creative",
      "starting_age": 23,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2700,
      "midcareer_monthly_gross_eur": 4200,
      "endcareer_monthly_gross_eur": 5600,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2700, "b": 1000},
      "sources": ["NUJ Ireland rate guide 2024", "Indeed Journalist Ireland"],
      "confidence": "medium"
    },
    {
      "name": "real_estate_agent",
      "display_name": "Real Estate / Estate Agent",
      "sector": "sales",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2500,
      "midcareer_monthly_gross_eur": 4500,
      "endcareer_monthly_gross_eur": 6000,
      "curve_type": "exponential",
      "curve_parameters": {"type": "exponential", "formula": "monthly_eur (OTE) = a * exp(k * years)", "a": 2500, "k": 0.09},
      "sources": ["IPAV/SCSI 2024 survey"],
      "confidence": "low"
    },
    {
      "name": "electrician",
      "display_name": "Electrician (Qualified)",
      "sector": "trades",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 4080,
      "midcareer_monthly_gross_eur": 4500,
      "endcareer_monthly_gross_eur": 4830,
      "curve_type": "piecewise",
      "curve_parameters": {
        "type": "piecewise",
        "segments": [
          {"phase": "Apprentice Y1", "annual_eur": 13500, "age": 18},
          {"phase": "Apprentice Y2", "annual_eur": 19500, "age": 19},
          {"phase": "Apprentice Y3", "annual_eur": 26000, "age": 20},
          {"phase": "Apprentice Y4", "annual_eur": 32500, "age": 21},
          {"phase": "Newly Qualified", "annual_eur": 48948, "hourly_eur": 23.49},
          {"phase": "5 yrs+", "annual_eur": 56500, "hourly_eur": 27.14},
          {"phase": "Senior/Industrial", "annual_eur": 60000}
        ]
      },
      "sources": ["Connect Trade Union Electrical Contracting Rates 2025", "SEO Construction Sector 2024", "Jobted Electrician €49,524 avg"],
      "confidence": "high",
      "notes": "4-year SOLAS apprenticeship. ESB / data-centre specialists €70-80k."
    },
    {
      "name": "plumber",
      "display_name": "Plumber",
      "sector": "trades",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3950,
      "midcareer_monthly_gross_eur": 4400,
      "endcareer_monthly_gross_eur": 4700,
      "curve_type": "piecewise",
      "curve_parameters": {
        "type": "piecewise",
        "segments": [
          {"phase": "Apprentice Y1-Y4", "annual_eur_range": [13500, 32500]},
          {"phase": "Qualified", "hourly_eur": 22.86, "annual_eur": 47550},
          {"phase": "Senior/self-employed", "annual_eur": 56000}
        ]
      },
      "sources": ["Connect Mechanical Industry Rates 2025-2026", "SEO Construction Sector 2024"],
      "confidence": "high"
    },
    {
      "name": "carpenter",
      "display_name": "Carpenter / Joiner",
      "sector": "trades",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3650,
      "midcareer_monthly_gross_eur": 4080,
      "endcareer_monthly_gross_eur": 4330,
      "curve_type": "piecewise",
      "curve_parameters": {
        "type": "piecewise",
        "segments": [
          {"phase": "Apprentice Y1-Y4", "annual_eur_range": [13500, 32500]},
          {"phase": "Craftsperson", "hourly_eur": 22.84, "annual_eur": 46300},
          {"phase": "Site foreman", "annual_eur": 55000}
        ]
      },
      "sources": ["SEO Construction Sector 2024 (€22.84/hr Craftsperson from 1 Aug 2025)"],
      "confidence": "high"
    },
    {
      "name": "welder",
      "display_name": "Welder / Metal Fabricator",
      "sector": "trades",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3550,
      "midcareer_monthly_gross_eur": 4250,
      "endcareer_monthly_gross_eur": 4670,
      "curve_type": "piecewise",
      "curve_parameters": {
        "type": "piecewise",
        "segments": [
          {"phase": "Qualified", "annual_eur": 42600},
          {"phase": "Coded/specialist", "annual_eur": 56000}
        ]
      },
      "sources": ["Indeed Welder Ireland 2025", "SOLAS apprenticeship rates"],
      "confidence": "medium"
    },
    {
      "name": "mechanic",
      "display_name": "Motor Mechanic",
      "sector": "trades",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3000,
      "midcareer_monthly_gross_eur": 3700,
      "endcareer_monthly_gross_eur": 4170,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 3000, "b": 700},
      "sources": ["Indeed Motor Mechanic Ireland 2025", "SIMI"],
      "confidence": "medium"
    },
    {
      "name": "construction_laborer",
      "display_name": "Construction Labourer / General Operative",
      "sector": "construction",
      "starting_age": 19,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3200,
      "midcareer_monthly_gross_eur": 3800,
      "endcareer_monthly_gross_eur": 4000,
      "curve_type": "logarithmic",
      "curve_parameters": {
        "type": "logarithmic",
        "formula": "monthly_eur = a + b * ln(years + 1)",
        "a": 3200,
        "b": 350,
        "category_B_hourly_eur": 19.96,
        "category_A_hourly_eur": 20.86,
        "craftsperson_hourly_eur": 22.84
      },
      "sources": ["SEO Construction Sector 2024 effective 1 Aug 2025"],
      "confidence": "high",
      "notes": "Statutory minimum hourly rate €19.96 (Category B operative). Earlier de facto retirement common."
    },
    {
      "name": "site_manager",
      "display_name": "Construction Site Manager",
      "sector": "construction",
      "starting_age": 26,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 4600,
      "midcareer_monthly_gross_eur": 7100,
      "endcareer_monthly_gross_eur": 9200,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 4600, "b": 1700},
      "sources": ["CIF Construction Salary Survey 2024", "Hays Construction Ireland 2025"],
      "confidence": "medium"
    },
    {
      "name": "warehouse_worker",
      "display_name": "Warehouse Operative",
      "sector": "logistics",
      "starting_age": 19,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2350,
      "midcareer_monthly_gross_eur": 2700,
      "endcareer_monthly_gross_eur": 2900,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2350, "b": 250, "national_min_wage_2025_hourly_eur": 13.50},
      "sources": ["WRC NMW 2025", "Indeed Warehouse Operative Ireland"],
      "confidence": "high"
    },
    {
      "name": "supermarket_cashier",
      "display_name": "Retail Cashier / Sales Assistant",
      "sector": "retail",
      "starting_age": 18,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 2280,
      "midcareer_monthly_gross_eur": 2500,
      "endcareer_monthly_gross_eur": 2700,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2280, "b": 200, "Mandate_living_wage_target_eur": 14.75},
      "sources": ["Mandate Trade Union 2025", "WRC NMW 2025"],
      "confidence": "high"
    },
    {
      "name": "hairdresser",
      "display_name": "Hairdresser / Barber",
      "sector": "personal_services",
      "starting_age": 20,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2400,
      "midcareer_monthly_gross_eur": 2900,
      "endcareer_monthly_gross_eur": 3300,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2400, "b": 500},
      "sources": ["Hairdressers Federation Ireland", "PayScale Hairdresser Ireland"],
      "confidence": "low"
    },
    {
      "name": "chef",
      "display_name": "Chef (Commis to Head Chef)",
      "sector": "hospitality",
      "starting_age": 20,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2400,
      "midcareer_monthly_gross_eur": 3500,
      "endcareer_monthly_gross_eur": 4500,
      "curve_type": "piecewise",
      "curve_parameters": {
        "type": "piecewise",
        "segments": [
          {"phase": "Commis", "monthly_eur": 2400},
          {"phase": "Chef de Partie", "monthly_eur": 3036},
          {"phase": "Sous Chef", "monthly_eur": 2998},
          {"phase": "Head Chef", "monthly_eur": 4500},
          {"phase": "Executive Chef (4-5*)", "monthly_eur": 6500}
        ]
      },
      "sources": ["GrabJobs Ireland 2025", "Failte Ireland salary benchmarks"],
      "confidence": "medium"
    },
    {
      "name": "bartender",
      "display_name": "Bartender",
      "sector": "hospitality",
      "starting_age": 19,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2400,
      "midcareer_monthly_gross_eur": 2700,
      "endcareer_monthly_gross_eur": 2900,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2400, "b": 300, "average_hourly_eur": 14.95},
      "sources": ["Indeed Ireland 2025", "MyWage Bartenders €2,540-€3,944 monthly"],
      "confidence": "high"
    },
    {
      "name": "waiter",
      "display_name": "Waiter / Waitress",
      "sector": "hospitality",
      "starting_age": 19,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2350,
      "midcareer_monthly_gross_eur": 2620,
      "endcareer_monthly_gross_eur": 2760,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2350, "b": 250, "average_hourly_eur": 14.23},
      "sources": ["Indeed Waiter Ireland 2025", "ERI Salary Expert"],
      "confidence": "high"
    },
    {
      "name": "farmer",
      "display_name": "Farmer (family farm)",
      "sector": "agriculture",
      "starting_age": 25,
      "retirement_age": 70,
      "starting_monthly_gross_eur": 1800,
      "midcareer_monthly_gross_eur": 3000,
      "endcareer_monthly_gross_eur": 3000,
      "curve_type": "linear",
      "curve_parameters": {
        "type": "linear",
        "annual_increment_eur": 0,
        "average_family_farm_income_2024_eur": 35937,
        "by_system_2024": {"dairy": 108189, "tillage": 38700, "sheep": 27796, "cattle_rearing_suckler": 13500, "cattle_other_beef": 18000}
      },
      "sources": ["Teagasc National Farm Survey 2024 (Oct 2025)"],
      "confidence": "high",
      "notes": "Family farm income highly volatile. Avg age of Irish farmer = 59. Direct payments (BISS, ACRES) constitute 84-130% of income for tillage/sheep/suckler."
    },
    {
      "name": "fisherman",
      "display_name": "Fisherman (commercial)",
      "sector": "agriculture",
      "starting_age": 18,
      "retirement_age": 60,
      "starting_monthly_gross_eur": 2200,
      "midcareer_monthly_gross_eur": 3500,
      "endcareer_monthly_gross_eur": 4500,
      "curve_type": "gamma",
      "curve_parameters": {"type": "gamma", "peak_age": 45, "peak_monthly_eur": 4500, "decline_rate_per_year_after_peak": 0.04},
      "sources": ["BIM Ireland Fishing Vessel Surveys 2024", "Marine Institute"],
      "confidence": "low",
      "notes": "Crew share-based; sector in long-term decline post-Brexit."
    },
    {
      "name": "bus_driver",
      "display_name": "Bus Driver (Dublin Bus / Bus Éireann)",
      "sector": "transport",
      "starting_age": 25,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 3490,
      "midcareer_monthly_gross_eur": 3850,
      "endcareer_monthly_gross_eur": 4040,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 41889, "note": "Bus Éireann start €802.99/wk"},
          {"point": 6, "annual_eur": 48498, "note": "Bus Éireann max"},
          {"point": "Dublin Bus 6yr max", "annual_eur": 52277, "note": "€1,001.48/wk inc shift+Sunday"}
        ],
        "increment_frequency_years": 1
      },
      "sources": ["Dublin Bus Information Sheet 2025", "Bus Éireann Careers 2025"],
      "confidence": "high"
    },
    {
      "name": "truck_driver",
      "display_name": "Truck Driver (HGV CE)",
      "sector": "transport",
      "starting_age": 23,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3500,
      "midcareer_monthly_gross_eur": 3800,
      "endcareer_monthly_gross_eur": 4250,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 3500, "b": 350, "ce_artic_hourly_eur_range": [21, 26], "adr_premium_hourly_eur": 2.5},
      "sources": ["DriverJobs.ie 2026 rates", "Glassdoor HGV Driver Ireland"],
      "confidence": "high"
    },
    {
      "name": "taxi_driver",
      "display_name": "Taxi Driver",
      "sector": "transport",
      "starting_age": 30,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 2500,
      "midcareer_monthly_gross_eur": 3200,
      "endcareer_monthly_gross_eur": 3500,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2500, "b": 400},
      "sources": ["NTA SPSV taxi sector report 2024"],
      "confidence": "low",
      "notes": "Self-employed gross; significant fuel/insurance/lease costs reduce net."
    },
    {
      "name": "pilot",
      "display_name": "Airline Pilot (Aer Lingus / Ryanair)",
      "sector": "transport",
      "starting_age": 23,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 6030,
      "midcareer_monthly_gross_eur": 13000,
      "endcareer_monthly_gross_eur": 17000,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": "FO Year 1", "annual_eur": 72355},
          {"point": "FO Max", "annual_eur": 172466},
          {"point": "Captain Year 1", "annual_eur": 125054},
          {"point": "Captain Max", "annual_eur": 239691}
        ],
        "increment_frequency_years": 1
      },
      "sources": ["Aer Lingus Direct Entry Pilots 2025", "Aviation A2Z Aer Lingus 2025"],
      "confidence": "high",
      "notes": "EASA Class 1 medical mandates retirement at 65."
    },
    {
      "name": "flight_attendant",
      "display_name": "Cabin Crew / Flight Attendant",
      "sector": "transport",
      "starting_age": 22,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2400,
      "midcareer_monthly_gross_eur": 3300,
      "endcareer_monthly_gross_eur": 4000,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2400, "b": 700},
      "sources": ["Indeed Flight Attendant Aer Lingus / Ryanair", "Glassdoor Cabin Crew Ireland"],
      "confidence": "medium"
    },
    {
      "name": "train_driver",
      "display_name": "Train Driver (Iarnród Éireann)",
      "sector": "transport",
      "starting_age": 25,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 3750,
      "midcareer_monthly_gross_eur": 4540,
      "endcareer_monthly_gross_eur": 5420,
      "curve_type": "step",
      "curve_parameters": {
        "type": "step",
        "scale_points": [
          {"point": 1, "annual_eur": 45000},
          {"point": 5, "annual_eur": 51200},
          {"point": 10, "annual_eur": 57000},
          {"point": "Max", "annual_eur": 65000}
        ],
        "increment_frequency_years": 1
      },
      "sources": ["Iarnród Éireann recruitment 2024 (Irish Examiner)", "Jobted Train Driver Ireland"],
      "confidence": "high"
    },
    {
      "name": "cleaner",
      "display_name": "Cleaner",
      "sector": "support_services",
      "starting_age": 25,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 2280,
      "midcareer_monthly_gross_eur": 2400,
      "endcareer_monthly_gross_eur": 2500,
      "curve_type": "linear",
      "curve_parameters": {"type": "linear", "annual_increment_eur": 200, "national_min_wage_2025_hourly_eur": 13.50, "contract_cleaning_JLC_hourly_eur": 14.50},
      "sources": ["Contract Cleaning JLC ERO 2024", "WRC NMW 2025"],
      "confidence": "high"
    },
    {
      "name": "security_guard",
      "display_name": "Security Guard",
      "sector": "support_services",
      "starting_age": 22,
      "retirement_age": 66,
      "starting_monthly_gross_eur": 2530,
      "midcareer_monthly_gross_eur": 2750,
      "endcareer_monthly_gross_eur": 2900,
      "curve_type": "linear",
      "curve_parameters": {"type": "linear", "annual_increment_eur": 250, "security_industry_ERO_hourly_eur": 14.50},
      "sources": ["Security Industry ERO 2024", "PSA licensing"],
      "confidence": "high"
    },
    {
      "name": "factory_worker",
      "display_name": "Factory / Production Operative",
      "sector": "manufacturing",
      "starting_age": 20,
      "retirement_age": 65,
      "starting_monthly_gross_eur": 2700,
      "midcareer_monthly_gross_eur": 3300,
      "endcareer_monthly_gross_eur": 3700,
      "curve_type": "logarithmic",
      "curve_parameters": {"type": "logarithmic", "formula": "monthly_eur = a + b * ln(years + 1)", "a": 2700, "b": 450, "shift_premium_pct": 20},
      "sources": ["Indeed Production Operative Ireland", "IDA labour cost survey"],
      "confidence": "medium"
    }
  ]
}
```

## Recommendations
- For modelling Irish lifetime income trajectories, treat all public-sector roles as STEP functions using the published `scale_points`. Annual increments of ~2-3% (within scale) plus periodic public-service pay agreement uplifts (1-2.5% per round) are well-matched by these tables.
- For private-sector roles where step data is unavailable, the LOGARITHMIC parameterisation `monthly_eur(t) = a + b·ln(t+1)` reproduces the typical "fast early growth then plateau" pattern seen in Morgan McKinley/Brightwater data.
- For commission-driven roles (sales, real estate, investment banking, barristers), use EXPONENTIAL curves with a low starting `a` and decay/cap mechanism after 15-20 years.
- Apply a **physical-wear retirement haircut** to manual trades (carpenter, plumber, construction labourer, fisherman): assume 5-10% probability of effective retirement each year after age 55, even where the statutory pension age is 66.
- **Trigger to revise**: any new Public Service Agreement (PSA 2024-2026 expires 30 June 2026); changes to Single Public Service Pension Scheme; reactivation of the Commission on Pensions recommendation to phase the State Pension age to 68 by 2039.

## Caveats
- Earnings data is **gross monthly basic** and excludes: overtime, on-call, shift premia, location/qualification allowances, BIK, RSU/equity, performance bonus, and tips. For roles where these matter materially (NCHDs, consultants, gardaí, firefighters, IB, sales), indicative magnitudes are noted in `notes` fields.
- Where step scales are abbreviated (every 5th point rather than every point), reconstructing intermediate annual figures requires interpolation. Full point-by-point scales are publicly available at the cited URLs.
- Several private-sector estimates (real estate, hairdresser, fisherman, taxi driver) are flagged "low confidence" because no representative survey exists; ranges in third-party aggregator sites (Indeed, Glassdoor) are wide.
- Self-employed income (GP principals, partner-track solicitors, barristers, farmers, sole-trader trades) is gross of business expenses — net take-home can be 50-70% of gross.
- The POCC23 consultant scale is officially a **6-point scale** (not 9 as the original brief assumed); I have used the 6-point HSE Aug 2025 published rates (€233,527 → €280,513 annual basic).
- The dataset was not put through the `enrich_draft` pipeline due to length-limit constraints; figures cited are taken directly from the original gov.ie / HSE / INMO / INTO / ASTI / Garda / Connect Trade Union / WRC / Teagasc primary sources verified during research, plus Morgan McKinley 2026 and Glassdoor for private-sector benchmarks.