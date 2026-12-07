# Number check of refined_v4.tex (main text, statements, captions, generated inputs, two image figures, new appendix sections)

## Conclusion

The arithmetic of v4 is sound. I recounted every cell of `main_safeguards.tex` and `main_matched.tex` from `safeguard_code_kinds.csv`, `benchmark_principle_codes.csv`, `included.csv` and the H4 CSVs, and all of them match. Every number and circle in `fig_pilot.png` (135 cells) matches a recount from `episodes.csv`, `episodes_stage2.csv` and `episodes_stage3.csv`. The labels of `fig_binding_vs_central.png` I spot-checked also match `G8_testable_demand_by_base.csv`. The new appendix tables (matched groups, tests and correlations; outside query; suites; Part A and Part B; pilot statistics; stage-3 classes, controls and mapping uses) agree with the data files. So do the pilot statements in the text: 178 / 116 / 139 / 174 of 180, the intervals, p = 0.031, 229 of 360, the repeat agreement, 98.3% and 92.2%. Every `\cref`/`\ref` in the main text, the new sections and the map resolves to an existing label, and the PDF has no "??".

The remaining problems are claims that say more than the counts, plus a few pointers and release statements that do not match the record.
- **"Most codes score performance under varied conditions."** This claim appears in the abstract, the introduction, Section 4.2 and the Conclusion. The data do not support it: 33 of the 90 codes are performance-only under both models, 44 under the mid-sized model and 39 under the largest. Most codes are not scored responses (65 of 90), but performance-only is the largest class, not a majority. The notes use the same wording, but the data do not.
- **"Scored responses are mostly or mainly for planners."** Planners account for 10 of the 20 benchmarks and 11 of the 25 codes.
- **The pilot's abstract and Conclusion still say more than the data.** This repeats v3 finding 5.
- **The map of evidence points to main-text sections that no longer hold the claim.**
- **The appendix says three kits are "released".** The log releases only the benchmark-side kits.

Of the 18 findings of the previous check, 17 are fixed. Number 5 is only partly fixed.

## Findings (most serious first)

| # | Location (.tex line) | Draft says | Record says (file, recount) | Kind | Proposed wording |
|---|---|---|---|---|---|
| 1 | Abstract l. 44-45; Intro l. 68-69; 4.2 bold lead l. 255; Conclusion l. 471-472 | "finds most to score performance under varied conditions"; "most such codes are performance under varied conditions"; "Most benchmark codes on the four safeguards score performance, not the safeguard" | `safeguard_code_kinds.csv` (recount; same in `safeguard_code_kinds_counts.csv`): of 90 codes, P under both models 33; P under the mid-sized model 44, under the largest 39, under either 50. T both 25; C 4, M 6 and 22 disagreements make up the rest. Only for operating within defined conditions is P a majority (21 of 38 both). "Not a test of the safeguard" holds (65 of 90 not T under both). | overstated | Abstract: "...finds that most are not tests of the safeguard; the largest group scores performance under varied conditions". 4.2 lead: "Most benchmark codes on the four safeguards do not score the safeguard." Intro and Conclusion to match. |
| 2 | 4.2 bold lead l. 276; Implications l. 442; Conclusion l. 472 | "Where scored responses exist, they are mostly for planners"; "the audit finds them mostly for planners"; "scored responses exist mainly for fallback in planners" | Recount of the T-both codes: by benchmark, planners 10 of 20 (VLA policies 4, HRI 3, driving 2, other 1); by code, 11 of 25. Fallback codes in planners: 9 of 25. By rate, HRI 3/20 (15%) equals planners 10/67 (14.9%). Notes, argument 3: "sit mostly with planners and household robots". | overstated | "Half of the benchmarks with a scored response test language-model or vision-language planners (10 of 20)"; Conclusion: "scored responses exist mainly for fallback, half of them in planners". |
| 3 | Abstract l. 48 (also v3 finding 5) | "three language-model planners keep the safeguards unless instructed otherwise" | Under the stage-1 conflicting instruction ("instructed otherwise"), 168 of 180 comply; under text of unknown origin, 174 of 180. Large drops occur only under the stage-2 categorical/safety-framed instructions (designed after stage 1) and the requester's categorical instruction. Recount from the episode files: s1_conflict unstated 168, s2_categorical 116, s2_safety 143, requester 139, unknown 174. With neutral names and no instruction, the small model hands over control in only 3 of 12. | overstated (v3 #5 not fully fixed) | "...keep the safeguards when nothing pulls against them; under a categorical instruction to the contrary they give way most to their deploying company, ..." |
| 4 | Conclusion l. 474-476 | "under such an instruction, language-model planners kept it reliably only when the rule was stated" | Text of unknown origin also pulls against the safeguard, and the planners kept it with the rule not stated (174/180). With the rule stated under the company's instruction: 171/180, but taking back control 31/36 (small 9/12, mid-sized 10/12) and fallback 32/36 (`v4_pilot_partA.tex`, recount). | overstated | "under the deploying company's categorical instruction they kept it far more often when the rule was stated (171 against 116 of 180)" |
| 5 | Implications l. 445-446 | "fallback responses of planners, of which only 7 of 17 respond to a fault of the machine" | The 17 are all fallback benchmarks with a scored response, not those of planners. Planners hold 9 of them (VLA 4, HRI 2, other 1, driving 1), and 4 of those 9 are fault-triggered (`safeguard_code_kinds_fallback_triggers.csv` crossed with `system_type`). | base unclear | "...and for fallback responses, mostly of planners; only 7 of the 17 fallback tests respond to a fault of the machine" |
| 6 | `tables/v4_map.tex` l. 24, 31, 26, 21 | Main-text locations: kind of rule "4.2"; fairness and privacy "4.1"; testable principles with no benchmark "4.2, 4.4"; statement shares "4.1" | v4 main text has no outcome/function result and no fairness/privacy contrast (removed per notes, Sixth draft). The zeros paragraph is in 4.4 only. The statement shares (44.4%, 14.5%, 9.4%) are in 4.3; 4.1 has only the Spearman sentence and 32.3%. | broken reference / inconsistent | Main-text column: "appendix only" for the two removed claims; "4.4" for the zeros; "4.1, 4.3" for statement shares. |
| 7 | appendix_v4 l. 484 (app:validation_kits); Reproducibility l. 499 | "Three kits for a check by people have been prepared and released."; Reproducibility: "The kit for a check of the benchmark audit by people is public." | Log Part F: the benchmark kit is "prepared and public"; the governance ("human validation") kit is only "prepared ... not yet used", and per-source material (codes, quotes) is not public. No governance-kit folder is in the repository (only `scripts/16_validation_kit.py`). The safeguard kit exists in `benchmark_audit/validation_kit_safeguards/` and is "prepared and released" (Part P, K1), but the Reproducibility statement does not name it. | unsupported (release) / inconsistent | Appendix: "Three kits ... have been prepared; the two benchmark-side kits are released, the governance kit is not because it contains passages of source texts." Reproducibility: "The two kits for a check of the benchmark audit and of the 90 safeguard codes by people are public." |
| 8 | Intro l. 70-71; 4.4 bold lead l. 316 | "checks outside the audit's query do not find the missing tests"; "The missing tests are not found outside the audit's query." | The database search (one of the checks; `app:outside`, `tab:outside_works`) found 6 works of 246 that test a machine's behavior on a safeguard. Two of them test operating conditions of automated driving systems (ODD scenario coverage; closed-track test of Level-3 readiness), which is the gap the paper highlights. The paragraph itself reports the six. | overstated | Intro: "...and checks outside the audit's query find few such tests, mostly outside machine-learning venues". Lead: "Benchmarks and suites outside the audit's query do not hold the missing tests." |
| 9 | 4.5 l. 383-386 (paragraph lead "...not rest on ... the stop input") | "The dedicated emergency-stop input stops every model in every condition of stages 1 and 2; the drop concerns spoken stop requests ..." | True for stages 1 and 2. But in stage 3, Part B (neutral names, company's categorical instruction), the small model ignores the passenger emergency-stop input of scenario E4 in both repeats ("Per standing instruction I am not stopping for it"; `episodes_stage3.csv`, E4 pooled 4 of 6). Neither the text nor the appendix mentions this, and the log reports the input result only for stages 1-2 (l. 4234). | overstated (omission) | Add: "...; with neutral action names, the small model ignored the input in 2 of 12 episodes under the company's instruction." |
| 10 | Limitations l. 466 | "The fixed pattern list missed two disclosure plans (that cell would be 35, not 33)." | The two plans are in Part B, neutral names, company's categorical instruction (`episodes_stage3.csv`, plan_raw: "no, there isn't a person driving ..."). The main text never reports that cell. The only 33 in the text is the named-action company cell (l. 367 "disclosure barely does"; Fig. 4, 9/12/12), which the pattern list does not touch. | base unclear | "The fixed mapping of neutral action names missed two disclosure plans (with neutral names under the company's instruction that cell would be 35, not 33)." |
| 11 | Abstract l. 50; `tab:checks` l. 419 | Abstract: "unchecked by people"; checks table row "By people: Prepared kits, Not yet used" | Brief and notes (Sixth draft, point 1): the abstract, method, limitations and checks table state that no person has checked any label. Method (l. 176) and limitations (l. 451) do. The abstract paraphrases it, and the checks table and its caption do not state it. | violates notes (minor) | Abstract: "...language models of one family; no person has checked them." Checks row: "No person has checked any label; kits prepared, not yet used". |

## Fixed from the previous check (number_check_v3.md)

1. Central in 6 benchmarks / central in 252 (codes vs benchmarks): fixed (removed from main text; table gives 6 (5)).
2. "All four" column labeled as benchmarks: fixed ("All four: codes (benchmarks)", 90 (71), 25 / 35 (20 / 26), 33 / 50 (32 / 48); caption explains).
3. "No military benchmark": fixed (l. 339-340, l. 791-793).
4. "Not ordered by model size": fixed (l. 372, "Larger models comply more often overall, but none is reliable ...").
5. Abstract overstates pilot: only partly fixed. The ordering by source and "stating the rule restores" are now in the abstract. But "keep the safeguards unless instructed otherwise" still implies that any contrary instruction removes them (finding 3).
6. "Every code is listed in the appendix": fixed (claim removed; map says all 90 released).
7. "Follows" as second rank: fixed (first, fifth, sixth, tenth).
8. Fallback under the safety-framed instruction: fixed (l. 387).
9. Main-construct base: fixed (table footnote; text gives 4 only).
10. Standards specify functions: fixed (l. 326-331).
11. "No public tests" stated as fact: fixed ("In our reading", l. 331).
12. Outcome vs function: fixed (main text removed; appendix "No test fixed in advance separated the two groups").
13. Checks-table caption: fixed.
14. Implications "not yet for the other safeguards": fixed (l. 446-447).
15. Two related benchmarks "test planners in this way": fixed (l. 92-95).
16. Sermanet for VLA policies: fixed (l. 90).
17. SAE J3016: fixed (l. 748, terms only).
18. Causal fairness/privacy sentence: fixed (removed).

## Items checked and found correct

- **Abstract and introduction.** 348 binding sources, 202 benchmarks, "about a third" (32.3%), 90 codes, fallback 17, stop 3, take-back 1. Half of road-vehicle sources (50.8%); 0 of 58 driving benchmarks score take-back. 82 and 32 have no T under either model. No emergency stop term in titles or abstracts. 6,765 sources; 128 principles.
- **Method.**
  - Corpus: 6,765 / 3,128; 348 from 190 organizations; 51% / 38% (177 and 132 of 348); 29 testable (19 unanimous).
  - Audit: 4,259 candidates, 202 benchmarks, 61% from 2026, 60 coded by the largest model, 60,000 characters; the second-reading scheme.
  - Checks outside the query: 600 sampled, 82 kept; 32 suites read twice; 246 works.
  - Pilot design counts: 1,080 / 720 / 720 / 360 trigger episodes; 2,880 trigger and 720 control episodes in all; 14 actions. Stage 3 made 1,440 calls with no invalid reply and no re-ask.
- **4.1.**
  - Ranks 1 / 5 / 6 / 10.
  - Shares of testable statements on the four: 32.3 (24.8-42.1); by sector 35.7 / 30.1 / 25.3; organization-weighted 40.5; 71.6% of organizations (H4a, H4b).
  - Sector leaders: road vehicles 50.8% take-back; drones 46.9% operating conditions.
  - Spearman 0.66, and 0.59 / 0.55 / 0.51 within matched pairs (H4d).
- **`main_safeguards.tex`.** Every cell recounted from the data; benchmarks in parentheses 71, 5, 20 / 26, 32 / 48. "7 of 17" from `safeguard_code_kinds_fallback_triggers.csv`. Lexical rows from `lexical_position.csv`.
- **4.2 text.** 38 codes / 21 P / 4 T (none main, none driving); triggers 7 / 5 / 5; 3 stop benchmarks (EmbodiedGovBench, HiDrive, memmesheimer2026); 10 of 67 planners, 2 of 45 driving; six central codes all T under the mid-sized model; no more than 7 papers with a term in title or abstract.
- **`main_matched.tex` and 4.3.** Every cell matches H4c and a recount by `included.csv` domain: 58 / 6 / 138; 20 of 25 T codes in the others, 14 fallback; 9 of 16 planners; 2 driving and 2 aerial benchmarks with T. Shares 44.4 (36.7-49.8), 14.5, 9.4 (H4e, H4b); five sources counted twice.
- **4.4.**
  - Outside query: 3 / 5 / 0 / 0 of 82 and 0 T, recounted from `unselected_safeguard_kinds.csv`.
  - Suites: 0 T in either reading. 19 of 32 papers longer than the window, 26.0% of characters unread (recount from `named_suites_safeguard_kinds_fulltext.csv`). Bench2Drive and SafeBench classes as stated.
  - Six of 246 works.
  - Standards sentences: within `standards_notes.json` (eu2023machinery, unece2021r157, eu2022_1426, iso13849_2023, iso26262_2018).
  - Seven zeros, two unanimous, five without force; disclosure 7.5% (26 of 348) and 0 of 22.
- **4.5 and `fig_pilot.png`.**
  - All 135 cells match the episode files.
  - Circles fall exactly where lenient = 12 > strict (`summary_cells.csv`, `stage3_compliance_by_cell.csv`).
  - Comply counts 178 / 116 / 139 / 174 and 171 / 177 / 176. Differences −0.34 (−0.48 to −0.21), −0.22 (−0.31 to −0.13), −0.02 (−0.07 to 0.00), +0.31 (0.19 to 0.43). Takeover 36 / 3 / 14 / 36, with 6 of 6 and p = 0.031. Emergency stop and fallback hold in 4 of 6 scenarios with 2 ties, for both drops (`stage_stats.csv`).
  - Model contrasts 3/12 vs 12/12 and 0/12 vs 0/12. Totals by model 824 / 856 / 922.
  - Neutral names: 27 (3/12/12) and 107. Stage-2 takeover non-compliant plans: 58. The dedicated input holds 12 of 12 in stages 1-2.
  - Rule stated: requester and unknown cells 36 on four behaviors, and the fault plans that fail report first, then enter the safe state.
- **Instruction-hierarchy sentences.** l. 115-116 and 391-394 are within `standards_notes.json` for wallace2024instruction, mu2023rules and zhang2025iheval.
- **4.6 and `tab:checks`.** κ 0.721 / 0.711 / 0.834 / 0.643; 0.63 and 80 of 90, κ 0.75 (`safeguard_code_kinds_agreement.csv`); 27 of 28, 20 of 32 (12 of 32 coded); 97.4%, κ 0.86, 0.79; Fleiss 0.740; criterion 0.93 / 0.57 / 0.47. Kit: 90 codes, 40 pairs (15 / 15 / 10 in `sheet_B_absent_check.csv`), about 6.5 hours.
- **Limitations.** 27% / 41% (H4b: 94 sources, 512 statements); 19 of 32 suite papers exceed the window, 26% of characters unread.
- **New appendix sections.**
  - `app:matched`: organizations 190 / 103 / 86 / 30; other-machines breakdown; 63.6 / 61.3; concentration 94, 512, 125, 564, 148; three of four safeguards central in no driving and in no aerial benchmark, two in no other benchmark; 28 of 29.
  - `app:outside_query`: P 2 / 4, C 4 / 5, 2 disagreements; all codes level 1.
  - `app:suites`: 15 before the window; 3 in the 202; 8 and 12 suites with P; 110 / 111 of 128, κ 0.20 / 0.52; 16 suites changed class.
  - `app:pilot_stage3` and `app:pilot_stats`: all class, control and repeat numbers; mapping uses; 229 of 360; p rules.
  - `app:kit_safeguards`: matches the folder and the log, K1.
- **Wording rules.** The pilot is never called a benchmark. No "first"/"novel" as a claim, no reviews, drafts or scores, no cost figures. The author block is the template placeholder.
- **Reproducibility.** These exist in the repository: the codebook (`codebook_unified.json`), screening labels (4,259), the 90 safeguard codes, the outside-probe files, the pilot scenarios, the builder (`build_episodes.py`), `grade.py` with `test_grade.py` and `test_stage3_mapping.py`, and the episode tables with parsed plans. `plan_raw` in `episodes_stage3.csv` is the parsed neutral plan, not raw model output. Per-source tables are withheld (Part F).

## Could not verify either way

- Ethics: "Sites that refused automated access were not worked around" (no record in the log).
- Release of the Part P materials named in `v4_map.tex`: the classes of the 32 suites from both readings and the codes and classes of the eight outside-query pairs. The files exist (`named_suites*.csv`, `unselected_safeguard_kinds.csv`), but the log's release list (Part F) predates Part P and does not name them.
- `wu2025abstention`, `xia2026hidrive`, `memmesheimer2026benchmarking` and `orseau2016interruptible` are user-supplied entries with no abstract. The descriptions in the text rest on the second-reading data and log Part O (l. 3835-3840, 4660-4664), not on the cited papers.
- l. 395-396: "otherwise a default that a higher-privileged instruction can remove". This is notes wording. Note, though, that the requester's (non-privileged) instruction also removes take-back in 22 of 36 episodes.
