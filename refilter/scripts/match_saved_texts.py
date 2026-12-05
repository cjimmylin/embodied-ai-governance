"""For links that did not open on re-fetch, look for text the team already saved.

Searches the team's raw-data archives (unzipped `core/` and `michelle/`, as in
notes/cei_dataset_2026-11-21_guide.md) for a saved text of each link:
  - core:     06_results/_rubric_passed/[_new_2026-11-14/]<region>/prefiltered.csv
              (url, cand_id, retrieved_via) and text/<cand_id>.txt beside it
  - michelle: 04_runs/runs/*/prefiltered.csv + text/<cand_id>.txt,
              04_runs/audits/*/claude_read_all/pages.csv + text/<read_no>.txt,
              rubric_runs/*/crawl/results.json (text_excerpt, up to 20,000 characters)
Matches on the normalised link, and also on the final address after redirects.
Keeps the longest saved text per link.

Usage: python3 -I match_saved_texts.py <drive_dir> <fetch_dir> <jev_link_results.xlsx>
Writes <fetch_dir>/saved/<key>.txt.gz, <fetch_dir>/saved_fetch.jsonl (records in the
fetch.jsonl format, for jev_check.py) and <fetch_dir>/saved_matches.csv.
"""
import glob, gzip, hashlib, json, os, re, sys
from collections import Counter

import pandas as pd

def norm(u):
    return re.sub(r"^https?://(www\.)?", "", str(u).strip().lower()).rstrip("/")

def key(u):
    return hashlib.sha1(norm(u).encode()).hexdigest()[:16]

def read(p):
    with open(p, encoding="utf8", errors="replace") as f:
        return f.read()

def main():
    drive, d, xlsx = sys.argv[1], sys.argv[2], sys.argv[3]
    idx = {}  # norm url -> (words, text, source, retrieved_via)

    def add(url, txt, source, via):
        if not isinstance(url, str) or not txt or not txt.strip():
            return
        n, w = norm(url), len(txt.split())
        if n not in idx or w > idx[n][0]:
            idx[n] = (w, txt, source, via or "")

    for f in glob.glob(f"{drive}/core/**/_rubric_passed/**/prefiltered.csv", recursive=True) + \
             glob.glob(f"{drive}/michelle/**/04_runs/runs/*/prefiltered.csv", recursive=True):
        p = pd.read_csv(f, low_memory=False)
        tdir = os.path.join(os.path.dirname(f), "text")
        src = "michelle sitemap run" if "/michelle/" in f else "core rubric-passed run"
        for _, r in p.iterrows():
            t = os.path.join(tdir, f"{r.cand_id}.txt")
            if os.path.exists(t):
                add(r.url, read(t), src, r.get("retrieved_via"))
    for f in glob.glob(f"{drive}/michelle/**/claude_read_all/pages.csv", recursive=True):
        p = pd.read_csv(f)
        tdir = os.path.join(os.path.dirname(f), "text")
        for _, r in p.iterrows():
            t = os.path.join(tdir, f"{r.read_no}.txt")
            if os.path.exists(t):
                add(r.url, read(t), "michelle Claude read", "")
    for f in glob.glob(f"{drive}/michelle/**/rubric_runs/*/crawl/results.json", recursive=True):
        for r in json.load(open(f)):
            add(r.get("url"), r.get("text_excerpt"), "michelle rubric crawl (first 20,000 chars)",
                r.get("fetch_method"))
            if r.get("final_url"):
                add(r["final_url"], r.get("text_excerpt"), "michelle rubric crawl (first 20,000 chars)",
                    r.get("fetch_method"))
    print(f"saved texts indexed: {len(idx):,} distinct links", file=sys.stderr)

    R = pd.read_excel(xlsx)
    blocked = R["Jev page kind"].eq("error_or_blocked")
    unopened = R["Fetch result"].ne("opened: readable text")
    R["group"] = ["did not open" if u else ("opened, but a block or error page" if b else "")
                  for u, b in zip(unopened, blocked)]
    T = R[R.group != ""].copy()
    os.makedirs(os.path.join(d, "saved"), exist_ok=True)
    rows, recs = [], []
    for _, r in T.iterrows():
        hit = idx.get(norm(r.Link)) or (idx.get(norm(r["Final address"]))
                                       if isinstance(r["Final address"], str) else None)
        rows.append({"Link": r.Link, "group": r.group, "Fetch result": r["Fetch result"],
                     "Team stage": r["Team stage"], "saved text": bool(hit),
                     "saved words": hit[0] if hit else 0, "saved in": hit[2] if hit else "",
                     "retrieved via": hit[3] if hit else ""})
        if hit:
            k = key(r.Link)
            with gzip.open(os.path.join(d, "saved", k + ".txt.gz"), "wt", encoding="utf8") as g:
                g.write(hit[1])
            recs.append({"key": k, "link": r.Link, "status": 200, "final_url": r.Link,
                         "kind": "saved text", "title": "", "text_words": hit[0],
                         "saved_in": hit[2], "retrieved_via": hit[3]})
    M = pd.DataFrame(rows)
    M.to_csv(os.path.join(d, "saved_matches.csv"), index=False)
    with open(os.path.join(d, "saved_fetch.jsonl"), "w") as f:
        for x in recs:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")

    print("| Group | Links | With a saved text | Saved text of 300+ words |\n|---|---|---|---|")
    for g, s in M.groupby("group"):
        print(f"| {g} | {len(s):,} | {s['saved text'].sum():,} | {(s['saved words'] >= 300).sum():,} |")
    h = M[M["saved text"]]
    print("\nWhere the saved texts came from:", dict(Counter(h["saved in"])))
    print("How the team retrieved them:", dict(Counter(h["retrieved via"].replace("", "(not recorded)"))))
    print("\nBy the team's stage:")
    print(pd.crosstab(M["Team stage"], M["saved text"]).to_markdown())

if __name__ == "__main__":
    main()
