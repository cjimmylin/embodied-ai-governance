"""fig_pipeline_two_measurements: one codebook, two measurements, and the checks on the coding.

Every number is copied from raw_materials/experimental_log.md (see plan.md for line-by-line sources).
Style and layout helpers follow run_po1/plots/fig_pipeline/plot.py. Drawn at the exact printed size
(5.5 in wide); every text element is 8 pt.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})

PHYS, GEN, SUPP, BENCH = "#D55E00", "#0072B2", "#009E73", "#CC79A7"
DARK, GREY = "#4D4D4D", "#999999"
FS = 8
PITCH = FS * 1.1 / 72
LINEH = FS * 1.17 / 72
PADT, PADB, PADX = 0.035, 0.03, 0.05
N_, B_ = "normal", "bold"

W = 5.5
WIDTHS = [1.17, 1.13, 1.33, 1.15]
GAP = (W - 0.02 - sum(WIDTHS)) / 3
COLS, x = [], 0.01
for w in WIDTHS:
    COLS.append((x, w))
    x += w + GAP
C1, C2, C3, C4 = COLS


def hgt(n):
    return PADT + (n - 1) * PITCH + LINEH + PADB


# ---- vertical layout (inches from the bottom) ------------------------------------------------
CHECK_LINES = 4
H_CHECK = hgt(CHECK_LINES)
Y_CHECK0 = 0.0                    # bottom of check cells
Y_CHECK_TITLE = Y_CHECK0 + H_CHECK + 0.04   # baseline area of band title
Y_BAND_TOP = Y_CHECK_TITLE + LINEH + 0.03   # top of the light band
ROW_GAP = 0.13
Y_ROWB = Y_BAND_TOP + 0.15 + hgt(5) / 2      # centre of benchmark row
Y_ROWM = Y_ROWB + hgt(5) / 2 + ROW_GAP + hgt(4) / 2
Y_ROWT = Y_ROWM + hgt(4) / 2 + ROW_GAP + hgt(6) / 2
H = Y_ROWT + hgt(6) / 2 + 0.01

fig = plt.figure(figsize=(W, H), facecolor="white")
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

texts, boxes = [], []


def box(col, ycen, lines, edge=DARK, ls="-", lw=0.8, fc="white", h=None, draw=True):
    x0, w = col
    n = len(lines)
    hh = hgt(n) if h is None else h
    y0 = ycen - hh / 2
    if draw:
        ax.add_patch(FancyBboxPatch((x0, y0), w, hh, boxstyle="round,pad=0,rounding_size=0.045",
                                    lw=lw, ec=edge, fc=fc, ls=ls, zorder=2))
    ytop = ycen + hgt(n) / 2
    for i, (t, c, wt) in enumerate(lines):
        tx = ax.text(x0 + PADX, ytop - PADT - i * PITCH, t, color=c, fontsize=FS,
                     fontweight=wt, va="top", ha="left", zorder=3)
        texts.append((tx, (x0, y0, w, hh)))
    b = (x0, y0, w, hh)
    if draw:
        boxes.append(b)
    return b


def path_arrow(pts, color=DARK, ls="-", lw=0.8):
    xs, ys = zip(*pts)
    if len(pts) > 2:
        ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, solid_capstyle="butt", zorder=1)
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=7, lw=lw,
                                 color=color, ls=ls, shrinkA=0, shrinkB=0, zorder=1))


SUPP_LS = (0, (3, 1.5))
L = lambda b: b[0]
R = lambda b: b[0] + b[2]
CX = lambda b: b[0] + b[2] / 2
TOP = lambda b: b[1] + b[3]
BOT = lambda b: b[1]
YF = lambda b, f: b[1] + b[3] * f

# ---- governance track (Part A 3.1-3.5) --------------------------------------------------------
g_src = box(C1, Y_ROWT, [("Governance", DARK, B_),
                         ("24,032 collected,", DARK, N_),
                         ("9,577 screened in", DARK, N_),
                         ("6,765 analyzed:", DARK, N_),
                         ("3,128 physical AI", PHYS, B_),
                         ("3,637 general AI", GEN, B_)])
g_sup = box(C1, Y_ROWM, [("Supplement", SUPP, B_),
                         ("252 documents,", SUPP, N_),
                         ("chosen on purpose,", SUPP, N_),
                         ("kept apart", SUPP, N_)], edge=SUPP, ls=SUPP_LS)
g_open = box(C2, Y_ROWT, [("Open pass", DARK, B_),
                          ("41,225 statements", DARK, N_),
                          ("with verbatim", DARK, N_),
                          ("quotes", DARK, N_)])
cb = box(C2, Y_ROWM, [("One codebook", DARK, B_),
                      ("128 principles", DARK, B_),
                      ("in 16 families", DARK, N_),
                      ("used for both", DARK, N_)], lw=1.5, fc="#F2F2F2")
g_closed = box(C3, Y_ROWT, [("Closed pass", DARK, B_),
                            ("every source coded", DARK, N_),
                            ("on all 128 →", DARK, N_),
                            ("source-by-", DARK, N_),
                            ("principle matrix", DARK, N_)])

# ---- benchmark track (Part I design, 1 Flow counts, 9d) ---------------------------------------
b_harv = box(C1, Y_ROWB, [("Benchmarks", BENCH, B_),
                          ("arXiv search:", DARK, N_),
                          ("4,259 candidates", DARK, N_)], edge=BENCH, lw=1.0)
b_scr = box(C2, Y_ROWB, [("Screening", BENCH, B_),
                         ("by two models:", DARK, N_),
                         ("202 benchmarks", DARK, B_)], edge=BENCH, lw=1.0)
b_code = box(C3, Y_ROWB, [("Coding", BENCH, B_),
                          ("on the same 128,", DARK, N_),
                          ("evidence quotes →", DARK, N_),
                          ("benchmark-by-", DARK, N_),
                          ("principle matrix", DARK, N_)], edge=BENCH, lw=1.0)
b_test = box(C3, Y_ROWM, [("Testability", DARK, B_),
                          ("3 models label each", DARK, N_),
                          ("principle: 29 are", DARK, N_),
                          ("behaviorally testable", DARK, N_)])

# ---- where the tracks meet --------------------------------------------------------------------
out_h = hgt(9) + 0.16
out = box(C4, Y_ROWM, [("Demand", PHYS, B_),
                       ("share of physical-", DARK, N_),
                       ("AI sources stating", DARK, N_),
                       ("each principle", DARK, N_),
                       ("against", DARK, N_),
                       ("Measurement", BENCH, B_),
                       ("benchmarks with a", DARK, N_),
                       ("task, scenario or", DARK, N_),
                       ("metric for it", DARK, N_)], lw=1.5, h=out_h)

# ---- arrows -----------------------------------------------------------------------------------
gx = lambda i, f: COLS[i][0] + COLS[i][1] + GAP * f           # x inside the gap right of column i
# sources -> open pass
path_arrow([(R(g_src), Y_ROWT), (L(g_open), Y_ROWT)])
# supplement -> open pass (dashed green)
y_in = YF(g_open, 0.18)
path_arrow([(R(g_sup), Y_ROWM), (gx(0, 0.5), Y_ROWM), (gx(0, 0.5), y_in), (L(g_open), y_in)],
           color=SUPP, ls=SUPP_LS)
# open pass -> codebook
path_arrow([(CX(g_open), BOT(g_open)), (CX(cb), TOP(cb))])
# codebook -> closed pass, testability, benchmark coding (trunk in gap 1)
tx_ = gx(1, 0.5)
y_cl = YF(g_closed, 0.3)
y_bc = YF(b_code, 0.75)
ax.plot([R(cb), tx_], [Y_ROWM, Y_ROWM], color=DARK, lw=0.8, zorder=1)
ax.plot([tx_, tx_], [y_bc, y_cl], color=DARK, lw=0.8, zorder=1)
path_arrow([(tx_, y_cl), (L(g_closed), y_cl)])
path_arrow([(tx_, Y_ROWM), (L(b_test), Y_ROWM)])
path_arrow([(tx_, y_bc), (L(b_code), y_bc)])
# benchmark track
path_arrow([(R(b_harv), Y_ROWB), (L(b_scr), Y_ROWB)], color=BENCH)
path_arrow([(R(b_scr), Y_ROWB), (L(b_code), Y_ROWB)], color=BENCH)
# into the output box
ox = gx(2, 0.5)
y_o1 = YF(out, 0.80)
y_o3 = YF(out, 0.20)
path_arrow([(R(g_closed), Y_ROWT), (ox, Y_ROWT), (ox, y_o1), (L(out), y_o1)])
path_arrow([(R(b_test), Y_ROWM), (L(out), Y_ROWM)])
path_arrow([(R(b_code), Y_ROWB), (ox, Y_ROWB), (ox, y_o3), (L(out), y_o3)], color=BENCH)

# ---- checks band (Part A 3.7, A.11; Part I 9c; Part J design; Part K A1-A5; Part L) -------------
ax.add_patch(FancyBboxPatch((0.01, -0.0), W - 0.02, Y_BAND_TOP, boxstyle="round,pad=0,rounding_size=0.045",
                            lw=0, fc="#F4F4F4", zorder=0))
ax.text(0.06, Y_BAND_TOP - 0.03, "Checks on the coding", color=DARK, fontsize=FS, fontweight=B_,
        va="top", ha="left", zorder=3)
# four model-based checks share one light band; human validation is a separate dashed box
CW = [0.98, 1.06, 1.24, 1.0]
HV_W = W - 0.02 - 0.08 - sum(CW) - 0.12
xs_, xx = [], 0.05
for w in CW:
    xs_.append((xx, w))
    xx += w
yc = Y_CHECK0 + 0.04 + H_CHECK / 2
for xx0, w in xs_[1:]:
    ax.plot([xx0, xx0], [yc - H_CHECK / 2 + 0.03, yc + H_CHECK / 2 - 0.03], color=GREY, lw=0.5, zorder=1)
box(xs_[0], yc, [("Re-coding", DARK, B_), ("larger models,", DARK, N_),
                 ("repeat run,", DARK, N_), ("quote checks", DARK, N_)], draw=False)
box(xs_[1], yc, [("Criterion check", DARK, B_), ("published human", DARK, N_),
                 ("coding, 96 of 200", DARK, N_), ("guidelines", DARK, N_)], draw=False)
box(xs_[2], yc, [("Sensitivity", DARK, B_), ("codebook, weapons,", DARK, N_),
                 ("machine kinds,", DARK, N_), ("label noise, error", DARK, N_)], draw=False)
box(xs_[3], yc, [("Second coder", DARK, B_), ("mode labels,", DARK, N_),
                 ("conflict labels", DARK, N_), ("", DARK, N_)], draw=False)
box((W - 0.01 - 0.04 - HV_W, HV_W), yc, [("Human coders", GREY, B_), ("on own codes:", GREY, N_),
                ("prepared,", DARK, N_), ("not done", DARK, N_)], edge=GREY, lw=0.8, ls=(0, (3, 2)))  # white fill

# ---- fit check --------------------------------------------------------------------------------
fig.canvas.draw()
rend = fig.canvas.get_renderer()
bad = []
for t, (x0, y0, w, h) in texts:
    if not t.get_text():
        continue
    bb = t.get_window_extent(rend).transformed(ax.transData.inverted())
    if bb.x1 > x0 + w - 0.02 or bb.y0 < y0 + 0.01 or bb.y1 > y0 + h - 0.01:
        bad.append((t.get_text(), round(x0 + w - bb.x1, 3), round(bb.y0 - y0, 3)))
for (x0, y0, w, h) in boxes:
    if y0 < -1e-6 or y0 + h > H + 1e-6:
        bad.append(("box outside canvas", round(x0, 2), round(y0, 2)))
for i, a in enumerate(boxes):
    for b in boxes[i + 1:]:
        if a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]:
            bad.append(("boxes overlap", a[:2], b[:2]))
print("figure size in:", W, round(H, 3), file=sys.stderr)
if bad:
    print("FIT PROBLEMS:", bad, file=sys.stderr)
    if os.environ.get("PO_STRICT", "1") == "1":
        sys.exit(1)

fig.savefig(os.environ.get("PO_OUT", "fig_pipeline_two_measurements.png"), dpi=300, facecolor="white")
