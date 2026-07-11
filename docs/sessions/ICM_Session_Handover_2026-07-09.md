# ICM — Session Handover (2026-07-09)

Paste this document into a new chat to continue work on the Intertemporal
Capital Model. It supersedes ICM_Session_Handover_2026-07-07.md, which
remains the reference for the B8/C13 model background — read it alongside
this one. Repo: https://github.com/NicolasAdem/icm — working copy at
C:\dev\icm. Session-start ritual unchanged: upload a zip (skip
.git/__pycache__/.pytest_cache/venv/.env/media; extract with Python
zipfile normalizing '\\' to '/').

Suite state at handover (Linux sandbox, Python 3.12): 2,100 passed,
8 skipped (2 documented known issues + 6 environment-dependent:
Frankfurter API, ICM_API_KEY auth, CN boundary, hypothesis when absent),
798 subtests, synthetic validation 5/5, sample-book backtest byte-identical
(mean delta 0.0585, 90% positive). +13 tests vs the 2026-07-07 baseline
(new guard file). GOLDENS NOT TOUCHED this session. VERIFY THE WINDOWS
SUITE AND COMMIT/PUSH FIRST.

## What this session was

A full-codebase bug sweep ("any bugs must get out"), requested before
resuming the outreach-materials work. Static analysis (pyflakes), a close
read of the engine core (CoL curve, finances, product, bisection, income
semantics, tax registry), dynamic smoke tests of all HTTP endpoints and
the complete backtest kit, config cross-checks across all 11 country
files, and frontend syntax + contract checks. Verified clean: bisection,
simulator_product (all four liability branches traced), C13 curve wiring
and net-income semantics, config consistency, currency fallbacks, segment
stamping, edge-case probe (anomalies = documented viability-frontier
behavior, not bugs).

## Bugs found and fixed (all with guards, zero output changes)

1. LIVE-PIPELINE RENT/SEGMENT GAP (functional). InputProject has carried
   current_monthly_rent (item-11 priority-1 rent source) and borrower_type
   since the counterfactual-rent audit, and the backtest CSV path sets
   both — but app.py never read them from HTTP requests and the frontend
   never sent them. Through the web UI: FTBs could only get imputed rent,
   the OTHER segment silently got NO offset (the exact bias class item 11
   removed), BTL could not be declared. Fixed: `currentMonthlyRent` and
   `borrowerType` accepted by the API (validated in input_validator.py,
   parsed in _build_input), sent by payload.js, exposed as form fields
   (Current Rent / mo + Borrower Segment select with Auto-infer default).

2. BTL-BY-DEFAULT FORM BUG (functional). icm_frontend.html shipped
   projectRentFuture with value="375" — every default-form client declared
   rental income, so _resolve_borrower_segment inferred BTL, silently
   disabling the counterfactual rent offset and applying BTL attach rates
   to what users believed was an owner-occupied simulation. Fixed:
   default 0 (owner-occupied), tooltip explains the BTL trigger.

3. SILENT SCORING-MODE FALLTHROUGH (closed a current-state.txt backlog
   item). _calculate_present_value routed any unrecognised
   definition_of_score to the balance branch with no error — a typo would
   silently score balances instead of bank profit. Now whitelisted:
   "SumOfPotentialProfit" (forward CLV pass) and "Potential" (acquired
   balance pass — the whitelist immediately surfaced this third caller in
   simulator.py, which had been reaching the balance branch by fallthrough
   since the Java port; it is now a documented mode, not an accident).
   Unknown values raise ValueError.

4. regenerate_golden.py ARGV FOOTGUN. The script ignored argv, so
   `--help` (a documented environment gotcha) silently regenerated BOTH
   goldens. Any argument now prints usage and exits without touching
   fixtures (-h/--help exit 0, anything else exit 2). Stale usage paths
   in its docstring fixed (script lives at repo root, not docs/archive).

5. STALE / CONTRADICTORY DOCS. Fixed: flag-default docstrings in
   simulator_finances_of_person.py and model_parameters.py (said "default
   false, goldens unchanged" — the flag ships TRUE since item 14);
   README.md header (was "768 passing, April 2026, partnership agreed"),
   the sigmoid design-decision paragraph (retired story), Known
   Limitations table (claimed ES/IT/PL/IE/US tax engines "not yet built"
   — all 31 engines exist; the real gap is country config packs), roadmap
   (C13 marked complete), and the valuation table (REPLACED with the
   agreed honest positioning — no licensing-value claims before the
   correlation exists); docs/README.md test count; current-state.txt
   fully rewritten (C13 was still listed as the top open modelling item,
   revenue/EV section removed per honest positioning).

Guard file: tests/test_api_rent_segment_passthrough.py — 13 tests pinning
all of the above (API passthrough end-to-end, validator rejections,
frontend parses like the state.js guard pattern, fixture-hash check that
regenerate_golden --help is inert, scoring-mode whitelist).

## Files changed this session

- app.py (parse currentMonthlyRent/borrowerType in _build_input)
- backend/engines/input_validator.py (validate both fields)
- backend/model/model_parameters.py (docstring)
- backend/simulators/simulator_finances_of_person.py (docstring +
  scoring-mode whitelist; mode computed once per call)
- frontend/icm_frontend.html (rent-future default 0; two new fields)
- frontend/js/payload.js (send both fields)
- regenerate_golden.py (argv guard, usage fix)
- README.md, docs/README.md, current-state.txt (truth updates)
- + tests/test_api_rent_segment_passthrough.py (NEW)
- + docs/ICM_Session_Handover_2026-07-09.md (this file)

## Still open (unchanged priorities)

1. Materials alignment remainder — outreach PDF §6 language check,
   DataSpec adds current_monthly_rent + borrower_type (the API now
   accepts both, so the spec ask is consistent), icm_docs.html API
   reference should document the two new request fields.
2. Insurance fees (A1): Assuralia/sector figures for MLI + home insurance.
3. Target list: 8-10 BE/NL institutions, named entry points.
4. Backlog: persistence layer; MODEL_THEORY.md; move_to_next_month
   refactor; _merge_products("redit") explicit list; delete
   backend/data/currency_middleware.py.bak.

## Environment gotchas (additions to the 07-07 list)

- regenerate_golden.py now REFUSES all arguments — run bare from icm/.
- test_api_rent_segment_passthrough.py runs regenerate_golden.py as a
  subprocess twice (fixture-hash guard); adds ~2 s to the suite.
- _get_parameters_for_request() reads flask.g — tests calling it need
  app.test_request_context().
