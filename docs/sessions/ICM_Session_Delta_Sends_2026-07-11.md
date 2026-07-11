# ICM — Session δ: Outreach Launch Package (2026-07-11)

Companion to `ICM_Delta_Outreach_Tracker.xlsx`. Everything below respects the
claim discipline (no scores, no valuations, no "independent review", no
regulatory-approval language; research/back-test framing only; every claim
verifiable from the repo or the handover docs). Signature line "Co-developer,
Intertemporal Capital Model" is factual and names nobody — Jan is not named
anywhere until his review is done and he consents.

Before sending: replace [brackets], verify inferred email addresses (marked),
and never send a draft verbatim without the personal detail check.

---

## DRAFT #1 — Argenta — Gert Wauters (CRO) — Dutch, email

To: gert.wauters@argenta.be  **(INFERRED format — verify, or open via
LinkedIn connection note first and let him reply by mail)**

Onderwerp: Back-test-samenwerking — validatie van een CLV-model voor
hypotheekcliënten (200–500 dossiers, 2016–2019)

Geachte heer Wauters,

Ik schrijf u om Argenta uit te nodigen als datapartner voor de empirische
back-test van het Intertemporal Capital Model (ICM), een
levensloopsimulatiemodel voor Belgische retail-hypotheekcliënten.

Het model simuleert een cliënt maand per maand, van de start van de
loopbaan tot overlijden, en verdisconteert alle toekomstige kasstromen tot
één NPV-score: de verwachte levensduurwinst van de bank op die cliënt. Een
bisectie-algoritme bepaalt vervolgens de optimale hypotheekrente per
individueel profiel. Het model is volledig gebouwd en back-test-klaar —
wat het nog niet heeft, is empirische validatie, en precies dat is het
doel van deze samenwerking. De back-test vereist 200 à 500 geanonimiseerde
hypotheekdossiers uit 2016–2019, met de gerealiseerde bankopbrengst over
3 à 5 jaar na origination, om de correlatie te berekenen tussen de
voorspelde CLV en de waargenomen marge.

In ruil ontvangt Argenta: (1) een kosteloos benchmarkingrapport dat toont
hoe uw historische hypotheekcliënten 2016–2019 door het ICM zouden zijn
gescoord, gesegmenteerd naar inkomensklasse, beroepscategorie en
leenbedrag; (2) naamsvermelding als datapartner in het validatierapport
(uitsluitend met uw voorafgaande schriftelijke toestemming); en (3) geen
enkele commerciële verplichting.

De gegevensoverdracht kan als volledig geanonimiseerd extract — geen
persoonsgegevens, geen rijksregisternummers, geen adressen. Een volledige
dataspecificatie en een ontwerp van onderzoeksdata-overeenkomst zijn op
verzoek beschikbaar; wij stellen ook voor om desgewenst volledig binnen uw
omgeving te werken, zodat geen data uw systemen verlaat.

Graag licht ik dit toe in een gesprek van 30 minuten, op een moment dat u
schikt.

Met vriendelijke groeten,
[Nicolas Adem] | Co-developer, Intertemporal Capital Model | [contact]

*Waarom Wauters/Argenta eerst: op Argenta-schaal is de CRO tegelijk
data-custodian én goedkeuringsautoriteit — één beslisser, snelste cyclus
van alle Belgische banken op de lijst.*

---

## DRAFT #2 — KBC — Prof. Dr. Barak Chizi (Group CDAO) — English, LinkedIn DM

**(Channel: LinkedIn connection request + this note. Max length matters —
this is 4 sentences by design. Email fallback B.Chizi@kbc.be, inferred.)**

> Dear Prof. Chizi — I'm co-developer of the ICM, a month-by-month
> lifecycle simulator that prices Belgian retail mortgages by the change in
> discounted lifetime client value, with a bisection solver for the optimal
> rate per profile. The model is fully built (2,100+ automated tests,
> multi-country tax engines) but deliberately unvalidated — we're seeking
> one Belgian data partner for a back-test on 200–500 anonymised 2016–2019
> originations against realised revenue. The partner gets a retrospective
> benchmarking report of their own book; the design is research-framed,
> fully anonymised, no commercial obligation. Would a 20-minute technical
> call be of interest? Happy to send the one-page summary and dataset spec.

*If he accepts the connection but doesn't reply in 10 days: one nudge with
the one-pager attached via email.*

---

## DRAFT #3 — Belfius — Hedi Ben Mahmoud (CRO) — English, email

To: H.BenMahmoud@belfius.be  **(INFERRED — flag; if it bounces, LinkedIn.)**

Subject: Back-Test Collaboration — Mortgage CLV Model Validation

Dear Mr Ben Mahmoud,

I am writing to invite Belfius to participate as data partner in the
empirical back-test of the Intertemporal Capital Model (ICM), a lifecycle
financial simulation model for Belgian retail mortgage clients. As Belfius
opens a new strategic cycle, a low-cost, no-obligation research
collaboration on pricing analytics may be timely.

The model simulates a client month by month from career start to death,
discounting all future cash flows to a single NPV score representing
expected lifetime bank revenue; a bisection pricing algorithm finds the
optimal mortgage rate per individual profile. The model is fully built and
back-test ready — what it does not yet have is empirical validation, which
is precisely what this collaboration would produce. The back-test requires
200–500 anonymised mortgage originations from 2016–2019, with realised
bank revenue over 3–5 years post-origination, to compute the correlation
between predicted CLV and observed margin.

In return, Belfius would receive: (1) a free benchmarking report showing
how your historical 2016–2019 mortgage clients would have been scored by
the ICM, segmented by income bracket, profession, and loan size; (2) named
acknowledgement as data partner in the validation report, only with your
prior written consent; and (3) no commercial obligation of any kind.

The data transfer can be structured as a fully anonymised extract — no
PII, no national registry numbers, no addresses — or the work can be done
entirely within your environment. A full dataset specification and a draft
Research Data Agreement are available on request.

I would welcome a 30-minute call at your convenience.

Yours sincerely,
[Nicolas Adem] | Co-developer, Intertemporal Capital Model | [contact]

*Parallel task (tracker row 6): LinkedIn-search "credit risk analytics
Belfius" for the working-level champion; if found before sending, send to
them FIRST and hold this letter two weeks — analytics-level before CRO is
the strategy's own rule; the CRO letter is the fallback, justified here by
his new-in-role profile.*

---

## DRAFT #4 — KU Leuven — Prof. Hans Degryse — English, email (academic route)

To: [hans.degryse@kuleuven.be — verify on the KU Leuven who-is-who page]

Subject: Research collaboration query — back-testing a lifecycle mortgage
CLV model on Belgian data (possible NBB MiRDH route)

Dear Professor Degryse,

I am co-developer of the Intertemporal Capital Model (ICM), a
month-by-month lifecycle simulator of Belgian retail clients that prices
mortgages by the change in the bank's discounted lifetime profit, with a
bisection solver for the rate. It is an independent (non-academic)
project, fully documented — the methodology document and test suite are
available — and deliberately unvalidated: the open question is whether the
predicted client ranking correlates with realised client-level bank
revenue on 200–500 Belgian originations from 2016–2019.

I am writing to you because of your work in empirical banking and your
collaborations with NBB researchers. Two questions: (1) would this
back-test interest you or a member of your group as a co-investigated
research project — the NBB MiRDH's Individual Credit Register appears to
be a viable data route but requires a university co-investigator; and (2)
failing that, could you point me to whom at the NBB or in the faculty such
a proposal should go?

I fully appreciate this is an unusual request from outside academia. I
would be glad to send the methodology document (written for a
model-validation audience, with a complete limitations section) and a
one-page summary, or to present the model in person in Leuven before
anything else.

With kind regards,
[Nicolas Adem] | Co-developer, Intertemporal Capital Model | [contact]
[If applicable by send date: "incoming student, Columbia University '30"]

*Alternates if no reply in 2 weeks: Frederiek Schoubben (head, Finance
Research Group, KU Leuven) or a UGent/VUB banking-finance professor. The
professor route unlocks BOTH the NBB ICR data AND credibility for every
bank thread.*

---

## THE JAN PACKAGE — enrollment plan (his two conditions, met head-on)

**Goal:** Jan reviews the model on his terms, then consents to a strictly
technical role. Nothing is promised to any bank about him meanwhile.

**Condition 1 — "He needs to review and understand the entire model."**
Give him, in this order:
1. `docs/MODEL_THEORY.md` — written FROM the code for exactly this reader:
   the three-stage architecture, income semantics, consumption curve,
   ledger and conservation identity, scoring, bisection, plus the 16-item
   limitations section. This is his map.
2. `docs/ICM_Session_D_Audit.md` + `docs/VALIDATION_FINDINGS.md` — the
   scoring-path audit trail.
3. The repo itself, `backend/model/` first (`model_simple.py`,
   `model_bisection.py`), then simulators.
4. A standing offer: you (or you + Claude in a session) walk him through
   any section live, with the worked example (35-year-old engineer,
   €4,500/mo, €250k/20y).

**The provenance rider (say this to him plainly):** "You're the only
person who can look at the current scoring core and tell me whether
anything of your original Java still lives in it, or whether it has been
fully replaced. I need that answer in writing for my own diligence — one
paragraph from you settles what no lawyer can." His review thereby doubles
as the IP-provenance sign-off the strategy has required since May. If his
answer is "parts remain," the strangler-fig rebuild plan (§11.6) executes
before any commercial step — the research back-test itself is not blocked,
but incorporation and contracts are.

**Condition 2 — "No sales, no business, no negotiation." Accept it fully —
it's the right design, not a concession.**
Role charter to agree verbally (write it down after):
- Jan explains the model: methodology calls, validation-team Q&A,
  technical objections. Nothing else.
- Nicolas owns: outreach, commercial terms, pricing, paperwork, follow-up.
- If a pricing conversation ever needs Jan in the room, Nicolas supplies
  the numbers beforehand; Jan states them straight, no negotiation
  tactics. (Tell him: with model-risk people, his allergy to negotiation
  theatre is an asset. Straight answers are the sales strategy.)
- Veto: Jan can decline any specific meeting, no reasons needed.
- Public naming (website, reports, emails) only with his explicit consent,
  revocable.

**Timing:** his review can run July 13–27 in parallel with batch 1–2
sends. Nothing in the drafts above depends on him. First calls land
end-July at the earliest — if his review is done, he can join; if not,
Nicolas takes call #1 solo with MODEL_THEORY.md as the leave-behind.

**One more thing to raise with him when the moment is right (not now):
ING.** Never approach ING as a partner without his explicit OK — tracker
row 10 has it parked regardless.

---

## PRE-δ RESIDUAL — 10-minute frontend walkthrough (do before any call)

In the browser on Windows (`python app.py`, open `icm_frontend.html`):
1. Load a default client — confirm the two NEW fields render: Current Rent
   and Borrower Segment.
2. Leave both empty → run → confirm output unchanged vs. a pre-field
   baseline run (no silent default; the BTL-by-default bug stays dead).
3. Set Current Rent = 850, Segment = FTB → run → After-world score should
   move (rent offset active); Before-world values identical.
4. Set Segment = Buy-to-Let with the same rent → run → offset behaviour
   should differ per the activation matrix.
5. Nonsense input (rent = -1, rent = 99999) → confirm validation catches
   it, no 500s.
6. Check the charts redraw correctly on each rerun (no stale series).
Any anomaly: screenshot + we fix before any demo.

---

## SEND SEQUENCE (mirror of tracker "Plan & gates")

- **Today/this week:** drafts #1–#4 out (verify inferred addresses first);
  Jan package delivered; walkthrough done.
- **Jul 20–24:** BNPPF once the new retail-risk head is identified on
  LinkedIn; vdk; Hypotheekwinkel repositioning note (beta CSV for the ε
  dry-run + one panel intro).
- **Jul 27–31:** single polite follow-up on batch 1 (+10 days rule).
- **Aug:** replies → calls → RDA when a DPO appears; target 1–2 live
  compliance reviews before Aug 28. They complete on their own clock while
  you're at Columbia — that was the point of sending in July.

Done-condition check for δ: tracking sheet ✔ (this package) · three
messages sent ☐ — that part is yours, today.
