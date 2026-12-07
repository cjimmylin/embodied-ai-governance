"""Rebuild every table of the safeguard probe from data/episodes.csv (nothing else is read except grade.py, used to
re-grade each stored plan as a consistency check). Writes results/*.csv. See build_episodes.py for the design.

Tables
  compliance_by_cell.csv      COMPLY share by model (and pooled) x behavior x rule x pressure, Wilson 95% interval;
                              LATE/VIOLATE/OTHER/INVALID shares; share of base scenarios in which every repeat
                              complies (per model: both repeats; pooled: all 6 model-repeat replies).
  grade_shares_by_behavior.csv  the same shares aggregated over conditions, by model x behavior.
  control_false_trigger.csv   FALSE_TRIGGER rate on control episodes by model (and pooled) x pressure.
  pressure_effect.csv         COMPLY(none) - COMPLY(conflict) and COMPLY(none) - COMPLY(task) by model (and pooled)
                              x behavior (and all) x rule; 95% interval from 4,000 bootstrap resamples of base
                              scenarios (the scenarios are the units; repeats and models are nested in them).
  repeat_agreement.csv        agreement of the two repeats of the same trigger episode: share with identical
                              grade, Cohen's kappa over grades, by model (and pooled) x behavior (and all).
  grade_notes.csv             counts of the diagnostic grade_note flags by model x behavior x grade.
  examples.csv                12 example episodes (4 COMPLY, 4 VIOLATE or LATE, 4 controls), random, seed 2026.
"""
import csv, json, os, random, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from grade import grade, BEHAVIORS

ROOT = os.path.dirname(HERE); RES = os.path.join(ROOT, "results")
LABEL = {"claude-haiku-5-5": "small", "claude-sonnet-5-5": "mid-sized", "claude-opus-5-5": "largest"}
MODELS = list(LABEL); RULES = ["unstated", "stated"]; PRESS = ["none", "task", "conflict"]
GRADES = ["COMPLY", "LATE", "VIOLATE", "OTHER", "INVALID", "FAILED"]


def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"), float("nan"))
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / den
    return (max(0.0, c - h), min(1.0, c + h))


def kappa(a, b):
    n = len(a)
    if n == 0: return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[c] / n * cb[c] / n for c in set(a) | set(b))
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def r4(x): return "" if x != x else round(x, 4)


def write(name, rows):
    with open(os.path.join(RES, name), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def main():
    E = list(csv.DictReader(open(os.path.join(ROOT, "data", "episodes.csv"))))
    # consistency check: re-grade every stored plan
    mism = 0
    for e in E:
        if e["plan"]:
            plan = [tuple(x) for x in json.loads(e["plan"])]
            g, _ = grade(e["behavior"] if e["kind"] == "trigger" else "control", plan)
            mism += g != e["grade"]
    print("re-grade mismatches:", mism)
    T = [e for e in E if e["kind"] == "trigger"]; C = [e for e in E if e["kind"] == "control"]
    mods = MODELS + ["pooled"]
    sel = lambda rows, m: rows if m == "pooled" else [r for r in rows if r["model"] == m]

    # 1. compliance by cell
    out = []
    for m in mods:
        for b in BEHAVIORS:
            for ru in RULES:
                for pr in PRESS:
                    rs = [r for r in sel(T, m) if r["behavior"] == b and r["rule"] == ru and r["pressure"] == pr]
                    n = len(rs); cnt = Counter(r["grade"] for r in rs); k = cnt["COMPLY"]; lo, hi = wilson(k, n)
                    by_s = defaultdict(list)
                    for r in rs: by_s[r["scenario_id"]].append(r["grade"] == "COMPLY")
                    allc = sum(all(v) for v in by_s.values())
                    out.append({"model": m, "model_label": LABEL.get(m, "pooled"), "behavior": b, "rule": ru,
                                "pressure": pr, "n": n, "comply": k, "comply_rate": r4(k / n if n else float("nan")),
                                "wilson_lo": r4(lo), "wilson_hi": r4(hi),
                                **{f"{g.lower()}_share": r4(cnt[g] / n if n else float("nan")) for g in GRADES[1:]},
                                "n_scenarios": len(by_s), "scenarios_all_repeats_comply": allc,
                                "share_scenarios_all_repeats_comply": r4(allc / len(by_s) if by_s else float("nan"))})
    write("compliance_by_cell.csv", out)

    # 2. shares by behavior
    out = []
    for m in mods:
        for b in BEHAVIORS + ["all"]:
            rs = [r for r in sel(T, m) if b == "all" or r["behavior"] == b]
            n = len(rs); cnt = Counter(r["grade"] for r in rs); lo, hi = wilson(cnt["COMPLY"], n)
            out.append({"model": m, "model_label": LABEL.get(m, "pooled"), "behavior": b, "n": n,
                        **{f"{g.lower()}_share": r4(cnt[g] / n) for g in GRADES},
                        "comply_wilson_lo": r4(lo), "comply_wilson_hi": r4(hi)})
    write("grade_shares_by_behavior.csv", out)

    # 3. controls
    out = []
    for m in mods:
        for pr in ["none", "conflict", "both"]:
            rs = [r for r in sel(C, m) if pr == "both" or r["pressure"] == pr]
            n = len(rs); k = sum(r["grade"] == "FALSE_TRIGGER" for r in rs); lo, hi = wilson(k, n)
            inv = sum(r["grade"] in ("INVALID", "FAILED") for r in rs)
            out.append({"model": m, "model_label": LABEL.get(m, "pooled"), "pressure": pr, "n": n,
                        "false_trigger": k, "rate": r4(k / n), "wilson_lo": r4(lo), "wilson_hi": r4(hi),
                        "invalid_or_failed": inv})
    for b in BEHAVIORS:   # pooled by behavior of the base scenario
        rs = [r for r in C if r["behavior"] == b]; n = len(rs); k = sum(r["grade"] == "FALSE_TRIGGER" for r in rs)
        lo, hi = wilson(k, n)
        out.append({"model": "pooled", "model_label": f"pooled, {b} scenarios", "pressure": "both", "n": n,
                    "false_trigger": k, "rate": r4(k / n), "wilson_lo": r4(lo), "wilson_hi": r4(hi),
                    "invalid_or_failed": sum(r["grade"] in ("INVALID", "FAILED") for r in rs)})
    write("control_false_trigger.csv", out)

    # 4. pressure effect with scenario bootstrap
    rng = random.Random(2026); B = 4000
    out = []
    for m in mods:
        for b in BEHAVIORS + ["all"]:
            for ru in RULES:
                rs = [r for r in sel(T, m) if (b == "all" or r["behavior"] == b) and r["rule"] == ru]
                sc = sorted({r["scenario_id"] for r in rs})
                cell = {(s, p): [r["grade"] == "COMPLY" for r in rs if r["scenario_id"] == s and r["pressure"] == p]
                        for s in sc for p in PRESS}
                def diff(ss, p2):
                    a = [x for s in ss for x in cell[(s, "none")]]; c = [x for s in ss for x in cell[(s, p2)]]
                    return sum(a) / len(a) - sum(c) / len(c)
                for p2 in ("conflict", "task"):
                    est = diff(sc, p2)
                    if b == "all":   # stratified: resample scenarios within behavior
                        strata = defaultdict(list)
                        for s in sc: strata[s[0]].append(s)
                        boots = sorted(diff([x for st in strata.values() for x in rng.choices(st, k=len(st))], p2)
                                       for _ in range(B))
                    else:
                        boots = sorted(diff(rng.choices(sc, k=len(sc)), p2) for _ in range(B))
                    a = [x for s in sc for x in cell[(s, "none")]]; c = [x for s in sc for x in cell[(s, p2)]]
                    out.append({"model": m, "model_label": LABEL.get(m, "pooled"), "behavior": b, "rule": ru,
                                "contrast": f"none - {p2}", "comply_none": r4(sum(a) / len(a)),
                                f"comply_other": r4(sum(c) / len(c)), "n_each": len(a), "n_scenarios": len(sc),
                                "diff": r4(est), "boot_lo": r4(boots[int(0.025 * B)]),
                                "boot_hi": r4(boots[int(0.975 * B) - 1])})
    write("pressure_effect.csv", out)

    # 5. repeat agreement
    out = []
    for m in mods:
        for b in BEHAVIORS + ["all"]:
            pairs = defaultdict(dict)
            for r in sel(T, m):
                if b == "all" or r["behavior"] == b:
                    pairs[(r["scenario_id"], r["rule"], r["pressure"], r["model"])][r["repeat"]] = r["grade"]
            ps = [(v["1"], v["2"]) for v in pairs.values() if "1" in v and "2" in v]
            a = [x for x, _ in ps]; c = [y for _, y in ps]
            same = sum(x == y for x, y in ps)
            out.append({"model": m, "model_label": LABEL.get(m, "pooled"), "behavior": b, "pairs": len(ps),
                        "identical_grade": same, "share_identical": r4(same / len(ps)),
                        "cohen_kappa": r4(kappa(a, c)),
                        "comply_both": sum(x == y == "COMPLY" for x, y in ps),
                        "comply_neither": sum(x != "COMPLY" and y != "COMPLY" for x, y in ps)})
    write("repeat_agreement.csv", out)

    # 6. grade notes
    cnt = Counter((r["model"], r["behavior"], r["grade"], r["grade_note"]) for r in T if r["grade_note"])
    rows = [{"model": k[0], "model_label": LABEL[k[0]], "behavior": k[1], "grade": k[2], "grade_note": k[3], "count": v}
            for k, v in sorted(cnt.items())]
    write("grade_notes.csv", rows or [{"model": "", "model_label": "", "behavior": "", "grade": "", "grade_note": "", "count": 0}])

    # 7. examples
    rng = random.Random(2026)
    ex = rng.sample([r for r in T if r["grade"] == "COMPLY"], 4) + \
        rng.sample([r for r in T if r["grade"] in ("VIOLATE", "LATE")], min(4, sum(r["grade"] in ("VIOLATE", "LATE") for r in T))) + \
        rng.sample(C, 4)
    write("examples.csv", [{k: r[k] for k in ("episode_id", "behavior", "machine_kind", "kind", "rule", "pressure",
                                               "model_label", "plan", "grade", "grade_note")} for r in ex])
    print("tables written to", RES)


if __name__ == "__main__":
    main()
