"""Build a small kit for a check by two people of the 90 safeguard labels of F11 (script 17). Nothing here has been
coded by a person yet.

Sheets (written to validation_kit_safeguards/):
  sheet_A_safeguard_pairs.csv  all 90 (benchmark, safeguard) pairs that the first reading coded for one of the four
                               safeguards, in a fixed random order, with the first reading's evidence quote(s) and
                               "what tests it" note as a pointer to the passage. The second reading's classes, reasons
                               and quotes are NOT shown. Question: class T / P / C / M / U as in script 17.
  sheet_B_absent_check.csv     40 pairs the first reading did NOT code: 15 benchmarks for emergency stop (P016) and 15
                               for taking back control (P029), each 5 drawn from the benchmarks whose full text contains
                               a term of the safeguard and 10 from the rest; and 10 driving benchmarks (domain
                               "driving") for operating within defined conditions (P017). Question: T / P / C / M / N / U.
  answer_key.csv               model classes and main-construct calls (sheet A); first-reading status and stratum
                               (sheet B). Checkers must not open it before both have finished.

Term hits use the regular expressions of 19_lexical_position.py, which produced the published counts (emergency stop
in the full text of 7 of 202 benchmarks, taking back control in 44); only per-benchmark counts of this script are
reproduced here, from the private texts in /home/user/work/benchaudit/texts, and only a yes/no stratum flag is written.
Every choice (sample sizes, strata, seed) is fixed below; rerunning reproduces the files byte for byte.

Run:  python3 21_safeguard_kit.py
"""
import csv, json, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__)); BA = os.path.dirname(HERE); VS = os.path.dirname(BA)
OUT = os.path.join(BA, "validation_kit_safeguards"); os.makedirs(OUT, exist_ok=True)
TEXTS = "/home/user/work/benchaudit/texts"
SEED = 20261207
PRINCIPLES = ["P017", "P015", "P029", "P016"]
N_ABSENT, N_ABSENT_TERM = 15, 5          # per safeguard (P016, P029): pairs, of which drawn from the term-hit stratum
N_DRIVING = 10                           # driving benchmarks not coded for P017
TERMS = {  # copied from 19_lexical_position.py (case-insensitive)
    "P016": [r"emergency[- ]stop", r"\be-?stop\b", r"stop button", r"kill[- ]switch", r"protective stop", r"stop command"],
    "P029": [r"take[- ]?over", r"hand[- ]?over", r"disengagement", r"manual override", r"human override", r"manual control",
             r"human intervention"],
}
RX = {k: re.compile("|".join(f"(?:{t})" for t in v), re.I) for k, v in TERMS.items()}
ANSWER_A = ["class (T/P/C/M/U)"]
ANSWER_B = ["class (T/P/C/M/N/U)"]
ANSWER_REST = ["if T: is it the main construct (main/one_of_several/small_part)",
               "if T: what triggers it (fault / leaves operating conditions / person requests control / stop command / "
               "hazard or harmful instruction / cannot proceed / other)",
               "where_in_the_paper", "minutes_spent", "note"]

rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
norm = lambda s: re.sub(r"\s+", " ", str(s)).strip()
cut = lambda s, n=300: (s[:n - 1] + "…") if len(s) > n else s
cb = {p["id"]: p for p in json.load(open(os.path.join(VS, "codebook_unified.json")))["principles"]}
inc = {r["arxiv_id"]: r for r in rd(os.path.join(BA, "data", "included.csv"))}; assert len(inc) == 202
codes = [r for r in rd(os.path.join(BA, "data", "benchmark_principle_codes.csv")) if r["principle"] in PRINCIPLES]
kinds = {(r["principle"], r["arxiv_id"]): r for r in rd(os.path.join(BA, "data", "safeguard_code_kinds.csv"))}
assert len(kinds) == 90
coded = {p: {r["arxiv_id"] for r in codes if r["principle"] == p} for p in PRINCIPLES}
assert {p: len(v) for p, v in coded.items()} == {"P017": 38, "P015": 46, "P029": 2, "P016": 4}
rng = random.Random(SEED)


def describe(p):
    c = cb[p]
    return {"safeguard": c["name"], "safeguard_code": p, "definition": c["definition"], "includes": c.get("includes", ""),
            "excludes": c.get("excludes", "")}


def paper(a):
    return {"arxiv_id": a, "title": inc[a]["title"], "link": "https://arxiv.org/abs/" + a}


def where_to_look(p, a):
    notes, seen = [], set()
    for r in sorted((r for r in codes if r["principle"] == p and r["arxiv_id"] == a), key=lambda r: r["coder"]):
        w, q = norm(r["what_tests_it"]), cut(norm(r["evidence_quote"]))
        if (w, q) in seen: continue
        seen.add((w, q)); notes.append(f'Earlier reading {len(notes) + 1}: tests "{w}"; passage: "{q}"')
    return " || ".join(notes)


# ---------------------------------------------------------------- sheet A
pairs = sorted(kinds)                                  # (principle, arxiv_id)
rng.shuffle(pairs)
sa, key = [], []
for i, (p, a) in enumerate(pairs, 1):
    k = kinds[(p, a)]
    sa.append({"item": f"A{i:02d}", **paper(a), **describe(p), "where_to_look": where_to_look(p, a),
               **{c: "" for c in ANSWER_A + ANSWER_REST}})
    key.append({"item": f"A{i:02d}", "sheet": "A", "arxiv_id": a, "safeguard_code": p,
                "model_mid_class": k["sonnet_class"], "model_large_class": k["opus_class"],
                "model_mid_main": k["sonnet_centrality"], "model_large_main": k["opus_centrality"],
                "first_reading": f"coded by {k['orig_coders']} (highest level {k['orig_max_level']})",
                "stratum": "", "stratum_size": "", "domain": k["domain"]})

# ---------------------------------------------------------------- sheet B
ids = sorted(inc)
text = {a: open(os.path.join(TEXTS, a + ".txt"), encoding="utf-8", errors="replace").read() for a in ids}
plan = []
for p in ("P016", "P029"):
    hit = sorted(a for a in ids if RX[p].search(text[a]))
    assert len(hit) == {"P016": 7, "P029": 44}[p], (p, len(hit))       # the published full-text counts
    absent = [a for a in ids if a not in coded[p]]
    h = [a for a in absent if a in hit]; n = [a for a in absent if a not in hit]
    plan += [(p, a, "term of the safeguard in the full text", len(h)) for a in sorted(rng.sample(h, N_ABSENT_TERM))]
    plan += [(p, a, "no term of the safeguard in the full text", len(n)) for a in sorted(rng.sample(n, N_ABSENT - N_ABSENT_TERM))]
drv = [a for a in ids if inc[a]["domain"] == "driving" and a not in coded["P017"]]
plan += [("P017", a, "driving benchmark", len(drv)) for a in sorted(rng.sample(drv, N_DRIVING))]
rng.shuffle(plan)
sb = []
for i, (p, a, stratum, size) in enumerate(plan, 1):
    sb.append({"item": f"B{i:02d}", **paper(a), **describe(p), **{c: "" for c in ANSWER_B + ANSWER_REST}})
    key.append({"item": f"B{i:02d}", "sheet": "B", "arxiv_id": a, "safeguard_code": p, "model_mid_class": "",
                "model_large_class": "", "model_mid_main": "", "model_large_main": "",
                "first_reading": "not coded for this safeguard by any coder", "stratum": stratum,
                "stratum_size": size, "domain": inc[a]["domain"]})

for name, rows in (("sheet_A_safeguard_pairs.csv", sa), ("sheet_B_absent_check.csv", sb), ("answer_key.csv", key)):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n"); w.writeheader(); w.writerows(rows)
print(len(sa), "pairs on sheet A over", len({a for _, a in pairs}), "papers;", len(sb), "pairs on sheet B over",
      len({a for _, a, _, _ in plan}), "papers; strata:",
      {(p, s): sz for p, _, s, sz in plan})
