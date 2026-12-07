# Digest of the "CEI AI Gov" working session, 30 Oct to 15 Nov 2026

[Project hub](https://cjimmylin.github.io/embodied-ai-governance/docs/index.html)

A record of the earlier Claude Code session that built this repository (versions 1 to 5), kept so later sessions can continue the work. Private identifiers (Drive file and folder IDs, the private volunteer Google Sheet link, usage costs) are left out because this repository is public.

Prepared 4 Dec 2026 from the session transcript (list_events) and the current repository checkout.

## 0. Coverage and how this digest was built

- The session is very large and was compacted several times. The event API returns 100 raw events per page, and during busy periods that is only 1 to 3 minutes of session time.
- **Read verbatim:** everything from **2 Nov 2026 18:00 UTC to the end (15 Nov 00:58 UTC)**. That is 61 pages, and it includes the last compaction summary (6 Nov 17:28 UTC), which recaps the earlier work.
- **Not read verbatim:** 30 Oct to 2 Nov 18:00. That stretch covers v1 to v4 and the start of round 3. For it I used three sources:
  - the compaction summary's list of topics;
  - git history (it starts 31 Oct with v4);
  - the repo's own documents (README, report/stage1_checkpoint.md, stage2_analysis_plan.md, brief.md, v5_summary.md, methods_review_and_revision.md, HUMAN_ASSISTANCE.md, docs/index.html).
- If the exact wording of early requests matters, the earlier part of the session transcript can still be paged back from 2 Nov 18:00.
- Times below are UTC.

## 1. Project in one paragraph

**"Who governs the robots?"** is a quantitative content analysis of how embodied AI is governed worldwide: robots, drones, autonomous vehicles, care, companion and humanoid robots. It was done for the CEI "AI Robotics" project, and is also described as the CEI AI-governance database work. Note: CEI is the **Center for Ethical Intelligence** (aigov.ethical-intel.org), as the CEI team's own spreadsheets (21 Nov 2026) say and the project lead confirmed on 6 December 2026. Earlier versions of the hub page and talks expanded it wrongly as "Centre for Enterprise Innovation"; the text and HTML files have been corrected.

**Research aims** (report/stage2_analysis_plan.md):
- **(A) Landscape:** document classes, binding versus soft law, timeline, geography, language.
- **(B) What is governed:** prevalence of each embodied category, and a "governance gap" index (research share minus instrument share).
- **(C) How it is governed:** salience of 20 principles (absent / mentioned / spelled out), embodied-specific principles (physical safety, proximity, liability, autonomy level, certification), mechanisms (risk tiers, conformity assessment, liability, human oversight, bans), stance, the personhood debate, and a reference network.
- **(D) Regional comparison.**
- **(E) Trends from 2024 to 2026.**
- **(F) Robustness:** inter-model kappa, test-retest, lexicon validation, collector-bias checks, coverage limits.

**Repository:** GitHub **cjimmylin/embodied-ai-governance** (public; all work committed straight to `main`, no other branches or PRs).
- In the old container the working clone was `/home/user/embodied-ai-governance-v5`.
- This container's checkout, `/home/user/embodied-ai-governance`, is at the latest commit, `1a8de86` (15 Nov 00:58, "Add a database export of the usable documents").
- **GitHub Pages** is on, serving from the repo root. The root `index.html` redirects to `docs/index.html`, and `.nojekyll` is present. Public hub: https://cjimmylin.github.io/embodied-ai-governance/docs/index.html

## 2. Corpus, rounds and versions

**Round 1 (v1, "stage 1").** Source: the **CEI "AI Robotics (Filtered Sources)" Google Drive collection**, gathered by **eight regional teams**. The folders are:
- 1. Africa
- 2a. North America - USA
- 2b. North America - Canada, Greenland
- 3. Latin America - Caribbean
- 4. Asia
- 5. Middle East
- 6. Europe
- 7. Oceania

Each region has a "sprint" set and a "Database (non-sprint)" set, plus README files and `Filtered-Sources_Manifest_2026-10-13.xlsx`.

Stage-1 numbers:
- 2,557 files downloaded from Drive, plus 24 recovered through the Drive text reader.
- 3,586 unique documents after deduplication; 3,450 canonical documents annotated.
- 180 sprint sources were never captured (`data/not_captured.csv`).

In the old container the Drive copy was at `/home/user/drive-src`, with converted markdown in `/home/user/drive-md-out/AI Robotics (Filtered Sources-md)/...`.

**v2.** Corrected v1 after six adversarial reviews by AI agents. v2 reported only 5 binding robot rules.

**Round 2 (v3).** AI collector agents plus API harvests searched sources the web search had missed:
- legal databases: EUR-Lex CELLAR SPARQL and EuroVoc, legislation.gov.uk, Japan e-Gov, the gov.cn policy library, the Federal Register of Legislation, eCFR, the Brazil Câmara;
- treaty archives, standards catalogues and regulator sites.

v3 counted every legal text and reported 299 binding instruments. That figure was inflated.

**v4 (31 Oct).** A second set of six adversarial reviews of v3. Reviewer personas: data scientist, AI/LLM-annotation researcher, ICLR-style reviewer, journalist, governance expert, dashboard/visualisation expert. Changes:
- a new counting unit, "principal instruments" (a law counted once with its amendments, without paperwork);
- AI-content tiers;
- collection round treated as a covariate;
- a CJK-aware excerpt cleaner, with all Chinese, Japanese and Korean documents re-annotated;
- 157 audited corrections;
- a round-2 reliability sample (Opus versus Sonnet, median kappa 0.86);
- precision audit 1 (54% of n=100 of v3 binding).

v4 counts: 3,165 usable documents, 505 principal embodied instruments, 195 binding, 15 naming AI.

**Round 3 (v5, 2 Nov), run by agents alone:**
- Four collector agents re-fetched 206 targets (189 round-2 binding instruments never read, plus 17 reference-list items) with an honestly identified crawler (`CEI-AI-Robotics-collector/1.0`; no browser spoofing). Outcome: 113 saved, 8 partial, 74 blocked, 9 irrelevant, 2 not found.
- A harvest with new terms (service, care, exoskeleton, humanoid, collaborative, delivery robots; EuroVoc) added only about 8 principal instruments.
- Full-text re-reads of 104 truncated instruments (class unchanged in 96%, relevance in 88%).
- A supplementary schema on all principal instruments: bound parties, entry-into-force, application and repeal dates, legal effect of standards, robot-provision year.
- Second precision audit: joint precision **73% (64 to 81)**, n=100 of 195 (seed 2027).
- A 200-document human-validation kit (`data/human_validation/`).

v5 counts: 3,320 usable documents, 1,704 embodied, **598 principal embodied, 278 binding, 25 naming AI, 201 with autonomy provisions**.

**Corrections on 14 and 15 Nov** (see section 3). The current counts are:
- **3,328 usable documents**
- embodied set **1,706**
- research papers about robots **511**
- companion, care and humanoid documents **430**
- all binding instruments **666**
- governance documents **1,859** (after the first fix)
- **binding rules that reach robots: still 278**

**Codebook and annotation** (`codebook/codebook.md`, `schema.json`, `lexicons.json`, `taxonomies.md`; supplement: `supplement_v5_schema.json` and `supplement_v5_prompt.md`):
- Field blocks: A bibliographic, B jurisdiction, C genre/doc_class, D embodied scope/taxonomy, E governance content (20 principles scored 0/1/2, mechanisms, stance), F quality/summary. This is the "39 questions".
- Labels come from the Claude Code CLI in non-interactive mode with a fixed prompt and JSON schema. Main labeller: Claude Sonnet 5.5, policy v2, blind, `--head 100000 --mid 6000 --tail 4000`. Reliability checks used Claude Opus 5.5.
- Prompt hash 8d4d83e909f0. Model inputs (`annotations/*/_inputs/`) are git-ignored because they contain source excerpts.
- **No human has labelled any document.**

## 3. Main findings (v5 numbers as in the talks)

1. **Robots are governed sideways.** 278 binding rules reach robots, but only 25 name AI and 201 have autonomy provisions. By robot type: drones 146, self-driving vehicles 109, delivery robots 29, security/policing 14, factory arms 13.
2. **The robots we will live with have almost no rules.** Companion and social robots have 0 binding rules, humanoids 0, care robots 4, against 430 documents discussing those machines. Companion robots are 43% of 511 research papers but 3% of 598 instruments; care 28% vs 9%; humanoids 23% vs 4%; drones are the reverse (6% of research vs 42% of instruments).
3. **The body changes the rulebook.** The binding rules spell out physical safety (167 of 278), pre-market testing and certification (132), accountability (130), human oversight and others.
4. **Mention is not detail.** The control question is raised by 171 binding rules and answered by 73; human oversight is raised by 174 and answered by 83.
5. **Who has to obey.** Public bodies 63%, operators and deployers 62%, manufacturers 39%, owners and users 38%, pilots and drivers 25%. Software makers are almost never bound.
6. **Rules are new and follow the machines.** Three quarters date from 2019 or later; 105 of 278 date from 2024 to Oct 2026.
7. **Three regions write almost all of it.** North America 85, Europe 82, Asia 69; Latin America 16, Oceania 7, Africa 7, Middle East 6.
8. **The safety knowledge is for sale.** There are 61 standards, and 45 declare themselves voluntary.
9. **Where you look changes what you find.** The binding count went 5 (v2), then 299 (v3), then 195 (v4), then 278 (v5).
10. **AI read the law about AI.** Inter-model kappa 0.86, test-retest 0.92, precision audit 73%.

Withdrawn in v4: the "ethical core deficit" (it was a round-2 artefact), declines in proximity and liability attention, and the regional value divergence. The governance-gap result split by source: the gap for service, companion and humanoid robots holds; the industrial-manipulator gap flips and should not be read as a finding.

## 4. Chronology of typed user requests and what was delivered

### Before 2 Nov 18:00 (known only from the compaction summary and repo; exact wording and dates not recovered)

Topics, in order:
- storage on Drive and GitHub, and creating the repo;
- making the dashboard public: explorer artifact https://claude.ai/artifact/YKsXJRaT7tSfRXseuo5kuZ (the user shared it publicly);
- "the PDF";
- decks: first deck (23 slides) https://claude.ai/artifact/BQAsXb71m8uLkpKDNFxXTw; deck v2 / expanded edition (41 slides, v4 numbers) https://claude.ai/artifact/47f5QuWtn598ui7JVAo7zw;
- "the 39-fields slide";
- instrument entry proposals https://claude.ai/artifact/ECRLF4gJqH3gCKEmGMr8tP;
- the CEI site clone https://claude.ai/artifact/UCJx1nwPkr4S6wxxamNXqT;
- the expanded narrated video https://claude.ai/artifact/LRUSm9G4dbFFXMYwsgWppH, with `report/who_governs_the_robots_v2_script.md`;
- round-3 recommendations;
- then: **"please plan and execute as many of these items that you can do on your own. Also, create a separate list that human assistance can help solve."**

That last request led to round 3 / v5 and to HUMAN_ASSISTANCE.md. Earlier explorer versions: https://claude.ai/artifact/MJhHXAtHcJqTVXRVzjxCjH, https://claude.ai/artifact/BGhNsqAkZbniKS6hYEyGmh, https://claude.ai/artifact/7JJUUz9yx2LonxfYhMj8e4 (stage 1, v2 round-1 only, v3 after round 2; the summary does not say which is which).

Git commits: v4 on 31 Oct ("Embodied-AI governance study, version 4"; "Remove stored model inputs from the public repository"; dashboard link added to README). v5 on 2 Nov.

### 2 Nov, about 18:00 to 20:00: round 3 / v5 finishes (response to "plan and execute")

Delivered:
- `report/collection_round3.md/.pdf/.html`
- `HUMAN_ASSISTANCE.md`
- `review/v5_audit/precision_audit_v5.md` and `.csv`, which lists 27 failing documents
- tables T70 to T81 and T07b
- the v5 dashboard republished to YKsXJRaT7tSfRXseuo5kuZ
- a push to GitHub
- uploads to the user's project folder in Google Drive: `v5_summary.md`, `v5_precision_audit_v5.md`, `v5_HUMAN_ASSISTANCE_compact.md`

Deliberately not done: the brief, analysis report, paper and supplement **were not rewritten**. Their tables and figures are v5, but their sentences still state v4 counts, and a v5 note at the top of each says so.

### 3 Nov 00:25: two non-technical talks

Request: *"can you make a new deck, new script, and new video based on the full one, but much less technical, from perspective of a science writer and AI researcher and AI governance expert… Create this from scratch… understandable from someone who does not have background… Write two versions - one as a keynote at a AI research or AI governance conference, and another a TED talk at the main TED Vancouver stage."*

**Keynote:** 20 slides, about 2,824 words, about 20 to 21 minutes, voice en-GB-Ryan.
- Deck https://claude.ai/artifact/FaM6krx6snfSm69VKW4d98
- Style: warm paper and deep green with copper accents.

**Main stage (TED format):** 15 slides, about 1,772 words, about 11 minutes, voice en-US-Ava.
- Deck https://claude.ai/artifact/MMcpN4zupd3k9EifNgSksq
- Style: black stage, ivory type, one amber accent, no conference branding.

Files are in `report/talks/`: scripts, `keynote_deck/` and `mainstage_deck/` (`build.py` plus `project/`), `render_deck.js`, `make_talk.py` (Edge TTS), SRTs and a README. The MP4s were later moved to `docs/videos/`.

### 3 Nov 04:49: "Can you provide links to all the videos and their associated decks as artifacts"

Video player pages, with chapters, the script beside the video, and the video split into parts under 14 MB:

| Talk | Video page | Deck |
|---|---|---|
| Keynote | https://claude.ai/artifact/J16RBooUfYnqT1y5bdSCEx | FaM6… |
| Main stage | https://claude.ai/artifact/QDW4WpoZntkYr6L3B3KpZ6 | MMcpN… |
| Expanded | https://claude.ai/artifact/LRUSm9G4dbFFXMYwsgWppH | 47f5… |

### 4 Nov 14:25: "create a main central dashboard that has links to all the work… upload it to github as a first page"

- **Project hub** at `docs/index.html`, plus the claude.ai copy https://claude.ai/artifact/QRA3FAoGPUDJeNAg4QUQoA.
- Sections: How to find your way around (six visitor cards); Volunteer sign-up; 1 Interactive; 2 Talks and videos; 3 Papers and reports; 4 What needs a person; 5 Reviews and audits; 6 Data, tables, figures and code; 7 How the work was done.

### 4 Nov 14:30 to 17:27: hub follow-ups

- **14:30, "edit all the pages linked from the main page so that it has a link back to the project hub".** Done: a back-link line in every Markdown file and report source, in the generators (10_dashboard.py, 25_round3_report.py, 28_human_assistance.py), and in all artifacts.
- **14:37 "can you make it public" and 14:40 "please make the hub public and all the items linked to it public as well".** The agent cannot change claude.ai sharing; the user must use each page's Share menu. It made public copies under `docs/` instead.
- **14:41, "yes, turn on github pages".** The proxy blocks the Pages API, so the user did it.
- **14:50, "github done. put the claude.ai artifact also on the github pages".** Done:
  - `docs/explorer/index.html`, plus `v1.html`, `v2.html` and `v3.html` added at 15:33
  - `docs/decks/{keynote,mainstage,expanded,first}.html` and the PDFs
  - `docs/videos/*.html` with MP4 and SRT
  - `docs/pages/clone/index.html` and `docs/pages/instrument_entry_proposals.html`
- **15:26, instructions for the clone site.** Records, then "Example entry · 7 designs" (the EU Machinery Regulation 2023/1230), then the tabs Current / Dossier / Passport / Scorecard / Questions / Lifecycle / Recommended. Deep links: `#record-dossier` and so on.
- **15:31, put those instructions and links on the hub and expand the newcomer guidance.** Done.
- **15:33, make sure every artifact is on GitHub Pages.** Done.
- **16:25, a link per proposal.** Done: a card titled "The seven ways to show one instrument".
- **16:34, "when I click on items on the clone site, it doesn't load the additional pages".** Fixed by adding a full document skeleton with `[hidden]{display:none!important}` to the clone and proposals pages; verified with Playwright.
- **17:27, "merge to main".** Nothing to merge: everything was already on main (at the time, commit 9870a5e).

### 6 Nov 00:18: access to paid standards

Request: *"can these be accessed through subscription such as public library, school, university…? R2-178669cd ASTM F3002-14a …"*

Answer, by issuer:
- ASTM (19): ASTM Compass, the academic programme, IHS/Accuris, Techstreet.
- ISO (22): national-body subscriptions such as British Standards Online, and walk-in libraries such as the Linda Hall Library and the British Library.
- BSI PAS 1881 to 1885: free on registration.
- SAE J3016: free.
- UL (3): free digital view.
- Korean KS adoptions: free on standard.go.kr.
- Singapore TR 68: eShop.

Later correction: **13 of the 57 are unpublished ISO drafts** (unobtainable), so 44 can be obtained.

### 6 Nov 00:29: "what is other work that our team of 10 volunteers can help with?"

Ten tasks were proposed (later `volunteers/tasks.json`):

| Id | Task | People | Units |
|---|---|---|---|
| t01 | Hand-label the 200-document validation sample | 2 | 400 |
| t02 | Download the 74 blocked instruments | 2 | 74 |
| t03 | Standards via library | 1 | 44 |
| t04 | Legal rulings: 27 audit failures plus about 99 to 130 legal checks | 2 | 126 |
| t05 | Expert panel on the 17-item reference list | 3 | 39 |
| t06 | Fill thin regions (Africa, Middle East, Latin America, Oceania) | 2 | open |
| t07 | Weekly watch for new instruments | 1 | open |
| t08 | Translation checks (Japanese, Chinese, Korean) | 2 | 36 |
| t09 | Narrative rewrite to v5 | 2 | 4 |
| t10 | User-test the entry designs | 1 | 5 |

### 6 Nov 09:51: sign-up sheet

Request: *"Please do so: … sign-up sheet with the exact files, instructions and a progress tracker … add as a next page linked from the shared dashboard. … allow me to enter email addresses to tag people."*

The user also switched the model to claude-opus-5-5.

- **Live sheet:** https://claude.ai/artifact/21o6idnP14fyQPwA7LsZ6i
  - claude.ai artifact with a database (collections: tasks, assignments, updates)
  - email tagging, lead/helper roles, counters, statuses, an update log, filters, a roster and an activity feed
- **Repo:** `volunteers/README.md`, `volunteers/templates/*.csv`, `volunteers/signup_sheet_source.html`
- **Sharing:** outside volunteers need Editor invitations, and a public link makes the sheet read-only.

### 6 Nov 17:21: "put the sign-up sheet on the github page too"

- `docs/volunteers/index.html` (read-only), generated by `volunteers/build_public_page.py`.
- Each card has a "Sign up" deep link to `21o6…#<taskid>`.

### 6 Nov 17:24: "create the Google Sheet version"

- Built `volunteers/volunteer_signup.xlsx` and uploaded it with Drive conversion.
- Google Sheet titled "Volunteer sign-up and tracker", in the user's project folder in Drive (link held privately by the user; not published here because it contains volunteers' email addresses).
  - Tabs: Start here, Tasks, Sign-ups, Updates. Formulas were tested in LibreOffice.
- Linked from the hub, the volunteers page and the README.
- The Sheet is private to the user. Later edits that keep the same link need the Google Sheets connector. Emails in it are visible to everyone with access.

### 6 Nov 20:45: "what's the link to the Google sheet?"

Answered with the Sheet's link.

### 14 Nov 22:37: "can you make sure all the documents have URLs and search for them carefully if they don't exist"

**404 of 3,450 documents** lacked a `source_url`: 228 from "database" sets and 176 from "sprint" sets. 400 were recovered:

| Method | Documents |
|---|---|
| URL declared inside the saved page | 112 |
| Team source spreadsheets in Drive (strong title match) | 107 |
| DOIs checked against Crossref | 17 |
| Six web-search agent batches, plus retries | 164 |

Details:
- Brazilian bills were confirmed through the Câmara API (`urlInteiroTeor`).
- Log: `data/source_url_recovery.csv` (URL, how found, confidence, whether it still loads). 3 old URLs are now dead but were kept.
- The explorer was rebuilt and republished; pushed.

The search also found **19 saved files that are error pages or the wrong document**. Three of them affected counts: D0093, D0455, D0909.

### 14 Nov 23:28: "re-collect those three and re-run the counts"

| Doc | Now | Effect |
|---|---|---|
| D0093 | Santa Fe Supreme Court Circular 25 (2025), a generative-AI guide (third-party mirror) | binding → soft |
| D0455 | Rwanda RISA article | binding → news |
| D0909 | Carr, "Programmed to Protect and Serve", J. Air Law & Commerce 86(2), 2021 (abstract only) | year corrected 2026 → 2021 |

- All binding instruments 667 → 665; governance documents 1,860 → 1,859. Robot counts unchanged (1,704 / 278).
- Generators were fixed so the hub back-link and the volunteer line survive rebuilds.

### 14 Nov 23:39: "update the talks and decks with 665"

No change was needed: the talks cite 278 (binding rules that reach robots), never 667 or 665.

### 14 Nov 23:49: "re-collect the other 16 files too"

- Two agent batches re-collected 14 of the 16:
  - examples: D0031 Argentina "Recomendaciones para una IA fiable", D0051 Colombia court AI guidelines, D0844 Pasquale on medical-robot liability, D0155 Caribbean AI Task Force;
  - partial copies: D0405 (abstract only) and D0385 (UNESCO, third-party copy);
  - judgement call on D0146: collected the Buenos Aires city AI plan, because the block page shows the collector had fetched that address.
- Not fixable from the container:
  - **D0447** (Kenya ICT ministry article; TLS failure);
  - **D0173** (Panama Assembly; unidentifiable).
- Labels in `annotations/recollect/`. A reusable script was written (name not captured).
- Counts: usable 3,320 → **3,328**, embodied 1,704 → 1,706, research papers 509 → 511, companion/care/humanoid 429 → 430, binding 665 → 666, robot binding still 278.
- **Talks updated to 3,328 / 511 / 430:**
  - scripts, slides, deck PDFs (rebuilt from frames with PIL) and SRTs;
  - 8 slides re-narrated (6 keynote, 2 main stage);
  - videos rebuilt and split;
  - the claude.ai decks, the video pages (J16R…, QDW4…) and the hub (GitHub and claude.ai) updated.
- The expanded talk still uses v4 numbers.

### 15 Nov 00:53: "can you create a txt file with all 3328 URLs?"

- Sent `usable_document_urls.txt`: **3,327 URLs** (3,317 distinct), in doc-ID order.
- D0048 (Chile Senate 2019, "Hacia una estrategia de IA para Chile") was omitted because its only candidate URL is low confidence.
- The file was sent as an attachment; it does not appear to be committed to the repo.

### 15 Nov 00:56: "can you create a csv file with all the info and annotations to ingest into another database?"

- `data/export/embodied_ai_governance_documents.csv`: 3,328 rows, 207 columns, 9.6 MB.
- `data/export/data_dictionary.csv`.
- Generated by `scripts/29_export_database.py`; tested by loading into SQLite.
- Format:
  - multi-value fields are JSON arrays; booleans are true/false;
  - the 122 unusable documents are excluded;
  - no source texts or per-label costs.
- Flags to reproduce the counts: `in_embodied_set` (1,706) and `principal_binding_instrument` (666, of which 278 are in the robot set).
- Pushed. **This is the last exchange of the session.**

## 5. Full list of deliverables

**Papers and reports** (`report/`, each in md, pdf and html):
- `brief` (1 page)
- `analysis_report`
- `paper` (venue-agnostic)
- `supplement`
- `collection_round2`
- `collection_round3`
- `methods_document_discovery`
- `methods_review_and_revision`
- also: `stage1_checkpoint.md`, `stage2_analysis_plan.md`, `results_digest.md`, `v3_round2_summary.md`, `v4_summary.md`, `v5_summary.md`

**Reviews and audits** (`review/`): the six reviews per round, changelogs v1→v2, v2→v3 and v3→v4, numbers audits, `v5_audit/`.

**Talks and videos:**
- keynote, main stage, expanded (41 slides, v4) and the first deck (23 slides);
- scripts in `report/talks/` and `report/who_governs_the_robots_v2_script.md`;
- MP4 and SRT in `docs/videos/`;
- all claude.ai links are listed in section 4.

**Interactive:**
- Explorer/dashboard: `dashboard/index.html`, `docs/explorer/`, claude.ai YKsX…
- CEI database clone with seven entry designs (UCJx…) and the proposals page (ECRL…).

**Hub:** `docs/index.html` and QRA3FAoGPUDJeNAg4QUQoA.

**Volunteer work:**
- `volunteers/` folder
- live sheet 21o6idnP14fyQPwA7LsZ6i
- `docs/volunteers/index.html`
- the private Google Sheet version

**Data:**
- `data/master_table.csv` and `.xlsx`, `data_dictionary.csv`
- round inventories
- `source_url_recovery.csv`
- `human_validation/` kit
- `data/export/` database CSV
- tables (T01 to T81) and figures (light and dark, PNG and SVG)
- annotations by pass
- the codebook

**Drive** (the user's project folder): v4 documents (`v4_brief.md`, `v4_summary.md`, `v4_methods_review_and_revision.md`, `v4_adversarial_review_v3_and_changes_v4.md`, `v4_review_runbook_for_agents.md`), the three v5 files and the Google Sheet.

## 6. Google Drive and the collaborators' document set

**Project output folder:** a folder in the user's own Google Drive (ID kept privately).

**Source corpus:** the "AI Robotics (Filtered Sources)" Drive collection built by the CEI regional teams. The regional folder layout is in section 2.

Team spreadsheets shared with the user by teammates (read-only to the agent) were used for URL recovery on 14 Nov: the USA rubric results (tabs "In database" and "Robotics sprint"; row order no longer matches file numbers, so match on title), `Filtered-Sources_Manifest_2026-10-13.xlsx`, the Latin America and Caribbean sources list, the July 2026 source rubric ratings, a database-topics interview analysis, an `INDEX.xlsx`, and four working sheets (`Methods_Review`, `Governance_Features`, `Audit_Report`, `Evidence_Matrix`). Their Drive IDs are not published here; find them in Drive by title.

The newer, larger team dataset (snapshot of 21 Nov 2026) is described in [`cei_dataset_2026-11-21_guide.md`](cei_dataset_2026-11-21_guide.md).

## 7. User preferences, decisions and standing constraints

**Audience and style:**
- Talks must be understandable with no background.
- Written from the perspective of a science writer, AI researcher and governance expert.
- Two formats: a conference keynote and a TED main stage.
- No conference branding.
- The assistant writes in plain language with short summaries and tables.

**Hosting:** the user wants everything **public and reachable by a newcomer without a claude.ai account**.
- GitHub Pages is on, served from the repo root.
- The hub is the front door, and every page links back to it.
- The claude.ai originals are secondary links.

**Workflow:**
- In that session work was committed straight to `main`; pushes were fine, force-push was denied. Later sessions work on a `claude/...` branch.
- Commit trailers in that session: "Co-Authored-By: Claude Opus 5.5" plus a Claude-Session line.
- "don't create a new session" (from the earlier part of the session).

**Ethics and security:**
- The crawler identifies itself honestly; no browser user-agent spoofing and no circumventing bot checks.
- Source texts and standards are not redistributed.
- Never paste tokens.
- Never put personal email addresses on public pages.

**Data decisions:**
- Low-confidence URLs are kept out of the master table and go on a human list.
- D0146 follows the address the collector actually fetched.
- Partial or mirror copies are acceptable if marked.

## 8. Open items and unresolved questions at the end

**HUMAN_ASSISTANCE.md items:**
1. Download 74 blocked instruments (Legifrance, Chinese provincial databases, law.go.kr, law.moj.gov.tw and others).
2. Locate 2 instruments that were not found.
3. Obtain 57 standards (44 obtainable, 13 ISO drafts not).
4. Hand-label the 200-document validation sample.
5. Lawyer review of about 130 uncertain legal readings and provision dates.
6. Rule on the 27 audit-failing documents.
7. Boundary decisions:
   - whether consolidated statutes count as one instrument or one per amendment;
   - whether pure vehicle and drone rules belong in the embodied set;
   - who settles the 17-item reference list;
   - whether general product-safety law counts as "governed" in the gap index.
8. D0048 (low-confidence URL only); D0173 and D0447 still need re-collection.
9. Infrastructure:
   - git history still contains the model-input excerpts, so either force-push cleaned history or make the repo private (the agent cannot force-push);
   - registering for the Korean, Chinese and Taiwanese legal APIs.

**Writing and talks:**
- The narrative documents (brief, analysis report, paper, supplement) still state v4 counts. Rewriting them to v5 (now 3,328 / 666 / 278) is the next writing task, volunteer task t09.
- The expanded talk and deck are still on v4 numbers.

**Sharing:**
- The claude.ai decks, video pages, hub, clone, proposals page and volunteer sheet may still be private; only the user can share them.
- The Google Sheet is private. The agent offered to share it with volunteers' emails as editors; the user has not sent the list.
- Editing the Sheet in place later needs the Google Sheets connector.

**Unanswered offers at the end:**
- a URL file with ID and title columns, or including D0048's candidate URL with a note;
- adding the 122 unusable documents to the export with a flag;
- adding an "access route" column for the standards item.

**Local state:** the earlier container's scratch folders (narration cache, deck build folders, `/home/user/drive-src`) may not exist in a new container. Rebuilding videos needs `report/talks/make_talk.py` and edge-tts.
