# Polish Profession Income Curves — Empirical Dataset for ICM Lifecycle Simulator (Poland, 2024–2025)

## 1. Methodology and Data Sources

This dataset is built to feed a Python-based bank lifetime-value simulator (Intertemporal Capital Model, ICM) that models a Polish person month-by-month from career entry to death. It mirrors the structure and rigor of the Belgian reference dataset, but is rebuilt from Polish primary sources, regulations, and salary surveys for the 2024–2025 reference period.

**All amounts are gross monthly PLN.** For employed persons (umowa o pracę) this means gross before personal income tax (PIT) and before the employee share of ZUS contributions, but after the employer ZUS contributions (i.e. the "wynagrodzenie brutto" line on a payslip — the standard Polish convention). For uniformed services (mundurowi) and judges/prosecutors, this is the "uposażenie brutto" (which is not subject to ZUS contributions but is subject to PIT and 9% health contribution; it is the directly comparable gross figure). For self-employed (samozatrudnieni / B2B / JDG), "gross" is taken as professional income before PIT and ZUS but after professional expenses (przychód minus koszty uzyskania przychodu), expressed as an equivalent monthly stream.

### Primary sources used

- **GUS / Główny Urząd Statystyczny (Statistics Poland)** — *Struktura wynagrodzeń według zawodów* (Structure of Earnings Survey), biennial, October 2022 edition published 12 October 2023, with sygnalna/headline figures for October 2024 published in late 2025. Also the monthly *Przeciętne miesięczne wynagrodzenie w sektorze przedsiębiorstw*, the quarterly *Przeciętne wynagrodzenie w gospodarce narodowej* communiqués (Q1 2024: 8 147,38 zł; Q2 2024: 8 038,41 zł — the figure that anchors judge/prosecutor pay for 2025; Q3 2024: 8 161,62 zł; Q4 2024: 8 477,21 zł; full-year 2024: 8 181,72 zł), and the *Rocznik Statystyczny Pracy 2025* (mean gross 2024 across the whole economy: 8 157,57 zł; public sector 9 330,02 zł; private sector 7 715,71 zł).
- **Sedlak & Sedlak / wynagrodzenia.pl** — Poland's largest commercial salary database (Ogólnopolskie Badanie Wynagrodzeń, ~410k respondents/year, 462 positions). Used for medians, quartiles, and age/experience curves on most private-sector roles. The *Kompleksowy raport płacowy Sedlak & Sedlak — wiosna/lato 2025* and *jesień/zima 2025* are the most current.
- **Hays Poland Salary Guide 2024/2025** and **Antal Salary Report 2024** — used for white-collar, finance, legal, and managerial bands.
- **No Fluff Jobs** *Rynek pracy IT w Polsce 2024* and **Bulldogjob/Just Join IT** reports — for tech roles (developer, data analyst, DevOps), with both UoP (umowa o pracę) and B2B medians.
- **Polski Instytut Transportu Drogowego (PITD)** 2024 driver report — for truck/bus drivers.
- **Karta Nauczyciela** and *Rozporządzenie MEN z 19 lutego 2024 r.* (Dz. U. 2024 poz. 234) — minimum gross base salaries for teachers from 1 Jan 2024, plus the kwota bazowa for teachers (5 176,02 zł in 2024, 5 434,82 zł in 2025).
- **Rozporządzenie MSWiA z 24 marca 2024 r.** (Dz.U. 2024 poz. 446) — police pay; **kwota bazowa for mundurowi/żołnierze: 1 740,64 zł in 2023 → 2 088,77 zł in 2024 (+20%) → ~2 193,21 zł in 2025 (+5%) → 2 259,01 zł in 2026 (+3%)**.
- **Rozporządzenie MON z 16 lutego 2024 r.** (Dz.U. 2024 poz. 222) and the 21 March 2025 update (Dz.U. 2025 poz. 369) — military base pay tables for soldiers (lowest from 4 960 → 6 000 zł in 2024 → 6 400 zł in 2025).
- **Prawo o ustroju sądów powszechnych** art. 91 — judge salaries calculated as base × multiplier, where the base = average gross wage in Q2 of the previous year (7 005,76 zł for 2024 calculations; 8 038,41 zł for 2025 calculations). Multipliers 2.05–3.23 for ordinary courts, 4.13 for Supreme Court, 5.0 for Constitutional Tribunal.
- **Ustawa o sposobie ustalania najniższego wynagrodzenia zasadniczego niektórych pracowników podmiotów leczniczych** — minimum healthcare base = współczynnik pracy × przeciętne wynagrodzenie w gospodarce narodowej (year-prior). From 1 July 2024 base = 7 155,48 zł; from 1 July 2025 base = 8 181,72 zł. Coefficients: 1.45 (specialist doctor), 1.29 (master-level pharmacist/physio/diagnostic/MSc nurse-with-specialization), 1.19 (doctor without specialization), 1.02 (nurse w/o specialization), 0.94 (nurse with secondary education), 0.71 (orderly).
- **Rozporządzenie MZ z 24 czerwca 2024 r.** (Dz.U. 2024 poz. 957) — resident doctor salaries: 8 516 zł (first 2 years, non-priority), 8 772 zł (after 2y), 9 368 zł (priority specialization first 2y), 10 220 zł (priority after 2y). 2025 figures: 9 736 / 10 027 / 10 711 / 11 685 zł roughly (after July 2025 valorization).
- **Rozporządzenie Prezesa RM** stanowiskowo-płacowe in służba cywilna, kwota bazowa for civil service: 2 190,45 zł (2023) → 2 628,54 zł (2024, +20%) → ~2 760 zł (2025). Minimum multiplier 1.8 → minimum base 4 731,37 zł in 2024.
- **KRUS / Obwieszczenie Prezesa GUS z 20 września 2024 r.** — average annual income from 1 ha przeliczeniowy of an individual farm: 5 451 zł/rok (for 2023 data, valid 2024–25); 5 429 zł (for 2024 data). Used for farmers (KRUS regime).
- **Naczelna Izba Lekarska (NIL/NRL)** commentary, *Rynek Zdrowia*, *Puls Medycyny*, *Prawo.pl* — for empirical contract (B2B / kontrakt) doctor income beyond the statutory minimum.
- **Krajowa Izba Doradców Podatkowych (KIDP)** estimates and Sedlak data for tax advisors, **Krajowa Rada Radców Prawnych** and **Naczelna Rada Adwokacka** for legal pay distributions; **Krajowa Rada Notarialna**'s rejentowska market for notaries.
- **Cross-validation**: Eurostat SES, OECD Earnings Database, Pracuj.pl employer reports.

### Reference period and conventions

- **Headline reference year: 2024**, with 2025 salary scales overlaid where the legal/tabelaryczne stawka changed mechanically (healthcare, judges, civil service, teachers post-Jan 2025). Where the 2024 figure differs materially from 2025, both are noted in the profession entry.
- Polish minimum wage (płaca minimalna): **4 242 zł** brutto from 1 Jan 2024, **4 300 zł** from 1 Jul 2024, **4 666 zł** from 1 Jan 2025 (raised only once in 2025 because inflation came down).
- National average gross monthly wage (przeciętne wynagrodzenie w gospodarce narodowej) **2024: 8 181,72 zł**; przedsiębiorstwa enterprise sector: ~8 200 zł in mid-2024 climbing to ~9 100 zł by Dec 2024.
- All age tables are **median full-time gross monthly equivalents in PLN**. Where a profession effectively cannot exist at age 22 (e.g. specialist doctor, judge), the cell is marked "n/a" or replaced with the realistic starting age.
- **Italicized values in age tables are interpolated** (linear or log-shape between known anchors); plain values are anchored to a published source. Anchors are at most 2–3 per profession on average; the rest are model interpolations consistent with the curve archetype.

### Income type taxonomy (Belgian model categories applied to Poland)

- **EMPLOYEESALARY** — umowa o pracę (open-ended/fixed-term employment contract) in the private sector or in publicly-owned enterprises (e.g. PKP, KGHM). Pays full ZUS, full PIT, accrues to ZUS pension regime.
- **CIVILSERVANT** — służba cywilna (civil servants under ustawa o służbie cywilnej), pracownicy samorządowi (under ustawa o pracownikach samorządowych), nauczyciele (Karta Nauczyciela), and *mundurowi* (police, military, fire service, prison service, border guard) and *sędziowie/prokuratorzy* (judges/prosecutors). These groups have step-function pay scales tied to a kwota bazowa (base amount) set in the annual budget law, are typically not subject to standard ZUS (mundurowi and judges have a separate pension regime — emerytury mundurowe / sędziowski stan spoczynku), and benefit from "trzynastka" (13th salary, dodatkowe wynagrodzenie roczne).
- **SELFEMPLOYEDINCOME** — JDG (jednoosobowa działalność gospodarcza), B2B contracts, freelance professionals, kancelarie adwokackie/notarialne/radcowskie. Subject to ZUS (with "ulga na start" / "mały ZUS plus" reliefs in the first ~2.5 years), and either skala podatkowa (12%/32%), liniowy (19%), or ryczałt. **Special case: rolnicy (farmers)** — under the **KRUS** regime, with extremely low fixed contributions (~600 zł/quarter) tied to gospodarstwo size in hektary przeliczeniowe rather than to declared income; declared income for ICM purposes is the GUS przeciętny dochód × ha.

---

## 2. Profession Catalogue (~50 entries)

Each entry: **Profession (Polish name) — employment type | starting age | retirement age | ISCO-08 | curve archetype | sources | anchor table | notes**.

### Healthcare (8 professions)

#### 2.1 Nurse (pielęgniarka)
- Type: **EMPLOYEESALARY** (most public hospitals; ~10% on B2B kontrakt with hospital).
- Starting age: 23 (after licencjat 3 yr) or 25 (after magister 5 yr).
- Retirement: women 60, men 65; emerytura pomostowa available for nurses on intensive-care/oncology/operating-theatre wards from age 55 (W) / 60 (M).
- ISCO-08: 2221 (specialist) / 3221 (associate, secondary education).
- Sources: ustawa o najniższym wynagrodzeniu w podmiotach leczniczych (groups 2/5/6 with coefficients 1.29 / 1.02 / 0.94); Pielęgniarki.info.pl wage tables July 2024 and 2025; *Polityka Zdrowotna* 2025 ("średnia 10 tys. zł brutto z dodatkami za staż i dyżury").
- Curve archetype: **step-function** with seniority kicker (4% per year of staż up to 20%). Strong post-2022 step-up due to ustawowa siatka.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | n/a | 6 470 | 7 300 | 8 200 | 9 230 | 10 100 | 10 700 | 11 100 | 11 200 |

Anchors: 25 (group 6, 5 965 zł in 2024 + dodatek nocny/świąteczny ~500 zł), 40 (group 5, 7 299 zł from Jul 2024 + ~10 yr staż dodatek + dyżury); higher end is group 2 (mgr + specjalizacja, 9 231 zł zasadnicze + dodatki). Average reported 2024 with all add-ons: ~10 000 zł brutto. Strong regional spread: Mazowieckie hospitals add 10–25%. Many nurses additionally take kontrakty in private clinics adding 2 000–6 000 zł/month.

#### 2.2 Care aide / orderly (opiekun medyczny / sanitariusz)
- Type: **EMPLOYEESALARY**. Start 20–22, retire 60/65. ISCO-08 5321/5329. Curve: **near-linear**, anchored to płaca minimalna + dodatki nocne.
- Sources: ustawa (group 9 współczynnik 0.71, base = 4 651 zł from Jul 2024, 5 314 zł from Jul 2025).

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 700 | 4 900 | 5 200 | 5 500 | 5 800 | 6 050 | 6 200 | 6 350 | 6 400 |

Notes: Heavy reliance on dyżury nocne and weekendy to hit ~6 000+. Many aides are 50+ women with limited upward mobility. Confidence: HIGH (statutory floor) for the lower bound, MEDIUM for the staż uplift.

#### 2.3 GP / family doctor (lekarz rodzinny POZ)
- Type: predominantly **SELFEMPLOYEDINCOME** (kontrakt B2B with NFZ via spółka or JDG); minority on UoP. Start age 26 (post-rezydentura ~6+ years), retire 65 in theory but practice extends well beyond.
- ISCO-08: 2211. Sources: NRL/NIL data, *Prawo.pl* June 2024, Sedlak medians.
- Curve archetype: **gamma/log-normal** — fast climb from rezydent base to mid-career plateau, with stagnation 50+.

| Age | 22 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | n/a | 8 516 | 12 500 | 18 000 | 22 000 | 24 000 | 25 000 | 25 000 | 24 000 | 22 000 |

Anchors: 26 (rezydent first-2y minimum 8 516 zł in 2024); 30 (post-spec UoP min 10 375 zł plus dyżury → ~12–14 k typical); 40+ NRL surveys 22–28 k brutto for kontrakt POZ. Confidence MEDIUM. Highly variable by region (rural POZ owners can clear 30–40 k via kapitacja).

#### 2.4 Specialist doctor — hospital (lekarz specjalista, np. kardiolog, anestezjolog)
- Type: **mixed**: model as **SELFEMPLOYEDINCOME** since 60–70% of post-spec specialists work primarily on B2B kontrakt. Retains UoP base 10 375 zł (Jul 2024) / 11 863 zł (Jul 2025) as legal floor.
- Start: ~32 (after 6 yr studies + 1 yr staż + 5–6 yr rezydentury). Retire: ~70 in practice.
- ISCO-08: 2212. Curve archetype: **gamma/log-normal**, peaking ~50–55.

| Age | 25 | 30 | 33 | 38 | 43 | 48 | 53 | 58 | 63 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 8 516 | 11 685 | 16 000 | 25 000 | 35 000 | 42 000 | 45 000 | 44 000 | 40 000 |

Notes: *Prawo.pl* (June 2024) cites "good urologist in Warsaw 100 000 zł/month, in Kraków 70 000, regional 15–25 k". Sedlak gives the conservative median for "lekarz specjalista UoP only" at ~15 000 zł. Real-world income from kombinacja etat + 2–3 kontraktów + dyżury easily 30–60 k by age 45 in deficit specialties. Confidence MEDIUM-LOW for upper tail (income hidden behind B2B), HIGH for the floor.

#### 2.5 Dentist (lekarz dentysta / stomatolog)
- Type: **SELFEMPLOYEEDINCOME** dominant (private practice). Start 25, retire ~67.
- ISCO-08: 2261. Sources: Sedlak (UoP median ~9 000–11 000 zł brutto), NIL, dental industry reports.
- Curve archetype: **gamma/log-normal**, very steep early due to private fee scaling, plateau 50+.

| Age | 25 | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 63 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 8 516 | 12 000 | 18 000 | 25 000 | 30 000 | 32 000 | 31 000 | 28 000 | 24 000 |

Anchors: 25 (rezydent base if NFZ stomatologia dziecięca); 33+ private clinic owner net ~25 k. Many dentists own gabinet → income includes business profit. Confidence MEDIUM.

#### 2.6 Pharmacist — employed (farmaceuta — pracujący w aptece)
- Type: **EMPLOYEESALARY**. Start 24 (after 5.5 yr farmacji + 6-mth staż). Retire 60/65.
- ISCO-08: 2262. Sources: ustawa o najniższym (group 2 współczynnik 1.29, 9 231 zł from Jul 2024 in szpitalna apteka; w aptekach ogólnodostępnych Sedlak median ~7 800 zł brutto for specialist).
- Curve archetype: **logarithmic saturation**.

| Age | 24 | 28 | 33 | 38 | 43 | 48 | 53 | 58 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 6 800 | 8 200 | 9 500 | 10 200 | 10 700 | 11 000 | 11 100 | 11 100 |

Notes: Pharmacy owners (kierownik własnej apteki) earn substantially more (15–25 k) but are classified under SELFEMPLOYEDINCOME elsewhere. Confidence HIGH.

#### 2.7 Physiotherapist (fizjoterapeuta)
- Type: **EMPLOYEESALARY** (NFZ/szpital) or **SELFEMPLOYEDINCOME** (private practice). Default: EMPLOYEESALARY.
- Start 23 (lic) or 25 (mgr). Retire 60/65. ISCO-08: 2264.
- Sources: ustawa group 2 (1.29) for mgr+spec → 9 231 zł from Jul 2024; group 5 (1.02) lic w/o spec → 7 299 zł.
- Curve archetype: **logarithmic saturation** with side-income tail.

| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 600 | 6 800 | 8 100 | 9 200 | 9 800 | 10 100 | 10 100 | 10 000 |

Notes: Many young physios moonlight private (300–500 zł/h) raising effective income substantially; the headline series is the ustawowa minimum-anchored estimate.

#### 2.8 Midwife (położna)
- Type: **EMPLOYEESALARY**. Start 23 (lic). Retire: emerytura pomostowa from ~55 for delivery-room work.
- ISCO-08: 2222. Same statutory groups as nurses.
- Curve archetype: **step-function**.

| Age | 23 | 27 | 32 | 37 | 42 | 47 | 52 | 57 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 6 200 | 6 800 | 7 800 | 8 600 | 9 400 | 10 100 | 10 600 | 10 800 |

Notes: ~12 241 zł average reported by MZ for group-2 midwives in 2024 inclusive of all add-ons; UoP zasadnicze track is lower.

### Education (5 professions)

The Polish teacher pay system runs on **Karta Nauczyciela** with three career grades: nauczyciel początkujący (was stażysta+kontraktowy until 2022), mianowany, dyplomowany. Rozporządzenie MEN z 19 lutego 2024 r. fixes minimum gross zasadnicze for mgr+pp (most common): **4 908 / 5 057 / 5 915 zł** from 1 Jan 2024 (raised by 30–33%); from 1 Jan 2025: **5 153 / 5 310 / 6 211 zł** (+5%). Average wynagrodzenie (kwota bazowa × współczynnik) = 6 211 / 7 453 / 9 524 zł in 2024 (kwota bazowa 5 176,02 zł × 1.20/1.44/1.84). Add dodatek za wysługę (+1%/yr up to 20%), wychowawstwo (300–600 zł), motywacyjny, nadgodziny.

#### 2.9 Primary school teacher (nauczyciel szkoły podstawowej)
- Type: **CIVILSERVANT** (Karta Nauczyciela). Start 23 (lic) or 24 (mgr). Retire: nauczycielska emerytura kompensacyjna from ~55 (W) / 60 (M) at 30 yrs of teaching service.
- ISCO-08: 2341. Curve archetype: **step-function** with three jumps (mianowanie ~ age 27–30, dyplomowanie ~ age 33–37) and steady wysługa accrual.

| Age | 24 | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 100 | 5 400 | 6 600 | 7 700 | 8 200 | 8 600 | 8 900 | 9 100 | 9 200 |

Anchors: 24 (początkujący 4 908 + małe dodatki), 30 (mianowany 5 057 + dodatek wychowawstwa 600 + wysługa 6% ≈ 6 600), 40+ (dyplomowany 5 915 + wysługa 16–20% + wychowawstwo + nadgodziny standard). The "average wynagrodzenie" model figure 9 524 zł for dyplomowany includes hypothetical maximum dodatki — most teachers fall short. Confidence HIGH (regulatory).

#### 2.10 Secondary school teacher (nauczyciel liceum / technikum)
- Same regulatory regime as 2.9; mgr more universal, dyplomowanie typically reached earlier (~32–35). Slightly more nadgodziny.

| Age | 24 | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 200 | 5 600 | 6 900 | 8 200 | 8 800 | 9 200 | 9 500 | 9 700 | 9 700 |

Notes: Secondary teachers with rare specialties (mathematics, IT, English) often earn extra korepetycje (private tutoring) — easily 2 000–4 000 zł/month off-book; not included.

#### 2.11 University professor (profesor uczelni / adiunkt → profesor)
- Type: **CIVILSERVANT** (ustawa Prawo o szkolnictwie wyższym). Start 27 (post-doctorate). Retire 65/70 (extended).
- ISCO-08: 2310. Curve archetype: **step-function** (asystent → adiunkt-doktor → profesor uczelni → profesor).
- Sources: rozporządzenie MNiSW; minimum 2024: profesor 9 370 zł, profesor uczelni 7 776 zł, adiunkt 6 840 zł, asystent 4 685 zł.

| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 200 | 6 800 | 8 500 | 10 500 | 13 000 | 15 000 | 16 500 | 17 500 | 18 000 |

Notes: Many senior professors hold dodatkowe etaty (industry, second uczelnia) and substantial grant income; not modelled here. Tytuł profesora typically reached at 50+. Confidence MEDIUM.

#### 2.12 Kindergarten teacher (nauczyciel przedszkola / wychowawca przedszkolny)
- Same Karta Nauczyciela regime as 2.9, but more often mgr edukacji wczesnoszkolnej, no nadgodziny.

| Age | 23 | 27 | 32 | 37 | 42 | 47 | 52 | 57 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 000 | 5 300 | 6 200 | 7 100 | 7 600 | 8 000 | 8 200 | 8 400 |

#### 2.13 Vocational school teacher (nauczyciel zawodu w technikum / branżowej szkole)
- Karta Nauczyciela, but often inżynier with different educational track ("pozostali nauczyciele" minimum 4 788 / 4 910 / 5 148 in 2024). Many also work in industry → side income.

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 000 | 6 200 | 7 200 | 7 800 | 8 200 | 8 500 | 8 700 | 8 800 |

### Public sector / civil service & uniformed (6 professions)

#### 2.14 Municipal clerk (urzędnik gminny / pracownik samorządowy)
- Type: **CIVILSERVANT** (under ustawa o pracownikach samorządowych — separate from służba cywilna but similar logic). Start 24, retire 60/65. ISCO-08: 3343/4419.
- Sources: rozporządzenie RM ws. wynagradzania pracowników samorządowych; samorządowa kwota bazowa, plus tarriff scale (XIII–XX kategoria) — typical referent salary 4 700–6 800 zł.
- Curve archetype: **step-function** + small wysługa (+1%/yr to 20%).

| Age | 24 | 28 | 33 | 38 | 43 | 48 | 53 | 58 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 800 | 5 400 | 6 100 | 6 700 | 7 200 | 7 600 | 7 900 | 8 100 |

Notes: Strong regional variance (Warsaw Urząd Miasta pays ~30% above small wiejska gmina). Civil service proper (administracja rządowa) is somewhat higher; see 2.20.

#### 2.15 Police officer (policjant)
- Type: **CIVILSERVANT** (mundurowy). Start 21–23. Retire after 25 lat służby (right to mundurowa emerytura) — typical effective retirement 45–50.
- ISCO-08: 5412. Sources: rozporządzenie MSWiA z 6 grudnia 2001 (and 24 marca 2024); kwota bazowa mundurowa 2 088,77 zł (2024) × mnożniki dla grup zaszeregowania (2.014 dla grupy 2 = ~4 200 zasadnicze) + dodatek za stopień + wysługa (2% po 2 latach, +1%/rok do 20%, then +2% co 2 lata do 32%, +35% po 35 latach) + funkcyjny + długoletnia służba (5% po 15 lat → 15% po 25). Average policjanta uposażenie in 2024 announced at ~8 154 zł brutto + nagroda roczna.
- Curve archetype: **step-function**.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 6 200 | 7 000 | 8 000 | 9 000 | 9 800 | 10 600 | 11 200 |

Notes: After 25y, most retire on emerytura mundurowa (~75% of last uposażenie). Many take a second civilian career; not modelled. Confidence HIGH (regulatory).

#### 2.16 Firefighter — PSP (strażak Państwowej Straży Pożarnej)
- Type: **CIVILSERVANT** (mundurowy). Start 21. Retire after 25 lat (effectively 46–50).
- ISCO-08: 5411. Sources: rozporządzenie MSWiA z 13.09.2021; same kwota bazowa 2 088,77 zł × mnożniki (2.515 dla stażysty → 5 681 zł zasadnicze in 2026 example) + dodatki. Mediana 2024 ~7 380 zł brutto (Sedlak/calkulator); newer (Jul 2025) dodatek mieszkaniowy 900–1 800 zł zwolniony z PIT.
- Curve archetype: **step-function**.

| Age | 21 | 25 | 30 | 35 | 40 | 45 |
|---|---|---|---|---|---|---|
| Gross PLN | 5 700 | 6 500 | 7 400 | 8 100 | 8 800 | 9 500 |

Notes: Trzynastka ~ jeden uposażenia. Confidence HIGH.

#### 2.17 Professional soldier (zawodowy żołnierz)
- Type: **CIVILSERVANT** (mundurowy). Start 19 (szeregowy zawodowy after dobrowolna zasadnicza służba) or 24 (officer post-WAT). Retire after 25 lat służby.
- ISCO-08: 0110. Sources: rozporządzenie MON 16.02.2024 — najniższe uposażenie szeregowego: 6 000 zł from Jan 2024 → 6 400 zł from Jan 2025; podporucznik ~7 600 zł; major ~10 700 zł. Dodatkowe świadczenie motywacyjne and dodatek za długoletnią służbę (1%/rok od 1 roku, do 35%).
- Curve archetype: **step-function**.

| Age | 22 | 25 | 30 | 35 | 40 | 45 |
|---|---|---|---|---|---|---|
| Gross PLN | 6 400 | 7 200 | 8 800 | 11 000 | 13 000 | 15 000 |

Notes: Officer track climbs faster than NCO. Świadczenie mieszkaniowe ~1 600 zł zwolnione z PIT. Confidence HIGH.

#### 2.18 Judge (sędzia sądu rejonowego/okręgowego)
- Type: **CIVILSERVANT** (sędziowski stan spoczynku — own retirement regime, kept on 75% wynagrodzenia after retirement). Start ~30 (po aplikacji). Retire 65 with right to stan spoczynku from 60 (W) / 65 (M).
- ISCO-08: 2612. Sources: Prawo o ustroju sądów powszechnych art. 91 — base = przeciętne wynagrodzenie Q2 prev year (7 005,76 zł for 2024; 8 038,41 zł for 2025) × mnożnik 2.05–3.23 (rejon → okręgowy → apelacyjny stages). Plus dodatek za wysługę 5% from 6th year, +1%/year up to 20%. **No ZUS** (only PIT and 9% zdrowotna).
- Curve archetype: **step-function** (5-year automatic stage advancement).

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 14 400 | 15 200 | 16 200 | 17 500 | 19 200 | 21 500 | 23 800 | 25 800 |

Anchors: 30 (rejon stawka 1, mnożnik 2.05 × 7005.76 = 14 362 zł in 2024); 50 (typical przejście do okręgowego, mnożnik 2.50–2.75 × ~7005 = 17–19 k); 60+ (apelacyjny mnożnik 3.0–3.23 × 8038 = 24–26 k for 2025). Confidence VERY HIGH (statutory).

#### 2.19 Prosecutor (prokurator)
- Same logic as 2.18 (Prawo o prokuraturze, mnożniki 2.17–3.12 across grades rejonowy → okręgowy → regionalny → krajowy). Net pay similar to judge (no ZUS). Curve archetype: **step-function**.

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 14 000 | 14 900 | 16 000 | 17 200 | 18 700 | 20 800 | 23 000 |

#### 2.20 Civil servant — central administration (urzędnik służby cywilnej)
- Type: **CIVILSERVANT**. Start 24 (post-mgr). Retire 60/65. ISCO-08: 2422.
- Sources: kwota bazowa 2 628,54 zł in 2024 × mnożnik 1.8 (minimum) → ~6 800 zł zasadniczo. Dodatek służby cywilnej (stopień) + dodatek funkcyjny + wieloletnia praca (5% po 5 latach +1%/rok do 20%).
- Curve archetype: **step-function**.

| Age | 24 | 28 | 33 | 38 | 43 | 48 | 53 | 58 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 800 | 6 800 | 8 000 | 9 200 | 10 200 | 11 100 | 11 700 | 12 000 |

Notes: Senior dyrektor departamentu / wyższe stanowiska SC reach 18–25 k.

### Trades / blue-collar (9 professions)

All gross monthly equivalents include nadgodziny and premie. **Curve archetype: hump-shaped** for physical trades (peaks ~40–48, then declines as physical capacity falls), **logarithmic saturation** for trades with foremen/own-business path. Sources: Sedlak medians, GUS *Struktura wynagrodzeń* big group "Robotnicy przemysłowi i rzemieślnicy".

#### 2.21 Electrician (elektryk — rzemieślniczy / instalacyjny)
- Type: **EMPLOYEESALARY** (firma instalacyjna) or **SELFEMPLOYEDINCOME** (own JDG); model as EMPLOYEESALARY for the curve, with note that ~30% transition to JDG age 35–45.
- Start 19 (technik) / 21 (lic). Retire 60/65. ISCO-08: 7411.
- Sources: Sedlak elektryk mediana ~7 500 zł brutto in 2024 (with widely varying SEP uprawnienia uplift).
- Curve archetype: **logarithmic saturation** with optional JDG branch.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 200 | 6 200 | 7 500 | 8 500 | 9 200 | 9 700 | 9 700 | 9 600 | 9 200 |

JDG branch (post-uprawnienia SEP G1/G2/G3, ~age 35+): equivalent earnings rise to 12 000–18 000 zł depending on Warsaw/regional split.

#### 2.22 Plumber (hydraulik / monter instalacji sanitarnych)
- Same structure as electrician. Start 19. Sources: Bliskopracy/Sedlak — mediana ~5 800–7 500 zł brutto employed; JDG owner 8–15 k.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 700 | 5 600 | 6 700 | 7 600 | 8 200 | 8 500 | 8 400 | 8 100 | 7 600 |

Curve archetype: **hump-shaped** (physical decline late career visible in self-reported data).

#### 2.23 Carpenter (stolarz / cieśla)
- Type: EMPLOYEESALARY. ISCO-08: 7522/7115.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 600 | 5 200 | 6 100 | 6 800 | 7 200 | 7 400 | 7 300 | 7 000 | 6 600 |

Curve: **hump-shaped**.

#### 2.24 Painter / decorator (malarz / tapeciarz)
- ISCO-08: 7131. Sources: Sedlak, OBW.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 500 | 5 000 | 5 600 | 6 100 | 6 400 | 6 500 | 6 400 | 6 200 | 5 800 |

Curve: **hump-shaped**.

#### 2.25 HVAC technician (technik / monter HVAC, klimatyzacji)
- ISCO-08: 7127. Sources: Sedlak — mediana ~7 800 zł; growing demand → faster wage growth.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 800 | 5 800 | 7 100 | 8 100 | 8 700 | 9 000 | 9 000 | 8 700 | 8 200 |

Curve: **logarithmic saturation** with mild late-career decline.

#### 2.26 Bricklayer / mason (murarz / tynkarz)
- ISCO-08: 7112. Strong post-2022 wage growth in budownictwo.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 700 | 5 300 | 6 200 | 6 900 | 7 300 | 7 400 | 7 200 | 6 800 | 6 200 |

Curve: **hump-shaped** (physical wear). Average dochód on B2B tier brygady kontraktorska much higher (10–14 k); not modelled.

#### 2.27 Welder (spawacz)
- ISCO-08: 7212. Highly demanded; certificates (TIG, MIG/MAG, EN ISO 9606) push wages well above GUS median.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 200 | 6 400 | 7 700 | 8 700 | 9 300 | 9 500 | 9 400 | 9 100 | 8 500 |

Curve: **hump-shaped**.

#### 2.28 Auto mechanic (mechanik samochodowy)
- ISCO-08: 7231. Sources: Sedlak mediana ~5 800 zł brutto employed; ASO branded service (Toyota/BMW) tier 7–10 k.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 700 | 5 400 | 6 200 | 6 900 | 7 300 | 7 400 | 7 300 | 7 000 | 6 500 |

Curve: **hump-shaped**.

#### 2.29 Construction site foreman (kierownik budowy / brygadzista)
- Type: EMPLOYEESALARY. Start ~28 (after technik + 5y). ISCO-08: 3123. Curve **logarithmic saturation**.

| Age | 28 | 32 | 37 | 42 | 47 | 52 | 57 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 7 500 | 9 000 | 11 000 | 12 500 | 13 200 | 13 500 | 13 200 |

### Industrial / logistics / transport (6 professions)

#### 2.30 Factory worker (pracownik produkcji)
- Type: EMPLOYEESALARY. Start 19. ISCO-08: 8160/9329. Curve **near-linear**.
- Source: Sedlak — *początkujący* 5 614 zł, *doświadczony* 6 117 zł, *starszy* 6 858 zł, *lider* 7 698 zł (wiosna/lato 2025).

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 200 | 5 600 | 6 100 | 6 500 | 6 800 | 7 000 | 7 100 | 7 100 | 7 000 |

#### 2.31 Machine operator (operator maszyn / CNC operator)
- ISCO-08: 8211/7223. Specialized CNC operators earn ~9–11 k.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 100 | 5 800 | 6 700 | 7 500 | 8 000 | 8 200 | 8 100 | 7 800 | 7 400 |

Curve: **logarithmic saturation**.

#### 2.32 Warehouse worker (magazynier)
- ISCO-08: 4321. Sources: Sedlak/Pracuj — mediana ~6 050 zł brutto in 2025 (5 290–6 960 IQR); Indeed averaged 5 585 zł.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 000 | 5 400 | 5 900 | 6 300 | 6 500 | 6 700 | 6 700 | 6 600 | 6 400 |

Curve: **near-linear**.

#### 2.33 Truck driver (kierowca C+E / TIR)
- Type: EMPLOYEESALARY. ISCO-08: 8332.
- Sources: Sedlak — kierowca C+E mediana 7 750 zł brutto (6 240–10 270); PITD 2024 mediana ~8 000 zł netto (~12–13 k brutto-equivalent including diety) — Polish drivers receive a large untaxed dieta (50–60 €/day in trasy międzynarodowe) which inflates take-home substantially. We use the Sedlak gross-wage-only figure plus modest premia.
- Curve archetype: **hump-shaped** (long-haul drivers wear out by 55).

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 6 000 | 7 200 | 8 200 | 8 700 | 8 900 | 9 000 | 8 800 | 8 200 | 7 400 |

#### 2.34 Bus driver (kierowca autobusu — komunikacja miejska)
- Type: EMPLOYEESALARY. ISCO-08: 8331. Lower than truck-driver national.

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 6 200 | 6 800 | 7 300 | 7 600 | 7 800 | 7 800 | 7 700 | 7 400 |

Notes: MPK Warszawa/Kraków pay higher; small-town PKS lower.

#### 2.35 Train driver / conductor (maszynista pociągu)
- Type: EMPLOYEESALARY (PKP Cargo, PKP Intercity, Pol-Regio). Start 22. Retire 60/65 with kolejarska emerytura pomostowa option. ISCO-08: 8311.
- Sources: PKP CBA reports, GUS sekcja Transport. Maszynista mediana ~9 500 zł brutto incl. dodatki.
- Curve archetype: **logarithmic saturation**.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 6 800 | 7 800 | 9 000 | 9 800 | 10 400 | 10 800 | 10 900 | 10 800 | 10 500 |

### Service sector (5 professions)

#### 2.36 Hairdresser (fryzjer / fryzjerka)
- Type: **EMPLOYEESALARY** (salon employee) or **SELFEMPLOYEDINCOME** (chair-rental / own salon). Default EMPLOYEESALARY.
- Start 19. Retire 60/65. ISCO-08: 5141.
- Sources: GoWork — średnia ~5 000 zł brutto, Warszawa 4–6 k; Magiaplytek — mediana 4 950 zł brutto. JDG model: 7–10 k przy stałych klientach.
- Curve archetype: **near-linear**, with a JDG branch.

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 700 | 5 200 | 5 700 | 6 100 | 6 400 | 6 500 | 6 400 | 6 200 | 5 900 |

#### 2.37 Cook / chef (kucharz)
- Type: EMPLOYEESALARY. ISCO-08: 5120/3434.
- Sources: Sedlak — kucharz mediana **6 540 zł** brutto (5 470–7 860); szef kuchni 7 700+ zł.
- Curve archetype: **logarithmic saturation**, peaking with shef-kuchni promocja.

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 700 | 5 600 | 6 600 | 7 400 | 8 000 | 8 300 | 8 400 | 8 300 | 8 000 |

#### 2.38 Retail salesperson (sprzedawca / ekspedient)
- Type: EMPLOYEESALARY. ISCO-08: 5223/5249. Heavily anchored to płaca minimalna.
- Sources: Pracuj — mediana 5 300 zł brutto kasjer; Sedlak sprzedawca ~4 800–5 500 zł.

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 700 | 4 900 | 5 100 | 5 300 | 5 400 | 5 500 | 5 500 | 5 500 | 5 400 |

Curve: **near-linear**.

#### 2.39 Hotel receptionist (recepcjonista hotelu)
- ISCO-08: 4224. Sources: Sedlak mediana ~5 800 zł brutto.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 800 | 5 400 | 6 100 | 6 500 | 6 700 | 6 800 | 6 700 | 6 500 |

Curve: **logarithmic saturation**.

#### 2.40 Waiter (kelner)
- Type: EMPLOYEESALARY (formal) plus tips (napiwki, ~500–1500 zł/m). ISCO-08: 5131.
- Sources: Sedlak — mediana **5 890 zł** brutto (5 150–6 910). Modal age 20–35 — high turnover.

| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 4 800 | 5 600 | 6 300 | 6 700 | 6 800 | 6 700 | 6 500 |

Curve: **near-linear** with mild peak ~40.

### Office / white-collar (8 professions)

#### 2.41 Accountant (księgowy / księgowa)
- Type: EMPLOYEESALARY. Start 23–24. ISCO-08: 2411/3313.
- Sources: Hays SG 2024, Saldeo SMART analysis, Sedlak — *samodzielny księgowy* mediana ~6 580 zł, *główny księgowy* 12–20 k, *kontroler finansowy* 13–18 k.
- Curve archetype: **concave growth** with strong promotional jump from samodzielny → główny księgowy at ~age 35.

| Age | 24 | 28 | 33 | 38 | 43 | 48 | 53 | 58 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 500 | 6 800 | 8 500 | 11 000 | 13 500 | 14 800 | 15 200 | 15 200 |

#### 2.42 Financial analyst (analityk finansowy)
- Sources: Sedlak — mediana **10 180 zł** brutto. Analityk biznesowy 11 540 zł.
- Curve archetype: **concave growth**.

| Age | 24 | 28 | 33 | 38 | 43 | 48 | 53 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 6 500 | 8 800 | 11 500 | 14 000 | 16 000 | 17 200 | 17 800 |

#### 2.43 HR manager (kierownik HR / HR Business Partner)
- ISCO-08: 1212. Sources: Sedlak K1 wiosna/lato 2025: kierownik dolnośląskie 15 164 zł, mazowieckie 15 000 zł, kierownik kadr i płac K1 ~12 000 (small firm) → 16 500 (large).

| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 6 500 | 8 500 | 11 500 | 14 500 | 16 500 | 17 500 | 17 500 |

Curve: **concave growth**.

#### 2.44 Project manager (kierownik projektu / Project Manager)
- Sources: Sedlak — mediana **10 080 zł** brutto. IT PM mediana 15 000 zł. Pixlab/Antal: junior 10–14 k, mid 14–25 k, senior 24–35 k.
- Curve archetype: **concave growth**, very steep in IT branch.

| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 7 500 | 9 800 | 12 500 | 15 500 | 17 500 | 18 500 | 18 800 |

#### 2.45 Bank employee (pracownik bankowy — doradca klienta)
- Type: EMPLOYEESALARY. ISCO-08: 4211/2412. Sources: Antal banking & finance 2024.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 200 | 6 200 | 7 800 | 9 200 | 10 200 | 10 800 | 11 100 | 11 200 |

Curve: **logarithmic saturation**.

#### 2.46 Insurance agent (agent ubezpieczeniowy)
- Type: predominantly **SELFEMPLOYEDINCOME** (multi-agencja JDG) but model as EMPLOYEESALARY-equivalent with strong commission variance.
- ISCO-08: 3321.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 800 | 5 800 | 7 200 | 8 500 | 9 500 | 10 000 | 10 200 | 10 100 | 9 800 |

Curve: **logarithmic saturation** with high spread.

#### 2.47 Journalist (dziennikarz)
- Type: mix UoP + B2B; ISCO-08: 2642. Pracuj/Sedlak medians 5 500–7 500 zł, senior reporter or redaktor 9–12 k.

| Age | 23 | 27 | 32 | 37 | 42 | 47 | 52 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 4 800 | 5 800 | 6 800 | 7 800 | 8 600 | 9 200 | 9 500 |

Curve: **logarithmic saturation** (declining industry).

#### 2.48 Marketing specialist (specjalista ds. marketingu)
- ISCO-08: 2431. Sources: Sedlak 2025 — "doświadczony specjalista" mediana ~7 500–9 200 zł brutto, kierownik marketingu 14–18 k.

| Age | 24 | 28 | 33 | 38 | 43 | 48 | 53 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 5 800 | 7 200 | 9 000 | 10 800 | 12 200 | 13 200 | 13 800 |

Curve: **concave growth**.

### Tech (4 professions)

#### 2.49 Software developer (programista)
- Type: ~30% UoP, ~60% B2B, ~10% other. We model as **SELFEMPLOYEDINCOME** because B2B dominates senior+ space; "gross monthly equivalent" = monthly billing minus minimum business expenses (corresponds to "PLN brutto" widełki on No Fluff Jobs B2B tier).
- Start 22 (lic) / 24 (mgr). Retire ~60 (no industry-specific regime). ISCO-08: 2512/2513/2514.
- Sources: No Fluff Jobs *Rynek pracy IT 2024*; Money.pl/Bujok 2023: junior 6–9 k UoP / 7–12 k B2B; mid 12–19 k UoP / 16–24 k B2B; senior 25–35 k.
- Curve archetype: **concave growth** with very fast junior → mid step.

| Age | 22 | 25 | 28 | 32 | 37 | 42 | 47 | 52 | 57 |
|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 8 000 | 13 000 | 17 000 | 21 000 | 24 000 | 25 500 | 25 500 | 24 500 | 22 500 |

Notes: Confidence HIGH at junior/mid (lots of NFJ data), MEDIUM at senior (small N, large variance, age-discrimination effects beyond 50).

#### 2.50 Data analyst (analityk danych)
- Type: ~50/50 UoP/B2B; model EMPLOYEESALARY. ISCO-08: 2511/2120. Sources: Sedlak (analityk biznesowy 11 540 zł mediana), NFJ 2024 (Data category PLN 12–22 k B2B).

| Age | 24 | 27 | 32 | 37 | 42 | 47 | 52 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 8 500 | 11 500 | 14 500 | 17 500 | 19 500 | 20 500 | 20 800 |

Curve: **concave growth**.

#### 2.51 IT support / system administrator (specjalista wsparcia IT / administrator)
- Sources: NFJ — admin 8–13 k. ISCO-08: 3511/3512.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 6 200 | 8 000 | 10 200 | 12 000 | 13 200 | 13 800 | 13 800 |

Curve: **logarithmic saturation**.

#### 2.52 Graphic designer (grafik / projektant graficzny)
- Type: 50/50 UoP/B2B (freelance + agency). ISCO-08: 2166/2651.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 5 200 | 6 200 | 7 500 | 8 600 | 9 200 | 9 500 | 9 500 |

Curve: **logarithmic saturation**.

### Engineering (3 professions)

#### 2.53 Civil engineer (inżynier budownictwa)
- Type: EMPLOYEESALARY (~70%) or B2B (firma projektowa); model EMPLOYEESALARY. ISCO-08: 2142.
- Sources: Sedlak inżynier budownictwa **mediana 9 120 zł** brutto (7 960–11 340); inżynier budowy 8 650; PIIB ankieta 10 764 inżynierów: wykonawcy mostowi/kolejowi ~9 700–9 900 zł netto (≈14 k brutto).
- Curve archetype: **concave growth**, peaking ~50 with kierownik budowy / projektant z uprawnieniami.

| Age | 23 | 27 | 32 | 37 | 42 | 47 | 52 | 57 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 6 500 | 8 200 | 10 500 | 12 800 | 14 500 | 15 500 | 15 800 | 15 500 |

#### 2.54 Mechanical engineer (inżynier mechanik)
- ISCO-08: 2144. Sources: Sedlak — mediana ~8 500 zł brutto for specialist; senior 12–15 k.

| Age | 23 | 27 | 32 | 37 | 42 | 47 | 52 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 6 200 | 7 800 | 9 800 | 11 800 | 13 500 | 14 500 | 14 800 |

#### 2.55 Electrical engineer (inżynier elektryk)
- ISCO-08: 2151. Sources: Zaxonsem/Sedlak — mediana **8 000–9 300 zł** brutto; SEP G1+G2+G3 → 8–12 k; senior z OZE focus 15+ k.

| Age | 23 | 27 | 32 | 37 | 42 | 47 | 52 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 6 300 | 8 000 | 10 000 | 12 200 | 14 000 | 15 200 | 15 600 |

### Self-employed professionals (5 professions)

#### 2.56 Lawyer — adwokat / radca prawny
- Type: **SELFEMPLOYEDINCOME** (kancelaria własna or partnership). Start 28 (post 5y studia + 3y aplikacja + egzamin). Retire ~67.
- ISCO-08: 2611. Sources: Sedlak — radca prawny mediana **13 540 zł** brutto (10 480–18 210); adwokat 8 180 (6 410–12 440 — lower because more solo praktykowanie); Hays 2023: junior associate 6 500–10 k, senior 40 k+.
- Curve archetype: **gamma/log-normal**.

| Age | 28 | 32 | 37 | 42 | 47 | 52 | 57 | 62 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 8 500 | 12 000 | 16 500 | 20 500 | 23 500 | 24 500 | 23 500 | 21 500 |

Notes: Top-tier Big-Law partnerzy w Warszawie 50–100+ k miesięcznie; not in median.

#### 2.57 Notary (notariusz)
- Type: SELFEMPLOYEDINCOME (notariusz powołany przez Min. Sprawiedliwości; kancelaria własna). Start 30 (po aplikacji notarialnej 2.5y). Retire 70 (statutory limit).
- ISCO-08: 2619. Sources: Sedlak mediana **10 680 zł** brutto in OBW (low because survey under-samples ownership profits); industry estimates 15–30 k typical, Warsaw 30–50 k.
- Curve archetype: **gamma/log-normal**.

| Age | 30 | 33 | 38 | 43 | 48 | 53 | 58 | 63 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 12 000 | 16 000 | 22 000 | 27 000 | 30 000 | 31 000 | 30 000 | 27 000 |

Confidence MEDIUM-LOW (limited public data; KRN does not publish income statistics).

#### 2.58 Architect (architekt)
- Type: EMPLOYEESALARY (pracownia projektowa) or SELFEMPLOYEDINCOME (own pracownia, ~age 35+); default SELFEMPLOYEDINCOME because most senior architects own.
- ISCO-08: 2161. Sources: Sedlak/Jak-zostac — mediana 6 290 zł brutto (junior); senior pracownia 10–15 k; własna pracownia z uprawnieniami 15–25 k.
- Curve archetype: **gamma/log-normal**.

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| Gross PLN | 5 500 | 7 500 | 11 000 | 14 500 | 17 000 | 18 000 | 17 500 | 16 500 |

#### 2.59 Real estate agent (pośrednik nieruchomości / agent nieruchomości)
- Type: SELFEMPLOYEDINCOME (umowa B2B z agencją + JDG). ISCO-08: 3334.
- Sources: Pracuj/Sedlak — bardzo zmienne; mediana ~7 000 zł brutto, top performers 30 k+. Strongly cyclical with rynek nieruchomości.

| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 5 500 | 7 500 | 9 500 | 11 000 | 11 500 | 11 200 | 10 500 |

Curve: **logarithmic saturation** with high variance.

#### 2.60 Tax advisor (doradca podatkowy)
- Type: SELFEMPLOYEDINCOME. Start 27 (po egzaminie KIDP). Retire ~67.
- ISCO-08: 2411. Sources: KIDP, Sedlak, Hays — junior 8–12 k, senior 18–25 k, partner 40 k+.

| Age | 28 | 32 | 37 | 42 | 47 | 52 | 57 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 9 000 | 13 000 | 17 000 | 21 000 | 23 500 | 24 500 | 24 000 |

Curve: **gamma/log-normal**.

### Agriculture (1 profession)

#### 2.61 Farmer (rolnik indywidualny — KRUS)
- Type: **SELFEMPLOYEDINCOME** (special KRUS regime). Start 18–25 (often inherits gospodarstwo). Retire 60/65 (KRUS) or earlier with renta strukturalna.
- ISCO-08: 6111/6121/6130. Sources: GUS Obwieszczenie 20.09.2024 — średni dochód 5 451 zł rocznie z 1 ha przeliczeniowego (data za 2023; obwieszczenie 22.09.2025 daje 5 429 zł za 2024). Average gospodarstwo size ~11 ha but skewed; modal 5–15 ha; 30+ ha gospodarstwa towarowe.
- Curve archetype: **hump-shaped**, but heavily depends on gospodarstwo size, which is ~static across career; primary growth comes from gradual capital investment & dopłaty CAP.
- Methodology note: GUS figure × hektary / 12 = monthly equivalent. For modal 11-ha gospodarstwo: 11 × 5 451 / 12 ≈ **5 000 zł/m** for the whole gospodarstwo (often shared by 2 osoby pracujące); per-rolnik ~3 500–5 000 zł equivalent. We use the per-gospodarstwo figure as the rolnik ICM income.

| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross PLN | 4 200 | 4 800 | 5 200 | 5 500 | 5 800 | 6 000 | 6 100 | 6 000 | 5 800 | 5 500 |

Notes: This *vastly* understates real cash flow for high-tech towarowe gospodarstwa (50+ ha sadownictwo / mleczne ~15–25 k/m equivalent). KRIR strongly disputes the GUS methodology (uses 2-year-lagged data, ignores cost inflation). KRUS składka very low (~600 zł/kwartał for ≤6 ha; pełne ~1 500 zł/kwartał beyond) — **not deducted as ZUS** in the model. Confidence LOW for individual variation; HIGH for the GUS-anchored mean.

### Senior management (3 professions)

#### 2.62 SME CEO (prezes spółki MŚP / dyrektor zarządzający)
- Type: EMPLOYEESALARY (umowa o pracę as zarząd member, often supplemented by kontrakt managerski B2B and dividend stream).
- Start 38 (post 15 yr ścieżki). Retire 65+ (often later).
- ISCO-08: 1120. Sources: Sedlak K2/D2 — dyrektor pionu D2 in pol-capital firm 38 959 zł mediana wiosna/lato 2025; CEO MŚP typowy 25–50 k.
- Curve archetype: **concave growth** with strong late peak.

| Age | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 18 000 | 25 000 | 32 000 | 38 000 | 42 000 | 43 000 | 42 000 |

#### 2.63 SME finance director / CFO (dyrektor finansowy MŚP)
- Sources: Michael Page Talent Trends 2024; Sedlak D1/D2; *Magazyn Teraz Polska* — Warszawa średnia 29 k (small firm) to 38–45 k (large); Główny Księgowy 12–20 k mid-cap, 34 k extreme cases.
- Curve archetype: **concave growth**.

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|
| Gross PLN | 14 000 | 20 000 | 27 000 | 32 000 | 35 000 | 36 000 | 36 000 |

#### 2.64 Sales director / commercial director (dyrektor sprzedaży)
- ISCO-08: 1221. Sources: Sedlak K2 ~25 k mediana mid-cap; large 35–45 k.

| Age | 32 | 37 | 42 | 47 | 52 | 57 |
|---|---|---|---|---|---|---|
| Gross PLN | 15 000 | 22 000 | 28 000 | 32 000 | 34 000 | 34 000 |

Curve: **concave growth**.

---

## 3. Income-Curve Archetypes (Polish Calibration)

The simulator uses six mathematical archetypes; below are the parameter ranges suggested for each, drawn from the empirical data above.

1. **Step-function** — used for Karta Nauczyciela (3 grade jumps + wysługa accrual), służba cywilna (mnożnik kwoty bazowej + dodatek służby cywilnej), mundurowi (kwota bazowa × mnożnik + wysługa 2/1/2/2/35% schedule), and judges/prosecutors (5-year automatic stage advancement). Fit as: y(t) = sum of a base-multiplier step function plus a near-linear wysługa (1%/yr cap 20%, then 2% co 2 lata cap 35% for mundurowi). **Step magnitudes**: teachers 12–20% per grade; police kwota-bazowa increments ~+10–20%/yr post-2024; judge mnożnik increases ~5–10% every 5 years.

2. **Logarithmic saturation** — fits most blue-collar trades and many mid-skill office roles. Form: y(t) = y0 + A · ln(1 + (t − tstart)/τ), with A ≈ 4 000–6 000 zł and τ ≈ 6–10 years for trades, A ≈ 6 000–8 000 zł and τ ≈ 8–12 years for white-collar saturation cases.

3. **Concave growth** — engineering, finance, white-collar managers, marketing. Form: y(t) = ymax · (1 − exp(−(t−tstart)/τ)) + y0, with τ ≈ 12–15 years and ymax/y0 ratio of 2.5–4.0. Strongest in IT/finance.

4. **Gamma / log-normal** — self-employed doctors, lawyers, dentists, notaries, consultants. Form: y(t) ∝ (t−tstart)^k · exp(−(t−tstart)/θ). Peak typically 18–22 years post career-start, then mild decline (book of clients ages out, energy declines).

5. **Hump-shaped (physical decline)** — physical trades (mason, plumber late career, truck driver), farmers in towarowe model. Quadratic or skew-normal with peak ~age 42–48 and ~15–25% decline by age 60.

6. **Near-linear** — low-skill service (retail, hairdresser, factory floor, warehouse, kitchen helper). Slope tightly bounded by minimum-wage growth (~7–10%/yr nominal in 2023–2025) plus a tiny experience premium (~1%/yr). Effectively pinned to płaca minimalna trajectory.

---

## 4. Key Polish Parameters

### Retirement ages by regime

- **Standard ZUS regime**: women 60, men 65 (ustawa o emeryturach i rentach z FUS, after the 2017 reversal of the 2012 law). Possibility of łączenie with częściowa emerytura. Pension ≈ accumulated capital / e (life-expectancy denominator).
- **Mundurowi (police, military, fire service, prison service, border guard, ABW, SOP)**: emerytura mundurowa po 25 latach służby (no minimum age before 2013; mixed system for those who joined after 1 stycznia 2013 with min. age 55). In practice retirements 45–55 are common; pensjonaty start at 40% of last uposażenie + 2.6% per additional year, capped at 75%.
- **Sędziowie i prokuratorzy**: stan spoczynku at 65 (ZAW: 60 for women based on choice). Receive 75% of last wynagrodzenie zasadnicze + dodatek wysługi for life.
- **Górnicy (miners)**: emerytura górnicza after 25 yrs underground or 20 yrs in szczególnie trudnych warunkach (ustawa o emeryturach górniczych) — typical retirement 50–55.
- **Nauczyciele**: emerytura kompensacyjna under 30+ years pedagogical service (W ≥ 55, M ≥ 60). Karta Nauczyciela also gives nauczycielskie świadczenie kompensacyjne for teachers in certain settings.
- **KRUS — rolnicy**: women 60, men 65, but with the proviso of having paid KRUS for ≥ 25 yrs and having transferred the gospodarstwo. Renta strukturalna previously allowed earlier exit for those handing the farm to a successor.

### Wage indexation

Poland has **no automatic universal wage indexation** comparable to Belgium's "indexation automatique". Instead:
- **Minimum wage** (płaca minimalna) is set politically each year via rozporządzenie RM, statutorily required to keep pace with inflation but historically often raised faster (4 666 zł in 2025 = +8.5% on Jul 2024).
- **Public sector**: Annual budgetary "wskaźnik wzrostu wynagrodzeń w państwowej sferze budżetowej" (set at +20% in 2024 for mundurowi/służba cywilna and +30% for nauczyciele as a one-off catch-up; +5% in 2025; ~+3% in 2026).
- **Pensions ("waloryzacja emerytur")**: Annual mechanical formula = inflation + 20% of real-wage growth, applied 1 March; +12.12% w 2024, +5.82% in 2025.
- **Healthcare**: Mechanical link via ustawa o najniższym wynagrodzeniu — collar = współczynnik × przeciętne wynagrodzenie y-1 (year-prior).
- **Judges/prosecutors**: Mechanical link to GUS Q2 prev-year (re-anchored 2024 after Trybunał Konstytucyjny ruling; +14.7% in 2025).
- **Private sector**: No mechanical indexation; collective-bargaining coverage in Poland is among the lowest in EU (~13% of workers under układ zbiorowy). Most wage growth is firm-by-firm, hot-labour-market driven.

### 13th salary ("trzynastka") and bonuses

- Mandatory **dodatkowe wynagrodzenie roczne (DWR / "trzynastka")** for the entire **państwowa sfera budżetowa**: civil servants, teachers, mundurowi, judges, prosecutors. Calculated as 8.5% of annual gross uposażenia; effectively a ~one-month bonus paid by 31 March of following year.
- Private sector: NOT mandatory. ~30–40% of medium/large private employers pay a "premia roczna" or "bonus roczny" (1–2 monthly salaries), usually tied to KPIs. Christmas/Easter bonuses (paczki, świadczenia ZFŚS) are common but small (200–1 000 zł).
- IT B2B: typically no bonus, but contracts often have higher base.

### Regional wage variation (% above/below national mean)

- **Mazowieckie (Warsaw)**: +35–45% above national mean for white-collar; +15–25% for blue-collar (rents offset).
- **Dolnośląskie (Wrocław)** and **Małopolskie (Kraków)**: +10–20% white-collar; +5–10% blue-collar.
- **Pomorskie (Gdańsk/Trójmiasto)**: +10–15%.
- **Wielkopolskie (Poznań)**: +5–10%.
- **Śląskie**: roughly at average; mining-town skew above (Górniczy ~13 100 zł 2024 average).
- **Świętokrzyskie, Podkarpackie, Lubelskie, Podlaskie, Warmińsko-Mazurskie**: −15 to −25% below national mean.
- Rural wsie generally −20 to −30% relative to nearest city.

### Polish minimum wage (płaca minimalna)

- 1 Jan 2024: **4 242 zł** brutto / 27,70 zł godz. (~3 222 zł netto)
- 1 Jul 2024: **4 300 zł** brutto / 28,10 zł godz. (~3 262 zł netto)
- 1 Jan 2025: **4 666 zł** brutto / 30,50 zł godz. (~3 511 zł netto)
- Projected 1 Jan 2026: ~4 880–5 000 zł.

The płaca minimalna serves as the floor for the lowest curves in this dataset (retail, hairdresser, factory worker, sprzedawca, kasjer) and rises faster than mean wage growth, compressing the bottom of the distribution.

### National average gross monthly wage (przeciętne wynagrodzenie)

- **Gospodarka narodowa** (whole economy) 2024: **8 181,72 zł** brutto (announced 11 Feb 2025).
- **Sektor przedsiębiorstw** (enterprise sector, ≥10 employees) 2024 average: ~8 500 zł, rising to 9 107 zł in Dec 2024.
- Public sector average 2024: 9 330,02 zł; private sector: 7 715,71 zł.
- Best-paid sections: Informacja i komunikacja 13 432 zł; Górnictwo i wydobycie 13 112 zł; Działalność finansowa i ubezpieczeniowa 12 615 zł.

### Income-type tax/contribution treatment (brief)

- **Umowa o pracę → EMPLOYEESALARY**: Employee ZUS ~13.71% of gross (emerytalne 9.76% + rentowe 1.5% + chorobowe 2.45%) + zdrowotne 9% + PIT 12% (próg 1) / 32% (próg 2 above 120 000 zł); kwota wolna 30 000 zł.
- **Służba cywilna / mundurowi / sędziowie → CIVILSERVANT**: Civil service members pay full ZUS as employees. Mundurowi and judges do **NOT** pay ZUS — only PIT and 9% zdrowotna. They have their own pension regime (mundurowa / stan spoczynku). This is critical for the simulator: same brutto figure → very different netto for these groups.
- **B2B / JDG / samozatrudnienie → SELFEMPLOYEDINCOME**: ZUS preferential first 2.5y (ulga na start 6m + mały ZUS 24m → ~360–1 200 zł/m); after that "duży ZUS" ~1 700 zł/m + zdrowotna scaling with income (4.9% on liniowy / 9% on skala); PIT 12/32% (skala) or 19% (liniowy) or ryczałt 8.5/12/15% depending on PKD.
- **KRUS for farmers**: Fixed quarterly contribution ~600–1 500 zł based on hektary przeliczeniowe; no income-tax on farm income (special "podatek rolny" calculated per hektar). The farm income line in this dataset thus represents *gross declared dochód*, and the typical farmer's effective tax+contribution wedge is < 10% of declared income.

---

## 5. Confidence Levels and Data Quality Assessment

### HIGH confidence (regulatory / barema-anchored)

Curves where the level is essentially a deterministic function of statutory formulas and a few tabular multipliers. The model can fit these almost exactly given a recent budget law:

- 2.9–2.13 Teachers (Karta Nauczyciela rozporządzenie z 19.02.2024)
- 2.15 Police (rozp. MSWiA 24.03.2024)
- 2.16 Firefighter PSP (rozp. MSWiA 13.09.2021)
- 2.17 Soldier (rozp. MON 16.02.2024 + 21.03.2025)
- 2.18 Judge (Prawo o ustroju sądów powszechnych art. 91)
- 2.19 Prosecutor (Prawo o prokuraturze)
- 2.20 Civil servant (rozp. PRM stanowiskowo-płacowe)
- 2.1 Nurse — minimum / 2.6 Pharmacist — minimum / 2.7 Physiotherapist — minimum / 2.8 Midwife — minimum (ustawa o najniższym wynagrodzeniu w podmiotach leczniczych)
- 2.2 Care aide / orderly (statutory + płaca minimalna anchor)
- 2.3 GP and 2.4 Specialist doctor — *minimum (rezydentura) only*

### MEDIUM confidence (large salary surveys, n > 1 000)

Where the median is well-pinned but individual variance is large, and Sedlak/Hays/Antal/NoFluffJobs have published recent data:

- 2.21–2.29 Trades and foreman
- 2.30–2.35 Industrial and logistics
- 2.36–2.40 Service sector
- 2.41–2.48 White-collar office
- 2.49–2.52 Tech roles
- 2.53–2.55 Engineering
- 2.45 Bank employee, 2.14 Municipal clerk

### LOWER confidence (sparse / hidden data)

Self-employed earners, where most income flows through B2B, dividend, or kancelaria, and salary surveys under-sample owners:

- 2.3 GP after rezydentura (kontrakty undeclared in surveys)
- 2.4 Specialist doctor — upper tail
- 2.5 Dentist — privatna praktyka
- 2.56 Lawyer — partnership tier
- 2.57 Notary (KRN does not publish income data)
- 2.58 Architect — własna pracownia
- 2.59 Real estate agent (highly cyclical)
- 2.60 Tax advisor — partnership tier
- 2.61 Farmer (huge variance by gospodarstwo size and branch; GUS figure is an average that few rolnicy actually realize)
- 2.62–2.64 Senior management (variable bonus + dividend stream)

For these, the anchor table should be treated as the *median path*, and the simulator should sample from a wide log-normal distribution around it (σ ≈ 0.3–0.5 in log-space).

### Data caveats

- The GUS *Struktura wynagrodzeń* survey covers only **podmioty ≥ 10 osób**, missing a large chunk of micro-firms and self-employed; it also presents data on a **przeliczenie na pełny wymiar** basis, so part-timers' actual cash income is lower than the headline.
- Sedlak data is self-reported via OBW; younger and IT respondents over-represented; ageing professions (e.g. nurses 50+) under-represented.
- Healthcare *minimum* tables understate realized income substantially because most senior doctors work under multiple contracts including B2B umowy z NFZ; the *Prawo.pl* anecdotes (urolog Warszawa 100 k) show how wide the upper tail is.
- For curves marked "interpolated" (italicized in this report's anchor tables), we use the curve archetype to bridge between the anchored points: log-fit for logarithmic saturation, gamma-shape for self-employed gammas, etc. Where only 2–3 anchors exist, the simulator should **not** treat intermediate ages as observed data.

---

## 6. Conclusion

Polish gross income trajectories are dominated by three structural forces that distinguish them from the Belgian benchmark:

1. **Strong post-2022 statutory catch-up in the public sector.** The 2024 budget law's +20%/+30% one-off uplift for mundurowi/civil-servants/teachers, together with the mechanical re-anchoring of judge/prosecutor pay to GUS Q2 average (interrupted 2021–2023, restored 2024), produced step-functions that *override* normal experience curves in 2024–2025. Any simulator calibrated on pre-2024 data will materially under-predict government-sector incomes for the near future.

2. **Bimodal labour market in healthcare, IT, and law.** The same job description (lekarz specjalista, programista, radca prawny) can generate radically different income streams depending on whether the person is on UoP (statutory floor 10–12 k) or B2B/kontrakt (effective 25–60 k). The dataset deliberately uses two curve shapes for these professions: a logarithmic-saturation EMPLOYEESALARY backbone, and an optional gamma/log-normal SELFEMPLOYEDINCOME branch the simulator can switch into around age 30–35.

3. **Fast minimum-wage compression at the bottom and high-end private-sector divergence at the top.** With płaca minimalna up from ~3 010 zł (Jan 2022) to 4 666 zł (Jan 2025) — a 55% nominal jump in three years — the bottom 25% of jobs (retail, kasjer, kelner, fryzjer junior, pomoc kuchenna, sprzątaczka) have nearly identical near-linear curves pinned to płaca minimalna growth, while top-decile IT and finance roles have raced ahead at 8–14% annual real growth. The Polish income distribution is therefore *less* dispersed at the bottom and *more* dispersed at the top than five years ago.

4. **Special pension regimes shorten the income horizon for ~12% of workers.** Mundurowi (police, military, fire, prison, border guard) typically retire on emerytura mundurowa at 45–50 with ~75% of last uposażenie, then often start a second civilian career. Górnicy retire 50–55. Sędziowie enter stan spoczynku at 65 with 75% of base wynagrodzenie for life. Nauczyciele have access to świadczenia kompensacyjne. KRUS rolnicy are entirely outside the ZUS system. The simulator must handle these regimes separately because the post-active-career income trajectory is qualitatively different from the standard ZUS retiree.

5. **Regional variance is larger and less structured than in Belgium.** Warsaw premium of 30–45% for white-collar, and Eastern-Polish discount of 15–25%, are the dominant drivers; the simulator should expose a region multiplier rather than fitting separate curves per voivodeship.

6. **No automatic indexation outside healthcare, judges, and pensions.** Wage growth in the private sector and self-employment is driven by hot-labour-market dynamics, not by automatic CPI clauses. Simulator users wishing to project forward should scenario-test using GUS forecasts of przeciętne wynagrodzenie growth (5–8% nominal/yr in the central path for 2026–2028 per NBP and Min. Finansów).

The 50-profession dataset above provides anchor points sufficient to fit each of the six archetypes within the ICM framework. For each profession, **2–4 anchor values are sourced from official tables, large salary surveys, or sectoral reports**; the remaining points in each age table are interpolated using the curve archetype noted in the entry. Confidence is HIGH for the regulatory-anchored public sector, MEDIUM for private-sector employed roles backed by Sedlak/Hays surveys, and LOWER for self-employed top-earners where Polish data is structurally incomplete.