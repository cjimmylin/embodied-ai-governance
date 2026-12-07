#!/usr/bin/env python3
"""Classify the tensions and the gaps that sources name (free text from the first pass) against the unified codebook.

Usage: python3 -I 12_code_tensions_gaps.py tensions|gaps <tables_dir> <codebook_unified.json> <out.jsonl>
                                          [--model claude-haiku-5-5] [--workers 12] [--batch 25] [--limit N]

tensions: for each "A vs B" the model gives the principle on each side (or "other"), whether it is a conflict between
governance values or goals or only an engineering trade-off, and how the source settles it.
gaps: for each gap the model gives its type, the principle it most concerns (or "none"), and whether it is a gap in
governance or only in technical knowledge.
Appends to <out.jsonl> (row = position in the table), so a rerun resumes.
"""
import argparse, json, os, sys, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import call
ap = argparse.ArgumentParser(); ap.add_argument("what", choices=["tensions", "gaps"]); ap.add_argument("tables"); ap.add_argument("codebook"); ap.add_argument("out")
ap.add_argument("--model", default="claude-haiku-5-5"); ap.add_argument("--workers", type=int, default=12); ap.add_argument("--batch", type=int, default=25)
ap.add_argument("--limit", type=int)
a = ap.parse_args()
CB = json.load(open(a.codebook)); ids = [p["id"] for p in CB["principles"]]
lines = []
for f in CB["families"]:
    lines.append(f"\n## {f['name']}")
    lines += [f"- {p['id']} {p['name']}: {p['definition']}" for p in CB["principles"] if p["family"] == f["id"]]
BOOK = "\n\n# Codebook of principles\n" + "\n".join(lines)
if a.what == "tensions":
    T = pd.read_csv(os.path.join(a.tables, "tensions.csv")).fillna("")
    text = lambda r: f"{r.between} || how the source settles it: {r.how_resolved}"
    SYSTEM = ("You classify tensions named in documents about the governance of AI and physical AI (robots, automated vehicles, drones). "
              "Each numbered item gives a tension as 'A vs B' and how the source settles it. For each give:\n"
              "- `kind`: `value_conflict` when both sides are values, rights, interests or policy goals that governance must weigh; "
              "`engineering_tradeoff` when it is a trade-off between technical properties of a system (speed against accuracy, and the like) with no governance stake; `other` when unclear.\n"
              "- `side_a`, `side_b`: the id of the codebook principle that each side expresses best, or `other` when none fits (always `other` for engineering trade-offs).\n"
              "- `resolution`: `first_prevails` when the source gives priority to A; `second_prevails` when to B; `balanced_or_conditional` when it "
              "keeps both through conditions, limits, exceptions or case-by-case weighing; `left_open` when the source does not settle it.\n"
              "Return one entry for every item, in order." + BOOK)
    PROPS = {"n": {"type": "integer"}, "kind": {"type": "string", "enum": ["value_conflict", "engineering_tradeoff", "other"]},
             "side_a": {"type": "string", "enum": ids + ["other"]}, "side_b": {"type": "string", "enum": ids + ["other"]},
             "resolution": {"type": "string", "enum": ["first_prevails", "second_prevails", "balanced_or_conditional", "left_open"]}}
else:
    T = pd.read_csv(os.path.join(a.tables, "gaps.csv")).fillna("")
    text = lambda r: r.gap
    TYPES = ["law_or_regulation_missing_or_unclear", "enforcement_or_institutional_capacity", "standards_or_test_methods", "liability_or_accountability",
             "international_coordination", "participation_or_representation", "evidence_or_research_on_impacts", "skills_funding_or_infrastructure",
             "technical_capability", "other"]
    SYSTEM = ("You classify gaps that documents about AI and physical AI (robots, automated vehicles, drones) say exist: something missing, unresolved or inadequate. "
              "Items may be in any language. For each numbered item give:\n"
              "- `governance`: true when the gap is in how the technology is governed (law, rules, standards, institutions, accountability, participation, "
              "evidence needed for policy); false when it is only a gap in technical or scientific knowledge or in a product.\n"
              "- `type`: " + "; ".join(TYPES) + ". Use `technical_capability` for limits of the technology itself, and `evidence_or_research_on_impacts` "
              "for missing knowledge about effects on people or society.\n"
              "- `principle`: the id of the codebook principle the gap most concerns, or `none` when no principle fits.\n"
              "Return one entry for every item, in order." + BOOK)
    PROPS = {"n": {"type": "integer"}, "governance": {"type": "boolean"}, "type": {"type": "string", "enum": TYPES},
             "principle": {"type": "string", "enum": ids + ["none"]}}
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["items"], "properties": {"items": {"type": "array", "items": {
    "type": "object", "additionalProperties": False, "required": list(PROPS), "properties": PROPS}}}}
T["row"] = range(len(T))
done = {json.loads(l)["row"] for l in open(a.out) if l.strip()} if os.path.exists(a.out) else set()
T = T[~T.row.isin(done)].sample(frac=1, random_state=3)
if a.limit: T = T.iloc[:a.limit]
batches = [T.iloc[i:i + a.batch] for i in range(0, len(T), a.batch)]
print(f"{a.what}: to code {len(T):,} in {len(batches):,} batches", flush=True)
lock = threading.Lock(); fh = open(a.out, "a")
def one(b):
    inp = "\n".join(f"{i + 1}. {text(r)[:600]}" for i, r in enumerate(b.itertuples()))
    so, log = call(a.model, SYSTEM, SCHEMA, inp)
    got = {x["n"]: x for x in (so or {}).get("items", [])}
    n = 0
    with lock:
        for i, r in enumerate(b.itertuples()):
            x = got.get(i + 1)
            if x: fh.write(json.dumps({"row": int(r.row), "key": r.key, **{k: v for k, v in x.items() if k != "n"}}) + "\n"); n += 1
        fh.flush()
    return n
tot = 0
with ThreadPoolExecutor(a.workers) as ex:
    for i, f in enumerate(as_completed([ex.submit(one, b) for b in batches])):
        tot += f.result()
        if (i + 1) % 50 == 0: print(f"[{i + 1}/{len(batches)}] coded {tot:,}", flush=True)
print(f"finished: coded {tot:,} of {len(T):,}")
