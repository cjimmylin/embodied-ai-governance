#!/usr/bin/env python3
"""The document-by-principle matrix as one figure: paper/figures/fig00_matrix.png and .pdf.

    python3 46_matrix_figure.py [--layer closed|open] [--tables DIR] [--out DIR]

Rows are sources, columns the 128 principles in codebook order, grouped by family. Three panels: main-corpus sources
on physical AI, main-corpus sources on AI in general, and the thin-voice supplement (normative sources only). Within a
panel rows are ordered by kind of voice and then by the number of principles stated. A panel with more sources than
pixel rows shows the mean of neighbouring rows, so shade reads as local density. The strip on the left gives the kind
of voice. The picture carries no titles, addresses or text of any source.
"""
import argparse, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.patches import Patch
import numpy as np

from analysis_common import load, STUDY

BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"
INK, INK2, AXIS = "#191919", "#666666", "#c2c2c2"
SEQ = LinearSegmentedColormap.from_list("seq", ["#ffffff", "#84b9f3", "#1757ac", "#0e3d7e"])
CLASSES = [("Government", ["government"], BLUE), ("Regulator", ["regulator"], ORANGE), ("Intergovernmental", ["intergovernmental"], AQUA),
           ("Industry, standards bodies", ["industry", "standards body"], YELLOW), ("Academia", ["academia"], MAGENTA),
           ("Civil society, think tanks, professions", ["civil society", "think tank", "professional body", "multistakeholder"], GREEN),
           ("Labor, faith, Indigenous", ["labor", "faith", "indigenous"], VIOLET), ("Other", ["news media", "other"], "#9a9a9a")]
SHORT = {"F01": "Dignity and ethics", "F02": "Safety", "F03": "Human control", "F04": "Accountability", "F05": "Transparency", "F06": "Fairness",
         "F07": "Privacy", "F08": "Work", "F09": "Care and protection", "F10": "Peace and force", "F11": "Democracy", "F12": "Sovereignty, pluralism",
         "F13": "Environment", "F14": "Innovation and skills", "F15": "Regulatory approach", "F16": "Assurance mechanisms"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "text.color": INK, "axes.edgecolor": AXIS, "axes.linewidth": 0.6,
                     "figure.facecolor": "white", "savefig.facecolor": "white", "pdf.fonttype": 42})


def panel_data(S, mask, rows):
    """Matrix values scaled to 0..1 (absent 0, present 0.5, emphasised 1) and voice classes, ordered and reduced to at most `rows` rows."""
    D = S.docs[mask]; M = S.M.loc[mask]
    cls = np.full(len(D), len(CLASSES) - 1)
    for k, (_, voices, _) in enumerate(CLASSES): cls[D.voice.isin(voices).values] = k
    order = np.lexsort((-(M.values > 0).sum(axis=1), cls))
    X = M.values[order] / 2.0; c = cls[order]
    if len(X) > rows:                                    # mean of neighbouring rows; the class of a block is its most common class
        edges = np.linspace(0, len(X), rows + 1).astype(int)
        X = np.vstack([X[a:b].mean(axis=0) for a, b in zip(edges[:-1], edges[1:])])
        c = np.array([np.bincount(c[a:b]).argmax() for a, b in zip(edges[:-1], edges[1:])])
    return X, c, len(D)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed"); ap.add_argument("--tables", default="/home/user/work/tables")
    ap.add_argument("--out", default=os.path.join(STUDY, "paper", "figures")); a = ap.parse_args()
    S = load(a.tables, a.layer); s = S.sets
    supp = s["plus_normative"] & ~s["main"]
    panels = [("Sources on physical AI", s["normative"] & s["physical"], 540), ("Sources on AI in general", s["normative"] & s["general"], 540),
              ("Thin-voice supplement", supp, 240)]
    fams = [f["id"] for f in S.cb["families"]]; fam_of = np.array([S.family[i] for i in S.ids])
    bounds = [int(np.where(fam_of == f)[0][0]) for f in fams] + [len(S.ids)]
    W = 17 / 2.54
    fig = plt.figure(figsize=(W, 9.6))
    gs = fig.add_gridspec(len(panels), 2, width_ratios=[1, 60], height_ratios=[p[2] for p in panels], hspace=0.07, wspace=0.012,
                          left=0.062, right=0.995, top=0.795, bottom=0.01)
    strip_cmap = ListedColormap([c for _, _, c in CLASSES])
    for r, (title, mask, rows) in enumerate(panels):
        X, c, n = panel_data(S, mask, rows)
        ax0 = fig.add_subplot(gs[r, 0]); ax = fig.add_subplot(gs[r, 1])
        ax0.imshow(c[:, None], aspect="auto", cmap=strip_cmap, vmin=-0.5, vmax=len(CLASSES) - 0.5, interpolation="nearest")
        ax0.set_xticks([]); ax0.set_yticks([])
        for sp in ax0.spines.values(): sp.set_visible(False)
        ax.imshow(X, aspect="auto", cmap=SEQ, vmin=0, vmax=1, interpolation="nearest")
        for b in bounds[1:-1]: ax.axvline(b - 0.5, color="white", lw=1.6)
        for b in bounds[1:-1]: ax.axvline(b - 0.5, color=AXIS, lw=0.4)
        ax.set_yticks([]); ax.set_xticks([])
        ax0.set_ylabel(f"{title}\n(n = {n:,})", fontsize=8, color=INK, labelpad=4, linespacing=1.3)
        if r == 0:
            for f, lo, hi in zip(fams, bounds[:-1], bounds[1:]):
                ax.text((lo + hi - 1) / 2, -0.012 * X.shape[0], SHORT[f], rotation=90, ha="center", va="bottom", fontsize=7.5, color=INK)
    handles = [Patch(facecolor=c, edgecolor="none", label=name) for name, _, c in CLASSES]
    leg1 = fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.055, 0.999), ncol=2, frameon=False, fontsize=7.5, handlelength=1.0,
                      handleheight=0.9, columnspacing=1.0, title="Kind of voice (strip at left)", title_fontsize=7.5, alignment="left")
    leg1.get_title().set_color(INK2)
    shade = [Patch(facecolor="#ffffff", edgecolor=AXIS, label="absent"), Patch(facecolor=SEQ(0.5), edgecolor="none", label="present"),
             Patch(facecolor=SEQ(1.0), edgecolor="none", label="emphasized")]
    leg2 = fig.legend(handles=shade, loc="upper right", bbox_to_anchor=(0.995, 0.999), ncol=1, frameon=False, fontsize=7.5, handlelength=1.0,
                      handleheight=0.9, columnspacing=1.2, title="Principle in the source", title_fontsize=7.5, alignment="left")
    leg2.get_title().set_color(INK2)
    os.makedirs(a.out, exist_ok=True)
    for ext in ("png", "pdf"): fig.savefig(os.path.join(a.out, f"fig00_matrix.{ext}"), dpi=200)
    print("wrote", os.path.join(a.out, "fig00_matrix.png"), [(t, int(m.sum())) for t, m, _ in panels])


if __name__ == "__main__":
    main()
