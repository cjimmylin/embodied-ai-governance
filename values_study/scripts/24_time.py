"""How the principles expressed in the corpus change over time.

    python3 24_time.py [--layer closed|open] [--tables DIR] [--from-year 2015]

In the main corpus: undated sources by voice and document form, and how many years come from the web address;
sources per year 2010-2026 (all, physical, general, normative); prevalence of each principle and family by period
among normative sources, physical and general separately; per-principle trend from a binomial GLM
expressed ~ year (centred) + physical + C(voice6) on normative dated sources from --from-year on, SE clustered by
web host (repeated within physical sources without the physical term), odds ratio per year and BH q; first
appearance of each principle in physical sources (first year with at least 3 sources expressing it, first year with
any, and the year by which half its dated count was reached).

Writes to results/<layer>/time/: undated.csv, sources_per_year.csv, period_principles.csv, period_families.csv,
trends.csv, first_appearance.csv, fig_rising_falling, fig_family_area_physical, fig_first_appearance (PNG and PDF)
and time_summary.md. The corpus was collected in 2026: recent years are over-represented and trends describe the
corpus, not the world.
"""
import argparse, importlib, os, textwrap
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):  # small models; extra threads only contend on a busy machine
    os.environ.setdefault(_v, "1")


import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from analysis_common import load, wilson, bh, PERIOD_ORDER

G = importlib.import_module("21_groups")
MM = G.MM
VOICE6 = {"government": "government and regulators", "regulator": "government and regulators", "intergovernmental": "intergovernmental",
          "industry": "industry and standards", "standards body": "industry and standards", "academia": "academia and think tanks",
          "think tank": "academia and think tanks", "news media": "media and other", "other": "media and other"}


def trends(S, idx, ids, physical_term):
    D = S.docs.loc[idx]
    X = pd.DataFrame({"yc": D.year - D.year.mean(), "physical": D.physical.astype(int), "host": D.host,
                      "voice6": D.voice.map(VOICE6).fillna("civil society and other advocates")}, index=idx)
    f = "y ~ yc + C(voice6)" + (" + physical" if physical_term else "")
    rows = []
    for p in ids:
        y = S.B.loc[idx, p]
        if y.sum() < 20:
            rows.append({"principle": p, "k": int(y.sum()), "status": "fewer than 20 sources"}); continue
        r, why = G.cluster_logit(f, X.assign(y=y.values), "host", focus="yc")
        if r is None:
            rows.append({"principle": p, "k": int(y.sum()), "status": why}); continue
        b, se = r.params["yc"], r.bse["yc"]
        rows.append({"principle": p, "k": int(y.sum()), "status": "ok", "or_per_year": np.exp(b), "lo": np.exp(b - 1.96 * se),
                     "hi": np.exp(b + 1.96 * se), "p": r.pvalues["yc"]})
    T = pd.DataFrame(rows); T["n"] = len(idx); T["q"] = bh(T.p.values) if "p" in T else np.nan
    return T


def by_period(B, D, idx, cols, label):
    rows = []
    for per in PERIOD_ORDER:
        sub = idx[D.loc[idx, "period"].eq(per)]
        n = len(sub); k = B.loc[sub, cols].sum().values
        p, lo, hi = wilson(k, n)
        small = n < 15
        rows.append(pd.DataFrame({"subset": label, "period": per, "principle": cols, "n": n, "k": k,
                                  "share": np.where(small, np.nan, p), "lo": np.where(small, np.nan, lo), "hi": np.where(small, np.nan, hi)}))
    return pd.concat(rows, ignore_index=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed", choices=["closed", "open"])
    ap.add_argument("--tables", default="/home/user/work/tables")
    ap.add_argument("--from-year", type=int, default=2015)
    a = ap.parse_args()
    S = load(a.tables, a.layer)
    pre = os.path.join(G.outdir(a.layer, "time"), "")
    D, sets, ids = S.docs, S.sets, S.ids
    m = sets["main"]; DM = D[m]
    dated = DM.year.notna()

    # undated sources
    U = pd.concat([pd.DataFrame({"variable": v, "group": DM[v].values, "undated": (~dated).values}).groupby(["variable", "group"]).undated.agg(["size", "sum"])
                   for v in ("voice", "document_form")]).reset_index().rename(columns={"size": "n", "sum": "undated"})
    U = U[U.n >= 5]; U["share_undated"] = U.undated / U.n
    G.write_csv(U, pre + "undated.csv")
    from_url = int((DM.year_source == "web address").sum())

    # sources per year
    yrs = range(2010, 2027)
    Y = pd.DataFrame({"year": list(yrs)})
    for lab, mask in (("all", m), ("physical", sets["physical"]), ("general", sets["general"]), ("normative", sets["normative"]),
                      ("physical_normative", sets["physical"] & sets["normative"])):
        Y[lab] = [int(((D.year == y) & mask).sum()) for y in yrs]
    G.write_csv(Y, pre + "sources_per_year.csv")

    # prevalence by period
    fams = [f["id"] for f in S.cb["families"]]
    FB = pd.DataFrame({f: S.B[[i for i in ids if S.family[i] == f]].max(axis=1) for f in fams})
    nidx = {s: D.index[sets["normative"] & sets[s]] for s in ("physical", "general")}
    PP = pd.concat([by_period(S.B, D, nidx[s], ids, s) for s in nidx]).merge(G.group_names(S, ids), on="principle")
    PF = pd.concat([by_period(FB, D, nidx[s], fams, s) for s in nidx]).rename(columns={"principle": "family"})
    PF["name"] = PF.family.map(S.fam_name)
    G.write_csv(PP, pre + "period_principles.csv"); G.write_csv(PF, pre + "period_families.csv")

    # trends
    base = D.index[sets["normative"] & (D.year >= a.from_year)]
    pbase = base[D.loc[base, "physical"]]
    T = pd.concat([trends(S, base, ids, True).assign(subset="all normative"), trends(S, pbase, ids, False).assign(subset="physical normative")])
    T = T.merge(G.group_names(S, ids), on="principle")
    T["notable"] = (T.q < .05) & ((T.or_per_year >= 1.1) | (T.or_per_year <= 1 / 1.1))
    G.write_csv(T, pre + "trends.csv")
    ok = T[(T.status == "ok") & (T.q < .05)]
    rise = {s: d.nlargest(12, "or_per_year") for s, d in ok[ok.or_per_year > 1].groupby("subset")}
    fall = {s: d.nsmallest(12, "or_per_year") for s, d in ok[ok.or_per_year < 1].groupby("subset")}

    # first appearance within physical sources
    pd_ = D.index[sets["physical"] & D.year.notna()]
    yy = D.loc[pd_, "year"].astype(int)
    rows = []
    for p in ids:
        per = S.B.loc[pd_, p].groupby(yy).sum().sort_index()
        cum = per.cumsum(); tot = per.sum()
        rows.append({"principle": p, "k_dated_physical": int(tot), "first_any": per[per > 0].index.min() if tot else np.nan,
                     "first_3": per[per >= 3].index.min() if (per >= 3).any() else np.nan,
                     "half_year": cum[cum >= tot / 2].index.min() if tot else np.nan})
    FA = G.group_names(S, ids).merge(pd.DataFrame(rows), on="principle")
    G.write_csv(FA, pre + "first_appearance.csv")

    fig_small_multiples(S, PP, rise.get("all normative", pd.DataFrame()), fall.get("all normative", pd.DataFrame()), pre + "fig_rising_falling")
    fig_family_area(S, FB, D, sets, pre + "fig_family_area_physical")
    fig_first(FA[FA.scope == "physical_ai_specific"], pre + "fig_first_appearance")

    pc = lambda x: f"{100 * x:.0f}%"
    lst = lambda d: "; ".join(f"{n} (OR {o:.2f} per year, k={k})" for n, o, k in zip(d.name, d.or_per_year, d.k)) if len(d) else "none at q < 0.05"
    recent = Y.loc[Y.year >= 2023, "all"].sum() / max(Y["all"].sum(), 1)
    L = [f"# Change over time ({S.layer} layer)", "",
         "The corpus was collected in 2026 by searching for current material, so recent years are heavily over-represented and older "
         "documents survive selectively. Trends describe this corpus, not the world's governance.", "",
         f"- Main corpus: {int(m.sum())} sources, {int(dated.sum())} with a year ({int((~dated).sum())} undated); {from_url} years come from the web address rather than the reading. "
         f"Undated shares are highest for: " + "; ".join(f"{r.group} {pc(r.share_undated)} (n={r.n})" for r in U[U.n >= 30].nlargest(5, "share_undated").itertuples()) + ".",
         f"- {pc(recent)} of sources dated 2010-2026 are from 2023 or later. Sources per year 2015-2026: " + ", ".join(f"{y}: {n}" for y, n in zip(Y.year, Y["all"]) if y >= 2015) + ".",
         f"- Trend models: {len(base)} normative dated sources from {a.from_year} ({len(pbase)} physical); {int((T.status == 'ok').sum())} principle fits; "
         f"{int(T.notable.sum())} notable trends (q < 0.05, OR per year beyond 1.1/0.91) across both subsets.",
         "- Fastest rising (all normative): " + lst(rise.get("all normative", [])) + ".",
         "- Fastest falling (all normative): " + lst(fall.get("all normative", [])) + ".",
         "- Fastest rising (physical normative): " + lst(rise.get("physical normative", [])) + ".",
         "- Fastest falling (physical normative): " + lst(fall.get("physical normative", [])) + ".",
         "- Families in physical normative sources, earliest vs latest period: " + "; ".join(
             f"{n} {pc(x)} -> {pc(y)}" for n, x, y in zip(PF[(PF.subset == 'physical') & (PF.period == PERIOD_ORDER[0])].name,
                                                       PF[(PF.subset == 'physical') & (PF.period == PERIOD_ORDER[0])].share,
                                                       PF[(PF.subset == 'physical') & (PF.period == PERIOD_ORDER[-1])].share)) + ".",
         "- Earliest physical-specific principles (first year with at least 3 physical sources): " + "; ".join(
             f"{n} {int(y)}" for n, y in FA[FA.scope == 'physical_ai_specific'].dropna(subset=['first_3']).sort_values('first_3').head(8)[['name', 'first_3']].values) + ".",
         "", "## Caveats", "",
         "- Period n differs greatly (the earliest period is small); shares for periods under 15 sources are blank.",
         "- Year is the reading's issue date when available, else a year in the web address; undated sources are excluded from trends.",
         "- Trend models adjust for physical focus and a 6-group voice, with SE clustered by organisation (web host)."]
    open(pre + "time_summary.md", "w").write("\n".join(L) + "\n")
    print("time done")


def fig_small_multiples(S, PP, rise, fall, path):
    sel = list(rise.principle) + list(fall.principle)
    if not sel: return
    nc = 5; nr = int(np.ceil(len(sel) / nc))
    fig, axes = plt.subplots(nr, nc, figsize=(180 * MM, 40 * nr * MM), sharex=True, squeeze=False)
    x = np.arange(len(PERIOD_ORDER))
    for ax, p in zip(axes.flat, sel):
        for sub, c in (("physical", G.BLUE), ("general", G.ORANGE)):
            d = PP[(PP.principle == p) & (PP.subset == sub)].set_index("period").reindex(PERIOD_ORDER)
            ax.fill_between(x, 100 * d.lo, 100 * d.hi, color=c, alpha=.2, lw=0)
            ax.plot(x, 100 * d.share, color=c, lw=1.2, marker="o", ms=2.5, label=f"{sub}-AI")
        nm = S.name[p]
        ax.set_title(textwrap.fill(("\u2191 " if p in set(rise.principle) else "\u2193 ") + nm, 30), fontsize=6.5, loc="left")
        ax.tick_params(labelsize=6)
    for ax in axes.flat[len(sel):]: ax.axis("off")
    for ax in axes[-1]: ax.set_xticks(x); ax.set_xticklabels(["–2016", "17–19", "20–22", "23–24", "25–26"], rotation=45, fontsize=6)
    fig.supylabel("share of normative sources, %", fontsize=7)
    axes.flat[0].legend(frameon=False, fontsize=6)
    fig.suptitle("Principles with the fastest rising (↑) and falling (↓) trends, share by period with 95% intervals", fontsize=8, x=.01, ha="left")
    fig.tight_layout()
    G.savefig(fig, path)


def fig_family_area(S, FB, D, sets, path):
    idx = D.index[sets["physical"] & sets["normative"] & D.year.between(2010, 2026)]
    yrs = D.loc[idx, "year"].astype(int)
    n = yrs.value_counts()
    idx = idx[yrs >= n[n >= 20].index.min()]; yrs = yrs.loc[idx]  # start at the first year with at least 20 sources
    mentions = S.B.loc[idx].T.groupby(lambda i: S.family[i]).sum().T.groupby(yrs).sum()
    share = mentions.div(mentions.sum(axis=1), axis=0)
    fams = [f["id"] for f in S.cb["families"]]
    share = share[fams]
    n = yrs.value_counts().sort_index()
    cols = plt.get_cmap("tab20").colors
    fig, ax = plt.subplots(figsize=(180 * MM, 105 * MM))
    ax.stackplot(share.index, 100 * share.T.values, labels=[S.fam_name[f] for f in fams], colors=cols[:len(fams)], edgecolor="white", lw=.3)
    ax.set_xlim(share.index.min(), share.index.max()); ax.set_ylim(0, 100)
    ax.set_xticks(share.index); ax.set_xticklabels([f"{y}\n({n.get(y, 0)})" for y in share.index], fontsize=6)
    ax.set_xlabel("year (number of physical-AI normative sources)"); ax.set_ylabel("share of all principle mentions, %")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), frameon=False, fontsize=6, reverse=True)
    ax.set_title("Families of principles in physical-AI sources by year (share of mentions; from the first year with 20 or more sources)", loc="left")
    G.savefig(fig, path)


def fig_first(FA, path):
    FA = FA.dropna(subset=["first_any"]).sort_values(["first_3", "first_any"], na_position="last")
    fig, ax = plt.subplots(figsize=(180 * MM, (3.6 * len(FA) + 25) * MM))
    y = np.arange(len(FA))
    ax.hlines(y, FA.first_any, FA.half_year, color="#bbbbbb", lw=1)
    ax.scatter(FA.first_any, y, s=10, color="#999999", label="first source", zorder=3)
    ax.scatter(FA.first_3, y, s=16, color=G.BLUE, label="first year with 3 or more sources", zorder=3)
    ax.scatter(FA.half_year, y, s=16, marker="D", color=G.ORANGE, label="half of all dated sources reached", zorder=3)
    ax.set_yticks(y); ax.set_yticklabels([f"{n} ({k})" for n, k in zip(FA.name, FA.k_dated_physical)]); ax.invert_yaxis()
    ax.set_xlabel("year"); ax.legend(frameon=False, loc="lower left")
    ax.set_title("When physical-specific principles appear in physical-AI sources (number of dated sources in brackets)", loc="left")
    G.savefig(fig, path)


if __name__ == "__main__":
    main()
