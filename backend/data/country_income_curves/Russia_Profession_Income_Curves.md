# Russian Lifecycle Income Dataset for the Intertemporal Capital Model (ICM)
**Reference year: 2025 / early 2026 | All figures: gross monthly RUB (начисленная заработная плата, до НДФЛ)**

## Introductory parameters

Russia's national average gross monthly wage (среднемесячная номинальная начисленная заработная плата, полный круг организаций) reached **100,360 ₽** for full-year 2025 — the first time it exceeded the 100,000-ruble threshold, +13.5% YoY in nominal terms and +4.4% in real terms (Rosstat, reported by Kommersant 21.01.2026 and Minister of Labour Anton Kotyakov). December 2025 alone (with bonuses and 13th salaries) reached **139,727 ₽**. Median wage, however, was only **56,443 ₽** in 2024 (Rosstat) — roughly 56% of the mean, reflecting deep wage inequality. The SberIndex median (net of NDFL) ranged from 55,845 ₽ (Feb 2025) to 70,919 ₽ (Dec 2025) and reached 61,972 ₽ in Feb 2026. Unemployment hit an all-time record low of **2.1% in December 2025** (Rosstat, since the series began in 1994), edging up to 2.2% in January 2026 — the tight labour market is the dominant force behind 2023–2025 wage growth.

**Minimum wage (МРОТ):** 22,440 ₽ in 2025; **27,093 ₽ from 1 Jan 2026** (+20.7%, Federal Law 429-FZ of 28 Nov 2025); target 35,000 ₽ by 2030 (Putin presidential decree). Moscow regional minimum is 39,730 ₽ in 2026.

**Personal income tax (НДФЛ):** From 1 Jan 2025 Russia abandoned the flat 13% in favour of a five-bracket progressive scale: 13% / 15% / 18% / 20% / 22% (the top rate applies above 50 million RUB/yr). All figures in this dataset are GROSS (pre-NDFL).

**Pension reform timeline (2018 reform, fully phased by 2028):** standard retirement age in 2026 = **~64 men / 59 women** (rising 6 months/year from 60M/55F in 2018). Final ages by 2028: 65M / 60F. Privileged categories: military and MVD/Росгвардия — pension after 20 years of service (typical exit age 40–50); firefighters/МЧС — after 25 years; Spisok 1 (underground miners, hot-shop metallurgists) — pension at 50 with 10 years of qualifying service; Spisok 2 — 55M/50F; teachers/doctors — early "досрочная" pension after 25 years pedagogical / 25–30 years medical service.

**Putin "May Decrees" (Указ № 597 от 07.05.2012)** remain the binding wage anchor for the budget sector. Targets: **200% of regional average** for doctors with higher medical education, university faculty (ППС), and research scientists; **100% of regional average** for school teachers, kindergarten teachers, mid-level medics (nurses), junior medics, social workers, cultural workers. Per the Ministry of Science and Higher Education 2024 report (TASS): the 200%-target for university faculty was met in 84 of 89 subjects in 2024 (avg ППС wage rose from 124,900 to 136,500 ₽; researchers from 147,000 to 155,700 ₽).

**Sectoral gradient (Rosstat May 2025 / 2025 averages):** oil & gas extraction 225,899 ₽; fishing 209,684 ₽; tobacco 191,879 ₽; finance & insurance 187,831 ₽ (full-year avg in sector: 218,900 ₽); IT/telecoms 171,778 ₽; healthcare 81,726 ₽; education 71,345 ₽; hospitality & food service 61,900 ₽.

**Regional variation:** Moscow average wage 2024 = **162,124 ₽** (Rosstat, CEIC series RU.GC008 — at the 2024 national average of 89,069 ₽, Moscow stood +82% above the national mean); Chukotka 214,600 ₽ (Rosstat, via Yandex Realty/SberIndex 2025) — by April 2025 this had reached 223,000 ₽; YaNAO 163,900 ₽ and Magadan Region 153,760 ₽ in 2024 (Rosstat/CEIC), with both Chukotka and Magadan exceeding 200,000 ₽ in 2025 (Izvestia, 23.02.2026, citing EMISS/Rosstat). At the bottom end: Chechnya 46,181 ₽, Dagestan 49,661 ₽, Ingushetia 50,390 ₽ — roughly 50% below national mean. Northern районные коэффициенты of 1.15–2.0 plus полярные надбавки up to 80% double effective wages in the Far North. This dataset uses **national averages**; for a Moscow profile, multiply by approximately 1.6–1.8; for the Far North, by 1.5–2.0.

**Structural caveats specific to Russia:**
1. Large grey economy — actual income in trades (construction, hairdressing, repair, taxi, agriculture) is materially higher than Rosstat figures due to cash payments "в конвертах". Confidence on these is **low–medium**.
2. 2022 sanctions-driven restructuring sharply lifted IT wages (import substitution) and compressed Western-aligned consultancies.
3. Chronic labour shortage (record 2.1% unemployment in Dec 2025) drove strong 2023–2025 nominal growth, especially in construction. Moscow construction sector wages grew +21% over 11 months of 2024 (RBC, citing Rosstat, 04.03.2025), and painter/plasterer wages rose 1.5× ("в полтора раза") in a year per Izvestia, July 2025 citing Rosstat April 2025 data; SuperJob reported the broader construction sector at +40% in 2025. Growth decelerated mid-2025 (stagflation signals).
4. Budget sector wages are tightly indexed to regional averages via Указ 597 — they follow, not lead, the national wage curve.

---

## Methodology

Wage levels and curves were triangulated from:
- **Rosstat** Labour Market section (rosstat.gov.ru/labor_market_employment_salaries) — average accrued monthly wages by OKVED activity (2024 final, 2025 monthly releases through Dec 2025) and by employee category (биеннале survey of professional pay).
- **Указ № 597** ratio anchors for budget-sector professions (teachers/doctors/professors/cultural workers).
- **HeadHunter (hh.ru) "Индекс HeadHunter"**, hh.ru Career profession pages, and SuperJob.ru salary indices for private-sector and tech roles.
- **GorodRabot.ru** and **DreamJob.ru** aggregate vacancy-offer and self-reported salary data, used cross-checked with Rosstat.
- **Habr Career "Зарплаты IT-специалистов H2 2025"** (52,123 self-reported salaries) for software/data/design grades.
- **Ministry of Defence**: ФЗ № 306-ФЗ; Постановление Правительства № 992; oklad tables indexed +7.6% from 1 Oct 2025 (Постановление № 683 от 02.08.2025).
- **MVD denezhnoe dovolstvie**: ФЗ № 247-ФЗ; Постановление № 878; +7.6% indexation 1 Oct 2025.
- **Federal Fund of Compulsory Medical Insurance (ФОМС)** report by chairman Ilya Balanin to State Duma (2025): doctor avg 147,000 ₽; средний медперсонал 71,000 ₽; младший — 60,000 ₽.
- **Industry datasets** for oil & gas (iadevon.ru on HMAO), RZhD (RIA Novosti, ria.ru/20241018) for railway workers, Sber/Sberbank internal HR reports.
- **Sberindex** for age-curve shape calibration.

Age curves are stylised lifecycle paths consistent with Russian career structures (university until 22–24, ordinatura adds 2 yrs for medical specialists, длинная карьера without large pension wealth incentive to retire). Where the May Decrees fix a salary as a ratio of the regional average, the curve flattens to a step-function tracking that ratio.

---

## Curve archetypes used

1. **Step-function (barema-style):** Civil servants, military, police, judges. Sharp increments at promotion in rank/выслуга.
2. **Logarithmic saturation:** Tech, finance, marketing — fast early growth, plateau at senior/lead grade.
3. **Concave growth:** Doctors, university faculty, accountants — continued growth through 50s.
4. **Gamma / log-normal (self-employed):** Notaries, lawyers, architects, real-estate agents, GPs in private practice — peak 48–55, then decline.
5. **Hump-shaped:** Construction trades, machine operators, drivers — physical wear-out reduces earnings after 50.
6. **Near-linear / flat:** Cashiers, salespeople, low-skill services, junior medics — minimal lifecycle growth.

---

## Profession dataset (58 entries grouped by sector)

### A. HEALTHCARE (8)

**1. Nurse (Russian: Медсестра / Медицинская сестра)**
- Employment type: CIVILSERVANT | Start age: 20 (medical college) | Retirement: 55 (досрочная via 25 лет медстажа) / 59 standard
- Source: Rosstat 2025 healthcare avg 81,726 ₽; ФОМС chairman Balanin: «средний медицинский персонал — 71,000 ₽» (Medvestnik/Oka.fm 2025); Указ 597 anchor = 100% regional avg
- Curve shape: Near-linear with mild concave — barema with minor выслуга steps
- Table (₽/mo): 20: 38,000 | 25: 48,000 | 30: 58,000 | 35: 66,000 | 40: 72,000 | 45: 75,000 | 50: 76,000 | 55: 77,000

**2. Care aide / orderly (Russian: Санитар / Младший медицинский персонал)**
- Employment type: CIVILSERVANT | Start age: 19 | Retirement: 59
- Source: ФОМС: младший медперсонал 60,000 ₽ avg 2025; Указ 597 anchor = 100% regional avg
- Curve shape: Near-linear (flat)
- Table: 19: 32,000 | 25: 45,000 | 30: 55,000 | 35: 58,000 | 40: 60,000 | 45: 61,000 | 50: 62,000 | 55: 62,000 | 59: 62,000

**3. General practitioner / Участковый терапевт (Russian: Врач-терапевт участковый)**
- Employment type: CIVILSERVANT | Start age: 24 (6 yrs medvuz + ordinatura) | Retirement: 64
- Source: ФОМС: средний доход врача 147,000 ₽ (2025); Rosstat healthcare 81,726 ₽; Минздрав participates in Указ 597 (200% regional avg)
- Curve shape: Concave growth
- Table: 24: 60,000 | 25: 65,000 | 30: 95,000 | 35: 125,000 | 40: 150,000 | 45: 165,000 | 50: 175,000 | 55: 178,000 | 60: 180,000 | 64: 180,000

**4. Specialist doctor / Врач-специалист (Russian: Врач-специалист, хирург/кардиолог и др.)**
- Employment type: CIVILSERVANT (state hospital) — most also moonlight in частная клиника | Start age: 26 | Retirement: 65
- Source: ФОМС 147,000 ₽ avg; kp.ru: московский врач-специалист 200,000+ ₽; private clinic incomes substantially higher
- Curve shape: Concave — extended growth from accumulating private practice
- Table: 26: 80,000 | 30: 130,000 | 35: 175,000 | 40: 215,000 | 45: 245,000 | 50: 265,000 | 55: 275,000 | 60: 280,000 | 65: 275,000

**5. Pharmacist (Russian: Фармацевт / Провизор)**
- Employment type: EMPLOYEESALARY (private chains: Будь Здоров, Ригла, 36.6) | Start age: 23 | Retirement: 59
- Source: GorodRabot 2025: 63,950 ₽; hh.ru Moscow vacancy floors 88,000–130,000 ₽ for провизор
- Curve shape: Logarithmic saturation
- Table: 23: 50,000 | 25: 58,000 | 30: 70,000 | 35: 78,000 | 40: 82,000 | 45: 84,000 | 50: 85,000 | 55: 85,000 | 59: 85,000

**6. Physiotherapist (Russian: Врач-физиотерапевт)**
- Employment type: CIVILSERVANT (state polyclinic) / private | Start age: 25 | Retirement: 64
- Source: GorodRabot 2025: 67,786 ₽ (national); Moscow 121,311 ₽
- Curve shape: Concave
- Table: 25: 55,000 | 30: 80,000 | 35: 100,000 | 40: 115,000 | 45: 125,000 | 50: 130,000 | 55: 130,000 | 60: 130,000 | 64: 130,000

**7. Dentist (Russian: Стоматолог)**
- Employment type: SELFEMPLOYEDINCOME / частная практика (most operate as ИП or in private clinics) | Start age: 25 | Retirement: 62
- Source: GorodRabot 2025: 103,686 ₽; Rosstat aggregate doctor avg 121,000 ₽; ортопед 155,000 ₽, имплантолог 270,000 ₽ (Moscow)
- Curve shape: Gamma / log-normal — peak around 50
- Table: 25: 80,000 | 30: 140,000 | 35: 190,000 | 40: 220,000 | 45: 240,000 | 50: 250,000 | 55: 245,000 | 60: 230,000 | 62: 220,000

**8. Veterinarian (Russian: Ветеринарный врач)**
- Employment type: SELFEMPLOYEDINCOME / EMPLOYEESALARY | Start age: 23 | Retirement: 62
- Source: rostbk.com 2025: ветврач для КРС до 100,000 ₽; Avito 2025 vet specialist offers 70–120 thousand ₽
- Curve shape: Concave
- Table: 23: 45,000 | 25: 55,000 | 30: 75,000 | 35: 90,000 | 40: 100,000 | 45: 105,000 | 50: 110,000 | 55: 110,000 | 60: 108,000

### B. EDUCATION (4)

**9. Primary-school teacher (Russian: Учитель начальных классов)**
- Employment type: CIVILSERVANT | Start age: 22 | Retirement: досрочная at ~47 with 25 yrs ped. stage / 59 standard
- Source: Rosstat 2025 education sector 71,345 ₽; school teachers in particular ≈63,000 ₽ (RIA / Kuzbass.media); Указ 597 anchor = 100% regional avg (achieved 92–152% in 2024 per Skillbox)
- Curve shape: Step-function — barema with classification and выслуга steps
- Table: 22: 38,000 | 25: 48,000 | 30: 58,000 | 35: 64,000 | 40: 68,000 | 45: 70,000 | 50: 70,000 | 55: 70,000 | 59: 70,000

**10. Secondary-school teacher (Russian: Учитель средней школы / Учитель-предметник)**
- Employment type: CIVILSERVANT | Start age: 22 | Retirement: 47 досрочная / 59 standard
- Source: Rosstat 2025 school avg ≈63,000 ₽ on a ставка; in practice teachers work 1.45 ставки on average to achieve regional average (kp.ru/Skillbox)
- Curve shape: Step-function
- Table: 22: 40,000 | 25: 52,000 | 30: 62,000 | 35: 68,000 | 40: 72,000 | 45: 75,000 | 50: 75,000 | 55: 75,000 | 59: 75,000

**11. Kindergarten teacher (Russian: Воспитатель детского сада)**
- Employment type: CIVILSERVANT | Start age: 20 (pedcollege) or 22 | Retirement: 49 досрочная / 59 standard
- Source: Rosstat H1 2024: 55,645 ₽ avg (pedsovet.org); 2025 indexed to ≈62,000 ₽; Указ 597 anchor = 100% regional avg
- Curve shape: Step-function (flat barema)
- Table: 20: 35,000 | 25: 45,000 | 30: 55,000 | 35: 60,000 | 40: 63,000 | 45: 64,000 | 50: 65,000 | 55: 65,000

**12. University professor / Преподаватель вуза (Russian: Преподаватель вуза / Доцент / Профессор)**
- Employment type: CIVILSERVANT | Start age: 25 | Retirement: 65 (often extended on contract)
- Source: Минобрнауки/TASS 2024 report: ППС avg 136,500 ₽ (+9.3% YoY); researchers 155,700 ₽; Указ 597 anchor = 200% regional avg, achieved in 84/89 subjects in 2024
- Curve shape: Concave (степень → звание progression)
- Table: 25: 55,000 (ассистент) | 30: 85,000 (старший преп.) | 35: 115,000 (доцент c к.н.) | 40: 140,000 | 45: 165,000 (профессор, д.н.) | 50: 180,000 | 55: 190,000 | 60: 195,000 | 65: 195,000

### C. PUBLIC SECTOR / CIVIL SERVANTS (10)

**13. Police officer / Полицейский (Russian: Сотрудник МВД — оперуполномоченный / участковый)**
- Employment type: CIVILSERVANT | Start age: 21 | Retirement: 45 (military-pension after 20 yrs выслуги, mid-50s if extended)
- Source: МВД oklad tables (ФЗ № 247-ФЗ, ПП № 878) +7.6% from 1.10.2025; structure = оклад по должности (18–25k) + оклад по званию + надбавки; typical young оперуполномоченный capital: 60–80,000 ₽; experienced major in Moscow: 90–130,000 ₽
- Curve shape: Step-function (звание / выслуга steps)
- Table: 21: 55,000 | 25: 70,000 | 30: 85,000 | 35: 100,000 | 40: 115,000 | 45: 125,000

**14. Firefighter / Пожарный (Russian: Пожарный МЧС)**
- Employment type: CIVILSERVANT (МЧС, денежное довольствие) | Start age: 20 | Retirement: 45 (after 25 yrs service, Spisok 2 досрочная) / 50–55
- Source: МЧС via NGS55/E1 (2025): ФПС сотрудник avg 53,970 ₽ in 2024; civilian работник ФПС 46,352 ₽; +5.1% from 1.10.2024 +7.6% from 1.10.2025 → 2025 avg ≈60,000 ₽; полковник Moscow up to 85,000+ ₽; structure per ПП № 128 от 16.02.2013
- Curve shape: Step-function
- Table: 20: 45,000 | 25: 55,000 | 30: 67,000 | 35: 78,000 | 40: 88,000 | 45: 95,000

**15. Soldier / Military officer / Военнослужащий по контракту (Russian: Военнослужащий-контрактник)**
- Employment type: CIVILSERVANT (Минобороны) | Start age: 22 (after военный вуз) | Retirement: 45 (military pension after 20 yrs выслуги)
- Source: ФЗ № 306-ФЗ; ПП № 992; oklad tables +7.6% from 1.10.2025 (ПП № 683 от 02.08.2025); typical contract officer ОДС: лейтенант ~80–90k, капитан 110k, майор 130–150k, подполковник 170+. Add надбавки за выслугу 10–40%, секретность, особые условия — actual take-home substantially higher in 2022–2025 due to SVO supplements
- Curve shape: Step-function
- Table: 22: 80,000 (лейтенант) | 25: 100,000 (ст. лейт.) | 30: 130,000 (капитан) | 35: 160,000 (майор) | 40: 200,000 (подполковник) | 45: 240,000 (полковник)

**16. Municipal clerk / Государственный гражданский служащий (Russian: Государственный гражданский служащий / Чиновник муниципалитета)**
- Employment type: CIVILSERVANT | Start age: 22 | Retirement: 65 men / 63 women (госслужащие later retirement)
- Source: Голубева/RIA Oct 2025: индексация госслужащих, СК, прокуратуры +4.5% from 1.10.2025; typical region municipal employee 55–80,000 ₽; Moscow госслужащий 120–180,000 ₽
- Curve shape: Step-function (классные чины + выслуга)
- Table: 22: 42,000 | 25: 55,000 | 30: 70,000 | 35: 82,000 | 40: 92,000 | 45: 100,000 | 50: 105,000 | 55: 110,000 | 60: 115,000 | 65: 115,000

**17. Judge / Судья (Russian: Судья районного / арбитражного суда)**
- Employment type: CIVILSERVANT (особый статус) | Start age: 30 | Retirement: 70 (constitutionally extended, mandatory retirement)
- Source: BDEX 2025: судья avg 351,370 ₽; t-j.ru: районный судья 150–200k, областной 250–350k, ВС ~500k+; structure = должностной оклад + квалификационный класс + выслуга + 50% за классный чин
- Curve shape: Concave growth
- Table: 30: 180,000 | 35: 240,000 | 40: 300,000 | 45: 360,000 | 50: 410,000 | 55: 450,000 | 60: 480,000 | 65: 500,000 | 70: 500,000

**18. Postal worker / Почтальон (Russian: Почтальон / Оператор почтовой связи)**
- Employment type: EMPLOYEESALARY (Почта России — АО, formally not госслужба) | Start age: 19 | Retirement: 59
- Source: GorodRabot 2025: 32,985 ₽ (lowest of any major profession); DreamJob: 31,000 ₽ на руки; оператор почтовой связи 36,000 ₽
- Curve shape: Near-linear (flat)
- Table: 19: 25,000 | 25: 30,000 | 30: 33,000 | 35: 35,000 | 40: 36,000 | 45: 37,000 | 50: 37,000 | 55: 37,000 | 59: 37,000

**19. Train conductor / Проводник РЖД (Russian: Проводник пассажирского вагона)**
- Employment type: EMPLOYEESALARY (РЖД) | Start age: 20 | Retirement: 55 (Spisok 2) / 59
- Source: visasam.ru/RZD 2025–2026: проводник avg 62,000 ₽; контролёр пригородный 70,000 ₽; среднеотраслевая в РЖД 104,200 ₽ end 2025
- Curve shape: Step-function (РЖД tariff grid)
- Table: 20: 45,000 | 25: 55,000 | 30: 62,000 | 35: 68,000 | 40: 72,000 | 45: 75,000 | 50: 75,000 | 55: 75,000

**20. Bus driver / Водитель автобуса (Russian: Водитель автобуса)**
- Employment type: EMPLOYEESALARY (Мосгортранс, муниципальные АТП) | Start age: 22 | Retirement: 55 (Spisok 2) / 59
- Source: Mosgortrans press release (mosgortrans.ru, 02.09.2024): «С начала года зарплата водителей выросла на 31%»; Avito Работы (Артём Егоренков, Director of Category "Taxi, transport and logistics") reported all-driver average wages in 2024 reached 108,968 ₽, +24% YoY; hh.ru 2025 Moscow 80,000–120,000 ₽; regional 50,000–75,000 ₽
- Curve shape: Hump-shaped (physical wear-out)
- Table: 22: 55,000 | 25: 65,000 | 30: 78,000 | 35: 85,000 | 40: 88,000 | 45: 88,000 | 50: 85,000 | 55: 80,000

**21. Metro driver / Машинист метро (Russian: Машинист электропоезда метрополитена)**
- Employment type: EMPLOYEESALARY (Московский / Петербургский метрополитен, ГУП) | Start age: 22 | Retirement: 55 (Spisok 1) / 59
- Source: DreamJob: Москва ≥135,000 ₽ на руки; СПб 200,000 ₽; Rambler 2026: Moscow metro vacancies from 161,000 ₽; БАМ + надбавки 200,000+ ₽; класс 1 +25% к тарифу
- Curve shape: Step-function with classification gain
- Table: 22: 100,000 | 25: 130,000 | 30: 160,000 | 35: 180,000 | 40: 195,000 | 45: 200,000 | 50: 200,000 | 55: 200,000

**22. Tax inspector / Налоговый инспектор ФНС (Russian: Сотрудник ФНС / Налоговый инспектор)**
- Employment type: CIVILSERVANT (госслужащий ФНС) | Start age: 22 | Retirement: 65M / 63F
- Source: Голубева/RIA: indexation госслужащих +4.5% 1.10.2025; ФНС specialist avg in regions ~55–75,000 ₽; central apparatus ~110–150,000 ₽
- Curve shape: Step-function (классные чины)
- Table: 22: 42,000 | 25: 55,000 | 30: 72,000 | 35: 85,000 | 40: 95,000 | 45: 105,000 | 50: 115,000 | 55: 125,000 | 60: 130,000 | 65: 130,000

### D. CONSTRUCTION TRADES (7)

**23. Bricklayer / Каменщик (Russian: Каменщик)**
- Employment type: EMPLOYEESALARY / SELFEMPLOYEDINCOME (бригады) | Start age: 19 | Retirement: 55 (Spisok 2) / 59
- Source: GorodRabot 2025: 156,338 ₽ avg vacancy offer (national); SuperJob СПб 2025: каменщики +72% спрос, средний оклад 198,000 ₽
- Curve shape: Hump-shaped
- Table: 19: 70,000 | 25: 100,000 | 30: 130,000 | 35: 155,000 | 40: 160,000 | 45: 155,000 | 50: 140,000 | 55: 120,000

**24. Electrician / Электрик (Russian: Электрик / Электромонтажник)**
- Employment type: EMPLOYEESALARY / SELFEMPLOYEDINCOME | Start age: 19 | Retirement: 59
- Source: hh.ru СПб 2025/26: электромонтажник 97,400 ₽ median offer; SuperJob Moscow 60,000 ₽ avg; freelance master much higher
- Curve shape: Hump-shaped
- Table: 19: 50,000 | 25: 75,000 | 30: 95,000 | 35: 110,000 | 40: 115,000 | 45: 115,000 | 50: 110,000 | 55: 100,000 | 59: 90,000

**25. Plumber / Сантехник (Russian: Сантехник / Слесарь-сантехник)**
- Employment type: EMPLOYEESALARY (ЖКХ) / SELFEMPLOYEDINCOME (мастер-универсал) | Start age: 19 | Retirement: 59
- Source: GorodRabot 2025: 82,030 ₽; hh.ru СПб строительство 2025: сантехник 89,800 ₽; ЖКХ муниципальный ~35,000 ₽ (visasam); freelance мастер 130,000+ ₽
- Curve shape: Hump-shaped
- Table: 19: 45,000 | 25: 65,000 | 30: 85,000 | 35: 95,000 | 40: 100,000 | 45: 100,000 | 50: 95,000 | 55: 85,000 | 59: 75,000

**26. Carpenter / Плотник (Russian: Плотник / Столяр)**
- Employment type: EMPLOYEESALARY / SELFEMPLOYEDINCOME | Start age: 19 | Retirement: 59
- Source: GorodRabot 2025: 110,417 ₽ vacancy avg (national)
- Curve shape: Hump-shaped
- Table: 19: 50,000 | 25: 75,000 | 30: 95,000 | 35: 110,000 | 40: 115,000 | 45: 110,000 | 50: 100,000 | 55: 90,000 | 59: 80,000

**27. Painter / Маляр (Russian: Маляр / Маляр-штукатур)**
- Employment type: EMPLOYEESALARY / SELFEMPLOYEDINCOME | Start age: 19 | Retirement: 59
- Source: GorodRabot 2025: 152,768 ₽ vacancy avg (national, реновация-driven); Izvestia (July 2025, citing Rosstat April 2025 data): "salary of painters and plasterers has increased 1.5 times in a year"
- Curve shape: Hump-shaped
- Table: 19: 55,000 | 25: 85,000 | 30: 110,000 | 35: 125,000 | 40: 130,000 | 45: 125,000 | 50: 115,000 | 55: 100,000 | 59: 90,000

**28. HVAC technician / Монтажник вентиляции (Russian: Монтажник систем вентиляции / Слесарь-КИПиА)**
- Employment type: EMPLOYEESALARY | Start age: 20 | Retirement: 59
- Source: hh.ru СПб 2025/26: монтажник 118,400 ₽ median offer
- Curve shape: Hump-shaped
- Table: 20: 55,000 | 25: 75,000 | 30: 95,000 | 35: 110,000 | 40: 120,000 | 45: 120,000 | 50: 115,000 | 55: 105,000 | 59: 95,000

**29. Construction foreman / Прораб (Russian: Прораб / Мастер строительно-монтажных работ)**
- Employment type: EMPLOYEESALARY | Start age: 25 | Retirement: 59
- Source: GorodRabot 2025: 134,000 ₽ national; hh.ru СПб 2025/26: прораб/мастер СМР 139,800 ₽; SuperJob (October Group + Mega-Personal study): construction sector wages +40% YoY in 2025
- Curve shape: Concave
- Table: 25: 80,000 | 30: 110,000 | 35: 135,000 | 40: 150,000 | 45: 160,000 | 50: 165,000 | 55: 165,000 | 59: 165,000

### E. INDUSTRY / BLUE COLLAR (5)

**30. Factory worker / Рабочий промышленности (Russian: Рабочий промышленного предприятия)**
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 55–59 (Spisok 2 if hazardous) / 64
- Source: Rosstat обрабатывающая промышленность 2025 ≈90,000 ₽; vahta уровень выше; defence-industry рост зарплат +4.5% real в 2024–2025
- Curve shape: Step-function (разряды) with mild hump
- Table: 19: 45,000 | 25: 60,000 | 30: 75,000 | 35: 85,000 | 40: 90,000 | 45: 92,000 | 50: 90,000 | 55: 85,000 | 59: 78,000

**31. Machine operator / Машинист / Оператор ЧПУ (Russian: Машинист установки / Оператор станков с ЧПУ)**
- Employment type: EMPLOYEESALARY | Start age: 20 | Retirement: 55–59
- Source: GorodRabot 2025: машинист поезда 67,032 ₽; оператор ЧПУ ~75,000–110,000 ₽; vahta industrial 120–180,000 ₽
- Curve shape: Hump-shaped
- Table: 20: 50,000 | 25: 70,000 | 30: 85,000 | 35: 95,000 | 40: 100,000 | 45: 100,000 | 50: 95,000 | 55: 88,000 | 59: 80,000

**32. Warehouse worker / Кладовщик (Russian: Кладовщик / Грузчик / Сборщик заказов)**
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 59
- Source: visasam: кладовщик 60,000 ₽; e-commerce / Ozon / Wildberries paid 80–120,000 ₽ in 2024–25
- Curve shape: Near-linear with mild hump
- Table: 19: 45,000 | 25: 60,000 | 30: 70,000 | 35: 75,000 | 40: 78,000 | 45: 78,000 | 50: 75,000 | 55: 70,000 | 59: 65,000

**33. Truck driver / Дальнобойщик (Russian: Водитель-дальнобойщик / Водитель категории E)**
- Employment type: EMPLOYEESALARY / SELFEMPLOYEDINCOME | Start age: 23 | Retirement: 59
- Source: SuperJob 2025: national 95–115k, Moscow 160k, СПб 130k; GorodRabot Moscow 2025: 209,000 ₽; Avito 2024: +23% YoY
- Curve shape: Hump-shaped
- Table: 23: 80,000 | 25: 95,000 | 30: 120,000 | 35: 140,000 | 40: 150,000 | 45: 145,000 | 50: 135,000 | 55: 120,000 | 59: 105,000

**34. Oil & gas worker / Нефтяник (Russian: Оператор по добыче нефти и газа / Бурильщик)**
- Employment type: EMPLOYEESALARY (Газпром, Роснефть, Лукойл, Сургутнефтегаз) | Start age: 22 | Retirement: 50 (Spisok 1/2, vahta in North) / 55
- Source: Rosstat May 2025: добыча нефти и газа 225,899 ₽ (highest sector); iadevon 2025: HMAO оператор 99–123,000 ₽ (с северным коэф. 1.7); сварщик 6р. вахта 350–450,000 ₽ за вахту; Газпром нефть среднее 350,000 ₽
- Curve shape: Concave growth then plateau
- Table: 22: 100,000 | 25: 135,000 | 30: 170,000 | 35: 200,000 | 40: 225,000 | 45: 240,000 | 50: 240,000

### F. SERVICES (5)

**35. Hairdresser / Парикмахер (Russian: Парикмахер / Мастер-стилист)**
- Employment type: SELFEMPLOYEDINCOME (most are самозанятые / арендаторы кресла) | Start age: 20 | Retirement: 59
- Source: GorodRabot 2025: 68,861 ₽ vacancy avg; Moscow топ-стилист up to 185,000 ₽; significant cash component
- Curve shape: Gamma / log-normal
- Table: 20: 35,000 | 25: 55,000 | 30: 75,000 | 35: 90,000 | 40: 95,000 | 45: 95,000 | 50: 90,000 | 55: 80,000 | 59: 70,000

**36. Hotel receptionist / Администратор отеля (Russian: Администратор гостиницы)**
- Employment type: EMPLOYEESALARY | Start age: 21 | Retirement: 59
- Source: Rosstat hospitality 61,900 ₽ in 2025; visasam: администратор 40,000+ ₽
- Curve shape: Near-linear (flat)
- Table: 21: 40,000 | 25: 50,000 | 30: 58,000 | 35: 63,000 | 40: 65,000 | 45: 65,000 | 50: 65,000 | 55: 62,000 | 59: 60,000

**37. Retail salesperson / Продавец-консультант (Russian: Продавец-консультант / Кассир)**
- Employment type: EMPLOYEESALARY | Start age: 18 | Retirement: 59
- Source: BDEX 2025: продавец автомобилей 62,340 ₽; общий продавец 45,000–55,000 ₽; modal 30,000–35,000 ₽; X5/Магнит cashier ~45,000 ₽
- Curve shape: Near-linear (flat)
- Table: 18: 32,000 | 25: 45,000 | 30: 52,000 | 35: 55,000 | 40: 57,000 | 45: 58,000 | 50: 58,000 | 55: 56,000 | 59: 54,000

**38. Chef / cook / Повар (Russian: Повар / Шеф-повар)**
- Employment type: EMPLOYEESALARY | Start age: 19 | Retirement: 59
- Source: GorodRabot 2026: повар 70,384 ₽; BDEX: шеф-повар 69,990 ₽ (top establishments 200,000–500,000 ₽); Sochi 90,000 ₽
- Curve shape: Hump-shaped with late peak for шеф
- Table: 19: 40,000 | 25: 55,000 | 30: 70,000 | 35: 85,000 | 40: 100,000 | 45: 110,000 (шеф) | 50: 110,000 | 55: 100,000 | 59: 90,000

**39. Waiter / Официант (Russian: Официант)**
- Employment type: EMPLOYEESALARY (+ чаевые largely cash, not reported) | Start age: 18 | Retirement: 45 (typically exits earlier)
- Source: GorodRabot 2025: 73,124 ₽ (modal 60,000); BDEX: 44,700 ₽; Moscow restaurants premium 80,000–150,000 ₽ incl. tips
- Curve shape: Near-linear flat, exit by 45
- Table: 18: 35,000 | 22: 50,000 | 25: 60,000 | 30: 68,000 | 35: 72,000 | 40: 70,000 | 45: 65,000

### G. TECH & WHITE-COLLAR OFFICE (11)

**40. Software developer / Программист (Russian: Программист / Разработчик)**
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 64
- Source: Habr Карьера H2 2025 (52,123 self-reports): national median 159,166 ₽, Moscow 230,000 ₽, СПб 200,000 ₽; Junior 80–120k; Middle 200–280k; Senior 300–500k; Lead 500–700k
- Curve shape: Logarithmic saturation
- Table: 22: 110,000 | 25: 180,000 | 30: 280,000 | 35: 350,000 | 40: 380,000 | 45: 390,000 | 50: 390,000 | 55: 380,000 | 60: 370,000 | 64: 360,000

**41. Data analyst / Дата-аналитик (Russian: Аналитик данных / Бизнес-аналитик)**
- Employment type: EMPLOYEESALARY | Start age: 22 | Retirement: 64
- Source: NewHR 2025 analysts study (1,493 analytics); GorodRabot 2025: бизнес-аналитик 126,590 ₽ (modal 150,000)
- Curve shape: Logarithmic saturation
- Table: 22: 90,000 | 25: 150,000 | 30: 220,000 | 35: 280,000 | 40: 310,000 | 45: 320,000 | 50: 320,000 | 55: 315,000 | 60: 310,000 | 64: 300,000

**42. Accountant / Бухгалтер (Russian: Бухгалтер / Главный бухгалтер)**
- Employment type: EMPLOYEESALARY / SELFEMPLOYEDINCOME | Start age: 22 | Retirement: 64
- Source: getexperts 2025/26 report: бухгалтер на участок 120–180,000 ₽; главный бухгалтер 250–350,000 ₽
- Curve shape: Concave growth
- Table: 22: 50,000 | 25: 70,000 | 30: 95,000 | 35: 125,000 | 40: 155,000 | 45: 180,000 | 50: 200,000 | 55: 215,000 | 60: 220,000 | 64: 220,000

**43. Financial analyst / Финансовый аналитик (Russian: Финансовый аналитик)**
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 64
- Source: Yandex Practicum 2025/GeekLink: avg 212,575 ₽; junior 159,207 ₽; senior 297,297 ₽; +17% rost Jan–Oct 2025; GorodRabot avg 120,349 ₽
- Curve shape: Logarithmic saturation
- Table: 23: 95,000 | 25: 130,000 | 30: 195,000 | 35: 250,000 | 40: 290,000 | 45: 310,000 | 50: 315,000 | 55: 315,000 | 60: 310,000 | 64: 305,000

**44. Bank employee / Банковский сотрудник (Russian: Банковский операционист / Менеджер по работе с клиентами)**
- Employment type: EMPLOYEESALARY | Start age: 21 | Retirement: 64
- Source: zaimi.ru Сбербанк 2025: average employee 108,000 ₽; кассир-операционист 70,000; обычный операционист 130,000 ₽; главный клиентский менеджер 270,000 ₽; Rosstat financial sector full-year 2025: 218,900 ₽ avg
- Curve shape: Logarithmic saturation
- Table: 21: 55,000 | 25: 80,000 | 30: 110,000 | 35: 140,000 | 40: 165,000 | 45: 180,000 | 50: 190,000 | 55: 195,000 | 60: 200,000 | 64: 200,000

**45. Insurance agent / Страховой агент (Russian: Страховой агент)**
- Employment type: SELFEMPLOYEDINCOME / EMPLOYEESALARY (in-house) | Start age: 22 | Retirement: 64
- Source: GorodRabot 2025: 52,507 ₽ avg; Ренессанс Страхование 28.07.2025: «суммарное КВ агентов составляет 124,000 ₽ в месяц»; DreamJob: 58,000 ₽ на руки
- Curve shape: Gamma / log-normal
- Table: 22: 35,000 | 25: 55,000 | 30: 80,000 | 35: 105,000 | 40: 125,000 | 45: 135,000 | 50: 135,000 | 55: 125,000 | 60: 110,000 | 64: 95,000

**46. HR manager / Менеджер по персоналу (Russian: HR-менеджер / Менеджер по подбору персонала)**
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 63
- Source: GorodRabot 2025: 73,562 ₽; Хабр Карьера H1 2025: рекрутер 110,000 ₽, менеджер 105,000 ₽, старший 143,000 ₽; HR-директор 238,000 ₽
- Curve shape: Logarithmic saturation
- Table: 23: 60,000 | 25: 75,000 | 30: 110,000 | 35: 145,000 | 40: 170,000 | 45: 185,000 | 50: 195,000 | 55: 200,000 | 60: 200,000 | 63: 200,000

**47. Project manager / Проджект-менеджер (Russian: Руководитель проектов / Проджект-менеджер)**
- Employment type: EMPLOYEESALARY | Start age: 25 | Retirement: 64
- Source: hh.ru СПб строительство 2025/26: руководитель проектов 126,700 ₽; IT PM market ~250–350,000 ₽
- Curve shape: Logarithmic saturation
- Table: 25: 95,000 | 30: 150,000 | 35: 210,000 | 40: 260,000 | 45: 290,000 | 50: 300,000 | 55: 305,000 | 60: 305,000 | 64: 300,000

**48. Journalist / Журналист (Russian: Журналист / Редактор)**
- Employment type: EMPLOYEESALARY / SELFEMPLOYEDINCOME (freelance) | Start age: 22 | Retirement: 63
- Source: Rosstat СМИ/телевидение sector ~85,000 ₽ 2025; hh.ru: начинающий журналист 40–60k, опытный 100–150k, главный редактор 200–400k
- Curve shape: Hump-shaped / concave
- Table: 22: 45,000 | 25: 60,000 | 30: 85,000 | 35: 110,000 | 40: 130,000 | 45: 140,000 | 50: 140,000 | 55: 135,000 | 60: 125,000 | 63: 115,000

**49. Graphic designer / Графический дизайнер (Russian: Графический дизайнер / UX-UI дизайнер)**
- Employment type: EMPLOYEESALARY / SELFEMPLOYEDINCOME | Start age: 22 | Retirement: 60
- Source: T-J 2025 designer study: median дизайнер по найму 140,000 ₽; UI 180,000 ₽; графический 109,000 ₽; junior 80,000 ₽; Moscow 160,000; СПб 122,500; регион 97,850
- Curve shape: Logarithmic saturation
- Table: 22: 70,000 | 25: 100,000 | 30: 140,000 | 35: 170,000 | 40: 185,000 | 45: 190,000 | 50: 190,000 | 55: 185,000 | 60: 180,000

**50. Marketing manager / Маркетолог (Russian: Маркетолог / Менеджер по маркетингу)**
- Employment type: EMPLOYEESALARY | Start age: 23 | Retirement: 63
- Source: Skillbox / DreamJob 2025: median 80,000 ₽; GorodRabot Moscow 112,619 ₽; КАУС Q3 2025 Moscow: маркетолог средний 162–219k, повышенный до 320,000 ₽; senior digital 270,000 ₽
- Curve shape: Logarithmic saturation
- Table: 23: 70,000 | 25: 95,000 | 30: 140,000 | 35: 180,000 | 40: 210,000 | 45: 225,000 | 50: 230,000 | 55: 230,000 | 60: 225,000 | 63: 220,000

### H. LIBERAL / SELF-EMPLOYED (4)

**51. Lawyer / Адвокат (Russian: Адвокат / Юрист в частной практике)**
- Employment type: SELFEMPLOYEDINCOME | Start age: 25 | Retirement: 65 (no mandatory)
- Source: KP.ru 2025: 3–6 yrs 55,000–80,000 ₽; 6+ yrs 100,000–150,000 ₽; corporate lawyer 200,000+ ₽; международный 300,000+ ₽; адвокат 95,000–215,000 ₽ (zaimi.ru)
- Curve shape: Gamma / log-normal
- Table: 25: 60,000 | 30: 110,000 | 35: 170,000 | 40: 220,000 | 45: 260,000 | 50: 280,000 | 55: 280,000 | 60: 270,000 | 65: 250,000

**52. Notary / Нотариус (Russian: Нотариус)**
- Employment type: SELFEMPLOYEDINCOME (частный нотариус, tariff regulated, Federal + Regional components) | Start age: 30 | Retirement: 70 (mandatory by Закон о нотариате)
- Source: Legalpress.ru (ФНП/Минюст data): national avg gross revenue 11.2 million ₽/yr (~930,000 ₽/mo); Moscow 26.1 million ₽/yr (~2.2 million ₽/mo); Dagestan 2.7 million ₽/yr; Sky.pro 2025 net earnings 70,000–500,000 ₽/mo after expenses; Senate chairwoman Matviyenko cited "Вот средняя — не буду комментировать — 800 тысяч" in 2024
- Curve shape: Gamma / log-normal
- Table: 30: 200,000 | 35: 400,000 | 40: 600,000 | 45: 750,000 | 50: 850,000 | 55: 900,000 | 60: 900,000 | 65: 850,000 | 70: 800,000

**53. Architect / Архитектор (Russian: Архитектор)**
- Employment type: SELFEMPLOYEDINCOME / EMPLOYEESALARY | Start age: 23 | Retirement: 64
- Source: GorodRabot Moscow 2025: 160,607 ₽; Rambler/hh.ru Feb 2026 national: 114,923 ₽; ведущий архитектор Moscow 190,000–480,000 ₽; главный архитектор 154,286 ₽
- Curve shape: Gamma / log-normal
- Table: 23: 60,000 | 25: 80,000 | 30: 115,000 | 35: 145,000 | 40: 170,000 | 45: 185,000 | 50: 190,000 | 55: 185,000 | 60: 175,000 | 64: 160,000

**54. Real estate agent / Риэлтор (Russian: Риэлтор)**
- Employment type: SELFEMPLOYEDINCOME (commission, mostly ИП/самозанятый) | Start age: 25 | Retirement: 64
- Source: РБК Недвижимость 09.11.2025: stagiaire 100,000 ₽/mo; 2–3 yrs experience 200,000–250,000 ₽; max 1.3 million ₽/mo; Стройгазета 2025 (TYMY): Moscow 200,000–300,000 ₽; large cities 100,000–200,000 ₽; GorodRabot 2025: 124,082 ₽ avg
- Curve shape: Gamma / log-normal
- Table: 25: 60,000 | 30: 140,000 | 35: 200,000 | 40: 235,000 | 45: 250,000 | 50: 245,000 | 55: 230,000 | 60: 200,000 | 64: 170,000

### I. MANAGEMENT (2)

**55. CEO of SME / Генеральный директор СМБ (Russian: Генеральный директор / Руководитель компании)**
- Employment type: EMPLOYEESALARY (officially) / SELFEMPLOYEDINCOME (owner-managers) | Start age: 35 | Retirement: 65
- Source: DreamJob 2026: median 210,000 ₽ (range 70,000–700,000 ₽); ProductStar 2025: Moscow CEO крупных 1.5–3 млн ₽; СМБ 400,000–1.2 млн ₽; стартап 150,000–350,000 ₽
- Curve shape: Concave growth
- Table: 35: 250,000 | 40: 400,000 | 45: 550,000 | 50: 700,000 | 55: 800,000 | 60: 850,000 | 65: 850,000

**56. Independent consultant / Независимый консультант (Russian: Независимый консультант / Эксперт-консультант)**
- Employment type: SELFEMPLOYEDINCOME (ИП / самозанятый) | Start age: 35 | Retirement: 65
- Source: hh.ru consulting sector; Klerk 2025: top consultants 500,000+ ₽; standard senior 250,000 ₽
- Curve shape: Gamma / log-normal
- Table: 35: 180,000 | 40: 250,000 | 45: 320,000 | 50: 360,000 | 55: 370,000 | 60: 350,000 | 65: 320,000

### J. AGRICULTURE (2)

**57. Farmer / Фермер (Russian: Фермер / КФХ)**
- Employment type: SELFEMPLOYEDINCOME (КФХ — крестьянско-фермерское хозяйство) | Start age: 30 | Retirement: 64
- Source: jobfilter.ru 2025: национальная средняя около 120,600 ₽ vacancy; rostbk.com: фермер 100,000+ ₽; agriculture sector +14.3% wage growth Q1–Q3 2025 (Finance.mail.ru, citing Rosstat)
- Curve shape: Gamma / log-normal
- Table: 30: 65,000 | 35: 95,000 | 40: 115,000 | 45: 125,000 | 50: 130,000 | 55: 125,000 | 60: 115,000 | 64: 105,000

**58. Agronomist / Агроном (Russian: Агроном)**
- Employment type: EMPLOYEESALARY (агрохолдинги) / SELFEMPLOYEDINCOME | Start age: 23 | Retirement: 63
- Source: Avito Работа H1 2025: 103,594 ₽ avg vacancy; finance.mail.ru: +39% YoY in 2025 — "самый значительный прирост среди всех ключевых специальностей в агро"; specialty agronomist 120,000–300,000 ₽
- Curve shape: Concave
- Table: 23: 60,000 | 25: 80,000 | 30: 105,000 | 35: 125,000 | 40: 140,000 | 45: 150,000 | 50: 155,000 | 55: 155,000 | 60: 150,000 | 63: 145,000

---

## Curve archetypes mapped to Russian professions

| Archetype | Typical Russian professions | Mechanism |
|---|---|---|
| Step-function | Teacher, kindergarten, judge, police, firefighter, soldier, муниципальный clerk, ФНС inspector, train conductor, metro driver | Tariff scale: oklad по должности + надбавки за выслугу/чин/звание |
| Logarithmic saturation | Software dev, data analyst, fin analyst, project manager, marketing, HR, designer, bank employee, pharmacist | Steep junior→senior gain, plateau at grade ceiling |
| Concave growth | GP, specialist doctor, dentist, accountant, agronomist, foreman, professor, CEO, vet, physiotherapist | Cumulative skill/clinical reputation; growth through 50s |
| Gamma / log-normal | Lawyer, notary, architect, real-estate agent, insurance agent, hairdresser, farmer, consultant, dentist | Self-employed; book-of-business peaks 48–55 then declines |
| Hump-shaped | Bricklayer, electrician, plumber, carpenter, painter, HVAC, factory worker, machine operator, bus driver, truck driver, chef, oil-gas worker | Physical-demand peak ~40, then attrition |
| Near-linear (flat) | Cashier, retail salesperson, hotel receptionist, postal worker, care aide, waiter, warehouse worker | Minimal lifecycle progression in low-skill/budget service |

---

## Key Russian parameters for the simulation

| Parameter | Value (2025/2026) | Source |
|---|---|---|
| National mean gross monthly wage | 100,360 ₽ (2025 full-year); 139,727 ₽ Dec 2025 | Rosstat / Kommersant 21.01.2026 |
| Median gross monthly wage | 56,443 ₽ (2024 Rosstat); ~62,000 ₽ implied 2025 | Rosstat |
| Mean/median ratio | ~1.78 | Rosstat |
| Unemployment rate (record low) | 2.1% Dec 2025, 2.2% Jan 2026 | Rosstat / CEIC |
| MROT (federal minimum) | 22,440 ₽ (2025) → 27,093 ₽ (1 Jan 2026, +20.7%) | Federal Law 429-FZ |
| NDFL bracket (gross to net) | 13% / 15% / 18% / 20% / 22% (progressive from 2025) | Tax Code amendments 2024 |
| Pension age 2026 (transition) | ~64 M / 59 F | Federal Law 350-FZ (2018) |
| Pension age 2028 (final) | 65 M / 60 F | Same |
| Early retirement: military / MVD | After 20 yrs выслуги (typical exit 40–45) | ФЗ № 4468-1 |
| Early retirement: firefighters | After 25 yrs (Spisok 2, typical exit 45–50) | ФЗ № 400 art. 30 |
| Early retirement: miners (Spisok 1) | At 50 with 10 yrs underground + 20 yrs total | ФЗ № 400 art. 30 |
| Early retirement: teachers/doctors | After 25 yrs ped. / 25–30 yrs med. service | ФЗ № 400 art. 30 |
| May Decrees ratio: ВПО faculty | 200% of regional avg (achieved 84/89 subjects 2024) | Указ № 597 |
| May Decrees ratio: doctors / scientists | 200% of regional avg | Указ № 597 |
| May Decrees ratio: teachers / nurses | 100% of regional avg | Указ № 597 |
| Moscow regional wage multiplier | ~1.6–1.8 × national (162,124 ₽ vs 89,069 ₽ in 2024, +82%) | Rosstat CEIC RU.GC008 |
| Far North multiplier (HMAO/YaNAO) | 1.5–2.0 × national | Trudkodeks + ПП РФ |
| Caucasus (Chechnya/Dagestan/Ingushetia) | ~0.5–0.6 × national | Rosstat regional table |
| Indexation: military/police | +7.6% from 1 Oct 2025 | ПП № 683 от 02.08.2025 |
| Indexation: civil servants/prosecutors (non-judges) | +4.5% from 1 Oct 2025 | ПП РФ 09.04.2025 |
| Strong sectors (gross 2025) | Oil & gas 225,899; Finance 218,900; IT/telecom 171,778 | Rosstat May 2025 |
| Weak sectors (gross 2025) | Hospitality 61,900; Education 71,345; Health 81,726 | Rosstat |

---

## Confidence levels per profession group

| Group | Confidence | Reasoning |
|---|---|---|
| Doctors, nurses, teachers, professors, firefighters, military, police, judges | **HIGH** | Direct Rosstat / Минобрнауки / ФОМС / ministerial oklad tables; Указ 597 ratio anchor |
| RZhD workers, metro drivers, bus drivers | **HIGH** | RZhD/Mosgortrans published wage data; transparent tariff grids |
| Postal workers, civil servants | **HIGH** | Rosstat sector + Почта России HR statements |
| Software/data/finance/marketing | **HIGH** | Habr Карьера H2 2025 N=52,123 self-reports; NewHR analyst panel |
| Accountants, bank employees | **MEDIUM-HIGH** | Multiple consistent sources (getexperts, Rosstat financial sector) |
| Lawyers, real estate agents, architects, dentists | **MEDIUM** | Wide dispersion; significant grey-economy component |
| Construction trades (bricklayer, electrician, plumber, carpenter, painter, HVAC) | **MEDIUM** | hh.ru vacancy data inflated by acute shortage; informal cash payments common |
| Notaries | **MEDIUM** | Federal Notary Chamber publishes revenues, not net income; Senate-chair public 800k benchmark |
| Hairdressers, waiters, retail | **LOW-MEDIUM** | High informal-economy share; tips not captured; Rosstat undercount |
| Truck drivers, oil & gas workers | **MEDIUM** | Vahta-style work; ИП fleet owners; significant variance |
| Farmer, agronomist | **MEDIUM-HIGH** | Avito Работа + Rosstat agriculture sector +14.3% growth confirmed |
| CEO of SME, independent consultant | **LOW-MEDIUM** | Owner-manager incomes mostly unreported; large variance |

---

## Caveats

- All wages are NATIONAL AVERAGES. Moscow ~+82% (Rosstat 2024), Chukotka/YaNAO/Magadan ~+100–130% (with Chukotka 214,600 ₽ in 2024 per Rosstat-via-SberIndex and >223,000 ₽ in April 2025 per Izvestia/EMISS), North Caucasus republics ~–40 to –50%.
- The numbers exclude чаевые for waiters/hairdressers, бонусы paid in cash, and substantial income for self-employed where formal records understate true earnings (especially trades, construction, hairdressing, agriculture).
- 2022–2025 was a period of unusually fast nominal wage growth driven by record-low unemployment (2.1% Dec 2025); figures may overstate steady-state earnings in a normalised economy.
- IT/programmer salaries assume employment within Russia; remote work for foreign employers or "Russian-passport-abroad" patterns are excluded.
- The pension reform is mid-transition: full 65M/60F threshold applies from 2028. Curves end at 2026 transitional thresholds where applicable, but ICM users may want to extend curves to the 2028 endpoint.
- For ICM lifecycle simulation, age-curve shapes are the most policy-relevant parameter; absolute levels should be re-anchored each modelling year against the Rosstat national average (currently 100,360 ₽ for 2025).
- Construction wage growth is exceptional: Moscow construction +21% over 11 months of 2024 (RBC/Rosstat), painters and plasterers +50% in 2024–2025 (Izvestia/Rosstat April 2025), broader sector +40% in 2025 (SuperJob via October Group). Tables in section D reflect this; if used for long-term simulation, expect mean reversion to ~+5–8% annual nominal growth.