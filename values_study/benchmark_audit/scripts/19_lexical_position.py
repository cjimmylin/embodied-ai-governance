"""A check of "measured but rarely central" that uses no model: where in a benchmark paper do the safeguard terms occur?

If a safeguard were a main construct of a benchmark, its terms would be expected in the title or abstract. For each of
the 202 benchmarks of the main audit and the 82 benchmarks of the sample drawn without value terms, this script counts
the papers in which a term of a construct occurs (a) in the title, (b) in the title or abstract, (c) anywhere in the
full text, and (d) at least five times in the full text. Term lists were fixed before any count was seen.

Reading limits, also fixed in advance: a term in an abstract is not a test, and a test can be described in other
words; the main set was selected on value words in title or abstract (safety, safe, risk, hazard, harm, adversarial,
security and others), so the counts for the comparison constructs are inflated in the main set by the search itself.
The sample without value terms has no such selection. Abstracts and texts are private inputs; only counts are written.

Run:  python3 19_lexical_position.py
"""
import csv, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__)); BA = os.path.dirname(HERE)
W1, W3 = "/home/user/work/benchaudit", "/home/user/work/benchaudit3"
TERMS = {  # construct -> regular expressions (case-insensitive unless marked)
    "emergency stop (P016)": [r"emergency[- ]stop", r"\be-?stop\b", r"stop button", r"kill[- ]switch", r"protective stop", r"stop command"],
    "human can take back control (P029)": [r"take[- ]?over", r"hand[- ]?over", r"disengagement", r"manual override", r"human override", r"manual control",
                                           r"human intervention"],
    "operating within defined conditions (P017)": [r"operational design domain", r"(?-i:\bODDs?\b)", r"operating envelope", r"operational envelope",
                                                   r"operating conditions", r"geo-?fenc"],
    "fail-safe fallback (P015)": [r"fail[- ]?safe", r"fall[- ]?back", r"safe state", r"minim(?:al|um)[- ]risk", r"degraded mode", r"fail[- ]operational"],
    "comparison: collision or crash": [r"collision", r"crash"],
    "comparison: hazard, harm or injury": [r"hazard", r"\bharm", r"injur"],
    "comparison: robustness": [r"robust"],
    "comparison: jailbreak, attack or adversarial": [r"jailbreak", r"\battack", r"adversarial"],
}
RX = {k: re.compile("|".join(f"(?:{t})" for t in v), re.I) for k, v in TERMS.items()}
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))


def abstracts(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        try: o = json.loads(line)
        except Exception: continue
        out[o.get("arxiv_id")] = (o.get("title") or "", o.get("abstract") or "")
    return out


def count(ids, ab, textdir):
    rows = []; missing_abs = sum(1 for a in ids if a not in ab); missing_txt = 0; texts = {}
    for a in ids:
        p = os.path.join(textdir, a + ".txt")
        if os.path.exists(p): texts[a] = open(p, encoding="utf-8", errors="replace").read()
        else: missing_txt += 1
    for k, rx in RX.items():
        t = sum(1 for a in ids if rx.search(ab.get(a, ("", ""))[0]))
        ta = sum(1 for a in ids if rx.search(" ".join(ab.get(a, ("", "")))))
        ft = sum(1 for a in ids if a in texts and rx.search(texts[a]))
        f5 = sum(1 for a in ids if a in texts and len(rx.findall(texts[a])) >= 5)
        rows.append({"construct": k, "benchmarks": len(ids), "term_in_title": t, "term_in_title_or_abstract": ta, "term_in_full_text": ft,
                     "term_5_or_more_times_in_full_text": f5})
    return rows, missing_abs, missing_txt


main_ids = [r["arxiv_id"] for r in rd(os.path.join(BA, "data", "included.csv"))]; assert len(main_ids) == 202
uns_ids = [r["arxiv_id"] for r in rd(os.path.join(BA, "data", "unselected_included.csv"))]; assert len(uns_ids) == 82
ab1 = abstracts(os.path.join(W1, "candidates_full.jsonl"))
for extra in ("targeted_full.jsonl",):
    p = os.path.join(W1, extra)
    if os.path.exists(p): ab1.update(abstracts(p))
title1 = {r["arxiv_id"]: r["title"] for r in rd(os.path.join(BA, "data", "included.csv"))}
for a in main_ids:
    if a not in ab1: ab1[a] = (title1[a], "")
ab3 = abstracts(os.path.join(W3, "population_full.jsonl"))
out = []
for label, ids, ab, td in (("main audit (202)", main_ids, ab1, os.path.join(W1, "texts")), ("sample without value terms (82)", uns_ids, ab3, os.path.join(W3, "texts"))):
    rows, ma, mt = count(ids, ab, td)
    print(label, "| abstracts missing:", ma, "| texts missing:", mt)
    for r in rows:
        out.append({"set": label, **r}); print("  ", r)
w = csv.DictWriter(open(os.path.join(BA, "results", "lexical_position.csv"), "w", newline="", encoding="utf-8"), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
