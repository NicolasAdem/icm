# ICM Frontend — Founder's Guide

*Written 2026-07-12, from the code and from live runs against the backend. Companion to `MODEL_THEORY.md` (the validator-grade document); this one is for the person giving the demo.*

---

## 1. What the screen is, in one paragraph

The frontend is a single page (`icm_frontend.html`) that does exactly one thing: it collects a client's financial life on the left, sends it to the Flask backend, and shows the simulated consequences on the right. There is no logic hiding in the page — every number you see was computed server-side by the same engine the back-test uses. The page is nine small JavaScript modules; if you remember only one thing, remember this flow: **form → `payload.js` (packs the JSON) → `api.js` (sends it) → `ui.js` + `chart.js` (draw the answer)**.

## 2. The left panel — what each input means to the model

**Date of birth.** Not cosmetic — the model computes the client's age to the month and anchors every profession income curve at age 25 (`AgeOfStart`). This is also a hard floor: **the model refuses clients younger than 25**, with a clear error. A 24-year-old rocket scientist cannot be simulated yet; that is a design decision (curves are calibrated from career start), not a bug.

**Country.** The dropdown now fills itself from the server's list of fully-calibrated countries (dedicated tax engine + dedicated profession curves — 11 today). Before this session it was frozen at the 6 countries hard-coded in the HTML.

**Income streams.** Each stream has a type, a profession, and a monthly amount **at career start**. For curve professions (employee / self-employed / civil servant) the amount is scaled along the empirical age-income curve for that profession — this is where "John's curve is steep, Patrick's is flat" physically lives. The suggested amount that appears when you pick a profession is the curve's own career-start value.

**Balances.** "At primary" = at the bank being scored; "elsewhere" = at competitors. The model treats money elsewhere as winnable.

**Current Monthly Rent + Borrower Segment** (the two fields added in the July bug sweep, now verified end-to-end). If the client rents today and buys a home, the mortgage payment *replaces* rent — ignoring that would make every mortgage look like a pure cost. Stated rent → exact offset. FTB with rent left at 0 → the model imputes a rent from the property value. OTHER with rent 0 → no offset. BTL → no offset at all (an investor keeps paying their own housing). Live verification today: the same renter's lifetime delta moved from **+€393k (imputed)** to **+€765k (stated €950 rent)** to **−€419k (BTL)**. These fields matter enormously.

**The project toggle.** Off = simulate the client's life as-is ("Before"). On = also simulate life with the mortgage ("After"). The entire product is the difference between those two lives.

## 3. The right panel — what each output means

**Net Worth Today** — now literally the declared balances you typed (assets minus credit). *This was the biggest fix of the session: it previously showed the discounted end-of-life balance of the no-project run, so a debt-free client with €7.5k displayed as "−€201K".*

**Retirement Wealth · No Project / With Project** — the client's net wealth at their retirement event, in each life.

**Lifetime Net Impact** — the headline: how much richer or poorer the project makes the client over their whole life (rent offset included).

**Optimal Rate** — from `/price`: the lowest mortgage rate at which the bank still meets its ROE target (14% default) on this client's *whole relationship*, found by bisection. A valuable client can be won at a sharp rate because the rest of the relationship carries the return.

**The chart.** Blue = life without the project, orange = with. Both curves are drawn on a shared milestone axis (fixed this session — they used to be stretched independently, offsetting every milestone by up to 10% of the chart width). The vertical gap between the curves at any milestone is the project's true effect at that moment. The tooltip now shows the values of the points actually plotted.

**Tabs.** *Wealth* = milestone table + CLV summary (the CLV table's asset/liability columns are discounted end-of-life totals — now labelled as such). *Timeline* = every snapshot the simulator emitted, including "Acquired," the model's back-cast of what the client should have accumulated since 25. *Breakdown* = asset composition at death. *Scenarios* = optimistic / base / pessimistic bands (appears after you press Scenario Analysis).

## 4. The four demo clients — stories that show every mechanism

**You no longer need to type them: the "Example Clients" bar at the top of the form loads each profile with one click and runs it immediately** (John · 26, Patrick · 58, Marie · 34, Karim · 45, plus Reset). The field values below are what each button fills in — kept here so you can verify or vary them.

### John, 26 — the client the bank should fight for
*Mechanical Engineer, €3,100/mo, renting €800, FTB. Assets €19k. Buys €250k + €25k own funds, 25y at 3.1%.*
DOB 2000-02-10 · dependants 0 · Current Rent 800 · Segment FTB.
**Result:** lifetime delta **+€662k**; wealth at death €306k → €965k; CLV 0.14 → 0.44; **optimal rate 1.10%** — the lowest of all four. *The story:* his profession curve is steep, so his future deposits, savings and cross-sell carry the relationship; the pricing engine says the bank can nearly give the mortgage away and still hit 14% ROE on the whole relationship. This is the client competitors will steal if the bank prices him like an average file.

### Patrick, 58 — the curve that drops
*Warehouse Worker, €2,100/mo, renting €650, €7.5k in assets. Wants €180k + €15k own funds, 20 years — until age 78.*
DOB 1968-05-20 · Current Rent 650 · Segment FTB.
**Result:** without the project his retirement wealth is barely positive (+€16k) and his end-of-life wealth is deeply negative (−€188k) — a flat income curve plus post-retirement living costs. **With the mortgage, retirement wealth collapses to −€150k.** Lifetime delta −€7.7k. *The story:* the wealth curve IS the affordability warning — you can point at the exact milestone where his line dives. **Important honesty point:** `/price` still converges (1.40%) because ICM is a *value* model, not a *credit-risk* model — it does not simulate default. The disclosed answer at a demo: "the ICM ranks relationship value; the wealth trajectory is the affordability signal a human credit officer reads; default risk is the bank's existing scorecard's job." This limitation is already in `MODEL_THEORY.md`.

### Marie, 34 — the whole-relationship client
*Specialist Doctor, €6,800/mo, 2 dependants, renting €1,200, €74k in assets. Buys €400k + €80k own funds, 25y.*
DOB 1992-01-15 · dependants 2 · Current Rent 1200 · Segment FTB.
**Result:** delta **+€470k**, CLV 0.78 → 1.13 (the highest absolute CLV of the four), optimal rate 1.65%. *The story:* the €400k loan ties up more bank capital than John's, so her optimal rate is a touch higher despite her wealth — the model prices the *relationship*, not the person's prestige. Her dependants raise the cost-of-living floor and the model absorbs that too.

### Karim, 45 — the buy-to-let counter-example
*Self-employed Accountant, €4,200/mo, existing €120k mortgage, €88k liquid + €50k invested. Buys a €220k rental (BTL) yielding €1,100/mo, 20y at 3.4%.*
DOB 1981-03-08 · Segment BTL · Expected Future Monthly Rent 1100 · Current Rent 0.
**Result:** the rent offset correctly does NOT apply (he's an investor, not replacing his own rent); CLV up only +0.03; **his own lifetime wealth falls by €222k** (the rental yield doesn't cover the financing); optimal rate **3.18%** — triple John's. *The story:* the model distinguishes what's good for the bank from what's good for the client, and prices a thin relationship honestly. Also your proof that the BTL branch, the `projectRentFuture` field, and the segment field all work.

**The one-slide summary:** four clients, same bank, optimal rates 1.10% / 1.40% / 1.65% / 3.18% — per-client pricing from simulated lives. (Say out loud at any demo: rates are *relative ranking signals* until `ScoreRescaleDivisor` and transfer rates are recalibrated on real revenue data — that is exactly what the back-test is for. Claim discipline holds.)

## 5. What was found and fixed this session

| # | Finding | Severity | Fix |
|---|---------|----------|-----|
| 0 | Golden fixtures encoded their generation date; on any day-of-month ≥ a fixture DOB's day the suite failed (134 failures on 2026-07-12, zero code changes) | Suite-breaking | Clock pinned via `golden_reference_date.txt` + `ICM_TODAY_OVERRIDE`; regen script keeps them in sync; 5 guard tests. Goldens untouched. |
| 1 | "Net Worth Today" showed the discounted end-of-life balance (debt-free client displayed as −€201K) | Demo-killing | Header now computes the declared position from the form fields |
| 2 | Net-worth chart drew Before/After on independent x-scales — milestones misaligned by up to 10% of chart width | Demo-visible | Shared milestone axis; alignment now exact (verified numerically) |
| 3 | Chart tooltip mapped the mouse onto the timeline regardless of view — wrong values in the default view | Demo-visible | Tooltip reads the points actually plotted |
| 4 | All-negative charts clipped above the top edge (Patrick's After curve!) | Demo-visible | Axis top anchored at ≥ 0, both charts |
| 5 | Country dropdown frozen at 6 of 11 supported countries | Feature gap | Dropdown syncs from `/parameters` |
| 6 | Date fallback path used UTC formatting — off-by-one DOB in Belgian timezone | Latent | Local-date formatting |
| 7 | Right panel could not scroll (`overflow: hidden` on body, layout, and panel) — on short effective viewports (Windows display scaling!) the Wealth/Timeline/Breakdown tabs were pushed below the fold, unreachable | Demo-killing | Panel scrolls when content doesn't fit; chart shrinks on short viewports |
| 8 | No way to load a known-good client — the default profile is a heavily indebted real file (€215k outstanding credit), so the first thing anyone saw was a plunging curve with no story attached | Demo-usability | "Example Clients" preset bar: one-click John/Patrick/Marie/Karim/Reset |

Verified this session, no change needed: every form field reaches the API under the exact name `app.py` reads; every field the UI renders exists in all three endpoint responses; validation errors and auth errors surface readably; `/simulate` being key-free while `/price` and `/scenarios` require the key is the documented, test-pinned design.

## 6. Ten-minute demo script

1. Start the server (`python app.py` from `C:\dev\icm`, `.env` in place), open `http://localhost:5000`.
2. The default client loads and simulates automatically — a neutral 41-year-old average employee, debt-free with modest diversified savings. His curve rises gently to ~€281k at retirement, then draws down to roughly zero at death: a life that simply works, and the calm baseline every story starts from. (Toggle the project on to see how a mortgage bends even a neutral life.)
3. Click **John · 26**. Watch the delta and the 1.10% optimal rate. Tell his story.
4. Click **Patrick · 58**. The same screen now tells the opposite story — the After curve dives at retirement. This one-click flip is the strongest 30 seconds of the demo.
5. Marie for the whole-relationship pitch; Karim if the audience includes anyone who'll ask about BTL.
6. Press Scenario Analysis on Marie — the uncertainty band answers "what if you're wrong about growth?" before anyone asks it.

*Before the first real demo: click through this script once yourself on Windows — the residual register's 10-minute browser walkthrough is now scripted, but a human still has to do it.*
