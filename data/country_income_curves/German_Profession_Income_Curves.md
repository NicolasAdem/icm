# German profession income lifecycle dataset for the ICM

**This report provides gross monthly salary lifecycle data for 43 German professions**, structured to feed directly into an Intertemporal Capital Model mirroring the Belgian ICM schema. Each profession includes employment type, career start/end ages, income at multiple anchor points, and a curve archetype classification. The dataset draws primarily from official tariff tables (TVöD, Besoldungsgesetz, TV-Ärzte, IG Metall ERA), the Bundesagentur für Arbeit Entgeltatlas, WSI Lohnspiegel, and Destatis Verdienststrukturerhebung data for 2024–2025. All figures are **Bruttomonatsgehalt in EUR** — gross monthly before income tax and employee social contributions, after employer contributions — with self-employed figures representing gross professional income after business expenses, before personal tax.

---

## Healthcare: TVöD-P anchors a structured but compressed pay scale

**Krankenpfleger/in (Nurse)** — EMPLOYEESALARY, TVöD-P Entgeltgruppe P7–P8. Start age **22**, effective retirement **62**. The TVöD-P 2025 table (valid from 01.04.2025) sets P7 Stufe 2 at **€4,098** rising to Stufe 6 at **€5,026** over roughly 10 years. With Pflegezulage (~€120/month) and shift allowances (~€150 average), realistic lifecycle points are: age 22: €4,250 → age 25: €4,470 → age 28: €4,820 → age 33: €5,180 → age 38–62: €5,200–5,400 (plateau). Archetype: **step_function**. The curve reaches its ceiling by the early 30s and is essentially flat thereafter.

**Pflegehelfer/in (Care aide)** — EMPLOYEESALARY, TVöD-P P5–P6. Start age **20**, retirement **61**. Entry at P5 Stufe 1: **€3,394**, reaching P5 Stufe 6: **€4,236** after ~15 years. With 1-year Helferausbildung (P6), top Stufe 6 reaches **€4,685**. Lifecycle: age 20: €3,400 → age 25: €3,800 → age 33: €4,200 → age 38+: €4,400–4,690 (plateau). Archetype: **step_function**. Very limited upward mobility without further qualification.

**Hausarzt (GP)** — SELFEMPLOYEDINCOME. Practice start age **35** (after ~8 years training as hospital Assistenzarzt). Retirement **66**. During Weiterbildung (ages 27–33), income follows TV-Ärzte at **€5,500–7,070/month**. Upon Niederlassung, first-year Reinertrag is roughly **€12,000–15,000/month**, rising to a mature practice peak of **€22,000–25,000/month** by the mid-40s (Destatis 2023: average Reinertrag all Arztpraxen €310,000/year; GP-specific estimates €236,000–292,000/year). Gradual decline to ~€18,000 by late 60s. Archetype: **gamma_lognormal**.

**Facharzt (Specialist doctor, hospital-employed)** — EMPLOYEESALARY, TV-Ärzte/VKA. Start age **27**, retirement **65**. Exact tariff progression: Ä1 Stufe 1: **€5,500** → Ä2 (Facharzt, ~age 33): **€7,259** → Ä3 (Oberarzt, ~age 40): **€9,092** → Ä4 (Leitender Oberarzt): **€10,695–11,460**. Chefarzt positions are typically außertariflich at **€20,000–25,000/month**. Archetype: **concave_growth** — consistent upward career-stage jumps with decelerating growth.

**Apotheker/in (Pharmacist, employed)** — EMPLOYEESALARY, ADEXA Gehaltstarifvertrag. Start age **27**, retirement **65**. The ADEXA 2024 tariff is remarkably compressed: 1st year **€4,045**, 6th–10th year **€4,396**, 11th+ year **€4,779**. Market reality adds €500–1,000 above tariff due to Fachkräftemangel. Hospital pharmacists (TVöD EG 13) earn **€4,600–6,500**. Realistic lifecycle: age 27: €4,200 → age 33: €4,600 → age 38+: €4,800–5,500 (plateau). Archetype: **logarithmic** — fast plateau after ~11 years.

**Physiotherapeut/in (Physiotherapist)** — EMPLOYEESALARY. Start age **22**, retirement **63**. BA Entgeltatlas median: **€2,911–3,067**. WSI data: entry €2,970, 10 years €3,290, 20 years €3,430. One of the flattest careers in Germany — total growth from entry to peak is only ~**€700/month** over 20 years. Lifecycle: age 22: €2,500 → age 28: €3,000 → age 38: €3,300 → age 53: €3,500 → age 63: €3,300. Archetype: **near_linear**. Notoriously underpaid relative to education level.

**Zahnarzt/in (Dentist, self-employed)** — SELFEMPLOYEDINCOME. Practice start age **30**, retirement **65**. Assistenzzahnarzt phase (ages 27–30): **€4,130–5,900/month**. First years of own practice: €10,000–13,000. Destatis 2022 average Reinertrag: **€243,000/year**. Mature practice peak (age 43–53): **€17,000–20,000/month**. Decline to ~€13,000–16,000 by early 60s. Archetype: **gamma_lognormal**.

---

## Education and civil service: Besoldungstabellen define precise step progressions

All Beamte figures use the **Bundesbesoldungstabelle 2024** (valid from 01.03.2024). Critical structural note: **Beamte pay no employee social security contributions** (~20% of gross for normal employees), making their effective net substantially higher than an equivalent Angestellte gross. The Erfahrungsstufen progression runs through 8 steps over **23–25 years**, with step intervals of 2–3–3–3–4–4–4 years.

**Grundschullehrer/in (Primary school teacher)** — CIVILSERVANT, A12 (increasingly A13 in many Länder). Start age **27**, retirement **65–67**. A12 Stufe 1: **€4,334** → Stufe 4 (~age 36): **€5,104** → Stufe 8 (~age 51+): **€5,815**. If A13 (NRW, Berlin, Brandenburg): Stufe 1: €5,046, Stufe 8: **€6,428**. Archetype: **step_function**.

**Gymnasiallehrer/in (Secondary school teacher)** — CIVILSERVANT, A13 entry → A14 (Oberstudienrat) promotion → possible A15 (Studiendirektor). Start age **28**, retirement **65–67**. A13 Stufe 1: **€5,046** → Stufe 8: **€6,428**. A14 Stufe 8: **€6,973**. A15 Stufe 8: **€7,846**. Lifecycle with typical A14 promotion around age 40: age 28: €5,046 → age 33: €5,526 → age 40: €5,932 → age 44: €6,100 (A13 S6) or €6,329 (A14 S5) → age 52+: €6,428–6,973. Archetype: **step_function**.

**Professor/in (University professor)** — CIVILSERVANT, W-Besoldung. Start age **40–45** (W2 at FH, W3 at university; Juniorprofessur W1 from ~33). Retirement **67**. W2 base: **€6,813** (Stufe 1) → €7,589 (Stufe 3). W3 base: **€7,589** → €8,625 (Stufe 3). However, **Leistungszulagen** (individually negotiated performance bonuses) typically add **€300–1,500/month**, making realistic W3 total income **€9,500–10,500/month**. Significant Bundesland variation (Baden-Württemberg W3: €8,430 vs. lowest states ~€6,900). Archetype: **step_function** (flat base + negotiated Zulagen).

**Erzieher/in (Kindergarten teacher)** — EMPLOYEESALARY, TVöD-SuE S8a. Start age **22**, retirement **67**. S8a Stufe 1: **€3,965** → Stufe 3 (age 25): **€4,507** → Stufe 6 (age 37+): **€5,291**. Plus SuE-Zulage of **€130/month**. Kita-Leitung (S13–S15) reaches €6,200–6,600 at top Stufe. As Angestellte, subject to full ~20% employee social security deductions. Archetype: **step_function**.

**Polizeibeamter (Police officer)** — CIVILSERVANT, entry A9 (gehobener Dienst after Bachelor). Start age **22**, retirement **60–62** (special Altersgrenze). A9 Stufe 1: **€3,354** → Stufe 8: €4,283. Typical career: A10 (~age 28): €3,576–4,775 → A11 (~age 35): €4,057–5,300 → A12 (~age 42): €4,334–5,815. Plus Polizeizulage **~€128/month** and shift allowances **€50–150/month**. Archetype: **step_function**.

**Feuerwehrmann/frau (Firefighter)** — CIVILSERVANT, entry A7 (mittlerer Dienst). Start age **23**, retirement **60** (special Altersgrenze). A7 Stufe 1: **€2,964** → Stufe 8: €3,684. Career path: A8 (~age 30): €3,123–3,982 → A9 (~age 38): €3,354–4,283. Plus Feuerwehrzulage **~€66/month** and DUZ-Zulage **€100–200/month** for 24h shifts. Archetype: **step_function**.

**Briefträger (Postal worker)** — EMPLOYEESALARY, Post-TV EG 3. Start age **20–30** (no formal qualification required). Retirement **67**. Post-TV 2024 EG 3: Stufe 0 (entry): **€3,288** → Stufe 7 (26+ years): **€4,116**. The total range is only ~**€828 over 27 years**, making this one of the most compressed pay scales. Not a Beamter (privatized since 1990s) — pays full social security. Archetype: **step_function** (very flat steps).

**Verwaltungsbeamter (Municipal clerk)** — CIVILSERVANT, entry A6 (mittlerer Dienst). Start age **20**, retirement **65–67**. A6 Stufe 1: **€2,833** → Stufe 8: €3,416. Career: A7 (~age 24): €2,964–3,684 → A8 (~age 32): €3,123–3,982 → A9 (~age 40): €3,354–4,283. Spread from entry to final: **+51%** over full career. Archetype: **step_function**.

---

## Construction and trades: Meister qualification is the decisive income inflection

Trades professions share a common structure: 3–3.5 year Ausbildung (starting age 16–17), entry as Geselle around age 19–21, and an optional Meisterprüfung at age 25–30 that boosts income by **€700–1,200/month**. Tarifbindung adds **10–25%** over non-tariff employers. Physical wear drives effective retirement to **61–63** for most trades.

**Elektriker/in (Electrician)** — EMPLOYEESALARY. Start age **20**, retirement **63**. Elektrohandwerk tariff NRW: E3 (entry) €16.97/hr, E5 (Geselle) €20.00/hr, E8 (Meister) €23.99/hr. BA Entgeltatlas median: €3,395. Lifecycle: age 20: €2,950 → age 28: €3,650 → age 35 (Meister): €4,250 → age 45: €4,550 → age 63: €4,250. Archetype: **logarithmic**.

**Klempner/in (Plumber)** — EMPLOYEESALARY. Start age **20**, retirement **63**. WSI: entry €2,400, 10yr €2,890, 20yr €3,110. Lifecycle: age 20: €2,550 → age 28: €3,150 → age 35: €3,600 → age 45: €3,900 → age 63: €3,600. Archetype: **logarithmic**.

**Tischler/in (Carpenter)** — EMPLOYEESALARY. Start age **19**, retirement **63**. WSI: entry €2,630, 10yr €3,080, 20yr €3,240. One of the lower-paid trades; many small workshops without Tarifbindung. Lifecycle: age 19: €2,350 → age 27: €2,950 → age 34: €3,300 → age 44: €3,400 → age 63: €3,200. Archetype: **logarithmic** (very gentle slope).

**Maurer/in (Bricklayer)** — EMPLOYEESALARY, Bautarifvertrag (allgemeinverbindlich). Start age **19**, retirement **61–63**. Bau tariff 2025 West: LG3 (Facharbeiter) €23.07/hr → ~€3,876/month; LG4 (Ecklohn) €25.02/hr → ~€4,203/month; LG6 (Werkpolier) €28.57/hr → ~€4,800/month. This is the **most physically demanding** trade — only 19% of Bauarbeiter believe they can work until statutory retirement age. Lifecycle: age 19: €2,950 → age 27: €3,650 → age 34: €4,100 → age 44: €4,100 → age 55: €3,600 → age 61: €3,300. Archetype: **hump_shaped** — the most pronounced physical decline curve among all professions.

**Anlagenmechaniker SHK (HVAC technician)** — EMPLOYEESALARY. Start age **20**, retirement **63**. PowerUs Gehaltsreport 2025 (N=165,000+): entry €3,523–3,629, 10yr €3,993–4,113, 20yr+ €4,468. Meister adds ~€1,000/month. Highest-demand trade due to Wärmewende/Heizungsgesetz. Lifecycle: age 20: €3,250 → age 28: €4,000 → age 35: €4,500 → age 45: €4,800 → age 63: €4,400. Archetype: **logarithmic**. Highest earning potential among the six trades surveyed.

**Maler/in und Lackierer/in (Painter)** — EMPLOYEESALARY. Start age **19**, retirement **63**. Maler-Lackierer tariff 2025 Ecklohn West: €19.42/hr → ~€3,379/month. WSI (N=945): entry €2,580, 10yr €3,020, 20yr €3,170. Lowest-paid of the six trades. Lifecycle: age 19: €2,400 → age 27: €2,950 → age 34: €3,300 → age 44: €3,400 → age 63: €3,100. Archetype: **logarithmic** (very flat, mild hump possible).

---

## Industry and logistics: IG Metall tariff creates a distinct tier system

**Fabrikarbeiter/in (Factory worker)** — EMPLOYEESALARY. Start age **20**, retirement **63**. In IG Metall (metal/electrical, 35hr/week West): ERA EG 5: **€2,872** + ~10% Leistungszulage = ~€3,160. Progression to EG 7: ~€3,340. **Critical**: ERA groups are task-based, not seniority-based — salary growth comes from reclassification, not automatic steps. At 40hr equivalent: €3,610–3,885. Shift premiums add **€300–600/month**. Effective annual compensation includes Weihnachtsgeld (55%), T-ZUG, Urlaubsgeld — totaling ~**13.7 monthly salaries per year**. Lifecycle (35hr): age 20: €3,160 → age 28: €3,240 → age 40: €3,340 → age 62: €3,400. Archetype: **near_linear** (essentially flat within the same ERA group).

**Maschinenführer/in (Machine operator)** — EMPLOYEESALARY. Start age **20**, retirement **63**. WSI (38hr, N=5,360): entry €3,020, 10yr €3,400, 20yr €3,720. At 40hr: age 20: €3,200 → age 28: €3,600 → age 35: €3,800 → age 45: €4,050 → age 62: €4,100. Archetype: **logarithmic** (steeper than basic factory worker due to specialization value).

**Lagerarbeiter/in (Warehouse worker)** — EMPLOYEESALARY. Start age **20** (after Fachlagerist Ausbildung) or **18** (direct entry). Retirement **63**. WSI (38hr, N=2,329): entry €2,580, 10yr €2,910, 20yr €3,060. gehalt.de median (40hr): **€2,794**. Near-minimum-wage territory for untrained workers. Lifecycle (40hr): age 20: €2,500 → age 28: €2,900 → age 35: €3,050 → age 45: €3,200 → age 62: €3,250. Archetype: **logarithmic** (very flat).

**LKW-Fahrer/in (Truck driver)** — EMPLOYEESALARY. Start age **21**, retirement **62–63**. WSI (38hr, N=4,479): entry €2,690, 10yr €2,780, 20yr €2,830 — **only €140/month difference over 20 years**, the flattest progression documented. gehalt.de median (40hr): €3,130. LKW-Fahrer-gesucht.com (40hr, N=27,101): median €3,321. Note: tax-free Spesen for Fernverkehr add **€500–700/month** effective income. Lifecycle (40hr): age 21: €2,750 → age 29: €3,050 → age 41: €3,200 → age 62: €3,300. Archetype: **near_linear**. 82% of drivers report dissatisfaction with pay.

**Qualitätsprüfer/in (Quality controller)** — EMPLOYEESALARY. Start age **22**, retirement **64**. meingehalt.net median: €3,934 (40hr). IG Metall ERA EG 7–9 at 40hr + Leistungszulage: €4,020–4,340. Lifecycle: age 22: €3,000 → age 30: €3,700 → age 37: €4,050 → age 47: €4,500 → age 63: €4,700. Archetype: **logarithmic** (strongest progression among the five industry/logistics professions due to knowledge accumulation and certification opportunities like Six Sigma/IATF).

---

## Finance, law, and technology: knowledge-intensive roles show strong concave growth

**Buchhalter/in (Accountant)** — EMPLOYEESALARY. Start age **24**, retirement **65**. WSI: entry €2,990, 10yr €3,610, 20yr €3,830. With IHK Bilanzbuchhalter certification: **€4,200–5,200/month**. Lifecycle: age 24: €2,950 → age 34: €3,610 → age 44: €4,000 → age 55: €4,100 → age 64: €4,000. Archetype: **concave_growth**.

**Finanzanalyst/in (Financial analyst)** — EMPLOYEESALARY. Start age **26**, retirement **65**. talent.com: entry ~€4,225/month. Glassdoor Senior FA: €74,500/year (~€6,208). Frankfurt premium: **15–25%** above national average. Lifecycle: age 26: €4,000 → age 33: €5,500 → age 42: €6,800 → age 55: €7,500 → age 65: €7,000. Variable bonuses (10–30% in banking) not included. Archetype: **concave_growth**.

**Rechtsanwalt/in (Lawyer, self-employed)** — SELFEMPLOYEDINCOME. Start age **29**, retirement **66**. BRAK STAR 2025 (Wirtschaftsjahr 2024, N≈3,600): average personal Überschuss **€106,000/year** (€8,833/month). Fachanwälte: **€124,000/year** (€10,333/month). Age-stratified data (STAR 2018): under 40: €63,000/year → 40–50: €90,000 → 50–65: €98,000. **Enormous dispersion**: bottom quartile <€40,000, top quartile >€150,000. Lifecycle: age 29: €3,000 → age 35: €5,000 → age 40: €7,000 → age 50: €9,000 → age 60: €9,500 → age 66: €7,000. Archetype: **gamma_lognormal**.

**Bankkaufmann/frau (Bank employee)** — EMPLOYEESALARY. Start age **21**, retirement **65**. Banktarifvertrag 2024–2026 (Private Banken): TG 4 (entry) ~€2,800, TG 6 (after 4yr) ~€3,499 (from July 2026). WSI: 10yr €4,500, 20yr €5,130. 13. Monatsgehalt standard. Lifecycle: age 21: €2,850 → age 26: €3,500 → age 31: €4,300 → age 41: €5,200 → age 56: €5,800 → age 64: €5,500. Archetype: **concave_growth**.

**Softwareentwickler/in (Software developer)** — EMPLOYEESALARY. Start age **25**, retirement **65**. WSI Lohnspiegel 2025 (N=6,921): entry **€4,080**, 5yr €4,750, 10yr €5,260, 20yr €5,860. BA Entgeltatlas median: **€5,627** overall. IG Metall tariff companies and automotive IT significantly higher. Lifecycle: age 25: €4,100 → age 30: €4,800 → age 35: €5,400 → age 45: €6,200 → age 55: €6,400 → age 65: €6,000. Archetype: **logarithmic** — steep early growth that flattens markedly after 10–15 years unless moving to management.

**IT-Systemadministrator/in (IT sysadmin)** — EMPLOYEESALARY. Start age **24**, retirement **65**. WSI (N=7,487): entry €3,450, 10yr €4,380, 20yr €5,100. West/East gap: €4,520 vs. €4,240 at 10yr. Career ceiling lower than developers. Lifecycle: age 24: €3,400 → age 30: €4,000 → age 34: €4,400 → age 44: €5,000 → age 54: €5,300 → age 64: €5,100. Archetype: **concave_growth**.

**Datenanalyst/in (Data analyst)** — EMPLOYEESALARY. Start age **25**, retirement **65**. get-in-IT: entry €4,140/month, 5+ years €6,018, 10+ years team lead €7,744. Relatively new profession — limited long-career data, most incumbents <40. Strong upward salary pressure due to AI/ML demand. Lifecycle: age 25: €4,200 → age 31: €5,300 → age 37: €6,000 → age 48: €7,000 → age 60: €6,500. Archetype: **logarithmic**.

---

## Services sector: Germany's lowest-paid professions cluster near minimum wage

Service professions share a striking characteristic: entry salaries often sit at or near the Mindestlohn floor (**€12.82/hr = ~€2,220/month at 40hr in 2025**), and lifetime income growth spans only **€400–800** total. These are among the flattest career earnings trajectories in the German labor market.

**Koch/Köchin (Chef)** — EMPLOYEESALARY. Start age **19**, retirement **63**. WSI: entry €2,030 (38hr), 10yr €2,390, 20yr+ €2,560. Lifecycle (40hr-adjusted): age 19: €1,950 → age 24: €2,150 → age 34: €2,480 → age 44: €2,700 → age 62: €2,750. Executive chefs in large hotels reach €3,500–5,000+ but are outliers. Archetype: **near_linear**.

**Friseur/in (Hairdresser)** — EMPLOYEESALARY. Start age **19**, retirement **62**. **The lowest-paid profession in Germany**. Entry salary sits at or barely above minimum wage (~€2,080/month). Jobted: 10yr €2,280, 20yr €2,300. NRW tariff 2024: ~€13.20/hr for lowest group (6.4% above Mindestlohn). Hessen experienced (LG 4): €15.01/hr → ~€2,520/month. Meister/salon manager: €2,800–3,000. Lifecycle: age 19: €2,080 → age 29: €2,280 → age 39: €2,400 → age 44: €2,600 → age 62: €2,400. Archetype: **near_linear** (essentially flat at near-minimum-wage).

**Einzelhandelskaufmann/frau (Retail salesperson)** — EMPLOYEESALARY. Start age **20**, retirement **64**. WSI (N=993): entry €2,200, 10yr €2,620, 20yr €2,560. NRW tariff Gehaltsgruppe 2: €2,382–2,544/month. Tarifbindung adds ~13%. Lifecycle: age 20: €2,200 → age 25: €2,400 → age 30: €2,620 → age 40: €2,800 → age 55: €2,950 → age 63: €2,900. Archetype: **near_linear**. 85% consider themselves underpaid (WSI survey).

**Hotelrezeptionist/in (Hotel receptionist)** — EMPLOYEESALARY. Start age **21**, retirement **64**. gehalt.de median: **€2,541** (40hr). meingehalt.net: entry €2,181, max €2,836. Career growth of only ~€600 total. Lifecycle: age 21: €2,180 → age 26: €2,350 → age 31: €2,485 → age 41: €2,700 → age 63: €2,700. Archetype: **near_linear**.

**Kellner/in (Restaurant server)** — EMPLOYEESALARY. Start age **19**, retirement **62**. Base salary near minimum wage: meingehalt median €2,227, max €2,621. **Tips add €200–500/month** (tax-free per §3 Nr. 51 EStG) — significant in premium restaurants. Lifecycle (base only, excluding tips): age 19: €2,080 → age 26: €2,200 → age 36: €2,400 → age 48: €2,620 → age 58: €2,500. Archetype: **near_linear**.

---

## Other professions span the widest income range

**Journalist/in (Journalist, employed)** — EMPLOYEESALARY. Start age **27** (after degree + Volontariat). Retirement **65**. WSI (Redakteur): entry €3,230, 10yr €4,420, 20yr €5,180. Career progression tied to editorial responsibility: Ressortleiter ~€4,800 → Chefredakteur €6,000–8,000+. Free journalists earn much less (€1,600–3,300). Lifecycle: age 27: €3,230 → age 32: €4,000 → age 37: €4,420 → age 47: €5,180 → age 57: €6,000 → age 64: €5,800. Archetype: **concave_growth**.

**Architekt/in (Architect, self-employed)** — SELFEMPLOYEDINCOME. Start age **30** (after Master + Kammereintrag). Retirement **67**. BAK Strukturumfrage 2024: median Überschuss per Büroinhaber **€74,000/year** (€6,167/month). Solo-Selbständige: €64,900/year. Büros with 10+ persons: €294,000 (highly skewed). Lifecycle: age 30: €2,800 → age 36: €4,500 → age 41: €5,400 → age 51: €7,500 → age 56: €9,000 → age 66: €6,500. **Extreme variance**: 66% are Einzelunternehmer. Archetype: **gamma_lognormal**.

**Bauingenieur/in (Civil engineer)** — EMPLOYEESALARY. Start age **25** (Master). Retirement **65**. WSI: entry €4,160, 10yr €5,330, 20yr €5,950. Bauingenieur24 survey 2024: avg €70,200/year (€5,850/month); 20.7% earn >€90,000. Tariff premium: **+23.3%**. Lifecycle: age 25: €4,000 → age 31: €4,600 → age 36: €5,330 → age 46: €5,950 → age 56: €7,000 → age 64: €7,500. Archetype: **concave_growth**.

**Landwirt/in (Farmer, self-employed)** — SELFEMPLOYEDINCOME. Start age **21**, retirement **66**. **Extreme volatility**: BMEL 2023/24 average ~€46,800/AK/year (€3,900/month); exceptional 2022/23: €61,000 (€5,083/month); trough 2015/16: only €26,900 (€2,242/month). EU CAP subsidies form **30–40%** of income. Lifecycle (smoothed): age 21: €2,200 → age 28: €3,000 → age 38: €3,900 → age 48: €5,000 → age 55: €4,000 → age 63: €3,500. Archetype: **gamma_lognormal** (with extreme year-to-year variance driven by commodity prices and weather).

**Selbständiger Berater (Independent consultant)** — SELFEMPLOYEDINCOME. Start age **32** (after university + 5–10 years employed). Retirement **66**. Consulting.de reports ~60% of independents fail within 5 years. For survivors: BA Entgeltatlas employed Unternehmensberater Experten median **€6,537/month**; self-employed successful consultants **€10,000–15,000+/month**. Lifecycle (survival trajectory): age 32: €3,500 → age 36: €6,500 → age 42: €10,000 → age 52: €14,000 → age 57: €12,000 → age 64: €8,000. **Highly positively skewed distribution** — many earn €40,000–60,000/year while a smaller group earns €150,000+. Archetype: **gamma_lognormal**.

---

## Master summary table: 43 professions at a glance

The table below uses representative midpoint estimates at five key career stages. All amounts are gross monthly EUR. For self-employed professions, amounts represent Reinertrag/Überschuss (after business expenses, before personal tax).

| # | Profession (DE) | Profession (EN) | Type | Start | Retire | Curve | Entry €/mo | Mid-early €/mo | Mid €/mo | Peak €/mo | Late €/mo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | **HEALTHCARE** | | | | | | | | | | |
| 1 | Krankenpfleger/in | Nurse | EMPLOYEE | 22 | 62 | step_function | 4,250 | 4,820 | 5,180 | 5,400 | 5,200 |
| 2 | Pflegehelfer/in | Care aide | EMPLOYEE | 20 | 61 | step_function | 3,400 | 3,900 | 4,300 | 4,600 | 4,400 |
| 3 | Hausarzt | GP (self-empl.) | SELFEMPLOYED | 35 | 66 | gamma_lognormal | 13,500 | 19,000 | 23,000 | 24,000 | 18,000 |
| 4 | Facharzt | Specialist doctor | EMPLOYEE | 27 | 65 | concave_growth | 5,500 | 7,260 | 9,090 | 11,000 | 11,000 |
| 5 | Apotheker/in | Pharmacist | EMPLOYEE | 27 | 65 | logarithmic | 4,200 | 4,600 | 5,000 | 5,300 | 5,000 |
| 6 | Physiotherapeut/in | Physiotherapist | EMPLOYEE | 22 | 63 | near_linear | 2,500 | 3,000 | 3,300 | 3,500 | 3,300 |
| 7 | Zahnarzt/in | Dentist (self-empl.) | SELFEMPLOYED | 30 | 65 | gamma_lognormal | 11,500 | 16,000 | 18,500 | 19,000 | 14,500 |
| | **EDUCATION** | | | | | | | | | | |
| 8 | Grundschullehrer/in | Primary teacher | CIVILSERVANT | 27 | 66 | step_function | 4,334 | 5,104 | 5,458 | 5,815 | 5,815 |
| 9 | Gymnasiallehrer/in | Secondary teacher | CIVILSERVANT | 28 | 66 | step_function | 5,046 | 5,767 | 6,100 | 6,973 | 6,973 |
| 10 | Professor/in | University professor | CIVILSERVANT | 42 | 67 | step_function | 7,200 | 8,500 | 9,500 | 10,500 | 10,500 |
| 11 | Erzieher/in | Kindergarten teacher | EMPLOYEE | 22 | 67 | step_function | 4,095 | 4,637 | 5,023 | 5,420 | 5,420 |
| | **PUBLIC SECTOR** | | | | | | | | | | |
| 12 | Polizeibeamter | Police officer | CIVILSERVANT | 22 | 62 | step_function | 3,480 | 4,200 | 4,800 | 5,500 | 5,500 |
| 13 | Feuerwehrmann/frau | Firefighter | CIVILSERVANT | 23 | 60 | step_function | 3,130 | 3,600 | 3,900 | 4,450 | 4,450 |
| 14 | Briefträger | Postal worker | EMPLOYEE | 22 | 67 | step_function | 3,290 | 3,500 | 3,700 | 4,120 | 4,120 |
| 15 | Verwaltungsbeamter | Municipal clerk | CIVILSERVANT | 20 | 66 | step_function | 2,833 | 3,280 | 3,750 | 4,280 | 4,280 |
| | **CONSTRUCTION & TRADES** | | | | | | | | | | |
| 16 | Elektriker/in | Electrician | EMPLOYEE | 20 | 63 | logarithmic | 2,950 | 3,650 | 4,250 | 4,550 | 4,250 |
| 17 | Klempner/in | Plumber | EMPLOYEE | 20 | 63 | logarithmic | 2,550 | 3,150 | 3,600 | 3,900 | 3,600 |
| 18 | Tischler/in | Carpenter | EMPLOYEE | 19 | 63 | logarithmic | 2,350 | 2,950 | 3,300 | 3,400 | 3,200 |
| 19 | Maurer/in | Bricklayer | EMPLOYEE | 19 | 61 | hump_shaped | 2,950 | 3,650 | 4,100 | 4,100 | 3,300 |
| 20 | Anlagenmech. SHK | HVAC technician | EMPLOYEE | 20 | 63 | logarithmic | 3,250 | 4,000 | 4,500 | 4,800 | 4,400 |
| 21 | Maler/in | Painter/decorator | EMPLOYEE | 19 | 63 | logarithmic | 2,400 | 2,950 | 3,300 | 3,400 | 3,100 |
| | **INDUSTRY & LOGISTICS** | | | | | | | | | | |
| 22 | Fabrikarbeiter/in | Factory worker | EMPLOYEE | 20 | 63 | near_linear | 3,160 | 3,240 | 3,300 | 3,400 | 3,400 |
| 23 | Maschinenführer/in | Machine operator | EMPLOYEE | 20 | 63 | logarithmic | 3,200 | 3,600 | 3,800 | 4,100 | 4,100 |
| 24 | Lagerarbeiter/in | Warehouse worker | EMPLOYEE | 20 | 63 | logarithmic | 2,500 | 2,900 | 3,050 | 3,250 | 3,250 |
| 25 | LKW-Fahrer/in | Truck driver | EMPLOYEE | 21 | 62 | near_linear | 2,750 | 3,050 | 3,150 | 3,300 | 3,300 |
| 26 | Qualitätsprüfer/in | Quality controller | EMPLOYEE | 22 | 64 | logarithmic | 3,000 | 3,700 | 4,050 | 4,700 | 4,700 |
| | **FINANCE & LAW** | | | | | | | | | | |
| 27 | Buchhalter/in | Accountant | EMPLOYEE | 24 | 65 | concave_growth | 2,950 | 3,610 | 3,900 | 4,200 | 4,000 |
| 28 | Finanzanalyst/in | Financial analyst | EMPLOYEE | 26 | 65 | concave_growth | 4,000 | 5,500 | 6,800 | 8,000 | 7,000 |
| 29 | Rechtsanwalt/in | Lawyer (self-empl.) | SELFEMPLOYED | 29 | 66 | gamma_lognormal | 3,000 | 5,500 | 8,000 | 10,000 | 7,500 |
| 30 | Bankkaufmann/frau | Bank employee | EMPLOYEE | 21 | 65 | concave_growth | 2,850 | 3,750 | 4,500 | 6,000 | 5,500 |
| | **TECHNOLOGY** | | | | | | | | | | |
| 31 | Softwareentwickler/in | Software developer | EMPLOYEE | 25 | 65 | logarithmic | 4,100 | 5,000 | 5,600 | 6,500 | 6,000 |
| 32 | IT-Systemadmin. | IT sysadmin | EMPLOYEE | 24 | 65 | concave_growth | 3,400 | 4,200 | 4,700 | 5,400 | 5,100 |
| 33 | Datenanalyst/in | Data analyst | EMPLOYEE | 25 | 65 | logarithmic | 4,200 | 5,300 | 6,000 | 7,200 | 6,500 |
| | **SERVICES** | | | | | | | | | | |
| 34 | Koch/Köchin | Chef | EMPLOYEE | 19 | 63 | near_linear | 1,950 | 2,200 | 2,500 | 2,750 | 2,700 |
| 35 | Friseur/in | Hairdresser | EMPLOYEE | 19 | 62 | near_linear | 2,080 | 2,250 | 2,400 | 2,600 | 2,400 |
| 36 | Einzelhandelskfm. | Retail salesperson | EMPLOYEE | 20 | 64 | near_linear | 2,200 | 2,450 | 2,700 | 2,950 | 2,900 |
| 37 | Hotelrezeptionist/in | Hotel receptionist | EMPLOYEE | 21 | 64 | near_linear | 2,180 | 2,350 | 2,550 | 2,780 | 2,700 |
| 38 | Kellner/in | Restaurant server | EMPLOYEE | 19 | 62 | near_linear | 2,080 | 2,200 | 2,400 | 2,620 | 2,500 |
| | **OTHER** | | | | | | | | | | |
| 39 | Journalist/in | Journalist | EMPLOYEE | 27 | 65 | concave_growth | 3,230 | 4,000 | 4,800 | 6,000 | 5,800 |
| 40 | Architekt/in | Architect (self-empl.) | SELFEMPLOYED | 30 | 67 | gamma_lognormal | 2,800 | 4,500 | 6,200 | 9,000 | 6,500 |
| 41 | Bauingenieur/in | Civil engineer | EMPLOYEE | 25 | 65 | concave_growth | 4,000 | 4,800 | 5,500 | 7,000 | 7,500 |
| 42 | Landwirt/in | Farmer (self-empl.) | SELFEMPLOYED | 21 | 66 | gamma_lognormal | 2,200 | 3,200 | 4,000 | 5,000 | 3,500 |
| 43 | Selbst. Berater | Indep. consultant | SELFEMPLOYED | 32 | 66 | gamma_lognormal | 3,500 | 7,000 | 10,500 | 14,000 | 8,000 |

**Column definitions**: Entry = starting salary; Mid-early = ~8 years experience; Mid = ~15 years; Peak = career maximum; Late = near retirement. Type abbreviations: EMPLOYEE = EMPLOYEESALARY, CIVILSERVANT, SELFEMPLOYED = SELFEMPLOYEDINCOME.

---

## German-specific structural parameters for the ICM

These parameters are essential for converting the gross monthly income data into a complete financial simulation.

**Weihnachtsgeld and Urlaubsgeld define effective annual months of pay.** Among tariff-bound employees, **85.8%** receive Weihnachtsgeld averaging **€2,987** (2024, Destatis), while **46.8%** receive Urlaubsgeld averaging **€1,644**. Coverage drops sharply outside collective agreements: only 41% receive Weihnachtsgeld without a Tarifvertrag. In the public sector (TVöD), both are consolidated into a single **Jahressonderzahlung** paid in November. Effective annual compensation for tariff employees typically equals **12.5–13.5 monthly salaries**; for IG Metall metal/electrical industry, it reaches ~**13.7 monthly salaries** including T-ZUG and Urlaubsgeld. For non-tariff employees, assume **12.0–12.5 months**.

**Regional multipliers reflect a persistent East-West gap.** The West-East wage gap stands at **17.4%** (Destatis 2024), narrowed from 24% in 2014. Key multipliers relative to national average: Hamburg **1.12**, Baden-Württemberg **1.08**, Hessen **1.06**, Bayern **1.04**, NRW **1.00**, Schleswig-Holstein **0.93**, Sachsen **0.88**, Mecklenburg-Vorpommern **0.83**. Notably, the tariff-level gap is only 1.5% — the actual gap is driven primarily by much lower Tarifbindung in the East (42% vs. 50%).

**Social security contribution rates (2025) create a ~21% employee burden.** The employee share totals approximately **20.95%** of gross (21.55% for childless workers 23+): Krankenversicherung 8.55% (including 1.25% average Zusatzbeitrag), Rentenversicherung 9.3%, Pflegeversicherung 1.8% (+0.6% childless surcharge), Arbeitslosenversicherung 1.3%. Contribution ceilings (Beitragsbemessungsgrenzen) for 2025: **€5,512.50/month** for health/care insurance, **€8,050/month** for pension/unemployment. Civil servants pay **none** of these — only income tax.

**Income tax follows a progressive structure.** The 2025 Grundfreibetrag is **€12,096/year**; the top marginal rate of 42% begins at €68,481 taxable income; the "Reichensteuersatz" of 45% applies above €277,826. Solidaritätszuschlag (5.5% of income tax) effectively applies only to high earners — ~90% of taxpayers pay none. Kirchensteuer of 8% (Bavaria, Baden-Württemberg) or 9% (all other states) of income tax applies to registered church members (~50% of population).

**Tarifbindung is declining but remains crucial.** IAB-Betriebspanel 2024: only **49%** of employees are covered by any Tarifvertrag (down from 67% in 1996). In the public sector, coverage remains ~98%; in finance/insurance ~72%; in IT/communications only ~14%. Tariff wage growth is negotiated periodically (typically every 12–24 months), not indexed to inflation. Recent annual Tariferhöhungen: 2024: **5.5%**, 2025: **2.6%** (artificially low due to expiration of Inflationsausgleichsprämien; underlying ~4.2%). Long-term normal: ~2.5% per year.

**Minimum wage progression provides an absolute floor.** 2024: **€12.41/hr**; 2025: **€12.82/hr**; 2026: **€13.90/hr** (+8.4%); 2027: **€14.60/hr**. At 38.5 hours/week full-time, this translates to approximately **€2,140/month** in 2025, rising to **€2,320/month** in 2026. The Minijob-Grenze (dynamically linked) rises from €556 (2025) to €633 (2027).

**Pension system retirement ages vary significantly by profession.** The Regelaltersgrenze is rising to **67** for those born 1964 or later. Key exceptions: "Rente mit 63" (actually age 65 for Jahrgang 1964+) requires 45 Versicherungsjahre, with no Abschläge. Early retirement at 63 with 35 Versicherungsjahre incurs **0.3% per month Abschlag** (up to ~14.4%). Civil servants (Beamte) receive a **Beamtenpension** of up to **71.75% of final Grundgehalt** (after 40 years; formula: years × 1.79375%). Police typically retire at **60–62**, firefighters at **60** (special Altersgrenzen). Average actual retirement age in Germany is approximately **64.4 years**.

**Beamte Erfahrungsstufen follow a fixed 23-year timeline.** The 8 experience steps progress as: Stufe 1→2 (2 years) → 2→3 (3 years) → 3→4 (3 years) → 4→5 (3 years) → 5→6 (4 years) → 6→7 (4 years) → 7→8 (4 years). Familienzuschlag adds **~€154–171/month** for married Beamte (Stufe 1) plus **~€128–397/month per child**. Beamte fund health insurance via Beihilfe (50–80% of costs reimbursed by employer) plus private Krankenversicherung (PKV), costing approximately €200–400/month.

---

## Conclusion: three tiers define the German income landscape

The German profession income lifecycle data reveals a **three-tier structure** that any ICM must capture accurately. At the top, self-employed medical professionals and senior consultants peak at **€15,000–25,000/month** but face late career starts and volatile trajectories best modeled by gamma-lognormal curves. The middle tier — civil servants, engineers, tech workers, finance professionals — follows predictable concave growth or step-function curves reaching **€5,000–10,000/month**, with civil servants uniquely advantaged by the absence of ~20% social security deductions. The bottom tier — service workers, basic trades, logistics — clusters within a remarkably narrow **€2,000–3,500/month** band with near-linear trajectories barely distinguishable from minimum wage growth.

Two structural features distinguish the German ICM from its Belgian counterpart. First, the **Beamte/Angestellte split** creates fundamentally different income definitions: a Beamter at A12 Stufe 4 (€5,104 gross) has roughly equivalent disposable income to an Angestellter earning ~€6,500 gross, because Beamte pay no social security. The model must handle this asymmetry explicitly. Second, German income growth is **not indexed to inflation** — unlike Belgium's automatic indexation, German wages adjust through periodic Tarifverhandlungen, meaning real income can decline during inflationary periods (as happened in 2021–2023, when cumulative real tariff wages fell by ~5%). The model should incorporate stochastic Tariferhöhungen averaging 2.5% per year rather than deterministic indexation.

The data confidence is highest for professions governed by published tariff tables (TVöD, Besoldungsgesetz, TV-Ärzte, IG Metall ERA, Bautarifvertrag) — these provide exact EUR amounts at each step. Confidence is moderate for private-sector employed professions where WSI Lohnspiegel and BA Entgeltatlas provide robust medians. Confidence is lowest for self-employed professions (lawyers, architects, farmers, consultants) where income distributions are highly skewed and source data comes from periodic surveys with varying methodologies. For these professions, **the median may be 30–50% below the mean**, and any simulation should incorporate variance parameters.