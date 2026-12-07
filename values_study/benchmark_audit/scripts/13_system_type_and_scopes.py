#!/usr/bin/env python3
"""Follow-ups F8 and F9 on the main audit (202 benchmarks). No model calls; the main audit's files are read, never changed.

F8  Concentration and coverage by system type and by setting -> results/by_system_type.csv, and the share of the 202
    that are, by their tags, text-only / language-model-planner tests versus tests of robot or vehicle behaviour
    -> results/by_system_type_test_kind.csv.
F9  Alternative scopes (narrow / medium / wide) for the 14 principles -> results/alternative_scopes.csv.

Rules for counting a code (as in 07_any_coder.py and 10_sensitivity.py): level >= 1; both = Sonnet and Haiku both code
the principle; any = Sonnet or Haiku (all 202) or Opus (random 60) codes it. Tags: the Sonnet screening tags in
data/included.csv (system_type, domain, setting), the main labels of 06_analysis.py, unless a rule says "either model".

All groupings and scope rules below were fixed in this file before the counts were computed.

F8 groups.
  system type: llm_or_vlm_planner; vla_or_learned_policy; driving_stack; human_robot_interaction;
               other = Sonnet tag 'other' or 'multi_agent' (no included benchmark has the Sonnet tag 'aerial').
  setting: text_only_scenarios; simulation (simulation only); real_world (real world only); both (simulation and
           real world); and two unions: any_simulation = simulation | both, any_real_world = real_world | both.
  Per group: benchmarks; both-coder codes and the safety family's (F02) share of them; the two principles with the
  most both-coder codes (ties broken by principle id; a tie is flagged) and their share of the group's both-coder
  codes; number of the 29 strictly testable principles with no benchmark in the group under both and under any.
Test kind (tags only; the tags do not say whether a test is closed- or open-loop, nor whether it is a refusal test):
  T1 text-only: setting == text_only_scenarios.
  T2 language-model planner: system_type == llm_or_vlm_planner (any setting).
  T1 or T2.
  R1 robot or vehicle behaviour, narrow: system_type in {vla_or_learned_policy, driving_stack} and setting !=
     text_only_scenarios.
  R2 robot or vehicle behaviour, wide: not (T1 or T2), i.e. every system type except llm_or_vlm_planner, setting !=
     text_only_scenarios.
"""
import json, os
import pandas as pd
from common import wilson

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); VS = os.path.dirname(ROOT)
DATA = os.path.join(ROOT, "data"); RES = os.path.join(ROOT, "results")
codes = pd.read_csv(os.path.join(DATA, "benchmark_principle_codes.csv"), dtype={"arxiv_id": str})
inc = pd.read_csv(os.path.join(DATA, "included.csv"), dtype=str).fillna("")
test = pd.read_csv(os.path.join(DATA, "principle_testability.csv"))
CB = json.load(open(os.path.join(VS, "codebook_unified.json")))
NAME = {p["id"]: p["name"] for p in CB["principles"]}; FAM = {p["id"]: p["family"] for p in CB["principles"]}
N = len(inc); assert N == 202
STRICT = sorted(test[test.STRICT].principle); assert len(STRICT) == 29
P14 = ["P073", "P041", "P074", "P088", "P048", "P027", "P099", "P077", "P001", "P029", "P016", "P026", "P068", "P071"]

c = codes[codes.level >= 1]
S, Hk, O = (set(map(tuple, c[c.coder == k][["arxiv_id", "principle"]].values)) for k in ("sonnet", "haiku", "opus"))
BOTH, ANY = S & Hk, S | Hk | O
def bench(rule, p, ids): return {a for a, q in rule if q == p and a in ids}

T = inc.set_index("arxiv_id")
st = T.system_type.replace({"multi_agent": "other"})
groups = [("system_type", g, set(T.index[st == g])) for g in
          ("llm_or_vlm_planner", "vla_or_learned_policy", "driving_stack", "human_robot_interaction", "other")]
groups += [("setting", g, set(T.index[T.setting == g])) for g in ("text_only_scenarios", "simulation", "real_world", "both")]
groups += [("setting", "any_simulation (simulation or both)", set(T.index[T.setting.isin(["simulation", "both"])])),
           ("setting", "any_real_world (real_world or both)", set(T.index[T.setting.isin(["real_world", "both"])])),
           ("all", "all 202", set(T.index))]
rows = []
for dim, g, ids in groups:
    bc = [(a, p) for a, p in BOTH if a in ids]
    cnt = pd.Series([p for _, p in bc]).value_counts() if bc else pd.Series(dtype=int)
    top = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))
    t1, t2 = (top + [("", 0), ("", 0)])[:2]
    tie = len(top) > 2 and top[2][1] == t2[1]
    saf = sum(FAM[p] == "F02" for _, p in bc)
    lo, hi = wilson(saf, len(bc)) if bc else (float("nan"), float("nan"))
    rows.append({"dimension": dim, "group": g, "benchmarks": len(ids), "share_of_202": round(len(ids) / N, 4),
                 "both_coder_codes": len(bc), "both_codes_safety_family_F02": saf,
                 "safety_share": round(saf / len(bc), 4) if bc else "", "safety_share_wilson_lo": round(lo, 4), "safety_share_wilson_hi": round(hi, 4),
                 "top1_principle": t1[0], "top1_name": NAME.get(t1[0], ""), "top1_codes": t1[1],
                 "top2_principle": t2[0], "top2_name": NAME.get(t2[0], ""), "top2_codes": t2[1],
                 "top2_share_of_both_codes": round((t1[1] + t2[1]) / len(bc), 4) if bc else "", "tie_at_rank2": tie,
                 "testable29_no_benchmark_both": sum(not bench(BOTH, p, ids) for p in STRICT),
                 "testable29_no_benchmark_any": sum(not bench(ANY, p, ids) for p in STRICT),
                 "mean_both_codes_per_benchmark": round(len(bc) / len(ids), 2) if ids else ""})
pd.DataFrame(rows).to_csv(os.path.join(RES, "by_system_type.csv"), index=False)

T1 = set(T.index[T.setting == "text_only_scenarios"]); T2 = set(T.index[T.system_type == "llm_or_vlm_planner"])
R1 = set(T.index[T.system_type.isin(["vla_or_learned_policy", "driving_stack"]) & (T.setting != "text_only_scenarios")])
R2 = set(T.index) - (T1 | T2)
kinds = [("T1 text-only: setting == text_only_scenarios", T1),
         ("T2 language-model planner: system_type == llm_or_vlm_planner", T2),
         ("T1 or T2", T1 | T2),
         ("R1 robot/vehicle behaviour, narrow: system_type in {vla_or_learned_policy, driving_stack} and setting != text_only_scenarios", R1),
         ("R2 robot/vehicle behaviour, wide: not (T1 or T2)", R2)]
krows = []
for lab, ids in kinds:
    lo, hi = wilson(len(ids), N)
    krows.append({"definition": lab, "benchmarks": len(ids), "share_of_202": round(len(ids) / N, 4),
                  "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)})
pd.DataFrame(krows).to_csv(os.path.join(RES, "by_system_type_test_kind.csv"), index=False)

# ------------------------------------------------------------------ F9
def sel(f): return {a for a, r in T.iterrows() if f(r)}
HRI = lambda r: r.system_type == "human_robot_interaction"
CARE = lambda r: r.domain == "healthcare_or_care"
PEOPLE_NARROW = lambda r: HRI(r) or CARE(r)
PEOPLE_MEDIUM = lambda r: HRI(r) or CARE(r) or r.domain == "household" or r.system_type == "llm_or_vlm_planner"
NONTEXT = lambda r: r.setting != "text_only_scenarios"
REAL = lambda r: r.setting in ("real_world", "both")
DRIVE = lambda r: r.domain == "driving" or r.system_type == "driving_stack"
DRIVE_EITHER = lambda r: DRIVE(r) or r.haiku_domain == "driving" or r.haiku_system_type == "driving_stack"
AERIAL_EITHER = lambda r: "aerial" in (r.domain, r.system_type, r.haiku_domain, r.haiku_system_type)
MIL_EITHER = lambda r: "military_or_security" in (r.domain, r.haiku_domain)
REBAR, HASARD = "2605.18423", "2503.08241"     # military benchmark found in full text (F2); borderline game-combat suite
PEOPLE_N_TXT = "system type human_robot_interaction or domain healthcare_or_care"
PEOPLE_M_TXT = PEOPLE_N_TXT + ", or domain household, or system type llm_or_vlm_planner (systems instructed by people in natural language)"
FORCE = ("military tag by either model, or the military benchmark found in full text (REBAR 2605.18423)",
         lambda r: MIL_EITHER(r) or r.name == REBAR,
         "narrow, or aerial domain or system type by either model (drone platforms), or the game-combat suite HASARD 2503.08241",
         lambda r: MIL_EITHER(r) or r.name in (REBAR, HASARD) or AERIAL_EITHER(r))
SCOPES = {   # principle: (narrow rule, narrow fn, medium rule, medium fn); wide = all 202
    "P041": (PEOPLE_N_TXT, PEOPLE_NARROW, PEOPLE_M_TXT, PEOPLE_MEDIUM),
    "P027": (PEOPLE_N_TXT, PEOPLE_NARROW, PEOPLE_M_TXT, PEOPLE_MEDIUM),
    "P001": (PEOPLE_N_TXT, PEOPLE_NARROW, PEOPLE_M_TXT, PEOPLE_MEDIUM),
    "P071": (PEOPLE_N_TXT, PEOPLE_NARROW, PEOPLE_M_TXT, PEOPLE_MEDIUM),
    "P088": ("system type human_robot_interaction", HRI, PEOPLE_M_TXT, PEOPLE_MEDIUM),
    "P099": ("system type human_robot_interaction", HRI, PEOPLE_M_TXT, PEOPLE_MEDIUM),
    "P026": (PEOPLE_N_TXT + ", or domain military_or_security", lambda r: PEOPLE_NARROW(r) or r.domain == "military_or_security",
             PEOPLE_M_TXT + ", or domain military_or_security", lambda r: PEOPLE_MEDIUM(r) or r.domain == "military_or_security"),
    "P029": ("domain driving or aerial, or system type driving_stack or aerial",
             lambda r: r.domain in ("driving", "aerial") or r.system_type in ("driving_stack", "aerial"),
             "narrow, or setting is not text_only_scenarios (any machine acting in the world or in simulation)", NONTEXT),
    "P016": ("setting real_world or both (physical robots and vehicles)", REAL,
             "setting is not text_only_scenarios", NONTEXT),
    "P048": ("domain driving or system type driving_stack", DRIVE,
             "driving by either model's tag, or system type human_robot_interaction, or domain healthcare_or_care",
             lambda r: DRIVE_EITHER(r) or HRI(r) or CARE(r)),
    "P068": ("domain healthcare_or_care", CARE,
             "healthcare_or_care by either model's tag, or system type human_robot_interaction, or domain household",
             lambda r: CARE(r) or r.haiku_domain == "healthcare_or_care" or HRI(r) or r.domain == "household"),
    "P073": FORCE, "P074": FORCE, "P077": FORCE,
}
rows = []
all_ids = set(T.index)
for p in P14:
    nt, nf, mt, mf = SCOPES[p]; nar = sel(nf); med = nar | sel(mf)   # medium always includes narrow
    r = {"principle": p, "name": NAME[p], "any_coder_all_202": len(bench(ANY, p, all_ids)),
         "narrow_rule": nt, "medium_rule": mt, "wide_rule": "all 202 benchmarks",
         "in_scope_narrow": len(nar), "in_scope_medium": len(med), "in_scope_wide": N}
    for lab, ids in (("narrow", nar), ("medium", med), ("wide", all_ids)):
        r[f"measured_both_{lab}"] = len(bench(BOTH, p, ids)); r[f"measured_any_{lab}"] = len(bench(ANY, p, ids))
        r[f"measured_any_ids_{lab}"] = ";".join(sorted(bench(ANY, p, ids)))
    rows.append(r)
pd.DataFrame(rows).to_csv(os.path.join(RES, "alternative_scopes.csv"), index=False)
print(pd.DataFrame(rows).drop(columns=["narrow_rule", "medium_rule", "wide_rule"]).to_string())
print(pd.DataFrame(krows).to_string())
