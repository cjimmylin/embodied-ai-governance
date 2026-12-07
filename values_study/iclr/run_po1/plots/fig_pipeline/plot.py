"""fig_pipeline: pipeline diagram (all numbers from experimental_log.md; see plan.md)."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans",
                     "font.size": 8})

PHYS, GEN, SUPP = "#D55E00", "#0072B2", "#009E73"
DARK, GREY = "#4D4D4D", "#999999"
FS = 8
PITCH = 8 * 1.18 / 72      # inches per text line
PADT, PADB, PADX = 0.045, 0.035, 0.055

W, H = 5.5, 2.36
fig = plt.figure(figsize=(W, H), facecolor="white")
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

GAP = 0.17
C1 = (0.00, 1.10)
C2 = (C1[0] + C1[1] + GAP, 1.45)
C3 = (C2[0] + C2[1] + GAP, 1.45)
C4 = (C3[0] + C3[1] + GAP, W - (C3[0] + C3[1] + GAP))

texts, boxes = [], []


def hgt(n):
    return PADT + PADB + n * PITCH


def box(col, ytop, lines, edge=DARK, ls="-", fill="white"):
    """lines: list of (text, colour, weight). Returns (x0, y0, w, h)."""
    x0, w = col
    h = hgt(len(lines))
    y0 = ytop - h
    p = FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=0.05",
                       lw=0.8, ec=edge, fc=fill, ls=ls, zorder=2)
    ax.add_patch(p)
    for i, (t, c, wt) in enumerate(lines):
        tx = ax.text(x0 + PADX, ytop - PADT - i * PITCH, t, color=c, fontsize=FS,
                     fontweight=wt, va="top", ha="left", zorder=3)
        texts.append((tx, (x0, y0, w, h)))
    boxes.append((x0, y0, w, h))
    return x0, y0, w, h


def arrow(p, q, color=DARK, ls="-", style="-|>", lw=0.8):
    a = FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=7, lw=lw, color=color,
                        ls=ls, shrinkA=0, shrinkB=0, zorder=1)
    ax.add_patch(a)


N, B = "normal", "bold"
TOP = H - 0.01

# ---- C1: sources -------------------------------------------------------------------
b1 = box(C1, TOP, [("1  Earlier collection", DARK, B),
                   ("24,032 addresses", DARK, N),
                   ("2 automated screens", DARK, N),
                   ("9,577 included", DARK, N),
                   ("9,479 read", DARK, N)])
b2 = box(C1, b1[1] - 0.13, [("2  Analysis set", DARK, B),
                            ("6,765 sources:", DARK, N),
                            ("3,128 physical AI", PHYS, B),
                            ("3,637 general AI", GEN, B)])
bs = box(C1, hgt(5) + 0.01, [("Supplement", SUPP, B),
                             ("252 documents,", SUPP, N),
                             ("chosen on purpose:", SUPP, N),
                             ("labor, faith, Indigen.", SUPP, N),
                             ("civil society, advocacy", SUPP, N)],
         edge=SUPP, ls=(0, (3, 1.5)))

# ---- C2: open reading and codebook ---------------------------------------------------
b3 = box(C2, TOP, [("3  Open pass", DARK, B),
                   ("claude-haiku-5-5", DARK, N),
                   ("41,225 statements from", DARK, N),
                   ("6,029 sources, each with", DARK, N),
                   ("quote, mode, duty-bearer", DARK, N),
                   ("95.9% quotes verbatim", DARK, N)])
b4 = box(C2, hgt(8) + 0.01, [("4  Codebook", DARK, B),
                             ("embed: bge-small-en-v1.5", DARK, N),
                             ("k-means: 420 clusters (all)", DARK, N),
                             ("+ 100 (thin voices only)", DARK, N),
                             ("520 named: 322 coherent,", DARK, N),
                             ("198 mixed; draft 118 →", DARK, N),
                             ("128 principles, 16 families", DARK, B),
                             ("held-out: 0.34% unassigned", DARK, N)])

# ---- C3: closed pass, audit, validation ---------------------------------------------
b7 = box(C3, TOP, [("7  Human validation", GREY, B),
                   ("kit: 640 positive codes,", GREY, N),
                   ("120 sources, 2 coders each", GREY, N),
                   ("prepared, not yet done", GREY, B)],
         edge=GREY, ls=(0, (3, 2)))
b6 = box(C3, b7[1] - 0.09, [("6  Audit: re-coding", DARK, B),
                            ("claude-sonnet-5-5: 460", DARK, N),
                            ("claude-opus-5-5: 100", DARK, N),
                            ("repeat run: 300 sources", DARK, N)])
b5 = box(C3, hgt(6) + 0.01, [("5  Closed pass", DARK, B),
                             ("every source × 128", DARK, N),
                             ("principles: 0 absent,", DARK, N),
                             ("1 present, 2 emphasized", DARK, N),
                             ("20,939 quotes, 96.4%", DARK, N),
                             ("verbatim", DARK, N)])

# ---- C4: matrix and questions --------------------------------------------------------
bq = box(C4, TOP, [("Questions", DARK, B),
                   ("content", DARK, N), ("embodiment", DARK, N), ("voice", DARK, N),
                   ("aggregation", DARK, N), ("firmness", DARK, N), ("conflict", DARK, N)])
bm = box(C4, b5[1] + b5[3], [("Matrix", DARK, B),
                             (r"$M\in\{0,1,2\}^{N\times128}$", DARK, N),
                             ("closed layer (5)", DARK, N),
                             ("+ open layer", DARK, N),
                             ("(3 assigned to 4)", DARK, N)])


# ---- arrows ---------------------------------------------------------------------------
def right(b, f=0.5):
    return (b[0] + b[2], b[1] + f * b[3])


def left(b, f=0.5):
    return (b[0], b[1] + f * b[3])


def top(b, f=0.5):
    return (b[0] + f * b[2], b[1] + b[3])


def bottom(b, f=0.5):
    return (b[0] + f * b[2], b[1])


arrow(bottom(b1), top(b2))
y23 = b2[1] + 0.5 * b2[3]
arrow((b2[0] + b2[2], y23), (b3[0], y23))
ys = bs[1] + 0.5 * bs[3]
arrow((bs[0] + bs[2], ys), (b4[0], ys), color=SUPP, ls=(0, (3, 1.5)))
arrow(bottom(b3), top(b4))
y45 = b5[1] + 0.5 * b5[3]
arrow((b4[0] + b4[2], y45), (b5[0], y45))
ym = bm[1] + 0.5 * bm[3]
arrow((b5[0] + b5[2], ym), (bm[0], ym))
arrow(top(bm), bottom(bq))
# audit re-codes both passes (dotted, no head into validation)
ya = b6[1] + 0.5 * b6[3]
arrow((b6[0], ya), (b3[0] + b3[2], ya), ls=(0, (1, 1.2)))
arrow(bottom(b6), top(b5), ls=(0, (1, 1.2)))

# ---- fit check ------------------------------------------------------------------------
fig.canvas.draw()
r = fig.canvas.get_renderer()
bad = []
for tx, (x0, y0, w, h) in texts:
    bb = tx.get_window_extent(r).transformed(ax.transData.inverted())
    if bb.x1 > x0 + w - 0.02 or bb.y0 < y0 + 0.005:
        bad.append((tx.get_text(), round(bb.x1 - (x0 + w), 3), round(bb.y0 - y0, 3)))
for (x0, y0, w, h) in boxes:
    if y0 < 0 or y0 + h > H:
        bad.append(("box outside figure", x0, y0))
if bad:
    print("FIT PROBLEMS:", bad, file=sys.stderr)
    if os.environ.get("PO_STRICT", "1") == "1":
        sys.exit(1)

fig.savefig(os.environ.get("PO_OUT", "fig_pipeline.png"), dpi=300, bbox_inches="tight",
            pad_inches=0.02, facecolor="white")
