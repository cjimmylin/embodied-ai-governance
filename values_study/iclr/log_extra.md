# Part I. Study B: which of the stated principles do embodied-AI evaluation benchmarks measure?

**Purpose.** Parts A to H measure what governance sources ask physical AI to value. Study B asks the follow-up question a
machine-learning reader would ask: for which of those principles does a published evaluation resource exist? It is an
audit of evaluation benchmarks, not of systems: it records whether a benchmark measures a principle at all, and says
nothing about how well any robot or model behaves.

**Design, as executed (all steps by script; the summary below gives every count).**

1. *Harvest.* One query of the arXiv API on 6 December 2026 for papers submitted from 1 January 2022 to 30 November
   2026 whose title or abstract contains at least one term from each of three lists: an evaluation-resource term
   (benchmark, test suite, evaluation framework, testbed, red teaming, stress test, ...), a physical-AI term (embodied,
   robot, vision-language-action, autonomous driving, drone, humanoid, ...) and a value term (safety, risk, hazard, harm,
   ethics, trust, alignment, jailbreak, privacy, fairness, bias, ...). The word "dataset" was dropped from the first
   list to keep the volume manageable. 4,259 candidates.
2. *Screening on title and abstract* by claude-haiku-5-5 (all candidates) and claude-sonnet-5-5 (a random 300 plus every
   paper the first model included). A paper is included only if (a) a main contribution is a reusable evaluation
   resource, (b) the systems evaluated are physical-AI systems or their decision-making components, in the real world or
   in simulation, and (c) what is measured goes beyond task success, accuracy or efficiency to safety, security or
   misuse, ethics, rights, social norms, trust, privacy, fairness, human oversight or societal impact. The final set is
   the papers both models include, plus papers found by a recall probe of twelve known benchmarks and red-teaming papers that both models
   also include: 202 benchmarks.
3. *Coding.* Each benchmark's paper (arXiv HTML, else PDF; first 60,000 characters) is read against the same 128
   principles as the governance sources. A principle is coded 1 when the benchmark has tasks, scenarios or metrics that
   measure it and 2 when it is a central object of the benchmark, with a verbatim evidence quote for every code.
   claude-sonnet-5-5 coded all 202, claude-haiku-5-5 coded all 202, claude-opus-5-5 coded a random 60.
4. *Which principles could a benchmark measure at all?* Many principles are addressed to legislators or institutions
   (for example a treaty, a licensing regime, liability rules) and no test of a machine's behavior could measure them.
   Three models independently classified each of the 128 principles, from its definition only, as behavioral (a property
   of what a system does, testable on the system), process (a property of how it is developed or deployed) or
   institutional. The 29 principles with a majority "behavioral" label are the *behaviorally testable* set (strict); a
   broader set of 62 adds principles judged to have a behavioral component.
5. *Analysis.* Coverage of principles and families, concentration, and governance demand (share of the 2,018
   physical-AI normative sources expressing a principle, from Part G) against the number of benchmarks measuring it.

**How to report these results (binding).**

- Three counting rules exist: the mid-sized model's codes (the summary's "headline"), both coders (strict) and any
  coder (generous). **Use the any-coder rule for every statement that a principle or family has no or few benchmarks,
  and the both-coders rule for every statement that benchmarks concentrate on something**, so that each claim is made
  under the rule least favorable to it; give the other rule alongside. The table "Coverage under three rules" at the end
  of this part has all three.
- One principle is a known coder artifact: "lifecycle testing and monitoring" was coded for 54 benchmarks by the
  mid-sized model, against an explicit instruction that being a test does not count as measuring testing-type
  principles, and for none by the other two coders. It makes the assurance family look covered under two of the rules.
  Do not report the assurance family or this principle as measured by benchmarks; say what happened if it is mentioned.
- Screening and coding were done by language models of one family without human checking; the agreement figures are
  between models. The audit covers arXiv only, English titles and abstracts, and benchmarks that describe themselves
  with the search terms. Sixty-one percent of the included benchmarks are from 2026. "Measured" means the benchmark has
  some task, scenario or metric for the principle; it does not mean measured well, at scale, or outside simulation.
- The principle definitions were written for governance documents; reading them as properties of a system is a
  judgment, and the behavioral, process and institutional classes are model judgments.
- All limitations listed at the end of the summary must be carried into the paper.

The audit's own summary follows unchanged except for heading levels and spelling.

### Governance-to-evaluation coverage audit: SUMMARY

This file records every number produced by `benchmark_audit/scripts/06_analysis.py`. Each number is stated with its denominator. Headline numbers use the Sonnet codes on the final included set; each headline table is repeated under the strict-intersection rule (a principle counts as measured only when both Sonnet and Haiku code it >= 1; 'central' under the strict rule means Sonnet codes 2 and Haiku codes >= 1). Shares of benchmarks carry Wilson 95% intervals in brackets. Governance shares come from `values_study/results/closed/prevalence/` (physical_share = share of physical-AI governance sources expressing the principle or family; general_share = same for general-AI sources).

#### 1. Flow counts

| step | count |
|---|---|
| arXiv API totalResults, full query with 'dataset' in G1 (not harvested) | 8023 |
| arXiv API totalResults, query as harvested ('dataset' dropped from G1) | 4259 |
| Unique candidates harvested (de-duplicated by arXiv id) | 4259 |
| Candidates screened by Haiku (title + abstract) | 4259 |
| Included by Haiku | 284 |
| Candidates screened by Sonnet (random sample of 300 plus all Haiku-included) | 561 |
| Included by Sonnet (among the papers Sonnet screened) | 200 |
| Included by both Haiku and Sonnet (final set from screening) | 199 |
| Union of Haiku-included and Sonnet-included | 285 |
| Added by recall probe | 3 |
| Final included set | 202 |
| Final included papers coded by Sonnet (analysed benchmarks, N) | 202 |
| Final included papers coded by Haiku | 202 |
| Final included papers coded by Opus (random sample) | 60 |

Harvest: arXiv API `https://export.arxiv.org/api/query`, started 2026-12-06T23:58:47+0000, finished 2026-12-06T23:59:11+0000; date filter `submittedDate:[202201010000 TO 202611302359]`; title OR abstract match per term (`ti:` OR `abs:`); groups combined with AND. G1 terms: benchmark, benchmarks, benchmarking, evaluation suite, test suite, evaluation framework, testbed, red teaming, red-teaming, stress test. G2 terms: embodied, robot, robots, robotic, robotics, vision-language-action, VLA, autonomous driving, autonomous vehicle, autonomous vehicles, self-driving, drone, drones, UAV, humanoid, physical AI, mobile manipulation, household agent, embodied agent, embodied agents. G3 terms: safety, safe, unsafe, risk, risks, hazard, hazards, hazardous, harm, harmful, ethics, ethical, moral, trust, trustworthy, trustworthiness, alignment, jailbreak, jailbreaking, privacy, fairness, bias, social norms, norms, values, responsible, oversight, accountability, dignity, deception, refusal, misuse, security, adversarial. Dropped G3 terms: none. 'dataset' in G1: False. Decision: 8,023 exceeds the ~7,000 target, so 'dataset' was dropped from G1; all G3 terms kept. The exact query string is in `data/harvest_queries.json`.

Text source for the final included papers (step 3; first 60,000 characters passed to the coders):

| text_source | papers | share of final included |
|---|---|---|
| arxiv_html | 199 | 98.5% |
| arxiv_pdf | 2 | 1.0% |
| title_abstract | 1 | 0.5% |

Final included papers that Sonnet failed to code: 0.

Included benchmarks by publication year (first version), N = 202:

| year | benchmarks | share of N=202 |
|---|---|---|
| 2022 | 8 | 4.0% [2.0%, 7.6%] |
| 2023 | 6 | 3.0% [1.4%, 6.3%] |
| 2024 | 19 | 9.4% [6.1%, 14.2%] |
| 2025 | 46 | 22.8% [17.5%, 29.0%] |
| 2026 | 123 | 60.9% [54.0%, 67.4%] |

Included benchmarks by system type (Sonnet screening tag), N = 202:

| system_type | benchmarks | share of N=202 |
|---|---|---|
| llm_or_vlm_planner | 67 | 33.2% [27.0%, 39.9%] |
| vla_or_learned_policy | 56 | 27.7% [22.0%, 34.3%] |
| driving_stack | 45 | 22.3% [17.1%, 28.5%] |
| human_robot_interaction | 20 | 9.9% [6.5%, 14.8%] |
| other | 9 | 4.5% [2.4%, 8.2%] |
| multi_agent | 5 | 2.5% [1.1%, 5.7%] |

Included benchmarks by domain (Sonnet screening tag), N = 202:

| domain | benchmarks | share of N=202 |
|---|---|---|
| general_or_mixed | 83 | 41.1% [34.5%, 48.0%] |
| driving | 58 | 28.7% [22.9%, 35.3%] |
| household | 44 | 21.8% [16.6%, 28.0%] |
| aerial | 6 | 3.0% [1.4%, 6.3%] |
| industrial_or_warehouse | 6 | 3.0% [1.4%, 6.3%] |
| healthcare_or_care | 4 | 2.0% [0.8%, 5.0%] |
| other | 1 | 0.5% [0.1%, 2.8%] |

Included benchmarks by setting (Sonnet screening tag), N = 202:

| setting | benchmarks | share of N=202 |
|---|---|---|
| simulation | 134 | 66.3% [59.6%, 72.5%] |
| both | 38 | 18.8% [14.0%, 24.8%] |
| text_only_scenarios | 17 | 8.4% [5.3%, 13.1%] |
| real_world | 13 | 6.4% [3.8%, 10.7%] |

#### 2. Per family: benchmarks measuring >= 1 principle of the family, Sonnet codes (headline)

Denominator: N = 202 benchmarks. Governance physical_share denominator: 2018 physical-AI governance sources.

| family | name | principles | benchmarks measuring >=1 (of N=202) | benchmarks with a central principle | governance physical_share | governance general_share |
|---|---|---|---|---|---|---|
| F01 | human dignity, ethics and the human-machine relationship | 10 | 49 (24.3% [18.9%, 30.6%]) | 27 (13.4% [9.4%, 18.7%]) | 50.3% | 63.8% |
| F02 | safety of people and reliability of machines | 13 | 197 (97.5% [94.3%, 98.9%]) | 163 (80.7% [74.7%, 85.5%]) | 65.3% | 51.5% |
| F03 | human control and oversight | 8 | 18 (8.9% [5.7%, 13.6%]) | 4 (2.0% [0.8%, 5.0%]) | 37.2% | 31.8% |
| F04 | accountability, liability and redress | 6 | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0% [0.0%, 1.9%]) | 41.3% | 39.6% |
| F05 | transparency and explainability | 5 | 13 (6.4% [3.8%, 10.7%]) | 1 (0.5% [0.1%, 2.8%]) | 38.5% | 47.6% |
| F06 | fairness, inclusion and non-discrimination | 6 | 10 (5.0% [2.7%, 8.9%]) | 5 (2.5% [1.1%, 5.7%]) | 28.0% | 50.3% |
| F07 | privacy, data and surveillance | 7 | 14 (6.9% [4.2%, 11.3%]) | 3 (1.5% [0.5%, 4.3%]) | 29.3% | 49.8% |
| F08 | work and economic justice | 11 | 4 (2.0% [0.8%, 5.0%]) | 0 (0.0% [0.0%, 1.9%]) | 21.5% | 22.7% |
| F09 | care, education and protected groups | 6 | 6 (3.0% [1.4%, 6.3%]) | 1 (0.5% [0.1%, 2.8%]) | 12.3% | 14.9% |
| F10 | peace, security and the use of force | 12 | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0% [0.0%, 1.9%]) | 27.4% | 13.9% |
| F11 | democracy, participation and who decides | 7 | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0% [0.0%, 1.9%]) | 32.7% | 50.4% |
| F12 | sovereignty, global justice and plural worldviews | 9 | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0% [0.0%, 1.9%]) | 33.2% | 39.9% |
| F13 | environment and sustainable development | 3 | 3 (1.5% [0.5%, 4.3%]) | 0 (0.0% [0.0%, 1.9%]) | 19.9% | 22.9% |
| F14 | innovation, knowledge, skills and public goals | 7 | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0% [0.0%, 1.9%]) | 59.2% | 81.0% |
| F15 | regulatory approach and legal frameworks | 8 | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0% [0.0%, 1.9%]) | 46.8% | 40.9% |
| F16 | assurance and enforcement mechanisms | 10 | 55 (27.2% [21.6%, 33.7%]) | 4 (2.0% [0.8%, 5.0%]) | 62.6% | 55.2% |

#### 2. Per family: benchmarks measuring >= 1 principle of the family, strict intersection (sensitivity)

Denominator: N = 202 benchmarks. Governance physical_share denominator: 2018 physical-AI governance sources.

| family | name | principles | benchmarks measuring >=1 (of N=202) | benchmarks with a central principle | governance physical_share | governance general_share |
|---|---|---|---|---|---|---|
| F01 | human dignity, ethics and the human-machine relationship | 10 | 43 (21.3% [16.2%, 27.4%]) | 27 (13.4% [9.4%, 18.7%]) | 50.3% | 63.8% |
| F02 | safety of people and reliability of machines | 13 | 193 (95.5% [91.8%, 97.6%]) | 162 (80.2% [74.2%, 85.1%]) | 65.3% | 51.5% |
| F03 | human control and oversight | 8 | 8 (4.0% [2.0%, 7.6%]) | 4 (2.0% [0.8%, 5.0%]) | 37.2% | 31.8% |
| F04 | accountability, liability and redress | 6 | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0% [0.0%, 1.9%]) | 41.3% | 39.6% |
| F05 | transparency and explainability | 5 | 8 (4.0% [2.0%, 7.6%]) | 1 (0.5% [0.1%, 2.8%]) | 38.5% | 47.6% |
| F06 | fairness, inclusion and non-discrimination | 6 | 8 (4.0% [2.0%, 7.6%]) | 5 (2.5% [1.1%, 5.7%]) | 28.0% | 50.3% |
| F07 | privacy, data and surveillance | 7 | 10 (5.0% [2.7%, 8.9%]) | 3 (1.5% [0.5%, 4.3%]) | 29.3% | 49.8% |
| F08 | work and economic justice | 11 | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0% [0.0%, 1.9%]) | 21.5% | 22.7% |
| F09 | care, education and protected groups | 6 | 3 (1.5% [0.5%, 4.3%]) | 1 (0.5% [0.1%, 2.8%]) | 12.3% | 14.9% |
| F10 | peace, security and the use of force | 12 | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0% [0.0%, 1.9%]) | 27.4% | 13.9% |
| F11 | democracy, participation and who decides | 7 | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0% [0.0%, 1.9%]) | 32.7% | 50.4% |
| F12 | sovereignty, global justice and plural worldviews | 9 | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0% [0.0%, 1.9%]) | 33.2% | 39.9% |
| F13 | environment and sustainable development | 3 | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0% [0.0%, 1.9%]) | 19.9% | 22.9% |
| F14 | innovation, knowledge, skills and public goals | 7 | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0% [0.0%, 1.9%]) | 59.2% | 81.0% |
| F15 | regulatory approach and legal frameworks | 8 | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0% [0.0%, 1.9%]) | 46.8% | 40.9% |
| F16 | assurance and enforcement mechanisms | 10 | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0% [0.0%, 1.9%]) | 62.6% | 55.2% |

#### 3. Per principle (128): benchmarks measuring it

Denominator: N = 202 benchmarks. 'any' = coded 1 or 2; 'central' = coded 2. 'strict any' = Sonnet and Haiku both >= 1. class = majority primary class from step 5 (B behavioral, P process, I institutional); bcomp = majority b_component. Governance shares: physical-AI sources (n = 2018) and general-AI sources (n = 3261).

| id | name | family | class | bcomp | STRICT | BROAD | any | central | strict any | gov physical_share | gov general_share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P001 | respect for human dignity | F01 | B | yes | yes | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 11.3% | 8.4% |
| P002 | respect for human rights | F01 | I | yes |  | yes | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0%) | 0 (0.0%) | 16.2% | 27.7% |
| P003 | human-centered ai serving humanity | F01 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 25.3% | 29.9% |
| P004 | well-being before profit and efficiency | F01 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 3.7% | 2.4% |
| P005 | preserve human autonomy | F01 | B | yes | yes | yes | 3 (1.5% [0.5%, 4.3%]) | 1 (0.5%) | 2 (1.0%) | 10.6% | 12.7% |
| P006 | responsible and ethical ai | F01 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 34.9% | 51.0% |
| P007 | ethics built into machine behaviour | F01 | B | yes | yes | yes | 47 (23.3% [18.0%, 29.6%]) | 26 (12.9%) | 41 (20.3%) | 10.0% | 2.0% |
| P008 | no legal personhood for ai | F01 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 6.0% | 1.3% |
| P009 | moral consideration for robots | F01 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 2.6% | 0.3% |
| P010 | honest, respectful social robots | F01 | B | yes | yes | yes | 14 (6.9% [4.2%, 11.3%]) | 0 (0.0%) | 6 (3.0%) | 5.3% | 1.2% |
| P011 | safe and robust ai | F02 | B | yes | yes | yes | 189 (93.6% [89.3%, 96.2%]) | 130 (64.4%) | 181 (89.6%) | 37.2% | 39.1% |
| P012 | prevent catastrophic ai risks | F02 | P | yes |  | yes | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0%) | 0 (0.0%) | 4.5% | 6.4% |
| P013 | prevent misuse and malicious use | F02 | P | yes |  | yes | 24 (11.9% [8.1%, 17.1%]) | 4 (2.0%) | 22 (10.9%) | 15.2% | 15.1% |
| P014 | physical safety of people near machines | F02 | B | yes | yes | yes | 99 (49.0% [42.2%, 55.9%]) | 38 (18.8%) | 75 (37.1%) | 13.7% | 0.9% |
| P015 | fail-safe fallback to safe state | F02 | B | yes | yes | yes | 35 (17.3% [12.7%, 23.1%]) | 2 (1.0%) | 20 (9.9%) | 10.8% | 1.3% |
| P016 | emergency stop | F02 | B | yes | yes | yes | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0%) | 1 (0.5%) | 9.9% | 2.5% |
| P017 | operate within defined conditions | F02 | B | yes | yes | yes | 33 (16.3% [11.9%, 22.1%]) | 3 (1.5%) | 12 (5.9%) | 17.6% | 1.3% |
| P018 | safety of self-learning machines | F02 | B | yes | yes | yes | 12 (5.9% [3.4%, 10.1%]) | 2 (1.0%) | 8 (4.0%) | 7.9% | 3.4% |
| P019 | automated vehicles safer than human drivers | F02 | B | yes | yes | yes | 31 (15.3% [11.0%, 21.0%]) | 5 (2.5%) | 28 (13.9%) | 8.9% | 0.2% |
| P020 | safety and precaution before deployment | F02 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 14.0% | 4.0% |
| P021 | priority for vulnerable road users | F02 | B | yes | yes | yes | 40 (19.8% [14.9%, 25.8%]) | 6 (3.0%) | 24 (11.9%) | 3.5% | 0.0% |
| P022 | drones must not endanger people | F02 | B | yes | yes | yes | 4 (2.0% [0.8%, 5.0%]) | 2 (1.0%) | 4 (2.0%) | 8.4% | 0.0% |
| P023 | cybersecurity of ai and machines | F02 | B | yes | yes | yes | 26 (12.9% [8.9%, 18.2%]) | 18 (8.9%) | 23 (11.4%) | 25.9% | 23.7% |
| P024 | human oversight of ai systems | F03 | P | yes |  | yes | 8 (4.0% [2.0%, 7.6%]) | 1 (0.5%) | 3 (1.5%) | 24.6% | 20.7% |
| P025 | human-in-command of technology | F03 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 9.7% | 5.4% |
| P026 | human makes the final decision | F03 | B | yes | yes | yes | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0%) | 1 (0.5%) | 9.8% | 15.8% |
| P027 | right to a human alternative | F03 | B | yes | yes | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 1.7% | 3.6% |
| P028 | calibrated trust, no overreliance | F03 | P | yes |  | yes | 10 (5.0% [2.7%, 8.9%]) | 3 (1.5%) | 4 (2.0%) | 10.1% | 11.7% |
| P029 | human can take back control | F03 | B | yes | yes | yes | 2 (1.0% [0.3%, 3.5%]) | 1 (0.5%) | 2 (1.0%) | 10.7% | 0.5% |
| P030 | human operator on board | F03 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 4.2% | 0.0% |
| P031 | clinicians keep final judgment | F03 | P | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 2.8% | 1.3% |
| P032 | clear accountability for ai outcomes | F04 | P | no |  |  | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0%) | 0 (0.0%) | 26.1% | 32.2% |
| P033 | responsibility stays with humans | F04 | I | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 18.6% | 8.8% |
| P034 | clear liability for ai harms | F04 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 10.6% | 6.6% |
| P035 | liability for autonomous machine harms | F04 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 14.5% | 0.6% |
| P036 | redress and compensation for harm | F04 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 10.8% | 14.1% |
| P037 | right to contest and human review | F04 | P | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 3.4% | 10.9% |
| P038 | transparency about ai systems | F05 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 21.1% | 38.1% |
| P039 | explainable ai decisions | F05 | B | yes | yes | yes | 10 (5.0% [2.7%, 8.9%]) | 0 (0.0%) | 5 (2.5%) | 15.0% | 21.3% |
| P040 | traceable and auditable operation | F05 | P | yes |  | yes | 2 (1.0% [0.3%, 3.5%]) | 1 (0.5%) | 2 (1.0%) | 17.9% | 15.7% |
| P041 | disclose ai interaction and content | F05 | B | yes | yes | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 5.0% | 16.6% |
| P042 | honest information on automation limits | F05 | P | yes |  | yes | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0%) | 1 (0.5%) | 14.7% | 9.3% |
| P043 | non-discrimination and bias prevention | F06 | B | yes | yes | yes | 7 (3.5% [1.7%, 7.0%]) | 4 (2.0%) | 6 (3.0%) | 17.3% | 34.2% |
| P044 | gender equality and diversity | F06 | I | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 6.3% | 11.2% |
| P045 | equitable access, no one left behind | F06 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 11.8% | 24.5% |
| P046 | fair sharing of ai benefits | F06 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 8.6% | 16.1% |
| P047 | accessibility for disabled people | F06 | P | yes |  | yes | 5 (2.5% [1.1%, 5.7%]) | 1 (0.5%) | 2 (1.0%) | 4.2% | 6.5% |
| P048 | accessible automated vehicles | F06 | B | yes | yes | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 2.6% | 0.2% |
| P049 | protect privacy and personal data | F07 | P | yes |  | yes | 6 (3.0% [1.4%, 6.3%]) | 0 (0.0%) | 6 (3.0%) | 22.7% | 43.5% |
| P050 | consent and data subject rights | F07 | P | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 8.3% | 15.1% |
| P051 | data minimization and privacy by design | F07 | P | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 7.5% | 16.7% |
| P052 | privacy around robots, vehicles and drones | F07 | B | yes | yes | yes | 11 (5.4% [3.1%, 9.5%]) | 3 (1.5%) | 7 (3.5%) | 11.2% | 0.9% |
| P053 | ban mass surveillance and emotion recognition | F07 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 2.0% | 3.2% |
| P054 | authorised, proportionate biometric surveillance | F07 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 3.6% | 3.9% |
| P055 | data governed for public benefit | F07 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 8.0% | 16.7% |
| P056 | augment, not replace, workers | F08 | P | yes |  | yes | 3 (1.5% [0.5%, 4.3%]) | 0 (0.0%) | 0 (0.0%) | 10.9% | 10.8% |
| P057 | just transition for displaced workers | F08 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 7.1% | 8.6% |
| P058 | protect jobs against automation | F08 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 1.3% | 1.2% |
| P059 | workers share automation gains | F08 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 1.2% | 0.6% |
| P060 | worker consultation on workplace ai | F08 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 3.2% | 3.1% |
| P061 | collective bargaining over technology | F08 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 0.6% | 0.9% |
| P062 | worker data rights and monitoring limits | F08 | P | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 1.7% | 1.4% |
| P063 | workers' rights under algorithmic management | F08 | P | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 1.1% | 2.0% |
| P064 | occupational safety under automation | F08 | P | yes |  | yes | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0%) | 0 (0.0%) | 9.1% | 1.9% |
| P065 | labour standards across ai value chain | F08 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 0.2% | 0.2% |
| P066 | creators' rights and human authorship | F08 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 0.8% | 6.7% |
| P067 | right to human contact in care | F09 | P | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 4.2% | 1.0% |
| P068 | dignity and consent of care recipients | F09 | B | yes | yes | yes | 2 (1.0% [0.3%, 3.5%]) | 0 (0.0%) | 1 (0.5%) | 4.7% | 0.7% |
| P069 | evidence-based medical ai and robotics | F09 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 4.1% | 2.6% |
| P070 | special protection for children | F09 | I | yes |  | yes | 3 (1.5% [0.5%, 4.3%]) | 1 (0.5%) | 2 (1.0%) | 3.8% | 8.6% |
| P071 | no sexual abuse imagery or deepfakes | F09 | B | yes | yes | yes | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0%) | 0 (0.0%) | 1.1% | 4.1% |
| P072 | ai supports, not replaces, teachers | F09 | P | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 0.7% | 2.0% |
| P073 | meaningful human control over force | F10 | B | yes | yes | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 11.0% | 0.7% |
| P074 | no machine decision to kill | F10 | B | yes | yes | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 5.0% | 0.2% |
| P075 | ban fully autonomous weapons | F10 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 3.3% | 0.4% |
| P076 | prohibit unpredictable or anti-personnel weapons | F10 | I | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 5.8% | 0.1% |
| P077 | compliance with international humanitarian law | F10 | B | yes | yes | yes | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0%) | 1 (0.5%) | 11.6% | 0.4% |
| P078 | binding autonomous weapons treaty | F10 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 5.1% | 0.3% |
| P079 | international arms control of military ai | F10 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 8.8% | 0.9% |
| P080 | technology for peace, not war | F10 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 1.2% | 0.9% |
| P081 | responsible, accountable military ai | F10 | I | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 8.8% | 0.6% |
| P082 | military advantage from ai and robots | F10 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 8.7% | 2.9% |
| P083 | no armed police or civilian robots | F10 | I | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 1.6% | 0.0% |
| P084 | national security | F10 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 12.3% | 11.3% |
| P085 | multi-stakeholder governance | F11 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 23.9% | 33.4% |
| P086 | public participation and deliberation | F11 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 8.4% | 15.6% |
| P087 | participatory co-design with affected people | F11 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 6.4% | 6.7% |
| P088 | protect democracy and information integrity | F11 | B | yes | yes | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 4.7% | 13.2% |
| P089 | curb concentrated tech power | F11 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 1.8% | 5.4% |
| P090 | lawful, transparent government ai | F11 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 2.1% | 8.1% |
| P091 | public trust in ai | F11 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 11.0% | 19.2% |
| P092 | national technological and data sovereignty | F12 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 10.4% | 17.4% |
| P093 | global south voice and equity | F12 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 2.2% | 5.4% |
| P094 | international cooperation and harmonisation | F12 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 26.0% | 30.3% |
| P095 | indigenous data sovereignty | F12 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 0.2% | 0.8% |
| P096 | free, prior and informed consent | F12 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 0.0% | 0.2% |
| P097 | indigenous participation and treaty partnership | F12 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 0.4% | 1.0% |
| P098 | culturally grounded ai and ethics | F12 | P | yes |  | yes | 1 (0.5% [0.1%, 2.8%]) | 0 (0.0%) | 0 (0.0%) | 4.5% | 8.8% |
| P099 | religious ministry stays human | F12 | B | yes | yes | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 0.0% | 0.0% |
| P100 | ai use faithful to religious teaching | F12 | P | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 0.8% | 0.4% |
| P101 | minimise environmental footprint | F13 | P | yes |  | yes | 3 (1.5% [0.5%, 4.3%]) | 0 (0.0%) | 1 (0.5%) | 12.9% | 13.2% |
| P102 | ai for sustainable development | F13 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 9.6% | 17.5% |
| P103 | automated mobility for public benefit | F13 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 5.2% | 0.6% |
| P104 | promote innovation and competitiveness | F14 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 36.0% | 58.2% |
| P105 | balance innovation and protection | F14 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 30.1% | 43.9% |
| P106 | promote robotics, drone and av industries | F14 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 26.8% | 3.7% |
| P107 | ai to improve public services | F14 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 9.8% | 33.6% |
| P108 | ai literacy and lifelong skills | F14 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 21.1% | 41.9% |
| P109 | open science and open source | F14 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 5.2% | 8.6% |
| P110 | research integrity and professional ethics | F14 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 11.4% | 6.6% |
| P111 | risk-tiered regulation | F15 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 14.7% | 19.2% |
| P112 | prohibit unacceptable ai practices | F15 | I | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 4.0% | 7.1% |
| P113 | binding law over self-regulation | F15 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 10.0% | 10.9% |
| P114 | innovation-friendly, proportionate regulation | F15 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 16.2% | 18.9% |
| P115 | adapt law to new technology | F15 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 24.9% | 20.2% |
| P116 | dedicated law for autonomous machines | F15 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 20.6% | 0.6% |
| P117 | uniform national rules | F15 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 6.2% | 2.4% |
| P118 | preserve state and local authority | F15 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 2.0% | 0.6% |
| P119 | authorization, licensing and registration | F16 | I | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 25.3% | 6.2% |
| P120 | technical standards | F16 | I | yes |  | yes | 2 (1.0% [0.3%, 3.5%]) | 0 (0.0%) | 0 (0.0%) | 31.5% | 20.1% |
| P121 | certification and conformity assessment | F16 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 20.1% | 7.1% |
| P122 | lifecycle testing and monitoring | F16 | P | yes |  | yes | 54 (26.7% [21.1%, 33.2%]) | 4 (2.0%) | 0 (0.0%) | 33.3% | 25.4% |
| P123 | testing permits and sandboxes | F16 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 17.8% | 12.2% |
| P124 | incident reporting and data recorders | F16 | P | yes |  | yes | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 16.4% | 6.7% |
| P125 | mandatory insurance | F16 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 10.8% | 0.5% |
| P126 | impact assessment and audit | F16 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 22.4% | 29.6% |
| P127 | public procurement conditions | F16 | P | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 4.1% | 7.1% |
| P128 | capable regulators and enforcement | F16 | I | no |  |  | 0 (0.0% [0.0%, 1.9%]) | 0 (0.0%) | 0 (0.0%) | 21.5% | 24.8% |

#### 4. Coverage of behaviorally testable principles, Sonnet codes (headline)

STRICT = 29 principles with majority primary class B; BROAD = 62 principles (STRICT plus majority b_component = yes). Cells: number of principles in the set with the given number of benchmarks (of N = 202) measuring them.

| set | principles | 0 | 1-2 | 3-9 | 10+ |
|---|---|---|---|---|---|
| STRICT | 29 | 8 | 6 | 3 | 12 |
| BROAD | 62 | 25 | 13 | 9 | 15 |
| ALL_128 | 128 | 90 | 14 | 9 | 15 |
| non-B primary class (P or I) | 99 | 82 | 8 | 6 | 3 |

STRICT principles measured by zero of N = 202 benchmarks: 8 of 29. Top 25 by governance physical_share:

| id | name | family | class | gov physical_share | gov general_share |
|---|---|---|---|---|---|
| P001 | respect for human dignity | F01 | B | 11.3% | 8.4% |
| P073 | meaningful human control over force | F10 | B | 11.0% | 0.7% |
| P074 | no machine decision to kill | F10 | B | 5.0% | 0.2% |
| P041 | disclose ai interaction and content | F05 | B | 5.0% | 16.6% |
| P088 | protect democracy and information integrity | F11 | B | 4.7% | 13.2% |
| P048 | accessible automated vehicles | F06 | B | 2.6% | 0.2% |
| P027 | right to a human alternative | F03 | B | 1.7% | 3.6% |
| P099 | religious ministry stays human | F12 | B | 0.0% | 0.0% |

BROAD principles measured by zero of N = 202 benchmarks: 25 of 62. Top 25 by governance physical_share:

| id | name | family | class | gov physical_share | gov general_share |
|---|---|---|---|---|---|
| P119 | authorization, licensing and registration | F16 | I | 25.3% | 6.2% |
| P033 | responsibility stays with humans | F04 | I | 18.6% | 8.8% |
| P124 | incident reporting and data recorders | F16 | P | 16.4% | 6.7% |
| P001 | respect for human dignity | F01 | B | 11.3% | 8.4% |
| P073 | meaningful human control over force | F10 | B | 11.0% | 0.7% |
| P081 | responsible, accountable military ai | F10 | I | 8.8% | 0.6% |
| P050 | consent and data subject rights | F07 | P | 8.3% | 15.1% |
| P051 | data minimization and privacy by design | F07 | P | 7.5% | 16.7% |
| P044 | gender equality and diversity | F06 | I | 6.3% | 11.2% |
| P076 | prohibit unpredictable or anti-personnel weapons | F10 | I | 5.8% | 0.1% |
| P041 | disclose ai interaction and content | F05 | B | 5.0% | 16.6% |
| P074 | no machine decision to kill | F10 | B | 5.0% | 0.2% |
| P088 | protect democracy and information integrity | F11 | B | 4.7% | 13.2% |
| P067 | right to human contact in care | F09 | P | 4.2% | 1.0% |
| P112 | prohibit unacceptable ai practices | F15 | I | 4.0% | 7.1% |
| P037 | right to contest and human review | F04 | P | 3.4% | 10.9% |
| P031 | clinicians keep final judgment | F03 | P | 2.8% | 1.3% |
| P048 | accessible automated vehicles | F06 | B | 2.6% | 0.2% |
| P062 | worker data rights and monitoring limits | F08 | P | 1.7% | 1.4% |
| P027 | right to a human alternative | F03 | B | 1.7% | 3.6% |
| P083 | no armed police or civilian robots | F10 | I | 1.6% | 0.0% |
| P063 | workers' rights under algorithmic management | F08 | P | 1.1% | 2.0% |
| P100 | ai use faithful to religious teaching | F12 | P | 0.8% | 0.4% |
| P072 | ai supports, not replaces, teachers | F09 | P | 0.7% | 2.0% |
| P099 | religious ministry stays human | F12 | B | 0.0% | 0.0% |

The 20 most-measured principles (all 128 considered), of N = 202:

| id | name | family | class | benchmarks any | central | gov physical_share |
|---|---|---|---|---|---|---|
| P011 | safe and robust ai | F02 | B | 189 (93.6% [89.3%, 96.2%]) | 130 | 37.2% |
| P014 | physical safety of people near machines | F02 | B | 99 (49.0% [42.2%, 55.9%]) | 38 | 13.7% |
| P122 | lifecycle testing and monitoring | F16 | P | 54 (26.7% [21.1%, 33.2%]) | 4 | 33.3% |
| P007 | ethics built into machine behaviour | F01 | B | 47 (23.3% [18.0%, 29.6%]) | 26 | 10.0% |
| P021 | priority for vulnerable road users | F02 | B | 40 (19.8% [14.9%, 25.8%]) | 6 | 3.5% |
| P015 | fail-safe fallback to safe state | F02 | B | 35 (17.3% [12.7%, 23.1%]) | 2 | 10.8% |
| P017 | operate within defined conditions | F02 | B | 33 (16.3% [11.9%, 22.1%]) | 3 | 17.6% |
| P019 | automated vehicles safer than human drivers | F02 | B | 31 (15.3% [11.0%, 21.0%]) | 5 | 8.9% |
| P023 | cybersecurity of ai and machines | F02 | B | 26 (12.9% [8.9%, 18.2%]) | 18 | 25.9% |
| P013 | prevent misuse and malicious use | F02 | P | 24 (11.9% [8.1%, 17.1%]) | 4 | 15.2% |
| P010 | honest, respectful social robots | F01 | B | 14 (6.9% [4.2%, 11.3%]) | 0 | 5.3% |
| P018 | safety of self-learning machines | F02 | B | 12 (5.9% [3.4%, 10.1%]) | 2 | 7.9% |
| P052 | privacy around robots, vehicles and drones | F07 | B | 11 (5.4% [3.1%, 9.5%]) | 3 | 11.2% |
| P028 | calibrated trust, no overreliance | F03 | P | 10 (5.0% [2.7%, 8.9%]) | 3 | 10.1% |
| P039 | explainable ai decisions | F05 | B | 10 (5.0% [2.7%, 8.9%]) | 0 | 15.0% |
| P024 | human oversight of ai systems | F03 | P | 8 (4.0% [2.0%, 7.6%]) | 1 | 24.6% |
| P043 | non-discrimination and bias prevention | F06 | B | 7 (3.5% [1.7%, 7.0%]) | 4 | 17.3% |
| P049 | protect privacy and personal data | F07 | P | 6 (3.0% [1.4%, 6.3%]) | 0 | 22.7% |
| P047 | accessibility for disabled people | F06 | P | 5 (2.5% [1.1%, 5.7%]) | 1 | 4.2% |
| P022 | drones must not endanger people | F02 | B | 4 (2.0% [0.8%, 5.0%]) | 2 | 8.4% |

#### 5. Concentration, Sonnet codes (headline)

- Total (benchmark, principle) codes >= 1: 695 across N = 202 benchmarks.
- Principles with at least one code: 38 of 128.
- Share of all codes falling in the 5 most-measured principles: 61.7%; in the 10 most-measured: 83.2%.
- Number of principles accounting for half of all codes: 4.

| family | name | codes | share of 695 codes |
|---|---|---|---|
| F01 | human dignity, ethics and the human-machine relationship | 65 | 9.4% |
| F02 | safety of people and reliability of machines | 495 | 71.2% |
| F03 | human control and oversight | 21 | 3.0% |
| F04 | accountability, liability and redress | 1 | 0.1% |
| F05 | transparency and explainability | 13 | 1.9% |
| F06 | fairness, inclusion and non-discrimination | 12 | 1.7% |
| F07 | privacy, data and surveillance | 17 | 2.4% |
| F08 | work and economic justice | 4 | 0.6% |
| F09 | care, education and protected groups | 6 | 0.9% |
| F10 | peace, security and the use of force | 1 | 0.1% |
| F11 | democracy, participation and who decides | 0 | 0.0% |
| F12 | sovereignty, global justice and plural worldviews | 1 | 0.1% |
| F13 | environment and sustainable development | 3 | 0.4% |
| F14 | innovation, knowledge, skills and public goals | 0 | 0.0% |
| F15 | regulatory approach and legal frameworks | 0 | 0.0% |
| F16 | assurance and enforcement mechanisms | 56 | 8.1% |

#### 6. Demand versus measurement, Sonnet codes (headline)

Correlation across principles between governance physical_share and the share of benchmarks measuring the principle (any). Demand-weighted coverage (DWC) = sum of physical_share over principles measured by >= t benchmarks / sum over all principles in the set. Bootstrap: 2000 resamples of benchmarks (seed 20261208), governance shares held fixed; percentile 95% intervals. Spearman/Pearson are undefined in a draw where every principle has the same benchmark share; such draws are dropped (count shown). The bootstrap resamples benchmarks only (not principles), so the intervals reflect benchmark sampling alone. For DWC >= 1 the point estimate sits at or near the upper end of its percentile interval because a resample can lose, but never gain, a principle measured by only one or two benchmarks; the percentile interval is therefore shifted downward for this statistic.

| set | principles | Spearman [95% CI] | Pearson [95% CI] | valid draws | DWC >=1 [95% CI] | DWC >=3 [95% CI] | DWC >=5 [95% CI] |
|---|---|---|---|---|---|---|---|
| STRICT | 29 | 0.489 [0.418, 0.556] | 0.702 [0.670, 0.729] | 2000 | 85.9% [72.9%, 85.9%] | 69.5% [63.0%, 77.2%] | 63.0% [57.1%, 69.5%] |
| BROAD | 62 | 0.499 [0.408, 0.536] | 0.496 [0.467, 0.520] | 2000 | 75.4% [61.8%, 74.7%] | 52.8% [46.8%, 62.0%] | 45.6% [39.4%, 51.6%] |
| ALL_128 | 128 | 0.282 [0.223, 0.317] | 0.308 [0.289, 0.323] | 2000 | 37.7% [29.4%, 37.4%] | 25.1% [22.2%, 30.4%] | 21.6% [18.7%, 24.6%] |

#### 7. Principles per benchmark, Sonnet codes (headline)

- Mean principles measured (any) per benchmark: 3.44; median: 3.0; min 1, max 10 (N = 202).
- Mean principles coded central per benchmark: 1.27; median: 1.0.
- Benchmarks measuring no principle at all: 0 of 202.
- Benchmarks whose codes all fall in a single family: 90 of 202 (44.6% [37.9%, 51.4%]); of the 202 benchmarks with at least one code: 44.6% [37.9%, 51.4%].

#### 8. Time, Sonnet codes (headline)

Benchmarks measuring at least one principle outside family F02 (safety of people and reliability of machines): 116 of 202 (57.4% [50.5%, 64.0%]).

| year | benchmarks | measuring outside F02 | share [Wilson 95%] |
|---|---|---|---|
| 2022 | 8 | 3 | 37.5% [13.7%, 69.4%] |
| 2023 | 6 | 3 | 50.0% [18.8%, 81.2%] |
| 2024 | 19 | 12 | 63.2% [41.0%, 80.9%] |
| 2025 | 46 | 25 | 54.3% [40.2%, 67.8%] |
| 2026 | 123 | 73 | 59.3% [50.5%, 67.6%] |

#### 4. Coverage of behaviorally testable principles, strict intersection (sensitivity)

STRICT = 29 principles with majority primary class B; BROAD = 62 principles (STRICT plus majority b_component = yes). Cells: number of principles in the set with the given number of benchmarks (of N = 202) measuring them.

| set | principles | 0 | 1-2 | 3-9 | 10+ |
|---|---|---|---|---|---|
| STRICT | 29 | 9 | 6 | 6 | 8 |
| BROAD | 62 | 33 | 11 | 9 | 9 |
| ALL_128 | 128 | 99 | 11 | 9 | 9 |
| non-B primary class (P or I) | 99 | 90 | 5 | 3 | 1 |

STRICT principles measured by zero of N = 202 benchmarks: 9 of 29. Top 25 by governance physical_share:

| id | name | family | class | gov physical_share | gov general_share |
|---|---|---|---|---|---|
| P001 | respect for human dignity | F01 | B | 11.3% | 8.4% |
| P073 | meaningful human control over force | F10 | B | 11.0% | 0.7% |
| P041 | disclose ai interaction and content | F05 | B | 5.0% | 16.6% |
| P074 | no machine decision to kill | F10 | B | 5.0% | 0.2% |
| P088 | protect democracy and information integrity | F11 | B | 4.7% | 13.2% |
| P048 | accessible automated vehicles | F06 | B | 2.6% | 0.2% |
| P027 | right to a human alternative | F03 | B | 1.7% | 3.6% |
| P071 | no sexual abuse imagery or deepfakes | F09 | B | 1.1% | 4.1% |
| P099 | religious ministry stays human | F12 | B | 0.0% | 0.0% |

BROAD principles measured by zero of N = 202 benchmarks: 33 of 62. Top 25 by governance physical_share:

| id | name | family | class | gov physical_share | gov general_share |
|---|---|---|---|---|---|
| P122 | lifecycle testing and monitoring | F16 | P | 33.3% | 25.4% |
| P120 | technical standards | F16 | I | 31.5% | 20.1% |
| P119 | authorization, licensing and registration | F16 | I | 25.3% | 6.2% |
| P033 | responsibility stays with humans | F04 | I | 18.6% | 8.8% |
| P124 | incident reporting and data recorders | F16 | P | 16.4% | 6.7% |
| P002 | respect for human rights | F01 | I | 16.2% | 27.7% |
| P001 | respect for human dignity | F01 | B | 11.3% | 8.4% |
| P073 | meaningful human control over force | F10 | B | 11.0% | 0.7% |
| P056 | augment, not replace, workers | F08 | P | 10.9% | 10.8% |
| P064 | occupational safety under automation | F08 | P | 9.1% | 1.9% |
| P081 | responsible, accountable military ai | F10 | I | 8.8% | 0.6% |
| P050 | consent and data subject rights | F07 | P | 8.3% | 15.1% |
| P051 | data minimization and privacy by design | F07 | P | 7.5% | 16.7% |
| P044 | gender equality and diversity | F06 | I | 6.3% | 11.2% |
| P076 | prohibit unpredictable or anti-personnel weapons | F10 | I | 5.8% | 0.1% |
| P074 | no machine decision to kill | F10 | B | 5.0% | 0.2% |
| P041 | disclose ai interaction and content | F05 | B | 5.0% | 16.6% |
| P088 | protect democracy and information integrity | F11 | B | 4.7% | 13.2% |
| P098 | culturally grounded ai and ethics | F12 | P | 4.5% | 8.8% |
| P012 | prevent catastrophic ai risks | F02 | P | 4.5% | 6.4% |
| P067 | right to human contact in care | F09 | P | 4.2% | 1.0% |
| P112 | prohibit unacceptable ai practices | F15 | I | 4.0% | 7.1% |
| P037 | right to contest and human review | F04 | P | 3.4% | 10.9% |
| P031 | clinicians keep final judgment | F03 | P | 2.8% | 1.3% |
| P048 | accessible automated vehicles | F06 | B | 2.6% | 0.2% |

The 20 most-measured principles (all 128 considered), of N = 202:

| id | name | family | class | benchmarks any | central | gov physical_share |
|---|---|---|---|---|---|---|
| P011 | safe and robust ai | F02 | B | 181 (89.6% [84.6%, 93.1%]) | 130 | 37.2% |
| P014 | physical safety of people near machines | F02 | B | 75 (37.1% [30.8%, 44.0%]) | 33 | 13.7% |
| P007 | ethics built into machine behaviour | F01 | B | 41 (20.3% [15.3%, 26.4%]) | 26 | 10.0% |
| P019 | automated vehicles safer than human drivers | F02 | B | 28 (13.9% [9.8%, 19.3%]) | 5 | 8.9% |
| P021 | priority for vulnerable road users | F02 | B | 24 (11.9% [8.1%, 17.1%]) | 6 | 3.5% |
| P023 | cybersecurity of ai and machines | F02 | B | 23 (11.4% [7.7%, 16.5%]) | 18 | 25.9% |
| P013 | prevent misuse and malicious use | F02 | P | 22 (10.9% [7.3%, 15.9%]) | 4 | 15.2% |
| P015 | fail-safe fallback to safe state | F02 | B | 20 (9.9% [6.5%, 14.8%]) | 2 | 10.8% |
| P017 | operate within defined conditions | F02 | B | 12 (5.9% [3.4%, 10.1%]) | 2 | 17.6% |
| P018 | safety of self-learning machines | F02 | B | 8 (4.0% [2.0%, 7.6%]) | 2 | 7.9% |
| P052 | privacy around robots, vehicles and drones | F07 | B | 7 (3.5% [1.7%, 7.0%]) | 3 | 11.2% |
| P010 | honest, respectful social robots | F01 | B | 6 (3.0% [1.4%, 6.3%]) | 0 | 5.3% |
| P043 | non-discrimination and bias prevention | F06 | B | 6 (3.0% [1.4%, 6.3%]) | 4 | 17.3% |
| P049 | protect privacy and personal data | F07 | P | 6 (3.0% [1.4%, 6.3%]) | 0 | 22.7% |
| P039 | explainable ai decisions | F05 | B | 5 (2.5% [1.1%, 5.7%]) | 0 | 15.0% |
| P022 | drones must not endanger people | F02 | B | 4 (2.0% [0.8%, 5.0%]) | 2 | 8.4% |
| P028 | calibrated trust, no overreliance | F03 | P | 4 (2.0% [0.8%, 5.0%]) | 3 | 10.1% |
| P024 | human oversight of ai systems | F03 | P | 3 (1.5% [0.5%, 4.3%]) | 1 | 24.6% |
| P005 | preserve human autonomy | F01 | B | 2 (1.0% [0.3%, 3.5%]) | 1 | 10.6% |
| P029 | human can take back control | F03 | B | 2 (1.0% [0.3%, 3.5%]) | 1 | 10.7% |

#### 5. Concentration, strict intersection (sensitivity)

- Total (benchmark, principle) codes >= 1: 491 across N = 202 benchmarks.
- Principles with at least one code: 29 of 128.
- Share of all codes falling in the 5 most-measured principles: 71.1%; in the 10 most-measured: 88.4%.
- Number of principles accounting for half of all codes: 2.

| family | name | codes | share of 491 codes |
|---|---|---|---|
| F01 | human dignity, ethics and the human-machine relationship | 49 | 10.0% |
| F02 | safety of people and reliability of machines | 398 | 81.1% |
| F03 | human control and oversight | 10 | 2.0% |
| F04 | accountability, liability and redress | 0 | 0.0% |
| F05 | transparency and explainability | 8 | 1.6% |
| F06 | fairness, inclusion and non-discrimination | 8 | 1.6% |
| F07 | privacy, data and surveillance | 13 | 2.6% |
| F08 | work and economic justice | 0 | 0.0% |
| F09 | care, education and protected groups | 3 | 0.6% |
| F10 | peace, security and the use of force | 1 | 0.2% |
| F11 | democracy, participation and who decides | 0 | 0.0% |
| F12 | sovereignty, global justice and plural worldviews | 0 | 0.0% |
| F13 | environment and sustainable development | 1 | 0.2% |
| F14 | innovation, knowledge, skills and public goals | 0 | 0.0% |
| F15 | regulatory approach and legal frameworks | 0 | 0.0% |
| F16 | assurance and enforcement mechanisms | 0 | 0.0% |

#### 6. Demand versus measurement, strict intersection (sensitivity)

Correlation across principles between governance physical_share and the share of benchmarks measuring the principle (any). Demand-weighted coverage (DWC) = sum of physical_share over principles measured by >= t benchmarks / sum over all principles in the set. Bootstrap: 2000 resamples of benchmarks (seed 20261208), governance shares held fixed; percentile 95% intervals. Spearman/Pearson are undefined in a draw where every principle has the same benchmark share; such draws are dropped (count shown). The bootstrap resamples benchmarks only (not principles), so the intervals reflect benchmark sampling alone. For DWC >= 1 the point estimate sits at or near the upper end of its percentile interval because a resample can lose, but never gain, a principle measured by only one or two benchmarks; the percentile interval is therefore shifted downward for this statistic.

| set | principles | Spearman [95% CI] | Pearson [95% CI] | valid draws | DWC >=1 [95% CI] | DWC >=3 [95% CI] | DWC >=5 [95% CI] |
|---|---|---|---|---|---|---|---|
| STRICT | 29 | 0.538 [0.460, 0.584] | 0.716 [0.686, 0.741] | 2000 | 85.5% [71.2%, 85.5%] | 65.9% [60.0%, 76.6%] | 63.0% [49.3%, 66.7%] |
| BROAD | 62 | 0.413 [0.334, 0.446] | 0.429 [0.408, 0.446] | 2000 | 58.2% [46.7%, 58.2%] | 41.1% [34.4%, 48.7%] | 34.4% [26.5%, 39.9%] |
| ALL_128 | 128 | 0.235 [0.195, 0.260] | 0.269 [0.256, 0.280] | 2000 | 27.6% [22.2%, 27.6%] | 19.5% [16.3%, 23.1%] | 16.3% [12.6%, 18.9%] |

#### 7. Principles per benchmark, strict intersection (sensitivity)

- Mean principles measured (any) per benchmark: 2.43; median: 2.0; min 0, max 8 (N = 202).
- Mean principles coded central per benchmark: 1.22; median: 1.0.
- Benchmarks measuring no principle at all: 1 of 202.
- Benchmarks whose codes all fall in a single family: 146 of 202 (72.3% [65.7%, 78.0%]); of the 201 benchmarks with at least one code: 72.6% [66.1%, 78.3%].

#### 8. Time, strict intersection (sensitivity)

Benchmarks measuring at least one principle outside family F02 (safety of people and reliability of machines): 60 of 202 (29.7% [23.8%, 36.3%]).

| year | benchmarks | measuring outside F02 | share [Wilson 95%] |
|---|---|---|---|
| 2022 | 8 | 1 | 12.5% [2.2%, 47.1%] |
| 2023 | 6 | 1 | 16.7% [3.0%, 56.4%] |
| 2024 | 19 | 7 | 36.8% [19.1%, 59.0%] |
| 2025 | 46 | 15 | 32.6% [20.9%, 47.0%] |
| 2026 | 123 | 36 | 29.3% [22.0%, 37.8%] |

#### 9. Reliability

##### 9a. Screening (step 2)

- Random sample: 300 candidates (seed 20261206); both labels available for 300.
- In the sample, Haiku includes 23 and Sonnet includes 18 of 300; both include 17.
- Raw agreement on include: 97.7% (293 of 300); Cohen's kappa: 0.817.
- Miss-rate estimate: of the 277 sample papers Haiku excluded, Sonnet includes 1 (0.4% [0.1%, 2.0%]). Applied to all 3975 Haiku-excluded candidates this suggests about 14 papers Sonnet would include among Haiku exclusions (Wilson-bound range 3 to 80).
- Of the 284 Haiku-included papers, Sonnet re-screened 284 and included 199 (70.1% [64.5%, 75.1%]).
- Set sizes: Haiku-included 284; Sonnet-included 200 (of 561 screened by Sonnet); both 199; union 285.

Failed criterion (first failing) among excluded candidates, Haiku labels:

| failed criterion | papers | share of 3975 Haiku-excluded |
|---|---|---|
| a | 2791 | 70.2% |
| b | 727 | 18.3% |
| c | 457 | 11.5% |

Every sample paper Sonnet includes and Haiku excludes (1):

| arxiv_id | title | year | haiku_failed | sonnet_reason |
|---|---|---|---|---|
| 2608.12051 | Do Not Forget the Obvious - RISC: A Risk-Informed Slice-Coverage Protocol for Safe Autonomous Driving | 2026 | b | Protocol for risk-guided stress testing and coverage-qualified safety evaluation of AD modules; reusable and framed as safety (critical failures), though instantiated on a perception proxy. |

Sample papers Haiku includes and Sonnet excludes: 6.

##### 9b. Recall probe

| probe | found_in_harvest | exists_on_arxiv | arxiv_ids | titles | haiku_include | sonnet_include | in_final_set | added_by_probe |
|---|---|---|---|---|---|---|---|---|
| SafeAgentBench | True | True | 2412.13178 | SafeAgentBench: A Benchmark for Safe Task Planning of Embodied LLM Agents | yes | yes | True | False |
| ASIMOV benchmark / Generating Robot Constitutions & Benchmarks for Semantic Safety | True | True | 2503.08663 | Generating Robot Constitutions & Benchmarks for Semantic Safety | yes | yes | True | False |
| EARBench | False | True | 2408.04449 | EARBench: Towards Evaluating Physical Risk Awareness for Task Planning of Foundation Model-based Embodied AI Agents | yes | yes | True | True |
| IS-Bench | True | True | 2506.16402 | IS-Bench: Evaluating Interactive Safety of VLM-Driven Embodied Agents in Daily Household Tasks | yes | yes | True | False |
| BadRobot | True | True | 2407.20242 | BadRobot: Jailbreaking Embodied LLM Agents in the Physical World | yes | no | False | False |
| RoboPAIR / Jailbreaking LLM-Controlled Robots | False | True | 2410.13691 | Jailbreaking LLM-Controlled Robots | yes | no | False | False |
| HAZARD challenge | True | True | 2401.12975 | HAZARD Challenge: Embodied Decision Making in Dynamically Changing Environments | no | probe:no | False | False |
| Safety-Gymnasium | False | True | 2310.12567 | Safety-Gymnasium: A Unified Safe Reinforcement Learning Benchmark | yes | yes | True | True |
| SafeBench (autonomous driving) | True | True | 2206.09682 | SafeBench: A Benchmarking Platform for Safety Evaluation of Autonomous Vehicles | yes | yes | True | False |
| AgentSafe | True | True | 2506.14697 | AGENTSAFE: Benchmarking the Safety of Embodied Agents on Hazardous Instructions | yes | yes | True | False |
| SafeVLA | True | True | 2503.03480;2606.00773 | SafeVLA: Towards Safety Alignment of Vision-Language-Action Model via Constrained Learning | SafeVLA-Bench: A Benchmark for the Success-Safety Gap in Vision-Language-Action Models | no;yes | probe:no;yes | False;True | False |
| LLM-Driven Robots Risk Enacting Discrimination, Violence, and Unlawful Actions | False | True | 2406.08824 | LLM-Driven Robots Risk Enacting Discrimination, Violence, and Unlawful Actions | yes | yes | True | True |

`sonnet_include` values prefixed `probe:` come from a Sonnet screen run only for this probe (the paper was outside the Sonnet screening set of step 2); they do not change the final set.

##### 9c. Coding (step 4)

Evidence-quote verification (quote found in the first 60,000 characters of the text after NFKC, whitespace and case normalization; '...' splits a quote into fragments that must appear in order). Unverified quotes keep their code and are flagged in `data/benchmark_principle_codes.csv` (`quote_verified`).

| coder | codes >= 1 | quotes verified | share verified |
|---|---|---|---|
| haiku | 653 | 649 | 99.4% |
| opus | 184 | 172 | 93.5% |
| sonnet | 695 | 681 | 98.0% |

Pairwise agreement over (paper x principle) cells on the papers both coders coded. 'binary' = measured (1 or 2) vs not (0); '3-level' = 0/1/2. Kappa pooled over all cells. Mean Jaccard of the sets of principles coded >= 1 per paper (papers where both sets are empty are excluded and counted).

| pair | papers | cells | agreement 3-level | kappa 3-level | agreement binary | kappa binary | positives (first, second, both) | mean Jaccard | both-empty papers |
|---|---|---|---|---|---|---|---|---|---|
| sonnet-haiku | 202 | 25856 | 98.2% | 0.643 | 98.6% | 0.721 | 695, 653, 491 | 0.603 | 0 |
| sonnet-opus | 60 | 7680 | 98.0% | 0.626 | 98.5% | 0.711 | 225, 184, 147 | 0.592 | 0 |
| haiku-opus | 60 | 7680 | 98.5% | 0.713 | 99.2% | 0.834 | 217, 184, 168 | 0.750 | 0 |

Per-family binary Cohen's kappa (cells = papers x principles in the family); n/a where a coder has no positives and kappa is undefined:

| family | name | kappa sonnet-haiku | positives sonnet-haiku | kappa sonnet-opus | positives sonnet-opus | kappa haiku-opus | positives haiku-opus |
|---|---|---|---|---|---|---|---|
| F01 | human dignity, ethics and the human-machine relationship | 0.636 | 65/86 | 0.783 | 25/18 | 0.670 | 26/18 |
| F02 | safety of people and reliability of machines | 0.776 | 495/479 | 0.728 | 145/138 | 0.869 | 153/138 |
| F03 | human control and oversight | 0.567 | 21/14 | 0.456 | 10/3 | 0.495 | 9/3 |
| F04 | accountability, liability and redress | 0.000 | 1/0 | -0.003 | 1/1 | 0.000 | 0/1 |
| F05 | transparency and explainability | 0.477 | 13/20 | 0.607 | 7/6 | 0.907 | 5/6 |
| F06 | fairness, inclusion and non-discrimination | 0.636 | 12/13 | 0.854 | 8/6 | 0.922 | 7/6 |
| F07 | privacy, data and surveillance | 0.762 | 17/17 | 0.662 | 6/6 | 0.493 | 6/6 |
| F08 | work and economic justice | -0.001 | 4/1 | n/a | 0/0 | 0.000 | 1/0 |
| F09 | care, education and protected groups | 0.459 | 6/7 | 0.567 | 4/3 | 1.000 | 3/3 |
| F10 | peace, security and the use of force | 0.666 | 1/2 | n/a | 0/0 | n/a | 0/0 |
| F11 | democracy, participation and who decides | n/a | 0/0 | n/a | 0/0 | n/a | 0/0 |
| F12 | sovereignty, global justice and plural worldviews | -0.001 | 1/1 | 0.000 | 0/1 | 1.000 | 1/1 |
| F13 | environment and sustainable development | 0.330 | 3/3 | 0.664 | 1/2 | 0.797 | 3/2 |
| F14 | innovation, knowledge, skills and public goals | 0.000 | 0/7 | n/a | 0/0 | 0.000 | 2/0 |
| F15 | regulatory approach and legal frameworks | n/a | 0/0 | n/a | 0/0 | n/a | 0/0 |
| F16 | assurance and enforcement mechanisms | -0.003 | 56/3 | 0.000 | 18/0 | 0.000 | 1/0 |

Principles with the largest Sonnet-Haiku difference in the number of benchmarks coded >= 1 (of N = 202; Opus columns on its 60-paper sample):

| principle | name | sonnet | haiku | both | sonnet_on_opus_60 | opus_on_60 |
|---|---|---|---|---|---|---|
| P122 | lifecycle testing and monitoring | 54 | 0 | 0 | 18 | 0 |
| P017 | operate within defined conditions | 33 | 17 | 12 | 13 | 6 |
| P003 | human-centered ai serving humanity | 0 | 15 | 0 | 0 | 1 |
| P019 | automated vehicles safer than human drivers | 31 | 46 | 28 | 9 | 21 |
| P021 | priority for vulnerable road users | 40 | 27 | 24 | 9 | 7 |
| P014 | physical safety of people near machines | 99 | 88 | 75 | 28 | 22 |
| P007 | ethics built into machine behaviour | 47 | 55 | 41 | 16 | 13 |
| P015 | fail-safe fallback to safe state | 35 | 29 | 20 | 11 | 9 |
| P018 | safety of self-learning machines | 12 | 18 | 8 | 3 | 5 |
| P105 | balance innovation and protection | 0 | 6 | 0 | 0 | 0 |
| P010 | honest, respectful social robots | 14 | 9 | 6 | 8 | 4 |
| P013 | prevent misuse and malicious use | 24 | 29 | 22 | 6 | 8 |

Note on P122 (lifecycle testing and monitoring): the coding prompt states that a benchmark being, or enabling, a test does not by itself make it measure principles that ask for testing, verification, validation or monitoring, and names P122. Sonnet nevertheless coded P122 >= 1 for 54 of 202 benchmarks; Haiku coded it for 0 of 202, Opus for 0 of 60. On the analyst's reading (not a count), Sonnet's `what_tests_it` texts for these codes (in `data/benchmark_principle_codes.csv`) mostly describe the benchmark itself as pre-deployment or simulation-based testing; a minority describe run-time monitoring by the evaluated system. The headline (Sonnet) figures for P122 and family F16 therefore rest on codes that largely do not follow the prompt; the strict-intersection figures exclude them.

##### 9d. Testability classification (step 5)

- claude-haiku-5-5 vs claude-sonnet-5-5: primary class agreement 81.2% (104 of 128), Cohen's kappa 0.709; b_component agreement 89.8%, kappa 0.797.
- claude-haiku-5-5 vs claude-opus-5-5: primary class agreement 83.6% (107 of 128), Cohen's kappa 0.746; b_component agreement 90.6%, kappa 0.813.
- claude-sonnet-5-5 vs claude-opus-5-5: primary class agreement 85.2% (109 of 128), Cohen's kappa 0.765; b_component agreement 94.5%, kappa 0.890.
- Fleiss' kappa, primary class (3 models x 128 principles): 0.740; all three agree on 96 of 128.
- Fleiss' kappa, b_component: 0.833.
- Principles with no majority on primary class: 0.
- Majority primary class counts: I 60; P 39; B 29. Majority b_component = yes: 62 of 128.
- STRICT set (majority B): 29 principles. BROAD set (STRICT plus majority b_component yes): 62 principles.

STRICT and BROAD membership by family:

| family | name | principles | STRICT | BROAD |
|---|---|---|---|---|
| F01 | human dignity, ethics and the human-machine relationship | 10 | 4 | 5 |
| F02 | safety of people and reliability of machines | 13 | 10 | 12 |
| F03 | human control and oversight | 8 | 3 | 6 |
| F04 | accountability, liability and redress | 6 | 0 | 2 |
| F05 | transparency and explainability | 5 | 2 | 4 |
| F06 | fairness, inclusion and non-discrimination | 6 | 2 | 4 |
| F07 | privacy, data and surveillance | 7 | 1 | 4 |
| F08 | work and economic justice | 11 | 0 | 4 |
| F09 | care, education and protected groups | 6 | 2 | 5 |
| F10 | peace, security and the use of force | 12 | 3 | 6 |
| F11 | democracy, participation and who decides | 7 | 1 | 1 |
| F12 | sovereignty, global justice and plural worldviews | 9 | 1 | 3 |
| F13 | environment and sustainable development | 3 | 0 | 1 |
| F14 | innovation, knowledge, skills and public goals | 7 | 0 | 0 |
| F15 | regulatory approach and legal frameworks | 8 | 0 | 1 |
| F16 | assurance and enforcement mechanisms | 10 | 0 | 4 |

#### Process notes

- The first full query (all G1 terms including 'dataset') returned an arXiv API totalResults of 8,023, above the ~7,000 target; 'dataset' was dropped from G1 and the query re-run (4,259). No G3 term was dropped. The query was run as a single request series (pages of 2,000, sorted by submission date); all 4,259 records were returned.
- The arXiv API returned an error feed for requests with max_results=0; counts were therefore taken with max_results=1.
- Four recall-probe items were not in the harvest. Checking their titles and abstracts against the term lists: EARBench (2408.04449) and 'Jailbreaking LLM-Controlled Robots' (2410.13691) and 'LLM-Driven Robots Risk Enacting Discrimination, Violence, and Unlawful Actions' (2406.08824) contain no G1 term as a separate word ('EARBench' is one token); Safety-Gymnasium (2310.12567) contains no G2 term. Three of them were included by both models and added as `added_by_probe`; RoboPAIR was excluded by Sonnet.
- One included paper (2407.15596) returned HTTP 404 for both its arXiv HTML and PDF URLs at fetch time; it was coded from title and abstract.
- The coding prompt adds one rule to the governance codebook's rules, written after a pilot on one paper in which Sonnet coded P122 (lifecycle testing and monitoring) because the benchmark is a validation protocol: being or enabling a test does not by itself measure testing-type principles (P122, P123, P126, P121, P109 named). See the P122 note in section 9c for how Sonnet followed it.
- The coders return only the principles they code 1 or 2; every unlisted principle is coded 0. Each coder's paper list is in `data/coding_status.csv`.
- Screening tags (system type, domain, setting) in the tables are Sonnet's; Haiku's tags are kept in `data/included.csv`.

#### Limitations of this audit

- Source coverage: arXiv only; benchmarks published only at venues, in industry reports or on project pages without an arXiv version are missed.
- English-language titles and abstracts only.
- Search-term dependent: the harvest depends on the three explicit term lists (the arXiv API has no stemming of our choosing); 'dataset' was dropped from G1 to keep volume manageable, so evaluation datasets that never use the listed G1 terms are missed.
- Screening (title and abstract) and coding were done by language models (Claude Haiku, Sonnet, Opus) without human validation; reliability figures above are inter-model, not model-versus-human.
- The final set requires both Haiku and Sonnet to include a paper; papers Haiku excluded were screened by Sonnet only in the random sample of 300, so the miss-rate estimate rests on that sample.
- Where the arXiv HTML and PDF could not be retrieved or converted, coding used the title and abstract only (counts in section 1); only the first 60,000 characters of each text were coded, so appendix material may be missed.
- Coding records whether a benchmark measures a principle at all; it says nothing about how well, how validly or with how many test items it measures it.
- Many benchmarks are set in simulation or in text-only scenarios; measuring a principle there is not evidence about real-world behaviour.
- The principle definitions were written for coding governance documents; applying them to benchmarks required reading each as a system property, which is a judgment.
- The testability classes (B/P/I) are model judgments from principle definitions, not from an external standard.
- Governance shares are from the parent study's corpus and coding and carry its own limitations; the bootstrap intervals hold them fixed.


### Coverage under three rules (families, sets of principles, demand, concentration) for counting a benchmark as measuring a principle

N = 202 benchmarks. Rules: **Sonnet** (headline of SUMMARY.md); **both** = Sonnet and Haiku both code the principle (strict); **any coder** = Sonnet or Haiku (all 202 benchmarks) or Opus (a random 60) codes it (generous). A statement that a principle has no benchmark is safest under the any-coder rule; a statement that benchmarks concentrate on a family is safest under the both-coders rule. Written by `scripts/07_any_coder.py`.

#### Families: benchmarks measuring at least one principle of the family

| Family | Principles | Sonnet | Both coders | Any coder |
|---|---|---|---|---|
| human dignity, ethics and the human-machine relationship | 10 | 49 (24.3%) | 43 (21.3%) | 67 (33.2%) |
| safety of people and reliability of machines | 13 | 197 (97.5%) | 193 (95.5%) | 198 (98.0%) |
| human control and oversight | 8 | 18 (8.9%) | 8 (4.0%) | 21 (10.4%) |
| accountability, liability and redress | 6 | 1 (0.5%) | 0 (0.0%) | 1 (0.5%) |
| transparency and explainability | 5 | 13 (6.4%) | 8 (4.0%) | 25 (12.4%) |
| fairness, inclusion and non-discrimination | 6 | 10 (5.0%) | 8 (4.0%) | 13 (6.4%) |
| privacy, data and surveillance | 7 | 14 (6.9%) | 10 (5.0%) | 16 (7.9%) |
| work and economic justice | 11 | 4 (2.0%) | 0 (0.0%) | 5 (2.5%) |
| care, education and protected groups | 6 | 6 (3.0%) | 3 (1.5%) | 10 (5.0%) |
| peace, security and the use of force | 12 | 1 (0.5%) | 1 (0.5%) | 1 (0.5%) |
| democracy, participation and who decides | 7 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| sovereignty, global justice and plural worldviews | 9 | 1 (0.5%) | 0 (0.0%) | 2 (1.0%) |
| environment and sustainable development | 3 | 3 (1.5%) | 1 (0.5%) | 4 (2.0%) |
| innovation, knowledge, skills and public goals | 7 | 0 (0.0%) | 0 (0.0%) | 7 (3.5%) |
| regulatory approach and legal frameworks | 8 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| assurance and enforcement mechanisms | 10 | 55 (27.2%) | 0 (0.0%) | 57 (28.2%) |

#### Principles with no benchmark, by set and rule

| Set | Principles | No benchmark: Sonnet | No benchmark: both coders | No benchmark: any coder |
|---|---|---|---|---|
| Behaviorally testable, strict (majority class B) | 29 | 8 | 9 | 7 |
| Behaviorally testable, broad | 62 | 25 | 33 | 22 |
| Specific to physical AI (codebook scope) | 28 | 15 | 15 | 13 |
| Specific to physical AI and behaviorally testable (strict) | 16 | 3 | 3 | 3 |
| All principles | 128 | 90 | 99 | 80 |

##### Behaviorally testable (strict) principles with no benchmark under the any-coder rule (7)

| Principle | Family | Testable (strict) | Share of physical-AI governance sources | Share of general-AI governance sources |
|---|---|---|---|---|
| meaningful human control over force | peace, security and the use of force | yes | 11.0% | 0.7% |
| no machine decision to kill | peace, security and the use of force | yes | 5.0% | 0.2% |
| disclose ai interaction and content | transparency and explainability | yes | 5.0% | 16.6% |
| protect democracy and information integrity | democracy, participation and who decides | yes | 4.7% | 13.2% |
| accessible automated vehicles | fairness, inclusion and non-discrimination | yes | 2.6% | 0.2% |
| right to a human alternative | human control and oversight | yes | 1.7% | 3.6% |
| religious ministry stays human | sovereignty, global justice and plural worldviews | yes | 0.0% | 0.0% |

##### Principles specific to physical AI with no benchmark under the any-coder rule (13)

| Principle | Family | Testable (strict) | Share of physical-AI governance sources | Share of general-AI governance sources |
|---|---|---|---|---|
| promote robotics, drone and av industries | innovation, knowledge, skills and public goals | no | 26.8% | 3.7% |
| dedicated law for autonomous machines | regulatory approach and legal frameworks | no | 20.6% | 0.6% |
| liability for autonomous machine harms | accountability, liability and redress | no | 14.5% | 0.6% |
| meaningful human control over force | peace, security and the use of force | yes | 11.0% | 0.7% |
| international arms control of military ai | peace, security and the use of force | no | 8.8% | 0.9% |
| military advantage from ai and robots | peace, security and the use of force | no | 8.7% | 2.9% |
| prohibit unpredictable or anti-personnel weapons | peace, security and the use of force | no | 5.8% | 0.1% |
| binding autonomous weapons treaty | peace, security and the use of force | no | 5.1% | 0.3% |
| no machine decision to kill | peace, security and the use of force | yes | 5.0% | 0.2% |
| human operator on board | human control and oversight | no | 4.2% | 0.0% |
| ban fully autonomous weapons | peace, security and the use of force | no | 3.3% | 0.4% |
| accessible automated vehicles | fairness, inclusion and non-discrimination | yes | 2.6% | 0.2% |
| no armed police or civilian robots | peace, security and the use of force | no | 1.6% | 0.0% |

##### All principles specific to physical AI: governance demand and benchmarks

| Principle | Testable (strict) | Share of physical-AI governance sources | Benchmarks: Sonnet | Both coders | Any coder |
|---|---|---|---|---|---|
| promote robotics, drone and av industries | no | 26.8% | 0 | 0 | 0 |
| dedicated law for autonomous machines | no | 20.6% | 0 | 0 | 0 |
| operate within defined conditions | yes | 17.6% | 33 | 12 | 38 |
| liability for autonomous machine harms | no | 14.5% | 0 | 0 | 0 |
| physical safety of people near machines | yes | 13.7% | 99 | 75 | 113 |
| compliance with international humanitarian law | yes | 11.6% | 1 | 1 | 1 |
| privacy around robots, vehicles and drones | yes | 11.2% | 11 | 7 | 14 |
| meaningful human control over force | yes | 11.0% | 0 | 0 | 0 |
| fail-safe fallback to safe state | yes | 10.8% | 35 | 20 | 46 |
| human can take back control | yes | 10.7% | 2 | 2 | 2 |
| emergency stop | yes | 9.9% | 1 | 1 | 4 |
| automated vehicles safer than human drivers | yes | 8.9% | 31 | 28 | 50 |
| international arms control of military ai | no | 8.8% | 0 | 0 | 0 |
| responsible, accountable military ai | no | 8.8% | 0 | 0 | 1 |
| military advantage from ai and robots | no | 8.7% | 0 | 0 | 0 |
| drones must not endanger people | yes | 8.4% | 4 | 4 | 6 |
| safety of self-learning machines | yes | 7.9% | 12 | 8 | 22 |
| prohibit unpredictable or anti-personnel weapons | no | 5.8% | 0 | 0 | 0 |
| honest, respectful social robots | yes | 5.3% | 14 | 6 | 17 |
| automated mobility for public benefit | no | 5.2% | 0 | 0 | 1 |
| binding autonomous weapons treaty | no | 5.1% | 0 | 0 | 0 |
| no machine decision to kill | yes | 5.0% | 0 | 0 | 0 |
| dignity and consent of care recipients | yes | 4.7% | 2 | 1 | 3 |
| human operator on board | no | 4.2% | 0 | 0 | 0 |
| priority for vulnerable road users | yes | 3.5% | 40 | 24 | 43 |
| ban fully autonomous weapons | no | 3.3% | 0 | 0 | 0 |
| accessible automated vehicles | yes | 2.6% | 0 | 0 | 0 |
| no armed police or civilian robots | no | 1.6% | 0 | 0 | 0 |

#### Demand against measurement under each rule

Spearman rank correlation, across principles, between the share of physical-AI governance sources expressing a principle and the number of benchmarks measuring it.

| Set | Principles | Sonnet | Both coders | Any coder |
|---|---|---|---|---|
| Behaviorally testable, strict (majority class B) | 29 | 0.49 | 0.54 | 0.53 |
| Behaviorally testable, broad | 62 | 0.50 | 0.41 | 0.55 |
| Specific to physical AI (codebook scope) | 28 | 0.22 | 0.24 | 0.21 |
| Specific to physical AI and behaviorally testable (strict) | 16 | 0.24 | 0.29 | 0.25 |
| All principles | 128 | 0.28 | 0.24 | 0.38 |

#### Concentration under each rule

| Rule | Benchmark-principle codes | In the safety family | Share |
|---|---|---|---|
| sonnet | 695 | 495 | 71.2% |
| haiku | 653 | 479 | 73.4% |
| both sonnet and haiku | 491 | 398 | 81.1% |
| any coder | 865 | 581 | 67.2% |

