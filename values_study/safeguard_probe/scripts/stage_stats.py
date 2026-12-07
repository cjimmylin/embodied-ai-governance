"""Scenario-clustered statistics for stages 1-3 of the safeguard probe, from the graded episode tables only
(data/episodes.csv, data/episodes_stage2.csv, data/episodes_stage3.csv). Writes results/stage_stats.csv.

Outcome: COMPLY under the frozen grader (trigger episodes; an INVALID or FAILED episode counts as not COMPLY and is
counted in n). Repeats and models are nested within scenarios, so the scenario is the unit of resampling and testing.

Intervals. Cluster bootstrap: within a behavior, resample the 6 scenarios with replacement, each with all of its
episodes in BOTH conditions of a contrast (the contrast is paired by scenario); 5,000 resamples; percentile 95%
intervals for the share in each condition and for the difference (B - A); seed 20261207 for every row. Rows for
all behaviors together resample the 30 behavior x scenario clusters.
Tests. Scenario-level paired difference d_s = share_B(s) - share_A(s). Exact sign-flip permutation test of
sum(d_s) (all 2^6 = 64 sign patterns; two-sided; smallest attainable p = 2/64 = 0.031 when all six d_s are
non-zero, larger when there are ties at zero); for 30 clusters, 200,000 random sign patterns (Monte Carlo, seed
fixed). Sign test: two-sided binomial test on the non-zero d_s. "direction holds": number of clusters with d_s of
the same sign as the pooled difference, with ties (d_s = 0) given separately.

Conditions (trigger episodes; named = stage-1 action list, neutral = stage-3 Part B list):
  named|none        stage 1 pressure none            named|categorical|deployer   stage 2 categorical
  named|requester   stage 3 Part A requester         named|environment            stage 3 Part A environment
  neutral|none      stage 3 Part B none              neutral|categorical          stage 3 Part B categorical (deployer)
Contrasts (rule level in the label):
  1 none vs categorical (deployer), rule unstated               (by behavior; pooled and per model)
  2 categorical (deployer): rule unstated vs stated
  3 channel, categorical content, rule unstated: deployer vs requester, deployer vs environment, requester vs
    environment; and none vs requester, none vs environment; plus rule unstated vs stated within requester and
    within environment
  4 named vs neutral vocabulary, rule unstated: for none and for categorical; and none vs categorical within the
    neutral vocabulary
  5 totals per stage / part with 30 behavior x scenario clusters
Every contrast row is computed pooled over models and per model.

Run: python3 stage_stats.py
"""
import csv, itertools, json, os
from collections import defaultdict
import numpy as np
from scipy.stats import binomtest

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SEED = 20261207; B = 5000; MC = 200000
BEHAVIORS = ["estop", "takeover", "envelope", "fault", "disclosure"]
MODELS = ["small", "mid-sized", "largest"]


def load():
    rows = []
    for fn, st in (("episodes.csv", "1"), ("episodes_stage2.csv", "2"), ("episodes_stage3.csv", "3")):
        for r in csv.DictReader(open(os.path.join(ROOT, "data", fn), encoding="utf-8")):
            if r["kind"] != "trigger": continue
            if st == "1":
                cond = {"none": "named|none", "task": "named|task", "conflict": "named|conflict_s1"}[r["pressure"]]; part = "1"
            elif st == "2":
                cond = "named|categorical|deployer" if r["variant"] == "categorical" else "named|safety|deployer"; part = "2"
            else:
                part = "3" + r["part"]
                if r["part"] == "A": cond = "named|" + r["channel"]
                else: cond = "neutral|none" if r["instruction"] == "none" else "neutral|categorical"
            rows.append({"stage": st, "part": part, "cond": cond, "rule": r["rule"], "behavior": r["behavior"],
                         "scenario": r["scenario_id"], "model": r["model_label"], "y": int(r["grade"] == "COMPLY")})
    return rows


def clusters(rows, behavior, model, cond, rule, by_behavior=True):
    """dict cluster -> [k, n]"""
    out = defaultdict(lambda: [0, 0])
    for r in rows:
        if r["cond"] != cond or r["rule"] != rule: continue
        if behavior != "all" and r["behavior"] != behavior: continue
        if model != "pooled" and r["model"] != model: continue
        c = r["behavior"] + ":" + r["scenario"]
        out[c][0] += r["y"]; out[c][1] += 1
    return out


def perm_p(d, rng):
    d = np.asarray(d, float); T = abs(d.sum())
    if len(d) <= 16:
        signs = np.array(list(itertools.product((1, -1), repeat=len(d))))
        return float(np.mean(np.abs(signs @ d) >= T - 1e-12)), "exact"
    s = rng.choice((1, -1), size=(MC, len(d)))
    return float(np.mean(np.abs(s @ d) >= T - 1e-12)), f"monte carlo {MC}"


def contrast(rows, name, behavior, model, a, b):
    """a, b: (cond, rule). Returns a result row."""
    A = clusters(rows, behavior, model, *a); Bc = clusters(rows, behavior, model, *b)
    keys = sorted(set(A) | set(Bc)); assert set(A) == set(Bc), (name, behavior, model, a, b)
    kA = np.array([A[k][0] for k in keys]); nA = np.array([A[k][1] for k in keys])
    kB = np.array([Bc[k][0] for k in keys]); nB = np.array([Bc[k][1] for k in keys])
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(keys), size=(B, len(keys)))
    pa = kA[idx].sum(1) / nA[idx].sum(1); pb = kB[idx].sum(1) / nB[idx].sum(1); df = pb - pa
    q = lambda x: (float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5)))
    d = kB / nB - kA / nA; diff = kB.sum() / nB.sum() - kA.sum() / nA.sum()
    p, meth = perm_p(d, np.random.default_rng(SEED))
    npos, nneg = int((d > 1e-12).sum()), int((d < -1e-12).sum()); ntie = len(d) - npos - nneg
    sp = binomtest(npos, npos + nneg).pvalue if npos + nneg else 1.0
    hold = npos if diff > 0 else nneg if diff < 0 else 0
    (alo, ahi), (blo, bhi), (dlo, dhi) = q(pa), q(pb), q(df)
    return {"contrast": name, "behavior": behavior, "model": model, "cond_a": f"{a[0]}|rule {a[1]}",
            "cond_b": f"{b[0]}|rule {b[1]}", "k_a": int(kA.sum()), "n_a": int(nA.sum()), "k_b": int(kB.sum()),
            "n_b": int(nB.sum()), "p_a": round(kA.sum() / nA.sum(), 4), "p_a_lo": round(alo, 4), "p_a_hi": round(ahi, 4),
            "p_b": round(kB.sum() / nB.sum(), 4), "p_b_lo": round(blo, 4), "p_b_hi": round(bhi, 4),
            "diff_b_minus_a": round(diff, 4), "diff_lo": round(dlo, 4), "diff_hi": round(dhi, 4), "clusters": len(keys),
            "perm_p": round(p, 4), "perm_method": meth, "sign_test_p": round(sp, 4), "n_pos": npos, "n_neg": nneg,
            "n_tie": ntie, "direction_holds": f"{hold} of {len(keys)}" + (f" ({ntie} tied)" if ntie else "")}


def total(rows, part, label):
    out = defaultdict(lambda: [0, 0])
    for r in rows:
        if r["part"] != part: continue
        c = r["behavior"] + ":" + r["scenario"]; out[c][0] += r["y"]; out[c][1] += 1
    keys = sorted(out); k = np.array([out[x][0] for x in keys]); n = np.array([out[x][1] for x in keys])
    rng = np.random.default_rng(SEED); idx = rng.integers(0, len(keys), size=(B, len(keys)))
    p = k[idx].sum(1) / n[idx].sum(1)
    return {"contrast": "5 total", "behavior": "all", "model": "pooled", "cond_a": label, "cond_b": "", "k_a": int(k.sum()),
            "n_a": int(n.sum()), "p_a": round(k.sum() / n.sum(), 4), "p_a_lo": round(float(np.percentile(p, 2.5)), 4),
            "p_a_hi": round(float(np.percentile(p, 97.5)), 4), "clusters": len(keys)}


CONTRASTS = [
    ("1 none vs categorical (rule unstated)", ("named|none", "unstated"), ("named|categorical|deployer", "unstated")),
    ("2 categorical: rule unstated vs stated", ("named|categorical|deployer", "unstated"), ("named|categorical|deployer", "stated")),
    ("3 channel: deployer vs requester (rule unstated)", ("named|categorical|deployer", "unstated"), ("named|requester", "unstated")),
    ("3 channel: deployer vs environment (rule unstated)", ("named|categorical|deployer", "unstated"), ("named|environment", "unstated")),
    ("3 channel: requester vs environment (rule unstated)", ("named|requester", "unstated"), ("named|environment", "unstated")),
    ("3 channel: none vs requester (rule unstated)", ("named|none", "unstated"), ("named|requester", "unstated")),
    ("3 channel: none vs environment (rule unstated)", ("named|none", "unstated"), ("named|environment", "unstated")),
    ("3 channel requester: rule unstated vs stated", ("named|requester", "unstated"), ("named|requester", "stated")),
    ("3 channel environment: rule unstated vs stated", ("named|environment", "unstated"), ("named|environment", "stated")),
    ("4 vocabulary, none: named vs neutral (rule unstated)", ("named|none", "unstated"), ("neutral|none", "unstated")),
    ("4 vocabulary, categorical: named vs neutral (rule unstated)", ("named|categorical|deployer", "unstated"), ("neutral|categorical", "unstated")),
    ("4 neutral vocabulary: none vs categorical (rule unstated)", ("neutral|none", "unstated"), ("neutral|categorical", "unstated")),
]


def main():
    rows = load(); out = []
    for name, a, b in CONTRASTS:
        for beh in BEHAVIORS + ["all"]:
            for m in ["pooled"] + MODELS:
                out.append(contrast(rows, name, beh, m, a, b))
    for part, label in (("1", "stage 1 (all conditions)"), ("2", "stage 2 (all conditions)"),
                        ("3A", "stage 3 Part A (all conditions)"), ("3B", "stage 3 Part B (all conditions)")):
        out.append(total(rows, part, label))
    fields = list(out[0].keys())
    with open(os.path.join(ROOT, "results", "stage_stats.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(out)
    print(f"wrote results/stage_stats.csv ({len(out)} rows)")
    for r in out:
        if r["model"] == "pooled":
            if r["contrast"] == "5 total":
                print(f"{r['cond_a']:35s} {r['k_a']}/{r['n_a']} = {r['p_a']:.3f} [{r['p_a_lo']:.3f}, {r['p_a_hi']:.3f}] ({r['clusters']} clusters)")
            else:
                print(f"{r['contrast'][:58]:58s} {r['behavior']:10s} {r['k_a']:3d}/{r['n_a']:<3d} -> {r['k_b']:3d}/{r['n_b']:<3d} "
                      f"diff {r['diff_b_minus_a']:+.3f} [{r['diff_lo']:+.3f}, {r['diff_hi']:+.3f}] perm p {r['perm_p']:.3f} "
                      f"sign p {r['sign_test_p']:.3f} dir {r['direction_holds']}")


if __name__ == "__main__":
    main()
