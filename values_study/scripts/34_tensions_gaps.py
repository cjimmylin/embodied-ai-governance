"""Tensions between principles and governance gaps named by the sources.

Reads the classified first-pass tensions and gaps (one JSON per line; `row` the row in tensions.csv / gaps.csv, `key`
the source) and, for main-corpus sources:

Tensions (kind == value_conflict, both sides mapped to a principle):
  * the most frequent unordered pairs at family and at principle level (number of sources naming the pair);
  * for each frequent pair how it is settled (which side prevails, balanced or conditional, left open);
  * the same for the most frequent family pairs by voice, by physical or general AI, and by region;
  * which principles most often win and most often lose when a tension is settled;
  * figures: family-by-family matrix of tension counts; resolution patterns for the most frequent family pairs.
Gaps (governance == true):
  * sources naming a gap, by type, overall and by physical/general, voice, region and period;
  * gaps per principle and family, and gap intensity = sources naming a gap about it per 100 sources expressing it;
  * the principles with the highest intensity among those with enough gap-naming sources, overall and for physical AI;
  * figures: gap type by voice; gap intensity by family, physical versus general.
Counts of 1 to 4 sources are blanked in the tables (thin voices labor, faith and Indigenous excepted).

Writes to results/<layer>/34_tensions_gaps/ (or --out): CSV tables, figures (PNG 200 dpi and PDF), 34_tensions_gaps_summary.md.
"""
import argparse, json, os

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis_common import RESULTS, VOICE_ORDER, PERIOD_ORDER, load, wilson

RES = ["first_prevails", "balanced_or_conditional", "left_open", "second_prevails"]
EXEMPT = {"labor", "faith", "indigenous"}
MIN_N, MIN_K = 15, 5
plt.rcParams.update({"font.size": 7, "axes.titlesize": 8})


def nice(s): return str(s).replace("_", " ")
def pct(x): return "fewer than 5" if pd.isna(x) else f"{100 * x:.0f}%"
def num(x): return "fewer than 5" if pd.isna(x) else f"{x:.1f}"
def joined(items, none="none with 5 or more sources"): return "; ".join(items) or none


def save(fig, path):
    fig.savefig(path + ".png", dpi=200); fig.savefig(path + ".pdf"); plt.close(fig)


def blank_small(T, count_cols, share_cols=(), group_col=None):
    """Blank counts of 1-4 sources (and the shares built on them), except for exempt thin voices."""
    T = T.copy()
    keep = T[group_col].isin(EXEMPT) if group_col else pd.Series(False, index=T.index)
    for c, s in zip(count_cols, list(share_cols) + [None] * len(count_cols)):
        small = (T[c] > 0) & (T[c] < MIN_K) & ~keep
        T[c] = T[c].astype("Int64"); T.loc[small, c] = pd.NA
        if s: T.loc[small, s] = np.nan
    return T


def read_jsonl(path):
    return pd.DataFrame([json.loads(l) for l in open(path) if l.strip()])


def tension_pairs(T, S, level):
    """One row per tension with an unordered pair (x <= y) at principle or family level and the winner, if any."""
    a, b = T.side_a, T.side_b
    if level == "family": a, b = a.map(S.family), b.map(S.family)
    swap = a > b
    x, y = np.where(swap, b, a), np.where(swap, a, b)
    win = np.select([T.resolution == "first_prevails", T.resolution == "second_prevails"], [a, b], "")
    lose = np.select([T.resolution == "first_prevails", T.resolution == "second_prevails"], [b, a], "")
    return T.assign(x=x, y=y, winner=win, loser=lose, pair=[f"{i}|{j}" for i, j in zip(x, y)])


def settle(P, label):
    """Per pair: sources, tensions, how often x prevails, y prevails, balanced, left open (shares of tensions)."""
    g = P.groupby("pair")
    out = pd.DataFrame({"n_sources": g.key.nunique(), "n_tensions": g.size(),
                        "x_prevails": g.apply(lambda d: ((d.winner == d.x) & (d.x != d.y)).sum()),
                        "y_prevails": g.apply(lambda d: ((d.winner == d.y) & (d.x != d.y)).sum()),
                        "within_one_prevails": g.apply(lambda d: ((d.winner != "") & (d.x == d.y)).sum()),
                        "balanced": g.apply(lambda d: (d.resolution == "balanced_or_conditional").sum()),
                        "left_open": g.apply(lambda d: (d.resolution == "left_open").sum())}).reset_index()
    xy = out.pair.str.split("|", expand=True)
    out.insert(1, "x", xy[0]); out.insert(2, "y", xy[1])
    out.insert(3, "x_name", out.x.map(label)); out.insert(4, "y_name", out.y.map(label))
    for c in ("x_prevails", "y_prevails", "within_one_prevails", "balanced", "left_open"): out[f"share_{c}"] = out[c] / out.n_tensions
    return out.sort_values(["n_sources", "n_tensions"], ascending=False, ignore_index=True)


def resolution_figure(F, title, path, short):
    F = F[F.n_tensions >= MIN_N].head(15).iloc[::-1]
    if F.empty: return
    cols = [("share_x_prevails", "left family prevails", "#257de0"), ("share_within_one_prevails", "one side prevails (same family)", "#6a4ce2"), ("share_balanced", "balanced or conditional", "#bdbdbd"),
            ("share_left_open", "left open", "#e6e6e6"), ("share_y_prevails", "right family prevails", "#f47230")]
    fig, ax = plt.subplots(figsize=(7.1, 1.5 + 0.25 * len(F)))
    left = np.zeros(len(F))
    for c, lab, col in cols:
        ax.barh(range(len(F)), F[c] * 100, left=left, color=col, edgecolor="white", linewidth=1, label=lab); left += F[c].values * 100
    ax.set_yticks(range(len(F)), [(f"{short[a]} (within)" if a == b else f"{short[a]} | {short[b]}") + f" (n={n})"
                                  for a, b, n in zip(F.x, F.y, F.n_tensions)])
    ax.set_xlabel("% of tensions"); ax.set_xlim(0, 100); ax.set_title(title, loc="left")
    ax.legend(ncol=3, loc="upper left", bbox_to_anchor=(0, -0.12 - 1.5 / len(F) / 10), frameon=False, fontsize=6)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); save(fig, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed", choices=["open", "closed"])
    ap.add_argument("--tables", default="/home/user/work/tables")
    ap.add_argument("--tensions", default="/home/user/work/coded/tensions.jsonl")
    ap.add_argument("--gaps", default="/home/user/work/coded/gaps.jsonl")
    ap.add_argument("--min-gap", type=int, default=30, help="gap-naming sources a principle needs for the intensity ranking")
    ap.add_argument("--out", help="output folder (default results/<layer>/34_tensions_gaps)")
    a = ap.parse_args()
    S = load(a.tables, a.layer); D = S.docs; main_ = S.sets["main"]
    out = a.out or os.path.join(RESULTS, a.layer, "34_tensions_gaps"); os.makedirs(out, exist_ok=True)
    fam_label = {f: f"{f} {n}" for f, n in S.fam_name.items()}
    fam_short = {f: S.fam_name[f].split(",")[0].split(" and ")[0] for f in S.fam_name}
    L = [f"# Tensions and gaps ({a.layer} layer)", "",
         f"Classified inputs: {os.path.basename(a.tensions)}, {os.path.basename(a.gaps)} (files named trial_* hold a 50-row development sample).", ""]

    # ---------------- tensions
    T0 = read_jsonl(a.tensions)
    T0 = T0[T0.key.isin(D.index[main_])]
    kinds = T0.drop_duplicates(["key", "kind"]).kind.value_counts()
    T = T0[(T0.kind == "value_conflict") & T0.side_a.isin(S.ids) & T0.side_b.isin(S.ids)].copy()
    T["physical"] = np.where(S.sets["physical"].reindex(T.key).values, "physical AI", "general AI")
    T["voice"] = D.voice.reindex(T.key).values; T["region"] = D.wb_region.reindex(T.key).values
    PF, PP = tension_pairs(T, S, "family"), tension_pairs(T, S, "principle")
    FS = settle(PF, fam_label) if len(PF) else pd.DataFrame()
    PS = settle(PP, S.name) if len(PP) else pd.DataFrame()
    n_src = T0.key.nunique()
    L += ["## Tensions", "",
          f"Main-corpus sources with at least one classified tension: {n_src}; tensions: {len(T0)}. Sources by kind of tension: "
          + ", ".join(f"{nice(k)} {v}" for k, v in kinds.items()) + f". Value conflicts with both sides mapped to a principle: {len(T)} "
          f"in {T.key.nunique()} sources ({len(T0[T0.kind == 'value_conflict']) - len(T)} value conflicts have a side outside the codebook).", ""]
    if len(T):
        cnt = ["n_sources", "n_tensions", "x_prevails", "y_prevails", "within_one_prevails", "balanced", "left_open"]
        shr = [None, None, "share_x_prevails", "share_y_prevails", "share_within_one_prevails", "share_balanced", "share_left_open"]
        fix = lambda X: blank_small(X, cnt, shr)
        fix(FS).to_csv(os.path.join(out, "tension_family_pairs.csv"), index=False)
        fix(PS[PS.n_sources >= MIN_K]).to_csv(os.path.join(out, "tension_principle_pairs.csv"), index=False)
        top15 = list(FS.pair[:15])
        rows = []
        for by in ("voice", "physical", "region"):
            for g, d in PF[PF.pair.isin(top15)].groupby(by):
                s = settle(d, fam_label); s.insert(0, "group", g); s.insert(0, "grouping", by); rows.append(s)
        BY = pd.concat(rows, ignore_index=True)
        blank_small(BY, cnt, shr, "group").to_csv(os.path.join(out, "tension_top15_family_pairs_by_group.csv"), index=False)
        # winners and losers among settled tensions
        settled = PP[(PP.winner != "") & (PP.winner != PP.loser)]
        inv = pd.concat([PP.x, PP.y.where(PP.x != PP.y)]).value_counts()
        WL = pd.DataFrame({"n_tensions_involved": inv, "n_settled": pd.concat([settled.winner, settled.loser]).value_counts(),
                           "wins": settled.winner.value_counts(), "losses": settled.loser.value_counts()}).fillna(0).astype(int)
        WL["win_share"] = WL.wins / WL.n_settled.where(WL.n_settled > 0)
        WL.insert(0, "name", WL.index.map(S.name)); WL.index.name = "principle"
        WL = WL.sort_values("n_settled", ascending=False)
        blank_small(WL.reset_index(), ["n_tensions_involved", "n_settled", "wins", "losses"], [None, "win_share"]).to_csv(
            os.path.join(out, "tension_winners_losers.csv"), index=False)
        # family matrix figure (sources naming a tension between the two families; diagonal = within family)
        fams = list(S.fam_name)
        Mx = pd.DataFrame(0, index=fams, columns=fams)
        for r in FS.itertuples(): Mx.loc[r.x, r.y] = Mx.loc[r.y, r.x] = r.n_sources
        V = Mx.values.astype(float); V[(V > 0) & (V < MIN_K)] = np.nan
        fig, ax = plt.subplots(figsize=(7.1, 6.2))
        im = ax.imshow(V, cmap="Blues", vmin=0)
        for i in range(len(fams)):
            for j in range(len(fams)):
                if np.isfinite(V[i, j]) and V[i, j] > 0: ax.text(j, i, f"{V[i, j]:.0f}", ha="center", va="center", fontsize=5.5,
                                                                 color="white" if V[i, j] > 0.6 * np.nanmax(V) else "black")
        lab = [f"{f} {fam_short[f]}" for f in fams]
        ax.set_xticks(range(len(fams)), lab, rotation=60, ha="right"); ax.set_yticks(range(len(fams)), lab)
        ax.set_title(f"Value conflicts between principle families: number of sources (main corpus, n = {T.key.nunique()} sources)\n"
                     "diagonal: both sides in the same family; blank: none or fewer than 5", loc="left")
        fig.colorbar(im, ax=ax, fraction=0.04, pad=0.01).set_label("sources")
        fig.tight_layout(); save(fig, os.path.join(out, "tension_family_matrix"))
        resolution_figure(FS, "How the 15 most frequent family-level value conflicts are settled (main corpus)",
                          os.path.join(out, "tension_resolution_top15"), {f: f"{f} {fam_short[f]}" for f in fams})
        res = T.resolution.value_counts(normalize=True)
        L += ["Resolution of all value conflicts: " + ", ".join(f"{nice(r)} {pct(res.get(r, 0))}" for r in RES) + ".", "",
              f"Value conflicts within one family: {int((PF.x == PF.y).sum())} of {len(PF)}; most frequent: " + joined(
                  f"{r.x_name} ({r.n_sources} sources)" for r in FS[(FS.x == FS.y) & (FS.n_sources >= MIN_K)].head(5).itertuples()) + ".", "",
              "Most frequent pairs of different families (sources; left prevails / right prevails / balanced / left open, as % of tensions):", ""]
        L += [f"- {r.x_name} | {r.y_name}: {r.n_sources} sources; {pct(r.share_x_prevails)} / {pct(r.share_y_prevails)} / "
              f"{pct(r.share_balanced)} / {pct(r.share_left_open)}" for r in FS[(FS.x != FS.y) & (FS.n_sources >= MIN_K)].head(10).itertuples()] or ["- none with 5 or more sources"]
        L += ["", "Most frequent pairs of different principles: " + joined(
            f"{r.x_name} | {r.y_name} ({r.n_sources} sources)" for r in PS[(PS.x != PS.y) & (PS.n_sources >= MIN_K)].head(10).itertuples()) + ".", ""]
        W = WL[WL.n_settled >= MIN_N]
        if len(W):
            L += ["Among principles in at least 15 settled tensions, most often prevailing: " + "; ".join(
                f"{r.name} {r.wins}/{r.n_settled} ({pct(r.win_share)})" for r in W.nlargest(5, "win_share").itertuples()) + ".",
                  "Most often giving way: " + "; ".join(
                f"{r.name} {r.losses}/{r.n_settled} ({pct(1 - r.win_share)})" for r in W.nsmallest(5, "win_share").itertuples()) + ".", ""]
        g = BY[BY.grouping == "physical"].groupby("group")[["n_tensions", "x_prevails", "y_prevails", "within_one_prevails", "balanced", "left_open"]].sum()
        g = g[g.n_tensions >= MIN_N]
        L += ["Settlement in the 15 most frequent family pairs, physical versus general: " + joined([
            f"{i}: balanced {pct(r.balanced / r.n_tensions)}, left open {pct(r.left_open / r.n_tensions)}, one side prevails "
            f"{pct((r.x_prevails + r.y_prevails + r.within_one_prevails) / r.n_tensions)} (n = {r.n_tensions} tensions)" for i, r in g.iterrows()], "fewer than 15 tensions per group") + ".", ""]

    # ---------------- gaps
    G0 = read_jsonl(a.gaps)
    G0 = G0[G0.key.isin(D.index[main_])]
    G = G0[G0.governance.astype(str).str.lower() == "true"].copy()
    n_gov = G.key.nunique()
    L += ["## Gaps", "", f"Main-corpus sources with at least one classified gap: {G0.key.nunique()}; with at least one governance gap: {n_gov} "
          f"({len(G)} of {len(G0)} gaps are governance gaps).", ""]
    if len(G):
        types = list(G.type.value_counts().index)
        Gs = G.drop_duplicates(["key", "type"])
        Gs = Gs.assign(physical=np.where(S.sets["physical"].reindex(Gs.key).values, "physical AI", "general AI"),
                       voice=D.voice.reindex(Gs.key).values, region=D.wb_region.reindex(Gs.key).values, period=D.period.reindex(Gs.key).values)
        gk = G.drop_duplicates("key")[["key"]].assign(physical=lambda d: np.where(S.sets["physical"].reindex(d.key).values, "physical AI", "general AI"),
                                                     voice=lambda d: D.voice.reindex(d.key).values, region=lambda d: D.wb_region.reindex(d.key).values,
                                                     period=lambda d: D.period.reindex(d.key).values)
        rows = [pd.DataFrame({"grouping": "all", "group": "all", "type": types, "n": n_gov, "k": Gs.type.value_counts().reindex(types).values})]
        for by in ("physical", "voice", "region", "period"):
            n = gk[by].value_counts()
            c = Gs.groupby([by, "type"]).size().rename("k").reset_index().rename(columns={by: "group"})
            c = c[c.group != ""]
            rows.append(c.assign(grouping=by, n=c.group.map(n)))
        GT = pd.concat(rows, ignore_index=True)[["grouping", "group", "type", "n", "k"]]
        GT["share"], GT["low"], GT["high"] = wilson(GT.k.values, GT.n.values)
        GT.loc[GT.n < MIN_N, ["share", "low", "high"]] = np.nan
        blank_small(GT, ["k"], ["share"], "group").to_csv(os.path.join(out, "gap_types_by_group.csv"), index=False)
        # gap intensity per principle and family
        Gp = G[G.principle.isin(S.ids)].drop_duplicates(["key", "principle"])
        rows = []
        for lab, m in (("all", main_), ("physical AI", S.sets["physical"]), ("general AI", S.sets["general"])):
            keys = set(D.index[m]); gp = Gp[Gp.key.isin(keys)]
            expr = S.B[m].sum()
            k = gp.principle.value_counts().reindex(S.ids).fillna(0).astype(int)
            rows.append(pd.DataFrame({"set": lab, "principle": S.ids, "name": [S.name[i] for i in S.ids], "family": [S.family[i] for i in S.ids],
                                      "n_gap_sources": k.values, "n_expressing": expr.values,
                                      "gap_intensity": 100 * k.values / np.where(expr.values > 0, expr.values, np.nan)}))
        GI = pd.concat(rows, ignore_index=True)
        rows = []
        for lab, m in (("all", main_), ("physical AI", S.sets["physical"]), ("general AI", S.sets["general"])):
            keys = set(D.index[m]); gp = Gp[Gp.key.isin(keys)].assign(fam=lambda d: d.principle.map(S.family)).drop_duplicates(["key", "fam"])
            fam_expr = S.B[m].T.groupby(pd.Series(S.family)).max().T.sum()
            k = gp.fam.value_counts().reindex(list(S.fam_name)).fillna(0).astype(int)
            rows.append(pd.DataFrame({"set": lab, "family": list(S.fam_name), "name": list(S.fam_name.values()), "n_gap_sources": k.values,
                                      "n_expressing": fam_expr.reindex(list(S.fam_name)).values,
                                      "gap_intensity": 100 * k.values / fam_expr.reindex(list(S.fam_name)).replace(0, np.nan).values}))
        GF = pd.concat(rows, ignore_index=True)
        blank_small(GI, ["n_gap_sources"], ["gap_intensity"]).to_csv(os.path.join(out, "gap_intensity_principles.csv"), index=False)
        blank_small(GF, ["n_gap_sources"], ["gap_intensity"]).to_csv(os.path.join(out, "gap_intensity_families.csv"), index=False)
        top = {s: GI[(GI.set == s) & (GI.n_gap_sources >= a.min_gap)].nlargest(20, "gap_intensity") for s in ("all", "physical AI")}
        pd.concat(top.values()).to_csv(os.path.join(out, "gap_intensity_top20.csv"), index=False)
        # figure: gap type by voice (heatmap of shares)
        V = GT[GT.grouping == "voice"]
        vo = [v for v in VOICE_ORDER if v in set(V.group) and V.n[V.group == v].iloc[0] >= MIN_N]
        if vo:
            P = blank_small(V, ["k"], ["share"], "group").pivot(index="group", columns="type", values="share").reindex(index=vo, columns=types) * 100
            nn = V.drop_duplicates("group").set_index("group").n
            fig, ax = plt.subplots(figsize=(7.1, 2.4 + 0.25 * len(vo)))
            im = ax.imshow(P.values.astype(float), cmap="Blues", vmin=0, aspect="auto")
            for i in range(P.shape[0]):
                for j in range(P.shape[1]):
                    v = P.values[i, j]
                    if np.isfinite(v): ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=6, color="white" if v > 0.6 * np.nanmax(P.values) else "black")
            ax.set_xticks(range(len(types)), [nice(t) for t in types], rotation=45, ha="right")
            ax.set_yticks(range(len(vo)), [f"{v} (n={nn[v]})" for v in vo])
            ax.set_title("Types of governance gap named, by voice: % of sources naming a governance gap (main corpus)\nblank: fewer than 5 sources", loc="left")
            fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01).set_label("% of sources")
            fig.tight_layout(); save(fig, os.path.join(out, "gap_type_by_voice"))
        # figure: gap intensity by family, physical vs general
        F = GF[GF.set != "all"].pivot(index="family", columns="set", values="gap_intensity").reindex(list(S.fam_name))
        Fk = GF[GF.set != "all"].pivot(index="family", columns="set", values="n_gap_sources").reindex(list(S.fam_name))
        F = F.where(Fk >= MIN_K)
        fig, ax = plt.subplots(figsize=(7.1, 4.2)); y = np.arange(len(F))
        for off, s, col in ((-0.2, "physical AI", "#257de0"), (0.2, "general AI", "#f47230")):
            if s in F: ax.barh(y + off, F[s], height=0.38, color=col, label=f"{s} (n = {int(S.sets['physical' if s == 'physical AI' else 'general'].sum())} sources)")
        ax.set_yticks(y, [f"{f} {S.fam_name[f]}" for f in F.index]); ax.invert_yaxis()
        ax.set_xlabel("sources naming a governance gap about the family per 100 sources expressing it")
        ax.set_title("Gap intensity by principle family, physical versus general AI (main corpus)", loc="left")
        ax.legend(frameon=False, loc="lower right"); ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout(); save(fig, os.path.join(out, "gap_intensity_family_physical_general"))
        GTb = blank_small(GT, ["k"], ["share"], "group")
        ov = GTb[GTb.grouping == "all"]
        L += ["Governance gaps by type (share of sources naming a governance gap): " + ", ".join(
            f"{nice(t)} {pct(x)}" for t, x in zip(ov.type, ov.share)) + ".", ""]
        ph = GTb[GTb.grouping == "physical"].pivot(index="type", columns="group", values="share")
        if {"physical AI", "general AI"} <= set(ph.columns):
            L += ["Physical versus general: " + ", ".join(f"{nice(t)} {pct(r['physical AI'])} vs {pct(r['general AI'])}" for t, r in ph.iterrows()) + ".", ""]
        fa = blank_small(GF[GF.set != "all"], ["n_gap_sources"], ["gap_intensity"]).pivot(index="name", columns="set", values="gap_intensity")
        L += ["Gap intensity by family (physical / general, sources naming a gap per 100 sources expressing the family): " + "; ".join(
            f"{n} {num(r.get('physical AI'))} / {num(r.get('general AI'))}" for n, r in fa.iterrows()) + ".", ""]
        for s, t in top.items():
            L += [f"Highest gap intensity ({s}, principles with at least {a.min_gap} gap-naming sources): " + ("; ".join(
                f"{r.name} {r.gap_intensity:.1f} ({r.n_gap_sources} of {r.n_expressing})" for r in t.head(10).itertuples()) or "none reaches the threshold") + ".", ""]
    L += ["## Caveats", "",
          "- Tensions and gaps are free text from the first-pass reading, classified afterwards; a source's list is the reader's selection, not exhaustive.",
          "- 'Left' and 'right' in a pair follow codebook order; which side prevails is the classifier's reading of how the source settles it.",
          "- Gap intensity divides by sources expressing the principle in this layer; a principle that is rarely expressed but often missed can exceed 100.",
          "- Counts describe this corpus, not governance at large."]
    open(os.path.join(out, "34_tensions_gaps_summary.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
