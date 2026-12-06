"""Main figures for the report, in one consistent style.

Draws twelve figures from the document-by-principle matrix (via analysis_common.load) and a few pre-computed tables
of the other analysis scripts (read for the chosen layer; a figure is skipped with a printed note if its table is
missing):

  fig01  families: physical-AI against general-AI normative sources (dumbbell)
  fig02  principles: largest physical-minus-general differences, and the physical-AI-specific principles
  fig03  voice by family heatmap (main corpus plus supplementary documents)
  fig04  most distinctive principles of each voice (difference from all other voices)
  fig05  principles carried by thin voices (voice_adds/carried.csv)
  fig06  kinds of physical AI by their most distinctive principles
  fig07  regions by family (difference from all other regions)
  fig08  families by period, physical against general AI (time/period_families.csv)
  fig08b rising and falling principles among physical-AI sources (time/trends.csv for the ranking if present)
  fig09  diversity: rarefied Hill number by voice (30_richness_by_group.csv) and accumulation curves
  fig10  how often a value is stated against how often it is backed by a mechanism (32_operationalisation_table.csv)
  fig11  the most frequent family pairs in tension and how they are settled (34_tensions_gaps/tension_family_pairs.csv)
  fig12  schematic of the study design

Writes PNG (200 dpi) and PDF for each figure, and figures.md (caption drafts with the key numbers, all computed) to
--out (default values_study/paper/figures/). Only aggregates are drawn.
"""
import argparse, json, os, textwrap

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.text, matplotlib.ticker
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
import pandas as pd

from analysis_common import load, explode, display, RESULTS, STUDY, VOICE_ORDER, THIN, PERIOD_ORDER

BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SEQ = LinearSegmentedColormap.from_list("seq", ["#ffffff", "#cce3fd", "#84b9f3", "#338ced", "#1757ac", "#0e3d7e"]).with_extremes(bad="white")
DIV = LinearSegmentedColormap.from_list("div", ["#dc3c3d", "#efefef", "#1757ac"]).with_extremes(bad="white")
W = 17 / 2.54  # print width in inches
ESTABLISHMENT = ["government", "regulator", "intergovernmental", "standards body", "industry", "academia"]
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 10, "axes.titlelocation": "left", "axes.labelsize": 8,
    "axes.labelcolor": INK2, "axes.edgecolor": AXIS, "axes.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": 8, "ytick.labelsize": 8, "xtick.major.size": 0, "ytick.major.size": 0,
    "legend.fontsize": 8, "legend.frameon": False, "legend.labelcolor": INK2, "text.color": INK, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.axisbelow": True, "figure.facecolor": "white", "savefig.facecolor": "white", "pdf.fonttype": 42})


# ---------------------------------------------------------------- helpers
MINUS = "\u2212"
NOT_VOICES = {"news media", "other"}  # not voices of interest: left out of the voice figures


def sg(v, fmt="{:+.0f}"):
    """Signed number with the true minus sign; zero printed without a sign."""
    t = fmt.format(v)
    if t.lstrip("+-").strip("0.") == "": t = t.lstrip("+-")
    return t.replace("-", MINUS)


def wrap(s, width): return "\n".join(textwrap.wrap(str(s), width)) or str(s)
def pct(x): return f"{100 * x:.0f}%"
def group_label(v, n): return f"{display(str(v).replace('_', ' '))} ({n:,})"


def shares(B, mask, ids=None):
    """Share of the sources in mask that express each principle (or family columns)."""
    X = B.loc[mask, ids] if ids is not None else B.loc[mask]
    return X.mean() if len(X) else X.sum() * np.nan


def family_matrix(S):
    """0/1 per source and family: the source expresses at least one principle of the family."""
    fams = list(S.fam_name)
    return pd.DataFrame({f: S.B[[i for i in S.ids if S.family[i] == f]].max(axis=1) for f in fams})


def by_family(S, ids):
    order = {i: k for k, i in enumerate(S.ids)}
    return sorted(ids, key=lambda i: (S.family[i], order[i]))


def read_table(path, note):
    """Read a pre-computed table, retrying once if it is being rewritten; None (with a printed note) if missing."""
    if not os.path.exists(path):
        print(f"  skipped {note}: {path} not found"); return None
    for attempt in range(3):
        try:
            T = pd.read_csv(path)
            if len(T): return T
        except Exception as e:
            print(f"  retrying {path}: {e}")
        import time; time.sleep(5)
    print(f"  skipped {note}: {path} empty or unreadable"); return None


def save(fig, out, name):
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(out, f"{name}.{ext}"), dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig); print(f"  wrote {name}")


def value_grid(ax, axis="x"):
    ax.grid(axis=axis); ax.spines["left" if axis == "x" else "bottom"].set_visible(axis != "x")
    if axis == "x": ax.tick_params(axis="y", length=0)


def dumbbell(ax, labels, a, b, la, lb, ca=BLUE, cb=ORANGE, value_labels=True):
    """Rows top to bottom; a and b in percent. Values printed outside the two ends."""
    y = np.arange(len(labels))[::-1]
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    ax.hlines(y, lo, hi, color=AXIS, lw=1.5, zorder=1)
    ax.plot(a, y, "o", ms=6, color=ca, mec="white", mew=1, label=la, zorder=3)
    ax.plot(b, y, "o", ms=6, color=cb, mec="white", mew=1, label=lb, zorder=3)
    if value_labels:
        for yy, l, h in zip(y, lo, hi):
            ax.annotate(f"{h:.0f}", (h, yy), xytext=(5, 0), textcoords="offset points", va="center", fontsize=7, color=INK)
            if round(h) != round(l):
                ax.annotate(f"{l:.0f}", (l, yy), xytext=(-5, 0), textcoords="offset points", va="center", ha="right", fontsize=7, color=INK)
    ax.set_yticks(y, labels); ax.set_ylim(-0.7, len(labels) - 0.3)
    ax.tick_params(axis="y", labelsize=7.5)
    value_grid(ax, "x")


def heatmap(ax, Z, cmap, vmin, vmax, annotate=True, fmt="{:.0f}", fontsize=8):
    """Z: DataFrame of values (NaN = blank cell). Annotation text white on dark cells."""
    im = ax.imshow(Z.values.astype(float), cmap=cmap, vmin=vmin, vmax=vmax, aspect="auto", interpolation="nearest")
    ax.set_xticks(range(Z.shape[1])); ax.set_yticks(range(Z.shape[0]))
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_xticks(np.arange(-.5, Z.shape[1]), minor=True); ax.set_yticks(np.arange(-.5, Z.shape[0]), minor=True)
    ax.grid(which="minor", color="white", lw=1); ax.tick_params(which="minor", length=0); ax.grid(which="major", visible=False)
    if annotate:
        norm = plt.Normalize(vmin, vmax)
        for (r, c), v in np.ndenumerate(Z.values.astype(float)):
            if np.isnan(v): continue
            rgb = np.array(to_rgb(cmap(norm(v))))
            lum = 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
            txt = sg(v, fmt)
            ax.text(c, r, txt, ha="center", va="center", fontsize=fontsize, color="white" if lum < 0.5 else INK)
    return im


def colorbar(fig, im, ax, label, horizontal=True, **kw):
    cb = fig.colorbar(im, ax=ax, orientation="horizontal" if horizontal else "vertical", **kw)
    cb.outline.set_visible(False); cb.ax.tick_params(labelsize=7, colors=INK2, length=0); cb.set_label(label, color=INK2, fontsize=8)
    return cb


def voice_rows(S, min_n):
    """Voices (VOICE_ORDER) with at least min_n plus_normative sources: (voice, n, share supplementary)."""
    D, pn = S.docs, S.sets["plus_normative"]
    rows = []
    for v in [v for v in VOICE_ORDER if v not in NOT_VOICES]:
        m = pn & (D.voice == v)
        if m.sum() >= min_n: rows.append((v, int(m.sum()), float(D.is_supplement[m].mean())))
    return rows


def voice_label(v, n, sup): return f"{display(v)}{'*' if sup > 0.5 else ''} ({n:,})"


def family_brackets(ax, S, cols, y, min_chars_per_col=4.5):
    """Separators between families and the family name above its columns where it fits."""
    fam = [S.family[c] for c in cols]
    starts = [0] + [k for k in range(1, len(fam)) if fam[k] != fam[k - 1]] + [len(fam)]
    for s, e in zip(starts[:-1], starts[1:]):
        if s > 0: ax.axvline(s - 0.5, color=INK2, lw=0.8)
    labels = []
    for s, e in zip(starts[:-1], starts[1:]):
        width = (e - s) * min_chars_per_col
        lines = textwrap.wrap(S.fam_name[fam[s]], max(int(width), 1))
        labels.append(((s + e - 1) / 2, lines) if len(lines) <= 3 and all(len(l) <= width for l in lines) else None)
    if all(labels):  # family names only if every one fits; otherwise the rules alone separate the families
        for x, lines in labels:
            ax.text(x, y, "\n".join(lines), ha="center", va="bottom", fontsize=7, color=INK2, transform=ax.get_xaxis_transform())
    return all(labels)


# ---------------------------------------------------------------- figures
def fig01(S, F, out):
    nm, ph, ge = S.sets["normative"], S.sets["normative"] & S.sets["physical"], S.sets["normative"] & S.sets["general"]
    a, b = 100 * shares(F, ph), 100 * shares(F, ge)
    d = (a - b).sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(W, 5.0))
    dumbbell(ax, [wrap(S.fam_name[f], 60) for f in d.index], a[d.index].values, b[d.index].values,
             f"Physical AI (n={ph.sum():,})", f"General AI (n={ge.sum():,})")
    ax.set_xlabel("Share of normative sources expressing the family (%)"); ax.set_xlim(-6, 105)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    save(fig, out, "fig01_families_physical_vs_general")
    top, bot = d.index[0], d.index[-1]
    return dict(caption=f"Share of normative main-corpus sources expressing at least one principle of each of the 16 families, "
                f"physical-AI sources (blue, n={ph.sum():,}) against general-AI sources (orange, n={ge.sum():,}). Families are sorted by the "
                f"difference (physical minus general), largest first; the numbers at the dot ends are the two shares in percent.",
                numbers=[f"Largest physical-AI excess: {S.fam_name[top]}, {a[top]:.0f}% against {b[top]:.0f}% ({sg(d[top])} points).",
                         f"Largest general-AI excess: {S.fam_name[bot]}, {a[bot]:.0f}% against {b[bot]:.0f}% ({sg(d[bot])} points).",
                         f"Families where physical-AI sources are higher: {(d > 0).sum()} of 16.",
                         f"Normative share of main sources: physical {ph.sum() / S.sets['physical'].sum():.0%}, general {ge.sum() / S.sets['general'].sum():.0%}."])


def fig02(S, out, k=12):
    ph, ge = S.sets["normative"] & S.sets["physical"], S.sets["normative"] & S.sets["general"]
    a, b = 100 * shares(S.B, ph, S.ids), 100 * shares(S.B, ge, S.ids)
    gen = [i for i in S.ids if S.scope[i] in ("general", "both")]
    d = (a - b)[gen].sort_values(ascending=False)
    pos, neg = d[d > 0].head(k), d[d < 0].tail(k)
    left = list(pos.index) + list(neg.index)
    spec = shares(S.B, ph, [i for i in S.ids if S.scope[i] == "physical_ai_specific"]).sort_values(ascending=False) * 100
    rows = max(len(left), len(spec))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(W, 0.3 * rows + 1.2), gridspec_kw=dict(wspace=1.25))
    dumbbell(ax1, [wrap(S.name[i], 32) for i in left], a[left].values, b[left].values,
             f"Physical AI (n={ph.sum():,})", f"General AI (n={ge.sum():,})")
    ax1.set_ylim(-0.7 - (rows - len(left)), len(left) - 0.3)
    if len(pos) and len(neg): ax1.axhline(len(neg) - 0.5, color=AXIS, lw=0.8)
    ax1.set_xlabel("Share of normative sources (%)"); xm = max(a[left].max(), b[left].max()); ax1.set_xlim(-0.12 * xm, xm * 1.22)
    ax1.set_title("General principles: largest differences", fontsize=10, pad=34)
    ax1.legend(loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=1, fontsize=7.5)
    y = np.arange(len(spec))[::-1]
    ax2.barh(y, spec.values, height=0.7, color=BLUE)
    for yy, v in zip(y, spec.values): ax2.text(v + spec.max() * 0.02, yy, f"{v:.0f}", va="center", fontsize=7)
    ax2.set_yticks(y, [wrap(S.name[i], 30) for i in spec.index]); ax2.set_ylim(-0.7 - (rows - len(spec)), len(spec) - 0.3)
    ax2.set_xlim(0, spec.max() * 1.15); value_grid(ax2, "x")
    ax2.set_xlabel(f"Share of physical-AI normative\nsources (%), n={ph.sum():,}")
    ax2.set_title("Physical-AI-specific principles", fontsize=10, pad=34)
    save(fig, out, "fig02_principles_physical_vs_general")
    return dict(caption=f"Left: among the {len(gen)} principles whose scope is general or both, the {len(pos)} with the largest positive and the "
                f"{len(neg)} with the largest negative difference in percentage points between physical-AI (blue, n={ph.sum():,}) and "
                f"general-AI (orange, n={ge.sum():,}) normative main-corpus sources; the line separates the two groups. Right: the "
                f"{len(spec)} principles specific to physical AI, ranked by their share among physical-AI normative sources.",
                numbers=[f"Largest physical excess among general principles: {S.name[pos.index[0]]} ({sg(pos.iloc[0])} points)." if len(pos) else "No general principle is higher among physical-AI sources.",
                         f"Largest general-AI excess: {S.name[neg.index[-1]]} ({sg(neg.iloc[-1])} points)." if len(neg) else "No general principle is lower among physical-AI sources.",
                         f"Most frequent physical-specific principle: {S.name[spec.index[0]]} ({spec.iloc[0]:.0f}% of physical-AI sources).",
                         f"Physical-specific principles stated by at least 10% of physical-AI sources: {(spec >= 10).sum()} of {len(spec)}."])


def fig03(S, F, out, min_n=15):
    D, pn = S.docs, S.sets["plus_normative"]
    rows = voice_rows(S, min_n)
    Z = pd.DataFrame([100 * shares(F, pn & (D.voice == v)) for v, _, _ in rows], index=[voice_label(*r) for r in rows])
    fig, ax = plt.subplots(figsize=(W, 0.3 * len(rows) + 2.6))
    im = heatmap(ax, Z, SEQ, 0, 100)
    ax.xaxis.tick_top(); ax.set_yticklabels(Z.index)
    ax.set_xticklabels([wrap(S.fam_name[f], 30) for f in Z.columns], rotation=90, fontsize=7.5)
    colorbar(fig, im, ax, "Share of the voice's normative sources expressing the family (%)", shrink=0.5, pad=0.03, aspect=35)
    save(fig, out, "fig03_voice_by_family")
    stars = [display(v) for v, _, s in rows if s > 0.5]
    spread = (Z.max() - Z.min()).sort_values()
    return dict(caption=f"Share of each voice's normative sources (main corpus plus supplementary documents) that express at least one "
                f"principle of each family. Rows: the {len(rows)} voices with at least {min_n} normative sources, n in parentheses "
                f"(voices with fewer, and the residual groups news media and other, are not shown). An asterisk marks voices where more than half of the sources come from the "
                f"purposive supplement of thin voices ({', '.join(stars) or 'none'}); their shares describe the documents collected, not "
                f"a prevalence. Read across a row for a voice's profile, down a column for who speaks about a family.",
                numbers=[f"Family with the widest spread across voices: {S.fam_name[spread.index[-1]]} ({Z[spread.index[-1]].min():.0f}% to {Z[spread.index[-1]].max():.0f}%).",
                         f"Family with the narrowest spread: {S.fam_name[spread.index[0]]} ({Z[spread.index[0]].min():.0f}% to {Z[spread.index[0]].max():.0f}%).",
                         f"Highest cell: {Z.stack().idxmax()[0]}, {S.fam_name[Z.stack().idxmax()[1]]} ({Z.stack().max():.0f}%).",
                         f"Voices shown: {len(rows)}; sources: {sum(n for _, n, _ in rows):,}."])


def fig04(S, out, min_n=15, top=3, min_k=5):
    D, pn = S.docs, S.sets["plus_normative"]
    rows = voice_rows(S, min_n)
    diffs, picks = {}, {}
    for v, n, s in rows:
        m = pn & (D.voice == v)
        k = S.B.loc[m].sum()
        d = 100 * (shares(S.B, m) - shares(S.B, pn & ~(D.voice == v)))
        diffs[v] = d
        cand = d[(k >= min_k) & (d > 0)].sort_values(ascending=False)
        picks[v] = list(cand.index[:top])
    cols = by_family(S, set(sum(picks.values(), [])))
    Z = pd.DataFrame([diffs[v][cols] for v, _, _ in rows], index=[voice_label(*r) for r in rows]).clip(-50, 50)
    fig, ax = plt.subplots(figsize=(W, 0.3 * len(rows) + 3.6))
    im = heatmap(ax, Z, DIV, -50, 50, annotate=False)
    ax.set_xticklabels([S.name[c] for c in cols], rotation=90, fontsize=7); ax.set_yticklabels(Z.index)
    for r, (v, _, _) in enumerate(rows):  # outline the voice's own picks with a dot
        for c in picks[v]: ax.plot(cols.index(c), r, "o", ms=2.5, color="white" if Z.iloc[r, cols.index(c)] > 25 else INK)
    named = family_brackets(ax, S, cols, 1.01, min_chars_per_col=2.6)
    colorbar(fig, im, ax, "Difference from all other voices (percentage points, clipped at ±50)", shrink=0.5, pad=0.02, aspect=35, location="top")
    save(fig, out, "fig04_voice_distinctive_principles")
    best = max(((v, c, diffs[v][c]) for v in picks for c in picks[v]), key=lambda t: t[2])
    return dict(caption=f"For each voice in figure 3, its {top} most distinctive principles: the largest positive differences between the "
                f"share of the voice's normative sources stating the principle and the share among all other normative sources in the "
                f"main corpus plus supplementary documents (n={pn.sum():,}), among principles stated by at least {min_k} of the voice's "
                f"sources. Columns are the union of these picks ({len(cols)} principles), ordered by family (vertical rules separate "
                f"families{'; family names above the columns' if named else '; the family names do not fit above such narrow groups'}). Cell = difference in percentage points, blue above the "
                f"rest, red below, clipped at ±50; dots mark each voice's own picks. Asterisk as in figure 3.",
                numbers=[f"Most distinctive pairing: {display(best[0])} on {S.name[best[1]]} ({sg(best[2])} points).",
                         f"Principles shown: {len(cols)}, from {len(set(S.family[c] for c in cols))} families.",
                         f"Voices whose picks are all from one family: {', '.join(display(v) for v in picks if len(set(S.family[c] for c in picks[v])) == 1) or 'none'}."])


def fig05(S, out, layer, k=20, min_thin=8):
    T = read_table(os.path.join(RESULTS, layer, "voice_adds", "carried.csv"), "fig05")
    if T is None: return None
    T = T[T.sources_thin >= min_thin].sort_values("ratio", ascending=False).head(k).sort_values("thin_share", ascending=False)
    D = S.docs
    n_thin = int((S.sets["plus_normative"] & D.voice.isin(THIN)).sum()); n_est = int((S.sets["normative"] & D.voice.isin(ESTABLISHMENT)).sum())
    fig, ax = plt.subplots(figsize=(W, 0.27 * len(T) + 1.3))
    dumbbell(ax, [wrap(S.name[p], 46) for p in T.principle], 100 * T.thin_share.values, 100 * T.est_share.values,
             f"Thin voices (n={n_thin:,})", f"Establishment (n={n_est:,})")
    xmax = 100 * T.thin_share.max() * 1.12
    ax.set_xlim(-0.06 * xmax, xmax); ax.set_xlabel("Share of normative sources stating the principle (%)")
    y = np.arange(len(T))[::-1]
    for yy, s in zip(y, T.share_of_sources_from_thin_voices): ax.text(1.03, yy, pct(s), transform=ax.get_yaxis_transform(), va="center", ha="left", fontsize=7)
    ax.text(1.03, len(T) - 0.3, "Of all sources\nstating it, from\nthin voices", transform=ax.get_yaxis_transform(), va="bottom", ha="left",
            fontsize=7, color=INK2)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    save(fig, out, "fig05_carried_by_thin_voices")
    t0 = T.sort_values("ratio", ascending=False).iloc[0]
    return dict(caption=f"The {len(T)} principles that thin voices (professional bodies, civil society, labor, faith, Indigenous and "
                f"multistakeholder bodies; main corpus plus supplementary documents, n={n_thin:,} normative sources) state most often relative to "
                f"the establishment (governments, regulators, intergovernmental bodies, standards bodies, industry and academia, n={n_est:,} "
                f"normative main-corpus sources), among principles stated by at least {min_thin} thin-voice sources, ranked by the ratio of the "
                f"two shares and sorted here by the thin-voice share. Blue: share of thin-voice sources; orange: share of establishment "
                f"sources. The column on the right gives the share of all sources stating the principle that are thin-voice sources. "
                f"Thin-voice shares describe a purposive collection, not a prevalence.",
                numbers=[f"Highest ratio: {S.name[t0.principle]}, {pct(t0.thin_share)} of thin-voice against {100 * t0.est_share:.1f}% of establishment sources ({t0.ratio:.0f} times).",
                         f"Principles where thin voices supply more than half of all sources stating it: {(T.share_of_sources_from_thin_voices > 0.5).sum()} of {len(T)}.",
                         f"Thin voices' share of all normative sources in the set: {n_thin / (S.sets['plus_normative'].sum()):.0%}."])


def fig06(S, out, min_n=30, top=2, min_k=5, max_cols=30):
    ph = S.sets["normative"] & S.sets["physical"]
    E = explode(S.docs[ph], "physical_ai_types")
    n = E.physical_ai_types.value_counts()
    kinds = [t for t in n.index if n[t] >= min_n and t != "other"]
    members = {t: S.docs.index.isin(E.key[E.physical_ai_types == t]) & ph for t in kinds}
    sh, picks = {}, []
    for t in kinds:
        m = members[t]; k = S.B.loc[m].sum(); sh[t] = 100 * shares(S.B, m)
        d = 100 * (shares(S.B, m) - shares(S.B, ph & ~m))
        picks.append(list(d[(k >= min_k) & (d > 0)].sort_values(ascending=False).index[:top]))
    cols = []
    for p in picks:
        for c in p:
            if c not in cols and len(cols) < max_cols: cols.append(c)
    cols = by_family(S, cols)
    Z = pd.DataFrame([sh[t][cols] for t in kinds], index=[group_label(t, n[t]) for t in kinds])
    fig, ax = plt.subplots(figsize=(W, 0.3 * len(kinds) + 3.6))
    im = heatmap(ax, Z, SEQ, 0, max(50, np.ceil(Z.values.max() / 10) * 10), fontsize=7)
    ax.set_xticklabels([S.name[c] for c in cols], rotation=90, fontsize=7); ax.set_yticklabels(Z.index)
    named = family_brackets(ax, S, cols, 1.01, min_chars_per_col=3.0)
    colorbar(fig, im, ax, "Share of the kind's physical-AI normative sources (%)", shrink=0.5, pad=0.02, aspect=35, location="top")
    save(fig, out, "fig06_machines_by_principle")
    Zs = Z.stack()
    return dict(caption=f"Rows: kinds of physical AI named by at least {min_n} normative physical-AI main-corpus sources (a source can name "
                f"several kinds; the residual 'other' is dropped), n in parentheses. Columns: for each kind its {top} most distinctive "
                f"principles (largest positive difference from all other physical-AI normative sources, n={ph.sum():,}, among principles "
                f"stated by at least {min_k} of the kind's sources), union of {len(cols)}, ordered by family (vertical rules separate families{'' if named else '; the family names do not fit above such narrow groups'}). Cell = share of the kind's "
                f"sources stating the principle, in percent.",
                numbers=[f"Kinds shown: {len(kinds)}; physical-AI normative sources: {ph.sum():,}.",
                         f"Highest cell: {Zs.idxmax()[0]}, {S.name[cols[list(Z.columns).index(Zs.idxmax()[1])]]} ({Zs.max():.0f}%).",
                         f"Principles shown: {len(cols)} from {len(set(S.family[c] for c in cols))} families."])


def fig07(S, F, out, min_n=30):
    nm, D = S.sets["normative"], S.docs
    reg = D.wb_region.where(nm & (D.wb_region.astype(str).str.len() > 0))
    n = reg.value_counts(); groups = [g for g in n.index if n[g] >= min_n]
    inreg = reg.notna()
    Z = pd.DataFrame([100 * (shares(F, reg == g) - shares(F, inreg & (reg != g))) for g in groups], index=[f"{g} ({n[g]:,})" for g in groups])
    lim = max(10, np.ceil(np.abs(Z.values).max() / 5) * 5)
    fig, ax = plt.subplots(figsize=(W, 0.32 * len(groups) + 2.6))
    im = heatmap(ax, Z, DIV, -lim, lim, fmt="{:+.0f}")
    ax.xaxis.tick_top(); ax.set_xticklabels([wrap(S.fam_name[f], 30) for f in Z.columns], rotation=90, fontsize=7.5)
    ax.set_yticklabels([wrap(i, 34) for i in Z.index])
    colorbar(fig, im, ax, "Difference from all other regions (percentage points)", shrink=0.5, pad=0.03, aspect=35)
    save(fig, out, "fig07_regions_by_family")
    Zs = Z.stack()
    return dict(caption=f"For each World Bank region (and the international and European Union bodies, coded as their own groups) with at "
                f"least {min_n} normative main-corpus sources, n in parentheses: the share expressing each family minus the share among all "
                f"other normative sources with a region (n={inreg.sum():,}), in percentage points; blue above the rest, red below, "
                f"symmetric scale. Sources without a region ({(nm & ~inreg).sum():,}) are left out.",
                numbers=[f"Largest positive difference: {Zs.idxmax()[0]}, {S.fam_name[Zs.idxmax()[1]]} ({sg(Zs.max())} points).",
                         f"Largest negative difference: {Zs.idxmin()[0]}, {S.fam_name[Zs.idxmin()[1]]} ({sg(Zs.min())} points).",
                         f"Cells at least 10 points from the rest: {(Zs.abs() >= 10).sum()} of {len(Zs)}."])


SHORT_PERIOD = {"to 2016": "to 2016", "2017 to 2019": "2017-19", "2020 to 2022": "2020-22", "2023 to 2024": "2023-24", "2025 to 2026": "2025-26"}


def fig08(S, out, layer, min_n=30):
    T = read_table(os.path.join(RESULTS, layer, "time", "period_families.csv"), "fig08")
    if T is None: return None
    T = T[T.period.isin(PERIOD_ORDER) & (T.n >= min_n) & T.share.notna()].copy()
    T["x"] = T.period.map(PERIOD_ORDER.index)
    fams = list(S.fam_name)
    fig, axes = plt.subplots(4, 4, figsize=(W, 8.0), sharex=True, sharey=True)
    for ax, f in zip(axes.flat, fams):
        for sub, col in (("physical", BLUE), ("general", ORANGE)):
            d = T[(T.subset == sub) & (T.family == f)].sort_values("x")
            ax.plot(d.x, 100 * d.share, "-o", color=col, lw=1.6, ms=4.5, mec="white", mew=0.7)
        ax.set_title(wrap(S.fam_name[f], 26), fontsize=8, color=INK, loc="left")
        ax.set_ylim(0, 100); ax.set_yticks([0, 50, 100]); ax.grid(axis="y"); ax.tick_params(labelsize=7)
    ax.set_xlim(-0.4, len(PERIOD_ORDER) - 0.6)
    for ax in axes[-1]: ax.set_xticks(range(len(PERIOD_ORDER)), [SHORT_PERIOD[p] for p in PERIOD_ORDER], rotation=45, ha="right", fontsize=7)
    for r in range(4): axes[r, 0].set_ylabel("Share (%)")
    from matplotlib.lines import Line2D
    n = T.groupby(["subset", "period"]).n.first()
    lab = {sub: f"{name} (n={int(n[sub].sum()):,} dated sources)" for sub, name in (("physical", "Physical AI"), ("general", "General AI")) if sub in n}
    fig.legend([Line2D([], [], color=BLUE, marker="o", lw=1.6), Line2D([], [], color=ORANGE, marker="o", lw=1.6)],
               [lab.get("physical", "Physical AI"), lab.get("general", "General AI")], loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(h_pad=1.0, w_pad=0.8, rect=(0, 0, 1, 0.965))
    save(fig, out, "fig08_time_families")
    P = T[T.subset == "physical"].pivot(index="family", columns="x", values="share") * 100
    first, last = P.columns.min(), P.columns.max()
    ch = (P[last] - P[first]).dropna().sort_values()
    per_n = {sub: ", ".join(f"{p} {int(n[sub][p]):,}" for p in PERIOD_ORDER if p in n[sub].index and n[sub][p] >= min_n) for sub in ("physical", "general") if sub in n}
    return dict(caption=f"Share of normative main-corpus sources expressing at least one principle of each family, by period of publication, "
                f"physical-AI sources (blue) against general-AI sources (orange); one panel per family in codebook order, common y-axis from 0 to 100%. "
                f"Points resting on fewer than {min_n} sources are left out; undated sources are not shown. Sources per period: physical AI "
                f"{per_n.get('physical', '')}; general AI {per_n.get('general', '')}.",
                numbers=[f"Largest rise among physical-AI sources, {PERIOD_ORDER[first]} to {PERIOD_ORDER[last]}: {S.fam_name[ch.index[-1]]} "
                         f"({P.loc[ch.index[-1], first]:.0f}% to {P.loc[ch.index[-1], last]:.0f}%, {sg(ch.iloc[-1])} points).",
                         f"Largest fall among physical-AI sources: {S.fam_name[ch.index[0]]} ({P.loc[ch.index[0], first]:.0f}% to "
                         f"{P.loc[ch.index[0], last]:.0f}%, {sg(ch.iloc[0])} points).",
                         f"Families rising among physical-AI sources between the two periods: {(ch > 0).sum()} of {len(ch)}."])


def fig08b(S, out, layer, k=6, min_period=30):
    ph = S.sets["normative"] & S.sets["physical"]; per = S.docs.period
    path = os.path.join(RESULTS, layer, "time", "trends.csv")
    T = read_table(path, "fig08b ranking (computing it here instead)") if os.path.exists(path) else None
    periods = [p for p in PERIOD_ORDER if (ph & (per == p)).sum() >= min_period]
    share = pd.DataFrame({p: 100 * shares(S.B, ph & (per == p)) for p in periods})
    star = set()
    if T is not None and {"subset", "or_per_year", "p", "q", "k"} <= set(T.columns):
        t = T[T.subset.str.startswith("physical") & (T.p < 0.05) & (T.k >= 30) & (T.get("status", "ok") == "ok")]
        up = list(t[t.or_per_year > 1].sort_values("or_per_year", ascending=False).principle[:k])
        dn = list(t[t.or_per_year < 1].sort_values("or_per_year").principle[:k])
        star = set(t[t.q < 0.05].principle)
        how = (f"the odds ratio per year from the time analysis (physical-AI normative sources, at least 30 sources stating the principle, "
               f"p < 0.05: the {k} largest and the {k} smallest odds ratios); an asterisk after the title marks a trend that also has q < 0.05 "
               f"(Benjamini-Hochberg)")
    else:
        big = [p for p in PERIOD_ORDER if (ph & (per == p)).sum() >= 50]
        ch = share[big[-1]] - share[big[0]]
        up, dn = list(ch.sort_values(ascending=False).index[:k]), list(ch.sort_values().index[:k])
        how = f"the change in share between {big[0]} and {big[-1]}"
    sel = [(p, VIOLET) for p in up] + [(p, YELLOW) for p in dn]
    nc = 4; nr = max(1, int(np.ceil(len(sel) / nc)))
    fig, axes = plt.subplots(nr, nc, figsize=(W, 1.75 * nr + 0.5), sharex=True, squeeze=False)
    x = np.arange(len(periods))
    for ax, (p, col) in zip(axes.flat, sel):
        ax.plot(x, share.loc[p].values, "-o", color=col, lw=1.8, ms=5, mec="white", mew=0.8)
        ax.set_ylim(0, max(5, share.loc[p].max() * 1.2)); ax.grid(axis="y")
        ax.set_title(wrap(S.name[p] + ("*" if p in star else ""), 24), fontsize=8, color=INK)
        ax.tick_params(labelsize=7)
    for ax in axes.flat[len(sel):]: ax.set_visible(False)
    for ax in axes[-1]: ax.set_xticks(x, [SHORT_PERIOD[p] for p in periods], rotation=45, ha="right", fontsize=7)
    for r in range(nr): axes[r, 0].set_ylabel("Share (%)")
    from matplotlib.lines import Line2D
    fig.legend([Line2D([], [], color=VIOLET, marker="o", lw=1.8), Line2D([], [], color=YELLOW, marker="o", lw=1.8)],
               ["Rising", "Falling"], loc="upper right", ncol=2, bbox_to_anchor=(1, 1.0))
    fig.tight_layout(h_pad=1.2, w_pad=1.4, rect=(0, 0, 1, 0.95))
    save(fig, out, "fig08b_time_principles")
    npp = {p: int((ph & (per == p)).sum()) for p in periods}
    return dict(caption=f"Share of physical-AI normative main-corpus sources stating each principle, by period of publication, for the "
                f"{len(up)} principle{'s' if len(up) != 1 else ''} with the largest rise (violet) and the {len(dn)} with the largest fall (yellow) in this corpus "
                f"(up to {k} each), ranked by {how}. "
                f"Periods with fewer than {min_period} sources are left out; undated sources ({(ph & ~per.isin(PERIOD_ORDER)).sum():,}) are not shown. "
                f"Each panel has its own y-axis starting at zero. Sources per period: " + ", ".join(f"{p} {v:,}" for p, v in npp.items()) + ".",
                numbers=[f"Steepest rise: {S.name[up[0]]}, {share.loc[up[0]].iloc[0]:.0f}% in {periods[0]} to {share.loc[up[0]].iloc[-1]:.0f}% in {periods[-1]}." if up else "No principle rises notably.",
                         f"Steepest fall: {S.name[dn[0]]}, {share.loc[dn[0]].iloc[0]:.0f}% to {share.loc[dn[0]].iloc[-1]:.0f}%." if dn else "No principle falls notably.",
                         f"Panels whose trend also has q < 0.05: {len(star & set(up + dn))} of {len(up + dn)}."])


def accumulation(B, reps=30, seed=1):
    """Mean number of principles found after drawing x sources at random, over reps random orders."""
    X = B.values.astype(bool); n = len(X)
    xs = np.unique(np.round(np.logspace(0, np.log10(n), 60)).astype(int))
    rng = np.random.default_rng(seed); curves = []
    for _ in range(reps):
        pos = rng.permutation(n)
        first = np.where(X, pos[:, None], n).min(axis=0)
        curves.append([(first < x).sum() for x in xs])
    return xs, np.mean(curves, axis=0)


def fig09(S, out, layer):
    R = read_table(os.path.join(RESULTS, layer, "30_richness_by_group.csv"), "fig09 left panel")
    if R is not None and not {"hill1_rare20", "hill1_rare20_lo", "hill1_rare20_hi"} <= set(R.columns):
        print("  fig09 left panel: hill1_rare20 columns missing"); R = None
    fig, axes = plt.subplots(1, 2 if R is not None else 1, figsize=(W, 3.8), squeeze=False, gridspec_kw=dict(wspace=0.55))
    nums = []
    if R is not None:
        ax = axes[0, 0]
        V = R[(R.grouping == "voice") & R.hill1_rare20.notna() & ~R.group.isin(NOT_VOICES)].sort_values("hill1_rare20")
        y = np.arange(len(V))
        ax.hlines(y, V.hill1_rare20_lo, V.hill1_rare20_hi, color=BLUE, lw=1.5, alpha=0.45)
        ax.plot(V.hill1_rare20, y, "o", ms=5.5, color=BLUE, mec="white", mew=0.8)
        ax.set_yticks(y, [f"{display(g)} ({int(n):,})" for g, n in zip(V.group, V.n_normative)])
        value_grid(ax, "x"); ax.set_xlabel("Effective number of principles\n(Hill number of order 1, rarefied to 20 sources)")
        ax.set_title("Diversity by voice", fontsize=10)
        nums += [f"Most diverse voice at 20 sources: {display(V.group.iloc[-1])} ({V.hill1_rare20.iloc[-1]:.0f} effective principles); least: {display(V.group.iloc[0])} ({V.hill1_rare20.iloc[0]:.0f})."]
        vset = V.set.iloc[0] if "set" in V else "main corpus plus supplementary documents"
    ax = axes[0, -1]
    nm = S.sets["normative"]; groups = [("All", nm, INK2), ("Physical AI", nm & S.sets["physical"], BLUE),
                                        ("General AI", nm & S.sets["general"], ORANGE)]
    for lab, m, col in groups:
        xs, ys = accumulation(S.B.loc[m])
        ax.plot(xs, ys, color=col, lw=1.8, label=f"{lab} (n={m.sum():,})")
        if lab != groups[0][0]: nums.append(f"{lab}: {ys[np.searchsorted(xs, min(100, xs[-1]))]:.0f} principles found in the first 100 sources drawn, {ys[-1]:.0f} in all {m.sum():,}.")
    ax.set_xscale("log"); ax.set_ylim(0, len(S.ids) + 5); ax.grid(axis="y")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlabel("Sources drawn at random (log scale)"); ax.set_ylabel("Principles found")
    ax.set_title("Accumulation of principles", fontsize=10); ax.legend(loc="lower right", fontsize=7)
    save(fig, out, "fig09_diversity")
    cap = (f"Left: effective number of principles (Hill number of order 1, the exponential of the Shannon entropy of the principle mentions) "
           f"expected in a random draw of 20 normative sources of each voice ({vset}), with its 95% range; n in parentheses "
           f"(news media and other are not shown). " if R is not None else
           "The diversity-by-voice panel was skipped because the richness table was not available for this layer. ")
    cap += (f"Right: number of distinct principles (of {len(S.ids)}) found as normative main-corpus sources are drawn in random order, mean of 30 "
            f"random orders, for all sources and for physical-AI and general-AI sources separately; x on a log scale.")
    return dict(caption=cap, numbers=nums)


def repel(ax, texts, iters=200):
    """Push overlapping annotation labels apart vertically (in points) until no two bounding boxes overlap."""
    fig = ax.figure; r = fig.canvas.get_renderer()
    for _ in range(iters):
        moved = False
        bbs = [matplotlib.text.Text.get_window_extent(t, r).expanded(1.06, 1.2) for t in texts]
        for i in range(len(texts)):
            for j in range(i + 1, len(texts)):
                if bbs[i].overlaps(bbs[j]):
                    a, b = (i, j) if bbs[i].y0 >= bbs[j].y0 else (j, i)
                    for t, s in ((texts[a], 2), (texts[b], -2)):
                        x, y = t.get_position(); t.set_position((x, y + s))
                    moved = True
        if not moved: break


def fig10(S, out, layer, max_labels=14):
    T = read_table(os.path.join(RESULTS, layer, "32_operationalisation_table.csv"), "fig10")
    if T is None: return None
    if "scope" in T: T = T[T.scope.astype(str).str.startswith("all")]
    T = T[T.principle.isin(S.ids) & (T.get("role", "value") == "value") & ~T.principle.map(S.family).isin(["F15", "F16"])].copy()
    nm = S.sets["normative"]
    T["x"] = 100 * shares(S.B, nm, list(T.principle)).values; T["y"] = 100 * T.mech_backing
    T = T[(T.x > 0) & T.y.notna()]
    T["phys"] = T.principle.map(S.scope).eq("physical_ai_specific")
    fig, ax = plt.subplots(figsize=(W, 4.8))
    for flag, col, lab in ((False, ORANGE, "General or both"), (True, BLUE, "Physical-AI-specific")):
        d = T[T.phys == flag]; ax.scatter(d.x, d.y, s=26, color=col, edgecolor="white", linewidth=0.6, label=f"{lab} ({len(d)} values)", zorder=3)
    ax.set_xscale("log"); ax.grid(axis="both")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_xlabel(f"Share of normative main-corpus sources stating the value (%, log scale), n={nm.sum():,}")
    ax.set_ylabel("Share of those sources that also\nstate at least one mechanism (%)")
    lx = np.log10(T.x); z = ((lx - lx.mean()) / lx.std()) ** 2 + ((T.y - T.y.mean()) / T.y.std()) ** 2
    pick = []
    for idx in list(T.x.nlargest(3).index) + list(T.x.nsmallest(3).index) + list(T.y.nlargest(3).index) + list(T.y.nsmallest(3).index) + list(z.sort_values(ascending=False).index):
        if idx not in pick: pick.append(idx)
        if len(pick) >= max_labels: break
    xmid = np.median(lx)
    texts = []
    for idx in pick:
        r = T.loc[idx]; lr = np.log10(r.x); near = lx[(T.y - r.y).abs() < 5]
        crowd_r, crowd_l = ((near > lr) & (near < lr + 0.9)).sum(), ((near < lr) & (near > lr - 0.9)).sum()
        right = lr <= xmid + 0.6 and (crowd_r <= crowd_l or lr < lx.min() + 0.5)        # label on the emptier side
        texts.append(ax.annotate(wrap(S.name[r.principle], 28), (r.x, r.y), xytext=(6 if right else -6, 0), textcoords="offset points",
                                 ha="left" if right else "right", va="center", fontsize=7, color=INK,
                                 bbox=dict(fc="white", ec="none", alpha=0.85, pad=0.4),
                                 arrowprops=dict(arrowstyle="-", color=AXIS, lw=0.6, shrinkA=0, shrinkB=2)))
    fig.canvas.draw(); repel(ax, texts)
    ax.legend(loc="lower right")
    save(fig, out, "fig10_words_and_force")
    rho = T[["x", "y"]].corr(method="spearman").iloc[0, 1]
    return dict(caption=f"One dot per value principle (families 15 and 16, mechanisms and regulatory approaches, excluded; {len(T)} values). "
                f"x: share of normative main-corpus sources stating the value (log scale); y: share of the sources stating it that also state "
                f"at least one mechanism (from the operationalisation analysis, all main sources). Blue: principles specific to physical AI; "
                f"orange: general principles. Labeled: the most and least frequent and the most and least backed values.",
                numbers=[f"Spearman correlation between how often a value is stated and how often it is backed: {rho:.2f}.",
                         f"Median backing: physical-specific {T[T.phys].y.median():.0f}%, other {T[~T.phys].y.median():.0f}%.",
                         f"Most backed value: {S.name[T.loc[T.y.idxmax(), 'principle']]} ({T.y.max():.0f}%); least: {S.name[T.loc[T.y.idxmin(), 'principle']]} ({T.y.min():.0f}%)."])


def tension_table(S, layer, path_jsonl):
    """Family pairs with counts by resolution: the pre-computed table if it holds counts, else built from the classified tensions."""
    T = read_table(os.path.join(RESULTS, layer, "34_tensions_gaps", "tension_family_pairs.csv"), "fig11 table")
    cols = ["x_prevails", "y_prevails", "balanced", "left_open"]
    if T is not None and "n_tensions" in T and pd.to_numeric(T.n_tensions, errors="coerce").fillna(0).sum() > 0:
        return T, "the pre-computed tension table", set(cols) <= set(T.columns)
    if not os.path.exists(path_jsonl):
        print("  skipped fig11: no usable tension counts"); return None, None, False
    print("  fig11: no pre-computed tension counts for this layer; counting the classified tensions here")
    with open(path_jsonl) as fh: J = pd.DataFrame([json.loads(l) for l in fh if l.strip()])
    J = J[J.key.isin(S.docs.index[S.sets["main"]]) & (J.kind == "value_conflict") & J.side_a.isin(S.ids) & J.side_b.isin(S.ids)]
    fa, fb = J.side_a.map(S.family), J.side_b.map(S.family)
    J = J.assign(x=np.where(fa <= fb, fa, fb), y=np.where(fa <= fb, fb, fa),
                 xwin=((J.resolution == "first_prevails") & (fa <= fb)) | ((J.resolution == "second_prevails") & (fa > fb)),
                 ywin=((J.resolution == "second_prevails") & (fa <= fb)) | ((J.resolution == "first_prevails") & (fa > fb)))
    g = J.groupby(["x", "y"])
    T = pd.DataFrame({"n_sources": g.key.nunique(), "n_tensions": g.size(), "x_prevails": g.xwin.sum(), "y_prevails": g.ywin.sum(),
                      "balanced": g.resolution.apply(lambda s: (s == "balanced_or_conditional").sum()),
                      "left_open": g.resolution.apply(lambda s: (s == "left_open").sum())}).reset_index()
    return T, "the classified tensions, counted here because no pre-computed tension counts were available for this layer", True


def fig11(S, out, layer, path_jsonl, k=12):
    T, src, split = tension_table(S, layer, path_jsonl)
    if T is None: return None
    for c in ("n_sources", "n_tensions", "x_prevails", "y_prevails", "balanced", "left_open"):
        if c in T: T[c] = pd.to_numeric(T[c], errors="coerce").fillna(0)
    within = T[T.x == T.y].n_tensions.sum()
    T = T[T.x != T.y].sort_values(["n_tensions", "n_sources"], ascending=False).head(k)
    fig, ax = plt.subplots(figsize=(W, 0.42 * len(T) + 1.2))
    y = np.arange(len(T))[::-1]
    segs = [("x_prevails", "First-named family prevails", BLUE), ("y_prevails", "Second-named family prevails", ORANGE),
            ("balanced", "Balanced or conditional", AQUA), ("left_open", "Left open", YELLOW)] if split else [("n_tensions", "Tensions", BLUE)]
    left = np.zeros(len(T))
    for c, lab, col in segs:
        ax.barh(y, T[c].values, left=left, height=0.62, color=col, edgecolor="white", linewidth=1, label=lab); left += T[c].values
    for yy, v, nt in zip(y, left, T.n_tensions): ax.text(v + left.max() * 0.01, yy, f"{nt:,.0f}", va="center", fontsize=7)
    ax.set_yticks(y, [wrap(f"{S.fam_name[a]} vs {S.fam_name[b]}", 52) for a, b in zip(T.x, T.y)], fontsize=7)
    value_grid(ax, "x"); ax.set_xlim(0, left.max() * 1.08); ax.set_xlabel("Tensions named by main-corpus sources")
    if split: ax.legend(loc="lower right")
    save(fig, out, "fig11_tensions")
    t0 = T.iloc[0]
    res = T[["x_prevails", "y_prevails", "balanced", "left_open"]].sum() / T.n_tensions.sum() if split else None
    return dict(caption=f"The {len(T)} pairs of different families most often named as being in tension by main-corpus sources (value conflicts "
                f"whose two sides map to principles of the codebook; source: {src}). Bar length: number of tensions; segments: how the "
                f"source settles the tension (the first-named family is the one listed first in the label, in codebook order). "
                f"The number at the bar end is the total of tensions; where the source table blanks counts below 5, a segment is missing "
                f"and the bar falls short of that total. Tensions within a single family ({within:,.0f}) are not shown.",
                numbers=[f"Most frequent pair: {S.fam_name[t0.x]} vs {S.fam_name[t0.y]} ({t0.n_tensions:,.0f} tensions in {t0.n_sources:,.0f} sources)."]
                + ([f"Across the pairs shown, {res.balanced:.0%} of tensions are balanced or conditional, {res.left_open:.0%} left open, "
                    f"{res.x_prevails + res.y_prevails:.0%} settled for one side."] if split else []))


def box(ax, x, y, w, h, text, fc="#eef5fe", ec=None, fs=7.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.08", fc=fc, ec="none"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK, linespacing=1.3)


def arrow(ax, a, b):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=8, color=INK2, lw=1, shrinkA=0, shrinkB=0))


def fig12(out, a):
    steps = [f"Corpus\n{a.sources:,}\nsources", f"First reading:\nopen extraction,\n{a.statements:,}\nstatements",
             f"Clustering and\nconsolidation:\n{a.principles} principles\nin {a.families} families",
             "Second reading:\nevery source\ncoded against\nevery\nprinciple", "Document-by-\nprinciple\nmatrix",
             "Comparisons\nby voice,\nregion,\nmachine,\nsector, time"]
    w, h, gap, y0 = 1.95, 1.6, 0.2, 2.2
    xs = [k * (w + gap) for k in range(len(steps))]
    fig, ax = plt.subplots(figsize=(W, 2.9)); ax.set_xlim(-0.05, xs[-1] + w + 0.05); ax.set_ylim(0.45, 5.25); ax.axis("off")
    for k, (x, s) in enumerate(zip(xs, steps)):
        box(ax, x, y0, w, h, s, fs=7)
        if k: arrow(ax, (xs[k - 1] + w + 0.03, y0 + h / 2), (x - 0.03, y0 + h / 2))
    box(ax, xs[1] - 0.45, 4.15, w + 0.9, 1.05, f"Supplement:\n{a.supplement:,} thin-voice documents\n({a.supplement_new:,} new to the corpus)", fc="#fff1e8", fs=7.5)
    arrow(ax, (xs[1] + w / 2, 4.13), (xs[1] + w / 2, y0 + h + 0.03))
    checks = ["Second and third model\non samples", "Repeat coding", "Quote check"]
    ax.text(0, 1.55, "Reliability checks", fontsize=8, color=INK2, va="bottom")
    cw = (xs[-1] + w - 2 * gap) / 3
    for k, c in enumerate(checks): box(ax, k * (cw + gap), 0.55, cw, 0.9, c, fc="#f3f3f3", fs=7.5)
    save(fig, out, "fig12_pipeline")
    return dict(caption=f"Study design. {a.sources:,} sources were collected; a first reading extracted the principles each source puts "
                f"forward in its own terms ({a.statements:,} statements), including {a.supplement:,} supplementary documents from thin voices ({a.supplement_new:,} of them new to the corpus); "
                f"the statements were clustered and consolidated into a codebook of {a.principles} principles in {a.families} families; a second "
                f"reading coded every source against every principle (absent, present, emphasized), giving the document-by-principle matrix "
                f"compared across voices, regions, machines, sectors and time. Reliability was checked with a second and third model on "
                f"samples, repeat coding, and a check that quotes occur in the source text.",
                numbers=[f"Sources: {a.sources:,}; statements: {a.statements:,}; principles: {a.principles} in {a.families} families."])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed", choices=["closed", "open"])
    ap.add_argument("--tables", default="/home/user/work/tables")
    ap.add_argument("--out", default=os.path.join(STUDY, "paper", "figures"))
    ap.add_argument("--tensions", default="/home/user/work/coded/tensions.jsonl", help="classified tensions, used only if the tension table has no counts")
    ap.add_argument("--sources", type=int, default=9577); ap.add_argument("--statements", type=int, default=41225)
    ap.add_argument("--principles", type=int, default=128); ap.add_argument("--families", type=int, default=16)
    ap.add_argument("--supplement", type=int, default=265, help="thin-voice supplementary documents shown in the design figure")
    ap.add_argument("--supplement-new", type=int, default=252, help="of these, documents new to the corpus")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S = load(a.tables, a.layer); F = family_matrix(S)
    print(f"{a.layer} layer: {S.sets['main'].sum():,} main sources, {S.sets['normative'].sum():,} normative")
    figs = [("fig01_families_physical_vs_general", lambda: fig01(S, F, a.out)), ("fig02_principles_physical_vs_general", lambda: fig02(S, a.out)),
            ("fig03_voice_by_family", lambda: fig03(S, F, a.out)), ("fig04_voice_distinctive_principles", lambda: fig04(S, a.out)),
            ("fig05_carried_by_thin_voices", lambda: fig05(S, a.out, a.layer)), ("fig06_machines_by_principle", lambda: fig06(S, a.out)),
            ("fig07_regions_by_family", lambda: fig07(S, F, a.out)), ("fig08_time_families", lambda: fig08(S, a.out, a.layer)),
            ("fig08b_time_principles", lambda: fig08b(S, a.out, a.layer)),
            ("fig09_diversity", lambda: fig09(S, a.out, a.layer)), ("fig10_words_and_force", lambda: fig10(S, a.out, a.layer)),
            ("fig11_tensions", lambda: fig11(S, a.out, a.layer, a.tensions)), ("fig12_pipeline", lambda: fig12(a.out, a))]
    L = [f"# Main figures ({a.layer} layer)", "",
         f"Main corpus: {S.sets['main'].sum():,} sources, {S.sets['normative'].sum():,} normative (expressing at least one principle); "
         f"main corpus plus supplementary documents: {S.sets['plus_normative'].sum():,} normative. Shares are among normative sources. "
         f"No group with fewer than 15 sources is shown (heatmap rows need at least 15 or 30 sources, as stated), so no cell rests on fewer than 5 sources.", ""]
    for name, f in figs:
        r = f()
        L += [f"## {name}", ""]
        if r is None: L += ["Not drawn: its input table is missing for this layer.", ""]; continue
        L += [r["caption"], "", "Key numbers:", ""] + [f"- {x}" for x in r["numbers"]] + [""]
    with open(os.path.join(a.out, "figures.md"), "w") as fh: fh.write("\n".join(L))
    print(f"wrote {os.path.join(a.out, 'figures.md')}")


if __name__ == "__main__":
    main()
