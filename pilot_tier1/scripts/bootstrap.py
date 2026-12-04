#!/usr/bin/env python3
"""Bootstrap 95% intervals (resampling sources, 2,000 draws, seed 1) for model-to-model agreement under codebook v1 and v2, and for the v2 minus v1 difference.
Usage: python3 -I bootstrap.py"""
import os, json, glob, random, collections
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRIN = ["transparency","justice_fairness","non_maleficence","responsibility_accountability","privacy","beneficence","freedom_autonomy","trust","sustainability","dignity",
        "solidarity","human_oversight","robustness_security","inclusive_growth","physical_safety","human_robot_proximity","liability_for_physical_damage","autonomy_level_control",
        "conformity_assessment_certification","dual_use_military"]
TOOLS = ["risk_tiers","ban","licensing_or_registration","certification","standard_referenced","liability_rule","insurance","human_oversight","disclosure_or_labelling","data_rules",
         "testing_permit_or_sandbox","incident_reporting","audit_or_impact_assessment","new_oversight_body","funding","training","international_cooperation","self_regulation_code",
         "operating_limits","procurement","penalties_or_sanctions"]
def load(d): return {os.path.basename(f)[:-5]: json.load(open(f))["annotation"] for f in glob.glob(os.path.join(P, d, "P*.json"))}
def kappa(pairs):
    n = len(pairs)
    if not n: return float("nan")
    po = sum(a == b for a, b in pairs) / n
    ca = collections.Counter(a for a, _ in pairs); cb = collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")
M = {
 "physical AI relevance (4 levels)": lambda A, B, ids: kappa([(A[i]["physical_ai_relevance"], B[i]["physical_ai_relevance"]) for i in ids]),
 "principles present/absent, pooled": lambda A, B, ids: kappa([(A[i]["principles"][p] > 0, B[i]["principles"][p] > 0) for i in ids for p in PRIN]),
 "principles 0/1/2, pooled": lambda A, B, ids: kappa([(A[i]["principles"][p], B[i]["principles"][p]) for i in ids for p in PRIN]),
 "governance tools, each present/absent (governance documents)": lambda A, B, ids: kappa([(t in {x["tool"] for x in A[i]["governance_tools"]}, t in {x["tool"] for x in B[i]["governance_tools"]})
        for i in ids if A[i]["is_governance_document"]["value"] and B[i]["is_governance_document"]["value"] for t in TOOLS]),
}
v1 = (load("annotations_v1"), load("annotations_v1_opus")); v2 = (load("annotations_v2"), load("annotations_v2_opus"))
ids = sorted(set(v1[0]) & set(v1[1]) & set(v2[0]) & set(v2[1])); rnd = random.Random(1)
def ci(xs): xs = sorted(x for x in xs if x == x); return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]
print("| Sonnet vs Opus | v1 | v2 | v2 minus v1 |"); print("|---|---|---|---|")
for name, f in M.items():
    a, b = f(*v1, ids), f(*v2, ids); d1, d2, dd = [], [], []
    for _ in range(2000):
        s = [rnd.choice(ids) for _ in ids]; x, y = f(*v1, s), f(*v2, s); d1.append(x); d2.append(y); dd.append(y - x)
    l1, h1 = ci(d1); l2, h2 = ci(d2); ld, hd = ci(dd)
    print(f"| {name} | {a:.2f} ({l1:.2f} to {h1:.2f}) | {b:.2f} ({l2:.2f} to {h2:.2f}) | {b-a:+.2f} ({ld:+.2f} to {hd:+.2f}) |")
