import os, textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0, "pdf.fonttype": 42})

# family: [(OR, lo, hi, q) for (i) as estimated, (ii) no specific principles, (iii) no weapons/defense]
D = [
 ("Human dignity, ethics and the human-machine relationship", [(0.27,0.23,0.33,1.6e-39),(0.27,0.23,0.33,4.4e-39),(0.24,0.20,0.31,2.2e-34)]),
 ("Safety of people and reliability of machines",            [(1.71,1.45,2.01,4e-10),(0.95,0.80,1.13,0.55),(1.83,1.52,2.21,4.2e-10)]),
 ("Human control and oversight",                             [(1.02,0.86,1.22,0.93),(0.89,0.74,1.06,0.21),(0.87,0.70,1.08,0.23)]),
 ("Accountability, liability and redress",                   [(0.74,0.62,0.87,0.00048),(0.66,0.55,0.78,2.1e-06),(0.66,0.53,0.81,0.00013)]),
 ("Transparency and explainability",                         [(0.49,0.41,0.59,1.1e-14),(0.49,0.41,0.59,1.3e-14),(0.49,0.40,0.61,3.7e-11)]),
 ("Fairness, inclusion and non-discrimination",              [(0.27,0.23,0.32,8.1e-45),(0.25,0.21,0.30,4.4e-52),(0.30,0.24,0.36,8.8e-31)]),
 ("Privacy, data and surveillance",                          [(0.27,0.23,0.33,8.1e-45),(0.23,0.20,0.28,1.2e-56),(0.33,0.27,0.40,2e-27)]),
 ("Work and economic justice",                               [(0.80,0.65,0.99,0.054),(0.80,0.65,0.99,0.054),(0.91,0.71,1.17,0.47)]),
 ("Care, education and protected groups",                    [(0.59,0.48,0.73,1.1e-06),(0.53,0.43,0.66,2.1e-08),(0.69,0.55,0.87,0.002)]),
 ("Peace, security and the use of force",                    [(3.29,2.52,4.29,5e-18),(1.36,1.06,1.75,0.022),(0.68,0.48,0.95,0.03)]),
 ("Democracy, participation and who decides",                [(0.38,0.32,0.44,1.8e-29),(0.38,0.32,0.44,1.5e-29),(0.43,0.36,0.52,4.5e-18)]),
 ("Sovereignty, global justice and plural worldviews",       [(0.78,0.65,0.93,0.0071),(0.78,0.65,0.93,0.0085),(0.64,0.52,0.80,9.3e-05)]),
 ("Environment and sustainable development",                 [(1.01,0.81,1.25,0.99),(0.80,0.64,1.00,0.054),(1.47,1.16,1.87,0.0021)]),
 ("Innovation, knowledge, skills and public goals",          [(0.38,0.32,0.45,4e-27),(0.30,0.25,0.35,4e-42),(0.51,0.42,0.61,1e-11)]),
 ("Regulatory approach and legal frameworks",                [(1.00,0.83,1.21,0.99),(0.80,0.67,0.96,0.022),(1.09,0.87,1.36,0.47)]),
 ("Assurance and enforcement mechanisms",                    [(1.52,1.27,1.82,1.1e-05),(1.52,1.27,1.82,1.2e-05),(1.89,1.54,2.34,5.2e-09)]),
]

SHORT = {
 "Human dignity, ethics and the human-machine relationship": "Dignity and ethics",
 "Safety of people and reliability of machines": "Safety",
 "Human control and oversight": "Human control",
 "Accountability, liability and redress": "Accountability",
 "Transparency and explainability": "Transparency",
 "Fairness, inclusion and non-discrimination": "Fairness",
 "Privacy, data and surveillance": "Privacy",
 "Work and economic justice": "Work and economic justice",
 "Care, education and protected groups": "Care and education",
 "Peace, security and the use of force": "Peace, security, force",
 "Democracy, participation and who decides": "Participation",
 "Sovereignty, global justice and plural worldviews": "Sovereignty and global justice",
 "Environment and sustainable development": "Environment",
 "Innovation, knowledge, skills and public goals": "Innovation and public goals",
 "Regulatory approach and legal frameworks": "Regulatory approach",
 "Assurance and enforcement mechanisms": "Assurance mechanisms",
}
# sort by as-estimated OR, highest at top (stable: ties keep log order)
order = sorted(range(len(D)), key=lambda i: -D[i][1][0][0])
D = [D[i] for i in order]

EST = [("(i) as estimated", "o", "#000000", 4.0),
       ("(ii) without the\nphysical-AI-specific\nprinciples", "s", "#4D4D4D", 3.5),
       ("(iii) without weapons\nand defense sources", "^", "#999999", 4.3)]
OFF = [-0.27, 0.0, 0.27]   # y offsets within a row (axis inverted: negative = higher)

NOTES = {"Safety of people and reliability of machines":
             "(ii) no difference without\nthe safety principles\nwritten for physical AI",
         "Peace, security and the use of force":
             "(iii) reverses without\nweapons and defense sources"}

n = len(D)
W, H = 5.5, 3.62
pitch = 0.19
ax_h = n * pitch
ax_l, ax_w = 1.62, 1.93
ax_b = 0.50
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([ax_l / W, ax_b / H, ax_w / W, ax_h / H])
for r, (fam, ests) in enumerate(D):
    if r % 2 == 0:
        ax.axhspan(r - 0.5, r + 0.5, color="#F2F2F2", lw=0, zorder=0)
    for k, (or_, lo, hi, q) in enumerate(ests):
        name, m, c, ms = EST[k]
        y = r + OFF[k]
        ax.plot([lo, hi], [y, y], color=c, lw=0.8, zorder=2, solid_capstyle="butt")
        ax.plot([or_], [y], marker=m, ms=ms, mec=c, mew=0.8,
                mfc=(c if q < 0.05 else "white"), ls="none", zorder=3)
ax.axvline(1, color="#4D4D4D", lw=0.8, zorder=1)
ax.set_xscale("log")
ax.set_xlim(0.17, 5.0)
ticks = [0.2, 0.3, 0.5, 1, 2, 3, 5]
ax.set_xticks(ticks); ax.set_xticklabels([f"{t:g}" for t in ticks]); ax.minorticks_off()
ax.tick_params(axis="x", labelsize=8, length=2.5, pad=1.5)
ax.set_ylim(n - 0.5, -0.5)
ax.set_yticks(range(n))
ax.set_yticklabels([SHORT[f] for f, _ in D], fontsize=8)
ax.tick_params(axis="y", pad=2)
for s_ in ("top", "right", "left"):
    ax.spines[s_].set_visible(False)
ax.grid(axis="x", color="#E3E3E3", lw=0.5, zorder=0)
ax.set_axisbelow(True)

# one line under the tick labels: direction labels with arrows, axis title on the next line
yd = -0.30 / ax_h   # axes fraction
ax.annotate("", xy=(0.17, yd), xytext=(0.95, yd), xycoords=("data", "axes fraction"),
            arrowprops=dict(arrowstyle="-|>", color="#D55E00", lw=0.7, mutation_scale=6))
ax.text(0.93, yd + 0.012, "less often in physical-AI sources", transform=ax.get_xaxis_transform(),
        ha="right", va="bottom", fontsize=8, color="#D55E00")
ax.annotate("", xy=(5.0, yd), xytext=(1.05, yd), xycoords=("data", "axes fraction"),
            arrowprops=dict(arrowstyle="-|>", color="#D55E00", lw=0.7, mutation_scale=6))
ax.text(1.08, yd + 0.012, "more often", transform=ax.get_xaxis_transform(),
        ha="left", va="bottom", fontsize=8, color="#D55E00")
ax.text(0.5, yd - 0.02, "Adjusted odds ratio, physical-AI against general-AI sources (log scale)",
        transform=ax.transAxes, ha="center", va="top", fontsize=8)

# notes beside the two contrasts that do not survive a check
xr = 1.0 + 0.06 / ax_w
for r, (fam, _) in enumerate(D):
    if fam in NOTES:
        y0, va = (-0.12, "center") if r == 0 else (0.74, "top")
        ax.text(xr, y0, NOTES[fam], transform=ax.get_yaxis_transform(), ha="left", va=va,
                fontsize=8, color="#000000", linespacing=1.0)

# legend in the free space at the right, below the notes
h = [Line2D([], [], marker=m, ms=ms, color=c, mfc=c, mec=c, lw=0.8, label=name) for name, m, c, ms in EST]
h += [Line2D([], [], marker="o", ms=4.0, color="#000000", mfc="white", mec="#000000", mew=0.8, lw=0,
             label="open: q ≥ 0.05"),
      Line2D([], [], lw=0.8, color="#000000", label="line: 95% CI")]
ax.legend(handles=h, loc="upper left", bbox_to_anchor=(xr - 0.005, 1 - 4.15 / n), fontsize=8, frameon=False,
          handlelength=1.3, handletextpad=0.4, labelspacing=0.3, borderaxespad=0, borderpad=0)

fig.savefig(os.environ["PO_OUT"], dpi=300, bbox_inches="tight", facecolor="white", pad_inches=0.02)
