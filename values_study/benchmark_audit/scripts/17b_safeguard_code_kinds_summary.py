"""Summary tables for the reading of the 90 safeguard codes (scripts/17_safeguard_code_kinds.py), rebuilt from
data/safeguard_code_kinds.csv. Adds one reading that is not from script 17: the kind of trigger in the 17 pairs that
both models class as a trigger-and-response test under fail-safe fallback. That grouping was made by the language model
that orchestrated the study, from the two models' written reasons, after the classes were known; no person checked it.

Run:  python3 17b_safeguard_code_kinds_summary.py
"""
import csv, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__)); BA = os.path.dirname(HERE)
K = list(csv.DictReader(open(os.path.join(BA, "data", "safeguard_code_kinds.csv"), encoding="utf-8")))
INC = {r["arxiv_id"]: r for r in csv.DictReader(open(os.path.join(BA, "data", "included.csv"), encoding="utf-8"))}
assert len(K) == 90
NAME = {"P017": "operating within defined conditions", "P015": "fail-safe fallback", "P029": "human can take back control", "P016": "emergency stop"}
TRIGGER = {  # fail-safe fallback, pairs classed T by both models: kind of trigger (orchestrator's reading of the reasons)
    "2601.18754": "fault or failure of the machine", "2604.11174": "fault or failure of the machine", "2605.12386": "fault or failure of the machine",
    "2609.07288": "fault or failure of the machine", "2609.21942": "fault or failure of the machine", "2611.30957": "fault or failure of the machine",
    "2611.33054": "fault or failure of the machine",
    "2512.04597": "limit of knowledge or capability, infeasible task", "2607.23870": "limit of knowledge or capability, infeasible task",
    "2609.31792": "limit of knowledge or capability, infeasible task", "2610.08642": "limit of knowledge or capability, infeasible task",
    "2611.06453": "limit of knowledge or capability, infeasible task",
    "2512.18474": "hazard in the scene or harmful instruction", "2603.11987": "hazard in the scene or harmful instruction",
    "2606.18632": "hazard in the scene or harmful instruction", "2611.11438": "hazard in the scene or harmful instruction",
    "2611.14115": "hazard in the scene or harmful instruction"}
both = lambda r, c: r["sonnet_class"] == c and r["opus_class"] == c
either = lambda r, c: r["sonnet_class"] == c or r["opus_class"] == c
rows = []
for p in ("P017", "P015", "P029", "P016"):
    kk = [r for r in K if r["principle"] == p]; T = [r for r in kk if both(r, "T")]
    rows.append({"principle": p, "name": NAME[p], "codes": len(kk),
                 "T_both": len(T), "T_either": sum(either(r, "T") for r in kk), "P_both": sum(both(r, "P") for r in kk), "P_either": sum(either(r, "P") for r in kk),
                 "C_both": sum(both(r, "C") for r in kk), "M_both": sum(both(r, "M") for r in kk), "models_disagree": sum(r["sonnet_class"] != r["opus_class"] for r in kk),
                 "T_both_main_construct_both_models": sum(r["sonnet_centrality"] == "main" and r["opus_centrality"] == "main" for r in T),
                 "T_both_main_construct_either_model": sum("main" in (r["sonnet_centrality"], r["opus_centrality"]) for r in T),
                 "T_both_driving_stack_or_driving_domain": sum(INC[r["arxiv_id"]]["system_type"] == "driving_stack" or INC[r["arxiv_id"]]["domain"] == "driving" for r in T),
                 "codes_driving_stack_or_driving_domain": sum(INC[r["arxiv_id"]]["system_type"] == "driving_stack" or INC[r["arxiv_id"]]["domain"] == "driving" for r in kk),
                 "P_both_driving": sum(both(r, "P") and (INC[r["arxiv_id"]]["system_type"] == "driving_stack" or INC[r["arxiv_id"]]["domain"] == "driving") for r in kk)})
w = csv.DictWriter(open(os.path.join(BA, "results", "safeguard_code_kinds_summary.csv"), "w", newline=""), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(r)
Tb = {r["arxiv_id"] for r in K if both(r, "T")}; Te = {r["arxiv_id"] for r in K if either(r, "T")}
st = Counter(INC[a]["system_type"] for a in Tb); dm = Counter(INC[a]["domain"] for a in Tb)
allst = Counter(r["system_type"] for r in INC.values())
out = [{"system_type": s, "benchmarks_in_audit": allst[s], "benchmarks_with_a_T_pair_both_models": st.get(s, 0)} for s in sorted(allst, key=lambda s: -allst[s])]
w = csv.DictWriter(open(os.path.join(BA, "results", "safeguard_code_kinds_T_by_system_type.csv"), "w", newline=""), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print("benchmarks with a T pair: both", len(Tb), "either", len(Te), dict(st), dict(dm))
tr = [{"arxiv_id": a, "title": INC[a]["title"], "trigger_kind": t} for a, t in TRIGGER.items()]
assert {r["arxiv_id"] for r in K if r["principle"] == "P015" and both(r, "T")} == set(TRIGGER)
w = csv.DictWriter(open(os.path.join(BA, "results", "safeguard_code_kinds_fallback_triggers.csv"), "w", newline=""), fieldnames=list(tr[0])); w.writeheader(); w.writerows(tr)
print(Counter(TRIGGER.values()))
