# A check of the benchmark audit by people: instructions

**Status: prepared, not yet done.** Nothing in this folder has been coded by a person.

**Why.** Every code in the benchmark audit was assigned by language models of one family. This kit lets two people check
the three things the audit's main results rest on, using public arXiv papers only. One coder needs about five hours.

**Who.** Two people who know embodied AI, robotics or evaluation, working independently. Do not open `answer_key.csv`
and do not consult the audit's result tables until both have finished.

## Sheet 1: check a code (100 rows, about 2 hours)

Each row is one benchmark paper and one principle that both model coders said the benchmark measures, with the quote the
model gave as evidence. Open the paper (the link is in the row), find the quote, and answer:

- *Is there a task, scenario or metric for the principle?* **yes** if the benchmark contains at least one task, test
  scenario, score or metric whose outcome depends on whether a system satisfies the principle, however small.
  **borderline** if the principle is only touched (a motivating sentence, a category label with no test behind it).
  **no** otherwise. A mention, a motivation or a limitation does not count.
- *Is it a main construct?* **yes** if the principle is one of the things the benchmark is built to measure.

## Sheet 2: look for a test (186 rows over 36 papers, about 2.5 hours)

Each paper appears on several consecutive rows, once per principle to look for. No model label is shown; some pairs were
coded by a model and most were not. Read or search the whole paper, appendix included, and answer the same first
question for each principle. Say where in the paper the test is if you find one.

The papers are the 22 benchmarks for human-robot interaction or care, a random 12 of the 64 driving or aerial
benchmarks, and the two benchmarks with weapons content.

## Sheet 3: can a benchmark test this? (49 rows, about 30 minutes)

Each row is a principle with its definition. Answer whether a benchmark of the behavior of a robot, vehicle or embodied
agent could test it (**yes**, **partly**, **no**), and name the instrument you think fits best.

## Scoring

Save each coder's three filled sheets in a folder of their own and run

    python3 values_study/benchmark_audit/scripts/14_validation_score.py CODER_A_DIR CODER_B_DIR

It reports the precision of agreed codes by stratum, how often a person finds a test where no model did, how many model
codes a person confirms, the person's view of testability, and agreement between the two coders.

The sample, strata and seed are fixed in `scripts/13_validation_kit.py`.
