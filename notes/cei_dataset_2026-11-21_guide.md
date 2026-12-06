# Guide to the CEI team dataset (snapshot of 21 November 2026)

[Project hub](https://cjimmylin.github.io/embodied-ai-governance/docs/index.html)

The CEI Data Science Team built a second, larger collection of AI-governance sources in November 2026. This guide says what it contains, how it was chosen, how it relates to the corpus in this repository, and what to watch for before building on it. It was written on 4 December 2026 from the team's spreadsheets and raw-data archives. The files themselves live in the team's shared Google Drive and are **not** copied into this public repository. Ask the project lead for the folder links.

CEI here is the **Center for Ethical Intelligence** (its site is aigov.ethical-intel.org), as the team's own files say. Earlier versions of the project hub, reports and talks in this repository expanded CEI as "Centre for Enterprise Innovation". That was an error; the project lead confirmed the name on 6 December 2026 and the text and HTML files were corrected. The report PDFs in `report/` were reprinted from the corrected HTML and the cover and closing slides of the expanded and keynote deck PDFs were re-rendered the same day; the two collection-round PDFs and the mainstage deck never carried the name. The two deck videos in `docs/videos/` were not re-rendered and still show the old name on their cover and closing frames.

## 1. What the shared folders hold

There are two folders. The smaller one is a subfolder of the larger one.

| Item | What it is |
|---|---|
| `AI_Governance_Sources_2026-11-21.xlsx` | **The dataset: 5,097 sources that passed the rubric.** Sheets: Read me, Sources, New since last run (2,901), Not on website yet (3,716), Columns explained, Counts. |
| `AI_Governance_All_Collected_2026-11-21.xlsx` | Everything collected: 26,402 rows (one per source per region), with how far each got and why it stopped. Sheets: Read me, From collected to dataset, All collected, Columns explained. |
| `Source_Documents/Sprint - Physical AI/<region>/<country>/` (the **smaller set**) | One Word file per Physical AI source. Each holds the source URL, issuer, type, rubric tier and the page text as the team's crawler saved it. File names end with the dataset ID, for example `[OCE-PB-C01321]`. |
| `Source_Documents/Non Sprint - General AI/<region>/<country>/` | The same for the sources about AI in general. |
| `For coders - raw data zips/…_core.zip` (93 MB, 5,338 files) | `01_baseline/`: each team member's original source list, labelled, with OpenAlex affiliations. `05_comparison/`: each region's search results compared with its member's baseline, plus new finds. `06_results/`: earlier spreadsheet snapshots (14, 17, 18 and 21 Nov), per-region rubric scores, labels and crawled texts (`_rubric_passed/<region>/{rubric,annotations,prefiltered}.csv`, `text/<cand_id>.txt`), and October regional reports and figures. |
| `For coders - raw data zips/…_michelle-run.zip` (25 MB, 3,632 files) | The sitemap harvest of government and regulator sites (19–21 Nov): crawled texts, Claude's read of every page, a 100-page sample check, re-reads of drone pages, and the rubric runs. |

Both folders cover all nine regions: Africa, Asia, Canada and Greenland, Europe, Global, Latin America and Caribbean, Middle East, Oceania and USA.

## 2. How the sources were chosen

| Found by | Collected | In the dataset |
|---|---|---|
| The team's searches of 8 regions (Sept–Oct 2026) | 19,427 | 3,257 |
| Physical AI searches (Nov 2026: self-driving vehicles, drones, autonomous weapons, medical and care robots) | 2,695 | 395 |
| The project lead's own list of sources (labelled "Jimmy's list" in the files) | 1,771 | 476 |
| A teammate's sitemap harvest of government and regulator sites (labelled "Michelle's sitemap harvest") | 2,509 | 969 |
| **All** | **26,402** | **5,097** |

What happened to them, in order:

1. **Open.** 2,256 could not be opened (dead links, blocked sites, empty pages), even after retrying through the Wayback Machine and the team's crawler.
2. **Filter.** 7,365 were dropped before judging. 5,318 of them are research papers whose titles do not name robots, humanoids or embodied AI. On 18 November Claude took a second look at these papers using the title and the first 150 words, and the likely ones were judged. In addition, 432 ministry menu pages were set aside, and 186 passed the filter but were never judged.
3. **Rubric.** Gemini applied "Dr. K's rubric" to 14,831 sources.
   - It first checks five gates: g1 can the text be read, g2 is it about AI, g3 is it about governance, g4 can it be attributed to an issuer, g5 is it in force.
   - It then scores the source from 0 to 6, from actionability, authority and currency, and sets a tier: **Core** (cite it), **Supporting** (useful background) or **Context only**.
   - 5,577 were rejected, 5,044 of them at g2 ("not about AI"). 3,893 were unresolved.
   - The sitemap pages were read by Claude first. The 1,332 that Claude rejected were not sent to Gemini.
4. **Passed.** 5,097 sources form the dataset. 264 more passed but duplicate a source already in the dataset.

The team's rule, at the project lead's request, is that the **rubric is a label, not a filter**: every collected source is kept with its result, so a rule can change later without searching again.

## 3. The dataset at a glance

- **Tier:** Core 1,610, Supporting 2,741, Context only 746.
- **Physical AI:** Yes 2,928 (robots 2,465, embodied / physical AI 307, humanoid robots 156); No 2,169 (AI in general).
- **Binding:** binding 755, not binding 2,600, draft or consultation 266, unclear 1,476.
- **Document type:**

  | Type | Count |
  |---|---|
  | Web page (other) | 1,355 |
  | Guideline or framework | 851 |
  | Strategy or policy | 823 |
  | Report or study | 761 |
  | Law or decree | 723 |
  | Standard | 291 |
  | News or announcement | 158 |
  | Regulation or circular | 135 |

- **Language:** English 4,199, Spanish 263, then Portuguese, French, Russian, Arabic, Korean, Japanese and others. 50 texts are garbled.
- **By region:**

  | Region | All | Core | Physical AI |
  |---|---|---|---|
  | Europe | 2,202 | 661 | 1,461 |
  | Asia | 862 | 246 | 520 |
  | USA | 552 | 234 | 320 |
  | Latin America and Caribbean | 435 | 138 | 112 |
  | Middle East | 305 | 66 | 146 |
  | Africa | 239 | 62 | 112 |
  | Oceania | 229 | 95 | 107 |
  | Canada and Greenland | 185 | 86 | 81 |
  | Global (international bodies) | 88 | 22 | 69 |

- **Website:** 1,381 of the 5,097 are on aigov.ethical-intel.org (checked 21 Nov); 3,716 are not.
- **Checks:** no source has been read by a person. Sectors, topics, robot types and robot-governance tags come from word lists. The rubric was applied by a language model.

### IDs

The dataset IDs combine a region code with the candidate ID. Examples: `AFR-C00058`, `EUR-MS-M…` (sitemap harvest), `OCE-PB-C01321` (physical AI searches), `OCE-J00560` (project lead's list).

The candidate ID's first letter gives the source:
- C: the team's searches
- J: the project lead's list
- M: the sitemap harvest
- P: physical AI searches

The full collection table, `06_results/_rubric_passed/all_sources_2026-11-21.csv` in the core archive, links `dataset_id` to `run` and `cand_id`. The crawled text is `…/text/<cand_id>.txt` within that run's region folder.

### Labels in the raw files

`all_regions_annotations_2026-11-18.csv` (4,128 rows, before the sitemap harvest) has these columns:
- `specificity`, `doc_type`, `binding` and `language`, each with its evidence string;
- word-list counts for 14 sectors, 14 topics, 9 robot types and 6 robot-governance themes;
- for rows added in November: 10 robot functions and 8 form factors (humanoid, legged, wheeled, road vehicle, aerial, marine, fixed arm, wearable);
- the rubric's `perspective` (regulatory/legal, academic, multilateral, standards body, civil society, industry), `lifecycle_stage` (an OECD-style AI lifecycle) and `layer` (model, human or both);
- `person_checked` (all "no").

## 4. How it relates to this repository

| | This repository (v5, 15 Nov) | Team dataset (21 Nov) |
|---|---|---|
| Unit | 3,328 usable documents from the "AI Robotics (Filtered Sources)" collection plus two agent rounds | 5,097 rubric-passed sources, 26,402 collected |
| Scope | Embodied AI; general AI kept as context | All AI governance; Physical AI flagged (2,928) |
| Labels | Claude, 39-field codebook (principles, mechanisms, binding status, bound parties, dates) | Gemini rubric tier and score, plus word-list tags |
| Person checked | No (200-document validation kit prepared) | No |

Matched by normalised link, about **2,200 of the 5,097 sources are already in this repository** (1,309 Physical AI, 892 general AI). About **2,900 are new** (1,619 Physical AI, 1,277 general AI).

## 5. Before building on it

1. **The rubric's "about AI" gate rejects drone and vehicle rules.** 620 of the 5,067 g2 rejections are about drones, unmanned aircraft, automated vehicles or robots, for example national drone regulations. In this repository's study, drone, vehicle and machinery law is the main way robots are governed. Only 8 drone pages from the sitemap harvest were put back. A study of embodied AI should re-admit these, which follows from the team's own rule that the rubric is a label.
2. **263 dataset sources have no text in the archives.** They are mostly from the November physical-AI searches. Their text exists only as the Word files in Drive, which can be read one at a time through the Drive connector.
3. **The binding labels come from document type, not from reading.** For example, `binding_evidence` says "doc_type=strategy_or_policy". An October review of the Middle East set found academic papers tagged binding, so binding counts need re-labelling before analysis.
4. **Duplicates and translation pairs remain.** Examples are an English and a Hebrew version of one national programme, and an English and an Arabic version of one charter. Some sources are pages that only list other pages.
5. **The unresolved group (3,893) is the first one to look at again,** as the team's own notes say.

## 6. Getting the files into a session

The Drive files are link-shared, so a session can download them directly:

```
https://drive.google.com/uc?id=<file id>&export=download
```

For large files, use the `drive.usercontent.google.com` form of that address with `&confirm=t`. Ask the project lead for the IDs; they are not recorded in this public repository.

Keep downloaded source texts out of the repository, which does not redistribute source documents.
