# Plan: fig_force_and_tensions

Main text, Section 4.3. Plot (statistical), two panels side by side, full text width 5.5 in x ~2.8 in.
All numbers copied from `raw_materials/experimental_log.md`; sources cited per element.

## Panel (a): hardness by voice (left, ~45% of width)

Horizontal bar chart. y = voice (ten voices, ordered by hardness, highest at top); x = percent.
Bar = hardness (share of binding obligations among obligations, commitments, recommendations and
value statements; first/open reading). Source: Part C 4.9 "Who binds and who is bound"
(same values in Part H Table 11c, column Binding; n = normative sources, Table 11c / Table 2).

| Voice | Hardness | n (Table 11c) | Mostly supplement? (Table 2) |
|---|---|---|---|
| Regulators | 30% | 483 | no |
| Governments | 20% | 2,499 | no |
| Intergovernmental | 19% | 727 | no |
| Indigenous | 7.5% | 19 | yes (all 19 from supplement; main set 0) |
| Standards bodies | 5.9% | 29 | no |
| Industry | 2.4% | 136 | no |
| Civil society | 1.8% | 117 | yes (77 of 117 supplementary) |
| Academia | 0.6% | 1,152 | no |
| Labor | 0.4% | 81 | yes (80 of 81) |
| Faith | 0% | 43 | yes (43 of 44 total; 1 main) |

Only the ten voices that 4.9 names are drawn (outline). Table 11c also gives think tank 0%, professional
body 2.3%, multistakeholder 0.3%, news media 0%, other 11%; these are left out per the outline.

Vertical reference lines (4.9 "Obligations"): overall 16% (neutral #4D4D4D, dashed), physical-AI sources
21% (#D55E00), general-AI sources 12% (#0072B2); direct labels at top of the lines.

Overlay marker (diamond, #4D4D4D filled) for share of the voice's sources that ask for binding law over
self-regulation (4.9 same paragraph): civil society 53%, Indigenous 42%, labor 36%. Direct label
"asks for binding law (% of sources)". Value labels at the end of each bar (hardness) and next to each diamond.

Supplement-based voices (Indigenous, civil society, labor, faith): bar in green #009E73 and asterisk after
the name; key text "* mostly from the purposive supplement". Other bars neutral #999999.

## Panel (b): how named value conflicts are settled (right, ~55% of width)

Source: Part C 4.10 "How are tensions resolved?" (main-corpus sources); Part H "Tensions and gaps: summary"
for the n of the physical/general comparison.

Three stacked rows sharing panel (b):
1. Single 100% stacked horizontal bar, all named value conflicts: balance or conditional 63% (#999999,
   black label inside), left open 14% (white with #999999 hatching, label below), one side prevails = the rest
   (#4D4D4D, white two-line label inside). The log gives no single
   number for "the rest" in 4.10 (Part H gives first prevails 6% and second prevails 18%, which sum with the
   others to 101% by rounding), so the segment fills the remainder and is labelled "one side prevails" without
   a number.
2. Dot chart, outcome in settled tensions for four principles (4.10):
   innovation gives way 75%; military advantage gives way 88%; safe and robust AI gives way 61%;
   respect for human rights prevails 83%. Header "share of the principle's settled tensions"; one row per
   principle, label "<principle> gives way|prevails" above a 0-100 track; filled down-triangle (gives way) or
   up-triangle (prevails), #4D4D4D, value printed right of the marker; no axis (direct labels). No conversion
   between "gives way" and "prevails" (no derived numbers).
3. Pair of horizontal bars: in the 15 most frequent family pairs, share of tensions in which one side prevails:
   physical AI 29% (n = 1,295 tensions, #D55E00), general AI 19% (n = 2,009 tensions, #0072B2).
   (4.10; n from Part H.) Header "one side prevails, top 15 family pairs"; labels "29%  physical AI (n = 1,295)".

Annotation (two lines, between the dot chart and the bars): "innovation is a party to 2,294 of 4,860 coded tensions" (4.10).

No significance tests are reported for these comparisons in the log, so no open markers and no CIs.
No claim beyond the numbers; the log's caveat that resolution/stance is a weaker field goes in the caption.

## Style (house style)
DejaVu Sans; 8 pt ticks and labels, 9 pt panel letters (bold) at top left; white background; no title;
x grid thin light (#E6E6E6) or none; spines top/right off; direct labels instead of legends.
Physical #D55E00, general #0072B2, supplement #009E73, neutral #4D4D4D/#999999 only.
Rendered at 5.5 x 2.8 in, dpi 300.

## Layout (final)
Axes placed in inches on a 5.5 x 2.8 in canvas: panel (a) axes at x 1.02-2.64 in (voice names to its left);
panel (b) a free canvas at x 2.90-5.40 in (x in %, y in inches). Reference-line labels for (a) are stacked above
the bars, each line stopping at its own label. Rendered PNG is 5.51 x 2.84 in at 300 dpi (bbox tight).
