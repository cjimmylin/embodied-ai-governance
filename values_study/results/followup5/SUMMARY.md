# Fifth set of follow-up analyses on the governance side (H5): sensitivity of the binding-demand figures

Run after the fifth round of simulated review. Script: `scripts/59_demand_sensitivity.py`; log `59_log.txt`. Same
coding as H4; no model calls. "Binding" is the label of the small model; no person has checked it. Intervals are 95%,
from 2,000 bootstrap resamples of organizations, unless stated. The headline rows were recounted independently of the
script (twice: by a separate function inside the script and by a separate recount from the raw tables).

The question: how far do "the four safeguards hold about a third (32.3%) of the testable statements in binding
sources" and "half of the binding road-vehicle sources require that a human can take back control (50.8%)" depend on
(a) the few organizations with many sources, (b) the grouping of four principles, (c) the principles added or
rewritten in the codebook's review step, (d) the binding label, (e) the unit of count?

## H5a. Leaving out the largest organizations

"Largest" means the organizations with the most of the 348 binding sources (27, 23, 20, 13 and 11 sources for the
first five). At tenth place four organizations are tied; over the six ways of choosing two of them the share on the
four moves by at most 0.4 points. The capped variant keeps at most three sources per organization, drawn at random
(mean of 200 draws).

| Variant | Sources / organizations | Share of testable statements on the four | Any of the four stated | Road vehicles: sources / organizations | Road: human can take back control | Road: statements on principles central in no driving benchmark |
|---|---|---|---|---|---|---|
| All | 348 / 190 | 32.3% (24.5 to 42.3) | 57.2% | 132 / 86 | 50.8% (42.4 to 60.6) | 44.4% (36.8 to 49.5) |
| Without the 5 largest organizations | 254 / 185 | 41.5% (38.5 to 44.3) | 60.6% | 94 / 83 | 52.1% (41.7 to 63.3) | 39.8% (36.4 to 43.5) |
| Without the 10 largest | 223 / 180 | 42.1% (39.3 to 44.9) | 63.7% | 86 / 79 | 57.0% (47.0 to 67.4) | 40.7% (37.3 to 44.3) |
| At most 3 sources per organization | 251 / 190 | 39.7% (35.7 to 43.4) | 60.9% | 102 / 86 | 52.4% (42.2 to 62.8) | 41.3% (37.1 to 45.7) |

The interval for all 348 sources differs in the second decimal from the one in H4 (24.8 to 42.1) because the bootstrap
seed differs; the paper gives H4's.

**What it shows.** The largest issuers state the four safeguards less often than the others. Leaving them out, or
capping them, raises the share on the four from 32.3% to about 40% to 42% and narrows the interval. "About a third" is
therefore the low end of the variants, not a figure that the large issuers produce. "Half of the binding road-vehicle
sources require that a human can take back control" holds in every variant (51% to 57%; 54% and 58% when the
five or ten largest issuers are ranked within road vehicles and left out). The share of road-vehicle
statements on principles that no driving benchmark treats as central falls a little, from 44.4% to about 40%.

## H5b. Composition and grouping

| Set of principles | Statements of 1,245 | Share |
|---|---|---|
| Operating within defined conditions (rank 1 of the 29 by binding sources) | 151 | 12.1% |
| Human can take back control (rank 5) | 108 | 8.7% |
| Fail-safe fallback (rank 6) | 87 | 7.0% |
| Emergency stop (rank 10) | 56 | 4.5% |
| The four together | 402 | 32.3% |
| With one of the four left out | 251 to 346 | 20.2% to 27.8% |
| With two left out | 143 to 259 | 11.5% to 20.8% |
| For comparison: the four testable principles with the most statements | 507 | 40.7% |
| For comparison: the six testable principles central in the most benchmarks | 405 | 32.5% |

**What it shows.** The 32.3% is a sum of four parts, of which operating within defined conditions is the largest (12.1
points); any three of the four still hold a fifth to more than a quarter of the testable statements. A share of this
size is not unusual for four frequently stated principles (the four most stated hold 40.7%). Shares of a set of
principles depend on how finely the codebook divides them, so the comparison rows are context, not tests.

## H5c. The codebook's review step

The review step added 10 principles and rewrote 3. Among the 29 testable principles, two were added and one was
rewritten; none of the four safeguards is among them. With those principles removed from the testable set, the share on
the four is 32.3% to 32.4%, and the rank correlation between binding demand and the number of benchmarks in which a
principle is central is 0.66 with all 29, 0.77 without the two added, 0.66 without the one rewritten and 0.76 without
all three.

**What it shows.** The review step does not touch the safeguard figures.

## H5d. The binding label

Among the 156 normative physical-AI sources that the small and the mid-sized model both read:

| Binding according to | Sources | Testable statements | Share on the four | Any of the four stated |
|---|---|---|---|---|
| The small model | 23 | 88 | 44.3% | 78.3% |
| Both models | 18 | 70 | 41.4% | 77.8% |
| The mid-sized model | 19 | 73 | 41.1% | 78.9% |
| Either model | 24 | 91 | 44.0% | 79.2% |

These bases are very small (about 20 sources) and show direction only. Over all 2,018 normative physical-AI sources,
by the level of the small model's legal-force label:

| Level | Sources | Share of testable statements on the four | Any of the four stated |
|---|---|---|---|
| Binding | 348 | 32.3% (24.7 to 42.3) | 57.2% |
| Draft or proposed | 99 | 22.2% (18.0 to 28.1) | 50.5% |
| Voluntary | 243 | 14.6% (10.8 to 19.5) | 28.8% |
| Not applicable (no legal force to speak of) | 1,328 | 10.6% (9.2 to 11.9) | 16.2% |

**What it shows.** On the double-read sample, whose label is used changes the share by about three points. The weight
of the four safeguards is specific to binding sources: it is twice that in voluntary sources (32.3% against 14.6%) and
three times that in sources with no legal force.

## H5e. Unit of count

When each organization counts a principle once (it states a safeguard if any of its binding sources does), the four
safeguards hold 288 of 728 organization-principle pairs, 39.6% (36.6 to 42.7); for road vehicles 153 of 366, 41.8%
(36.8 to 47.8).

## Limits

"Binding" is a model label, checked against a second model on 23 sources only. The cuts (5 largest, 10 largest, at
most 3) are arbitrary. Everything rests on one coding of the sources, which no person has checked. Frequencies of
statements are not measures of importance.

## What changes for the paper

1. Present "about a third" as the low end: the share is 40% to 42% without the largest issuers, with a cap per
   organization, with organizations weighted equally or counted once. Give one sentence and a pointer.
2. Say that the road-vehicle figure for taking back control holds in every variant (51% to 58%).
3. Give the four parts of the share once (12.1, 8.7, 7.0 and 4.5 points).
4. Say that the weight of the four is specific to binding sources: 32.3% against 14.6% in voluntary sources.
5. Say that none of the four safeguards was added or rewritten in the codebook's review step.
