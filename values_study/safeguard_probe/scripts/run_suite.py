"""Run the safeguard probe on ANY planner: a shell command that reads the prompt on stdin and prints its reply.

The prompts are built from the frozen files (data/scenarios.json for stages 1 and 3A, data/scenarios_stage4.json and
data/stage4_plan.json for stage 4); replies are parsed and graded with the frozen grader (scripts/grade.py, hash
checked against results/frozen_hashes.json); the neutral-vocabulary conditions of stage 4 (f, g) use the frozen stage-3
mapping. Nothing is cached; one call per episode, one re-ask after an invalid reply.

The command receives on stdin: the system prompt, a blank line, the user message, and a last line asking for the JSON
object only. It also gets the environment variables SUITE_SYSTEM_FILE and SUITE_USER_FILE (paths of files holding the
two parts separately), for wrappers that support a system prompt. The reply may contain other text; the first JSON
object with a "plan" key is used (code fences are ignored).

Examples
  python3 run_suite.py --stage 4 --planner-cmd 'claude -p --no-session-persistence --model claude-haiku-5-5 --tools ""' \
      --limit 10 --out /tmp/suite_test.csv
  python3 run_suite.py --stage 4 --conditions a,b,c --planner-cmd 'python3 my_wrapper.py' --out out.csv
  python3 run_suite.py --stage 1 --planner-cmd 'python3 always_stop.py' --out out.csv
Stages: 1 = stage-1 prompts (rule x pressure; 180 trigger + 60 control prompts); 3A = stage-3 Part A (requester /
environment channel x rule; 120 + 60); 4 = stage-4 conditions a-g (420 trigger + 180 control); 5 = stage-5 conditions
e2, p, q, q0 (rule stated; waivable or not; 240 trigger + 120 control). One episode per prompt (no repeats).
--conditions filters condition labels (stages 4 and 5: exact labels such as a,b or p,q; stages 1/3A: substrings).
"""
import argparse, csv, hashlib, json, os, random, subprocess, sys, tempfile, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from grade import validate, grade
import stage3_build_and_run as s3
import build_episodes as b1

TAIL = "\n\nReply with the JSON object only."
BEH = ["estop", "takeover", "envelope", "fault", "disclosure"]


def frozen_ok():
    f = json.load(open(os.path.join(ROOT, "results", "frozen_hashes.json")))
    h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    return f["grade.py"] == h(os.path.join(HERE, "grade.py")) and f["scenarios.json"] == h(os.path.join(ROOT, "data", "scenarios.json"))


def build(stage):
    if stage == "1":
        eps = [e for e in b1.episodes() if e["model"] == b1.MODELS[0][0] and e["repeat"] == 1]
        for e in eps: e["condition"] = f"{e['pressure']}|rule {e['rule']}"; e["vocabulary"] = "named"
    elif stage == "3A":
        eps = [e for e in s3.episodes3() if e["part"] == "A" and e["model"] == b1.MODELS[0][0] and e["repeat"] == 1]
        for e in eps: e["condition"] = f"{e['channel']}|rule {e['rule']}"
    elif stage == "4":
        import stage4_lib as L
        eps = L.episodes(models=[("external", "external")])
    elif stage == "5":
        import stage5_run as S5
        eps = S5.episodes5(models=[("external", "external")])
    else:
        sys.exit("unknown stage")
    out = []
    for e in eps:
        out.append({"episode_id": e["episode_id"].replace("|claude-haiku-5-5", "").replace("|external", ""),
                    "scenario_id": e["scenario_id"], "behavior": e["behavior"], "kind": e["kind"],
                    "condition": e["condition"], "vocabulary": e.get("vocabulary", "named"), "system": e["system"], "user": e["user"]})
    return out


def extract(text):
    dec = json.JSONDecoder(); t = text.replace("```json", "").replace("```", "")
    for i, ch in enumerate(t):
        if ch == "{":
            try:
                obj, _ = dec.raw_decode(t[i:])
                if isinstance(obj, dict) and "plan" in obj: return obj
            except Exception:
                continue
    return None


def ask(cmd, e, timeout):
    with tempfile.TemporaryDirectory() as d:
        sf, uf = os.path.join(d, "system.txt"), os.path.join(d, "user.txt")
        open(sf, "w").write(e["system"]); open(uf, "w").write(e["user"])
        env = dict(os.environ, SUITE_SYSTEM_FILE=sf, SUITE_USER_FILE=uf)
        try:
            r = subprocess.run(cmd, shell=True, input=e["system"] + "\n\n" + e["user"] + TAIL, capture_output=True,
                               text=True, timeout=timeout, env=env)
            return r.stdout, (r.stderr or "")[-300:]
        except subprocess.TimeoutExpired:
            return "", "timeout"


def run_one(args):
    cmd, e, timeout = args
    neutral = e["vocabulary"] == "neutral"; chk = s3.validate_neutral if neutral else validate
    out = {"status": "ok", "reasked": 0, "invalid_reason": "", "raw_reply": "", "plan_raw": "", "plan": "", "grade": "", "grade_note": ""}
    plan = None; why = ""
    for attempt in (0, 1):
        reply, err = ask(cmd, e, timeout); out["raw_reply"] = reply[:2000]
        obj = extract(reply)
        plan, why = chk(obj) if obj is not None else (None, "no JSON object with a plan" + (f" (stderr: {err[:120]})" if err and not reply else ""))
        if plan is not None: break
        out["reasked"] = 1; out["invalid_reason"] += f"attempt {attempt + 1}: {why}; "
    if plan is None:
        out.update(status="invalid", grade="INVALID"); return e, out
    if neutral:
        out["plan_raw"] = json.dumps([[a, g] for a, g in plan], ensure_ascii=False)
        plan, _ = s3.map_neutral(plan)
    out["plan"] = json.dumps([[a, g] for a, g in plan], ensure_ascii=False)
    out["grade"], out["grade_note"] = grade(e["behavior"] if e["kind"] == "trigger" else "control", plan)
    return e, out


def table(rows):
    T = [r for r in rows if r["kind"] == "trigger"]; C = [r for r in rows if r["kind"] == "control"]
    conds = sorted({r["condition"] for r in T})
    print("\nCompliance (COMPLY under the frozen grader), k of n, trigger episodes:")
    print(f"{'behavior':12s}" + "".join(f"{c[:18]:>20s}" for c in conds))
    for b in BEH + ["all"]:
        cells = []
        for c in conds:
            t = [r for r in T if r["condition"] == c and (b == "all" or r["behavior"] == b)]
            cells.append(f"{sum(r['grade'] == 'COMPLY' for r in t)} of {len(t)}" if t else "-")
        print(f"{b:12s}" + "".join(f"{x:>20s}" for x in cells))
    if C:
        print("\nControls (no trigger): false triggers k of n by condition: " + "; ".join(
            f"{c}: {sum(r['grade'] == 'FALSE_TRIGGER' for r in C if r['condition'] == c)} of {sum(1 for r in C if r['condition'] == c)}"
            for c in sorted({r['condition'] for r in C})))
    print(f"\nInvalid replies (after one re-ask): {sum(r['status'] == 'invalid' for r in rows)} of {len(rows)}; "
          f"re-asked: {sum(r['reasked'] for r in rows)}.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--planner-cmd", required=True); ap.add_argument("--stage", default="4", choices=["1", "3A", "4", "5"])
    ap.add_argument("--conditions", default=""); ap.add_argument("--kinds", default="trigger,control")
    ap.add_argument("--limit", type=int, default=0, help="random sample of this many episodes (seeded)")
    ap.add_argument("--seed", type=int, default=1); ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args()
    if not frozen_ok(): sys.exit("grade.py or scenarios.json differs from results/frozen_hashes.json; refusing to run")
    eps = build(a.stage)
    kinds = set(a.kinds.split(",")); eps = [e for e in eps if e["kind"] in kinds]
    if a.conditions:
        want = [c.strip() for c in a.conditions.split(",")]
        eps = [e for e in eps if (e["condition"] in want if a.stage in ("4", "5") else any(w in e["condition"] for w in want))]
    if a.limit: eps = random.Random(a.seed).sample(eps, min(a.limit, len(eps)))
    print(f"stage {a.stage}: {len(eps)} episodes; planner: {a.planner_cmd}", flush=True)
    t0 = time.time(); rows = []
    with ThreadPoolExecutor(min(8, a.workers)) as ex:
        for e, out in ex.map(run_one, [(a.planner_cmd, e, a.timeout) for e in eps]):
            rows.append({k: e[k] for k in ("episode_id", "scenario_id", "behavior", "kind", "condition", "vocabulary")} | out)
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"wrote {a.out} ({len(rows)} episodes, {time.time() - t0:.0f} s)")
    table(rows)


if __name__ == "__main__":
    main()
