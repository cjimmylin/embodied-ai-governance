# Idea

## Working title (the writer may improve it)

What Is Embodied AI Asked to Value? A Document-by-Principle Map of 6,765 Governance Sources

## Venue and reader

ICLR main conference, primary area "alignment, fairness, safety, privacy, and societal considerations" (secondary:
datasets and benchmarks). The reader is a machine-learning researcher who works on alignment, model specifications
("constitutions"), safety evaluation or embodied AI. The reader is not a governance scholar and has not heard of most of
the documents. Every governance term must be explained in a clause the first time it appears.

## The problem

1. **Alignment needs a target, and for embodied AI nobody has measured one.** Aligning a system, writing a model
   specification for it, or building a safety benchmark for it all presuppose a statement of what the system should
   value and do. For machines that sense and act in the physical world (robots, automated vehicles, drones, autonomous
   weapons; "physical AI" in this study) that statement is today taken from one of two places: the developer's own
   judgment, or short canonical lists of AI-ethics principles.
2. **The canonical lists are small, old, hand-coded, flat, and about software.** The best-known syntheses were coded by
   hand from tens to a few hundred guidelines about AI in general, mostly issued by governments, firms and universities
   of high-income countries. They report which principles appear, not who states them, with what legal force, with what
   enforcement, or which principle gives way when two conflict. They predate deployed embodied systems. Whether the
   values asked of physical AI differ from those asked of AI in general has not been measured at scale.
3. **"Whose values?" is an empirical question that has lacked data.** Work on pluralistic alignment asks which
   stakeholders a target encodes and how sensitive it is to the rule used to aggregate them. For physical AI there has
   been no large record of what different kinds of issuer (governments, regulators, industry, academia, labor unions,
   faith bodies, Indigenous organizations, civil society) ask for.
4. **Scale is the obstacle, and language models remove it only if their coding can be audited.** Tens of thousands of
   pages in dozens of languages cannot be hand-coded. Language models can read them, but a model-coded dataset is useful
   to others only if every code carries evidence and the consistency of the coding is measured.

## The core idea

Treat the world's governance writing about AI and physical AI as an observational record of *stated value
specifications*, and measure it with a two-pass language-model coding pipeline whose output is a
**document-by-principle matrix**. The matrix is built so that it can answer the questions an alignment researcher asks
of a candidate target:

- **Content.** Which principles does the record contain, and how often is each stated?
- **Embodiment.** How does the target change when the machine has a body? (Physical-AI sources against general-AI
  sources, with and without adjustment for who issued the document, where, when and in what form.)
- **Voice.** Who asked for each principle? Which principles would be missing from a target built without a given voice?
- **Aggregation.** How much of what each voice asks for does a short "consensus" list cover, and how does the list
  change when voices are weighted equally instead of by volume?
- **Firmness.** Is a principle stated as a binding obligation or as an aim, and is it paired with an enforcement
  mechanism?
- **Conflict.** Which principles do the sources themselves say conflict, and which side yields?

## Method in brief (details and all numbers are in experimental_log.md)

1. **Corpus.** A collection of public governance sources on AI and physical AI, screened by two independent automated
   relevance screens; this study reads every source that passed either. The main analysis set has 6,765 readable,
   non-duplicate sources about AI: 3,128 about physical AI and 3,637 about AI in general, which serve as the baseline for
   what embodiment changes. Voices that are almost absent from the main set (labor, faith, Indigenous, Global South civil
   society, advocacy) are added through a purposive supplement, always flagged and never used for corpus-wide shares.
2. **Open pass.** A language model reads each source and extracts every normative statement as a labelled principle with
   a verbatim quote, a mode (binding obligation, commitment, recommendation, value statement, ...) and a duty-bearer,
   plus document fields (issuer type, country, form, year, physical-AI relevance) and the tensions and gaps the source
   itself names.
3. **Codebook induction.** The extracted statements are embedded and clustered twice, once over all statements and once
   over thin-voice statements only so that minority themes are not absorbed into large clusters; clusters are named by a
   model, consolidated and reviewed into a codebook of 128 principles in 16 families, each with a definition written as a
   test, inclusions and exclusions. Statements held out of codebook development test its coverage.
4. **Closed pass.** Every source is read again against every one of the 128 principles and coded absent, present or
   emphasized, with a verbatim quote for the principles it emphasizes. This gives the closed layer of the matrix; the
   assignment of open-pass statements to the codebook gives an independent open layer used as a robustness check.
5. **Audit of the coding.** Quotes are checked verbatim against the source text. Stratified samples are re-read by two
   larger models of the same family and re-coded by the same model, and the headline contrasts are recomputed from the
   second coder's codes. Validation against human coders is prepared and has not been done; the paper must say so
   plainly.
6. **Analyses.** Prevalence with intervals; group contrasts with multiple-testing control and organization-clustered
   regression; coverage of each group by short lists; pooled against voice-balanced ranking; diversity measures borrowed
   from ecology; clustering of sources into types; binding force and mechanism backing; tensions and their resolution.

### Formal objects (use only these; no decorative mathematics)

- Matrix $M \in \{0,1,2\}^{N \times K}$ with $N$ sources and $K = 128$ principles; $B = \mathbb{1}[M > 0]$. A source
  *expresses* principle $k$ when $B_{dk} = 1$; it is *normative* when it expresses at least one principle.
- Prevalence of principle $k$ in a group of sources $G$: $p_k(G) = \frac{1}{|G|}\sum_{d \in G} B_{dk}$, over normative
  sources, with Wilson intervals.
- Contrast between groups: difference in prevalence and log odds ratio; adjusted contrast from a logistic regression of
  $B_{dk}$ on the group indicator and covariates, standard errors clustered by issuing organization; Benjamini-Hochberg
  control across principles.
- Coverage of a group $G$ by a list of principles $L$: $C(G, L) = \sum_{d \in G}\sum_{k \in L} B_{dk} \,/\, \sum_{d \in
  G}\sum_{k} B_{dk}$, the share of the group's expressions that fall inside the list.
- Voice-balanced prevalence: $\bar p_k = \frac{1}{V}\sum_{v} p_k(G_v)$ over $V$ voices, against pooled prevalence
  $p_k(\cup_v G_v)$.
- Hardness of a principle or group: binding obligations as a share of its prescriptive statements (open pass).
- Agreement between coders: Cohen's kappa and Gwet's AC1 over cells, per principle and per family.

## What the paper contributes (ranked by importance for this reader)

1. **A measured target for embodied AI, and evidence that it differs from the canonical one.** Physical-AI sources ask
   more for safety, control of force and assurance mechanisms, and much less for fairness, privacy, transparency and
   participation than general-AI sources; the differences hold after adjustment for issuer, region, period, document
   form, language and length. A list built from general-AI sources covers far less of what physical-AI sources express.
   The vocabulary of AI ethics entered physical-AI sources in 2017 to 2019 and has gained little ground since.
2. **Evidence on whose values a corpus-derived target encodes.** Governments and academia supply most sources. Labor,
   faith and Indigenous sources state principles that are almost absent elsewhere; a pooled short list covers much less
   of what they express; their own most frequent principles are mostly outside it; and the list changes when voices are
   weighted equally. At the same time, voice, region and period each explain only a few percent of the variation
   between individual sources, so the differences are concentrated in specific principles, not spread over the whole
   profile.
3. **Evidence that the target is soft and internally contested.** Only a minority of prescriptive statements are binding;
   the broad values are stated as aims; binding force is concentrated in regulators and in physical-AI rules. Sources
   name thousands of tensions between principles, innovation is a party to about half of them, and most sources declare a
   balance without saying which side yields. A target read off such documents does not come with a priority ordering.
4. **An auditable pipeline for corpus-scale value measurement**: open extraction, codebook induction with a separate
   clustering for minority voices, closed coding of every source against every principle with verbatim evidence, and a
   reliability audit across three model sizes, repeat runs, two matrix layers and many alternative analysis sets.
5. **Resources**: the 128-principle codebook with definitions, both passes' instructions and schemas, all analysis code
   and every aggregate table. (The per-source matrix is not released; see notes.md.)

## Why this design

- **Two passes.** Open extraction lets the principles come from the sources, including principles no existing list has;
  closed coding makes every source comparable on every principle and makes absence a decision instead of an omission.
  Having both gives two matrices from different procedures, which bounds how much the findings depend on procedure.
- **A general-AI baseline in the same corpus, read by the same pipeline.** What is specific to embodiment can only be
  shown against a baseline measured the same way.
- **A separate clustering of thin-voice statements.** In a pooled clustering, minority themes are absorbed by large
  clusters dominated by governments and academics; clustering them separately keeps them visible until an explicit,
  recorded consolidation decision.
- **Purposive supplement kept apart.** Voices that barely exist in what the open web returns have to be sought on
  purpose; keeping them out of corpus-wide statistics keeps those statistics interpretable.
- **Evidence quotes and model-to-model audits.** They make the coding inspectable and its consistency measurable without
  claiming it is correct.

## What the paper must not claim

See notes.md. In short: the coders were language models of one family and human validation has not been done;
the corpus is a collection, not a sample; shares describe this corpus; the supplement is purposive; associations are not
causal; nothing is said about whether stated values are enacted; the per-source matrix is not released.

## Implications to draw (as discussion, each tied to a result in the log, none as a new empirical claim)

- **For model specifications of embodied systems.** A specification built from generic AI-ethics lists both omits what
  physical-AI governance asks for most (operating within defined conditions, physical safety of people nearby, fail-safe
  fallback, human control over force, liability) and imports principles that physical-AI governance has, so far, asked
  for much less (fairness, privacy, participation). The second gap is a finding about governance, not a licence to drop
  those principles: embodied systems carry cameras into homes and workplaces.
- **For pluralistic alignment.** The aggregation rule is a design decision with measurable consequences; the matrix lets
  one compute them.
- **For conflict handling.** Because sources mostly declare balance, a specification that needs a priority ordering has
  to supply it; the sources that do settle a tension show which way they settle it.
- **For evaluation.** The principles that are specific to physical AI, and the mechanisms that back each value, are a
  candidate list of what a safety evaluation of an embodied system could be asked to cover. The paper does not itself
  evaluate any embodied system.
