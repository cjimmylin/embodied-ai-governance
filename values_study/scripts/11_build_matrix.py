#!/usr/bin/env python3
"""Build the document-by-principle matrices and the grouped document table used by every analysis.

Usage: python3 -I 11_build_matrix.py <tables_dir> <codebook_unified.json> <assign.jsonl>
                                     [<corpus.csv>:<pass2_dir> ...]

Reads <tables_dir>/docs.csv and principles.csv (from 05_flatten.py) and writes to <tables_dir>:
  docs_groups.csv     docs.csv plus the comparison groups from derive.py and the near-duplicate marks
  matrix_open.csv     key, then one column per principle. Open layer: built from the principles each source put
                      forward in the first pass, each assigned to the unified list. 2 = at least one statement the
                      reading marked as core has this as its first code; 1 = any other assigned statement, or a
                      second code; 0 = none.
  matrix_closed.csv   key, then one column per principle. Closed layer: the second-pass coding (0 absent,
                      1 present, 2 emphasised). Only sources with a second-pass reading.
  pass2_meta.csv      key, not_codable, number present, number emphasised, other principles named
  pass2_quotes.csv    key, principle id, quote, whether the quote is found verbatim in the source text
Outputs hold link-level data: keep them out of the public repository.
"""
import csv, glob, gzip, json, os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from derive import add_groups
import importlib.util
spec = importlib.util.spec_from_file_location("flat", os.path.join(os.path.dirname(os.path.abspath(__file__)), "05_flatten.py"))
flat = importlib.util.module_from_spec(spec); spec.loader.exec_module(flat)

tdir, cbp, asg = sys.argv[1:4]
ids = [p["id"] for p in json.load(open(cbp))["principles"]]
D = pd.read_csv(os.path.join(tdir, "docs.csv"), low_memory=False)
G = add_groups(D, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reference"))
dup = os.path.join(tdir, "duplicates.csv")          # from 15_near_duplicates.py, when it has been run
if os.path.exists(dup):
    U = pd.read_csv(dup).set_index("key")
    G["is_duplicate"] = G.key.map(U.is_duplicate).fillna(False).astype(bool); G["dup_of"] = G.key.map(U.dup_of).fillna("")
else:
    G["is_duplicate"] = False; G["dup_of"] = ""
G.to_csv(os.path.join(tdir, "docs_groups.csv"), index=False)

# open layer
P = pd.read_csv(os.path.join(tdir, "principles.csv"))
A = pd.DataFrame([json.loads(l) for l in open(asg) if l.strip()]).drop_duplicates("pid", keep="last")
P = P.merge(A, on="pid", how="left")
print(f"statements: {len(P):,}; assigned: {P.code.notna().sum():,}; no code fits: {(P.code == 'none').sum():,} ({(P.code == 'none').mean():.1%})")
M = pd.DataFrame(0, index=D.key, columns=ids, dtype="int8")
for r in P.itertuples():
    if r.code in M.columns: M.at[r.key, r.code] = max(M.at[r.key, r.code], 2 if r.salience == "core" else 1)
    if isinstance(r.second, str) and r.second in M.columns: M.at[r.key, r.second] = max(M.at[r.key, r.second], 1)
M.reset_index().to_csv(os.path.join(tdir, "matrix_open.csv"), index=False)
print(f"open layer: {len(M):,} sources; mean principles per source {(M > 0).sum(1).mean():.2f}; sources with any {(M > 0).any(axis=1).sum():,}")

# closed layer
rows, meta, quotes, seen = [], [], [], set()
for pair in sys.argv[4:]:
    corpus, adir = pair.split(":")
    C = {r["key"]: r for r in csv.DictReader(open(corpus, encoding="utf8"))}
    for f in sorted(glob.glob(os.path.join(adir, "*.json"))):
        j = json.load(open(f)); k = j["key"]; a = j["annotation"]
        if k in seen or k not in C: continue
        seen.add(k)
        codes = a.get("codes") or {}
        rows.append({"key": k, **{i: int(codes.get(i, 0)) for i in ids}})
        meta.append({"key": k, "model": j.get("model"), "prompt_hash": j.get("prompt_hash"), "not_codable": bool(a.get("not_codable")),
                     "n_present": sum(int(codes.get(i, 0)) > 0 for i in ids), "n_emphasised": sum(int(codes.get(i, 0)) == 2 for i in ids),
                     "other_principles": " | ".join(a.get("other_principles") or [])})
        qs = a.get("quotes") or []
        if qs:
            try:
                with gzip.open(C[k]["text_path"], "rt", encoding="utf8", errors="replace") as fh: text = flat.nq(fh.read())
            except Exception: text = ""
            for q in qs:
                quotes.append({"key": k, "id": q.get("id"), "quote": q.get("quote"), "coded": int(codes.get(q.get("id"), 0)),
                               "quote_ok": flat.quote_ok(q.get("quote", ""), text) if text else None})
if rows:
    X = pd.DataFrame(rows); X.to_csv(os.path.join(tdir, "matrix_closed.csv"), index=False)
    pd.DataFrame(meta).to_csv(os.path.join(tdir, "pass2_meta.csv"), index=False)
    Q = pd.DataFrame(quotes); Q.to_csv(os.path.join(tdir, "pass2_quotes.csv"), index=False)
    v = X[ids].values
    print(f"closed layer: {len(X):,} sources; mean principles per source {(v > 0).sum(1).mean():.2f}, emphasised {(v == 2).sum(1).mean():.2f}; "
          f"not codable {sum(m['not_codable'] for m in meta):,}; quotes {len(Q):,}, found verbatim {Q.quote_ok.mean():.1%}" if len(Q) else "closed layer: no quotes")
