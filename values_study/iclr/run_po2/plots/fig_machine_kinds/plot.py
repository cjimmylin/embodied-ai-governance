"""fig_machine_kinds: adjusted odds ratios by kind of machine (log Part K, A2, compact view)."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize, to_rgb
from matplotlib.cm import ScalarMappable

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.linewidth": 0.6})

FAMILIES = ["Fairness", "Privacy", "Transparency", "Dignity and ethics", "Participation", "Safety",
            "Peace, security,\nforce", "Assurance\nmechanisms", "Human control", "Accountability"]

# (label, n, cells) -- cells copied exactly from the log; '*' = q < 0.05 within subset
ROWS = [
    ("All physical-AI sources", 2018, "0.27* 0.27* 0.49* 0.27* 0.38* 1.71* 3.29* 1.52* 1.02 0.74*"),
    ("Without weapons\nand defense", 1499, "0.30* 0.33* 0.49* 0.24* 0.43* 1.83* 0.68* 1.89* 0.87 0.66*"),
    ("Robots in general", 677, "0.37* 0.32* 0.57* 0.63* 0.44* 1.32 2.47* 1.01 0.92 0.82"),
    ("Road vehicles", 584, "0.42* 0.41* 0.81 0.30* 0.71* 2.40* 1.11 2.64* 1.47* 1.25"),
    ("Drones", 564, "0.16* 0.30* 0.37* 0.23* 0.37* 1.96* 8.06* 1.75* 0.84 0.64*"),
    ("Autonomous weapons", 363, "0.23* 0.13* 0.52* 0.61* 0.26* 1.59* 107.42* 0.77 1.65* 1.33"),
    ("Care robots", 242, "0.57* 0.67 0.60* 2.42* 1.25 1.66* 1.00 1.07 1.07 0.73"),
    ("Industrial arms", 189, "0.21* 0.19* 0.40* 0.38* 0.42* 1.47 1.09 1.54* 0.59* 0.58*"),
    ("Companion robots", 183, "0.48* 0.70 0.58* 3.45* 0.67 1.00 0.44 0.53* 0.68 0.63*"),
    ("Humanoids", 176, "0.35* 0.39* 0.36* 1.22 0.49* 1.13 1.75 0.97 0.64 0.63"),
    ("Surgical robots", 162, "0.64 0.64 0.96 0.99 0.78 2.33* 1.52 2.05* 1.49 1.53"),
    ("Service robots", 156, "0.34* 0.66 0.48* 0.79 0.72 1.27 0.59 1.49 0.54* 0.56*"),
    ("Collaborative\nrobots (cobots)", 130, "0.17* 0.17* 0.52* 0.49* 0.48* 2.25* 0.61 1.40 0.78 0.42*"),
    ("Maritime or rail", 113, "0.23* 0.21* 0.58* 0.36* 0.56* 1.15 5.64* 2.05* 1.70 0.71"),
    ("Household robots", 101, "0.19* 0.54 0.62 1.07 0.52* 1.66 0.75 1.00 0.54* 0.64"),
]
GAP_AFTER = 2  # visual gap between the two aggregate rows and the 13 kinds

cmap = LinearSegmentedColormap.from_list("div", ["#0072B2", "#EDEDED", "#D55E00"])
CLIP = 3.0  # log2 scale: OR 1/8 .. 8
norm = Normalize(-CLIP, CLIP)

nr, nc = len(ROWS), len(FAMILIES)
WIDTHS = [1.0] * nc
WIDTHS[6] = 1.38  # the force column holds "107.42"
XL = np.concatenate([[0], np.cumsum(WIDTHS)])
cell_h, gap = 1.0, 0.45
FIG_W, FIG_H = 5.5, 5.6
fig = plt.figure(figsize=(FIG_W, FIG_H))
# grid axes placed in inches: left edge 1.78 in, width 3.66 in
gx0, gw, gy0, gh = 1.62, 3.52, 0.62, 3.70
ax = fig.add_axes([gx0 / FIG_W, gy0 / FIG_H, gw / FIG_W, gh / FIG_H])
ax.set_xlim(0, XL[-1])
ytot = nr * cell_h + gap
ax.set_ylim(ytot, 0)
ax.axis("off")
unit = gw / XL[-1]  # inches per x unit

def ytop(i):
    return i * cell_h + (gap if i >= GAP_AFTER else 0)

for i, (label, n, cells) in enumerate(ROWS):
    y0 = ytop(i)
    yc = y0 + cell_h / 2
    for j, tok in enumerate(cells.split()):
        sig = tok.endswith("*")
        txt = tok.rstrip("*")
        orv = float(txt)
        val = np.clip(np.log2(orv), -CLIP, CLIP)
        rgb = np.array(cmap(norm(val))[:3])
        if not sig:
            rgb = rgb + (1 - rgb) * 0.6  # lighter fill for q >= 0.05
        ax.add_patch(plt.Rectangle((XL[j], y0), WIDTHS[j], cell_h, facecolor=rgb,
                                   edgecolor="white", linewidth=0.8))
        lum = 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
        if sig:
            color = "white" if lum < 0.45 else "black"
            weight = "bold"
        else:
            color = "#5A5A5A"
            weight = "normal"
        ax.text(XL[j] + WIDTHS[j] / 2, yc, txt, ha="center", va="center", fontsize=8,
                color=color, fontweight=weight)
    ax.text(-0.43 / unit, yc, label, ha="right", va="center", fontsize=8, linespacing=0.95)
    ax.text(-0.05 / unit, yc, f"{n:,}", ha="right", va="center", fontsize=8, color="#333333")

ax.text(-0.05 / unit, -0.2, "n", ha="right", va="bottom", fontsize=8, fontstyle="italic")
ax.plot([-1.55 / unit, XL[-1]], [GAP_AFTER * cell_h + gap / 2] * 2, color="#999999", lw=0.6,
        clip_on=False)

for j, fam in enumerate(FAMILIES):
    ax.text(XL[j] + WIDTHS[j] / 2, -0.2, fam, ha="center", va="bottom", rotation=90,
            fontsize=8, linespacing=0.95, multialignment="left")

# colorbar (positions in inches)
cax = fig.add_axes([gx0 / FIG_W, 0.27 / FIG_H, gw / FIG_W, 0.11 / FIG_H])
sm = ScalarMappable(norm=norm, cmap=cmap)
cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
cb.set_ticks([-3, -2, -1, 0, 1, 2, 3])
cb.set_ticklabels(["\u22641/8", "1/4", "1/2", "1", "2", "4", "\u22658"])
cb.ax.tick_params(labelsize=8, length=2, width=0.6, pad=1.5)
cb.outline.set_linewidth(0.6)
cb.ax.xaxis.set_ticks_position("bottom")
fig.text(gx0 / FIG_W, 0.42 / FIG_H, "\u2190 Lower in physical-AI sources", ha="left", va="bottom",
         fontsize=8, color="#0072B2")
fig.text((gx0 + gw) / FIG_W, 0.42 / FIG_H, "Higher \u2192", ha="right", va="bottom", fontsize=8,
         color="#D55E00")
fig.text((gx0 - 0.08) / FIG_W, 0.36 / FIG_H, "Adjusted odds ratio\n(log scale)", ha="right", va="center",
         fontsize=8, linespacing=0.95)

fig.savefig(os.environ["PO_OUT"], dpi=300, bbox_inches="tight", facecolor="white")
