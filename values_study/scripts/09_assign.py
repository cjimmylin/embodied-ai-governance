#!/usr/bin/env python3
"""Assign every extracted principle to the unified codebook (the "emphasis" layer of the matrix).

Usage: python3 -I 09_assign.py <principles.csv> <codebook_unified.json> <out.jsonl> [--model claude-haiku-5-5] [--workers 12] [--batch 30]

The model sees the codebook (id, name, definition, typical forms, neighbouring codes) and a batch of principle statements, and returns for each the
code that fits best, an optional second code, or "none" when no code fits. Appends to <out.jsonl>, so a rerun resumes.
"""
import argparse, json, os, sys, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import call
ap = argparse.ArgumentParser(); ap.add_argument("principles"); ap.add_argument("codebook"); ap.add_argument("out")
ap.add_argument("--model", default="claude-haiku-5-5"); ap.add_argument("--workers", type=int, default=12); ap.add_argument("--batch", type=int, default=30)
ap.add_argument("--limit", type=int, help="assign only this many statements (for a trial run)")
a = ap.parse_args()
CB = json.load(open(a.codebook)); ids = [p["id"] for p in CB["principles"]]
fam = {f["id"]: f["name"] for f in CB["families"]}
lines = []
for f in CB["families"]:
    lines.append(f"\n## {f['name']}")
    lines += [f"- {p['id']} {p['name']}: {p['definition']}" + (f" Typical forms: {p['includes']}." if p.get("includes") else "")
              + (f" Not this code: {p['excludes']}." if p.get("excludes") else "") for p in CB["principles"] if p["family"] == f["id"]]
SYSTEM = ("You are coding principle statements extracted from documents about the governance of AI and physical AI against a fixed codebook. "
          "For each numbered statement give `code`: the id of the one codebook principle it expresses best. Give `second` only when the statement "
          "clearly expresses a second, different principle as well; otherwise \"none\". Use \"none\" for `code` only when no principle in the codebook "
          "fits, or when the statement is not a normative principle about AI, robots or automation. Choose by meaning, not by shared words; "
          "prefer the more specific principle when two fit. Return one entry for every statement, in order.\n\n# Codebook\n" + "\n".join(lines))
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["assignments"], "properties": {"assignments": {"type": "array", "items": {
    "type": "object", "additionalProperties": False, "required": ["n", "code", "second"],
    "properties": {"n": {"type": "integer"}, "code": {"type": "string", "enum": ids + ["none"]}, "second": {"type": "string", "enum": ids + ["none"]}}}}}}
P = pd.read_csv(a.principles).dropna(subset=["label", "statement"])
done = set()
if os.path.exists(a.out):
    done = {json.loads(l)["pid"] for l in open(a.out) if l.strip()}
P = P[~P.pid.isin(done)].sample(frac=1, random_state=3)
if a.limit: P = P.iloc[:a.limit]
batches = [P.iloc[i:i + a.batch] for i in range(0, len(P), a.batch)]
print(f"to assign: {len(P):,} in {len(batches):,} batches; codebook {len(ids)} principles", flush=True)
lock = threading.Lock(); fh = open(a.out, "a")
def one(b):
    inp = "\n".join(f"{i + 1}. {l}: {s}" for i, (l, s) in enumerate(zip(b.label, b.statement)))
    so, log = call(a.model, SYSTEM, SCHEMA, inp)
    got = {x["n"]: x for x in (so or {}).get("assignments", [])}
    n = 0
    with lock:
        for i, pid in enumerate(b.pid):
            x = got.get(i + 1)
            if x: fh.write(json.dumps({"pid": pid, "code": x["code"], "second": x["second"]}) + "\n"); n += 1
        fh.flush()
    return n, (log or {}).get("cost_usd") or 0
tot = cost = 0
with ThreadPoolExecutor(a.workers) as ex:
    for i, f in enumerate(as_completed([ex.submit(one, b) for b in batches])):
        n, c = f.result(); tot += n; cost += c
        if (i + 1) % 100 == 0: print(f"[{i + 1}/{len(batches)}] assigned {tot:,} nominal_cost=${cost:.2f}", flush=True)
print(f"finished: assigned {tot:,} of {len(P):,}; nominal_cost=${cost:.2f}")
