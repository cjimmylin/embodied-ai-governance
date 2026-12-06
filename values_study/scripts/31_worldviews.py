"""A typology of governance documents ("worldviews") and the co-occurrence structure of principles.

On normative main-corpus sources that express at least 3 principles in the chosen layer (--layer open|closed):
  * features: the 0/1 principle matrix weighted by inverse document frequency (ubiquitous principles count less)
    and L2-normalised;
  * models: non-negative matrix factorisation and k-means on a truncated SVD, k = 4..12, compared by stability
    (mean adjusted Rand index of subsample refits against the full fit), silhouette (cosine) and type sizes; the
    chosen model (rule in the summary, or --method/--k) is refitted with a fixed seed;
  * each type: size, the 10 principles with the highest lift (share in type / share overall, at least 5% in
    type), the 5 with the lowest, and a working name built from its top principles;
  * composition of types by voice, region, income, period, physical/general, document form, legal force and
    stance, and the type mix within each group, with chi-square and Cramer's V;
  * a 2-D t-SNE map of a sample of sources coloured by type and by voice (figures only);
  * principle co-occurrence over normative sources: phi and lift for all pairs, the strongest positive and
    negative associations, and average-linkage clustering of principles compared with the codebook families;
  * the type mix of thin voices, assigning every normative source of the main corpus plus supplementary
    documents to its nearest type.
Writes aggregate CSVs, figures and 31_worldviews_summary.md to results/<layer>/ (files prefixed 31_), and the
per-source type labels to /home/user/work/analysis/worldviews_<layer>.csv (private).
"""
import argparse, os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "1")  # the machine is shared

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from scipy.cluster.hierarchy import dendrogram, fcluster, linkage
from scipy.spatial.distance import squareform
from sklearn.cluster import KMeans
from sklearn.decomposition import NMF, TruncatedSVD
from sklearn.manifold import TSNE
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import normalize

from analysis_common import load, bh, PERIOD_ORDER, RESULTS, THIN, VOICE_ORDER

PRIVATE = "/home/user/work/analysis"
MIN_N, MIN_CELL, MIN_PAIR = 15, 5, 40
PLUS_LABEL = "main corpus plus supplementary documents"
# colour-blind-safe qualitative set (Okabe-Ito order, then darker steps); types also carry numbers on the map
QUAL = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00", "#F0E442", "#000000", "#999999",
        "#004D80", "#8C6200", "#006B4F"]
VOICE_GROUPS = {"government": "government", "regulator": "regulator", "intergovernmental": "intergovernmental",
                "industry": "industry and standards", "standards body": "industry and standards", "academia": "academia and think tanks",
                "think tank": "academia and think tanks", "news media": "news media and other", "other": "news media and other"}
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "savefig.bbox": "tight"})


def parse():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed", choices=["open", "closed"])
    ap.add_argument("--tables", default="/home/user/work/tables")
    ap.add_argument("--refits", type=int, default=20, help="subsample refits per model for stability")
    ap.add_argument("--kmin", type=int, default=4)
    ap.add_argument("--kmax", type=int, default=12)
    ap.add_argument("--method", choices=["nmf", "kmeans"], help="override the automatic choice")
    ap.add_argument("--k", type=int, help="override the automatic choice")
    ap.add_argument("--min-stability", type=float, default=0.75, help="stability required for a candidate model")
    ap.add_argument("--map-sample", type=int, default=4000)
    ap.add_argument("--seed", type=int, default=1)
    return ap.parse_args()


def savefig(fig, out, name):
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(out, f"31_{name}.{ext}"), dpi=200)
    plt.close(fig)


class Model:
    """NMF (type = largest component) or k-means on a truncated SVD of the weighted matrix."""

    def __init__(self, method, k, seed):
        self.method, self.k, self.seed = method, k, seed

    def fit(self, X):
        if self.method == "nmf":
            self.m = NMF(self.k, init="nndsvda", max_iter=600, random_state=self.seed).fit(X)
        else:
            self.svd = TruncatedSVD(min(40, X.shape[1] - 1), random_state=self.seed).fit(X)
            self.m = KMeans(self.k, n_init=5, random_state=self.seed).fit(normalize(self.svd.transform(X)))
        return self

    def predict(self, X):
        if self.method == "nmf":
            W = self.m.transform(X); return W.argmax(1)
        return self.m.predict(normalize(self.svd.transform(X)))


def cramers_v(tab):
    chi2, p, dof, _ = stats.chi2_contingency(tab)
    return chi2, p, dof, np.sqrt(chi2 / (tab.values.sum() * (min(tab.shape) - 1)))


def main():
    a = parse(); rng = np.random.default_rng(a.seed)
    S = load(a.tables, a.layer)
    out = os.path.join(RESULTS, a.layer); os.makedirs(out, exist_ok=True); os.makedirs(PRIVATE, exist_ok=True)
    ids, nm = S.ids, S.name
    norm = S.sets["normative"]
    fit_mask = norm & (S.B.sum(axis=1) >= 3)
    Bf = S.B[fit_mask].values.astype(float); N = len(Bf)
    df_ = Bf.sum(0); idf = np.log((1 + N) / (1 + df_)) + 1
    weigh = lambda B: normalize(np.asarray(B, float) * idf)
    X = weigh(Bf)

    # ---- model comparison
    rows, sil_idx = [], rng.choice(N, min(N, 2500), replace=False)
    for method in ("nmf", "kmeans"):
        for k in range(a.kmin, a.kmax + 1):
            lab = Model(method, k, a.seed).fit(X).predict(X)
            aris = []
            for r in range(a.refits):
                sub = rng.choice(N, int(.8 * N), replace=False)
                aris.append(adjusted_rand_score(lab[sub], Model(method, k, a.seed + 1 + r).fit(X[sub]).predict(X[sub])))
            sizes = np.bincount(lab, minlength=k)
            rows.append({"method": method, "k": k, "stability_ari": np.mean(aris), "stability_ari_sd": np.std(aris),
                         "silhouette": silhouette_score(X[sil_idx], lab[sil_idx], metric="cosine"),
                         "smallest_type_share": sizes.min() / N, "largest_type_share": sizes.max() / N})
            print(rows[-1], flush=True)
    sel = pd.DataFrame(rows)
    # rule: among models with stability >= threshold and no type below 2% of sources, the largest k whose silhouette is
    # within 0.01 of the best silhouette for that method; then the method with the higher stability at its chosen k
    ok = sel[(sel.stability_ari >= a.min_stability) & (sel.smallest_type_share >= .02)]
    if ok.empty: ok = sel.nlargest(3, "stability_ari")
    cand = []
    for method, g in ok.groupby("method"):
        cand.append(g[g.silhouette >= g.silhouette.max() - .01].sort_values("k").iloc[-1])
    best = max(cand, key=lambda r: r.stability_ari)
    method, k = a.method or best.method, a.k or int(best.k)
    sel["chosen"] = (sel.method == method) & (sel.k == k)
    sel.to_csv(os.path.join(out, "31_model_selection.csv"), index=False)

    model = Model(method, k, a.seed).fit(X)
    lab = model.predict(X)
    order = np.argsort(-np.bincount(lab, minlength=k)); remap = np.empty(k, int); remap[order] = np.arange(k)
    lab = remap[lab]
    keys_fit = S.docs.index[fit_mask]

    # ---- describe types
    share_all = Bf.mean(0); desc, names = [], {}
    for t in range(k):
        st = Bf[lab == t].mean(0); lift = np.where(share_all > 0, st / np.where(share_all > 0, share_all, 1), np.nan)
        hi = [i for i in np.argsort(-lift) if st[i] >= .05][:10]
        lo = [i for i in np.argsort(lift) if share_all[i] >= .05][:5]
        top = [i for i in np.argsort(-lift) if st[i] >= .2][:3] or hi[:3]
        names[t] = f"T{t + 1}: " + " / ".join(nm[ids[i]] for i in top)
        for rank, i in enumerate(hi):
            desc.append({"type": t + 1, "working_name": names[t], "n_sources": int((lab == t).sum()), "which": "highest lift", "rank": rank + 1,
                         "principle": ids[i], "name": nm[ids[i]], "share_in_type": st[i], "share_overall": share_all[i], "lift": lift[i]})
        for rank, i in enumerate(lo):
            desc.append({"type": t + 1, "working_name": names[t], "n_sources": int((lab == t).sum()), "which": "lowest lift", "rank": rank + 1,
                         "principle": ids[i], "name": nm[ids[i]], "share_in_type": st[i], "share_overall": share_all[i], "lift": lift[i]})
    desc = pd.DataFrame(desc); desc.to_csv(os.path.join(out, "31_type_profiles.csv"), index=False)
    tsize = pd.DataFrame({"type": np.arange(1, k + 1), "working_name": [names[t] for t in range(k)],
                          "n_sources": np.bincount(lab, minlength=k), "share": np.bincount(lab, minlength=k) / N,
                          "mean_principles": [Bf[lab == t].sum(1).mean() for t in range(k)]})
    tsize.to_csv(os.path.join(out, "31_type_sizes.csv"), index=False)

    # ---- composition by group, with chi-square and Cramer's V
    D = S.docs.loc[keys_fit].copy(); D["type"] = lab + 1
    D["physical_or_general"] = D.physical.map({True: "physical", False: "general"})
    comp, tests = [], []
    for var in ("voice", "wb_region", "income", "period", "physical_or_general", "document_form", "legal_force", "stance"):
        g = D[var].astype(str); keep = (g != "") & g.isin(g.value_counts().index[g.value_counts() >= MIN_N])
        tab = pd.crosstab(g[keep], D.type[keep])
        ref = {"voice": VOICE_ORDER, "period": PERIOD_ORDER}.get(var)
        tab = tab.loc[[x for x in ref if x in tab.index]] if ref else tab.loc[tab.sum(axis=1).sort_values(ascending=False).index]
        chi2, p, dof, v = cramers_v(tab)
        tests.append({"variable": var, "n_sources": int(tab.values.sum()), "n_groups": len(tab), "chi2": chi2, "dof": dof, "p": p, "cramers_v": v,
                      "groups_dropped_small": int((g[g != ""].value_counts() < MIN_N).sum())})
        for grp in tab.index:
            for t in tab.columns:
                c = int(tab.loc[grp, t]); small = 0 < c < MIN_CELL
                comp.append({"variable": var, "group": grp, "n_group": int(tab.loc[grp].sum()), "type": t, "working_name": names[t - 1],
                             "n": np.nan if small else c, "share_of_group": np.nan if small else c / tab.loc[grp].sum(),
                             "share_of_type": np.nan if small else c / tab[t].sum(), "note": "fewer than 5 sources" if small else ""})
    tests = pd.DataFrame(tests); tests["q"] = bh(tests.p.values)
    tests.to_csv(os.path.join(out, "31_composition_tests.csv"), index=False)
    comp = pd.DataFrame(comp); comp.to_csv(os.path.join(out, "31_composition.csv"), index=False)

    # figure: type mix within each voice
    cv = comp[comp.variable == "voice"].pivot(index="group", columns="type", values="share_of_group").fillna(0)
    cv = cv.loc[[v for v in VOICE_ORDER if v in cv.index]]
    nv = comp[comp.variable == "voice"].groupby("group").n_group.first()
    fig, ax = plt.subplots(figsize=(7.1, 0.3 * len(cv) + 2.2))
    left = np.zeros(len(cv)); y = np.arange(len(cv))[::-1]
    for t in cv.columns:
        ax.barh(y, cv[t], left=left, color=QUAL[(t - 1) % len(QUAL)], edgecolor="white", lw=1, height=.75, label=names[t - 1])
        for yy, l, w in zip(y, left, cv[t]):
            if w >= .06: ax.text(l + w / 2, yy, f"T{t}", ha="center", va="center", fontsize=6.5, color="white" if t in (1, 3, 6, 8, 10, 11, 12) else "black")
        left += cv[t].values
    ax.barh(y, 1 - left, left=left, color="#dddddd", edgecolor="white", lw=1, height=.75, label="cells with fewer than 5 sources (suppressed)")
    ax.set_yticks(y, [f"{v} (n={nv[v]})" for v in cv.index]); ax.set_xlim(0, 1); ax.set_xlabel("share of the voice's sources")
    ax.legend(frameon=False, fontsize=6.5, loc="upper center", bbox_to_anchor=(.45, -.12 - 0.3 / len(cv)), ncol=2)
    ax.set_title("Mix of worldview types within each voice (main corpus, sources with at least 3 principles)", fontsize=8)
    savefig(fig, out, "type_mix_by_voice")

    # ---- 2-D map (figures only)
    idx = rng.choice(N, min(N, a.map_sample), replace=False)
    Z = TSNE(2, init="pca", perplexity=30, random_state=a.seed).fit_transform(
        TruncatedSVD(min(50, X.shape[1] - 1), random_state=a.seed).fit_transform(X[idx]))
    vg = D.voice.iloc[idx].map(VOICE_GROUPS).fillna("civil society and other non-state").values
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.9), layout="constrained")
    for t in range(k):
        m = lab[idx] == t
        axes[0].scatter(Z[m, 0], Z[m, 1], s=2, color=QUAL[t % len(QUAL)], alpha=.6, lw=0)
        cx, cy = np.median(Z[m], 0)
        axes[0].text(cx, cy, f"T{t + 1}", fontsize=8, weight="bold", ha="center", va="center", bbox=dict(fc="white", ec="none", alpha=.7, pad=.5))
    axes[0].set_title(f"coloured by type (k={k}, {method})", fontsize=8)
    vorder = ["government", "regulator", "intergovernmental", "industry and standards", "academia and think tanks",
              "civil society and other non-state", "news media and other"]
    for i, v in enumerate(vorder):
        m = vg == v
        axes[1].scatter(Z[m, 0], Z[m, 1], s=2, color=QUAL[i], alpha=.6, lw=0, label=f"{v} ({m.sum()})")
    axes[1].legend(frameon=False, fontsize=6.5, markerscale=4, loc="upper left", bbox_to_anchor=(1, 1))
    axes[1].set_title("coloured by voice", fontsize=8)
    for ax in axes: ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel("t-SNE 1"); ax.set_ylabel("t-SNE 2")
    fig.suptitle(f"Map of {len(idx)} sampled sources (t-SNE of the weighted principle profiles)", fontsize=8)
    savefig(fig, out, "map")

    # ---- co-occurrence of principles over normative sources
    Bn = S.B[norm].values.astype(float); Nn = len(Bn); kk = Bn.sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        phi = np.corrcoef(Bn.T); co = Bn.T @ Bn; lift = co * Nn / np.outer(kk, kk)
    iu = np.triu_indices(len(ids), 1)
    pairs = pd.DataFrame({"principle_a": np.array(ids)[iu[0]], "principle_b": np.array(ids)[iu[1]],
                          "name_a": [nm[ids[i]] for i in iu[0]], "name_b": [nm[ids[j]] for j in iu[1]],
                          "n_a": kk[iu[0]].astype(int), "n_b": kk[iu[1]].astype(int), "n_both": co[iu].astype(int),
                          "phi": phi[iu], "lift": lift[iu]})
    pairs = pairs[(pairs.n_a >= MIN_PAIR) & (pairs.n_b >= MIN_PAIR)].copy()
    pairs["p"] = stats.chi2.sf(Nn * pairs.phi ** 2, 1); pairs["q"] = bh(pairs.p.values)
    pairs.loc[pairs.n_both.between(1, MIN_CELL - 1), "n_both"] = np.nan
    pairs.to_csv(os.path.join(out, "31_cooccurrence_pairs.csv"), index=False)
    top = pd.concat([pairs.nlargest(40, "phi").assign(direction="positive"), pairs.nsmallest(25, "phi").assign(direction="negative")])
    top.to_csv(os.path.join(out, "31_cooccurrence_top.csv"), index=False)

    keep = [i for i in range(len(ids)) if kk[i] >= MIN_PAIR]
    Dm = np.clip(1 - np.nan_to_num(phi[np.ix_(keep, keep)]), 0, None); np.fill_diagonal(Dm, 0)
    L = linkage(squareform(Dm, checks=False), "average")
    fam = np.array([S.family[ids[i]] for i in keep]); nfam = len(set(fam))
    cut = fcluster(L, nfam, "maxclust"); ari = adjusted_rand_score(fam, cut)
    null = np.array([adjusted_rand_score(rng.permutation(fam), cut) for _ in range(300)])
    within = [np.nanmean([phi[keep[i], keep[j]] for i in range(len(keep)) for j in range(len(keep)) if i != j and fam[i] == f and fam[j] == f]) for f in sorted(set(fam))]
    between = [np.nanmean([phi[keep[i], keep[j]] for i in range(len(keep)) for j in range(len(keep)) if fam[i] == f and fam[j] != f]) for f in sorted(set(fam))]
    fammatch = pd.DataFrame({"family": sorted(set(fam)), "family_name": [S.fam_name[f] for f in sorted(set(fam))],
                             "n_principles": [int((fam == f).sum()) for f in sorted(set(fam))], "mean_phi_within": within, "mean_phi_between": between})
    fammatch["ari_tree_vs_families"] = ari; fammatch["ari_null_mean"] = null.mean(); fammatch["ari_null_95"] = np.percentile(null, 95)
    fammatch.to_csv(os.path.join(out, "31_family_match.csv"), index=False)

    fams_all = [f["id"] for f in S.cb["families"]]
    dark = ["#0072B2", "#D55E00", "#007A5E", "#AA3377", "#4B4B4B", "#8C6200", "#6A4CE2", "#B2182B"]
    famcol = {f: dark[i % 8] for i, f in enumerate(fams_all)}
    fig, ax = plt.subplots(figsize=(7.1, 0.12 * len(keep) + 1))
    dn = dendrogram(L, labels=[f"{S.family[ids[i]]}  {nm[ids[i]]}" for i in keep], orientation="right", ax=ax, leaf_font_size=7,
                    color_threshold=0, above_threshold_color="#555555")
    for t in ax.get_yticklabels(): t.set_color(famcol[t.get_text().split()[0]])
    ax.set_xlabel("1 - phi (average linkage)")
    ax.set_title(f"Principles clustered by co-occurrence in normative sources (n={Nn}; principles with at least {MIN_PAIR} sources);\n"
                 f"label prefix and colour give the codebook family. Agreement with families: ARI {ari:.2f} (shuffled families {null.mean():.2f})", fontsize=8)
    savefig(fig, out, "principle_dendrogram")

    # ---- thin voices: assign every plus_normative source
    Dp = S.docs[S.sets["plus_normative"]].copy()
    Dp["type"] = remap[model.predict(weigh(S.B.loc[Dp.index].values))] + 1
    thin = []
    for v in THIN + ["all main normative"]:
        g = Dp.loc[Dp.index.isin(S.docs.index[norm])] if v == "all main normative" else Dp[Dp.voice == v]
        n = len(g)
        for t in range(1, k + 1):
            c = int((g.type == t).sum())
            thin.append({"voice": v, "n_sources": n, "type": t, "working_name": names[t - 1], "n": c,
                         "share": c / n if n >= MIN_N else np.nan, "note": "" if n >= MIN_N else "n too small"})
    thin = pd.DataFrame(thin); thin.to_csv(os.path.join(out, "31_thin_voice_types.csv"), index=False)
    pd.DataFrame({"key": Dp.index, "type": Dp.type.values, "in_fit": Dp.index.isin(keys_fit), "working_name": Dp.type.map(lambda t: names[t - 1]).values}
                 ).to_csv(os.path.join(PRIVATE, f"worldviews_{a.layer}.csv"), index=False)

    # ---- summary
    L_ = [f"# Worldviews: a typology of governance documents ({a.layer} layer)\n",
          f"Fitted on {N} normative main-corpus sources that express at least 3 principles (of {norm.sum()} normative sources). "
          f"All statements describe this corpus only.\n", "## Model choice\n",
          f"Compared NMF and k-means on a truncated SVD for k = {a.kmin}..{a.kmax} ({a.refits} subsample refits each for stability). "
          f"Rule: keep models with stability (mean adjusted Rand index) at least {a.min_stability} and no type below 2% of sources; within each "
          f"method take the largest k whose cosine silhouette is within 0.01 of that method's best; then the method with the higher stability."
          + (" (Overridden on the command line.)" if a.method or a.k else ""),
          f"Chosen: **{method}, k={k}** (stability {sel[sel.chosen].stability_ari.iloc[0]:.2f}, silhouette {sel[sel.chosen].silhouette.iloc[0]:.3f}). "
          "Alternatives: " + "; ".join(f"{r.method} k={r.k}: stability {r.stability_ari:.2f}, silhouette {r.silhouette:.3f}" for r in sel.itertuples()) + ".",
          "Silhouettes are low for all models: the types are regions of a continuum, not separated clusters.\n", "## Types\n"]
    for t in range(k):
        d = desc[(desc.type == t + 1)]
        L_.append(f"- **{names[t]}** (n={(lab == t).sum()}, {100 * (lab == t).mean():.0f}%). Highest lift: " +
                  ", ".join(f"{r.name} ({100 * r.share_in_type:.0f}% vs {100 * r.share_overall:.0f}%)" for r in d[d.which == "highest lift"].head(5).itertuples()) +
                  ". Lowest: " + ", ".join(f"{r.name} ({100 * r.share_in_type:.0f}% vs {100 * r.share_overall:.0f}%)" for r in d[d.which == "lowest lift"].head(3).itertuples()) + ".")
    L_ += ["\n## Composition\n"] + [f"- {r.variable}: chi-square {r.chi2:.0f} (df {r.dof}), q {"< 1e-300" if r.q == 0 else f"{r.q:.2g}"}, Cramer's V {r.cramers_v:.2f} ({r.n_sources} sources, {r.n_groups} groups)." for r in tests.itertuples()]
    L_ += ["\n## Co-occurrence\n",
           "Strongest positive pairs: " + "; ".join(f"{r.name_a} + {r.name_b} (phi {r.phi:.2f}, lift {r.lift:.1f})" for r in pairs.nlargest(5, "phi").itertuples()) + ".",
           "Strongest negative pairs: " + "; ".join(f"{r.name_a} vs {r.name_b} (phi {r.phi:.2f})" for r in pairs.nsmallest(3, "phi").itertuples()) + ".",
           f"Clustering principles by co-occurrence and cutting the tree into {nfam} groups agrees with the codebook families with ARI {ari:.2f} "
           f"(shuffled families: mean {null.mean():.2f}, 95th percentile {np.percentile(null, 95):.2f}). Mean phi within families {np.nanmean(within):.3f}, between {np.nanmean(between):.3f}.\n",
           f"## Thin voices ({PLUS_LABEL}; every normative source assigned to its nearest type)\n"]
    for v in THIN:
        g = thin[(thin.voice == v)]
        if g.n_sources.iloc[0] == 0: continue
        if g.share.isna().all(): L_.append(f"- {v}: n={g.n_sources.iloc[0]}, n too small."); continue
        tops = g.nlargest(2, "share")
        L_.append(f"- {v} (n={g.n_sources.iloc[0]}): " + ", ".join(f"T{r.type} {100 * r.share:.0f}%" for r in tops.itertuples()) +
                  f" (main corpus: " + ", ".join(f"T{r.type} {100 * thin[(thin.voice == 'all main normative') & (thin.type == r.type)].share.iloc[0]:.0f}%" for r in tops.itertuples()) + ").")
    L_ += ["\n## Caveats\n", "- Type names are working names built automatically from each type's highest-lift principles; they need review.",
           "- Sources with fewer than 3 principles were not used to fit the types; they are assigned to their nearest type only in the thin-voice table.",
           "- Counts below 5 in cross-tabulations are suppressed. Groups with fewer than 15 sources are dropped from the chi-square tests.",
           "- Phi is computed over all normative sources; with many tests, the q values are Benjamini-Hochberg adjusted across pairs."]
    open(os.path.join(out, "31_worldviews_summary.md"), "w").write("\n".join(L_) + "\n")
    print("\n".join(L_))


if __name__ == "__main__":
    main()
