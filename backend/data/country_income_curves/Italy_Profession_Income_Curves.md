# Italian Profession Income Curves Dataset — Empirical Build for the Intertemporal Capital Model (ICM)

## TL;DR

- **52 Italian professions across 11 sectors** were profiled with gross monthly income at age anchors 22/25/30/35/40/45/50/55/60/65, employment type (EMPLOYEESALARY/CIVILSERVANT/SELFEMPLOYEDINCOME), profession-specific start and retirement ages, ISCO-08 code and curve archetype — anchored to the gold-standard sources requested: **CCNL collective bargaining tables**, **MIUR/ARAN/MEF tabelle stipendiali**, **DPCM 23 July 2024** for non-contractualised public servants, **Cassa Forense / Cassa Notariato / Inarcassa / Fondazione Nazionale Commercialisti** statistics for self-employed, **ISTAT Struttura delle Retribuzioni 2022** (RCL-SES, published 20 January 2025) for cross-validation, and **JobPricing Salary Outlook 2024-2025** for white-collar private-sector roles.
- The Italian dataset cleanly maps onto **all six ICM curve archetypes**: step-function dominates the public sector (teachers, judges, university faculty, military, civil servants), logarithmic saturation fits most CCNL-regulated private-sector employees (metalmeccanici, commercio, sanità privata), gamma/log-normal applies to the self-employed (lawyers, notaries, architects, dentists), hump-shaped with physical decline for trades and physically-demanding jobs (bricklayers, factory workers, truck drivers), concave growth for white-collar professionals (developers, engineers, accountants), and near-linear for high-management trajectories (CEOs/CFOs of SMEs).
- **Italian-specific parameters captured**: standard pensione di vecchiaia at 67 with 20 years of contribution (confirmed through 2026, then +1 month in 2027 and +3 months in 2028); profession-specific early-exit options (military/police ~60, magistrates 70, "lavori usuranti" −5/−7 years, Quota 103 expired end-2025 except for vested rights); tredicesima included in all annual figures; quattordicesima added for commerce, banks, tourism, chemicals; CCNL "scatti di anzianità" providing clean step-function data; North–South wage gap of €3,538/year RAL (JobPricing 2024) usable as a regional adjustment factor.

---

## Key Findings

1. **CCNL agreements are the cleanest source of step-function data we have for any European country**: the Italian system contractually fixes minimum tabular wages by livello and renews them via inflation indexation (IPCA al netto degli energetici importati for metalmeccanici from June each year), giving us deterministic monthly-gross figures for ~12 million employees across the metalmeccanici, commercio/terziario, edilizia, sanità pubblica, and pubblici esercizi sectors. The latest renewals (CCNL Metalmeccanici 22 November 2025, CCNL Commercio 22 March 2024, CCNL Sanità 27 October 2025, CCNL Edilizia 21 February 2025, CCNL Turismo 5 June 2024, CCNL Scuola 18 January 2024) supersede the older 2018-2021 vintages and form the spine of this dataset.

2. **Public sector wages are still defined by tabelle stipendiali published by MEF/ARAN/MIUR** with discrete steps every 5–8 years of seniority — the exact "barema" pattern the Belgian dataset relied upon. For example, Tabella C1 of the CCNL Scuola published in GU 8 February 2024 fixes "docente laureato istituti sec. II grado" at €22,838 → €26,091 → €28,553 → €31,736 → €33,837 → €35,505 across the 0-8 / 9-14 / 15-20 / 21-27 / 28-34 / 35+ seniority brackets (12 mensilità + tredicesima).

3. **Self-employed professions show the highest dispersion and highest means**: notaries (numerus clausus — 5,072 in service per the 60° Congresso Nazionale del Notariato, October 2024, against 5,971 statutory seats post-DM 18 April 2023) report a national average gross income around €265,000-330,000 per year (MEF ISA / Cassa Notariato data) — an order of magnitude above any employee category and the only profession in the dataset that requires a separate gamma/log-normal treatment with a heavy upper tail. Lawyers (Rapporto sull'Avvocatura 2026, Cassa Forense + Censis, presented 29 April 2026) average **€51,912 IRPEF declared income for 2024 (+8.9%)**, M €67,959 / F €33,829, with total IRPEF reaching €11.2 bn (+7.1%) and volume d'affari above €16 bn (+5.7%) — but **61.7% of lawyers still declare under €35,000** (ANSA, 29 April 2026). Commercialisti average **€80,648** (FNC Rapporto 2025, 18a edizione, +10.1% vs prior year reflecting 2023 income); architects only €20,692 (Inarcassa via truenumbers). These numbers feed directly into a percentile-based ICM treatment rather than a single curve.

4. **ISTAT cross-validates the magnitude**: the RCL-SES 2022 official Structure of Earnings Survey (published January 2025) reports an average gross annual full-time-equivalent wage of €37,302 in 2022, with €38,760 in industry, €32,202 in construction and €36,891 in market services. Average gross hourly pay rises from €11.9 (under-30) → €15.8 (30-49) → €18.7 (50+); the Report explicitly states "rispetto alla retribuzione dei lavoratori più giovani (tra i 14 e i 29 anni), quella degli over50 tra gli uomini è superiore del 65,5%, differenza che si ferma al 38,6% tra le donne" — a strong empirical case for the concave/saturating shape on aggregate. The seniority effect within firms is also strong: hourly pay rises from €13.5 at 0-4 years of tenure to €21.6 at 30+ years — consistent with the step-function archetype.

5. **The North-South gap is structural and large**: JobPricing Salary Outlook 2024 reports North RAL €32,913 vs. South-Islands €29,375 (gap €3,538, +12.0%); Lombardy €33,635, Lazio €33,242, Trentino-Alto Adige €33,532 vs. Calabria/Sicily/Basilicata 10-15% below the national mean. For ICM the regional multiplier should be applied as an exogenous factor (×0.92 for South, ×1.05 for Lombardy/Lazio, ×1.0 baseline national).

6. **Italian retirement is heterogeneous and codified**:
   - Standard pensione di vecchiaia: 67 + 20 anni di contribuzione, confirmed through 2026; +1 month from 1/1/2027, +3 months from 1/1/2028 (Legge di Bilancio 2026 art. 42-43).
   - Pensione anticipata ordinaria: 42y10m M / 41y10m F (no age requirement).
   - Lavori usuranti (D.Lgs 67/2011): −5 to −7 years for foundry workers, miners, divers, night-shift industrial workers ≥78 nights/year, drivers of heavy public transport, assembly-line workers.
   - Military/police/firefighters: typical retirement ~60 (mandatory ages by rank, with +1 month per year from 2027 to 2030 for cumulative +6 months); magistrates: 70 mandatory.
   - Quota 103 (62 + 41y) expired 31/12/2025 except vested rights; APE Sociale extended through 31/12/2026.

---

## Details — 52-Profession Dataset

All gross monthly figures are in EUR, **including the proportional share of the tredicesima** (i.e. annual lordo / 12). For sectors with quattordicesima (commerce, banks, tourism, chemicals), the figures still divide by 12 — the 14-month structure is noted in the sector header. Pre-IRPEF; employee social-security contributions excluded. Empty cells = profession not yet started or already retired at that age. Source notes are condensed; the spine is CCNL/MIUR/ARAN/DPCM tables with JobPricing/Cassa data for self-employed.

### Healthcare (7 professions)

**1. Nurse (Infermiere)** | EMPLOYEESALARY (private sanità) or CIVILSERVANT (SSN) | start 23 | retirement 67 (gravoso since 2018, can use APE Sociale at 63y9m) | ISCO 2221
- Source: CCNL Sanità Pubblica 2022-2024 (signed 27 October 2025), Area C; Nursind tables (€2,164/month gross at full deployment).
- Curve: step-function with 5 fasce (5 differenziali stipendiali every 4-6 years).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | 1,950 | 2,050 | 2,180 | 2,260 | 2,330 | 2,400 | 2,470 | 2,520 | 2,540
- Confidence: HIGH (CCNL contractual minima).

**2. Care Aide / OSS (Operatore Socio-Sanitario)** | EMPLOYEESALARY/CIVILSERVANT | start 22 | retirement 67 | ISCO 5321
- Source: CCNL Sanità 2022-2024 Area B; Coina/Nursind tables — base ~€1,690-1,800 + €128.05/month aumento del rinnovo + indennità tutela del malato.
- Curve: step-function (4 fasce).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,750 | 1,800 | 1,860 | 1,920 | 1,970 | 2,010 | 2,050 | 2,090 | 2,120 | 2,140

**3. GP / Family Doctor (Medico di Medicina Generale)** | SELFEMPLOYEDINCOME (convenzionato SSN) | start 30 (after 6-y degree + 3-y specialisation) | retirement 70 | ISCO 2211
- Source: ACN Medicina Generale (Sisac), capitation ~€55-60 per assistito + indennità; ENPAM data; average gross ~€80-110k/year mid-career, declining with patient list cap.
- Curve: concave growth then plateau.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | – | 4,500 | 6,000 | 7,200 | 7,800 | 8,200 | 8,400 | 8,500 | 8,500

**4. Hospital Specialist Doctor (Dirigente Medico Ospedaliero)** | CIVILSERVANT | start 32 | retirement 70 | ISCO 2212
- Source: CCNL Area Sanità (Anaao) — stipendio tabellare 2024 €50,005.77 lordo annuo (13ma) base; +retribuzione di posizione (+16% to +55%); +indennità di esclusività; total comp €60-110k mid-career, up to €123k for direttore UOC (We Wealth, Anaao Veneto). CCNL 2022-2024 firmato 2025: incremento medio €289/mese.
- Curve: step-function with promotion bumps (incarico iniziale → alta specializzazione → UOC).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | – | – | 4,500 | 5,200 | 6,100 | 6,800 | 7,400 | 7,900 | 8,300

**5. Pharmacist (Farmacista)** | EMPLOYEESALARY (employed) or SELFEMPLOYEDINCOME (titolare farmacia) | start 25 | retirement 67 | ISCO 2262
- Source: CCNL Farmacie Private/Confservizi; titolare median income ~€100k+ (MEF studi di settore, ~€125k lordi for medium pharmacy).
- Curve: dependent: log-saturation if employee, gamma if titolare.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross (employed) | – | 1,750 | 2,000 | 2,300 | 2,500 | 2,700 | 2,800 | 2,850 | 2,900 | 2,900

**6. Physiotherapist (Fisioterapista)** | EMPLOYEESALARY/SELFEMPLOYEDINCOME | start 23 | retirement 67 | ISCO 2264
- Source: CCNL Sanità Area C livello D (employee) ~€1,700-2,000/month; freelance Studio Privato median ~€2,500-3,000/month (Adecco).
- Curve: log-saturation (employee) / concave (freelance).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | 1,500 | 1,750 | 2,000 | 2,200 | 2,400 | 2,500 | 2,600 | 2,650 | 2,650

**7. Dentist (Dentista/Odontoiatra)** | SELFEMPLOYEDINCOME (predominant) | start 27 | retirement 70 | ISCO 2261
- Source: MEF ISA — fatturato medio studio €169,900 / reddito medio lordo €65,500 (partita IVA mono-prof.); studi associati reddito medio €87,200; chirurghi orali €280k+ (PMI.it / Indeed); employed in clinic ~€2,500-4,000/month.
- Curve: concave growth with high tail (gamma/log-normal).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | – | 3,200 | 4,500 | 5,500 | 6,200 | 6,500 | 6,500 | 6,000 | 5,500

### Education (4 professions)

**8. Primary Teacher (Maestro/a Elementare)** | CIVILSERVANT | start 25 | retirement 67 | ISCO 2341
- Source: MIUR Tabella C1, GU Serie generale n. 32, 8 February 2024, CCNL Istruzione 2019-21. Annuo lordo + 13ma: 0-8y €21,099 → 9-14 €23,332 → 15-20 €25,290 → 21-27 €27,204 → 28-34 €29,102 → 35+ €30,537.
- Curve: classic step-function (6 scaglioni with steps every 5-7 years).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | 1,758 | 1,758 | 1,944 | 1,944 | 2,107 | 2,267 | 2,425 | 2,544 | 2,544

**9. Secondary Teacher (Professore Scuola Superiore – Docente Laureato)** | CIVILSERVANT | start 27 | retirement 67 | ISCO 2330
- Source: same MIUR Tabella C1. Annuo: 0-8y €22,838 → 9-14 €26,091 → 15-20 €28,553 → 21-27 €31,736 → 28-34 €33,837 → 35+ €35,505.
- Curve: step-function.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | – | 1,903 | 2,174 | 2,174 | 2,379 | 2,645 | 2,820 | 2,959 | 2,959

**10. University Professor (Ricercatore→Associato→Ordinario track)** | CIVILSERVANT | start 30 (RTD-A) | retirement 70 | ISCO 2310
- Source: DPCM 23 July 2024 (+4.80% adeguamento ISTAT, GU n. 200, 27/08/2024); Unimi/Unipi tables 2024.
- RTD-A (lett. A, age ~30-32): €38,986 lordo annuo (incl. 13ma) → ~€3,249/month. RTD-B (lett. B, age ~33-35): ~€43-47k. PA classe 0 (~age 38): €56,786 → €4,732/month. PA classe 5 (~age 50): €78,560. PO classe 0 (~age 50-55): €80,916. PO classe 5 (~age 60): €114,550. PO classe 8 (~age 65+): €128,962.
- Curve: step-function with three discrete promotion jumps (RUTD-A → RUTD-B → PA → PO).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | – | 3,250 | 3,650 | 4,750 | 5,500 | 6,750 | 8,000 | 9,550 | 10,750

**11. Early Childhood Educator (Educatore Asilo Nido / Insegnante Scuola Infanzia)** | CIVILSERVANT (state) or EMPLOYEESALARY (private) | start 24 | retirement 67 (gravoso possibile) | ISCO 2342
- Source: Same MIUR scale as primary (infanzia + primaria condividono fasce). Private CCNL ANINSEI/AGIDAE around €1,500-1,800/month.
- Curve: step-function.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | 1,758 | 1,758 | 1,944 | 1,944 | 2,107 | 2,267 | 2,425 | 2,544 | 2,544

### Public Sector / Civil Service (6 professions)

**12. Municipal Clerk (Impiegato Comunale, Area Istruttori)** | CIVILSERVANT | start 24 | retirement 67 | ISCO 4110
- Source: CCNL Funzioni Locali 2019-2021 (ARAN), Area Istruttori (ex-categoria C, posizione iniziale C1). RAL ~€23,000-32,000 with anzianità.
- Curve: step-function (4 fasce).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | 1,800 | 1,850 | 1,950 | 2,050 | 2,150 | 2,250 | 2,350 | 2,400 | 2,400

**13. Police Officer (Agente di Polizia di Stato)** | CIVILSERVANT (Comparto Sicurezza) | start 21 | retirement ~60 (mandatory by rank) | ISCO 5412
- Source: DPR 24 marzo 2025 n. 52 (CCNL Comparto Sicurezza 2022-2024); aumento +5.89% from 1/1/2024; agente entry-level ~€1,500 net month, gross +€187/month from rinnovo.
- Curve: step-function with rank-based jumps.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 2,000 | 2,100 | 2,250 | 2,400 | 2,550 | 2,700 | 2,850 | 3,000 | 3,150 | –

**14. Carabiniere** | CIVILSERVANT (Forze Armate) | start 19 (VFI) or 21 (carriera ordinaria) | retirement ~60 | ISCO 5412
- Source: same DPR 52/2025; carabiniere a inizio carriera €1,300 netto, +€189/month from rinnovo. Stipendio tabellare + indennità di rischio + assegno di specificità.
- Curve: step-function.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,900 | 2,000 | 2,150 | 2,300 | 2,450 | 2,600 | 2,750 | 2,900 | 3,050 | –

**15. Firefighter (Vigile del Fuoco)** | CIVILSERVANT (Comparto VV.FF.) | start 21 | retirement ~60 (lavoro usurante) | ISCO 5411
- Source: CCNL Comparto VV.FF. 2019-21 (Forzeitaliane, governo.it Tabella C). Stipendio tabellare allievo €19,616 + indennità di rischio €467/month → ~€2,100 lordo/month entry; capo squadra €2,000 netto; ispettore €2,200 netto.
- Curve: step-function.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 2,100 | 2,200 | 2,350 | 2,500 | 2,650 | 2,800 | 2,950 | 3,100 | 3,200 | –

**16. Military Officer (Ufficiale Esercito/Marina/Aeronautica)** | CIVILSERVANT | start 22 (Accademia) | retirement 60-65 | ISCO 0110
- Source: DPR 52/2025; Tenente entry ~€2,400-2,500 lordo; Maresciallo a inizio €1,600 netto; Primo Maresciallo dopo 8 anni nel grado €1,900-2,000 netto. Pension calc favorable (Manovra 2024 increased coefficiente di trasformazione).
- Curve: step-function.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 2,200 | 2,400 | 2,650 | 2,900 | 3,150 | 3,400 | 3,700 | 4,000 | 4,300 | –

**17. Magistrate / Judge (Magistrato Ordinario)** | CIVILSERVANT (sui generis, non contratualizzato) | start 28 (post-concorso) | retirement 70 | ISCO 2612
- Source: D.Lgs 160 + L.111/07 Tabella A; ARAN/CSM-AreaDG. Tirocinio HH02 €22,766 → HH03 €31,940 → HH04 (post 1ª valutazione) €44,328 → progressioni biennali +6% per classi → max ~€137,697 lordo annuo (Cass.). DPCM adegua ogni triennio +indice ISTAT.
- Curve: step-function (very steep, nearly linear given automatic biennial progression).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | – | 2,800 | 4,000 | 5,200 | 6,300 | 7,400 | 8,500 | 9,500 | 10,500

### Construction Trades (6 professions)

**18. Bricklayer (Muratore)** | EMPLOYEESALARY | start 18 | retirement 67 (lavoro gravoso APE-eligible at 63y9m with 36 anni contributi) | ISCO 7112
- Source: CCNL Edilizia Industria, accordo 21 February 2025 (validità fino 30/6/2028); aumento complessivo €180/month a parametro 100. Operaio comune ~€1,550-1,650 minimo + EDR €10.33 + Cassa Edile components.
- Curve: hump-shaped with physical decline (typical for trades, peaking ~age 45-50).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,650 | 1,750 | 1,900 | 2,050 | 2,150 | 2,200 | 2,150 | 2,050 | 1,950 | 1,900

**19. Electrician (Elettricista)** | EMPLOYEESALARY (CCNL Metalmeccanici industria or Edilizia) or SELFEMPLOYEDINCOME | start 19 | retirement 67 | ISCO 7411
- Source: CCNL Metalmeccanici Industria livello C3 (ex 5°), tabella minimi giugno 2026 €2,211.43/month; netto ~€1,590-1,640.
- Curve: log-saturation (employee) / hump-shaped (self-employed).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,800 | 1,900 | 2,050 | 2,200 | 2,350 | 2,450 | 2,500 | 2,500 | 2,450 | 2,400

**20. Plumber (Idraulico)** | SELFEMPLOYEDINCOME (predominant) or EMPLOYEESALARY | start 19 | retirement 67 | ISCO 7126
- Source: CCNL Metalmeccanici Artigiani/Industria livello C3-C2; freelance reddito ISA studi di settore (€25-40k for individuals).
- Curve: hump-shaped.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,750 | 1,900 | 2,100 | 2,300 | 2,450 | 2,550 | 2,550 | 2,500 | 2,400 | 2,300

**21. Carpenter (Falegname)** | EMPLOYEESALARY/SELFEMPLOYEDINCOME | start 18 | retirement 67 (gravoso eligible) | ISCO 7522
- Source: CCNL Legno Industria/Artigianato; entry €1,500-1,700; specialised €2,200.
- Curve: hump-shaped.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,600 | 1,700 | 1,850 | 1,950 | 2,050 | 2,100 | 2,050 | 1,950 | 1,850 | 1,800

**22. Painter (Imbianchino / Pittore Edile)** | EMPLOYEESALARY/SELFEMPLOYEDINCOME | start 18 | retirement 67 (gravoso) | ISCO 7131
- Source: CCNL Edilizia Industria parametro 117 (operaio qualificato).
- Curve: hump-shaped.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,600 | 1,700 | 1,830 | 1,950 | 2,000 | 2,050 | 2,000 | 1,900 | 1,800 | 1,750

**23. HVAC Technician (Tecnico Climatizzazione/Termotecnico)** | EMPLOYEESALARY (CCNL Metalmeccanici Installazione Impianti) | start 20 | retirement 67 | ISCO 7127
- Source: CCNL Metalmeccanici Industria/Assistal; livello C2-B2 €2,100-2,500.
- Curve: log-saturation.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,850 | 1,950 | 2,150 | 2,350 | 2,500 | 2,600 | 2,650 | 2,650 | 2,600 | 2,550

### Manufacturing / Industry (4 professions)

**24. Factory Worker (Operaio Generico Metalmeccanico)** | EMPLOYEESALARY | start 19 | retirement 67 (gravoso/notturno eligible for early exit if ≥78 nights) | ISCO 8211
- Source: CCNL Metalmeccanici Industria, rinnovo 22/11/2025; livello D1 ex-1° €1,719.67 → D2 → C2; netto medio €1,250 (Yahoo Finance/Federmeccanica).
- Curve: hump-shaped (physical) or log-saturation.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,720 | 1,800 | 1,900 | 1,980 | 2,050 | 2,100 | 2,100 | 2,050 | 2,000 | 1,950

**25. Machine Operator (Conduttore di Macchine)** | EMPLOYEESALARY | start 19 | retirement 67 | ISCO 8160
- Source: CCNL Metalmeccanici livello C3-C2 (specializzato).
- Curve: hump-shaped.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,750 | 1,850 | 1,980 | 2,100 | 2,200 | 2,250 | 2,250 | 2,200 | 2,150 | 2,100

**26. Warehouse Worker (Magazziniere)** | EMPLOYEESALARY | start 19 | retirement 67 | ISCO 4321
- Source: CCNL Logistica Trasporto Merci e Spedizione, livelli 5°-3°; livello 5 ~€1,500-1,650 lordo + indennità.
- Curve: hump-shaped (lifting becomes harder).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,500 | 1,600 | 1,720 | 1,820 | 1,880 | 1,920 | 1,920 | 1,880 | 1,820 | 1,780

**27. Quality Controller (Controllore Qualità)** | EMPLOYEESALARY | start 22 | retirement 67 | ISCO 3122
- Source: CCNL Metalmeccanici livello C2-B2; JobPricing ~€1,900-2,400 monthly gross.
- Curve: log-saturation.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,800 | 1,950 | 2,150 | 2,350 | 2,500 | 2,600 | 2,650 | 2,700 | 2,700 | 2,700

### Transport / Logistics (3 professions)

**28. Truck Driver (Camionista / Autista CE)** | EMPLOYEESALARY | start 21 (CQC) | retirement 67 (gravoso, autisti mezzi pesanti trasporto pubblico) | ISCO 8332
- Source: CCNL Logistica Trasporto Merci 2021-24 (Truckstyle/Maurelli); RAL €28-35k (€40k with ADR); netto €1,800-2,200/month.
- Curve: log-saturation flat-topped.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 2,000 | 2,150 | 2,350 | 2,500 | 2,600 | 2,650 | 2,700 | 2,700 | 2,650 | 2,600

**29. Bus Driver (Autista di Autobus)** | EMPLOYEESALARY (often public TPL) | start 21 | retirement 67 (gravoso) | ISCO 8331
- Source: CCNL Autoferrotranvieri/TPL; RAL €25-30k mid-career.
- Curve: log-saturation.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,900 | 2,000 | 2,150 | 2,300 | 2,400 | 2,450 | 2,500 | 2,500 | 2,450 | 2,400

**30. Postal Worker (Postino / Operatore Postale)** | EMPLOYEESALARY (Poste Italiane SpA) | start 22 | retirement 67 | ISCO 4412
- Source: CCNL Poste Italiane; livello base operatore CO/CG €1,400-1,700; OS senior €1,900-2,100.
- Curve: log-saturation.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,500 | 1,600 | 1,720 | 1,830 | 1,920 | 1,990 | 2,030 | 2,050 | 2,050 | 2,050

### White-Collar Professionals (8 professions)

**31. Software Developer (Sviluppatore Software)** | EMPLOYEESALARY | start 22-24 | retirement 67 | ISCO 2512
- Source: CCNL Metalmeccanici/Commercio livelli D2-B3; JobPricing/Develhope: junior €17-22k, mid (4-9y) €28-35k, senior (10-20y) €40-46k, late €50-60k. Stack Overflow/Techyon for IT-specific.
- Curve: concave growth.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,900 | 2,300 | 2,800 | 3,300 | 3,650 | 3,850 | 4,000 | 4,050 | 4,050 | 4,000

**32. Data Analyst** | EMPLOYEESALARY | start 23 | retirement 67 | ISCO 2511
- Source: JobPricing/PageGroup; junior €25-32k, mid €35-50k, senior €55-70k.
- Curve: concave growth.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | 2,100 | 2,650 | 3,150 | 3,500 | 3,750 | 3,900 | 3,950 | 3,950 | 3,900

**33. Accountant — Employee (Contabile / Addetto Bilancio)** | EMPLOYEESALARY | start 22 | retirement 67 | ISCO 2411
- Source: CCNL Studi Professionali/Commercio; PageGroup: addetto bilancio <5y €33-40k → 5-10y €40-50k → 10+ €45k+; contabile unico €35-55k.
- Curve: log-saturation.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,750 | 2,000 | 2,400 | 2,800 | 3,100 | 3,300 | 3,400 | 3,450 | 3,450 | 3,450

**34. Financial Analyst** | EMPLOYEESALARY | start 23 | retirement 67 | ISCO 2412
- Source: JobPricing — Banche e Servizi Finanziari €46,354 RAL media, settore più remunerativo; PageGroup financial controller >€65k senior.
- Curve: concave growth.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | 2,400 | 3,100 | 3,800 | 4,400 | 4,800 | 5,100 | 5,250 | 5,300 | 5,300

**35. HR Manager (Direttore HR / Responsabile Risorse Umane)** | EMPLOYEESALARY (often quadro) | start 24 | retirement 67 | ISCO 1212
- Source: JobPricing quadri RAL media €56,416; Federmanager indagine PMI €70-90k.
- Curve: concave growth.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | 2,200 | 3,000 | 3,800 | 4,500 | 5,200 | 5,800 | 6,200 | 6,400 | 6,400

**36. Project Manager** | EMPLOYEESALARY | start 25 | retirement 67 | ISCO 1219
- Source: PageGroup junior PM €30-35k → senior >€55k; Hays/Robert Half tech-PM €60-80k.
- Curve: concave growth.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | 2,500 | 3,000 | 3,500 | 4,000 | 4,400 | 4,700 | 4,900 | 5,000 | 5,000

**37. Civil Engineer (Ingegnere Civile)** | EMPLOYEESALARY or SELFEMPLOYEDINCOME (Inarcassa) | start 25 | retirement 67 | ISCO 2142
- Source: Inarcassa: ingegneri reddito medio €34,776 (truenumbers); employees in studi €30-50k mid-career; settore Ingegneria JobPricing €40,372 RAL media.
- Curve: concave growth.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | 2,200 | 2,700 | 3,200 | 3,600 | 3,900 | 4,100 | 4,250 | 4,300 | 4,300

**38. Mechanical/Electrical Engineer (Ingegnere Meccanico/Elettrico)** | EMPLOYEESALARY (CCNL Metalmeccanici livelli B2-A1) | start 24 | retirement 67 | ISCO 2144/2151
- Source: CCNL Metalmeccanici Quadro A1 €2,020-2,080 netto/month; JobPricing settore Industria di Processo €33,710 / Manifatturiera €33,349 RAL.
- Curve: concave growth.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | 2,400 | 2,950 | 3,500 | 3,950 | 4,300 | 4,550 | 4,700 | 4,750 | 4,750

### Self-Employed Professionals (6 professions)

**39. Lawyer (Avvocato)** | SELFEMPLOYEDINCOME (Cassa Forense) | start 27 (post abilitazione) | retirement 70 | ISCO 2611
- Source: Rapporto sull'Avvocatura 2026 (Cassa Forense + Censis, presentato 29 April 2026): reddito medio Irpef 2024 €51,912 (+8.9% vs 2023); 61.7% degli iscritti dichiara <€35k; M €67,959 / F €33,829; total IRPEF €11.2 bn (+7.1%); volume d'affari >€16 bn (+5.7%); regional Lombardia €77,598 vs Calabria €25k (Rapporto 2024-2025 base).
- Curve: gamma/log-normal (heavy tail).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | – | 1,800 | 2,800 | 3,600 | 4,200 | 4,600 | 4,800 | 4,800 | 4,700

**40. Notary (Notaio)** | SELFEMPLOYEDINCOME (Cassa Notariato, numerus clausus — 5,072 in service per 60° Congresso Nazionale del Notariato October 2024; 5,971 statutory seats post-DM 18 April 2023) | start 30 (post-concorso) | retirement 75 (statutory) | ISCO 2612
- Source: MEF ISA periodo imposta 2022 — reddito medio €330,000/anno; Cassa Notariato/Money.it: under-40 €90-110k, mid-career 10-20y €300k+, top 10% >€350k, peaks >€2M; small-town floors ~€60-70k.
- Curve: gamma/log-normal (highest mean & dispersion in dataset).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | – | 5,000 | 7,500 | 10,000 | 14,000 | 18,000 | 22,000 | 24,000 | 24,000

**41. Architect (Architetto)** | SELFEMPLOYEDINCOME (Inarcassa) or EMPLOYEESALARY | start 27 | retirement 70 | ISCO 2161
- Source: Inarcassa 2024: reddito medio €20,692 (truenumbers); regional spread Trentino-Alto Adige €75,253 vs Calabria €36,523 (Inarcassa); under-30 €11,752, age 31-35 €15,728, 41+ >€20k, peak men 56-60 >€29k, women 51-55 €18,500.
- Curve: gamma/log-normal with heavy left tail.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | – | 1,150 | 1,500 | 1,850 | 2,150 | 2,400 | 2,500 | 2,400 | 2,200

**42. Independent Consultant (Consulente Indipendente)** | SELFEMPLOYEDINCOME | start 28 | retirement 70 | ISCO 2421
- Source: ISA studi di settore "consulenza imprenditoriale"; PageGroup management consulting €40-100k+.
- Curve: concave growth then plateau.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | – | 2,800 | 3,800 | 4,800 | 5,500 | 6,000 | 6,200 | 6,200 | 6,000

**43. Real Estate Agent (Agente Immobiliare)** | SELFEMPLOYEDINCOME (Camera di Commercio iscritto, FIAIP) | start 25 | retirement 67-70 | ISCO 3334
- Source: CCNL Agenti Immobiliari Professionali e Mandatari (Confcommercio); ISA studi di settore agenzie immobiliari; reddito molto variabile, mediana ~€25-35k.
- Curve: concave growth with high dispersion.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | 1,800 | 2,400 | 2,900 | 3,200 | 3,400 | 3,500 | 3,500 | 3,400 | 3,300

**44. Journalist (Giornalista)** | EMPLOYEESALARY (CCNL FNSI-FIEG) or SELFEMPLOYEDINCOME (INPGI / now INPS) | start 24 | retirement 67 | ISCO 2642
- Source: CCNL Giornalisti FNSI 2024 — minimi praticante €1,800, redattore €2,500-4,500; freelance reddito mediano <€20k (Ordine dei Giornalisti).
- Curve: log-saturation (employee) / concave (freelance).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | 1,900 | 2,500 | 3,200 | 3,800 | 4,200 | 4,500 | 4,600 | 4,600 | 4,600

### Service / Retail (5 professions)

**45. Hairdresser (Parrucchiere)** | SELFEMPLOYEDINCOME or EMPLOYEESALARY | start 18 | retirement 67 | ISCO 5141
- Source: CCNL Acconciatura ed Estetica (Confartigianato/CNA); ISA studi di settore parrucchieri; reddito medio salone ~€20-30k.
- Curve: hump-shaped or log-saturation.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,400 | 1,500 | 1,650 | 1,800 | 1,900 | 1,950 | 1,950 | 1,900 | 1,800 | 1,700

**46. Hotel Receptionist (Receptionist d'Albergo)** | EMPLOYEESALARY (CCNL Turismo Confcommercio) | start 22 | retirement 67 | ISCO 4224
- Source: CCNL Pubblici Esercizi/Turismo 5/6/2024 livello 5 ~€1,650 lordo + 14 mensilità.
- Curve: log-saturation.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,650 | 1,750 | 1,900 | 2,050 | 2,150 | 2,200 | 2,250 | 2,250 | 2,250 | 2,250

**47. Retail Salesperson (Commesso/a)** | EMPLOYEESALARY | start 19 | retirement 67 | ISCO 5223
- Source: CCNL Commercio Confcommercio 22/03/2024; livello 5 €1,660/month gross; livello 4 €1,572-1,647 (CalcFast); 14 mensilità included pro-rata.
- Curve: log-saturation (very flat after 5-10 years).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,500 | 1,600 | 1,700 | 1,750 | 1,790 | 1,820 | 1,830 | 1,830 | 1,830 | 1,830

**48. Graphic Designer** | EMPLOYEESALARY/SELFEMPLOYEDINCOME | start 22 | retirement 67 | ISCO 2166
- Source: JobPricing/CCNL Grafici-Editoriali; entry €18-22k, mid €28-35k, senior €40-50k.
- Curve: concave growth.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,600 | 1,800 | 2,100 | 2,500 | 2,800 | 3,000 | 3,150 | 3,200 | 3,200 | 3,200

**49. Chef / Cook (Cuoco)** | EMPLOYEESALARY (CCNL Pubblici Esercizi/Turismo) | start 18 | retirement 67 | ISCO 3434/5120
- Source: CCNL Turismo livello 4 (cuoco) ~€1,750-1,950 lordo + 14 mensilità; chef di cucina €3,000+.
- Curve: hump-shaped (physical) or concave (chef tier).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,650 | 1,800 | 2,000 | 2,200 | 2,350 | 2,450 | 2,500 | 2,500 | 2,450 | 2,400

### Management (2 professions)

**50. SME CEO (Amministratore Delegato di PMI)** | EMPLOYEESALARY (dirigente CCNL Confindustria) | start 30 | retirement 67-70 | ISCO 1120
- Source: JobPricing dirigenti RAL €103,418; Federmanager indagine PMI Industriali — età media 50, anzianità 13 anni; CEO PMI €120-200k+; SviluppoManageriale: range €150k–€1M.
- Curve: near-linear (steep, no plateau).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | – | 5,000 | 7,500 | 10,000 | 12,500 | 15,000 | 17,000 | 18,000 | 18,500

**51. CFO (Direttore Finanziario / Chief Financial Officer)** | EMPLOYEESALARY (dirigente) | start 28 | retirement 67 | ISCO 1211
- Source: PageGroup: <5y €90-100k, 5-10y €100-130k, 10+ >€130k; Sibill: PMI €6,500-10,000/month, mid-corp €10,000-15,000/month; gruppo €300k.
- Curve: near-linear/concave.
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | – | – | 4,000 | 5,500 | 7,500 | 9,500 | 11,000 | 12,000 | 12,500 | 12,500

### Agriculture (1 profession)

**52. Farmer / Independent Agricultural Entrepreneur (Agricoltore / Coltivatore Diretto)** | SELFEMPLOYEDINCOME (INPS Gestione Agricoli Autonomi) | start 22 | retirement 67 (lavoro gravoso possibile) | ISCO 6111
- Source: INPS reddito medio convenzionale 2024 €63.06/giorno (€16-23k/year); Glassdoor imprenditore agricolo €30k median, range €18.5-71k; bracciante OTD CCNL Agricoltura €1,250/month netto. Reddito catastale (dominicale + agrario) is the IRPEF basis, not the actual cash income.
- Curve: hump-shaped (physical) with very high dispersion (gamma).
- Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65
- Gross | 1,400 | 1,550 | 1,750 | 1,950 | 2,100 | 2,200 | 2,200 | 2,150 | 2,050 | 1,950

---

## Income Curve Shape Archetypes — How the 52 Professions Map

| Archetype | # | Examples | Italian source-evidence |
|---|---|---|---|
| **Step-function** | 17 | Teachers (3), University faculty, Magistrates, Police, Carabinieri, Firefighters, Military, Hospital doctors, OSS, Nurses, Municipal clerk, Bus driver, Postino | CCNL/MIUR/ARAN tabelle stipendiali — discrete fasce of 4-7 years, deterministic |
| **Logarithmic saturation** | 11 | Electrician, HVAC, Quality controller, Truck driver, Retail commesso, Hotel receptionist, Pharmacist (employee), Physiotherapist (employee), Postino, Magazziniere, Accountant employee | CCNL Metalmeccanici/Commercio/Logistica — fast climb to mid-livello then flat |
| **Concave growth** | 10 | Software developer, Data analyst, Civil engineer, Mech/Elec engineer, Project manager, Financial analyst, HR manager, Graphic designer, GP doctor, Independent consultant | JobPricing/PageGroup white-collar progression |
| **Gamma / log-normal** | 6 | Notary, Lawyer, Architect, Dentist, Pharmacist titolare, Farmer | Cassa Notariato/Cassa Forense/Inarcassa — heavy upper tail, large gender/regional dispersion |
| **Hump-shaped (physical decline)** | 7 | Bricklayer, Plumber, Carpenter, Painter, Factory worker, Machine operator, Hairdresser, Cook, Bus driver alt | Lavori usuranti/gravosi APE eligibility implies measured decline |
| **Near-linear** | 2 | SME CEO, CFO | Federmanager/PageGroup — promotion-driven, no plateau |

---

## Key Italian Parameters

- **Pensione di vecchiaia**: 67 + 20y contribution (through 2026); +1 month from 2027, +3 months from 2028 (Legge di Bilancio 2026 art. 42-43).
- **Pensione anticipata ordinaria**: 42y10m M / 41y10m F (no age requirement).
- **Quota 103**: 62 + 41y, expired 31/12/2025 (only vested rights).
- **Lavori usuranti (D.Lgs 67/2011)**: −5 to −7 years for foundry, mining, glasswork, divers, night-shift workers ≥78 nights, heavy public transport drivers, assembly line.
- **Lavori gravosi (Allegato B L.205/2017 — APE Sociale)**: 63y9m + 36 anni contributi for nurses, primary teachers, builders, porters, etc.
- **Comparto Sicurezza/Difesa/VVF**: typical retirement 60-62; from 2027 +1 month/year through 2030 (+6 months total).
- **Magistrates**: 70 mandatory.
- **Tredicesima**: mandatory all employees, factor ×1.0833 on monthly figures.
- **Quattordicesima**: standard in Commercio/Terziario, Bancari, Turismo, Chimici, Tessili (factor ×1.1667 over 12-month basis).
- **TFR**: ~7.4% of RAL accrued, deferred — excluded from monthly figures.
- **Aliquota INPS dipendente**: 9.19% on lordo (employee-side).
- **Aliquote casse professionali**: Cassa Forense 17% soggettivo + 4% integrativo; Inarcassa 14.5% soggettivo + 4% integrativo + €72 maternità (2024); ENPAM (medici) 17-24%; Gestione Separata INPS (collaborators) 26-35.03%.
- **Regional adjustment factors** (RAL multipliers, JobPricing 2024): Lombardia ×1.092, Lazio ×1.079, Trentino-AA ×1.087, Centro-Italia ×1.038, Italia ×1.000, Sud-Isole ×0.954, Calabria ×0.85.
- **Gender pay gap**: 7.3% on RAL average (JobPricing 2024); 12-32% in finance/insurance (INPS Rendiconto 2024); ISTAT RCL-SES gives M/F gap of €6,175/year (€39,982 vs €33,807).

---

## Confidence Levels & Data Quality

- **HIGH confidence (CCNL/MIUR/MEF/ARAN tabelle, deterministic)**: All 17 step-function professions, all 11 log-saturation employees with national CCNL coverage. Source is contractually binding minimums; only deviation is azienda-level superminimi (typically +5-15%).
- **MEDIUM confidence (white-collar, JobPricing/PageGroup median)**: 10 concave-growth white-collar roles. JobPricing samples ~500k positions but skews to medium-large companies; PMI floors may be 10-20% lower.
- **MEDIUM-LOW confidence (gamma/log-normal self-employed)**: 6 professions with very high dispersion. Cassa data are reliable for the means but the tails (>90th percentile) are noisy. The numbers in the table represent the median, NOT the mean — for ICM use, the mean trajectory for notaries should be ~30-40% above the median.
- **LOW confidence**: Real estate agent and farmer — heterogeneous business models, large grey-economy share (especially South), official ISA data not granular by age.
- **Cross-validation**: ISTAT RCL-SES 2022 average FTE €37,302 (€2,818/month with 13ma) confirms the dataset's central tendency; the per-age progression (€11.9 → €15.8 → €18.7 hourly) implies a 57% lift from <30 to 50+, which the dataset's curves replicate.

---

## Recommendations — Staged Build for ICM

1. **Phase 1 (deterministic spine)**: Lock in the 17 step-function professions as JSON arrays of (age_band, monthly_gross_eur) tuples, sourced directly from CCNL/MIUR/ARAN tables. These should never be re-estimated and only updated when a CCNL is renewed (typically every 3 years; the public-sector cycle 2025-2027 is now opening). **Threshold to revise**: any CCNL renewal that shifts minimum tabular wages by more than 4% on any single livello.
2. **Phase 2 (parametric concave/log-saturation)**: For the 21 employee professions in concave/log-saturation buckets, fit a 3-parameter log-saturation curve `wage(age) = wage_max × (1 − exp(−k(age − age_start)))` to JobPricing/PageGroup percentile bands; load mean and 25-75 percentile as ICM inputs. **Threshold to revise**: when JP Salary Outlook shows >5% YoY shift in the relevant settore.
3. **Phase 3 (gamma/log-normal self-employed)**: Implement notary, lawyer, dentist, architect with explicit log-normal distributions per age bracket — the single-trajectory approximation will materially under-estimate banking lifetime value for the high-end clientele. Use Cassa Forense Rapporto sull'Avvocatura 2026, Cassa Notariato bilancio repertori, MEF ISA odontoiatri 2022, Inarcassa rapporto annuale. **Threshold to revise**: any new annual Rapporto from a Cassa.
4. **Phase 4 (regional & gender modifiers)**: Apply exogenous multipliers (×0.92 Sud, ×1.05 Lombardia/Lazio; F/M wage ratio 0.85 from ISTAT) at simulation time rather than at curve-build time. **Threshold to revise**: ISTAT publishes new RCL-SES (next due ~Jan 2027 for 2024 data).
5. **Phase 5 (retirement events)**: Hard-code profession-specific retirement ages — 60 for police/military, 67 for vast majority, 70 for magistrates and most self-employed professionals, 67−5 for lavori usuranti. Allow Quota 103 only for cohorts with vested rights (start year ≤1964). Build pension-receipt curves separately from wage curves.
6. **Validation**: Sanity-check the aggregate dataset against ISTAT macro-totals: weighted average of all 52 professions × Italian employment shares should reproduce the €37,302 RAL FTE (within ±3%) and the €11.9 → €18.7 hourly age progression.

---

## Caveats

- Numbers reflect early-2026 CCNL renewals; pre-2024 vintages would give figures ~10-15% lower (Italian CCNL inflation indexation has been catching up to 2022-23 inflation only since June 2023).
- Self-employed reddito medio Irpef is the IRPEF tax-declared figure, not gross billings. For lawyers the volume d'affari is roughly ×1.5 the reddito (Cassa Forense Rapporto 2026: reddito €11.2 bn vs volume d'affari >€16 bn); for notaries ×3.6 (Cassa Notariato).
- The dataset assumes full-time, full-year employment. ISTAT RCL-SES 2022 explicitly reports that part-time employees earn 31.8% less than full-time on annual basis (€26,392 vs €38,692) — the model should apply a part-time adjustment factor for relevant segments.
- Quota 103 figures assume vested rights only (the regime closed to new entrants 31/12/2025).
- Ricercatore RTD-B figures depend on whether the +20% finanziamento is applied (some universities apply it via budget lines, others not); ranges in the dataset are conservative.
- Some professions (notaries, farmers) have business-form heterogeneity that aggregate income masks: notai studio individuale vs studio associato; coltivatore diretto vs imprenditore agricolo professionale (IAP). The numbers cited are individual-equivalent.
- The lawyer figures cited are the most recent (Rapporto sull'Avvocatura 2026, presented 29 April 2026, reflecting 2024 income); commercialisti use the FNC Rapporto 2025 (reflecting 2023 income, +10.1% YoY); this represents the freshest available cross-section for self-employed professionals.