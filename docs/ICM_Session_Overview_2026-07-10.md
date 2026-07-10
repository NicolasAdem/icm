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
| Partner-facing documents | **~65%** | Outreach templates corrected (07-10). DataSpec current. MISSING: Research Data Agreement (promised in every email!), one-page technical summary, MODEL_THEORY.md. These ARE sessions α and β. |
| Repo deliverability | **~55%** | docs/archive contradicts honest positioning; assessment doc carries retired valuations; Hypotheekwinkel material and personal media in tree. Session γ. |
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

---

## The session plan (α → ζ)

Each session: upload zip → verify suite matches baseline → do the work
→ Windows suite → commit/push. One session, one commit, one cause.

### Session α — Research Data Agreement + One-Page Technical Summary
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

### Session β — MODEL_THEORY.md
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

### Session γ — Repo Deliverability ("not a trash bin")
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
   BE-only pilot unaffected. Disclose in MODEL_THEORY (β).
4. **AcquiredFactor universality** — same class as 3; disclose in β.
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
