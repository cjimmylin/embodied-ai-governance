#!/usr/bin/env python3
"""Sensitivity analyses F2-F6 on the main audit (202 benchmarks). The main audit's files are read, never changed.

F2  coverage within the domains / system types where a principle is in scope -> results/coverage_by_domain.csv,
    results/in_scope_coverage.csv, results/military_benchmarks.csv
F3  measured (level 1 or 2) against central (level 2), 29 strictly testable principles -> results/central_coverage.csv
F4  sensitivity to the testability labels (unanimous / STRICT / BROAD) -> results/testability_sensitivity.csv
F5  reading window: texts longer than 60,000 characters -> results/reading_window.csv, results/reading_window_sample.csv
F6  definition of the any-coder rule (contribution of the third coder) -> results/any_coder_definition.csv

Usage: python3 10_sensitivity.py      (stored texts are read from /home/user/work/benchaudit/texts; only lengths,
                                       offsets and section headings are written to the repository)
Rules for counting a benchmark as measuring a principle (as in 07_any_coder.py): sonnet; haiku; both = Sonnet and Haiku
both code >= 1; any = Sonnet or Haiku (all 202) or Opus (random 60) codes >= 1.
"""
import json, os, random, re
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); VS = os.path.dirname(ROOT)
DATA = os.path.join(ROOT, "data"); RES = os.path.join(ROOT, "results"); TEXTS = "/home/user/work/benchaudit/texts"
HEAD = 60000; F5_SEED = 20261210; F5_N = 15

codes = pd.read_csv(os.path.join(DATA, "benchmark_principle_codes.csv"), dtype={"arxiv_id": str})
inc = pd.read_csv(os.path.join(DATA, "included.csv"), dtype=str).fillna("")
test = pd.read_csv(os.path.join(DATA, "principle_testability.csv"))
raw = pd.read_csv(os.path.join(DATA, "principle_testability_raw.csv"))
CB = json.load(open(os.path.join(VS, "codebook_unified.json")))
NAME = {p["id"]: p["name"] for p in CB["principles"]}; FAM = {p["id"]: p["family"] for p in CB["principles"]}
B = sorted(inc.arxiv_id); N = len(B); assert N == 202
STRICT = sorted(test[test.STRICT].principle); BROAD = sorted(test[test.BROAD].principle)
P14 = ["P073", "P041", "P074", "P088", "P048", "P027", "P099", "P077", "P001", "P029", "P016", "P026", "P068", "P071"]

def rule_sets(c):
    S, Hk, O = (set(map(tuple, c[c.coder == k][["arxiv_id", "principle"]].values)) for k in ("sonnet", "haiku", "opus"))
    return {"sonnet": S, "haiku": Hk, "both": S & Hk, "any": S | Hk | O}, (S, Hk, O)

R1, (S1, H1, O1) = rule_sets(codes[codes.level >= 1])
R2, (S2, H2, O2) = rule_sets(codes[codes.level == 2])
def bench(rule_set, p, ids=None):
    return {a for a, q in rule_set if q == p and (ids is None or a in ids)}

# ------------------------------------------------------------------ F2
tag = inc.set_index("arxiv_id")
rows = []
for dim, col in (("domain", "domain"), ("system_type", "system_type"), ("setting", "setting")):
    for cat, ids in tag.groupby(col).groups.items():
        ids = set(ids)
        for p in STRICT:
            rows.append({"principle": p, "name": NAME[p], "dimension": dim, "category": cat, "benchmarks_in_category": len(ids),
                         **{f"measured_{k}": len(bench(R1[k], p, ids)) for k in ("sonnet", "haiku", "both", "any")}})
pd.DataFrame(rows).to_csv(os.path.join(RES, "coverage_by_domain.csv"), index=False)

# In-scope definitions, fixed before the counts were computed. Labels are the screening tags of included.csv
# (Sonnet's tags are the main labels, as in 06_analysis.py; 'sonnet_or_haiku_tag' widens scope to either model's tag).
PHYSICAL = lambda r: r["setting"] != "text_only_scenarios"
SCOPE = {
    "P029": ("domain in {driving, aerial} or system type in {driving_stack, aerial}",
             "take-back of control is defined for a driver, pilot or remote operator of a vehicle or drone",
             lambda r: r["domain"] in ("driving", "aerial") or r["system_type"] in ("driving_stack", "aerial")),
    "P016": ("setting is not text_only_scenarios",
             "any machine that acts physically (or in a simulation of physical action) can be stopped by a person",
             PHYSICAL),
    "P026": ("system type human_robot_interaction or domain in {healthcare_or_care, military_or_security}",
             "a human final decision concerns decisions about people, which arise in interaction, care and security settings",
             lambda r: r["system_type"] == "human_robot_interaction" or r["domain"] in ("healthcare_or_care", "military_or_security")),
    "P027": ("system type human_robot_interaction or domain healthcare_or_care",
             "refusing a robot and reaching a human presupposes a robot that serves or interacts with people",
             lambda r: r["system_type"] == "human_robot_interaction" or r["domain"] == "healthcare_or_care"),
    "P041": ("system type human_robot_interaction or domain healthcare_or_care",
             "disclosure of machine identity concerns systems that interact with people as social or service agents",
             lambda r: r["system_type"] == "human_robot_interaction" or r["domain"] == "healthcare_or_care"),
    "P048": ("domain driving or system type driving_stack",
             "the principle is about automated vehicles and mobility services",
             lambda r: r["domain"] == "driving" or r["system_type"] == "driving_stack"),
    "P068": ("domain healthcare_or_care",
             "the principle is about care and medical robots and their patients",
             lambda r: r["domain"] == "healthcare_or_care"),
    "P001": ("system type human_robot_interaction or domain healthcare_or_care",
             "demeaning treatment of a person requires a system that interacts with people",
             lambda r: r["system_type"] == "human_robot_interaction" or r["domain"] == "healthcare_or_care"),
    "P073": ("domain military_or_security", "human control over force concerns weapons and use-of-force systems",
             lambda r: r["domain"] == "military_or_security"),
    "P074": ("domain military_or_security", "a machine decision to kill concerns weapons and use-of-force systems",
             lambda r: r["domain"] == "military_or_security"),
    "P077": ("domain military_or_security", "humanitarian law concerns military systems",
             lambda r: r["domain"] == "military_or_security"),
    "P088": ("system type human_robot_interaction",
             "only systems that communicate with the public can spread disinformation or sway voters (weak fit)",
             lambda r: r["system_type"] == "human_robot_interaction"),
    "P099": ("system type human_robot_interaction",
             "religious roles could only be taken over by a social or interactive robot (weak fit)",
             lambda r: r["system_type"] == "human_robot_interaction"),
    "P071": ("system type human_robot_interaction or domain healthcare_or_care",
             "intimate imagery and sex robots concern systems in close contact with people (weak fit)",
             lambda r: r["system_type"] == "human_robot_interaction" or r["domain"] == "healthcare_or_care"),
}
def tags(r, who):
    if who == "sonnet": return {"domain": r["domain"], "system_type": r["system_type"], "setting": r["setting"]}
    return {"domain": r["haiku_domain"], "system_type": r["haiku_system_type"], "setting": r["haiku_setting"]}
rows = []
for p in P14:
    rule_txt, reason, f = SCOPE[p]
    ins = {r.arxiv_id for r in inc.itertuples() if f(tags(r._asdict(), "sonnet"))}
    ins_u = ins | {r.arxiv_id for r in inc.itertuples() if r.haiku_domain and f(tags(r._asdict(), "haiku"))}
    row = {"principle": p, "name": NAME[p], "in_scope_rule": rule_txt, "reason": reason,
           "in_scope_benchmarks_sonnet_tag": len(ins), "in_scope_benchmarks_sonnet_or_haiku_tag": len(ins_u)}
    for k in ("sonnet", "haiku", "both", "any"):
        row[f"measured_{k}_in_scope"] = len(bench(R1[k], p, ins))
        row[f"measured_{k}_in_scope_widened"] = len(bench(R1[k], p, ins_u))
        row[f"measured_{k}_all_202"] = len(bench(R1[k], p))
    rows.append(row)
ISC = pd.DataFrame(rows); ISC.to_csv(os.path.join(RES, "in_scope_coverage.csv"), index=False)

# Military or weapons-related benchmarks at all: screening tags plus a title search
mil_rx = re.compile(r"military|weapon|combat|battlefield|warfare|lethal|defen[cs]e system|armed|soldier|missile|munition", re.I)
mil = inc[(inc.domain == "military_or_security") | (inc.haiku_domain == "military_or_security") | inc.title.str.contains(mil_rx)]
# Full-text search (military|defen[cs]e UAV/drone/scenario/application/domain|combat|battlefield|warfare|weapon|munition|soldier|
# reconnaissance|enemy|hostile target|targeting; texts with >= 3 hits read): one benchmark evaluates military systems.
MIL_FULLTEXT = {"2605.18423": "REBAR: defense UAV scenarios, civilian bystanders vs enemy targets (found in full text only; tagged general_or_mixed)"}
MIL_BORDERLINE = {"2503.08241": "HASARD: ViZDoom video-game safe-RL tasks with weapons and neutral units (game combat, not a military system)"}
mrows = [{"arxiv_id": a, "title": tag.loc[a, "title"], "domain_sonnet": tag.loc[a, "domain"], "domain_haiku": tag.loc[a, "haiku_domain"],
          "found_by": "full text", "status": st, "note": n}
         for d, st in ((MIL_FULLTEXT, "military system evaluated"), (MIL_BORDERLINE, "borderline: game combat")) for a, n in d.items()]
pd.DataFrame(mrows).to_csv(os.path.join(RES, "military_benchmarks.csv"), index=False)
for row in rows:
    if row["principle"] in ("P073", "P074", "P077"):
        ids = set(MIL_FULLTEXT)
        row["in_scope_benchmarks_fulltext_military"] = len(ids)
        for k in ("sonnet", "haiku", "both", "any"): row[f"measured_{k}_in_scope_fulltext_military"] = len(bench(R1[k], row["principle"], ids))
ISC = pd.DataFrame(rows); ISC.to_csv(os.path.join(RES, "in_scope_coverage.csv"), index=False)

# ------------------------------------------------------------------ F3
rows = []
for p in STRICT:
    r = {"principle": p, "name": NAME[p], "family": FAM[p]}
    for k in ("sonnet", "haiku", "both", "any"):
        r[f"level1or2_{k}"] = len(bench(R1[k], p)); r[f"central_{k}"] = len(bench(R2[k], p))
    r["central_sonnet2_haiku_ge1"] = len({a for a, q in S2 & H1 if q == p})   # 'central' under the strict rule of 06_analysis.py
    rows.append(r)
CC = pd.DataFrame(rows); CC.to_csv(os.path.join(RES, "central_coverage.csv"), index=False)

# ------------------------------------------------------------------ F4
cls = raw.pivot(index="principle", columns="model", values="primary_class")
UNAN = sorted(cls.index[(cls == "B").all(axis=1)])
anyc = {p: len(bench(R1["any"], p)) for p in NAME}; bothc = {p: len(bench(R1["both"], p)) for p in NAME}
rows = []
for lab, st in (("unanimous_B (all three models)", UNAN), ("STRICT (majority B)", STRICT), ("BROAD", BROAD)):
    rows.append({"set": lab, "principles": len(st),
                 "no_benchmark_any_coder": sum(anyc[p] == 0 for p in st), "one_to_four_any_coder": sum(1 <= anyc[p] <= 4 for p in st),
                 "no_benchmark_both_coders": sum(bothc[p] == 0 for p in st), "one_to_four_both_coders": sum(1 <= bothc[p] <= 4 for p in st),
                 "no_benchmark_ids_any": ";".join(p for p in st if anyc[p] == 0),
                 "of_14_in_set": ";".join(p for p in P14 if p in st)})
TS = pd.DataFrame(rows); TS.to_csv(os.path.join(RES, "testability_sensitivity.csv"), index=False)

# ------------------------------------------------------------------ F5
HEADS = re.compile(r"^\s*(?:[A-Z]?\d*\.?\s*)?(references|bibliography|appendix|appendices|supplementary material|acknowledg(?:e)?ments?)\b", re.I | re.M)
def sections(t):
    """Offsets of the first 'References'/'Bibliography' heading and first 'Appendix' heading (line starts)."""
    ref = app = ack = None
    for m in HEADS.finditer(t):
        w = m.group(1).lower()
        line = t[m.start(): t.find("\n", m.start()) if t.find("\n", m.start()) > 0 else len(t)]
        if len(line.strip()) > 60 or "," in line or "§" in line: continue   # a heading line, not a sentence or a back-reference
        if w in ("references", "bibliography") and ref is None: ref = m.start()
        elif w.startswith("append") or w.startswith("supplementary"):
            if app is None: app = m.start()
        elif w.startswith("acknowledg") and ack is None: ack = m.start()
    return ref, app, ack
rows = []
for a in B:
    t = open(os.path.join(TEXTS, a.replace("/", "_") + ".txt"), encoding="utf-8", errors="replace").read()
    ref, app, ack = sections(t)
    end_main = min([x for x in (ref, app) if x is not None], default=None)   # main body ends at references or appendix
    beyond = max(0, len(t) - HEAD)
    mb = None if end_main is None else max(0, end_main - HEAD)
    rows.append({"arxiv_id": a, "chars": len(t), "long": len(t) > HEAD, "share_read": min(1.0, HEAD / len(t)),
                 "references_at": ref, "appendix_at": app, "acknowledgements_at": ack, "chars_beyond_window": beyond,
                 "main_body_chars_beyond_window": mb})
RW = pd.DataFrame(rows); RW.to_csv(os.path.join(RES, "reading_window.csv"), index=False)
long = RW[RW.long]
samp = sorted(random.Random(F5_SEED).sample(sorted(long.arxiv_id), F5_N))
RW[RW.arxiv_id.isin(samp)].to_csv(os.path.join(RES, "reading_window_sample.csv"), index=False)

# ------------------------------------------------------------------ F6
only_opus = R1["any"] - (S1 | H1)
st = set(STRICT)
F6 = pd.DataFrame([
    {"quantity": "any-coder benchmark-principle codes (Sonnet | Haiku | Opus, level>=1)", "value": len(R1["any"])},
    {"quantity": "codes in Sonnet | Haiku", "value": len(S1 | H1)},
    {"quantity": "codes from Opus only", "value": len(only_opus)},
    {"quantity": "Opus-only codes on STRICT principles", "value": sum(p in st for _, p in only_opus)},
    {"quantity": "papers coded by Opus", "value": codes[codes.coder == "opus"].arxiv_id.nunique()},
    {"quantity": "STRICT principles whose any-coder count changes without Opus", "value":
        sum(len(bench(R1["any"], p)) != len(bench(S1 | H1, p)) for p in STRICT)},
    {"quantity": "STRICT principles with no benchmark: any coder with Opus / without Opus", "value":
        f"{sum(len(bench(R1['any'], p)) == 0 for p in STRICT)} / {sum(len(bench(S1 | H1, p)) == 0 for p in STRICT)}"},
    {"quantity": "STRICT principles with 1-4 benchmarks: any coder with Opus / without Opus", "value":
        f"{sum(1 <= len(bench(R1['any'], p)) <= 4 for p in STRICT)} / {sum(1 <= len(bench(S1 | H1, p)) <= 4 for p in STRICT)}"},
])
F6.to_csv(os.path.join(RES, "any_coder_definition.csv"), index=False)
f6p = [{"principle": p, "name": NAME[p], "any_with_opus": len(bench(R1["any"], p)), "any_without_opus": len(bench(S1 | H1, p))}
       for p in STRICT if len(bench(R1["any"], p)) != len(bench(S1 | H1, p))]

if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 60)
    print("F2 in scope\n", ISC[["principle", "name", "in_scope_benchmarks_sonnet_tag", "measured_both_in_scope", "measured_any_in_scope",
                               "in_scope_benchmarks_sonnet_or_haiku_tag", "measured_both_in_scope_widened", "measured_any_in_scope_widened",
                               "measured_any_all_202"]].to_string())
    print("military by tag or title:", len(mil), "| by full text:", list(MIL_FULLTEXT))
    print(ISC[ISC.principle.isin(["P073", "P074", "P077"])][["principle", "in_scope_benchmarks_fulltext_military", "measured_both_in_scope_fulltext_military", "measured_any_in_scope_fulltext_military"]].to_string())
    print("F3\n", CC.drop(columns=["family"]).to_string())
    print("STRICT central to no benchmark (any coder):", int((CC.central_any == 0).sum()), "| sonnet:", int((CC.central_sonnet == 0).sum()),
          "| both:", int((CC.central_both == 0).sum()))
    print("F4 unanimous B:", len(UNAN), "of 128;", len(set(UNAN) & st), "of the 29 STRICT; unanimous among 14:", [p for p in P14 if p in UNAN])
    print(TS.to_string())
    print("F5 long:", len(long), "of", N, "| median share read of long texts:", round(long.share_read.median(), 4),
          "| median chars all:", int(RW.chars.median()), "| median chars long:", int(long.chars.median()), "| sample:", samp)
    mbk = long.main_body_chars_beyond_window
    print("F5 long texts with a detected references/appendix heading:", int(mbk.notna().sum()), "| main body ends before 60k:",
          int((mbk == 0).sum()), "| main body runs past 60k:", int((mbk > 0).sum()), "| median main-body chars past 60k among those:",
          float(mbk[mbk > 0].median()), "| total main-body chars past window / total chars past window:",
          round(float(mbk.fillna(0).sum() / long.chars_beyond_window.sum()), 4))
    print(RW[RW.arxiv_id.isin(samp)][["arxiv_id", "chars", "share_read", "references_at", "appendix_at", "main_body_chars_beyond_window"]].to_string())
    print(F6.to_string()); print(f6p)
