"""Second set of follow-up analyses (G8 to G13).

    OPENBLAS_NUM_THREADS=2 python3 55_followup_analyses_2.py /path/to/tables [--work /home/user/work]

Runs on existing data only (no model calls, no network). Only aggregates are written, to values_study/results/followup2/
(CSV rounded to 6 decimals, and the log 55_followup_log.txt). No per-source rows, titles or addresses are written.

Shared definitions are those of 50_target_analyses.py, 51_sensitivity_analyses.py, 53_followup_analyses.py and
analysis_common.py: normative main sources (5,279: main corpus, readable, about AI, not a near-duplicate, at least one
principle in the closed layer); physical = first-pass physical-AI relevance 'central' or 'relevant'; a principle is
'stated' when coded present or emphasized (B = 1); a family is stated when any of its principles is. 'Adjusted' = the
script-50 logistic model (voice 6 levels, World Bank region, period, document form with fewer than 100 sources pooled,
English, log10 text length; standard errors clustered by issuing organization). The script first asserts that it
reproduces script 50's 16 family odds ratios, and script 53's emphasized-only peace-and-force odds ratio (10.89).

ANALYTIC CHOICES (fixed before the results)
G8  Demand among binding sources.
    - The 29 behaviorally testable principles are the rows of benchmark_audit/results/central_coverage.csv (the STRICT
      set, majority class B); the 14 untested or barely tested ones are the 'of_14_in_set' list of the STRICT row of
      testability_sensitivity.csv.
    - Bases (all normative physical-AI sources): all (2,018); legal_force == 'binding'; legal_force == 'voluntary';
      document_form == 'law_or_regulation'. Same bases for general-AI sources, for comparison. Share = sources stating
      the principle / sources in the base, with a Wilson 95% interval.
    - Ranks among the 29: 1 = most stated; ties get the lowest rank ('min').
    - Benchmark counts joined from central_coverage.csv: measuring, any coder (level1or2_any); measuring, both coders
      (level1or2_both); central, any coder (central_any).
    - Spearman correlations between bases and between binding demand and benchmark counts; 95% percentile intervals from
      10,000 bootstrap resamples of the 29 principles (with replacement; seed 55; draws in which either vector is constant
      are dropped and counted). The interval reflects which principles are in the set, not sampling of sources or
      benchmarks.
    - Reliability of legal_force: not among the covariates of sensitivity A3 (A3_covariate_agreement.csv lists issuer
      type, voice, document form and region). The mid-sized model's first-pass readings contain the field, so agreement
      and Cohen's kappa (binding against not binding) are computed here on the double-read sources (Haiku main-run
      reading wins where a source was read in both runs, as in script 53 G6).
    - The same shares for all 128 principles go into one appendix CSV.
G9  Sector adjustment.
    - Sector indicators: one 0/1 column per value of `sectors` (first-pass reading, pipe-separated, several allowed) that
      occurs in at least 100 normative main sources; added to the script-50 design. Sources with no sector have all
      indicators 0.
    - Reported for the seven families of script 53 G2 (F06, F07, F01, F05, F11, F02, F10): adjusted OR without and with
      the sector indicators.
    - Strata: sources whose only sector is cross_sector; and each sector with at least 100 normative main sources in
      each group (a source with several sectors enters several strata). Within strata: script-50 model without sector
      indicators. q = Benjamini-Hochberg within family across the strata.
G10 Criterion check by topic of the reference guideline.
    - Documents: the 96 usable reference guidelines (keys of the private cells table, work/criterion/analysis/cells.csv).
      Closed pass = Haiku, code >= 1, majority crosswalk mapping (the 'haiku' column; the primary variant of c05).
    - Topic rule, applied to the lower-cased document title (document_name in criterion_check/data/documents.csv):
      TOPIC_RX below. Titles are printed to the console only, never to the outputs.
    - Sensitivity, specificity and false-positive rate (1 - specificity), pooled over the 17 categories (micro), and for
      the fairness category (Justice/Equity/Fairness/Non-discrimination) and the privacy category (Privacy). Intervals:
      percentile 95% from 4,000 bootstrap resamples of documents within each topic group (seed 5510), as c05 resamples
      documents; Wilson intervals over cells are given as well (they ignore clustering in documents). Difference in
      false-positive rate (topic minus other) with the same bootstrap.
G11 Per-statement unit (open layer).
    - Statements: work/tables/principles.csv (first-pass statements, up to 12 per source) joined to the assignments
      in work/assign/assign_v1.jsonl (the file 11_build_matrix.py used; last record per statement id). A statement counts
      as assigned when its first code is one of the 128 principles; its family is the family of the first code
      (second codes are ignored at the statement level).
    - Sources: open-layer normative main sources (main corpus, at least one assigned statement).
    - Statement-level: share of assigned statements in each family, by group; difference and odds ratio of a physical
      statement versus a general statement falling in the family; 95% percentile intervals from 1,000 bootstrap
      resamples of issuing organizations (seed 5511).
    - Source-level, open layer: the script-50 model on (a) the open-layer normative main sources, covariates rebuilt the
      same way, and (b) the same 5,279 sources as script 50 with open-layer codes.
G12 Codebook edits in the review step.
    - Added principles: final principles with an empty draft_id (codebook_unified.json). Changed principles: final
      principles whose name, definition, includes, excludes, scope, kind or family differ from the draft
      (work/codebook_v1/codebook_unified_draft.json) after every principle id in the text is replaced by a placeholder,
      so renumbering alone does not count as a change. Definition rewritten = the definition differs.
    - Family contrasts recomputed (script-50 model) with (a) the added principles removed, (b) the added principles and
      those with rewritten definitions removed, (c) every added or changed principle removed.
G13 Peace-and-force family under emphasized codes.
    - Counts of sources emphasizing (code 2) and stating (code >= 1) the family by group, for: all sources; without
      weapons and defence sources (physical_ai_types contains autonomous_weapon, or sectors contains defence; removed
      from both groups); with and without the physical-AI-specific principles; with adjusted ORs. Also the count of
      sources emphasizing each principle of the family by group.
"""
import argparse, glob, json, os, re, sys, warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from analysis_common import load, bh, wilson, RESULTS, STUDY

warnings.filterwarnings("ignore")
ap = argparse.ArgumentParser()
ap.add_argument("tables"); ap.add_argument("--work", default="/home/user/work")
args = ap.parse_args()
S = load(args.tables, layer="closed")
OUT = os.path.join(RESULTS, "followup2"); os.makedirs(OUT, exist_ok=True)
BENCH = os.path.join(STUDY, "benchmark_audit", "results")
CRIT = os.path.join(STUDY, "criterion_check")
D, B, M, ids = S.docs, S.B, S.M, S.ids
fams = sorted(S.fam_name)
spec = [i for i in ids if S.scope[i] == "physical_ai_specific"]
norm = S.sets["normative"]
phys_m, gen_m = norm & D.physical, norm & ~D.physical
KEY7 = ["F06", "F07", "F01", "F05", "F11", "F02", "F10"]
LOG = []
TOPIC_RX = r"robot|autonomous|automated driving|self-driving|driverless|vehicle|drone|unmanned|weapon"


def say(s=""):
    LOG.append(s); print(s, flush=True)


def save(df, name):
    df.round(6).to_csv(os.path.join(OUT, name), index=False)


pct = lambda v: "" if v != v else f"{100 * v:.1f}%"
qf = lambda v: "" if v != v else ("<0.0001" if v < 1e-4 else f"{v:.2g}")

# ------------------------------------------------------------------ the model of script 50 (as in script 53)
big = ["government", "academia", "intergovernmental", "regulator", "industry"]
CATS = ["voice_c", "region_c", "period_c", "form_c"]


def prep(mask):
    dd = D.loc[mask].copy()
    dd["voice_c"] = dd.voice.where(dd.voice.isin(big), "other voices")
    dd["region_c"] = dd.wb_region.replace("", "unknown")
    dd["period_c"] = dd.period.replace("", "undated")
    vc = dd.document_form.value_counts()
    dd["form_c"] = dd.document_form.where(dd.document_form.map(vc) >= 100, "other forms")
    dd["english"] = (dd.language.astype(str).str.lower().str[:2] == "en").astype(int)
    dd["loglen"] = np.log10(dd.text_words.fillna(dd.text_words.median()).clip(lower=10))
    return dd


def design(dd, drop=(), extra=None):
    X = pd.get_dummies(dd[[c for c in CATS if c not in drop]], drop_first=True).astype(float)
    X["english"] = dd.english
    if "loglen" not in drop: X["loglen"] = dd.loglen
    if extra is not None:
        for c in extra.columns: X[c] = extra.loc[dd.index, c].astype(float)
    X["physical"] = dd.physical.astype(float)
    return sm.add_constant(X)


d = prep(norm)
X0 = design(d)
Y = B.loc[d.index]; YE = (M.loc[d.index] == 2).astype("int8")


def fam_ind(Ym, f, drop=()):
    cols = [i for i in ids if S.family[i] == f and i not in drop]
    return Ym[cols].max(axis=1).astype(float)


FY = pd.DataFrame({f: fam_ind(Y, f) for f in fams})


def fit(y, X, grp, cols=None):
    Xs = X[cols or list(X.columns)]
    keep = [c for c in Xs.columns if c in ("const", "physical") or Xs[c].nunique() > 1]
    try:
        r = sm.GLM(np.asarray(y, float), Xs[keep].values, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": grp}, maxiter=200)
        j = keep.index("physical"); b, se = r.params[j], r.bse[j]
        if not np.isfinite(b) or not np.isfinite(se) or se > 5: raise ValueError
        return b, se, r.pvalues[j]
    except Exception:
        return np.nan, np.nan, np.nan


def contrast(y, idx, X, dd=None, unadj=True):
    dd = d if dd is None else dd
    grp = pd.factorize(dd.loc[idx, "host"])[0]; Xs = X.loc[idx]; yy = y.loc[idx]; ph = dd.loc[idx, "physical"].values
    out = {"n_physical": int(ph.sum()), "n_general": int((~ph).sum()), "k_physical": int(yy[ph].sum()), "k_general": int(yy[~ph].sum()),
           "share_physical": yy[ph].mean(), "share_general": yy[~ph].mean()}
    for tag, cols in ((("unadj", ["const", "physical"]),) if unadj else ()) + (("adj", None),):
        b, se, p = fit(yy, Xs, grp, cols)
        out.update({f"or_{tag}": np.exp(b), f"lo_{tag}": np.exp(b - 1.96 * se), f"hi_{tag}": np.exp(b + 1.96 * se), f"p_{tag}": p})
    return out


fo = lambda r, t="adj": "not estimable" if r[f"or_{t}"] != r[f"or_{t}"] else f"{r[f'or_{t}']:.2f} ({r[f'lo_{t}']:.2f} to {r[f'hi_{t}']:.2f})"

A50 = pd.read_csv(os.path.join(RESULTS, "closed", "50_target_analyses", "adjusted_physical_contrast.csv"))
base = {f: contrast(FY[f], d.index, X0) for f in fams}
chk = A50[A50.level == "family"].set_index("id").or_adj.reindex(fams).values
assert np.allclose(chk, [base[f]["or_adj"] for f in fams], atol=1e-3), "family models do not reproduce script 50"
say(f"Check passed: the 16 family models reproduce script 50 (n = {len(d):,}; physical {int(d.physical.sum()):,}, general "
    f"{int((~d.physical).sum()):,}; {d.host.nunique():,} organizations).")
say()

# ================================================================== G8. demand among binding sources
say("## G8. Demand among binding sources for the behaviorally testable principles"); say()
CC = pd.read_csv(os.path.join(BENCH, "central_coverage.csv")).set_index("principle")
T29 = list(CC.index)
TS = pd.read_csv(os.path.join(BENCH, "testability_sensitivity.csv"))
U14 = TS.loc[TS.set.str.startswith("STRICT"), "of_14_in_set"].iloc[0].split(";")
assert len(T29) == 29 and len(U14) == 14 and set(U14) <= set(T29)
lf, form = D.legal_force, D.document_form
BASES = {"all": lambda m: m, "binding": lambda m: m & (lf == "binding"), "voluntary": lambda m: m & (lf == "voluntary"),
         "law_or_regulation": lambda m: m & (form == "law_or_regulation")}


def shares(pids, grp_mask, prefix):
    out = pd.DataFrame(index=pids)
    for bn, fn in BASES.items():
        m = fn(grp_mask); n = int(m.sum()); k = B.loc[m, pids].sum().values
        p, lo, hi = wilson(k, n)
        out[f"{prefix}_{bn}_n"] = n; out[f"{prefix}_{bn}_k"] = k; out[f"{prefix}_{bn}_share"] = p
        out[f"{prefix}_{bn}_lo"] = lo; out[f"{prefix}_{bn}_hi"] = hi
    return out


G8 = shares(T29, phys_m, "phys").join(shares(T29, gen_m, "gen"))
for bn in BASES:
    G8[f"phys_{bn}_rank"] = G8[f"phys_{bn}_share"].rank(ascending=False, method="min").astype(int)
G8["bench_measuring_any"] = CC.level1or2_any; G8["bench_measuring_both"] = CC.level1or2_both; G8["bench_central_any"] = CC.central_any
G8["untested_14"] = G8.index.isin(U14)
G8.insert(0, "name", [S.name[i] for i in G8.index]); G8.insert(1, "family", [S.fam_name[S.family[i]] for i in G8.index])
G8.insert(2, "scope", [S.scope[i] for i in G8.index])
G8 = G8.reset_index().rename(columns={"index": "principle"})
save(G8, "G8_testable_demand_by_base.csv")
nb = {bn: int(BASES[bn](phys_m).sum()) for bn in BASES}; ng = {bn: int(BASES[bn](gen_m).sum()) for bn in BASES}
assert nb["all"] == 2018 and nb["binding"] == 348
say(f"Bases, physical-AI normative main sources: all {nb['all']:,}; binding {nb['binding']}; voluntary {nb['voluntary']}; "
    f"law_or_regulation form {nb['law_or_regulation']}. General-AI: all {ng['all']:,}; binding {ng['binding']}; voluntary "
    f"{ng['voluntary']}; law_or_regulation form {ng['law_or_regulation']}.")
xt = pd.crosstab(D.loc[phys_m, "legal_force"], D.loc[phys_m, "document_form"] == "law_or_regulation")
say("Physical-AI sources, legal_force by law_or_regulation form (False/True): " + "; ".join(f"{i} {int(r.get(False, 0))}/{int(r.get(True, 0))}" for i, r in xt.iterrows()))
say()
rng = np.random.default_rng(55); NB = 10000
BI = rng.integers(0, 29, size=(NB, 29))


def sp_boot(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    r0 = stats.spearmanr(x, y).statistic; vals = []
    for b in BI:
        xb, yb = x[b], y[b]
        if np.ptp(xb) == 0 or np.ptp(yb) == 0: continue
        vals.append(stats.spearmanr(xb, yb).statistic)
    vals = np.array(vals)
    return r0, np.percentile(vals, 2.5), np.percentile(vals, 97.5), len(vals)


cor = []
pairs = [("phys_all_share", "phys_binding_share"), ("phys_all_share", "phys_voluntary_share"), ("phys_all_share", "phys_law_or_regulation_share"),
         ("phys_binding_share", "phys_voluntary_share"), ("phys_binding_share", "phys_law_or_regulation_share"),
         ("phys_binding_share", "gen_binding_share"), ("phys_all_share", "gen_all_share")]
for dem in ("phys_binding_share", "phys_law_or_regulation_share", "phys_all_share", "phys_voluntary_share", "gen_binding_share"):
    for bc in ("bench_measuring_any", "bench_measuring_both", "bench_central_any"):
        pairs.append((dem, bc))
for a, b_ in pairs:
    r, lo, hi, nv = sp_boot(G8[a], G8[b_])
    cor.append({"x": a, "y": b_, "principles": 29, "spearman": r, "lo": lo, "hi": hi, "valid_draws": nv})
COR = pd.DataFrame(cor); save(COR, "G8_spearman.csv")
say("Spearman correlations across the 29 testable principles (95% interval: 10,000 bootstrap resamples of principles, seed 55):"); say()
for _, r in COR.iterrows():
    say(f"- {r.x} vs {r.y}: {r.spearman:.3f} ({r.lo:.3f} to {r.hi:.3f}; {r.valid_draws} valid draws)")
say()
top = G8.sort_values(["phys_binding_share", "phys_all_share"], ascending=False).head(10)
T10 = top[["principle", "name", "family", "scope", "phys_binding_k", "phys_binding_n", "phys_binding_share", "phys_binding_lo", "phys_binding_hi",
           "phys_binding_rank", "phys_all_share", "phys_all_rank", "gen_binding_share", "bench_measuring_any", "bench_measuring_both", "bench_central_any", "untested_14"]]
save(T10, "G8_top10_binding.csv")
say("Ten testable principles most stated in binding physical-AI sources:"); say()
for _, r in T10.iterrows():
    say(f"- {r['name']} ({r.principle}): binding {r.phys_binding_k}/{r.phys_binding_n} = {pct(r.phys_binding_share)} ({pct(r.phys_binding_lo)} to "
        f"{pct(r.phys_binding_hi)}), rank {r.phys_binding_rank}; all physical {pct(r.phys_all_share)} (rank {r.phys_all_rank}); general binding "
        f"{pct(r.gen_binding_share)}; benchmarks measuring any {r.bench_measuring_any}, both {r.bench_measuring_both}, central any {r.bench_central_any}"
        f"{'; among the 14 untested' if r.untested_14 else ''}")
say()
for _, r in G8.sort_values("phys_binding_rank").iterrows():
    say(f"- {r.principle} {r['name']}: all {pct(r.phys_all_share)} (r{r.phys_all_rank}); binding {pct(r.phys_binding_share)} (r{r.phys_binding_rank}); "
        f"voluntary {pct(r.phys_voluntary_share)} (r{r.phys_voluntary_rank}); law form {pct(r.phys_law_or_regulation_share)} (r{r.phys_law_or_regulation_rank}); "
        f"general binding {pct(r.gen_binding_share)}; benchmarks any/both/central {r.bench_measuring_any}/{r.bench_measuring_both}/{r.bench_central_any}")
say()
# demand mass carried by the untested principles
for bn in BASES:
    tot = G8[f"phys_{bn}_k"].sum(); un = G8.loc[G8.untested_14, f"phys_{bn}_k"].sum()
    say(f"Share of testable-principle statements (source-principle pairs) in base '{bn}' that fall on the 14 untested principles: {pct(un / tot)} ({un}/{tot}).")
say()
# appendix: all 128 principles
ALL = shares(ids, phys_m, "phys").join(shares(ids, gen_m, "gen"))
for bn in BASES:
    ALL[f"phys_{bn}_rank128"] = ALL[f"phys_{bn}_share"].rank(ascending=False, method="min").astype(int)
ALL.insert(0, "name", [S.name[i] for i in ALL.index]); ALL.insert(1, "family", [S.family[i] for i in ALL.index]); ALL.insert(2, "scope", [S.scope[i] for i in ALL.index])
ALL["testable_29"] = ALL.index.isin(T29); ALL["untested_14"] = ALL.index.isin(U14)
ALL["bench_measuring_any"] = CC.level1or2_any.reindex(ALL.index); ALL["bench_measuring_both"] = CC.level1or2_both.reindex(ALL.index)
ALL["bench_central_any"] = CC.central_any.reindex(ALL.index)
save(ALL.reset_index().rename(columns={"index": "principle"}), "G8_all128_demand_by_base.csv")
r_all = stats.spearmanr(ALL.phys_all_share, ALL.phys_binding_share).statistic
say(f"All 128 principles: Spearman, all physical vs binding physical shares {r_all:.3f}. Written to G8_all128_demand_by_base.csv.")
say()
# reliability of legal_force
A3 = pd.read_csv(os.path.join(RESULTS, "sensitivity", "A3_covariate_agreement.csv"))
in_a3 = A3.field.str.contains("legal", case=False).any()
p1 = {}
for nm in ("haiku", "sonnet"):
    R = {}
    for dd_ in (f"pass1/{nm}_supp", f"pass1/{nm}"):
        for fpath in glob.glob(os.path.join(args.work, dd_, "*.json")):
            j = json.load(open(fpath)); R[j["key"]] = j["annotation"].get("legal_force", "")
    p1[nm] = R
both = sorted(set(p1["haiku"]) & set(p1["sonnet"]))
mism = sum(p1["haiku"][k] != D.legal_force.get(k, None) for k in both if k in D.index)


def kappa(x, y):
    x, y = np.asarray(x, bool), np.asarray(y, bool); po = (x == y).mean(); pe = x.mean() * y.mean() + (1 - x.mean()) * (1 - y.mean())
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def kappa_multi(x, y):
    x, y = np.asarray(x), np.asarray(y); po = (x == y).mean(); cats = set(x) | set(y)
    pe = sum((x == c).mean() * (y == c).mean() for c in cats)
    return (po - pe) / (1 - pe)


main = S.sets["main"]
lfr = []
for sub, keep in (("all double-read sources", lambda k: True), ("main corpus", lambda k: k in main.index and main[k]),
                  ("normative main sources", lambda k: k in norm.index and norm[k]),
                  ("normative main, physical AI", lambda k: k in norm.index and norm[k] and D.physical[k]),
                  ("normative main, general AI", lambda k: k in norm.index and norm[k] and not D.physical[k])):
    ks = [k for k in both if keep(k)]
    h4 = np.array([p1["haiku"][k] for k in ks]); s4 = np.array([p1["sonnet"][k] for k in ks])
    h, s = h4 == "binding", s4 == "binding"
    lfr.append({"subset": sub, "sources": len(ks), "agreement_4level": (h4 == s4).mean(), "kappa_4level": kappa_multi(h4, s4),
                "agreement_binding": (h == s).mean(), "kappa_binding": kappa(h, s),
                "haiku_bind_sonnet_bind": int((h & s).sum()), "haiku_bind_sonnet_not": int((h & ~s).sum()),
                "haiku_not_sonnet_bind": int((~h & s).sum()), "haiku_not_sonnet_not": int((~h & ~s).sum()),
                "sonnet_confirms_haiku_binding": (h & s).sum() / max(h.sum(), 1)})
LFR = pd.DataFrame(lfr); save(LFR, "G8_legal_force_agreement.csv")
ksn = [k for k in both if k in norm.index and norm[k]]
lv = ["binding", "voluntary", "draft_or_proposed", "not_applicable"]
ct = pd.crosstab(pd.Series([p1["haiku"][k] for k in ksn], name="haiku"), pd.Series([p1["sonnet"][k] for k in ksn], name="sonnet"))
ct = ct.reindex(index=lv, columns=lv, fill_value=0)
ct.reset_index().to_csv(os.path.join(OUT, "G8_legal_force_crosstab_normative.csv"), index=False)
say(f"Reliability of legal_force. In sensitivity A3: {'yes' if in_a3 else 'no'} (A3 covers {', '.join(A3.field)}). The mid-sized model's "
    f"first-pass readings contain legal_force, so agreement is computed here on {len(both)} double-read sources (label in the analysis "
    f"tables differs from Haiku's main-run reading in {mism} of them).")
for _, r in LFR.iterrows():
    say(f"- {r.subset} ({r.sources}): 4-level agreement {pct(r.agreement_4level)}, kappa {r.kappa_4level:.2f}; binding vs not: agreement "
        f"{pct(r.agreement_binding)}, kappa {r.kappa_binding:.2f}; Haiku binding & Sonnet binding {r.haiku_bind_sonnet_bind}, Haiku binding & "
        f"Sonnet not {r.haiku_bind_sonnet_not}, Haiku not & Sonnet binding {r.haiku_not_sonnet_bind}, both not {r.haiku_not_sonnet_not}")
say("Four-level crosstab, normative main (rows Haiku, columns Sonnet): " + "; ".join(f"{i}: " + ", ".join(str(int(v)) for v in row.values) for i, row in ct.iterrows()))
say()
print("G8 done", flush=True)

# ================================================================== G9. sector adjustment
say("## G9. Sector adjustment"); say()
sec_lists = D.loc[norm, "sectors"].astype(str).str.split("|").map(lambda l: [x for x in l if x])
counts = pd.Series([x for l in sec_lists for x in l]).value_counts()
SECS = sorted(counts[counts >= 100].index)
SI = pd.DataFrame({f"sec_{s}": sec_lists.map(lambda l, s=s: int(s in l)) for s in SECS}, index=sec_lists.index)
sc = pd.DataFrame({"sector": SECS, "sources": [int(SI[f"sec_{s}"].sum()) for s in SECS],
                   "physical": [int(SI.loc[d.physical, f"sec_{s}"].sum()) for s in SECS],
                   "general": [int(SI.loc[~d.physical, f"sec_{s}"].sum()) for s in SECS]})
sc["share_physical"] = sc.physical / d.physical.sum(); sc["share_general"] = sc.general / (~d.physical).sum()
sc["physical_fraction_of_sector"] = sc.physical / sc.sources
save(sc, "G9_sector_counts.csv")
say(f"Sectors in at least 100 normative main sources ({len(SECS)}): " + "; ".join(
    f"{r.sector} {r.sources} (physical {r.physical}, general {r.general}; {pct(r.physical_fraction_of_sector)} physical)" for _, r in sc.iterrows()))
say(f"Sources with no sector: {int((sec_lists.map(len) == 0).sum())}. Values below 100: " + ", ".join(f"{k} {v}" for k, v in counts[counts < 100].items()) + ".")
say()
XS = design(d, extra=SI)
g9 = []
for f in KEY7:
    r0 = base[f]; r1 = contrast(FY[f], d.index, XS, unadj=False)
    g9.append({"family": f, "family_name": S.fam_name[f], "or_adj_script50": r0["or_adj"], "lo_script50": r0["lo_adj"], "hi_script50": r0["hi_adj"],
               "or_adj_with_sectors": r1["or_adj"], "lo_with_sectors": r1["lo_adj"], "hi_with_sectors": r1["hi_adj"], "p_with_sectors": r1["p_adj"]})
G9 = pd.DataFrame(g9); G9["q_with_sectors"] = bh(G9.p_with_sectors.values)
save(G9, "G9_sector_adjusted.csv")
say(f"Adjusted OR (physical vs general), script-50 model without and with {len(SECS)} sector indicators (q across the 7 families):"); say()
for _, r in G9.iterrows():
    say(f"- {r.family_name}: {r.or_adj_script50:.2f} ({r.lo_script50:.2f} to {r.hi_script50:.2f}) -> {r.or_adj_with_sectors:.2f} "
        f"({r.lo_with_sectors:.2f} to {r.hi_with_sectors:.2f}), q {qf(r.q_with_sectors)}")
say()
only_cs = sec_lists.map(lambda l: l == ["cross_sector"])
strata = [("cross_sector only", d.index[only_cs.reindex(d.index).values])]
for s in SECS:
    m = SI[f"sec_{s}"].reindex(d.index).astype(bool)
    if (m & d.physical).sum() >= 100 and (m & ~d.physical).sum() >= 100: strata.append((s, d.index[m.values]))
g9s = []
for f in KEY7:
    for lab, idx in strata:
        g9s.append({"stratum": lab, "family": f, "family_name": S.fam_name[f], **contrast(FY[f], idx, X0)})
G9s = pd.DataFrame(g9s)
for f in KEY7:
    m = G9s.family == f; G9s.loc[m, "q_adj"] = bh(G9s.loc[m, "p_adj"].values)
save(G9s, "G9_within_sector.csv")
say("Within strata (script-50 model, no sector indicators; q within family across strata). Strata: " + ", ".join(
    f"{lab} ({int(d.loc[idx, 'physical'].sum())}/{int((~d.loc[idx, 'physical']).sum())})" for lab, idx in strata) + ".")
say()
for f in KEY7:
    say(f"**{S.fam_name[f]}**")
    for _, r in G9s[G9s.family == f].iterrows():
        say(f"- {r.stratum}: shares {pct(r.share_physical)} / {pct(r.share_general)}; OR unadj {fo(r, 'unadj')}; OR adj {fo(r)}; q {qf(r.q_adj)}")
    say()
print("G9 done", flush=True)

# ================================================================== G10. criterion check by topic
say("## G10. Criterion check by topic of the reference guideline"); say()
cells = pd.read_csv(os.path.join(args.work, "criterion", "analysis", "cells.csv"))
docs = pd.read_csv(os.path.join(CRIT, "data", "documents.csv")).set_index("doc_id")
keys = sorted(cells.key.unique()); assert len(keys) == 96
topic = {k: bool(re.search(TOPIC_RX, str(docs.loc[k, "document_name"]).lower())) for k in keys}
print("G10 topic rule:", TOPIC_RX)
for k in keys:
    if topic[k]: print("   matched:", k, "|", docs.loc[k, "document_name"])
cells["topic"] = cells.key.map(topic)
h_, m_ = cells.human.astype(bool), cells.haiku.astype(bool)
tp, fn_, fp, tn = (h_ & m_).sum(), (h_ & ~m_).sum(), (~h_ & m_).sum(), (~h_ & ~m_).sum()
assert round(tp / (tp + fn_), 4) == 0.9327 and round(tn / (tn + fp), 4) == 0.5732, "cells do not reproduce the primary criterion result"
n_topic = sum(topic.values())
say(f"Topic rule on the lower-cased title: /{TOPIC_RX}/. Guidelines matched: {n_topic} of 96 (titles not written here). "
    f"Check passed: all 96 reproduce the primary sensitivity 0.9327 and specificity 0.5732.")
say()
CATSUB = {"all 17 categories": None, "fairness (Justice/Equity/Fairness/Non-discrimination)": "Justice/Equity/Fairness/Non-discrimination", "privacy": "Privacy"}


def arrays(sub, keys_):
    c = cells[cells.key.isin(keys_)] if sub is None else cells[cells.key.isin(keys_) & (cells.category == sub)]
    H = c.pivot(index="key", columns="category", values="human").reindex(keys_).values.astype(bool)
    Mm = c.pivot(index="key", columns="category", values="haiku").reindex(keys_).values.astype(bool)
    return H, Mm


def meas(H, Mm):
    tp, fn_, fp, tn = (H & Mm).sum(), (H & ~Mm).sum(), (~H & Mm).sum(), (~H & ~Mm).sum()
    return tp, fn_, fp, tn


g10, g10d = [], []
if n_topic >= 5:
    rng = np.random.default_rng(5510); NB10 = 4000
    kt = [k for k in keys if topic[k]]; ko = [k for k in keys if not topic[k]]
    for lab, sub in CATSUB.items():
        bs = {}
        for grp, kk in (("robots, vehicles, drones, weapons", kt), ("other", ko), ("all 96", keys)):
            H, Mm = arrays(sub, kk)
            tp, fn_, fp, tn = meas(H, Mm)
            se, sel, seh = wilson(tp, tp + fn_); spc, spl, sph = wilson(tn, tn + fp)
            draws = []
            for _ in range(NB10):
                i = rng.integers(0, len(kk), len(kk)); a = meas(H[i], Mm[i])
                draws.append((a[0] / (a[0] + a[1]) if a[0] + a[1] else np.nan, a[3] / (a[3] + a[2]) if a[3] + a[2] else np.nan))
            draws = np.array(draws); bs[grp] = draws
            g10.append({"categories": lab, "group": grp, "documents": len(kk), "cells": int(H.size), "human_pos": int(tp + fn_), "human_neg": int(fp + tn),
                        "tp": int(tp), "fn": int(fn_), "fp": int(fp), "tn": int(tn),
                        "sensitivity": tp / (tp + fn_) if tp + fn_ else np.nan, "sens_boot_lo": np.nanpercentile(draws[:, 0], 2.5), "sens_boot_hi": np.nanpercentile(draws[:, 0], 97.5),
                        "sens_wilson_lo": sel if tp + fn_ else np.nan, "sens_wilson_hi": seh if tp + fn_ else np.nan,
                        "specificity": tn / (tn + fp) if tn + fp else np.nan, "spec_boot_lo": np.nanpercentile(draws[:, 1], 2.5), "spec_boot_hi": np.nanpercentile(draws[:, 1], 97.5),
                        "spec_wilson_lo": spl if tn + fp else np.nan, "spec_wilson_hi": sph if tn + fp else np.nan,
                        "fpr": fp / (tn + fp) if tn + fp else np.nan, "fpr_boot_lo": 1 - np.nanpercentile(draws[:, 1], 97.5), "fpr_boot_hi": 1 - np.nanpercentile(draws[:, 1], 2.5),
                        "fpr_wilson_lo": 1 - sph if tn + fp else np.nan, "fpr_wilson_hi": 1 - spl if tn + fp else np.nan,
                        "boot_draws_spec_defined": int(np.isfinite(draws[:, 1]).sum())})
        rt = [r for r in g10 if r["categories"] == lab]
        f_t, f_o = rt[0]["fpr"], rt[1]["fpr"]
        dd_ = (1 - bs["robots, vehicles, drones, weapons"][:, 1]) - (1 - bs["other"][:, 1])
        s_t, s_o = rt[0]["sensitivity"], rt[1]["sensitivity"]
        ds = bs["robots, vehicles, drones, weapons"][:, 0] - bs["other"][:, 0]
        g10d.append({"categories": lab, "fpr_topic": f_t, "fpr_other": f_o, "fpr_diff_topic_minus_other": f_t - f_o,
                     "fpr_diff_lo": np.nanpercentile(dd_, 2.5), "fpr_diff_hi": np.nanpercentile(dd_, 97.5), "fpr_diff_valid_draws": int(np.isfinite(dd_).sum()),
                     "sens_diff_topic_minus_other": s_t - s_o, "sens_diff_lo": np.nanpercentile(ds, 2.5), "sens_diff_hi": np.nanpercentile(ds, 97.5),
                     "sens_diff_valid_draws": int(np.isfinite(ds).sum())})
    G10 = pd.DataFrame(g10); G10d = pd.DataFrame(g10d)
    save(G10, "G10_criterion_by_topic.csv"); save(G10d, "G10_criterion_fpr_difference.csv")
    say("Closed pass (Haiku, code >= 1, majority mapping) against the human reference coding. Intervals: bootstrap over documents within group "
        "(4,000 draws, seed 5510); Wilson over cells in the CSV.")
    say()
    for _, r in G10.iterrows():
        say(f"- {r.categories}, {r.group} ({r.documents} documents, {r.cells} cells; human positive {r.human_pos}, negative {r.human_neg}): "
            f"sensitivity {r.sensitivity:.3f} ({r.sens_boot_lo:.3f} to {r.sens_boot_hi:.3f}); specificity {r.specificity:.3f} ({r.spec_boot_lo:.3f} to "
            f"{r.spec_boot_hi:.3f}); FPR {r.fpr:.3f} ({r.fpr_boot_lo:.3f} to {r.fpr_boot_hi:.3f}); TP {r.tp} FN {r.fn} FP {r.fp} TN {r.tn}")
    say()
    for _, r in G10d.iterrows():
        say(f"- {r.categories}: FPR topic minus other {r.fpr_diff_topic_minus_other:+.3f} ({r.fpr_diff_lo:+.3f} to {r.fpr_diff_hi:+.3f}; {r.fpr_diff_valid_draws} valid draws); "
            f"sensitivity difference {r.sens_diff_topic_minus_other:+.3f} ({r.sens_diff_lo:+.3f} to {r.sens_diff_hi:+.3f}; {r.sens_diff_valid_draws} valid draws)")
    say()
else:
    say(f"Fewer than 5 guidelines matched ({n_topic}); no topic-specific estimates.")
    say()
print("G10 done", flush=True)

# ================================================================== G11. per-statement unit, open layer
say("## G11. Statement as the unit, open layer"); say()
So = load(args.tables, layer="open")
P = pd.read_csv(os.path.join(args.tables, "principles.csv"), usecols=["pid", "key"])
A = pd.DataFrame([json.loads(l) for l in open(os.path.join(args.work, "assign", "assign_v1.jsonl")) if l.strip()]).drop_duplicates("pid", keep="last")
P = P.merge(A[["pid", "code"]], on="pid", how="left")
onorm = So.sets["normative"]
P = P[P.key.isin(D.index[onorm])].copy()
P["assigned"] = P.code.isin(ids)
P["fam"] = P.code.map(S.family)
P["physical"] = P.key.map(D.physical).astype(bool)
P["org"] = P.key.map(D.host)
per_src = P.groupby("key").size()
say(f"Open-layer normative main sources: {int(onorm.sum()):,} (physical {int((onorm & D.physical).sum()):,}, general {int((onorm & ~D.physical).sum()):,}); "
    f"{int((onorm & norm).sum()):,} of them are among the 5,279 closed-layer normative sources. Statements of these sources: {len(P):,}; assigned to a "
    f"principle {int(P.assigned.sum()):,}; 'none' or unassigned {int((~P.assigned).sum()):,}. Statements per source: physical mean "
    f"{per_src[per_src.index.map(D.physical)].mean():.2f}, general {per_src[~per_src.index.map(D.physical).astype(bool)].mean():.2f}; max {per_src.max()}.")
say()
Pa = P[P.assigned]
orgs = pd.Index(sorted(Pa.org.unique())); org_i = pd.Series(np.arange(len(orgs)), index=orgs)
Pa = Pa.assign(oi=Pa.org.map(org_i).values)
# per-org counts for the bootstrap: statements by group and by group x family
cnt = {g: np.bincount(Pa.oi[Pa.physical == g], minlength=len(orgs)) for g in (True, False)}
fcnt = {(g, f): np.bincount(Pa.oi[(Pa.physical == g) & (Pa.fam == f)], minlength=len(orgs)) for g in (True, False) for f in KEY7}
rng = np.random.default_rng(5511); NB11 = 1000
W = np.stack([np.bincount(rng.integers(0, len(orgs), len(orgs)), minlength=len(orgs)) for _ in range(NB11)])
g11 = []
for f in KEY7:
    kp, np_ = fcnt[(True, f)].sum(), cnt[True].sum(); kg, ng_ = fcnt[(False, f)].sum(), cnt[False].sum()
    sp, sg = kp / np_, kg / ng_
    bp = (W @ fcnt[(True, f)]) / (W @ cnt[True]); bg = (W @ fcnt[(False, f)]) / (W @ cnt[False])
    lor = lambda a, b: np.log(a / (1 - a)) - np.log(b / (1 - b))
    g11.append({"family": f, "family_name": S.fam_name[f], "statements_physical": int(np_), "in_family_physical": int(kp), "share_physical": sp,
                "statements_general": int(ng_), "in_family_general": int(kg), "share_general": sg,
                "diff_pp": 100 * (sp - sg), "diff_lo": 100 * np.percentile(bp - bg, 2.5), "diff_hi": 100 * np.percentile(bp - bg, 97.5),
                "statement_or": np.exp(lor(sp, sg)), "statement_or_lo": np.exp(np.percentile(lor(bp, bg), 2.5)), "statement_or_hi": np.exp(np.percentile(lor(bp, bg), 97.5))})
G11 = pd.DataFrame(g11)
# source-level, open layer
do = prep(onorm); Xo = design(do); Yo = So.B.loc[do.index]
FYo = pd.DataFrame({f: fam_ind(Yo, f) for f in fams})
Yo5 = So.B.loc[d.index]; FYo5 = pd.DataFrame({f: fam_ind(Yo5, f) for f in fams})
for j, f in enumerate(KEY7):
    ro = contrast(FYo[f], do.index, Xo, dd=do); r5 = contrast(FYo5[f], d.index, X0)
    for tag, r in (("open_set", ro), ("closed_set", r5)):
        for c in ("n_physical", "n_general", "share_physical", "share_general", "or_unadj", "or_adj", "lo_adj", "hi_adj", "p_adj"):
            G11.loc[j, f"src_{tag}_{c}"] = r[c]
    G11.loc[j, "closed_layer_or_adj"] = base[f]["or_adj"]; G11.loc[j, "closed_layer_share_physical"] = base[f]["share_physical"]
    G11.loc[j, "closed_layer_share_general"] = base[f]["share_general"]
save(G11, "G11_open_layer_statement_and_source.csv")
say("Statement level: share of assigned statements whose first code lies in the family (95% interval: 1,000 bootstrap resamples of organizations, seed 5511). "
    "Source level, open layer: script-50 model on the open-layer normative main sources, and on the same 5,279 sources as script 50.")
say()
for _, r in G11.iterrows():
    say(f"- {r.family_name}: statements {pct(r.share_physical)} ({r.in_family_physical}/{r.statements_physical}) vs {pct(r.share_general)} "
        f"({r.in_family_general}/{r.statements_general}), diff {r.diff_pp:+.1f} points ({r.diff_lo:+.1f} to {r.diff_hi:+.1f}), statement OR {r.statement_or:.2f} "
        f"({r.statement_or_lo:.2f} to {r.statement_or_hi:.2f}); sources, open layer: shares {pct(r.src_open_set_share_physical)} / {pct(r.src_open_set_share_general)}, "
        f"OR adj {r.src_open_set_or_adj:.2f} ({r.src_open_set_lo_adj:.2f} to {r.src_open_set_hi_adj:.2f}); same 5,279 sources: OR adj {r.src_closed_set_or_adj:.2f} "
        f"({r.src_closed_set_lo_adj:.2f} to {r.src_closed_set_hi_adj:.2f}); closed layer (script 50) {r.closed_layer_or_adj:.2f}, shares {pct(r.closed_layer_share_physical)} / {pct(r.closed_layer_share_general)}")
say()
print("G11 done", flush=True)

# ================================================================== G12. codebook edits in the review step
say("## G12. Principles added or changed in the review step"); say()
draft = json.load(open(os.path.join(args.work, "codebook_v1", "codebook_unified_draft.json")))
DP = {p["id"]: p for p in draft["principles"]}
norm_txt = lambda s: re.sub(r"\b[PN]\d{2,3}\b", "ID", str(s or "")).strip()
FIELDS = ["name", "definition", "includes", "excludes", "scope", "kind", "family"]
rows = []
for p in S.cb["principles"]:
    if not p["draft_id"]:
        rows.append({"principle": p["id"], "status": "added", "fields_changed": "", "definition_rewritten": True}); continue
    q = DP[p["draft_id"]]
    ch = [f for f in FIELDS if norm_txt(p.get(f)) != norm_txt(q.get(f))]
    if ch: rows.append({"principle": p["id"], "status": "changed", "fields_changed": "|".join(ch), "definition_rewritten": "definition" in ch})
E = pd.DataFrame(rows)
E["name"] = E.principle.map(S.name); E["family"] = E.principle.map(S.family); E["scope"] = E.principle.map(S.scope)
E["testable_29"] = E.principle.isin(T29); E["untested_14"] = E.principle.isin(U14)
E["share_physical"] = [B.loc[phys_m, i].mean() for i in E.principle]; E["share_general"] = [B.loc[gen_m, i].mean() for i in E.principle]
save(E, "G12_review_edits.csv")
added = list(E.principle[E.status == "added"]); redef = list(E.principle[(E.status == "changed") & E.definition_rewritten]); changed = list(E.principle)
assert len(added) == 10 and len(redef) == 3, (len(added), len(redef))
say(f"Added ({len(added)}): " + "; ".join(f"{i} {S.name[i]} ({S.family[i]}, {S.scope[i]})" for i in added))
say(f"Changed ({len(E) - len(added)}), fields after id normalization: " + "; ".join(f"{r.principle} {r['name']} [{r.fields_changed}]" for _, r in E[E.status == 'changed'].iterrows()))
say(f"Of the 29 testable: {', '.join(f'{i} ({st})' for i, st in zip(E.principle[E.testable_29], E.status[E.testable_29])) or 'none'}. "
    f"Of the 14 untested: {', '.join(f'{i} ({st})' for i, st in zip(E.principle[E.untested_14], E.status[E.untested_14])) or 'none'}.")
say()
g12 = []
for f in KEY7:
    g12.append({"variant": "all principles (script 50)", "family": f, "family_name": S.fam_name[f], "principles_left": sum(S.family[i] == f for i in ids), **base[f]})
    for lab, drop in (("without the 10 added", added), ("without added and redefined", added + redef), ("without every added or changed principle", changed)):
        left = [i for i in ids if S.family[i] == f and i not in drop]
        g12.append({"variant": lab, "family": f, "family_name": S.fam_name[f], "principles_left": len(left), **contrast(fam_ind(Y, f, drop), d.index, X0)})
G12 = pd.DataFrame(g12)
for v in G12.variant.unique():
    m = G12.variant == v; G12.loc[m, "q_adj"] = bh(G12.loc[m, "p_adj"].values)
save(G12, "G12_family_contrasts_without_edits.csv")
for f in KEY7:
    say(f"**{S.fam_name[f]}**: " + "; ".join(f"{r.variant} ({r.principles_left} principles): shares {pct(r.share_physical)} / {pct(r.share_general)}, OR adj {fo(r)}"
                                          for _, r in G12[G12.family == f].iterrows()))
say()
print("G12 done", flush=True)

# ================================================================== G13. peace and force under emphasis
say("## G13. Peace and use of force: counts behind the emphasized-only odds ratio"); say()
f10 = [i for i in ids if S.family[i] == "F10"]; f10s = [i for i in f10 if i in spec]
wd = d.physical_ai_types.astype(str).str.split("|").map(lambda l: "autonomous_weapon" in l) | d.sectors.astype(str).str.split("|").map(lambda l: "defence" in l)
g13 = []
for slab, idx in (("all normative sources", d.index), ("without weapons and defence sources", d.index[~wd.values])):
    for plab, drop in (("all 12 principles", ()), ("without the physical-AI-specific principles", tuple(f10s))):
        for clab, Ym in (("emphasized (code 2)", YE), ("present or emphasized (code >= 1)", Y)):
            r = contrast(fam_ind(Ym, "F10", drop), idx, X0)
            g13.append({"sources": slab, "principles": plab, "code": clab, **r})
G13 = pd.DataFrame(g13)
ref = G13[(G13.sources == "all normative sources") & (G13.principles == "all 12 principles")].set_index("code").or_adj
assert round(ref["emphasized (code 2)"], 2) == 10.89 and round(ref["present or emphasized (code >= 1)"], 2) == 3.29, ref
save(G13, "G13_peace_force_counts.csv")
say(f"Weapons or defence sources (physical_ai_types autonomous_weapon, or sector defence): physical {int(wd[d.physical].sum())}, general {int(wd[~d.physical].sum())}. "
    f"Physical-AI-specific principles of the family: {len(f10s)} of {len(f10)} (non-specific: {', '.join(S.name[i] for i in f10 if i not in f10s)}).")
say()
for _, r in G13.iterrows():
    say(f"- {r.sources}; {r.principles}; {r.code}: physical {r.k_physical}/{r.n_physical} ({pct(r.share_physical)}), general {r.k_general}/{r.n_general} "
        f"({pct(r.share_general)}); OR unadj {fo(r, 'unadj')}; OR adj {fo(r)}")
say()
pr = []
for i in f10:
    for slab, msk in (("all", pd.Series(True, index=d.index)), ("without weapons and defence", ~wd)):
        pr.append({"principle": i, "name": S.name[i], "scope": S.scope[i], "sources": slab,
                   "emph_physical": int(YE.loc[msk & d.physical, i].sum()), "emph_general": int(YE.loc[msk & ~d.physical, i].sum()),
                   "present_physical": int(Y.loc[msk & d.physical, i].sum()), "present_general": int(Y.loc[msk & ~d.physical, i].sum())})
PR = pd.DataFrame(pr); save(PR, "G13_peace_force_by_principle.csv")
for _, r in PR[PR.sources == "all"].iterrows():
    say(f"- {r.principle} {r['name']} ({r.scope}): emphasized {r.emph_physical} / {r.emph_general}; stated {r.present_physical} / {r.present_general}")
say()
open(os.path.join(OUT, "55_followup_log.txt"), "w").write("\n".join(LOG) + "\n")
print("done", flush=True)
