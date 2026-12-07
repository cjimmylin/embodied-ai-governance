# fig_voice_balanced_ranks: plan

## Source
All numbers come from `raw_materials/experimental_log.md`, Part D ("Analyses added for the conference paper"),
section C ("Pooled ranking against a ranking in which every voice weighs the same", log lines ~845-855) and its
"Caveats" list (line ~859). No other part of the log supplies a number drawn here.

## Planner: chart type and channels
Slope chart (appendix figure, full text width 5.5 in, about 6.3 in tall).
- Left vertical axis (x = 0): pooled rank, 1 at top, 128 at bottom.
- Right vertical axis (x = 1): voice-balanced rank, same scale.
- One line per principle from (0, pooled rank) to (1, voice-balanced rank); dots at both ends.
- Hue: group (largest gains vs largest losses when voices are balanced).
- Labels: gains labelled on the LEFT (at their pooled-rank end), losses on the RIGHT (at their voice-balanced end).
  Each label = principle name (wrapped, never reworded) + "pooled -> balanced" ranks.

### Data points (Part D, section C, "Largest gains in rank when voices are balanced")
| Principle | Pooled | Voice-balanced |
|---|---|---|
| Free, prior and informed consent | 126 | 72 |
| Indigenous data sovereignty | 124 | 70 |
| Indigenous participation and treaty partnership | 122 | 69 |
| Participatory co-design with affected people | 61 | 26 |
| AI use faithful to religious teaching | 123 | 91 |
| Well-being before profit and efficiency | 89 | 60 |
| Protect jobs against automation | 110 | 84 |
| Worker consultation on workplace AI | 88 | 63 |
| Worker data rights and monitoring limits | 109 | 85 |
| Respect for human dignity | 51 | 29 |

### Data points (Part D, section C, "Largest losses")
| Principle | Pooled | Voice-balanced |
|---|---|---|
| Prevent catastrophic AI risks | 73 | 110 |
| Military advantage from AI and robots | 81 | 114 |
| Dedicated law for autonomous machines | 60 | 86 |
| Mandatory insurance | 87 | 113 |
| Drones must not endanger people | 98 | 123 |
| Uniform national rules | 93 | 118 |
| Testing permits and sandboxes | 33 | 54 |
| Authorization, licensing and registration | 38 | 58 |
| National technological and data sovereignty | 29 | 48 |
| Innovation-friendly, proportionate regulation | 25 | 44 |

### Annotation block (Part D, section C)
- Spearman correlation of the two rankings over 128 principles: 0.92.
- Shared principles: top 10: 9; top 20: 18; top 30: 24.
- Government and academia: 66% of the pooled set, 13% of the voice-balanced one.
- Set: 5,529 normative sources (main corpus plus supplement), 15 voices weighted equally.

### Not drawn
- The other 108 principles: the log gives no per-principle ranks for them, so they are omitted (no estimate).

## Stylist
- Font DejaVu Sans; all text 8-9 pt at printed size; figure drawn at 5.5 in wide (final width), so no scaling down.
- Colours: gains #CC79A7, losses #999999 (lines/dots/leaders); labels black; group header for losses, axes and
  annotations #4D4D4D.
  Green (#009E73) NOT used for gains: the log (Part C 4.8, Table 6) shows only some of the gaining principles
  (free, prior and informed consent; Indigenous data sovereignty; worker monitoring limits) are carried largely by thin
  voices; for others (respect for human dignity, well-being before profit, participatory co-design) the log does not
  attribute the gain to thin voices, and Part D section C itself makes no such attribution. Vermillion and blue are
  reserved for physical AI / general AI and are not used.
- White background, no title, no grid; thin light lines at ranks 1 and 128 only, rank numbers 1 and 128 at the axis ends
  (interior tick numbers collided with the slopes; every label carries its exact pair of ranks).
- Figure drawn at 5.44 x 6.3 in with 0.03 in padding: rendered PNG is exactly 5.5 in wide (1650 px at 300 dpi), so
  8 pt in the script is 8 pt in print. Labels wrapped by measured width (1.83 in per side), words never changed.
- Direct labels; group headers above each label column in group colour replace a legend.
- Labels spread vertically with leader lines; no two labels overlap.
