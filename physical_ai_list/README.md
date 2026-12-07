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
| A. Verified | Read in full; specific governance content on physical AI; quotes checked | 1,586 | 1,483 |
| B. Full text not open | On topic, but only an abstract, catalogue record or landing page could be read | 1,012 | 984 |
| C. Relevant but general | Read in full; physical-AI governance only in general terms | 826 | 805 |
| D. Could not be read | The listing points to physical-AI governance; no text could be obtained | 428 | 428 |
| E. Framework instruments | Instruments that at least three list-A sources cite, held in the collection | | 111 |
| F. Cited but not held | The same, not in the collection | | 73 |
| X. Excluded | Everything else, each with a reason | 20,180 | |

These are the figures after the second pass (below). Before it: A 1,449 links, B 953,
C 763, D 784.

List A by perspective: 565 instruments (laws, regulations, standards, treaty texts),
570 governance analyses, 201 pieces of official guidance, 147 stakeholder positions.
It covers 114 jurisdictions. By system (a document can cover several): drones 513,
road vehicles 454, robots in general 447, autonomous weapons 309, service robots 183,
industrial robots 173, care and companion robots 142, surgical and medical robots 131,
humanoids 69, vessels and rail 62, embodied AI 59, exoskeletons 52, farm robots 31,
police and security robots 30.

Of the 73 instruments on list F, 19 are specifically about physical AI. An official
address was found for 70 of the 73, and each address was fetched and read like any
other source: 12 instruments are verified with a checked quote (among them UN General
Assembly resolution 78/241, the CCW Guiding Principles on lethal autonomous weapons
systems and the draft UN Regulation on automated driving systems), 29 were read in full
and say little that is specific to physical AI, 11 gave only a landing page or summary,
18 refuse automated readers or are sold, and 3 have no address. Two of the 12 turned
out to be in the collection under another address.

No link on list A is dead: 21 dead links were replaced by a working copy or a new
address, and the remaining links that an automated reader cannot open were read from
another copy that the list names.

## Method

| Stage | Script | What it does |
|---|---|---|
| 0 | `s0_fetch.py`, `s0_reextract.py` | Fetches every link with a crawler that says what it is; keeps text and HTML. 15,379 links gave readable text. |
| 1 | `s1_triage.py`, `s2_features.py` | Screens every listing (title, issuer, type) for physical AI, so a link that does not open still counts. Counts physical-AI terms in each text (about 40 languages). Routes each link: 6,390 texts to the readers; 8,989 opened but show no sign of physical AI; 2,360 have no text but a listing that may matter, and go to repair; 6,293 have no text and nothing in the listing that points to physical-AI governance. |
| 2 | `s2_repair.py`, `s2_render.py`, `s2_follow.py` | Looks for another copy, only for links that matter (2,479 tried): official mirrors (EU Publications Office, UN documents, govinfo, Federal Register, Japan e-Gov) 112; open-access copies 110; abstracts 611; ISO catalogue records 183; Internet Archive copies located 457; pages built by script rendered 173 of 321; landing pages followed to their document 309 of 520. A web search for 130 dead links found a working new address for 31. |
| 2, second pass | `s2_repair.py` (new routes), `s2_papers.py`, `s2_core_address.py` | For what was still unread: official open-data services asked for the document directly (European Parliament open data by document number, EU Publications Office by title, govinfo for parts of the US Code of Federal Regulations), open scholarly indexes (Europe PMC, Semantic Scholar, Crossref) asked for an open copy or an abstract of each closed paper, the CORE index of university repositories searched for a deposited copy, the team's own saved copies, and texts the earlier pass had fetched. See "Second pass". |
| 3 | `s3_read.py` | Two readers from different model families read each text and must quote it. The script checks every quote against the text. |
| 4 | `s4_decide.py` | Agreement of the two settles a source. A third reader breaks ties. A stronger reader, shown more of the text, has the final word wherever a 2-to-1 vote put a source on the list, or kept it off against a vote in favour (493 sources). |
| 5 | `s5_assemble.py`, `cite_cluster.py`, `cite_match.py` | Merges links to the same document, builds the lists, and mines the instruments that list-A sources cite (lists E and F). |
| 6 | `s6_audit.py` | Draws samples of each list for the stronger reader and scores them. |

A source is on list A when the text read is the document itself, physical AI is central
or a substantial part of it, it is an instrument, official guidance, a governance
analysis or a stakeholder position, it holds specific governance content, and at least
one quote was found in its text.

This pass's crawler never circumvents a bot check and borrows no browser identity.
Sites that turn it away are reached through official mirrors or open copies, or go to
list D for a person to open. One input was made differently: the earlier pass's fetch
of 5 December 2026 presented itself as a browser. With the team's agreement its texts
were read for links that refuse this crawler, and the lists mark every such entry.

## Second pass

The first run left 784 links on list D. A second pass tried other honest routes to the
same documents, and every text it found went through the same two readers and the same
quote check.

| Route | Links | Outcome |
|---|---:|---|
| The team's saved copies | 230 | 41 to list A, 33 to B, 33 to C, 123 excluded as off topic |
| Texts from the earlier pass's fetch of 5 December (browser-like identity) | 90 | 25 to list A, 7 to B, 14 to C, 44 excluded as off topic |
| Another official address, found by web search | 28 | 24 to list A, 1 to B, 3 to C |
| A republication or repository copy, found by web search | 19 | 19 to list A; the list names the copy |
| Official open-data services | 6 | 5 to list A, 1 excluded |
| Open full text of a paper (Europe PMC) | 5 | 3 to list A, 1 to C, 1 excluded |
| Repository copy of a paper, found through CORE | 35 | 20 to list A, 1 to B, 12 to C, 2 excluded as off topic |
| Abstract of a closed paper (Crossref, Semantic Scholar, Europe PMC, CORE) | 120 | 75 to list B, 45 excluded as off topic |

The table counts each link under the text that decided it.

The team's saved copies were read for 348 links: the 234 on lists D and B that have
one, and 114 excluded links that had given no text and whose saved copy mentions
physical AI by the same term screen as stage 1. Many saved copies are cut at 20,000
characters. A saved copy replaced an earlier read of an abstract only when it was the
document itself. Six documents verified in a saved copy have a link that did not
answer and no other copy; they are on list B and say so.

The 5 December texts were read for 98 links by the same rule: the 83 on lists D and B
that have one, and 15 excluded links with no text whose 5 December text mentions
physical AI.

The web search covered 261 list-D links whose listing pointed most strongly to a
governance document: 49 had another copy, 56 turned out to be news items, FAQs or
navigation pages (their priority was lowered), 154 had no copy that the crawler could
open, 2 stayed unclear. Search agents ran the queries and returned an address and a
description; the crawler then fetched each address with its own identity, and a copy
counted only after the readers had read it. A copy on a host that is not meant for the
public (an admin or test server) was not used.

A second round with stronger search agents took 107 links (81 not searched before, 26
searched before without success): 8 had another copy, 18 were not documents, 80 had
none, 1 stayed unclear. With so low a yield, further searching is unlikely to find
many more.

The open indexes were asked about 649 papers (284 with no text, 365 with an abstract
only): 5 open full texts and 109 new abstracts.

The CORE index of university repositories was then searched, with a key, for the 571
papers still unread (165) or known only from an abstract (406): by DOI and, where CORE
has no record under the DOI, by exact title (`s2_papers.py --core`, then
`s2_core_address.py`). It held a
deposited full text for 35 and an abstract for 17. The texts were read through CORE's
interface. For such a copy the list gives the repository's own page where that page
answered the crawler and showed the same title (28 of the 52); otherwise it gives
CORE's page, which opens in a browser but asks automated readers for a check.

The stronger reader also read every one of the 137 links the second pass added to list
A. It agreed on all 51 found by web search, open-data services and Europe PMC. It
overruled 3 of 41 verdicts the two readers had agreed on for the saved copies, 1 of 22
for the 5 December texts and 1 of 17 for the CORE copies; its verdict was used.

Each second-pass set lives in `<work>/second/<name>/` (`items.jsonl`, `info.csv` with
key, kind of text, address and route, the readers' answers and `dec.pkl`), and
`s5_assemble.py` merges every set it finds there. A full text found this way replaces
an earlier read of an abstract or an error page; an abstract only fills a gap.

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
document about physical AI by either of its two readers. Of those 825, 583 are on list
A here, 114 on list C, 7 on lists B and D, and 121 are excluded, most of them because
physical AI is mentioned only in passing.

List A has 1,003 links the earlier pass did not select. 534 never reached its readers
because the link failed an access filter. 469 were read and judged about physical AI
but not a governance document: mostly scholarly analyses (335) and stakeholder
positions (89). This list keeps them, marked by perspective, so they can be filtered
out.

## Limits

- The Internet Archive's page host cannot be reached from the build environment, so
  archived copies are located but not read: such entries are on list D with their
  archive address. Reading another public web archive was not permitted there either.
- 222 list-D links should open in a browser but refuse automated readers or answer
  with nothing (14 of them at a candidate new address); 143 are papers with no open
  copy or abstract; 57 are dead with no copy found; 6 have only an archived copy. Each
  row says what would unlock it and how strongly the listing points to a governance
  document (2 high, 314 medium, 112 lower).
- 153 links still on list D are marked as searched without success.
- A paper that moved to list B on its abstract is on topic, but its full text is
  still unread.
- A text read from a republication or repository can differ from the official version
  (an older consolidation, a provisional edition). The list names the copy; check the
  official text before citing.
- Where a saved copy is cut at 20,000 characters, a long document was read only in
  its first part.
- CORE was searched by DOI and by exact title, so a paper deposited under another
  title would be missed.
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

About 44 US dollars of model calls through OpenRouter: listing screen 3.30, two first
readers 13.59, third reader 2.60, stronger reader 10.99, audits 5.77, citation mining
1.01, pilots and the recovered addresses 0.48, and about 6 for the second pass and
the reading of list F.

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

# second pass: each set goes to work/second/<name>/ and is read and decided like stage 3 and 4
python3 -I scripts/s2_repair.py second_keys.csv work/second/official/repair       # official open-data routes
python3 -I scripts/s2_papers.py paper_keys.csv work/papers                        # open scholarly indexes
python3 -I scripts/s2_papers.py paper_keys.csv work/papers --core --core-gap 0.8  # CORE, with a key (see the docstring)
python3 -I scripts/s2_core_address.py work/second/core                            # a repository page that answers, for each CORE copy
python3 -I scripts/s3_read.py work/second/<name>/items.jsonl work/second/<name>/read_luna.jsonl --model openai/gpt-6-luna
python3 -I scripts/s4_decide.py work/second/<name>/items.jsonl work/second/<name>/dec read_luna.jsonl read_haiku.jsonl
python3 -I scripts/s5_assemble.py work work/out --cite work/cite --audit work/out/audit.json --gapread work/gapread
```

`results/counts.json` holds the aggregate counts behind this page and `results/audit.json`
the audit tallies. Each script's docstring gives its full usage. Model calls go through OpenRouter
(`pa_common.py`).
