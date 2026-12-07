# fig_family_contrasts_checks -- plan (planner + stylist)

Forest plot, one row per family (16). x = adjusted odds ratio, physical-AI against general-AI sources (log scale,
reference line at 1, direction labels). y = family. Three markers per row, offset vertically:
(i) as estimated -- filled circle, black; (ii) physical-AI-specific principles left out of the family indicator --
square, #4D4D4D; (iii) without weapons and defense sources -- triangle, #999999. Whiskers = 95% CI.
Filled marker if q < 0.05 (BH), open (white face) if q >= 0.05.
Rows sorted by (i) OR, highest at top (ties broken by the log table order).
Plain-text notes in a right-hand column next to the two contrasts that do not survive (safety, peace).

## Data (copied from experimental_log.md)
(i): Part K, A2 table "all physical vs all general" (identical to Part D A, adjusted; and to Part K A1 "OR full").
(ii): Part K, A1 table "Family-level adjusted odds ratios ... with and without the physical-AI-specific principles", "OR non-specific".
(iii): Part K, A2 table "(i) without weapons and defence" (1,499 physical, 3,108 general).
All intervals present in the log; annex not needed.

| Family | (i) OR (CI) q | (ii) OR (CI) q | (iii) OR (CI) q |
|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 0.27 (0.23-0.33) 1.6e-39 | 0.27 (0.23-0.33) 4.4e-39 | 0.24 (0.20-0.31) 2.2e-34 |
| Safety of people and reliability of machines | 1.71 (1.45-2.01) 4e-10 | 0.95 (0.80-1.13) 0.55 | 1.83 (1.52-2.21) 4.2e-10 |
| Human control and oversight | 1.02 (0.86-1.22) 0.93 | 0.89 (0.74-1.06) 0.21 | 0.87 (0.70-1.08) 0.23 |
| Accountability, liability and redress | 0.74 (0.62-0.87) 0.00048 | 0.66 (0.55-0.78) 2.1e-06 | 0.66 (0.53-0.81) 0.00013 |
| Transparency and explainability | 0.49 (0.41-0.59) 1.1e-14 | 0.49 (0.41-0.59) 1.3e-14 | 0.49 (0.40-0.61) 3.7e-11 |
| Fairness, inclusion and non-discrimination | 0.27 (0.23-0.32) 8.1e-45 | 0.25 (0.21-0.30) 4.4e-52 | 0.30 (0.24-0.36) 8.8e-31 |
| Privacy, data and surveillance | 0.27 (0.23-0.33) 8.1e-45 | 0.23 (0.20-0.28) 1.2e-56 | 0.33 (0.27-0.40) 2e-27 |
| Work and economic justice | 0.80 (0.65-0.99) 0.054 | 0.80 (0.65-0.99) 0.054 | 0.91 (0.71-1.17) 0.47 |
| Care, education and protected groups | 0.59 (0.48-0.73) 1.1e-06 | 0.53 (0.43-0.66) 2.1e-08 | 0.69 (0.55-0.87) 0.002 |
| Peace, security and the use of force | 3.29 (2.52-4.29) 5e-18 | 1.36 (1.06-1.75) 0.022 | 0.68 (0.48-0.95) 0.03 |
| Democracy, participation and who decides | 0.38 (0.32-0.44) 1.8e-29 | 0.38 (0.32-0.44) 1.5e-29 | 0.43 (0.36-0.52) 4.5e-18 |
| Sovereignty, global justice and plural worldviews | 0.78 (0.65-0.93) 0.0071 | 0.78 (0.65-0.93) 0.0085 | 0.64 (0.52-0.80) 9.3e-05 |
| Environment and sustainable development | 1.01 (0.81-1.25) 0.99 | 0.80 (0.64-1.00) 0.054 | 1.47 (1.16-1.87) 0.0021 |
| Innovation, knowledge, skills and public goals | 0.38 (0.32-0.45) 4e-27 | 0.30 (0.25-0.35) 4e-42 | 0.51 (0.42-0.61) 1e-11 |
| Regulatory approach and legal frameworks | 1.00 (0.83-1.21) 0.99 | 0.80 (0.67-0.96) 0.022 | 1.09 (0.87-1.36) 0.47 |
| Assurance and enforcement mechanisms | 1.52 (1.27-1.82) 1.1e-05 | 1.52 (1.27-1.82) 1.2e-05 | 1.89 (1.54-2.34) 5.2e-09 |

## Style
House colors (black/#4D4D4D/#999999 for the three estimates, physical #D55E00 only for the "less/more often in
physical-AI sources" direction labels), DejaVu Sans, all text >= 8 pt at 5.5 in width (figure drawn at 5.5 in),
light vertical grid, no chart junk, legend above the axes. Deviation from outline: no share columns (width), and
grayscale colors per orchestrator's house-style brief.
