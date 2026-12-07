"""fig_voice_balanced_ranks: pooled rank vs voice-balanced rank (slope chart).

All numbers copied from raw_materials/experimental_log.md, Part D, section C.
"""
import os
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8,
    "svg.fonttype": "none",
})

# (principle, pooled rank, voice-balanced rank) -- Part D, section C
GAINS = [
    ("Free, prior and informed consent", 126, 72),
    ("Indigenous data sovereignty", 124, 70),
    ("Indigenous participation and treaty partnership", 122, 69),
    ("Participatory co-design with affected people", 61, 26),
    ("AI use faithful to religious teaching", 123, 91),
    ("Well-being before profit and efficiency", 89, 60),
    ("Protect jobs against automation", 110, 84),
    ("Worker consultation on workplace AI", 88, 63),
    ("Worker data rights and monitoring limits", 109, 85),
    ("Respect for human dignity", 51, 29),
]
LOSSES = [
    ("Prevent catastrophic AI risks", 73, 110),
    ("Military advantage from AI and robots", 81, 114),
    ("Dedicated law for autonomous machines", 60, 86),
    ("Mandatory insurance", 87, 113),
    ("Drones must not endanger people", 98, 123),
    ("Uniform national rules", 93, 118),
    ("Testing permits and sandboxes", 33, 54),
    ("Authorization, licensing and registration", 38, 58),
    ("National technological and data sovereignty", 29, 48),
    ("Innovation-friendly, proportionate regulation", 25, 44),
]

C_GAIN = "#CC79A7"
C_LOSS = "#999999"
C_LOSS_TXT = "#4D4D4D"
C_NEUT = "#4D4D4D"
C_GRID = "#E6E6E6"

W, H = 5.44, 6.3
XL, XR = 2.22, 3.22          # axis positions, in inches (x data = inches)
YMIN, YMAX = -1.0, 131.0     # rank units (inverted)
AX_BOTTOM, AX_TOP = 0.03, 0.90  # figure fractions for the axes

FS = 8
WRAP = 31

fig = plt.figure(figsize=(W, H), facecolor="white")
ax = fig.add_axes([0, AX_BOTTOM, 1, AX_TOP - AX_BOTTOM])
ax.set_xlim(0, W)
ax.set_ylim(YMAX, YMIN)
ax.axis("off")

units_per_in = (YMAX - YMIN) / (H * (AX_TOP - AX_BOTTOM))
line_h = FS * 1.22 / 72 * units_per_in   # height of one text line in rank units
gap = 0.9


def spread(items):
    """items: list of (target_y, n_lines). Returns centre positions without overlap."""
    order = sorted(range(len(items)), key=lambda i: items[i][0])
    hts = [items[i][1] * line_h for i in order]
    tg = [items[i][0] for i in order]
    pos = []
    for k, (t, h) in enumerate(zip(tg, hts)):
        c = t
        if k:
            c = max(c, pos[-1] + hts[k - 1] / 2 + gap + h / 2)
        pos.append(c)
    # push back up if past the bottom
    lim = YMAX - 1.0
    if pos[-1] + hts[-1] / 2 > lim:
        pos[-1] = lim - hts[-1] / 2
        for k in range(len(pos) - 2, -1, -1):
            pos[k] = min(pos[k], pos[k + 1] - hts[k + 1] / 2 - gap - hts[k] / 2)
    out = [0] * len(items)
    for k, i in enumerate(order):
        out[i] = pos[k]
    return out


from matplotlib.font_manager import FontProperties
_rend = fig.canvas.get_renderer()
_fp = FontProperties(family="DejaVu Sans", size=FS)
MAXW_IN = 1.83  # width available to a label column, inches


def _w(s):
    return _rend.get_text_width_height_descent(s, _fp, ismath=False)[0] / fig.dpi


def label_text(name, a, b):
    """Wrap the full name (never reworded) plus the rank pair to fit MAXW_IN."""
    words = name.split() + [f"({a}\u00a0\u2192\u00a0{b})"]
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if cur and _w(trial) > MAXW_IN:
            lines.append(cur)
            cur = wd
        else:
            cur = trial
    lines.append(cur)
    return "\n".join(lines)


# reference lines; rank numbers only at the ends of each axis (labels carry exact ranks)
for r in (1, 128):
    ax.plot([XL, XR], [r, r], color=C_GRID, lw=0.6, zorder=0)
for x in (XL, XR):
    ax.text(x, 0.2, "1", ha="center", va="bottom", fontsize=FS, color="#808080")
    ax.text(x, 128.8, "128", ha="center", va="top", fontsize=FS, color="#808080")
for x in (XL, XR):
    ax.plot([x, x], [1, 128], color=C_NEUT, lw=0.8, zorder=1)

# axis titles
ax.text(XL, YMIN - 3.5, "Pooled\nrank", ha="center", va="bottom", fontsize=9, color=C_NEUT)
ax.text(XR, YMIN - 3.5, "Voice-balanced\nrank", ha="center", va="bottom", fontsize=9, color=C_NEUT)

# slopes
for grp, col in ((LOSSES, C_LOSS), (GAINS, C_GAIN)):
    for _, a, b in grp:
        ax.plot([XL, XR], [a, b], color=col, lw=1.3, zorder=3, solid_capstyle="round")
        ax.scatter([XL, XR], [a, b], s=12, color=col, zorder=4, linewidths=0)

# gain labels on the left (at pooled rank)
txts = [label_text(n, a, b) for n, a, b in GAINS]
ys = spread([(a, t.count("\n") + 1) for (n, a, b), t in zip(GAINS, txts)])
x_txt = XL - 0.22
for (n, a, b), t, y in zip(GAINS, txts, ys):
    ax.text(x_txt, y, t, ha="right", va="center", fontsize=FS, color="black", linespacing=1.1)
    ax.plot([x_txt + 0.03, XL - 0.05], [y, a], color=C_GAIN, lw=0.6, zorder=2)

# loss labels on the right (at voice-balanced rank)
txts = [label_text(n, a, b) for n, a, b in LOSSES]
ys = spread([(b, t.count("\n") + 1) for (n, a, b), t in zip(LOSSES, txts)])
x_txt = XR + 0.22
for (n, a, b), t, y in zip(LOSSES, txts, ys):
    ax.text(x_txt, y, t, ha="left", va="center", fontsize=FS, color="black", linespacing=1.1)
    ax.plot([XR + 0.05, x_txt - 0.03], [b, y], color=C_LOSS, lw=0.6, zorder=2)

# group headers (direct legend)
ax.text(XL - 0.22, 4, "Largest gains in rank\nwhen voices are balanced",
        ha="right", va="top", fontsize=9, color=C_GAIN, fontweight="bold", linespacing=1.1)
ax.text(XR + 0.22, 4, "Largest losses in rank\nwhen voices are balanced",
        ha="left", va="top", fontsize=9, color=C_NEUT, fontweight="bold", linespacing=1.1)

# summary annotations (Part D, section C)
ax.text(XL - 0.22, 14,
        "Spearman correlation of the two\nrankings over 128 principles: 0.92\n\n"
        "Principles shared by the two\nrankings: top 10: 9, top 20: 18,\ntop 30: 24",
        ha="right", va="top", fontsize=FS, color=C_NEUT, linespacing=1.15)
ax.text(XR + 0.22, 14,
        "Government and academia\ntogether are 66% of the\npooled set and 13% of the\nvoice-balanced one\n"
        "(5,529 normative sources;\n15 voices weighted equally)",
        ha="left", va="top", fontsize=FS, color=C_NEUT, linespacing=1.15)

fig.savefig(os.environ["PO_OUT"], dpi=300, bbox_inches="tight", pad_inches=0.03, facecolor="white")
