# Re-checking every collected source: accurate link and full text (Jev, 5 December 2026)

Scope: every distinct link in the CEI team's `AI_Governance_All_Collected_2026-11-21.xlsx`
(26,402 rows, 24,032 distinct links once a source listed under several regions is counted once).

Method:
1. **Fetch** every link again on 5 December 2026 (`scripts/fetch_links.py`): status, final address,
   readable text (pdftotext for PDFs, trafilatura for web pages).
2. **Filter 1, accurate link** (`scripts/jev_check.py`, prompt `jev-linkcheck-v2`): for every link that
   opened with readable text, Jev Router on OpenRouter reads the listing (title, issuer or country,
   type, region) and an excerpt of the page (first 1,200 words, 200 from the middle, last 300, plus the
   word count) and says whether the page is the listed document. Only "yes" passes; "partial" (the
   document's own page, but only a summary or landing page) is counted apart. Links that did not open
   fail without a model call.
3. **Filter 2, full text:** of those, Jev says whether the page holds the whole document. Only "full" passes.

Jev Router picks a model for each request, so the model behind each answer is recorded in the
link-level table. 0 of 16,221 requests failed; the whole check cost $11.72.

The full link-level table for all 24,032 links (`jev_link_results.xlsx`) is not in this repository.
The 8,691 sources that pass both Jev 1.14 filters, with their labels, are in
[`refilter/sources_8691/`](../sources_8691/README.md) (table and labels; the document texts are not included).

## What is left after the two Jev filters

24,032 distinct links (the team's 26,402 spreadsheet rows, with repeats across regions removed).

| Step | Links left | Share of all |
|---|---|---|
| All distinct links | 24,032 | 100% |
| Opened with readable text | 16,213 | 67% |
| **Filter 1: accurate link** (Jev: the page is the listed document) | **9,893** | 41% |
| **Filter 2: full text** (Jev: the page holds the whole document) | **8,503** | 35% |

The 8,503 links that pass both cover 9,160 of the 26,402 spreadsheet rows.

### Why links dropped out

| Reason | Links |
|---|---|
| did not open: site refuses automated readers | 4,731 |
| did not open: no answer (timeout or connection error) | 1,306 |
| opened: no readable text | 1,028 |
| did not open: page not found | 513 |
| did not open: site error | 200 |
| did not open: domain gone | 41 |
| opened, but Jev link match = no | 4,206 |
| opened, but Jev link match = partial | 2,034 |
| opened, but Jev link match = unsure | 80 |
| accurate link, but Jev full text = none | 1,100 |
| accurate link, but Jev full text = abstract_only | 169 |
| accurate link, but Jev full text = partial | 121 |

### By the team's stage

| Team stage                                               |   Links |   Opened with text |   Filter 1 |   Filter 2 | left after both   |
|:---------------------------------------------------------|--------:|-------------------:|-----------:|-----------:|:------------------|
| 1. Could not be opened                                   |    2176 |                792 |        373 |        287 | 13%               |
| 2. Dropped by the filter                                 |    6436 |               3704 |       2399 |       2277 | 35%               |
| 2b. Passed the filter, not sent to the rubric            |     154 |                105 |         66 |         59 | 38%               |
| 2c. Set aside (ministry menu pages)                      |     432 |                422 |        193 |         89 | 21%               |
| 3. Rubric: Rejected                                      |    5122 |               3856 |       2112 |       1494 | 29%               |
| 3. Rubric: Unresolved                                    |    3438 |               1895 |       1076 |        942 | 27%               |
| 3c. Rejected by Claude's first read (not sent to Gemini) |    1332 |               1328 |        960 |        890 | 67%               |
| 4. Passed: in the dataset                                |    4888 |               4066 |       2693 |       2450 | 50%               |
| 4b. Passed: same document already in the dataset         |      54 |                 45 |         21 |         15 | 28%               |
| All                                                      |   24032 |              16213 |       9893 |       8503 | 35%               |

### By how the source was found

| Found by                   |   Links |   Filter 1 |   Filter 2 |
|:---------------------------|--------:|-----------:|-----------:|
| Jimmy's list               |    1770 |       1090 |        786 |
| Michelle's sitemap harvest |    2509 |       1820 |       1668 |
| Our searches (Sept to Oct) |   17422 |       5963 |       5187 |
| Physical AI searches (Nov) |    2331 |       1020 |        862 |

### Model check

16,221 links sent to Jev Router; 0 model errors; total cost $11.72.

| Model the router picked | Requests |
|---|---|
| openai/gpt-6-luna | 13,495 |
| deepseek/deepseek-v4.1-flash-1017 | 1,711 |
| z-ai/glm-5.4 | 353 |
| google/gemini-4-hydrogen | 203 |
| meta/muse-spark-1.2 | 135 |
| openai/gpt-6.2-sol | 124 |
| moonshotai/kimi-k3.1-pro | 115 |
| google/gemini-4-neon | 49 |
| anthropic/claude-opus-5.5 | 19 |
| openai/gpt-6.2-astra | 9 |
| moonshotai/kimi-k3 | 6 |
| google/gemini-4-carbon | 2 |

## Appendix: what the fetch returned (rule-based, before the model)


| What came back | Links | Share |
|---|---|---|
| opened: readable text | 14,967 | 62% |
| blocked: site refuses automated readers | 5,977 | 25% |
| opened: no readable text | 1,028 | 4% |
| no answer (connection error) | 1,028 | 4% |
| dead: page not found (404/410) | 513 | 2% |
| no answer (security certificate error) | 243 | 1% |
| site error (5xx) | 153 | 1% |
| dead: domain gone | 41 | 0% |
| no answer (timeout) | 35 | 0% |
| other error (405) | 29 | 0% |
| other error (406) | 9 | 0% |
| other error (400) | 6 | 0% |
| other error (409) | 2 | 0% |
| other error (420) | 1 | 0% |

### The 14,967 that opened with readable text

| First guess at full text | Links |
|---|---|
| likely full | 5,838 |
| short page | 4,807 |
| medium page | 4,077 |
| short PDF | 218 |
| near empty | 27 |

Listed title's words found on the page: median 100%; at least half of them in 13,023 of 14,877.

### By the team's stage

| Stage                                                    |   blocked |   dead |   no answer |   opened |   other error |   site error |   All |
|:---------------------------------------------------------|----------:|-------:|------------:|---------:|--------------:|-------------:|------:|
| 1. Could not be opened                                   |       405 |    257 |         287 |     1197 |             6 |           33 |  2185 |
| 2. Dropped by the filter                                 |      2832 |     50 |         154 |     3368 |            15 |           28 |  6447 |
| 2b. Passed the filter, not sent to the rubric            |        17 |      4 |          24 |      101 |             0 |            2 |   148 |
| 2c. Set aside (ministry menu pages)                      |         6 |      0 |           1 |      422 |             0 |            3 |   432 |
| 3. Rubric: Rejected                                      |       729 |    146 |         306 |     3896 |             9 |           35 |  5121 |
| 3. Rubric: Unresolved                                    |      1470 |     25 |         248 |     1681 |             6 |           30 |  3460 |
| 3c. Rejected by Claude's first read (not sent to Gemini) |         1 |      1 |           0 |     1328 |             0 |            2 |  1332 |
| 4. Passed: in the dataset                                |       512 |     70 |         284 |     3958 |            11 |           19 |  4854 |
| 4b. Passed: same document already in the dataset         |         5 |      1 |           2 |       44 |             0 |            1 |    53 |
| All                                                      |      5977 |    554 |        1306 |    15995 |            47 |          153 | 24032 |

### Blocked or failed links on research-paper sites

3,552 of the 8,037 links that did not open are on publisher or DOI sites.

## Recovery from texts already obtained (5 December 2026)

For the 9,466 links that failed on re-fetch (7,819 did not open; 1,647 opened but returned a block or
error page), `scripts/match_saved_texts.py` looked for a text the team had already saved, in the
team's raw-data archives of 21 November (core and Michelle's sitemap run). The saved texts were then
put through the same Jev check (`scripts/jev_check.py`, same prompt; 1,093 requests, $0.94).

| | Links |
|---|---|
| Failed on re-fetch | 9,466 |
| The team saved a text for it | 1,093 (1,035 of them in the team's dataset) |
| ... of which retrieved by Firecrawl scrape | 72 |
| Saved text passes filter 1 (accurate link) | 712 |
| Saved text passes filter 2 (full text) | **478** (38 of them from Firecrawl) |
| Accurate link, but the saved text is cut short | 178 |

The team's crawler cut saved texts at 20,000 characters (about 3,000 words); 255 of its saved files
stop at exactly that length. Most of the 178 "cut short" verdicts are this cap, not a wrong link.

| Step | Re-fetch only | With the team's saved texts |
|---|---|---|
| Filter 1: accurate link | 9,893 | 10,605 |
| Filter 2: full text | 8,503 | 8,981 |

| Team stage                                               |   Filter 2 (re-fetch) |   Recovered |   Filter 2 (with recovery) |
|:---------------------------------------------------------|----------------------:|------------:|---------------------------:|
| 1. Could not be opened                                   |                   287 |           0 |                        287 |
| 2. Dropped by the filter                                 |                  2277 |           0 |                       2277 |
| 2b. Passed the filter, not sent to the rubric            |                    59 |           0 |                         59 |
| 2c. Set aside (ministry menu pages)                      |                    89 |           0 |                         89 |
| 3. Rubric: Rejected                                      |                  1494 |           0 |                       1494 |
| 3. Rubric: Unresolved                                    |                   942 |           1 |                        943 |
| 3c. Rejected by Claude's first read (not sent to Gemini) |                   890 |          46 |                        936 |
| 4. Passed: in the dataset                                |                  2450 |         431 |                       2881 |
| 4b. Passed: same document already in the dataset         |                    15 |           0 |                         15 |
| All                                                      |                  8503 |         478 |                       8981 |

The team kept texts mainly for sources that passed its rubric: every one of the 1,035 dataset links
that failed on re-fetch has a saved text, but rejected, unresolved and filtered-out sources almost
never do. Firecrawl appears as the retrieval method for 94 sources in the team's prefilter tables;
Michelle's three rubric runs fetched every page directly.

A further 305 failed links (none of them in the team's dataset: 141 rejected by the rubric, 109 that
the team could not open, 40 unresolved, 15 others) have usable text in this repository's own corpus,
from the files the regional teams downloaded in round 1. Those files sit in Google Drive with private
sharing, so they were not re-checked by Jev here.

Not searched: the team's core archive of 3 December (166 MB) and the earlier archives (3, 14 and 18
November, the 18 November paper screen, the 19 November sitemap side channel, the 17 November USA
physical-AI trial). They are not link-shared, so a cloud session cannot download them. The regional
rubric runs that judged most of the 14,831 rubric sources, with their own crawl texts and any
Firecrawl fetches, would be in those archives.

## Governance document and about AI (5 December 2026)

For the 8,981 sources that pass both filters (counting the team's saved copies), Jev Router read the
text again (`scripts/jev_classify.py`, prompt `jev-classify-v1`; 8,503 from the page, 478 from the
team's saved copy; $6.78) and answered: is it a governance document (does it itself govern or
prescribe, as in the Tier 1 codebook), is AI a topic (yes / partly / no), and is it substantively about
robots, drones or automated vehicles, whether or not it calls them AI.

| Team stage | Sources | Governance document | ... and about AI (yes or partly) | ... about robots, drones or vehicles but not AI |
|---|---|---|---|---|
| 1. Could not be opened | 291 | 207 | 117 | 14 |
| 2. Dropped by the filter | 2,279 | 286 | 173 | 21 |
| 2b. Passed the filter, not sent to the rubric | 57 | 46 | 42 | 1 |
| 2c. Set aside (ministry menu pages) | 89 | 18 | 1 | 0 |
| 3. Rubric: Rejected | 1,494 | 836 | 128 | 134 |
| 3. Rubric: Unresolved | 957 | 460 | 313 | 55 |
| 3c. Rejected by Claude's first read | 936 | 224 | 122 | 19 |
| 4. Passed: in the dataset | 2,863 | 1,036 | 960 | 67 |
| 4b. Passed: same document already in the dataset | 15 | 10 | 10 | 0 |
| **All** | **8,981** | **3,123** | **1,866** | **311** |

About AI across the 8,981: yes 5,513, partly 766, no 2,702. Kinds of governance document: law or
regulation 840, strategy or policy 703, guideline, code or principles 668, other instrument 465, bill
or draft 225, consultation 91, treaty or international 57, court decision 37, standard 37. Jev gave
high confidence for 8,250. GPT-6 Luna answered 93% of requests.

## Physical AI (6 December 2026)

For the same 8,981 sources, Jev Router judged how much each is about physical AI (`scripts/jev_classify.py
--task physical_ai`, prompt `jev-physical-ai-v1`; $7.54), with the Tier 1 codebook's levels: central,
relevant (a section, several provisions or a full paragraph), passing, irrelevant. Physical AI means
robots, autonomous or automated vehicles, drones and unmanned aircraft, autonomous vessels and weapons,
exoskeletons and other machines that sense and act in the physical world; software "robots" do not
count. Besides the start, middle and end of the text, Jev saw the passages around every robot, drone or
vehicle word anywhere in it. "Physical AI" below means central or relevant.

Central 2,443, relevant 683, passing 1,391, irrelevant 4,464 (high confidence for 8,285).

| Team stage | Sources | Physical AI | Governance document and physical AI | ... and about AI | ... but not about AI |
|---|---|---|---|---|---|
| 1. Could not be opened | 291 | 56 | 42 | 28 | 14 |
| 2. Dropped by the filter | 2,279 | 1,239 | 70 | 49 | 21 |
| 2b. Passed the filter, not sent to the rubric | 57 | 14 | 11 | 10 | 1 |
| 2c. Set aside (ministry menu pages) | 89 | 0 | 0 | 0 | 0 |
| 3. Rubric: Rejected | 1,494 | 343 | 158 | 23 | 135 |
| 3. Rubric: Unresolved | 957 | 366 | 142 | 85 | 57 |
| 3c. Rejected by Claude's first read | 936 | 137 | 39 | 23 | 16 |
| 4. Passed: in the dataset | 2,863 | 968 | 273 | 208 | 65 |
| 4b. Passed: same document already in the dataset | 15 | 3 | 3 | 3 | 0 |
| **All** | **8,981** | **3,126** | **738** | **429** | **309** |

Main systems in the 738 governance documents on physical AI: drones 242, road vehicles 183, robots in
general 133, autonomous weapons 61, service or care robots 29, industrial robots 26, other 64.

Against the team's own Physical AI flag (dataset sources passing both filters): of the 1,621 the team
marked Yes, Jev rates 894 central or relevant, 342 passing and 385 irrelevant; of the 1,242 marked No,
it rates 74 central or relevant. Jev answers can differ between language versions of one document (the
EU AI Act came out "relevant" in one version and "passing" in another), so check a sample before
reporting these as counts.

## Jev itself as the judge (Jev 1.14, 6 Dec 2026)

Jev Router passes each request to another model (mostly OpenAI GPT-6 Luna for the governance and AI
questions; Luna or DeepSeek for most physical AI answers). Jev itself, TypeSafe's decision model
(`~typesafe/jev-latest`, which resolved to `typesafe/jev-1.14-20261014`), writes no text: it answers typed
questions through OpenRouter's Decisions API (`POST /api/alpha/decisions`) with a choice and a probability
for every option, at $0.042 per million input tokens. `scripts/jev_decide.py` asks it the router runs'
questions on the same listing and text and writes records in the same form, so the other scripts read them
unchanged. The "reason" fields hold its top probabilities.

**Whole text, not an excerpt.** In a 300-link pilot given the router runs' excerpt (start, middle and end),
Jev called 74 of 154 complete documents "partial", with probabilities near 0.5: the excerpt's cuts looked
like gaps. Given the whole text (cut in the middle only beyond 150,000 characters), its filter-2 verdicts
agreed with the router's on 93% of the pilot links (151 passes against 154). The full runs use the whole
text. The pilot also showed Jev calling a hub or profile page "the listed document" when the listing names
that very page; the question now says such pages are "no".

**Link check, all 16,221 links that opened with text** ($5.16, no errors):

| Filter (before recovery) | Jev Router | Jev 1.14 | Both | Agreement |
|---|---|---|---|---|
| 1: accurate link | 9,893 | 9,816 | 8,739 | 86.2% |
| 2: full text | 8,503 | 8,267 | 7,696 | 91.5% |

The decision workbook and filtered view first used the router's filters; they now use Jev 1.14's (below).

**Governance, AI and physical AI, the 8,981 sources that pass both filters** ($4.51 and $4.69, no errors),
same text as the router read:

| Question | Jev Router | Jev 1.14 | Both | Router only | Jev 1.14 only | Agreement |
|---|---|---|---|---|---|---|
| Governance document = yes | 3,123 | 3,189 | 2,945 | 178 | 244 | 95.3% |
| About AI = yes | 5,513 | 5,616 | 5,336 | 177 | 280 | 94.9% |
| About AI = yes or partly | 6,279 | 6,306 | 6,098 | 181 | 208 | 95.7% |
| Physical AI = yes (central or relevant) | 3,126 | 3,319 | 3,052 | 74 | 267 | 96.2% |

They agree on all three for 7,584 sources and differ on at least one for 1,397. Where Jev's top
probability is 0.9 or more (6,858 sources for governance, 7,268 for AI, 7,376 for physical AI), agreement
is 99.6%, 98.5% and 99.5%; a third of the disagreements are Jev calls below 0.6. In a sample of
disagreements the router's reasoned answers were more often right: Jev counted papers that use robots
only as examples as physical AI, and complaint forms and agency pages as governance documents. Jev was right
in some cases the router missed (EU Regulation 2019/2144 on vehicle type approval, which covers automated
vehicles). Use Jev as a cheap second opinion: where the two agree and Jev is sure, accept; send the
disagreements to a person.

### Switched to Jev 1.14's filters

The workbook (`build_decision_sheet.py ... --jev114 ... --decider`) and the filtered view now take both
filters and the recommended decision from Jev 1.14. The team's saved copies for links that failed were
matched again from Jev's verdicts (1,120 copies; Jev judged them for $0.27):

| Step | Jev 1.14, re-fetch only | Jev 1.14, with the team's saved copies | Jev Router, with saved copies |
|---|---|---|---|
| Filter 1: accurate link | 9,816 | 10,565 | 10,605 |
| Filter 2: full text | 8,267 | 8,691 | 8,981 |

The 8,691 sources cover 9,396 of the team's 26,402 rows (Keep 9,396 rows; Check 12,616; Drop 4,390).
Both models answered the governance, AI and physical AI questions for all 8,691 (earlier answers reused
where the text was the same; 596 new Jev calls, about 590 new router calls):

| Question | Jev Router | Jev 1.14 | Both | Agreement |
|---|---|---|---|---|
| Governance document = yes | 3,199 | 3,234 | 3,003 | 95.1% |
| About AI = yes | 5,217 | 5,319 | 5,040 | 94.8% |
| About AI = yes or partly | 5,956 | 5,999 | 5,779 | 95.4% |
| Physical AI = yes | 3,062 | 3,255 | 2,989 | 96.1% |

By Jev 1.14: 740 governance documents on physical AI, 420 of them also about AI (yes or partly).
The two models agree on all three questions for 7,292 of the 8,691 sources.
