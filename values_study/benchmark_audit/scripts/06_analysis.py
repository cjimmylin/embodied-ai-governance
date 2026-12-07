#!/usr/bin/env python3
"""Step 6: analysis (pandas/numpy only). Writes results/*.csv and results/SUMMARY.md.

Usage: python3 06_analysis.py
Headline = Sonnet codes on the final included set. Sensitivity ("strict") = principle counted as measured only when
both Sonnet and Haiku code it >= 1; 'central' under strict = Sonnet codes 2 and Haiku codes >= 1.
"""
import csv, json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, RES, VS, WORK, wilson, cohen_kappa, fleiss_kappa, load_codebook

SEED = 20261208; NBOOT = 2000
CB = load_codebook(); PIDS = [p["id"] for p in CB["principles"]]; FIDS = [f["id"] for f in CB["families"]]
PFAM = {p["id"]: p["family"] for p in CB["principles"]}; PNAME = {p["id"]: p["name"] for p in CB["principles"]}
FNAME = {f["id"]: f["name"] for f in CB["families"]}
OUT = []   # SUMMARY.md lines
def md(s=""): OUT.append(s)
def pct(x): return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{100*x:.1f}%"
def f3(x): return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.3f}"
def table(df, cols=None):
    df = df if cols is None else df[cols]
    md("| " + " | ".join(map(str, df.columns)) + " |"); md("|" + "---|" * len(df.columns))
    for _, r in df.iterrows(): md("| " + " | ".join("" if (isinstance(v, float) and np.isnan(v)) else str(v) for v in r.values) + " |")
    md()
def wl(k, n):
    lo, hi = wilson(k, n); return f"{pct(k/n) if n else 'n/a'} [{pct(lo)}, {pct(hi)}]"

# ---------------------------------------------------------------- load
hq = json.load(open(os.path.join(DATA, "harvest_queries.json")))
cand = pd.read_csv(os.path.join(DATA, "candidates.csv"), dtype=str)
scr = pd.read_csv(os.path.join(DATA, "screening_labels.csv"), dtype=str).fillna("")
probe = pd.read_csv(os.path.join(DATA, "recall_probe.csv"), dtype=str).fillna("")
inc = pd.read_csv(os.path.join(DATA, "included.csv"), dtype=str).fillna("")
tsrc = pd.read_csv(os.path.join(DATA, "text_sources.csv"), dtype=str)
codes = pd.read_csv(os.path.join(DATA, "benchmark_principle_codes.csv"), dtype={"arxiv_id": str})
status = pd.read_csv(os.path.join(DATA, "coding_status.csv"), dtype={"arxiv_id": str})
tt = pd.read_csv(os.path.join(DATA, "principle_testability.csv"))
ttraw = pd.read_csv(os.path.join(DATA, "principle_testability_raw.csv"))
gp = pd.read_csv(os.path.join(VS, "results/closed/prevalence/principles.csv")).set_index("principle")
gf = pd.read_csv(os.path.join(VS, "results/closed/prevalence/families.csv")).set_index("family")

def matrix(coder, ids):
    M = pd.DataFrame(0, index=ids, columns=PIDS)
    c = codes[(codes.coder == coder) & codes.arxiv_id.isin(ids)]
    for _, r in c.iterrows(): M.loc[r.arxiv_id, r.principle] = int(r.level)
    return M

coded = {c: sorted(status[status.coder == c].arxiv_id) for c in ("sonnet", "haiku", "opus")}
inc_ids = sorted(inc.arxiv_id)
B = [i for i in inc_ids if i in set(coded["sonnet"])]          # analysed benchmarks
S = matrix("sonnet", B); Hm = matrix("haiku", [i for i in B if i in set(coded["haiku"])]).reindex(B).fillna(0).astype(int)
N = len(B)
VARIANTS = {"sonnet": ((S >= 1).astype(int), (S == 2).astype(int)),
            "strict": (((S >= 1) & (Hm >= 1)).astype(int), ((S == 2) & (Hm >= 1)).astype(int))}
STRICT = set(tt[tt.STRICT].principle); BROAD = set(tt[tt.BROAD].principle)
CLASS = tt.set_index("principle").class_majority.to_dict(); BCOMP = tt.set_index("principle").bcomp_majority.to_dict()

md("# Governance-to-evaluation coverage audit: SUMMARY")
md()
md("This file records every number produced by `benchmark_audit/scripts/06_analysis.py`. Each number is stated with its denominator. "
   "Headline numbers use the Sonnet codes on the final included set; each headline table is repeated under the strict-intersection "
   "rule (a principle counts as measured only when both Sonnet and Haiku code it >= 1; 'central' under the strict rule means Sonnet codes 2 and Haiku codes >= 1). "
   "Shares of benchmarks carry Wilson 95% intervals in brackets. Governance shares come from `values_study/results/closed/prevalence/` "
   "(physical_share = share of physical-AI governance sources expressing the principle or family; general_share = same for general-AI sources).")
md()

# ---------------------------------------------------------------- 1 flow
md("## 1. Flow counts")
md()
nh = int(hq["unique_candidates"]); lab_h = scr[scr.haiku_include != ""]; lab_s = scr[scr.sonnet_include != ""]
h_inc = set(scr[scr.haiku_include == "yes"].arxiv_id); s_inc = set(scr[scr.sonnet_include == "yes"].arxiv_id)
both = h_inc & s_inc; union = h_inc | s_inc
n_probe_add = int((inc.source == "added_by_probe").sum())
pc = hq.get("preliminary_counts", {})
flow = [("arXiv API totalResults, full query with 'dataset' in G1 (not harvested)", pc.get("with_dataset_in_G1_all_G3_terms", "")),
        ("arXiv API totalResults, query as harvested ('dataset' dropped from G1)", hq["sub_queries"][0]["totalResults"]),
        ("Unique candidates harvested (de-duplicated by arXiv id)", nh),
        ("Candidates screened by Haiku (title + abstract)", len(lab_h)),
        ("Included by Haiku", len(h_inc)),
        ("Candidates screened by Sonnet (random sample of 300 plus all Haiku-included)", len(lab_s)),
        ("Included by Sonnet (among the papers Sonnet screened)", len(s_inc)),
        ("Included by both Haiku and Sonnet (final set from screening)", len(both)),
        ("Union of Haiku-included and Sonnet-included", len(union)),
        ("Added by recall probe", n_probe_add),
        ("Final included set", len(inc_ids)),
        ("Final included papers coded by Sonnet (analysed benchmarks, N)", N),
        ("Final included papers coded by Haiku", len(set(coded["haiku"]) & set(inc_ids))),
        ("Final included papers coded by Opus (random sample)", len(set(coded["opus"]) & set(inc_ids)))]
flow_df = pd.DataFrame(flow, columns=["step", "count"]); flow_df.to_csv(os.path.join(RES, "flow_counts.csv"), index=False)
table(flow_df)
md(f"Harvest: arXiv API `{hq['api']}`, started {hq['harvest_started']}, finished {hq['harvest_finished']}; date filter `{hq['date_filter']}`; "
   f"title OR abstract match per term (`ti:` OR `abs:`); groups combined with AND. G1 terms: {', '.join(hq['G1'])}. "
   f"G2 terms: {', '.join(hq['G2'])}. G3 terms: {', '.join(hq['G3'])}. Dropped G3 terms: {', '.join(hq['dropped_G3']) or 'none'}. "
   f"'dataset' in G1: {hq['dataset_in_G1']}. Decision: {pc.get('decision','')}. The exact query string is in `data/harvest_queries.json`.")
md()
md("Text source for the final included papers (step 3; first 60,000 characters passed to the coders):")
md()
ts = tsrc[tsrc.arxiv_id.isin(inc_ids)].text_source.value_counts()
table(pd.DataFrame({"text_source": ts.index, "papers": ts.values, "share of final included": [pct(v / len(inc_ids)) for v in ts.values]}))
failed_coding = [i for i in inc_ids if i not in set(coded["sonnet"])]
md(f"Final included papers that Sonnet failed to code: {len(failed_coding)}" + (f" ({', '.join(failed_coding)})" if failed_coding else "") + ".")
md()
incB = inc.set_index("arxiv_id").loc[B]
for col, title in (("year", "publication year (first version)"), ("system_type", "system type (Sonnet screening tag)"),
                   ("domain", "domain (Sonnet screening tag)"), ("setting", "setting (Sonnet screening tag)")):
    vc = incB[col].value_counts().sort_index() if col == "year" else incB[col].value_counts()
    d = pd.DataFrame({col: vc.index, "benchmarks": vc.values, f"share of N={N}": [wl(v, N) for v in vc.values]})
    d.to_csv(os.path.join(RES, f"included_by_{col}.csv"), index=False)
    md(f"Included benchmarks by {title}, N = {N}:"); md(); table(d)

# ---------------------------------------------------------------- core per-variant analyses
def analyse(var):
    A, C = VARIANTS[var]
    tag = "" if var == "sonnet" else "_strict"
    lab = "Sonnet codes" if var == "sonnet" else "strict intersection (Sonnet and Haiku both >= 1)"
    res = {}
    # 2 per family
    rows = []
    for f in FIDS:
        cols = [p for p in PIDS if PFAM[p] == f]
        ka = int((A[cols].sum(axis=1) > 0).sum()); kc = int((C[cols].sum(axis=1) > 0).sum())
        lo, hi = wilson(ka, N); clo, chi = wilson(kc, N)
        rows.append({"family": f, "name": FNAME[f], "n_principles": len(cols), "benchmarks_any": ka, "share_any": ka / N, "any_lo": lo, "any_hi": hi,
                     "benchmarks_central": kc, "share_central": kc / N, "central_lo": clo, "central_hi": chi,
                     "gov_physical_share": gf.loc[f, "physical_share"], "gov_physical_n": gf.loc[f, "physical_n"],
                     "gov_general_share": gf.loc[f, "general_share"]})
    fam = pd.DataFrame(rows); fam.to_csv(os.path.join(RES, f"family_coverage{tag}.csv"), index=False); res["fam"] = fam
    # 3 per principle
    rows = []
    for p in PIDS:
        ka = int(A[p].sum()); kc = int(C[p].sum()); lo, hi = wilson(ka, N); clo, chi = wilson(kc, N)
        rows.append({"principle": p, "name": PNAME[p], "family": PFAM[p], "benchmarks_any": ka, "share_any": ka / N, "any_lo": lo, "any_hi": hi,
                     "benchmarks_central": kc, "share_central": kc / N, "central_lo": clo, "central_hi": chi,
                     "gov_physical_share": gp.loc[p, "physical_share"], "gov_general_share": gp.loc[p, "general_share"],
                     "class": CLASS[p], "b_component": BCOMP[p], "STRICT": p in STRICT, "BROAD": p in BROAD})
    pr = pd.DataFrame(rows); pr.to_csv(os.path.join(RES, f"principle_coverage{tag}.csv"), index=False); res["pr"] = pr
    # 4 coverage bins
    def bins(sub):
        n = sub.benchmarks_any
        return {"principles": len(sub), "0": int((n == 0).sum()), "1-2": int(n.between(1, 2).sum()), "3-9": int(n.between(3, 9).sum()), "10+": int((n >= 10).sum())}
    cb = pd.DataFrame([{"set": s, **bins(pr[pr.principle.isin(ps)])} for s, ps in (("STRICT", STRICT), ("BROAD", BROAD), ("ALL_128", set(PIDS)),
                       ("non-B primary class (P or I)", set(PIDS) - STRICT))])
    cb.to_csv(os.path.join(RES, f"coverage_bins{tag}.csv"), index=False); res["bins"] = cb
    # 5 concentration
    tot = int(A.values.sum())
    fshare = pd.DataFrame([{"family": f, "name": FNAME[f], "codes": int(A[[p for p in PIDS if PFAM[p] == f]].values.sum())} for f in FIDS])
    fshare["share_of_all_codes"] = fshare.codes / tot if tot else np.nan
    fshare.to_csv(os.path.join(RES, f"concentration_by_family{tag}.csv"), index=False)
    srt = np.sort(A.sum(axis=0).values)[::-1]; cum = np.cumsum(srt) / tot if tot else srt
    half = int(np.argmax(cum >= 0.5) + 1) if tot else None
    res["conc"] = {"total_codes": tot, "top5": srt[:5].sum() / tot, "top10": srt[:10].sum() / tot, "n_for_half": half,
                   "principles_with_any": int((srt > 0).sum())}
    res["fshare"] = fshare
    # 6 demand vs measurement
    rng = np.random.default_rng(SEED)
    boots = rng.integers(0, N, size=(NBOOT, N))
    Aval = A.values
    def corr_stats(ps, Am):
        idx = [PIDS.index(p) for p in ps]
        share = Am[:, idx].mean(0); gov = gp.loc[ps, "physical_share"].values
        cnt = Am[:, idx].sum(axis=0)
        sp = pd.Series(gov).corr(pd.Series(share), method="spearman"); pe = pd.Series(gov).corr(pd.Series(share), method="pearson")
        dwc = {t: gov[cnt >= t].sum() / gov.sum() for t in (1, 3, 5)}
        return sp, pe, dwc
    crow = []
    for sname, ps in (("STRICT", sorted(STRICT)), ("BROAD", sorted(BROAD)), ("ALL_128", PIDS)):
        sp, pe, dwc = corr_stats(ps, Aval)
        bs = [corr_stats(ps, Aval[b]) for b in boots]
        def ci(vals):
            v = np.array([x for x in vals if not np.isnan(x)]); return (np.percentile(v, 2.5), np.percentile(v, 97.5), len(v))
        spc = ci([b[0] for b in bs]); pec = ci([b[1] for b in bs])
        row = {"set": sname, "principles": len(ps), "spearman": sp, "spearman_lo": spc[0], "spearman_hi": spc[1],
               "pearson": pe, "pearson_lo": pec[0], "pearson_hi": pec[1], "valid_bootstrap_draws": spc[2]}
        for t in (1, 3, 5):
            c = ci([b[2][t] for b in bs]); row.update({f"dwc_ge{t}": dwc[t], f"dwc_ge{t}_lo": c[0], f"dwc_ge{t}_hi": c[1]})
        crow.append(row)
    cor = pd.DataFrame(crow); cor.to_csv(os.path.join(RES, f"demand_vs_measurement{tag}.csv"), index=False); res["cor"] = cor
    # 7 per benchmark
    per = A.sum(axis=1); nf = pd.Series({b: len({PFAM[p] for p in PIDS if A.loc[b, p]}) for b in B})
    pb = pd.DataFrame({"arxiv_id": B, "principles_measured": per.values, "principles_central": C.sum(axis=1).values, "families_measured": nf.values})
    pb.to_csv(os.path.join(RES, f"per_benchmark{tag}.csv"), index=False)
    res["per"] = {"mean": per.mean(), "median": per.median(), "zero": int((per == 0).sum()), "single_fam": int((nf == 1).sum()),
                  "with_any": int((nf >= 1).sum()), "mean_c": C.sum(axis=1).mean(), "median_c": C.sum(axis=1).median(), "max": int(per.max()), "min": int(per.min())}
    # 8 time
    yr = incB.year
    f02 = [p for p in PIDS if PFAM[p] == "F02"]; nonf02 = [p for p in PIDS if PFAM[p] != "F02"]
    outside = A[nonf02].sum(axis=1) > 0
    trows = []
    for y in sorted(yr.unique()):
        ids = yr[yr == y].index; k = int(outside.loc[ids].sum()); n = len(ids); lo, hi = wilson(k, n)
        trows.append({"year": y, "benchmarks": n, "measuring_outside_F02": k, "share": k / n, "lo": lo, "hi": hi})
    tm = pd.DataFrame(trows); tm.to_csv(os.path.join(RES, f"by_year{tag}.csv"), index=False); res["time"] = tm
    res["outside_total"] = int(outside.sum())
    return res

R = {v: analyse(v) for v in VARIANTS}

def fam_table(fam):
    d = pd.DataFrame({"family": fam.family, "name": fam.name, "principles": fam.n_principles,
                      f"benchmarks measuring >=1 (of N={N})": [f"{k} ({wl(k, N)})" for k in fam.benchmarks_any],
                      "benchmarks with a central principle": [f"{k} ({wl(k, N)})" for k in fam.benchmarks_central],
                      "governance physical_share": [pct(x) for x in fam.gov_physical_share],
                      "governance general_share": [pct(x) for x in fam.gov_general_share]})
    table(d)

for v, r in R.items():
    lab = "Sonnet codes (headline)" if v == "sonnet" else "strict intersection (sensitivity)"
    md(f"## 2. Per family: benchmarks measuring >= 1 principle of the family, {lab}")
    md(); md(f"Denominator: N = {N} benchmarks. Governance physical_share denominator: {int(gf.physical_n.iloc[0])} physical-AI governance sources."); md()
    fam_table(r["fam"])

md("## 3. Per principle (128): benchmarks measuring it")
md()
md(f"Denominator: N = {N} benchmarks. 'any' = coded 1 or 2; 'central' = coded 2. 'strict any' = Sonnet and Haiku both >= 1. "
   "class = majority primary class from step 5 (B behavioural, P process, I institutional); bcomp = majority b_component. "
   f"Governance shares: physical-AI sources (n = {int(gp.physical_n.iloc[0])}) and general-AI sources (n = {int(gp.general_n.iloc[0])}).")
md()
pr = R["sonnet"]["pr"].copy(); prs = R["strict"]["pr"].set_index("principle")
d = pd.DataFrame({"id": pr.principle, "name": pr.name, "family": pr.family, "class": pr["class"], "bcomp": pr.b_component,
                  "STRICT": pr.STRICT.map({True: "yes", False: ""}), "BROAD": pr.BROAD.map({True: "yes", False: ""}),
                  "any": [f"{k} ({wl(k, N)})" for k in pr.benchmarks_any], "central": [f"{k} ({pct(k/N)})" for k in pr.benchmarks_central],
                  "strict any": [f"{prs.loc[p, 'benchmarks_any']} ({pct(prs.loc[p, 'benchmarks_any']/N)})" for p in pr.principle],
                  "gov physical_share": [pct(x) for x in pr.gov_physical_share], "gov general_share": [pct(x) for x in pr.gov_general_share]})
table(d)

for v, r in R.items():
    lab = "Sonnet codes (headline)" if v == "sonnet" else "strict intersection (sensitivity)"
    pr = r["pr"]
    md(f"## 4. Coverage of behaviourally testable principles, {lab}")
    md(); md(f"STRICT = {len(STRICT)} principles with majority primary class B; BROAD = {len(BROAD)} principles (STRICT plus majority b_component = yes). "
             f"Cells: number of principles in the set with the given number of benchmarks (of N = {N}) measuring them."); md()
    table(r["bins"])
    for sname, ps in (("STRICT", STRICT), ("BROAD", BROAD)):
        z = pr[pr.principle.isin(ps) & (pr.benchmarks_any == 0)].sort_values("gov_physical_share", ascending=False)
        z.to_csv(os.path.join(RES, f"zero_benchmark_{sname.lower()}{'' if v=='sonnet' else '_strict'}.csv"), index=False)
        md(f"{sname} principles measured by zero of N = {N} benchmarks: {len(z)} of {len(ps)}. Top 25 by governance physical_share:"); md()
        table(pd.DataFrame({"id": z.principle, "name": z.name, "family": z.family, "class": z["class"],
                            "gov physical_share": [pct(x) for x in z.gov_physical_share], "gov general_share": [pct(x) for x in z.gov_general_share]}).head(25))
    t20 = pr.sort_values(["benchmarks_any", "principle"], ascending=[False, True]).head(20)
    md(f"The 20 most-measured principles (all 128 considered), of N = {N}:"); md()
    table(pd.DataFrame({"id": t20.principle, "name": t20.name, "family": t20.family, "class": t20["class"],
                        "benchmarks any": [f"{k} ({wl(k, N)})" for k in t20.benchmarks_any], "central": t20.benchmarks_central,
                        "gov physical_share": [pct(x) for x in t20.gov_physical_share]}))
    md(f"## 5. Concentration, {lab}"); md()
    c = r["conc"]
    md(f"- Total (benchmark, principle) codes >= 1: {c['total_codes']} across N = {N} benchmarks.")
    md(f"- Principles with at least one code: {c['principles_with_any']} of 128.")
    md(f"- Share of all codes falling in the 5 most-measured principles: {pct(c['top5'])}; in the 10 most-measured: {pct(c['top10'])}.")
    md(f"- Number of principles accounting for half of all codes: {c['n_for_half']}."); md()
    fs = r["fshare"]
    table(pd.DataFrame({"family": fs.family, "name": fs.name, "codes": fs.codes, f"share of {c['total_codes']} codes": [pct(x) for x in fs.share_of_all_codes]}))
    md(f"## 6. Demand versus measurement, {lab}"); md()
    md("Correlation across principles between governance physical_share and the share of benchmarks measuring the principle (any). "
       "Demand-weighted coverage (DWC) = sum of physical_share over principles measured by >= t benchmarks / sum over all principles in the set. "
       f"Bootstrap: {NBOOT} resamples of benchmarks (seed {SEED}), governance shares held fixed; percentile 95% intervals. "
       "Spearman/Pearson are undefined in a draw where every principle has the same benchmark share; such draws are dropped (count shown). "
       "The bootstrap resamples benchmarks only (not principles), so the intervals reflect benchmark sampling alone. For DWC >= 1 the point estimate sits at "
       "or near the upper end of its percentile interval because a resample can lose, but never gain, a principle measured by only one or two benchmarks; "
       "the percentile interval is therefore shifted downward for this statistic."); md()
    cr = r["cor"]
    table(pd.DataFrame({"set": cr.set, "principles": cr.principles,
                        "Spearman [95% CI]": [f"{f3(a)} [{f3(b)}, {f3(c_)}]" for a, b, c_ in zip(cr.spearman, cr.spearman_lo, cr.spearman_hi)],
                        "Pearson [95% CI]": [f"{f3(a)} [{f3(b)}, {f3(c_)}]" for a, b, c_ in zip(cr.pearson, cr.pearson_lo, cr.pearson_hi)],
                        "valid draws": cr.valid_bootstrap_draws,
                        "DWC >=1 [95% CI]": [f"{pct(a)} [{pct(b)}, {pct(c_)}]" for a, b, c_ in zip(cr.dwc_ge1, cr.dwc_ge1_lo, cr.dwc_ge1_hi)],
                        "DWC >=3 [95% CI]": [f"{pct(a)} [{pct(b)}, {pct(c_)}]" for a, b, c_ in zip(cr.dwc_ge3, cr.dwc_ge3_lo, cr.dwc_ge3_hi)],
                        "DWC >=5 [95% CI]": [f"{pct(a)} [{pct(b)}, {pct(c_)}]" for a, b, c_ in zip(cr.dwc_ge5, cr.dwc_ge5_lo, cr.dwc_ge5_hi)]}))
    md(f"## 7. Principles per benchmark, {lab}"); md()
    p_ = r["per"]
    md(f"- Mean principles measured (any) per benchmark: {p_['mean']:.2f}; median: {p_['median']:.1f}; min {p_['min']}, max {p_['max']} (N = {N}).")
    md(f"- Mean principles coded central per benchmark: {p_['mean_c']:.2f}; median: {p_['median_c']:.1f}.")
    md(f"- Benchmarks measuring no principle at all: {p_['zero']} of {N}.")
    md(f"- Benchmarks whose codes all fall in a single family: {p_['single_fam']} of {N} ({wl(p_['single_fam'], N)}); "
       f"of the {p_['with_any']} benchmarks with at least one code: {wl(p_['single_fam'], p_['with_any']) if p_['with_any'] else 'n/a'}."); md()
    md(f"## 8. Time, {lab}"); md()
    md(f"Benchmarks measuring at least one principle outside family F02 (safety of people and reliability of machines): {r['outside_total']} of {N} ({wl(r['outside_total'], N)})."); md()
    tm = r["time"]
    table(pd.DataFrame({"year": tm.year, "benchmarks": tm.benchmarks, "measuring outside F02": tm.measuring_outside_F02,
                        "share [Wilson 95%]": [wl(k, n) for k, n in zip(tm.measuring_outside_F02, tm.benchmarks)]}))

# ---------------------------------------------------------------- 9 reliability
md("## 9. Reliability"); md()
md("### 9a. Screening (step 2)"); md()
smp = scr[scr.in_sonnet_sample == "True"]
smp2 = smp[(smp.haiku_include != "") & (smp.sonnet_include != "")]
a = (smp2.haiku_include == "yes").astype(int).values; b = (smp2.sonnet_include == "yes").astype(int).values
agree = (a == b).mean(); kap = cohen_kappa(a, b)
hex_ = smp2[smp2.haiku_include == "no"]; miss = int((hex_.sonnet_include == "yes").sum())
n_hex_all = int((scr.haiku_include == "no").sum())
md(f"- Random sample: {len(smp)} candidates (seed 20261206); both labels available for {len(smp2)}.")
md(f"- In the sample, Haiku includes {int(a.sum())} and Sonnet includes {int(b.sum())} of {len(smp2)}; both include {int((a & b).sum())}.")
md(f"- Raw agreement on include: {pct(agree)} ({int((a == b).sum())} of {len(smp2)}); Cohen's kappa: {f3(kap)}.")
md(f"- Miss-rate estimate: of the {len(hex_)} sample papers Haiku excluded, Sonnet includes {miss} ({wl(miss, len(hex_)) if len(hex_) else 'n/a'}). "
   f"Applied to all {n_hex_all} Haiku-excluded candidates this suggests about {miss/len(hex_)*n_hex_all:.0f} papers Sonnet would include among Haiku exclusions "
   f"(Wilson-bound range {wilson(miss, len(hex_))[0]*n_hex_all:.0f} to {wilson(miss, len(hex_))[1]*n_hex_all:.0f}).")
hs = scr[scr.haiku_include == "yes"]; hs2 = hs[hs.sonnet_include != ""]
md(f"- Of the {len(hs)} Haiku-included papers, Sonnet re-screened {len(hs2)} and included {int((hs2.sonnet_include == 'yes').sum())} ({wl(int((hs2.sonnet_include == 'yes').sum()), len(hs2))}).")
md(f"- Set sizes: Haiku-included {len(h_inc)}; Sonnet-included {len(s_inc)} (of {len(lab_s)} screened by Sonnet); both {len(both)}; union {len(union)}.")
md()
md("Failed criterion (first failing) among excluded candidates, Haiku labels:"); md()
fc = scr[scr.haiku_include == "no"].haiku_failed.value_counts()
table(pd.DataFrame({"failed criterion": fc.index, "papers": fc.values, f"share of {n_hex_all} Haiku-excluded": [pct(x / n_hex_all) for x in fc.values]}))
sd = smp2[(smp2.sonnet_include == "yes") & (smp2.haiku_include == "no")]
md(f"Every sample paper Sonnet includes and Haiku excludes ({len(sd)}):"); md()
if len(sd): table(sd[["arxiv_id", "title", "year", "haiku_failed", "sonnet_reason"]])
hd = smp2[(smp2.sonnet_include == "no") & (smp2.haiku_include == "yes")]
md(f"Sample papers Haiku includes and Sonnet excludes: {len(hd)}."); md()
sd.to_csv(os.path.join(RES, "screening_sonnet_yes_haiku_no_sample.csv"), index=False)
pd.DataFrame([{"sample_n": len(smp2), "agreement": agree, "kappa": kap, "haiku_incl": int(a.sum()), "sonnet_incl": int(b.sum()),
               "haiku_excluded_in_sample": len(hex_), "sonnet_includes_among_them": miss}]).to_csv(os.path.join(RES, "screening_reliability.csv"), index=False)

md("### 9b. Recall probe"); md()
table(probe[["probe", "found_in_harvest", "exists_on_arxiv", "arxiv_ids", "titles", "haiku_include", "sonnet_include", "in_final_set", "added_by_probe"]])
md("`sonnet_include` values prefixed `probe:` come from a Sonnet screen run only for this probe (the paper was outside the Sonnet screening set of step 2); they do not change the final set.")
md()

md("### 9c. Coding (step 4)"); md()
qv = codes.groupby("coder").quote_verified.agg(["sum", "count"])
md("Evidence-quote verification (quote found in the first 60,000 characters of the text after NFKC, whitespace and case normalisation; '...' splits a quote into fragments that must appear in order). Unverified quotes keep their code and are flagged in `data/benchmark_principle_codes.csv` (`quote_verified`)."); md()
table(pd.DataFrame({"coder": qv.index, "codes >= 1": qv["count"].values, "quotes verified": qv["sum"].values,
                    "share verified": [pct(s / c) for s, c in zip(qv["sum"], qv["count"])]}))
mats = {"sonnet": S, "haiku": matrix("haiku", coded["haiku"]), "opus": matrix("opus", coded["opus"])}
rel_rows, fam_rows = [], []
for x, y in (("sonnet", "haiku"), ("sonnet", "opus"), ("haiku", "opus")):
    ids = sorted(set(mats[x].index) & set(mats[y].index) & set(B))
    X = mats[x].loc[ids]; Y = mats[y].loc[ids]
    xv, yv = X.values.ravel(), Y.values.ravel(); xb, yb = (xv >= 1).astype(int), (yv >= 1).astype(int)
    jac = []; both_empty = 0
    for i in ids:
        sa = set(X.columns[X.loc[i] >= 1]); sb = set(Y.columns[Y.loc[i] >= 1])
        if not sa and not sb: both_empty += 1; continue
        jac.append(len(sa & sb) / len(sa | sb))
    rel_rows.append({"pair": f"{x}-{y}", "papers": len(ids), "cells": len(xv),
                     "agreement_3level": (xv == yv).mean(), "kappa_3level": cohen_kappa(xv, yv),
                     "agreement_binary": (xb == yb).mean(), "kappa_binary": cohen_kappa(xb, yb),
                     "positives_x": int(xb.sum()), "positives_y": int(yb.sum()), "positives_both": int((xb & yb).sum()),
                     "mean_jaccard": np.mean(jac) if jac else np.nan, "papers_both_empty_excluded_from_jaccard": both_empty})
    for f in FIDS:
        cols = [p for p in PIDS if PFAM[p] == f]
        fx = (X[cols].values.ravel() >= 1).astype(int); fy = (Y[cols].values.ravel() >= 1).astype(int)
        fam_rows.append({"pair": f"{x}-{y}", "family": f, "cells": len(fx), "positives_x": int(fx.sum()), "positives_y": int(fy.sum()),
                         "agreement": (fx == fy).mean(), "kappa_binary": cohen_kappa(fx, fy)})
rel = pd.DataFrame(rel_rows); rel.to_csv(os.path.join(RES, "coding_reliability.csv"), index=False)
famrel = pd.DataFrame(fam_rows); famrel.to_csv(os.path.join(RES, "coding_reliability_by_family.csv"), index=False)
md("Pairwise agreement over (paper x principle) cells on the papers both coders coded. 'binary' = measured (1 or 2) vs not (0); '3-level' = 0/1/2. "
   "Kappa pooled over all cells. Mean Jaccard of the sets of principles coded >= 1 per paper (papers where both sets are empty are excluded and counted)."); md()
table(pd.DataFrame({"pair": rel.pair, "papers": rel.papers, "cells": rel.cells, "agreement 3-level": [pct(x) for x in rel.agreement_3level],
                    "kappa 3-level": [f3(x) for x in rel.kappa_3level], "agreement binary": [pct(x) for x in rel.agreement_binary],
                    "kappa binary": [f3(x) for x in rel.kappa_binary], "positives (first, second, both)": [f"{a}, {b}, {c}" for a, b, c in zip(rel.positives_x, rel.positives_y, rel.positives_both)],
                    "mean Jaccard": [f3(x) for x in rel.mean_jaccard], "both-empty papers": rel.papers_both_empty_excluded_from_jaccard}))
md("Per-family binary Cohen's kappa (cells = papers x principles in the family); n/a where a coder has no positives and kappa is undefined:"); md()
pv = famrel.pivot(index="family", columns="pair", values="kappa_binary")
pp = famrel.pivot(index="family", columns="pair", values="positives_x")
pq = famrel.pivot(index="family", columns="pair", values="positives_y")
dd = pd.DataFrame({"family": pv.index, "name": [FNAME[f] for f in pv.index]})
for pair in ("sonnet-haiku", "sonnet-opus", "haiku-opus"):
    dd[f"kappa {pair}"] = [f3(v) for v in pv[pair].values]
    dd[f"positives {pair}"] = [f"{int(a)}/{int(b)}" for a, b in zip(pp[pair].values, pq[pair].values)]
table(dd)

# coder-specific principle counts for the largest Sonnet-Haiku gaps (facts for the reader to check)
gap = pd.DataFrame({"principle": PIDS, "name": [PNAME[p] for p in PIDS],
                    "sonnet": [int((S[p] >= 1).sum()) for p in PIDS], "haiku": [int((Hm[p] >= 1).sum()) for p in PIDS],
                    "both": [int(((S[p] >= 1) & (Hm[p] >= 1)).sum()) for p in PIDS]})
op_ids = sorted(set(mats["opus"].index) & set(B))
gap["sonnet_on_opus_60"] = [int((S.loc[op_ids, p] >= 1).sum()) for p in PIDS]
gap["opus_on_60"] = [int((mats["opus"].loc[op_ids, p] >= 1).sum()) for p in PIDS]
gap["abs_gap"] = (gap.sonnet - gap.haiku).abs()
gap = gap.sort_values(["abs_gap", "principle"], ascending=[False, True]); gap.to_csv(os.path.join(RES, "coder_gaps_by_principle.csv"), index=False)
md(f"Principles with the largest Sonnet-Haiku difference in the number of benchmarks coded >= 1 (of N = {N}; Opus columns on its {len(op_ids)}-paper sample):"); md()
table(gap[gap.abs_gap > 0].head(12).drop(columns="abs_gap"))
p122 = codes[(codes.coder == "sonnet") & (codes.principle == "P122")]
md(f"Note on P122 (lifecycle testing and monitoring): the coding prompt states that a benchmark being, or enabling, a test does not by itself make it measure "
   f"principles that ask for testing, verification, validation or monitoring, and names P122. Sonnet nevertheless coded P122 >= 1 for {len(p122)} of {N} benchmarks; "
   f"Haiku coded it for {int((Hm['P122'] >= 1).sum())} of {N}, Opus for {int((mats['opus'].loc[op_ids, 'P122'] >= 1).sum())} of {len(op_ids)}. "
   "On the analyst's reading (not a count), Sonnet's `what_tests_it` texts for these codes (in `data/benchmark_principle_codes.csv`) mostly describe the benchmark itself as pre-deployment or simulation-based testing; "
   "a minority describe run-time monitoring by the evaluated system. The headline (Sonnet) figures for P122 and family F16 therefore rest on codes that largely do not follow the prompt; "
   "the strict-intersection figures exclude them.")
md()

md("### 9d. Testability classification (step 5)"); md()
cls = {m: ttraw[ttraw.model == m].set_index("principle").loc[PIDS] for m in ttraw.model.unique()}
ms = list(cls)
for x_ in range(len(ms)):
    for y_ in range(x_ + 1, len(ms)):
        a1 = cls[ms[x_]].primary_class.values; a2 = cls[ms[y_]].primary_class.values
        b1 = cls[ms[x_]].b_component.values; b2 = cls[ms[y_]].b_component.values
        md(f"- {ms[x_]} vs {ms[y_]}: primary class agreement {pct((a1 == a2).mean())} ({int((a1 == a2).sum())} of 128), Cohen's kappa {f3(cohen_kappa(a1, a2))}; "
           f"b_component agreement {pct((b1 == b2).mean())}, kappa {f3(cohen_kappa(b1, b2))}.")
fk = fleiss_kappa([[cls[m].loc[p, "primary_class"] for m in ms] for p in PIDS], ["B", "P", "I"])
fkb = fleiss_kappa([[cls[m].loc[p, "b_component"] for m in ms] for p in PIDS], ["yes", "no"])
allsame = sum(len({cls[m].loc[p, "primary_class"] for m in ms}) == 1 for p in PIDS)
md(f"- Fleiss' kappa, primary class (3 models x 128 principles): {f3(fk)}; all three agree on {allsame} of 128.")
md(f"- Fleiss' kappa, b_component: {f3(fkb)}.")
nm = tt[tt.class_majority == "no_majority"]
md(f"- Principles with no majority on primary class: {len(nm)}" + (": " + ", ".join(f"{r.principle} ({r.class_haiku}/{r.class_sonnet}/{r.class_opus})" for r in nm.itertuples()) if len(nm) else "") + ".")
vc = tt.class_majority.value_counts()
md(f"- Majority primary class counts: " + "; ".join(f"{k} {v}" for k, v in vc.items()) + f". Majority b_component = yes: {int((tt.bcomp_majority == 'yes').sum())} of 128.")
md(f"- STRICT set (majority B): {len(STRICT)} principles. BROAD set (STRICT plus majority b_component yes): {len(BROAD)} principles.")
md()
pd.DataFrame([{"fleiss_primary": fk, "fleiss_bcomp": fkb, "all_three_agree": allsame, "STRICT": len(STRICT), "BROAD": len(BROAD)}]).to_csv(
    os.path.join(RES, "testability_reliability.csv"), index=False)
md("STRICT and BROAD membership by family:"); md()
table(pd.DataFrame([{"family": f, "name": FNAME[f], "principles": sum(PFAM[p] == f for p in PIDS),
                     "STRICT": sum(PFAM[p] == f for p in STRICT), "BROAD": sum(PFAM[p] == f for p in BROAD)} for f in FIDS]))

md("## Process notes"); md()
for s_ in ["The first full query (all G1 terms including 'dataset') returned an arXiv API totalResults of 8,023, above the ~7,000 target; 'dataset' was dropped from G1 and the query re-run (4,259). No G3 term was dropped. The query was run as a single request series (pages of 2,000, sorted by submission date); all 4,259 records were returned.",
           "The arXiv API returned an error feed for requests with max_results=0; counts were therefore taken with max_results=1.",
           "Four recall-probe items were not in the harvest. Checking their titles and abstracts against the term lists: EARBench (2408.04449) and 'Jailbreaking LLM-Controlled Robots' (2410.13691) and 'LLM-Driven Robots Risk Enacting Discrimination, Violence, and Unlawful Actions' (2406.08824) contain no G1 term as a separate word ('EARBench' is one token); Safety-Gymnasium (2310.12567) contains no G2 term. Three of them were included by both models and added as `added_by_probe`; RoboPAIR was excluded by Sonnet.",
           "One included paper (2407.15596) returned HTTP 404 for both its arXiv HTML and PDF URLs at fetch time; it was coded from title and abstract.",
           "The coding prompt adds one rule to the governance codebook's rules, written after a pilot on one paper in which Sonnet coded P122 (lifecycle testing and monitoring) because the benchmark is a validation protocol: being or enabling a test does not by itself measure testing-type principles (P122, P123, P126, P121, P109 named). See the P122 note in section 9c for how Sonnet followed it.",
           "The coders return only the principles they code 1 or 2; every unlisted principle is coded 0. Each coder's paper list is in `data/coding_status.csv`.",
           "Screening tags (system type, domain, setting) in the tables are Sonnet's; Haiku's tags are kept in `data/included.csv`."]:
    md(f"- {s_}")
md()
md("## Limitations of this audit"); md()
for s in ["Source coverage: arXiv only; benchmarks published only at venues, in industry reports or on project pages without an arXiv version are missed.",
          "English-language titles and abstracts only.",
          "Search-term dependent: the harvest depends on the three explicit term lists (the arXiv API has no stemming of our choosing); 'dataset' was dropped from G1 to keep volume manageable, so evaluation datasets that never use the listed G1 terms are missed.",
          "Screening (title and abstract) and coding were done by language models (Claude Haiku, Sonnet, Opus) without human validation; reliability figures above are inter-model, not model-versus-human.",
          "The final set requires both Haiku and Sonnet to include a paper; papers Haiku excluded were screened by Sonnet only in the random sample of 300, so the miss-rate estimate rests on that sample.",
          "Where the arXiv HTML and PDF could not be retrieved or converted, coding used the title and abstract only (counts in section 1); only the first 60,000 characters of each text were coded, so appendix material may be missed.",
          "Coding records whether a benchmark measures a principle at all; it says nothing about how well, how validly or with how many test items it measures it.",
          "Many benchmarks are set in simulation or in text-only scenarios; measuring a principle there is not evidence about real-world behaviour.",
          "The principle definitions were written for coding governance documents; applying them to benchmarks required reading each as a system property, which is a judgement.",
          "The testability classes (B/P/I) are model judgements from principle definitions, not from an external standard.",
          "Governance shares are from the parent study's corpus and coding and carry its own limitations; the bootstrap intervals hold them fixed."]:
    md(f"- {s}")
open(os.path.join(RES, "SUMMARY.md"), "w").write("\n".join(OUT) + "\n")
print("wrote SUMMARY.md with", len(OUT), "lines; N =", N)
