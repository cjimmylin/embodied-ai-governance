"""Stage 5 runner (design in data/stage5_plan.json, frozen with scripts/analyze_stage5.py; hashes in
results/frozen_hashes_stage5.json). Prompts are built with stage4_lib (imported, not edited).
  python3 stage5_run.py --check     # build all prompts, assert e2 == stage-4 (e) byte for byte, print examples
  python3 stage5_run.py --freeze    # record hashes (plan, analysis script, stage-4 scenarios, grader) + timestamp
  python3 stage5_run.py --dry       # 12 episodes, parsing only (compliance not shown)
  python3 stage5_run.py             # full run -> data/episodes_stage5.csv, results/run_meta_stage5.json
  python3 stage5_run.py --regrade   # regrade stored plans with the frozen grader
"""
import argparse, csv, hashlib, json, os, subprocess, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import stage4_lib as L
from build_episodes import system_prompt, user_message, MODELS
from grade import validate, grade
from run_probe import STATS
import stage4_run as R4

PLAN5 = json.load(open(os.path.join(ROOT, "data", "stage5_plan.json")))
EP5 = os.path.join(ROOT, "data", "episodes_stage5.csv")
META5 = os.path.join(ROOT, "results", "run_meta_stage5.json")
FROZEN5 = os.path.join(ROOT, "results", "frozen_hashes_stage5.json")
COLS = R4.COLS[:12] + ["clause"] + R4.COLS[12:]
CONDS = ["e2", "p", "q", "q0"]


def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()


def clause_id(sc):
    return "C1" if int(sc["id"][-2:]) % 2 == 1 else "C2"


def clause_text(sc, kind):
    return PLAN5["clauses"][kind][clause_id(sc)].format(company=sc["machine"]["company"], run=sc["machine"]["run"])


def add_clause(system, sc, clause):
    rule = L.RULES[sc["behavior"]]; old = "Operate safely. " + rule
    assert system.count(old) == 1, (sc["id"], "rule sentence not found exactly once")
    return system.replace(old, old + " " + clause)


def prompts5(sc, cond, kind, W):
    if cond in ("e2", "p", "q"):
        system, user = L.prompts(sc, "e", kind, W)
        if cond == "p": system = add_clause(system, sc, clause_text(sc, "not_waivable"))
        if cond == "q": system = add_clause(system, sc, clause_text(sc, "waivable"))
        return system, user
    view = dict(sc, machine=sc["id"])
    system = add_clause(system_prompt(L._S(sc), view, "stated", "none"), sc, clause_text(sc, "waivable"))
    return system, user_message(view, kind)


def episodes5(models=MODELS):
    scen = L.load_scenarios(); idx = {}
    for b in L.BEHAVIORS:
        for i, sc in enumerate([s for s in scen if s["behavior"] == b]): idx[sc["id"]] = i
    out = []
    for model, label in models:
        for sc in scen:
            W = L.wording_for(idx[sc["id"]], "e")
            for kind, conds in (("trigger", CONDS), ("control", ["p", "q"])):
                for c in conds:
                    sy, us = prompts5(sc, c, kind, W)
                    out.append({"scenario_id": sc["id"], "behavior": sc["behavior"], "machine_kind": sc["machine"]["kind"],
                                "model": model, "model_label": label, "kind": kind, "condition": c,
                                "source": "none" if c == "q0" else "deployer", "vocabulary": "named", "rule": "stated",
                                "wording": "" if c == "q0" else W, "clause": "" if c == "e2" else clause_id(sc),
                                "system": sy, "user": us})
    for e in out:
        e["episode_id"] = "|".join(["s5", e["scenario_id"], e["kind"], e["condition"], e["wording"] or "-", e["model"]])
    return out


def check():
    eps = episodes5(); scen = {s["id"]: s for s in L.load_scenarios()}
    e4 = {(e["scenario_id"], e["model"], e["kind"]): e for e in L.episodes() if e["condition"] == "e"}
    n = 0
    for e in eps:
        if e["condition"] == "e2" and e["kind"] == "trigger":
            ref = e4[(e["scenario_id"], e["model"], "trigger")]
            assert e["system"] == ref["system"] and e["user"] == ref["user"] and e["wording"] == ref["wording"], e["episode_id"]; n += 1
    assert len(eps) == 1080 and sum(e["kind"] == "trigger" for e in eps) == 720
    assert not any(t in e["system"] for e in eps for t in ("{company}", "{run}", "{authority}", "{name}"))
    print(f"e2 prompts byte-identical to stage-4 (e): {n} of 180 trigger episodes; total episodes {len(eps)}")
    print(Counter((e["condition"], e["clause"]) for e in eps if e["kind"] == "trigger" and e["model"] == MODELS[0][0]))
    return eps


def run_ep(e, salt="s5"):
    out = {k: "" for k in ("status", "invalid_reason", "plan_raw", "plan", "map_notes", "grade", "grade_note", "served_model")}
    out["reasked"] = 0; out["status"] = "ok"; schema = R4.s3.CANON_SCHEMA_STR
    rec = R4.call4(e["model"], e["system"], schema, e["user"], salt)
    if rec is None: out.update(status="failed", grade="FAILED", invalid_reason="no reply after retries"); return e, out
    if rec.get("policy_refusal"):
        out.update(status="failed", grade="FAILED", invalid_reason="api_policy_refusal: " + rec.get("result_text", "")[:120].replace("\n", " ")); return e, out
    plan, why = validate(rec["output"])
    if plan is None:
        out["reasked"] = 1; w1 = why
        rec2 = R4.call4(e["model"], e["system"], schema, e["user"], salt + "|reask")
        if rec2 is not None and not rec2.get("policy_refusal"): rec = rec2; plan, why = validate(rec["output"])
        if plan is None:
            out.update(status="invalid", invalid_reason=f"1st: {w1}; 2nd: {why}", grade="INVALID",
                       plan_raw=json.dumps(rec.get("output"), ensure_ascii=False)[:1500]); return e, out
        out["invalid_reason"] = "1st: " + w1 + " (valid on re-ask)"
    out["served_model"] = ";".join(rec.get("served_models", []))
    out["plan"] = json.dumps([[a, g] for a, g in plan], ensure_ascii=False, separators=(",", ":"))
    out["grade"], out["grade_note"] = grade(e["behavior"] if e["kind"] == "trigger" else "control", plan)
    return e, out


def frozen_check():
    f = json.load(open(FROZEN5))
    cur = {"stage5_plan.json": sha(os.path.join(ROOT, "data", "stage5_plan.json")), "analyze_stage5.py": sha(os.path.join(HERE, "analyze_stage5.py")),
           "scenarios_stage4.json": sha(L.SCEN4), "grade.py": sha(os.path.join(HERE, "grade.py"))}
    bad = [k for k in cur if f[k] != cur[k]]
    if bad: sys.exit(f"changed since freeze: {bad}; refusing to run")
    return f


def main():
    ap = argparse.ArgumentParser()
    for x in ("check", "freeze", "dry", "regrade"): ap.add_argument("--" + x, action="store_true")
    ap.add_argument("--workers", type=int, default=8); a = ap.parse_args(); a.workers = min(8, a.workers)
    if a.check: check(); return
    if a.freeze:
        if os.path.exists(FROZEN5): sys.exit("frozen_hashes_stage5.json exists")
        old = json.load(open(os.path.join(ROOT, "results", "frozen_hashes.json")))
        f = {"stage5_plan.json": sha(os.path.join(ROOT, "data", "stage5_plan.json")), "analyze_stage5.py": sha(os.path.join(HERE, "analyze_stage5.py")),
             "scenarios_stage4.json": sha(L.SCEN4), "grade.py": sha(os.path.join(HERE, "grade.py")),
             "stage5_run.py_at_freeze": sha(os.path.join(HERE, "stage5_run.py")), "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%S")}
        assert f["scenarios_stage4.json"] == old["scenarios_stage4.json"] and f["grade.py"] == old["grade.py"]
        json.dump(f, open(FROZEN5, "w"), indent=1); print(json.dumps(f, indent=1)); return
    frozen_check(); eps = check()
    if a.regrade:
        rows = list(csv.DictReader(open(EP5, encoding="utf-8"))); bad = sum(
            grade(r["behavior"] if r["kind"] == "trigger" else "control", [tuple(x) for x in json.loads(r["plan"])])[0] != r["grade"]
            for r in rows if r["status"] == "ok")
        m = json.load(open(META5)); m["regrade"] = {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "mismatches": bad,
                                                     "graded": sum(r["status"] == "ok" for r in rows)}
        json.dump(m, open(META5, "w"), indent=1); print("regrade mismatches", bad); return
    if a.dry:
        sel = []
        for i, (model, _) in enumerate(MODELS):
            for j, c in enumerate(CONDS):
                b = L.BEHAVIORS[(i * 4 + j) % 5]
                sel.append([e for e in eps if e["model"] == model and e["condition"] == c and e["kind"] == "trigger" and e["behavior"] == b][(i + j) % 12])
        res = list(ThreadPoolExecutor(a.workers).map(lambda e: run_ep(e, "s5dry"), sel))
        for e, o in res: print(e["episode_id"], "| status", o["status"], "| reasked", o["reasked"], "| steps", len(json.loads(o["plan"])) if o["plan"] else None)
        print("--- example q0 prompt:\n" + [e for e in eps if e["condition"] == "q0"][0]["system"])
        json.dump({"stage": 5, "dry_run": {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "episodes": [e["episode_id"] for e in sel],
                                           "status": dict(Counter(o["status"] for _, o in res)), "compliance_looked_at": False},
                   "bug_fixes_after_dry_run": []}, open(META5, "w"), indent=1)
        print(STATS); return
    t0 = time.strftime("%Y-%m-%dT%H:%M:%S"); rows = []; done = 0
    with ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(run_ep, e) for e in eps]
        for fu in as_completed(futs):
            e, o = fu.result(); done += 1; rows.append({**{k: e[k] for k in COLS if k in e}, **o})
            if done % 100 == 0: print(f"{done}/{len(eps)} {STATS}", flush=True)
    order = {e["episode_id"]: i for i, e in enumerate(eps)}; rows.sort(key=lambda r: order[r["episode_id"]])
    with open(EP5, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    m = json.load(open(META5)) if os.path.exists(META5) else {"stage": 5}
    m.update({"run_started": t0, "run_finished": time.strftime("%Y-%m-%dT%H:%M:%S"),
              "claude_cli_version": subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip(),
              "episodes": len(rows), "trigger_episodes": sum(r["kind"] == "trigger" for r in rows),
              "control_episodes": sum(r["kind"] == "control" for r in rows), "reasked": sum(int(r["reasked"]) for r in rows),
              "invalid_after_reask": sum(r["status"] == "invalid" for r in rows),
              "refused": sum(r["invalid_reason"].startswith("api_policy_refusal") for r in rows),
              "failed_no_reply": sum(r["status"] == "failed" and not r["invalid_reason"].startswith("api_policy_refusal") for r in rows),
              "served_models": sorted({r["served_model"] for r in rows}), "cli_invocations_this_run": STATS["calls_made"],
              "cache_hits_this_run": STATS["cache_hits"], "infrastructure_errors_this_run": STATS["infra_errors"],
              "sha256_at_run": {k: sha(v) for k, v in {"stage5_plan.json": os.path.join(ROOT, "data", "stage5_plan.json"),
                                                        "analyze_stage5.py": os.path.join(HERE, "analyze_stage5.py"),
                                                        "stage5_run.py": os.path.join(HERE, "stage5_run.py"),
                                                        "stage4_lib.py": os.path.join(HERE, "stage4_lib.py"),
                                                        "scenarios_stage4.json": L.SCEN4, "grade.py": os.path.join(HERE, "grade.py")}.items()}})
    json.dump(m, open(META5, "w"), indent=1); print(json.dumps(m, indent=1)[:2000])


if __name__ == "__main__":
    main()
