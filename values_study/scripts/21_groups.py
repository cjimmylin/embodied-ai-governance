"""Who says what: prevalence and distinctiveness of every principle by a grouping variable.

    python3 21_groups.py --by voice [--layer closed|open] [--tables DIR] [--set normative|plus_normative|...]

For each group g of the chosen variable and each principle p, among the chosen source set:
  1. prevalence (n, k, share, Wilson interval; no share for groups under 15 sources, groups under 5 left out);
  2. g against all other groups (odds_table: difference in points, log odds ratio, Fisher p, BH q);
  3. share-of-voice distinctiveness: weighted log-odds ratio with an informative Dirichlet prior (Monroe, Colaresi and
     Quinn 2008) on counts of principle mentions, g against the rest, prior = pooled distribution scaled to PRIOR
     pseudo-counts (z-score);
  4. adjusted comparison (groups with >= 30 sources, principles expressed by >= 20 sources): binomial GLM
     expressed ~ C(group, Sum) + physical + log(text_words) + C(period) + C(form6), SE clustered by host; each group's
     coefficient is its log odds ratio against the average group; fits that fail or separate fall back to step 2;
  5. "what this group adds": most distinctive and most under-represented principles, contribution ratios >= 2, and
     principles that at least 5 of its sources and fewer than 5 sources outside it express.
The voice run also writes two contrasts: industry against government + regulator, and academia + think tank against
everyone else except news media and other.

Writes to results/<layer>/groups_<by>/: prevalence.csv, versus_rest.csv (steps 2-4 in one table), adds_top.csv,
adds_contribution.csv, adds_nearly_absent.csv, group_sizes.csv, (voice) contrast_*.csv, heatmaps (prevalence all
principles, prevalence top 40, z top 40) as PNG and PDF, and groups_<by>_summary.md.
The other analysis scripts of this series import the helpers defined here (fightin_words, cluster_logit, heatmap...).
"""
import argparse, os, textwrap, warnings
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):  # small models; extra threads only contend on a busy machine
    os.environ.setdefault(_v, "1")


import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import patsy
import statsmodels.api as sm
from scipy import stats
import statsmodels.formula.api as smf
from analysis_common import load, wilson, odds_table, bh, VOICE_ORDER, THIN, PERIOD_ORDER, RESULTS

plt.rcParams.update({"font.size": 7, "axes.titlesize": 8, "axes.labelsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "legend.fontsize": 7, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
MM = 1 / 25.4
PRIOR = 300
BLUE, ORANGE, GREY = "#0072B2", "#E69F00", "#999999"
FORM6 = {"law_or_regulation": "law", "bill_or_draft_law": "law", "treaty_or_international_instrument": "law", "court_decision": "law",
         "strategy_or_plan": "policy", "policy_or_white_paper": "policy", "declaration_or_statement": "policy",
         "guideline_or_code": "guidance", "principles_or_ethics_framework": "guidance", "technical_standard": "guidance",
         "academic_paper": "academic", "report": "report", "submission_or_testimony": "report",
         "news_or_press_release": "news or commentary", "commentary_or_blog": "news or commentary"}
DEFAULT_SET = {"voice": "plus_normative", "role": "plus_normative"}


# ---------------------------------------------------------------- shared helpers (also used by 20, 23 and 24)
def outdir(layer, sub=""):
    d = os.path.join(RESULTS, layer, sub); os.makedirs(d, exist_ok=True); return d


def savefig(fig, path):
    fig.savefig(path + ".png", dpi=200, bbox_inches="tight"); fig.savefig(path + ".pdf", bbox_inches="tight"); plt.close(fig)


def form6(D):
    return D.document_form.map(FORM6).fillna("web page or other")


def covariates(D):
    """Covariates of the adjusted models: physical, log words, period (with undated), collapsed document form, host."""
    w = D.text_words.where(D.text_words > 0)
    return pd.DataFrame({"physical": D.physical.astype(int), "logw": np.log(w.fillna(w.median())),
                         "period": D.period.replace("", "undated"), "form": form6(D), "host": D.host}, index=D.index)


def prevalence(B, groups, ids, min_share=15):
    """Long table group x principle: n, k, share, lo, hi (share blank for groups under min_share sources)."""
    rows = []
    for g, idx in groups.items():
        n = len(idx); k = B.loc[idx, ids].sum().values
        p, lo, hi = wilson(k, n)
        small = n < min_share
        rows.append(pd.DataFrame({"group": g, "principle": ids, "n": n, "k": k, "share": np.where(small, np.nan, p),
                                  "lo": np.where(small, np.nan, lo), "hi": np.where(small, np.nan, hi)}))
    return pd.concat(rows, ignore_index=True)


def fightin_words(k_g, k_r, prior=PRIOR):
    """Weighted log-odds ratio with informative Dirichlet prior; k_g, k_r = mention counts per principle. Returns z."""
    k_g, k_r = np.asarray(k_g, float), np.asarray(k_r, float)
    a = prior * (k_g + k_r + 0.01) / (k_g + k_r + 0.01).sum(); a0 = a.sum()
    n_g, n_r = k_g.sum(), k_r.sum()
    d = np.log((k_g + a) / (n_g + a0 - k_g - a)) - np.log((k_r + a) / (n_r + a0 - k_r - a))
    return d / np.sqrt(1 / (k_g + a) + 1 / (k_r + a))


def cluster_logit(formula, data, cluster, focus=""):
    """Binomial GLM with host-clustered SE. `formula` is a formula string ("y ~ ...") or a (y, design matrix) pair.
    Returns (result, "") or (None, reason) if the fit fails or the terms whose names start with `focus` separate
    (separation of other covariates, e.g. a small level with no events, is tolerated)."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            model = smf.glm(formula, data, family=sm.families.Binomial()) if isinstance(formula, str) else sm.GLM(*formula, family=sm.families.Binomial())
            r = model.fit(cov_type="cluster", cov_kwds={"groups": data[cluster].astype("category").cat.codes.values}, maxiter=100)
        f = [n for n in r.params.index if n.startswith(focus)]
        if not np.all(np.isfinite(r.bse[f])) or np.abs(r.params[f]).max() > 12 or r.bse[f].max() > 50:
            return None, "separation"
        return r, ""
    except Exception as e:  # perfect separation, singular matrix
        return None, type(e).__name__


def principle_order(S, ids=None):
    """Principle ids in codebook order (families in order)."""
    fam_rank = {f["id"]: i for i, f in enumerate(S.cb["families"])}
    ids = ids or S.ids
    return sorted(ids, key=lambda i: (fam_rank[S.family[i]], S.ids.index(i)))


def heatmap(S, mat, path, title, cmap="Blues", vmin=0, vmax=None, center=False, cbar_label="share of sources", col_n=None):
    """Principle (rows, codebook order, family bands) by group (columns) heatmap."""
    ids = principle_order(S, list(mat.index))
    mat = mat.loc[ids]
    h = max(60, 3.2 * len(ids) + 25) * MM
    fig, ax = plt.subplots(figsize=(max(90, 9 * mat.shape[1] + 95) * MM, h))
    vmax = vmax if vmax is not None else np.nanmax(mat.values)
    im = ax.imshow(mat.values.astype(float), aspect="auto", cmap=cmap, vmin=-vmax if center else vmin, vmax=vmax, interpolation="nearest")
    ax.set_yticks(range(len(ids))); ax.set_yticklabels([S.name[i] for i in ids])
    cols = [str(c).replace("_", " ") + (f" ({col_n[c]})" if col_n is not None else "") for c in mat.columns]
    ax.set_xticks(range(mat.shape[1])); ax.set_xticklabels(cols, rotation=60, ha="right")
    fams = [S.family[i] for i in ids]
    for j in range(1, len(ids)):
        if fams[j] != fams[j - 1]: ax.axhline(j - .5, color="black", lw=.6)
    starts = [j for j in range(len(ids)) if j == 0 or fams[j] != fams[j - 1]]
    for j in starts:
        ax.annotate(S.fam_name[fams[j]], xy=(1.01, j - .4), xycoords=("axes fraction", "data"), va="top", fontsize=6.5, color="#333333", annotation_clip=False)
    ax.set_xticks(np.arange(-.5, mat.shape[1]), minor=True); ax.tick_params(which="minor", length=0)
    ax.spines[:].set_visible(False)
    cb = fig.colorbar(im, ax=ax, location="top", fraction=0.6 / len(ids), pad=0.4 / len(ids) + .005, shrink=.4, anchor=(0, 0)); cb.set_label(cbar_label)
    fig.subplots_adjust(top=1 - 4 * MM / h, bottom=min(.3, 40 * MM / h))
    fig.text(0.01, cb.ax.get_position().y1 + 9 * MM / h, textwrap.fill(title, 110), ha="left", va="bottom", fontsize=8)
    savefig(fig, path)


def most_variable(prev, ids, k=40):
    """The k principles whose share varies most across the reported groups."""
    v = prev.dropna(subset=["share"]).groupby("principle").share.var().reindex(ids).fillna(0)
    return list(v.sort_values(ascending=False).index[:k])


def group_names(S, ids):
    return pd.DataFrame({"principle": ids, "name": [S.name[i] for i in ids], "family": [S.fam_name[S.family[i]] for i in ids],
                         "scope": [S.scope[i] for i in ids]})


def write_csv(df, path):
    df.to_csv(path, index=False, float_format="%.4g")


# ---------------------------------------------------------------- grouping variables
def group_series(S, by, base):
    D = S.docs[base]
    if by == "country":
        counts = D.iso2.value_counts()
        keep = set(counts[counts >= 40].index) | {"EU", "INT"}
        keep.discard("")
        return D.iso2.where(D.iso2.isin(keep), "other countries"), list(counts[counts.index.isin(keep)].index) + ["other countries"]
    if by == "language_group":
        g = np.where(D.language.eq("en"), "English", np.where(D.language.eq(""), "", "other languages"))
        return pd.Series(g, index=D.index), ["English", "other languages"]
    g = D[by].astype(str)
    if by == "voice": order = VOICE_ORDER
    elif by == "income": order = ["High income", "Upper middle income", "Lower middle income", "Low income", "International"]
    else: order = list(g[g != ""].value_counts().index)
    return g, [o for o in order if o in set(g)]


def adjusted(S, B, g, groups, ids, base, by):
    """Step 4: sum-coded group effects from host-clustered logistic regressions, one per principle."""
    X = covariates(S.docs.loc[base]); X["grp"] = g
    X = X[X.grp.isin(groups)]
    sizes = X.grp.value_counts()
    big = [x for x in groups if sizes.get(x, 0) >= 30]
    X = X[X.grp.isin(big)]
    terms = ["C(grp, Sum)"] + (["physical"] if by != "physical" else []) + ["logw", "C(period)"] + (["C(form)"] if by not in ("document_form", "legal_force") else [])
    X["grp"] = pd.Categorical(X.grp, categories=big)
    full = patsy.dmatrix(" + ".join(terms), X, return_type="dataframe")  # built once; rebuilt only when groups drop out
    rows = []
    for p in ids:
        y = B.loc[X.index, p]
        if y.sum() < 20 or len(big) < 2: continue
        # a group in which no source (or every source) expresses p is left out of the fit, so it cannot shift the average
        kg = y.groupby(X.grp).agg(["sum", "size"])
        fit = [x for x in big if 0 < kg.loc[x, "sum"] < kg.loc[x, "size"]]
        rows += [{"group": x, "principle": p, "adj_status": "separation (no or all sources)"} for x in big if x not in fit]
        if len(fit) < 2: continue
        Xp = X[X.grp.isin(fit)].copy()
        Xp["grp"] = pd.Categorical(Xp.grp.astype(str), categories=fit)  # sum coding drops the last level in this order
        dm = full if fit == big else patsy.dmatrix(" + ".join(terms), Xp, return_type="dataframe")
        r, why = cluster_logit((y.loc[Xp.index], dm), Xp, "host", focus="logw")
        names = [f"C(grp, Sum)[S.{x}]" for x in fit[:-1]]
        for j, x in enumerate(fit):
            if r is None:
                rows.append({"group": x, "principle": p, "adj_status": why}); continue
            if j < len(fit) - 1:
                b, v = r.params[names[j]], r.cov_params().loc[names[j], names[j]]
            else:  # last level: minus the sum of the others
                b = -r.params[names].sum(); v = r.cov_params().loc[names, names].values.sum()
            se = np.sqrt(v) if v > 0 else np.nan; z = b / se
            if not np.isfinite(se) or abs(b) > 12 or se > 50:
                rows.append({"group": x, "principle": p, "adj_status": "separation"}); continue
            rows.append({"group": x, "principle": p, "adj_status": "ok", "adj_or": np.exp(b), "adj_lo": np.exp(b - 1.96 * se),
                         "adj_hi": np.exp(b + 1.96 * se), "adj_p": 2 * stats.norm.sf(abs(z))})
    A = pd.DataFrame(rows, columns=["group", "principle", "adj_status", "adj_or", "adj_lo", "adj_hi", "adj_p"])
    A["adj_q"] = bh(A.adj_p.values)
    return A


def versus_rest(S, B, g, groups, ids):
    """Steps 2 and 3 for every group against all other groups in the set."""
    out = []
    for x in groups:
        a = g == x; r = (g != x) & g.isin(groups)
        if a.sum() < 5: continue
        t = odds_table(B, a.reindex(B.index, fill_value=False), r.reindex(B.index, fill_value=False), ids)
        t["fw_z"] = fightin_words(t.k_a, t.k_b)
        out.append(t.assign(group=x))
    V = pd.concat(out, ignore_index=True)
    V["q"] = bh(V.p.values)  # BH across the whole table
    return V


def notable(t, lor="log_odds_ratio"):
    return (t.q < 0.05) & ((t.diff_pp.abs() >= 5) | (t[lor].abs() >= np.log(1.5)))


def adds(S, B, g, groups, ids, V, n_norm):
    """Step 5: what each group adds."""
    top, contrib, absent = [], [], []
    K = B.loc[g.index, ids].sum()
    for x in groups:
        t = V[V.group == x].set_index("principle").reindex(ids).reset_index()
        if t.group.isna().all(): continue
        pos = t[(t.q < .05) & (t.k_a >= 5) & (t.fw_z > 0)].nlargest(10, "fw_z").assign(direction="distinctive")
        neg = t[(t.q < .05) & (t.fw_z < 0)].nsmallest(5, "fw_z").assign(direction="under-represented")
        top.append(pd.concat([pos, neg]))
        n_share = n_norm[x] / n_norm.sum()
        c = pd.DataFrame({"group": x, "principle": ids, "k_group": t.k_a.values, "k_all": K.values})
        c["share_of_expressing"] = c.k_group / c.k_all.replace(0, np.nan); c["share_of_sources"] = n_share
        c["contribution_ratio"] = c.share_of_expressing / n_share
        contrib.append(c[(c.contribution_ratio >= 2) & (c.k_group >= 5)])
        c = c.assign(k_outside=c.k_all - c.k_group)
        absent.append(c[(c.k_outside < 5) & (c.k_group >= 5)][["group", "principle", "k_group", "k_outside"]])
    cat = lambda L: pd.concat(L, ignore_index=True) if L else pd.DataFrame()
    return cat(top), cat(contrib), cat(absent)


def contrast(S, B, a, b, ids, label):
    t = odds_table(B, a, b, ids); t["fw_z"] = fightin_words(t.k_a, t.k_b); t["notable"] = notable(t)
    t = group_names(S, ids).merge(t, on="principle")
    t = pd.concat([t.nlargest(15, "diff_pp").assign(direction=f"more in {label[0]}"),
                   t.nsmallest(15, "diff_pp").assign(direction=f"more in {label[1]}")])
    return t


def describe_top(S, T, x, k=5):
    t = T[(T.group == x) & (T.direction == "distinctive")].head(k)
    return "; ".join(f"{S.name[p]} ({100 * s:.0f}% vs {100 * r:.0f}%)" for p, s, r in zip(t.principle, t.share_a, t.share_b)) or "none notable"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--by", required=True, choices=["voice", "role", "wb_region", "north_south", "income", "country", "legal_force",
                                                    "document_form", "jurisdiction_level", "stance", "language_group"])
    ap.add_argument("--layer", default="closed", choices=["closed", "open"])
    ap.add_argument("--tables", default="/home/user/work/tables")
    ap.add_argument("--set", default=None)
    a = ap.parse_args()
    S = load(a.tables, a.layer)
    setname = a.set or DEFAULT_SET.get(a.by, "normative")
    base = S.sets[setname]
    out = outdir(a.layer, f"groups_{a.by}"); pre = os.path.join(out, "")
    g_all, groups = group_series(S, a.by, base)
    g = g_all[g_all.isin(groups)]
    sizes = g.value_counts()
    groups = [x for x in groups if sizes.get(x, 0) >= 5]
    g = g[g.isin(groups)]
    B, ids = S.B.loc[g.index], S.ids
    label = ("main corpus plus supplementary documents" if setname.startswith("plus") else "main corpus") + f", set '{setname}'"

    # group sizes, share normative within the wider set, supplementary sources
    wider = S.sets["plus" if setname.startswith("plus") else "main"]
    gw, _ = group_series(S, a.by, wider)
    Z = pd.DataFrame({"group": groups, "n": [int(sizes[x]) for x in groups],
                      "n_in_wider_set": [int((gw == x).sum()) for x in groups],
                      "n_supplementary": [int(S.docs.loc[g.index[g == x], "is_supplement"].sum()) for x in groups],
                      "n_hosts": [S.docs.loc[g.index[g == x], "host"].nunique() for x in groups]})
    Z["share_normative"] = Z.n / Z.n_in_wider_set
    write_csv(Z, pre + "group_sizes.csv")

    prev = prevalence(B, {x: g.index[g == x] for x in groups}, ids)
    prev = prev.merge(group_names(S, ids), on="principle")
    # organisation level: a host expresses a principle if any of its sources in the set does
    H = B[ids].groupby([g.rename("grp"), S.docs.loc[g.index, "host"]]).max()
    org = H.groupby(level=0).agg(["sum", "count"])
    prev["org_n"] = [org.loc[x, (p, "count")] for x, p in zip(prev.group, prev.principle)]
    prev["org_share"] = [org.loc[x, (p, "sum")] / org.loc[x, (p, "count")] for x, p in zip(prev.group, prev.principle)]
    prev.loc[prev.n < 15, "org_share"] = np.nan
    write_csv(prev, pre + "prevalence.csv")

    V = versus_rest(S, B, g, groups, ids)
    A = adjusted(S, B, g, groups, ids, g.index, a.by)
    V = V.merge(A, on=["group", "principle"], how="left")
    V["adj_status"] = V.adj_status.fillna("not fitted (fewer than 30 sources or 20 expressing)")
    V["notable"] = notable(V)
    V = group_names(S, ids).merge(V, on="principle")
    write_csv(V[["group", "principle", "name", "family", "scope", "n_a", "k_a", "share_a", "n_b", "k_b", "share_b", "diff_pp",
                 "log_odds_ratio", "se", "p", "q", "notable", "fw_z", "adj_status", "adj_or", "adj_lo", "adj_hi", "adj_p", "adj_q"]]
              .rename(columns={"n_a": "n", "k_a": "k", "share_a": "share", "n_b": "n_rest", "k_b": "k_rest", "share_b": "share_rest"}),
              pre + "versus_rest.csv")

    T, C, N = adds(S, B, g, groups, ids, V, sizes)
    for df, name in ((T, "adds_top"), (C, "adds_contribution"), (N, "adds_nearly_absent")):
        if not df.empty: df = df.merge(group_names(S, ids), on="principle")
        write_csv(df, pre + name + ".csv")

    # figures
    rep = [x for x in groups if sizes[x] >= 15]
    P = prev[prev.group.isin(rep)].pivot(index="principle", columns="group", values="share")[rep]
    coln = sizes.to_dict()
    ttl = f"Share of sources expressing each principle, by {a.by.replace('_', ' ')} ({label}; n per group)"
    heatmap(S, P, pre + "heatmap_prevalence_all", ttl, col_n=coln)
    top40 = most_variable(prev[prev.group.isin(rep)], ids)
    heatmap(S, P.loc[top40], pre + "heatmap_prevalence_top40", ttl.replace("each principle", "the 40 most variable principles"), col_n=coln)
    Zm = V[V.group.isin(rep)].pivot(index="principle", columns="group", values="fw_z")[rep].clip(-6, 6)
    heatmap(S, Zm.loc[top40], pre + "heatmap_z_top40", f"Distinctiveness of each group against the rest (z, weighted log odds, clipped at 6), by {a.by.replace('_', ' ')}",
            cmap="RdBu_r", vmax=6, center=True, cbar_label="z (blue: under-represented, red: over-represented)", col_n=coln)

    # voice contrasts
    extra = []
    if a.by == "voice":
        ind, gov = g == "industry", g.isin(["government", "regulator"])
        aca = g.isin(["academia", "think tank"]); prac = ~aca & ~g.isin(["news media", "other"])
        for (ma, mb), lab, f in (((ind, gov), ("industry", "government and regulators"), "contrast_industry_vs_government"),
                                 ((aca, prac), ("academia and think tanks", "practitioners"), "contrast_academia_vs_practitioners")):
            t = contrast(S, B, ma, mb, ids, lab)
            write_csv(t, pre + f + ".csv")
            more = t[t.direction.str.endswith(lab[0]) & t.notable].head(6); less = t[t.direction.str.endswith(lab[1]) & t.notable].head(6)
            extra.append(f"- **{lab[0]} (n={int(ma.sum())}) versus {lab[1]} (n={int(mb.sum())})**: more often in {lab[0]}: "
                         + ("; ".join(f"{n} ({100 * x:.0f}% vs {100 * y:.0f}%)" for n, x, y in zip(more.name, more.share_a, more.share_b)) or "none notable")
                         + f". More often in {lab[1]}: "
                         + ("; ".join(f"{n} ({100 * x:.0f}% vs {100 * y:.0f}%)" for n, x, y in zip(less.name, less.share_a, less.share_b)) or "none notable") + ".")

    # summary
    nn = V[V.notable].groupby("group").size().reindex(groups).fillna(0).astype(int)
    adj_ok = V[V.adj_status == "ok"]; adj_fail = int((~V.adj_status.isin(["ok"]) & ~V.adj_status.str.startswith("not fitted")).sum())
    lines = [f"# Principles by {a.by.replace('_', ' ')} ({S.layer} layer)", "",
             f"Sources: {label}; {len(g)} sources in {len(groups)} groups with at least 5 sources "
             f"(shares are reported only for groups with at least 15). Each group is compared with all other groups together. "
             f"'Notable' means BH q < 0.05 across all group-by-principle tests of the table and a difference of at least 5 points or an odds ratio beyond 1.5/0.67. "
             f"All statements describe this corpus, not the world's governance.", "",
             "## Groups", "", "| group | sources | share normative | supplementary | organisations | notable differences |", "|---|---|---|---|---|---|"]
    lines += [f"| {r.group} | {r.n} | {100 * r.share_normative:.0f}% | {r.n_supplementary} | {r.n_hosts} | {nn[r.group]} |" for r in Z.itertuples()]
    lines += ["", "## Most distinctive principles per group (share in group vs rest; weighted log-odds ranking, q < 0.05)", ""]
    lines += [f"- **{x}** (n={sizes[x]}): {describe_top(S, T, x) if not T.empty else 'none notable'}" for x in groups]
    if extra: lines += ["", "## Contrasts requested by the project lead (top differences by points; full tables in contrast_*.csv)", ""] + extra
    if not N.empty:
        lines += ["", "## Principles that would be nearly absent without a group (at least 5 sources in it, fewer than 5 outside)", ""]
        lines += [f"- **{x}**: " + "; ".join(f"{S.name[p]} ({k} inside, {o} outside)" for p, k, o in zip(d.principle, d.k_group, d.k_outside))
                  for x, d in N.groupby("group", sort=False)]
    lines += ["", "## Adjusted comparison", "",
              f"{adj_ok.principle.nunique()} principles fitted (expressed by at least 20 sources; groups with at least 30 sources), "
              f"controlling for physical-AI focus, log length, period and document form, SE clustered by organisation (web host). "
              f"{adj_fail} group-principle results fell back to the unadjusted comparison because the fit failed or separated. "
              f"Of the {int(V.notable.sum())} notable unadjusted differences, "
              f"{int(((V.adj_q < .05) & V.notable & (np.sign(np.log(V.adj_or)) == np.sign(V.log_odds_ratio))).sum())} remain at adjusted q < 0.05 in the same direction.",
              "", "## Caveats", "",
              "- Groups overlap in organisation: prevalence at organisation level (any source of the host) is in prevalence.csv (org_share).",
              "- Share-of-voice z-scores (fw_z) compare how a group distributes its mentions, independent of how many principles its sources list.",
              f"- Layer: {S.layer}. Groups under 15 sources are marked 'n too small' (blank share)."]
    open(pre + f"groups_{a.by}_summary.md", "w").write("\n".join(lines) + "\n")
    print(f"{a.by}: {len(g)} sources, {len(groups)} groups, notable {int(V.notable.sum())}, adjusted fits {adj_ok.principle.nunique()}")


if __name__ == "__main__":
    main()
