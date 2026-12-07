# Sixth follow-up on the benchmark audit (F18)

Run after the sixth round of simulated review. A check of the seventh draft against the data found that, for the 82
benchmarks of the search without value terms, only the 8 benchmark-safeguard pairs coded in the first reading had been
read again (F15), so the statement that these benchmarks hold no scored response was not supported for the other 320
pairs. F18 reads every one of the 82 benchmarks for each of the four safeguards, as F17 did for the 202. The counts
were recounted from `data/unselected_recall_kinds.csv` independently of the script: 328 pairs, 82 benchmarks, no pair
classed as a scored response by either model in either reading. No person has checked these labels.

## F18. The 82 benchmarks found without value terms, read for each safeguard

**Method.**
1. All 82 benchmarks of the sample drawn without value terms, each read once by each of the two models (mid-sized and largest) for all four safeguards at once (`scripts/24_safeguards_unselected_recall.py`, a wrapper around script 23, which is unchanged).
2. Instruction, schema and classes byte-identical to F17 (instruction sha256 7c8ab295…; a call on an F17 material hits the F17 cache, confirming identity).
3. Material as in F17: the first 60,000 characters of the full text, plus up to six windows of 1,500 characters on each side of safeguard-term hits beyond them.
4. The paper list and every paper's material were fixed and hashed before any call (list sha256 ffceace9…, materials sha256 5dd1849a…, 06:58:01; first call 06:58:04). All 82 texts were on disk; none had to be fetched, none is unread.
5. Counting rule as in "Counting rule used in the paper": agreed = both models, the 8 coded pairs as classed in F15 and the other 320 as classed here; upper bound = any model in either reading.

**Calls.** 164 (82 x 2), no invalid reply, no retry. 41 of the 82 papers are longer than 60,000 characters; 9 safeguard-term hits lie beyond the window and all 9 were inside the added excerpts. Median share of a paper read 99.5% (minimum 27%); 4.31 of 5.83 million characters in total (74%; the unread part is in the long papers, mostly appendices and references).

| Benchmarks | Operating within defined conditions | A human can take back control | Fail-safe fallback | Emergency stop | Any of the four |
|---|---|---|---|---|---|
| All 82: agreed (upper bound) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| Driving, 6: agreed (upper bound) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |

Classes of the 328 pairs in this reading, both models / either model: coded pairs (8): P 2 / 3, C 3 / 4, N 1 / 3, T 0 / 0; other pairs (320): P 8 / 34, C 10 / 26, M 1 / 4, N 257 / 300, T 0 / 0. Agreement of the two models on scored response versus not: 320 of 320 uncoded pairs and, against F15, 8 of 8 coded pairs per model (kappa undefined, no pair classed as a scored response). Quotes found in the full text among non-N labels: mid-sized 36 of 39, largest 54 of 56.

**Pairs that any model classes as a scored response.** None. There is therefore no pair to read; the analyst's reading (itself by a model) has nothing to check.

Files: `data/unselected_recall_kinds.csv` (328 rows); `results/unselected_recall_counts.csv`, `_class_distribution.csv`, `_T_list.csv` (empty), `_agreement.csv`, `_log.txt`.

## What changes for the paper

1. The statement can now be made for all pairs: none of the 82 benchmarks found without value terms scores a response
   to any of the four safeguards, under either model, in either reading (328 pairs). It is a reading by two models of
   one family, not checked by a person.
2. Together with the 32 widely used suites (128 pairs, no scored response on excerpts or on the full text), no
   benchmark or suite outside the audit's query was found to score a response.
