# Physical-AI governance list

A second, independent way of narrowing the collection (26,402 rows, 24,032 distinct
links) to the documents that inform the governance of physical AI: robots, automated
vehicles, drones, autonomous vessels and weapons, exoskeletons, embodied AI.

The earlier pass (`refilter/`) filtered on access first: a link had to open, match its
listing and give full text before anyone asked what it was about. This pass asks the
question of relevance first, of every link, and then spends the effort of getting at the
text only where it matters. Each document on the final list carries quotes that a script
checked against its text.

Only code and aggregate counts are kept here. The lists themselves hold the team's
link-level data and stay out of the repository.

## Result

| List | What it holds | Links | Documents |
|---|---|---:|---:|
| A. Verified | Read in full; specific governance content on physical AI; quotes checked | 1,449 | 1,358 |
| B. Full text not open | On topic, but only an abstract, catalogue record or landing page could be read | 953 | 924 |
| C. Relevant but general | Read in full; physical-AI governance only in general terms | 763 | 745 |
| D. Could not be read | The listing points to physical-AI governance; no text could be obtained | 784 | 784 |
| E. Framework instruments | Instruments that at least three list-A sources cite, held in the collection | | 111 |
| F. Cited but not held | The same, not in the collection | | 73 |
| X. Excluded | Everything else, each with a reason | 20,083 | |

List A by perspective: 517 governance analyses, 509 instruments (laws, regulations,
standards, treaty texts), 189 pieces of official guidance, 143 stakeholder positions.
It covers 113 jurisdictions. By system (a document can cover several): drones 476,
robots in general 407, road vehicles 404, autonomous weapons 280, service robots 167,
industrial robots 162, care and companion robots 126, surgical and medical robots 121,
humanoids 65, vessels and rail 58, embodied AI 54, exoskeletons 48, farm robots 30,
police and security robots 27.

Of the 73 instruments on list F, 19 are specifically about physical AI and are worth
adding to the collection (among them UN General Assembly resolution 78/241 and the CCW
Guiding Principles on lethal autonomous weapons systems); an official address was found
for 70 of the 73.

No link on list A is dead: 15 dead links were replaced by a working copy or a new
address, and the remaining links that an automated reader cannot open were read from
another copy that the list names.

## Method

| Stage | Script | What it does |
|---|---|---|
| 0 | `s0_fetch.py`, `s0_reextract.py` | Fetches every link with a crawler that says what it is; keeps text and HTML. 15,379 links gave readable text. |
| 1 | `s1_triage.py`, `s2_features.py` | Screens every listing (title, issuer, type) for physical AI, so a link that does not open still counts. Counts physical-AI terms in each text (about 40 languages). Routes each link: 6,390 texts to the readers; 8,989 opened but show no sign of physical AI; 2,360 have no text but a listing that may matter, and go to repair; 6,293 have no text and nothing in the listing that points to physical-AI governance. |
| 2 | `s2_repair.py`, `s2_render.py`, `s2_follow.py` | Looks for another copy, only for links that matter (2,479 tried): official mirrors (EU Publications Office, UN documents, govinfo, Federal Register, Japan e-Gov) 112; open-access copies 110; abstracts 611; ISO catalogue records 183; Internet Archive copies located 457; pages built by script rendered 173 of 321; landing pages followed to their document 309 of 520. A web search for 130 dead links found a working new address for 31. |
| 3 | `s3_read.py` | Two readers from different model families read each text and must quote it. The script checks every quote against the text. |
| 4 | `s4_decide.py` | Agreement of the two settles a source. A third reader breaks ties. A stronger reader, shown more of the text, has the final word wherever a 2-to-1 vote put a source on the list, or kept it off against a vote in favour (493 sources). |
| 5 | `s5_assemble.py`, `cite_cluster.py`, `cite_match.py` | Merges links to the same document, builds the lists, and mines the instruments that list-A sources cite (lists E and F). |
| 6 | `s6_audit.py` | Draws samples of each list for the stronger reader and scores them. |

A source is on list A when the text read is the document itself, physical AI is central
or a substantial part of it, it is an instrument, official guidance, a governance
analysis or a stakeholder position, it holds specific governance content, and at least
one quote was found in its text.

Bot checks are never circumvented and no browser identity is borrowed. Sites that turn
the crawler away are reached through official mirrors or open copies, or go to list D
for a person to open.

## How sure

A stronger reader re-read random samples (`results/audit.json`).

| Question | Sample | Finding |
|---|---|---|
| Are list-A entries right, where the first two readers agreed? | 60 | 57 confirmed; 2 only general; 1 off topic. That is 95%; with a sample of 60 the true share is probably between 86% and 98%. |
| Are they right where the readers split 2 to 1? | 40 | Only 16 confirmed. So every such case was re-read and decided by the stronger reader, not sampled. |
| Did the readers reject documents that belong? | 150 judged out | 1 belonged, and it was a 2-to-1 case. All 2-to-1 rejections with a vote in favour were then re-read: 11 of 149 were restored. |
| Does list C hide list-A documents? | 40 | None. |
| Did the term screen miss documents? | 400 never sent to the readers | None belonged on the list. |

## Compared with the earlier pass

The earlier pass ended with 8,691 sources (8,981 in its first version) that passed its
link filters, on every AI-governance topic, of which 825 were labelled a governance
document about physical AI by either of its two readers. Of those 825, 552 are on list
A here, 113 on list C, 38 on lists B and D, and 122 are excluded, 95 of them because
physical AI is mentioned only in passing.

List A has 897 links the earlier pass did not select. 452 never reached its readers
because the link failed an access filter. 445 were read and judged about physical AI
but not a governance document: mostly scholarly analyses (315) and stakeholder
positions (89). This list keeps them, marked by perspective, so they can be filtered
out.

## Limits

- The Internet Archive's page host cannot be reached from the build environment, so
  archived copies are located but not read: such entries are on list D with their
  archive address.
- 404 list-D links should open in a browser but refuse automated readers or answer
  with nothing; 284 are papers with no open copy or abstract. Each row says what would
  unlock it and how strongly the listing points to a governance document (109 high).
  The team keeps its own saved text for 109 list-D and 112 list-B links; reading those
  would settle them.
- "No answer" from a site is not proof the link is dead: some sites drop connections
  from data-centre networks.
- For long texts the readers see the start and passages around physical-AI terms
  spread through the whole text, not every page.
- Horizontal instruments (machinery, product liability, the AI Act) say little about
  physical AI in their own words, so they are on list E, not A, unless they have a
  substantial part on it.
- Jurisdiction, year, issuer and form are as the readers found them, not hand-checked.
- Language versions of the same act are merged where an identifier ties them (EU acts);
  elsewhere a translation can appear as a separate document.

## Cost

About 38 US dollars of model calls through OpenRouter: listing screen 3.30, two first
readers 13.59, third reader 2.60, stronger reader 10.99, audits 5.77, citation mining
1.01, pilots and the recovered addresses 0.48.

## Reproduce

```bash
python3 -I scripts/s0_fetch.py links.csv work/fetch2 --shard 0/4        # one process per shard
python3 -I scripts/s0_reextract.py work/fetch2
python3 -I scripts/s1_triage.py ...                                     # listing screen
python3 -I scripts/s2_features.py ...                                   # routing
python3 -I scripts/s2_repair.py repair_keys.csv work/repair
CHROMIUM_PATH=/opt/pw-browsers/chromium python3 scripts/s2_render.py render_keys.csv work/fetch2 work/render
python3 -I scripts/s2_follow.py follow_keys.csv work/fetch2 work/follow
python3 -I scripts/s3_read.py items_read.jsonl work/read/read_luna.jsonl --model openai/gpt-6-luna
python3 -I scripts/s3_read.py items_read.jsonl work/read/read_haiku.jsonl --model anthropic/claude-haiku-5.5
python3 -I scripts/s4_decide.py items_read.jsonl work/read/main read_luna.jsonl read_haiku.jsonl read_deepseek.jsonl --arbiter esc_sonnet.jsonl
python3 -I scripts/s5_assemble.py work work/out --cite work/cite --audit work/out/audit.json
python3 -I scripts/s6_audit.py sample work && python3 -I scripts/s6_audit.py score work > work/out/audit.json
```

`results/counts.json` holds the aggregate counts behind this page and `results/audit.json`
the audit tallies. Each script's docstring gives its full usage. Model calls go through OpenRouter
(`pa_common.py`).
