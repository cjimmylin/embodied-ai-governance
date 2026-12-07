"""fig_pipeline: pipeline diagram. Every number is copied from experimental_log.md (see plan.md)."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})

PHYS, GEN, SUPP = "#D55E00", "#0072B2", "#009E73"
DARK, GREY = "#4D4D4D", "#999999"
FS = 8                       # every text element is 8 pt at printed size (figure drawn at 5.5 in)
PITCH = FS * 1.1 / 72        # line pitch, inches
LINEH = FS * 1.17 / 72       # height of one line of text (ascent + descent), inches
PADT, PADB, PADX = 0.035, 0.03, 0.05

W, H = 5.5, 2.36
WL = 5.48                    # drawn width, centred in the 5.5 in canvas
fig = plt.figure(figsize=(W, H + 0.02), facecolor="white")   # exact printed size, no rescaling
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(-(W - WL) / 2, W - (W - WL) / 2)
ax.set_ylim(-0.01, H + 0.01)
ax.axis("off")

WIDTHS = [1.27, 1.56, 1.47, 0.81]
GAP = (WL - sum(WIDTHS)) / 3
COLS, x = [], 0.0
for w in WIDTHS:
    COLS.append((x, w))
    x += w + GAP
C1, C2, C3, C4 = COLS

N_, B_ = "normal", "bold"
texts, boxes = [], []


def hgt(n):
    return PADT + (n - 1) * PITCH + LINEH + PADB


def box(col, ytop, lines, edge=DARK, ls="-"):
    """Draw a box whose top edge is at ytop; lines = [(text, colour, weight)]."""
    x0, w = col
    h = hgt(len(lines))
    y0 = ytop - h
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=0.045",
                                lw=0.8, ec=edge, fc="white", ls=ls, zorder=2))
    for i, (t, c, wt) in enumerate(lines):
        tx = ax.text(x0 + PADX, ytop - PADT - i * PITCH, t, color=c, fontsize=FS,
                     fontweight=wt, va="top", ha="left", zorder=3)
        texts.append((tx, (x0, y0, w, h)))
    b = (x0, y0, w, h)
    boxes.append(b)
    return b


def column(col, specs):
    """Stack boxes top to bottom, justified to the full height."""
    hs = [hgt(len(s[0])) for s in specs]
    gap = (H - sum(hs)) / (len(specs) - 1) if len(specs) > 1 else 0
    out, ytop = [], H
    for (lines, kw), h in zip(specs, hs):
        out.append(box(col, ytop, lines, **kw))
        ytop -= h + gap
    return out


def path_arrow(pts, color=DARK, ls="-"):
    """Polyline with an arrow head on the last segment."""
    xs, ys = zip(*pts)
    if len(pts) > 2:
        ax.plot(xs[:-1], ys[:-1], color=color, lw=0.8, ls=ls, solid_capstyle="butt", zorder=1)
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=7, lw=0.8,
                                 color=color, ls=ls, shrinkA=0, shrinkB=0, zorder=1))


def dotted(p, q):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=DARK, lw=0.8, ls=(0, (1, 1.5)), zorder=1)


SUPP_LS = (0, (3, 1.5))

# ---- C1: sources (log Part A 3.1, 3.2) --------------------------------------------------
b1, b2, bs = column(C1, [
    ([("1  Collection", DARK, B_),
      ("24,032 addresses", DARK, N_),
      ("2 automated screens", DARK, N_),
      ("9,577 included", DARK, N_),
      ("(union); 9,479 read", DARK, N_)], {}),
    ([("2  Analysis set", DARK, B_),
      ("6,765 sources:", DARK, N_),
      ("3,128 physical AI", PHYS, B_),
      ("3,637 general AI", GEN, B_)], {}),
    ([("Supplement", SUPP, B_),
      ("252 documents,", SUPP, N_),
      ("chosen on purpose:", SUPP, N_),
      ("labor, faith,", SUPP, N_),
      ("Indigenous, civil", SUPP, N_),
      ("society, advocacy", SUPP, N_)], {"edge": SUPP, "ls": SUPP_LS}),
])

# ---- C2: open pass and codebook (Part A 3.3, 3.4; A.5, A.6) -------------------------------
b3, b4 = column(C2, [
    ([("3  Open pass", DARK, B_),
      ("claude-haiku-5-5", DARK, N_),
      ("41,225 statements from", DARK, N_),
      ("6,029 sources, each with", DARK, N_),
      ("quote, mode, duty-bearer", DARK, N_),
      ("95.9% quotes verbatim", DARK, N_)], {}),
    ([("4  Codebook", DARK, B_),
      ("embed: bge-small-en-v1.5", DARK, N_),
      ("k-means: 420 (all)", DARK, N_),
      ("+ 100 (thin voices only)", DARK, N_),
      ("520 clusters named:", DARK, N_),
      ("322 coherent, 198 mixed", DARK, N_),
      ("draft 118 → review →", DARK, N_),
      ("128 principles, 16 families", DARK, N_),
      ("held-out: 0.34%", DARK, N_),
      ("unassigned", DARK, N_)], {}),
])

# ---- C3: audit, closed pass, human validation (Part A 3.3, 3.7; A.7.2, A.9, A.11) ---------
b6, b5, b7 = column(C3, [
    ([("6  Audit: re-coding", DARK, B_),
      ("claude-sonnet-5-5: 460", DARK, N_),
      ("claude-opus-5-5: 100", DARK, N_),
      ("repeat run: 300", DARK, N_),
      ("quote checks", DARK, N_)], {}),
    ([("5  Closed pass", DARK, B_),
      ("every source × 128", DARK, N_),
      ("principles: 0 absent,", DARK, N_),
      ("1 present, 2 emphasized", DARK, N_),
      ("20,939 quotes, 96.4%", DARK, N_),
      ("verbatim", DARK, N_)], {}),
    ([("7  Human validation", GREY, B_),
      ("kit: 640 positive codes,", GREY, N_),
      ("120 sources, 2 coders", GREY, N_),
      ("per item", GREY, N_),
      ("prepared, not yet done", DARK, N_)], {"edge": GREY, "ls": (0, (3, 2))}),
])

# ---- C4: matrix and questions (Part A 3.5; idea.md) ---------------------------------------
yq = hgt(7)
bm = box(C4, yq + 0.13 + hgt(5), [("Matrix M", DARK, B_),
                   ("N × 128,", DARK, N_),
                   ("cells 0, 1, 2", DARK, N_),
                   ("closed layer", DARK, N_),
                   ("+ open layer", DARK, N_)])
bq = box(C4, yq, [("Questions", DARK, B_),
                      ("content", DARK, N_), ("embodiment", DARK, N_), ("voice", DARK, N_),
                      ("aggregation", DARK, N_), ("firmness", DARK, N_), ("conflict", DARK, N_)])

# ---- arrows ---------------------------------------------------------------------------------
cx = lambda b: b[0] + b[2] / 2
r = lambda b: b[0] + b[2]
path_arrow([(cx(b1), b1[1]), (cx(b2), b2[1] + b2[3])])                     # 1 -> 2
g1 = r(b2) + GAP * 0.33
g2 = r(b2) + GAP * 0.67
y_b2 = b2[1] + b2[3] * 0.5
y_in2 = b3[1] + b3[3] * 0.62
path_arrow([(r(b2), y_b2), (g1, y_b2), (g1, y_in2), (b3[0], y_in2)])      # 2 -> 3
y_s = bs[1] + bs[3] * 0.5
y_ins = b3[1] + b3[3] * 0.22
path_arrow([(r(bs), y_s), (g2, y_s), (g2, y_ins), (b3[0], y_ins)], color=SUPP, ls=SUPP_LS)
path_arrow([(cx(b3), b3[1]), (cx(b4), b4[1] + b4[3])])                     # 3 -> 4
y45 = max(b4[1], b5[1]) + 0.5 * (min(b4[1] + b4[3], b5[1] + b5[3]) - max(b4[1], b5[1]))
path_arrow([(r(b4), y45), (b5[0], y45)])                                   # 4 -> 5
y5m = max(b5[1], bm[1]) + 0.5 * (min(b5[1] + b5[3], bm[1] + bm[3]) - max(b5[1], bm[1]))
path_arrow([(r(b5), y5m), (bm[0], y5m)])                                   # 5 -> matrix
path_arrow([(cx(bm), bm[1]), (cx(bq), bq[1] + bq[3])])                     # matrix -> questions
# audit re-codes both passes (dotted, no arrow heads)
y63 = max(b6[1], b3[1]) + 0.5 * (min(b6[1] + b6[3], b3[1] + b3[3]) - max(b6[1], b3[1]))
dotted((b6[0], y63), (r(b3), y63))
dotted((cx(b6), b6[1]), (cx(b5), b5[1] + b5[3]))

# ---- fit check: no text may cross a box edge, no box may leave the canvas ------------------
fig.canvas.draw()
rend = fig.canvas.get_renderer()
bad = []
for tx, (x0, y0, w, h) in texts:
    bb = tx.get_window_extent(rend).transformed(ax.transData.inverted())
    if bb.x1 > x0 + w - 0.02 or bb.y0 < y0 + 0.01 or bb.y1 > y0 + h - 0.01:
        bad.append((tx.get_text(), round(x0 + w - bb.x1, 3), round(bb.y0 - y0, 3)))
for (x0, y0, w, h) in boxes:
    if y0 < -1e-6 or y0 + h > H + 1e-6:
        bad.append(("box outside canvas", round(x0, 2), round(y0, 2)))
for i, a in enumerate(boxes):
    for b in boxes[i + 1:]:
        if a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]:
            bad.append(("boxes overlap", a[:2], b[:2]))
if bad:
    print("FIT PROBLEMS:", bad, file=sys.stderr)
    if os.environ.get("PO_STRICT", "1") == "1":
        sys.exit(1)

fig.savefig(os.environ.get("PO_OUT", "fig_pipeline.png"), dpi=300, facecolor="white")
