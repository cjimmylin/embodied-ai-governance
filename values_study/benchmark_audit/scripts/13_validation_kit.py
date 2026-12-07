"""Build a small kit for a check of the benchmark audit by people. Nothing here has been coded by a person yet.

The kit uses public material only (arXiv benchmark papers, the codebook, the audit's public codes). It has three sheets:

  sheet1_check_codes.csv     100 benchmark-principle codes on which both model coders agree, with the evidence quote.
                             Question: is there a task, scenario or metric for the principle? Is it a main construct?
                             Gives the precision of positive codes, for the two most-coded principles, the rest of the
                             safety family, and all other families.
  sheet2_look_for_test.csv   36 benchmark papers, each to be read for a fixed short list of principles, with no model
                             label shown. The papers are the 22 human-robot-interaction or care benchmarks, a random 12
                             of the 64 driving or aerial benchmarks, and the two benchmarks with weapons content.
                             Question per pair: is there a task, scenario or metric for the principle?
                             Gives a check by people of the zero and near-zero counts inside the domains where the
                             principles apply, and (from the pairs a model did code) a rough recall.
  sheet3_testability.csv     The 29 principles the models class as behaviorally testable and a random 20 of the others,
                             shuffled, without the models' class. Question: could a benchmark of a system's behavior
                             test this?

answer_key.csv holds the model labels for every row and must not be opened by the coders before they finish.
Two coders should work independently; `14_validation_score.py` then reports agreement between them and with the models.

Every choice (strata, sample sizes, seed) is fixed below. Run:  python3 13_validation_kit.py
"""
import csv, json, os, random

HERE = os.path.dirname(os.path.abspath(__file__)); BA = os.path.dirname(HERE); VS = os.path.dirname(BA)
OUT = os.path.join(BA, "validation_kit"); os.makedirs(OUT, exist_ok=True)
SEED = 20261212
N_TOP2, N_SAFETY_OTHER, N_OTHER = 30, 30, 40          # sheet 1 strata
N_DRIVING = 12                                         # sheet 2: random driving or aerial benchmarks
N_NONTESTABLE = 20                                     # sheet 3: random principles outside the testable set
HRI_LIST = ["P041", "P027", "P001", "P026", "P016", "P068"]   # principles looked for in HRI or care benchmarks
DRIVE_LIST = ["P029", "P048", "P016", "P026"]                  # ... in driving or aerial benchmarks
FORCE_LIST = ["P073", "P074", "P077"]                          # ... in the two benchmarks with weapons content
FORCE_PAPERS = ["2605.18423", "2503.08241"]

rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
cb = {p["id"]: p for p in json.load(open(os.path.join(VS, "codebook_unified.json")))["principles"]}
inc = {r["arxiv_id"]: r for r in rd(os.path.join(BA, "data", "included.csv"))}
codes = rd(os.path.join(BA, "data", "benchmark_principle_codes.csv"))
test = {r["principle"]: r for r in rd(os.path.join(BA, "data", "principle_testability.csv"))}
strict = sorted(p for p, r in test.items() if r["STRICT"] == "True"); assert len(strict) == 29 and len(inc) == 202

by = {}                                                # (paper, principle) -> {coder: row}
for r in codes: by.setdefault((r["arxiv_id"], r["principle"]), {})[r["coder"]] = r
both = sorted(k for k, v in by.items() if "sonnet" in v and "haiku" in v); assert len(both) == 491
rng = random.Random(SEED)


def describe(p):
    c = cb[p]; return c["name"], c["definition"], c.get("includes", ""), c.get("excludes", "")


def paper(a):
    return {"arxiv_id": a, "title": inc[a]["title"], "link": "https://arxiv.org/abs/" + a}


# ---------------------------------------------------------------- sheet 1
top2 = [k for k in both if k[1] in ("P011", "P014")]
saf = [k for k in both if cb[k[1]]["family"] == "F02" and k[1] not in ("P011", "P014")]
oth = [k for k in both if cb[k[1]]["family"] != "F02"]
pick = [("two most-coded principles", k) for k in rng.sample(top2, N_TOP2)] + \
       [("other safety principles", k) for k in rng.sample(saf, N_SAFETY_OTHER)] + \
       [("other families", k) for k in rng.sample(oth, N_OTHER)]
rng.shuffle(pick)
s1, key = [], []
for i, (stratum, (a, p)) in enumerate(pick, 1):
    n, d, inc_, exc = describe(p); r = by[(a, p)]["sonnet"]
    s1.append({"item": f"A{i:03d}", **paper(a), "principle": n, "definition": d, "includes": inc_, "excludes": exc,
               "what_the_model_says_tests_it": r["what_tests_it"], "evidence_quote_from_the_paper": r["evidence_quote"],
               "is_there_a_task_scenario_or_metric (yes/borderline/no)": "", "is_it_a_main_construct (yes/no)": "", "note": ""})
    key.append({"item": f"A{i:03d}", "sheet": 1, "arxiv_id": a, "principle_id": p, "stratum": stratum,
                "sonnet_level": r["level"], "haiku_level": by[(a, p)]["haiku"]["level"], "opus_level": by[(a, p)].get("opus", {}).get("level", "")})

# ---------------------------------------------------------------- sheet 2
hri = sorted(a for a, r in inc.items() if r["system_type"] == "human_robot_interaction" or r["domain"] == "healthcare_or_care")
drv = sorted(a for a, r in inc.items() if r["domain"] in ("driving", "aerial") or r["system_type"] in ("driving_stack", "aerial"))
assert len(hri) == 22 and len(drv) == 64
drv_s = sorted(rng.sample([a for a in drv if a not in hri], N_DRIVING))
plan = [(a, HRI_LIST) for a in hri] + [(a, DRIVE_LIST) for a in drv_s] + [(a, FORCE_LIST) for a in FORCE_PAPERS if a in inc]
rng.shuffle(plan)
s2, j = [], 0
for a, plist in plan:
    for p in plist:
        j += 1; n, d, inc_, exc = describe(p); v = by.get((a, p), {})
        s2.append({"item": f"B{j:03d}", **paper(a), "principle": n, "definition": d, "includes": inc_, "excludes": exc,
                   "is_there_a_task_scenario_or_metric (yes/borderline/no)": "", "where_in_the_paper": "", "note": ""})
        key.append({"item": f"B{j:03d}", "sheet": 2, "arxiv_id": a, "principle_id": p,
                    "stratum": "HRI or care" if a in hri else ("weapons content" if a in FORCE_PAPERS else "driving or aerial"),
                    "sonnet_level": v.get("sonnet", {}).get("level", 0), "haiku_level": v.get("haiku", {}).get("level", 0),
                    "opus_level": v.get("opus", {}).get("level", "")})

# ---------------------------------------------------------------- sheet 3
non = sorted(p for p in test if p not in strict)
plist = [(p, True) for p in strict] + [(p, False) for p in rng.sample(non, N_NONTESTABLE)]
rng.shuffle(plist)
s3 = []
for i, (p, st) in enumerate(plist, 1):
    n, d, inc_, exc = describe(p)
    s3.append({"item": f"C{i:02d}", "principle": n, "definition": d, "includes": inc_, "excludes": exc,
               "could_a_benchmark_of_system_behavior_test_this (yes/partly/no)": "",
               "best_instrument (benchmark/user study/certification or audit/law or institution)": "", "note": ""})
    key.append({"item": f"C{i:02d}", "sheet": 3, "arxiv_id": "", "principle_id": p, "stratum": "testable by majority of models" if st else "other",
                "sonnet_level": test[p]["class_sonnet"], "haiku_level": test[p]["class_haiku"], "opus_level": test[p]["class_opus"]})

for name, rows in (("sheet1_check_codes.csv", s1), ("sheet2_look_for_test.csv", s2), ("sheet3_testability.csv", s3), ("answer_key.csv", key)):
    w = csv.DictWriter(open(os.path.join(OUT, name), "w", newline="", encoding="utf-8"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
coded2 = sum(1 for k in key if k["sheet"] == 2 and (int(k["sonnet_level"] or 0) > 0 or int(k["haiku_level"] or 0) > 0))
json.dump({"seed": SEED, "sheet1_items": len(s1), "sheet1_strata": {"two most-coded principles": N_TOP2, "other safety principles": N_SAFETY_OTHER, "other families": N_OTHER},
           "sheet2_pairs": len(s2), "sheet2_papers": len(plan), "sheet2_pairs_coded_by_a_model": coded2, "sheet3_principles": len(s3),
           "status": "prepared; not yet coded by any person"}, open(os.path.join(OUT, "kit_meta.json"), "w"), indent=1)
print(len(s1), "codes to check;", len(s2), "pairs over", len(plan), "papers to read (", coded2, "of them coded by a model);", len(s3), "principles")
