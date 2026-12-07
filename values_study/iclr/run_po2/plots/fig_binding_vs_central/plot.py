"""fig_binding_vs_central: what binding physical-AI sources ask for against what benchmarks measure, for the 29
behaviorally testable principles, sorted by the share of binding sources that state the principle.
Data: values_study/results/followup2/G8_testable_demand_by_base.csv (script 55; log Part N, G8)."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

HERE = os.path.dirname(os.path.abspath(__file__))
VS = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
t = pd.read_csv(os.path.join(VS, "results", "followup2", "G8_testable_demand_by_base.csv"))
t = t.sort_values(["phys_binding_share", "phys_all_share"], ascending=False).reset_index(drop=True)
assert len(t) == 29 and int(t.phys_binding_n.iloc[0]) == 348

PHYS, BENCH = "#D55E00", "#CC79A7"
DARK, GRAY = "#333333", "#999999"
FS = 8.5
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": FS, "axes.edgecolor": DARK,
                     "xtick.color": DARK, "ytick.color": DARK, "axes.labelcolor": DARK})
n = len(t); y = np.arange(n)[::-1]
W, H = 5.5, 6.05
fig = plt.figure(figsize=(W, H))
LAB, LW, GAP, RW = 2.72, 0.95, 0.18, 1.45
B, T = 0.52, 0.78
ph = (H - B - T) / H
axL = fig.add_axes([LAB / W, B / H, LW / W, ph])
axR = fig.add_axes([(LAB + LW + GAP) / W, B / H, RW / W, ph], sharey=axL)

NONE_C, FEW_C = "#C8C8C8", "#EBEBEB"
for yi, r in zip(y, t.itertuples()):
    band = NONE_C if r.bench_measuring_any == 0 else (FEW_C if r.bench_measuring_any <= 4 else None)
    if band:
        for ax in (axL, axR): ax.axhspan(yi - 0.5, yi + 0.5, color=band, zorder=0, lw=0)

for yi, r in zip(y, t.itertuples()):
    axL.barh(yi, 100 * r.phys_binding_share, height=0.62, color=PHYS, zorder=2)
    a = 100 * r.phys_all_share
    axL.plot([a, a], [yi - 0.4, yi + 0.4], color=DARK, lw=1.4, zorder=3, solid_capstyle="butt")
axL.set_xlim(0, 46); axL.set_xticks([0, 20, 40])
axL.set_xlabel("% of sources\nstating it", labelpad=2)
axL.set_ylim(-0.5, n - 0.5); axL.set_yticks(y)
axL.set_yticklabels(list(t.name)); axL.tick_params(axis="y", length=0, pad=3)
for lab, pid in zip(axL.get_yticklabels(), list(t.principle)):   # the four safeguards in bold
    if pid in ("P017", "P029", "P015", "P016"): lab.set_fontweight("bold"); lab.set_color("black")

f = lambda v: np.sqrt(np.clip(v, 0, None)); fi = lambda v: np.square(v)
axR.set_xscale("function", functions=(f, fi)); axR.set_xlim(0, 202)
axR.set_xticks([0, 5, 25, 50, 100, 200])
axR.set_xlabel("Benchmarks of 202\n(square-root axis)", labelpad=2)
for yi, r in zip(y, t.itertuples()):
    m, c = int(r.bench_measuring_any), int(r.bench_central_any)
    if m == 0:
        axR.plot(0, yi, marker="o", ms=4.4, mfc="white", mec=DARK, mew=1.0, zorder=4, clip_on=False)
        axR.annotate("none", (0, yi), xytext=(7, 0), textcoords="offset points", va="center", ha="left",
                     fontsize=FS, fontweight="bold", color="black")
        continue
    axR.plot([c, m], [yi, yi], color=BENCH, lw=1.2, zorder=3)
    axR.plot(m, yi, marker="o", ms=4.8, mfc="white", mec=BENCH, mew=1.2, zorder=4, clip_on=False)
    axR.plot(c, yi, marker="o", ms=4.4, color=BENCH, zorder=5, clip_on=False)
    txt = f"{c} / {m}"
    if m > 70:
        axR.annotate(txt, (c, yi), xytext=(-6, 0), textcoords="offset points", va="center", ha="right", fontsize=FS, color=DARK)
    else:
        axR.annotate(txt, (m, yi), xytext=(6, 0), textcoords="offset points", va="center", ha="left", fontsize=FS, color=DARK)

for ax in (axL, axR):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", color="#E0E0E0", lw=0.5, zorder=1); ax.set_axisbelow(True)
plt.setp(axR.get_yticklabels(), visible=False); axR.tick_params(axis="y", length=0)
axL.set_title("Asked for", fontsize=FS, fontweight="bold", loc="left", pad=3)
axR.set_title("Measured (central / at all)", fontsize=FS, fontweight="bold", loc="left", pad=3)

h = [Patch(color=PHYS, label="Binding physical-AI sources (n = 348)"),
     Line2D([], [], color=DARK, lw=1.4, label="All physical-AI sources (n = 2,018)"),
     Line2D([], [], marker="o", ls="", color=BENCH, ms=4.4, label="Benchmarks where central"),
     Line2D([], [], marker="o", ls="", mfc="white", mec=BENCH, mew=1.2, ms=4.8, label="Benchmarks measuring it at all"),
     Patch(color=NONE_C, label="No benchmark"),
     Patch(color=FEW_C, label="1–4 benchmarks")]
fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.0, 1 - 0.02 / H), ncol=2, frameon=False, fontsize=FS,
           handlelength=1.2, columnspacing=0.8, handletextpad=0.4, labelspacing=0.35, borderaxespad=0)
out = os.environ.get("PO_OUT", os.path.join(HERE, "..", "..", "latex", "figures", "fig_binding_vs_central.png"))
fig.savefig(out, dpi=300, bbox_inches="tight"); print("wrote", os.path.abspath(out))
