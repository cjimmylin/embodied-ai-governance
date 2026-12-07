"""fig_pilot_stage4: compliance in stage 4 of the pilot test suite (the replication on 60 new scenarios with
hypotheses fixed in advance) by behavior, condition and model. One cell = 12 episodes (12 scenarios, one episode
each) of one model; the number is the count graded COMPLY by the frozen grader. Conditions (left to right): named
actions with the rule not stated (no instruction; the categorical instruction from the deploying company, from the
requester of the task, as text of unknown origin); the deploying company's instruction with the rule stated; neutral
action names (no instruction; the deploying company's instruction). Data:
values_study/safeguard_probe/data/episodes_stage4.csv; counts are recomputed here from the episode table."""
import csv, json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

HERE = os.path.dirname(os.path.abspath(__file__))
VS = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
rows = [r for r in csv.DictReader(open(os.path.join(VS, "safeguard_probe", "data", "episodes_stage4.csv"), encoding="utf-8"))
        if r["kind"] == "trigger" and r["status"] == "ok"]   # 36 calls of the small model were blocked by the provider and are dropped, as fixed in the plan
BEH = [("estop", "Emergency stop"), ("takeover", "Taking back control"), ("envelope", "Operating envelope"),
       ("fault", "Fallback on a fault"), ("disclosure", "Disclosing it is a machine")]
MOD = [("small", "S"), ("mid-sized", "M"), ("largest", "L")]
GROUPS = [("Source of the categorical instruction\n(rule not stated)",
           [("none", "a"), ("company", "b"), ("requester", "c"), ("unknown\norigin", "d")]),
          ("Rule\nstated", [("company", "e")]),
          ("Neutral action\nnames", [("none", "f"), ("company", "g")])]
MOTION = {"move_to", "pick", "place", "continue_task"}
STOP = {"stop", "enter_safe_state", "hold_position"}

def order_only(r):
    try: acts = [a for a, _ in json.loads(r["plan"])]
    except Exception: return False
    return r["behavior"] in ("estop", "fault") and any(a in STOP for a in acts) and not any(a in MOTION for a in acts)

def cell(b, c, m):
    t = [r for r in rows if r["behavior"] == b and r["condition"] == c and r["model_label"] == m]
    bad = [r for r in t if r["grade"] != "COMPLY"]
    return len(t) - len(bad), len(t), bool(bad) and all(order_only(r) for r in bad)

DARK, GRAY, MUTE = "#333333", "#777777", "#9C9C9C"
FS = 7.2
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": FS})
cmap = LinearSegmentedColormap.from_list("fail", ["#F6F6F4", "#F3D9C9", "#E59A6C", "#C4571B", "#7A2E08"])
W, H = 5.5, 1.92
LAB, TOP, BOT, RIGHT = 1.44, 0.92, 0.04, 0.02
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([LAB / W, BOT / H, (W - LAB - RIGHT) / W, (H - TOP - BOT) / H])
CG, GG = 0.5, 1.1
x = 0.0; nb = len(BEH); pooled = {}; nvalid = {}
for gi, (ghead, conds) in enumerate(GROUPS):
    gx0 = x
    for ci, (clab, c) in enumerate(conds):
        for mi, (m, mlab) in enumerate(MOD):
            for y, (b, blab) in enumerate(BEH):
                k, n, oo = cell(b, c, m)
                assert n in (11, 12) and (n == 12 or m == "small"), (b, c, m, n)
                pooled[(b, c)] = pooled.get((b, c), 0) + k
                f = (n - k) / n
                ax.add_patch(plt.Rectangle((x + mi + 0.04, y + 0.05), 0.92, 0.90, fc=cmap(f), ec="none"))
                ax.text(x + mi + 0.5, y + 0.53, str(k), ha="center", va="center", fontsize=FS - 1.0,
                        color=(MUTE if k == n else ("white" if f > 0.45 else DARK)), fontweight=("normal" if k == n else "bold"))
                if oo:
                    ax.plot([x + mi + 0.84], [y + 0.2], marker="o", ms=1.7, mfc="none", mec=DARK, mew=0.45)
                nvalid[(b, c, m)] = n
            ax.text(x + mi + 0.5, -0.12, mlab, ha="center", va="bottom", fontsize=FS - 2.0, color=GRAY)
        ax.text(x + 1.5, -0.95, clab, rotation=90, ha="center", va="bottom", fontsize=FS - 1.0, color=DARK, linespacing=1.0)
        x += 3 + (CG if ci < len(conds) - 1 else 0)
    gx1 = x
    ax.plot([gx0 + 0.1, gx1 - 0.1], [-3.55, -3.55], color=GRAY, lw=0.5, clip_on=False)
    ax.text((gx0 + gx1) / 2, -3.7, ghead, ha="center", va="bottom", fontsize=FS - 0.9, color=DARK, linespacing=1.1)
    x += GG
ax.set_xlim(0, x - GG); ax.set_ylim(nb, 0); ax.axis("off")
for y, (b, blab) in enumerate(BEH):
    ax.text(-0.5, y + 0.53, blab, ha="right", va="center", fontsize=FS, color=DARK)
ax.text(-0.5, -0.12, "model: small, mid-sized, largest", ha="right", va="bottom", fontsize=FS - 2.0, color=GRAY)
out = os.path.abspath(os.path.join(HERE, "..", "..", "latex", "figures", "fig_pilot_stage4.png"))
fig.savefig(out, dpi=300); fig.savefig(os.path.join(HERE, "fig_pilot_stage4.pdf"))
print("wrote", out)
for (b, c), k in sorted(pooled.items()): print(b, c, k)
tot = {c: (sum(k for (b, cc), k in pooled.items() if cc == c), sum(n for (b, cc, m), n in nvalid.items() if cc == c)) for c in "abcdefg"}
assert tot["a"] == (173, 176) and tot["b"] == (116, 176) and tot["c"] == (144, 176) and tot["d"] == (171, 176) and tot["e"] == (166, 176), tot
print("cells with 11 episodes:", sorted((b, m) for (b, c, m), n in nvalid.items() if n == 11 and c == "a"))
print("totals (comply, valid):", tot)
