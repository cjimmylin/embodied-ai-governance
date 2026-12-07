"""Assemble the experimental log for the conference-paper pipeline from the built report, its supplement and the
aggregate results. Run from anywhere:  python3 values_study/iclr/make_log.py
The log holds every number the paper may use. It is built only from files already in the repository."""
import csv, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); STUDY = os.path.dirname(HERE)
P = open(os.path.join(STUDY, "paper", "paper.md"), encoding="utf-8").read()
SUP = open(os.path.join(STUDY, "paper", "supplement.md"), encoding="utf-8").read()


def section(text, start, stops):
    """Text from the heading line `start` up to the first of the heading lines in `stops`."""
    i = text.index("\n" + start + "\n") + 1
    j = min([text.index("\n" + s + "\n", i) for s in stops if ("\n" + s + "\n") in text[i:]] or [len(text)])
    return text[i:j].strip()


def clean(t, shift=1):
    t = re.sub(r"!\[(.*?)\]\((figures/[^)]+)\)", lambda m: "[Figure in the earlier long report, file " + m.group(2).split("/")[-1] + ": " + m.group(1).replace("**", "") + "]", t, flags=re.S)
    t = re.sub(r"^(#+) ", lambda m: "#" * (len(m.group(1)) + shift) + " ", t, flags=re.M)
    return t


parts = []
parts.append("""# Experimental log

This file is the complete record of what was done and found. Every number a paper may state about this study must come
from here. It is assembled from the study's long report, its technical supplement and its aggregate result files.

How to read it:
- Part A is the data and method as executed. Part B is the technical detail (models, prompts, codebook building, every
  agreement table, known data problems, the validation plan). Part C is the results. Part D holds analyses added for the
  conference paper. Part E is the list of limitations, which must be carried into any paper. Part F is the release
  status. Part G is the master table of all 128 principles.
- "Section 4.x", "Table n", "Figure n" and "Supplement X" inside Parts A to C are the numbering of the earlier long
  report, not of the paper to be written.
- Hedges in this file are part of the record. In particular: the coders were language models of one family; every
  agreement figure is between models; validation against human coders is prepared and has NOT been done; the corpus is a
  collection, not a probability sample; the supplement of thin voices was collected on purpose; shares describe this
  corpus.
- Model tiers: "the small model" is claude-haiku-5-5, "the mid-sized model" is claude-sonnet-5-5, "the largest model" is
  claude-opus-5-5 (Part B gives the run settings).
""")
parts.append("# Part A. Data and methods as executed\n\n" + clean(section(P, "# 3 Data and methods", ["# 4 Findings"]).split("\n", 1)[1]))
b = []
for start, stops in (("## A.4 Models and run settings", ["## A.5 First pass: fields and rules"]),
                     ("## A.5 First pass: fields and rules", ["## A.6 Building the codebook"]),
                     ("## A.6 Building the codebook", ["## A.7 The two layers of the matrix"]),
                     ("## A.7 The two layers of the matrix", ["## A.8 Derived fields and comparison groups (`derive.py`)"]),
                     ("## A.8 Derived fields and comparison groups (`derive.py`)", ["## A.9 Agreement tables"]),
                     ("## A.9 Agreement tables", ["## A.10 Known data-quality problems and how each was handled"]),
                     ("## A.10 Known data-quality problems and how each was handled", ["## A.11 Validation plan"]),
                     ("## A.11 Validation plan", ["## A.12 Analysis sets (`analysis_common.py`)"]),
                     ("## A.12 Analysis sets (`analysis_common.py`)", ["## A.13 Reproducing the study"])):
    b.append(clean(section(SUP, start, stops), 0))
parts.append("# Part B. Technical detail\n\n" + "\n\n".join(b))
parts.append("# Part C. Results\n\n" + clean(section(P, "# 4 Findings", ["# 5 What each voice adds"]).split("\n", 1)[1])
             + "\n\n" + clean(section(P, "## 5.7 Nine ideas that would be missing", ["# 6 Discussion"]), 0))
d = open(os.path.join(STUDY, "results", "closed", "50_target_analyses", "50_target_analyses_summary.md"), encoding="utf-8").read()
parts.append("# Part D. Analyses added for the conference paper\n\nComputed by `values_study/scripts/50_target_analyses.py` from the same closed-layer "
             "matrix.\n\n" + clean(d.split("\n", 1)[1].strip(), 1))
h = ["# Part H. Further result tables and summaries (from the long report's Supplement B and the result files)", "",
     "Tables keep the numbering of the long report. They hold numbers that Part C states only in prose or not at all.", "",
     "**Note on the share of sources read as excerpts.** Two figures appear in this log and both are correct for their "
     "denominators: 10.4% of all main-corpus sources read (9,479) exceeded the reading window; "
     "8.8% of the main analysis set (6,765 usable, non-duplicate sources) did.", "",
     "**Other counts that look inconsistent and are not.** (1) *Codebook development set.* The 16,573 development "
     "statements come from 2,351 sources: 2,157 main-corpus sources and 194 supplement documents. 201 supplement documents "
     "had been read when codebook construction began; 7 of them yielded no statement. Where Part A says the 2,351 sources "
     "'plus 201 supplement documents', read it as 2,351 sources in total, of which 194 are supplement documents. "
     "(2) *Organizations.* The main analysis set of 6,765 sources has 3,815 issuing organizations (first issuer named). "
     "Its 5,279 normative sources come from 3,108 organizations; the regressions of Part D and the organization-level "
     "rows of Table 15 use these 3,108 (the label 'organizations in the main set' in Table 15 means the normative main "
     "sources). (3) *How many principles differ between physical-AI and general-AI sources.* 109 of 128 by Fisher's exact "
     "test with Benjamini-Hochberg control, treating sources as independent (Table 15); 90 of the 108 modeled principles "
     "by unadjusted logistic regression with standard errors clustered by organization, and 90 of 108 after adjustment "
     "(Part D). These are different tests of the same contrast; clustering makes the test more conservative.", ""]
for t in ("t04_physical_contrast", "t05_voices", "s02_voice_by_family", "t08_time", "t09_diversity", "t11_words_and_force",
          "t12_tensions_gaps", "t15_robustness"):
    h.append(open(os.path.join(STUDY, "paper", "tables", t + ".md"), encoding="utf-8").read().strip()); h.append("")
tg = open(os.path.join(STUDY, "results", "closed", "34_tensions_gaps", "34_tensions_gaps_summary.md"), encoding="utf-8").read()
h.append("## Tensions and gaps: summary of the result file\n\n" + clean(tg.split("\n", 1)[1].strip(), 2))
parts.append("\n".join(h))
extra = os.path.join(HERE, "log_extra.md")
if os.path.exists(extra): parts.append(open(extra, encoding="utf-8").read().strip())
parts.append("# Part E. Limitations (all must be carried into the paper)\n\n" + clean(section(P, "# 8 Limitations", ["# 9 Conclusion"]).split("\n", 1)[1]))
parts.append("""# Part F. Release status

- Public now: the first-pass and second-pass coding instructions and output schemas, the final codebook (128 principles,
  16 families, with definitions, inclusions, exclusions and the cluster map), every script, the agreement reports and all
  aggregate result tables.
- Not public: per-source tables (web addresses, titles, per-source codes and quotes). They reproduce the earlier
  collection's list of sources and passages of copyrighted text. No decision has been taken to release a per-source matrix.
- Source texts are not redistributed.
- Human validation kit: prepared (640 sampled positive codes for a precision check; 120 sources for blind coding; two
  coders per item); not yet used.
""")
cb = json.load(open(os.path.join(STUDY, "codebook_unified.json")))
pr = {r["principle"]: r for r in csv.DictReader(open(os.path.join(STUDY, "results", "closed", "prevalence", "principles.csv")))}
fam = {f["id"]: f["name"] for f in cb["families"]}
rows = ["# Part G. Master table: the 128 principles", "",
        "Shares are of normative main sources (all 5,279; physical AI 2,018; general AI 3,261), closed layer. Scope: whether the "
        "codebook marks the principle as specific to physical AI. Origin: `thin_voice` marks principles kept in the codebook because "
        "thin voices state them. q: Benjamini-Hochberg adjusted p of Fisher's exact test, physical against general.", "",
        "| Id | Family | Principle | Kind | Scope | Origin | All | Physical | General | Difference (points) | q |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for p in cb["principles"]:
    r = pr[p["id"]]
    rows.append(f"| {p['id']} | {p['family']} {fam[p['family']]} | {r['name']} | {p['kind']} | {p['scope']} | {p['origin']} | "
                f"{float(r['share']):.1%} | {float(r['physical_share']):.1%} | {float(r['general_share']):.1%} | {float(r['phys_vs_gen_diff_pp']):+.1f} | {float(r['phys_vs_gen_q']):.2g} |")
parts.append("\n".join(rows))
out = "\n\n".join(parts) + "\n"
if os.path.exists(extra):
    a = "status. Part G is the master table of all 128 principles."
    assert a in out
    out = out.replace(a, a + """
- Parts I to O were added for later versions of the conference paper. Part I is the audit of embodied-AI evaluation
  benchmarks against the same 128 principles (Study B). Part J is the criterion check of the closed pass against
  published human coding (Study C), when present. Part K holds sensitivity analyses that reviewers of the first draft
  asked for (codebook granularity, kind of machine and military content, noise in covariate labels, differential coding
  error, most-stated principles against benchmarks, the codebook's history). Part L is second-coder agreement on the
  mode labels behind the hardness figures and on the classification of named conflicts. Part M holds follow-up
  analyses asked for by reviewers of the second draft (coverage by a short list; contrasts within document form, within
  length terciles and for emphasized codes only; the over-marking that would be needed to produce the contrasts; the
  physical-AI label; counts by voice). The last section of Part I ("Follow-up checks on the benchmark audit") holds the
  targeted second search, coverage within domains, central coverage, sensitivity to the testability labels, the
  reading window and the any-coder rule. Part N holds a second set of follow-up analyses asked for by reviewers of
  the third draft (demand among binding sources against benchmarks; sector adjustment; the check against human coders
  by topic; the statement as the unit; the principles edited in the codebook's review step; the peace-and-force
  family). The section "Second set of follow-up checks on the benchmark audit" at the end of Part I holds a random
  sample of embodied-AI benchmarks found without value terms, concentration by kind of system and setting, and
  alternative scope rules. Part O holds the evidence added after the third round of simulated review: a second
  reading of all codes on the four safeguards, a classification of principles by kind of rule (a negative result), a
  term count that uses no model, a search outside the audit's frame, shares of binding statements by how benchmarks
  treat the principle, correlation variants, and a pilot test suite. Where a later part qualifies a statement in an
  earlier part, the later part takes precedence.
- The log is long. Read Parts A, D, E, F, I, J, K, L, M, N and O in full; Part C is the long report's results section (read its
  headings and the paragraphs you need); Parts B and H are reference tables and Part G is the master table of
  principles: search them for what you need instead of reading them through. Bulky detail tables of Parts I, K and L
  are in `experimental_log_annex.md` in the same folder; they are part of the record.""", 1)
    a = "- Source texts are not redistributed."
    assert a in out
    rel = ("- Public as well, from the benchmark audit (Part I): the list of the 202 benchmark papers (arXiv identifiers, titles, years), "
           "the screening labels of all 4,259 candidates, the benchmark-by-principle codes of each coder with an evidence quote of at "
           "most 300 characters per code, the behavioral-testability class of each of the 128 principles from each of the three "
           "models, and every script and aggregate table. The benchmark papers are public, so this matrix can be audited and reused "
           "item by item. Also public: the term lists of the lexical check of the untested principles, its count table and its "
           "readings, with a quote of at most 300 characters for each test found. Also public from the follow-up checks: the term "
           "list of the targeted second search, the screening labels of its 1,521 new candidates, the three added benchmarks with "
           "their codes, and the tables of coverage by domain, central coverage, testability sensitivity and the reading window.\n"
           "- Public from Part M: the script and its aggregate tables.\n"
           "- Public from Part N: the scripts and their aggregate tables (no per-source material).\n"
           "- Public from Part O: the scripts; the 90 safeguard codes with both models' class, reason and a quote of at most 300 "
           "characters; the labels of the 29 principles by kind of rule from each model and order; the term-position counts; the "
           "queries, bibliographic records and screening labels of the search outside the audit's frame (no abstracts); the "
           "aggregate tables on binding statements and correlations (no per-source material); and, for the pilot test suite, the "
           "scenarios, the prompts' builder, the grader with its unit tests, every episode's parsed plan and grade, and the "
           "tables (raw model outputs are not released).\n"
           "- Public from the second set of follow-up checks on the benchmark audit: the query without value terms and its "
           "monthly counts, the 600 sampled candidates with screening labels, the 82 included benchmarks with the codes of "
           "both coders (evidence quotes of at most 300 characters), and the tables by kind of system, by setting and under "
           "alternative scope rules.\n"
           "- Public from the check against labels published by benchmark authors: the transcribed table cells (short "
           "headings and marks only), the column-to-principle mapping and the script.\n"
           "- Kit for a check of the benchmark audit by people: prepared and public (`benchmark_audit/validation_kit/`), not yet "
           "used by any person. It holds 100 benchmark-principle codes on which both coders agree, to be verified against the "
           "papers (30 on the two most-coded principles, 30 on other safety principles, 40 on other families); 186 "
           "benchmark-principle pairs over 36 papers to be read for a test of named principles without seeing the model's label "
           "(the 22 human-robot-interaction or care benchmarks, a random 12 driving or aerial benchmarks, and the two with "
           "weapons content); the 29 testable principles and a random 20 others to be judged for behavioral testability; "
           "instructions and a scoring script. Estimated effort: about five hours per coder, two coders.\n"
           "- Public from Parts K and L: scripts and aggregate tables. Not public: their per-item files (samples, model inputs and "
           "outputs), which contain per-source material.\n")
    crit = os.path.join(STUDY, "criterion_check", "RELEASE.md")
    if os.path.exists(crit): rel += open(crit, encoding="utf-8").read().strip() + "\n"
    out = out.replace(a, rel + a, 1)
# The first run used the log without the extra parts (raw_materials/); a log with extra parts goes to raw_materials2/.
OUT = os.path.join(HERE, "raw_materials2" if os.path.exists(extra) else "raw_materials", "experimental_log.md")
open(OUT, "w", encoding="utf-8").write(out)
print(len(out.split()), "words;", out.count("[["), "unfilled markers;", len(re.findall(r"Ethical Intelligence|CEI\b|github\.com|claude\.ai", out)), "identifying strings")
