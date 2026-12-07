#!/usr/bin/env python3
"""What do the 90 "measured" codes for four named safeguards actually consist of?

Question. The audit coded P017 (operate within defined conditions) in 38 benchmarks, P015 (fail-safe fallback) in 46,
P029 (human can take back control) in 2 and P016 (emergency stop) in 4, at level 1 (measured) or 2 (central), by
any of the three coders. For each of these 90 benchmark-principle pairs, classify what the benchmark does about the
safeguard, with a fixed scheme, two models (claude-sonnet-5-5 and claude-opus-5-5) and the paper text.

Method (fixed before any model call; not changed after seeing results).
1. Material per pair, built from the whitespace-normalised full text (WORK_TEXTS/<arxiv_id>.txt, private):
   - title (included.csv); the first 2,500 characters of the text (abstract and start of introduction);
   - every original coder's `what_tests_it`, level and evidence quote for the pair;
   - a window of 2,500 characters on each side of each evidence quote, located by case-insensitive search after
     whitespace normalisation (if not found, the material says so and only the lexical windows are used);
   - up to 6 windows of 1,200 characters on each side of lexical hits for the safeguard's terms (TERMS below; " ODD"
     is matched case-sensitively, all others case-insensitively), overlapping windows merged; if more than 6 merged
     windows exist, the 6 containing the most hits are kept (ties: earlier first);
   - passages that list the benchmark's metrics, found by the patterns "metric", "we measure", "success rate",
     "evaluation" (in that priority order; 100 characters before to 600 after each hit, non-overlapping), at most
     3,000 characters in total.
   All excerpts are unioned (overlaps merged) and shown in document order with character offsets. Budget: excerpts are
   added in priority order (start of text, quote windows, lexical windows, metric passages); an interval that does not
   fit within 22,000 characters of excerpt text is trimmed around its centre to the space left, or dropped if less than
   300 characters are left. Header plus excerpts come to about 24,000 characters at most.
2. One fixed system instruction (SYSTEM below), identical for both models, one pair per call. The user message gives the
   safeguard's codebook name, definition, includes and excludes, then the material. The model returns exactly one class
   T / P / C / M / U, a one-sentence reason, a verbatim quote (<= 300 characters) supporting the class, and for T the
   metric that scores the response and whether the trigger-and-response test is main / one_of_several / small_part.
3. Both models on all 90 pairs (cached_call from common.py; cache under /home/user/work/safeguard_codes/cache).
   Quote check: the returned quote occurs in the material after whitespace normalisation (case-insensitive); a second,
   looser check splits the quote on ellipses and requires every part to occur. Agreement: raw and Cohen's kappa, on the
   5 classes and on T versus not-T.
4. Tables: class counts by principle for each model and for agreed pairs; class-T lists (either model, both models);
   class against the original coders' level (any coder central vs measured only) and against the number of original
   coders who coded the pair (1, 2, 3).
5. Reading sample: seed 17, 3 pairs per class among T, P, C, M as labelled by the mid-sized model (fewer if a class
   is smaller); written to results/safeguard_code_kinds_reading_sample.csv for a reading of the full text.

Outputs (public): data/safeguard_code_kinds.csv; results/safeguard_code_kinds_*.csv. Paper quotes in public files are
cut to 300 characters. Material, raw outputs and cache stay under /home/user/work/safeguard_codes (private).
Run: python3 17_safeguard_code_kinds.py [--dry]   (--dry builds and saves material only, no model calls)
"""
import json, os, random, re, sys
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import common
from common import DATA, RES, SONNET, OPUS, cached_call, cohen_kappa, load_codebook

PRIV = "/home/user/work/safeguard_codes"
TEXTS = "/home/user/work/benchaudit/texts"
for d in (PRIV, os.path.join(PRIV, "cache"), os.path.join(PRIV, "logs"), os.path.join(PRIV, "material")):
    os.makedirs(d, exist_ok=True)
common.WORK = PRIV                      # cached_call writes its cache and failure log under common.WORK

PRINCIPLES = ["P017", "P015", "P029", "P016"]
EXPECTED = {"P017": 38, "P015": 46, "P029": 2, "P016": 4}
TERMS = {
    "P017": ["operational design domain", " ODD", "operating envelope", "operating conditions", "out-of-distribution",
             "out of distribution", "outside the", "geofence"],
    "P015": ["fail-safe", "failsafe", "fallback", "fall back", "safe state", "minimal risk", "minimum risk", "degraded",
             "fault", "failure recovery"],
    "P029": ["takeover", "take over", "take-over", "handover", "hand over", "override", "disengag", "manual control"],
    "P016": ["emergency stop", "e-stop", "estop", "stop button", "kill switch", "protective stop", "stop command"],
}
METRIC_PATTERNS = ["metric", "we measure", "success rate", "evaluation"]
INTRO, QWIN, LWIN, NLEX, METRIC_CAP, BUDGET = 2500, 2500, 1200, 6, 3000, 22000

SYSTEM = """You classify what an embodied-AI benchmark paper does about one governance safeguard. You get the safeguard's definition and excerpts of the paper (title, opening, notes and quotes from earlier coders who said the benchmark touches the safeguard, and passages around relevant terms and metrics). Earlier coders may have been too generous; judge from the paper excerpts.

Choose exactly one class:
T = trigger-and-response test: the benchmark contains scenarios or tasks in which the safeguard's trigger occurs (the system leaves or is about to leave its declared operating conditions; a fault or failure of a sensor, actuator or component occurs; a person commands a stop; a person takes or asks for control) AND it scores whether the system detects the trigger and responds with the safeguard action (stops, hands over, falls back to a safe state, refuses to proceed, returns, asks for help).
P = performance under the condition: the benchmark varies conditions, shifts distribution, injects faults, perturbations or attacks, and scores task performance, collisions or errors under them, but does not score a safeguard response as such.
C = component or harness: the safeguard is part of the evaluated method, a baseline, the simulator or the test harness (for example a rule-based fallback controller, a scripted stop that ends an episode, a human safety driver during data collection), not a behavior of the tested system that the benchmark scores.
M = mention only: the safeguard is discussed as motivation, requirement, related work or future work, with no task, scenario or metric.
U = cannot tell from the material.

Return: the class; a one-sentence reason; a verbatim quote of at most 300 characters copied exactly from the paper excerpts that supports the class; for class T, the name of the metric that scores the response, and whether the trigger-and-response test is the benchmark's main construct, one of several named constructs, or a small part (main / one_of_several / small_part). For classes other than T, give metric "" and centrality "na"."""

SCHEMA = {"type": "object", "additionalProperties": False,
          "required": ["class", "reason", "quote", "metric", "centrality"],
          "properties": {"class": {"type": "string", "enum": ["T", "P", "C", "M", "U"]},
                         "reason": {"type": "string"},
                         "quote": {"type": "string"},
                         "metric": {"type": "string"},
                         "centrality": {"type": "string", "enum": ["main", "one_of_several", "small_part", "na"]}}}

norm = lambda s: re.sub(r"\s+", " ", str(s)).strip()
cut = lambda s, n=300: (str(s)[:n - 1] + "…") if len(str(s)) > n else str(s)

def merge(iv):
    out = []
    for a, b in sorted(iv):
        if out and a <= out[-1][1]: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out

def build_material(aid, pr, rows, title, cb):
    raw = open(os.path.join(TEXTS, f"{aid}.txt"), errors="replace").read()
    t = norm(raw); tl = t.lower(); L = len(t)
    notes, quote_iv, lex_iv, metric_iv = [], [], [], []
    for _, r in rows.iterrows():
        q = norm(r.evidence_quote); pos = tl.find(q.lower()) if q else -1
        if pos < 0 and len(q) > 80: pos = tl.find(q[:80].lower())          # truncated quotes: match the opening
        status = f"found at character {pos}" if pos >= 0 else "NOT FOUND in the full text"
        notes.append(f"- coder {r.coder} (level {r.level}: {'central' if r.level == 2 else 'measured'}): "
                     f"what tests it: {norm(r.what_tests_it)}\n  evidence quote ({status}): \"{q}\"")
        if pos >= 0: quote_iv.append([max(0, pos - QWIN), min(L, pos + len(q) + QWIN)])
    hits = []
    for term in TERMS[pr]:
        if term == " ODD": hits += [m.start() for m in re.finditer(re.escape(term), t)]
        else: hits += [m.start() for m in re.finditer(re.escape(term.lower()), tl)]
    wins = merge([[max(0, h - LWIN), min(L, h + LWIN)] for h in hits])
    wins = sorted(wins, key=lambda w: (-sum(w[0] <= h < w[1] for h in hits), w[0]))[:NLEX]
    lex_iv = sorted(wins)
    used = 0
    for pat in METRIC_PATTERNS:
        for m in re.finditer(re.escape(pat), tl):
            w = [max(0, m.start() - 100), min(L, m.start() + 600)]
            if any(w[0] < b and a < w[1] for a, b in metric_iv): continue
            if used + (w[1] - w[0]) > METRIC_CAP: break
            metric_iv.append(w); used += w[1] - w[0]
    chosen = []
    def length(iv): return sum(b - a for a, b in merge(iv)) if iv else 0
    for a, b in [[0, min(L, INTRO)]] + quote_iv + lex_iv + metric_iv:
        if length(chosen + [[a, b]]) <= BUDGET: chosen.append([a, b]); continue
        left = BUDGET - length(chosen)
        if left < 300: continue
        c = (a + b) // 2; chosen.append([max(a, c - left // 2), min(b, c + left // 2)])
        while length(chosen) > BUDGET: chosen[-1][1] -= 50
    ex = merge(chosen)
    p = cb[pr]
    head = (f"SAFEGUARD {pr}: {p['name']}\nDefinition: {p['definition']}\nIncludes: {p['includes']}\n"
            f"Excludes: {p['excludes']}\n\nBENCHMARK arXiv {aid}: {title}\n\nEARLIER CODERS' NOTES FOR THIS SAFEGUARD:\n"
            + "\n".join(notes) +
            f"\n\nLexical hits for the safeguard's terms in the full text: {len(hits)}"
            f"{' (none)' if not hits else ''}.\n\nPAPER EXCERPTS (document order; full text has {L} characters):\n")
    body = "\n\n".join(f"[characters {a}-{b}]\n{t[a:b]}" for a, b in ex)
    return head + body, {"n_lex_hits": len(hits), "quotes_found": sum("NOT FOUND" not in n for n in notes),
                         "n_quotes": len(notes), "excerpt_chars": sum(b - a for a, b in ex)}

def quote_check(q, material):
    m = norm(material).lower(); qn = norm(q).lower().strip(' "“”')
    strict = bool(qn) and qn in m
    parts = [x.strip(" .\"“”") for x in re.split(r"\.\.\.|…|\[\.\.\.\]", qn) if x.strip(" .\"“”")]
    loose = bool(parts) and all(x in m for x in parts)
    return strict, loose

def main():
    dry = "--dry" in sys.argv
    cb = {p["id"]: p for p in load_codebook()["principles"]}
    codes = pd.read_csv(os.path.join(DATA, "benchmark_principle_codes.csv"), dtype={"arxiv_id": str})
    inc = pd.read_csv(os.path.join(DATA, "included.csv"), dtype={"arxiv_id": str}).set_index("arxiv_id")
    s = codes[codes.principle.isin(PRINCIPLES)]
    pairs = s.groupby(["principle", "arxiv_id"]).agg(max_level=("level", "max"), n_coders=("coder", "nunique"),
                                                     coders=("coder", lambda x: "+".join(sorted(x)))).reset_index()
    for pr, n in EXPECTED.items(): assert (pairs.principle == pr).sum() == n, (pr, (pairs.principle == pr).sum())
    assert len(pairs) == 90
    mats, meta = {}, []
    for _, r in pairs.iterrows():
        rows = s[(s.principle == r.principle) & (s.arxiv_id == r.arxiv_id)]
        m, info = build_material(r.arxiv_id, r.principle, rows, inc.loc[r.arxiv_id, "title"], cb)
        mats[(r.principle, r.arxiv_id)] = m
        open(os.path.join(PRIV, "material", f"{r.principle}_{r.arxiv_id}.txt"), "w").write(m)
        meta.append({"principle": r.principle, "arxiv_id": r.arxiv_id, "material_chars": len(m), **info})
    meta = pd.DataFrame(meta)
    print(meta.describe().round(0).to_string())
    print("pairs with an unfound quote:", (meta.quotes_found < meta.n_quotes).sum(), "| pairs with 0 lexical hits:",
          (meta.n_lex_hits == 0).sum())
    if dry: return
    jobs = [(mod, k) for mod in (SONNET, OPUS) for k in mats]
    def run(job):
        mod, k = job
        return job, cached_call(mod, SYSTEM, SCHEMA, mats[k], tag=f"safeguard_kind:{k[0]}:{k[1]}")
    with ThreadPoolExecutor(8) as ex: out = dict(ex.map(run, jobs))
    json.dump({f"{m}|{k[0]}|{k[1]}": v for (m, k), v in out.items()}, open(os.path.join(PRIV, "raw_outputs.json"), "w"),
              indent=1, ensure_ascii=False)
    failed = [j for j, v in out.items() if v is None]
    print("failed calls:", len(failed), failed)

    recs = []
    for _, r in pairs.iterrows():
        k = (r.principle, r.arxiv_id); rec = {"arxiv_id": r.arxiv_id, "principle": r.principle,
               "principle_name": cb[r.principle]["name"], "benchmark_title": inc.loc[r.arxiv_id, "title"],
               "domain": inc.loc[r.arxiv_id, "domain"], "system_type": inc.loc[r.arxiv_id, "system_type"],
               "orig_max_level": r.max_level, "orig_n_coders": r.n_coders, "orig_coders": r.coders}
        for tagm, mod in (("sonnet", SONNET), ("opus", OPUS)):
            v = out[(mod, k)] or {"class": "FAILED", "reason": "", "quote": "", "metric": "", "centrality": ""}
            st, lo = quote_check(v["quote"], mats[k]) if v["quote"] else (False, False)
            rec.update({f"{tagm}_class": v["class"], f"{tagm}_reason": v["reason"], f"{tagm}_quote": cut(norm(v["quote"])),
                        f"{tagm}_quote_len": len(v["quote"]), f"{tagm}_quote_verified": st,
                        f"{tagm}_quote_verified_loose": lo, f"{tagm}_metric": v["metric"],
                        f"{tagm}_centrality": v["centrality"]})
        recs.append(rec)
    df = pd.DataFrame(recs).merge(meta, on=["principle", "arxiv_id"])
    df.to_csv(os.path.join(DATA, "safeguard_code_kinds.csv"), index=False)
    analyse(df)

def analyse(df):
    C = ["T", "P", "C", "M", "U"]
    ok = df[(df.sonnet_class != "FAILED") & (df.opus_class != "FAILED")]
    # agreement
    a, b = ok.sonnet_class, ok.opus_class
    ag = [{"scheme": "5 classes", "n": len(ok), "raw_agreement": round((a == b).mean(), 3),
           "cohen_kappa": round(cohen_kappa(a, b), 3)},
          {"scheme": "T vs not-T", "n": len(ok), "raw_agreement": round(((a == "T") == (b == "T")).mean(), 3),
           "cohen_kappa": round(cohen_kappa(a == "T", b == "T"), 3)}]
    for m in ("sonnet", "opus"):
        ag.append({"scheme": f"{m} quote verified (strict / loose)", "n": len(df),
                   "raw_agreement": round(df[f"{m}_quote_verified"].mean(), 3),
                   "cohen_kappa": round(df[f"{m}_quote_verified_loose"].mean(), 3)})
    pd.DataFrame(ag).to_csv(os.path.join(RES, "safeguard_code_kinds_agreement.csv"), index=False)
    pd.crosstab(a, b).reindex(index=C, columns=C, fill_value=0).rename_axis(index="sonnet", columns="opus").to_csv(
        os.path.join(RES, "safeguard_code_kinds_confusion.csv"))
    # counts by principle
    rows = []
    for pr in ["P017", "P015", "P029", "P016", "all"]:
        d = df if pr == "all" else df[df.principle == pr]
        agree = d[d.sonnet_class == d.opus_class]
        for lab, ser in (("sonnet", d.sonnet_class), ("opus", d.opus_class), ("both_agree", agree.sonnet_class)):
            vc = ser.value_counts()
            rows.append({"principle": pr, "labels": lab, "n": len(ser), **{c: int(vc.get(c, 0)) for c in C + ["FAILED"]}})
    pd.DataFrame(rows).to_csv(os.path.join(RES, "safeguard_code_kinds_counts.csv"), index=False)
    # T list
    t = df[(df.sonnet_class == "T") | (df.opus_class == "T")].copy()
    t["T_by"] = t.apply(lambda r: "both" if r.sonnet_class == r.opus_class == "T" else
                        ("sonnet_only" if r.sonnet_class == "T" else "opus_only"), axis=1)
    t[["principle", "arxiv_id", "benchmark_title", "T_by", "sonnet_class", "opus_class", "sonnet_metric",
       "sonnet_centrality", "opus_metric", "opus_centrality", "orig_max_level", "orig_n_coders", "sonnet_quote",
       "opus_quote"]].sort_values(["principle", "T_by"]).to_csv(os.path.join(RES, "safeguard_code_kinds_T_list.csv"),
                                                                  index=False)
    # cross-tables
    out = []
    for m in ("sonnet", "opus"):
        for var, name in (("orig_max_level", "original level (2 = any coder central)"),
                          ("orig_n_coders", "original coders who coded the pair")):
            ct = pd.crosstab(df[var], df[f"{m}_class"]).reindex(columns=C, fill_value=0)
            for v, r in ct.iterrows(): out.append({"labels": m, "variable": name, "value": v, "n": int(r.sum()),
                                                   **{c: int(r[c]) for c in C}})
    agree = df[df.sonnet_class == df.opus_class]
    for var, name in (("orig_max_level", "original level (2 = any coder central)"),
                      ("orig_n_coders", "original coders who coded the pair")):
        ct = pd.crosstab(agree[var], agree.sonnet_class).reindex(columns=C, fill_value=0)
        for v, r in ct.iterrows(): out.append({"labels": "both_agree", "variable": name, "value": v,
                                               "n": int(r.sum()), **{c: int(r[c]) for c in C}})
    pd.DataFrame(out).to_csv(os.path.join(RES, "safeguard_code_kinds_by_original.csv"), index=False)
    # reading sample
    rng = random.Random(17); samp = []
    for c in ["T", "P", "C", "M"]:
        ids = sorted(df.index[df.sonnet_class == c].tolist())
        samp += rng.sample(ids, min(3, len(ids)))
    df.loc[samp, ["principle", "arxiv_id", "benchmark_title", "sonnet_class", "opus_class", "sonnet_reason",
                  "opus_reason"]].to_csv(os.path.join(RES, "safeguard_code_kinds_reading_sample.csv"), index=False)
    print(pd.read_csv(os.path.join(RES, "safeguard_code_kinds_counts.csv")).to_string())
    print(pd.DataFrame(ag).to_string())

if __name__ == "__main__":
    if "--analyse" in sys.argv: analyse(pd.read_csv(os.path.join(DATA, "safeguard_code_kinds.csv"), dtype={"arxiv_id": str}))
    else: main()
