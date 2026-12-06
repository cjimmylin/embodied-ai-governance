"""Corpus-wide prevalence of every principle and family, and physical-AI sources against general-AI sources.

    python3 20_prevalence.py [--layer closed|open] [--tables DIR]

In the main corpus (and within physical and general sources): sources expressing each principle, share with Wilson
interval, share emphasised (code 2), rank, and organisation-level share (a web host expresses a principle if any of
its sources does); physical versus general with odds_table (difference in points, log odds ratio, BH q). The same at
family level (a source expresses a family if it expresses any of its principles). Distribution of the number of
principles and families per source, and the share of sources that are normative by voice, document form and
physical-AI focus. Shares are among normative sources (sources that express at least one principle) unless
--denominator all is given.

Writes to results/<layer>/prevalence/: principles.csv, families.csv, per_source_counts.csv, normative_share.csv,
fig_prevalence_ranked, fig_physical_vs_general_dumbbell, fig_families_physical_vs_general (PNG and PDF) and
prevalence_summary.md.
"""
import argparse, importlib, os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):  # small models; extra threads only contend on a busy machine
    os.environ.setdefault(_v, "1")


import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from analysis_common import load, wilson, odds_table, VOICE_ORDER

G = importlib.import_module("21_groups")
MM, BLUE, ORANGE = G.MM, G.BLUE, G.ORANGE


def prevalence_block(S, B, M2, mask, hosts, prefix):
    """n, k, share, lo, hi, share emphasised, rank and organisation-level share for the columns of B within mask."""
    b = B[mask]; n = len(b); k = b.sum().values
    p, lo, hi = wilson(k, n)
    org = b.groupby(hosts[mask]).max()
    out = pd.DataFrame({"n": n, "k": k, "share": p, "lo": lo, "hi": hi}, index=B.columns)
    if M2 is not None: out["share_emphasised"] = (M2[mask] == 2).sum().values / max(n, 1)
    out["rank"] = out.k.rank(ascending=False, method="min").astype(int)
    out["org_n"] = len(org); out["org_share"] = org.mean().values
    return out.add_prefix(prefix)


def compare(S, B, M2, ids, labels, sets):
    hosts = S.docs.host
    parts = [prevalence_block(S, B, M2, sets[s], hosts, f"{s}_" if s != "main" else "") for s in ("main", "physical", "general")]
    T = pd.concat(parts, axis=1)
    o = odds_table(B, sets["physical"], sets["general"], ids).set_index("principle")[["diff_pp", "log_odds_ratio", "se", "p", "q"]]
    T = T.join(o.rename(columns=lambda c: "phys_vs_gen_" + c))
    T["notable"] = (T.phys_vs_gen_q < .05) & ((T.phys_vs_gen_diff_pp.abs() >= 5) | (T.phys_vs_gen_log_odds_ratio.abs() >= np.log(1.5)))
    return labels.join(T, on=labels.columns[0])


def fig_ranked(S, P, path):
    """Horizontal bars, one block per family (bold header row), principles by share within family."""
    P = P.set_index("principle"); y, rows, labels, heads = [], [], [], []
    pos = 0
    for f in S.cb["families"]:
        heads.append(pos); labels.append(S.fam_name[f["id"]]); y.append(pos); pos += 1
        for i in P[P.family_id == f["id"]].sort_values("share", ascending=False).index:
            rows.append(i); labels.append(P.name[i]); y.append(pos); pos += 1
    Q = P.loc[rows]; yb = [v for v in y if v not in heads]
    fig, ax = plt.subplots(figsize=(180 * MM, (2.9 * pos + 20) * MM))
    ax.barh(yb, 100 * Q.share, color=BLUE, height=.7)
    ax.errorbar(100 * Q.share, yb, xerr=[100 * (Q.share - Q.lo), 100 * (Q.hi - Q.share)], fmt="none", ecolor="#333333", lw=.5)
    ax.set_yticks(y); ax.set_yticklabels(labels); ax.set_ylim(pos - .5, -.5)
    for t, v in zip(ax.get_yticklabels(), y):
        if v in heads: t.set_fontweight("bold")
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel(f"share of sources expressing the principle, % (main corpus, n={int(Q.n.iloc[0])}; 95% Wilson interval)")
    ax.set_title("How often each principle is expressed, grouped by family", loc="left")
    G.savefig(fig, path)


def fig_dumbbell(S, P, path, k=40):
    t = P.reindex(P.phys_vs_gen_log_odds_ratio.abs().sort_values(ascending=False).index[:k]).sort_values("phys_vs_gen_log_odds_ratio")
    fig, ax = plt.subplots(figsize=(180 * MM, (4.2 * k + 25) * MM))
    y = np.arange(len(t))
    ax.hlines(y, 100 * t.general_share, 100 * t.physical_share, color="#bbbbbb", lw=1)
    ax.scatter(100 * t.general_share, y, color=ORANGE, s=14, zorder=3, label=f"general-AI sources (n={int(P.general_n.iloc[0])})")
    ax.scatter(100 * t.physical_share, y, color=BLUE, s=14, zorder=3, label=f"physical-AI sources (n={int(P.physical_n.iloc[0])})")
    mark = {"physical_ai_specific": "■ ", "both": "◒ ", "general": "□ "}
    ax.set_yticks(y); ax.set_yticklabels([mark[s] + n + ("" if q < .05 else " (n.s.)") for s, n, q in zip(t.scope, t.name, t.phys_vs_gen_q)])
    ax.set_xlabel("share of sources expressing the principle, %")
    ax.set_title(f"The {k} principles that most separate physical-AI from general-AI sources (largest absolute log odds ratio)", loc="left")
    ax.legend(loc="lower right", frameon=False, title="\u25a0 physical-specific principle, \u25d2 both, \u25a1 general", title_fontsize=7)
    G.savefig(fig, path)


def fig_families(F, path):
    F = F.sort_values("share")
    fig, ax = plt.subplots(figsize=(180 * MM, 110 * MM))
    y = np.arange(len(F)); h = .38
    for off, s, c, lab in ((h / 2, "physical", BLUE, "physical-AI"), (-h / 2, "general", ORANGE, "general-AI")):
        ax.barh(y + off, 100 * F[f"{s}_share"], h, color=c, label=f"{lab} sources (n={int(F[f'{s}_n'].iloc[0])})")
        ax.errorbar(100 * F[f"{s}_share"], y + off, xerr=[100 * (F[f"{s}_share"] - F[f"{s}_lo"]), 100 * (F[f"{s}_hi"] - F[f"{s}_share"])], fmt="none", ecolor="#333333", lw=.5)
    ax.set_yticks(y); ax.set_yticklabels(F.name)
    ax.set_xlabel("share of sources expressing at least one principle of the family, % (95% Wilson interval)")
    ax.legend(frameon=False, loc="lower right"); ax.set_title("Families of principles in physical-AI and general-AI sources", loc="left")
    G.savefig(fig, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed", choices=["closed", "open"])
    ap.add_argument("--tables", default="/home/user/work/tables")
    ap.add_argument("--denominator", default="normative", choices=["normative", "all"])
    a = ap.parse_args()
    S = load(a.tables, a.layer)
    out = G.outdir(a.layer, "prevalence"); pre = os.path.join(out, "")
    D, full, ids = S.docs, S.sets, S.ids
    # Shares are among normative sources (sources that express at least one principle), as everywhere in the report;
    # --denominator all gives shares of every source instead. The share of sources that are normative is reported apart.
    sets = dict(full)
    if a.denominator == "normative":
        sets["main"] = full["normative"]; sets["physical"] = full["physical"] & full["normative"]; sets["general"] = full["general"] & full["normative"]
    den = "normative sources" if a.denominator == "normative" else "all sources"

    lab = G.group_names(S, ids).assign(family_id=[S.family[i] for i in ids], kind=[S.kind[i] for i in ids], origin=[S.origin[i] for i in ids])
    P = compare(S, S.B, S.M, ids, lab, sets)
    G.write_csv(P, pre + "principles.csv")

    fams = [f["id"] for f in S.cb["families"]]
    FB = pd.DataFrame({f: S.B[[i for i in ids if S.family[i] == f]].max(axis=1) for f in fams})
    FM = pd.DataFrame({f: S.M[[i for i in ids if S.family[i] == f]].max(axis=1) for f in fams})
    flab = pd.DataFrame({"family": fams, "name": [S.fam_name[f] for f in fams], "n_principles": [sum(S.family[i] == f for i in ids) for f in fams]})
    F = compare(S, FB, FM, fams, flab, sets)
    G.write_csv(F, pre + "families.csv")

    # per-source counts
    rows = []
    for s in ("main", "physical", "general"):
        npr, nfa = S.B[sets[s]].sum(axis=1), FB[sets[s]].sum(axis=1)
        for what, v in (("principles", npr), ("families", nfa)):
            vc = v.clip(upper=15 if what == "principles" else 16).value_counts().sort_index()
            rows += [{"set": s, "count_of": what, "value": f"{int(x)}{'+' if what == 'principles' and x == 15 else ''}", "sources": int(c), "share": c / len(v)} for x, c in vc.items()]
            rows.append({"set": s, "count_of": what, "value": "mean", "sources": len(v), "share": v.mean()})
            rows.append({"set": s, "count_of": what, "value": "median", "sources": len(v), "share": v.median()})
            rows.append({"set": s, "count_of": what, "value": "mean among normative", "sources": int((v > 0).sum()), "share": v[v > 0].mean()})
    G.write_csv(pd.DataFrame(rows), pre + "per_source_counts.csv")

    # share normative
    m = full["main"]; norm = full["normative"][m]
    rows = []
    for var, order in (("voice", VOICE_ORDER), ("document_form", None), ("physical", None)):
        x = D.loc[m, var].astype(str)
        for gname in (order or list(x.value_counts().index)):
            n = int((x == gname).sum()); k = int(norm[x == gname].sum())
            if n < 5: continue
            p, lo, hi = wilson(k, n)
            rows.append({"variable": var, "group": {"True": "physical", "False": "general"}.get(gname, gname), "n": n, "k": k,
                         "share": float(p) if n >= 15 else np.nan, "lo": float(lo) if n >= 15 else np.nan, "hi": float(hi) if n >= 15 else np.nan})
    NS = pd.DataFrame(rows); G.write_csv(NS, pre + "normative_share.csv")

    fig_ranked(S, P, pre + "fig_prevalence_ranked")
    fig_dumbbell(S, P, pre + "fig_physical_vs_general_dumbbell")
    fig_families(F, pre + "fig_families_physical_vs_general")

    # summary
    pc = lambda x: f"{100 * x:.1f}%"
    top = P.nsmallest(10, "rank"); nm = int(m.sum())
    ph, ge = P[P.notable].nlargest(8, "phys_vs_gen_diff_pp"), P[P.notable].nsmallest(8, "phys_vs_gen_diff_pp")
    cnt = pd.DataFrame(rows)
    mean_p = {s: S.B[sets[s]].sum(axis=1) for s in ("main", "physical", "general")}
    rare = P[P.k < 0.005 * int(sets["main"].sum())]
    L = [f"# Prevalence of principles ({S.layer} layer)", "",
         f"Main corpus: {nm} sources ({int(full['physical'].sum())} physical-AI, {int(full['general'].sum())} general-AI), "
         f"from {D.loc[m, 'host'].nunique()} organisations (web hosts). {int(full['normative'].sum())} sources ({pc(full['normative'].sum() / nm)}) express at least one principle "
         f"({int((full['physical'] & full['normative']).sum())} physical-AI, {int((full['general'] & full['normative']).sum())} general-AI). "
         f"Shares below are of {den}. All shares describe this corpus, not the world's governance.", "",
         "## Findings", "",
         f"- Most often expressed principles (share of {den}, organisation-level share): " + "; ".join(f"{n} {pc(s)} ({pc(o)})" for n, s, o in zip(top.name, top.share, top.org_share)) + ".",
         f"- Counting {den}, sources list on average {mean_p['main'].mean():.1f} principles (median {mean_p['main'].median():.0f}); physical-AI sources {mean_p['physical'].mean():.1f}, general-AI sources {mean_p['general'].mean():.1f}. "
         f"Among normative sources: {mean_p['main'][mean_p['main'] > 0].mean():.1f}.",
         f"- Share emphasised (code 2) is {pc((S.M[m] == 2).values.sum() / max(S.B[m].values.sum(), 1))} of all expressions.",
         f"- {len(rare)} principles are expressed by fewer than 0.5% of sources: " + ", ".join(rare.sort_values("k").name.head(15)) + (" ..." if len(rare) > 15 else "") + ".",
         f"- {int(P.notable.sum())} principles differ notably between physical and general sources (q < 0.05 and at least 5 points or OR beyond 1.5/0.67).",
         "- More common in physical-AI sources (largest differences in points): " + "; ".join(f"{n} ({pc(x)} vs {pc(y)})" for n, x, y in zip(ph.name, ph.physical_share, ph.general_share)) + ".",
         "- More common in general-AI sources (largest differences in points): " + "; ".join(f"{n} ({pc(x)} vs {pc(y)})" for n, x, y in zip(ge.name, ge.physical_share, ge.general_share)) + ".",
         "- Families (physical vs general): " + "; ".join(f"{n} {pc(x)} vs {pc(y)}" for n, x, y in zip(F.name, F.physical_share, F.general_share)) + ".",
         "- Share normative by voice (main corpus): " + "; ".join(f"{r.group} {pc(r.share)} (n={r.n})" if r.n >= 15 else f"{r.group} n too small ({r.n})" for r in NS[NS.variable == 'voice'].itertuples()) + ".",
         "- Share normative by document form: " + "; ".join(f"{r.group} {pc(r.share)} (n={r.n})" for r in NS[(NS.variable == 'document_form') & (NS.n >= 15)].itertuples()) + ".",
         "", "## Caveats", "",
         "- The unit is the source; organisations with many sources weigh more. The org_share columns give the organisation-level view.",
         "- Physical versus general compares sources by topic, not by issuer; issuer mix differs between the two (see the group analyses)."]
    open(pre + "prevalence_summary.md", "w").write("\n".join(L) + "\n")
    print("prevalence done")


if __name__ == "__main__":
    main()
