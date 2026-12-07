# Governance-to-evaluation coverage audit: scripts

Which of the 128 governance principles (`values_study/codebook_unified.json`) are measured by published safety, ethics
or trust benchmarks for embodied / physical AI? Scripts run in order from this directory; each is resumable.

Models (all through `claude -p`, Claude subscription; see `common.py:cached_call`, adapted from `../../scripts/llm.py`):
`claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`. Up to 8 parallel calls. Every call is cached on disk by a
hash of model + system prompt + schema + input under `/home/user/work/benchaudit/cache/`, so a rerun costs nothing.
Raw API pages, abstracts, full texts, caches and logs live in `/home/user/work/benchaudit/` (outside the repository).
HTTP requests to arXiv are at least 3.1 s apart with User-Agent `research-script/1.0`.

```bash
cd values_study/benchmark_audit/scripts
python3 01_harvest.py --count --chunks 1                    # totalResults with 'dataset' in G1 (8,023 on 2026-12-06)
python3 01_harvest.py --count --chunks 1 --drop-dataset     # without 'dataset' (4,259)
python3 01_harvest.py --chunks 1 --drop-dataset             # harvest -> data/candidates.csv, data/harvest_queries.json
python3 02_screen.py haiku                                  # Haiku screens all candidates, batches of 15
python3 02_screen.py sonnet                                 # Sonnet: random 300 (seed 20261206) + all Haiku-included
python3 02_screen.py combine                                # -> data/screening_labels.csv
python3 02b_probe_and_include.py                            # recall probe + final set -> data/recall_probe.csv, data/included.csv
python3 03_fulltext.py                                      # arXiv HTML, else PDF via pdftotext -> data/text_sources.csv
python3 04_code.py sonnet                                   # primary coder, all included papers
python3 04_code.py haiku                                    # second coder, all included papers
python3 04_code.py opus                                     # third coder, random 60 (seed 20261207)
python3 04_code.py combine                                  # quote verification -> data/benchmark_principle_codes.csv
python3 05_testability.py                                   # B/P/I + b_component by all three models -> data/principle_testability*.csv
python3 06_analysis.py                                      # -> results/*.csv and results/SUMMARY.md (bootstrap seed 20261208)
```

`05_testability.py` does not depend on steps 1-4. `04_code.py` skips papers whose text has not been fetched yet, so it
can run while `03_fulltext.py` is still working; rerun it until every paper is coded (`data/coding_status.csv`).

Files in `../data/` hold public scholarly metadata and model labels only (no abstracts or full texts; evidence quotes
are cut to 300 characters). `../results/SUMMARY.md` is the record of every number.
