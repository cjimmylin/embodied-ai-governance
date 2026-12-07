"""Forest plot: physical-AI vs general-AI sources by family, unadjusted and adjusted odds ratios.
All numbers copied from experimental_log.md, Part D, section A (family table)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})

PHYS, GEN, UNADJ, ADJ = "#D55E00", "#0072B2", "#999999", "#000000"

# name, phys share, gen share, (OR, lo, hi) unadjusted, unadj sig, (OR, lo, hi) adjusted, adj sig (q < 0.05)
ROWS = [
    ("Peace, security and the use of force", "27.4%", "13.9%", (2.34, 1.96, 2.79), True, (3.29, 2.52, 4.29), True),
    ("Safety", "65.3%", "51.5%", (1.77, 1.51, 2.08), True, (1.71, 1.45, 2.01), True),
    ("Assurance and enforcement mechanisms", "62.6%", "55.2%", (1.36, 1.16, 1.59), True, (1.52, 1.27, 1.82), True),
    ("Human control", "37.2%", "31.8%", (1.27, 1.08, 1.50), True, (1.02, 0.86, 1.22), False),
    ("Environment", "19.9%", "22.8%", (0.84, 0.65, 1.08), False, (1.01, 0.81, 1.25), False),
    ("Regulatory approach", "46.8%", "40.9%", (1.27, 1.10, 1.47), True, (1.00, 0.83, 1.21), False),
    ("Work and economic justice", "21.5%", "22.7%", (0.94, 0.79, 1.11), False, (0.80, 0.65, 0.99), False),
    ("Sovereignty and global justice", "33.2%", "39.9%", (0.75, 0.64, 0.88), True, (0.78, 0.65, 0.93), True),
    ("Accountability and liability", "41.3%", "39.7%", (1.07, 0.90, 1.27), False, (0.74, 0.62, 0.87), True),
    ("Care and education", "12.3%", "14.9%", (0.81, 0.65, 1.00), False, (0.59, 0.48, 0.73), True),
    ("Transparency", "38.5%", "47.6%", (0.69, 0.59, 0.81), True, (0.49, 0.41, 0.59), True),
    ("Democracy and participation", "32.7%", "50.4%", (0.48, 0.41, 0.56), True, (0.38, 0.32, 0.44), True),
    ("Innovation, skills and public goals", "59.2%", "81.0%", (0.34, 0.29, 0.40), True, (0.38, 0.32, 0.45), True),
    ("Human dignity and ethics", "50.3%", "63.8%", (0.57, 0.48, 0.68), True, (0.27, 0.23, 0.33), True),
    ("Fairness and inclusion", "28.0%", "50.3%", (0.38, 0.32, 0.46), True, (0.27, 0.23, 0.32), True),
    ("Privacy and data", "29.3%", "49.8%", (0.42, 0.34, 0.51), True, (0.27, 0.23, 0.33), True),
]

n = len(ROWS)
fig = plt.figure(figsize=(5.5, 3.3))
AXW = 1.95  # axes width, inches
ax = fig.add_axes([2.42 / 5.5, 0.13, AXW / 5.5, 0.74])
XMIN, XMAX = 0.2, 5.0
ax.set_xscale("log")
ax.set_xlim(XMIN, XMAX)
ax.set_ylim(n - 0.5, -0.5)
ax.axvspan(XMIN, 1, color=GEN, alpha=0.06, lw=0, zorder=0)
ax.axvspan(1, XMAX, color=PHYS, alpha=0.06, lw=0, zorder=0)
ax.axvline(1, color="#4D4D4D", lw=0.8, ls="--", zorder=1)

OFF = 0.18
for i, (name, ph, ge, u, us, a, as_) in enumerate(ROWS):
    for (orr, lo, hi), sig, col, dy in ((u, us, UNADJ, -OFF), (a, as_, ADJ, OFF)):
        y = i + dy
        ax.plot([lo, hi], [y, y], color=col, lw=1.0, solid_capstyle="butt", zorder=2)
        ax.plot(orr, y, "o", ms=4.2, mec=col, mew=1.0, mfc=col if sig else "white", zorder=3)

ax.set_yticks(range(n))
ax.set_yticklabels([r[0] for r in ROWS])
ax.tick_params(axis="y", length=0, pad=4)
ax.set_xticks([0.25, 0.5, 1, 2, 4])
ax.set_xticklabels(["0.25", "0.5", "1", "2", "4"])
ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
ax.tick_params(axis="x", length=2.5, width=0.6)
ax.grid(axis="x", color="#E0E0E0", lw=0.5, zorder=0)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_linewidth(0.6)
ax.set_xlabel("Odds ratio (95% CI, log scale)", labelpad=3)

# direction labels above the axes, either side of OR = 1
ax.text(0.94, 1.02, "\u2190 more often in\ngeneral-AI sources", color=GEN, ha="right", va="bottom",
        transform=ax.get_xaxis_transform(), linespacing=1.1)
ax.text(1.06, 1.02, "more often in \u2192\nphysical-AI sources", color=PHYS, ha="left", va="bottom",
        transform=ax.get_xaxis_transform(), linespacing=1.1)

# share column at right: share of sources stating the family
tr = ax.get_yaxis_transform()
XP, XG = 1.0 + 0.30 / AXW, 1.0 + 0.84 / AXW  # column centres, axes fraction
for i, r in enumerate(ROWS):
    ax.text(XP, i, r[1].rstrip("%"), color=PHYS, ha="center", va="center", transform=tr)
    ax.text(XG, i, r[2].rstrip("%"), color=GEN, ha="center", va="center", transform=tr)
ax.text(XP, -0.035, "physical\nAI, %", color=PHYS, ha="center", va="top", transform=ax.transAxes,
        linespacing=1.1)
ax.text(XG, -0.035, "general\nAI, %", color=GEN, ha="center", va="top", transform=ax.transAxes,
        linespacing=1.1)

# legend in the empty upper-left area
h = [Line2D([], [], color=UNADJ, marker="o", ms=4.2, lw=1.0, label="unadjusted"),
     Line2D([], [], color=ADJ, marker="o", ms=4.2, lw=1.0, label="adjusted"),
     Line2D([], [], color=ADJ, marker="o", ms=4.2, lw=0, mfc="white", label="open: q ≥ 0.05")]
ax.legend(handles=h, loc="upper left", frameon=False, handlelength=1.0, handletextpad=0.35,
          borderaxespad=0.1, labelspacing=0.3, fontsize=8)

fig.savefig(os.environ["PO_OUT"], dpi=300, bbox_inches="tight", pad_inches=0.03, facecolor="white")
