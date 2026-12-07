# Criterion check against an independently published human coding: analysis plan

Written 2026-12-07, before any document was coded, before the crosswalk was built and before any agreement was computed. The parameters are fixed in `scripts/plan_config.json` (created 2026-12-07 00:14). Departures are listed under "Deviations".

## Question
How far do the closed-pass codes of the values study agree with the category coding that a different team of human coders published for 200 AI-ethics guidelines? The closed-pass codes cover 128 principles, coded 0/1/2 by `claude-haiku-5-5`, and are mapped to the coarser scheme for this comparison. The reference is Corrêa et al., "Worldwide AI ethics", Patterns 2023; arXiv 2206.11922; Zenodo record 8172350, MIT licence. The human codes are called "the reference coding". This checks agreement with another team's coarser codebook; it does not validate the 128-code matrix.

## Reference coding
- **Unit:** one document. A category listed in `principles` (data_raw.parquet) = 1, otherwise 0. The 17 exact strings are as in the data.
- **Category definitions** used for the crosswalk and the adjudication: the reference study's own definitions from Section 3 of the arXiv paper, quoted unchanged.

## Documents
- **Fetching:** each `document_url` is fetched with the project's fetcher (`refilter/scripts/fetch_links.py`: requests + trafilatura, pdftotext for PDFs). It uses a generic User-Agent naming no person or project, at most 2 parallel requests per host and 4 workers overall. No bot checks, logins or paywalls are bypassed.
- **Archive fallback** applies when the live address errors (status 400+), gives under 300 words, or fails the identity check. Query `archive.org/wayback/available` at timestamp 20220101, then 20210101 and 20200101, and fetch the raw snapshot (`web.archive.org/web/<ts>id_/<url>`) with the same extraction.
- **Identity check:** the share of distinctive title words (4+ letters, not stop words) found in the text, plus whether an institution word or acronym occurs. Pass if the share is ≥ 0.5, or ≥ 0.3 with an institution word. Failures are read by hand, and overrides are recorded with a reason. Wrong documents and unusable pages are excluded.
- **Language:** a stop-word count (en, pt, fr, de, es, it) plus a CJK test.
- **Reporting:** if fewer than 80 documents are usable, this is stated at the top of the summary.

## Model coding (closed pass, unchanged)
- `03_annotate.py` runs unchanged with `--codebook values_study/codebook_pass2.md --schema values_study/schema_pass2.json` and the default excerpt limits (first 100,000 characters + 6,000 from the middle + 4,000 from the end).
- Primary coder `claude-haiku-5-5`; second coder `claude-sonnet-5-5`.
- The Haiku prompt hash must equal the main run's (`56b4cf229bf8`).
- Nothing about the reference study is shown to the model.
- Documents Haiku marks not_codable are excluded. Sonnet is scored on the same documents, with its codes as given.

## Crosswalk (built blind to agreement)
- **Prompting:** each of the 128 principles (name, definition, includes, excludes) is shown with the 17 category names and their reference definitions to Haiku, Sonnet and Opus 5.5, independently, through `llm.py`, in batches of 16. The question: under which categories would a document stating the principle be counted (several or none allowed)?
- **Mappings:** primary = at least 2 of 3 votes; strict = 3 of 3; broad = at least 1 of 3.
- **Agreement over the 128 × 17 decisions:** pairwise Cohen's kappa and raw agreement, Fleiss' kappa, and the share of principles with identical sets.
- **Manual review:** done before any agreement is computed. Corrections go in a separate column with a reason. The primary analysis uses the mechanical majority mapping; a corrected mapping is run as a sensitivity analysis only if corrections are made.

## Measures
Unit: document × category. Model-positive means at least one principle mapped to the category is coded at or above the threshold.

From the 2 × 2 table (a = both positive, b = reference only, c = model only, d = both negative):
- n
- reference prevalence and model prevalence
- sensitivity a/(a+b), specificity d/(c+d), PPV a/(a+c), NPV d/(b+d)
- raw agreement
- Cohen's kappa
- Gwet's AC1, with pe = 2π(1−π) and π = mean of the two positive rates
- prevalence index (a−d)/n and signed bias index (c−b)/n

These are computed per category, pooled micro (all cells) and pooled macro (unweighted mean over categories where the measure is defined). Intervals: percentile bootstrap over documents, 2,000 resamples, seed 20261207.

**Primary analysis:** code ≥ 1, majority mapping, Haiku.

**Secondary analyses:**
1. Code = 2 only.
2. Strict mapping; broad mapping.
3. Sonnet as coder.
4. Subgroups: live vs archive; English vs other; truncated vs not truncated.
5. Spearman correlation of category prevalence across the 17 categories, with a bootstrap interval.
6. Per-document Jaccard: median and IQR; two empty sets count as 1.
7. Haiku vs Sonnet on the same cells, and Sonnet vs reference.
8. Corrected crosswalk, if any corrections are made.

**Disagreements:**
- Draw 40 "reference yes, Haiku no" and 40 "Haiku yes, reference no" cells. Allocation is proportional by category (largest remainder, shortfall reallocated); draws are random within category; seed 20261207.
- `claude-opus-5-5` reads the same excerpt plus the category name and definition. It says whether a qualifying statement exists, with a verbatim quote or "no passage". It is not told any code.
- Report: share "yes" per group with Wilson intervals, and the share of quotes found in the text.
- For the model-only cells, report which of our principles triggered the category, over all such cells.

**Version check:** the reference coders' passages (data_raw `principles_definition`, and `principle_definition.parquet` matched by title) are normalized: lowercase, letters and digits only, whitespace collapsed. A passage is findable if at least 50% of its word 5-grams occur in the retrieved text, and verbatim if 100% do. Passages under 5 words are skipped.

## Outputs
- Public: scripts, `data/documents.csv` (no text), `data/crosswalk.csv`, aggregate results.
- Private (`/home/user/work/criterion/`): texts, model outputs, per-cell tables.

## Deviations (2026-12-07)
1. **No archive copies.** The Internet Archive's snapshot host (web.archive.org) could not be reached from this machine: every connection was reset at the network egress, while the archive.org availability endpoint answered. The archive fallback therefore produced no documents, and the live-vs-archive subgroup could not be formed.
2. **Attachment-link fallback.** Added `c01b_fallback.py`: for documents with no usable text, the reference data's `attachments` links (excluding bare home pages) were fetched with the same identity check and manual review. One document was retrieved this way.
3. **One retry for connection errors.** Addresses that gave no HTTP response were retried once (`--retry-errors`); 3 documents were recovered.
4. **Identity check refined.** Titles made only of generic words now fall back to non-function words. Done after fetching began, before any coding.
5. **Post-hoc subgroup.** "Documents where at least one reference passage is findable vs none". Added after the version check, before any agreement was computed.
6. **No corrected-mapping variant.** No crosswalk corrections were made, so it was not run.
