"""Sensitivity of the binding-demand figures (H5a to H5e), on the same coding as script 58. No model calls.

Everything below was fixed before the script was first run.

Common definitions (as in 58): normative physical-AI sources (2,018), binding by the small model's legal_force (348);
the 29 testable principles (index of results/followup2/G8_testable_demand_by_base.csv); statement = one testable
principle stated in one source; the four safeguards P017, P029, P015, P016; organization = D.org, an empty org being
its own organization; road vehicle = physical_ai_types contains "road_vehicle". Measures: share of testable statements
on the four safeguards ("share on the four"), percent of sources stating each safeguard and any of the four.
Intervals: 95%, from 2,000 bootstrap resamples of organizations (resampled organizations bring all their sources), as
in 58. Seeds: H5a 591 (bootstrap) and 592 (capping draws), H5b 593, H5c 594, H5d 595, H5e 596; one generator per
seed, used in the order the rows are written.

H5a  Leave out the largest organizations. "Largest" = most binding sources among the 348 (the same organizations are
     removed in the road-vehicle group; a within-road ranking is given as an extra row). Variants: (1) all; (2)
     without the 5 largest; (3) without the 10 largest, ties at the cut broken by sorted organization identifier (as in
     58), and the range of each measure over all ways of choosing the tied organizations; (4) each organization capped
     at 3 sources drawn at random: point value = mean over 200 draws; interval = 2,000 organization resamples, each with
     its own capping draw. For the 348 and for the road-vehicle group (132); sources and organizations left are given.
     For the road-vehicle group also the H4e figure: share of testable statements on principles central (level 2, any
     coder) in none of the 58 driving benchmarks (19 principles; 44.4% in H4e). (Added by amendment before the first
     run.)
H5b  Composition: each safeguard's share of the 1,245 statements; the share on the four with each one left out and
     with each pair left out (remaining safeguards' statements over the 1,245); rank of each safeguard among the 29 by
     number of binding sources (rank 1 = most; ties share the lowest rank); for comparison the share held by the four
     testable principles with the most binding statements and by the six testable principles central in the most
     benchmarks (G8.bench_central_any). Intervals for the comparison shares and the four.
H5c  Codebook review step: principles added (no draft_id in codebook_unified.json) and the three rewritten (P006,
     P020, P073, as in 57), among the 29 and among the four. Share on the four and Spearman (binding demand vs central,
     any coder; and measured, any coder) over the testable set without (a) the added, (b) the rewritten, (c) both;
     interval from 10,000 bootstrap resamples of principles (seed 594), resamples with a constant variable skipped.
H5d  Binding label. Double-read sources: first-pass legal_force of the small model (pass1/haiku, pass1/haiku_supp) and
     of the mid-sized model (pass1/sonnet, ...), restricted to the normative physical-AI sources. Bases: binding by the
     small model, by both, by the mid-sized model, by either. For each: sources, testable statements, share on the
     four, percent stating any of the four. No intervals (bases of about 20). Then, over all 2,018 normative physical-AI
     sources, the same measures for each of the four levels of the label, with intervals.
H5e  Unit of count: share on the four with each source counting a principle once (present definition) and with each
     organization counting a principle once (an organization states it if any of its binding sources does), for the 348
     and for the road-vehicle group, with intervals.

A second, independent recount of the headline rows of H5a and H5b starts from the raw tables (docs_groups.csv,
matrix_closed.csv) without analysis_common, and is asserted equal to the main path.

Run:  OPENBLAS_NUM_THREADS=2 python3 59_demand_sensitivity.py /home/user/work/tables [--work /home/user/work]
"""
import argparse, glob, itertools, json, os, sys
import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from analysis_common import load, RESULTS, STUDY

ap = argparse.ArgumentParser(); ap.add_argument("tables"); ap.add_argument("--work", default="/home/user/work"); args = ap.parse_args()
S = load(args.tables, layer="closed"); D, B = S.docs, S.B
OUT = os.path.join(RESULTS, "followup5"); os.makedirs(OUT, exist_ok=True)
LOG = []


def say(s=""):
    LOG.append(s); print(s, flush=True)


pct = lambda v: f"{100 * v:.1f}%"
G8 = pd.read_csv(os.path.join(RESULTS, "followup2", "G8_testable_demand_by_base.csv")).set_index("principle")
T29 = list(G8.index); assert len(T29) == 29
SG = ["P017", "P029", "P015", "P016"]
SGN = {"P017": "operating within defined conditions", "P029": "human can take back control", "P015": "fail-safe fallback", "P016": "emergency stop"}
norm = S.sets["normative"]; phys = norm & D.physical; bind = phys & (D.legal_force == "binding")
assert int(phys.sum()) == 2018 and int(bind.sum()) == 348
road = D.physical_ai_types.fillna("").astype(str).str.contains("road_vehicle")
ORG = D.org.fillna("").astype(str)
ORG = ORG.where(ORG != "", "_" + pd.Series(np.arange(len(D)), index=D.index).astype(str))
X348 = B.loc[bind, T29].astype(int)
assert int(X348.values.sum()) == 1245 and [int(X348[p].sum()) for p in SG] == [151, 108, 87, 56]
COD = pd.read_csv(os.path.join(STUDY, "benchmark_audit", "data", "benchmark_principle_codes.csv"), dtype={"arxiv_id": str})
INC = pd.read_csv(os.path.join(STUDY, "benchmark_audit", "data", "included.csv"), dtype={"arxiv_id": str})
DRV = set(INC.arxiv_id[INC.domain == "driving"]); assert len(DRV) == 58
cdrv = COD[(COD.level == 2) & COD.arxiv_id.isin(DRV)].groupby("principle").arxiv_id.nunique().reindex(T29).fillna(0)
NODRV = [p for p in T29 if cdrv[p] == 0]; assert len(NODRV) == 19
MEAS = ["share_four"] + [f"pct_{p}" for p in SG] + ["pct_any", "share_nodrive"]


def measures(X):
    """X: source-by-principle (T29) 0/1 frame. Returns the measures as a dict."""
    v = X.values; tot = v.sum(); j = [T29.index(p) for p in SG]; n = len(v)
    out = {"share_four": v[:, j].sum() / tot if tot else np.nan}
    for p, jj in zip(SG, j): out[f"pct_{p}"] = v[:, jj].mean() if n else np.nan
    out["pct_any"] = (v[:, j].sum(axis=1) > 0).mean() if n else np.nan
    jn = [T29.index(p) for p in NODRV]; out["share_nodrive"] = v[:, jn].sum() / tot if tot else np.nan
    return out


def org_resample(X, orgs, rng, nb=2000, cap=None):
    """Bootstrap of organizations. Each resampled organization brings all its sources (or a capped random subset)."""
    groups = [np.where(orgs == o)[0] for o in pd.unique(orgs)]; vals = []; V = X.values
    for _ in range(nb):
        pick = rng.integers(0, len(groups), len(groups)); rows = []
        for g in pick:
            gi = groups[g]
            if cap is not None and len(gi) > cap: gi = rng.choice(gi, cap, replace=False)
            rows.append(gi)
        vals.append(measures(pd.DataFrame(V[np.concatenate(rows)])))
    df = pd.DataFrame(vals)
    return {m: (np.nanpercentile(df[m], 2.5), np.nanpercentile(df[m], 97.5)) for m in MEAS}


def capped(X, orgs, rng, cap=3):
    keep = []
    for o in pd.unique(orgs):
        gi = np.where(orgs == o)[0]
        keep.append(gi if len(gi) <= cap else rng.choice(gi, cap, replace=False))
    return X.iloc[np.sort(np.concatenate(keep))]


# ranking of organizations (all 348), ties broken by sorted identifier
ob = ORG[bind]; vc = ob.value_counts(); vc = vc.sort_index(kind="stable").sort_values(ascending=False, kind="stable")


def top_sets(top, counts):
    """The top-n set with the sorted-identifier tie-break, and every alternative set from the tie at the cut."""
    cut = counts.iloc[top - 1]; sure = list(counts.index[counts > cut]); tied = list(counts.index[counts == cut]); need = top - len(sure)
    main = list(counts.index[:top])
    alts = [sure + list(c) for c in itertools.combinations(tied, need)]
    return main, alts, len(tied), need


# ------------------------------------------------------------------ H5a
say("## H5a. Leaving out the largest organizations"); say()
rng_b = np.random.default_rng(591); rng_c = np.random.default_rng(592); rows = []
for gname, gmask in (("all 348 binding", bind), ("road vehicle", bind & road)):
    variants = [("all", None, "overall")]
    for top in (5, 10): variants.append((f"without the {top} largest", top, "overall"))
    if gname == "road vehicle":
        for top in (5, 10): variants.append((f"without the {top} largest within road vehicle", top, "within"))
    variants.append(("capped at 3 sources per organization", "cap", None))
    for vname, top, rank_base in variants:
        if top == "cap":
            m = gmask; X = B.loc[m, T29].astype(int); o = ORG[m].values
            draws = pd.DataFrame([measures(capped(X, o, rng_c)) for _ in range(200)])
            pt = draws.mean().to_dict(); ci = org_resample(X, o, rng_b, cap=3)
            nsrc = int(sum(min(c, 3) for c in ORG[m].value_counts())); norg = ORG[m].nunique()
            r = {"group": gname, "variant": vname, "sources_left": nsrc, "organizations_left": norg, "tie_note": "mean over 200 draws"}
        else:
            counts = vc if rank_base in (None, "overall") else ORG[bind & road].value_counts().sort_index(kind="stable").sort_values(ascending=False, kind="stable")
            if top is None: drop, alts, ntied, need = [], [[]], 0, 0
            else: drop, alts, ntied, need = top_sets(top, counts)
            m = gmask & ~ORG.isin(drop); X = B.loc[m, T29].astype(int); o = ORG[m].values
            pt = measures(X); ci = org_resample(X, o, rng_b)
            alt_vals = pd.DataFrame([measures(B.loc[gmask & ~ORG.isin(a), T29].astype(int)) for a in alts])
            r = {"group": gname, "variant": vname, "sources_left": int(m.sum()), "organizations_left": int(len(pd.unique(o))),
                 "tie_note": (f"{ntied} tied at the cut, {need} chosen; {len(alts)} ways" if top else "")}
            for mm in MEAS: r[f"{mm}_tie_min"] = alt_vals[mm].min(); r[f"{mm}_tie_max"] = alt_vals[mm].max()
            r["sources_left_tie_range"] = f"{min(int((gmask & ~ORG.isin(a)).sum()) for a in alts)}-{max(int((gmask & ~ORG.isin(a)).sum()) for a in alts)}"
        for mm in MEAS: r[mm] = pt[mm]; r[f"{mm}_lo"], r[f"{mm}_hi"] = ci[mm]
        rows.append(r)
H5a = pd.DataFrame(rows); H5a.round(6).to_csv(os.path.join(OUT, "H5a_leave_out_largest.csv"), index=False)
for _, r in H5a.iterrows():
    s = (f"- {r.group}, {r.variant}: {r.sources_left} sources, {r.organizations_left} organizations; share on the four {pct(r.share_four)} "
         f"({pct(r.share_four_lo)} to {pct(r.share_four_hi)}); " + "; ".join(f"{p} {pct(r[f'pct_{p}'])} ({pct(r[f'pct_{p}_lo'])} to {pct(r[f'pct_{p}_hi'])})" for p in SG)
         + f"; any of four {pct(r.pct_any)} ({pct(r.pct_any_lo)} to {pct(r.pct_any_hi)})"
         + (f"; share on principles central in no driving benchmark (H4e) {pct(r.share_nodrive)} ({pct(r.share_nodrive_lo)} to {pct(r.share_nodrive_hi)})" if r.group == "road vehicle" else ""))
    if isinstance(r.tie_note, str) and "ways" in r.tie_note and not r.tie_note.endswith(" 1 ways"):
        s += (f". Tie: {r.tie_note}; range over the ways: share on the four {pct(r.share_four_tie_min)} to {pct(r.share_four_tie_max)}, "
              f"P029 {pct(r.pct_P029_tie_min)} to {pct(r.pct_P029_tie_max)}, no-driving share {pct(r.share_nodrive_tie_min)} to {pct(r.share_nodrive_tie_max)}, any {pct(r.pct_any_tie_min)} to {pct(r.pct_any_tie_max)}, sources left {r.sources_left_tie_range}")
    say(s)
say()

# ------------------------------------------------------------------ H5b
say("## H5b. Composition and grouping of the four safeguards"); say()
rng = np.random.default_rng(593); tot = int(X348.values.sum()); O = X348.groupby(ORG[bind].values).sum(); Ov = O.values
idx = rng.integers(0, len(Ov), size=(2000, len(Ov)))


def share_ci(ps):
    j = [T29.index(p) for p in ps]; k = int(X348[ps].values.sum())
    bs = np.array([Ov[i][:, j].sum() / Ov[i].sum() for i in idx])
    return k, k / tot, np.percentile(bs, 2.5), np.percentile(bs, 97.5)


cnt = X348.sum(); rank = cnt.rank(ascending=False, method="min").astype(int)
top4 = list(cnt.sort_values(ascending=False, kind="stable").index[:4])
c6 = list(G8.bench_central_any.sort_values(ascending=False, kind="stable").index[:6])
assert G8.bench_central_any[c6].min() > G8.bench_central_any.drop(c6).max()
rows = []
for p in SG:
    k, sh, lo, hi = share_ci([p]); rows.append({"block": "each safeguard", "set": f"{p} {SGN[p]}", "principles": p, "statements": k, "share": sh, "lo": lo, "hi": hi,
                                                "rank_among_29_by_sources": int(rank[p])})
k, sh, lo, hi = share_ci(SG); rows.append({"block": "the four", "set": "all four", "principles": "|".join(SG), "statements": k, "share": sh, "lo": lo, "hi": hi})
for n_out in (1, 2):
    for out in itertools.combinations(SG, n_out):
        ps = [p for p in SG if p not in out]; k, sh, lo, hi = share_ci(ps)
        rows.append({"block": f"leave {n_out} out", "set": "without " + " and ".join(out), "principles": "|".join(ps), "statements": k, "share": sh, "lo": lo, "hi": hi})
for lab, ps in (("four testable principles with the most binding statements", top4), ("six testable principles central in the most benchmarks", c6)):
    k, sh, lo, hi = share_ci(ps); rows.append({"block": "comparison", "set": lab, "principles": "|".join(ps), "statements": k, "share": sh, "lo": lo, "hi": hi})
H5b = pd.DataFrame(rows); H5b.round(6).to_csv(os.path.join(OUT, "H5b_composition.csv"), index=False)
assert [int(rank[p]) for p in SG] == [1, 5, 6, 10], [int(rank[p]) for p in SG]
for _, r in H5b.iterrows():
    say(f"- {r.block}: {r.set} ({r.principles}): {r.statements} of {tot} = {pct(r.share)} ({pct(r.lo)} to {pct(r.hi)})"
        + (f"; rank {int(r.rank_among_29_by_sources)} of 29 by binding sources" if r.block == "each safeguard" else ""))
say("Ranks 1, 5, 6, 10 confirmed (asserted). Shares of a set of principles depend on how finely the codebook divides them: "
    "a principle split in two, or two merged, changes the count of statements of the set.")
say()

# ------------------------------------------------------------------ H5c
say("## H5c. Principles added or rewritten in the codebook review step"); say()
cb = {p["id"]: p for p in json.load(open(os.path.join(STUDY, "codebook_unified.json")))["principles"]}
ADDED = sorted(p for p in cb if not cb[p].get("draft_id")); REWR = ["P006", "P020", "P073"]; assert len(ADDED) == 10
say(f"Added (10): {', '.join(ADDED)}; among the 29: {', '.join(p for p in ADDED if p in T29)}; among the four: {', '.join(p for p in ADDED if p in SG) or 'none'}.")
say(f"Rewritten (3): {', '.join(REWR)}; among the 29: {', '.join(p for p in REWR if p in T29)}; among the four: {', '.join(p for p in REWR if p in SG) or 'none'}.")
rng = np.random.default_rng(594)


def spear(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); n = len(x); r0 = stats.spearmanr(x, y).statistic; bs = []
    for _ in range(10000):
        i = rng.integers(0, n, n)
        if np.ptp(x[i]) > 0 and np.ptp(y[i]) > 0: bs.append(stats.spearmanr(x[i], y[i]).statistic)
    return r0, np.percentile(bs, 2.5), np.percentile(bs, 97.5)


rows = []
for lab, drop in (("none removed", []), ("without the added", ADDED), ("without the rewritten", REWR), ("without added and rewritten", ADDED + REWR)):
    t = [p for p in T29 if p not in drop]; Xt = X348[t]; k = int(Xt[SG].values.sum()); tt = int(Xt.values.sum())
    r = {"variant": lab, "testable": len(t), "removed_from_29": "|".join(p for p in drop if p in T29), "statements": tt, "statements_four": k, "share_four": k / tt}
    for bn, col in (("central", "bench_central_any"), ("measured", "bench_measuring_any")):
        r[f"spearman_{bn}"], r[f"spearman_{bn}_lo"], r[f"spearman_{bn}_hi"] = spear(Xt.sum().values, G8.loc[t, col].values)
    rows.append(r)
H5c = pd.DataFrame(rows); H5c.round(5).to_csv(os.path.join(OUT, "H5c_review_step.csv"), index=False)
assert round(H5c.spearman_central[0], 2) == 0.66 and round(H5c.spearman_measured[0], 2) == 0.59
for _, r in H5c.iterrows():
    say(f"- {r.variant} ({r.testable} testable; removed {r.removed_from_29 or 'none'}): share on the four {r.statements_four} of {r.statements} = {pct(r.share_four)}; "
        f"Spearman central {r.spearman_central:.2f} ({r.spearman_central_lo:.2f} to {r.spearman_central_hi:.2f}), measured {r.spearman_measured:.2f} "
        f"({r.spearman_measured_lo:.2f} to {r.spearman_measured_hi:.2f})")
say()

# ------------------------------------------------------------------ H5d
say("## H5d. The binding label"); say()
lab = {}
for nm in ("haiku", "sonnet"):
    R = {}
    for dd in (f"pass1/{nm}_supp", f"pass1/{nm}"):
        for f in glob.glob(os.path.join(args.work, dd, "*.json")):
            j = json.load(open(f)); R[j["key"]] = j["annotation"].get("legal_force", "")
    lab[nm] = R
both_read = sorted(set(lab["haiku"]) & set(lab["sonnet"])); assert len(both_read) == 460
ks = [k for k in both_read if k in phys.index and phys[k]]; assert len(ks) == 156
h = pd.Series({k: lab["haiku"][k] == "binding" for k in ks}); s = pd.Series({k: lab["sonnet"][k] == "binding" for k in ks})
assert (h == (D.loc[ks, "legal_force"] == "binding")).all()
rows = []
for nm, sel in (("small model", h), ("both", h & s), ("mid-sized model", s), ("either", h | s)):
    kk = sel.index[sel]; m = measures(B.loc[kk, T29].astype(int))
    rows.append({"base": "double-read sample (156)", "label": f"binding by {nm}", "sources": len(kk), "organizations": ORG[kk].nunique(),
                 "testable_statements": int(B.loc[kk, T29].values.sum()), "statements_four": int(B.loc[kk, SG].values.sum()), **m})
assert [r["sources"] for r in rows] == [23, 18, 19, 24]
rng = np.random.default_rng(595)
for lv in ("binding", "voluntary", "draft_or_proposed", "not_applicable"):
    msk = phys & (D.legal_force == lv); X = B.loc[msk, T29].astype(int); m = measures(X); ci = org_resample(X, ORG[msk].values, rng)
    rows.append({"base": "all normative physical-AI (2,018)", "label": lv, "sources": int(msk.sum()), "organizations": ORG[msk].nunique(),
                 "testable_statements": int(X.values.sum()), "statements_four": int(X[SG].values.sum()), **m,
                 "share_four_lo": ci["share_four"][0], "share_four_hi": ci["share_four"][1], "pct_any_lo": ci["pct_any"][0], "pct_any_hi": ci["pct_any"][1]})
H5d = pd.DataFrame(rows); H5d.round(6).to_csv(os.path.join(OUT, "H5d_binding_label.csv"), index=False)
for _, r in H5d.iterrows():
    ci_s = f" ({pct(r.share_four_lo)} to {pct(r.share_four_hi)})" if pd.notna(r.get("share_four_lo")) else ""
    ci_a = f" ({pct(r.pct_any_lo)} to {pct(r.pct_any_hi)})" if pd.notna(r.get("pct_any_lo")) else ""
    say(f"- {r.base}, {r.label}: {r.sources} sources, {r.organizations} organizations, {r.testable_statements} testable statements; "
        f"share on the four {r.statements_four} = {pct(r.share_four)}{ci_s}; any of four {pct(r.pct_any)}{ci_a}; P029 {pct(r.pct_P029)}")
say()

# ------------------------------------------------------------------ H5e
say("## H5e. Unit of count: source-principle pairs against organization-principle pairs"); say()
rng = np.random.default_rng(596); rows = []
for gname, gmask in (("all 348 binding", bind), ("road vehicle", bind & road)):
    X = B.loc[gmask, T29].astype(int); o = ORG[gmask].values; Og = X.groupby(o).max(); j = [T29.index(p) for p in SG]
    Ogv = Og.values; ii = rng.integers(0, len(Ogv), size=(2000, len(Ogv)))
    Os = X.groupby(o).sum().values
    for unit, M_ in (("source", Os), ("organization", Ogv)):
        bs = np.array([M_[i][:, j].sum() / M_[i].sum() for i in ii])
        rows.append({"group": gname, "unit": unit, "units": len(X) if unit == "source" else len(Og), "pairs": int(M_.sum()), "pairs_four": int(M_[:, j].sum()),
                     "share_four": M_[:, j].sum() / M_.sum(), "lo": np.percentile(bs, 2.5), "hi": np.percentile(bs, 97.5)})
H5e = pd.DataFrame(rows); H5e.round(6).to_csv(os.path.join(OUT, "H5e_unit_of_count.csv"), index=False)
for _, r in H5e.iterrows():
    say(f"- {r.group}, each {r.unit} counts a principle once ({r.units} {r.unit}s): {r.pairs_four} of {r.pairs} pairs = {pct(r.share_four)} ({pct(r.lo)} to {pct(r.hi)})")
say()

# ------------------------------------------------------------------ independent recount
say("## Independent recount of the headline rows of H5a and H5b (from the raw tables, without analysis_common)"); say()


def recount():
    d = pd.read_csv(os.path.join(args.tables, "docs_groups.csv"), low_memory=False, keep_default_na=False).set_index("key")
    mx = pd.read_csv(os.path.join(args.tables, "matrix_closed.csv")).set_index("key")
    tf = lambda c: d[c].astype(str).str.lower().isin(["true", "1", "1.0"])
    ok = (d["set"] != "supplement") & d.index.isin(mx.index) & tf("usable") & ~tf("is_duplicate") & tf("physical")
    mx = mx.reindex(d.index).fillna(0)
    ids = [p["id"] for p in json.load(open(os.path.join(STUDY, "codebook_unified.json")))["principles"]]
    ok &= (mx[ids] > 0).any(axis=1)
    b = ok & (d.legal_force == "binding"); x = (mx.loc[b, T29] > 0).astype(int)
    org = d.loc[b, "org"].astype(str); org = org.where(org != "", "_" + org.index.to_series())
    out = {"n": int(b.sum()), "share_four": x[SG].values.sum() / x.values.sum(),
           "road_P029": x.loc[d.loc[b, "physical_ai_types"].astype(str).str.contains("road_vehicle"), "P029"].mean()}
    big5 = org.value_counts().sort_index().sort_values(ascending=False, kind="stable").index[:5]
    y = x[~org.isin(big5)]; out["without5_share_four"] = y[SG].values.sum() / y.values.sum(); out["without5_any"] = (y[SG].sum(axis=1) > 0).mean()
    out["parts"] = [x[p].sum() / x.values.sum() for p in SG]
    return out


rc = recount(); a0 = H5a[(H5a.group == "all 348 binding")].set_index("variant")
assert rc["n"] == 348
assert abs(rc["share_four"] - a0.loc["all", "share_four"]) < 1e-12 and abs(rc["without5_share_four"] - a0.loc["without the 5 largest", "share_four"]) < 1e-12
assert abs(rc["without5_any"] - a0.loc["without the 5 largest", "pct_any"]) < 1e-12
assert abs(rc["road_P029"] - H5a[(H5a.group == "road vehicle") & (H5a.variant == "all")].pct_P029.iloc[0]) < 1e-12
assert np.allclose(rc["parts"], H5b[H5b.block == "each safeguard"].share.values)
say(f"Recount done from docs_groups.csv and matrix_closed.csv by a separate function: 348 binding sources; share on the four {pct(rc['share_four'])}; "
    f"road-vehicle P029 {pct(rc['road_P029'])}; without the 5 largest: share {pct(rc['without5_share_four'])}, any of four {pct(rc['without5_any'])}; "
    f"parts {', '.join(pct(v) for v in rc['parts'])}. All equal to the main path (asserted).")
open(os.path.join(OUT, "59_log.txt"), "w").write("\n".join(LOG) + "\n")
