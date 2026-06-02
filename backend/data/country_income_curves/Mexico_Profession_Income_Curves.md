# Mexican Labor Market & Income-Curve Dataset: ~50 Professions for ICM Modeling

## TL;DR
- Mexico's wage structure is anchored by a **2026 general minimum wage of MXN 9,582.47/month** (border ZLFN MXN 13,409.80) and a **national average employed-population income of ~MXN 10,920/month** (IMCO Compara Carreras 2025), with very wide formal/informal gaps — 54.4% of the employed population was informal as of March 2025.
- The best occupation-level sourced figures come from **Data México** (INEGI/ENOE-based, 1T 2025) for averages plus average age, and **IMCO Compara Carreras 2025** for degree-level entry/progression; below I provide starting/mid/peak MXN, peak age, and a curve shape for each of ~50 professions.
- Curve shapes cluster into four archetypes — **flat** (informal/low-skill), **concave/logarithmic** (professional), **step/tabulador** (public sector/unionized), and **rise-then-decline** (physically demanding trades) — with peak earnings typically at ages 45–54 across the labor force.

## Key Findings

### Minimum-wage & cost-of-living anchors
- **2026 general minimum wage:** MXN 315.04/day = **MXN 9,582.47/month**; **ZLFN (northern border) minimum:** MXN 440.87/day = **MXN 13,409.80/month** (~40% border premium). Confirmed by CONASAMI via the DOF resolution of Dec 9, 2025; the 13% general rise comprises a Monto Independiente de Recuperación (MIR) of MXN 17.01 plus a 6.5% fixation increase, and CONASAMI estimates "alrededor de 8.5 millones de trabajadores se verán beneficiados de manera directa."
- **2025 general minimum:** MXN 278.80/day = MXN 8,480.17/month; ZLFN MXN 419.88/day = MXN 12,771.35/month.
- Mexico also sets ~61 **"salarios mínimos profesionales"** by trade. 2025 daily rates include albañil/bricklayer MXN 321.63, plomero/plumber MXN 309.59, mecánico automotriz MXN 332.17, carpintero de obra negra MXN 321.63, cocinero MXN 325.71, peluquero MXN 302.14. The **press reporter (reportero) professional minimum is the highest of the 61 trades** — MXN 624.30/day in 2025, and for 2026 it tops the list per La Jornada (Dec 10 2025) citing CONASAMI's DOF resolution.

### Retirement-age norms
- **IMSS pension system:** cesantía en edad avanzada at **age 60** (with sufficient contribution weeks), vejez at **age 65**; the CONSAR/IMSS calculator allows modeled retirement ages of **60–67**. Statutory normal retirement is ~65, with early access at 60 (≥500 weeks; requirement rising under the post-1997 AFORE individual-account system).
- **De-facto reality:** formal/professional workers retire ~60–67; informal-sector and self-employed workers — **54.4% of the employed population were in informal labor (TIL1) as of March 2025**, with 17.4 million (29.1%, TOSI1) in the informal sector per INEGI's ENOE — often have no pension and work past 65 (agricultural and own-account commonly to 70+). Physically demanding trades exit earlier de facto (~55–62) from bodily wear.

### Returns to experience / wage-age parameters (modeling inputs)
- **Mincerian returns to schooling:** the global private average rate of return to a year of schooling is **9% a year** per Psacharopoulos & Patrinos (2018), "Returns to investment in education: a decennial review of the global literature" (*Education Economics* 26(5)), based on 1,120 estimates across 139 countries (their 2025 IV-based update averages 9.7%); a 1996 Psacharopoulos et al. estimate **for Mexico specifically was 7.6%**. Internal rates of return rise with level — middle school ~3.5–6.5%, high school ~6.5–8.4%, college ~11.5% (SciELO / *Latin American Journal of Economics*).
- **Heterogeneous experience premium:** experience–wage profiles are steeper and more concave for higher-education workers; low-education/informal workers have nearly **flat** profiles. Profiles are steeper in richer economies, so Mexico's are flatter than the U.S.
- Across the labor force, Data México age-band data repeatedly show **peak average earnings in the 45–54 band** (teachers, police, trades), consistent with a concave profile peaking in the late 40s/early 50s.
- **Posgrado premium:** IMCO reports a large positive percentage uplift per career; e.g., accounting +~133% with graduate degree (to ~MXN 29,031). Headline overall % unconfirmed — treat per-career.

### Public-sector / unionized step (tabulador) pay
Teachers (SEP/SNTE), IMSS/ISSSTE health workers, police, and government staff are paid on **tabuladores** with discrete steps by category + seniority (quinquenios, estímulos). Example IMSS 2025 tabulador: Pasante de Abogado MXN 5,097.96/month base; Médico MXN ~22,337–23,523. UAM enfermera tabulador MXN 13,484–14,026. SEP primary teachers start ~MXN 8,000–14,000 and exceed MXN 20,000 with seniority/plaza; a master's can add up to ~40%.

---

## Details — Profession Table

Notation: **Start** = entry gross monthly MXN; **Mid** = mid-career; **Peak** = late-career peak; ages approximate. "DM 1T2025" = Data México ENOE occupation average (includes informal, so typically *lower* than formal-only). "IMCO 2025" = degree-holder full-time figure. Reasoned estimates flagged **[est]**.

### Low-skill / informal (flat profiles)

1. **Cleaner / domestic worker** — Start age 16–20; retire 65+ (no pension, often later). Start 6,000; Mid 9,500; Peak 11,000; peak ~age 45. **Flat.** Indeed empleada doméstica ~MXN 9,529 (2025); 2026 professional minimum MXN 342.47/day general / 440.87 ZLFN; IMSS registration mandatory since 2022. Curve **[est]**.
2. **Security guard (vigilante)** — Start 18–22; retire 60–65. Start 6,000; Mid 6,650; Peak 8,500; peak 45–54. **Flat.** DM "Vigilantes y Guardias" 1T2025 avg MXN 6,650, avg age 44.8; Indeed ~MXN 8,483.
3. **Agricultural laborer (jornalero)** — Start 15–18; works to 60s–70s. Start 2,500; Mid 3,090; Peak 3,700. **Flat/low, slight late decline.** DM "Trabajadores en Actividades Agrícolas" 1T2025 avg MXN 2,750–3,090, avg age 49.1; 82–83% informal.
4. **Farmer (own-account)** — Start 18–25; works to 70+. Start 3,000; Mid 4,500; Peak 6,000 **[est]**. **Flat.** DM agrícolas/ganaderas.
5. **Fisherman (pescador)** — Start 16–20; retire ~60 (physical). Start 4,000; Mid 5,500; Peak 7,000 **[est]**. **Flat, high variance.** DM "Trabajadores en Actividades Pesqueras" 1T2025 (~75–84% informal); peak band 35–44.
6. **Waiter (mesero)** — Start 16–20; exit ~50. Start 4,500; Mid 5,700; Peak 8,000; peak 45–54. **Flat, mild concave.** DM "Meseros" 1T2025 avg MXN 5,230, avg age 30.2; QRoo MXN 10,200; men 45–54 MXN 7,960; 68% informal.
7. **Cashier (cajero)** — Start 18–22; exit ~55. Start 5,500; Mid 6,030; Peak 7,500 **[est]**; peak ~40. **Flat.** DM "Cajeros, Cobradores y Pagadores" 1T2025 avg MXN 6,030, avg age 33.6; 71% women.
8. **Retail salesperson / shopkeeper** — Start 18–22; works to 60s. Start 4,000; Mid 4,560; Peak 6,000; peak ~48. **Flat.** DM "Comerciantes en Establecimientos" 1T2025 avg MXN 4,500, avg age 47.9; broad sales group MXN 4,560, age 40.4.
9. **Hairdresser / stylist (peluquero)** — Start 17–22; works to 60s. Start 4,500; Mid 5,110; Peak 6,500 **[est]**; peak ~45. **Flat.** DM "Peluqueros, Barberos, Estilistas" 1T2025 avg MXN 5,110, avg age 37.7; ~82% informal.
10. **Call center agent** — Start 18–24; exit ~40 (high churn). Start 7,000; Mid 9,000; Peak 12,000 **[est, aggregator]**. **Flat, short ladder.**

### Mid-skill trades (rise-then-plateau / rise-then-decline)

11. **Construction laborer (albañil/peón)** — Start 16–18; de-facto exit 55–60 (physical). Start 7,000 (ayudante); Mid 12,000; Peak 17,000 (oficial); maestro de obra 18,000–30,000; peak ~40–45 then decline. **Rise-then-decline.** Cronoshare 2025; profesional minimum albañilería MXN 321.63/day.
12. **Plumber (plomero)** — Start 16–20; exit ~60. Start 6,100; Mid 8,500; Peak 11,700 (20+ yrs); peak ~50. **Rise-then-plateau.** Jobted 2026 (sin exp 6,170; 4–9 yrs 8,480; 10–20 yrs 9,990; 20+ 11,670).
13. **Electrician (electricista)** — Start 16–20; exit ~60. Start 8,000; Mid 12,000–14,000; Peak 20,000–28,000 (industrial/supervisor); peak 45–50. **Concave (steeper with certs).** Cronoshare 2025; +15–40% with DC-3/NOM certifications.
14. **Welder (soldador)** — Start 17–22; exit ~58. Start 7,000; Mid 9,470; Peak 12,000 **[est]**; peak ~45. **Rise-then-plateau.** DM "Soldadores y Oxicortadores" 1T2025 avg MXN 9,470, avg age 41; 99% men.
15. **Carpenter (carpintero)** — Start 16–20; exit ~60. Start 5,220; Mid 6,040; Peak 8,000 (furniture); construction carpenter ~15,200; peak ~50. **Flat-to-mild-rise.** DM "Carpinteros/Ebanistas" 1T2025 avg MXN 6,040, avg age 45.4.
16. **Mechanic (mecánico automotriz)** — Start 16–20; exit ~60. Start 6,920; Mid 9,000; Peak 11,420 (independent higher); peak ~45. **Rise-then-plateau.** Aggregators; profesional minimum MXN 332.17/day.
17. **Factory operator (operador de maquinaria industrial)** — Start 18–22; exit ~58. Start 5,500; Mid 6,820; Peak 8,500 **[est]**; peak ~45. **Flat-to-mild-rise / step in unionized plants.** DM "Operadores de Instalaciones y Maquinaria Industrial" 1T2025 avg MXN 6,820, avg age 38; 13% informal.
18. **Miner (minero)** — Start 18–25; exit ~55 (physical/early). Start 8,000; Mid 11,500; Peak 16,300 (metallic); peak ~45. **Rise-then-plateau, early exit.** DM Minería sector 1T2025 avg MXN 11,500; metallic-mining industry MXN 16,300.
19. **Truck driver / cargo (chofer de carga)** — Start 21–25; exit ~60. Start 6,000; Mid 7,760; Peak 10,000 **[est]**; peak 35–44. **Rise-then-plateau.** DM "Conductores de Camiones... de Carga" 1T2025 avg MXN 7,760, avg age 41.
20. **Bus driver (chofer de pasajeros)** — Start 21–25; exit ~60. Start 6,500; Mid 7,400; Peak 9,500 **[est]**; peak ~45. **Flat-to-mild-rise.** DM "Conductores de Autobuses...Pasajeros" 3T2024 avg ~MXN 7,400, avg age 44.9.
21. **Taxi / Uber driver** — Start 22–30; works to 65 (own-account). Start 6,000; Mid 7,150; Peak 9,000 **[est]**. **Flat.** DM "Conductores de Transporte Terrestre con Motor" 1T2025 avg MXN 7,150, avg age 41.6; 59% informal.

### Health / care

22. **Registered nurse / licenciatura (enfermera general)** — Start 22–24; exit 60–65 (tabulador). Start 8,000; Mid 13,500; Peak 19,000+; peak 45–54. **Step/tabulador (public) + concave (private).** DM "Médicos, Enfermeras y otros Especialistas" 1T2025 avg MXN 9,480, avg age 41.5; UAM tabulador MXN 13,484–14,026; net ~MXN 13,500.
23. **Nurse technician (enfermera técnica)** — Start 20–22; exit ~60. Start 6,500; Mid 7,090; Peak 9,200; peak 45–54. **Step/flat.** DM "Enfermeras y Técnicos en Medicina" 1T2025 avg MXN 7,090, avg age 40.8.
24. **Doctor / general physician (médico general)** — Start 25–27 (post-internship/social service); exit 65–70. Start 12,000; Mid 18,000; Peak 30,000+ (public A) / much higher private; peak ~50. **Concave.** DM "Médicos Generales y Especialistas" 1T2025 avg MXN 8,910 (incl. informal; low), avg age 41; Indeed médico general MXN 15,005; IMSS tabulador Médico ~22,337; IMCO recién egresado MXN 25,732.
25. **Specialist physician (médico especialista)** — Start 29–32 (post-residency); exit 67–70. Start 25,000; Mid 45,000; Peak 60,000–100,000+ (private); peak 50–55. **Concave, steep.** AMIR (public MXN 32,000–50,000); IMCO specialty medicine MXN 43,587.
26. **Dentist (dentista)** — Start 23–25; exit ~65. Start 9,000; Mid 15,000; Peak 21,800+; peak ~45. **Concave.** DM Consultorios Dentales 1T2025 avg MXN 8,350, age 40.8; IMCO Estomatología/Odontología MXN 21,804.
27. **Pharmacist (químico farmacéutico)** — Start 23–25; exit ~62. Start 6,500; Mid 8,400; Peak 12,000 **[est]**; peak ~42. **Mild concave.** DM "Químicos Farmacéuticos" 3T2024 avg MXN 8,400, age 38.6 (pharmacy-counter clerk ≈ MXN 6,000, distinct flat low-skill).
28. **Veterinarian (veterinario)** — Start 23–25; exit ~63. Start 12,000–14,500; Mid 15,000–19,000; Peak 22,000–26,000; peak ~45. **Concave.** DM "Veterinarios y Zootecnistas" 1T2025 avg MXN 7,780 (incl. informal); Cronoshare net ~MXN 17,500.
29. **Social worker (trabajador social)** — Start 22–24; exit ~62. Start 5,000; Mid 5,970; Peak 8,000 **[est]**; peak ~48. **Step/flat (public).** DM "Especialistas en Trabajo Social" 1T2025 avg MXN 5,970.

### Education / public sector (step / tabulador)

30. **Primary school teacher (maestro de primaria)** — Start 22–24; exit ~63 (or 28–30 yrs service). Start 8,000–14,000 (SEP); Mid 15,000; Peak 20,000+ / +40% with master's; peak 45–54. **Step/tabulador.** DM "Profesores de Enseñanza Primaria" 1T2025 avg MXN 7,020 (incl. private/part-time), age 41.3; men 55–64 MXN 9,470.
31. **Preschool teacher (educadora)** — Start 22–24; exit ~63. Start 7,500; Mid 9,000; Peak 12,000; peak 45–54. **Step.** DM "Enseñanza Preescolar" 1T2025 avg MXN 6,430, age 38.5.
32. **Secondary teacher** — Start 23–25; exit ~63. Start 9,000; Mid 12,000; Peak 18,000; peak 45–54. **Step.** DM nivel básico/secundaria 1T2025 avg ~MXN 8,230.
33. **University professor** — Start 27–32; exit 65–70. Start 9,000; Mid 12,000; Peak 19,800 (CDMX); peak ~47–50. **Step + concave (SNI bonuses).** DM "Profesores Universitarios y de Enseñanza Superior" 1T2025 avg MXN 10,500, avg age 46.9; men MXN 12,200.

### Professional / high-skill (concave/logarithmic)

34. **Accountant (contador)** — Start 22–24; exit ~63. Start 9,000; Mid 13,357; Peak 25,000+ (own practice far higher); peak 45–50. **Concave.** DM "Contadores y Auditores" 1T2025 avg MXN 8,120; broad finance group MXN 8,870, age 40.9; Observatorio/IMCO avg MXN 13,357; posgrado MXN 29,031 (+133%).
35. **Lawyer (abogado)** — Start 23–25; exit 65+. Start 8,000; Mid 14,424; Peak 18,400 (DM men 35–44) / 16,600 CDMX, far higher in elite firms; peak ~45. **Concave.** DM "Abogados" 1T2025 avg MXN 8,130, avg age 40.4; IMCO Derecho recién egresado MXN 23,991.
36. **Civil engineer (ingeniero civil)** — Start 23–25; exit ~63. Start 15,000–25,000 (gross junior); Mid 25,000–40,000; Peak 45,000–70,000+ (director 70,000–120,000); peak 45–50. **Concave.** Cronoshare 2025; DM occupation avg MXN 9,300 (incl. all); IMCO Ing. Civil MXN 25,259.
37. **Architect (arquitecto)** — Start 23–25; exit ~63. Start 19,770 (<30 yrs); Mid 23,740 (>30); Peak 32,100 (top sectors); peak ~45. **Concave.** UNIR/Glassdoor; IMCO Arquitectura MXN 24,834.
38. **Software developer** — Start 22–24; exit ~60. Start 15,000–25,000; Mid 25,000–40,000; Peak 50,000+ (senior) / dollar-remote higher; peak ~40. **Steep concave, early plateau.** DM "Desarrolladores y Analistas de Software" 1T2025 avg MXN 8,410 (incl. all), avg age 37.4; Indeed MXN 16,517; IMCO TIC MXN 25,761.
39. **Data analyst** — Start 22–25; exit ~60. Start 19,000–35,000; Mid 28,000–55,000; Peak 90,000 (senior); peak ~40. **Steep concave.** Glassdoor avg MXN 19,367; TripleTen junior 35,000 / mid 55,000 / senior 90,000.
40. **Graphic designer** — Start 21–24; exit ~60. Start 8,000; Mid 12,000; Peak 18,000 **[est, aggregator]**; peak ~40. **Mild concave.**
41. **HR manager (gerente de RRHH)** — Start 30–35 (after analyst years); exit ~63. Start 18,000; Mid 30,000; Peak 50,000+ **[est]**; peak ~48. **Concave.** DM "Directores y Gerentes en Admin/RRHH/Mercadotecnia" 1T2025 avg MXN 12,500, avg age 43.8 (includes mid-level; seniors higher).
42. **Marketing manager** — Start 30–35; exit ~63. Start 18,000; Mid 30,000; Peak 55,000+ **[est]**; peak ~48. **Concave.** Same DM director group MXN 12,500, age 43.8.
43. **Journalist (periodista)** — Start 22–25; exit ~62. Start 7,000; Mid 8,060; Peak 12,000 (DM) / 20,596 (IMCO degree); peak ~45. **Mild concave/flat.** DM "Periodistas y Redactores" 1T2025 avg MXN 8,060, avg age 41.3; IMCO Comunicación MXN 20,596.
44. **Pilot (piloto aviador)** — Start 23–28; exit 60–65 (regulatory). Start 40,000 **[est, regional]**; Mid 53,000–83,000 (Aeroméxico base+bonus); Peak 105,000 (Mexicana captain); peak ~50. **Step (seniority/hours) + concave.** Glassdoor avg MXN 43,333; DM pilots 3T2024 avg MXN 9,070 (incl. trainees, low).
45. **Flight attendant (sobrecargo)** — Start 20–24; exit 50–55. Start 12,000; Mid 18,000–23,000; Peak 56,000 (Mexicana); peak ~40. **Step/concave.** DM "Azafatas y Sobrecargos" 1T2025 avg MXN 9,050 (volatile small sample), avg age 32.1; Glassdoor avg MXN 23,000.
46. **Real estate agent (agente inmobiliario)** — Start 25–30; works to 65 (commission/own-account). Start 6,000; Mid 7,410; Peak 11,000+ (commission variance huge); peak ~50. **Flat-to-mild-rise, high variance.** DM "Agentes de Bienes Raíces" 1T2025 avg MXN 7,410, avg age 46.2.
47. **Police officer (policía)** — Start 20–25; exit 55–60. Start 6,000; Mid 6,620; Peak 14,400 (Nuevo León) / national avg low; peak 45–54. **Step/flat (varies by state).** DM "Policías y Agentes de Tránsito" 1T2025 avg MXN 6,620, avg age 40.5; NL MXN 14,400, Sinaloa MXN 14,200.
48. **Chef / cook (cocinero)** — Start 18–22; exit ~58. Start 6,000; Mid 7,110; Peak 10,000 (chef/specialized higher); peak ~45. **Mild concave.** DM "Cocineros" 1T2025 avg MXN 7,110, avg age 39.4; profesional minimum MXN 325.71/day.
49. **Small business owner / shopkeeper (comerciante cuenta propia)** — Start 25–35; works to 65+. Start 6,000; Mid 10,000; Peak 15,000+ **[est, very high variance]**. **Flat-to-rising, idiosyncratic.** DM comerciantes (employees) MXN 4,500, age 47.9; owners higher/variable.
50. **University-track engineer/technician generalist (profesionista promedio)** — Reference: DM "Profesionistas y Técnicos" 1T2025 avg MXN 7,520, avg age 40.1; peak band 45–54 — useful as the all-professional baseline for the model.

## Recommendations
- **Use Data México (ENOE 1T2025) as the backbone** for occupation averages and average ages — the authoritative INEGI-based source providing per-occupation average age (a direct input for starting + peak age). Use **IMCO Compara Carreras 2025** for **degree-requiring professions' entry salaries** (it excludes informal/part-time, better reflecting formal career-track starting pay).
- **Model curve shapes by archetype:** (1) informal/low-skill → **flat** (~0–1%/yr real growth); (2) professional → **concave/logarithmic** (front-load growth, peak ~age 50, ~3–5%/yr early then flattening); (3) public sector/teaching/health/police → **step/tabulador** (discrete quinquenio jumps every 5 yrs); (4) physically demanding trades → **rise-then-decline** (peak ~40–45, then decline + early exit).
- **Anchor entry wages to the minimum wage** for low-skill roles (most informal jobs cluster at 1–2 minimum wages); use ZLFN +40% as a regional toggle.
- **Thresholds that change the model:** if modeling formal-sector only, shift averages up materially (formal-sector average ~MXN 14,000+ vs whole-population ~MXN 6,000–10,920); re-anchor on each new ENOE quarter or the annual minimum-wage indexation.
- **Next data step:** for the ~6 occupations flagged **[est]** (call center agent, graphic designer, HR/marketing manager seniors, small-business owner, plus the pilot regional entry wage), pull the specific Data México occupation pages and IMCO career pages to replace estimates with sourced figures.

## Caveats
- **Data México occupation averages include informal and part-time workers**, systematically understating formal career-track pay (e.g., doctors show MXN 8,910 vs MXN 22,000+ in the IMSS tabulador, and software MXN 8,410 vs MXN 25,761 IMCO entry). I report both where available, labeled.
- **Small-sample volatility:** flight attendants, pharmacy technicians, and director categories swing sharply quarter-to-quarter and are flagged "baja precisión estadística" by Data México.
- Several **curve shapes and peak ages are reasoned estimates**, not directly measured longitudinal profiles — Mexico lacks public per-occupation panel wage-age curves, so shape is inferred from cross-sectional age-band data plus the Mincer literature.
- Figures are **nominal MXN**, mostly 1T 2025 reference (some 3T 2024); minimum-wage figures are 2025 and 2026. Adjust for inflation before combining across years.
- Salary aggregators (Indeed, Glassdoor, Cronoshare, Jobted) are used cautiously as cross-checks for trades/private-sector roles where ENOE detail is thin; they reflect self-reported/posted wages and may overstate.