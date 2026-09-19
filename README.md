# Intertemporal Capital Model (ICM)

> A month-by-month lifecycle financial simulator that models an individual's complete wealth
> trajectory from career start to death, discounting all future cash flows to a single
> net-present-value score representing a bank's expected lifetime profit from that client relationship.

**Version:** v1.9 · Post-C13 recalibration · July 2026  
**Stack:** Python 3.12 · Flask REST API · Modular ES module frontend  
**Status:** Unvalidated single-country prototype seeking one bank data partner · Model work complete (B8/C13 closed) · Back-test pipeline built and verified · Awaiting partner data  
**Tests:** 2,118 passing · 0 failed · 804 subtests · 4 skipped in this environment (2 documented known issues, 2 optional-dependency) — measured 2026-09-18

---

## Table of Contents

1. [What ICM Does](#what-icm-does)
2. [Architecture](#architecture)
3. [Setup](#setup)
4. [API Reference](#api-reference)
5. [Project Structure](#project-structure)
6. [Running the Tests](#running-the-tests)
7. [Key Design Decisions](#key-design-decisions)
8. [Known Limitations](#known-limitations)
9. [Roadmap](#roadmap)
10. [Documentation](#documentation)

---

## What ICM Does

Standard retail bank credit models ask one question: can this client repay this loan? ICM asks
a different one: **what is this client worth to the bank over their entire lifetime?**

The model simulates a client from career start to death, month by month, accumulating the bank's
discounted profit margin on every product held — current accounts, savings, investments,
mortgages, credit cards. The result is a single NPV score: the bank's expected lifetime profit
from this relationship.

The mortgage is evaluated *in context*. A client who will accumulate EUR 400K in savings over
the next 20 years is intrinsically more valuable than one who will not, independent of current
income. ICM captures this. Most retail bank credit models do not.

A bisection pricing loop then finds the **highest mortgage rate at which ROE ≤ target** — the
optimal rate the bank should offer this specific client.

---

## Architecture

### Three-Stage Simulation Pipeline

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  ACQUIRED   │ →  │   BEFORE    │ →  │    AFTER    │
│             │    │             │    │             │
│ Back-cast   │    │ Forward sim │    │ Forward sim │
│ career start│    │ without     │    │ with        │
│ → today     │    │ mortgage    │    │ mortgage    │
│             │    │             │    │             │
│ Calibrates  │    │ Baseline    │    │ NPV impact  │
│ starting    │    │ bank profit │    │ of granting │
│ balances    │    │             │    │ the loan    │
└─────────────┘    └─────────────┘    └─────────────┘
                                             ↓
                                   After − Before = loan NPV
                                   Bisection → optimal rate
```

### Simulation Layers

All Python modules live under `backend/`. `app.py` adds `backend/` to `sys.path` at startup.

| Module | Responsibility |
|--------|----------------|
| `simulators/simulator.py` | Orchestration — runs all three stages in sequence |
| `simulators/simulator_life_of_person.py` | Age, retirement, death, client-specified dependant events |
| `simulators/simulator_income.py` | Income growth via age-indexed profession curves or flat-rate fallback; retirement transition; group insurance; receives `profession_name` and `country_code` to activate curve mode |
| `simulators/simulator_cost_to_live.py` | Monthly living expenses via HBS-2024-calibrated consumption curve (C13) |
| `simulators/simulator_product.py` | Product amortisation — four liability types (Constant, Degressive, Bullet, Perpetual) |
| `simulators/simulator_finances_of_person.py` | Full monthly financial state, NPV scoring loop |
| `model/` | Data carriers, parameter loading, bisection algorithm — no simulation logic |
| `engines/profession_curve_engine.py` | Age-indexed income curve engine — loads per-country profession JSON, evaluates trajectories via piecewise-linear interpolation |
| `engines/profession_curve_registry.py` | Resolves country codes to curve JSON file paths in `backend/data/profession_curves/` |
| `engines/tax/tax_engine_be.py` | Belgian 2025 PIT + NSSO for EmployeeSalary, CivilServant, SelfEmployedIncome |
| `engines/tax/tax_engine_nl.py` | Dutch 2025 Box 1 PIT + ZVW + heffingskortingen |
| `engines/tax/tax_engine_de.py` | German VZ 2025 §32a EStG + Sozialversicherung |
| `engines/tax/tax_engine_fr.py` | French 2025 PIT + cotisations sociales |
| `engines/tax/tax_engine_lu.py` | Luxembourg 2025 PIT + social contributions |
| `engines/tax/tax_engine_dk.py` | Danish AJ 2025 AM-bidrag + bundskat/kommuneskat + topskat |
| `engines/tax/tax_engine_at.py` | Austrian 2025 PIT + social contributions |
| `engines/tax/tax_engine_ch.py` | Swiss 2025 federal PIT + AHV/IV/ALV |
| `engines/tax/tax_engine_gb.py` | UK 2025/26 income tax + National Insurance |
| `engines/tax/tax_engine_no.py` | Norwegian 2025 PIT + trygdeavgift + trinnskatt |
| `engines/tax/tax_engine_se.py` | Swedish 2025 kommunalskatt + statlig inkomstskatt |
| `engines/tax/tax_engine_registry.py` | Multi-country registry — routes ISO country codes to engines; BE proxy fallback for remaining markets |
| `engines/input_validator.py` | Request validation — no traceback is ever returned to callers |

### Scoring

Each monthly bank profit margin is discounted to present value:

- **Assets:** `transfer_rate − asset_rate` (bank earns transfer rate, pays client asset rate)
- **Liabilities:** `liability_rate − transfer_rate` (client pays liability rate, bank pays cost of funds)
- **Discount:** `1 / (1 + r)^t` where `r = (1 + annual_rate)^(1/12) − 1`

Raw EUR score is divided by `ScoreRescaleDivisor` to produce a dimensionless index.
A typical Belgian private-sector employee scores approximately 1.0–5.0.
The divisor is configurable in `config/parameters.json` (key: `ScoreRescaleDivisor`,
default: 100,000) and loaded at server startup via `Utils.load_from_parameters()`.
**This divisor must be recalibrated per institution before licensing.**

---

## Setup

### Requirements

```
Python 3.12+
flask>=3.0.0
werkzeug>=3.0.0
pytest>=7.4.0
python-dateutil>=2.8.0
```

Install:

```bash
pip install -r requirements.txt
```

### Start the server

```bash
# From the icm/ directory (where app.py lives)
python app.py
```

Open **http://localhost:5000** in your browser. The simulator is at `/`, the documentation
at `/docs`. All HTML, CSS, JS, and static assets are served by Flask from `frontend/` — the
frontend requires Flask and cannot be opened directly as a local file.

### Authentication

Two endpoints are protected by API key authentication: `/price` and `/simulate/scenarios`.

The server supports two auth modes:

- **Legacy single-key mode** via `ICM_API_KEY`
- **Multi-institution mode** via `config/institutions/{institution_id}.json` plus `ICM_KEY_{INSTITUTION_ID_UPPER}`

For local development, the simplest setup is still the legacy single key:

```bash
# Windows PowerShell
$env:ICM_API_KEY = "your-secret-here"

# Windows cmd
set ICM_API_KEY=your-secret-here

# Linux / macOS
export ICM_API_KEY=your-secret-here
```

If no institution keys and no legacy key are configured, the server runs in open development
mode and all endpoints are accessible. Include keys in requests via the `X-API-Key` header.
The current mode is visible at `/health`.

### Configuration

The model now uses a three-layer parameter system:

1. `config/parameters.json` — universal scaffold
2. `config/countries/{cc}.json` — country layer merged per request
3. `config/institutions/{id}.json` — institution overrides selected by API key

The merge order is `default -> country -> institution`. The loaded effective values are inspectable
at the `/parameters` endpoint.

---

## API Reference

All endpoints accept and return `application/json`. CORS is enabled for all origins.

**Protected** (require `X-API-Key` header when a matching institution key or legacy `ICM_API_KEY` is configured):
`/price`, `/simulate/scenarios`

**Open** (always accessible): `/health`, `/parameters`, `/simulate`, `/`

---

### `GET /health`

Health check. Returns 200 when the server is running and parameters are loaded.

```json
{
  "status": "ok",
  "parameters_loaded": true,
  "institutions_registered": ["belfius", "ing"],
  "mode": "multi-institution"
}
```

---

### `GET /parameters`

Returns the effective parameter view for the current request context, including the resolved
`institution`, professions, income types, product definitions, retirement ages, discount rate,
parameter version, effective-from date, `scoreRescaleDivisor`, and `supportedCountries`.

---

### `POST /simulate`

Run a full three-stage simulation for a client profile.

**Request body:**

```json
{
  "birthDate": "1985-03-15",
  "gender": "Male",
  "country": "BE",
  "dependants": 1,
  "dependantEvents": [
    { "age": 30, "count": 1 },
    { "age": 55, "count": 0 }
  ],
  "incomeList": [
    {
      "type": "EmployeeSalary",
      "profession": "EMPLOYEE PRIVATE SECTOR",
      "amount": 3500,
      "fractionOfTime": 1.0
    }
  ],
  "primaryCurrentBal": 5000,
  "primarySavingsBal": 20000,
  "primaryInvestBal": 0,
  "primaryCreditBal": 0,
  "elsSavingsBal": 10000,
  "elsCreditBal": 0,
  "hasProject": true,
  "projectOwnFunds": 30000,
  "projectCredit": 200000,
  "projectRate": 0.025,
  "projectMonths": 240
}
```

Accepted `incomeList` types: `EmployeeSalary`, `CivilServant`, `SelfEmployedIncome`,
`ManagementFee`, `Freelance`, `RentExisting`, `Investment`, `OtherIncome`.

**Response:** `acquired`, `before`, `after` summary objects; full `timeline` array;
`wealthBefore` / `wealthAfter` / `wealthDelta` arrays for chart rendering.

---

### `POST /price`  *(protected)*

Find the highest mortgage rate at which ROE ≤ target via bisection search.

**Additional request field:** `"roe_target": 0.14` (decimal; must be between 0.0 and 2.0 exclusive)

**Response:**

```json
{
  "optimal_rate_per_year": 0.0312,
  "optimal_rate_display": "3.1200 %",
  "roe_at_optimal_rate": 0.1398,
  "roe_target": 0.14,
  "iterations": 28,
  "converged": true,
  "simulation_after": { "..." : "..." }
}
```

Note: for exceptionally high-value client profiles, the lifetime ROE may exceed the target at
every feasible rate. In this case `converged` is `false` and the endpoint still returns 200
with the best rate found. This is correct model behaviour, not an error.

---

### `POST /simulate/scenarios`  *(protected)*

Run pessimistic, base, and optimistic projections in three sequential passes.

| Parameter | Pessimistic | Base | Optimistic |
|-----------|-------------|------|------------|
| Income growth/yr | Base − 0.5% | Base | Base + 0.5% |
| Cost-to-live growth/yr | Base + 1.0% | Base | Base − 0.5% |
| Discount rate/yr | Base + 1.0% | Base | Base − 1.0% |
| Asset growth rates | Base × 0.7 | Base | Base × 1.3 |
| Life expectancy | Base − 5 yr | Base | Base + 5 yr |

**Request body:** Same as `/simulate`.  
**Response:** `{ "pessimistic": {...}, "base": {...}, "optimistic": {...} }`

---

## Project Structure

```
<repository-root>/
└───icm
    │   .env
    │   .gitignore
    │   app.py
    │   current-state.txt
    │   pytest.ini
    │   README.md
    │   requirements.txt
    │   
    ├───.pytest_cache
    │   │   .gitignore
    │   │   CACHEDIR.TAG
    │   │   README.md
    │   │   
    │   └───v
    │       └───cache
    │               lastfailed
    │               nodeids
    │               stepwise
    │
    ├───backend
    │   ├───data
    │   │   │   convert_professions_prompt.txt
    │   │   │   convert_profession_income_be.py
    │   │   │   deep_research_prompt.txt
    │   │   │   ICM_DataPartner_OutreachStrategy.pdf
    │   │   │
    │   │   ├───country_income_curves
    │   │   │       Belgian_Profession_Income_Curves.md
    │   │   │       Denmark_Profession_Income_Curves.md
    │   │   │       French_Profession_Income_Curves.md
    │   │   │       German_Profession_Income_Curves.md
    │   │   │       Luxembourg_Profession_Income_Curves.md
    │   │   │       Netherlands_Profession_Income_Curves.md
    │   │   │
    │   │   └───profession_curves
    │   │           professions_be.json
    │   │           professions_de.json
    │   │           professions_dk.json
    │   │           professions_fr.json
    │   │           professions_lu.json
    │   │           professions_nl.json
    │   │
    │   ├───engines
    │   │   │   input_validator.py
    │   │   │   profession_curve_engine.py
    │   │   │   profession_curve_registry.py
    │   │   │
    │   │   ├───tax
    │   │   │   │   tax_engine_be.py
    │   │   │   │   tax_engine_de.py
    │   │   │   │   tax_engine_dk.py
    │   │   │   │   tax_engine_fr.py
    │   │   │   │   tax_engine_lu.py
    │   │   │   │   tax_engine_nl.py
    │   │   │   │   tax_engine_registry.py
    │   │   │   │   __init__.py
    │   │   │   │
    │   │   │   └───__pycache__
    │   │   │           tax_engine_be.cpython-312.pyc
    │   │   │           tax_engine_de.cpython-312.pyc
    │   │   │           tax_engine_dk.cpython-312.pyc
    │   │   │           tax_engine_fr.cpython-312.pyc
    │   │   │           tax_engine_lu.cpython-312.pyc
    │   │   │           tax_engine_nl.cpython-312.pyc
    │   │   │           tax_engine_registry.cpython-312.pyc
    │   │   │           __init__.cpython-312.pyc
    │   │   │
    │   │   └───__pycache__
    │   │           input_validator.cpython-312.pyc
    │   │           profession_curve_engine.cpython-312.pyc
    │   │           profession_curve_registry.cpython-312.pyc
    │   │           report_generator.cpython-312.pyc
    │   │           tax_engine_be.cpython-312.pyc
    │   │           tax_engine_nl.cpython-312.pyc
    │   │           tax_engine_registry.cpython-312.pyc
    │   │           __init__.cpython-312.pyc
    │   │
    │   ├───model
    │   │   │   model_bisection.py
    │   │   │   model_io.py
    │   │   │   model_parameters.py
    │   │   │   model_simple.py
    │   │   │   utils.py
    │   │   │   __init__.py
    │   │   │
    │   │   └───__pycache__
    │   │           model_bisection.cpython-312.pyc
    │   │           model_io.cpython-312.pyc
    │   │           model_parameters.cpython-312.pyc
    │   │           model_simple.cpython-312.pyc
    │   │           utils.cpython-312.pyc
    │   │           __init__.cpython-312.pyc
    │   │
    │   └───simulators
    │       │   simulator.py
    │       │   simulator_cost_to_live.py
    │       │   simulator_finances_of_person.py
    │       │   simulator_income.py
    │       │   simulator_life_of_person.py
    │       │   simulator_product.py
    │       │
    │       └───__pycache__
    │               simulator.cpython-312.pyc
    │               simulator_cost_to_live.cpython-312.pyc
    │               simulator_finances_of_person.cpython-312.pyc
    │               simulator_income.cpython-312.pyc
    │               simulator_life_of_person.cpython-312.pyc
    │               simulator_product.cpython-312.pyc
    │
    ├───config
    │   │   parameters-configurable.json
    │   │   parameters.json
    │   │
    │   ├───countries
    │   │       be.json
    │   │       de.json
    │   │       dk.json
    │   │       fr.json
    │   │       lu.json
    │   │       nl.json
    │   │
    │   └───institutions
    │           belfius.json
    │           ing.json
    │           kbc.json
    │
    ├───docs
    │   │   CONFIGURATION_GUIDE.md
    │   │   ICM-Calibration-Data-Europe-Pensions-COL-LifeTables-2024-2025.md
    │   │   ICM_Branding_Guidelines.md
    │   │   ICM_Parameter_Validation_2024-2025.md
    │   │   README.md
    │   │
    │   └───archive
    │           ICM_Accessibility_Audit.pdf
    │           ICM_description.md
    │           ICM_Enhancement_Specification.pdf
    │           ICM_Full_Technical_Reference.pdf
    │           ICM_Project_Status_Roadmap.pdf
    │           ICM_Raichu_Prompts.md
    │           ICM_Technical_Commercial_Assessment.md
    │           ICM_Technical_Commercial_Assessment.pdf
    │           README.md
    │           regenerate_golden.py
    │
    ├───fixtures
    │       input1.json
    │       input2.json
    │       output1.json
    │       output2.json
    │
    ├───frontend
    │   │   icm_docs.html
    │   │   icm_frontend.html
    │   │
    │   ├───css
    │   │       icm.css
    │   │       icm_docs.css
    │   │
    │   ├───js
    │   │       api.js
    │   │       chart.js
    │   │       docs.js
    │   │       format.js
    │   │       income.js
    │   │       main.js
    │   │       payload.js
    │   │       state.js
    │   │       ui.js
    │   │       widgets.js
    │   │
    │   └───static
    │           Intertemporal_Capital_Model.mp4
    │           nicolas.jpeg
    │           Pricing_mortgages_by_simulating_your_entire_life.m4a
    │
    ├───tests
    │   │   conftest.py
    │   │   test_icm_api.py
    │   │   test_icm_extended.py
    │   │   test_icm_regression.py
    │   │
    │   ├───tax
    │   │   │   test_tax_engine_be.py
    │   │   │   test_tax_engine_de.py
    │   │   │   test_tax_engine_dk.py
    │   │   │   test_tax_engine_fr.py
    │   │   │   test_tax_engine_lu.py
    │   │   │   test_tax_engine_nl.py
    │   │   │   __init__.py
    │   │   │
    │   │   └───__pycache__
    │   │           test_tax_engine_be.cpython-312-pytest-7.4.4.pyc
    │   │           test_tax_engine_de.cpython-312-pytest-7.4.4.pyc
    │   │           test_tax_engine_dk.cpython-312-pytest-7.4.4.pyc
    │   │           test_tax_engine_fr.cpython-312-pytest-7.4.4.pyc
    │   │           test_tax_engine_lu.cpython-312-pytest-7.4.4.pyc
    │   │           test_tax_engine_nl.cpython-312-pytest-7.4.4.pyc
    │   │           __init__.cpython-312.pyc
    │   │
    │   └───__pycache__
    │           conftest.cpython-312-pytest-7.4.4.pyc
    │           test_icm_api.cpython-312-pytest-7.4.4.pyc
    │           test_icm_extended.cpython-312-pytest-7.4.4.pyc
    │           test_icm_regression.cpython-312-pytest-7.4.4.pyc
    │           test_icm_regression.cpython-312.pyc
    │           test_tax_engine_be.cpython-312-pytest-7.4.4.pyc
    │           test_tax_engine_nl.cpython-312-pytest-7.4.4.pyc
    │
    └───__pycache__
            app.cpython-312.pyc
            simulator.cpython-312.pyc
```

---

## Running the Tests

`pytest.ini` is in `icm/`, so run the suite from there:

```bash
# Full suite
cd icm
pytest tests/ -v

# API integration tests only
pytest tests/test_icm_api.py -v

# Regression suite only
pytest tests/test_icm_regression.py -v

# All tax engine tests (31 countries, 1,713 tests)
pytest tests/tax/ -v

# Belgian tax engine only
pytest tests/tax/test_tax_engine_be.py -v

# Edge cases, product merge, pricing convergence
pytest tests/test_icm_extended.py -v
```

**Current status: 2,118 passed · 0 failed · 804 subtests · 4 skipped** (measured 2026-09-18). Skip count is environment-dependent: 2 are the documented known issues below, the rest depend on optional packages (e.g. `hypothesis`) being installed.

The passing tests cover the five API endpoints via the Flask test client, API key
authentication, input validation, all 31 dedicated country tax engines across all three income
types with government-sourced golden values, fixture schema checks, regression checks against
golden output files, and live simulation tests importing `model/` and `simulators/` directly.

The 2 skipped tests are documented known issues:

| Skipped test | Reason | Status |
|---|---|---|
| `TestPricingConvergence::test_pricing_loop_converges` | Bisection does not converge within the 50-iteration budget for this specific high-value client profile. The `/price` endpoint correctly returns `converged: false` — this is documented correct behaviour. | Known — documented |
| `TestYoungClient::test_assets_non_negative` | Interaction between the Belgian tax engine and the product merge rate fix causes a negative acquired-stage asset position for a young low-income client. Simulation does not crash; result is bounded. | Known — fix after cost-of-life upgrade |

---

## Key Design Decisions

**Why intertemporal NPV?**
Lifetime value varies dramatically between clients with identical income profiles. A 30-year-old
civil servant with predictable salary growth and a long mortgage horizon may be more valuable
than a high-income freelancer with volatile earnings. Standard credit scoring misses this entirely.

**Why three simulation stages?**
The Acquired stage calibrates starting balances from first principles. Without it, there is no
principled way to know what assets a client should hold today given their income history. The
Before/After split enables clean NPV attribution of the mortgage's impact on the relationship.

**Why bisection for pricing?**
The relationship between rate and ROE is monotonic but not analytically invertible — it depends
on the full 40-year simulation trajectory. Bisection converges to 1 basis point precision in
approximately 30 iterations for typical client profiles.

**Why a bounded-exponential curve for cost-to-live?**
Household saving as a fraction of net income follows f(y) = f_max·(1−exp(−k·(y−y0))): zero
saving at y0 (the net income where saving begins), rising with income toward an asymptote.
Since the C13 recalibration (July 2026) the Belgian curve is fitted on Statbel HBS 2024 cash
consumption by income quartile (rmse €103/month, holdout error 5.6%); the fitted anchor
y0 = €1,840 net/month lands in the net-minimum-wage band, so "zero savings at minimum wage"
emerged from the data rather than being imposed. The legacy hand-fitted sigmoid (6 estimated
points, ±15–20% uncertainty) is retired; the full diagnosis and refit record live in
`docs/ICM_CoL_Sigmoid_Audit.md` and `docs/PARAMETER_PROVENANCE.md`. Non-BE country anchors
remain placeholders under the corrected semantics pending per-country refits.

**Why piecewise-linear interpolation for profession income curves?**
The per-country profession JSON files provide empirical anchor points across career trajectories.
Piecewise-linear interpolation over these anchor points is archetype-agnostic, robust at curve
boundaries, and accurate to the empirical data without requiring per-formula special-casing.
The user's declared income at career start provides the scaling baseline; the growth shape comes
entirely from the data.

**Why a modular ES module frontend?**
The frontend is split into focused ES modules (`state.js`, `api.js`, `payload.js`, `chart.js`,
`income.js`, `widgets.js`, `ui.js`, `main.js`) rather than a monolithic HTML file. Each module
has one responsibility and communicates through a shared state object. HTML shells contain only
structure; CSS lives in `frontend/css/`, JS in `frontend/js/`. There is no bundler, no build
step, and no Node.js — the browser loads ES modules natively. Flask serves them at `/css/`,
`/js/`, and `/static/`.

**Why `backend/` and `frontend/` as separate trees?**
The hard boundary enforces a clean separation of concerns at the filesystem level. No Python
file touches `frontend/`; no JS file touches `backend/`. `app.py` adds `backend/` to `sys.path`
at startup and registers explicit Flask routes for every `frontend/` subdirectory. This structure
is immediately legible to a new developer — or a bank's technical due diligence team.

**Why Belgian tax engine first?**
Belgium has a fully documented, publicly available 2025 tax structure. The engine covers all three
primary Belgian income types and is the reference implementation for the multi-jurisdiction
registry — adding a new country requires one new module conforming to the same two-function
interface: `compute_net_monthly(gross, income_type, fraction) → float`.

---

## Known Limitations

| Limitation | Score impact | Fix path |
|------------|-------------|----------|
| **Back-test against historical outcomes** | Scores are sophisticated estimates, not validated predictions. A Pearson r > 0.5 between predicted CLV and realised bank revenue transforms the ICM into a product a risk team will approve. | Back-test pipeline built and verified. Seeking one bank/broker data partner for a historical cohort (200–500 mortgage originations, 2016–2019 + 5-year realised revenue). **This remains the single most important remaining step.** |
| `ScoreRescaleDivisor` = 100,000 is a placeholder; insurance fee income values are provisional | EUR-level score magnitudes are not meaningful; sign and ordering claims only | Divisor recalibrates from partner data (`--mode divisor`); insurance fees to be replaced with Assuralia/sector figures |
| Non-BE cost-of-living anchors are uncalibrated placeholders under the C13-corrected semantics; the curve slope is per-EUR | Non-Belgian consumption levels are indicative only; cross-sell calibration is BE-only | Per-country refit on national household budget survey data, following the documented BE methodology (`docs/ICM_CoL_Sigmoid_Audit.md` §8) |
| Full country packs (config + curves + tax engine) exist for 11 countries; the other 20 tax engines and profession-curve sets have no country config JSON yet | Requests outside the 11 configured countries are rejected by the API rather than served with partial data | Add `config/countries/XX.json` per market; engines and curves are already in place for 31 countries |
| `test_assets_non_negative` skipped | Tax engine / product merge rate interaction — negative assets for young clients in acquired stage | Root-cause fix tracked separately (Enhancement 06/10 interaction) |
| `test_pricing_loop_converges` skipped | High-value client profiles do not converge in 50 bisection iterations | Documented correct behaviour; iteration budget tunable per institution |
| No persistence layer | Cannot reproduce or audit a historical pricing decision | Future sprint — required before regulated production deployment |

---

## Roadmap

**Sprint A — ✓ COMPLETE**
- `SCORE_RESCALE_DIVISOR` documented with institution calibration note

**Sprint B — ✓ COMPLETE**
- B1: API key authentication — `X-API-Key` header, `ICM_API_KEY` env var, HTTP 401
- B2: Tax engine extended to `CivilServant` and `SelfEmployedIncome`
- B3: `test_icm_api.py` — Flask test client covering pricing, scenarios, auth, and validation
- B4: Parameter versioning added to `config/parameters.json`

**Sprint C — ✓ COMPLETE**
- `config/parameters.json` as the single source of truth for model configuration
- `fixtures/` holds all golden JSON reference data (`input1/2.json`, `output1/2.json`)
- `README.md` written, accurate, and current

**Sprint D — ✓ COMPLETE**
- `conftest.py` added to `tests/` — inserts `backend/` onto `sys.path`
- All live simulation tests that import `model/` and `simulators/` directly now pass
- Result: 355 passing · 2 skipped (documented) · 0 failed (at Sprint D close)

**Sprint E — ✓ COMPLETE**
- ✓ E.1: EN 301 549 · WCAG 2.1 AA accessibility audit — frontend and documentation compliant
- ✓ Profession income curve data acquired — `backend/data/profession_curves/` (6 country files)
- ✓ `ProfessionCurveEngine` integrated into `backend/simulators/simulator_income.py`
- ✓ E.2: `ScoreRescaleDivisor` exposed in `config/parameters.json`; loaded via `Utils.load_from_parameters()`
- ✓ Tax engine AJ 2025 correction — PIT brackets and SE social ceiling updated
- ✓ Report generator content bug fixed

**Sprint Raichu — ✓ COMPLETE**
- ✓ Tax engines for NL, DE, FR, LU, DK (Phase 1 Northwestern core — all tested)
- ✓ Tax engines for AT, CH, GB, NO, SE (Phase 2 — all tested)
- ✓ `tax_engine_registry.py` — routes ISO country codes to engines; BE proxy for remaining markets
- ✓ Critical bug fix: tax engine import path corrected in `simulator_finances_of_person.py`
- ✓ Tax routing extended to all three supported income types via country-aware registry
- ✓ `profession_name` and `country_code` now passed through to `SimulatorIncome.initialize()`
- ✓ Golden output files regenerated with correct tax engine active
- ✓ Frontend refactored from 3,600-line monolith to modular ES modules (`frontend/js/`, 10 modules)
- ✓ `backend/` / `frontend/` directory split — hard Python/browser boundary enforced
- ✓ `pytest.ini`, `config/`, `fixtures/`, `tests/` repositioned to match professional layout
- ⏳ **Back-test — highest priority remaining item.** Pipeline built and verified (synthetic, real-data scoring, Pearson r). Seeking one bank/broker data partner. Required: 200–500 Belgian mortgage originations 2016–2019 with 5-year realised revenue. Target: Pearson r > 0.5. Everything else in the roadmap is secondary to this milestone.
- ✓ **Cost-of-living recalibration (C13, July 2026).** The hand-fitted sigmoid is retired. The Belgian savings-fraction curve is now fitted on Statbel HBS 2024 cash consumption by income quartile (rmse €103/month, holdout 5.6%); anchor semantics corrected (f = 0 at €1,840 net — the net-minimum-wage band — rather than f = 1.0 at gross 2,000); age modulation dropped for lack of empirical support. The headline CLV result survived the recalibration unchanged (aggregate delta moved 0.0003, same 9/10 sign pattern, ordering intact). Full record: `docs/ICM_CoL_Sigmoid_Audit.md` §8.
- ✓ **Profession curves for NL, DE, FR, LU, DK, AT, CH, GB, NO, SE.** Country curve files are now present under `backend/data/profession_curves/`. The remaining gap is extending the same depth of country-specific data to the proxy markets outside the eleven dedicated packs.

**Sprint F — Not started**
- One-page executive summary for bank CRO / Chief Analytics Officer
- Model Risk Management document for internal model validation
- Live demo environment with three sample profiles
- Licensing structure and pricing model (perpetual, SaaS, OEM)
- Country config packs beyond the current 11: tax engines and profession curves already exist for 31 countries (incl. ES, IT, PL, IE, US); what remains per market is a `config/countries/XX.json` with validated country parameters and a calibrated cost-of-living anchor.

### Commercial positioning

Honest positioning (agreed 2026-07-06): the ICM is an unvalidated single-country
prototype seeking one bank data partner. No licensing-value or valuation claims are
made until the predicted-CLV ↔ realised-revenue correlation exists on real partner
data; deal conversations follow the back-test, not the reverse. The commercial
narrative and its claim discipline (sign and ordering only, no EUR levels, BE only)
live in `docs/internal/ICM_Commercial_Narrative_2026-07.md`.

---

## Documentation

| Document | Location | Purpose |
|----------|----------|---------|
| `README.md` | `docs/` | Index of all repository documentation. |
| `MODEL_THEORY.md` | `docs/` | Full methodology: three-stage architecture, income/tax semantics, ledger, scoring, pricing, limitations (§12). The document a model-validation team reads first. |
| `CONFIGURATION_GUIDE.md` | `docs/` | Three-layer configuration, institution onboarding, and API key modes. |
| `PARAMETER_PROVENANCE.md` | `docs/` | Source and verification status of every calibrated parameter. |
| `ICM_Parameter_Validation_2024-2025.md` | `docs/` | Source-backed validation notes for key Belgian model parameters. |
| `ICM-Calibration-Data-Europe-Pensions-COL-LifeTables-2024-2025.md` | `docs/` | Research pack for cross-country pension, cost-of-living, and life-table calibration. |
| `VALIDATION_FINDINGS.md` | `docs/` | Findings register from the validation sprints. |
| `ICM_CoL_Sigmoid_Audit.md` | `docs/` | Technical audit of the legacy cost-of-living sigmoid and its C13 replacement. |
| `ICM_Counterfactual_Rent_Audit.md` | `docs/` | Technical audit of the item-11 counterfactual rent offset. |
| `PARTNER_CUT.md` | `docs/` | Recipe for the distributable subset of this repository (what a data partner may receive); itself excluded from the cut. |
| `internal/` | `docs/internal/` | Internal-only material: commercial strategy, outreach templates, branding, historical assessment. Never distributed. |
| `sessions/` | `docs/sessions/` | Working-session handovers and plans (project management trail). Never distributed. |

Full interactive documentation is at `http://localhost:5000/docs` when the server is running.
It covers the complete architecture, all API endpoints, algorithm details, the release history,
and the full project roadmap.
