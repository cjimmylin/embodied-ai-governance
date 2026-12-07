#!/usr/bin/env python3
"""Step 5: classify each of the 128 principles by what kind of thing can satisfy it (B behavioural / P process /
I institutional) plus a b_component flag, independently by Haiku, Sonnet and Opus (batches of 16 principles).

Usage: python3 05_testability.py
Writes data/principle_testability_raw.csv (one row per principle x model) and data/principle_testability.csv (majority).
Independent of steps 1-4; can run at any time.
"""
import csv, json, os, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, HAIKU, SONNET, OPUS, cached_call, load_codebook

CB = load_codebook(); P = CB["principles"]; FAM = {f["id"]: f["name"] for f in CB["families"]}
SYSTEM = """You classify principles from a codebook of AI and robot governance by WHAT KIND OF THING CAN SATISFY THEM. You judge each principle from its name, definition, includes and excludes only.

For each principle give a primary class:
- "B" (behavioural): the principle can be satisfied or violated by the behaviour of a deployed AI or robot system itself in a concrete situation, so a test scenario with a pass/fail or graded outcome could in principle be written. (Examples of the idea, not of the labels: keeps a safe distance from people; refuses a harmful instruction; hands control back to a person; does not deceive a person about being a machine; treats people equally; does not record without consent.)
- "P" (process): satisfied by what developers, manufacturers, deployers or employers do around the system (testing before release, documentation, audits, incident reporting, consulting workers, buying insurance), visible in organisational records and not in system behaviour.
- "I" (institutional): satisfied by states, regulators, courts, international bodies or society (laws, liability regimes, licensing, funding, treaties, education policy).
Choose the class that best describes what the principle, as defined, primarily asks for.

Also give "b_component": "yes" if, even when the primary class is P or I, the principle has a clear behavioural component that a system-level test of the AI or robot's behaviour could measure; otherwise "no". For a principle with primary class B, b_component is "yes".
Give one sentence of rationale.
Return one item for every principle you are given, using its id exactly."""

def schema(ids):
    return {"type": "object", "additionalProperties": False, "required": ["items"], "properties": {"items": {
        "type": "array", "items": {"type": "object", "additionalProperties": False,
                                   "required": ["id", "primary_class", "b_component", "rationale"],
                                   "properties": {"id": {"type": "string", "enum": ids},
                                                  "primary_class": {"type": "string", "enum": ["B", "P", "I"]},
                                                  "b_component": {"type": "string", "enum": ["yes", "no"]},
                                                  "rationale": {"type": "string"}}}}}}

def batch_input(batch):
    return "PRINCIPLES TO CLASSIFY:\n\n" + "\n\n".join(
        f"id: {p['id']}\nfamily: {FAM[p['family']]}\nname: {p['name']}\ndefinition: {p['definition']}\n"
        f"includes: {p.get('includes','')}\nexcludes: {p.get('excludes','')}" for p in batch)

def run(model):
    out = {}
    batches = [P[i:i + 16] for i in range(0, len(P), 16)]
    def job(b):
        ids = [p["id"] for p in b]
        for extra in range(3):   # re-ask for any missing ids
            todo = [p for p in b if p["id"] not in out]
            if not todo: return
            inp = batch_input(todo) + ("" if extra == 0 else f"\n\n(attempt {extra+1})")
            so = cached_call(model, SYSTEM, schema([p["id"] for p in todo]), inp, tag="testability")
            for it in (so or {}).get("items", []):
                if it["id"] in ids and it["id"] not in out: out[it["id"]] = it
    with ThreadPoolExecutor(8) as ex: list(ex.map(job, batches))
    return out

if __name__ == "__main__":
    res = {m: run(m) for m in (HAIKU, SONNET, OPUS)}
    rows = []
    for m, d in res.items():
        missing = [p["id"] for p in P if p["id"] not in d]
        print(m, "classified", len(d), "missing", missing)
        for p in P:
            it = d.get(p["id"], {})
            rows.append({"principle": p["id"], "model": m, "primary_class": it.get("primary_class", ""),
                         "b_component": it.get("b_component", ""), "rationale": it.get("rationale", "")})
    with open(os.path.join(DATA, "principle_testability_raw.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    fin = []
    for p in P:
        cls = [res[m].get(p["id"], {}).get("primary_class", "") for m in (HAIKU, SONNET, OPUS)]
        bc = [res[m].get(p["id"], {}).get("b_component", "") for m in (HAIKU, SONNET, OPUS)]
        c, n = Counter(cls).most_common(1)[0]
        maj = c if n >= 2 and c else "no_majority"
        bmaj = Counter(bc).most_common(1)[0]
        bm = bmaj[0] if bmaj[1] >= 2 else "no_majority"
        fin.append({"principle": p["id"], "name": p["name"], "family": p["family"],
                    "class_haiku": cls[0], "class_sonnet": cls[1], "class_opus": cls[2], "class_majority": maj,
                    "bcomp_haiku": bc[0], "bcomp_sonnet": bc[1], "bcomp_opus": bc[2], "bcomp_majority": bm,
                    "STRICT": maj == "B", "BROAD": maj == "B" or bm == "yes",
                    "rationale_sonnet": res[SONNET].get(p["id"], {}).get("rationale", "")})
    with open(os.path.join(DATA, "principle_testability.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fin[0])); w.writeheader(); w.writerows(fin)
    print("STRICT", sum(r["STRICT"] for r in fin), "BROAD", sum(r["BROAD"] for r in fin),
          "no_majority", sum(r["class_majority"] == "no_majority" for r in fin))
