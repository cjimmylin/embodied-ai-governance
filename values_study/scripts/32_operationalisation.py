"""Stated versus operationalised: which values are backed by mechanisms, binding force and named duty bearers.

Definitions: mechanisms are the principles of family F16 (assurance and enforcement mechanisms); regulatory-approach
principles are family F15; every other principle is a value. For the chosen layer (--layer open|closed):
  * mechanism backing of each value among normative main-corpus sources that express it: share expressing at least
    one mechanism, mean number of mechanisms, comparison with normative sources that do not express the value
    (Fisher test, BH q) and a breadth-adjusted logistic odds ratio with standard errors clustered by organisation
    (host); value-by-mechanism lift and conditional shares;
  * binding force from the first-pass statements (first assigned code; layer-independent): distribution of modes
    and a hardness index = binding_obligation / (binding_obligation + commitment + recommendation +
    value_statement), by principle, family, voice and physical/general; and, from the chosen layer, the share of
    sources expressing each principle whose legal force is binding;
  * duty bearers by principle and family, and the share of statements addressed to developers or operators rather
    than to governments, society or the international community;
  * an operationalisation table per principle and four quadrants (prevalence vs a composite of mechanism backing
    and hardness, median splits), for all sources and for physical sources;
  * which voices operationalise (main corpus plus supplementary documents), with an organisation-level column.
Writes CSVs, figures and 32_operationalisation_summary.md to results/<layer>/ (files prefixed 32_).
"""
import argparse, json, os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "1")  # the machine is shared

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from analysis_common import load, bh, wilson, RESULTS, VOICE_ORDER

MIN_N = 15
MODES = ["binding_obligation", "commitment", "recommendation", "value_statement", "analysis", "critique", "reported"]
HARD = MODES[:4]
DEV = ["developers_or_manufacturers", "deployers_or_operators"]
PUBLIC = ["governments_or_regulators", "everyone_or_society", "international_community"]
PLUS_LABEL = "main corpus plus supplementary documents"
BLUE, ORANGE, GREY = "#257de0", "#f47230", "#9c9c9c"
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "savefig.bbox": "tight"})


def parse():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed", choices=["open", "closed"])
    ap.add_argument("--tables", default="/home/user/work/tables")
    ap.add_argument("--assign", default="/home/user/work/assign/assign_v1.jsonl")
    return ap.parse_args()


def savefig(fig, out, name):
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(out, f"32_{name}.{ext}"), dpi=200)
    plt.close(fig)


def statements(S, path):
    """First-pass statements with their first assigned code, the source's voice and physical flag."""
    P = pd.read_csv(os.path.join(S.tables, "principles.csv"), usecols=["pid", "key", "mode", "duty_bearer"], keep_default_na=False)
    A = pd.DataFrame([json.loads(l) for l in open(path)]).drop_duplicates("pid", keep="last")
    P = P.merge(A[["pid", "code"]], on="pid")
    P = P[P.code.isin(S.ids)]
    return P.join(S.docs[["voice", "physical", "host"]], on="key")


def hardness(modes):
    c = modes.value_counts(); bo = c.get("binding_obligation", 0); den = sum(c.get(m, 0) for m in HARD)
    return bo, den


def backing(B, mech, values):
    """Per value: share of sources expressing it that express any mechanism, and the comparison with the rest."""
    anym = B[mech].max(axis=1).values; nmech = B[mech].sum(axis=1).values; rows = []
    for v in values:
        x = B[v].values == 1; k1, n1, k0, n0 = anym[x].sum(), x.sum(), anym[~x].sum(), (~x).sum()
        p = stats.fisher_exact([[k1, n1 - k1], [k0, n0 - k0]])[1] if n1 and n0 else np.nan
        rows.append({"principle": v, "n_sources": int(n1), "n_with_mechanism": int(k1), "mech_backing": k1 / n1 if n1 else np.nan,
                     "mean_mechanisms": nmech[x].mean() if n1 else np.nan, "backing_without_value": k0 / n0 if n0 else np.nan,
                     "diff_pp_vs_without": 100 * (k1 / max(n1, 1) - k0 / max(n0, 1)), "p": p})
    out = pd.DataFrame(rows); out["q"] = bh(out.p.values)
    return out, anym.mean()


def adjusted_or(B, docs, mech, values, min_n):
    """Logistic regression any-mechanism ~ value + log(1 + other non-mechanism principles), SE clustered by host."""
    y = B[mech].max(axis=1).values; nonmech = [c for c in B.columns if c not in mech]; tot = B[nonmech].sum(axis=1).values
    groups = pd.factorize(docs.loc[B.index, "host"])[0]; rows = []
    for v in values:
        if B[v].sum() < min_n: rows.append({"principle": v}); continue
        X = sm.add_constant(np.column_stack([B[v].values, np.log1p(tot - B[v].values)]))
        try:
            r = sm.Logit(y, X).fit(disp=0, cov_type="cluster", cov_kwds={"groups": groups})
            rows.append({"principle": v, "adj_log_odds": r.params[1], "adj_se_cluster": r.bse[1], "adj_p": r.pvalues[1]})
        except Exception:
            rows.append({"principle": v})
    out = pd.DataFrame(rows); out["adj_q"] = bh(out.get("adj_p", pd.Series(np.nan, index=out.index)).values)
    return out


def place_labels(ax, xy, texts, fontsize=6.5):
    """Annotate points; a label that would overlap one placed above it is moved down just below it."""
    fig = ax.figure; fig.draw_without_rendering(); fig.set_layout_engine("none")
    ann = [ax.annotate(t, p, fontsize=fontsize, xytext=(4, 0), textcoords="offset points", va="center",
                       arrowprops=dict(arrowstyle="-", lw=.4, color="#888888", shrinkA=1, shrinkB=3)) for p, t in zip(xy, texts)]
    r = fig.canvas.get_renderer(); pt = 72 / fig.dpi
    boxes = [a.get_window_extent(r) for a in ann]; placed = []
    for i in np.argsort([-b.y1 for b in boxes]):
        b = boxes[i]; top, moved = b.y1, True
        while moved:
            moved = False
            for x0, x1, y0, y1 in placed:
                if b.x0 < x1 and x0 < b.x1 and top > y0 and top - b.height < y1:
                    top, moved = y0 - 1, True
        ann[i].xyann = (4, (top - b.y1) * pt); placed.append((b.x0, b.x1, top - b.height, top))


def op_table(S, mask, St, mech, values, regs):
    """Operationalisation measures per principle over the sources in mask and their statements."""
    B, M = S.B[mask], S.M[mask]; n_all = len(B)
    norm = B[B.sum(axis=1) > 0]
    back, base = backing(norm, mech, values + regs)
    # for a mechanism, backing = share of its sources that express another mechanism
    other = [(norm[mech].sum(axis=1) - norm[m]).gt(0)[norm[m] == 1].mean() if norm[m].sum() else np.nan for m in mech]
    back = pd.concat([back, pd.DataFrame({"principle": mech, "n_sources": norm[mech].sum().values.astype(int), "mech_backing": other})])
    rows = []
    for p in S.ids:
        s = St[St.code == p]; bo, den = hardness(s["mode"]); db = s.duty_bearer.value_counts()
        dev, pub = sum(db.get(d, 0) for d in DEV), sum(db.get(d, 0) for d in PUBLIC)
        x = B[p] == 1; lf = S.docs.loc[B.index[x], "legal_force"]
        rows.append({"principle": p, "prevalence": norm[p].mean(), "share_emphasised": (M[p] == 2)[x].mean() if x.sum() else np.nan,
                     "n_statements": len(s), "n_mode_hardness_base": den, "hardness": bo / den if den >= MIN_N else np.nan,
                     "binding_source_share": (lf == "binding").mean() if x.sum() >= MIN_N else np.nan,
                     "dev_or_operator_share": dev / (dev + pub) if dev + pub >= MIN_N else np.nan})
    T = pd.DataFrame(rows).merge(back.drop(columns=["p"], errors="ignore"), on="principle", how="left")
    T.insert(1, "name", T.principle.map(S.name)); T.insert(2, "family", T.principle.map(S.family))
    T.insert(3, "role", np.where(T.principle.isin(mech), "mechanism", np.where(T.principle.isin(regs), "regulatory approach", "value")))
    T["n_sources_set"] = n_all
    V = T[(T.role == "value") & (T.n_sources >= MIN_N)].copy()
    V["op_composite"] = V[["mech_backing", "hardness"]].rank(pct=True).mean(axis=1, skipna=True)
    V["quadrant"] = np.where(V.prevalence > V.prevalence.median(), "widely stated", "rarely stated") + ", " + \
        np.where(V.op_composite > V.op_composite.median(), "strongly operationalised", "weakly operationalised")
    return T.merge(V[["principle", "op_composite", "quadrant"]], on="principle", how="left"), base


def main():
    a = parse()
    S = load(a.tables, a.layer)
    out = os.path.join(RESULTS, a.layer); os.makedirs(out, exist_ok=True)
    mech = [p for p in S.ids if S.family[p] == "F16"]; regs = [p for p in S.ids if S.family[p] == "F15"]
    values = [p for p in S.ids if p not in mech + regs]
    norm, nm = S.sets["normative"], S.name
    Bn = S.B[norm]

    # ---- mechanism backing of values
    back, base = backing(Bn, mech, values)
    back = back.merge(adjusted_or(Bn, S.docs, mech, values, MIN_N), on="principle", how="left")
    lo, hi = wilson(back.n_with_mechanism, back.n_sources)[1:]
    back["ci_low"], back["ci_high"] = lo, hi
    back["baseline_all_normative"] = base
    back["verdict"] = np.select([(back.q < .05) & (back.diff_pp_vs_without >= 5), (back.q < .05) & (back.diff_pp_vs_without <= -5)],
                                ["better backed than average", "less backed than average"], "no notable difference")
    back.loc[back.n_sources < MIN_N, ["mech_backing", "mean_mechanisms", "ci_low", "ci_high", "verdict"]] = [np.nan, np.nan, np.nan, np.nan, "n too small"]
    back.insert(1, "name", back.principle.map(nm)); back.insert(2, "family", back.principle.map(S.family))
    back.to_csv(os.path.join(out, "32_value_mechanism_backing.csv"), index=False)

    pm = Bn[mech].mean()
    rows = []
    for v in values:
        x = Bn[v] == 1
        if x.sum() < MIN_N: continue
        cs = Bn.loc[x, mech].mean()
        for m in mech:
            rows.append({"value": v, "value_name": nm[v], "mechanism": m, "mechanism_name": nm[m], "n_value": int(x.sum()),
                         "n_both": int(Bn.loc[x, m].sum()), "conditional_share": cs[m], "mechanism_share_all": pm[m],
                         "lift": cs[m] / pm[m] if pm[m] else np.nan})
    vm = pd.DataFrame(rows)
    vm.loc[vm.n_both.between(1, 4), ["n_both", "conditional_share", "lift"]] = np.nan
    vm.to_csv(os.path.join(out, "32_value_by_mechanism.csv"), index=False)

    # figure: value-by-mechanism lift, 40 most common values grouped by family
    top = Bn[values].sum().nlargest(40).index
    top = [v for v in values if v in top]
    L = vm.pivot(index="value", columns="mechanism", values="lift").reindex(index=top, columns=mech)
    fig, ax = plt.subplots(figsize=(6.3, 8.6))
    im = ax.imshow(np.log2(L.values.astype(float)), cmap="RdBu_r", vmin=-2, vmax=2, aspect="auto")
    ax.set_yticks(range(len(top)), [f"{nm[v]} ({S.family[v]})" for v in top], fontsize=7)
    ax.set_xticks(range(len(mech)), [nm[m] for m in mech], rotation=50, ha="right", fontsize=7)
    fam = [S.family[v] for v in top]
    for i in range(1, len(top)):
        if fam[i] != fam[i - 1]: ax.axhline(i - .5, color="white", lw=2)
    ax.spines[:].set_visible(False)
    cb = fig.colorbar(im, ax=ax, shrink=.4, ticks=[-2, -1, 0, 1, 2]); cb.ax.set_yticklabels(["1/4", "1/2", "1", "2", "4"])
    cb.set_label("lift: share with the mechanism among sources stating the value,\nover its share among all normative sources", fontsize=7)
    ax.set_title(f"Which mechanisms accompany which values (40 most common values, main corpus, n={len(Bn)} normative sources;\n"
                 "grey: fewer than 5 sources)", fontsize=8)
    ax.set_facecolor("#dddddd")
    savefig(fig, out, "value_mechanism_heatmap")

    # ---- statements: modes, hardness, duty bearers
    St = statements(S, a.assign)
    St_main = St[St.key.isin(S.docs.index[S.sets["main"]])]
    St_plus = St[St.key.isin(S.docs.index[S.sets["plus"]])]
    modes = St_main.groupby("code")["mode"].value_counts().unstack(fill_value=0).reindex(index=S.ids, columns=MODES, fill_value=0)
    md = modes.div(modes.sum(axis=1).replace(0, np.nan), axis=0).add_prefix("share_")
    md.insert(0, "n_statements", modes.sum(axis=1)); md.insert(0, "family", [S.family[p] for p in md.index]); md.insert(0, "name", [nm[p] for p in md.index])
    md.index.name = "principle"; md.to_csv(os.path.join(out, "32_modes_by_principle.csv"))

    rows = []
    for scope, St_ in (("all", St_main), ("physical", St_main[St_main.physical == True]), ("general", St_main[St_main.physical == False])):
        for p in S.ids:
            bo, den = hardness(St_[St_.code == p]["mode"]); h, l, u = map(float, wilson(bo, den))
            rows.append({"principle": p, "name": nm[p], "family": S.family[p], "scope": scope, "n_hardness_base": den, "n_binding": bo,
                         "hardness": h if den >= MIN_N else np.nan, "ci_low": l if den >= MIN_N else np.nan, "ci_high": u if den >= MIN_N else np.nan})
    hard_p = pd.DataFrame(rows)
    hp = hard_p.pivot(index="principle", columns="scope", values=["n_binding", "n_hardness_base"])
    tests = [stats.fisher_exact([[hp.loc[p, ("n_binding", "physical")], hp.loc[p, ("n_hardness_base", "physical")] - hp.loc[p, ("n_binding", "physical")]],
                                 [hp.loc[p, ("n_binding", "general")], hp.loc[p, ("n_hardness_base", "general")] - hp.loc[p, ("n_binding", "general")]]])[1]
             if min(hp.loc[p, ("n_hardness_base", "physical")], hp.loc[p, ("n_hardness_base", "general")]) >= MIN_N else np.nan for p in S.ids]
    hard_p = hard_p.merge(pd.DataFrame({"principle": S.ids, "p_physical_vs_general": tests, "q_physical_vs_general": bh(tests)}), on="principle")
    hard_p.to_csv(os.path.join(out, "32_hardness_by_principle.csv"), index=False)

    St_plus = St_plus.assign(family=St_plus.code.map(S.family))
    rows = []
    for v in [x for x in VOICE_ORDER if x in set(St_plus.voice)]:
        for f in [f["id"] for f in S.cb["families"]] + ["all"]:
            s = St_plus[(St_plus.voice == v) & ((St_plus.family == f) | (f == "all"))]
            bo, den = hardness(s["mode"])
            rows.append({"voice": v, "family": f, "family_name": S.fam_name.get(f, "all families"), "n_statements": len(s), "n_hardness_base": den,
                         "hardness": bo / den if den >= MIN_N else np.nan})
    hard_vf = pd.DataFrame(rows); hard_vf.to_csv(os.path.join(out, "32_hardness_by_voice_family.csv"), index=False)

    fams = [f["id"] for f in S.cb["families"]]
    H = hard_vf[hard_vf.family != "all"].pivot(index="family", columns="voice", values="hardness").reindex(index=fams)
    nv = hard_vf[hard_vf.family == "all"].set_index("voice")
    cols = [v for v in VOICE_ORDER if v in H.columns and nv.loc[v, "n_hardness_base"] >= 100]
    H = 100 * H[cols].astype(float)
    fig, ax = plt.subplots(figsize=(7.1, 5.6))
    im = ax.imshow(H.values.astype(float), cmap="Blues", vmin=0, vmax=np.nanmax(H.values), aspect="auto")
    for i in range(H.shape[0]):
        for j in range(H.shape[1]):
            val = H.values[i, j]
            if np.isfinite(val): ax.text(j, i, f"{val:.0f}", ha="center", va="center", fontsize=6.5, color="white" if val > .6 * np.nanmax(H.values) else "black")
    ax.set_yticks(range(len(fams)), [f"{S.fam_name[f]} ({f})" for f in fams], fontsize=7)
    ax.set_xticks(range(len(cols)), [f"{v} ({int(nv.loc[v, 'n_hardness_base'])})" for v in cols], rotation=45, ha="right", fontsize=7)
    ax.set_facecolor("#eeeeee"); ax.spines[:].set_visible(False)
    fig.colorbar(im, ax=ax, shrink=.5).set_label("binding obligations, % of normative statements", fontsize=7)
    ax.set_title(f"Hardness of statements by family and voice ({PLUS_LABEL}; voices with at least 100 statements,\n"
                 f"in brackets; blank: fewer than {MIN_N} statements)", fontsize=8)
    savefig(fig, out, "hardness_by_family_voice")

    dbs = St_main.duty_bearer.replace("", "not_specified")
    dp = pd.crosstab(St_main.code, dbs); dp = dp.div(dp.sum(axis=1), axis=0).reindex(S.ids)
    dp.insert(0, "n_statements", St_main.code.value_counts().reindex(S.ids).fillna(0).astype(int))
    dp.insert(0, "family", [S.family[p] for p in dp.index]); dp.insert(0, "name", [nm[p] for p in dp.index]); dp.index.name = "principle"
    dp.to_csv(os.path.join(out, "32_duty_bearers_by_principle.csv"))
    df_ = pd.crosstab(St_main.code.map(S.family), dbs); df_ = df_.div(df_.sum(axis=1), axis=0).reindex(fams)
    df_.insert(0, "family_name", [S.fam_name[f] for f in df_.index]); df_.index.name = "family"
    df_.to_csv(os.path.join(out, "32_duty_bearers_by_family.csv"))

    # ---- operationalisation table, all and physical
    T_all, _ = op_table(S, S.sets["main"], St_main, mech, values, regs)
    T_phy, _ = op_table(S, S.sets["physical"], St_main[St_main.physical == True], mech, values, regs)
    T = pd.concat([T_all.assign(scope="all main sources"), T_phy.assign(scope="physical sources")])
    T.to_csv(os.path.join(out, "32_operationalisation_table.csv"), index=False)

    fig, axes = plt.subplots(1, 2, figsize=(7.1, 4.2), sharey=True, layout="constrained")
    labelled = {}
    for ax, (scope, Tx) in zip(axes, (("all main sources", T_all), ("physical sources", T_phy))):
        V = Tx[Tx.quadrant.notna()]
        ax.scatter(100 * V.prevalence, V.op_composite, s=10, color=GREY, lw=0)
        ws = V[V.quadrant == "widely stated, weakly operationalised"].assign(score=lambda d: d.prevalence.rank(pct=True) - d.op_composite).nlargest(6, "score")
        rs = V[V.quadrant == "rarely stated, strongly operationalised"].assign(score=lambda d: d.op_composite - d.prevalence.rank(pct=True)).nlargest(6, "score")
        ax.scatter(100 * ws.prevalence, ws.op_composite, s=14, color=ORANGE, lw=0, label="widely stated, weakly operationalised")
        ax.scatter(100 * rs.prevalence, rs.op_composite, s=14, color=BLUE, lw=0, label="rarely stated, strongly operationalised")
        ax.axvline(100 * V.prevalence.median(), color="#666666", lw=.6, ls=":"); ax.axhline(V.op_composite.median(), color="#666666", lw=.6, ls=":")
        ax.set_xscale("log"); ax.set_xlabel("share of sources stating the value, % (log scale)")
        ax.set_title(f"{scope} (n={int(Tx.n_sources_set.iloc[0])}; {len(V)} values)", fontsize=8)
        labelled[scope] = pd.concat([ws, rs])
    axes[0].set_ylabel("operationalisation (mean percentile of mechanism backing and hardness)")
    axes[0].legend(frameon=False, fontsize=6.5, loc="lower left", bbox_to_anchor=(0, 1.08), ncol=2)
    for ax, scope in zip(axes, labelled):
        d = labelled[scope]; place_labels(ax, np.column_stack([100 * d.prevalence, d.op_composite]), d.name.tolist())
    savefig(fig, out, "prevalence_vs_operationalisation")

    # ---- which voices operationalise
    Dp = S.docs[S.sets["plus_normative"]]; anym = S.B.loc[Dp.index, mech].max(axis=1); nmech = S.B.loc[Dp.index, mech].sum(axis=1)
    rows = []
    for v in [x for x in VOICE_ORDER if x in set(Dp.voice)]:
        x = Dp.voice == v; n = int(x.sum()); k = int(anym[x].sum()); s_, l_, u_ = map(float, wilson(k, n))
        hosts = anym[x].groupby(Dp.host[x]).max()
        bo, den = hardness(St_plus[St_plus.voice == v]["mode"])
        ok = n >= MIN_N
        rows.append({"voice": v, "set": PLUS_LABEL, "n_normative": n, "n_with_mechanism": k, "share_any_mechanism": s_ if ok else np.nan,
                     "ci_low": l_ if ok else np.nan, "ci_high": u_ if ok else np.nan, "mean_mechanisms": nmech[x].mean() if ok else np.nan,
                     "n_hosts": len(hosts), "host_share_any_mechanism": hosts.mean() if len(hosts) >= MIN_N else np.nan,
                     "n_hardness_base": den, "hardness": bo / den if den >= MIN_N else np.nan, "note": "" if ok else "n too small"})
    vo = pd.DataFrame(rows); vo.to_csv(os.path.join(out, "32_voices_operationalise.csv"), index=False)

    # ---- summary
    B2 = back[back.n_sources >= MIN_N]
    lines = [f"# Stated versus operationalised ({a.layer} layer)\n",
             f"Mechanisms: {len(mech)} principles of family F16; regulatory approach: {len(regs)} principles of F15; values: the other {len(values)}. "
             f"Main corpus: {S.sets['main'].sum()} sources, {norm.sum()} normative. Statements: {len(St_main)} first-pass statements of main-corpus sources "
             f"with an assigned principle (modes and duty bearers come from the first pass and do not depend on the layer). All statements describe this corpus only.\n",
             "## Findings\n",
             f"- **Baseline.** {100 * base:.0f}% of normative sources express at least one mechanism (mean {Bn[mech].sum(axis=1).mean():.2f} mechanisms).",
             f"- {(B2.verdict == 'better backed than average').sum()} of {len(B2)} values (with at least {MIN_N} sources) are better backed than sources without them "
             f"(q<0.05, at least 5 points), {(B2.verdict == 'less backed than average').sum()} less backed. Best backed: " +
             ", ".join(f"{r.name} ({100 * r.mech_backing:.0f}%, n={r.n_sources})" for r in B2.nlargest(5, "mech_backing").itertuples()) + ". Least backed: " +
             ", ".join(f"{r.name} ({100 * r.mech_backing:.0f}%, n={r.n_sources})" for r in B2.nsmallest(5, "mech_backing").itertuples()) + ".",
             f"- After adjusting for how many other principles a source states (logistic, SE clustered by organisation), "
             f"{int(((B2.adj_q < .05) & (B2.adj_log_odds > np.log(1.5))).sum())} values keep an odds ratio above 1.5 and "
             f"{int(((B2.adj_q < .05) & (B2.adj_log_odds < np.log(1 / 1.5))).sum())} below 0.67 (q<0.05).",
             f"- **Modes.** Of {len(St_main)} statements: " + ", ".join(f"{m.replace('_', ' ')} {100 * (St_main['mode'] == m).mean():.0f}%" for m in MODES) + "."]
    ha = hard_p[(hard_p.scope == "all") & hard_p.hardness.notna()]
    lines.append(f"- **Hardness** (binding obligations among normative statements) is {100 * hardness(St_main['mode'])[0] / hardness(St_main['mode'])[1]:.0f}% overall; "
                 "hardest: " + ", ".join(f"{r.name} ({100 * r.hardness:.0f}%)" for r in ha.nlargest(4, "hardness").itertuples()) + "; softest: " +
                 ", ".join(f"{r.name} ({100 * r.hardness:.0f}%)" for r in ha.nsmallest(4, "hardness").itertuples()) + ".")
    for sc in ("physical", "general"):
        bo, den = hardness(St_main[St_main.physical == (sc == "physical")]["mode"])
        lines.append(f"- Hardness of statements in {sc} sources: {100 * bo / den:.0f}% (n={den}).")
    sig = hard_p[(hard_p.scope == "all") & (hard_p.q_physical_vs_general < .05)]
    lines.append(f"- {len(sig)} principles differ in hardness between physical and general sources (q<0.05).")
    vv = vo[vo.share_any_mechanism.notna()].sort_values("share_any_mechanism")
    lines.append(f"- **Voices** ({PLUS_LABEL}): share of normative sources stating any mechanism ranges from {100 * vv.share_any_mechanism.iloc[0]:.0f}% "
                 f"({vv.voice.iloc[0]}, n={vv.n_normative.iloc[0]}) to {100 * vv.share_any_mechanism.iloc[-1]:.0f}% ({vv.voice.iloc[-1]}, n={vv.n_normative.iloc[-1]}). "
                 "Hardness by voice: " + ", ".join(f"{r.voice} {100 * r.hardness:.0f}%" for r in vo[vo.hardness.notna()].sort_values("hardness", ascending=False).itertuples()) + ".")
    dbm = St_main.duty_bearer.value_counts(normalize=True)
    lines.append("- **Duty bearers**: " + ", ".join(f"{k.replace('_', ' ')} {100 * v:.0f}%" for k, v in dbm.head(5).items()) + " of statements.")
    for scope, Tx in (("all main sources", T_all), ("physical sources", T_phy)):
        V = Tx[Tx.quadrant.notna()]
        ws = V[V.quadrant == "widely stated, weakly operationalised"].sort_values("prevalence", ascending=False).head(8)
        rs = V[V.quadrant == "rarely stated, strongly operationalised"].sort_values("op_composite", ascending=False).head(8)
        lines.append(f"- **{scope.capitalize()}: widely stated, weakly operationalised**: " + ", ".join(f"{r.name} ({100 * r.prevalence:.0f}%)" for r in ws.itertuples()) + ".")
        lines.append(f"- **{scope.capitalize()}: rarely stated, strongly operationalised**: " + ", ".join(f"{r.name} ({100 * r.prevalence:.1f}%)" for r in rs.itertuples()) + ".")
    lines += ["\n## Caveats\n",
              "- Mechanism backing is co-occurrence in the same source, not evidence that the mechanism serves that value.",
              "- Sources that state many principles are more likely to state a mechanism; the adjusted odds ratios control for this breadth.",
              "- Hardness is a property of how statements are phrased (mode coded in the first pass), and depends on document form: laws state obligations.",
              f"- The operationalisation composite is the mean percentile of mechanism backing and hardness among values with at least {MIN_N} sources; quadrants use median splits and are relative.",
              "- Cells with fewer than 5 sources are suppressed in the value-by-mechanism table."]
    open(os.path.join(out, "32_operationalisation_summary.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
