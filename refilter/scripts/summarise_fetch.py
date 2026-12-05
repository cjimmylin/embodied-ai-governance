"""Sort the fetched links into what came back, and give a first, rule-based
estimate of which pages hold a full document. The model check (does the page
match the listed document, and is it the full text) comes after this.

Usage: python3 -I summarise_fetch.py <All_Collected.xlsx> <fetch_dir>
Writes <fetch_dir>/link_status.csv and prints the counts as Markdown.
"""
import json, re, sys, gzip, os
from collections import Counter

import pandas as pd

CHALLENGE = re.compile(
    r"just a moment|enable javascript|checking your browser|verify you are (a )?human|"
    r"captcha|access denied|request unsuccessful|are you a robot|attention required|"
    r"please wait while we verify|incapsula|cloudflare ray id|bot protection", re.I)
PAPER_HOSTS = re.compile(r"(^|\.)(doi\.org|sciencedirect\.com|springer\.com|wiley\.com|"
                         r"tandfonline\.com|ieee\.org|acm\.org|sagepub\.com|mdpi\.com|"
                         r"researchgate\.net|jstor\.org|frontiersin\.org|nature\.com|"
                         r"elsevier\.com|oup\.com|cambridge\.org|ssrn\.com|emerald\.com)$")

def norm(u):
    return re.sub(r"^https?://(www\.)?", "", str(u).strip().lower()).rstrip("/")

def words(s):
    return set(w for w in re.findall(r"\w{4,}", str(s).lower()))

def classify(r, text_head):
    st, w = r.get("status"), r.get("text_words") or 0
    if st is None:
        e = r.get("error", "")
        if "NameResolution" in e or "getaddrinfo" in e or "Failed to resolve" in e:
            return "dead: domain gone"
        if "Timeout" in e:
            return "no answer (timeout)"
        if "SSL" in e:
            return "no answer (security certificate error)"
        return "no answer (connection error)"
    if st in (404, 410):
        return "dead: page not found (404/410)"
    if st in (401, 403, 429, 202, 418) or (st < 400 and w < 300 and CHALLENGE.search(text_head or "")):
        return "blocked: site refuses automated readers"
    if st >= 500:
        return "site error (5xx)"
    if st >= 400:
        return f"other error ({st})"
    if w == 0:
        return "opened: no readable text"
    return "opened: readable text"

def fulltext_guess(r):
    """Rule-of-thumb only; the model makes the real call."""
    w = r.get("text_words") or 0
    if r.get("kind") == "pdf":
        return "likely full" if w >= 800 else ("short PDF" if w >= 150 else "near empty")
    return "likely full" if w >= 1500 else ("medium page" if w >= 300 else "short page")

def main():
    xlsx, d = sys.argv[1], sys.argv[2]
    recs = {}
    with open(os.path.join(d, "fetch.jsonl")) as f:
        for l in f:
            r = json.loads(l); recs[r["key"]] = r
    links = pd.read_csv(os.path.join(d, "links.csv"))
    rows = []
    for _, L in links.iterrows():
        r = recs.get(L.key)
        if r is None:
            continue
        head = ""
        p = os.path.join(d, "texts", L.key + ".txt.gz")
        if os.path.exists(p):
            with gzip.open(p, "rt", encoding="utf8") as g:
                head = g.read(3000)
        outcome = classify(r, head)
        host = re.sub(r"^www\.", "", (re.match(r"https?://([^/]+)", str(r.get("final_url") or L.link)) or [None, ""])[1].lower())
        rows.append({
            "key": L.key, "link": L.link, "n_rows": L.n_rows, "rows": L.rows,
            "status": r.get("status"), "final_url": r.get("final_url"), "kind": r.get("kind"),
            "text_words": r.get("text_words") or 0, "page_title": r.get("title", ""),
            "outcome": outcome, "group": outcome.split(":")[0].split(" (")[0],
            "paper_site": bool(PAPER_HOSTS.search(host)),
            "fulltext_guess": fulltext_guess(r) if outcome == "opened: readable text" else "",
        })
    S = pd.DataFrame(rows)

    df = pd.read_excel(xlsx, "All collected")
    df["norm"] = df.Link.map(norm)
    first = df.drop_duplicates("norm").set_index("norm")
    S["norm"] = S.link.map(norm)
    for c in ["Stage", "Region", "Found by", "Title", "Type"]:
        S[c] = S.norm.map(first[c])
    # how well the page's text echoes the listed title (rule of thumb only)
    def overlap(row):
        t = words(row.Title)
        if not t or row.outcome != "opened: readable text":
            return None
        p = os.path.join(d, "texts", row.key + ".txt.gz")
        with gzip.open(p, "rt", encoding="utf8") as g:
            body = words(row.page_title) | words(g.read(20000))
        return round(len(t & body) / len(t), 2)
    S["title_overlap"] = S.apply(overlap, axis=1)
    S.drop(columns="norm").to_csv(os.path.join(d, "link_status.csv"), index=False)

    n = len(S)
    print(f"# Link check: {n:,} distinct links fetched\n")
    print("| What came back | Links | Share |\n|---|---|---|")
    for k, v in S.outcome.value_counts().items():
        print(f"| {k} | {v:,} | {v/n:.0%} |")
    op = S[S.outcome == "opened: readable text"]
    print(f"\n## The {len(op):,} that opened with readable text\n")
    print("| First guess at full text | Links |\n|---|---|")
    for k, v in op.fulltext_guess.value_counts().items():
        print(f"| {k} | {v:,} |")
    ov = op.title_overlap.dropna()
    print(f"\nListed title's words found on the page: median {ov.median():.0%}; "
          f"at least half of them in {(ov >= .5).sum():,} of {len(ov):,}.")
    print("\n## By the team's stage\n")
    t = pd.crosstab(S.Stage, S.group, margins=True, margins_name="All")
    print(t.to_markdown())
    print("\n## Blocked or failed links on research-paper sites\n")
    bad = S[S.group != "opened"]
    print(f"{bad.paper_site.sum():,} of the {len(bad):,} links that did not open are on publisher or DOI sites.")

if __name__ == "__main__":
    main()
