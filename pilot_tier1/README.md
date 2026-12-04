# Tier 1 annotation pilot: 50 sources (4 December 2026)

[Project hub](https://cjimmylin.github.io/embodied-ai-governance/docs/index.html)

This pilot tests the Tier 1 fields from the sheet "Annotation fields with recommendations" on 50 sources from the CEI team's 21 November 2026 dataset. Tier 1 is the single model pass proposed for every source. It answers four questions before the full run:

1. Does the schema work?
2. Are the quotes real?
3. How well do the labels agree with the earlier labels and with the team's own labels?
4. What would the full run cost?

The full numbers are in [`results/results.md`](results/results.md). What they mean for the schema is summarised below.

## What was run

- **Codebook and schema.** [`codebook_tier1.md`](codebook_tier1.md) and [`schema_tier1.json`](schema_tier1.json) define 34 fields, written by [`scripts/make_schema.py`](scripts/make_schema.py). They follow the sheet's Tier 1 rows and its proposed changes:
  - quotes only on key fields;
  - simpler legal force values;
  - a merged status list;
  - "penalties or sanctions" added to the governance tools;
  - governance topics trimmed so nothing is coded twice.
- **Sample.** [`sample.csv`](sample.csv), drawn by [`scripts/sample.py`](scripts/sample.py) with a fixed seed. It has three groups:
  - **A:** 25 sources that are also in this repository's corpus, so they can be compared with the earlier labels;
  - **B:** 20 sources that are new;
  - **C:** 5 sources the team's rubric rejected as "not about AI" that are about drones, vehicles or robots.

  All 9 regions and 9 languages are represented, along with every document type the team uses.
- **Annotation.** [`scripts/annotate.py`](scripts/annotate.py) ran the codebook through the Claude Code command line. It used the same model (Claude Sonnet 5.5), the same text cleaning and the same blind excerpt policy as the earlier study. One annotation per source is in [`annotations/`](annotations/). The model inputs are not published, because they contain the source texts.
- **Comparison.** [`scripts/compare.py`](scripts/compare.py) wrote [`results/results.md`](results/results.md), plus [`results/annotations_flat.csv`](results/annotations_flat.csv) (one row per source) and the list of disagreements with the earlier labels.

## What we found

**The schema works.**
- All 50 sources returned valid output: 49 at the first attempt.
- The run took 82 seconds with 8 in parallel, at $3.18 including retries; that is 6 cents a source on average and 4.5 cents at the median.
- Every field was used, and no field collapsed to a single value.

**The quotes are real.**
- Of 251 quotes, 240 (96%) appear word for word in the text the model read.
- 9 more have the same words and differ only in how the PDF text was converted (hyphenation across a line break, list dashes).
- 2 (1%) were edited by the model: one added a phrase, one dropped two words.
- Requiring quotes on key fields is affordable, and the quotes can be checked automatically.

**Agreement with this repository's earlier labels is high where the definitions match** (25 sources). Kappa is Cohen's kappa, a measure of agreement corrected for chance: 1 is perfect agreement and 0 is chance.

| Field | Kappa |
|---|---|
| Issuer type | 1.00 |
| Legal force | 0.93 |
| Is it a governance document | 0.92 |
| Physical AI relevant or central (yes/no) | 0.92 |
| Any physical AI system (yes/no) | 0.92 |
| Status | 0.86 |
| Year issued | 0.86 |
| Page quality | 0.85 |
| Document form | 0.82 |

Agreement is lower in three places:
- **Physical AI relevance on four levels** (kappa 0.54). The disagreements are between "passing" and "irrelevant", and between "relevant" and "central".
- **Principles** (pooled kappa 0.63). Solidarity, non-maleficence and autonomy level are the weakest.
- **Governance tools** (55% overlap), across 9 governance documents.

The jurisdiction gap (kappa 0.67) is a rule change rather than an error. The earlier codebook gave a research paper its first author's country; Tier 1 gives the jurisdiction the paper analyses, and the author's country goes under `issuers`.

**The team's Physical AI flag over-counts.** Of the 22 sources in groups A and B that the team marks "Physical AI: Yes", 9 are general-AI or ethics texts with no physical AI content. Examples:
- an ILO topic page;
- a paper on enterprise data rights;
- a review of a book on medical-AI ethics;
- a paper on AI in governance, risk and compliance.

The earlier labels agree with Tier 1 on the 3 of these they had also labelled. None of the team's "No" sources turned out to be physical AI. The team's "Binding" and "Document type" columns are rules applied to keywords, and Tier 1 rarely matches them: the document type matches for 17 of 45 sources. For example, 3 of the 4 sources the team calls "Binding" are research papers or reports, not instruments.

**Some sources that passed the rubric are not useful.**
- 16 of the 45 dataset sources are partial pages (abstracts, tables of contents, fragments), and 2 are landing pages.
- The sitemap harvest added 131 UK algorithmic-transparency records, each describing one government tool. One in the sample describes a rule-based eligibility checker that is not AI at all. The team flags 48 of the 131 as Physical AI.

**The rubric-rejected drone and robot sources are physical AI, but most are not governance.** Tier 1 reads all 5 group C sources as centrally about physical AI. Only one is a governance document: the ISO 13482 catalogue page. The others are an accident inquiry report, an FAQ page, a news item and the ISO robotics landing page. So the 620 should not all be added back. Run Tier 1 on them (about $37) and keep the ones it reads as governance documents.

**Garbled texts need re-collecting.** One Chinese government page had been saved with a character-encoding fault, like the 50 texts the team marks "unknown (garbled text)". The model's safety filter refused it as noise. [`scripts/annotate.py`](scripts/annotate.py) now repairs such texts automatically, recovering about 91% of the characters, and flags the repair in the record. For the full run, it is better to re-fetch those pages.

## What it would cost

About 6 cents a source, by a linear fit on text length applied to the team's 6,029 saved texts:

| Scope | Cost |
|---|---|
| The 5,097 dataset sources | About $300 |
| Plus the 620 rejected drone, vehicle and robot sources | About $340 |

At the pilot's speed that is about 2 to 3 hours.

## Suggested changes before the full run

1. **Physical AI relevance:** give the four levels sharper definitions with examples, or report only the yes/no cut (relevant or central), which is stable at kappa 0.92.
2. **Principles:** add a one-line definition and an example for each principle, especially solidarity, non-maleficence, beneficence, inclusive growth and autonomy level. Keep 0/1/2, but treat the present-or-absent cut as the headline measure.
3. **Governance tools:** add a definition and an example for each tool, and say that a tool counts only when the document requires or sets it up.
4. **Jurisdiction:** keep the new rule (the jurisdiction the document applies to or analyses). Report author country from `issuers` instead.
5. **Quotes:** keep them on the key fields. Add the automatic quote check to the pipeline, and send the roughly 1% of edited quotes for a second look.
6. **Data clean-up before the run:**
   - re-fetch the garbled texts;
   - decide whether the 131 algorithmic-transparency records stay;
   - run Tier 1 on the 620 rejected sources and keep the governance documents;
   - replace the team's Physical AI, Binding and Document type columns with the Tier 1 values.

## Reproducing

```bash
python3 -I pilot_tier1/scripts/make_schema.py
python3 -I pilot_tier1/scripts/sample.py <drive_dir> .
python3 -I pilot_tier1/scripts/annotate.py <drive_dir> --workers 8
python3 -I pilot_tier1/scripts/compare.py <drive_dir>
```

`<drive_dir>` is a folder holding the unzipped raw-data archives from the team's shared Drive (`core/` and `michelle/`, as their zip names give them) and `zips/Sources.xlsx`. See [`../notes/cei_dataset_2026-11-21_guide.md`](../notes/cei_dataset_2026-11-21_guide.md).
