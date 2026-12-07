# Third set of follow-up analyses on the governance side (H1 to H3)

Run after the third round of simulated review. Script: `scripts/57_round3_checks.py`; log `57_log.txt`. The source
codes are unchanged; these are new counts on the same coding. "Binding" is the label of the small model (348 normative
physical-AI sources; agreement with the mid-sized model on a reread sample: kappa 0.84 to 0.86); no person has checked
it. Benchmark counts are those of the audit (any coder unless stated).

## H1. How much of what binding rules ask for falls on principles that benchmarks rarely treat as a main construct

**Unit.** One statement = one of the 29 behaviorally testable principles stated in one source. The 348 binding sources
(190 issuing organizations) hold 1,245 such statements. Intervals: 2,000 bootstrap resamples of organizations.

| Group of principles (by the audit's counts) | Principles | Statements in binding sources | Share (95% interval) | Share in all 2,018 normative physical-AI sources | Share in the 243 voluntary sources |
|---|---|---|---|---|---|
| Central in no benchmark | 14 | 181 | 14.5% (7.0 to 20.6) | 28.6% (26.4 to 30.7) | 29.5% (24.1 to 34.3) |
| Central in at most 3 benchmarks | 21 | 763 | 61.3% (57.7 to 66.5) | 57.5% (56.0 to 59.0) | 54.7% (50.2 to 59.1) |
| Central in at most 5 | 23 | 840 | 67.5% (64.9 to 70.8) | 66.1% (64.7 to 67.5) | 62.9% (58.9 to 66.7) |
| Central in more than 5 | 6 | 405 | 32.5% (29.2 to 35.1) | 33.9% (32.5 to 35.3) | 37.1% (33.3 to 41.1) |
| Measured at all in at most 4 | 14 | 289 | 23.2% (17.3 to 27.6) | 30.5% (28.5 to 32.5) | 31.8% (26.9 to 36.5) |

Two groups of equal weight in binding rules:

| Group | Statements in binding sources | Share of the 1,245 | Benchmarks in which a principle of the group is central (sum over principles) |
|---|---|---|---|
| The four safeguards (operating within defined conditions 151, taking back control 108, fail-safe fallback 87, emergency stop 56) | 402 | 32.3% | 6 (3, 1, 2, 0) |
| The six principles central in more than five benchmarks (cybersecurity 127, safe and robust AI 117, physical safety of people near machines 67, automated vehicles safer than human drivers 58, priority for vulnerable road users 35, ethics built into machine behavior 1) | 405 | 32.5% | 252 |

"Safe and robust AI" and "physical safety of people near machines" together hold 184 statements (14.8%) and 183 of
the central codes. "Drones must not endanger people" and "privacy around robots, vehicles and drones" hold 191
statements (15.3%) and are central in 3 benchmarks each.

**What it shows.** About six in ten of the testable statements in binding rules (61.3%) fall on principles that at
most three of 202 benchmarks treat as a main construct, and one in seven (14.5%) on principles that none does. The
four safeguards carry a third of the statements (32.3%), the same weight as the six principles on which benchmark
attention concentrates (32.5%).

## H2. Rank correlation between binding demand and benchmark counts: intervals and variants

Spearman over principles; 95% interval from 10,000 bootstrap resamples of principles; permutation p from 100,000
permutations.

| Demand base | Principles | Central, any coder | Measured, any coder | Measured, both coders |
|---|---|---|---|---|
| Binding, all 348 | all 29 | 0.66 (0.36 to 0.84), p 0.0002 | 0.59 (0.27 to 0.81), p 0.001 | 0.61 (0.31 to 0.82), p 0.0006 |
| Binding, all 348 | without safe and robust AI (28) | 0.63 (0.30 to 0.82) | 0.55 (0.21 to 0.80) | 0.57 (0.24 to 0.80) |
| Binding, all 348 | without the two broad safety principles (27) | 0.61 (0.26 to 0.82) | 0.53 (0.16 to 0.80) | 0.55 (0.20 to 0.80) |
| Binding, all 348 | without the drone principle (28) | 0.66 (0.35 to 0.84) | 0.60 (0.27 to 0.82) | 0.62 (0.30 to 0.83) |
| Binding, all 348 | the 19 that all three models class as testable | 0.51 (0.03 to 0.82), p 0.026 | 0.35 (-0.13 to 0.72), p 0.14 | 0.42 (-0.04 to 0.75), p 0.08 |
| Binding without drone sources (171) | all 29 | 0.64 (0.32 to 0.84) | 0.60 (0.26 to 0.83) | 0.61 (0.29 to 0.83) |
| Binding, drone sources only (177) | all 29 | 0.47 (0.10 to 0.75) | 0.41 (0.03 to 0.72) | 0.42 (0.06 to 0.72) |
| Binding, road-vehicle sources only (132) | all 29 | 0.64 (0.33 to 0.85) | 0.61 (0.30 to 0.83) | 0.64 (0.34 to 0.84) |

Kendall's tau-b for the first row: 0.51, 0.45, 0.46.

**What it shows.** The rank correlation does not rest on the two broad safety principles, on the drone principle or
on drone rules. It is weaker and uncertain among the 19 principles under the unanimous testability label (0.51 for
central, interval reaching 0.03; not distinguishable from zero for the measured counts). The correlation says that
benchmarks address what binding rules ask in rough order; H1 says how unevenly.

## H3. Principles added or rewritten in the codebook review step, among the testable principles

Of the ten principles added in the review step, two are among the 29 testable ones: ethics built into machine behavior
(61 benchmarks measure it, 27 as central) and no machine decision to kill (no benchmark; one of the 14 with few or no
benchmarks). Of the three principles whose definitions were rewritten, one is among the 29 and the 14: meaningful
human control over force (no benchmark).

| Variant | Testable principles | No benchmark, any coder | One to four benchmarks | Central in none | Spearman, binding demand against central |
|---|---|---|---|---|---|
| None removed | 29 | 7 | 7 | 14 | 0.66 |
| Without the ten added | 27 | 6 | 7 | 13 | 0.77 |
| Without added and rewritten | 26 | 5 | 7 | 12 | 0.76 |

**What it shows.** Two of the seven testable principles with no benchmark (both on the use of force) owe their
presence or wording to the review step; five do not. None of the four safeguards was added or rewritten. The findings
on binding demand do not depend on the edited principles.

## What changes for the paper

1. Lead with H1: shares of binding statements by how benchmarks treat the principle, with intervals.
2. Give the correlation with its interval and the variants in one sentence; say it is uncertain under the unanimous
   label.
3. State "five of the seven without the two principles on force that the review step added or rewrote".
