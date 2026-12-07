# fig_embodiment_families: plan (planner + stylist)

## Source
All numbers: `raw_materials/experimental_log.md`, Part D, section A ("Physical-AI against general-AI sources,
with and without adjustment"), family table (log lines 784-800) and the bullet under it (line 803).
Sample: 5,279 normative main sources (2,018 physical AI, 3,261 general AI); adjusted for voice, region, period,
document form, language, log text length; SEs clustered by issuing organisation (log line 782).

## Encoding
- One row per family (16). y = family; x = odds ratio (physical-AI vs general-AI sources), log scale,
  ticks 0.25, 0.5, 1, 2, 4; dashed vertical reference line at 1.
- Two markers per row, same contrast: unadjusted (grey #999999, upper offset) and adjusted
  (black #000000, lower offset), each with its 95% CI as a horizontal line.
- Fill: filled = q < 0.05, open (white face, series-coloured edge) = not significant.
  - Adjusted: from the "q adjusted" column.
  - Unadjusted: the table gives no unadjusted q column; significance before adjustment is taken from the
    log's own statement under the table (line 803): "12 of 16 differ before adjustment ... Families that
    differ before adjustment and not after: Human control and oversight; Regulatory approach and legal
    frameworks. Families that differ only after adjustment: Accountability, liability and redress; Care,
    education and protected groups." Derivation: before-set = after-set (the 12 families with q adjusted
    < 0.05 in the table) minus {Accountability, Care} plus {Human control, Regulatory approach} = 12
    families, matching "12 of 16". Not significant before adjustment: Accountability, Work, Care,
    Environment (their unadjusted CIs, 0.90-1.27, 0.79-1.11, 0.65-1.00, 0.65-1.08, all reach 1).
    No unadjusted q value is drawn or estimated; only this yes/no status.
- Rows sorted by adjusted OR, largest at top. Ties at 0.27 (Dignity, Fairness, Privacy) are broken by the
  table order (Dignity, Fairness, Privacy, top to bottom) -- purely a layout choice.
- Right text column: physical share (vermillion) "vs" general share (blue), copied from the table.
- Direction labels above the axes: "more often in general-AI sources" (left, blue #0072B2) and
  "more often in physical-AI sources" (right, vermillion #D55E00); very light shading of the two half-planes
  in the same colours.

## Family short names
The log has no formal short-name table; short names are the log's own short forms in its results prose
(log line 577, Section 4.2; and line 643): safety; peace, security and the use of force; assurance and
enforcement mechanisms; regulatory approach; human control; accountability and liability; work and economic
justice; care and education; the environment; fairness and inclusion; privacy and data; democracy and
participation; innovation, skills and public goals; human dignity and ethics; transparency; sovereignty and
global justice. Capitalised first letter in the figure.

## Data points (exact copies, log lines 785-800), sorted by adjusted OR (top to bottom)
| Short name | Phys | Gen | OR unadj (95% CI) | OR adj (95% CI) | q adj | unadj sig | adj sig |
|---|---|---|---|---|---|---|---|
| Peace, security and the use of force | 27.4% | 13.9% | 2.34 (1.96-2.79) | 3.29 (2.52-4.29) | 5e-18 | yes | yes |
| Safety | 65.3% | 51.5% | 1.77 (1.51-2.08) | 1.71 (1.45-2.01) | 4e-10 | yes | yes |
| Assurance and enforcement mechanisms | 62.6% | 55.2% | 1.36 (1.16-1.59) | 1.52 (1.27-1.82) | 1.1e-05 | yes | yes |
| Human control | 37.2% | 31.8% | 1.27 (1.08-1.50) | 1.02 (0.86-1.22) | 0.93 | yes | no |
| Environment | 19.9% | 22.8% | 0.84 (0.65-1.08) | 1.01 (0.81-1.25) | 0.99 | no | no |
| Regulatory approach | 46.8% | 40.9% | 1.27 (1.10-1.47) | 1.00 (0.83-1.21) | 0.99 | yes | no |
| Work and economic justice | 21.5% | 22.7% | 0.94 (0.79-1.11) | 0.80 (0.65-0.99) | 0.054 | no | no |
| Sovereignty and global justice | 33.2% | 39.9% | 0.75 (0.64-0.88) | 0.78 (0.65-0.93) | 0.0071 | yes | yes |
| Accountability and liability | 41.3% | 39.7% | 1.07 (0.90-1.27) | 0.74 (0.62-0.87) | 0.00048 | no | yes |
| Care and education | 12.3% | 14.9% | 0.81 (0.65-1.00) | 0.59 (0.48-0.73) | 1.1e-06 | no | yes |
| Transparency | 38.5% | 47.6% | 0.69 (0.59-0.81) | 0.49 (0.41-0.59) | 1.1e-14 | yes | yes |
| Democracy and participation | 32.7% | 50.4% | 0.48 (0.41-0.56) | 0.38 (0.32-0.44) | 1.8e-29 | yes | yes |
| Innovation, skills and public goals | 59.2% | 81.0% | 0.34 (0.29-0.40) | 0.38 (0.32-0.45) | 4e-27 | yes | yes |
| Human dignity and ethics | 50.3% | 63.8% | 0.57 (0.48-0.68) | 0.27 (0.23-0.33) | 1.6e-39 | yes | yes |
| Fairness and inclusion | 28.0% | 50.3% | 0.38 (0.32-0.46) | 0.27 (0.23-0.32) | 8.1e-45 | yes | yes |
| Privacy and data | 29.3% | 49.8% | 0.42 (0.34-0.51) | 0.27 (0.23-0.33) | 8.1e-45 | yes | yes |

Tie at 0.38 (Democracy, Innovation): table order kept (Democracy above Innovation).

## Style (final, after critic rounds)
- DejaVu Sans 8 pt for every text element; drawn at printed size: figure canvas 5.5 x 3.3 in, saved with a
  tight box (pad 0.03 in) to 5.42 x 3.14 in, so at 5.5 in printed width all text is >= 8 pt.
- White background, no title, light vertical grid at the ticks, no top/right/left spines, dashed reference
  line at OR = 1.
- Series: unadjusted #999999 (upper of the pair), adjusted #000000 (lower); CI as a 1 pt line; marker 4.2 pt,
  filled if q < 0.05, white-filled with series-coloured edge otherwise.
- Physical/general colours only for: the two direction labels above the axes (left, blue:
  "<- more often in general-AI sources"; right, vermillion: "more often in physical-AI sources ->"), very
  light (alpha 0.06) shading of the two half-planes, and the share column (physical AI, % in #D55E00;
  general AI, % in #0072B2; column headers placed under the column, at the level of the x tick labels,
  to avoid colliding with the direction labels; "%" moved into the header to keep the column narrow).
- Compact legend in the empty upper-left of the axes: unadjusted, adjusted, "open: q >= 0.05".
- x label "Odds ratio (95% CI, log scale)"; ticks 0.25, 0.5, 1, 2, 4; x range 0.2 to 5.
