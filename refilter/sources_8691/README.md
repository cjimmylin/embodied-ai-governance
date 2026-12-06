# AI governance sources: 8,691 documents with full text

> **This folder holds the table and the labels, not the texts.** The full texts (`texts_8691.zip`,
> about 150 MB) are not in this repository: open each source from its `Link`. The folder was built by
> `refilter/scripts/make_collaborator_package.py`; the method and counts are in `refilter/results/jev_filter_counts.md`.

Package of 6 December 2026. One row per source, with the full text of each, for further processing.

## In short

- **8,691 sources**: every source in the AI governance collection whose link leads to the listed
  document and whose full text we hold. Jev 1.14 (a decision model) made both judgements.
- **Texts** (not in this repository): `texts_8691.zip` holds one plain-text file per source (69,569,141 words in all).
- **Labels included**, from Jev 1.14, with the probability of each answer:
  - 3,234 are governance documents (laws, regulations, bills, strategies, guidelines, standards and so on);
  - 5,319 are mainly about AI and 680 discuss it substantively;
  - 3,255 treat physical AI (robots, automated vehicles, drones and similar) as central or relevant;
  - 740 are governance documents on physical AI.
- **Not checked by a person.** The labels are model judgements: use them to sort, filter and sample,
  and check a sample before you report them as measures.

## Files

| File | What it holds |
|---|---|
| `README.md` | This file. |
| `sources_8691.xlsx` | The table, with sheets **Read me**, **Sources** (one row per source), **Columns** (what each column means) and **Counts** (totals). |
| `sources_8691.csv` | The Sources sheet as CSV (UTF-8 with BOM, comma-separated, quoted where needed). Same rows and columns. |
| `texts_8691.zip` (**not in this repository**) | `texts/<Source ID>.txt`, one UTF-8 text per source: the text Jev 1.14 judged. 153 MB zipped, about 512 million characters unzipped. |
| `jev114_answers_8691.jsonl` | One JSON object per line and source: every answer Jev 1.14 gave and the probability of every option, for the link check, governance and AI, and physical AI. |
| `jev114_questions.json` | The exact questions, options and criteria Jev 1.14 was given. |
| `SHA256SUMS.txt` | Checksums of the files above. Check with `sha256sum -c SHA256SUMS.txt`. |

The key that joins everything is **Source ID**: column `Source ID` in the table, `source_id` in the
JSONL file, and the file name in the zip (column `Text file` gives the path).

## Quick start (Python)

```python
import zipfile, pandas as pd

S = pd.read_csv("sources_8691.csv")
z = zipfile.ZipFile("texts_8691.zip")
text = lambda sid: z.read(f"texts/{sid}.txt").decode("utf-8")

# for example: governance documents on physical AI that Jev is sure about
pick = S[(S["Jev 1.14: governance document"] == "yes") & (S["Jev 1.14: physical AI"] == "yes")
         & ~S["Jev 1.14: weak call"]]
for sid in pick["Source ID"]:
    doc = text(sid)
    ...
```

In R: `S <- readr::read_csv("sources_8691.csv")`, and `unzip("texts_8691.zip")` gives a `texts/` folder.

## Where the sources come from

1. **Collection** (Sept to Nov 2026, the Center for Ethical Intelligence data science team): searches in 8 world
   regions, physical AI searches (self-driving vehicles, drones, autonomous weapons, medical and care robots),
   a curated list of international sources ("Jimmy's list") and pages from government and regulator sitemaps
   ("Michelle's sitemap harvest"). The team's sheet of 21 Nov 2026 has 26,402 rows (one per source per region)
   and 24,032 distinct links. Column `Found by` says which route found each source.
2. **Opening again** (5 Dec 2026): every link was fetched again and its text extracted (HTML pages and PDFs).
3. **Filter 1, accurate link**: Jev 1.14 read the team's listing (title, country, type) and the page text, and
   judged whether the page *is* the listed document. Hub, menu, search and error pages fail, as do pages
   for a different document.
4. **Filter 2, full text**: Jev 1.14 judged whether the text is the whole document, not a summary, an abstract
   or a fragment. **A source is in this package when both answers were yes and full.**
5. **Saved copies**: for links that fail now, the team's own saved copy of the text (from its crawl in Nov 2026)
   was judged the same way. 424 sources are in the package through their saved copy
   (`Text from` = "team's saved copy").
6. **Labels**: Jev 1.14 then answered the classification questions below on the same text.

Duplicate links (the same address with or without `https://`, `www.` or a trailing slash) count as one
source. A source listed in several regions shows all of them in `Region`.

The team's own earlier pipeline (a filter and an AI rubric, column `Team stage`) is separate from this one. It is
kept for reference: 2,737 of these sources are in the team's dataset of
21 Nov 2026 and carry the team's annotations (the `Team:` columns); the rest were dropped or not passed by
the team's pipeline, often because the page could not be read then.

## What Jev 1.14 was asked

Jev 1.14 (`typesafe/jev-1.14-20261014`, TypeSafe's decision model, called through OpenRouter's Decisions API)
answers typed questions about a text: for each it returns a choice and a probability for every option. It
writes no reasons. Each source was judged on its whole text (for physical AI, also the passages
around every mention of robots, drones, vehicles and similar machines, with a count); texts over 150,000 characters
(685 sources) were shown as the first 120,000 and the last 30,000 characters.

| Question | Options |
|---|---|
| Governance document: does the source itself govern or prescribe? A paper, report or news story about a rule is no. | yes / no / unclear |
| Kind of document | law_or_regulation, bill_or_draft, treaty_or_international, strategy_or_policy, guideline_code_or_principles, standard, court_decision, consultation, other_instrument, not_governance, unclear |
| About AI | yes (a main topic) / partly (discussed substantively) / no (absent or in passing) |
| About robots, drones or automated vehicles, whether or not called AI | probability; yes at 0.5 or more |
| Physical AI relevance (as in the Tier 1 codebook) | central (the main subject) / relevant (a section, several provisions or a full paragraph) / passing (an example or list item) / irrelevant |
| Main physical AI type | industrial_robot, service_or_care_robot, humanoid, surgical_or_medical_robot, road_vehicle, drone, maritime_or_rail, farm_robot, autonomous_weapon, exoskeleton_or_prosthetic, space_or_extreme, robots_in_general, other, none |
| Embodiment | physical / software_only (software called a robot or agent) / mixed / none |

"Physical AI" means robots, autonomous or automated vehicles, drones and unmanned aircraft, autonomous vessels
and weapons, exoskeletons and other machines that sense and act in the physical world; software "robots" such
as chatbots or trading bots do not count. `Jev 1.14: physical AI` is yes when the relevance is central or relevant.
The full wording, with the criteria for each option, is in `jev114_questions.json`.

### Totals

Governance documents by kind (Jev 1.14):

| Kind | Sources |
|---|---|
| law_or_regulation | 954 |
| strategy_or_policy | 595 |
| guideline_code_or_principles | 543 |
| not_governance | 503 |
| bill_or_draft | 240 |
| other_instrument | 190 |
| treaty_or_international | 77 |
| consultation | 68 |
| court_decision | 43 |
| standard | 21 |

Physical AI relevance: central 2,644, relevant 611,
passing 1,166, irrelevant 4,270.

Physical AI sources (central or relevant) by main type:

| Type | Sources |
|---|---|
| robots_in_general | 983 |
| industrial_robot | 468 |
| drone | 395 |
| road_vehicle | 351 |
| service_or_care_robot | 312 |
| autonomous_weapon | 257 |
| humanoid | 148 |
| surgical_or_medical_robot | 100 |
| none | 83 |
| other | 50 |
| maritime_or_rail | 32 |
| space_or_extreme | 28 |
| exoskeleton_or_prosthetic | 24 |
| farm_robot | 24 |

By region (a source listed in several regions counts in each):

| Region | Sources |
|---|---|
| Europe | 3,940 |
| Asia | 1,643 |
| USA | 1,143 |
| Africa | 726 |
| Latin America and Caribbean | 680 |
| Middle East | 529 |
| Canada and Greenland | 391 |
| Oceania | 311 |
| Global | 26 |

More totals are in the Counts sheet.

## How far to trust the labels

- **No person has checked them.** Read a random sample in your area before relying on a count.
- **Probabilities.** `P(...)` columns give Jev's probability for the main options; `Jev 1.14: how sure` gives
  its top answer and probability for each question. `Jev 1.14: weak call` is TRUE for the 1,164
  sources where any of the three top probabilities is below 0.6.
- **A second opinion.** The `Router:` columns are the answers of Jev Router (which picked a model per source,
  mostly OpenAI GPT-6 Luna, with short reasons) to the same questions. The two agree on all three for
  7,292 sources (83.9%); column `Jev and router agree`.
  Where Jev is sure (top probability 0.9 or more) they agree far more often. In a sample of disagreements we read,
  the router's answer was more often the right one, so a disagreement is a good reason to look.

| Question | Jev 1.14: yes | Router: yes | Agree | Share where Jev is sure | Agree where Jev is sure |
|---|---|---|---|---|---|
| Governance document | 3,234 | 3,199 | 95.1% | 77.1% | 99.6% |
| About AI (yes / partly / no) | 5,319 | 5,217 | 91.8% | 80.6% | 98.4% |
| Physical AI (yes / no) | 3,255 | 3,062 | 96.1% | 91.2% | 99.1% |

- **Governance yes, kind not_governance.** Jev answers each question separately. For 503 sources it says
  yes to governance document but gives not_governance as the kind; treat those as uncertain.

## About the texts

- Plain UTF-8, extracted by machine from the web page or PDF. Expect leftovers: menus, headers and footers,
  cookie notices, page numbers, broken lines and hyphenation, and tables flattened to text.
- In the document's own language; many are not in English.
- `Text from` = "team's saved copy" (424 sources): the team's crawler cut those texts at 20,000 characters.
- Lengths vary widely (median 3,359 words; 155 texts have under 100 words, mostly short web pages
  such as press releases; the longest has 652,073 words).
- Some sources are the same document at two different links, or a translation of another source.
- The texts are copies of documents published online, kept for research. Copyright stays with their publishers:
  the texts are not republished here.

## Columns

The Columns sheet of `sources_8691.xlsx` describes every column. In brief:

- **Identity and listing**: `Source ID`, `Title`, `Link`, `Final address`, `Country or body`, `Region`, `Type`,
  `Found by`, `Team stage`, `Why it stopped there`, `Rows in team's sheet`.
- **Text**: `Text file`, `Text from`, `Format`, `Characters`, `Words`, `Page title (re-fetch)`.
- **Jev 1.14** (blue in the workbook): the answers, probabilities, `how sure` and `weak call`.
- **Router** (grey): the router's answers and reasons, and `Jev and router agree`.
- **Team** (green): the team's rubric result and its annotations for sources in its dataset. The tags
  (Sectors, Topics, Robot types, Robot rules about) were found by word lists, not read.

## JSONL fields

Each line of `jev114_answers_8691.jsonl`:

```
{"source_id": "...", "link": "...", "text_from": "re-fetched 5 Dec 2026" | "team's saved copy",
 "model": "typesafe/jev-1.14-20261014",
 "link_check":    {"answer": {page_kind, link_match, listing_title_ok, full_text, ...}, "probabilities": {...}, "prompt_version": "..."},
 "governance_ai": {"answer": {governance_document, governance_kind, about_ai, autonomous_systems, ...}, "probabilities": {...}, ...},
 "physical_ai":   {"answer": {physical_ai_relevance, main_type, jev_main_type, embodiment, ...}, "probabilities": {...}, ...}}
```

`probabilities` maps each question to a probability for each option (yes/no questions give one number for yes).
The `*_reason` fields restate the top probabilities in words.
