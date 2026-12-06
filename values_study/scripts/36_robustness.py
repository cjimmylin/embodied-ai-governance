"""Does the picture hold under other choices? Robustness of principle prevalence and of the physical-general contrast.

For the layer given:
  * prevalence of every principle under alternative source sets (main, main_all, both_sets, governance, full documents,
    English, other languages, untruncated texts, organisation level, hosts capped at --cap sources) and, for physical
    sources, physical versus physical3; Spearman correlation of each ranking with the default and the principles whose
    rank moves by more than 15 places;
  * the physical-versus-general log odds ratios recomputed under physical3 and at organisation level (a host expresses
    a principle if any of its sources does); correlation with the default and principles whose sign changes;
  * length: Spearman correlation of text length with the number of principles coded, and prevalence of the 20 most
    common principles within length terciles;
  * dominant organisations: the 15 hosts with most sources and their share of the corpus (ranks only; the named list
    goes to the analysis folder outside the repository), and prevalence after capping each host at --cap randomly
    chosen sources (mean over --reps draws).
When both layers have a matrix: per-principle prevalence correlation (Pearson, Spearman) on the sources read in both,
Cohen's kappa per principle on presence and its distribution, the principles the closed coding finds much more or less
often than the open extraction, and whether voice distinctiveness agrees between layers (weighted log-odds z with an
informative Dirichlet prior, each voice against the rest, on normative sources).
Counts of 1 to 4 sources are blanked in the tables.

Writes to results/<layer>/36_robustness/: CSV tables, figures (PNG 200 dpi and PDF), 36_robustness_summary.md.
"""
import argparse, os

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from analysis_common import RESULTS, VOICE_ORDER, load, odds_table

MIN_N, MIN_K, MOVE = 15, 5, 15
plt.rcParams.update({"font.size": 7, "axes.titlesize": 8})


def save(fig, path):
    fig.savefig(path + ".png", dpi=200); fig.savefig(path + ".pdf"); plt.close(fig)


def truthy(s): return s.astype(str).str.lower().isin(["true", "1", "1.0"])


def host_matrix(B, hosts):
    """Organisation level: a host expresses a principle if any of its sources does."""
    return B.groupby(hosts.reindex(B.index).values).max()


def prevalence(B, mask):
    k = B[mask].sum(); n = int(mask.sum())
    return k, n, k / max(n, 1)


def compare(base, alt, name):
    """Rank correlation of two prevalence vectors and the principles whose rank moves by more than MOVE places."""
    r0, r1 = base.rank(ascending=False), alt.rank(ascending=False)
    rho = stats.spearmanr(base, alt).statistic
    moved = (r1 - r0)[(r1 - r0).abs() > MOVE]
    return {"set": name, "spearman_rho": rho, "n_rank_moves_over_15": len(moved)}, moved


def weighted_log_odds(Y, groups, order, a0=1000):
    """Weighted log-odds z (informative Dirichlet prior: a0 pseudo-counts spread by pooled shares, 0.5 added), each group vs the rest.

    Y: sources x principles (0/1); counts are sources expressing each principle."""
    tot = Y.sum() + 0.5; a = a0 * tot / tot.sum(); out = {}
    for g in order:
        m = (groups == g).values
        if m.sum() < MIN_N: continue
        yi, yj = Y[m].sum(), Y[~m].sum(); ni, nj = yi.sum(), yj.sum()
        d = np.log((yi + a) / (ni + a0 - yi - a)) - np.log((yj + a) / (nj + a0 - yj - a))
        out[g] = d / np.sqrt(1 / (yi + a) + 1 / (yj + a))
    return pd.DataFrame(out)


def kappa(x, y):
    po = (x == y).mean(); px, py = x.mean(), y.mean(); pe = px * py + (1 - px) * (1 - py)
    return np.nan if pe == 1 else (po - pe) / (1 - pe)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed", choices=["open", "closed"])
    ap.add_argument("--tables", default="/home/user/work/tables")
    ap.add_argument("--private", default="/home/user/work/analysis", help="folder for named outputs (outside the repository)")
    ap.add_argument("--cap", type=int, default=20, help="maximum sources per host in the capped prevalence")
    ap.add_argument("--reps", type=int, default=50, help="random draws for the capped prevalence (at most 300)")
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    S = load(a.tables, a.layer); D, B = S.docs, S.B
    out = os.path.join(RESULTS, a.layer, "36_robustness"); os.makedirs(out, exist_ok=True)
    name = pd.Series(S.name); anyp = B.sum(axis=1) > 0; main_every = S.sets["main"]
    NS = {k: v & anyp for k, v in S.sets.items()}      # shares are among sources that express at least one principle, as in the report
    main_ = NS["main"]
    L = [f"# Robustness ({a.layer} layer)", ""]

    # ---- 1. prevalence under alternative sets
    trunc = truthy(D.excerpt_is_truncated)
    alt = {"main (default)": main_, "main_all": NS["main_all"], "both_sets": NS["both_sets"], "governance": NS["governance"],
           "full documents": main_ & (D.page_quality == "full_document"), "English": main_ & (D.language == "en"),
           "other languages": main_ & (D.language != "en"), "untruncated texts": main_ & ~trunc}
    P, K, N = {}, {}, {}
    for k_, m in alt.items(): K[k_], N[k_], P[k_] = prevalence(B, m)
    Hm = host_matrix(B[main_], D.host); P["organisation level"] = Hm.mean(); N["organisation level"] = len(Hm); K["organisation level"] = Hm.sum()
    rng = np.random.default_rng(a.seed); hosts_main = D.host[main_]
    caps = []
    for _ in range(min(a.reps, 300)):
        sh = hosts_main.sample(frac=1, random_state=int(rng.integers(1 << 31)))
        idx = sh.groupby(sh).head(a.cap).index
        caps.append(B.loc[idx].mean())
    capped = pd.concat(caps, axis=1); P[f"hosts capped at {a.cap}"] = capped.mean(axis=1); N[f"hosts capped at {a.cap}"] = len(idx)
    K[f"hosts capped at {a.cap}"] = (capped.mean(axis=1) * len(idx)).round()
    for k_, m in (("physical (default)", NS["physical"]), ("physical3", NS["physical3"])): K[k_], N[k_], P[k_] = prevalence(B, m)
    rows, moves = [], []
    for k_ in P:
        base = P["physical (default)"] if k_ == "physical3" else P["main (default)"]
        if k_ in ("main (default)", "physical (default)"): continue
        r, mv = compare(base, P[k_], k_); r["n_sources"] = N[k_]; rows.append(r)
        moves += [{"set": k_, "principle": i, "name": S.name[i], "rank_change": int(v)} for i, v in mv.items()]
    RC = pd.DataFrame(rows); RC.to_csv(os.path.join(out, "prevalence_rank_correlation.csv"), index=False)
    MV = pd.DataFrame(moves, columns=["set", "principle", "name", "rank_change"]); MV.to_csv(os.path.join(out, "prevalence_rank_moves.csv"), index=False)
    PT = pd.DataFrame(P); PT.insert(0, "name", name); PT.index.name = "principle"
    for k_ in P:
        small = (K[k_] > 0) & (K[k_] < MIN_K)
        PT.loc[small.reindex(PT.index).fillna(False).astype(bool), k_] = np.nan
    PT.to_csv(os.path.join(out, "prevalence_by_set.csv"))
    pd.DataFrame({"set": list(N), "n_sources": list(N.values())}).to_csv(os.path.join(out, "set_sizes.csv"), index=False)
    L += ["## Prevalence under alternative source sets", "",
          "Shares are among sources that express at least one principle. Spearman correlation of the principle ranking with the default (main corpus; physical3 against physical); principles moving more than 15 ranks:", ""]
    for r in RC.itertuples():
        mv = MV[MV.set == r.set].reindex(MV[MV.set == r.set].rank_change.abs().sort_values(ascending=False).index).head(4)
        L.append(f"- {r.set} (n = {r.n_sources}): rho = {r.spearman_rho:.3f}; {r.n_rank_moves_over_15} moves"
                 + (": " + ", ".join(f"{x.name} ({x.rank_change:+d})" for x in mv.itertuples()) if len(mv) else ""))

    # ---- 2. physical vs general log odds ratios
    gen = NS["general"]
    o0 = odds_table(B, NS["physical"], gen); o3 = odds_table(B, NS["physical3"], gen)
    Hp, Hg = host_matrix(B[NS["physical"]], D.host), host_matrix(B[gen], D.host)
    H = pd.concat([Hp, Hg], keys=["p", "g"]); H.index = [f"{x}|{y}" for x, y in H.index]
    oh = odds_table(H, pd.Series(H.index.str.startswith("p|"), index=H.index), pd.Series(H.index.str.startswith("g|"), index=H.index))
    LO = pd.DataFrame({"principle": S.ids, "name": name.values, "lor_default": o0.log_odds_ratio.values, "q_default": o0.q.values,
                       "lor_physical3": o3.log_odds_ratio.values, "q_physical3": o3.q.values,
                       "lor_organisation": oh.log_odds_ratio.values, "q_organisation": oh.q.values})
    for c in ("physical3", "organisation"): LO[f"sign_change_{c}"] = np.sign(LO.lor_default) != np.sign(LO[f"lor_{c}"])
    LO.to_csv(os.path.join(out, "physical_general_lor_robustness.csv"), index=False)
    L += ["", "## Physical versus general log odds ratios", "",
          f"Default: {int(NS['physical'].sum())} physical vs {int(gen.sum())} general sources; physical3: {int(NS['physical3'].sum())} physical sources; "
          f"organisation level: {len(Hp)} host groups with physical sources vs {len(Hg)} with general sources."]
    for c in ("physical3", "organisation"):
        sc = LO[LO[f"sign_change_{c}"]]; scn = sc[(sc.q_default < .05) & (LO[f"q_{c}"].reindex(sc.index) < .05)]
        L.append(f"- {c}: Pearson r = {stats.pearsonr(LO.lor_default, LO[f'lor_{c}']).statistic:.3f}, Spearman rho = "
                 f"{stats.spearmanr(LO.lor_default, LO[f'lor_{c}']).statistic:.3f}; {len(sc)} sign changes, {len(scn)} of them significant (q < 0.05) under both"
                 + (": " + ", ".join(scn.name) if len(scn) else "") + (f" (sign changes among non-significant: " + ", ".join(sc.name.head(6)) + ")" if len(sc) else ""))
    fig, axs = plt.subplots(1, 2, figsize=(7.1, 3.4), sharey=True)
    for ax, c, lab in zip(axs, ("physical3", "organisation"), ("physical-AI sources rated physical by all three readers", "organisation level")):
        ax.axhline(0, color="0.8", lw=0.6); ax.axvline(0, color="0.8", lw=0.6)
        ax.scatter(LO[f"lor_{c}"], LO.lor_default, s=8, color="#257de0", alpha=0.7, lw=0)
        lim = [min(LO[["lor_default", f"lor_{c}"]].min()) - .2, max(LO[["lor_default", f"lor_{c}"]].max()) + .2]
        ax.plot(lim, lim, color="0.5", lw=0.6, ls="--"); ax.set_xlabel(f"log odds ratio, {lab}")
        ax.set_title(f"r = {stats.pearsonr(LO.lor_default, LO[f'lor_{c}']).statistic:.2f}", loc="left")
        ax.spines[["top", "right"]].set_visible(False)
    axs[0].set_ylabel("log odds ratio, default (physical vs general)")
    fig.suptitle("Physical-versus-general contrast per principle under alternative counting (main corpus, 128 principles)", x=0.01, ha="left", fontsize=8)
    fig.tight_layout(); save(fig, os.path.join(out, "lor_robustness_scatter"))

    # ---- 3. length
    nprin = B[main_].sum(axis=1); words = D.text_words[main_]
    ok = words.notna()
    rho_len = stats.spearmanr(words[ok], nprin[ok]).statistic
    terc = pd.qcut(words[ok], 3, labels=["short", "medium", "long"])
    top20 = P["main (default)"].nlargest(20).index
    LT = pd.DataFrame({t: B.loc[terc.index[terc == t], top20].mean() for t in ["short", "medium", "long"]})
    edges = words[ok].quantile([0, 1 / 3, 2 / 3, 1]).round().astype(int).tolist()
    LT.insert(0, "name", name[top20]); LT.index.name = "principle"; LT.to_csv(os.path.join(out, "length_terciles_top20.csv"))
    np_by = nprin[ok].groupby(terc).agg(["mean", "median", "size"])
    np_by.to_csv(os.path.join(out, "length_terciles_principles_per_source.csv"))
    fig, ax = plt.subplots(figsize=(7.1, 4.6))
    V = LT[["short", "medium", "long"]].values * 100
    im = ax.imshow(V, cmap="Blues", vmin=0, aspect="auto")
    for i in range(V.shape[0]):
        for j in range(3): ax.text(j, i, f"{V[i, j]:.0f}", ha="center", va="center", fontsize=6, color="white" if V[i, j] > 0.6 * V.max() else "black")
    ax.set_xticks(range(3), [f"{t}\n{edges[j]:,}-{edges[j + 1]:,} words\nn={int(np_by.loc[t, 'size'])}" for j, t in enumerate(["short", "medium", "long"])])
    ax.set_yticks(range(len(top20)), LT.name)
    ax.set_title("Prevalence of the 20 most common principles\nby text length tercile (main corpus, % of sources)", loc="left")
    fig.colorbar(im, ax=ax, fraction=0.03, pad=0.01).set_label("% of sources")
    fig.tight_layout(); save(fig, os.path.join(out, "length_terciles_top20"))
    ratio = (LT.long / LT.short.replace(0, np.nan))
    L += ["", "## Length", "",
          f"Spearman correlation between text length (words) and number of principles coded, main corpus: rho = {rho_len:.2f} (n = {int(ok.sum())}). "
          "Principles per source by length tercile: " + ", ".join(f"{t} {r['mean']:.1f} (median {r['median']:.0f})" for t, r in np_by.iterrows()) + ".",
          "Among the 20 most common principles, long/short prevalence ratio ranges from " + f"{ratio.min():.2f} ({LT.name[ratio.idxmin()]}) to {ratio.max():.2f} ({LT.name[ratio.idxmax()]})."]

    # ---- 4. dominant organisations
    hc = D.host[main_every].value_counts()
    top = pd.DataFrame({"rank": range(1, 16), "n_sources": hc.values[:15], "share_of_main": hc.values[:15] / int(main_every.sum())})
    top["cumulative_share"] = top.share_of_main.cumsum()
    os.makedirs(a.private, exist_ok=True)
    top.assign(host=hc.index[:15]).to_csv(os.path.join(a.private, f"36_top_hosts_{a.layer}.csv"), index=False)
    top.insert(0, "host", [f"{'largest' if i == 1 else f'number {i}'} host" for i in top["rank"]])
    top.to_csv(os.path.join(out, "dominant_hosts.csv"), index=False)
    cr = RC.set_index("set").loc[f"hosts capped at {a.cap}"]
    L += ["", "## Dominant organisations", "",
          f"{len(hc)} hosts in the main corpus. The largest host holds {hc.iloc[0]} sources ({top.share_of_main.iloc[0]:.1%}); the 15 largest hold "
          f"{top.cumulative_share.iloc[-1]:.1%}; {int((hc > a.cap).sum())} hosts have more than {a.cap} sources. Capping each host at {a.cap} randomly chosen sources "
          f"({min(a.reps, 300)} draws, {N[f'hosts capped at {a.cap}']} sources kept) gives a ranking with Spearman rho = {cr.spearman_rho:.3f} against the default "
          f"and {int(cr.n_rank_moves_over_15)} principles moving more than 15 ranks."]
    diff = (P[f"hosts capped at {a.cap}"] - P["main (default)"]) * 100
    L.append("Largest prevalence changes after capping (points): " + ", ".join(f"{S.name[i]} {diff[i]:+.1f}" for i in diff.abs().nlargest(6).index) + ".")

    # ---- 5. open versus closed
    other = "open" if a.layer == "closed" else "closed"
    if os.path.exists(os.path.join(a.tables, "matrix_closed.csv")) and os.path.exists(os.path.join(a.tables, "matrix_open.csv")):
        So = load(a.tables, "open"); Sc = load(a.tables, "closed")
        common = So.sets["main"] & Sc.sets["main"]
        Bo, Bc = So.B[common], Sc.B[common]; n = int(common.sum())
        po, pc = Bo.mean(), Bc.mean()
        kap = pd.Series({i: kappa(Bo[i].values, Bc[i].values) for i in S.ids})
        OC = pd.DataFrame({"name": name, "k_open": Bo.sum(), "k_closed": Bc.sum(), "share_open": po, "share_closed": pc,
                           "diff_pp_closed_minus_open": 100 * (pc - po), "kappa": kap})
        OC.index.name = "principle"
        for side in ("open", "closed"):
            small = (OC[f"k_{side}"] > 0) & (OC[f"k_{side}"] < MIN_K)
            OC[f"k_{side}"] = OC[f"k_{side}"].astype("Int64"); OC.loc[small, f"k_{side}"] = pd.NA; OC.loc[small, f"share_{side}"] = np.nan
        OC.to_csv(os.path.join(out, "open_vs_closed_by_principle.csv"))
        q = kap.dropna().quantile([.25, .5, .75])
        L += ["", "## Open versus closed layer", "",
              f"Sources read in both layers (main corpus): n = {n}. Principles per source: open {Bo.sum(axis=1).mean():.1f}, closed {Bc.sum(axis=1).mean():.1f}.",
              f"Per-principle prevalence: Pearson r = {stats.pearsonr(po, pc).statistic:.2f}, Spearman rho = {stats.spearmanr(po, pc).statistic:.2f}.",
              f"Cohen's kappa on presence per principle: median {q[.5]:.2f} (quartiles {q[.25]:.2f} to {q[.75]:.2f}); "
              f"{int((kap > .6).sum())} principles above 0.6, {int((kap < .2).sum())} below 0.2.",
              "Found much more often by the closed coding (points): " + ", ".join(f"{S.name[i]} +{d:.0f}" for i, d in OC.diff_pp_closed_minus_open.nlargest(8).items()) + ".",
              "Found more often by the open extraction: " + ", ".join(f"{S.name[i]} {d:.0f}" for i, d in OC.diff_pp_closed_minus_open.nsmallest(5).items()) + "."]
        both_norm = common & (So.B.sum(axis=1) > 0) & (Sc.B.sum(axis=1) > 0)
        voices = [v for v in VOICE_ORDER if (both_norm & (D.voice == v)).sum() >= MIN_N]
        zo = weighted_log_odds(So.B[both_norm], D.voice[both_norm], voices); zc = weighted_log_odds(Sc.B[both_norm], D.voice[both_norm], voices)
        rows = [{"voice": v, "n_sources": int((both_norm & (D.voice == v)).sum()), "spearman_z": stats.spearmanr(zo[v], zc[v]).statistic,
                 "top10_overlap": len(set(zo[v].nlargest(10).index) & set(zc[v].nlargest(10).index))} for v in zo.columns]
        VA = pd.DataFrame(rows, columns=["voice", "n_sources", "spearman_z", "top10_overlap"]); VA.to_csv(os.path.join(out, "open_vs_closed_voice_distinctiveness.csv"), index=False)
        L.append("Voice distinctiveness (weighted log-odds z, normative in both layers), Spearman between layers: "
                 + ("; ".join(f"{r.voice} (n = {r.n_sources}) {r.spearman_z:.2f}, top-10 overlap {r.top10_overlap}" for r in VA.itertuples()) or "no voice has 15 sources in both layers") + ".")
        fig, axs = plt.subplots(1, 2, figsize=(7.1, 3.2))
        axs[0].scatter(po * 100, pc * 100, s=8, color="#257de0", alpha=.7, lw=0); m_ = max(po.max(), pc.max()) * 100
        axs[0].plot([0, m_], [0, m_], color="0.5", lw=.6, ls="--")
        axs[0].set_xlabel("% of sources, open extraction"); axs[0].set_ylabel("% of sources, closed coding")
        axs[0].set_title(f"Prevalence per principle (n = {n} sources)", loc="left")
        axs[1].hist(kap.dropna(), bins=20, range=(-.2, 1), color="#257de0", edgecolor="white")
        axs[1].set_xlabel("Cohen's kappa on presence, per principle"); axs[1].set_ylabel("principles")
        axs[1].set_title("Agreement between layers, source level", loc="left")
        for ax in axs: ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout(); save(fig, os.path.join(out, "open_vs_closed"))

    L += ["", "## Caveats", "",
          "- Alternative sets overlap heavily with the default, so high correlations are partly mechanical; rank moves are the informative part.",
          "- Organisation level uses the web host as the organisation; some hosts publish for many organisations and some organisations use several hosts.",
          f"- The open-versus-closed comparison uses only sources read in both layers; it is provisional until the {'closed' if a.layer == 'open' else other} coding is complete."]
    open(os.path.join(out, "36_robustness_summary.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
