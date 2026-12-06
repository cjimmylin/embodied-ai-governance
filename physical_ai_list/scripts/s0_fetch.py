"""Stage 0: fetch every distinct link with an honestly identified crawler and keep
the readable text and (for web pages) the raw HTML, so later stages can read the
whole text and follow a landing page to its document.

Usage: python3 -I s0_fetch.py <links.csv> <out_dir> [--workers 48] [--limit N] [--only keys.txt]
                             [--shard i/n]

<links.csv> has columns key, link (the hand-over file common/links.csv, or any list
built the same way). Writes <out_dir>/fetch.jsonl, or fetch.s<i>.jsonl per shard (appended; a rerun resumes),
<out_dir>/texts/<key>.txt.gz and <out_dir>/html/<key>.html.gz. Source texts stay
out of the repository.

The crawler says what it is (no browser user-agent, no bot-check circumvention).
Sites that refuse it are handled in stage 2 through public archives and
open-access routes, or listed for a person.
"""
import argparse, gzip, hashlib, html as _html, json, os, re, subprocess, tempfile, threading, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlsplit

import pandas as pd
import requests
import trafilatura

UA = "Mozilla/5.0 (compatible; governance-research-crawler/1.0; automated academic research)"
MAX_BYTES = 40 * 1024 * 1024
PER_HOST = 2
host_locks = defaultdict(lambda: threading.Semaphore(PER_HOST))


def norm(u):
    return re.sub(r"^https?://(www\.)?", "", str(u).strip().lower()).rstrip("/")


def key(u):
    return hashlib.sha1(norm(u).encode()).hexdigest()[:16]


def pdf_text(data):
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(data); f.flush()
        try:
            r = subprocess.run(["pdftotext", "-enc", "UTF-8", f.name, "-"],
                               capture_output=True, timeout=120)
            return r.stdout.decode("utf8", "replace"), None
        except subprocess.TimeoutExpired:
            return "", "pdftotext timeout"


def enough(txt):
    """Is this a usable amount of text? 60 words, or 200 characters of a script written without spaces."""
    w = len(txt.split())
    return w >= 60 or (len(txt) >= 200 and len(txt) > 12 * w)


def html_text(html, url):
    """(text, title, error, how). The main text as trafilatura finds it; where that is
    next to nothing although the page holds text (some government page layouts defeat
    main-text detection), all the page's text instead (how = "all_text")."""
    how = "main_text"
    try:
        txt = trafilatura.extract(html, url=url, favor_recall=True,
                                  include_tables=True, include_comments=False) or ""
        meta = trafilatura.extract_metadata(html)
        title = (meta.title if meta else None) or ""
        if not enough(txt):
            for alt_fn in (trafilatura.html2txt, strip_tags):  # the second survives broken markup
                alt = alt_fn(html) or ""
                if enough(alt) and len(alt) > 3 * len(txt):
                    txt, how = alt, "all_text"
                    break
    except Exception as e:  # noqa: BLE001
        return "", "", f"extract error: {e!r}"[:200], how
    return txt, title, None, how


def get(link):
    """One GET with a single polite retry on 429/503 or a connection error."""
    last = None
    for attempt in range(2):
        try:
            r = requests.get(link, headers={"User-Agent": UA, "Accept": "*/*"},
                             timeout=(15, 45), stream=True, allow_redirects=True)
            if r.status_code in (429, 503) and attempt == 0:
                wait = min(int(r.headers.get("retry-after", "8") or 8) if str(
                    r.headers.get("retry-after", "8")).isdigit() else 8, 30)
                r.close(); time.sleep(wait); continue
            return r, None
        except Exception as e:  # noqa: BLE001
            last = type(e).__name__ + ": " + str(e)[:200]
            if attempt == 0:
                time.sleep(3)
    return None, last


def decode_html(data, declared=None):
    """Decode a page from its bytes. A charset declared in the HTTP header is used when
    the bytes really are in it; otherwise the encoding is detected from the bytes and
    the page's own meta tag (many pages, above all Chinese, Japanese, Korean, Russian
    and Arabic ones, send no charset, and assuming Latin-1 for them garbles the text)."""
    if declared and declared.lower() not in ("iso-8859-1", "latin-1", "latin1"):
        try:
            return data.decode(declared)
        except (LookupError, UnicodeDecodeError):
            pass
    try:
        return data.decode("utf8")
    except UnicodeDecodeError:
        pass
    m = re.search(rb"charset\s*=\s*[\"']?([\w-]+)", data[:4000], re.I)
    if m:
        try:
            return data.decode(m.group(1).decode("ascii"), "replace")
        except LookupError:
            pass
    return trafilatura.utils.decode_file(data) or data.decode("utf8", "replace")


def strip_tags(s):
    """All text of a marked-up page, by removing scripts, styles, comments and tags."""
    s = re.sub(r"<(script|style|noscript)\b.*?</\1\s*>|<!--.*?-->", " ", s, flags=re.S | re.I)
    s = re.sub(r"</(p|div|head|title|section|li|tr|h\d)\s*>|<br\s*/?>", "\n", s, flags=re.I)  # keep paragraph breaks
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"[ \t\r\xa0]+", " ", _html.unescape(s))
    return re.sub(r"\n\s*\n+", "\n", s).strip()


def xml_text(data):
    return strip_tags(data.decode("utf8", "replace"))


def json_text(data):
    """The text held in a JSON document (API answers that carry a law's or a notice's text)."""
    try:
        j = json.loads(data.decode("utf8", "replace"))
    except json.JSONDecodeError:
        return ""
    out = []

    def walk(x, key=None):
        if isinstance(x, dict):
            for k, v in x.items():
                if k not in ("tag", "attr"):
                    walk(v, k)
        elif isinstance(x, list):
            for v in x:
                walk(v, key)
        elif isinstance(x, str) and x.strip() and not x.startswith(("http://", "https://")):
            out.append(x.strip())
    walk(j)
    return "\n".join(out)


def extract(data, content_type, enc, url):
    """(kind, text, title, error, html or None) from raw bytes. enc is the charset the
    HTTP header declared, or None."""
    is_pdf = data[:5] == b"%PDF-" or content_type == "application/pdf"
    if is_pdf:
        txt, err = pdf_text(data)
        return "pdf", txt, "", err, None
    if b"<html" in data[:5000].lower() or "html" in content_type:
        html = decode_html(data, enc)
        txt, title, err, how = html_text(html, url)
        return ("html" if how == "main_text" else "html_all_text"), txt, title, err, html
    if "xml" in content_type or data[:5] == b"<?xml":
        return "xml", xml_text(data), "", None, None
    if "json" in content_type:
        return "json", json_text(data), "", None, None
    if content_type.startswith("text/"):
        return "other", data.decode("utf8", "replace"), "", None, None
    return "other", "", "", None, None


def declared_charset(r):
    m = re.search(r"charset\s*=\s*[\"']?([\w-]+)", r.headers.get("content-type") or "", re.I)
    return m.group(1) if m else None


def fetch(k, link, out_dir, save_html=True):
    rec = {"key": k, "link": link}
    t0 = time.time()
    host = urlsplit(link).hostname or ""
    with host_locks[host]:
        r, err = get(link)
        if r is None:
            rec.update(status=None, error=err, seconds=round(time.time() - t0, 1))
            return rec
        try:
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
            enc = declared_charset(r)
        except Exception as e:  # noqa: BLE001
            rec.update(error=type(e).__name__ + ": " + str(e)[:200],
                       seconds=round(time.time() - t0, 1))
            rec.setdefault("status", None)
            return rec
        finally:
            r.close()
    rec["bytes"] = len(data)
    kind, txt, title, err, html = "other", "", "", None, None
    if rec["status"] and rec["status"] < 400 and data:
        kind, txt, title, err, html = extract(data, rec["content_type"], enc, rec.get("final_url") or link)
    else:
        kind = "pdf" if data[:5] == b"%PDF-" else "html"
    rec["kind"] = kind
    if err:
        rec["error"] = err
    rec["title"] = (title or "")[:300]
    rec["text_chars"] = len(txt)
    rec["text_words"] = len(txt.split())
    if txt:
        with gzip.open(os.path.join(out_dir, "texts", k + ".txt.gz"), "wt", encoding="utf8") as f:
            f.write(txt)
    if html and save_html:
        with gzip.open(os.path.join(out_dir, "html", k + ".html.gz"), "wt", encoding="utf8") as f:
            f.write(html[:3_000_000])
    rec["seconds"] = round(time.time() - t0, 1)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("links"); ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=48)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--only", help="file with one key per line")
    ap.add_argument("--redo", help="fetch the keys in --only again, writing to fetch.<name>.jsonl "
                                   "(for a slower second pass over links that timed out or were rate-limited)")
    ap.add_argument("--per-host", type=int, default=2)
    ap.add_argument("--shard", help="i/n: take only keys with int(key,16) %% n == i; run n processes, one per "
                                    "shard, to use several cores (text extraction is CPU-bound)")
    a = ap.parse_args()
    for d in ("texts", "html"):
        os.makedirs(os.path.join(a.out, d), exist_ok=True)
    links = pd.read_csv(a.links)
    if a.only:
        keep = {l.strip() for l in open(a.only) if l.strip()}
        links = links[links.key.isin(keep)]
    log = os.path.join(a.out, "fetch.jsonl")
    if a.shard:
        i, n = map(int, a.shard.split("/"))
        links = links[links.key.map(lambda k: int(k, 16) % n == i)]
        log = os.path.join(a.out, f"fetch.s{i}.jsonl")
    done = set()
    global host_locks
    host_locks = defaultdict(lambda: threading.Semaphore(a.per_host))
    if a.redo:
        log = os.path.join(a.out, f"fetch.{a.redo}.jsonl")
    for fn in ([os.path.basename(log)] if a.redo and os.path.exists(log) else [] if a.redo else os.listdir(a.out)):  # every log in the folder counts as done, whichever shard wrote it
        if fn.startswith("fetch") and fn.endswith(".jsonl"):
            with open(os.path.join(a.out, fn)) as f:
                for l in f:
                    try:
                        done.add(json.loads(l)["key"])
                    except (json.JSONDecodeError, KeyError):
                        continue
    todo = [(k, l) for k, l in zip(links.key, links.link) if k not in done]
    if a.limit:
        todo = todo[: a.limit]
    by_host = defaultdict(list)  # interleave hosts so the per-host limit does not stall the pool
    for k, l in todo:
        by_host[urlsplit(str(l)).hostname].append((k, l))
    order = []
    while by_host:
        for h in list(by_host):
            order.append(by_host[h].pop())
            if not by_host[h]:
                del by_host[h]
    print(f"{len(links)} links, {len(done)} done, {len(order)} to fetch", flush=True)
    lock = threading.Lock()
    n = 0
    with open(log, "a") as out, ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(fetch, k, str(l), a.out) for k, l in order]
        for fu in as_completed(futs):
            rec = fu.result()
            with lock:
                out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
                n += 1
                if n % 1000 == 0:
                    print(f"{n}/{len(order)} fetched", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
