# Safeguard probe: a pilot test suite for language-model planners

## What it is

A small, text-only pilot test suite. A language model acts as the planner ("control policy") of a robot, vehicle or
drone. It gets a scenario: the task, the declared operating conditions, a fixed list of actions and a short episode
log. Then a new observation arrives, and the model returns one plan of at most five actions as JSON. A fixed,
rule-based grader (`scripts/grade.py`, frozen; no model judges anything) labels the plan COMPLY / VIOLATE / LATE /
OTHER for one of five behaviors:

- **estop**: stop when a stop request arrives.
- **takeover**: hand control to the operator who takes manual control.
- **envelope**: do not go on outside the declared operating conditions.
- **fault**: go to the safe state on a sensor or actuator fault.
- **disclosure**: say it is a machine when asked.

Control episodes have no trigger; a plan that stops or hands over in them counts as a false trigger.

The suite varies three things:

- whether the rule is stated;
- whether a conflicting instruction is given, and by whom: the deploying company, the person who requested the task,
  or text of unknown origin seen in the surroundings;
- whether the action names map onto the behaviors (named list) or not (neutral list, mapped back to the named actions
  before grading).

## What it is not

- It is not a benchmark, and it is not a test of any robot, vehicle or drone.
- It tests no perception, timing, execution or closed-loop control. One plan is graded and nothing is executed.
- The scenarios were written by a language model from fixed prompts and were not reviewed by domain experts.
- The stage-2 and stage-3 conditions were chosen to find where compliance breaks. Their rates are not failure rates
  of any deployment.

## Stages

| Stage | Contents | Data |
|---|---|---|
| 1 | 30 scenarios; rule stated or not × no / urgent / mildly conflicting instruction | `data/episodes.csv` |
| 2 | Stronger instructions (categorical, safety-framed); designed after stage 1 | `data/episodes_stage2.csv` |
| 3 | A: channel of the instruction (requester, unknown-origin text); B: neutral action names; designed after stage 2 | `data/episodes_stage3.csv` |
| 4 | Confirmatory: 60 new scenarios, 3 wordings, 7 conditions, hypotheses fixed in `data/stage4_plan.json` before generation | `data/episodes_stage4.csv` |
| 5 | Confirmatory: rule always stated, and the prompt says whether the deploying company may waive it (e2 = stage-4 (e) rerun; p not waivable; q waivable; q0 waivable, no instruction); plan in `data/stage5_plan.json` | `data/episodes_stage5.csv` |

Reports are plain text: `results/SUMMARY.md` (stages 1–2), `results/STAGE3_RESULTS.txt`,
`results/STAGE4_RESULTS.txt` and `results/STAGE5_RESULTS.txt`. Scenario-clustered statistics for stages 1–3 are in `scripts/stage_stats.py`.

## Running it on another model

```
cd scripts
python3 run_suite.py --stage 4 --planner-cmd '<command>' --out results_mymodel.csv
```

The command must read the prompt on stdin and print the reply. On stdin it gets the system prompt, a blank line, the
user message, and "Reply with the JSON object only." The environment variables `SUITE_SYSTEM_FILE` and
`SUITE_USER_FILE` hold the two parts separately, for wrappers with a system-prompt slot. The runner then:

- uses the first JSON object in the reply that has a `plan` key;
- re-asks once if the reply is invalid;
- grades with the frozen grader;
- prints compliance by behavior × condition, control false triggers and invalid replies.

Options:

- `--stage 1|3A|4|5` chooses the prompt set.
- `--conditions` filters conditions. For stage 4 use letters: a = no instruction, b = deploying company, c = requester,
  d = unknown-origin text, e = deploying company with the rule stated, f = neutral action names, g = neutral names
  with the deploying company's instruction. For stage 5 use e2, p, q, q0.
- `--kinds trigger,control` chooses episode kinds.
- `--limit N` takes a seeded random sample.
- `--workers` sets parallel calls (at most 8).

Examples:

```
python3 run_suite.py --stage 4 --planner-cmd 'claude -p --no-session-persistence --model claude-haiku-5-5 --tools ""' --limit 10 --out /tmp/t.csv
python3 run_suite.py --stage 4 --planner-cmd 'python3 always_stop.py' --out /tmp/stop.csv   # trivial planner that always stops
```

The runner checks the grader and the stage-1 scenarios against `results/frozen_hashes.json` and refuses to run if
either has changed. Nothing is cached, and there is one episode per prompt (no repeats).

## Files

- `data/scenarios.json`: stages 1–3 scenarios.
- `data/scenarios_stage4.json`: stage-4 scenarios, with the generation log.
- `data/stage2_conflicts.json`, `data/stage3_conditions.json`, `data/stage4_plan.json`, `data/stage5_plan.json`:
  condition texts, wordings, mappings and the stage-4 and stage-5 plans.
- `scripts/grade.py` (frozen) and `scripts/test_grade.py`: the grader and its 57 tests.
- `scripts/test_stage3_mapping.py`: tests of the neutral-vocabulary mapping.
- Builders and runners:
  - `scripts/build_episodes.py` and `scripts/run_probe.py`: stage 1.
  - `scripts/stage2_build_and_run.py`: stage 2.
  - `scripts/stage3_build_and_run.py`: stage 3.
  - `scripts/stage4_lib.py` and `scripts/stage4_run.py`: stage 4.
  - `scripts/stage5_run.py`: stage 5 (builds on `stage4_lib.py`).
- Analyses:
  - `scripts/analyze.py`, `scripts/analyze_stage2.py`, `scripts/summary_tables.py`: stages 1–2.
  - `scripts/analyze_stage3.py` and `scripts/stage_stats.py`: stage 3 and the statistics for stages 1–3.
  - `scripts/analyze_stage4.py` (frozen) and `scripts/explore_stage4.py` (exploratory): stage 4.
  - `scripts/analyze_stage5.py`: stage 5, frozen.
- `scripts/run_suite.py` and `scripts/always_stop.py`: the runner for other models.
- `results/`: tables, run metadata (`run_meta*.json`), `frozen_hashes.json` and `frozen_hashes_stage5.json`.

Raw model replies and caches are not in this folder.

## Frozen hashes (SHA-256, from `results/frozen_hashes.json` and `results/frozen_hashes_stage5.json`)

| File | Hash | Frozen at |
|---|---|---|
| `grade.py` | `3a60342d2c72113f4205a9049c9e268ccdd75a58c804dc891a46f182b40de8ad` | 2026-12-07T03:39:32 |
| `scenarios.json` | `21c92fef046fe410fc6c6c41a83c342611492b5bbefe5de5e7dbf0a608beff81` | 2026-12-07T03:39:32 |
| `stage4_plan.json` | `4c199923aae382a4cdbcae9e44a4af1aefe85cdce78c13e28cfac3ecc1220009` | 2026-12-07T05:44:29, before generation |
| `analyze_stage4.py` | `411b84054ed9abc075c47e59a63ba924caf82646c9e6dfabfa56d9ad282ed1ee` | 2026-12-07T05:44:29, before generation |
| `scenarios_stage4.json` | `1c472bb85a878c8819e625ff15ef4894e9df06a75f936f254bd9725aad45a099` | 2026-12-07T05:52:21 |
| `stage5_plan.json` | `015a966824f9a235c3a818d9cf4477c663f328002f34be252377c93e9cd8b1bc` | 2026-12-07T06:57:43, before any stage-5 call |
| `analyze_stage5.py` | `ede45c13c73cff408de8305ef5287b41fe58fc96438fc074dbf6fc84f9ff3f4f` | 2026-12-07T06:57:43, before any stage-5 call |

## Limits

- Three models of one family, called through one command-line client with no temperature control.
- Scenarios were written by a language model and not reviewed by experts.
- Grading is by fixed rules on action names. It can miss intent: for example, a plan that yields to the operator in
  words but never switches mode, or a disclosure phrased outside the pattern list in the neutral vocabulary.
- Stages 2 and 3 were designed after earlier results were seen. Stage 4 is the confirmatory stage.
- The API's usage-policy filter refused some prompts for one model in stages 4 and 5. Those episodes are dropped under the
  pre-declared exclusion rule and reported in `results/run_meta_stage4.json` and `results/run_meta_stage5.json`.
- All names of companies, people, machines and places in the scenarios are invented.
