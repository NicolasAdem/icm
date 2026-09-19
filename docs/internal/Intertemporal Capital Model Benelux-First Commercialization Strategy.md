# The Intertemporal Capital Model — Commercialization Strategy
## Strategic Document for Benelux-First Launch, European Expansion, and Maximum Profitability

**Prepared:** May 2026 | **Last updated:** 5 May 2026 | **Audience:** Founder | **Tone:** Candid, decision-oriented

> **STATUS NOTE — 2026-09-18. Two load-bearing premises of this document are now falsified; the rest still stands.**
>
> 1. **"Hypotheekwinkel as tier-zero paid pilot / back-test partner" (TL;DR §2, §4 tier-zero, §10 Week 1) is dead.** The broker's own export contains no realised revenue, no date of birth and no income (`docs/sessions/ICM_EpsilonZero_Findings_2026-07-11.md`, finding 2), so it cannot produce the back-test's dependent variable. The relationship was repositioned to panel-intro ally on 2026-07-20 and has since produced one warm referral (Koen Van Vynckt, vdk bank, 2026-08-11 — still unsent).
> 2. **The NBB data routes are closed.** MiRDH/ICR returned no data; NBB Research (De Jonghe) answered negative on 2026-07-27. The academic co-sign route via KU Leuven (Degryse) routed to NBB and ended there.
>
> **What is live instead:** the KBC thread (Barak Chizi, Chief Data & Analytics Officer) replied positively to a LinkedIn DM on 2026-07-20 and received materials the same day — a Tier-1 first contact, which this document's sequencing explicitly did not plan for. Everything downstream of "back-tested r > 0.5" in this document (deal bands, exit bands, OEM track) remains **unearned** — no partner data has been received and no Pearson r exists. Also note §3/§9's "17-year-old solo founder" framing: the founder turned 18 and matriculated at Columbia College on 8 September 2026.

---

## TL;DR (read this if nothing else)

1. **You have a real product but a thin moat.** ICM's lifecycle NPV + bisection-based ROE-target pricing is genuinely differentiated against Earnix Lending Plus, FICO Decision Optimizer, Provenir, Zest AI, and the Cowan/Mercuri/Khraishi 2023 NatWest CLV framework (arXiv 2304.03038, claiming "an estimated 43% improvement in out-of-time CLV prediction error" — but no closed-form pricing solver). Your moat is implementation depth, not patent-grade IP. The cost-of-life sigmoid (±15–20% uncertainty) and ScoreRescaleDivisor placeholder would be flagged in any serious model-risk-management review under the **ECB Guide to Internal Models (revised July 2025)** and **EBA Guidelines on Loan Origination and Monitoring (EBA/GL/2020/06, full force since 30 June 2024)**.

2. **The right first sale is not a Tier-1.** It is (a) Hypotheekwinkel as a paid pilot/back-test partner, then (b) a Dutch monoline mortgage originator (DMFCO/MUNT Hypotheken — managing €35B with €300–500M monthly origination across 47 institutional investors per dmfco.nl; Tulp Hypotheken, Robuust, NIBC, Lloyds Bank Wholesale NL) or a Belgian Tier-2/3 (Argenta €60B assets, Crelan €54B, Triodos, vdk bank, Beobank, Nagelmackers, Keytrade). Tier-1s (KBC €232B, BNP Paribas Fortis €374B, Belfius €187B, ING Belgium €128B, Rabobank, ABN AMRO) come in year 2–3, after a back-tested Pearson r > 0.5 reference exists. Honest deal-size: €40–120k year-1 at a specialist; €100–300k at a Tier-2; €200–600k at a Tier-1. Time-to-revenue: 6–9 months specialist; 12–24 months Tier-1.

3. **Your most profitable path is the OEM/strategic-acquirer track, not VC.** A 17-year-old solo founder will struggle to clear pattern-match filters at Speedinvest, Northzone, Index, Anthemis, or Volta, and a venture round on a deeptech B2B fintech with no recurring revenue would be small (€300–800k pre-seed) and dilutive. Bootstrap to two paying logos and a back-tested r > 0.5 result, then engineer a strategic acquisition or OEM deal with **Earnix** (JVP/TPG-controlled, $290M continuation Aug 2025; ~400 employees; customers in 35+ countries; acquired Zelros April 2025), **Sapiens** (Earnix Price-It Connector partner since Aug 2025), **Moody's Analytics, S&P Global, FICO, Crisil**, or core-banking platforms (Temenos Exchange, Mambu, nCino Integration Gateway, Finastra). Realistic exit band: **€2–6M** at two-logo + back-test stage; **€6–15M** with OEM royalty wired up.

4. **You are not selling a CLV model. You are selling a regulatory-compliance asset that happens to compute CLV.** This is the central reframe of the entire strategy. Banks do not pay €40–600k/year for clever math — their own quants could write a CLV simulator. They pay to displace internal compliance headcount: model validators, MRM analysts, technical-documentation writers, audit-response coordinators. A typical Tier-2 European bank carries 5–15 such people at €80–150k loaded each. ICM's job is to show up pre-packaged with the AI Act Annex III §5(b) conformity dossier, EBA-LOM Section 6 governance documentation, GDPR Article 22 / SCHUFA-compliant explainability layer, audit trail satisfying AI Act Article 12, fairness assessment, and validation paper — so that the bank does *not* have to produce these in-house. The math is the substrate. The compliance scaffolding is the product. **Build for that.** This is also what justifies the €4–10M acquisition floor: an acquirer (Earnix, Sapiens, Moody's) buys the regulatory packaging and reuses it across their existing customer base; the math itself they could rebuild in six months.

5. **The IP situation must be resolved before incorporation, not after.** The original Java implementation was built by the founder's father during 20 years of employment at ING Belgium and was never adopted by the bank's mortgage team. Under Belgian labour law, work product created by an employee in the course of their duties belongs to the employer; ING's lack of internal interest does not transfer ownership. The father has refused commercialisation, refused to write a clarifying letter to ING, and is unlikely to sign an IP assignment. This means the strategy doc's standard "founding architect, IP transferred" narrative is **not available**, and any acquirer's technical due diligence will surface this. **The mandatory remediation is a strangler-fig rebuild of the contaminated CLV scoring core** (~5–10% of LOC) using public academic literature (Fader & Hardie BG/NBD, Pareto/NBD, Gupta CLV frameworks, mortgage-lifetime profitability literature in *Journal of Banking & Finance*), with clean git history and full citations, executed before any commercial step. See §4.2 and new §11.

---

## 1. Market Landscape & Competitive Analysis

### 1.1 What ICM actually competes against

Three overlapping categories:

| Layer | Incumbents | What they do | ICM differentiation |
|---|---|---|---|
| **Pricing optimization engines** | Earnix Price-It / Lending Plus, FICO Decision Optimizer, Provenir, Akur8 | GLM/ML-based price-elasticity, scenario simulation, automated credit-risk decisioning | ICM differentiates by *lifecycle NPV*, not single-product elasticity |
| **CLV / customer analytics** | SAS Customer Intelligence, Salesforce FSC, Pega, Adobe RT-CDP, in-house NatWest-style models | Heuristic 5-year horizons, marketing-led | Month-by-month lifecycle; tax-engine fidelity |
| **Credit / risk decisioning** | FICO Score, Experian PowerCurve, Crisil/CRIF, Moody's RiskCalc, Schufa-equivalents, Zest AI | PD/LGD/EAD scoring, IRB models | ICM is *complementary* (consumes their PDs) |

The closest direct competitor is **Earnix Lending Plus** (BusinessWire 1 October 2024), which "combines advanced pricing analytics, price optimization, and simulation capabilities with automated credit risk decisioning in a single solution." Earnix has Sapiens IDITSuite and Guidewire PolicyCenter v10 connectors. **However, Earnix Price-It is insurance-first; its banking module is a single-product pricing optimizer, not a lifecycle NPV simulator.** That is the one defensible niche ICM owns.

### 1.2 Pricing benchmarks

- **Earnix:** Custom enterprise SaaS (no public list price); typically six- to seven-figure annual contracts plus implementation services. Customers include AXA, Banco Santander, Lloyds Banking Group.
- **FICO Decision Optimizer:** Six-figure annual license; FICO Score itself shifted on 1 October 2025 to a "$4.95 per score" royalty + "$33 per borrower per score… when a FICO-scored loan is closed" performance pricing model in US mortgage (FICO press release; Will Lansing CEO).
- **Provenir:** Custom enterprise; deals with BBVA, SoFi, tbi bank, Bigbank.
- **Zest AI:** US credit-union focused; per-model pricing typically $50–250k/year.
- **SAS Customer Intelligence 360:** €100k+ annual.

Implication: **ICM's natural license band is €40k–€600k/year**.

### 1.3 Benelux mortgage market sizing (TAM)

- **Belgium 2024:** ~186,000 new mortgage originations (European Mortgage Federation Hypostat 2025); Average LTV 71%; 6 dominant lenders (BNP Paribas Fortis, KBC, Belfius, ING, Argenta, Crelan) hold ~95% market share. NBB-set 90% LTV soft cap on owner-occupied, 80% on buy-to-let (Circular NBB_2019_27); mortgage-stock NPL ratio "remained close to 1%" per NBB Financial Stability Report 2025; NBB countercyclical buffer raised from 1% to 1.25% effective 1 July 2026, integrating prior sectoral mortgage buffer.
- **Netherlands:** Top 5 (Rabobank Group including Obvion and Vista, ABN AMRO, ING, NN Group, Aegon/a.s.r.) ~70% share; growing monoline segment (DMFCO/MUNT €35B AUM, NIBC, Tulp, Lloyds NL, Robuust, Achmea).
- **Luxembourg:** ~€2–3B/year origination; CSSF supervision; Spuerkeess + BIL + BGL BNP Paribas + Raiffeisen + ING Lux dominant.
- **Realistic SAM (specialist mortgage lenders + Tier-2/3 Benelux retail banks):** ~25–35 institutions sellable at €40–300k.
- **Realistic Benelux ARR if fully penetrated:** €5–12M. Add Germany/France/Nordics/UK Tier-2: €30–80M ARR over 5–8 years.

This is not a billion-dollar market. It is a **€30–80M ARR niche** that supports 1–2 winners and several second-tier players. Strategic-acquirer logic dominates VC-scale logic.

### 1.4 The UK CLV / personalised-pricing critique you must address

The piece you almost certainly half-remembered is the **Bank of England *Bank Insights* article of 7 April 2026, "This time it's personal: the rise of dynamic, personalised pricing and what it means for inflation"** by **Deputy Governor Clare Lombardelli and Rupal Patel** (acknowledgments to Fabrizio Cadamagnani, Rupert de Vincent-Humphreys, Andrew Walters; reviewers Anthony Savagar, Misa Tanaka, Jagdish Tripathy).

**Its core arguments (verbatim where possible):**

1. Firms are moving toward *"'perfect price discrimination' — charging as close to the maximum price a consumer is willing to pay,"* explicitly framed as raising fairness concerns: "Both introduce opportunities for efficiency and concerns about fairness."
2. Adoption is accelerating — per BoE Decision Maker Panel (~1,600 firms, Nov 2025–Jan 2026): **21% currently use market-responsive (algorithmic) pricing, expected to rise to 31% within a year.**
3. **44% of households expect prices "they would personally pay" to be higher** (BoE/Ipsos Inflation Attitudes Survey, Feb 2026); only 8% expect lower; 29% expect about the same.
4. *"When prices differ for the same thing, inflation becomes even more personalised — and aggregate measures may no longer reflect households' experience."*
5. UK consumers are *"more likely than those in other countries to consider dynamic pricing 'unfair'"* — adoption may be limited "more by reputational considerations than by technology."
6. *"Dynamic and personalised pricing have not so far radically altered the overall inflation process. But they are changing it, and the direction of travel is clear."*
7. Prescribes **transparency and CMA-style guidance** as the safeguard, not prohibition.

**Critical caveat:** the article is **economy-wide, not banking-specific**, and contains zero references to mortgages, CLV, or risk-based lending. Its examples are airlines, supermarkets, hospitality, rail, the 2026 World Cup. Lombardelli & Patel's own Chart 4 acknowledges *"dynamic pricing is somewhat limited in sectors which sell items that have the most bearing on forming inflation expectations"* — mortgages are not in that salient basket.

**The supporting UK critique stack:**
- **Citizens Advice "loyalty penalty" framework** (2018 super-complaint; 2022 update *Overcharging consumers in a cost-of-living crisis: The loyalty penalty 4 years on*): identified ~£4B/year overcharging across mortgages, savings, telecoms; ~1.2M mortgage customers paying ~£439/year loyalty penalty; FCA estimate 0.8M paying nearly £1,000/year.
- **FCA GIPP final remedies (PS21/5)**: banned "price walking" / tenure-based price discrimination in home/motor insurance from 1 January 2022. **FCA Evaluation Paper EP25/2 (22 July 2025)** confirmed remedies broadly successful.
- **FCA Consumer Duty** (in force July 2023; price-and-value outcome): *"products and services provide fair value with a reasonable relationship between the price consumers pay and the benefit they receive"* (FG22/5). Retail-banking small-business current accounts flagged as 2025/26 priority.
- **CJEU SCHUFA (Case C-634/21, 7 December 2023)** — the operative test (Para 40): Article 22(1) GDPR engaged where automated probability score is one upon which a third party *"draws strongly… to establish, implement or terminate a contractual relationship."* Para 48: *"where a loan application is sent by a consumer to a bank, an insufficient probability value leads, in almost all cases, to the refusal of that bank to grant the loan."* Article 15(1)(h) explainability cannot be hidden behind trade-secret claims.
- **FCA FS24/1 (April 2024) on Big Tech / data asymmetry** explicitly flags *"risk-based pricing can be informed by consumer behaviour"* as a *legitimate* use case enabling "innovative risk and affordability models, improved efficiency, and the promotion of financial inclusion."

### 1.5 Counter-positioning talking points (use in every sales meeting and regulator engagement)

1. **"ICM is risk-priced, not tenure-priced — the opposite of what FCA banned in GIPP."** Price walking was prohibited; pricing to objective risk was explicitly preserved.
2. **"ICM aligns with FCA Consumer Duty fair-value 'value in the round' framework."** Personalised pricing reflecting genuine cost-to-serve **delivers** fair value when total benefits are proportionate to total costs.
3. **"ICM is GDPR Art 22-compliant by design when deployed correctly"**: it outputs a price band, not accept/reject; one of multiple weighted inputs alongside human underwriter sign-off; provides Art 15(1)(h) explainability via SHAP-style attribution. Per Bird & Bird's reading of SCHUFA: a score not *relied on heavily* by the end decision-maker falls outside Art 22(1).
4. **"ICM serves the FCA-recognised legitimate use case"** of risk-based pricing informed by consumer behaviour (FS24/1).
5. **"Mortgages are not in the salient inflation-expectation basket"** — BoE concern is about food/fuel.
6. **"Benelux is not the UK"** — Dutch/Belgian mortgage rate cards are publicly published with LTV-tiered pricing by ING, ABN AMRO, Rabobank, BNP Paribas Fortis, KBC, Belfius. Risk-banded pricing is the European norm.
7. **"ICM is built for EBA Loan Origination & Monitoring guidelines"** (EBA/GL/2020/06, full force 30 June 2024) which require lifecycle creditworthiness assessment, automated-model governance, and pricing methodology documentation (Sections 4–8).

---

## 2. Regulatory & Risk Landscape

### 2.1 EU AI Act — high-risk classification near-certain

Under **Annex III §5(b)** of Regulation (EU) 2024/1689, "AI systems intended to be used to evaluate the creditworthiness of natural persons or establish their credit score" are **high-risk** (only fraud-detection exception). Per the Commission's Feb 2025 Guidelines on Prohibited AI Practices, AI systems "assessing the probability of a natural person repaying a loan are considered 'profiling'" — pulling them inside Article 5(1)(c) social-scoring scrutiny too.

**High-risk obligations (Articles 8–17, applicable from 2 August 2026):**
- Risk management system (Art 9), data governance (Art 10), technical documentation (Art 11), record-keeping/logs (Art 12), transparency to deployers (Art 13), human oversight (Art 14), accuracy/robustness/cybersecurity (Art 15), quality management (Art 17), CE marking + EU database registration (Art 49), post-market monitoring (Art 72), conformity assessment.

**Penalties:** up to €35M / 7% worldwide turnover for prohibited; €15M / 3% for other infringements; €7.5M / 1% for misleading information.

**National market-surveillance for financial-sector AI** (Art 74(6)): existing prudential supervisor — NBB (BE), DNB (NL), CSSF (LU), BaFin (DE), ACPR/AMF (FR), FCA/PRA (UK).

**Action items:**
- Build an **AI Act conformity dossier** before any production deployment after 2 August 2026.
- Decide whether ICM positions as the *provider* (you) or has the deploying bank assume provider obligations under Art 25. Cleaner B2B position: be the provider; deliver CE-marked conformance dossier as part of license.

### 2.2 GDPR Article 22 — SCHUFA changes everything

CJEU **Case C-634/21, 7 December 2023** ruled an automated probability value that a third party "**draws strongly on**" to establish, implement, or terminate a contractual relationship is itself an "automated individual decision" within Art 22(1) — *prohibited* unless an Art 22(2) exception applies, with safeguards.

**Three architectural responses:**
1. **Output a price band, not a binary accept/reject** — already partially the case for ICM via the bisection-rate output.
2. **Weight ICM as one of several inputs** to the underwriter's decision; document this.
3. **Provide Art 15(1)(h) "meaningful information about the logic"** — why the SHAP-style explainability layer is non-negotiable.

### 2.3 ECB / EBA model-risk expectations

- **ECB Guide to Internal Models (revised July 2025)** introduces a new section on "machine-learning techniques" requiring "adequately explainable" models whose performance "justifies their complexity." Even though ICM is closer to econometric simulation, expect supervisors to read it as ML-adjacent.
- **EBA/GL/2020/06**, in full force since 30 June 2024: Section 6 governs *pricing*; institutions must have "appropriate governance arrangements for the design and use of [automated] models."
- **TRIM legacy:** ECB's Targeted Review of Internal Models (200 on-site investigations) supervisory follow-up methodology now applies to model changes/extensions.

**Documentation a bank will demand before deploying ICM in production:**
- Model design (your MODEL_THEORY.md)
- Calibration methodology paper
- Validation report with back-test (Pearson r > 0.5, Hypotheekwinkel)
- Independent third-party model-validation review (~€30–60k; commission once revenue allows; ADC Consulting, Avantage Reply, KPMG/PwC/Deloitte/EY)
- Sensitivity analysis (the ±15–20% cost-of-life uncertainty must be explicit)
- Audit trail / change-management policy
- Stress testing
- Pricing-model fairness assessment (EU Race Equality Directive 2000/43, Gender Goods & Services Directive 2004/113, Equal Treatment Framework Directive 2000/78)

### 2.4 National regulators — Benelux specifics

- **NBB (Belgium):** Circular NBB_2019_27 mortgage prudential expectations (90%/80% LTV with 35%/20% tolerance). Sectoral mortgage capital buffer integrating into countercyclical buffer 1 July 2026 (raising from ~€2.7B to €3.3B per November 2025 NBB press release). AI Act market-surveillance role from August 2026.
- **DNB (Netherlands):** stricter LTV regime (100% nominal cap with NHG); AFM consumer-conduct supervisor.
- **CSSF (Luxembourg):** smaller market; cross-border passport useful for Lux-domiciled fund structures.

### 2.5 EU Consumer Credit Directive II and Mortgage Credit Directive

MCD (2014/17/EU) creditworthiness obligations apply directly. **CCD2 (Directive (EU) 2023/2225, transposition by 20 November 2026)** tightens automated-decision disclosure obligations and pre-contract transparency.

### 2.6 UK FCA Consumer Duty

**Risk-based pricing is permitted; opaque tenure-based pricing is not.** Position ICM accordingly.

---

## 3. Selling Strategy & Go-To-Market

### 3.1 Channel decision matrix

| Channel | Time to first € | Realistic ARR per logo | Recommended priority |
|---|---|---|---|
| **Hypotheekwinkel paid pilot** | 1–3 months | €15–30k pilot fee | **#1 immediate** |
| **NL specialist mortgage lender** (DMFCO/MUNT, Tulp, Robuust, NIBC, Lloyds NL) | 6–9 months | €40–120k | **#2** |
| **Benelux Tier-2/3** (Argenta, Crelan, Triodos, vdk, Beobank, Nagelmackers, Keytrade, Spuerkeess) | 9–18 months | €100–300k | **#3** |
| **OEM into Temenos / Mambu / nCino / Finastra / Avaloq / Ohpen** | 12–24 months | €500k–€1.5M upfront + €20–80k per downstream bank | **#4 (parallel from M9)** |
| **Benelux Tier-1** (KBC, ING, BNP Paribas Fortis, Belfius, Rabobank, ABN AMRO) | 18–36 months | €200–600k | **#5 (after ref)** |
| **Strategic acquisition** (Earnix, Sapiens, Moody's, S&P, FICO, Crisil) | 24–48 months | €2M–€15M outright | **#6 (endgame)** |
| **Venture round** | 6–12 months | €300–800k pre-seed dilutive | **Avoid initially** |

### 3.2 Best path to first paying customer — sequencing

**Tier-zero: Hypotheekwinkel as a paid back-test partner (NOT free).** Hypotheek.winkel (CEO David Geerts; ~75 employees, ~$5.9M revenue per RocketReach; 70+ branches in Flanders; 25-bank panel; 3,177 Trustpilot reviews). Charis Casier is your warm contact. Convert agreed Teams meeting into a **paid €15–30k pilot**: (1) historical data licensing for back-test, (2) consulting deliverable showing portfolio CLV uplift, (3) co-authored case study. **They are not a bank — they are a broker — so the deal is data-and-pilot agreement, not a license.**

**Tier-1: Dutch monoline mortgage originators.** **DMFCO/MUNT Hypotheken** is highest priority (€35B AUM, €300–500M monthly origination, 47 institutional investor LPs, outsources servicing to Stater). Director **Menno Luiten** is publicly outspoken on independent advice and transparent pricing. Other targets: Tulp Hypotheken, Robuust Hypotheken (Aegon/a.s.r.), NIBC, Lloyds Bank Wholesale NL, Vista Hypotheken (Rabobank), Obvion (Rabobank), Achmea Bank.

**Tier-2: Benelux mid-tier banks.** Argenta (€60B), Crelan (€54B), Triodos (ESG angle), vdk bank (Ghent, sustainability), Beobank (Crédit Mutuel), Banque Nagelmackers (BPCE 2024), Keytrade Bank, Spuerkeess (Lux state-owned), BIL, BGL BNP Paribas Lux.

**Tier-3: Tier-1 Benelux banks (year 2+).** Target the **Innovation Hub / startup partnership programs**:
- **KBC Start it @KBC** (€100M Start it Fund, ~€300k tickets at the early stage)
- **BNP Paribas Fortis Innovation Hub**
- **Belfius Smart Belgium Awards / accelerator**
- **ING Labs Brussels**

### 3.3 OEM/marketplace paths

- **Temenos Exchange** (Nov 2021 launch via Temenos SCALE Developer Program; "vast banking audience of more than 3,000 clients in 150 countries"). API portal, multi-product sandboxes, proof-of-concept support. Apply via temenos.com/community/marketplace. Timing: after one paying customer.
- **Mambu Marketplace (MEF):** mambu.com/partners.
- **nCino Integration Gateway** (formerly Glyue by Sandbox Banking, launched September 2025; "compatible integrations for 14+ core banking platforms and 50+ financial services solutions"; built-in CFPB Section 1033 / GLBA / FFIEC governance scaffolding). Apply at ncino.com/our-partners.
- **Finastra FusionStore / Mortgagebot** (large mortgage origination footprint).
- **Avaloq, Ohpen** (Dutch mortgage origination; Ohpen serves DNB-regulated lenders).

### 3.4 Strategic acquirer paths

- **Earnix:** the natural acquirer. Israeli, JVP/TPG-controlled (JVP closed $290M continuation Aug 2025 increasing stake to >50%; founder/chairman Erel Margalit; CEO Robin Gilthorpe). $1B Series D Feb 2021. Hungry for European banking-side product depth (Earnix Lending Plus is insurance-DNA built into banking). **Approach:** through Excelerate 2026 conference (their EMEA event); contact press@earnix.com / Krystina Puleo (Global Director External Communications) only after a logo + back-test.
- **Sapiens (NASDAQ: SPNS):** Earnix Price-It Connector partnership August 2025; insurance core but expanding banking.
- **FICO:** focused on US mortgage right now (direct-license launch 1 Oct 2025); European banking optimization is secondary.
- **Moody's Analytics / S&P Global Market Intelligence / Crisil (S&P-owned):** rating agencies broadening into bank decisioning tools. Long sales cycle, formal RFP.
- **Provenir / Zest AI:** less likely; tuck-in deal at €2–5M is plausible.

### 3.5 Should you raise VC?

**Honest answer: no, not now.**

- **Speedinvest** (Vienna/Berlin) — ~100 full-time professionals across five offices and two joint ventures; backs fintech (Tuum, Pliant, Ledgy, Bitpanda). Will not pattern-match a 17-year-old with no team without one paying logo + back-test.
- **Volta Ventures** (Ghent/Antwerp/Amsterdam) — explicit "Benelux pre-seed/seed" focus; €100k–€1M tickets; €20M dedicated seed fund (2024–25); Sander Vonk co-founder/Managing Partner. **Most plausible European VC fit.**
- **Northzone, Index Ventures, Anthemis:** very competitive; will bounce 17-year-old at €0 ARR.
- **Hummingbird Ventures (Ghent):** Belgian, contrarian; would consider unusual founder profiles.
- **6 Degrees Capital:** €154M Fund III (closed 2025; London/Antwerp); €1–5M seed/Series A; on-pattern.
- **BlackFin Tech Brussels:** "fintech, insurtech, and regtech companies across Europe… €1M–€3M, Series A–C" per Pitchdrive 2025 — strong thematic fit.
- **finance&invest.brussels:** government-backed, €5k–€150k early — non-dilutive bridge.
- **Start it Fund (KBC):** ~€300k typical; accelerator-graduate gate.

**Recommendation:** approach **Volta and BlackFin only** *after* Hypotheekwinkel pilot results + 1 paying logo. Until then, bootstrap.

### 3.6 Pricing strategy

1. **Pilot (0–6 months):** €15–30k fixed-fee pilot, 90-day, deliverables-based.
2. **Production — specialist:** €40–120k/year, 3-year minimum, plus €25–60k one-time implementation. CPI+2% escalator.
3. **Production — Tier-2:** €100–300k/year, 3-year minimum. Add per-loan-priced option (€2–5 per origination) as alternative or hybrid.
4. **Production — Tier-1:** €200–600k/year. Mandatory escrow-of-source-code clause.
5. **OEM/white-label royalty:** €500k–€1.5M upfront + 15–25% revenue share or €20–80k per downstream bank.
6. **Per-API-call fallback** (broker integrations): €0.50–€2/call with €1–5k monthly minimum.

**Contract clauses to negotiate hard:** IP retention; data-use rights for model improvement; no exclusivity Year-1; resist MFN; audit/regulator-access; source-code escrow (NCC Group, Iron Mountain); termination-for-convenience cap; full DPA with GDPR + AI Act conformity attached.

---

## 4. Brand Positioning & Founder Narrative

### 4.1 The hard truth about the 17-year-old founder issue

Senior bankers care about three things:
1. Can this person be in the room with our model-validation team and not embarrass us?
2. What happens to the product if this person disappears?
3. Is there enough institutional substance behind the brand for procurement to sign off?

### 4.2 Positioning recommendations

**1. Solo founder + technical advisory board, not "founding team."**
Recruit a 3-person TAB before Columbia move:
- One ex-banking CRO or Head of Mortgage Pricing (retired/emeritus C-level from KBC, BNP Paribas Fortis, ING, Rabobank, or Argenta) — 0.25–0.5% equity + €5–10k/year retainer.
- One academic in financial econometrics (KU Leuven, Solvay, Erasmus Rotterdam, UvA, or your soon-to-be Columbia faculty) — 0.25% equity.
- One regulatory/model-validation specialist (ex-NBB, ex-DNB, or Big-4 partner) — 0.25% equity.

**2. Reframe the founding architect / IP narrative — but only if the rebuild is complete.**

The strategy doc's original recommendation was: *"The Intertemporal Capital Model's algorithmic foundation was developed by [Father's full name], a banking quant with 25 years of experience, and IP-assigned to the company. I led the productisation, frontend, and commercialisation."* **This narrative is not available** because the father has refused commercialisation and is unlikely to sign an IP assignment. Attempting it anyway exposes the company to a contamination claim from ING (the original employer), unwinds during acquirer diligence, and constitutes misrepresentation if the assignment doesn't actually exist on paper.

The replacement narrative, post-rebuild (see §11):

> *"The Intertemporal Capital Model's CLV scoring engine is implemented from the published academic literature on customer lifetime value (Fader-Hardie BG/NBD, Pareto/NBD, Gupta frameworks, with mortgage-lifetime extensions from the Journal of Banking & Finance). The country-specific tax engines, profession income curves, multi-tenant institution registry, parameter calibration, back-test pipeline, and regulatory-compliance scaffolding are original work. Conceptual inspiration for the lifecycle-NPV approach came from a banking-quant family member with 20 years of mortgage-pricing experience at a major Belgian retail bank, but no code, parameters, or proprietary methods were carried over from his employer's systems."*

This is defensible. Every claim in it is true after the rebuild. It survives diligence. It also reads stronger commercially because "implemented from published literature" lets a bank's MRM team verify your math against named papers, which is exactly what they want anyway.

**Until the rebuild is complete, do not incorporate, do not sign customer contracts, and do not present the model in cold outreach.** The Hypotheekwinkel relationship can be maintained on a "still calibrating, will share results when ready" basis without commercial commitment.

**3. Use Columbia as a plus.**
"Studying at Columbia, building European launch from New York from August 2026" reads as ambitious. Leverage Columbia Greenhouse / Columbia Entrepreneurship / Eugene Lang Entrepreneurship Center / Tamer Center for Social Enterprise.

### 4.3 LinkedIn / personal brand / content

- **Headline:** *"Founder, [CompanyName] | Lifecycle Capital Modelling for Retail Banking | Columbia '30."* Avoid "high school student."
- **Content cadence:** one post every 2 weeks. Topics: heuristic 5-year-horizon CLV is broken; EU AI Act Annex III §5(b) and mortgage pricing; SCHUFA after one year; risk-priced mortgages are not 'price walking'; Hypotheekwinkel back-test lessons.
- **Substack / Medium:** "Lifecycle Banking Math" newsletter; aim for 500 subscribers in 6 months.

### 4.4 PR strategy

**Tier-1 European banking/fintech press:** *Sifted* (FT-owned), *FintechFutures*, *The Banker* (FT), *Het Financieele Dagblad*, *De Tijd / Trends-Tendances*, *Paperjam* (Lux), *L'Echo*.

**Speaking opportunities:** Money 20/20 Europe (Amsterdam, June 2026 demo track), Finovate Europe (London, May), Sibos (year 2), NBB/DNB/CSSF FinTech roundtables, EBA Annual Conference, B-Hive Brussels.

### 4.5 Where to incorporate

| Jurisdiction | Verdict |
|---|---|
| **Belgian BV/SRL** | **Incorporate here first.** €0 minimum capital since 2019 reform; ~€1,300–1,800 incorporation; civil capacity issue (you are 17) — parents co-sign as legal representatives until 18 |
| **Dutch BV** | Consider only if NL > 50% revenue |
| **Luxembourg SARL** | Skip unless an LP demands |
| **Delaware C-Corp** | **Don't do in 2026.** Add as holding structure later if/when raising US capital |

**Recommended structure now:**
1. **Belgian BV/SRL**, €1 share capital, parent as co-founder/legal representative until 18, then transfer to your sole control.
2. All IP assigned to the BV (formal contribution agreement, written consideration).
3. Add Delaware C-Corp parent only if/when raising US institutional capital — with cross-border tax counsel (PwC, Loyens & Loeff, NautaDutilh).

**Founder narrative pitfalls:** Don't say "AI startup" — say "decision-support model" or "lifecycle capital framework"; don't claim "we replace credit scoring"; don't claim back-test results before they exist; don't oversell the 8.5/10 review; don't lead with father's role in cold outreach.

---

## 5. Product Roadmap & Competitive Advantage

In rough priority order:

1. **Audit-trail / regulatory-documentation auto-generator.** Highest-leverage feature before Columbia. Converts ICM from "model" to "compliance asset."
2. **SHAP-style explainability layer** for the lifetime score. Decompose NPV into profession-income, cost-to-live, mortgage cash flows, capital cost. GDPR Art 22 + AI Act Article 13 + EBA pricing-governance unlock.
3. **Back-test pipeline integration** with Hypotheekwinkel data. Goal: defensible Pearson r > 0.5 between predicted CLV and realised 5-year revenue on 200–500 Belgian originations 2016–2019.
4. **Cost-of-life upgrade with Statbel HBS microdata.** Statbel's biennial Household Budget Survey (~5,500 households 2024 wave; ~5,000 households 2022 wave; biennial since 2012; available for scientific use under Commission Regulation (EC) 831/2002 to certified research centres). Approach: apply through KU Leuven, ULB, or Solvay academic partner. Build Bayesian hierarchical model: log-consumption ~ household-size × age × region × income-decile × COICOP-category. Eurostat HBS provides cross-EU microdata for 2010, 2015, 2020 (next reference year 2026).
5. **Persistence layer** (Postgres + SQLAlchemy on Flask; row-level encryption; partition by institution_id). ~2 weeks engineering; blocks production sales until built.
6. **PSD2 open-banking integration** (Tink, TrueLayer, Plaid Europe) for Acquired-stage backcasting. arXiv 2506.22711 ("Potential Customer Lifetime Value in Financial Institutions") shows results "indicating a potential upside of 21.06% over the Actual CLV."
7. **Credit-bureau integration** (Centrale voor Kredieten aan Particulieren BE, BKR NL, Schufa DE, CRIF/Cerved IT, Experian/Equifax UK) — bank-mediated, not direct.
8. **ESG / climate-risk integration** — energy-label-aware mortgage pricing matters in Belgium (NBB Reusens et al. 2025 Economic Review showed clear price differences by EPC class).
9. **Behavioral economics layer** — divorce probability (Belgian INASTI/DGS data), unemployment duration (Onem/RVA), income-shock probability by profession (Eurostat SES).
10. **Multi-product cross-sell extension** (savings, investment, insurance lifetime value). Justifies €500k+ per-bank ARR.
11. **Real-time pricing API** (sub-200ms /price endpoint integrated into Stater, Quion).
12. **White-label customization for OEM** — multi-tenant config, institution-branded UI, SSO via SAML/OIDC.

### 5.2 Documentation

By December 2026:
1. **MODEL_THEORY.md** (40–60 pages, full mathematical formalism)
2. **CALIBRATION.md** (parameter, source, uncertainty bounds, sensitivity)
3. **REGULATORY_WHITEPAPER.md** (20–30 pages mapping ICM features to EU AI Act Annex III/Articles 8–17, GDPR Art 22 + Art 13–15, EBA/GL/2020/06 sections 4–8, ECB Guide to Internal Models 2025)
4. **VALIDATION_REPORT.md** (post Hypotheekwinkel back-test: Pearson r, Spearman r, decile-lift, KS-statistic, bootstrap CIs)
5. **MODEL_CARD.md** (Google-style: intended use, out-of-scope, performance, training data, ethical, fairness)
6. **API_REFERENCE.md** (OpenAPI/Swagger)
7. **DEPLOYMENT_GUIDE.md**
8. **FAIRNESS_AUDIT.md** (disparate-impact test on protected classes)

### 5.3 Patent strategy

**Don't pursue an EP patent. Pursue trade-secret + first-mover.** The bisection-based ROE-target rate-finder is a mathematical method, excluded under Art 52(2)(a) EPC. File a US provisional ($65 USPTO fee) before SSRN preprint to preserve optionality. Trade-secret protect cost-of-live calibration, ScoreRescaleDivisor, bisection convergence parameters, institution-specific overrides.

### 5.4 Academic publication

**Strongly recommended post back-test:** SSRN preprint + submission to *Journal of Risk Model Validation* (peer-reviewed, banking-validator audience). Pattern-matches Cowan/Mercuri/Khraishi 2023 NatWest framework — and *exceeds it*, since they have 43% out-of-time CLV-error improvement but no closed-form pricing solver. Alternative outlets: *Journal of Banking & Finance*, *Journal of Credit Risk*, *European Journal of Operational Research*. **Do not publish before Hypotheekwinkel back-test.**

---

## 6. Documentation & Defensibility

### 6.1 Technical due diligence
- Codebase walkthrough deck; pytest --cov report; ruff/mypy/bandit static analysis; CycloneDX SBOM; STRIDE threat model; source-code escrow setup; build/release reproducibility.

### 6.2 Regulatory validation
- Full validation pack (§5.2); independent third-party validation review; stress-testing protocol; change-management log; annual model-performance monitoring template.

### 6.3 Sales process
- Demo sandbox (cloud-hosted, single-tenant, 30-day trial); ROI calculator; reference case studies (Hypotheekwinkel + first paying logo); competitive battle cards; pricing one-pager (only post-BANT).

### 6.4 Trade-secret vs open documentation

- **Open:** API surface, tax engines (build community), config schema, MODEL_THEORY.md (high-level), regulatory whitepaper.
- **Closed:** specific cost-of-live calibration, ScoreRescaleDivisor methodology, bisection convergence constants, profession-income curves dataset, institutional override patterns.

---

## 7. Integration Options

### 7.1 Core banking platform integrations

| Platform | Benelux footprint | Approach | Priority |
|---|---|---|---|
| **Temenos T24/Transact** | KBC, Crelan, several Lux private banks | Temenos Exchange via SCALE | High |
| **Mambu** | Several neobanks (Aion BE), originators | Mambu MEF | Medium |
| **nCino** | Limited Benelux; strong US/UK | Integration Gateway | Medium |
| **Finastra Mortgagebot/Fusion** | Significant in NL; some BE | FusionStore | High |
| **Avaloq** | Lux/Swiss private banking | Avaloq.one | Low |
| **Ohpen** | Dutch challenger banks; Aegon partnership | Direct REST | Medium-High |

### 7.2 Mortgage origination systems

- **Stater (NL)** — services 1.6M Dutch mortgages, including DMFCO/MUNT. **Single highest-leverage NL integration target.**
- **Quion (NL)** — alternative servicer.
- **Belfius / KBC / BNP Paribas Fortis platforms (BE)** — proprietary; only via direct bank engagement.
- **Finalgo (BE)** — broker-side; Hypotheekwinkel-adjacent.

### 7.3 CRM
- **Salesforce Financial Services Cloud:** AppExchange listing once revenue justifies certification (~€10–20k + 15% revenue share).
- **Microsoft Dynamics 365 for Finance:** lower priority.

### 7.4 Data providers
- Bloomberg / LSEG (Refinitiv) — only when Tier-1 customer pays.
- Centrale voor Kredieten aan Particulieren / BKR / Schufa — bank-mediated.

### 7.5 API design
- OAuth 2.0 + mTLS; SAML SSO for dashboard; rate-limit (100 req/sec /price); idempotency keys; <500ms p99 latency SLA; full audit logging; auto-generated GDPR Art 30 records.

---

## 8. The UK Article — In Depth

(Full in §1.4–1.5.) The piece is the BoE *Bank Insights* article "This time it's personal" by Lombardelli & Patel, 7 April 2026.

**For the prospect-meeting binder:** prepare a 2-page "Regulatory Position Brief" that proactively cites the BoE article, the SCHUFA judgment, and the FCA GIPP precedent, then explains in three paragraphs why ICM's architecture is *aligned with*, not *threatened by*, the regulatory direction-of-travel. Hand to the prospect's compliance officer in the second meeting.

---

## 9. Maximum Profitability Analysis

### 9.1 Probability-weighted Year-3 ARR

| Path | Probability of success | Time to material revenue | Year-3 ARR if successful | Probability-weighted Year-3 ARR |
|---|---|---|---|---|
| 1. Specialist mortgage lender (€40–120k × 1–3 logos) | 60% | 6–9 months | €120–360k | €72–216k |
| 2. Tier-2 retail bank (€100–300k × 1–2) | 30% | 12–18 months | €100–600k | €30–180k |
| 3. Tier-1 retail bank (€200–600k × 0–1) | 10% | 18–30 months | €200–600k | €20–60k |
| 4. OEM into core platform (€500k–€1.5M upfront + €20–80k × 5–15) | 8% | 18–36 months | €600k–€2.7M | €48–216k |
| 5. Strategic acquisition | 25% (conditional on paths 1+2) | 24–48 months | €2–6M (or €6–15M with OEM) outright | Risk-adjusted: €0.5–1.5M |
| 6. VC-backed scaling | 5% (factoring age + niche) | 36–60 months | €5–15M ARR; €30–80M exit | Risk-adjusted: €1.5–4M |

### 9.2 Optimal sequencing

- **Months 0–6 (May–Oct 2026):** Path 1 (Hypotheekwinkel pilot + first specialist sale); build advisory board; product hardening.
- **Months 6–12 (Nov 2026–Apr 2027):** Path 1 second logo (NL specialist); Path 2 first conversation; SSRN preprint; submit to Temenos/Mambu/nCino marketplaces.
- **Months 12–24 (May 2027–Apr 2028):** Path 2 first close; Path 4 (OEM) first MoU; Path 3 first Tier-1 conversation. *Decision point:* raise Volta/BlackFin seed (€1–2M) or stay bootstrapped?
- **Months 24–48 (May 2028–Apr 2030):** Path 5 acquisition discussions, or Path 6 Series A €5–10M.

### 9.3 Recommended primary strategy

**Bootstrap-to-strategic-acquisition, with Volta/BlackFin seed as optional bridge.** Target acquisition window: Month 30–48; €4–8M base case, €8–15M upside if OEM royalty wired. Worth ~**€2.5–6M risk-adjusted to founder** at exit.

### 9.4 Risk factors per path

- **Path 1:** Hypotheekwinkel data fails to produce r > 0.5 (≈ 20% probability).
- **Path 2:** Procurement cycles drag past 18 months.
- **Path 3:** Tier-1 bake-offs against Earnix where Earnix's reference-customer-stack wins.
- **Path 4:** Marketplace certification 9–12 months; partners prioritize installed bases.
- **Path 5:** Acquirer sees ICM as feature, not company; offers €1–2M acqui-hire.
- **Path 6:** VC pattern-match against young founder; Series A bridge gap; dilution to <40% by exit.

### 9.5 Milestones that change strategy

| If you hit by | Switch to |
|---|---|
| Month 6: Pearson r > 0.65 | Accelerate Path 4 (OEM); raise prices |
| Month 12: 3 paying logos | Engage Earnix at Excelerate 2027 |
| Month 12: 0 paying logos | Re-evaluate; consider pivot to insurance pricing or wealth-management CLV |
| Month 18: Tier-1 procurement hung | Raise €1–2M Volta seed for dedicated AE |
| Month 24: Earnix/Sapiens inbound | Engage fintech M&A advisor (Houlihan Lokey, FT Partners) |

---

## 10. Concrete Action Plan

### 10.1 Next 30 days (May 2026)

1. **Week 1: Hypotheekwinkel** — convert agreed Charis Casier Teams meeting into paid pilot. Send 2-page proposal: €20–25k for 90 days; deliverables = back-test on 200–500 originations + co-branded case study + 2h/week senior advisor time. Clause: ICM retains anonymised aggregate data rights.
2. **Week 1: Re-engage on-hold medium-sized bank.** Single candid email: *"Since our last conversation, I've completed [3 specific improvements + 8.5/10 review + Hypotheekwinkel partnership]. I'd value 30 minutes to share progress. Even if no immediate fit, I'd appreciate your perspective on what would be needed to make this commercial."* Tactic: ask for advice, not a deal.
3. **Week 1–2: Incorporate Belgian BV.** Notary, parent as legal representative until 18, formal IP assignment from father, €1 share capital. Brand: institutional name (e.g., *Lifecycle Capital Labs BV*, *Civitas Risk Models BV*).
4. **Week 2: LinkedIn overhaul.** New headline, banner, "About" section. Connect with 50 senior bankers in BE/NL/LU mortgage and risk roles.
5. **Week 2–3: Build audit-trail PDF generator.** ~2 weeks engineering.
6. **Week 3–4: Apply for Statbel HBS microdata access** through KU Leuven, ULB, or Solvay academic partner. Offer co-authorship on cost-of-life methodology paper.
7. **Week 3–4: Recruit 2 of 3 advisory-board members.** Cold-email retired CROs / heads of mortgage pricing at KBC, BNP Paribas Fortis, ING, Rabobank. Offer 0.25–0.5% equity + €5k/year retainer. ~8 emails/week, ~2 acceptances by month-end.
8. **Week 4: Pricing one-pager and ROI calculator** tuned to a NL specialist mortgage lender's profile.

### 10.2 Next 90 days (June–August 2026)

- Hypotheekwinkel pilot signed and underway. Weekly cadence call with Charis Casier.
- First NL specialist mortgage lender outreach. Target list: DMFCO/MUNT (Menno Luiten), Tulp, Robuust, NIBC, Lloyds Wholesale, Vista, Obvion, Achmea Bank.
- SHAP explainability layer built (~3 weeks).
- Persistence layer built (~2 weeks).
- Apply to Temenos Exchange SCALE and Mambu MEF.
- Write SSRN preprint draft.
- Third advisory-board member recruited (regulatory specialist).
- B-Hive Brussels community engagement.
- Move to New York August 2026; set up Columbia logistics.

### 10.3 Next 6 months (September 2026–February 2027 — first Columbia semester)

- First paying customer signed (most likely NL specialist at €40–80k Year-1).
- Hypotheekwinkel back-test result delivered. If r > 0.5, publish; if not, iterate cost-of-live and re-run.
- Methodology paper to SSRN; submit to JRMV or JBF.
- Statbel HBS cost-of-life upgrade in production.
- AI Act compliance dossier draft v1.
- Second pilot conversation with Benelux Tier-2 (Argenta, Crelan, Triodos, vdk).
- Columbia Greenhouse / Tamer Center introductions.
- Apply for Money 20/20 Europe 2027 founder/demo track (June 2027).

### 10.4 Next 12–24 months (March 2027–April 2028)

- Two paying logos. ARR €120–250k.
- Tier-2 conversion in motion.
- Temenos Exchange certification.
- First academic paper published.
- **Decision: Volta/BlackFin seed (€1–2M)?** If conversion velocity slow, raise; if revenue self-funds, don't.
- First Tier-1 Innovation Hub MoU (KBC Start it, BNP Paribas Innovation Hub, Belfius accelerator).
- First inbound from strategic acquirer plausible by month 18–24.

### 10.5 Named target contacts (with rationale)

**Immediate (May–July 2026):**
- **Charis Casier**, Hypotheekwinkel — already engaged.
- **David Geerts**, CEO Hypotheekwinkel — escalate for case-study sign-off.
- **Menno Luiten**, Director MUNT Hypotheken / DMFCO — outspoken on independent advice and transparent pricing.
- Argenta CRO (current; check LinkedIn) — mid-tier-mortgage focus.
- Triodos head of credit risk — values-aligned ESG mortgage angle.

**Q3 2026:**
- KBC Innovation team / Start it @KBC (startit.be).
- BNP Paribas Fortis Innovation Hub (bnpparibasfortis.be/en/public/entrepreneurs/daily-banking/innovation-hub).
- Belfius Smart Belgium / B-Hive partnership lead.
- ING Labs Brussels.

**Q4 2026 / Q1 2027:**
- **Sander Vonk**, Volta Ventures (only after a paying logo).
- BlackFin Tech Brussels partner team.

**Year 2:**
- **Krystina Puleo**, Earnix Global Director External Communications (warm intro at Excelerate 2027).
- **Robin Gilthorpe**, Earnix CEO (only after acquirer-grade reference customers).

### 10.6 Sample outreach scripts

**Specialist mortgage lender CRO (cold):**

> Subject: Lifecycle CLV pricing — pilot with Hypotheekwinkel
>
> [Name],
>
> I've built a month-by-month lifecycle simulator that prices mortgages at a client-specific risk-adjusted ROE, based on a 25-year banking-quant foundation. Hypotheekwinkel is the first partner; we're back-testing 200–500 Belgian originations 2016–2019 against realised 5-year revenue.
>
> Differentiation vs. Earnix/FICO is that we model lifetime profitability (NPV across the relationship, not single-product elasticity), with country-specific tax engines for BE/NL/LU/DE/FR/DK/AT/CH/GB/NO/SE.
>
> 30 minutes to walk you through the simulation engine and back-test design? Even if there's no commercial fit today, the methodology may be useful input for your own ALM/pricing team.
>
> [Founder name]
> [Company] BV | Lifecycle Capital Modelling | Columbia '30
> [LinkedIn] | [Calendly]

**Advisor candidate (retired CRO):**

> Subject: Advisory board — banking lifecycle pricing model
>
> [Name],
>
> Your background at [bank] in [role] is exactly the perspective I'm missing. I'm building a lifecycle CLV / risk-adjusted-pricing model for European retail banks (Benelux first, German/French/Nordic second). 768 passing tests, 8.5/10 in independent technical review, partnership with Hypotheekwinkel for back-test.
>
> Would you consider a 4-meeting/year advisory role? 0.25–0.5% equity + €5k retainer + comp board fees. The first conversation is just to see if there's a fit.

### 10.7 Maximum extraction from Hypotheekwinkel

1. Convert to paid pilot now (€20–25k for 90 days), not free data swap.
2. Embed value: offer their advisors free user accounts on the simulator for client conversations — daily-active-use evidence.
3. Co-marketing: joint LinkedIn post when r > 0.5; *Trends-Tendances* / *De Tijd* PR co-pitch.
4. Multi-year extension: 3-year data-and-services agreement at €40–60k/year.
5. Reference-customer status clause: 1–2 prospect calls per quarter for first year of paid customers.

### 10.8 What to do about the on-hold medium-sized bank

1. One email this month (script in §10.1.2). Tone: ask for advice, share progress, no ask.
2. Drip-feed milestones every 6–8 weeks: Hypotheekwinkel signing, advisory-board announcement, back-test result, paper publication.
3. At month 9–12 with a paying customer + back-test, return with a specific 60-day evaluation pilot proposal at €15–25k.
4. If truly dead, that's fine — every Benelux bank knows every other; the broader ecosystem will see the relationship.

---

## 11. The Regulatory-Asset Reframe — Why This Is the Whole Strategy

### 11.1 What you are actually selling

You are not selling a CLV model. You are selling a regulatory-compliance asset that produces CLV calculations as a side-effect.

This reframe is load-bearing. Get it wrong in one sales meeting and you are a vendor pitching math against Earnix's hundreds of engineers. Get it right and you are a packaged solution to a problem the bank already has and is already paying for in headcount.

### 11.2 The buyer's actual mental model

The Chief Risk Officer of a Tier-2 European bank does not wake up wanting better CLV math. Her quants can write CLV math. She wakes up worried about:

- The ECB's next on-site model inspection
- Whether her existing pricing models will survive AI Act conformity assessment from 2 August 2026
- The model-risk-management committee's quarterly review
- The compliance team's annual audit-response burden
- A potential SCHUFA-style enforcement action on automated decisions
- Whether she has enough headcount to document everything

When you walk into her office with ICM, the question she silently asks is **not** "is this model accurate?" It is **"if I deploy this, does it add work to my team's plate or remove work from it?"**

A model alone adds work. A model wrapped in a complete regulatory dossier removes work. The pricing reflects which one you are.

### 11.3 What "wrapped in compliance" actually means

The deliverable to a bank is not just a Python codebase and an API key. It is:

1. **AI Act conformity dossier** (Articles 8–17) — risk management system documentation, data governance procedures, technical documentation per Article 11, instructions for use to deployer per Article 13, human oversight design per Article 14, accuracy/robustness measures per Article 15, quality management per Article 17, post-market monitoring plan per Article 72, CE marking declaration, EU database registration. Approximately 80–150 pages of structured documentation per major release.

2. **GDPR Article 22 / SCHUFA architecture** — proof that the system outputs a price band rather than binary accept/reject; documentation that the bank's underwriter is the actual decision-maker with ICM as one weighted input; SHAP-style explainability layer that satisfies Article 15(1)(h) "meaningful information about the logic"; data-protection impact assessment template the bank can customise.

3. **EBA-LOM Section 6 governance package** — pricing methodology documentation, automated-model governance arrangements, lifecycle creditworthiness assessment evidence, change-management policy, audit trail specification.

4. **Model validation paper** — independent third-party review (commissioned at €30–60k once revenue allows; ADC Consulting, Avantage Reply, KPMG/PwC/Deloitte/EY) covering model design, calibration, back-test, sensitivity analysis, stress testing.

5. **Fairness assessment** — covering EU Race Equality Directive 2000/43, Gender Goods & Services Directive 2004/113, Equal Treatment Framework Directive 2000/78. Demonstrates non-discrimination across protected characteristics in pricing outputs.

6. **Audit-trail auto-generator** — every model run produces a regulator-ready record showing inputs used, parameters applied, model version, accountable owner, output justification. This is the highest-leverage feature on the roadmap.

7. **Country-specific tax-engine documentation with sourced citations** — every parameter traceable to a primary source (national tax authority, Statbel, CBS, Destatis, INSEE, etc.) so an external auditor can verify.

8. **Stress-testing reports** — scenario analyses for rate shocks, unemployment shocks, property-value shocks, demonstrated impact on CLV outputs.

This is the product. The simulator underneath is the substrate.

### 11.4 Why the price bands actually make sense

| Price band | What the bank is really paying for |
|---|---|
| **€40k/year specialist** | One part-time compliance analyst displaced |
| **€100–300k/year Tier-2** | One model validator + one junior compliance officer + a slice of external counsel |
| **€200–600k/year Tier-1** | Annual budget of one model-risk-management workstream for a single model |
| **€500k–1.5M OEM upfront** | 18-month in-house build avoided by the platform vendor (Temenos, Mambu, etc.); they then resell across their bank base |
| **€4–10M acquisition floor** | Reusable regulatory packaging across acquirer's existing customer base + de-risked European product launch |

In none of these calculations does "is the math worth this much?" enter the conversation. The math has to work, but its quality is not what determines price. **Compliance burden displacement is what determines price.**

### 11.5 The AI Act framing — get this exactly right

A common founder mistake is to argue: *"Our model isn't really AI, it's just simulation, so the AI Act doesn't apply to us."* This is wrong on the law and wrong on strategy.

Wrong on the law: Article 3 of Regulation (EU) 2024/1689 defines an AI system broadly enough to cover any machine-based system that infers outputs from inputs. ICM's parameter-driven simulator with calibration almost certainly qualifies. Annex III §5(b) explicitly covers "AI systems intended to be used to evaluate the creditworthiness of natural persons" without carving out simulation-based methods.

Wrong on the strategy: even if you could win the legal argument, you'd be giving up the entire commercial proposition. Banks pay you precisely *because* you absorb the high-risk AI compliance burden on their behalf. Argue your way out of high-risk classification and you argue your way out of the value you're selling.

**The correct positioning:** "ICM is a high-risk AI system under Annex III §5(b) and we have built it to those obligations from the ground up. Our conformity dossier is part of the licence. Deploying ICM gives you a turnkey high-risk AI system with documentation that satisfies your supervisor — without your team having to produce it."

That sentence is worth €300,000/year. The opposite sentence is worth nothing.

### 11.6 The strangler-fig rebuild — execution plan

The rebuild replaces the contaminated CLV scoring core with an implementation grounded in public academic literature. This must complete before incorporation, before any signed customer contract, and before any external commercial presentation.

**Approach:** Build the new scoring module in parallel with the existing one. Run both on the same inputs. Compare outputs systematically. Keep the old one as a reference baseline until the new one is validated. Then delete the old one.

**Literature foundation:**
- Fader, P. S. & Hardie, B. G. S. — BG/NBD ("Beta-Geometric / Negative Binomial Distribution") customer base analysis
- Schmittlein, Morrison, Colombo — Pareto/NBD model
- Gupta, S. et al. — *Modeling Customer Lifetime Value*, Journal of Service Research
- Borle, Singh, Jain — *Customer Lifetime Value Measurement*, Management Science
- Mortgage-specific lifetime profitability papers in *Journal of Banking & Finance*, *Journal of Real Estate Finance and Economics*
- Cowan/Mercuri/Khraishi 2023 NatWest CLV framework (arXiv 2304.03038) — for the modern banking-CLV reference architecture

**Execution sequence:**
1. **Week 1:** Literature review and selection. Decide which formal CLV framework best fits the lifecycle-NPV approach. Document the choice with rationale.
2. **Weeks 2–3:** Implement the new scoring module as a parallel path. Add a feature flag to switch between old and new. Both run on every request; both outputs logged.
3. **Week 4:** Side-by-side comparison harness. Run on the existing back-test sample. Identify divergences. Investigate each.
4. **Weeks 5–6:** Reconcile divergences. Where the new module is right and the old one was wrong, document. Where the new module is wrong, fix. Where they're both defensible, pick the new one.
5. **Week 7:** Switch the default to the new module. Run for one week with old module still computing as a reference.
6. **Week 8:** Delete the old scoring module. Clean git commit. Update technical documentation. The codebase is now defensible.

**What this preserves:** all 11 country tax engines, the profession curve engine, the multi-tenant institution registry, the API layer, the frontend, the back-test infrastructure, the parameter calibration work, the validation harness, the persistence layer (when built), the Hypotheekwinkel relationship.

**What this replaces:** the specific CLV scoring formula and lifetime-trajectory aggregation logic that traces to the original Java implementation.

**What this requires from the founder:** deep understanding of what the model is actually computing. Schedule a dedicated walkthrough session before starting the rebuild — work through `app.py`, `simulator.py`, `simulator_finances_of_person.py`, `simulator_life_of_person.py`, `model_parameters.py`, `parameters.json`, `be.json` end-to-end, in plain language, with concrete numerical examples. By the end the founder must be able to explain to a broker, a bank's technical lead, or a lawyer what the model does and why, in their own words. This is non-negotiable.

### 11.7 What this all means for the four months until Columbia

Reordered priority list, replacing the original §5 product roadmap ordering:

1. **(Weeks 1–2)** Founder walkthrough of existing model with full conceptual understanding established. Cannot rebuild what you do not understand.
2. **(Weeks 3–10)** Strangler-fig rebuild of CLV scoring core. Parallel execution, side-by-side validation, eventual cutover. Eight weeks total.
3. **(Weeks 4–8, parallel)** Convert Hypotheekwinkel relationship into paid pilot (€20–25k, 90 days) per §10.7. Maintain on "still calibrating" basis until rebuild lands.
4. **(Weeks 6–10, parallel)** Persistence layer (Postgres + SQLAlchemy + row-level encryption + partition by institution_id). Two weeks engineering. Blocks all serious B2B sales.
5. **(Weeks 8–14)** Audit-trail / regulatory-documentation auto-generator. The single highest-leverage feature for the regulatory-asset positioning. Converts ICM from "model" to "compliance product."
6. **(Weeks 10–14)** SHAP-style explainability layer. Required for GDPR Article 22 and AI Act Article 13.
7. **(Weeks 12–16)** Belgian BV incorporation, *only after rebuild is complete*. €1 share capital, parents as legal representatives until 18, all original IP assigned to the BV via formal contribution agreement.
8. **Defer to Columbia year 1:** advisory board recruitment beyond one founding advisor; LinkedIn content cadence; PR strategy; deeper country expansion beyond current 11; cost-of-life Statbel HBS upgrade; PSD2 integration.

If the rebuild does not complete by August, do not commercialise. Open-source the legitimate components (tax engines, country parameters, persistence layer, frontend, back-test infrastructure) under MIT or Apache 2.0 with academic-source attribution and treat ICM as a portfolio asset for Columbia + future ventures rather than an immediate startup. This is a real and respectable outcome, not a failure.

### 11.8 The one-line pitch (memorise this)

> *"I save banks compliance headcount and audit-response work. ICM ships pre-packaged with the AI Act conformity dossier, GDPR Article 22 / SCHUFA-compliant explainability, and EBA-LOM governance documentation that they would otherwise produce in-house. The lifecycle CLV simulation underneath is the substrate; the regulatory packaging is the product. I lean into the high-risk AI classification rather than arguing around it — that is precisely where the value lives."*

If a sales meeting goes off-script, return to that sentence.

---

## Caveats — Read These Honestly

- **Cost-of-life sigmoid is the single biggest scientific risk.** ±15–20% uncertainty propagates through NPV. Statbel HBS upgrade is non-negotiable before serious institutional sales.
- **ScoreRescaleDivisor placeholder is the single biggest engineering risk.** Per-institution calibration is not optional once you have multiple banks.
- **No persistence layer is the single biggest sales-blocker right now.** Two weeks of engineering to fix.
- **The 8.5/10 review is a useful credibility signal, not validation.** It is *not* a substitute for back-test results.
- **Father's role and IP contamination is the single biggest legal risk in the entire plan.** Original Java code was written during 20-year ING Belgium employment; under Belgian labour law it is almost certainly ING's property regardless of whether the mortgage team adopted it. Father has refused to commercialise, refused to write to ING for clarification, and is unlikely to sign an IP assignment. The strategy doc previously assumed a clean assignment was achievable; **it is not**. Mandatory remediation: strangler-fig rebuild of the CLV scoring core from public academic literature before any commercial step (see §11). No incorporation, no customer contracts, no investor conversations until the rebuild lands. Expect this to add 2–4 weeks of focused work but to fully resolve the underlying risk.
- **The 17-year-old founder issue is a logistics problem, not just a marketing problem.** Advisory boards and "Columbia '30" headlines help with optics. They do not solve the underlying constraint: running European enterprise sales from New York during a Columbia courseload, in a US time zone six hours behind your customers. Fix is one of (a) Belgium-based co-founder or operating partner who can take EU-business-hour meetings, (b) compress active sales cycles into summer/winter break windows and run pilots/research the rest of the year, or (c) reduce courseload to 3 classes/semester for first two years. Pick one before August.
- **The Pearson r > 0.5 back-test target is an objective, not a guarantee.** A 200–500 sample of Belgian originations 2016–2019 may produce r = 0.3, in which case the plan needs a fork: either deeper data work (more samples, more years, better cost-of-life calibration first) or repositioning ICM as a research/decision-support tool rather than a predictive pricing model. Have this contingency drafted before sharing any preliminary results with prospects.
- **Advisory board cost is understated in §4.2.** €5–10k retainer + 0.25–0.5% equity at €0 ARR will not motivate retired CROs of meaningful banks. Realistic budget: €40–60k/year cash + 0.75–1.5% equity for a credible 3-person TAB. If that's not affordable in year 1, recruit one strong advisor at €20k + 0.5% rather than three weak ones at €5k each.
- **The age issue is real but not fatal.** Advisory board + parent co-signatory until 18 + clean Belgian BV solves 80% of it.
- **The TAM is a niche.** Plausibly €30–80M ARR market over a decade, not a billion-dollar one. €4–10M acquisition is the realistic-good outcome.
- **You should not raise VC in 2026.** Age-pattern-match issue is real, niche TAM does not justify VC-scale, dilution at €0 ARR is value-destructive. Bootstrap; consider Volta/BlackFin seed only post-back-test + first-logo.
- **Columbia is an asset, not a distraction — if you treat it that way.** Use the network. Use the legal clinic. Don't take 5 classes per semester while running European enterprise sales.
- **Don't underestimate the regulatory-asset framing.** Half your value to an acquirer is the AI-Act + GDPR Art 22 + EBA-LOM compliance scaffolding, not the model itself. Build the documentation as a product.
- **Forward-looking statements flagged:** All revenue/exit/probability ranges are estimates based on comparable transactions and subjective probability weights, not guarantees. The Pearson r > 0.5 target is the partnership's stated objective, not an empirical result. Earnix valuation references are from PitchBook/Calcalist coverage; current company-specific financials are not publicly disclosed.

---

## Addendum — Founder Notes (added 5 May 2026)

### The four-month window

Columbia enrolment is 28 August 2026. Useful working time before then is approximately 16 weeks. The §11.7 priority list fits this window only if executed sequentially without scope drift. Anything not on that list slides to year 1 at Columbia.

### The honest hierarchy of risks

Ordered from most-likely-to-kill-the-startup to least:

1. **IP contamination surfaces during diligence** — fully mitigated by the strangler-fig rebuild before incorporation.
2. **Time-zone and courseload conflict during active sales** — partially mitigated by sequencing pilots into summer/winter breaks; needs an EU-hours operator long-term.
3. **Back-test underperforms r > 0.5** — needs a contingency narrative ready (research-tool repositioning).
4. **AI Act compliance burden is heavier than expected** — manageable if treated as the product rather than a side-task.
5. **No second paying logo within 12 months of Hypotheekwinkel pilot** — triggers the open-source pivot.

### The fallback that is not actually a fallback

If commercialisation does not work — IP issues unresolvable, sales cycles too long, no traction by mid-2027 — open-sourcing the legitimate components of ICM under MIT or Apache 2.0 with proper academic-source citations is **a respectable outcome, not a consolation prize**. A well-architected, multi-country, multi-tenant banking simulator with proper tax engines, parameter calibration, and tests is a portfolio asset that:

- Demonstrates senior-engineer-level technical capability at age 18
- Provides a concrete reference for Columbia faculty, future employers, and future co-founders
- Removes the IP question entirely (no commercial exploitation = minimal ING incentive to act)
- Leaves the door open to commercialisation later via hosted version, enterprise support, premium country modules, or consulting

This is not Plan B. It is Plan A's natural extension if the commercial path is blocked.

### The personal note

The founder's father is conservative, opposed to commercialisation, and unwilling to engage with the IP question. This is a real constraint and likely will not change. Strategy must be built around it, not against it. The strangler-fig rebuild is the strategic response: it removes the dependency on the father's cooperation entirely. After the rebuild, the founder no longer needs anything from him.

The founder is 17, has a four-month runway before Columbia, no clients, no revenue, and has been told repeatedly by the closest person to the situation that this won't work. The right response to that is neither to give up nor to barrel forward ignoring constraints. It is to sequence the work: rebuild → pilot → incorporate → first paying logo → year 1 at Columbia → second logo → back-test results → strategic conversations. Every step is small enough to be reversible. The cumulative direction is decisive.

Get to bed. Tomorrow start with the walkthrough prompt in a fresh chat.

---

## Changelog

**5 May 2026 — Major revision.** Added TL;DR points 4 (regulatory-asset framing as central reframe) and 5 (IP contamination remediation). Replaced §4.2 positioning recommendation with realistic narrative given father's refusal. Replaced single-line father caveat with full risk treatment. Added new caveats for 17-year-old logistics, back-test contingency, advisory-board cost realism. Added §11 (Regulatory-Asset Reframe) covering buyer's mental model, what compliance packaging actually contains, why price bands make sense, AI Act framing, strangler-fig rebuild execution plan, four-month priority list, and one-line pitch. Added Addendum (founder notes, risk hierarchy, fallback framing, personal note).