#!/usr/bin/env python3
"""Embed every extracted principle and group them into small clusters, the raw material for the unified codebook.

Usage: python3 06_embed_cluster.py <tables_dir> <out_dir> [--k 0] [--k-thin 0] [--model BAAI/bge-small-en-v1.5]

Reads <tables_dir>/principles.csv and docs.csv (from 05_flatten.py). Embeds "label. statement" for each principle
(cached in <out_dir>/emb.npy, so a rerun embeds only new ones), then makes two sets of clusters with k-means on the
unit-length embeddings:
  all    every principle (k defaults to about sqrt(N) * 2, capped at 500)
  thin   only principles from voices that are few in the corpus (labor, faith, civil society, professional bodies,
         multistakeholder initiatives, and the supplement), so that their themes are not absorbed into the large
         clusters that governments and academics dominate
Writes <out_dir>/clusters.json: for each cluster its size, number of sources, most frequent labels, the statements
nearest the centre, a random sample of others, and who its principles come from.
"""
import argparse, json, os
import numpy as np, pandas as pd
ap = argparse.ArgumentParser(); ap.add_argument("tables"); ap.add_argument("out")
ap.add_argument("--k", type=int, default=0); ap.add_argument("--k-thin", type=int, default=0)
ap.add_argument("--model", default="BAAI/bge-small-en-v1.5")
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
THIN = {"labor_union", "faith_body", "civil_society", "professional_body", "multistakeholder_initiative"}

P = pd.read_csv(os.path.join(a.tables, "principles.csv")); D = pd.read_csv(os.path.join(a.tables, "docs.csv"), low_memory=False)
P = P.dropna(subset=["label", "statement"]).reset_index(drop=True)
P = P.merge(D[["key", "set", "issuer_type", "physical_ai_relevance", "group"]], on="key", how="left")
texts = (P.label.str.strip() + ". " + P.statement.str.strip()).tolist()

cache_ids, cache_emb = [], None
if os.path.exists(os.path.join(a.out, "emb_ids.json")):
    cache_ids = json.load(open(os.path.join(a.out, "emb_ids.json"))); cache_emb = np.load(os.path.join(a.out, "emb.npy"))
pos = {p: i for i, p in enumerate(cache_ids)}
new = [i for i, p in enumerate(P.pid) if p not in pos]
E = np.zeros((len(P), cache_emb.shape[1] if cache_emb is not None else {"BAAI/bge-small-en-v1.5": 384}.get(a.model, 768)), dtype=np.float32)
for i, p in enumerate(P.pid):
    if p in pos: E[i] = cache_emb[pos[p]]
if new:
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer(a.model)
    have = [i for i, p in enumerate(P.pid) if p in pos]
    for s in range(0, len(new), 2000):                      # save as we go, so an interrupted run resumes
        part = new[s:s + 2000]
        E[part] = m.encode([texts[i] for i in part], batch_size=64, normalize_embeddings=True, show_progress_bar=False)
        have += part; hs = sorted(have)
        np.save(os.path.join(a.out, "emb.npy"), E[hs]); json.dump(P.pid.iloc[hs].tolist(), open(os.path.join(a.out, "emb_ids.json"), "w"))
        print(f"embedded {len(have):,}/{len(P):,}", flush=True)
np.save(os.path.join(a.out, "emb.npy"), E); json.dump(P.pid.tolist(), open(os.path.join(a.out, "emb_ids.json"), "w"))
print(f"principles: {len(P):,}; newly embedded: {len(new):,}", flush=True)

from sklearn.cluster import KMeans
rng = np.random.default_rng(7)
def cluster(idx, k, tag):
    X = E[idx]
    km = KMeans(n_clusters=k, n_init=3, random_state=7).fit(X)
    out = []
    for c in range(k):
        mem = np.where(km.labels_ == c)[0]
        if len(mem) == 0: continue
        cen = km.cluster_centers_[c] / np.linalg.norm(km.cluster_centers_[c])
        sim = X[mem] @ cen; order = mem[np.argsort(-sim)]
        g = P.iloc[idx[mem]]
        near = [texts[idx[i]] for i in order[:12]]
        rest = order[12:]; samp = [texts[idx[i]] for i in rng.choice(rest, size=min(10, len(rest)), replace=False)] if len(rest) else []
        out.append({"cluster": f"{tag}{c:03d}", "size": int(len(mem)), "sources": int(g.key.nunique()), "cohesion": float(sim.mean()),
                    "top_labels": [l for l, _ in g.label.str.lower().value_counts().head(8).items()],
                    "nearest": near, "sample": samp,
                    "share_physical_specific": float(g.physical_specific.astype(str).eq("True").mean()),
                    "kinds": g.kind.value_counts().head(3).to_dict(),
                    "issuer_types": g.issuer_type.value_counts().head(5).to_dict(),
                    "supplement_groups": g.group.dropna().value_counts().to_dict(),
                    "members": P.pid.iloc[idx[mem]].tolist()})
    return out
allidx = np.arange(len(P))
k = a.k or int(min(500, max(40, 2 * np.sqrt(len(P)))))
thin = np.where(P.issuer_type.isin(THIN) | P.set.eq("supplement"))[0]
kt = a.k_thin or int(min(120, max(10, 1.5 * np.sqrt(len(thin)))))
C = cluster(allidx, k, "A") + (cluster(thin, kt, "T") if len(thin) > 5 * kt else [])
json.dump(C, open(os.path.join(a.out, "clusters.json"), "w"), ensure_ascii=False)
print(f"clusters: all k={k}, thin-voice k={kt} over {len(thin):,} principles; written {len(C)}")
