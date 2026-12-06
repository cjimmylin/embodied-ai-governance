#!/usr/bin/env python3
"""Agreement between two models' first-pass readings of the same sources.

Usage: python3 08_reliability_pass1.py <out.md> <dirA>:<dirB> [<dirA>:<dirB> ...] [--names haiku,sonnet]

Each pair of folders holds <key>.json readings from 03_annotate.py; sources read by both are compared.
- Single-choice fields: share agreeing, Cohen's kappa, Gwet's AC1.
- Physical-AI relevance also as an ordered scale (quadratic-weighted kappa) and as central-or-relevant against the rest.
- Multiple-choice fields: mean Jaccard overlap, and for every option chosen by either model in at least 2% of
  sources, kappa and AC1 (the table gives their medians).
- Principles: each model's principles are embedded ("label. statement") and matched one-to-one within a source by
  cosine similarity (bge-small embeddings); the table gives three similarity thresholds. Reported: the share of each model's
  principles, and of its core principles, that the other model also found.
"""
import glob, json, os, sys
from collections import Counter
import numpy as np

args = [x for x in sys.argv[1:] if not x.startswith("--")]
names = next((x.split("=", 1)[1] if "=" in x else None for x in sys.argv if x.startswith("--names")), None)
NA, NB = (names.split(",") if names else ["A", "B"])
out, pairs = args[0], args[1:]
A, B = {}, {}
for p in pairs:
    da, db = p.split(":")
    for f in glob.glob(os.path.join(da, "*.json")): A[os.path.basename(f)[:-5]] = json.load(open(f))["annotation"]
    for f in glob.glob(os.path.join(db, "*.json")): B[os.path.basename(f)[:-5]] = json.load(open(f))["annotation"]
keys = sorted(set(A) & set(B)); n = len(keys)

def kappa(x, y, weights=None, order=None):
    cats = order or sorted(set(x) | set(y)); ix = {c: i for i, c in enumerate(cats)}; q = len(cats)
    M = np.zeros((q, q))
    for a, b in zip(x, y): M[ix[a], ix[b]] += 1
    M /= M.sum()
    W = np.ones((q, q)) - np.eye(q) if weights is None else np.array([[(i - j) ** 2 for j in range(q)] for i in range(q)]) / max((q - 1) ** 2, 1)
    exp = np.outer(M.sum(1), M.sum(0))
    return 1 - (W * M).sum() / (W * exp).sum() if (W * exp).sum() > 0 else float("nan")
def ac1(x, y):
    cats = sorted(set(x) | set(y)); q = len(cats)
    pa = np.mean([a == b for a, b in zip(x, y)])
    if q < 2: return 1.0
    pi = np.array([(list(x).count(c) + list(y).count(c)) / (2 * len(x)) for c in cats])
    pe = (pi * (1 - pi)).sum() / (q - 1)
    return (pa - pe) / (1 - pe)

L = [f"# Agreement between {NA} and {NB} on the first-pass reading\n", f"Sources read by both: {n}\n",
     "## Single-choice fields\n", "| Field | Agree | Cohen's kappa | Gwet's AC1 |", "|---|---|---|---|"]
for f in ["page_quality", "about_ai", "issuer_type", "author_discipline", "jurisdiction_level", "document_form", "is_governance_document",
          "legal_force", "physical_ai_relevance", "ai_scope", "stance"]:
    x = [str(A[k][f]) for k in keys]; y = [str(B[k][f]) for k in keys]
    L.append(f"| {f} | {np.mean([a == b for a, b in zip(x, y)]):.0%} | {kappa(x, y):.2f} | {ac1(x, y):.2f} |")
order = ["irrelevant", "passing", "relevant", "central"]
x = [A[k]["physical_ai_relevance"] for k in keys]; y = [B[k]["physical_ai_relevance"] for k in keys]
L.append(f"| physical_ai_relevance, as an ordered scale | | {kappa(x, y, 'q', order):.2f} (weighted) | |")
xb = [v in ("central", "relevant") for v in x]; yb = [v in ("central", "relevant") for v in y]
L.append(f"| physical AI central or relevant, yes or no | {np.mean([a == b for a, b in zip(xb, yb)]):.0%} | {kappa(xb, yb):.2f} | {ac1(xb, yb):.2f} |")
yr = lambda d: (d.get("date_issued") or "")[:4]
x = [yr(A[k]) for k in keys]; y = [yr(B[k]) for k in keys]
L.append(f"| year issued (same year, or both blank) | {np.mean([a == b for a, b in zip(x, y)]):.0%} | | |")
xp = [len(A[k]["principles"]) > 0 for k in keys]; yp = [len(B[k]["principles"]) > 0 for k in keys]
L.append(f"| has any principle | {np.mean([a == b for a, b in zip(xp, yp)]):.0%} | {kappa(xp, yp):.2f} | {ac1(xp, yp):.2f} |")

L += ["\n## Multiple-choice fields\n", "| Field | Mean Jaccard | Options compared | Median kappa | Median AC1 | Lowest kappa (option) |", "|---|---|---|---|---|---|"]
detail = []
for f in ["physical_ai_types", "sectors", "robot_framing", "normative_foundations", "harms_addressed", "protected_groups", "governance_tools", "participation"]:
    jac = []
    for k in keys:
        a, b = set(A[k][f]), set(B[k][f]); jac.append(1.0 if not a and not b else len(a & b) / len(a | b))
    opts = Counter(o for k in keys for o in set(A[k][f]) | set(B[k][f]))
    ks = []
    for o, c in opts.items():
        if c < 0.02 * n: continue
        x = [o in A[k][f] for k in keys]; y = [o in B[k][f] for k in keys]
        ks.append((kappa(x, y), ac1(x, y), o, np.mean(x), np.mean(y))); detail.append((f, o, np.mean(x), np.mean(y), kappa(x, y), ac1(x, y)))
    lo = min(ks) if ks else (float("nan"), 0, "")
    L.append(f"| {f} | {np.mean(jac):.2f} | {len(ks)} | {np.median([k[0] for k in ks]):.2f} | {np.median([k[1] for k in ks]):.2f} | {lo[0]:.2f} ({lo[2]}) |")

from sentence_transformers import SentenceTransformer
from scipy.optimize import linear_sum_assignment
m = SentenceTransformer("BAAI/bge-small-en-v1.5")
tx = lambda p: f"{p['label']}. {p['statement']}"
# embed every principle of both models in one batch, then match within each source
flat = [(k, s, i, tx(p)) for k in keys for s, X in (("a", A), ("b", B)) for i, p in enumerate(X[k]["principles"])]
EMB = m.encode([f[3] for f in flat], batch_size=128, normalize_embeddings=True, show_progress_bar=False) if flat else np.zeros((0, 384))
where = {}
for row, (k, s, i, _) in enumerate(flat): where.setdefault((k, s), []).append(row)
res = {t: {"a": [0, 0], "b": [0, 0], "a_core": [0, 0], "b_core": [0, 0]} for t in (0.6, 0.7, 0.8)}
sims = []; na, nb = [], []
for k in keys:
    pa, pb = A[k]["principles"], B[k]["principles"]; na.append(len(pa)); nb.append(len(pb))
    for t in res:
        res[t]["a"][1] += len(pa); res[t]["b"][1] += len(pb)
        res[t]["a_core"][1] += sum(p["salience"] == "core" for p in pa); res[t]["b_core"][1] += sum(p["salience"] == "core" for p in pb)
    if not pa or not pb: continue
    S = EMB[where[(k, "a")]] @ EMB[where[(k, "b")]].T; r, c = linear_sum_assignment(-S)
    for i, j in zip(r, c):
        sims.append(S[i, j])
        for t in res:
            if S[i, j] >= t:
                res[t]["a"][0] += 1; res[t]["b"][0] += 1
                res[t]["a_core"][0] += pa[i]["salience"] == "core"; res[t]["b_core"][0] += pb[j]["salience"] == "core"
L += ["\n## Principles\n", f"Principles per source: {NA} mean {np.mean(na):.2f}, {NB} mean {np.mean(nb):.2f}; correlation of the counts {np.corrcoef(na, nb)[0, 1]:.2f}.",
      f"Median similarity of matched pairs: {np.median(sims):.2f}.\n",
      f"| Similarity threshold | {NA} principles also found by {NB} | {NB} principles also found by {NA} | {NA} core principles matched | {NB} core principles matched |", "|---|---|---|---|---|"]
for t in sorted(res):
    r = res[t]; L.append(f"| {t:.2f} | {r['a'][0] / max(r['a'][1], 1):.0%} | {r['b'][0] / max(r['b'][1], 1):.0%} | {r['a_core'][0] / max(r['a_core'][1], 1):.0%} | {r['b_core'][0] / max(r['b_core'][1], 1):.0%} |")
L += ["\n## Every multiple-choice option\n", f"| Field | Option | Share of sources, {NA} | Share, {NB} | Kappa | AC1 |", "|---|---|---|---|---|---|"]
L += [f"| {f} | {o} | {a:.0%} | {b:.0%} | {k:.2f} | {c:.2f} |" for f, o, a, b, k, c in detail]
open(out, "w").write("\n".join(L) + "\n")
print("\n".join(L[:40]))
