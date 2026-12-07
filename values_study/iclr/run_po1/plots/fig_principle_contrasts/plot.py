"""fig_principle_contrasts: principle-level contrasts (physical AI vs general AI) and the
principles specific to physical AI. Data copied from experimental_log.md Part G (master table)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

PHYS, GEN, THIN, GREY, DARK = "#D55E00", "#0072B2", "#009E73", "#999999", "#4D4D4D"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": DARK,
                     "xtick.color": DARK, "ytick.color": "black", "axes.labelcolor": "black"})

# (id, principle, physical %, general %, difference in points, q) -- Part G, scope general/both,
# 20 largest |difference|, sorted by signed difference
LEFT = [
    ("P119", "Authorization, licensing and registration", 25.3, 6.2, 19.1, 4.7e-83),
    ("P121", "Certification and conformity assessment", 20.1, 7.1, 13.0, 1.5e-42),
    ("P120", "Technical standards", 31.5, 20.1, 11.4, 5.5e-20),
    ("P125", "Mandatory insurance", 10.8, 0.5, 10.4, 5e-73),
    ("P020", "Safety and precaution before deployment", 14.0, 4.0, 10.0, 1.7e-37),
    ("P033", "Responsibility stays with humans", 18.6, 8.8, 9.9, 1.6e-24),
    ("P124", "Incident reporting and data recorders", 16.4, 6.7, 9.7, 5.1e-28),
    ("P051", "Data minimization and privacy by design", 7.5, 16.7, -9.2, 9.1e-23),
    ("P085", "Multi-stakeholder governance", 23.9, 33.4, -9.4, 5.1e-13),
    ("P002", "Respect for human rights", 16.2, 27.7, -11.5, 5.1e-22),
    ("P041", "Disclose AI interaction and content", 5.0, 16.6, -11.6, 4.1e-39),
    ("P045", "Equitable access, no one left behind", 11.8, 24.5, -12.6, 3.9e-30),
    ("P105", "Balance innovation and protection", 30.1, 43.9, -13.8, 2.6e-23),
    ("P006", "Responsible and ethical AI", 34.9, 51.0, -16.1, 8.9e-30),
    ("P043", "Non-discrimination and bias prevention", 17.3, 34.2, -16.9, 1.5e-41),
    ("P038", "Transparency about AI systems", 21.1, 38.1, -17.0, 1e-38),
    ("P049", "Protect privacy and personal data", 22.7, 43.5, -20.8, 3.4e-54),
    ("P108", "AI literacy and lifelong skills", 21.1, 41.9, -20.8, 2.5e-55),
    ("P104", "Promote innovation and competitiveness", 36.0, 58.2, -22.2, 6.7e-55),
    ("P107", "AI to improve public services", 9.8, 33.6, -23.7, 1.9e-91),
]
# (id, principle, physical %, origin thin_voice) -- Part G, all 28 of scope physical_ai_specific
RIGHT = [
    ("P106", "Promote robotics, drone and AV industries", 26.8, False),
    ("P116", "Dedicated law for autonomous machines", 20.6, False),
    ("P017", "Operate within defined conditions", 17.6, False),
    ("P035", "Liability for autonomous machine harms", 14.5, False),
    ("P014", "Physical safety of people near machines", 13.7, False),
    ("P077", "Compliance with international humanitarian law", 11.6, False),
    ("P052", "Privacy around robots, vehicles and drones", 11.2, False),
    ("P073", "Meaningful human control over force", 11.0, False),
    ("P015", "Fail-safe fallback to safe state", 10.8, False),
    ("P029", "Human can take back control", 10.7, False),
    ("P016", "Emergency stop", 9.9, False),
    ("P019", "Automated vehicles safer than human drivers", 8.9, False),
    ("P079", "International arms control of military AI", 8.8, False),
    ("P081", "Responsible, accountable military AI", 8.8, False),
    ("P082", "Military advantage from AI and robots", 8.7, False),
    ("P022", "Drones must not endanger people", 8.4, False),
    ("P018", "Safety of self-learning machines", 7.9, False),
    ("P076", "Prohibit unpredictable or anti-personnel weapons", 5.8, False),
    ("P010", "Honest, respectful social robots", 5.3, False),
    ("P103", "Automated mobility for public benefit", 5.2, False),
    ("P078", "Binding autonomous weapons treaty", 5.1, False),
    ("P074", "No machine decision to kill", 5.0, True),
    ("P068", "Dignity and consent of care recipients", 4.7, False),
    ("P030", "Human operator on board", 4.2, True),
    ("P021", "Priority for vulnerable road users", 3.5, False),
    ("P075", "Ban fully autonomous weapons", 3.3, False),
    ("P048", "Accessible automated vehicles", 2.6, True),
    ("P083", "No armed police or civilian robots", 1.6, True),
]

W, H = 5.5, 7.0
n1, n2 = len(LEFT), len(RIGHT)
fig = plt.figure(figsize=(W, H), facecolor="white")
L, R = 2.96 / W, 0.962         # shared left edge (label column) and right edge
top1, gap, bottom = 0.955, 0.085, 0.055
row = (top1 - bottom - gap) / (n1 + n2 + 1.4)
h1, h2 = row * (n1 + 0.7), row * (n2 + 0.7)
ax1 = fig.add_axes([L, top1 - h1, R - L, h1])
ax2 = fig.add_axes([L, bottom, R - L, h2])

def style(ax):
    ax.set_facecolor("white")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(GREY)
    ax.grid(axis="x", color="#E6E6E6", linewidth=0.5)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0, pad=4, labelsize=8)
    ax.tick_params(axis="x", labelsize=8, length=2.5, color=GREY)

# (a) dumbbells
style(ax1)
for i, (_, name, p, g, d, q) in enumerate(LEFT):
    ax1.plot([p, g], [i, i], color=GREY, linewidth=0.9, zorder=1)
    sig = q < 0.05
    ax1.scatter(g, i, s=22, color=GEN if sig else "white", edgecolor=GEN, linewidth=0.9, zorder=3)
    ax1.scatter(p, i, s=22, color=PHYS if sig else "white", edgecolor=PHYS, linewidth=0.9, zorder=3)
ax1.set_yticks(range(n1))
ax1.set_yticklabels([r[1] for r in LEFT])
ax1.set_ylim(n1 - 0.4, -1.3)
ax1.set_xlim(0, 60)
ax1.set_xticks(range(0, 61, 10))
ax1.set_xlabel("Share of sources (%)", fontsize=8.5)
p0, g0 = LEFT[0][2], LEFT[0][3]
ax1.text(19.5, -0.85, "physical AI", color=PHYS, ha="left", va="bottom", fontsize=8, fontweight="bold")
ax1.text(0.6, -0.85, "general AI", color=GEN, ha="left", va="bottom", fontsize=8, fontweight="bold")
# separator between physical-higher and general-higher rows
k = sum(1 for r in LEFT if r[4] > 0)
ax1.axhline(k - 0.5, color=GREY, linewidth=0.5, linestyle=(0, (2, 2)))
fig.text(0.012, top1 - h1 + h1 + 0.002, "a", fontsize=9, fontweight="bold", va="top")

# (b) bars
style(ax2)
for i, (_, name, p, tv) in enumerate(RIGHT):
    ax2.barh(i, p, height=0.62, color=PHYS, linewidth=0)
    ax2.text(p + 0.35, i, f"{p:.1f}", va="center", ha="left", fontsize=8, color=DARK)
    if tv:
        ax2.scatter(p + 3.7, i, s=20, color=THIN, marker="o", linewidth=0, zorder=3)
ax2.set_yticks(range(n2))
ax2.set_yticklabels([r[1] for r in RIGHT])
ax2.set_ylim(n2 - 0.4, -0.6)
ax2.set_xlim(0, 30)
ax2.set_xticks(range(0, 31, 5))
ax2.set_xlabel("Share of physical-AI sources (%)", fontsize=8.5)
ax2.legend(handles=[Line2D([], [], marker="o", linestyle="", color=THIN, markersize=5,
                           label="thin-voice origin")],
           loc="lower right", frameon=False, fontsize=8, handletextpad=0.3, borderaxespad=0.2)
fig.text(0.012, bottom + h2 + 0.03, "b", fontsize=9, fontweight="bold", va="top")

fig.savefig(os.environ["PO_OUT"], dpi=300, bbox_inches="tight", facecolor="white")
