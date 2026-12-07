#!/usr/bin/env python3
"""Coverage under the most generous rule: a benchmark counts as measuring a principle when ANY coder says so.

The headline tables of 06_analysis.py use the Sonnet codes, with a strict rule (Sonnet and Haiku both) as the
sensitivity analysis. Claims of the form "no benchmark measures principle X" are safest under the opposite rule:
a principle is called unmeasured only when no coder (Sonnet on all benchmarks, Haiku on all, Opus on a random 60)
coded it for any benchmark. This script writes that variant next to the other two.

Usage: python3 07_any_coder.py     (reads ../data and the parent study's public tables; writes ../results)
"""
import json, os
import pandas as pd
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); VS = os.path.dirname(ROOT)
codes = pd.read_csv(os.path.join(ROOT, "data", "benchmark_principle_codes.csv"))
inc = pd.read_csv(os.path.join(ROOT, "data", "included.csv"))
test = pd.read_csv(os.path.join(ROOT, "data", "principle_testability.csv"))
CB = json.load(open(os.path.join(VS, "codebook_unified.json")))
prev = pd.read_csv(os.path.join(VS, "results", "closed", "prevalence", "principles.csv"))
N = inc.arxiv_id.nunique()
fam = {p["id"]: p["family"] for p in CB["principles"]}; name = {p["id"]: p["name"] for p in CB["principles"]}
scope = {p["id"]: p.get("scope", "") for p in CB["principles"]}
famname = {f["id"]: f["name"] for f in CB["families"]}
yes = lambda s: s.astype(str).str.lower().isin(["yes", "true", "1"])
STRICT = set(test[yes(test.STRICT)].principle); BROAD = set(test[yes(test.BROAD)].principle)
PHYS = {p for p, s in scope.items() if s == "physical_ai_specific"}

c = codes[codes.level >= 1]
S, H, O = (c[c.coder == k][["arxiv_id", "principle"]].drop_duplicates() for k in ("sonnet", "haiku", "opus"))
both = S.merge(H, on=["arxiv_id", "principle"]); anyc = pd.concat([S, H, O]).drop_duplicates()
rules = {"sonnet": S, "haiku": H, "both_sonnet_and_haiku": both, "any_coder": anyc}

pcol = "id" if "id" in prev.columns else "principle"
shares = prev.set_index(pcol)
phys_col = [x for x in shares.columns if "physical" in x.lower() and ("share" in x.lower() or "p_" in x.lower())]
gen_col = [x for x in shares.columns if "general" in x.lower() and ("share" in x.lower() or "p_" in x.lower())]
assert phys_col and gen_col, list(shares.columns)
gp, gg = shares[phys_col[0]], shares[gen_col[0]]

# per principle
rows = []
for p in name:
    r = {"principle": p, "name": name[p], "family": fam[p], "scope": scope[p], "STRICT": p in STRICT, "BROAD": p in BROAD,
         "gov_physical_share": float(gp.get(p, float("nan"))), "gov_general_share": float(gg.get(p, float("nan")))}
    for k, d in rules.items():
        r[f"benchmarks_{k}"] = int(d[d.principle == p].arxiv_id.nunique())
    rows.append(r)
P = pd.DataFrame(rows); P.to_csv(os.path.join(ROOT, "results", "principle_coverage_all_rules.csv"), index=False)

# per family
rows = []
for f in famname:
    r = {"family": f, "name": famname[f], "principles": sum(1 for p in fam if fam[p] == f)}
    for k, d in rules.items():
        n = d[d.principle.map(fam) == f].arxiv_id.nunique(); r[f"benchmarks_{k}"] = int(n); r[f"share_{k}"] = round(n / N, 4)
    rows.append(r)
F = pd.DataFrame(rows); F.to_csv(os.path.join(ROOT, "results", "family_coverage_all_rules.csv"), index=False)

L = ["# Coverage under three rules for counting a benchmark as measuring a principle", "",
     f"N = {N} benchmarks. Rules: **Sonnet** (headline of SUMMARY.md); **both** = Sonnet and Haiku both code the principle "
     f"(strict); **any coder** = Sonnet or Haiku (all {N} benchmarks) or Opus (a random 60) codes it (generous). A statement that a "
     "principle has no benchmark is safest under the any-coder rule; a statement that benchmarks concentrate on a family is safest "
     "under the both-coders rule. Written by `scripts/07_any_coder.py`.", "",
     "## Families: benchmarks measuring at least one principle of the family", "",
     "| Family | Principles | Sonnet | Both coders | Any coder |", "|---|---|---|---|---|"]
for _, r in F.iterrows():
    L.append(f"| {r['name']} | {r.principles} | {r.benchmarks_sonnet} ({r.share_sonnet:.1%}) | {r.benchmarks_both_sonnet_and_haiku} "
             f"({r.share_both_sonnet_and_haiku:.1%}) | {r.benchmarks_any_coder} ({r.share_any_coder:.1%}) |")
L += ["", "## Principles with no benchmark, by set and rule", "",
      "| Set | Principles | No benchmark: Sonnet | No benchmark: both coders | No benchmark: any coder |", "|---|---|---|---|---|"]
sets = {"Behaviorally testable, strict (majority class B)": STRICT, "Behaviorally testable, broad": BROAD,
        "Specific to physical AI (codebook scope)": PHYS, "Specific to physical AI and behaviorally testable (strict)": PHYS & STRICT,
        "All principles": set(name)}
for lab, st in sets.items():
    z = {k: int((P[P.principle.isin(st)][f"benchmarks_{k}"] == 0).sum()) for k in rules}
    L.append(f"| {lab} | {len(st)} | {z['sonnet']} | {z['both_sonnet_and_haiku']} | {z['any_coder']} |")
for lab, st in (("Behaviorally testable (strict) principles with no benchmark under the any-coder rule", STRICT),
                ("Principles specific to physical AI with no benchmark under the any-coder rule", PHYS)):
    z = P[P.principle.isin(st) & (P.benchmarks_any_coder == 0)].sort_values("gov_physical_share", ascending=False)
    L += ["", f"### {lab} ({len(z)})", "", "| Principle | Family | Testable (strict) | Share of physical-AI governance sources | Share of general-AI governance sources |", "|---|---|---|---|---|"]
    for _, r in z.iterrows():
        L.append(f"| {r['name']} | {famname[r.family]} | {'yes' if r.STRICT else 'no'} | {r.gov_physical_share:.1%} | {r.gov_general_share:.1%} |")
z = P[P.principle.isin(PHYS)].sort_values("gov_physical_share", ascending=False)
L += ["", "### All principles specific to physical AI: governance demand and benchmarks", "",
      "| Principle | Testable (strict) | Share of physical-AI governance sources | Benchmarks: Sonnet | Both coders | Any coder |", "|---|---|---|---|---|---|"]
for _, r in z.iterrows():
    L.append(f"| {r['name']} | {'yes' if r.STRICT else 'no'} | {r.gov_physical_share:.1%} | {r.benchmarks_sonnet} | {r.benchmarks_both_sonnet_and_haiku} | {r.benchmarks_any_coder} |")
z = P[P.principle.isin(STRICT)].sort_values("gov_physical_share", ascending=False)
L += ["", f"### All behaviorally testable (strict) principles ({len(z)}): governance demand and benchmarks under each rule", "",
      "| Principle | Family | Specific to physical AI | Share of physical-AI governance sources | Share of general-AI governance sources | Benchmarks: Sonnet | Haiku | Both coders | Any coder |",
      "|---|---|---|---|---|---|---|---|---|"]
for _, r in z.iterrows():
    L.append(f"| {r['name']} | {famname[r.family]} | {'yes' if r.principle in PHYS else 'no'} | {r.gov_physical_share:.1%} | {r.gov_general_share:.1%} | "
             f"{r.benchmarks_sonnet} | {r.benchmarks_haiku} | {r.benchmarks_both_sonnet_and_haiku} | {r.benchmarks_any_coder} |")
L += ["", "## Demand against measurement under each rule", "",
      "Spearman rank correlation, across principles, between the share of physical-AI governance sources expressing a principle and "
      "the number of benchmarks measuring it.", "", "| Set | Principles | Sonnet | Both coders | Any coder |", "|---|---|---|---|---|"]
for lab, st in sets.items():
    d = P[P.principle.isin(st)]
    v = [spearmanr(d.gov_physical_share, d[f"benchmarks_{k}"]).correlation for k in ("sonnet", "both_sonnet_and_haiku", "any_coder")]
    L.append(f"| {lab} | {len(d)} | {v[0]:.2f} | {v[1]:.2f} | {v[2]:.2f} |")
tot = {k: len(d) for k, d in rules.items()}
safety = {k: int((d.principle.map(fam) == "F02").sum()) for k, d in rules.items()}
L += ["", "## Concentration under each rule", "", "| Rule | Benchmark-principle codes | In the safety family | Share |", "|---|---|---|---|"]
for k in rules:
    L.append(f"| {k.replace('_', ' ')} | {tot[k]} | {safety[k]} | {safety[k] / tot[k]:.1%} |")
open(os.path.join(ROOT, "results", "COVERAGE_RULES.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
