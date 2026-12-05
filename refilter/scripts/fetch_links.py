"""Fetch every distinct link in the team's all-collected spreadsheet and save
what came back: HTTP status, final address, content type, size, and the
readable text (PDF via pdftotext, web pages via trafilatura).

Usage: python3 -I fetch_links.py <All_Collected.xlsx> <out_dir> [--workers 48] [--limit N]

Writes <out_dir>/links.csv (one row per distinct link, with the spreadsheet
rows it covers), <out_dir>/fetch.jsonl (one record per fetch, appended, so a
rerun resumes) and <out_dir>/texts/<key>.txt.gz. Source texts stay out of
the repository.
"""
import argparse, gzip, hashlib, json, os, re, subprocess, tempfile, threading, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlsplit

import pandas as pd
import requests
import trafilatura

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0 Safari/537.36")
MAX_BYTES = 40 * 1024 * 1024
PER_HOST = 2

def norm(u):
    return re.sub(r"^https?://(www\.)?", "", str(u).strip().lower()).rstrip("/")

def key(u):
    return hashlib.sha1(norm(u).encode()).hexdigest()[:16]

host_locks = defaultdict(lambda: threading.Semaphore(PER_HOST))

def pdf_text(data):
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(data); f.flush()
        try:
            r = subprocess.run(["pdftotext", "-enc", "UTF-8", f.name, "-"],
                               capture_output=True, timeout=120)
            return r.stdout.decode("utf8", "replace"), None
        except subprocess.TimeoutExpired:
            return "", "pdftotext timeout"

def html_text(data, url):
    html = data.decode("utf8", "replace") if isinstance(data, bytes) else data
    try:
        txt = trafilatura.extract(html, url=url, favor_recall=True,
                                  include_tables=True, include_comments=False) or ""
        meta = trafilatura.extract_metadata(html)
        title = (meta.title if meta else None) or ""
    except Exception as e:  # noqa: BLE001
        return "", "", f"extract error: {e!r}"[:200]
    return txt, title, None

def fetch(link, out_dir):
    rec = {"key": key(link), "link": link}
    t0 = time.time()
    host = urlsplit(link).hostname or ""
    with host_locks[host]:
        try:
            with requests.get(link, headers={"User-Agent": UA, "Accept": "*/*"},
                              timeout=(15, 45), stream=True, allow_redirects=True) as r:
                rec["status"] = r.status_code
                rec["final_url"] = r.url
                rec["content_type"] = (r.headers.get("content-type") or "").split(";")[0].strip().lower()
                buf = bytearray()
                for chunk in r.iter_content(65536):
                    buf += chunk
                    if len(buf) > MAX_BYTES:
                        rec["truncated"] = True
                        break
                data = bytes(buf)
                enc = r.encoding
        except Exception as e:  # noqa: BLE001
            rec["status"] = None
            rec["error"] = type(e).__name__ + ": " + str(e)[:200]
            rec["seconds"] = round(time.time() - t0, 1)
            return rec
    rec["bytes"] = len(data)
    is_pdf = data[:5] == b"%PDF-" or rec["content_type"] == "application/pdf"
    rec["kind"] = "pdf" if is_pdf else ("html" if b"<html" in data[:5000].lower() or "html" in rec["content_type"] else "other")
    txt, title, err = "", "", None
    if rec["status"] and rec["status"] < 400 and data:
        if is_pdf:
            txt, err = pdf_text(data)
        elif rec["kind"] == "html":
            if enc and enc.lower() not in ("utf-8", "utf8"):
                try:
                    data = data.decode(enc, "replace").encode("utf8")
                except LookupError:
                    pass
            txt, title, err = html_text(data, rec.get("final_url") or link)
        elif rec["content_type"].startswith("text/"):
            txt = data.decode("utf8", "replace")
    if err:
        rec["error"] = err
    rec["title"] = title[:300]
    rec["text_chars"] = len(txt)
    rec["text_words"] = len(txt.split())
    if txt:
        with gzip.open(os.path.join(out_dir, "texts", rec["key"] + ".txt.gz"), "wt", encoding="utf8") as f:
            f.write(txt)
    rec["seconds"] = round(time.time() - t0, 1)
    return rec

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx"); ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=48)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "texts"), exist_ok=True)

    df = pd.read_excel(a.xlsx, "All collected")
    df["row"] = range(2, len(df) + 2)  # spreadsheet row number
    df["key"] = df.Link.map(key)
    links = (df.groupby("key")
               .agg(link=("Link", "first"), rows=("row", lambda s: " ".join(map(str, s))),
                    n_rows=("row", "size"), best_stage=("Stage", "max"))
               .reset_index())
    links.to_csv(os.path.join(a.out, "links.csv"), index=False)

    log = os.path.join(a.out, "fetch.jsonl")
    done = set()
    if os.path.exists(log):
        with open(log) as f:
            done = {json.loads(l)["key"] for l in f if l.strip()}
    todo = [l for k, l in zip(links.key, links.link) if k not in done]
    if a.limit:
        todo = todo[: a.limit]
    # interleave hosts so the per-host limit does not stall the pool
    by_host = defaultdict(list)
    for l in todo:
        by_host[urlsplit(str(l)).hostname].append(l)
    order = []
    while by_host:
        for h in list(by_host):
            order.append(by_host[h].pop())
            if not by_host[h]:
                del by_host[h]
    print(f"{len(links)} distinct links, {len(done)} done, {len(order)} to fetch", flush=True)

    lock = threading.Lock()
    n = 0
    with open(log, "a") as out, ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(fetch, str(l), a.out) for l in order]
        for fu in as_completed(futs):
            rec = fu.result()
            with lock:
                out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
                n += 1
                if n % 500 == 0:
                    print(f"{n}/{len(order)} fetched", flush=True)
    print("done", flush=True)

if __name__ == "__main__":
    main()
