"""The frames around the principles: foundations, harms, protected groups, tools, participation, robot framing, stance.

For each multiple-choice context field of the first pass (and the single-choice stance) this script computes, among
sources that express at least one principle (`normative`; `plus_normative` for voices):
  * prevalence of each option, physical-AI versus general-AI sources (the two-group statistics of `odds_table`);
  * shares with Wilson intervals by voice, World Bank region, north/south and period, and the options that are
    distinctive for each group against the rest of the set (Fisher exact test, Benjamini-Hochberg q within the field,
    notable at q < 0.05 and at least 5 percentage points);
  * for participation, how often sources that give a say to workers, affected communities, Indigenous peoples or faith
    communities come from those voices themselves;
  * robot framing by physical-AI type.
Options meaning "nothing stated" (none_stated, not_addressed, not_applicable, blank) are not options: shares are of all
sources in the group, and the number of sources with nothing stated is reported separately. Robot framing shares are
also given among sources that frame the machine at all (`share_framed`), because most general-AI sources do not.
Cells describing 1 to 4 sources are blanked, except for the labor, faith and Indigenous voices taken as a whole.

Writes to results/<layer>/33_context_fields/: CSV tables, heatmaps (PNG 200 dpi and PDF) and 33_context_fields_summary.md.
"""
import argparse, os

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis_common import RESULTS, VOICE_ORDER, PERIOD_ORDER, bh, explode, load, odds_table, wilson

FIELDS = ["normative_foundations", "harms_addressed", "protected_groups", "governance_tools", "participation",
          "robot_framing", "stance"]
EMPTY = {"", "none_stated", "not_addressed", "not_applicable", "nan"}
EXEMPT = {"labor", "faith", "indigenous"}
MIN_N, MIN_K = 15, 5
SELF = {"workers_and_unions": ["labor"], "indigenous_peoples": ["indigenous"], "faith_communities": ["faith"],
        "affected_communities_and_public": ["civil society", "labor", "faith", "indigenous"]}
plt.rcParams.update({"font.size": 7, "axes.titlesize": 8, "figure.dpi": 100})


def nice(s):
    return str(s).replace("_", " ")


def options(D, field):
    """0/1 matrix sources x options (empty options dropped), and a mask of sources with nothing stated."""
    long = explode(D, field)
    long = long[~long[field].isin(EMPTY)]
    O = pd.crosstab(long["key"], long[field]).clip(upper=1).reindex(D.index).fillna(0).astype("int8")
    O = O[O.sum().sort_values(ascending=False).index]
    return O, O.sum(axis=1) == 0


def by_group(O, empty, groups, mask, order):
    """Long table: group x option counts and shares (Wilson), small cells blanked."""
    rows = []
    for g in order:
        m = mask & (groups == g)
        n, k = int(m.sum()), O[m].sum()
        p, lo, hi = wilson(k.values, n)
        nf = n - int(empty[m].sum())
        rows.append(pd.DataFrame({"group": g, "option": O.columns, "n": n, "n_addressed": nf, "k": k.values,
                                  "share": p, "low": lo, "high": hi,
                                  "share_addressed": k.values / max(nf, 1)}))
    T = pd.concat(rows, ignore_index=True)
    small_n = T.n < MIN_N
    T.loc[small_n, ["share", "low", "high", "share_addressed"]] = np.nan
    T.loc[T.n_addressed < MIN_N, "share_addressed"] = np.nan
    small_k = (T.k > 0) & (T.k < MIN_K) & ~T.group.isin(EXEMPT)
    T["k"] = T.k.astype("Int64"); T.loc[small_k, "k"] = pd.NA
    T.loc[small_k, ["share", "low", "high", "share_addressed"]] = np.nan
    T["note"] = np.where(small_n, "n too small", np.where(small_k, "fewer than 5", ""))
    return T


def distinctive(O, groups, mask, order):
    """Each group against the rest of the set, per option; BH across the whole field."""
    rows = []
    for g in order:
        a = mask & (groups == g)
        if a.sum() < MIN_N: continue
        t = odds_table(O, a, mask & ~a).rename(columns={"principle": "option"}); t.insert(0, "group", g); rows.append(t)
    T = pd.concat(rows, ignore_index=True)
    T["q"] = bh(T.p.values)
    T["notable"] = (T.q < .05) & (T.diff_pp.abs() >= 5)
    small = ((T.k_a > 0) & (T.k_a < MIN_K) & ~T.group.isin(EXEMPT)) | ((T.k_b > 0) & (T.k_b < MIN_K))
    T.loc[small, ["k_a", "k_b", "share_a", "share_b"]] = np.nan
    return T


def heatmap(T, value, title, path, row_order, col_order):
    P = T.pivot(index="group", columns="option", values=value).reindex(index=row_order, columns=col_order) * 100
    n = T.drop_duplicates("group").set_index("group")["n_addressed" if value == "share_addressed" else "n"]
    fig, ax = plt.subplots(figsize=(7.1, 0.9 + 0.22 * len(row_order) + 0.06 * max(len(nice(c)) for c in col_order)))
    im = ax.imshow(P.values.astype(float), cmap="Blues", vmin=0, vmax=max(10, np.nanmax(P.values)), aspect="auto")
    for i in range(P.shape[0]):
        for j in range(P.shape[1]):
            v = P.values[i, j]
            if np.isfinite(v): ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=6,
                                       color="white" if v > 0.6 * np.nanmax(P.values) else "black")
    ax.set_xticks(range(P.shape[1]), [nice(c) for c in col_order], rotation=55, ha="right")
    ax.set_yticks(range(P.shape[0]), [f"{r} (n={n[r]})" + (" n too small" if n[r] < MIN_N else "") for r in row_order])
    ax.set_title(title, loc="left")
    fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01).set_label("% of sources")
    fig.text(0.01, 0.005, "Blank cell: fewer than 5 sources (not shown) or group too small.", fontsize=6, color="0.35")
    fig.tight_layout(rect=(0, 0.015, 1, 1)); save(fig, path)


def save(fig, path):
    fig.savefig(path + ".png", dpi=200); fig.savefig(path + ".pdf"); plt.close(fig)


def pct(x): return f"{100 * x:.0f}%"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed", choices=["open", "closed"])
    ap.add_argument("--tables", default="/home/user/work/tables")
    a = ap.parse_args()
    S = load(a.tables, a.layer); D = S.docs
    out = os.path.join(RESULTS, a.layer, "33_context_fields"); os.makedirs(out, exist_ok=True)
    nm, pn = S.sets["normative"], S.sets["plus_normative"]
    phys, gen = nm & S.sets["physical"], nm & S.sets["general"]
    groupings = {"voice": (pn, [v for v in VOICE_ORDER if (pn & (D.voice == v)).sum()]),
                 "wb_region": (nm, sorted(set(D.wb_region[nm]) - {""})),
                 "north_south": (nm, ["high income", "low and middle income", "international"]),
                 "period": (nm, PERIOD_ORDER)}
    lines, cover, PG, DI, OT = [], [], {}, {}, {}
    for f in FIELDS:
        O, empty = options(D, f)
        cover.append({"field": f, "n_normative": int(nm.sum()), "n_nothing_stated": int((empty & nm).sum()),
                      "n_physical": int(phys.sum()), "n_nothing_stated_physical": int((empty & phys).sum()),
                      "n_general": int(gen.sum()), "n_nothing_stated_general": int((empty & gen).sum())})
        t = odds_table(O, phys, gen).rename(columns={"principle": "option", "n_a": "n_physical", "k_a": "k_physical",
                       "share_a": "share_physical", "n_b": "n_general", "k_b": "k_general", "share_b": "share_general"})
        t.insert(1, "k_all", O[nm].sum().values); t.insert(2, "share_all", O[nm].mean().values)
        t["notable"] = (t.q < .05) & (t.diff_pp.abs() >= 5)
        t.to_csv(os.path.join(out, f"{f}_physical_vs_general.csv"), index=False)
        OT[f] = t
        for gname, (mask, order) in groupings.items():
            T = by_group(O, empty, D[gname], mask, order); T.insert(0, "grouping", gname)
            Dt = distinctive(O, D[gname], mask, order); Dt.insert(0, "grouping", gname)
            PG[f, gname], DI[f, gname] = T, Dt
        pd.concat([PG[f, g] for g in groupings]).to_csv(os.path.join(out, f"{f}_by_group.csv"), index=False)
        pd.concat([DI[f, g] for g in groupings]).to_csv(os.path.join(out, f"{f}_distinctive.csv"), index=False)
        val = "share_addressed" if f == "robot_framing" else "share"
        lab = "voice (main corpus plus supplementary documents, sources expressing a principle)"
        heatmap(PG[f, "voice"], val, f"{nice(f).capitalize()} by voice: % of {'sources that frame the machine' if f == 'robot_framing' else 'sources'}\n{lab}",
                os.path.join(out, f"heatmap_voice_{f}"), groupings["voice"][1], list(O.columns))
        if f in ("normative_foundations", "participation"):
            heatmap(PG[f, "wb_region"], "share", f"{nice(f).capitalize()} by region: % of main-corpus sources expressing a principle",
                    os.path.join(out, f"heatmap_region_{f}"), groupings["wb_region"][1], list(O.columns))
    pd.DataFrame(cover).to_csv(os.path.join(out, "coverage.csv"), index=False)

    # participation: do the groups given a say speak for themselves? (plus set: the thin voices are in the supplement)
    O, _ = options(D, "participation"); rows = []
    for opt, own in SELF.items():
        if opt not in O: continue
        m = pn & (O[opt] == 1); k = int((m & D.voice.isin(own)).sum()); n = int(m.sum())
        n_own = int((pn & D.voice.isin(own)).sum()); k_own = int((pn & D.voice.isin(own) & (O[opt] == 1)).sum())
        rows.append({"participant_option": opt, "own_voices": "|".join(own), "n_naming": n, "k_from_own_voices": k,
                     "share_from_own_voices": k / max(n, 1), "n_own_voices": n_own, "k_own_voices_naming": k_own,
                     "share_own_voices_naming": k_own / max(n_own, 1)})
    SP = pd.DataFrame(rows); SP.to_csv(os.path.join(out, "participation_self_representation.csv"), index=False)

    # robot framing by physical-AI type (physical normative sources) and by period
    O, empty = options(D, "robot_framing")
    ty = explode(D[phys], "physical_ai_types"); ty = ty[~ty.physical_ai_types.isin(EMPTY)]
    types = ty.physical_ai_types.value_counts(); types = list(types[types >= MIN_N].index)
    rows = []
    for t_ in types:
        keys = ty.key[ty.physical_ai_types == t_].unique(); m = D.index.isin(keys) & phys
        rows.append(by_group(O, empty, pd.Series(t_, index=D.index), pd.Series(m, index=D.index), [t_]))
    FT = pd.concat(rows, ignore_index=True); FT.to_csv(os.path.join(out, "robot_framing_by_physical_type.csv"), index=False)
    heatmap(FT, "share_addressed", "Robot framing by physical-AI type: % of physical-AI sources that frame the machine",
            os.path.join(out, "heatmap_type_robot_framing"), types, list(O.columns))

    # summary
    c = pd.DataFrame(cover).set_index("field")
    L = [f"# Context fields: foundations, harms, protected groups, tools, participation, robot framing, stance ({a.layer} layer)", "",
         f"Sources: main corpus sources expressing at least one principle in the {a.layer} layer, n = {int(nm.sum())} "
         f"({int(phys.sum())} physical-AI, {int(gen.sum())} general-AI); "
         f"{int(nm.sum())} of {int(S.sets['main'].sum())} main-corpus sources ({pct(nm.sum() / S.sets['main'].sum())}) are normative. "
         f"Comparisons by voice use the main corpus plus supplementary documents (n = {int(pn.sum())}). Shares are of all sources "
         "in the group; a source can name several options. Notable = Benjamini-Hochberg q < 0.05 and at least 5 points.", "",
         "Sources with nothing stated: " + "; ".join(f"{nice(f)} {int(c.n_nothing_stated[f])} ({pct(c.n_nothing_stated[f] / c.n_normative[f])})" for f in FIELDS), ""]

    def top(T, g, k=3):
        r = T[(T.group == g) & (T.share > 0)].nlargest(k, "share")
        return ", ".join(f"{nice(o)} {pct(s)}" for o, s in zip(r.option, r.share))

    def dist(f, gname, g, k=3, up=True):
        t = DI[f, gname]; t = t[(t.group == g) & t.notable & ((t.diff_pp > 0) if up else (t.diff_pp < 0))]
        t = t.reindex(t.diff_pp.abs().sort_values(ascending=False).index).head(k)
        return ", ".join(f"{nice(o)} ({pct(s)} vs {pct(r)})" for o, s, r in zip(t.option, t.share_a, t.share_b)) or "none notable"

    def pvg(f, k=5, up=True):
        t = OT[f][OT[f].notable]; t = t[t.diff_pp > 0] if up else t[t.diff_pp < 0]
        t = t.reindex(t.diff_pp.abs().sort_values(ascending=False).index).head(k)
        return ", ".join(f"{nice(o)} {pct(x)} vs {pct(y)}" for o, x, y in zip(t.option, t.share_physical, t.share_general)) or "none notable"

    voices = [v for v in groupings["voice"][1] if (pn & (D.voice == v)).sum() >= MIN_N]
    L += ["## 1. Grounds of argument (normative foundations)", "",
          "Most frequent foundations overall: " + ", ".join(f"{nice(o)} {pct(s)}" for o, s in zip(OT['normative_foundations'].option[:6], OT['normative_foundations'].share_all[:6])) + ".",
          "Physical-AI sources more often (physical vs general): " + pvg("normative_foundations") + ".",
          "General-AI sources more often: " + pvg("normative_foundations", up=False) + ".", "",
          "Top three foundations by voice (n in the CSV):", ""]
    L += [f"- {v}: {top(PG['normative_foundations', 'voice'], v)}; distinctive: {dist('normative_foundations', 'voice', v)}" for v in voices]
    L += ["", "## 2. Harms", "",
          "Most frequent harms in physical-AI sources: " + ", ".join(f"{nice(o)} {pct(s)}" for o, s in OT['harms_addressed'].nlargest(6, 'share_physical')[['option', 'share_physical']].values) + ".",
          "More frequent in physical-AI sources: " + pvg("harms_addressed") + ".",
          "Rarer in physical-AI sources than in general-AI sources: " + pvg("harms_addressed", up=False) + ".", "",
          "## 3. Protected groups", "",
          "Share of sources naming each group, physical / general: " + "; ".join(f"{nice(o)} {pct(x)} / {pct(y)}" for o, x, y in OT['protected_groups'][['option', 'share_physical', 'share_general']].values) + ".", "",
          "## 4. Participation", "",
          "Who is given a say, all normative sources: " + ", ".join(f"{nice(o)} {pct(s)}" for o, s in OT['participation'][['option', 'share_all']].values) + ".", ""]
    L += [f"- {v}: {top(PG['participation', 'voice'], v, 4)}" for v in voices]
    L += ["", "By region (distinctive against the rest): "]
    L += [f"- {g}: {dist('participation', 'wb_region', g, 2)}; fewer: {dist('participation', 'wb_region', g, 2, up=False)}" for g in groupings["wb_region"][1]]
    L += ["", "Self-representation (main corpus plus supplementary documents): " + "; ".join(
        f"of {r.n_naming} sources naming {nice(r.participant_option)} as participants, {r.k_from_own_voices} ({pct(r.share_from_own_voices)}) come from {r.own_voices.replace('|', ', ')} voices"
        f" (and {pct(r.share_own_voices_naming)} of those voices name them)" for r in SP.itertuples()) + ".", "",
          "## 5. How the machine is pictured (robot framing, among sources that frame it)", ""]
    RF = PG["robot_framing", "voice"]
    L += [f"- {v} (n framing = {RF.n_addressed[RF.group == v].iloc[0]}): {top(RF.assign(share=RF.share_addressed), v) or 'n too small'}" for v in voices]
    L += ["", "By physical-AI type: " + "; ".join(f"{t_}: {top(FT.assign(share=FT.share_addressed), t_, 2)}" for t_ in types) + ".",
          "By period: " + "; ".join(f"{p}: {top(PG['robot_framing', 'period'].assign(share=PG['robot_framing', 'period'].share_addressed), p, 2)}" for p in PERIOD_ORDER) + ".", "",
          "## 6. Stance", ""]
    L += [f"- {v}: {top(PG['stance', 'voice'], v, 3)}" for v in voices]
    L += ["", "By region: " + "; ".join(f"{g}: {top(PG['stance', 'wb_region'], g, 2)}" for g in groupings["wb_region"][1]) + ".",
          "By period: " + "; ".join(f"{p}: {top(PG['stance', 'period'], p, 2)}" for p in PERIOD_ORDER) + ".", "",
          "## Caveats", "",
          "- The context fields come from the first-pass reading of each source; they are the reader's classification, not the source's words.",
          "- In this corpus, voices differ in document form (laws versus papers), which shapes foundations and stance; differences are descriptive.",
          "- Thin voices (labor, faith, Indigenous) come largely from a purposive supplement; their shares describe the collected documents, not the voices at large.",
          "- Region 'European Union (body)' and 'International' are issuer groups, not World Bank regions."]
    open(os.path.join(out, "33_context_fields_summary.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
