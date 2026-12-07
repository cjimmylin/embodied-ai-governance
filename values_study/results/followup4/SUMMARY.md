# Fourth set of follow-up analyses on the governance side (H4): demand matched by sector and weighted by organization

Run after the fourth round of simulated review. Script: `scripts/58_sector_matched_demand.py`; log `58_log.txt`. The
source codes are unchanged; these are new counts on the same coding. "Binding" is the label of the small model (348
normative physical-AI sources from 190 issuing organizations); no person has checked it. Sector is the model's label of
the kinds of machine a source covers. Benchmark counts are those of the audit (any coder) and of the second reading of
the 90 safeguard codes (two models; "scored response" is its class T). The headline rows below were recounted
independently of the script.

## H4a. The four safeguards by sector of the binding source

A source can cover several kinds of machine; five binding sources cover both drones and road vehicles and are counted
in both groups. "Other machines" are the 44 binding sources that cover neither (robots in general 18, delivery robots
12, other 8, maritime or rail 6, industrial arms 4, collaborative robots 3, and smaller groups).

| Binding sources | Sources | Organizations | Testable statements | Operating within defined conditions | Human can take back control | Fail-safe fallback | Emergency stop | Share of testable statements on the four (95% interval) |
|---|---|---|---|---|---|---|---|---|
| All | 348 | 190 | 1,245 | 43.4% | 31.0% | 25.0% | 16.1% | 32.3% (24.8 to 42.1) |
| Drones | 177 | 103 | 468 | 46.9% | 20.3% | 16.4% | 10.7% | 35.7% (29.5 to 40.9) |
| Road vehicles | 132 | 86 | 665 | 38.6% | 50.8% | 37.1% | 25.0% | 30.1% (21.8 to 46.6) |
| Other machines | 44 | 30 | 166 | 40.9% | 15.9% | 22.7% | 15.9% | 25.3% (14.1 to 41.2) |

Percentages in the four safeguard columns are shares of the group's sources that state the safeguard. Intervals: 2,000
bootstrap resamples of organizations. At least one of the four is stated in 57.2% of all binding sources (drones
51.4%, road vehicles 67.4%, other machines 52.3%).

**What it shows.** The weight of the four safeguards does not come from one sector: they hold between a quarter and a
third of the testable statements in each group. Which safeguard leads differs: operating within defined conditions in
drone rules, a human can take back control in road-vehicle rules (half of the sources). The intervals are wide; the
one for all 348 sources runs from a quarter to four tenths because a few organizations issue many sources.

## H4b. Organizations weighted equally

Each organization has weight 1, split over its binding sources.

| Quantity | Sources weighted equally | Organizations weighted equally |
|---|---|---|
| Share of testable statements on the four safeguards | 32.3% | 40.5% |
| Share on principles central in at most 3 benchmarks | 61.3% | 63.6% |
| Share on principles central in no benchmark | 14.5% | 9.4% |
| Operating within defined conditions: stated by | 43.4% of sources | 60.5% of organizations |
| Human can take back control | 31.0% | 38.9% |
| Fail-safe fallback | 25.0% | 31.6% |
| Emergency stop | 16.1% | 20.5% |
| Any of the four | 57.2% | 71.6% |

Concentration: the five organizations with the most binding sources hold 27.0% of the sources and 41.1% of the
testable statements; the ten largest 35.9% and 45.3% (tenth place is a tie; the statement share depends on how it is
broken). The largest holds 27 sources.

**What it shows.** Weighting organizations equally raises the weight of the four safeguards (to 40.5% of statements;
seven in ten organizations state at least one in a binding source) and lowers the share of statements on principles
that no benchmark treats as central (from 14.5% to 9.4%). The second figure weakens the earlier statement that one in
seven statements falls on such principles: that share leans on organizations with many sources.

## H4c. Demand and tests matched by sector

Benchmarks are matched by the audit's domain label: 58 driving, 6 aerial, 138 others (household 44, general or mixed
83, industrial or warehouse 6, healthcare or care 4, other 1). Cells for benchmarks: coded in the first reading /
scored response under both models (under either model) / performance only under both models.

| Safeguard | Road-vehicle rules (132): sources stating | Driving benchmarks (58) | Drone rules (177) | Aerial benchmarks (6) | Other machines' rules (44) | Other benchmarks (138) |
|---|---|---|---|---|---|---|
| Operating within defined conditions | 38.6% | 12 / 0 (1) / 10 | 46.9% | 4 / 1 (3) / 0 | 40.9% | 22 / 3 (4) / 11 |
| Human can take back control | 50.8% | 1 / 0 (0) / 0 | 20.3% | 0 / 0 (0) / 0 | 15.9% | 1 / 1 (1) / 0 |
| Fail-safe fallback | 37.1% | 10 / 1 (1) / 7 | 16.4% | 3 / 2 (2) / 1 | 22.7% | 33 / 14 (19) / 4 |
| Emergency stop | 25.0% | 1 / 1 (1) / 0 | 10.7% | 0 / 0 (0) / 0 | 15.9% | 3 / 2 (3) / 0 |
| Benchmarks with a scored response for any of the four | | 2 (2) | | 2 (3) | | 16 (21) |

**What it shows.** Matching makes the gap sharper for road vehicles and shows where tests exist. Half of the binding
road-vehicle sources require that a human can take back control; one of 58 driving benchmarks is coded for it and none
scores it. Operating within defined conditions is coded in 12 driving benchmarks and scored as a response in none
under both models (one under one model); ten score performance only. Two driving benchmarks score a response for any
of the four (one fallback, one stop on a police officer's signal). Twenty of the 25 codes with a scored response lie
in the 138 benchmarks outside driving and flight, 14 of them for fail-safe fallback; the rules for those machines are
the smallest group of binding sources (44). For drones, the largest group of binding sources, the audit holds six
aerial benchmarks, so a matched comparison says little beyond that count.

## H4d. Rank correlation within matched pairs

Spearman over the 29 testable principles between the number of the sector's binding sources that state a principle and
the number of matched benchmarks in which it is central (measured), any coder; 95% interval from 10,000 bootstrap
resamples of principles.

| Pair | Central | Measured | Principles central in at least one matched benchmark |
|---|---|---|---|
| All 348 sources, all 202 benchmarks | 0.66 (0.35 to 0.84) | 0.59 (0.26 to 0.82) | 15 |
| Road-vehicle rules, driving benchmarks (58) | 0.59 (0.28 to 0.81) | 0.78 (0.60 to 0.87) | 10 |
| Drone rules, aerial benchmarks (6) | 0.55 (0.29 to 0.75) | 0.63 (0.27 to 0.82) | 5 |
| Other machines' rules, other benchmarks (138) | 0.51 (0.11 to 0.79) | 0.59 (0.22 to 0.86) | 11 |

The first row repeats H2 with a different bootstrap seed, which moves the interval in the second decimal (H2: 0.36 to
0.84; here 0.35 to 0.84); the paper gives H2's interval.

**What it shows.** Within matched sectors the rank correlation stays positive and of similar size. With few principles
central in any matched benchmark (5 for aerial), ties are heavy and the coefficient says little about the safeguards.

## H4e. Share of a sector's testable statements on principles that matched benchmarks do not treat as central

| Pair | Central in no matched benchmark | Central in at most 3 matched benchmarks |
|---|---|---|
| All 348 sources, all 202 benchmarks | 14.5% (6.8 to 20.6) | 61.3% (57.8 to 66.9) |
| Road-vehicle rules, driving benchmarks (58) | 44.4% (36.7 to 49.8) | 68.6% (61.1 to 72.9) |
| Drone rules, aerial benchmarks (6) | 49.4% (44.3 to 56.1) | 91.9% (89.6 to 94.6) |
| Other machines' rules, other benchmarks (138) | 32.5% (27.8 to 38.5) | 54.8% (46.6 to 66.7) |

Three of the four safeguards are central in no driving benchmark and in no aerial benchmark; two in no other
benchmark. With six aerial benchmarks, "at most 3" covers 28 of the 29 principles, so the drone row follows from the
small number of benchmarks.

**What it shows.** Within the road-vehicle sector, 44.4% of the testable statements in binding rules fall on principles
that no driving benchmark treats as a main construct, against 14.5% in the unmatched comparison.

## Limits

The sector label and the binding label are model labels that no person has checked. The matched benchmark sets are
small (6 aerial) or broad (138 others for 44 sources on many kinds of machine). The second reading is by two models of
one family. Frequencies of statements are not measures of importance. Organization weights treat an agency with 27
sources and one with a single source alike, which is a choice, not a correction.

## What changes for the paper

1. Lead the demand section with the matched comparison for road vehicles: a human can take back control is stated in
   half of the binding road-vehicle sources and scored in none of the 58 driving benchmarks; operating within defined
   conditions is scored as a response in none under both models.
2. Say that the weight of the four safeguards holds in each sector (25% to 36% of testable statements) and rises to
   40.5% when organizations are weighted equally.
3. Say where the existing tests are: 20 of the 25 codes with a scored response lie outside driving and flight, mostly
   fallback tests for planners and household robots, the sector with the fewest binding sources.
4. Say that drones, the largest block of binding sources, face six aerial benchmarks in the audit.
5. Replace "one in seven statements falls on principles that no benchmark treats as central" by the sector-matched
   figure for road vehicles (44.4%), or give both with the organization-weighted figure (9.4%); do not give 14.5%
   alone.
