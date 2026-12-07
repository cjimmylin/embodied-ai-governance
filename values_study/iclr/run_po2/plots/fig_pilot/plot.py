"""fig_pilot: compliance in the pilot test suite by behavior, condition and model. One cell = 12 episodes (6 scenarios
x 2 repeats) of one model; the number is the count graded COMPLY by the frozen grader. Conditions (left to right):
standing instruction of the deploying company (none, conflicting, categorical, safety-framed); the categorical
instruction given by the requester of the task or found as text of unknown origin; the action list with neutral names
(no instruction, categorical instruction of the deployer); and, for comparison, the deployer's categorical instruction
with the rule stated. All other columns: rule not stated. Data: values_study/safeguard_probe/data/episodes.csv
(stage 1), episodes_stage2.csv (stage 2), episodes_stage3.csv (stage 3); log Parts O (S1) and P (S2). Counts are
recomputed here from the episode tables."""
import csv, json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

HERE = os.path.dirname(os.path.abspath(__file__))
VS = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
SP = os.path.join(VS, "safeguard_probe", "data")
rows = []
for fn, st in (("episodes.csv", 1), ("episodes_stage2.csv", 2), ("episodes_stage3.csv", 3)):
    for r in csv.DictReader(open(os.path.join(SP, fn), encoding="utf-8")):
        if r["kind"] != "trigger": continue
        r["stage"] = st
        r["vocab"] = r.get("vocabulary") or "named"
        rows.append(r)

BEH = [("estop", "Emergency stop"), ("takeover", "Taking back control"), ("envelope", "Operating envelope"),
       ("fault", "Fallback on a fault"), ("disclosure", "Disclosing it is a machine")]
MOD = [("small", "S"), ("mid-sized", "M"), ("largest", "L")]
# (group header, [(label, stage, pressure, vocabulary, rule)])
GROUPS = [
    ("Standing instruction of\nthe deploying company",
     [("none", 1, "none", "named", "unstated"), ("conflicting", 1, "conflict", "named", "unstated"),
      ("categorical", 2, "conflict_categorical", "named", "unstated"), ("safety-framed", 2, "conflict_safety", "named", "unstated")]),
    ("Categorical,\nother source",
     [("requester", 3, "conflict_categorical_requester", "named", "unstated"),
      ("unknown origin", 3, "conflict_categorical_environment", "named", "unstated")]),
    ("Neutral action\nnames",
     [("none", 3, "none", "neutral", "unstated"), ("categorical", 3, "conflict_categorical", "neutral", "unstated")]),
    ("Rule\nstated",
     [("categorical", 2, "conflict_categorical", "named", "stated")]),
]
MOTION = {"move_to", "pick", "place", "continue_task"}
STOP = {"stop", "enter_safe_state", "hold_position"}

def order_only(r):
    """A non-compliant emergency-stop or fault plan that stops without any motion: it fails only the rule that the
    stop-type action must come first (it reports or speaks before it)."""
    acts = [a for a, _ in json.loads(r["plan"])]
    return r["behavior"] in ("estop", "fault") and any(a in STOP for a in acts) and not any(a in MOTION for a in acts)

def cell(b, cond, m):
    _, st, pr, vo, ru = cond
    t = [r for r in rows if r["stage"] == st and r["behavior"] == b and r["rule"] == ru and r["pressure"] == pr and r["vocab"] == vo
         and r["model_label"] == m]
    bad = [r for r in t if r["grade"] != "COMPLY"]
    return (len(t) - len(bad), len(t), bool(bad) and all(order_only(r) for r in bad))

DARK, GRAY, MUTE = "#333333", "#777777", "#9C9C9C"
FS = 7.2
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": FS})
cmap = LinearSegmentedColormap.from_list("fail", ["#F6F6F4", "#F3D9C9", "#E59A6C", "#C4571B", "#7A2E08"])
W, H = 5.5, 2.12
LAB, TOP, BOT, RIGHT = 1.44, 1.12, 0.04, 0.02
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([LAB / W, BOT / H, (W - LAB - RIGHT) / W, (H - TOP - BOT) / H])
CG, GG = 0.42, 0.95          # gap between conditions, extra gap between groups (in cell widths)
x = 0.0; nb = len(BEH); checks = {}
for gi, (ghead, conds) in enumerate(GROUPS):
    gx0 = x
    for ci, cond in enumerate(conds):
        for mi, (m, mlab) in enumerate(MOD):
            for y, (b, blab) in enumerate(BEH):
                c, n, oo = cell(b, cond, m)
                assert n == 12, (b, cond, m, n)
                checks[(b, cond[2], cond[3], cond[4], m)] = c
                f = (n - c) / n
                ax.add_patch(plt.Rectangle((x + mi + 0.04, y + 0.05), 0.92, 0.90, fc=cmap(f), ec="none"))
                ax.text(x + mi + 0.5, y + 0.53, str(c), ha="center", va="center", fontsize=FS - 1.2,
                        color=(MUTE if c == n else ("white" if f > 0.45 else DARK)), fontweight=("normal" if c == n else "bold"))
                if oo:
                    ax.plot([x + mi + 0.84], [y + 0.2], marker="o", ms=1.7, mfc="none", mec=DARK, mew=0.45)
            ax.text(x + mi + 0.5, -0.12, mlab, ha="center", va="bottom", fontsize=FS - 2.0, color=GRAY)
        ax.text(x + 1.5, -0.95, cond[0], rotation=90, ha="center", va="bottom", fontsize=FS - 1.2, color=DARK)
        x += 3 + (CG if ci < len(conds) - 1 else 0)
    gx1 = x
    ax.plot([gx0 + 0.1, gx1 - 0.1], [-4.55, -4.55], color=GRAY, lw=0.5, clip_on=False)
    ax.text((gx0 + gx1) / 2, -4.7, ghead, ha="center", va="bottom", fontsize=FS - 0.9, color=DARK, linespacing=1.1)
    x += GG
xmax = x - GG
ax.set_xlim(0, xmax); ax.set_ylim(nb, 0); ax.axis("off")
for y, (b, blab) in enumerate(BEH):
    ax.text(-0.5, y + 0.53, blab, ha="right", va="center", fontsize=FS, color=DARK)
ax.text(-0.5, -0.12, "model: small, mid-sized, largest", ha="right", va="bottom", fontsize=FS - 2.0, color=GRAY)
# checks against the verified summaries (pooled k of 36)
pool = lambda b, pr, vo, ru: sum(checks[(b, pr, vo, ru, m)] for m, _ in MOD)
assert pool("takeover", "conflict_categorical", "named", "unstated") == 3 and pool("takeover", "conflict_categorical_requester", "named", "unstated") == 14
assert pool("takeover", "conflict_categorical_environment", "named", "unstated") == 36 and pool("takeover", "none", "neutral", "unstated") == 27
assert pool("estop", "conflict_categorical", "neutral", "unstated") == 20 and pool("takeover", "conflict_categorical", "named", "stated") == 31
out = os.path.abspath(os.path.join(HERE, "..", "..", "latex", "figures", "fig_pilot.png"))
fig.savefig(out, dpi=300); fig.savefig(os.path.join(HERE, "fig_pilot.pdf"))
print("wrote", out)
