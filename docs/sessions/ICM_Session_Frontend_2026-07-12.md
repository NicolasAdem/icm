# ICM Session Report — Frontend Revision & Integration Verification (ζ)
**Date:** 2026-07-12 · **Scope:** residual register item #1 (frontend behaviour audit), full backend integration verification, demo persona construction, founder walkthrough.

---

## 1. Session verdict

Residual register item #1 is **closed at the code level**: all 9 JS modules + HTML line-audited, every form→API→screen path verified against a live server, the two new form fields (Current Rent / Borrower Segment) proven to change model output end-to-end. One item remains open by nature: a **human browser click-through on Windows** (scripted in `docs/FRONTEND_GUIDE.md` §6) — code-level verification cannot replace eyes on pixels.

## 2. Incident: calendar-fragile golden fixtures (pre-existing, detonated today)

The uploaded repo's suite showed **134 failures** in this sandbox before any change. Root cause: golden fixtures encode their generation date because `Utils.get_date_of_today()` feeds month-precise age. Fixture 2's client is born on the 12th; today is July 12, so her month-age ticked +1 and every balance drifted ~0.4%. **Proven by bisection: clock frozen to 2026-07-11 → 0 mismatches; 2026-07-12 → 134.** The Windows suite would show the same failures today. Fixture 1 (DOB day 21) would follow on July 21.

**Fix (no golden regeneration):**
- `tests/fixtures/golden_reference_date.txt` (new) holds the goldens' reference date, `2026-07-11`.
- `tests/conftest.py` exports it as `ICM_TODAY_OVERRIDE` for the test session (a pre-set env var wins, for deliberate date testing).
- `Utils.get_date_of_today()` honours the override (env var never set in production; unparseable values ignored).
- `regenerate_golden.py` pins the clock during regeneration and rewrites the pin file **after** both goldens write successfully.
- `tests/test_golden_clock_pin.py` (new, 5 tests) guards the mechanism.

## 3. Frontend findings & fixes

| File | Change |
|------|--------|
| `frontend/js/ui.js` | "Net Worth Today" computed from declared form balances. Previously showed `before.assets + before.liabilities` — the **discounted end-of-life** state (a debt-free client with €7.5k displayed as −€201K). Neither API block qualifies: `before` is terminal, `Acquired` is a back-cast excluding declared liabilities. |
| `frontend/js/chart.js` | (a) Net-worth view: shared milestone axis — Before/After were stretched independently, misaligning milestones by up to **10% of chart width** (measured); now 0.00%. (b) Tooltip rebuilt on a hover model of actually-plotted points — it previously indexed the raw timeline in every view, showing wrong values in the default view. (c) Both charts: axis top anchored ≥ 0 so all-negative trajectories (Patrick's After curve) no longer clip. |
| `frontend/js/main.js` | Country dropdown syncs from `/parameters.supportedCountries` (was frozen at 6 of 11 calibrated countries; GB/SE/NO/AT/CH unreachable). ICMSelect's MutationObserver re-renders the branded widget automatically. |
| `frontend/js/payload.js` | Date-fallback path formats via local date parts; `toISOString()` produced an off-by-one DOB in any timezone ahead of UTC. |
| `frontend/icm_frontend.html` | CLV table subtitle now states its asset/liability columns are discounted end-of-life totals. Added "Example Clients" preset bar. |
| `frontend/css/icm.css` | Right panel scrolls when content exceeds the viewport (was `overflow: hidden` — with Windows display scaling the results tabs were pushed below the fold, unreachable); chart height shrinks at ≤900px/≤760px viewport heights. Preset-bar styling. |
| `frontend/js/main.js` (2nd pass) | One-click example-client presets (John/Patrick/Marie/Karim/Reset) that fill the form, sync all widgets, and run immediately — profiles mirror `FRONTEND_GUIDE.md` §4 exactly (deltas re-verified to the euro against the live server). Project toggle refactored into a `setProjectOn()` setter. |
| `frontend/js/widgets.js` | New `calSetDate(iso)` export so presets keep the calendar widget's internal state in sync. |
| `frontend/icm_frontend.html` + `frontend/js/main.js` (3rd pass) | Default profile replaced with a neutral baseline (41, average employee €3,200/mo, debt-free, €100k diversified) — the old default mirrored the heavily indebted fixture-1 client and greeted every first-time viewer with a plunging curve. Trajectory verified live: ~€281k at retirement, ~€19k at death. Boot income row now uses the server's real aggregate profession name (closes the "Accountant €2,600" surprise, item 1b). |

## 4. Integration verification (live server, exact browser payloads)

- **Contract:** every field `payload.js` sends matches a `data.get(...)` in `app.py`; every field `ui.js`/`chart.js` reads exists in live `/simulate`, `/price`, `/simulate/scenarios` responses (zero misses). All `getElementById` references resolve (both pages).
- **New fields:** same renter — delta **+€393k** (FTB, rent unstated → imputed), **+€765k** (rent €950 stated), **−€419k** (BTL, no offset). OTHER + rent unstated → no offset. All per Item-11 spec.
- **Errors:** validation returns `errors[]` of strings; the frontend's `e.msg || e` renders them correctly. Unsupported country → readable 400. Age < 25 → readable 400 (model floor `AgeOfStart`).
- **Auth:** `/price` & `/scenarios` require `X-API-Key`; `/simulate` deliberately open — documented and pinned by `test_icm_api.py` / `test_score_rescale_divisor_flask.py`. Flagged for a conscious decision before any public deployment.

## 5. Demo personas (live numbers, reproducible from `FRONTEND_GUIDE.md` §4)

| Persona | Delta | CLV B→A | Optimal rate |
|---|---|---|---|
| John, 26, Mechanical Engineer, FTB, rent €800 | **+€662k** | 0.14→0.44 | **1.10%** |
| Patrick, 58, Warehouse Worker, FTB | −€7.7k (retirement wealth −€150k after) | −0.03→0.13 | 1.40% ⚠ |
| Marie, 34, Specialist Doctor, 2 deps, FTB | +€470k | 0.78→1.13 | 1.65% |
| Karim, 45, Accountant, BTL | −€222k (client) | 0.29→0.33 | 3.18% |

⚠ Patrick's converging price is the disclosure moment: ICM is a value model, not a credit-risk model — no default simulation. The wealth trajectory is the affordability signal; the limitation is in `MODEL_THEORY.md`.

## 6. State of the suite

`2,108 passed / 9 skipped / 798 subtests` after all changes (previous baseline + 5 new guard tests). Goldens untouched. All 10 JS modules pass `node --check`.

## 7. Carried forward

1. **Human browser click-through on Windows** (script in guide §6) — the last mile of residual item #1. Founder-reported symptom "cannot reach Wealth/Timeline/Breakdown tabs" root-caused to the scroll bug (fixed); re-verify visually.
1b. Founder-reported "default profile becomes Accountant €2,600": when `/parameters` loads, the static default profession (not a server name) is replaced by the first server profession alphabetically. Root cause noted; the default preset now uses the server's real aggregate name 'Employee Private Sector (aggregate)'. The boot-time default row in `main.js` still uses the static name and self-corrects on parameter load — cosmetically harmless, candidate for a later tidy-up.
2. `/simulate` auth posture: decide before any non-localhost deployment.
3. Golden fixture DOBs (days 12 & 21) remain calendar-sensitive **only** for anyone running with `ICM_TODAY_OVERRIDE` unset outside pytest — regen on any future intentional model change will refresh the pin automatically.
4. Optimal-rate absolute levels await revenue-data calibration (unchanged claim discipline).
