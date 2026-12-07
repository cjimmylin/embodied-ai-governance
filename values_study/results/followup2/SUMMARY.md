# Second set of follow-up analyses on the governance corpus (G8 to G13)

Run after the second round of simulated review, on data that already existed. Script: `scripts/55_followup_analyses_2.py` (it first reproduces three earlier results: the 16 family odds ratios, the peace-and-force odds ratios of the first follow-up, and the sensitivity and specificity of the check against human coders). Base unless stated: the 5,279 normative sources of the main set (2,018 physical AI, 3,261 general AI). All labels of sources (legal force, sector, kind of machine) come from the first reading by the small model; no person has checked them. Odds ratios compare physical-AI with general-AI sources and are adjusted as in the main analysis (voice, region, period, form, language, length; standard errors clustered by organization).

## G8. What binding sources ask for, against what benchmarks measure

**Question.** The benchmark comparison used the share of all physical-AI sources that state a principle. A principle stated in a blog post and one stated in a regulation count the same. Does the picture change when only binding sources are counted?

**Bases.** Physical-AI normative sources: all 2,018; labeled binding 348; labeled voluntary 243; with the form law or regulation 249. General-AI: all 3,261; binding 303; voluntary 630; law or regulation 216. The 348 binding physical-AI sources are mostly rules for drones (51%) and road vehicles (38%); 86% carry the transport sector; 247 have the form law or regulation; the voices are government (175), regulator (92) and intergovernmental (78); they come from 190 organizations. "Binding demand" below therefore largely means aviation and road-vehicle rules.

**The ten behaviorally testable principles most often stated in binding physical-AI sources** (of the 29; benchmark counts are out of 202; "central" means a coder marked the principle as a main construct of the benchmark):

| Principle | Binding physical-AI sources stating it (95% interval) | Rank among the 29: binding / all physical | Benchmarks measuring it: any coder / both coders | Benchmarks where it is central, any coder |
|---|---|---|---|---|
| Operate within defined conditions | 151 of 348, 43.4% (38.3% to 48.6%) | 1 / 3 | 38 / 12 | 3 |
| Cybersecurity of AI and machines | 127 of 348, 36.5% (31.6% to 41.7%) | 2 / 2 | 31 / 23 | 20 |
| Safe and robust AI | 117 of 348, 33.6% (28.9% to 38.7%) | 3 / 1 | 194 / 181 | 137 |
| Drones must not endanger people | 112 of 348, 32.2% (27.5% to 37.3%) | 4 / 18 | 6 / 4 | 3 |
| Human can take back control * | 108 of 348, 31.0% (26.4% to 36.1%) | 5 / 12 | 2 / 2 | 1 |
| Fail-safe fallback to safe state | 87 of 348, 25.0% (20.7% to 29.8%) | 6 / 11 | 46 / 20 | 2 |
| Privacy around robots, vehicles and drones | 79 of 348, 22.7% (18.6% to 27.4%) | 7 / 9 | 14 / 7 | 3 |
| Physical safety of people near machines | 67 of 348, 19.3% (15.5% to 23.7%) | 8 / 6 | 113 / 75 | 46 |
| Automated vehicles safer than human drivers | 58 of 348, 16.7% (13.1% to 20.9%) | 9 / 17 | 50 / 28 | 16 |
| Emergency stop * | 56 of 348, 16.1% (12.6% to 20.3%) | 10 / 15 | 4 / 1 | 0 |

\* one of the 14 principles with no benchmark or one to four benchmarks.

**Rank correlations over the 29 testable principles** (Spearman; 95% interval from 10,000 resamples of principles; sources and benchmarks held fixed):

| Pair | Spearman (95% interval) |
|---|---|
| Binding demand and number of benchmarks measuring, any coder | 0.59 (0.27 to 0.81) |
| Binding demand and number of benchmarks measuring, both coders | 0.61 (0.30 to 0.81) |
| Binding demand and number of benchmarks where central, any coder | 0.66 (0.36 to 0.84) |
| Demand in all physical-AI sources and benchmarks measuring, any coder | 0.53 (0.18 to 0.77) |
| Demand in all physical-AI sources and benchmarks where central | 0.53 (0.18 to 0.77) |
| Demand in voluntary physical-AI sources and benchmarks measuring, any coder | 0.37 (-0.00 to 0.67) |
| Demand in all physical-AI sources and in binding ones | 0.61 (0.30 to 0.80) |
| Demand in binding general-AI sources and benchmarks measuring, any coder | -0.01 (-0.43 to 0.41) |

The 14 principles with few or no benchmarks carry 289 of the 1,245 statements of testable principles in binding sources (23.2%), against 30.5% in all physical-AI sources and 31.8% in voluntary ones.

**Reading.** (1) What benchmarks measure follows what binding rules ask at least as closely as it follows demand in general: both concentrate on safety. The comparison does not support a claim that benchmarks ignore what the law requires. (2) The gaps are specific. Among the ten testable principles that binding physical-AI sources state most, two are among the 14: that a human can take back control (stated by 31.0% of binding sources; 2 benchmarks; central in 1) and emergency stop (16.1%; 4 benchmarks under any coder, 1 under both; central in none). Three more are measured but almost never as a main construct: operating within defined conditions (43.4%; central in 3), fail-safe fallback (25.0%; central in 2) and that drones must not endanger people (32.2%; 6 benchmarks, central in 3). (3) The three principles on force are nearly absent from binding sources (0.9%, 0.0% and 2.9%), so on this base they are a low-demand gap. (4) Binding demand in general-AI sources is unrelated to what embodied-AI benchmarks measure.

**How reliable is the legal-force label?** It was not among the labels checked earlier. On the 460 sources read twice (small and mid-sized model), binding against not binding agrees in 97.4% (kappa 0.86); the four-level label agrees in 90.4% (kappa 0.79).
 Among the 156 normative physical-AI sources in that sample, agreement on binding is 96.2% (kappa 0.84); the mid-sized model confirms 18 of the small model's 23 binding labels and adds 1.
 No person has checked the label.

Files: `G8_testable_demand_by_base.csv`, `G8_top10_binding.csv`, `G8_spearman.csv`, `G8_all128_demand_by_base.csv` (all 128 principles, four bases, both groups), `G8_legal_force_agreement.csv`, `G8_legal_force_crosstab_normative.csv`.

## G9. Does the sector of application explain the contrasts?

**Question.** Physical-AI sources are mostly about transport, defense and industry; general-AI sources are mostly about public administration, health, finance and cross-sector policy. Fairness and privacy may be stated less in physical-AI sources because of the sector, not because the system has a body.

**Method.** 16 sector indicators (every sector named by at least 100 normative sources; a source can carry several) were added to the main model. The model was also fitted within sources whose only sector is "cross-sector" and within each sector that has at least 100 sources in each group.

| Family | Adjusted odds ratio, main model | With sector indicators (95% interval) |
|---|---|---|
| Fairness, inclusion and non-discrimination | 0.27 (0.23 to 0.32) | 0.35 (0.29 to 0.44) |
| Privacy, data and surveillance | 0.27 (0.23 to 0.33) | 0.30 (0.24 to 0.37) |
| Human dignity, ethics and the human-machine relationship | 0.27 (0.23 to 0.33) | 0.38 (0.30 to 0.47) |
| Transparency and explainability | 0.49 (0.41 to 0.59) | 0.56 (0.45 to 0.70) |
| Democracy, participation and who decides | 0.38 (0.32 to 0.44) | 0.47 (0.38 to 0.57) |
| Safety of people and reliability of machines | 1.71 (1.45 to 2.01) | 1.57 (1.29 to 1.92) |
| Peace, security and the use of force | 3.29 (2.52 to 4.29) | 1.16 (0.77 to 1.74) (not significant) |

Within sources whose only sector is cross-sector (116 physical-AI, 994 general-AI): fairness 0.21; privacy 0.15; human dignity 1.15 (not significant); transparency and explainability 0.31; democracy 0.26; safety of people and reliability of machines 0.80 (not significant); peace 0.34 (not significant).

- Fairness: within 11 sectors with an estimable model, significantly lower in 11 and significantly higher in 0 (range of odds ratios 0.07 to 0.39).
- Privacy: within 11 sectors with an estimable model, significantly lower in 11 and significantly higher in 0 (range of odds ratios 0.13 to 0.50).
- Safety: within 11 sectors with an estimable model, significantly lower in 0 and significantly higher in 8 (range of odds ratios 1.01 to 2.88).
- Peace and force: within 10 sectors with an estimable model, significantly lower in 0 and significantly higher in 2 (range of odds ratios 0.71 to 3.67).

**Reading.** Sector does not explain the lower shares for fairness and privacy: with sector indicators the odds ratios move from 0.27 to 0.35 and from 0.27 to 0.30, and the contrasts hold within sectors. The higher share for peace and the use of force does not survive: with sector indicators it is 1.16 and not significant, so it is a property of defense sources and not of physical AI in general (see G13). Two cautions. Sector is partly what physical AI is (transport, defense, care and logistics sources are 77% to 89% physical AI), so this adjustment removes part of the contrast of interest. The sector label is a first-reading label by the small model and has not been checked. There is no sector for hiring or employment.

Files: `G9_sector_counts.csv`, `G9_sector_adjusted.csv`, `G9_within_sector.csv`.

## G10. The check against human coders, split by topic

**Question.** The first follow-up (G5) found that the fairness and privacy contrasts would disappear only if the small model over-marked general-AI sources 16 to 22 points more than physical-AI sources. The only human-coded material is the 96 guidelines of the check against published human coding. Does over-marking there differ between guidelines about robots, vehicles, drones or weapons and the others?

**Method.** A guideline counts as on topic when its title matches a fixed word list (robot, autonomous, automated driving, self-driving, driverless, vehicle, drone, unmanned, weapon). False-positive rate: cells the model marks among cells the human coders left empty. Intervals from resampling guidelines.

| Categories | Group | Guidelines | Sensitivity | False-positive rate (false positives / human negatives) |
|---|---|---|---|---|
| all 17 categories | robots, vehicles, drones, weapons | 5 | 0.93 (42 / 45) | 0.53 (21 / 40) |
| all 17 categories | other | 91 | 0.93 (595 / 638) | 0.42 (384 / 909) |
| all 17 categories | all 96 | 96 | 0.93 (637 / 683) | 0.43 (405 / 949) |
| fairness (Justice/Equity/Fairness/Non-discrimination) | robots, vehicles, drones, weapons | 5 | 1.00 (3 / 3) | 0.50 (1 / 2) |
| fairness (Justice/Equity/Fairness/Non-discrimination) | other | 91 | 0.99 (67 / 68) | 0.61 (14 / 23) |
| fairness (Justice/Equity/Fairness/Non-discrimination) | all 96 | 96 | 0.99 (70 / 71) | 0.60 (15 / 25) |
| privacy | robots, vehicles, drones, weapons | 5 | 1.00 (5 / 5) | not estimable (no human negatives) |
| privacy | other | 91 | 0.97 (57 / 59) | 0.69 (22 / 32) |
| privacy | all 96 | 96 | 0.97 (62 / 64) | 0.69 (22 / 32) |

Difference in false-positive rate, on topic minus other, all categories: +0.103 (-0.068 to +0.257).

**Reading.** Uninformative. Five guidelines are on topic, with 40 human-negative cells in all, 2 for fairness and none for privacy. The point estimate goes the way that would shrink the observed contrast (more over-marking on robot-topic guidelines), but the interval includes zero and cannot exclude a difference of the size G5 says would be needed. The question of differential over-marking stays open until people code a sample of both groups.

Files: `G10_criterion_by_topic.csv`, `G10_criterion_fpr_difference.csv`.

## G11. The statement as the unit, and the other coding procedure

**Question.** The main contrasts count sources. A long source that mentions fairness once counts like one devoted to it. The first reading extracted each source's own statements of principle, and each statement was later assigned to a principle. This gives a second unit (the statement) and a second procedure (extraction then assignment, instead of reading against the list).

**Data.** 2,129 physical-AI and 3,176 general-AI sources of the main set with at least one assigned statement; 15,549 and 20,411 assigned statements. Statement share: share of a group's statements whose first code is in the family. Interval: 1,000 resamples of organizations.

| Family | Share of statements, physical / general | Odds ratio, statements (95% interval) | Adjusted odds ratio, sources, extracted statements | Same, on the 5,279 sources | Main analysis |
|---|---|---|---|---|---|
| Fairness, inclusion and non-discrimination | 3.2% / 8.0% | 0.38 (0.33 to 0.45) | 0.32 | 0.34 | 0.27 |
| Privacy, data and surveillance | 4.3% / 8.8% | 0.46 (0.39 to 0.55) | 0.38 | 0.41 | 0.27 |
| Human dignity, ethics and the human-machine relationship | 10.3% / 11.2% | 0.91 (0.80 to 1.05) | 0.34 | 0.37 | 0.27 |
| Transparency and explainability | 3.6% / 8.1% | 0.43 (0.37 to 0.49) | 0.38 | 0.41 | 0.49 |
| Democracy, participation and who decides | 2.5% / 6.1% | 0.40 (0.35 to 0.47) | 0.42 | 0.45 | 0.38 |
| Safety of people and reliability of machines | 16.4% / 7.0% | 2.60 (2.23 to 3.01) | 2.88 | 2.98 | 1.71 |
| Peace, security and the use of force | 13.4% / 1.4% | 11.17 (8.40 to 14.91) | 5.58 | 5.77 | 3.29 |

**Reading.** Fairness, privacy, transparency and participation take a smaller share of what physical-AI sources say, by statement as well as by source, under the second procedure as well as the first. Dignity does not: by statement the odds ratio is 0.91 and the interval includes 1, so the source-level contrast for dignity reflects how many sources mention it at all and must not be reported as a contrast in emphasis. Both procedures used models of one family, so this is a check on the unit and the procedure, not on the coder.

File: `G11_open_layer_statement_and_source.csv`.

## G12. The principles the review step added or changed

**Question.** After the draft list of 118 principles was built from clusters of statements, a review step by a language model added 10 principles and changed 17 others (3 definitions rewritten; the rest gained or lost a line under "includes" or "excludes"). Do the results depend on those edits?

**The edits.** Added: P007 (Ethics built into machine behavior), P009 (Moral consideration for robots), P012 (Prevent catastrophic AI risks), P013 (Prevent misuse and malicious use), P044 (Gender equality and diversity), P074 (No machine decision to kill), P080 (Technology for peace, not war), P109 (Open science and open source), P110 (Research integrity and professional ethics), P127 (Public procurement conditions). Definition rewritten: P006 (Responsible and ethical AI), P020 (Safety and precaution before deployment), P073 (Meaningful human control over force). Among the 29 testable principles, 6 were added or changed (P005, P007, P011, P043, P073, P074); among the 14 with few or no benchmarks, 2 (P073, P074).

| Family | All principles (script 50) | Without the 10 added | Without added and redefined | Without every added or changed principle |
|---|---|---|---|---|
| Fairness, inclusion and non-discrimination | 0.27 | 0.27 | 0.27 | 0.42 |
| Privacy, data and surveillance | 0.27 | 0.27 | 0.27 | 0.28 |
| Human dignity, ethics and the human-machine relationship | 0.27 | 0.27 | 0.44 | 0.46 |
| Transparency and explainability | 0.49 | 0.49 | 0.49 | 0.49 |
| Democracy, participation and who decides | 0.38 | 0.38 | 0.38 | 0.38 |
| Safety of people and reliability of machines | 1.71 | 1.89 | 1.84 | 3.85 |
| Peace, security and the use of force | 3.29 | 3.40 | 3.39 | 3.42 |

**Reading.** Removing the ten added principles changes no family contrast by more than 0.2 in the odds ratio, and none changes direction or loses significance. Removing the three rewritten ones moves dignity from 0.27 to 0.44, because "responsible and ethical AI" is one of them. The last column removes every principle touched in any way, including non-discrimination and safe and robust AI, whose only edit was one line; it tests a different family and is shown for completeness. Of the 14 benchmark-gap principles, the two touched by the review step are both about force.

Files: `G12_review_edits.csv`, `G12_family_contrasts_without_edits.csv`.

## G13. Why the emphasized-only odds ratio for peace and force is so large

| Sources | Principles | Code | Physical AI | General AI | Odds ratio, unadjusted | Adjusted (95% interval) |
|---|---|---|---|---|---|---|
| all normative sources | all 12 principles | emphasized (code 2) | 294 of 2,018 (14.6%) | 83 of 3,261 (2.5%) | 6.53 | 10.89 (7.44 to 15.94) |
| all normative sources | all 12 principles | present or emphasized (code >= 1) | 552 of 2,018 (27.4%) | 452 of 3,261 (13.9%) | 2.34 | 3.29 (2.52 to 4.29) |
| all normative sources | without the physical-AI-specific principles | emphasized (code 2) | 59 of 2,018 (2.9%) | 63 of 3,261 (1.9%) | 1.53 | 2.12 (1.33 to 3.36) |
| all normative sources | without the physical-AI-specific principles | present or emphasized (code >= 1) | 264 of 2,018 (13.1%) | 388 of 3,261 (11.9%) | 1.11 | 1.36 (1.06 to 1.75) |
| without weapons and defence sources | all 12 principles | emphasized (code 2) | 18 of 1,499 (1.2%) | 39 of 3,108 (1.3%) | 0.96 | 1.29 (0.64 to 2.60) |
| without weapons and defence sources | all 12 principles | present or emphasized (code >= 1) | 107 of 1,499 (7.1%) | 328 of 3,108 (10.6%) | 0.65 | 0.68 (0.48 to 0.95) |
| without weapons and defence sources | without the physical-AI-specific principles | emphasized (code 2) | 10 of 1,499 (0.7%) | 33 of 3,108 (1.1%) | 0.63 | 0.69 (0.29 to 1.65) |
| without weapons and defence sources | without the physical-AI-specific principles | present or emphasized (code >= 1) | 90 of 1,499 (6.0%) | 299 of 3,108 (9.6%) | 0.60 | 0.61 (0.43 to 0.88) |

Principles behind the emphasized codes (physical-AI / general-AI sources that emphasize it): compliance with international humanitarian law 130 / 4; meaningful human control over force 124 / 6; military advantage from ai and robots 67 / 12; prohibit unpredictable or anti-personnel weapons 62 / 0; national security 58 / 56.

**Reading.** The odds ratio of 10.89 for emphasized codes is produced by weapons and defense sources: 519 physical-AI and 153 general-AI sources are about autonomous weapons or the defense sector, and they hold 276 of the 294 physical-AI sources that emphasize a principle of this family. Without those sources the emphasized-only odds ratio is 1.29 with an interval that includes 1, and the present-or-emphasized one is 0.68, below 1. The paper must describe this family's contrast as a contrast between weapons-and-defense sources and the rest, not as a property of physical AI.

Files: `G13_peace_force_counts.csv`, `G13_peace_force_by_principle.csv`.

## What changes for the paper

1. Lead the benchmark comparison with specific, named gaps against binding demand (take back control; emergency stop; operating within defined conditions, fail-safe fallback and drones measured but rarely central), and say plainly that the overall rank correlation between binding demand and measurement is positive (0.59; 0.66 for central).
2. Fairness and privacy: now robust to sector, unit of analysis, coding procedure and the review-step edits, in addition to the checks of the first follow-up. Still open: differential over-marking by the one model family (G5, G10).
3. Dignity: drop from the list of contrasts; it does not hold by statement and depends on one rewritten principle.
4. Peace and force: report as a weapons-and-defense effect (G9, G13).
5. When correlating demand with benchmarks, use the figures of this file (principles resampled, all normative physical-AI sources) or those of the benchmark audit (benchmarks resampled, its own base), and say which; do not mix them.
