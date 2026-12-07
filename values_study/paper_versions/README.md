# Every version of the papers, labelled

Labelled copies of the long report and of each draft of the conference paper. Each copy has a banner on its first
page and a short label at the top right of every other page, so a printed or forwarded page still says which
version it is. The originals are unchanged; `make_labelled_copies.py` makes these copies from them.

The review scores are from three simulated (model) reviewers per round. They steered the revision and are not
predictions of real reviews.

## Long report (written before the conference-paper runs; no review rounds)

| Labelled copy | Pages | What it is | Original |
|---|---|---|---|
| `LongReport_1_main_report.pdf` | 47 | "Many voices, one machine": the map of values and principles in the governance of physical AI | `../paper/paper.pdf` |
| `LongReport_2_supplement.pdf` | 130 | Methods in detail, tables of results, the codebook | `../paper/supplement.pdf` |
| `LongReport_3_policy_brief.pdf` | 7 | Policy brief | `../paper/brief.pdf` |

## Conference paper (ICLR format): two runs, eight drafts

Run 1 produced one draft. Run 2 started again with the benchmark audit added and went through six rounds of
review and revision.

| Labelled copy | Run and round | Pages | Simulated reviews | What was new | Original |
|---|---|---|---|---|---|
| `ICLR_run1_round0_draft1.pdf` | Run 1, round 0 | 67 | 3, 5, 3 | Governance sources only; no benchmark audit | `../iclr/run_po1/latex/draft_v0.pdf` |
| `ICLR_run2_round0_draft2.pdf` | Run 2, round 0 | 113 | 5, 5, 5 | Restart: sources compared against 202 benchmarks | `../iclr/run_po2/latex/draft_v0.pdf` |
| `ICLR_run2_round1_draft3.pdf` | Run 2, round 1 | 124 | 5, 5, 5 | Checks on the principles that no benchmark measures; scope of the untested principles | `../iclr/run_po2/latex/refined_v1.pdf` |
| `ICLR_run2_round2_draft4.pdf` | Run 2, round 2 | 145 | 5, 4, 5 | Reframed around four safeguards that binding rules require | `../iclr/run_po2/latex/refined_v2.pdf` |
| `ICLR_run2_round3_draft5.pdf` | Run 2, round 3 | 87 | 5, 5, 5 | Second reading (a scored response against performance only); pilot test suite added | `../iclr/run_po2/latex/refined_v3.pdf` |
| `ICLR_run2_round4_draft6.pdf` | Run 2, round 4 | 75 | 5, 5, 5 | Comparison matched by sector; 32 widely used suites; main text rewritten | `../iclr/run_po2/latex/refined_v4.pdf` |
| `ICLR_run2_round5_draft7.pdf` | Run 2, round 5 | 85 | 5, 5, 5 | All 202 papers read again; table of the product's part and the controller's part; confirmatory pilot stage | `../iclr/run_po2/latex/refined_v5.pdf` |
| `ICLR_run2_round6_draft8_FINAL.pdf` | Run 2, round 6 (final) | 88 | 5, 5, 5 | Pilot stage on rules that can and cannot be waived; clarity rewrite; fact-check corrections | `../iclr/run_po2/final_paper.pdf` |

The final draft was corrected in wording after its reviewers had read it; the reviews of each round are in
`../iclr/run_po2/review/` (run 1: `../iclr/run_po1/review/`).

To rebuild the copies after an original changes: `python3 make_labelled_copies.py`.
