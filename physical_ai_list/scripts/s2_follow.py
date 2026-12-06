"""Stage 2d: where a link opens only a landing page, catalogue record or abstract of a
relevant source, follow it to the document itself.

Usage: python3 -I s2_follow.py <keys.csv> <fetch_dir> <out_dir> [--workers 12] [--limit N]

<keys.csv>: key, link, title, type, final_url. From the saved HTML of the page it takes,
in order: the address a scholarly page declares as its PDF (citation_pdf_url); links
that look like the document (a PDF or download link whose text matches the title or says
"full text", "download" and the like); and, for a page that declares a DOI, the
open-access copy OpenAlex records. A candidate is accepted when it has at least 400 words
and at least two physical-AI terms. Appends to <out_dir>/follow.jsonl and writes the
text to <out_dir>/texts/<key>.txt.gz. Nothing is guessed: a source with no such link
stays on the "summary only" list.
"""
import argparse, gzip, json, os, re, sys, threading, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
from rapidfuzz import fuzz

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pa_common as pc  # noqa: E402
import s0_fetch as f0  # noqa: E402
import s2_repair as rp  # noqa: E402

A_TAG = re.compile(r"<a\b[^>]*?href\s*=\s*[\"']([^\"'#]+)[\"'][^>]*>(.*?)</a>", re.S | re.I)
META = re.compile(r"<meta\b[^>]*?name\s*=\s*[\"'](citation_pdf_url|citation_doi|dc\.identifier|DC\.Identifier)[\"']"
                  r"[^>]*?content\s*=\s*[\"']([^\"']+)[\"']", re.I)
DOCISH = re.compile(r"\.pdf($|[?#])|/pdf/|/pdfs?/|download|bitstream|attachment|getfile|/files?/|\.docx?($|[?#])|"
                    r"/document/|fulltext|full-text", re.I)
WORDS = re.compile(r"\bpdf\b|download|full.?text|texte int[ée]gral|t[ée]l[ée]charger|descargar|herunterladen|baixar|"
                   r"scarica|全文|下载|下載|ダウンロード|本文|원문|다운로드|скачать|полный текст|تحميل|"
                   r"read (the )?(full|report|document|paper)|view (the )?(document|pdf|report)", re.I)
NOISE = re.compile(r"privacy|cookie|terms of|accessib|annual report|newsletter|press kit|brochure|sitemap|"
                   r"subscribe|login|sign in", re.I)


def candidates(html, base, title):
    out = []
    for name, val in META.findall(html):
        if name.lower() == "citation_pdf_url":
            out.append((100, urllib.parse.urljoin(base, val)))
    seen = set()
    for href, inner in A_TAG.findall(html):
        text = " ".join(re.sub(r"<[^>]+>", " ", inner).split())[:200]
        url = urllib.parse.urljoin(base, href.strip())
        if not url.startswith("http") or url in seen or f0.norm(url) == f0.norm(base):
            continue
        seen.add(url)
        if not (DOCISH.search(url) or WORDS.search(text)):
            continue
        sc = (3 if re.search(r"\.pdf($|[?#])", url, re.I) else 0) + (2 if WORDS.search(text) else 0) \
            + fuzz.partial_ratio(text.lower(), str(title).lower()) / 25 * (len(text) >= 12) \
            - (5 if NOISE.search(text + " " + url) else 0)
        if sc >= 3:
            out.append((sc, url))
    out.sort(key=lambda x: -x[0])
    return [u for _, u in out[:4]]


def follow(r, fetch_dir, out_dir):
    rec = {"key": r.key, "link": r.link}
    hp = os.path.join(fetch_dir, "html", r.key + ".html.gz")
    try:
        html = gzip.open(hp, "rt", encoding="utf8").read() if os.path.exists(hp) else ""
    except (OSError, EOFError):
        html = ""
    base = r.final_url if isinstance(r.final_url, str) and r.final_url.startswith("http") else r.link
    tried = []
    for u in candidates(html, base, r.title) if html else []:
        tried.append(u)
        txt, kind, _s, _d = rp.get_text(u)
        if len(txt.split()) >= 400 and pc.hit_stats(txt)["n_strong"] >= 2:
            rec.update(route="followed", resolved_url=u, via="document linked from the listed page", kind=kind,
                       text_words=len(txt.split()), text_chars=len(txt))
            break
    else:
        doi = next((v for n, v in META.findall(html) if n.lower() == "citation_doi"), None)
        m = rp.DOI.search(urllib.parse.unquote(doi or r.link))
        if m or str(r.type) == "Research paper":
            txt, info, _meta = rp.try_open("https://doi.org/" + m.group(1) if m else r.link, r.title,
                                           str(r.type) == "Research paper")
            if txt and info.get("route") == "open":
                rec.update(info)
                rec.update(route="followed", text_words=len(txt.split()), text_chars=len(txt))
            else:
                txt = None
        else:
            txt = None
    rec["tried"] = tried
    if rec.get("route") == "followed":
        with gzip.open(os.path.join(out_dir, "texts", r.key + ".txt.gz"), "wt", encoding="utf8") as f:
            f.write(txt)
    else:
        rec["route"] = "none"
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys"); ap.add_argument("fetch_dir"); ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "texts"), exist_ok=True)
    K = pd.read_csv(a.keys)
    log = os.path.join(a.out, "follow.jsonl")
    done = {json.loads(l)["key"] for l in open(log)} if os.path.exists(log) else set()
    todo = [r for r in K.itertuples() if r.key not in done][: a.limit]
    print(f"{len(K)} pages, {len(done)} done, {len(todo)} to follow", flush=True)
    lock = threading.Lock()
    with open(log, "a") as out, ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(follow, r, a.fetch_dir, a.out) for r in todo]
        for fu in as_completed(futs):
            try:
                rec = fu.result()
            except Exception as e:  # noqa: BLE001
                continue
            with lock:
                out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
    print("done", flush=True)


if __name__ == "__main__":
    main()
