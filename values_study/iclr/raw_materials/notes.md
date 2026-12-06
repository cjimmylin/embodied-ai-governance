# Notes for every agent: venue, positioning, rules

## Venue and format

- ICLR, double-blind. Main text at most **9 pages** (the limit in recent ICLR calls at submission; references, the
  ethics statement, the reproducibility statement and appendices do not count). Use the appendix generously: reviewers
  of this kind of paper reward a complete record. The appendix should carry the codebook (all 128 principles by family),
  the full agreement tables, the robustness tables, the composition of the corpus, the validation plan and the complete
  tables behind every main-text figure.
- Required end matter, before the references: an **Ethics statement**, a **Reproducibility statement**, and a short
  statement on the **use of large language models** (see below).
- Terminology. The study's term is "physical AI": machines that sense and act in the physical world (robots, automated
  vehicles, drones and other unmanned aircraft, autonomous vessels, autonomous weapons, exoskeletons). Define it once,
  say that it is what the machine-learning literature calls embodied AI when deployed, and then use "physical AI"
  throughout. "General-AI sources" are sources about AI that are not about physical AI. A "voice" is the kind of
  organization that issued a source. A "principle" is one of the 128 codes; a "family" one of the 16 groups of codes.
  American spelling.
- Audience. Machine-learning researchers. Write results as findings with their numbers in tables and figures; do not
  string many numbers through a sentence. Explain each governance term in a clause. No policy recommendations addressed
  to governments; implications are for people who build, specify and evaluate embodied systems.
- Figures: text inside figures at least 8 pt at printed size; one message per figure; colour-blind-safe palette, the
  same colour for the same thing in every figure (physical AI one colour, general AI another).

## Anonymity

- No author names, organization names, project names, repository addresses, artifact links, acknowledgements or funding.
- The earlier collection of sources is "an earlier collection" assembled "in earlier phases of the project"; do not name
  who built it. Refer to the long report as "a longer technical report" only if needed, without a link.
- Model identifiers may be stated (claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5); they do not identify authors.

## Claims that must not be made (binding)

1. **No claim that the coding is correct.** The coders were language models of one family. Agreement between models,
   repeat-run agreement and verbatim quote checks establish consistency, not accuracy. Validation against human coders is
   prepared (a kit with 640 sampled positive codes and 120 sources for blind coding, two coders per item) and has NOT
   been done. Say this in the abstract or the first page, in the method, and in the limitations. Never write
   "validated", "accurate", "ground truth" or "gold" about the codes.
2. **No population claims.** The corpus is a collection from searches and crawls, not a probability sample. Write "of
   the sources in this corpus", never "of governments" or "of the world's governance documents".
3. **Thin voices.** Labor, faith and Indigenous sources come almost entirely from a supplement collected on purpose.
   Their rows describe those documents. Finding that unions speak about workers is not a discovery; the informative
   result is how rarely the same principles appear elsewhere. Always mark results that use the supplement.
4. **No causal language.** "Physical-AI sources express X less often" is an association with the topic of the source,
   adjusted or not. Do not write that embodiment "causes", "leads to" or "drives" anything.
5. **Stating is not doing.** Nothing here measures adoption, enforcement, compliance or the behaviour of any AI system.
   The paper evaluates no model and no robot.
6. **Types are regions of a continuum**, not camps (silhouettes are low).
7. **No released dataset claim.** The codebook, the coding instructions and schemas, the code and all aggregate tables
   are released. The per-source matrix and the list of sources are not, because they reproduce an earlier collection's
   source list and passages of copyrighted text. Do not call the matrix a released dataset or benchmark. In the
   reproducibility statement say exactly what is and is not released.
8. **No new experiments, baselines or comparisons** beyond the log. Do not compare numerically with earlier syntheses
   (their counts may be cited as described in their abstracts, but no claim that this corpus "confirms" or "refutes"
   them beyond what the log states).
9. **Simulated review scores are never reported in the paper.**
10. Keep every hedge the log attaches to a number (for example: stance is the weakest field; industry sources are mostly
    one kind of document from one country; the year is known for 79% of sources; trends describe this corpus).

## Statement on the use of large language models (facts to state)

- Language models did the reading and coding of every source (the method section gives models and settings).
- An AI research assistant (a language-model agent working at the direction of the project lead) wrote and ran the
  analysis code, supervised the model readings, reviewed the codebook and drafted text.
- The manuscript was drafted and edited with language-model assistance; the authors are responsible for its content.

## Positioning (how to argue the contribution to this venue)

- The hook is the **alignment target for embodied systems**: before one can align, specify or evaluate a robot one needs
  to know what it is asked to value, by whom, how firmly, and what gives way in a conflict. This paper measures that
  record at a scale and with a breakdown that earlier hand-coded syntheses of AI-ethics guidelines could not.
- Lead with the three findings an ML reader can use: (1) the target shifts with embodiment and the shift survives
  adjustment; (2) a pooled target mostly encodes two voices, and a short list covers much less of what thin voices ask;
  (3) the target is soft and contested, with no priority ordering supplied.
- Present the pipeline as a reusable, auditable measurement method, with its reliability audit as the experiment that
  supports it; be exact about what the audit does and does not show.
- Do not present the paper as a policy report. Sections on regions, kinds of machine, sectors, instruments, harms and
  the document types are supporting material: one short paragraph or a pointer to the appendix each.

## Provided figure

- `figures/fig_matrix.png`: the document-by-principle matrix itself (closed layer; rows are normative sources grouped
  into physical-AI sources, general-AI sources and the thin-voice supplement and ordered by voice; columns are the 128
  principles grouped into the 16 families; light blue present, dark blue emphasized). It is tall (portrait). It is the
  one figure that cannot be redrawn from the log, because it needs per-source data. Use it in the main text only if it
  fits at a legible size; otherwise as a full-page appendix figure.
