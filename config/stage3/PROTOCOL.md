# Stage 3 release contract v1.0 — Belgian 60-month revenue ranking

Authority: `review/05_verdict.md`, 10 October 2026, and the owner's B1 instruction.
This completed study specification supersedes the 70/30, divisor-fit and
Pearson-threshold study text in `config/FREEZE_MANIFEST.md`. The original
`review/04_protocol_draft.md` is retained as review evidence. `protocol.json`
records the fixed machine-readable choices. B1 supplies contracts, not a
repaired empirical runner. Execution still requires B2–B8 and the bank gates
below. The owner commits this work; B1 does not claim a commit or release freeze.

## 1. Question, population and information boundary

Does an origination-time raw nominal EUR, lender-only After score over 60 months
rank realised 60-month lender-only relationship net revenue better than original
client-share principal multiplied by accepted annual rate?

The title of every result must identify the restricted population: booked Belgian
EUR fixed-rate amortising owner-occupied purchase mortgages, 2016–2019 vintages,
salaried borrowers aged 25–59 at origination, observed personal net income and
complete observed opening balances, including jointly borrowed loans. No planned
retirement within the next 60 months may be known at origin. Unsupported income,
repayment, currency, country, revolving/variable debt, BTL, refinance and mover
opening transactions are rejected using origin fields. `eligibility.json` is the
ordered, reason-coded rule register; schema failures retain the structural field
path. Unknown information is never verified zero.

Use the whole eligible bank book or a bank-declared random sampling frame and
seed fixed before outcomes. Bank sales selection of successful clients is not
allowed. B6 selects each client's earliest eligible origination in the window,
breaking same-day ties by stable loan ID. Later originations cannot duplicate
the person's relationship revenue. Connected co-borrowers, shared accounts,
repeat people/relationships and their transitive links form one split/bootstrap
group, even when linking people are outside the eligible cohort. Grouping uses
stable identity and origination records only. A bank-provided group ID is a
required input, not proof of correct connectivity; B6 must verify it.

All features are observed by origin. Each record has source-system/reference
and information date, with dated income, household, balance and debt evidence.
Actual later income, employment, defaults, prepayments, deaths, product uptake
and balances are prohibited from features. The closed feature schema rejects
unknown fields. An adapter must provide canonical literal types and units,
never infer missing income, balances, own funds, dates, gender or profession.
No gross-to-net, pension, tax or FX fallback is allowed on this release path.

Concurrent salaries are aggregated as observed **personal net** regular pay.
`monthly` means regular EUR/month; `annual` means regular EUR/year. Known annual
net extras are separate in both cases. Monthly baseline net income is regular
monthly pay plus extras/12, or (annual regular pay + extras)/12. Work fraction
describes the observation; do not multiply already observed net pay again or
silently assume a 13.92 multiplier. Map stable salaried profession IDs to a
dated frozen curve. Its shape is an assumed net-income scenario, not a validated
tax or wage forecast.

Opening arrays represent a complete observed inventory, attested by explicit
completeness flags and source evidence. An empty inventory means verified none.
For listed categories, `verified_absent` requires balance zero; zero balance on
a held account does not imply absence. Account IDs, holder IDs/counts and
explicit personal shares are independent of loan borrower IDs/counts/shares.
Original loan amounts, existing debt balances, transaction own funds and account
balances are full totals with explicit personal fractions; B2 allocates once.
No acquired-stage wealth or own-funds top-up is permitted. Lender/external owner
is explicit. External holdings/debts affect the household but produce no lender
revenue. Shared totals/allocated outcomes must reconcile once; B2/B5/B6 enforce
the cross-record arithmetic and joins.

Every household supplies observed combined net monthly income, adults,
dependants, rent before purchase, recurring owner costs and the client's explicit
expenditure fraction. The household budget is computed once, rent removed once,
owner costs added once and expenditure allocated once. Borrower count is not an
expenditure allocation rule. Dependants mean origin-time counts. Known negative
forecast cash paths do not exclude a person: any scheduled overdraft funding is
declared, consistently accounted and its prevalence reported.

This is explicitly a **retrospective** evaluation using dated modern external
assumptions independent of outcome labels, not a reconstruction of a model
deployable in 2016–2019. Sources and dates remain visible in the freeze/report.

## 2. Score, target and observation contract

Primary score: `predicted_after_relationship_net_revenue_60m_eur_raw`.
Target: `realised_relationship_net_revenue_60m_eur`.

`ledger.json` and `outcome_schema.json` define the same component perimeter:
mortgage net interest after FTP, other lending/overdraft net interest after FTP,
deposit margin, and lender net fees/commissions after reversals. Sum months 1–60
plus agreed net contractual origination fees separately at month 0, once. There
is no recurring month-0 transaction. Monthly periods use contractual
anniversaries, clamped to month end, with original accepted rate, maturity and
payment convention preserved. The bank's reconciled monthly recognition is
used; the bank mapping must document FTP exposures, account mappings, recovered
interest/fees and netting. A fixed forecast FTP scenario must be explicitly
labelled and frozen. Actual FTP must reconcile to the bank's ledger.

Exclude principal advances, repayments and recoveries, closing balances,
operating costs, credit-loss expense/write-offs, tax and capital charges. Retain
negative net revenue and in-window reversals without clipping. This is pre-cost
net revenue, not profit. No discount, display divisor, Before, delta, capital
return or lifetime output substitutes for the primary score. Investment wealth
growth is not lender deposit margin; only applicable lender fees enter revenue.
Observed holdings have presence one; future product assumptions require an
explicit frozen policy, without selecting bank economic values in B1.

Joint outcomes require a bank-approved personal allocation and reconciliation,
never an arbitrary borrower-count division. If the bank has household-only
revenue, stop and prospectively redesign both model unit and outcome with an
untouched holdout. Schema validity alone is not economic reconciliation.

**Outcome coverage is a run gate, never an eligibility filter.** Freeze the
origin-only eligible cohort before accessing any outcome. Every eligible member
requires all 60 months and all components, plus extraction date and source-ledger
hash. The validator can check internal periods/dates; B5 checks the full frozen
cohort, product coverage and one-to-one join. Defaults, payoff/prepayment, later
unemployment/death, closure and transfers stay in the cohort and are counted.
Deposits and other products remain observed after mortgage payoff. Structural
zeros require documented prior full relationship closure and no remaining
revenue; otherwise missing follow-up stops the whole primary evaluation.
Obtain missing records or register a new common-horizon study with an untouched
holdout. No annualising partial outcomes, survivor-only sample, IPCW substitute
or mixed horizons. Missing bank predictions do not remove primary-test clients.

## 3. Required configuration and freeze

`assumptions.json` and `bank_mapping.json` intentionally contain required null
slots. The validator rejects them until completed with bank-supplied or explicitly
labelled outcome-independent benchmark evidence. Synthetic configuration is
permitted only with SYNTHETIC data. Session 2 decisions 1–4 remain deferred. No
FTP, fees, capital, discount, attach-rate or CoL value has been selected or changed
by this contract. Capital/OPEX/loss/discount are not ranking inputs.

Required configuration includes separate loan-funding and deposit-deployment
FTP mappings, actual bank ledger codes, fee schedule, matched profession source,
net scenario policy, frozen CoL source, attach/term policy, overdraft contract and
personal allocation agreement. All consumed sources require version/date/hash
and provenance status. The missing May 3,930 cohort remains unreproducible; any
retained prior is labelled an unvalidated outcome-independent scenario, never
verified bank calibration. Blank/unknown mappings, source hashes or required
figures halt the run without legacy defaults.

Before outcomes, the bank/candidate freeze must contain:

- Study ID, responsible owner/adoption timestamp, extraction owner/cutoff,
  permitted use, controlled execution location, sampling frame and authority.
- Repaired candidate commit and source hashes, this protocol, all schemas,
  eligibility/ledger rules, bank adapter/mappings, validator/evaluator/report
  versions, complete effective merged configuration and every consumed source.
- Exact interpreter and locked dependencies, source publication dates,
  retrospective information policy, origin clock policy and all commands/seeds.
- Canonical feature/product/link files, full origin exclusion decisions/counts,
  allocation checks, input hashes and exact connected-group/split manifests.
- A sealed source-ledger hash supplied by the custodian without labels; outcome
  construction code/version, independent group counts and a blinded precision
  assessment addressing inadequate clusters before holdout access.
- Bank baseline availability, information set, comparable target, version and
  training cutoff, or an explicit unavailable attestation.

Then the custodian verifies the sealed ledger against the freeze, reconciles
outcomes for the entire fixed cohort, attests both derived partition hashes,
releases calibration labels only and keeps holdout labels separately protected.
A CLI state file is not access control. Record fit inputs, coefficients and that
attestation in a post-fit lock. Missing/changed hashes or a second fit/evaluation
must fail. Failed technical retries are logged; substantive changes after
unblinding require a new study/untouched holdout. B6/B8 implement these controls;
B1 does not fabricate a release manifest or adoption on the bank's behalf.

## 4. Fixed split and one fitting step

Split **50% calibration / 50% holdout at connected-group level**. Each group's
stratum is the year of its earliest index origination. Within fixed vintage order
2016, 2017, 2018, 2019, sort by SHA-256 of UTF-8 `salt + ':' + stable_group_id`
(hex ascending; group ID breaks a hash tie). Salt is
`ICM-STAGE3-BE60-20261010-v1`. Give the first floor(n/2) groups to calibration,
the next floor(n/2) to holdout. Allocate the final group in an odd stratum
alternately to calibration then holdout across odd strata, starting calibration.
This minimises total group-count imbalance. Report groups, people, relationships,
loans and unequal row weights in each half; do not search salts or seeds.

Fit `Yhat = a + b*S`, `b >= 0`, least squares **once on calibration only** for
ICM. Negative intercepts are allowed. Constant score gives b=0 and the calibration
mean intercept. A zero boundary slope produces constant amount predictions;
disclose it and retain raw-score orientation for ranking. Positive affine slopes
cannot improve Spearman ranking. No divisor, economic parameter tuning,
transformation search, clipping, winsorisation or residual-based retuning.

Primary naive score is original full principal × explicit client share × accepted
annual decimal rate. For secondary amount comparisons only, fit the same
constrained family to naive score once on identical calibration records. This is
prespecified comparator calibration, not another ICM choice. The constant
comparator is calibration mean outcome. Same-target bank EUR forecasts are used
directly; a bank ranking-score conversion requires its identical affine mapping
to be declared before calibration access. PD is not automatically a revenue
predictor. Report any bank-comparator subset separately without shrinking the
primary matched ICM/naive cohort.

## 5. Metrics, intervals and decision

Primary holdout statistic is paired `Spearman(raw After_60m,Y) -
Spearman(client-share principal*rate,Y)`. Use average ranks for ties. Constant
vectors yield null with an explicit reason, never zero or one. Report both
individual rho estimates/intervals and the paired improvement/interval.

Use **10,000 paired cluster bootstrap draws, seed 20261010**, whole connected
groups with replacement within fixed vintage strata, keeping all members,
methods and outcomes paired. Retain repeated-group multiplicity and recompute
ranks each time. Percentile 2.5/97.5 limits use linear interpolation and are
conditional on frozen scores/fits. Never redraw undefined replicates. Disclose
finite/undefined counts; >1% undefined fails the inference gate. A blinded
pre-outcome precision assessment must rule out an inadequate independent-group
design; degenerate small samples cannot earn a positive conclusion. Neither
200 nor 500 loans guarantees power, especially with joint borrowers and shared
calendar shocks. Vintage/subgroup results are descriptive, not headline rescue.

Secondary frozen amount diagnostics: MAE/MAD, MSE, RMSE, signed bias, their paired
comparisons and predictive R² against the **calibration mean**:
`1 - sum((Y-Yhat)^2)/sum((Y-mean_calibration_Y)^2)`, null at zero denominator.
Use EUR/EUR² units. Pearson is secondary, not squared into predictive R².
The draft's optional refitting bootstrap is not enabled in v1.0.

A positive ranking result requires all data/study gates, the lower two-sided 95%
paired delta-rho bound >0, and the lower individual ICM rho bound >0. Zero-crossing
intervals are inconclusive; report negative evidence plainly. No universal r>.5
criterion. An invalid/incomplete run fails with nonzero status; a valid
non-significant result is a completed run, not a process error. SYNTHETIC data
always produce a synthetic diagnostic, even at perfect correlation.

## 6. Report, workflow and permitted claims

`report_schema.json` requires every gate: complete manifest, fixed candidate and
parameters, independent sealed outcomes, origin features, finite score/ledger,
complete observation, joins/group split, one fit, valid metrics and complete
report. Each has a boolean result and evidence reference. Required report fields
cover cohort/reason/event/vintage/sole-joint counts; source/extract/coverage and
allocation; hashes/access/fit; raw and paired metrics; amount diagnostics; bank
availability/subset; bootstrap counts/seed/method/group precision; decision and
limitations. References point to immutable bank-internal evidence, not public
row exports. B7/B8 must verify referenced content and decision consistency;
B1 checks schema shape only, not a claimed result's validity.

The release workflow remains the verdict's B8 command contract: verify release,
validate origin intake and count exclusions, construct split, freeze before
labels, score without labels, custodian prepares/reconciles and seals outcomes,
fit once on calibration, custodian evaluates untouched holdout, verify report,
export approved aggregates. These commands are not implemented by B1. Required
future synthetic rehearsal includes joint/sole cases, ties/constants, NaNs,
invalid IDs, missing months, post-payoff deposits, fees/reversals, origin changes
and invalid states, in a fresh offline bank-style directory. Bundle only approved
code/contracts and synthetic fixtures; exclude .git, .env, broker/partner rows,
outreach and old real/client fixtures. No raw partner records in shared reports.

Approved meeting wording: ICM is a Python/Flask research prototype. B1 defines
the restricted bank study and strict contracts; scoring/accounting repairs and
the grouped evaluator remain to be completed in B2–B8. It has not demonstrated
predictive performance on real bank outcomes. The study tests 60-month ranking
versus a named amount×rate benchmark, with joint client shares and uncertainty.
It cannot validate lifetime profit, pricing, causal effects, broad commercial
readiness or deployment. EDW/Freddie adapters are not implemented. Bank figures,
coverage, access and the tested offline package remain external/release gates.
The May prior cohort is unverified. Tests and synthetic examples prove selected
software contracts, not economic validity. No bank endorsement, anonymisation
guarantee or readiness date is implied, and no correction has been sent externally.

Public-data component studies need a separate protocol and the label:
“Loan-performance study only. No validation of household income paths, deposits,
cross-sell, relationship revenue, lifetime profit or mortgage pricing.”
