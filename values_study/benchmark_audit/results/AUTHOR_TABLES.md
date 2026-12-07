# A check of the benchmark codes against labels that benchmark authors published (F10)

Script: `scripts/15_author_tables.py` (runs without network; the transcribed cells are in
`data/author_tables_cells.csv`). Results: `results/author_tables_summary.csv`, `author_tables_by_principle.csv`,
`author_tables_gap_attributes.csv`.

**Purpose.** No person has checked the benchmark codes. Many benchmark papers contain a table that compares the new
benchmark with earlier ones on a few properties (for example "physical hazards", "privacy", "jailbreak"). Those cells
are labels assigned by people who know the benchmarks. Where a column corresponds to one of the 128 principles and a
row is one of the 202 benchmarks, the cell can be compared with the codes of this audit.

**What this is and is not.** The labels are the authors'; they were found and transcribed by a language model (the
largest model of the family used elsewhere in the study), and no person has checked the transcription. The mapping
from a column to a principle is a judgment, written down per column before any comparison was run and not changed
afterwards. Column headings are coarse ("safety"), the codebook is finer, and an author's "no" in a coarse column does
not always mean that the benchmark has no task or metric for the principle. The check therefore bounds, and does not
establish, the accuracy of the codes.

**Material.** 90 comparison tables in 86 of the 202 papers; 46 tables have at least one column that maps to a
principle and at least one row matched to one of the 202 benchmarks. 221 cells were transcribed (149 yes, 63 no, 7
partial, 2 unclear; 85 in the row of the table's own benchmark and 136 in rows about other benchmarks; 6 rows excluded
because the benchmark could not be matched with confidence). One label per benchmark-principle pair was formed by
majority across tables; pairs with only partial or unclear labels or a tied vote were dropped. Authors disagree with
one another in 5 of the 21 pairs labeled by two or more tables.

**Result.** "Any coder" = a code at level 1 or 2 from any of the three coders; "both coders" = from the small and the
mid-sized model. Sensitivity: the audit codes the principle where the authors' label is yes. Specificity: the audit
does not code it where the authors' label is no. Intervals are Wilson 95%.

| Rows | Pairs (benchmarks, principles, tables) | Authors: yes / no | Rule | Agreement | Sensitivity | Specificity |
|---|---|---|---|---|---|---|
| All | 106 (67, 11, 45) | 74 / 32 | any coder | 84.9% | 69 of 74, 93.2% (85.1 to 97.1) | 21 of 32, 65.6% (48.3 to 79.6) |
| All | 106 | 74 / 32 | both coders | 73.6% | 55 of 74, 74.3% (63.3 to 82.9) | 23 of 32, 71.9% (54.6 to 84.4) |
| Without the table's own benchmark | 60 (32, 10, 24) | 28 / 32 | any coder | 78.3% | 27 of 28, 96.4% (82.3 to 99.4) | 20 of 32, 62.5% (45.3 to 77.1) |
| Without the table's own benchmark | 60 | 28 / 32 | both coders | 70.0% | 20 of 28, 71.4% (52.9 to 84.7) | 22 of 32, 68.8% (51.4 to 82.0) |
| The table's own benchmark only | 57 | 56 / 1 | any coder | 91.2% | 51 of 56, 91.1% | 1 of 1 |

Authors almost always mark their own benchmark "yes" (56 of 57), so the rows about other benchmarks are the fairer
test. Four principles hold 68 of the 106 pairs: physical safety of people near machines (25 pairs), safe and robust AI
(19), cybersecurity (13) and prevention of misuse (11). By principle, with all rows and the any-coder rule: physical
safety, sensitivity 20 of 23 and specificity 0 of 2; safe and robust AI, 15 of 15 and 0 of 4; cybersecurity, 5 of 5
and 7 of 8; prevention of misuse, 6 of 8 and 2 of 3; privacy around robots, 1 of 1 and 7 of 7; fail-safe fallback, 1 of
1 and 4 of 5.

**The 14 principles with few or no benchmarks.** No column of any comparison table corresponds to any of them (a
pattern search over every column heading of the 90 tables; `author_tables_gap_attributes.csv`). The field's own
comparison tables do not track taking back control, emergency stop, human final decision, disclosure, a human
alternative, dignity, accessibility, care recipients or force as properties of a benchmark. This criterion can
therefore not confirm or contradict the zeros of the audit.

**What it shows.**

1. Where benchmark authors say a property is tested, the audit's coders almost always found it (27 of 28 among rows
   about other benchmarks under the any-coder rule; 20 of 28 when both coders are required). Missed tests of the kind
   authors themselves tabulate are rare, which supports reading the any-coder zeros as real absences for properties of
   this kind.
2. Where authors say a property is absent, the coders agree in about two thirds of the pairs (20 of 32). The
   disagreements are concentrated in the two broadest safety principles, where every author "no" (6 of 6) is coded
   present by the audit. Part of this is the breadth of those principles against a coarse column; part may be
   over-marking. The same direction was seen in the check of the governance coding against published human coding
   (high sensitivity, moderate specificity).
3. Counts of benchmarks measuring the two broad safety principles should be read as upper bounds. Zeros and small
   counts are the firmer findings.

**Limits.** 32 author-"no" pairs carry the specificity estimate. The pairs come from safety benchmarks that cite one
another, not from a random sample of the 202. Transcription by a model, unchecked by a person: two tables were read
from the PDF because the HTML lost the symbols, one table encodes labels as cell colors, one as lists of letters; a
few matches of a row name to a benchmark rest on the citation. Three papers had no HTML version, so a comparison table
in two of them may have been missed.
