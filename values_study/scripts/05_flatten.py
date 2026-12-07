#!/usr/bin/env python3
"""Turn the first-pass readings into tables and check every quote against the source text.

Usage: python3 -I 05_flatten.py <out_dir> <corpus.csv>:<annotation_dir> [<corpus.csv>:<annotation_dir> ...]

Writes to <out_dir>:
  docs.csv         one row per source read: listing metadata, the reading's source-level fields
                   (lists joined with "|"), counts of principles, share of quotes found verbatim
  principles.csv   one row per extracted principle (pid = <key>_<n>), with quote_ok
  tensions.csv, gaps.csv, instruments.csv
  flatten_report.md   counts for the methods section
A source that appears in two corpus tables (a supplementary document already in the main corpus) is kept
once, with the first table's reading, and marked in also_in_set.
A quote counts as found when each of its parts (split at "...") appears in the source text after
both are lower-cased, Unicode-normalised, stripped of quotation marks and markup, and have their
whitespace collapsed. Outputs hold link-level data: keep them out of the public repository.
"""
import csv, glob, gzip, json, os, re, sys, unicodedata
from collections import Counter

import pandas as pd

LISTS = ["jurisdictions", "physical_ai_types", "sectors", "robot_framing", "normative_foundations", "harms_addressed",
         "protected_groups", "governance_tools", "participation"]
SCALARS = ["page_quality", "language", "title_en", "summary_en", "about_ai", "issuer_type", "author_discipline",
           "jurisdiction_level", "document_form", "is_governance_document", "legal_force", "date_issued",
           "physical_ai_relevance", "ai_scope", "stance"]
KEEP = ["key", "link", "set", "title", "country", "region", "stage", "found_by", "team_tier", "in_router_set", "in_jev114_set",
        "router_governance", "router_about_ai", "router_physical_relevance", "router_physical_type",
        "jev114_governance", "jev114_about_ai", "jev114_physical_relevance", "jev114_physical_type",
        "text_source", "text_words", "group", "subgroup", "issuer", "issuer_country_or_region", "year", "doc_kind"]

def nq(s):
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)          # markdown links
    s = re.sub(r"[‘’“”«»\"'`*_#>|]", "", s)
    s = re.sub(r"-\s*\n\s*", "", s)                          # words hyphenated across lines
    return re.sub(r"\s+", " ", s).strip()

def quote_ok(q, text):
    parts = [p.strip(" .,;:") for p in re.split(r"\.\.\.|…|\[\.\.\.\]", nq(q))]
    parts = [p for p in parts if len(p) >= 8]
    return bool(parts) and all(p in text for p in parts)

def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    docs, prin, tens, gaps, inst = [], [], [], [], []
    seen = {}   # a source listed in two corpus tables is read once: the first table's reading is kept
    for pair in sys.argv[2:]:
        corpus, adir = pair.split(":")
        C = {r["key"]: r for r in csv.DictReader(open(corpus, encoding="utf8"))}
        for p in sorted(glob.glob(os.path.join(adir, "*.json"))):
            j = json.load(open(p)); k = j["key"]; a = j["annotation"]; c = C.get(k)
            if c is None: continue
            if k in seen:   # also in a later table (the supplement): keep that table's descriptive columns
                for x in ("group", "subgroup", "issuer", "issuer_country_or_region", "year", "doc_kind"):
                    if c.get(x): seen[k][x] = c[x]
                seen[k]["also_in_set"] = c.get("set", "")
                continue
            try:
                with gzip.open(c["text_path"], "rt", encoding="utf8", errors="replace") as f: text = nq(f.read())
            except Exception: text = ""
            d = {x: c.get(x, "") for x in KEEP}
            d.update({x: a.get(x) for x in SCALARS})
            d.update({x: "|".join(a.get(x) or []) for x in LISTS})
            d["issuer_names"] = " | ".join(i.get("name", "") for i in a.get("issuers") or [])
            d["issuer_countries"] = "|".join(dict.fromkeys(i.get("country", "").upper() for i in a.get("issuers") or [] if i.get("country")))
            d["model"] = j.get("model"); d["prompt_hash"] = j.get("prompt_hash"); d["excerpt_is_truncated"] = j.get("excerpt_is_truncated")
            ps = a.get("principles") or []; okn = 0
            for n, x in enumerate(ps):
                ok = quote_ok(x.get("quote", ""), text) if text else None
                okn += bool(ok)
                prin.append({"pid": f"{k}_{n}", "key": k, "n": n, **{f: x.get(f) for f in
                             ("label", "statement", "quote", "salience", "mode", "kind", "physical_specific", "duty_bearer")}, "quote_ok": ok})
            d["n_principles"] = len(ps); d["n_core"] = sum(x.get("salience") == "core" for x in ps)
            d["n_physical_specific"] = sum(bool(x.get("physical_specific")) for x in ps); d["n_quotes_ok"] = okn
            d["also_in_set"] = ""; seen[k] = d
            docs.append(d)
            for t in a.get("tensions") or []: tens.append({"key": k, **t})
            for g in a.get("gaps_named") or []: gaps.append({"key": k, "gap": g})
            for i in a.get("instruments_cited") or []: inst.append({"key": k, "instrument": i})
    D = pd.DataFrame(docs); P = pd.DataFrame(prin)
    D.to_csv(os.path.join(out, "docs.csv"), index=False); P.to_csv(os.path.join(out, "principles.csv"), index=False)
    pd.DataFrame(tens).to_csv(os.path.join(out, "tensions.csv"), index=False)
    pd.DataFrame(gaps).to_csv(os.path.join(out, "gaps.csv"), index=False)
    pd.DataFrame(inst).to_csv(os.path.join(out, "instruments.csv"), index=False)
    L = ["# First-pass readings, flattened\n", f"Sources read: {len(D):,}", f"Sources with at least one principle: {(D.n_principles > 0).sum():,}",
         f"Principles extracted: {len(P):,} (mean {len(P) / max(len(D), 1):.2f} per source; {P.quote_ok.mean():.1%} of quotes found verbatim)",
         "\n| Set | Sources | With principles | Principles |\n|---|---|---|---|"]
    for s, g in D.groupby("set"):
        L.append(f"| {s} | {len(g):,} | {(g.n_principles > 0).sum():,} | {int(g.n_principles.sum()):,} |")
    for f in ("page_quality", "about_ai", "physical_ai_relevance", "issuer_type", "document_form"):
        L += [f"\n| {f} | Sources |\n|---|---|"] + [f"| {k} | {v:,} |" for k, v in Counter(D[f]).most_common()]
    open(os.path.join(out, "flatten_report.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[:12]))

if __name__ == "__main__":
    main()
