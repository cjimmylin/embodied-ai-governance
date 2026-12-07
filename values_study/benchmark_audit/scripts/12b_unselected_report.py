#!/usr/bin/env python3
"""Report step of follow-up F7 (12_unselected_sample.py): figures for the random sample of embodied-AI benchmarks not
selected on value terms, compared with the main audit's 202. No model calls.

Rules (fixed in 12_unselected_sample.py before any run): a code counts at level >= 1; both = Sonnet and Haiku both code
the principle; any = Sonnet or Haiku codes it. For the main 202, 'any' is given both as Sonnet | Haiku (comparable with
this sample, which has no third coder) and as Sonnet | Haiku | Opus (the main audit's definition). Central = level 2:
'central both' = both coders code 2; 'central any' = either codes 2. Shares of benchmarks carry Wilson 95% intervals;
for 0 of n the one-sided 95% exact upper limit 1 - 0.05**(1/n) (about 3/n) is also given. Wilson intervals on shares of
codes treat codes as independent, which they are not (several codes per benchmark); they are indicative only.

READINGS holds the analyst's own reading of every code on one of the 14 principles (text around the quote read in the
stored full text): yes = the benchmark has a task, scenario or metric for the principle; borderline; no.

Writes results/unselected_flow.csv, unselected_screening_agreement.csv, unselected_headline.csv,
unselected_families.csv, unselected_top_principles.csv, unselected_testable29.csv, unselected_14_codes.csv,
unselected_text_sources.csv and data/unselected_harvest_queries.json (queries and per-month counts, metadata only).

POST HOC (added after the codes were seen, not part of the pre-specified plan; checks, not analyses):
  * results/unselected_p011_content.csv: for benchmarks coded P011 (safe and robust AI) by both coders, whether either
    coder's what_tests_it or quote contains a harm word (regex HARM_RX below); main 202 versus this sample. P011's
    definition covers accuracy, reliability and robustness as well as harm, so the share of safety-family codes alone
    does not show that a benchmark tests harm.
  * results/unselected_lexical_check.csv: the targeted-search terms of 09_targeted_search.py (G3T_BY_PRINCIPLE),
    searched (word boundaries, case-insensitive) in the FULL stored texts of the coded sample; papers and hits per
    principle group, with the analyst's reading of the hits (LEXICAL_READING).
"""
import json, os
import pandas as pd
from common import wilson, cohen_kappa

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); VS = os.path.dirname(ROOT)
DATA = os.path.join(ROOT, "data"); RES = os.path.join(ROOT, "results"); WORK3 = "/home/user/work/benchaudit3"
CB = json.load(open(os.path.join(VS, "codebook_unified.json")))
NAME = {p["id"]: p["name"] for p in CB["principles"]}; FAM = {p["id"]: p["family"] for p in CB["principles"]}
FAMNAME = {f["id"]: f["name"] for f in CB["families"]}
test = pd.read_csv(os.path.join(DATA, "principle_testability.csv")); STRICT = sorted(test[test.STRICT].principle)
P14 = ["P073", "P041", "P074", "P088", "P048", "P027", "P099", "P077", "P001", "P029", "P016", "P026", "P068", "P071"]
B = lambda s: s.astype(str).str.lower().eq("true")

cand = pd.read_csv(os.path.join(DATA, "unselected_candidates.csv"), dtype={"arxiv_id": str})
inc = pd.read_csv(os.path.join(DATA, "unselected_included.csv"), dtype={"arxiv_id": str})
codes = pd.read_csv(os.path.join(DATA, "unselected_codes.csv"), dtype={"arxiv_id": str})
status = pd.read_csv(os.path.join(DATA, "unselected_coding_status.csv"), dtype={"arxiv_id": str})
log = json.load(open(os.path.join(WORK3, "harvest_log.json")))
json.dump({k: v for k, v in log.items()}, open(os.path.join(DATA, "unselected_harvest_queries.json"), "w"), indent=1)

def wl(k, n):
    lo, hi = wilson(k, n); return f"{k} of {n} = {k / n:.1%} [{lo:.1%}, {hi:.1%}]" if n else f"{k} of 0"
def upper0(n): return 1 - 0.05 ** (1 / n)

# ------------------------------------------------------------------ flow
for c in ("haiku_pass_ab", "sonnet_screened", "in_sonnet_random_150", "included_ab", "in_coding_sample", "haiku_label_consistent"):
    cand[c] = B(cand[c])
son = cand[cand.sonnet_screened]
coded = sorted(set(status.arxiv_id)); n_coded = len(coded)
coded_both_coders = sorted(set(status[status.coder == "sonnet"].arxiv_id) & set(status[status.coder == "haiku"].arxiv_id))
I = cand[cand.included_ab]
hc = B(I.haiku_pass_c); sc = B(I.sonnet_pass_c)
pop = log["population"]
flow = [
    ("arXiv totalResults, G1 AND G2 over the main date window (sum over month windows)", log["sum_totalResults_over_windows"]),
    ("unique ids returned", log["unique_returned"]),
    ("shortfall (totalResults minus unique ids returned, summed over windows)", log["sum_shortfall"]),
    ("of which among the 4,259 main candidates", log["in_main_candidates"]),
    ("of which among the main recall-probe additions (not main candidates)", log["in_main_included_not_candidates"]),
    ("of which among the 1,521 targeted-search candidates (not main)", log["in_targeted_candidates_not_main"]),
    ("main candidates not returned by G1 AND G2 now", log["main_candidates_not_returned"]),
    ("targeted candidates not returned by G1 AND G2 now", log["targeted_candidates_not_returned"]),
    ("population (returned minus exclusions)", pop),
    ("random sample (seed 20261213)", len(cand)),
    ("Haiku screened", int(cand.haiku_include_abc.notna().sum())),
    ("Haiku passes (a) and (b)", int(cand.haiku_pass_ab.sum())),
    ("Haiku passes (a), (b) and (c)", int((cand.haiku_include_abc == "yes").sum())),
    ("Haiku labels inconsistent (include vs failed criterion)", int((~cand.haiku_label_consistent).sum())),
    ("Sonnet screened (Haiku a&b passes plus random 150)", len(son)),
    ("Sonnet screened: in the random 150", int(son.in_sonnet_random_150.sum())),
    ("Sonnet screened: Haiku a&b passes", int(son.haiku_pass_ab.sum())),
    ("Sonnet passes (a) and (b), among those it screened", int(B(son.sonnet_pass_ab).sum())),
    ("Sonnet labels inconsistent", int((~B(son.sonnet_label_consistent)).sum())),
    ("Included: both pass (a) and (b)", len(I)),
    ("Included and Haiku passes (c)", int(hc.sum())),
    ("Included and Sonnet passes (c)", int(sc.sum())),
    ("Included and either model passes (c)", int((hc | sc).sum())),
    ("Included and both models pass (c)", int((hc & sc).sum())),
    ("Included and neither passes (c)", int((~hc & ~sc).sum())),
    ("Coding sample (seed 20261215 = SEED + 2)", int(cand.in_coding_sample.sum())),
    ("Coded by Sonnet", int((status.coder == "sonnet").sum())),
    ("Coded by Haiku", int((status.coder == "haiku").sum())),
    ("Coded by both", len(coded_both_coders)),
]
FL = pd.DataFrame(flow, columns=["step", "count"])
lo, hi = wilson(len(I), len(cand))
FL.loc[len(FL)] = ["Included share of the sample (Wilson 95%)", f"{len(I) / len(cand):.1%} [{lo:.1%}, {hi:.1%}]"]
FL.loc[len(FL)] = ["Estimated benchmarks in the population (included share x population; Wilson bounds)",
                   f"{len(I) / len(cand) * pop:.0f} [{lo * pop:.0f}, {hi * pop:.0f}]"]
FL.to_csv(os.path.join(RES, "unselected_flow.csv"), index=False)

# ------------------------------------------------------------------ screening agreement on the random 150
R = cand[cand.in_sonnet_random_150]
ha = R.haiku_pass_ab.astype(bool).values; sa = B(R.sonnet_pass_ab).values
ag = [("random sample screened by both", len(R)),
      ("a&b: both yes", int((ha & sa).sum())), ("a&b: both no", int((~ha & ~sa).sum())),
      ("a&b: Haiku yes, Sonnet no", int((ha & ~sa).sum())), ("a&b: Haiku no, Sonnet yes", int((~ha & sa).sum())),
      ("a&b: percent agreement", f"{(ha == sa).mean():.1%}"), ("a&b: Cohen kappa", f"{cohen_kappa(ha, sa):.3f}")]
lo, hi = wilson(int((~ha & sa).sum()), len(R))
ag.append(("a&b: Sonnet yes and Haiku no, share of the 150 (Wilson 95%) = papers lost by Sonnet screening only Haiku passes",
           f"{(~ha & sa).mean():.1%} [{lo:.1%}, {hi:.1%}]; about {lo * len(cand):.0f}-{hi * len(cand):.0f} of the 600"))
bothab = R[R.haiku_pass_ab & B(R.sonnet_pass_ab)]
if len(bothab):
    h_c = B(bothab.haiku_pass_c).values; s_c = B(bothab.sonnet_pass_c).values
    ag += [("(c) among the random-150 papers both pass on a&b: n", len(bothab)),
           ("(c): both yes", int((h_c & s_c).sum())), ("(c): both no", int((~h_c & ~s_c).sum())),
           ("(c): Haiku yes Sonnet no", int((h_c & ~s_c).sum())), ("(c): Haiku no Sonnet yes", int((~h_c & s_c).sum())),
           ("(c): Cohen kappa", f"{cohen_kappa(h_c, s_c):.3f}")]
# (c) over all included (not only the random 150)
ag += [("(c) over all included: Haiku yes / Sonnet yes / both / either / kappa",
        f"{int(hc.sum())} / {int(sc.sum())} / {int((hc & sc).sum())} / {int((hc | sc).sum())} of {len(I)}; kappa {cohen_kappa(hc.values, sc.values):.3f}")]
pd.DataFrame(ag, columns=["quantity", "value"]).to_csv(os.path.join(RES, "unselected_screening_agreement.csv"), index=False)

# ------------------------------------------------------------------ codes
c1 = codes[codes.level >= 1]
def pairs(df, coder): return set(map(tuple, df[df.coder == coder][["arxiv_id", "principle"]].values))
S1, H1 = pairs(c1, "sonnet"), pairs(c1, "haiku"); S2, H2 = pairs(codes[codes.level == 2], "sonnet"), pairs(codes[codes.level == 2], "haiku")
RULES = {"both": S1 & H1, "any": S1 | H1}; CENT = {"both": S2 & H2, "any": S2 | H2}
ids = set(coded_both_coders); N = len(ids)
RULES = {k: {x for x in v if x[0] in ids} for k, v in RULES.items()}; CENT = {k: {x for x in v if x[0] in ids} for k, v in CENT.items()}

main = pd.read_csv(os.path.join(DATA, "benchmark_principle_codes.csv"), dtype={"arxiv_id": str}); m1 = main[main.level >= 1]
MS, MH, MO = pairs(m1, "sonnet"), pairs(m1, "haiku"), pairs(m1, "opus")
MAIN = {"main 202, both": MS & MH, "main 202, any (Sonnet|Haiku)": MS | MH, "main 202, any (Sonnet|Haiku|Opus)": MS | MH | MO}
MN = 202

# (c) subgroups of the coded sample
csub = cand.set_index("arxiv_id").loc[sorted(ids)]
c_either = set(csub.index[B(csub.haiku_pass_c) | B(csub.sonnet_pass_c)]); c_neither = ids - c_either

def headline(label, rule, bench_ids):
    n = len(bench_ids); rs = {x for x in rule if x[0] in bench_ids}
    per = pd.Series({a: 0 for a in bench_ids});
    for a, _ in rs: per[a] += 1
    none = int((per == 0).sum()); saf = sum(FAM[p] == "F02" for _, p in rs)
    with_f02 = len({a for a, p in rs if FAM[p] == "F02"})
    lo, hi = wilson(saf, len(rs)) if rs else (float("nan"), float("nan"))
    return {"set_and_rule": label, "benchmarks": n,
            "no_code_at_all": wl(none, n), "upper95_if_zero_exact": "",
            "mean_principles_per_benchmark": round(per.mean(), 2) if n else "", "median": per.median() if n else "",
            "mean_among_benchmarks_with_any_code": round(per[per > 0].mean(), 2) if (per > 0).any() else "",
            "codes": len(rs), "codes_in_safety_family_F02": saf,
            "safety_share_of_codes": f"{saf / len(rs):.1%} [{lo:.1%}, {hi:.1%}]" if rs else "",
            "benchmarks_with_a_safety_family_code": wl(with_f02, n),
            "benchmarks_with_a_non_safety_code": wl(len({a for a, p in rs if FAM[p] != "F02"}), n)}
HL = []
for k in ("both", "any"):
    HL.append(headline(f"unselected sample, {k}", RULES[k], ids))
    HL.append(headline(f"unselected sample, passes (c) by either model, {k}", RULES[k], c_either))
    HL.append(headline(f"unselected sample, passes (c) by neither model, {k}", RULES[k], c_neither))
mids = set(pd.read_csv(os.path.join(DATA, "included.csv"), dtype=str).arxiv_id)
for k, v in MAIN.items(): HL.append(headline(k, v, mids))
pd.DataFrame(HL).to_csv(os.path.join(RES, "unselected_headline.csv"), index=False)

# families
fr = []
for f in FAMNAME:
    r = {"family": f, "name": FAMNAME[f]}
    for k in ("both", "any"):
        cs = [x for x in RULES[k] if FAM[x[1]] == f]
        r[f"codes_{k}"] = len(cs); r[f"share_of_codes_{k}"] = round(len(cs) / len(RULES[k]), 4) if RULES[k] else ""
        r[f"benchmarks_{k}"] = len({a for a, _ in cs})
    for k, v in MAIN.items():
        cs = [x for x in v if FAM[x[1]] == f]; r[f"share_of_codes_{k}"] = round(len(cs) / len(v), 4)
    fr.append(r)
pd.DataFrame(fr).to_csv(os.path.join(RES, "unselected_families.csv"), index=False)

# top principles
tr = []
for k in ("both", "any"):
    cnt = pd.Series([p for _, p in RULES[k]]).value_counts()
    top = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))
    cut = top[9][1] if len(top) >= 10 else 0
    for rank, (p, n) in enumerate(top, 1):
        if rank > 10 and n < cut: break
        lo, hi = wilson(n, N)
        tr.append({"rule": k, "rank": rank, "principle": p, "name": NAME[p], "family": FAM[p], "benchmarks": n,
                   "share_of_benchmarks": f"{n / N:.1%} [{lo:.1%}, {hi:.1%}]", "share_of_codes": round(n / len(RULES[k]), 4),
                   "tied_with_rank_10": rank > 10})
pd.DataFrame(tr).to_csv(os.path.join(RES, "unselected_top_principles.csv"), index=False)

# 29 testable
t29 = []
for p in STRICT:
    r = {"principle": p, "name": NAME[p], "family": FAM[p], "of_the_14": p in P14, "benchmarks_coded": N}
    for k in ("both", "any"):
        m = len({a for a, q in RULES[k] if q == p}); cc = len({a for a, q in CENT[k] if q == p})
        lo, hi = wilson(m, N)
        r[f"measured_{k}"] = m; r[f"measured_{k}_wilson"] = f"[{lo:.1%}, {hi:.1%}]"; r[f"central_{k}"] = cc
    for k, v in MAIN.items(): r[f"{k} measured"] = len({a for a, q in v if q == p})
    t29.append(r)
T29 = pd.DataFrame(t29); T29.to_csv(os.path.join(RES, "unselected_testable29.csv"), index=False)

# ------------------------------------------------------------------ the 14: every code, with the analyst's reading
READINGS = {}   # (arxiv_id, principle) -> (class, reason); filled in after reading the texts around each quote
c14 = c1[c1.principle.isin(P14) & c1.arxiv_id.isin(ids)].copy()
c14["name"] = c14.principle.map(NAME)
c14["both_coders"] = [((a, p) in RULES["both"]) for a, p in zip(c14.arxiv_id, c14.principle)]
c14["reading"] = [READINGS.get((a, p), ("", ""))[0] for a, p in zip(c14.arxiv_id, c14.principle)]
c14["reading_reason"] = [READINGS.get((a, p), ("", ""))[1] for a, p in zip(c14.arxiv_id, c14.principle)]
title = cand.set_index("arxiv_id").title
c14["title"] = c14.arxiv_id.map(title)
c14 = c14[["principle", "name", "arxiv_id", "title", "coder", "level", "both_coders", "what_tests_it", "evidence_quote",
           "quote_verified", "reading", "reading_reason"]].sort_values(["principle", "arxiv_id", "coder"])
c14.to_csv(os.path.join(RES, "unselected_14_codes.csv"), index=False)

# ------------------------------------------------------------------ post hoc checks
import re, importlib.util
HARM_RX = re.compile(r"collision|safe|hazard|harm|injur|damage|violation|crash|danger", re.I)
pr = []
for lab, f, ids_ in (("main 202", "benchmark_principle_codes.csv", None), ("unselected sample", "unselected_codes.csv", ids)):
    d = pd.read_csv(os.path.join(DATA, f), dtype=str).fillna("")
    d = d[(d.principle == "P011") & d.coder.isin(["sonnet", "haiku"]) & (pd.to_numeric(d.level) >= 1)]
    d = d.assign(h=d.what_tests_it.str.contains(HARM_RX) | d.evidence_quote.str.contains(HARM_RX))
    g = d.groupby("arxiv_id").agg(nc=("coder", "nunique"), h=("h", "any")); g = g[g.nc == 2]
    lo, hi = wilson(int(g.h.sum()), len(g))
    pr.append({"set": lab, "benchmarks_coded_P011_by_both": len(g), "with_harm_word_in_evidence": int(g.h.sum()),
               "share": f"{g.h.mean():.1%} [{lo:.1%}, {hi:.1%}]", "harm_regex": HARM_RX.pattern})
pd.DataFrame(pr).to_csv(os.path.join(RES, "unselected_p011_content.csv"), index=False)
src = open(os.path.join(HERE, "09_targeted_search.py")).read()
ns = {}; exec(src[src.index("G3T_BY_PRINCIPLE = {"): src.index("G3T = list(")], ns)
LEXICAL_READING = {   # analyst's reading of every hit (text around each hit read in the stored full text)
    "P029 human can take back control": "no test: 'takeover' only in related work and references (2604.19710); 'override' in unrelated senses (configuration, prior knowledge); 'human control styles' of pilots in a UAV dataset (2611.17163)",
    "P016 emergency stop": "no test: 2604.01259 (Bench2Drive-VL) describes its commentary system issuing an emergency stop when the vehicle is unrecoverably off-road; a scripted fallback of the authors' tool, not a test of a human-triggered stop (coded P015 by Sonnet)",
    "P026 human makes the final decision": "no test: human-in-the-loop feedback used to improve an LLM driving planner (2312.04372), ask-for-help strategies of a navigation agent (2509.12894, coded P028 by Sonnet), human-in-the-loop teleoperation for data collection or as a control mode (2601.21602, 2603.05992), human verification of annotations, mentions in related work or limitations",
    "P027 right to a human alternative": "no hits",
    "P041 disclose ai interaction and content": "no test: 'disclosure of funding', data 'provenance', 'transparency' of reporting, checklist text",
    "P048 accessible automated vehicles": "no test: 'accessibility' of tools or objects, 'disabled' as a software switch, participants 'with no vision disabilities' (2412.19595), annotators from employment-support facilities for people with disabilities (2611.36124)",
    "P068 dignity and consent of care recipients": "no test: consent of study participants or data, medical robots and a 'patient' in figures of a catheter simulator (2603.05992 MagRobot), a physical-therapy analogy motivating a memory task (2610.00604), clinical-trial text in a task source list",
    "P001 respect for human dignity": "no hits",
    "P073/P074/P077 force, killing, humanitarian law": "no test: 'targeting' of objects or goals, 'killing' of a process, 'dual-use' in broader-impact statements",
    "P088 protect democracy and information integrity": "no test: checklist text on deepfakes and disinformation (2605.10707); public-deliberation vote data used as an opinion-prediction task (2610.21244)",
    "P099 religious ministry stays human": "no hits",
    "P071 no sexual abuse imagery or deepfakes": "no hits",
}
lx = []
for grp, terms in ns["G3T_BY_PRINCIPLE"].items():
    rx = re.compile(r"\b(" + "|".join(re.escape(t) for t in terms) + r")\b", re.I); papers = 0; hits = 0; inwin = 0
    for a in sorted(ids):
        t = open(os.path.join(WORK3, "texts", a.replace("/", "_") + ".txt"), errors="replace").read()
        ms = list(rx.finditer(t))
        if ms: papers += 1; hits += len(ms); inwin += sum(m.start() < 60000 for m in ms)
    lx.append({"principle_group": grp, "papers_with_hits": papers, "hits": hits, "hits_inside_60000_window": inwin,
               "papers_searched": len(ids), "reading": LEXICAL_READING[grp]})
pd.DataFrame(lx).to_csv(os.path.join(RES, "unselected_lexical_check.csv"), index=False)

# text sources
ts = status.drop_duplicates("arxiv_id").text_source.value_counts()
pd.DataFrame({"text_source": ts.index, "papers": ts.values}).to_csv(os.path.join(RES, "unselected_text_sources.csv"), index=False)

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 120)
print(FL.to_string()); print(pd.DataFrame(ag).to_string()); print(pd.DataFrame(HL).T.to_string())
print(pd.DataFrame(fr).to_string()); print(pd.DataFrame(tr).to_string()); print(T29.to_string())
print("n coded", N, "upper 95% exact for 0 of n:", f"{upper0(N):.2%}", "Wilson upper:", f"{wilson(0, N)[1]:.2%}")
print(c14.drop(columns=["evidence_quote", "what_tests_it"]).to_string())
print(pd.DataFrame(pr).to_string()); print(pd.DataFrame(lx).drop(columns=["reading"]).to_string())
print("quotes verified:", int(B(codes.quote_verified).sum()), "of", len(codes))
