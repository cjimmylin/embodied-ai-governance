"""Fourth set of follow-up checks (H4a to H4e): binding demand matched by sector to benchmarks of the same domain, and
binding demand with issuing organizations weighted equally.

Everything below was fixed before the script was first run.

Common definitions
    Sources: normative physical-AI sources (S.sets["normative"] & D.physical, closed layer; 2,018), of which binding
    (D.legal_force == "binding"; 348). "Binding" is the label of the small model; no person has checked it.
    Testable principles: the 29 in the index of results/followup2/G8_testable_demand_by_base.csv.
    Statement: one of the 29 testable principles stated (present or emphasised) in one source.
    The four safeguards: P017 operating within defined conditions, P029 a human can take back control, P015 fail-safe
    fallback, P016 emergency stop. "The four together" = the sum of their statements; for sources, organizations and
    benchmarks, "the four together" = at least one of the four.
    Organization: D.org; a source with an empty org is its own organization (as in script 57).
    Sector groups of binding sources (physical_ai_types, as in script 57):
        drone        physical_ai_types contains "drone"
        road vehicle physical_ai_types contains "road_vehicle"
        other machines   binding sources that are neither drone nor road vehicle
        A source that is both drone and road vehicle belongs to both groups (the overlap is reported).
    Benchmarks: the 202 of benchmark_audit/data/included.csv, by the column domain.
    First-reading codes: benchmark_audit/data/benchmark_principle_codes.csv. "Coded" = a code of level 1 or 2 by any
    coder; "central" = a code of level 2 by any coder; "measured" = coded. Counted as distinct benchmarks. Over all 202
    these reproduce G8.bench_central_any and G8.bench_measuring_any (asserted).
    Second reading: benchmark_audit/data/safeguard_code_kinds.csv, one row per (principle, arxiv_id) pair among the 90
    first-reading safeguard pairs (asserted: 90 rows, same pairs, T under both models 25, T under either 35). Classes
    T/P/C/M/U in sonnet_class and opus_class.
    Matched pairs: road-vehicle binding sources <-> benchmarks with domain "driving"; drone binding sources <->
    benchmarks with domain "aerial"; other machines <-> benchmarks whose domain is neither "driving" nor "aerial".

H4a  For each sector group and for all 348: sources, organizations, testable statements, statements on each safeguard
     and on the four together, share of testable statements on the four with a 95% interval from 2,000 bootstrap
     resamples of organizations within the group (seed 581, one generator used in the order all 348, drone, road
     vehicle, other machines), and the percent of sources stating each safeguard (and at least one). Types held by the
     other-machines sources (counts of physical_ai_types values) and the drone/road-vehicle overlap.
H4b  Organization weighting among the 348: each organization has total weight 1, split equally over its binding sources.
     Weighted share of testable statements on the four safeguards, on principles central (G8.bench_central_any) in at
     most 3 benchmarks, and in none; compared with the unweighted shares. Percent of organizations with at least one
     binding source stating each safeguard, compared with the percent of sources. Concentration: share of the 348
     sources and of the testable statements held by the 5 and the 10 organizations with the most binding sources
     (ties at the cut broken by organization identifier in sort order; the number of tied organizations is reported).
     No organization names are written.
H4c  For each matched pair and each safeguard (and the four together): percent of the sector's binding sources stating
     it and number of statements; number of matched benchmarks (n stated) with a first-reading code for it, with it as
     central, with second-reading class T under both models and under either, with class P under both and under either.
H4d  Spearman over the 29 testable principles between sector demand (number of the sector's binding sources stating the
     principle) and the number of matched-domain benchmarks in which it is central (any coder) and measured (any
     coder); 95% interval from 10,000 bootstrap resamples of principles (seed 582, one generator, resamples in which
     either variable is constant are skipped, as in 57). Kendall tau-b given alongside. Reference: all 348 against all
     202 benchmarks (must reproduce 0.66 and 0.59). Order: reference, road/driving, drone/aerial, other/other.
H4e  For each matched pair: share of the sector's testable statements on principles central in no matched-domain
     benchmark and in at most 3 (central counted among the matched benchmarks only, any coder), with 95% intervals from
     2,000 bootstrap resamples of the sector's organizations (seed 583, one generator, order: reference all 348 against
     all 202, road, drone, other).

Run:  OPENBLAS_NUM_THREADS=2 python3 58_sector_matched_demand.py /home/user/work/tables
"""
import argparse, os, sys
import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from analysis_common import load, RESULTS, STUDY

ap = argparse.ArgumentParser(); ap.add_argument("tables"); args = ap.parse_args()
S = load(args.tables, layer="closed"); D, B = S.docs, S.B
OUT = os.path.join(RESULTS, "followup4"); os.makedirs(OUT, exist_ok=True)
BENCH = os.path.join(STUDY, "benchmark_audit")
LOG = []


def say(s=""):
    LOG.append(s); print(s, flush=True)


pct = lambda v: f"{100 * v:.1f}%"
G8 = pd.read_csv(os.path.join(RESULTS, "followup2", "G8_testable_demand_by_base.csv")).set_index("principle")
T29 = list(G8.index); assert len(T29) == 29
SG = ["P017", "P029", "P015", "P016"]; assert all(p in T29 for p in SG)
SGN = {"P017": "operating within defined conditions", "P029": "human can take back control", "P015": "fail-safe fallback", "P016": "emergency stop"}
norm = S.sets["normative"]; phys = norm & D.physical; bind = phys & (D.legal_force == "binding")
assert int(phys.sum()) == 2018 and int(bind.sum()) == 348
types = D.physical_ai_types.fillna("").astype(str)
drone = types.str.contains("drone"); road = types.str.contains("road_vehicle")
GROUPS = {"all 348 binding": bind, "drone": bind & drone, "road vehicle": bind & road, "other machines": bind & ~drone & ~road}

orgs_all = D.org.fillna("").astype(str)
orgs_all = orgs_all.where(orgs_all != "", "_" + pd.Series(np.arange(len(D)), index=D.index).astype(str))
X348 = B.loc[bind, T29].astype(int)
assert int(X348.values.sum()) == 1245
assert [int(X348[p].sum()) for p in SG] == [151, 108, 87, 56] and int(X348[SG].values.sum()) == 402

# benchmarks
INC = pd.read_csv(os.path.join(BENCH, "data", "included.csv"), dtype={"arxiv_id": str}); assert len(INC) == 202 and INC.arxiv_id.is_unique
COD = pd.read_csv(os.path.join(BENCH, "data", "benchmark_principle_codes.csv"), dtype={"arxiv_id": str})
assert COD.arxiv_id.isin(INC.arxiv_id).all()
KIN = pd.read_csv(os.path.join(BENCH, "data", "safeguard_code_kinds.csv"), dtype={"arxiv_id": str})
assert len(KIN) == 90 and not KIN.duplicated(["principle", "arxiv_id"]).any()
fr_pairs = set(map(tuple, COD[COD.principle.isin(SG) & (COD.level >= 1)][["principle", "arxiv_id"]].drop_duplicates().values))
assert fr_pairs == set(map(tuple, KIN[["principle", "arxiv_id"]].values))
assert int(((KIN.sonnet_class == "T") & (KIN.opus_class == "T")).sum()) == 25 and int(((KIN.sonnet_class == "T") | (KIN.opus_class == "T")).sum()) == 35
dom = INC.set_index("arxiv_id").domain
BSETS = {"all 202": set(INC.arxiv_id), "driving": set(dom.index[dom == "driving"]), "aerial": set(dom.index[dom == "aerial"]),
         "not driving, not aerial": set(dom.index[~dom.isin(["driving", "aerial"])])}
assert [len(v) for v in BSETS.values()] == [202, 58, 6, 138]


def bench_counts(bset, level):
    c = COD[(COD.level >= level) & COD.arxiv_id.isin(bset)].groupby("principle").arxiv_id.nunique()
    return c.reindex(T29).fillna(0).astype(int)


assert (bench_counts(BSETS["all 202"], 2) == G8.bench_central_any).all() and (bench_counts(BSETS["all 202"], 1) == G8.bench_measuring_any).all()
PAIRS = [("road vehicle", "driving"), ("drone", "aerial"), ("other machines", "not driving, not aerial")]


def org_boot(mask, ps, rng, nb=2000):
    """Share of the group's testable statements on principles ps, and a 95% interval from resampling organizations."""
    X = B.loc[mask, T29].astype(int); by = X.groupby(orgs_all[mask].values).sum(); O = by.values
    j = [T29.index(p) for p in ps]; k = int(X[ps].values.sum()); tot = int(X.values.sum())
    idx = rng.integers(0, len(O), size=(nb, len(O)))
    bs = np.array([O[i][:, j].sum() / max(O[i].sum(), 1) for i in idx])
    return k, tot, k / tot if tot else np.nan, np.percentile(bs, 2.5), np.percentile(bs, 97.5), len(O)


# ------------------------------------------------------------------ H4a
say("## H4a. Sector groups of the 348 binding sources"); say()
rng = np.random.default_rng(581); rows = []
for g, m in GROUPS.items():
    X = B.loc[m, T29].astype(int); n = int(m.sum())
    k, tot, sh, lo, hi, norg = org_boot(m, SG, rng)
    r = {"group": g, "sources": n, "organizations": norg, "testable_statements": tot}
    for p in SG: r[f"statements_{p}"] = int(X[p].sum())
    r["statements_four"] = k; r["share_four"] = sh; r["lo"] = lo; r["hi"] = hi
    for p in SG: r[f"pct_sources_{p}"] = 100 * X[p].mean()
    r["pct_sources_any_of_four"] = 100 * (X[SG].sum(axis=1) > 0).mean()
    rows.append(r)
H4a = pd.DataFrame(rows); H4a.round(6).to_csv(os.path.join(OUT, "H4a_sector_groups.csv"), index=False)
for _, r in H4a.iterrows():
    say(f"- {r.group}: {r.sources} sources, {r.organizations} organizations, {r.testable_statements} testable statements; safeguards "
        + ", ".join(f"{p} {r[f'statements_{p}']} ({r[f'pct_sources_{p}']:.1f}% of sources)" for p in SG)
        + f"; four together {r.statements_four} = {pct(r.share_four)} ({pct(r.lo)} to {pct(r.hi)}); at least one of four in {r.pct_sources_any_of_four:.1f}% of sources")
ov = bind & drone & road
say(f"- Overlap: {int(ov.sum())} binding sources are both drone and road vehicle (counted in both groups); "
    f"{int((bind & drone & ~road).sum())} drone only, {int((bind & road & ~drone).sum())} road vehicle only, {int((bind & ~drone & ~road).sum())} neither.")
oth = types[GROUPS["other machines"]].str.split("|").explode(); oth = oth[oth.str.len() > 0].value_counts()
oth_df = oth.rename_axis("physical_ai_type").reset_index(name="sources_with_type")
oth_df.to_csv(os.path.join(OUT, "H4a_other_machines_types.csv"), index=False)
say(f"- Types held by the {int(GROUPS['other machines'].sum())} other-machines sources (a source can hold several): "
    + ", ".join(f"{t} {c}" for t, c in oth.items()))
say()

# ------------------------------------------------------------------ H4b
say("## H4b. Organization-weighted demand among the 348 binding sources"); say()
ob = orgs_all[bind]; nper = ob.map(ob.value_counts()); w = (1.0 / nper).values
assert abs(w.sum() - ob.nunique()) < 1e-9
cen_all = G8.bench_central_any
GR = {"four safeguards": SG, "central in at most 3 benchmarks": [p for p in T29 if cen_all[p] <= 3], "central in no benchmark": [p for p in T29 if cen_all[p] == 0]}
Xv = X348.values; wtot = (Xv * w[:, None]).sum(); rows = []
for g, ps in GR.items():
    j = [T29.index(p) for p in ps]
    rows.append({"measure": f"share of testable statements on {g}", "principles": len(ps), "unweighted": Xv[:, j].sum() / Xv.sum(),
                 "organization_weighted": (Xv[:, j] * w[:, None]).sum() / wtot})
byorg = X348.groupby(ob.values).max()
for p in SG + ["any of four"]:
    srcs = (X348[SG].sum(axis=1) > 0) if p == "any of four" else X348[p] > 0
    orgv = (byorg[SG].sum(axis=1) > 0) if p == "any of four" else byorg[p] > 0
    rows.append({"measure": f"percent stating {p}" + (f" ({SGN[p]})" if p in SGN else ""), "principles": 1 if p in SGN else 4,
                 "unweighted": srcs.mean(), "organization_weighted": orgv.mean()})
H4b = pd.DataFrame(rows); H4b.round(6).to_csv(os.path.join(OUT, "H4b_org_weighted.csv"), index=False)
say(f"{ob.nunique()} organizations; weight per organization 1, split equally over its binding sources.")
for _, r in H4b.iterrows():
    lab = "sources / organizations" if r.measure.startswith("percent") else "unweighted / weighted"
    say(f"- {r.measure}: {pct(r.unweighted)} / {pct(r.organization_weighted)} ({lab})")
vc = ob.value_counts(); vc = vc.sort_index(kind="stable").sort_values(ascending=False, kind="stable")
stmt_by_org = pd.Series(Xv.sum(axis=1), index=ob.values).groupby(level=0).sum()
rows = []
for top in (5, 10):
    sel = vc.index[:top]; cut = vc.iloc[top - 1]
    rows.append({"top_organizations": top, "sources": int(vc.iloc[:top].sum()), "share_of_348_sources": vc.iloc[:top].sum() / 348,
                 "statements": int(stmt_by_org[sel].sum()), "share_of_1245_statements": stmt_by_org[sel].sum() / Xv.sum(),
                 "sources_of_smallest_in_top": int(cut), "organizations_with_that_count": int((vc == cut).sum()),
                 "of_which_in_top": int((vc.iloc[:top] == cut).sum())})
rows.append({"top_organizations": "single-source organizations", "sources": int((vc == 1).sum()), "share_of_348_sources": (vc == 1).sum() / 348,
             "statements": int(stmt_by_org[vc.index[vc == 1]].sum()), "share_of_1245_statements": stmt_by_org[vc.index[vc == 1]].sum() / Xv.sum()})
CONC = pd.DataFrame(rows).astype({c: "Int64" for c in ("sources_of_smallest_in_top", "organizations_with_that_count", "of_which_in_top")}); CONC.round(6).to_csv(os.path.join(OUT, "H4b_concentration.csv"), index=False)
say("- Concentration (no names): " + "; ".join(
    (f"top {r.top_organizations}" if r.top_organizations in (5, 10) else str(r.top_organizations))
    + f": {int(r.sources)} sources ({pct(r.share_of_348_sources)}), {int(r.statements)} statements ({pct(r.share_of_1245_statements)})"
    + (f", tie at the cut: {int(r.organizations_with_that_count)} organizations with {int(r.sources_of_smallest_in_top)} sources, {int(r.of_which_in_top)} inside" if r.top_organizations in (5, 10) else "")
    for _, r in CONC.iterrows()))
say(f"- Largest organization: {int(vc.iloc[0])} binding sources.")
say()

# ------------------------------------------------------------------ H4c
say("## H4c. Matched comparison on the four safeguards"); say()
rows = []
for sec, bd in PAIRS:
    m = GROUPS[sec]; X = B.loc[m, T29].astype(int); bset = BSETS[bd]
    Kb = KIN[KIN.arxiv_id.isin(bset)]; Cb = COD[COD.arxiv_id.isin(bset) & COD.principle.isin(SG)]
    for p in SG + ["four together"]:
        ps = SG if p == "four together" else [p]
        k = Kb[Kb.principle.isin(ps)]; c = Cb[Cb.principle.isin(ps)]
        nb = lambda q: k.loc[q, "arxiv_id"].nunique()
        rows.append({"sector": sec, "sector_sources": int(m.sum()), "benchmark_domain": bd, "matched_benchmarks": len(bset), "principle": p,
                     "pct_sources_stating": 100 * (X[ps].sum(axis=1) > 0).mean(), "statements": int(X[ps].values.sum()),
                     "bench_coded": c[c.level >= 1].arxiv_id.nunique(), "bench_central": c[c.level == 2].arxiv_id.nunique(),
                     "bench_T_both": nb((k.sonnet_class == "T") & (k.opus_class == "T")), "bench_T_either": nb((k.sonnet_class == "T") | (k.opus_class == "T")),
                     "bench_P_both": nb((k.sonnet_class == "P") & (k.opus_class == "P")), "bench_P_either": nb((k.sonnet_class == "P") | (k.opus_class == "P"))})
H4c = pd.DataFrame(rows); H4c.round(4).to_csv(os.path.join(OUT, "H4c_matched_safeguards.csv"), index=False)
for _, r in H4c.iterrows():
    say(f"- {r.sector} ({r.sector_sources} sources) vs {r.benchmark_domain} (n = {r.matched_benchmarks}); {r.principle}: stated in {r.pct_sources_stating:.1f}% of sources, "
        f"{r.statements} statements; benchmarks coded {r.bench_coded}, central {r.bench_central}, T both {r.bench_T_both}, T either {r.bench_T_either}, "
        f"P both {r.bench_P_both}, P either {r.bench_P_either}")
say()

# ------------------------------------------------------------------ H4d
say("## H4d. Rank correlation within matched pairs"); say()
rng = np.random.default_rng(582)


def corr(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); n = len(x)
    if np.ptp(x) == 0 or np.ptp(y) == 0: return np.nan, np.nan, np.nan, np.nan, 0
    r0 = stats.spearmanr(x, y).statistic; tau = stats.kendalltau(x, y).statistic; bs = []
    for _ in range(10000):
        i = rng.integers(0, n, n)
        if np.ptp(x[i]) > 0 and np.ptp(y[i]) > 0: bs.append(stats.spearmanr(x[i], y[i]).statistic)
    return r0, np.percentile(bs, 2.5), np.percentile(bs, 97.5), tau, len(bs)


rows = []
for sec, bd in [("all 348 binding", "all 202")] + PAIRS:
    dem = B.loc[GROUPS[sec], T29].sum()
    for bn, lev in (("central, any coder", 2), ("measured, any coder", 1)):
        bc = bench_counts(BSETS[bd], lev)
        r0, lo, hi, tau, nbs = corr(dem.values, bc.values)
        rows.append({"demand": sec, "sources": int(GROUPS[sec].sum()), "benchmarks": bd, "n_benchmarks": len(BSETS[bd]), "benchmark_count": bn,
                     "principles_with_count_gt0": int((bc > 0).sum()), "spearman": r0, "lo": lo, "hi": hi, "kendall_tau_b": tau, "bootstrap_used": nbs})
H4d = pd.DataFrame(rows); H4d.round(5).to_csv(os.path.join(OUT, "H4d_spearman_matched.csv"), index=False)
ref = H4d[H4d.demand == "all 348 binding"].set_index("benchmark_count").spearman
assert round(ref["central, any coder"], 2) == 0.66 and round(ref["measured, any coder"], 2) == 0.59
for _, r in H4d.iterrows():
    say(f"- {r.demand} ({r.sources}) vs {r.benchmarks} (n = {r.n_benchmarks}); {r.benchmark_count} (principles with a count above 0: {r.principles_with_count_gt0}): "
        f"Spearman {r.spearman:.2f} ({r.lo:.2f} to {r.hi:.2f}), Kendall {r.kendall_tau_b:.2f}")
say()

# ------------------------------------------------------------------ H4e
say("## H4e. Share of each sector's testable statements on principles central in few or no matched benchmarks"); say()
rng = np.random.default_rng(583); rows = []
for sec, bd in [("all 348 binding", "all 202")] + PAIRS:
    cm = bench_counts(BSETS[bd], 2)
    for g, ps in (("central in no matched benchmark", [p for p in T29 if cm[p] == 0]), ("central in at most 3 matched benchmarks", [p for p in T29 if cm[p] <= 3])):
        k, tot, sh, lo, hi, norg = org_boot(GROUPS[sec], ps, rng)
        rows.append({"sector": sec, "sources": int(GROUPS[sec].sum()), "organizations": norg, "benchmarks": bd, "n_benchmarks": len(BSETS[bd]), "group": g,
                     "principles_in_group": len(ps), "safeguards_in_group": int(sum(p in ps for p in SG)), "statements": k, "testable_statements": tot,
                     "share": sh, "lo": lo, "hi": hi})
H4e = pd.DataFrame(rows); H4e.round(6).to_csv(os.path.join(OUT, "H4e_matched_untested_share.csv"), index=False)
r = H4e[(H4e.sector == "all 348 binding")].set_index("group").share
assert round(100 * r["central in no matched benchmark"], 1) == 14.5 and round(100 * r["central in at most 3 matched benchmarks"], 1) == 61.3
for _, r in H4e.iterrows():
    say(f"- {r.sector} ({r.sources} sources, {r.organizations} organizations) vs {r.benchmarks} (n = {r.n_benchmarks}); {r.group} "
        f"({r.principles_in_group} principles, {r.safeguards_in_group} of the four safeguards): {r.statements} of {r.testable_statements} = {pct(r.share)} ({pct(r.lo)} to {pct(r.hi)})")
open(os.path.join(OUT, "58_log.txt"), "w").write("\n".join(LOG) + "\n")
