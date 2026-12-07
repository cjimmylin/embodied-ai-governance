# Assemble appendix_v3.tex from new prose and paragraphs of appendix_v2.tex (taken by prefix, edited by checked replacements).
import re, sys
LX = "/home/user/embodied-ai-governance/values_study/iclr/run_po2/latex/"
V2 = open(LX + "appendix_v2.tex").read().split("\n")
REF = open(LX + "refined_v2.tex").read().split("\n")
USED = []


def P(prefix, *repl, src=None):
    lines = src or V2
    hits = [l for l in lines if l.startswith(prefix)]
    if len(hits) != 1:
        sys.exit("prefix %r: %d hits" % (prefix, len(hits)))
    s = hits[0]
    for a, b in repl:
        if s.count(a) != 1:
            sys.exit("replace %r in %r: %d hits" % (a, prefix, s.count(a)))
        s = s.replace(a, b)
    return s


def block(start, end):
    """Lines of v2 from the line starting with `start` up to and including the line starting with `end`."""
    i = [k for k, l in enumerate(V2) if l.startswith(start)]
    assert len(i) == 1, start
    j = [k for k in range(i[0], len(V2)) if V2[k].startswith(end)][0]
    return "\n".join(V2[i[0]:j + 1])


exec(open("/tmp/claude-0/s/185074682055/scratchpad/v3/parts.py").read())
out = "\n\n".join(PARTS) + "\n"
DROP = ["master", "g8_testable29", "g2_forms", "g3_lengths", "g4_emph", "g5_between", "g9_sector", "g10_topic",
        "g11_statements", "g12_contrasts", "g12_edits", "g13_force", "g13_principles", "bm_profile", "bm_quotes",
        "bm_famkappa", "bm_class_fam", "bm_conc_fam", "j_category", "ag_families", "voices", "bm_fam_rules",
        "fu_targeted_counts", "fu2_unselected_flow", "fu2_unselected_8", "g8_spearman", "bm_strict29", "bm_flow",
        "bm_screen", "bm_probe", "cb_timeline", "ag_pooled", "bm_class_agree"]
for d in DROP:
    t = "\\input{tables/%s}\n" % d
    assert out.count(t) == 1, d
    out = out.replace(t, "")
FIX = [
    (r" \Cref{tab:g8_testable29} gives all 29 testable principles under the four bases.",
     r" \Cref{tab:pk_principles} gives the share of binding sources stating each of the 29 testable principles; the shares under the other bases are a supplementary file (\cref{app:supp_files})."),
    (r"the domain rows of \cref{tab:bm_profile} accordingly show no military benchmark", r"the screening profile accordingly shows no military benchmark"),
    (r" The ``central'' column of \cref{tab:bm_fam_ci} uses a different rule (the mid-sized model says central and the small model says at least measured).", ""),
    (r" (\cref{tab:g2_forms})", ""), (r" (\cref{tab:g3_lengths})", ""), (r" (\cref{tab:g4_emph})", ""),
    (r" (\cref{tab:g5_between})", ""), (r" (\cref{tab:g11_statements})", ""), (r" \Cref{tab:g12_edits} lists all 27.", ""),
    (r" (\cref{tab:g12_contrasts})", ""), (r" \Cref{tab:g13_force} decomposes it.", ""), (r" (\cref{tab:g13_principles})", ""),
    (r" (\cref{tab:bm_profile})", ""),
    (r"Quote checks are in \cref{tab:bm_quotes}; pairwise agreement in \cref{tab:bm_pairs}", r"Pairwise agreement is in \cref{tab:bm_pairs}"),
    (r"; and agreement by family in \cref{tab:bm_famkappa}.", "."),
    (r" (\cref{tab:bm_class_fam})", ""), (r"(\cref{tab:bm_conc,tab:bm_conc_fam})", r"(\cref{tab:bm_conc})"),
    (r"\cref{tab:bm_strict29} the 29 strictly testable principles and \cref{tab:master} all 128 principles.",
     r"\cref{tab:bm_strict29} the 29 strictly testable principles; the counts for all 128 principles are a supplementary file (\cref{app:supp_files})."),
    (r"By category (\cref{tab:j_category}), sensitivity", r"By category, sensitivity"),
    (r"(\cref{tab:untested,tab:bm_strict29})", r"(\cref{tab:untested,tab:pk_principles})"),
    (r" (\cref{tab:fu_targeted_counts})", ""), (r" (\cref{tab:fu2_unselected_flow})", ""),
    (r" (\cref{tab:fu2_unselected_8})", ""), (r" (\cref{tab:bm_flow})", ""), (r" (\cref{tab:bm_screen})", ""),
    (r" (\cref{tab:bm_probe})", ""),
    (r"Fleiss' $\kappa$ 0.740, \citealp{Fleiss1971MeasuringNominal}; \cref{tab:bm_class_agree})", r"Fleiss' $\kappa$ 0.740, \citealp{Fleiss1971MeasuringNominal})"),
    (r"\Cref{tab:bm_fam_rules} gives the families, \cref{tab:bm_strict29} the 29 strictly testable principles; the counts for all 128 principles are a supplementary file (\cref{app:supp_files}).",
     r"\Cref{tab:pk_principles} gives the any-coder counts for the 29 strictly testable principles; the counts under each rule for the families and for all 128 principles are supplementary files (\cref{app:supp_files})."),
    (r" \Cref{tab:voices} gives the sources by voice.", ""),
    (r" \Cref{tab:cb_timeline} gives the order of events, as minutes from the start of the first pass.", ""),
    (r" \Cref{tab:g8_spearman} compares the bases of demand: demand in all physical-AI sources gives a lower correlation than binding demand, and binding demand in general-AI sources is unrelated to what embodied-AI benchmarks measure.",
     r" Demand in all physical-AI sources gives 0.53 against the measured counts, against 0.59 for binding demand, and binding demand in general-AI sources is unrelated to what embodied-AI benchmarks measure ($-$0.01)."),
]
first = out.index("\\clearpage")
out = out[:first + 10] + out[first + 10:].replace("\\clearpage\n", "")
out, n = re.subn(r"\\paragraph\{Characterizing disagreements\.\}[^\n]*\n", "", out)
assert n == 1
out = out.replace("\\input{tables/main_contrasts}", "\\resizebox{\\linewidth}{!}{\\input{tables/main_contrasts}}")
for a, b in FIX:
    assert out.count(a) == 1, a
    out = out.replace(a, b)
out, n = re.subn(r"\\paragraph\{Master table\.\}[^\n]*\n", "", out)
assert n == 1
out = re.sub(r"\n{3,}", "\n\n", out)
open(LX + "appendix_v3.tex", "w").write(out)
print("written", len(out.split("\n")), "lines")
