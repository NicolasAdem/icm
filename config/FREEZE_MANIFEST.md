> **Stage 3 study superseded (B1, 10 October 2026):** the 70/30 split,
> divisor/unspecified level fitting and Pearson threshold below are historical.
> The authoritative restricted Belgian 60-month ranking contract is
> [stage3/PROTOCOL.md](stage3/PROTOCOL.md), with [protocol.json](stage3/protocol.json).
> It requires a vintage-balanced 50/50 connected-group split, one nonnegative-slope
> affine ICM fit on calibration only and paired Spearman/bootstrap evidence.
> B1 does not freeze a repaired candidate or authorize empirical execution;
> B2–B8 and required bank mappings/configuration remain gates. Legacy parameter
> hashes and numerical values below are preserved as historical evidence.
# ICM ε1 — Parameter Freeze Manifest (e1-frozen-2026-07-20)

**Freeze rule:** parameters are frozen AS-IS. No calibration-review proposal
and no drawdown-verification finding is applied before the holdout is scored
— the holdout is only evidence if it is scored on parameters you did not
tune against it. F1 (below) was investigated and resolved without any parameter
change; no pre-holdout parameter modification remains open.

## Frozen artifacts (SHA-256)

```
f1e16a80318ff59e1c5b370b7f9afa1df093e0a35cdc88d7f053863a0f70aef5  be.json
2b49e3aa6b7c4f35c728cdc2efef64a3f940b20e1d6ee4ea6fb767e2b4b8a129  ezero_pilot_params.json
aaaf0ff1b0a701fb44c88149bcc538deb9819d4feb684966a804da35289fb2ca  parameters.json
```

Any holdout score is valid only if produced against files matching these
hashes (post-F1 fix: re-hash and record the new pair here before the run).

## F1 — RESOLVED 2026-07-20: not a bug; freeze hashes unchanged

Verified empirically on the full repo (all three load paths):
the 65 in `parameters.json` is the universal scaffold default, never BE
data. Both production paths resolve default → country, so be.json's 66
(statutory since 1 Jan 2025) wins:

- app.py request merge (`/simulate`, battery, frontend): **66** ✔
- `backtest_runner.load_parameters` on the shipped config: **66**, full
  8-profession list ✔
- every shipped country file pins its own `AgeOfRetirement` (11/11), so
  the scaffold default never leaks for any supported country ✔

The engine, the 21/21 battery run, and ε0 all ran at 66. The apparent
conflict came from reading `ezero_pilot_params.json` standalone: the
derived pilot file is only the *default layer*; `make_pilot_params.py`
links `countries/` next to it so the runner merges be.json at run time.

One real footgun existed: running the back-test with a params file that
has no `countries/` directory beside it silently fell back to the
scaffold (AgeOfRetirement 65, 1-entry ProfessionList) — an invalid run
with no signal. Fixed and locked:

- `backtest_runner.load_parameters` now emits a WARNING naming the
  country and stating the run is not valid back-test evidence (log-only
  change; zero effect on any numeric output; goldens untouched).
- `tests/test_age_of_retirement_precedence.py` (5 tests) locks the
  resolution on all paths, requires every country file to pin its own
  AgeOfRetirement, and requires the missing-country fallback to be loud.
- Suite after change: 2,113 passed / 9 skipped / 798 subtests, 0 failed.

**No parameter file was modified. The frozen hashes above remain the
authoritative freeze. The holdout may be scored against them as-is**
(after the calibration-set divisor fit per the protocol below).

## Deferred calibration candidates — apply ONLY after the holdout is scored

| ID | Parameter | Frozen | Candidate | Source |
|---|---|---|---|---|
| C-R1 | WORKER.IncomeWhenRetired | 1,450 | 1,773 | minimum-pension floor 2025 |
| C-R2 | UNKNOWN.IncomeWhenRetired / IncomeRetirementMinimum | 800 | ~1,600–1,773 | IGO / minimum floor |
| C-R3 | UNEMPLOYED.IncomeWhenRetired | 900 | ~1,600 | IGO single |
| C-R4 | LIBERAL PROFESSION second pillar | flat 0.2 | profession-specific (IPT/VAPZ) | RSVZ / sector practice |
| C-D1 | DiscountRatePerYear | 0.10 | 0.08 | ε0 calibration_review |
| C-D2 | IncomeOtherGrowthPerYear | 0.010 | 0.025 | ε0 calibration_review |
| C-D3–D5 | Profession IncomeGrowthPerYear set | 0.013–0.018 | 0.022–0.031 | ε0 calibration_review |
| C-D6 | ScoreRescaleDivisor | placeholder | fit via `--mode calibrate-divisor` | backtest_runner v2 |

Rationale for deferral: C-R1–R4 all push retiree wealth UP (drawdown down);
applying them pre-holdout would be tuning in a known direction before the
only out-of-sample test. Frozen values carry a documented conservative bias
in the low-income tail (see DRAWDOWN_VERIFICATION_2026-07-20.md).

## Holdout scoring protocol (blocked on two externals)

Cannot be executed from the ε1 input kit: the kit contains **no engine**
(`model/`, `simulators/` packages absent) and **no real partner CSV** — the
ε0 full report is synthetic-fill and non-evidentiary by its own findings
doc, and the realised-revenue dependent variable does not exist yet
(correlate-mode 0% ready). The moment both exist, the run is:

1. **Split before looking.** On receipt of the partner CSV, split by
   deterministic hash of `client_id`: 70% calibration / 30% holdout
   (`sha256(client_id) mod 10 < 7`). Write both files and their SHA-256 to
   this manifest. Nobody opens the holdout file until step 4.
2. **Score calibration set:**
   `python backtest_runner.py --mode backtest --csv cal.csv --params <frozen> --country BE`
   Fit ScoreRescaleDivisor (C-D6) and any level calibration on this set only.
3. **Re-freeze:** new hashes recorded here; calibration set retired.
4. **Score holdout:** same command on `holdout.csv` with the re-frozen
   params; then `--mode correlate` once the partner fills
   `realised_revenue_5yr`. Target: Pearson r > 0.5.
5. **Report the holdout r and nothing else** as the headline number.

Deal filter pinned per ε0: one row = one first-lien origination
(`Aktedatum` present AND `Type == HL`).
