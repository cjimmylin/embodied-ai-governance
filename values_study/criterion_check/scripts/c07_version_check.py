#!/usr/bin/env python3
"""Criterion check, step 7: are the reference coders' passages findable in the texts we retrieved?

Usage: python3 -I c07_version_check.py <reference_dir> <work_dir> <criterion_check_dir>

Passages: the per-document `principles_definition` field of data_raw.parquet ("#Category: passage" per category) and
the passages of principle_definition.parquet (markdown link names the document; matched by exact normalised title).
Normalisation: lowercase, letters and digits only, whitespace collapsed. A passage is findable if at least 50% of its
word 5-grams occur in the full retrieved text, verbatim if all do. Passages under 5 words are skipped.
Writes aggregates to <criterion_check_dir>/results/version_check.csv.
"""
import gzip, json, os, re, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "plan_config.json")))["version_check"]
def norm(s): return re.sub(r"\s+", " ", re.sub(r"[^0-9a-zÀ-￿]+", " ", str(s).lower())).strip()
def grams(w, n): return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}

def main():
    ref, work, cc = sys.argv[1:4]
    R = pd.read_parquet(os.path.join(ref, "data_raw.parquet")).reset_index(drop=True); R["doc_id"] = [f"C{i:03d}" for i in range(len(R))]
    C = pd.read_csv(os.path.join(work, "corpus.csv")); C = C[C.usable].set_index("key")
    P = []
    for r in R.itertuples():
        for part in re.split(r"(?:^|\n)\s*#(?=[A-Z])", str(r.principles_definition)):
            m = re.match(r"([^:]{3,80}):\s*(.*)", part.strip(), re.S)
            if m: P.append({"doc_id": r.doc_id, "category": m.group(1).strip(), "passage": m.group(2).strip(), "from": "data_raw"})
    by_title = {norm(t): d for t, d in zip(R.document_name, R.doc_id)}
    PD = pd.read_parquet(os.path.join(ref, "principle_definition.parquet"))
    unmatched = 0
    for col in PD.columns:
        for v in PD[col].dropna():
            m = re.match(r"\s*\[([^\]]+)\]\([^)]*\):\s*(.*)", str(v), re.S)
            if not m: continue
            d = by_title.get(norm(m.group(1)))
            if d is None: unmatched += 1; continue
            P.append({"doc_id": d, "category": col, "passage": m.group(2).strip(), "from": "principle_definition"})
    P = pd.DataFrame(P); P = P[P.doc_id.isin(C.index)]
    texts = {}
    out = []
    n = CFG["ngram"]
    for r in P.itertuples():
        w = norm(r.passage).split()
        if len(w) < CFG["min_words"]: continue
        if r.doc_id not in texts:
            with gzip.open(C.loc[r.doc_id, "text_path"], "rt", encoding="utf8", errors="replace") as f:
                tw = norm(f.read()).split(); texts[r.doc_id] = grams(tw, n)
        g = grams(w, n); share = len(g & texts[r.doc_id]) / len(g)
        out.append({"doc_id": r.doc_id, "from": r._4, "np": " ".join(w), "share": share, "source": C.loc[r.doc_id, "source"], "language": C.loc[r.doc_id, "language"]})
    O = pd.DataFrame(out)
    O["findable"] = O.share >= CFG["findable_share"]; O["verbatim"] = O.share >= 0.999
    rows = []
    def add(label, G):
        dd = G.groupby("doc_id").findable.mean()
        rows.append({"subset": label, "passages": len(G), "documents": G.doc_id.nunique(), "share_findable": round(G.findable.mean(), 4),
                     "share_verbatim": round(G.verbatim.mean(), 4), "median_5gram_share": round(G.share.median(), 4),
                     "documents_with_any_findable": int((dd > 0).sum()), "share_documents_any_findable": round((dd > 0).mean(), 4)})
    for f_, G in O.groupby("from"): add(f"from {f_}", G)
    O = O.drop_duplicates(["doc_id", "np"])   # the two files repeat most passages: count each once below
    add("all passages (deduplicated)", O)
    for s_, G in O.groupby("source"): add(f"source: {s_}", G)
    add("English texts", O[O.language == "en"]); add("other languages", O[O.language != "en"])
    T = pd.DataFrame(rows); T.to_csv(os.path.join(cc, "results", "version_check.csv"), index=False)
    O.drop(columns=["np"]).to_csv(os.path.join(work, "analysis", "version_check_passages.csv"), index=False)
    print(T.to_string()); print("principle_definition passages not matched to a document title:", unmatched)

if __name__ == "__main__":
    main()
