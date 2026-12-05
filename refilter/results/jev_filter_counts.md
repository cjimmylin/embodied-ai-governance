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

The link-level table (`jev_link_results.xlsx`) is kept out of this public repository; it lists the
team's sources.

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
