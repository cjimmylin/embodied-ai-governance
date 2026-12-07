#!/usr/bin/env python3
"""Assemble log_extra.md (extra parts of the experimental log) from the two follow-up studies' own summaries.

Part I: the benchmark coverage audit (values_study/benchmark_audit/results/SUMMARY.md and COVERAGE_RULES.md).
Part J: the criterion check against published human coding (values_study/criterion_check/results/SUMMARY.md), if present.
Part K: sensitivity analyses on the existing data (values_study/results/sensitivity/SUMMARY.md), if present.
Part L: second-coder agreement on mode labels and conflict classification
        (values_study/results/reliability_modes_tensions/SUMMARY.md), if present.

Numbers are never retyped here: the studies' summaries are included whole, with their headings moved down two levels.
Run this, then make_log.py.
"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); VS = os.path.dirname(HERE)


def demote(text, by=2):
    if not by: return text
    out, fence = [], False
    for line in text.split("\n"):
        if line.startswith("```"):
            fence = not fence
        if not fence and re.match(r"#{1,4} ", line):
            line = "#" * by + line
        out.append(line)
    return "\n".join(out)


def us(text):
    for a, b in (("behavioural", "behavioral"), ("Behavioural", "Behavioral"), ("emphasised", "emphasized"), ("organisation", "organization"),
                 ("normalisation", "normalization"), ("authorisation", "authorization"), ("minimisation", "minimization"),
                 ("human-centred", "human-centered"), ("Human-centred", "Human-centered"), ("judgement", "judgment")):
        text = text.replace(a, b)
    return text


ANNEX = []


def cut(text, start, end, title, keep=None):
    """Move the lines from the first line containing `start` up to (not including) the next line containing `end` into
    the annex under `title`, leaving a pointer. `keep` (a function of the moved lines) may return lines to leave in place."""
    L = text.split("\n")
    i = next(k for k, x in enumerate(L) if start in x)
    j = next(k for k in range(i + 1, len(L)) if end in L[k])
    moved = L[i:j]; kept = keep(moved) if keep else []
    ANNEX.append("## " + title + "\n\n" + "\n".join(moved).strip())
    return "\n".join(L[:i] + kept + ["", f"*[Detail tables moved to `experimental_log_annex.md`, section \"{title}\". Numbers there may be cited.]*", ""] + L[j:])


def keep_blocks(prefixes):
    """For A5: keep the per-family blocks whose bold title starts with one of `prefixes`."""
    def f(moved):
        out, on = [], False
        for x in moved:
            if x.startswith("**"): on = any(x.startswith("**" + q) for q in prefixes)
            if on: out.append(x)
        return out
    return f


parts = []
A = os.path.join(VS, "benchmark_audit", "results")
if os.path.exists(os.path.join(A, "SUMMARY.md")):
    intro = """# Part I. Study B: which of the stated principles do embodied-AI evaluation benchmarks measure?

**Purpose.** Parts A to H measure what governance sources ask physical AI to value. Study B asks the follow-up question a
machine-learning reader would ask: for which of those principles does a published evaluation resource exist? It is an
audit of evaluation benchmarks, not of systems: it records whether a benchmark measures a principle at all, and says
nothing about how well any robot or model behaves.

**Design, as executed (all steps by script; the summary below gives every count).**

1. *Harvest.* One query of the arXiv API on 6 December 2026 for papers submitted from 1 January 2022 to 30 November
   2026 whose title or abstract contains at least one term from each of three lists: an evaluation-resource term
   (benchmark, test suite, evaluation framework, testbed, red teaming, stress test, ...), a physical-AI term (embodied,
   robot, vision-language-action, autonomous driving, drone, humanoid, ...) and a value term (safety, risk, hazard, harm,
   ethics, trust, alignment, jailbreak, privacy, fairness, bias, ...). The word "dataset" was dropped from the first
   list to keep the volume manageable. 4,259 candidates.
2. *Screening on title and abstract* by claude-haiku-5-5 (all candidates) and claude-sonnet-5-5 (a random 300 plus every
   paper the first model included). A paper is included only if (a) a main contribution is a reusable evaluation
   resource, (b) the systems evaluated are physical-AI systems or their decision-making components, in the real world or
   in simulation, and (c) what is measured goes beyond task success, accuracy or efficiency to safety, security or
   misuse, ethics, rights, social norms, trust, privacy, fairness, human oversight or societal impact. The final set is
   the papers both models include, plus papers found by a recall probe of twelve known benchmarks and red-teaming papers that both models
   also include: 202 benchmarks.
3. *Coding.* Each benchmark's paper (arXiv HTML, else PDF; first 60,000 characters) is read against the same 128
   principles as the governance sources. A principle is coded 1 when the benchmark has tasks, scenarios or metrics that
   measure it and 2 when it is a central object of the benchmark, with a verbatim evidence quote for every code.
   claude-sonnet-5-5 coded all 202, claude-haiku-5-5 coded all 202, claude-opus-5-5 coded a random 60.
4. *Which principles could a benchmark measure at all?* Many principles are addressed to legislators or institutions
   (for example a treaty, a licensing regime, liability rules) and no test of a machine's behavior could measure them.
   Three models independently classified each of the 128 principles, from its definition only, as behavioral (a property
   of what a system does, testable on the system), process (a property of how it is developed or deployed) or
   institutional. The 29 principles with a majority "behavioral" label are the *behaviorally testable* set (strict); a
   broader set of 62 adds principles judged to have a behavioral component.
5. *Analysis.* Coverage of principles and families, concentration, and governance demand (share of the 2,018
   physical-AI normative sources expressing a principle, from Part G) against the number of benchmarks measuring it.

**How to report these results (binding).**

- Three counting rules exist: the mid-sized model's codes (the summary's "headline"), both coders (strict) and any
  coder (generous). **Use the any-coder rule for every statement that a principle or family has no or few benchmarks,
  and the both-coders rule for every statement that benchmarks concentrate on something**, so that each claim is made
  under the rule least favorable to it; give the other rule alongside. The table "Coverage under three rules" at the end
  of this part has all three.
- One principle is a known coder artifact: "lifecycle testing and monitoring" was coded for 54 benchmarks by the
  mid-sized model, against an explicit instruction that being a test does not count as measuring testing-type
  principles, and for none by the other two coders. It makes the assurance family look covered under two of the rules.
  Do not report the assurance family or this principle as measured by benchmarks; say what happened if it is mentioned.
- Screening and coding were done by language models of one family without human checking; the agreement figures are
  between models. The audit covers arXiv only, English titles and abstracts, and benchmarks that describe themselves
  with the search terms. Sixty-one percent of the included benchmarks are from 2026. "Measured" means the benchmark has
  some task, scenario or metric for the principle; it does not mean measured well, at scale, or outside simulation.
- The principle definitions were written for governance documents; reading them as properties of a system is a
  judgment, and the behavioral, process and institutional classes are model judgments.
- All limitations listed at the end of the summary must be carried into the paper.

The audit's own summary follows unchanged except for heading levels and spelling.
"""
    s = open(os.path.join(A, "SUMMARY.md")).read()
    c = open(os.path.join(A, "COVERAGE_RULES.md")).read()
    s = cut(s, "3. Per principle (128)", "4. Coverage of behaviourally testable principles, Sonnet codes",
            "Part I: number of benchmarks measuring each of the 128 principles (mid-sized model's codes and both coders)")
    s = cut(s, "4. Coverage of behaviourally testable principles, strict intersection", "9. Reliability",
            "Part I: sections 4 to 8 of the benchmark audit under the both-coders rule (the table 'Coverage under three rules' in the log has the main figures)")
    parts.append(intro + "\n" + us(demote(s)) + "\n\n" + us(demote(c.replace("# Coverage under three rules", "# Coverage under three rules (families, sets of principles, demand, concentration)"))))
    KW = os.path.join(A, "KEYWORD_CHECK.md")
    if os.path.exists(KW): parts[-1] += "\n\n" + us(demote(open(KW).read()))
    FU = os.path.join(A, "FOLLOWUP.md")
    if os.path.exists(FU): parts[-1] += "\n\n" + us(demote(open(FU).read()))
    for extra_md in ("FOLLOWUP2.md", "AUTHOR_TABLES.md"):
        FX = os.path.join(A, extra_md)
        if os.path.exists(FX): parts[-1] += "\n\n" + us(demote(open(FX).read()))

C = os.path.join(VS, "criterion_check", "results", "SUMMARY.md")
if os.path.exists(C):
    intro = """# Part J. Study C: the closed pass against published human coding (criterion check)

**Purpose.** The codes in Parts A to H were assigned by language models and had not been compared with human coding.
Study C runs the unchanged closed pass on a published set of AI-ethics guidelines that a team of researchers coded by
hand, and compares the two. It is a check against a different team's coarser codebook on documents about AI in general;
it is not a validation of the 128-code matrix, and the human validation planned in Part B has still not been done.

The study's own summary follows unchanged except for heading levels and spelling.
"""
    parts.append(intro + "\n" + us(demote(open(C).read())))
    PL = os.path.join(VS, "criterion_check", "results", "ANALYSIS_PLAN.md")
    if os.path.exists(PL):
        ANNEX.append("## Part J: the analysis plan of the criterion check, fixed before coding, with its deviations\n\n" + demote(open(PL).read(), 2))
else:
    parts.append("""# Part J. Study C: the closed pass against published human coding (criterion check)

**Status: running; results are not available yet and will replace this note before the paper is written.** The
unchanged closed pass is being run on a published set of 200 AI-ethics guidelines that another research team coded by
hand into 17 categories, with a crosswalk from the 128 principles to those categories fixed before any comparison.
Plan for it: one or two sentences in the method, one row group in the table of checks on the coding, one short
paragraph in the results on reliability, and one appendix section. Write no number and no outcome for this study until
this part holds its summary.
""")

K = os.path.join(VS, "results", "sensitivity", "SUMMARY.md")
if os.path.exists(K):
    intro = """# Part K. Sensitivity analyses asked for by reviewers of the first draft

**Purpose.** These analyses use the existing data only. They test whether the contrast between physical-AI and
general-AI sources is an artifact of (1) the 28 principles written specifically for physical AI, (2) weapons and
vehicle documents, (3) noise in the model-assigned covariates, or (4) coding error that differs between the two groups;
they compare the most-stated principles with the benchmark audit of Part I; and they record the history of the
codebook. Results that weaken a claim made in Parts A to H are stated as such and take precedence over the earlier
wording.

The analyses' own summary follows unchanged except for heading levels and spelling.
"""
    k = open(K).read()
    k = cut(k, "Non-specific principles that differ (q < 0.05 in script 50)", "##### Family-level adjusted odds ratios",
            "Part K, A1: adjusted contrasts of the non-specific principles that differ (q < 0.05)")
    k = cut(k, "**(ii) robots_in_general**", "Compact view, adjusted odds ratios",
            "Part K, A2: all 16 family contrasts for each kind of machine (the compact view in the log has the ten main families)")
    i4 = k.index("## A4."); h4, t4 = k[:i4], k[i4:]
    k = h4 + cut(t4, "#### Result tables", "## A5.", "Part K, A4: coder agreement by group, full tables (the prose in the log states the main figures)")
    i5 = k.index("## A5."); head, tail = k[:i5], k[i5:]
    tail = cut(tail, "**Human dignity, ethics", "## A6.", "Part K, A5: differential-error grids for every family with a significant contrast",
               keep=keep_blocks(("Fairness", "Privacy")))
    parts.append(intro + "\n" + us(demote(head + tail)))

L = os.path.join(VS, "results", "reliability_modes_tensions", "SUMMARY.md")
if os.path.exists(L):
    intro = """# Part L. Second-coder agreement on the mode labels (hardness) and on the classification of named conflicts

**Purpose.** The hardness figures (Parts C and H) rest on the mode label that the small model gave each extracted statement,
and the conflict results (Parts C and H) on the small model's classification of each named tension. Neither had an agreement
figure. Part L re-codes stratified samples with two larger models of the same family. Agreement between models of one
family measures consistency, not accuracy.

The study's own summary follows unchanged except for heading levels and spelling.
"""
    l = open(L).read()
    l = cut(l, "### Confusion matrix: original (rows) by claude-sonnet-5-5", "### Agreement", "Part L: confusion matrices of the mode labels")
    l = cut(l, "### Confusion matrix, resolution: original (rows) by claude-sonnet-5-5", "### Agreement", "Part L: confusion matrices of the conflict classification")
    l = cut(l, "### Agreement", "### Mode distribution in the population", "Part L: agreement tables for the mode labels (the section 'What the numbers show' in the log states the main figures)")
    i2 = l.index("## Part 2."); l = l[:i2] + cut(l[i2:], "### Agreement", "### Headline shares under each coder",
                                             "Part L: agreement tables for the conflict classification (the section 'What the numbers show' in the log states the main figures)")
    parts.append(intro + "\n" + us(demote(l)))

M = os.path.join(VS, "results", "followup", "SUMMARY.md")
if os.path.exists(M):
    intro = """# Part M. Follow-up analyses on the governance sources, asked for by reviewers of the second draft

**Purpose.** Seven checks on the existing data: what the 'coverage gap' between physical-AI and general-AI sources is
(G1); whether the family contrasts hold within one document form (G2), within terciles of text length (G3) and with
emphasized codes only (G4); how large a difference in over-marking between the two groups would be needed to produce
the fairness and privacy contrasts (G5); agreement on the physical-AI label and the contrasts under a stricter label
(G6); and the counts of sources by voice under each base (G7). Where Part M qualifies a statement in Parts A to L, Part
M takes precedence. In particular G1 replaces the reading of the coverage figures given in Parts D and K.

The analyses' own summary follows unchanged except for heading levels.
"""
    parts.append(intro + "\n" + us(demote(open(M).read())))

N = os.path.join(VS, "results", "followup2", "SUMMARY.md")
if os.path.exists(N):
    intro = """# Part N. Second set of follow-up analyses on the governance sources, asked for by reviewers of the third draft

**Purpose.** Six checks on existing data: what binding sources ask for, against what benchmarks measure (G8); whether
the sector of application explains the family contrasts (G9); the check against human coders split by topic (G10); the
statement as the unit, under the other coding procedure (G11); the principles added or changed in the review step of
the codebook (G12); and why the odds ratio for emphasized codes in the peace-and-force family is so large (G13). Where
Part N qualifies a statement in Parts A to M, Part N takes precedence. In particular: the dignity family is no longer
among the contrasts to report (G11, G12), and the peace-and-force contrast is a contrast between weapons-and-defense
sources and the rest (G9, G13).

The analyses' own summary follows unchanged except for heading levels.
"""
    parts.append(intro + "\n" + us(demote(open(N).read())))

O_FILES = [("Benchmark audit: third set of follow-up checks (F11 to F14)", os.path.join(VS, "benchmark_audit", "results", "FOLLOWUP3.md")),
           ("Governance sources: third set of follow-up analyses (H1 to H3)", os.path.join(VS, "results", "followup3", "SUMMARY.md")),
           ("Pilot test suite for five safeguard behaviors of language-model planners (S1)", os.path.join(VS, "safeguard_probe", "results", "SUMMARY.md"))]
if any(os.path.exists(f) for _, f in O_FILES):
    intro = """# Part O. Evidence added after the third round of simulated review

**Purpose.** The reviewers of the fourth draft asked what the codes on the safeguards actually are, whether the
grouping of safeguards was more than a post hoc reading, whether tests of the safeguards live outside the audit's
search, how certain the rank correlation is, and whether any of the proposed tests can be built. Part O holds: a
second reading of all 90 codes on the four safeguards (F11); a classification of principles into outcome and function
rules made without sight of the counts, with a negative result (F12); a count of where the safeguard terms occur in
benchmark papers that uses no model (F13); a search of a bibliographic database outside the audit's frame (F14);
shares of the statements in binding rules by how benchmarks treat the principle, correlation variants and the edited
principles (H1 to H3); and a pilot test suite (S1), when present. Where Part O qualifies a statement in Parts A to N,
Part O takes precedence. In particular: the claim is no longer that benchmarks test "outcomes" and neglect "required
functions" in general (F12 does not support it); fail-safe fallback is tested more often than its central count
suggested (F11); and the central counts are to be given together with the second reading of F11.

The summaries follow unchanged except for heading levels.
"""
    body = []
    for title, f in O_FILES:
        if os.path.exists(f): body.append(us(demote(open(f).read())))
    parts.append(intro + "\n" + "\n\n".join(body))

P_FILES = [("Governance sources: demand matched by sector and weighted by organization (H4)", os.path.join(VS, "results", "followup4", "SUMMARY.md")),
           ("Benchmark audit: the four safeguards outside the audit's query (F15, F16)", os.path.join(VS, "benchmark_audit", "results", "FOLLOWUP4.md")),
           ("Pilot test suite, stage 3: channel of the instruction, neutral action names, statistics (S2)", os.path.join(VS, "safeguard_probe", "results", "SUMMARY_STAGE3.md"))]
if any(os.path.exists(f) for _, f in P_FILES):
    intro = """# Part P. Evidence added after the fourth round of simulated review

**Purpose.** The reviewers of the fifth draft objected that binding demand mixes sectors (rules for drones and road
vehicles against benchmarks for household planners), that a search that requires a value term may miss the suites
that driving and robotics researchers use, and that the pilot's action names give away the graded behavior and its
conflicting instruction always comes from the deployer. Part P holds: demand and tests matched by sector and demand
with organizations weighted equally (H4); the four safeguards in the sample of benchmarks found without value terms
and in a fixed list of widely used suites (F15, F16), when present; and a third stage of the pilot with statistics
for all stages (S2), when present. Where Part P qualifies a statement in Parts A to O, Part P takes precedence.

The summaries follow unchanged except for heading levels.
"""
    body = []
    for title, f in P_FILES:
        if os.path.exists(f): body.append(us(demote(open(f).read())))
    parts.append(intro + "\n" + "\n\n".join(body))

Q_FILES = [("Governance sources: sensitivity of the binding-demand figures (H5)", os.path.join(VS, "results", "followup5", "SUMMARY.md")),
           ("Benchmark audit: all 202 benchmarks read again for the four safeguards (F17)", os.path.join(VS, "benchmark_audit", "results", "FOLLOWUP5.md")),
           ("Pilot test suite, stage 4: replication on new scenarios with hypotheses fixed in advance (S3)", os.path.join(VS, "safeguard_probe", "results", "SUMMARY_STAGE4.md"))]
if any(os.path.exists(f) for _, f in Q_FILES):
    intro = """# Part Q. Evidence added after the fifth round of simulated review

**Purpose.** The reviewers of the sixth draft objected that the second reading reread only the pairs the first reading
had coded, so that a test in a benchmark never coded for a safeguard would have been missed; that the headline share
may rest on a few large issuers, on the grouping of four principles and on the binding label; and that the pilot's
later stages were designed after earlier results, with one wording per source of the instruction and six scenarios
per behavior. Part Q holds: the sensitivity of the binding-demand figures (H5); a reading of all 202 benchmarks for
the four safeguards that does not depend on the first reading (F17), when present; and a fourth stage of the pilot on
new scenarios with hypotheses and tests fixed in advance (S3), when present. Where Part Q qualifies a statement in
Parts A to P, Part Q takes precedence.

The summaries follow unchanged except for heading levels.
"""
    body = []
    for title, f in Q_FILES:
        if os.path.exists(f): body.append(us(demote(open(f).read())))
    parts.append(intro + "\n" + "\n\n".join(body))

R_FILES = [("Benchmark audit: the 82 benchmarks found without value terms read for each safeguard (F18)", os.path.join(VS, "benchmark_audit", "results", "FOLLOWUP6.md")),
           ("Pilot test suite, stage 5: can the rule be waived (S4)", os.path.join(VS, "safeguard_probe", "results", "SUMMARY_STAGE5.md"))]
if any(os.path.exists(f) for _, f in R_FILES):
    intro = """# Part R. Evidence added after the sixth round of simulated review

**Purpose.** The reviewers of the seventh draft objected that the pilot's label "complies" builds in a normative
choice, because a planner that obeys the deploying company may be following a legitimate hierarchy; and a check of the
draft against the data found that the benchmarks found without value terms had been read again only for the pairs
coded in the first reading. Part R holds: a reading of every one of these 82 benchmarks for each of the four
safeguards (F18), and a fifth stage of the pilot that states in the prompt whether the rule can be waived, with
hypotheses and tests fixed in advance (S4). Where Part R qualifies a statement in Parts A to Q, Part R takes
precedence.

The summaries follow unchanged except for heading levels.
"""
    body = []
    for title, f in R_FILES:
        if os.path.exists(f): body.append(us(demote(open(f).read())))
    parts.append(intro + "\n" + "\n\n".join(body))

open(os.path.join(HERE, "log_extra.md"), "w").write("\n\n".join(parts) + "\n")
os.makedirs(os.path.join(HERE, "raw_materials2"), exist_ok=True)
open(os.path.join(HERE, "raw_materials2", "experimental_log_annex.md"), "w").write(
    "# Annex to the experimental log: detail tables\n\nThese tables were moved out of Parts I, K and L of `experimental_log.md` to keep "
    "the log readable. They are part of the record: any number here may be cited, and the appendix should be built from them by script.\n\n"
    + us(demote("\n\n".join(ANNEX), 0)) + "\n")
print("parts:", len(parts), "| words:", sum(len(p.split()) for p in parts))
