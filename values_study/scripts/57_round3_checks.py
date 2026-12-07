"""Third set of follow-up checks on the governance side (H1 to H3), asked for by the second round of simulated review.

Everything below was fixed before the script was first run.

H1  How much of what binding rules ask for falls on principles that benchmarks rarely treat as a main construct.
    Units: statements of the 29 behaviorally testable principles in the 348 binding normative physical-AI sources (one
    per source and principle, closed layer). Share of these statements on principles that are central (any coder) in
    0 benchmarks, in at most 3, in at most 5, and on principles measured at all (any coder) in at most 4. 95% interval:
    2,000 bootstrap resamples of issuing organizations (seed 571). The same for all 2,018 normative physical-AI sources
    and for the voluntary ones.
H2  Rank correlation between binding demand and benchmark counts, with intervals, under variants:
    all 29; without "safe and robust AI" (P011); without P011 and "physical safety of people near machines" (P014);
    without the drone principle (P022); binding demand recomputed without drone sources (physical_ai_types contains
    "drone"), from drone sources only, and from road-vehicle sources only; the 19 principles that all three models class
    as testable. Spearman with a 95% interval from 10,000 bootstrap resamples of principles (seed 572), Kendall tau-b,
    and a two-sided permutation p for Spearman (100,000 permutations).
H3  Which of the principles added or rewritten in the codebook review step are among the 29 testable principles and the
    14 with few or no benchmarks, and the headline counts without them.

Run:  OPENBLAS_NUM_THREADS=2 python3 57_round3_checks.py /home/user/work/tables
"""
import argparse, json, os, sys
import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from analysis_common import load, RESULTS, STUDY

ap = argparse.ArgumentParser(); ap.add_argument("tables"); args = ap.parse_args()
S = load(args.tables, layer="closed"); D, B = S.docs, S.B
OUT = os.path.join(RESULTS, "followup3"); os.makedirs(OUT, exist_ok=True)
BENCH = os.path.join(STUDY, "benchmark_audit")
LOG = []


def say(s=""):
    LOG.append(s); print(s, flush=True)


G8 = pd.read_csv(os.path.join(RESULTS, "followup2", "G8_testable_demand_by_base.csv")).set_index("principle")
T29 = list(G8.index); assert len(T29) == 29
TEST = pd.read_csv(os.path.join(BENCH, "data", "principle_testability.csv")).set_index("principle")
U19 = [p for p in T29 if all(TEST.loc[p, f"class_{m}"] == "B" for m in ("haiku", "sonnet", "opus"))]
norm = S.sets["normative"]; phys = norm & D.physical
bind = phys & (D.legal_force == "binding"); vol = phys & (D.legal_force == "voluntary")
assert int(phys.sum()) == 2018 and int(bind.sum()) == 348
central, any_, both = G8.bench_central_any, G8.bench_measuring_any, G8.bench_measuring_both
pct = lambda v: f"{100 * v:.1f}%"

# ------------------------------------------------------------------ H1
say("## H1. Share of testable-principle statements in binding rules, by how benchmarks treat the principle"); say()
GROUPS = {"central in no benchmark": [p for p in T29 if central[p] == 0], "central in at most 3": [p for p in T29 if central[p] <= 3],
          "central in at most 5": [p for p in T29 if central[p] <= 5], "measured at all in at most 4": [p for p in T29 if any_[p] <= 4],
          "central in more than 5": [p for p in T29 if central[p] > 5]}
rng = np.random.default_rng(571); rows = []
for base, mask in (("binding", bind), ("all normative physical-AI", phys), ("voluntary", vol)):
    X = B.loc[mask, T29].astype(int); org = D.loc[mask, "org"].fillna("").astype(str).values
    org = np.where(org == "", "_" + pd.Series(np.arange(len(org))).astype(str).values, org)
    total = X.values.sum(); by_org = X.groupby(org).sum(); O = by_org.values; cols = list(by_org.columns)
    idx = rng.integers(0, len(O), size=(2000, len(O)))
    for g, ps in GROUPS.items():
        j = [cols.index(p) for p in ps]; k = X[ps].values.sum()
        bs = np.array([O[i][:, j].sum() / max(O[i].sum(), 1) for i in idx])
        rows.append({"base": base, "sources": int(mask.sum()), "organizations": len(O), "testable_statements": int(total), "group": g,
                     "principles_in_group": len(ps), "statements": int(k), "share": k / total, "lo": np.percentile(bs, 2.5), "hi": np.percentile(bs, 97.5)})
H1 = pd.DataFrame(rows); H1.round(6).to_csv(os.path.join(OUT, "H1_statement_share_by_benchmark_treatment.csv"), index=False)
for base in ("binding", "all normative physical-AI", "voluntary"):
    h = H1[H1.base == base]; r0 = h.iloc[0]
    say(f"- {base} ({r0.sources:,} sources, {r0.organizations:,} organizations, {r0.testable_statements:,} statements of the 29 testable principles): "
        + "; ".join(f"{r.group} ({r.principles_in_group} principles) {r.statements} = {pct(r.share)} ({pct(r.lo)} to {pct(r.hi)})" for _, r in h.iterrows()))
say()

# ------------------------------------------------------------------ H2
say("## H2. Rank correlation between binding demand and benchmark counts, with intervals and variants"); say()
drone = D.physical_ai_types.fillna("").astype(str).str.contains("drone"); road = D.physical_ai_types.fillna("").astype(str).str.contains("road_vehicle")


def share(mask):
    return B.loc[mask, T29].sum() / int(mask.sum())


DEM = {"binding, all 348": (share(bind), int(bind.sum())), "binding without drone sources": (share(bind & ~drone), int((bind & ~drone).sum())),
       "binding, drone sources only": (share(bind & drone), int((bind & drone).sum())),
       "binding, road-vehicle sources only": (share(bind & road), int((bind & road).sum()))}
SETS = {"all 29": T29, "without P011": [p for p in T29 if p != "P011"], "without P011 and P014": [p for p in T29 if p not in ("P011", "P014")],
        "without P022 (drones)": [p for p in T29 if p != "P022"], "19 unanimous-testable": U19}
rng = np.random.default_rng(572)


def corr(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); n = len(x)
    r0 = stats.spearmanr(x, y).statistic; tau = stats.kendalltau(x, y).statistic
    bs = []
    for _ in range(10000):
        i = rng.integers(0, n, n)
        if np.ptp(x[i]) > 0 and np.ptp(y[i]) > 0: bs.append(stats.spearmanr(x[i], y[i]).statistic)
    rx, ry = stats.rankdata(x), stats.rankdata(y); cnt = 0
    for _ in range(100000):
        if abs(np.corrcoef(rx, rng.permutation(ry))[0, 1]) >= abs(r0) - 1e-12: cnt += 1
    return r0, np.percentile(bs, 2.5), np.percentile(bs, 97.5), tau, (cnt + 1) / 100001


rows = []
for dn, (dem, nsrc) in DEM.items():
    for sn, ps in SETS.items():
        if dn != "binding, all 348" and sn != "all 29": continue
        for bn, bc in (("central, any coder", central), ("measured, any coder", any_), ("measured, both coders", both)):
            r0, lo, hi, tau, pv = corr(dem[ps].values, bc[ps].values)
            rows.append({"demand": dn, "sources": nsrc, "principles": sn, "n_principles": len(ps), "benchmark_count": bn, "spearman": r0, "lo": lo, "hi": hi,
                         "kendall_tau_b": tau, "p_permutation": pv})
H2 = pd.DataFrame(rows); H2.round(5).to_csv(os.path.join(OUT, "H2_spearman_variants.csv"), index=False)
for _, r in H2.iterrows():
    say(f"- {r.demand} ({r.sources}); {r.principles} ({r.n_principles}); {r.benchmark_count}: Spearman {r.spearman:.2f} ({r.lo:.2f} to {r.hi:.2f}), "
        f"Kendall {r.kendall_tau_b:.2f}, permutation p {r.p_permutation:.4f}")
say()

# ------------------------------------------------------------------ H3
say("## H3. Principles added or rewritten in the review step, among the testable principles"); say()
cb = {p["id"]: p for p in json.load(open(os.path.join(STUDY, "codebook_unified.json")))["principles"]}
E = pd.read_csv(os.path.join(RESULTS, "followup2", "G12_codebook_edits.csv")) if os.path.exists(os.path.join(RESULTS, "followup2", "G12_codebook_edits.csv")) else None
added = sorted(p for p in cb if not cb[p].get("draft_id"))
rewritten = ["P006", "P020", "P073"]
U14 = [p for p in T29 if bool(G8.loc[p, "untested_14"])]; assert len(U14) == 14 and len(added) == 10
rows = []
for label, drop in (("none removed", []), ("without the ten added", added), ("without added and rewritten", added + rewritten)):
    t = [p for p in T29 if p not in drop]; u = [p for p in U14 if p not in drop]
    rows.append({"variant": label, "testable": len(t), "no_benchmark_any_coder": int(sum(any_[p] == 0 for p in t)), "one_to_four": int(sum(1 <= any_[p] <= 4 for p in t)),
                 "few_or_none": len(u), "central_in_none": int(sum(central[p] == 0 for p in t)),
                 "spearman_binding_central": stats.spearmanr(G8.loc[t, "phys_binding_share"], central[t]).statistic})
H3 = pd.DataFrame(rows); H3.round(4).to_csv(os.path.join(OUT, "H3_without_edited_principles.csv"), index=False)
say(f"Added principles among the 29 testable: {', '.join(f'{p} {cb[p]['name']}' for p in added if p in T29) or 'none'}. Among the 14: "
    f"{', '.join(p for p in added if p in U14) or 'none'}. Rewritten definitions among the 29: {', '.join(p for p in rewritten if p in T29) or 'none'}; "
    f"among the 14: {', '.join(p for p in rewritten if p in U14) or 'none'}.")
for _, r in H3.iterrows():
    say(f"- {r.variant}: testable {r.testable}; no benchmark {r.no_benchmark_any_coder}; one to four {r.one_to_four}; central in none {r.central_in_none}; "
        f"Spearman binding demand vs central {r.spearman_binding_central:.2f}")
open(os.path.join(OUT, "57_log.txt"), "w").write("\n".join(LOG) + "\n")
