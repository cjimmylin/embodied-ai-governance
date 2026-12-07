# Fact-check of refined_v2.tex (main text, both input tables, the figure)

Done by an independent agent (largest model of the family) against the experimental log, the result files and the
citation library. The orchestrator read every finding; the status column says what was done. No person has checked the
paper.

**Conclusion.** Nearly every number in the abstract, Section 4, the three tables and the figure matches the record. No
wrong value was found in the two generated tables or in the figure. The problems are a few wrong or overstated
sentences, reporting rules from the notes that were not carried out, and three weakly supported citations.

| # | Finding | Record | Status |
|---|---|---|---|
| 1 | "Most [safety-family codes] rest on one broad principle, safe and robust AI" | 181 of 491 both-coder codes are on that principle: 45% of the 398 safety-family codes, 37% of all codes. Not "most". | Fix in round 3: "the largest share (181 of 491)". |
| 2 | "Most codes fall on two principles" has no number, and the other rule is not given | Both coders: 256 of 491 (52.1%). Any coder: 307 of 865 (35.5%). Any-coder safety share 67.2%. | Fix in round 3: give both rules. |
| 3 | "Seven" appears without "two under the unanimous label" in the introduction, contribution 2 and the conclusion | Reporting rule from the third draft | Fix in round 3. |
| 4 | "holds under sector adjustment, a second unit of analysis and the other checks we ran" | Privacy is not significant among strategies and plans (5 of 6 forms) nor for care, companion, surgical, service and household robots; the criterion check by topic was uninformative | Fix in round 3: name the checks; state the exceptions. |
| 5 | Author labels: "with the disagreements in the two broad safety principles" | 12 false positives among rows about other benchmarks; 7 in the two broad principles, 5 elsewhere | Fix in round 3: "most (7 of 12)". |
| 6 | Benchmarks "cannot yet be cited as evidence that a machine stays within its declared conditions, falls back safely" | Operating within defined conditions is measured in 38 benchmarks and fail-safe fallback in 46 (12 and 20 under both coders) | Fix in round 3: "rarely the main construct" for these two; "cannot" only for take-back-control and emergency stop. |
| 7 | "Safe outcomes against named safeguards" stated as a finding in the abstract and conclusion | The notes call it a reading | Round 3 replaces the post hoc grouping with a classification made blind to the counts (see the log) and words the claim accordingly. |
| 8 | "Binding" is not qualified where the term is introduced | Mostly aviation and road-vehicle rules; label from the small model; no person checked it | Fix in round 3. |
| 9 | Two sentences carry more than three numbers | Writing rule | Fix in round 3. |
| 10 | Harm check: hedge lost; a count is set against a percentage | Post hoc check on a harm word in the evidence quote: 12 of 59 against 153 of 181 | Fix in round 3. |
| 11 | "Three scope rules find none" | Scope rules change the denominator; they do not search | Fix in round 3: "the zeros stay zero under three scope rules". |
| 12 | Required wording for the sample without value terms is missing in two places | "a random 600 from the search without value terms, 82 benchmarks by model screening" | Fix in round 3. |
| 13 | "check the zeros six ways" | Section 4.2 lists seven | Fix in round 3. |
| 14 | Introduction: "Language models induced 128 principles" | 118 from clusters; ten added in a review step | Fix in round 3. |
| 15 | "lowest for planners and human-robot interaction systems" | HRI 62.0%, other 64.7%, text-only 67.9%, planners 72.7% | Fix in round 3: "lower". |
| 16 | Citations: concept-induction paper cited for clustering; one citation for "principles hide conflicts" not supported by its summary; UNECE R157 cited for "requires a transition demand" from the title alone; J3016 for the operating domain | Citation library | Fix in round 3: reword or drop. |
| 17 | Physical safety of people near machines is a headline example; its governance-coding kappa is 0.50 | Low-agreement principles must be marked when used as examples | Fix in round 3: mark it. |
| 18 | "from the first 60,000 characters" | One paper was coded from title and abstract only; two from PDF | Fix in round 3 (appendix sentence). |
| 19 | Concentration shares appear only in running text and the appendix | Every main claim should rest on a main-text figure or table | Round 3 restructures the main text; see the plan in the notes. |

**Checked and correct.** Abstract counts; corpus, codebook, coding and audit counts in the method; every number of
Section 4.1; every number of Section 4.2; every cell of Table 1 (against the binding-demand file and the follow-up
tables); every cell of Table 2 and Section 4.3; every cell of Table 3 and Section 4.4; all 29 rows of Figure 1; the
implications, limitations and statements; corrections 1 to 4 and 6 to 16 of the fourth-draft plan. No forbidden wording.
No unresolved references; the conclusion ends on page 9.

**Could not be verified either way.** Two reviews of AI ethics guidelines described as "coded by hand" (the library
holds summaries only); the machinery regulation cited for "set the safety requirements on the device side" (title
only); which two principles were too rare for agreement to be assessed (named in the notes, not in the log).
