# Idea

## Working title (the writer may improve it)

What Is Embodied AI Asked to Value, and Do We Test for It? 6,765 Governance Sources against 202 Safety Benchmarks

## Venue and reader

ICLR main conference, primary area "alignment, fairness, safety, privacy, and societal considerations" (secondary:
datasets and benchmarks). The reader is a machine-learning researcher who works on alignment, model specifications
("constitutions"), safety evaluation or embodied AI. The reader is not a governance scholar and has not heard of most of
the documents. Every governance term must be explained in a clause the first time it appears.

## The problem

1. **Alignment and evaluation need a target, and for embodied AI nobody has measured one.** Aligning a system, writing a
   model specification for it, or building a safety benchmark for it all presuppose a statement of what the system
   should value and do. For machines that sense and act in the physical world (robots, automated vehicles, drones,
   autonomous weapons; "physical AI" in this study) that statement is today taken from one of two places: the
   developer's own judgment, or short canonical lists of AI-ethics principles.
2. **The canonical lists are small, old, hand-coded, flat, and about software.** The best-known syntheses were coded by
   hand from tens to a few hundred guidelines about AI in general, mostly issued by governments, firms and universities
   of high-income countries. They report which principles appear, not who states them, with what legal force, or which
   principle gives way when two conflict. They predate deployed embodied systems.
3. **Embodied-AI safety benchmarks are multiplying, and nobody has checked what they cover against what is asked.**
   Dozens of benchmarks for hazardous instructions, jailbreaks of robot policies and unsafe plans appeared in two years.
   Each chooses its own notion of "safe". Whether, taken together, they measure the principles that the public record
   asks of embodied systems is unknown. A field that evaluates only what is convenient to simulate can report progress
   while whole classes of stated requirements go unmeasured.
4. **"Whose values?" is an empirical question that has lacked data** for physical AI: no large record existed of what
   governments, regulators, industry, academia, labor unions, faith bodies, Indigenous organizations and civil society
   each ask for.
5. **Scale is the obstacle, and language models remove it only if their coding can be audited.** A model-coded record is
   useful to others only if every code carries evidence, the consistency of the coding is measured, and the coding is
   compared with human coding wherever a comparison is possible.

## The core idea

Measure both sides of the specification problem with one instrument.

- **Demand.** Treat governance writing about AI and physical AI as an observational record of *stated value
  specifications* and code it with a two-pass language-model pipeline into a **document-by-principle matrix**
  (6,765 sources by 128 principles induced from the sources themselves).
- **Measurement.** Code the published embodied-AI safety and ethics benchmarks (202, found by a systematic search)
  against the *same 128 principles*, and ask which stated principles any benchmark measures.
- **Check on the instrument.** Run the unchanged coding pass on a published set of guidelines that another research
  team coded by hand, and report agreement with the human codes.

The matrix answers the questions an alignment researcher asks of a candidate target:

- **Content and embodiment.** Which principles does the record contain, and how does the target change when the machine
  has a body? (Physical-AI against general-AI sources, with and without adjustment for who issued the document, where,
  when and in what form; with and without the principles written for physical AI; by kind of machine; without weapons
  documents.)
- **Measurement.** Which of the principles asked of embodied systems does a published benchmark measure, which that a
  test of a system's behavior could measure have none, and how concentrated is what benchmarks measure?
- **Voice and aggregation.** Who asked for each principle; how much of what each voice asks does a short "consensus"
  list cover; how does the list change when voices weigh equally?
- **Firmness and conflict.** Is a principle stated as a binding obligation or as an aim, and when sources say two
  principles conflict, which side yields?

## Method in brief (details and all numbers are in experimental_log.md)

1. **Corpus.** A collection of public governance sources on AI and physical AI, screened by two independent automated
   relevance screens. The main analysis set has 6,765 readable, non-duplicate sources about AI: 3,128 about physical AI
   and 3,637 about AI in general (the baseline). Voices almost absent from the main set (labor, faith, Indigenous, Global
   South civil society, advocacy) are added through a purposive supplement, always flagged and never used for
   corpus-wide shares.
2. **Open pass.** A language model reads each source and extracts every normative statement as a labelled principle with
   a verbatim quote, a mode (binding obligation, commitment, recommendation, value statement, ...) and a duty-bearer,
   plus document fields and the tensions the source itself names.
3. **Codebook induction.** Extracted statements are embedded and clustered twice, once over all statements and once
   over thin-voice statements only so that minority themes are not absorbed; clusters are named by a model,
   consolidated and reviewed into 128 principles in 16 families, each with a definition written as a test. Held-out
   statements test coverage.
4. **Closed pass.** Every source is read again against every one of the 128 principles and coded absent, present or
   emphasized, with a verbatim quote for emphasized principles.
5. **Audit of the coding (Part B of the log).** Quotes checked verbatim; stratified samples re-read by two larger models
   of the same family and re-coded by the same model; headline contrasts recomputed from the second coder's codes.
6. **Criterion check against published human coding (Part J of the log, Study C).** The unchanged closed pass is run on
   guidelines that a different research team coded by hand into a coarser set of categories; the 128 principles are
   mapped to those categories by a crosswalk fixed before any comparison; agreement, sensitivity and specificity are
   reported per category, and a sample of disagreements is adjudicated against the text. This is a check against a
   different codebook on general-AI documents, not a validation of the 128-code matrix. The study's own human validation
   kit is prepared and has not been run; the paper must say so plainly.
7. **Benchmark coverage audit (Part I of the log, Study B).** A systematic arXiv search (4,259 candidates), two-model
   screening, and coding of each included benchmark paper against the 128 principles by two models (a third on a
   sample), with a verbatim quote for every code. Three models classify each principle as a property of a system's
   behavior (testable on the system), of the development process, or of institutions; coverage is reported for the
   behaviorally testable principles. Results are reported under three counting rules (one coder, both coders, any
   coder), and each claim is made under the rule least favorable to it.
8. **Checks asked for by reviewers of an earlier draft (Parts K and L of the log).** Contrasts and coverage with the
   physical-AI-specific principles removed or merged; contrasts by kind of machine and without weapons and defense
   sources; simulated noise in the model-assigned covariates; coder disagreement compared between physical-AI and
   general-AI sources; the differential error that would be needed to remove a contrast; second- and third-coder
   agreement on the mode labels (hardness) and on the classification of named conflicts.
9. **Analyses.** Prevalence with intervals; group contrasts with multiple-testing control and organization-clustered
   regression; coverage of each group by short lists; pooled against voice-balanced ranking; binding force; tensions
   and their resolution; governance demand against number of benchmarks per principle.

### Formal objects (use only these; no decorative mathematics)

- Matrix $M \in \{0,1,2\}^{N \times K}$ with $N$ sources and $K = 128$ principles; $B = \mathbb{1}[M > 0]$. A source
  *expresses* principle $k$ when $B_{dk} = 1$; it is *normative* when it expresses at least one principle.
- Prevalence of principle $k$ in a group of sources $G$: $p_k(G) = \frac{1}{|G|}\sum_{d \in G} B_{dk}$, over normative
  sources, with Wilson intervals. *Demand* for principle $k$ is $p_k$ over the normative physical-AI sources.
- Contrast between groups: difference in prevalence and log odds ratio; adjusted contrast from a logistic regression of
  $B_{dk}$ on the group indicator and covariates, standard errors clustered by issuing organization; Benjamini-Hochberg
  control across principles.
- Coverage of a group $G$ by a list of principles $L$: $C(G, L) = \sum_{d \in G}\sum_{k \in L} B_{dk} \,/\, \sum_{d \in
  G}\sum_{k} B_{dk}$.
- Voice-balanced prevalence: $\bar p_k = \frac{1}{V}\sum_{v} p_k(G_v)$ over $V$ voices, against pooled prevalence.
- Benchmark matrix $E \in \{0,1,2\}^{J \times K}$ with $J = 202$ benchmarks, coded on the same $K$ principles;
  *measurement* of principle $k$ is $m_k = \sum_j \mathbb{1}[E_{jk} > 0]$, the number of benchmarks with a task, scenario
  or metric for it. A principle is *unmeasured* when $m_k = 0$ under the any-coder rule.
- Hardness: binding obligations as a share of prescriptive statements (open pass).
- Agreement between coders: Cohen's kappa and Gwet's AC1; against human codes also sensitivity, specificity and
  positive predictive value.

## What the paper contributes (ranked by importance for this reader)

1. **A measured target for embodied AI, and what in it differs from the canonical one after the obvious explanations
   are removed.** Physical-AI sources state fairness, privacy, transparency and participation much less often than
   general-AI sources. (Dignity and ethics is lower overall, 0.27, but significantly lower for only 7 of 13 kinds of
   machine, and higher for care and companion robots: do not list it among the robust contrasts without this
   qualification.) This holds after adjustment for issuer, region,
   period, document form, language and length; with the 28 principles written for physical AI removed; without weapons
   and defense documents; and, for fairness, for 12 of 13 kinds of machine (Part K). What physical-AI sources add is
   stated in principles specific to machines (operating within defined conditions, physical safety near machines,
   fail-safe fallback) and in instruments of permission and proof (authorization, certification, insurance, incident
   reporting). Two contrasts that look like embodiment effects are not: the higher share of "peace, security and use of
   force" is carried by weapons and defense documents and reverses without them, and the higher share of the safety
   family rests entirely on the safety principles written for physical AI. A top-20 list from general-AI sources covers
   35.1% of what physical-AI sources express against 50.9% for general-AI sources; about half of that gap remains
   when the physical-AI-specific principles are removed, and none at the level of the 16 families: the two targets share
   families and differ in principles. Care and companion robots do not follow the overall pattern.
2. **The first audit of embodied-AI benchmarks against what is asked of embodied systems.** Benchmarks concentrate on a
   handful of safety principles; most stated principles, and several that a behavioral test could measure and that
   governance sources state often (human control over the use of force, a human's ability to take back control, an
   emergency stop, telling people they are dealing with a machine), have no or almost no benchmark. Measurement follows
   demand only moderately. The result is a concrete, ranked list of what is asked and not tested.
3. **Evidence on whose values a corpus-derived target encodes.** Governments and academia supply most sources; a pooled
   short list covers much less of what labor, faith and Indigenous sources express; the list changes at its margins when
   voices weigh equally.
4. **Evidence that the target is soft and internally contested.** Only a minority of prescriptive statements are
   binding; sources name thousands of conflicts between principles and mostly declare a balance without saying which
   side yields. A target read off such documents does not come with a priority ordering.
5. **An auditable pipeline for corpus-scale value measurement**, with a reliability audit across three model sizes and
   repeat runs, and a criterion check against published human coding.
6. **Resources**: the 128-principle codebook with definitions and a behavioral-testability label for each principle; the
   benchmark-by-principle matrix for the 202 benchmarks with evidence quotes (public papers); both passes' instructions
   and schemas; all analysis code and every aggregate table. (The per-source governance matrix is not released; see
   notes.md.)

## Why this design

- **One codebook for demand and measurement.** Coding benchmarks with the codebook induced from governance sources puts
  what is asked and what is tested on the same axis; a codebook written for benchmarks would hide what they omit.
- **Three counting rules, each claim under the least favorable rule.** A statement that a principle has no benchmark is
  made only if no coder found one; a statement that benchmarks concentrate on safety is made from codes both coders
  assigned.
- **A behavioral-testability label.** Many stated principles address legislators or institutions (a treaty, a licensing
  regime, liability rules); no test of a machine could measure them. Gaps are reported for the principles that a test
  of a system's behavior could measure, so the audit does not blame benchmarks for not measuring law.
- **Two passes.** Open extraction lets the principles come from the sources; closed coding makes every source
  comparable on every principle and makes absence a decision instead of an omission.
- **A general-AI baseline in the same corpus, read by the same pipeline.**
- **A separate clustering of thin-voice statements**, and a purposive supplement kept apart from corpus-wide statistics.
- **Evidence quotes, model-to-model audits and a human-coded criterion set.** They make the coding inspectable and
  bound its error without claiming it is correct.

## What the paper must not claim

See notes.md. In short: the coders were language models of one family; the study's own human validation has not been
done and the criterion check is against a different, coarser codebook; the corpus is a collection, not a sample; the
supplement is purposive; associations are not causal; nothing is said about whether stated values are enacted or about
how any system behaves; "measured by a benchmark" means the benchmark has some task, scenario or metric for the
principle, not that it measures it well; the per-source governance matrix is not released.

## Implications to draw (as discussion, each tied to a result in the log, none as a new empirical claim)

- **For evaluation.** The principles that a behavioral test could measure and that no benchmark measures are a ranked
  agenda for benchmark builders; the principles specific to physical AI show what generic safety suites leave out.
  Reporting a single "safety" score hides which stated requirements were tested.
- **For model specifications of embodied systems.** A specification built from generic AI-ethics lists names the right
  families and misses the machine-specific principles inside them, and it carries principles (fairness, privacy,
  participation) that physical-AI governance writing has, so far, stated much less. The second gap is a
  finding about governance writing, not a licence to drop those principles: embodied systems carry cameras into homes
  and workplaces.
- **For pluralistic alignment.** The aggregation rule is a design decision with measurable consequences.
- **For conflict handling.** Because sources mostly declare balance, a specification that needs a priority ordering has
  to supply it.
