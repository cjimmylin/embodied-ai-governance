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

Accounting: 265 documents were collected. Eight were already in the main corpus and are counted there. Of the other 257, one was judged by the reading not to be about AI and four were near-duplicates of other documents, leaving [[N_SUPP_ADDED]] supplementary documents in the analysis sets. The next table gives the voice as analyzed of the 261 collected documents that are not near-duplicates (the eight already in the main corpus and the one not about AI included).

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

Languages of the 257 documents not already in the main corpus: English 215, Spanish 12, German 9, French 7, Korean 4, Norwegian 3, Portuguese 2, Swedish 2, Italian 1, Dutch 1, Danish 1. Physical AI central or relevant: [[N_SUPP_PHYSICAL]] of the [[N_SUPP_ADDED]] supplementary documents in the analysis.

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

Coverage: [[N_PASS2_MAIN]] main-corpus sources and [[N_PASS2_SUPP]] supplement documents coded; [[N_PASS2_NOTCODABLE]] marked not codable. Quotes: [[N_PASS2_QUOTES]], of which [[PASS2_QUOTE_RATE]] were found verbatim. On the closed layer the main set holds [[N_MAIN]] sources ([[N_PHYSICAL]] physical-AI, [[N_GENERAL]] general-AI; [[N_NORMATIVE]] normative)..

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

- Repeat coding of 300 random sources by the small model in the second pass, to measure run-to-run consistency: [[N_RETEST]] sources coded twice, cell agreement [[RETEST_AGREE]], kappa [[RETEST_KAPPA]], median kappa per principle [[RETEST_MEDIAN_KAPPA]].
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
| 13 | Quotes not found in the text | 4.1% of first-pass quotes; [[PASS2_QUOTE_MISS]] of second-pass quotes | Flagged in the statement and quote tables | Not removed from the matrix: a statement whose quote is not found still counts. Some are paraphrases or translations of a real passage; some may be invented Dropping first-pass statements whose quote was not found changes the open-layer prevalence of principles very little (Spearman correlation of the two rankings [[QUOTE_ROBUST_RHO]]; largest change [[QUOTE_ROBUST_MAX]] percentage points) |
| 14 | Issuer country codes | Not counted | Common variants corrected; "NA" treated as "not applicable" because the readings use it that way | A Namibian source coded "NA" would lose its country |
| 15 | One organization written several ways | Not counted | Organization is the first issuer name, lower-cased | Spelling variants and translations of one name are not merged, so clustering on organization is somewhat too fine |
| 16 | Joint and multi-country sources | Not counted | First-named issuer used for voice, country and organization | Co-issuers are not credited |
| 17 | Voice for supplement documents | 261 documents | Collection group overrides the reading for labor, faith and Indigenous bodies | Other supplement documents rely on the reading's issuer type |
| 18 | Instructions embedded in source texts | Not counted | Every prompt tells the model to treat the text as material and not to follow instructions in it | Not tested |
| 19 | Same model family throughout | All coding | Larger models of the family re-read samples | Shared blind spots cannot be detected without human coding |

## A.11 Validation plan

Human validation has not been done. Every agreement figure in A.9 is between models, and models of one family may share misreadings; model errors may also differ by kind of source, which can bias group comparisons (Ashwin et al., 2025). Validation against human judgment is needed for each task (Pangakis et al., 2023).

The validation kit (prepared with this report, not yet used):

- **Sample.** A stratified sample of sources from the main set and the supplement, with strata for voice (thin voices oversampled), physical AI against general AI, and language ([[N_VAL_SOURCES]] sources for blind coding and [[N_VAL_CELLS]] positive codes for the precision check; allocation in the kit's instructions).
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

Because "main" requires a reading in the chosen layer, its size on the closed layer is [[N_MAIN]]. On the open layer it is 6,765.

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
