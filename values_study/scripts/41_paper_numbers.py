#!/usr/bin/env python3
"""Compute the numbers that the report text refers to by [[KEY]] and write them to paper/numbers.json.

    python3 41_paper_numbers.py [--tables DIR] [--work DIR]

Every figure is recomputed from the tables, the readings and the analysis results, so the text cannot drift from
the data. Run after 11_build_matrix.py and run_analyses.sh (it reads results/closed/voice_adds/). Only aggregates
are written.
"""
import argparse, glob, json, os, re
import numpy as np, pandas as pd
from scipy import stats
from analysis_common import load, explode, STUDY, RESULTS, PERIOD_ORDER

VOICE_CODE = {"government": "GOV", "regulator": "REG", "intergovernmental": "IGO", "standards body": "STD", "industry": "IND",
              "academia": "ACA", "think tank": "TT", "professional body": "PROF", "civil society": "CIV", "labor": "LABOR",
              "faith": "FAITH", "indigenous": "INDIG", "multistakeholder": "MULTI"}
REGION_CODE = {"Europe & Central Asia": "ECA", "East Asia & Pacific": "EAP", "North America": "NAM", "European Union (body)": "EU",
               "Latin America & Caribbean": "LAC", "International": "INT", "Middle East, North Africa, Afghanistan & Pakistan": "MENA",
               "Sub-Saharan Africa": "SSA", "South Asia": "SAS"}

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
    # prevalence of every principle and family among normative sources: all, physical AI, general AI, and the difference
    nm, ph, ge = s["normative"], s["normative"] & s["physical"], s["normative"] & s["general"]
    N.update(N_PHYS_NORM=n(ph.sum()), N_GEN_NORM=n(ge.sum()))

    def points(d):
        d = 100 * float(d); t = f"{abs(d):.1f}" if abs(d) < 9.95 else f"{abs(d):.0f}"
        return ("+" if d >= 0 else "−") + t
    for i in S.ids:
        a_, p_, g_ = B.loc[nm, i].mean(), B.loc[ph, i].mean(), B.loc[ge, i].mean()
        N[f"S_ALL_{i}"], N[f"S_PHYS_{i}"], N[f"S_GEN_{i}"], N[f"D_{i}"] = pct(a_), pct(p_), pct(g_), points(p_ - g_)
    for f in [f["id"] for f in S.cb["families"]]:
        F = B[[i for i in S.ids if S.family[i] == f]].max(axis=1)
        a_, p_, g_ = F[nm].mean(), F[ph].mean(), F[ge].mean()
        N[f"FS_ALL_{f}"], N[f"FS_PHYS_{f}"], N[f"FS_GEN_{f}"], N[f"FD_{f}"] = pct(a_), pct(p_), pct(g_), points(p_ - g_)
    # shares within groups and in the rest, for the findings text. Voices: main corpus plus supplementary documents; regions,
    # income groups, legal force: main corpus; kinds of machine and sectors: physical-AI sources (a source counts under each kind
    # it covers). Keys: <prefix>_<group>_<principle> share in the group, <prefix>R_... share in the rest of the base set,
    # <prefix>F_<group>_<family> share expressing the family, N<prefix>_<group> normative sources in the group.
    FB = pd.DataFrame({f["id"]: B[[i for i in S.ids if S.family[i] == f["id"]]].max(axis=1) for f in S.cb["families"]})

    def mkcode(g): return re.sub(r"[^A-Z0-9]+", "_", str(g).upper()).strip("_")

    def group_markers(members, base, prefix, codes=None):
        for g, idx in members.items():
            idx = pd.Index(idx).unique()
            if len(idx) < 15 or not str(g): continue
            c = (codes or {}).get(g) or mkcode(g); rest = base.difference(idx)
            N[f"N{prefix}_{c}"] = n(len(idx)); a_, r_, fa = B.loc[idx].mean(), B.loc[rest].mean(), FB.loc[idx].mean()
            for i in S.ids: N[f"{prefix}_{c}_{i}"], N[f"{prefix}R_{c}_{i}"] = pct(a_[i]), pct(r_[i])
            for f in FB.columns: N[f"{prefix}F_{c}_{f}"] = pct(fa[f])
    pn, bn, bp = D.index[s["plus_normative"]], D.index[nm], D.index[ph]
    by = lambda idx, col: {g: x.index for g, x in D.loc[idx].groupby(col)}
    group_markers(by(pn, "voice"), pn, "V", VOICE_CODE)
    group_markers(by(bn, "wb_region"), bn, "R", REGION_CODE)
    group_markers(by(bn, "income"), bn, "I")
    group_markers(by(bn, "north_south"), bn, "NS")
    group_markers(by(bn, "legal_force"), bn, "L")
    for col, prefix in (("physical_ai_types", "T"), ("sectors", "X")):
        long = explode(D.loc[bp], col); group_markers({g: x.key.values for g, x in long.groupby(col)}, bp, prefix)
    for sub, mask in (("PHYS", ph), ("GEN", ge)):                       # families by period, physical and general
        for k_, per in enumerate(PERIOD_ORDER, 1):
            idx = D.index[mask & (D.period == per)]; N[f"NY_{sub}_{k_}"] = n(len(idx))
            if len(idx) >= 30:
                for f in FB.columns: N[f"YF_{sub}_{k_}_{f}"] = pct(FB.loc[idx, f].mean())
    for sub, mask in (("PHYS", ph), ("ALL", ph | ge)):                  # single principles in the first and last period
        for k_ in (1, len(PERIOD_ORDER)):
            idx = D.index[mask & (D.period == PERIOD_ORDER[k_ - 1])]
            for i in S.ids: N[f"YP_{sub}_{k_}_{i}"] = pct(B.loc[idx, i].mean())
    # second pass coverage and quotes
    pm = pd.read_csv(os.path.join(a.tables, "pass2_meta.csv")); q = pd.read_csv(os.path.join(a.tables, "pass2_quotes.csv"))
    is_supp = pm.key.map(lambda k: D.set.get(k) == "supplement")
    N.update(N_PASS2_MAIN=n((~is_supp).sum()), N_PASS2_SUPP=n(is_supp.sum() + int(((D.also_in_set == "supplement") & D.index.isin(pm.key)).sum())),
             N_PASS2_NOTCODABLE=n(pm.not_codable.astype(str).str.lower().eq("true").sum()), N_PASS2_QUOTES=n(len(q)),
             PASS2_QUOTE_RATE=f"{100 * q.quote_ok.astype(str).str.lower().eq('true').mean():.1f}%",
             PASS2_QUOTE_MISS=f"{100 * (1 - q.quote_ok.astype(str).str.lower().eq('true').mean()):.1f}%")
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
        cp = os.path.join(RESULTS, "closed", "voice_adds", "carried.csv")
        if os.path.exists(cp):
            for r in pd.read_csv(cp).itertuples(): N[f"CARRIED_{r.principle}"] = pct(r.share_of_sources_from_thin_voices)
        N["SHARE_THIN_OF_PLUS"] = pct(info.normative_sources["all thin voices"] / s["plus_normative"].sum())
    # ---- numbers taken from the analysis results (closed layer); each block is skipped with a note if its file is missing
    R_ = os.path.join(RESULTS, "closed"); rd = lambda *q: pd.read_csv(os.path.join(R_, *q)); txt = lambda *q: open(os.path.join(R_, *q)).read()

    def block(name, fn):
        try: fn()
        except Exception as e: print(f"  skipped {name}: {type(e).__name__}: {e}")

    def find(text, pattern, key, fmt=lambda x: x):
        m = re.search(pattern, text)
        if m: N[key] = fmt(m.group(1))
        else: print("  pattern not found for", key)

    def diversity():
        P = rd("30_permanova.csv")
        for r in P.itertuples(): N[f"PERM_R2_{mkcode(r.grouping)}_{mkcode(r.within)}"] = f"{100 * r.R2:.1f}%"
        A = rd("30_accumulation_summary.csv").set_index("curve")
        for k_, c in (("ALL", "all normative sources"), ("PHYS", "physical"), ("GEN", "general")):
            N[f"ACC95_{k_}"] = n(A.sources_to_95pct_of_observed[c]); N[f"OBSERVED_{k_}"] = n(A.observed[c])
        L = rd("30_leave_one_out.csv"); L = L[L.grouping == "voice"]
        for r in L.itertuples():
            N[f"LOO_{VOICE_CODE.get(r.removed, mkcode(r.removed))}"] = n(r.n_principles_more_than_halved)
            N[f"LOO_SHARE_{VOICE_CODE.get(r.removed, mkcode(r.removed))}"] = pct(r.share_of_sources_removed)
        Bv = rd("30_beta_distances.csv"); Bv = Bv[Bv.grouping == "voice"]                 # mean distance of each voice to the others
        dist = pd.concat([Bv[["group_a", "bray_curtis"]].set_axis(["g", "d"], axis=1), Bv[["group_b", "bray_curtis"]].set_axis(["g", "d"], axis=1)])
        for g_, v_ in dist.groupby("g").d.mean().items(): N[f"BETA_MEAN_{VOICE_CODE.get(g_, mkcode(g_))}"] = f"{v_:.2f}"
        Bd = rd("30_breadth_by_group.csv"); Bd = Bd[Bd.grouping == "voice"]
        for r in Bd.itertuples(): N[f"MEANP_V_{VOICE_CODE.get(r.group, mkcode(r.group))}"] = f"{r.mean_principles:.1f}"
        N["MEAN_FAMILIES"] = f"{FB[nm].sum(axis=1).mean():.1f}"
        N["MEANP_PHYS"], N["MEANP_GEN"] = f"{B[ph].sum(axis=1).mean():.1f}", f"{B[ge].sum(axis=1).mean():.1f}"
        find(txt("30_diversity_summary.md"), r"Most similar voice profiles: ([^(]+?) \(Bray", "BETA_CLOSEST")
        find(txt("30_diversity_summary.md"), r"most different: ([^(]+?) \(", "BETA_FARTHEST")

    def worldviews():
        Tz = rd("31_type_sizes.csv"); N["WV_K"] = str(len(Tz))
        for r in Tz.itertuples(): N[f"WV_SHARE_{r.type}"] = pct(r.share)
        Ms = rd("31_model_selection.csv"); c = Ms[Ms.chosen.astype(str).str.lower() == "true"].iloc[0]
        N["WV_STABILITY"], N["WV_SILHOUETTE"] = f"{c.stability_ari:.2f}", f"{c.silhouette:.2f}"
        for r in Tz.itertuples(): N[f"WV_N_{r.type}"] = n(r.n_sources); N[f"WV_MEANP_{r.type}"] = f"{r.mean_principles:.1f}"
        N["WV_N_FIT"] = n(Tz.n_sources.sum())
        for r in rd("31_composition_tests.csv").itertuples(): N[f"WV_V_{mkcode(r.variable)}"] = f"{r.cramers_v:.2f}"
        t = txt("31_worldviews_summary.md"); find(t, r"agrees with the codebook families with ARI ([0-9.]+)", "WV_FAMILY_ARI")
        find(t, r"Mean phi within families ([0-9]+\.[0-9]+)", "WV_PHI_WITHIN"); find(t, r"within families [0-9.]+, between ([0-9]+\.[0-9]+)", "WV_PHI_BETWEEN")
        C = rd("31_composition.csv")
        for r in C[C.variable == "physical_or_general"].itertuples(): N[f"WV_{mkcode(r.group)}_{r.type}"] = pct(r.share_of_group)
        Tv = rd("31_thin_voice_types.csv")
        for r in Tv.itertuples():
            if r.voice in VOICE_CODE and pd.notna(r.share): N[f"WVV_{VOICE_CODE[r.voice]}_{r.type}"] = pct(r.share)

    def force():
        mech = [i for i in S.ids if S.family[i] == "F16"]; anym = B[mech].max(axis=1)
        for i in S.ids:
            if S.family[i] in ("F15", "F16"): continue
            x = (B[i] == 1) & nm
            if x.sum() >= 15: N[f"BACK_{i}"] = pct(anym[x].mean())
        O = rd("32_operationalisation_table.csv"); O = O[O.scope == "all main sources"].set_index("principle")
        for i, v in O.hardness.dropna().items(): N[f"HARD_{i}"] = pct(v)
        Vo = rd("32_voices_operationalise.csv")
        for r in Vo.itertuples():
            if pd.notna(r.hardness): N[f"HARD_V_{VOICE_CODE.get(r.voice, mkcode(r.voice))}"] = pct(r.hardness)
        t = txt("32_operationalisation_summary.md")
        find(t, r"is (\d+)% overall", "HARD_ALL", lambda x: x + "%"); find(t, r"physical sources: (\d+)%", "HARD_PHYS", lambda x: x + "%")
        find(t, r"general sources: (\d+)%", "HARD_GEN", lambda x: x + "%")
        for k_, lab in (("BINDING", "binding obligation"), ("COMMIT", "commitment"), ("RECOMMEND", "recommendation"), ("VALUE", "value statement")):
            find(t, lab + r" (\d+)%", f"MODE_{k_}", lambda x: x + "%")
        for k_, lab in (("GOV", "governments or regulators"), ("DEV", "developers or manufacturers"), ("OPS", "deployers or operators"), ("ALL", "everyone or society"), ("USERS", "users")):
            find(t, lab + r" (\d+)%", f"DUTY_{k_}", lambda x: x + "%")
        find(t, r"(\d+) of \d+ values \(with", "N_VALUES_BETTER_BACKED"); find(t, r"\d+ of (\d+) values \(with", "N_VALUES_TESTED")

    def tensions():
        t = txt("34_tensions_gaps", "34_tensions_gaps_summary.md")
        find(t, r"at least one classified tension: (\d+)", "TENS_SOURCES", n); find(t, r"classified tension: \d+; tensions: (\d+)", "TENS_N", n)
        find(t, r"both sides mapped to a principle: (\d+)", "TENS_MAPPED", n)
        for k_, lab in (("FIRST", "first prevails"), ("BALANCED", "balanced or conditional"), ("OPEN", "left open"), ("SECOND", "second prevails")):
            find(t, lab + r" (\d+)%", f"TENS_{k_}", lambda x: x + "%")
        W = rd("34_tensions_gaps", "tension_winners_losers.csv")
        for r in W.itertuples():
            if r.n_settled >= 15:
                N[f"TWIN_{r.principle}"] = pct(r.win_share); N[f"TYIELD_{r.principle}"] = pct(1 - r.win_share); N[f"TN_{r.principle}"] = n(r.n_tensions_involved)
        tm = float(str(N.get("TENS_MAPPED", "0")).replace(",", "")) or float("nan")
        for r in W.itertuples(): N[f"TSHARE_{r.principle}"] = pct(r.n_tensions_involved / tm)
        find(t, r"general AI: balanced (\d+)%", "TENS_BAL_GEN", lambda x: x + "%"); find(t, r"physical AI: balanced (\d+)%", "TENS_BAL_PHYS", lambda x: x + "%")
        find(t, r"general AI: balanced \d+%, left open \d+%, one side prevails (\d+)%", "TENS_SIDE_GEN", lambda x: x + "%")
        find(t, r"physical AI: balanced \d+%, left open \d+%, one side prevails (\d+)%", "TENS_SIDE_PHYS", lambda x: x + "%")
        find(t, r"at least one governance gap: (\d+)", "GAP_SOURCES", n)
        Gp = rd("34_tensions_gaps", "gap_types_by_group.csv")
        for grp, k_ in (("all", "ALL"), ("physical AI", "PHYS"), ("general AI", "GEN")):
            for r in Gp[Gp.group == grp].itertuples():
                if pd.notna(r.share): N[f"GAP_{k_}_{mkcode(r.type)}"] = pct(r.share)

    def robustness():
        Rc = rd("36_robustness", "prevalence_rank_correlation.csv")
        for r in Rc.itertuples(): N[f"ROB_RHO_{mkcode(r.set)}"] = f"{r.spearman_rho:.3f}"
        t = txt("36_robustness", "36_robustness_summary.md")
        find(t, r"- physical3: Pearson r = ([0-9.]+)", "ROB_LOR_PHYSICAL3")
        find(t, r"- organisation: Pearson r = ([0-9.]+)", "ROB_LOR_ORG")
        find(t, r"Per-principle prevalence: Pearson r = ([0-9.]+)", "LAYER_R"); find(t, r"Spearman rho = ([0-9.]+)\.\nCohen", "LAYER_RHO")
        find(t, r"per principle: median ([0-9.]+)", "LAYER_KAPPA"); find(t, r"Principles per source: open ([0-9.]+)", "LAYER_MEAN_OPEN")
        find(t, r"largest host holds \d+ sources \(([0-9.]+%)\)", "TOP_HOST_SHARE"); find(t, r"the 15 largest hold ([0-9.]+%)", "TOP15_HOST_SHARE")
        find(t, r"number of principles coded, main corpus: rho = ([0-9.]+)", "LENGTH_RHO")
        # the physical-general contrast in the open layer against the closed layer
        So = load(a.tables, "open"); both = [k for k in D.index[nm] if k in So.B.index and So.B.loc[k].sum() > 0]
        phb = D.physical.reindex(both).values.astype(bool); Xc, Xo = B.loc[both].values > 0, So.B.loc[both].values > 0
        okc = (Xc.sum(0) + Xo.sum(0)) >= 20
        dc, do = lor(Xc[phb]) - lor(Xc[~phb]), lor(Xo[phb]) - lor(Xo[~phb])
        N["LAYER_CONTRAST_R"] = f"{np.corrcoef(dc[okc], do[okc])[0, 1]:.2f}"; N["LAYER_CONTRAST_SIGN"] = pct((np.sign(dc[okc]) == np.sign(do[okc])).mean())
        N["N_LAYER_BOTH"] = n(len(both))

    def adjusted():
        for g, k_ in (("voice", "VOICE"), ("wb_region", "REGION"), ("income", "INCOME"), ("legal_force", "LEGAL")):
            t = txt(f"groups_{g}", f"groups_{g}_summary.md")
            m = re.search(r"Of the (\d+) notable unadjusted differences, (\d+) remain", t)
            if m: N[f"ADJ_{k_}_ALL"], N[f"ADJ_{k_}_KEPT"], N[f"ADJ_{k_}_SHARE"] = n(m.group(1)), n(m.group(2)), pct(int(m.group(2)) / max(int(m.group(1)), 1))
        t = txt("time", "time_summary.md"); find(t, r"(\d+)% of sources dated 2010-2026 are from 2023 or later", "SHARE_2023PLUS", lambda x: x + "%")
        t = txt("prevalence", "prevalence_summary.md"); find(t, r"(\d+) principles differ notably between physical and general", "N_DIFFER_PHYS_GEN")
    def context():
        # CTX_<field>_<ALL|PHYS|GEN>_<option>: share of normative main-corpus sources naming the option; CTXV_<field>_<voice>_<option> by voice
        fields = {"normative_foundations": "FOUND", "harms_addressed": "HARM", "protected_groups": "PROT", "participation": "PART",
                  "robot_framing": "FRAME", "stance": "STANCE", "governance_tools": "TOOL"}
        for f, c in fields.items():
            T = rd("33_context_fields", f"{f}_physical_vs_general.csv")
            for r in T.itertuples():
                o = mkcode(r.option)
                N[f"CTX_{c}_ALL_{o}"] = pct(r.share_all); N[f"CTX_{c}_PHYS_{o}"] = pct(r.share_physical); N[f"CTX_{c}_GEN_{o}"] = pct(r.share_general)
            G = rd("33_context_fields", f"{f}_by_group.csv"); G = G[G.grouping == "voice"]
            for r in G.itertuples():
                if r.group in VOICE_CODE and pd.notna(r.share): N[f"CTXV_{c}_{VOICE_CODE[r.group]}_{mkcode(r.option)}"] = pct(r.share)
        Sr = rd("33_context_fields", "participation_self_representation.csv")
        for r in Sr.itertuples():
            N[f"SELF_{mkcode(r.participant_option)}"] = pct(r.share_from_own_voices); N[f"SELFN_{mkcode(r.participant_option)}"] = n(r.n_naming)

    def instruments():
        # INST_<PHYS|GEN>_<instrument>: share of main-corpus sources citing the instrument (suppressed cells are left out)
        T = rd("35_instruments", "all_instruments_physical_vs_general.csv")
        for r in T.itertuples():
            o = mkcode(r.instrument)[:40].strip("_")
            if pd.notna(r.share_physical): N[f"INST_PHYS_{o}"] = pct(r.share_physical)
            if pd.notna(r.share_general): N[f"INST_GEN_{o}"] = pct(r.share_general)
        G = rd("35_instruments", "instrument_types_by_group.csv"); G = G[G.grouping.str.startswith("voice")]
        for r in G.itertuples():
            if r.group in VOICE_CODE and pd.notna(r.share): N[f"INSTV_{VOICE_CODE[r.group]}_{mkcode(r.column)}"] = pct(r.share)

    for name, fn in (("diversity", diversity), ("worldviews", worldviews), ("force", force), ("tensions", tensions), ("robustness", robustness),
                     ("adjusted", adjusted), ("context", context), ("instruments", instruments)):
        block(name, fn)
    for k in [k for k, v in N.items() if str(v) in ("nan", "nan%")]: N[k] = "n/a"
    json.dump(N, open(os.path.join(STUDY, "paper", "numbers.json"), "w"), indent=0, sort_keys=True)
    print(len(N), "numbers;", {k: N[k] for k in sorted(N) if (k.startswith("N_") and len(k) < 22) or k.split("_")[0] in ("SHARE", "MEAN", "MEDIAN", "RETEST", "CODER", "QUOTE", "PASS2", "PERM", "ACC95", "WV", "TENS", "LAYER", "ROB", "ADJ", "MODE", "DUTY", "TOP", "TOP15", "LENGTH", "BETA", "MEANP")})


if __name__ == "__main__":
    main()
