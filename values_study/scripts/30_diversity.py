"""Diversity of views: principles treated as species and sources as sampling units.

Computes, for the chosen layer (--layer open|closed):
  * per-source breadth (principles and families per normative source) by voice, region, income, period and
    physical/general;
  * group richness and evenness made comparable across group sizes: principles expressed by >= 1 and >= 3 sources,
    richness and Hill numbers (orders 0, 1, 2 of the distribution of principle mentions) rarefied to 20 and 50
    sources (mean and 95% range over random draws), Pielou evenness, sample coverage and the Chao2 estimate;
  * accumulation curves (principles found as sources are added in random order) for the corpus, physical and
    general sources, and within each voice, with Chao2 (the saturation evidence for the codebook);
  * beta diversity: Bray-Curtis and quantitative Jaccard (Ruzicka) distances between group prevalence profiles,
    principal coordinates and average-linkage clustering, and PERMANOVA-style permutation tests on source-level
    Jaccard distances (voice, region, period, physical; voice within physical sources), with group dispersions;
  * leave-one-group-out: what the conversation loses without each voice and each region;
  * concentration: Herfindahl index of each principle's sources across voices and regions.
Voice analyses use main corpus plus supplementary documents (plus_normative); all other groupings use the main
corpus (normative). Writes CSV tables, figures (PNG 200 dpi + PDF) and 30_diversity_summary.md to
results/<layer>/ (files prefixed 30_).
"""
import argparse, os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "1")  # the machine is shared

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.spatial.distance import squareform

from analysis_common import load, PERIOD_ORDER, RESULTS, VOICE_ORDER

MIN_N = 15          # no share or diversity estimate for a smaller group
MIN_BETA = 30       # groups compared in beta diversity
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
SHORT = {"Middle East, North Africa, Afghanistan & Pakistan": "Middle East & North Africa", "European Union (body)": "EU bodies",
         "Latin America & Caribbean": "Latin America & Carib."}
PLUS_LABEL = "main corpus plus supplementary documents"
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "savefig.bbox": "tight"})


def parse():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed", choices=["open", "closed"])
    ap.add_argument("--tables", default="/home/user/work/tables")
    ap.add_argument("--draws", type=int, default=200, help="random draws for rarefaction and accumulation")
    ap.add_argument("--perms", type=int, default=300, help="permutations for the PERMANOVA tests")
    ap.add_argument("--sample", type=int, default=2500, help="max sources in a PERMANOVA test")
    ap.add_argument("--seed", type=int, default=1)
    return ap.parse_args()


def savefig(fig, out, name):
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(out, f"30_{name}.{ext}"), dpi=200)
    plt.close(fig)


def short(g):
    return SHORT.get(g, g)


def place_labels(ax, xy, texts, fontsize=7):
    """Annotate points; a label that would overlap one placed above it is moved down just below it."""
    ann = [ax.annotate(t, p, fontsize=fontsize, xytext=(4, 0), textcoords="offset points", va="center",
                       arrowprops=dict(arrowstyle="-", lw=.4, color="#888888", shrinkA=1, shrinkB=3)) for p, t in zip(xy, texts)]
    fig = ax.figure; r = fig.canvas.get_renderer(); pt = 72 / fig.dpi
    boxes = [a.get_window_extent(r) for a in ann]; placed = []
    for i in np.argsort([-b.y1 for b in boxes]):
        b = boxes[i]; top, moved = b.y1, True
        while moved:
            moved = False
            for x0, x1, y0, y1 in placed:
                if b.x0 < x1 and x0 < b.x1 and top > y0 and top - b.height < y1:
                    top, moved = y0 - 1, True
        ann[i].xyann = (4, (top - b.y1) * pt); placed.append((b.x0, b.x1, top - b.height, top))


def order_groups(var, labels):
    ref = {"voice": VOICE_ORDER, "period": PERIOD_ORDER}.get(var)
    vc = labels.value_counts()
    return [g for g in ref if g in vc.index] if ref else list(vc.index)


def grouping(S, var):
    """(set name, labels over that set with blanks dropped) for a grouping variable."""
    setname = "plus_normative" if var in ("voice", "voice_ns") else "normative"
    D = S.docs[S.sets[setname]]
    if var == "physical":
        lab = D.physical.map({True: "physical", False: "general"})
    elif var == "voice_ns":
        lab = (D.voice + ", " + D.north_south).where(D.north_south != "", "")
    else:
        lab = D[var].astype(str)
    return setname, lab[lab != ""]


def hill(k):
    k = k[k > 0]; p = k / k.sum()
    return np.array([len(k), np.exp(-(p * np.log(p)).sum()), 1 / (p ** 2).sum()])


def incidence_stats(X):
    """Observed richness, coverage (Chao and Jost incidence form) and bias-corrected Chao2."""
    T, k = len(X), X.sum(0)
    q1, q2, U = (k == 1).sum(), (k == 2).sum(), k.sum()
    cov = 1 - (q1 / U) * ((T - 1) * q1 / ((T - 1) * q1 + 2 * q2)) if q1 else 1.0
    chao2 = (k > 0).sum() + (T - 1) / T * q1 * (q1 - 1) / (2 * (q2 + 1))
    return cov, chao2


def rarefy(X, m, draws, rng):
    return np.array([hill(X[rng.choice(len(X), m, replace=False)].sum(0)) for _ in range(draws)])


def accumulate(X, draws, rng, grid):
    curves = np.empty((draws, len(grid)))
    for r in range(draws):
        Xo = X[rng.permutation(len(X))]
        first = np.where(Xo.any(0), Xo.argmax(0), np.inf)
        curves[r] = (first[None, :] < grid[:, None]).sum(1)
    return curves


def jaccard_sq(X):
    X = X.astype(float); inter = X @ X.T; r = X.sum(1)
    return (1 - inter / np.maximum(r[:, None] + r[None, :] - inter, 1)) ** 2


def permanova(D2, codes, perms, rng):
    N, a = len(codes), codes.max() + 1
    sst = D2.sum() / (2 * N)

    def ssw(c):
        G = np.eye(a)[c]
        return (0.5 * np.einsum("ia,ia->a", G, D2 @ G) / G.sum(0)).sum()
    w = ssw(codes); F = ((sst - w) / (a - 1)) / (w / (N - a))
    Fp = np.array([((sst - x) / (a - 1)) / (x / (N - a)) for x in (ssw(rng.permutation(codes)) for _ in range(perms))])
    G = np.eye(a)[codes]; ng = G.sum(0)
    within = np.einsum("ia,ia->a", G, D2 @ G) / ng ** 2
    d2c = (D2 @ G)[np.arange(N), codes] / ng[codes] - 0.5 * within[codes]
    disp = np.sqrt(np.clip(d2c, 0, None))
    return F, (sst - w) / sst, (1 + (Fp >= F).sum()) / (perms + 1), disp


def pcoa(D):
    n = len(D); J = np.eye(n) - 1 / n
    ev, V = np.linalg.eigh(-0.5 * J @ (D ** 2) @ J)
    ev, V = ev[::-1], V[:, ::-1]
    return V[:, :2] * np.sqrt(np.clip(ev[:2], 0, None)), ev[:2] / ev[ev > 0].sum()


def main():
    a = parse(); rng = np.random.default_rng(a.seed)
    S = load(a.tables, a.layer)
    out = os.path.join(RESULTS, a.layer); os.makedirs(out, exist_ok=True)
    B, ids, nm = S.B, S.ids, S.name
    fams = pd.Series(S.family)[ids]
    F = B.T.groupby(fams.values).max().T
    lines = []

    # ---- per-source breadth
    rows = []
    for var in ("voice", "wb_region", "income", "period", "physical"):
        setname, lab = grouping(S, var)
        allset = "plus" if setname == "plus_normative" else "main"
        Dall = S.docs[S.sets[allset]]
        for g in order_groups(var, lab):
            keys = lab.index[lab == g]
            n_all = (Dall.physical.map({True: "physical", False: "general"}) == g).sum() if var == "physical" else (Dall[var] == g).sum()
            nb, nf = B.loc[keys].sum(axis=1), F.loc[keys].sum(axis=1)
            ok = len(keys) >= MIN_N
            rows.append({"grouping": var, "group": g, "set": PLUS_LABEL if allset == "plus" else "main corpus",
                         "n_sources": n_all, "n_normative": len(keys), "share_normative": len(keys) / n_all if ok else np.nan,
                         "mean_principles": nb.mean() if ok else np.nan, "median_principles": nb.median() if ok else np.nan,
                         "sd_principles": nb.std() if ok else np.nan, "mean_families": nf.mean() if ok else np.nan,
                         "note": "" if ok else "n too small"})
    breadth = pd.DataFrame(rows); breadth.to_csv(os.path.join(out, "30_breadth_by_group.csv"), index=False)

    # ---- richness, evenness, rarefaction
    rows = []
    for var in ("voice", "wb_region", "period", "income", "physical"):
        setname, lab = grouping(S, var)
        for g in order_groups(var, lab):
            X = B.loc[lab.index[lab == g]].values; n = len(X)
            r = {"grouping": var, "group": g, "set": PLUS_LABEL if setname == "plus_normative" else "main corpus", "n_normative": n}
            if n < MIN_N:
                rows.append(r | {"note": "n too small"}); continue
            k = X.sum(0); h = hill(k); cov, chao2 = incidence_stats(X)
            r |= {"richness_ge1": int((k >= 1).sum()), "richness_ge3": int((k >= 3).sum()), "hill0": h[0], "hill1": h[1],
                  "hill2": h[2], "pielou": np.log(h[1]) / np.log(h[0]) if h[0] > 1 else np.nan, "coverage": cov, "chao2": chao2}
            for m in (20, 50):
                if n >= m:
                    R = rarefy(X, m, a.draws, rng)
                    for j, q in enumerate(("hill0", "hill1", "hill2")):
                        r |= {f"{q}_rare{m}": R[:, j].mean(), f"{q}_rare{m}_lo": np.percentile(R[:, j], 2.5),
                              f"{q}_rare{m}_hi": np.percentile(R[:, j], 97.5)}
            rows.append(r | {"note": ""})
    rich = pd.DataFrame(rows); rich.to_csv(os.path.join(out, "30_richness_by_group.csv"), index=False)

    # figure: rarefied richness by voice
    rv = rich[(rich.grouping == "voice") & rich.hill0_rare20.notna()].iloc[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.6), sharey=True)
    for ax, m in zip(axes, (20, 50)):
        y = np.arange(len(rv)); ok = rv[f"hill0_rare{m}"].notna().values
        ax.errorbar(rv[f"hill0_rare{m}"][ok], y[ok], xerr=[(rv[f"hill0_rare{m}"] - rv[f"hill0_rare{m}_lo"])[ok],
                    (rv[f"hill0_rare{m}_hi"] - rv[f"hill0_rare{m}"])[ok]], fmt="o", color=CAT[0], ms=4, capsize=2, lw=1)
        ax.set_yticks(y, [f"{g} (n={n})" for g, n in zip(rv.group, rv.n_normative)])
        ax.set_xlabel(f"principles expressed in {m} random sources")
        ax.set_title(f"rarefied to {m} sources" + ("" if m == 20 else " (voices with at least 50)"), fontsize=8)
        ax.grid(axis="x", color="#e5e5e5", lw=.5)
    fig.suptitle(f"Richness of principles by voice, {PLUS_LABEL} (mean and 95% range of {a.draws} draws)", fontsize=8)
    savefig(fig, out, "rarefied_richness_by_voice")

    # ---- accumulation curves and Chao2
    curves, acc = {}, []
    targets = [("all normative sources", S.sets["normative"]), ("physical", S.sets["normative"] & S.sets["physical"]),
               ("general", S.sets["normative"] & S.sets["general"])]
    _, vlab = grouping(S, "voice")
    targets += [(f"voice: {g}", S.docs.index.isin(vlab.index[vlab == g])) for g in order_groups("voice", vlab)]
    for name, mask in targets:
        X = B[np.asarray(mask)].values; n = len(X)
        if n < MIN_N: continue
        grid = np.unique(np.round(np.geomspace(1, n, 60)).astype(int))
        C = accumulate(X, a.draws, rng, grid); cov, chao2 = incidence_stats(X)
        curves[name] = (grid, C.mean(0), np.percentile(C, 2.5, 0), np.percentile(C, 97.5, 0), chao2)
        obs = (X.sum(0) > 0).sum(); m95 = grid[np.argmax(C.mean(0) >= 0.95 * obs)]
        acc.append({"curve": name, "n_normative": n, "observed": obs, "chao2": chao2, "observed_over_chao2": obs / chao2,
                    "coverage": cov, "sources_to_95pct_of_observed": m95, "codebook_size": len(ids)})
        for g_, mu, lo, hi in zip(grid, *curves[name][1:4]):
            acc.append({"curve": name, "n_sources_added": g_, "mean_principles": mu, "lo": lo, "hi": hi})
    accdf = pd.DataFrame(acc)
    accsum = accdf[accdf.observed.notna()].dropna(axis=1, how="all")
    accsum.to_csv(os.path.join(out, "30_accumulation_summary.csv"), index=False)
    accdf[accdf.observed.isna()].dropna(axis=1, how="all").to_csv(os.path.join(out, "30_accumulation_curves.csv"), index=False)

    fig, ax = plt.subplots(figsize=(5, 3.4))
    for i, name in enumerate(["all normative sources", "physical", "general"]):
        if name not in curves: continue
        g_, mu, lo, hi, ch = curves[name]
        ax.plot(g_, mu, color=CAT[i], lw=2, label=f"{name} (n={g_[-1]}, Chao2={ch:.0f})")
        ax.fill_between(g_, lo, hi, color=CAT[i], alpha=.2, lw=0)
    ax.axhline(len(ids), color="#666666", lw=.8, ls=":"); ax.text(1.2, len(ids) + 1, f"codebook: {len(ids)} principles", fontsize=7, color="#666666")
    ax.set_xscale("log"); ax.set_xlabel("sources added in random order (log scale)"); ax.set_ylabel("distinct principles expressed")
    ax.legend(frameon=False, fontsize=7, loc="lower right"); ax.set_title("Accumulation of principles, main corpus", fontsize=8)
    savefig(fig, out, "accumulation_corpus")

    vnames = [k for k in curves if k.startswith("voice: ")]
    nc = 4; nr = int(np.ceil(len(vnames) / nc))
    fig, axes = plt.subplots(nr, nc, figsize=(7.1, 1.7 * nr), sharex=True, sharey=True, squeeze=False, layout="constrained")
    for ax, name in zip(axes.flat, vnames):
        g_, mu, lo, hi, ch = curves[name]
        ax.plot(g_, mu, color=CAT[0], lw=1.5); ax.fill_between(g_, lo, hi, color=CAT[0], alpha=.2, lw=0)
        ax.axhline(min(ch, len(ids)), color=CAT[1], lw=.8, ls="--")
        ax.set_title(f"{name[7:]} (n={g_[-1]})", fontsize=7); ax.set_xscale("log")
    for ax in axes.flat[len(vnames):]: ax.axis("off")
    fig.supxlabel("sources added (log scale)", fontsize=8); fig.supylabel("distinct principles", fontsize=8)
    fig.suptitle(f"Accumulation within each voice, {PLUS_LABEL} (dashed: Chao2 estimate)", fontsize=8)
    savefig(fig, out, "accumulation_by_voice")

    # ---- beta diversity between group profiles
    profiles, beta_rows, ords = {}, [], {}
    for var in ("voice", "wb_region", "voice_ns"):
        _, lab = grouping(S, var)
        gs = [g for g in order_groups(var, lab) if (lab == g).sum() >= MIN_BETA]
        P = np.array([B.loc[lab.index[lab == g]].mean().values for g in gs])
        profiles[var] = (gs, P)
        bc = np.array([[np.abs(p - q).sum() / (p + q).sum() for q in P] for p in P])
        rz = np.array([[1 - np.minimum(p, q).sum() / np.maximum(p, q).sum() for q in P] for p in P])
        ns = [(lab == g).sum() for g in gs]
        for i in range(len(gs)):
            for j in range(i + 1, len(gs)):
                beta_rows.append({"grouping": var, "group_a": gs[i], "n_a": ns[i], "group_b": gs[j], "n_b": ns[j],
                                  "bray_curtis": bc[i, j], "jaccard_quantitative": rz[i, j]})
        ords[var] = (gs, ns, bc, *pcoa(bc))
    beta = pd.DataFrame(beta_rows); beta.to_csv(os.path.join(out, "30_beta_distances.csv"), index=False)

    fig, axes = plt.subplots(2, 1, figsize=(5.5, 7.5), layout="constrained")
    for ax, var, title in zip(axes, ("voice", "wb_region"), (f"voices ({PLUS_LABEL})", "regions (main corpus)")):
        gs, ns, bc, xy, ve = ords[var]
        ax.scatter(xy[:, 0], xy[:, 1], s=[8 + 60 * np.sqrt(n / max(ns)) for n in ns], color=CAT[0], alpha=.8, edgecolor="white", lw=1)
        ax.margins(x=.35, y=.15)
        ax.set_xlabel(f"axis 1 ({100 * ve[0]:.0f}% of variation)"); ax.set_ylabel(f"axis 2 ({100 * ve[1]:.0f}%)")
        ax.set_title(f"Principal coordinates of Bray-Curtis distances: {title}", fontsize=8)
    fig.draw_without_rendering(); fig.set_layout_engine("none")
    for ax, var in zip(axes, ("voice", "wb_region")):
        gs, ns, bc, xy, ve = ords[var]
        place_labels(ax, xy, [f"{short(g)} ({n})" for g, n in zip(gs, ns)])
    savefig(fig, out, "ordination_groups")

    gs, ns, bc = ords["voice_ns"][:3]
    fig, ax = plt.subplots(figsize=(5, 0.18 * len(gs) + 1))
    dendrogram(linkage(squareform(bc, checks=False), "average"), labels=[f"{g} ({n})" for g, n in zip(gs, ns)],
               orientation="right", ax=ax, color_threshold=0, above_threshold_color="#444444", leaf_font_size=7)
    ax.set_xlabel("Bray-Curtis distance (average linkage)")
    ax.set_title(f"Voice by income group (cells with at least {MIN_BETA} sources), {PLUS_LABEL}", fontsize=7)
    savefig(fig, out, "dendrogram_voice_by_north_south")

    # ---- PERMANOVA on source-level Jaccard distances
    perm_rows, disp_rows = [], []
    tests = [("voice", "normative", None), ("wb_region", "normative", None), ("period", "normative", None),
             ("physical", "normative", None), ("voice", "normative", "physical")]
    for var, setname, within in tests:
        D = S.docs[S.sets[setname] & (S.sets[within] if within else True)]
        lab = D.physical.map({True: "physical", False: "general"}) if var == "physical" else D[var].astype(str)
        lab = lab[lab != ""]; vc = lab.value_counts(); lab = lab[lab.isin(vc.index[vc >= MIN_BETA])]
        if lab.nunique() < 2: continue
        if len(lab) > a.sample: lab = lab.loc[rng.choice(lab.index, a.sample, replace=False)]
        lab = lab[lab.isin(lab.value_counts().index[lab.value_counts() >= 5])]
        codes, uniq = pd.factorize(lab)
        Fv, R2, p, disp = permanova(jaccard_sq(B.loc[lab.index].values), codes, a.perms, rng)
        dg = [disp[codes == c] for c in range(len(uniq))]
        perm_rows.append({"grouping": var, "within": within or "all", "n_sources_tested": len(lab), "n_groups": len(uniq),
                          "pseudo_F": Fv, "R2": R2, "p": p, "permutations": a.perms,
                          "dispersion_F": stats.f_oneway(*dg).statistic, "dispersion_p": stats.f_oneway(*dg).pvalue})
        disp_rows += [{"grouping": var, "within": within or "all", "group": u, "n_sampled": len(d), "mean_distance_to_centroid": d.mean()}
                      for u, d in zip(uniq, dg)]
    perm = pd.DataFrame(perm_rows); perm.to_csv(os.path.join(out, "30_permanova.csv"), index=False)
    pd.DataFrame(disp_rows).to_csv(os.path.join(out, "30_permanova_dispersion.csv"), index=False)

    # ---- leave one group out
    loo_rows = []
    for var in ("voice", "wb_region"):
        setname, lab = grouping(S, var)
        tot = B.loc[S.sets[setname]].sum().values; base5, baseh = (tot >= 5).sum(), hill(tot)[1]
        for g in order_groups(var, lab):
            kg = B.loc[lab.index[lab == g]].sum().values; rest = tot - kg
            lost = [nm[i] for i, t, r in zip(ids, tot, rest) if t >= 5 and r < t / 2]
            loo_rows.append({"grouping": var, "removed": g, "set": PLUS_LABEL if setname == "plus_normative" else "main corpus",
                             "n_removed": int((lab == g).sum()), "share_of_sources_removed": (lab == g).sum() / S.sets[setname].sum(),
                             "principles_ge5_with": base5, "principles_ge5_without": int((rest >= 5).sum()),
                             "hill1_with": baseh, "hill1_without": hill(rest)[1],
                             "n_principles_more_than_halved": len(lost), "principles_more_than_halved": "; ".join(lost)})
    loo = pd.DataFrame(loo_rows); loo.to_csv(os.path.join(out, "30_leave_one_out.csv"), index=False)

    fig, axes = plt.subplots(2, 1, figsize=(5.5, 6.5), layout="constrained", height_ratios=[(loo.grouping == v).sum() for v in ("voice", "wb_region")])
    for ax, var, title in zip(axes, ("voice", "wb_region"), (f"without each voice ({PLUS_LABEL})", "without each region (main corpus)")):
        d = loo[loo.grouping == var].iloc[::-1]; y = np.arange(len(d))
        ax.barh(y, d.n_principles_more_than_halved, color=CAT[0], height=.7)
        ax.barh(y, d.principles_ge5_with - d.principles_ge5_without, color=CAT[1], height=.35)
        ax.set_yticks(y, [f"{short(g)} (n={n})" for g, n in zip(d.removed, d.n_removed)])
        ax.set_xlabel("principles"); ax.set_title(f"What the conversation loses {title}", fontsize=7)
        ax.grid(axis="x", color="#e5e5e5", lw=.5)
    axes[0].legend(["source count falls by more than half", "no longer expressed by 5 sources"], frameon=False, fontsize=7, loc="lower right")
    savefig(fig, out, "leave_one_out")

    # ---- concentration across voices and regions
    conc = pd.DataFrame({"principle": ids, "name": [nm[i] for i in ids], "family": fams.values})
    for var, setname in (("voice", "normative"), ("wb_region", "normative")):
        D = S.docs[S.sets[setname]]; lab = D[var].astype(str); lab = lab[lab != ""]
        K = B.loc[lab.index].groupby(lab.values).sum()
        sh = K / K.sum().replace(0, np.nan)
        conc[f"n_sources_{var}"] = K.sum().values
        conc[f"hhi_{var}"] = (sh ** 2).sum().values
        conc[f"top_{var}"] = sh.fillna(-1).idxmax().where(K.sum() > 0).values; conc[f"top_{var}_share"] = sh.max().values
    _, lab = grouping(S, "voice"); vc = lab.value_counts(); lab = lab[lab.isin(vc.index[vc >= MIN_BETA])]
    prev = B.loc[lab.index].groupby(lab.values).mean()
    ps = prev / prev.sum().replace(0, np.nan)
    conc["hhi_voice_size_adjusted"] = (ps ** 2).sum().values; conc["top_voice_size_adjusted"] = ps.fillna(-1).idxmax().where(prev.sum() > 0).values
    conc["top_voice_size_adjusted_share"] = ps.max().values; conc["n_voices_size_adjusted"] = len(prev)
    conc.to_csv(os.path.join(out, "30_concentration.csv"), index=False)

    # ---- summary
    fmt = lambda x, d=1: f"{x:.{d}f}"
    corp = accsum.set_index("curve")
    lines.append(f"# Diversity of views ({a.layer} layer)\n")
    nn, nm_ = S.sets["normative"].sum(), S.sets["main"].sum()
    lines.append(f"Main corpus: {nm_} sources, of which {nn} ({100 * nn / nm_:.0f}%) express at least one principle (normative). "
                 f"Voice analyses use the {PLUS_LABEL} ({S.sets['plus_normative'].sum()} normative sources). "
                 f"Groups with fewer than {MIN_N} sources are marked 'n too small'. All statements describe this corpus only.\n")
    lines.append("## Findings\n")
    ca = corp.loc["all normative sources"]
    lines.append(f"- **Saturation.** In this corpus {int(ca.observed)} of the {len(ids)} codebook principles are expressed; the Chao2 "
                 f"estimate of total richness is {fmt(ca.chao2)} and sample coverage {fmt(ca.coverage, 4)}. 95% of the observed "
                 f"principles are reached after about {int(ca.sources_to_95pct_of_observed)} randomly ordered sources.")
    for nmx in ("physical", "general"):
        if nmx in corp.index:
            c = corp.loc[nmx]
            lines.append(f"- {nmx.capitalize()} sources (n={int(c.n_normative)}): {int(c.observed)} principles observed, Chao2 {fmt(c.chao2)}, "
                         f"95% of observed reached after about {int(c.sources_to_95pct_of_observed)} sources.")
    b = breadth[(breadth.grouping == "physical")].set_index("group")
    lines.append(f"- **Breadth.** A normative source expresses on average {fmt(B[S.sets['normative']].sum(axis=1).mean())} principles "
                 f"from {fmt(F[S.sets['normative']].sum(axis=1).mean())} families" +
                 (f" (physical {fmt(b.loc['physical', 'mean_principles'])}, general {fmt(b.loc['general', 'mean_principles'])})." if {"physical", "general"} <= set(b.index) else "."))
    bv = breadth[(breadth.grouping == "voice") & breadth.mean_principles.notna()].sort_values("mean_principles")
    lines.append(f"- Breadth by voice ranges from {fmt(bv.mean_principles.iloc[0])} principles per source ({bv.group.iloc[0]}, n={bv.n_normative.iloc[0]}) "
                 f"to {fmt(bv.mean_principles.iloc[-1])} ({bv.group.iloc[-1]}, n={bv.n_normative.iloc[-1]}).")
    r20 = rich[(rich.grouping == "voice") & rich.hill0_rare20.notna()].sort_values("hill0_rare20")
    lines.append(f"- **Rarefied richness.** In 20 random normative sources, voices express from {fmt(r20.hill0_rare20.iloc[0])} principles "
                 f"({r20.group.iloc[0]}) to {fmt(r20.hill0_rare20.iloc[-1])} ({r20.group.iloc[-1]}); "
                 f"Hill order 1 at 20 sources ranges {fmt(r20.hill1_rare20.min())} to {fmt(r20.hill1_rare20.max())}.")
    rr = rich[(rich.grouping == "wb_region") & rich.hill0_rare20.notna()].sort_values("hill0_rare20")
    if len(rr):
        lines.append(f"- By region, rarefied richness at 20 sources ranges from {fmt(rr.hill0_rare20.iloc[0])} ({rr.group.iloc[0]}) to "
                     f"{fmt(rr.hill0_rare20.iloc[-1])} ({rr.group.iloc[-1]}); Pielou evenness {fmt(rr.pielou.min(), 2)} to {fmt(rr.pielou.max(), 2)}.")
    for _, r in perm.iterrows():
        lines.append(f"- **PERMANOVA, {r.grouping}{' within physical sources' if r.within != 'all' else ''}:** pseudo-F {fmt(r.pseudo_F)}, "
                     f"R-squared {fmt(r.R2, 3)}, p {fmt(r.p, 3)} ({r.n_sources_tested} sources, {r.n_groups} groups, {r.permutations} permutations); "
                     f"test of equal dispersions F {fmt(r.dispersion_F)}, p {r.dispersion_p:.2g}.")
    bvz = beta[beta.grouping == "voice"].sort_values("bray_curtis")
    if len(bvz):
        lines.append(f"- **Beta diversity.** Most similar voice profiles: {bvz.group_a.iloc[0]} and {bvz.group_b.iloc[0]} (Bray-Curtis {fmt(bvz.bray_curtis.iloc[0], 2)}); "
                     f"most different: {bvz.group_a.iloc[-1]} and {bvz.group_b.iloc[-1]} ({fmt(bvz.bray_curtis.iloc[-1], 2)}).")
    lv = loo[loo.grouping == "voice"].sort_values("n_principles_more_than_halved", ascending=False)
    lines.append("- **Leave one voice out.** " + "; ".join(f"without {r.removed} (n={r.n_removed}) {r.n_principles_more_than_halved} principles lose more than half their sources"
                 f" and Hill order 1 moves from {fmt(r.hill1_with)} to {fmt(r.hill1_without)}" for r in lv.head(4).itertuples()) + ".")
    thin = lv[lv.removed.isin(["labor", "faith", "indigenous", "civil society"])]
    if len(thin):
        lines.append("- Thin voices: " + "; ".join(f"{r.removed} (n={r.n_removed}): {r.n_principles_more_than_halved} principles more than halved"
                     + (f" ({r.principles_more_than_halved})" if r.n_principles_more_than_halved else "") for r in thin.itertuples()) + ".")
    top = conc[conc.n_sources_voice >= 40].sort_values("hhi_voice_size_adjusted", ascending=False).head(5)
    lines.append("- **Concentration.** Principles (at least 40 sources) most concentrated in one kind of voice after adjusting for voice size: "
                 + "; ".join(f"{r.name} (top: {r.top_voice_size_adjusted}, {100 * r.top_voice_size_adjusted_share:.0f}% of size-adjusted prevalence)" for r in top.itertuples()) + ".")
    lines.append("\n## Caveats\n")
    lines.append("- Richness counts depend on the codebook: with a closed list of principles, richness saturates at the codebook size, so the "
                 "informative quantities are rarefied richness, evenness (Hill 1 and 2) and the distances between profiles.")
    lines.append("- Raw Herfindahl indices mostly reflect how many sources each voice has in the corpus; the size-adjusted index divides by group size "
                 "(it is computed on voice prevalences, voices with at least 30 sources).")
    lines.append("- PERMANOVA is sensitive to differences in dispersion as well as location; the dispersion test is reported alongside. "
                 f"Tests use a random sample of at most {a.sample} sources and groups with at least {MIN_BETA} sources.")
    lines.append("- Leave-one-out losses scale with the size of the removed group; thin voices are few in this corpus by construction.")
    lines.append("- Sources are not independent (several per organisation); the diversity estimates treat sources as sampling units.")
    open(os.path.join(out, "30_diversity_summary.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
