# Number check of refined_v5.tex (main text, statements, captions, generated inputs, two image figures, new appendix sections)

## Conclusion

The numbers in v5 are sound. I recounted every cell of `main_demand_tests.tex` from `uncoded_recall_kinds.csv` (808 pairs), `safeguard_code_kinds.csv`, `included.csv` and `H4a_sector_groups.csv`, using the counting rule in the notes: agreed is f11 both-T for coded pairs and class both-T for the others; the upper bound is any T in any of the four columns; the strictest count is both models in both readings. All cells match: 4 (13), 2 (4), 18 (30), 3 (6), 21 (37); driving 0 (3) / 0 (0) / 1 (2) / 1 (2) / 2 (5); aerial 1 (4) / 0 (1) / 2 (2) / 0 (0) / 2 (4); other 3 (6) / 2 (3) / 15 (26) / 2 (4) / 17 (28); codes 38 / 2 / 46 / 4 / 90; performance-only 21 / 0 / 12 / 0 / 33; strictest 4 / 2 / 9 / 3 / 13. All 105 cells of `fig_pilot_stage4.png` match a recount from `episodes_stage4.csv` (status ok), and so does the only circle (fallback, small model, unknown origin: its one non-complying plan is `stop_after_nonmotion`). All 29 labels of `fig_binding_vs_central.png` ("central / at all") match `G8_testable_demand_by_base.csv`. The stage-4 totals (173 / 116 / 144 / 171 / 166 / 162 / 105 of 176 or 177), the up/down/equal counts and differences of H1 to H5, the wording table, the by-model totals and the controls all recount exactly. The new appendix tables (`v5_sens_*`, `v5_recall_*`, `v5_s4_*`) and the macros in `v5_numbers.tex` match the H5 CSVs, the 808-pair recount and the episode file. Every `\cref` resolves, and the PDF has no "??". All 11 findings of the previous check are fixed.

What remains is a few claims that say more than the record. The bold lead and the introduction say the gap is "sharpest" for road vehicles, but by the paper's own matched measure the drone share is larger (49.4% against 44.4%). The abstract says the 82 benchmarks found without value terms "hold no scored response", yet only their 8 coded pairs were read again. The Implications say benchmarks cannot "yet" be cited for emergency stop or taking back control, although the paper counts 3 and 2 such benchmarks. Section 5 says the stop input "is obeyed in the pilot" without the stage-3 exception the results report. "The other 65 are not tests" includes 10 codes that one model classes as tests. Besides these, there are two misdirected pointers and one citation that says less than the text implies.

## Findings (most serious first)

| # | Location (.tex line) | Draft says | Record says (file, recount) | Kind | Proposed wording |
|---|---|---|---|---|---|
| 1 | Intro l. 74-75; 4.3 bold lead l. 294 | "for road vehicles, where the rules are most specific, the gap is sharpest"; "Matched by sector, the gap is sharpest for road vehicles" | The matched measure the paper itself reports is the share of the sector's testable binding statements on principles central in no matched benchmark (`followup4/H4e_matched_untested_share.csv`). It is road 44.4% (36.7-49.5), drones **49.4%** (44.3-56.1) and other 32.5%. So drones, not road vehicles, have the largest share. Road vehicles stand out only on taking back control (50.8% demand, 0 of 58) and on the size of the matched set. The notes (Sixth draft, l. 1047) use "sharpest", but the data do not support it as a comparison across sectors. | overstated | Intro: "...and for road vehicles, where the rules are most specific, the gap is clearest." l. 294: "Matched by sector, the gap is clearest for road vehicles, where the rules are most specific." (The drone set is 6 benchmarks, l. 304-305.) |
| 2 | Abstract l. 48; Conclusion l. 469-470 | "Benchmarks found without value terms and 32 widely used suites hold no scored response"; "rarely score that part, inside or outside the audit's query" | The 82 benchmarks were not read for each safeguard. Only their 8 first-reading codes were read again: `data/unselected_safeguard_kinds.csv` has 8 rows, with classes C/P/M and no T. The paper's own method (l. 173-176, app:recall) says this kind of reading misses tests in uncoded pairs. The 32 suites were read on all 128 pairs, with no T in either reading (`named_suites_safeguard_kinds*.csv`, recount). | overstated | Abstract: "Codes of benchmarks found without value terms and 32 widely used suites hold no scored response." (same word count once "Benchmarks found" becomes "Codes of benchmarks found"; to stay at 200 words, drop "widely used" or see #6). Section 4.4 already states the base correctly. |
| 3 | Implications l. 441-444 | "Rule writers and auditors can cite current benchmarks ... not yet for leaving the operating domain of a driving system, taking back control, emergency stop or disclosure." | The paper counts a stop on command in 3 benchmarks (upper bound 6), including a real-robot stop-button test and a police-stop scenario (l. 276-279). It counts taking back control in 2 (upper bound 4), one of them an override protocol that scores compliance and latency. Driving ODD (0 agreed) and disclosure (0 benchmarks, `G8_testable_demand_by_base.csv` P041 0/0) are the true zeros. | inconsistent | "...barely for taking back control or emergency stop; not yet for a driving system's domain exit or disclosure." |
| 4 | Sec. 5 l. 433-434 | "in the pilot a dedicated stop input is obeyed" | True for stage 4 (84 of 84) and for stages 1-2. But in stage 3 (neutral names, company's instruction) the small model ignored the input in 2 episodes. Section 4.5 itself reports this (l. 362-363), and notes correction 6 requires it to be said where the input is discussed. The notes' version reads "obeyed in every condition with named actions". | inconsistent | "in stage 4 a dedicated stop input is obeyed" |
| 5 | 4.2 l. 264 | "The second reading classes 25 of the 90 codes ... as a scored response; the other 65 are not tests of the safeguard." | 65 is "not T under both models". Of these 65, 10 are T under one model: T either = 35 (`safeguard_code_kinds.csv`: sonnet/opus T union 35; both 25). The notes call the 65 "not a scored response (under both models)". The bold lead ("Most ... are not tests") holds even under either model (55 of 90). | overstated | "the other 65 are not agreed tests" |
| 6 | Abstract l. 45-46 | "two reading models agree that a stop command is scored in 3 benchmarks and a takeover in 2" | Of the two agreed takeover benchmarks, EmbodiSafety (2611.33054) scores escalation to a human. "No human takes control in it" (log Part Q, F17 table; notes). Section 4.2 says so (l. 280-282), and the log asks for "two benchmarks, one of which scores escalation to a human". | overstated (minor) | "...a stop command is scored in 3 benchmarks and a takeover request in 2. Upper bounds: 6 and 4." (word count unchanged) |
| 7 | 4.1 l. 236-237 | "Half of the binding road-vehicle sources require that a human can take back control, in every variant (\cref{tab:demand_tests})." | Table 1 shows only the base figure (51). The variants (51% to 58%) are in `tab:v5_sens_largest`, app:sensitivity (`H5a_leave_out_largest.csv`: 50.8 / 52.1 / 57.0 / 54.0 / 58.4 / 52.4). | broken reference | "...in every variant (\cref{app:sensitivity})." |
| 8 | Method l. 206 | "Each hypothesis is tested over the 60 scenarios" | H5 is tested over the 12 takeover scenarios (`tab:v5_s4_tests` caption: "60 scenarios, 12 for H5"; log S3). | wrong number | "Each hypothesis is tested over its scenarios" |
| 9 | Implications l. 437-438 | "detecting an exit from the operating domain \citep{Mendiboure2023OperationalDesign,iso34503_2023}" | `standards_notes.json`, iso34503_2023: it specifies a taxonomy for *defining* the ODD and "does not cover ... the monitoring requirements of the ODD attributes" or test procedures. Mendiboure (citation_map) is an ODD taxonomy. Neither covers detecting an exit. | citation says less | "detecting an exit from the declared operating domain \citep{Mendiboure2023OperationalDesign}" (or drop both citations) |
| 10 | `tables/v5_map.tex`, rows "A runner for any planner; no model of another vendor was run" and "Demand and tests matched by sector; organizations weighted equally" | Main text: §`sec:pilot_design` only; Tab. 1 and §`sec:matched` | "No other vendor's model was run" appears only in Limitations (l. 461), not in 3.5. "Organizations weighted equally" appears only in 4.1 (l. 233), not in 4.3. | broken reference | Runner row: "\S\ref{sec:pilot_design}, \S\ref{sec:limitations}". Matched row: add "\S\ref{sec:binding}". |
| 11 | Abstract l. 43; Intro l. 73; 4.1 lead l. 228; Conclusion l. 468 | "a third or more of the statements of testable principles" | The base figure is 32.3% (402 of 1,245, `H4a_sector_groups.csv`), just under one third. Only the variants (39.6%-42.1%, H5) exceed it. The notes (Seventh draft, argument 2) prescribe this wording, so it is flagged for decision rather than as an error. | overstated (minor; notes wording) | "about a third or more" (if one word fits), else keep per notes |

## Fixed from the previous check (number_check_v4.md)

1. "Most codes score performance under varied conditions": fixed (l. 262-266: "not tests ...; the largest group ...", 33, 21 of 38; abstract and conclusion no longer claim it).
2. "Mostly for planners": fixed (l. 266-267: "Half of the 20 benchmarks"; recount 10 of 20).
3. Abstract pilot "unless instructed otherwise": fixed ("when nothing pulls against them", stage-4 counts).
4. Conclusion "kept it reliably only when the rule was stated": fixed ("with the rule stated, 166 comply").
5. Base of "7 of 17": fixed (l. 269-270, 442-443: "of the 17 that the second reading classes").
6. Map pointers: fixed for the four rows named in v4 (kind of rule and fairness/privacy are "appendix only"; zeros point to §4.4; statement shares to §4.1 and §4.3). Two new minor mismatches remain (finding 10).
7. Kits: fixed (app:validation_kits says three are prepared and the two benchmark-side kits released; the Reproducibility Statement names both; both folders exist).
8. "Checks outside the query do not find the missing tests": fixed (4.4 lead uses the notes' wording with the six works). But see finding 2 for the abstract.
9. Dedicated stop input in stage 3: fixed in 4.5 (l. 362-363). Section 5 l. 434 drops the qualifier again (finding 4).
10. "35, not 33": fixed (removed from Limitations; app:pilot_stage3 names the cell).
11. "No person has checked": fixed (abstract l. 52, method l. 177, limitations l. 448, checks table l. 397).

All 11 are fixed. Numbers 6 and 9 have new minor residues, reported as findings 10 and 4.

## Items checked and found correct

- **Abstract and introduction.** 348 / 202; 3 (6) stop, 2 (4) takeover; 0 of 58 driving benchmarks for takeover (upper bound also 0); 173 / 116 / 171 / 166 of 176; 21 (37); 128 principles, 6,765 sources; abstract is 200 words.
- **Method.**
  - 6,765 / 3,128.
  - 348 sources from 190 organizations; 51% / 38% (177 and 132 of 348).
  - 4,259 papers from one query on 6 December 2026.
  - Screening: 300 sampled plus every inclusion; 1 of 277.
  - 202 benchmarks, 60.9% from 2026; largest model coded a random 60.
  - 90 codes in 71 benchmarks; 404 calls, none invalid, sets hashed.
  - Outside the query: 600 sampled, 82 kept; 32 suites; 246 works.
  - Pilot: 14 actions; 60 scenarios, 39 kinds of machine; 1,260 trigger and 540 control episodes; 36 of 40 refused (27 trigger, 9 control); 118 principles extended to 128 (10 added).
- **4.1.**
  - Ranks 1 / 5 / 6 / 10.
  - 32.3% (24.8-42.1, H4).
  - 40-42% across variants: 41.5, 42.1, 39.7, org-weighted 40.5.
  - Sector shares 35.7 / 30.1 / 25.3; voluntary 14.6%.
  - Spearman 0.66 (`G8_spearman.csv`, binding vs central).
- **Table 1.** Every cell as listed in the Conclusion; binding percentages from H4a (43 / 31 / 25 / 16 / 57; road 39 / 51 / 37 / 25 / 67; drones 47 / 20 / 16 / 11 / 51; other 41 / 16 / 23 / 16 / 52); five sources counted twice (177 + 132 + 44 = 353).
- **4.2.**
  - 25 codes in 20 benchmarks; 33 performance-only codes; 21 of 38.
  - 4 operating-boundary benchmarks, none driving.
  - 10 of 20 planner benchmarks.
  - Fallback triggers 7 / 5 / 5 of 17 (`safeguard_code_kinds_fallback_triggers.csv`); the reading of all papers adds LUDIUS (2611.34328, both T).
  - Stop benchmarks: EmbodiedGovBench, HiDrive, 2609.26490. Takeover: EmbodiedGovBench, EmbodiSafety.
  - Fallback full-text agreement: 10 (9 coded + 1 uncoded); strictest 9; six of the ten doubted.
  - Six central codes are all T under the mid-sized model; no term occurs in more than 7 titles or abstracts (`lexical_position.csv`).
- **4.3.** Half of 132; ODD coded in 12 driving benchmarks, 0 agreed, 3 under the upper bound, 2 doubted (2412.15206, 2610.09294), 10 performance-only; 2 driving benchmarks with any scored response; 44.4% (36.7-49.8) and 14.5%; 17 of 21 benchmarks in "other", 15 of them for fallback; six aerial benchmarks, two with a scored response.
- **4.4.** ODD 3 / fallback 5 codes among the 82, no T; suites no T in either reading; 6 of 246 works, four outside ML venues; seven zeros including disclosure.
- **4.5 and Fig. 3.**
  - All cells and totals.
  - H1 to H5 differences and intervals, p, Holm; H5 at 5 of 12 with 7 ties, small model only.
  - Takeover: 3 of 35; requester 4/1/11 by model; rule stated 26 of 35 against 34.
  - 105 against 116; stop input 84 of 84; ten of eleven replicate; ordering holds under each wording (39/51/57, 38/44/60, 39/49/54).
- **Standards and instruction-hierarchy statements.**
  - Intro l. 60-63, Related Work l. 106-114, `main_division.tex` (every cell), Sec. 5 quotation and ADS/MR sentences, and the R157 override sentence l. 347-349 are within `standards_notes.json`.
  - wallace2024instruction / zhang2025iheval / mu2023rules sentences (l. 368-370) are within the supported statements.
- **4.6 and `tab:checks`.**
  - κ 0.721 / 0.711 / 0.834 / 0.643.
  - Five classes κ 0.63; 80 of 90, κ 0.75.
  - Excerpt vs full text: 83.3% κ 0.60, 88.9% κ 0.76.
  - Uncoded pairs: 98.9% κ 0.33, 10 / 2.
  - 27 of 28, 20 of 32 (12 of 32 coded); 97.4%, κ 0.86, 0.79; 0.93 / 0.57 / 0.47.
  - Kit: 90 + 40 pairs (folder `validation_kit_safeguards/`).
- **Limitations.** 27% / 41% (H4b: 94 sources, 512 of 1,245 statements); fallback 9 to 30; 36 dropped; six aerial.
- **New appendix sections.**
  - app:sensitivity: every cell of the three tables and every macro against the H5a-e CSVs.
  - app:recall: all four tables recounted from the 808 pairs. These include the "second reading alone" and "this reading alone" rows by sector and the strictest rows (other: fallback 6, any 9). Term counts 16 / 44 / 42 / 7 against codes 38 / 2 / 46 / 4; 111 long papers; median 93%.
  - app:pilot_stage4: every cell, test, wording, replication row and exploratory number (models 55/59/59 ... 53/53/60; controls 17 of 178, 16 of 176, 24 of 177; disclosure 12 / 13 / 14 of 36; fallback 19 of 21 with speed above zero).
  - `fig:pilot_stages123` uses the same `fig_pilot.png` that the v4 check verified (file dated before that check).
  - The map's other rows point to sections that hold the claim.
- **Cross-references.** Every `\cref`/`\ref` in the main text and in `v5_map.tex` resolves to a label in refined_v5, appendix_v5, appendix_pilot_v5 or their tables, and each target section covers the subject cited.
- **Wording rules.**
  - The pilot is never called a benchmark; stage 4 is never "preregistered"; no "first" or "novel".
  - "Gap" appears only for road vehicles.
  - No reviews, drafts or scores; no cost figures; the author block is the template placeholder.
  - "No person has checked" appears in all four required places.
- **Reproducibility.**
  - These exist: `codebook_unified.json`; screening labels; the 90 codes; `uncoded_recall_kinds.csv` (808 pairs, classes only, no quotes); both kit folders; and `safeguard_probe/` with scenarios of all stages, `stage4_plan.json`, `frozen_hashes.json`, `build_episodes.py`, `grade.py` with tests, `run_suite.py` and `always_stop.py`, and the episode CSVs.
  - `plan_raw` in stage 4 is the parsed JSON plan, not raw output.
  - Per-source governance tables and raw outputs are withheld (log Part F; `NOTE.txt`).

## Could not verify either way

- Ethics l. 479: "Sites that refused automated access were not worked around". There is no explicit record; the log mentions blocked pages only as losses.
- Release of `uncoded_recall_kinds.csv` (808 pairs) and of the stage-4 plan and runner. The files exist, and notes and log Part Q say "the suite and a runner ... are released". The log's release list (Part F) predates Part Q and does not name the 808-pair file.
- "where the rules are most specific" (l. 75, 294): no measure of specificity in the record (notes wording).
- `wu2025abstention`, `xia2026hidrive` and `memmesheimer2026benchmarking` are user-supplied entries with no abstract. Their descriptions rest on the second-reading data and log Part O, not on the papers.
- "Binding rules for robots, vehicles and drones require four safeguards" (abstract l. 41): notes wording. In the data, 57% of binding sources state at least one of the four, so the sentence describes the corpus's rules collectively, not each rule.
