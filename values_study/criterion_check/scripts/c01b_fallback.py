#!/usr/bin/env python3
"""Criterion check, step 1b (added after the plan; see Deviations): second fallback for documents with no usable text.

Usage: python3 -I c01b_fallback.py <data_raw.parquet> <fetch_links.py> <work_dir>

For every document whose live fetch and Internet Archive attempts in <work_dir>/fetch/records.jsonl gave no
usable, identity-passing text: (1) retry the Internet Archive once (it was unreachable from this machine during
step 1); (2) fetch each address in the reference data's `attachments` field that is not a bare home page, with the
same fetcher, generic User-Agent and identity check. Appends to <work_dir>/fetch/fallback.jsonl.
"""
import importlib.util, json, os, sys
from urllib.parse import urlsplit
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("c01", os.path.join(HERE, "c01_fetch.py"))
c01 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c01)

def usable(r):
    if (r.get("live_status") or 999) < 400 and r["live_words"] >= c01.MIN_WORDS and r["live_id_ok"]: return True
    return any(a.get("id_ok") and (a.get("words") or 0) >= c01.MIN_WORDS for a in r["archive"])

def main():
    parquet, fetcher, work = sys.argv[1:4]
    spec = importlib.util.spec_from_file_location("fetch_links", fetcher)
    F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F); F.UA = c01.UA
    out = os.path.join(work, "fetch")
    D = pd.read_parquet(parquet).reset_index(drop=True); D["doc_id"] = [f"C{i:03d}" for i in range(len(D))]
    recs = {json.loads(l)["doc_id"]: json.loads(l) for l in open(os.path.join(out, "records.jsonl")) if l.strip()}
    fb = os.path.join(out, "fallback.jsonl")
    done = {json.loads(l)["doc_id"] for l in open(fb)} if os.path.exists(fb) else set()
    for row in D.itertuples(index=False):
        r = recs.get(row.doc_id)
        if r is None or usable(r) or row.doc_id in done: continue
        res = {"doc_id": row.doc_id, "archive_retry": [], "attachments": []}
        if all(a.get("status") is None for a in r["archive"]) and any(a.get("stamp") for a in r["archive"]):
            res["archive_retry"] = c01.wayback(F, out, r["url"], row.document_name, row.institution)
        if not any(a.get("id_ok") and (a.get("words") or 0) >= c01.MIN_WORDS for a in res["archive_retry"]):
            for u in [x.strip() for x in str(row.attachments or "").split(",") if x.strip().startswith("http")]:
                if len(urlsplit(u).path.strip("/")) < 2: continue   # bare home page
                rec = F.fetch(u, out)
                txt = c01.read_text(F, out, rec) if rec.get("text_words") else ""
                ok, share, ih = c01.identity(txt, row.document_name, row.institution) if txt else (False, None, False)
                res["attachments"].append({"url": u, "status": rec.get("status"), "kind": rec.get("kind"), "words": rec.get("text_words") or 0,
                                           "key": rec["key"], "id_ok": ok, "title_share": share, "inst_hit": ih})
                if ok and (rec.get("text_words") or 0) >= c01.MIN_WORDS: break
        with open(fb, "a") as fh: fh.write(json.dumps(res, ensure_ascii=False) + "\n")
        print(row.doc_id, [(a.get("words"), a.get("id_ok")) for a in res["archive_retry"] + res["attachments"]], flush=True)

if __name__ == "__main__":
    main()
