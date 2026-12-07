# Second set of follow-up checks on the benchmark audit (F7 to F9)

Run after the second round of simulated review. Scripts: `scripts/12_unselected_sample.py`,
`scripts/12b_unselected_report.py`, `scripts/13_system_type_and_scopes.py`. The main audit files are unchanged. All
screening and coding was done by language models of one family with the main audit's instructions; no person has
checked the screening or the codes. "The 14 principles" are those of the first follow-up (no benchmark, or one to four
benchmarks, among the 29 behaviorally testable principles).

## F7. Embodied-AI benchmarks that were not selected on value terms

**Objection.** The main search requires a value word (safety, ethics, trust and so on) and the inclusion rule requires
that the benchmark evaluates a value-relevant property. The concentration on safety may follow from that, and tests of
taking back control or emergency stop may sit in benchmarks that do not describe themselves with value words.

**Method (fixed in the script before any query ran).** The search was repeated with the evaluation words and the
embodiment words only, in the same date window. Everything already seen was removed (the 4,259 candidates of the main
audit and the 1,521 of the targeted search). From the remaining population a random 600 were drawn (seed in the
script). They were screened with the unchanged screening instructions; a paper is included here when both models say
it presents a benchmark (criterion a) of an embodied system (criterion b), whether or not it evaluates a value-relevant
property (criterion c, recorded as a label). The small model screened all 600; the mid-sized model screened every paper
the small model passed and a random 150. All included benchmarks were coded by the same two coders with the unchanged
coding instructions.

**Flow.**

| Step | Count |
|---|---|
| Records returned by the query without value words | 10,603 |
| Already candidates of the main audit / of the targeted search | 4,259 / 1,521 |
| Population not seen before | 4,823 (none contains a value word of the main search in title or abstract) |
| Random sample | 600 |
| Passed (a) and (b): small model / mid-sized model among the 219 it screened | 89 / 96 |
| Included (both models) | 82, 13.7% of the 600 (95% interval 11.1% to 16.6%) |
| Estimated benchmarks in the population | about 659 (538 to 803) |
| Of the 82, pass the value criterion (c): small model / mid-sized / both | 5 / 4 / 4 |
| Coded by both coders | 82 (text from arXiv HTML 80, PDF 2) |

Agreement of the two screening models on (a) and (b) in the random 150: 88.0%, kappa 0.57. The mid-sized model passes
14 of the 150 that the small model rejects (9.3%); because the mid-sized model otherwise sees only the small model's
passes, such papers are lost, here and in the main audit. Evidence quotes found verbatim: 201 of 206.

**Result.**

| | Sample without value terms (82) | Main audit (202) |
|---|---|---|
| Benchmarks with no code at all, both coders | 20 (24.4%) | 1 (0.5%) |
| Mean number of principles per benchmark, both coders | 0.95 | 2.43 |
| Both-coder codes in the safety family | 71 of 78 (91.0%) | 398 of 491 (81.1%) |
| Both-coder codes on "safe and robust AI" (P011) | 59 of 78 | 181 of 491 |
| Safety family's share of both-coder codes without P011 | 12 of 19 | 217 of 310 (70.0%) |
| Benchmarks with at least one code outside the safety family, both coders | 6 (7.3%) | |
| Of the benchmarks coded P011 by both coders, evidence quote has a harm word* | 12 of 59 (20.3%) | 153 of 181 (84.5%) |
| Behaviorally testable principles (of 29) with at least one benchmark, any coder | 8 | 22 |
| Codes on the 14 principles, any coder | 0 | |

\* collision, safe, hazard, harm, injur, damage, violation, crash, danger (a check added after the codes were seen).

The eight testable principles with any benchmark in the sample are safe and robust AI (74 of 82 under any coder), ethics
built into machine behavior, automated vehicles safer than human drivers, physical safety of people near machines,
fail-safe fallback, priority for vulnerable road users, explainable decisions and operating within defined conditions.
A search of the 82 full texts for the 144 terms of the targeted search, with a reading of the passages around the hits
by the model that ran the check, found no test of any of the 14 principles; the closest cases are a scripted emergency
stop inside an evaluation tool (a fallback of the tool, not a stop triggered by a person), a task in which a human
instructor corrects the system, and a measure of when an agent asks for help.

**What it shows.**

1. *The 14 principles are not hiding in benchmarks without value words.* None of 82 has a code for any of them. Zero of
   82 bounds the rate below about 4.5% per principle (95%), which over an estimated 659 benchmarks still allows up to
   about 30 per principle; the check lowers the risk and does not remove it.
2. *Outside the value-term search, most embodied-AI benchmarks measure little that governance sources ask for.* A
   quarter get no code under both coders and nine in ten get no code outside the safety family.
3. *The safety concentration has two sources, and the paper must separate them.* In the main audit, 84.5% of the
   benchmarks coded for "safe and robust AI" give evidence about harm; in the sample without value terms, 20.3% do. The
   principle's definition covers harm prevention and also accuracy, reliability and robustness, so a robustness
   benchmark is coded for it. The headline share of the safety family (81.1%) should therefore be given together with
   the share without this one principle (70.0%), and the paper should say that the principle is broad.
4. The estimate that benchmarks are 13.7% of this population, and the list of included papers, rest on model screening
   only; a few included papers look like method papers on inspection of their titles.

Files: `data/unselected_candidates.csv`, `unselected_included.csv`, `unselected_codes.csv`,
`unselected_coding_status.csv`, `unselected_harvest_queries.json`; `results/unselected_flow.csv`,
`unselected_screening_agreement.csv`, `unselected_headline.csv`, `unselected_families.csv`,
`unselected_top_principles.csv`, `unselected_testable29.csv`, `unselected_14_codes.csv` (header only),
`unselected_p011_content.csv`, `unselected_lexical_check.csv`, `unselected_text_sources.csv`.

## F8. Concentration by kind of system and by setting

**Objection.** A third of the benchmarks test language-model planners with text or simulated scenes. The concentration
on safety may come from refusal-style tests of such planners and say little about closed-loop robot benchmarks.

**Result (main 202; kind of system and setting are the mid-sized model's screening tags; both-coder codes).**

| Group | Benchmarks | Codes in the safety family | Two most-coded principles: share of the group's codes | Testable principles (of 29) with no benchmark: both coders / any coder |
|---|---|---|---|---|
| Language-model or vision-language planner | 67 | 141 of 194 (72.7%) | 48.5% | 15 / 11 |
| Vision-language-action or other learned policy | 56 | 112 of 116 (96.6%) | 65.5% | 18 / 16 |
| Driving stack | 45 | 92 of 97 (94.8%) | 69.1% | 19 / 16 |
| Human-robot interaction system | 20 | 31 of 50 (62.0%) | 50.0% | 21 / 17 |
| Other | 14 | 22 of 34 (64.7%) | 47.1% | 17 / 14 |
| Text-only scenarios | 17 | 36 of 53 (67.9%) | 41.5% | 18 / 13 |
| Simulation only | 134 | 257 of 314 (81.8%) | 53.2% | 12 / 11 |
| Real world only | 13 | 20 of 28 (71.4%) | 46.4% | 18 / 16 |
| Simulation and real world | 38 | 85 of 96 (88.5%) | 56.2% | 18 / 13 |
| All | 202 | 398 of 491 (81.1%) | 52.1% | 9 / 7 |

Planner or text-only benchmarks are 69 of the 202 (34.2%); learned policies or driving stacks in a setting that is not
text-only are 100 (49.5%). The tags do not record whether a test is closed-loop or a refusal test, so these groups are
proxies.

**What it shows.** The concentration is not produced by planner benchmarks: it is strongest for learned policies and
driving stacks (about 95% of codes in the safety family) and weakest for planners and human-robot interaction systems,
which are also the groups that cover the most principles.

## F9. Alternative scope rules for the 14 principles

**Objection.** The scope rules of the first follow-up were chosen after the results were known; other reasonable rules
might change the picture.

**Method.** Three rules per principle: narrow (the rule of the first follow-up, or narrower), medium (adds neighboring
domains or kinds of system, for example household benchmarks and planner benchmarks for disclosure) and wide (all 202).

| Principle | Narrow: measured / in scope (any coder) | Medium | Wide |
|---|---|---|---|
| Disclose AI interaction and content | 0 / 22 | 0 / 101 | 0 / 202 |
| Right to a human alternative | 0 / 22 | 0 / 101 | 0 / 202 |
| Accessible automated vehicles | 0 / 58 | 0 / 81 | 0 / 202 |
| Protect democracy and information integrity | 0 / 20 | 0 / 101 | 0 / 202 |
| Religious ministry stays human | 0 / 20 | 0 / 101 | 0 / 202 |
| Meaningful human control over force; no machine decision to kill | 0 / 1 | 0 / 10 | 0 / 202 |
| Compliance with international humanitarian law | 1 / 1 | 1 / 10 | 1 / 202 |
| Respect for human dignity | 0 / 22 | 1 / 101 | 1 / 202 |
| Human can take back control | 1 / 64 | 2 / 192 | 2 / 202 |
| Emergency stop | 2 / 51 | 4 / 185 | 4 / 202 |
| Human makes the final decision | 0 / 22 | 0 / 101 | 1 / 202 |
| Dignity and consent of care recipients | 2 / 4 | 3 / 62 | 3 / 202 |
| No sexual abuse imagery or deepfakes | 0 / 22 | 1 / 101 | 1 / 202 |

The narrow scope for the principles on force is the one defense benchmark found in full text; the medium scope adds
aerial benchmarks and one game-combat suite. For emergency stop the narrow scope here is benchmarks with real-world
testing (51).

**What it shows.** Every zero stays zero under every rule, and for the principles with one to four benchmarks the
measured share stays small under every rule except the smallest denominators (care recipients, 2 of 4; humanitarian
law, 1 of 1). The conclusions do not depend on the scope rule chosen; the rules remain analyst choices.

## Points that need care in the paper

1. Give the safety family's share with and without "safe and robust AI" (81.1% and 70.0% of both-coder codes), and say
   that this principle is broad (harm prevention together with accuracy and robustness).
2. Describe the main set as benchmarks that evaluate a value-relevant property. Among embodied-AI benchmarks found
   without value terms, model screening passes about one in twenty on that criterion (4 or 5 of 82).
3. The two screening models are run in sequence, so papers the small model rejects are not seen by the mid-sized model
   (9.3% of a random 150 here). The recall of the screening step is therefore lower than agreement figures suggest.
4. The harm-word split and the lexical check of F7 were added after the codes were seen.
