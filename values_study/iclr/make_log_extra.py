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
    parts.append(intro + "\n" + us(demote(s)) + "\n\n" + us(demote(c.replace("# Coverage under three rules", "# Coverage under three rules (families, sets of principles, demand, concentration)"))))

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
    parts.append(intro + "\n" + us(demote(open(K).read())))

L = os.path.join(VS, "results", "reliability_modes_tensions", "SUMMARY.md")
if os.path.exists(L):
    intro = """# Part L. Second-coder agreement on the mode labels (hardness) and on the classification of named conflicts

**Purpose.** The hardness figures (Parts C and H) rest on the mode label that the small model gave each extracted statement,
and the conflict results (Parts C and H) on the small model's classification of each named tension. Neither had an agreement
figure. Part L re-codes stratified samples with two larger models of the same family. Agreement between models of one
family measures consistency, not accuracy.

The study's own summary follows unchanged except for heading levels and spelling.
"""
    parts.append(intro + "\n" + us(demote(open(L).read())))

open(os.path.join(HERE, "log_extra.md"), "w").write("\n\n".join(parts) + "\n")
print("parts:", len(parts), "| words:", sum(len(p.split()) for p in parts))
