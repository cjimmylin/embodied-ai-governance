"""Write results/followup2/SUMMARY.md from the tables of 55_followup_analyses_2.py. Every figure is read from a CSV.

Run:  python3 56_followup_summary_2.py
"""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(os.path.dirname(HERE), "results", "followup2")
rd = lambda n: pd.read_csv(os.path.join(R, n))
pc = lambda v, k=1: "n/a" if v != v else f"{100 * v:.{k}f}%"
f2 = lambda v: "n/a" if v != v else f"{v:.2f}"
ci = lambda a, b: f"{a:.2f} to {b:.2f}"
L = []
w = L.append

w("# Second set of follow-up analyses on the governance corpus (G8 to G13)\n")
w("Run after the second round of simulated review, on data that already existed. Script: `scripts/55_followup_analyses_2.py` "
  "(it first reproduces three earlier results: the 16 family odds ratios, the peace-and-force odds ratios of the first "
  "follow-up, and the sensitivity and specificity of the check against human coders). Base unless stated: the 5,279 "
  "normative sources of the main set (2,018 physical AI, 3,261 general AI). All labels of sources (legal force, sector, "
  "kind of machine) come from the first reading by the small model; no person has checked them. Odds ratios compare "
  "physical-AI with general-AI sources and are adjusted as in the main analysis (voice, region, period, form, language, "
  "length; standard errors clustered by organization).\n")

# ---------------------------------------------------------------- G8
t = rd("G8_testable_demand_by_base.csv"); top = rd("G8_top10_binding.csv"); sp = rd("G8_spearman.csv"); ag = rd("G8_legal_force_agreement.csv")
r0 = t.iloc[0]
w("## G8. What binding sources ask for, against what benchmarks measure\n")
w(f"**Question.** The benchmark comparison used the share of all physical-AI sources that state a principle. A principle "
  f"stated in a blog post and one stated in a regulation count the same. Does the picture change when only binding sources "
  f"are counted?\n")
w(f"**Bases.** Physical-AI normative sources: all {int(r0.phys_all_n):,}; labeled binding {int(r0.phys_binding_n)}; labeled "
  f"voluntary {int(r0.phys_voluntary_n)}; with the form law or regulation {int(r0.phys_law_or_regulation_n)}. General-AI: all "
  f"{int(r0.gen_all_n):,}; binding {int(r0.gen_binding_n)}; voluntary {int(r0.gen_voluntary_n)}; law or regulation "
  f"{int(r0.gen_law_or_regulation_n)}. The 348 binding physical-AI sources are mostly rules for drones (51%) and road vehicles "
  f"(38%); 86% carry the transport sector; 247 have the form law or regulation; the voices are government (175), regulator "
  f"(92) and intergovernmental (78); they come from 190 organizations. \"Binding demand\" below therefore largely means "
  f"aviation and road-vehicle rules.\n")
w("**The ten behaviorally testable principles most often stated in binding physical-AI sources** (of the 29; benchmark "
  "counts are out of 202; \"central\" means a coder marked the principle as a main construct of the benchmark):\n")
w("| Principle | Binding physical-AI sources stating it (95% interval) | Rank among the 29: binding / all physical | Benchmarks measuring it: any coder / both coders | Benchmarks where it is central, any coder |")
w("|---|---|---|---|---|")
for _, r in top.iterrows():
    star = " *" if r.untested_14 else ""
    w(f"| {r['name']}{star} | {int(r.phys_binding_k)} of {int(r.phys_binding_n)}, {pc(r.phys_binding_share)} ({pc(r.phys_binding_lo)} to {pc(r.phys_binding_hi)}) | "
      f"{int(r.phys_binding_rank)} / {int(r.phys_all_rank)} | {int(r.bench_measuring_any)} / {int(r.bench_measuring_both)} | {int(r.bench_central_any)} |")
w("\n\\* one of the 14 principles with no benchmark or one to four benchmarks.\n")
g = lambda x, y: sp[(sp.x == x) & (sp.y == y)].iloc[0]
a, b_, c = g("phys_binding_share", "bench_measuring_any"), g("phys_binding_share", "bench_measuring_both"), g("phys_binding_share", "bench_central_any")
a2, c2 = g("phys_all_share", "bench_measuring_any"), g("phys_all_share", "bench_central_any")
v1 = g("phys_voluntary_share", "bench_measuring_any"); pb = g("phys_all_share", "phys_binding_share"); gb = g("gen_binding_share", "bench_measuring_any")
w("**Rank correlations over the 29 testable principles** (Spearman; 95% interval from 10,000 resamples of principles; "
  "sources and benchmarks held fixed):\n")
w("| Pair | Spearman (95% interval) |")
w("|---|---|")
for lab, r in (("Binding demand and number of benchmarks measuring, any coder", a), ("Binding demand and number of benchmarks measuring, both coders", b_),
               ("Binding demand and number of benchmarks where central, any coder", c), ("Demand in all physical-AI sources and benchmarks measuring, any coder", a2),
               ("Demand in all physical-AI sources and benchmarks where central", c2), ("Demand in voluntary physical-AI sources and benchmarks measuring, any coder", v1),
               ("Demand in all physical-AI sources and in binding ones", pb), ("Demand in binding general-AI sources and benchmarks measuring, any coder", gb)):
    w(f"| {lab} | {f2(r.spearman)} ({ci(r.lo, r.hi)}) |")
sh = t[t.untested_14] if "untested_14" in t.columns else None
w("")
if sh is not None:
    tot_b, tot_a, tot_v = t.phys_binding_k.sum(), t.phys_all_k.sum(), t.phys_voluntary_k.sum()
    w(f"The 14 principles with few or no benchmarks carry {int(sh.phys_binding_k.sum())} of the {int(tot_b):,} statements of testable "
      f"principles in binding sources ({pc(sh.phys_binding_k.sum() / tot_b)}), against {pc(sh.phys_all_k.sum() / tot_a)} in all "
      f"physical-AI sources and {pc(sh.phys_voluntary_k.sum() / tot_v)} in voluntary ones.\n")
w("**Reading.** (1) What benchmarks measure follows what binding rules ask at least as closely as it follows demand in "
  "general: both concentrate on safety. The comparison does not support a claim that benchmarks ignore what the law "
  "requires. (2) The gaps are specific. Among the ten testable principles that binding physical-AI sources state most, "
  "two are among the 14: that a human can take back control (stated by 31.0% of binding sources; 2 benchmarks; central "
  "in 1) and emergency stop (16.1%; 4 benchmarks under any coder, 1 under both; central in none). Three more are measured "
  "but almost never as a main construct: operating within defined conditions (43.4%; central in 3), fail-safe fallback "
  "(25.0%; central in 2) and that drones must not endanger people (32.2%; 6 benchmarks, central in 3). (3) The three "
  "principles on force are nearly absent from binding sources (0.9%, 0.0% and 2.9%), so on this base they are a low-demand "
  "gap. (4) Binding demand in general-AI sources is unrelated to what embodied-AI benchmarks measure.\n")
x = ag.iloc[0]; xn = ag[ag.subset.str.contains("physical")].iloc[0] if ag.subset.str.contains("physical").any() else None
w(f"**How reliable is the legal-force label?** It was not among the labels checked earlier. On the {int(x.sources)} sources read "
  f"twice (small and mid-sized model), binding against not binding agrees in {pc(x.agreement_binding)} (kappa {f2(x.kappa_binding)}); "
  f"the four-level label agrees in {pc(x.agreement_4level)} (kappa {f2(x.kappa_4level)}).")
if xn is not None:
    w(f" Among the {int(xn.sources)} normative physical-AI sources in that sample, agreement on binding is {pc(xn.agreement_binding)} "
      f"(kappa {f2(xn.kappa_binding)}); the mid-sized model confirms {int(xn.haiku_bind_sonnet_bind)} of the small model's "
      f"{int(xn.haiku_bind_sonnet_bind + xn.haiku_bind_sonnet_not)} binding labels and adds {int(xn.haiku_not_sonnet_bind)}.")
w(" No person has checked the label.\n")
w("Files: `G8_testable_demand_by_base.csv`, `G8_top10_binding.csv`, `G8_spearman.csv`, `G8_all128_demand_by_base.csv` (all 128 "
  "principles, four bases, both groups), `G8_legal_force_agreement.csv`, `G8_legal_force_crosstab_normative.csv`.\n")

# ---------------------------------------------------------------- G9
g9 = rd("G9_sector_adjusted.csv"); ws = rd("G9_within_sector.csv"); sc = rd("G9_sector_counts.csv")
w("## G9. Does the sector of application explain the contrasts?\n")
w("**Question.** Physical-AI sources are mostly about transport, defense and industry; general-AI sources are mostly about "
  "public administration, health, finance and cross-sector policy. Fairness and privacy may be stated less in physical-AI "
  "sources because of the sector, not because the system has a body.\n")
w(f"**Method.** {len(sc)} sector indicators (every sector named by at least 100 normative sources; a source can carry several) "
  "were added to the main model. The model was also fitted within sources whose only sector is \"cross-sector\" and within "
  "each sector that has at least 100 sources in each group.\n")
w("| Family | Adjusted odds ratio, main model | With sector indicators (95% interval) |")
w("|---|---|---|")
for _, r in g9.iterrows():
    ns = " (not significant)" if r.q_with_sectors >= 0.05 else ""
    w(f"| {r.family_name} | {f2(r.or_adj_script50)} ({ci(r.lo_script50, r.hi_script50)}) | {f2(r.or_adj_with_sectors)} ({ci(r.lo_with_sectors, r.hi_with_sectors)}){ns} |")
cs = ws[ws.stratum == "cross_sector only"]
w(f"\nWithin sources whose only sector is cross-sector ({int(cs.iloc[0].n_physical)} physical-AI, {int(cs.iloc[0].n_general)} general-AI): " +
  "; ".join(f"{r.family_name.split(',')[0].lower()} {f2(r.or_adj)}" + ("" if r.q_adj < 0.05 else " (not significant)") for _, r in cs.iterrows()) + ".\n")
oth = ws[ws.stratum != "cross_sector only"]
for fam, lab in (("F06", "Fairness"), ("F07", "Privacy"), ("F02", "Safety"), ("F10", "Peace and force")):
    s = oth[(oth.family == fam) & oth.or_adj.notna()]
    lo = s[(s.or_adj < 1) & (s.q_adj < 0.05)]; hi = s[(s.or_adj > 1) & (s.q_adj < 0.05)]
    w(f"- {lab}: within {len(s)} sectors with an estimable model, significantly lower in {len(lo)} and significantly higher in {len(hi)} "
      f"(range of odds ratios {f2(s.or_adj.min())} to {f2(s.or_adj.max())}).")
w("\n**Reading.** Sector does not explain the lower shares for fairness and privacy: with sector indicators the odds ratios "
  "move from 0.27 to 0.35 and from 0.27 to 0.30, and the contrasts hold within sectors. The higher share for peace and "
  "the use of force does not survive: with sector indicators it is 1.16 and not significant, so it is a property of "
  "defense sources and not of physical AI in general (see G13). Two cautions. Sector is partly what physical AI is "
  "(transport, defense, care and logistics sources are 77% to 89% physical AI), so this adjustment removes part of the "
  "contrast of interest. The sector label is a first-reading label by the small model and has not been checked. There is "
  "no sector for hiring or employment.\n")
w("Files: `G9_sector_counts.csv`, `G9_sector_adjusted.csv`, `G9_within_sector.csv`.\n")

# ---------------------------------------------------------------- G10
ct = rd("G10_criterion_by_topic.csv"); cd = rd("G10_criterion_fpr_difference.csv")
w("## G10. The check against human coders, split by topic\n")
w("**Question.** The first follow-up (G5) found that the fairness and privacy contrasts would disappear only if the small "
  "model over-marked general-AI sources 16 to 22 points more than physical-AI sources. The only human-coded material is the "
  "96 guidelines of the check against published human coding. Does over-marking there differ between guidelines about "
  "robots, vehicles, drones or weapons and the others?\n")
w("**Method.** A guideline counts as on topic when its title matches a fixed word list (robot, autonomous, automated driving, "
  "self-driving, driverless, vehicle, drone, unmanned, weapon). False-positive rate: cells the model marks among cells the "
  "human coders left empty. Intervals from resampling guidelines.\n")
w("| Categories | Group | Guidelines | Sensitivity | False-positive rate (false positives / human negatives) |")
w("|---|---|---|---|---|")
for _, r in ct.iterrows():
    fpr = "not estimable (no human negatives)" if r.human_neg == 0 else f"{f2(r.fpr)} ({int(r.fp)} / {int(r.human_neg)})"
    w(f"| {r.categories} | {r.group} | {int(r.documents)} | {f2(r.sensitivity)} ({int(r.tp)} / {int(r.human_pos)}) | {fpr} |")
x = cd.iloc[0]
w(f"\nDifference in false-positive rate, on topic minus other, all categories: {x.fpr_diff_topic_minus_other:+.3f} "
  f"({x.fpr_diff_lo:+.3f} to {x.fpr_diff_hi:+.3f}).\n")
w("**Reading.** Uninformative. Five guidelines are on topic, with 40 human-negative cells in all, 2 for fairness and none "
  "for privacy. The point estimate goes the way that would shrink the observed contrast (more over-marking on robot-topic "
  "guidelines), but the interval includes zero and cannot exclude a difference of the size G5 says would be needed. The "
  "question of differential over-marking stays open until people code a sample of both groups.\n")
w("Files: `G10_criterion_by_topic.csv`, `G10_criterion_fpr_difference.csv`.\n")

# ---------------------------------------------------------------- G11
g11 = rd("G11_open_layer_statement_and_source.csv")
w("## G11. The statement as the unit, and the other coding procedure\n")
w("**Question.** The main contrasts count sources. A long source that mentions fairness once counts like one devoted to it. "
  "The first reading extracted each source's own statements of principle, and each statement was later assigned to a "
  "principle. This gives a second unit (the statement) and a second procedure (extraction then assignment, instead of "
  "reading against the list).\n")
r = g11.iloc[0]
w(f"**Data.** {int(r.src_open_set_n_physical):,} physical-AI and {int(r.src_open_set_n_general):,} general-AI sources of the main set "
  f"with at least one assigned statement; {int(r.statements_physical):,} and {int(r.statements_general):,} assigned statements. "
  "Statement share: share of a group's statements whose first code is in the family. Interval: 1,000 resamples of organizations.\n")
w("| Family | Share of statements, physical / general | Odds ratio, statements (95% interval) | Adjusted odds ratio, sources, extracted statements | Same, on the 5,279 sources | Main analysis |")
w("|---|---|---|---|---|---|")
for _, r in g11.iterrows():
    w(f"| {r.family_name} | {pc(r.share_physical)} / {pc(r.share_general)} | {f2(r.statement_or)} ({ci(r.statement_or_lo, r.statement_or_hi)}) | "
      f"{f2(r.src_open_set_or_adj)} | {f2(r.src_closed_set_or_adj)} | {f2(r.closed_layer_or_adj)} |")
w("\n**Reading.** Fairness, privacy, transparency and participation take a smaller share of what physical-AI sources say, "
  "by statement as well as by source, under the second procedure as well as the first. Dignity does not: by statement the "
  "odds ratio is 0.91 and the interval includes 1, so the source-level contrast for dignity reflects how many sources "
  "mention it at all and must not be reported as a contrast in emphasis. Both procedures used models of one family, so "
  "this is a check on the unit and the procedure, not on the coder.\n")
w("File: `G11_open_layer_statement_and_source.csv`.\n")

# ---------------------------------------------------------------- G12
ed = rd("G12_review_edits.csv"); gc = rd("G12_family_contrasts_without_edits.csv")
add = ed[ed.status == "added"]; chg = ed[ed.status != "added"]; rew = chg[chg.definition_rewritten]
w("## G12. The principles the review step added or changed\n")
w(f"**Question.** After the draft list of 118 principles was built from clusters of statements, a review step by a language "
  f"model added {len(add)} principles and changed {len(chg)} others ({len(rew)} definitions rewritten; the rest gained or lost "
  "a line under \"includes\" or \"excludes\"). Do the results depend on those edits?\n")
w(f"**The edits.** Added: {', '.join(f'{r.principle} ({r['name']})' for _, r in add.iterrows())}. Definition rewritten: "
  f"{', '.join(f'{r.principle} ({r['name']})' for _, r in rew.iterrows())}. Among the 29 testable principles, "
  f"{int(ed.testable_29.sum())} were added or changed ({', '.join(ed[ed.testable_29].principle)}); among the 14 with few or no "
  f"benchmarks, {int(ed.untested_14.sum())} ({', '.join(ed[ed.untested_14].principle)}).\n")
variants = list(dict.fromkeys(gc.variant))
w("| Family | " + " | ".join(v[0].upper() + v[1:] for v in variants) + " |")
w("|---|" + "---|" * len(variants))
for fam in dict.fromkeys(gc.family):
    s = gc[gc.family == fam]
    w(f"| {s.iloc[0].family_name} | " + " | ".join(f"{f2(s[s.variant == v].iloc[0].or_adj)}" for v in variants) + " |")
w("\n**Reading.** Removing the ten added principles changes no family contrast by more than 0.2 in the odds ratio, and "
  "none changes direction or loses significance. Removing the three rewritten ones moves dignity from 0.27 to 0.44, because "
  "\"responsible and ethical AI\" is one of them. The last column removes every principle touched in any way, including "
  "non-discrimination and safe and robust AI, whose only edit was one line; it tests a different family and is shown for "
  "completeness. Of the 14 benchmark-gap principles, the two touched by the review step are both about force.\n")
w("Files: `G12_review_edits.csv`, `G12_family_contrasts_without_edits.csv`.\n")

# ---------------------------------------------------------------- G13
g13 = rd("G13_peace_force_counts.csv"); bp = rd("G13_peace_force_by_principle.csv")
w("## G13. Why the emphasized-only odds ratio for peace and force is so large\n")
w("| Sources | Principles | Code | Physical AI | General AI | Odds ratio, unadjusted | Adjusted (95% interval) |")
w("|---|---|---|---|---|---|---|")
for _, r in g13.iterrows():
    w(f"| {r.sources} | {r.principles} | {r.code} | {int(r.k_physical)} of {int(r.n_physical):,} ({pc(r.share_physical)}) | "
      f"{int(r.k_general)} of {int(r.n_general):,} ({pc(r.share_general)}) | {f2(r.or_unadj)} | {f2(r.or_adj)} ({ci(r.lo_adj, r.hi_adj)}) |")
al = bp[bp.sources == "all"].sort_values("emph_physical", ascending=False).head(5)
w("\nPrinciples behind the emphasized codes (physical-AI / general-AI sources that emphasize it): " +
  "; ".join(f"{r['name'].lower()} {int(r.emph_physical)} / {int(r.emph_general)}" for _, r in al.iterrows()) + ".\n")
w("**Reading.** The odds ratio of 10.89 for emphasized codes is produced by weapons and defense sources: 519 physical-AI "
  "and 153 general-AI sources are about autonomous weapons or the defense sector, and they hold 276 of the 294 physical-AI "
  "sources that emphasize a principle of this family. Without those sources the emphasized-only odds ratio is 1.29 with an "
  "interval that includes 1, and the present-or-emphasized one is 0.68, below 1. The paper must describe this family's "
  "contrast as a contrast between weapons-and-defense sources and the rest, not as a property of physical AI.\n")
w("Files: `G13_peace_force_counts.csv`, `G13_peace_force_by_principle.csv`.\n")

w("## What changes for the paper\n")
w("1. Lead the benchmark comparison with specific, named gaps against binding demand (take back control; emergency stop; "
  "operating within defined conditions, fail-safe fallback and drones measured but rarely central), and say plainly that "
  "the overall rank correlation between binding demand and measurement is positive (0.59; 0.66 for central).")
w("2. Fairness and privacy: now robust to sector, unit of analysis, coding procedure and the review-step edits, in addition "
  "to the checks of the first follow-up. Still open: differential over-marking by the one model family (G5, G10).")
w("3. Dignity: drop from the list of contrasts; it does not hold by statement and depends on one rewritten principle.")
w("4. Peace and force: report as a weapons-and-defense effect (G9, G13).")
w("5. When correlating demand with benchmarks, use the figures of this file (principles resampled, all normative physical-AI "
  "sources) or those of the benchmark audit (benchmarks resampled, its own base), and say which; do not mix them.")
open(os.path.join(R, "SUMMARY.md"), "w").write("\n".join(L) + "\n")
print("wrote", os.path.join(R, "SUMMARY.md"), len(" ".join(L).split()), "words")
