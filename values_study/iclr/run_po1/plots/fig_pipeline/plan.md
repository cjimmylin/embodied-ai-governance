# fig_pipeline: plan (planner + stylist)

Type: conceptual diagram, drawn with matplotlib patches/arrows/text. Main text, full width, Section 3.
Printed size 5.5 in x <= 2.4 in; drawn at that size, all text 8 pt (DejaVu Sans), so 8 pt at print.

## Layout (four columns, read left to right; arrows give the order 1 -> 2 -> 3 -> 4 -> 5 -> matrix -> questions)

| Column | Content (top to bottom) |
|---|---|
| C1 sources | (1) Earlier collection -> (down) (2) Analysis set; below, separate dashed green box: purposive supplement |
| C2 open reading | (3) Open pass -> (down) (4) Codebook |
| C3 closed reading and checks | (7) Human validation (dashed grey, apart), (6) Audit, (5) Closed pass |
| C4 output | Six questions (top) <- (up) Matrix M (bottom) |

Arrows: 1 down to 2; 2 right to 3 (neutral); supplement right to 3 (green, dashed); 3 down to 4; 4 right to 5;
5 right to matrix; matrix up to questions; audit dotted to 3 (left) and 5 (down) = re-coding of both passes.
The human validation box has no arrow (not yet done).

## Elements, labels and sources in experimental_log.md

1. **Earlier collection**: 24,032 addresses; 2 independent automated screens; 9,577 included (union of screens);
   9,479 read. [Part A 3.1 "Where the sources come from", "This study's corpus", "Text"]
2. **Analysis set**: 6,765 sources = 3,128 physical AI (vermillion) + 3,637 general AI (blue). [Part A 3.1 "The main
   analysis set"; A.7.2 last paragraph]
   **Supplement** (green, dashed, flagged "chosen on purpose"): 252 documents added; labor, faith, Indigenous, civil
   society, advocacy. [Part A 3.2 "252 supplementary documents"; groups: labor, advocacy and practitioner bodies,
   Indigenous and Global South organizations, faith bodies; Table 2 civil society]
3. **Open pass** (claude-haiku-5-5): 41,225 statements from 6,029 sources; each with verbatim quote, mode,
   duty-bearer; 95.9% of quotes found verbatim. [Part A 3.3; A.4 model table; A.5 "Result"]
4. **Codebook**: embed with bge-small-en-v1.5; k-means 420 clusters (all statements) + 100 (thin-voice statements
   only); 520 clusters named, 322 coherent, 198 mixed; draft 118 principles -> review -> 128 principles in 16 families;
   held-out coverage test 0.34% unassigned. [A.6.1, A.6.2, A.6.3 "Draft result", A.6.4, A.6.5; Part A 3.4]
5. **Closed pass**: every source x 128 principles coded 0 absent / 1 present / 2 emphasized; 20,939 quotes, 96.4%
   verbatim. [Part A 3.3 "Second pass"; A.7.2]
   **Matrix**: M in {0,1,2}^(N x 128); closed layer (from 5) plus open layer (statements of 3 assigned to the
   codebook of 4). [Part A 3.5; A.7.1, A.7.2]
6. **Audit (re-coding)**: claude-sonnet-5-5 460 sources; claude-opus-5-5 100 sources; repeat run 300 sources; quote
   checks. [Part A 3.7 "Design", "Second pass"; A.4; A.9; A.9.8]. Labeled as model-model agreement (consistency),
   never as accuracy.
7. **Human validation** (dashed grey box): kit prepared: 640 positive codes, 120 sources, two coders per item;
   "prepared, not yet done". [Part A 3.7 last paragraph; A.11]
- **Six questions**: content, embodiment, voice, aggregation, firmness, conflict. [idea.md, "The matrix is built so
  that it can answer ..."]

No number is drawn that is not listed above. Nothing omitted from the outline's objective (see critic.json for any
wording compression).

## Style (stylist)

- White background, no title, no grid. DejaVu Sans 8 pt throughout (box titles 8 pt bold).
- Colours (paper-wide): physical AI #D55E00 (only the "3,128 physical AI" line); general AI #0072B2 (only the
  "3,637 general AI" line); supplement #009E73 (supplement box edge, its text, its arrow). Everything else #4D4D4D
  (boxes, arrows, text) or #999999 (human-validation box, dashed). Box fill white; rounded corners, 0.8 pt edges.
- Stage numbers in bold at the start of each box title.
- Text placed with a measured fit check in plot.py: the script fails if any text line exceeds its box.

## Final layout (after critic rounds; supersedes the column table above where they differ)

- C1 (1.27 in): 1 Collection; 2 Analysis set; green dashed Supplement. Elbow arrows from 2 (grey) and the supplement
  (green dashed) into 3.
- C2 (1.56 in): 3 Open pass over 4 Codebook.
- C3 (1.47 in): 6 Audit (top, dotted link to 3 and to 5), 5 Closed pass (middle, arrow from 4), 7 Human validation
  (bottom, dashed grey, no arrows; "prepared, not yet done" in #4D4D4D).
- C4 (0.81 in): Matrix M (arrow from 5) above Questions.
- Saved at exactly 5.5 x 2.38 in (no tight bbox, so no rescaling at print); plot.py fails if any text line comes
  within 0.02 in of a box edge or boxes overlap.
- Wording compressed to fit 8 pt: "independent" (screens) and the origin of the open layer (statements of 3 assigned to
  the codebook of 4) are carried by the caption, not the image. Abbreviated "N x 128, cells 0, 1, 2" stands for
  M in {0,1,2}^(N x 128) (a superscript would fall below 8 pt).
