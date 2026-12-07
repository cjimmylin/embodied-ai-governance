# fig_coverage_by_voice — plan

Source of every number: `raw_materials/experimental_log.md`, Part D, section B ("How much of what each
group expresses a short list of principles covers"), the coverage table (columns Sources, Pooled top 10,
Pooled top 20, Pooled top 30, Own top 10 inside pooled top 20, Rank correlation with pooled profile).
Supplement flag: Part A, Section 3.1, Table 2, column "Supplementary added" vs "Used for voice comparisons",
and Part D section B text ("labor, faith and Indigenous sources come almost entirely from the supplement").

## Encoding
- Horizontal dot-and-range chart, one row per group. x = coverage of the group's expressions (%), axis 15-70 %.
- Dot = coverage by pooled top-20 list. Horizontal bar = pooled top-10 coverage to pooled top-30 coverage.
- Rows: block 1 (aggregate groups, table order): All normative main sources, Physical-AI sources, General-AI
  sources. Thin separator line. Block 2: 15 voices sorted by pooled top-20 coverage, highest at top
  (tie Intergovernmental / Academia at 43.9% kept in table order).
- Row label: group name + number of normative sources in parentheses (column "Sources").
- Right-hand text columns: "own top 10 in pooled top 20" (k of 10) and "rank corr. with pooled".
- Supplement flag: voices whose sources come mostly from the purposive supplement (supplementary added /
  used: professional body 15/24, civil society 77/117, labor 80/81, faith 43/43, Indigenous 20 added / 19
  used) are drawn in green #009E73 (marker, range, label text, right-column text), the label carries an
  asterisk, and a light green band (alpha ~0.12) sits behind the row. In-figure note under the plot:
  "* Mostly from the purposive supplement: these rows describe documents collected on purpose, not a sample."
- Hatch from the outline replaced by the green background band (hatching a thin range bar is unreadable at
  this size); the flag is still visible by three channels (colour, asterisk, band).

## Data (exact copy, Part D section B table)
| Group | Sources | Top10 | Top20 | Top30 | Own top10 in pooled top20 | Rank corr | colour |
|---|---|---|---|---|---|---|---|
| All normative main sources | 5,279 | 26.7 | 45.4 | 58.2 | 10 of 10 | 1.00 | #4D4D4D |
| Physical-AI sources | 2,018 | 20.5 | 37.3 | 48.0 | 9 of 10 | 0.85 | #D55E00 |
| General-AI sources | 3,261 | 30.5 | 50.5 | 64.5 | 10 of 10 | 0.92 | #0072B2 |
| Industry | 136 | 31.1 | 54.9 | 68.0 | 9 of 10 | 0.91 | #4D4D4D |
| Standards body | 29 | 27.4 | 52.7 | 62.4 | 10 of 10 | 0.78 | #4D4D4D |
| News media | 48 | 31.3 | 50.4 | 62.8 | 8 of 10 | 0.79 | #4D4D4D |
| Other | 44 | 29.6 | 49.2 | 60.6 | 10 of 10 | 0.81 | #4D4D4D |
| Regulator | 483 | 26.7 | 48.5 | 59.6 | 9 of 10 | 0.85 | #4D4D4D |
| Government | 2,499 | 26.9 | 45.7 | 58.8 | 10 of 10 | 0.98 | #4D4D4D |
| Intergovernmental | 727 | 25.3 | 43.9 | 58.3 | 10 of 10 | 0.94 | #4D4D4D |
| Academia | 1,152 | 26.8 | 43.9 | 54.7 | 9 of 10 | 0.84 | #4D4D4D |
| Professional body* | 24 | 26.3 | 43.8 | 53.5 | 10 of 10 | 0.75 | #009E73 |
| Think tank | 87 | 26.2 | 43.3 | 56.7 | 10 of 10 | 0.92 | #4D4D4D |
| Multistakeholder | 40 | 23.2 | 40.8 | 55.1 | 10 of 10 | 0.90 | #4D4D4D |
| Indigenous* | 19 | 20.1 | 38.2 | 46.4 | 4 of 10 | 0.61 | #009E73 |
| Civil society* | 117 | 19.3 | 36.6 | 46.1 | 8 of 10 | 0.67 | #009E73 |
| Faith* | 43 | 22.3 | 35.0 | 41.4 | 5 of 10 | 0.36 | #009E73 |
| Labor* | 81 | 17.8 | 32.3 | 38.6 | 4 of 10 | 0.50 | #009E73 |

Optional annotation (general-AI top-20 list covers physical-AI sources 35.1% vs general-AI sources 50.9%,
same table, column "General-AI top 20"): not drawn — no room at 3.2 in without crowding; carried in the caption.

## Style
- 5.5 in x ~3.2 in, DejaVu Sans, ticks/labels 8 pt, white background, light vertical grid (#E5E5E5, 0.5 pt),
  no title. Small manual key above the panel: dot = "pooled top 20", bar = "pooled top 10 to top 30".
- Neutral rows #4D4D4D; physical AI #D55E00; general AI #0072B2; supplement #009E73. All markers filled.

## Revisions after critique
- Aggregate row labels shortened to "All normative main", "Physical AI", "General AI" (figure wording rule), each
  with its normative-source count.
- Layout fixed in figure inches so the tight-cropped PNG is exactly 5.5 in wide (pad_inches=0.03): all text 8 pt
  at printed size. Final size 5.5 x 3.14 in.
- Column headers stacked on four lines; key split into "pooled top 20" (dot) and "top 10 to top 30" (bar).
- Footnote: "* Mostly from the purposive supplement: documents collected on purpose, not a sample."
