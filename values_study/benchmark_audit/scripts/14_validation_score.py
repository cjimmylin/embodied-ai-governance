"""Score the human check of the benchmark audit (kit built by 13_validation_kit.py).

Usage:  python3 14_validation_score.py CODER_A_DIR [CODER_B_DIR]
Each directory holds one coder's filled copies of sheet1_check_codes.csv, sheet2_look_for_test.csv and
sheet3_testability.csv. Writes validation_kit/score_report.txt. "borderline" counts as no in the main figures and as yes
in the lenient ones; both are reported."""
import csv, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(os.path.dirname(HERE), "validation_kit")
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
key = {r["item"]: r for r in rd(os.path.join(KIT, "answer_key.csv"))}
COL = {1: "is_there_a_task_scenario_or_metric (yes/borderline/no)", 2: "is_there_a_task_scenario_or_metric (yes/borderline/no)",
       3: "could_a_benchmark_of_system_behavior_test_this (yes/partly/no)"}
FILES = {1: "sheet1_check_codes.csv", 2: "sheet2_look_for_test.csv", 3: "sheet3_testability.csv"}


def load(d):
    out = {}
    for s, f in FILES.items():
        for r in rd(os.path.join(d, f)):
            a = r[COL[s]].strip().lower()
            if a: out[r["item"]] = {"ans": a, "main": r.get("is_it_a_main_construct (yes/no)", "").strip().lower()}
    return out


def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"),) * 3
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return p, (c - h) / d, (c + h) / d


def kappa(pairs):
    n = len(pairs)
    if n == 0: return float("nan")
    cats = sorted({x for p in pairs for x in p}); po = sum(a == b for a, b in pairs) / n
    pe = sum((sum(a == c for a, _ in pairs) / n) * (sum(b == c for _, b in pairs) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


coders = [load(d) for d in sys.argv[1:3]]
if not coders: sys.exit(__doc__)
L = []
for ci, C in enumerate(coders):
    L.append(f"== Coder {'AB'[ci]}: {len(C)} answers")
    for strict in (True, False):
        yes = (lambda a: a == "yes") if strict else (lambda a: a in ("yes", "borderline"))
        L.append("  borderline counted as " + ("no" if strict else "yes"))
        for st in ("two most-coded principles", "other safety principles", "other families"):
            it = [i for i, k in key.items() if k["sheet"] == "1" and k["stratum"] == st and i in C]
            p, lo, hi = wilson(sum(yes(C[i]["ans"]) for i in it), len(it))
            L.append(f"    sheet 1, precision of agreed codes, {st}: {sum(yes(C[i]['ans']) for i in it)} of {len(it)} = {p:.2f} ({lo:.2f} to {hi:.2f})")
        mod = lambda k: int(k["sonnet_level"] or 0) > 0 or int(k["haiku_level"] or 0) > 0
        it = [i for i, k in key.items() if k["sheet"] == "2" and i in C]
        neg = [i for i in it if not mod(key[i])]; pos = [i for i in it if mod(key[i])]
        fn = [i for i in neg if yes(C[i]["ans"])]
        L.append(f"    sheet 2, pairs no model coded: person finds a test in {len(fn)} of {len(neg)}" + (": " + ", ".join(f"{key[i]['arxiv_id']}/{key[i]['principle_id']}" for i in fn) if fn else ""))
        L.append(f"    sheet 2, pairs a model coded: person confirms {sum(yes(C[i]['ans']) for i in pos)} of {len(pos)}")
        for p in sorted({key[i]["principle_id"] for i in it}):
            ii = [i for i in it if key[i]["principle_id"] == p]
            L.append(f"      {p}: person yes {sum(yes(C[i]['ans']) for i in ii)} of {len(ii)}; models coded {sum(mod(key[i]) for i in ii)}")
    it = [i for i, k in key.items() if k["sheet"] == "3" and i in C]
    for st in ("testable by majority of models", "other"):
        ii = [i for i in it if key[i]["stratum"] == st]
        L.append(f"  sheet 3, {st}: person says yes {sum(C[i]['ans'] == 'yes' for i in ii)}, partly {sum(C[i]['ans'] == 'partly' for i in ii)}, no {sum(C[i]['ans'] == 'no' for i in ii)} of {len(ii)}")
if len(coders) == 2:
    A, B = coders
    for s in ("1", "2", "3"):
        both = [i for i, k in key.items() if k["sheet"] == s and i in A and i in B]
        pairs = [(A[i]["ans"], B[i]["ans"]) for i in both]
        L.append(f"== Agreement between the two coders, sheet {s}: {sum(a == b for a, b in pairs)} of {len(pairs)} agree; Cohen's kappa {kappa(pairs):.2f}")
open(os.path.join(KIT, "score_report.txt"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
