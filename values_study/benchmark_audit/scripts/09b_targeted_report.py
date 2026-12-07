#!/usr/bin/env python3
"""Sensitivity analysis F1, report: what the targeted second search (09_targeted_search.py) adds.

Reads data/targeted_candidates.csv, data/targeted_included.csv, data/targeted_codes.csv, /home/user/work/benchaudit2/
harvest_log.json and the main audit's files (unchanged). Writes
  results/targeted_search_counts.csv        counts at each step
  results/targeted_search_by_principle.csv  the 14 principles: new benchmarks measuring each, per rule, with ids, names, quotes
  results/targeted_search_headline.csv      headline figures, main 202 vs 202 + new (sensitivity)
  results/targeted_search_families.csv      families: new benchmarks and codes against the main 202
  results/targeted_search_tags.csv          domain / system type / setting of the new benchmarks
Rules: sonnet; haiku; both = Sonnet and Haiku; any = Sonnet or Haiku (+ Opus on its random 60 of the main set; the new
benchmarks have no third coder).
Usage: python3 09b_targeted_report.py
"""
import json, os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); VS = os.path.dirname(ROOT)
DATA = os.path.join(ROOT, "data"); RES = os.path.join(ROOT, "results"); WORK2 = "/home/user/work/benchaudit2"
CB = json.load(open(os.path.join(VS, "codebook_unified.json")))
NAME = {p["id"]: p["name"] for p in CB["principles"]}; FAM = {p["id"]: p["family"] for p in CB["principles"]}
FNAME = {f["id"]: f["name"] for f in CB["families"]}
P14 = ["P073", "P041", "P074", "P088", "P048", "P027", "P099", "P077", "P001", "P029", "P016", "P026", "P068", "P071"]
test = pd.read_csv(os.path.join(DATA, "principle_testability.csv")); STRICT = set(test[test.STRICT].principle)

log = json.load(open(os.path.join(WORK2, "harvest_log.json")))
tc = pd.read_csv(os.path.join(DATA, "targeted_candidates.csv"), dtype=str).fillna("")
ti = pd.read_csv(os.path.join(DATA, "targeted_included.csv"), dtype=str).fillna("")
tcodes = pd.read_csv(os.path.join(DATA, "targeted_codes.csv"), dtype={"arxiv_id": str}) if len(ti) else pd.DataFrame(
    columns=["arxiv_id", "coder", "principle", "level", "evidence_quote", "benchmark_name", "what_tests_it", "quote_verified"])
mcodes = pd.read_csv(os.path.join(DATA, "benchmark_principle_codes.csv"), dtype={"arxiv_id": str})
minc = pd.read_csv(os.path.join(DATA, "included.csv"), dtype=str)
srcs = json.load(open(os.path.join(WORK2, "text_sources.json"))) if os.path.exists(os.path.join(WORK2, "text_sources.json")) else []

def rules(c):
    c = c[c.level >= 1]
    S, H, O = (set(map(tuple, c[c.coder == k][["arxiv_id", "principle"]].values)) for k in ("sonnet", "haiku", "opus"))
    return {"sonnet": S, "haiku": H, "both": S & H, "any": S | H | O}
RM, RT = rules(mcodes), rules(tcodes)
RC = {k: RM[k] | RT[k] for k in RM}
RULES = ["sonnet", "haiku", "both", "any"]
nb = lambda R, p: len({a for a, q in R if q == p})

# ---- counts
h_yes = (tc.haiku_include == "yes").sum(); s_lab = (tc.sonnet_include != "").sum(); s_yes = (tc.sonnet_include == "yes").sum()
samp = tc[tc.in_sonnet_sample == "True"]
coded = {k: tcodes[tcodes.coder == k].arxiv_id.nunique() for k in ("sonnet", "haiku")}
counts = [
    ("arXiv totalResults per G3T chunk (sum; chunks overlap)", sum(q["totalResults"] for q in log["sub_queries"])),
    ("unique records returned by the targeted query", log["unique_returned"]),
    ("of which already among the 4,259 main candidates", log["already_in_main_candidates"]),
    ("new candidates (not among the 4,259 or the 202)", log["new_candidates"]),
    ("screened by Haiku", int((tc.haiku_include != "").sum())),
    ("included by Haiku", int(h_yes)),
    ("screened by Sonnet (random 300 of the new candidates + every Haiku-included)", int(s_lab)),
    ("included by Sonnet (among those it screened)", int(s_yes)),
    ("random-300 sample: Sonnet yes", int((samp.sonnet_include == "yes").sum())),
    ("random-300 sample: Sonnet yes and Haiku no", int(((samp.sonnet_include == "yes") & (samp.haiku_include == "no")).sum())),
    ("random-300 sample: Haiku yes", int((samp.haiku_include == "yes").sum())),
    ("included by both (new benchmarks)", len(ti)),
    ("new benchmarks with full text from arXiv HTML", sum(s["text_source"] == "arxiv_html" for s in srcs)),
    ("new benchmarks with full text from arXiv PDF", sum(s["text_source"] == "arxiv_pdf" for s in srcs)),
    ("new benchmarks with title and abstract only", sum(s["text_source"] == "title_abstract" for s in srcs)),
    ("new benchmarks coded by Sonnet", coded["sonnet"]), ("new benchmarks coded by Haiku", coded["haiku"]),
    ("code rows (Sonnet + Haiku, level 1 or 2)", len(tcodes)),
    ("code rows with quote verified", int(tcodes.quote_verified.astype(str).eq("True").sum())),
]
pd.DataFrame(counts, columns=["step", "count"]).to_csv(os.path.join(RES, "targeted_search_counts.csv"), index=False)

# ---- by principle
rows = []
bn = tcodes.groupby("arxiv_id").benchmark_name.first().to_dict()
for p in P14:
    r = {"principle": p, "name": NAME[p], "strict": p in STRICT}
    for k in RULES: r[f"main_202_{k}"] = nb(RM[k], p); r[f"new_{k}"] = nb(RT[k], p); r[f"combined_{k}"] = nb(RC[k], p)
    ids = sorted({a for a, q in RT["any"] if q == p})
    det = []
    for a in ids:
        cc = tcodes[(tcodes.arxiv_id == a) & (tcodes.principle == p)]
        det.append(f"{a} [{bn.get(a, '')}] coders={'+'.join(sorted(cc.coder))} levels={'/'.join(map(str, cc.level))}: "
                   + " || ".join(f"{x.coder}: \"{x.evidence_quote}\"" for x in cc.itertuples()))
    r["new_benchmarks_any_detail"] = "  ##  ".join(det)
    rows.append(r)
BP = pd.DataFrame(rows); BP.to_csv(os.path.join(RES, "targeted_search_by_principle.csv"), index=False)

# ---- headline sensitivity
def headline(R, nbench):
    out = {"benchmarks": nbench}
    for k in RULES:
        cnt = {p: nb(R[k], p) for p in NAME}
        out[f"strict_no_benchmark_{k}"] = sum(cnt[p] == 0 for p in STRICT)
        out[f"strict_one_to_four_{k}"] = sum(1 <= cnt[p] <= 4 for p in STRICT)
        tot = len(R[k]); saf = sum(FAM[p] == "F02" for _, p in R[k])
        top = sorted(cnt.items(), key=lambda x: -x[1])[:2]
        out[f"codes_{k}"] = tot; out[f"safety_family_share_{k}"] = round(saf / tot, 4)
        out[f"top2_{k}"] = f"{top[0][0]}={top[0][1]}, {top[1][0]}={top[1][1]}"
        out[f"top2_share_of_codes_{k}"] = round((top[0][1] + top[1][1]) / tot, 4)
    return out
HL = pd.DataFrame([{"set": "main 202 (pre-specified)", **headline(RM, 202)},
                   {"set": "202 + targeted (sensitivity)", **headline(RC, 202 + len(ti))},
                   {"set": "targeted only", **headline(RT, len(ti))}])
HL.to_csv(os.path.join(RES, "targeted_search_headline.csv"), index=False)

# ---- families
rows = []
for f in FNAME:
    r = {"family": f, "name": FNAME[f]}
    for lab, R, n in (("main", RM, 202), ("new", RT, len(ti))):
        for k in ("sonnet", "both", "any"):
            b = len({a for a, p in R[k] if FAM[p] == f}); r[f"{lab}_benchmarks_{k}"] = b
            r[f"{lab}_share_{k}"] = round(b / n, 4) if n else None
            c = sum(FAM[p] == f for _, p in R[k]); r[f"{lab}_codes_share_{k}"] = round(c / len(R[k]), 4) if len(R[k]) else None
    rows.append(r)
pd.DataFrame(rows).to_csv(os.path.join(RES, "targeted_search_families.csv"), index=False)

# ---- tags
rows = []
for col in ("domain", "system_type", "setting"):
    for lab, d in (("main", minc), ("new", ti)):
        vc = d[col].value_counts()
        for cat, v in vc.items(): rows.append({"dimension": col, "category": cat, "set": lab, "benchmarks": int(v), "share": round(v / len(d), 4)})
pd.DataFrame(rows).to_csv(os.path.join(RES, "targeted_search_tags.csv"), index=False)

if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 400)
    print(pd.DataFrame(counts, columns=["step", "count"]).to_string())
    print(BP.drop(columns=["new_benchmarks_any_detail"]).to_string())
    for r in BP.itertuples():
        if r.new_benchmarks_any_detail: print("\n", r.principle, r.name, "\n ", r.new_benchmarks_any_detail.replace("  ##  ", "\n  "))
    print(HL.T.to_string())
    print(pd.read_csv(os.path.join(RES, "targeted_search_families.csv"))[["family", "name", "main_share_both", "new_share_both", "main_codes_share_both", "new_codes_share_both", "main_share_any", "new_share_any"]].to_string())
    print(pd.read_csv(os.path.join(RES, "targeted_search_tags.csv")).to_string())
