"""Stage 0 (repair of an earlier run): re-extract the text of saved pages (1) whose HTML
was decoded as Latin-1 although it was in another encoding (pages that send no charset),
or (2) whose main text could not be found although the page holds text.

Usage: python3 -I s0_reextract.py <fetch_dir> [--workers 4]

Latin-1 decoding loses nothing, so the original bytes are recovered from the saved
HTML, decoded properly and extracted again. Writes the corrected text and HTML in
place and one record per corrected page to <fetch_dir>/fetch.fixenc.jsonl
(marked "reextracted"; later stages prefer it to the first record).
"""
import argparse, glob, gzip, json, os, sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s0_fetch as f0  # noqa: E402

DIR = None


def fix(path):
    k = os.path.basename(path)[:-len(".html.gz")]
    try:
        h = gzip.open(path, "rt", encoding="utf8").read()
    except (OSError, UnicodeDecodeError, EOFError):
        return None
    redecoded = False
    if not h.isascii():
        try:
            good = f0.decode_html(h.encode("latin-1"), None)  # only possible if it was decoded as Latin-1
            if good != h:
                h, redecoded = good, True
        except UnicodeEncodeError:
            pass
    tp = os.path.join(DIR, "texts", k + ".txt.gz")
    try:
        cur = gzip.open(tp, "rt", encoding="utf8").read() if os.path.exists(tp) else ""
    except (OSError, EOFError):
        cur = ""
    if not redecoded and f0.enough(cur):
        return None
    txt, title, err, how = f0.html_text(h, "")
    if not redecoded and len(txt) <= len(cur):
        return None
    if redecoded:
        with gzip.open(path, "wt", encoding="utf8") as f:
            f.write(h)
    if txt:
        with gzip.open(tp, "wt", encoding="utf8") as f:
            f.write(txt)
    elif os.path.exists(tp):
        os.remove(tp)
    return {"key": k, "reextracted": True, "redecoded": redecoded,
            "kind": "html" if how == "main_text" else "html_all_text", "title": (title or "")[:300],
            "text_chars": len(txt), "text_words": len(txt.split()), **({"error": err} if err else {})}


def main():
    global DIR
    ap = argparse.ArgumentParser()
    ap.add_argument("fetch_dir"); ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    DIR = a.fetch_dir
    paths = sorted(glob.glob(os.path.join(DIR, "html", "*.html.gz")))
    first = {}
    for fn in sorted(glob.glob(os.path.join(DIR, "fetch*.jsonl"))):
        if fn.endswith("fixenc.jsonl"):
            continue
        for l in open(fn):
            try:
                r = json.loads(l)
            except json.JSONDecodeError:
                continue
            if r.get("status") and r["status"] < 400 and str(r.get("kind")).startswith("html"):
                first[r["key"]] = r
    n = 0
    with Pool(a.workers) as p, open(os.path.join(DIR, "fetch.fixenc.jsonl"), "a") as out:
        for res in p.imap_unordered(fix, paths, chunksize=40):
            if not res:
                continue
            if res["key"] not in first:
                continue
            rec = {**first[res["key"]], **res}
            out.write(json.dumps(rec, ensure_ascii=False) + "\n"); n += 1
    print(f"{len(paths)} saved pages checked, {n} re-extracted", flush=True)


if __name__ == "__main__":
    main()
