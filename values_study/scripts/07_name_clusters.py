#!/usr/bin/env python3
"""Ask a model to name and define each cluster of extracted principles (input to the codebook consolidation).

Usage: python3 -I 07_name_clusters.py <clusters.json> <out.json> [--model claude-sonnet-5-5] [--workers 6]
The model sees each cluster's most frequent labels, the statements nearest its centre and a random sample.
"""
import argparse, json, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import call
ap = argparse.ArgumentParser(); ap.add_argument("clusters"); ap.add_argument("out")
ap.add_argument("--model", default="claude-sonnet-5-5"); ap.add_argument("--workers", type=int, default=6)
a = ap.parse_args()
SYSTEM = """You are helping build a codebook of the principles and values found in documents about the governance of AI and physical AI (robots, autonomous vehicles, drones, autonomous weapons). You receive one cluster of principle statements that were extracted from many documents and grouped by similarity. Name the principle the cluster expresses.

- `name`: 2 to 6 words, lower case, the way a careful codebook would name the principle. Be specific: prefer "human can take back control" to "human oversight" if that is what the statements say.
- `definition`: one or two sentences saying what a document must hold to count as expressing this principle.
- `coherence`: `coherent` if nearly all statements express one principle; `mixed` if the cluster joins two or more distinct principles; `noise` if the statements are not normative principles about AI or robots at all (for example engineering details).
- `sub_themes`: when `mixed`, the distinct principles inside it, each as a short name (up to 5). Otherwise empty.
- `kind`: the dominant kind: ethical_value, right_or_entitlement, governance_principle, technical_requirement, procedural_requirement, policy_goal.
- `physical_ai_specific`: true if the principle only makes sense for machines that act in the physical world.
- `distinctive_note`: at most 25 words on anything distinctive in how these statements frame the principle (a tradition, a constituency, a setting), or an empty string."""
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["name", "definition", "coherence", "sub_themes", "kind", "physical_ai_specific", "distinctive_note"],
          "properties": {"name": {"type": "string"}, "definition": {"type": "string"}, "coherence": {"type": "string", "enum": ["coherent", "mixed", "noise"]},
                         "sub_themes": {"type": "array", "items": {"type": "string"}, "maxItems": 5},
                         "kind": {"type": "string", "enum": ["ethical_value", "right_or_entitlement", "governance_principle", "technical_requirement", "procedural_requirement", "policy_goal"]},
                         "physical_ai_specific": {"type": "boolean"}, "distinctive_note": {"type": "string"}}}
C = json.load(open(a.clusters))
done = {d["cluster"]: d for d in json.load(open(a.out))} if os.path.exists(a.out) else {}
def one(c):
    if c["cluster"] in done: return done[c["cluster"]]
    inp = (f"Cluster of {c['size']} statements from {c['sources']} documents.\n\nMost frequent labels: " + "; ".join(c["top_labels"]) +
           "\n\nStatements nearest the centre:\n- " + "\n- ".join(c["nearest"]) + "\n\nRandom sample of other statements:\n- " + "\n- ".join(c["sample"]))
    so, log = call(a.model, SYSTEM, SCHEMA, inp)
    return {"cluster": c["cluster"], **(so or {"name": "", "definition": "", "coherence": "failed", "sub_themes": [], "kind": "", "physical_ai_specific": False, "distinctive_note": ""})}
meta = {c["cluster"]: c for c in C}
def save(R):
    R = [dict(r) for r in R if r["coherence"] != "failed"]
    for r in R:
        m = meta[r["cluster"]]
        r.update(size=m["size"], sources=m["sources"], share_physical_specific=round(m["share_physical_specific"], 2), top_labels=m["top_labels"][:5],
                 issuer_types=m["issuer_types"], supplement_groups=m["supplement_groups"])
    json.dump(sorted(R, key=lambda r: r["cluster"]), open(a.out + ".tmp", "w"), ensure_ascii=False, indent=1); os.replace(a.out + ".tmp", a.out)
R = []
with ThreadPoolExecutor(a.workers) as ex:                 # save as we go, so an interrupted run resumes
    for i, r in enumerate(ex.map(one, C)):
        R.append(r)
        if (i + 1) % 40 == 0: save(R); print(f"named {i + 1}/{len(C)}", flush=True)
save(R)
print("named:", sum(r["coherence"] != "failed" for r in R), "of", len(R))
