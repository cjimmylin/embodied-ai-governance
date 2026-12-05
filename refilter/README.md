# Re-filtering everything the team collected (from 5 December 2026)

The team's 21 November spreadsheet lists 26,402 collected sources: 24,032 distinct links. Only the 5,097 that passed the team's rubric have saved texts. This folder re-checks all of them from scratch.

## Step 1: does the link open? (done, 5 December, no model)

[`scripts/fetch_links.py`](scripts/fetch_links.py) fetched every distinct link once, with up to 2 requests at a time per site, and saved the readable text: PDFs through pdftotext, web pages through trafilatura. [`scripts/summarise_fetch.py`](scripts/summarise_fetch.py) sorted the results. The texts are kept out of the repository.

| What came back | Links |
|---|---|
| Opened, with readable text | 14,965 (62%) |
| Opened, but no readable text | 1,034 |
| Blocked: the site refuses automated readers (mostly publishers and DOI links) | 5,956 |
| No answer (connection, certificate or timeout errors) | 1,313 |
| Dead (404/410, or the domain no longer exists) | 551 |
| Other site errors | 213 |

Of the 8,033 links that did not open, 3,553 are on publisher or DOI sites. Many of those papers are probably open access elsewhere, which OpenAlex or Unpaywall could find.

## Step 2: is it the listed document, and is it the full text? (first estimate, rules only)

These are rules of thumb. The model check (the Jev model on OpenRouter) still has to make the real call.

- **Matches the listed title:** at least half of the listed title's words appear on the page for 13,058 of the 14,965.
- **Full text, judged by length:**
  - "likely full" means a PDF of at least 800 words, or a web page of at least 1,500;
  - "medium" means a web page of 300 to 1,500 words;
  - "short" means anything shorter.

| Among the 13,058 that match | Links |
|---|---|
| Likely full | 5,317 |
| Medium page | 3,916 |
| Short page or short PDF | 3,815 |
| Near empty | 10 |

So, by these rules, **about 5,300 sources are left after both filters, and about 9,200 if medium-length pages count**. About 2,700 of the 9,200 already passed the rubric; about 2,400 were dropped by the keyword filter before the rubric, about 2,050 were rejected by the rubric and about 970 were left unresolved by it.
