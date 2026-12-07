#!/usr/bin/env python3
"""Criterion check, step 5: agreement between the closed pass (mapped to 17 categories) and the reference coding.

Usage: python3 -I c05_agreement.py <data_raw.parquet> <work_dir> <criterion_check_dir>

Reads the private corpus table (<work_dir>/corpus.csv), the closed-pass outputs (<work_dir>/pass2/{haiku,sonnet}),
the crosswalk (<criterion_check_dir>/data/crosswalk.csv) and the fixed parameters (scripts/plan_config.json).
Writes only aggregates to <criterion_check_dir>/results/ and the per-cell table to <work_dir>/analysis/ (private).
"""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "plan_config.json")))
CATS = ["Accountability/Liability", "Beneficence/Non-Maleficence", "Children & Adolescents Rights", "Dignity/Human Rights",
        "Diversity/Inclusion/Pluralism/Accessibility", "Freedom/Autonomy/Democratic Values/Technological Sovereignty",
        "Human Formation/Education", "Human-Centeredness/Alignment", "Intellectual Property",
        "Justice/Equity/Fairness/Non-discrimination", "Labor Rights", "Open source/Fair Competition/Cooperation", "Privacy",
        "Reliability/Safety/Security/Trustworthiness", "Sustainability", "Transparency/Explainability/Auditability", "Truthfulness"]
MEAS = ["n", "human_prev", "model_prev", "sensitivity", "specificity", "ppv", "npv", "raw_agreement", "kappa", "ac1",
        "prevalence_index", "bias_index"]

def counts(h, m, axis=0):
    h = h.astype(bool); m = m.astype(bool)
    a = (h & m).sum(axis); b = (h & ~m).sum(axis); c = (~h & m).sum(axis); d = (~h & ~m).sum(axis)
    return a.astype(float), b.astype(float), c.astype(float), d.astype(float)

def measures(a, b, c, d):
    with np.errstate(divide="ignore", invalid="ignore"):
        n = a + b + c + d
        ph = (a + b) / n; pm = (a + c) / n; po = (a + d) / n
        pe = ph * pm + (1 - ph) * (1 - pm)
        kappa = np.where(pe < 1, (po - pe) / (1 - pe), np.nan)
        pi = (ph + pm) / 2; pe1 = 2 * pi * (1 - pi)
        ac1 = np.where(pe1 < 1, (po - pe1) / (1 - pe1), np.nan)
        return {"n": n, "human_prev": ph, "model_prev": pm,
                "sensitivity": np.where(a + b > 0, a / (a + b), np.nan), "specificity": np.where(c + d > 0, d / (c + d), np.nan),
                "ppv": np.where(a + c > 0, a / (a + c), np.nan), "npv": np.where(b + d > 0, d / (b + d), np.nan),
                "raw_agreement": po, "kappa": kappa, "ac1": ac1, "prevalence_index": (a - d) / n, "bias_index": (c - b) / n}

def all_measures(H, M):
    """Per category, pooled micro, pooled macro."""
    per = measures(*counts(H, M, 0))
    micro = measures(*[np.array([x.sum()]) for x in counts(H, M, 0)])
    macro = {k: np.array([np.nanmean(v)]) if np.isfinite(v).any() else np.array([np.nan]) for k, v in per.items()}
    macro["n"] = np.array([H.shape[0]])
    micro["n"] = np.array([H.shape[0]])   # documents, not cells
    return per, micro, macro

def boot(H, M, B, seed, extra=None):
    rng = np.random.default_rng(seed); n = H.shape[0]
    per_s, mic_s, mac_s, ex_s = [], [], [], []
    for _ in range(B):
        i = rng.integers(0, n, n)
        p, mi, ma = all_measures(H[i], M[i])
        per_s.append(np.stack([p[k] for k in MEAS])); mic_s.append([mi[k][0] for k in MEAS]); mac_s.append([ma[k][0] for k in MEAS])
        if extra: ex_s.append(extra(H[i], M[i]))
    q = lambda S: (np.nanpercentile(S, 2.5, axis=0), np.nanpercentile(S, 97.5, axis=0))
    return q(np.array(per_s)), q(np.array(mic_s)), q(np.array(mac_s)), (q(np.array(ex_s)) if extra else None)

def spearman_prev(H, M):
    r = spearmanr(H.mean(0), M.mean(0)).statistic
    return np.array([r])

def jaccard(H, M):
    inter = (H & M).sum(1); uni = (H | M).sum(1)
    return np.where(uni > 0, inter / np.maximum(uni, 1), CFG["jaccard_both_empty"]), int((uni == 0).sum())

def load_codes(adir, keys, ids):
    X, nc, trunc = [], [], []
    for k in keys:
        j = json.load(open(os.path.join(adir, k + ".json")))
        c = j["annotation"].get("codes") or {}
        X.append([int(c.get(i, 0)) for i in ids]); nc.append(bool(j["annotation"].get("not_codable"))); trunc.append(bool(j["excerpt_is_truncated"]))
    return np.array(X), np.array(nc), np.array(trunc)

def mapping_matrix(XW, col, ids):
    W = np.zeros((len(ids), 17), bool)
    for r in XW.itertuples():
        v = getattr(r, col)
        if isinstance(v, str) and v.strip():
            for c in v.split("; "):
                W[ids.index(r.id), CATS.index(c.strip())] = True
    return W

def fmt_table(per, lo, hi, names):
    rows = []
    for j, nm in enumerate(names):
        r = {"category": nm}
        for k_i, k in enumerate(MEAS):
            v = per[k][j]
            r[k] = round(float(v), 4) if np.isfinite(v) else None
            if k not in ("n",):
                r[k + "_lo"] = round(float(lo[k_i][j]), 4) if np.isfinite(lo[k_i][j]) else None
                r[k + "_hi"] = round(float(hi[k_i][j]), 4) if np.isfinite(hi[k_i][j]) else None
        rows.append(r)
    return rows

def main():
    parquet, work, cc = sys.argv[1:4]
    res = os.path.join(cc, "results"); os.makedirs(res, exist_ok=True)
    adir = os.path.join(work, "analysis"); os.makedirs(adir, exist_ok=True)
    B, seed = CFG["bootstrap_resamples"], CFG["seed"]
    R = pd.read_parquet(parquet).reset_index(drop=True); R["doc_id"] = [f"C{i:03d}" for i in range(len(R))]
    Hall = np.array([[c in [x.strip() for x in str(s).split(",")] for c in CATS] for s in R.principles])
    C = pd.read_csv(os.path.join(work, "corpus.csv"))
    C = C[C.usable].copy()
    XW = pd.read_csv(os.path.join(cc, "data", "crosswalk.csv"))
    ids = list(XW.id)
    hk = [k for k in C.key if os.path.exists(os.path.join(work, "pass2", "haiku", k + ".json"))]
    Xh, nch, trh = load_codes(os.path.join(work, "pass2", "haiku"), hk, ids)
    keep = ~nch
    keys = [k for k, kp in zip(hk, keep) if kp]
    Xh, trh = Xh[keep], trh[keep]
    sk = [k for k in keys if os.path.exists(os.path.join(work, "pass2", "sonnet", k + ".json"))]
    Xs_all, ncs, _ = load_codes(os.path.join(work, "pass2", "sonnet"), sk, ids)
    Cx = C.set_index("key").loc[keys]
    H = Hall[[R.index[R.doc_id == k][0] for k in keys]]
    info = {"usable_documents": int(len(C)), "with_haiku_output": len(hk), "haiku_not_codable": int(nch.sum()),
            "analysis_set": len(keys), "with_sonnet_output": len(sk), "sonnet_not_codable_in_set": int(ncs.sum()),
            "haiku_truncated_in_set": int(trh.sum())}
    print(info)
    maps = {m: mapping_matrix(XW, m, ids) for m in ("primary", "strict", "broad")}
    corrected = XW.manual_correction.fillna("").astype(str).str.len().gt(0).any() if "manual_correction" in XW else False
    if corrected:
        XW2 = XW.copy()
        XW2["corrected"] = [mc if isinstance(mc, str) and mc.strip() else (p if isinstance(p, str) else "") for mc, p in zip(XW.manual_correction, XW.primary)]
        XW2.loc[XW2.corrected.str.strip().str.lower() == "none", "corrected"] = ""
        maps["corrected"] = mapping_matrix(XW2, "corrected", ids)
    mp = lambda X, thr, W: ((X >= thr).astype(int) @ W.astype(int)) > 0

    Mh = mp(Xh, 1, maps["primary"])
    # ---- primary
    per, mic, mac = all_measures(H, Mh)
    (plo, phi), (milo, mihi), (malo, mahi), (sp_lo_hi) = boot(H, Mh, B, seed, extra=spearman_prev)
    rows = fmt_table(per, plo, phi, CATS)
    rows.append(fmt_table(mic, [[x] for x in milo], [[x] for x in mihi], ["POOLED (micro)"])[0])
    rows.append(fmt_table(mac, [[x] for x in malo], [[x] for x in mahi], ["POOLED (macro mean over categories)"])[0])
    pd.DataFrame(rows).to_csv(os.path.join(res, "per_category_primary.csv"), index=False)

    # ---- variants
    var = []
    def add_variant(name, Hm, Mm, note=""):
        if len(Hm) == 0: return
        _, mi, ma = all_measures(Hm, Mm)
        _, (lo, hi), (alo, ahi), sp = boot(Hm, Mm, B, seed, extra=spearman_prev)
        for kind, d, l, h_ in (("micro", mi, lo, hi), ("macro", ma, alo, ahi)):
            r = {"variant": name, "pooling": kind, "documents": int(Hm.shape[0]), "note": note}
            for k_i, k in enumerate(MEAS):
                if k == "n": continue
                v = d[k][0]; r[k] = round(float(v), 4) if np.isfinite(v) else None
                r[k + "_lo"] = round(float(l[k_i]), 4) if np.isfinite(l[k_i]) else None
                r[k + "_hi"] = round(float(h_[k_i]), 4) if np.isfinite(h_[k_i]) else None
            if kind == "micro":
                rr = spearman_prev(Hm, Mm)[0]
                r["spearman_prevalence"] = round(float(rr), 4); r["spearman_lo"] = round(float(sp[0][0]), 4); r["spearman_hi"] = round(float(sp[1][0]), 4)
                J, ne = jaccard(Hm, Mm)
                r["jaccard_median"] = round(float(np.median(J)), 4); r["jaccard_q1"] = round(float(np.percentile(J, 25)), 4)
                r["jaccard_q3"] = round(float(np.percentile(J, 75)), 4); r["jaccard_both_empty_docs"] = ne
            var.append(r)
    add_variant("primary: Haiku, code>=1, majority mapping", H, Mh)
    add_variant("emphasised only: Haiku, code=2, majority mapping", H, mp(Xh, 2, maps["primary"]))
    add_variant("strict mapping (3 of 3): Haiku, code>=1", H, mp(Xh, 1, maps["strict"]))
    add_variant("broad mapping (any of 3): Haiku, code>=1", H, mp(Xh, 1, maps["broad"]))
    if "corrected" in maps: add_variant("corrected mapping: Haiku, code>=1", H, mp(Xh, 1, maps["corrected"]))
    # Sonnet on the same documents
    sidx = [keys.index(k) for k in sk]
    Ms = mp(Xs_all, 1, maps["primary"])
    add_variant("Sonnet as coder: code>=1, majority mapping", H[sidx], Ms, note="same documents as primary where Sonnet output exists")
    add_variant("Haiku on the Sonnet documents (for comparison)", H[sidx], Mh[sidx])
    src = Cx.source.values; lang = Cx.language.values
    for nm, msk in (("live", src == "live"), ("archive", src == "archive"), ("other source", ~np.isin(src, ["live", "archive"])),
                    ("English", lang == "en"), ("not English", lang != "en"),
                    ("not truncated", ~trh), ("truncated", trh)):
        if msk.sum(): add_variant(f"subgroup: {nm}", H[msk], Mh[msk])
    # Added after the plan, before any agreement was computed (see Deviations): documents in which at least one of the
    # reference coders' passages is findable (c07_version_check.py), i.e. more likely the version the coders read.
    vp = os.path.join(adir, "version_check_passages.csv")
    if os.path.exists(vp):
        O = pd.read_csv(vp); ok = set(O[O.share >= 0.5].doc_id)
        msk = np.array([k in ok for k in keys])
        add_variant("post hoc subgroup: a reference passage is findable in the text", H[msk], Mh[msk])
        add_variant("post hoc subgroup: no reference passage findable", H[~msk], Mh[~msk])
    V = pd.DataFrame(var); V.to_csv(os.path.join(res, "variants.csv"), index=False)

    # ---- Haiku vs Sonnet on the same cells, and Sonnet vs reference per category
    Hh = Mh[sidx]
    per2, mic2, mac2 = all_measures(Hh, Ms)
    (plo2, phi2), (mlo2, mhi2), (alo2, ahi2), _ = boot(Hh, Ms, B, seed)
    rows2 = fmt_table(per2, plo2, phi2, CATS)
    rows2.append(fmt_table(mic2, [[x] for x in mlo2], [[x] for x in mhi2], ["POOLED (micro)"])[0])
    rows2.append(fmt_table(mac2, [[x] for x in alo2], [[x] for x in ahi2], ["POOLED (macro mean over categories)"])[0])
    mm = pd.DataFrame(rows2); mm.insert(0, "comparison", "Haiku (as first rater) vs Sonnet, mapped categories")
    per3, mic3, mac3 = all_measures(H[sidx], Ms)
    (plo3, phi3), (mlo3, mhi3), (alo3, ahi3), _ = boot(H[sidx], Ms, B, seed)
    rows3 = fmt_table(per3, plo3, phi3, CATS)
    rows3.append(fmt_table(mic3, [[x] for x in mlo3], [[x] for x in mhi3], ["POOLED (micro)"])[0])
    rows3.append(fmt_table(mac3, [[x] for x in alo3], [[x] for x in ahi3], ["POOLED (macro mean over categories)"])[0])
    s3 = pd.DataFrame(rows3); s3.insert(0, "comparison", "reference vs Sonnet")
    pd.concat([mm, s3]).to_csv(os.path.join(res, "model_vs_model.csv"), index=False)
    # raw principle-level Haiku vs Sonnet (128 codes, presence) for context
    Xh_s = Xh[sidx]
    a, b, c, d = counts((Xh_s >= 1).ravel()[None].T, (Xs_all >= 1).ravel()[None].T, 0)
    pr = measures(a, b, c, d)
    info["haiku_vs_sonnet_128_presence_kappa"] = round(float(pr["kappa"][0]), 4)
    info["haiku_vs_sonnet_128_presence_ac1"] = round(float(pr["ac1"][0]), 4)
    info["haiku_vs_sonnet_128_presence_raw"] = round(float(pr["raw_agreement"][0]), 4)

    # ---- prevalence ranks (aggregate) and Jaccard
    prev = pd.DataFrame({"category": CATS, "reference_prevalence": H.mean(0).round(4), "haiku_prevalence": Mh.mean(0).round(4),
                         "reference_rank": pd.Series(H.mean(0)).rank(ascending=False).values,
                         "haiku_rank": pd.Series(Mh.mean(0)).rank(ascending=False).values,
                         "reference_prevalence_all200": Hall.mean(0).round(4)})
    prev.to_csv(os.path.join(res, "prevalence_ranks.csv"), index=False)

    # ---- triggers of model-only cells (aggregate)
    W = maps["primary"]; trig = {}
    for i in range(len(keys)):
        for j in range(17):
            if Mh[i, j] and not H[i, j]:
                for p in np.where((Xh[i] >= 1) & W[:, j])[0]:
                    trig[(ids[p], CATS[j])] = trig.get((ids[p], CATS[j]), 0) + 1
    nm = dict(zip(XW.id, XW.name))
    T = pd.DataFrame([{"principle": k[0], "name": nm[k[0]], "category": k[1], "model_only_cells_triggered": v} for k, v in trig.items()])
    if len(T): T.sort_values("model_only_cells_triggered", ascending=False).to_csv(os.path.join(res, "model_only_triggers.csv"), index=False)

    # ---- private per-cell table for the adjudication sample
    cells = []
    for i, k in enumerate(keys):
        for j in range(17):
            cells.append({"key": k, "category": CATS[j], "human": int(H[i, j]), "haiku": int(Mh[i, j]),
                          "sonnet": int(Ms[sidx.index(i), j]) if i in sidx else None,
                          "haiku_triggers": " ".join(ids[p] for p in np.where((Xh[i] >= 1) & W[:, j])[0])})
    pd.DataFrame(cells).to_csv(os.path.join(adir, "cells.csv"), index=False)
    json.dump(info, open(os.path.join(res, "analysis_set.json"), "w"), indent=1)
    print(json.dumps(info, indent=1))
    print(V[V.pooling == "micro"][["variant", "documents", "sensitivity", "specificity", "ppv", "kappa", "ac1", "spearman_prevalence"]].to_string())

if __name__ == "__main__":
    main()
