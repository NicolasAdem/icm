# Belgian retail bank ICM: seven parameters validated against primary sources

**Three of the model's nine placeholder values are well-calibrated; four require material correction, and two contain errors large enough to distort simulation outputs.** The FTP at 2% understates the bank's cost of funds by 75–100 basis points for the 2024–2025 window. The cost-of-living parameters understate Belgian minimums by 25–400%, and the savings account fee of €120/year has no basis in Belgian market reality. The discount rate (10%) and credit card fee (€30/year) are validated. Below, each parameter receives full sourcing, a confidence rating, and a comparison verdict.

---

## Parameter 1 — Funds Transfer Price (TransferRatePerYear)

### Current model value: 2.00% flat across all products

### Recommended value for 2024–2025: 2.75–3.00% (single flat rate for the combined period); ideally 3.50% for 2024 and 2.25% for 2025 if time-varying

The ECB deposit facility rate (DFR) — the natural anchor for any eurozone bank's FTP — stood at **4.00% through June 2024** and was then cut eight consecutive times to reach 2.00% by June 2025, where it has since remained. The time-weighted average DFR was approximately **3.73% for calendar 2024** and **2.25% for calendar 2025**, yielding a two-year combined average near **3.00%**. Standard FTP methodology pegs the transfer price to the DFR (or the €STR/OIS curve) because it represents the opportunity cost of funds — every euro a bank holds can be placed at the ECB at the DFR overnight.

Belgian bank-specific data reinforces this calibration. The NBB Financial Stability Report 2024 documents that net interest income peaked in H2 2023 as banks earned wide spreads between the high DFR and slow-to-reprice deposits. Belgian bank lending rates averaged **3.52%** in early 2026, while the composite deposit rate hovered near **1.0–1.5%**, implying a net interest margin of approximately 2.0–2.5% — consistent with an FTP anchored well above 2%.

A flat 2% FTP was approximately correct only after June 2025. For the 2024–2025 simulation window, it materially understates the bank's internal cost of funds.

### Primary source
ECB, "Key ECB Interest Rates," continuously updated, https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html

### Secondary sources
- NBB, "Financial Stability Report 2024," https://www.nbb.be/doc/ts/publications/fsr/fsr_2024_report.pdf
- Febelfin, "Annual Report 2024," https://febelfin.be/media/pages/publicaties/2025/jaarverslag-febelfin-2024/62bffbd535-1744723282/jaarverslag_2024_en-def.pdf
- BIS FSI Paper No. 10, "Liquidity transfer pricing: a guide to better practice," https://www.bis.org/fsi/fsipapers10.pdf
- ECB Economic Bulletin Issue 4/2025, https://www.ecb.europa.eu/press/economic-bulletin/html/eb202504.en.html

### Confidence: HIGH
The ECB deposit facility rate is an observed, publicly reported rate. Belgian bank NIMs and funding cost data from the NBB confirm the anchor. FTP methodology is well-established in banking literature.

### Comparison and verdict
The current 2% is **too low by approximately 75–100 bps** for the full 2024–2025 period. It is roughly half the appropriate level for 2024 specifically. Recommend replacing with a time-varying rate tracking the DFR, or a single value of **2.75–3.00%** if a flat rate is required.

### Belgian-specific caveats
Belgian banks were notably slow to pass ECB rate hikes through to depositors — Febelfin and the NBB both document a delayed transmission relative to Dutch peers. This means actual deposit costs lagged the DFR, but FTP should reflect opportunity cost (DFR), not blended deposit cost. The September 2023 State note episode (€22 billion outflow from bank deposits) demonstrated that Belgian deposit bases can be volatile, supporting FTP calibration at or near the DFR.

---

## Parameter 2 — Client deposit and investment rates

### Current model values: Savings 1.00%, Current account 0.50%, Investment 2.00%

### Recommended values for 2024–2025

| Product | Recommended rate | Model value | Verdict |
|---|---|---|---|
| Current account | **0.00%** | 0.50% | Too high |
| Regulated savings | **0.80–1.20%** | 1.00% | Reasonable |
| Investment (bank revenue on AUM) | **1.00–1.50%** | 2.00% | Somewhat high |

**Current accounts** in Belgium pay zero interest. No major Belgian bank remunerates sight deposits. As Trends/Knack reported: "Geen enkele zichtrekening brengt rente op" (no current account earns interest). The model's 0.50% has no empirical basis and should be set to **0.00%**.

**Regulated savings accounts** (spaarboekje) carry a unique Belgian legal structure requiring a base rate plus a fidelity premium on amounts held for 12 consecutive months. The legal minimum total is 0.11%. In 2024, the big four banks offered **0.50–1.10%** on classic no-conditions savings, with higher-tier accounts (requiring deposit limits or loyalty) reaching **1.50–2.55%**. Challenger banks offered up to **2.85%** with conditions. Given that the vast majority of Belgium's ~€270 billion in regulated savings sits at major banks in standard products, a weighted market average of **0.80–1.20%** is realistic. The model's 1.00% sits squarely in this range.

**Investment products**: Belgian bank-distributed retail funds carry an average TER of approximately **1.4%** per year (FSMA 2024 data), with entry fees averaging **2.1%**. The distributing bank typically retains **40–60% of the ongoing TER** as retrocession/trailer fees (approximately 0.55–0.85% per year), plus entry fees amortized over average holding periods. Total annual bank revenue per euro of investment AUM is estimated at **1.0–1.5%**. If the model's 2% represents total client cost, it is close to reality; if it represents bank-retained revenue, it is **30–50% too high**.

### Primary source
NBB/ECB MFI Interest Rate Statistics for Belgium; Curvo.eu savings comparison, March 2026, https://curvo.eu/article/best-savings-account-belgium

### Secondary sources
- FSMA, cited by Fire Belgium, "2024 FSMA Report on Fund Costs," https://firebelgium.com
- NIBC Belgium, "Regulated Savings Account Rates," https://nibc.be
- VRT NWS, multiple rate comparison articles (2023–2024)
- Sia Partners, "Evolution of Interest Rates for Banks in Belgium and Netherlands," https://www.sia-partners.com/en/insights/publications/evolution-interest-rates-banks-belgium-and-netherlands

### Confidence: HIGH (savings), HIGH (current account), MEDIUM (investment)
Savings and current account rates are publicly posted by all banks and reported in ECB statistics. Investment revenue is estimated from TER data and retrocession ranges, which are less precisely known due to commercial confidentiality.

### Comparison and verdict
Current account rate is **too high** (should be 0%). Savings rate is **reasonable**. Investment rate is **somewhat high** if representing bank revenue — recommend reducing to **1.0–1.50%**.

### Belgian-specific caveats
Belgium's regulated savings account regime is unique in Europe: the tax-exempt threshold (first €1,020 of interest in 2024) creates powerful incentives for households to hold savings in this specific product. The fidelity premium structure means effective yields depend on holding behaviour. The 15% withholding tax on regulated savings (vs. 30% on other investment income) further distorts allocation decisions toward the spaarboekje.

---

## Parameter 3 — Belgian household financial asset allocation by age

### Current model values: FractionCurrent = 20%, FractionSavings declining from ~58% to ~42% with age, FractionInvestment rising from ~22% to ~38% with age

### Recommended values for 2024–2025

| Age group | Current account | Savings | Investment |
|---|---|---|---|
| Under 35 | 15–18% | 55–65% | 10–20% |
| 35–44 | 13–17% | 48–55% | 25–35% |
| 45–54 | 12–16% | 42–50% | 30–38% |
| 55–64 | 12–15% | 38–45% | 35–42% |
| 65+ | 12–15% | 38–45% | 35–45% |

The model's directional structure — savings declining and investment rising with age — is **strongly confirmed** by Belgian data. The FSMA Retail Investor Survey 2024 found that only **37% of Belgians aged 16–80 qualify as "investors"** (holding products beyond savings/term accounts). Investment participation is heavily concentrated in wealthier and older households: the average stock investor is in their 50s, the average bond investor in their 60s, while younger Belgians (<35) overwhelmingly concentrate in deposits.

At the aggregate level, NBB data shows Belgian household financial assets of approximately **€1,600 billion** at end-2024. Of the liquid portion (excluding illiquid equity and insurance), approximately **15% sits in current accounts, 35% in savings/term deposits, and 45% in investment products** (funds, shares, bonds). However, this aggregate is skewed by wealthy households. For the **median Belgian household**, the HFCS Wave 4 (2021) shows that financial portfolios are **dominated by deposits**, with very limited investment product ownership outside the top wealth quintile.

The model's current account share of **20% is slightly high** — Belgian data suggests 12–18% of liquid financial assets. The savings allocation is **broadly reasonable** for the median-to-above-median household, though at the higher end of the range. The investment allocation's age gradient is **directionally correct** but may overstate young households' investment participation.

### Primary source
FSMA, "Retail Investor Survey 2024," published May 2025, https://www.fsma.be/en/news/fsma-publishes-retail-investor-survey

### Secondary sources
- NBB, "Household Financial Assets Communication (2024 data)," https://www.nbb.be/en/media/17931
- De Sola Perea & Van Belle, "Early results of the fourth wave of the Belgian HFCS," NBB Economic Review, June 2022, https://www.nbb.be/en/articles/early-results-fourth-wave-belgian-household-finance-and-consumption-survey
- De Mulder et al., "Household wealth and wealth inequality in Belgium and the euro area," NBB Economic Review 2024 No. 11, https://www.nbb.be/doc/ts/publications/economicreview/2024/ecorevi2024_h11.pdf
- ECB HFCS Statistical Tables Wave 2021, July 2023, https://www.ecb.europa.eu/home/pdf/research/hfcn/HFCS_Statistical_Tables_Wave_2021_July2023.pdf

### Confidence: MEDIUM
No public source provides a direct current/savings/investment breakdown by age group for Belgian households. The age patterns are inferred from HFCS participation rates, FSMA investor survey data, and ECB Distributional Wealth Accounts data. HFCS Wave 5 (collected 2023, expected autumn 2025) will improve precision.

### Comparison and verdict
The model's structure is **directionally correct and broadly reasonable**. Current account share is slightly high (recommend **15%** instead of 20%). The savings-to-investment age gradient is confirmed. Consider reducing young-household investment allocation to **15%** (from 22%) to reflect the FSMA finding that the vast majority of under-35s are non-investors.

### Belgian-specific caveats
Belgium has **exceptionally high savings account penetration** (>95% of households) driven by the unique tax-exempt spaarboekje. The 2023 State note episode — when €22 billion flowed from savings accounts into a government bond — illustrated both the massive liquidity pool and households' sensitivity to rate differentials. Belgian households also hold a disproportionately large share of wealth in life insurance products (Branch 21/23), representing ~20% of total financial assets, which the current model does not appear to capture.

---

## Parameter 4 — Monthly cost of living

### Current model values: CostToLiveInMonthMinimum = €1,050/month (single adult); CostToLiveInMonthMinimumPerDependantPerson = €120/month

### Recommended values for 2024–2025: Single adult: €1,450/month; Per dependent child: €450/month

Both model values are **materially too low** when compared against every authoritative Belgian benchmark.

**For a single adult**, the model's €1,050 falls below the **leefloon** (Belgium's legal social assistance minimum), which stood at **€1,314/month** for a single person in February 2025. The CEBUD reference budgets (Thomas More University College) — Belgium's gold standard for minimum adequate living costs — set the figure at **€1,594/month** for a single working-age woman in private rental accommodation in Flanders. The Statbel at-risk-of-poverty threshold was **€1,522/month** for a single person in 2024. The model's €1,050 represents only **66–80%** of these benchmarks.

**For a dependent child**, the model's €120/month is below even the government child benefit transfer itself (**€185/month** in Flanders), which is merely a partial subsidy toward actual costs. The CEBUD reference budget implies an incremental child cost of **€597/month**. The AROP equivalence scale (0.3 per child under 14 × €1,565 single-person threshold) yields **€470/month**. The leefloon differential between a single person and a person with family dependents is **€462/month**. The model's €120 is approximately **4× too low**.

### Primary source
CEBUD (Thomas More University College), "Referentiebudgetten – Totaalbedragen," 2025 Q1, https://www.referentiebudget.be/totaalbedragen

### Secondary sources
- VVSG/POD Maatschappelijke Integratie, "Leefloon bedragen," February 2025, https://www.vvsg.be/kennis/databank/leefloon
- Statbel, "Risk of poverty or social exclusion," 2024–2025, https://statbel.fgov.be/en/themes/households/poverty-and-living-conditions/risk-poverty-or-social-exclusion
- Groeipakket.be (Flemish child benefit), https://www.groeipakket.be/en/benefits-Groeipakket/basic-amount
- Statbel, "Household Budget Survey," https://statbel.fgov.be/en/themes/households/household-budget-survey-hbs

### Confidence: HIGH
The leefloon is a legislated amount published by the Belgian federal government. CEBUD reference budgets are peer-reviewed and updated quarterly. The poverty threshold is computed from EU-SILC microdata by Statbel. All three sources converge.

### Comparison and verdict
Single adult minimum: **€1,050 is too low by 25–50%**. It falls below the legal social assistance floor. Recommend **€1,450** (midpoint between leefloon and CEBUD).

Per dependent child: **€120 is too low by approximately 275–400%**. It is lower than the government child benefit alone. Recommend **€450** (aligned with AROP/leefloon equivalence increments).

### Belgian-specific caveats
Belgium's automatic wage indexation system means living costs rise faster than in most EU countries during inflationary periods. Housing costs vary significantly between Brussels (~34.6% of household budget), Flanders (~30%), and Wallonia. The CEBUD figures assume private rental — social housing would reduce costs by roughly one-third, but social housing access is limited (long waiting lists). Belgium's child benefit system (Groeipakket in Flanders, Famiris in Brussels, AVIQ in Wallonia) offsets child costs partially but does not cover the full incremental expense.

---

## Parameter 5 — Belgian retail bank product fees

### Current model values: Current account €30/yr, Savings €120/yr, Investment €500/yr, Credit card €30/yr

### Recommended values for 2024–2025

| Product | Model value | Recommended | Verdict |
|---|---|---|---|
| Current account | €30/yr | **€30/yr** | ✅ Validated |
| Savings account | €120/yr | **€0/yr** | ❌ Replace — no basis |
| Investment account | €500/yr | **€50/yr** (custody only) | ⚠️ Too high |
| Credit card | €30/yr | **€25–30/yr** | ✅ Validated |

**Current accounts**: A KPMG/Febelfin study (2024) confirmed that Belgian digital banking is among Europe's cheapest. Digital-only accounts range from **€0–23/year**; standard bank packages at BNP Paribas Fortis, KBC, and Belfius range from **€24–60/year**. The model's €30 sits squarely at the midpoint for a standard current account package.

**Savings accounts**: This is the model's most clearly erroneous fee parameter. Belgian regulated savings accounts are **overwhelmingly free**. BNP Paribas Fortis, KBC, Hello bank!, MeDirect, and N26 all explicitly state their savings accounts carry no charges. The only identified exception is Beobank at **€15/year**. There is no standard Belgian bank that charges anything close to €120/year for a savings account.

**Investment/custody accounts**: KBC explicitly charges **no custody fees** on its securities accounts. BNP Paribas Fortis charges no custody fees on in-house fund products. Online brokers (Bolero, DEGIRO, Keytrade) similarly charge zero custody fees. For a self-directed retail investor, annual account costs are typically **€0–50/year** in custody charges, with additional transaction fees per trade. The €500 figure would only be plausible for discretionary portfolio management on a ~€50,000 portfolio at approximately 1% annual management fee — a very different product from a standard custody account.

**Credit cards**: Belgian bank credit card fees range from **€0** (included in premium account packages at Keytrade, Argenta) to **€50+** (Gold cards). Standard Visa/Mastercard cards at ING (€25), Belfius (€12), and KBC (free with Plus Account) average around **€15–30/year**, validating the model.

### Primary source
KPMG/Febelfin, "Belgian Banks Are Most Cost-Effective," January 2024, https://kpmg.com/be/en/home/insights/2024/01/ba-belgian-banks-are-most-cost-effective.html

### Secondary sources
- Wikifin.be (FSMA), comparison tool for current accounts, https://www.wikifin.be/nl/budget-betalen-lenen-en-verzekeren/vergelijkingstool-zichtrekeningen
- Switchr.be, "Bank Fees Belgium Guide," https://switchr.be/en/guides/finance/bank-fees/
- KBC Brussels, securities custody account page, https://www.kbcbrussels.be/retail/en/products/investing/custody-accounts.html
- BNP Paribas Fortis, savings account comparison, https://www.bnpparibasfortis.be/en/public/individuals/save-and-invest/savings-account-comparison
- Moneysaver.be, credit card comparison, https://www.moneysaver.be/cards.html

### Confidence: HIGH
Bank tariff sheets are publicly available and verified across multiple comparison platforms (wikifin.be, switchr.be, test-aankoop). The savings account fee error is unambiguous.

### Comparison and verdict
Current account and credit card: **validated**. Savings account fee: **should be €0** (currently overstated by €120). Investment account fee: **should be €50** for custody (currently overstated by ~€450 if intended as an account fee; if intended to capture total investment costs including embedded fund fees on a portfolio, a different modelling approach is needed).

### Belgian-specific caveats
Belgium has a legal "basic banking service" (basisbankdienst) that caps current account fees for eligible consumers. The market is also unusually competitive on digital account pricing — Belgium ranks among Europe's cheapest for digital banking (KPMG/Febelfin 2024). The zero-cost savings account norm is partly explained by the banks' use of savings deposits as cheap funding (remunerated well below the DFR), making the account itself a profit centre that needs no fee revenue.

---

## Parameter 6 — Discount rate / bank hurdle rate

### Current model value: 10.00%

### Recommended value for 2024–2025: 10.00% (range: 9.5–11.0%)

The 10% hurdle rate is **well-calibrated and defensible**. Multiple methodologies converge on this estimate.

**Actual Belgian bank ROEs** in 2023–2024 were historically elevated: KBC achieved **13.7%** (2024), Belfius reached **~16.8%** (H1 2024), and ING Belgium posted a record **15.0%** (2023). The six largest Belgian banks averaged **12% ROE** on collective net profit of ~€9 billion in 2024 (KPMG). However, these ROEs reflect cyclically elevated net interest income from the rate hiking cycle. The NBB explicitly warns that "various factors could weigh on the historically high profitability in the years ahead."

**CAPM estimates** for a Belgian retail bank yield approximately **8.9–10.5%**: risk-free rate of 2.8–3.0% (Belgian 10-year OLO) plus an equity risk premium of 5.0–5.5% (PwC Belgium uses 5.5%) multiplied by a bank beta of 1.0–1.3. The **EBA Risk Assessment Report (November 2024)** found that approximately **60% of EU/EEA banks estimate their cost of equity exceeds 10%**, with the modal range at 10–12%. The S&P Global analysis (March 2024) estimated European domestic commercial bank cost of equity at **6.2–12.3%**, with 10% as a central estimate.

The distinction between actual ROE (currently ~12%) and required return (~10%) matters: actual Belgian bank ROEs will likely mean-revert downward as NIMs compress. A through-the-cycle hurdle rate of 10% appropriately captures this normalisation.

### Primary source
EBA, "Risk Assessment Report," November 2024, https://www.eba.europa.eu/publications-and-media/publications/risk-assessment-report-november-2024

### Secondary sources
- KPMG Advisory, "State of the Belgian Banks," June 2025, https://financialforum.be/en/bfw-digitaal/state-of-the-belgian-banks
- PwC Belgium, "eValuation Data — Cost of Capital Parameters," https://evaluation-data.pwc.be/documentation/
- S&P Global Ratings, "European Banks: Earnings Top Equity Costs — For Now," March 2024, https://www.spglobal.com/ratings/en/research/articles/240319-your-three-minutes-in-banking-european-banks-earnings-top-equity-costs-for-now-13041748
- EBF, "Banking in Europe: Facts & Figures 2024," https://www.ebf.eu/wp-content/uploads/2025/05/EBF-Banking-in-Europe-Facts-Figures-2024-2023-banking-statistics-December-2024.pdf

### Confidence: HIGH
Multiple independent methodologies (CAPM, EBA survey, market-implied P/BV analysis, actual ROE data) converge on 10% ± 1%. The estimate is robust across reasonable parameter variations.

### Comparison and verdict
The model's 10% is **validated and should be kept**. It sits at the lower bound of the EBA's modal range (10–12%) — appropriate for a retail bank with a stable deposit franchise and low-risk mortgage book.

### Belgian-specific caveats
Febelfin highlights that Belgian banks face an "unprecedented" tax burden compared to European peers, which depresses post-tax ROE. The Belgian banking sector's average ROE of **10.5%** (end-2023 per EBF) was below the EU average, partly reflecting this tax pressure. A 10% hurdle rate is therefore slightly more demanding for a Belgian bank than for an average European bank with the same pre-tax profitability.

---

## Parameter 7 — Risk-weighted equity for Belgian residential mortgages

### Current model value: Not explicitly stated in the placeholder list (this parameter provides the capital cost input for the mortgage module)

### Recommended value for 2024–2025: ~1.7% of mortgage notional (for IRB banks); ~3.7% for SA banks

The effective equity requirement per euro of Belgian residential mortgage is the product of two factors: the **RWA density** (risk weight × exposure) and the **total CET1 requirement** (regulatory minimum + all buffers).

**Belgian IRB mortgage risk weights are among Europe's lowest** at approximately **9.6–10%**, versus an EU average of 17% (EBA, Q4 2024). This reflects Belgium's historically benign housing market with no major crisis or price collapse. The ESRB documented the 9.6% figure in its 2017 opinion on Belgian macroprudential measures, and the 2020 notification confirmed 9.8%.

To compensate, the **NBB has imposed macroprudential overlays since 2013**. The current measure (from May 2022) is a **sectoral systemic risk buffer (SyRB) of 6%** of mortgage RWA, applied to nine IRB institutions. This was reduced from 9% in April 2024. The NBB also activated a **countercyclical capital buffer (CCyB) of 1.0%** from October 2024.

The full CET1 capital stack for a major Belgian bank (e.g., KBC: total requirement **10.88%**; Belfius: **~10.94%**) comprises Pillar 1 (4.50%), P2R (~1.1%), Capital Conservation Buffer (2.50%), O-SII buffer (1.50%), and CCyB (1.0%). Adding the 6% SyRB on mortgage RWA yields a total capital rate on mortgage exposures of approximately **16.6% of RWA**.

The resulting effective capital charges are:

| Approach | RWA density | Capital rate | Equity per €1 mortgage |
|---|---|---|---|
| **IRB (2024–2025)** | ~10% | ~16.6% | **~1.66%** |
| **Standardised (CRR2)** | 35% | ~10.6% | **~3.71%** |
| **IRB (post-July 2026, SyRB abolished)** | ~10% | ~10.85% | **~1.09%** |

The CRR3 output floor (50% of SA RWA in 2025, rising to 72.5% by 2030) is the critical future constraint. Once fully phased in, it could approximately double effective IRB mortgage capital charges to 17–23% RWA density.

### Primary source
ESRB, "Opinion on Belgian macroprudential measure — Article 458 CRR," June 2017, https://www.esrb.europa.eu/pub/pdf/other/170629_ESRB-Opinion-on-Belgian-measure_report.en.pdf

### Secondary sources
- NBB, "National Bank adjusts macroprudential capital requirements," March 2024, https://www.nbb.be/en/news-events/national-bank-adjusts-macroprudential-capital-requirements
- KBC Group, "SREP 2024 Capital Requirements Disclosure," December 2024, https://www.globenewswire.com/news-release/2024/12/13/2996966/0/en/KBC-Group-KBC-s-capital-remains-well-above-the-minimum-capital-requirements.html
- Moody's, "Credit Opinion: Belfius Bank," June 2025, https://www.belfius.be/about-us/dam/corporate/investors/ratios-en-rapporten/rating-reports/en/recent/Moody's%20Credit%20Opinion.pdf
- NBB, "Countercyclical capital buffer," https://www.nbb.be/en/financial-oversight/macroprudential-supervision/macroprudential-instruments/countercyclical-buffer
- EBA, "Capital and RWA analysis," https://www.eba.europa.eu/publications-and-media/publications/capital-and-risk-weighted-assets-1

### Confidence: HIGH (IRB RWA density and buffer stack); MEDIUM (post-2026 output floor impact)
The IRB risk weight (~10%), the SyRB (6%), and bank-specific SREP requirements are all publicly disclosed. The output floor's precise impact on individual bank mortgage portfolios depends on the full portfolio composition and is therefore less certain.

### Comparison and verdict
For a major Belgian IRB bank in 2024–2025, the model should use **~1.7% of notional** as the equity tied up per euro of mortgage. For smaller SA banks, **~3.7%** applies. Note the planned abolition of the SyRB in July 2026, which will reduce the IRB charge to ~1.1% — partially offset by the rising CRR3 output floor in subsequent years.

### Belgian-specific caveats
Belgium's ~10% mortgage IRB risk weight is roughly **40% below the EU average** — a persistent outlier that has drawn macroprudential intervention from the NBB since 2013. Belgian house prices have never experienced a major correction, which keeps IRB models (calibrated on historical loss data) producing exceptionally low PDs and LGDs. The NBB's supervisory expectations on lending standards (LTV limits, DSTI caps) introduced in January 2020 serve as a complementary backstop. Major Belgian banks maintain substantial capital headroom: KBC holds 15.2% CET1 versus a 10.88% requirement, and Belfius holds ~446 bps above its SREP requirement.

---

## Conclusion: what needs to change

The research reveals a clear hierarchy of parameter accuracy. The **discount rate (10%)** is the model's best-calibrated input — confirmed by CAPM, EBA surveys, and market data. The **current account fee (€30/yr)** and **credit card fee (€30/yr)** are validated. The **savings rate (1%)** is reasonable as a weighted market average.

Four parameters require correction, two of them urgently. The **FTP** should increase to **2.75–3.00%** for the simulation period (or be made time-varying), as the current 2% understates funding costs by roughly one-third. The **current account client rate** should drop from 0.50% to **0.00%** — Belgian current accounts simply do not pay interest. Most critically, the **cost-of-living parameters** need substantial revision: the single-adult minimum should rise approximately **38%** to €1,450/month, and the per-child increment needs to increase roughly **275%** to €450/month. The €120/month child cost, which is lower than the government child benefit transfer itself, would produce unrealistic disposable surplus calculations throughout the simulation. Finally, the **savings account fee** of €120/year should be eliminated entirely — Belgian regulated savings accounts are free at virtually every bank.