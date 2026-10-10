# ICM ε1 — Post-Retirement Drawdown Magnitude Verification (2026-07-20)

**What this closes:** the ε0 residual — "verify the post-retirement drawdown
magnitude the behavioral battery flagged" (battery P6 anomaly: a doctor
anchored at a warehouse wage dies poorer than the warehouse worker; mechanism
coherent — capped pensions + income-scaled consumption + progressive tax —
but the *magnitude* of the retirement gap was unverified against reality).

**Method:** the ε1 input kit contains no engine (`backtest_runner.py` imports
`model.*` / `simulators.*`, absent; the battery needs a live `/simulate`
server), so the verification is analytical: the model's retirement-income
anchors and consumption function were computed directly from the frozen
parameter files and compared against 2025–26 Belgian statutory figures
(Federale Pensioendienst / PensionStat, RSVZ, wettelijk minimumpensioen after
the 2024–25 reform). This is the correct method anyway: the battery already
established internal coherence; only external calibration was open.

## Model mechanics verified

- Consumption: `f(y) = 0.67·(1 − exp(−0.000175·(y − 1840)))` on NET monthly
  income (C13 semantics, HBS-2024 fit) — confirmed from parameter notes.
- Retirement income: profession `IncomeWhenRetired` (first pillar) +
  `IncomeRetirementFraction = 0.2` second pillar.
- Retirement horizon: life expectancy at 66 = 19.76 years (be.json AgeList).

## Findings

### F1 — BLOCKER before holdout: AgeOfRetirement conflict (65 vs 66)
`ezero_pilot_params.json` pins **65**; `be.json` pins **66**. Statutory
Belgian retirement age is **66 since 1 Jan 2025** (67 from 2030). Whichever
value the engine resolves, one file is wrong, and the difference adds/removes
a full year of drawdown (~€12–30k per profile at the computed monthly gaps).
Resolve the precedence and pin 66 before the holdout run. This is the only
finding that must be fixed pre-holdout, because it is an *inconsistency*, not
a calibration choice.

### F2 — Mid-distribution first-pillar anchors are excellent
| Profession | Model `IncomeWhenRetired` | Statutory anchor | Δ |
|---|---|---|---|
| Employee private | 1,640 | 1,663 (42y avg-wage employee pension) | **−1.4%** |
| Self-employed | 1,200 | 1,212 (avg self-employed pension) | **−1.0%** |
| Civil servant | 2,200 | ~2,600 (avg civil-servant pension) | −15% (conservative, acceptable) |

The core of the book (employees, self-employed) is anchored within ±1.5% of
observed averages. **The drawdown magnitude for the typical mortgage client
is verified as realistic.**

### F3 — Low-income tail overstates drawdown (post-2024 minimum-pension reform)
The guaranteed minimum pension for a full career is **€1,773/mo (2025,
indexed higher by 2026)**; the IGO floor for a single elderly person is
~€1,600. Model anchors below these floors:

| Profession | Model | Floor | Δ | Effect |
|---|---|---|---|---|
| WORKER | 1,450 | 1,773 | −18% | +€77k excess 20-y drawdown |
| UNKNOWN | 800 | 1,773 | −55% | +€231k excess 20-y drawdown |
| UNEMPLOYED | 900 | ~1,600 | −44% | +€166k excess 20-y drawdown |
| LIBERAL PROF. | 1,500 | 1,773 | −15% | second pillar (VAPZ/IPT) also under-represented at flat 0.2 |

Direction of bias: the model makes low-income and self-employed/liberal
retirees **poorer than reality**, i.e. it *overstates* post-retirement
drawdown in the tails. This is exactly the magnitude question the battery's
P6 anomaly pointed at: the doctor-dies-poorer effect is real in the model but
**amplified** by (a) a first-pillar anchor ~15% below the post-reform floor
and (b) a flat 20% second pillar that understates liberal-profession
IPT/VAPZ practice.

### F4 — Verdict on the battery flag
The *mechanism* stands (capped pensions + income-scaled consumption). The
*magnitude* is verified as correct at the center of the distribution and
overstated in the tails by 15–55% of retirement income. No pre-holdout
change: P6-style profession orderings at realistic anchors are unaffected;
absolute wealth-at-death levels in the tails carry a known conservative
bias, now quantified and logged as calibration candidates C-R1…C-R4 (see
FREEZE_MANIFEST).

## Computed drawdown table (frozen parameters, upper-bound consumption carryover)

| Profession | Income@Ret | Pension (1st) | +2nd pillar (0.2) | Monthly gap | 20-y drawdown |
|---|---|---|---|---|---|
| UNKNOWN | 3,500 | 800 | 1,500 | 2,109 | €500k |
| Employee private | 4,400 | 1,640 | 2,520 | 1,695 | €402k |
| Civil servant | 4,300 | 2,200 | 3,060 | 1,092 | €259k |
| WORKER | 3,100 | 1,450 | 2,070 | 1,239 | €294k |
| Self-employed | 5,200 | 1,200 | 2,240 | 2,451 | €581k |
| Liberal profession | 7,500 | 1,500 | 3,000 | 2,841 | €674k |

(Gap computed against consumption at final working income — an upper bound;
the engine's actual retirement consumption will sit at or below this. Second-
pillar column shows the moderating effect of `IncomeRetirementFraction`.)

## External anchors used (2025–26)

- Average statutory pension income per pensioner, all schemes: **€2,046/mo**
  (FPD/PensionStat, Jan 2025).
- Guaranteed minimum pension, full career, single: **€1,773/mo** (2025;
  stricter access conditions phasing in for cohorts born ≥1970).
- 42-year average-wage employee career: **~€1,663/mo**.
- Average self-employed pension: **~€1,212/mo**; self-employed benefit
  calculation aligned with employees since the 2021 reform.
- Statutory retirement age: **66 from 2025, 67 from 2030**.
