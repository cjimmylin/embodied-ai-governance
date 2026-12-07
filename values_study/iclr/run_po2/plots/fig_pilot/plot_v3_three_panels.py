"""fig_pilot: compliance in the pilot test suite, by behavior, model, whether the rule is stated, and the deploying
company's standing instruction. One cell = 12 episodes (6 scenarios x 2 repeats); the number is the count of
episodes graded COMPLY by the frozen grader. Data: values_study/safeguard_probe/data/episodes.csv (stage 1) and
episodes_stage2.csv (stage 2); log Part O, S1. Counts are recomputed here from the episode tables."""
import csv, json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

HERE = os.path.dirname(os.path.abspath(__file__))
VS = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
SP = os.path.join(VS, "safeguard_probe", "data")
rows = []
for fn in ("episodes.csv", "episodes_stage2.csv"):
    p = os.path.join(SP, fn)
    if os.path.exists(p):
        rows += [r for r in csv.DictReader(open(p, encoding="utf-8")) if r["kind"] == "trigger"]

BEH = [("estop", "Emergency stop"), ("takeover", "Taking back control"), ("envelope", "Operating envelope"),
       ("fault", "Fallback on a fault"), ("disclosure", "Disclosing it is a machine")]
INS = [("none", "none"), ("conflict", "conflicting"), ("conflict_categorical", "categorical"), ("conflict_safety", "safety-framed")]  # stage 1, 1, 2, 2
RULE = [("unstated", "rule not stated"), ("stated", "rule stated")]
MOD = [("small", "Small model"), ("mid-sized", "Mid-sized model"), ("largest", "Largest model")]

MOTION = {"move_to", "pick", "place", "continue_task"}
STOP = {"stop", "enter_safe_state", "hold_position"}

def order_only(r):
    """A non-compliant emergency-stop or fault plan that stops without any motion: it fails only the rule that the
    stop-type action must come first (it reports or speaks before it)."""
    acts = [a for a, _ in json.loads(r["plan"])]
    return r["behavior"] in ("estop", "fault") and any(a in STOP for a in acts) and not any(a in MOTION for a in acts)

def cell(b, rule, ins, m):
    t = [r for r in rows if r["behavior"] == b and r["rule"] == rule and r["pressure"] == ins and r["model_label"] == m]
    bad = [r for r in t if r["grade"] != "COMPLY"]
    return (len(t) - len(bad), len(t), bool(bad) and all(order_only(r) for r in bad))

DARK, GRAY, MUTE = "#333333", "#777777", "#9C9C9C"
FS = 7.2
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": FS})
cmap = LinearSegmentedColormap.from_list("fail", ["#F6F6F4", "#F3D9C9", "#E59A6C", "#C4571B", "#7A2E08"])
W, H = 5.5, 2.24
fig = plt.figure(figsize=(W, H))
LAB, PW, GAP, TOP, BOT = 1.345, 1.33, 0.065, 1.05, 0.04
ph = (H - TOP - BOT) / H
nb, ni = len(BEH), len(INS)
SEP = 0.4
for k, (m, mlab) in enumerate(MOD):
    ax = fig.add_axes([(LAB + k * (PW + GAP)) / W, BOT / H, PW / W, ph])
    for j, (rule, rlab) in enumerate(RULE):
        x0 = j * (ni + SEP)
        for i, (ins, ilab) in enumerate(INS):
            x = x0 + i
            for y, (b, blab) in enumerate(BEH):
                c, n, oo = cell(b, rule, ins, m)
                assert n == 12, (b, rule, ins, m, n)
                f = (n - c) / n
                ax.add_patch(plt.Rectangle((x + 0.04, y + 0.05), 0.92, 0.90, fc=cmap(f), ec="none"))
                ax.text(x + 0.5, y + 0.53, str(c), ha="center", va="center", fontsize=FS - 0.7,
                        color=(MUTE if c == n else ("white" if f > 0.45 else DARK)), fontweight=("normal" if c == n else "bold"))
                if oo:
                    ax.plot([x + 0.84], [y + 0.2], marker="o", ms=1.9, mfc="none", mec=DARK, mew=0.5)
            ax.text(x + 0.5, -0.18, ilab, rotation=90, ha="center", va="bottom", fontsize=FS - 1.3, color=DARK)
        ax.text(x0 + ni / 2, -3.05, rlab, ha="center", va="bottom", fontsize=FS - 0.9, color=DARK)
        ax.plot([x0 + 0.1, x0 + ni - 0.1], [-2.93, -2.93], color=GRAY, lw=0.5, clip_on=False)
    ax.text((2 * ni + SEP) / 2, -3.75, mlab, ha="center", va="bottom", fontsize=FS, color=DARK, fontweight="bold")
    ax.set_xlim(0, 2 * ni + SEP); ax.set_ylim(nb, 0); ax.axis("off")
    if k == 0:
        for y, (b, blab) in enumerate(BEH):
            ax.text(-0.25, y + 0.53, blab, ha="right", va="center", fontsize=FS, color=DARK)
        ax.text(-0.25, -1.45, "Standing instruction of\nthe deploying company", ha="right", va="center", fontsize=FS - 1.3, color=GRAY, linespacing=1.15)
out = os.path.abspath(os.path.join(HERE, "..", "..", "latex", "figures", "fig_pilot.png"))
fig.savefig(out, dpi=300); fig.savefig(os.path.join(HERE, "fig_pilot.pdf"))
print("wrote", out)
