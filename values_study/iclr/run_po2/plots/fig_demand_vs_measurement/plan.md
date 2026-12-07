# Plan: fig_demand_vs_measurement

Source of every value: experimental_log.md, Part I, table "All behaviorally testable (strict) principles (29):
governance demand and benchmarks under each rule" (lines ~2090-2122). Concentration box: log Part I
"Concentration under each rule" (both coders 491 codes, 398 safety, 81.1%) and annex Part I
"5. Concentration, strict intersection" ("Number of principles accounting for half of all codes: 2").

Supersedes outline items: the outline said 4 principles lack an any-coder count; the log table above now gives all 29,
so every row has both marks and no caption caveat about missing values is needed. Sonnet/Haiku counts are not drawn:
by construction both-coders <= each single coder <= any coder, so the drawn range contains them.
Lifecycle testing and monitoring and the assurance family: not in the strict set, not drawn.

## Layout
One row per principle (29), sorted by physical-AI demand, descending (table order). Shared y.
- Left panel: horizontal bar = share of 2,018 normative physical-AI sources (#D55E00); thin vertical tick
  = share of general-AI sources (#0072B2). x 0-40%.
- Right panel: benchmarks of 202, square-root x axis (ticks 0, 5, 25, 50, 100, 200). Filled circle = both coders
  (#CC79A7), open circle = any coder (#CC79A7 edge), thin line between. Printed count at right: "both-any"
  or single value when equal. Zeros (any coder = 0): gray band (#999999, alpha) across both panels + bold label;
  1-4 under any coder: lighter band, label "almost none" grouping in legend.
- Concentration box in empty lower right of right panel.
- Legend above panels. DejaVu Sans, all text >= 8 pt, figure 5.5 in wide.

## Data (principle | phys % | gen % | Sonnet | Haiku | both | any)
safe and robust AI 37.2 39.1 189 186 181 194
cybersecurity of AI and machines 25.9 23.7 26 28 23 31
operate within defined conditions 17.6 1.3 33 17 12 38
non-discrimination and bias prevention 17.3 34.2 7 10 6 11
explainable AI decisions 15.0 21.3 10 12 5 17
physical safety of people near machines 13.7 0.9 99 88 75 113
compliance with international humanitarian law 11.6 0.4 1 1 1 1
respect for human dignity 11.3 8.4 0 1 0 1
privacy around robots, vehicles and drones 11.2 0.9 11 9 7 14
meaningful human control over force 11.0 0.7 0 0 0 0
fail-safe fallback to safe state 10.8 1.3 35 29 20 46
human can take back control 10.7 0.5 2 2 2 2
preserve human autonomy 10.6 12.7 3 4 2 5
ethics built into machine behavior 10.0 2.0 47 55 41 61
emergency stop 9.9 2.5 1 4 1 4
human makes the final decision 9.8 15.8 1 1 1 1
automated vehicles safer than human drivers 8.9 0.2 31 46 28 50
drones must not endanger people 8.4 0.0 4 5 4 6
safety of self-learning machines 7.9 3.4 12 18 8 22
honest, respectful social robots 5.3 1.2 14 9 6 17
disclose AI interaction and content 5.0 16.6 0 0 0 0
no machine decision to kill 5.0 0.2 0 0 0 0
protect democracy and information integrity 4.7 13.2 0 0 0 0
dignity and consent of care recipients 4.7 0.7 2 2 1 3
priority for vulnerable road users 3.5 0.0 40 27 24 43
accessible automated vehicles 2.6 0.2 0 0 0 0
right to a human alternative 1.7 3.6 0 0 0 0
no sexual abuse imagery or deepfakes 1.1 4.1 1 0 0 1
religious ministry stays human 0.0 0.0 0 0 0 0

## Stylist (final)
House colors: physical AI #D55E00 bars, general AI #0072B2 ticks, benchmarks #CC79A7, grays #4D4D4D (text/axes),
#999999 (box edge), bands #BDBDBD (no benchmark, any coder) and #E6E6E6 (1-4, any coder). DejaVu Sans, every text
element 8 pt; figure built at 5.5 in wide (rendered PNG 5.46 x 5.63 in, so printed at \textwidth it is not scaled
down). Row labels in sentence case, American spelling ("behavior"). Zero rows: black label, dark band, open gray
marker at 0 plus bold "none". Count labels "both-any" placed by point offsets; >70 placed left of the range.
Legend top left (2 columns); concentration box (both-coders rule) top right. Light x grid only.
"Any coder" = Sonnet or Haiku (all 202) or Opus (random 60) codes the principle (log line ~1994).
Data check: script compared all 29 rows of plot.py to the log table: all match.
