# Criterion check: closed-pass codes against the Worldwide AI Ethics reference coding

**96 of the 200 reference documents could be retrieved and used.** All 96 are current live copies; none came from the Internet Archive, whose snapshot host was unreachable from our machine. This is agreement with another team's coarser codebook on general AI-ethics guidelines. It is not a validation of the 128-code matrix.

## Design
- **Reference:** Corrêa et al. (Patterns 2023; arXiv 2206.11922 v5; data on Zenodo, record 8172350, MIT licence). 200 AI-ethics guidelines, each coded for which of 17 principle categories it contains.
- **How the reference team coded** (arXiv v5, Section 3):
  - In a first phase, a team of ten researchers took quotas of documents, read them, translated where needed, and hand-coded fixed features, including "principles" (the values, goals, commitments or rights the document's authors defined or supported) and their descriptions. Descriptions were paraphrased.
  - In a second phase, "a single team member reviewed all 200 documents"; uncertainties were settled "by consensus as a team".
  - The unit is the document. Category definitions were refined with n-gram analysis of the descriptions.
  - Inter-coder agreement: not reported.
  - Languages read: English, Portuguese, French, German, Spanish.
- **Our coding:** the closed pass of the values study, unchanged. Same script, codebook, schema and excerpt limits as the main run; prompt hash 56b4cf229bf8 confirmed. Primary coder claude-haiku-5-5, second coder claude-sonnet-5-5. The model saw only the text and the web host.
- **Crosswalk:** each of the 128 principles was mapped to zero or more of the 17 categories by three models independently (Haiku, Sonnet, Opus 5.5), from definitions only, before any agreement was computed. Primary mapping = 2 of 3 votes; strict = 3 of 3; broad = any.
- **Unit of analysis:** document × category (96 × 17 = 1,632 cells). A cell is model-positive if any principle mapped to the category is coded ≥ 1 (primary) or = 2 (emphasized only).
- **Intervals:** percentile bootstrap over documents (2,000 resamples, seed 20261207); Wilson intervals for adjudication shares.
- The analysis plan (`ANALYSIS_PLAN.md`, parameters in `scripts/plan_config.json`) was fixed before coding. Deviations are listed there and below.

## Retrieval

| Outcome | Documents |
|---|---|
| Retrieved, identity check passed automatically | 87 |
| Retrieved, identity confirmed by hand | 9 |
| **Usable and coded** | **96** (95 live address, 1 attachment link; 93 English, 3 German) |
| Excluded by manual review (wrong page or unusable) | 19 |
| Excluded: under 300 words of text | 15 |
| Not retrieved: HTTP 404 | 26 |
| Not retrieved: HTTP 403 | 20 |
| Not retrieved: other HTTP errors (400, 405, 500, 503, 504, 520) | 6 |
| Not retrieved: connection, proxy or TLS errors | 13 |
| Not retrieved: status OK, no text extracted | 5 |

- 12 of the 19 manual exclusions had passed the automatic identity check. They were expired or repurposed pages, including a domain now serving a casino site, generic corporate hubs, and home pages reached through attachment links.
- Haiku truncated 17 of the 96 texts. Neither coder marked any of the 96 as not codable.
- **Version check:** 82.7% of the 675 distinct reference passages are findable (≥ 50% of their word 5-grams present) in our texts; 31.1% verbatim. 84 of 96 documents (87.5%) contain at least one findable passage. Of the 12 without one:
  - 3 are German texts with English passages;
  - several are corporate web pages revised since the reference coding (Microsoft, Google, IBM, Ai2, DeepMind).
  - The reference authors say they paraphrased, so low verbatim rates are expected.

## Crosswalk
- **Between-model agreement** over 2,176 principle-category decisions:
  - Haiku–Sonnet: kappa 0.800, raw agreement 0.972
  - Haiku–Opus: kappa 0.839, raw agreement 0.978
  - Sonnet–Opus: kappa 0.835, raw agreement 0.977
  - Fleiss' kappa 0.825
  - Identical category sets for 52.3% of principles across all three models.
- **Mapping size:** the primary mapping links a principle to 1.32 categories on average; 6.3% of principles map to none (strict: 0.98 and 17.2%; broad: 1.61 and 3.9%).
- Manual review found no obvious errors; no corrections were made.

## Primary result (Haiku, code ≥ 1, majority mapping; 96 documents)

| Pooled | Value (95% CI) |
|---|---|
| Reference prevalence | 0.419 (0.383–0.458) |
| Model prevalence | 0.639 (0.605–0.672) |
| Sensitivity | 0.933 (0.905–0.959) |
| Specificity | 0.573 (0.537–0.611) |
| PPV | 0.611 (0.574–0.650) |
| NPV | 0.922 (0.889–0.952) |
| Raw agreement | 0.724 (0.699–0.748) |
| Cohen's kappa | 0.471 (0.427–0.514) |
| Gwet's AC1 | 0.449 (0.399–0.499) |
| Prevalence index | 0.057 (−0.005–0.122) |
| Bias index (model − reference) | 0.220 (0.191–0.249) |
| Macro mean: sensitivity / specificity / PPV | 0.852 (0.783–0.920) / 0.491 (0.444–0.538) / 0.576 (0.515–0.636) |
| Macro mean: kappa / AC1 | 0.327 (0.255–0.385) / 0.521 (0.472–0.567) |

Cells: 637 both positive, 46 reference only, 405 model only, 544 both negative. Per document, the reference lists 7.1 categories on average and the closed pass implies 10.9.

**Per category** (n = 96 each; sensitivity and kappa intervals are in `per_category_primary.csv`):

| Category | Ref. prev. | Model prev. | Sens. | Spec. | PPV | Kappa | AC1 |
|---|---|---|---|---|---|---|---|
| Transparency/Explainability/Auditability | 0.82 | 0.92 | 0.99 | 0.41 | 0.89 | 0.50 | 0.85 |
| Reliability/Safety/Security/Trustworthiness | 0.76 | 0.95 | 0.99 | 0.17 | 0.79 | 0.22 | 0.72 |
| Justice/Equity/Fairness/Non-discrimination | 0.74 | 0.89 | 0.99 | 0.40 | 0.82 | 0.47 | 0.76 |
| Accountability/Liability | 0.69 | 0.97 | 0.98 | 0.07 | 0.70 | 0.07 | 0.58 |
| Privacy | 0.67 | 0.88 | 0.97 | 0.31 | 0.74 | 0.33 | 0.61 |
| Freedom/Autonomy/Democratic Values/Tech. Sovereignty | 0.54 | 0.80 | 0.96 | 0.39 | 0.65 | 0.36 | 0.46 |
| Beneficence/Non-Maleficence | 0.44 | 0.97 | 0.98 | 0.04 | 0.44 | 0.01 | 0.05 |
| Dignity/Human Rights | 0.44 | 0.59 | 0.90 | 0.65 | 0.67 | 0.53 | 0.52 |
| Diversity/Inclusion/Pluralism/Accessibility | 0.44 | 0.54 | 0.76 | 0.63 | 0.62 | 0.38 | 0.38 |
| Human Formation/Education | 0.39 | 0.49 | 0.84 | 0.73 | 0.66 | 0.54 | 0.55 |
| Open source/Fair Competition/Cooperation | 0.36 | 0.76 | 0.91 | 0.33 | 0.44 | 0.20 | 0.10 |
| Human-Centeredness/Alignment | 0.31 | 0.88 | 1.00 | 0.18 | 0.36 | 0.12 | −0.09 |
| Sustainability | 0.22 | 0.25 | 0.76 | 0.89 | 0.67 | 0.62 | 0.79 |
| Labor Rights | 0.15 | 0.33 | 0.79 | 0.74 | 0.34 | 0.35 | 0.61 |
| Truthfulness | 0.08 | 0.57 | 0.75 | 0.44 | 0.11 | 0.05 | 0.05 |
| Intellectual Property | 0.04 | 0.02 | 0.25 | 0.99 | 0.50 | 0.31 | 0.96 |
| Children & Adolescents Rights | 0.03 | 0.05 | 0.67 | 0.97 | 0.40 | 0.48 | 0.95 |

Categories with 2–4 reference-positive documents (Intellectual Property, Children) have very wide intervals.

## Pre-specified sensitivity analyses (pooled micro, 96 documents unless stated)

| Variant | Sens. | Spec. | PPV | Kappa (95% CI) | AC1 (95% CI) | Spearman |
|---|---|---|---|---|---|---|
| Primary | 0.933 | 0.573 | 0.611 | 0.471 (0.427–0.514) | 0.449 (0.399–0.499) | 0.811 (0.698–0.867) |
| Emphasized only (code = 2) | 0.634 | 0.876 | 0.786 | 0.524 (0.471–0.576) | 0.574 (0.522–0.627) | 0.812 |
| Strict mapping | 0.920 | 0.601 | 0.624 | 0.488 (0.444–0.531) | 0.469 (0.420–0.518) | 0.814 |
| Broad mapping | 0.949 | 0.535 | 0.595 | 0.447 (0.406–0.487) | 0.421 (0.373–0.472) | 0.792 |
| Sonnet as coder | 0.944 | 0.556 | 0.605 | 0.464 (0.422–0.507) | 0.440 (0.391–0.493) | 0.817 (0.715–0.887) |
| English (n = 93) | 0.931 | 0.576 | 0.615 | 0.474 (0.433–0.518) | 0.453 (0.405–0.504) | 0.777 |
| Not English (n = 3) | 1.000 | 0.485 | 0.514 | 0.399 (0.209–0.761) | 0.334 | not informative |
| Not truncated (n = 79) | 0.936 | 0.601 | 0.615 | 0.495 (0.452–0.538) | 0.473 (0.425–0.522) | 0.837 |
| Truncated (n = 17) | 0.921 | 0.427 | 0.598 | 0.341 (0.228–0.440) | 0.360 (0.193–0.514) | 0.601 |
| Post hoc: reference passage findable (n = 84) | 0.940 | 0.575 | 0.625 | 0.485 (0.437–0.530) | 0.467 (0.414–0.517) | 0.757 |
| Post hoc: no passage findable (n = 12) | 0.870 | 0.563 | 0.504 | 0.367 (0.264–0.477) | 0.337 (0.215–0.473) | 0.781 |

- Live vs archive: not computable, because no archive copies could be retrieved.
- Per-document Jaccard between the reference and model category sets: median 0.556 (IQR 0.492–0.667); no document had two empty sets.

## Model-to-model agreement on the same cells
- Haiku vs Sonnet, mapped categories, 1,632 cells:
  - raw agreement 0.935 (0.921–0.948)
  - kappa 0.858 (0.829–0.885)
  - AC1 0.880 (0.852–0.905)
- At the level of the 128 codes (presence): kappa 0.823, AC1 0.921, raw 0.946.
- The two models agree far more with each other than either agrees with the reference coding (kappa about 0.47). The disagreement with the reference is therefore not mainly coder noise. It is systematic: a different notion of what counts as a principle, plus the crosswalk.

## Characterizing disagreements (model adjudication by claude-opus-5-5, not a human adjudication)

| Group | Cells | Adjudicator found a qualifying passage | Share (Wilson 95% CI) | Quote found verbatim |
|---|---|---|---|---|
| Reference yes, Haiku no | 40 (of 46 such cells) | 30 | 0.75 (0.60–0.86) | 30/30 |
| Haiku yes, reference no | 40 (of 405 such cells) | 36 | 0.90 (0.77–0.96) | 36/36 |

- **Principles that most often made a category model-positive where the reference had none** (counts over all 405 model-only cells):
  - "responsible and ethical AI" → Human-Centeredness (50)
  - "human-centred AI serving humanity" → Human-Centeredness (39) and Beneficence (31)
  - "safe and robust AI" → Beneficence (39)
  - "balance innovation and protection" → Beneficence (38)
  - "multi-stakeholder governance" → Cooperation (29)
  - "disclose AI interaction and content" → Truthfulness (26)
  - "honest information on automation limits" → Truthfulness (25)
- **Reading:**
  - Most model-only cells contain some passage that an independent reader accepts under the reference definition. The gap in specificity looks driven less by invented content than by two things: the reference's narrower unit (principles the document lists or defends), and broad, catch-all categories (Beneficence, Human-Centeredness, Cooperation, Accountability) to which common general principles map.
  - Truthfulness is the clearest over-mapping: the adjudicator found a passage in only 2 of 5 sampled cells.
  - In three-quarters of the sampled reference-only cells, the adjudicator found a passage the closed pass plus crosswalk did not register.
  - The adjudicator's general tendency to say "yes" was not calibrated on concordant cells, so these shares are upper bounds on how often a passage clearly exists.

## Reading
- The closed pass, mapped to the reference categories, recovers most categories the reference coders recorded (sensitivity 0.93). It reproduces their ordering of categories moderately well (Spearman 0.81).
- It marks many more categories per document than the reference coders did (specificity 0.57, bias index +0.22). Chance-corrected agreement is therefore moderate (kappa 0.47, AC1 0.45).
- Using only emphasized codes raises specificity (0.88) and kappa (0.52) at the cost of sensitivity (0.63). This is consistent with the reference coding being closer to "headline principles" than to "anything stated".
- Model-to-model agreement on the same cells (kappa 0.86) is much higher than model-to-reference agreement. The adjudication suggests that both sides contribute to disagreement:
  - the reference coding omits categories present in the text;
  - broad crosswalk targets inflate model positives.
- This is agreement with a different team's coarser codebook, on general AI-ethics guidelines from 2014–2022, read in versions that may differ from those the reference coders read. It does not test the fine-grained 128 codes, and it says little about physical-AI-specific principles: the reference categories contain none, and only some documents concern robots or vehicles.

## Limitations
1. Only 96 of 200 documents were usable. Shorter documents were lost more often, and retrieved documents are 35 North American and 26 Western European.
2. No archive copies (snapshot host unreachable), so every coded text is a 2025–26 live version. Several corporate pages have been revised since the reference coding. 12 documents contain none of the reference passages.
3. Only 3 non-English documents. The language subgroup is not informative.
4. The reference coding has a single final coder, and no inter-coder agreement is reported. Its unit (principles a document lists or defends) differs from the closed pass's (any stated position).
5. The crosswalk is model-made. Results depend on it: strict and broad mappings move kappa between 0.45 and 0.49.
6. The adjudication is by a model, uses an excerpt identical to the closed pass's, was not calibrated on concordant cells, and has 40 cells per group.
7. Categories with very few positive documents (Intellectual Property, Children) have very wide intervals.
8. Truncation: 17 documents were truncated, and agreement is lower on them (kappa 0.34 vs 0.50).
9. Nothing here bears on the reliability of codes for physical-AI-specific principles.
