#!/usr/bin/env python3
"""Criterion check, step 2: choose one text per document, record retrieval facts, build the closed-pass corpus table.

Usage: python3 -I c02_select.py <data_raw.parquet> <work_dir> <public_documents_csv> [--review]

Candidates in order: live address; Internet Archive snapshots; attachment links (fallback, see Deviations).
A candidate is good if HTTP status < 400, at least 300 words and the identity check passes. Documents with no good
candidate but a text of 300+ words are listed for manual review (--review prints the start of each text); decisions
go in <work_dir>/fetch/manual_review.json as {doc_id: {"accept": true, "reason": ...}} (best candidate; or "accept_key": key) or
{doc_id: {"exclude": true, "reason": ...}}. Writes <work_dir>/corpus.csv (private: key, link, text_path, ...) and
the public table (no text, no addresses).
"""
import gzip, importlib.util, json, os, sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("c01", os.path.join(HERE, "c01_fetch.py"))
c01 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c01)

def cands(r, fb):
    out = [{"source": "live", "status": r["live_status"], "words": r["live_words"], "key": r["live_key"], "id_ok": r["live_id_ok"],
            "title_share": r["live_title_share"], "inst_hit": r["live_inst_hit"], "snapshot": "", "error": r.get("live_error", "")}]
    for a in r["archive"] + (fb or {}).get("archive_retry", []):
        if a.get("stamp"):
            out.append({"source": "archive", "status": a.get("status"), "words": a.get("words") or 0, "key": a.get("key"), "id_ok": a.get("id_ok"),
                        "title_share": a.get("title_share"), "inst_hit": a.get("inst_hit"), "snapshot": a["stamp"], "error": ""})
    for a in (fb or {}).get("attachments", []):
        out.append({"source": "attachment", "status": a.get("status"), "words": a.get("words") or 0, "key": a.get("key"), "id_ok": a.get("id_ok"),
                    "title_share": a.get("title_share"), "inst_hit": a.get("inst_hit"), "snapshot": "", "error": ""})
    return out

def main():
    parquet, work, public = sys.argv[1:4]
    review = "--review" in sys.argv
    fdir = os.path.join(work, "fetch")
    D = pd.read_parquet(parquet).reset_index(drop=True); D["doc_id"] = [f"C{i:03d}" for i in range(len(D))]
    recs = {json.loads(l)["doc_id"]: json.loads(l) for l in open(os.path.join(fdir, "records.jsonl")) if l.strip()}
    fbp = os.path.join(fdir, "fallback.jsonl")
    fbs = {json.loads(l)["doc_id"]: json.loads(l) for l in open(fbp) if l.strip()} if os.path.exists(fbp) else {}
    mrp = os.path.join(fdir, "manual_review.json")
    MR = json.load(open(mrp)) if os.path.exists(mrp) else {}
    rows, pub = [], []
    for row in D.itertuples(index=False):
        r = recs.get(row.doc_id)
        if r is None: continue
        C = cands(r, fbs.get(row.doc_id))
        for c in C:   # recompute the identity check from the saved text (the check was refined after step 1 began)
            p = os.path.join(fdir, "texts", (c["key"] or "") + ".txt.gz")
            if c["words"] and os.path.exists(p):
                with gzip.open(p, "rt", encoding="utf8", errors="replace") as f:
                    c["id_ok"], c["title_share"], c["inst_hit"] = c01.identity(f.read(), row.document_name, row.institution)
        good = [c for c in C if (c["status"] or 999) < 400 and c["words"] >= c01.MIN_WORDS and c["id_ok"]]
        long_ = [c for c in C if (c["status"] or 999) < 400 and c["words"] >= c01.MIN_WORDS]
        pick, status, note = None, "", ""
        m = MR.get(row.doc_id)
        if m and m.get("exclude"):
            status, note = "excluded: manual review", m.get("reason", "")
            pick = (good or long_ or [None])[0]
        elif m and (m.get("accept_key") or m.get("accept")) and (good or long_):
            pick = next(c for c in C if c["key"] == m["accept_key"]) if m.get("accept_key") else (good[0] if good else max(long_, key=lambda c: c["title_share"] or 0))
            status, note = "retrieved (identity confirmed by hand)", m.get("reason", "")
        elif good:
            pick = good[0]; status = "retrieved"
        elif long_:
            pick = max(long_, key=lambda c: c["title_share"] or 0); status = "needs review: identity check failed"
        else:
            best = max(C, key=lambda c: c["words"])
            if any((c["status"] or 999) < 400 and c["words"] > 0 for c in C): status = "excluded: too short (under 300 words)"
            elif any((c["status"] or 999) < 400 for c in C): status = "not retrieved: no text extracted"
            elif r["live_status"]: status = f"not retrieved: HTTP {r['live_status']}"
            else: status = "not retrieved: " + (r.get("live_error", "").split(":")[0] or "no response")
            pick = best if best["words"] else None
        usable = status.startswith("retrieved")
        tp = os.path.join(fdir, "texts", pick["key"] + ".txt.gz") if pick and pick["words"] else ""
        lang = ""
        if tp and os.path.exists(tp):
            with gzip.open(tp, "rt", encoding="utf8", errors="replace") as f: lang = c01.language(f.read())
        rows.append({"key": row.doc_id, "link": str(row.document_url).strip(), "text_path": tp if usable else "", "candidate_text_path": tp,
                     "source": pick["source"] if (pick and usable) else "", "snapshot": pick["snapshot"] if (pick and usable) else "",
                     "words": pick["words"] if pick else 0, "language": lang, "title_share": pick["title_share"] if pick else None,
                     "inst_hit": pick["inst_hit"] if pick else None, "status": status, "usable": usable, "note": note,
                     "candidates": len(C), "live_status": r["live_status"]})
        pub.append({"doc_id": row.doc_id, "document_name": row.document_name, "institution": row.institution, "year": row.year_of_publication,
                    "retrieval_status": status, "source": rows[-1]["source"],
                    "snapshot_date": (pick["snapshot"][:4] + "-" + pick["snapshot"][4:6] + "-" + pick["snapshot"][6:8]) if (pick and usable and pick["snapshot"]) else "",
                    "words": rows[-1]["words"] if usable else "", "language": lang if usable else "", "review_note": note})
        if review and status.startswith("needs review") or (review and m):
            with gzip.open(tp, "rt", encoding="utf8", errors="replace") as f: t = f.read()
            print(f"\n=== {row.doc_id} | {row.document_name} | {row.institution} | {pick['source']} {pick['words']}w share={pick['title_share']} inst={pick['inst_hit']} | {status}\n{t[:700]!r}")
    C = pd.DataFrame(rows); C.to_csv(os.path.join(work, "corpus.csv"), index=False)
    pd.DataFrame(pub).to_csv(public, index=False)
    print(C.status.value_counts().to_string()); print(C[C.usable].source.value_counts().to_string()); print(C[C.usable].language.value_counts().to_string())

if __name__ == "__main__":
    main()
