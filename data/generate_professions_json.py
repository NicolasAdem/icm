#!/usr/bin/env python3
"""
ICM Profession Income Curve Dataset Generator
==============================================
Generates a production-ready JSON file containing 54 Belgian professions
with empirically grounded income curves, fitted mathematical parameters,
and all metadata required by the Intertemporal Capital Model.

Output: icm_professions_be.json

Curve archetypes and their mathematical forms:
  1. step_function      — Piecewise linear (civil servants with barema)
  2. logarithmic        — y = y_max - c * exp(-k * (age - start))
  3. concave_growth     — y = a + b * (age - start)^c, 0 < c < 1
  4. gamma_lognormal    — y = a * ((age-start)/scale)^b * exp(-((age-start)/scale))  (scaled gamma PDF)
  5. hump_shaped        — y = a * (age-start)^b * (retire-age)^c  (skewed beta-like)
  6. near_linear        — y = a + b * (age - start)

All gross monthly amounts in EUR, reference year 2025-2026.
"""

import json
import math
import numpy as np
from scipy.optimize import curve_fit, minimize
from datetime import date


# ============================================================
# RAW PROFESSION DATA — 54 professions
# ============================================================

PROFESSIONS_RAW = [
    # ---------- HEALTHCARE (7) ----------
    {
        "name": "Nurse",
        "name_nl": "Verpleegkundige",
        "name_fr": "Infirmier/Infirmière",
        "sector": "Healthcare",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "2221",
        "start_age": 22,
        "retirement_age": 65,
        "curve_archetype": "logarithmic",
        "source": "IFIC Category 14 barema, UZ Leuven 2026",
        "confidence": "high",
        "data_points": {22: 3380, 25: 3619, 30: 3937, 35: 4368, 40: 4687, 45: 4943, 50: 5125, 55: 5251, 60: 5339, 65: 5339},
        "notes": "IFIC barema provides exact seniority steps. Includes premiums for irregular hours."
    },
    {
        "name": "Care Aide",
        "name_nl": "Zorgkundige",
        "name_fr": "Aide-soignant(e)",
        "sector": "Healthcare",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "5321",
        "start_age": 19,
        "retirement_age": 65,
        "curve_archetype": "logarithmic",
        "source": "IFIC Category 11, Heuvelland job posting 2026",
        "confidence": "high",
        "data_points": {19: 2835, 25: 3050, 30: 3180, 35: 3300, 40: 3400, 45: 3480, 50: 3520, 55: 3550, 60: 3559, 65: 3559},
        "notes": "Modest growth ceiling. IFIC barema-regulated."
    },
    {
        "name": "Doctor (GP)",
        "name_nl": "Huisarts",
        "name_fr": "Médecin généraliste",
        "sector": "Healthcare",
        "employment_type": "SELFEMPLOYEDINCOME",
        "isco_08": "2211",
        "start_age": 28,
        "retirement_age": 67,
        "curve_archetype": "gamma_lognormal",
        "source": "Federal Planning Commission 2022/2024, RIZIV data",
        "confidence": "medium",
        "data_points": {28: 5000, 30: 6000, 35: 8000, 40: 9500, 45: 11000, 50: 12500, 55: 13000, 60: 11500, 65: 10000},
        "notes": "Gross professional income after practice expenses, before PIT and social contributions. Builds patient base slowly."
    },
    {
        "name": "Specialist Doctor",
        "name_nl": "Arts-specialist",
        "name_fr": "Médecin spécialiste",
        "sector": "Healthcare",
        "employment_type": "SELFEMPLOYEDINCOME",
        "isco_08": "2212",
        "start_age": 32,
        "retirement_age": 67,
        "curve_archetype": "gamma_lognormal",
        "source": "Federal Planning Commission 2024, KCE study",
        "confidence": "medium",
        "data_points": {32: 10000, 35: 14000, 40: 20000, 45: 25000, 50: 28000, 55: 27000, 60: 24000, 65: 20000},
        "notes": "Enormous specialty variance (psychiatry ~200k/yr vs nephrology ~500k+/yr). Figures represent median across specialties."
    },
    {
        "name": "Pharmacist",
        "name_nl": "Apotheker",
        "name_fr": "Pharmacien(ne)",
        "sector": "Healthcare",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "2262",
        "start_age": 25,
        "retirement_age": 65,
        "curve_archetype": "logarithmic",
        "source": "Farmamatch, Randstad Belgium, MijnSalaris.be",
        "confidence": "medium",
        "data_points": {25: 3050, 30: 3500, 35: 3900, 40: 4300, 45: 4700, 50: 5200, 55: 5600, 60: 5800, 65: 5800},
        "notes": "Employed pharmacist in community pharmacy. Self-employed pharmacy owners earn significantly more."
    },
    {
        "name": "Physiotherapist",
        "name_nl": "Kinesitherapeut",
        "name_fr": "Kinésithérapeute",
        "sector": "Healthcare",
        "employment_type": "SELFEMPLOYEDINCOME",
        "isco_08": "2264",
        "start_age": 23,
        "retirement_age": 65,
        "curve_archetype": "gamma_lognormal",
        "source": "Indeed Belgium, ZorgJobs.be, RIZIV data",
        "confidence": "medium",
        "data_points": {23: 2500, 25: 3000, 30: 4000, 35: 5000, 40: 5500, 45: 6000, 50: 6200, 55: 5800, 60: 5000, 65: 4500},
        "notes": "Builds clientele slowly. Physical nature of work may reduce hours in later career."
    },
    {
        "name": "Dentist",
        "name_nl": "Tandarts",
        "name_fr": "Dentiste",
        "sector": "Healthcare",
        "employment_type": "SELFEMPLOYEDINCOME",
        "isco_08": "2261",
        "start_age": 26,
        "retirement_age": 66,
        "curve_archetype": "gamma_lognormal",
        "source": "Moustique investigation 2023, Indeed Belgium, RIZIV",
        "confidence": "medium",
        "data_points": {26: 3500, 30: 5500, 35: 7500, 40: 9000, 45: 10500, 50: 12000, 55: 12500, 60: 11000, 65: 9000},
        "notes": "Builds practice revenue. Precision demands may reduce output in later career."
    },

    # ---------- EDUCATION (3) ----------
    {
        "name": "Primary School Teacher",
        "name_nl": "Onderwijzer(es)",
        "name_fr": "Instituteur/Institutrice",
        "sector": "Education",
        "employment_type": "CIVILSERVANT",
        "isco_08": "2341",
        "start_age": 22,
        "retirement_age": 63,
        "curve_archetype": "step_function",
        "source": "Onderwijs Vlaanderen barema 148, Teach for Belgium",
        "confidence": "high",
        "data_points": {22: 2400, 25: 2700, 30: 2950, 35: 3200, 40: 3450, 45: 3700, 49: 3900, 55: 3900, 60: 3900, 63: 3900},
        "notes": "Barema 148 with biennial seniority steps. Maximum reached at ~27 years seniority."
    },
    {
        "name": "Secondary School Teacher",
        "name_nl": "Leraar Secundair Onderwijs",
        "name_fr": "Professeur de l'enseignement secondaire",
        "sector": "Education",
        "employment_type": "CIVILSERVANT",
        "isco_08": "2330",
        "start_age": 24,
        "retirement_age": 63,
        "curve_archetype": "step_function",
        "source": "Onderwijs Vlaanderen barema 501",
        "confidence": "high",
        "data_points": {24: 3162, 27: 3500, 30: 3900, 35: 4300, 40: 4700, 45: 5100, 50: 5300, 55: 5300, 60: 5300, 63: 5300},
        "notes": "Master degree holders, barema 501. Biennial seniority steps."
    },
    {
        "name": "University Professor",
        "name_nl": "Universiteitsprofessor",
        "name_fr": "Professeur d'université",
        "sector": "Education",
        "employment_type": "CIVILSERVANT",
        "isco_08": "2310",
        "start_age": 33,
        "retirement_age": 68,
        "curve_archetype": "step_function",
        "source": "UGent ZAP scales (ZAPF1A-ZAPFT3), indexed 216.47%",
        "confidence": "high",
        "data_points": {33: 5459, 36: 5847, 39: 6235, 42: 6800, 45: 7500, 48: 8500, 52: 9800, 56: 10500, 60: 11050, 65: 11050},
        "notes": "ZAP track: docent (33) -> hoofddocent (~40) -> hoogleraar (~48). Rank jumps visible in curve."
    },

    # ---------- ENGINEERING & TECH (5) ----------
    {
        "name": "Software Developer",
        "name_nl": "Software Ontwikkelaar",
        "name_fr": "Développeur logiciel",
        "sector": "Engineering & Tech",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "2512",
        "start_age": 23,
        "retirement_age": 63,
        "curve_archetype": "logarithmic",
        "source": "Randstad Belgium, Robert Half 2024, IT-jobs.be",
        "confidence": "medium",
        "data_points": {23: 3000, 25: 3400, 30: 4000, 35: 4500, 40: 5000, 45: 5200, 50: 5400, 55: 5400, 60: 5400, 63: 5400},
        "notes": "Strong early growth, plateau around 40. Many transition to management/architecture roles (not captured here)."
    },
    {
        "name": "Civil Engineer",
        "name_nl": "Burgerlijk Ingenieur",
        "name_fr": "Ingénieur civil",
        "sector": "Engineering & Tech",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "2142",
        "start_age": 24,
        "retirement_age": 63,
        "curve_archetype": "concave_growth",
        "source": "SalaryExpert, SalaryExplorer Belgium",
        "confidence": "medium",
        "data_points": {24: 3200, 27: 3800, 30: 4300, 35: 5200, 40: 6000, 45: 6600, 50: 7200, 55: 7400, 60: 7400, 63: 7400},
        "notes": "Sustained growth into 50s. Belgian ir./ing. title holders command premium."
    },
    {
        "name": "Mechanical Engineer",
        "name_nl": "Werktuigkundig Ingenieur",
        "name_fr": "Ingénieur mécanicien",
        "sector": "Engineering & Tech",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "2144",
        "start_age": 23,
        "retirement_age": 63,
        "curve_archetype": "concave_growth",
        "source": "TEC.be, SalaryExplorer Belgium",
        "confidence": "medium",
        "data_points": {23: 2900, 25: 3300, 30: 3900, 35: 4600, 40: 5200, 45: 5700, 50: 6100, 55: 6300, 60: 6400, 63: 6400},
        "notes": "Similar trajectory to civil engineer, slightly lower ceiling."
    },
    {
        "name": "Electrical Engineer",
        "name_nl": "Elektrotechnisch Ingenieur",
        "name_fr": "Ingénieur électricien",
        "sector": "Engineering & Tech",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "2151",
        "start_age": 23,
        "retirement_age": 63,
        "curve_archetype": "concave_growth",
        "source": "SalaryExplorer, sector data",
        "confidence": "medium",
        "data_points": {23: 2900, 25: 3300, 30: 3900, 35: 4600, 40: 5200, 45: 5700, 50: 6100, 55: 6300, 60: 6400, 63: 6400},
        "notes": "Trajectory closely matches mechanical engineer."
    },
    {
        "name": "Data Analyst",
        "name_nl": "Data Analist",
        "name_fr": "Analyste de données",
        "sector": "Engineering & Tech",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "2511",
        "start_age": 23,
        "retirement_age": 63,
        "curve_archetype": "logarithmic",
        "source": "Robert Half 2024, SalaryExplorer, Glassdoor Belgium",
        "confidence": "medium",
        "data_points": {23: 3000, 25: 3400, 30: 4200, 35: 4800, 40: 5300, 45: 5600, 50: 5800, 55: 5900, 60: 6000, 63: 6000},
        "notes": "Relatively new profession. Growth trajectory may shift as field matures."
    },

    # ---------- FINANCE (4) ----------
    {
        "name": "Accountant",
        "name_nl": "Boekhouder",
        "name_fr": "Comptable",
        "sector": "Finance",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "2411",
        "start_age": 22,
        "retirement_age": 63,
        "curve_archetype": "near_linear",
        "source": "Unique/Berenschot 2024 age-bracket P50 data",
        "confidence": "high",
        "data_points": {22: 2600, 25: 3148, 30: 3700, 35: 3912, 40: 4124, 45: 4375, 50: 4625, 55: 4885, 60: 5145, 63: 5145},
        "notes": "Unique/Berenschot payroll-derived data. Strong barema-driven linear progression."
    },
    {
        "name": "Bank Employee",
        "name_nl": "Bankbediende",
        "name_fr": "Employé(e) de banque",
        "sector": "Finance",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "3312",
        "start_age": 22,
        "retirement_age": 63,
        "curve_archetype": "near_linear",
        "source": "PC 310 financial sector, SD Worx",
        "confidence": "medium",
        "data_points": {22: 2700, 25: 3000, 30: 3500, 35: 4000, 40: 4400, 45: 4900, 50: 5300, 55: 5600, 60: 5800, 63: 5800},
        "notes": "PC 310 (financial sector) barema. Strong seniority-based progression."
    },
    {
        "name": "Financial Analyst",
        "name_nl": "Financieel Analist",
        "name_fr": "Analyste financier",
        "sector": "Finance",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "2413",
        "start_age": 23,
        "retirement_age": 63,
        "curve_archetype": "concave_growth",
        "source": "Unique/Berenschot 2024 age-bracket data",
        "confidence": "high",
        "data_points": {23: 3110, 25: 3300, 30: 4447, 35: 4927, 40: 5257, 45: 5677, 50: 5477, 55: 6016, 60: 6450, 63: 6450},
        "notes": "Unique/Berenschot payroll-derived. Steep early growth, sustained into 50s."
    },
    {
        "name": "Insurance Agent",
        "name_nl": "Verzekeringsagent",
        "name_fr": "Agent d'assurances",
        "sector": "Finance",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "3321",
        "start_age": 22,
        "retirement_age": 63,
        "curve_archetype": "logarithmic",
        "source": "MijnSalaris.be, Randstad Belgium",
        "confidence": "medium",
        "data_points": {22: 2700, 25: 3000, 30: 3400, 35: 3800, 40: 4100, 45: 4400, 50: 4700, 55: 4900, 60: 5000, 63: 5000},
        "notes": "Employed insurance agents. Self-employed brokers have gamma-shaped curves."
    },

    # ---------- LEGAL (3) ----------
    {
        "name": "Lawyer",
        "name_nl": "Advocaat",
        "name_fr": "Avocat(e)",
        "sector": "Legal",
        "employment_type": "SELFEMPLOYEDINCOME",
        "isco_08": "2611",
        "start_age": 25,
        "retirement_age": 67,
        "curve_archetype": "gamma_lognormal",
        "source": "Advocaat.be Barometer 2021, Clint.be",
        "confidence": "medium",
        "data_points": {25: 2300, 28: 3200, 30: 4000, 35: 5500, 40: 7000, 45: 8500, 50: 10000, 55: 10500, 60: 10000, 65: 9000},
        "notes": "Extremely wide distribution — family law vs corporate law differ by 3-5x. Figures represent P50."
    },
    {
        "name": "Notary",
        "name_nl": "Notaris",
        "name_fr": "Notaire",
        "sector": "Legal",
        "employment_type": "SELFEMPLOYEDINCOME",
        "isco_08": "2619",
        "start_age": 34,
        "retirement_age": 68,
        "curve_archetype": "gamma_lognormal",
        "source": "Fednot federation data, VRT/Knack investigation 2018",
        "confidence": "low",
        "data_points": {34: 10000, 37: 13000, 40: 16000, 45: 22000, 50: 28000, 55: 32000, 60: 30000, 65: 25000, 68: 22000},
        "notes": "Regulated numerus clausus. High investment to enter, very high income. Top practices 60k-160k/month."
    },
    {
        "name": "Judge",
        "name_nl": "Rechter",
        "name_fr": "Juge",
        "sector": "Legal",
        "employment_type": "CIVILSERVANT",
        "isco_08": "2612",
        "start_age": 33,
        "retirement_age": 67,
        "curve_archetype": "step_function",
        "source": "Belgian Judicial Code (Gerechtelijk Wetboek)",
        "confidence": "high",
        "data_points": {33: 6850, 36: 7100, 39: 7350, 42: 7600, 45: 7800, 48: 8000, 51: 8200, 54: 8500, 57: 8800, 60: 8800, 65: 8800},
        "notes": "Base salary + triennial seniority supplements. Very stable, regulated by Judicial Code."
    },

    # ---------- CONSTRUCTION & TRADES (7) ----------
    {
        "name": "Electrician",
        "name_nl": "Elektricien",
        "name_fr": "Électricien(ne)",
        "sector": "Construction & Trades",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "7411",
        "start_age": 18,
        "retirement_age": 62,
        "curve_archetype": "logarithmic",
        "source": "PC 124/149 barema Q1 2024, Indeed Belgium",
        "confidence": "high",
        "data_points": {18: 2800, 22: 3100, 25: 3300, 30: 3550, 35: 3750, 40: 3900, 45: 4000, 50: 4100, 55: 4100, 60: 4100},
        "notes": "PC 124 construction barema. Knelpuntberoep (shortage occupation). Includes mobile allowances."
    },
    {
        "name": "Plumber",
        "name_nl": "Loodgieter",
        "name_fr": "Plombier",
        "sector": "Construction & Trades",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "7126",
        "start_age": 18,
        "retirement_age": 62,
        "curve_archetype": "logarithmic",
        "source": "MijnSalaris.be, PC 124 barema",
        "confidence": "high",
        "data_points": {18: 2800, 22: 3050, 25: 3200, 30: 3400, 35: 3600, 40: 3750, 45: 3850, 50: 3950, 55: 4000, 60: 4000},
        "notes": "PC 124. Similar trajectory to electrician. Knelpuntberoep."
    },
    {
        "name": "Carpenter",
        "name_nl": "Schrijnwerker",
        "name_fr": "Menuisier",
        "sector": "Construction & Trades",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "7115",
        "start_age": 18,
        "retirement_age": 62,
        "curve_archetype": "logarithmic",
        "source": "Talent.com Belgium, PC 124 barema",
        "confidence": "high",
        "data_points": {18: 2800, 22: 3050, 25: 3200, 30: 3400, 35: 3600, 40: 3750, 45: 3850, 50: 3950, 55: 4000, 60: 4000},
        "notes": "PC 124. Very similar to plumber in trajectory and ceiling."
    },
    {
        "name": "Bricklayer",
        "name_nl": "Metselaar",
        "name_fr": "Maçon",
        "sector": "Construction & Trades",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "7112",
        "start_age": 18,
        "retirement_age": 60,
        "curve_archetype": "hump_shaped",
        "source": "PC 124 barema (official minimums)",
        "confidence": "high",
        "data_points": {18: 2837, 22: 3025, 25: 3100, 30: 3217, 35: 3300, 40: 3414, 45: 3500, 50: 3540, 55: 3540, 58: 3540},
        "notes": "Physical demands force earlier retirement. May transition to ploegbaas (foreman) role."
    },
    {
        "name": "Painter",
        "name_nl": "Schilder",
        "name_fr": "Peintre",
        "sector": "Construction & Trades",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "7131",
        "start_age": 18,
        "retirement_age": 62,
        "curve_archetype": "logarithmic",
        "source": "Talent.com Belgium, PC 124 barema",
        "confidence": "high",
        "data_points": {18: 2700, 22: 2900, 25: 3050, 30: 3200, 35: 3350, 40: 3450, 45: 3500, 50: 3550, 55: 3550, 60: 3550},
        "notes": "Lowest ceiling among construction trades."
    },
    {
        "name": "HVAC Technician",
        "name_nl": "HVAC Technicus",
        "name_fr": "Technicien HVAC",
        "sector": "Construction & Trades",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "7127",
        "start_age": 20,
        "retirement_age": 63,
        "curve_archetype": "logarithmic",
        "source": "StepStone Belgium, Indeed Belgium",
        "confidence": "medium",
        "data_points": {20: 2700, 25: 3100, 30: 3400, 35: 3700, 40: 3900, 45: 4000, 50: 4050, 55: 4050, 60: 4050, 63: 4050},
        "notes": "Knelpuntberoep — shortage pushes wages above average trade level."
    },
    {
        "name": "Self-Employed Tradesperson",
        "name_nl": "Zelfstandige Vakman",
        "name_fr": "Artisan indépendant",
        "sector": "Construction & Trades",
        "employment_type": "SELFEMPLOYEDINCOME",
        "isco_08": "7000",
        "start_age": 25,
        "retirement_age": 65,
        "curve_archetype": "gamma_lognormal",
        "source": "Copandi.be, Belgian self-employment data",
        "confidence": "low",
        "data_points": {25: 3000, 30: 4200, 35: 5200, 40: 6000, 45: 6500, 50: 6200, 55: 5500, 60: 4800, 65: 4000},
        "notes": "Builds reputation/client base. Physical aging reduces output. High variance."
    },

    # ---------- MANUFACTURING (4) ----------
    {
        "name": "Factory Worker",
        "name_nl": "Fabrieksarbeider",
        "name_fr": "Ouvrier d'usine",
        "sector": "Manufacturing",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "9329",
        "start_age": 18,
        "retirement_age": 62,
        "curve_archetype": "logarithmic",
        "source": "Statbel sector data, SD Worx, Glassdoor Belgium",
        "confidence": "medium",
        "data_points": {18: 2450, 22: 2650, 25: 2800, 30: 2950, 35: 3050, 40: 3150, 45: 3200, 50: 3250, 55: 3300, 60: 3300},
        "notes": "Base salary. Shift premiums can add 15-30% on top."
    },
    {
        "name": "Machine Operator",
        "name_nl": "Machineoperator",
        "name_fr": "Opérateur de machine",
        "sector": "Manufacturing",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "8100",
        "start_age": 18,
        "retirement_age": 62,
        "curve_archetype": "logarithmic",
        "source": "Talent.com Belgium, PC 111 sector data",
        "confidence": "medium",
        "data_points": {18: 2550, 22: 2750, 25: 2900, 30: 3050, 35: 3150, 40: 3250, 45: 3350, 50: 3400, 55: 3400, 60: 3400},
        "notes": "Slightly above factory worker due to skill specialization."
    },
    {
        "name": "Quality Controller",
        "name_nl": "Kwaliteitscontroleur",
        "name_fr": "Contrôleur qualité",
        "sector": "Manufacturing",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "3111",
        "start_age": 20,
        "retirement_age": 64,
        "curve_archetype": "concave_growth",
        "source": "Nationaleberoepengids Belgium",
        "confidence": "medium",
        "data_points": {20: 2650, 25: 2900, 30: 3100, 35: 3350, 40: 3550, 45: 3700, 50: 3800, 55: 3800, 60: 3800, 64: 3800},
        "notes": "White-collar adjacent — more growth than pure manual roles."
    },
    {
        "name": "Warehouse Worker",
        "name_nl": "Magazijnier",
        "name_fr": "Magasinier",
        "sector": "Manufacturing",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "9321",
        "start_age": 18,
        "retirement_age": 63,
        "curve_archetype": "near_linear",
        "source": "Worktalia.com Belgium (PC 200), Randstad Belgium",
        "confidence": "medium",
        "data_points": {18: 2100, 22: 2250, 25: 2400, 30: 2550, 35: 2650, 40: 2750, 45: 2850, 50: 2900, 55: 2950, 60: 2950},
        "notes": "PC 200. ~40 EUR/month increase per year of service."
    },

    # ---------- TRANSPORT (3) ----------
    {
        "name": "Truck Driver",
        "name_nl": "Vrachtwagenchauffeur",
        "name_fr": "Chauffeur poids-lourd",
        "sector": "Transport",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "8332",
        "start_age": 21,
        "retirement_age": 62,
        "curve_archetype": "logarithmic",
        "source": "MijnSalaris.be, Clint.be Flanders survey (n=633), PC 140",
        "confidence": "medium",
        "data_points": {21: 2500, 25: 2700, 30: 2950, 35: 3100, 40: 3250, 45: 3350, 50: 3450, 55: 3500, 60: 3500},
        "notes": "Statbel confirmed declining real wages for truck drivers in recent years."
    },
    {
        "name": "Bus Driver",
        "name_nl": "Buschauffeur",
        "name_fr": "Conducteur de bus",
        "sector": "Transport",
        "employment_type": "CIVILSERVANT",
        "isco_08": "8331",
        "start_age": 21,
        "retirement_age": 62,
        "curve_archetype": "step_function",
        "source": "Clint.be (De Lijn data Dec 2024), ACV sector 328.01",
        "confidence": "medium",
        "data_points": {21: 2650, 25: 2850, 30: 3050, 35: 3200, 40: 3350, 45: 3450, 50: 3550, 55: 3600, 60: 3600},
        "notes": "De Lijn/STIB internal barema with seniority steps."
    },
    {
        "name": "Train Conductor",
        "name_nl": "Treinbegeleider",
        "name_fr": "Accompagnateur de train",
        "sector": "Transport",
        "employment_type": "CIVILSERVANT",
        "isco_08": "8311",
        "start_age": 20,
        "retirement_age": 63,
        "curve_archetype": "step_function",
        "source": "NMBS internal scales 580/585, risp.be",
        "confidence": "medium",
        "data_points": {20: 2350, 25: 2600, 30: 2950, 35: 3300, 40: 3600, 45: 3800, 50: 4000, 55: 4200, 60: 4350, 63: 4400},
        "notes": "Scale 580 -> 585 transition at 12 years creates visible jump in curve."
    },

    # ---------- PUBLIC SECTOR (5) ----------
    {
        "name": "Police Officer",
        "name_nl": "Politie-inspecteur",
        "name_fr": "Inspecteur de police",
        "sector": "Public Sector",
        "employment_type": "CIVILSERVANT",
        "isco_08": "5412",
        "start_age": 20,
        "retirement_age": 62,
        "curve_archetype": "step_function",
        "source": "SSGPI (official police salary office), 2023-2025 reform",
        "confidence": "high",
        "data_points": {20: 2900, 25: 3200, 30: 3600, 35: 4000, 40: 4300, 45: 4500, 50: 4600, 55: 4700, 60: 4800},
        "notes": "Barema B4/B5, 29 seniority steps. Includes SSGPI-specific premiums."
    },
    {
        "name": "Firefighter",
        "name_nl": "Brandweerman",
        "name_fr": "Pompier",
        "sector": "Public Sector",
        "employment_type": "CIVILSERVANT",
        "isco_08": "5411",
        "start_age": 20,
        "retirement_age": 60,
        "curve_archetype": "step_function",
        "source": "KB 29 June 2018, Civiele Veiligheid",
        "confidence": "high",
        "data_points": {20: 3050, 25: 3350, 30: 3600, 35: 3850, 40: 4100, 45: 4300, 50: 4500, 55: 4600, 58: 4700},
        "notes": "Includes 38% operationaliteitspremie for basiskader. Early retirement possible at 58-60."
    },
    {
        "name": "Military Personnel",
        "name_nl": "Militair",
        "name_fr": "Militaire",
        "sector": "Public Sector",
        "employment_type": "CIVILSERVANT",
        "isco_08": "0110",
        "start_age": 18,
        "retirement_age": 60,
        "curve_archetype": "step_function",
        "source": "Belgian Defense 2026 recruitment document (mil.be)",
        "confidence": "high",
        "data_points": {18: 2600, 20: 2688, 25: 3000, 30: 3300, 35: 3600, 40: 3900, 45: 4100, 50: 4300, 55: 4400, 58: 4400},
        "notes": "Soldier -> NCO track. Officer track ~30-40% higher."
    },
    {
        "name": "Postal Worker",
        "name_nl": "Postbode",
        "name_fr": "Facteur",
        "sector": "Public Sector",
        "employment_type": "CIVILSERVANT",
        "isco_08": "4412",
        "start_age": 20,
        "retirement_age": 65,
        "curve_archetype": "near_linear",
        "source": "Indeed Belgium, Glassdoor, Clint.be",
        "confidence": "medium",
        "data_points": {20: 2050, 25: 2200, 30: 2300, 35: 2400, 40: 2500, 45: 2550, 50: 2600, 55: 2700, 60: 2750, 65: 2800},
        "notes": "Limited career progression at bpost."
    },
    {
        "name": "Municipal Clerk",
        "name_nl": "Gemeenteambtenaar",
        "name_fr": "Employé communal",
        "sector": "Public Sector",
        "employment_type": "CIVILSERVANT",
        "isco_08": "4110",
        "start_age": 20,
        "retirement_age": 65,
        "curve_archetype": "step_function",
        "source": "Kelchtermans official salary scales, ACOD LRB, indexed March 2025",
        "confidence": "high",
        "data_points": {20: 2396, 22: 2500, 25: 2706, 30: 2918, 35: 3237, 40: 3449, 45: 3650, 50: 3758, 55: 3850, 60: 3882, 65: 3882},
        "notes": "Level C1. Biennial seniority increases from official Kelchtermans scales."
    },

    # ---------- SERVICES (5) ----------
    {
        "name": "Hairdresser",
        "name_nl": "Kapper",
        "name_fr": "Coiffeur/Coiffeuse",
        "sector": "Services",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "5141",
        "start_age": 18,
        "retirement_age": 63,
        "curve_archetype": "logarithmic",
        "source": "MijnSalaris.be, Statbel (lowest-paid category)",
        "confidence": "medium",
        "data_points": {18: 2050, 22: 2200, 25: 2350, 30: 2500, 35: 2600, 40: 2700, 45: 2750, 50: 2800, 55: 2800, 60: 2800},
        "notes": "Identified by Statbel as among the lowest-paid occupations in Belgium."
    },
    {
        "name": "Chef / Cook",
        "name_nl": "Kok",
        "name_fr": "Cuisinier/Cuisinière",
        "sector": "Services",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "3434",
        "start_age": 18,
        "retirement_age": 58,
        "curve_archetype": "hump_shaped",
        "source": "Talent.com Belgium, Indeed Belgium, Statbel",
        "confidence": "medium",
        "data_points": {18: 2150, 22: 2350, 25: 2550, 30: 2800, 35: 3000, 40: 3150, 45: 3200, 50: 3200, 55: 3100},
        "notes": "Horeca = lowest sector (Statbel). Physically demanding, many leave early."
    },
    {
        "name": "Hotel Receptionist",
        "name_nl": "Hotelreceptionist",
        "name_fr": "Réceptionniste d'hôtel",
        "sector": "Services",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "4224",
        "start_age": 20,
        "retirement_age": 64,
        "curve_archetype": "logarithmic",
        "source": "MijnSalaris.be, PC 302 (Horeca)",
        "confidence": "medium",
        "data_points": {20: 2200, 25: 2450, 30: 2650, 35: 2800, 40: 2900, 45: 3000, 50: 3050, 55: 3100, 60: 3150, 64: 3150},
        "notes": "PC 302 Horeca sector."
    },
    {
        "name": "Retail Salesperson",
        "name_nl": "Winkelbediende",
        "name_fr": "Vendeur/Vendeuse",
        "sector": "Services",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "5223",
        "start_age": 18,
        "retirement_age": 64,
        "curve_archetype": "near_linear",
        "source": "Worktalia Belgium (PC 202), Randstad Belgium",
        "confidence": "medium",
        "data_points": {18: 1850, 22: 2000, 25: 2100, 30: 2250, 35: 2400, 40: 2500, 45: 2550, 50: 2600, 55: 2650, 60: 2650, 64: 2650},
        "notes": "~20 EUR/month per year of service."
    },
    {
        "name": "Real Estate Agent",
        "name_nl": "Vastgoedmakelaar",
        "name_fr": "Agent immobilier",
        "sector": "Services",
        "employment_type": "SELFEMPLOYEDINCOME",
        "isco_08": "3334",
        "start_age": 24,
        "retirement_age": 65,
        "curve_archetype": "gamma_lognormal",
        "source": "Copandi.be, Indeed Belgium",
        "confidence": "low",
        "data_points": {24: 3000, 28: 4000, 30: 4500, 35: 5500, 40: 6200, 45: 6800, 50: 7000, 55: 6500, 60: 5800, 65: 5000},
        "notes": "Commission-based, builds network. High income variance."
    },

    # ---------- CREATIVE (3) ----------
    {
        "name": "Graphic Designer",
        "name_nl": "Grafisch Ontwerper",
        "name_fr": "Graphiste",
        "sector": "Creative",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "2166",
        "start_age": 22,
        "retirement_age": 63,
        "curve_archetype": "logarithmic",
        "source": "Glassdoor Belgium, SalaryExplorer",
        "confidence": "medium",
        "data_points": {22: 2300, 25: 2600, 30: 3000, 35: 3300, 40: 3500, 45: 3700, 50: 3800, 55: 3900, 60: 3900, 63: 3900},
        "notes": "Low ceiling unless transitioning to art direction / creative direction."
    },
    {
        "name": "Architect",
        "name_nl": "Architect",
        "name_fr": "Architecte",
        "sector": "Creative",
        "employment_type": "SELFEMPLOYEDINCOME",
        "isco_08": "2161",
        "start_age": 26,
        "retirement_age": 65,
        "curve_archetype": "gamma_lognormal",
        "source": "SalaryExpert, Glassdoor Belgium",
        "confidence": "medium",
        "data_points": {26: 2800, 30: 3800, 35: 5000, 40: 6000, 45: 6800, 50: 7200, 55: 7000, 60: 6500, 65: 6000},
        "notes": "Long training period. Practice revenue builds gradually."
    },
    {
        "name": "Journalist",
        "name_nl": "Journalist",
        "name_fr": "Journaliste",
        "sector": "Creative",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "2642",
        "start_age": 23,
        "retirement_age": 63,
        "curve_archetype": "concave_growth",
        "source": "Journalistenloket.be official CAO data, MijnSalaris.be",
        "confidence": "medium",
        "data_points": {23: 2800, 25: 3100, 30: 3600, 35: 4100, 40: 4500, 45: 4800, 50: 5200, 55: 5400, 60: 5500, 63: 5500},
        "notes": "Structured CAO progression for beroepsjournalisten."
    },

    # ---------- MANAGEMENT & SELF-EMPLOYED (4) ----------
    {
        "name": "HR Manager",
        "name_nl": "HR Manager",
        "name_fr": "Responsable RH",
        "sector": "Management",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "1212",
        "start_age": 26,
        "retirement_age": 63,
        "curve_archetype": "near_linear",
        "source": "Unique/Berenschot 2024 age-bracket data",
        "confidence": "high",
        "data_points": {26: 3800, 30: 4797, 35: 5372, 40: 5946, 45: 6676, 50: 7405, 55: 7765, 60: 8125, 63: 8125},
        "notes": "Unique/Berenschot payroll-derived. Strong, sustained linear progression."
    },
    {
        "name": "Project Manager",
        "name_nl": "Projectmanager",
        "name_fr": "Chef de projet",
        "sector": "Management",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "2421",
        "start_age": 27,
        "retirement_age": 63,
        "curve_archetype": "concave_growth",
        "source": "Robert Half Belgium 2024",
        "confidence": "medium",
        "data_points": {27: 3800, 30: 4200, 35: 4800, 40: 5500, 45: 6000, 50: 6500, 55: 6800, 60: 7000, 63: 7000},
        "notes": "Cross-industry average."
    },
    {
        "name": "General Manager / CEO (SME)",
        "name_nl": "Zaakvoerder / CEO (KMO)",
        "name_fr": "Gérant / CEO (PME)",
        "sector": "Management",
        "employment_type": "EMPLOYEESALARY",
        "isco_08": "1120",
        "start_age": 36,
        "retirement_age": 65,
        "curve_archetype": "concave_growth",
        "source": "Robert Half 2024, Unique/Berenschot",
        "confidence": "low",
        "data_points": {36: 6500, 40: 7500, 45: 8500, 50: 9500, 55: 10000, 60: 10000, 65: 10000},
        "notes": "Typical 10-50 employee SME. Enormous variance by company size."
    },
    {
        "name": "Independent Consultant",
        "name_nl": "Zelfstandig Consultant",
        "name_fr": "Consultant indépendant",
        "sector": "Management",
        "employment_type": "SELFEMPLOYEDINCOME",
        "isco_08": "2421",
        "start_age": 30,
        "retirement_age": 65,
        "curve_archetype": "gamma_lognormal",
        "source": "Freelancers in Belgium community data 2022",
        "confidence": "low",
        "data_points": {30: 5000, 35: 7000, 40: 9000, 45: 11000, 50: 12000, 55: 11000, 60: 9000, 65: 7000},
        "notes": "Average day rate ~590 EUR (2022). Peak 45-55, then may reduce hours."
    },

    # ---------- AGRICULTURE (1) ----------
    {
        "name": "Farmer",
        "name_nl": "Landbouwer",
        "name_fr": "Agriculteur",
        "sector": "Agriculture",
        "employment_type": "SELFEMPLOYEDINCOME",
        "isco_08": "6111",
        "start_age": 20,
        "retirement_age": 67,
        "curve_archetype": "hump_shaped",
        "source": "Landbouwcijfers Vlaanderen (family income 44,705 EUR/yr in 2021)",
        "confidence": "low",
        "data_points": {20: 2000, 25: 2500, 30: 3200, 35: 3700, 40: 4200, 45: 4500, 50: 4300, 55: 3800, 60: 3300, 65: 2800},
        "notes": "EU subsidies = up to 56% of income for some farm types. Massive variance by subsector."
    },
]


# ============================================================
# CURVE FITTING FUNCTIONS
# ============================================================

def fit_logarithmic(ages, incomes, start_age):
    """
    y = y_max - c * exp(-k * (age - start_age))
    Exponential saturation: steep early growth, flattening to plateau.
    """
    x = np.array(ages, dtype=float)
    y = np.array(incomes, dtype=float)
    t = x - start_age

    def model(t, y_max, c, k):
        return y_max - c * np.exp(-k * t)

    y_max_init = max(y) * 1.02
    c_init = y_max_init - min(y)
    k_init = 0.05

    try:
        popt, _ = curve_fit(model, t, y, p0=[y_max_init, c_init, k_init],
                            bounds=([min(y), 0, 0.001], [max(y)*2, max(y)*2, 1.0]),
                            maxfev=10000)
        y_pred = model(t, *popt)
        ss_res = np.sum((y - y_pred)**2)
        ss_tot = np.sum((y - np.mean(y))**2)
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0
        return {
            "function": "y_max - c * exp(-k * (age - start_age))",
            "parameters": {
                "y_max": round(float(popt[0]), 2),
                "c": round(float(popt[1]), 2),
                "k": round(float(popt[2]), 6)
            },
            "r_squared": round(float(r2), 4)
        }
    except Exception as e:
        return {"function": "fit_failed", "error": str(e), "r_squared": 0}


def fit_concave_growth(ages, incomes, start_age):
    """
    y = a + b * (age - start_age)^c  where 0 < c < 1
    Sustained but decelerating growth.
    """
    x = np.array(ages, dtype=float)
    y = np.array(incomes, dtype=float)
    t = x - start_age
    t = np.maximum(t, 0.01)

    def model(t, a, b, c):
        return a + b * np.power(t, c)

    try:
        popt, _ = curve_fit(model, t, y, p0=[min(y), 50, 0.5],
                            bounds=([0, 0, 0.01], [max(y)*2, 5000, 1.5]),
                            maxfev=10000)
        y_pred = model(t, *popt)
        ss_res = np.sum((y - y_pred)**2)
        ss_tot = np.sum((y - np.mean(y))**2)
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0
        return {
            "function": "a + b * (age - start_age)^c",
            "parameters": {
                "a": round(float(popt[0]), 2),
                "b": round(float(popt[1]), 4),
                "c": round(float(popt[2]), 4)
            },
            "r_squared": round(float(r2), 4)
        }
    except Exception as e:
        return {"function": "fit_failed", "error": str(e), "r_squared": 0}


def fit_gamma_lognormal(ages, incomes, start_age):
    """
    y = amplitude * ((t / scale)^shape) * exp(-(t / scale))  +  baseline
    Gamma-like: slow start, peak, then decline. Good for self-employed.
    """
    x = np.array(ages, dtype=float)
    y = np.array(incomes, dtype=float)
    t = x - start_age
    t = np.maximum(t, 0.01)

    def model(t, amplitude, shape, scale, baseline):
        z = t / scale
        z = np.maximum(z, 1e-10)
        return baseline + amplitude * np.power(z, shape) * np.exp(-z)

    peak_idx = np.argmax(y)
    peak_t = t[peak_idx] if peak_idx > 0 else t[len(t)//2]
    amp_init = max(y) * 3
    shape_init = 2.0
    scale_init = peak_t / shape_init if shape_init > 0 else 10.0
    base_init = min(y) * 0.5

    try:
        popt, _ = curve_fit(model, t, y,
                            p0=[amp_init, shape_init, max(scale_init, 1), base_init],
                            bounds=([0, 0.1, 0.5, 0],
                                    [max(y)*50, 20, 200, max(y)]),
                            maxfev=20000)
        y_pred = model(t, *popt)
        ss_res = np.sum((y - y_pred)**2)
        ss_tot = np.sum((y - np.mean(y))**2)
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0
        return {
            "function": "baseline + amplitude * ((age - start_age) / scale)^shape * exp(-(age - start_age) / scale)",
            "parameters": {
                "amplitude": round(float(popt[0]), 2),
                "shape": round(float(popt[1]), 4),
                "scale": round(float(popt[2]), 4),
                "baseline": round(float(popt[3]), 2)
            },
            "r_squared": round(float(r2), 4)
        }
    except Exception as e:
        return {"function": "fit_failed", "error": str(e), "r_squared": 0}


def fit_hump_shaped(ages, incomes, start_age, retire_age):
    """
    y = baseline + amplitude * ((t / span)^alpha) * ((1 - t/span)^beta)
    Beta-distribution-like: rise then fall within career span.
    """
    x = np.array(ages, dtype=float)
    y = np.array(incomes, dtype=float)
    span = retire_age - start_age
    t = (x - start_age) / span
    t = np.clip(t, 0.001, 0.999)

    def model(t, amplitude, alpha, beta, baseline):
        return baseline + amplitude * np.power(t, alpha) * np.power(1 - t, beta)

    try:
        popt, _ = curve_fit(model, t, y,
                            p0=[max(y)*4, 1.5, 1.0, min(y)*0.5],
                            bounds=([0, 0.1, 0.1, 0],
                                    [max(y)*100, 20, 20, max(y)]),
                            maxfev=20000)
        y_pred = model(t, *popt)
        ss_res = np.sum((y - y_pred)**2)
        ss_tot = np.sum((y - np.mean(y))**2)
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0
        return {
            "function": "baseline + amplitude * ((age - start) / span)^alpha * (1 - (age - start) / span)^beta",
            "parameters": {
                "amplitude": round(float(popt[0]), 2),
                "alpha": round(float(popt[1]), 4),
                "beta": round(float(popt[2]), 4),
                "baseline": round(float(popt[3]), 2),
                "span": span
            },
            "r_squared": round(float(r2), 4)
        }
    except Exception as e:
        return {"function": "fit_failed", "error": str(e), "r_squared": 0}


def fit_near_linear(ages, incomes, start_age):
    """
    y = a + b * (age - start_age)
    Simple linear growth.
    """
    x = np.array(ages, dtype=float)
    y = np.array(incomes, dtype=float)
    t = x - start_age

    def model(t, a, b):
        return a + b * t

    try:
        popt, _ = curve_fit(model, t, y, p0=[min(y), 50])
        y_pred = model(t, *popt)
        ss_res = np.sum((y - y_pred)**2)
        ss_tot = np.sum((y - np.mean(y))**2)
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0
        return {
            "function": "a + b * (age - start_age)",
            "parameters": {
                "a": round(float(popt[0]), 2),
                "b": round(float(popt[1]), 4)
            },
            "r_squared": round(float(r2), 4)
        }
    except Exception as e:
        return {"function": "fit_failed", "error": str(e), "r_squared": 0}


def fit_step_function(ages, incomes, start_age):
    """
    For step functions (civil servants with barema), we fit both:
    1. Piecewise linear breakpoints (exact representation)
    2. A smoothed logarithmic approximation for continuous simulation
    """
    x = np.array(ages, dtype=float)
    y = np.array(incomes, dtype=float)

    # Detect plateau: find where income stops increasing
    ceiling_age = None
    ceiling_income = max(incomes)
    for i in range(len(ages)-1, 0, -1):
        if incomes[i] < ceiling_income * 0.999:
            ceiling_age = ages[i+1] if i+1 < len(ages) else ages[i]
            break
    if ceiling_age is None:
        ceiling_age = ages[-1]

    # Also fit the logarithmic approximation for continuous use
    log_fit = fit_logarithmic(ages, incomes, start_age)

    return {
        "function": "piecewise_linear (breakpoints) + logarithmic_approximation",
        "breakpoints": [{"age": int(a), "gross_monthly": float(inc)} for a, inc in zip(ages, incomes)],
        "ceiling_age": int(ceiling_age),
        "ceiling_income": float(ceiling_income),
        "logarithmic_approximation": log_fit.get("parameters", {}),
        "logarithmic_r_squared": log_fit.get("r_squared", 0),
        "parameters": log_fit.get("parameters", {})
    }


# ============================================================
# COMPUTE DERIVED FIELDS
# ============================================================

def compute_derived(profession):
    """Compute summary statistics from data points."""
    dp = profession["data_points"]
    ages = sorted(dp.keys())
    incomes = [dp[a] for a in ages]

    start_income = incomes[0]
    peak_income = max(incomes)
    peak_age = ages[incomes.index(peak_income)]
    end_income = incomes[-1]
    career_span = ages[-1] - ages[0]

    # Total lifetime growth
    total_growth_pct = round((peak_income / start_income - 1) * 100, 1) if start_income > 0 else 0

    # Simplified single growth rate (CAGR from start to peak)
    years_to_peak = peak_age - ages[0]
    if years_to_peak > 0 and start_income > 0:
        cagr = (peak_income / start_income) ** (1 / years_to_peak) - 1
    else:
        cagr = 0

    # Average income over career
    avg_income = round(sum(incomes) / len(incomes), 2)

    return {
        "income_at_start": float(start_income),
        "income_at_peak": float(peak_income),
        "age_at_peak": int(peak_age),
        "income_at_retirement": float(end_income),
        "total_growth_percent": total_growth_pct,
        "simplified_growth_per_year": round(float(cagr), 6),
        "average_gross_monthly": avg_income,
        "career_span_years": int(career_span)
    }


def estimate_pension(profession):
    """Estimate monthly pension based on Belgian rules."""
    emp_type = profession["employment_type"]
    derived = profession.get("_derived", {})
    avg = derived.get("average_gross_monthly", 3000)
    peak = derived.get("income_at_peak", 3500)
    career_years = derived.get("career_span_years", 40)

    if emp_type == "CIVILSERVANT":
        # Civil servant pension: ~75% of average last 10 years salary
        # Capped career fraction at 45 years
        fraction = min(career_years, 45) / 45
        pension = peak * 0.75 * fraction
    elif emp_type == "EMPLOYEESALARY":
        # Private sector: ~60% of average career salary (capped)
        # Actual calculation uses capped daily wage but this is a reasonable estimate
        fraction = min(career_years, 45) / 45
        pension = min(avg, 5500) * 0.60 * fraction  # cap at ~5500 for pension calc
    else:
        # Self-employed: minimum pension ~1600, max ~2200
        pension = min(max(1600, avg * 0.30), 2200)

    return round(float(pension), 2)


# ============================================================
# MAIN: BUILD AND EXPORT JSON
# ============================================================

def build_json():
    professions_output = []

    for idx, prof in enumerate(PROFESSIONS_RAW, 1):
        dp = prof["data_points"]
        ages = sorted(dp.keys())
        incomes = [dp[a] for a in ages]
        start_age = prof["start_age"]
        retire_age = prof["retirement_age"]
        archetype = prof["curve_archetype"]

        # Fit the appropriate curve
        if archetype == "logarithmic":
            curve_fit_result = fit_logarithmic(ages, incomes, start_age)
        elif archetype == "concave_growth":
            curve_fit_result = fit_concave_growth(ages, incomes, start_age)
        elif archetype == "gamma_lognormal":
            curve_fit_result = fit_gamma_lognormal(ages, incomes, start_age)
        elif archetype == "hump_shaped":
            curve_fit_result = fit_hump_shaped(ages, incomes, start_age, retire_age)
        elif archetype == "near_linear":
            curve_fit_result = fit_near_linear(ages, incomes, start_age)
        elif archetype == "step_function":
            curve_fit_result = fit_step_function(ages, incomes, start_age)
        else:
            curve_fit_result = {"function": "unknown", "parameters": {}}

        # Compute derived statistics
        prof["_derived"] = compute_derived(prof)
        derived = prof["_derived"]

        # Estimate pension
        pension = estimate_pension(prof)

        # Build the output entry
        entry = {
            "id": idx,
            "name": prof["name"],
            "name_nl": prof["name_nl"],
            "name_fr": prof["name_fr"],
            "sector": prof["sector"],
            "isco_08": prof["isco_08"],
            "employment_type": prof["employment_type"],
            "age_of_start": start_age,
            "age_of_retirement": retire_age,
            "career_span_years": derived["career_span_years"],

            # Summary statistics (backward-compatible with current ParametersProfession)
            "income_at_start": derived["income_at_start"],
            "income_at_peak": derived["income_at_peak"],
            "age_at_peak": derived["age_at_peak"],
            "income_at_retirement": derived["income_at_retirement"],
            "income_when_retired": pension,
            "income_growth_per_year": derived["simplified_growth_per_year"],
            "average_gross_monthly": derived["average_gross_monthly"],
            "total_growth_percent": derived["total_growth_percent"],

            # Rich income curve (new schema)
            "income_curve": {
                "archetype": archetype,
                "anchor_points": [
                    {"age": int(a), "gross_monthly": float(dp[a])}
                    for a in ages
                ],
                "fitted_curve": curve_fit_result,
                "currency": "EUR",
                "reference_year": 2025,
                "includes_13th_month": False,
                "includes_holiday_pay": False,
                "gross_annual_multiplier": 13.92 if prof["employment_type"] != "SELFEMPLOYEDINCOME" else 12.0
            },

            # Metadata
            "data_source": prof["source"],
            "confidence": prof["confidence"],
            "notes": prof["notes"],
            "group_insurance_employer_fraction": (
                0.03 if prof["employment_type"] == "EMPLOYEESALARY" else
                0.0
            )
        }

        professions_output.append(entry)

    # Build the full output document
    output = {
        "$schema": "icm_professions_be/v2.0",
        "metadata": {
            "title": "ICM Belgian Profession Income Curve Dataset",
            "description": "Empirically grounded income lifecycle curves for 54 Belgian professions, designed for the Intertemporal Capital Model simulation engine.",
            "version": "2.0.0",
            "reference_year": 2025,
            "currency": "EUR",
            "country": "BE",
            "country_name": "Belgium",
            "generated_date": date.today().isoformat(),
            "generator": "generate_professions_json.py",
            "total_professions": len(professions_output),
            "income_type": "gross_monthly",
            "income_definition": "Employee gross salary before personal income tax, after employer social security contributions. Self-employed: gross professional income after practice expenses, before PIT and social contributions, divided by 12.",
            "data_sources": [
                "Statbel Structure of Earnings Survey 2022",
                "IFIC Healthcare barema 2026",
                "Onderwijs Vlaanderen barema 2025",
                "UGent ZAP salary scales (indexed 216.47%)",
                "Kelchtermans municipal salary scales 2025",
                "PC 124 Construction barema Q1 2024",
                "Belgian Defense recruitment document 2026",
                "SSGPI Police salary scales 2023-2025",
                "Belgian Judicial Code salary tables",
                "Unique/Berenschot Salary Guide 2024",
                "Robert Half Belgium Salary Guide 2024",
                "MijnSalaris.be (Belgian WageIndicator)",
                "RIZIV/INAMI healthcare data",
                "Federal Planning Commission survey 2024",
                "Landbouwcijfers Vlaanderen 2021"
            ]
        },
        "belgian_parameters": {
            "indexation": {
                "mechanism": "gezondheidsindex",
                "description": "All wages automatically indexed when cumulative health index crosses pivot (2% threshold). Applies ~every 12-18 months in normal inflation.",
                "current_pivot_coefficient": 2.1647,
                "note": "The income curves already include current indexation. For forward projection, apply real growth rates from the curves plus nominal indexation on top."
            },
            "retirement": {
                "legal_pension_age_2025": 66,
                "legal_pension_age_2030": 67,
                "effective_average_private_sector": 62.5,
                "effective_average_civil_servant": 61.5,
                "effective_average_self_employed": 64.0,
                "minimum_career_years_for_early_pension": 42,
                "note": "Profession-specific retirement ages in this dataset reflect effective (actual) retirement, not legal age."
            },
            "minimum_wage_2026_monthly": 2112,
            "income_multipliers": {
                "gross_annual_from_monthly_employee": 13.92,
                "gross_annual_from_monthly_civil_servant": 13.85,
                "gross_annual_from_monthly_self_employed": 12.0,
                "note": "Employee: 12 months + 92% holiday premium. Civil servant: 12 months + holiday + end-of-year premium. Self-employed: no 13th month."
            },
            "regional_wage_multipliers": {
                "brussels": 1.17,
                "flanders": 0.99,
                "wallonia": 0.93,
                "note": "Relative to national average. Source: Statbel 2022."
            }
        },
        "curve_archetypes": {
            "logarithmic": {
                "description": "Exponential saturation: steep early growth, flattening to plateau. Common for skill-based roles with natural ceiling.",
                "function": "y_max - c * exp(-k * (age - start_age))",
                "parameters_schema": ["y_max", "c", "k"],
                "typical_professions": "Nurse, software developer, electrician, factory worker"
            },
            "concave_growth": {
                "description": "Power-law growth: sustained but decelerating. Common for white-collar careers with continuous advancement.",
                "function": "a + b * (age - start_age)^c",
                "parameters_schema": ["a", "b", "c"],
                "typical_professions": "Civil engineer, financial analyst, journalist, project manager"
            },
            "gamma_lognormal": {
                "description": "Gamma-shaped: slow start building reputation/clientele, peak at 48-55, gradual decline. Common for self-employed.",
                "function": "baseline + amplitude * ((age - start_age) / scale)^shape * exp(-(age - start_age) / scale)",
                "parameters_schema": ["amplitude", "shape", "scale", "baseline"],
                "typical_professions": "Doctor, lawyer, dentist, independent consultant"
            },
            "hump_shaped": {
                "description": "Beta-like: rises then declines within career span due to physical demands or market forces.",
                "function": "baseline + amplitude * ((age - start) / span)^alpha * (1 - (age - start) / span)^beta",
                "parameters_schema": ["amplitude", "alpha", "beta", "baseline", "span"],
                "typical_professions": "Bricklayer, chef, farmer"
            },
            "step_function": {
                "description": "Piecewise linear with discrete seniority steps. Characteristic of barema-regulated public sector roles.",
                "function": "Breakpoint table + logarithmic continuous approximation",
                "parameters_schema": ["breakpoints[]", "ceiling_age", "ceiling_income"],
                "typical_professions": "Teacher, police officer, judge, municipal clerk"
            },
            "near_linear": {
                "description": "Simple linear growth: ~constant EUR/month increase per year of service. Flattest trajectory.",
                "function": "a + b * (age - start_age)",
                "parameters_schema": ["a", "b"],
                "typical_professions": "Accountant, postal worker, warehouse worker, retail salesperson"
            }
        },
        "professions": professions_output
    }

    return output


if __name__ == "__main__":
    print("Fitting income curves for 54 Belgian professions...")
    result = build_json()

    output_path = "/home/claude/icm_professions_be.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"\nGenerated {result['metadata']['total_professions']} professions")
    print(f"Output: {output_path}")

    # Print fit quality summary
    print("\n--- Curve Fit Quality Report ---")
    for p in result["professions"]:
        fc = p["income_curve"]["fitted_curve"]
        r2 = fc.get("r_squared", fc.get("logarithmic_r_squared", "N/A"))
        status = "✓" if (isinstance(r2, float) and r2 > 0.90) else "~" if (isinstance(r2, float) and r2 > 0.80) else "!"
        print(f"  {status} {p['name']:<30} {p['income_curve']['archetype']:<20} R²={r2}")