# Notes for every agent: venue, positioning, rules (second run)

## Venue and format

- ICLR, double-blind. Main text at most **9 pages** (references, the ethics statement, the reproducibility statement and
  appendices do not count). Use the appendix generously: reviewers of this kind of paper reward a complete record.
- Required end matter, before the references: an **Ethics statement**, a **Reproducibility statement**, and a short
  statement on the **use of large language models** (see below).
- Terminology. The study's term is "physical AI": machines that sense and act in the physical world (robots, automated
  vehicles, drones and other unmanned aircraft, autonomous vessels, autonomous weapons, exoskeletons). Define it once,
  say that it is what the machine-learning literature calls embodied AI when deployed, and then use "physical AI"
  throughout. "General-AI sources" are sources about AI that are not about physical AI. A "voice" is the kind of
  organization that issued a source. A "principle" is one of the 128 codes; a "family" one of the 16 groups of codes.
  A "benchmark" is one of the 202 evaluation resources in the audit. *Demand* for a principle is the share of normative
  physical-AI sources that express it; *measurement* is the number of benchmarks that have a task, scenario or metric
  for it. American spelling.
- Audience. Machine-learning researchers. Write results as findings with their numbers in tables and figures; do not
  string many numbers through a sentence. Explain each governance term in a clause. No policy recommendations addressed
  to governments; implications are for people who build, specify and evaluate embodied systems.
- Figures: text inside figures at least 8 pt at printed size; one message per figure; color-blind-safe palette, the
  same color for the same thing in every figure (physical AI `#D55E00`, general AI `#0072B2`, purposive supplement
  `#009E73`, neutral grays `#4D4D4D` / `#999999`; benchmarks may take `#CC79A7`).

## Anonymity

- No author names, organization names, project names, repository addresses, artifact links, acknowledgements or funding.
- The earlier collection of sources is "an earlier collection" assembled "in earlier phases of the project"; do not name
  who built it.
- Model identifiers may be stated (claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5); they do not identify authors.

## What the first draft's reviewers said (three simulated reviews; use them to decide emphasis, never mention them)

The first draft covered only the governance record (Parts A to H of the log). Three independent reviewers rejected it
(two scores of 3, one of 5 on a 10-point scale). Their points, in order of weight, and what this run does about each:

1. **No validation against human judgment; all coders are one model family.** Now partly addressed by the criterion
   check against published human coding (Part J) and by the bias analyses in Part K. State exactly what these show and
   do not show. The study's own human validation is still not done; keep saying so on the first page, in the method and
   in the limitations. Do not let the criterion check be read as validation of the 128-code matrix.
2. **No contribution a machine-learning reader can use; the link to alignment is argued, not shown.** All three asked for
   the same thing: measure how existing embodied-AI safety benchmarks cover the stated principles. Part I does this. It
   is now the paper's second headline result and must be in the title, the abstract, the first figure or table a reader
   sees, and the implications.
3. **Findings that follow from construction or topic.** (a) 28 principles were written for physical AI, so lower coverage
   of physical-AI sources by a general-AI list is partly mechanical; (b) physical-AI sources include weapons and vehicle
   documents, so more "use of force" and "licensing" is expected; (c) unions talking about workers is no finding. Part K
   has the analyses that answer (a) and (b): coverage and contrasts with the physical-AI-specific principles removed or
   merged, and contrasts by kind of machine and without military sources. Lead with the results that are *not* expected
   from topic: what physical-AI sources state **less** often (fairness, privacy, transparency, participation), reported
   with the granularity and machine-kind checks beside them, and the benchmark gaps. Report (c) only as the reviewers
   accepted it: as how rarely other voices state those principles.
4. **Labels behind the adjustment, the hardness figure and the conflict results had no reliability figure.** Part K
   (noise in covariate labels) and Part L (second-coder agreement on mode labels and on the classification of conflicts)
   address this. Report the agreement next to each result; where it is low, say so and soften the claim.
5. **Low agreement on principles central to the story** (physical safety near machines 0.50, protecting jobs 0.56,
   free, prior and informed consent 0.57). Do not use a low-agreement principle as a headline example without marking
   it; prefer family-level statements and principles with good agreement.
6. **The resource is withheld.** What is released now includes two per-item matrices that others can audit and reuse:
   the benchmark-by-principle matrix (202 public papers, with evidence quotes) and, if Part J says so, the codes for the
   public guideline set of the criterion check. Say exactly what is and is not released. The per-source governance
   matrix is still not released.
7. **Presentation.** (a) The abstract and the contribution list reported two different top-20 coverage figures (pooled
   list: 37.3% against 50.5%; general-AI list: 35.1% against 50.9%) and read as inconsistent. Use ONE list in the
   abstract, introduction and conclusion (the general-AI list is the one that matches the argument about canonical
   lists) and name the list every time a coverage number appears. (b) The main text was too dense with numbers and
   parenthetical caveats: fewer numbers per paragraph, tables and figures carry the rest. (c) The appendix reported a
   count discrepancy as unresolved; Part H of the log now resolves it (16,573 development statements come from 2,351
   sources = 2,157 main + 194 supplement); state the resolved figures. (d) The sentence that "the AI research assistant
   reviewed the draft into 128 principles" raised a question about who decided; describe the review step by what was
   done and recorded (Part K, item on the codebook's history, gives the facts), and say plainly that no human expert
   has reviewed the codebook line by line. (e) Do not rely on the reader opening the appendix for any headline claim.

## What the new analyses changed (binding; Parts K and L take precedence over Parts A to H)

- **Robust:** physical-AI sources state fairness, privacy, transparency and participation less often. These contrasts
  survive adjustment, removal of the 28 physical-AI-specific principles, removal of weapons and defense sources, and
  simulated noise in the covariates; fairness is lower for 12 of 13 kinds of machine; a second coder gives slightly
  larger contrasts; removing them would need the coder to miss about twice as many statements in physical-AI sources
  as in general-AI sources, and the second-coder comparison shows no such difference. Lead with these.
- **Not an embodiment effect:** the higher share of the peace, security and use-of-force family (adjusted odds ratio
  3.29) is carried by weapons and defense documents and reverses without them (0.68). Do not present it as what
  embodiment changes. It can be reported as a fact about the corpus's composition.
- **Depends on the codebook:** the higher share of the safety family (1.71) disappears when the safety principles
  written for physical AI are left out (0.95). Say that physical-AI sources ask for safety in machine-specific terms,
  not that they ask for safety more often.
- **Coverage gap:** always give the three figures together: 15.8 points with the full codebook, 8.6 points on the 100
  shared principles, none at the level of families.
- **Kinds of machine differ.** Care and companion robots express dignity and ethics more often than general-AI sources;
  privacy is not significantly lower for care, companion, surgical, service and household robots. General statements
  about "physical AI" fit robots, drones, vehicles and industrial machines best; say so.
- **Principle-level counts** use the threshold of at least 100 expressing sources (108 modeled; Part D). Do not use the
  earlier "101 of 124".
- **Hardness and conflicts (Part L):** report the second-coder agreement beside each figure. "Innovation gives way" rests
  on few settled conflicts and the third coder's estimate is lower with a wide interval; state it with its base.
- **Codebook history (Part K, A7):** the codebook was fixed before the closed pass began and all closed-pass readings
  carry one prompt hash; the review that took the draft from 118 to 128 principles was done by the AI research
  assistant in one step, recorded as code, without a separate rationale memo and without human expert review. Describe
  it in those terms.

- **Criterion check (Part J): what it found and how to report it (binding).** The unchanged closed pass was run on the
  96 of the 200 reference guidelines that could still be retrieved (all current live copies), and compared with the
  published human coding on 17 categories through the crosswalk (1,632 document-category cells).
  - Always report the result as a pair, never the favorable half alone: sensitivity 0.93 with specificity 0.57
    (kappa 0.47, 95% interval 0.43 to 0.51; AC1 0.45). The closed pass recovers almost every category the human coders
    recorded and marks considerably more than they did (10.9 against 7.1 categories per document). With emphasized
    codes only: sensitivity 0.63, specificity 0.88, kappa 0.52. The ordering of categories by prevalence agrees
    (Spearman 0.81).
  - On the same cells the two models agree with each other at kappa 0.86. Agreement between models is therefore much
    higher than agreement with the human coding. Say this plainly: it is the reason the paper's model-to-model
    agreement figures must be read as consistency, not accuracy.
  - What the surplus is cannot be settled here. The human coders recorded the principles a guideline lists or defends;
    the closed pass records any stated position. A third model (not a human) found a qualifying passage in 36 of 40
    sampled model-only cells and in 30 of 40 reference-only cells; that adjudicator was not calibrated. Report this as
    a description of the disagreements, with those limits, not as evidence that the closed pass is right.
  - What it supports: the closed pass rarely misses, at category level and on general-AI guidelines, what human coders
    recorded (fairness category sensitivity 0.99, privacy 0.97). Together with A4 and A5 this bears on the
    fairness and privacy contrasts only from the general-AI side; there is no human reference for physical-AI
    sources. Prevalence levels in the paper are for the unit "any stated position" and are probably higher than a
    human coder listing headline principles would give.
  - What it does not show: nothing about the 28 principles written for physical AI, nothing about the fine-grained
    128 codes, nothing about physical-AI sources. It is not a validation of the matrix. The study's own human
    validation is still not done. Only 96 of 200 documents were usable; the reference coding had a single final coder
    and reports no inter-coder agreement; the crosswalk was made by models.
  - Where it goes: one or two sentences in the method, one row group in the table of checks, one short paragraph in the
    reliability results (with the pair of numbers and the 0.86 against 0.47 comparison), one clause in the abstract,
    and the appendix section `app:criterion`.

- **Lexical check of the untested principles (Part I, last section; binding).** The seven "no benchmark under any
  coder" principles stay the reported count, with the check stated beside it in one sentence: a keyword search of the
  full texts, with all 271 matching text-principle pairs read by the largest model of the same family (not one of the
  two coders of all 202 papers, but the audit's third coder on a random 60 of them, so not independent of the audit), found no
  task, scenario or metric for six of the seven, and one borderline single item in one benchmark for the seventh
  (protect democracy and information integrity). Say that this is a lexical screen plus a model reading, not a human
  check, and that it misses tests worded without the listed terms (for emergency stop the terms matched 1 of the 4
  coded benchmarks). Do not write that the check "confirms" the gaps.

## Claims that must not be made (binding)

1. **No claim that the coding is correct.** The coders were language models of one family. Agreement between models,
   repeat-run agreement and verbatim quote checks establish consistency, not accuracy. The criterion check (Part J)
   compares the closed pass with one published human coding on a different, coarser codebook and on general-AI
   guidelines only: report it as that. The study's own validation against human coders is prepared (640 sampled
   positive codes and 120 sources for blind coding, two coders per item) and has NOT been done. Never write
   "validated", "accurate", "ground truth" or "gold" about the study's codes (the published human codes may be called
   "the published human coding" or "the reference coding", not "ground truth").
2. **No population claims.** The corpus is a collection from searches and crawls, not a probability sample. Write "of
   the sources in this corpus", never "of governments".
3. **Thin voices.** Labor, faith and Indigenous sources come almost entirely from a supplement collected on purpose.
   Always mark results that use the supplement.
4. **No causal language.** Associations with the topic of the source only.
5. **Stating is not doing.** Nothing here measures adoption, enforcement, compliance or the behavior of any AI system.
   The paper evaluates no model and no robot; it audits what benchmarks measure, not how systems score on them.
6. **Benchmark audit (Part I), binding reporting rules.** (a) Every statement that a principle or family has no or few
   benchmarks uses the any-coder rule; every statement that benchmarks concentrate on something uses the both-coders
   rule; give the other rule alongside. (b) Do not report the assurance family or the principle "lifecycle testing and
   monitoring" as measured by benchmarks: one coder assigned it to 54 benchmarks against an explicit instruction and
   the other two coders to none; mention it only as a coder artifact. (c) "Measured" means a benchmark has some task,
   scenario or metric for the principle, not that it measures it well, at scale or outside simulation. (d) The audit
   covers arXiv, English titles and abstracts, and papers that describe themselves with the search terms; screening and
   coding were by models of one family; 61% of the benchmarks are from 2026. (e) The principle definitions were written
   for governance documents; reading them as properties of a system is a judgment, and the behavioral-testability
   classes are model judgments. (f) Gaps are reported for behaviorally testable principles; never fault benchmarks for
   not measuring institutional principles (a treaty, a licensing regime).
7. **Types are regions of a continuum**, not camps.
8. **No released-dataset claim for the governance matrix.** See point 6 of the reviewers' list for what is released.
9. **No new experiments, baselines or comparisons** beyond the log. Do not compare numerically with earlier syntheses
   beyond what Part J reports.
10. **Simulated review scores are never reported in the paper.**
11. Keep every hedge the log attaches to a number.

## Statement on the use of large language models (facts to state)

- Language models did the reading and coding of every source and every benchmark paper (the method section gives
  models and settings).
- An AI research assistant (a language-model agent working at the direction of the project lead) wrote and ran the
  analysis code, supervised the model readings, reviewed the codebook and drafted text.
- The manuscript was drafted and edited with language-model assistance; the authors are responsible for its content.

## Positioning and page budget

- The hook: before one can align, specify or evaluate a robot one needs to know what it is asked to value, and whether
  anything tests for it. The paper measures both with one codebook.
- Headline results, in this order: (1) what the target for physical AI lacks and adds relative to the general-AI
  one, reported together with the checks that separate embodiment from codebook design and from weapons documents
  (Parts D and K), including the two contrasts that did not survive; (2) benchmarks measure a narrow part of what is asked:
  concentration on a few safety principles, and behaviorally testable principles that are stated often and have no or
  almost no benchmark (Part I); (3) a pooled target mostly encodes two voices; (4) the target is soft and contested.
  Results (3) and (4) get less space than in the first draft: roughly half a page each, one figure between them at
  most, details in the appendix.
- Suggested main-text budget (9 pages): introduction 1.1; related work 0.6; data and method 1.6 (governance pipeline,
  benchmark audit, checks on the coding in one compact table that includes the criterion check); results 4.2 (shift
  with embodiment 1.2; what benchmarks measure 1.3; whose values 0.7; soft and contested 0.5; reliability and
  robustness 0.5); implications 0.5; limitations 0.5; conclusion 0.2. At most five figures and three tables in the main
  text.
- Do not present the paper as a policy report. Regions, kinds of machine, sectors, instruments, harms and document
  types are supporting material in the appendix, except where Part K uses kinds of machine to answer the topic
  confound.

## Provided figures (from the first run; drawn from the log, already checked)

All are in `figures/` with captions in `captions.json`. Reuse them as they are unless a result they show has changed;
plan new figures only for the new parts (I, J, K, L). `fig_pipeline.png` shows only the governance pipeline: either
redraw it to include the benchmark audit and the criterion check (its plotting code is in
`/home/user/embodied-ai-governance/values_study/iclr/run_po1/plots/fig_pipeline/plot.py`) or move it to the appendix.

- `fig_embodiment_families.png`: family-level odds ratios, physical-AI against general-AI sources, unadjusted and
  adjusted. It does not show the Part K checks. Prefer a NEW main-text figure that shows, for each family, the adjusted
  odds ratio (i) as estimated, (ii) with the physical-AI-specific principles left out of the family, (iii) without
  weapons and defense sources (all three are in Part K); move the old figure to the appendix.
- `fig_coverage_by_voice.png`: coverage of each group's expressions by the pooled top-20 and top-10/30. Main text or
  appendix.
- `fig_force_and_tensions.png`: hardness by voice; how sources settle named conflicts. Main text (possibly reduced) or
  appendix.
- `fig_principle_contrasts.png`, `fig_voice_balanced_ranks.png`: appendix. (`fig_principle_contrasts.png` shows
  prevalences and unadjusted tests; if its caption is edited, do not attach adjusted results to principles expressed by
  fewer than 100 sources.)
- `fig_matrix.png`: the document-by-principle matrix itself; tall; appendix (cannot be redrawn from the log).
