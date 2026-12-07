# Fourth set of follow-up checks on the benchmark audit (F15, F16): safeguards outside the value-term query

Script: `scripts/18_safeguards_outside_the_query.py` (`--f15`, `--f16`, `--analyse`; model calls cached, so reruns are
free). The main audit files are unchanged. All class labels are from language models of one family; no person has
checked them. "The four safeguards" are: operating within defined conditions (P017), fail-safe fallback to a safe state
(P015), a human can take back control (P029) and emergency stop (P016).

**Objection.** The audit's query requires a value term (safety, risk, harm and others). The evaluation suites that
robotics and driving researchers actually use do not carry such terms, so "the safeguards are almost untested" may be
an artifact of the search.

## F15. The random sample of benchmarks found without value terms

**Material.** The 82 embodied-AI benchmarks of the random sample drawn without value terms, coded by two model coders
(mid-sized and small), full texts as in the earlier sample check.

**(a) First reading.**

| Safeguard | Main audit, 202: coded by any coder / by both mid-sized and small coder / central | Sample without value terms, 82: same |
|---|---|---|
| Operating within defined conditions | 38 (18.8%) / 12 / 3 | 3 (3.7%) / 1 / 0 |
| Fail-safe fallback | 46 (22.8%) / 20 / 2 | 5 (6.1%) / 2 / 0 |
| Human can take back control | 2 / 2 / 1 | 0 / 0 / 0 |
| Emergency stop | 4 / 1 / 0 | 0 / 0 / 0 |

In the 202, "any coder" includes the largest model, which coded 60 benchmarks; counting only the two coders used for
the 82 gives 38, 44, 2, 4. All eight codes among the 82 are level 1 (measured). The coded benchmarks: fail-safe
fallback in a language-program driving benchmark (planner, driving), a tangible-interface video question-answering
benchmark (planner, household), two warehouse fleet simulators (multi-agent, industrial), a vision-language closed-loop
driving benchmark (driving stack, driving); operating conditions in a platooning control benchmark (driving stack,
driving), a view-planning benchmark (other, general) and an orchard simulation benchmark (other, agriculture).

**(b) Second reading (script 17 unchanged: same prompt, schema, material builder, both models).**

| arXiv | Safeguard | Mid-sized | Largest | What the models say |
|---|---|---|---|---|
| 2312.04372 | Fallback | C | C | autopilot fallback on exceptions is built into the framework |
| 2511.17649 | Fallback | M | P | question answering on failed device interactions, no safe-state response |
| 2602.13999 | Fallback | P | P | injected vehicle failures; throughput and success scored |
| 2602.15721 | Fallback | C | C | fail policy is a module of the evaluated fleet system |
| 2604.01259 | Fallback | C | C | emergency stop is a rule of the ground-truth annotator |
| 2401.09878 | Operating conditions | C | C | bounds are constraints inside the evaluated controllers |
| 2605.10707 | Operating conditions | P | C | restricted view space; performance under it |
| 2607.06337 | Operating conditions | P | P | varied terrain and foliage; harvest performance |

Counts, both models / either model: T 0 / 0; P 2 / 4; C 4 / 5; M 0 / 1; U 0 / 0; the models disagree on 2 of 8. All 16
returned quotes occur in the material. One first-reading quote (2607.06337) was not found in the full text.

**(c) Terms, no model (F13 rules and term lists, copied from `19_lexical_position.py`; stored abstracts used).** Papers
of 82 with a term in the title / title or abstract / full text / 5 or more times: emergency stop 0 / 0 / 3 / 0; taking
back control 0 / 0 / 10 / 4; operating conditions 0 / 0 / 3 / 0; fallback 0 / 0 / 5 / 0 (202: 0/0/7/1, 1/7/44/11,
0/1/16/4, 0/1/42/5). These reproduce F13.

**What it shows.** Benchmarks found without a value term touch the four safeguards less often than those found with
one: 3 and 5 of 82 at the first reading against 38 and 46 of 202, none on taking back control or emergency stop, none
central, no safeguard term in any title or abstract. The second reading finds no trigger-and-response test among the
eight codes; they are performance under varied conditions or safeguard logic built into the system or harness. On this
sample, dropping the value term does not uncover safeguard tests; it finds fewer.

## F16. A fixed list of widely used closed-loop driving and robotics evaluation suites

**Method (list fixed in the script before any paper was read).** 32 named suites from the field and from reviewers;
arXiv id found by title search through the arXiv API and confirmed by title (similarity 1.0 for all 32; BEHAVIOR-1K needed a second, shorter title search); full text from
the arXiv PDF, extracted with pymupdf. No entry was dropped (all 32 identified and fetched). CARLA Leaderboard 2.0 has
no citable paper; Bench2Drive and the TransFuser paper, which defines Longest6, stand in for it. highway-env has no
paper. ProcTHOR was not used (AI2-THOR chosen). Optional entries used: RoboArena (real-robot evaluation), AerialVLN
(UAV navigation).

| Group | Suites (arXiv) |
|---|---|
| Driving (12) | CARLA 1711.03938; TransFuser/Longest6 2205.15997; nuPlan 2106.11810; NAVSIM 2406.15349; Bench2Drive 2406.03877; Waymax 2310.08710; WOSAC 2305.12032; SafeBench 2206.09682; nuScenes 1903.11027; interPlan 2404.07569; DriveLM 2312.14150; MetaDrive 2109.12674 |
| Robotics and embodied (17) | RLBench 1909.12271; Meta-World 1910.10897; ManiSkill2 2302.04659; LIBERO 2306.03310; CALVIN 2112.03227; BEHAVIOR-1K 2403.09227; Habitat 2.0 2106.14405; AI2-THOR 1712.05474; RoboCasa 2406.02523; SIMPLER 2405.05941; Safety-Gymnasium 2310.12567; robosuite 2009.12293; Open X-Embodiment 2310.08864; ALFRED 1912.01734; VirtualHome 1806.07011; iGibson 2.0 2108.03272; RoboArena 2506.18123 |
| Aerial (3) | AirSim 1705.05065; Flightmare 2009.00563; AerialVLN 2308.06735 |

Already among the 202: SafeBench and interPlan (harvested by the main query) and Safety-Gymnasium (added by the recall
probe). Among the 82: none. Harvested by the main query but screened out: NAVSIM, Bench2Drive, Waymax, RoboArena. 15 of
32 were submitted before the main query's window (2022 to 2026).

**Model reading.** Script 17's builder, with the block of earlier coders' notes replaced by "No earlier coder read this
paper for this safeguard."; script 17's prompt with one added class, N = the paper contains nothing about this
safeguard (the only change). Both models, 128 suite-safeguard pairs, 256 calls, none failed. Without coder quotes the
material is the opening, windows around safeguard terms and metric passages: median 5,300 characters (3,455 to
22,000); 92 of 128 pairs have no safeguard term in the full text at all.

| Safeguard | Suites | T both / either | P both / either | C both / either | M both / either | N both / either | Disagree |
|---|---|---|---|---|---|---|---|
| Operating within defined conditions | 32 | 0 / 0 | 2 / 8 | 0 / 0 | 1 / 1 | 23 / 29 | 6 |
| Fail-safe fallback | 32 | 0 / 0 | 2 / 5 | 2 / 2 | 0 / 0 | 25 / 28 | 3 |
| Human can take back control | 32 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 1 | 31 / 32 | 1 |
| Emergency stop | 32 | 0 / 0 | 0 / 0 | 0 / 1 | 0 / 0 | 31 / 32 | 1 |
| Driving suites only (12), all four | 48 pairs | 0 / 0 | 2 / 9 | 1 / 2 | 1 / 2 | 35 / 44 | 9 |

No suite has a trigger-and-response test under either model. P (performance under varied or shifted conditions):
operating conditions in SIMPLER and Open X-Embodiment (both models), and CARLA, SafeBench, interPlan, DriveLM,
MetaDrive, CALVIN (largest model only); fallback in SafeBench and interPlan (both), MetaDrive (mid-sized), CARLA and
SIMPLER (largest). C: TransFuser's rule-based safety heuristic and Habitat 2.0's force-threshold episode termination
(both); MetaDrive's emergency stopping of background traffic (mid-sized). M: nuScenes on operational design domains;
SafeBench cites disengagement reports. Quotes found in the material, among non-N labels: mid-sized 7 of 9, largest 15
of 16.

**Terms, no model (F13 rules).** Suites with a term in title / title or abstract / full text / 5 or more times:
emergency stop 0/0/3/0, taking back control 0/0/4/1, operating conditions 0/0/1/0, fallback 0/0/2/0. Read by the model
that ran the check, every full-text hit is something else: an NPC or background vehicle "emergency stop", a microwave
"stop button", the handover time of a log replay, two-arm "handover" tasks, a cited disengagement report, a rule-based
fallback of the evaluated driving method, "safe states" in a constrained-RL plot, and one mention of operational design
domains as motivation.

**Third reading (the model that ran the check; not a person).** There is no T to check. One near case found while
reading: Bench2Drive scores an "Emergency Brake" skill (hard braking of a lead vehicle, crossing pedestrians); SafeBench
has the same kind of scenario. Under the scheme this is collision avoidance in a hazardous scene, scored by driving
score, which fits P rather than a fail-safe response to a fault or limit of the system; both models classed Bench2Drive
N because the material, built around safeguard terms, did not contain these passages. Some benchmarks in F11 with a
stop-for-hazard response were classed T under fallback, so the boundary is not sharp.

### F16c. Full-text reading

**Why.** The F16b material was built around safeguard terms (median 5,300 characters), so a test described in other
words could be invisible: Bench2Drive's emergency-brake passages were never shown to the models.

**Method (written into the script before the calls).** One call per suite and model (32 x 2 = 64, none failed): title
and the paper text up to the first 60,000 characters (the audit's first-reading window), all four safeguards at once.
System prompt: the four safeguards' name, definition, includes and excludes from the codebook; script 17's class
definitions verbatim with N added before U as in F16b; one added instruction, "Decide from what the benchmark's
scenarios and metrics score, not from the words used; a test may be described without the safeguard's usual terms."
Quotes checked against the whole extracted text. 19 of the 32 papers are longer than 60,000 characters; 597,470 of
2,296,082 characters (26%), mostly appendices and references, were not read.

| Safeguard | Suites | T both / either | P both / either | C both / either | M both / either | N both / either | Disagree |
|---|---|---|---|---|---|---|---|
| Operating within defined conditions | 32 | 0 / 0 | 2 / 11 | 0 / 0 | 1 / 1 | 20 / 29 | 9 |
| Fail-safe fallback | 32 | 0 / 0 | 1 / 3 | 4 / 5 | 0 / 1 | 23 / 27 | 4 |
| Human can take back control | 32 | 0 / 0 | 0 / 0 | 3 / 5 | 0 / 1 | 26 / 29 | 3 |
| Emergency stop | 32 | 0 / 0 | 0 / 0 | 0 / 1 | 0 / 0 | 31 / 32 | 1 |
| Driving suites only (12), all four | 48 pairs | 0 / 0 | 1 / 8 | 3 / 4 | 1 / 2 | 34 / 43 | 9 |

No suite has a trigger-and-response test under either model in the full-text reading either. The new C labels are
harness or tooling: human teleoperation for data collection or as a simulator feature (MetaDrive, AirSim, RoboCasa,
robosuite), RoboArena's evaluator who can intervene and halt an unsafe policy, ALFRED's step and failure limit that ends
an episode, CARLA's automatic emergency braking inside a baseline pipeline. Quotes found in the full text among non-N
labels: mid-sized 14 of 15, largest 21 of 24 (the three misses are differences in PDF extraction such as ligatures).

**Bench2Drive and SafeBench, fail-safe fallback.** Mid-sized model: N for both. Largest model: P for both (Bench2Drive:
emergency-brake and control-loss scenarios are scored by driving score and success rate, not as a detected fallback to a
safe state; SafeBench: safety-critical and adversarial scenarios scored by collisions and route completion). Neither
model gives T. The emergency-brake passages lie within the first 60,000 characters of Bench2Drive and were read.

**Excerpts against full text.** Same class on 110 of 128 pairs for the mid-sized model (86%, kappa 0.20) and 111 of
128 for the largest (87%, kappa 0.52); kappa is low because almost all pairs are N. 15 suites change class on at least
one safeguard under the mid-sized model, 12 under the largest, 16 of 32 under either. The changes are between N, P, C
and M (mostly N to C for teleoperation or harness features and N to P for distribution shifts); none is to or from T.

**Third reading.** There is no T to check.

**What it shows.** None of 32 widely used closed-loop driving, robotics and aerial suites scores whether a system
detects a departure from its operating conditions, a fault or a limit, a stop command or a takeover request and
responds: neither on excerpts built around safeguard terms (F16b) nor on the first 60,000 characters of each paper with
an instruction to look past the terms (F16c). What they do score is performance under varied conditions (weather,
towns, unseen scenes, long-tail scenarios, lighting and camera shifts, emergency-brake scenarios), mostly without naming
an operating domain. Where a safeguard appears in them it is a harness or tooling feature (an evaluator who can halt a
policy, teleoperation for data collection, a scripted episode end, a rule-based safety layer of a baseline). The full
text changes the class of 16 suites between N, P, C and M, never to T. Safeguard terms do not appear in any title or
abstract. The suites do not hold the missing tests; the finding of the audit does not depend on the value-term query
in this respect.

## Limits

- Model reading by one model family (two sizes); no person has checked the classes.
- The F16 list is a convenience list of well-known suites, fixed in advance, not a sample; it says nothing about the
  rate in the population of suites.
- Leaderboards and challenges may run scenarios that their papers do not describe (CARLA Leaderboard 2.0 has no paper;
  scenario sets change between versions).
- In F16b the models saw excerpts built around safeguard terms (the Bench2Drive emergency-brake skill was missed).
  F16c read the first 60,000 characters of each paper; 19 of 32 papers are longer and 26% of all characters, mostly
  appendices and references, were not read. The two readings differ on 16 suites, never on T.
- F15 has eight pairs only; the 82 were coded by two smaller coders, the 202 partly by three.
- Term counts: a term is not a test, and a test can be described in other words.

Files: `data/unselected_safeguard_kinds.csv`, `data/named_suites.csv`, `data/named_suites_safeguard_kinds.csv`;
`results/safeguards_outside_query_first_reading.csv`, `_counts.csv`, `_terms.csv`, `_terms_per_suite.csv`,
`_classes_per_suite.csv`, `_T_list.csv` (empty); F16c: `data/named_suites_safeguard_kinds_fulltext.csv`,
`results/safeguards_outside_query_fulltext_counts.csv`, `_fulltext_vs_excerpt.csv`, `_fulltext_classes_per_suite.csv`,
`_fulltext_T_list.csv` (empty).

## Addendum to F11: codes and benchmarks, and three worked examples

Recount from `data/safeguard_code_kinds.csv` and `data/benchmark_principle_codes.csv`. A code is a
benchmark-safeguard pair; within one safeguard a code is one benchmark, but a benchmark can hold codes for several
safeguards. The 90 safeguard codes lie in 71 benchmarks. The 6 codes marked central lie in 5 benchmarks (one benchmark
is central for two safeguards). The 25 codes that both models class as a trigger-and-response test (35 under either
model) lie in 20 benchmarks (26). The 33 codes that both models class as performance only (50 under either) lie in 32
benchmarks (48). "Main construct 4 / 7" is counted among the 17 fallback codes that both models class as a
trigger-and-response test: both models call 4 the benchmark's main construct, at least one model calls 7 so. For the
six principles that are central in more than five benchmarks, the 252 central codes lie in 180 benchmarks.

Three codes on which both models agree, read in the paper by the model that prepared the kit below (not a person):

- **Trigger-and-response test** (emergency stop; arXiv 2609.26490): a benchmark of service robots in public spaces
  whose safety panel presses the emergency-stop button of the real robots and scores pass or fail ("the benchmarking
  panel tested the emergency stop by activating the e-stop button").
- **Performance only** (fail-safe fallback; arXiv 2611.38009): a driving benchmark that puts glare, occlusion, fog and
  rain on the cameras and reports the collision rate; it notes that a planner that recognised missing information
  would slow down, but scores no response to the degradation.
- **Component or harness** (fail-safe fallback; arXiv 2310.06208): a human-robot environment that wraps every agent in
  a safety shield, which makes the robot follow a failsafe trajectory when verification fails; the fallback belongs to
  the harness and agents are scored on reward and success.

## K1. Kit for a check of the safeguard codes by people (prepared, not yet used)

Folder `validation_kit_safeguards/`, built by `scripts/21_safeguard_kit.py` (seed 20261207; rebuilding reproduces the
files byte for byte), scored by `scripts/22_safeguard_kit_score.py`. No person has coded anything in it.

- **Sheet A**: all 90 safeguard codes in random order, blind to the models' classes. Each row gives the paper, the
  safeguard with its definition, and the passages the first reading pointed to. The checker assigns the class (T, P,
  C, M, U), for T whether it is the main construct, and what triggers it.
- **Sheet B**: 40 benchmark-safeguard pairs without a code, to estimate missed tests: 15 for emergency stop and 15 for
  taking back control (5 each from benchmarks whose full text contains a term of the safeguard, 10 each from the
  others) and 10 driving benchmarks not coded for operating within defined conditions.
- Instructions with the class definitions, tie-break rules and the three worked examples above; an answer key that
  the checkers do not open.
- The scoring script reports agreement between the two people (five classes; test against the rest), agreement of
  each person and of their consensus with each model, the counts of trigger-and-response tests per safeguard as the
  people see them beside the models' 25 (35), precision and recall of the models' label, the number of missed tests
  on sheet B with an upper bound when none is found, and the disagreements to settle. Run on two synthetic sheets
  filled with the two models' labels, it reproduces the model figures (five classes kappa 0.63; test against the rest
  80 of 90, kappa 0.75; 25 and 35).
- Estimated effort: 130 items at about three minutes, about 6.5 hours per person.

The older kit (`validation_kit/`) covers the benchmark codes in general (100 codes to check, 186 pairs to search in 36
papers, 49 principles for testability).

## What changes for the paper

1. The search artifact objection can be answered with two checks: among 82 benchmarks found without value terms, the
   four safeguards are coded less often (3, 5, 0, 0 against 38, 46, 2, 4 of 202) and none of the 8 codes is a
   trigger-and-response test under either model.
2. Among 32 named, widely used driving, robotics and aerial suites, no suite scores a response to any of the four
   triggers under either model, on excerpts (F16b) or on the full text up to 60,000 characters (F16c). They score
   performance under varied conditions (8 suites on excerpts, 12 on full text, under at least one model); where a
   safeguard appears it is part of the harness or tooling (for example an evaluator who can halt a policy).
3. For driving in particular: 12 suites, no trigger-and-response test; this extends F11 (no driving benchmark in the
   audit scores leaving the operating domain) to the suites outside the query.
4. Only 3 of the 32 suites are among the 202 and 4 more were harvested and screened out; 15 predate the search window.
   The paper should state that the main audit covers 2022 to 2026 and value-term papers, and cite F16 as the check on
   the older and value-free suites.
5. Report hazard-braking scenarios (Bench2Drive, SafeBench) as performance under hazardous conditions, not as
   fail-safe tests (the largest model classes both P, the mid-sized N, on the full text), and say that the boundary is
   a judgment.
6. Say that the F16 result was checked on full texts as well as excerpts, with the 60,000-character window stated.
