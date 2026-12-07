"""fig_coverage_by_voice: coverage of each group's expressions by the pooled top-10/20/30 lists.
All numbers copied from experimental_log.md, Part D, section B (coverage table)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.transforms import blended_transform_factory

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "xtick.major.size": 2.5})

PHYS, GEN, SUPP, NEUT = "#D55E00", "#0072B2", "#009E73", "#4D4D4D"

# (label, sources, top10, top20, top30, own_top10_in_pooled_top20, rank_corr, colour, supplement_flag)
AGG = [
    ("All normative main", "5,279", 26.7, 45.4, 58.2, "10 of 10", "1.00", NEUT, False),
    ("Physical AI", "2,018", 20.5, 37.3, 48.0, "9 of 10", "0.85", PHYS, False),
    ("General AI", "3,261", 30.5, 50.5, 64.5, "10 of 10", "0.92", GEN, False),
]
VOICES = [
    ("Government", "2,499", 26.9, 45.7, 58.8, "10 of 10", "0.98", NEUT, False),
    ("Regulator", "483", 26.7, 48.5, 59.6, "9 of 10", "0.85", NEUT, False),
    ("Intergovernmental", "727", 25.3, 43.9, 58.3, "10 of 10", "0.94", NEUT, False),
    ("Standards body", "29", 27.4, 52.7, 62.4, "10 of 10", "0.78", NEUT, False),
    ("Industry", "136", 31.1, 54.9, 68.0, "9 of 10", "0.91", NEUT, False),
    ("Academia", "1,152", 26.8, 43.9, 54.7, "9 of 10", "0.84", NEUT, False),
    ("Think tank", "87", 26.2, 43.3, 56.7, "10 of 10", "0.92", NEUT, False),
    ("Professional body", "24", 26.3, 43.8, 53.5, "10 of 10", "0.75", SUPP, True),
    ("Civil society", "117", 19.3, 36.6, 46.1, "8 of 10", "0.67", SUPP, True),
    ("Labor", "81", 17.8, 32.3, 38.6, "4 of 10", "0.50", SUPP, True),
    ("Faith", "43", 22.3, 35.0, 41.4, "5 of 10", "0.36", SUPP, True),
    ("Indigenous", "19", 20.1, 38.2, 46.4, "4 of 10", "0.61", SUPP, True),
    ("Multistakeholder", "40", 23.2, 40.8, 55.1, "10 of 10", "0.90", NEUT, False),
    ("News media", "48", 31.3, 50.4, 62.8, "8 of 10", "0.79", NEUT, False),
    ("Other", "44", 29.6, 49.2, 60.6, "10 of 10", "0.81", NEUT, False),
]
# sort voices by pooled top-20 coverage, highest first (stable sort keeps table order on ties)
VOICES = sorted(VOICES, key=lambda r: -r[3])

GAP = 0.6
rows, ys = [], []
y = 0.0
for r in AGG:
    rows.append(r); ys.append(y); y += 1
sep_y = y - 1 + (1 + GAP) / 2
y += GAP
for r in VOICES:
    rows.append(r); ys.append(y); y += 1
ymax = y - 1

W, H = 5.5, 3.2
fig = plt.figure(figsize=(W, H))
AX_L, AX_R = 1.50 / W, 4.02 / W
ax = fig.add_axes([AX_L, 0.15, AX_R - AX_L, 0.66])
X0, X1 = 15, 70
ax.set_xlim(X0, X1)
ax.set_ylim(ymax + 0.6, -0.6)

AXW = AX_R - AX_L
def ax_x(fig_x_in):  # figure inches -> axes fraction
    return (fig_x_in / W - AX_L) / AXW
BAND_L, BAND_R = ax_x(0.05), ax_x(5.40)
COL1, COL2 = ax_x(4.42), ax_x(5.08)

for r, yy in zip(rows, ys):
    lab, n, t10, t20, t30, own, rho, col, sup = r
    if sup:
        ax.axhspan(yy - 0.5, yy + 0.5, xmin=BAND_L, xmax=BAND_R, color=SUPP, alpha=0.13,
                   lw=0, clip_on=False, zorder=0)
    ax.plot([t10, t30], [yy, yy], color=col, lw=2.2, alpha=0.45, solid_capstyle="butt", zorder=2)
    ax.plot([t10, t10], [yy - 0.22, yy + 0.22], color=col, lw=0.8, zorder=2)
    ax.plot([t30, t30], [yy - 0.22, yy + 0.22], color=col, lw=0.8, zorder=2)
    ax.plot(t20, yy, "o", ms=4.2, color=col, mec=col, zorder=3)

ax.axhline(sep_y, xmin=BAND_L, xmax=BAND_R, color="#999999", lw=0.5, clip_on=False)

lt = blended_transform_factory(ax.transAxes, ax.transData)
DARK = "#222222"
for r, yy in zip(rows, ys):
    lab, n, t10, t20, t30, own, rho, col, sup = r
    name = f"{lab}{'*' if sup else ''} ({n})"
    tcol = col if col != NEUT else DARK
    ax.text(-0.02, yy, name, transform=lt, ha="right", va="center", fontsize=8, color=tcol)
    ax.text(COL1, yy, own, transform=lt, ha="center", va="center", fontsize=8, color=tcol)
    ax.text(COL2, yy, rho, transform=lt, ha="center", va="center", fontsize=8, color=tcol)

# column headers
HY = -0.8
ax.text(COL1, HY, "own\ntop 10 in\npooled\ntop 20", transform=lt, ha="center", va="bottom",
        fontsize=8, color=DARK, linespacing=1.05)
ax.text(COL2, HY, "rank\ncorr.\nwith\npooled", transform=lt, ha="center", va="bottom",
        fontsize=8, color=DARK, linespacing=1.05)
ax.text(-0.02, HY, "Group (normative\nsources)", transform=lt, ha="right", va="bottom",
        fontsize=8, color=DARK, linespacing=1.05)

# key above the panel
ky = HY - 0.55
ax.plot(17.5, ky, "o", ms=4.2, color=NEUT, clip_on=False)
ax.text(19.0, ky, "pooled top 20", ha="left", va="center", fontsize=8, color=DARK)
ax.plot([39.0, 45.0], [ky, ky], color=NEUT, lw=2.2, alpha=0.45, clip_on=False, solid_capstyle="butt")
for xx in (39.0, 45.0):
    ax.plot([xx, xx], [ky - 0.22, ky + 0.22], color=NEUT, lw=0.8, clip_on=False)
ax.text(46.2, ky, "top 10 to top 30", ha="left", va="center", fontsize=8, color=DARK)

ax.set_xticks([20, 30, 40, 50, 60, 70])
ax.set_xticklabels(["20%", "30%", "40%", "50%", "60%", "70%"])
ax.tick_params(axis="x", labelsize=8, colors=DARK, pad=1.5)
ax.set_yticks([])
ax.set_xlabel("Share of the group's expressions on principles in the pooled list", fontsize=8,
              color=DARK, labelpad=2)
ax.grid(axis="x", color="#E5E5E5", lw=0.5, zorder=0)
ax.set_axisbelow(True)
for s_ in ("top", "right", "left"):
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999")

fig.text(0.08 / W, 0.0, "* Mostly from the purposive supplement: documents collected on purpose, "
         "not a sample.", ha="left", va="bottom", fontsize=8, color=SUPP)

fig.savefig(os.environ["PO_OUT"], dpi=300, bbox_inches="tight", pad_inches=0.03, facecolor="white")
