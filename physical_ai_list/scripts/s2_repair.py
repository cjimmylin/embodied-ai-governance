"""Stage 2b: find a readable copy for sources whose link does not give one.

Usage: python3 -I s2_repair.py <keys.csv> <out_dir> [--workers 12] [--limit N]
                               [--iso-open-data iso_deliverables_metadata.jsonl]

<keys.csv> has columns key, link, title, type (the sources to repair). For each, the
routes below are tried in order until one returns at least MIN_WORDS words of text:

  official   an official alternative address for the same document:
             EUR-Lex and European Parliament adopted texts -> the EU Publications Office
             (CELLAR), by CELEX number, OJ reference or COM number;
             European Parliament reports and motions -> the Parliament's open-data
             service; its studies -> CELLAR, found by title;
             ecfr.gov -> the same part of the Code of Federal Regulations on govinfo.gov;
             undocs.org -> the UN documents API; congress.gov bills -> govinfo.gov;
             federalregister.gov -> the Federal Register API; laws.e-gov.go.jp -> the
             e-Gov law API
  open       for a DOI (in the link, or found by exact title in OpenAlex for a research
             paper): the open-access copy OpenAlex records (PubMed Central, a repository,
             the publisher); arXiv abstract pages -> the arXiv PDF
  archive    the Internet Archive's Wayback Machine copy of the same address. Where this
             machine cannot read web.archive.org, the copy's address is still recorded
             (route "archive_unread"): the link is repaired but its text was not read here
  abstract   for a paper with no open copy: the abstract from OpenAlex (marked as such)
  catalogue  for an ISO standard: its record in ISO Open Data (reference, title, scope,
             status), marked as a catalogue record; the standard itself is sold

No route impersonates a browser or works around a bot check. Appends one record per
source to <out_dir>/repair.jsonl (a rerun resumes) and writes the text to
<out_dir>/texts/<key>.txt.gz. Sources with no route left are the "not accessible" list.
"""
import argparse, gzip, json, os, re, sys, threading, time, urllib.parse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import requests
from rapidfuzz import fuzz

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s0_fetch as f0  # noqa: E402

MIN_WORDS = 150
UA = f0.UA
locks = defaultdict(lambda: threading.Semaphore(3))
locks["archive.org"] = threading.Semaphore(8)
locks["api.openalex.org"] = threading.Semaphore(8)
locks["eutils.ncbi.nlm.nih.gov"] = threading.Semaphore(2)
ARCHIVE_READABLE = None  # set in main(): can this machine read web.archive.org at all?
ISO = {"by_id": {}, "by_ref": defaultdict(list)}
DOI = re.compile(r"(10\.\d{4,9}/[^\s\"<>?#]+)", re.I)


def http(url, accept="*/*", timeout=(15, 60), max_bytes=40 * 1024 * 1024, lang=None):
    host = urllib.parse.urlsplit(url).hostname or ""
    h = {"User-Agent": UA, "Accept": accept}
    if lang:
        h["Accept-Language"] = lang
    err = "error"
    with locks[host]:
        for attempt in range(2):
            try:
                with requests.get(url, headers=h, timeout=timeout, stream=True, allow_redirects=True) as r:
                    if r.status_code in (429, 503) and attempt == 0:
                        time.sleep(10); continue
                    buf = bytearray()
                    for ch in r.iter_content(65536):
                        buf += ch
                        if len(buf) > max_bytes:
                            break
                    return r.status_code, r.url, (r.headers.get("content-type") or "").split(";")[0].lower(), \
                        bytes(buf), f0.declared_charset(r)
            except Exception as e:  # noqa: BLE001
                err = type(e).__name__
                if attempt == 0:
                    time.sleep(3)
        return None, url, err, b"", None


def text_of(status, final, ctype, data, enc):
    if not status or status >= 400 or not data:
        return "", ""
    kind, txt, _title, _err, _html = f0.extract(data, ctype, enc, final)
    return txt or "", kind


def get_text(url, **kw):
    s, fu, ct, data, enc = http(url, **kw)
    txt, kind = text_of(s, fu, ct, data, enc)
    return txt, kind, s, data


def good(txt, n=MIN_WORDS):
    w = len(txt.split())  # the second test is for scripts written without spaces
    return w >= n or (len(txt) >= 4 * n and len(txt) > 12 * w)


# ---------- official alternative addresses ----------

def cellar(kind, ident, lang):
    """Text of an EU document from the Publications Office, or ''. lang: two-letter code."""
    base = f"https://publications.europa.eu/resource/{kind}/{ident}"
    for acc in ("application/xhtml+xml", "text/html", "application/pdf"):
        s, fu, ct, data, enc = http(base, accept=acc, lang=lang)
        if s == 300:  # several documents under one number: take the first that has text
            for u in re.findall(r'href="([^"]+)"', data.decode("utf8", "replace"))[:4]:
                txt, _k, _s, _d = get_text(u, accept=acc, lang=lang)
                if good(txt):
                    return txt, base
            continue
        txt, _k = text_of(s, fu, ct, data, enc)
        if good(txt):
            return txt, base
    return "", base


def eu_ids(link):
    """(kind, identifier) pairs under which CELLAR may hold the document a link points to."""
    u = urllib.parse.unquote(link)
    out = []
    m = re.search(r"uri=(?:CELEX|celex):([0-9A-Za-z()_]+(?:-\d{8})?)", u)
    if m:
        out.append(("celex", m.group(1)))
        if m.group(1).startswith("0"):  # a consolidated version: fall back to the act as adopted
            out.append(("celex", "3" + m.group(1)[1:].split("-")[0]))
    m = re.search(r"uri=(COM|SWD|JOIN|SEC):(\d{4}):(\d+):FIN", u, re.I)
    if m:
        out.append(("comnat", f"{m.group(1).upper()}_{m.group(2)}_{int(m.group(3)):04d}_FIN"))
    m = re.search(r"uri=OJ:([LC]_\d{6,})", u, re.I)
    if m:
        out.append(("oj", m.group(1).upper()))
    # European Parliament adopted texts: TA-9-2024-0138, P8-TA-2017-0051, P8_TA(2017)0051
    m = re.search(r"TA[-_(]+(?:\d+[-_])?(\d{4})[-_)]+(\d{4})", u) if "europarl.europa.eu" in u else None
    if m:
        out += [("celex", f"5{m.group(1)}IP{m.group(2)}"), ("celex", f"5{m.group(1)}AP{m.group(2)}")]
    return out


def ep_doc_id(link):
    """(document id, language) for a European Parliament plenary document, in the form the
    Parliament's open-data service uses (A-8-2017-0005, B-8-2018-0360, TA-8-2017-0051)."""
    u = urllib.parse.unquote(link).replace("+", " ")
    m = re.search(r"doceo/document/(A|B|RC|TA)-(\d{1,2})-(\d{4})-(\d{4})(?:_([A-Z]{2}))?", u)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}-{m.group(4)}", (m.group(5) or "EN").lower()
    m = re.search(r"(?:REPORT|MOTION) ([AB])(\d{1,2})-(\d{4})-(\d{4}) .*?//([A-Z]{2})", u)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}-{m.group(4)}", m.group(5).lower()
    m = re.search(r"P(\d{1,2})[-_]TA(?:-PROV)?[-_(]*(\d{4})[-_)]*(\d{4})(?:_([A-Z]{2}))?", u)
    if m:
        return f"TA-{m.group(1)}-{m.group(2)}-{m.group(3)}", (m.group(4) or "EN").lower()
    return None, None


def europarl_open_data(link):
    """A plenary document from data.europarl.europa.eu, the Parliament's open-data service."""
    doc, lang = ep_doc_id(link)
    if not doc:
        return None, None
    s, _fu, _ct, data, _enc = http(f"https://data.europarl.europa.eu/api/v2/documents/{doc}"
                                   "?format=application%2Fld%2Bjson", accept="application/ld+json")
    if s != 200:
        return None, None
    files = set(re.findall(r'"(distribution/[^"]+)"', data.decode("utf8", "replace")))
    for lg in dict.fromkeys((lang, "en")):
        for ext in ("html", "xhtml", "xml", "pdf", "docx"):
            for f in sorted(x for x in files if x.lower().endswith(f"_{lg}.{ext}")):
                u = "https://data.europarl.europa.eu/" + f
                txt, kind, _s, _d = get_text(u)
                if good(txt):
                    return txt, {"route": "official", "resolved_url": u,
                                 "via": "European Parliament open-data service", "kind": kind}
    return None, None


def cellar_by_title(title):
    """A study or report in the EU Publications Office (CELLAR), found by its title."""
    words = re.sub(r"[^\w\s-]", " ", str(title)).split()
    if len(words) < 3 or str(title).lower().startswith("http"):
        return None, None
    phrase = " ".join(words[:8]).replace("'", " ")
    q = ("PREFIX cdm: <http://publications.europa.eu/ontology/cdm#> SELECT DISTINCT ?t ?m WHERE { "
         "?e cdm:expression_title ?t . ?t bif:contains \"'" + phrase + "'\" . "
         "?e cdm:expression_uses_language <http://publications.europa.eu/resource/authority/language/ENG> . "
         "?m cdm:manifestation_manifests_expression ?e ; cdm:manifestation_type ?ty . "
         "FILTER(STRSTARTS(STR(?ty), 'pdf')) } LIMIT 10")
    s, _fu, _ct, data, _enc = http("https://publications.europa.eu/webapi/rdf/sparql?format="
                                   "application%2Fsparql-results%2Bjson&query=" + urllib.parse.quote(q),
                                   accept="application/sparql-results+json")
    try:
        rows = json.loads(data)["results"]["bindings"] if s == 200 else []
    except (json.JSONDecodeError, KeyError):
        rows = []
    for r in rows:
        if fuzz.partial_ratio(_t(title), _t(r["t"]["value"])) < 88:
            continue
        u = r["m"]["value"].replace("http://", "https://") + "/DOC_1"
        txt, kind, _s, _d = get_text(u)
        if good(txt, 600):
            return txt, {"route": "official", "resolved_url": u, "via": "EU Publications Office (CELLAR), "
                         "found by title", "kind": kind}
    return None, None


def try_official(link, _title):
    pr = urllib.parse.urlsplit(link)
    host = (pr.hostname or "").lower()
    if host.endswith("europarl.europa.eu"):
        txt, info = europarl_open_data(link)
        if not txt and re.search(r"/etudes/|/thinktank/", link):
            txt, info = cellar_by_title(_title)
        if txt:
            return txt, info
    m = re.search(r"ecfr\.gov/current/title-(\d+)/.*?part-(\d+)", link)
    if m:  # the Code of Federal Regulations as the Government Publishing Office publishes it
        u = f"https://www.govinfo.gov/link/cfr/{m.group(1)}/{m.group(2)}?link-type=xml&year=mostrecent"
        txt, kind, _s, _d = get_text(u)
        if good(txt):
            return txt, {"route": "official", "resolved_url": u, "via": "govinfo.gov (US Government Publishing "
                         "Office), latest annual edition of the CFR part", "kind": kind}
    if host.endswith("europa.eu"):
        lm = re.search(r"/(?:legal-content|TXT)/([A-Z]{2})/|_([A-Z]{2})\.(?:html|pdf)", link)
        lang = ((lm.group(1) or lm.group(2)) if lm else "EN").lower()
        for kind, ident in eu_ids(link):
            for lg in dict.fromkeys((lang, "en")):
                txt, base = cellar(kind, ident, lg)
                if txt:
                    return txt, {"route": "official", "resolved_url": base,
                                 "via": "EU Publications Office (CELLAR)", "kind": "html"}
    if host.endswith("undocs.org"):
        sym = re.sub(r"^/?(en|fr|es|ru|ar|zh)/", "", pr.path.strip("/"), flags=re.I)
        if sym:
            u = "https://documents.un.org/api/symbol/access?s=" + urllib.parse.quote(sym, safe="/.") + "&l=E"
            txt, kind, _s, _d = get_text(u)
            if good(txt):
                return txt, {"route": "official", "resolved_url": u, "via": "UN documents API", "kind": kind}
    m = re.search(r"congress\.gov/bill/(\d+)(?:st|nd|rd|th)-congress/(house|senate)-"
                  r"(bill|resolution|joint-resolution|concurrent-resolution)/(\d+)", link)
    if m:
        t = {("house", "bill"): "hr", ("senate", "bill"): "s", ("house", "resolution"): "hres",
             ("senate", "resolution"): "sres", ("house", "joint-resolution"): "hjres",
             ("senate", "joint-resolution"): "sjres", ("house", "concurrent-resolution"): "hconres",
             ("senate", "concurrent-resolution"): "sconres"}[(m.group(2), m.group(3))]
        u = f"https://www.govinfo.gov/link/bills/{m.group(1)}/{t}/{m.group(4)}?billversion=mostrecent&link-type=html"
        s, fu, ct, data, enc = http(u)
        txt, kind = text_of(s, fu, ct, data, enc)
        if good(txt):
            return txt, {"route": "official", "resolved_url": fu, "via": "govinfo.gov (US Government Publishing "
                         "Office), most recent version of the bill", "kind": kind}
    m = re.search(r"federalregister\.gov/(?:documents/(?:full_text/\w+/)?\d{4}/\d{2}/\d{2}/|d/)([A-Z0-9]+-\d+)", link)
    if m:
        s, _fu, _ct, data, _enc = http("https://www.federalregister.gov/api/v1/documents/" + m.group(1)
                                       + ".json?fields[]=pdf_url&fields[]=html_url", accept="application/json")
        try:
            j = json.loads(data) if s == 200 else {}
        except json.JSONDecodeError:
            j = {}
        if j.get("pdf_url"):  # the official edition on govinfo.gov
            txt, kind, _s, _d = get_text(j["pdf_url"])
            if good(txt):
                return txt, {"route": "official", "resolved_url": j["pdf_url"],
                             "via": "Federal Register API -> official edition on govinfo.gov", "kind": kind}
    m = re.search(r"laws\.e-gov\.go\.jp/(?:law/|document\?lawid=|api/\d/law_data/)([0-9A-Za-z]+)", link)
    if m:
        u = f"https://laws.e-gov.go.jp/api/2/law_data/{m.group(1)}?response_format=json"
        txt, kind, _s, _d = get_text(u, accept="application/json")
        if good(txt):
            return txt, {"route": "official", "resolved_url": f"https://laws.e-gov.go.jp/law/{m.group(1)}",
                         "via": "e-Gov law API (Japan)", "kind": kind}
    return None, None


# ---------- open-access copies of papers ----------

def openalex(path):
    s, _fu, _ct, data, _enc = http("https://api.openalex.org/" + path, accept="application/json", timeout=(15, 40))
    if s != 200:
        return None
    try:
        return json.loads(data)
    except json.JSONDecodeError:
        return None


def _t(s):
    return re.sub(r"[^\w]+", " ", str(s).lower()).strip()


def by_title(title):
    """The OpenAlex work with this exact title, or None."""
    q = re.sub(r"[^\w\s-]", " ", str(title))
    q = " ".join(q.split()[:25])
    if len(q.split()) < 4:
        return None
    r = openalex("works?filter=title.search:" + urllib.parse.quote(q) + "&per-page=5")
    for w in (r or {}).get("results", []):
        if fuzz.ratio(_t(w.get("title")), _t(title)) >= 93:
            return w
    return None


def try_open(link, title, is_paper):
    m = re.search(r"arxiv\.org/(?:abs|pdf)/([0-9]{4}\.[0-9]{4,5}(?:v\d+)?)", link)
    if m:
        u = "https://arxiv.org/pdf/" + m.group(1)
        txt, kind, _s, _d = get_text(u)
        if good(txt):
            return txt, {"route": "open", "resolved_url": u, "via": "arXiv", "kind": kind}, None
    w = None
    m = DOI.search(urllib.parse.unquote(link))
    doi = None
    if m:
        doi = m.group(1).rstrip(".,;)/").lower()
        doi = re.sub(r"/(pdf|full|abstract|epdf|html)$", "", doi)
    else:
        m = re.search(r"ssrn\.com/.*?(?:abstract_?id=|SSRN[_-]ID)(\d{5,8})", link, re.I)
        if m:
            doi = "10.2139/ssrn." + m.group(1)
    if doi:
        w = openalex("works/https://doi.org/" + doi)
    if not w and is_paper and title:
        w = by_title(title)
        if w and w.get("doi"):
            doi = w["doi"].replace("https://doi.org/", "")
    if not w:
        return None, None, ({"doi": doi} if doi else None)
    meta = {"doi": doi, "oa_status": (w.get("open_access") or {}).get("oa_status"),
            "year": w.get("publication_year"), "oa_title": w.get("title"),
            "venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name")}
    cands, pmc = [], None
    for loc in [w.get("best_oa_location")] + (w.get("locations") or []):
        if not loc or not loc.get("is_oa"):
            continue
        for u in (loc.get("pdf_url"), loc.get("landing_page_url")):
            if not u:
                continue
            pm = re.search(r"(PMC\d+)", u, re.I)
            if pm and ("ncbi.nlm.nih.gov" in u or "europepmc" in u):
                pmc = pm.group(1).upper()
            elif u not in cands and f0.norm(u) != f0.norm(link):
                cands.append(u)
    u = (w.get("open_access") or {}).get("oa_url")
    if u and u not in cands and f0.norm(u) != f0.norm(link) and "ncbi.nlm.nih.gov" not in u:
        cands.append(u)
    if pmc:  # PubMed Central's open-access full text, through NCBI's API
        u = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={pmc}&rettype=xml"
        txt, _k, _s, _d = get_text(u)
        if good(txt, 600) and "does not allow downloading of the full text" not in txt[:3000]:
            return txt, {"route": "open", "resolved_url": f"https://pmc.ncbi.nlm.nih.gov/articles/{pmc}/",
                         "via": "PubMed Central open-access copy", "kind": "xml", **meta}, meta
    for u in cands[:5]:
        txt, kind, _s, _d = get_text(u)
        if good(txt, 600):  # an open copy should be the article, not another abstract page
            return txt, {"route": "open", "resolved_url": u, "via": "open-access copy (OpenAlex)", "kind": kind,
                         **meta}, meta
    inv = w.get("abstract_inverted_index")
    if inv:
        pos = sorted((p, t) for t, ps in inv.items() for p in ps)
        meta["abstract"] = " ".join(t for _, t in pos)
    return None, None, meta


# ---------- archive copy ----------

def try_archive(link):
    """(text or None, info or None). info is returned whenever the Internet Archive holds a
    copy, with its address; the text is None if the copy could not be read from here."""
    q = "https://archive.org/wayback/available?url=" + urllib.parse.quote(link, safe="") + "&timestamp=20261201"
    s, _fu, _ct, data, _enc = http(q, accept="application/json", timeout=(15, 40))
    if s != 200:
        return None, None
    try:
        c = (json.loads(data).get("archived_snapshots") or {}).get("closest") or {}
    except json.JSONDecodeError:
        return None, None
    if not c.get("available") or str(c.get("status", "200"))[:1] != "2":
        return None, None
    ts = c["timestamp"]
    info = {"archive_url": f"https://web.archive.org/web/{ts}/{link}", "snapshot": ts,
            "archive_status": str(c.get("status", ""))}
    if not ARCHIVE_READABLE:
        return None, info
    txt, kind, _s, _d = get_text(f"https://web.archive.org/web/{ts}id_/{link}", timeout=(20, 90))
    if good(txt):
        return txt, {**info, "route": "archive", "resolved_url": info["archive_url"],
                     "via": f"Internet Archive copy of {ts[:4]}-{ts[4:6]}-{ts[6:8]}", "kind": kind}
    return None, info


# ---------- ISO catalogue records ----------

def load_iso(path):
    for l in open(path, encoding="utf8"):
        try:
            r = json.loads(l)
        except json.JSONDecodeError:
            continue
        ISO["by_id"][str(r.get("id"))] = r
        ref = str(r.get("reference") or "")
        ISO["by_ref"][re.sub(r":\d{4}.*$", "", ref).lower()].append(r)


def try_iso(link):
    if "iso.org" not in link or not ISO["by_id"]:
        return None, None
    u = urllib.parse.unquote(link)
    r = None
    m = re.search(r"/standard/(\d+)\.html|csnumber=(\d+)|iso:std:(\d+)", u)
    if m:
        r = ISO["by_id"].get(next(g for g in m.groups() if g))
    if not r:
        m = re.search(r"iso:std:(iso(?:-iec)?)(?::(ts|tr|pas|ieee))?:(\d+)(?::-(\d+))?", u, re.I)
        if m:
            ref = m.group(1).upper().replace("-", "/") + ("/" + m.group(2).upper() if m.group(2) else "") \
                + " " + m.group(3) + ("-" + m.group(4) if m.group(4) else "")
            c = ISO["by_ref"].get(ref.lower()) or []
            r = max(c, key=lambda x: str(x.get("publicationDate") or ""), default=None)
    if not r:
        return None, None
    scope = f0.strip_tags(str((r.get("scope") or {}).get("en") or ""))
    title = (r.get("title") or {}).get("en") or ""
    txt = ("[CATALOGUE RECORD ONLY, from ISO Open Data. The standard itself is sold by ISO and is not openly "
           "available.]\n"
           f"{r.get('reference')}  {title}\n"
           f"Published: {r.get('publicationDate') or 'not yet published'}; edition {r.get('edition')}; "
           f"committee {r.get('ownerCommittee')}; ISO stage code {r.get('currentStage')}; "
           f"replaced by: {r.get('replacedBy') or 'none'}\n\nScope:\n{scope or '(no scope text in the record)'}")
    return txt, {"route": "catalogue", "resolved_url": f"https://www.iso.org/standard/{r.get('id')}.html",
                 "via": "ISO Open Data catalogue record", "kind": "catalogue", "iso_reference": r.get("reference"),
                 "iso_title": title, "iso_stage": r.get("currentStage"), "iso_published": r.get("publicationDate")}


def repair(k, link, title, is_paper, out_dir):
    rec = {"key": k, "link": link, "tried": []}
    txt = info = meta = None
    for name in ("official", "open", "archive"):
        try:
            if name == "official":
                txt, info = try_official(link, title)
            elif name == "open":
                txt, info, meta = try_open(link, title, is_paper)
            else:
                txt, info = try_archive(link)
        except Exception as e:  # noqa: BLE001
            rec.setdefault("errors", []).append(f"{name}: {type(e).__name__}: {str(e)[:120]}")
            txt = info = None
        rec["tried"].append(name)
        if name == "archive" and info:  # a copy exists, whether or not it could be read here
            rec.update({k2: info[k2] for k2 in ("archive_url", "snapshot", "archive_status")})
        if txt:
            break
    if meta:
        rec["openalex"] = {k2: v for k2, v in meta.items() if k2 != "abstract"}
    if not txt and meta and meta.get("abstract") and len(meta["abstract"].split()) >= 60:
        txt = (f"[ABSTRACT ONLY, from OpenAlex; the full text is not openly available]\n"
               f"{meta.get('oa_title') or ''}\n{meta.get('venue') or ''} {meta.get('year') or ''}\n\n"
               + meta["abstract"])
        info = {"route": "abstract", "resolved_url": "https://doi.org/" + meta["doi"] if meta.get("doi") else link,
                "via": "abstract from OpenAlex", "kind": "abstract"}
    if not txt:
        txt, info = try_iso(link)
        rec["tried"].append("catalogue")
    if txt:
        rec.update(info)
        rec["text_words"] = len(txt.split()); rec["text_chars"] = len(txt)
        with gzip.open(os.path.join(out_dir, "texts", k + ".txt.gz"), "wt", encoding="utf8") as f:
            f.write(txt)
    else:
        rec["route"] = "archive_unread" if rec.get("archive_url") else "none"
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys"); ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--iso-open-data", help="ISO Open Data file iso_deliverables_metadata.jsonl")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "texts"), exist_ok=True)
    global ARCHIVE_READABLE
    ARCHIVE_READABLE = http("https://web.archive.org/web/2id_/https://example.com/", timeout=(10, 20))[0] == 200
    print("Internet Archive copies can be read from here:", ARCHIVE_READABLE, flush=True)
    if a.iso_open_data:
        load_iso(a.iso_open_data)
        print(f"ISO Open Data: {len(ISO['by_id'])} records", flush=True)
    K = pd.read_csv(a.keys)
    log = os.path.join(a.out, "repair.jsonl")
    done = set()
    if os.path.exists(log):
        for l in open(log):
            try:
                done.add(json.loads(l)["key"])
            except (json.JSONDecodeError, KeyError):
                continue
    todo = [r for r in K.itertuples() if r.key not in done]
    if a.limit:
        todo = todo[:a.limit]
    print(f"{len(K)} sources, {len(done)} done, {len(todo)} to repair", flush=True)
    n = 0
    lock = threading.Lock()
    with open(log, "a") as out, ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(repair, r.key, str(r.link), "" if pd.isna(r.title) else str(r.title),
                          str(getattr(r, "type", "")) == "Research paper", a.out) for r in todo]
        for fu in as_completed(futs):
            rec = fu.result()
            with lock:
                out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
                n += 1
                if n % 200 == 0:
                    print(f"{n}/{len(todo)} tried", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
