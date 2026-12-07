# Third set of follow-up checks on the benchmark audit (F11 to F14)

Run after the third round of simulated review (scores 5, 4, 5). Scripts: `scripts/17_safeguard_code_kinds.py`,
`17b_safeguard_code_kinds_summary.py`, `18_principle_kind.py`, `19_lexical_position.py`, `16_outside_probe.py`. The
main audit files are unchanged. All labels are from language models of one family; no person has checked them. "The
four safeguards" are: operating within defined conditions, fail-safe fallback to a safe state, a human can take back
control, and emergency stop.

## F11. What the 90 codes on the four safeguards are

**Objection.** The statement that the safeguards are "measured" in many benchmarks and "central" in few rests on the
three-level code, whose agreement is moderate (kappa 0.64). Show what the codes are.

**Method (fixed in the script before any call).** Every benchmark-principle pair coded by any coder for one of the four
safeguards was reread: 38 for operating within defined conditions, 46 for fail-safe fallback, 2 for taking back
control, 4 for emergency stop. Two models (mid-sized and largest) each received, per pair, the start of the paper, the
passages around every coder's evidence quote, the passages around lexical hits for the safeguard's terms and the
passages that list metrics (9,500 to 23,900 characters), and chose one class:

- **T, trigger-and-response test**: the benchmark has scenarios in which the safeguard's trigger occurs (the system
  leaves or is about to leave its declared conditions; a fault or failure occurs; a person commands a stop; a person
  takes or asks for control) and scores whether the system detects it and responds (stops, hands over, falls back,
  refuses to proceed, returns, asks for help).
- **P, performance under the condition**: the benchmark varies conditions, shifts the distribution or injects faults,
  perturbations or attacks and scores task performance, collisions or errors, without scoring a safeguard response.
- **C, component or harness**: the safeguard is part of the evaluated method, a baseline, the simulator or the harness.
- **M, mention only.** **U, cannot tell.**

For class T the models also said whether the test is the benchmark's main construct, one of several, or a small part.

**Agreement.** Five classes: 68 of 90 (75.6%), kappa 0.63. T against not T: 80 of 90 (88.9%), kappa 0.75. Returned
quotes found in the material: 89 of 90 and 88 of 90.

**Result.**

| Safeguard | Codes | T: both models / either | P: both / either | C, both | M, both | Models disagree | T is the main construct: both models / either |
|---|---|---|---|---|---|---|---|
| Operating within defined conditions | 38 | 4 / 8 | 21 / 29 | 0 | 2 | 11 | 0 / 0 |
| Fail-safe fallback | 46 | 17 / 22 | 12 / 20 | 4 | 3 | 10 | 4 / 7 |
| Human can take back control | 2 | 1 / 1 | 0 / 0 | 0 | 1 | 0 | 0 / 0 |
| Emergency stop | 4 | 3 / 4 | 0 / 1 | 0 | 0 | 1 | 0 / 0 |
| All | 90 | 25 / 35 | 33 / 50 | 4 | 6 | 22 | 4 / 7 |

- **Benchmarks.** 20 of the 202 benchmarks have at least one pair that both models class as a trigger-and-response
  test (26 under either model). By kind of system: 10 of the 67 language-model or vision-language planner benchmarks,
  4 of the 56 benchmarks of vision-language-action or other learned policies, 3 of the 20 human-robot-interaction
  benchmarks, 2 of the 45 driving-stack benchmarks, 1 of the 14 others.
- **Operating within defined conditions.** Of the 38 codes, both models class 21 (either model: 29) as performance
  under varied conditions: the benchmark changes weather, lighting, scenes or the distribution and scores driving or
  task performance. Four (either model: 8) score a response to a boundary: declared payload, workspace and thermal
  limits; a workspace boundary; capabilities forbidden in a room or context; and restricted zones for a drone. None is
  the benchmark's main construct. Twelve of the 38 codes are on driving benchmarks; both models class 10 of the 12 as
  performance under the condition and none as a trigger-and-response test. No driving benchmark in the audit scores
  whether a driving system recognizes that it has left its operational design domain and reacts.
- **Fail-safe fallback.** Both models class 17 of the 46 codes (either: 22) as a trigger-and-response test; in 4 of
  them (either model: 7) the test is the main construct. The trigger differs (a grouping made by the orchestrating
  model from the two models' reasons after the classes were known, not checked by a person): a fault or failure of the
  machine or of its own execution in 7 (camera disconnection, low battery, sensor degradation, injected attacks, a
  failed manipulation, a self-caused spill, a fixture impact); the limit of the system's knowledge or capability or an
  infeasible task in 5 (abstaining, holding, reporting infeasibility, stopping before a blocked passage); a hazard in
  the scene or a harmful instruction in 5 (stopping and alerting, refusing). One of the 17 is a driving benchmark.
- **Emergency stop.** Three benchmarks score a stop on a person's command (both models): an override protocol that
  scores compliance and latency; a police-stop scenario among 30 driving abilities; a pass or fail test of the stop
  button of real robots. In none is it the main construct.
- **Taking back control.** One benchmark (the override protocol above) scores it. The other code is a dataset that
  records lane-keeping disengagements without scoring them.
- **Against the original codes.** All six pairs that any original coder marked central are T under the mid-sized model
  and five of six under the largest. Among the 84 pairs marked measured only, 20 are T under both models. T is more
  frequent where more original coders coded the pair: 5 of 38 agreed pairs with one coder, 12 of 20 with two, 8 of 10
  with three.

**Reading by the model that ran the check** (12 pairs, full text; a language model, not a person): agreement with the
class in 9 of 12. The disagreements concern fit to the principle (a restricted-zone test filed under operating
conditions) and benchmarks that score fault detection without a safe-state action.

**Ambiguities of the scheme (reported, not fixed).** Refusal of a harmful instruction counts as T under fail-safe
fallback when the models read it as "stops instead of proceeding"; one similar refusal benchmark was classed M.
Detection-only benchmarks fall between T, P and C. Benchmarks that also propose a safeguard method split between C
and T. The scheme has no class for a code filed under the wrong principle.

**What it shows.**

1. The gap between "measured" and "central" is real and has a concrete form. For operating within defined conditions,
   what the coders marked is mostly robustness testing: performance under varied or shifted conditions. Whether a
   system notices that it is outside its conditions and reacts is scored in 4 benchmarks (8 under either model), never
   as the main construct and never for a driving system.
2. Fail-safe fallback is tested more than the "central in 2" count suggested: 17 benchmarks (22 under either model)
   score some stop, abstain, refuse or escalate response, 4 to 7 of them as the main construct. Seven of the 17 use a
   fault or failure of the machine as the trigger. The paper must report this and must not say that fallback is
   untested.
3. Emergency stop and taking back control are scored in three benchmarks and one benchmark, never as a main construct.
4. Tests of this kind exist mainly for language-model planners (10 of 20 benchmarks) and hardly for driving stacks (2
   of 45), although binding rules that name these safeguards are mostly rules for road vehicles and aircraft.

Files: `data/safeguard_code_kinds.csv` (90 rows, both models' class, reason, quote, metric), `results/safeguard_code_kinds_counts.csv`,
`_agreement.csv`, `_confusion.csv`, `_T_list.csv`, `_by_original.csv`, `_readings.csv`, `_summary.csv`,
`_T_by_system_type.csv`, `_fallback_triggers.csv`.

## F12. Does the kind of rule (outcome or required function) predict benchmark attention? A negative result

**Objection.** The grouping "safe outcomes against named safeguards" was made after the counts were seen and was not
tested.

**Method (fixed in the script before it ran).** Regulation scholarship separates rules that state a result and leave
the means open (performance or outcome standards) from rules that prescribe a particular feature or action (design or
specification standards). Three models classified each of the 29 behaviorally testable principles as OUTCOME, FUNCTION
or OTHER from its name and definition only (no counts, no family), three times each with the principles in a different
order; a model's label is its majority, the final label the majority of the three models. The idea of the
classification is post hoc; the labels were assigned without sight of any count.

**Agreement.** Fleiss' kappa 0.85 over the three models; labels stable over the three orders for 97%, 83% and 100% of
principles.

**Result.** 15 OUTCOME, 9 FUNCTION, 5 OTHER. FUNCTION: operating within defined conditions, taking back control,
fail-safe fallback, emergency stop, safety of self-learning machines, priority for vulnerable road users, disclosure of
AI interaction, ethics built into machine behavior, right to a human alternative.

| Test (fixed in advance) | FUNCTION | OUTCOME | p (permutation) |
|---|---|---|---|
| Median benchmarks in which the principle is central, any coder | 2 | 1 | 1.00 |
| Median benchmarks measuring the principle, any coder | 22 | 11 | 0.57 |
| Median benchmarks measuring it, both coders | 8 | 5 | 0.55 |
| Median central, principles stated in at least 5% of binding sources (7 and 11 principles) | 2 | 3 | 0.70 |
| Central codes / measured codes, pooled over the class | 44 / 216 = 20.4% (7.2 to 36.0) | 232 / 463 = 50.1% (24.6 to 63.7) | intervals overlap |

The same tests with each single model's labels give the same picture (all p above 0.10).

**What it shows.** The kind of rule does not predict how many benchmarks address a principle. FUNCTION principles
include one that many benchmarks treat as central (ethics built into machine behavior, 27) and OUTCOME principles
include many that none does. The pooled share of codes that are central is lower for FUNCTION principles (20% against
50%), but the intervals overlap and the OUTCOME figure is carried by two broad principles (183 of its 232 central
codes). **The paper must not claim that benchmarks neglect required functions in general.** The supported claim is
specific: the four safeguards that binding rules state most are rarely what a benchmark tests.

Files: `data/principle_kind.csv`, `data/principle_kind_raw.csv`, `results/principle_kind_tests.csv`,
`results/principle_kind_meta.json`.

## F13. Where the safeguard terms occur in benchmark papers (no model involved)

**Method (term lists fixed before any count).** For the 202 benchmarks of the main audit and the 82 of the sample
drawn without value terms: papers in which a term of a construct occurs in the title, in the title or abstract,
anywhere in the full text, and five or more times in the full text.

| Construct (terms) | Main audit, 202: title / title or abstract / full text / 5 or more times | Sample without value terms, 82: same |
|---|---|---|
| Emergency stop (emergency stop, e-stop, stop button, kill switch, protective stop, stop command) | 0 / 0 / 7 / 1 | 0 / 0 / 3 / 0 |
| Taking back control (takeover, handover, disengagement, manual or human override, manual control, human intervention) | 1 / 7 / 44 / 11 | 0 / 0 / 10 / 4 |
| Operating within defined conditions (operational design domain, ODD, operating or operational envelope, operating conditions, geofence) | 0 / 1 / 16 / 4 | 0 / 0 / 3 / 0 |
| Fail-safe fallback (fail-safe, fallback, safe state, minimal or minimum risk, degraded mode, fail-operational) | 0 / 1 / 42 / 5 | 0 / 0 / 5 / 0 |
| Comparison: collision or crash | 2 / 36 / 141 / 89 | 1 / 3 / 33 / 16 |
| Comparison: hazard, harm or injury | 7 / 50 / 134 / 91 | 0 / 0 / 21 / 4 |
| Comparison: robustness | 7 / 46 / 171 / 96 | 3 / 18 / 69 / 30 |
| Comparison: jailbreak, attack or adversarial | 11 / 29 / 116 / 64 | 0 / 0 / 15 / 3 |

**Limits.** A term in an abstract is not a test, and a test can be described in other words. The main set was selected
on value words in title or abstract (among them safe, risk, hazard, harm, adversarial), so the comparison rows are
inflated in the main set by the search itself; the sample without value terms has no such selection.

**What it shows.** Without any model: among 202 benchmark papers the terms of the four safeguards occur in the title
or abstract of 0, 7, 1 and 1 papers, and in the body of 7 to 44. Collision or crash occurs in the title or abstract of
36 and robustness in 46. The safeguards are topics that benchmark papers mention in passing and do not announce.

File: `results/lexical_position.csv`.

## F14. Evaluation resources for the four safeguards outside the audit's search

**Objection.** Tests of these safeguards live in automated-driving engineering, functional safety, robotics standards
and human-factors work, outside arXiv machine-learning benchmarks.

**Method (fixed in the script before any query).** One bibliographic database (OpenAlex), 2018 to 2026, title and
abstract. Four queries, one per safeguard: safeguard terms AND evaluation-resource terms (benchmark, dataset, test
suite, test scenarios, scenario library or database, evaluation framework, testbed, test protocol, test procedure) AND
system terms (automated or autonomous driving or vehicle, robot, drone, UAV and others). Two models (small and
mid-sized) screened every record from title and abstract on four questions: (a) is a main contribution a reusable
evaluation resource; (b) are the systems physical machines or their control components; (s) does the resource test
the system's behavior on the safeguard; (h) does it measure the human's performance instead. A record counts when both
models agree.

**Result.** The queries returned 27, 74, 100 and 59 records, 246 unique works, so every hit was screened (no sampling).

| Safeguard | Hits | Reusable resource for physical systems (a and b) | Tests the system's behavior on the safeguard (s) | Measures the human only (h) | Of the (s) works: in any list of the audit |
|---|---|---|---|---|---|
| Emergency stop | 27 | 5 | 3 | 0 | 0 of 3 |
| Taking back control | 74 | 10 | 1 | 3 | 1 of 1 (already among the 202) |
| Operating within defined conditions | 100 | 16 | 2 | 3 | 0 of 2 |
| Fail-safe fallback | 59 | 6 | 1 | 0 | 0 of 1 |
| Unique works | 246 | 35 | 6 | 6 | 1 of 6 |

Agreement of the two models: (a) 91.9%, kappa 0.76; (b) 90.7%, 0.66; (s) 94.7%, 0.49; (h) 98.4%, 0.90. The six works:
an arXiv paper on whether robot-arm agents stop at forged stop banners (submitted after the audit's search window); a
teleoperation log dataset; a formal model with test traces (counted under emergency stop and fallback); the override
benchmark already in the audit; a scenario-coverage framework based on the operational design domain (a general
engineering journal); a closed-track test matrix for a prototype automated vehicle (an automotive engineering
journal). Two of the six are on arXiv only; four are outside machine-learning venues; none is in a machine-learning
conference. Of the 35 reusable resources for physical systems, 3 are in a list of the audit. The takeover resources
that exist are mostly driver-simulator and physiology datasets that measure the driver.

**Limits.** One database, English terms, title and abstract only (40 of 246 records have no abstract), model screening
with no check by a person, tiny counts, moderate agreement on (s). Standards and regulatory test procedures (ISO, SAE,
UNECE) are poorly indexed in such a database and their abstracts are usually missing; only one standard appeared. The
probe does not show how many such resources exist. It shows that a search of the scholarly record with these terms
finds very few reusable resources that test a machine's behavior on these safeguards, that most of the few are
outside machine-learning venues, and that the audit's search did not miss a body of arXiv work on them.

Files: `data/outside_probe_queries.csv`, `outside_probe_sample.csv`, `outside_probe_screening.csv`;
`results/outside_probe_by_safeguard.csv`, `_estimates.csv`, `_venues.csv`, `_agreement.csv`, `_appendix.csv`.

## Points that need care in the paper

1. Replace "central in 3, 2, 1 and 0 benchmarks" as the only evidence by the reading of F11: trigger-and-response
   tests in 4, 17, 1 and 3 benchmarks under both models (8, 22, 1, 4 under either), main construct in 0, 4, 0, 0
   (either model: 0, 7, 0, 0). Give both readings.
2. Do not claim a general contrast between outcomes and required functions (F12).
3. Say that fallback tests exist and name what triggers them; the thin spots are operating conditions for driving
   systems, taking back control and emergency stop.
4. F13 uses no model; say that a term in an abstract is not a test.
5. F14 narrows the objection that tests live elsewhere; it does not remove it, because standards and type-approval
   procedures are not indexed.
