# fig_pipeline_two_measurements: plan (planner + stylist)

Type: conceptual diagram, full width, drawn at printed size 5.5 x 3.23 in, every text element 8 pt DejaVu Sans.
Replaces run_po1 fig_pipeline (governance only); helpers and style reused from run_po1/plots/fig_pipeline/plot.py.

## Elements (12 boxes; numbers with log source)
Governance track (top, dark gray edges):
1. Governance: 24,032 collected; 9,577 screened in; 6,765 analyzed: 3,128 physical AI (#D55E00), 3,637 general AI (#0072B2). [Part A 3.1]
2. Supplement (green #009E73, dashed): 252 documents, chosen on purpose, kept apart. [Part A 3.2]
3. Open pass: 41,225 statements with verbatim quotes. [Part A 3.3]
4. One codebook (center, thick edge, light fill): 128 principles in 16 families, used for both tracks. [Part A 3.4]
5. Closed pass: every source coded on all 128 -> source-by-principle matrix. [Part A 3.3, 3.5]
Benchmark track (bottom, #CC79A7 edges):
6. Benchmarks: arXiv search, 4,259 candidates. [Part I 1 Flow counts]
7. Screening by two models: 202 benchmarks. [Part I 1; 199 both + 3 recall probe in caption]
8. Coding on the same 128, evidence quotes -> benchmark-by-principle matrix. [Part I design 3]
9. Testability: 3 models label each principle; 29 behaviorally testable. [Part I 9d]
Meeting point:
10. Demand (share of physical-AI sources stating each principle) against Measurement (benchmarks with a task, scenario or metric for it). [Part I design 5; notes.md definitions]
Checks band (light gray fill, no box edges for the four model checks):
11. One band, four columns: Re-coding (larger models, repeat run, quote checks) [A 3.7, I 9c]; Criterion check (published human coding of 200 guidelines; design only, Part J has no result) [J]; Sensitivity (codebook, weapons, machine kinds, label noise, error) [K A1-A5]; Second coder (mode labels, conflict labels) [L].
12. Human coders on own codes: prepared, not done (dashed gray, as in run_po1). [A.11, F]

## Connections
Governance -> open pass; supplement -> open pass (green dashed); open pass -> codebook; codebook -> closed pass, testability, benchmark coding (one trunk);
Benchmarks -> screening -> coding (pink); closed pass, testability, coding -> demand vs measurement. Checks band has no connectors (legibility); caption says what each check covers.
