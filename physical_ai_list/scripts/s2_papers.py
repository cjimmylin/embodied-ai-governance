"""Stage 2e: a second pass for research papers that stage 2b left with no text, or with
an abstract only, through open scholarly indexes other than OpenAlex.

Usage: python3 -I s2_papers.py <keys.csv> <out_dir> [--workers 6]      # the quick routes
       python3 -I s2_papers.py <keys.csv> <out_dir> --core             # then the slow one

<keys.csv> has columns key, link, title, doi (may be empty), have ("abstract" when
stage 2b already holds an abstract, else empty). Routes, each a public API of an open
index:

  epmc      Europe PMC: the open-access full text, where the article has one
  s2        Semantic Scholar: the open-access PDF it records, fetched by the crawler
  core      CORE (core.ac.uk): the full text of a repository copy, as CORE holds it.
            Without a key CORE answers about ten searches in ten minutes, so this
            is a separate, very slow pass (--core) over the papers still without a
            full text; with a CORE key it takes minutes (--core-gap 1). The key is
            not read here: save it as a network secret for api.core.ac.uk, so the
            proxy adds it

A full text is kept only if the paper's title is found near its start. Where no full
text is found and stage 2b had no abstract either, the abstract is taken from Europe
PMC, Semantic Scholar, Crossref or CORE, in that order, and marked as an abstract.

Appends one record per source to <out_dir>/papers.jsonl (quick pass) or core.jsonl
(CORE pass); a rerun resumes. Texts go to <out_dir>/texts/<key>.txt.gz. No route impersonates a browser or works around
a bot check; no contact details are sent to the indexes.
"""
import argparse, gzip, json, os, re, sys, threading, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import requests
from rapidfuzz import fuzz

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s0_fetch as f0  # noqa: E402
import s2_repair as r2  # noqa: E402

for host, n in (("api.core.ac.uk", 1), ("api.semanticscholar.org", 1), ("www.ebi.ac.uk", 3), ("api.crossref.org", 2)):
    r2.locks[host] = threading.Semaphore(n)
S2_FIELDS = "title,abstract,openAccessPdf,externalIds"
core_wait = threading.Lock()
core_next = [0.0]
CORE_GAP = [61.0]  # seconds between CORE searches; --core-gap lowers it when a key is in use


def api(url, tries=4, pause=20):
    """GET a JSON API, waiting out rate limits. Returns the parsed body or None."""
    for i in range(tries):
        s, _fu, _ct, data, _enc = r2.http(url, accept="application/json", timeout=(15, 60))
        if s == 200:
            try:
                return json.loads(data)
            except json.JSONDecodeError:
                return None
        if s in (429, 503, None) and i < tries - 1:
            time.sleep(pause * (i + 1)); continue
        return None


def clean(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(s or ""))).strip()


def is_paper(txt, title):
    """Is the title found near the start of the text?"""
    t = r2._t(title)
    if len(t.split()) < 3:
        return True
    return fuzz.partial_ratio(t, r2._t(txt[:6000])) >= 85


def _retry_after(r):
    """Seconds until CORE's rate-limit window reopens, from its X-RateLimit-Retry-After header."""
    try:
        t = pd.Timestamp(r.headers.get("X-RateLimit-Retry-After"))
        return max(0.0, min(900.0, (t - pd.Timestamp.now(tz=t.tz)).total_seconds()))
    except (TypeError, ValueError):
        return 0.0


def core_get(url):
    """One CORE call. Without a key CORE answers about ten searches in ten minutes:
    keep to one a minute, and wait again when it says 'too many requests'. With a key
    (set as a network secret, so nothing is sent from here) the gap can be a second."""
    with core_wait:
        for _attempt in range(4):
            d = core_next[0] - time.time()
            if d > 0:
                time.sleep(d)
            try:
                r = requests.get(url, headers={"User-Agent": f0.UA, "Accept": "application/json"}, timeout=(15, 60))
            except requests.RequestException:
                core_next[0] = time.time() + CORE_GAP[0]
                return None
            gap = CORE_GAP[0]
            if r.status_code == 429 or str(r.headers.get("X-RateLimit-Remaining", "")).strip() in ("0", "1"):
                gap = max(gap, _retry_after(r) + 1)
            core_next[0] = time.time() + gap
            if r.status_code == 200:
                try:
                    return r.json()
                except ValueError:
                    return None
            if r.status_code != 429:
                return None
        return None


def core(doi, title):
    """A repository copy by DOI; where CORE has no record under the DOI, by exact title."""
    tq = 'title:"' + re.sub(r'["\\]', " ", title)[:200] + '"'
    r = core_get("https://api.core.ac.uk/v3/search/works/?limit=3&q=" + urllib.parse.quote(f'doi:"{doi}"' if doi else tq))
    by_doi = bool(doi)
    if doi and not (r or {}).get("results") and len(title.split()) >= 5:
        r = core_get("https://api.core.ac.uk/v3/search/works/?limit=3&q=" + urllib.parse.quote(tq))
        by_doi = False
    best = {}
    for w in (r or {}).get("results", []):
        if by_doi and str(w.get("doi") or "").lower() != doi:
            continue
        if not by_doi and fuzz.ratio(r2._t(w.get("title")), r2._t(title)) < 93:
            continue
        page = next((x["url"] for x in w.get("links") or [] if x.get("type") == "display"), None) \
            or f"https://core.ac.uk/works/{w.get('id')}"
        ft = w.get("fullText") or ""
        if r2.good(ft, 600) and is_paper(ft, w.get("title") or title):
            return {"full": ft, "url": page, "title": w.get("title")}
        if w.get("abstract") and not best:
            best = {"abstract": clean(w["abstract"]), "url": page, "title": w.get("title")}
    return best


def epmc(doi):
    r = api("https://www.ebi.ac.uk/europepmc/webservices/rest/search?resultType=core&format=json&query="
            + urllib.parse.quote(f'DOI:"{doi}"'))
    for w in ((r or {}).get("resultList") or {}).get("result", []):
        if str(w.get("doi") or "").lower() != doi:
            continue
        out = {"abstract": clean(w.get("abstractText")), "title": clean(w.get("title")),
               "url": f"https://europepmc.org/article/{w.get('source')}/{w.get('id')}"}
        if w.get("pmcid") and w.get("isOpenAccess") == "Y":
            txt, _k, _s, _d = r2.get_text(
                f"https://www.ebi.ac.uk/europepmc/webservices/rest/{w['pmcid']}/fullTextXML")
            if r2.good(txt, 600):
                out.update(full=txt, url=f"https://europepmc.org/article/PMC/{w['pmcid']}")
        return out
    return {}


def s2_batch(dois):
    """Semantic Scholar records for a list of DOIs: {doi: record}."""
    out = {}
    todo = [dois[i:i + 25] for i in range(0, len(dois), 25)]  # large batches are refused without a key
    while todo:
        chunk = todo.pop()
        for attempt in range(4):
            try:
                r = requests.post("https://api.semanticscholar.org/graph/v1/paper/batch",
                                  params={"fields": S2_FIELDS}, json={"ids": ["DOI:" + d for d in chunk]},
                                  headers={"User-Agent": f0.UA}, timeout=(15, 90))
            except requests.RequestException:
                time.sleep(15); continue
            if r.status_code == 200:
                for d, w in zip(chunk, r.json()):
                    if w:
                        out[d] = w
                break
            if r.status_code == 400:  # one identifier in the chunk is not accepted: narrow it down
                if len(chunk) > 1:
                    todo += [chunk[:len(chunk) // 2], chunk[len(chunk) // 2:]]
                break
            time.sleep(10 * (attempt + 1))
        time.sleep(2)
    return out


def s2_title(title):
    r = api("https://api.semanticscholar.org/graph/v1/paper/search/match?fields=" + S2_FIELDS + "&query="
            + urllib.parse.quote(" ".join(re.sub(r"[^\w\s-]", " ", title).split()[:25])), tries=3, pause=15)
    for w in (r or {}).get("data", []):
        if fuzz.ratio(r2._t(w.get("title")), r2._t(title)) >= 93:
            return w
    return None


def crossref(doi):
    r = api("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))
    m = (r or {}).get("message") or {}
    return {"abstract": clean(m.get("abstract")), "title": clean((m.get("title") or [""])[0]),
            "url": "https://doi.org/" + doi} if m.get("abstract") else {}


def save(out_dir, k, txt):
    with gzip.open(os.path.join(out_dir, "texts", k + ".txt.gz"), "wt", encoding="utf8") as f:
        f.write(txt)


def abstract_text(a, title):
    return (f"[ABSTRACT ONLY, {a[1].replace('abstract ', '')}; the full text is not openly available]\n"
            f"{a[3] or title}\n\n{a[0]}")


def one(row, s2, out_dir):
    """The quick routes: Europe PMC, Semantic Scholar, Crossref."""
    k, link, title, doi, have = row.key, row.link, str(row.title or ""), str(row.doi or "").lower(), str(row.have or "")
    rec = {"key": k, "doi": doi, "tried": []}
    full = None
    abstracts = []
    w = s2.get(doi) if doi else (s2_title(title) if len(title.split()) >= 4 else None)
    if w and not doi:
        doi = str((w.get("externalIds") or {}).get("DOI") or "").lower()
        rec["doi"] = doi
    if doi:
        e = epmc(doi)
        rec["tried"].append("epmc")
        if e.get("full"):
            full = (e["full"], "open-access full text in Europe PMC", e["url"])
        elif e.get("abstract"):
            abstracts.append((e["abstract"], "abstract from Europe PMC", e["url"], e.get("title")))
    if not full and w:
        rec["tried"].append("s2")
        u = (w.get("openAccessPdf") or {}).get("url")
        if u and f0.norm(u) != f0.norm(link) and "doi.org/" not in u:
            txt, _k, _s, _d = r2.get_text(u)
            if r2.good(txt, 600) and is_paper(txt, w.get("title") or title):
                full = (txt, "open-access copy recorded by Semantic Scholar", u)
        if w.get("abstract"):
            abstracts.append((clean(w["abstract"]), "abstract from Semantic Scholar",
                              "https://www.semanticscholar.org/paper/" + w["paperId"], w.get("title")))
    if not full and not have and doi and not any(len(a[0].split()) >= 60 for a in abstracts):
        x = crossref(doi)
        rec["tried"].append("crossref")
        if x:
            abstracts.append((x["abstract"], "abstract from Crossref", x["url"], x.get("title")))
    if full:
        rec.update(route="open", via=full[1], resolved_url=full[2], kind="document", text_words=len(full[0].split()))
        save(out_dir, k, full[0])
    else:
        a = None if have else next((a for a in abstracts if len(a[0].split()) >= 60), None)
        if a:
            txt = abstract_text(a, title)
            rec.update(route="abstract", via=a[1], resolved_url=a[2], kind="abstract", text_words=len(txt.split()))
            save(out_dir, k, txt)
        else:
            rec["route"] = "none"
    return rec


def one_core(row, prev, out_dir):
    """The slow route: CORE, for papers the quick routes gave no full text for."""
    k, title, have = row.key, str(row.title or ""), str(row.have or "")
    doi = str(row.doi or prev.get("doi") or "").lower()
    rec = {"key": k, "doi": doi, "tried": ["core"], "route": "none"}
    c = core(doi, title) if (doi or len(title.split()) >= 5) else {}
    if c.get("full"):
        rec.update(route="open", via="open-access copy found through CORE", resolved_url=c["url"], kind="document",
                   text_words=len(c["full"].split()))
        save(out_dir, k, c["full"])
    elif c.get("abstract") and len(c["abstract"].split()) >= 60 and not have and prev.get("route") == "none":
        txt = abstract_text((c["abstract"], "abstract from CORE", c["url"], c.get("title")), title)
        rec.update(route="abstract", via="abstract from CORE", resolved_url=c["url"], kind="abstract",
                   text_words=len(txt.split()))
        save(out_dir, k, txt)
    return rec


def load(path):
    out = {}
    if os.path.exists(path):
        for line in open(path):
            try:
                r = json.loads(line)
                out[r["key"]] = r
            except (json.JSONDecodeError, KeyError):
                continue
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys"); ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--core", action="store_true", help="run the slow CORE pass (after the quick pass)")
    ap.add_argument("--core-gap", type=float, default=61.0,
                    help="seconds between CORE searches: 61 without a key, about 1 with one")
    a = ap.parse_args()
    CORE_GAP[0] = a.core_gap
    os.makedirs(os.path.join(a.out, "texts"), exist_ok=True)
    K = pd.read_csv(a.keys, dtype=str).fillna("")
    quick = load(os.path.join(a.out, "papers.jsonl"))
    log = os.path.join(a.out, "core.jsonl" if a.core else "papers.jsonl")
    done = load(log)
    if a.core:  # only papers the quick pass looked up and found no full text for
        todo = [r for r in K.itertuples() if r.key in quick and quick[r.key].get("route") != "open"
                and r.key not in done]
        s2 = {}
    else:
        todo = [r for r in K.itertuples() if r.key not in done]
        s2 = s2_batch(sorted({r.doi.lower() for r in todo if r.doi}))
        print(f"Semantic Scholar knows {len(s2)} of the DOIs", flush=True)
    print(f"{len(K)} papers, {len(done)} done, {len(todo)} to look up", flush=True)
    n = 0
    with open(log, "a") as out, ThreadPoolExecutor(1 if a.core else a.workers) as ex:
        futs = {(ex.submit(one_core, r, quick[r.key], a.out) if a.core else ex.submit(one, r, s2, a.out)): r.key
                for r in todo}
        for fu in as_completed(futs):
            try:
                rec = fu.result()
            except Exception as e:  # noqa: BLE001
                rec = {"key": futs[fu], "route": "none", "error": f"{type(e).__name__}: {str(e)[:150]}"}
            out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
            n += 1
            if n % 25 == 0:
                print(n, "done", flush=True)


if __name__ == "__main__":
    main()
