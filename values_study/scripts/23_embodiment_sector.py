"""Which machines and which sectors attract which values, within physical-AI normative sources.

    python3 23_embodiment_sector.py [--layer closed|open] [--tables DIR] [--min-n 30]

Within the normative physical-AI sources of the main corpus: prevalence of every principle by physical-AI type
(multi-label: a source counts under every type it covers; "other" dropped; types with at least --min-n sources) and
by sector ("cross_sector" dropped as a group but kept in the comparison base). Each type or sector is compared with
the physical sources not of that type: odds_table (points, log odds ratio, BH q across the table) and the weighted
log-odds z of share of voice. Also prevalence by family, and counts of sources by type and voice and by type and
region (counts under 5 shown as "<5").

Writes to results/<layer>/embodiment_sector/: prevalence_<dim>.csv, versus_rest_<dim>.csv, top_<dim>.csv (8 most
distinctive principles per group), families_<dim>.csv, type_by_voice.csv, type_by_region.csv, heatmaps (type by
physical-specific principles, type by family, sector by family) as PNG and PDF, and embodiment_sector_summary.md.
"""
import argparse, importlib, os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):  # small models; extra threads only contend on a busy machine
    os.environ.setdefault(_v, "1")


import numpy as np
import pandas as pd
from analysis_common import load, odds_table, bh, explode, VOICE_ORDER

G = importlib.import_module("21_groups")


def memberships(S, base, col, drop):
    """{group: index of base sources in it} for a multi-label column, largest first."""
    E = explode(S.docs[base], col)
    E = E[~E[col].isin(drop)]
    return {g: pd.Index(d.key.unique()) for g, d in sorted(E.groupby(col), key=lambda x: -x[1].key.nunique())}


def analyse(S, B, base_idx, groups, ids):
    """Prevalence and distinctiveness of every principle for overlapping groups against base sources not in the group."""
    prev = G.prevalence(B, groups, ids).merge(G.group_names(S, ids), on="principle")
    V = []
    for g, idx in groups.items():
        a = B.index.isin(idx); r = B.index.isin(base_idx) & ~a
        t = odds_table(B, a, r, ids); t["fw_z"] = G.fightin_words(t.k_a, t.k_b)
        V.append(t.assign(group=g))
    V = pd.concat(V, ignore_index=True); V["q"] = bh(V.p.values); V["notable"] = G.notable(V)
    V = G.group_names(S, ids).merge(V, on="principle")
    top = (V[(V.q < .05) & (V.k_a >= 5) & (V.fw_z > 0)].sort_values("fw_z", ascending=False).groupby("group", sort=False).head(8))
    return prev, V, top


def family_prev(S, B, groups):
    fams = [f["id"] for f in S.cb["families"]]
    FB = pd.DataFrame({S.fam_name[f]: B[[i for i in S.ids if S.family[i] == f]].max(axis=1) for f in fams})
    return pd.DataFrame({g: FB.loc[idx].mean() for g, idx in groups.items()})


def crosstab(idx_by_group, labels, order):
    T = pd.DataFrame({g: labels.loc[idx].value_counts() for g, idx in idx_by_group.items()}).T.fillna(0).astype(int)
    T = T[[c for c in order if c in T.columns]]
    return T.astype(object).where(~T.isin([1, 2, 3, 4]), "<5")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed", choices=["closed", "open"])
    ap.add_argument("--tables", default="/home/user/work/tables")
    ap.add_argument("--min-n", type=int, default=30)
    a = ap.parse_args()
    S = load(a.tables, a.layer)
    out = G.outdir(a.layer, "embodiment_sector"); pre = os.path.join(out, "")
    base = S.sets["physical"] & S.sets["normative"]
    B, ids, D = S.B[base], S.ids, S.docs[base]
    allphys = S.docs.index[S.sets["physical"]]
    res, lines = {}, []
    for dim, col, drop in (("type", "physical_ai_types", ["other"]), ("sector", "sectors", ["cross_sector"])):
        groups = {g: i for g, i in memberships(S, base, col, drop).items() if len(i) >= a.min_n}
        prev, V, top = analyse(S, B, B.index, groups, ids)
        F = family_prev(S, B, groups)
        n_all = {g: len(memberships(S, S.sets["physical"], col, drop).get(g, [])) for g in groups}
        G.write_csv(prev, pre + f"prevalence_{dim}.csv")
        G.write_csv(V.rename(columns={"n_a": "n", "k_a": "k", "share_a": "share", "n_b": "n_rest", "k_b": "k_rest", "share_b": "share_rest"}), pre + f"versus_rest_{dim}.csv")
        G.write_csv(top[["group", "principle", "name", "family", "scope", "k_a", "share_a", "share_b", "diff_pp", "log_odds_ratio", "q", "fw_z"]]
                    .rename(columns={"k_a": "k", "share_a": "share", "share_b": "share_rest"}), pre + f"top_{dim}.csv")
        G.write_csv(F.reset_index(names="family"), pre + f"families_{dim}.csv")
        coln = {g: len(i) for g, i in groups.items()}
        label = "physical-AI types" if dim == "type" else "sectors"
        res[dim] = (groups, prev, V, top, F, coln, n_all, label)

    # heatmaps
    groups, prev, V, top, F, coln, n_all, label = res["type"]
    P = prev.pivot(index="principle", columns="group", values="share")[list(groups)]
    phys = [i for i in ids if S.scope[i] != "general"]
    gen = list(B[[i for i in ids if S.scope[i] == "general"]].mean().sort_values(ascending=False).index[:20])
    G.heatmap(S, P.loc[phys + gen], pre + "heatmap_type_principles",
              f"Share of physical-AI normative sources expressing each principle, by machine type (physical-specific and 'both' principles, plus the 20 general principles most common in physical sources; n per type)", col_n=coln)
    for dim in ("type", "sector"):
        groups, prev, V, top, F, coln, n_all, label = res[dim]
        family_heatmap(S, F, coln, pre + f"heatmap_{dim}_family", f"Share of physical-AI normative sources expressing each family, by {label} (n per group)")

    # who talks about which machines
    tgroups = {g: i for g, i in memberships(S, S.sets["physical"], "physical_ai_types", ["other"]).items() if len(i) >= a.min_n}
    PD = S.docs[S.sets["physical"]]
    tv = crosstab(tgroups, PD.voice, VOICE_ORDER); tr = crosstab(tgroups, PD.wb_region.replace("", "unknown"), list(PD.wb_region.replace("", "unknown").value_counts().index))
    tv.reset_index(names="type").to_csv(pre + "type_by_voice.csv", index=False); tr.reset_index(names="type").to_csv(pre + "type_by_region.csv", index=False)

    # summary
    pc = lambda x: f"{100 * x:.0f}%"
    L = [f"# Machines, sectors and values ({S.layer} layer)", "",
         f"Base: {int(base.sum())} normative physical-AI sources of the main corpus (of {int(S.sets['physical'].sum())} physical-AI sources). "
         f"Types and sectors overlap (a source counts under each it covers); each is compared with the physical normative sources not in it. "
         f"Groups with at least {a.min_n} normative sources. 'Notable': BH q < 0.05 across the table and at least 5 points or OR beyond 1.5/0.67. "
         "All statements describe this corpus.", ""]
    for dim in ("type", "sector"):
        groups, prev, V, top, F, coln, n_all, label = res[dim]
        L += [f"## Which {label} attract which values (most distinctive principles, share in group vs other physical sources)", ""]
        for g in groups:
            t = top[top.group == g].head(5)
            fam = F[g].idxmax()
            L.append(f"- **{g}** (n={coln[g]} normative of {n_all[g]}): " + ("; ".join(f"{n} ({pc(x)} vs {pc(y)})" for n, x, y in zip(t.name, t.share_a, t.share_b)) or "none notable")
                     + f". Most common family: {fam} ({pc(F.loc[fam, g])}).")
        L.append("")
    L += ["## Who talks about which machines", "", "Counts of physical-AI sources (main corpus) by type and voice are in type_by_voice.csv; by type and region in type_by_region.csv. Largest voice per type: "
          + "; ".join(f"{g} {PD.loc[i, 'voice'].value_counts().index[0]} ({pc(PD.loc[i, 'voice'].value_counts(normalize=True).iloc[0])})" for g, i in tgroups.items()) + ".",
          "", "## Caveats", "", "- 'robots in general' overlaps every other type; distinctiveness of a type is relative to all other physical sources, including those that also cover it under another label.",
          "- Types and sectors come from the first-pass reading, one reader per source."]
    open(pre + "embodiment_sector_summary.md", "w").write("\n".join(L) + "\n")
    print("embodiment and sector done")


def family_heatmap(S, F, coln, path, title):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(180 * G.MM, 110 * G.MM))
    im = ax.imshow(F.values, aspect="auto", cmap="Blues", vmin=0, vmax=F.values.max())
    ax.set_yticks(range(len(F))); ax.set_yticklabels(F.index)
    ax.set_xticks(range(F.shape[1])); ax.set_xticklabels([f"{c.replace('_', ' ')} ({coln[c]})" for c in F.columns], rotation=60, ha="right")
    for (i, j), v in np.ndenumerate(F.values):
        ax.text(j, i, f"{100 * v:.0f}", ha="center", va="center", fontsize=5.5, color="white" if v > .6 * F.values.max() else "black")
    ax.spines[:].set_visible(False)
    fig.colorbar(im, ax=ax, fraction=.03).set_label("share of sources (cell labels in %)")
    ax.set_title(title, loc="left")
    G.savefig(fig, path)


if __name__ == "__main__":
    main()
