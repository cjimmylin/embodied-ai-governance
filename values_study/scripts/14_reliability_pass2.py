#!/usr/bin/env python3
"""Agreement between coders on the second pass (every principle coded absent, present or emphasised).

Usage: python3 -I 14_reliability_pass2.py <out.md> <codebook_unified.json> <docs_groups.csv> name=dir[,dir] name=dir[,dir] [...]

Each coder is a name and one or more folders of <key>.json readings from 03_annotate.py. For every pair of coders,
on the sources both coded:
- all cells pooled: share agreeing on presence, Cohen's kappa, Gwet's AC1, and quadratic-weighted kappa on the
  three-level code;
- per principle (those that either coder found in at least 5 sources): kappa and AC1 on presence; the report gives
  the distribution and lists the weakest and strongest;
- per family (a source expresses a family if it expresses any principle in it);
- per source: Jaccard overlap of the sets of principles, and the correlation of the number of principles;
- the same source-level overlap by kind of voice and for physical-AI and other sources, to see whether agreement
  is worse for some kinds of source.
Writes aggregate numbers only.
"""
import glob, json, os, sys
import numpy as np
import pandas as pd

out, cbp, docs = sys.argv[1:4]
CB = json.load(open(cbp)); ids = [p["id"] for p in CB["principles"]]; name = {p["id"]: p["name"] for p in CB["principles"]}
fam = {p["id"]: p["family"] for p in CB["principles"]}; fam_name = {f["id"]: f["name"] for f in CB["families"]}
D = pd.read_csv(docs, low_memory=False).set_index("key")
coders = {}
for spec in sys.argv[4:]:
    n, dirs = spec.split("=", 1); R = {}
    for d in dirs.split(","):
        for f in glob.glob(os.path.join(d, "*.json")):
            j = json.load(open(f)); c = j["annotation"].get("codes") or {}
            R[j["key"]] = np.array([int(c.get(i, 0)) for i in ids], dtype=int)
    coders[n] = R

def kappa(x, y):
    x, y = np.asarray(x, bool), np.asarray(y, bool); po = (x == y).mean(); pe = x.mean() * y.mean() + (1 - x.mean()) * (1 - y.mean())
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")
def ac1(x, y):
    x, y = np.asarray(x, bool), np.asarray(y, bool); po = (x == y).mean(); pi = (x.mean() + y.mean()) / 2; pe = 2 * pi * (1 - pi)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")
def wkappa(x, y, q=3):
    M = np.zeros((q, q))
    for a, b in zip(x, y): M[a, b] += 1
    M /= M.sum(); W = np.array([[(i - j) ** 2 for j in range(q)] for i in range(q)]) / (q - 1) ** 2
    E = np.outer(M.sum(1), M.sum(0)); return 1 - (W * M).sum() / (W * E).sum()

L = ["# Agreement between coders on the second pass\n", f"Codebook version {CB['version']}: {len(ids)} principles in {len(fam_name)} families. "
     "Each coder read the same source text with the same instructions. Presence means coded present or emphasised.\n"]
names = list(coders)
for a in range(len(names)):
    for b in range(a + 1, len(names)):
        A, B = coders[names[a]], coders[names[b]]; keys = sorted(set(A) & set(B))
        if len(keys) < 10: continue
        X = np.array([A[k] for k in keys]); Y = np.array([B[k] for k in keys]); xb, yb = X > 0, Y > 0
        L += [f"\n## {names[a]} and {names[b]} ({len(keys)} sources)\n",
              f"- Principles per source: {names[a]} {xb.sum(1).mean():.1f} (emphasised {(X == 2).sum(1).mean():.1f}), {names[b]} {yb.sum(1).mean():.1f} (emphasised {(Y == 2).sum(1).mean():.1f}); correlation of the counts {np.corrcoef(xb.sum(1), yb.sum(1))[0, 1]:.2f}.",
              f"- All {xb.size:,} cells pooled: agree on presence {(xb == yb).mean():.1%}; Cohen's kappa {kappa(xb.ravel(), yb.ravel()):.2f}; Gwet's AC1 {ac1(xb.ravel(), yb.ravel()):.2f}; weighted kappa on absent/present/emphasised {wkappa(X.ravel(), Y.ravel()):.2f}.",
              f"- Of the principles {names[a]} found, {names[b]} also found {(xb & yb).sum() / max(xb.sum(), 1):.0%}; of those {names[b]} found, {names[a]} also found {(xb & yb).sum() / max(yb.sum(), 1):.0%}. For principles coded emphasised by one coder, the other found them present or emphasised in {((X == 2) & yb).sum() / max((X == 2).sum(), 1):.0%} and {((Y == 2) & xb).sum() / max((Y == 2).sum(), 1):.0%} of cases."]
        inter, uni = (xb & yb).sum(1), (xb | yb).sum(1); jac = np.where(uni > 0, inter / np.maximum(uni, 1), 1.0)
        both_empty = (uni == 0).mean()
        L.append(f"- Per source: mean Jaccard overlap of the two sets of principles {jac.mean():.2f} (among sources where either coder found any principle: {jac[uni > 0].mean():.2f}); both found none in {both_empty:.0%} of sources; agreement on whether a source expresses any principle {((xb.any(1)) == (yb.any(1))).mean():.0%} (kappa {kappa(xb.any(1), yb.any(1)):.2f}).")
        rows = []
        for j, i in enumerate(ids):
            if max(xb[:, j].sum(), yb[:, j].sum()) < 5: continue
            rows.append((i, name[i], xb[:, j].mean(), yb[:, j].mean(), kappa(xb[:, j], yb[:, j]), ac1(xb[:, j], yb[:, j])))
        T = pd.DataFrame(rows, columns=["id", "principle", "share_a", "share_b", "kappa", "ac1"])
        k = T.kappa
        L += [f"\nPer principle ({len(T)} principles found in at least 5 sources by either coder): median kappa {k.median():.2f} (quartiles {k.quantile(.25):.2f} to {k.quantile(.75):.2f}); median AC1 {T.ac1.median():.2f}. "
              f"Kappa at least 0.80: {(k >= .8).sum()}; 0.60 to 0.79: {((k >= .6) & (k < .8)).sum()}; 0.40 to 0.59: {((k >= .4) & (k < .6)).sum()}; below 0.40: {(k < .4).sum()}.\n",
              f"| Weakest agreement | Share of sources, {names[a]} | {names[b]} | Kappa | AC1 |", "|---|---|---|---|---|"]
        L += [f"| {r.principle} | {r.share_a:.0%} | {r.share_b:.0%} | {r.kappa:.2f} | {r.ac1:.2f} |" for r in T.sort_values("kappa").head(12).itertuples()]
        L += [f"\n| Strongest agreement | Share of sources, {names[a]} | {names[b]} | Kappa | AC1 |", "|---|---|---|---|---|"]
        L += [f"| {r.principle} | {r.share_a:.0%} | {r.share_b:.0%} | {r.kappa:.2f} | {r.ac1:.2f} |" for r in T.sort_values("kappa").tail(8).itertuples()]
        L += ["\n| Family | Share of sources | Kappa | AC1 |", "|---|---|---|---|"]
        for f in fam_name:
            cols = [j for j, i in enumerate(ids) if fam[i] == f]; fa, fb = xb[:, cols].any(1), yb[:, cols].any(1)
            L.append(f"| {fam_name[f]} | {fa.mean():.0%} / {fb.mean():.0%} | {kappa(fa, fb):.2f} | {ac1(fa, fb):.2f} |")
        G = D.reindex(keys)
        grp = {"physical AI central or relevant": G.physical.astype(str).str.lower().eq("true").values, "other sources": ~G.physical.astype(str).str.lower().eq("true").values}
        thin = G.voice.isin(["labor", "faith", "indigenous", "civil society", "professional body", "multistakeholder"]).values
        grp.update({"government, regulator, intergovernmental": G.voice.isin(["government", "regulator", "intergovernmental"]).values,
                    "academia and think tanks": G.voice.isin(["academia", "think tank"]).values, "industry and standards bodies": G.voice.isin(["industry", "standards body"]).values,
                    "labor, faith, Indigenous, civil society, professional": thin, "English": G.language.eq("en").values, "other languages": ~G.language.eq("en").values})
        L += ["\n| Kind of source | Sources | Cell kappa | Mean Jaccard where any principle |", "|---|---|---|---|"]
        for g, m in grp.items():
            if m.sum() < 10: continue
            u = uni[m] > 0
            L.append(f"| {g} | {m.sum()} | {kappa(xb[m].ravel(), yb[m].ravel()):.2f} | {jac[m][u].mean():.2f} |")
        T.assign(pair=f"{names[a]}|{names[b]}").to_csv(out.replace(".md", f"_{names[a]}_{names[b]}_by_principle.csv"), index=False)
open(out, "w").write("\n".join(L) + "\n")
print("\n".join(L[:14]))
