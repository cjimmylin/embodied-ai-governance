"""Sensitivity analyses requested by reviewers of the conference paper (A1 to A6; A7 is a written finding in SUMMARY.md).

A1. Codebook granularity: coverage of physical-AI and general-AI expressions by the general-AI and pooled top-20 lists
    under (a) the full codebook, (b) the 100 principles not specific to physical AI, (c) a merged codebook in which every
    physical-AI-specific principle is merged (logical OR) into the most prevalent non-specific principle of its family,
    (d) the 16 families. Also: adjusted contrasts of the 100 non-specific principles (from script 50's table), and the
    family-level adjusted odds ratios refitted with physical-specific principles left out of each family indicator.
A2. Kind of machine and military content: family-level adjusted odds ratios (i) without autonomous-weapon and defence
    sources, (ii) for each kind of machine with at least 100 normative physical-AI sources against all general-AI sources.
A3. Noise in the covariate labels: 200 replications in which voice, document form and region are reassigned at random
    with probability one minus the between-model agreement; the 16 family models are refitted each time.
A4. Coder disagreement by group in the double-coded audit samples (Haiku against Sonnet, 460 sources; Haiku against
    Opus, 100 sources), restricted to main-corpus sources.
A5. Differential misclassification needed to remove each significant family contrast, and misclassification-corrected
    odds ratios under non-differential error (function `misclassification_grid`; the grid can be replaced by estimates).
A6. Demand lists against the embodied-AI benchmark audit.

    OPENBLAS_NUM_THREADS=2 python3 51_sensitivity_analyses.py /path/to/tables [--reps 200] [--work /home/user/work]

The definitions (analysis sets, covariates, clustering, Benjamini-Hochberg) are those of 50_target_analyses.py and
analysis_common.py. Fixed seeds; the output is deterministic. Only aggregates are written to
values_study/results/sensitivity/; nothing per source is written inside the repository.
"""
import argparse, glob, json, os, sys, time, warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from analysis_common import load, bh, explode, RESULTS, STUDY
from derive import FIX

warnings.filterwarnings("ignore")
ap = argparse.ArgumentParser()
ap.add_argument("tables"); ap.add_argument("--reps", type=int, default=200); ap.add_argument("--work", default="/home/user/work")
ap.add_argument("--skip-a3", action="store_true")
args = ap.parse_args()
S = load(args.tables, layer="closed")
OUT = os.path.join(RESULTS, "sensitivity"); os.makedirs(OUT, exist_ok=True)
PRIV = os.path.join(args.work, "sensitivity"); os.makedirs(PRIV, exist_ok=True)
D, B, ids = S.docs, S.B, S.ids
fams = sorted(S.fam_name)
spec = [i for i in ids if S.scope[i] == "physical_ai_specific"]
nonspec = [i for i in ids if i not in spec]
norm = S.sets["normative"]
MD = ["# Sensitivity analyses: generated tables", "", "Written by `scripts/51_sensitivity_analyses.py`. Aggregates only.", ""]


def say(s=""): MD.append(s)


def table(df, fmt=None):
    """Markdown table of a data frame; fmt maps column -> format string or function."""
    fmt = fmt or {}
    say("| " + " | ".join(map(str, df.columns)) + " |"); say("|" + "---|" * len(df.columns))
    for _, r in df.iterrows():
        cells = []
        for c in df.columns:
            v = r[c]; f = fmt.get(c)
            if callable(f): cells.append(f(v))
            elif f and isinstance(v, (int, float, np.integer, np.floating)) and v == v: cells.append(format(v, f))
            elif isinstance(v, float) and v != v: cells.append("")
            else: cells.append(str(v))
        say("| " + " | ".join(cells) + " |")
    say()


pct = lambda v: "" if v != v else f"{100 * v:.1f}%"

# ------------------------------------------------------------------ the model of script 50 (copied definitions)
d = D.loc[norm].copy()
big = ["government", "academia", "intergovernmental", "regulator", "industry"]
d["voice_c"] = d.voice.where(d.voice.isin(big), "other voices")
d["region_c"] = d.wb_region.replace("", "unknown")
d["period_c"] = d.period.replace("", "undated")
vc = d.document_form.value_counts()
d["form_c"] = d.document_form.where(d.document_form.map(vc) >= 100, "other forms")
d["english"] = (d.language.astype(str).str.lower().str[:2] == "en").astype(int)
d["loglen"] = np.log10(d.text_words.fillna(d.text_words.median()).clip(lower=10))


def design(dd):
    X = pd.get_dummies(dd[["voice_c", "region_c", "period_c", "form_c"]], drop_first=True).astype(float)
    X["english"] = dd.english; X["loglen"] = dd.loglen; X["physical"] = dd.physical.astype(float)
    return sm.add_constant(X)


X0 = design(d)
Y = B.loc[d.index]


def fam_ind(f, drop_specific=False):
    cols = [i for i in ids if S.family[i] == f and not (drop_specific and i in spec)]
    return Y[cols].max(axis=1).astype(float) if cols else pd.Series(np.nan, index=Y.index)


FY = pd.DataFrame({f: fam_ind(f) for f in fams})
FYns = pd.DataFrame({f: fam_ind(f, True) for f in fams})


def fit(y, X, grp, cols=None):
    """Log odds ratio of physical, clustered by organization; NaN if the fit fails (same rule as script 50)."""
    cols = cols or list(X.columns)
    Xs = X[cols]
    keep = [c for c in Xs.columns if c in ("const", "physical") or Xs[c].nunique() > 1]
    try:
        r = sm.GLM(y.values, Xs[keep].values, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": grp}, maxiter=200)
        j = keep.index("physical"); b, se = r.params[j], r.bse[j]
        if not np.isfinite(b) or not np.isfinite(se) or se > 5: raise ValueError
        return b, se, r.pvalues[j]
    except Exception:
        return np.nan, np.nan, np.nan


def family_models(mask, FYm=FY, X=None, label=""):
    """Adjusted family odds ratios of physical vs general on the normative sources in mask (boolean over d)."""
    X = X0 if X is None else X
    idx = d.index[mask]; Xs = X.loc[idx]; grp = pd.factorize(d.loc[idx, "host"])[0]; ph = d.loc[idx, "physical"]
    rows = []
    for f in fams:
        y = FYm.loc[idx, f]
        b, se, p = fit(y, Xs, grp) if y.notna().all() and y.sum() > 0 else (np.nan, np.nan, np.nan)
        rows.append({"subset": label, "family": f, "family_name": S.fam_name[f], "n_physical": int(ph.sum()), "n_general": int((~ph).sum()),
                     "share_physical": y[ph].mean(), "share_general": y[~ph].mean(), "lor": b, "se": se, "p": p})
    R = pd.DataFrame(rows); R["q"] = bh(R.p.values)
    R["or"] = np.exp(R.lor); R["or_lo"] = np.exp(R.lor - 1.96 * R.se); R["or_hi"] = np.exp(R.lor + 1.96 * R.se)
    return R


ALL = pd.Series(True, index=d.index)
base_fam = family_models(ALL, label="all normative main sources")
A50 = pd.read_csv(os.path.join(RESULTS, "closed", "50_target_analyses", "adjusted_physical_contrast.csv"))
chk = A50[A50.level == "family"].set_index("id").or_adj.reindex(fams).values
assert np.allclose(chk, base_fam["or"].values, atol=1e-3), "family models do not reproduce script 50"
orfmt = lambda r: f"{r['or']:.2f} ({r.or_lo:.2f} to {r.or_hi:.2f})" if r["or"] == r["or"] else "not estimable"
print("base family models reproduce script 50", flush=True)

# ================================================================== A1. codebook granularity
say("## A1. Codebook granularity"); say()
phys_m, gen_m = norm & D.physical, norm & ~D.physical


def coverage(Mx, cols, label):
    """Coverage of physical and general expressions by the general-AI and pooled top 20 (or top k for families)."""
    Mn = Mx.loc[norm, cols]
    pooled = Mn.mean().sort_values(ascending=False, kind="mergesort")
    gen = Mx.loc[gen_m, cols].mean().sort_values(ascending=False, kind="mergesort")
    out = []
    ks = (3, 5) if label.startswith("(d)") else (20,)
    for k in ks:
        for lname, lst in ((f"general-AI top {k}", list(gen.index[:k])), (f"pooled top {k}", list(pooled.index[:k]))):
            r = {"codebook": label, "units": len(cols), "list": lname}
            for g, m in (("physical", phys_m), ("general", gen_m)):
                b = Mx.loc[m, cols]; tot = b.values.sum()
                r[f"expressions_{g}"] = int(tot); r[f"coverage_{g}"] = b[lst].values.sum() / tot
            r["gap_pp"] = 100 * (r["coverage_general"] - r["coverage_physical"])
            r["members"] = "; ".join(lst)
            out.append(r)
    return out, gen


cov_rows = []
r_a, _ = coverage(B, ids, "(a) full codebook, 128 principles"); cov_rows += r_a
ref = {"general-AI top 20": (0.351, 0.509), "pooled top 20": (0.373, 0.505)}
for r in r_a:
    if abs(round(r["coverage_physical"], 3) - ref[r["list"]][0]) > 0.0005 or abs(round(r["coverage_general"], 3) - ref[r["list"]][1]) > 0.0005:
        sys.exit(f"A1(a) does not reproduce the paper's coverage for {r['list']}: {r['coverage_physical']:.4f} / {r['coverage_general']:.4f}")
r_b, _ = coverage(B, nonspec, "(b) 100 non-specific principles"); cov_rows += r_b
# (c) merged codebook
prev_pooled = B.loc[norm, ids].mean()
merge_into = {}
for f in fams:
    ns = [i for i in nonspec if S.family[i] == f]; sp = [i for i in spec if S.family[i] == f]
    if not sp: continue
    target = prev_pooled[ns].sort_values(ascending=False, kind="mergesort").index[0] if ns else sp[0]
    for i in sp: merge_into[i] = target
Bm = B.copy()
for i, t in merge_into.items(): Bm[t] = np.maximum(Bm[t], B[i])
mcols = [i for i in ids if i not in merge_into]
r_c, _ = coverage(Bm, mcols, f"(c) merged codebook, {len(mcols)} principles"); cov_rows += r_c
# (d) families
Bf = pd.DataFrame({f: B[[i for i in ids if S.family[i] == f]].max(axis=1) for f in fams})
r_d, _ = coverage(Bf, fams, "(d) 16 families"); cov_rows += r_d
COV = pd.DataFrame(cov_rows)
name_of = lambda x: S.name.get(x, S.fam_name.get(x, x))
COV["members"] = COV.members.map(lambda s: "; ".join(name_of(x) for x in s.split("; ")))
COV.round(4).to_csv(os.path.join(OUT, "A1_coverage.csv"), index=False)
say("### Coverage of each group's expressions by a short list"); say()
say("Physical and general: normative main sources (physical AI central or relevant, and the rest). Coverage = share of the "
    "group's expressions (source-principle pairs, or source-family pairs in (d)) on the listed units. Lists are recomputed "
    "within each codebook variant.")
say()
table(COV[["codebook", "units", "list", "expressions_physical", "coverage_physical", "expressions_general", "coverage_general", "gap_pp"]]
      .rename(columns={"expressions_physical": "physical expressions", "coverage_physical": "physical coverage", "expressions_general": "general expressions",
                       "coverage_general": "general coverage", "gap_pp": "gap, points"}),
      {"physical coverage": pct, "general coverage": pct, "gap, points": ".1f", "physical expressions": ",", "general expressions": ","})
mg = pd.DataFrame([{"specific principle": S.name[i], "family": S.fam_name[S.family[i]], "merged into": S.name[t],
                    "share of normative sources, specific": prev_pooled[i], "share, target before merge": prev_pooled[t]}
                   for i, t in merge_into.items()])
mg.round(4).to_csv(os.path.join(OUT, "A1_merge_rule.csv"), index=False)
say("Merge rule for (c): each physical-AI-specific principle is merged (logical OR) into the non-specific principle of the same family "
    "with the highest share among all normative main sources. Every family has at least one non-specific principle.")
say()
table(mg, {"share of normative sources, specific": pct, "share, target before merge": pct})
lists_md = COV[["codebook", "list", "members"]]
say("Lists used:"); say()
for _, r in lists_md.iterrows(): say(f"- {r.codebook}, {r.list}: {r.members}.")
say()

# adjusted contrasts of the 100 non-specific principles (script 50's table)
P50 = A50[(A50.level == "principle")].copy()
P50["specific"] = P50.id.isin(spec)
ns50 = P50[~P50.specific]
mod = ns50[ns50.lor_adj.notna()]
qw = bh(mod.p_adj.values)
mod = mod.assign(q_within_100=qw)
cnt = []
for qcol, lab in (("q_adj", "q from script 50 (BH over all modeled principles)"), ("q_within_100", "q recomputed by BH within the non-specific principles")):
    s = mod[qcol] < .05
    cnt.append({"q definition": lab, "non-specific principles": len(ns50), "modeled (expressed by at least 100 sources)": len(mod),
                "differ, q < 0.05": int(s.sum()), "more often in physical-AI sources": int((s & (mod.lor_adj > 0)).sum()),
                "less often in physical-AI sources": int((s & (mod.lor_adj < 0)).sum())})
CNT = pd.DataFrame(cnt); CNT.to_csv(os.path.join(OUT, "A1_nonspecific_contrast_counts.csv"), index=False)
ns_list = mod.assign(family=mod.id.map(lambda i: S.fam_name[S.family[i]])).sort_values("lor_adj")[
    ["name", "family", "share_physical", "share_general", "or_adj", "or_adj_lo", "or_adj_hi", "q_adj", "q_within_100"]]
ns_list.round(4).to_csv(os.path.join(OUT, "A1_nonspecific_contrasts.csv"), index=False)
say("### Adjusted contrasts of the 100 non-specific principles (script 50's models)"); say()
table(CNT)
say("Non-specific principles that differ (q < 0.05 in script 50), less often in physical-AI sources first:"); say()
sig = ns_list[ns_list.q_adj < .05]
table(sig.assign(OR=[f"{a:.2f} ({b:.2f} to {c:.2f})" for a, b, c in zip(sig.or_adj, sig.or_adj_lo, sig.or_adj_hi)])[
    ["name", "family", "share_physical", "share_general", "OR", "q_adj"]].rename(columns={"share_physical": "physical", "share_general": "general", "q_adj": "q"}),
      {"physical": pct, "general": pct, "q": lambda v: "<0.0001" if v < 1e-4 else f"{v:.2g}"})
# family models without the specific principles
fam_ns = family_models(ALL, FYns, label="families without physical-AI-specific principles")
cmp = base_fam[["family", "family_name", "share_physical", "share_general", "or", "or_lo", "or_hi", "q"]].merge(
    fam_ns[["family", "share_physical", "share_general", "or", "or_lo", "or_hi", "q"]], on="family", suffixes=("_full", "_nonspecific"))
cmp["specific_principles_dropped"] = cmp.family.map(lambda f: sum(S.family[i] == f for i in spec))
cmp.round(4).to_csv(os.path.join(OUT, "A1_family_contrast_without_specific.csv"), index=False)
say("### Family-level adjusted odds ratios, physical against general, with and without the physical-AI-specific principles"); say()
fo = lambda a, b, c: f"{a:.2f} ({b:.2f} to {c:.2f})"
table(pd.DataFrame({"Family": cmp.family_name, "Specific dropped": cmp.specific_principles_dropped,
                    "Physical / general, full": [f"{pct(a)} / {pct(b)}" for a, b in zip(cmp.share_physical_full, cmp.share_general_full)],
                    "OR full (95% CI)": [fo(*x) for x in zip(cmp.or_full, cmp.or_lo_full, cmp.or_hi_full)], "q full": cmp.q_full.map(lambda v: f"{v:.2g}"),
                    "Physical / general, non-specific only": [f"{pct(a)} / {pct(b)}" for a, b in zip(cmp.share_physical_nonspecific, cmp.share_general_nonspecific)],
                    "OR non-specific (95% CI)": [fo(*x) for x in zip(cmp.or_nonspecific, cmp.or_lo_nonspecific, cmp.or_hi_nonspecific)],
                    "q non-specific": cmp.q_nonspecific.map(lambda v: f"{v:.2g}")}))
print("A1 done", flush=True)

# ================================================================== A2. kind of machine and military content
say("## A2. Kind of machine and military content"); say()
types = d.physical_ai_types.astype(str).str.split("|").map(lambda v: {x for x in v if x})
sect = d.sectors.astype(str).str.split("|").map(lambda v: {x for x in v if x})
weap = types.map(lambda s: "autonomous_weapon" in s); defn = sect.map(lambda s: "defence" in s)
excl = (d.physical & (weap | defn)) | (~d.physical & defn)
say(f"Excluded for (i): {int((d.physical & (weap | defn)).sum())} physical-AI sources (autonomous weapon type {int((d.physical & weap).sum())}, "
    f"defence sector {int((d.physical & defn).sum())}) and {int((~d.physical & defn).sum())} general-AI sources in the defence sector. "
    f"Kept: {int((d.physical & ~excl).sum())} physical, {int((~d.physical & ~excl).sum())} general.")
say()
A2 = [base_fam.assign(subset="all physical vs all general")]
A2.append(family_models(~excl, label="(i) without weapons and defence"))
kinds = explode(d[d.physical], "physical_ai_types").physical_ai_types.value_counts()
kinds_ok = [k for k, n in kinds.items() if n >= 100 and k != "other"]
for k in kinds_ok:
    m = (~d.physical) | (d.physical & types.map(lambda s: k in s))
    A2.append(family_models(m, label=f"(ii) {k}"))
    print("A2", k, flush=True)
A2 = pd.concat(A2, ignore_index=True)
A2.round(4).to_csv(os.path.join(OUT, "A2_family_contrasts_by_subset.csv"), index=False)
say(f"Kinds of machine (physical_ai_types values) with at least 100 normative physical-AI sources: "
    + "; ".join(f"{k} {int(kinds[k])}" for k in kinds_ok) + f". 'other' ({int(kinds.get('other', 0))}) is left out. A source can count in more than one kind. "
    "Each subset is compared with all general-AI normative sources, with the covariates and clustering of script 50. "
    "q is Benjamini-Hochberg within the subset (16 families).")
say()
key_f = ["F06", "F07", "F05", "F01", "F11", "F02", "F10", "F16", "F03", "F04"]
for lab, g in A2.groupby("subset", sort=False):
    say(f"**{lab}** (physical {int(g.n_physical.iloc[0])}, general {int(g.n_general.iloc[0])})"); say()
    table(pd.DataFrame({"Family": g.family_name, "Physical": g.share_physical.map(pct), "General": g.share_general.map(pct),
                        "OR (95% CI)": [orfmt(r) for _, r in g.iterrows()], "q": g.q.map(lambda v: "" if v != v else f"{v:.2g}")}))
# compact matrix for fairness/privacy and others
W = A2.pivot_table(index="subset", columns="family", values="or", sort=False)
Wq = A2.pivot_table(index="subset", columns="family", values="q", sort=False)
comp = pd.DataFrame(index=W.index)
comp["n physical"] = A2.groupby("subset", sort=False).n_physical.first()
for f in key_f:
    comp[S.fam_name[f]] = [("" if v != v else f"{v:.2f}" + ("*" if q < .05 else "")) for v, q in zip(W[f], Wq[f])]
say("Compact view, adjusted odds ratios (* q < 0.05 within subset):"); say()
table(comp.reset_index())
print("A2 done", flush=True)

# ================================================================== A3. noise in the covariate labels
say("## A3. Noise in the covariate labels"); say()
W = pd.read_csv(os.path.join(STUDY, "reference", "countries_worldbank.csv"), keep_default_na=False).set_index("iso2")


def first_iso(issuers):
    for i in issuers or []:
        c = str(i.get("country", "")).strip().upper(); c = FIX.get(c, c)
        if c in W.index or c in ("EU", "INT"): return c
    return ""


def region(c): return "International" if c == "INT" else "European Union (body)" if c == "EU" else W.wb_region.get(c, "") if c else ""


p1 = {}
for nm in ("haiku", "sonnet"):
    R = {}
    for dd in (f"{args.work}/pass1/{nm}", f"{args.work}/pass1/{nm}_supp"):
        for f in glob.glob(os.path.join(dd, "*.json")):
            a = json.load(open(f))["annotation"]; R[os.path.basename(f)[:-5]] = a
    p1[nm] = R
both = sorted(set(p1["haiku"]) & set(p1["sonnet"]))
from derive import VOICE
vmap = lambda t: VOICE.get(t, "other")
vcoll = lambda v: v if v in big else "other voices"
fcoll = lambda f: f if f in set(d.form_c) else "other forms"
agr = {}
for fld, fn in (("issuer_type", lambda a: a.get("issuer_type")), ("voice (model levels)", lambda a: vcoll(vmap(a.get("issuer_type")))),
                ("document_form", lambda a: a.get("document_form")), ("document form (model levels)", lambda a: fcoll(a.get("document_form"))),
                ("region (World Bank, first issuer country)", lambda a: region(first_iso(a.get("issuers"))) or "unknown")):
    agr[fld] = np.mean([fn(p1["haiku"][k]) == fn(p1["sonnet"][k]) for k in both])
AG = pd.DataFrame({"field": list(agr), "sources read by both": len(both), "agreement": list(agr.values())})
AG.round(4).to_csv(os.path.join(OUT, "A3_covariate_agreement.csv"), index=False)
flip = {"voice_c": agr["issuer_type"], "form_c": agr["document_form"], "region_c": agr["region (World Bank, first issuer country)"]}
say(f"Between-model agreement (Haiku against Sonnet, first pass, {len(both)} sources read by both). Issuer type and document form "
    "agree in 92% and 89% of sources in `reliability_pass1.md`; region is not reported there and was computed here from the two "
    "readings with the rule of derive.py (first issuer country, World Bank region).")
say()
table(AG, {"agreement": pct})
say(f"Simulation: in each replication each source's voice, document form and region (at the levels used in the model) are "
    f"independently reassigned, with probability 1 - agreement (voice {1 - flip['voice_c']:.3f} from issuer type, form "
    f"{1 - flip['form_c']:.3f}, region {1 - flip['region_c']:.3f}), to a different category drawn in proportion to the category "
    "frequencies among normative main sources. The raw-field agreement is used for voice and form, which is lower than the "
    "agreement at the collapsed model levels, so the noise is if anything larger than observed. The 16 family models are refitted.")
say()
if not args.skip_a3:
    rng = np.random.default_rng(51)
    freqs = {c: d[c].value_counts(normalize=True) for c in flip}
    reps = args.reps; t0 = time.time(); sims = []
    for rep in range(reps):
        dd = d.copy()
        for c, a in flip.items():
            cur = dd[c].values.copy(); fl = rng.random(len(cur)) < (1 - a); fq = freqs[c]
            for cat in fq.index:
                ix = np.where(fl & (cur == cat))[0]
                if not len(ix): continue
                oth = fq.drop(cat); cur[ix] = rng.choice(oth.index.values, size=len(ix), p=(oth / oth.sum()).values)
            dd[c] = cur
        Xr = design(dd).reindex(columns=X0.columns, fill_value=0.0)
        Rr = family_models(ALL, X=Xr, label=str(rep)); sims.append(Rr[["family", "lor", "p", "q"]].assign(rep=rep))
        if rep == 4:
            el = time.time() - t0; print(f"A3: 5 replications in {el:.0f}s", flush=True)
            if el / 5 * reps > 40 * 60 and reps > 100:
                reps = 100; print("A3: reducing to 100 replications", flush=True)
        if rep + 1 >= reps: break
    SIM = pd.concat(sims); SIM.to_csv(os.path.join(PRIV, "A3_replications.csv"), index=False)
    rows = []
    for f in fams:
        s = SIM[SIM.family == f]; o = base_fam.set_index("family").loc[f]
        ok = s.lor.notna()
        rows.append({"family": S.fam_name[f], "OR original": o["or"], "p original": o.p, "q original": o.q,
                     "OR median": np.exp(s.lor[ok].median()), "OR 2.5%": np.exp(s.lor[ok].quantile(.025)), "OR 97.5%": np.exp(s.lor[ok].quantile(.975)),
                     "replications": int(ok.sum()), "direction changes": int((np.sign(s.lor[ok]) != np.sign(o.lor)).sum()),
                     "p >= 0.05 (of those with original p < 0.05)": int((s.p[ok] >= .05).sum()) if o.p < .05 else np.nan,
                     "q >= 0.05 (of those with original q < 0.05)": int((s.q[ok] >= .05).sum()) if o.q < .05 else np.nan,
                     "p < 0.05 (of those with original p >= 0.05)": int((s.p[ok] < .05).sum()) if o.p >= .05 else np.nan})
    A3 = pd.DataFrame(rows); A3.round(4).to_csv(os.path.join(OUT, "A3_label_noise.csv"), index=False)
    say(f"Replications: {reps} (seed 51), {time.time() - t0:.0f} seconds.")
    say()
    table(A3, {"OR original": ".2f", "p original": ".2g", "q original": ".2g", "OR median": ".2f", "OR 2.5%": ".2f", "OR 97.5%": ".2f",
               "p >= 0.05 (of those with original p < 0.05)": lambda v: "" if v != v else str(int(v)),
               "q >= 0.05 (of those with original q < 0.05)": lambda v: "" if v != v else str(int(v)),
               "p < 0.05 (of those with original p >= 0.05)": lambda v: "" if v != v else str(int(v))})
print("A3 done", flush=True)

# ================================================================== A4. coder disagreement by group
say("## A4. Coder disagreement in physical-AI and general-AI sources"); say()


def read_codes(dirs):
    R = {}
    for dd in dirs:
        for f in glob.glob(os.path.join(args.work, "pass2", dd, "*.json")):
            j = json.load(open(f)); c = j["annotation"].get("codes") or {}
            R[j["key"]] = np.array([int(c.get(i, 0)) for i in ids], dtype=int)
    return R


Hraw = read_codes(["haiku_supp", "haiku"]); SO = read_codes(["sonnet", "sonnet_supp"]); OP = read_codes(["opus", "opus_supp"])
main = S.sets["main"]
# primary codes are taken from the analysis matrix; check them against the main-run Haiku readings
H = {k: B.loc[k, ids].values.astype(int) for k in set(SO) | set(OP) if k in main.index and main[k]}
mism = sum(int(((Hraw[k] > 0).astype(int) != H[k]).any()) for k in H if k in Hraw)
say(f"Check: for the {len(H)} main-corpus sources in the two audit samples, the primary codes in the analysis matrix differ from the "
    f"main-run Haiku readings (pass2/haiku) in {mism} sources.")
say()


def kappa(x, y):
    x, y = np.asarray(x, bool), np.asarray(y, bool); po = (x == y).mean(); pe = x.mean() * y.mean() + (1 - x.mean()) * (1 - y.mean())
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def stats_pair(h, s):
    a = (h & s).sum(); b = (h & ~s).sum(); c = (~h & s).sum()
    return {"prev_primary": h.mean(), "prev_second": s.mean(), "agreement": (h == s).mean(), "kappa": kappa(h, s),
            "positive_agreement": 2 * a / (2 * a + b + c) if (2 * a + b + c) else np.nan, "ratio_primary_to_second": h.mean() / s.mean() if s.mean() > 0 else np.nan,
            "primary_only": int(b), "second_only": int(c), "both": int(a),
            "primary_finds_of_second": a / (a + c) if (a + c) else np.nan}


fam_cols = {f: [j for j, i in enumerate(ids) if S.family[i] == f] for f in fams}
rng4 = np.random.default_rng(52)
a4rows, orrows = [], []
for pair, SC in (("Haiku vs Sonnet", SO), ("Haiku vs Opus", OP)):
    keys = sorted(k for k in SC if k in H and k in main.index and main[k])
    Hx = np.array([H[k] > 0 for k in keys]); Sx = np.array([SC[k] > 0 for k in keys]); ph = D.loc[keys, "physical"].values
    PH = pd.DataFrame(Hx, index=keys, columns=ids).assign(physical=ph); PH.to_csv(os.path.join(PRIV, f"A4_{pair.replace(' ', '_')}_primary.csv"))
    pd.DataFrame(Sx, index=keys, columns=ids).to_csv(os.path.join(PRIV, f"A4_{pair.replace(' ', '_')}_second.csv"))
    units = [("all cells", None)] + [(f, fam_cols[f]) for f in fams]
    nb = 2000
    boot_idx = {g: [rng4.integers(0, m.sum(), m.sum()) for _ in range(nb)] for g, m in (("physical", ph), ("general", ~ph))}
    for u, cols in units:
        if cols is None: hh, ss = Hx, Sx
        else: hh, ss = Hx[:, cols].any(1), Sx[:, cols].any(1)
        res = {}
        for g, m in (("physical", ph), ("general", ~ph)):
            hg, sg = hh[m], ss[m]
            r = {"pair": pair, "unit": "all cells" if cols is None else S.fam_name[u], "group": g, "sources": int(m.sum()),
                 "cells": int(hg.size)}
            r.update(stats_pair(hg.ravel(), sg.ravel()))
            # bootstrap over sources of log ratio
            lr = []
            for bi in boot_idx[g]:
                hb, sb = hg[bi], sg[bi]
                lr.append(np.log(hb.mean() / sb.mean()) if hb.mean() > 0 and sb.mean() > 0 else np.nan)
            res[g] = np.array(lr); r["ratio_lo"] = np.exp(np.nanpercentile(lr, 2.5)); r["ratio_hi"] = np.exp(np.nanpercentile(lr, 97.5))
            a4rows.append(r)
        # tests
        dlt = res["physical"] - res["general"]; ok = ~np.isnan(dlt)
        rp, rg = a4rows[-2], a4rows[-1]
        tests = {"ratio_of_ratios": rp["ratio_primary_to_second"] / rg["ratio_primary_to_second"] if rg["ratio_primary_to_second"] and rp["ratio_primary_to_second"] == rp["ratio_primary_to_second"] else np.nan,
                 "ratio_of_ratios_lo": np.exp(np.percentile(dlt[ok], 2.5)) if ok.sum() > 100 else np.nan,
                 "ratio_of_ratios_hi": np.exp(np.percentile(dlt[ok], 97.5)) if ok.sum() > 100 else np.nan,
                 "bootstrap_p": min(1, 2 * min((dlt[ok] <= 0).mean(), (dlt[ok] >= 0).mean())) if ok.sum() > 100 else np.nan}
        # Fisher: direction of discordance (primary-only vs second-only) by group; and any disagreement by group
        tests["p_direction_fisher"] = stats.fisher_exact([[rp["primary_only"], rp["second_only"]], [rg["primary_only"], rg["second_only"]]])[1] \
            if (rp["primary_only"] + rp["second_only"]) and (rg["primary_only"] + rg["second_only"]) else np.nan
        dp, dg = rp["primary_only"] + rp["second_only"], rg["primary_only"] + rg["second_only"]
        tests["p_disagreement_fisher"] = stats.fisher_exact([[dp, rp["cells"] - dp], [dg, rg["cells"] - dg]])[1]
        for r in (rp, rg): r.update(tests)
        # unadjusted physical-vs-general OR within the sample under each coder
        if cols is not None:
            o = {"pair": pair, "family": S.fam_name[u], "n_physical": int(ph.sum()), "n_general": int((~ph).sum())}
            for cn, v in (("primary (Haiku)", hh), ("second", ss)):
                ka, kb, na, nb_ = v[ph].sum(), v[~ph].sum(), ph.sum(), (~ph).sum()
                lor = np.log((ka + .5) / (na - ka + .5)) - np.log((kb + .5) / (nb_ - kb + .5))
                se = np.sqrt(1 / (ka + .5) + 1 / (na - ka + .5) + 1 / (kb + .5) + 1 / (nb_ - kb + .5))
                o[f"{cn}: physical"] = ka / na; o[f"{cn}: general"] = kb / nb_
                o[f"{cn}: OR"] = np.exp(lor); o[f"{cn}: OR lo"] = np.exp(lor - 1.96 * se); o[f"{cn}: OR hi"] = np.exp(lor + 1.96 * se)
            orrows.append(o)
A4 = pd.DataFrame(a4rows); A4.round(4).to_csv(os.path.join(OUT, "A4_coder_agreement_by_group.csv"), index=False)
A4o = pd.DataFrame(orrows); A4o.round(4).to_csv(os.path.join(OUT, "A4_audit_sample_odds_ratios.csv"), index=False)
say("Primary coder: Haiku (the codes in the analysis matrix). Second coder: Sonnet (460 double-coded sources) or Opus (100). "
    "Only main-corpus sources (the analysis set `main`) are kept; physical = physical AI central or relevant in the first-pass reading. "
    "Family presence = any principle of the family coded present. Ratio = primary prevalence / second-coder prevalence, with a "
    "95% percentile bootstrap interval over sources (2,000 resamples, seed 52). Ratio of ratios = physical ratio / general ratio "
    "(below 1: the primary coder under-codes physical-AI sources relative to the second coder more than general-AI sources); "
    "bootstrap p from the same resamples. Fisher direction p: whether the split of discordant sources between primary-only and "
    "second-only differs by group. Fisher disagreement p: whether the share of discordant sources (cells for all cells) differs by group.")
say()
for pair, g in A4.groupby("pair", sort=False):
    say(f"**{pair}**"); say()
    rows = []
    for u, gg in g.groupby("unit", sort=False):
        p, q = gg[gg.group == "physical"].iloc[0], gg[gg.group == "general"].iloc[0]
        rows.append({"Unit": u, "n phys / gen": f"{p.sources} / {q.sources}",
                     "Prev. phys primary / second": f"{pct(p.prev_primary)} / {pct(p.prev_second)}",
                     "Prev. gen primary / second": f"{pct(q.prev_primary)} / {pct(q.prev_second)}",
                     "Agree phys / gen": f"{pct(p.agreement)} / {pct(q.agreement)}",
                     "Kappa phys / gen": f"{p.kappa:.2f} / {q.kappa:.2f}",
                     "Pos. agree phys / gen": f"{p.positive_agreement:.2f} / {q.positive_agreement:.2f}",
                     "Ratio phys (95% CI)": f"{p.ratio_primary_to_second:.2f} ({p.ratio_lo:.2f} to {p.ratio_hi:.2f})" if p.ratio_primary_to_second == p.ratio_primary_to_second else "",
                     "Ratio gen (95% CI)": f"{q.ratio_primary_to_second:.2f} ({q.ratio_lo:.2f} to {q.ratio_hi:.2f})" if q.ratio_primary_to_second == q.ratio_primary_to_second else "",
                     "Ratio of ratios (95% CI)": f"{p.ratio_of_ratios:.2f} ({p.ratio_of_ratios_lo:.2f} to {p.ratio_of_ratios_hi:.2f})" if p.ratio_of_ratios == p.ratio_of_ratios and p.ratio_of_ratios_lo == p.ratio_of_ratios_lo else "",
                     "Bootstrap p": "" if p.bootstrap_p != p.bootstrap_p else f"{p.bootstrap_p:.3f}",
                     "Fisher direction p": "" if p.p_direction_fisher != p.p_direction_fisher else f"{p.p_direction_fisher:.3f}",
                     "Fisher disagreement p": "<0.001" if p.p_disagreement_fisher < .001 else f"{p.p_disagreement_fisher:.3f}"})
    table(pd.DataFrame(rows))
    say("Discordant counts (primary only / second only), physical then general: " + "; ".join(
        f"{u} {gg.iloc[0].primary_only}/{gg.iloc[0].second_only} and {gg.iloc[1].primary_only}/{gg.iloc[1].second_only}"
        for u, gg in g.groupby("unit", sort=False)) + ".")
    say()
say("Unadjusted physical-vs-general odds ratios within the audit samples, under each coder (Haldane correction):"); say()
for pair, g in A4o.groupby("pair", sort=False):
    say(f"**{pair}** (physical {g.n_physical.iloc[0]}, general {g.n_general.iloc[0]})"); say()
    table(pd.DataFrame({"Family": g.family, "Haiku: phys / gen": [f"{pct(a)} / {pct(b)}" for a, b in zip(g["primary (Haiku): physical"], g["primary (Haiku): general"])],
                        "Haiku OR (95% CI)": [fo(*x) for x in zip(g["primary (Haiku): OR"], g["primary (Haiku): OR lo"], g["primary (Haiku): OR hi"])],
                        "Second: phys / gen": [f"{pct(a)} / {pct(b)}" for a, b in zip(g["second: physical"], g["second: general"])],
                        "Second OR (95% CI)": [fo(*x) for x in zip(g["second: OR"], g["second: OR lo"], g["second: OR hi"])]}))
print("A4 done", flush=True)

# ================================================================== A5. how much differential error
say("## A5. Differential misclassification needed to remove a contrast"); say()


def misclassification_grid(p_phys, p_gen, sp_values=(0.90, 0.95, 0.99), s_gen_values=(0.6, 0.7, 0.8, 0.9), sp_phys=None):
    """For observed prevalences p_phys and p_gen, return one row per (sp, s_gen) with:
    pi_gen    true prevalence in general-AI sources implied by observed = s*pi + (1 - sp)*(1 - pi)
    s_phys    sensitivity in physical-AI sources that would make the true physical prevalence equal pi_gen
              (specificity sp_phys, default the same sp), i.e. the differential error that removes the contrast
    possible  False when pi_gen or s_phys is outside [0, 1] (or s + sp <= 1)
    or_corrected, pi_phys_nd  the odds ratio and physical prevalence after correction under non-differential error
              (the same s_gen and sp in both groups); NaN when an implied prevalence is outside (0, 1).
    The grid values can be replaced by estimates (for example from a criterion study)."""
    rows = []
    for sp in sp_values:
        spp = sp if sp_phys is None else sp_phys
        for s in s_gen_values:
            den = s + sp - 1
            pig = (p_gen + sp - 1) / den if den > 0 else np.nan
            s_ph = (p_phys - (1 - spp) * (1 - pig)) / pig if pig == pig and pig > 0 else np.nan
            ok = (pig == pig) and 0 <= pig <= 1 and (s_ph == s_ph) and 0 <= s_ph <= 1
            pip = (p_phys + sp - 1) / den if den > 0 else np.nan
            orc = (pip / (1 - pip)) / (pig / (1 - pig)) if (0 < pip < 1 and 0 < pig < 1) else np.nan
            rows.append({"sp": sp, "s_gen": s, "pi_gen": pig, "s_phys_needed": s_ph, "s_phys_over_s_gen": s_ph / s if s_ph == s_ph else np.nan,
                         "possible": ok, "pi_phys_nondiff": pip, "or_corrected_nondiff": orc})
    return pd.DataFrame(rows)


Fsig = A50[(A50.level == "family") & (A50.q_adj < .05)]
A5 = []
for _, r in Fsig.iterrows():
    g = misclassification_grid(r.share_physical, r.share_general)
    g.insert(0, "family", r["name"]); g.insert(1, "p_phys", r.share_physical); g.insert(2, "p_gen", r.share_general)
    g.insert(3, "or_observed_unadj", (r.share_physical / (1 - r.share_physical)) / (r.share_general / (1 - r.share_general)))
    g.insert(4, "or_adjusted", r.or_adj)
    A5.append(g)
A5 = pd.concat(A5, ignore_index=True); A5.round(4).to_csv(os.path.join(OUT, "A5_misclassification_grid.csv"), index=False)
say("Families with q < 0.05 in script 50's adjusted model. Observed prevalence among normative main sources. Model: observed = "
    "s * pi + (1 - sp) * (1 - pi), the same specificity in both groups. s_phys needed: the sensitivity in physical-AI sources at which "
    "the true physical prevalence would equal the true general prevalence (no contrast). 'impossible' marks combinations with an "
    "implied prevalence or sensitivity outside [0, 1]. Corrected OR: unadjusted odds ratio after correcting both groups with the "
    "same s and sp (non-differential error); blank where an implied prevalence is outside (0, 1).")
say()
for fam, g in A5.groupby("family", sort=False):
    r0 = g.iloc[0]
    say(f"**{fam}**: observed physical {pct(r0.p_phys)}, general {pct(r0.p_gen)}, unadjusted OR {r0.or_observed_unadj:.2f}, adjusted OR {r0.or_adjusted:.2f}."); say()
    piv = pd.DataFrame(index=[f"sp {v:.2f}" for v in sorted(g.sp.unique())])
    for s in sorted(g.s_gen.unique()):
        col = []
        for sp in sorted(g.sp.unique()):
            x = g[(g.sp == sp) & (g.s_gen == s)].iloc[0]
            txt = (f"s_phys {x.s_phys_needed:.2f}" if x.possible else "impossible") + (f"; OR corr. {x.or_corrected_nondiff:.2f}" if x.or_corrected_nondiff == x.or_corrected_nondiff else "; OR corr. n/a")
            col.append(txt)
        piv[f"s_gen {s:.1f}"] = col
    table(piv.reset_index().rename(columns={"index": ""}))
print("A5 done", flush=True)

# ================================================================== A6. demand lists against benchmarks
say("## A6. Demand lists against the benchmark audit"); say()
BC = pd.read_csv(os.path.join(STUDY, "benchmark_audit", "results", "principle_coverage_all_rules.csv")).set_index("principle")
rules = {"Sonnet": "benchmarks_sonnet", "both coders": "benchmarks_both_sonnet_and_haiku", "any coder": "benchmarks_any_coder"}
sh_ph = B.loc[phys_m, ids].mean().sort_values(ascending=False, kind="mergesort"); sh_gen = B.loc[gen_m, ids].mean().sort_values(ascending=False, kind="mergesort")
L6 = {"(i) physical-AI top 20": list(sh_ph.index[:20]), "(ii) general-AI top 20": list(sh_gen.index[:20]), "(iii) 28 physical-AI-specific": spec}
rows = []
for ln, lst in L6.items():
    b = BC.loc[lst]
    r = {"list": ln, "principles": len(lst)}
    for rn, c in rules.items(): r[f"zero benchmarks, {rn}"] = int((b[c] == 0).sum())
    for ts in ("STRICT", "BROAD"):
        t = b[b[ts].astype(bool)]; r[f"testable {ts.lower()}"] = len(t)
        for rn, c in rules.items():
            r[f"testable {ts.lower()}: zero, {rn}"] = int((t[c] == 0).sum()); r[f"testable {ts.lower()}: at most 2, {rn}"] = int((t[c] <= 2).sum())
    for rn, c in rules.items(): r[f"share of benchmark codes, {rn}"] = b[c].sum() / BC[c].sum()
    rows.append(r)
A6 = pd.DataFrame(rows); A6.round(4).to_csv(os.path.join(OUT, "A6_lists_vs_benchmarks.csv"), index=False)
say("Benchmarks: 202 embodied-AI benchmarks from `benchmark_audit/results/principle_coverage_all_rules.csv`; rules: Sonnet's codes, "
    "both Sonnet and Haiku, any coder. Lists (i) and (ii) are ranked by share of normative main sources in each group (as in A1), "
    "which differs from the governance-document shares in the benchmark file. Share of benchmark codes = the list's benchmark-principle "
    "codes over all benchmark-principle codes under the rule.")
say()
T6 = A6.set_index("list").T.reset_index().rename(columns={"index": "quantity"})
table(T6, {c: (lambda v: f"{v:.1%}" if isinstance(v, float) and v < 1.000001 and v != int(v) else str(int(v)) if isinstance(v, (int, float, np.integer, np.floating)) and v == v else str(v)) for c in T6.columns[1:]})
det = BC.loc[L6["(i) physical-AI top 20"]].assign(rank=range(1, 21), share_physical=sh_ph[:20].values, share_general=sh_gen.reindex(L6["(i) physical-AI top 20"]).values)
det = det.reset_index()[["rank", "principle", "name", "family", "scope", "STRICT", "BROAD", "share_physical", "share_general", "benchmarks_sonnet", "benchmarks_both_sonnet_and_haiku", "benchmarks_any_coder"]]
det["name"] = det.principle.map(S.name) if "principle" in det else det.name; det.to_csv(os.path.join(OUT, "A6_physical_top20_benchmarks.csv"), index=False)
say("List (i), the 20 principles most prevalent in physical-AI normative sources:"); say()
table(det.assign(family=det.family.map(S.fam_name)).rename(columns={"STRICT": "testable strict", "BROAD": "testable broad", "share_physical": "physical",
                                                                   "share_general": "general", "benchmarks_sonnet": "Sonnet", "benchmarks_both_sonnet_and_haiku": "both",
                                                                   "benchmarks_any_coder": "any"}), {"physical": pct, "general": pct})
for ln in ("(ii) general-AI top 20",):
    dd2 = BC.loc[L6[ln]].reset_index()
    say(f"List {ln}: " + "; ".join(f"{S.name[r['principle']]} ({r.benchmarks_sonnet}/{r.benchmarks_both_sonnet_and_haiku}/{r.benchmarks_any_coder})" for _, r in dd2.iterrows())
        + " (benchmarks: Sonnet/both/any).")
    say()
dd3 = BC.loc[spec].reset_index()
say("List (iii): " + "; ".join(f"{S.name[r['principle']]} ({r.benchmarks_sonnet}/{r.benchmarks_both_sonnet_and_haiku}/{r.benchmarks_any_coder})" for _, r in dd3.iterrows()) + " (Sonnet/both/any).")
say()
open(os.path.join(OUT, "generated_tables.md"), "w").write("\n".join(MD) + "\n")
print("done", flush=True)
