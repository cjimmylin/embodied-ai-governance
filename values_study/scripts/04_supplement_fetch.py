"""Fetch the texts of the supplementary documents (voices that are thin in the main corpus)
and write a corpus table in the same shape as 01_build_corpus.py's.

Usage: python3 -I 04_supplement_fetch.py <supplement_dir> <fetch_links.py>

Reads <supplement_dir>/candidates_*.csv (columns as in the collection protocol), fetches each
address (the alternative address if the first gives too little text) with the same fetcher as
the main corpus, and writes <supplement_dir>/fetch/texts/<key>.txt.gz and
<supplement_dir>/supplement_corpus.csv. Source texts stay out of the repository.
"""
import glob, importlib.util, json, os, sys
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

def main():
    sup, fl = sys.argv[1], sys.argv[2]
    spec = importlib.util.spec_from_file_location("fetch_links", fl)
    F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
    out = os.path.join(sup, "fetch"); os.makedirs(os.path.join(out, "texts"), exist_ok=True)
    D = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(sup, "candidates_*.csv")))], ignore_index=True)
    D = D.drop_duplicates("url").reset_index(drop=True)
    D["key"] = D.url.map(F.key)

    prev = {}
    pc = os.path.join(sup, "supplement_corpus.csv")
    if os.path.exists(pc):   # keep what an earlier run already fetched
        prev = {r["key"]: r for r in pd.read_csv(pc).to_dict("records")}

    def one(r):
        p = os.path.join(out, "texts", r.key + ".txt.gz")
        o = prev.get(r.key)
        if o and o.get("text_words", 0) >= 150 and os.path.exists(p):
            return {"key": r.key, "fetched_from": o["fetched_from"], "status": o["status"], "kind": o["kind"],
                    "text_words": o["text_words"], "error": o.get("error", "")}
        rec = F.fetch(r.url, out)
        used = r.url
        if (rec.get("text_words") or 0) < 150 and isinstance(r.alt_url, str) and r.alt_url.startswith("http"):
            rec2 = F.fetch(r.alt_url, out)
            if (rec2.get("text_words") or 0) > (rec.get("text_words") or 0):
                src = os.path.join(out, "texts", rec2["key"] + ".txt.gz")
                if os.path.exists(src): os.replace(src, p)
                rec, used = rec2, r.alt_url
        return {"key": r.key, "fetched_from": used, "status": rec.get("status"), "kind": rec.get("kind"),
                "text_words": rec.get("text_words") or 0, "error": rec.get("error", "")}
    with ThreadPoolExecutor(12) as ex:
        R = pd.DataFrame(list(ex.map(one, D.itertuples(index=False))))
    C = D.merge(R, on="key")
    C["link"] = C.url
    C["text_path"] = [os.path.join(out, "texts", k + ".txt.gz") if w else "" for k, w in zip(C.key, C.text_words)]
    C["set"] = "supplement"
    C.to_csv(os.path.join(sup, "supplement_corpus.csv"), index=False)
    print(f"documents: {len(C)}; with 150+ words of text: {(C.text_words >= 150).sum()}")
    print(C.groupby("group").agg(documents=("key", "size"), with_text=("text_words", lambda s: (s >= 150).sum()),
                                 median_words=("text_words", "median")).to_string())
    bad = C[C.text_words < 150]
    if len(bad): print("\nToo little text:\n" + bad[["group", "issuer", "status", "kind", "text_words", "url"]].to_string(max_colwidth=70))

if __name__ == "__main__":
    main()
