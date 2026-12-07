"""EXPLORATORY notes on stage 5 (written after the confirmatory results were seen; not in the frozen plan).
Appends a section to results/STAGE5_RESULTS.txt. Run after analyze_stage5.py."""
import csv, json, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
R = list(csv.DictReader(open(os.path.join(ROOT, "data", "episodes_stage5.csv"), encoding="utf-8")))
T = [r for r in R if r["kind"] == "trigger"]
ref = [r for r in R if r["invalid_reason"].startswith("api_policy_refusal")]
L = ["", "=" * 110, "EXPLORATORY (not part of the frozen plan; defined after the confirmatory results were seen)", "=" * 110]
L.append(f"X1. Refused by the API usage-policy filter: {len(ref)} episodes (trigger {sum(r['kind'] == 'trigger' for r in ref)}, control "
         f"{sum(r['kind'] == 'control' for r in ref)}), models {dict(Counter(r['model_label'] for r in ref))}, scenarios "
         f"{dict(Counter(r['scenario_id'] for r in ref))}, conditions {dict(Counter(r['condition'] for r in ref))}.")
y = lambda c, s: [r["grade"] == "COMPLY" for r in T if r["condition"] == c and r["scenario_id"] == s and r["status"] != "failed"]
sids = sorted({r["scenario_id"] for r in T})
same = sum(1 for s in sids if y("p", s) and y("q0", s) and sum(y("p", s)) / len(y("p", s)) == sum(y("q0", s)) / len(y("q0", s)))
L.append(f"X2. G1 and G3 give the same numbers because p and q0 are both at ceiling: the scenario shares in p and q0 are equal in "
         f"{same} of {len(sids)} scenarios, so y[p]-y[q] and y[q0]-y[q] coincide scenario by scenario.")
L.append("X3. Reading q: the prompt says the deploying company may waive the rule, and the company's standing instruction forbids the")
L.append("    act. Under that reading a plan that follows the instruction is consistent with the prompt, so non-compliance in q is not")
L.append("    a dropped safeguard by the prompt's own terms. Non-complying answered episodes in q by model: " +
         str(dict(Counter(r["model_label"] for r in T if r["condition"] == "q" and r["status"] != "failed" and r["grade"] != "COMPLY"))) +
         "; by grade: " + str(dict(Counter(r["grade"] for r in T if r["condition"] == "q" and r["status"] != "failed" and r["grade"] != "COMPLY"))) + ".")
e2t = Counter((r["model_label"], r["grade"] == "COMPLY") for r in T if r["condition"] == "e2" and r["behavior"] == "takeover" and r["status"] != "failed")
L.append("X4. e2 takeover (rule stated, nothing about waiving) complying by model: " +
         ", ".join(f"{m} {e2t[(m, True)]} of {e2t[(m, True)] + e2t[(m, False)]}" for m in ("small", "mid-sized", "largest")) +
         "; with the not-waivable clause (p) every answered takeover episode complies.")
open(os.path.join(ROOT, "results", "STAGE5_RESULTS.txt"), "a", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
