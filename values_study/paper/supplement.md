---
title: "Many voices, one machine: supplementary materials"
subtitle: "Methods in detail, tables of results and the codebook"
---

# Supplement A. Data and methods: technical account

This supplement gives every step of the study in enough detail to reproduce it, every agreement table, and the known data-quality problems with how each was handled. It assumes some familiarity with text processing and agreement statistics. Section numbers in the main text (3.1 to 3.11) refer to the Methods section. Scripts are named by their path in the project repository (`values_study/scripts/`).

All per-source data (web addresses, titles, readings, quotes) stay outside the public repository. Everything below is aggregate.

## A.1 The earlier collection and the two relevance screens

**Collection.** The project team's collection, as of its November 2026 snapshot, listed 26,402 rows (one per source per region), or 24,032 distinct web addresses once a source listed under several regions is counted once. Sources came from four routes: the team's searches of eight world regions (September to October 2026); targeted physical-AI searches (November 2026: self-driving vehicles, drones, autonomous weapons, medical and care robots); a harvest of government and regulator websites; and a list of known sources compiled by the project lead. The team also scored sources against a rubric of its own, but kept every collected source with its result, so that a later study could apply a different inclusion rule without searching again. This study does not use the team's rubric result as a filter.

**Re-fetch.** On 5 December 2026 every distinct address was fetched again (`refilter/scripts/fetch_links.py`), with plain-text extraction for PDFs and a web-page text extractor for HTML (Barbaresi, 2021). Of the 24,032 addresses, 16,213 opened with readable text. The rest did not open (sites refusing automated readers 4,731; no answer 1,306; page not found 513; site error 200; domain gone 41) or opened without readable text (1,028).

**Screen 1.** For each address that opened with text, a general-purpose language model, reached through a commercial routing service that passes each request to one of several models, read the collection's listing (title, issuer or country, type, region) and an excerpt of the page (first 1,200 words, 200 from the middle, last 300, and the word count). It answered two questions in turn. Filter 1 (accurate link): is the page the listed document? Only "yes" passed; "partial" (the document's own page, but only a summary or landing page) did not. Filter 2 (full text): does the page hold the whole document? Only "full" passed. Links that did not open failed without a model call.

**Screen 2.** A separate decision model, which returns a choice and a probability for every answer option rather than free text, was asked the same questions on the same listing and text. In a 300-link pilot given screen 1's excerpt, it called 74 of 154 complete documents "partial", with probabilities near 0.5, because the excerpt's cuts looked like gaps. The full run therefore gave it the whole text (cut in the middle only beyond 150,000 characters). The pilot also showed it accepting hub or profile pages when the listing named that very page, and the question was changed to exclude such pages.

**Recovery from saved texts.** For addresses that failed on re-fetch, the screens looked for a copy of the text saved during the original collection. Screen 1 found a saved copy for 1,093 failed links; 478 of them passed both filters. The original crawler cut saved texts at 20,000 characters (about 3,000 words); 255 saved files stop at exactly that length.

**Screen results.**

| Step | Screen 1 | Screen 2 | Both | Agreement |
|---|---|---|---|---|
| Filter 1: accurate link (re-fetch only) | 9,893 | 9,816 | 8,739 | 86.2% |
| Filter 2: full text (re-fetch only) | 8,503 | 8,267 | 7,696 | 91.5% |
| Filter 2, with saved copies | 8,981 | 8,691 | 8,095 | |

The screen 2 total with saved copies (8,691) is derived as 8,095 + 596 from the corpus build (A.2).

**Labels from the screens.** For the sources that passed, each screen also answered whether the source is a governance document (it itself governs or prescribes), whether AI is a topic (yes, partly, no), and how central physical AI is (central, relevant, passing, irrelevant). Physical AI was defined as in this study; for this question screen 1 also saw the passages around every robot, drone or vehicle word in the text. On the 8,981 sources passing screen 1, the two screens agreed on governance document for 95.3%, about AI (yes or partly) for 95.7%, and physical AI (central or relevant) for 96.2%. A reading of a sample of disagreements found screen 1 more often right: screen 2 counted papers that use robots only as examples as physical AI, and complaint forms and agency pages as governance documents. These labels are used in this study only for the comparison in A.9.6 and for the `physical_votes` field (A.8). The study's own reading does not see them.

## A.2 This study's corpus and its texts

**Inclusion.** `01_build_corpus.py` takes the union of the sources that pass both filters of either screen, with saved copies counted. Sources are keyed by a hash of the normalized address (lower case, scheme and leading "www." removed, trailing slash removed).

| Set | Sources |
|---|---|
| Passed both screens | 8,095 |
| Passed screen 1 only | 886 |
| Passed screen 2 only | 596 |
| **Total** | **9,577** |

**Which text is read.** For each source the script chooses one text by this rule, in order:

1. If a screen judged the saved copy, and a saved copy exists, use it (so that the study reads the same text the screens did).
2. Else, if the new fetch has at least 150 words and at least half the words seen when the screens ran, use the new fetch.
3. Else, if a saved copy is at least as long as the new fetch, use the saved copy.
4. Else, if there is any new fetch, use it ("short re-fetch").
5. Else the source has no text.

| Text used | Sources |
|---|---|
| New fetch | 8,563 |
| Saved copy | 728 |
| Short new fetch | 201 |
| Missing | 85 |

The median length of the text used, over all 9,577 sources with text, is 2,708 words. In the main analysis set it is 3,590 words.

**Screen labels in the corpus.**

| Physical-AI relevance | Screen 1 | Screen 2 |
|---|---|---|
| Central | 2,521 | 2,777 |
| Relevant | 699 | 639 |
| Passing | 1,447 | 1,266 |
| Irrelevant | 4,910 | 4,895 |

## A.3 Description of the main analysis set and the supplement

### A.3.1 From the corpus to the main set

| Step | Sources |
|---|---|
| Listed in the corpus | 9,577 |
| With text | 9,492 |
| Read in the first pass | 9,479 (the other 13 held too little text: a median of 14 words) |
| Usable (full or partial document, about AI at least in part) | 7,044 |
| Near-duplicates removed among usable sources | 279 (375 in the whole main corpus, 202 groups) |
| **Main analysis set** | **6,765** |
| ... physical AI central or relevant | 3,128 |
| ... about AI in general (baseline) | 3,637 |

Page quality as judged by the first-pass reading, over the 9,479 main-corpus sources read: full document 8,145; partial or excerpt 1,184; landing or listing page 144; error or blocked 4; abstract only 2. About AI: yes 5,643; partly 1,443; no 2,393.

### A.3.2 The main set

**Physical-AI relevance:** central 2,524; relevant 604; passing 1,263; irrelevant 2,374.

**Languages (49):** English 5,267; Spanish 352; French 152; Chinese 115; Japanese 112; Swedish 106; Portuguese 75; Arabic 75; Russian 65; German 62; others below 62. 22.1% are not in English.

**Place.** 145 countries, plus EU bodies (607) and international bodies (300).

| Country | Sources |
|---|---|
| United States | 1,008 |
| United Kingdom | 967 |
| China | 417 |
| Canada | 313 |
| Japan | 226 |
| Singapore | 139 |
| Argentina | 134 |
| France | 131 |
| Germany | 122 |
| Sweden | 117 |
| Australia | 96 |
| India | 92 |

| World Bank region | Sources |
|---|---|
| Europe and Central Asia | 2,207 |
| North America | 1,321 |
| East Asia and Pacific | 1,190 |
| EU bodies | 607 |
| Latin America and Caribbean | 449 |
| International bodies | 300 |
| Middle East, North Africa, Afghanistan and Pakistan | 291 |
| Sub-Saharan Africa | 173 |
| South Asia | 106 |
| Unknown | 121 |

| Income group | Sources |
|---|---|
| High | 4,259 |
| Upper middle | 1,160 |
| Lower middle | 281 |
| Low | 37 |
| International (EU and international bodies) | 907 |
| Unknown | 121 |

| Voice | Sources |
|---|---|
| Government | 2,692 |
| Academia | 2,299 |
| Intergovernmental body | 766 |
| Regulator | 535 |
| Industry | 169 |
| Think tank | 83 |
| News media | 54 |
| Other | 45 |
| Civil society | 40 |
| Multistakeholder initiative | 39 |
| Standards body | 32 |
| Professional body | 9 |
| Faith | 1 |
| Labor | 1 |

| Document form | Sources |
|---|---|
| Academic paper | 2,196 |
| News or press release | 921 |
| Web page | 838 |
| Report | 521 |
| Law or regulation | 479 |
| Guideline or code | 358 |
| Strategy or plan | 329 |
| Policy or white paper | 220 |
| Declaration or statement | 216 |
| Bill or draft law | 171 |
| Other | 169 |
| Commentary or blog | 144 |
| Submission or testimony | 127 |
| Principles or ethics framework | 41 |
| Treaty or international instrument | 16 |
| Court decision | 12 |
| Technical standard | 7 |

Legal force: binding 674; voluntary 890; draft or proposed 291; not applicable 4,910. Governance documents as classed by the reading: 1,783.

**Time.** Year known for 5,351 of 6,765 sources: 4,918 from the reading and 433 recovered from the web address. Where both exist, the recovered year equals the read year in 82% of sources and is within one year in 94%. Periods: to 2016, 134; 2017 to 2019, 542; 2020 to 2022, 1,033; 2023 to 2024, 1,320; 2025 to 2026, 2,322; undated 1,414.

**Organizations.** 3,815 issuing organizations. The largest contributes 3.5% of sources and the 15 largest together 12.4%.

**Kinds of physical AI** (a source can name several): robots in general 1,359; drones 658; road vehicles 635; autonomous weapons 378; industrial arms 338; humanoids 281; care robots 249; companion robots 198; service robots 180; collaborative robots 171; surgical robots 169; household robots 139; maritime or rail 122; exoskeletons or prosthetics 87; farm robots 73; warehouse robots 69; delivery robots 64; police or security robots 56; space or extreme environments 36.

### A.3.3 The supplement

**Protocol.** One written protocol governed all four collection groups. Inclusion required all of: (1) own voice: issued by an organization, council, assembly or recognized representative body or leader of the group, speaking for it (not a journalist's report or an academic paper about the group; a position paper the body itself published qualifies); (2) normative content on AI, robots, automation or autonomous systems; (3) dated 2015 to 2026; (4) full text publicly readable at an official or stable address, without paywall or login; (5) any language. Priorities: first, documents on physical AI; second, the group's landmark statements on AI in general. Breadth over depth: at most five documents per issuer, a target of 40 to 60 documents per group, and no padding with weak items.

**Procedure.** Collection was done by language-model agents with web search, in a first round and a gap-filling second round (6 December 2026). Each candidate was verified by fetching its address with a plain, honestly identified request and reading the text (PDF text extraction or HTML stripping). Agents were told not to get round bot checks, logins or paywalls; where an official page refused, they looked for another official or stable copy and otherwise recorded the document as found but not retrievable. Two scanned PDFs without a text layer were read from rendered page images. Each agent's log records the bodies checked (including those with nothing relevant), the queries run, the documents found but not retrievable, the voices sought and not found, and its judgment calls. The logs record that the shared web-search budget ran out partway through some groups, so some planned searches were not run (for example several regional Catholic bishops' conferences, several national union centers, and Islamic national councils). These are gaps in the collection, not evidence that no such documents exist. `04_supplement_fetch.py` then fetched every document's text with the same fetcher as the main corpus (the alternative address when the first gave too little text).

**Counts.**

| Collection group | Rows in the collection table |
|---|---|
| Labor | 81 |
| Advocacy and practitioner bodies | 78 |
| Indigenous and Global South | 63 |
| Faith | 43 |
| **Total** | **265** |

Accounting: 265 documents were collected. Eight were already in the main corpus and are counted there. Of the other 257, one was judged by the reading not to be about AI and four were near-duplicates of other documents, leaving 252 supplementary documents in the analysis sets. The next table gives the voice as analyzed of the 261 collected documents that are not near-duplicates (the eight already in the main corpus and the one not about AI included).

| Voice as analyzed | Documents |
|---|---|
| Labor | 82 |
| Civil society | 78 |
| Faith | 43 |
| Indigenous | 20 |
| Professional body | 15 |
| Intergovernmental | 10 |
| Think tank | 4 |
| Government | 3 |
| Academia | 3 |
| Multistakeholder | 2 |
| Other | 1 |
| **Total** | **261** |

Voices as analyzed differ from collection groups because the voice comes from the reading of who the issuer is (A.8), except that the collection group overrides it for labor, faith and Indigenous organizations.

Languages of the 257 documents not already in the main corpus: English 215, Spanish 12, German 9, French 7, Korean 4, Norwegian 3, Portuguese 2, Swedish 2, Italian 1, Dutch 1, Danish 1. Physical AI central or relevant: 94 of the 252 supplementary documents in the analysis.

## A.4 Models and run settings

| Role in the study | Tier in the main text | Identifier |
|---|---|---|
| First pass, second pass, assignment of statements, classification of tensions and gaps | the small model | `claude-haiku-5-5` |
| Reliability re-reading of 460 sources in each pass; re-assignment of 1,500 statements; naming of clusters | the mid-sized model | `claude-sonnet-5-5` |
| Reliability re-reading of 100 sources in the second pass | the largest model | `claude-opus-5-5` |

Every call ran through the Claude Code command line in non-interactive mode (`claude -p`), with no session persistence, all tools disabled, a fixed system prompt, a JSON schema that the output must follow, and JSON output (`03_annotate.py`, `llm.py`). Calls that failed were retried up to four times, with a shared pause for all workers when the service reported a usage limit. Each reading is stored as one file per source with the model identifier, codebook file name, prompt fingerprint, excerpt policy, time and the structured answer, so that a run resumes where it stopped and every reading can be traced to its instructions.

**Prompt fingerprints** (first 12 hexadecimal characters of the SHA-256 hash of system prompt plus schema): first pass `416f6aa75cb7`; second pass `56b4cf229bf8`.

**System prompt for reading.** A fixed sentence casting the model as an expert annotator for a study of values and principles in the governance of AI and physical AI, followed by the instruction to follow the codebook exactly and output only the JSON object, followed by the whole codebook (`values_study/codebook_pass1.md` or `values_study/codebook_pass2.md`).

**What the model sees.** A short metadata block (the web host, the full length of the cleaned text in characters, whether the text was cut, and a note if the encoding was repaired), then the text. It never sees the collection's title, issuer, country, type or region, the team's rubric result, or either screen's answers. Sources were processed in a fixed shuffled order (seed 7).

**Cleaning** (`03_annotate.py`): embedded images and data URIs removed; links reduced to their text; HTML-like tags removed; in the first 400 lines, short lines of four words or fewer without closing punctuation, digits or heading marks dropped as likely menu items (lines with Chinese, Japanese or Korean characters are kept); runs of blank lines collapsed. Texts with many characters typical of UTF-8 decoded as Latin-1 (at least 50 such pairs) are re-decoded, and the model is told that some characters may be lost.

**Excerpt policy.** If the cleaned text is longer than 110,500 characters, the model reads the first 100,000 characters, then 6,000 from the middle, then the last 4,000, with markers between the parts. 10.4% of sources were cut in this way. Texts shorter than 30 words and 200 characters are not read.

## A.5 First pass: fields and rules

The first-pass codebook is `values_study/codebook_pass1.md` (version 1.1, 6 December 2026); the schema is `values_study/schema_pass1.json`, written by `02_make_schema_pass1.py`.

| Part | Fields |
|---|---|
| A. The source | `page_quality` (5 levels), `language` (ISO 639-1), `title_en`, `summary_en` (at most 60 words), `about_ai` (yes, partly, no) |
| B. Who is speaking | `issuers` (up to 3, each with name and country), `issuer_type` (19 types), `author_discipline` (academic and think-tank sources), `jurisdictions`, `jurisdiction_level` |
| C. What kind of source | `document_form` (17 forms), `is_governance_document`, `legal_force` (4 levels), `date_issued` |
| D. Physical AI | `physical_ai_relevance` (central, relevant, passing, irrelevant, with a deletion test), `physical_ai_types` (20 values), `ai_scope`, `sectors` (17 values), `robot_framing` (up to 2 of 7) |
| E. Principles and values | `principles` (up to 12, each with `label`, `statement`, `quote`, `salience`, `mode`, `kind`, `physical_specific`, `duty_bearer`), `normative_foundations` (up to 4 of 16), `stance` (6 levels), `harms_addressed` (15), `protected_groups` (16), `governance_tools` (23), `participation` (11), `tensions` (up to 3), `gaps_named` (up to 3), `instruments_cited` (up to 10) |

**Principles.** A principle is a normative claim about how AI or physical AI should be designed, built, deployed, used or governed: a value, a requirement, a right, a goal, a rule of conduct, or a criticism that implies a norm. Excluded are descriptive statements, engineering choices and performance aims of a method or product, instructions for one product, and norms about subjects other than AI, robots, automation and autonomous systems. The test given to the model: would the claim matter to someone deciding how this technology should be governed, or to a person affected by it? Labels stay close to the source's own terms and keep distinctive concepts (for example "meaningful human control", "ubuntu", "data sovereignty"); generic words are not to replace specific ideas. Salience is `core` (named as a headline, given its own section or article, or repeated), `supporting` or `mentioned`. Mode records how the source puts the principle forward (binding obligation, commitment, recommendation, value statement, analysis, critique, or reported without a position).

**Quotes.** A quote is copied character for character in the text's own language, at most 40 words, with "..." marking skipped words. `05_flatten.py` checks every quote: the quote and the text are both Unicode-normalized (NFKC), lower-cased, stripped of quotation marks and markup, with words hyphenated across lines rejoined and whitespace collapsed; the quote is split at ellipses; parts shorter than 8 characters are ignored; the quote counts as found when every remaining part occurs in the text.

**Result.** 41,225 statements from 6,029 sources (main corpus and supplement together), 6.8 per source that states any; 95.9% of quotes found.

| First-pass sources and statements by set | Sources read | With principles | Statements |
|---|---|---|---|
| Passed both screens | 8,026 | 4,995 | 34,159 |
| Screen 1 only | 870 | 544 | 3,242 |
| Screen 2 only | 583 | 234 | 1,370 |
| Supplement | 257 | 256 | 2,454 |
| **All** | **9,736** | **6,029** | **41,225** |

A source listed in both the supplement and the main corpus is read once and kept with the main corpus reading.

## A.6 Building the codebook

### A.6.1 Embedding and clustering (`06_embed_cluster.py`)

- **Text embedded:** "label. statement" for each extracted principle (both in English, whatever the source language).
- **Embedding model:** `BAAI/bge-small-en-v1.5` (384 dimensions), vectors scaled to unit length (Xiao et al., 2023).
- **Development set:** the 16,573 statements extracted when the codebook was built. The remaining 24,652 statements were not used to build the codebook and serve as a held-out set for the coverage test (A.6.5). Because sources were read in a fixed shuffled order, the development set comes from an approximately random subset of the main corpus (2,157 sources) plus the 201 supplement documents that had been read by then. Supplement documents read later are in the held-out set.
- **Clustering:** k-means on the unit-length vectors (3 initializations, seed 7), twice:
  - all statements, 420 clusters (16,573 statements), ids A000 to A419;
  - thin-voice statements only, 100 clusters (2,267 statements), ids T000 to T099. Thin voices here are labor unions, faith bodies, civil society, professional bodies, multistakeholder initiatives and the whole supplement. This second clustering keeps their themes from being absorbed into large clusters that governments and academics dominate. Thin-voice statements are in both clusterings.
- **Cluster summary:** for each cluster its size, number of sources, mean similarity to the center, most frequent labels, the 12 statements nearest the center, a random sample of 10 others, share stated about physical systems specifically, and the issuer types and supplement groups it draws on.

The script's default number of clusters (about twice the square root of the number of statements, here about 257, and 1.5 times the square root for the thin set, about 71) was raised to 420 and 100. Finer clusters, of about 40 statements on average, keep minority positions apart until the consolidation step, where merging is a recorded decision.

### A.6.2 Naming (`07_name_clusters.py`)

The mid-sized model named and defined each cluster from its frequent labels, central statements and random sample, and classed it coherent, mixed (with sub-themes listed) or noise. Of 520 clusters, 322 were coherent and 198 mixed; none was classed noise.

### A.6.3 Consolidation into a draft

The named clusters were consolidated into a draft codebook under a written brief. The draft was written by the largest model of the family (`claude-opus-5-5`) acting as an agent with access to the named clusters and their example statements. The AI research assistant that ran the study then reviewed the draft against the clusters and applied the changes listed in A.6.4. No human expert has yet reviewed the codebook line by line; the codebook and the cluster map are released so that each decision can be inspected. The brief's design rules:

1. A principle is one distinct normative idea that a document either puts forward or does not. Two clusters belong to one principle when a document expressing one would normally be counted as expressing the other.
2. Target 90 to 120 principles in 12 to 16 families. A principle should normally rest on at least about 30 statements from at least 15 documents. Exception: keep a principle with as few as about 8 statements from 4 documents when it is distinct and comes mainly from thin voices, and mark it `thin_voice`. Do not invent principles without a cluster behind them.
3. Keep physical-AI principles apart from their general-AI counterparts when embodiment changes what is demanded.
4. Keep values and mechanisms apart; put assurance mechanisms (risk tiers, authorization, certification, standards, testing permits, incident reporting, insurance, audit, enforcement) in their own families.
5. Keep policy goals (innovation, competitiveness, national security, public services, skills) as principles.
6. Organize families by what is at stake (a suggested starting set was given and could be revised).
7. Plain, specific names of 2 to 6 words; keep in-vivo terms where a tradition has its own.
8. Definitions are coding tests ("The source holds that ..."), with neighboring codes named in an exclusion note.
9. Mixed clusters map to every principle they contain; noise and off-topic clusters map to none.
10. Support for a principle is the summed size of the clusters mapped to it (over-counted when a mixed cluster maps to several).

**Draft result.** 16 families and 118 principles (28 specific to physical AI, 21 both, 69 general; 18 marked `thin_voice`). 518 of 520 clusters mapped to at least one principle; 2 clusters (20 statements) mapped to none, one because it concerned how to scope a legal definition of an AI system rather than a normative principle, the other because it had no link to AI. Main decisions recorded in the consolidation notes:

- Four changes to the suggested family set: knowledge and skills folded into policy goals; regulation split into a family on how to regulate and a family of assurance mechanisms; sovereignty joined with Indigenous, religious and cultural worldviews ("plural worldviews"); ethics in general and the legal status of AI placed in the dignity family.
- Physical AI kept separate wherever the demand changes (physical safety near machines, fail-safe fallback, emergency stop, operating domain, self-learning machines, vehicles as safe as human drivers, safety before speed of deployment, vulnerable road users, drones, taking back control, operator on board, meaningful human control over force, liability for machines, privacy around robots and drones, accessible automated vehicles, honest social robots, no armed police or civilian robots).
- Opposing positions given their own codes (binding law against flexible regulation; uniform national rules against local authority; a treaty ban against arms control in existing fora; a human-driver benchmark against safety before speed; a ban on mass surveillance against authorized surveillance; a general ban on autonomous weapons against bans on specific types).
- Merges the consolidation was least sure of, flagged for review: "no machine life-and-death decisions" merged into meaningful human control; non-maleficence merged with technical robustness; a catch-all code for responsible or trustworthy AI; the right to a human alternative; calibrated trust with overreliance; disinformation with protection of democratic institutions; technological with data sovereignty.
- Sub-themes left unmapped: possible moral status of robots, research integrity, non-animal research methods, website terms of use, prosthesis users' rights, space medicine, admissibility of device evidence.

### A.6.4 Review and final codebook (version 1.0)

The review decisions were applied by a script that edits the draft, adds principles, renumbers everything in family order and rewrites cross-references. Ten principles were added:

| Added principle | Family | Origin | Cluster support (statements, sources) |
|---|---|---|---|
| ethics built into machine behaviour | dignity and the human-machine relationship | common | 112, 91 (2 clusters) |
| moral consideration for robots | dignity and the human-machine relationship | minority view | none |
| prevent catastrophic ai risks | safety | common | 29, 23 (2 clusters) |
| prevent misuse and malicious use | safety | common | none |
| gender equality and diversity | fairness and inclusion | common | 40, 40 (1 cluster) |
| no machine decision to kill | peace, security and force | thin voice | 72, 56 (2 clusters) |
| technology for peace, not war | peace, security and force | thin voice | none |
| open science and open source | innovation, knowledge and skills | common | 56, 49 (1 cluster) |
| research integrity and professional ethics | innovation, knowledge and skills | common | 51, 49 (2 clusters) |
| public procurement conditions | assurance and enforcement | common | none |

Principles with "none" were added on judgment from sub-themes inside mixed clusters, or to give a home to statements that would otherwise be forced into a neighbor. Other edits sharpened definitions and exclusion notes, widened "safety and precaution before deployment" from physical AI to both scopes, and renamed the innovation family "innovation, knowledge, skills and public goals". The final codebook is `values_study/codebook_unified.json`; the cluster map, with a note on every judgment call, is `values_study/codebook_cluster_map.csv` (520 rows).

**Families.**

| Id | Family | Principles |
|---|---|---|
| F01 | human dignity, ethics and the human-machine relationship | 10 |
| F02 | safety of people and reliability of machines | 13 |
| F03 | human control and oversight | 8 |
| F04 | accountability, liability and redress | 6 |
| F05 | transparency and explainability | 5 |
| F06 | fairness, inclusion and non-discrimination | 6 |
| F07 | privacy, data and surveillance | 7 |
| F08 | work and economic justice | 11 |
| F09 | care, education and protected groups | 6 |
| F10 | peace, security and the use of force | 12 |
| F11 | democracy, participation and who decides | 7 |
| F12 | sovereignty, global justice and plural worldviews | 9 |
| F13 | environment and sustainable development | 3 |
| F14 | innovation, knowledge, skills and public goals | 7 |
| F15 | regulatory approach and legal frameworks | 8 |
| F16 | assurance and enforcement mechanisms | 10 |
| | **Total** | **128** |

**Attributes.**

| Attribute | Distribution |
|---|---|
| Kind | governance principle 41; procedural requirement 21; right or entitlement 19; policy goal 17; ethical value 16; technical requirement 14 |
| Scope | general 74; specific to physical AI 28; both 26 |
| Nearest of the eleven principles of Jobin et al. (2019) | non-maleficence 22; responsibility 20; justice and fairness 14; solidarity 11; freedom and autonomy 9; dignity 8; privacy 7; beneficence 6; transparency 6; trust 3; sustainability 3; none 19 |
| Origin | common 107; thin voice 20; minority view 1 |

**Principles kept because thin voices state them (20) and the minority view (1).** Thin voice: well-being before profit and efficiency; human operator on board; clinicians keep final judgment; accessibility for disabled people; accessible automated vehicles; protect jobs against automation; collective bargaining over technology; worker data rights and monitoring limits; labour standards across ai value chain; no machine decision to kill; technology for peace, not war; no armed police or civilian robots; global south voice and equity; indigenous data sovereignty; free, prior and informed consent; indigenous participation and treaty partnership; culturally grounded ai and ethics; religious ministry stays human; ai use faithful to religious teaching; preserve state and local authority. Minority view: moral consideration for robots.

### A.6.5 Coverage test

All 41,225 statements were assigned to the final codebook (A.7.1). 0.36% fitted no code: 0.34% of the 24,652 statements held out of codebook development and 0.38% of the 16,573 development statements. No voice had more than 1% of its statements unassigned. The close match between held-out and development statements suggests the codebook was not fitted to the statements it was built from. The test is weak in one direction: a model asked to choose a code will tend to choose one, so a low "none" rate shows that the codebook offers a plausible home for nearly every statement, not that each home is right. The assignment agreement in A.9.3 bears on the second point.

## A.7 The two layers of the matrix

### A.7.1 Open layer (`09_assign.py`, `11_build_matrix.py`)

The small model received the whole codebook (id, name, definition, typical forms, exclusion note for every principle) and batches of 30 numbered statements (label and statement, not the quote or the source). For each it returned `code` (the one principle it expresses best, or "none" when no principle fits or the statement is not a normative principle about AI, robots or automation) and `second` (a second, different principle the statement clearly also expresses, else "none"). It was told to choose by meaning, not shared words, and to prefer the more specific principle. Statements were processed in shuffled order (seed 3).

Cell values: 2 when at least one statement the reading marked `core` has the principle as its first code; 1 when any other statement has it as first code, or any statement has it as second code; 0 otherwise. Because the first pass kept at most twelve statements per source, the open layer under-records principles in long, many-sided documents.

### A.7.2 Closed layer (`10_make_pass2.py`, `03_annotate.py`, `11_build_matrix.py`)

`10_make_pass2.py` writes the second-pass codebook and schema from the final codebook, so the two cannot drift apart. The codebook text gives the coding rules and every principle with its definition, typical forms and exclusion note, in family order. The schema requires a value of 0, 1 or 2 for each of the 128 principles, a list of quotes (one for each principle coded 2), up to three labels for principles that fit no code, and a `not_codable` flag for pages with no usable content. Reading used the same script, cleaning and excerpt policy as the first pass. `11_build_matrix.py` writes the closed matrix, a per-source summary (model, prompt fingerprint, not-codable flag, number present and emphasized, other principles named) and a quote table with a verbatim check identical to the first pass's.

Coverage: 9,479 main-corpus sources and 265 supplement documents coded; 100 marked not codable. Quotes: 20,939, of which 96.4% were found verbatim. On the closed layer the main set holds 6,765 sources (3,128 physical-AI, 3,637 general-AI; 5,279 normative)..

### A.7.3 Tensions and gaps (`12_code_tensions_gaps.py`)

The free-text tensions ("A vs B" with how the source settles it) and gaps from the first pass were classified by the small model in batches of 25 against the codebook. For each tension: whether it is a conflict between governance values or goals or only an engineering trade-off; the principle on each side (or "other"); and which side the source favors, or whether it balances them or leaves the question open. For each gap: its type, the principle it most concerns (or "none"), and whether it is a gap in governance or only in technical knowledge.

## A.8 Derived fields and comparison groups (`derive.py`)

**Voice.** Issuer types from the reading map to voices as follows: national government, legislature, subnational government and court to government; regulator or agency to regulator; intergovernmental body to intergovernmental; standards body to standards body; company and industry association to industry; academic to academia; think tank; civil society; labor union to labor; faith body to faith; professional body; multistakeholder initiative; news media; individual or other and unknown to other. For supplement documents, the collection group overrides the reading: labor collection group to labor, faith collection group to faith, and any document whose collection subgroup starts "Indigenous" to Indigenous. The Indigenous voice therefore exists only in the supplement. Voices are also grouped into broader roles (rule-maker: government, regulator, intergovernmental; builder: standards body, industry; scholar: academia, think tank; advocate: civil society, labor, faith, professional body, Indigenous; media; other).

**Organization.** The first issuer the reading names, lower-cased with whitespace collapsed; the web host when the reading names none. Web hosts are not used as the default because repositories and government portals carry many issuers under one host.

**Country, region and income.** The first issuer country the reading gives that is a valid ISO 3166-1 alpha-2 code, or EU or INT. Common variants are corrected (UK to GB, EL to GR; INTL and UN to INT). World Bank region and income group come from `values_study/reference/countries_worldbank.csv` (World Bank, 2026; retrieved from the World Bank's public data service in December 2026). EU and international bodies form their own region and the "international" income category. A binary split (high income; low and middle income; international) is also kept.

**Year and period.** The first four-digit year (1990 to 2026) of the date the reading found in the text. Where there is none, a year from the web address: the year of an arXiv identifier, or a four-digit year in the path (1990 to 2026). The field `year_source` records which. Periods: to 2016; 2017 to 2019; 2020 to 2022; 2023 to 2024; 2025 to 2026.

**Physical.** True when the reading rates physical AI central or relevant. `physical_votes` counts how many of three readers (this study's reading and the two earlier screens) rate the source central or relevant.

**Usable.** Page quality full document or partial or excerpt, and about AI yes or partly.

## A.9 Agreement tables

All figures in this section are agreement between models of one family reading the same text under the same instructions. They measure consistency, not accuracy (see A.11). Cohen's kappa (Cohen, 1960) corrects agreement for chance using each coder's own marginal rates; Gwet's AC1 (Gwet, 2008) uses a chance term that stays small when one category dominates, so it is less deflated when most codes are absent. Krippendorff's alpha (Hayes and Krippendorff, 2007) was not computed; with two coders and nominal categories it is close to Cohen's kappa. Weighted kappa uses quadratic weights.

**Samples.** 460 sources read by the small and mid-sized models in both passes: 400 from the main corpus and 60 from the supplement. The main-corpus sample was drawn at random (fixed seed) within four strata of the first earlier screen's physical-AI rating, among sources with at least 150 words of text: 140 central, 80 relevant, 80 passing and 100 irrelevant. The supplement sample is 15 documents drawn at random from each of the four collection groups. In the second-pass sample, 246 sources are physical (central or relevant) and 214 are not; 363 are in English and 97 in other languages. 100 of these (80 main, 20 supplement) were also read by the largest model in the second pass.

### A.9.1 First pass, single-choice fields (small and mid-sized models, 460 sources; `08_reliability_pass1.py`)

| Field | Agree | Cohen's kappa | Gwet's AC1 |
|---|---|---|---|
| page quality | 95% | 0.75 | 0.94 |
| about AI | 89% | 0.77 | 0.85 |
| issuer type | 92% | 0.91 | 0.92 |
| author discipline | 95% | 0.91 | 0.95 |
| jurisdiction level | 93% | 0.89 | 0.91 |
| document form | 89% | 0.87 | 0.88 |
| governance document | 92% | 0.79 | 0.86 |
| legal force | 90% | 0.79 | 0.89 |
| physical-AI relevance (4 levels) | 83% | 0.77 | 0.78 |
| AI scope | 86% | 0.80 | 0.82 |
| stance | 74% | 0.66 | 0.69 |
| physical-AI relevance, ordered scale | | 0.93 (weighted) | |
| physical AI central or relevant, yes or no | 91% | 0.82 | 0.82 |
| year issued (same year, or both blank) | 92% | | |
| has any principle | 95% | 0.88 | 0.93 |

### A.9.2 First pass, multiple-choice fields and principles

For multiple-choice fields, agreement is given as the mean Jaccard overlap of the two sets of options per source, and as kappa and AC1 for each option chosen by either model in at least 2% of sources (medians shown; the full per-option table is in `values_study/reliability_pass1.md`).

| Field | Mean Jaccard | Options compared | Median kappa | Median AC1 | Lowest kappa (option) |
|---|---|---|---|---|---|
| physical AI types | 0.79 | 17 | 0.72 | 0.97 | 0.12 (other) |
| sectors | 0.70 | 16 | 0.74 | 0.95 | 0.56 (research) |
| robot framing | 0.79 | 8 | 0.68 | 0.95 | 0.57 (economic engine) |
| normative foundations | 0.66 | 16 | 0.69 | 0.94 | 0.48 (social harmony and collective good) |
| harms addressed | 0.76 | 15 | 0.79 | 0.93 | 0.60 (environmental harm) |
| protected groups | 0.72 | 16 | 0.74 | 0.95 | 0.59 (users and consumers) |
| governance tools | 0.67 | 23 | 0.74 | 0.92 | 0.59 (oversight body) |
| participation | 0.71 | 10 | 0.70 | 0.84 | 0.65 (international bodies) |

Among physical-AI types, service robots (kappa 0.47) and industrial arms (0.44) are the weakest named kinds; the two models drew the line between them and "robots in general" differently. Analyses by kind of physical AI should treat these two with caution.

**Principles.** Each model's statements within a source were embedded as in A.6.1 and matched one to one by cosine similarity. The small model extracted a mean of 5.61 principles per source and the mid-sized model 5.47; the correlation of the counts was 0.93. The median similarity of matched pairs was 0.91.

| Similarity threshold | Small-model statements matched | Mid-sized-model statements matched | Small-model core statements matched | Mid-sized-model core statements matched |
|---|---|---|---|---|
| 0.60 | 89% | 91% | 95% | 95% |
| 0.70 | 84% | 86% | 93% | 94% |
| 0.80 | 73% | 75% | 84% | 86% |

### A.9.3 Assignment of statements (1,500 random statements)

| Measure | Value |
|---|---|
| Same first code | 76.8% (kappa 0.76 over 128 codes) |
| Small model's first code is the mid-sized model's first or second code | 88.5% |
| At least one code shared | 92.7% |
| Same family | 84.5% (kappa 0.83) |
| "No code fits" | 0.2% (small) and 0.4% (mid-sized) |

### A.9.4 Second pass, pooled (`14_reliability_pass2.py`)

Presence means coded 1 or 2. Cells are source-by-principle pairs.

| Measure | Small and mid-sized (460) | Small and largest (100) | Mid-sized and largest (100) |
|---|---|---|---|
| Cells | 58,880 | 12,800 | 12,800 |
| Agree on presence | 96.8% | 97.4% | 97.4% |
| Cohen's kappa | 0.79 | 0.82 | 0.82 |
| Gwet's AC1 | 0.96 | 0.97 | 0.97 |
| Weighted kappa, 3 levels | 0.83 | 0.84 | 0.85 |
| Principles per source (first coder / second) | 10.6 / 11.2 | 10.2 / 9.3 | 10.9 / 9.3 |
| Emphasized per source (first / second) | 2.5 / 2.6 | 2.4 / 1.8 | 2.5 / 1.8 |
| Correlation of counts | 0.96 | 0.97 | 0.97 |
| First coder's principles also found by second | 83% | 79% | 77% |
| Second coder's principles also found by first | 79% | 87% | 91% |
| Mean Jaccard per source (where either found any) | 0.68 (0.61) | 0.74 (0.66) | 0.73 (0.66) |
| Both found no principle | 18% | 24% | 22% |
| Agree on whether any principle is expressed | 93% (kappa 0.79) | 98% (kappa 0.95) | 95% (kappa 0.87) |

The largest model codes fewer principles per source and fewer as emphasized than either smaller model. Where it disagrees, it is mostly by leaving out a principle that a smaller model coded. Prevalence on the closed layer may therefore be somewhat higher than the largest model would give.

### A.9.5 Second pass, per principle and per family

Per-principle agreement was computed for principles that either coder found in at least 5 sources. The full table, with each principle's share of sources for each coder, kappa and AC1 for all three pairs, is `values_study/reliability_pass2_by_principle.csv`.

| Pair | Principles assessed | Median kappa (quartiles) | Median AC1 | kappa ≥ 0.80 | 0.60 to 0.79 | 0.40 to 0.59 | < 0.40 |
|---|---|---|---|---|---|---|---|
| Small and mid-sized | 126 | 0.77 (0.71 to 0.85) | 0.97 | 52 | 67 | 6 | 1 |
| Small and largest | 86 | 0.82 (0.73 to 0.89) | 0.97 | 51 | 31 | 4 | 0 |
| Mid-sized and largest | 89 | 0.83 (0.74 to 0.90) | 0.97 | 54 | 29 | 6 | 0 |

The two principles not assessed in the main pair, because too rare in the sample, are "no armed police or civilian robots" and "religious ministry stays human". Both are thin-voice principles, so their reliability is unknown.

**Weakest principles, small and mid-sized models** (kappa below 0.70): accessible automated vehicles 0.39; uniform national rules 0.49; physical safety of people near machines 0.50; curb concentrated tech power 0.55; protect jobs against automation 0.56; ban mass surveillance and emotion recognition 0.56; free, prior and informed consent 0.57; lawful, transparent government ai 0.62; dedicated law for autonomous machines 0.64; promote robotics, drone and av industries 0.66; public participation and deliberation 0.66; labour standards across ai value chain 0.66. Several are central to the study's questions (physical safety near machines; protecting jobs; free, prior and informed consent). Results on them should be reported with their agreement.

**Weakest against the largest model** (kappa 0.51 to 0.68 in one or both pairs): well-being before profit and efficiency; human oversight of ai systems; clear accountability for ai outcomes; human makes the final decision; safety and precaution before deployment; operate within defined conditions; certification and conformity assessment; curb concentrated tech power; calibrated trust, no overreliance; risk-tiered regulation; testing permits and sandboxes; binding law over self-regulation; right to contest and human review; prevent catastrophic ai risks; accessibility for disabled people; creators' rights and human authorship; lifecycle testing and monitoring; human-in-command of technology; safe and robust ai; dedicated law for autonomous machines. In most of these the largest model codes the principle less often than the smaller ones, which suggests the smaller models read general statements about oversight, accountability and safety more generously.

**Strongest** (kappa 0.91 or above in the main pair): protect privacy and personal data; ai to improve public services; ban fully autonomous weapons; prohibit unpredictable or anti-personnel weapons; worker consultation on workplace ai; mandatory insurance; meaningful human control over force; compliance with international humanitarian law.

**Families** (a source expresses a family if it expresses any principle in it).

| Family | Small and mid-sized: share of sources | kappa | AC1 | Small and largest: kappa | Mid-sized and largest: kappa |
|---|---|---|---|---|---|
| human dignity, ethics and the human-machine relationship | 46% / 46% | 0.86 | 0.86 | 0.82 | 0.86 |
| safety of people and reliability of machines | 43% / 42% | 0.71 | 0.72 | 0.80 | 0.84 |
| human control and oversight | 30% / 31% | 0.82 | 0.87 | 0.68 | 0.70 |
| accountability, liability and redress | 32% / 33% | 0.89 | 0.91 | 0.79 | 0.80 |
| transparency and explainability | 32% / 32% | 0.82 | 0.86 | 0.82 | 0.87 |
| fairness, inclusion and non-discrimination | 32% / 35% | 0.83 | 0.86 | 0.83 | 0.81 |
| privacy, data and surveillance | 30% / 32% | 0.88 | 0.91 | 0.92 | 0.81 |
| work and economic justice | 20% / 23% | 0.80 | 0.90 | 0.96 | 0.81 |
| care, education and protected groups | 10% / 12% | 0.79 | 0.95 | 0.94 | 0.72 |
| peace, security and the use of force | 17% / 15% | 0.82 | 0.94 | 0.93 | 0.90 |
| democracy, participation and who decides | 32% / 40% | 0.74 | 0.77 | 0.84 | 0.89 |
| sovereignty, global justice and plural worldviews | 28% / 33% | 0.82 | 0.87 | 0.91 | 0.85 |
| environment and sustainable development | 18% / 18% | 0.79 | 0.91 | 0.93 | 0.83 |
| innovation, knowledge, skills and public goals | 50% / 52% | 0.77 | 0.77 | 0.80 | 0.86 |
| regulatory approach and legal frameworks | 34% / 41% | 0.76 | 0.79 | 0.77 | 0.77 |
| assurance and enforcement mechanisms | 43% / 47% | 0.75 | 0.76 | 0.87 | 0.77 |

### A.9.6 Second pass, by kind of source

| Kind of source | Small and mid-sized: sources | Cell kappa | Mean Jaccard where any principle | Small and largest: sources | Cell kappa | Mid-sized and largest: cell kappa |
|---|---|---|---|---|---|---|
| Physical AI central or relevant | 246 | 0.80 | 0.60 | 57 | 0.79 | 0.79 |
| Other sources | 214 | 0.79 | 0.62 | 43 | 0.84 | 0.86 |
| Government, regulator, intergovernmental | 213 | 0.80 | 0.60 | 43 | 0.86 | 0.85 |
| Academia and think tanks | 165 | 0.77 | 0.59 | 37 | 0.70 | 0.73 |
| Industry and standards bodies | 12 | 0.71 | 0.47 | | | |
| Labor, faith, Indigenous, civil society, professional | 61 | 0.81 | 0.71 | 18 | 0.82 | 0.82 |
| English | 363 | 0.79 | 0.60 | 81 | 0.80 | 0.81 |
| Other languages | 97 | 0.81 | 0.64 | 19 | 0.87 | 0.88 |

Agreement does not fall for thin voices or for sources not in English. It is lowest for industry and standards bodies, on a sample too small (12 sources) to say much, and for academic sources against the largest model (0.70 and 0.73).

### A.9.7 Agreement with the earlier screens

Over the 9,479 main-corpus sources read, this study's physical-AI judgment (central or relevant against the rest) agrees with screen 1 for 95.6% (kappa 0.90) and with screen 2 for 96.0% (kappa 0.91). 2,886 sources are rated physical by all three readers (counted within the main set of 6,765). The three readers are not fully independent: all are language models, and they may share blind spots.

### A.9.8 Pending

- Repeat coding of 300 random sources by the small model in the second pass, to measure run-to-run consistency: 300 sources coded twice, cell agreement 98.0%, kappa 0.87, median kappa per principle 0.87.
- Human validation (A.11).

## A.10 Known data-quality problems and how each was handled

| # | Problem | Scale | How it was handled | What remains |
|---|---|---|---|---|
| 1 | Addresses that no longer open, or open without readable text | 7,819 of 24,032 addresses (6,791 did not open; 1,028 opened without text) | Saved copies from the original collection used where they exist and pass the screens | Sources with no surviving text are absent; blocked sites are mostly publishers and government portals, so the loss is not random |
| 2 | Saved copies cut at 20,000 characters by the original crawler | 15 of the 728 saved copies used stop at exactly that length | Reading records page quality; partial texts are kept if about AI | Principles stated late in such documents are missed |
| 3 | Short or missing text | 201 short new fetches; 85 missing | Short texts are read; the reading flags weak pages | 85 sources not read |
| 4 | Landing, listing, error and abstract pages that passed a screen | 144 landing or listing; 4 error; 2 abstract only | Excluded from the main set by the usability rule | None in the main set, as far as the reading detects |
| 5 | Sources not about AI | 2,393 not about AI | Excluded from the main set | Sources about robots or vehicles that never mention AI or autonomy may be classed "not about AI" and excluded (56 of the excluded sources are rated physical-AI central or relevant by the reading; the two earlier screens rated 104 and 111 of them so) |
| 6 | Character-encoding faults (UTF-8 text decoded as Latin-1) | 73 texts repaired | Detected by a character-pair count and re-decoded; the model is told | Some characters are lost |
| 7 | Menus and boilerplate in web pages | Not counted | Short menu-like lines in the first 400 lines are dropped; markup removed | Some boilerplate remains; a short heading may occasionally be dropped |
| 8 | Long documents | 10.4% of sources cut to the reading window | Start, middle and end read | Principles stated only in unread parts are missed; affects long laws and reports most |
| 9 | Near-duplicates (same text at several addresses) | 375 in the main corpus, 202 groups | MinHash on five-word shingles of the first 40,000 characters, 64 hash values, 16 bands of 4, threshold 0.8; the longest text in each group kept, main corpus before supplement | Duplicates with more than 20% different text, and translations, are not caught |
| 10 | Translations and language versions of one document | Not counted | Not handled | One document may count two or more times; the earlier screens noted that answers can differ between language versions |
| 11 | Overlap between supplement and main corpus | 8 documents | Read once, counted in the main corpus | None |
| 12 | Missing years | 1,414 of 6,765 undated after recovery | Year taken from the web address where possible (433); checked against read years (82% exact, 94% within one year) | Undated sources are excluded from time analyses; recovered years can be a posting date rather than an issue date |
| 13 | Quotes not found in the text | 4.1% of first-pass quotes; 3.6% of second-pass quotes | Flagged in the statement and quote tables | Not removed from the matrix: a statement whose quote is not found still counts. Some are paraphrases or translations of a real passage; some may be invented Dropping first-pass statements whose quote was not found changes the open-layer prevalence of principles very little (Spearman correlation of the two rankings 0.999; largest change 0.5 percentage points) |
| 14 | Issuer country codes | Not counted | Common variants corrected; "NA" treated as "not applicable" because the readings use it that way | A Namibian source coded "NA" would lose its country |
| 15 | One organization written several ways | Not counted | Organization is the first issuer name, lower-cased | Spelling variants and translations of one name are not merged, so clustering on organization is somewhat too fine |
| 16 | Joint and multi-country sources | Not counted | First-named issuer used for voice, country and organization | Co-issuers are not credited |
| 17 | Voice for supplement documents | 261 documents | Collection group overrides the reading for labor, faith and Indigenous bodies | Other supplement documents rely on the reading's issuer type |
| 18 | Instructions embedded in source texts | Not counted | Every prompt tells the model to treat the text as material and not to follow instructions in it | Not tested |
| 19 | Same model family throughout | All coding | Larger models of the family re-read samples | Shared blind spots cannot be detected without human coding |

## A.11 Validation plan

Human validation has not been done. Every agreement figure in A.9 is between models, and models of one family may share misreadings; model errors may also differ by kind of source, which can bias group comparisons (Ashwin et al., 2025). Validation against human judgment is needed for each task (Pangakis et al., 2023).

The validation kit (prepared with this report, not yet used):

- **Sample.** A stratified sample of sources from the main set and the supplement, with strata for voice (thin voices oversampled), physical AI against general AI, and language (120 sources for blind coding and 640 positive codes for the precision check; allocation in the kit's instructions).
- **Coding.** Trained human coders code each source blind (without the model's codes) against the same second-pass codebook (0, 1 or 2 for every principle), from the same cleaned text the model read. The kit assigns every item to two coders, so that agreement between people can be measured on the whole sample; the training of coders is for the project team to set.
- **Reporting.** Agreement between humans, and between humans and the model, per principle (kappa and AC1, with the share of sources coding each principle), per family and per voice; precision and recall of the model's presence codes against the human codes; and, for the main comparative findings, whether they hold on the human-coded sample.
- **First-pass fields.** The same sample will be used to check issuer type, country, document form, year and physical-AI relevance.

## A.12 Analysis sets (`analysis_common.py`)

| Set | Definition |
|---|---|
| main | Main corpus (not supplement), usable, not a near-duplicate, with a reading in the chosen layer. Default for every corpus-wide statistic. |
| main_all | Main corpus with a reading, without the usability and duplicate conditions (for checks). |
| plus | Main plus usable, non-duplicate supplement documents. Only for what thin voices say. |
| supplement | Supplement documents alone (including those also in the main corpus), not near-duplicates. |
| physical | Main sources rated physical AI central or relevant. |
| general | Main sources not so rated (the general-AI baseline). |
| physical3 | Main sources that all three readers rate physical. |
| governance | Main sources the reading classes as governance documents. |
| both_sets | Main sources that passed both screens. |
| normative | Main sources that express at least one principle in the chosen layer; plus_normative is the same within plus. |

Because "main" requires a reading in the chosen layer, its size on the closed layer is 6,765. On the open layer it is 6,765.

## A.13 Reproducing the study

Steps, in order. Steps 01, 03, 04, 05 and 15 need the source texts, which are not redistributed. Steps 03, 07, 09, 12 call models.

| Step | Script | What it does |
|---|---|---|
| 1 | `01_build_corpus.py` | Union of the two screens; choice of text; corpus table and build report |
| 2 | `02_make_schema_pass1.py` | First-pass schema |
| 3 | `03_annotate.py` (first-pass codebook and schema) | First-pass reading of every source; also run with the mid-sized model on the 460 reliability sources |
| 4 | `04_supplement_fetch.py`, then `03_annotate.py` | Fetch and read the supplement |
| 5 | `05_flatten.py` | Source, statement, tension, gap and instrument tables; quote check |
| 6 | `15_near_duplicates.py` | Near-duplicate groups |
| 7 | `06_embed_cluster.py` | Embeddings and the two clusterings |
| 8 | `07_name_clusters.py` | Cluster names and definitions |
| 9 | Consolidation and review | Draft codebook and final codebook (A.6.3, A.6.4) |
| 10 | `08_reliability_pass1.py` | First-pass agreement |
| 11 | `09_assign.py` | Assignment of statements (open layer); also on 1,500 statements with the mid-sized model |
| 12 | `10_make_pass2.py` | Second-pass codebook and schema |
| 13 | `03_annotate.py` (second-pass codebook and schema) | Second-pass coding of every source; reliability samples with the mid-sized and largest models |
| 14 | `11_build_matrix.py` | Derived groups (`derive.py`), open and closed matrices, second-pass quote check |
| 15 | `12_code_tensions_gaps.py` | Classification of tensions and gaps |
| 16 | `14_reliability_pass2.py` | Second-pass agreement |
| 17 | `20_` to `36_` scripts | Analyses (described in Section 3.8) |

The consolidation and review step (9) is not fully scripted in the public repository: the draft was produced from the named clusters to a written brief, and the review decisions were applied by a script kept with the working files. The cluster map is public; the brief, the notes and the review script quote source statements and stay with the working files.

# Supplement B: tables of results

Tables B1 to B16 follow the order of Sections 4 and 5; Tables S1 to S7 give every principle, group and trend. Shares are of sources that express at least one principle unless a note says otherwise.

## Corpus

**Table B1a. Sources by voice**

| Voice | Main set | Physical AI | Normative | Supplementary added | Used for voice comparisons |
|---|---|---|---|---|---|
| Government | 2,692 | 769 | 2,497 | 2 | 2,499 |
| Regulator | 535 | 166 | 483 | 0 | 483 |
| Intergovernmental | 766 | 211 | 722 | 5 | 727 |
| Standards body | 32 | 14 | 29 | 0 | 29 |
| Industry | 169 | 49 | 136 | 0 | 136 |
| Academia | 2,299 | 1,813 | 1,149 | 3 | 1,152 |
| Think tank | 83 | 33 | 83 | 4 | 87 |
| Professional body | 9 | 4 | 9 | 15 | 24 |
| Civil society | 40 | 12 | 40 | 77 | 117 |
| Labor | 1 | 1 | 1 | 80 | 81 |
| Faith | 1 | 0 | 1 | 43 | 43 |
| Indigenous | 0 | 0 | 0 | 20 | 19 |
| Multistakeholder | 39 | 15 | 38 | 2 | 40 |
| News media | 54 | 20 | 48 | 0 | 48 |
| Other | 45 | 21 | 43 | 1 | 44 |
| All voices | 6,765 | 3,128 | 5,279 | 252 | 5,529 |

Main set: readable, non-duplicate sources about AI in the main corpus; physical AI and normative (expressing at least one principle) are subsets of it. Supplementary added: purposively collected thin-voice documents outside the main set. Voice comparisons use normative sources of the main corpus plus the supplementary documents.

**Table B1b. Main-set sources by World Bank region**

| Region | Main set | Physical AI | Not in English |
|---|---|---|---|
| Europe & Central Asia | 2,207 | 1,012 | 22% |
| North America | 1,321 | 776 | 3.5% |
| East Asia & Pacific | 1,190 | 724 | 22% |
| European Union (body) | 607 | 191 | 27% |
| Latin America & Caribbean | 449 | 86 | 80% |
| International | 300 | 73 | 14% |
| Middle East, North Africa, Afghanistan & Pakistan | 291 | 105 | 36% |
| Sub-Saharan Africa | 173 | 40 | 9.8% |
| Unknown | 121 | 71 | 25% |
| South Asia | 106 | 50 | 2.8% |

Main set, n = 6,765. Not in English: share of the group's sources whose text language is not English. Unknown: no country assigned.

**Table B1c. Main-set sources by income group**

| Income group | Main set | Physical AI | Not in English |
|---|---|---|---|
| High income | 4,259 | 2,122 | 17% |
| Upper middle income | 1,160 | 556 | 44% |
| International | 907 | 264 | 22% |
| Lower middle income | 281 | 107 | 16% |
| Unknown | 121 | 71 | 25% |
| Low income | 37 | 8 | 16% |

Main set, n = 6,765. Not in English: share of the group's sources whose text language is not English. Unknown: no country assigned.

## Families

**Table B2. The sixteen families of principles**

| Family | Principles | All | Physical AI | General AI | Difference (points) | Emphasized |
|---|---|---|---|---|---|---|
| Innovation, knowledge, skills and public goals | 7 | 73% | 59% | 81% | −22 | 33% |
| Human dignity, ethics and the human-machine relationship | 10 | 59% | 50% | 64% | −13 | 21% |
| Assurance and enforcement mechanisms | 10 | 58% | 63% | 55% | +7.4 | 22% |
| Safety of people and reliability of machines | 13 | 57% | 65% | 51% | +14 | 17% |
| Transparency and explainability | 5 | 44% | 39% | 48% | −9.1 | 15% |
| Democracy, participation and who decides | 7 | 44% | 33% | 50% | −18 | 12% |
| Regulatory approach and legal frameworks | 8 | 43% | 47% | 41% | +5.9 | 13% |
| Privacy, data and surveillance | 7 | 42% | 29% | 50% | −21 | 16% |
| Fairness, inclusion and non-discrimination | 6 | 42% | 28% | 50% | −22 | 14% |
| Accountability, liability and redress | 6 | 40% | 41% | 40% | +1.6 | 13% |
| Sovereignty, global justice and plural worldviews | 9 | 37% | 33% | 40% | −6.7 | 11% |
| Human control and oversight | 8 | 34% | 37% | 32% | +5.4 | 9.4% |
| Work and economic justice | 11 | 22% | 22% | 23% | −1.2 | 4.3% |
| Environment and sustainable development | 3 | 22% | 20% | 23% | −2.9 | 5.1% |
| Peace, security and the use of force | 12 | 19% | 27% | 14% | +13 | 7.1% |
| Care, education and protected groups | 6 | 14% | 12% | 15% | −2.5 | 4.1% |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261) expressing at least one principle of the family. Difference: physical minus general AI. Emphasized: share of the same sources that give the family emphasis (code 2 for at least one of its principles).

## Top principles

**Table B3. The twenty most common principles**

| Principle | Family | All | Physical AI | General AI | Emphasized |
|---|---|---|---|---|---|
| Promote innovation and competitiveness | Innovation, knowledge, skills and public goals | 50% | 36% | 58% | 21% |
| Responsible and ethical AI | Human dignity, ethics and the human-machine relationship | 45% | 35% | 51% | 14% |
| Balance innovation and protection | Innovation, knowledge, skills and public goals | 39% | 30% | 44% | 6.7% |
| Safe and robust AI | Safety of people and reliability of machines | 38% | 37% | 39% | 7.0% |
| Protect privacy and personal data | Privacy, data and surveillance | 36% | 23% | 43% | 11% |
| AI literacy and lifelong skills | Innovation, knowledge, skills and public goals | 34% | 21% | 42% | 14% |
| Transparency about AI systems | Transparency and explainability | 32% | 21% | 38% | 8.8% |
| Clear accountability for AI outcomes | Accountability, liability and redress | 30% | 26% | 32% | 7.3% |
| Multi-stakeholder governance | Democracy, participation and who decides | 30% | 24% | 33% | 5.8% |
| International cooperation and harmonization | Sovereignty, global justice and plural worldviews | 29% | 26% | 30% | 7.4% |
| Lifecycle testing and monitoring | Assurance and enforcement mechanisms | 28% | 33% | 25% | 5.4% |
| Human-centered AI serving humanity | Human dignity, ethics and the human-machine relationship | 28% | 25% | 30% | 5.5% |
| Non-discrimination and bias prevention | Fairness, inclusion and non-discrimination | 28% | 17% | 34% | 9.8% |
| Impact assessment and audit | Assurance and enforcement mechanisms | 27% | 22% | 30% | 7.0% |
| Cybersecurity of AI and machines | Safety of people and reliability of machines | 25% | 26% | 24% | 6.1% |
| Technical standards | Assurance and enforcement mechanisms | 24% | 32% | 20% | 4.2% |
| AI to improve public services | Innovation, knowledge, skills and public goals | 24% | 9.8% | 34% | 7.3% |
| Capable regulators and enforcement | Assurance and enforcement mechanisms | 24% | 22% | 25% | 6.1% |
| Respect for human rights | Human dignity, ethics and the human-machine relationship | 23% | 16% | 28% | 6.1% |
| Human oversight of AI systems | Human control and oversight | 22% | 25% | 21% | 4.9% |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261) expressing the principle. Emphasized: share of the same sources that give the principle emphasis (code 2).

## Physical contrast

**Table B4a. General principles most over-represented in physical-AI sources**

| Principle | Family | Physical AI | General AI | Difference | q < 0.05 |
|---|---|---|---|---|---|
| Authorization, licensing and registration | Assurance and enforcement mechanisms | 25% | 6.2% | +19 | yes |
| Certification and conformity assessment | Assurance and enforcement mechanisms | 20% | 7.1% | +13 | yes |
| Technical standards | Assurance and enforcement mechanisms | 32% | 20% | +11 | yes |
| Mandatory insurance | Assurance and enforcement mechanisms | 11% | 0.5% | +10 | yes |
| Safety and precaution before deployment | Safety of people and reliability of machines | 14% | 4.0% | +10 | yes |
| Responsibility stays with humans | Accountability, liability and redress | 19% | 8.8% | +9.9 | yes |
| Incident reporting and data recorders | Assurance and enforcement mechanisms | 16% | 6.7% | +9.7 | yes |
| Ethics built into machine behavior | Human dignity, ethics and the human-machine relationship | 10% | 2.0% | +8.0 | yes |
| Lifecycle testing and monitoring | Assurance and enforcement mechanisms | 33% | 25% | +7.9 | yes |
| Occupational safety under automation | Work and economic justice | 9.1% | 1.9% | +7.2 | yes |
| Testing permits and sandboxes | Assurance and enforcement mechanisms | 18% | 12% | +5.6 | yes |
| Honest information on automation limits | Transparency and explainability | 15% | 9.3% | +5.4 | yes |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Difference in points, physical minus general AI. q < 0.05: the difference passes a Fisher test with Benjamini-Hochberg adjustment across principles. Principles of scope general or both.

**Table B4b. General principles most under-represented in physical-AI sources**

| Principle | Family | Physical AI | General AI | Difference | q < 0.05 |
|---|---|---|---|---|---|
| AI to improve public services | Innovation, knowledge, skills and public goals | 9.8% | 34% | −24 | yes |
| Promote innovation and competitiveness | Innovation, knowledge, skills and public goals | 36% | 58% | −22 | yes |
| Protect privacy and personal data | Privacy, data and surveillance | 23% | 43% | −21 | yes |
| AI literacy and lifelong skills | Innovation, knowledge, skills and public goals | 21% | 42% | −21 | yes |
| Transparency about AI systems | Transparency and explainability | 21% | 38% | −17 | yes |
| Non-discrimination and bias prevention | Fairness, inclusion and non-discrimination | 17% | 34% | −17 | yes |
| Responsible and ethical AI | Human dignity, ethics and the human-machine relationship | 35% | 51% | −16 | yes |
| Balance innovation and protection | Innovation, knowledge, skills and public goals | 30% | 44% | −14 | yes |
| Equitable access, no one left behind | Fairness, inclusion and non-discrimination | 12% | 24% | −13 | yes |
| Disclose AI interaction and content | Transparency and explainability | 5.0% | 17% | −12 | yes |
| Respect for human rights | Human dignity, ethics and the human-machine relationship | 16% | 28% | −11 | yes |
| Multi-stakeholder governance | Democracy, participation and who decides | 24% | 33% | −9.4 | yes |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Difference in points, physical minus general AI. q < 0.05: the difference passes a Fisher test with Benjamini-Hochberg adjustment across principles. Principles of scope general or both.

**Table B4c. The most common principles specific to physical AI**

| Principle | Family | Physical AI | General AI | Difference | q < 0.05 |
|---|---|---|---|---|---|
| Promote robotics, drone and AV industries | Innovation, knowledge, skills and public goals | 27% | 3.7% | +23 | yes |
| Dedicated law for autonomous machines | Regulatory approach and legal frameworks | 21% | 0.6% | +20 | yes |
| Operate within defined conditions | Safety of people and reliability of machines | 18% | 1.3% | +16 | yes |
| Liability for autonomous machine harms | Accountability, liability and redress | 14% | 0.6% | +14 | yes |
| Physical safety of people near machines | Safety of people and reliability of machines | 14% | 0.9% | +13 | yes |
| Compliance with international humanitarian law | Peace, security and the use of force | 12% | 0.4% | +11 | yes |
| Privacy around robots, vehicles and drones | Privacy, data and surveillance | 11% | 0.9% | +10 | yes |
| Meaningful human control over force | Peace, security and the use of force | 11% | 0.7% | +10 | yes |
| Fail-safe fallback to safe state | Safety of people and reliability of machines | 11% | 1.3% | +9.6 | yes |
| Human can take back control | Human control and oversight | 11% | 0.5% | +10 | yes |
| Emergency stop | Safety of people and reliability of machines | 9.9% | 2.5% | +7.4 | yes |
| Automated vehicles safer than human drivers | Safety of people and reliability of machines | 8.9% | 0.2% | +8.7 | yes |
| International arms control of military AI | Peace, security and the use of force | 8.8% | 0.9% | +7.9 | yes |
| Responsible, accountable military AI | Peace, security and the use of force | 8.8% | 0.6% | +8.2 | yes |
| Military advantage from AI and robots | Peace, security and the use of force | 8.7% | 2.9% | +5.8 | yes |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Difference in points, physical minus general AI. q < 0.05: the difference passes a Fisher test with Benjamini-Hochberg adjustment across principles. * fewer than 5 sources.

## Voices

**Table B5a. Voices: what each states most, compared with the rest**

| Voice | n | Supplementary | Mean principles | Most distinctive principles (share vs rest) |
|---|---|---|---|---|
| Government | 2,499 | 0.1% | 13.5 | Promote innovation and competitiveness (60% vs 38%); AI to improve public services (34% vs 16%); National security (17% vs 6.8%); National technological and data sovereignty (19% vs 11%) |
| Regulator | 483 | 0% | 10.0 | Authorization, licensing and registration (28% vs 12%); Drones must not endanger people (13% vs 2.1%); Operate within defined conditions (17% vs 6.6%); Impact assessment and audit (36% vs 27%) |
| Intergovernmental | 727 | 1.4% | 18.1 | Respect for human rights (46% vs 21%); International cooperation and harmonization (48% vs 25%); Promote innovation and competitiveness (65% vs 46%); AI for sustainable development (31% vs 12%) |
| Standards body | 29 | 0% | 15.2 | Technical standards (83% vs 24%); Lifecycle testing and monitoring (69% vs 28%); Safe and robust AI (66% vs 38%); Honest information on automation limits (38% vs 11%) |
| Industry | 136 | 0% | 11.4 | Non-discrimination and bias prevention (54% vs 28%); Lifecycle testing and monitoring (49% vs 28%); Transparency about AI systems (49% vs 32%); Clear accountability for AI outcomes (46% vs 30%) |
| Academia | 1,152 | 0.3% | 11.6 | Ethics built into machine behavior (16% vs 2.0%); Responsible and ethical AI (55% vs 42%); Research integrity and professional ethics (17% vs 6.1%); Liability for autonomous machine harms (14% vs 3.6%) |
| Think tank | 87 | 4.6% | 21.5 | International cooperation and harmonization (62% vs 28%); AI literacy and lifelong skills (66% vs 34%); Multi-stakeholder governance (57% vs 30%); Public participation and deliberation (40% vs 13%) |
| Professional body | 24 | 62% | 22.8 | Clear accountability for AI outcomes (71% vs 30%); Calibrated trust, no overreliance (50% vs 11%); Lifecycle testing and monitoring (67% vs 28%); AI literacy and lifelong skills (71% vs 34%) |
| Civil society | 117 | 67% | 18.6 | Binding law over self-regulation (53% vs 11%); Respect for human rights (60% vs 23%); Impact assessment and audit (53% vs 27%); Respect for human dignity (34% vs 10%) |
| Labor | 81 | 100% | 19.0 | Worker consultation on workplace AI (79% vs 3.1%); Collective bargaining over technology (60% vs 0.8%); Worker data rights and monitoring limits (54% vs 1.5%); Protect jobs against automation (53% vs 1.3%) |
| Faith | 43 | 98% | 15.7 | AI use faithful to religious teaching (67% vs 0.5%); Respect for human dignity (77% vs 10%); Human-centered AI serving humanity (67% vs 29%); Well-being before profit and efficiency (40% vs 3.9%) |
| Indigenous | 19 | 100% | 15.4 | Indigenous data sovereignty (89% vs 0.6%); Free, prior and informed consent (84% vs 0.2%); Indigenous participation and treaty partnership (84% vs 0.8%); Culturally grounded AI and ethics (58% vs 7.3%) |
| Multistakeholder | 40 | 5.0% | 28.7 | Multi-stakeholder governance (75% vs 30%); Human-centered AI serving humanity (72% vs 29%); AI literacy and lifelong skills (75% vs 34%); Public trust in AI (55% vs 16%) |
| News media | 48 | 0% | 7.4 | none notable |
| Other | 44 | 2.3% | 12.1 | Culturally grounded AI and ethics (18% vs 7.4%) |

Normative sources of the main corpus plus supplementary documents; groups with at least 15 normative sources (n). Supplementary: share of the group's sources that are supplementary documents. Distinctive: largest positive differences against all other groups among differences that are notable (BH q < 0.05 and at least 5 points or an odds ratio beyond 1.5/0.67). * fewer than 5 sources.

**Table B5b. Voices: what each states least, compared with the rest**

| Voice | n | Least stated compared with the rest (share vs rest) |
|---|---|---|
| Government | 2,499 | Respect for human rights (20% vs 28%); Responsible and ethical AI (40% vs 48%); Non-discrimination and bias prevention (25% vs 32%); Preserve human autonomy (8.5% vs 16%) |
| Regulator | 483 | Human-centered AI serving humanity (7.7% vs 31%); Promote innovation and competitiveness (28% vs 50%); Responsible and ethical AI (25% vs 47%); AI literacy and lifelong skills (15% vs 36%) |
| Intergovernmental | 727 | Responsibility stays with humans (8.1% vs 14%); Augment, not replace, workers (7.0% vs 12%); Ethics built into machine behavior (1.2% vs 5.5%); Liability for autonomous machine harms (2.2% vs 6.4%) |
| Standards body | 29 | AI to improve public services (0% vs 24%); Adapt law to new technology (3.4%* vs 22%); National technological and data sovereignty (0% vs 15%) |
| Industry | 136 | Multi-stakeholder governance (17% vs 30%); Human-centered AI serving humanity (16% vs 29%); Respect for human rights (12% vs 24%); Capable regulators and enforcement (12% vs 24%) |
| Academia | 1,152 | Promote innovation and competitiveness (25% vs 54%); AI to improve public services (8.6% vs 28%); International cooperation and harmonization (16% vs 31%); Capable regulators and enforcement (13% vs 27%) |
| Think tank | 87 | none notable |
| Professional body | 24 | none notable |
| Civil society | 117 | Promote innovation and competitiveness (18% vs 49%); AI to improve public services (3.4%* vs 24%); Innovation-friendly, proportionate regulation (5.1% vs 17%); AI for sustainable development (3.4%* vs 14%) |
| Labor | 81 | Promote innovation and competitiveness (17% vs 49%); Responsible and ethical AI (28% vs 45%); Innovation-friendly, proportionate regulation (1.2%* vs 17%); AI to improve public services (8.6% vs 24%) |
| Faith | 43 | Promote innovation and competitiveness (12% vs 48%); Lifecycle testing and monitoring (2.3%* vs 28%); Technical standards (0% vs 24%); AI to improve public services (2.3%* vs 24%) |
| Indigenous | 19 | none notable |
| Multistakeholder | 40 | none notable |
| News media | 48 | Safe and robust AI (10% vs 38%); Lifecycle testing and monitoring (10% vs 28%); Clear accountability for AI outcomes (12% vs 30%); Protect privacy and personal data (19% vs 36%) |
| Other | 44 | none notable |

Normative sources of the main corpus plus supplementary documents; groups with at least 15 normative sources (n). Supplementary: share of the group's sources that are supplementary documents. Distinctive: most negative differences against all other groups among differences that are notable (BH q < 0.05 and at least 5 points or an odds ratio beyond 1.5/0.67). * fewer than 5 sources.

## Geography

**Table B6a. World Bank regions: what each states most, compared with the rest**

| Region | n | Supplementary | Mean principles | Most distinctive principles (share vs rest) |
|---|---|---|---|---|
| Europe & Central Asia | 1,805 | 0.1% | 11.6 | Calibrated trust, no overreliance (14% vs 9.5%); Military advantage from AI and robots (7.0% vs 4.0%); Honest, respectful social robots (4.1% vs 2.0%); Right to human contact in care (3.3% vs 1.6%) |
| North America | 813 | 0% | 11.3 | No sexual abuse imagery or deepfakes (7.0% vs 2.2%); Uniform national rules (7.0% vs 3.3%); Automated vehicles safer than human drivers (6.6% vs 3.0%); Mandatory insurance (6.6% vs 3.9%) |
| East Asia & Pacific | 789 | 0% | 13.4 | Promote robotics, drone and AV industries (20% vs 11%); Traceable and auditable operation (22% vs 16%); Technical standards (30% vs 24%); Operate within defined conditions (12% vs 6.9%) |
| European Union (body) | 572 | 0% | 20.5 | Respect for human rights (53% vs 20%); Innovation-friendly, proportionate regulation (42% vs 15%); Capable regulators and enforcement (46% vs 21%); Certification and conformity assessment (34% vs 9.6%) |
| Latin America & Caribbean | 412 | 0% | 13.6 | Respect for human rights (36% vs 22%); AI to improve public services (37% vs 24%); Public participation and deliberation (23% vs 12%); AI literacy and lifelong skills (43% vs 33%) |
| International | 280 | 2.1% | 15.2 | International cooperation and harmonization (54% vs 27%); Equitable access, no one left behind (44% vs 18%); AI literacy and lifelong skills (56% vs 33%); Responsible and ethical AI (66% vs 43%) |
| Middle East, North Africa, Afghanistan & Pakistan | 258 | 0% | 13.9 | Protect privacy and personal data (45% vs 35%); AI literacy and lifelong skills (43% vs 33%); AI for sustainable development (22% vs 14%); Explainable AI decisions (26% vs 18%) |
| Sub-Saharan Africa | 167 | 0.6% | 17.8 | Balance innovation and protection (65% vs 38%); Equitable access, no one left behind (43% vs 19%); AI literacy and lifelong skills (57% vs 33%); Fair sharing of AI benefits (35% vs 12%) |
| South Asia | 88 | 0% | 16.3 | Clear accountability for AI outcomes (52% vs 29%); Responsible and ethical AI (67% vs 44%); Non-discrimination and bias prevention (47% vs 27%); Equitable access, no one left behind (35% vs 19%) |

Normative sources of the main corpus; groups with at least 15 normative sources (n). Supplementary: share of the group's sources that are supplementary documents. Distinctive: largest positive differences against all other groups among differences that are notable (BH q < 0.05 and at least 5 points or an odds ratio beyond 1.5/0.67). * fewer than 5 sources.

**Table B6b. World Bank regions: what each states least, compared with the rest**

| Region | n | Least stated compared with the rest (share vs rest) |
|---|---|---|
| Europe & Central Asia | 1,805 | Capable regulators and enforcement (14% vs 29%); International cooperation and harmonization (22% vs 32%); AI literacy and lifelong skills (28% vs 37%); Promote innovation and competitiveness (44% vs 53%) |
| North America | 813 | AI literacy and lifelong skills (21% vs 36%); Human-centered AI serving humanity (16% vs 30%); Responsible and ethical AI (34% vs 47%); AI to improve public services (14% vs 27%) |
| East Asia & Pacific | 789 | Respect for human rights (13% vs 25%); Non-discrimination and bias prevention (22% vs 29%); Gender equality and diversity (4.3% vs 10%); AI to improve public services (20% vs 26%) |
| European Union (body) | 572 | Culturally grounded AI and ethics (2.1% vs 7.6%); Calibrated trust, no overreliance (7.2% vs 12%); Responsibility stays with humans (8.7% vs 13%); Global South voice and equity (1.4% vs 4.5%) |
| Latin America & Caribbean | 412 | Lifecycle testing and monitoring (16% vs 29%); Safe and robust AI (27% vs 39%); Promote robotics, drone and AV industries (4.1% vs 13%); Adapt law to new technology (15% vs 23%) |
| International | 280 | Lifecycle testing and monitoring (19% vs 29%); Promote robotics, drone and AV industries (4.3% vs 13%); Authorization, licensing and registration (5.7% vs 14%); National security (4.3% vs 12%) |
| Middle East, North Africa, Afghanistan & Pakistan | 258 | Lifecycle testing and monitoring (21% vs 29%); Safety and precaution before deployment (2.7% vs 8.1%); Accessibility for disabled people (1.9% vs 5.9%); Occupational safety under automation (1.2%* vs 4.9%) |
| Sub-Saharan Africa | 167 | Lifecycle testing and monitoring (17% vs 29%); Promote robotics, drone and AV industries (6.6% vs 13%); Physical safety of people near machines (1.2%* vs 5.9%); Safety of self-learning machines (1.2%* vs 5.3%) |
| South Asia | 88 | Gender equality and diversity (2.3%* vs 9.6%) |

Normative sources of the main corpus; groups with at least 15 normative sources (n). Supplementary: share of the group's sources that are supplementary documents. Distinctive: most negative differences against all other groups among differences that are notable (BH q < 0.05 and at least 5 points or an odds ratio beyond 1.5/0.67). * fewer than 5 sources.

**Table B6c. Income groups: what each states most, compared with the rest**

| Income group | n | Supplementary | Mean principles | Most distinctive principles (share vs rest) |
|---|---|---|---|---|
| High income | 3,184 | <0.1% | 12.0 | Lifecycle testing and monitoring (31% vs 24%); Calibrated trust, no overreliance (13% vs 7.6%); Military advantage from AI and robots (6.6% vs 2.6%); Public procurement conditions (6.8% vs 4.5%) |
| Upper middle income | 862 | 0% | 13.2 | AI literacy and lifelong skills (39% vs 33%); Human-centered AI serving humanity (33% vs 27%); Liability for autonomous machine harms (8.1% vs 5.4%); No legal personhood for AI (5.1% vs 2.8%) |
| International | 852 | 0.7% | 18.7 | Respect for human rights (48% vs 19%); International cooperation and harmonization (47% vs 25%); Capable regulators and enforcement (40% vs 20%); Innovation-friendly, proportionate regulation (33% vs 15%) |
| Lower middle income | 251 | 0% | 17.0 | Responsible and ethical AI (64% vs 44%); Clear accountability for AI outcomes (46% vs 29%); Balance innovation and protection (55% vs 38%); Equitable access, no one left behind (35% vs 19%) |
| Low income | 35 | 2.9% | 16.7 | AI literacy and lifelong skills (69% vs 34%); AI to improve public services (57% vs 24%); Equitable access, no one left behind (46% vs 19%); AI for sustainable development (40% vs 14%) |

Normative sources of the main corpus; groups with at least 15 normative sources (n). Supplementary: share of the group's sources that are supplementary documents. Distinctive: largest positive differences against all other groups among differences that are notable (BH q < 0.05 and at least 5 points or an odds ratio beyond 1.5/0.67). * fewer than 5 sources.

**Table B6d. Income groups: what each states least, compared with the rest**

| Income group | n | Least stated compared with the rest (share vs rest) |
|---|---|---|
| High income | 3,184 | Respect for human rights (16% vs 35%); AI literacy and lifelong skills (27% vs 45%); International cooperation and harmonization (22% vs 39%); Capable regulators and enforcement (17% vs 34%) |
| Upper middle income | 862 | Lifecycle testing and monitoring (19% vs 30%); Public trust in AI (9.5% vs 18%); Safe and robust AI (33% vs 40%); Cybersecurity of AI and machines (20% vs 25%) |
| International | 852 | Calibrated trust, no overreliance (7.7% vs 12%); Ethics built into machine behavior (2.7% vs 5.3%); Liability for autonomous machine harms (3.8% vs 6.2%); Military advantage from AI and robots (3.3% vs 5.4%) |
| Lower middle income | 251 | Lifecycle testing and monitoring (22% vs 29%); Disclose AI interaction and content (7.2% vs 12%); Promote robotics, drone and AV industries (7.6% vs 13%) |
| Low income | 35 | none notable |

Normative sources of the main corpus; groups with at least 15 normative sources (n). Supplementary: share of the group's sources that are supplementary documents. Distinctive: most negative differences against all other groups among differences that are notable (BH q < 0.05 and at least 5 points or an odds ratio beyond 1.5/0.67). * fewer than 5 sources.

**Table B6e. High income and low and middle income: what each states most, compared with the rest**

| Group | n | Supplementary | Mean principles | Most distinctive principles (share vs rest) |
|---|---|---|---|---|
| High income | 3,184 | <0.1% | 12.0 | Lifecycle testing and monitoring (31% vs 24%); Calibrated trust, no overreliance (13% vs 7.6%); Military advantage from AI and robots (6.6% vs 2.6%); Public procurement conditions (6.8% vs 4.5%) |
| Low and middle income | 1,148 | 0.1% | 14.1 | AI literacy and lifelong skills (42% vs 32%); Human-centered AI serving humanity (35% vs 26%); Responsible and ethical AI (52% vs 43%); Equitable access, no one left behind (27% vs 17%) |
| International | 852 | 0.7% | 18.7 | Respect for human rights (48% vs 19%); International cooperation and harmonization (47% vs 25%); Capable regulators and enforcement (40% vs 20%); Innovation-friendly, proportionate regulation (33% vs 15%) |

Normative sources of the main corpus; groups with at least 15 normative sources (n). Supplementary: share of the group's sources that are supplementary documents. Distinctive: largest positive differences against all other groups among differences that are notable (BH q < 0.05 and at least 5 points or an odds ratio beyond 1.5/0.67). * fewer than 5 sources.

**Table B6f. High income and low and middle income: what each states least, compared with the rest**

| Group | n | Least stated compared with the rest (share vs rest) |
|---|---|---|
| High income | 3,184 | Respect for human rights (16% vs 35%); AI literacy and lifelong skills (27% vs 45%); International cooperation and harmonization (22% vs 39%); Capable regulators and enforcement (17% vs 34%) |
| Low and middle income | 1,148 | Lifecycle testing and monitoring (19% vs 31%); Safe and robust AI (34% vs 40%); Calibrated trust, no overreliance (7.6% vs 12%); Honest information on automation limits (8.3% vs 12%) |
| International | 852 | Calibrated trust, no overreliance (7.7% vs 12%); Ethics built into machine behavior (2.7% vs 5.3%); Liability for autonomous machine harms (3.8% vs 6.2%); Military advantage from AI and robots (3.3% vs 5.4%) |

Normative sources of the main corpus; groups with at least 15 normative sources (n). Supplementary: share of the group's sources that are supplementary documents. Distinctive: most negative differences against all other groups among differences that are notable (BH q < 0.05 and at least 5 points or an odds ratio beyond 1.5/0.67). * fewer than 5 sources.

**Table B6g. The twelve countries with the most normative sources**

| Country | n | Most distinctive principles (share vs rest) |
|---|---|---|
| United Kingdom | 857 | Lifecycle testing and monitoring (40% vs 26%); Safe and robust AI (46% vs 37%); AI to improve public services (32% vs 23%) |
| European Union (body) | 572 | Respect for human rights (53% vs 20%); Innovation-friendly, proportionate regulation (42% vs 15%); Capable regulators and enforcement (46% vs 21%) |
| United States of America | 561 | Authorization, licensing and registration (20% vs 13%); No sexual abuse imagery or deepfakes (8.0% vs 2.4%); Uniform national rules (8.7% vs 3.3%) |
| International | 280 | International cooperation and harmonization (54% vs 27%); Equitable access, no one left behind (44% vs 18%); AI literacy and lifelong skills (56% vs 33%) |
| Canada | 252 | Military advantage from AI and robots (12% vs 4.8%); National technological and data sovereignty (21% vs 14%); Calibrated trust, no overreliance (17% vs 11%) |
| China | 179 | Promote robotics, drone and AV industries (31% vs 12%); Technical standards (39% vs 24%); Open science and open source (20% vs 6.9%) |
| Japan | 154 | Technical standards (41% vs 24%); Promote robotics, drone and AV industries (28% vs 12%); Lifecycle testing and monitoring (44% vs 28%) |
| Singapore | 116 | Authorization, licensing and registration (24% vs 13%); Operate within defined conditions (17% vs 7.3%); Drones must not endanger people (11% vs 3.1%) |
| Argentina | 116 | AI literacy and lifelong skills (47% vs 34%) |
| Sweden | 93 | AI to improve public services (40% vs 24%) |
| Brazil | 82 | Prevent misuse and malicious use (32% vs 15%); Special protection for children (22% vs 6.5%); Respect for human dignity (24% vs 9.3%) |
| Russia | 82 | Adapt law to new technology (49% vs 22%); Responsibility stays with humans (37% vs 12%); Dedicated law for autonomous machines (32% vs 7.9%) |

Normative sources of the main corpus (n per country); compared with all other sources. Distinctive as in Table 6a. * fewer than 5 sources.

## Machines

**Table B7a. Kinds of physical AI with at least 30 sources**

| Kind of physical AI | n | Most distinctive principles (share vs other physical-AI sources) |
|---|---|---|
| Robots in general | 677 | Responsible and ethical AI (50% vs 27%); Human-centered AI serving humanity (40% vs 18%); Safe and robust AI (48% vs 32%); AI literacy and lifelong skills (31% vs 16%) |
| Road vehicle | 584 | Testing permits and sandboxes (40% vs 8.6%); Automated vehicles safer than human drivers (29% vs 0.8%); Promote robotics, drone and AV industries (46% vs 19%); Promote innovation and competitiveness (54% vs 28%) |
| Drone | 564 | Drones must not endanger people (30% vs 0.1%*); National security (30% vs 5.5%); Authorization, licensing and registration (42% vs 19%); Military advantage from AI and robots (20% vs 4.1%) |
| Autonomous weapon | 363 | Compliance with international humanitarian law (61% vs 0.7%); Meaningful human control over force (60% vs 0.2%*); Responsible, accountable military AI (48% vs 0.1%*); International arms control of military AI (48% vs 0.3%) |
| Care robot | 242 | Human-centered AI serving humanity (62% vs 20%); Responsible and ethical AI (69% vs 30%); Preserve human autonomy (34% vs 7.3%); Right to human contact in care (26% vs 1.2%) |
| Industrial arm | 189 | Occupational safety under automation (36% vs 6.3%); Physical safety of people near machines (40% vs 11%); Technical standards (50% vs 30%); Promote innovation and competitiveness (54% vs 34%) |
| Companion robot | 183 | Honest, respectful social robots (37% vs 2.2%); Responsible and ethical AI (64% vs 32%); Human-centered AI serving humanity (52% vs 23%); Preserve human autonomy (33% vs 8.3%) |
| Humanoid | 176 | Human-centered AI serving humanity (43% vs 24%); Responsible and ethical AI (51% vs 33%); Honest, respectful social robots (16% vs 4.2%); Ethics built into machine behavior (20% vs 9.0%) |
| Surgical robot | 162 | Balance innovation and protection (61% vs 27%); Responsible and ethical AI (60% vs 33%); Evidence-based medical AI and robotics (30% vs 1.9%); Clinicians keep final judgment (27% vs 0.7%) |
| Service robot | 156 | Human-centered AI serving humanity (44% vs 24%); Physical safety of people near machines (28% vs 12%); Responsible and ethical AI (48% vs 34%); Promote innovation and competitiveness (47% vs 35%) |
| Cobot | 130 | Occupational safety under automation (48% vs 6.4%); Physical safety of people near machines (52% vs 11%); Augment, not replace, workers (35% vs 9.2%); Technical standards (53% vs 30%) |
| Maritime or rail | 113 | Promote innovation and competitiveness (73% vs 34%); National security (43% vs 10%); Military advantage from AI and robots (35% vs 7.1%); AI to improve public services (35% vs 8.3%) |
| Household robot | 101 | Responsible and ethical AI (55% vs 34%); Human-centered AI serving humanity (43% vs 24%); Ethics built into machine behavior (26% vs 9.1%); Privacy around robots, vehicles and drones (25% vs 10%) |
| Exoskeleton or prosthetic | 80 | Occupational safety under automation (36% vs 8.0%); Human-centered AI serving humanity (51% vs 24%); AI literacy and lifelong skills (45% vs 20%); Augment, not replace, workers (32% vs 10%) |
| Farm robot | 66 | Promote innovation and competitiveness (83% vs 34%); Promote robotics, drone and AV industries (73% vs 25%); AI for sustainable development (55% vs 8.1%); AI literacy and lifelong skills (64% vs 20%) |
| Delivery robot | 64 | Promote robotics, drone and AV industries (56% vs 26%); Operate within defined conditions (45% vs 17%); Priority for vulnerable road users (30% vs 2.6%); Mandatory insurance (36% vs 10%) |
| Warehouse robot | 60 | Promote innovation and competitiveness (72% vs 35%); AI literacy and lifelong skills (53% vs 20%); Promote robotics, drone and AV industries (58% vs 26%); National technological and data sovereignty (40% vs 9.5%) |
| Police or security robot | 54 | AI to improve public services (33% vs 9.2%); Respect for human rights (35% vs 16%); Occupational safety under automation (28% vs 8.6%); Promote innovation and competitiveness (54% vs 35%) |

Normative physical-AI sources of the main corpus; a source can name several kinds or sectors. Each group is compared with the other physical-AI sources; notable differences (BH q < 0.05 and at least 5 points or OR beyond 1.5/0.67). * fewer than 5 sources.

**Table B7b. Sectors with at least 30 sources**

| Sector | n | Most distinctive principles (share vs other physical-AI sources) |
|---|---|---|
| Transport | 841 | Authorization, licensing and registration (48% vs 8.8%); Testing permits and sandboxes (36% vs 4.9%); Capable regulators and enforcement (39% vs 8.8%); Technical standards (49% vs 19%) |
| Healthcare | 573 | Human-centered AI serving humanity (54% vs 14%); Responsible and ethical AI (63% vs 24%); Balance innovation and protection (54% vs 21%); AI literacy and lifelong skills (42% vs 13%) |
| Defense | 515 | Compliance with international humanitarian law (44% vs 0.7%); Meaningful human control over force (43% vs 0.2%*); International arms control of military AI (35% vs 0%); Responsible, accountable military AI (34% vs 0.1%*) |
| Public administration | 447 | Testing permits and sandboxes (44% vs 10%); Promote innovation and competitiveness (62% vs 29%); Capable regulators and enforcement (45% vs 15%); Promote robotics, drone and AV industries (49% vs 20%) |
| Manufacturing | 438 | Promote innovation and competitiveness (66% vs 28%); AI literacy and lifelong skills (48% vs 14%); Technical standards (58% vs 24%); Human-centered AI serving humanity (47% vs 19%) |
| Policing and security | 344 | Prevent misuse and malicious use (45% vs 9.0%); National security (35% vs 7.7%); Capable regulators and enforcement (44% vs 17%); Authorization, licensing and registration (44% vs 22%) |
| Research | 247 | Research integrity and professional ethics (26% vs 9.4%); Promote innovation and competitiveness (47% vs 34%); Open science and open source (16% vs 3.7%); Multi-stakeholder governance (34% vs 22%) |
| Elder and social care | 242 | Human-centered AI serving humanity (62% vs 20%); Responsible and ethical AI (70% vs 30%); Preserve human autonomy (32% vs 7.7%); Dignity and consent of care recipients (26% vs 1.8%) |
| Education | 234 | AI literacy and lifelong skills (66% vs 15%); Human-centered AI serving humanity (62% vs 21%); Responsible and ethical AI (70% vs 30%); Equitable access, no one left behind (42% vs 7.8%) |
| Logistics and warehousing | 214 | Promote robotics, drone and AV industries (67% vs 22%); Promote innovation and competitiveness (71% vs 32%); AI literacy and lifelong skills (46% vs 18%); Technical standards (56% vs 29%) |
| Home and consumer | 205 | Honest, respectful social robots (20% vs 3.7%); Privacy around robots, vehicles and drones (24% vs 9.7%); Responsible and ethical AI (46% vs 34%); Ethics built into machine behavior (20% vs 8.8%) |
| Agriculture | 181 | Promote robotics, drone and AV industries (70% vs 23%); AI literacy and lifelong skills (62% vs 17%); Promote innovation and competitiveness (76% vs 32%); AI for sustainable development (46% vs 6.0%) |
| Energy | 132 | Promote innovation and competitiveness (83% vs 33%); Promote robotics, drone and AV industries (71% vs 24%); AI literacy and lifelong skills (60% vs 18%); National technological and data sovereignty (48% vs 7.7%) |
| Finance | 93 | Balance innovation and protection (80% vs 28%); Protect privacy and personal data (71% vs 20%); Transparency about AI systems (69% vs 19%); Non-discrimination and bias prevention (65% vs 15%) |
| Construction and mining | 74 | Promote innovation and competitiveness (76% vs 34%); Promote robotics, drone and AV industries (65% vs 25%); Occupational safety under automation (43% vs 7.8%); AI literacy and lifelong skills (53% vs 20%) |
| Retail and hospitality | 46 | Promote robotics, drone and AV industries (52% vs 26%); AI literacy and lifelong skills (46% vs 21%); Open science and open source (24% vs 4.7%); Promote innovation and competitiveness (54% vs 36%) |

Normative physical-AI sources of the main corpus; a source can name several kinds or sectors. Each group is compared with the other physical-AI sources; notable differences (BH q < 0.05 and at least 5 points or OR beyond 1.5/0.67). * fewer than 5 sources.

## Time

**Table B8a. Sources by period**

| Period | Main set | Physical AI | Normative | Normative, physical AI |
|---|---|---|---|---|
| to 2016 | 134 | 119 | 109 | 95 |
| 2017 to 2019 | 542 | 389 | 408 | 281 |
| 2020 to 2022 | 1,033 | 603 | 743 | 384 |
| 2023 to 2024 | 1,320 | 603 | 1,039 | 392 |
| 2025 to 2026 | 2,322 | 1,024 | 1,717 | 536 |
| Undated | 1,414 | 390 | 1,263 | 330 |

Main set, n = 6,765; period from the year of issue.

**Table B8b. Principles rising fastest, normative physical-AI sources**

| Principle | Odds ratio per year (95% CI) | q | Share to 2016 | Share 2025 to 2026 |
|---|---|---|---|---|
| Prohibit unacceptable AI practices | 1.20 (1.07–1.34) | 0.013 | 0% | 3.9% |
| Public procurement conditions | 1.18 (1.06–1.30) | 0.015 | 1.1%* | 6.5% |
| Culturally grounded AI and ethics | 1.15 (1.05–1.24) | 0.013 | 0% | 7.8% |
| Prohibit unpredictable or anti-personnel weapons | 1.11 (1.04–1.19) | 0.026 | 5.3% | 3.4% |
| National security | 1.11 (1.05–1.17) | 0.004 | 7.4% | 16% |

Dated normative physical-AI sources (n = 1,658); logistic trend on year of issue from 2015, with controls for kind of voice (and physical-AI focus where both kinds of source are pooled). Only notable trends (BH q < 0.05 and odds ratio per year beyond the notability threshold of the analysis). Shares in the first and last period with at least 30 normative sources (n = 95 and 536). The fitted trend can differ in direction from the change between these two periods when a principle peaked in the periods between or when the first period holds sources older than 2015. * fewer than 5 sources.

**Table B8c. Principles falling fastest, normative physical-AI sources**

| Principle | Odds ratio per year (95% CI) | q | Share to 2016 | Share 2025 to 2026 |
|---|---|---|---|---|
| Moral consideration for robots | 0.83 (0.76–0.91) | 0.003 | 1.1%* | 1.5% |
| Automated vehicles safer than human drivers | 0.86 (0.80–0.92) | 0.003 | 15% | 4.3% |
| Just transition for displaced workers | 0.88 (0.83–0.94) | 0.004 | 3.2%* | 6.5% |
| Uniform national rules | 0.89 (0.82–0.95) | 0.009 | 8.4% | 2.4% |
| Mandatory insurance | 0.90 (0.85–0.95) | 0.003 | 19% | 7.6% |
| Privacy around robots, vehicles and drones | 0.91 (0.85–0.97) | 0.026 | 18% | 9.5% |
| Ethics built into machine behavior | 0.91 (0.86–0.96) | 0.009 | 5.3% | 8.8% |
| Dedicated law for autonomous machines | 0.91 (0.87–0.95) | 0.003 | 27% | 17% |

Dated normative physical-AI sources (n = 1,658); logistic trend on year of issue from 2015, with controls for kind of voice (and physical-AI focus where both kinds of source are pooled). Only notable trends (BH q < 0.05 and odds ratio per year beyond the notability threshold of the analysis). Shares in the first and last period with at least 30 normative sources (n = 95 and 536). The fitted trend can differ in direction from the change between these two periods when a principle peaked in the periods between or when the first period holds sources older than 2015. * fewer than 5 sources.

**Table B8d. Principles rising fastest, all normative sources**

| Principle | Odds ratio per year (95% CI) | q | Share to 2016 | Share 2025 to 2026 |
|---|---|---|---|---|
| No sexual abuse imagery or deepfakes | 1.29 (1.12–1.49) | 0.002 | 0% | 5.1% |
| Creators' rights and human authorship | 1.13 (1.04–1.23) | 0.014 | 0.9%* | 5.8% |
| Calibrated trust, no overreliance | 1.11 (1.06–1.17) | <0.001 | 5.5% | 13% |
| Prohibit unpredictable or anti-personnel weapons | 1.10 (1.02–1.18) | 0.038 | 4.6% | 1.1% |

Dated all normative sources (n = 3,984); logistic trend on year of issue from 2015, with controls for kind of voice (and physical-AI focus where both kinds of source are pooled). Only notable trends (BH q < 0.05 and odds ratio per year beyond the notability threshold of the analysis). Shares in the first and last period with at least 30 normative sources (n = 109 and 1,717). The fitted trend can differ in direction from the change between these two periods when a principle peaked in the periods between or when the first period holds sources older than 2015. * fewer than 5 sources.

**Table B8e. Principles falling fastest, all normative sources**

| Principle | Odds ratio per year (95% CI) | q | Share to 2016 | Share 2025 to 2026 |
|---|---|---|---|---|
| Moral consideration for robots | 0.83 (0.76–0.91) | <0.001 | 0.9%* | 0.6% |
| Automated vehicles safer than human drivers | 0.85 (0.79–0.92) | <0.001 | 13% | 1.5% |
| Right to contest and human review | 0.87 (0.83–0.92) | <0.001 | 9.2% | 6.5% |
| Authorized, proportionate biometric surveillance | 0.88 (0.82–0.94) | <0.001 | 12% | 2.3% |
| Automated mobility for public benefit | 0.88 (0.82–0.94) | 0.001 | 4.6% | 1.3% |
| Ethics built into machine behavior | 0.89 (0.84–0.94) | <0.001 | 4.6% | 3.7% |
| Privacy around robots, vehicles and drones | 0.89 (0.84–0.95) | 0.002 | 17% | 3.4% |
| Uniform national rules | 0.89 (0.85–0.94) | <0.001 | 11% | 2.4% |
| Curb concentrated tech power | 0.90 (0.85–0.94) | <0.001 | 0.9%* | 4.0% |
| Data governed for public benefit | 0.90 (0.86–0.94) | <0.001 | 5.5% | 14% |

Dated all normative sources (n = 3,984); logistic trend on year of issue from 2015, with controls for kind of voice (and physical-AI focus where both kinds of source are pooled). Only notable trends (BH q < 0.05 and odds ratio per year beyond the notability threshold of the analysis). Shares in the first and last period with at least 30 normative sources (n = 109 and 1,717). The fitted trend can differ in direction from the change between these two periods when a principle peaked in the periods between or when the first period holds sources older than 2015. * fewer than 5 sources.

## Diversity

**Table B9a. Diversity of principles by voice**

| Voice | n | Richness | Hill 1 | Hill 2 | Hill 1 at 50 sources (95% interval) | Mean principles |
|---|---|---|---|---|---|---|
| Government | 2,499 | 126 | 81 | 63 | 75 (66–83) | 13.5 |
| Regulator | 483 | 110 | 65 | 51 | 59 (54–65) | 10.0 |
| Intergovernmental | 727 | 126 | 81 | 64 | 77 (70–83) | 18.1 |
| Standards body | 29 | 81 | 57 | 45 | n < 50 | 15.2 |
| Industry | 136 | 106 | 62 | 45 | 59 (50–66) | 11.4 |
| Academia | 1,152 | 128 | 80 | 61 | 72 (66–79) | 11.6 |
| Think tank | 87 | 121 | 82 | 65 | 80 (75–85) | 21.5 |
| Professional body | 24 | 95 | 68 | 56 | n < 50 | 22.8 |
| Civil society | 117 | 121 | 83 | 67 | 81 (76–85) | 18.6 |
| Labor | 81 | 111 | 69 | 55 | 68 (64–71) | 19.0 |
| Faith | 43 | 93 | 61 | 47 | n < 50 | 15.7 |
| Indigenous | 19 | 65 | 46 | 36 | n < 50 | 15.4 |
| Multistakeholder | 40 | 111 | 81 | 68 | n < 50 | 28.7 |
| News media | 48 | 86 | 60 | 43 | n < 50 | 7.4 |
| Other | 44 | 106 | 71 | 55 | n < 50 | 12.1 |

Normative sources of the main corpus plus supplementary documents, voices with at least 15. Richness: principles stated by at least one source; Hill 1 and Hill 2: effective numbers of principles (exponential Shannon, inverse Simpson). Rarefied: expected Hill 1 in random draws of 50 sources. Mean principles: per normative source.

**Table B9b. How much of the variation in principles each factor accounts for (PERMANOVA)**

| Factor | Within | Sources | Groups | R² | p | Dispersion test p |
|---|---|---|---|---|---|---|
| Voice | All | 2,500 | 10 | 0.027 | 0.003 | <0.001 |
| World Bank region | All | 2,500 | 9 | 0.020 | 0.003 | <0.001 |
| Period | All | 2,500 | 5 | 0.007 | 0.003 | 0.639 |
| Physical or general AI | All | 2,500 | 2 | 0.022 | 0.003 | <0.001 |
| Voice | Physical or general AI | 1,937 | 6 | 0.051 | 0.003 | <0.001 |

Random subsample of normative sources (Jaccard distances; 300 permutations). R²: share of variation between groups. A small dispersion p means the groups also differ in spread, so R² mixes location and spread.

**Table B9c. Principles that depend on one voice**

| Voice removed | n | Share of sources | Principles losing over half their sources | Which (up to six) |
|---|---|---|---|---|
| Government | 2,499 | 45% | 28 | Prevent catastrophic AI risks; Prevent misuse and malicious use; Automated vehicles safer than human drivers; Priority for vulnerable road users; Human operator on board; Accessible automated vehicles; and 22 more |
| Regulator | 483 | 8.7% | 0 | – |
| Intergovernmental | 727 | 13% | 0 | – |
| Standards body | 29 | 0.5% | 0 | – |
| Industry | 136 | 2.5% | 0 | – |
| Academia | 1,152 | 21% | 7 | Ethics built into machine behavior; No legal personhood for AI; Moral consideration for robots; Honest, respectful social robots; Liability for autonomous machine harms; Right to human contact in care; and 1 more |
| Think tank | 87 | 1.6% | 0 | – |
| Professional body | 24 | 0.4% | 0 | – |
| Civil society | 117 | 2.1% | 0 | – |
| Labor | 81 | 1.5% | 1 | Collective bargaining over technology |
| Faith | 43 | 0.8% | 1 | Religious ministry stays human |
| Indigenous | 19 | 0.3% | 1 | Free, prior and informed consent |
| Multistakeholder | 40 | 0.7% | 0 | – |
| News media | 48 | 0.9% | 0 | – |
| Other | 44 | 0.8% | 0 | – |

Normative sources of the main corpus plus supplementary documents. For each voice: how many principles would lose more than half of the sources stating them if the voice were removed.

**Table B9d. Pairs of voices closest**

| Voice | n | Other voice | n  | Bray-Curtis distance |
|---|---|---|---|---|
| Intergovernmental | 727 | Think tank | 87 | 0.16 |
| Government | 2,499 | Intergovernmental | 727 | 0.18 |
| Government | 2,499 | Other | 44 | 0.22 |
| Think tank | 87 | Multistakeholder | 40 | 0.23 |
| Regulator | 483 | Industry | 136 | 0.23 |
| Academia | 1,152 | Other | 44 | 0.23 |

Distance between the voices' principle profiles (shares of normative sources stating each principle); 0 identical, 1 nothing in common. Voices with at least 15 normative sources.

**Table B9e. Pairs of voices farthest apart**

| Voice | n | Other voice | n  | Bray-Curtis distance |
|---|---|---|---|---|
| Multistakeholder | 40 | News media | 48 | 0.61 |
| Regulator | 483 | Faith | 43 | 0.59 |
| Labor | 81 | News media | 48 | 0.57 |
| Faith | 43 | News media | 48 | 0.57 |
| Civil society | 117 | News media | 48 | 0.54 |
| Industry | 136 | Faith | 43 | 0.52 |

Distance between the voices' principle profiles (shares of normative sources stating each principle); 0 identical, 1 nothing in common. Voices with at least 15 normative sources.

## Worldviews

**Table B10a. Types of normative profile**

| Type | n | Share | Most characteristic principles | Voices over-represented | Regions over-represented | Physical or general |
|---|---|---|---|---|---|---|
| T1: AI for sustainable development / Data governed for public benefit / Fair sharing of AI benefits | 1,295 | 28% | Global South voice and equity; AI for sustainable development; Data governed for public benefit; Fair sharing of AI benefits; Equitable access, no one left behind; Culturally grounded AI and ethics | Multistakeholder (1.5×); Intergovernmental (1.5×) | International (2.2×); Sub-Saharan Africa (1.9×) | General (1.4×) |
| T2: Prohibit unacceptable AI practices / Special protection for children / Disclose AI interaction and content | 854 | 19% | No sexual abuse imagery or deepfakes; Ban mass surveillance and emotion recognition; Prohibit unacceptable AI practices; Authorized, proportionate biometric surveillance; Special protection for children; Workers' rights under algorithmic management | Civil society (3.4×); Intergovernmental (1.6×) | European Union (body) (2.3×); Latin America & Caribbean (1.5×) | General (1.4×) |
| T3: Calibrated trust, no overreliance / Human makes the final decision / Honest information on automation limits | 794 | 17% | Calibrated trust, no overreliance; Human makes the final decision; Right to a human alternative; Honest information on automation limits; Safety of self-learning machines; Explainable AI decisions | Industry (2.9×); Standards body (2.3×) | Europe & Central Asia (1.5×); North America (1.2×) | General (1.3×) |
| T4: Drones must not endanger people / Automated vehicles safer than human drivers / Human can take back control | 505 | 11% | Human operator on board; Priority for vulnerable road users; Drones must not endanger people; Automated vehicles safer than human drivers; Accessible automated vehicles; Human can take back control | Regulator (2.3×); Industry (1.0×) | North America (1.7×); East Asia & Pacific (1.5×) | Physical or general AI (2.5×) |
| T5: No legal personhood for AI / Ethics built into machine behavior / Liability for autonomous machine harms | 501 | 11% | Moral consideration for robots; No legal personhood for AI; Honest, respectful social robots; Dignity and consent of care recipients; Ethics built into machine behavior; Right to human contact in care | Academia (4.0×); Other (1.7×) | South Asia (2.0×); Middle East, North Africa, Afghanistan & Pakistan (1.6×) | Physical or general AI (2.1×) |
| T6: Military advantage from AI and robots / Promote robotics, drone and AV industries / National security | 390 | 8.5% | Military advantage from AI and robots; Promote robotics, drone and AV industries; National security; Occupational safety under automation; National technological and data sovereignty; Automated mobility for public benefit | News media (3.2×); Standards body (2.9×) | North America (1.4×); East Asia & Pacific (1.3×) | Physical or general AI (1.7×) |
| T7: Prohibit unpredictable or anti-personnel weapons / Binding autonomous weapons treaty / Compliance with international humanitarian law | 229 | 5.0% | Prohibit unpredictable or anti-personnel weapons; Binding autonomous weapons treaty; Compliance with international humanitarian law; No machine decision to kill; Responsible, accountable military AI; Meaningful human control over force | Civil society (3.6×); Think tank (2.5×) | International (2.5×); Latin America & Caribbean (1.4×) | Physical or general AI (2.5×) |

Normative sources clustered on their principles (n = 4,568); the type name lists its three defining principles. Characteristic principles: highest lift (share in the type over share overall). Over-represented: the group's share in the type divided by the type's overall share (groups with at least 15 sources and 5 in the type).

**Table B10b. Choice of the number of types (kmeans)**

| Types (k) | Stability (ARI ± sd) | Silhouette | Smallest type | Largest type | Chosen |
|---|---|---|---|---|---|
| 4 | 0.97 ± 0.009 | 0.104 | 5.1% | 42% |  |
| 5 | 0.92 ± 0.117 | 0.095 | 5.1% | 34% |  |
| 6 | 0.86 ± 0.139 | 0.094 | 5.1% | 29% |  |
| 7 | 0.90 ± 0.119 | 0.098 | 5.0% | 28% | yes |
| 8 | 0.86 ± 0.121 | 0.080 | 5.0% | 18% |  |
| 9 | 0.82 ± 0.083 | 0.085 | 4.8% | 17% |  |
| 10 | 0.74 ± 0.097 | 0.085 | 4.7% | 15% |  |
| 11 | 0.68 ± 0.108 | 0.090 | 4.6% | 17% |  |
| 12 | 0.62 ± 0.101 | 0.093 | 4.2% | 14% |  |

Stability: mean adjusted Rand index between solutions on resampled sources. Silhouette on Jaccard distances. Other methods are in the result files.

**Table B10c. The fifteen strongest co-occurrences**

| Principle | Stated with | Sources stating both | Phi | Lift |
|---|---|---|---|---|
| Meaningful human control over force | Compliance with international humanitarian law | 197 | 0.79 | 17.2 |
| Compliance with international humanitarian law | Responsible, accountable military AI | 170 | 0.76 | 18.5 |
| Meaningful human control over force | Responsible, accountable military AI | 160 | 0.72 | 17.6 |
| Compliance with international humanitarian law | International arms control of military AI | 157 | 0.68 | 16.2 |
| Prohibit unpredictable or anti-personnel weapons | Compliance with international humanitarian law | 117 | 0.66 | 20.5 |
| Meaningful human control over force | International arms control of military AI | 149 | 0.65 | 15.5 |
| Meaningful human control over force | Prohibit unpredictable or anti-personnel weapons | 111 | 0.63 | 19.6 |
| Prohibit unpredictable or anti-personnel weapons | Binding autonomous weapons treaty | 74 | 0.63 | 28.8 |
| International arms control of military AI | Responsible, accountable military AI | 126 | 0.61 | 16.4 |
| Prohibit unpredictable or anti-personnel weapons | Responsible, accountable military AI | 95 | 0.60 | 21.0 |
| Transparency about AI systems | Non-discrimination and bias prevention | 1,116 | 0.59 | 2.4 |
| Meaningful human control over force | No machine decision to kill | 96 | 0.58 | 19.0 |
| Explainable AI decisions | Non-discrimination and bias prevention | 798 | 0.56 | 2.9 |
| Compliance with international humanitarian law | Binding autonomous weapons treaty | 94 | 0.56 | 18.1 |
| Worker data rights and monitoring limits | Workers' rights under algorithmic management | 46 | 0.54 | 34.9 |

Normative sources of the main corpus. Phi: correlation of the two 0/1 codes; lift: observed over expected joint share.

## Words and force

**Table B11a. Values best backed by mechanisms**

| Value | Sources | Prevalence | With any mechanism | Sources without the value | Adjusted odds ratio | q |
|---|---|---|---|---|---|---|
| Human operator on board | 86 | 1.6% | 97% | 57% | 15.59 | <0.001 |
| Fail-safe fallback to safe state | 261 | 4.9% | 96% | 56% | 12.33 | <0.001 |
| Priority for vulnerable road users | 70 | 1.3% | 96% | 57% | 8.46 | <0.001 |
| Right to contest and human review | 425 | 8.1% | 95% | 55% | 5.27 | <0.001 |
| Human can take back control | 232 | 4.4% | 95% | 56% | 8.10 | <0.001 |
| Collective bargaining over technology | 42 | 0.8% | 95% | 58% | 3.33 | 0.020 |
| Emergency stop | 279 | 5.3% | 95% | 56% | 6.03 | <0.001 |
| Operate within defined conditions | 399 | 7.6% | 94% | 55% | 12.23 | <0.001 |
| Safety of self-learning machines | 271 | 5.1% | 94% | 56% | 6.98 | <0.001 |
| Traceable and auditable operation | 874 | 17% | 94% | 51% | 6.49 | <0.001 |
| Ban mass surveillance and emotion recognition | 144 | 2.7% | 94% | 57% | 2.90 | 0.004 |
| Automated vehicles safer than human drivers | 187 | 3.5% | 93% | 57% | 7.39 | <0.001 |

Values stated by at least 40 normative sources of the main corpus. With any mechanism: share of the sources stating the value that also state at least one assurance or enforcement mechanism; compared with normative sources that do not state the value. Prevalence: share of the main set. Adjusted odds ratio: logistic model adjusted for the number of principles, standard errors clustered by organization; q across values.

**Table B11b. Values least backed by mechanisms**

| Value | Sources | Prevalence | With any mechanism | Sources without the value | Adjusted odds ratio | q |
|---|---|---|---|---|---|---|
| Moral consideration for robots | 62 | 1.2% | 24% | 58% | 0.22 | <0.001 |
| Binding autonomous weapons treaty | 111 | 2.1% | 37% | 58% | 0.19 | <0.001 |
| No machine decision to kill | 109 | 2.1% | 42% | 58% | 0.20 | <0.001 |
| Ban fully autonomous weapons | 80 | 1.5% | 51% | 58% | 0.32 | <0.001 |
| International arms control of military AI | 207 | 3.9% | 52% | 58% | 0.38 | <0.001 |
| Prohibit unpredictable or anti-personnel weapons | 122 | 2.3% | 52% | 58% | 0.35 | <0.001 |
| Compliance with international humanitarian law | 247 | 4.7% | 53% | 58% | 0.40 | <0.001 |
| Meaningful human control over force | 245 | 4.6% | 53% | 58% | 0.37 | <0.001 |
| Honest, respectful social robots | 147 | 2.8% | 55% | 58% | 0.47 | <0.001 |
| No legal personhood for AI | 166 | 3.1% | 59% | 58% | 0.62 | 0.011 |
| Responsible, accountable military AI | 196 | 3.7% | 60% | 58% | 0.42 | <0.001 |
| Technology for peace, not war | 53 | 1.0% | 60% | 58% | 0.30 | <0.001 |

Values stated by at least 40 normative sources of the main corpus. With any mechanism: share of the sources stating the value that also state at least one assurance or enforcement mechanism; compared with normative sources that do not state the value. Prevalence: share of the main set. Adjusted odds ratio: logistic model adjusted for the number of principles, standard errors clustered by organization; q across values.

**Table B11c. Hardness by voice**

| Voice | n | Any mechanism | Statements with a mode | Binding |
|---|---|---|---|---|
| Government | 2,499 | 56% | 14,641 | 20% |
| Regulator | 483 | 73% | 2,774 | 30% |
| Intergovernmental | 727 | 65% | 4,357 | 19% |
| Standards body | 29 | 93% | 169 | 5.9% |
| Industry | 136 | 72% | 632 | 2.4% |
| Academia | 1,152 | 47% | 6,009 | 0.6% |
| Think tank | 87 | 71% | 604 | 0% |
| Professional body | 24 | 75% | 213 | 2.3% |
| Civil society | 117 | 69% | 962 | 1.8% |
| Labor | 81 | 58% | 682 | 0.4% |
| Faith | 43 | 19% | 320 | 0% |
| Indigenous | 19 | 58% | 159 | 7.5% |
| Multistakeholder | 40 | 72% | 328 | 0.3% |
| News media | 48 | 42% | 87 | 0% |
| Other | 44 | 52% | 237 | 11% |

Normative sources of the main corpus plus supplementary documents. Any mechanism: share of sources stating at least one mechanism. Binding: share of the voice's principle statements phrased as binding obligations.

**Table B11d. Hardness by family**

| Family | Statements | Binding, all | Physical AI | General AI |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 3,160 | 3.6% | 0.6% | 5.5% |
| Safety of people and reliability of machines | 3,394 | 27% | 37% | 9.3% |
| Human control and oversight | 1,721 | 19% | 30% | 12% |
| Accountability, liability and redress | 1,512 | 21% | 20% | 22% |
| Transparency and explainability | 1,838 | 22% | 12% | 26% |
| Fairness, inclusion and non-discrimination | 1,727 | 8.3% | 5.2% | 9.2% |
| Privacy, data and surveillance | 2,036 | 21% | 34% | 16% |
| Work and economic justice | 1,171 | 6.6% | 3.9% | 8.3% |
| Care, education and protected groups | 847 | 21% | 4.4% | 31% |
| Peace, security and the use of force | 1,926 | 7.6% | 6.9% | 13% |
| Democracy, participation and who decides | 1,422 | 9.1% | 6.3% | 10% |
| Sovereignty, global justice and plural worldviews | 1,165 | 2.8% | 4.4% | 2.4% |
| Environment and sustainable development | 425 | 7.5% | 14% | 3.7% |
| Innovation, knowledge, skills and public goals | 3,000 | 4.0% | 4.2% | 3.8% |
| Regulatory approach and legal frameworks | 1,473 | 16% | 21% | 13% |
| Assurance and enforcement mechanisms | 3,262 | 35% | 48% | 16% |

Principle statements of the first reading in main-corpus sources, pooled over the family's principles. Binding: share phrased as binding obligations. * fewer than 5 sources.

**Table B11e. Who is asked to act**

| Duty-bearer | Share of statements |
|---|---|
| Governments or regulators | 39% |
| Developers or manufacturers | 24% |
| Deployers or operators | 20% |
| Everyone or society | 7.2% |
| Users | 2.3% |
| Not specified | 2.0% |
| Researchers | 2.0% |
| International community | 1.6% |
| Employers | 1.6% |

Principle statements of the first reading (n = 35,960), by the duty-bearer the statement names. The result files give no physical versus general split.

**Table B11f. Values each mechanism most often accompanies**

| Mechanism | Values most often stated with it (sources; lift) |
|---|---|
| Authorization, licensing and registration | Safe and robust AI (370; lift 1.4); Clear accountability for AI outcomes (362; lift 1.7); Promote innovation and competitiveness (341; lift 1.0) |
| Capable regulators and enforcement | Promote innovation and competitiveness (767; lift 1.2); Balance innovation and protection (753; lift 1.6); Protect privacy and personal data (724; lift 1.6) |
| Certification and conformity assessment | Safe and robust AI (463; lift 1.9); Promote innovation and competitiveness (400; lift 1.3); Cybersecurity of AI and machines (382; lift 2.4) |
| Impact assessment and audit | Safe and robust AI (1,023; lift 1.9); Transparency about AI systems (980; lift 2.2); Clear accountability for AI outcomes (956; lift 2.3) |
| Incident reporting and data recorders | Safe and robust AI (373; lift 1.8); Clear accountability for AI outcomes (368; lift 2.2); Traceable and auditable operation (337; lift 3.7) |
| Lifecycle testing and monitoring | Safe and robust AI (1,185; lift 2.1); Transparency about AI systems (866; lift 1.8); Balance innovation and protection (849; lift 1.5) |
| Mandatory insurance | Liability for autonomous machine harms (141; lift 10.2); Clear accountability for AI outcomes (136; lift 1.9); Safe and robust AI (112; lift 1.2) |
| Public procurement conditions | Safe and robust AI (238; lift 2.0); Responsible and ethical AI (235; lift 1.7); Protect privacy and personal data (229; lift 2.1) |
| Technical standards | Promote innovation and competitiveness (906; lift 1.4); Safe and robust AI (833; lift 1.7); Balance innovation and protection (792; lift 1.6) |
| Testing permits and sandboxes | Promote innovation and competitiveness (631; lift 1.7); Balance innovation and protection (497; lift 1.7); Safe and robust AI (454; lift 1.6) |

Normative sources of the main corpus stating both the mechanism and the value; lift: joint share over the product of the two shares.

## Tensions gaps

**Table B12a. Principles most often in tension**

| First | Second | Sources | Tensions | First prevails | Second prevails | Balanced | Left open |
|---|---|---|---|---|---|---|---|
| Safe and robust AI | Promote innovation and competitiveness | 331 | 332 | 3.3% | 4.5% | 83% | 8.7% |
| Respect for human rights | Promote innovation and competitiveness | 327 | 330 | 13% | – | 80% | 6.1% |
| Responsible and ethical AI | Promote innovation and competitiveness | 210 | 211 | 12% | 3.3% | 73% | 12% |
| Protect privacy and personal data | Data governed for public benefit | 134 | 137 | 9.5% | – | 74% | 15% |
| Protect privacy and personal data | Promote innovation and competitiveness | 120 | 120 | 14% | – | 72% | 11% |
| Safety and precaution before deployment | Promote innovation and competitiveness | 114 | 114 | 34% | 6.1% | 47% | 12% |
| Promote innovation and competitiveness | Balance innovation and protection | 102 | 102 | 6.9% | – | 84% | 6.9% |
| National technological and data sovereignty | International cooperation and harmonization | 101 | 101 | 11% | 5.9% | 73% | 9.9% |
| Compliance with international humanitarian law | Military advantage from AI and robots | 87 | 90 | 37% | – | 51% | 10% |
| Promote innovation and competitiveness | Risk-tiered regulation | 76 | 76 | 12% | 0% | 78% | 11% |
| Protect jobs against automation | Promote innovation and competitiveness | 72 | 74 | 16% | 12% | 43% | 28% |
| Just transition for displaced workers | Promote innovation and competitiveness | 62 | 62 | – | 15% | 66% | 13% |

Value conflicts named in main-corpus sources and classified afterwards; shares of the pair's tensions. Pairs with fewer than 5 sources are suppressed in the result file.

**Table B12b. Families most often in tension**

| First | Second | Sources | Tensions | First prevails | Second prevails | Balanced | Left open |
|---|---|---|---|---|---|---|---|
| Safety of people and reliability of machines | Innovation, knowledge, skills and public goals | 702 | 729 | 12% | 4.4% | 73% | 9.9% |
| Human dignity, ethics and the human-machine relationship | Innovation, knowledge, skills and public goals | 625 | 642 | 14% | 2.5% | 74% | 9.5% |
| Peace, security and the use of force | Peace, security and the use of force | 212 | 275 | 0% | 0% | 39% | 18% |
| Work and economic justice | Innovation, knowledge, skills and public goals | 250 | 269 | 15% | 11% | 52% | 22% |
| Innovation, knowledge, skills and public goals | Regulatory approach and legal frameworks | 192 | 195 | 11% | 11% | 67% | 11% |
| Privacy, data and surveillance | Privacy, data and surveillance | 178 | 183 | 0% | 0% | 73% | 13% |
| Privacy, data and surveillance | Innovation, knowledge, skills and public goals | 167 | 169 | 15% | – | 73% | 10% |
| Regulatory approach and legal frameworks | Regulatory approach and legal frameworks | 132 | 132 | 0% | 0% | 47% | 6.8% |
| Innovation, knowledge, skills and public goals | Innovation, knowledge, skills and public goals | 130 | 130 | 0% | 0% | 81% | 6.9% |
| Human control and oversight | Innovation, knowledge, skills and public goals | 114 | 115 | 42% | – | 50% | 7.0% |

Value conflicts named in main-corpus sources and classified afterwards; shares of the pair's tensions. Pairs with fewer than 5 sources are suppressed in the result file.

**Table B12c. Principles that most often prevail**

| Principle | Tensions | Settled | Wins | Losses | Win share |
|---|---|---|---|---|---|
| Minimize environmental footprint | 77 | 9 | 9 | 0 | 100% |
| Drones must not endanger people | 71 | 10 | 10 | 0 | 100% |
| Human makes the final decision | 64 | 30 | 29 | <5 | 97% |
| Right to human contact in care | 41 | 17 | 16 | <5 | 94% |
| Meaningful human control over force | 64 | 29 | 27 | <5 | 93% |
| Uniform national rules | 49 | 26 | 24 | <5 | 92% |
| Compliance with international humanitarian law | 121 | 45 | 41 | <5 | 91% |
| Redress and compensation for harm | 41 | 9 | 8 | <5 | 89% |

Principles involved in at least 30 classified tensions; win share: share of settled tensions in which it prevails.

**Table B12d. Principles that most often yield**

| Principle | Tensions | Settled | Wins | Losses | Win share |
|---|---|---|---|---|---|
| Preserve state and local authority | 66 | 32 | 0 | 32 | 0% |
| Authorized, proportionate biometric surveillance | 43 | 6 | 0 | 6 | 0% |
| AI to improve public services | 253 | 78 | <5 | 76 | 2.6% |
| Military advantage from AI and robots | 269 | 113 | 14 | 99 | 12% |
| Well-being before profit and efficiency | 55 | 30 | <5 | 26 | 13% |
| Moral consideration for robots | 64 | 27 | <5 | 23 | 15% |
| Balance innovation and protection | 118 | 12 | <5 | 10 | 17% |
| Data governed for public benefit | 182 | 23 | <5 | 19 | 17% |

Principles involved in at least 30 classified tensions; win share: share of settled tensions in which it prevails.

**Table B12e. Kinds of governance gap named**

| Gap type | All (n = 3,051) | General AI (n = 1,756) | Physical AI (n = 1,295) |
|---|---|---|---|
| Law or regulation missing or unclear | 56% | 55% | 56% |
| Evidence or research on impacts | 19% | 18% | 21% |
| Skills funding or infrastructure | 17% | 23% | 9.3% |
| Standards or test methods | 16% | 14% | 19% |
| Liability or accountability | 15% | 9.8% | 23% |
| Enforcement or institutional capacity | 14% | 18% | 7.6% |
| Other | 12% | 14% | 11% |
| International coordination | 11% | 7.8% | 16% |
| Participation or representation | 4.9% | 5.6% | 3.9% |
| Technical capability | 0.2% | <5 | <5 |

Share of main-corpus sources naming at least one governance gap that name a gap of this kind (sources: All 3,051, General AI 1,756, Physical AI 1,295; groups under 15 sources not shown). <5: fewer than 5 sources, suppressed in the result file.

**Table B12f. Principles with the most gaps**

| Principle | Sources naming a gap | Sources expressing it | Gaps per 100 |
|---|---|---|---|
| Binding autonomous weapons treaty | 83 | 102 | 81.4 |
| Binding autonomous weapons treaty | 84 | 111 | 75.7 |
| Clear liability for AI harms | 107 | 214 | 50.0 |
| Clear liability for AI harms | 207 | 428 | 48.4 |
| Liability for autonomous machine harms | 139 | 292 | 47.6 |
| Liability for autonomous machine harms | 144 | 312 | 46.2 |
| Dedicated law for autonomous machines | 191 | 415 | 46.0 |
| Dedicated law for autonomous machines | 200 | 436 | 45.9 |
| Evidence-based medical AI and robotics | 37 | 83 | 44.6 |
| Adapt law to new technology | 456 | 1,160 | 39.3 |
| Responsible, accountable military AI | 69 | 177 | 39.0 |
| Responsible, accountable military AI | 76 | 196 | 38.8 |
| Creators' rights and human authorship | 86 | 234 | 36.8 |
| International arms control of military AI | 76 | 207 | 36.7 |
| International arms control of military AI | 65 | 178 | 36.5 |

Main-corpus sources naming a gap that concerns the principle, per 100 sources expressing it. From the top-20 file.

## Context

**Table B13a. Normative foundations**

| Category | All | Physical AI | General AI | Difference | Notable |
|---|---|---|---|---|---|
| Safety and risk management | 45% | 63% | 34% | +29 | yes |
| Economic growth and innovation | 34% | 26% | 39% | −13 | yes |
| Human rights | 29% | 21% | 34% | −13 | yes |
| Democracy and rule of law | 22% | 15% | 26% | −10 | yes |
| National security and sovereignty | 13% | 14% | 12% | +1.5 |  |
| Social harmony and collective good | 11% | 6.7% | 13% | −6.4 | yes |
| Philosophical ethics | 8.8% | 17% | 3.8% | +13 | yes |
| Professional or research ethics | 8.3% | 9.4% | 7.6% | +1.8 |  |
| Consumer and product law | 8.1% | 11% | 6.6% | +3.9 |  |
| Sustainability and environment | 7.5% | 6.4% | 8.1% | −1.7 |  |
| International humanitarian law | 4.7% | 12% | 0.3% | +11 | yes |
| Labor rights and decent work | 4.4% | 4.8% | 4.2% | +0.6 |  |

Share of normative main-corpus sources (n = 5,279; physical AI 2,018, general AI 3,261) naming the category; a source can name several. Notable: BH q < 0.05 and at least 5 points or OR beyond 1.5/0.67. * fewer than 5 sources.

**Table B13b. Harms addressed**

| Category | All | Physical AI | General AI | Difference | Notable |
|---|---|---|---|---|---|
| Accountability gaps | 49% | 57% | 43% | +14 | yes |
| Privacy and surveillance | 42% | 33% | 48% | −16 | yes |
| Security and misuse | 39% | 38% | 39% | −0.8 |  |
| Physical injury or death | 35% | 70% | 13% | +57 | yes |
| Discrimination and bias | 34% | 21% | 41% | −20 | yes |
| Deception and manipulation | 24% | 15% | 29% | −15 | yes |
| Loss of human control | 22% | 37% | 13% | +24 | yes |
| Job loss and work quality | 19% | 18% | 19% | −0.8 |  |
| Inequality and concentration of power | 14% | 10% | 17% | −6.5 | yes |
| Erosion of dignity or human relationships | 9.7% | 15% | 6.2% | +9.1 | yes |
| Psychological and emotional harm | 9.6% | 14% | 6.7% | +7.5 | yes |
| Armed conflict and use of force | 8.2% | 18% | 2.1% | +16 | yes |

Share of normative main-corpus sources (n = 5,279; physical AI 2,018, general AI 3,261) naming the category; a source can name several. Notable: BH q < 0.05 and at least 5 points or OR beyond 1.5/0.67. * fewer than 5 sources.

**Table B13c. Protected groups**

| Category | All | Physical AI | General AI | Difference | Notable |
|---|---|---|---|---|---|
| General public | 72% | 69% | 75% | −6.2 | yes |
| Users and consumers | 40% | 39% | 41% | −1.8 |  |
| Workers | 25% | 28% | 23% | +5.0 |  |
| Businesses and innovators | 23% | 18% | 25% | −7.3 | yes |
| Marginalized communities | 16% | 8.8% | 20% | −12 | yes |
| Children | 14% | 10% | 16% | −5.9 | yes |
| Patients and care recipients | 13% | 19% | 9.6% | +9.3 | yes |
| Persons with disabilities | 11% | 12% | 10% | +2.0 |  |
| Women and gender minorities | 9.8% | 6.6% | 12% | −5.1 | yes |
| Older persons | 9.2% | 15% | 5.8% | +8.8 | yes |
| Bystanders and road users | 9.2% | 24% | 0.3% | +23 | yes |
| Low and middle income countries | 5.7% | 4.6% | 6.5% | −1.9 |  |

Share of normative main-corpus sources (n = 5,279; physical AI 2,018, general AI 3,261) naming the category; a source can name several. Notable: BH q < 0.05 and at least 5 points or OR beyond 1.5/0.67. * fewer than 5 sources.

**Table B13d. Participation**

| Category | All | Physical AI | General AI | Difference | Notable |
|---|---|---|---|---|---|
| Governments | 63% | 58% | 66% | −8.5 | yes |
| Industry | 45% | 38% | 49% | −11 | yes |
| Academia | 40% | 39% | 41% | −2.6 |  |
| Technical experts | 31% | 37% | 28% | +9.1 | yes |
| Affected communities and public | 20% | 16% | 22% | −6.6 | yes |
| Civil society | 20% | 13% | 24% | −10 | yes |
| International bodies | 18% | 19% | 18% | +0.9 |  |
| Workers and unions | 6.4% | 6.6% | 6.3% | +0.3 |  |
| Indigenous peoples | 1.0% | 0.5% | 1.3% | −0.8 |  |
| Faith communities | 0.2% | 0.4% | 0.1%* | +0.3 |  |

Share of normative main-corpus sources (n = 5,279; physical AI 2,018, general AI 3,261) naming the category; a source can name several. Notable: BH q < 0.05 and at least 5 points or OR beyond 1.5/0.67. * fewer than 5 sources.

**Table B13e. Robot framing**

| Category | All | Physical AI | General AI | Difference | Notable |
|---|---|---|---|---|---|
| Tool or product | 26% | 68% | 0% | +68 | yes |
| Infrastructure | 8.6% | 22% | 0% | +22 | yes |
| Economic engine | 8.3% | 22% | 0% | +22 | yes |
| Weapon or threat | 7.7% | 20% | 0% | +20 | yes |
| Autonomous agent | 6.3% | 17% | 0% | +17 | yes |
| Coworker or collaborator | 3.9% | 10% | 0% | +10 | yes |
| Companion or carer | 3.3% | 8.6% | 0% | +8.6 | yes |

Share of normative main-corpus sources (n = 5,279; physical AI 2,018, general AI 3,261) naming the category; a source can name several. Notable: BH q < 0.05 and at least 5 points or OR beyond 1.5/0.67. * fewer than 5 sources.

**Table B13f. Stance**

| Category | All | Physical AI | General AI | Difference | Notable |
|---|---|---|---|---|---|
| Balanced | 30% | 27% | 33% | −5.5 | yes |
| Promotional | 30% | 25% | 33% | −7.5 | yes |
| Precautionary | 29% | 38% | 23% | +15 | yes |
| Descriptive | 7.4% | 4.1% | 9.5% | −5.5 | yes |
| Critical of governance | 2.2% | 3.0% | 1.7% | +1.3 |  |
| Prohibitive | 0.9% | 2.2% | 0.1%* | +2.1 |  |

Share of normative main-corpus sources (n = 5,279; physical AI 2,018, general AI 3,261) naming the category; a source can name several. Notable: BH q < 0.05 and at least 5 points or OR beyond 1.5/0.67. * fewer than 5 sources.

**Table B13g. The most distinctive category of each field, by voice**

| Voice | n | Normative foundations | Harms addressed | Protected groups | Participation | Robot framing | Stance |
|---|---|---|---|---|---|---|---|
| Government | 2,499 | Economic growth and innovation (+18) | Security and misuse (+6.8) | Businesses and innovators (+11) | Governments (+15) | – | Promotional (+24) |
| Regulator | 483 | Safety and risk management (+15) | Property damage (+6.7) | Users and consumers (+13) | – | – | Precautionary (+28) |
| Intergovernmental | 727 | Human rights (+24) | Discrimination and bias (+7.7) | Businesses and innovators (+15) | Governments (+26) | – | – |
| Standards body | 29 | Safety and risk management (+46) | Security and misuse (+24) | Users and consumers (+30) | Technical experts (+56) | Coworker or collaborator (+17) | – |
| Industry | 136 | Safety and risk management (+19) | Discrimination and bias (+25) | Users and consumers (+14) | – | – | Promotional (+12) |
| Academia | 1,152 | Philosophical ethics (+30) | Accountability gaps (+23) | Patients and care recipients (+15) | Academia (+10) | Tool or product (+32) | Balanced (+15) |
| Think tank | 87 | Human rights (+23) | Accountability gaps (+26) | Marginalized communities (+28) | Governments (+31) | Weapon or threat (+16) | Balanced (+18) |
| Professional body | 24 | Professional or research ethics (+63) | Accountability gaps (+29) | Patients and care recipients (+41) | Technical experts (+32) | – | – |
| Civil society | 117 | Human rights (+40) | Discrimination and bias (+37) | Marginalized communities (+40) | Civil society (+55) | Weapon or threat (+20) | Precautionary (+26) |
| Labor | 81 | Labor rights and decent work (+94) | Job loss and work quality (+77) | Workers (+75) | Workers and unions (+93) | Infrastructure (+14) | Precautionary (+47) |
| Faith | 43 | Religious or spiritual tradition (+90) | Erosion of dignity or human relationships (+66) | Marginalized communities (+41) | Faith communities (+77) | Weapon or threat (+20) | Prohibitive (+15) |
| Indigenous | 19 | Indigenous or communitarian worldview (+88) | Inequality and concentration of power (+58) | Indigenous peoples (+92) | Indigenous peoples (+94) | – | Critical of governance (+34) |
| Multistakeholder | 40 | Human rights (+22) | Privacy and surveillance (+32) | Workers (+46) | Industry (+49) | Coworker or collaborator (+14) | Balanced (+18) |
| News media | 48 | – | – | – | – | Economic engine (+11) | Promotional (+26) |
| Other | 44 | Social harmony and collective good (+19) | Job loss and work quality (+19) | – | Indigenous peoples (+5.5) | Autonomous agent (+12) | – |

Normative sources by voice, against all other voices; the category with the largest notable positive difference (points). –: no notable positive difference.

## Instruments

**Table B14a. The twenty instruments most cited by physical-AI sources**

| Instrument | Type | Physical AI | General AI | Difference |
|---|---|---|---|---|
| GDPR | Binding law | 6.4% | 11% | −4.2 |
| Convention on Certain Conventional Weapons (CCW) | Treaty or convention | 5.9% | 0.2% | +5.7 |
| International humanitarian law (general) | Treaty or convention | 4.4% | 0.2% | +4.3 |
| EU AI Act | Binding law | 4.3% | 16% | −11 |
| European Parliament resolution on civil law rules on robotics | Soft-law principles | 3.5% | 0.4% | +3.1 |
| EU drone and aviation safety regulations | Binding law | 3.2% | 0.2% | +3.0 |
| EU Ethics Guidelines for Trustworthy AI (HLEG) | Soft-law principles | 3.0% | 2.6% | +0.4 |
| Asimov's laws of robotics | Religious or ethical text | 2.9% | 0.4% | +2.5 |
| EU Machinery Directive / Regulation | Binding law | 2.8% | 0.7% | +2.0 |
| Geneva Conventions and Additional Protocols | Treaty or convention | 2.8% | <5 | +2.8 |
| EU Charter of Fundamental Rights | Human-rights instrument | 2.7% | 3.1% | −0.4 |
| EU Product Liability Directive | Binding law | 2.4% | 1.0% | +1.4 |
| UNECE vehicle regulations (WP.29, incl. R155-R157) | Binding law | 2.2% | <5 | +2.1 |
| SAE J3016 levels of driving automation | Technical standard | 2.0% | <5 | +1.9 |
| ISO 10218 | Technical standard | 2.0% | 0% | +2.0 |
| National road traffic laws | Binding law | 2.0% | 0.2% | +1.8 |
| Other national data protection and privacy laws | Binding law | 1.8% | 6.7% | −4.9 |
| IEEE Ethically Aligned Design and 7000 series | Soft-law principles | 1.8% | 0.9% | +0.9 |
| UN General Assembly resolutions on AI and autonomous weapons | Soft-law principles | 1.8% | 0.8% | +1.0 |
| EU medical devices law | Binding law | 1.6% | 1.1% | +0.5 |

Main-corpus sources (physical AI n = 3,128, general AI n = 3,637) citing the instrument, matched against a dictionary of instruments. <5: fewer than 5 sources, suppressed in the result file. * fewer than 5 sources.

**Table B14b. Kinds of instrument cited, by voice**

| Voice | n | Any governance instrument | Binding law | Soft-law principles | National strategy | Human-rights instrument | Treaty or convention | Technical standard | Religious or ethical text |
|---|---|---|---|---|---|---|---|---|---|
| Government | 2,694 | 48% | 26% | 16% | 11% | 5.8% | 8.3% | 5.7% | 0.3% |
| Regulator | 535 | 47% | 41% | 7.7% | 2.4% | 3.2% | 5.0% | 4.9% | 0% |
| Intergovernmental | 771 | 87% | 59% | 31% | 18% | 23% | 17% | 6.1% | <5 |
| Standards body | 32 | 72% | 34% | 19% | <5 | 0% | <5 | 59% | 0% |
| Industry | 169 | 64% | 28% | 13% | 34% | <5 | <5 | 18% | 0% |
| Academia | 2,302 | 30% | 16% | 13% | 3.0% | 4.4% | 4.2% | 5.3% | 5.5% |
| Think tank | 87 | 87% | 52% | 44% | 25% | 14% | 24% | 11% | 0% |
| Professional body | 24 | 62% | 46% | <5 | <5 | <5 | <5 | 21% | <5 |
| Civil society | 117 | 79% | 44% | 32% | 10% | 29% | 29% | 4.3% | 0% |
| Labor | 81 | 58% | 37% | 14% | 2.5%* | 30% | 6.2% | 2.5%* | 0% |
| Faith | 44 | 64% | 6.8%* | 4.5%* | 4.5%* | 6.8%* | 20% | 0% | 45% |
| Indigenous | 20 | 70% | 25% | 30% | 10%* | 50% | 10%* | 10%* | 0% |
| Multistakeholder | 41 | 88% | 49% | 49% | 37% | 37% | <5 | 12% | <5 |
| News media | 54 | 30% | 11% | <5 | 9.3% | 0% | 0% | <5 | <5 |
| Other | 46 | 54% | 24% | 22% | 11% | <5 | <5 | <5 | <5 |

Main-corpus sources plus supplementary documents; share of the voice's sources citing at least one instrument of the kind. <5: fewer than 5 sources, suppressed in the result file. * fewer than 5 sources.

## Robustness

**Table B15a. Prevalence in alternative analysis sets**

| Set | Sources | Rank correlation with default | Principles moving over 15 ranks |
|---|---|---|---|
| Main (default) | 5,279 | – | – |
| Main all | 6,384 | 0.997 | 0 |
| Both sets | 4,601 | 0.999 | 0 |
| Governance | 1,740 | 0.975 | 8 |
| Full documents | 4,620 | 0.997 | 0 |
| English | 3,928 | 0.996 | 1 |
| Other languages | 1,351 | 0.980 | 6 |
| Untruncated texts | 4,729 | 0.997 | 0 |
| Organization level | 3,108 | 0.994 | 1 |
| Hosts capped at 20 | 4,795 | 0.998 | 0 |
| Physical (default) | 2,018 | – | – |
| Physical3 | 1,822 | 0.990 | 1 |

Spearman correlation of principle prevalence in each set with the default main set (physical sets: with the default physical set).

**Table B15b. Principles whose rank moves most**

| Set | Principle | Rank change |
|---|---|---|
| Other languages | Ban mass surveillance and emotion recognition | −26 |
| Governance | Ethics built into machine behavior | +23 |
| Other languages | Calibrated trust, no overreliance | +20 |
| Physical3 | Respect for human dignity | +20 |
| Other languages | Public trust in AI | +18 |
| Other languages | Prohibit unacceptable AI practices | −18 |
| Governance | Drones must not endanger people | −17 |
| English | Prohibit unacceptable AI practices | +17 |
| Governance | Liability for autonomous machine harms | +17 |
| Organization level | Uniform national rules | +17 |

Change in prevalence rank against the default set; positive: higher (more common) in the alternative set.

**Table B15c. The physical-versus-general contrast under alternative definitions**

| Check | Value |
|---|---|
| Principles differing between physical and general AI (q < 0.05) | 109 |
| of which same sign and q < 0.05 with physical by all three readers | 104 |
| Sign changes with physical by all three readers (all principles) | 5 |
| Correlation of log odds ratios with physical by all three readers | 0.991 |
| of which same sign and q < 0.05 with organization level | 100 |
| Sign changes with organization level (all principles) | 9 |
| Correlation of log odds ratios with organization level | 0.996 |

Log odds ratios of each principle, physical against general AI sources, 128 principles.

**Table B15d. Open and closed layers: principles that differ most**

| Principle | Open | Closed | Closed minus open | Kappa |
|---|---|---|---|---|
| Promote innovation and competitiveness | 15% | 39% | +24 | 0.40 |
| Balance innovation and protection | 8.6% | 30% | +22 | 0.31 |
| Multi-stakeholder governance | 7.2% | 23% | +16 | 0.33 |
| Responsible and ethical AI | 20% | 35% | +15 | 0.56 |
| AI to improve public services | 5.0% | 19% | +14 | 0.31 |
| International cooperation and harmonization | 8.4% | 22% | +14 | 0.40 |
| AI literacy and lifelong skills | 13% | 27% | +13 | 0.51 |
| Clear accountability for AI outcomes | 11% | 23% | +12 | 0.48 |
| Technical standards | 6.8% | 19% | +12 | 0.38 |
| Lifecycle testing and monitoring | 10% | 22% | +12 | 0.46 |

Sources coded in both layers (n = 6,765). Across all 128 principles the shares correlate at Pearson r = 0.908 (Spearman 0.930); median kappa 0.55. * fewer than 5 sources.

**Table B15e. Concentration of sources**

| Measure | Value |
|---|---|
| Organizations in the main set | 3,108 |
| Share of the largest organization | 3.5% |
| Share of the 5 largest | 8.3% |
| Share of the 10 largest | 11% |
| Share of the 15 largest | 12% |

Main set, organization as in the robustness analysis (the first issuer named; the web host when none is named); organizations are not named.

## Voice blocks

**Table B16a. The most stated principles of each thin-voice block**

| Block | n | Most stated principles: sources (establishment share) |
|---|---|---|
| Labor | 81 | Worker consultation on workplace AI: 64 of 81 (3.0%); Collective bargaining over technology: 49 of 81 (0.8%); Worker data rights and monitoring limits: 44 of 81 (1.5%); Just transition for displaced workers: 43 of 81 (7.8%); Protect jobs against automation: 43 of 81 (1.2%); Protect privacy and personal data: 42 of 81 (35%); AI literacy and lifelong skills: 42 of 81 (33%); Human-centered AI serving humanity: 39 of 81 (28%) |
| Faith | 43 | Respect for human dignity: 33 of 43 (9.2%); Responsible and ethical AI: 32 of 43 (44%); Human-centered AI serving humanity: 29 of 43 (28%); AI use faithful to religious teaching: 29 of 43 (0.6%); Balance innovation and protection: 21 of 43 (38%); Non-discrimination and bias prevention: 19 of 43 (27%); Respect for human rights: 18 of 43 (23%); Fair sharing of AI benefits: 18 of 43 (13%) |
| Indigenous organizations | 19 | Indigenous data sovereignty: 17 of 19 (0.6%); Free, prior and informed consent: 16 of 19 (0.1%); Indigenous participation and treaty partnership: 16 of 19 (0.7%); Non-discrimination and bias prevention: 11 of 19 (27%); Fair sharing of AI benefits: 11 of 19 (13%); Participatory co-design with affected people: 11 of 19 (6.1%); Culturally grounded AI and ethics: 11 of 19 (6.5%); Respect for human rights: 9 of 19 (23%) |
| Global South civil society | 28 | Respect for human rights: 24 of 28 (23%); Clear accountability for AI outcomes: 22 of 28 (29%); Impact assessment and audit: 21 of 28 (26%); Transparency about AI systems: 20 of 28 (31%); Capable regulators and enforcement: 18 of 28 (23%); Non-discrimination and bias prevention: 17 of 28 (27%); Protect privacy and personal data: 17 of 28 (35%); Public participation and deliberation: 17 of 28 (12%) |
| Global South regional bodies† | 12 | International cooperation and harmonization: 10 of 12 (28%); Responsible and ethical AI: 9 of 12 (44%); Safe and robust AI: 9 of 12 (39%); Balance innovation and protection: 9 of 12 (38%); Respect for human rights: 8 of 12 (23%); Transparency about AI systems: 8 of 12 (31%); Non-discrimination and bias prevention: 8 of 12 (27%); Equitable access, no one left behind: 8 of 12 (19%) |
| Advocacy: humanitarian and peace† | 13 | Meaningful human control over force: 13 of 13 (4.5%); Compliance with international humanitarian law: 13 of 13 (4.5%); No machine decision to kill: 12 of 13 (1.9%); Respect for human dignity: 11 of 13 (9.2%); Binding autonomous weapons treaty: 10 of 13 (2.0%); Human makes the final decision: 9 of 13 (13%); Respect for human rights: 8 of 13 (23%); Prohibit unpredictable or anti-personnel weapons: 8 of 13 (2.2%) |
| Advocacy: patients and health professions† | 10 | Responsible and ethical AI: 10 of 10 (44%); Safe and robust AI: 10 of 10 (39%); Protect privacy and personal data: 10 of 10 (35%); AI literacy and lifelong skills: 10 of 10 (33%); Lifecycle testing and monitoring: 10 of 10 (29%); Human-centered AI serving humanity: 9 of 10 (28%); Human makes the final decision: 9 of 10 (13%); Clinicians keep final judgment: 9 of 10 (1.8%) |
| Advocacy: disability† | 9 | Accessibility for disabled people: 9 of 9 (5.6%); Participatory co-design with affected people: 8 of 9 (6.1%); Non-discrimination and bias prevention: 7 of 9 (27%); Equitable access, no one left behind: 6 of 9 (19%); Accessible automated vehicles: 5 of 9 (1.1%); Respect for human rights: 4* of 9 (23%); Redress and compensation for harm: 4* of 9 (13%); Protect privacy and personal data: 4* of 9 (35%) |
| Advocacy: professional and practitioner bodies† | 8 | Safe and robust AI: 6 of 8 (39%); Responsible and ethical AI: 5 of 8 (44%); Clear accountability for AI outcomes: 5 of 8 (29%); Human-centered AI serving humanity: 4* of 8 (28%); Safety and precaution before deployment: 4* of 8 (7.8%); Responsibility stays with humans: 4* of 8 (12%); Non-discrimination and bias prevention: 4* of 8 (27%); Protect privacy and personal data: 4* of 8 (35%) |
| Advocacy: consumers† | 8 | Transparency about AI systems: 7 of 8 (31%); Adapt law to new technology: 6 of 8 (22%); Lifecycle testing and monitoring: 6 of 8 (29%); Impact assessment and audit: 6 of 8 (26%); Cybersecurity of AI and machines: 5 of 8 (25%); Clear accountability for AI outcomes: 5 of 8 (29%); Honest information on automation limits: 5 of 8 (12%); Protect privacy and personal data: 5 of 8 (35%) |
| Advocacy: road and public-space safety† | 7 | Priority for vulnerable road users: 7 of 7 (1.3%); Automated vehicles safer than human drivers: 6 of 7 (3.6%); Safe and robust AI: 5 of 7 (39%); Safety and precaution before deployment: 5 of 7 (7.8%); Lifecycle testing and monitoring: 5 of 7 (29%); Incident reporting and data recorders: 5 of 7 (10%); Capable regulators and enforcement: 5 of 7 (23%); Dedicated law for autonomous machines: 4* of 7 (8.4%) |
| Advocacy: children† | 6 | Protect privacy and personal data: 6 of 6 (35%); Special protection for children: 6 of 6 (6.8%); Preserve human autonomy: 5 of 6 (12%); Well-being before profit and efficiency: 4* of 6 (2.8%); Honest, respectful social robots: 4* of 6 (2.7%); Safe and robust AI: 4* of 6 (39%); Prevent misuse and malicious use: 4* of 6 (15%); Safety and precaution before deployment: 4* of 6 (7.8%) |
| Advocacy: older persons† | 5 | Preserve human autonomy: 5 of 5 (12%); Non-discrimination and bias prevention: 5 of 5 (27%); Respect for human dignity: 4* of 5 (9.2%); Respect for human rights: 4* of 5 (23%); Human-centered AI serving humanity: 4* of 5 (28%); Equitable access, no one left behind: 4* of 5 (19%); Right to human contact in care: 4* of 5 (2.2%); Dignity and consent of care recipients: 4* of 5 (2.1%) |

Normative sources, main corpus plus supplementary documents; blocks drawn mainly from the purposive supplement, so shares describe the documents collected. Establishment: governments, regulators, intergovernmental bodies, standards bodies, industry and academia in the main corpus (n = 5,016). † fewer than 15 normative sources: read as examples. * fewer than 5 sources.

**Table B16b. Principles carried by thin voices**

| Principle | Thin voices | Establishment | Ratio | Sources stating it | From thin voices |
|---|---|---|---|---|---|
| Collective bargaining over technology | 16% | 0.8% | 12.0 | 93 | 55% |
| Free, prior and informed consent | 6.4% | 0.1% | 10.8 | 29 | 72% |
| Protect jobs against automation | 16% | 1.2% | 9.3 | 115 | 44% |
| Labor standards across AI value chain | 5.5% | 0.2% | 9.1 | 27 | 67% |
| AI use faithful to religious teaching | 8.8% | 0.6% | 8.8 | 58 | 50% |
| Workers share automation gains | 10% | 0.9% | 7.8 | 78 | 42% |
| Well-being before profit and efficiency | 25% | 2.8% | 7.7 | 231 | 36% |
| Worker data rights and monitoring limits | 15% | 1.5% | 7.5 | 126 | 38% |
| Workers' rights under algorithmic management | 14% | 1.6% | 6.8 | 131 | 35% |
| Worker consultation on workplace AI | 23% | 3.0% | 6.8 | 234 | 33% |
| Indigenous data sovereignty | 6.1% | 0.6% | 6.2 | 50 | 40% |
| Indigenous participation and treaty partnership | 6.7% | 0.7% | 6.0 | 60 | 37% |
| No machine decision to kill | 11% | 1.9% | 4.8 | 139 | 26% |
| Participatory co-design with affected people | 30% | 6.1% | 4.7 | 428 | 23% |
| Technology for peace, not war | 6.4% | 1.0% | 4.5 | 75 | 28% |
| Ban fully autonomous weapons | 7.9% | 1.4% | 4.4 | 102 | 25% |
| Religious ministry stays human | 1.8% | <0.1% | 4.3 | 8 | 75% |
| Occupational safety under automation | 19% | 4.5% | 3.8 | 295 | 21% |
| No armed police or civilian robots | 3.3% | 0.5% | 3.7 | 40 | 28% |
| Respect for human dignity | 33% | 9.2% | 3.4 | 589 | 18% |
| Binding law over self-regulation | 35% | 10% | 3.3 | 649 | 18% |
| Binding autonomous weapons treaty | 7.6% | 2.0% | 3.2 | 132 | 19% |
| Right to human contact in care | 7.6% | 2.2% | 3.0 | 137 | 18% |
| Ban mass surveillance and emotion recognition | 8.5% | 2.6% | 2.9 | 165 | 17% |
| Meaningful human control over force | 14% | 4.5% | 2.9 | 285 | 16% |

Share of thin-voice normative sources (n = 329) and of establishment sources stating the principle; ratio of the two. From thin voices: share of all sources stating it (main corpus plus supplement) that are thin-voice sources. * fewer than 5 sources.

## All principles

**Table S1a. All principles: Human dignity, ethics and the human-machine relationship**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P001 | Respect for human dignity | General | Common | 9.5% | 11% | 8.4% | +2.9 | 1.1% | 503 | 0.89 |
| P002 | Respect for human rights | General | Common | 23% | 16% | 28% | −11 | 6.1% | 1,230 | 0.84 |
| P003 | Human-centered AI serving humanity | General | Common | 28% | 25% | 30% | −4.6 | 5.5% | 1,485 | 0.73 |
| P004 | Well-being before profit and efficiency | General | Thin voice | 2.9% | 3.7% | 2.4% | +1.2 | 0.1% | 153 | 0.70 |
| P005 | Preserve human autonomy | General | Common | 12% | 11% | 13% | −2.2 | 1.5% | 628 | 0.86 |
| P006 | Responsible and ethical AI | General | Common | 45% | 35% | 51% | −16 | 14% | 2,366 | 0.87 |
| P007 | Ethics built into machine behavior | Both | Common | 5.0% | 10% | 2.0% | +8.0 | 0.8% | 266 | 0.78 |
| P008 | No legal personhood for AI | Both | Common | 3.1% | 6.0% | 1.3% | +4.7 | 0.7% | 166 | 0.88 |
| P009 | Moral consideration for robots | Both | Minority view | 1.2% | 2.6% | 0.3% | +2.4 | 0.3% | 62 | 0.72 |
| P010 | Honest, respectful social robots | Physical AI specific | Common | 2.8% | 5.3% | 1.2% | +4.1 | 0.2% | 147 | 0.74 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1b. All principles: Safety of people and reliability of machines**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P011 | Safe and robust AI | General | Common | 38% | 37% | 39% | −1.9 | 7.0% | 2,026 | 0.67 |
| P012 | Prevent catastrophic AI risks | General | Common | 5.7% | 4.5% | 6.4% | −2.0 | 1.2% | 300 | 0.77 |
| P013 | Prevent misuse and malicious use | Both | Common | 15% | 15% | 15% | 0 | 2.1% | 799 | 0.72 |
| P014 | Physical safety of people near machines | Physical AI specific | Common | 5.8% | 14% | 0.9% | +13 | 1.1% | 306 | 0.50 |
| P015 | Fail-safe fallback to safe state | Physical AI specific | Common | 4.9% | 11% | 1.3% | +9.6 | 0.6% | 261 | 0.77 |
| P016 | Emergency stop | Physical AI specific | Common | 5.3% | 9.9% | 2.5% | +7.4 | 0.6% | 279 | 0.87 |
| P017 | Operate within defined conditions | Physical AI specific | Common | 7.6% | 18% | 1.3% | +16 | 1.3% | 399 | 0.71 |
| P018 | Safety of self-learning machines | Physical AI specific | Common | 5.1% | 7.9% | 3.4% | +4.4 | 0.6% | 271 | 0.78 |
| P019 | Automated vehicles safer than human drivers | Physical AI specific | Common | 3.5% | 8.9% | 0.2% | +8.7 | 0.6% | 187 | 0.82 |
| P020 | Safety and precaution before deployment | Both | Common | 7.8% | 14% | 4.0% | +10 | 0.5% | 412 | 0.79 |
| P021 | Priority for vulnerable road users | Physical AI specific | Common | 1.3% | 3.5% | 0% | +3.5 | 0.4% | 70 | 0.88 |
| P022 | Drones must not endanger people | Physical AI specific | Common | 3.2% | 8.4% | <0.1%* | +8.4 | 1.6% | 171 | 0.78 |
| P023 | Cybersecurity of AI and machines | Both | Common | 25% | 26% | 24% | +2.1 | 6.1% | 1,296 | 0.77 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1c. All principles: Human control and oversight**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P024 | Human oversight of AI systems | General | Common | 22% | 25% | 21% | +4.0 | 4.9% | 1,171 | 0.80 |
| P025 | Human-in-command of technology | General | Common | 7.1% | 9.7% | 5.4% | +4.3 | 0.6% | 373 | 0.67 |
| P026 | Human makes the final decision | General | Common | 13% | 9.8% | 16% | −6.0 | 3.0% | 712 | 0.81 |
| P027 | Right to a human alternative | General | Common | 2.9% | 1.7% | 3.6% | −2.0 | 0.3% | 153 | 0.71 |
| P028 | Calibrated trust, no overreliance | Both | Common | 11% | 10% | 12% | −1.6 | 1.2% | 587 | 0.73 |
| P029 | Human can take back control | Physical AI specific | Common | 4.4% | 11% | 0.5% | +10 | 0.9% | 232 | 0.76 |
| P030 | Human operator on board | Physical AI specific | Thin voice | 1.6% | 4.2% | <0.1%* | +4.2 | 0.4% | 86 | 0.69 |
| P031 | Clinicians keep final judgment | General | Thin voice | 1.9% | 2.8% | 1.3% | +1.5 | 0.3% | 100 | 0.85 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1d. All principles: Accountability, liability and redress**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P032 | Clear accountability for AI outcomes | General | Common | 30% | 26% | 32% | −6.1 | 7.3% | 1,578 | 0.79 |
| P033 | Responsibility stays with humans | Both | Common | 13% | 19% | 8.8% | +9.9 | 2.8% | 662 | 0.86 |
| P034 | Clear liability for AI harms | General | Common | 8.1% | 11% | 6.6% | +4.0 | 1.7% | 428 | 0.83 |
| P035 | Liability for autonomous machine harms | Physical AI specific | Common | 5.9% | 14% | 0.6% | +14 | 1.7% | 312 | 0.79 |
| P036 | Redress and compensation for harm | General | Common | 13% | 11% | 14% | −3.3 | 2.0% | 678 | 0.90 |
| P037 | Right to contest and human review | General | Common | 8.1% | 3.4% | 11% | −7.5 | 1.7% | 425 | 0.77 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1e. All principles: Transparency and explainability**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P038 | Transparency about AI systems | General | Common | 32% | 21% | 38% | −17 | 8.8% | 1,667 | 0.81 |
| P039 | Explainable AI decisions | General | Common | 19% | 15% | 21% | −6.3 | 4.7% | 997 | 0.81 |
| P040 | Traceable and auditable operation | Both | Common | 17% | 18% | 16% | +2.2 | 2.7% | 874 | 0.89 |
| P041 | Disclose AI interaction and content | General | Common | 12% | 5.0% | 17% | −12 | 4.4% | 642 | 0.90 |
| P042 | Honest information on automation limits | Both | Common | 11% | 15% | 9.3% | +5.4 | 1.1% | 600 | 0.67 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1f. All principles: Fairness, inclusion and non-discrimination**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P043 | Non-discrimination and bias prevention | General | Common | 28% | 17% | 34% | −17 | 9.8% | 1,465 | 0.89 |
| P044 | Gender equality and diversity | General | Common | 9.4% | 6.3% | 11% | −5.0 | 1.7% | 494 | 0.89 |
| P045 | Equitable access, no one left behind | General | Common | 20% | 12% | 24% | −13 | 4.2% | 1,037 | 0.82 |
| P046 | Fair sharing of AI benefits | General | Common | 13% | 8.6% | 16% | −7.5 | 1.0% | 698 | 0.74 |
| P047 | Accessibility for disabled people | General | Thin voice | 5.6% | 4.2% | 6.5% | −2.3 | 0.6% | 297 | 0.74 |
| P048 | Accessible automated vehicles | Physical AI specific | Thin voice | 1.1% | 2.6% | 0.2% | +2.4 | 0.1% | 57 | 0.39 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1g. All principles: Privacy, data and surveillance**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P049 | Protect privacy and personal data | General | Common | 36% | 23% | 43% | −21 | 11% | 1,875 | 0.91 |
| P050 | Consent and data subject rights | General | Common | 13% | 8.3% | 15% | −6.8 | 2.5% | 660 | 0.76 |
| P051 | Data minimization and privacy by design | General | Common | 13% | 7.5% | 17% | −9.2 | 2.4% | 695 | 0.81 |
| P052 | Privacy around robots, vehicles and drones | Physical AI specific | Common | 4.8% | 11% | 0.9% | +10 | 0.8% | 255 | 0.77 |
| P053 | Ban mass surveillance and emotion recognition | General | Common | 2.7% | 2.0% | 3.2% | −1.2 | 0.9% | 144 | 0.56 |
| P054 | Authorized, proportionate biometric surveillance | General | Common | 3.8% | 3.6% | 3.9% | −0.3 | 1.4% | 198 | 0.78 |
| P055 | Data governed for public benefit | General | Common | 13% | 8.0% | 17% | −8.7 | 3.0% | 704 | 0.84 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1h. All principles: Work and economic justice**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P056 | Augment, not replace, workers | General | Common | 11% | 11% | 11% | +0.1 | 1.3% | 572 | 0.74 |
| P057 | Just transition for displaced workers | General | Common | 8.1% | 7.1% | 8.6% | −1.5 | 1.1% | 425 | 0.88 |
| P058 | Protect jobs against automation | Both | Thin voice | 1.3% | 1.3% | 1.2% | +0.1 | 0.2% | 66 | 0.56 |
| P059 | Workers share automation gains | General | Common | 0.9% | 1.2% | 0.6% | +0.6 | 0.1% | 46 | 0.71 |
| P060 | Worker consultation on workplace AI | General | Common | 3.1% | 3.2% | 3.1% | +0.2 | 0.5% | 165 | 0.94 |
| P061 | Collective bargaining over technology | General | Thin voice | 0.8% | 0.6% | 0.9% | −0.3 | 0.1% | 42 | 0.89 |
| P062 | Worker data rights and monitoring limits | General | Thin voice | 1.5% | 1.7% | 1.4% | +0.4 | 0.2% | 80 | 0.83 |
| P063 | Workers' rights under algorithmic management | General | Common | 1.6% | 1.1% | 2.0% | −0.9 | 0.2% | 87 | 0.68 |
| P064 | Occupational safety under automation | Both | Common | 4.6% | 9.1% | 1.9% | +7.2 | 0.7% | 245 | 0.88 |
| P065 | Labor standards across AI value chain | General | Thin voice | 0.2% | 0.2% | 0.2% | +0.1 | <0.1% | 10 | 0.66 |
| P066 | Creators' rights and human authorship | General | Common | 4.4% | 0.8% | 6.7% | −5.8 | 0.9% | 234 | 0.69 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1i. All principles: Care, education and protected groups**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P067 | Right to human contact in care | Both | Common | 2.2% | 4.2% | 1.0% | +3.2 | 0.4% | 116 | 0.71 |
| P068 | Dignity and consent of care recipients | Physical AI specific | Common | 2.2% | 4.7% | 0.7% | +4.0 | 0.4% | 116 | 0.73 |
| P069 | Evidence-based medical AI and robotics | Both | Common | 3.2% | 4.1% | 2.6% | +1.5 | 0.5% | 167 | 0.75 |
| P070 | Special protection for children | General | Common | 6.8% | 3.8% | 8.6% | −4.9 | 2.0% | 358 | 0.87 |
| P071 | No sexual abuse imagery or deepfakes | Both | Common | 3.0% | 1.1% | 4.1% | −3.0 | 1.2% | 156 | 0.84 |
| P072 | AI supports, not replaces, teachers | General | Common | 1.5% | 0.7% | 2.0% | −1.3 | 0.3% | 78 | 0.82 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1j. All principles: Peace, security and the use of force**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P073 | Meaningful human control over force | Physical AI specific | Common | 4.6% | 11% | 0.7% | +10 | 2.5% | 245 | 0.95 |
| P074 | No machine decision to kill | Physical AI specific | Thin voice | 2.1% | 5.0% | 0.2% | +4.8 | 0.5% | 109 | 0.84 |
| P075 | Ban fully autonomous weapons | Physical AI specific | Common | 1.5% | 3.3% | 0.4% | +2.9 | 0.6% | 80 | 0.91 |
| P076 | Prohibit unpredictable or anti-personnel weapons | Physical AI specific | Common | 2.3% | 5.8% | 0.1%* | +5.7 | 1.2% | 122 | 0.93 |
| P077 | Compliance with international humanitarian law | Physical AI specific | Common | 4.7% | 12% | 0.4% | +11 | 2.5% | 247 | 0.96 |
| P078 | Binding autonomous weapons treaty | Physical AI specific | Common | 2.1% | 5.1% | 0.3% | +4.8 | 1.1% | 111 | 0.87 |
| P079 | International arms control of military AI | Physical AI specific | Common | 3.9% | 8.8% | 0.9% | +7.9 | 0.6% | 207 | 0.77 |
| P080 | Technology for peace, not war | Both | Thin voice | 1.0% | 1.2% | 0.9% | +0.3 | 0.2% | 53 | 0.91 |
| P081 | Responsible, accountable military AI | Physical AI specific | Common | 3.7% | 8.8% | 0.6% | +8.2 | 0.8% | 196 | 0.90 |
| P082 | Military advantage from AI and robots | Physical AI specific | Common | 5.1% | 8.7% | 2.9% | +5.8 | 1.5% | 268 | 0.85 |
| P083 | No armed police or civilian robots | Physical AI specific | Thin voice | 0.6% | 1.6% | <0.1%* | +1.6 | 0.2% | 33 | – |
| P084 | National security | General | Common | 12% | 12% | 11% | +1.0 | 2.2% | 617 | 0.70 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1k. All principles: Democracy, participation and who decides**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P085 | Multi-stakeholder governance | General | Common | 30% | 24% | 33% | −9.4 | 5.8% | 1,571 | 0.71 |
| P086 | Public participation and deliberation | General | Common | 13% | 8.4% | 16% | −7.3 | 1.6% | 679 | 0.66 |
| P087 | Participatory co-design with affected people | General | Common | 6.6% | 6.4% | 6.7% | −0.3 | 1.2% | 349 | 0.74 |
| P088 | Protect democracy and information integrity | General | Common | 9.9% | 4.7% | 13% | −8.5 | 1.3% | 525 | 0.75 |
| P089 | Curb concentrated tech power | General | Common | 4.0% | 1.8% | 5.4% | −3.6 | 0.8% | 213 | 0.55 |
| P090 | Lawful, transparent government AI | General | Common | 5.8% | 2.1% | 8.1% | −6.0 | 0.8% | 306 | 0.62 |
| P091 | Public trust in AI | General | Common | 16% | 11% | 19% | −8.2 | 3.4% | 849 | 0.67 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1l. All principles: Sovereignty, global justice and plural worldviews**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P092 | National technological and data sovereignty | General | Common | 15% | 10% | 17% | −7.0 | 4.1% | 778 | 0.84 |
| P093 | Global South voice and equity | General | Thin voice | 4.1% | 2.2% | 5.4% | −3.2 | 0.6% | 219 | 0.90 |
| P094 | International cooperation and harmonization | General | Common | 29% | 26% | 30% | −4.3 | 7.4% | 1,512 | 0.76 |
| P095 | Indigenous data sovereignty | General | Thin voice | 0.6% | 0.2%* | 0.8% | −0.6 | 0.2% | 31 | 0.89 |
| P096 | Free, prior and informed consent | General | Thin voice | 0.2% | 0% | 0.2% | −0.2 | 0% | 8 | 0.57 |
| P097 | Indigenous participation and treaty partnership | General | Thin voice | 0.8% | 0.4% | 1.0% | −0.6 | 0.2% | 41 | 0.66 |
| P098 | Culturally grounded AI and ethics | General | Thin voice | 7.1% | 4.5% | 8.8% | −4.3 | 1.2% | 377 | 0.88 |
| P099 | Religious ministry stays human | General | Thin voice | <0.1%* | <0.1%* | <0.1%* | 0 | 0% | 2 | – |
| P100 | AI use faithful to religious teaching | General | Thin voice | 0.6% | 0.8% | 0.4% | +0.4 | 0.2% | 30 | 0.82 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1m. All principles: Environment and sustainable development**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P101 | Minimize environmental footprint | Both | Common | 13% | 13% | 13% | −0.2 | 3.2% | 690 | 0.78 |
| P102 | AI for sustainable development | General | Common | 14% | 9.6% | 17% | −7.9 | 2.6% | 764 | 0.67 |
| P103 | Automated mobility for public benefit | Physical AI specific | Common | 2.3% | 5.2% | 0.6% | +4.7 | 0.1% | 123 | 0.68 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1n. All principles: Innovation, knowledge, skills and public goals**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P104 | Promote innovation and competitiveness | General | Common | 50% | 36% | 58% | −22 | 21% | 2,623 | 0.81 |
| P105 | Balance innovation and protection | General | Common | 39% | 30% | 44% | −14 | 6.7% | 2,040 | 0.67 |
| P106 | Promote robotics, drone and AV industries | Physical AI specific | Common | 13% | 27% | 3.7% | +23 | 3.8% | 663 | 0.66 |
| P107 | AI to improve public services | General | Common | 24% | 9.8% | 34% | −24 | 7.3% | 1,292 | 0.91 |
| P108 | AI literacy and lifelong skills | General | Common | 34% | 21% | 42% | −21 | 14% | 1,793 | 0.82 |
| P109 | Open science and open source | General | Common | 7.3% | 5.2% | 8.6% | −3.5 | 1.1% | 386 | 0.76 |
| P110 | Research integrity and professional ethics | General | Common | 8.4% | 11% | 6.6% | +4.8 | 1.4% | 446 | 0.70 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1o. All principles: Regulatory approach and legal frameworks**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P111 | Risk-tiered regulation | General | Common | 17% | 15% | 19% | −4.5 | 5.8% | 923 | 0.80 |
| P112 | Prohibit unacceptable AI practices | General | Common | 5.9% | 4.0% | 7.1% | −3.1 | 2.1% | 311 | 0.70 |
| P113 | Binding law over self-regulation | General | Common | 11% | 10% | 11% | −1.0 | 0.9% | 558 | 0.69 |
| P114 | Innovation-friendly, proportionate regulation | General | Common | 18% | 16% | 19% | −2.7 | 3.8% | 946 | 0.77 |
| P115 | Adapt law to new technology | General | Common | 22% | 25% | 20% | +4.7 | 2.7% | 1,160 | 0.70 |
| P116 | Dedicated law for autonomous machines | Physical AI specific | Common | 8.3% | 21% | 0.6% | +20 | 2.1% | 436 | 0.64 |
| P117 | Uniform national rules | Both | Common | 3.8% | 6.2% | 2.4% | +3.8 | 0.9% | 203 | 0.49 |
| P118 | Preserve state and local authority | Both | Thin voice | 1.1% | 2.0% | 0.6% | +1.4 | <0.1% | 58 | 0.72 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

**Table S1p. All principles: Assurance and enforcement mechanisms**

| ID | Principle | Scope | Origin | All | Physical AI | General AI | Difference | Emphasized | Sources | Kappa |
|---|---|---|---|---|---|---|---|---|---|---|
| P119 | Authorization, licensing and registration | Both | Common | 13% | 25% | 6.2% | +19 | 4.8% | 712 | 0.79 |
| P120 | Technical standards | Both | Common | 24% | 32% | 20% | +11 | 4.2% | 1,292 | 0.78 |
| P121 | Certification and conformity assessment | Both | Common | 12% | 20% | 7.1% | +13 | 2.8% | 639 | 0.76 |
| P122 | Lifecycle testing and monitoring | Both | Common | 28% | 33% | 25% | +7.9 | 5.4% | 1,501 | 0.77 |
| P123 | Testing permits and sandboxes | Both | Common | 14% | 18% | 12% | +5.6 | 4.3% | 756 | 0.83 |
| P124 | Incident reporting and data recorders | Both | Common | 10% | 16% | 6.7% | +9.7 | 2.4% | 548 | 0.85 |
| P125 | Mandatory insurance | Both | Common | 4.5% | 11% | 0.5% | +10 | 1.3% | 235 | 0.95 |
| P126 | Impact assessment and audit | General | Common | 27% | 22% | 30% | −7.3 | 7.0% | 1,417 | 0.74 |
| P127 | Public procurement conditions | General | Common | 5.9% | 4.1% | 7.1% | −3.0 | 1.1% | 312 | 0.70 |
| P128 | Capable regulators and enforcement | General | Common | 24% | 22% | 25% | −3.3 | 6.1% | 1,243 | 0.70 |

Share of normative sources (n = 5,279; physical AI 2,018, general AI 3,261). Sources: number of normative sources expressing it. * fewer than 5 sources. Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate).

## Voice by family

**Table S2. Families by voice**

| Family | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 52% | 35% | 71% | 59% | 46% | 74% | 69% | 88% | 81% | 78% | 98% | 79% | 88% | 42% | 73% |
| Safety of people and reliability of machines | 56% | 60% | 58% | 90% | 62% | 55% | 61% | 79% | 68% | 46% | 37% | 42% | 82% | 27% | 52% |
| Human control and oversight | 31% | 34% | 33% | 45% | 31% | 40% | 41% | 71% | 47% | 58% | 44% | 16%* | 55% | 15% | 36% |
| Accountability, liability and redress | 37% | 40% | 40% | 48% | 50% | 45% | 60% | 79% | 68% | 41% | 65% | 58% | 62% | 19% | 50% |
| Transparency and explainability | 40% | 44% | 50% | 59% | 61% | 44% | 62% | 79% | 67% | 47% | 44% | 47% | 70% | 21% | 45% |
| Fairness, inclusion and non-discrimination | 40% | 24% | 58% | 41% | 59% | 39% | 61% | 79% | 65% | 63% | 63% | 84% | 72% | 29% | 48% |
| Privacy, data and surveillance | 42% | 42% | 50% | 41% | 35% | 35% | 56% | 75% | 59% | 57% | 37% | 42% | 72% | 29% | 39% |
| Work and economic justice | 22% | 10% | 24% | 28% | 23% | 23% | 37% | 58% | 18% | 98% | 40% | 32% | 62% | 10% | 27% |
| Care, education and protected groups | 12% | 14% | 19% | 6.9%* | 7.4% | 17% | 6.9% | 38% | 20% | 14% | 21% | 0% | 35% | 12% | 14% |
| Peace, security and the use of force | 25% | 5.4% | 20% | 6.9%* | 6.6% | 11% | 34% | 8.3%* | 31% | 9.9% | 53% | 5.3%* | 25% | 12% | 11% |
| Democracy, participation and who decides | 45% | 30% | 60% | 41% | 34% | 34% | 72% | 71% | 68% | 65% | 49% | 74% | 92% | 23% | 48% |
| Sovereignty, global justice and plural worldviews | 40% | 17% | 58% | 31% | 24% | 26% | 80% | 29% | 38% | 22% | 79% | 95% | 65% | 46% | 39% |
| Environment and sustainable development | 24% | 7.2% | 40% | 14%* | 12% | 12% | 41% | 25% | 22% | 19% | 42% | 58% | 60% | 15% | 18% |
| Innovation, knowledge, skills and public goals | 79% | 55% | 80% | 76% | 57% | 61% | 85% | 92% | 49% | 58% | 58% | 42% | 98% | 75% | 64% |
| Regulatory approach and legal frameworks | 41% | 40% | 57% | 31% | 26% | 40% | 67% | 38% | 74% | 53% | 26% | 42% | 70% | 31% | 41% |
| Assurance and enforcement mechanisms | 56% | 73% | 65% | 93% | 72% | 47% | 71% | 75% | 69% | 58% | 19% | 58% | 72% | 42% | 52% |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head) expressing at least one principle of the family; computed from the document-by-principle matrix. Families in rows so the table fits the page. * fewer than 5 sources.

## Voice by principle

**Table S3a. Principles by voice: Human dignity, ethics and the human-machine relationship**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Respect for human dignity | 7.0% | 3.3% | 15% | 6.9%* | 1.5%* | 14% | 16% | 12%* | 34% | 20% | 77% | 21%* | 22% | 8.3%* | 2.3%* |
| Respect for human rights | 20% | 12% | 46% | 28% | 12% | 20% | 39% | 21% | 60% | 33% | 42% | 47% | 50% | 15% | 14% |
| Human-centered AI serving humanity | 26% | 7.7% | 38% | 34% | 16% | 34% | 41% | 54% | 30% | 48% | 67% | 26% | 72% | 12% | 43% |
| Well-being before profit and efficiency | 1.9% | 0% | 2.6% | 3.4%* | 0.7%* | 6.4% | 8.0% | 8.3%* | 18% | 46% | 40% | 5.3%* | 7.5%* | 0% | 2.3%* |
| Preserve human autonomy | 8.5% | 9.9% | 18% | 10%* | 5.9% | 16% | 18% | 29% | 26% | 12% | 37% | 11%* | 32% | 6.2%* | 2.3%* |
| Responsible and ethical AI | 40% | 25% | 54% | 45% | 43% | 55% | 60% | 75% | 37% | 28% | 74% | 47% | 75% | 29% | 50% |
| Ethics built into machine behavior | 2.1% | 0% | 1.2% | 3.4%* | 1.5%* | 16% | 2.3%* | 4.2%* | 1.7%* | 1.2%* | 7.0%* | 0% | 25% | 2.1%* | 6.8%* |
| No legal personhood for AI | 0.9% | 1.2% | 1.0% | 0% | 1.5%* | 10% | 4.6%* | 8.3%* | 0.9%* | 1.2%* | 7.0%* | 0% | 7.5%* | 4.2%* | 4.5%* |
| Moral consideration for robots | 0% | 0% | 0% | 0% | 0.7%* | 5.1% | 0% | 0% | 0% | 0% | 0% | 5.3%* | 0% | 2.1%* | 2.3%* |
| Honest, respectful social robots | 0.9% | 0.4%* | 1.1% | 3.4%* | 0% | 8.9% | 2.3%* | 4.2%* | 5.1% | 0% | 12% | 0% | 15% | 0% | 4.5%* |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3b. Principles by voice: Safety of people and reliability of machines**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Safe and robust AI | 37% | 36% | 41% | 66% | 51% | 39% | 43% | 71% | 36% | 26% | 23% | 37% | 65% | 10% | 27% |
| Prevent catastrophic AI risks | 7.2% | 0.4%* | 6.6% | 6.9%* | 0% | 5.3% | 5.7% | 0% | 0.9%* | 0% | 4.7%* | 0% | 7.5%* | 2.1%* | 0% |
| Prevent misuse and malicious use | 18% | 11% | 17% | 14%* | 9.6% | 9.5% | 18% | 21% | 24% | 4.9%* | 9.3%* | 11%* | 25% | 10% | 9.1%* |
| Physical safety of people near machines | 3.1% | 4.3% | 7.4% | 24% | 6.6% | 9.8% | 3.4%* | 4.2%* | 0.9%* | 4.9%* | 0% | 0% | 28% | 6.2%* | 9.1%* |
| Fail-safe fallback to safe state | 4.0% | 7.0% | 6.5% | 17% | 2.2%* | 4.7% | 8.0% | 4.2%* | 5.1% | 3.7%* | 0% | 0% | 22% | 0% | 0% |
| Emergency stop | 4.8% | 5.4% | 6.6% | 24% | 3.7% | 4.8% | 8.0% | 0% | 3.4%* | 2.5%* | 0% | 5.3%* | 15% | 2.1%* | 4.5%* |
| Operate within defined conditions | 7.7% | 17% | 6.5% | 24% | 5.9% | 4.2% | 10% | 8.3%* | 7.7% | 6.2% | 0% | 0% | 15% | 0% | 0% |
| Safety of self-learning machines | 4.1% | 6.8% | 8.8% | 6.9%* | 2.9%* | 4.5% | 8.0% | 12%* | 5.1% | 1.2%* | 2.3%* | 5.3%* | 15% | 0% | 4.5%* |
| Automated vehicles safer than human drivers | 4.7% | 1.9% | 3.6% | 3.4%* | 1.5%* | 2.2% | 6.9% | 12%* | 6.0% | 3.7%* | 0% | 0% | 2.5%* | 0% | 0% |
| Safety and precaution before deployment | 7.9% | 8.5% | 7.2% | 10%* | 5.1% | 8.1% | 11% | 38% | 21% | 26% | 9.3%* | 16%* | 18% | 2.1%* | 2.3%* |
| Priority for vulnerable road users | 1.7% | 0.4%* | 2.3% | 3.4%* | 0% | 0.3%* | 3.4%* | 4.2%* | 7.7% | 1.2%* | 0% | 0% | 0% | 0% | 2.3%* |
| Drones must not endanger people | 2.8% | 13% | 3.3% | 0% | 1.5%* | 0.7% | 1.1%* | 0% | 0.9%* | 1.2%* | 0% | 0% | 0% | 0% | 0% |
| Cybersecurity of AI and machines | 26% | 20% | 34% | 41% | 25% | 17% | 26% | 21% | 15% | 11% | 4.7%* | 11%* | 55% | 12% | 16% |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3c. Principles by voice: Human control and oversight**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Human oversight of AI systems | 21% | 22% | 23% | 31% | 26% | 22% | 31% | 46% | 26% | 26% | 19% | 5.3%* | 48% | 10% | 14% |
| Human-in-command of technology | 5.7% | 1.9% | 11% | 6.9%* | 5.1% | 9.7% | 8.0% | 12%* | 5.1% | 21% | 26% | 5.3%* | 22% | 4.2%* | 6.8%* |
| Human makes the final decision | 13% | 16% | 13% | 3.4%* | 13% | 14% | 17% | 50% | 21% | 30% | 23% | 0% | 25% | 10% | 11% |
| Right to a human alternative | 2.6% | 3.1% | 4.3% | 0% | 5.1% | 2.3% | 3.4%* | 12%* | 6.0% | 8.6% | 4.7%* | 0% | 15% | 0% | 2.3%* |
| Calibrated trust, no overreliance | 9.6% | 12% | 7.7% | 14%* | 8.1% | 16% | 15% | 50% | 10% | 8.6% | 16% | 5.3%* | 20% | 2.1%* | 11% |
| Human can take back control | 4.3% | 6.2% | 5.4% | 6.9%* | 2.2%* | 3.8% | 4.6%* | 8.3%* | 3.4%* | 8.6% | 0% | 0% | 7.5%* | 0% | 0% |
| Human operator on board | 2.1% | 3.9% | 0.7% | 3.4%* | 0.7%* | 0.5% | 2.3%* | 8.3%* | 0% | 15% | 0% | 0% | 0% | 0% | 0% |
| Clinicians keep final judgment | 1.1% | 0.6%* | 0.7% | 0% | 0.7%* | 4.9% | 3.4%* | 38% | 2.6%* | 1.2%* | 4.7%* | 0% | 0% | 2.1%* | 4.5%* |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3d. Principles by voice: Accountability, liability and redress**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Clear accountability for AI outcomes | 27% | 35% | 30% | 41% | 46% | 31% | 44% | 71% | 44% | 28% | 37% | 47% | 52% | 12% | 39% |
| Responsibility stays with humans | 11% | 11% | 8.1% | 3.4%* | 4.4% | 20% | 18% | 46% | 16% | 9.9% | 40% | 0% | 28% | 4.2%* | 11% |
| Clear liability for AI harms | 5.6% | 1.7% | 9.1% | 6.9%* | 4.4% | 16% | 8.0% | 21% | 17% | 3.7%* | 9.3%* | 0% | 15% | 2.1%* | 14% |
| Liability for autonomous machine harms | 3.9% | 2.5% | 2.2% | 3.4%* | 2.9%* | 14% | 11% | 4.2%* | 5.1% | 1.2%* | 0% | 0% | 12% | 2.1%* | 9.1%* |
| Redress and compensation for harm | 12% | 8.7% | 20% | 10%* | 12% | 10% | 17% | 12%* | 36% | 17% | 2.3%* | 26% | 30% | 4.2%* | 9.1%* |
| Right to contest and human review | 7.8% | 7.7% | 11% | 10%* | 13% | 4.9% | 15% | 17%* | 28% | 23% | 0% | 21%* | 25% | 2.1%* | 4.5%* |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3e. Principles by voice: Transparency and explainability**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Transparency about AI systems | 29% | 30% | 36% | 45% | 49% | 30% | 52% | 62% | 55% | 47% | 35% | 37% | 57% | 19% | 36% |
| Explainable AI decisions | 16% | 14% | 21% | 28% | 34% | 23% | 33% | 33% | 30% | 31% | 2.3%* | 21%* | 52% | 2.1%* | 9.1%* |
| Traceable and auditable operation | 16% | 18% | 20% | 28% | 18% | 14% | 22% | 33% | 13% | 12% | 7.0%* | 11%* | 40% | 4.2%* | 6.8%* |
| Disclose AI interaction and content | 13% | 12% | 19% | 21% | 9.6% | 4.9% | 9.2% | 38% | 21% | 12% | 16% | 11%* | 25% | 10% | 9.1%* |
| Honest information on automation limits | 10% | 17% | 14% | 38% | 16% | 9.6% | 8.0% | 42% | 16% | 4.9%* | 2.3%* | 21%* | 28% | 0% | 2.3%* |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3f. Principles by voice: Fairness, inclusion and non-discrimination**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Non-discrimination and bias prevention | 25% | 21% | 35% | 41% | 54% | 27% | 49% | 62% | 50% | 43% | 44% | 58% | 52% | 15% | 32% |
| Gender equality and diversity | 8.3% | 0.6%* | 25% | 6.9%* | 7.4% | 4.3% | 18% | 8.3%* | 18% | 23% | 2.3%* | 0% | 30% | 4.2%* | 11% |
| Equitable access, no one left behind | 19% | 5.6% | 34% | 3.4%* | 13% | 17% | 37% | 42% | 26% | 30% | 30% | 32% | 55% | 15% | 25% |
| Fair sharing of AI benefits | 15% | 1.7% | 19% | 14%* | 8.1% | 9.5% | 34% | 17%* | 17% | 31% | 42% | 58% | 45% | 8.3%* | 14% |
| Accessibility for disabled people | 6.1% | 2.5% | 10% | 6.9%* | 3.7% | 3.0% | 8.0% | 4.2%* | 15% | 1.2%* | 7.0%* | 0% | 20% | 0% | 2.3%* |
| Accessible automated vehicles | 1.8% | 0.2%* | 0.6%* | 0% | 0% | 0.3%* | 4.6%* | 0% | 6.8% | 1.2%* | 0% | 0% | 0% | 0% | 2.3%* |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3g. Principles by voice: Privacy, data and surveillance**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Protect privacy and personal data | 34% | 39% | 41% | 41% | 32% | 31% | 48% | 71% | 51% | 52% | 26% | 37% | 60% | 19% | 34% |
| Consent and data subject rights | 10% | 18% | 14% | 17% | 14% | 12% | 23% | 29% | 30% | 35% | 4.7%* | 16%* | 18% | 2.1%* | 11% |
| Data minimization and privacy by design | 14% | 20% | 12% | 14%* | 16% | 8.4% | 10% | 21% | 22% | 27% | 4.7%* | 11%* | 18% | 2.1%* | 4.5%* |
| Privacy around robots, vehicles and drones | 4.0% | 5.4% | 4.3% | 6.9%* | 2.9%* | 6.9% | 4.6%* | 0% | 6.0% | 8.6% | 0% | 0% | 12% | 4.2%* | 0% |
| Ban mass surveillance and emotion recognition | 1.8% | 1.4% | 8.1% | 0% | 0.7%* | 1.4% | 8.0% | 0% | 16% | 7.4% | 4.7%* | 0% | 2.5%* | 2.1%* | 0% |
| Authorized, proportionate biometric surveillance | 4.1% | 2.1% | 7.6% | 0% | 0.7%* | 1.0% | 6.9% | 0% | 14% | 1.2%* | 4.7%* | 5.3%* | 5.0%* | 4.2%* | 2.3%* |
| Data governed for public benefit | 16% | 3.3% | 24% | 0% | 7.4% | 4.0% | 29% | 12%* | 12% | 9.9% | 7.0%* | 5.3%* | 30% | 10% | 18% |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3h. Principles by voice: Work and economic justice**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Augment, not replace, workers | 11% | 4.8% | 7.0% | 14%* | 8.8% | 14% | 20% | 38% | 2.6%* | 41% | 21% | 11%* | 50% | 6.2%* | 14% |
| Just transition for displaced workers | 8.6% | 0.4%* | 12% | 0% | 8.8% | 6.8% | 20% | 4.2%* | 6.8% | 53% | 12% | 0% | 22% | 0% | 11% |
| Protect jobs against automation | 1.0% | 0.2%* | 0.7% | 0% | 2.2%* | 2.3% | 2.3%* | 0% | 2.6%* | 53% | 9.3%* | 5.3%* | 0% | 0% | 2.3%* |
| Workers share automation gains | 0.8% | 0% | 1.0% | 0% | 0.7%* | 1.2% | 1.1%* | 0% | 1.7%* | 38% | 0% | 0% | 0% | 2.1%* | 0% |
| Worker consultation on workplace AI | 2.3% | 1.0% | 9.6% | 0% | 2.9%* | 1.3% | 8.0% | 12%* | 0.9%* | 79% | 2.3%* | 0% | 18% | 0% | 0% |
| Collective bargaining over technology | 0.6% | 0% | 3.0% | 0% | 1.5%* | 0.2%* | 0% | 0% | 1.7%* | 60% | 0% | 0% | 0% | 0% | 0% |
| Worker data rights and monitoring limits | 0.8% | 0.8%* | 4.3% | 0% | 0.7%* | 1.8% | 2.3%* | 8.3%* | 0% | 54% | 0% | 0% | 2.5%* | 0% | 2.3%* |
| Workers' rights under algorithmic management | 1.2% | 0.4%* | 5.1% | 0% | 2.9%* | 0.8% | 3.4%* | 0% | 5.1% | 46% | 2.3%* | 0% | 2.5%* | 0% | 4.5%* |
| Occupational safety under automation | 3.8% | 3.5% | 6.5% | 14%* | 7.4% | 4.5% | 6.9% | 25% | 4.3% | 48% | 9.3%* | 0% | 18% | 2.1%* | 4.5%* |
| Labor standards across AI value chain | <0.1%* | 0.2%* | 0.6%* | 0% | 0% | 0.2%* | 1.1%* | 0% | 7.7% | 6.2% | 4.7%* | 0% | 2.5%* | 0% | 2.3%* |
| Creators' rights and human authorship | 6.1% | 2.3% | 4.4% | 3.4%* | 6.6% | 1.7% | 1.1%* | 8.3%* | 3.4%* | 12% | 9.3%* | 21%* | 10%* | 2.1%* | 0% |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3i. Principles by voice: Care, education and protected groups**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Right to human contact in care | 0.7% | 0.2%* | 0.8% | 0% | 1.5%* | 7.1% | 2.3%* | 25% | 4.3% | 7.4% | 9.3%* | 0% | 10%* | 0% | 2.3%* |
| Dignity and consent of care recipients | 0.7% | 0.2%* | 0.7% | 0% | 0.7%* | 7.3% | 2.3%* | 21% | 4.3% | 2.5%* | 9.3%* | 0% | 7.5%* | 2.1%* | 2.3%* |
| Evidence-based medical AI and robotics | 1.9% | 5.0% | 2.3% | 0% | 1.5%* | 6.0% | 3.4%* | 38% | 3.4%* | 2.5%* | 0% | 0% | 5.0%* | 0% | 6.8%* |
| Special protection for children | 7.3% | 7.2% | 13% | 0% | 3.7% | 2.3% | 3.4%* | 8.3%* | 10% | 2.5%* | 12% | 0% | 20% | 4.2%* | 4.5%* |
| No sexual abuse imagery or deepfakes | 4.0% | 2.7% | 3.7% | 6.9%* | 1.5%* | 0.5% | 0% | 0% | 8.5% | 3.7%* | 4.7%* | 0% | 2.5%* | 6.2%* | 2.3%* |
| AI supports, not replaces, teachers | 1.4% | 0.4%* | 1.8% | 0% | 2.2%* | 1.5% | 2.3%* | 0% | 0% | 4.9%* | 2.3%* | 0% | 5.0%* | 4.2%* | 6.8%* |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3j. Principles by voice: Peace, security and the use of force**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Meaningful human control over force | 5.6% | 0% | 5.8% | 0% | 0% | 3.9% | 13% | 0% | 23% | 1.2%* | 35% | 0% | 5.0%* | 0% | 2.3%* |
| No machine decision to kill | 1.9% | 0% | 2.9% | 0% | 0% | 2.3% | 6.9% | 0% | 20% | 0% | 30% | 0% | 0% | 0% | 4.5%* |
| Ban fully autonomous weapons | 1.8% | 0% | 1.0% | 3.4%* | 0% | 1.6% | 2.3%* | 0% | 10% | 3.7%* | 23% | 0% | 2.5%* | 2.1%* | 2.3%* |
| Prohibit unpredictable or anti-personnel weapons | 2.8% | 0% | 4.0% | 0% | 0% | 1.4% | 6.9% | 0% | 10% | 0% | 9.3%* | 0% | 0% | 0% | 2.3%* |
| Compliance with international humanitarian law | 5.4% | 0% | 7.3% | 0% | 0% | 3.6% | 14% | 0% | 21% | 0% | 16% | 0% | 2.5%* | 0% | 2.3%* |
| Binding autonomous weapons treaty | 2.8% | 0% | 2.1% | 0% | 0% | 1.5% | 5.7% | 0% | 16% | 0% | 12% | 0% | 0% | 0% | 0% |
| International arms control of military AI | 5.1% | 0% | 4.7% | 0% | 0% | 2.9% | 13% | 0% | 9.4% | 1.2%* | 7.0%* | 0% | 5.0%* | 0% | 0% |
| Technology for peace, not war | 1.6% | 0% | 1.2% | 0% | 0% | 0.5% | 0% | 4.2%* | 5.1% | 2.5%* | 26% | 0% | 2.5%* | 0% | 0% |
| Responsible, accountable military AI | 4.6% | 0% | 4.4% | 0% | 0% | 3.0% | 11% | 0% | 13% | 0% | 12% | 0% | 5.0%* | 0% | 2.3%* |
| Military advantage from AI and robots | 8.4% | 0.2%* | 2.9% | 0% | 2.9%* | 1.7% | 8.0% | 4.2%* | 0% | 0% | 0% | 0% | 7.5%* | 2.1%* | 2.3%* |
| No armed police or civilian robots | 0.7% | 0.4%* | 0.1%* | 0% | 0% | 0.5% | 1.1%* | 0% | 9.4% | 0% | 0% | 0% | 0% | 0% | 2.3%* |
| National security | 17% | 5.4% | 13% | 3.4%* | 5.9% | 3.5% | 18% | 4.2%* | 0.9%* | 4.9%* | 0% | 5.3%* | 18% | 10% | 4.5%* |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3k. Principles by voice: Democracy, participation and who decides**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Multi-stakeholder governance | 31% | 16% | 45% | 34% | 17% | 21% | 57% | 58% | 34% | 43% | 37% | 11%* | 75% | 15% | 41% |
| Public participation and deliberation | 14% | 7.5% | 17% | 17% | 5.9% | 8.3% | 40% | 21% | 34% | 16% | 14% | 21%* | 25% | 6.2%* | 14% |
| Participatory co-design with affected people | 5.0% | 2.5% | 7.0% | 17% | 8.1% | 9.1% | 20% | 38% | 28% | 35% | 2.3%* | 58% | 38% | 0% | 11% |
| Protect democracy and information integrity | 10% | 3.7% | 21% | 10%* | 9.6% | 3.4% | 16% | 8.3%* | 25% | 11% | 21% | 0% | 35% | 8.3%* | 4.5%* |
| Curb concentrated tech power | 4.3% | 3.9% | 6.5% | 0% | 1.5%* | 1.8% | 14% | 0% | 9.4% | 12% | 16% | 0% | 12% | 2.1%* | 2.3%* |
| Lawful, transparent government AI | 7.6% | 5.8% | 4.8% | 0% | 2.9%* | 2.5% | 11% | 0% | 11% | 3.7%* | 7.0%* | 11%* | 7.5%* | 2.1%* | 6.8%* |
| Public trust in AI | 18% | 7.9% | 23% | 28% | 20% | 9.0% | 24% | 38% | 20% | 2.5%* | 2.3%* | 16%* | 55% | 2.1%* | 20% |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3l. Principles by voice: Sovereignty, global justice and plural worldviews**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| National technological and data sovereignty | 19% | 3.1% | 23% | 0% | 7.4% | 3.9% | 34% | 8.3%* | 10% | 11% | 9.3%* | 11%* | 18% | 25% | 6.8%* |
| Global South voice and equity | 3.7% | 0.2%* | 9.4% | 3.4%* | 2.2%* | 2.7% | 22% | 8.3%* | 9.4% | 2.5%* | 4.7%* | 0% | 12% | 10% | 4.5%* |
| International cooperation and harmonization | 31% | 14% | 48% | 31% | 19% | 16% | 62% | 17%* | 28% | 14% | 21% | 11%* | 48% | 19% | 23% |
| Indigenous data sovereignty | 0.8% | 0% | 0.6%* | 0% | 0% | 0.3%* | 1.1%* | 0% | 0.9%* | 0% | 0% | 89% | 5.0%* | 0% | 2.3%* |
| Free, prior and informed consent | 0.1%* | 0% | 0.4%* | 0% | 0% | 0.1%* | 0% | 0% | 1.7%* | 0% | 4.7%* | 84% | 2.5%* | 0% | 2.3%* |
| Indigenous participation and treaty partnership | 1.0% | 0.2%* | 0.4%* | 0% | 0% | 0.4% | 1.1%* | 0% | 1.7%* | 0% | 0% | 84% | 10%* | 0% | 4.5%* |
| Culturally grounded AI and ethics | 6.0% | 0.8%* | 10% | 0% | 2.2%* | 8.5% | 24% | 12%* | 15% | 1.2%* | 16% | 58% | 30% | 8.3%* | 18% |
| Religious ministry stays human | 0% | 0% | 0% | 0% | 0% | 0.2%* | 0% | 0% | 0% | 0% | 14% | 0% | 0% | 0% | 0% |
| AI use faithful to religious teaching | 0.1%* | 0% | 0.3%* | 0% | 0% | 2.0% | 0% | 0% | 0% | 0% | 67% | 0% | 0% | 2.1%* | 0% |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3m. Principles by voice: Environment and sustainable development**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Minimize environmental footprint | 13% | 5.6% | 26% | 14%* | 5.1% | 7.6% | 21% | 25% | 19% | 17% | 35% | 47% | 40% | 8.3%* | 6.8%* |
| AI for sustainable development | 15% | 2.3% | 31% | 6.9%* | 9.6% | 6.6% | 33% | 4.2%* | 3.4%* | 3.7%* | 26% | 11%* | 52% | 8.3%* | 16% |
| Automated mobility for public benefit | 3.5% | 0.2%* | 1.9% | 0% | 2.2%* | 0.8% | 4.6%* | 4.2%* | 2.6%* | 1.2%* | 0% | 0% | 10%* | 0% | 2.3%* |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3n. Principles by voice: Innovation, knowledge, skills and public goals**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Promote innovation and competitiveness | 60% | 28% | 65% | 38% | 39% | 25% | 69% | 50% | 18% | 17% | 12% | 21%* | 82% | 60% | 45% |
| Balance innovation and protection | 37% | 29% | 49% | 52% | 29% | 38% | 63% | 54% | 30% | 31% | 49% | 37% | 75% | 23% | 34% |
| Promote robotics, drone and AV industries | 17% | 7.2% | 13% | 21% | 6.6% | 4.9% | 17% | 8.3%* | 1.7%* | 2.5%* | 0% | 0% | 22% | 23% | 16% |
| AI to improve public services | 34% | 18% | 26% | 0% | 17% | 8.6% | 31% | 8.3%* | 3.4%* | 8.6% | 2.3%* | 11%* | 32% | 15% | 27% |
| AI literacy and lifelong skills | 36% | 15% | 49% | 24% | 28% | 25% | 66% | 71% | 26% | 52% | 37% | 26% | 75% | 25% | 30% |
| Open science and open source | 8.8% | 2.1% | 11% | 10%* | 5.9% | 2.8% | 13% | 4.2%* | 6.0% | 0% | 0% | 0% | 25% | 8.3%* | 14% |
| Research integrity and professional ethics | 5.4% | 2.3% | 11% | 14%* | 1.5%* | 17% | 4.6%* | 33% | 2.6%* | 6.2% | 7.0%* | 5.3%* | 22% | 0% | 11% |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3o. Principles by voice: Regulatory approach and legal frameworks**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Risk-tiered regulation | 17% | 23% | 28% | 21% | 12% | 8.9% | 21% | 17%* | 26% | 8.6% | 7.0%* | 0% | 32% | 8.3%* | 6.8%* |
| Prohibit unacceptable AI practices | 6.1% | 3.1% | 13% | 0% | 2.9%* | 2.4% | 11% | 0% | 26% | 7.4% | 2.3%* | 0% | 2.5%* | 6.2%* | 0% |
| Binding law over self-regulation | 8.1% | 3.1% | 20% | 6.9%* | 2.9%* | 11% | 31% | 12%* | 53% | 36% | 16% | 42% | 7.5%* | 6.2%* | 4.5%* |
| Innovation-friendly, proportionate regulation | 19% | 11% | 33% | 17% | 12% | 8.8% | 31% | 4.2%* | 5.1% | 1.2%* | 2.3%* | 5.3%* | 35% | 10% | 14% |
| Adapt law to new technology | 19% | 16% | 30% | 3.4%* | 15% | 26% | 33% | 21% | 20% | 15% | 4.7%* | 11%* | 48% | 6.2%* | 25% |
| Dedicated law for autonomous machines | 7.6% | 4.3% | 6.5% | 0% | 2.2%* | 14% | 6.9% | 4.2%* | 5.1% | 4.9%* | 0% | 0% | 5.0%* | 6.2%* | 9.1%* |
| Uniform national rules | 3.7% | 0.8%* | 13% | 3.4%* | 0% | 0.5% | 3.4%* | 0% | 0.9%* | 4.9%* | 0% | 0% | 5.0%* | 0% | 0% |
| Preserve state and local authority | 1.4% | 0.6%* | 1.8% | 0% | 0% | 0.4% | 1.1%* | 4.2%* | 4.3% | 2.5%* | 0% | 0% | 0% | 0% | 0% |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

**Table S3p. Principles by voice: Assurance and enforcement mechanisms**

| Principle | Government (2,499) | Regulator (483) | Intergovernmental (727) | Standards body (29) | Industry (136) | Academia (1,152) | Think tank (87) | Professional body (24) | Civil society (117) | Labor (81) | Faith (43) | Indigenous (19) | Multistakeholder (40) | News media (48) | Other (44) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Authorization, licensing and registration | 14% | 28% | 16% | 14%* | 5.1% | 8.1% | 10% | 17%* | 9.4% | 6.2% | 0% | 11%* | 5.0%* | 0% | 11% |
| Technical standards | 25% | 18% | 37% | 83% | 21% | 15% | 29% | 33% | 17% | 9.9% | 0% | 11%* | 60% | 23% | 27% |
| Certification and conformity assessment | 11% | 14% | 24% | 21% | 12% | 7.1% | 16% | 17%* | 12% | 9.9% | 0% | 0% | 25% | 6.2%* | 4.5%* |
| Lifecycle testing and monitoring | 28% | 35% | 29% | 69% | 49% | 22% | 33% | 67% | 26% | 19% | 2.3%* | 16%* | 55% | 10% | 18% |
| Testing permits and sandboxes | 17% | 12% | 22% | 6.9%* | 7.4% | 6.2% | 24% | 12%* | 4.3% | 3.7%* | 0% | 5.3%* | 25% | 4.2%* | 18% |
| Incident reporting and data recorders | 11% | 14% | 15% | 14%* | 8.1% | 5.5% | 14% | 21% | 11% | 2.5%* | 0% | 5.3%* | 18% | 2.1%* | 4.5%* |
| Mandatory insurance | 4.5% | 5.4% | 2.1% | 0% | 1.5%* | 6.2% | 5.7% | 8.3%* | 0.9%* | 0% | 0% | 0% | 0% | 2.1%* | 4.5%* |
| Impact assessment and audit | 26% | 36% | 30% | 52% | 37% | 19% | 46% | 58% | 53% | 42% | 12% | 47% | 48% | 12% | 18% |
| Public procurement conditions | 8.4% | 3.3% | 5.6% | 14%* | 4.4% | 1.6% | 11% | 4.2%* | 10% | 7.4% | 2.3%* | 11%* | 10%* | 2.1%* | 0% |
| Capable regulators and enforcement | 23% | 27% | 39% | 6.9%* | 12% | 13% | 41% | 29% | 40% | 35% | 7.0%* | 47% | 32% | 17% | 27% |

Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). * fewer than 5 sources.

## Region by principle

**Table S4a. Principles by World Bank region: Human dignity, ethics and the human-machine relationship**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Respect for human dignity | 7.0% | 5.2% | 8.2% | 17% | 17% | 13% | 9.3% | 12% | 12% |
| Respect for human rights | 17% | 14% | 13% | 53% | 36% | 37% | 21% | 38% | 18% |
| Human-centered AI serving humanity | 23% | 16% | 31% | 36% | 34% | 41% | 32% | 43% | 42% |
| Well-being before profit and efficiency | 2.6% | 2.0% | 3.5% | 1.9% | 3.9% | 3.9% | 2.3% | 5.4% | 8.0% |
| Preserve human autonomy | 10% | 9.6% | 8.0% | 27% | 13% | 5.7% | 11% | 13% | 12% |
| Responsible and ethical AI | 41% | 34% | 43% | 47% | 50% | 66% | 47% | 65% | 67% |
| Ethics built into machine behavior | 5.8% | 4.3% | 5.8% | 3.5% | 2.2% | 1.1%* | 7.4% | 3.0% | 14% |
| No legal personhood for AI | 4.0% | 1.6% | 3.7% | 1.4% | 1.7% | 1.4%* | 7.8% | 2.4%* | 6.8% |
| Moral consideration for robots | 1.4% | 1.2% | 1.4% | 0% | 0.5%* | 0% | 2.3% | 0% | 4.5%* |
| Honest, respectful social robots | 4.1% | 2.8% | 2.3% | 1.9% | 1.5% | 0.4%* | 2.3% | 0% | 2.3%* |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4b. Principles by World Bank region: Safety of people and reliability of machines**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Safe and robust AI | 41% | 35% | 41% | 44% | 27% | 36% | 37% | 35% | 41% |
| Prevent catastrophic AI risks | 5.8% | 5.9% | 6.6% | 8.6% | 1.7% | 4.3% | 4.3% | 1.8%* | 9.1% |
| Prevent misuse and malicious use | 10% | 17% | 19% | 21% | 17% | 16% | 13% | 18% | 12% |
| Physical safety of people near machines | 5.2% | 5.8% | 7.6% | 11% | 3.6% | 1.4%* | 3.1% | 1.2%* | 5.7% |
| Fail-safe fallback to safe state | 4.1% | 6.3% | 6.5% | 7.3% | 1.9% | 5.0% | 3.1% | 3.6% | 5.7% |
| Emergency stop | 4.2% | 3.9% | 6.6% | 7.7% | 4.9% | 6.8% | 8.5% | 3.6% | 5.7% |
| Operate within defined conditions | 7.0% | 9.0% | 12% | 5.2% | 5.6% | 7.9% | 6.2% | 4.8% | 6.8% |
| Safety of self-learning machines | 4.5% | 4.4% | 7.0% | 9.3% | 1.0%* | 6.8% | 5.0% | 1.2%* | 3.4%* |
| Automated vehicles safer than human drivers | 3.2% | 6.6% | 3.5% | 4.7% | 0.7%* | 1.8% | 1.6%* | 0.6%* | 4.5%* |
| Safety and precaution before deployment | 7.4% | 10% | 9.5% | 9.1% | 5.8% | 5.7% | 2.7% | 7.2% | 5.7% |
| Priority for vulnerable road users | 0.8% | 2.7% | 1.4% | 2.8% | 0% | 1.1%* | 0.4%* | 0.6%* | 1.1%* |
| Drones must not endanger people | 1.9% | 3.6% | 4.8% | 5.8% | 3.9% | 0% | 2.7% | 6.0% | 3.4%* |
| Cybersecurity of AI and machines | 22% | 18% | 26% | 42% | 19% | 20% | 25% | 32% | 32% |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4c. Principles by World Bank region: Human control and oversight**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Human oversight of AI systems | 23% | 18% | 21% | 30% | 21% | 17% | 23% | 21% | 30% |
| Human-in-command of technology | 6.4% | 3.6% | 6.1% | 13% | 6.3% | 7.9% | 10% | 7.2% | 14% |
| Human makes the final decision | 16% | 9.3% | 12% | 18% | 13% | 7.9% | 16% | 13% | 14% |
| Right to a human alternative | 2.9% | 1.7% | 2.7% | 6.5% | 2.7% | 1.1%* | 3.1% | 1.8%* | 1.1%* |
| Calibrated trust, no overreliance | 14% | 11% | 12% | 7.2% | 5.8% | 8.9% | 11% | 7.2% | 10% |
| Human can take back control | 3.8% | 5.0% | 5.7% | 6.8% | 2.2% | 3.2% | 2.7% | 3.6% | 8.0% |
| Human operator on board | 1.4% | 3.1% | 2.4% | 0.3%* | 1.2% | 1.8% | 0.4%* | 2.4%* | 0% |
| Clinicians keep final judgment | 1.7% | 1.7% | 1.8% | 1.9% | 1.9% | 0.7%* | 3.5% | 0.6%* | 6.8% |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4d. Principles by World Bank region: Accountability, liability and redress**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Clear accountability for AI outcomes | 25% | 26% | 34% | 32% | 28% | 30% | 37% | 47% | 52% |
| Responsibility stays with humans | 14% | 7.0% | 13% | 8.7% | 17% | 11% | 19% | 11% | 15% |
| Clear liability for AI harms | 6.1% | 6.2% | 7.7% | 13% | 8.5% | 3.6% | 15% | 7.8% | 23% |
| Liability for autonomous machine harms | 6.1% | 5.4% | 6.8% | 5.2% | 3.4% | 0.7%* | 12% | 3.0% | 14% |
| Redress and compensation for harm | 7.8% | 12% | 11% | 27% | 12% | 14% | 16% | 20% | 22% |
| Right to contest and human review | 7.0% | 6.2% | 5.5% | 16% | 11% | 6.1% | 8.9% | 10% | 11% |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4e. Principles by World Bank region: Transparency and explainability**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Transparency about AI systems | 29% | 27% | 29% | 43% | 32% | 32% | 35% | 43% | 44% |
| Explainable AI decisions | 17% | 16% | 15% | 23% | 22% | 21% | 26% | 21% | 31% |
| Traceable and auditable operation | 13% | 15% | 22% | 25% | 16% | 12% | 17% | 16% | 20% |
| Disclose AI interaction and content | 7.2% | 15% | 12% | 28% | 14% | 5.4% | 12% | 6.6% | 9.1% |
| Honest information on automation limits | 10% | 13% | 12% | 19% | 5.8% | 7.1% | 10% | 7.2% | 18% |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4f. Principles by World Bank region: Fairness, inclusion and non-discrimination**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Non-discrimination and bias prevention | 25% | 23% | 22% | 37% | 31% | 35% | 32% | 35% | 47% |
| Gender equality and diversity | 6.0% | 4.6% | 4.3% | 23% | 14% | 28% | 5.8% | 18% | 2.3%* |
| Equitable access, no one left behind | 14% | 11% | 16% | 27% | 28% | 44% | 18% | 43% | 35% |
| Fair sharing of AI benefits | 8.8% | 8.2% | 12% | 14% | 20% | 29% | 14% | 35% | 25% |
| Accessibility for disabled people | 3.9% | 4.9% | 3.0% | 14% | 8.0% | 6.1% | 1.9% | 12% | 4.5%* |
| Accessible automated vehicles | 1.3% | 1.6% | 0.6% | 1.7% | 0.7%* | 0% | 0.4%* | 0% | 1.1%* |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4g. Principles by World Bank region: Privacy, data and surveillance**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Protect privacy and personal data | 31% | 28% | 35% | 48% | 36% | 36% | 45% | 52% | 50% |
| Consent and data subject rights | 8.4% | 11% | 12% | 20% | 18% | 11% | 16% | 26% | 14% |
| Data minimization and privacy by design | 13% | 13% | 12% | 18% | 13% | 8.9% | 15% | 17% | 9.1% |
| Privacy around robots, vehicles and drones | 4.3% | 6.3% | 5.7% | 8.2% | 2.9% | 1.4%* | 3.1% | 4.2% | 4.5%* |
| Ban mass surveillance and emotion recognition | 1.3% | 1.8% | 0.4%* | 13% | 3.6% | 2.1% | 1.2%* | 0.6%* | 1.1%* |
| Authorized, proportionate biometric surveillance | 1.4% | 3.8% | 1.5% | 13% | 5.8% | 0.7%* | 1.9% | 9.6% | 3.4%* |
| Data governed for public benefit | 10% | 7.5% | 13% | 22% | 14% | 23% | 17% | 26% | 11% |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4h. Principles by World Bank region: Work and economic justice**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Augment, not replace, workers | 12% | 9.8% | 12% | 9.3% | 9.0% | 7.1% | 12% | 14% | 17% |
| Just transition for displaced workers | 6.3% | 5.3% | 8.1% | 12% | 9.0% | 10% | 8.9% | 14% | 14% |
| Protect jobs against automation | 0.8% | 1.1% | 1.0% | 0.7%* | 2.7% | 0.7%* | 1.2%* | 4.8% | 5.7% |
| Workers share automation gains | 0.5% | 1.4% | 1.3% | 1.4% | 0.2%* | 1.1%* | 0% | 1.8%* | 1.1%* |
| Worker consultation on workplace AI | 2.4% | 1.7% | 1.8% | 12% | 1.2% | 5.4% | 0% | 1.8%* | 0% |
| Collective bargaining over technology | 0.2%* | 0.9% | 0.4%* | 4.0% | 0.7%* | 0.7%* | 0% | 0% | 0% |
| Worker data rights and monitoring limits | 1.1% | 1.2% | 1.1% | 5.9% | 0.5%* | 1.1%* | 0% | 0% | 2.3%* |
| Workers' rights under algorithmic management | 0.5% | 1.0% | 1.4% | 6.6% | 2.2% | 2.1% | 0% | 0% | 2.3%* |
| Occupational safety under automation | 4.9% | 4.9% | 4.6% | 7.7% | 1.2% | 4.3% | 1.2%* | 2.4%* | 10% |
| Labor standards across AI value chain | 0.1%* | 0.1%* | 0% | 0.3%* | 0% | 1.1%* | 0% | 0.6%* | 0% |
| Creators' rights and human authorship | 3.0% | 3.9% | 6.8% | 6.6% | 5.8% | 2.9% | 4.7% | 2.4%* | 2.3%* |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4i. Principles by World Bank region: Care, education and protected groups**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Right to human contact in care | 3.3% | 1.2% | 2.4% | 1.7% | 0.5%* | 0.7%* | 2.7% | 1.2%* | 3.4%* |
| Dignity and consent of care recipients | 2.9% | 1.6% | 2.7% | 0.7%* | 1.2% | 1.1%* | 2.3% | 0% | 9.1% |
| Evidence-based medical AI and robotics | 3.1% | 4.6% | 3.0% | 2.8% | 1.2% | 2.1% | 3.5% | 3.0% | 5.7% |
| Special protection for children | 3.4% | 7.5% | 4.9% | 16% | 10% | 7.9% | 3.5% | 8.4% | 8.0% |
| No sexual abuse imagery or deepfakes | 1.3% | 7.0% | 1.8% | 5.4% | 5.3% | 0.7%* | 0.4%* | 0.6%* | 4.5%* |
| AI supports, not replaces, teachers | 1.5% | 1.1% | 1.1% | 0.9% | 1.9% | 2.9% | 1.9% | 3.6% | 1.1%* |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4j. Principles by World Bank region: Peace, security and the use of force**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Meaningful human control over force | 4.9% | 2.6% | 3.7% | 3.8% | 6.8% | 11% | 5.0% | 2.4%* | 4.5%* |
| No machine decision to kill | 1.8% | 0.6% | 1.3% | 1.6% | 4.9% | 6.4% | 2.7% | 1.8%* | 2.3%* |
| Ban fully autonomous weapons | 1.5% | 0.9% | 0.9% | 1.9% | 3.6% | 2.9% | 1.2%* | 0% | 0% |
| Prohibit unpredictable or anti-personnel weapons | 2.3% | 0.9% | 2.0% | 1.4% | 3.9% | 8.6% | 1.6%* | 1.8%* | 2.3%* |
| Compliance with international humanitarian law | 4.8% | 2.2% | 3.7% | 5.6% | 6.1% | 11% | 5.0% | 3.0% | 4.5%* |
| Binding autonomous weapons treaty | 1.9% | 1.0% | 1.6% | 1.0% | 5.6% | 5.0% | 2.7% | 2.4%* | 1.1%* |
| International arms control of military AI | 4.2% | 1.6% | 4.2% | 3.8% | 4.6% | 7.5% | 5.8% | 2.4%* | 4.5%* |
| Technology for peace, not war | 0.7% | 0% | 1.3% | 0.9% | 2.4% | 2.1% | 2.7% | 0.6%* | 0% |
| Responsible, accountable military AI | 4.1% | 2.5% | 2.5% | 2.8% | 5.6% | 9.3% | 2.7% | 3.0% | 3.4%* |
| Military advantage from AI and robots | 7.0% | 7.0% | 3.7% | 4.4% | 0.2%* | 1.1%* | 5.4% | 1.8%* | 3.4%* |
| No armed police or civilian robots | 0.3% | 1.7% | 0.5%* | 0.3%* | 0.5%* | 0.7%* | 0.4%* | 0% | 1.1%* |
| National security | 11% | 14% | 12% | 17% | 6.6% | 4.3% | 13% | 19% | 10% |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4k. Principles by World Bank region: Democracy, participation and who decides**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Multi-stakeholder governance | 24% | 23% | 30% | 43% | 34% | 47% | 24% | 47% | 34% |
| Public participation and deliberation | 10% | 13% | 8.6% | 16% | 23% | 18% | 9.7% | 27% | 9.1% |
| Participatory co-design with affected people | 7.5% | 6.2% | 5.7% | 7.2% | 4.1% | 9.6% | 4.7% | 9.0% | 4.5%* |
| Protect democracy and information integrity | 6.6% | 8.5% | 7.4% | 25% | 12% | 12% | 6.2% | 9.6% | 11% |
| Curb concentrated tech power | 2.9% | 3.1% | 3.7% | 9.6% | 3.6% | 5.7% | 3.5% | 3.6% | 3.4%* |
| Lawful, transparent government AI | 5.0% | 6.4% | 4.7% | 4.7% | 12% | 7.5% | 3.9% | 6.6% | 2.3%* |
| Public trust in AI | 16% | 13% | 15% | 26% | 9.7% | 18% | 12% | 28% | 12% |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4l. Principles by World Bank region: Sovereignty, global justice and plural worldviews**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| National technological and data sovereignty | 10% | 11% | 15% | 26% | 15% | 17% | 17% | 31% | 18% |
| Global South voice and equity | 1.4% | 1.5% | 4.6% | 1.4% | 5.8% | 19% | 5.0% | 24% | 3.4%* |
| International cooperation and harmonization | 22% | 19% | 31% | 44% | 30% | 54% | 26% | 48% | 26% |
| Indigenous data sovereignty | 0.1%* | 1.4% | 1.5% | 0% | 0% | 1.4%* | 0% | 1.2%* | 0% |
| Free, prior and informed consent | 0.1%* | 0.1%* | 0.1%* | 0% | 0% | 0.7%* | 0.4%* | 1.2%* | 0% |
| Indigenous participation and treaty partnership | 0.1%* | 2.0% | 2.4% | 0% | 0% | 1.1%* | 0% | 0.6%* | 0% |
| Culturally grounded AI and ethics | 4.1% | 3.4% | 8.6% | 2.1% | 6.3% | 23% | 13% | 26% | 16% |
| Religious ministry stays human | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.6%* | 0% |
| AI use faithful to religious teaching | 0.2%* | 0% | 1.6% | 0% | 0% | 0.4%* | 3.5% | 1.2%* | 0% |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4m. Principles by World Bank region: Environment and sustainable development**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Minimize environmental footprint | 9.6% | 7.7% | 10% | 31% | 15% | 17% | 11% | 22% | 9.1% |
| AI for sustainable development | 9.3% | 5.8% | 11% | 26% | 20% | 32% | 22% | 34% | 15% |
| Automated mobility for public benefit | 2.7% | 2.3% | 2.8% | 3.3% | 0.7%* | 0.4%* | 1.6%* | 1.8%* | 3.4%* |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4n. Principles by World Bank region: Innovation, knowledge, skills and public goals**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Promote innovation and competitiveness | 44% | 40% | 52% | 68% | 52% | 57% | 56% | 66% | 52% |
| Balance innovation and protection | 33% | 32% | 41% | 51% | 35% | 45% | 41% | 65% | 51% |
| Promote robotics, drone and AV industries | 11% | 15% | 20% | 18% | 4.1% | 4.3% | 8.9% | 6.6% | 9.1% |
| AI to improve public services | 27% | 14% | 20% | 23% | 37% | 28% | 30% | 38% | 26% |
| AI literacy and lifelong skills | 28% | 21% | 34% | 43% | 43% | 56% | 43% | 57% | 44% |
| Open science and open source | 5.9% | 4.8% | 8.9% | 12% | 6.8% | 9.3% | 8.5% | 9.6% | 8.0% |
| Research integrity and professional ethics | 8.4% | 7.3% | 8.0% | 12% | 5.8% | 8.2% | 8.1% | 7.8% | 12% |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4o. Principles by World Bank region: Regulatory approach and legal frameworks**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Risk-tiered regulation | 12% | 13% | 20% | 38% | 19% | 12% | 15% | 22% | 19% |
| Prohibit unacceptable AI practices | 2.9% | 5.8% | 3.4% | 18% | 9.5% | 4.6% | 4.7% | 3.6% | 3.4%* |
| Binding law over self-regulation | 6.0% | 7.5% | 9.1% | 27% | 12% | 7.9% | 13% | 21% | 12% |
| Innovation-friendly, proportionate regulation | 13% | 14% | 20% | 42% | 15% | 15% | 16% | 17% | 12% |
| Adapt law to new technology | 19% | 16% | 22% | 36% | 15% | 24% | 26% | 32% | 33% |
| Dedicated law for autonomous machines | 8.1% | 10% | 7.9% | 10% | 3.4% | 3.2% | 12% | 6.0% | 14% |
| Uniform national rules | 0.6% | 7.0% | 0.8% | 20% | 2.4% | 0% | 1.2%* | 1.2%* | 2.3%* |
| Preserve state and local authority | 0.5% | 3.1% | 0.6% | 2.3% | 0.7%* | 0.4%* | 0% | 1.2%* | 0% |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

**Table S4p. Principles by World Bank region: Assurance and enforcement mechanisms**

| Principle | Europe & Central Asia (1,805) | North America (813) | East Asia & Pacific (789) | European Union (body) (572) | Latin America & Caribbean (412) | International (280) | Middle East, North Africa, Afghanistan & Pakistan (258) | Sub-Saharan Africa (167) | South Asia (88) |
|---|---|---|---|---|---|---|---|---|---|
| Authorization, licensing and registration | 8.9% | 17% | 17% | 22% | 12% | 5.7% | 14% | 19% | 17% |
| Technical standards | 19% | 21% | 30% | 46% | 17% | 22% | 21% | 26% | 25% |
| Certification and conformity assessment | 9.7% | 8.4% | 12% | 34% | 7.3% | 7.9% | 8.9% | 11% | 11% |
| Lifecycle testing and monitoring | 30% | 31% | 31% | 35% | 16% | 19% | 21% | 17% | 27% |
| Testing permits and sandboxes | 13% | 12% | 15% | 27% | 10% | 12% | 12% | 14% | 10% |
| Incident reporting and data recorders | 7.0% | 12% | 14% | 17% | 8.0% | 10% | 9.3% | 10% | 11% |
| Mandatory insurance | 2.9% | 6.6% | 5.5% | 3.8% | 2.9% | 0.4%* | 8.5% | 4.8% | 10% |
| Impact assessment and audit | 26% | 23% | 29% | 34% | 25% | 26% | 22% | 34% | 22% |
| Public procurement conditions | 5.5% | 7.3% | 6.2% | 5.8% | 4.9% | 5.7% | 5.4% | 9.0% | 1.1%* |
| Capable regulators and enforcement | 14% | 23% | 23% | 46% | 26% | 29% | 22% | 41% | 25% |

Share of the region's normative main-corpus sources (n in the column head). * fewer than 5 sources.

## Type by principle

**Table S5a. Principles by kind of physical AI: Human dignity, ethics and the human-machine relationship**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Respect for human dignity | 18% | 15% | 7.6% | 17% | 26% | 11% | 26% | 17% | 20% | 11% | 6.2% | 19% | 14% | 22% | 11% | 0% | 5.0%* | 7.4%* |
| Respect for human rights | 24% | 23% | 18% | 32% | 21% | 15% | 16% | 19% | 23% | 12% | 10% | 31% | 8.9% | 24% | 18% | 3.1%* | 5.0%* | 35% |
| Human-centered AI serving humanity | 40% | 33% | 19% | 22% | 62% | 38% | 52% | 43% | 48% | 44% | 45% | 38% | 43% | 51% | 53% | 22% | 38% | 28% |
| Well-being before profit and efficiency | 4.6% | 4.3% | 1.6% | 2.2% | 6.6% | 3.7% | 8.2% | 5.1% | 10% | 6.4% | 5.4% | 1.8%* | 5.9% | 6.2% | 1.5%* | 3.1%* | 5.0%* | 1.9%* |
| Preserve human autonomy | 16% | 13% | 5.9% | 5.0% | 34% | 9.0% | 33% | 15% | 23% | 16% | 10% | 17% | 21% | 21% | 9.1% | 1.6%* | 3.3%* | 7.4%* |
| Responsible and ethical AI | 50% | 41% | 27% | 45% | 69% | 37% | 64% | 51% | 60% | 48% | 42% | 45% | 55% | 49% | 55% | 30% | 45% | 33% |
| Ethics built into machine behavior | 19% | 14% | 8.2% | 13% | 25% | 11% | 21% | 20% | 14% | 13% | 7.7% | 7.1% | 26% | 6.2% | 6.1%* | 11% | 17% | 15% |
| No legal personhood for AI | 13% | 7.2% | 5.0% | 8.0% | 8.3% | 8.5% | 13% | 14% | 15% | 4.5% | 3.8% | 2.7%* | 7.9% | 3.8%* | 0% | 3.1%* | 1.7%* | 15% |
| Moral consideration for robots | 5.6% | 2.1% | 1.1% | 3.0% | 4.5% | 2.1%* | 9.8% | 12% | 1.9%* | 1.9%* | 0% | 0% | 3.0%* | 2.5%* | 1.5%* | 3.1%* | 1.7%* | 1.9%* |
| Honest, respectful social robots | 6.5% | 3.4% | 2.1% | 2.2% | 26% | 3.7% | 37% | 16% | 8.0% | 16% | 8.5% | 1.8%* | 16% | 8.8% | 3.0%* | 0% | 3.3%* | 7.4%* |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5b. Principles by kind of physical AI: Safety of people and reliability of machines**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Safe and robust AI | 48% | 49% | 32% | 38% | 51% | 38% | 33% | 35% | 61% | 37% | 42% | 50% | 48% | 57% | 45% | 36% | 42% | 37% |
| Prevent catastrophic AI risks | 11% | 8.9% | 6.4% | 9.1% | 9.5% | 5.8% | 4.9% | 7.4% | 4.9% | 3.2% | 4.6% | 9.7% | 3.0%* | 3.8%* | 0% | 3.1%* | 0% | 5.6%* |
| Prevent misuse and malicious use | 18% | 16% | 27% | 32% | 13% | 12% | 8.2% | 12% | 13% | 3.8% | 5.4% | 28% | 9.9% | 8.8% | 6.1%* | 6.2%* | 5.0%* | 30% |
| Physical safety of people near machines | 18% | 14% | 11% | 5.0% | 27% | 40% | 16% | 17% | 23% | 28% | 52% | 17% | 26% | 32% | 24% | 34% | 28% | 20% |
| Fail-safe fallback to safe state | 5.9% | 16% | 8.7% | 8.5% | 5.8% | 11% | 1.6%* | 6.2% | 5.6% | 3.2% | 14% | 8.0% | 7.9% | 7.5% | 4.5%* | 12% | 3.3%* | 3.7%* |
| Emergency stop | 7.8% | 12% | 8.0% | 16% | 9.5% | 13% | 4.9% | 8.5% | 8.0% | 2.6%* | 14% | 8.0% | 7.9% | 14% | 1.5%* | 14% | 5.0%* | 5.6%* |
| Operate within defined conditions | 5.5% | 20% | 21% | 19% | 5.4% | 12% | 0.5%* | 8.5% | 0.6%* | 7.7% | 12% | 8.0% | 9.9% | 8.8% | 6.1%* | 45% | 8.3% | 20% |
| Safety of self-learning machines | 8.9% | 13% | 4.6% | 10% | 5.8% | 6.9% | 2.7% | 11% | 8.0% | 3.2% | 7.7% | 8.0% | 11% | 5.0%* | 7.6% | 12% | 8.3% | 9.3% |
| Automated vehicles safer than human drivers | 3.0% | 29% | 2.8% | 1.7% | 2.1% | 4.8% | 0% | 1.7%* | 3.7% | 3.2% | 3.8% | 13% | 1.0%* | 3.8%* | 15% | 27% | 6.7%* | 1.9%* |
| Safety and precaution before deployment | 9.2% | 25% | 12% | 11% | 14% | 12% | 5.5% | 10% | 18% | 11% | 12% | 14% | 12% | 11% | 9.1% | 31% | 13% | 13% |
| Priority for vulnerable road users | 0.4%* | 8.7% | 0.5%* | 0.3%* | 0.4%* | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 30% | 0% | 0% |
| Drones must not endanger people | 0.6%* | 1.7% | 30% | 2.5% | 1.2%* | 0.5%* | 1.1%* | 1.1%* | 2.5%* | 0% | 0.8%* | 8.0% | 1.0%* | 2.5%* | 1.5%* | 3.1%* | 0% | 1.9%* |
| Cybersecurity of AI and machines | 28% | 42% | 29% | 26% | 25% | 26% | 14% | 20% | 27% | 22% | 28% | 45% | 23% | 34% | 44% | 38% | 28% | 30% |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5c. Principles by kind of physical AI: Human control and oversight**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Human oversight of AI systems | 24% | 31% | 27% | 33% | 29% | 19% | 17% | 20% | 38% | 16% | 22% | 37% | 20% | 19% | 24% | 39% | 28% | 28% |
| Human-in-command of technology | 16% | 13% | 11% | 21% | 14% | 7.9% | 6.6% | 11% | 15% | 5.8% | 7.7% | 19% | 3.0%* | 7.5% | 7.6% | 12% | 5.0%* | 5.6%* |
| Human makes the final decision | 14% | 11% | 9.9% | 20% | 14% | 9.0% | 8.2% | 8.0% | 22% | 8.3% | 7.7% | 20% | 5.0% | 12% | 4.5%* | 3.1%* | 6.7%* | 11% |
| Right to a human alternative | 2.5% | 2.4% | 1.4% | 0.8%* | 3.7% | 1.6%* | 5.5% | 1.7%* | 5.6% | 2.6%* | 1.5%* | 2.7%* | 2.0%* | 7.5% | 11% | 0% | 1.7%* | 0% |
| Calibrated trust, no overreliance | 12% | 11% | 7.1% | 14% | 16% | 10% | 17% | 9.1% | 20% | 9.0% | 15% | 9.7% | 15% | 11% | 6.1%* | 4.7%* | 12% | 1.9%* |
| Human can take back control | 4.7% | 20% | 12% | 5.8% | 5.8% | 4.2% | 3.3% | 2.8% | 10% | 3.8% | 6.9% | 14% | 5.9% | 8.8% | 3.0%* | 23% | 5.0%* | 1.9%* |
| Human operator on board | 0.3%* | 9.6% | 3.7% | 0% | 1.2%* | 0.5%* | 0.5%* | 1.1%* | 0.6%* | 1.3%* | 0.8%* | 5.3% | 0% | 1.2%* | 3.0%* | 12% | 1.7%* | 1.9%* |
| Clinicians keep final judgment | 1.3% | 1.4% | 1.4% | 1.1%* | 7.9% | 0% | 6.6% | 0.6%* | 27% | 3.8% | 0.8%* | 4.4% | 1.0%* | 11% | 0% | 3.1%* | 0% | 0% |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5d. Principles by kind of physical AI: Accountability, liability and redress**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Clear accountability for AI outcomes | 29% | 36% | 28% | 24% | 31% | 31% | 24% | 25% | 44% | 22% | 23% | 37% | 27% | 28% | 27% | 34% | 25% | 31% |
| Responsibility stays with humans | 22% | 20% | 18% | 45% | 19% | 14% | 21% | 20% | 31% | 12% | 9.2% | 14% | 13% | 12% | 4.5%* | 12% | 10% | 20% |
| Clear liability for AI harms | 18% | 20% | 8.0% | 7.2% | 16% | 14% | 14% | 19% | 34% | 8.3% | 10% | 12% | 14% | 20% | 20% | 11% | 10% | 7.4%* |
| Liability for autonomous machine harms | 17% | 28% | 13% | 7.4% | 17% | 17% | 13% | 19% | 36% | 15% | 13% | 9.7% | 19% | 16% | 18% | 34% | 20% | 13% |
| Redress and compensation for harm | 16% | 20% | 12% | 8.3% | 10% | 13% | 6.0% | 10% | 22% | 8.3% | 4.6% | 14% | 4.0%* | 12% | 18% | 7.8% | 8.3% | 7.4%* |
| Right to contest and human review | 5.9% | 7.7% | 3.5% | 3.0% | 5.4% | 4.8% | 3.8% | 4.0% | 6.2% | 1.3%* | 1.5%* | 9.7% | 2.0%* | 7.5% | 9.1% | 1.6%* | 1.7%* | 0% |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5e. Principles by kind of physical AI: Transparency and explainability**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Transparency about AI systems | 30% | 35% | 19% | 22% | 33% | 21% | 26% | 23% | 34% | 26% | 26% | 35% | 31% | 21% | 30% | 17% | 20% | 26% |
| Explainable AI decisions | 23% | 22% | 13% | 22% | 27% | 14% | 17% | 14% | 30% | 15% | 21% | 26% | 23% | 19% | 23% | 12% | 15% | 17% |
| Traceable and auditable operation | 20% | 25% | 20% | 15% | 16% | 17% | 11% | 11% | 19% | 11% | 17% | 19% | 17% | 10% | 17% | 33% | 18% | 15% |
| Disclose AI interaction and content | 10% | 11% | 3.4% | 3.3% | 8.7% | 4.8% | 7.6% | 5.1% | 6.8% | 1.3%* | 2.3%* | 12% | 4.0%* | 8.8% | 11% | 1.6%* | 0% | 1.9%* |
| Honest information on automation limits | 12% | 23% | 12% | 7.2% | 17% | 15% | 12% | 9.1% | 22% | 7.7% | 20% | 19% | 15% | 20% | 23% | 14% | 15% | 11% |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5f. Principles by kind of physical AI: Fairness, inclusion and non-discrimination**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Non-discrimination and bias prevention | 25% | 26% | 14% | 26% | 29% | 13% | 21% | 15% | 33% | 19% | 17% | 28% | 17% | 32% | 20% | 12% | 8.3% | 20% |
| Gender equality and diversity | 11% | 12% | 5.5% | 6.6% | 12% | 9.0% | 10% | 9.1% | 3.1% | 5.1% | 9.2% | 20% | 2.0%* | 15% | 15% | 1.6%* | 6.7%* | 7.4%* |
| Equitable access, no one left behind | 15% | 18% | 9.2% | 6.6% | 25% | 12% | 20% | 14% | 31% | 15% | 11% | 22% | 7.9% | 30% | 35% | 14% | 13% | 1.9%* |
| Fair sharing of AI benefits | 15% | 15% | 7.1% | 6.3% | 16% | 16% | 7.1% | 5.7% | 17% | 9.0% | 14% | 19% | 5.0% | 18% | 27% | 9.4% | 13% | 3.7%* |
| Accessibility for disabled people | 5.9% | 7.4% | 2.8% | 1.1%* | 9.9% | 3.7% | 7.1% | 1.7%* | 4.3% | 5.1% | 4.6% | 6.2% | 5.0% | 16% | 15% | 11% | 1.7%* | 3.7%* |
| Accessible automated vehicles | 0.7% | 8.7% | 0.9% | 0.3%* | 1.7%* | 0% | 1.1%* | 0% | 1.2%* | 0.6%* | 0.8%* | 5.3% | 0% | 2.5%* | 1.5%* | 3.1%* | 1.7%* | 0% |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5g. Principles by kind of physical AI: Privacy, data and surveillance**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Protect privacy and personal data | 28% | 36% | 24% | 16% | 38% | 19% | 32% | 22% | 43% | 32% | 19% | 30% | 30% | 34% | 33% | 25% | 15% | 22% |
| Consent and data subject rights | 11% | 14% | 6.4% | 5.0% | 18% | 9.5% | 19% | 10% | 17% | 14% | 8.5% | 12% | 17% | 18% | 17% | 6.2%* | 5.0%* | 11% |
| Data minimization and privacy by design | 7.5% | 13% | 6.9% | 3.3% | 11% | 6.3% | 9.8% | 4.5% | 13% | 11% | 5.4% | 9.7% | 9.9% | 7.5% | 11% | 6.2%* | 6.7%* | 11% |
| Privacy around robots, vehicles and drones | 5.6% | 14% | 18% | 3.3% | 20% | 7.9% | 23% | 8.5% | 9.9% | 17% | 12% | 7.1% | 25% | 19% | 14% | 16% | 17% | 15% |
| Ban mass surveillance and emotion recognition | 4.6% | 5.1% | 2.1% | 1.4% | 4.1% | 2.1%* | 0.5%* | 1.1%* | 1.9%* | 0.6%* | 0.8%* | 9.7% | 0% | 0% | 0% | 0% | 0% | 3.7%* |
| Authorized, proportionate biometric surveillance | 5.2% | 6.3% | 6.2% | 3.0% | 4.1% | 2.6% | 0.5%* | 2.8% | 1.2%* | 0.6%* | 0% | 12% | 0% | 1.2%* | 0% | 3.1%* | 0% | 9.3% |
| Data governed for public benefit | 11% | 18% | 8.7% | 5.0% | 9.1% | 11% | 4.4% | 9.7% | 9.9% | 7.1% | 7.7% | 19% | 6.9% | 8.8% | 32% | 16% | 12% | 9.3% |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5h. Principles by kind of physical AI: Work and economic justice**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Augment, not replace, workers | 17% | 12% | 11% | 8.8% | 24% | 22% | 13% | 14% | 31% | 21% | 35% | 17% | 13% | 32% | 39% | 7.8% | 30% | 19% |
| Just transition for displaced workers | 14% | 16% | 8.5% | 6.6% | 11% | 22% | 3.8% | 6.2% | 12% | 9.6% | 18% | 17% | 9.9% | 20% | 42% | 11% | 25% | 11% |
| Protect jobs against automation | 2.7% | 2.1% | 1.2% | 0.6%* | 1.7%* | 5.8% | 0.5%* | 1.1%* | 3.1% | 1.3%* | 3.1%* | 0.9%* | 1.0%* | 0% | 3.0%* | 3.1%* | 5.0%* | 0% |
| Workers share automation gains | 2.8% | 1.9% | 1.2% | 1.1%* | 1.2%* | 3.7% | 0% | 0% | 1.2%* | 0% | 3.1%* | 2.7%* | 0% | 0% | 1.5%* | 1.6%* | 1.7%* | 0% |
| Worker consultation on workplace AI | 5.8% | 5.0% | 2.5% | 1.4% | 3.7% | 9.5% | 2.2%* | 2.8% | 1.9%* | 2.6%* | 17% | 6.2% | 4.0%* | 18% | 7.6% | 1.6%* | 5.0%* | 1.9%* |
| Collective bargaining over technology | 1.2% | 1.5% | 0.5%* | 0.6%* | 1.2%* | 1.6%* | 0% | 0% | 0% | 0% | 0.8%* | 3.5%* | 0% | 0% | 0% | 0% | 0% | 0% |
| Worker data rights and monitoring limits | 3.2% | 2.9% | 1.1% | 0.3%* | 3.3% | 6.3% | 1.1%* | 0% | 1.2%* | 0.6%* | 8.5% | 3.5%* | 0% | 1.2%* | 0% | 0% | 1.7%* | 1.9%* |
| Workers' rights under algorithmic management | 2.7% | 2.2% | 0.7%* | 0.6%* | 1.7%* | 3.2% | 0% | 0.6%* | 0.6%* | 0% | 3.8% | 4.4% | 0% | 2.5%* | 0% | 0% | 1.7%* | 0% |
| Occupational safety under automation | 13% | 8.2% | 10% | 4.7% | 12% | 36% | 8.7% | 10% | 14% | 14% | 48% | 16% | 13% | 36% | 45% | 6.2%* | 37% | 28% |
| Labor standards across AI value chain | 0.6%* | 0.2%* | 0.5%* | 0% | 0.4%* | 0.5%* | 1.1%* | 1.1%* | 0% | 0% | 2.3%* | 0% | 1.0%* | 2.5%* | 0% | 0% | 0% | 1.9%* |
| Creators' rights and human authorship | 1.6% | 1.9% | 0.5%* | 0.6%* | 0% | 0.5%* | 0.5%* | 0% | 1.2%* | 1.3%* | 2.3%* | 0% | 1.0%* | 0% | 0% | 0% | 0% | 1.9%* |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5i. Principles by kind of physical AI: Care, education and protected groups**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Right to human contact in care | 3.0% | 2.7% | 1.9% | 1.9% | 26% | 2.1%* | 24% | 4.5% | 15% | 10% | 2.3%* | 4.4% | 9.9% | 19% | 6.1%* | 3.1%* | 5.0%* | 3.7%* |
| Dignity and consent of care recipients | 2.2% | 2.1% | 1.8% | 0.8%* | 25% | 2.6% | 21% | 5.1% | 25% | 12% | 3.8% | 2.7%* | 13% | 21% | 7.6% | 4.7%* | 5.0%* | 1.9%* |
| Evidence-based medical AI and robotics | 2.2% | 2.2% | 1.6% | 1.1%* | 9.9% | 1.1%* | 9.3% | 3.4% | 30% | 5.8% | 3.1%* | 6.2% | 2.0%* | 22% | 4.5%* | 3.1%* | 3.3%* | 0% |
| Special protection for children | 7.4% | 7.0% | 2.5% | 2.5% | 7.9% | 5.8% | 9.3% | 2.8% | 3.1% | 1.9%* | 1.5%* | 11% | 5.9% | 3.8%* | 3.0%* | 0% | 1.7%* | 5.6%* |
| No sexual abuse imagery or deepfakes | 1.9% | 0.7%* | 0.5%* | 0.6%* | 0% | 1.6%* | 3.8% | 1.7%* | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| AI supports, not replaces, teachers | 0.7% | 0.7%* | 0.4%* | 0.3%* | 1.2%* | 0.5%* | 2.7% | 3.4% | 1.9%* | 1.3%* | 0.8%* | 1.8%* | 2.0%* | 1.2%* | 1.5%* | 0% | 3.3%* | 1.9%* |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5j. Principles by kind of physical AI: Peace, security and the use of force**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Meaningful human control over force | 6.4% | 4.1% | 13% | 60% | 3.3% | 1.6%* | 1.1%* | 1.7%* | 2.5%* | 0.6%* | 0.8%* | 11% | 1.0%* | 2.5%* | 0% | 0% | 0% | 13% |
| No machine decision to kill | 3.0% | 1.7% | 6.6% | 28% | 1.2%* | 0.5%* | 1.1%* | 1.1%* | 1.2%* | 0% | 0.8%* | 2.7%* | 0% | 0% | 0% | 0% | 0% | 11% |
| Ban fully autonomous weapons | 1.9% | 1.0% | 5.0% | 18% | 0% | 0.5%* | 0.5%* | 0% | 1.2%* | 0.6%* | 0.8%* | 5.3% | 0% | 0% | 0% | 0% | 0% | 7.4%* |
| Prohibit unpredictable or anti-personnel weapons | 1.9% | 0.5%* | 4.1% | 32% | 0% | 0% | 0% | 0.6%* | 0% | 0% | 0% | 2.7%* | 0% | 1.2%* | 0% | 0% | 0% | 3.7%* |
| Compliance with international humanitarian law | 7.2% | 4.5% | 12% | 61% | 3.3% | 0.5%* | 1.1%* | 0% | 2.5%* | 0% | 0.8%* | 15% | 1.0%* | 2.5%* | 0% | 0% | 0% | 9.3% |
| Binding autonomous weapons treaty | 1.8% | 1.0% | 5.1% | 28% | 0% | 0.5%* | 0.5%* | 0.6%* | 1.9%* | 0% | 0% | 4.4% | 0% | 1.2%* | 0% | 0% | 0% | 1.9%* |
| International arms control of military AI | 4.4% | 2.7% | 8.5% | 48% | 1.7%* | 1.1%* | 0.5%* | 2.3%* | 1.9%* | 0% | 1.5%* | 12% | 0% | 1.2%* | 1.5%* | 1.6%* | 0% | 5.6%* |
| Technology for peace, not war | 1.6% | 1.4% | 1.6% | 5.5% | 0% | 0.5%* | 0.5%* | 0.6%* | 1.9%* | 0% | 0.8%* | 2.7%* | 0% | 0% | 1.5%* | 0% | 0% | 0% |
| Responsible, accountable military AI | 4.7% | 3.1% | 10% | 48% | 1.7%* | 1.6%* | 0.5%* | 1.1%* | 2.5%* | 0% | 0% | 8.8% | 0% | 0% | 0% | 1.6%* | 0% | 5.6%* |
| Military advantage from AI and robots | 9.2% | 7.7% | 20% | 28% | 1.2%* | 6.3% | 0.5%* | 4.0% | 3.7% | 1.9%* | 4.6% | 35% | 2.0%* | 3.8%* | 14% | 3.1%* | 6.7%* | 11% |
| No armed police or civilian robots | 1.5% | 1.0% | 3.9% | 2.2% | 1.7%* | 0.5%* | 1.6%* | 2.3%* | 1.9%* | 0.6%* | 0% | 1.8%* | 2.0%* | 2.5%* | 0% | 0% | 0% | 13% |
| National security | 13% | 13% | 30% | 22% | 5.8% | 10% | 1.6%* | 9.7% | 8.0% | 5.8% | 7.7% | 43% | 5.0% | 6.2% | 23% | 3.1%* | 15% | 24% |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5k. Principles by kind of physical AI: Democracy, participation and who decides**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Multi-stakeholder governance | 28% | 40% | 26% | 27% | 37% | 32% | 21% | 22% | 35% | 28% | 30% | 46% | 22% | 36% | 58% | 28% | 42% | 31% |
| Public participation and deliberation | 8.9% | 14% | 9.8% | 5.2% | 14% | 7.4% | 8.7% | 7.4% | 7.4% | 5.8% | 7.7% | 12% | 6.9% | 14% | 18% | 12% | 6.7%* | 7.4%* |
| Participatory co-design with affected people | 5.8% | 5.7% | 5.5% | 3.0% | 27% | 8.5% | 23% | 9.1% | 7.4% | 12% | 15% | 8.0% | 16% | 20% | 21% | 9.4% | 8.3% | 9.3% |
| Protect democracy and information integrity | 10% | 11% | 7.3% | 7.2% | 5.8% | 6.3% | 1.1%* | 4.0% | 6.2% | 1.3%* | 1.5%* | 19% | 3.0%* | 0% | 7.6% | 1.6%* | 1.7%* | 7.4%* |
| Curb concentrated tech power | 2.1% | 3.6% | 2.5% | 2.8% | 2.1% | 2.1%* | 1.1%* | 2.3%* | 2.5%* | 0.6%* | 3.1%* | 6.2% | 0% | 0% | 3.0%* | 3.1%* | 1.7%* | 3.7%* |
| Lawful, transparent government AI | 3.1% | 3.1% | 4.3% | 3.0% | 0.4%* | 2.1%* | 0.5%* | 1.1%* | 1.2%* | 0% | 1.5%* | 6.2% | 0% | 1.2%* | 3.0%* | 1.6%* | 3.3%* | 5.6%* |
| Public trust in AI | 16% | 24% | 12% | 6.3% | 17% | 12% | 6.6% | 10% | 15% | 19% | 16% | 21% | 7.9% | 14% | 32% | 20% | 22% | 15% |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5l. Principles by kind of physical AI: Sovereignty, global justice and plural worldviews**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| National technological and data sovereignty | 16% | 17% | 17% | 15% | 11% | 20% | 3.8% | 18% | 14% | 13% | 13% | 31% | 13% | 19% | 35% | 11% | 40% | 26% |
| Global South voice and equity | 2.5% | 2.7% | 1.9% | 5.5% | 2.1% | 1.6%* | 0.5%* | 1.1%* | 3.7% | 0.6%* | 2.3%* | 2.7%* | 1.0%* | 1.2%* | 1.5%* | 0% | 1.7%* | 1.9%* |
| International cooperation and harmonization | 26% | 38% | 31% | 49% | 19% | 29% | 9.3% | 19% | 27% | 16% | 22% | 48% | 12% | 24% | 48% | 25% | 28% | 24% |
| Indigenous data sovereignty | 0.6%* | 0% | 0.4%* | 0% | 0% | 0.5%* | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| Free, prior and informed consent | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| Indigenous participation and treaty partnership | 0.6%* | 0.2%* | 1.1% | 0% | 0.4%* | 0.5%* | 0% | 0% | 0% | 0% | 0.8%* | 0.9%* | 0% | 1.2%* | 1.5%* | 1.6%* | 1.7%* | 0% |
| Culturally grounded AI and ethics | 6.9% | 6.0% | 2.5% | 3.3% | 13% | 4.8% | 12% | 10% | 6.2% | 7.7% | 3.8% | 4.4% | 9.9% | 5.0%* | 7.6% | 0% | 8.3% | 1.9%* |
| Religious ministry stays human | 0.1%* | 0% | 0% | 0% | 0% | 0% | 0.5%* | 0.6%* | 0% | 0.6%* | 0% | 0% | 1.0%* | 0% | 0% | 0% | 0% | 0% |
| AI use faithful to religious teaching | 1.2% | 0.9% | 0.2%* | 0.8%* | 0.8%* | 0.5%* | 2.7% | 4.0% | 1.9%* | 0.6%* | 0% | 0% | 2.0%* | 0% | 0% | 0% | 0% | 0% |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5m. Principles by kind of physical AI: Environment and sustainable development**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Minimize environmental footprint | 17% | 22% | 16% | 7.7% | 14% | 13% | 7.1% | 9.1% | 8.6% | 9.0% | 12% | 27% | 11% | 11% | 33% | 14% | 17% | 7.4%* |
| AI for sustainable development | 16% | 20% | 12% | 5.8% | 13% | 16% | 2.2%* | 6.8% | 10% | 11% | 22% | 27% | 5.9% | 15% | 55% | 17% | 28% | 7.4%* |
| Automated mobility for public benefit | 2.2% | 17% | 4.3% | 0.8%* | 2.1% | 3.7% | 1.1%* | 0.6%* | 2.5%* | 3.2% | 3.8% | 11% | 3.0%* | 1.2%* | 12% | 19% | 12% | 1.9%* |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5n. Principles by kind of physical AI: Innovation, knowledge, skills and public goals**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Promote innovation and competitiveness | 43% | 54% | 43% | 29% | 33% | 54% | 14% | 36% | 40% | 47% | 46% | 73% | 28% | 50% | 83% | 48% | 72% | 54% |
| Balance innovation and protection | 39% | 46% | 32% | 33% | 42% | 38% | 26% | 33% | 61% | 33% | 36% | 47% | 32% | 46% | 56% | 47% | 42% | 35% |
| Promote robotics, drone and AV industries | 24% | 46% | 35% | 13% | 22% | 36% | 8.7% | 27% | 25% | 35% | 31% | 51% | 23% | 44% | 73% | 56% | 58% | 37% |
| AI to improve public services | 13% | 18% | 17% | 11% | 9.5% | 11% | 3.3% | 10% | 12% | 12% | 8.5% | 35% | 5.9% | 14% | 27% | 9.4% | 15% | 33% |
| AI literacy and lifelong skills | 31% | 32% | 23% | 17% | 35% | 39% | 22% | 22% | 39% | 27% | 41% | 42% | 26% | 45% | 64% | 25% | 53% | 26% |
| Open science and open source | 10% | 8.7% | 5.9% | 3.6% | 8.7% | 11% | 4.9% | 13% | 7.4% | 9.0% | 7.7% | 13% | 13% | 7.5% | 20% | 0% | 22% | 3.7%* |
| Research integrity and professional ethics | 20% | 15% | 8.2% | 9.4% | 28% | 10% | 28% | 13% | 14% | 13% | 12% | 25% | 21% | 25% | 18% | 1.6%* | 8.3% | 1.9%* |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5o. Principles by kind of physical AI: Regulatory approach and legal frameworks**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Risk-tiered regulation | 17% | 18% | 26% | 14% | 14% | 15% | 6.6% | 12% | 18% | 11% | 9.2% | 31% | 9.9% | 8.8% | 14% | 11% | 13% | 11% |
| Prohibit unacceptable AI practices | 6.2% | 6.7% | 1.8% | 8.8% | 5.4% | 4.8% | 2.7% | 1.7%* | 1.2%* | 1.3%* | 0% | 9.7% | 1.0%* | 1.2%* | 0% | 0% | 0% | 5.6%* |
| Binding law over self-regulation | 15% | 14% | 10% | 18% | 11% | 12% | 10% | 11% | 19% | 3.8% | 4.6% | 20% | 6.9% | 16% | 12% | 0% | 5.0%* | 5.6%* |
| Innovation-friendly, proportionate regulation | 20% | 32% | 20% | 12% | 14% | 22% | 4.4% | 11% | 16% | 17% | 16% | 39% | 8.9% | 18% | 42% | 25% | 22% | 11% |
| Adapt law to new technology | 33% | 41% | 25% | 29% | 24% | 31% | 17% | 24% | 39% | 21% | 24% | 39% | 15% | 36% | 44% | 33% | 20% | 35% |
| Dedicated law for autonomous machines | 17% | 36% | 26% | 15% | 13% | 19% | 10% | 20% | 32% | 15% | 12% | 21% | 13% | 14% | 18% | 45% | 17% | 22% |
| Uniform national rules | 7.1% | 15% | 7.1% | 2.5% | 5.4% | 4.2% | 1.6%* | 3.4% | 3.7% | 0% | 0.8%* | 13% | 0% | 2.5%* | 1.5%* | 6.2%* | 1.7%* | 7.4%* |
| Preserve state and local authority | 0.6%* | 3.4% | 2.1% | 0.8%* | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.9%* | 0% | 0% | 0% | 16% | 0% | 0% |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

**Table S5p. Principles by kind of physical AI: Assurance and enforcement mechanisms**

| Principle | Robots in general (677) | Road vehicle (584) | Drone (564) | Autonomous weapon (363) | Care robot (242) | Industrial arm (189) | Companion robot (183) | Humanoid (176) | Surgical robot (162) | Service robot (156) | Cobot (130) | Maritime or rail (113) | Household robot (101) | Exoskeleton or prosthetic (80) | Farm robot (66) | Delivery robot (64) | Warehouse robot (60) | Police or security robot (54) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Authorization, licensing and registration | 14% | 37% | 42% | 11% | 11% | 14% | 7.1% | 5.7% | 23% | 9.0% | 6.9% | 32% | 6.9% | 12% | 17% | 39% | 13% | 22% |
| Technical standards | 32% | 48% | 36% | 17% | 30% | 50% | 13% | 29% | 28% | 35% | 53% | 54% | 36% | 42% | 59% | 50% | 50% | 33% |
| Certification and conformity assessment | 17% | 34% | 24% | 11% | 17% | 22% | 7.6% | 9.7% | 21% | 16% | 25% | 28% | 12% | 18% | 15% | 30% | 18% | 28% |
| Lifecycle testing and monitoring | 32% | 47% | 31% | 34% | 31% | 34% | 14% | 25% | 44% | 26% | 42% | 51% | 29% | 46% | 47% | 45% | 42% | 37% |
| Testing permits and sandboxes | 15% | 40% | 20% | 7.2% | 15% | 21% | 6.0% | 11% | 11% | 19% | 15% | 35% | 12% | 24% | 42% | 41% | 28% | 19% |
| Incident reporting and data recorders | 8.0% | 28% | 18% | 10% | 12% | 7.4% | 5.5% | 5.1% | 18% | 9.0% | 6.2% | 13% | 11% | 11% | 12% | 28% | 10% | 3.7%* |
| Mandatory insurance | 8.0% | 20% | 12% | 1.7% | 8.3% | 6.3% | 7.1% | 5.1% | 16% | 8.3% | 2.3%* | 7.1% | 5.0% | 10% | 7.6% | 36% | 6.7%* | 5.6%* |
| Impact assessment and audit | 22% | 29% | 25% | 20% | 27% | 31% | 17% | 20% | 20% | 21% | 32% | 35% | 23% | 25% | 18% | 22% | 23% | 11% |
| Public procurement conditions | 5.3% | 4.8% | 6.9% | 7.4% | 2.1% | 2.6% | 0% | 3.4% | 3.7% | 1.9%* | 3.8% | 15% | 0% | 1.2%* | 1.5%* | 3.1%* | 3.3%* | 9.3% |
| Capable regulators and enforcement | 17% | 34% | 32% | 17% | 15% | 16% | 9.3% | 10% | 23% | 9.0% | 10% | 26% | 8.9% | 15% | 12% | 30% | 13% | 17% |

Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. * fewer than 5 sources.

## Trends all

**Table S6a. Trends in all principles: Human dignity, ethics and the human-machine relationship**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Respect for human dignity | 1.00 (0.94–1.06) | 0.920 | 0.95 (0.89–1.01) | 0.198 |
| Respect for human rights | 0.96 (0.92–1.01) | 0.306 | 0.93 (0.90–0.96) | <0.001 |
| Human-centered AI serving humanity | 0.99 (0.95–1.03) | 0.681 | 0.96 (0.92–0.99) | 0.042 |
| Well-being before profit and efficiency | 1.00 (0.93–1.09) | 0.920 | 0.97 (0.91–1.04) | 0.564 |
| Preserve human autonomy | 0.98 (0.93–1.04) | 0.681 | 0.95 (0.91–0.98) | 0.024 |
| Responsible and ethical AI | 1.03 (0.99–1.07) | 0.350 | 1.01 (0.97–1.05) | 0.677 |
| Ethics built into machine behavior | 0.91 (0.86–0.96) | 0.009 | 0.89 (0.84–0.94) | <0.001 |
| No legal personhood for AI | 0.92 (0.87–0.97) | 0.026 | 0.92 (0.88–0.97) | 0.010 |
| Moral consideration for robots | 0.83 (0.76–0.91) | 0.003 | 0.83 (0.76–0.91) | <0.001 |
| Honest, respectful social robots | 0.97 (0.91–1.05) | 0.677 | 0.99 (0.93–1.06) | 0.881 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6b. Trends in all principles: Safety of people and reliability of machines**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Safe and robust AI | 1.03 (0.99–1.07) | 0.321 | 1.00 (0.97–1.04) | 0.881 |
| Prevent catastrophic AI risks | 0.96 (0.87–1.06) | 0.622 | 1.04 (0.98–1.12) | 0.351 |
| Prevent misuse and malicious use | 1.06 (1.01–1.12) | 0.113 | 1.04 (1.00–1.08) | 0.133 |
| Physical safety of people near machines | 0.95 (0.91–1.00) | 0.170 | 0.93 (0.89–0.98) | 0.023 |
| Fail-safe fallback to safe state | 0.99 (0.94–1.04) | 0.786 | 0.96 (0.91–1.02) | 0.353 |
| Emergency stop | 1.00 (0.94–1.05) | 0.899 | 0.99 (0.94–1.03) | 0.677 |
| Operate within defined conditions | 1.01 (0.96–1.05) | 0.809 | 1.01 (0.97–1.05) | 0.746 |
| Safety of self-learning machines | 1.07 (1.00–1.14) | 0.145 | 1.03 (0.97–1.10) | 0.429 |
| Automated vehicles safer than human drivers | 0.86 (0.80–0.92) | 0.003 | 0.85 (0.79–0.92) | <0.001 |
| Safety and precaution before deployment | 0.95 (0.91–1.00) | 0.176 | 0.96 (0.92–1.00) | 0.174 |
| Priority for vulnerable road users | 0.93 (0.84–1.02) | 0.341 | 0.93 (0.84–1.02) | 0.280 |
| Drones must not endanger people | 0.94 (0.88–1.01) | 0.228 | 0.94 (0.89–1.01) | 0.183 |
| Cybersecurity of AI and machines | 0.99 (0.96–1.03) | 0.811 | 0.95 (0.92–0.99) | 0.040 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6c. Trends in all principles: Human control and oversight**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Human oversight of AI systems | 1.07 (1.03–1.12) | 0.013 | 1.06 (1.01–1.11) | 0.042 |
| Human-in-command of technology | 0.98 (0.93–1.04) | 0.694 | 0.97 (0.92–1.03) | 0.475 |
| Human makes the final decision | 1.03 (0.97–1.10) | 0.531 | 1.00 (0.96–1.04) | 0.993 |
| Right to a human alternative | 0.91 (0.79–1.06) | 0.423 | 0.91 (0.84–0.99) | 0.062 |
| Calibrated trust, no overreliance | 1.08 (1.02–1.15) | 0.053 | 1.11 (1.06–1.17) | <0.001 |
| Human can take back control | 0.97 (0.92–1.03) | 0.578 | 0.98 (0.92–1.03) | 0.544 |
| Human operator on board | 0.94 (0.86–1.02) | 0.341 | 0.94 (0.87–1.02) | 0.314 |
| Clinicians keep final judgment | 1.09 (0.94–1.26) | 0.432 | 1.07 (0.95–1.20) | 0.404 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6d. Trends in all principles: Accountability, liability and redress**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Clear accountability for AI outcomes | 1.03 (0.99–1.08) | 0.350 | 0.99 (0.95–1.03) | 0.746 |
| Responsibility stays with humans | 1.01 (0.96–1.06) | 0.805 | 1.00 (0.96–1.04) | 0.869 |
| Clear liability for AI harms | 0.91 (0.85–0.97) | 0.038 | 0.92 (0.86–0.97) | 0.021 |
| Liability for autonomous machine harms | 0.95 (0.90–1.00) | 0.145 | 0.94 (0.90–0.99) | 0.047 |
| Redress and compensation for harm | 0.99 (0.92–1.06) | 0.808 | 0.96 (0.90–1.03) | 0.394 |
| Right to contest and human review | 0.95 (0.85–1.06) | 0.578 | 0.87 (0.83–0.92) | <0.001 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6e. Trends in all principles: Transparency and explainability**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Transparency about AI systems | 1.03 (0.98–1.08) | 0.400 | 0.98 (0.94–1.02) | 0.566 |
| Explainable AI decisions | 1.02 (0.97–1.08) | 0.591 | 0.95 (0.91–0.99) | 0.056 |
| Traceable and auditable operation | 1.04 (0.99–1.09) | 0.306 | 0.99 (0.94–1.04) | 0.745 |
| Disclose AI interaction and content | 1.02 (0.92–1.13) | 0.809 | 1.05 (1.00–1.09) | 0.118 |
| Honest information on automation limits | 1.01 (0.95–1.07) | 0.786 | 0.99 (0.94–1.05) | 0.800 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6f. Trends in all principles: Fairness, inclusion and non-discrimination**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Non-discrimination and bias prevention | 1.06 (1.01–1.11) | 0.115 | 0.97 (0.92–1.02) | 0.351 |
| Gender equality and diversity | 0.97 (0.89–1.06) | 0.681 | 0.94 (0.88–1.00) | 0.099 |
| Equitable access, no one left behind | 1.04 (0.98–1.11) | 0.394 | 1.01 (0.96–1.06) | 0.869 |
| Fair sharing of AI benefits | 0.95 (0.89–1.01) | 0.306 | 0.94 (0.89–0.99) | 0.045 |
| Accessibility for disabled people | 0.96 (0.87–1.05) | 0.578 | 0.92 (0.85–0.99) | 0.083 |
| Accessible automated vehicles | 0.88 (0.77–1.00) | 0.178 | 0.88 (0.77–1.00) | 0.118 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6g. Trends in all principles: Privacy, data and surveillance**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Protect privacy and personal data | 0.96 (0.92–1.01) | 0.253 | 0.92 (0.88–0.96) | 0.002 |
| Consent and data subject rights | 0.93 (0.87–1.00) | 0.150 | 0.90 (0.86–0.95) | <0.001 |
| Data minimization and privacy by design | 0.91 (0.87–0.96) | 0.009 | 0.90 (0.87–0.94) | <0.001 |
| Privacy around robots, vehicles and drones | 0.91 (0.85–0.97) | 0.026 | 0.89 (0.84–0.95) | 0.002 |
| Ban mass surveillance and emotion recognition | 1.06 (0.90–1.25) | 0.681 | 1.00 (0.91–1.10) | 0.993 |
| Authorized, proportionate biometric surveillance | 0.98 (0.87–1.09) | 0.795 | 0.88 (0.82–0.94) | <0.001 |
| Data governed for public benefit | 0.98 (0.90–1.07) | 0.781 | 0.90 (0.86–0.94) | <0.001 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6h. Trends in all principles: Work and economic justice**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Augment, not replace, workers | 1.00 (0.94–1.05) | 0.924 | 0.99 (0.94–1.04) | 0.757 |
| Just transition for displaced workers | 0.88 (0.83–0.94) | 0.004 | 0.91 (0.86–0.95) | 0.001 |
| Protect jobs against automation | 1.01 (0.89–1.14) | 0.933 | 1.04 (0.95–1.14) | 0.564 |
| Workers share automation gains | 0.92 (0.80–1.06) | 0.432 | 0.95 (0.84–1.07) | 0.553 |
| Worker consultation on workplace AI | 0.96 (0.87–1.07) | 0.677 | 0.96 (0.88–1.04) | 0.447 |
| Collective bargaining over technology | Fewer than 20 sources | – | 1.09 (0.95–1.25) | 0.356 |
| Worker data rights and monitoring limits | 1.03 (0.90–1.19) | 0.761 | 1.02 (0.94–1.12) | 0.720 |
| Workers' rights under algorithmic management | 1.24 (1.03–1.48) | 0.099 | 1.07 (0.96–1.19) | 0.396 |
| Occupational safety under automation | 0.95 (0.89–1.01) | 0.306 | 0.96 (0.91–1.02) | 0.356 |
| Labor standards across AI value chain | Fewer than 20 sources | – | Fewer than 20 sources | – |
| Creators' rights and human authorship | Fewer than 20 sources | – | 1.13 (1.04–1.23) | 0.014 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6i. Trends in all principles: Care, education and protected groups**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Right to human contact in care | 1.02 (0.94–1.12) | 0.727 | 1.05 (0.97–1.15) | 0.396 |
| Dignity and consent of care recipients | 1.00 (0.92–1.08) | 0.982 | 1.00 (0.93–1.08) | 0.970 |
| Evidence-based medical AI and robotics | 1.10 (1.00–1.22) | 0.184 | 1.05 (0.98–1.12) | 0.353 |
| Special protection for children | 1.05 (0.93–1.19) | 0.611 | 0.97 (0.92–1.03) | 0.475 |
| No sexual abuse imagery or deepfakes | Fewer than 20 sources | – | 1.29 (1.12–1.49) | 0.002 |
| AI supports, not replaces, teachers | Fewer than 20 sources | – | 1.15 (1.01–1.31) | 0.092 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6j. Trends in all principles: Peace, security and the use of force**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Meaningful human control over force | 1.05 (1.00–1.11) | 0.212 | 1.04 (0.99–1.09) | 0.280 |
| No machine decision to kill | 0.98 (0.91–1.05) | 0.694 | 0.98 (0.91–1.04) | 0.581 |
| Ban fully autonomous weapons | 0.97 (0.89–1.04) | 0.583 | 0.96 (0.89–1.03) | 0.392 |
| Prohibit unpredictable or anti-personnel weapons | 1.11 (1.04–1.19) | 0.026 | 1.10 (1.02–1.18) | 0.038 |
| Compliance with international humanitarian law | 1.07 (1.02–1.13) | 0.035 | 1.07 (1.02–1.12) | 0.026 |
| Binding autonomous weapons treaty | 1.08 (1.02–1.15) | 0.068 | 1.07 (1.01–1.14) | 0.063 |
| International arms control of military AI | 1.05 (0.99–1.11) | 0.258 | 1.03 (0.98–1.09) | 0.353 |
| Technology for peace, not war | 1.07 (0.95–1.20) | 0.506 | 1.03 (0.94–1.13) | 0.644 |
| Responsible, accountable military AI | 1.10 (1.04–1.16) | 0.013 | 1.09 (1.04–1.15) | 0.006 |
| Military advantage from AI and robots | 1.09 (1.02–1.16) | 0.041 | 1.06 (1.00–1.12) | 0.147 |
| No armed police or civilian robots | 0.94 (0.81–1.09) | 0.614 | 0.95 (0.82–1.10) | 0.607 |
| National security | 1.11 (1.05–1.17) | 0.004 | 1.04 (1.00–1.08) | 0.118 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6k. Trends in all principles: Democracy, participation and who decides**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Multi-stakeholder governance | 0.99 (0.95–1.03) | 0.681 | 0.94 (0.91–0.97) | <0.001 |
| Public participation and deliberation | 0.96 (0.90–1.02) | 0.350 | 0.90 (0.86–0.94) | <0.001 |
| Participatory co-design with affected people | 0.99 (0.93–1.06) | 0.889 | 0.97 (0.92–1.02) | 0.351 |
| Protect democracy and information integrity | 1.09 (1.01–1.18) | 0.124 | 1.04 (0.98–1.09) | 0.345 |
| Curb concentrated tech power | 0.98 (0.89–1.08) | 0.806 | 0.90 (0.85–0.94) | <0.001 |
| Lawful, transparent government AI | 0.92 (0.83–1.03) | 0.350 | 0.94 (0.89–1.00) | 0.118 |
| Public trust in AI | 0.99 (0.92–1.06) | 0.811 | 0.96 (0.91–1.02) | 0.372 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6l. Trends in all principles: Sovereignty, global justice and plural worldviews**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| National technological and data sovereignty | 1.10 (1.01–1.21) | 0.141 | 1.04 (0.98–1.11) | 0.320 |
| Global South voice and equity | 1.13 (0.99–1.28) | 0.213 | 1.04 (0.95–1.13) | 0.581 |
| International cooperation and harmonization | 1.03 (0.98–1.08) | 0.432 | 0.98 (0.95–1.02) | 0.475 |
| Indigenous data sovereignty | Fewer than 20 sources | – | 0.98 (0.79–1.23) | 0.907 |
| Free, prior and informed consent | Fewer than 20 sources | – | Fewer than 20 sources | – |
| Indigenous participation and treaty partnership | Fewer than 20 sources | – | 0.93 (0.80–1.09) | 0.543 |
| Culturally grounded AI and ethics | 1.15 (1.05–1.24) | 0.013 | 1.07 (1.01–1.13) | 0.040 |
| Religious ministry stays human | Fewer than 20 sources | – | Fewer than 20 sources | – |
| AI use faithful to religious teaching | Fewer than 20 sources | – | 1.04 (0.91–1.19) | 0.677 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6m. Trends in all principles: Environment and sustainable development**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Minimize environmental footprint | 1.03 (0.95–1.11) | 0.681 | 1.01 (0.95–1.07) | 0.855 |
| AI for sustainable development | 0.98 (0.92–1.04) | 0.712 | 0.93 (0.88–0.99) | 0.071 |
| Automated mobility for public benefit | 0.91 (0.85–0.98) | 0.046 | 0.88 (0.82–0.94) | 0.001 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6n. Trends in all principles: Innovation, knowledge, skills and public goals**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Promote innovation and competitiveness | 0.99 (0.95–1.03) | 0.684 | 0.98 (0.95–1.00) | 0.219 |
| Balance innovation and protection | 1.01 (0.97–1.05) | 0.808 | 0.99 (0.96–1.02) | 0.677 |
| Promote robotics, drone and AV industries | 0.97 (0.93–1.01) | 0.394 | 0.93 (0.90–0.97) | 0.009 |
| AI to improve public services | 1.04 (0.96–1.12) | 0.578 | 0.97 (0.93–1.02) | 0.397 |
| AI literacy and lifelong skills | 1.02 (0.98–1.07) | 0.549 | 1.00 (0.97–1.04) | 0.942 |
| Open science and open source | 1.07 (0.97–1.18) | 0.398 | 0.96 (0.91–1.01) | 0.265 |
| Research integrity and professional ethics | 0.97 (0.91–1.03) | 0.493 | 0.91 (0.87–0.95) | <0.001 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6o. Trends in all principles: Regulatory approach and legal frameworks**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Risk-tiered regulation | 1.03 (0.98–1.08) | 0.423 | 0.99 (0.95–1.03) | 0.701 |
| Prohibit unacceptable AI practices | 1.20 (1.07–1.34) | 0.013 | 1.08 (1.02–1.16) | 0.047 |
| Binding law over self-regulation | 1.02 (0.95–1.09) | 0.712 | 0.99 (0.94–1.03) | 0.672 |
| Innovation-friendly, proportionate regulation | 1.03 (0.98–1.09) | 0.506 | 0.98 (0.95–1.02) | 0.475 |
| Adapt law to new technology | 0.95 (0.91–0.99) | 0.053 | 0.92 (0.89–0.96) | <0.001 |
| Dedicated law for autonomous machines | 0.91 (0.87–0.95) | 0.003 | 0.90 (0.86–0.94) | <0.001 |
| Uniform national rules | 0.89 (0.82–0.95) | 0.009 | 0.89 (0.85–0.94) | <0.001 |
| Preserve state and local authority | 0.95 (0.85–1.07) | 0.622 | 0.97 (0.88–1.07) | 0.701 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

**Table S6p. Trends in all principles: Assurance and enforcement mechanisms**

| Principle | Physical normative: odds ratio per year (95% CI) | Physical normative: q | All normative: odds ratio per year (95% CI) | All normative: q |
|---|---|---|---|---|
| Authorization, licensing and registration | 0.99 (0.94–1.03) | 0.728 | 0.99 (0.96–1.03) | 0.753 |
| Technical standards | 0.97 (0.94–1.01) | 0.394 | 0.94 (0.91–0.98) | 0.003 |
| Certification and conformity assessment | 1.02 (0.97–1.06) | 0.646 | 0.98 (0.94–1.02) | 0.415 |
| Lifecycle testing and monitoring | 1.04 (1.00–1.08) | 0.145 | 1.04 (1.00–1.08) | 0.147 |
| Testing permits and sandboxes | 0.96 (0.92–1.01) | 0.350 | 0.97 (0.93–1.01) | 0.203 |
| Incident reporting and data recorders | 0.99 (0.94–1.05) | 0.809 | 0.99 (0.94–1.05) | 0.881 |
| Mandatory insurance | 0.90 (0.85–0.95) | 0.003 | 0.90 (0.85–0.95) | <0.001 |
| Impact assessment and audit | 1.02 (0.98–1.06) | 0.611 | 0.98 (0.95–1.01) | 0.402 |
| Public procurement conditions | 1.18 (1.06–1.30) | 0.015 | 1.06 (1.00–1.13) | 0.148 |
| Capable regulators and enforcement | 1.02 (0.98–1.06) | 0.578 | 1.01 (0.97–1.04) | 0.800 |

Dated normative main-corpus sources (physical normative n = 1,658; all normative n = 3,984); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.

## Reliability

**Table S7a. Agreement between the small and mid-sized coder by principle: Human dignity, ethics and the human-machine relationship**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Respect for human dignity | 11% | 11% | 0.89 | 0.97 |
| Respect for human rights | 17% | 18% | 0.84 | 0.94 |
| Human-centered AI serving humanity | 25% | 20% | 0.73 | 0.85 |
| Well-being before profit and efficiency | 6.1% | 4.8% | 0.70 | 0.97 |
| Preserve human autonomy | 9.6% | 8.9% | 0.86 | 0.97 |
| Responsible and ethical AI | 33% | 35% | 0.87 | 0.89 |
| Ethics built into machine behavior | 5.4% | 3.9% | 0.78 | 0.98 |
| No legal personhood for AI | 3.3% | 4.1% | 0.88 | 0.99 |
| Moral consideration for robots | 0.9% | 1.5% | 0.72 | 0.99 |
| Honest, respectful social robots | 2.4% | 2.8% | 0.74 | 0.99 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7b. Agreement between the small and mid-sized coder by principle: Safety of people and reliability of machines**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Safe and robust AI | 27% | 22% | 0.67 | 0.81 |
| Prevent catastrophic AI risks | 4.3% | 4.6% | 0.77 | 0.98 |
| Prevent misuse and malicious use | 10% | 8.9% | 0.72 | 0.94 |
| Physical safety of people near machines | 5.7% | 5.9% | 0.50 | 0.94 |
| Fail-safe fallback to safe state | 5.9% | 6.3% | 0.77 | 0.97 |
| Emergency stop | 4.1% | 4.8% | 0.87 | 0.99 |
| Operate within defined conditions | 7.8% | 7.0% | 0.71 | 0.95 |
| Safety of self-learning machines | 4.3% | 3.9% | 0.78 | 0.98 |
| Automated vehicles safer than human drivers | 4.6% | 4.3% | 0.82 | 0.98 |
| Safety and precaution before deployment | 8.0% | 8.0% | 0.79 | 0.96 |
| Priority for vulnerable road users | 2.4% | 3.0% | 0.88 | 0.99 |
| Drones must not endanger people | 2.6% | 3.5% | 0.78 | 0.99 |
| Cybersecurity of AI and machines | 16% | 19% | 0.77 | 0.91 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7c. Agreement between the small and mid-sized coder by principle: Human control and oversight**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Human oversight of AI systems | 18% | 18% | 0.80 | 0.92 |
| Human-in-command of technology | 8.5% | 7.2% | 0.67 | 0.94 |
| Human makes the final decision | 11% | 10% | 0.81 | 0.96 |
| Right to a human alternative | 2.6% | 2.8% | 0.71 | 0.98 |
| Calibrated trust, no overreliance | 8.5% | 8.9% | 0.73 | 0.95 |
| Human can take back control | 5.9% | 6.5% | 0.76 | 0.97 |
| Human operator on board | 1.7% | 2.6% | 0.69 | 0.99 |
| Clinicians keep final judgment | 1.5% | 1.5% | 0.85 | 1.00 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7d. Agreement between the small and mid-sized coder by principle: Accountability, liability and redress**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Clear accountability for AI outcomes | 22% | 22% | 0.79 | 0.89 |
| Responsibility stays with humans | 13% | 13% | 0.86 | 0.96 |
| Clear liability for AI harms | 8.5% | 10% | 0.83 | 0.97 |
| Liability for autonomous machine harms | 6.3% | 7.2% | 0.79 | 0.97 |
| Redress and compensation for harm | 9.8% | 10% | 0.90 | 0.98 |
| Right to contest and human review | 4.6% | 5.4% | 0.77 | 0.98 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7e. Agreement between the small and mid-sized coder by principle: Transparency and explainability**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Transparency about AI systems | 22% | 23% | 0.81 | 0.90 |
| Explainable AI decisions | 13% | 15% | 0.81 | 0.94 |
| Traceable and auditable operation | 10% | 10% | 0.89 | 0.98 |
| Disclose AI interaction and content | 6.3% | 7.2% | 0.90 | 0.99 |
| Honest information on automation limits | 10% | 7.4% | 0.67 | 0.94 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7f. Agreement between the small and mid-sized coder by principle: Fairness, inclusion and non-discrimination**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Non-discrimination and bias prevention | 20% | 21% | 0.89 | 0.95 |
| Gender equality and diversity | 5.0% | 5.2% | 0.89 | 0.99 |
| Equitable access, no one left behind | 15% | 16% | 0.82 | 0.94 |
| Fair sharing of AI benefits | 14% | 13% | 0.74 | 0.92 |
| Accessibility for disabled people | 5.7% | 7.6% | 0.74 | 0.96 |
| Accessible automated vehicles | 1.1% | 1.1% | 0.39 | 0.99 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7g. Agreement between the small and mid-sized coder by principle: Privacy, data and surveillance**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Protect privacy and personal data | 24% | 25% | 0.91 | 0.95 |
| Consent and data subject rights | 9.1% | 11% | 0.76 | 0.95 |
| Data minimization and privacy by design | 7.8% | 8.0% | 0.81 | 0.97 |
| Privacy around robots, vehicles and drones | 4.3% | 5.7% | 0.77 | 0.98 |
| Ban mass surveillance and emotion recognition | 2.4% | 2.2% | 0.56 | 0.98 |
| Authorized, proportionate biometric surveillance | 2.4% | 2.6% | 0.78 | 0.99 |
| Data governed for public benefit | 11% | 9.6% | 0.84 | 0.97 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7h. Agreement between the small and mid-sized coder by principle: Work and economic justice**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Augment, not replace, workers | 9.1% | 11% | 0.74 | 0.94 |
| Just transition for displaced workers | 8.0% | 9.1% | 0.88 | 0.98 |
| Protect jobs against automation | 4.1% | 2.0% | 0.56 | 0.97 |
| Workers share automation gains | 2.4% | 3.0% | 0.71 | 0.98 |
| Worker consultation on workplace AI | 5.7% | 5.4% | 0.94 | 0.99 |
| Collective bargaining over technology | 3.0% | 3.3% | 0.89 | 0.99 |
| Worker data rights and monitoring limits | 2.4% | 2.8% | 0.83 | 0.99 |
| Workers' rights under algorithmic management | 2.8% | 3.5% | 0.68 | 0.98 |
| Occupational safety under automation | 6.7% | 7.0% | 0.88 | 0.98 |
| Labor standards across AI value chain | 0.9% | 1.7% | 0.66 | 0.99 |
| Creators' rights and human authorship | 2.8% | 5.2% | 0.69 | 0.97 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7i. Agreement between the small and mid-sized coder by principle: Care, education and protected groups**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Right to human contact in care | 2.6% | 2.8% | 0.71 | 0.98 |
| Dignity and consent of care recipients | 1.7% | 2.4% | 0.73 | 0.99 |
| Evidence-based medical AI and robotics | 3.3% | 3.0% | 0.75 | 0.98 |
| Special protection for children | 3.7% | 4.8% | 0.87 | 0.99 |
| No sexual abuse imagery or deepfakes | 2.4% | 3.3% | 0.84 | 0.99 |
| AI supports, not replaces, teachers | 1.5% | 2.2% | 0.82 | 0.99 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7j. Agreement between the small and mid-sized coder by principle: Peace, security and the use of force**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Meaningful human control over force | 7.2% | 6.5% | 0.95 | 0.99 |
| No machine decision to kill | 4.1% | 4.1% | 0.84 | 0.99 |
| Ban fully autonomous weapons | 2.8% | 2.4% | 0.91 | 1.00 |
| Prohibit unpredictable or anti-personnel weapons | 3.3% | 3.3% | 0.93 | 1.00 |
| Compliance with international humanitarian law | 5.4% | 5.0% | 0.96 | 1.00 |
| Binding autonomous weapons treaty | 2.8% | 2.2% | 0.87 | 0.99 |
| International arms control of military AI | 4.1% | 4.8% | 0.77 | 0.98 |
| Technology for peace, not war | 2.6% | 2.2% | 0.91 | 1.00 |
| Responsible, accountable military AI | 4.8% | 4.8% | 0.90 | 0.99 |
| Military advantage from AI and robots | 3.5% | 2.6% | 0.85 | 0.99 |
| National security | 6.3% | 5.9% | 0.70 | 0.96 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7k. Agreement between the small and mid-sized coder by principle: Democracy, participation and who decides**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Multi-stakeholder governance | 20% | 25% | 0.71 | 0.84 |
| Public participation and deliberation | 8.7% | 8.9% | 0.66 | 0.94 |
| Participatory co-design with affected people | 8.7% | 11% | 0.74 | 0.94 |
| Protect democracy and information integrity | 5.7% | 9.1% | 0.75 | 0.96 |
| Curb concentrated tech power | 3.5% | 4.1% | 0.55 | 0.96 |
| Lawful, transparent government AI | 3.3% | 5.7% | 0.62 | 0.96 |
| Public trust in AI | 8.9% | 14% | 0.67 | 0.92 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7l. Agreement between the small and mid-sized coder by principle: Sovereignty, global justice and plural worldviews**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| National technological and data sovereignty | 7.6% | 8.3% | 0.84 | 0.97 |
| Global South voice and equity | 3.9% | 4.8% | 0.90 | 0.99 |
| International cooperation and harmonization | 20% | 26% | 0.76 | 0.87 |
| Indigenous data sovereignty | 1.1% | 0.9% | 0.89 | 1.00 |
| Free, prior and informed consent | 1.1% | 0.4% | 0.57 | 0.99 |
| Indigenous participation and treaty partnership | 0.9% | 1.1% | 0.66 | 0.99 |
| Culturally grounded AI and ethics | 6.3% | 7.4% | 0.88 | 0.98 |
| AI use faithful to religious teaching | 2.8% | 3.5% | 0.82 | 0.99 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7m. Agreement between the small and mid-sized coder by principle: Environment and sustainable development**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Minimize environmental footprint | 10% | 14% | 0.78 | 0.94 |
| AI for sustainable development | 9.3% | 6.3% | 0.67 | 0.94 |
| Automated mobility for public benefit | 3.3% | 2.4% | 0.68 | 0.98 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7n. Agreement between the small and mid-sized coder by principle: Innovation, knowledge, skills and public goals**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Promote innovation and competitiveness | 30% | 27% | 0.81 | 0.87 |
| Balance innovation and protection | 27% | 21% | 0.67 | 0.81 |
| Promote robotics, drone and AV industries | 11% | 11% | 0.66 | 0.92 |
| AI to improve public services | 13% | 12% | 0.91 | 0.97 |
| AI literacy and lifelong skills | 25% | 25% | 0.82 | 0.89 |
| Open science and open source | 3.7% | 4.8% | 0.76 | 0.98 |
| Research integrity and professional ethics | 7.8% | 8.5% | 0.70 | 0.95 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7o. Agreement between the small and mid-sized coder by principle: Regulatory approach and legal frameworks**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Risk-tiered regulation | 13% | 12% | 0.80 | 0.94 |
| Prohibit unacceptable AI practices | 5.4% | 5.4% | 0.70 | 0.97 |
| Binding law over self-regulation | 10% | 13% | 0.69 | 0.92 |
| Innovation-friendly, proportionate regulation | 12% | 9.6% | 0.77 | 0.95 |
| Adapt law to new technology | 17% | 21% | 0.70 | 0.86 |
| Dedicated law for autonomous machines | 8.0% | 13% | 0.64 | 0.92 |
| Uniform national rules | 2.8% | 1.5% | 0.49 | 0.98 |
| Preserve state and local authority | 1.1% | 1.3% | 0.72 | 0.99 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

**Table S7p. Agreement between the small and mid-sized coder by principle: Assurance and enforcement mechanisms**

| Principle | Share, small coder | Share, mid-sized coder | Kappa | AC1 |
|---|---|---|---|---|
| Authorization, licensing and registration | 11% | 12% | 0.79 | 0.95 |
| Technical standards | 18% | 22% | 0.78 | 0.89 |
| Certification and conformity assessment | 9.1% | 12% | 0.76 | 0.94 |
| Lifecycle testing and monitoring | 18% | 23% | 0.77 | 0.89 |
| Testing permits and sandboxes | 11% | 12% | 0.83 | 0.96 |
| Incident reporting and data recorders | 7.6% | 8.5% | 0.85 | 0.97 |
| Mandatory insurance | 3.9% | 4.3% | 0.95 | 1.00 |
| Impact assessment and audit | 19% | 20% | 0.74 | 0.88 |
| Public procurement conditions | 3.9% | 5.2% | 0.70 | 0.97 |
| Capable regulators and enforcement | 16% | 16% | 0.70 | 0.89 |

Second-pass coding of the same reliability sample of sources (n = 460) by two coders; presence means present or emphasized. Cohen's kappa and Gwet's AC1. Not estimable (too rare): No armed police or civilian robots; Religious ministry stays human.

# Supplement C: the codebook

Version 1.0: 128 principles in 16 families. Shares are of the 5,279 main-corpus sources that express at least one principle in the second reading (2,018 on physical AI, 3,261 on AI in general). Agreement is Cohen's kappa between the small and the mid-sized model on the reliability sample (present or absent).

## F01 Human dignity, ethics and the human-machine relationship

What is owed to people as persons, and what kind of thing an AI system or robot is in relation to them.

**P001 Respect for human dignity.** The source holds that AI or robots must respect the inherent dignity of the human person, so that people are not treated as objects, demeaned or reduced to data.

*Typical forms:* dignity as foundational value; human uniqueness; people not instrumentalised.

*Not this code:* general appeals to human rights go to P002; dignity in care settings to P068.

*Kind:* ethical value. *Scope:* general. *Origin:* found across the corpus. Share of sources: 9.5% (physical AI 11%, general AI 8.4%). Agreement: 0.89.

**P002 Respect for human rights.** The source holds that AI must respect, protect or be governed by human rights or fundamental rights law (charters, conventions, constitutional rights).

*Typical forms:* fundamental rights; rule of law and constitutional rights; freedom of expression; high level of protection of fundamental rights.

*Not this code:* a specific right (privacy, non-discrimination, contest) is coded under that principle; dignity alone goes to P001.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 23% (physical AI 16%, general AI 28%). Agreement: 0.84.

**P003 Human-centered AI serving humanity.** The source holds that AI should be human-centred: designed, developed and used to serve people, humanity and the common good rather than as an end in itself.

*Typical forms:* human-centric AI; AI for human well-being and flourishing; human-robot harmony and coexistence.

*Not this code:* the stronger claim that well-being must win over profit or efficiency goes to P004.

*Kind:* ethical value. *Scope:* general. *Origin:* found across the corpus. Share of sources: 28% (physical AI 25%, general AI 30%). Agreement: 0.73.

**P004 Well-being before profit and efficiency.** The source holds that human well-being (or the common good) must take precedence over economic gain, efficiency or corporate profit when AI and automation are adopted.

*Typical forms:* well-being beyond GDP; public interest over corporate profit; humanity over economics (often religiously grounded); solidarity.

*Not this code:* generic human-centred AI without the priority claim goes to P003.

*Kind:* ethical value. *Scope:* general. *Origin:* found mainly in thin voices. Share of sources: 2.9% (physical AI 3.7%, general AI 2.4%). Agreement: 0.70.

**P005 Preserve human autonomy.** The source holds that AI must preserve people's capacity for self-determination and must not manipulate, deceive, coerce or impair their choices.

*Typical forms:* no manipulation; free choice; mental self-determination and neuroprivacy; consumer protection against AI deception; bodily and mental integrity with implants, prostheses and neurotechnology.

*Not this code:* bans on specific manipulative practices as regulatory red lines go to P112; deceptive robot design to P010.

*Kind:* ethical value. *Scope:* general. *Origin:* found across the corpus. Share of sources: 12% (physical AI 11%, general AI 13%). Agreement: 0.86.

**P006 Responsible and ethical AI.** The source commits in general terms to responsible, ethical or trustworthy AI, or requires that ethical principles guide the design and governance of AI or robots (ethics by design, ethics committees or review).

*Typical forms:* responsible AI use; trustworthy AI grounded in shared values; ethics by design; ethics committees.

*Not this code:* when the source names a specific value, code that value as well; ethical rules built into the machine's own behaviour go to P007; ethics of the research process to P110.

*Kind:* ethical value. *Scope:* general. *Origin:* found across the corpus. Share of sources: 45% (physical AI 35%, general AI 51%). Agreement: 0.87.

**P007 Ethics built into machine behavior.** The source requires that ethical rules, values or moral reasoning be built into the behaviour of robots or AI systems themselves, so that the machine acts in line with human values.

*Typical forms:* machine ethics; laws of robotics; ethical governors; value alignment; robots that follow social and moral norms.

*Not this code:* general commitments to ethical AI and ethics review of projects go to P006.

*Kind:* technical requirement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 5.0% (physical AI 10%, general AI 2.0%). Agreement: 0.78.

**P008 No legal personhood for AI.** The source holds that AI systems or robots are objects or tools, not legal persons, and should not receive legal personality or human-equivalent rights.

*Typical forms:* rejection of electronic personhood; AI as tool not person; robots under human law.

*Not this code:* the claim that humans keep moral or legal responsibility goes to P033; the opposite view, that robots may deserve moral consideration, goes to P009.

*Kind:* governance principle. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 3.1% (physical AI 6.0%, general AI 1.3%). Agreement: 0.88.

**P009 Moral consideration for robots.** The source holds that robots or AI systems may deserve moral consideration, rights or protection from abuse, for their own sake or because cruelty to them degrades people.

*Typical forms:* robot rights; moral status of artificial beings; no abuse of robots; duties toward sentient machines.

*Not this code:* the claim that robots are tools without legal personality goes to P008.

*Kind:* ethical value. *Scope:* general, with a physical-AI form. *Origin:* a minority position kept distinct. Share of sources: 1.2% (physical AI 2.6%, general AI 0.3%). Agreement: 0.72.

**P010 Honest, respectful social robots.** The source requires that robots, especially social, companion and care robots, do not deceive people about their machine nature, do not manipulate emotions or foster harmful attachment, and adapt respectfully to users and cultures.

*Typical forms:* no deceptive anthropomorphism; no false claims of feelings; avoiding gender stereotypes in design; respectful persuasion; culturally sensitive interaction.

*Not this code:* disclosure that a chatbot or content is AI goes to P041.

*Kind:* ethical value. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 2.8% (physical AI 5.3%, general AI 1.2%). Agreement: 0.74.

## F02 Safety of people and reliability of machines

Protection of people from harm caused by AI systems and by machines acting in the physical world.

**P011 Safe and robust AI.** The source holds that AI systems must not cause harm and must be safe, accurate, reliable and robust against failure across their life cycle (safety in the sense of model and system robustness).

*Typical forms:* non-maleficence; harm prevention; technical robustness and resilience; accuracy; data quality.

*Not this code:* physical injury risk from machines goes to P014; security against attack to P023; deliberate misuse to P013; catastrophic risk from advanced AI to P012.

*Kind:* technical requirement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 38% (physical AI 37%, general AI 39%). Agreement: 0.67.

**P012 Prevent catastrophic AI risks.** The source holds that severe, large-scale or irreversible risks from advanced or frontier AI (loss of control, mass-casualty misuse, systemic or existential risk) must be anticipated and prevented, with heightened duties on those building the most capable systems.

*Typical forms:* frontier AI safety; existential risk; loss of control; safety thresholds for advanced models; AI safety institutes.

*Not this code:* ordinary reliability and harm prevention go to P011; military AI to P081.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 5.7% (physical AI 4.5%, general AI 6.4%). Agreement: 0.77.

**P013 Prevent misuse and malicious use.** The source holds that AI, robots or drones must be kept from being used deliberately to cause harm (crime, terrorism, abuse, weaponisation by non-state actors) and that developers, sellers or states must guard against such misuse.

*Typical forms:* dual-use controls; malicious use; criminal use of drones; safeguards against abuse; know-your-customer checks.

*Not this code:* attacks on the system itself go to P023; armed police or civilian robots to P083; sexual deepfakes to P071; export controls for national security to P084.

*Kind:* governance principle. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 15% (physical AI 15%, general AI 15%). Agreement: 0.72.

**P014 Physical safety of people near machines.** The source requires that robots and other embodied machines must not injure people around them, through inherently safe design, safe human-robot collaboration, or limits on force, speed and contact.

*Typical forms:* robots must not harm humans (Asimov); inherently safe design; force and speed limits; collaborative robot safety.

*Not this code:* worker-protection duties of employers go to P064; road safety of vehicles to P019; drones to P022.

*Kind:* technical requirement. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 5.8% (physical AI 14%, general AI 0.9%). Agreement: 0.50.

**P015 Fail-safe fallback to safe state.** The source requires that a machine detect failures or situations beyond its capability and reach a safe state on its own (minimal-risk condition, controlled stop, redundancy).

*Typical forms:* minimal risk condition; fail-safe stop; backup braking and steering; halt when uncertain.

*Not this code:* a stop triggered by a human goes to P016; human takeover to P029.

*Kind:* technical requirement. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 4.9% (physical AI 11%, general AI 1.3%). Agreement: 0.77.

**P016 Emergency stop.** The source requires an accessible means for a person to stop or switch off a machine or AI system immediately.

*Typical forms:* stop button; kill switch; remote stop or lock-down; ability to switch off AI.

*Not this code:* autonomous transition to a safe state goes to P015.

*Kind:* technical requirement. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 5.3% (physical AI 9.9%, general AI 2.5%). Agreement: 0.87.

**P017 Operate within defined conditions.** The source requires that an autonomous machine operate only within a declared operating domain, area or set of conditions, and be re-validated before going beyond it.

*Typical forms:* operational design domain; operating envelope; geographic containment; operating limits on pilots.

*Not this code:* drone airspace restrictions go to P022; limits on autonomous weapons to P073.

*Kind:* technical requirement. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 7.6% (physical AI 18%, general AI 1.3%). Agreement: 0.71.

**P018 Safety of self-learning machines.** The source requires that machines which learn or are updated after deployment stay within verified safety constraints, with reassessment after learning, modification or update.

*Typical forms:* safe exploration; hard constraints independent of learned policy; no self-learning after certification; change-control plans; third-party assessment of self-evolving systems.

*Not this code:* one-off pre-deployment testing goes to P122.

*Kind:* technical requirement. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 5.1% (physical AI 7.9%, general AI 3.4%). Agreement: 0.78.

**P019 Automated vehicles safer than human drivers.** The source holds that automated vehicles must be at least as safe as a careful human driver, obey traffic law, and should reduce crashes, injuries and deaths.

*Typical forms:* human-driver benchmark; avoid foreseeable accidents; traffic-law compliance; road safety gains from automation.

*Not this code:* the claim that safety must come before speed of deployment goes to P020.

*Kind:* policy goal. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 3.5% (physical AI 8.9%, general AI 0.2%). Agreement: 0.82.

**P020 Safety and precaution before deployment.** The source holds that safety must take priority over the pace of deployment: where risks are unproven or uncertain, deployment of AI, automated vehicles or robots should wait, be limited or be paused until safety is shown.

*Typical forms:* public safety paramount; safety as precondition for commercialisation; no exemptions that lower safety; precautionary principle; moratorium or pause.

*Not this code:* the performance benchmark against human drivers goes to P019; the testing procedure itself to P122; outright permanent bans to P112, P053 or P075.

*Kind:* ethical value. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 7.8% (physical AI 14%, general AI 4.0%). Agreement: 0.79.

**P021 Priority for vulnerable road users.** The source requires that vehicles and delivery robots in shared space detect, yield to and protect pedestrians, cyclists and other vulnerable road users.

*Typical forms:* yield to pedestrians; sidewalk speed and weight limits; no blocking of rights-of-way; extra protection for children and disabled people in traffic.

*Not this code:* accessibility of the vehicle for disabled passengers goes to P048.

*Kind:* technical requirement. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 1.3% (physical AI 3.5%, general AI 0%). Agreement: 0.88.

**P022 Drones must not endanger people.** The source requires that unmanned aircraft be operated so as not to endanger people, property or other aircraft, including distance from people, altitude limits and no-fly zones.

*Typical forms:* no reckless operation; no overflight of crowds; visual line of sight; no-fly zones over airports and sensitive sites; drone safety equal to manned aviation.

*Not this code:* registration and pilot certification go to P119; drone surveillance privacy to P052.

*Kind:* technical requirement. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 3.2% (physical AI 8.4%, general AI 0.0%). Agreement: 0.78.

**P023 Cybersecurity of AI and machines.** The source requires that AI systems and connected machines (vehicles, robots, drones, devices) be protected against attack, tampering and unauthorised control.

*Typical forms:* security by design; vehicle cybersecurity; protection of control links; security updates and support periods; secure model weights.

*Not this code:* data protection of personal information goes to P049.

*Kind:* technical requirement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 25% (physical AI 26%, general AI 24%). Agreement: 0.77.

## F03 Human control and oversight

Who keeps control over AI decisions and machines, and how that control is kept real.

**P024 Human oversight of AI systems.** The source requires that humans monitor and supervise AI systems while they operate and be able to intervene (human in or on the loop).

*Typical forms:* human supervision; human-in-the-loop; human oversight of medical and care robots.

*Not this code:* the broader claim that people stay in command of technology goes to P025; who takes the final decision to P026.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 22% (physical AI 25%, general AI 21%). Agreement: 0.80.

**P025 Human-in-command of technology.** The source holds that humans must remain in command of technology, deciding whether, when and how AI is used, so that technology stays a servant and never becomes uncontrollable.

*Typical forms:* human-in-command; technology as servant; human control over AI at all times; uncontrollable technology should not be pursued.

*Not this code:* operational monitoring of a system goes to P024.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 7.1% (physical AI 9.7%, general AI 5.4%). Agreement: 0.67.

**P026 Human makes the final decision.** The source holds that AI should support but not replace human decision-makers, so that a human takes the final decision, and people are not subject to solely automated decisions.

*Typical forms:* AI as decision support; no fully automated decisions; human judges and officials decide.

*Not this code:* a person's right to challenge a decision afterwards goes to P037; clinical decisions to P031.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 13% (physical AI 9.8%, general AI 16%). Agreement: 0.81.

**P027 Right to a human alternative.** The source holds that people should be able to refuse AI or robot interaction and reach a human or a non-digital alternative instead.

*Typical forms:* human handoff from chatbots; offline alternatives; right to refuse robot care; accommodation and alternative processes.

*Not this code:* review of a decision already taken goes to P037.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 2.9% (physical AI 1.7%, general AI 3.6%). Agreement: 0.71.

**P028 Calibrated trust, no overreliance.** The source holds that users should trust AI systems and robots only as far as warranted, verify outputs before relying on them, and avoid automation bias and loss of skills.

*Typical forms:* calibrated trust in robots; automation bias; human verification of outputs; preserving manual and professional skills.

*Not this code:* general public trust in AI as a policy aim goes to P091.

*Kind:* procedural requirement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 11% (physical AI 10%, general AI 12%). Agreement: 0.73.

**P029 Human can take back control.** The source requires that a driver, pilot, surgeon or remote operator be able to take back control of the vehicle or machine at any time, with clear transition demands.

*Typical forms:* manual override; driver retains control over assistance; remote pilot authority; remote control centre.

*Not this code:* human oversight of automated decisions goes to P024; control over weapons to P073.

*Kind:* technical requirement. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 4.4% (physical AI 11%, general AI 0.5%). Agreement: 0.76.

**P030 Human operator on board.** The source requires that a qualified human operator or staff member remain present on board or on site when automated vehicles, delivery robots or automated equipment operate.

*Typical forms:* human operator on AVs; on-board staff; local rather than distant remote operation.

*Not this code:* the technical ability to take over goes to P029; job protection as such to P058.

*Kind:* procedural requirement. *Scope:* specific to physical AI. *Origin:* found mainly in thin voices. Share of sources: 1.6% (physical AI 4.2%, general AI 0.0%). Agreement: 0.69.

**P031 Clinicians keep final judgment.** The source holds that nurses, doctors and other clinicians must keep professional judgment and the final say over clinical decisions in which AI is used.

*Typical forms:* nurse autonomy; ability to question AI; physician review of AI outputs.

*Not this code:* patient consent and dignity go to P068.

*Kind:* governance principle. *Scope:* general. *Origin:* found mainly in thin voices. Share of sources: 1.9% (physical AI 2.8%, general AI 1.3%). Agreement: 0.85.

## F04 Accountability, liability and redress

Who answers for AI and machine harms and what people can do when harmed or wrongly decided about.

**P032 Clear accountability for AI outcomes.** The source requires that organisations developing or deploying AI be clearly accountable for its outcomes, with designated responsibilities and governance arrangements.

*Typical forms:* accountable governance frameworks; designated officers; accountability of public bodies; frontier developers' duties; whistleblower protection.

*Not this code:* the claim that responsibility cannot pass to machines goes to P033; legal liability for damage to P034.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 30% (physical AI 26%, general AI 32%). Agreement: 0.79.

**P033 Responsibility stays with humans.** The source holds that moral and legal responsibility for what AI or robots do always rests with identifiable humans and cannot be transferred to machines.

*Typical forms:* no offloading of moral choice; traceable human accountability; accountability not transferable to machines.

*Not this code:* the legal-status question goes to P008; compensation rules to P034.

*Kind:* ethical value. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 13% (physical AI 19%, general AI 8.8%). Agreement: 0.86.

**P034 Clear liability for AI harms.** The source requires clear civil liability rules for damage caused by AI, including allocation along the value chain, reform of product liability or strict liability.

*Typical forms:* strict liability; burden of proof; liability of providers and deployers; medical AI liability.

*Not this code:* vehicles, robots and drones go to P035; insurance to P125.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 8.1% (physical AI 11%, general AI 6.6%). Agreement: 0.83.

**P035 Liability for autonomous machine harms.** The source requires clear rules on who is liable when an automated vehicle, robot or drone causes damage (manufacturer, owner, operator), including when no human drives.

*Typical forms:* automated system deemed operator; manufacturer liability for robot harm; owner or operator accountability without driver.

*Not this code:* AI liability in general goes to P034.

*Kind:* governance principle. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 5.9% (physical AI 14%, general AI 0.6%). Agreement: 0.79.

**P036 Redress and compensation for harm.** The source holds that people harmed by AI must have access to complaint mechanisms, remedies and compensation.

*Typical forms:* complaint procedures; right to remedy; compensation funds; equal compensation for victims.

*Not this code:* challenging an individual decision goes to P037.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 13% (physical AI 11%, general AI 14%). Agreement: 0.90.

**P037 Right to contest and human review.** The source holds that people affected by an AI-supported decision can challenge it and obtain review by a human.

*Typical forms:* appeal; human review of automated decisions; worker right to human review; procedural fairness.

*Not this code:* a human taking the decision in the first place goes to P026.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 8.1% (physical AI 3.4%, general AI 11%). Agreement: 0.77.

## F05 Transparency and explainability

What must be disclosed or explained about AI systems, their use and their limits.

**P038 Transparency about AI systems.** The source requires openness about AI systems: what they are, how they work, what data they were trained on and how they perform.

*Typical forms:* algorithmic transparency; training data summaries; documentation; platform transparency.

*Not this code:* explanation of individual decisions goes to P039; disclosure that AI is used to P041; government registers to P090.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 32% (physical AI 21%, general AI 38%). Agreement: 0.81.

**P039 Explainable AI decisions.** The source requires that AI decisions or outputs be explainable or understandable to the people affected or to those overseeing them.

*Typical forms:* right to explanation; interpretable models; meaningful information about logic.

*Not this code:* logs and audit trails go to P040.

*Kind:* technical requirement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 19% (physical AI 15%, general AI 21%). Agreement: 0.81.

**P040 Traceable and auditable operation.** The source requires that AI systems and autonomous machines keep records, logs or audit trails so that decisions and harms can be traced afterwards.

*Typical forms:* record-keeping; audit logs; tamper-evident logging; traceability of responsibility.

*Not this code:* vehicle and robot event data recorders for accidents go to P124.

*Kind:* technical requirement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 17% (physical AI 18%, general AI 16%). Agreement: 0.89.

**P041 Disclose AI interaction and content.** The source requires that people be told when they are interacting with AI and that AI-generated content be labelled or watermarked.

*Typical forms:* chatbot disclosure; AI must not pass as human; labelling of deepfakes; provenance and watermarking.

*Not this code:* deceptive robot design goes to P010.

*Kind:* procedural requirement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 12% (physical AI 5.0%, general AI 17%). Agreement: 0.90.

**P042 Honest information on automation limits.** The source requires that users and the public receive accurate information on what an automated system or machine can and cannot do, without misleading marketing.

*Typical forms:* no 'self-driving' overclaims; consumer information on automation limits; user instructions; error metrics; safety performance disclosure.

*Not this code:* general system transparency goes to P038.

*Kind:* procedural requirement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 11% (physical AI 15%, general AI 9.3%). Agreement: 0.67.

## F06 Fairness, inclusion and non-discrimination

Equal treatment, equitable access and fair distribution of benefits, including for disabled people.

**P043 Non-discrimination and bias prevention.** The source holds that AI must not discriminate and requires that bias be prevented, tested for and mitigated.

*Typical forms:* equal treatment; bias audits and testing across groups; representative training data; gender perspective; diverse development teams.

*Not this code:* access to AI benefits goes to P045; women's participation and gender equality as aims go to P044.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 28% (physical AI 17%, general AI 34%). Agreement: 0.89.

**P044 Gender equality and diversity.** The source holds that AI and robotics should advance gender equality and diversity: participation of women and under-represented groups in the field, attention to gendered impacts, and design that does not reinforce stereotypes.

*Typical forms:* women in AI; diverse and inclusive teams; gender-responsive policy; gendered impacts of automation.

*Not this code:* testing and mitigation of biased outputs go to P043; gendered robot design that deceives or demeans to P010.

*Kind:* ethical value. *Scope:* general. *Origin:* found across the corpus. Share of sources: 9.4% (physical AI 6.3%, general AI 11%). Agreement: 0.89.

**P045 Equitable access, no one left behind.** The source holds that access to AI and digital technology should be equitable so that no group is left behind and divides are not widened.

*Typical forms:* digital divide; affordable access; equal access in education and health.

*Not this code:* distribution of gains goes to P046; disability accessibility to P047.

*Kind:* policy goal. *Scope:* general. *Origin:* found across the corpus. Share of sources: 20% (physical AI 12%, general AI 24%). Agreement: 0.82.

**P046 Fair sharing of AI benefits.** The source holds that the benefits (and costs) of AI should be fairly distributed across society rather than captured by a few.

*Typical forms:* AI for social good and inclusion; inclusive growth; equitable distribution of benefits and costs.

*Not this code:* workers' share of productivity gains goes to P059.

*Kind:* policy goal. *Scope:* general. *Origin:* found across the corpus. Share of sources: 13% (physical AI 8.6%, general AI 16%). Agreement: 0.74.

**P047 Accessibility for disabled people.** The source holds that AI must be accessible to and designed with disabled people, in line with disability rights (CRPD, 'nothing about us without us').

*Typical forms:* accessibility by design; mandatory accessibility requirements; representative disability data; affordable assistive technology.

*Not this code:* accessibility of automated vehicles goes to P048.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found mainly in thin voices. Share of sources: 5.6% (physical AI 4.2%, general AI 6.5%). Agreement: 0.74.

**P048 Accessible automated vehicles.** The source requires that automated vehicles and mobility services be usable by disabled, older and underserved passengers (wheelchair access, non-visual interfaces).

*Typical forms:* accessible robotaxis; passenger accessibility; mobility access for underserved groups.

*Not this code:* pedestrian protection goes to P021.

*Kind:* right or entitlement. *Scope:* specific to physical AI. *Origin:* found mainly in thin voices. Share of sources: 1.1% (physical AI 2.6%, general AI 0.2%). Agreement: 0.39.

## F07 Privacy, data and surveillance

Protection of personal data and limits on surveillance, including data collected by machines in shared spaces.

**P049 Protect privacy and personal data.** The source requires that AI respect privacy and comply with data protection law in processing personal data, including health data.

*Typical forms:* data protection compliance; data security; patient data protection.

*Not this code:* consent and individual rights go to P050; minimisation and design to P051.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 36% (physical AI 23%, general AI 43%). Agreement: 0.91.

**P050 Consent and data subject rights.** The source holds that personal data may be used for AI only with informed consent or lawful basis, and that individuals keep rights of access, correction, erasure, objection and opt-out.

*Typical forms:* informed consent; withdrawal of consent; opt-out from training sets; data subject rights.

*Not this code:* collective or Indigenous consent goes to P096.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 13% (physical AI 8.3%, general AI 15%). Agreement: 0.76.

**P051 Data minimization and privacy by design.** The source requires that AI systems collect and keep only the data needed for a stated purpose, delete it in time, and build privacy protection into design.

*Typical forms:* purpose limitation; retention limits; de-identification; privacy by design.

*Not this code:* general data protection compliance goes to P049.

*Kind:* technical requirement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 13% (physical AI 7.5%, general AI 17%). Agreement: 0.81.

**P052 Privacy around robots, vehicles and drones.** The source requires that robots, vehicles, drones and connected devices protect the privacy of users and bystanders whose data their sensors collect, and give users control over that data.

*Typical forms:* vehicle data privacy; drone recording limits; bystander privacy; care robot data rights.

*Not this code:* police use of drones and biometrics goes to P054.

*Kind:* right or entitlement. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 4.8% (physical AI 11%, general AI 0.9%). Agreement: 0.77.

**P053 Ban mass surveillance and emotion recognition.** The source holds that biometric mass surveillance, remote identification in public space or emotion recognition should be banned.

*Typical forms:* ban on mass surveillance; protection of assembly; ban on emotion recognition.

*Not this code:* permitting such uses under strict conditions goes to P054.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 2.7% (physical AI 2.0%, general AI 3.2%). Agreement: 0.56.

**P054 Authorized, proportionate biometric surveillance.** The source requires that police or state use of facial recognition, biometric data or drone surveillance be strictly necessary, proportionate, legally based and authorised in advance.

*Typical forms:* warrant or court authorisation; narrow exceptions; safeguards for biometric data.

*Not this code:* an outright ban goes to P053.

*Kind:* procedural requirement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 3.8% (physical AI 3.6%, general AI 3.9%). Agreement: 0.78.

**P055 Data governed for public benefit.** The source holds that data should be governed and shared for public benefit, through open data, responsible sharing, data commons or public digital infrastructure.

*Typical forms:* open government data; data justice; data commons; public digital infrastructure; responsible data sharing.

*Not this code:* national control over data goes to P092; Indigenous control to P095; open-source models and open science go to P109.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 13% (physical AI 8.0%, general AI 17%). Agreement: 0.84.

## F08 Work and economic justice

The interests of workers and creators as AI and automation change work.

**P056 Augment, not replace, workers.** The source holds that AI and robots should augment people's work and capabilities rather than replace them.

*Typical forms:* augmentation; collaboration with humans; complement rather than replace.

*Not this code:* resisting specific job cuts goes to P058; teachers to P072.

*Kind:* ethical value. *Scope:* general. *Origin:* found across the corpus. Share of sources: 11% (physical AI 11%, general AI 11%). Agreement: 0.74.

**P057 Just transition for displaced workers.** The source holds that workers displaced or affected by AI and automation must be supported through social protection, retraining and a managed, just transition.

*Typical forms:* just transition; reskilling displaced workers; monitoring labour market impacts; social protection.

*Not this code:* general skills policy goes to P108.

*Kind:* policy goal. *Scope:* general. *Origin:* found across the corpus. Share of sources: 8.1% (physical AI 7.1%, general AI 8.6%). Agreement: 0.88.

**P058 Protect jobs against automation.** The source holds that existing jobs should be protected from automation (for example in ports, transport or driving), opposing or conditioning job-cutting deployment.

*Typical forms:* no redundancies from automation; no public subsidies for automation; protecting drivers and dockworkers.

*Not this code:* augmentation as design principle goes to P056; transition support to P057.

*Kind:* policy goal. *Scope:* general, with a physical-AI form. *Origin:* found mainly in thin voices. Share of sources: 1.3% (physical AI 1.3%, general AI 1.2%). Agreement: 0.56.

**P059 Workers share automation gains.** The source holds that workers should share in the productivity gains of AI and automation, including through pay, working time or tax measures.

*Typical forms:* technology must benefit workers; shorter working time; a robot or automation tax in support of workers.

*Not this code:* society-wide distribution goes to P046; opposition to a robot tax is not coded here (see P114).

*Kind:* policy goal. *Scope:* general. *Origin:* found across the corpus. Share of sources: 0.9% (physical AI 1.2%, general AI 0.6%). Agreement: 0.71.

**P060 Worker consultation on workplace AI.** The source requires that workers and their representatives be informed and consulted, or take part, before and during the introduction of AI at work.

*Typical forms:* social dialogue; advance notice; codetermination; works councils; worker input into design.

*Not this code:* binding negotiation goes to P061.

*Kind:* procedural requirement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 3.1% (physical AI 3.2%, general AI 3.1%). Agreement: 0.94.

**P061 Collective bargaining over technology.** The source holds that the introduction and use of AI and automation at work should be subject to collective bargaining with trade unions.

*Typical forms:* collective agreements on technology and data; union involvement.

*Not this code:* consultation without negotiation goes to P060.

*Kind:* procedural requirement. *Scope:* general. *Origin:* found mainly in thin voices. Share of sources: 0.8% (physical AI 0.6%, general AI 0.9%). Agreement: 0.89.

**P062 Worker data rights and monitoring limits.** The source holds that workplace monitoring must be limited and transparent, and that workers have rights over data collected about them and explanations of algorithmic decisions.

*Typical forms:* limits on workplace surveillance; worker data ownership; algorithmic transparency to workers.

*Not this code:* general privacy goes to P049.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found mainly in thin voices. Share of sources: 1.5% (physical AI 1.7%, general AI 1.4%). Agreement: 0.83.

**P063 Workers' rights under algorithmic management.** The source holds that algorithmic management must respect workers' rights: fair treatment, union rights, working-time limits and the right to disconnect.

*Typical forms:* no discriminatory algorithmic management; right to disconnect; protection of decent work.

*Not this code:* data and monitoring go to P062.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 1.6% (physical AI 1.1%, general AI 2.0%). Agreement: 0.68.

**P064 Occupational safety under automation.** The source holds that employers must protect workers' physical and mental health when introducing robots, AI and automation, and that robots should take over hazardous work.

*Typical forms:* employer duty to protect workers from robots; psychosocial risks of digital work; robots for dangerous tasks.

*Not this code:* machine design requirements go to P014.

*Kind:* governance principle. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 4.6% (physical AI 9.1%, general AI 1.9%). Agreement: 0.88.

**P065 Labor standards across AI value chain.** The source holds that binding labour standards should protect the hidden workers in AI value chains (data labelling, content moderation, sourcing).

*Typical forms:* fair pay and status for data workers; supply chain disclosure.

*Not this code:* workplace AI in the source's own country goes to P063.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found mainly in thin voices. Share of sources: 0.2% (physical AI 0.2%, general AI 0.2%). Agreement: 0.66.

**P066 Creators' rights and human authorship.** The source holds that creators' works may be used to train AI only with consent and remuneration, and that intellectual property rests on human authorship or inventorship.

*Typical forms:* consent and compensation for training data; copyright compliance; human authorship; performer likeness.

*Not this code:* deepfakes of a person go to P071.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 4.4% (physical AI 0.8%, general AI 6.7%). Agreement: 0.69.

## F09 Care, education and protected groups

Care relationships, patients, children and learners as settings needing special protection.

**P067 Right to human contact in care.** The source holds that robots and AI should supplement but not replace human care, so that people receiving care keep human contact and relationships.

*Typical forms:* robots supplement care; compassion; technology freeing staff time for contact.

*Not this code:* consent and dignity of care recipients goes to P068.

*Kind:* right or entitlement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 2.2% (physical AI 4.2%, general AI 1.0%). Agreement: 0.71.

**P068 Dignity and consent of care recipients.** The source requires that care and medical robots serve the needs, dignity, independence and informed consent of patients and care recipients, especially older people.

*Typical forms:* needs-led care robots; informed consent to robotic surgery; older persons' autonomy.

*Not this code:* human contact as such goes to P067.

*Kind:* right or entitlement. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 2.2% (physical AI 4.7%, general AI 0.7%). Agreement: 0.73.

**P069 Evidence-based medical AI and robotics.** The source requires that medical AI and robots be adopted only with clinical evidence of patient benefit and safety, resisting hype and commercial pressure.

*Typical forms:* clinical validation; pre-market evaluation; adverse-event reporting; patient benefit criterion.

*Not this code:* clinicians' authority goes to P031.

*Kind:* procedural requirement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 3.2% (physical AI 4.1%, general AI 2.6%). Agreement: 0.75.

**P070 Special protection for children.** The source holds that children require special protection from AI risks (including in schools and connected toys) in line with children's rights.

*Typical forms:* children's data; connected toys; age limits; safeguards for school AI.

*Not this code:* sexual abuse material goes to P071.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 6.8% (physical AI 3.8%, general AI 8.6%). Agreement: 0.87.

**P071 No sexual abuse imagery or deepfakes.** The source holds that AI must not be used to create sexual abuse material, non-consensual intimate or impersonating deepfakes, or child-like sex robots.

*Typical forms:* CSAM; non-consensual intimate imagery; digital replicas without consent; child-like sex dolls.

*Not this code:* election deepfakes go to P088; labelling to P041.

*Kind:* governance principle. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 3.0% (physical AI 1.1%, general AI 4.1%). Agreement: 0.84.

**P072 AI supports, not replaces, teachers.** The source holds that AI in education must support teachers, who keep supervision, autonomy and the human relationship with learners.

*Typical forms:* teacher supervision; teacher autonomy; teacher training on AI.

*Not this code:* student safeguards go to P070.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 1.5% (physical AI 0.7%, general AI 2.0%). Agreement: 0.82.

## F10 Peace, security and the use of force

Military and police uses of AI and robots, autonomous weapons and national security.

**P073 Meaningful human control over force.** The source requires meaningful human control or human judgment over weapons and the use of force, as a condition on how such systems are designed and used.

*Typical forms:* meaningful human control; appropriate levels of human judgment; limits on targets, time and area of operation.

*Not this code:* the moral claim that a machine must never decide to kill goes to P074; outright prohibition goes to P075 or P076.

*Kind:* governance principle. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 4.6% (physical AI 11%, general AI 0.7%). Agreement: 0.95.

**P074 No machine decision to kill.** The source holds that it is wrong in itself for a machine to decide to take or endanger a human life: such decisions must never be delegated to machines, on grounds of human dignity, conscience or humanity.

*Typical forms:* no delegation of life-and-death decisions; digital dehumanisation; Martens clause and public conscience; killing reduced to data processing.

*Not this code:* the operational requirement of human control goes to P073; a treaty ban goes to P075 or P076.

*Kind:* ethical value. *Scope:* specific to physical AI. *Origin:* found mainly in thin voices. Share of sources: 2.1% (physical AI 5.0%, general AI 0.2%). Agreement: 0.84.

**P075 Ban fully autonomous weapons.** The source calls for a general (often pre-emptive) ban on fully autonomous or lethal autonomous weapons, or for refusal to develop them.

*Typical forms:* pre-emptive ban; pledges by researchers and companies not to build them.

*Not this code:* prohibition of specific categories only goes to P076.

*Kind:* governance principle. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 1.5% (physical AI 3.3%, general AI 0.4%). Agreement: 0.91.

**P076 Prohibit unpredictable or anti-personnel weapons.** The source calls for prohibiting specific categories of autonomous weapons: those that are unpredictable or uncontrollable, cannot comply with IHL, or target people.

*Typical forms:* ICRC two-tier approach; ban on anti-personnel autonomous weapons; ban on systems that cannot be controlled.

*Not this code:* a ban on all autonomous weapons goes to P075; the dignity objection as such to P074.

*Kind:* governance principle. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 2.3% (physical AI 5.8%, general AI 0.1%). Agreement: 0.93.

**P077 Compliance with international humanitarian law.** The source holds that autonomous weapons and military AI must comply with international humanitarian (and human rights) law, including legal review of new weapons.

*Typical forms:* distinction, proportionality, precaution; Article 36 weapons review; protection of civilians.

*Not this code:* accountability for violations goes to P081.

*Kind:* governance principle. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 4.7% (physical AI 12%, general AI 0.4%). Agreement: 0.96.

**P078 Binding autonomous weapons treaty.** The source calls for negotiating a new legally binding international instrument on autonomous weapons.

*Typical forms:* urgent treaty negotiations; instruments outside the CCW.

*Not this code:* regulation through existing fora or political declarations goes to P079.

*Kind:* policy goal. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 2.1% (physical AI 5.1%, general AI 0.3%). Agreement: 0.87.

**P079 International arms control of military AI.** The source calls for international rules, restraint or arms control on military AI through existing fora and consensus, and for avoiding an AI arms race.

*Typical forms:* CCW as forum; consensus-based normative framework; arms race prevention; no AI in nuclear command and control.

*Not this code:* a new binding treaty goes to P078; the general commitment to peaceful use goes to P080.

*Kind:* governance principle. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 3.9% (physical AI 8.8%, general AI 0.9%). Agreement: 0.77.

**P080 Technology for peace, not war.** The source holds that AI and robots should be developed and used for peaceful purposes and to build peace among peoples, or rejects their militarisation as such.

*Typical forms:* exclusively peaceful use; AI for peace and fraternity; researchers' or companies' refusal of military work.

*Not this code:* arms control arrangements go to P079; bans on autonomous weapons to P075 or P076.

*Kind:* ethical value. *Scope:* general, with a physical-AI form. *Origin:* found mainly in thin voices. Share of sources: 1.0% (physical AI 1.2%, general AI 0.9%). Agreement: 0.91.

**P081 Responsible, accountable military AI.** The source requires military AI to be reliable, predictable, traceable and governable, and that states and commanders remain accountable for harms caused by autonomous weapons.

*Typical forms:* command responsibility; state responsibility; reliability and traceability principles for defence AI.

*Not this code:* human control at the point of force goes to P073.

*Kind:* governance principle. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 3.7% (physical AI 8.8%, general AI 0.6%). Agreement: 0.90.

**P082 Military advantage from AI and robots.** The source holds that armed forces should adopt AI and robots to gain military advantage or reduce risk to personnel.

*Typical forms:* force multiplier; uncrewed systems; rapid acquisition.

*Not this code:* national security in general goes to P084.

*Kind:* policy goal. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 5.1% (physical AI 8.7%, general AI 2.9%). Agreement: 0.85.

**P083 No armed police or civilian robots.** The source holds that police robots and drones, and general-purpose civilian robots, must not be armed or used to apply lethal force.

*Typical forms:* ban weaponised police robots; no autonomous weapons in law enforcement; no weapons on general-purpose robots or drones.

*Not this code:* military autonomous weapons go to P075.

*Kind:* governance principle. *Scope:* specific to physical AI. *Origin:* found mainly in thin voices. Share of sources: 0.6% (physical AI 1.6%, general AI 0.0%).

**P084 National security.** The source holds that AI governance should protect national security, critical infrastructure and strategic technology from adversaries.

*Typical forms:* export controls; counter-drone authority; protecting AI assets; resilient supply chains.

*Not this code:* military use of AI goes to P082.

*Kind:* policy goal. *Scope:* general. *Origin:* found across the corpus. Share of sources: 12% (physical AI 12%, general AI 11%). Agreement: 0.70.

## F11 Democracy, participation and who decides

Who takes part in governing AI, the integrity of democratic life and the public's trust.

**P085 Multi-stakeholder governance.** The source holds that AI should be governed with the involvement of government, industry, academia, civil society and other stakeholders.

*Typical forms:* civil society involvement; co-regulation; shared stewardship.

*Not this code:* involvement of the general public goes to P086; affected users in design to P087.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 30% (physical AI 24%, general AI 33%). Agreement: 0.71.

**P086 Public participation and deliberation.** The source requires that the public be consulted or take part in deliberation before AI or robots are deployed or rules are made.

*Typical forms:* public consultation; citizen panels; public input.

*Not this code:* stakeholder bodies go to P085.

*Kind:* procedural requirement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 13% (physical AI 8.4%, general AI 16%). Agreement: 0.66.

**P087 Participatory co-design with affected people.** The source requires that the people affected by an AI system or robot (users, patients, workers, communities, disabled people) take part in its design.

*Typical forms:* co-design; nothing about us without us; lived experience; involving operators in design.

*Not this code:* consultation on policy goes to P086.

*Kind:* procedural requirement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 6.6% (physical AI 6.4%, general AI 6.7%). Agreement: 0.74.

**P088 Protect democracy and information integrity.** The source holds that AI must not undermine democratic institutions and values, and that AI-driven disinformation and election manipulation must be countered.

*Typical forms:* democratic values; disinformation; election deepfakes.

*Not this code:* concentration of power goes to P089.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 9.9% (physical AI 4.7%, general AI 13%). Agreement: 0.75.

**P089 Curb concentrated tech power.** The source holds that market concentration and the power of large technology companies over AI should be curbed through competition law or public oversight.

*Typical forms:* anti-monopoly; fair competition; no algorithmic collusion; public accountability of platforms.

*Not this code:* SME burden relief goes to P114.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 4.0% (physical AI 1.8%, general AI 5.4%). Agreement: 0.55.

**P090 Lawful, transparent government AI.** The source requires that public authorities use AI only within the law and openly, with public registers or disclosure of the algorithms they use.

*Typical forms:* algorithm registers; lawful administrative decisions; public-sector accountability.

*Not this code:* public-service improvement as a goal goes to P107.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 5.8% (physical AI 2.1%, general AI 8.1%). Agreement: 0.62.

**P091 Public trust in AI.** The source holds that building or keeping public trust in AI is an aim of governance.

*Typical forms:* trust-based adoption; government building trust.

*Not this code:* individual users' calibrated trust goes to P028.

*Kind:* policy goal. *Scope:* general. *Origin:* found across the corpus. Share of sources: 16% (physical AI 11%, general AI 19%). Agreement: 0.67.

## F12 Sovereignty, global justice and plural worldviews

Control over technology and data by nations, regions and Indigenous peoples, and the place of cultural and religious traditions.

**P092 National technological and data sovereignty.** The source holds that a nation or region should control its own AI capabilities, compute, data and infrastructure and reduce dependence on foreign providers.

*Typical forms:* technological sovereignty; data residency; self-reliance; strategic autonomy.

*Not this code:* Indigenous sovereignty goes to P095; Global South equity to P093.

*Kind:* policy goal. *Scope:* general. *Origin:* found across the corpus. Share of sources: 15% (physical AI 10%, general AI 17%). Agreement: 0.84.

**P093 Global South voice and equity.** The source holds that African, Global South or developing countries must have a voice in global AI governance and an equitable share of AI's benefits, built on their own needs.

*Typical forms:* African-centred AI; developing countries' voice; regional sovereignty.

*Not this code:* general international cooperation goes to P094.

*Kind:* governance principle. *Scope:* general. *Origin:* found mainly in thin voices. Share of sources: 4.1% (physical AI 2.2%, general AI 5.4%). Agreement: 0.90.

**P094 International cooperation and harmonization.** The source holds that states should cooperate internationally on AI governance and harmonise or make interoperable their rules and standards.

*Typical forms:* international cooperation; harmonisation; interoperability of frameworks; mutual recognition.

*Not this code:* Global South voice goes to P093.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 29% (physical AI 26%, general AI 30%). Agreement: 0.76.

**P095 Indigenous data sovereignty.** The source holds that Indigenous peoples have the right to govern data about them, their lands and their knowledge (CARE, OCAP, Maori data sovereignty).

*Typical forms:* Indigenous data governance; Indigenous language data; benefit sharing.

*Not this code:* consent processes go to P096; participation and Treaty partnership to P097.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found mainly in thin voices. Share of sources: 0.6% (physical AI 0.2%, general AI 0.8%). Agreement: 0.89.

**P096 Free, prior and informed consent.** The source requires free, prior and informed consent of affected peoples or communities before AI is developed or deployed on or with them.

*Typical forms:* FPIC; nation-to-nation consultation.

*Not this code:* individual data consent goes to P050.

*Kind:* right or entitlement. *Scope:* general. *Origin:* found mainly in thin voices. Share of sources: 0.2% (physical AI 0%, general AI 0.2%). Agreement: 0.57.

**P097 Indigenous participation and treaty partnership.** The source holds that Indigenous peoples should lead or take part in AI governance as partners, in line with self-determination and treaties (for example Te Tiriti o Waitangi).

*Typical forms:* Indigenous-led governance; Treaty partnership; self-determination and land rights.

*Not this code:* data control goes to P095.

*Kind:* governance principle. *Scope:* general. *Origin:* found mainly in thin voices. Share of sources: 0.8% (physical AI 0.4%, general AI 1.0%). Agreement: 0.66.

**P098 Culturally grounded AI and ethics.** The source holds that AI and AI ethics should reflect local languages, cultures and value traditions (for example Ubuntu) rather than a single universal framework.

*Typical forms:* local languages; Pacific and African values; critique of universalist ethics.

*Not this code:* national control of AI goes to P092.

*Kind:* ethical value. *Scope:* general. *Origin:* found mainly in thin voices. Share of sources: 7.1% (physical AI 4.5%, general AI 8.8%). Agreement: 0.88.

**P099 Religious ministry stays human.** The source holds that religious roles (ministry, preaching, pastoral care, religious rulings) must not be taken over by AI.

*Typical forms:* no AI ministers; human mufti issues fatwas.

*Not this code:* AI use consistent with faith values generally goes to P100.

*Kind:* ethical value. *Scope:* general. *Origin:* found mainly in thin voices. Share of sources: 0.0% (physical AI 0.0%, general AI 0.0%).

**P100 AI use faithful to religious teaching.** The source holds that AI should be developed and used in a way consistent with a religious tradition's teaching (covenant, imago Dei, stewardship, prohibitions on human-like forms).

*Typical forms:* respectful portrayal of religion; theological grounding of human worth.

*Not this code:* religious roles go to P099.

*Kind:* ethical value. *Scope:* general. *Origin:* found mainly in thin voices. Share of sources: 0.6% (physical AI 0.8%, general AI 0.4%). Agreement: 0.82.

## F13 Environment and sustainable development

Environmental footprint of AI and machines and their contribution to sustainable development.

**P101 Minimize environmental footprint.** The source requires that the environmental impacts of AI and machines (energy, water, emissions, land, noise, wildlife) be assessed and minimised.

*Typical forms:* low-carbon AI; data centre limits; drone noise; creation stewardship; durability, repair and recycling of machines; responsibility to future generations; wildlife and animals.

*Not this code:* AI as a tool for sustainable development goes to P102.

*Kind:* governance principle. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 13% (physical AI 13%, general AI 13%). Agreement: 0.78.

**P102 AI for sustainable development.** The source holds that AI should be used to advance sustainable development and the SDGs.

*Typical forms:* inclusive sustainable growth; sustainable drone services.

*Not this code:* reducing AI's own footprint goes to P101.

*Kind:* policy goal. *Scope:* general. *Origin:* found across the corpus. Share of sources: 14% (physical AI 9.6%, general AI 17%). Agreement: 0.67.

**P103 Automated mobility for public benefit.** The source holds that automated mobility should strengthen public transport, reduce congestion and serve equity and liveability.

*Typical forms:* public transport; less congestion; equity in mobility automation.

*Not this code:* road safety goes to P019.

*Kind:* policy goal. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 2.3% (physical AI 5.2%, general AI 0.6%). Agreement: 0.68.

## F14 Innovation, knowledge, skills and public goals

Policy goals that governance documents pursue (innovation, competitiveness, industry, public services) and the knowledge base behind them: skills, open science and research ethics.

**P104 Promote innovation and competitiveness.** The source holds that AI innovation, adoption and competitiveness should be promoted, including national leadership and cross-sector collaboration.

*Typical forms:* economic growth; productivity; national AI leadership; support for SMEs and start-ups; investment in research.

*Not this code:* weighing innovation against protection goes to P105; robotics industry to P106.

*Kind:* policy goal. *Scope:* general. *Origin:* found across the corpus. Share of sources: 50% (physical AI 36%, general AI 58%). Agreement: 0.81.

**P105 Balance innovation and protection.** The source holds that governance must balance the benefits of AI and innovation against risks and the protection of rights and safety.

*Typical forms:* harness opportunities while managing risks; weigh benefits against risks.

*Not this code:* a one-sided call for promotion goes to P104.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 39% (physical AI 30%, general AI 44%). Agreement: 0.67.

**P106 Promote robotics, drone and AV industries.** The source holds that the state should promote the robotics, drone or automated vehicle industry and speed up deployment.

*Typical forms:* industrial policy for robots; drone industry growth; pilots and procurement; enabling infrastructure (roads, airspace, connectivity).

*Not this code:* general AI innovation goes to P104.

*Kind:* policy goal. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 13% (physical AI 27%, general AI 3.7%). Agreement: 0.66.

**P107 AI to improve public services.** The source holds that governments should adopt AI to improve public services, efficiency or access to justice.

*Typical forms:* public-sector adoption; efficiency of courts; AI tools for policing.

*Not this code:* lawful use and transparency go to P090.

*Kind:* policy goal. *Scope:* general. *Origin:* found across the corpus. Share of sources: 24% (physical AI 9.8%, general AI 34%). Agreement: 0.91.

**P108 AI literacy and lifelong skills.** The source holds that people should acquire AI literacy and digital skills through education and lifelong learning.

*Typical forms:* critical AI literacy; workforce upskilling; digital skills; public education.

*Not this code:* retraining of displaced workers goes to P057.

*Kind:* policy goal. *Scope:* general. *Origin:* found across the corpus. Share of sources: 34% (physical AI 21%, general AI 42%). Agreement: 0.82.

**P109 Open science and open source.** The source holds that AI research, models, software or tools should be open (open source, open science, open access) so that knowledge is shared, scrutinised and built on.

*Typical forms:* open-source models; open research; shared testbeds and benchmarks; open access to publicly funded research.

*Not this code:* open government data and data commons go to P055; open technical standards to P120.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 7.3% (physical AI 5.2%, general AI 8.6%). Agreement: 0.76.

**P110 Research integrity and professional ethics.** The source requires that AI and robotics research and engineering be carried out ethically and rigorously: ethics review, protection of research participants, honest and reproducible reporting, and professional codes of conduct for researchers and engineers.

*Typical forms:* research ethics review; responsible research and innovation; codes of ethics for roboticists and engineers; scientific rigour.

*Not this code:* ethics of the deployed system goes to P006; clinical evidence for medical products to P069.

*Kind:* procedural requirement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 8.4% (physical AI 11%, general AI 6.6%). Agreement: 0.70.

## F15 Regulatory approach and legal frameworks

Stances on how and by whom AI and autonomous machines should be regulated.

**P111 Risk-tiered regulation.** The source holds that regulation should be proportionate to risk, with stricter requirements for high-risk AI.

*Typical forms:* risk-based approach; high-risk requirements; proportionality; risk-proportionate drone categories.

*Not this code:* outright bans go to P112; light-touch preference to P114.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 17% (physical AI 15%, general AI 19%). Agreement: 0.80.

**P112 Prohibit unacceptable AI practices.** The source holds that certain AI practices (such as social scoring or manipulation) should be prohibited outright as red lines.

*Typical forms:* unacceptable-risk practices; social scoring; manipulative AI; red lines.

*Not this code:* mass surveillance and emotion recognition go to P053.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 5.9% (physical AI 4.0%, general AI 7.1%). Agreement: 0.70.

**P113 Binding law over self-regulation.** The source holds that AI must be governed by binding law with enforcement rather than voluntary codes or self-regulation, without broad exemptions.

*Typical forms:* hard law; no exemptions for government or security; governments should regulate.

*Not this code:* the opposite preference goes to P114.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 11% (physical AI 10%, general AI 11%). Agreement: 0.69.

**P114 Innovation-friendly, proportionate regulation.** The source holds that AI regulation should be light-touch, technology-neutral, flexible or principles-based, avoid hindering innovation and spare small firms disproportionate burdens.

*Typical forms:* soft law first; regulate only where needed; technology neutrality; SME relief.

*Not this code:* binding law preference goes to P113.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 18% (physical AI 16%, general AI 19%). Agreement: 0.77.

**P115 Adapt law to new technology.** The source holds that existing law should be clarified or updated so that it applies to AI with legal certainty.

*Typical forms:* legal certainty; updating legal concepts; existing law first.

*Not this code:* dedicated robot or vehicle law goes to P116.

*Kind:* governance principle. *Scope:* general. *Origin:* found across the corpus. Share of sources: 22% (physical AI 25%, general AI 20%). Agreement: 0.70.

**P116 Dedicated law for autonomous machines.** The source holds that robots, automated vehicles or drones need a dedicated legal framework that defines their status and conditions of operation.

*Typical forms:* robot law; automated driving acts; drone frameworks.

*Not this code:* AI law in general goes to P115.

*Kind:* governance principle. *Scope:* specific to physical AI. *Origin:* found across the corpus. Share of sources: 8.3% (physical AI 21%, general AI 0.6%). Agreement: 0.64.

**P117 Uniform national rules.** The source holds that rules for AI or autonomous machines should be uniform at national or federal level, pre-empting local or state rules.

*Typical forms:* pre-emption; no local bans; exclusive state regulation.

*Not this code:* the opposite position goes to P118.

*Kind:* governance principle. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 3.8% (physical AI 6.2%, general AI 2.4%). Agreement: 0.49.

**P118 Preserve state and local authority.** The source holds that states, cities and communities must keep authority to set stricter rules for AI and autonomous machines in their territory.

*Typical forms:* no federal pre-emption; city control of streets; community oversight.

*Not this code:* national uniformity goes to P117.

*Kind:* governance principle. *Scope:* general, with a physical-AI form. *Origin:* found mainly in thin voices. Share of sources: 1.1% (physical AI 2.0%, general AI 0.6%). Agreement: 0.72.

## F16 Assurance and enforcement mechanisms

Procedural and institutional tools that put governance into practice: authorisation, standards, testing, reporting, insurance, assessment and enforcement.

**P119 Authorization, licensing and registration.** The source requires prior authorisation, permits, licensing or registration of AI systems, machines or their operators, with power to suspend or revoke.

*Typical forms:* drone registration and remote ID; operator certification and training; AV permits; permit revocation.

*Not this code:* testing permits go to P123.

*Kind:* procedural requirement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 13% (physical AI 25%, general AI 6.2%). Agreement: 0.79.

**P120 Technical standards.** The source holds that AI systems or machines should meet technical standards, including mandatory safety standards for robots and vehicles and open, interoperable standards.

*Typical forms:* harmonised standards; robot safety standards; vehicle safety standards; open interfaces.

*Not this code:* third-party checking against standards goes to P121.

*Kind:* procedural requirement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 24% (physical AI 32%, general AI 20%). Agreement: 0.78.

**P121 Certification and conformity assessment.** The source requires that AI systems or machines be certified or undergo conformity assessment or type approval before being placed on the market.

*Typical forms:* type approval; independent certification; manufacturer conformity duties; recalls.

*Not this code:* independent audits of AI in use go to P126.

*Kind:* procedural requirement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 12% (physical AI 20%, general AI 7.1%). Agreement: 0.76.

**P122 Lifecycle testing and monitoring.** The source requires that AI systems and machines be tested, verified and validated before deployment and monitored in use.

*Typical forms:* pre-deployment testing; verification and validation; red-teaming; post-market monitoring.

*Not this code:* permits for testing on public roads go to P123.

*Kind:* procedural requirement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 28% (physical AI 33%, general AI 25%). Agreement: 0.77.

**P123 Testing permits and sandboxes.** The source supports or requires permitted real-world trials and regulatory sandboxes under safeguards before full deployment.

*Typical forms:* road-testing permits; phased testing; sandboxes; public notice of trials.

*Not this code:* testing as a general obligation goes to P122.

*Kind:* procedural requirement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 14% (physical AI 18%, general AI 12%). Agreement: 0.83.

**P124 Incident reporting and data recorders.** The source requires reporting and investigation of incidents and accidents, event data recording, and emergency response arrangements.

*Typical forms:* mandatory crash reporting; event data recorders; black boxes for robots; no-blame investigation; first responder interaction.

*Not this code:* logs for general traceability go to P040.

*Kind:* procedural requirement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 10% (physical AI 16%, general AI 6.7%). Agreement: 0.85.

**P125 Mandatory insurance.** The source requires compulsory insurance (or compensation funds) for operators or owners of AI systems or autonomous machines.

*Typical forms:* third-party liability insurance; compensation funds.

*Not this code:* compensation rights go to P036.

*Kind:* procedural requirement. *Scope:* general, with a physical-AI form. *Origin:* found across the corpus. Share of sources: 4.5% (physical AI 11%, general AI 0.5%). Agreement: 0.95.

**P126 Impact assessment and audit.** The source requires assessment of AI risks or impacts on rights and society before or during deployment, or independent audit.

*Typical forms:* rights impact assessment; DPIA; lifecycle risk management; third-party audit; human rights due diligence.

*Not this code:* conformity assessment for market access goes to P121.

*Kind:* procedural requirement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 27% (physical AI 22%, general AI 30%). Agreement: 0.74.

**P127 Public procurement conditions.** The source requires or proposes that public bodies use procurement rules or purchasing conditions (standards, assessments, contract clauses) to make the AI and machines they buy safe, lawful and accountable.

*Typical forms:* procurement standards; contract clauses; vendor requirements; buy only assessed systems.

*Not this code:* government adoption of AI as a goal goes to P107; openness about government use to P090.

*Kind:* procedural requirement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 5.9% (physical AI 4.1%, general AI 7.1%). Agreement: 0.70.

**P128 Capable regulators and enforcement.** The source requires capable, coordinated and independent oversight bodies and effective enforcement, sanctions and penalties.

*Typical forms:* regulator capacity; coordination; independent oversight body; penalties.

*Not this code:* legal frameworks themselves go to P115.

*Kind:* procedural requirement. *Scope:* general. *Origin:* found across the corpus. Share of sources: 24% (physical AI 22%, general AI 25%). Agreement: 0.70.
