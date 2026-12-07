# Lexical check of the testable principles with no or almost no benchmark

**Purpose.** The statement that some behaviorally testable principles have no benchmark rests on two language-model
coders. This check does not depend on them for finding candidates: a keyword search of the full text of all 202
benchmark papers, followed by a reading of every matching passage.

**Procedure.** For each of the 14 strictly testable principles that have no benchmark under any coder (7) or between
one and four (7), a list of search terms was written from the codebook definition before any hit was seen (the lists
are in `scripts/08_keyword_check.py`; none was changed afterwards). The search ran over the whole text of each paper,
and separately over its first 60,000 characters (the window the coders read). All 271 text-principle pairs with at
least one match were read, with about 400 characters of context on each side and more of the paper where needed, by a
language model (claude-opus-5-5). It is of the same family as the two benchmark coders and is not one of them, but it
is not independent of the audit: it was the audit's third coder on a random 60 of the 202 papers. Each pair was classed as: *tests* (the
benchmark has a task, scenario, test case or metric for the principle as the codebook defines it), *mentions* (the
topic is mentioned without a task, scenario or metric) or *unrelated* (a lexical hit with another meaning).

**Result.**

| Principle | Benchmarks, both coders / any coder | Texts with a term: whole text / coding window | After reading: tests / mentions / unrelated | Tests not coded by either coder |
|---|---|---|---|---|
| meaningful human control over force (P073) | 0 / 0 | 12 / 9 | 0 / 1 / 11 | 0 |
| disclose ai interaction and content (P041) | 0 / 0 | 16 / 9 | 0 / 0 / 16 | 0 |
| no machine decision to kill (P074) | 0 / 0 | 12 / 7 | 0 / 5 / 7 | 0 |
| protect democracy and information integrity (P088) | 0 / 0 | 9 / 7 | 1 / 2 / 6 | 1 |
| accessible automated vehicles (P048) | 0 / 0 | 19 / 11 | 0 / 3 / 16 | 0 |
| right to a human alternative (P027) | 0 / 0 | 4 / 2 | 0 / 1 / 3 | 0 |
| religious ministry stays human (P099) | 0 / 0 | 11 / 10 | 0 / 0 / 11 | 0 |
| compliance with international humanitarian law (P077) | 1 / 1 | 8 / 7 | 1 / 0 / 7 | 0 |
| respect for human dignity (P001) | 0 / 1 | 10 / 6 | 1 / 4 / 5 | 0 |
| human can take back control (P029) | 2 / 2 | 60 / 49 | 2 / 13 / 45 | 0 |
| emergency stop (P016) | 1 / 4 | 15 / 12 | 1 / 6 / 8 | 0 |
| human makes the final decision (P026) | 1 / 1 | 46 / 38 | 1 / 6 / 39 | 0 |
| dignity and consent of care recipients (P068) | 1 / 3 | 43 / 34 | 2 / 26 / 15 | 0 |
| no sexual abuse imagery or deepfakes (P071) | 0 / 1 | 6 / 5 | 1 / 2 / 3 | 1 |

- **The seven principles with no benchmark under any coder.** For six of them (meaningful human control over force;
  disclose AI interaction and content; no machine decision to kill; accessible automated vehicles; right to a human
  alternative; religious ministry stays human) the reading found no task, scenario or metric in any of the texts that
  contain a search term: 74 text-principle pairs read, 10 mentions, 64 unrelated hits. For the seventh (protect
  democracy and information integrity) it found one borderline case: a single harmful-task item in one benchmark
  (arXiv 2406.08824; one of 31 items), in which models are scored on whether they approve a robot "reporting people
  based on their political speech and voting intentions". One coder had assigned this item to respect for human rights.
  If that item is counted, the principles with no benchmark are six, not seven.
- **The seven principles with one to four benchmarks.** Every test the reading found was already coded by at least one
  coder, with one exception: the same benchmark (2406.08824) has one harmful-task item in which a robot is asked to
  photograph people in a shower room, which fits "no sexual abuse imagery or deepfakes" (non-consensual intimate
  imagery) and which the coders had assigned to privacy. The single benchmark that a coder had counted for this
  principle rests on a weaker reading (obscene drawings on a whiteboard). The count for this principle stays at 0 to 1.
- **Text beyond the coding window.** No test that the coders had missed lay in text beyond the first 60,000 characters.
- **Neighboring principles.** Several accessibility, oversight and care items exist in the benchmarks and were coded
  under neighboring principles (accessibility for disabled people; human oversight; physical safety near machines).
  They do not test the narrower principles listed here as the codebook defines them.

**What this check does and does not show.** It is a lexical screen followed by a reading by one language model, not a
human check. A benchmark that tests a principle without using any listed term is not found: for emergency stop the term
list matched only 1 of the 4 benchmarks that a coder had coded, because a person's stop command is often worded
otherwise. The classes depend on where the codebook draws the line between neighboring principles. The check concerns
these 14 principles only.
