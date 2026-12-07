"""Analyses added for the conference paper: what an alignment target built from this corpus would contain.

A. Adjusted contrast between physical-AI and general-AI sources. One logistic regression per family and per principle
   among normative main sources: expressed (0/1) on physical (0/1) plus issuer voice, world region, period, document
   form, language and text length, with standard errors clustered by issuing organisation.
B. Coverage of what each group of sources expresses by a short list of principles: the k most common principles of the
   pooled corpus, of general-AI sources, and the principles nearest the eleven of Jobin et al. (2019).
C. Pooled against voice-balanced ranking: how the list of most common principles changes when every voice weighs the
   same.

    python3 50_target_analyses.py /path/to/tables

Only aggregates are written (values_study/results/closed/50_target_analyses/).
"""
import os, sys, warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from analysis_common import load, bh, RESULTS, VOICE_ORDER

warnings.filterwarnings("ignore")
S = load(sys.argv[1], layer="closed")
OUT = os.path.join(RESULTS, "closed", "50_target_analyses"); os.makedirs(OUT, exist_ok=True)
D, B, ids = S.docs, S.B, S.ids
fams = sorted(S.fam_name)
norm, plusn = S.sets["normative"], S.sets["plus_normative"]
lines = ["# Analyses for the conference paper: adjusted contrasts and what a short list of principles covers", ""]


def say(s=""): lines.append(s)


# ---------------------------------------------------------------- A. adjusted physical-versus-general contrast
d = D.loc[norm].copy()
big = ["government", "academia", "intergovernmental", "regulator", "industry"]
d["voice_c"] = d.voice.where(d.voice.isin(big), "other voices")
d["region_c"] = d.wb_region.replace("", "unknown")
d["period_c"] = d.period.replace("", "undated")
vc = d.document_form.value_counts()
d["form_c"] = d.document_form.where(d.document_form.map(vc) >= 100, "other forms")
d["english"] = (d.language.astype(str).str.lower().str[:2] == "en").astype(int)
d["loglen"] = np.log10(d.text_words.fillna(d.text_words.median()).clip(lower=10))
X = pd.get_dummies(d[["voice_c", "region_c", "period_c", "form_c"]], drop_first=True).astype(float)
X["english"] = d.english; X["loglen"] = d.loglen; X["physical"] = d.physical.astype(float)
X = sm.add_constant(X)
groups = pd.factorize(d.host)[0]
Y = B.loc[d.index]
FY = pd.DataFrame({f: Y[[i for i in ids if S.family[i] == f]].max(axis=1) for f in fams})


def fit(y):
    """Unadjusted and adjusted log odds ratio of physical, clustered by organisation."""
    out = {}
    for tag, cols in (("unadj", ["const", "physical"]), ("adj", list(X.columns))):
        try:
            r = sm.GLM(y, X[cols], family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": groups}, maxiter=200)
            b, se = r.params["physical"], r.bse["physical"]
            if not np.isfinite(b) or not np.isfinite(se) or se > 5: raise ValueError
            out.update({f"lor_{tag}": b, f"se_{tag}": se, f"p_{tag}": r.pvalues["physical"]})
        except Exception:
            out.update({f"lor_{tag}": np.nan, f"se_{tag}": np.nan, f"p_{tag}": np.nan})
    return out


# A principle is modeled only if at least MIN_K sources express it. The adjusted model has about 33 parameters; with the
# earlier threshold of 30 sources, four rare principles had cluster-robust standard errors below half of the unadjusted
# ones (too few events for the model), which made them look significant. At 100 no such fit remains.
MIN_K = 100
rows = []
for f in fams:
    y = FY[f].astype(float); rows.append({"level": "family", "id": f, "name": S.fam_name[f], "k": int(y.sum()),
                                           "share_physical": y[d.physical].mean(), "share_general": y[~d.physical].mean(), **fit(y)})
for i in ids:
    y = Y[i].astype(float)
    base = {"level": "principle", "id": i, "name": S.name[i], "k": int(y.sum()), "share_physical": y[d.physical].mean(),
            "share_general": y[~d.physical].mean()}
    rows.append({**base, **(fit(y) if y.sum() >= MIN_K else {})})
A = pd.DataFrame(rows)
for lvl in ("family", "principle"):
    m = A.level == lvl
    for tag in ("unadj", "adj"): A.loc[m, f"q_{tag}"] = bh(A.loc[m, f"p_{tag}"].values)
for tag in ("unadj", "adj"):
    A[f"or_{tag}"] = np.exp(A[f"lor_{tag}"]); A[f"or_{tag}_lo"] = np.exp(A[f"lor_{tag}"] - 1.96 * A[f"se_{tag}"])
    A[f"or_{tag}_hi"] = np.exp(A[f"lor_{tag}"] + 1.96 * A[f"se_{tag}"])
A.round(4).to_csv(os.path.join(OUT, "adjusted_physical_contrast.csv"), index=False)

say("## A. Physical-AI against general-AI sources, with and without adjustment"); say()
say(f"Sample: {len(d):,} normative main sources ({int(d.physical.sum()):,} physical AI, {int((~d.physical).sum()):,} general AI) from "
    f"{d.host.nunique():,} issuing organisations. Logistic regression of each family and principle on physical AI. The adjusted "
    f"model adds issuer voice ({d.voice_c.nunique()} levels), world region ({d.region_c.nunique()} levels including unknown), period "
    f"({d.period_c.nunique()} levels including undated), document form ({d.form_c.nunique()} levels), English against other languages, "
    f"and the logarithm of text length. Standard errors are clustered by issuing organisation. q is the Benjamini-Hochberg adjusted "
    f"p-value within families or within principles. Principles expressed by fewer than {MIN_K} sources are not modeled: the adjusted model has about 33 parameters, and with "
    f"a lower threshold (30) four rare principles had adjusted standard errors less than half the unadjusted ones, a sign of too few "
    f"events for the model.")
say()
F = A[A.level == "family"]
say("| Family | Physical | General | Odds ratio, unadjusted (95% CI) | q unadjusted | Odds ratio, adjusted (95% CI) | q adjusted |"); say("|---|---|---|---|---|---|---|")
for _, r in F.iterrows():
    say(f"| {r['name']} | {r.share_physical:.1%} | {r.share_general:.1%} | {r.or_unadj:.2f} ({r.or_unadj_lo:.2f} to {r.or_unadj_hi:.2f}) | {r.q_unadj:.2g} | "
        f"{r.or_adj:.2f} ({r.or_adj_lo:.2f} to {r.or_adj_hi:.2f}) | {r.q_adj:.2g} |")
say()
same = (np.sign(F.lor_unadj) == np.sign(F.lor_adj))
sig_u, sig_a = F.q_unadj < .05, F.q_adj < .05
say(f"- Families: {int(sig_u.sum())} of {len(F)} differ before adjustment (q < 0.05) and {int(sig_a.sum())} after; "
    f"{int((sig_u & sig_a & same).sum())} differ both before and after in the same direction; "
    f"{int((~same).sum())} change direction ({'; '.join(F.loc[~same, 'name']) or 'none'}). "
    f"Families that differ before adjustment and not after: {'; '.join(F.loc[sig_u & ~sig_a, 'name']) or 'none'}. "
    f"Families that differ only after adjustment: {'; '.join(F.loc[~sig_u & sig_a, 'name']) or 'none'}.")
Pm = A[(A.level == "principle") & A.lor_adj.notna() & A.lor_unadj.notna()]
same = (np.sign(Pm.lor_unadj) == np.sign(Pm.lor_adj)); sig_u, sig_a = Pm.q_unadj < .05, Pm.q_adj < .05
say(f"- Principles: {len(Pm)} of {len(ids)} modeled. {int(sig_u.sum())} differ before adjustment (q < 0.05), {int(sig_a.sum())} after, "
    f"{int((sig_u & sig_a & same).sum())} both before and after in the same direction. {int((~same).sum())} change direction, of which "
    f"{int((~same & sig_u & sig_a).sum())} differ significantly in both models. Pearson correlation of adjusted with unadjusted log odds "
    f"ratios {stats.pearsonr(Pm.lor_unadj, Pm.lor_adj)[0]:.3f} (Spearman {stats.spearmanr(Pm.lor_unadj, Pm.lor_adj)[0]:.3f}). "
    f"Median absolute log odds ratio {Pm.lor_unadj.abs().median():.2f} unadjusted, {Pm.lor_adj.abs().median():.2f} adjusted.")
say()

# ---------------------------------------------------------------- B. coverage by a short list
Bn = B.loc[norm, ids]
share_all = Bn.mean().sort_values(ascending=False)
share_gen = B.loc[norm & ~D.physical, ids].mean().sort_values(ascending=False)
share_phy = B.loc[norm & D.physical, ids].mean().sort_values(ascending=False)
jobin = {p["id"]: p.get("jobin", "none") for p in S.cb["principles"]}
scope = S.scope
lists = {f"pooled top {k}": list(share_all.index[:k]) for k in (10, 20, 30)}
lists.update({f"general-AI top {k}": list(share_gen.index[:k]) for k in (10, 20, 30)})
lists["nearest a Jobin et al. principle"] = [i for i in ids if jobin[i] != "none"]
lists["not specific to physical AI (codebook scope general or both)"] = [i for i in ids if scope[i] != "physical_ai_specific"]


def mass(mask, lst):
    b = B.loc[mask, ids]; tot = b.values.sum()
    return b[lst].values.sum() / tot if tot else np.nan


def src_any_outside(mask, lst):
    b = B.loc[mask, [i for i in ids if i not in lst]]
    return (b.sum(axis=1) > 0).mean() if len(b) else np.nan


groups_main = {"all normative main sources": norm, "physical-AI sources": norm & D.physical, "general-AI sources": norm & ~D.physical}
voices = [v for v in VOICE_ORDER if (plusn & (D.voice == v)).sum() >= 15]
groups_voice = {v: plusn & (D.voice == v) for v in voices}
rows = []
for gname, mask in {**groups_main, **groups_voice}.items():
    r = {"group": gname, "set": "main" if gname in groups_main else "plus", "sources": int(mask.sum()),
         "expressions": int(B.loc[mask, ids].values.sum())}
    for lname, lst in lists.items(): r[lname] = mass(mask, lst)
    r["sources with a principle outside pooled top 20"] = src_any_outside(mask, lists["pooled top 20"])
    own = B.loc[mask, ids].mean().sort_values(ascending=False)
    r["own top 10 inside pooled top 20"] = len(set(own.index[:10]) & set(lists["pooled top 20"]))
    r["rank correlation with pooled profile"] = stats.spearmanr(own.reindex(ids), share_all.reindex(ids))[0]
    rows.append(r)
C = pd.DataFrame(rows); C.round(4).to_csv(os.path.join(OUT, "coverage_by_list.csv"), index=False)

say("## B. How much of what each group expresses a short list of principles covers"); say()
say("An expression is one principle coded present or emphasised in one source. Coverage of a group by a list is the share of the "
    "group's expressions that fall on principles in the list. The pooled lists hold the k most common principles among all normative "
    "main sources; the general-AI lists hold the k most common among general-AI sources only. Voices are taken from the main corpus "
    "plus the purposive supplement (voices with at least 15 normative sources); labor, faith and Indigenous sources come almost "
    "entirely from the supplement, which was collected to make them visible, so their rows describe those documents and not a sample.")
say()
say(f"The lists: {len(lists['nearest a Jobin et al. principle'])} of {len(ids)} principles have a nearest principle among the eleven of "
    f"Jobin et al. (2019) and {len(ids) - len(lists['nearest a Jobin et al. principle'])} have none; "
    f"{len(lists['not specific to physical AI (codebook scope general or both)'])} are not specific to physical AI and "
    f"{sum(scope[i] == 'physical_ai_specific' for i in ids)} are.")
say()
cols = ["pooled top 10", "pooled top 20", "pooled top 30", "general-AI top 20", "nearest a Jobin et al. principle",
        "not specific to physical AI (codebook scope general or both)"]
say("| Group | Sources | Expressions | " + " | ".join(c[0].upper() + c[1:] for c in cols) + " | Own top 10 inside pooled top 20 | Rank correlation with pooled profile |")
say("|---|---|---|" + "---|" * (len(cols) + 2))
for _, r in C.iterrows():
    say(f"| {r['group'][0].upper() + r['group'][1:]} | {r.sources:,} | {r.expressions:,} | " + " | ".join(f"{r[c]:.1%}" for c in cols) +
        f" | {int(r['own top 10 inside pooled top 20'])} of 10 | {r['rank correlation with pooled profile']:.2f} |")
say()
say("Pooled top 20, in order: " + "; ".join(f"{S.name[i]} ({share_all[i]:.1%})" for i in lists["pooled top 20"]) + ".")
say()
say("General-AI top 20, in order: " + "; ".join(f"{S.name[i]} ({share_gen[i]:.1%})" for i in lists["general-AI top 20"]) + ".")
say()
say("Physical-AI top 20, in order: " + "; ".join(f"{S.name[i]} ({share_phy[i]:.1%})" for i in share_phy.index[:20]) + ".")
say()
gp = set(share_phy.index[:20]); gg = set(lists["general-AI top 20"])
say(f"The physical-AI top 20 and the general-AI top 20 share {len(gp & gg)} principles. In the physical-AI top 20 only: "
    + "; ".join(S.name[i] for i in share_phy.index[:20] if i not in gg) + ". In the general-AI top 20 only: "
    + "; ".join(S.name[i] for i in lists["general-AI top 20"] if i not in gp) + ".")
say()
ph = norm & D.physical
no_j = [i for i in ids if jobin[i] == "none"]
top_noj = B.loc[ph, no_j].mean().sort_values(ascending=False)[:10]
say(f"Principles with no nearest Jobin et al. principle that physical-AI sources express most often: "
    + "; ".join(f"{S.name[i]} ({v:.1%})" for i, v in top_noj.items()) + ".")
say()
spec = [i for i in ids if scope[i] == "physical_ai_specific"]
say(f"Share of physical-AI normative sources expressing at least one principle specific to physical AI: "
    f"{(B.loc[ph, spec].sum(axis=1) > 0).mean():.1%}; at least one principle with no nearest Jobin et al. principle: "
    f"{(B.loc[ph, no_j].sum(axis=1) > 0).mean():.1%}. Among general-AI normative sources: "
    f"{(B.loc[norm & ~D.physical, spec].sum(axis=1) > 0).mean():.1%} and {(B.loc[norm & ~D.physical, no_j].sum(axis=1) > 0).mean():.1%}.")
say()

# ---------------------------------------------------------------- C. pooled against voice-balanced ranking
prof = pd.DataFrame({v: B.loc[m, ids].mean() for v, m in groups_voice.items()})
pooled_plus = B.loc[plusn, ids].mean().sort_values(ascending=False)
balanced = prof.mean(axis=1).sort_values(ascending=False)
rk_p = pooled_plus.rank(ascending=False); rk_b = balanced.rank(ascending=False)
T = pd.DataFrame({"principle": ids, "name": [S.name[i] for i in ids], "family": [S.family[i] for i in ids],
                  "pooled_share": pooled_plus.reindex(ids).values, "balanced_share": balanced.reindex(ids).values,
                  "pooled_rank": rk_p.reindex(ids).values, "balanced_rank": rk_b.reindex(ids).values})
T["rank_gain_when_balanced"] = T.pooled_rank - T.balanced_rank
T.round(4).to_csv(os.path.join(OUT, "pooled_vs_voice_balanced.csv"), index=False)
say("## C. Pooled ranking against a ranking in which every voice weighs the same"); say()
say(f"Set: main corpus plus supplement, normative sources ({int(plusn.sum()):,}). Pooled share: share of all these sources. Voice-balanced "
    f"share: the unweighted mean over {len(voices)} voices of the share within each voice ({', '.join(f'{v} {int(groups_voice[v].sum())}' for v in voices)}). "
    f"Government and academia together are {((D.voice.isin(['government', 'academia'])) & plusn).sum() / plusn.sum():.0%} of the pooled set and "
    f"{2 / len(voices):.0%} of the voice-balanced one.")
say()
for k in (10, 20, 30):
    a, b = set(pooled_plus.index[:k]), set(balanced.index[:k])
    say(f"- Top {k}: the two rankings share {len(a & b)} principles. Enter when voices are balanced: "
        + ("; ".join(f"{S.name[i]} (pooled rank {int(rk_p[i])})" for i in balanced.index[:k] if i not in a) or "none")
        + ". Leave: " + ("; ".join(f"{S.name[i]} (balanced rank {int(rk_b[i])})" for i in pooled_plus.index[:k] if i not in b) or "none") + ".")
say(f"- Spearman correlation of the two rankings over {len(ids)} principles: {stats.spearmanr(T.pooled_share, T.balanced_share)[0]:.2f}.")
g = T.sort_values("rank_gain_when_balanced", ascending=False)
say("- Largest gains in rank when voices are balanced: " + "; ".join(
    f"{r['name']} ({int(r.pooled_rank)} to {int(r.balanced_rank)})" for _, r in g.head(10).iterrows()) + ".")
say("- Largest losses: " + "; ".join(f"{r['name']} ({int(r.pooled_rank)} to {int(r.balanced_rank)})" for _, r in g.tail(10)[::-1].iterrows()) + ".")
fam_p = T.groupby("family").pooled_share.sum() / T.pooled_share.sum(); fam_b = T.groupby("family").balanced_share.sum() / T.balanced_share.sum()
say("- Share of all expressions by family, pooled then voice-balanced: " + "; ".join(
    f"{S.fam_name[f]} {fam_p[f]:.1%} / {fam_b[f]:.1%}" for f in fams) + ".")
say()
say("## Caveats"); say()
say("- Adjustment uses labels assigned by the reading model (voice, document form, physical AI) and cannot remove what they miss.")
say("- The voice-balanced ranking gives the same weight to voices represented by 19 documents as to voices represented by thousands; it "
    "is a sensitivity analysis of the aggregation rule, not an estimate of what any population wants.")
say("- Coverage counts expressions, so sources that express many principles weigh more.")
open(os.path.join(OUT, "50_target_analyses_summary.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
