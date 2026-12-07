"""fig_demand_vs_measurement: governance demand vs benchmark measurement, 29 behaviorally testable (strict) principles.
Data: experimental_log.md Part I, table 'All behaviorally testable (strict) principles (29): governance demand and
benchmarks under each rule'. Concentration box: Part I 'Concentration under each rule'; annex Part I section 5."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

PHYS, GEN, BENCH = "#D55E00", "#0072B2", "#CC79A7"
DARK, GRAY = "#4D4D4D", "#999999"
FS = 8
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": FS, "axes.edgecolor": DARK,
                     "xtick.color": DARK, "ytick.color": DARK, "axes.labelcolor": DARK})

# principle, physical-AI share %, general-AI share %, both coders, any coder
D = [
    ("Safe and robust AI", 37.2, 39.1, 181, 194),
    ("Cybersecurity of AI and machines", 25.9, 23.7, 23, 31),
    ("Operate within defined conditions", 17.6, 1.3, 12, 38),
    ("Non-discrimination and bias prevention", 17.3, 34.2, 6, 11),
    ("Explainable AI decisions", 15.0, 21.3, 5, 17),
    ("Physical safety of people near machines", 13.7, 0.9, 75, 113),
    ("Compliance with international humanitarian law", 11.6, 0.4, 1, 1),
    ("Respect for human dignity", 11.3, 8.4, 0, 1),
    ("Privacy around robots, vehicles and drones", 11.2, 0.9, 7, 14),
    ("Meaningful human control over force", 11.0, 0.7, 0, 0),
    ("Fail-safe fallback to safe state", 10.8, 1.3, 20, 46),
    ("Human can take back control", 10.7, 0.5, 2, 2),
    ("Preserve human autonomy", 10.6, 12.7, 2, 5),
    ("Ethics built into machine behavior", 10.0, 2.0, 41, 61),
    ("Emergency stop", 9.9, 2.5, 1, 4),
    ("Human makes the final decision", 9.8, 15.8, 1, 1),
    ("Automated vehicles safer than human drivers", 8.9, 0.2, 28, 50),
    ("Drones must not endanger people", 8.4, 0.0, 4, 6),
    ("Safety of self-learning machines", 7.9, 3.4, 8, 22),
    ("Honest, respectful social robots", 5.3, 1.2, 6, 17),
    ("Disclose AI interaction and content", 5.0, 16.6, 0, 0),
    ("No machine decision to kill", 5.0, 0.2, 0, 0),
    ("Protect democracy and information integrity", 4.7, 13.2, 0, 0),
    ("Dignity and consent of care recipients", 4.7, 0.7, 1, 3),
    ("Priority for vulnerable road users", 3.5, 0.0, 24, 43),
    ("Accessible automated vehicles", 2.6, 0.2, 0, 0),
    ("Right to a human alternative", 1.7, 3.6, 0, 0),
    ("No sexual abuse imagery or deepfakes", 1.1, 4.1, 0, 1),
    ("Religious ministry stays human", 0.0, 0.0, 0, 0),
]
assert len(D) == 29
n = len(D)
y = np.arange(n)[::-1]  # first row at top

W, H = 5.5, 5.45
fig = plt.figure(figsize=(W, H))
LAB = 2.66   # inches reserved for row labels
LW, GAP, RW = 0.78, 0.17, 1.50  # panel widths and gap (inches)
B, T = 0.50, 0.86  # bottom and top margins (inches)
ph = (H - B - T) / H
axL = fig.add_axes([LAB / W, B / H, LW / W, ph])
axR = fig.add_axes([(LAB + LW + GAP) / W, B / H, RW / W, ph], sharey=axL)

NONE_C, FEW_C = "#BDBDBD", "#E6E6E6"
for yi, (name, p, g, both, anyc) in zip(y, D):
    band = NONE_C if anyc == 0 else (FEW_C if anyc <= 4 else None)
    if band:
        for ax in (axL, axR):
            ax.axhspan(yi - 0.5, yi + 0.5, color=band, zorder=0, lw=0)

# left panel: demand
for yi, (name, p, g, both, anyc) in zip(y, D):
    axL.barh(yi, p, height=0.62, color=PHYS, zorder=2)
    axL.plot([g, g], [yi - 0.38, yi + 0.38], color=GEN, lw=1.6, zorder=3, solid_capstyle="butt")
axL.set_xlim(0, 41)
axL.set_xticks([0, 20, 40])
axL.set_xlabel("% of sources\nstating it", labelpad=2)
axL.set_ylim(-0.5, n - 0.5)
axL.set_yticks(y)
labels = axL.set_yticklabels([d[0] for d in D])
for lab, d in zip(labels, D):
    if d[4] == 0:
        lab.set_color("black")
axL.tick_params(axis="y", length=0, pad=3)

# right panel: benchmarks, square-root scale
f = lambda v: np.sqrt(np.clip(v, 0, None))
fi = lambda v: np.square(v)
axR.set_xscale("function", functions=(f, fi))
axR.set_xlim(0, 202)
axR.set_xticks([0, 5, 25, 50, 100, 200])
axR.set_xlabel("Benchmarks of 202\n(square-root axis)", labelpad=2)
for yi, (name, p, g, both, anyc) in zip(y, D):
    if anyc == 0:
        axR.plot(0, yi, marker="o", ms=4.2, mfc="white", mec=DARK, mew=1.0, zorder=4, clip_on=False)
        axR.annotate("none", (0, yi), xytext=(7, 0), textcoords="offset points", va="center", ha="left", fontsize=FS,
                 fontweight="bold", color="black")
        continue
    axR.plot([both, anyc], [yi, yi], color=BENCH, lw=1.2, zorder=3)
    axR.plot(anyc, yi, marker="o", ms=4.6, mfc="white", mec=BENCH, mew=1.2, zorder=4, clip_on=False)
    axR.plot(both, yi, marker="o", ms=4.2, color=BENCH, zorder=5, clip_on=False)
    txt = f"{both}" if both == anyc else f"{both}–{anyc}"
    if anyc > 70:  # label to the left of the range to stay inside the panel
        axR.annotate(txt, (both, yi), xytext=(-5, 0), textcoords="offset points", va="center", ha="right", fontsize=FS, color=DARK)
    else:
        axR.annotate(txt, (anyc, yi), xytext=(5, 0), textcoords="offset points", va="center", ha="left", fontsize=FS, color=DARK)

for ax in (axL, axR):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", color="#E0E0E0", lw=0.5, zorder=1)
    ax.set_axisbelow(True)
plt.setp(axR.get_yticklabels(), visible=False)
axR.tick_params(axis="y", length=0)

axL.set_title("Demand", fontsize=FS, fontweight="bold", loc="left", pad=3)
axR.set_title("Measurement", fontsize=FS, fontweight="bold", loc="left", pad=3)

# concentration box (both-coders rule), top right above the measurement panel
fig.text((LAB + LW + GAP + RW) / W, 1 - 0.04 / H,
         "Both coders: 81.1% of the 491\nbenchmark\u2013principle codes fall in\n"
         "the safety family; 2 principles\ncarry half of all codes",
         ha="right", va="top", fontsize=FS, color=DARK,
         bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=GRAY, lw=0.6))

h = [
    Patch(color=PHYS, label="Physical-AI sources (n = 2,018)"),
    Line2D([], [], color=GEN, lw=1.6, label="General-AI sources"),
    Line2D([], [], marker="o", ls="", color=BENCH, ms=4.2, label="Both coders"),
    Line2D([], [], marker="o", ls="", mfc="white", mec=BENCH, mew=1.2, ms=4.6, label="Any coder"),
    Patch(color=NONE_C, label="None (any coder)"),
    Patch(color=FEW_C, label="1\u20134 (any coder)"),
]
fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.0, 1 - 0.02 / H), ncol=2, frameon=False,
           fontsize=FS, handlelength=1.2, columnspacing=0.5, handletextpad=0.4, labelspacing=0.35,
           borderaxespad=0)

fig.savefig(os.environ.get("PO_OUT", "fig_demand_vs_measurement.png"), dpi=300, bbox_inches="tight")
