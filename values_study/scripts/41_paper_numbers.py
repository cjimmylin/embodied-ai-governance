#!/usr/bin/env python3
"""Compute the numbers that the report text refers to by [[KEY]] and write them to paper/numbers.json.

    python3 41_paper_numbers.py [--tables DIR] [--work DIR]

Every figure is recomputed from the tables, the readings and the analysis results, so the text cannot drift from
the data. Run after 11_build_matrix.py and run_analyses.sh (it reads results/closed/voice_adds/). Only aggregates
are written.
"""
import argparse, glob, json, os
import numpy as np, pandas as pd
from scipy import stats
from analysis_common import load, STUDY, RESULTS

BLOCK = {"establishment": "EST", "government": "GOV", "regulator": "REG", "intergovernmental": "IGO", "standards body": "STD",
         "industry": "IND", "academia": "ACA", "think tank": "TT", "civil society (main corpus)": "CIVMAIN", "labor": "LABOR",
         "faith": "FAITH", "Indigenous organisations": "INDIG", "Global South civil society": "GSCIV",
         "Global South regional bodies": "GSREG", "advocacy: humanitarian and peace": "HUMAN",
         "advocacy: patients and health professions": "HEALTH", "advocacy: disability": "DISAB",
         "advocacy: professional and practitioner bodies": "PROF", "advocacy: consumers": "CONS",
         "advocacy: road and public-space safety": "ROAD", "advocacy: children": "CHILD", "advocacy: older persons": "OLDER",
         "all thin voices": "THIN"}


def pct(x, small=True):
    x = 100 * float(x)
    if x == 0: return "0%"
    if small and x < 0.95: return f"{x:.1f}%"
    if small and x < 9.95: return f"{x:.1f}%"
    return f"{x:.0f}%"


def n(x): return f"{int(x):,}"


def kappa(x, y):
    x, y = np.asarray(x, bool), np.asarray(y, bool); po = (x == y).mean(); pe = x.mean() * y.mean() + (1 - x.mean()) * (1 - y.mean())
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def readings(d, ids):
    R = {}
    for f in glob.glob(os.path.join(d, "*.json")):
        j = json.load(open(f)); c = j["annotation"].get("codes") or {}
        R[j["key"]] = np.array([int(c.get(i, 0)) for i in ids], dtype=int)
    return R


def lor(B):
    k = B.sum(0); m = len(B); return np.log((k + .5) / (m - k + .5))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tables", default="/home/user/work/tables"); ap.add_argument("--work", default="/home/user/work")
    a = ap.parse_args()
    S = load(a.tables, "closed"); D = S.docs; B = S.B; s = S.sets; N = {}
    main_, plus = s["main"], s["plus"]
    N.update(N_MAIN=n(main_.sum()), N_PHYSICAL=n(s["physical"].sum()), N_GENERAL=n(s["general"].sum()), N_NORMATIVE=n(s["normative"].sum()),
             N_PLUS=n(plus.sum()), N_PLUS_NORMATIVE=n(s["plus_normative"].sum()), SHARE_NORMATIVE=pct(s["normative"].sum() / main_.sum()),
             SHARE_PHYSICAL=pct(s["physical"].sum() / main_.sum()))
    added = plus & ~main_
    N.update(N_SUPP_ADDED=n(added.sum()), N_SUPP_PHYSICAL=n((added & D.physical).sum()))
    for v, k in (("labor", "LABOR"), ("faith", "FAITH"), ("indigenous", "INDIG"), ("civil society", "CIVIL"), ("professional body", "PROF")):
        N[f"N_PLUS_{k}"] = n((plus & (D.voice == v)).sum())
    m = D[main_]
    N["SHARE_DATED"] = pct(m.year.notna().mean()); N["N_DATED"] = n(m.year.notna().sum())
    N["SHARE_US_UK_EU"] = pct(m.iso2.isin(["US", "GB", "EU"]).mean())
    N["SHARE_TRUNCATED"] = pct(m.excerpt_is_truncated.astype(str).str.lower().eq("true").mean())
    N["SHARE_NON_ENGLISH"] = pct((m.language != "en").mean()); N["N_LANGUAGES"] = n(m.language.nunique())
    N["N_COUNTRIES"] = n(m.iso2[~m.iso2.isin(["", "EU", "INT"])].nunique()); N["N_ORGS"] = n(m.host.nunique())
    N["MEAN_PRINCIPLES"] = f"{B[s['normative']].sum(axis=1).mean():.1f}"; N["MEDIAN_PRINCIPLES"] = f"{B[s['normative']].sum(axis=1).median():.0f}"
    N["SHARE_EMPHASISED"] = pct((S.M[main_] == 2).values.sum() / max((S.M[main_] > 0).values.sum(), 1))
    # second pass coverage and quotes
    pm = pd.read_csv(os.path.join(a.tables, "pass2_meta.csv")); q = pd.read_csv(os.path.join(a.tables, "pass2_quotes.csv"))
    is_supp = pm.key.map(lambda k: D.set.get(k) == "supplement")
    N.update(N_PASS2_MAIN=n((~is_supp).sum()), N_PASS2_SUPP=n(is_supp.sum() + int(((D.also_in_set == "supplement") & D.index.isin(pm.key)).sum())),
             N_PASS2_NOTCODABLE=n(pm.not_codable.astype(str).str.lower().eq("true").sum()), N_PASS2_QUOTES=n(len(q)),
             PASS2_QUOTE_RATE=f"{100 * q.quote_ok.astype(str).str.lower().eq('true').mean():.1f}%")
    # run-to-run consistency
    A1, A2 = readings(os.path.join(a.work, "pass2/haiku"), S.ids), readings(os.path.join(a.work, "pass2/haiku_retest"), S.ids)
    keys = sorted(set(A1) & set(A2))
    if keys:
        X = np.array([A1[k] for k in keys]) > 0; Y = np.array([A2[k] for k in keys]) > 0
        per = [kappa(X[:, j], Y[:, j]) for j in range(X.shape[1]) if X[:, j].sum() + Y[:, j].sum() >= 10]
        N.update(N_RETEST=n(len(keys)), RETEST_AGREE=f"{100 * (X == Y).mean():.1f}%", RETEST_KAPPA=f"{kappa(X.ravel(), Y.ravel()):.2f}",
                 RETEST_MEDIAN_KAPPA=f"{np.nanmedian(per):.2f}")
    # does a change of coder change the physical-general contrast?
    H = dict(A1); H.update(readings(os.path.join(a.work, "pass2/haiku_supp"), S.ids))
    So = readings(os.path.join(a.work, "pass2/sonnet"), S.ids); So.update(readings(os.path.join(a.work, "pass2/sonnet_supp"), S.ids))
    keys = [k for k in sorted(set(H) & set(So)) if k in D.index]
    if keys:
        phys = D.physical.reindex(keys).values.astype(bool)
        Xh = np.array([H[k] for k in keys]) > 0; Xs = np.array([So[k] for k in keys]) > 0
        dh = lor(Xh[phys]) - lor(Xh[~phys]); ds = lor(Xs[phys]) - lor(Xs[~phys])
        ok = (Xh.sum(0) + Xs.sum(0)) >= 10
        N.update(N_CODER_SWAP=n(len(keys)), CODER_SWAP_R=f"{np.corrcoef(dh[ok], ds[ok])[0, 1]:.2f}",
                 CODER_SWAP_SIGN=pct((np.sign(dh[ok]) == np.sign(ds[ok])).mean()),
                 MEAN_CODES_SMALL=f"{Xh.sum(1).mean():.1f}", MEAN_CODES_MID=f"{Xs.sum(1).mean():.1f}")
    # quotes not found: effect on open-layer prevalence
    P = pd.read_csv(os.path.join(a.tables, "principles.csv"), usecols=["pid", "key", "quote_ok"])
    As = pd.read_json(os.path.join(a.work, "assign/assign_v1.jsonl"), lines=True).drop_duplicates("pid").set_index("pid")
    P["code"] = P.pid.map(As.code); P = P[P.key.isin(D.index[s["main"] | (D.set != "supplement")]) & P.code.isin(S.ids)]
    P = P[P.key.isin(D.index[(D.set != "supplement") & D.usable & ~D.is_duplicate])]
    nmain = int(((D.set != "supplement") & D.usable & ~D.is_duplicate).sum())
    allp = P.groupby("code").key.nunique().reindex(S.ids).fillna(0) / nmain
    okp = P[P.quote_ok.astype(str).str.lower().eq("true")].groupby("code").key.nunique().reindex(S.ids).fillna(0) / nmain
    N.update(QUOTE_ROBUST_RHO=f"{stats.spearmanr(allp, okp)[0]:.3f}", QUOTE_ROBUST_MAX=f"{100 * (allp - okp).abs().max():.1f}")
    # validation kit
    vk = os.path.join(a.work, "validation/kit_meta.json")
    if os.path.exists(vk):
        v = json.load(open(vk)); N.update(N_VAL_CELLS=n(v["cells"]), N_VAL_SOURCES=n(v["sources"]))
    # voice blocks
    bp = os.path.join(RESULTS, "closed", "voice_adds", "block_principles.csv")
    if os.path.exists(bp):
        R = pd.read_csv(bp); info = pd.read_csv(os.path.join(RESULTS, "closed", "voice_adds", "blocks.csv")).set_index("block")
        for b, code in BLOCK.items():
            if b in info.index: N[f"N_{code}"] = n(info.normative_sources[b])
            for r in R[R.block == b].itertuples():
                N[f"K_{code}_{r.principle}"] = f"{r.k} of {r.n}"; N[f"P_{code}_{r.principle}"] = pct(r.share)
        for r in R[R.block == "labor"].itertuples(): N[f"P_EST_{r.principle}"] = pct(r.est_share)
    json.dump(N, open(os.path.join(STUDY, "paper", "numbers.json"), "w"), indent=0, sort_keys=True)
    print(len(N), "numbers;", {k: N[k] for k in sorted(N) if not k.startswith(("K_", "P_"))})


if __name__ == "__main__":
    main()
