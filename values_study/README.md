# Values study: the principles and values in the governance of physical AI

This folder holds a study of *what is valued* in the governance of physical AI (robots, automated vehicles, drones, autonomous weapons and related machines), *who says it*, and what each kind of voice adds. It builds on the corpus collected in the earlier phases of this repository and adds a purposive supplement of documents from unions, faith bodies, Indigenous organizations, Global South civil society and advocacy groups.

**Status.** Working paper, version 1 (December 2026), not peer reviewed. All reading and coding was done by language models and checked by other language models. Validation against human coders is prepared (`scripts/16_validation_kit.py`) and has not yet been carried out.

## Start here

| What | Where |
|---|---|
| The report (long form, venue-agnostic) | `paper/paper.pdf`, `paper/paper.html`, `paper/paper.docx`, source `paper/paper.md` |
| Policy brief (summary, what each voice brings, recommendations) | `paper/brief.pdf`, `paper/brief.html`, `paper/brief.docx` |
| Supplement (methods in detail, all tables, the codebook) | `paper/supplement.pdf`, `paper/supplement.html`, `paper/supplement.docx` |
| Every version of the papers, labelled by run and round (the report and the eight drafts of the conference paper) | `paper_versions/` (index in its `README.md`) |
| Figures | `paper/figures/` (PNG and PDF; captions in `figures.md`). `fig00_matrix` shows the whole document-by-principle matrix |
| Tables | `paper/tables/` (Markdown; `ALL_TABLES.md` has them all) |
| The codebook: 128 principles in 16 families | `codebook_unified.json` (machine-readable), `paper/supplement_codebook.md` (readable), `codebook_cluster_map.csv` (how the clusters of statements map to principles) |
| Instructions given to the coding models | `codebook_pass1.md`, `codebook_pass2.md`, `schema_pass1.json`, `schema_pass2.json` |
| Agreement between models | `reliability_pass1.md`, `reliability_assignment.md`, `reliability_pass2.md`, `reliability_pass2_by_principle.csv` |
| Aggregate results behind every figure and table | `results/closed/` (main layer), `results/open/` (first-reading layer) |
| Every numbered claim in the report | `paper/numbers.json` (written by `scripts/41_paper_numbers.py`) |

## Design in one paragraph

Every source was read twice by a small language model with a fixed written codebook and a fixed output format. The **first (open) reading** recorded what the source is and extracted up to twelve principles in the source's own terms, each with a supporting quote. The extracted statements were embedded, clustered and consolidated into a **codebook of 128 principles in 16 families**. The **second (closed) reading** coded every source against every principle (absent, present, emphasized), with a quote for each emphasized code. The result is a document-by-principle matrix, analyzed by kind of voice, region and income group, kind of machine and sector, period, legal force and document form, with measures from ecology for the diversity of views and for what each voice contributes. A second and a third, larger model coded samples to measure agreement.

## Pipeline

Scripts are in `scripts/` and run in number order. Inputs and per-source outputs live outside the repository (see below).

| Step | Script |
|---|---|
| Assemble and screen the corpus | `01_build_corpus.py`, `15_near_duplicates.py` |
| Collect the thin-voice supplement | `04_supplement_fetch.py` |
| First reading (open extraction) | `02_make_schema_pass1.py`, `03_annotate.py`, `05_flatten.py`, `08_reliability_pass1.py` |
| Build the codebook | `06_embed_cluster.py`, `07_name_clusters.py`, `09_assign.py`, `10_make_pass2.py` |
| Second reading (closed coding) and matrices | `03_annotate.py`, `11_build_matrix.py`, `14_reliability_pass2.py` |
| Code the tensions and gaps that sources name | `12_code_tensions_gaps.py` |
| Analyses | `20_prevalence.py`, `21_groups.py`, `23_embodiment_sector.py`, `24_time.py`, `30_diversity.py`, `31_worldviews.py`, `32_operationalisation.py`, `33_context_fields.py`, `34_tensions_gaps.py`, `35_instruments.py`, `36_robustness.py`, `37_voice_adds.py`; all at once with `bash run_analyses.sh closed` or `open` |
| Human-validation kit | `16_validation_kit.py` |
| Report | `41_paper_numbers.py`, `42_paper_tables.py`, `43_codebook_appendix.py`, `45_paper_figures.py`, `46_matrix_figure.py` (the whole matrix as one picture), then `paper/build_paper.py` |
| Interactive explorer of the matrix | `40_build_explorer.py` |

The report text contains no typed results: numbers are markers of the form `[[KEY]]` that `build_paper.py` fills from `paper/numbers.json`, and tables are inserted from `paper/tables/`. Rerunning the pipeline on a changed matrix updates every number.

## What is and is not in this repository

Included: every script, the codebooks and output formats, agreement reports, aggregate results (counts and shares by group; no table has one row per source), the figures, tables and text of the report.

Not included: the source texts (copyright stays with their publishers), the list of sources with web addresses and titles, the per-source readings and quotes, the document-by-principle matrices, the interactive explorer (it shows titles, links and quotes) and the validation workbooks. These are available to researchers on request to the project team. The report quotes short passages of public documents with attribution.

## Reading the numbers

- Shares are of *normative* sources (sources that state at least one principle) unless a table says otherwise.
- "Physical AI" sources treat physical AI as a central or relevant subject; the remaining sources are the general-AI baseline.
- The closed reading records brief mentions and is more liberal than the open reading. The report gives both where they differ (Section 4.12).
- The supplement was collected on purpose. It shows what thin voices say and cannot show how common those voices are.
- Small groups (faith bodies, Indigenous organizations, industry, standards bodies) rest on few documents. Tables give the counts.
