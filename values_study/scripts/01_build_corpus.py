"""Assemble the corpus table for the values study: every source that passes either
set of Jev filters (the router's or Jev 1.14's), with set membership, the team's
listing metadata, both models' labels, and where its text is.

Usage: python3 -I 01_build_corpus.py <jev_tables_dir> <fetch_dir> <drive_dir> <out_dir>

  jev_tables_dir  the exported result tables (router/, jev114/, common/)
  fetch_dir       output of refilter/scripts/fetch_links.py (fetch.jsonl, texts/)
  drive_dir       the team's unzipped raw-data archives (core/, michelle/)
  out_dir         receives corpus.csv, saved/<key>.txt.gz and build_report.md

Text for a source is the re-fetched page when it has at least MIN_WORDS words and
at least half the words seen when the filters ran; otherwise the team's saved
copy when there is one; otherwise the shorter re-fetch. Link-level data: keep the
outputs out of the public repository.
"""
import glob, gzip, hashlib, json, os, re, sys
from collections import Counter

import pandas as pd

MIN_WORDS = 150

def norm(u):
    return re.sub(r"^https?://(www\.)?", "", str(u).strip().lower()).rstrip("/")

def key(u):
    return hashlib.sha1(norm(u).encode()).hexdigest()[:16]

def read(p):
    with open(p, encoding="utf8", errors="replace") as f:
        return f.read()

def jl(p):
    out = {}
    if os.path.exists(p):
        with open(p) as f:
            for l in f:
                if l.strip():
                    d = json.loads(l); out[d["key"]] = d
    return out

def saved_index(drive):
    """norm url -> (words, text, source); the longest saved text per link (as match_saved_texts.py)."""
    idx = {}
    def add(url, txt, source):
        if not isinstance(url, str) or not isinstance(txt, str) or not txt.strip():
            return
        n, w = norm(url), len(txt.split())
        if n not in idx or w > idx[n][0]:
            idx[n] = (w, txt, source)
    for f in glob.glob(f"{drive}/core/**/_rubric_passed/**/prefiltered.csv", recursive=True) + \
             glob.glob(f"{drive}/michelle/**/04_runs/runs/*/prefiltered.csv", recursive=True):
        p = pd.read_csv(f, low_memory=False)
        tdir = os.path.join(os.path.dirname(f), "text")
        src = "sitemap run" if "/michelle/" in f else "rubric-passed run"
        for u, c in zip(p.url, p.cand_id):
            t = os.path.join(tdir, f"{c}.txt")
            if os.path.exists(t):
                add(u, read(t), src)
    for f in glob.glob(f"{drive}/michelle/**/claude_read_all/pages.csv", recursive=True):
        p = pd.read_csv(f)
        tdir = os.path.join(os.path.dirname(f), "text")
        for u, c in zip(p.url, p.read_no):
            t = os.path.join(tdir, f"{c}.txt")
            if os.path.exists(t):
                add(u, read(t), "earlier read")
    for f in glob.glob(f"{drive}/michelle/**/rubric_runs/*/crawl/results.json", recursive=True):
        for r in json.load(open(f)):
            add(r.get("url"), r.get("text_excerpt"), "rubric crawl (first 20,000 chars)")
            if r.get("final_url"):
                add(r["final_url"], r.get("text_excerpt"), "rubric crawl (first 20,000 chars)")
    return idx

def main():
    T, F, drive, out = sys.argv[1:5]
    os.makedirs(os.path.join(out, "saved"), exist_ok=True)
    rows = {}
    for name, path in (("router", f"{T}/router/sources_8981_v2.json"), ("jev114", f"{T}/jev114/sources_jev114_filters.json")):
        for r in json.load(open(path))["rows"]:
            k = key(r["link"])
            d = rows.setdefault(k, {"key": k})
            for c in ("link", "title", "country", "region", "stage", "found_by", "team_tier", "dataset_id", "rubric", "row", "rows_with_link"):
                if d.get(c) is None:
                    d[c] = r.get(c)
            d[f"in_{name}_set"] = True
            d[f"{name}_text_basis"] = r.get("text_basis")
            d[f"{name}_words"] = r.get("words")
            if r.get("language"):
                d["language_then"] = r["language"]
    # both models' answers for every source, from whichever export holds them
    def ans(*paths):
        m = {}
        for p in paths:
            for k, d in jl(p).items():
                m.setdefault(k, d)
        return m
    R_cls = ans(f"{T}/router/classify.jsonl", f"{T}/jev114/classify_router.jsonl")
    R_phy = ans(f"{T}/router/physical.jsonl", f"{T}/jev114/physical_router.jsonl")
    J_cls = ans(f"{T}/jev114/classify_jev114.jsonl", f"{T}/router/jev114_governance_ai.jsonl")
    J_phy = ans(f"{T}/jev114/physical_jev114.jsonl", f"{T}/router/jev114_physical_ai.jsonl")
    then = jl(f"{T}/common/fetch.jsonl")
    now = jl(f"{F}/fetch.jsonl")
    sv_keys = set(jl(f"{T}/router/saved_fetch.jsonl")) | set(jl(f"{T}/jev114/saved_fetch.jsonl"))
    idx = saved_index(drive)
    print(f"saved texts indexed: {len(idx):,}", file=sys.stderr)

    for k, d in rows.items():
        d["in_router_set"] = bool(d.get("in_router_set")); d["in_jev114_set"] = bool(d.get("in_jev114_set"))
        for pre, C, P in (("router", R_cls, R_phy), ("jev114", J_cls, J_phy)):
            a = (C.get(k) or {}).get("answer") or {}
            d[f"{pre}_governance"] = a.get("governance_document"); d[f"{pre}_gov_kind"] = a.get("governance_kind")
            d[f"{pre}_about_ai"] = a.get("about_ai")
            a = (P.get(k) or {}).get("answer") or {}
            d[f"{pre}_physical_relevance"] = a.get("physical_ai_relevance"); d[f"{pre}_physical_type"] = a.get("main_type")
            d[f"{pre}_embodiment"] = a.get("embodiment")
        pr = ((J_cls.get(k) or {}).get("probabilities") or {})
        d["jev114_p_governance"] = (pr.get("governance_document") or {}).get("yes")
        pr = ((J_phy.get(k) or {}).get("probabilities") or {}).get("physical_ai_relevance") or {}
        d["jev114_p_physical_central_or_relevant"] = (pr.get("central", 0) + pr.get("relevant", 0)) if pr else None
        w_then = (then.get(k) or {}).get("text_words") or 0
        n = now.get(k) or {}
        w_now = n.get("text_words") or 0 if os.path.exists(f"{F}/texts/{k}.txt.gz") else 0
        hit = idx.get(norm(d["link"])) or (idx.get(norm(n["final_url"])) if isinstance(n.get("final_url"), str) else None)
        w_saved = hit[0] if hit else 0
        used_saved_then = k in sv_keys
        d.update(words_then=w_then, words_now=w_now, words_saved=w_saved, filters_used_saved_copy=used_saved_then,
                 fetched_now=k in now, status_now=n.get("status"), kind_now=n.get("kind"))
        ok_now = w_now >= MIN_WORDS and (w_then == 0 or w_now >= 0.5 * w_then)
        if used_saved_then and w_saved:   # the filters judged the saved copy, so read the same text
            src = "saved"
        elif ok_now:
            src = "refetch"
        elif w_saved >= max(w_now, 1):
            src = "saved"
        elif w_now:
            src = "refetch_short"
        else:
            src = "missing"
        d["text_source"] = src
        if src == "saved":
            p = os.path.join(out, "saved", k + ".txt.gz")
            with gzip.open(p, "wt", encoding="utf8") as g:
                g.write(hit[1])
            d["text_path"] = p; d["text_words"] = w_saved; d["saved_in"] = hit[2]
        elif src.startswith("refetch"):
            d["text_path"] = f"{F}/texts/{k}.txt.gz"; d["text_words"] = w_now
        else:
            d["text_path"] = ""; d["text_words"] = 0
    C = pd.DataFrame(rows.values())
    C["set"] = ["both" if a and b else ("router_only" if a else "jev114_only") for a, b in zip(C.in_router_set, C.in_jev114_set)]
    C.to_csv(os.path.join(out, "corpus.csv"), index=False)

    L = [f"# Corpus build\n", f"Sources passing either set of filters: {len(C):,}\n",
         "| Set | Sources |\n|---|---|"] + [f"| {k} | {v:,} |" for k, v in C.set.value_counts().items()]
    L += ["\n| Text used | Sources |\n|---|---|"] + [f"| {k} | {v:,} |" for k, v in C.text_source.value_counts().items()]
    L += [f"\nNot yet re-fetched: {(~C.fetched_now).sum():,}",
          f"Median words of text used: {int(C.text_words[C.text_words > 0].median()):,}",
          "\n| Router: physical AI relevance | Sources |\n|---|---|"] + [f"| {k} | {v:,} |" for k, v in C.router_physical_relevance.value_counts(dropna=False).items()]
    L += ["\n| Jev 1.14: physical AI relevance | Sources |\n|---|---|"] + [f"| {k} | {v:,} |" for k, v in C.jev114_physical_relevance.value_counts(dropna=False).items()]
    open(os.path.join(out, "build_report.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

if __name__ == "__main__":
    main()
