# Number check of draft_v0 (independent reader; findings to be verified before use)

## Fact-check of draft_v0.tex main text (title through the "Use of Large Language Models" statement) against experimental_log.md and the annex

**Conclusion:** The draft holds up well. I found no number that the log contradicts. One factual claim is wrong: a family-kappa ranking in 4.5. A further 16 items are imprecise wording or minor breaks of the notes.md reporting rules. Table 1 matches the log in every cell. So do the abstract numbers, the 4.1 to 4.5 figures, the Limitations numbers and the four figures, except one label in Figure 1.

**Totals.** I checked about 445 text items: every number and factual claim in the abstract, introduction, Related Work claims about our study, method, Table 1, results, implications, limitations, conclusion, the three statements and the four captions. I also compared the plotted values in all four images with the log: 29 rows in fig 2, 48 markers in fig 3 and 18 rows in fig 4.
- ok: about 428
- wrong: 1
- unsupported: 0
- imprecise: 9
- rule: 7 (most are minor; one is borderline)

### Items that are not ok

1. **4.5 Reliability, "In the benchmark coding, human control (0.567) and transparency (0.477) agree least among families". Class: wrong.**
   - Log, Part I §9c, per-family binary kappa Sonnet–Haiku: F09 care 0.459 and F13 environment 0.330 are lower. F04, F08, F12, F14 and F16 are about 0 (F16 is -0.003 because of the P122 artifact).
   - Suggested fix: "...human control (0.567) and transparency (0.477) agree least among the families that each coder codes at least ten times" (counts: F03 21/14, F05 13/20). Alternatively name care (0.459) and environment (0.330) as well.

2. **Figure 1 image, gray band: "Criterion check: published human coding of 200 guidelines". Class: imprecise.**
   - Part J: "96 of the 200 reference documents could be retrieved and used."
   - Suggested fix: "of 96 of 200 guidelines".

3. **3.1, "we read the 9,479 with text". Class: imprecise.**
   - Part A §3.1: "Of the 9,492 sources with text, 9,479 were read; the other 13 held too little text to read."
   - Suggested fix: "we read the 9,479 with enough text to read".

4. **3.2, "(ten principles added, one split, definitions sharpened)". Class: imprecise (minor).**
   - Part K A7: the split ("no machine decision to kill") is one of the ten additions. Gender equality and ethics built into machine behavior were also "taken out of" neighboring principles. One principle was renamed and its scope changed from physical-AI-specific to both.
   - Suggested fix: "ten principles added (one of them split out of meaningful human control over force), one renamed and rescoped, definitions sharpened".

5. **4.1, "state these four families less often than general-AI sources under every check". Class: imprecise.**
   - Part K A2, kinds of machine: transparency is not lower for road vehicles (0.81, q=0.13) or surgical robots (0.96). Participation is not significantly lower for care (1.25), companion (0.67), surgical (0.78) or service robots (0.72).
   - A4 (the second coder) reports contrasts for fairness and privacy only.
   - Suggested fix: "under each of the three estimates in Fig. 3 and under simulated covariate noise".

6. **Conclusion, "less often under every check". Class: imprecise.** Same issue and fix as item 5.

7. **4.2, "Fairness, privacy, transparency and human control are each measured by 8 to 10 benchmarks (13 to 25 under any coder)". Class: rule (notes, Claims rule 6a: a "few benchmarks" statement must use the any-coder rule).**
   - Log, "Coverage under three rules", families: both coders 8/10/8/8; any coder 13/16/25/21.
   - Suggested fix: "...by 13 to 25 benchmarks under any coder (8 to 10 under both)".

8. **4.2, "Of the 28 principles specific to physical AI, 13 have no benchmark under any coder, 3 of the 16 testable ones among them". Class: rule 6a (minor; the other rule is not given alongside).**
   - Log, "Principles with no benchmark, by set and rule": both coders 15 and 3.
   - Suggested fix: add "(15 and 3 under the both-coders rule)".

9. **4.2 "two principles carry half of them", and Implications "two safety principles carry half of what benchmarks measure". Class: rule 6a (minor; no other rule alongside).**
   - Annex §5 (strict): "Number of principles accounting for half of all codes: 2".
   - Log §5 (Sonnet): "Number of principles accounting for half of all codes: 4".
   - Suggested fix: add "(four under the mid-sized model's codes)" in 4.2.

10. **Abstract, "7 have no benchmark under any coder ... 81.1% of the codes both coders assign fall in the safety family". Class: rule 6a (minor; no other rule alongside).**
    - The log gives 9 under the both-coders rule and 67.2% under the any-coder rule.
    - Suggested fix: "(9 when both coders must agree)" and "(67.2% if any coder counts)", or accept this for abstract length.

11. **Conclusion, "(81.1% of both-coder codes), and 7 of 29 ... under any coder". Class: rule 6a (minor).** Same issue and fix as item 10.

12. **4.2, "with all 271 matching text-principle pairs read ... found no task ... for six of the seven". Class: imprecise (minor).**
    - Part I, lexical check: the 271 pairs cover all 14 principles. For the six it is "74 text-principle pairs read, 10 mentions, 64 unrelated", plus 9 pairs for protecting democracy.
    - The draft copies the notes' wording, so this is optional.
    - Suggested fix: "all 271 matching pairs for the 14 principles with no or one to four benchmarks".

13. **Implications, "a ranked list of missing tests: human control over the use of force, taking back control, an emergency stop, disclosure ..., a human alternative, accessible vehicles". Class: imprecise.**
    - By demand: MHC 11.0%, take back control 10.7%, e-stop 9.9%, disclosure 5.0%, accessible AV 2.6%, human alternative 1.7%. So the last two are out of order.
    - The list also omits no machine decision to kill (5.0%) and protecting democracy (4.7%).
    - Suggested fix: reorder, or drop "ranked".

14. **Limitations, "All reading, coding, screening and labeling was done by language models of one family". Class: imprecise.**
    - Part A §3.1: the two earlier relevance screens used "a general-purpose language model" and "a different model". Nothing says they are of the same family.
    - Suggested fix: "All reading, coding and labeling in this study, and the screening of benchmarks, was done by language models of one family".

15. **Reproducibility statement: the released and not-released lists are incomplete. Class: imprecise.**
    - Part F also releases "the term lists of the lexical check of the untested principles, its count table and its readings". The draft omits this.
    - Evidence quotes are capped at 300 characters.
    - Part F does not release, for the criterion check, "the retrieved texts, the model outputs and the per-cell table". The draft names only the per-cell table.
    - Suggested fix: add the lexical-check items; add "retrieved texts and model outputs" for the criterion check; optionally add "(at most 300 characters)".

16. **Conclusion, "has not been validated against the study's own human coders". Class: rule (borderline).**
    - Claims rule 1 says never write "validated" about the study's codes. Here it is negated, so it may be acceptable.
    - Suggested fix: "has not yet been checked against human coders; that validation is prepared, not done".

17. **4.2 and Implications use "accessible automated vehicles" as a headline untested principle without its agreement. Class: rule (soft; rule 11 and the A.9.5 hedge).**
    - Part B A.9.5: "accessible automated vehicles 0.39", the lowest of all; "Results on them should be reported with their agreement."
    - "religious ministry stays human" could not be assessed for reliability.
    - Suggested fix: mark the kappa, or drop it from the Implications list.

**Not counted as errors, but worth a look:**
- Fig 4 plots the pooled list: physical 37.3% against general 50.5%. The text's headline uses the general-AI list: 35.1% against 50.9%. Both are named correctly, but this is the pairing that notes 7(a) says reviewers found confusing.
- "15.8" appears as both the hardness percentage and the coverage gap in points. Both are correct.
- Intro "128 principles ... were induced": four of the ten additions made in the review have no cluster behind them. The method section states this.

### Ten most load-bearing claims, with the passages to re-verify

1. **7 of 29 testable principles have no benchmark under any coder (9 under both coders).**
   - Part I, "Principles with no benchmark, by set and rule": "Behaviorally testable, strict ... | 29 | 8 | 9 | 7".
   - Same part, the seven listed under "...no benchmark under the any-coder rule (7)".
2. **81.1% of both-coder codes fall in the safety family.**
   - Part I, "Concentration under each rule": "both sonnet and haiku | 491 | 398 | 81.1%"; "any coder | 865 | 581 | 67.2%".
3. **Fairness and privacy adjusted odds ratios are 0.27.**
   - Part D A: "Fairness ... 28.0% | 50.3% | ... | 0.27 (0.23 to 0.32) | 8.1e-45"; "Privacy ... 29.3% | 49.8% | ... | 0.27 (0.23 to 0.33)".
4. **The contrasts hold without the specific principles and without weapons sources.**
   - Part K A1: "Fairness ... 0.25 (0.21 to 0.30)"; "Privacy ... 0.23 (0.20 to 0.28)".
   - Part K A2 (i): "Fairness ... 0.30 (0.24 to 0.36)"; "Privacy ... 0.33 (0.27 to 0.40)".
5. **The use-of-force contrast reverses without weapons and defense sources.**
   - Part K A2: "The peace, security and use-of-force contrast reverses (3.29 to 0.68, q = 0.03)"; kept 1,499 physical and 3,108 general sources.
6. **The safety contrast disappears without the specific principles.**
   - Part K A1: "It removes the safety contrast (1.71 to 0.95, q = 0.55)".
7. **Coverage by the general-AI top-20 list.**
   - Part K A1 table: (a) "general-AI top 20 | ... 35.1% | ... 50.9% | 15.8"; (b) "43.2% | ... 51.8% | 8.6"; (d) "general-AI top 5 | ... 44.6% | ... 44.7% | 0.0".
8. **Criterion check.**
   - Part J, Primary result: "Sensitivity | 0.933"; "Specificity | 0.573"; "Cohen's kappa | 0.471 (0.427–0.514)".
   - Part J, Model-to-model: "kappa 0.858 (0.829–0.885)".
   - Part J: "reference lists 7.1 ... closed pass implies 10.9".
9. **Fairness is lower for 12 of 13 kinds of machine.**
   - Part K A2: "Fairness is lower (q < 0.05) for 12 of the 13 kinds of machine. The exception is surgical robots (OR 0.64, q = 0.082)".
   - Same: "Care robots (2.42) and companion robots (3.45)".
10. **Differential error and hardness under a second coder.**
    - Part K A4: "ratios of ratios are 1.08 (0.87 to 1.30) for fairness and 1.07 (0.91 to 1.26)".
    - Part K A5: "s_phys would be 0.43 against s_gen 0.80 for fairness".
    - Part L: "Sonnet gives a hardness of 17.0% overall (original 15.8%), 23.6% ... (21.2%) and 12.3% ... (11.8%) ... 11.3 points, interval 8.3 to 14.7".

Also worth re-verifying: Part K A7, "All 10,692 second-pass reading files ... carry prompt hash 56b4cf229bf8".

### Inconsistencies inside the log
- **Excerpt share:** 10.4% (Part A §3.3 and Part B A.4/A.10) against 8.8% (Part E, no denominator given). Resolved in Part H: 9,479 sources read against the 6,765 analysis set. The draft uses 8.8% correctly.
- **Development set:** Part A §3.4 and A.6.1 say the 2,351 sources are "plus 201 supplement documents". Part H corrects this to 2,157 main plus 194 supplement. The draft uses the corrected figures.
- **Organizations:** the main set has 3,815 organizations, the normative set 3,108. Part H Table 15 labels 3,108 "Organizations in the main set". Part H acknowledges the mislabel. The general-AI count without defense sources is also 3,108 (Part K A2), which is a coincidence.
- **Small prevalence differences:** Part I family table gives the accountability general share as 39.6% and environment as 22.9%. Parts D and K give 39.7% and 22.8%. The Part I header says it reads a different prevalence folder.
- **Rounding only:** Part C gives hardness 16% (Part L: 15.8%) and innovation gives way 75% (Part L: 74.8%).
- **Unexplained count:** Part A.10 #17 says "Voice for supplement documents: 261 documents". Elsewhere the log gives 265, 257 or 252, and nothing explains 261.
- **Codebook scope change:** Part K A7 records that the review changed one principle's scope (safety before deployment, from physical-AI-specific to both) and that `methods.md` does not mention it. The count of 28 specific principles holds only because "no machine decision to kill" was added as specific.

### Files
- Draft: /home/user/embodied-ai-governance/values_study/iclr/run_po2/latex/draft_v0.tex
- Log: /home/user/embodied-ai-governance/values_study/iclr/run_po2/raw_materials/experimental_log.md
- Annex: /home/user/embodied-ai-governance/values_study/iclr/run_po2/raw_materials/experimental_log_annex.md
- Rules: /home/user/embodied-ai-governance/values_study/iclr/run_po2/raw_materials/notes.md
- Figures: /home/user/embodied-ai-governance/values_study/iclr/run_po2/latex/figures/ (the four PNGs checked)
