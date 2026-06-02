# Indonesia Profession Income-Curve Dataset for an Intertemporal Capital Model (ICM)

## TL;DR
- This dataset delivers **56 Indonesian professions across 11 sectors**, each with a colloquial name, employment type (EMPLOYEESALARY / CIVILSERVANT / SELFEMPLOYEDINCOME), ISCO-08 code, start/retirement ages, a 6–10 point gross-monthly-IDR income curve, and one of six curve archetypes — anchored to BPS Sakernas August 2024 (national average net wage **Rp3,267,618/month**) and the PP 5/2024 civil-servant pay scale.
- Indonesia's labour market is structurally bifurcated: **57.95% of workers (83.83 million of 144.64 million employed in Aug 2024) are informal** with no fixed retirement and thin/volatile income data (low confidence), while the formal minority (60.81 million, 42.05%) follows transparent rules — provincial minimum wages (UMP 2026) spanning Rp2,317,601 (West Java) to Rp5,729,876 (Jakarta), a mandatory ~1-month THR religious bonus (13th-month pay), and rigid civil-servant golongan step-scales.
- Six curve archetypes recur: **step-function** (civil servants/police/military/judges), **logarithmic saturation** (tech/white-collar), **concave sustained growth** (doctors/managers/engineers), **gamma/log-normal** (self-employed professionals), **hump-shaped** (physical-decline trades/transport), and **near-linear** (minimum-wage-bound service/blue-collar work).

## Key Findings

**1. The data is reliable only for the formal sector.** In August 2024 only 60.81 million people (42.05%) of the 144.64 million employed Indonesians were in formal activities; the remaining 83.83 million (57.95%, per BPS Plt Kepala Amalia Adininggar Widyasanti) are informal (self-employed, family workers, casual labour). For informal professions (farmer, fisherman, street vendor, domestic worker, ojek driver) income figures are sparse, volatile, and carry wide variance bands and low confidence.

**2. Civil-servant pay is a clean step-function — but base salary is only the floor.** The PP 5/2024 base-salary (gaji pokok) table runs from Rp1,685,700 (Golongan I/a, 0 years) to Rp6,373,200 (Golongan IV/e, 32 years), with seniority steps every two years of masa kerja golongan (MKG). Crucially, tunjangan kinerja (tukin) ranges from ~Rp2 million up to Rp117,375,000/month (highest, DJP Kemenkeu echelon-I), so total take-home can be many multiples of base; police/military/judges add large position allowances.

**3. The national wage-age curve peaks at 55–59 then falls.** BPS Sakernas Aug 2024: ages 15–19 earn Rp1,899,846/month, rising to a peak Rp3,930,678 at 55–59 (50–54 close behind at Rp3,926,132), then dropping to Rp2,630,986 at 60+. This validates a concave-then-declining lifecycle shape for the average worker, and a sharper hump for physical occupations.

**4. Regional dispersion is enormous.** Jakarta's UMP 2026 (Rp5,729,876, +6.17% YoY) is ~2.5× West Java's (Rp2,317,601). The same job title can pay double in Jakarta versus an outer-island province. All curves below are calibrated to Java/Jakarta-metro norms unless noted; multiply by ~0.6–0.8 for low-UMP provinces.

**5. White-collar/blue-collar lifetime growth differs sharply.** A university graduate (D-IV/S1/S2/S3) averaged Rp4.96M vs Rp2.08M for primary-educated (≤SD) workers in Aug 2024 (BPS) — a 2.4× gap that widens over a career. Tech and managerial roles can grow 4–10× their starting salary; minimum-wage-bound roles barely outpace inflation.

## Details: Structural Parameters (Indonesia-specific)

### Minimum wage (UMP/UMK)
- **UMP 2026** (effective 1 Jan 2026, under PP 49/2025): Jakarta Rp5,729,876 (highest, +6.17% from Rp5,396,760); West Java Rp2,317,601 (lowest); Central Java Rp2,327,386; Yogyakarta Rp2,417,495; East Java Rp2,446,880; Bali Rp3,207,459. Increases ranged from **+9.07% (Central Sulawesi, highest) to 0% (Papua Tengah, unchanged)**.
- **UMP 2025**: Jakarta Rp5,396,761; the 2025 round applied a flat +6.5% (Permenaker 16/2024).
- **UMK (city/regency)** often exceeds provincial UMP in industrial zones: Karawang, Bekasi, and Cikarang-area UMKs run ~Rp5.0–5.5M, above Jakarta's UMP. UMP applies to workers with <1 year tenure; longer-tenure pay follows company scales.
- Two provinces (Aceh, Papua Pegunungan) had not finalised 2026 UMP as of late December 2025.

### THR (Tunjangan Hari Raya) — 13th-month religious bonus
- Mandatory under Permenaker 6/2016: workers with ≥12 months continuous service receive **1 full month's wage** (gaji pokok + fixed allowances); pro-rated (months/12) below 12 months. Paid ≤7 days before the religious holiday, in full, no instalments.
- **Annualisation:** private-sector gross annual ≈ **13 × gross monthly**. Civil servants/ASN additionally receive a **gaji ke-13** (PP 14/2024 / PP 11/2025), so ASN annual ≈ **14 × monthly**.

### Civil-servant (PNS/ASN) salary structure
- Base scale: **PP 5/2024** (19th amendment to PP 7/1977; ratified by President Joko Widodo 26 Jan 2024, Lembaran Negara 2024 No. 15), +8% in 2024. Golongan I–IV, each with ruang (a–e) and MKG steps 0–32 years.
- Reference points: I/a 0yr = Rp1,685,700; III/a (S1 entry) 0yr = Rp2,785,700; III/a MKG 5 = Rp2,964,000; IV/e 32yr = Rp6,373,200.
- On top of gaji pokok: **tunjangan kinerja (tukin), ranging ~Rp2M up to Rp117,375,000/month** by institution and job class; tunjangan keluarga (spouse 10%, child 2% ×2); tunjangan beras; uang makan; and for teachers/lecturers the tunjangan profesi (TPG, certified ~Rp2M/month or 1× base for ASN). A wacana (proposal) of a 16% ASN raise for 2025–2026 remains unimplemented as of early 2026.

### BPJS social security (contribution split)
- **BPJS Ketenagakerjaan (employment):** JHT (old-age savings) 5.7% = 3.7% employer + 2% employee; JP (pension) 3% = 2% employer + 1% employee, capped on wages up to Rp10,547,400 (2026; was Rp8,754,600); JKK (work-accident) 0.24–1.74% employer-only by risk; JKM (death) 0.3% employer; JKP (job-loss) 0.46% (government + recomposition). Employee payroll deduction is typically ~3% (2% JHT + 1% JP).
- **BPJS Kesehatan (health):** 5% of wage = 4% employer + 1% employee (wage cap applies). [confidence: medium]

### Retirement ages
- **BPJS-TK pension (JP) claim age:** 59 in 2025 (PP 45/2015), rising +1 year every 3 years to a ceiling of 65 (next step to 60 due ~2028). JHT can be withdrawn at 56.
- **PNS (PP 11/2017 & PP 17/2020):** 58 (administrative posts, junior/expert functional ahli pertama & muda, skilled functional); 60 (high leadership / madya functional, and teachers/guru); 65 (ahli utama functional, and lecturers/dosen); 70 (professors/guru besar, senior researchers). Judges and prosecutors generally 60+.
- **TNI/POLRI:** enlisted (tamtama/bintara) ~53; officers ~58; senior generals 58–60+.
- **Informal sector:** no statutory retirement — work continues into the 60s/70s as physical ability allows; BPS shows 60+ earners drop to Rp2,630,986.

### National wage benchmarks (BPS Sakernas, Aug 2024)
- National average net wage: **Rp3,267,618/month** (+2.81% YoY). Male Rp3,541,231; female Rp2,766,149.
- By sector (highest→lowest): **Mining Rp5.23M** (highest), Finance/insurance Rp5.08M, Info/communication Rp4.98M, Electricity/gas Rp4.83M, Real estate Rp4.30M, Public admin Rp4.16M, Professional services Rp4.14M, Transport Rp3.98M, Health Rp3.80M, Construction Rp3.29M, Manufacturing Rp3.25M, Water/waste Rp2.95M, Education Rp2.86M, Wholesale/retail Rp2.85M, Accommodation/F&B Rp2.44M, Agriculture Rp2.41M, **Other services Rp1.99M** (lowest). 10 of 17 sectors paid above the national average.
- By education: ≤SD Rp2.08M; SMP Rp2.38M; SMA/SMK Rp3.09M; Diploma Rp4.25M; D-IV/S1/S2/S3 Rp4.96M.
- By age: 15–19 Rp1,899,846 → peak 55–59 Rp3,930,678 → 60+ Rp2,630,986.
- **Note:** BPS figures are NET (after compulsory deductions and PPh21). Salary-guide figures below are gross/advertised. Gross ≈ net for low earners below the PTKP tax threshold (Rp4.5M/month); for higher earners gross exceeds net by the PPh21 + ~3% BPJS employee share.

## Details: Profession Dataset by Sector

Confidence key: **H** = official barema/golongan or BPS; **M** = salary-guide P50 by experience band; **L** = sparse informal/self-employed estimate. All figures gross monthly IDR unless noted, Java/Jakarta-metro calibration.

### Sector 1 — Healthcare

**Nurse / Perawat** — EMPLOYEESALARY (private) or CIVILSERVANT — ISCO 2221 — start 23, retire 58 (PNS) / 59 (private) — archetype: concave growth — confidence M
| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 |
|---|---|---|---|---|---|---|---|---|
| IDR | 3,200,000 | 3,800,000 | 4,500,000 | 5,200,000 | 5,800,000 | 6,300,000 | 6,800,000 | 7,200,000 |

**General Practitioner / Dokter Umum** — EMPLOYEESALARY or SELFEMPLOYEDINCOME — ISCO 2211 — start 25, retire 60 — archetype: concave growth — confidence M
| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| IDR | 7,000,000 | 9,000,000 | 11,000,000 | 13,000,000 | 15,000,000 | 16,500,000 | 18,000,000 | 19,000,000 |

**Specialist Doctor / Dokter Spesialis** — SELFEMPLOYEDINCOME (mixed) — ISCO 2212 — start 32, retire 65 — archetype: concave growth (high) — confidence M
| Age | 32 | 37 | 42 | 47 | 52 | 57 | 62 | 65 |
|---|---|---|---|---|---|---|---|---|
| IDR | 23,000,000 | 35,000,000 | 50,000,000 | 65,000,000 | 75,000,000 | 85,000,000 | 90,000,000 | 90,000,000 |

**Midwife / Bidan** — CIVILSERVANT or EMPLOYEESALARY — ISCO 2222 — start 22, retire 58 — archetype: step-function (PNS) / concave — confidence M
| Age | 22 | 27 | 32 | 37 | 42 | 47 | 52 | 58 |
|---|---|---|---|---|---|---|---|---|
| IDR | 3,000,000 | 3,600,000 | 4,200,000 | 4,800,000 | 5,400,000 | 6,000,000 | 6,500,000 | 7,000,000 |

**Pharmacist / Apoteker** — EMPLOYEESALARY — ISCO 2262 — start 24, retire 58 — archetype: concave growth — confidence M
| Age | 24 | 29 | 34 | 39 | 44 | 49 | 54 | 58 |
|---|---|---|---|---|---|---|---|---|
| IDR | 4,500,000 | 5,500,000 | 7,000,000 | 8,500,000 | 10,000,000 | 11,000,000 | 12,000,000 | 12,500,000 |

**Dentist / Dokter Gigi** — SELFEMPLOYEDINCOME (mixed) — ISCO 2261 — start 25, retire 62 — archetype: gamma/log-normal — confidence M
| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 62 |
|---|---|---|---|---|---|---|---|---|
| IDR | 6,000,000 | 10,000,000 | 15,000,000 | 20,000,000 | 24,000,000 | 25,000,000 | 23,000,000 | 18,000,000 |

### Sector 2 — Education

**Primary (SD) Teacher / Guru SD (PNS)** — CIVILSERVANT (PNS/PPPK) — ISCO 2341 — start 24, retire 60 — archetype: step-function — confidence H
| Age | 24 | 29 | 34 | 39 | 44 | 49 | 54 | 60 |
|---|---|---|---|---|---|---|---|---|
| IDR (base+TPG) | 4,800,000 | 5,300,000 | 5,800,000 | 6,400,000 | 7,000,000 | 7,500,000 | 8,000,000 | 8,500,000 |

**Primary Teacher (honorer) / Guru Honorer** — EMPLOYEESALARY — ISCO 2341 — start 22, retire 60 — archetype: near-linear (very low; 74% of honorer earn <Rp2M/month per IDEAS 2024) — confidence M
| Age | 22 | 30 | 40 | 50 | 60 |
|---|---|---|---|---|---|
| IDR | 1,000,000 | 1,500,000 | 2,000,000 | 2,500,000 | 2,800,000 |

**Secondary Teacher / Guru SMA-SMK** — CIVILSERVANT — ISCO 2330 — start 24, retire 60 — archetype: step-function — confidence H
| Age | 24 | 29 | 34 | 39 | 44 | 49 | 54 | 60 |
|---|---|---|---|---|---|---|---|---|
| IDR (base+TPG) | 5,000,000 | 5,600,000 | 6,200,000 | 6,900,000 | 7,500,000 | 8,200,000 | 8,800,000 | 9,200,000 |

**University Lecturer / Dosen (PNS)** — CIVILSERVANT (PNS) — ISCO 2310 — start 27, retire 65 (70 if professor) — archetype: step-function — confidence H
| Age | 27 | 32 | 37 | 42 | 47 | 52 | 57 | 62 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| IDR (base+tunj) | 6,000,000 | 7,500,000 | 9,500,000 | 12,000,000 | 15,000,000 | 18,000,000 | 21,000,000 | 24,000,000 | 26,000,000 |

### Sector 3 — Public Sector / Civil Servants

**PNS Administrative Clerk / Staf PNS** — CIVILSERVANT — ISCO 4110 — start 23, retire 58 — archetype: step-function — confidence H
| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 |
|---|---|---|---|---|---|---|---|---|
| IDR (base+tukin) | 4,000,000 | 4,800,000 | 5,600,000 | 6,500,000 | 7,300,000 | 8,000,000 | 8,700,000 | 9,300,000 |

**Police Officer / Polisi (POLRI)** — CIVILSERVANT — ISCO 5412 — start 20, retire 58 — archetype: step-function — confidence H (gaji pokok per PP 7/2024 Rp1,775,000–Rp6,405,500; tukin to Rp29,085,000 for class 17)
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| IDR (gapok+tukin) | 4,000,000 | 5,500,000 | 7,000,000 | 9,000,000 | 11,000,000 | 13,000,000 | 15,000,000 | 17,000,000 | 18,000,000 |

**Soldier / TNI** — CIVILSERVANT — ISCO 0110 — start 20, retire 53 (enlisted) / 58 (officer) — archetype: step-function — confidence H (gaji pokok per PP 6/2024 Rp1,775,000–Rp6,211,200)
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 53 |
|---|---|---|---|---|---|---|---|---|
| IDR (gapok+tukin) | 3,800,000 | 5,000,000 | 6,500,000 | 8,000,000 | 10,000,000 | 12,000,000 | 14,000,000 | 15,000,000 |

**Judge / Hakim** — CIVILSERVANT — ISCO 2612 — start 28, retire 65 — archetype: step-function (steep) — confidence H (PP 94/2012 base = PNS scale; position allowance to ~Rp40M first-instance/banding; PP 42/2025 raised PT chief to Rp110.5M)
| Age | 28 | 33 | 38 | 43 | 48 | 53 | 58 | 63 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| IDR (gapok+tunj jabatan) | 14,000,000 | 18,000,000 | 24,000,000 | 30,000,000 | 38,000,000 | 50,000,000 | 70,000,000 | 95,000,000 | 101,000,000 |

### Sector 4 — White-Collar Private

**Accountant / Akuntan** — EMPLOYEESALARY — ISCO 2411 — start 22, retire 58 — archetype: logarithmic saturation — confidence M
| Age | 22 | 27 | 32 | 37 | 42 | 47 | 52 | 58 |
|---|---|---|---|---|---|---|---|---|
| IDR | 5,000,000 | 7,500,000 | 11,000,000 | 15,000,000 | 18,000,000 | 21,000,000 | 23,000,000 | 24,000,000 |

**Bank Employee / Pegawai Bank** — EMPLOYEESALARY — ISCO 4211/1346 — start 22, retire 56 — archetype: concave growth — confidence M
| Age | 22 | 27 | 32 | 37 | 42 | 47 | 52 | 56 |
|---|---|---|---|---|---|---|---|---|
| IDR | 5,000,000 | 7,000,000 | 10,000,000 | 14,000,000 | 18,000,000 | 22,000,000 | 25,000,000 | 27,000,000 |

**Software Developer / Programmer** — EMPLOYEESALARY — ISCO 2512 — start 22, retire 55 — archetype: logarithmic saturation — confidence M
| Age | 22 | 25 | 28 | 32 | 36 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|---|
| IDR | 6,000,000 | 9,000,000 | 13,000,000 | 18,000,000 | 24,000,000 | 28,000,000 | 32,000,000 | 35,000,000 | 36,000,000 |

**Data Analyst/Scientist / Analis Data** — EMPLOYEESALARY — ISCO 2120 — start 23, retire 55 — archetype: logarithmic saturation — confidence M
| Age | 23 | 27 | 31 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|
| IDR | 8,000,000 | 14,000,000 | 22,000,000 | 31,000,000 | 45,000,000 | 60,000,000 | 70,000,000 | 75,000,000 |

**Financial Analyst / Analis Keuangan** — EMPLOYEESALARY — ISCO 2413 — start 23, retire 57 — archetype: concave growth — confidence M
| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 57 |
|---|---|---|---|---|---|---|---|---|
| IDR | 6,000,000 | 9,000,000 | 13,000,000 | 18,000,000 | 24,000,000 | 30,000,000 | 35,000,000 | 38,000,000 |

**HR Manager / Manajer SDM** — EMPLOYEESALARY — ISCO 1212 — start 23 (staff), retire 57 — archetype: concave growth — confidence M
| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 57 |
|---|---|---|---|---|---|---|---|---|
| IDR | 6,000,000 | 10,000,000 | 18,000,000 | 30,000,000 | 42,000,000 | 55,000,000 | 65,000,000 | 70,000,000 |

**Marketing Manager / Manajer Pemasaran** — EMPLOYEESALARY — ISCO 1221 — start 23, retire 57 — archetype: concave growth — confidence M (Robert Walters Indonesia B2C senior marketing/brand roles ~Rp350–900M/year)
| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 57 |
|---|---|---|---|---|---|---|---|---|
| IDR | 6,000,000 | 11,000,000 | 20,000,000 | 33,000,000 | 48,000,000 | 60,000,000 | 70,000,000 | 75,000,000 |

**Civil Engineer / Insinyur Sipil** — EMPLOYEESALARY — ISCO 2142 — start 23, retire 58 — archetype: concave growth — confidence M
| Age | 23 | 28 | 33 | 38 | 43 | 48 | 53 | 58 |
|---|---|---|---|---|---|---|---|---|
| IDR | 5,500,000 | 8,000,000 | 12,000,000 | 17,000,000 | 22,000,000 | 26,000,000 | 29,000,000 | 30,000,000 |

**Project Manager / Manajer Proyek** — EMPLOYEESALARY — ISCO 1213 — start 28, retire 58 — archetype: concave growth — confidence M
| Age | 28 | 33 | 38 | 43 | 48 | 53 | 58 |
|---|---|---|---|---|---|---|---|
| IDR | 12,000,000 | 18,000,000 | 25,000,000 | 32,000,000 | 38,000,000 | 42,000,000 | 45,000,000 |

**Journalist / Jurnalis** — EMPLOYEESALARY — ISCO 2642 — start 22, retire 58 — archetype: logarithmic saturation (low ceiling) — confidence M
| Age | 22 | 28 | 34 | 40 | 46 | 52 | 58 |
|---|---|---|---|---|---|---|---|
| IDR | 4,000,000 | 5,500,000 | 7,000,000 | 8,500,000 | 9,500,000 | 10,500,000 | 11,000,000 |

**Graphic Designer / Desainer Grafis** — EMPLOYEESALARY or SELFEMPLOYEDINCOME — ISCO 2166 — start 21, retire 55 — archetype: logarithmic saturation — confidence M
| Age | 21 | 26 | 31 | 36 | 41 | 46 | 51 | 55 |
|---|---|---|---|---|---|---|---|---|
| IDR | 3,500,000 | 5,500,000 | 8,000,000 | 10,000,000 | 12,000,000 | 13,000,000 | 14,000,000 | 14,500,000 |

### Sector 5 — Skilled Trades

**Electrician / Tukang Listrik** — SELFEMPLOYEDINCOME or EMPLOYEESALARY — ISCO 7411 — start 19, retire 60 — archetype: hump-shaped — confidence M
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| IDR | 2,800,000 | 3,800,000 | 4,800,000 | 5,500,000 | 5,800,000 | 5,800,000 | 5,500,000 | 5,000,000 | 4,500,000 |

**Plumber / Tukang Ledeng** — SELFEMPLOYEDINCOME — ISCO 7126 — start 19, retire 60 — archetype: hump-shaped — confidence M
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| IDR | 2,800,000 | 3,800,000 | 4,500,000 | 5,000,000 | 5,200,000 | 5,200,000 | 4,800,000 | 4,300,000 | 3,800,000 |

**Carpenter / Tukang Kayu** — SELFEMPLOYEDINCOME — ISCO 7115 — start 18, retire 60 — archetype: hump-shaped — confidence M
| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| IDR | 2,500,000 | 3,300,000 | 4,000,000 | 4,300,000 | 4,300,000 | 4,000,000 | 3,700,000 | 3,300,000 | 2,800,000 |

**Welder / Tukang Las** — EMPLOYEESALARY or SELFEMPLOYEDINCOME — ISCO 7212 — start 19, retire 58 — archetype: hump-shaped — confidence M
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| IDR | 3,000,000 | 4,000,000 | 5,000,000 | 5,500,000 | 5,500,000 | 5,200,000 | 4,800,000 | 4,300,000 | 4,000,000 |

**Mason / Tukang Batu** — SELFEMPLOYEDINCOME — ISCO 7112 — start 18, retire 58 — archetype: hump-shaped — confidence M
| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| IDR | 2,500,000 | 3,300,000 | 3,800,000 | 4,000,000 | 4,000,000 | 3,700,000 | 3,400,000 | 3,000,000 | 2,700,000 |

**HVAC/AC Technician / Teknisi AC** — SELFEMPLOYEDINCOME or EMPLOYEESALARY — ISCO 7127 — start 19, retire 58 — archetype: hump-shaped — confidence M
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| IDR | 3,000,000 | 4,000,000 | 4,800,000 | 5,200,000 | 5,300,000 | 5,200,000 | 4,800,000 | 4,400,000 | 4,000,000 |

**Auto Mechanic / Montir** — EMPLOYEESALARY or SELFEMPLOYEDINCOME — ISCO 7231 — start 18, retire 58 — archetype: hump-shaped — confidence M
| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 58 |
|---|---|---|---|---|---|---|---|---|---|
| IDR | 2,800,000 | 4,000,000 | 4,800,000 | 5,200,000 | 5,300,000 | 5,000,000 | 4,700,000 | 4,300,000 | 4,000,000 |

### Sector 6 — Blue-Collar / Industrial

**Factory Worker / Buruh Pabrik** — EMPLOYEESALARY — ISCO 9329 — start 19, retire 55 — archetype: near-linear (UMK-bound) — confidence M
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|
| IDR | 3,200,000 | 3,800,000 | 4,300,000 | 4,800,000 | 5,200,000 | 5,500,000 | 5,700,000 | 5,800,000 |

**Machine Operator / Operator Produksi** — EMPLOYEESALARY — ISCO 8189 — start 19, retire 55 — archetype: near-linear — confidence M
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|
| IDR | 3,300,000 | 4,000,000 | 4,600,000 | 5,000,000 | 5,300,000 | 5,500,000 | 5,700,000 | 5,800,000 |

**Warehouse Worker / Pekerja Gudang** — EMPLOYEESALARY — ISCO 9333 — start 19, retire 55 — archetype: near-linear — confidence M
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|
| IDR | 3,000,000 | 3,500,000 | 4,000,000 | 4,300,000 | 4,600,000 | 4,800,000 | 5,000,000 | 5,100,000 |

**Garment/Textile Worker / Buruh Garmen** — EMPLOYEESALARY — ISCO 8153 — start 18, retire 55 — archetype: near-linear (lowest) — confidence M
| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|
| IDR | 2,500,000 | 3,000,000 | 3,300,000 | 3,600,000 | 3,800,000 | 4,000,000 | 4,100,000 | 4,200,000 |

### Sector 7 — Transport

**Truck Driver / Sopir Truk** — EMPLOYEESALARY or SELFEMPLOYEDINCOME — ISCO 8332 — start 22, retire 58 — archetype: hump-shaped — confidence M (Jakarta long-haul can reach ~Rp10.3M; Gajimu P50 ~Rp3.5–8.7M)
| Age | 22 | 28 | 34 | 40 | 46 | 52 | 58 |
|---|---|---|---|---|---|---|---|
| IDR | 3,500,000 | 5,000,000 | 6,500,000 | 7,500,000 | 7,500,000 | 7,000,000 | 6,000,000 |

**Bus Driver / Sopir Bus** — EMPLOYEESALARY — ISCO 8331 — start 24, retire 58 — archetype: hump-shaped — confidence M
| Age | 24 | 30 | 36 | 42 | 48 | 54 | 58 |
|---|---|---|---|---|---|---|---|
| IDR | 3,500,000 | 4,300,000 | 5,000,000 | 5,300,000 | 5,200,000 | 4,800,000 | 4,300,000 |

**Ojek/Motorcycle-Taxi Driver / Ojek Online** — SELFEMPLOYEDINCOME — ISCO 8321 — start 20, retire 60 — archetype: hump-shaped (flat) — confidence L (LIPS 2024 survey avg ~Rp2.4M; Grab full-time "Jawara" tier up to ~Rp6.8M)
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| IDR | 3,000,000 | 3,500,000 | 3,800,000 | 3,800,000 | 3,600,000 | 3,400,000 | 3,000,000 | 2,600,000 | 2,200,000 |

**Taxi Driver / Sopir Taksi** — SELFEMPLOYEDINCOME or EMPLOYEESALARY — ISCO 8322 — start 24, retire 60 — archetype: hump-shaped — confidence L (Grab R4 full-time up to ~Rp18M Bali)
| Age | 24 | 30 | 36 | 42 | 48 | 54 | 60 |
|---|---|---|---|---|---|---|---|
| IDR | 4,000,000 | 5,000,000 | 5,500,000 | 5,500,000 | 5,200,000 | 4,700,000 | 4,000,000 |

### Sector 8 — Services / Informal

**Retail Salesperson / Pramuniaga** — EMPLOYEESALARY — ISCO 5223 — start 19, retire 55 — archetype: near-linear — confidence M
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|
| IDR | 2,800,000 | 3,300,000 | 3,700,000 | 4,000,000 | 4,200,000 | 4,400,000 | 4,500,000 | 4,600,000 |

**Waiter / Pelayan-Pramusaji** — EMPLOYEESALARY — ISCO 5131 — start 18, retire 50 — archetype: near-linear — confidence M (Gajimu: ~Rp2.7M start, ~Rp3.2–6.1M after 5 yrs)
| Age | 18 | 24 | 30 | 36 | 42 | 48 | 50 |
|---|---|---|---|---|---|---|---|
| IDR | 2,700,000 | 3,200,000 | 3,700,000 | 4,200,000 | 4,700,000 | 5,000,000 | 5,200,000 |

**Hairdresser / Penata Rambut** — SELFEMPLOYEDINCOME — ISCO 5141 — start 18, retire 60 — archetype: gamma/log-normal — confidence L
| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| IDR | 2,000,000 | 3,000,000 | 4,000,000 | 4,500,000 | 4,500,000 | 4,200,000 | 3,800,000 | 3,400,000 | 3,000,000 |

**Hotel Receptionist / Resepsionis Hotel** — EMPLOYEESALARY — ISCO 4224 — start 21, retire 56 — archetype: concave growth (low) — confidence M
| Age | 21 | 27 | 33 | 39 | 45 | 51 | 56 |
|---|---|---|---|---|---|---|---|
| IDR | 3,500,000 | 4,200,000 | 5,000,000 | 5,800,000 | 6,400,000 | 6,800,000 | 7,000,000 |

**Domestic Worker / ART** — EMPLOYEESALARY (informal) — ISCO 9111 — start 18, retire 60 — archetype: near-linear (flat, low; BPS Aug 2024 avg ~Rp1.99M, Jakarta live-in Rp2.3–2.5M) — confidence L
| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| IDR | 1,800,000 | 2,000,000 | 2,200,000 | 2,400,000 | 2,500,000 | 2,500,000 | 2,400,000 | 2,200,000 | 2,000,000 |

**Street Vendor / Pedagang Kaki Lima** — SELFEMPLOYEDINCOME — ISCO 5212 — start 20, retire 65 — archetype: gamma/log-normal (flat) — confidence L
| Age | 20 | 28 | 36 | 44 | 52 | 60 | 65 |
|---|---|---|---|---|---|---|---|
| IDR | 2,000,000 | 3,000,000 | 3,800,000 | 4,000,000 | 3,700,000 | 3,200,000 | 2,800,000 |

**Security Guard / Satpam** — EMPLOYEESALARY — ISCO 5414 — start 20, retire 56 — archetype: near-linear — confidence M (Indeed avg Rp3,717,176; range Rp2M perumahan to Rp10M oil&gas)
| Age | 20 | 26 | 32 | 38 | 44 | 50 | 56 |
|---|---|---|---|---|---|---|---|
| IDR | 3,000,000 | 3,500,000 | 4,000,000 | 4,300,000 | 4,600,000 | 4,800,000 | 5,000,000 |

### Sector 9 — Self-Employed Professionals

**Lawyer / Pengacara** — SELFEMPLOYEDINCOME — ISCO 2611 — start 24, retire 65 — archetype: gamma/log-normal — confidence M (Gajimu start ~Rp6–13.6M; senior in foreign-affiliated firms can reach hundreds of millions/year)
| Age | 24 | 30 | 36 | 42 | 48 | 54 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|
| IDR | 6,000,000 | 12,000,000 | 22,000,000 | 35,000,000 | 45,000,000 | 50,000,000 | 45,000,000 | 38,000,000 |

**Notary / Notaris** — SELFEMPLOYEDINCOME — ISCO 2619 — start 30, retire 67 — archetype: gamma/log-normal — confidence M (income = honorarium per UU Jabatan Notaris: ≤2.5% on transactions ≤Rp100M, ≤1% above Rp1B; big-city seniors reach hundreds of millions/month)
| Age | 30 | 36 | 42 | 48 | 54 | 60 | 67 |
|---|---|---|---|---|---|---|---|
| IDR | 7,000,000 | 12,000,000 | 20,000,000 | 30,000,000 | 35,000,000 | 32,000,000 | 25,000,000 |

**Architect / Arsitek** — SELFEMPLOYEDINCOME or EMPLOYEESALARY — ISCO 2161 — start 24, retire 62 — archetype: gamma/log-normal — confidence M
| Age | 24 | 30 | 36 | 42 | 48 | 54 | 60 | 62 |
|---|---|---|---|---|---|---|---|---|
| IDR | 5,000,000 | 8,000,000 | 13,000,000 | 18,000,000 | 22,000,000 | 23,000,000 | 21,000,000 | 19,000,000 |

**Independent Consultant / Konsultan** — SELFEMPLOYEDINCOME — ISCO 2421 — start 30, retire 62 — archetype: gamma/log-normal — confidence M
| Age | 30 | 36 | 42 | 48 | 54 | 60 | 62 |
|---|---|---|---|---|---|---|---|
| IDR | 12,000,000 | 18,000,000 | 25,000,000 | 30,000,000 | 32,000,000 | 30,000,000 | 28,000,000 |

**Real Estate Agent / Agen Properti** — SELFEMPLOYEDINCOME — ISCO 3334 — start 23, retire 60 — archetype: gamma/log-normal (volatile, commission) — confidence L
| Age | 23 | 30 | 36 | 42 | 48 | 54 | 60 |
|---|---|---|---|---|---|---|---|
| IDR | 3,500,000 | 7,000,000 | 12,000,000 | 15,000,000 | 15,000,000 | 13,000,000 | 10,000,000 |

### Sector 10 — Agriculture

**Farmer / Petani** — SELFEMPLOYEDINCOME — ISCO 6111 — start 20, retire 70 — archetype: gamma/log-normal (very low) — confidence L (BPS: small-scale net ~Rp436k/month, large-scale ~Rp1.9M/month)
| Age | 20 | 30 | 40 | 50 | 60 | 70 |
|---|---|---|---|---|---|---|
| IDR | 1,200,000 | 1,600,000 | 1,900,000 | 1,900,000 | 1,600,000 | 1,300,000 |

**Fisherman / Nelayan** — SELFEMPLOYEDINCOME — ISCO 6222 — start 18, retire 65 — archetype: hump-shaped (low) — confidence L
| Age | 18 | 25 | 32 | 40 | 48 | 56 | 65 |
|---|---|---|---|---|---|---|---|
| IDR | 1,800,000 | 2,500,000 | 3,000,000 | 3,200,000 | 3,000,000 | 2,600,000 | 2,000,000 |

**Farm Labourer / Buruh Tani** — EMPLOYEESALARY (casual) — ISCO 9211 — start 16, retire 65 — archetype: near-linear (flat, low; BPS agriculture sector avg Rp2.41M, nominal daily wage ~Rp59k) — confidence M
| Age | 16 | 25 | 35 | 45 | 55 | 65 |
|---|---|---|---|---|---|---|
| IDR | 1,500,000 | 1,800,000 | 2,000,000 | 2,000,000 | 1,800,000 | 1,500,000 |

### Sector 11 — Executives

**SME Director / CEO / Direktur UKM** — SELFEMPLOYEDINCOME or EMPLOYEESALARY — ISCO 1120 — start 35, retire 65 — archetype: concave growth (high) — confidence L
| Age | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|
| IDR | 25,000,000 | 35,000,000 | 50,000,000 | 65,000,000 | 80,000,000 | 90,000,000 | 95,000,000 |

## Details: Curve Archetype Summary

1. **Step-function** — discrete seniority jumps on a published barema. Professions: PNS clerk, SD/secondary teacher (PNS), lecturer, police, military, judge, midwife (PNS). Driven by golongan + MKG (every 2 years) under PP 5/2024; model as a monotonic staircase with ~3–8% jumps and a hard base-salary cap at IV/e, layered with tukin/position allowances.

2. **Logarithmic saturation** — steep early growth (skills premium) then a plateau as the role ceiling is hit. Professions: software developer, data analyst, accountant, journalist, graphic designer. Typically 3–4× growth concentrated in the first 10–12 years.

3. **Concave sustained growth** — smooth, continuing rises with no sharp early spike and no late decline. Professions: GP, specialist doctor, bank employee, financial analyst, HR/marketing manager, civil engineer, project manager, hotel receptionist, SME director. Compensation tracks accumulating responsibility/reputation.

4. **Gamma / log-normal** — slow start, mid-to-late-career peak, then decline as client base/energy wanes. Professions: lawyer, notary, architect, consultant, dentist, real estate agent, hairdresser, street vendor, farmer. Model with a right-skewed peak around age 48–55 and a soft decline.

5. **Hump-shaped** — rises with physical skill, peaks ~35–45, then declines as the body ages. Professions: electrician, plumber, carpenter, welder, mason, AC technician, mechanic, truck/bus/taxi/ojek driver, fisherman. Peak-to-late-career drop of ~20–35%.

6. **Near-linear** — tracks minimum-wage indexation with little skill premium. Professions: factory/garment/warehouse worker, machine operator, retail salesperson, waiter, security guard, domestic worker, farm labourer, honorer teacher. Model as UMP/UMK growth (~6–7%/year nominal) plus a modest tenure bump.

## Recommendations

1. **Wire the structural parameters in as global model inputs first.** Set THR = +1 month (private) / +2 months (ASN, incl. gaji-13) on the annual multiplier; apply the BPJS employee deduction (~3% Ketenagakerjaan + 1% Kesehatan) and PPh21 to convert gross→net; and set retirement-age switches (58/60/65/70 for ASN by track, 59-rising-to-65 for private BPJS, no fixed age for informal). These dominate lifecycle outcomes more than per-profession curve precision.

2. **Stage the income curves by confidence tier.** Treat H-confidence step-functions (all civil servants, police, military, judges, PNS teachers/lecturers) as near-exact — they are legislated, though tukin layering adds variance. Treat M-confidence salary-guide curves (most private white-collar, healthcare, trades, blue-collar) as P50 central estimates with ±25% bands. Treat L-confidence informal curves (farmer, fisherman, ojek, ART, street vendor, real estate agent, SME director) as indicative only, with ±40–50% bands and explicit volatility.

3. **Apply a regional multiplier rather than rebuilding curves.** Calibrate the base curves to Java/Jakarta-metro (as above), then scale by province: ~1.0 for Jakarta/industrial Java, ~0.65–0.8 for low-UMP provinces (West/Central Java rural, NTT), ~0.9–1.1 for high-UMP resource provinces (Papua, Kalimantan mining belts).

4. **Fill the two remaining data gaps directly from BPS.** The age×occupation and education×occupation Sakernas tables (BPS table IDs MjIzMiMx and MjI1MCMx) were bot-blocked; download the XLS from the BPS portal to replace interpolated mid-career anchors for blue-collar and service roles with official figures. Re-pull each January when the new UMP and (if enacted) the proposed 16% ASN raise land.

5. **Benchmarks that should change the model:** if the proposed 16% ASN salary raise is enacted, shift every CIVILSERVANT base curve up ~16% (tukin unchanged); if the BPJS pension age steps to 60 (next due ~2028), extend private-sector accumulation by one year; if a province's UMP jumps >8% in a year, refresh all near-linear curves in that region.

## Caveats
- **Gross vs net mixing:** BPS anchors are net; salary-guide benchmarks are gross/advertised. Curves are expressed as gross monthly, but for low-paid roles (below the ~Rp4.5M PTKP threshold) gross≈net, while higher-paid curves may overstate net take-home by the PPh21 + employee BPJS share. Validate the gross/net flag per profession before tax modelling.
- **Informal sector unreliability:** 57.95% of workers are informal; for those professions there is no payroll record, incomes are seasonal/volatile, and figures rest on small surveys or platform self-reports. The farmer figure in particular spans Rp436k/month (BPS small-scale net, 2021) to Rp1.9M (large-scale) — a >4× range.
- **Allowances dominate civil-service pay:** gaji pokok alone understates PNS/police/military/judge take-home by 50–200%+ once tunjangan kinerja (up to Rp117.4M/month at the top) and position allowances are included. The curves above approximate total cash compensation for those roles, but tukin varies widely by institution and is not fully public.
- **Interpolation:** where only start and senior benchmarks existed, mid-career anchors were interpolated along the assigned archetype, not observed. Confidence flags signal where this applies.
- **Forward-looking items flagged:** the 16% ASN raise (2025–2026) and large judicial-allowance increases (PP 42/2025) are proposals/partial; UMP 2026 figures are confirmed and effective 1 Jan 2026. Two provinces (Aceh, Papua Pegunungan) had not finalised 2026 UMP as of late December 2025.
- **Currency/indexation:** all figures in nominal IDR at 2024–2026 reference years; the model should apply forward wage inflation (~6–7%/year nominal recent trend) and re-anchor annually.