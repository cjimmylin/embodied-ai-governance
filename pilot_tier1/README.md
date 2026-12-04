# Tier 1 annotation pilot: 50 sources (4 December 2026)

[Project hub](https://cjimmylin.github.io/embodied-ai-governance/docs/index.html)

This pilot tests the Tier 1 fields from the sheet "Annotation fields with recommendations" on 50 sources from the CEI team's 21 November 2026 dataset. Tier 1 is the single model pass proposed for every source.

The pilot answers four questions before the full run:
1. Does the schema work?
2. Are the quotes real?
3. How reliable are the labels, and how do they compare with the earlier labels and the team's own labels?
4. What would the full run cost?

It ran in two rounds:
- **Round 1:** codebook v1, with Claude Sonnet 5.5.
- **Round 2:** codebook v2, which adds the definitions round 1 suggested. Round 2 runs the same 50 sources with both Sonnet and Opus, under both v1 and v2, so that model-to-model agreement can be compared between the two codebooks.

**Bottom line:**
- Both codebooks are reliable between models (kappa 0.74 to 0.88 on the hard fields), and quotes are faithful in 99% of cases.
- Use **v2** for the full run: it is as reliable as v1, its quotes are copied more exactly, and its human–robot proximity coding is more accurate.
- The full run would cost about **$315 with Sonnet**, or about $650 with Opus.

## What was run

**Codebook and schema.**
- [`codebook_tier1.md`](codebook_tier1.md) is v2, and [`codebook_tier1_v1.md`](codebook_tier1_v1.md) is v1. Both share [`schema_tier1.json`](schema_tier1.json): 34 fields, written by [`scripts/make_schema.py`](scripts/make_schema.py).
- Both follow the sheet's Tier 1 rows and its proposed changes:
  - quotes only on key fields;
  - simpler legal force values;
  - a merged status list;
  - "penalties or sanctions" added to the governance tools;
  - governance topics trimmed so nothing is coded twice.
- v2 adds:
  - a definition, an example and a deletion test for each of the four physical AI relevance levels;
  - a definition for each of the 20 principles, with the boundary to its neighbours;
  - a definition and an example for each of the 21 governance tools;
  - a rule that system types are listed only for relevant or central sources;
  - a stricter quote rule: character for character, nothing shortened or joined.

**Sample.** [`sample.csv`](sample.csv), drawn by [`scripts/sample.py`](scripts/sample.py) with a fixed seed. All 9 regions and 9 languages are represented, along with every document type the team uses. It has three groups:
- **A:** 25 sources that are also in this repository's corpus;
- **B:** 20 sources that are new;
- **C:** 5 sources the team's rubric rejected as "not about AI" that are about drones, vehicles or robots.

27 sources (all of group A and 2 of group C) have earlier labels to compare with.

**Annotation.** [`scripts/annotate.py`](scripts/annotate.py) runs the codebook through the Claude Code command line, with the same text cleaning and blind excerpt policy as the earlier study. There are four runs:

| Folder | Codebook | Model | Cost |
|---|---|---|---|
| [`annotations_v1/`](annotations_v1/) | v1 | Sonnet | $3.18 |
| [`annotations_v2/`](annotations_v2/) | v2 | Sonnet | $3.31 |
| [`annotations_v1_opus/`](annotations_v1_opus/) | v1 | Opus | $6.70 |
| [`annotations_v2_opus/`](annotations_v2_opus/) | v2 | Opus | $6.88 |

All 200 annotations succeeded. The model inputs are not published, because they contain the source texts.

**Comparison.**
- [`scripts/compare.py`](scripts/compare.py) writes `results/<run>/results.md` for each run: the quote check, agreement with the earlier and team labels, how each field was used, and the cost estimate. It also writes a flat table and the disagreements.
- [`scripts/reliability.py`](scripts/reliability.py) and [`scripts/bootstrap.py`](scripts/bootstrap.py) write [`results/reliability.md`](results/reliability.md), the model-to-model agreement.

## What we found

### The schema works

- Every run returned valid output for all 50 sources. Every field was used, and no field collapsed to a single value.
- A Sonnet run takes under two minutes with 8 in parallel, at 6 to 7 cents a source on average and under 5 cents at the median.

### The quotes are real

In every run, 1% of quotes were edited by the model (2 or 3 of about 270). The v2 rule raised exact copies from 92% to 97% with Sonnet, and from 97% to 99% with Opus. The rest are:
- quotes with the same words that differ only in how the PDF text was converted (hyphenation across a line break, list dashes);
- quotes from one Chinese page whose saved text had lost characters in an encoding fault, which the model filled in correctly.

Requiring quotes on key fields is affordable, and [`scripts/compare.py`](scripts/compare.py) checks them automatically.

### Labels are reliable between models, with either codebook

The table compares Sonnet with Opus on the same 50 sources. Kappa is Cohen's kappa, a measure of agreement corrected for chance: 1 is perfect agreement and 0 is chance. The intervals are bootstrap 95% intervals.

| Field | v1 | v2 |
|---|---|---|
| Is it a governance document | 0.95 | 0.90 |
| Legal force | 0.96 | 0.91 |
| Document form | 0.90 | 0.90 |
| Status | 0.87 | 0.83 |
| Physical AI relevant or central (yes/no) | 1.00 | 0.96 |
| Physical AI relevance, 4 levels | 0.88 (0.75 to 0.97) | 0.85 (0.71 to 0.97) |
| Principles present or absent, pooled | 0.84 (0.79 to 0.89) | 0.81 (0.75 to 0.86) |
| Principles 0/1/2, pooled | 0.80 (0.74 to 0.84) | 0.75 (0.70 to 0.80) |
| Governance tools, each present or absent | 0.74 (0.56 to 0.85) | 0.77 (0.59 to 0.90) |

**v2 is neither more nor less reliable than v1 on these 50.** Every v2 minus v1 interval includes zero. The full tables are in [`results/reliability.md`](results/reliability.md).

**What the reliability test shows about round 1.** The weak spots in round 1 were relevance on four levels (kappa 0.56) and principles (0.62). Those were measured against this repository's earlier labels. Sonnet and Opus agree closely on the same fields under the same codebook, so the gaps came mostly from the earlier codebook's different definitions, not from unclear Tier 1 definitions. As expected, v2 agrees slightly less with the earlier labels than v1 does (relevance 0.46, principles 0.60), because its definitions move further from the earlier codebook.

**Where v2 helps:**
- **Human–robot proximity:** model agreement rose from 0.63 to 1.00. Both models now code it in 12 sources instead of 5. The 7 sources they added are all robot-centred papers that v1 missed: socially assistive robots, surgical robots, robots with young children, public opinion on social robots.
- **Physical safety:** agreement rose from 0.72 to 0.88.
- **Governance tools:** the set overlap rose from 60% to 72%.

**Where both versions are weaker:**
- **Non-maleficence** (0.58 in v2) and **freedom and autonomy** (0.61).
- **Inclusive growth** (0.66) and **human oversight** (0.68).
- **Solidarity** is too rare to measure: it appears in 1 to 5 sources.
- **Primary topic** (about 0.57) and **horizontal AI body versus sector regulator** (about 0.64).

These should be read with care, and checked in the human validation sample.

### Agreement with this repository's earlier labels

On the 27 overlapping sources, using v1, agreement is high where the definitions match:

| Field | Kappa |
|---|---|
| Issuer type | 1.00 |
| Legal force | 0.93 |
| Is it a governance document | 0.92 |
| Physical AI relevant or central (yes/no) | 0.92 |
| Any physical AI system (yes/no) | 0.92 |
| Status | 0.87 |
| Year issued | 0.87 |
| Page quality | 0.85 |
| Document form | 0.83 |

The jurisdiction gap (0.68) is a rule change, not an error. The earlier codebook gave a research paper its first author's country; Tier 1 gives the jurisdiction the paper analyses, and the author's country goes under `issuers`.

### The team's labels

**The team's Physical AI flag over-counts.** Of the 22 sources in groups A and B that the team marks "Physical AI: Yes", 9 are general-AI or ethics texts with no physical AI content. All four runs agree on this. Examples:
- an ILO topic page;
- a paper on enterprise data rights;
- a review of a book on medical-AI ethics;
- a paper on AI in governance, risk and compliance.

The team's "Binding" and "Document type" columns are rules applied to keywords, and Tier 1 rarely matches them: the document type matches for 17 of 45 sources. For example, 3 of the 4 sources the team calls "Binding" are research papers or reports, not instruments.

**Some sources that passed the rubric are not useful.**
- 16 of the 45 dataset sources are partial pages (abstracts, tables of contents, fragments), and 2 are landing pages.
- The sitemap harvest added 131 UK algorithmic-transparency records, each describing one government tool. One in the sample describes a rule-based eligibility checker that is not AI at all. The team flags 48 of the 131 as Physical AI.

**The rubric-rejected drone and robot sources are physical AI, but most are not governance.** Tier 1 reads all 5 group C sources as centrally about physical AI. Only one is a governance document: the ISO 13482 catalogue page. So run Tier 1 on the 620 rejected sources (about $40) and keep the ones it reads as governance documents.

**Garbled texts need re-collecting.** One Chinese government page had been saved with a character-encoding fault, like the 50 texts the team marks "unknown (garbled text)". The model's safety filter refused it as noise. [`scripts/annotate.py`](scripts/annotate.py) now repairs such texts automatically, recovering about 91% of the characters, and flags the repair in the record. For the full run, it is better to re-fetch those pages.

## What the full run would cost

Costs come from a linear fit on text length, applied to the team's 6,029 saved texts.

| Scope | Sonnet | Opus |
|---|---|---|
| The 5,097 dataset sources | about $315 | about $650 |
| Plus the 620 rejected drone, vehicle and robot sources | about $355 | about $730 |

A Sonnet run takes about 2 hours of model time at 8 in parallel; Opus about 3 to 4.

## Recommendations for the full run

1. **Codebook:** use v2.
2. **Model:** use Sonnet for every source. Use Opus on a random 10% as an ongoing reliability check (about $70), as the earlier study did.
3. **Headline measures:**
   - physical AI as relevant or central, yes or no;
   - principles as present or absent;
   - each governance tool as present or absent.

   Keep the finer levels in the data, but report them with their agreement figures.
4. **Human validation:** include the weaker fields (non-maleficence, freedom and autonomy, inclusive growth, human oversight, primary topic, and horizontal AI body versus sector regulator) in the person-coded sample.
5. **Quotes:** keep them on the key fields, run the automatic check, and send the 1% of edited quotes for a second look.
6. **Data clean-up before the run:**
   - re-fetch the garbled texts;
   - decide whether the 131 algorithmic-transparency records stay;
   - run Tier 1 on the 620 rejected sources and keep the governance documents;
   - replace the team's Physical AI, Binding and Document type columns with the Tier 1 values.

## Reproducing

```bash
python3 -I pilot_tier1/scripts/make_schema.py
python3 -I pilot_tier1/scripts/sample.py <drive_dir> .
python3 -I pilot_tier1/scripts/annotate.py <drive_dir> --workers 8 --codebook pilot_tier1/codebook_tier1_v1.md --out pilot_tier1/annotations_v1
python3 -I pilot_tier1/scripts/annotate.py <drive_dir> --workers 8 --out pilot_tier1/annotations_v2
python3 -I pilot_tier1/scripts/annotate.py <drive_dir> --workers 8 --model claude-opus-5-5 --codebook pilot_tier1/codebook_tier1_v1.md --out pilot_tier1/annotations_v1_opus
python3 -I pilot_tier1/scripts/annotate.py <drive_dir> --workers 8 --model claude-opus-5-5 --out pilot_tier1/annotations_v2_opus
for v in v1 v2 v1_opus v2_opus; do python3 -I pilot_tier1/scripts/compare.py <drive_dir> annotations_$v; done
python3 -I pilot_tier1/scripts/reliability.py annotations_v1 annotations_v1_opus annotations_v2 annotations_v2_opus annotations_v1 annotations_v2
python3 -I pilot_tier1/scripts/bootstrap.py
```

`<drive_dir>` is a folder holding the unzipped raw-data archives from the team's shared Drive (`core/` and `michelle/`, as their zip names give them) and `zips/Sources.xlsx`. See [`../notes/cei_dataset_2026-11-21_guide.md`](../notes/cei_dataset_2026-11-21_guide.md).
