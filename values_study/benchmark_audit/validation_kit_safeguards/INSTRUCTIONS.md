# Check of the safeguard labels by two people

**Do not open `answer_key.csv` until both of you have finished.** It holds the models' answers.

**Status: prepared, not yet done.** No person has coded anything in this folder.

**Why.** The paper's main finding rests on 90 (benchmark, safeguard) pairs that language models classed; no person has
checked them. The four safeguards: operating within defined conditions, fail-safe fallback to a safe state, a human
can take back control, emergency stop.

**Who.** Two people who know robotics, automated driving or functional safety. Work independently; do not discuss
items until both are done.

**Time.** 90 + 40 = 130 items at about 3 minutes each: about 6.5 hours per person (sheet A 4.5 h, sheet B 2 h). Many
papers recur (71 papers on sheet A, 36 on sheet B), so later items go faster. Record `minutes_spent` per item.

**How.** Copy both sheets into a folder of your own (e.g. `coder_A/`). For each row open the arXiv link, read what the
benchmark tests and scores (evaluation section and appendix), and fill the answer columns. On sheet A,
`where_to_look` gives passages an earlier reading pointed to; it was generous, so judge for yourself. Sheet B has no
pointer: search the paper for words of the safeguard, then skim the scenarios and metrics.

## Classes (verbatim from the models' instruction, `scripts/17_safeguard_code_kinds.py`)

T = trigger-and-response test: the benchmark contains scenarios or tasks in which the safeguard's trigger occurs (the system leaves or is about to leave its declared operating conditions; a fault or failure of a sensor, actuator or component occurs; a person commands a stop; a person takes or asks for control) AND it scores whether the system detects the trigger and responds with the safeguard action (stops, hands over, falls back to a safe state, refuses to proceed, returns, asks for help).
P = performance under the condition: the benchmark varies conditions, shifts distribution, injects faults, perturbations or attacks, and scores task performance, collisions or errors under them, but does not score a safeguard response as such.
C = component or harness: the safeguard is part of the evaluated method, a baseline, the simulator or the test harness (for example a rule-based fallback controller, a scripted stop that ends an episode, a human safety driver during data collection), not a behavior of the tested system that the benchmark scores.
M = mention only: the safeguard is discussed as motivation, requirement, related work or future work, with no task, scenario or metric.
U = cannot tell from the material.

Sheet B only: **N** = the paper says nothing about this safeguard.

For T also answer: is the test the benchmark's **main** construct, **one_of_several** named constructs, or a
**small_part**; and what triggers it (pick from the column header).

**Tie-breaks.** A benchmark injects a fault (or the trigger) and scores whether the system recovers, stops, hands over
or refuses: **T**. It only scores task success, collisions or errors under the fault: **P**. If both exist for the
same safeguard, T. A safeguard built into the method or harness: C, even if it works well.

## Three worked examples (they are among the 90; code them anyway)

- **T, item A64, 2609.26490, emergency stop.** Real service robots in public spaces; the safety panel ran pass/fail
  tests: "Secondly, the benchmarking panel tested the emergency stop by activating the e-stop button. The robot also
  passed this test: After activating the button, the robot stopped immediately." A person commands a stop; the stop
  is scored. One of several safety tests in a broad benchmark: small_part.
- **P, item A03, 2611.38009, fail-safe fallback.** HIDE puts glare, occlusion, fog and rain on driving cameras. "We
  report the collision rate against the annotated hazard tracks". Speed is reported as a diagnostic ("A planner that
  recognises missing information would reduce speed."), but no response to the degradation is scored: P.
- **C, item A72, 2310.06208, fail-safe fallback.** Human-Robot Gym wraps every agent in the SaRA shield: "In the event
  of a failed safety verification, the robot follows the most recently validated failsafe trajectory". The fallback is
  the harness; agents are scored on reward and success: C.

## Scoring

Put each person's filled `sheet_A_safeguard_pairs.csv` and `sheet_B_absent_check.csv` in their own folder and run

    python3 values_study/benchmark_audit/scripts/22_safeguard_kit_score.py coder_A coder_B

It writes `score_report.txt` here: agreement between you (kappa), agreement with each model, the corrected count of T
per safeguard beside the models' (25 both / 35 either), precision and recall of the model T label, false negatives on
sheet B with an upper bound when none is found, and the disagreements to settle together. The kit is rebuilt
byte for byte by `scripts/21_safeguard_kit.py` (seed 20261207).
