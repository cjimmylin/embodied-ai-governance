"""Does the kind of rule predict whether embodied-AI benchmarks treat a principle as a main construct?

Reviewers of the draft objected that the grouping "safe outcomes against named safeguards" was made after the benchmark
counts were seen and was not tested. This script replaces the hand-made grouping with a classification made without
sight of any count, and tests it. The idea of the classification is still post hoc (it was written after the pattern
was seen); the labels are not.

Everything below was fixed before the script was first run.

Classification. Regulation scholarship separates rules that state a result to achieve and leave the means open
(performance or outcome standards) from rules that prescribe a particular feature or action (design, specification or
means standards). Each of the 29 behaviorally testable principles is shown to a model with its codebook name,
definition, includes and excludes, and nothing else (no benchmark count, no source count, no family, no codebook
"kind"). The model chooses one class per principle:
  OUTCOME   states a result, level or property to be achieved or a harm to be avoided, and leaves open how;
  FUNCTION  prescribes a particular function, mechanism, interface or action that the machine must have or perform,
            usually on a stated trigger;
  OTHER     neither (mainly about who decides, what an organization must do, or what a machine may be used for).
Three models (small, mid-sized, largest), three calls each with the principles in a different random order (seeds
below). A model's label is its majority over the three orders (ties: OTHER); the final label is the majority of the
three models (ties: OTHER). Agreement: Fleiss' kappa over the three models' labels.

Tests (benchmark counts from results/central_coverage.csv; binding demand from
../../results/followup2/G8_testable_demand_by_base.csv). Units are principles, so the tests are small.
  T1  FUNCTION against OUTCOME: difference in the median number of benchmarks in which the principle is central
      (any coder); two-sided permutation p from 100,000 random relabelings of the principles in the two classes.
  T2  the same for the number of benchmarks that measure the principle at all (any coder), and under the both-coder
      rule.
  T3  T1 restricted to principles stated in at least 5% of binding physical-AI sources.
  T4  pooled share central / measured in each class (sum over principles), with a 95% interval from 10,000 bootstrap
      resamples of principles within class.
  T5  the same four tests with the final label replaced by each single model's label (sensitivity).
Also reported: the mean binding share per class, and the table of principles with labels and counts.

Run:  python3 18_principle_kind.py            (needs the `claude` command line; calls are cached)
"""
import csv, json, os, random, sys
from collections import Counter
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import cached_call, load_codebook, HAIKU, SONNET, OPUS, DATA, RES, VS

MODELS = [("small", HAIKU), ("mid", SONNET), ("largest", OPUS)]
ORDER_SEEDS = [181, 182, 183]
SYSTEM = """You classify governance principles for AI systems and machines by the kind of rule they state.

Regulation scholarship separates rules that state a result to achieve and leave the means open (performance or outcome standards) from rules that prescribe a particular feature or action (design, specification or means standards).

For each principle choose exactly one class:
- OUTCOME: the principle states a result, level or property to be achieved, or a harm to be avoided, and leaves open how the machine or its maker achieves it.
- FUNCTION: the principle prescribes a particular function, mechanism, interface or action that the machine must have or perform, usually on a stated trigger or in a stated situation.
- OTHER: neither fits. The principle is mainly about who decides, about what an organization must do, or about what a machine may or may not be used for.

Judge only from the name and definition given. Return one entry per principle, with the principle's id, the class, and a reason of at most 20 words."""
SCHEMA = {"type": "object", "required": ["labels"], "additionalProperties": False, "properties": {"labels": {"type": "array", "items": {
    "type": "object", "required": ["id", "class", "reason"], "additionalProperties": False,
    "properties": {"id": {"type": "string"}, "class": {"type": "string", "enum": ["OUTCOME", "FUNCTION", "OTHER"]}, "reason": {"type": "string"}}}}}}

rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
cb = {p["id"]: p for p in load_codebook()["principles"]}
cc = {r["principle"]: r for r in rd(os.path.join(RES, "central_coverage.csv"))}
g8 = {r["principle"]: r for r in rd(os.path.join(VS, "results", "followup2", "G8_testable_demand_by_base.csv"))}
T29 = sorted(cc); assert len(T29) == 29 and set(T29) == set(g8)


def majority(labels):
    c = Counter(labels).most_common()
    return c[0][0] if len(c) == 1 or c[0][1] > c[1][1] else "OTHER"


raw, per_model = [], {}
for mname, model in MODELS:
    runs = []
    for seed in ORDER_SEEDS:
        order = T29[:]; random.Random(seed).shuffle(order)
        inp = "\n\n".join(f"id: {p}\nname: {cb[p]['name']}\ndefinition: {cb[p]['definition']}\nincludes: {cb[p].get('includes', '')}\n"
                          f"excludes: {cb[p].get('excludes', '')}" for p in order)
        out = cached_call(model, SYSTEM, SCHEMA, inp, tag=f"principle_kind_{mname}_{seed}")
        lab = {x["id"]: x for x in (out or {}).get("labels", [])}
        assert set(lab) == set(T29), (mname, seed, sorted(set(T29) ^ set(lab)))
        runs.append(lab)
        for p in T29: raw.append({"principle": p, "model": mname, "order_seed": seed, "class": lab[p]["class"], "reason": lab[p]["reason"]})
    per_model[mname] = {p: majority([r[p]["class"] for r in runs]) for p in T29}
final = {p: majority([per_model[m][p] for m, _ in MODELS]) for p in T29}


def fleiss(rows, cats=("OUTCOME", "FUNCTION", "OTHER")):
    n = len(rows[0]); N = len(rows)
    tab = np.array([[r.count(c) for c in cats] for r in rows], float)
    pj = tab.sum(0) / (N * n); Pi = ((tab ** 2).sum(1) - n) / (n * (n - 1))
    return (Pi.mean() - (pj ** 2).sum()) / (1 - (pj ** 2).sum())


kap = fleiss([[per_model[m][p] for m, _ in MODELS] for p in T29])
stab = {m: np.mean([len({x["class"] for x in raw if x["principle"] == p and x["model"] == m}) == 1 for p in T29]) for m, _ in MODELS}

num = lambda p, k: float(cc[p][k])
COLS = {"central_any": "central_any", "measured_any": "level1or2_any", "measured_both": "level1or2_both"}
bind = {p: float(g8[p]["phys_binding_share"]) for p in T29}
rows = [{"principle": p, "name": cb[p]["name"], "codebook_kind": cb[p]["kind"], "final_class": final[p],
         **{f"class_{m}": per_model[m][p] for m, _ in MODELS}, "binding_share": round(bind[p], 4),
         **{k: int(num(p, v)) for k, v in COLS.items()}, "untested_14": g8[p]["untested_14"]} for p in T29]
rows.sort(key=lambda r: -r["binding_share"])
w = csv.DictWriter(open(os.path.join(DATA, "principle_kind.csv"), "w", newline="", encoding="utf-8"), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
w = csv.DictWriter(open(os.path.join(DATA, "principle_kind_raw.csv"), "w", newline="", encoding="utf-8"), fieldnames=list(raw[0])); w.writeheader(); w.writerows(raw)

rng = np.random.default_rng(18)


def tests(label, tag):
    out = []
    F = [p for p in T29 if label[p] == "FUNCTION"]; O = [p for p in T29 if label[p] == "OUTCOME"]; X = [p for p in T29 if label[p] == "OTHER"]

    def perm(fp, op, col):
        a = np.array([num(p, col) for p in fp]); b = np.array([num(p, col) for p in op])
        if len(a) < 2 or len(b) < 2: return float("nan"), float("nan"), float("nan"), float("nan")
        obs = np.median(a) - np.median(b); allv = np.concatenate([a, b]); n = len(a); cnt = 0
        for _ in range(100000):
            s = rng.permutation(allv)
            if abs(np.median(s[:n]) - np.median(s[n:])) >= abs(obs) - 1e-12: cnt += 1
        return float(np.median(a)), float(np.median(b)), float(obs), (cnt + 1) / 100001

    for name, col in COLS.items():
        ma, mb, d, pv = perm(F, O, col)
        out.append({"labels": tag, "test": f"median {name}: FUNCTION vs OUTCOME", "n_function": len(F), "n_outcome": len(O), "n_other": len(X),
                    "function": ma, "outcome": mb, "difference": d, "p_permutation": pv})
    F5 = [p for p in F if bind[p] >= 0.05]; O5 = [p for p in O if bind[p] >= 0.05]
    ma, mb, d, pv = perm(F5, O5, "central_any")
    out.append({"labels": tag, "test": "median central_any, binding share >= 5%: FUNCTION vs OUTCOME", "n_function": len(F5), "n_outcome": len(O5),
                "n_other": sum(1 for p in X if bind[p] >= 0.05), "function": ma, "outcome": mb, "difference": d, "p_permutation": pv})
    for cls, ps in (("FUNCTION", F), ("OUTCOME", O), ("OTHER", X)):
        if not ps: continue
        c = np.array([num(p, "central_any") for p in ps]); m = np.array([num(p, "level1or2_any") for p in ps])
        bs = []
        for _ in range(10000):
            i = rng.integers(0, len(ps), len(ps))
            if m[i].sum() > 0: bs.append(c[i].sum() / m[i].sum())
        out.append({"labels": tag, "test": f"pooled central/measured, {cls}", "n_function": len(F), "n_outcome": len(O), "n_other": len(X),
                    "function": float(c.sum()), "outcome": float(m.sum()), "difference": float(c.sum() / m.sum()) if m.sum() else float("nan"),
                    "p_permutation": float("nan"), "lo": float(np.percentile(bs, 2.5)) if bs else float("nan"), "hi": float(np.percentile(bs, 97.5)) if bs else float("nan"),
                    "mean_binding_share": float(np.mean([bind[p] for p in ps])), "median_central": float(np.median(c)), "median_measured": float(np.median(m))})
    return out


res = tests(final, "majority of three models")
for m, _ in MODELS: res += tests(per_model[m], f"{m} model only")
keys = []
for r in res:
    for k in r:
        if k not in keys: keys.append(k)
w = csv.DictWriter(open(os.path.join(RES, "principle_kind_tests.csv"), "w", newline="", encoding="utf-8"), fieldnames=keys); w.writeheader(); w.writerows(res)
json.dump({"fleiss_kappa_three_models": round(float(kap), 3), "share_of_principles_stable_over_three_orders": {m: round(float(v), 3) for m, v in stab.items()},
           "final_class_counts": dict(Counter(final.values())), "per_model_counts": {m: dict(Counter(per_model[m].values())) for m, _ in MODELS},
           "order_seeds": ORDER_SEEDS}, open(os.path.join(RES, "principle_kind_meta.json"), "w"), indent=1)

print("Fleiss kappa", round(float(kap), 3), "| stable over orders", stab, "| final", Counter(final.values()))
for r in rows: print(r["principle"], r["final_class"].ljust(8), "/".join(r[f"class_{m}"][:3] for m, _ in MODELS), f"{100 * r['binding_share']:5.1f}", str(r["measured_any"]).rjust(4), str(r["central_any"]).rjust(4), r["name"])
for r in res: print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
