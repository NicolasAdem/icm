# ICM Raichu Release — Prompt Library

**Version:** 1.0 · March 2026  
**Purpose:** Ready-to-paste prompts for a new Claude chat session to generate each per-country deliverable needed for the Raichu international release.  
**Usage:** Open a fresh chat, paste the relevant prompt in full, attach the referenced files, and let Claude work. Each prompt is self-contained and produces a single deliverable.

---

## How the Raichu release works

Belgium (Pikachu) is the reference implementation. Every new country needs five things:

| # | Deliverable | Belgian reference file | Approx. effort |
|---|---|---|---|
| 1 | Tax engine | `tax_engine_be.py` | 1 chat session |
| 2 | Profession income curves | `ICM_Professions_BE.json` | 1 chat session |
| 3 | Country parameters | `parameters.json` (scalar section) | 30 min manual |
| 4 | Data partner research | — | 1 deep research session |
| 5 | Outreach strategy | — | 1 strategy session |

Phase 1 countries: **Netherlands (NL) · Germany (DE) · France (FR) · Luxembourg (LU)**

---

## Prompt 1 — Tax Engine for Country X

**Attach to chat:** `tax_engine_be.py` · `test_tax_engine_be.py`

```
I am building an international expansion of the ICM (Intertemporal Capital Model), 
a month-by-month lifecycle financial simulator used by retail banks to compute a 
client's lifetime NPV. The Belgian tax engine is attached as tax_engine_be.py. 
The test suite for the Belgian engine is attached as test_tax_engine_be.py.

I need you to build tax_engine_[XX].py for [COUNTRY NAME] ([XX] = ISO country code), 
following the Belgian engine exactly in structure and public interface.

The public interface must be identical:
    compute_net_monthly(gross_monthly, income_type, fraction_of_time) -> float
    breakdown(gross_monthly, income_type) -> dict
    _apply_pit_brackets(net_taxable_annual) -> float  (internal)

Requirements:
1. Use [YEAR] tax parameters from the official [COUNTRY] tax authority ([AUTHORITY NAME]).
   Cite every constant with its source.
2. Support the same three income types: EmployeeSalary, CivilServant, SelfEmployedIncome.
   Map these to the equivalent [COUNTRY] employment classifications and apply the correct
   social security / income tax rules for each.
3. The net income floor (35% of gross in Belgium) should reflect the [COUNTRY] equivalent
   minimum wage protection — recalibrate this floor accordingly.
4. Include a breakdown() function identical in structure to the Belgian one, with keys
   appropriate to [COUNTRY]'s system (e.g. rename "nsso" to the correct local term).
5. After writing the engine, write a full test suite test_tax_engine_[XX].py that:
   - Tests each PIT bracket boundary exactly (like test_at_first_bracket_boundary in BE)
   - Tests spanning two and all brackets
   - Provides golden values verified against official [COUNTRY] tax calculator examples
     for at least EUR 2,000 / EUR 3,500 / EUR 5,000 / EUR 8,000 gross monthly
   - Tests all three income types with at least one golden value each
6. Add a changelog docstring documenting the tax year and all key constants used.

Study the Belgian engine carefully before writing. The architecture (bracket loop, 
social contribution tiers, professional deduction, personal allowance, floor clamping) 
should be replicated structurally even where [COUNTRY]'s system uses different names 
or rates. Do not simplify or approximate — every constant must be sourced and exact.
Make sure the size of your files matches more or less the size of the Belgian examples.
```

---

## Prompt 2 — Profession Income Curves for Country X

**Attach to chat:** `ICM_Professions_BE.json` (first 200 lines to show structure) · `data/Belgian_Profession_Income_Curves.md`

```
I am building the ICM (Intertemporal Capital Model), a lifecycle financial simulator 
for retail banks. For Belgium we have ICM_Professions_BE.json — a dataset of 54 
professions with empirically grounded age-indexed income curves. The structure is 
attached (first 200 lines).

I need ICM_Professions_[XX].json for [COUNTRY NAME], following the exact same JSON 
schema.

Schema requirements (must match exactly):
- Top-level keys: $schema, metadata, belgian_parameters → replace with [XX]_parameters, 
  curve_archetypes, professions
- Each profession entry must have: id, name, name_[local language code], sector, 
  isco_08, employment_type, age_of_start, age_of_retirement, career_span_years, 
  income_at_start, income_at_peak, age_at_peak, income_at_retirement, 
  income_when_retired, income_growth_per_year, average_gross_monthly, 
  total_growth_percent, income_curve (with archetype, anchor_points, fitted_curve), 
  data_source, confidence, notes, group_insurance_employer_fraction
- income_curve must contain anchor_points: 8-11 age/gross_monthly pairs covering 
  the full career span
- fitted_curve must specify the archetype formula, parameters, and fit quality metadata
- For step_function careers, use the exact breakpoint table as the primary representation.
  In that case, include `r_squared: 1.0` and `piecewise_r_squared: 1.0`, and keep any
  smooth approximation score separately as `logarithmic_r_squared`
- All incomes in EUR gross monthly (before income tax, after employer social security)
- employment_type must be one of: EMPLOYEESALARY, CIVILSERVANT, SELFEMPLOYEDINCOME

Core curve archetypes to use:
- logarithmic: for skill-based roles with natural ceiling (nurses, developers, tradespeople)
- concave_growth: for white-collar continuous advancement (engineers, analysts)
- gamma_lognormal: for self-employed reputation-building (doctors, lawyers, architects)
- near_linear: for roles with steady barema-style progression (admin, retail)
- hump_shaped: for physically demanding roles that peak early (construction, sport)
- step_function: for civil servant barema systems with defined seniority steps

Country-specific extensions are allowed where the source material clearly supports them
and they are already used in production datasets (for example `s_curve`, `sigmoid`,
`flat`, or `logarithmic_saturation`). If you use an extension, keep the same JSON shape
and include a standard `r_squared` field whenever possible.

Country-specific requirements for [COUNTRY]:
1. Use [YEAR] data from: [list official sources — e.g. statistics bureau, sector surveys,
   government salary scales, wage indicator data]
2. Cover the same sectors as Belgium: Healthcare, Education, Technology, Finance/Legal,
   Construction/Trade, Manufacturing/Logistics, Civil Service/Emergency, 
   Hospitality/Retail, Creative/Management, Self-employed
3. Include at least 50 professions. Aim for 54+ to match Belgium.
4. The [XX]_parameters block must include: indexation mechanism, retirement ages by 
   employment type, minimum wage, income multipliers (annual from monthly), and 
   any regional wage variation (e.g. city vs rural).
5. Every income figure must be sourced. List all data sources in the metadata block.
6. group_insurance_employer_fraction: use 0.0 for self-employed, sector-appropriate 
   fractions (0.02-0.05) for employees where group insurance is common in [COUNTRY].

The output should be production-ready — the same quality and depth as the Belgian file.
Cite every data source. Flag any profession where data is estimated rather than sourced
with confidence: "medium" or "low".
```

---

## Prompt 3 — Data Partner Deep Research for Country X

**Attach to chat:** nothing (pure research)

```
I need deep research on obtaining historical mortgage origination data in [COUNTRY] 
for model back-testing. Context: ICM is a lifecycle financial simulator that computes 
a bank's lifetime NPV for a mortgage client. To achieve "validated model" status, we 
need to run ICM on 200-500 historical mortgage clients from [COUNTRY], originations 
from 2016-2019, and demonstrate Pearson r > 0.5 between ICM's predicted CLV score 
and the bank's actual realised revenue from those clients over the following 5 years.

Research the following exhaustively:

1. REGULATORY LANDSCAPE
   - What data protection laws govern sharing of historical mortgage client data in 
     [COUNTRY]? (GDPR applies everywhere in EU, but what are the national specifics?)
   - What anonymisation standards are required for research use?
   - Are there sandbox/research data programmes run by [COUNTRY]'s financial regulator?
   - Name the regulator and any relevant programmes.

2. POTENTIAL DATA PARTNERS — rank by accessibility
   a. Major retail banks in [COUNTRY] with significant mortgage books (name them all)
   b. Government or central bank data programmes with mortgage data
   c. Academic institutions with banking data access (name universities with finance 
      departments that have done empirical banking research in [COUNTRY])
   d. FinTech/data brokers operating in [COUNTRY] with credit data
   e. Industry associations that might facilitate anonymised data sharing

3. CONTACT STRATEGY for each top-3 partner
   - Who specifically to contact (job title, not name — e.g. "Head of Model Risk", 
     "Chief Analytics Officer", "Director of Quantitative Research")
   - Which department/division they sit in
   - Typical procurement/partnership route at that type of institution
   - What value proposition resonates with that contact
   - Estimated timeline from first contact to data access

4. NEGOTIATION AND PRICING
   - What do data partnerships of this type typically cost in [COUNTRY]?
   - What does the data partner typically want in return (co-authorship? revenue share? 
     first-mover licensing rights?)
   - What is a reasonable data sharing agreement structure?
   - Are there template agreements or precedents in the [COUNTRY] market?

5. REALISTIC TIMELINE
   - Best case: how fast can we have data in hand?
   - Realistic case: what are the typical delays?
   - What can we do in parallel while the data negotiation proceeds?

6. RISK FACTORS
   - What could block this entirely?
   - What are the fallback options if the primary partners decline?

Be specific. Name institutions. Name regulators. Cite market precedents where they exist.
This research will directly inform our outreach strategy and pitch.
```

---

## Prompt 4 — Commercial Outreach Strategy

**Attach to chat:** `ICM_Branding_Guidelines.md` · `README.md`

```
I am preparing to commercialise the ICM (Intertemporal Capital Model) — a 
month-by-month lifecycle financial simulator that computes a retail bank's lifetime 
NPV for any mortgage client. The technical documentation and branding guidelines are 
attached.

Current state:
- Python/Flask REST API, fully tested (105 tests passing)
- Belgian market only (2025 tax engine, 54 profession income curves)
- Score: 8.2/10 independent technical review
- Not yet back-tested against historical outcomes (back-test in progress)
- Valuation: EUR 250K–600K outright / EUR 60K–150K annual licence

Target buyers: retail banks, mortgage lenders, credit unions in Belgium first, 
then Netherlands, Germany, France.

I need a complete outreach strategy covering:

1. TARGET ACCOUNT LIST
   - Name the 15 most relevant Belgian financial institutions to approach first
   - Rank them by: likelihood of engagement, size of mortgage book, innovation appetite
   - For each: name the right contact title, the right entry point (cold email? 
     conference? LinkedIn? referral?), and the right framing

2. EMAIL TEMPLATES (write these in full, ready to send)
   - Cold outreach email to a Chief Analytics Officer (CAO) — subject line + body
   - Cold outreach email to a Head of Model Risk — different framing
   - Follow-up email after no response (day 10)
   - Response to "send me more information" — what to attach, what to write
   All emails must follow ICM brand voice: direct, precise, understated. No 
   exclamation marks. No "excited to". No superlatives. Study the voice and tone 
   section of the branding guidelines carefully.

3. LINKEDIN STRATEGY
   - Profile positioning for the ICM founders
   - Connection request message (150 chars max)
   - Post cadence and content themes to build visibility before cold outreach
   - How to use LinkedIn to warm up targets before emailing

4. PRICING AND LICENSING STRUCTURE
   - Recommend a specific pricing structure with numbers (not ranges)
   - Single-institution perpetual licence: what to charge?
   - Annual SaaS licence: what to charge, what's included?
   - White-label OEM for a large bank to deploy internally: structure?
   - Pilot engagement: what to offer, at what price, with what deliverables?
   - How to negotiate: what's the walk-away point, what's the anchor?

5. WEBSITE (yes/no and why)
   - Should ICM have a public website at this stage?
   - If yes: what should it contain, what should it not contain?
   - What domain? What tone? What call to action?
   - If no: what replaces it in the sales process?

6. CONFERENCE AND EVENT STRATEGY
   - Which conferences in Belgium/Europe should the ICM team attend or present at?
   - Which ones are worth sponsoring vs attending?
   - What is the pitch format for a 5-minute conference conversation?

Be commercially specific. Real institution names. Real prices. Real subject lines. 
This is not a framework — it is a playbook.
```

---

## Prompt 5 — Cost-of-Live Simulator Upgrade

**Attach to chat:** `simulator_cost_to_live.py` · `simulator_income.py` (for pattern reference) · `ICM_Professions_BE.json` (for data structure reference)

```
I am upgrading the ICM (Intertemporal Capital Model)'s cost-of-living simulator. 
The current implementation uses a sigmoid curve fitted to 6 hand-estimated data 
points. This is the single largest source of score uncertainty (±15-20%) and needs 
to be replaced with a structural model.

The current simulator is attached as simulator_cost_to_live.py.
The income simulator (which was upgraded in Sprint E with a similar approach — 
empirical data replacing a flat rate) is attached as simulator_income.py for 
architectural reference. The profession data JSON is attached for data structure 
reference.

Design a structural replacement for simulator_cost_to_live.py:

1. ARCHITECTURE
   The new simulator must replace the sigmoid with a proper Engel curve / HBS 
   (Household Budget Survey) microdata-based model. The upgrade should follow 
   the same pattern as the income curve upgrade:
   - A new engine class (CostToLiveEngine) in engines/cost_to_live_engine.py
   - The engine loads empirical data from data/ICM_CostToLive_BE.json
   - simulator_cost_to_live.py gains an optional engine-backed path with 
     full backward compatibility (sigmoid fallback when no data is available)

2. DATA STRUCTURE
   Design ICM_CostToLive_BE.json. It should contain Belgian household expenditure 
   data from Statbel HBS (Household Budget Survey), structured by:
   - Age bracket (20-29, 30-39, 40-49, 50-59, 60-69, 70+)
   - Income decile (1-10)
   - Number of dependants (0, 1, 2, 3+)
   Each cell: minimum monthly expenditure in EUR (2025, gross)
   Include: food, housing costs, transport, healthcare, education per dependant, 
   utilities, and a residual "other necessities" category.
   Also include the income elasticity of expenditure for each category.
   Source all figures from Statbel HBS 2022 or equivalent. Where exact figures 
   are unavailable, use the best available proxy and flag confidence level.

3. THE ENGINE (engines/cost_to_live_engine.py)
   Public interface:
       CostToLiveEngine.instance() -> singleton
       engine.evaluate_monthly_cost(age_years, gross_monthly_income, 
                                    num_dependants) -> float
   Implementation:
   - Piecewise-linear interpolation (same approach as ProfessionCurveEngine)
   - Income elasticity applied as a multiplier on top of bracket minimums
   - Dependant adjustment: additive cost per dependant from the data
   - Returns EUR/month minimum cost of living for this profile

4. SIMULATOR INTEGRATION (simulator_cost_to_live.py)
   - Gains engine_mode: bool (True when CostToLiveEngine finds a match)
   - Backward compatible: sigmoid path untouched, used as fallback
   - move_to_next_month() routes to engine path when available
   - All existing call sites work unchanged

5. TESTS
   Write test_cost_to_live_engine.py covering:
   - Anchor point interpolation accuracy
   - Dependant scaling
   - Age bracket transitions (smooth, no cliff edges)
   - Engine vs sigmoid comparison (engine should give lower uncertainty)
   - Backward compatibility (sigmoid path still produces valid output)

Study simulator_income.py and the ProfessionCurveEngine pattern carefully — 
this upgrade should be architecturally identical in approach. The data file 
is the hardest part; invest heavily in making it accurate and sourced.
```

---

## Prompt 6 — Country-Select API Integration

**Attach to chat:** `app.py` · `tax_engine_be.py` · `input_validator.py`

```
I am adding multi-country support to the ICM Flask API. Currently Belgium is the 
only supported country. The architecture is already designed for this — the tax 
engine interface is:
    compute_net_monthly(gross_monthly, income_type, fraction_of_time) -> float

The app.py, Belgian tax engine, and input validator are attached.

Add country selection to the API with the following requirements:

1. REQUEST FIELD
   Add an optional "country" field to all POST endpoints (/simulate, /price, 
   /simulate/scenarios, /report). Default: "BE". 
   Accepted values: "BE", "NL", "DE", "FR", "LU"
   (others return a 400 with a clear error message listing supported countries)

2. ENGINE ROUTING (engines/tax_engine_registry.py — new file)
   Create a registry module that:
   - Maps country codes to their tax engine modules
   - Lazily imports engines (only loads tax_engine_nl.py when NL is actually requested)
   - Returns a consistent callable: get_tax_engine(country_code) -> module
   - Raises a clear ValueError for unsupported country codes
   - Has a list_supported_countries() -> list[str] function
   - Is trivially extensible: adding a new country is one line in the registry dict

3. APP.PY CHANGES (surgical — do not rewrite the file)
   - _build_input() receives the country code and passes it to the simulation layer
   - The tax engine used in simulation is resolved via the registry
   - /parameters response includes "supportedCountries": ["BE"] (grows as engines added)
   - Input validator updated to accept and validate the "country" field

4. BACKWARD COMPATIBILITY
   - All existing API calls without a "country" field must work identically
   - "BE" is the default; no existing client breaks

5. FRONTEND HOOK (icm_frontend.html)
   Add a "Country" dropdown to the Personal section (between gender and dependants).
   Options: Belgium (BE), Netherlands (NL), Germany (DE), France (FR), Luxembourg (LU)
   Default: Belgium.
   The field is sent with the simulation request as "country": "BE" etc.
   Style it identically to the existing Gender dropdown (custom select component).
   When a non-BE country is selected, show a small info note: 
   "Tax engine for [Country] is not yet available. Simulation will use Belgian 
   parameters as a proxy." — use the existing .info-note CSS class.

Write the complete tax_engine_registry.py, the surgical app.py changes, the 
input_validator.py addition, and the frontend dropdown. Do not rewrite files that 
don't need changing — only touch what is necessary.
```

---

## Prompt 7 — Model Risk Management Document

**Attach to chat:** `README.md` · `ICM_Technical_Commercial_Assessment.md` (if available)

```
I need a Model Risk Management (MRM) document for the ICM (Intertemporal Capital 
Model). This document is required before any EU-regulated financial institution 
can use the model for internal pricing decisions. The README and technical assessment 
are attached.

Write a professional MRM document covering:

1. MODEL PURPOSE AND SCOPE
   - What the model does, what it does not do
   - Intended use cases and explicitly prohibited use cases
   - Population applicability (Belgian retail mortgage clients, 2025)

2. MODEL METHODOLOGY
   - Three-stage simulation pipeline (Acquired / Before / After)
   - NPV scoring and discounting methodology
   - Tax engine (AJ2025 Belgian PIT)
   - Income curve methodology (empirical age-indexed trajectories)
   - Cost-of-living model (current sigmoid + planned HBS upgrade)
   - Bisection pricing algorithm

3. MODEL LIMITATIONS (be rigorous and honest)
   - Deterministic assumptions (no stochastic income paths)
   - Cost-of-live sigmoid uncertainty (±15-20% score impact)
   - Back-test status (pending — not yet validated)
   - Geographic scope (Belgium only in current version)
   - No persistence layer / audit trail for individual pricing decisions
   - Regulatory note: not suitable for automated pricing decisions at scale 
     until back-test validation is complete

4. VALIDATION STATUS
   - What has been validated (tax engine vs SPF Finance golden values)
   - What has been tested (105 automated tests, coverage)
   - What remains (back-test against historical outcomes)
   - Target validation criterion: Pearson r > 0.5 on 200-500 originations

5. GOVERNANCE RECOMMENDATIONS
   - Who should own this model at a regulated institution
   - Recommended review cadence (annual parameter review, quarterly monitoring)
   - Change management process for model updates
   - Score rescale divisor recalibration process

6. TECHNICAL CONTROLS
   - Input validation (no traceback returned to callers)
   - API key authentication on protected endpoints
   - No client data persisted by the model server
   - WCAG 2.1 AA accessibility compliance

Format: formal, numbered sections, suitable for submission to an internal model 
validation team. Tone: direct and technically precise. Do not oversell — this 
document's credibility depends on its honesty about limitations.
Length: 8-12 pages equivalent.
```

---

## Usage notes

- Each prompt is self-contained. Paste it in full into a new Claude chat.
- Attach only the files listed under each prompt — not the entire codebase.
- For Prompts 1 and 2, replace `[COUNTRY NAME]`, `[XX]`, `[YEAR]`, `[AUTHORITY NAME]` 
  with the actual values before sending.
- Prompts 1 and 2 can be run in parallel for multiple countries simultaneously.
- Prompt 5 (cost-of-live) is the highest-priority remaining Sprint E item.
- Prompt 6 (country-select) can be done now — it produces code that works immediately 
  even with only Belgium's engine available.
- Prompt 7 (MRM) is required before any regulated institution pilots the model.

---

*ICM Raichu Release Planning — March 2026*
