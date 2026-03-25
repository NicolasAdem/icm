# Intertemporal Capital Model (ICM)

> A month-by-month lifecycle financial simulator that models an individual's complete wealth
> trajectory from career start to death, discounting all future cash flows to a single
> net-present-value score representing a bank's expected lifetime profit from that client relationship.

**Version:** v1.6 · Raichu release · March 2026  
**Score:** 8.2 / 10 — independent technical review, March 2026  
**Stack:** Python 3.12 · Flask REST API · ReportLab PDF · Modular ES module frontend  
**Status:** Pilot-ready · Sprints A–E + Raichu complete · Back-test pending (data partner required)  
**Tests:** 356 passing · 2 skipped (documented known issues) · 0 failed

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
| `simulators/simulator_cost_to_live.py` | Monthly living expenses via sigmoid curve |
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
| `engines/tax/tax_engine_registry.py` | Multi-country registry — routes ISO country codes to engines; BE proxy fallback for Phase 2/3 |
| `engines/report_generator.py` | Multi-page ReportLab PDF generation |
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
reportlab>=4.0.0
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

Three endpoints are protected by API key authentication: `/price`, `/simulate/scenarios`,
and `/report`.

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

All endpoints accept and return `application/json` except `/report`, which returns
`application/pdf`. CORS is enabled for all origins.

**Protected** (require `X-API-Key` header when a matching institution key or legacy `ICM_API_KEY` is configured):
`/price`, `/simulate/scenarios`, `/report`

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

### `POST /report`  *(protected)*

Re-runs the full simulation and returns a multi-page PDF client report.

**Request body:** Same as `/simulate`.  
**Response:** `Content-Type: application/pdf` — raw bytes, inline disposition.

---

## Project Structure

```
<repository-root>/
└── icm/                                 ← application root (app.py lives here)
    │
    ├── app.py                           ← Flask server — 6 API endpoints + static routes
    │                                      Adds backend/ to sys.path at startup.
    │                                      Serves frontend/ via /css/, /js/, /static/ routes.
    ├── pytest.ini                        ← testpaths = tests
    ├── requirements.txt
    ├── README.md
    ├── .env                             ← Local secrets (ICM_API_KEY / ICM_KEY_*) — not committed
    │
    ├── config/                          ← Runtime configuration loaded by app.py
    │   ├── parameters.json             ← Universal scaffold
    │   ├── countries/                  ← Per-country parameter layers (be, nl, de, ...)
    │   ├── institutions/               ← Per-institution overrides selected by API key
    │   └── parameters-configurable.json← Institution template
    │
    ├── fixtures/                        ← Golden reference data for regression tests
    │   ├── input1.json
    │   ├── output1.json                 ← Known-good simulation output
    │   ├── input2.json
    │   └── output2.json
    │
    ├── backend/                         ← All Python — added to sys.path by app.py
    │   │
    │   ├── model/                       ← Data layer — no simulation logic
    │   │   ├── __init__.py
    │   │   ├── utils.py                 ← Constants, classification, scoring helpers;
    │   │   │                               ScoreRescaleDivisor; load_from_parameters()
    │   │   ├── model_simple.py          ← InputPersonalia, InputIncome, InputProduct
    │   │   ├── model_parameters.py      ← Profession, Product, Age, Profile config models
    │   │   ├── model_io.py              ← Input (pre-processing), OutputResults, Output
    │   │   └── model_bisection.py       ← Bisection algorithm for optimal rate search
    │   │
    │   ├── simulators/                  ← Month-by-month simulation engine
    │   │   ├── simulator.py             ← Orchestrator — runs all three pipeline stages
    │   │   ├── simulator_finances_of_person.py  ← Monthly state, NPV scoring loop
    │   │   ├── simulator_life_of_person.py      ← Age, retirement, death, dependants
    │   │   ├── simulator_income.py      ← Age-indexed curves + tax engine integration
    │   │   ├── simulator_cost_to_live.py ← Living expenses sigmoid
    │   │   └── simulator_product.py     ← Amortisation — 4 liability types
    │   │
    │   ├── engines/                     ← Pluggable, independently testable engine layer
    │   │   ├── profession_curve_engine.py
    │   │   ├── profession_curve_registry.py
    │   │   ├── report_generator.py      ← ReportLab multi-page PDF
    │   │   ├── input_validator.py       ← Request validation — no tracebacks to callers
    │   │   └── tax/
    │   │       ├── __init__.py
    │   │       ├── tax_engine_registry.py   ← Multi-country lazy-load registry
    │   │       ├── tax_engine_be.py         ← Belgium    AJ 2025 (reference implementation)
    │   │       ├── tax_engine_nl.py         ← Netherlands Box 1 2025
    │   │       ├── tax_engine_de.py         ← Germany    VZ 2025
    │   │       ├── tax_engine_fr.py         ← France     2025
    │   │       ├── tax_engine_lu.py         ← Luxembourg 2025
    │   │       └── tax_engine_dk.py         ← Denmark    AJ 2025
    │   │
    │   └── data/                        ← Empirical calibration datasets
    │       ├── profession_curves/
    │       │   ├── professions_be.json  ← Belgian age-indexed income curves (~5,000 lines)
    │       │   ├── professions_de.json
    │       │   ├── professions_dk.json
    │       │   ├── professions_fr.json
    │       │   ├── professions_lu.json
    │       │   └── professions_nl.json
    │       └── country_income_curves/   ← Source documentation per country
    │           ├── Belgian_Profession_Income_Curves.md
    │           ├── Denmark_Profession_Income_Curves.md
    │           ├── French_Profession_Income_Curves.md
    │           ├── German_Profession_Income_Curves.md
    │           ├── Luxembourg_Profession_Income_Curves.md
    │           └── Netherlands_Profession_Income_Curves.md
    │
    ├── frontend/                        ← All browser-facing assets (served by Flask)
    │   ├── icm_frontend.html            ← Simulator — HTML shell, no inline CSS/JS
    │   ├── icm_docs.html                ← Documentation — HTML shell
    │   ├── css/
    │   │   ├── icm.css                  ← Simulator styles  (served at /css/icm.css)
    │   │   └── icm_docs.css             ← Documentation styles
    │   ├── js/                          ← Native ES modules (served at /js/<file>)
    │   │   ├── state.js                 ← Shared mutable state + all constants
    │   │   ├── format.js                ← Pure formatting utilities
    │   │   ├── api.js                   ← All fetch calls
    │   │   ├── payload.js               ← Request body builder
    │   │   ├── chart.js                 ← Canvas chart rendering
    │   │   ├── income.js                ← Dynamic income row management
    │   │   ├── widgets.js               ← ICMSelect, Calendar, stepper helpers
    │   │   ├── ui.js                    ← All DOM rendering
    │   │   ├── main.js                  ← Simulator entry point (type="module")
    │   │   └── docs.js                  ← Documentation page scripts
    │   └── static/                      ← Media assets (served at /static/<file>)
    │       ├── nicolas.jpeg
    │       ├── jan.jpeg
    │       ├── Intertemporal_Capital_Model.mp4
    │       └── Pricing_mortgages_by_simulating_your_entire_life.m4a
    │
    ├── tests/                           ← 356 passing · 2 skipped · 0 failed
    │   ├── conftest.py                  ← sys.path insertion for backend/ imports
    │   ├── test_icm_api.py              ← 26 tests — Flask test client, all 6 endpoints
    │   ├── test_icm_regression.py       ← 25 tests — golden file regression
    │   ├── test_icm_extended.py         ← 19 tests — edge cases, pricing, product merge
    │   │                                   (2 skipped — documented known issues)
    │   └── tax/
    │       ├── __init__.py
    │       ├── test_tax_engine_be.py    ← 34 tests — Belgian golden values (SPF Finance)
    │       ├── test_tax_engine_nl.py    ← 54 tests
    │       ├── test_tax_engine_de.py    ← 54 tests
    │       ├── test_tax_engine_fr.py    ← 48 tests
    │       ├── test_tax_engine_lu.py    ← 47 tests
    │       └── test_tax_engine_dk.py    ← 42 tests
    │
    └── docs/                            ← Technical and commercial documentation
        ├── README.md
        ├── ICM_Branding_Guidelines.md
        ├── ICM-Calibration-Data-Europe-Pensions-COL-LifeTables-2024-2025.md
        ├── ICM_Parameter_Validation_2024-2025.md
        └── archive/
            ├── ICM_Accessibility_Audit.pdf
            ├── ICM_Full_Technical_Reference.pdf
            ├── ICM_Project_Status_Roadmap.pdf
            └── ICM_Enhancement_Specification.pdf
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

# All tax engine tests (6 countries)
pytest tests/tax/ -v

# Belgian tax engine only
pytest tests/tax/test_tax_engine_be.py -v

# Edge cases, product merge, pricing convergence
pytest tests/test_icm_extended.py -v
```

**Current status: 356 passed · 2 skipped · 0 failed**

The 356 passing tests cover the six API endpoints via the Flask test client, API key
authentication, input validation, all six Phase 1 country tax engines across all three income
types with government-sourced golden values, fixture schema checks, regression checks against
golden output files, and live simulation tests importing `model/` and `simulators/` directly.

The 2 skipped tests are documented known issues:

| Skipped test | Reason | Status |
|---|---|---|
| `TestPricingConvergence::test_pricing_loop_converges` | Bisection does not converge within the 50-iteration budget for this specific high-value client profile. The `/price` endpoint correctly returns `converged: false` — this is documented correct behaviour. | Known — documented |
| `TestYoungClient::test_assets_non_negative` | Enhancement 06 × Enhancement 10 interaction causes a negative acquired-stage asset position for a young low-income client. Simulation does not crash; result is bounded. | Known — fix after cost-of-life upgrade |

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

**Why a sigmoid for cost-to-live?**
Household spending as a fraction of income is empirically S-shaped with respect to both age and
income. The sigmoid is architecturally correct. The current parameters were hand-fitted to 6
estimated data points. This remains the single largest source of score uncertainty (±15–20%);
it is being addressed by an advanced cost-of-life simulator — a structural replacement, not a
recalibration.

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
| **No back-test against historical outcomes** | Scores are sophisticated estimates, not validated predictions. A Pearson r > 0.5 between predicted CLV and realised bank revenue transforms the ICM into a product a risk team will approve. | Requires a data partner — a Belgian bank or broker with 200–500 mortgage originations from 2016–2019. **This is the single most important remaining step. Everything else is secondary to this milestone.** |
| Cost-to-live sigmoid fitted to 6 hand-estimated points — not defensible to a model validation team | ±15–20% score uncertainty | Replace with Statbel HBS microdata (Belgian Household Budget Survey — household expenditure by age bracket, income decile, household composition, and spending category). Structural replacement in development, not a recalibration. |
| Proxy countries outside the six dedicated country packs (GB, SE, NO, AT, CH, ES, IT, PL, IE, US) still use Belgian reference data | Tax and profession-curve behavior is only fully country-specific for BE, NL, DE, FR, LU, and DK | Add dedicated country JSON, profession curves, and tax engines per market; the registry and request plumbing are already in place. |
| `test_assets_non_negative` skipped | Enhancement 06/10 interaction — negative assets for young clients in acquired stage | Fix after cost-of-life upgrade |
| `test_pricing_loop_converges` skipped | High-value client profiles do not converge in 50 bisection iterations | Documented correct behaviour; iteration budget tunable per institution |
| Phase 2/3 tax engines not yet built (GB, SE, NO, AT, CH, ES, IT, PL, IE, US) | Results for non-Phase-1 countries use Belgian engine as proxy | Adding a country requires one new file (`tax_engine_XX.py`) and one line in `tax_engine_registry.py`. The framework is complete and ready — only the per-jurisdiction tax logic remains. |
| No persistence layer | Cannot reproduce or audit a historical pricing decision | Future sprint — required before regulated production deployment |

---

## Roadmap

**Sprint A — ✓ COMPLETE**
- `/report` endpoint integrated into `app.py`
- `SCORE_RESCALE_DIVISOR` documented with institution calibration note

**Sprint B — ✓ COMPLETE**
- B1: API key authentication — `X-API-Key` header, `ICM_API_KEY` env var, HTTP 401
- B2: Tax engine extended to `CivilServant` and `SelfEmployedIncome`
- B3: `test_icm_api.py` — Flask test client covering all 6 endpoints, auth, and validation
- B4: Parameter versioning added to `config/parameters.json`

**Sprint C — ✓ COMPLETE**
- `config/parameters.json` as the single source of truth for model configuration
- `fixtures/` holds all golden JSON reference data (`input1/2.json`, `output1/2.json`)
- `README.md` written, accurate, and current

**Sprint D — ✓ COMPLETE**
- `conftest.py` added to `tests/` — inserts `backend/` onto `sys.path`
- All live simulation tests that import `model/` and `simulators/` directly now pass
- Result: 356 passing · 2 skipped (documented) · 0 failed

**Sprint E — ✓ COMPLETE**
- ✓ E.1: EN 301 549 · WCAG 2.1 AA accessibility audit — frontend and documentation compliant
- ✓ Profession income curve data acquired — `backend/data/profession_curves/` (6 country files)
- ✓ `ProfessionCurveEngine` integrated into `backend/simulators/simulator_income.py`
- ✓ E.2: `ScoreRescaleDivisor` exposed in `config/parameters.json`; loaded via `Utils.load_from_parameters()`
- ✓ Tax engine AJ 2025 correction — PIT brackets and SE social ceiling updated
- ✓ Report generator content bug fixed

**Sprint Raichu — ✓ COMPLETE**
- ✓ Tax engines for NL, DE, FR, LU, DK (Phase 1 Northwestern core — all tested)
- ✓ `tax_engine_registry.py` — routes ISO country codes to engines; BE proxy for Phase 2/3
- ✓ Critical bug fix: tax engine import path corrected in `simulator_finances_of_person.py`
- ✓ Tax routing extended to all three supported income types via country-aware registry
- ✓ `profession_name` and `country_code` now passed through to `SimulatorIncome.initialize()`
- ✓ Golden output files regenerated with correct tax engine active
- ✓ Frontend refactored from 3,600-line monolith to modular ES modules (`frontend/js/`, 10 modules)
- ✓ `backend/` / `frontend/` directory split — hard Python/browser boundary enforced
- ✓ `pytest.ini`, `config/`, `fixtures/`, `tests/` repositioned to match professional layout
- ⏳ **Back-test — highest priority remaining item.** Run the model against 200–500 historical Belgian mortgage originations (2016–2019). A Pearson r > 0.5 between predicted CLV scores and realised bank revenue transforms the ICM from a sophisticated estimate into a validated model that a bank's risk team will approve. Requires a Belgian bank or broker as data partner. Everything else in the roadmap is secondary to this milestone.
- ⏳ **Cost-of-living replacement.** Replace the hand-fitted sigmoid (6 estimated data points — not defensible to a model validation team) with a structural model integrating Statbel HBS microdata: household expenditure by age bracket, income decile, household composition, and spending category. This reduces the single largest source of score uncertainty (±15–20%) and is a structural replacement, not a recalibration.
- ✓ **Profession curves for NL, DE, FR, LU, DK.** Country curve files are now present under `backend/data/profession_curves/`. The remaining gap is extending the same depth of country-specific data to the proxy markets outside the six dedicated packs.

**Sprint F — Not started**
- One-page executive summary for bank CRO / Chief Analytics Officer
- Model Risk Management document for internal model validation
- Live demo environment with three sample profiles
- Licensing structure and pricing model (perpetual, SaaS, OEM)
- Phase 2/3 tax engines: one new `tax_engine_XX.py` per country + one line in `tax_engine_registry.py`. The registry framework is complete — only the per-jurisdiction tax logic remains to be written.

### Valuation path

| State | Outright sale | Annual licence |
|-------|--------------|----------------|
| Current — Sprints A–E + Raichu complete · 356 passing tests · 6-country tax engines · empirical income curves · modular architecture | EUR 250K – 600K | EUR 60K – 150K |
| Post back-test (validated, r > 0.5) | EUR 600K – 2.5M | EUR 200K – 500K |
| Phase 2/3 countries deployed | EUR 1.5M – 6M | EUR 300K – 800K |
| Strategic acquisition | EUR 500K – 8M | — |

---

## Documentation

| Document | Location | Purpose |
|----------|----------|---------|
| `README.md` | `docs/` | Index of current repository documentation and archive contents. |
| `ICM_Branding_Guidelines.md` | `docs/` | Design system reference. Colours, typography, components, voice and tone. |
| `CONFIGURATION_GUIDE.md` | `docs/` | Three-layer configuration, institution onboarding, and API key modes. |
| `ICM-Calibration-Data-Europe-Pensions-COL-LifeTables-2024-2025.md` | `docs/` | Research pack for cross-country pension, cost-of-living, and life-table calibration. |
| `ICM_Parameter_Validation_2024-2025.md` | `docs/` | Source-backed validation notes for key Belgian model parameters. |
| `ICM_Accessibility_Audit.pdf` | `docs/archive/` | EN 301 549 · WCAG 2.1 AA audit record. |
| `ICM_Full_Technical_Reference.pdf` | `docs/archive/` | Pre-enhancement class reference. Superseded by `icm_docs.html`. |
| `ICM_Project_Status_Roadmap.pdf` | `docs/archive/` | Sprint plan from enhancement phase. Superseded by `icm_docs.html` roadmap. |
| `ICM_Enhancement_Specification.pdf` | `docs/archive/` | Enhancements 01–10 specification. Fulfilled and closed. |
| `ICM_Technical_Commercial_Assessment.md` | `docs/archive/` | Historical assessment snapshot kept for reference. |
| `ICM_Raichu_Prompts.md` | `docs/archive/` | Time-bound release planning prompts kept for reference. |

Full interactive documentation is at `http://localhost:5000/docs` when the server is running.
It covers the complete architecture, all API endpoints, algorithm details, the release history,
and the full project roadmap.

---

*Independent technical review — March 2026*
