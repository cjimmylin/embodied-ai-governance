"""Shared loading, analysis sets and statistics for the values-study analysis scripts.

Every analysis script starts with:

    from analysis_common import load, wilson, odds_table, bh, explode, RESULTS
    S = load(tables_dir, layer="closed")        # or layer="open"

and uses the attributes of S:
    S.cb        the unified codebook (dict), S.ids the principle ids in order, S.name[id], S.family[id],
                S.fam_name[family id], S.kind[id], S.scope[id]
    S.docs      one row per source, indexed by key: the first-pass fields plus the groups from derive.py
    S.M         document-by-principle matrix aligned with S.docs (0 absent, 1 present, 2 emphasised)
    S.B         the same as 0/1 (present or emphasised)
    S.sets      named boolean masks over S.docs (see ANALYSIS SETS below)

ANALYSIS SETS
    main        the main corpus: sources that passed either relevance filter, readable, about AI at least in part,
                not a near-duplicate of another source, with a reading in the chosen layer. The default for every
                corpus-wide statistic.
    main_all    the main corpus without the readable/about-AI and duplicate conditions (robustness).
    plus        main plus the supplementary documents (purposively collected thin voices). Use ONLY for analyses
                of what thin voices say, and say so in the output; never for corpus-wide prevalence.
    supplement  the supplementary documents alone.
    physical    main sources whose reading rates physical AI central or relevant.
    general     main sources about AI that are not (the general-AI baseline).
    physical3   main sources that all three readers (this study's, and the two earlier filters) rate physical.
    governance  main sources that the reading classes as governance documents.
    both_sets   main sources that passed both relevance filters.
    normative   main sources that express at least one principle in the chosen layer.
    plus_normative   the same within plus.

Outputs go to values_study/results/ (RESULTS). Only aggregates may be written there: no web addresses, titles or
per-source rows. Per-source outputs stay in the tables directory, outside the repository.
"""
import json, os
from types import SimpleNamespace
from urllib.parse import urlsplit

import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.dirname(HERE)
RESULTS = os.path.join(STUDY, "results")
VOICE_ORDER = ["government", "regulator", "intergovernmental", "standards body", "industry", "academia", "think tank", "professional body",
               "civil society", "labor", "faith", "indigenous", "multistakeholder", "news media", "other"]
THIN = ["professional body", "civil society", "labor", "faith", "indigenous", "multistakeholder"]
PERIOD_ORDER = ["to 2016", "2017 to 2019", "2020 to 2022", "2023 to 2024", "2025 to 2026"]
LISTS = ["jurisdictions", "physical_ai_types", "sectors", "robot_framing", "normative_foundations", "harms_addressed",
         "protected_groups", "governance_tools", "participation"]


_US = {"centred": "centered", "behaviour": "behavior", "minimisation": "minimization", "minimise": "minimize", "authorised": "authorized",
       "authorisation": "authorization", "labour": "labor", "harmonisation": "harmonization", "ai": "AI", "av": "AV",
       "indigenous": "Indigenous", "south": "South", "global": "Global"}


def display(name):
    """Name of a principle or family as shown in tables and figures: sentence case, American spelling, AI in capitals.
    The codebook file keeps the names exactly as the second-pass instructions used them."""
    import re
    s = re.sub(r"[A-Za-z]+", lambda m: _US.get(m.group(0), m.group(0)), name)
    s = s.replace("Global voice", "global voice")
    return s[:1].upper() + s[1:]


def load(tables_dir, layer="closed", codebook=None):
    cb = json.load(open(codebook or os.path.join(STUDY, "codebook_unified.json")))
    ids = [p["id"] for p in cb["principles"]]
    D = pd.read_csv(os.path.join(tables_dir, "docs_groups.csv"), low_memory=False, keep_default_na=False,
                    na_values={"year": [""], "text_words": [""], "n_principles": [""]}).set_index("key")
    for c in ("physical", "usable", "is_governance_document", "in_router_set", "in_jev114_set"):
        if c in D: D[c] = D[c].astype(str).str.lower().isin(["true", "1", "1.0"])
    D["web_host"] = D.link.map(lambda u: (urlsplit(str(u)).hostname or "").removeprefix("www."))
    # "host" is the cluster used for dependence between sources: the issuing organisation (see derive.py), not the
    # web host, because repositories and government portals carry many issuers under one host.
    D["host"] = D.org.where(D.org.astype(str).str.len() > 0, D.web_host) if "org" in D else D.web_host
    D["is_duplicate"] = D.is_duplicate.astype(str).str.lower().isin(["true", "1"]) if "is_duplicate" in D else False
    D["is_supplement"] = (D.set == "supplement") | (D.also_in_set == "supplement")
    D["text_words"] = pd.to_numeric(D.text_words, errors="coerce")
    M = pd.read_csv(os.path.join(tables_dir, f"matrix_{layer}.csv")).set_index("key")[ids]
    have = D.index.isin(M.index)
    M = M.reindex(D.index).fillna(0).astype("int8")
    main_all = (D.set != "supplement") & have
    main = main_all & D.usable & ~D.is_duplicate
    sets = {"main": main, "main_all": main_all, "plus": (main | ((D.set == "supplement") & have & D.usable & ~D.is_duplicate)),
            "supplement": D.is_supplement & have & ~D.is_duplicate, "physical": main & D.physical, "general": main & ~D.physical,
            "physical3": main & (pd.to_numeric(D.physical_votes, errors="coerce") == 3), "governance": main & D.is_governance_document,
            "both_sets": main & (D.set == "both")}
    anyp = (M > 0).any(axis=1)
    sets["normative"] = sets["main"] & anyp; sets["plus_normative"] = sets["plus"] & anyp
    P = {p["id"]: p for p in cb["principles"]}
    return SimpleNamespace(cb=cb, ids=ids, name={i: display(P[i]["name"]) for i in ids}, raw_name={i: P[i]["name"] for i in ids},
                           family={i: P[i]["family"] for i in ids},
                           fam_name={f["id"]: display(f["name"]) for f in cb["families"]}, kind={i: P[i]["kind"] for i in ids},
                           scope={i: P[i]["scope"] for i in ids}, origin={i: P[i]["origin"] for i in ids},
                           docs=D, M=M, B=(M > 0).astype("int8"), sets=sets, layer=layer, tables=tables_dir)


def explode(D, col):
    """Long table (key, value) for a multiple-choice column stored as 'a|b|c'."""
    s = D[col].astype(str).str.split("|").explode()
    s = s[s.str.len() > 0]
    return s.rename(col).reset_index()


def wilson(k, n, z=1.96):
    """Wilson interval for a share; returns (share, low, high)."""
    k, n = np.asarray(k, float), np.asarray(n, float)
    p = np.divide(k, n, out=np.zeros_like(k), where=n > 0)
    den = 1 + z * z / np.maximum(n, 1); mid = (p + z * z / (2 * np.maximum(n, 1))) / den
    half = z * np.sqrt(p * (1 - p) / np.maximum(n, 1) + z * z / (4 * np.maximum(n, 1) ** 2)) / den
    return p, np.clip(mid - half, 0, 1), np.clip(mid + half, 0, 1)


def bh(p):
    """Benjamini-Hochberg adjusted p-values (NaN kept)."""
    p = np.asarray(p, float); out = np.full(p.shape, np.nan); ok = ~np.isnan(p)
    if ok.sum() == 0: return out
    q = p[ok]; order = np.argsort(q); m = len(q)
    adj = np.minimum.accumulate((q[order] * m / np.arange(1, m + 1))[::-1])[::-1]
    r = np.empty(m); r[order] = np.minimum(adj, 1); out[ok] = r
    return out


def odds_table(B, mask_a, mask_b, ids=None):
    """Compare how often each principle is expressed in group A and group B (boolean masks over B's rows).

    Returns one row per principle: n and share in each group, difference in percentage points, log odds ratio with
    the Haldane-Anscombe correction (0.5 added to every cell), its standard error and z, Fisher exact p, and the
    Benjamini-Hochberg q across principles.
    """
    ids = list(ids or B.columns)
    a, b = B.loc[mask_a, ids], B.loc[mask_b, ids]
    ka, kb, na, nb = a.sum().values, b.sum().values, len(a), len(b)
    lor = np.log((ka + .5) / (na - ka + .5)) - np.log((kb + .5) / (nb - kb + .5))
    se = np.sqrt(1 / (ka + .5) + 1 / (na - ka + .5) + 1 / (kb + .5) + 1 / (nb - kb + .5))
    p = np.array([stats.fisher_exact([[x, na - x], [y, nb - y]])[1] for x, y in zip(ka, kb)]) if na and nb else np.full(len(ids), np.nan)
    out = pd.DataFrame({"principle": ids, "n_a": na, "k_a": ka, "share_a": ka / max(na, 1), "n_b": nb, "k_b": kb, "share_b": kb / max(nb, 1),
                        "diff_pp": 100 * (ka / max(na, 1) - kb / max(nb, 1)), "log_odds_ratio": lor, "se": se, "z": lor / se, "p": p})
    out["q"] = bh(out.p.values)
    return out
