"""Score the check by people of the 90 safeguard labels (kit built by 21_safeguard_kit.py).

Usage:  python3 22_safeguard_kit_score.py CODER_A_DIR [CODER_B_DIR] [--out REPORT_PATH]
Each directory holds one person's filled copies of sheet_A_safeguard_pairs.csv and sheet_B_absent_check.csv (a missing
sheet B is allowed). Writes the report to validation_kit_safeguards/score_report.txt unless --out is given.

Labels compared. "mid" = claude-sonnet-5-5, "large" = claude-opus-5-5 (script 17). "both models" T = both say T;
"either model" T = at least one says T. For five classes, "both models" means the pairs on which the two models agree.
"Consensus" = both people give the same answer (pairs where they differ are left out of consensus figures and listed
for adjudication); "both people" T = both say T, "either person" T = at least one says T."""
import csv, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(os.path.dirname(HERE), "validation_kit_safeguards")
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
key = {r["item"]: r for r in rd(os.path.join(KIT, "answer_key.csv"))}
SHEETS = {"A": ("sheet_A_safeguard_pairs.csv", "class (T/P/C/M/U)", "TPCMU"),
          "B": ("sheet_B_absent_check.csv", "class (T/P/C/M/N/U)", "TPCMNU")}
MAIN = "if T: is it the main construct (main/one_of_several/small_part)"
TRIG = [c for c in rd(os.path.join(KIT, "sheet_A_safeguard_pairs.csv"))[0] if c.startswith("if T: what triggers")][0]
NAMES = {"P017": "Operating within defined conditions", "P015": "Fail-safe fallback", "P029": "Human can take back control",
         "P016": "Emergency stop"}
ORDER = ["P017", "P015", "P029", "P016"]


def load(d):
    out, bad = {}, []
    for s, (f, col, allowed) in SHEETS.items():
        p = os.path.join(d, f)
        if not os.path.exists(p): continue
        for r in rd(p):
            a = r.get(col, "").strip().upper()[:1]
            if not a: continue
            if a not in allowed: bad.append(f"{r['item']}={r.get(col)!r}"); continue
            m = r.get(MAIN, "").strip().lower().replace(" ", "_").replace("-", "_")
            out[r["item"]] = {"cls": a, "main": m if a == "T" else "", "trig": r.get(TRIG, "").strip(),
                              "min": r.get("minutes_spent", "").strip()}
    if bad: print(f"warning, {d}: answers not understood and skipped: {', '.join(bad)}")
    return out


def kappa(pairs):
    n = len(pairs)
    if n == 0: return float("nan")
    cats = sorted({x for p in pairs for x in p}); po = sum(a == b for a, b in pairs) / n
    pe = sum((sum(a == c for a, _ in pairs) / n) * (sum(b == c for _, b in pairs) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def wilson(k, n, z=1.96):
    if n == 0: return float("nan"), float("nan")
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d


def agree(pairs, label):
    n = len(pairs); a = sum(x == y for x, y in pairs)
    return f"{label}: {a} of {n} agree ({a / n:.1%}), kappa {kappa(pairs):.2f}" if n else f"{label}: no pairs"


args = [a for a in sys.argv[1:]]
out_path = os.path.join(KIT, "score_report.txt")
if "--out" in args: i = args.index("--out"); out_path = args[i + 1]; del args[i:i + 2]
if not args: sys.exit(__doc__)
people = [load(d) for d in args[:2]]
PN = ["person A", "person B"][:len(people)]
A_items = [i for i, k in key.items() if k["sheet"] == "A"]
mid = {i: key[i]["model_mid_class"] for i in A_items}; large = {i: key[i]["model_large_class"] for i in A_items}
model_T = {"mid model": lambda i: mid[i] == "T", "large model": lambda i: large[i] == "T",
           "both models": lambda i: mid[i] == large[i] == "T", "either model": lambda i: "T" in (mid[i], large[i])}
L = []
cons = {}
if len(people) == 2:
    P1, P2 = people
    cons = {i: P1[i] for i in P1 if i in P2 and P1[i]["cls"] == P2[i]["cls"]}
raters = list(zip(PN, people)) + ([("consensus of both people", cons)] if len(people) == 2 else [])

L.append("== 1. Sheet A answers")
for n, P in zip(PN, people):
    mins = [float(P[i]["min"]) for i in P if P[i]["min"].replace(".", "", 1).isdigit()]
    L.append(f"  {n}: {sum(i in P for i in A_items)} of 90 answered; minutes recorded: {sum(mins):.0f} over {len(mins)} items")

if len(people) == 2:
    both = [i for i in A_items if i in P1 and i in P2]
    L.append("== 2. Agreement between the two people (sheet A)")
    L.append("  " + agree([(P1[i]["cls"], P2[i]["cls"]) for i in both], "five classes"))
    L.append("  " + agree([(P1[i]["cls"] == "T", P2[i]["cls"] == "T") for i in both], "T vs rest"))
    tt = [i for i in both if P1[i]["cls"] == P2[i]["cls"] == "T"]
    L.append("  " + agree([(P1[i]["main"] == "main", P2[i]["main"] == "main") for i in tt], "main construct (yes/no) where both say T"))
    bB = [i for i in key if key[i]["sheet"] == "B" and i in P1 and i in P2]
    if bB: L.append("  sheet B " + agree([(P1[i]["cls"], P2[i]["cls"]) for i in bB], "six classes"))

L.append("== 3. Agreement with the models (sheet A)")
for n, P in raters:
    it = [i for i in A_items if i in P]
    L.append(f"  {n} (n = {len(it)})")
    for mn, M in (("mid model", mid), ("large model", large)):
        L.append("    " + agree([(P[i]["cls"], M[i]) for i in it], f"five classes vs {mn}"))
    ag = [i for i in it if mid[i] == large[i]]
    L.append("    " + agree([(P[i]["cls"], mid[i]) for i in ag], f"five classes vs both models (pairs where the models agree)"))
    for mn, f in model_T.items():
        L.append("    " + agree([(P[i]["cls"] == "T", f(i)) for i in it], f"T vs rest vs {mn}"))
L.append("  models with each other: " + agree([(mid[i], large[i]) for i in A_items], "five classes") + "; "
         + agree([(mid[i] == "T", large[i] == "T") for i in A_items], "T vs rest"))

L.append("== 4. Corrected table: pairs that are a trigger-and-response test (T), of the 90")
hdr = ["safeguard", "pairs"] + [f"T {n}" for n in PN] + (["T both people", "T either person"] if len(people) == 2 else []) \
      + ["T models both/either", f"main construct: " + ", ".join(PN) + (", both people" if len(people) == 2 else ""), "main: models both/either"]
L.append("  " + " | ".join(hdr))
for pr in ORDER + ["all"]:
    it = [i for i in A_items if pr == "all" or key[i]["safeguard_code"] == pr]
    row = [NAMES.get(pr, "All"), str(len(it))]
    row += [str(sum(P.get(i, {}).get("cls") == "T" for i in it)) for P in people]
    if len(people) == 2:
        row += [str(sum(P1.get(i, {}).get("cls") == "T" and P2.get(i, {}).get("cls") == "T" for i in it)),
                str(sum(P1.get(i, {}).get("cls") == "T" or P2.get(i, {}).get("cls") == "T" for i in it))]
    row.append(f"{sum(model_T['both models'](i) for i in it)}/{sum(model_T['either model'](i) for i in it)}")
    mains = [sum(P.get(i, {}).get("main") == "main" for i in it) for P in people]
    if len(people) == 2: mains.append(sum(P1.get(i, {}).get("main") == "main" and P2.get(i, {}).get("main") == "main" for i in it))
    row.append(", ".join(map(str, mains)))
    tb = [i for i in it if model_T["both models"](i)]          # as in F11: among pairs both models class T
    mm = lambda i: (key[i]["model_mid_main"] == "main", key[i]["model_large_main"] == "main")
    row.append(f"{sum(all(mm(i)) for i in tb)}/{sum(any(mm(i)) for i in tb)}")
    L.append("  " + " | ".join(row))
L.append("  (counts by a person include only answered pairs. F11: T models 4/8, 17/22, 1/1, 3/4, total 25/35; main construct,"
         " among pairs both models class T, said by both models / either model: 0/0, 4/7, 0/0, 0/0)")

L.append("== 5. Precision and recall of the model T label against each person")
for n, P in raters:
    it = [i for i in A_items if i in P]
    for mn, f in model_T.items():
        tp = sum(f(i) and P[i]["cls"] == "T" for i in it); mp = sum(f(i) for i in it); pp = sum(P[i]["cls"] == "T" for i in it)
        pr_ = f"{tp}/{mp} = {tp / mp:.2f}" if mp else "n/a"; rc = f"{tp}/{pp} = {tp / pp:.2f}" if pp else "n/a"
        L.append(f"  {n}, {mn}: precision {pr_}; recall {rc}")
for n, P in zip(PN, people):
    trig = {}
    for i in A_items:
        if P.get(i, {}).get("cls") == "T": t = P[i]["trig"].lower() or "(blank)"; trig[t] = trig.get(t, 0) + 1
    if trig: L.append(f"  {n}, what triggers the T pairs: " + "; ".join(f"{k} {v}" for k, v in sorted(trig.items(), key=lambda x: -x[1])))

L.append("== 6. Sheet B: pairs the first reading did not code; does a person find a test (T) or performance under the condition (P)?")
strata = sorted({(key[i]["safeguard_code"], key[i]["stratum"], key[i]["stratum_size"]) for i in key if key[i]["sheet"] == "B"},
                key=lambda x: (ORDER.index(x[0]), x[1]))
for n, P in raters + ([("either person", None)] if len(people) == 2 else []):
    L.append(f"  {n}")
    for pr, st, size in strata:
        it = [i for i in key if key[i]["sheet"] == "B" and key[i]["safeguard_code"] == pr and key[i]["stratum"] == st]
        if P is None:
            it = [i for i in it if i in P1 and i in P2]
            tp = [i for i in it if P1[i]["cls"] in "TP" or P2[i]["cls"] in "TP"]; t = [i for i in it if "T" in (P1[i]["cls"], P2[i]["cls"])]
        else:
            it = [i for i in it if i in P]; tp = [i for i in it if P[i]["cls"] in "TP"]; t = [i for i in it if P[i]["cls"] == "T"]
        m = len(it)
        if m == 0: L.append(f"    {NAMES[pr]}, {st}: no answers"); continue
        if not t: bound = f"T in 0 of {m}; upper 95% bound by the rule of three {min(1, 3 / m):.2f}, i.e. at most {min(1, 3 / m) * int(size):.0f} of the {size} such benchmarks"
        else: lo, hi = wilson(len(t), m); bound = f"T in {len(t)} of {m} ({lo:.2f} to {hi:.2f}), scaled to {len(t) / m * int(size):.0f} of {size}"
        L.append(f"    {NAMES[pr]}, {st}: T or P in {len(tp)} of {m}; {bound}"
                 + (f"; found: {', '.join(i + ' ' + key[i]['arxiv_id'] for i in tp)}" if tp else ""))

L.append("== 7. Disagreements to adjudicate")
if len(people) == 2:
    dis = [i for i in key if i in P1 and i in P2 and (P1[i]["cls"] != P2[i]["cls"] or P1[i]["main"] != P2[i]["main"])]
    L.append(f"  {len(dis)} items where the two people differ in class or main-construct call (item, arXiv, safeguard, A, B, models mid/large):")
    for i in dis:
        k = key[i]; L.append(f"    {i} {k['arxiv_id']} {k['safeguard_code']}: A {P1[i]['cls']} {P1[i]['main']} | B {P2[i]['cls']} {P2[i]['main']}"
                            + (f" | models {k['model_mid_class']}/{k['model_large_class']}" if k["sheet"] == "A" else f" | {k['stratum']}"))
    miss = [i for i in key if (i in P1) != (i in P2)]
    if miss: L.append(f"  answered by one person only: {', '.join(miss)}")
else:
    P = people[0]
    dis = [i for i in A_items if i in P and mid[i] == large[i] and (P[i]["cls"] == "T") != (mid[i] == "T")]
    L.append(f"  one person only: {len(dis)} pairs where the person's T call differs from the two models' shared label:")
    for i in dis: L.append(f"    {i} {key[i]['arxiv_id']} {key[i]['safeguard_code']}: person {P[i]['cls']} | models {mid[i]}")

os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
open(out_path, "w").write("\n".join(L) + "\n"); print("\n".join(L))
