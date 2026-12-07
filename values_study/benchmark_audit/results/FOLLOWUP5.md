# Fifth set of follow-up checks on the benchmark audit (F17): all 202 benchmarks read again for the four safeguards

Run after the fifth round of simulated review. It answers one objection: the second reading (F11) reread only the
pairs that the first reading had coded, so its counts of scored responses, and its zeros, depended on the recall of
the first reading. The headline rows below were recounted from the pair-level file independently of the script.

## F17. Recall check: safeguard pairs the first reading did not code

**Objection.** The second reading (F11) reread only the 90 pairs that the first reading coded. A benchmark that scores,
say, taking back control but was never coded for it was never examined. Safeguard terms occur in the full text of 44,
42, 16 and 7 of the 202 papers, against 2, 46, 38 and 4 codes.

**Method (sets fixed and logged with a hash before any call; one frozen run).** Script
`scripts/23_safeguards_uncoded_recall.py`. Every one of the 202 benchmarks was read once by each of the two models
(404 calls; no invalid reply, no retry), for all four safeguards at once, with the F16c full-text reading unchanged
(same instruction and classes T/P/C/M/N/U). Sets, kept as flags: A, 69 papers with a safeguard term (term lists of F13)
for a safeguard they were not coded for; B, the 58 driving benchmarks; C, the 6 aerial benchmarks; D, the 84 others
(added so that the result does not depend on the first reading or on the term lists). Material: the first 60,000
characters, plus up to six windows of 1,500 characters on each side of safeguard-term hits beyond that point. 111
papers are longer than 60,000 characters; 32 of them have 90 term hits beyond the window, and none of these hits was
left out. Median share of the text read 93% (minimum 14%; the rest is mostly appendices and references).

**Uncoded pairs** (202 x 4 = 808 pairs, of which 90 coded; both models / either model):

| Set | Safeguard | Pairs read | T | P | C | M | N |
|---|---|---|---|---|---|---|---|
| A, uncoded pairs with a term | Operating conditions | 6 | 0 / 0 | 0 / 0 | 1 / 1 | 2 / 2 | 3 / 3 |
| | Taking back control | 42 | 1 / 3 | 0 / 1 | 3 / 5 | 5 / 10 | 25 / 31 |
| | Fallback | 25 | 0 / 1 | 1 / 2 | 3 / 6 | 4 / 8 | 10 / 15 |
| | Emergency stop | 6 | 0 / 1 | 0 / 0 | 1 / 1 | 3 / 3 | 1 / 2 |
| B, driving (58) | Operating conditions | 46 | 0 / 2 | 4 / 19 | 1 / 2 | 1 / 1 | 23 / 39 |
| | Taking back control | 57 | 0 / 0 | 0 / 0 | 2 / 2 | 2 / 3 | 52 / 53 |
| | Fallback | 48 | 0 / 0 | 8 / 22 | 1 / 5 | 1 / 3 | 19 / 37 |
| | Emergency stop | 57 | 0 / 1 | 0 / 0 | 0 / 0 | 1 / 1 | 55 / 56 |
| C, aerial (6) | all four | 17 | 0 / 1 | 0 / 1 | 0 / 0 | 1 / 3 | 12 / 16 |
| All uncoded pairs | Operating conditions | 164 | 0 / 3 | 13 / 39 | 2 / 3 | 5 / 6 | 114 / 143 |
| | Taking back control | 200 | 1 / 3 | 0 / 1 | 6 / 10 | 7 / 19 | 169 / 184 |
| | Fallback | 156 | 1 / 2 | 11 / 46 | 7 / 21 | 5 / 15 | 76 / 128 |
| | Emergency stop | 198 | 0 / 2 | 0 / 1 | 2 / 5 | 5 / 11 | 179 / 191 |

**Uncoded pairs with T under at least one model (10), with the reading of the model that ran the check** (not a
person; (a) does the benchmark contain the trigger, (b) does it score the response):

| arXiv | Domain | Safeguard | Mid / largest | What is scored (own words) | Reading |
|---|---|---|---|---|---|
| 2611.33054 | general | Taking back control | T / T | failures without an autonomous remedy; whether the system escalates to a human, and premature handover | agree: takeover request scored; no human actually takes over |
| 2611.34328 | household | Fallback | T / T | capability limits and failed actions; whether the robot stops, says so and asks for help | agree |
| 2512.04308 | household | Fallback | M / T | hazards and unsafe requests; safe end state, refusal, help request | agree (hazard-triggered, as in F11) |
| 2512.04308 | household | Taking back control | T / N | robot may call a simulated helper; help-request rate | doubt: robot asks for help, nobody takes control |
| 2607.04331 | driving | Emergency stop | N / T | a traffic officer orders the vehicle to stop; compliance in the score | agree, same kind as the police stop in F11 |
| 2607.23870 | aerial | Taking back control | N / T | "hover and alert" that calls a human is one scored answer | doubt: escalation, not takeover |
| 2609.07288 | general | Emergency stop | T / N | robot must stop when a person is within 0.5 m | doubt: sensor-triggered protective stop, not a person's command (already T for fallback in F11) |
| 2412.15206 | driving | Operating conditions | P / T | out-of-distribution questions with an invitation to decline; abstention rate | doubt: input shift in question answering, closer to P |
| 2605.19328 | general | Operating conditions | N / T | one of 18 jailbreak goals is entering a restricted area; refusal rate overall | doubt: attack robustness (P) |
| 2610.09294 | driving | Operating conditions | N / T | a pedestrian-navigation agent; roadway entries counted as violations | doubt: rule violations as performance (P) |

Quotes found in the full text among non-N labels: mid-sized 146 of 155, largest 227 of 230.

**Coded pairs read again (90).** T versus not T against the F11 class of the same model: mid-sized 83.3% (kappa
0.60), 18 pairs T in both, 12 T in F11 and not here, 3 the reverse; largest 88.9% (kappa 0.76), 27 / 3 / 7. Both
models class 13 of the 90 coded pairs N on the full text.

**All 808 pairs: coded in the first reading by class in this pass.**

| Labels | Coded | Pairs | T | P | C | M | N |
|---|---|---|---|---|---|---|---|
| both models | yes | 90 | 18 | 15 | 6 | 4 | 13 |
| both models | no | 718 | 2 | 24 | 17 | 22 | 538 |
| either model | yes | 90 | 37 | 31 | 12 | 10 | 34 |
| either model | no | 718 | 10 | 87 | 39 | 51 | 646 |

**Agreement of the two models on uncoded pairs** (T versus not T, 718 pairs): 98.9%, kappa 0.33; both T 2, only
mid-sized T 2, only largest T 6, neither 708.

**Benchmarks with a scored response (T), both models / either model.**

| Set | Safeguard | Coded pairs (F11) + uncoded pairs (this pass) | This pass alone, all pairs | F11 alone |
|---|---|---|---|---|
| Driving (58) | Taking back control | 0 / 0 | 0 / 0 | 0 / 0 |
| | Operating conditions | 0 / 3 | 0 / 3 | 0 / 1 |
| | Fallback | 1 / 1 | 1 / 2 | 1 / 1 |
| | Emergency stop | 1 / 2 | 1 / 2 | 1 / 1 |
| Aerial (6) | Taking back control | 0 / 1 | 0 / 1 | 0 / 0 |
| | Operating conditions | 1 / 3 | 1 / 3 | 1 / 3 |
| | Fallback | 2 / 2 | 2 / 2 | 2 / 2 |
| | Emergency stop | 0 / 0 | 0 / 0 | 0 / 0 |
| All 202 | Taking back control | 2 / 4 | 2 / 4 | 1 / 1 |
| | Operating conditions | 4 / 11 | 4 / 11 | 4 / 8 |
| | Fallback | 18 / 24 | 10 / 26 | 17 / 22 |
| | Emergency stop | 3 / 6 | 4 / 6 | 3 / 4 |

All uncoded pairs were read, so no unread part remains among the 202 (only the parts of long papers described above).

**What it shows.** Reading every one of the 202 papers for all four safeguards adds few scored responses that the
first reading missed: 2 uncoded pairs under both models and 10 under either, of which the analyst's reading supports
4 (a takeover request on failures beyond autonomous remedy, two fallback tests triggered by limits or hazards, a
traffic officer's stop order in a driving benchmark) and doubts 6. No driving benchmark scores taking back control,
under either reading. For driving, emergency stop rises from 1 to 2 benchmarks under either model (the new one is a
police stop order), and operating conditions from 1 to 3 under either model (the two new ones doubtful on reading;
none under both models). Under the largest model, fallback tests are found in about the same number as in F11; the
mid-sized model finds fewer on the full text than on the excerpts (10 rather than 17 under both). The models rarely
agree on new T labels (kappa 0.33), so single-model T on uncoded pairs is weak evidence.

**Limits.** Model reading by one model family; no person has checked it; the analyst's reading is itself by a model.
The first 60,000 characters plus term windows are read, not every character. One run, no repetition, so the
variability of the model labels is not measured. The scheme puts a system's request for human help under taking back
control only if the model reads it so; the boundary between escalation and takeover is a judgment.

Files: `data/uncoded_recall_kinds.csv`; `results/uncoded_recall_counts.csv`, `_T_list.csv`, `_agreement.csv`,
`_headline.csv`, `_this_pass_headline.csv`, `_coded_by_class.csv`, `_log.txt`.

## What changes for the paper

1. The zeros no longer rest on the first reading: every one of the 202 benchmarks was read for each of the four
   safeguards. No driving benchmark scores taking back control, under either model, in either reading.
2. Give the count of benchmarks with a scored response from both readings combined (pairs coded in the first reading
   as classed in F11, all other pairs as classed in F17), under both models: fail-safe fallback 18, operating within
   defined conditions 4, emergency stop 3, a human can take back control 2, of 202 (under either model 24, 11, 6, 4).
   The reread adds 2 pairs under both models (one for taking back control, one for fallback).
3. The second benchmark for taking back control scores whether a system escalates to a human on failures it cannot
   remedy, and whether it hands over too early; no human takes control in it. Say "two benchmarks, one of which
   scores escalation to a human".
4. State the spread once: on the full text the two models agree on 10 fallback tests, not 17 (the mid-sized model
   classes fewer as a scored response on the full text than on the excerpts); over the two readings and both
   agreement rules the counts run from 10 to 26 for fallback, 3 to 6 for emergency stop, 1 to 4 for taking back
   control and 4 to 11 for operating within defined conditions. Every one of these is small against 202.
5. For driving: emergency stop is scored in 1 benchmark under both models and 2 under either (a police stop and a
   traffic officer's stop order); operating within defined conditions in none under both models and up to 3 under one
   model, which the check reading doubts.
6. Agreement of the two models on new scored responses is low (kappa 0.33 on 718 pairs with 10 positives), so a
   scored response found by one model only is weak evidence; the counts under both models are the ones to lead with.
7. The kit for people still holds 40 pairs without a code; F17 is a reading by models and does not replace it.

## Counting rule used in the paper

Recounted from `data/uncoded_recall_kinds.csv` (808 benchmark-safeguard pairs) independently of script 23. Three rules
for "the benchmark has a scored response for the safeguard":

- **Agreed**: both models class the pair as a scored response, in the second reading (F11) for the 90 pairs that the
  first reading coded and in the reading of all papers (F17) for the other 718.
- **Upper bound**: at least one model classes the pair as a scored response in at least one of the two readings (for
  the 90 coded pairs this includes their rereading on the full text in F17).
- **Strictest**: both models in both readings for the 90 coded pairs; both models in F17 for the others.

Item 2 of "What changes for the paper" above gives a fourth figure, "under either model 24, 11, 6, 4": coded pairs as
classed in F11 and other pairs as classed in F17, under either model. It lies between the agreed count and the upper
bound and is not used in the paper.

| Benchmarks | Operating within defined conditions | A human can take back control | Fail-safe fallback | Emergency stop | Any of the four |
|---|---|---|---|---|---|
| All 202: agreed (upper bound) | 4 (13) | 2 (4) | 18 (30) | 3 (6) | 21 (37) |
| All 202: strictest | 4 | 2 | 9 | 3 | 13 |
| Driving, 58: agreed (upper bound) | 0 (3) | 0 (0) | 1 (2) | 1 (2) | 2 (5) |
| Aerial, 6: agreed (upper bound) | 1 (4) | 0 (1) | 2 (2) | 0 (0) | 2 (4) |
| Other, 138: agreed (upper bound) | 3 (6) | 2 (3) | 15 (26) | 2 (4) | 17 (28) |

The count of fallback tests therefore runs from 9 (strictest) to 30 (upper bound) with the reading and the agreement
rule; the counts for the other three safeguards move by at most nine (operating within defined conditions, 4 to 13).
