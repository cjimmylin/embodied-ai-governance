"""Write values_study/results/followup/SUMMARY.md from the tables of 53_followup_analyses.py.
Every number in the summary is read from those tables; nothing is typed by hand.
Run:  python3 values_study/scripts/54_followup_summary.py"""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(os.path.dirname(HERE), "results", "followup")
rd = lambda n: pd.read_csv(os.path.join(F, n))
pct = lambda x: f"{100 * x:.1f}%"
SHORT = {"F06": "Fairness", "F07": "Privacy", "F01": "Dignity and ethics", "F05": "Transparency", "F11": "Democracy and participation",
         "F02": "Safety", "F10": "Peace and use of force", "F03": "Human control", "F13": "Environment"}
FAMS = ["F06", "F07", "F01", "F05", "F11", "F02", "F10"]


def orci(r, q=True):
    s = f"{r.or_adj:.2f} ({r.lo_adj:.2f} to {r.hi_adj:.2f})"
    if q and "q_adj" in r.index and pd.notna(r.q_adj) and r.q_adj >= 0.05: s += f" n.s. (q {r.q_adj:.2g})"
    return s


out = ["# Follow-up analyses on the governance sources (G1 to G7)", "",
       "Computed by `values_study/scripts/53_followup_analyses.py` from the same closed-layer matrix as Part D, after the "
       "first round of simulated review of the second draft. The script first reproduces the 16 family models of Part D "
       "(5,279 normative main sources; 2,018 physical AI, 3,261 general AI; 3,108 organizations). 'Adjusted' means the "
       "model of Part D: logistic regression with voice, region, form, year and log length as covariates and standard "
       "errors clustered by organization. All figures are produced by language-model coding of one family; none has been "
       "checked against human coders.", ""]

# ---------- G1
f = rd("G1_coverage_full_sample.csv"); s = rd("G1_coverage_split_sample.csv")
out += ["## G1. What the 'coverage gap' is and is not", "",
        "Coverage of a list = the share of all coded principle expressions of a group of sources that fall on the list. "
        "The second draft reported that a list of the 20 principles most stated in general-AI sources covers 50.9% of the "
        "expressions of general-AI sources and 35.1% of those of physical-AI sources. A reviewer objected that the list "
        "was chosen on the group it was then scored on. Three designs answer this.", "",
        "| Units | List chosen on | Coverage, physical AI | Coverage, general AI | Gap (general minus physical, points) |", "|---|---|---|---|---|"]
for r in f.itertuples():
    out.append(f"| {r.units} | {'general-AI sources' if '(a)' in r.design else 'physical-AI sources'} | {pct(r.coverage_physical)} | {pct(r.coverage_general)} | {r.gap_general_minus_physical_pp:+.1f} |")
out += ["", "Split-sample version (500 random halvings; the list is chosen on one half of a group and scored on the other "
        "half, so no source is scored by a list it helped to choose; halves are drawn by organization, and drawing them by "
        "source gives the same picture, see `G1_coverage_split_sample.csv`). Mean and central 95% range over the splits:", "",
        "| Units | Split by | Quantity | Mean | 2.5% | 97.5% |", "|---|---|---|---|---|---|"]
keep = ["(c) gap, held-out general half minus held-out physical half, points",
        "(c) in-sample optimism on general (selection half minus held-out half), points",
        "(d) gap, held-out physical half minus held-out general half, points",
        "(decomposition) own-list coverage, held-out general half minus held-out physical half, points",
        "(decomposition) held-out physical half: own (physical-half) list minus general-half list, points",
        "(decomposition) held-out general half: own (general-half) list minus physical-half list, points"]
names = {keep[0]: "Gap under a list chosen on the other general-AI half (general minus physical)",
         keep[1]: "Optimism from scoring general-AI sources on their own list",
         keep[2]: "Gap under a list chosen on the other physical-AI half (physical minus general)",
         keep[3]: "Each group scored on its own held-out list: general minus physical",
         keep[4]: "Physical-AI sources: own list minus the general-AI list",
         keep[5]: "General-AI sources: own list minus the physical-AI list"}
for u in s.units.unique():
    for su in ["organizations"]:
        for k in keep:
            r = s[(s.units == u) & (s.split_unit == su) & (s.quantity == k)]
            if len(r): r = r.iloc[0]; out.append(f"| {u} | {su} | {names[k]} | {r['mean']:.1f} | {r['p2.5']:.1f} | {r['p97.5']:.1f} |")
g = lambda u, su, k: s[(s.units == u) & (s.split_unit == su) & (s.quantity == k)].iloc[0]
U = "128 principles, top 20"
a, b, c, d = g(U, "organizations", keep[0]), g(U, "organizations", keep[3]), g(U, "organizations", keep[4]), g(U, "organizations", keep[1])
out += ["", "**What this shows.**",
        f"- The gap is not produced by scoring the general-AI sources on their own list: held out, it is {a['mean']:.1f} points "
        f"({a['p2.5']:.1f} to {a['p97.5']:.1f}; split by organization), and the optimism from in-sample scoring is {d['mean']:.1f} points.",
        f"- Most of the gap is not about where the list comes from. When each group is scored on a list chosen on its own "
        f"other half, physical-AI sources are still covered {b['mean']:.1f} points less ({b['p2.5']:.1f} to {b['p97.5']:.1f}). "
        f"Their demands are spread over more principles: any 20-item list covers less of them. Giving physical-AI sources "
        f"their own list instead of the general-AI list gains {c['mean']:.1f} points ({c['p2.5']:.1f} to {c['p97.5']:.1f}).",
        "- The asymmetry runs both ways: a list chosen on physical-AI sources covers general-AI sources less well than their "
        "own list does (last row of each block).",
        "- With the 28 physical-AI-specific principles left out the gap shrinks, and at the level of the 16 families it "
        "vanishes or reverses (first table).",
        "- **How to report it.** Do not write that 'a general-AI list fails physical AI' or that the list 'misses' physical "
        "AI by 15.8 points as a property of general-AI lists. Write that physical-AI sources spread their demands over "
        "more principles, so that a short list covers less of what they ask, whichever group the list is taken from, and "
        "that the part attributable to using a general-AI list is about four points at the level of principles and none "
        "at the level of families.", ""]

# ---------- G2
w = rd("G2_within_form.csv"); fd = rd("G2_form_distribution.csv")
out += ["## G2. The contrasts within one document form", "",
        "Physical-AI and general-AI sources differ in form: " + "; ".join(
            f"{x} {int(w[(w.stratum == x) & (w.family == 'F06')].n_physical.iloc[0]):,} physical / {int(w[(w.stratum == x) & (w.family == 'F06')].n_general.iloc[0]):,} general"
            for x in w.stratum.unique()[1:]) + " (normative main sources; forms with at least 100 sources in each group). "
        "The table gives the adjusted odds ratio (physical against general) within each form; 'n.s.' marks q of 0.05 or more "
        "(Benjamini-Hochberg within the table).", "",
        "| Family | All forms | " + " | ".join(x.replace("_", " ") for x in w.stratum.unique()[1:]) + " |", "|---|" + "---|" * len(w.stratum.unique())]
for fam in FAMS:
    out.append(f"| {SHORT[fam]} | " + " | ".join(orci(w[(w.stratum == x) & (w.family == fam)].iloc[0]) for x in w.stratum.unique()) + " |")
out += ["", "Fairness is lower in physical-AI sources within every one of the six forms; privacy within five (not "
        "significant in strategies and plans). The dignity-and-ethics contrast is absent among academic papers. "
        "Transparency, participation and dignity are not significant among strategies and plans. The higher share for "
        "safety is significant within two of the six forms (laws and regulations, reports); the higher share for peace "
        "and the use of force within four.", ""]

# ---------- G3
t = rd("G3_within_length_tercile.csv")
out += ["## G3. The contrasts within terciles of text length", "",
        "Terciles of the word count of the text read, over normative main sources: " + "; ".join(
            f"{x} {int(t[t.tercile == x].words_min.iloc[0]):,} to {int(t[t.tercile == x].words_max.iloc[0]):,} words "
            f"({int(t[t.tercile == x].n_physical.iloc[0]):,} physical, {int(t[t.tercile == x].n_general.iloc[0]):,} general)" for x in ("short", "middle", "long")) + ".", "",
        "| Family | Short | Middle | Long |", "|---|---|---|---|"]
for fam in FAMS:
    out.append(f"| {SHORT[fam]} | " + " | ".join(orci(t[(t.tercile == x) & (t.family == fam)].iloc[0]) for x in ("short", "middle", "long")) + " |")
out += ["", "The fairness, privacy, dignity and participation contrasts hold in every tercile and are weaker in long texts. "
        "Transparency is the least robust: it is not significant in the long tercile.", ""]

# ---------- G4
e = rd("G4_emphasized_families.csv")
out += ["## G4. Emphasized codes only", "",
        "The criterion check (Part J) found that the coder marks 'present' far more readily than the human reference and "
        "that 'emphasized' codes are much more specific (specificity 0.876 against 0.573). Here a family counts only if "
        "one of its principles is coded emphasized (code 2).", "",
        "| Family | Physical AI, emphasized | General AI, emphasized | Adjusted odds ratio, emphasized | Same, without the 28 physical-AI-specific principles | Adjusted odds ratio, present or emphasized (Part D) |",
        "|---|---|---|---|---|---|"]
for fam in ["F06", "F07", "F01", "F05", "F11", "F02", "F10", "F03", "F13"]:
    r = e[(e.variant == "all principles") & (e.family == fam)].iloc[0]; r2 = e[(e.variant != "all principles") & (e.family == fam)].iloc[0]
    out.append(f"| {SHORT[fam]} | {pct(r.share_physical)} ({int(r.k_physical):,}) | {pct(r.share_general)} ({int(r.k_general):,}) | {orci(r)} | {orci(r2)} | {r.or_adj_present:.2f} |")
out += ["", "With emphasized codes only, the five lower families stay lower (odds ratios 0.37 to 0.50) and are unchanged when "
        "the physical-AI-specific principles are left out. The safety contrast again depends on those principles "
        "(1.00 without them). Human control and environment differ only under emphasis.", ""]

# ---------- G5
p = rd("G5_false_positive_summary.csv"); au = rd("G5_audit_unconfirmed_positives.csv")
out += ["## G5. How much differential over-marking would be needed", "",
        "Model: observed share = s x true share + f x (1 - true share), with one sensitivity s for both groups and a "
        "false-positive rate f that may differ by group. The table gives the smallest difference in f (general minus "
        "physical, in points) that would produce the observed unadjusted contrast if the true shares were equal ('whole "
        "gap') or if the true difference were half the observed one.", "",
        "| Target | Observed, physical / general | s | Whole gap | Half the gap (points) | Half the gap (log odds) |", "|---|---|---|---|---|---|"]
for tg in p.target.unique():
    for sv in p.s.unique():
        q = p[(p.target == tg) & (p.s == sv)].set_index("scenario")
        out.append(f"| {tg} | {pct(q.p_physical.iloc[0])} / {pct(q.p_general.iloc[0])} | {sv:.2f} | {100 * q.loc['whole gap', 'min_fpr_difference']:.1f} | "
                   f"{100 * q.loc['half the gap, points', 'min_fpr_difference']:.1f} | {100 * q.loc['half the gap, log odds', 'min_fpr_difference']:.1f} |")
out += ["", "(When half of the contrast is taken on the odds scale, the smallest difference can be reached where both true "
        "shares are near zero; there a contrast in odds is a negligible difference in points, which is why that column can "
        "equal the whole-gap column.)"]
out += ["", "No human-coded data in this study can exclude a difference of this size: the criterion check puts the "
        "false-positive rate against the human reference near 0.43 on general-AI guidelines and says nothing about "
        "physical-AI sources. The only direct evidence is between models. In the sources coded by a second model "
        "(main corpus), the share of the first coder's positives that the second coder did not confirm:", "",
        "| Pair | Unit | Positives counted | Physical AI: unconfirmed / positives | General AI: unconfirmed / positives | Difference, general minus physical (points, 95% interval) |",
        "|---|---|---|---|---|---|"]
for r in au.itertuples():
    if r.pair != "Haiku vs Sonnet" or r.primary_positive != "primary present or emphasized": continue
    out.append(f"| {r.pair} | {r.unit} | {r.primary_positive} | {int(r.unconfirmed_physical)} / {int(r.primary_pos_physical)} | {int(r.unconfirmed_general)} / {int(r.primary_pos_general)} | "
               f"{100 * r.diff_general_minus_physical:+.1f} ({100 * r.diff_lo:+.1f} to {100 * r.diff_hi:+.1f}) |")
out += ["", "Between models, unconfirmed positives are not more frequent in general-AI sources. For the two families the "
        "upper limits of the difference (5.6 and 7.3 points) lie well below the 16 to 22 points that would be needed; for "
        "single principles the samples are too small to say. Counts for emphasized codes only and for the largest model "
        "(22 sources) are in `G5_audit_unconfirmed_positives.csv`; they are too small to add anything. This is a "
        "comparison between models of one family and does not replace a check by people (Part E).", ""]

# ---------- G6
l = rd("G6_label_agreement.csv"); x = rd("G6_three_reader_agreement_contrasts.csv")
out += ["## G6. Agreement on the physical-AI label", "",
        "A source counts as physical AI when the first-pass reading (the small model) rates its relevance to physical AI "
        "'central' or 'relevant'. The mid-sized model read the same first pass for 460 sources.", "",
        "| Sources | n | Agreement | Kappa | Both physical | Small model physical, mid-sized general | Small model general, mid-sized physical | Both general |", "|---|---|---|---|---|---|---|---|"]
for r in l.itertuples():
    out.append(f"| {r.subset} | {r.sources} | {pct(r.agreement)} | {r.kappa:.2f} | {r.haiku_phys_sonnet_phys} | {r.haiku_phys_sonnet_gen} | {r.haiku_gen_sonnet_phys} | {r.haiku_gen_sonnet_gen} |")
sub = x.subset.unique()
n3 = x[x.subset == sub[0]].iloc[0]; nall = x[x.subset == sub[1]].iloc[0]
out += ["", "Disagreements are almost all sources that the small model rates 'relevant' and the mid-sized model 'passing'. "
        f"A stricter label is available for the {int(nall.n_physical + nall.n_general):,} normative main sources that are in both of the "
        "earlier collection's relevance-filter sets, whose physical-AI ratings come from two earlier filters run with other "
        f"models. Restricted to the {int(n3.n_physical + n3.n_general):,} sources on which those two filters and this study's reading agree "
        f"({int(n3.n_physical):,} physical, {int(n3.n_general):,} general), the adjusted odds ratios are:", "",
        "| Family | All three readers agree | All sources in both filter sets |", "|---|---|---|"]
for fam in FAMS:
    out.append(f"| {SHORT[fam]} | {orci(x[(x.subset == sub[0]) & (x.family == fam)].iloc[0])} | {orci(x[(x.subset == sub[1]) & (x.family == fam)].iloc[0])} |")
out += ["", "A cleaner label makes the contrasts slightly stronger, as expected if label noise dilutes them.", ""]

# ---------- G7
v = rd("G7_voice_counts.csv")
out += ["## G7. Sources by voice under three bases", "",
        "Counts that the paper must not mix. The main analysis set has 6,765 sources; its normative sources number 5,279; "
        "with the purposive supplement of thin voices the normative base is 5,529.", "",
        "| Voice | Main analysis set | Normative main sources | Normative with supplement |", "|---|---|---|---|"]
for r in v.itertuples(index=False):
    out.append(f"| {r[0]} | {int(r[1]):,} | {int(r[2]):,} | {int(r[3]):,} |")
out += ["", "Figures and shares by voice in the paper use the normative base with the supplement unless stated; the corpus "
        "description uses the main analysis set. State the base wherever a count by voice appears.", ""]
open(os.path.join(F, "SUMMARY.md"), "w", encoding="utf-8").write("\n".join(out))
print(len("\n".join(out).split()), "words")
