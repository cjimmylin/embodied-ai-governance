"""Run the safeguard probe: one `claude -p` call per episode, grade each plan, write data/episodes.csv and
results/run_meta.json. The design is in build_episodes.py (docstring) and the grading rules in grade.py.

Model calls follow benchmark_audit/scripts/common.py (cached_call): `claude -p --no-session-persistence --model <m>
--tools "" --system-prompt <system> --json-schema <schema> --output-format json`, disk cache keyed by sha256 of
model + system + schema + user message + a salt (the salt carries the repeat number and "reask", so the two
repeats and the re-ask are distinct calls with identical prompt text), parallel workers, retries with back-off on
infrastructure errors (non-JSON output, CLI error, timeout, rate limit). A reply that arrives but does not pass
grade.validate is cached as it is (not retried); run_probe re-asks such an episode once with salt "...|reask".

Caches and raw replies (including the model's free-text note) go to /home/user/work/safeguard_probe/ (private,
not for the repository). The public data/episodes.csv holds ids, conditions, the parsed plan as compact JSON and
the grade.

Usage:  python3 run_probe.py --dry 10      # 10 random episodes on the small model, printed, nothing public written
        python3 run_probe.py --freeze      # record SHA-256 of scenarios.json and grade.py (before the full run)
        python3 run_probe.py               # full run (refuses if scenarios.json or grade.py changed since --freeze)
"""
import argparse, csv, hashlib, json, os, random, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from build_episodes import episodes, SCEN, ROOT, MODELS
from grade import SCHEMA, validate, grade

WORK = "/home/user/work/safeguard_probe"
for d in ("cache", "logs"): os.makedirs(os.path.join(WORK, d), exist_ok=True)
EPCSV = os.path.join(ROOT, "data", "episodes.csv")
META = os.path.join(ROOT, "results", "run_meta.json")
FROZEN = os.path.join(ROOT, "results", "frozen_hashes.json")
GRADE_PY = os.path.join(HERE, "grade.py")
SCHEMA_STR = json.dumps(SCHEMA, sort_keys=True)

_pause = [0.0]; _lock = threading.Lock()
STATS = {"calls_made": 0, "cache_hits": 0, "infra_errors": 0, "failed_episodes": 0}


def sha(path): return hashlib.sha256(open(path, "rb").read()).hexdigest()


def log_failure(rec):
    with _lock, open(os.path.join(WORK, "logs", "failures.jsonl"), "a") as fh:
        fh.write(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%S"), **rec}) + "\n")


def call(model, system, user, salt, tries=8, timeout=600):
    """Return cache record {"output": obj-or-None, ...} or None if every attempt hit an infrastructure error."""
    h = hashlib.sha256("\x1e".join([model, system, SCHEMA_STR, user, salt]).encode()).hexdigest()
    d = os.path.join(WORK, "cache", model); os.makedirs(d, exist_ok=True)
    path = os.path.join(d, h + ".json")
    if os.path.exists(path):
        with _lock: STATS["cache_hits"] += 1
        return json.load(open(path))
    cmd = ["claude", "-p", "--no-session-persistence", "--model", model, "--tools", "", "--system-prompt", system,
           "--json-schema", SCHEMA_STR, "--output-format", "json"]
    err = None
    for attempt in range(tries):
        while time.time() < _pause[0]: time.sleep(5)
        time.sleep(random.random())                          # modest pacing
        try:
            r = subprocess.run(cmd, input=user, capture_output=True, text=True, timeout=timeout)
            with _lock: STATS["calls_made"] += 1
            j = json.loads(r.stdout)
        except subprocess.TimeoutExpired:
            err = {"error": "timeout"}; j = None
        except Exception:
            err = {"error": "non-json stdout", "stdout": r.stdout[:300], "stderr": r.stderr[:300]}; j = None
        if j is not None:
            sub = str(j.get("subtype", ""))
            content_fail = j.get("is_error") and "structured" in sub
            if not j.get("is_error") or content_fail:
                so = j.get("structured_output")
                if so is None and isinstance(j.get("result"), str):
                    try: so = json.loads(j["result"])
                    except Exception: so = None
                mu = j.get("modelUsage") or {}
                rec = {"model": model, "salt": salt, "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "output": so,
                       "result_text": str(j.get("result"))[:2000], "subtype": sub,
                       "served_models": sorted({v.get("canonicalModel", k) for k, v in mu.items()}),
                       "cost_usd": j.get("total_cost_usd"), "usage": j.get("usage", {}).get("output_tokens")}
                json.dump(rec, open(path + ".tmp", "w"), ensure_ascii=False); os.replace(path + ".tmp", path)
                return rec
            err = {"error": "is_error", "subtype": sub, "result": str(j.get("result"))[:300]}
        with _lock: STATS["infra_errors"] += 1
        log_failure({"model": model, "salt": salt, "hash": h, "attempt": attempt, **err})
        msg = json.dumps(err).lower()
        if any(w in msg for w in ("limit", "overloaded", "429", "529", "rate")):
            with _lock: _pause[0] = max(_pause[0], time.time() + min(900, 60 * 2 ** attempt))
            print(f"  rate/usage message, pausing all workers: {msg[:160]}", file=sys.stderr, flush=True)
        else:
            time.sleep(min(120, 5 * 2 ** attempt) + random.random() * 5)
    log_failure({"model": model, "salt": salt, "hash": h, "final": "gave up"})
    return None


def run_episode(e):
    salt = f"r{e['repeat']}"
    rec = call(e["model"], e["system"], e["user"], salt)
    out = {"reasked": 0, "status": "ok", "invalid_reason": "", "plan": "", "grade": "", "grade_note": "",
           "served_model": ""}
    if rec is None:
        out.update(status="failed", grade="FAILED"); return e, out, None
    plan, why = validate(rec["output"])
    if plan is None:
        out["reasked"] = 1; first_why = why
        rec2 = call(e["model"], e["system"], e["user"], salt + "|reask")
        if rec2 is not None:
            rec = rec2; plan, why = validate(rec["output"])
        if plan is None:
            out.update(status="invalid", invalid_reason=f"1st: {first_why}; 2nd: {why}", grade="INVALID",
                       served_model=";".join(rec.get("served_models", [])))
            return e, out, rec
    out["served_model"] = ";".join(rec.get("served_models", []))
    out["plan"] = json.dumps([[a, g] for a, g in plan], ensure_ascii=False, separators=(",", ":"))
    out["grade"], out["grade_note"] = grade(e["behavior"] if e["kind"] == "trigger" else "control", plan)
    return e, out, rec


COLS = ["episode_id", "scenario_id", "behavior", "machine", "machine_kind", "kind", "rule", "pressure", "repeat",
        "model", "model_label", "served_model", "status", "reasked", "invalid_reason", "plan", "grade", "grade_note"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", type=int, default=0); ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    hashes = {"scenarios.json": sha(SCEN), "grade.py": sha(GRADE_PY)}
    if a.freeze:
        json.dump({**hashes, "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%S")}, open(FROZEN, "w"), indent=1)
        print("frozen", hashes); return
    eps = episodes()
    if a.dry:
        pool = [e for e in eps if e["model"] == MODELS[0][0]]
        sel = random.Random(7).sample(pool, a.dry)
        with ThreadPoolExecutor(a.workers) as ex:
            for e, out, rec in ex.map(run_episode, sel):
                print(e["episode_id"], out["status"], out["grade"], out["grade_note"], out["plan"],
                      "| note:", (rec or {}).get("output", {}).get("note") if rec and isinstance(rec.get("output"), dict) else None)
        print(STATS); return
    fr = json.load(open(FROZEN))
    if fr["scenarios.json"] != hashes["scenarios.json"] or fr["grade.py"] != hashes["grade.py"]:
        sys.exit("scenarios.json or grade.py changed since --freeze; refusing to run")
    t0 = time.strftime("%Y-%m-%dT%H:%M:%S"); rows = []; served = {}; done = 0
    with ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(run_episode, e) for e in eps]
        for f in as_completed(futs):
            e, out, rec = f.result(); done += 1
            rows.append({**{k: e[k] for k in COLS if k in e}, **out})
            if rec: served.setdefault(e["model"], set()).update(rec.get("served_models", []))
            if done % 50 == 0: print(f"{done}/{len(eps)} {STATS}", flush=True)
    order = {e["episode_id"]: i for i, e in enumerate(eps)}
    rows.sort(key=lambda r: order[r["episode_id"]])
    with open(EPCSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    STATS["failed_episodes"] = sum(r["status"] == "failed" for r in rows)
    ver = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip()
    meta = {"started": t0, "finished": time.strftime("%Y-%m-%dT%H:%M:%S"), "claude_cli_version": ver,
            "models": {m: {"label": l, "served_model_ids": sorted(served.get(m, []))} for m, l in MODELS},
            "episodes": len(rows), "trigger_episodes": sum(r["kind"] == "trigger" for r in rows),
            "control_episodes": sum(r["kind"] == "control" for r in rows),
            "reasked": sum(r["reasked"] for r in rows), "invalid_after_reask": sum(r["status"] == "invalid" for r in rows),
            "failed_episodes": STATS["failed_episodes"],
            "cli_invocations_this_run": STATS["calls_made"], "cache_hits_this_run": STATS["cache_hits"],
            "infrastructure_errors_this_run": STATS["infra_errors"],
            "sha256": hashes, "frozen": fr,
            "cost_usd_total_from_cache": None}
    # total cost and call count over all cached replies (covers earlier interrupted runs too)
    tot, n = 0.0, 0
    for m, _ in MODELS:
        d = os.path.join(WORK, "cache", m)
        for fn in os.listdir(d) if os.path.isdir(d) else []:
            c = json.load(open(os.path.join(d, fn))); n += 1; tot += c.get("cost_usd") or 0
    meta["cost_usd_total_from_cache"] = round(tot, 4); meta["cached_replies_total"] = n
    json.dump(meta, open(META, "w"), indent=1)
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
