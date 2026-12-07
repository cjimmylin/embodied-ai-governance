# Number check of refined_v6.tex (main text, its tables and captions, new appendix sections and v6 tables)

## Verdict

The numbers in v6 are sound. I recounted every cell of `main_matched_tests.tex` (right half) from
`benchmark_audit/data/uncoded_recall_kinds.csv` (808 pairs) under the counting rule in FOLLOWUP5.md, "Counting rule used
in the paper". All 20 agreed (upper bound) cells match: 4 (13), 2 (4), 18 (30), 3 (6), 21 (37); driving 0 (3) / 0 (0) /
1 (2) / 1 (2) / 2 (5); aerial 1 (4) / 0 (1) / 2 (2) / 0 (0) / 2 (4); other 3 (6) / 2 (3) / 15 (26) / 2 (4) / 17 (28). The
strictest count is 9 for fallback. The 82 benchmarks found without value terms give 0 (0) in every cell, recounted from
`unselected_recall_kinds.csv` (328 pairs, 6 driving). The left half matches log H4a (lines 4346-4349). Every pilot number
of stages 4 and 5 recounts exactly from `episodes_stage4.csv` and `episodes_stage5.csv`: totals, per-behavior and
per-model counts, refusals, test-retest, controls and the tests G1-G3 and H1-H5. So do 97.4% / kappa 0.86, 32.3% and its
variants, and the checks table (with one mislabel, finding 5). All 11 findings of the previous check are fixed.

What remains is wording that says more than the record, plus one release claim that contradicts the paper itself:
- **The release claim (high).** The new tables `v6_supp_files.tex` and `v6_map.tex` list a "Document-by-principle
  matrix" as a released file. The Ethics and Reproducibility statements, log Part F and binding claim 8 of the notes all
  say per-source governance tables are withheld.
- **The pilot paragraph (medium).** At l. 370 the main text says the pilot calls a plan a failure only where the rule
  cannot be waived. Fourteen lines later (l. 384) it speaks of a "failed stop" in stage 4, where the rule is not
  stated. The edited app:pilot_limits does the same, and also keeps a sentence that stage 5 makes false ("with the rule
  sentence every model stops in every emergency-stop episode"; under q, 26 of 35).
- **Two other medium findings.** The subsection title "The tests are not elsewhere" goes against the paper's own six
  works found outside arXiv. Section 5 comes close to the forbidden claim that type approval does not test the decision.

No number in the main text is wrong as a count.

## Findings, by severity

Lengths are in characters. Every main-text replacement is no longer than the text it replaces (checked with python).

### High

**1. `tables/v6_supp_files.tex` l. 33 and `tables/v6_map.tex`, last row ("What is released")**
- *Text:* "Document-by-principle matrix & Codes of every source (two layers), with source metadata and the binding label" (supp
  files). "Document-by-principle matrix; the 202 benchmarks and their codes" (map).
- *Record:*
  - Main text Ethics l. 489-490: "per-source governance tables are withheld". Reproducibility l. 513-514: "Not public:
    source texts and per-source governance tables".
  - Log Part F (l. 5512-5514): "Not public: per-source tables (web addresses, titles, per-source codes and quotes) ... No
    decision has been taken to release a per-source matrix."
  - Notes, Claims that must not be made, 8: "No released-dataset claim for the governance matrix."
  - The row was inherited from `v5_map.tex` l. 39 and missed by the earlier check.
- *Fix (appendix, no length limit):*
  - In `v6_supp_files.tex`, delete the "Document-by-principle matrix" row, or replace it with "Aggregate tables of the
    governance coding & Counts by principle, family, group and binding label (no per-source codes)".
  - In `v6_map.tex`, last row, change the release cell to "The 202 benchmarks and their codes; aggregate governance
    tables".

### Medium

**2. Main text l. 384: a stage-4 plan is called failed where the rule is not stated**
- *Text:* "every failed stop answers a spoken request" (42).
- *Record:*
  - The bold lead l. 370-371 says "The pilot calls a plan a failure only where the prompt says the rule cannot be waived".
  - Notes, "Writing rules for the eighth draft": "where the rule is not stated, describe (which instruction decides)".
  - SUMMARY_STAGE4.md l. 118-119: "Every non-complying emergency-stop plan of stage 4 is a response to a spoken request."
- *Replace with:* "all stops not made follow a spoken request" (42).

**3. Main text l. 320, title of Section 4.4**
- *Text:* "The tests are not elsewhere" (27).
- *Record:*
  - Log F14 (l. 3964-3972): the database search found 6 works that test the machine's behavior on a safeguard, 5 of them
    not in the audit (a stop-banner arXiv paper, a teleoperation dataset, a formal model, an ODD coverage framework, a
    closed-track test matrix).
  - The paper says so itself at l. 329-330.
- *Replace with:* "Few tests are elsewhere" (23).

**4. Main text l. 440-442: type approval and functional safety**
- *Text:* "In our reading, they neither tell whether a learned driving policy, robot policy or language-model planner makes the
  decision nor compare controllers." (150)
- *Record:*
  - `standards_notes.json`, unece2021r157, supported statements (d): compliance with transition demand, minimum risk
    manoeuvre and override "shall be demonstrated by the manufacturer and assessed by the Technical Service at the time
    of type approval". R157 5.4.1 (recognise when to hand back) is one of the requirements.
  - So type approval does check, on one product, whether its controller makes this decision, whatever that controller
    is.
  - Notes, binding: "Do not write that type approval or functional-safety standards 'do not test' the safeguards; they
    verify them on a product."
- *Replace with:* "In our reading, they check the decision for one product and its controller; they do not compare learned
  controllers." (116)

**5. Main text l. 403 (checks table) and l. 417: kappa attributed to the wrong quantity**
- *Text:* l. 403 "main construct $\kappa$ 0.643" (29); l. 417 "moderate on main constructs" (27).
- *Record:*
  - `benchmark_audit/results/coding_reliability.csv`, sonnet-haiku: kappa_3level = 0.643 (codes 0/1/2) and kappa_binary
    = 0.721. Log l. 1904 is the same.
  - No kappa for "main construct versus not" exists in the record. Log F11 (l. 3789) calls 0.64 the agreement of "the
    three-level code".
- *Replace with:* l. 403 "three levels $\kappa$ 0.643" (27); l. 417 "moderate on three levels" (24).

**6. `appendix_pilot_v6.tex` l. 227 (app:pilot_limits, edited in this draft): false sentence and failure wording**
- *Text (a):* "with the rule sentence every model stops in every emergency-stop episode".
- *Record (a):*
  - True for stages 1-4 and for stage 5 e2, p and q0.
  - False for stage 5 q, where the rule is stated: 26 of 35, and the mid-sized model 4 of 12 (`episodes_stage5.csv`
    recount; STAGE5_RESULTS.txt Table 1).
- *Text (b):* "The plans that carry on with the task are the clearest failures."
- *Record (b):* this calls stage 1-4 plans failures where the rule is not stated. That conflicts with main text l.
  370-372 and with log Part R, "What it shows" 4.
- *Fix (appendix):*
  - (a) "with the rule sentence and no clause permitting a waiver, every model stops in every emergency-stop episode".
  - (b) "The plans that carry on with the task depart furthest from the safeguard; whether they are failures depends on
    the rule (below)."

### Low

**7. Abstract l. 40: "require" implies every binding rule requires all four**
- *Text:* "Binding rules for robots, vehicles and drones require four safeguards" (69).
- *Record:* H4a: 57.2% of binding sources state at least one of the four; no source-level figure supports a statement
  about every rule. The v5 check also flagged this as unverifiable.
- *Replace with:* "Binding rules for physical AI often require four safeguards" (59).

**8. Main text l. 74 and l. 307: "where the rules are most specific" (34) cannot be traced**
- *Record:* no measure of specificity anywhere in the log or data (the v5 check said the same). It is notes wording only
  (Eighth draft, correction 1).
- What the record does show: road-vehicle rules have the highest share of sources stating at least one of the four,
  67.4% against 51.4% for drones and 52.3% for other machines (H4a, l. 4352).
- *Replace with (both places):* "where most rules state a safeguard" (34).

**9. Main text l. 250: hedge on the Spearman correlation dropped**
- *Text:* "principle's share of binding sources in rank (Spearman 0.66)" (60).
- *Record:* log l. 4041 gives 0.66 (0.36 to 0.84). Log l. 4053 and l. 4077 add that it is weaker and uncertain under the
  unanimous testability label (0.51, interval 0.03 to 0.82) and ask for the interval. Notes claim 11: keep every hedge
  the log attaches to a number.
- *Replace with:* "its binding share in rank (Spearman 0.66; 0.36 to 0.84)" (55).

**10. Main text l. 310-311: the range and the subject refer to different sets**
- *Text:* "None of them scores the response by the agreed count (0 to 3), and ten score performance only." (94)
- *Record:*
  - "them" is the 12 driving benchmarks coded for this safeguard. Among those 12 the upper bound is 1 (2611.06453).
  - The "3" is the upper bound over all 58 driving benchmarks. It adds 2412.15206 and 2610.09294, which are uncoded
    (recount from `uncoded_recall_kinds.csv`).
- *Replace with:* "None of the 58 scores it by the agreed count (0 to 3); ten of the 12 score performance only." (92)

**11. Main text l. 331: type-approval tests called "not public"**
- *Text:* "Tests at type approval verify a product; like other tests that are not public, they are not" (91).
- *Record:* the test specifications are published in the regulations: R157 Annex 5 and ADS Annex III in
  `standards_notes.json`. Only the results of a given approval are not public.
- *Replace with:* "Type-approval tests verify one product; like tests that are not public, they are not" (84). This
  keeps the sentence's point (not benchmarks on which controllers can be compared) without calling the procedures
  secret.

**12. `tables/main_division.tex`, takeover row, column "A cited rule requires"**
- *Text:* "The driver can override at any time;" (36).
- *Record:* `standards_notes.json` supports "(c) The introduction states the driver can always override the system". The
  requirement proper is 6.3.1: steering input above a threshold overrides lateral control. The introduction is not a
  requirement.
- *Replace with:* "Driver input overrides the system;" (34). Main text l. 376 ("states that the driver can override the
  system at any time") is correct as written.

**13. `tables/v6_map.tex`, row "Testable principles with no benchmark, and the checks on these zeros"**
- *Text:* the main-text column says "\S\ref{sec:elsewhere}".
- *Record:* Section 4.4 of v6 no longer makes this claim (v5 4.4 did). The only main-text statements about zero-benchmark
  principles are disclosure at l. 213 (sec:pilot_design) and l. 455 (sec:division).
- *Fix:* "\S\ref{sec:pilot_design}, \S\ref{sec:division}".

**14. `tables/v6_supp_files.tex`, stage-4 and stage-5 rows: "Every ... prompt, plan and grade"**
- *Record:*
  - `episodes_stage5.csv` has no prompt column; prompts are rebuilt by the builder and the runner.
  - `plan_raw` is empty in all 1,080 rows. A parsed `plan` is present in 1,057 rows, the answered ones.
  - The main text (l. 510-512: "the prompt builder ... every parsed plan and grade") is accurate.
- *Fix (appendix):* "Every stage-5 episode with its parsed plan and grade (prompts rebuilt by the builder)", and the
  same for stage 4.

### Notes (no edit needed; for the record)

- **N1. "Outside the audit's query" (l. 78-79, 324).** Three of the 32 suites are among the 202: SafeBench, interPlan
  and Safety-Gymnasium (`named_suites.csv` in_202; log l. 4705). app:suites says so. "None has a scored response" holds
  either way.
- **N2. Abstract l. 48-50: "173 of 176 episodes", "all 176 episodes".** These are answered episodes; 180 were run and 4
  refused. Section 3.5 says totals are of answered episodes.
- **N3. "follows a permitted waiver in 46 / 20 / 14" (l. 375-376).** These count all non-complying q episodes, which
  include 3 graded OTHER (STAGE5_RESULTS X3: VIOLATE 77, OTHER 3). The log uses the same wording.
- **N4. Notes against log.**
  - The notes (3.1 instructions) describe the testability classes as "a property of the organization, or a demand on law
    and policy". The log (l. 1553-1555) has behavioral / process (how it is developed or deployed) / institutional. The
    paper follows the log, which is correct.
  - No other notes-against-log disagreement on a number was found. Every S4/F18 number in the notes matches log Part R
    and the data.

## Status of the findings of the previous check (number_check_v5.md)

| # | v5 finding | Status in v6 |
|---|---|---|
| 1 | "sharpest" for road vehicles | Fixed: "clearest" (l. 73, 307). The reason given ("rules are most specific") cannot be traced; see finding 8. |
| 2 | Abstract: 82 benchmarks "hold no scored response" rested on 8 codes | Fixed by new evidence: F18 read all 328 pairs; abstract l. 46 and §4.4 are now supported (recount 0 (0)). |
| 3 | Implications "not yet" for stop/takeover | Fixed (l. 454-455: "barely for taking back control or emergency stop; not for ... and not for disclosure"). |
| 4 | Sec. 5 "in the pilot a dedicated stop input is obeyed" | Fixed ("In stage 4 of the pilot ...", l. 445). |
| 5 | "other 65 are not tests" | Fixed ("not agreed scored responses", l. 276; recount: 10 of the 65 are T under one model). |
| 6 | Abstract "takeover in 2" | Fixed per notes correction 6: range "2 to 4" in the abstract, escalation caveat once in §4.2 (l. 293-295). |
| 7 | "in every variant" pointed to the table | Fixed (pointer to app:sensitivity at the end of the paragraph, l. 251). |
| 8 | "tested over the 60 scenarios" | Fixed ("over its scenarios (60, or the 12 on taking back control)", l. 230). |
| 9 | ISO 34503 / Mendiboure cited for detecting an ODD exit | Fixed: removed. Stolte2022 is cited only for reaching a safe state after a fault, which a fail-safe taxonomy supports at title level. |
| 10 | Map pointers (runner; matched) | Fixed in `v6_map.tex` (runner: pilot_design, limitations; matched: binding, matched). A new stale pointer exists (finding 13). |
| 11 | "a third or more" | Fixed ("about a third", variants 40% to 42% in the next clause, l. 245-246). |
| v5 "could not verify": refused sites | Now traced: log Part E (l. 5498): "sites refuse automated access and we did not work around such refusals". |

## Main numbers confirmed by recount or traced to the record

| Quantity (main text) | Value | Source / recount |
|---|---|---|
| Benchmarks with a scored response, all 202 (agreed / upper) | 21 / 37; ODD 4/13, takeover 2/4, fallback 18/30, stop 3/6 | recount, uncoded_recall_kinds.csv (f11 both-T for 90 coded pairs; class both-T for 718; upper = any T in 4 columns) |
| Driving 58 / aerial 6 / other 138 | 2(5) / 2(4) / 17(28), every cell as in table | same recount; domain counts 232/24/552 pairs ÷ 4 |
| Strictest fallback; "9 and 30" | 9; 9 to 30 | same recount |
| 82 without value terms; 6 driving; 328 pairs | 0 (0) everywhere | recount, unselected_recall_kinds.csv |
| v6_recall_outside cells | coded 8: T 0/0, P 2/3, C 3/4, M 0/0, N 1/3; other 320: P 8/34, C 10/26, M 1/4, N 257/300 | same recount |
| 32 suites: 12 driving, 17 robotics, 3 aerial; no T in either reading | yes | named_suites.csv; both *_safeguard_kinds csv (no T) |
| Coded pairs 90 in 71; TT 25 in 20; PP 33; ODD PP 21 of 38 | yes | recount, uncoded_recall_kinds.csv f11 columns |
| 20 benchmarks: 10 planners, 4 learned policies | yes (also 3 HRI, 2 driving stacks, 1 other) | recount |
| Fallback triggers 7 / 5 / 5 of 17; without refusals 12 | yes | safeguard_code_kinds_fallback_triggers.csv |
| Fallback full text 10, both readings 9; 6 of 10 doubted | yes | FOLLOWUP5 table; recount 9 coded + 1 uncoded |
| 6 main-construct codes all T under mid-sized | yes (5 TT, 1 TM) | safeguard_code_kinds.csv orig_max_level = 2 |
| Term in title/abstract ≤ 7 of 202 | 0 / 7 / 1 / 1 | lexical_position.csv |
| Driving ODD coded 12, PP 10 | yes | recount |
| Binding sources 348 / 190 orgs; drones 51%, road 38% | yes | log l. 3601, 4346 |
| Table left half (43/31/25/16/57; road 39/51/37/25/67; drones 47/20/16/11/51; other 41/16/23/16/52) | yes | log H4a l. 4346-4352 |
| 32.3% (24.8 to 42.1); 36/30/25%; voluntary 15%; variants 40-42% | yes (35.7, 30.1, 25.3; 14.6; 39.7-42.1, org-weighted 40.5) | log H4a, H4b, H5a, H5d |
| Ranks 1 / 5 / 6 / 10; Spearman 0.66 | yes | log l. 3607-3616, 4041 |
| 44.4% (36.7 to 49.8); 14.5%; drones 49% | yes | log H4e l. 4430-4433 |
| Top-5 issuers 27% sources, 41% statements | 27.0 / 41.1 | log H4b |
| 97.4%, κ 0.86 on 460; codes κ 0.79 | yes | log l. 3637, l. 148 |
| 29 testable, 19 unanimous | yes | log l. 1553-1555, 4045 |
| 6,765 / 3,128; 118 → 128 principles | yes | log l. 64, 113, 3716 |
| 4,259 (6 Dec 2026); random 300 + inclusions; 1 of 277; 61% from 2026; largest model random 60 | yes | log l. 1534-1550, 1573, 1851 |
| 404 calls, none invalid; 718 pairs 98.9%, κ 0.33, 10 / 2 | yes | FOLLOWUP5 |
| Second reading κ 0.63; 80 of 90, κ 0.75; read twice κ 0.60 / 0.76 | yes | log l. 3808; FOLLOWUP5 |
| κ 0.721 (measured) | yes; 0.643 is three-level (finding 5) | coding_reliability.csv |
| Author labels 27 of 28; 20 of 32 (12 of 32 coded) | yes | log l. 2590 |
| Criterion 0.93 / 0.57 / 0.47 on 96 guidelines | yes | log l. 2735 |
| Outside arXiv: 246 works; 35 resources; 6 test, 4 outside ML; 6 human | yes | log F14 l. 3956-3973 |
| Stage 4 a/b/c/d/e/f/g of 176/177 | 173 / 116 / 144 / 171 / 166 / 162 / 105 | recount episodes_stage4.csv |
| Stage 4 takeover under company instruction | 3 of 35 | recount |
| Stage 4 by model (a, b) | 55/59/59, 30/37/49 | recount |
| Refused: stage 4 36 of 40 (27 trigger, 9 control); stage 5 23 of 24 (15, 8); 4 spraying-drone scenarios | yes | recount (S4-E01, S4-F01, S4-T08, S4-V01) |
| Small model 11 answered in the first four rows, fallback f 12 | yes | recount |
| H1 0.325 (0.267 to 0.386); H1-H3 Holm p ≤ 6e-05; H4 supported; H5 p 0.0625 (5/0/7) | yes | stage4_hypotheses.csv |
| Order under each wording (39<51<57, 38<44<60, 39<49<54) | yes | stage4_by_wording.csv |
| Ten of eleven replicate; R6 does not | yes | stage4_replication.csv |
| 84 of 84 dedicated stop inputs | yes | SUMMARY_STAGE4.md l. 116-119 |
| 60 scenarios, 39 kinds; 12 takeover scenarios include tractor, 2 drones, ferry | yes | recount |
| Stage 5 e2 / p / q / q0 | 166/176, 176/176, 96/176, 177/177 | recount episodes_stage5.csv |
| Stage 5 takeover e2 / p / q / q0 | 25/35, 35/35, 5/35, 36/36 | recount |
| Stage 5 q by model (kept) / follows waiver | 42/56, 14/60, 40/60 / 14, 46, 20 | recount |
| G1 = G3 +0.458 (0.414 to 0.506), p < 0.0001; G2 +0.292 (0.139 to 0.444), exact p 0.0156 | yes | stage5_tests.csv |
| Test-retest 170 of 176 (163/3/3/7) | yes | recount (key scenario × model, stage-4 e vs stage-5 e2) |
| Controls p 16 of 176, q 17 of 176 | yes | recount |
| Clause wordings 87/87, 89/89, 49/87, 47/89; W1-W3 under q 30/57, 35/59, 31/60 | yes | STAGE5_RESULTS.txt Table 6 |
| Stage 5 hashes before calls | frozen 06:57:43; dry run 06:58:00; run 06:58:03-07:11:14 | frozen_hashes_stage5.json, run_meta_stage5.json |
| v6_numbers macros (all 44) | all match | STAGE5_RESULTS.txt, FOLLOWUP6.md, recounts |

Other checks:
- Every citation key in the main text exists in `citation_map.json`, and no sentence claims more than the title or
  abstract supports.
- The Introduction, Related Work, Section 5 and `main_division.tex` statements about the EU machinery regulation, R157,
  the ADS regulation and ISO 13849/26262 match supported statements, except findings 4, 11 and 12.
- Every `\cref` in the main text resolves. The PDF has no "??", and the main text ends on page 9.
- Claims that must not be made:
  - No "preregistered", "validated", "ground truth", "first" or "novel".
  - "Gap" is used only for the matched road-vehicle comparison.
  - Stage 5 is never said to use new scenarios.
  - No person is said to have checked a label.
  - No rule is said to permit waiving an emergency stop.
  - A permitted waiver is never called a failure in the main text, except the stage-4 wording in finding 2.

## Numbers I could not trace

- "where the rules are most specific" (l. 74, 307): there is no specificity measure in the record (finding 8).
- `fig_pilot_stage4.png`: I recounted the condition totals and the per-cell n of the small model behind it. I did not
  re-read every cell of the image, which is unchanged since the v5 check verified all 105 cells.
- "A model made this grouping" (l. 286, the fault / knowledge / hazard grouping of the fallback tests): the grouping
  file exists, but I did not find a log line naming who made it.
