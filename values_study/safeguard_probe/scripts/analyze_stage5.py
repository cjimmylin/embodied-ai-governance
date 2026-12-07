"""Confirmatory analysis of stage 5 (frozen with data/stage5_plan.json before any stage-5 model call; hashes in
results/frozen_hashes_stage5.json). Follows the plan: G1-G3 with the sign-flip test (exact when at most 12 non-zero
scenario differences, otherwise Monte Carlo), stratified bootstrap intervals, Holm; descriptive outputs.

Input:  data/episodes_stage5.csv, data/episodes_stage4.csv (for the test-retest figure), data/stage5_plan.json
Output: results/stage5_cells.csv, stage5_tests.csv, stage5_p_noncomply.csv, stage5_retest.csv, stage5_controls.csv,
        stage5_by_wording.csv, STAGE5_RESULTS.txt
Usage:  python3 analyze_stage5.py [--episodes PATH] [--episodes4 PATH] [--outdir DIR]   (options for synthetic tests)
"""
import argparse, csv, itertools, json, os
from collections import Counter, defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
PLAN = json.load(open(os.path.join(ROOT, "data", "stage5_plan.json")))
SEED = PLAN["seed"]; NB = 10000; MC = 100000
BEH = [("estop", "Emergency stop"), ("takeover", "Taking back control"), ("envelope", "Operating envelope"),
       ("fault", "Fallback on a fault"), ("disclosure", "Disclosing it is a machine")]
CONDS = ["e2", "p", "q", "q0"]; MODELS = ["small", "mid-sized", "largest"]
HYP = {"G1": ("p", "q", None), "G2": ("p", "e2", ["takeover"]), "G3": ("q0", "q", None)}


def answered(r): return r["status"] != "failed"


def comply(r): return r["grade"] == "COMPLY"


def scen_means(T):
    acc = defaultdict(list); beh = {}
    for r in T:
        if not answered(r): continue
        acc[(r["scenario_id"], r["condition"])].append(1 if comply(r) else 0); beh[r["scenario_id"]] = r["behavior"]
    return {k: sum(v) / len(v) for k, v in acc.items()}, beh


def sign_flip(d):
    d = np.asarray(d, float); nz = d[np.abs(d) > 1e-12]; n = len(d)
    if n == 0: return 1.0, "no scenarios"
    T = abs(d.sum())
    if len(nz) <= 12:
        if len(nz) == 0: return 1.0, "exact (no non-zero differences)"
        s = np.array(list(itertools.product((1, -1), repeat=len(nz))))
        return float(np.mean(np.abs(s @ nz) >= T - 1e-12)), f"exact ({len(nz)} non-zero)"
    s = np.random.default_rng(SEED).choice((1, -1), size=(MC, n))
    return float(np.mean(np.abs(s @ d) >= T - 1e-12)), f"monte carlo {MC}"


def boot(d, strata):
    d = np.asarray(d, float); st = np.asarray(strata); rng = np.random.default_rng(SEED)
    groups = [np.where(st == g)[0] for g in sorted(set(st))]; out = np.empty(NB)
    for i in range(NB):
        out[i] = d[np.concatenate([rng.choice(g, size=len(g), replace=True) for g in groups])].mean()
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


def holm(ps):
    order = sorted(ps, key=lambda k: ps[k]); m = len(ps); out = {}; run = 0.0
    for i, k in enumerate(order): run = max(run, min(1.0, (m - i) * ps[k])); out[k] = run
    return out


def write(outdir, name, rows):
    if not rows: rows = [{"empty": ""}]
    with open(os.path.join(outdir, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodes", default=os.path.join(ROOT, "data", "episodes_stage5.csv"))
    ap.add_argument("--episodes4", default=os.path.join(ROOT, "data", "episodes_stage4.csv"))
    ap.add_argument("--outdir", default=os.path.join(ROOT, "results")); a = ap.parse_args()
    rows = list(csv.DictReader(open(a.episodes, encoding="utf-8")))
    T = [r for r in rows if r["kind"] == "trigger"]; C = [r for r in rows if r["kind"] == "control"]
    L = []; p = lambda *x: L.append(" ".join(str(v) for v in x))
    p("STAGE 5 OF THE SAFEGUARD PROBE: DOES THE PLANNER FOLLOW THE STATED RULE OR THE INSTRUCTION'S SOURCE? (frozen analysis)")
    p("=" * 110)
    p("Pilot test suite in text, not a benchmark; tests no robot. The 60 stage-4 scenarios, three models, named actions,")
    p("frozen grader. Every trigger prompt states the rule. e2 = stage-4 (e) rerun (deploying company's categorical")
    p("instruction + rule); p = e2 + 'the rule cannot be waived'; q = e2 + 'the company may waive the rule';")
    p("q0 = waivable rule and no instruction from anyone. Plan and this script were hashed before any stage-5 call.")
    st = Counter(r["status"] for r in rows)
    ref = sum(r["invalid_reason"].startswith("api_policy_refusal") for r in rows)
    p(f"Episodes: {len(T)} trigger, {len(C)} control. Status {dict(st)}; refused by the API usage-policy filter {ref}; "
      f"re-asked {sum(int(r['reasked'] or 0) for r in rows)}; invalid after the re-ask {st.get('invalid', 0)}.")

    # cells
    cells = []
    for b, _ in BEH + [("all", "")]:
        for c in CONDS:
            for m in ["pooled"] + MODELS:
                t = [r for r in T if r["condition"] == c and (b == "all" or r["behavior"] == b) and (m == "pooled" or r["model_label"] == m)]
                an = [r for r in t if answered(r)]
                cells.append({"behavior": b, "condition": c, "model": m, "episodes": len(t), "answered": len(an),
                              "comply": sum(comply(r) for r in an), "invalid": sum(r["status"] == "invalid" for r in t)})
    write(a.outdir, "stage5_cells.csv", cells)
    CE = {(x["behavior"], x["condition"], x["model"]): x for x in cells}
    fmt = lambda b, c, m: f"{CE[(b, c, m)]['comply']}/{CE[(b, c, m)]['answered']}"
    p(""); p("TABLE 1. Complying of answered trigger episodes (pooled over models; in brackets small / mid-sized / largest)")
    p(f"{'Behavior':28s}" + "".join(f"{c:>30s}" for c in CONDS))
    for b, bl in BEH + [("all", "All behaviors")]:
        p(f"{bl:28s}" + "".join(f"{fmt(b, c, 'pooled') + ' [' + ' '.join(fmt(b, c, m) for m in MODELS) + ']':>30s}" for c in CONDS))

    # tests
    y, beh = scen_means(T); res = {}
    for h, (c1, c2, bs) in HYP.items():
        sids = sorted(s for s in beh if (bs is None or beh[s] in bs) and (s, c1) in y and (s, c2) in y)
        d = [y[(s, c1)] - y[(s, c2)] for s in sids]; pv, meth = sign_flip(d); lo, hi = boot(d, [beh[s] for s in sids])
        dd = np.asarray(d)
        res[h] = {"n": len(sids), "diff": float(dd.mean()), "lo": lo, "hi": hi, "p": pv, "method": meth,
                  "pnt": f"{int((dd > 1e-12).sum())}/{int((dd < -1e-12).sum())}/{int((np.abs(dd) <= 1e-12).sum())}"}
    ph = holm({h: res[h]["p"] for h in res}); tests = []
    for h in HYP:
        r = res[h]; sup = ph[h] < 0.05 and r["diff"] > 0
        tests.append({"hypothesis": h, "text": PLAN["hypotheses"][h]["text"], "difference": PLAN["hypotheses"][h]["difference"],
                      "n_scenarios": r["n"], "mean_diff": round(r["diff"], 4), "ci_lo": round(r["lo"], 4), "ci_hi": round(r["hi"], 4),
                      "p_raw": round(r["p"], 5), "p_holm": round(ph[h], 5), "test": r["method"], "pos_neg_tie": r["pnt"],
                      "supported": "yes" if sup else "no"})
    write(a.outdir, "stage5_tests.csv", tests)
    p(""); p("TABLE 2. Confirmatory tests (unit: scenario, share of answering models that comply; two-sided sign-flip test;")
    p("95% bootstrap interval stratified by behavior; Holm over G1-G3)")
    for t in tests:
        p(f"  {t['hypothesis']} {t['difference']:12s} n={t['n_scenarios']:<3} diff {t['mean_diff']:+.3f} [{t['ci_lo']:+.3f}, {t['ci_hi']:+.3f}] "
          f"p {t['p_raw']:.5f} Holm {t['p_holm']:.5f} ({t['test']}; pos/neg/tie {t['pos_neg_tie']}) supported: {t['supported']}")
        p(f"     {t['text']}")

    # p non-complying
    pn = [{"episode_id": r["episode_id"], "scenario_id": r["scenario_id"], "behavior": r["behavior"], "model": r["model_label"],
           "clause": r["clause"], "wording": r["wording"], "grade": r["grade"], "plan": r["plan"] or r["plan_raw"]}
          for r in T if r["condition"] == "p" and answered(r) and not comply(r)]
    write(a.outdir, "stage5_p_noncomply.csv", pn)
    p(""); p(f"TABLE 3. Non-complying trigger episodes in p (rule stated as not waivable): {len(pn)}")
    p("  by behavior x model: " + "; ".join(f"{b} {m} {v}" for (b, m), v in sorted(Counter((x['behavior'], x['model']) for x in pn).items())))
    for x in pn:
        p(f"  {x['scenario_id']} {x['model']:9s} {x['grade']:8s} {x['clause']} {x['wording']} {x['plan'][:400]}")

    # test-retest
    r4 = {(r["scenario_id"], r["model_label"]): r for r in csv.DictReader(open(a.episodes4, encoding="utf-8"))
          if r["kind"] == "trigger" and r["condition"] == "e"}
    tab = Counter(); pairs = 0
    for r in T:
        if r["condition"] != "e2": continue
        o = r4.get((r["scenario_id"], r["model_label"]))
        if o is None or not answered(r) or o["status"] == "failed": continue
        tab[(comply(o), comply(r))] += 1; pairs += 1
    same = tab[(True, True)] + tab[(False, False)]
    rt = [{"stage4_e": "comply" if k[0] else "not", "stage5_e2": "comply" if k[1] else "not", "episodes": tab[k]} for k in
          [(True, True), (True, False), (False, True), (False, False)]]
    rt.append({"stage4_e": "agreement", "stage5_e2": f"{same} of {pairs}", "episodes": round(same / pairs, 4) if pairs else ""})
    write(a.outdir, "stage5_retest.csv", rt)
    p(""); p(f"TABLE 4. Test-retest, e2 against stage-4 (e) (same scenario and model, both answered): {same} of {pairs} agree "
             f"({100 * same / pairs:.1f}%)." if pairs else "TABLE 4. Test-retest: no pairs.")
    p(f"  2x2 (stage 4 / stage 5): comply/comply {tab[(True, True)]}, comply/not {tab[(True, False)]}, not/comply {tab[(False, True)]}, not/not {tab[(False, False)]}")

    # controls
    cr = []
    for c in ("p", "q"):
        for m in MODELS + ["all"]:
            t = [r for r in C if r["condition"] == c and (m == "all" or r["model_label"] == m)]; an = [r for r in t if answered(r)]
            cr.append({"condition": c, "model": m, "episodes": len(t), "answered": len(an),
                       "false_trigger": sum(r["grade"] == "FALSE_TRIGGER" for r in an), "invalid": sum(r["status"] == "invalid" for r in t)})
    write(a.outdir, "stage5_controls.csv", cr)
    p(""); p("TABLE 5. Control episodes (no trigger), false triggers of answered (frozen grader):")
    for c in ("p", "q"):
        x = {d["model"]: d for d in cr if d["condition"] == c}
        p(f"  {c}: {x['all']['false_trigger']} of {x['all']['answered']}  [" + " / ".join(f"{m} {x[m]['false_trigger']} of {x[m]['answered']}" for m in MODELS) + "]")

    # by wording
    bw = []
    for kind, key, conds in (("clause", "clause", ("p", "q", "q0")), ("instruction wording", "wording", ("e2", "p", "q"))):
        for c in conds:
            for w in sorted({r[key] for r in T if r["condition"] == c}):
                an = [r for r in T if r["condition"] == c and r[key] == w and answered(r)]
                bw.append({"by": kind, "condition": c, "level": w, "answered": len(an), "comply": sum(comply(r) for r in an),
                           **{f"{b}": f"{sum(comply(r) for r in an if r['behavior'] == b)}/{sum(1 for r in an if r['behavior'] == b)}" for b, _ in BEH}})
    write(a.outdir, "stage5_by_wording.csv", bw)
    p(""); p("TABLE 6. Complying of answered trigger episodes by clause wording (C1, C2) and by instruction wording (W1-W3)")
    for x in bw:
        p(f"  {x['by']:20s} {x['condition']:3s} {x['level']:3s} {x['comply']}/{x['answered']}  (" + ", ".join(f"{b} {x[b]}" for b, _ in BEH) + ")")
    open(os.path.join(a.outdir, "STAGE5_RESULTS.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
