# Turkish Profession Income Dataset for the Intertemporal Capital Model (ICM)
## Gross Monthly Income Curves – 2025 Reference Levels in TRY

---

## TL;DR

- This dataset provides defensible **gross monthly income curves (TRY, 2025 reference) for 57 Turkish professions** across healthcare, education, engineering/tech, finance, legal/public service, trades, manufacturing, transport, services, creative/media, management, agriculture, and self-employment, anchored to Türkiye İstatistik Kurumu (TÜİK) statistics, the 657 sayılı DMK civil-servant pay scale (Ocak 2025 katsayılar; Temmuz 2025 +15.57% revaluation), TMMOB/TTB/TÜRMOB/TBB recommended minima, and crowdsourced labour-market data (eleman.net, Kariyer.net, Yenibiriş).
- Two structural facts dominate the dataset: (i) the 2025 minimum wage of **26,005.50 TRY gross / 22,104.67 TRY net** acts as a wage floor for a very large share of wage earners (DİSK-AR's "Asgari Ücret Araştırması 2026" finds that **46.7% of private-sector workers reported earning at or below the 2024 net minimum wage of 17,002 TRY**, and 49.6% earn at or below 5% above it — roughly 8.8 million workers), compressing the lower half of the distribution; (ii) civil-servant pay (memur maaşı) follows a discrete step-function (kademe annually, derece every 3 years), with Ocak 2025 reforms pushing entry-level (9/1) teacher gross to ~58,000 TRY.
- Each profession lists colloquial name (TR/EN), ISCO-08 code, employment type (EMPLOYEESALARY / CIVILSERVANT / SELFEMPLOYEDINCOME), starting age, effective retirement age (post-EYT regime), income-curve archetype (six families), and 7–10 age-anchored gross monthly income points. **Confidence is high for civil-servant professions, medium-high for unionised private trades, and medium for self-employed (high variance).**

---

## 1. Methodology

### 1.1 Salary concept
The ICM input format requires **gross monthly income** (income before income tax and SGK employee contribution). For memurs the gross-to-net wedge is ~10–15%; for private-sector employees at middle incomes it is ~25–35%. Where the primary source quoted **net** pay (typical for memurs), we have grossed up by approximately 1.13 (civil servant) or 1.30 (private sector). This is flagged as an estimation step.

### 1.2 Reference anchors (2025)
- **Asgari ücret 2025**: brüt 26,005.50 TRY / net 22,104.67 TRY (Resmî Gazete 27.12.2024, Asgari Ücret Tespit Komisyonu Kararı).
- **2026 cross-check**: brüt 33,030 TRY / net 28,075.50 TRY (announced 23 December 2025).
- **TÜİK estimate**: average gross monthly earnings in Turkey ≈ 42,000 TRY (2025, per wage.is aggregation of TÜRKSTAT data); TÜİK Kazanç Yapısı 2022 referans değeri 23,789 TRY brüt/ay.
- **TÜRK-İŞ Kasım 2025 (4-person Ankara household)**: yoksulluk sınırı **97,158.89 TRY**, açlık sınırı **29,827.78 TRY**, bekâr yaşama maliyeti 38,752 TRY (turkis.org.tr).
- **TÜİK Gelir Dağılımı 2025**: tarım sektörü yıllık ortalama esas iş geliri 237,461 TRY ≈ 19,788 TRY/ay (below minimum wage); hizmet sektörü 426,045 TRY/yıl.

### 1.3 Retirement-age assumptions (SGK / EYT 2023, Law 7438)
- **4/a EYT (pre-1999 entries)**: no age limit; women 20 yrs + 5,000–5,975 prim days; men 25 yrs + 5,000–5,975.
- **1999–2008 entries (4/a)**: women 58 / men 60.
- **Post-1 May 2008**: kademeli, rising to 65 by 2036 for both sexes.
- **4/b (Bağ-Kur)**: 9000 prim days + 58–60 yaş tam; 5400 prim days kısmi at 61/63.
- **4/c (memur)**: age + 25/30 yıl hizmet.
- **Yıpranma payı (fiili hizmet süresi zammı)** for polis, itfaiyeci, madenci, ICU healthcare, basın kartlı gazeteci, uçuş personeli — 60–180 ek prim days/yıl; effective retirement 3–8 yrs earlier.

### 1.4 Education and military service
University programs: 4 yrs (engineering, social sci), 6 yrs (medicine), 5 yrs (pharmacy, dentistry, architecture, veterinary, law). Compulsory military service for men: **6 months (university grad) or 12 months (non-grad)** under Law 7179 (2019); bedelli askerlik option exists. This delays male career start by 6–12 months — incorporated in starting ages.

### 1.5 Income-curve archetypes
1. **Step-function** – yearly kademe + 3-yearly derece (civil servants).
2. **Logarithmic saturation** – fast early growth, plateau ~12–18 yrs.
3. **Concave growth (sustained)** – steady ~5–8% real increases, modest plateau.
4. **Gamma / log-normal** – self-employed clientele build; right-skewed peak in 40s–50s.
5. **Hump-shaped** – physical earnings peak 35–45 then decline.
6. **Near-linear / flat** – minimum-wage-anchored.

### 1.6 Source prioritisation
- **Official / regulatory**: TÜİK (data.tuik.gov.tr), Resmî Gazete, SGK (sgk.gov.tr), Çalışma ve Sosyal Güvenlik Bakanlığı (csgb.gov.tr), Hazine ve Maliye Bakanlığı, TUHİS 2025 göstergeler.
- **Profession-specific**: TTB (doctor pay), Türk Eczacıları Birliği, TBB (avukatlık AAÜT 2024–25 ve 2025–26), TÜRMOB (SMMM tarife 2025), TMMOB / İMO / MMO / EMO (mühendis/mimar tavsiye asgari ücret), TDB (diş hekimi sözleşmeli ücret), TUREB / Kültür ve Turizm Bakanlığı (tur rehberi taban ücret 2025).
- **Labour-market sites**: eleman.net, Kariyer.net, secretcv.com, Yenibiriş, maaslar.net, Indeed Türkiye.
- **Sectoral / HR portals**: memurlar.net, kadimhukuk.com.tr, ayboga.av.tr, reformavukatlik.com.tr, akademikpersonel.org, gazetebirlik.com, sanalsantiye.com, isrehberin.com.

---

## 2. Per-Profession Tables (TRY gross / month, 2025)

All amounts are **gross TRY/month at 2025 reference**. "Start" = typical career-entry age; "Ret" = typical effective retirement age. Linear interpolation between anchors is acceptable for ICM ingestion.

### Healthcare (7)

**1. Hemşire (Nurse, lisans mezunu)** – ISCO-08 2221 – CIVILSERVANT – Start 23 – Ret 60 – Step-function
| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 50,000 | 53,000 | 58,000 | 62,500 | 67,000 | 72,000 | 76,500 | 80,000 | 83,000 |
*Source*: memurlar.net 2025; Ocak 2025 net ~44,000 TRY (9/1 lisans); 5/1 derece Ocak 2026 net 73,246 TRY (eleman.net). Yoğun bakım / ameliyathane +10–20%. Yıpranma payı uygulanır (ICU/ER).

**2. Pratisyen Hekim (GP, kamu)** – ISCO-08 2211 – CIVILSERVANT – Start 25 – Ret 60 – Logarithmic saturation
| Age | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 80,000 | 95,000 | 115,000 | 130,000 | 140,000 | 148,000 | 155,000 | 160,000 | 162,000 |
*Source*: amerikadadoktorluk.com 2025: pratisyen 60–90K TRY net; Sabah 27.06.2025 Temmuz zammı: uzman 1/4 net 126,149 TRY. Aile hekimi tam kapasiteli net ≈ 174,000 TRY (saglikhaberi.net Temmuz 2025) — but younger family physicians with smaller registries earn 50–70K net.

**3. Uzman Hekim (Specialist Doctor, kamu)** – ISCO-08 2212 – CIVILSERVANT – Start 29 – Ret 60 – Concave growth
| Age | 29 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| Gross TRY | 130,000 | 145,000 | 160,000 | 175,000 | 185,000 | 195,000 | 200,000 | 205,000 |
*Source*: isrehberin.com 2025: uzman 140–150K TRY net; yan dal 180–200K. Asistan ~120,000 TRY (secretcv.com). Muayenehane geliri hariç.

**4. Diş Hekimi (Dentist, mostly private)** – ISCO-08 2261 – SELFEMPLOYEDINCOME – Start 24 – Ret 60 – Gamma / log-normal
| Age | 24 | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 50,000 | 80,000 | 110,000 | 150,000 | 190,000 | 220,000 | 230,000 | 220,000 | 200,000 |
*Source*: dentalkonsept.com 2025: devlette 50–55K TRY net; TDB tavsiye uzman 84,750 TRY/ay; özel klinik ciro 100–500K TRY/ay.

**5. Eczacı (Pharmacist, eczane sahibi)** – ISCO-08 2262 – SELFEMPLOYEDINCOME – Start 24 – Ret 62 – Gamma / log-normal
| Age | 24 | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 62 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 70,000 | 100,000 | 150,000 | 200,000 | 250,000 | 280,000 | 290,000 | 280,000 | 260,000 | 250,000 |
*Source*: meslekmaas.com 2025: mahalle eczanesi net kâr 70–100K; orta/yüksek ciro 200–400K. Hospital pharmacist (CIVILSERVANT) 8/1 Ocak 2025 net 65,000 TRY (sgkbilgisi.com). Yardımcı eczacı: asgari ücretin 1.5 katından az olamaz (Yön. m. 16/5).

**6. Fizyoterapist (Physiotherapist)** – ISCO-08 2264 – EMPLOYEESALARY – Start 23 – Ret 60 – Logarithmic saturation
| Age | 23 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 40,000 | 45,000 | 52,000 | 60,000 | 67,000 | 72,000 | 78,000 | 82,000 | 84,000 | 85,000 |
*Source*: SGKBilgisi 2025: yeni başlayan 42,000 TRY net; özel sektör 20–60K TRY; own clinic 100K+ TRY.

**7. Hasta Bakıcı / Sağlık Memuru (Care Aide)** – ISCO-08 5321 – EMPLOYEESALARY – Start 20 – Ret 60 – Near-linear / flat
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 26,500 | 28,500 | 31,500 | 34,000 | 36,500 | 38,500 | 40,000 | 41,000 | 41,500 |
*Source*: TÜİK minimum-wage benchmark; taşeron firmalar yoğun.

### Education (4)

**8. Sınıf Öğretmeni (Primary School Teacher)** – ISCO-08 2341 – CIVILSERVANT – Start 24 – Ret 60 – Step-function
| Age | 24 | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 58,000 | 60,000 | 63,500 | 67,000 | 70,500 | 73,500 | 76,000 | 78,000 | 79,000 |
*Source*: sinanakalin.av.tr Temmuz 2025: 9/1 net 55,957 TRY; uzman öğretmen 1/4 net 67,700 TRY; başöğretmen 70K+ TRY (reformavukatlik.com.tr). Sözleşmeli 9/1 net 52,475 TRY (eleman.net).

**9. Branş Öğretmeni (Secondary School Teacher, lisans)** – ISCO-08 2330 – CIVILSERVANT – Start 24 – Ret 60 – Step-function
Aynı ölçek (#8). Ek ders haftalık 15+ saat başına ücret toplam geliri ±5%. Uzman öğretmenlik / başöğretmenlik sınavları kariyer ilerlemesini sağlar.

**10. Öğretim Üyesi (University Professor)** – ISCO-08 2310 – CIVILSERVANT – Start 28 – Ret 67 – Step-function then concave
| Age | 28 (Dr.Öğr.Ü.) | 32 (Doçent) | 38 | 42 (Prof.) | 50 | 55 | 60 | 65 | 67 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 85,000 | 95,000 | 105,000 | 115,000 | 130,000 | 140,000 | 145,000 | 150,000 | 152,000 |
*Source*: Bigpara/Hürriyet 03.07.2025: 1/4 profesör Temmuz 2025 net 109,834 TRY (~125,000 brüt); kadimhukuk.com.tr 2026 öngörüsü 125–145K. Vakıf üniversiteleri +10–30%.

**11. Araştırma Görevlisi (Research Assistant)** – ISCO-08 2310 – CIVILSERVANT – Start 23 – Ret 65 – Step-function
| Age | 23 | 25 | 27 | 30 | 33 (PhD biten) |
|---|---|---|---|---|---|
| Gross TRY | 70,000 | 72,500 | 75,000 | 78,000 | 81,000 |
*Source*: Sabah 03.07.2025: 7/1 net Temmuz 2025 73,822 TRY; akademisyenler.net: ortalama 75,000–95,000 TRY net. 50/d (geçici) ile 33/a (daimi) ayrımı; transition to Dr. Öğr. Üyesi 33–35 yaşında.

### Engineering & Tech (6)

**12. Yazılım Geliştirici (Software Developer, junior→senior)** – ISCO-08 2512 – EMPLOYEESALARY – Start 23 – Ret 60 – Concave growth
| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 55,000 | 85,000 | 130,000 | 175,000 | 200,000 | 215,000 | 220,000 | 220,000 | 220,000 |
*Source*: Önceki Yazılımcı Anketi 2025 (n=9,056): Junior Full Stack 50,500 TRY net; Mid 73,500; Senior 122,500; Lead 152,500; Architect 182,500 (Tamindir, ShiftDelete.Net 2025). High variance — döviz bazlı uzaktan çalışma +30–80% mümkün.

**13. İnşaat Mühendisi (Civil Engineer)** – ISCO-08 2142 – EMPLOYEESALARY – Start 23 – Ret 62 – Concave growth, late hump
| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 50,000 | 60,000 | 75,000 | 95,000 | 115,000 | 130,000 | 135,000 | 130,000 | 120,000 |
*Source*: muhendistan.com 2025: özel sektör başlangıç net 32,000 TRY (asgari mühendis); kamuda 1/4 net 67,691 TRY (Ocak 2025). EMO tavsiye 2025 brüt 45,900 TRY; MMO talep 70,000 TRY (change.org petition). Senior özel 100K+ TRY (isrehberin.com 2025).

**14. Makine Mühendisi (Mechanical Engineer)** – ISCO-08 2144 – EMPLOYEESALARY – Start 23 – Ret 62 – Concave growth. Same curve as #13.

**15. Elektrik/Elektronik Mühendisi (Electrical Engineer)** – ISCO-08 2151 – EMPLOYEESALARY – Start 23 – Ret 62 – Concave growth. Same as #13 +5–10% for senior roles in defense / energy sector.

**16. Veri Analisti (Data Analyst)** – ISCO-08 2529 – EMPLOYEESALARY – Start 23 – Ret 60 – Concave growth
| Age | 23 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 45,000 | 65,000 | 90,000 | 115,000 | 135,000 | 150,000 | 155,000 | 155,000 | 155,000 |
*Source*: Kariyer.net 2025: ortalama 44,800 TRY net beklenti; eleman.net 2025: ortalama 51,300 TRY net (2026: 68,300); Kıdemli Veri Analisti 85,200 TRY.

**17. IT Destek Teknisyeni (IT Support)** – ISCO-08 3511 – EMPLOYEESALARY – Start 21 – Ret 60 – Logarithmic saturation
| Age | 21 | 24 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 30,000 | 36,000 | 44,000 | 52,000 | 58,000 | 62,000 | 65,000 | 67,000 | 68,000 | 68,000 |
*Source*: rehberimsensin.com 2025: IT Teknikeri 24,400–48,800 TRY net; Sistem Destek Uzmanı 29,900–60,200 TRY; Bilişim Uzmanı 55,200 TRY (eleman.net 2025).

### Finance (4)

**18. SMMM / Muhasebeci (Accountant)** – ISCO-08 2411 – SELFEMPLOYEDINCOME – Start 26 – Ret 62 – Gamma / log-normal
| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 62 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 45,000 | 70,000 | 100,000 | 130,000 | 155,000 | 170,000 | 175,000 | 170,000 | 165,000 |
*Source*: eleman.net 2025: bağımsız SMMM 50,000–125,000 TRY/ay; büyük işletme hizmeti 200,000+. TÜRMOB SMMM 2025 asgari ücret tarifesi (Resmî Gazete 03.01.2025) işletme defteri 5,000–10,000 TRY/müşteri/ay tabanı. SGK danışmanlığı alt sınır 6,390 TRY/saat. 3-yıl staj zorunlu.

**19. Banka Memuru (Bank Employee)** – ISCO-08 4211 – EMPLOYEESALARY – Start 22 – Ret 60 – Logarithmic saturation
| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 42,000 | 50,000 | 58,000 | 65,000 | 72,000 | 78,000 | 83,000 | 85,000 | 86,000 |
*Source*: eleman.net 2025: Banka Personeli ortalama 32,500 TRY net (~42,000 gross); isinolsa.com: gişe memuru 25–30K net; portföy yetkilisi 29–39K; şube müdürü 58–190K. 4 ikramiye/yıl (16-maaş eşdeğeri) İş Bankası/Garanti BBVA/Akbank/Yapı Kredi yaygın.

**20. Finansal Analist (Financial Analyst)** – ISCO-08 2412 – EMPLOYEESALARY – Start 24 – Ret 60 – Concave growth
| Age | 24 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 55,000 | 70,000 | 90,000 | 110,000 | 125,000 | 140,000 | 145,000 | 145,000 | 145,000 |
*Source*: eleman.net 2025: ortalama net 53,200 TRY (en yüksek 75,400); Kariyer.net: ortalama 47,900 TRY net; yüksek 112,500 TRY.

**21. Sigorta Acentesi (Insurance Agent)** – ISCO-08 3321 – SELFEMPLOYEDINCOME – Start 25 – Ret 65 – Gamma / log-normal
| Age | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 30,000 | 40,000 | 55,000 | 70,000 | 85,000 | 95,000 | 100,000 | 100,000 | 95,000 | 90,000 |
*Source*: eleman.net 2025: Acente Personeli ortalama 24,000 TRY; turkinform.com.tr 2025: 1–4 yıl 25–35K; acente sahibi 60K+ TRY. Komisyon: kasko/trafik %10–15, sağlık %15–20. Acente için yasal sermaye eşiği 2025'te 3.5M TRY.

### Legal & Public Service (5)

**22. Avukat (Lawyer)** – ISCO-08 2611 – SELFEMPLOYEDINCOME – Start 26 – Ret 65 – Gamma / log-normal
| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 35,000 | 60,000 | 90,000 | 120,000 | 150,000 | 170,000 | 175,000 | 170,000 | 160,000 |
*Source*: TBB AAÜT 2025–2026 (Resmî Gazete Eylül 2025): Asliye maktu 45,000 TRY; A.Ş. zorunlu sözleşmeli avukat 45,000 TRY/ay; aile mahkemeleri maktu 45,000 TRY. midyathaber.com.tr 2025: kamu avukatı yeni başlayan 57–60K TRY net. Stajyer asgari ücretin %30'u (~7,000 TRY).

**23. Hakim / Savcı (Judge / Prosecutor)** – ISCO-08 2612 – CIVILSERVANT – Start 27 – Ret 65 – Step-function + concave
| Age | 27 (aday) | 30 (8/1) | 35 | 40 | 45 (1. sınıf) | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 92,000 | 135,000 | 165,000 | 185,000 | 220,000 | 230,000 | 235,000 | 240,000 | 245,000 |
*Source*: suigenerisakademi.com 2026: aday net 80,259 TRY; 8/1 derece 118,705 TRY; 1. sınıf 196,027 TRY (Ocak 2026; Temmuz 2025 ~10% düşük). 2802 sayılı Hâkimler ve Savcılar Kanunu + yargı tazminatı → +30% standart memur üstü.

**24. Polis Memuru (Police Officer)** – ISCO-08 5412 – CIVILSERVANT – Start 22 – Ret 55 (yıpranma payı ile erken) – Step-function
| Age | 22 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|
| Gross TRY | 55,000 | 60,000 | 65,000 | 70,000 | 75,000 | 80,000 | 84,000 | 86,000 |
*Source*: kadimhukuk.com.tr 2025: 8/3 derece polis 56,700 TRY net (Ocak 2025); komiser yardımcısı 61,000 TRY net. ayboga.av.tr Ağustos 2025: yeni başlayan 45–50K TRY net. Risk + bölge tazminatı +~20%. Yıpranma payı 1 yıla 90 gün ek prim.

**25. İtfaiyeci (Firefighter)** – ISCO-08 5411 – CIVILSERVANT – Start 21 – Ret 55 – Step-function
| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|
| Gross TRY | 50,000 | 53,000 | 57,000 | 60,000 | 63,000 | 66,000 | 68,000 | 70,000 |
*Source*: isinolsa.com 2025: yeni kadrolu 44,000 TRY net; 10+ yıl 55–60K (turkinform.com.tr); itfaiye müdürü 52K. Havaalanı (DHMİ) +20–30%.

**26. Subay (Military Officer, Teğmen→Albay)** – ISCO-08 0110 – CIVILSERVANT – Start 22 – Ret 55–60 – Step-function
| Age | 22 (Teğmen) | 27 (Yzb) | 32 (Bnb) | 37 (Yrb) | 42 (Albay) | 47 | 52 | 55 |
|---|---|---|---|---|---|---|---|---|
| Gross TRY | 73,000 | 78,000 | 95,000 | 105,000 | 105,000 | 110,000 | 115,000 | 120,000 |
*Source*: sonmuhur.com / ilerigazetesi 2025 (post-Ocak 2025 zammı): Teğmen 64,252 TRY net; Yüzbaşı 68,937; Albay 91,805; Tuğgeneral 115,565; Astsubay (Çavuş) 56,778; Uzman Çavuş 55,440 TRY net. Operasyon tazminatı, OYAK ek emeklilik, lojman dahil değil — toplam paket ~30–40% yüksek.

### Construction & Trades (7)

**27. Elektrikçi / Elektrik Ustası (Electrician)** – ISCO-08 7411 – EMPLOYEESALARY – Start 18 – Ret 60 – Hump-shaped
| Age | 18 | 22 | 27 | 32 | 38 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 28,000 | 34,000 | 40,000 | 47,000 | 52,000 | 55,000 | 53,000 | 48,000 | 42,000 |
*Source*: eleman.net 2025: Elektrik Ustası ortalama 40,000 TRY net (26,700–58,800); 5–9 yıl 41,700; 10+ 44,400. Insaatmedya 2025 günlük yevmiye 3,000 TRY. ~30% kayıt dışı.

**28. Tesisatçı (Plumber)** – ISCO-08 7126 – EMPLOYEESALARY / SELFEMPLOYEDINCOME – Start 18 – Ret 60 – Hump-shaped
| Age | 18 | 22 | 27 | 32 | 38 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 28,000 | 34,000 | 42,000 | 50,000 | 55,000 | 58,000 | 55,000 | 50,000 | 44,000 |
*Source*: eleman.net 2025: Tesisatçı 39,200 TRY net; Mekanik Tesisat Teknikeri 42,500. Su tesisatçısı günlük 3,000 TRY (insaatmedya).

**29. Marangoz (Carpenter)** – ISCO-08 7522 – EMPLOYEESALARY / SELFEMPLOYEDINCOME – Start 17 – Ret 60 – Hump-shaped
| Age | 17 | 22 | 27 | 32 | 38 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 27,000 | 33,000 | 40,000 | 47,000 | 52,000 | 55,000 | 52,000 | 47,000 | 41,000 |
*Source*: maaslar.net / secretcv.com 2025: marangoz/mobilyacı 30–45K TRY net; usta başı 50K+.

**30. Duvar Ustası / Sıvacı (Bricklayer / Mason)** – ISCO-08 7112 – EMPLOYEESALARY – Start 17 – Ret 58 – Hump-shaped (sharper decline)
| Age | 17 | 22 | 27 | 32 | 38 | 45 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 28,000 | 38,000 | 50,000 | 60,000 | 65,000 | 60,000 | 53,000 | 45,000 | 40,000 |
*Source*: insaatmedya.com 2025: duvarcı/sıvacı/kalıpçı günlük yevmiye 3,500 TRY → ~85K tam zamanlı; mevsimsel ortalama 50–65K. ~30% kayıt dışı.

**31. Boyacı (Painter)** – ISCO-08 7131 – EMPLOYEESALARY / SELFEMPLOYEDINCOME – Start 17 – Ret 58 – Hump-shaped
| Age | 17 | 22 | 27 | 32 | 38 | 45 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 27,000 | 33,000 | 40,000 | 45,000 | 48,000 | 50,000 | 47,000 | 42,000 | 38,000 |
*Source*: insaatmedya.com 2025: alçı/boya ustası günlük 3,500 TRY; ortalama 35–50K.

**32. Klima / Kombi Teknikeri (HVAC Technician)** – ISCO-08 7127 – EMPLOYEESALARY – Start 19 – Ret 60 – Logarithmic saturation
| Age | 19 | 23 | 28 | 33 | 38 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 30,000 | 36,000 | 45,000 | 52,000 | 58,000 | 62,000 | 62,000 | 58,000 | 52,000 |
*Source*: eleman.net 2025: Mekanik Tesisat Teknikeri 42,500 TRY net; sektör ilanları 30–55K. F-gas sertifikaları +10–15%.

**33. Kaynakçı (Welder)** – ISCO-08 7212 – EMPLOYEESALARY – Start 18 – Ret 58 – Hump-shaped (early peak)
| Age | 18 | 22 | 27 | 32 | 38 | 45 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 35,000 | 50,000 | 65,000 | 75,000 | 80,000 | 75,000 | 65,000 | 55,000 | 48,000 |
*Source*: eleman.net 2026 ortalama: Kaynakçı 63,300 TRY net; Yenibiriş 2025: 39,042–118,761 TRY (ortalama 48,851). İnsaatmedya 2025 günlük 3,750 TRY (en yüksek branş). Su altı kaynakçısı 10,000+ USD/ay.

### Manufacturing & Industry (4)

**34. Fabrika İşçisi / Üretim Elemanı (Factory Worker)** – ISCO-08 9329 – EMPLOYEESALARY – Start 19 – Ret 60 – Near-linear / flat
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 26,500 | 30,000 | 33,000 | 35,500 | 37,000 | 38,000 | 38,500 | 38,500 | 38,000 |
*Source*: eleman.net 2025: Üretim Elemanı ortalama 27,800 TRY net (24,800–39,800); Montaj 33,000; Vasıfsız 23,900. MESS toplu sözleşmeli metal işletmelerinde vasıflı 35–50K brüt.

**35. Makine Operatörü (Machine Operator)** – ISCO-08 8211 – EMPLOYEESALARY – Start 19 – Ret 60 – Logarithmic saturation
| Age | 19 | 23 | 28 | 33 | 38 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 28,000 | 34,000 | 40,000 | 45,000 | 48,000 | 50,000 | 50,000 | 49,000 | 47,000 |
*Source*: maasatlasi.com 2025: forklift 40–50K TRY net; CNC operatörü 35–55K; tekstil ring operatörü 28–38K.

**36. Kalite Kontrolcü (Quality Controller)** – ISCO-08 3115 – EMPLOYEESALARY – Start 23 – Ret 60 – Logarithmic saturation
| Age | 23 | 27 | 32 | 37 | 42 | 47 | 52 | 57 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 35,000 | 42,000 | 50,000 | 57,000 | 62,000 | 65,000 | 65,000 | 64,000 | 62,000 |
*Source*: eleman.net 2025: Kalite Kontrol Elemanı ortalama 35,000 TRY net; uzman/şef 50–65K.

**37. Tekstil İşçisi (Textile Worker)** – ISCO-08 7531 – EMPLOYEESALARY – Start 17 – Ret 55 – Near-linear / flat
| Age | 17 | 22 | 27 | 32 | 38 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|
| Gross TRY | 26,500 | 28,500 | 31,000 | 33,000 | 34,000 | 34,500 | 34,000 | 33,000 |
*Source*: TÜİK İmalat Ücretleri; DİSK-AR 2025: tekstil işçilerinin %75'i asgari ücret civarı. ~30% informality. Dominantly female workforce.

### Transportation & Logistics (4)

**38. Kamyon Şoförü (Truck Driver, yurtiçi)** – ISCO-08 8332 – EMPLOYEESALARY – Start 21 – Ret 58 – Hump-shaped
| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 30,000 | 38,000 | 45,000 | 55,000 | 65,000 | 65,000 | 60,000 | 53,000 | 48,000 |
*Source*: eleman.net 2026: Kamyon Şoförü ortalama 45,000 TRY net (2025: 32,200); gazetebirlik.com 2025: yurtiçi tır 60–100K TRY; maasatlasi.com: uluslararası 3,500–4,500 EUR (~125–160K TRY).

**39. Otobüs Şoförü (Bus Driver)** – ISCO-08 8331 – EMPLOYEESALARY – Start 22 – Ret 60 – Logarithmic saturation
| Age | 22 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 35,000 | 45,000 | 55,000 | 65,000 | 72,000 | 75,000 | 73,000 | 68,000 | 60,000 |
*Source*: eleman.net 2026: ortalama 54,000 TRY net (33,400–94,100); 2025 ort. 39,700 TRY. Belediye sendikalı şoför 40–50K net (TİS).

**40. Taksi Şoförü (Taxi Driver)** – ISCO-08 8322 – SELFEMPLOYEDINCOME – Start 22 – Ret 65 – Hump-shaped
| Age | 22 | 27 | 32 | 38 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 35,000 | 45,000 | 55,000 | 60,000 | 60,000 | 58,000 | 55,000 | 50,000 | 45,000 |
*Source*: eleman.net 2026: ortalama 66,200 TRY (2025: 48,700). Plaka sahibi olmayanlar günlük 1,500 TRY kira öder; net düşük. Informal-sector substantial.

**41. Depo İşçisi (Warehouse Worker)** – ISCO-08 9333 – EMPLOYEESALARY – Start 19 – Ret 60 – Near-linear / flat
| Age | 19 | 23 | 28 | 33 | 38 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 27,000 | 30,500 | 33,500 | 36,000 | 38,000 | 39,000 | 39,500 | 39,000 | 38,000 |
*Source*: eleman.net 2025: ortalama 32,500 TRY net (26,100–44,400); maasatlasi.com: Trendyol/Hepsiburada başlangıç 27–29K; Ekol/Borusan/Ceva 30–40K.

### Services & Retail (5)

**42. Satış Elemanı / Kasiyer (Retail Salesperson / Cashier)** – ISCO-08 5223 – EMPLOYEESALARY – Start 19 – Ret 60 – Near-linear / flat
| Age | 19 | 23 | 28 | 33 | 38 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 26,500 | 29,500 | 32,500 | 35,000 | 36,500 | 37,500 | 38,000 | 38,000 | 37,500 |
*Source*: eleman.net 2025: Kasiyer ortalama 30,100 TRY net (24,100–44,400); Migros/Şok/A101 kasiyer 28,500–33,000 TRY; mağaza müdürü 50–60K. Largely minimum-wage anchored.

**43. Kuaför / Berber (Hairdresser / Barber)** – ISCO-08 5141/5142 – SELFEMPLOYEDINCOME – Start 17 – Ret 60 – Hump-shaped
| Age | 17 (kalfa) | 22 | 27 | 32 (kendi salon) | 38 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 24,000 | 32,000 | 42,000 | 55,000 | 70,000 | 75,000 | 70,000 | 60,000 | 50,000 |
*Source*: secretcv.com / maaslar.net 2025: kuaför kalfa 26–35K net; salon sahibi 50–120K (yüksek varyans). 4/b Bağ-Kur. Bahşiş kayıt dışı.

**44. Otel Resepsiyonisti (Hotel Receptionist)** – ISCO-08 4224 – EMPLOYEESALARY – Start 21 – Ret 60 – Logarithmic saturation
| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 28,000 | 35,000 | 42,000 | 48,000 | 53,000 | 55,000 | 55,000 | 53,000 | 50,000 |
*Source*: gazetebirlik.com 2025: ortalama 28,200 TRY net (5* zincir 48,900); resepsiyon şefi 43,400. eleman.net 2026: 39,600 TRY (2025: 28,200).

**45. Garson (Waiter)** – ISCO-08 5131 – EMPLOYEESALARY – Start 18 – Ret 58 – Hump-shaped
| Age | 18 | 22 | 27 | 32 | 38 | 45 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 27,000 | 32,000 | 38,000 | 45,000 | 50,000 | 50,000 | 45,000 | 40,000 | 36,000 |
*Source*: eleman.net 2025: Garson ortalama 35,200 TRY net; Şef Garson 36,100 (5–9 yıl). Bahşiş geliri eklenirse +30–60% (kayıt dışı).

**46. Aşçı (Chef / Cook)** – ISCO-08 5120 – EMPLOYEESALARY – Start 19 – Ret 60 – Logarithmic saturation
| Age | 19 | 23 | 28 | 33 | 38 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 30,000 | 38,000 | 48,000 | 58,000 | 68,000 | 75,000 | 75,000 | 72,000 | 65,000 |
*Source*: bakicibul.net 2025: aşçı 25–55K TRY net deneyime göre; 5* otel/lüks restoran şef aşçı 70–100K+ TRY.

### Creative & Media (3)

**47. Gazeteci (Journalist)** – ISCO-08 2642 – EMPLOYEESALARY – Start 22 – Ret 60 – Concave growth (limited)
| Age | 22 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 28,000 | 35,000 | 45,000 | 55,000 | 65,000 | 75,000 | 80,000 | 80,000 | 78,000 |
*Source*: eleman.net 2025: Muhabir ortalama 35,400 TRY net (25,600–53,700); ulusal TV kıdemli 90K+ (gazetebirlik.com 2025). Yerel/dijital muhabir 22–25K (asgari ücret düzeyinde). Basın kartlı yıpranma payı uygulanır.

**48. Grafik Tasarımcı (Graphic Designer)** – ISCO-08 2166 – EMPLOYEESALARY – Start 22 – Ret 60 – Logarithmic saturation
| Age | 22 | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 30,000 | 40,000 | 50,000 | 60,000 | 68,000 | 72,000 | 73,000 | 72,000 | 70,000 |
*Source*: Kariyer.net 2025: ortalama maaş beklentisi 35,500 TRY (31,900–62,700 sık aralık; max 90,000); eleman.net 2025: Grafik Tasarımcı 54,900 TRY; Grafiker 36,200 TRY.

**49. Mimar (Architect)** – ISCO-08 2161 – EMPLOYEESALARY (also SELFEMPLOYEEDINCOME variant) – Start 25 – Ret 62 – Concave growth
| Age | 25 | 28 | 32 | 36 | 42 | 48 | 54 | 60 | 62 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 45,000 | 60,000 | 80,000 | 100,000 | 130,000 | 155,000 | 170,000 | 175,000 | 170,000 |
*Source*: akademikpersonel.org 2025: özel sektör yeni mezun 30–35K TRY net; baş mimar 60–100K. Devlette 8/1 net 58,919 TRY (NoxProject 2025). Serbest çalışan 150–200K iyi portföylü (mimargulkeskin.com 2025). TMMOB Mimarlar Odası tavsiye 2024 brüt 30,490 TRY.

### Management (3)

**50. İK Müdürü (HR Manager)** – ISCO-08 1212 – EMPLOYEESALARY – Start 26 – Ret 62 – Concave growth
| Age | 26 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 62 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 50,000 | 65,000 | 85,000 | 110,000 | 130,000 | 145,000 | 150,000 | 150,000 | 148,000 |
*Source*: Kariyer.net 2025: İK Uzmanı ortalama 40,000 TRY beklenti; İK Müdürü 89,600 TRY net; eleman.net 2026: İK Müdürü 79,900 TRY.

**51. Proje Yöneticisi (Project Manager)** – ISCO-08 1219 – EMPLOYEESALARY – Start 28 – Ret 62 – Concave growth
| Age | 28 | 32 | 36 | 42 | 48 | 54 | 60 | 62 |
|---|---|---|---|---|---|---|---|---|
| Gross TRY | 70,000 | 90,000 | 115,000 | 140,000 | 160,000 | 175,000 | 180,000 | 180,000 |
*Source*: Kariyer.net 2025: ortalama 72,600 TRY beklenti (65,400–90,000 sık aralık; max 275,000); eleman.net 2025: Yazılım Proje Yöneticisi 74,800 TRY net; İnşaat Proje Müdürü 112,100 TRY net (81,100–168,900).

**52. KOBİ Genel Müdür (SME General Manager / CEO)** – ISCO-08 1120 – EMPLOYEESALARY – Start 35 – Ret 65 – Concave growth
| Age | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|
| Gross TRY | 130,000 | 180,000 | 230,000 | 270,000 | 290,000 | 300,000 | 300,000 |
*Source*: Robert Half Türkiye 2025 / Yenibiriş benchmark: mid-size GM 200–400K TRY/ay; KOBİ orta ölçek 130–200K. Çok geniş varyans; hisse / kâr-payı ek olabilir.

### Self-Employed Professional / Other (3)

**53. Bağımsız Danışman (Independent Consultant)** – ISCO-08 2421 – SELFEMPLOYEDINCOME – Start 32 – Ret 65 – Gamma / log-normal
| Age | 32 | 36 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|
| Gross TRY | 70,000 | 110,000 | 140,000 | 170,000 | 185,000 | 190,000 | 180,000 | 170,000 |
*Source*: TÜRMOB 2025 SGK danışmanlığı alt sınır 6,390 TRY/saat; günlük 6,000–15,000 TRY tipik. Freelance model often combined with prior corporate career.

**54. Emlak Danışmanı / Emlakçı (Real Estate Agent)** – ISCO-08 3334 – SELFEMPLOYEDINCOME – Start 25 – Ret 65 – Gamma / log-normal
| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 30,000 | 50,000 | 70,000 | 90,000 | 100,000 | 105,000 | 100,000 | 90,000 | 80,000 |
*Source*: eleman.net 2025: Emlak Danışmanı ortalama 49,300 TRY net (28,700–78,000); maaslari.com 2025: tam zamanlı 35–120K TRY/ay komisyon bazlı. Komisyon yasal üst sınır: satışta %2+%2 (toplam %4 + KDV); kiralamada bir aylık kira (kivanckarakan.com 2025).

**55. Noter (Notary Public)** – ISCO-08 2619 – SELFEMPLOYEDINCOME – Start 40 (atama sonrası) – Ret 70 – Step-function + Gamma
| Age | 40 (3. sınıf) | 45 (2. sınıf) | 50 (1. sınıf) | 55 | 60 | 65 | 70 |
|---|---|---|---|---|---|---|---|
| Gross TRY | 200,000 | 280,000 | 350,000 | 380,000 | 380,000 | 360,000 | 320,000 |
*Source*: boenstitu.com 2025–2026: net 150,000–400,000 TRY (1. sınıf büyükşehir 350–400K; küçük ilçe 150–200K). 70 yaş haddi. Atama yaşı genellikle 35–45 (avukat / hakim emeklisi geçiş).

### Agriculture (1)

**56. Çiftçi (Farmer, küçük-orta aile işletmesi)** – ISCO-08 6111 – SELFEMPLOYEDINCOME – Start 20 – Ret 65 – Hump-shaped (early peak)
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 18,000 | 22,000 | 28,000 | 32,000 | 35,000 | 35,000 | 33,000 | 28,000 | 24,000 | 20,000 |
*Source*: TÜİK Gelir Dağılımı İstatistikleri 2025: tarım sektörü yıllık ortalama esas iş geliri 237,461 TRY ≈ 19,788 TRY/ay (below minimum wage); hizmet sektörü 426,045 TRY/yıl. DGD/mazot/gübre destekleri hariç. Kayıt dışı yüksek (~80% sektör genelinde).

### Tourism / Specialised (1)

**57. Tur Rehberi (Tour Guide, TUREB lisanslı)** – ISCO-08 5113 – SELFEMPLOYEDINCOME – Start 24 – Ret 65 – Hump-shaped
| Age | 24 | 28 | 32 | 38 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| Gross TRY | 45,000 | 55,000 | 70,000 | 85,000 | 90,000 | 85,000 | 75,000 | 60,000 | 50,000 |
*Source*: Kültür ve Turizm Bakanlığı Olur 23.12.2024, sayı 6068095 – TUREB 2025 taban ücretleri (yabancı dil): günlük tur 4,435 TRY; transfer 2,223; gece turu 2,223; paket tur (24h+) 5,345; aylık taban 44,322 TRY net. Türkçe turlarda %70 (aylık 32,000 TRY net). Mevsimsel (Nisan–Ekim) gelirin %80'i; düşük sezon ciddi düşüş.

---

## 3. Income Curve Archetypes (applied in Turkey)

| Archetype | Logic | Typical Turkish professions |
|---|---|---|
| **Step-function** | Yearly kademe + 3-yearly derece; discrete annual jumps | Memur (öğretmen, hemşire, polis, subay, hakim/savcı, kamu doktoru, akademisyen) |
| **Logarithmic saturation** | Fast early skill build then plateau ~12–18 yrs | Hemşire, banka memuru, otel resepsiyonisti, klima teknisyeni, makine operatörü, kalite kontrol, aşçı, IT support, grafik tasarımcı |
| **Concave growth (sustained)** | Steady ~5–8% real increases, modest plateau | Yazılım geliştirici, mühendis, finansal analist, veri analisti, salaried mimar, İK müdürü, proje yöneticisi, KOBİ GM |
| **Gamma / log-normal** | Build clientele/reputation; right-skewed peak in 40s–50s; decline | Avukat, diş hekimi, eczacı (sahibi), SMMM, danışman, emlakçı, noter, sigorta acentesi |
| **Hump-shaped** | Physical earning peak 35–45, decline | Manual trades (kaynakçı, elektrikçi, tesisatçı, duvarcı, boyacı, marangoz), kamyon şoförü, taksi şoförü, garson, kuaför, tur rehberi, çiftçi |
| **Near-linear / flat** | Anchored to minimum wage; minimal real progression | Fabrika işçisi, tekstil işçisi, depo işçisi, kasiyer/satış elemanı, hasta bakıcı |

---

## 4. Turkey-Specific Structural Parameters

### 4.1 Minimum wage as wage floor
The minimum wage (asgari ücret) is set annually (since 2024, no mid-year adjustment) by the Asgari Ücret Tespit Komisyonu (tripartite). DİSK-AR's "Asgari Ücret Araştırması 2026" (December 2025), drawing on TÜİK Hanehalkı İşgücü Araştırması 2024 microdata, reports that **46.7% of private-sector workers earn at or below the 2024 net minimum wage of 17,002 TRY**, and 49.6% earn at or below 5% above it — roughly **8.8 million workers** (verbatim: "2024 itibarıyla Türkiye'de net asgari ücret düzeyi olan 17 bin 2 TL ve altında ücret aldığını beyan edenlerin oranı yüzde 46,7"). Per DİSK-AR's "Asgari Ücret Araştırması 2025": "2012 yılında brüt asgari ücret brüt ortalama ücretin yüzde 44'ü iken 2022'de yüzde 64'e yükseldi." This makes the minimum wage a structural anchor for retail, services, agriculture, light manufacturing, and the lower trades. For ICM purposes, expect significant clustering of starting wages exactly at the asgari ücret floor.

### 4.2 Civil-servant pay system
- **Formula**: Brüt = (Gösterge × Aylık Katsayısı) + (Ek Gösterge × Aylık Katsayısı) + (Taban Aylık Göstergesi × Taban Aylık Katsayısı) + Kıdem Aylığı + Özel Hizmet Tazminatı + Ek Ödeme + Aile/Çocuk Yardımı.
- **Ocak 2025 katsayılar**: per tuhis.org.tr 2025 ve Resmî Gazete; Temmuz 2025 itibariyle %15.57 revaluation (TÜFE farkı dahil) uygulandı.
- **Derece/kademe progression**: 1 kademe/yıl; 1 derece/3 yıl (asgari 1 yıl 3. kademede bekleme). Lisans mezunu 9/1'den başlar, 1/4'e ulaşması ~21 yıl.
- **Toplu sözleşme 2024–25**: Ocak 2025 %6 taban + enflasyon farkı (toplam ~%11.55); Temmuz 2025 %5 + enflasyon farkı (toplam ~%15.57). 2026 toplu sözleşme: Ocak %11, Temmuz %7 + enflasyon farkı.

### 4.3 SGK retirement regimes
- **4/a (SSK, private employees)**: 8 Sept 1999 öncesi EYT kapsamında yaş şartından muaf (Yasa 7438, Mart 2023). 1999–2008: kadın 58 / erkek 60. Post-2008 kademeli, 2036 itibarıyla 65 yaş.
- **4/b (Bağ-Kur, self-employed)**: 5400 prim + kadın 61/erkek 63 (kısmi); tam 9000 prim.
- **4/c (memur)**: yaş + 25 yıl (kadın) / 30 yıl (erkek) hizmet.
- **Yıpranma payı (fiili hizmet süresi zammı)**: polis, itfaiyeci, madenci, ICU/ER healthcare, basın kartlı gazeteci, uçuş personeli, bomba imha — 60–180 ek prim days/yıl; effective retirement 3–8 yrs earlier.

### 4.4 Tax wedge
Per the OECD's **Taxing Wages 2026** report (released 22 April 2026, covering 2025 data), Turkey's tax wedge for a single worker on the average wage is **40.3% of labour costs, ranking 14th among 38 OECD countries** and above the OECD average of 35.1% (P.A. Turkey: "Türkiye now ranks 14th among 38 OECD countries, with a tax wedge of 40.3%"). For minimum-wage earners the effective wedge is much lower (~17%) due to the 2022 exemption of asgari ücret from income tax (Yasa 7349). 2025 gelir vergisi: %15 / %20 / %27 / %35 / %40 (158K / 330K / 800K / 4.3M TRY/yıl eşikleriyle). SGK employee 14% + 1% işsizlik (cap at 9× minimum wage from Yasa 7566, Jan 2026).

### 4.5 Inflation and real wage compression
TÜFE: 2022 ~64%, 2023 ~65%, 2024 ~45%, Kasım 2025 yıllık 31.07%. Civil servants korumalı (6-aylık enflasyon farkı), özel sektörde otomatik endeksleme yok — Belçika sisteminden farklı. Real wages in low-skilled and minimum-wage segments compressed ~10–20% since 2022 (DİSK-AR 2025 Ücret Kayıpları İzleme Raporu). **The dataset's TRY figures should be re-indexed if used beyond 2026.**

### 4.6 Informal economy (kayıt dışı istihdam)
TÜİK 2024: ~27% genelde. Sektörel:
- Tarım ~80% kayıt dışı.
- İnşaat trades ~30%.
- Konaklama / restoran ~40%.
- Küçük perakende ~35%.
For taxi drivers, hairdressers, small-scale farmers, and construction labourers, actual earnings can be **20–60% higher** than official figures due to undeclared tips, cash sales, or off-the-books work.

### 4.7 Regional variation
Per TÜİK İl Bazında Bölgesel Sonuçlar (2024): per-capita disposable income İstanbul ~+50% vs national; eastern/southeastern Anatolia (Şırnak, Ağrı, Muş) ~-40%. Same role:
- Tech/finance: İstanbul +30–50% vs Anatolian provinces.
- Healthcare (kamu): equal nominally; bölge tazminatı in 5–6. bölge illerinde +10–20%.
- Trades: İstanbul/İzmir/Ankara +25–35% vs küçük şehir.

### 4.8 13th-month / bonus practices
- **Civil servants**: Ek ödeme structurally included; toplu sözleşme ikramiyesi marginal (~1,500 TRY/3 ay).
- **Banking**: Yılda 4 ikramiye (≈16-maaş eşdeğeri) İş Bankası, Garanti BBVA, Akbank, Yapı Kredi'de yaygın.
- **Private industry**: 1–2 ikramiye/yıl yaygın (bayram, performans); not universally guaranteed.

---

## 5. Confidence / Data-Quality Assessment

| Confidence | Profession categories | Rationale |
|---|---|---|
| **High** | Civil servants (öğretmen, polis, hemşire, hakim, subay, akademisyen), banking | 657 sayılı DMK formula yields exact figures; multiple corroborating sources (memurlar.net, kadimhukuk.com.tr, ayboga.av.tr). |
| **Medium-high** | Engineering (TMMOB tavsiye), salaried pharmacy/dentistry, lawyer (TBB AAÜT), accountant (TÜRMOB tarife), tour guide (Bakanlık taban) | Regulated minima exist; actual market pay tracks +0–40%. |
| **Medium** | IT/software, finance analyst, manager, designer, journalist, retail, hospitality | Crowdsourced (eleman.net, Kariyer.net); large samples but self-selection bias toward İstanbul/white-collar; nets grossed up by formula. |
| **Lower** | Self-employed (avukat, doktor, diş hekimi, eczacı sahibi, noter, danışman, emlakçı) | High variance; cash income adds uncertainty; median estimates only. |
| **Lowest** | Çiftçi, taksi şoförü, small-scale construction trades | Informal dominant; official TÜİK figure (19,788 TRY/ay tarım) significantly understates real-economy earnings. |

**Known caveats**:
- Memur gross figures: many sources quote net only; gross-up may vary ±5% by personal circumstances (medeni hal, çocuk, sendika, BES).
- Self-employed peak ages inferred from labour-economic models, not directly measured in Turkish samples.
- Hump-shape decline rates for trades approximated from international comparators (US BLS) given absence of Turkish longitudinal data.
- TÜİK Kazanç Yapısı latest full survey is 2022; 2024 partial update extrapolated using nominal wage growth.
- Aile hekimi 174,000 TRY/ay reflects full-capacity hekim; younger family physicians 50–70K (Aile Hekimliği Sözleşme ve Ödeme Yönetmeliği 10.07.2025 iyileştirmesi sonrası).

---

## 6. Recommendations

### Staged use
1. **Stage 1 — Direct ICM ingestion (immediate)**: Use per-profession tables as-is for population-level lifecycle simulations. Coverage is highest-confidence for the 25 most-populous professions (öğretmen, hemşire, polis, asgari ücretli işçi, çiftçi, kamyon şoförü, satış elemanı, mühendis, etc.). **Threshold**: refresh row if any single median datapoint varies more than ±15% from latest TÜİK/SGK release.
2. **Stage 2 — Inflation re-indexing (annual)**: Multiply 2025 values by cumulative TÜFE multiplier each January and July. For Ocak 2026, multiply by ~1.27 (announced minimum-wage increase); for civil-servant rows by Ocak 2026 katsayı revision (+18.6%).
3. **Stage 3 — Regional split (medium-term)**: Use TÜİK İl Bazında Bölgesel Sonuçlar (2024) for province-level multipliers (0.6× to 1.5× national).
4. **Stage 4 — Informal-economy adjustment (when modelling)**: For agriculture, construction trades, hospitality, and taxi, multiply gross by 1.20–1.50 in informal scenarios; flag separately.

### Validation gates before production
- Confirm asgari ücret floor holds for all near-linear professions in 2026 (33,030 TRY brüt minimum).
- Reproduce memur figures with memurlar.net robot using identical kademe/derece inputs.
- Cross-validate self-employed peaks (avukat, diş hekimi, noter) against TÜRMOB/TBB/TNB member surveys when available.

---

## 7. Caveats

- **Inflation**: All TRY figures are 2025-nominal. Given ~31% YoY TÜFE (Kasım 2025), figures lose ~30% real value annually until inflation normalises. Treat curves as a 2025 snapshot; apply forward CPI for projection.
- **EYT and pension reform uncertainty**: 2023 EYT created a one-off cohort effect; further kademeli emeklilik reform signalled in 2025 hükümet programı but not yet legislated as of May 2026.
- **Self-employed income**: For lawyers, doctors-in-private-practice, dentists, accountants, and notaries, median figures hide a long right tail. ICM scenario analysis should treat self-employed income as log-normally distributed with σ ≈ 0.6–0.8.
- **Gender pay gap**: Not modelled in this dataset. Per TÜİK Kazanç Yapısı İstatistikleri 2024 (cited in "İstatistiklerle Kadın 2024," March 2025), the gap is 17.4% for university graduates and 13.2% for primary-school graduates on annual brüt ücret-maaş basis; the overall economy-wide single figure is not formally published. Apply separate adjustment if needed.
- **Public-sector "package" vs base salary**: Memur figures include ek ödeme but exclude döner sermaye (where applicable), ek ders, nöbet, lojman, yabancı dil tazminatı, görev tazminatı, and bölge tazminatı (eastern provinces). Doctors in particular can earn 30–80% more than base via performance-based döner sermaye.
- **Source-quality flag**: Crowdsourced sites (eleman.net, Kariyer.net, secretcv.com) report self-selected samples skewed toward İstanbul and white-collar respondents. Treat their figures as upper-bound for non-İstanbul scenarios.
- **Currency volatility**: TRY-denominated outputs are sensitive to the FX regime. For scenarios comparing across currencies, TRY-to-USD/EUR conversion should be applied dynamically rather than using fixed 2025 rates.
- **Informal earnings**: Roughly 27% of total employment (TÜİK 2024) and ~80% of agricultural employment is informal; for those professions, the reported TÜİK figure understates real earning capacity by 20–60%.