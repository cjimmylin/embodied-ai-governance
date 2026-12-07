# Independent number and claim check of refined_v1 (by a separate agent; findings verified by the orchestrator before use)

## Fact-check of refined_v1.tex (main text, statements, the two script tables, Figures 1–2) against experimental_log.md, its annex and notes.md

**Conclusion.** I checked about 370 numbers and cells: running text, abstract, statements, captions, the 98 cells of `main_untested.tex` and `main_contrasts.tex`, and every number printed in Figures 1 and 2. All of them match the record. No number in the two script tables or in either figure is wrong. The problems are wording claims that go beyond the record, one misdirected cross-reference, and a few breaches of the binding rules. The most serious are items 1–4. I modified no files.

### A. Problems, ordered by weight

**1. WRONG / RULE – force described as absent from the whole public record.**
- Implications (l.428): "the public record holds no evaluations of that kind".
- Conclusion (l.462): "force is absent from public evaluations".
- What the record says (Part I, F2): "it contains essentially no military benchmarks, so the zero is an absence of evaluations of that kind on arXiv … Evaluations of weapons systems may exist and not be public". The set also contains REBAR, "with defense scenarios for uncrewed aircraft", coded for humanitarian law.
- The notes (reporting rules, case b) require "no public benchmark of this kind in the set". The audit covers arXiv only, not the public record, and one defense benchmark is present. The abstract and §4.1(b) word this correctly.

**2. IMPRECISE (misleading evidence) – "Measured is also not the same as central. Among the 29 testable principles, 14 are central to no benchmark under any coder" (§4.1, l.249–250).**
- The record (F3) lists the 14: 7 of them have no benchmark at all (P041, P048, P027, P073, P074, P088, P099).
- So only 7 are measured but never central (P001, P010, P016, P026, P068, P071, P077), and five of those have at most 4 benchmarks.
- The 14 therefore overstates the measured-versus-central gap. The introduction's "many principles counted as measured are central to no benchmark" (l.79–80) has the same problem; F3 says "Several principles that count as measured are … measured only in passing".
- Related RULE: the notes say to "Give both [measured and central] for the concentration result". The 81.1% concentration figure is given for measured codes only. F3 has central counts (P011 194 against 137, P014 113 against 46) that the main text does not use.

**3. IMPRECISE / stronger than the record – contribution 2 (l.101–102): "checks that separate embodiment from codebook design, weapons documents, document form, length and over-marking".**
- G5 shows over-marking is not separated: "No human-coded data in this study can exclude a difference of this size … The only direct evidence is between models."
- The paper's own §4.4 and Limitations say so. The contribution list claims more.

**4. UNSUPPORTED – contribution 3 (l.104): "agreement on every label behind a result".**
- The record has no agreement figure for the benchmark screening tags (domain, system type, setting). The scope column of Table 1 rests on those tags. F2 reports only that "widening to either model's tag changes the denominators by 1 to 8".
- The scope rules themselves are analyst choices.
- The "central" (code 2) level has no separate agreement figure; the closest is the 3-level benchmark kappa of 0.643.

**5. IMPRECISE – how the codebook was made (intro l.72–74; Fig. 1 caption "the principles come from the open pass"; Related Work "induced from thousands of sources").**
- The text says the pipeline "read 6,765 … sources and induced 128 principles … from their statements".
- Record: clustering used 16,573 statements from 2,351 sources (2,157 main plus 194 supplement; Part A 3.4 and Part K A7). The largest model reduced them to 118 principles. Ten more were added in the review, and "Four cite no cluster" (A7).
- §3.2 describes this correctly. The introduction and the Fig. 1 caption overstate it.

**6. IMPRECISE – §3.2 (l.191): "ten principles were added, one of them split out of an existing one".**
- This follows notes correction 3. But Part K A7, which takes precedence, also records "Gender equality was taken out of non-discrimination … and ethics built into machine behavior out of 'responsible and ethical AI'".
- So three additions were carved out of existing principles. The appendix (`app:induction`) says three, so the main text and the appendix disagree.

**7. IMPRECISE – the earlier relevance filters (§3.1, l.171–172): "judged whether each page was the full document".**
- Part A 3.1: each screen asked two questions, "is the page the document the collection lists … and does it hold the whole document rather than a summary or abstract". The screens also labeled each passing source as governance or not, AI or not, and physical-AI centrality.
- The sentence keeps only the second question. "Run with other language models" is supported (G6: "two earlier filters run with other models").

**8. IMPRECISE – §4.1 (l.254): "6.4% are set in the real world".**
- Record (Part I §1, setting): real_world 13 (6.4%) but "both" 38 (18.8%). So 25.2% of benchmarks include real-world testing.
- The sentence should say "real world only", parallel to "simulation only".

**9. IMPRECISE – §4.2 (l.340–341): "What physical-AI sources add is machine-specific: operation within defined conditions, physical safety near machines, authorization and licensing".**
- In the codebook, authorization, licensing and registration has scope "both", not physical-AI-specific (Part I, BROAD table, P119).
- Part C 4.2 lists it "among principles that could apply to any AI system".

**10. IMPRECISE (no measured basis) – §4.3 (l.361): "Hardness follows document form".**
- The record has hardness by voice (Table 11c; "Hardness follows the power to legislate", Part C 4.9) and by family (Table 11d). It has no hardness-by-form result.
- "Depends on document form" appears only as a caveat (Part A 3.8). The evidence that follows in the sentence, and the cited figure, are by voice.

**11. Cross-reference mismatch – voices paragraph (l.355–357).**
- "thin voices supply 55% … collective bargaining … (\cref{fig:coverage_by_voice,fig:voice_balanced_ranks})".
- `fig:coverage_by_voice` (appendix l.558–563) shows coverage by a pooled list. It does not contain the 55% figure, which is in appendix §"Diversity and voice removal" / `tab:removal`.
- The 0.92 correlation is in `fig:voice_balanced_ranks`, so that half of the reference is fine.

**12. RULE – main claims resting only on appendix items.**
- Notes: "Every main claim rests on a main-text figure or table."
- The voices results (55%, 0.92) cite only appendix figures. So do kinds of machine (`fig:machine_kinds`) and the conflict and hardness-by-voice statements (`fig:force_and_tensions`; hardness also appears in Table 3).

**13. RULE (writing rule "No sentence carries more than three numbers") – two sentences.**
- §4.3 l.359–361: 15.8%, 21.2%, 11.8% and κ 0.87 in one sentence.
- Limitations l.448–449: 12, 9, three, 60,000 in one sentence.
- Borderline: l.200, "December 2026 … 4,259 … since 2022".

**14. IMPRECISE – "thin voices" is used without definition (§3.2 l.188; §4.3 l.355).**
- The Terms paragraph defines "voice" but not "thin voice".
- The 55% base, "thin voices", also includes main-corpus civil society and others: Part C 4.8 says "Thin voices together are 6.0% of the sources used for voice comparisons", which is more than labor + faith + Indigenous.

**15. Minor IMPRECISE items.**
- (a) §4.1 l.284: accessible automated vehicles agreement "the lowest of all principles (κ 0.39)". It is the lowest of the 126 principles assessed in the small/mid-sized pair; two principles were not assessed (A.9.5).
- (b) Table 2, row "Benchmark coding … lower outside the safety family", and §4.4. This holds for the small/mid-sized pair only. Against the largest model, fairness (0.854 / 0.922) and transparency (0.907) exceed safety (0.728 / 0.869) (Part I 9c).
- (c) §4.1 l.305–306: "the keyword search found no test beyond the window". The record (F5) scopes this to "no test of the 14 principles".
- (d) Terms: "A general-AI source is a source about AI that is not about physical AI". Per Part A 3.1, 1,263 of the 3,637 mention physical AI in passing; the label means "not rated central or relevant".
- (e) Table 1, row "Human makes the final decision": scope is printed "HRI, care". The F2 rule is "human-robot interaction, healthcare or military"; the count of 22 is the same.
- (f) Intro l.85–86: the second search, keyword reading and stricter label "leave this picture in place". F4 says "the count depends on the set": 7 zeros become 2 under the unanimous label. The lexical check also found one borderline item for democracy (F-lexical: "If that item is counted … six, not seven").

**16. RULE (minor) – Part E limitations not carried in the main Limitations section.**
- Part E says all limitations "must be carried into the paper". The main section omits: the supplement's circularity ("a document was sought because of who issued it"); "Physical AI is a moving target"; the industry voice being "dominated by one kind of document"; and "A year is known for 79% of sources".
- Most of these appear in the appendix. If the appendix counts as "the paper", this is satisfied.

### B. Internal-consistency points a reviewer may notice
- Codebook review: "one split" in §3.2 against three carved out in `app:induction` (item 6).
- The figure for 14 principles central to none is used as evidence that measured ≠ central, although half of them are unmeasured (item 2).
- The abstract and §4.1(b) frame force correctly ("in the set", "may exist and not be public"). The Implications and Conclusion generalize to "the public record" and "public evaluations" (item 1).
- §4.1 says only "one driving or aerial benchmark" tests take-back control, while Table 1 shows 2/2 overall. This is consistent (1 of 64 in scope), but the two numbers sit close together.
- Table 2 gives "balanced or conditional 62.7% vs 63%". 62.7% is both the mid-sized model's weighted estimate and the original coder's full-population value (Part L); the text uses 63%. Not wrong, but ambiguous about which coder is which.

### C. Checked and correct (summary of the evidence)

**Corpus and coding.** 24,032; 9,577; 9,492 / 9,479; 6,765; 3,128 / 3,637; 2,692 / 2,299; labor and faith 1 each; 252; 5,279 = 2,018 + 3,261; 41,225; 95.9%; 2,351 sources; 118 → 128; 16 families; 28 specific; prompt hashes `416f6aa75cb7` and `56b4cf229bf8`. Sources: Part A, B, K A7.

**Benchmark audit.** 4,259; κ 0.817; 199 + 3 = 202; 61% from 2026; random 60; 60,000 characters; Fleiss' κ 0.740; 29 and 19; 7 + 7; 81.1% (398 of 491); about half (256 of 491 = 52.1%); 35.5% (307 of 865, computed from the any-coder counts); 67.2%; Spearman 0.54 / 0.53; at most 25 for fairness / privacy / transparency / human control (13 / 16 / 25 / 21 under any coder); 54; 66.3%; 46 against 2; 144; 1,521; 3 new benchmarks; 271 pairs; 1 of 4; 111; 15.6%; 62 and 22; no zero depends on the largest model; 9 of 12 known benchmarks. Sources: Part I, F1–F6.

**Table 1.** All 14 rows checked (demand, any/both, central, scope, in-scope measured, daggers) against Part I "All behaviorally testable (strict)", F2, F3 and F4.

**Table 3.** All 56 cells checked against Part D, K A1/A2, G2, G3 and G4.

**Table 2 and the reliability text.** 96.8%, κ 0.79, 0.77, 0.82, 0.87; criterion figures 0.93 / 0.57, 0.47 (0.43–0.51), 0.63 / 0.88, 0.86, 0.99 / 0.97, 1,632 cells; 22.3 / 20.5; 5.6 / 7.3; 90–92% and κ 0.79–0.84; benchmark κ 0.721 / 0.711 / 0.834; 0.87 / 0.89; hardness 17.0 against 15.8; 0.82–0.86; 92.4 / 89.1 / 93.9; at most about 10%; 640 / 120. Sources: Part B, J, L, M, K A3.

**Voices, hardness and conflicts.** 2,497 / 1,149 of 5,279; 55% on base 5,529; 0.92; 15.8 / 21.2 / 11.8; 63%; 436. Sources: Part C 4.8 / 4.9, D-C, G7, L.

**Limitations.** 38%; 8.8% (Part E; the appendix explains the 10.4% / 8.8% bases).

**Reproducibility, Ethics and Use-of-LLM statements.** These match Part F, Part A 3.10 and the notes' LLM facts.

**Figures.** Figure 1: all seven numbers. Figure 2: all 29 rows (sort order by demand, the any/both ranges, the none / 1–4 bands) and the inset text "81.1% of the 491 … 2 principles carry half".

**Appendix labels.** Every label the main text cites exists. All except item 11 contain what the main text says they contain.

### Files
- /home/user/embodied-ai-governance/values_study/iclr/run_po2/latex/refined_v1.tex
- /home/user/embodied-ai-governance/values_study/iclr/run_po2/latex/appendix_v1.tex
- /home/user/embodied-ai-governance/values_study/iclr/run_po2/latex/tables/main_untested.tex
- /home/user/embodied-ai-governance/values_study/iclr/run_po2/latex/tables/main_contrasts.tex
- /home/user/embodied-ai-governance/values_study/iclr/run_po2/latex/figures/fig_pipeline_two_measurements.png
- /home/user/embodied-ai-governance/values_study/iclr/run_po2/latex/figures/fig_demand_vs_measurement.png
- /home/user/embodied-ai-governance/values_study/iclr/run_po2/raw_materials/experimental_log.md
- /home/user/embodied-ai-governance/values_study/iclr/run_po2/raw_materials/experimental_log_annex.md
- /home/user/embodied-ai-governance/values_study/iclr/run_po2/raw_materials/notes.md
