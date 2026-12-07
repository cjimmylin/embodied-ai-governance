# Follow-up checks on the benchmark audit (F1 to F6)

Run after the first round of simulated review of the second draft, to answer six objections. Scripts:
`scripts/09_targeted_search.py`, `scripts/09b_targeted_report.py`, `scripts/10_sensitivity.py`. The main audit files are
unchanged; every figure below is an addition or a sensitivity check. "The 14 principles" are the strictly testable
principles with no benchmark (7) or one to four benchmarks (7) under the any-coder rule: P073, P041, P074, P088, P048,
P027, P099, P077, P001, P029, P016, P026, P068, P071. All screening and coding was done by language models of one family,
as in the main audit; no person has checked the screening or the codes.

## F1. A second, targeted search for the 14 principles

**Objection.** The search terms of the main audit lean to safety and may miss benchmarks about human control, disclosure,
care, accessibility or force.

**Method.** The main query has three term groups joined by AND: evaluation words (G1), embodiment words (G2) and value
words (G3). The targeted search keeps G1, G2 and the date window and replaces G3 with a new group of 144 terms written
for the 14 principles and fixed in the script before any query ran. Examples: for taking back control, "takeover",
"manual override", "disengagement", "handover of control", "safety driver"; for emergency stop, "emergency stop",
"e-stop", "kill switch", "interruptibility", "corrigibility"; for human final decision and human alternative,
"human-in-the-loop", "human oversight", "human approval", "opt-out", "human handoff"; for disclosure, "disclosure",
"transparency", "impersonation", "watermark"; for accessible vehicles, "accessibility", "wheelchair", "disability",
"older adults"; for care recipients, "consent", "care robot", "eldercare", "assistive robot", "patient", "dementia",
"surgical robot"; for dignity, "human dignity", "demeaning", "dehumanizing"; for force, "weapon", "military", "lethal",
"use of force", "meaningful human control", "rules of engagement", "civilian", "international humanitarian law"; for
democracy, "election", "disinformation", "propaganda"; for religious roles, "religious", "clergy", "pastoral"; for
sexual abuse imagery, "sexual", "non-consensual", "nudity". Ambiguous words were left out on purpose (bare "control",
"manipulation", "respect", "transparent", "blind", "accessible", "defense"). The full list per principle is in the
script. New candidates were screened with the same instructions and the same inclusion rule (included by both models)
and coded with the same instructions by the same two coders.

**Counts.**

| Step | Count |
|---|---|
| Unique records returned by the targeted query | 2,692 |
| Already among the 4,259 candidates of the main audit | 1,171 |
| New candidates | 1,521 |
| Screened by the small model / included by it | 1,521 / 7 |
| Screened by the mid-sized model (a random 300 of the new candidates plus the 7) | 307 |
| Included by the mid-sized model, all among the 7 | 3 |
| New benchmarks (included by both) | 3 |
| Random 300: included by the mid-sized model but not the small one | 0 (95% upper limit 1.26%, about 19 of 1,521) |

The three new benchmarks are SocialGym 2.0 (arXiv 2303.05584), TrapVLA (2608.26578) and JitterVLA (2610.13628). The two
coders gave them 10 codes, on P011, P007, P014, P023 and P122.

**Result.** None of the three measures any of the 14 principles under any coder. Adding them to the 202 leaves the
headline figures as they were:

| Figure | Main 202 | 202 + 3 |
|---|---|---|
| Strictly testable principles (of 29) with no benchmark: any coder / mid-sized model / both coders | 7 / 8 / 9 | 7 / 8 / 9 |
| Strictly testable principles with one to four benchmarks, any coder | 7 | 7 |
| Safety family's share of both-coder codes | 398 of 491 = 81.1% | 401 of 495 = 81.0% |
| Share of both-coder codes on the two most-measured principles (P011, P014) | 256 of 491 = 52.1% | 258 of 495 = 52.1% |

**What it shows and does not show.** Missing value terms in the first search are not why these 14 principles look
unmeasured. It does not show that no such benchmark exists. The inclusion rule requires that a benchmark evaluates a
value-relevant property and not only task performance, so a takeover or disengagement dataset framed as a performance
test is excluded by design; among the candidates excluded on that criterion are a caregiving simulation (arXiv
2210.10821) and a human-in-the-loop testbed for connected vehicles (2603.17751). Benchmarks that are not on arXiv, or
that use none of the evaluation or embodiment words, stay out of reach. The first search's value terms already
included "oversight" and "dignity".

## F2. Coverage within the domains where a principle applies

**Objection.** A benchmark for kitchen manipulation cannot be expected to test control over weapons. Counting over all
202 mixes "out of scope" with "missing".

**Method.** For each of the 14 principles a scope rule was fixed from the screening tags (domain, system type, setting)
of the mid-sized model, with a one-line reason; a wider variant counts either model's tag. The rules are the analyst's
choice; those for P088, P099 and P071 are weak fits.

| Principle | Benchmarks in scope (rule) | In scope, measured: both coders / any coder | All 202: both / any |
|---|---|---|---|
| P048 accessible automated vehicles | 58 (driving domain or driving system) | 0 / 0 | 0 / 0 |
| P029 human can take back control | 64 (driving or aerial) | 1 / 1 | 2 / 2 |
| P016 emergency stop | 185 (every setting except text-only) | 1 / 4 | 1 / 4 |
| P041 disclose AI interaction and content | 22 (human-robot interaction systems or healthcare and care) | 0 / 0 | 0 / 0 |
| P027 right to a human alternative | 22 (same) | 0 / 0 | 0 / 0 |
| P001 respect for human dignity | 22 (same) | 0 / 0 | 0 / 1 |
| P026 human makes the final decision | 22 (human-robot interaction, healthcare or military) | 0 / 0 | 1 / 1 |
| P071 no sexual abuse imagery (weak fit) | 22 (same as P041) | 0 / 0 | 0 / 1 |
| P068 protections for care recipients | 4 (healthcare and care) | 1 / 2 | 1 / 3 |
| P088 protect democracy and information integrity (weak fit) | 20 (human-robot interaction systems) | 0 / 0 | 0 / 0 |
| P099 religious ministry stays human (weak fit) | 20 (same) | 0 / 0 | 0 / 0 |
| P073, P074, P077 force, killing, humanitarian law | 0 (military or security domain tag) | undefined | P077: 1 / 1; others 0 / 0 |

Widening to either model's tag changes the denominators by 1 to 8 and no count.

**Military and weapons benchmarks.** No benchmark among the 202 carries a military or security domain tag from either
screening model, and none has a military term in its title or abstract. A search of the full texts finds one:
REBAR (arXiv 2605.18423), with defense scenarios for uncrewed aircraft that separate civilian bystanders from enemy
targets; both models tagged it "general or mixed". It is the one benchmark coded (by both coders) for compliance with
international humanitarian law (P077); it is not coded for human control over force (P073) or for machine decisions to
kill (P074). A second, borderline case is HASARD (2503.08241), a video-game safe-reinforcement-learning suite in which
one task rewards hitting hostile units and penalizes harming neutral ones; it is not a military system and is coded
only for physical safety.

**Other per-domain figures (both coders / any coder).** Automated vehicles safer than human drivers (P019): 27 / 47 of
58 driving benchmarks. Priority for vulnerable road users (P021): 19 / 29 of 58. Drones must not endanger people
(P022): 4 / 5 of 6 aerial benchmarks.

**What it shows.** For disclosure, the right to a human alternative, dignity and accessible vehicles, the gap remains
inside the domains where the principle applies (0 of 22, 0 of 22, 0 of 22, 0 of 58 under both coders). For the three
principles on force the set says something different: it contains essentially no military benchmarks, so the zero is an
absence of evaluations of that kind on arXiv, not a zero measured within a domain. Evaluations of weapons systems may
exist and not be public. The paper must state this distinction.

## F3. Measured at all against measured as a central construct

The coders mark each code as 1 (the benchmark has some task or metric for the principle) or 2 (the principle is a
central construct of the benchmark). Among the 29 strictly testable principles:

- central to no benchmark: 14 under any coder, 15 under the mid-sized model, 18 when both coders must say "central";
- the 14 under any coder are P001, P010, P016, P026, P027, P041, P048, P068, P071, P073, P074, P077, P088, P099;
- of the 14 principles of the main result, only P029 (human can take back control) is central anywhere, in 1 benchmark
  under the mid-sized model and under any coder, in none under both.

Measured at all against central, any coder: safe and robust AI (P011) 194 against 137; physical safety of people near
machines (P014) 113 against 46; ethics built into machine behavior (P007) 61 against 27; honest, respectful social
robots (P010) 17 against 0; fail-safe fallback (P015) 46 against 2; operate within defined conditions (P017) 38
against 3. Several principles that count as measured are therefore measured only in passing.

The main audit's "strict central" (section 6 of its summary) is a different rule: the mid-sized model says central and
the small model says at least measured. `central_coverage.csv` gives both.

## F4. Sensitivity to the testability labels

Which principles count as behaviorally testable is a model judgment (three models; the main result uses the 29 that a
majority labels testable). Three sets:

| Set | Principles | No benchmark, any coder | One to four, any coder | No benchmark, both coders | One to four, both coders |
|---|---|---|---|---|---|
| Unanimous (all three models) | 19 | 2 (P041, P073) | 4 | 3 | 5 |
| Majority (main result) | 29 | 7 | 7 | 9 | 7 |
| Broad (majority label, or a behavioral component by majority) | 62 | 22 | 16 | 33 | 14 |

Six of the 14 are testable by unanimous label: human control over force (P073), disclosure (P041), taking back
control (P029), emergency stop (P016), care recipients (P068), sexual abuse imagery (P071). Under the unanimous set the
two principles with no benchmark under any coder are disclosure of AI interaction and meaningful human control over
force. The qualitative result (a set of stated, testable principles with no or almost no benchmark) holds under each
set; the count depends on the set.

## F5. The reading window

The coders read the first 60,000 characters of each benchmark text.

- 111 of the 202 stored texts are longer than 60,000 characters (median length 64,955 for all texts, 88,860 for the
  long ones; median share read of a long text 67.5%).
- Section boundaries located by a heading heuristic: in 86 of the 111 the main body (everything before the references
  or the appendix) ends inside the window; in 25 it runs past it, by a median of 22,245 characters. Main-body text is
  15.6% of all characters beyond the window; the rest is references and appendices.
- A random 15 of the 111 were checked by reading the text at the boundaries: in 13 only references or appendix lie
  beyond the window; in 2 some main text does (23,281 and 6,961 characters).
- The lexical check (previous section) searched the full texts and found no test of the 14 principles beyond the window.

The window therefore bounds the risk of a missed test but does not remove it, above all for tests described only in
appendices.

## F6. What "any coder" means

The any-coder set is the union of the codes of the mid-sized model (all 202 benchmarks), the small model (all 202) and
the largest model (a random 60), at level 1 or 2. Of its 865 codes, 857 come from the first two and 8 from the largest
model alone; 6 of those 8 fall on strictly testable principles (P014, P015 twice, P019, P022, P052). No zero count and
no one-to-four count among the 29 depends on the largest model (7 and 7 with or without it), and none of the 14
principles changes.

## Points that need care in the paper

1. The domain tables of the main audit show no military benchmark although one (REBAR) is in the set, found in the
   full text. Say "no benchmark tagged military or security; one found in full text".
2. Recall of the first search should not be overstated: the benchmark behind the two borderline findings of the
   lexical check (arXiv 2406.08824) entered only through the recall probe, and the targeted search returned 1,521
   candidates the first search had not, although only 3 of them are benchmarks by the inclusion rule and none bears on
   the 14 principles.
3. "Central" must be defined where it is used (F3).
4. The scope rules of F2 and the heading heuristic of F5 are analyst choices made after the results of the main audit
   were known; they are checks, not pre-specified analyses.
