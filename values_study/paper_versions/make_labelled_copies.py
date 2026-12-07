#!/usr/bin/env python3
"""Make labelled copies of every version of the papers.

    python3 make_labelled_copies.py

Each copy carries a banner on its first page (which paper, which run and round, the scores of that round's three
simulated reviews) and a short label at the top right of every other page. The originals are not changed.
The simulated review scores are steering signals from model reviewers; they are not predictions of real reviews.
Run it again whenever an original is rebuilt.
"""
import os
import fitz  # pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.dirname(HERE)
BLUE, GREEN = (0.08, 0.18, 0.45), (0.05, 0.35, 0.22)
BEFORE = "Written before the ICLR runs · not part of run 1 or run 2 · no review rounds"

# original (relative to values_study/), labelled file, banner line 1, banner line 2, label on other pages, kind
VERSIONS = [
    ("paper/paper.pdf", "LongReport_1_main_report.pdf", "LONG REPORT · main report", BEFORE, "Long report · main report", "report"),
    ("paper/supplement.pdf", "LongReport_2_supplement.pdf", "LONG REPORT · supplement", BEFORE, "Long report · supplement", "report"),
    ("paper/brief.pdf", "LongReport_3_policy_brief.pdf", "LONG REPORT · policy brief", BEFORE, "Long report · policy brief", "report"),
    ("iclr/run_po1/latex/draft_v0.pdf", "ICLR_run1_round0_draft1.pdf", "RUN 1 · ROUND 0 (first draft of run 1) · draft 1 of 8",
     "Simulated reviews 3, 5, 3 (mean 3.67) · superseded", "Run 1 · Round 0", "iclr"),
    ("iclr/run_po2/latex/draft_v0.pdf", "ICLR_run2_round0_draft2.pdf", "RUN 2 · ROUND 0 (first draft of run 2) · draft 2 of 8",
     "Simulated reviews 5, 5, 5 (mean 5.0) · superseded", "Run 2 · Round 0", "iclr"),
    ("iclr/run_po2/latex/refined_v1.pdf", "ICLR_run2_round1_draft3.pdf", "RUN 2 · ROUND 1 · draft 3 of 8",
     "Simulated reviews 5, 5, 5 (mean 5.0) · superseded", "Run 2 · Round 1", "iclr"),
    ("iclr/run_po2/latex/refined_v2.pdf", "ICLR_run2_round2_draft4.pdf", "RUN 2 · ROUND 2 · draft 4 of 8",
     "Simulated reviews 5, 4, 5 (mean 4.67) · superseded", "Run 2 · Round 2", "iclr"),
    ("iclr/run_po2/latex/refined_v3.pdf", "ICLR_run2_round3_draft5.pdf", "RUN 2 · ROUND 3 · draft 5 of 8",
     "Simulated reviews 5, 5, 5 (mean 5.0) · superseded", "Run 2 · Round 3", "iclr"),
    ("iclr/run_po2/latex/refined_v4.pdf", "ICLR_run2_round4_draft6.pdf", "RUN 2 · ROUND 4 · draft 6 of 8",
     "Simulated reviews 5, 5, 5 (mean 5.0) · superseded", "Run 2 · Round 4", "iclr"),
    ("iclr/run_po2/latex/refined_v5.pdf", "ICLR_run2_round5_draft7.pdf", "RUN 2 · ROUND 5 · draft 7 of 8",
     "Simulated reviews 5, 5, 5 (mean 5.0) · superseded", "Run 2 · Round 5", "iclr"),
    ("iclr/run_po2/final_paper.pdf", "ICLR_run2_round6_draft8_FINAL.pdf", "RUN 2 · ROUND 6 · draft 8 of 8 · FINAL",
     "Simulated reviews 5, 5, 5 (mean 5.0) · wording corrected after the reviews", "Run 2 · Round 6 · FINAL", "iclr"),
]

# Where the labels go: the ICLR pages (US letter) have free space above the running header at 28 pt;
# the long report's pages (A4) have it above their first line at about 62 pt.
LAYOUT = {
    "iclr": dict(box=(2.5, 25), base1=12.5, base2=21.5, size1=9.5, other=18, ink=BLUE, edge=(0.12, 0.25, 0.55), fill=(0.90, 0.94, 1.0)),
    "report": dict(box=(22, 48), base1=33.5, base2=43.5, size1=10, other=40, ink=GREEN, edge=(0.10, 0.45, 0.30), fill=(0.90, 0.97, 0.93)),
}


def label(src, name, line1, line2, short, kind):
    L = LAYOUT[kind]
    doc = fitz.open(os.path.join(STUDY, src))
    for i, page in enumerate(doc):
        w = page.rect.width
        if i == 0:
            page.draw_rect(fitz.Rect(72, L["box"][0], w - 72, L["box"][1]), color=L["edge"], fill=L["fill"], width=0.8)
            w1 = fitz.get_text_length(line1, "hebo", L["size1"])
            w2 = fitz.get_text_length(line2, "helv", 7.5)
            page.insert_text(((w - w1) / 2, L["base1"]), line1, fontsize=L["size1"], fontname="hebo", color=L["ink"])
            page.insert_text(((w - w2) / 2, L["base2"]), line2, fontsize=7.5, fontname="helv", color=(0.2, 0.2, 0.2))
        else:
            ws = fitz.get_text_length(short, "hebo", 8)
            page.insert_text((w - 72 - ws, L["other"]), short, fontsize=8, fontname="hebo", color=L["ink"])
    doc.set_metadata({"title": line1})
    out = os.path.join(HERE, name)
    doc.save(out, garbage=3, deflate=True)
    print(f"{name}: {len(doc)} pages, {os.path.getsize(out) / 1e6:.2f} MB  <-  {src}")


if __name__ == "__main__":
    for v in VERSIONS:
        label(*v)
