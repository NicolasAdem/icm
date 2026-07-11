# ICM — Road to "100% Commercially Available, Back-Test Pending"
## Session Overview & Master Plan (2026-07-10)

Paste this document into future chats alongside the latest session
handover. It defines the session sequence from today to the state where
THE ONLY THING THE ICM LACKS IS THE BACK-TEST ITSELF. Read it with
ICM_Session_Handover_2026-07-09.md (bug-sweep background) and the
2026-07-07 handover (B8/C13 model background). Repo:
https://github.com/NicolasAdem/icm — working copy C:\dev\icm.
Session-start ritual unchanged (zip upload, skip
.git/__pycache__/.pytest_cache/venv/.env/media, normalize '\\'→'/').

---

## Where we stand after 2026-07-10

| Layer | Status | Meaning |
|---|---|---|
| Engine & code | **100%** | No known bugs (07-09 sweep). No placeholder calibration (A1 closed 07-10, sector-validated, values unchanged, goldens untouched). No latent footguns (_merge_products explicit list, guarded). 2,104 passed / 8 skipped / 798 subtests. Sample-book backtest byte-stable (mean delta 0.05846, 90% positive). |
| Pilot execution kit | **95%** | Runbook, intake validator, calibration review, pilot params, edge-case probe: built and tested. Missing 5% = a dry run against a partner-shaped CSV with the two new fields populated (part of ε). |
| Partner-facing documents | **~95%** | Outreach templates corrected (07-10) with attachments section (α). DataSpec current, footer truth-passed (α). RDA draft + one-page technical summary exist (α CLOSED 07-10). MODEL_THEORY.md exists (β CLOSED 07-11). Remaining 5%: post-ε repositioning only (session ζ). |
| Repo deliverability | **100%** | γ CLOSED 07-11: archive deleted, docs/ split into top-level truth + internal/ + sessions/, assessment marked HISTORICAL, partner name genericized in all shippable files, PARTNER_CUT.md recipe defined. Media kept (deliberate branding; repo is private). |
| People & contacts | **The binding constraint** | You said it yourself: the biggest issue is established contacts in banking. No document fixes this — session δ is built around warm paths, not cold templates. |

"100% code" here means: nothing in the codebase blocks or embarrasses a
pilot. Deliberately NOT included in that definition (and deliberately
deferred): persistence layer (a product feature, not a pilot need),
move_to_next_month refactor (cosmetic; zero output benefit; touching it
pre-backtest is risk without reward). Both stay on the post-validation
backlog.

## Closed today (2026-07-10 session report)

1. Materials alignment (handover item 1, all three parts): DataSpec
   gained current_monthly_rent + borrower_type (docx edited, PDF
   regenerated, rendering verified); icm_docs.html got a FULL truth
   pass — not just the two schema rows but the April-vintage valuation
   table, "768 tests" badges/cards/tables, "independent review" label,
   and "Hypotheekwinkel partnership agreed" evolution entry, all of
   which had survived the 07-09 README pass; corrected outreach
   templates now live in docs/ICM_Outreach_Messages_2026-07.md
   (supersedes PDF §6; removes "independently reviewed 8.2/10" and the
   IFRS 9/Basel IV approval overclaim — full change log in the file).
2. A1 CLOSED: MLI EUR 105/yr and Home EUR 75/yr survived sector
   validation (Test-Aankoop premium envelope, AFI ESCA 0–40% commission
   band, Assuralia fire-branch figures, flora.insure 25% ceiling).
   Values unchanged → goldens untouched. Provenance notes in
   config/parameters.json upgraded PROVISIONAL → SECTOR-VALIDATED with
   citations. The A1 tripwire test renamed/extended to guard the
   validated state. Partner per-policy revenue still supersedes at
   backtest intake and WILL require one golden regen then.
3. _merge_products("redit") → explicit frozenset
   _MERGE_EXCLUDED_PRODUCT_NAMES {CREDIT, CREDIT CARD, PRIMARY CREDIT,
   PRIMARY CREDIT CARD}. Proven behaviour-preserving: the set equals
   exactly what the substring rule matched across every config file AND
   every runtime name literal (the After-stage mortgage is "Primary
   Credit" — covered). New guard file tests/test_merge_exclusion_list.py
   (4 tests) fails loudly if a future product name would have been
   silently swallowed by the old rule.
4. Verified non-bugs: config/institutions/crelan.json is 0 bytes —
   explicitly tolerated by _load_institution_parameters ("use defaults
   entirely"); left as-is.

Files changed 2026-07-10: frontend/icm_docs.html ·
backend/data/acquisition_docs/ICM_BackTest_DataSpec.{docx,pdf} ·
docs/ICM_Outreach_Messages_2026-07.md (NEW) ·
backend/simulators/simulator_finances_of_person.py ·
config/parameters.json · tests/test_be_json_validated_facts.py ·
tests/test_merge_exclusion_list.py (NEW) · this file (NEW).

Windows to-do with the commit: `del backend\data\currency_middleware.py.bak`
(excluded from the sandbox zip, so it must be deleted on your side).
Suggested commit: "Session 2026-07-10: materials alignment (DataSpec
fields, icm_docs truth pass, outreach templates supersede PDF §6); A1
closed sector-validated (values unchanged, goldens untouched);
_merge_products explicit exclusion list + guards; delete
currency_middleware.py.bak".

## Closed 2026-07-10 evening (session α report) — α CLOSED

Research Data Agreement drafted (5 pages, docx + PDF): dual-regime —
primary position k ≥ 5 anonymised extract under the WP29 three-risk
test, Art. 89 GDPR + Belgian Act of 30 July 2018 Title 4 fallback if
the partner DPO judges the extract merely pseudonymised; three delivery
options (in-environment / data room / extract transfer); draft-for-
counsel-review notice on page 1 and every footer; destruction clause
with Results carve-out; naming only with written consent;
no-commercial-obligation clause; bracketed [•] terms open for their
counsel. One-page technical summary built (exactly one page, claim-
discipline compliant, "not yet empirically validated" stated as the
point of the ask). Unplanned fix: DataSpec footer still carried
"ICM v1.6 | Independent technical review: 8.2/10" — cleaned, GDPR
section now names the RDA, PDF regenerated. Outreach templates gained
an ATTACHMENTS section mapping all three documents to conversation
stages. Files: backend/data/acquisition_docs/
ICM_Research_Data_Agreement_DRAFT.{docx,pdf} (NEW),
ICM_OnePage_Technical_Summary.pdf (NEW), ICM_BackTest_DataSpec.{docx,
pdf} (replaced), docs/ICM_Outreach_Messages_2026-07.md (replaced).
No code touched, no goldens, suite baseline unchanged. Commits for
07-10 main session and α both confirmed pushed. Carry-over: the RDA is
a draft for counsel — qualified lawyer reviews before anything is
signed, and the document says so. Pre-δ residual stands: the 10-minute
frontend walkthrough of the two new form fields is still owed before
any partner demo.

## Closed 2026-07-11 (session β report) — β CLOSED

docs/MODEL_THEORY.md written FROM THE CODE (~13 sections): the
three-stage Acquired/Before/After architecture and why After − Before
is the score; simulation clock, cent-rounding and geometric rate
conventions; income semantics (tax-engine dispatch + fallback audit
trail, BE engine 2025 rules with FND-BE-1/2/3 history and scope
exclusions, weight-based conversion, profession curves with the
semantic-anchor fix and aggregate-archetype synthesis, acquired-pass
rollback rationale); C13 consumption curve with formula and HBS-2024
fit, household floor, acquired deflation; counterfactual rent offset
(activation conditions, rent-source priority, sensitivity); the full
monthly ledger (liability types incl. PERPETUAL full-payoff
convention, payment waterfall, allocation profiles, C1 type-based
perpetual re-credit) and the ±€0.04 conservation identity with its
counted tolerance; CLV scoring formulas incl. TransferRatePerYear
dual semantics, dual-product fee guard, scoring-mode whitelist;
cross-sell attach model (3,930-deal priors with the dataset's own
channel-bias caveats, NBB segmentation, segment stamping fix, the
removed mortgage-bundle weighting with rationale); A1 fee-only
insurance products and their supersession; acquired discounting trick
+ AcquiredFactor + synthetic top-ups; ROE/bisection pricing with all
four terminal states; ScoreRescaleDivisor/ObservedValuesList
placeholder status; determinism and test surface; what the back-test
computes. Limitations section (§12) discloses 16 items including the
two cause-named test skips, the deterministic-central-scenario nature,
BE-only calibration, and the salary-domiciliation proxy — the
"validator finds nothing we didn't disclose first" bar. Every numeric
claim machine-verified against config (26/26 checks). Also this file:
status table updated, α report block appended (was owed from the α
session). No code touched, no goldens; sandbox suite verified at
baseline 2,104 / 8 / 798 before and after.

## Closed 2026-07-11 (session γ report) — γ CLOSED

Repo deliverability, full authority delegated. Corrections to the plan's
assumptions recorded first: the repo is PRIVATE (not public), and the
Windows baseline is 2,108 passed / 4 skipped / 804 subtests. Work done:
(1) docs/archive/ DELETED (27 files; git history is the archive); root
synthetic_validation.json duplicate deleted (canonical copy lives in
backend/data/back-test/). (2) docs/ reorganized: top level = current
technical truth only; NEW docs/internal/ (strategy, outreach, branding,
walkthrough.txt from root, historical assessment) and NEW docs/sessions/
(all handovers, overviews, continuation plan, Session D audit), each with
a README declaring never-distributed status; docs/README.md rewritten as
the three-layer index. (3) Assessment doc: HISTORICAL banner (retired
scores/valuations/claims, points to MODEL_THEORY §12 and the honest
positioning), "Independent Technical Review" framing neutralized in
header and closing, moved to internal/. (4) Partner name genericized in
every shippable file: backtest_runner.py (2), model_parameters.py (1),
simulator_finances_of_person.py (5), test_cross_sell_calibration.py (3),
VALIDATION_RUNBOOK.md (2 + stale regenerate_golden path), be.json
provenance note, PARAMETER_PROVENANCE.md chain entry, current-state.txt
(also removed the named individual). The hypotheekwinkel/ data folder
stays in the private repo, excluded from every cut. (5) Truth-pass
escapees fixed: icm_docs.html carried "data partnership agreed" in TWO
roadmap sprint items that survived the 07-10 pass — both reworded to
seeking-partner phrasing; README.md footer "Independent technical review
— April 2026" removed; README docs table rewritten (was missing
MODEL_THEORY etc. and pointed at archive); Branding Guidelines footer
template no longer stamps "Independent Technical Review" on future PDFs;
icm_docs.html repo-tree section updated to the new docs structure;
parameters.json note paths corrected (regenerate_golden.py lives at
root); regenerate_golden.py stale comment fixed. (6) docs/PARTNER_CUT.md
NEW: include/exclude tables, PowerShell recipe, pre-send verification
greps. (7) .gitignore extended: .env, venv/, *.bak, root
synthetic_validation.json. Media decision: KEEP all four files
(embedded in the docs page; deliberate branding; private repo).
Post-γ sweep: zero hits for the retired claims and the partner name
across all shippable files. No behavior touched — comments, docstrings,
config note strings, and docs only; goldens untouched; sandbox suite at
its baseline before and after.

---

## The session plan (α → ζ)

Each session: upload zip → verify suite matches baseline → do the work
→ Windows suite → commit/push. One session, one commit, one cause.

### Session α — Research Data Agreement + One-Page Technical Summary — CLOSED 2026-07-10 (see report block above)
**Why first:** every outreach email promises "a draft Research Data
Agreement is available on request." It does not exist. A positive reply
can arrive hours after the first send, and having nothing to attach
kills momentum with exactly the compliance-minded people we target.
**The work:** (1) Targeted legal research: GDPR Art. 89 (research
exemption) + Belgian Data Protection Act 2018 framing, anonymisation
standard (k ≥ 5 as already committed in the DataSpec), data-room /
in-your-environment processing options, retention and destruction
terms, no-commercial-obligation clause, publication/acknowledgement
terms. (2) Draft the RDA (3–5 pages, docx + PDF) as a template a bank's
DPO can mark up — explicitly labelled draft-for-counsel-review; we are
not lawyers and the doc must say a professional reviews before
signature. (3) One-page technical summary (PDF): what the ICM is, the
three-stage pipeline, what the back-test computes, what the partner
gets — the attachment for reply #1. Claim discipline applies: no
scores, no valuations, verifiable facts only.
**Done when:** both documents exist in backend/data/acquisition_docs/,
consistent with DataSpec + outreach templates, referenced from the
templates file.

### Session β — MODEL_THEORY.md — CLOSED 2026-07-11 (see report block above)
**Why:** the methodology document a model-validation team reads before
agreeing to anything. Currently a backlog line; it is the single
biggest missing artefact for the technical audience. Also the deepest
session — write it FROM THE CODE, not from memory.
**The work:** income semantics (gross → tax engine → net, profession
curves, C13 consumption refit), cost-to-live model, the three-stage
Acquired/Before/After architecture and why After−Before is the score,
counterfactual rent offset (item 11 + the 07-09 passthrough fix),
cross-sell attach model (NBB segments, A1 fees), bisection pricing,
ScoreRescaleDivisor status (placeholder until real revenue data),
conservation invariants, known limitations (BE observed-values reused
cross-country, AcquiredFactor universality) stated plainly. Every
formula cross-referenced to file/function.
**Done when:** docs/MODEL_THEORY.md exists, every claim traceable to
code, limitations section honest enough that a validator finds nothing
we didn't disclose first.

### Session γ — Repo Deliverability — CLOSED 2026-07-11 (see report block above)
**Why:** if a partner's tech team ever sees the repo, today they see
contradictions and private material.
**The work:** (1) docs/archive/ → either delete from the tree or move
to an untracked local folder; at minimum add a README declaring
everything inside historical and superseded. (2)
ICM_Technical_Commercial_Assessment.md: mark HISTORICAL (April 2026)
prominently at top, or strip the valuation table + "partnership
agreed" claims the same way README/icm_docs were fixed. (3) Remove
Hypotheekwinkel-named material from anything shareable
(backend/data/back-test/hypotheekwinkel/ → local-only; it names a real
third party and must never ship to a different bank). (4)
frontend/static/: jan.jpeg, nicolas.jpeg, video, podcast audio —
decide: keep (it's your public repo and the media is deliberate
branding) or move out of the deliverable cut; explicit decision, not
default. (5) Sweep for remaining stale claims (grep 768, 8.5/10,
250K, Hypotheekwinkel across the tree). (6) Define the "partner cut":
a documented zip/branch recipe for what a partner may receive.
**Done when:** a stranger cloning the repo finds one consistent story.

### Session δ — Target List & Outreach Launch (the people problem)
**Why last before contact: everything it sends now exists.** And
because you named the real constraint — contacts, not documents. This
session is a working session, not a writing session.
**The work:** (1) 8–10 BE/NL institutions with named entry points,
refreshed against current-role searches (people move; the March
contact table is four months old — verify Chizi/Van Hecke/Ben Mahmoud
etc. still hold their roles before any send). (2) Warm-path mapping
BEFORE cold templates: Hypotheekwinkel relationship (what remains of
it), Jan's professional network, the hypotheekwinkel INTEGRATION_MEMO
contacts, university professors (KU Leuven/UGent/VUB finance faculty)
for the NBB MiRDH co-sign route, The Banking Scene follow-ups if
attended. Rank every target by warmth; cold email is the LAST resort
per the outreach strategy's own response-rate table (60–80% warm intro
vs <1% cold form). (3) Sequenced send plan with your Aug 28 departure
as the hard constraint: sends in July land compliance reviews that
complete while you're at Columbia. (4) Send the first batch IN
SESSION.
**Done when:** first three messages are sent, tracking sheet exists.

### Session ε — Back-Test Execution (triggered by data, not by date)
**Why pre-planned:** when a CSV lands you want zero improvisation.
**The work:** intake_validator on the real extract → resolve E/W codes
with the partner → pilot params via make_pilot_params → dry run
--limit 20 → full run → calibration_review → partner-provided
insurance per-policy revenue swapped in (the A1 supersession; ONE
golden regen, cause-named commit) → Pearson r → benchmarking report
for the partner → honest write-up either way (r < 0.5 → segment
analysis, iterate; the commercial narrative's claim discipline holds).
**Done when:** the correlation exists and is documented.

### Session ζ — Post-Validation Repositioning (only after ε)
Update every document the honest positioning constrained: now claims
follow data. README, icm_docs, commercial narrative, outreach v2 with
the r value. Valuation conversations become permissible. This session
is deliberately empty until then.

---

## Residual verification register
Things never fully verified — none block outreach; ε-blockers marked.

1. **Frontend behaviour audit** — chart.js/ui.js/widgets.js render
   logic was syntax- and contract-checked (07-09) but never
   line-audited, and nobody has clicked through the TWO NEW FORM FIELDS
   (Current Rent / Borrower Segment) in a browser on Windows. 10-minute
   manual walkthrough owed; do it before any partner demo. [pre-δ]
2. **Concurrency/load** — app.py has never been tested under
   concurrent requests; flask.g parameter handling is per-request but
   unverified under parallel load. Irrelevant for the pilot (batch CSV,
   single user); relevant before any hosted demo.
3. **BE observed-values reused cross-country** — documented limitation;
   BE-only pilot unaffected. Disclosed in MODEL_THEORY §12 (β, done).
4. **AcquiredFactor universality** — same class as 3; disclosed in
   MODEL_THEORY §12 (β, done).
5. **ScoreRescaleDivisor = placeholder scaling** — by design until real
   revenue data; recalibrated in ε.
6. **A1 fees = sector central estimates** — partner per-policy revenue
   supersedes in ε (one golden regen).
7. **Verified and closed, for the record:** Windows/Linux byte-identical
   determinism (2,104/2,100+4 both platforms, backtest mean 0.05846
   both); crelan.json empty-file tolerance; goldens regenerate
   byte-identical post-A1.

## Environment gotchas (carry-over, still current)
- regenerate_golden.py REFUSES all arguments — run bare from icm/.
- test_api_rent_segment_passthrough.py runs regenerate_golden.py twice
  as a subprocess (~2 s).
- _get_parameters_for_request() reads flask.g — tests need
  app.test_request_context().
- Sandbox baseline after this session: 2,104 passed · 8 skipped ·
  798 subtests. Windows expected: 2,108 passed · 4 skipped (Frankfurter
  + hypothesis available there).
- config/institutions/crelan.json is intentionally empty — do not
  "fix" it.
