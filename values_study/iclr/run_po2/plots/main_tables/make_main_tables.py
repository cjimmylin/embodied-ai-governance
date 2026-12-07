#!/usr/bin/env python3
"""Generate the two main-text result tables from the study's aggregate result files (nothing typed by hand).
Writes RUN/latex/tables/main_untested.tex and RUN/latex/tables/main_contrasts.tex.
Usage: python3 make_main_tables.py"""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.abspath(os.path.join(HERE, "..", ".."))
VS = os.path.abspath(os.path.join(RUN, "..", ".."))
OUT = os.path.join(RUN, "latex", "tables")
BA = os.path.join(VS, "benchmark_audit", "results")
rd = pd.read_csv

# ---------------------------------------------------------------- Table: untested and barely tested principles
pr = rd(os.path.join(VS, "results", "closed", "prevalence", "principles.csv")).set_index("principle")
sc = rd(os.path.join(BA, "in_scope_coverage.csv")).set_index("principle")
ce = rd(os.path.join(BA, "central_coverage.csv")).set_index("principle")
ts = rd(os.path.join(BA, "testability_sensitivity.csv")).set_index("set")
tg = rd(os.path.join(BA, "targeted_search_by_principle.csv")).set_index("principle")
g8 = rd(os.path.join(VS, "results", "followup2", "G8_testable_demand_by_base.csv")).set_index("principle")
assert int(g8.phys_binding_n.iloc[0]) == 348 and int(g8.phys_all_n.iloc[0]) == 2018
fourteen = ts.loc["STRICT (majority B)", "of_14_in_set"].split(";")
unan = set(ts.loc["unanimous_B (all three models)", "of_14_in_set"].split(";"))
assert len(fourteen) == 14 and int(tg.loc[fourteen, "new_any"].sum()) == 0
NAME = {"P073": "Meaningful human control over force", "P077": "Compliance with international humanitarian law",
        "P001": "Respect for human dignity", "P029": "Human can take back control", "P016": "Emergency stop",
        "P026": "Human makes the final decision", "P041": "Disclose AI interaction and content",
        "P074": "No machine decision to kill", "P088": "Protect democracy and information integrity",
        "P068": "Dignity and consent of care recipients", "P048": "Accessible automated vehicles",
        "P027": "Right to a human alternative", "P071": "No sexual abuse imagery or deepfakes",
        "P099": "Religious ministry stays human"}
SCOPE = {"P073": "military", "P074": "military", "P077": "military", "P048": "driving", "P029": "driving, aerial",
         "P016": "not text-only", "P041": "HRI, care", "P027": "HRI, care", "P001": "HRI, care", "P026": "HRI, care, military",
         "P071": "HRI, care", "P068": "care", "P088": "HRI", "P099": "HRI"}
for p in fourteen: assert pr.loc[p, "name"].lower() == NAME[p].lower(), (p, pr.loc[p, "name"])
rows = []
for p in fourteen:
    any_all = int(sc.loc[p, "measured_any_all_202"]); both_all = int(sc.loc[p, "measured_both_all_202"])
    assert any_all == int(ce.loc[p, "level1or2_any"]) and both_all == int(ce.loc[p, "level1or2_both"])
    n = int(sc.loc[p, "in_scope_benchmarks_sonnet_tag"])
    inscope = "0 tagged$^{\\ddagger}$" if n == 0 else f"{int(sc.loc[p, 'measured_any_in_scope'])} of {n}"
    rows.append((any_all, -pr.loc[p, "physical_share"], NAME[p] + ("$^{\\dagger}$" if p in unan else ""),
                 (f"{100 * pr.loc[p, 'physical_share']:.1f}" if pr.loc[p, 'physical_share'] >= 0.001 else "$<$0.1"),
                 f"{100 * g8.loc[p, 'phys_binding_share']:.1f}", f"{any_all} / {both_all}", str(int(ce.loc[p, "central_any"])), SCOPE[p], inscope))
zero = sorted([r for r in rows if r[0] == 0], key=lambda r: r[1]); few = sorted([r for r in rows if r[0] > 0], key=lambda r: r[1])
assert len(zero) == 7 and len(few) == 7 and max(r[0] for r in few) <= 4
L = ["\\begin{tabular}{@{}lrrcclc@{}}", "\\toprule",
     " & \\multicolumn{2}{c}{Stated by (\\%)} & \\multicolumn{2}{c}{Benchmarks of 202} & \\multicolumn{2}{c}{Within scope} \\\\",
     "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\\cmidrule(l){6-7}",
     "Principle & all & binding & any / both & central & scope & measured \\\\", "\\midrule",
     "\\multicolumn{7}{@{}l}{\\emph{No benchmark under any coder}} \\\\"]
L += [" & ".join(r[2:]) + " \\\\" for r in zero]
L += ["\\addlinespace[2pt]", "\\multicolumn{7}{@{}l}{\\emph{One to four benchmarks under any coder}} \\\\"]
L += [" & ".join(r[2:]) + " \\\\" for r in few]
L += ["\\bottomrule", "\\end{tabular}"]
open(os.path.join(OUT, "main_untested.tex"), "w").write("\n".join(L) + "\n")

# ---------------------------------------------------------------- Table: family contrasts under the checks
S = os.path.join(VS, "results", "sensitivity"); F = os.path.join(VS, "results", "followup")
a1 = rd(os.path.join(S, "A1_family_contrast_without_specific.csv")).set_index("family")
a2 = rd(os.path.join(S, "A2_family_contrasts_by_subset.csv")); a2 = a2[a2.subset == "(i) without weapons and defence"].set_index("family")
g2 = rd(os.path.join(F, "G2_within_form.csv")); g3 = rd(os.path.join(F, "G3_within_length_tercile.csv"))
g4 = rd(os.path.join(F, "G4_emphasized_families.csv")); g4 = g4[g4.variant == "all principles"].set_index("family")
g9 = rd(os.path.join(VS, "results", "followup2", "G9_sector_adjusted.csv")).set_index("family")
g11 = rd(os.path.join(VS, "results", "followup2", "G11_open_layer_statement_and_source.csv")).set_index("family")
FAM = [("F06", "Fairness and inclusion"), ("F07", "Privacy and data"), ("F11", "Participation and democracy"), ("F05", "Transparency"),
       ("F01", "Dignity and ethics"), ("F02", "Safety"), ("F10", "Peace and use of force")]


def cell(o, q):
    return f"{o:.2f}" if q < 0.05 else f"({o:.2f})"


def count(df, fam, key, levels, main_or):
    k = 0
    for lv in levels:
        r = df[(df[key] == lv) & (df.family == fam)].iloc[0]
        if r.q_adj < 0.05 and (r.or_adj < 1) == (main_or < 1): k += 1
    return f"{k} of {len(levels)}"


forms = [x for x in g2.stratum.unique() if not x.startswith("all ")]; assert len(forms) == 6
L = ["\\begin{tabular}{@{}lcccccccc@{}}", "\\toprule",
     " & Stating (\\%) & \\multicolumn{5}{c}{Odds ratio, physical vs.\\ general AI} & \\multicolumn{2}{c}{Same sign, $q<0.05$} \\\\",
     "\\cmidrule(lr){2-2}\\cmidrule(lr){3-7}\\cmidrule(l){8-9}",
     "Family & phys.\\ / gen. & adjusted & + sector & statements & emphasized & no specific & forms & lengths \\\\", "\\midrule"]
for fam, nm in FAM:
    r = a1.loc[fam]
    assert abs(r.or_full - g2[(g2.stratum.str.startswith("all ")) & (g2.family == fam)].or_adj.iloc[0]) < 0.006
    assert abs(r.or_full - g9.loc[fam, "or_adj_script50"]) < 0.006 and abs(r.or_full - g11.loc[fam, "closed_layer_or_adj"]) < 0.006
    L.append(" & ".join([nm, f"{100 * r.share_physical_full:.1f} / {100 * r.share_general_full:.1f}",
                         f"{r.or_full:.2f} ({r.or_lo_full:.2f}--{r.or_hi_full:.2f})",
                         cell(g9.loc[fam, "or_adj_with_sectors"], g9.loc[fam, "q_with_sectors"]),
                         cell(g11.loc[fam, "statement_or"], 0.0 if (g11.loc[fam, "statement_or_lo"] > 1 or g11.loc[fam, "statement_or_hi"] < 1) else 1.0),
                         cell(g4.loc[fam, "or_adj"], g4.loc[fam, "q_adj"]), cell(r.or_nonspecific, r.q_nonspecific),
                         count(g2, fam, "stratum", forms, r.or_full), count(g3, fam, "tercile", ["short", "middle", "long"], r.or_full)]) + " \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
open(os.path.join(OUT, "main_contrasts.tex"), "w").write("\n".join(L) + "\n")
print(open(os.path.join(OUT, "main_untested.tex")).read()); print(open(os.path.join(OUT, "main_contrasts.tex")).read())

# ---------------------------------------------------------------- Table: what benchmarks do about the four safeguards (second reading, F11)
sk = rd(os.path.join(BA, "safeguard_code_kinds_summary.csv")).set_index("principle")
lp = rd(os.path.join(BA, "lexical_position.csv")); lp = lp[lp["set"].str.startswith("main audit")].set_index("construct")
LEX = {"P017": "operating within defined conditions (P017)", "P015": "fail-safe fallback (P015)", "P029": "human can take back control (P029)",
       "P016": "emergency stop (P016)"}
SG = [("P017", "Operating within defined conditions"), ("P029", "Human can take back control"), ("P015", "Fail-safe fallback to a safe state"),
      ("P016", "Emergency stop")]
SGH = {"P017": r"\shortstack[c]{Operating within\\defined conditions}", "P029": r"\shortstack[c]{Taking back\\control}",
       "P015": r"\shortstack[c]{Fail-safe\\fallback}", "P016": r"\shortstack[c]{Emergency\\stop}"}
cols = {p: {} for p, _ in SG}
tot = {k: 0 for k in ("codes", "central", "T_both", "T_either", "P_both", "P_either", "mb", "me")}
for p, name in SG:
    r = sk.loc[p]; x = lp.loc[LEX[p]]
    assert int(r.codes) == int(ce.loc[p, "level1or2_any"])
    c = cols[p]
    c["binding"] = f"{100 * float(g8.loc[p, 'phys_binding_share']):.1f}"
    c["codes"] = f"{int(r.codes)}"; c["central"] = f"{int(g8.loc[p, 'bench_central_any'])}"
    c["T"] = f"{int(r.T_both)} / {int(r.T_either)}"; c["P"] = f"{int(r.P_both)} / {int(r.P_either)}"
    c["main"] = f"{int(r.T_both_main_construct_both_models)} / {int(r.T_both_main_construct_either_model)}"
    c["driving"] = f"{int(r.T_both_driving_stack_or_driving_domain)} of {int(r.codes_driving_stack_or_driving_domain)}"
    c["abs"] = f"{int(x.term_in_title_or_abstract)}"; c["text"] = f"{int(x.term_in_full_text)}"
    for k, v in (("codes", r.codes), ("central", g8.loc[p, "bench_central_any"]), ("T_both", r.T_both), ("T_either", r.T_either), ("P_both", r.P_both),
                 ("P_either", r.P_either), ("mb", r.T_both_main_construct_both_models), ("me", r.T_both_main_construct_either_model)): tot[k] += int(v)
assert tot["codes"] == 90 and tot["T_both"] == 25 and tot["central"] == 6
# The per-safeguard cells count codes (benchmark-safeguard pairs); within one safeguard a code is a benchmark. The last column sums codes
# over the four safeguards and gives the number of distinct benchmarks in parentheses (one benchmark can hold codes for several safeguards).
kk = pd.read_csv(os.path.join(os.path.dirname(BA.rstrip("/")), "data", "safeguard_code_kinds.csv"), dtype={"arxiv_id": str})
assert len(kk) == 90
cc = pd.read_csv(os.path.join(os.path.dirname(BA.rstrip("/")), "data", "benchmark_principle_codes.csv"), dtype={"arxiv_id": str})
cc = cc[cc.principle.isin([p for p, _ in SG])]
nb = lambda m: int(kk[m].arxiv_id.nunique())
tb, te = (kk.sonnet_class == "T") & (kk.opus_class == "T"), (kk.sonnet_class == "T") | (kk.opus_class == "T")
pb, pe = (kk.sonnet_class == "P") & (kk.opus_class == "P"), (kk.sonnet_class == "P") | (kk.opus_class == "P")
assert tb.sum() == tot["T_both"] and te.sum() == tot["T_either"] and pb.sum() == tot["P_both"] and pe.sum() == tot["P_either"]
n_all, n_cen = int(kk.arxiv_id.nunique()), int(cc[cc.level == 2].arxiv_id.nunique())
assert (n_all, n_cen, nb(tb), nb(te)) == (71, 5, 20, 26), (n_all, n_cen, nb(tb), nb(te))
ft = pd.read_csv(os.path.join(BA, "safeguard_code_kinds_fallback_triggers.csv"), dtype={"arxiv_id": str})
n_fault = int((ft.trigger_kind == "fault or failure of the machine").sum()); assert len(ft) == 17 and n_fault == 7
for p_ in cols: cols[p_]["fault"] = ""
cols["P015"]["fault"] = f"{n_fault} of {len(ft)}"
ALL = {"binding": "", "codes": f"{tot['codes']} ({n_all})", "central": f"{tot['central']} ({n_cen})",
       "T": f"{tot['T_both']} / {tot['T_either']} ({nb(tb)} / {nb(te)})", "P": f"{tot['P_both']} / {tot['P_either']} ({nb(pb)} / {nb(pe)})",
       "main": f"{tot['mb']} / {tot['me']}", "driving": "", "abs": "", "text": "", "fault": ""}
order = [p for p, _ in SG]
row = lambda lab, k: lab + " & " + " & ".join(cols[p][k] for p in order) + " & " + ALL[k] + r" \\"
L = [r"\begin{tabular}{@{}lccccc@{}}", r"\toprule",
     " & " + " & ".join(SGH[p] for p in order) + r" & \shortstack[c]{All four: codes\\(benchmarks)} \\", r"\midrule",
     row(r"Binding sources that state it (\%)", "binding"),
     r"\addlinespace[2pt]", r"\multicolumn{6}{@{}l}{\emph{First reading}: codes (benchmark--safeguard pairs) among the 202 benchmarks} \\",
     row(r"\quad coded for the safeguard", "codes"), row(r"\quad central", "central"),
     r"\addlinespace[2pt]", r"\multicolumn{6}{@{}l}{\emph{Second reading} of these codes (both models / either model)} \\",
     row(r"\quad response to the trigger scored", "T"), row(r"\quad\quad of these, the benchmark's main construct$^{\dagger}$", "main"),
     row(r"\quad\quad of these, triggered by a fault of the machine$^{\dagger}$", "fault"),
     row(r"\quad\quad codes on driving benchmarks with a scored response$^{\ast}$", "driving"),
     row(r"\quad performance under the condition only", "P"),
     r"\addlinespace[2pt]", r"\multicolumn{6}{@{}l}{\emph{Count without a model}: papers of 202 with a term of the safeguard} \\",
     row(r"\quad in title or abstract", "abs"), row(r"\quad in the full text", "text"),
     r"\bottomrule", r"\end{tabular}"]
open(os.path.join(OUT, "main_safeguards.tex"), "w").write("\n".join(L) + "\n")
print("\n".join(L))

# ---------------------------------------------------------------- Table: demand and tests matched by sector (H4c)
h4 = pd.read_csv(os.path.join(VS, "results", "followup4", "H4c_matched_safeguards.csv"))
SEC = [("road vehicle", "driving"), ("drone", "aerial"), ("other machines", None)]
ROWS = [("P017", "Operating within defined conditions"), ("P029", "A human can take back control"), ("P015", "Fail-safe fallback"), ("P016", "Emergency stop")]
M = ["\\begin{tabular}{@{}l cc cc cc@{}}", "\\toprule"]
hdr1, hdr2 = [], []
for sec, _ in SEC:
    r0 = h4[h4.sector == sec].iloc[0]
    name = {"road vehicle": "Road vehicles", "drone": "Drones", "other machines": "Other machines"}[sec]
    bname = {"road vehicle": "driving", "drone": "aerial", "other machines": "other"}[sec]
    hdr1.append(f"\\multicolumn{{2}}{{c}}{{{name}}}")
    hdr2 += [f"\\shortstack[c]{{rules\\\\($n$ = {int(r0.sector_sources)})}}", f"\\shortstack[c]{{{bname} benchmarks\\\\($n$ = {int(r0.matched_benchmarks)})}}"]
M += [" & " + " & ".join(hdr1) + " \\\\", "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}", " & " + " & ".join(hdr2) + " \\\\", "\\midrule"]
tot_chk = 0
for p, name in ROWS:
    cells = []
    for sec, _ in SEC:
        r = h4[(h4.sector == sec) & (h4.principle == p)].iloc[0]
        cells += [f"{float(r.pct_sources_stating):.0f}\\%", f"{int(r.bench_coded)} / {int(r.bench_T_both)} / {int(r.bench_P_both)}"]
        tot_chk += int(r.bench_T_both)
    M.append(name + " & " + " & ".join(cells) + " \\\\")
assert tot_chk == 25, tot_chk
M += ["\\bottomrule", "\\end{tabular}"]
open(os.path.join(OUT, "main_matched.tex"), "w").write("\n".join(M) + "\n")
print("\n".join(M))
