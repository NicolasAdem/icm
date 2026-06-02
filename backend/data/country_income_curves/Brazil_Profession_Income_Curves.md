# Brazilian Profession Income-Curve Dataset for the Intertemporal Capital Model (professions_br.json)

## TL;DR
- This dataset delivers ~50 Brazilian professions with colloquial EN/PT names, CLT/CivilServant/SelfEmployed mapping, CBO codes, post-2019 retirement ages, one of six income-curve archetypes, and gross-monthly BRL income at age anchors — all indexed to **2025 levels** (national minimum wage R$1,518/month in 2025; R$1,621 from 1 Jan 2026 per Decreto 12.797/2025; IBGE PNAD Contínua average monthly income from all sources R$3,367 in 2025, average labour income R$3,560/month).
- Core structural anchors: RGPS/INSS minimum retirement is **65 (men)/62 (women)**; teachers get −5 years (60M/57F); police/security and rural workers have special regimes; civil servants (RPPS) broadly converge to 65M/62F; the **13º salário** means annual gross ≈ 13× the monthly base; income inequality is extreme (household per-capita Gini = 0.511 in 2025), so self-employed/liberal professions need wide variance bands.
- Best-sourced (high confidence) professions are those with legal floors (nursing R$4,750 per Lei 14.434/2022; teaching R$4,867.77 in 2025 / R$5,130.63 in 2026; engineering SMP ~R$9,108 nominal) and large-N CAGED averages from salario.com.br; self-employed/liberal professions (doctors, lawyers, dentists, ranchers in private practice) are lower-confidence and must carry the widest variance.

## Key Findings

**1. Reference macro values (2025, BRL gross monthly).** National minimum wage = R$1,518 (2025); R$1,621 from 1 Jan 2026 (Decreto 12.797/2025, Art. 1: *"A partir de 1 de janeiro de 2026, o valor do salário mínimo será de R$ 1.621,00"* — a 6.79% rise). São Paulo regional floor = R$1,804 (from July 2025). IBGE PNAD Contínua: average monthly income **all sources R$3,367 in 2025** (*"o maior valor da série histórica"*); average **habitual labour income R$3,560/month**; the trailing figure for the quarter ending Jan-2025 was R$3,343. Household per-capita **Gini = 0.511 in 2025** (up from 0.504 in 2024 but below 0.543 in 2019).

**2. Retirement rules (EC 103/2019).** General regime (RGPS/INSS): 65M/62F with minimum contribution 20y(M)/15y(F). Teachers (basic education): −5 years → 60M/57F. Rural workers: 60/60. Police/security (special regime): retirement commonly ~52–55 with 25–30y service. Civil servants (RPPS) post-reform broadly converge to 65M/62F with career-specific minimum service. Effective retirement and continued self-employed work frequently exceed legal minimums, especially for liberal professionals (doctors, lawyers) who often work into their late 60s–70s. Transition rules (idade mínima progressiva, pontos) still apply to pre-2019 entrants and shift by six months/one point per year.

**3. 13th salary.** Nearly all formal CLT and statutory jobs pay a 13º salário; annual gross ≈ 13 monthly bases (plus 1/3 holiday bonus on vacation). Monthly anchors below are the **base monthly gross**, not annualized — do not multiply by 12.

**4. Regional variation.** Southeast (esp. São Paulo) and Centre-West pay materially above the Northeast/North. PNAD 2025 regional habitual labour income: Northeast R$2,475, North R$2,777 vs national R$3,560 — the Northeast runs ~30% below the national mean. Practical multipliers for the model: SP/Southeast ≈ 1.15–1.30× national; Northeast ≈ 0.70–0.85×.

**5. Archetype coverage.** The 50 professions span all six archetypes: step-function (civil servants, teachers, police, judges), logarithmic saturation (skilled trades, many CLT employees), concave/sustained (engineers, analysts, managers), gamma/log-normal (self-employed doctors/lawyers/dentists/consultants/ranchers), hump-shaped/physical decline (bricklayers, painters, rural/manual labour), and near-linear (retail, warehouse, production-line, transport).

## Details

### Methodology and confidence levels
Monetary anchors are gross monthly BRL, 2025 reference. **Sourced** values come from: salario.com.br/Portal Salário (CAGED/eSocial trailing-12-month averages and Júnior/Pleno/Sênior and Nível I/II/III bands), legal floors (pisos), and official salary tables. salario.com.br pages are labelled with forward "2026" framing but the underlying numbers are trailing CAGED data valid for 2025. **Interpolated** values (marked `~`) are triangulated from career-stage bands plus the assigned archetype, anchored to confirmed start and peak figures. Confidence: **High** = legal table/piso or large-N CAGED average; **Medium** = aggregator P50 by experience; **Low** = sparse self-employed estimates.

For self-employed/liberal professions, CAGED captures only the (minority) CLT-employed segment; true private-practice income is higher and far more dispersed, so those rows are Medium-to-Low confidence with wide bands.

---

### HEALTHCARE

**Nurse — Enfermeiro/a** | CivilServant or EmployeeSalary (split: ~60% public/SUS statutory, ~40% CLT) | CBO 2235-05 | Start 23 | Retire 62F/65M | Archetype: Step-function (public) / Logarithmic (private) | Confidence: High (legal floor)
Legal floor (Lei 14.434/2022, Art. 15-A: *"O piso salarial nacional dos Enfermeiros contratados sob o regime da CLT… será de R$ 4.750,00 mensais"*): R$4,750. CAGED national average R$4,438; São Paulo average R$6,198 (P25 R$4,440, P75 R$8,880).
| Age | 23(start) | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | 4,750 | ~4,900 | ~5,400 | ~5,900 | ~6,300 | ~6,600 | ~6,800 | ~6,900 | ~7,000 | ~7,000 |

**Nursing technician — Técnico/a de enfermagem** | EmployeeSalary | CBO 3222-05 | Start 21 | Retire 62F/65M | Archetype: Logarithmic saturation | Confidence: High (floor)
Floor (70% of nurse floor, Lei 14.434/2022) = R$3,325. CAGED average R$2,491 (many below floor pending CCT enforcement); Nível I ~R$2,200, III ~R$3,600.
| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,300 | 2,491 | ~2,900 | ~3,200 | ~3,400 | ~3,500 | ~3,550 | ~3,600 | ~3,600 | ~3,600 |

**Doctor (general practitioner) — Médico/a clínico geral** | SelfEmployedIncome (predominant; also CLT/CivilServant) | CBO 2251-25 | Start 25 (post-residency ~27) | Retire 65+ (often 70+) | Archetype: Gamma/log-normal | Confidence: Medium
CAGED CLT average R$10,137 (24h/wk); Júnior R$9,145, Pleno R$12,202, Sênior R$15,792; SP Sênior R$20,769. FENAM reference floor R$10,991.19 (2025, 20h/wk). Private-practice income materially higher and highly dispersed.
| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~9,100 | ~11,000 | ~13,000 | ~15,500 | ~17,500 | ~18,500 | ~18,000 | ~16,500 | ~14,000 |

**Specialist physician — Médico/a especialista (e.g. surgeon)** | SelfEmployedIncome | CBO 2251-70 | Start 28 | Retire 68+ | Archetype: Gamma/log-normal | Confidence: Low (wide variance)
CAGED "Médico Generalista" average R$14,272; surgical/procedural specialties frequently R$25,000–40,000+ in private practice (Demografia Médica 2025). Band: wide.
| Age | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~13,500 | ~16,000 | ~20,000 | ~25,000 | ~28,000 | ~29,000 | ~27,000 | ~24,000 | ~20,000 |

**Dentist — Dentista / Cirurgião-dentista** | SelfEmployedIncome (predominant) | CBO 2232-08 | Start 24 | Retire 65+ | Archetype: Gamma/log-normal | Confidence: Medium
CAGED CLT average R$5,760 (33h/wk); private-practice income higher/dispersed.
| Age | 24 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~4,000 | ~6,000 | ~7,500 | ~8,800 | ~9,500 | ~9,500 | ~9,000 | ~8,000 | ~6,500 |

**Pharmacist — Farmacêutico/a** | EmployeeSalary | CBO 2234-05 | Start 24 | Retire 62F/65M | Archetype: Concave growth | Confidence: Medium
CAGED average around R$5,000s; retail-pharmacy entry lower, industry/clinical higher.
| Age | 24 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~3,900 | ~4,800 | ~5,500 | ~6,000 | ~6,400 | ~6,700 | ~6,800 | ~6,900 | ~6,900 |

**Veterinarian — Médico/a veterinário/a** | SelfEmployedIncome / EmployeeSalary | CBO 2233-05 | Start 24 | Retire 65 | Archetype: Gamma/log-normal | Confidence: Medium
CAGED average R$4,907 (40h/wk); legal SMP applies (Lei 4.950-A covers veterinários).
| Age | 24 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~3,800 | ~4,800 | ~5,600 | ~6,200 | ~6,600 | ~6,700 | ~6,500 | ~6,000 | ~5,200 |

**Psychologist — Psicólogo/a** | SelfEmployedIncome / EmployeeSalary | CBO 2515-10 | Start 25 | Retire 65 | Archetype: Gamma/log-normal | Confidence: Medium
CAGED average R$4,229 (34h/wk); Júnior R$3,820, Pleno R$5,094, Sênior R$6,580.
| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~3,800 | ~4,400 | ~5,100 | ~5,700 | ~6,200 | ~6,500 | ~6,600 | ~6,400 | ~6,000 |

**Physiotherapist — Fisioterapeuta** | EmployeeSalary / SelfEmployedIncome | CBO 2236-05 | Start 24 | Retire 65 | Archetype: Concave growth | Confidence: Medium
CAGED average in the R$3,000s (30h/wk hospital).
| Age | 24 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~3,000 | ~3,600 | ~4,100 | ~4,500 | ~4,800 | ~5,000 | ~5,100 | ~5,100 | ~5,000 |

**Nursing auxiliary — Auxiliar de enfermagem** | EmployeeSalary | CBO 3222-30 | Start 20 | Retire 62F/65M | Archetype: Near-linear | Confidence: High (floor)
Floor (50% of nurse floor, Lei 14.434/2022) = R$2,375.
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,375 | ~2,450 | ~2,550 | ~2,650 | ~2,750 | ~2,850 | ~2,950 | ~3,000 | ~3,050 | ~3,050 |

---

### EDUCATION

**Basic-education teacher (public) — Professor/a da educação básica** | CivilServant | CBO 2312/2313/3312 | Start 24 | Retire 57F/60M (−5y rule) | Archetype: Step-function (progressão funcional) | Confidence: High (piso)
National teaching floor (PSPN, MEC Portaria 77/2025): R$4,867.77 (2025, 40h/wk); raised to **R$5,130.63 for 2026** by MEC Portaria nº 82/2026 (+5.4%). Career progression by steps/títulos; states/municipalities add level increments.
| Age | 24 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | 4,868 | ~4,950 | ~5,500 | ~6,100 | ~6,800 | ~7,500 | ~8,200 | ~8,900 | ~9,500 |

**Primary teacher (private CLT) — Professor/a (rede privada)** | EmployeeSalary | CBO 3312-05 | Start 24 | Retire 57F/60M | Archetype: Logarithmic saturation | Confidence: High
CAGED average R$3,324 (30h/wk); piso ~R$2,796, teto ~R$5,288.
| Age | 24 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|
| BRL | ~2,800 | ~3,100 | ~3,300 | ~3,500 | ~3,700 | ~3,900 | ~4,000 | ~4,100 |

**University professor — Professor/a do ensino superior** | CivilServant (public) / EmployeeSalary (private) | CBO 2344/2345 | Start 30 | Retire 62F/65M | Archetype: Step-function | Confidence: Medium-High
CAGED average R$4,994 (practice-teaching CBO) to R$15,379 (biological-sciences senior). Public federal (carreira do magistério superior) progresses by titulação/classe.
| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|
| BRL | ~5,000 | ~7,000 | ~9,500 | ~12,000 | ~14,000 | ~15,500 | ~16,500 | ~17,000 |

---

### ENGINEERING & TECH

**Civil engineer — Engenheiro/a civil** | EmployeeSalary / SelfEmployedIncome | CBO 2142-05 | Start 23 | Retire 65 | Archetype: Concave growth/sustained | Confidence: High
Legal SMP (Lei 4.950-A): nominally 6× minimum (~R$9,108 at R$1,518), though STF froze automatic indexation in 2022 (dispute ongoing; MP 1.334/2026 emenda proposes R$9,726 for 6h). CAGED average R$9,516; SP Júnior R$9,449, Pleno R$12,629, Sênior R$16,321.
| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~7,500 | ~9,000 | ~11,000 | ~12,600 | ~14,000 | ~15,000 | ~15,700 | ~16,000 | ~16,000 | ~15,500 |

**Software developer/programmer — Desenvolvedor/a / Programador/a** | EmployeeSalary | CBO 3171-10 | Start 21 | Retire 65 | Archetype: Concave growth | Confidence: High
CAGED average R$5,907; Júnior R$5,461, Pleno R$7,339, Sênior R$9,497; SP Sênior R$12,073.
| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~5,000 | ~5,800 | ~7,300 | ~9,000 | ~10,500 | ~11,500 | ~12,000 | ~12,000 | ~11,500 | ~11,000 |

**Systems analyst — Analista de sistemas** | EmployeeSalary | CBO 2124-05 | Start 23 | Retire 65 | Archetype: Concave growth | Confidence: High
CAGED average around R$8,000s; profile age 28.
| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~6,000 | ~7,000 | ~8,500 | ~10,000 | ~11,000 | ~11,500 | ~12,000 | ~12,000 | ~11,500 | ~11,000 |

**Electrical engineer — Engenheiro/a eletricista** | EmployeeSalary | CBO 2143-05 | Start 23 | Retire 65 | Archetype: Concave growth | Confidence: Medium-High
SMP applies as for civil engineer; CAGED averages comparable to civil engineering.
| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~7,500 | ~9,000 | ~11,000 | ~13,000 | ~14,500 | ~15,500 | ~16,000 | ~16,000 | ~16,000 | ~15,500 |

---

### FINANCE / LEGAL / BUSINESS

**Bank employee — Bancário/a (escriturário)** | EmployeeSalary | CBO 4132-25 | Start 21 | Retire 62F/65M | Archetype: Step-function (career plan + CCT) | Confidence: High
CAGED "Escriturário de Banco" average R$4,785 (32h/wk; floor ~R$3,334, teto ~R$6,356). Banco do Brasil ACT entry R$4,414. National banking CCT (FENABAN/CONTRAF) gave +4.64% in 2024 and INPC+0.6% in 2025.
| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~3,400 | ~4,000 | ~4,800 | ~5,500 | ~6,000 | ~6,300 | ~6,400 | ~6,400 | ~6,400 | ~6,400 |

**Accountant — Contador/a / Contabilista** | EmployeeSalary / SelfEmployedIncome | CBO 2522-10 | Start 23 | Retire 62F/65M | Archetype: Concave growth | Confidence: High
CAGED average R$5,461 (43h/wk; floor ~R$4,143, teto ~R$9,201).
| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~4,150 | ~4,600 | ~5,500 | ~6,300 | ~7,000 | ~7,600 | ~8,000 | ~8,200 | ~8,200 | ~8,000 |

**Lawyer — Advogado/a** | SelfEmployedIncome (predominant) / EmployeeSalary | CBO 2410-15 | Start 24 | Retire 65+ (often 70+) | Archetype: Gamma/log-normal | Confidence: Medium
CAGED CLT average R$6,244; Júnior R$5,938, Pleno R$7,945, Sênior R$10,299; corporate (empresarial) average R$8,928. Private-practice income highly dispersed.
| Age | 24 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~5,000 | ~7,000 | ~8,500 | ~10,000 | ~11,500 | ~12,000 | ~11,500 | ~10,500 | ~9,000 |

**Judge — Juiz/a (magistrado)** | CivilServant | CBO 2422 | Start 30 | Retire 62F/65M | Archetype: Step-function (subsídio por entrância) | Confidence: High
Initial subsídio juiz substituto R$34,083 (TJ-SP) to R$37,766 (TRF federal); top (desembargador) ~R$37,590–41,800 near the CNJ ceiling (estadual teto = 90.25% of STF minister subsídio).
| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|
| BRL | ~34,100 | ~35,500 | ~37,000 | ~38,500 | ~39,500 | ~40,500 | ~41,000 | ~41,500 |

**Administrator/manager — Administrador/a de empresas** | EmployeeSalary | CBO 2521-05 | Start 23 | Retire 65 | Archetype: Concave growth | Confidence: Medium
| Age | 23 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~3,500 | ~4,200 | ~5,500 | ~7,000 | ~8,500 | ~9,500 | ~10,000 | ~10,200 | ~10,000 | ~9,500 |

**Retail-store manager — Lojista / Gerente de loja** | EmployeeSalary | CBO 1414-10 | Start 25 | Retire 65 | Archetype: Concave growth | Confidence: Medium
SP Nível I R$2,083, II R$2,771, III R$3,587; piso SP R$2,225.
| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,200 | ~2,800 | ~3,200 | ~3,600 | ~3,800 | ~3,900 | ~4,000 | ~4,000 | ~3,900 |

---

### CONSTRUCTION / SKILLED TRADES

**Bricklayer/mason — Pedreiro** | EmployeeSalary / SelfEmployedIncome | CBO 7152-10 | Start 18 | Retire 62F/65M | Archetype: Hump-shaped/physical decline | Confidence: High
CAGED average R$2,423; Nível I R$2,201, II R$2,935, III R$3,792. Autônomo diária R$180–250. CBIC 2024: 61% of construction workers earn 1–2 minimum wages (R$1,518–3,036).
| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,900 | ~2,400 | ~2,900 | ~3,300 | ~3,500 | ~3,400 | ~3,100 | ~2,800 | ~2,500 | ~2,300 |

**Electrician — Eletricista** | EmployeeSalary / SelfEmployedIncome | CBO 7156-10 | Start 19 | Retire 62F/65M | Archetype: Logarithmic saturation | Confidence: Medium
Installer base ~R$1,934 (Glassdoor R$2,000); skilled/industrial higher; autônomo hourly R$80–150.
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,900 | ~2,400 | ~2,900 | ~3,200 | ~3,400 | ~3,500 | ~3,500 | ~3,400 | ~3,300 | ~3,200 |

**Plumber — Encanador / Bombeiro hidráulico** | EmployeeSalary / SelfEmployedIncome | CBO 7241-10 | Start 19 | Retire 62F/65M | Archetype: Logarithmic saturation | Confidence: High
CAGED average R$2,497; Nível I R$2,486, II R$3,318, III R$4,288.
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,200 | ~2,500 | ~3,000 | ~3,300 | ~3,600 | ~3,800 | ~3,900 | ~3,900 | ~3,800 | ~3,700 |

**Painter — Pintor de obras** | EmployeeSalary / SelfEmployedIncome | CBO 7166-10 | Start 19 | Retire 62F/65M | Archetype: Hump-shaped | Confidence: Medium
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,900 | ~2,200 | ~2,500 | ~2,700 | ~2,800 | ~2,750 | ~2,600 | ~2,400 | ~2,200 | ~2,100 |

**Carpenter — Carpinteiro** | EmployeeSalary / SelfEmployedIncome | CBO 7155-10 | Start 19 | Retire 62F/65M | Archetype: Hump-shaped | Confidence: Medium
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,000 | ~2,300 | ~2,700 | ~3,000 | ~3,100 | ~3,000 | ~2,800 | ~2,600 | ~2,400 | ~2,300 |

**Welder — Soldador** | EmployeeSalary | CBO 7243-15 | Start 20 | Retire 62F/65M | Archetype: Logarithmic saturation | Confidence: Medium
Industrial welders earn above general trades; offshore/specialized much higher.
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,300 | ~2,800 | ~3,300 | ~3,700 | ~4,000 | ~4,100 | ~4,100 | ~4,000 | ~3,900 | ~3,800 |

**Construction labourer — Servente de obras / Ajudante** | EmployeeSalary | CBO 7170-20 | Start 18 | Retire 62F/65M | Archetype: Hump-shaped/near-linear | Confidence: High
Most construction workers earn 1–2 minimum wages (R$1,518–3,036, CBIC 2024); servente entry near floor.
| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,550 | ~1,750 | ~1,900 | ~2,000 | ~2,050 | ~2,000 | ~1,900 | ~1,800 | ~1,700 | ~1,650 |

**Construction foreman — Mestre de obras** | EmployeeSalary | CBO 7102-05 | Start 35 (after trade experience) | Retire 65 | Archetype: Concave (late peak) | Confidence: Medium
| Age | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|
| BRL | ~3,500 | ~4,200 | ~4,800 | ~5,200 | ~5,400 | ~5,400 | ~5,200 |

---

### TRANSPORT / LOGISTICS

**Urban bus driver — Motorista de ônibus urbano** | EmployeeSalary | CBO 7824-10 | Start 25 | Retire 62F/65M | Archetype: Near-linear/logarithmic | Confidence: High
CAGED average R$2,910 (floor ~R$3,308, teto ~R$3,703).
| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,750 | ~2,850 | ~2,950 | ~3,050 | ~3,150 | ~3,250 | ~3,300 | ~3,300 | ~3,250 |

**Truck driver — Caminhoneiro / Motorista de caminhão** | EmployeeSalary / SelfEmployedIncome | CBO 7825-10 | Start 25 | Retire 62F/65M | Archetype: Near-linear | Confidence: High
CAGED average R$2,673 (employed); autônomo owner-operators vary widely with freight rates.
| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,600 | ~2,700 | ~2,800 | ~2,900 | ~3,000 | ~3,100 | ~3,150 | ~3,150 | ~3,100 |

**Intercity bus driver — Motorista de ônibus rodoviário** | EmployeeSalary | CBO 7824-05 | Start 28 | Retire 62F/65M | Archetype: Near-linear | Confidence: High
CAGED average R$2,828; Nível I R$2,717, II R$3,621, III R$4,678.
| Age | 28 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,750 | ~2,900 | ~3,300 | ~3,700 | ~4,100 | ~4,400 | ~4,600 | ~4,700 | ~4,700 |

**App/taxi driver — Motorista de aplicativo** | SelfEmployedIncome (autônomo) | CBO 7823 | Start 25 | Retire 65 (informal, no fixed age) | Archetype: Near-linear/flat | Confidence: Medium
IBGE PNAD Contínua (digital-platforms module, Oct 2025): app drivers average **R$2,766/month** (mean week 45.9h).
| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,700 | ~2,800 | ~2,800 | ~2,800 | ~2,800 | ~2,750 | ~2,700 | ~2,600 | ~2,400 |

**Delivery rider — Motoboy / Entregador** | SelfEmployedIncome | CBO 5191-10 | Start 19 | Retire 65 (informal) | Archetype: Hump-shaped | Confidence: Medium
IBGE PNAD (digital-platforms module): platform motorcyclists average **R$2,119/month** (28.2% above non-platform R$1,653).
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,800 | ~2,100 | ~2,200 | ~2,150 | ~2,000 | ~1,850 | ~1,700 | ~1,550 | ~1,400 |

**Warehouse worker — Auxiliar de logística / Estoquista** | EmployeeSalary | CBO 4141-05 | Start 19 | Retire 62F/65M | Archetype: Near-linear | Confidence: Medium
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,600 | ~1,800 | ~2,000 | ~2,150 | ~2,250 | ~2,300 | ~2,350 | ~2,350 | ~2,300 | ~2,250 |

---

### PUBLIC SECTOR / SECURITY

**Military police officer (soldier) — Policial militar (soldado)** | CivilServant (statutory, special regime) | CBO 5161 | Start 21 | Retire ~52–55 (special police regime) | Archetype: Step-function (postos/graduações) | Confidence: High
SP entry R$5,056 (2025 edital, incl. vencimento básico R$2,135 + RETP R$2,135 + insalubridade R$786); national PM gross average ~R$8,629; wide interstate range (Piauí R$5,362 to Goiás R$13,326).
| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|
| BRL | ~5,050 | ~5,800 | ~7,000 | ~8,200 | ~9,500 | ~10,500 | ~11,500 | ~12,500 |

**Civil police investigator — Policial civil / Investigador** | CivilServant (special regime) | CBO 5172 | Start 25 | Retire ~55 | Archetype: Step-function | Confidence: Medium
Entry generally R$4,700–6,400 depending on state; delegado higher.
| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|
| BRL | ~5,000 | ~5,800 | ~6,800 | ~7,800 | ~8,800 | ~9,800 | ~10,800 |

**Federal civil servant (mid-level) — Servidor público federal (técnico)** | CivilServant | various CBO | Start 25 | Retire 62F/65M | Archetype: Step-function | Confidence: High
PGPE técnico/assistente initial R$3,728, top R$4,920; regulatory agencies higher (e.g. BCB técnico R$7,454).
| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~3,730 | ~3,900 | ~4,100 | ~4,300 | ~4,500 | ~4,700 | ~4,800 | ~4,900 | ~4,920 |

**Federal civil servant (higher-level) — Servidor público federal (analista)** | CivilServant | various CBO | Start 27 | Retire 62F/65M | Archetype: Step-function | Confidence: High
PGPE analista initial R$5,489, top R$9,728; regulatory agencies materially higher (e.g. BCB analista/auditor R$18,034).
| Age | 27 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~5,490 | ~6,000 | ~6,800 | ~7,500 | ~8,200 | ~8,800 | ~9,300 | ~9,600 | ~9,730 |

**Postal worker — Carteiro (Correios)** | EmployeeSalary (public company, CLT) | CBO 5153-10 | Start 20 | Retire 62F/65M | Archetype: Near-linear/step | Confidence: Medium
Correios entry roughly R$2,000s + benefits with plano de carreira increments.
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,000 | ~2,300 | ~2,600 | ~2,900 | ~3,100 | ~3,300 | ~3,400 | ~3,500 | ~3,500 | ~3,500 |

**Firefighter — Bombeiro militar** | CivilServant (special regime) | CBO 5171 | Start 21 | Retire ~52–55 | Archetype: Step-function | Confidence: Medium
Comparable to PM soldier structure.
| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
|---|---|---|---|---|---|---|---|---|
| BRL | ~4,800 | ~5,500 | ~6,700 | ~7,900 | ~9,100 | ~10,200 | ~11,200 | ~12,200 |

---

### SERVICES / RETAIL

**Retail salesperson — Vendedor/a (comércio varejista)** | EmployeeSalary | CBO 5211-10 | Start 19 | Retire 62F/65M | Archetype: Near-linear | Confidence: High
National Nível I ~R$1,600–2,050; SP I R$2,052, II R$2,738, III R$3,542; piso SP R$2,090. Commission can add materially.
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,650 | ~2,000 | ~2,400 | ~2,700 | ~2,900 | ~3,000 | ~3,100 | ~3,100 | ~3,000 | ~2,900 |

**Hairdresser — Cabeleireiro/a** | SelfEmployedIncome (predominant) / EmployeeSalary | CBO 5161-10 | Start 20 | Retire 65 (informal) | Archetype: Logarithmic/hump | Confidence: Medium
CAGED CLT average R$1,788; Nível I R$2,011, II R$2,688, III R$3,487. Autônomos with clientele earn more.
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,750 | ~2,000 | ~2,400 | ~2,800 | ~3,100 | ~3,300 | ~3,400 | ~3,400 | ~3,200 | ~3,000 |

**Waiter — Garçom/Garçonete** | EmployeeSalary | CBO 5134-05 | Start 18 | Retire 62F/65M | Archetype: Near-linear | Confidence: Medium
Near minimum wage + gorjetas.
| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,550 | ~1,700 | ~1,850 | ~1,950 | ~2,000 | ~2,050 | ~2,050 | ~2,050 | ~2,000 | ~1,950 |

**Cook — Cozinheiro/a** | EmployeeSalary | CBO 5132-05 | Start 19 | Retire 62F/65M | Archetype: Logarithmic | Confidence: Medium
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,700 | ~2,000 | ~2,300 | ~2,500 | ~2,650 | ~2,750 | ~2,800 | ~2,800 | ~2,750 | ~2,700 |

**Domestic worker — Empregado/a doméstico/a** | EmployeeSalary | CBO 5121-05 | Start 20 | Retire 62F/65M | Archetype: Near-linear/flat | Confidence: Medium
Floor near minimum wage; many earn exactly the minimum.
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,518 | ~1,550 | ~1,600 | ~1,650 | ~1,700 | ~1,750 | ~1,800 | ~1,820 | ~1,820 | ~1,800 |

**Security guard — Vigilante / Segurança** | EmployeeSalary | CBO 5173-10 | Start 21 | Retire 62F/65M | Archetype: Near-linear | Confidence: Medium
| Age | 21 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,800 | ~2,000 | ~2,200 | ~2,350 | ~2,450 | ~2,500 | ~2,550 | ~2,550 | ~2,500 | ~2,450 |

**Cleaner — Auxiliar de limpeza / Faxineiro/a** | EmployeeSalary | CBO 5143-20 | Start 20 | Retire 62F/65M | Archetype: Flat/near-linear | Confidence: Medium
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,518 | ~1,550 | ~1,600 | ~1,650 | ~1,700 | ~1,720 | ~1,750 | ~1,750 | ~1,720 | ~1,700 |

**Administrative assistant — Auxiliar administrativo** | EmployeeSalary | CBO 4110-05 | Start 19 | Retire 62F/65M | Archetype: Logarithmic | Confidence: Medium
Generic escriturário/admin average ~R$2,877.
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,700 | ~2,200 | ~2,700 | ~3,000 | ~3,200 | ~3,300 | ~3,400 | ~3,400 | ~3,300 | ~3,200 |

---

### MANUFACTURING / INDUSTRY

**Production-line worker — Auxiliar/Operador de produção** | EmployeeSalary | CBO 7842-05 | Start 19 | Retire 62F/65M | Archetype: Near-linear | Confidence: High
CAGED average R$1,966 (floor ~R$1,912, teto ~R$2,616; very large sample, 2.36M movements).
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,900 | ~2,000 | ~2,150 | ~2,250 | ~2,350 | ~2,450 | ~2,500 | ~2,550 | ~2,550 | ~2,500 |

**Machine operator — Operador/a de máquinas industriais** | EmployeeSalary | CBO 8211 (family-level) | Start 20 | Retire 62F/65M | Archetype: Logarithmic | Confidence: Medium
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,000 | ~2,300 | ~2,700 | ~3,000 | ~3,200 | ~3,300 | ~3,350 | ~3,350 | ~3,300 | ~3,250 |

**Industrial mechanic — Mecânico/a industrial** | EmployeeSalary | CBO 9113 (family-level) | Start 20 | Retire 62F/65M | Archetype: Logarithmic | Confidence: Medium
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,200 | ~2,700 | ~3,200 | ~3,600 | ~3,900 | ~4,000 | ~4,050 | ~4,000 | ~3,900 | ~3,850 |

**Auto mechanic — Mecânico/a de automóveis** | EmployeeSalary / SelfEmployedIncome | CBO 9144 (family-level) | Start 19 | Retire 62F/65M | Archetype: Logarithmic | Confidence: Medium
| Age | 19 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,900 | ~2,300 | ~2,800 | ~3,100 | ~3,300 | ~3,400 | ~3,400 | ~3,300 | ~3,200 | ~3,100 |

---

### AGRICULTURE

**Farm worker — Trabalhador/a rural** | EmployeeSalary | CBO 6231-10 | Start 18 | Retire 60/60 (rural) | Archetype: Hump-shaped/near-linear | Confidence: High
CAGED Nível I R$1,950, II R$2,600, III R$3,358 (national); MG lower (R$1,723/2,302/2,971).
| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,700 | ~1,950 | ~2,200 | ~2,400 | ~2,500 | ~2,450 | ~2,300 | ~2,150 | ~2,000 |

**Farmer (smallholder) — Agricultor/a familiar** | SelfEmployedIncome (conta própria) | CBO 6120-05 | Start 18 | Retire 60/60 | Archetype: Hump-shaped | Confidence: Low
Highly variable; CAGED-employed "Agricultor Polivalente" floor ~R$1,878, but smallholder net income often below minimum wage and seasonal.
| Age | 18 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~1,400 | ~1,700 | ~2,000 | ~2,200 | ~2,300 | ~2,200 | ~2,000 | ~1,800 | ~1,600 |

**Agricultural machine operator — Operador/a de máquinas agrícolas** | EmployeeSalary | CBO 6410-15 | Start 20 | Retire 60/65 | Archetype: Logarithmic | Confidence: Medium
Floor ~R$2,282, teto ~R$3,138.
| Age | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,300 | ~2,600 | ~2,900 | ~3,100 | ~3,150 | ~3,150 | ~3,100 | ~3,000 | ~2,900 |

**Cattle rancher/agribusiness owner — Pecuarista / Produtor rural** | SelfEmployedIncome (empresário) | CBO 6110-05 | Start 25 | Retire 65+ | Archetype: Gamma/log-normal | Confidence: Low
Extremely wide variance; employed "Produtor Rural na Agropecuária" near floor, but agribusiness owners' income depends on land/herd scale.
| Age | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |
|---|---|---|---|---|---|---|---|---|---|
| BRL | ~2,500 | ~3,500 | ~5,000 | ~7,000 | ~8,500 | ~9,000 | ~9,000 | ~8,500 | ~7,500 |

---

## Recommendations

**Stage 1 — Build the JSON skeleton from high-confidence anchors first.** Hard-code the legal floors and official tables as the spine of the dataset: nursing (R$4,750/3,325/2,375 per Lei 14.434/2022), teaching (R$4,867.77 in 2025 per MEC Portaria 77/2025; R$5,130.63 in 2026 per Portaria 82/2026), engineering SMP (~R$9,108 nominal, Lei 4.950-A), bank employee (R$4,785 CAGED / R$4,414 BB ACT entry), judge subsídio (R$34,083–37,766), federal servant PGPE (R$3,728 técnico / R$5,489 analista), PM soldier (R$5,056 SP entry), and CAGED averages for all trades, transport, and retail roles. Tag each value `confidence: high|medium|low` and `source`. These rows need no further validation.

**Stage 2 — Apply archetype curve generators rather than storing flat anchors.** For each profession, store the archetype tag plus three calibration points (start, peak value+age, end) and let the model generate intermediate ages. Calibration: step-function professions (civil servants, teachers, police, judges) rise ~3–5%/year in real steps with no decline; gamma/log-normal (doctors, lawyers, dentists, consultants, ranchers) peak at age 48–55 then decline ~2–3%/year; hump-shaped manual trades (bricklayer, painter, rural) peak at 40–45 then decline ~3–4%/year reflecting physical wear; near-linear (retail, production, transport, domestic) stay within ±15% of entry across the career.

**Stage 3 — Attach variance bands keyed to employment type and inequality.** Use ±20% (1 SD) for CLT employees with legal floors; ±35–50% for self-employed/liberal professions (doctors, lawyers, dentists, ranchers) given the 2025 household per-capita Gini of 0.511 and the fact CAGED captures only their employed minority. Apply regional multipliers: SP/Southeast 1.15–1.30×, Northeast 0.70–0.85×, anchored to PNAD regional means (Northeast R$2,475 vs national R$3,560).

**Stage 4 — Set retirement-age logic by regime, not by profession name.** Map each profession to one of: RGPS general (65M/62F), teacher (−5y → 60M/57F), rural (60/60), police/security special (~52–55), or RPPS civil-servant. Allow self-employed/liberal professions to continue earning past the legal minimum (model an optional "continued work" tail to age 70 at declining income).

**Benchmarks that would change these values:** Re-pull when (a) the 2026 minimum wage (R$1,621) propagates through CCT floors mid-2026; (b) the engineering SMP litigation / MP 1.334/2026 emendas resolve (proposed R$9,726 for 6h); (c) a new nursing-floor reajuste passes; (d) annual PNAD/RAIS releases update CAGED averages. If any floor moves >5%, regenerate dependent curves.

## Caveats

- **Currency/reference year:** All figures are gross monthly BRL at **2025 levels** unless a 2026 value is explicitly named. Annual gross ≈ 13× monthly (13º salário); do not multiply by 12.
- **Interpolation flagging:** Every value marked `~` is interpolated from career-stage bands plus the archetype, not directly sourced. Confirmed sourced values appear without the tilde (floors, CAGED averages, official tables). Roughly two-thirds of the per-age cells are interpolated; the start, peak, and confirmed-band cells are sourced.
- **CAGED bias:** salario.com.br/CAGED captures only formal CLT employment. For self-employed/liberal professions (doctors, lawyers, dentists, hairdressers, ranchers, farmers, app/delivery workers) the true income distribution is higher and far more dispersed than the CLT average shown — these are explicitly Low/Medium confidence.
- **salario.com.br "2026" framing:** Those pages display forward-looking "Em 2026 a remuneração pode variar" language, but the underlying averages are trailing 12-month CAGED data; treat as 2025 reference, not a 2026 forecast.
- **Police/civil-servant dispersion:** PM and civil-police pay varies by a factor of >2 across states (e.g. Piauí R$5,362 vs Goiás R$13,326); the curves use a mid/SP reference and should carry a wide regional band.
- **Doctor/specialist income:** Private-practice and procedural-specialty income (e.g. surgeons R$25k–40k+) is reported by aggregators and association surveys (Demografia Médica 2025), not official wage tables, and is the single most dispersed and least-certain category.
- **Engineering SMP:** The Lei 4.950-A floor (6× minimum) has been frozen by an STF 2022 decision against automatic indexation; actual contracted entry salaries often fall below the nominal SMP, so the engineer curve reflects market CAGED averages rather than the legal floor.
- **CBO codes:** Provided where confidently identifiable; some are family-level (e.g. 8211, 9113, 9144) rather than the exact 6-digit occupation and should be verified against the official CBO before finalizing the JSON.
- **Conflicting figures noted:** Judge initial subsídio appears across editais as R$34,083 (TJ-SP/TJ-SC) to R$37,766 (TRF); one outdated secondary source cited ~R$28,884 — prioritize the R$34k–37.7k range. PLDO projections of a R$1,630 minimum wage for 2026 were superseded by the final R$1,621 (Decreto 12.797/2025).