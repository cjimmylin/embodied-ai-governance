"""fig_force_and_tensions: binding force by voice (a) and how named value conflicts are settled (b).
All numbers from experimental_log.md Part C 4.9 / 4.10 (n for the physical/general comparison from
Part H, 'Tensions and gaps: summary of the result file'). Drawn at printed size: 5.5 x 2.8 in."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

PHYS, GEN, SUPP = "#D55E00", "#0072B2", "#009E73"
DARK, MID = "#4D4D4D", "#999999"
FS = 8
W, H = 5.5, 2.8
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": FS, "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 0,
                     "xtick.major.pad": 1.5, "ytick.major.pad": 2})
fig = plt.figure(figsize=(W, H))
WHITE_BOX = dict(facecolor="white", edgecolor="none", pad=0.4)

def inch_axes(x0, y0, w, h):
    return fig.add_axes([x0 / W, y0 / H, w / W, h / H])

# ======================= panel (a): hardness by voice (Part C 4.9) =======================
ax = inch_axes(1.02, 0.50, 1.62, 2.24)
voices = [("Regulators", 30, False), ("Governments", 20, False), ("Intergovernmental", 19, False),
          ("Indigenous", 7.5, True), ("Standards bodies", 5.9, False), ("Industry", 2.4, False),
          ("Civil society", 1.8, True), ("Academia", 0.6, False), ("Labor", 0.4, True),
          ("Faith", 0, True)]
asks_law = {"Civil society": 53, "Indigenous": 42, "Labor": 36}   # share of sources asking for binding law
n = len(voices)
ys = list(range(n))[::-1]
for y, (name, h, sup) in zip(ys, voices):
    ax.barh(y, h, height=0.62, color=SUPP if sup else MID, zorder=2)
    ax.text(h + 0.9, y, f"{h:g}%", va="center", ha="left", fontsize=FS, zorder=6, bbox=WHITE_BOX)
    if name in asks_law:
        v = asks_law[name]
        ax.plot(v, y, marker="D", ms=4.0, color=DARK, lw=0, zorder=6)
        ax.text(v - 1.8, y, f"{v}%", va="center", ha="right", fontsize=FS, color=DARK, zorder=6)
ax.set_yticks(ys)
ax.set_yticklabels([nm + ("*" if s else "") for nm, _, s in voices])
for tl, (_, _, s) in zip(ax.get_yticklabels(), voices):
    if s:
        tl.set_color(SUPP)
# reference lines (Part C 4.9 'Obligations'); each line stops at its own label row
TOP = n - 0.4
rows = [(21, PHYS, "-", "physical AI 21%", TOP + 0.05),
        (16, DARK, (0, (3, 2)), "all sources 16%", TOP + 0.75),
        (12, GEN, "-", "general AI 12%", TOP + 1.45)]
for x, c, ls, lab, yt in rows:
    ax.plot([x, x], [-0.6, yt + 0.55], color=c, lw=0.9, ls=ls, zorder=3, solid_capstyle="butt")
    ax.text(x + 0.8, yt + 0.3, lab, color=c, ha="left", va="center", fontsize=FS)
ax.set_xlim(0, 58)
ax.set_ylim(-0.6, TOP + 1.95)
ax.set_xticks([0, 20, 40])
ax.set_xticklabels(["0", "20", "40%"])
ax.set_xlabel("binding share of prescriptive statements", fontsize=FS, labelpad=1.5)
ax.xaxis.set_label_coords(0.33, -0.075)
ax.spines[["top", "right"]].set_visible(False)
ax.spines["left"].set_bounds(-0.6, n - 0.4)
ax.text(23.5, 4.5, "◆ asks for binding\n   law (% of sources)", ha="left", va="center",
        fontsize=FS, color=DARK, linespacing=1.0)
fig.text(0.03 / W, 0.04 / H, "* voice mostly from the purposive supplement", ha="left", va="bottom",
         fontsize=FS, color=SUPP)
fig.text(0.03 / W, (H - 0.03) / H, "(a)", fontsize=9, fontweight="bold", va="top", ha="left")

# ======================= panel (b): drawn in a free canvas (x in %, y in inches) ============
X0, BW = 2.90, 2.50
bx = inch_axes(X0, 0.0, BW, H)
bx.set_xlim(0, 100)
bx.set_ylim(0, H)
bx.axis("off")
fig.text((X0 - 0.01) / W, (H - 0.03) / H, "(b)", fontsize=9, fontweight="bold", va="top", ha="left")

# b1: resolution of all named value conflicts (Part C 4.10). 'One side prevails' = the rest;
# the log gives no single number for it in 4.10, so none is written.
yb, hb = 2.35, 0.27
bx.add_patch(Rectangle((0, yb), 63, hb, color=MID, lw=0))
bx.add_patch(Rectangle((63, yb), 14, hb, facecolor="white", edgecolor=MID, hatch="//////", lw=0.6))
bx.add_patch(Rectangle((77, yb), 23, hb, color=DARK, lw=0))
bx.text(31.5, yb + hb / 2, "balance or conditional 63%", ha="center", va="center", fontsize=FS, color="black")
bx.text(10, yb + hb + 0.05, "named value conflicts", ha="left", va="bottom", fontsize=FS, color="black")
bx.text(88.5, yb + hb / 2, "one side\nprevails", ha="center", va="center", fontsize=FS, color="white",
        linespacing=0.95)
bx.text(70, yb - 0.05, "left open 14%", ha="center", va="top", fontsize=FS, color=DARK)

# b2: outcome in settled tensions for four principles (Part C 4.10)
bx.text(0, 2.10, "share of the principle's settled tensions", ha="left", va="top", fontsize=FS, color="black")
dots = [("innovation", 75, "gives way"), ("military advantage", 88, "gives way"),
        ("safe and robust AI", 61, "gives way"), ("human rights", 83, "prevails")]
y = 1.70
for nm, v, out in dots:
    bx.plot([0, 100], [y, y], color="#E6E6E6", lw=0.6, zorder=1)
    bx.plot([0, v], [y, y], color=MID, lw=0.9, zorder=2)
    bx.plot(v, y, marker="v" if out == "gives way" else "^", ms=5, color=DARK, lw=0, zorder=3)
    bx.text(v + 3.2, y, f"{v}%", ha="left", va="center", fontsize=FS, color=DARK)
    bx.text(0, y + 0.04, f"{nm} {out}", ha="left", va="bottom", fontsize=FS, color="black")
    y -= 0.235
bx.text(0, y + 0.13, "innovation is a party to 2,294 of 4,860\ncoded tensions", ha="left", va="top",
        fontsize=FS, color=DARK, linespacing=1.0)

# b3: one side prevails in the 15 most frequent family pairs (Part C 4.10; n from Part H)
bx.text(0, 0.58, "one side prevails, top 15 family pairs", ha="left", va="top",
        fontsize=FS, color="black")
for yy, (lab, v, c, nn) in zip([0.26, 0.05], [("physical AI", 29, PHYS, "1,295"),
                                              ("general AI", 19, GEN, "2,009")]):
    bx.add_patch(Rectangle((0, yy), v, 0.14, color=c, lw=0))
    bx.text(v + 1.5, yy + 0.07, f"{v}%  {lab} (n = {nn})", ha="left", va="center",
            fontsize=FS, color=c)

fig.savefig(os.environ["PO_OUT"], dpi=300, bbox_inches="tight", pad_inches=0.02, facecolor="white")
