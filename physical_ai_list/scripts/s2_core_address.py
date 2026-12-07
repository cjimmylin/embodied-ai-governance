"""Stage 2f: an address a reader can open for each text that s2_papers.py read through CORE.

CORE's own pages ask automated readers for a browser check, so they cannot be verified by
script. Each CORE record names the repository pages it was harvested from. This script
fetches those pages with the crawler's own identity and keeps the first that answers and
shows the paper's title. Where none does, the CORE page stays as the address.

Usage: python3 -I s2_core_address.py <set_dir>

<set_dir> is a second-pass set (work/second/<name>/) whose info.csv (key, cls, url, via)
holds CORE record pages (https://core.ac.uk/works/<id>) in `url`. The CORE records are
cached in <set_dir>/rec and <set_dir>/out. Writes <set_dir>/addr.csv (what was tried for
each record), keeps the first info.csv as info_core_pages.csv and rewrites info.csv with
the address found. The CORE key is not read here: it is a network secret for
api.core.ac.uk. No browser is imitated and no bot check is worked around.
"""
import json, os, re, shutil, sys, time

import pandas as pd
import requests
from rapidfuzz import fuzz

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s0_fetch as f  # noqa: E402

API = "https://api.core.ac.uk/v3"
SKIP = re.compile(r"(doi\.org|scopus\.com|core\.ac\.uk|webofscience|ssrn\.com)")  # not a repository page
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()  # noqa: E731


def cached(url, path):
    """A CORE API record, from the cache or fetched once."""
    if not os.path.exists(path):
        r = requests.get(url, timeout=60)
        if r.status_code != 200:
            time.sleep(3)
            return None
        open(path, "w").write(r.text)
        time.sleep(0.4)
    return json.load(open(path))


def source_addresses(work, D):
    urls = []
    for o in (work.get("outputs") or [])[:8]:
        oj = cached(o, f"{D}/out/{o.rsplit('/', 1)[1]}.json") or {}
        for u in (oj.get("sourceFulltextUrls") or []) + [x.get("url") for x in (oj.get("urls") or [])]:
            if u and u not in urls and not SKIP.search(u):
                urls.append(u)
    # landing pages before files: a landing page keeps working when the file is moved
    urls.sort(key=lambda u: (u.lower().endswith(".pdf") or "/viewcontent" in u or "/download" in u, len(u)))
    return urls


def probe(u, title):
    """(accepted, note): accepted when the page answers and the title is found near its start."""
    try:
        r = f.get(u)
        if isinstance(r, tuple):
            r = r[0]
        if r is None or not hasattr(r, "status_code"):
            return False, "no answer"
        if r.status_code != 200:
            return False, str(r.status_code)
        out = f.extract(r.content[: f.MAX_BYTES], r.headers.get("Content-Type", ""), f.declared_charset(r), r.url)
        txt = " ".join(((out[2] or "") + " " + (out[1] or "")).split())
        score = fuzz.partial_ratio(norm(title), norm(txt[:6000])) if title else 0
        return score >= 85 and len(txt.split()) >= 40, f"200, title match {score:.0f}"
    except Exception as e:  # noqa: BLE001
        return False, repr(e)[:60]


def main():
    D = sys.argv[1].rstrip("/")
    os.makedirs(f"{D}/rec", exist_ok=True)
    os.makedirs(f"{D}/out", exist_ok=True)
    if not os.path.exists(f"{D}/info_core_pages.csv"):
        shutil.copy(f"{D}/info.csv", f"{D}/info_core_pages.csv")
    info = pd.read_csv(f"{D}/info_core_pages.csv")
    rows = []
    for it in info.itertuples():
        wid = it.url.rsplit("/", 1)[1]
        work = cached(f"{API}/works/{wid}", f"{D}/rec/{wid}.json") or {}
        title, got, tried = work.get("title") or "", "", []
        for u in source_addresses(work, D)[:6]:
            ok, note = probe(u, title)
            tried.append([u, note])
            if ok:
                got = u
                break
        rows.append({"key": it.key, "cls": it.cls, "core_url": it.url, "addr": got, "tried": json.dumps(tried)})
        print(it.key, it.cls, got or tried, flush=True)
    A = pd.DataFrame(rows)
    A.to_csv(f"{D}/addr.csv", index=False)
    found = A.set_index("key").addr
    info["url"] = [found.get(k) or u for k, u in zip(info.key, info.url)]
    info.to_csv(f"{D}/info.csv", index=False)
    print(len(A), "records;", int((A.addr != "").sum()), "with a repository page that answers")


if __name__ == "__main__":
    main()
