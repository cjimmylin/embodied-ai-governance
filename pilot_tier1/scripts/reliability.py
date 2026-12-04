#!/usr/bin/env python3
"""Agreement between two annotation runs of the same 50 sources (for example Sonnet and Opus with the same codebook).
Usage: python3 -I reliability.py <dir A> <dir B> [<dir C> <dir D> ...]   pairs of folders under pilot_tier1/; prints one Markdown table with a column per pair."""
import os, sys, json, glob, collections
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PRIN = ["transparency","justice_fairness","non_maleficence","responsibility_accountability","privacy","beneficence","freedom_autonomy","trust","sustainability","dignity",
        "solidarity","human_oversight","robustness_security","inclusive_growth","physical_safety","human_robot_proximity","liability_for_physical_damage","autonomy_level_control",
        "conformity_assessment_certification","dual_use_military"]
TOOLS = ["risk_tiers","ban","licensing_or_registration","certification","standard_referenced","liability_rule","insurance","human_oversight","disclosure_or_labelling","data_rules",
         "testing_permit_or_sandbox","incident_reporting","audit_or_impact_assessment","new_oversight_body","funding","training","international_cooperation","self_regulation_code",
         "operating_limits","procurement","penalties_or_sanctions"]
def load(d): return {os.path.basename(f)[:-5]: json.load(open(f))["annotation"] for f in glob.glob(os.path.join(P, d, "P*.json"))}
def kappa(pairs):
    n = len(pairs)
    if not n: return None, None
    po = sum(a == b for a, b in pairs) / n
    ca = collections.Counter(a for a, _ in pairs); cb = collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    return ((po - pe) / (1 - pe) if pe < 1 else None), po
def jacc(a, b): return 1.0 if not a and not b else len(a & b) / len(a | b)
FIELDS = [
 ("page quality", lambda a: a["page_quality"]), ("issuer type", lambda a: a["issuer_type"]), ("jurisdiction level", lambda a: a["jurisdiction_level"]),
 ("document form", lambda a: a["document_form"]), ("is governance document", lambda a: a["is_governance_document"]["value"]),
 ("legal force", lambda a: a["legal_force"]["value"]), ("status", lambda a: a["status"]["value"]), ("year issued", lambda a: a["date_issued"][:4]),
 ("embodiment", lambda a: a["embodiment"]), ("physical AI relevance (4 levels)", lambda a: a["physical_ai_relevance"]),
 ("physical AI relevance (relevant or central)", lambda a: a["physical_ai_relevance"] in ("relevant", "central")),
 ("AI scope", lambda a: a["ai_scope"]), ("main physical AI type", lambda a: a["physical_ai"]["main_type"]), ("approach", lambda a: a["approach"]),
 ("AI body or sector regulator", lambda a: a["ai_body_or_sector_regulator"]), ("primary topic", lambda a: a["primary_topic"]),
]
pairs = [(sys.argv[i], sys.argv[i + 1]) for i in range(1, len(sys.argv), 2)]
data = [(load(x), load(y)) for x, y in pairs]
def cell(k, po): return "n/a" if po is None else (f"{k:.2f}" if k is not None else "–") + f" ({po*100:.0f}%)"
print("| Field | " + " | ".join(f"{x} vs {y}" for x, y in pairs) + " |"); print("|---|" + "---|" * len(pairs))
for name, f in FIELDS:
    cells = []
    for A, B in data:
        ids = sorted(set(A) & set(B)); cells.append(cell(*kappa([(f(A[i]), f(B[i])) for i in ids])))
    print(f"| {name} | " + " | ".join(cells) + " |")
def setrow(name, f, only=None):
    cells = []
    for A, B in data:
        ids = [i for i in sorted(set(A) & set(B)) if not only or (only(A[i]) and only(B[i]))]
        cells.append(f"{sum(jacc(f(A[i]), f(B[i])) for i in ids)/len(ids)*100:.0f}% (n={len(ids)})" if ids else "n/a")
    print(f"| {name} (mean set overlap) | " + " | ".join(cells) + " |")
setrow("physical AI system types", lambda a: set(a["physical_ai"]["system_types"]))
setrow("governance tools, governance documents", lambda a: {t["tool"] for t in a["governance_tools"]}, only=lambda a: a["is_governance_document"]["value"])
setrow("sectors", lambda a: set(a["sectors"])); setrow("governance topics", lambda a: set(a["governance_topics"])); setrow("wider AI categories", lambda a: set(a["wider_ai_categories"]))
for label, g in [("principles 0/1/2, pooled", lambda x: x), ("principles present/absent, pooled", lambda x: x > 0), ("principles coded 2 or not, pooled", lambda x: x == 2)]:
    cells = []
    for A, B in data:
        ids = sorted(set(A) & set(B)); cells.append(cell(*kappa([(g(A[i]["principles"][p]), g(B[i]["principles"][p])) for i in ids for p in PRIN])))
    print(f"| {label} | " + " | ".join(cells) + " |")
cells = []
for A, B in data:
    ids = [i for i in sorted(set(A) & set(B)) if A[i]["is_governance_document"]["value"] and B[i]["is_governance_document"]["value"]]
    cells.append(cell(*kappa([(t in {x["tool"] for x in A[i]["governance_tools"]}, t in {x["tool"] for x in B[i]["governance_tools"]}) for i in ids for t in TOOLS])))
print("| governance tools, each tool present/absent, pooled (governance documents) | " + " | ".join(cells) + " |")
print("\nPer principle, present/absent kappa:\n")
print("| Principle | " + " | ".join(f"{x} vs {y}" for x, y in pairs) + " |"); print("|---|" + "---|" * len(pairs))
for p in PRIN:
    cells = []
    for A, B in data:
        ids = sorted(set(A) & set(B)); k, po = kappa([(A[i]["principles"][p] > 0, B[i]["principles"][p] > 0) for i in ids]); cells.append(cell(k, po))
    print(f"| {p} | " + " | ".join(cells) + " |")
