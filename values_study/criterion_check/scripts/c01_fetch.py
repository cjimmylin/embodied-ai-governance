#!/usr/bin/env python3
"""Criterion check, step 1: retrieve the 200 documents of the reference coding (Correa et al. 2023).

Usage: python3 -I c01_fetch.py <data_raw.parquet> <fetch_links.py> <work_dir> [--workers 4] [--retry-errors]

Fetches each document_url with the project's fetcher (refilter/scripts/fetch_links.py) under a generic
User-Agent; falls back to the Internet Archive (snapshot nearest 2022, then 2021, 2020) when the live
address fails, gives under 300 words, or fails the identity check. Texts and per-document records stay in
<work_dir> (private); c02_select.py chooses the version and writes the public table.
"""
import argparse, gzip, importlib.util, json, os, re, threading, time, unicodedata
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

UA = "Mozilla/5.0 (compatible; research-document-fetcher/1.0)"   # generic, names no person or project
MIN_WORDS = 300
STAMPS = ["20220101", "20210101", "20200101"]
STOP = set("""the and for with from that this into about their there these those will shall should what when where which
while your yours ours they them have been being were also more most such than then thus very within without upon over under
between among other some only same each every into onto through toward towards across after before during against ethics ethical
principles principle guidelines guideline artificial intelligence report framework recommendations recommendation statement
declaration policy code conduct values approach responsible trustworthy towards global national strategy des les pour une dans
sur par avec der die das und für von zur zum den dem del los las para con por una uma dos das para com pela pelo""".split())
FUNC = set("""the and for with from that this into about their there these those will shall should what when where which
while your yours ours they them have been being were also more most such than then thus very within without upon over under
between among other some only same each every onto through toward towards across after before during against des les pour une
dans sur par avec der die das und für von zur zum den dem del los las para con por una uma dos das com pela pelo""".split())
LANGS = {
 "en": "the and of to in is that for are be with as on this it by or not should",
 "pt": "de a o que e do da em para com uma os no se na por mais as dos como deve",
 "fr": "de la le et les des en un une du est que pour dans qui par sur pas au doit",
 "de": "der die und in den von zu das mit sich des auf für ist im dem nicht ein eine sollte",
 "es": "de la que el en y los del se las por un para con una su al es lo como debe",
 "it": "di e il la che in per un del della le dei con non una sono da gli si deve",
}
LANGS = {k: set(v.split()) for k, v in LANGS.items()}
CJK = re.compile(r"[぀-ヿ㐀-鿿가-힯]")
arch_lock = threading.Lock(); arch_last = [0.0]

def words(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.findall(r"[a-z0-9]+", s)

def language(text):
    t = text[:200000]
    if len(CJK.findall(t)) > 0.2 * max(1, len(t.split())): return "cjk"
    w = words(t)[:20000]
    if not w: return ""
    sc = {k: sum(x in v for x in w) for k, v in LANGS.items()}
    return max(sc, key=sc.get)

def identity(text, name, inst):
    tw = set(words(text))
    title = [w for w in set(words(name)) if len(w) >= 4 and w not in STOP]
    if not title:   # a title made only of generic words: use its 4+ letter words that are not function words
        title = [w for w in set(words(name)) if len(w) >= 4 and w not in FUNC]
    share = sum(w in tw for w in title) / len(title) if title else None
    iw = [w for w in set(words(inst)) if len(w) >= 4 and w not in STOP]
    acr = [a.lower() for a in re.findall(r"\(([A-Za-z0-9&\-]{2,12})\)", str(inst))]
    acr += [a.lower() for a in re.findall(r"\b([A-Z][A-Z0-9&]{1,9})\b", str(inst))]
    inst_hit = any(w in tw for w in iw + acr)
    ok = share is not None and (share >= 0.5 or (share >= 0.3 and inst_hit))
    return ok, (round(share, 2) if share is not None else None), inst_hit

def read_text(F, out, rec):
    p = os.path.join(out, "texts", rec["key"] + ".txt.gz")
    if not os.path.exists(p): return ""
    with gzip.open(p, "rt", encoding="utf8", errors="replace") as f: return f.read()

def archive_get(url):
    with arch_lock:   # polite: one archive request at a time, at least 1.5 s apart
        w = arch_last[0] + 1.5 - time.time()
        if w > 0: time.sleep(w)
        arch_last[0] = time.time()
    return requests.get(url, headers={"User-Agent": UA}, timeout=(15, 60))

def wayback(F, out, url, name, inst):
    tried = []
    for ts in STAMPS:
        try:
            j = archive_get(f"https://archive.org/wayback/available?url={requests.utils.quote(url, safe='')}&timestamp={ts}").json()
        except Exception as e:  # noqa: BLE001
            tried.append({"ts": ts, "error": type(e).__name__}); continue
        snap = (j.get("archived_snapshots") or {}).get("closest") or {}
        if not snap.get("available"): tried.append({"ts": ts, "error": "no snapshot"}); continue
        stamp = snap["timestamp"]
        if any(t.get("stamp") == stamp for t in tried): continue
        raw = f"https://web.archive.org/web/{stamp}id_/{url}"
        with arch_lock:
            w = arch_last[0] + 1.5 - time.time()
            if w > 0: time.sleep(w)
            arch_last[0] = time.time()
        rec = F.fetch(raw, out)
        txt = read_text(F, out, rec) if rec.get("text_words") else ""
        ok, share, ih = identity(txt, name, inst) if txt else (False, None, False)
        r = {"ts": ts, "stamp": stamp, "status": rec.get("status"), "kind": rec.get("kind"), "words": rec.get("text_words") or 0,
             "key": rec["key"], "id_ok": ok, "title_share": share, "inst_hit": ih, "url": raw}
        tried.append(r)
        if ok and r["words"] >= MIN_WORDS: break
    return tried

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("parquet"); ap.add_argument("fetcher"); ap.add_argument("work")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--retry-errors", action="store_true")
    a = ap.parse_args()
    spec = importlib.util.spec_from_file_location("fetch_links", a.fetcher)
    F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
    F.UA = UA   # override the fetcher's browser string with a generic, honest one
    out = os.path.join(a.work, "fetch"); os.makedirs(os.path.join(out, "texts"), exist_ok=True)
    D = pd.read_parquet(a.parquet).reset_index(drop=True)
    D["doc_id"] = [f"C{i:03d}" for i in range(len(D))]
    recf = os.path.join(out, "records.jsonl")
    done = {}
    if os.path.exists(recf):
        for l in open(recf):
            if l.strip(): r = json.loads(l); done[r["doc_id"]] = r
    if a.retry_errors:   # one more try for addresses that gave no HTTP response (connection errors); later records win
        done = {k: r for k, r in done.items() if r["live_status"] is not None}
    lock = threading.Lock()

    def one(row):
        if row.doc_id in done: return done[row.doc_id]
        url = str(row.document_url).strip()
        live = F.fetch(url, out)
        txt = read_text(F, out, live) if live.get("text_words") else ""
        ok, share, ih = identity(txt, row.document_name, row.institution) if txt else (False, None, False)
        r = {"doc_id": row.doc_id, "url": url, "live_status": live.get("status"), "live_kind": live.get("kind"),
             "live_words": live.get("text_words") or 0, "live_key": live["key"], "live_error": live.get("error", ""),
             "live_id_ok": ok, "live_title_share": share, "live_inst_hit": ih, "archive": []}
        good_live = (live.get("status") or 999) < 400 and r["live_words"] >= MIN_WORDS and ok
        if not good_live:
            r["archive"] = wayback(F, out, url, row.document_name, row.institution)
        with lock, open(recf, "a") as fh: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        return r

    with ThreadPoolExecutor(a.workers) as ex:
        R = list(ex.map(one, D.itertuples(index=False)))
    print(f"records: {len(R)}")

if __name__ == "__main__":
    main()
