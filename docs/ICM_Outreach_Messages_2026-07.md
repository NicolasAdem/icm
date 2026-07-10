# ICM — Outreach Message Templates (2026-07)

**This file supersedes §6 of `backend/data/acquisition_docs/
ICM_DataPartner_OutreachStrategy.pdf` (March 2026).** The PDF's §6
templates contain claims that violate the honest-positioning agreement
of 2026-07-06 and stale facts (see the change log at the bottom). Use
the templates below. All other sections of the PDF (targets, contacts,
GDPR, channels) remain the reference, though §7's timeline dates are
March-vintage and should be read as relative phases, not calendar dates.

USAGE NOTES (unchanged): all messages are templates. Personalise the
recipient's name, bank, and any specific detail you know about their
published work, recent role change, or bank initiative before sending.
Never send a template verbatim. French versions are for Francophone
contacts (Belfius, BNP Paribas Fortis Brussels-facing contacts, Crelan,
and all Walloon-region contacts).

Claim discipline for ALL outreach (from the honest-positioning
agreement): no review scores, no valuation figures, no "independent
review" language, no regulatory-approval promises. Every claim must be
verifiable from the repo or the documentation we can hand over on the
first call.

ATTACHMENTS (added 2026-07-10, session α — the documents every
template promises now exist, all in backend/data/acquisition_docs/):

1. `ICM_OnePage_Technical_Summary.pdf` — attach to the FIRST reply to
   any positive response (or to the first email itself for warm
   contacts). What the ICM is, how the score is built (three-stage
   pipeline, After − Before), what the back-test computes, what the
   partner gets. One page, claim-discipline compliant.
2. `ICM_BackTest_DataSpec.{docx,pdf}` — attach when the conversation
   turns technical or the partner asks "what exactly do you need".
   Footer/subtitle cleaned 2026-07-10 (retired 8.2/10 + v1.6 tags that
   had survived the truth pass); GDPR section now names the RDA.
3. `ICM_Research_Data_Agreement_DRAFT.{docx,pdf}` — the "draft
   Research Data Agreement available on request" promised in every
   template below. Send when compliance/DPO enters the thread, always
   with the framing that it is a draft for THEIR counsel to mark up.
   Structure: three delivery options (in-environment / data room /
   k ≥ 5 anonymised extract), WP29 three-risk anonymisation annex,
   GDPR Art. 89 + Belgian Act 30 July 2018 Title 4 fallback regime,
   destruction certificate, publication and naming only with written
   consent, no-commercial-obligation clause. Bracketed [•] terms are
   deliberately open for negotiation.

Note on the acknowledgement promise: templates offer "named
acknowledgement as data partner". The RDA (clause 9.3) makes this
opt-in with prior written consent — which is what any compliance team
would demand anyway. No template change needed; the offer stands, the
RDA just formalises that it is the partner's choice.

---

## 6.1 — CRO / Head of Model Risk (English — formal, peer-level)

Subject: Back-Test Collaboration — Mortgage CLV Model Validation

Dear [Name],

I am writing to invite [Bank Name] to participate as data partner in
the empirical back-test of the Intertemporal Capital Model (ICM), a
lifecycle financial simulation model for Belgian retail mortgage
clients.

The model simulates a client month by month from career start to death,
discounting all future cash flows to a single NPV score representing
expected lifetime bank revenue. A bisection pricing algorithm finds the
optimal mortgage rate for each individual client profile. The model is
fully built and back-test ready — what it does not yet have is empirical
validation, which is precisely what this collaboration would produce.
The back-test requires 200–500 anonymised mortgage originations from
2016–2019, with realised bank revenue over 3–5 years post-origination,
to compute the correlation between predicted CLV and observed margin.

In return for participation, [Bank Name] would receive: (1) a free
benchmarking report showing how your historical 2016–2019 mortgage
clients would have been scored by the ICM, segmented by income bracket,
profession, and loan size; (2) named acknowledgement as data partner in
the validation report; and (3) no commercial obligation of any kind.

The data transfer can be structured as a fully anonymised extract — no
PII, no national registry numbers, no addresses. The minimum viable
dataset covers age bracket, income decile, profession category, loan
amount, accepted rate, loan term, and realised NIM over the observation
window; current monthly rent at origination and borrower segment
(first-time buyer / mover / buy-to-let) further improve accuracy where
available. A full dataset specification and a draft Research Data
Agreement are available on request.

I would welcome a 30-minute call to discuss. I am available at your
convenience.

Yours sincerely,
[Your name] | Co-developer, Intertemporal Capital Model | [Contact details]

---

## 6.2 — Directeur des Risques / Responsable Validation de Modèles (Français)

Objet : Collaboration back-test — Validation d'un modèle CLV hypothécaire

Madame, Monsieur [Nom],

Je me permets de vous contacter afin de proposer à [Nom de la banque]
de devenir partenaire de données dans le cadre de la validation
empirique de l'Intertemporal Capital Model (ICM), un modèle de
simulation financière sur cycle de vie destiné aux clients de crédit
hypothécaire en Belgique.

Le modèle simule un client mois par mois, de son entrée dans la vie
active jusqu'à son décès, en actualisant l'ensemble des flux financiers
en un score NPV unique représentant la valeur vie client attendue pour
la banque. Un algorithme de bisection détermine le taux hypothécaire
optimal pour chaque profil client spécifique. Le modèle est entièrement
construit et prêt pour le back-test — ce qui lui manque encore, c'est
la validation empirique, et c'est précisément l'objet de cette
collaboration. Le back-test requiert 200 à 500 dossiers hypothécaires
anonymisés originés entre 2016 et 2019, avec les revenus bancaires
réalisés sur 3 à 5 ans post-origination, afin de calculer la
corrélation entre le CLV prédit et la marge observée.

En échange de votre participation, [Nom de la banque] recevrait : (1)
un rapport de benchmarking gratuit montrant comment vos clients
hypothécaires historiques 2016–2019 auraient été scorés par le modèle,
segmentés par tranche de revenu, catégorie professionnelle et montant
du prêt ; (2) une mention nominative en tant que partenaire de données
dans le rapport de validation ; et (3) aucune obligation commerciale
d'aucune sorte.

Le transfert de données peut être structuré sous forme d'extrait
entièrement anonymisé — sans données personnelles identifiables, sans
numéro de registre national, sans adresse. Le jeu de données minimal
couvre la tranche d'âge, le décile de revenu, la catégorie
professionnelle, le montant du prêt, le taux accepté, la durée du prêt
et la NIM réalisée sur la fenêtre d'observation ; le loyer mensuel au
moment de l'origination et le segment emprunteur (primo-accédant /
autre / investisseur locatif) améliorent encore la précision lorsqu'ils
sont disponibles. Une spécification complète du jeu de données et un
projet d'accord de partage de données de recherche sont disponibles sur
demande.

Je serais heureux(se) de vous proposer un appel de 30 minutes à votre
convenance.

Veuillez agréer, Madame, Monsieur, l'expression de mes salutations
distinguées,
[Votre nom] | Co-développeur(se), Intertemporal Capital Model | [Coordonnées]

---

## 6.3 — Senior Credit Analytics Professional (English — warmer, technical)

Subject: Mortgage CLV back-test — looking for a Belgian data partner
(200–500 originations, 2016–2019)

Hi [Name],

I am co-developer of the ICM — a month-by-month lifecycle financial
simulator for Belgian retail clients that computes a single NPV score
representing the bank's expected lifetime profit from a mortgage
relationship. The model is fully built — a 2,100-test suite, 31-country
tax engine coverage, and a verified back-test pipeline — and is now
seeking its first empirical validation.

The back-test is straightforward: run the model against 200–500
historical Belgian mortgage originations from 2016–2019, compute the
Pearson correlation between predicted CLV scores and realised bank
revenue (NIM + fees) over 3–5 years post-origination. That correlation
is the number that separates a sophisticated estimate from a validated
prediction — it is the first question any model-validation team would
ask, and it is the question we want to answer with real data rather
than claim in advance.

What we are asking for: a fully anonymised extract — age bracket, income
decile, profession category (EmployeeSalary / CivilServant /
SelfEmployed), loan amount, accepted rate, loan term, and realised NIM
per pseudonymised client ID; current monthly rent at origination and
borrower segment (FTB / mover / buy-to-let) are optional fields that
sharpen the counterfactual baseline where available. No PII. We would
propose working in your environment or via a secure data room so no
data leaves your systems.

What you get in return: a benchmarking report showing how your
historical portfolio scores under the ICM — where it agrees with your
pricing decisions and where it disagrees. That is a retrospective view
of the book few institutions currently produce internally. Plus named
acknowledgement in the validation report and early access to the
validated model before wider commercial release.

Happy to share the technical documentation (architecture docs, the full
test suite, the dataset specification). Would you be open to a
technical call in the next 2–3 weeks?

Best,
[Your name] | [Contact details] | Intertemporal Capital Model

---

## 6.4 — Analyste Crédit Senior (Français — registre technique)

Objet : Back-test CLV hypothécaire — recherche partenaire de données
belge (200–500 dossiers, 2016–2019)

Bonjour [Prénom],

Je suis co-développeur(se) de l'ICM — un simulateur financier sur cycle
de vie, mois par mois, pour clients de détail belges, qui produit un
score NPV unique représentant le profit vie client attendu pour la
banque. Le modèle est entièrement construit — une suite de 2 100 tests,
des moteurs fiscaux couvrant 31 pays, et un pipeline de back-test
vérifié — et cherche maintenant sa première validation empirique.

Le back-test est technique et ciblé : lancer le modèle sur 200 à 500
dossiers hypothécaires belges originés entre 2016 et 2019, calculer la
corrélation de Pearson entre les scores CLV prédits et les revenus
bancaires réalisés (NIM + commissions) sur 3 à 5 ans post-origination.
Cette corrélation est le chiffre qui sépare une estimation sophistiquée
d'une prédiction validée — c'est la première question que poserait
toute équipe de validation, et nous préférons y répondre avec des
données réelles plutôt que l'affirmer d'avance.

Ce que nous demandons : un extrait entièrement anonymisé — tranche
d'âge, décile de revenu, catégorie professionnelle (Salarié /
Fonctionnaire / Indépendant), montant du prêt, taux accepté, durée, et
NIM réalisée par ID client pseudonymisé ; le loyer mensuel au moment de
l'origination et le segment emprunteur (primo-accédant / autre /
investisseur locatif) sont des champs optionnels qui affinent la base
contrefactuelle lorsqu'ils sont disponibles. Aucune donnée personnelle
identifiable. L'extrait ne quitterait pas vos systèmes.

Ce que vous recevrez : un rapport de benchmarking montrant comment
votre portefeuille historique se score sous l'ICM — où le modèle
converge avec vos décisions de tarification et où il diverge. C'est une
vue rétrospective du portefeuille que peu d'institutions produisent en
interne aujourd'hui. Plus une mention dans le rapport de validation et
un accès anticipé au modèle validé avant toute diffusion commerciale.

Je peux partager la documentation technique (architecture, suite de
tests complète, spécification du jeu de données) si cela vous est
utile. Seriez-vous disponible pour un appel technique dans les 2 à 3
prochaines semaines ?

Cordialement,
[Votre nom] | [Coordonnées] | Intertemporal Capital Model

---

## Change log vs. PDF §6 (March 2026)

1. REMOVED "independently reviewed at 8.2/10" / "independent technical
   review (8,2/10, mars 2026)" from all four templates. The review was
   internal, not independent, and the figure did not even match the
   assessment doc (8.5). A model-risk recipient's first question would
   be "reviewed by whom?" — a question the old claim could not survive.
   Replaced with verifiable facts (test suite size, pipeline status)
   and an explicit "not yet validated — that is the point of this ask"
   framing, which is both honest and a stronger opener for this
   audience.
2. REMOVED the claim that a validated r > 0.5 makes the model "a
   product a risk team will approve under IFRS 9 and Basel IV." Those
   frameworks govern provisioning and capital, not CLV pricing-model
   approval; the claim overreached and would read as such to exactly
   the people these emails target. Replaced with the accurate framing:
   the correlation is the first question a validation team would ask.
3. "350-test suite" → 2,100-test suite; "suite de 350 tests" → 2 100.
4. "ICM v1.6" version tags dropped (stale; version naming is internal).
5. "Academic back-test" → "empirical back-test" in 6.1/6.2 — the
   academic framing belongs to the NBB MiRDH route with a university
   co-investigator, which is not yet in place.
6. "Retrospective portfolio intelligence you currently cannot produce
   internally" softened to "a retrospective view of the book few
   institutions currently produce internally" — same point, without
   telling a bank's analytics head what their team cannot do.
7. Minimum-dataset field lists in all four templates now include
   current monthly rent and borrower segment as optional
   accuracy-improving fields, consistent with the updated
   ICM_BackTest_DataSpec (which the API now genuinely honours via
   currentMonthlyRent / borrowerType, shipped 2026-07-09).
8. r > 0.5 kept OUT of the emails as a promised threshold; the
   correlation is named as the object of study, not pre-committed to a
   pass/fail line in a first outreach message.
