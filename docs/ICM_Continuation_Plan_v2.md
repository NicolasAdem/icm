# ICM — Continuation Plan v2 (post Sessions 0–D)
Replaces the earlier roadmap document. Built for FRESH chats: every prompt below is
self-contained. This conversation is near its practical context limit — start each
remaining session as a NEW chat, paste the prompt, attach the listed files.

## Current state (carry this into any new session)
- Suite: ~1,990+ green. Currency layer exhaustive & invariant-by-construction.
  Regression goldens shape-tested (regeneration-proof). Conservation property test
  active (derived identity, counted tolerance €0.04/mo, deterministic repro of the
  overdraft defect it found). Five commercial tax engines (BE/NL/DE/FR/LU)
  independently calibrated: 34/34 external points green, all unit suites reconciled
  with hand-derived statute values (non-circular: independent re-implementations
  matched engines 19/19 to the cent). RU statute-correct.
- Provenance corrections made: §32a-2025 constants are 932.30 / 176.64 / 1,015.13 /
  10,911.92 / 19,246.67 (continuity-proven; update the German row in
  PARAMETER_PROVENANCE.md if not yet done).
- Methodology that must survive into every session: prove with arithmetic before
  changing anything; fix modules not tests unless the test is proven wrong; never
  copy engine output into expectations (re-derive independently); hermetic tests;
  pyright 0 errors on changed files; BE-affecting changes trigger
  regenerate_golden.py with a reviewed diff.

## Remaining work: 3 sessions (D-close, E, F). Then maintenance cadence.

### SESSION D-CLOSE (short) — finish the scoring-path audit
Attach: simulator_finances_of_person.py (CURRENT version), app.py,
input_validator.py, test_icm_api.py, ICM_Session_D_Audit.md (the audit report).
Prompt:
```text
CONTEXT: ICM, Python/Flask retail-bank pricing simulator, ~2,000 green tests,
repo under icm/, tests run from project root via python -m pytest icm/tests/.
A prior session audited the pricing path and produced ICM_Session_D_Audit.md
(attached) with open items FND-SIM-1/2, FND-APP-1, FND-APP-2.
TASKS, in order:
1. FND-SIM-1 verification: in the attached CURRENT simulator_finances_of_person.py,
   locate the fix for the overdraft-carryover conservation defect (step 5c /
   _remove_balance_of_perpetuals). Confirm a debited carryable cost is always
   re-credited. Then test allocation pairing (FND-SIM-2): construct a client with
   BOTH a credit card and an overdrafted current account; verify each product's
   payment lands on that product (different interest rates make misallocation
   distort later months even though totals conserve). If misallocated: diagnose,
   present arithmetic, propose fix; goldens may need regeneration — maintainer call.
2. Apply the FND-APP-1 patch from the audit doc to app.py (no_feasible_rate_found
   must return null optimal rate, mirroring unbounded_above) + add the regression
   test (POST /price, AmountCredit 0 → null rate, outcome no_feasible_rate_found).
3. FND-APP-2: verify input_validator enforces Project.RatePerYear > 0; if not, add
   it (with a test) so BiSection's doubling can never start from 0.0.
4. Add the institution-divisor Flask test from the audit doc to test_icm_api.py.
CONSTRAINTS: hermetic tests, pyright 0 errors on changed files, public APIs
unchanged, deliver changed files with root-cause summaries. Prove before changing.
```

### SESSION E — backtest protocol (pre-Crelan, the commercial gate)
Attach: backend/data/back-test/backtest_runner.py, VALIDATION_RUNBOOK.md,
acquisition_docs/ICM_BackTest_DataSpec.pdf (or .docx), sample_clients.csv,
calibration_review.json, edge_cases.json, docs/PARAMETER_PROVENANCE.md,
docs/VALIDATION_FINDINGS.md.
Prompt:
```text
CONTEXT: ICM, retail-bank pricing simulator, ~2,000 green tests, five tax engines
independently calibrated, conservation property-tested. A data partnership with
Crelan (Belgian bank) is expected to deliver a historical client dataset for a
backtest that must prove predictive validity to risk/investment reviewers.
TASK: make the backtest protocol evidence-grade BEFORE any data arrives.
1. Audit backtest_runner.py + the DataSpec: list exactly which quantities the model
   predicts per client (balance trajectories per horizon, score, drawdown shape)
   and which the dataset must contain to falsify them. Flag any predicted quantity
   with no matching observable.
2. Write the PRE-REGISTERED protocol (docs/BACKTEST_PROTOCOL.md): per-horizon
   metrics (e.g. MAPE on TotalBalanceOfAssets at 12/60/120 months; calibration of
   score deciles vs realized outcomes), pass/fail thresholds with justification,
   train/holdout split rule, exclusion rules (defined BEFORE seeing data),
   and the rule that the protocol is committed to git before the dataset is opened
   — that commit hash is what makes the result evidence instead of curve-fitting.
3. Make backtest_runner.py consume the protocol file (thresholds not hardcoded),
   produce a machine-readable report + human summary, and add hermetic tests
   using sample_clients.csv as a synthetic stand-in.
CONSTRAINTS: prove before changing; hermetic; pyright clean; deliverables =
protocol doc + updated runner + tests.
```

### SESSION F — Stage 3+4 engineering (the refactor the safety net was built for)
Attach: simulator_finances_of_person.py, simulator_product.py, model/utils.py,
model_simple.py, test_conservation_invariants.py, one institution json,
tests/fixtures/input1.json.
Prompt:
```text
CONTEXT: ICM (~2,000 green tests). The conservation property test (attached) was
built specifically to make this refactor safe; it already caught one name-dispatch
bug (overdraft carryover destruction — see its module docstring).
TASK — Stage 3: replace stringly-typed product dispatch (Utils.is_current_account
etc., "if name == 'PRIMARY CURRENT ACCOUNT'") with an explicit ProductType enum +
registry resolved ONCE at input parsing. Unknown product names must raise a
ValueError naming the product (silent fall-through currently earns 0% forever).
Add a migration test: every product name in fixtures + institution configs resolves.
Keep public APIs; keep golden output byte-identical (this refactor must be
behavior-preserving — the conservation suite and ±1€ golden tests are the proof).
Stage 4 (same session if room): logging instead of print() in backend modules;
document the float+cent-rounding money policy in docs/; delete dead code flagged
M8; move .bak files out of package dirs; pin requirements.txt.
CONSTRAINTS: behavior-preserving (zero golden drift), pyright 0, prove before
changing, deliver with summaries.
```

### After F: maintenance cadence, not sessions
- Stage 5 (fixture breadth: renter / SE / near-retirement / non-EUR golden clients)
  and Stage 6 (validation dossier assembly from PARAMETER_PROVENANCE +
  VALIDATION_FINDINGS + BACKTEST_PROTOCOL) are mechanical once D–F land; run them
  as short fresh chats with the same constraint block.
- Annual statute refresh: re-run `pytest -m external_calibration` each January with
  updated reference values; the per-engine changelog pattern is established.

## Why fresh chats (the context answer)
This conversation now carries six sessions of history; quality degrades as context
saturates, and a single chat cannot be the system of record. The system of record
is the REPO: the findings docs, engine changelogs, derivation docstrings and this
plan were all written so that any fresh session — or any human — can pick up with
zero memory of this chat. That was deliberate. Treat this file as the handoff:
new chat, paste prompt, attach files, hold the constraint block.
