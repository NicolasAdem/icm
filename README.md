# Intertemporal Capital Model (ICM)

> A month-by-month lifecycle financial simulator that models an individual's complete wealth
> trajectory from career start to death, discounting all future cash flows to a single
> net-present-value score representing a bank's lifetime profit from that client relationship.

**Version:** Post-Enhancement Release (Enhancements 01–10 applied)  
**Score:** 8.1 / 10 (independent technical review, February 2026)  
**Stack:** Python 3.9+ · Flask REST API · ReportLab PDF · Single-file HTML frontend  
**Status:** Pilot-ready · Back-test pending (see [Roadmap](#roadmap))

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

Most retail bank credit models evaluate a mortgage in isolation — can this client repay this
loan? ICM asks a different question: **what is this client worth to the bank over their entire
lifetime?**

The model simulates a client from career start (typically age 25) to death, month by month,
accumulating the bank's discounted profit margin on every product the client holds — current
accounts, savings, investments, mortgages, credit cards. The result is a single NPV score: the
bank's expected lifetime profit from this relationship.

The mortgage is then evaluated *in context*: a client who will accumulate EUR 400K in savings
over the next 20 years is intrinsically more valuable than one who will not, independent of their
current income. ICM captures this. Most retail bank credit models do not.

A bisection pricing loop finds the **highest mortgage rate where ROE ≤ target** — the optimal
rate the bank should offer this specific client.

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
│ balances    │    │ (Before)    │    │ the loan    │
└─────────────┘    └─────────────┘    └─────────────┘
                                             ↓
                                   After − Before = loan NPV
                                   Bisection → optimal rate
```

### Separation of Concerns

| Module | Responsibility |
|--------|---------------|
| `simulator.py` | Orchestration — runs all three stages |
| `simulator_life_of_person.py` | Age, retirement, death, dependant events |
| `simulator_income.py` | Income growth, retirement transition, group insurance |
| `simulator_cost_to_live.py` | Monthly living expenses (sigmoid curve) |
| `simulator_product.py` | Individual financial product amortisation (4 liability types) |
| `simulator_finances_of_person.py` | Full monthly state, NPV scoring loop |
| `model/` | Data carriers, parameter loading, bisection algorithm |
| `engines/tax_engine_be.py` | Belgian 2025 personal income tax (EmployeeSalary) |
| `engines/report_generator.py` | Multi-page ReportLab PDF output |
| `engines/input_validator.py` | Request validation — no traceback ever returned to callers |

### Scoring Function

Each monthly bank profit margin is discounted to present value:

- **Assets:** `transfer_rate − asset_rate` (bank earns transfer rate, pays client asset rate)  
- **Liabilities:** `liability_rate − transfer_rate` (client pays liability rate, bank pays transfer rate)  
- **Discount:** `1 / (1 + r)^t` where `r` = monthly rate converted from 10% annual via `(1+r)^(1/12) − 1`

Raw EUR score is divided by `SCORE_RESCALE_DIVISOR` (100,000) to produce a dimensionless
dashboard index. A typical Belgian private-sector employee scores approximately 1.0–5.0.
**This divisor must be recalibrated per institution before licensing.**

---

## Setup

### Requirements

```
Python 3.9+
flask>=3.0.0
werkzeug>=3.0.0
reportlab>=4.0.0
pytest>=7.0.0
python-dateutil>=2.8.0
```

Install:

```bash
pip install -r requirements.txt
```

### Run the server

```bash
python app.py
```

Then open **http://localhost:5000** in your browser (the frontend is served from the root route),
or open `icm_frontend.html` directly as a file (`file://`) — CORS headers are set for both.

### Configuration

The model reads `parameters.json` at startup. It searches:

1. `resources/parameters.json`
2. `parameters.json` (project root)

The parameters file drives all country-specific behaviour: profession lists, income growth rates,
life expectancy tables, product rate defaults, cost-to-live minimums. See `/parameters` endpoint
for the loaded values.

---

## API Reference

All endpoints accept and return `application/json` except `/report` which returns `application/pdf`.
CORS is enabled for all origins.

### `GET /health`

Health check. Returns `{"status": "ok", "parameters_loaded": true}`.

---

### `GET /parameters`

Returns the loaded parameter configuration: profession list, income types, product definitions,
retirement age, discount rate.

---

### `POST /simulate`

Run a full three-stage simulation for a client profile.

**Request body:**

```json
{
  "birthDate": "1985-03-15",
  "gender": "Male",
  "dependants": 1,
  "dependantEvents": [{"age": 30, "count": 1}, {"age": 55, "count": 0}],

  "incomeList": [
    {"type": "EmployeeSalary", "profession": "EMPLOYEE PRIVATE SECTOR",
     "amount": 3500, "fractionOfTime": 1.0}
  ],

  "ingCurrentBal": 5000,
  "ingSavingsBal": 20000,
  "ingInvestmentBal": 0,
  "ingCreditBal": 0,

  "elsSavingsBal": 10000,
  "elsCreditBal": 0,

  "hasProject": true,
  "projectOwnFunds": 30000,
  "projectCredit": 200000,
  "projectRate": 0.025,
  "projectMonths": 240
}
```

**Response:** `acquired`, `before`, `after` summary objects, full `timeline` array,
and `wealthBefore`/`wealthAfter`/`wealthDelta` arrays for chart rendering.

---

### `POST /price`

Find the highest mortgage rate satisfying an ROE target (default 14%).

**Request body:** Same as `/simulate`, plus optional `roe_target` (float, e.g. `0.14`).

**Response:**

```json
{
  "optimal_rate_per_year": 0.031200,
  "optimal_rate_display": "3.1200 %",
  "roe_at_optimal_rate": 0.139987,
  "roe_target": 0.14,
  "iterations": 28,
  "converged": true,
  "simulation_after": { ... }
}
```

---

### `POST /simulate/scenarios`

Run three simultaneous projections (pessimistic / base / optimistic).

**Parameter adjustments vs. base:**

| Dimension | Pessimistic | Base | Optimistic |
|-----------|------------|------|-----------|
| Income growth/yr | Base − 0.5% | Base | Base + 0.5% |
| Cost-to-live growth/yr | Base + 1.0% | Base | Base − 0.5% |
| Discount rate/yr | Base + 1.0% | Base | Base − 1.0% |
| Asset growth rates | Base × 0.7 | Base | Base × 1.3 |
| Life expectancy | Base − 5 yr | Base | Base + 5 yr |

**Request body:** Same as `/simulate`.  
**Response:** `{"pessimistic": {...}, "base": {...}, "optimistic": {...}}`

---

### `POST /report`

Re-runs the full simulation and returns a multi-page PDF report.

**Request body:** Same as `/simulate`.  
**Response:** `Content-Type: application/pdf` — raw bytes, inline disposition.

*Note: authentication should be added to `/price`, `/simulate/scenarios`, and `/report`
before production deployment — see Sprint B1 in the roadmap.*

---

## Project Structure

```
/                           ← project root
├── app.py                  ← Flask API server (all 6 endpoints)
├── icm_frontend.html       ← Single-file frontend (real-time simulation + charts)
├── requirements.txt        ← Python dependencies
├── README.md               ← This file
│
├── model/                  ← Data layer (no simulation logic)
│   ├── __init__.py         ← Re-exports all public classes
│   ├── utils.py            ← Static helpers: rounding, classification, scoring
│   ├── model_simple.py     ← Input sub-models: Personalia, Income, Product, Project
│   ├── model_parameters.py ← Parameter models: Profession, Product, Age, Profile
│   ├── model_io.py         ← Input (with pre-processing), OutputResults, Output
│   └── model_bisection.py  ← Bisection algorithm for optimal rate search
│
├── simulators/             ← Simulation engine
│   ├── simulator.py        ← Orchestrator: runs all three pipeline stages
│   ├── simulator_finances_of_person.py  ← Monthly state, NPV scoring loop
│   ├── simulator_life_of_person.py      ← Age, retirement, death, dependants
│   ├── simulator_income.py              ← Income growth, group insurance
│   ├── simulator_cost_to_live.py        ← Living expenses (sigmoid curve)
│   └── simulator_product.py             ← Product amortisation (4 liability types)
│
├── engines/                ← Pluggable engine layer
│   ├── tax_engine_be.py    ← Belgian 2025 PIT (EmployeeSalary)
│   ├── report_generator.py ← ReportLab multi-page PDF generation
│   └── input_validator.py  ← Request validation for all POST endpoints
│
├── tests/                  ← Test suite (69 tests across 3 files)
│   ├── test_icm_regression.py   ← 25 regression tests vs. known-good output1.json
│   ├── test_icm_extended.py     ← 19 edge-case tests (Enhancement 10 product merge)
│   └── test_tax_engine_be.py    ← 25 Belgian tax engine tests with golden values
│
├── additionals/            ← Reference fixtures and configuration
│   ├── parameters.json     ← Model configuration (professions, rates, life tables)
│   ├── input1.json         ← Reference input fixture
│   └── output1.json        ← Known-good reference output
│
└── docs/                   ← Project documentation
    ├── ICM_Technical_Commercial_Assessment.docx  ← Full 8.1/10 technical assessment
    ├── ICM_Project_Status_Roadmap.docx           ← Sprint plan and file hygiene guide
    ├── ICM_Full_Technical_Reference.pdf          ← Appendix A: complete API reference
    └── archive/
        ├── ICM_Enhancement_Specification.pdf     ← Fulfilled specification (historical)
        └── main_price.py                         ← Legacy pricing script (superseded)
```

---

## Running the Tests

```bash
# All 69 tests
pytest tests/ -v

# Regression suite only (fastest — compares against output1.json)
pytest tests/test_icm_regression.py -v

# Belgian tax engine only
pytest tests/test_tax_engine_be.py -v

# Edge cases and Enhancement 10 product merge logic
pytest tests/test_icm_extended.py -v
```

All 69 tests should pass. If `parameters.json` or `output1.json` are not found, regression tests
will skip with a clear message.

---

## Key Design Decisions

**Why intertemporal NPV?**  
Standard credit scoring asks "can this client repay?" ICM asks "is this client valuable?" A
young civil servant with a 30-year mortgage and predictable salary growth may score lower on
credit risk but higher on lifetime value than a high-income freelancer.

**Why three simulation stages?**  
The Acquired stage calibrates starting balances from scratch using only the client's current
income and profession — without it there is no principled way to know what products they should
hold today. The Before/After split enables clean NPV attribution of the mortgage's impact.

**Why bisection for pricing?**  
The relationship between rate and ROE is monotonic but not analytically invertible (it depends on
the full 40-year simulation trajectory). Bisection converges to 1 basis point precision in ≈30
iterations, which completes in under 30 seconds.

**Why a sigmoid for cost-to-live?**  
Household spending as a fraction of income is empirically S-shaped with respect to both age and
income level. The sigmoid is architecturally correct; the current parameters were hand-fitted to
6 estimated data points and should be recalibrated against the Belgian Household Budget Survey
(Statbel). This is the largest single source of score uncertainty.

**Why Belgian tax engine first?**  
Belgium has a fully documented, publicly available 2025 tax structure with a strong employer
social security contribution (NSSO 13.07%) that materially affects net take-home pay. The
engine is designed as the reference implementation for a multi-jurisdiction registry — adding
the Netherlands, Germany, or France requires implementing one new module against a standard
interface.

---

## Known Limitations

| Limitation | Impact | Fix |
|------------|--------|-----|
| Cost-to-live sigmoid hand-fitted to 6 points | ±15–20% score uncertainty | Calibrate vs. Belgian HBS microdata (Statbel) |
| No back-test against historical outcomes | Scores are estimates, not validated predictions | Requires 200–500 historical mortgage clients |
| Tax engine: EmployeeSalary only | CivilServant/SelfEmployed use flat weight | Sprint B2 (2 hrs) |
| No API authentication | /price, /simulate/scenarios, /report are open | Sprint B1 (3 hrs) |
| Belgium only | Not deployable in NL, DE, FR without new tax engine + parameters | Phase 3 (15–30 months) |
| No persistence layer | Cannot reproduce a historical pricing decision | Sprint B4 + persistence work |
| SCORE_RESCALE_DIVISOR hard-coded | Index not calibrated to institution's portfolio | Expose in parameters.json |
| No integration tests for /price, /report | These endpoints are manually tested only | Sprint B3 (2 hrs) |

---

## Roadmap

The project is between **Step 1** (perfect the model) and **Step 2** (file hygiene). Step 3
(outreach) should not start until Steps 1 and 2 are complete.

**Sprint A — Close the Loop (½ day) — COMPLETE**
- ✓ `/report` endpoint integrated into `app.py`
- ✓ `SCORE_RESCALE_DIVISOR` fully documented with institution calibration note
- ✓ `StartedWorking` event fix confirmed and commented

**Sprint B — Production Basics (1–2 days)**
- Add API key authentication to `/price`, `/simulate/scenarios`, `/report`
- Extend tax engine to `CivilServant` and `SelfEmployedIncome`
- Add integration tests for all three protected endpoints
- Add parameter versioning key to `parameters.json`

**Sprint C — File Hygiene (½ day)**
- Write `README.md` ← *you are here*
- Delete obsolete PDFs and archive superseded scripts
- Fix `__pycache__` in Git tracking
- Verify and pin `requirements.txt`

**Sprint D — Calibration (weeks, requires data partner)**
- Calibrate cost-to-live sigmoid against Belgian Household Budget Survey
- Back-test on 200–500 historical mortgage clients (2016–2019 originations)
- Measure Pearson *r* between predicted CLV score and realised 5-year revenue

**Sprint E — Go to Market (after A–C, D strongly recommended)**
- Non-technical one-pager for bank CRO / Chief Analytics Officer
- Model Risk Management (MRM) document for internal model approval
- Demo environment with live API and three sample client profiles
- Licensing structure and pricing model

**Valuation path:**

| State | Outright sale | Annual licence |
|-------|--------------|---------------|
| Current (post all enhancements) | EUR 250K – 600K | — |
| + Back-test validated | EUR 600K – 2.5M | EUR 200K – 500K |
| + NL + DE deployed | EUR 1.5M – 6M | EUR 300K – 800K |
| Strategic acquisition | EUR 500K – 8M | — |

---

## Documentation

| Document | Location | Purpose |
|----------|----------|---------|
| `ICM_Technical_Commercial_Assessment.docx` | `docs/` | Full 8.1/10 technical + commercial assessment. Start here for investors and banks. |
| `ICM_Project_Status_Roadmap.docx` | `docs/` | Sprint plan, file inventory, step-by-step operational guide. Update as work progresses. |
| `ICM_Full_Technical_Reference.pdf` | `docs/` | Appendix A: complete reference for every class, method, and attribute in the model layer. Essential for new developers. |
| `ICM_Enhancement_Specification.pdf` | `docs/archive/` | Original specification for Enhancements 01–10. Fulfilled and closed. |

---

*Independent technical review — February 2026*