"""Follow-up analyses requested by expert readers (G1 to G7).

G1. Coverage of each group's expressions by a short list, without selecting the list on the group it is evaluated on:
    list chosen on general-AI sources (a), on physical-AI sources (b), split-sample on a random half of general-AI (c)
    or physical-AI (d) sources, and a list chosen on a random half of the pooled sources (extra); on 128 principles,
    on the 100 non-specific principles (e), and on families with top-5 lists (f). Splits by source (500, seed 53) and,
    as an extra check, by issuing organization (500, seed 54).
G2. Family contrasts within each document form with at least 100 normative sources in each group (form covariate
    dropped); distribution of forms in each group.
G3. Family contrasts within terciles of text length (length covariate dropped).
G4. Emphasized codes only (code 2): 16 families, with and without the 28 physical-AI-specific principles, and the
    principles of the fairness and privacy families that at least 100 normative sources emphasize.
G5. Differential false-positive rate that would be needed to produce the fairness and privacy contrasts, and what the
    double-coded audit sample says about unconfirmed positives (model against model).
G6. Agreement between Haiku and Sonnet on the physical-AI label (first pass, double-coded sources), the effect of
    dropping sources on which they disagree (audit sample, unadjusted), and an extra full-corpus check restricted to
    sources on which all three relevance readers agree.
G7. Number of sources by voice in three bases (main 6,765; normative main 5,279; normative with supplement 5,529).

    OPENBLAS_NUM_THREADS=2 python3 53_followup_analyses.py /path/to/tables [--work /home/user/work] [--splits 500]

Definitions (sets, covariates, clustering, Benjamini-Hochberg, coverage) are those of 50_target_analyses.py,
51_sensitivity_analyses.py and analysis_common.py. Fixed seeds. Only aggregates are written to
values_study/results/followup/.
"""
import argparse, glob, json, os, sys, warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from analysis_common import load, bh, wilson, RESULTS, VOICE_ORDER

warnings.filterwarnings("ignore")
ap = argparse.ArgumentParser()
ap.add_argument("tables"); ap.add_argument("--work", default="/home/user/work"); ap.add_argument("--splits", type=int, default=500)
args = ap.parse_args()
S = load(args.tables, layer="closed")
OUT = os.path.join(RESULTS, "followup"); os.makedirs(OUT, exist_ok=True)
D, B, M, ids = S.docs, S.B, S.M, S.ids
fams = sorted(S.fam_name)
spec = [i for i in ids if S.scope[i] == "physical_ai_specific"]
nonspec = [i for i in ids if i not in spec]
norm = S.sets["normative"]
phys_m, gen_m = norm & D.physical, norm & ~D.physical
KEY5 = ["F06", "F07", "F01", "F05", "F11"]          # fairness, privacy, dignity, transparency, democracy
KEY7 = KEY5 + ["F02", "F10"]                        # plus safety, and peace/security/force
LOG = []


def say(s=""):
    LOG.append(s); print(s, flush=True)


def save(df, name):
    df.round(6).to_csv(os.path.join(OUT, name), index=False)


# ------------------------------------------------------------------ the model of script 50 (same definitions as script 51)
d = D.loc[norm].copy()
big = ["government", "academia", "intergovernmental", "regulator", "industry"]
d["voice_c"] = d.voice.where(d.voice.isin(big), "other voices")
d["region_c"] = d.wb_region.replace("", "unknown")
d["period_c"] = d.period.replace("", "undated")
vc = d.document_form.value_counts()
d["form_c"] = d.document_form.where(d.document_form.map(vc) >= 100, "other forms")
d["english"] = (d.language.astype(str).str.lower().str[:2] == "en").astype(int)
d["loglen"] = np.log10(d.text_words.fillna(d.text_words.median()).clip(lower=10))
CATS = ["voice_c", "region_c", "period_c", "form_c"]


def design(dd, drop=()):
    X = pd.get_dummies(dd[[c for c in CATS if c not in drop]], drop_first=True).astype(float)
    X["english"] = dd.english
    if "loglen" not in drop: X["loglen"] = dd.loglen
    X["physical"] = dd.physical.astype(float)
    return sm.add_constant(X)


X0 = design(d)
Y = B.loc[d.index]; YE = (M.loc[d.index] == 2).astype("int8")


def fam_ind(Ym, f, drop_specific=False):
    cols = [i for i in ids if S.family[i] == f and not (drop_specific and i in spec)]
    return Ym[cols].max(axis=1).astype(float)


FY = pd.DataFrame({f: fam_ind(Y, f) for f in fams})


def fit(y, X, grp, cols=None):
    """Log odds ratio of physical, clustered by organization; NaN if the fit fails (same rule as scripts 50 and 51)."""
    Xs = X[cols or list(X.columns)]
    keep = [c for c in Xs.columns if c in ("const", "physical") or Xs[c].nunique() > 1]
    try:
        r = sm.GLM(np.asarray(y, float), Xs[keep].values, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": grp}, maxiter=200)
        j = keep.index("physical"); b, se = r.params[j], r.bse[j]
        if not np.isfinite(b) or not np.isfinite(se) or se > 5: raise ValueError
        return b, se, r.pvalues[j]
    except Exception:
        return np.nan, np.nan, np.nan


def contrast(y, idx, X, unadj=True):
    """Adjusted (and unadjusted) odds ratio of physical within the sources idx."""
    grp = pd.factorize(d.loc[idx, "host"])[0]; Xs = X.loc[idx]; yy = y.loc[idx]; ph = d.loc[idx, "physical"].values
    out = {"n_physical": int(ph.sum()), "n_general": int((~ph).sum()), "k_physical": int(yy[ph].sum()), "k_general": int(yy[~ph].sum()),
           "share_physical": yy[ph].mean(), "share_general": yy[~ph].mean()}
    for tag, cols in ((("unadj", ["const", "physical"]),) if unadj else ()) + (("adj", None),):
        b, se, p = fit(yy, Xs, grp, cols)
        out.update({f"or_{tag}": np.exp(b), f"lo_{tag}": np.exp(b - 1.96 * se), f"hi_{tag}": np.exp(b + 1.96 * se), f"p_{tag}": p, f"lor_{tag}": b})
    return out


fo = lambda r, t="adj": "not estimable" if r[f"or_{t}"] != r[f"or_{t}"] else f"{r[f'or_{t}']:.2f} ({r[f'lo_{t}']:.2f} to {r[f'hi_{t}']:.2f})"
pct = lambda v: "" if v != v else f"{100 * v:.1f}%"
qf = lambda v: "" if v != v else ("<0.0001" if v < 1e-4 else f"{v:.2g}")

# check: reproduce script 50's family odds ratios
A50 = pd.read_csv(os.path.join(RESULTS, "closed", "50_target_analyses", "adjusted_physical_contrast.csv"))
base = {f: contrast(FY[f], d.index, X0) for f in fams}
chk = A50[A50.level == "family"].set_index("id").or_adj.reindex(fams).values
assert np.allclose(chk, [base[f]["or_adj"] for f in fams], atol=1e-3), "family models do not reproduce script 50"
say(f"Check passed: the 16 family models reproduce script 50 (n = {len(d):,}; physical {int(d.physical.sum()):,}, general "
    f"{int((~d.physical).sum()):,}; {d.host.nunique():,} organizations).")
say()

# ================================================================== G1. coverage without selection on one group
say("## G1. Coverage by a short list, with and without selection on the evaluated group"); say()
Bf = pd.DataFrame({f: B[[i for i in ids if S.family[i] == f]].max(axis=1) for f in fams})
UNITS = {"128 principles, top 20": (B, ids, 20), "100 non-specific principles, top 20": (B, nonspec, 20), "16 families, top 5": (Bf, fams, 5)}
ph_keys, ge_keys = D.index[phys_m], D.index[gen_m]


def g1_unit(Mx, cols, k, seed_src=53, seed_org=54):
    A_ph = Mx.loc[ph_keys, cols].values.astype(float); A_ge = Mx.loc[ge_keys, cols].values.astype(float)
    tot_ph, tot_ge = A_ph.sum(1), A_ge.sum(1)

    def top(A, rows):                     # stable ranking, ties in codebook order (as script 51)
        sh = A[rows].mean(0); return np.argsort(-sh, kind="mergesort")[:k]

    def cov(A, tot, rows, lst):
        return A[rows][:, lst].sum() / tot[rows].sum()

    allp, allg = np.arange(len(A_ph)), np.arange(len(A_ge))
    rows = []
    lg, lp = top(A_ge, allg), top(A_ph, allp)
    rows.append({"design": "(a) list chosen on all general-AI sources", "coverage_physical": cov(A_ph, tot_ph, allp, lg), "coverage_general": cov(A_ge, tot_ge, allg, lg)})
    rows.append({"design": "(b) list chosen on all physical-AI sources", "coverage_physical": cov(A_ph, tot_ph, allp, lp), "coverage_general": cov(A_ge, tot_ge, allg, lp)})
    for r in rows: r["gap_general_minus_physical_pp"] = 100 * (r["coverage_general"] - r["coverage_physical"])
    rows[0]["members"] = "; ".join(S.name.get(cols[j], S.fam_name.get(cols[j], cols[j])) for j in lg)
    rows[1]["members"] = "; ".join(S.name.get(cols[j], S.fam_name.get(cols[j], cols[j])) for j in lp)
    sims = []
    org_ph = pd.factorize(D.loc[ph_keys, "host"])[0]; org_ge = pd.factorize(D.loc[ge_keys, "host"])[0]
    for unit_kind, seed in (("sources", seed_src), ("organizations", seed_org)):
        rng = np.random.default_rng(seed)
        for rep in range(args.splits):
            if unit_kind == "sources":
                sel_g = np.zeros(len(A_ge), bool); sel_g[rng.permutation(len(A_ge))[:len(A_ge) // 2]] = True
                sel_p = np.zeros(len(A_ph), bool); sel_p[rng.permutation(len(A_ph))[:len(A_ph) // 2]] = True
            else:
                og = rng.random(org_ge.max() + 1) < .5; op = rng.random(org_ph.max() + 1) < .5
                sel_g, sel_p = og[org_ge], op[org_ph]
            gA, gB, pA, pB = np.where(sel_g)[0], np.where(~sel_g)[0], np.where(sel_p)[0], np.where(~sel_p)[0]
            l_c, l_d = top(A_ge, gA), top(A_ph, pA)
            # pooled half: the union of the selection halves of both groups, so neither group's evaluation half is used
            sh_pool = (A_ge[gA].sum(0) + A_ph[pA].sum(0)) / (len(gA) + len(pA)); l_e = np.argsort(-sh_pool, kind="mergesort")[:k]
            sims.append({"split_unit": unit_kind, "rep": rep,
                         "c_cov_general_selection_half": cov(A_ge, tot_ge, gA, l_c), "c_cov_general_heldout": cov(A_ge, tot_ge, gB, l_c),
                         "c_cov_physical": cov(A_ph, tot_ph, allp, l_c), "c_cov_physical_heldout_half": cov(A_ph, tot_ph, pB, l_c),
                         "d_cov_physical_selection_half": cov(A_ph, tot_ph, pA, l_d), "d_cov_physical_heldout": cov(A_ph, tot_ph, pB, l_d),
                         "d_cov_general": cov(A_ge, tot_ge, allg, l_d), "d_cov_general_heldout_half": cov(A_ge, tot_ge, gB, l_d),
                         "p_cov_general_heldout": cov(A_ge, tot_ge, gB, l_e), "p_cov_physical_heldout": cov(A_ph, tot_ph, pB, l_e),
                         "c_overlap_with_a": len(set(l_c) & set(lg)), "d_overlap_with_b": len(set(l_d) & set(lp)),
                         # cross-group loss on the same held-out half: own-group list minus other-group list
                         "x_cov_physical_heldout_by_general_list": cov(A_ph, tot_ph, pB, l_c),
                         "x_cov_general_heldout_by_physical_list": cov(A_ge, tot_ge, gB, l_d)})
    return rows, pd.DataFrame(sims)


g1rows, g1sum = [], []
for uname, (Mx, cols, k) in UNITS.items():
    rows, sim = g1_unit(Mx, cols, k)
    for r in rows: g1rows.append({"units": uname, **r})
    sim["c_gap"] = 100 * (sim.c_cov_general_heldout - sim.c_cov_physical)
    sim["c_gap_halves"] = 100 * (sim.c_cov_general_heldout - sim.c_cov_physical_heldout_half)
    sim["c_optimism"] = 100 * (sim.c_cov_general_selection_half - sim.c_cov_general_heldout)
    sim["d_gap"] = 100 * (sim.d_cov_physical_heldout - sim.d_cov_general)
    sim["d_gap_halves"] = 100 * (sim.d_cov_physical_heldout - sim.d_cov_general_heldout_half)
    sim["d_optimism"] = 100 * (sim.d_cov_physical_selection_half - sim.d_cov_physical_heldout)
    sim["p_gap"] = 100 * (sim.p_cov_general_heldout - sim.p_cov_physical_heldout)
    sim["x_loss_physical"] = 100 * (sim.d_cov_physical_heldout - sim.x_cov_physical_heldout_by_general_list)
    sim["x_loss_general"] = 100 * (sim.c_cov_general_heldout - sim.x_cov_general_heldout_by_physical_list)
    sim["x_own_list_gap"] = 100 * (sim.c_cov_general_heldout - sim.d_cov_physical_heldout)
    for su, s in sim.groupby("split_unit"):
        for q, lab in (("c_cov_general_heldout", "(c) general-half list: coverage of held-out general half"),
                       ("c_cov_physical", "(c) general-half list: coverage of all physical"),
                       ("c_gap", "(c) gap, held-out general minus all physical, points"),
                       ("c_gap_halves", "(c) gap, held-out general half minus held-out physical half, points"),
                       ("c_optimism", "(c) in-sample optimism on general (selection half minus held-out half), points"),
                       ("c_overlap_with_a", "(c) members shared with list (a)"),
                       ("d_cov_physical_heldout", "(d) physical-half list: coverage of held-out physical half"),
                       ("d_cov_general", "(d) physical-half list: coverage of all general"),
                       ("d_gap", "(d) gap, held-out physical minus all general, points"),
                       ("d_gap_halves", "(d) gap, held-out physical half minus held-out general half, points"),
                       ("d_optimism", "(d) in-sample optimism on physical (selection half minus held-out half), points"),
                       ("d_overlap_with_b", "(d) members shared with list (b)"),
                       ("p_cov_general_heldout", "(extra) pooled-half list: coverage of held-out general half"),
                       ("p_cov_physical_heldout", "(extra) pooled-half list: coverage of held-out physical half"),
                       ("p_gap", "(extra) pooled-half list: gap, general minus physical, points"),
                       ("x_own_list_gap", "(decomposition) own-list coverage, held-out general half minus held-out physical half, points"),
                       ("x_loss_physical", "(decomposition) held-out physical half: own (physical-half) list minus general-half list, points"),
                       ("x_loss_general", "(decomposition) held-out general half: own (general-half) list minus physical-half list, points")):
            v = s[q]
            g1sum.append({"units": uname, "split_unit": su, "splits": len(v), "quantity": lab, "mean": v.mean(),
                          "p2.5": v.quantile(.025), "p97.5": v.quantile(.975)})
G1a = pd.DataFrame(g1rows); G1s = pd.DataFrame(g1sum)
ref = G1a[(G1a.units == "128 principles, top 20") & G1a.design.str.startswith("(a)")].iloc[0]
assert round(ref.coverage_physical, 3) == 0.351 and round(ref.coverage_general, 3) == 0.509, "G1(a) does not reproduce 35.1 / 50.9"
save(G1a, "G1_coverage_full_sample.csv"); save(G1s, "G1_coverage_split_sample.csv")
epp = {g: B.loc[m, ids].values.sum(1) for g, m in (("physical", phys_m), ("general", gen_m))}
say(f"Expressions (principles coded present or emphasized) per source: physical mean {epp['physical'].mean():.2f} (median "
    f"{np.median(epp['physical']):.0f}), general mean {epp['general'].mean():.2f} (median {np.median(epp['general']):.0f}). Principles with "
    f"a share of at least 10%: physical {(B.loc[phys_m, ids].mean() >= .1).sum()}, general {(B.loc[gen_m, ids].mean() >= .1).sum()}.")
say()
say(f"Coverage = share of a group's expressions (source-principle or source-family pairs) that fall on the listed units, as in "
    f"script 50. Physical {len(ph_keys):,} and general {len(ge_keys):,} normative main sources. Split-sample: {args.splits} random "
    f"halves of sources (seed 53) and, as an extra check, {args.splits} random halves of issuing organizations (seed 54).")
say()
for _, r in G1a.iterrows():
    say(f"- {r.units}, {r.design}: physical {pct(r.coverage_physical)}, general {pct(r.coverage_general)}, general minus physical "
        f"{r.gap_general_minus_physical_pp:.1f} points.")
say()
for (u, su), g in G1s.groupby(["units", "split_unit"], sort=False):
    say(f"**{u}, split by {su}**"); say()
    for _, r in g.iterrows():
        isp = "members shared" not in r.quantity and "points" not in r.quantity
        f = (lambda v: pct(v)) if isp else (lambda v: f"{v:.1f}")
        if "members shared" in r.quantity: f = lambda v: f"{v:.2f}"
        say(f"- {r.quantity}: mean {f(r['mean'])} (2.5 to 97.5 percentile {f(r['p2.5'])} to {f(r['p97.5'])})")
    say()
print("G1 done", flush=True)

# ================================================================== G2. within document form
say("## G2. Within one document form"); say()
fd = d.groupby("physical").document_form.value_counts().unstack(0).fillna(0).astype(int)
fd.columns = ["general", "physical"]; fd = fd[["physical", "general"]]
fd["share_physical"] = fd.physical / fd.physical.sum(); fd["share_general"] = fd.general / fd.general.sum()
fd = fd.sort_values("physical", ascending=False).reset_index().rename(columns={"document_form": "form"})
save(fd, "G2_form_distribution.csv")
say("Distribution of document forms (first-pass reading), normative main sources:"); say()
for _, r in fd.iterrows():
    say(f"- {r.form}: physical {r.physical} ({pct(r.share_physical)}), general {r.general} ({pct(r.share_general)})")
say()
forms = [f for f in fd.form if (d[d.document_form == f].physical.sum() >= 100) and ((~d[d.document_form == f].physical).sum() >= 100)]
X_noform = design(d, drop=("form_c",))
g2 = []
for f in KEY7:
    g2.append({"stratum": "all normative sources (script 50 model)", "family": f, **base[f]})
    for fm in forms:
        idx = d.index[d.document_form == fm]
        g2.append({"stratum": fm, "family": f, **contrast(FY[f], idx, X_noform)})
G2 = pd.DataFrame(g2); G2["family_name"] = G2.family.map(S.fam_name)
G2["q_adj"] = np.nan
for f in KEY7:
    m = (G2.family == f) & (G2.stratum != "all normative sources (script 50 model)"); G2.loc[m, "q_adj"] = bh(G2.loc[m, "p_adj"].values)
save(G2, "G2_within_form.csv")
say(f"Forms with at least 100 normative sources in each group: {', '.join(forms)}. Model of script 50 without the form covariate, fitted "
    "within each form; clustered by organization; q is Benjamini-Hochberg within family across these forms.")
say()
for f in KEY7:
    say(f"**{S.fam_name[f]}**"); say()
    for _, r in G2[G2.family == f].iterrows():
        say(f"- {r.stratum}: n {r.n_physical} / {r.n_general}; shares {pct(r.share_physical)} / {pct(r.share_general)}; "
            f"OR unadj {fo(r, 'unadj')}; OR adj {fo(r)}; q {qf(r.q_adj)}")
    say()
print("G2 done", flush=True)

# ================================================================== G3. within terciles of text length
say("## G3. Within terciles of text length"); say()
d["len_tercile"] = pd.qcut(d.text_words.rank(method="first"), 3, labels=["short", "middle", "long"])
cuts = d.groupby("len_tercile", observed=True).text_words.agg(["min", "max", "median"])
X_nolen = design(d, drop=("loglen",))
g3 = []
for f in KEY7:
    for t in ["short", "middle", "long"]:
        idx = d.index[d.len_tercile == t]
        g3.append({"tercile": t, "words_min": cuts.loc[t, "min"], "words_max": cuts.loc[t, "max"], "family": f, **contrast(FY[f], idx, X_nolen)})
G3 = pd.DataFrame(g3); G3["family_name"] = G3.family.map(S.fam_name)
for f in KEY7:
    m = G3.family == f; G3.loc[m, "q_adj"] = bh(G3.loc[m, "p_adj"].values)
save(G3, "G3_within_length_tercile.csv")
say("Terciles of text length (words) over the 5,279 normative main sources (ties broken by order): " + "; ".join(
    f"{t} {int(cuts.loc[t, 'min']):,} to {int(cuts.loc[t, 'max']):,} (median {int(cuts.loc[t, 'median']):,})" for t in cuts.index) + ". "
    f"Median length: physical {int(d[d.physical].text_words.median()):,}, general {int(d[~d.physical].text_words.median()):,}. "
    "Model of script 50 without the length covariate; q within family across terciles.")
say()
for f in KEY7:
    say(f"**{S.fam_name[f]}**"); say()
    for _, r in G3[G3.family == f].iterrows():
        say(f"- {r.tercile}: n {r.n_physical} / {r.n_general}; shares {pct(r.share_physical)} / {pct(r.share_general)}; "
            f"OR unadj {fo(r, 'unadj')}; OR adj {fo(r)}; q {qf(r.q_adj)}")
    say()
print("G3 done", flush=True)

# ================================================================== G4. emphasized codes only
say("## G4. Emphasized codes only (code 2)"); say()
g4 = []
for lab, drop in (("all principles", False), ("without the 28 physical-AI-specific principles", True)):
    rows = []
    for f in fams:
        y = fam_ind(YE, f, drop); yp = fam_ind(Y, f, drop)
        r = {"variant": lab, "family": f, "family_name": S.fam_name[f], **contrast(y, d.index, X0)}
        # share of family-present sources in which the family is emphasized, by group
        r["emph_given_present_physical"] = y[d.physical & (yp > 0)].mean(); r["emph_given_present_general"] = y[~d.physical & (yp > 0)].mean()
        rows.append(r)
    R = pd.DataFrame(rows)
    for t in ("unadj", "adj"): R[f"q_{t}"] = bh(R[f"p_{t}"].values)
    g4.append(R)
G4 = pd.concat(g4, ignore_index=True)
# present-or-emphasized reference from script 50 / script 51 definitions
G4["or_adj_present"] = G4.family.map({f: base[f]["or_adj"] for f in fams})
FYns = pd.DataFrame({f: fam_ind(Y, f, True) for f in fams})
ns_base = {f: contrast(FYns[f], d.index, X0, unadj=False)["or_adj"] for f in fams}
G4.loc[G4.variant != "all principles", "or_adj_present"] = G4.loc[G4.variant != "all principles", "family"].map(ns_base)
save(G4, "G4_emphasized_families.csv")
say("Family counted when at least one of its principles is coded 2 (emphasized) in the source. Same set (5,279 normative main sources), "
    "covariates and clustering as script 50; q Benjamini-Hochberg across the 16 families within each variant. 'Present OR' is the "
    "adjusted odds ratio with present-or-emphasized codes (script 50; for the second variant, the script 51 A1 refit).")
say()
for lab, g in G4.groupby("variant", sort=False):
    say(f"**{lab}**"); say()
    for _, r in g.iterrows():
        say(f"- {r.family_name}: emphasized physical {r.k_physical}/{r.n_physical} ({pct(r.share_physical)}), general {r.k_general}/{r.n_general} "
            f"({pct(r.share_general)}); OR unadj {fo(r, 'unadj')} q {qf(r.q_unadj)}; OR adj {fo(r)} q {qf(r.q_adj)}; present OR {r.or_adj_present:.2f}; "
            f"emphasized among present: physical {pct(r.emph_given_present_physical)}, general {pct(r.emph_given_present_general)}")
    say()
# principle level
pp = [i for i in ids if S.family[i] in ("F06", "F07") and int(YE[i].sum()) >= 100]
rows = []
for i in pp:
    r = {"principle": i, "name": S.name[i], "family": S.fam_name[S.family[i]], "k_emphasized": int(YE[i].sum()), **contrast(YE[i].astype(float), d.index, X0)}
    a = A50[(A50.level == "principle") & (A50.id == i)]
    r["or_adj_present"] = a.or_adj.iloc[0] if len(a) else np.nan
    rows.append(r)
G4p = pd.DataFrame(rows)
for t in ("unadj", "adj"): G4p[f"q_{t}"] = bh(G4p[f"p_{t}"].values)
save(G4p, "G4_emphasized_principles_fairness_privacy.csv")
nf = sum(S.family[i] in ("F06", "F07") for i in ids)
say(f"Principle level: {len(pp)} of the {nf} principles of the fairness and privacy families are emphasized by at least 100 normative main "
    "sources; q across these principles.")
say()
for _, r in G4p.iterrows():
    say(f"- {r['name']} ({r.family}): emphasized physical {pct(r.share_physical)}, general {pct(r.share_general)}; OR unadj {fo(r, 'unadj')} q {qf(r.q_unadj)}; "
        f"OR adj {fo(r)} q {qf(r.q_adj)}; present OR adj (script 50) {r.or_adj_present:.2f}")
say()
print("G4 done", flush=True)

# ================================================================== G5. differential over-marking
say("## G5. Differential false-positive rate needed to produce the fairness and privacy contrasts"); say()
targets = []
for f in ("F06", "F07"):
    targets.append((S.fam_name[f] + " (family)", FY[f]))
    top_i = Y[[i for i in ids if S.family[i] == f]].mean().sort_values(ascending=False, kind="mergesort").index[0]
    targets.append((S.name[top_i] + " (most common principle of the family)", Y[top_i].astype(float)))
g5, g5s = [], []
for lab, y in targets:
    pp_, pg_ = y[d.physical].mean(), y[~d.physical].mean()
    lor_obs = np.log(pp_ / (1 - pp_)) - np.log(pg_ / (1 - pg_))
    for s in (0.80, 0.93, 1.00):
        pmax = pp_ / s
        for pi in np.round(np.arange(0, 1.0001, 0.005), 3):
            for scen in ("whole gap", "half the gap, points", "half the gap, log odds"):
                if scen == "whole gap": pig = pi
                elif scen == "half the gap, points": pig = pi + (pg_ - pp_) / 2  # true gap in points = half the observed gap
                else:
                    if not 0 < pi < 1: continue
                    lo = np.log(pi / (1 - pi)) - lor_obs / 2; pig = 1 / (1 + np.exp(-lo))
                if not 0 <= pig < 1 or pi >= 1: continue
                fp = (pp_ - s * pi) / (1 - pi); fg = (pg_ - s * pig) / (1 - pig)
                ok = 0 <= fp <= 1 and 0 <= fg <= 1
                g5.append({"target": lab, "p_physical": pp_, "p_general": pg_, "s": s, "scenario": scen, "pi_physical": pi, "pi_general": pig,
                           "fpr_physical": fp, "fpr_general": fg, "fpr_difference": fg - fp, "feasible": ok})
G5 = pd.DataFrame(g5)
save(G5, "G5_false_positive_grid.csv")
for (lab, s, scen), g in G5[G5.feasible].groupby(["target", "s", "scenario"], sort=False):
    r = g.loc[g.fpr_difference.idxmin()]
    g5s.append({"target": lab, "p_physical": r.p_physical, "p_general": r.p_general, "s": s, "scenario": scen,
                "pi_physical_range": f"{g.pi_physical.min():.3f} to {g.pi_physical.max():.3f}",
                "min_fpr_difference": r.fpr_difference, "at_pi_physical": r.pi_physical, "fpr_physical_at_min": r.fpr_physical,
                "fpr_general_at_min": r.fpr_general,
                "fpr_difference_at_pi_physical_half_max": g.iloc[(g.pi_physical - g.pi_physical.max() / 2).abs().argmin()].fpr_difference})
G5s = pd.DataFrame(g5s); save(G5s, "G5_false_positive_summary.csv")
say("Model: observed share p_g = s * pi_g + f_g * (1 - pi_g), with the same sensitivity s in both groups and group-specific "
    "false-positive rates f_g. 'Whole gap': pi_physical = pi_general = pi. 'Half the gap, points': true general prevalence exceeds "
    "true physical prevalence by half the observed difference in points. 'Half the gap, log odds': the true odds ratio is the "
    "square root of the observed unadjusted odds ratio. The grid runs over pi_physical in steps of 0.005 over the values for which both "
    "false-positive rates lie in [0, 1]. Unadjusted shares among normative main sources.")
say()
for _, r in G5s.iterrows():
    say(f"- {r.target}, observed {pct(r.p_physical)} / {pct(r.p_general)}, s = {r.s:.2f}, {r.scenario}: feasible pi_physical {r.pi_physical_range}; "
        f"smallest f_general - f_physical {r.min_fpr_difference:.3f} (at pi_physical {r.at_pi_physical:.3f}: f_physical {r.fpr_physical_at_min:.3f}, "
        f"f_general {r.fpr_general_at_min:.3f}); at mid-range pi_physical {r.fpr_difference_at_pi_physical_half_max:.3f}")
say()


# audit sample: primary positives not confirmed by the second coder
def read_codes(dirs):
    R, nc = {}, 0
    for dd in dirs:
        for fpath in glob.glob(os.path.join(args.work, "pass2", dd, "*.json")):
            j = json.load(open(fpath)); a = j["annotation"]; c = a.get("codes") or {}
            nc += bool(a.get("not_codable"))
            R[j["key"]] = np.array([int(c.get(i, 0)) for i in ids], dtype=int)
    return R, nc


SO, nc_so = read_codes(["sonnet", "sonnet_supp"]); OP, nc_op = read_codes(["opus", "opus_supp"])
main = S.sets["main"]


def newcombe(k1, n1, k2, n2):
    if not n1 or not n2: return np.nan, np.nan, np.nan
    p1, l1, u1 = wilson(k1, n1); p2, l2, u2 = wilson(k2, n2); dlt = p1 - p2
    return dlt, dlt - np.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), dlt + np.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)


g5a = []
for pair, SC, nc in (("Haiku vs Sonnet", SO, nc_so), ("Haiku vs Opus", OP, nc_op)):
    keys = sorted(k for k in SC if k in main.index and main[k])
    ph = D.loc[keys, "physical"].values
    Hm = M.loc[keys, ids].values; Sm = np.array([SC[k] for k in keys])
    units = []
    for f in ("F06", "F07"):
        cols = [j for j, i in enumerate(ids) if S.family[i] == f]
        top_i = Y[[i for i in ids if S.family[i] == f]].mean().sort_values(ascending=False, kind="mergesort").index[0]
        units += [(S.fam_name[f] + " (family)", cols), (S.name[top_i] + " (principle)", [ids.index(top_i)])]
    for u, cols in units:
        for prim_lab, hpos in (("primary present or emphasized", (Hm[:, cols] > 0).any(1)), ("primary emphasized", (Hm[:, cols] == 2).any(1))):
            spos = (Sm[:, cols] > 0).any(1)
            r = {"pair": pair, "unit": u, "primary_positive": prim_lab, "second_not_codable_files": nc, "sources_physical": int(ph.sum()), "sources_general": int((~ph).sum())}
            for g, m in (("physical", ph), ("general", ~ph)):
                n = int((hpos & m).sum()); k = int((hpos & m & ~spos).sum())
                p, lo, hi = wilson(k, n) if n else (np.nan, np.nan, np.nan)
                r.update({f"primary_pos_{g}": n, f"unconfirmed_{g}": k, f"share_unconfirmed_{g}": float(p), f"lo_{g}": float(lo), f"hi_{g}": float(hi),
                          f"second_only_{g}": int((~hpos & m & spos).sum())})
            dlt, lo, hi = newcombe(r["unconfirmed_general"], r["primary_pos_general"], r["unconfirmed_physical"], r["primary_pos_physical"])
            r.update({"diff_general_minus_physical": float(dlt), "diff_lo": float(lo), "diff_hi": float(hi),
                      "fisher_p": stats.fisher_exact([[r["unconfirmed_general"], r["primary_pos_general"] - r["unconfirmed_general"]],
                                                      [r["unconfirmed_physical"], r["primary_pos_physical"] - r["unconfirmed_physical"]]])[1]})
            g5a.append(r)
G5a = pd.DataFrame(g5a); save(G5a, "G5_audit_unconfirmed_positives.csv")
say("Audit sample (model against model, no human codes): share of the primary coder's (Haiku) positives that the second coder does "
    "not confirm (codes no principle of the unit), by group, with Wilson 95% intervals; difference general minus physical with a "
    "Newcombe interval; Fisher p. Main-corpus sources only. 'Primary emphasized' takes only Haiku's code-2 positives; the second "
    "coder confirms with any code.")
say()
for _, r in G5a.iterrows():
    say(f"- {r.pair}, {r.unit}, {r.primary_positive}: physical {r.unconfirmed_physical}/{r.primary_pos_physical} unconfirmed "
        f"({pct(r.share_unconfirmed_physical)}, {pct(r.lo_physical)} to {pct(r.hi_physical)}); general {r.unconfirmed_general}/{r.primary_pos_general} "
        f"({pct(r.share_unconfirmed_general)}, {pct(r.lo_general)} to {pct(r.hi_general)}); difference {100 * r.diff_general_minus_physical:.1f} points "
        f"({100 * r.diff_lo:.1f} to {100 * r.diff_hi:.1f}), Fisher p {r.fisher_p:.2g}; second-coder-only positives physical {r.second_only_physical}, general {r.second_only_general}")
say()
print("G5 done", flush=True)

# ================================================================== G6. agreement on the physical-AI label
say("## G6. Agreement on the physical-AI label"); say()
p1 = {}
for nm in ("haiku", "sonnet"):
    R = {}
    for dd in (f"pass1/{nm}_supp", f"pass1/{nm}"):      # main-run reading wins for a source read in both runs (as in 05_flatten)
        for fpath in glob.glob(os.path.join(args.work, dd, "*.json")):
            j = json.load(open(fpath)); R[j["key"]] = j["annotation"].get("physical_ai_relevance", "")
    p1[nm] = R
both = sorted(set(p1["haiku"]) & set(p1["sonnet"]))
cr = {"central", "relevant"}
lab_mism = sum(p1["haiku"][k] != D.physical_ai_relevance.get(k, None) for k in both if k in D.index)


def kappa(x, y):
    x, y = np.asarray(x, bool), np.asarray(y, bool); po = (x == y).mean(); pe = x.mean() * y.mean() + (1 - x.mean()) * (1 - y.mean())
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


g6 = []
for sub, keep in (("all double-read sources", lambda k: True), ("main corpus (analysis set main)", lambda k: k in main.index and main[k]),
                  ("normative main sources", lambda k: k in norm.index and norm[k])):
    ks = [k for k in both if keep(k)]
    h = np.array([p1["haiku"][k] in cr for k in ks]); s = np.array([p1["sonnet"][k] in cr for k in ks])
    g6.append({"subset": sub, "sources": len(ks), "agreement": (h == s).mean(), "kappa": kappa(h, s),
               "haiku_phys_sonnet_phys": int((h & s).sum()), "haiku_phys_sonnet_gen": int((h & ~s).sum()),
               "haiku_gen_sonnet_phys": int((~h & s).sum()), "haiku_gen_sonnet_gen": int((~h & ~s).sum())})
G6 = pd.DataFrame(g6); save(G6, "G6_label_agreement.csv")
ks_n = [k for k in both if k in norm.index and norm[k]]
lv = ["central", "relevant", "passing", "irrelevant"]
ct4 = pd.crosstab(pd.Series([p1["haiku"][k] for k in ks_n], name="haiku"), pd.Series([p1["sonnet"][k] for k in ks_n], name="sonnet")).reindex(index=lv, columns=lv, fill_value=0)
ct4.reset_index().to_csv(os.path.join(OUT, "G6_label_crosstab_4level_normative.csv"), index=False)
say(f"Physical = physical_ai_relevance 'central' or 'relevant' in the first-pass reading (derive.py, line `D['physical'] = "
    f"D.physical_ai_relevance.isin(cr)`). The primary label is Haiku's main-run reading (it differs from the label in the analysis "
    f"tables in {lab_mism} of the {len(both)} double-read sources; one source read in both the main and the supplement run has "
    f"'relevant' in the main run and 'passing' in the supplement run, and the main-run reading is used, as in the analysis tables). Second reader: Sonnet, first pass, {len(both)} sources. Opus did not do the first pass "
    "(it coded only principles in the second pass), so no Haiku-against-Opus agreement on this label exists.")
say()
for _, r in G6.iterrows():
    say(f"- {r.subset} ({r.sources}): agreement {pct(r.agreement)}, kappa {r.kappa:.2f}; Haiku physical and Sonnet physical {r.haiku_phys_sonnet_phys}, "
        f"Haiku physical and Sonnet general {r.haiku_phys_sonnet_gen}, Haiku general and Sonnet physical {r.haiku_gen_sonnet_phys}, both general {r.haiku_gen_sonnet_gen}")
say()
say("Four-level cross-tabulation, normative main sources (rows Haiku, columns Sonnet):"); say()
say("| Haiku \\ Sonnet | " + " | ".join(lv) + " |"); say("|---|" + "---|" * len(lv))
for i_, row in ct4.iterrows(): say(f"| {i_} | " + " | ".join(str(int(v)) for v in row.values) + " |")
say()
# effect of dropping label disagreements in the audit sample (primary codes, unadjusted, Haldane)
ks = [k for k in both if k in norm.index and norm[k]]
h = pd.Series({k: p1["haiku"][k] in cr for k in ks}); s = pd.Series({k: p1["sonnet"][k] in cr for k in ks})
assert (h == D.loc[ks, "physical"]).all()


def haldane(y, ph):
    ka, kb, na, nb = y[ph].sum(), y[~ph].sum(), ph.sum(), (~ph).sum()
    lor = np.log((ka + .5) / (na - ka + .5)) - np.log((kb + .5) / (nb - kb + .5))
    se = np.sqrt(1 / (ka + .5) + 1 / (na - ka + .5) + 1 / (kb + .5) + 1 / (nb - kb + .5))
    return {"n_physical": int(na), "n_general": int(nb), "share_physical": ka / na, "share_general": kb / nb,
            "or": np.exp(lor), "lo": np.exp(lor - 1.96 * se), "hi": np.exp(lor + 1.96 * se)}


g6b = []
agree = (h == s).values
for f in KEY7:
    y = FY.loc[ks, f].values
    for lab, yy, ph in (("Haiku label, all", y, h.values), ("Sonnet label, all", y, s.values), ("label agreed, disagreements dropped", y[agree], h.values[agree])):
        g6b.append({"family": S.fam_name[f], "variant": lab, **haldane(yy, ph)})
    # same in the full set, for reference
    g6b.append({"family": S.fam_name[f], "variant": "full normative set, unadjusted (reference)", **haldane(FY[f].values, d.physical.values)})
G6b = pd.DataFrame(g6b); save(G6b, "G6_audit_drop_disagreements.csv")
say(f"Audit sample, normative main sources read by both ({len(ks)}; {int((~agree).sum())} with disagreement on the label). "
    "Unadjusted odds ratios (0.5 added to each cell), Haiku's principle codes:")
say()
for _, r in G6b.iterrows():
    say(f"- {r.family}, {r.variant}: n {r.n_physical} / {r.n_general}; shares {pct(r.share_physical)} / {pct(r.share_general)}; OR {r['or']:.2f} ({r.lo:.2f} to {r.hi:.2f})")
say()
# extra: full corpus, sources on which all three relevance readers agree
inb = d.in_router_set & d.in_jev114_set
conc = inb & ((d.physical_votes == 3) | (d.physical_votes == 0))
g6c = []
for f in KEY7:
    g6c.append({"family": f, "family_name": S.fam_name[f], "subset": "in both earlier filter sets, all three readers agree", **contrast(FY[f], d.index[conc], X0)})
    g6c.append({"family": f, "family_name": S.fam_name[f], "subset": "in both earlier filter sets, all", **contrast(FY[f], d.index[inb], X0)})
G6c = pd.DataFrame(g6c)
for sub in G6c.subset.unique():
    m = G6c.subset == sub; G6c.loc[m, "q_adj"] = bh(G6c.loc[m, "p_adj"].values)
save(G6c, "G6_three_reader_agreement_contrasts.csv")
say(f"Extra, full corpus: normative main sources in both earlier relevance-filter sets ({int(inb.sum()):,}; their physical ratings come "
    f"from the two earlier filters, whose models are not this study's), restricted to those on which all three readers agree "
    f"({int(conc.sum()):,}: {int((conc & d.physical).sum()):,} physical, {int((conc & ~d.physical).sum()):,} general). Model of script 50; q within subset over the 7 families.")
say()
for _, r in G6c.iterrows():
    say(f"- {r.family_name}, {r.subset}: n {r.n_physical} / {r.n_general}; OR adj {fo(r)}; q {qf(r.q_adj)}")
say()
print("G6 done", flush=True)

# ================================================================== G7. counts by voice
say("## G7. Sources by voice in three bases"); say()
g7 = pd.DataFrame({"voice": VOICE_ORDER})
for lab, m in (("main analysis set", S.sets["main"]), ("normative main", norm), ("normative with supplement", S.sets["plus_normative"])):
    vcnt = D.loc[m, "voice"].value_counts(); g7[lab] = g7.voice.map(vcnt).fillna(0).astype(int)
other = set(D.loc[S.sets["plus"], "voice"]) - set(VOICE_ORDER)
tot = {lab: int(m.sum()) for lab, m in (("main analysis set", S.sets["main"]), ("normative main", norm), ("normative with supplement", S.sets["plus_normative"]))}
g7 = pd.concat([g7, pd.DataFrame([{"voice": "total", **tot}])], ignore_index=True)
save(g7, "G7_voice_counts.csv")
say(f"Voices outside the 15-level list: {sorted(other) or 'none'}.")
for _, r in g7.iterrows():
    say(f"- {r.voice}: {r['main analysis set']:,} / {r['normative main']:,} / {r['normative with supplement']:,}")
say()
open(os.path.join(OUT, "53_followup_log.txt"), "w").write("\n".join(LOG) + "\n")
print("done", flush=True)
