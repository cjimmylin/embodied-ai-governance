# fig_machine_kinds: plan (planner + stylist)

Source: experimental_log.md, Part K, A2, table "Compact view, adjusted odds ratios (* q < 0.05 within subset)"
(log lines ~2347-2366). Values copied exactly; `*` = q < 0.05 within subset (BH within row, 16 families).

## Encoding
- Annotated heatmap. Rows (15): two aggregate rows, a separator gap, then 13 kinds of machine in the log's order (by n).
  Row label = readable name; n of normative physical-AI sources in a separate right-aligned "n" column.
- Columns (10), log order: Fairness, Privacy, Transparency, Dignity and ethics, Participation, Safety,
  Peace, security, force, Assurance mechanisms, Human control, Accountability. Labels on top, rotated 45 deg.
- Cell color: log(OR) on a diverging map #0072B2 (OR < 1, lower in physical-AI sources) -> light gray #F2F2F2 (OR = 1)
  -> #D55E00 (OR > 1); clipped at OR 1/8 and 8 (log2 -3..3). Colorbar below with ticks 1/8,1/4,1/2,1,2,4,8 (">=8" / "<=1/8").
- Cell text: the OR exactly as in the log (2 decimals; 107.42 printed in full).
  Significant (q < 0.05): bold, full-strength fill. Not significant: regular weight, fill blended 55% toward white,
  text mid-gray. Caption states this.
- Text white on dark fills.

## Data (OR, * = q<0.05)
| row | n | Fair | Priv | Transp | Dign | Particip | Safety | Peace | Assur | HumCtrl | Acct |
| All physical-AI sources | 2018 | 0.27* | 0.27* | 0.49* | 0.27* | 0.38* | 1.71* | 3.29* | 1.52* | 1.02 | 0.74* |
| Without weapons and defense | 1499 | 0.30* | 0.33* | 0.49* | 0.24* | 0.43* | 1.83* | 0.68* | 1.89* | 0.87 | 0.66* |
| Robots in general | 677 | 0.37* | 0.32* | 0.57* | 0.63* | 0.44* | 1.32 | 2.47* | 1.01 | 0.92 | 0.82 |
| Road vehicles | 584 | 0.42* | 0.41* | 0.81 | 0.30* | 0.71* | 2.40* | 1.11 | 2.64* | 1.47* | 1.25 |
| Drones | 564 | 0.16* | 0.30* | 0.37* | 0.23* | 0.37* | 1.96* | 8.06* | 1.75* | 0.84 | 0.64* |
| Autonomous weapons | 363 | 0.23* | 0.13* | 0.52* | 0.61* | 0.26* | 1.59* | 107.42* | 0.77 | 1.65* | 1.33 |
| Care robots | 242 | 0.57* | 0.67 | 0.60* | 2.42* | 1.25 | 1.66* | 1.00 | 1.07 | 1.07 | 0.73 |
| Industrial arms | 189 | 0.21* | 0.19* | 0.40* | 0.38* | 0.42* | 1.47 | 1.09 | 1.54* | 0.59* | 0.58* |
| Companion robots | 183 | 0.48* | 0.70 | 0.58* | 3.45* | 0.67 | 1.00 | 0.44 | 0.53* | 0.68 | 0.63* |
| Humanoids | 176 | 0.35* | 0.39* | 0.36* | 1.22 | 0.49* | 1.13 | 1.75 | 0.97 | 0.64 | 0.63 |
| Surgical robots | 162 | 0.64 | 0.64 | 0.96 | 0.99 | 0.78 | 2.33* | 1.52 | 2.05* | 1.49 | 1.53 |
| Service robots | 156 | 0.34* | 0.66 | 0.48* | 0.79 | 0.72 | 1.27 | 0.59 | 1.49 | 0.54* | 0.56* |
| Collaborative robots (cobots) | 130 | 0.17* | 0.17* | 0.52* | 0.49* | 0.48* | 2.25* | 0.61 | 1.40 | 0.78 | 0.42* |
| Maritime or rail | 113 | 0.23* | 0.21* | 0.58* | 0.36* | 0.56* | 1.15 | 5.64* | 2.05* | 1.70 | 0.71 |
| Household robots | 101 | 0.19* | 0.54 | 0.62 | 1.07 | 0.52* | 1.66 | 0.75 | 1.00 | 0.54* | 0.64 |

Note: row 2 compares with 3,108 general-AI sources (defense-sector general-AI sources dropped), per log A2 (i).

## Style
White background, DejaVu Sans, all text >= 8 pt at 5.5 in printed width (figure built at exactly 5.5 in wide), no grid,
thin white cell borders, American spelling ("defense"). Reserved hues only #0072B2 / #D55E00 via the diverging map.

## Final layout (after critic rounds)
Figure 5.5 x 5.6 in, saved tight at 5.47 in wide (8 pt text stays >= 8 pt when printed at 5.5 in). Column labels vertical;
force column 1.38x wider so "107.42" fits; non-significant cells: fill blended 60% toward white, regular-weight gray text;
significant: bold, black or white text by fill luminance. Colorbar below the grid with direction labels.
