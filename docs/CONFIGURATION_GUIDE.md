# ICM Institution Configuration Guide

**Version:** v1.6 · Raichu · March 2026  
**Applies to:** `config/institutions/{institution_id}.json`  
**Audience:** Developer teams and model risk teams at licensed institutions

---

## How the configuration system works

The ICM uses a three-layer parameter system:

1. **`config/parameters.json`** — the universal scaffold. Shared defaults and model-wide structure.
2. **`config/countries/{cc}.json`** — country-specific data merged per request from the incoming `country` field.
3. **`config/institutions/{institution_id}.json`** — institution overrides. Contains only the fields your institution wants to set differently. Every field you omit is automatically inherited from the country-merged default.

At request time, the server merges `default -> country -> institution`. The result is a complete,
valid parameter set specific to the client's country and the calling institution. No code changes
are ever needed to onboard a new institution — it is entirely file and environment variable driven.

---

## Country handling — what changes per country and what does not

The ICM supports multiple countries through two separate systems that operate independently of `parameters.json`:

**What changes automatically when a client's country is set (e.g. `"country": "NL"`):**
- **Tax calculation** — routes to the correct national engine (`tax_engine_nl.py`, `tax_engine_de.py`, etc.), applying that country's PIT brackets and social contributions
- **Profession income curve shape** — loads `professions_nl.json` (or DE, FR, LU, DK) for age-indexed income trajectories, so the growth curve reflects that country's labour market empirics

**What does NOT change per country and remains Belgian:**
- `ProfessionList` scalar fallbacks in `parameters.json` — specifically `IncomeWhenRetired` (Belgian pension floors), `GroupInsuranceEmployerFraction` (Belgian group insurance rates), and `AgeOfStart` per profession
- Actuarial life expectancy tables (`AgeList`) — Belgian StatBel data
- Cost-of-living floors — Belgian Statbel HBS calibration
- Profile allocation fractions — Belgian household savings behaviour

**Practical consequence:** For a Dutch or German client, the tax calculation and income curve shape are correctly national. The retirement income floor and group insurance fraction will use Belgian values as a fallback. This is a documented known limitation. For Belgian clients — which is the primary use case and the back-test dataset — everything is correct.

**Roadmap:** Country-specific `ProfessionList` scalar values (pension floors, group insurance fractions by country) will be added as part of the Phase 2/3 expansion, alongside the remaining profession curve files. The architecture already supports this — it requires adding country-specific parameter data, not code changes.

---

## Onboarding a new institution (step by step)

**Step 1 — Create the institution file**

Copy `parameters-configurable.json` to:
```
config/institutions/{institution_id}.json
```

The institution ID must be lowercase, alphanumeric, no spaces. Examples: `belfius`, `ing_be`, `kbc`, `bnp_paribas_fortis`.

Strip out any field you are not overriding — the file can be as short as three lines. Strip all `_note` and `_readme` keys before deploying (they are documentation only and are ignored by the server, but keeping them clean is good practice).

A minimal valid institution file looks like this:
```json
{
  "DiscountRatePerYear": 0.06,
  "ScoreRescaleDivisor": 85000,
  "CurrentAccountLiabilityRatePerYear": 0.085
}
```

An empty file `{}` is also valid — it means "use all defaults".

**Step 2 — Set the environment variable**

Add one line to your server's environment:
```
ICM_KEY_{INSTITUTION_ID_UPPER}=your-secret-api-key-here
```

Examples:
```
ICM_KEY_BELFIUS=bel-prod-a7f3k2...
ICM_KEY_ING_BE=ing-prod-x9m1p4...
ICM_KEY_KBC=kbc-prod-z2n8q7...
```

The key value can be any string. Use a long random string in production (minimum 32 characters recommended).

**Step 3 — Restart the server**

That is all. The server scans `config/institutions/` at startup, matches each file to its environment variable, and caches the merged parameters. No code changes. No registration in `app.py`. No database entries. The `GET /health` endpoint will list all registered institutions so you can verify the onboarding worked.

**Verification:**
```bash
curl http://localhost:5000/health
```
Expected response:
```json
{
  "status": "ok",
  "parameters_loaded": true,
  "institutions_registered": ["belfius", "ing_be"],
  "mode": "multi-institution"
}
```

---

## What happens if something is missing

| Scenario | Server behaviour |
|---|---|
| Institution file exists, env var set | Institution registered, merged parameters used |
| Institution file exists, **no env var** | File is ignored at startup. Institution is not registered. Requests with an unknown key return 401. |
| Institution file **does not exist**, env var set | Env var has no file to match against. Institution is not registered. |
| Institution file is empty `{}` | All defaults inherited. Institution is registered and functions normally. |
| Institution file contains only `_note` keys | Treated as empty. All defaults inherited. |
| Institution file has malformed JSON | Error logged at startup. Server falls back to defaults for that institution. |
| **No institutions registered at all** | Server runs in legacy single-key mode using `ICM_API_KEY` env var, or open dev mode if that is also unset. |

---

## Field reference

### Fields most institutions must set

| Field | Type | ICM Default | Description |
|---|---|---|---|
| `DiscountRatePerYear` | float | `0.10` | Your institution's hurdle rate / internal cost of capital. Drives all NPV discounting. Set to your WACC or internal ROE target. **Required before go-live.** |
| `ScoreRescaleDivisor` | float | `100000` | Divides raw EUR NPV into a dashboard index. Must be recalibrated to your client base. See calibration section below. **Required before go-live.** |
| `CurrentAccountLiabilityRatePerYear` | float | `0.05` | Overdraft rate charged on negative current account balances. Set to your published overdraft rate. |
| `AcquiredFactor` | float | `0.75` | Conservative multiplier on the historical back-cast. 0.75 = clients are assumed to have accumulated 75% of theoretical maximum. |

### Product rate fields

Each product in `ProductAtPrimaryList` and `ProductElsewhereList` has three rate-related fields:

| Field | Description |
|---|---|
| `RatePerYear` | The rate paid to / charged from the client. For assets: client earns this. For liabilities: client pays this. |
| `TransferRatePerYear` | Your internal FTP (Funds Transfer Price). The bank's margin = `TransferRate − ClientRate` for assets, and `ClientRate − TransferRate` for liabilities. This is the most important number for CLV scoring accuracy. |
| `FeePerYear` | Annual fee charged to the client in EUR. Direct revenue. |

**Important:** `TransferRatePerYear` is your institution's proprietary FTP and will vary by product maturity. The ICM default of 2% is a reasonable placeholder but should be replaced with your actual FTP curve values before the back-test.

### Fields you should not change

These fields are calibrated to Belgian national statistics and should only be changed if you are deploying the ICM for a different country's client base:

- `AgeList` — Belgian StatBel actuarial life expectancy tables
- `ProfessionList` — Belgian profession income growth rates
- `ProfileList` — Belgian household income allocation fractions
- `CostToLiveInMonthMinimum` — Belgian Statbel HBS cost-of-living floor
- `IncomeRetirementFraction` — Belgian pension system calibration

---

## Calibrating ScoreRescaleDivisor

The `ScoreRescaleDivisor` is the single most important calibration step before going live. Here is the process:

1. Run the ICM `/simulate` endpoint on a representative sample of 50–100 clients from your existing portfolio (use their real demographics and income — no mortgage project needed for this step).
2. Collect the raw `score` value from the `before` result for each client. This is the raw EUR NPV figure before rescaling.
3. Find the median raw score across your sample.
4. Set `ScoreRescaleDivisor` equal to that median value.

This ensures the median client in your portfolio scores approximately 1.0 on the ICM dashboard, giving your advisors an intuitive scale where anything above 1 is above-average and anything below 1 needs attention.

Do not use the default value of 100,000 in production — it was calibrated to the ICM development dataset, not your client base.

---

## Calibrating ObservedValuesList

This list powers the percentile ranking shown on the dashboard ("this client is in the 78th percentile of your portfolio"). To calibrate it:

1. Run `/simulate` on your full client base (or a representative sample of at least 100 clients).
2. Collect the raw `score` from the `before` result for each client.
3. Replace the `ObservedValuesList` array in your institution file with those raw score values.

Until you complete this calibration, the default distribution is used and percentile rankings will reflect the ICM development dataset rather than your portfolio.

---

## API key security

- Use a different API key for each environment (development, staging, production).
- Minimum recommended key length: 32 random characters.
- Rotate keys by updating the environment variable and restarting the server. No code changes needed.
- The API key is passed in the `X-API-Key` request header. It should never appear in request bodies or URLs.
- Never commit API keys to version control. Use `.env` files (excluded from git) or your infrastructure's secret management system.

---

## Making a request as an institution

Every API call that uses institution-specific parameters must include the `X-API-Key` header:

```bash
curl -X POST https://your-icm-server/price \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-institution-api-key" \
  -d '{
    "birthDate": "1985-06-15",
    "gender": "Male",
    "country": "BE",
    "incomeList": [{"type": "EmployeeSalary", "profession": "EMPLOYEE PRIVATE SECTOR", "amount": 4200, "fractionOfTime": 1.0}],
    "primarySavingsBal": 35000,
    "hasProject": true,
    "projectCredit": 280000,
    "projectOwnFunds": 40000,
    "projectRate": 0.03,
    "projectMonths": 300,
    "roe_target": 0.12
  }'
```

The `roe_target` field in `/price` requests lets each institution set their own ROE target per request, overriding the default of 14%. This means a bank can pass different ROE targets for different product categories or client segments without changing their institution file.

---

## Frequently asked questions

**Do I need to include every field in my institution file?**  
No. Include only the fields you want to override. The rest are inherited from the default automatically.

**If I include `ProductAtPrimaryList`, do I need all products?**  
Yes. Lists replace the entire default list, not individual entries. If you include `ProductAtPrimaryList`, include all six products (even the ones you are not changing), otherwise the missing ones will be absent from the simulation entirely.

**Can two institutions share an API key?**  
Technically possible but strongly discouraged. Each institution should have its own key so their configurations remain independent and auditable.

**Do I need to restart the server when I update an institution file?**  
Yes. Parameters are cached at startup. After changing an institution file, restart the server for the changes to take effect.

**What if I want to test changes without affecting production?**  
Create a separate institution file (e.g. `ing_be_staging.json`) with its own environment variable (`ICM_KEY_ING_BE_STAGING`). Use the staging key during testing and the production key in production.

**Can the ROE target be set per request rather than per institution?**  
Yes — pass `roe_target` in the `/price` request body. The institution file sets structural parameters (rates, fees, discount rate). The ROE target is a per-request operational decision.
