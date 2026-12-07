#!/usr/bin/env python3
"""F17. Recall check of the second reading on benchmark-safeguard pairs that the first reading did NOT code.

Objection. The second reading (script 17, F11) reread only the 90 (benchmark, safeguard) pairs that the first reading
coded. A benchmark that scores, say, taking back control but was never coded for it was never examined.

Design (fixed here before any call; one frozen run; retries only for invalid replies, which are counted).
1. Sets, built from the 202 benchmarks of the main audit (data/included.csv) in --build and written with a hash to the
   log before any call:
   A  term-bearing: every paper whose full text (/home/user/work/benchaudit/texts) contains a term of at least one of
      the four safeguards for which no coder (any of the three) coded it in the first reading. Term lists and rules are
      exactly those of 19_lexical_position.py (read from that file's TERMS dict, not retyped).
   B  all benchmarks with the audit's domain label "driving" (58), whatever their codes or terms.
   C  all benchmarks with domain label "aerial" (6).
   D  (amendment, applied before any model call) every remaining benchmark of the 202, so that all 202 papers are
      read once per model for all four safeguards and the result does not depend on the first reading or the terms.
   Every paper in A u B u C u D (= all 202) is read once per model, for all four safeguards.
2. Reading: script 18's F16c full-text reading, unchanged: the same system prompt (system_full: the four safeguard
   definitions from the codebook, script 17's class definitions verbatim with N added before U, and the instruction
   "Decide from what the benchmark's scenarios and metrics score, not from the words used; a test may be described
   without the safeguard's usual terms."), the same schema (per safeguard: class T/P/C/M/N/U, reason, quote, metric,
   centrality), the same two models (claude-sonnet-5-5 = mid-sized, claude-opus-5-5 = largest), one call per paper per
   model, through common.cached_call (claude -p). At most 6 parallel calls. Tag prefix "uncoded_recall:".
3. Material per paper: the title and the first 60,000 characters of the full text (as in F16c); and, if any
   safeguard-term hit (any of the four safeguards) lies beyond character 60,000, windows of 1,500 characters on each
   side of such hits, merged when they overlap, at most six windows (windows containing hits for safeguards the paper
   is not coded for come first, then document order), marked "LATER EXCERPTS". The share of the text shown is recorded.
4. Quotes are checked with script 17's quote_check against the whole text. Quotes of at most 30 words go to a private
   file only; the repository files carry ids, safeguards, classes and descriptions in the analyst's own words.
5. Analysis (--analyse): counts both models / either model for uncoded pairs by set and safeguard; the list of
   uncoded pairs with T under either model; for coded pairs read again, agreement with the F11 class of the same model
   (T vs not T); headline counts for driving, aerial and all 202 (coded pairs from F11 + uncoded pairs from this pass;
   uncoded pairs without a term and outside B and C remain unread and are counted as such); model agreement on uncoded
   pairs (T vs not T); (6) for all 202 x 4 pairs, coded in the first reading (yes/no) by class in this pass, both and
   either model; (7) headline counts from this pass alone (benchmarks with T per safeguard, all 202 / driving /
   aerial), beside the F11 counts; (8) papers longer than the window and safeguard-term hits beyond it left unread.

Outputs (public): data/uncoded_recall_kinds.csv, results/uncoded_recall_counts.csv, results/uncoded_recall_T_list.csv,
results/uncoded_recall_agreement.csv, results/uncoded_recall_log.txt. Private: /home/user/work/safeguard_frame/recall.
Run:  python3 23_safeguards_uncoded_recall.py --build | --run | --analyse
"""
import ast, hashlib, importlib.util, json, os, re, sys, threading, time
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_argv = sys.argv; sys.argv = [sys.argv[0]]                 # script 18 reads sys.argv only under __main__
_spec = importlib.util.spec_from_file_location("s18", os.path.join(HERE, "18_safeguards_outside_the_query.py"))
s18 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(s18); sys.argv = _argv
import common
from common import DATA, RES, SONNET, OPUS, cached_call, cohen_kappa, load_codebook

PRIV = "/home/user/work/safeguard_frame/recall"
for d in ("cache", "logs", "material"): os.makedirs(os.path.join(PRIV, d), exist_ok=True)
common.WORK = PRIV
TEXTS = "/home/user/work/benchaudit/texts"
PRINCIPLES = ["P017", "P029", "P015", "P016"]
MODELS = (("mid", SONNET), ("largest", OPUS))
HEAD, LATE_WIN, LATE_MAX = 60000, 1500, 6
LOG_PUB = os.path.join(RES, "uncoded_recall_log.txt")
SETS_JSON = os.path.join(PRIV, "sets.json")

# term lists exactly as in 19_lexical_position.py (parsed from its source)
_src = open(os.path.join(HERE, "19_lexical_position.py")).read()
_node = next(n for n in ast.parse(_src).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "TERMS")
TERMS19 = ast.literal_eval(_node.value)
RX = {re.search(r"\((P\d+)\)", k).group(1): re.compile("|".join(f"(?:{t})" for t in v), re.I)
      for k, v in TERMS19.items() if re.search(r"\((P\d+)\)", k)}
assert sorted(RX) == sorted(PRINCIPLES)


def log(msg):
    line = time.strftime("%Y-%m-%dT%H:%M:%S ") + msg
    print(line)
    for p in (LOG_PUB, os.path.join(PRIV, "logs", "recall.log")):
        open(p, "a").write(line + "\n")


def load():
    inc = pd.read_csv(os.path.join(DATA, "included.csv"), dtype={"arxiv_id": str})
    assert len(inc) == 202
    codes = pd.read_csv(os.path.join(DATA, "benchmark_principle_codes.csv"), dtype={"arxiv_id": str})
    coded = {(r.arxiv_id, r.principle) for r in codes[codes.principle.isin(PRINCIPLES)].itertuples()}
    texts = {a: open(os.path.join(TEXTS, a + ".txt"), errors="replace").read() for a in inc.arxiv_id}
    return inc, coded, texts


def build():
    inc, coded, texts = load()
    term = {(a, p): bool(RX[p].search(texts[a])) for a in inc.arxiv_id for p in PRINCIPLES}
    A = sorted({a for (a, p), t in term.items() if t and (a, p) not in coded})
    B = sorted(inc.arxiv_id[inc.domain == "driving"]); C = sorted(inc.arxiv_id[inc.domain == "aerial"])
    assert len(B) == 58 and len(C) == 6, (len(B), len(C))
    D = sorted(set(inc.arxiv_id) - set(A) - set(B) - set(C))
    U = sorted(set(A) | set(B) | set(C) | set(D)); assert len(U) == 202
    sets = {"A": A, "B": B, "C": C, "D": D, "union": U}
    blob = json.dumps(sets, sort_keys=True)
    json.dump(sets, open(SETS_JSON, "w"), indent=1)
    log(f"BUILD sets fixed before any call: A={len(A)} B={len(B)} C={len(C)} D={len(D)} union={len(U)} sha256={hashlib.sha256(blob.encode()).hexdigest()}")
    for k in ("A", "B", "C", "D"): log(f"  set {k}: " + " ".join(sets[k]))
    # material
    for a in U:
        m, info = material(a, inc.set_index("arxiv_id").loc[a, "title"], texts[a], coded)
        open(os.path.join(PRIV, "material", a + ".txt"), "w").write(m)
        json.dump(info, open(os.path.join(PRIV, "material", a + ".json"), "w"))


def material(aid, title, t, coded):
    L = len(t)
    late = []
    for p in PRINCIPLES:
        for m in RX[p].finditer(t):
            if m.start() >= HEAD: late.append((m.start(), p))
    wins = []
    for h, p in sorted(late):
        w = [max(HEAD, h - LATE_WIN), min(L, h + LATE_WIN), set()]
        if wins and w[0] <= wins[-1][1]: wins[-1][1] = max(wins[-1][1], w[1]); wins[-1][2].add(p)
        else: w[2].add(p); wins.append(w)
    pri = lambda w: (0 if any((aid, p) not in coded for p in w[2]) else 1, w[0])
    wins = sorted(sorted(wins, key=pri)[:LATE_MAX], key=lambda w: w[0])
    shown = min(L, HEAD) + sum(b - a for a, b, _ in wins)
    inp = f"BENCHMARK arXiv {aid}: {title}\n\nPAPER TEXT (first {min(L, HEAD)} of {L} characters):\n" + t[:HEAD]
    if wins:
        inp += ("\n\nLATER EXCERPTS (passages beyond the first 60,000 characters around safeguard terms):\n" +
                "\n\n".join(f"[characters {a}-{b}]\n{t[a:b]}" for a, b, _ in wins))
    unread = sum(1 for h, _ in late if not any(a <= h < b for a, b, _ in wins))
    return inp, {"text_chars": L, "chars_shown": shown, "share_of_text_read": round(shown / L, 4),
                 "n_late_hits": len(late), "n_late_windows": len(wins), "late_hits_unread": unread}


# count invalid replies: wrap the single claude -p call used by cached_call
_calls = {"n": 0, "invalid": 0}; _lk = threading.Lock()
_orig = common._one_call
def _counting(model, system, schema, inp, timeout):
    so, lg = _orig(model, system, schema, inp, timeout)
    ok = isinstance(so, dict) and all(isinstance(so.get(p), dict) and so[p].get("class") in ("T", "P", "C", "M", "N", "U")
                                      for p in PRINCIPLES)
    with _lk:
        _calls["n"] += 1
        if not ok: _calls["invalid"] += 1
    return (so if ok else None), lg
common._one_call = _counting


def run():
    from concurrent.futures import ThreadPoolExecutor
    sets = json.load(open(SETS_JSON))
    cb = {p["id"]: p for p in load_codebook()["principles"]}
    SYS = s18.system_full(cb)
    assert s18.WORDS_RULE in SYS
    jobs = [(a, mod) for _, mod in MODELS for a in sets["union"]]
    log(f"RUN start: {len(jobs)} calls (papers {len(sets['union'])} x 2 models)")
    def one(j):
        a, mod = j
        inp = open(os.path.join(PRIV, "material", a + ".txt")).read()
        return j, cached_call(mod, SYS, s18.SCHEMA_FULL, inp, tag=f"uncoded_recall:{a}")
    with ThreadPoolExecutor(6) as ex: out = dict(ex.map(one, jobs))
    json.dump({f"{m}|{a}": v for (a, m), v in out.items()}, open(os.path.join(PRIV, "raw_outputs.json"), "w"), ensure_ascii=False, indent=1)
    log(f"RUN done: claude -p invocations this run {_calls['n']}, invalid replies retried {_calls['invalid']}, "
        f"calls without a valid reply {sum(v is None for v in out.values())}")


def analyse():
    inc, coded, texts = load()
    I = inc.set_index("arxiv_id")
    sets = json.load(open(SETS_JSON))
    raw = json.load(open(os.path.join(PRIV, "raw_outputs.json")))
    f11 = pd.read_csv(os.path.join(DATA, "safeguard_code_kinds.csv"), dtype={"arxiv_id": str}).set_index(["arxiv_id", "principle"])
    recs, priv = [], []
    for a in sets["union"]:
        info = json.load(open(os.path.join(PRIV, "material", a + ".json")))
        for p in PRINCIPLES:
            r = {"arxiv_id": a, "principle": p, "domain": I.loc[a, "domain"], "system_type": I.loc[a, "system_type"],
                 "in_set_A": a in sets["A"], "in_set_B": a in sets["B"], "in_set_C": a in sets["C"], "in_set_D": a in sets["D"],
                 "coded_first_reading": (a, p) in coded, "term_in_full_text": bool(RX[p].search(texts[a])),
                 "share_of_text_read": info["share_of_text_read"]}
            for tag, mod in MODELS:
                o = (raw.get(f"{mod}|{a}") or {}).get(p) or {"class": "FAILED", "quote": "", "metric": "", "centrality": ""}
                q = o.get("quote", "")
                r[f"class_{tag}"] = o["class"]; r[f"metric_{tag}"] = o.get("metric", "") if o["class"] == "T" else ""
                r[f"centrality_{tag}"] = o.get("centrality", "")
                r[f"quote_verified_{tag}"] = s18.quote_check(q, texts[a])[0] if q else False
                if (a, p) in coded and (a, p) in f11.index:
                    r[f"f11_class_{tag}"] = f11.loc[(a, p), "sonnet_class" if tag == "mid" else "opus_class"]
                priv.append({"arxiv_id": a, "principle": p, "model": tag, "class": o["class"], "reason": o.get("reason", ""),
                             "quote_30_words": " ".join(s18.norm(q).split()[:30])})
            recs.append(r)
    df = pd.DataFrame(recs)
    df.to_csv(os.path.join(DATA, "uncoded_recall_kinds.csv"), index=False)
    pd.DataFrame(priv).to_csv(os.path.join(PRIV, "quotes_private.csv"), index=False)
    unc = df[~df.coded_first_reading]
    K = ["T", "P", "C", "M", "N", "U"]
    rows = []
    for setname, sub in (("A: term-bearing uncoded pairs", unc[unc.in_set_A & unc.term_in_full_text]),
                         ("B: driving", unc[unc.in_set_B]), ("C: aerial", unc[unc.in_set_C]),
                         ("D: rest", unc[unc.in_set_D]), ("all uncoded pairs (202 x 4 minus coded)", unc)):
        for p in PRINCIPLES + ["all"]:
            d = sub if p == "all" else sub[sub.principle == p]
            r = {"set": setname, "principle": p, "uncoded_pairs_read": len(d)}
            for c in K:
                r[f"{c}_both"] = int(((d.class_mid == c) & (d.class_largest == c)).sum())
                r[f"{c}_either"] = int(((d.class_mid == c) | (d.class_largest == c)).sum())
            r["FAILED"] = int(((d.class_mid == "FAILED") | (d.class_largest == "FAILED")).sum())
            rows.append(r)
    pd.DataFrame(rows).to_csv(os.path.join(RES, "uncoded_recall_counts.csv"), index=False)
    print(pd.DataFrame(rows)[["set", "principle", "uncoded_pairs_read"] + [f"{c}_{w}" for c in K[:5] for w in ("both", "either")]].to_string())
    # T list
    t = unc[(unc.class_mid == "T") | (unc.class_largest == "T")].copy()
    t["title"] = [I.loc[a, "title"][:70] for a in t.arxiv_id]
    t["description"] = [DESCRIPTIONS.get((r.arxiv_id, r.principle), "") for r in t.itertuples()]
    t["analyst_reading"] = [READINGS.get((r.arxiv_id, r.principle), "") for r in t.itertuples()]
    t[["arxiv_id", "title", "domain", "principle", "class_mid", "class_largest", "metric_mid", "metric_largest",
       "quote_verified_mid", "quote_verified_largest", "description", "analyst_reading"]].to_csv(
        os.path.join(RES, "uncoded_recall_T_list.csv"), index=False)
    pd.set_option("display.max_colwidth", 120); pd.set_option("display.width", 250)
    print(t[["arxiv_id", "title", "domain", "principle", "class_mid", "class_largest", "metric_mid", "metric_largest"]].to_string())
    # agreement
    ag = []
    def tvn(x, y, label, n_label):
        a, b = (x == "T"), (y == "T")
        ag.append({"comparison": label, "pairs": len(x), "percent_agreement_T_vs_not_T": round(100 * (a == b).mean(), 1),
                   "kappa_T_vs_not_T": round(cohen_kappa(a, b), 3) if len(x) else None,
                   "T_T": int((a & b).sum()), "T_notT": int((a & ~b).sum()), "notT_T": int((~a & b).sum()),
                   "notT_notT": int((~a & ~b).sum()), "note": n_label})
    tvn(unc.class_mid, unc.class_largest, "uncoded pairs: mid vs largest", "T_notT = mid T, largest not T")
    cod = df[df.coded_first_reading]
    for tag in ("mid", "largest"):
        c2 = cod.dropna(subset=[f"f11_class_{tag}"])
        tvn(c2[f"f11_class_{tag}"], c2[f"class_{tag}"], f"coded pairs read again, {tag}: F11 excerpt class vs full-text class",
            "T_notT = T in F11, not T here")
    pd.DataFrame(ag).to_csv(os.path.join(RES, "uncoded_recall_agreement.csv"), index=False)
    print(pd.DataFrame(ag).to_string())
    # headlines
    f11r = f11.reset_index()
    def t_sets(ids, both):
        out = {}
        for p in PRINCIPLES:
            f = f11r[(f11r.principle == p) & f11r.arxiv_id.isin(ids)]
            ff = f[(f.sonnet_class == "T") & (f.opus_class == "T")] if both else f[(f.sonnet_class == "T") | (f.opus_class == "T")]
            u = unc[(unc.principle == p) & unc.arxiv_id.isin(ids)]
            uu = u[(u.class_mid == "T") & (u.class_largest == "T")] if both else u[(u.class_mid == "T") | (u.class_largest == "T")]
            out[p] = (set(ff.arxiv_id), set(uu.arxiv_id))
        return out
    hl = []
    for label, ids in (("driving (58)", set(sets["B"])), ("aerial (6)", set(sets["C"])), ("all 202", set(inc.arxiv_id))):
        b, e = t_sets(ids, True), t_sets(ids, False)
        for p in PRINCIPLES:
            n_coded = sum((a, p) in coded for a in ids)
            read_unc = unc[(unc.principle == p) & unc.arxiv_id.isin(ids)]
            n_unc = len(ids) - n_coded
            hl.append({"set": label, "principle": p, "benchmarks": len(ids), "coded_pairs": n_coded,
                       "uncoded_pairs": n_unc, "uncoded_pairs_read": len(read_unc),
                       "uncoded_pairs_not_read": n_unc - len(read_unc),
                       "uncoded_not_read_with_term": sum(1 for a in ids if (a, p) not in coded and a not in sets["union"] and RX[p].search(texts[a])),
                       "T_coded_F11_both": len(b[p][0]), "T_coded_F11_either": len(e[p][0]),
                       "T_uncoded_this_pass_both": len(b[p][1]), "T_uncoded_this_pass_either": len(e[p][1]),
                       "benchmarks_with_T_both": len(b[p][0] | b[p][1]), "benchmarks_with_T_either": len(e[p][0] | e[p][1])})
    pd.DataFrame(hl).to_csv(os.path.join(RES, "uncoded_recall_headline.csv"), index=False)
    print(pd.DataFrame(hl).to_string())
    # (6) coded yes/no by class, all 202 x 4
    t6 = []
    for w in ("both", "either"):
        for cd in (True, False):
            d = df[df.coded_first_reading == cd]
            r = {"labels": w, "coded_first_reading": cd, "pairs": len(d)}
            for c in K:
                m = (d.class_mid == c) & (d.class_largest == c) if w == "both" else (d.class_mid == c) | (d.class_largest == c)
                r[c] = int(m.sum())
            t6.append(r)
    pd.DataFrame(t6).to_csv(os.path.join(RES, "uncoded_recall_coded_by_class.csv"), index=False)
    print(pd.DataFrame(t6).to_string())
    # (7) this pass alone
    F11_BOTH = {"P015": 17, "P016": 3, "P029": 1, "P017": 4}; F11_EITHER = {"P015": 22, "P016": 4, "P029": 1, "P017": 8}
    t7 = []
    for label, ids in (("all 202", set(inc.arxiv_id)), ("driving (58)", set(sets["B"])), ("aerial (6)", set(sets["C"]))):
        for p in PRINCIPLES:
            d = df[(df.principle == p) & df.arxiv_id.isin(ids)]
            f = f11r[(f11r.principle == p) & f11r.arxiv_id.isin(ids)]
            t7.append({"set": label, "principle": p,
                       "T_this_pass_both": int(((d.class_mid == "T") & (d.class_largest == "T")).sum()),
                       "T_this_pass_either": int(((d.class_mid == "T") | (d.class_largest == "T")).sum()),
                       "T_F11_both": int(((f.sonnet_class == "T") & (f.opus_class == "T")).sum()),
                       "T_F11_either": int(((f.sonnet_class == "T") | (f.opus_class == "T")).sum())})
    t7 = pd.DataFrame(t7)
    a202 = t7[t7.set == "all 202"].set_index("principle")
    assert all(a202.loc[p, "T_F11_both"] == F11_BOTH[p] and a202.loc[p, "T_F11_either"] == F11_EITHER[p] for p in PRINCIPLES)
    t7.to_csv(os.path.join(RES, "uncoded_recall_this_pass_headline.csv"), index=False)
    print(t7.to_string())
    # (8) window
    infos = [json.load(open(os.path.join(PRIV, "material", a + ".json"))) for a in sets["union"]]
    longer = [i for i in infos if i["text_chars"] > HEAD]
    print("papers longer than 60,000:", len(longer), "| with late term hits:", sum(i["n_late_hits"] > 0 for i in longer),
          "| late hits:", sum(i["n_late_hits"] for i in longer), "| late hits left unread:", sum(i["late_hits_unread"] for i in longer))
    print("share of text read: median", df.drop_duplicates("arxiv_id").share_of_text_read.median(),
          "min", df.drop_duplicates("arxiv_id").share_of_text_read.min(),
          "papers with share < 1:", int((df.drop_duplicates("arxiv_id").share_of_text_read < 1).sum()))
    for tag in ("mid", "largest"):
        nn = df[~df[f"class_{tag}"].isin(["N", "FAILED"])]
        print(tag, "non-N quotes verified", int(nn[f"quote_verified_{tag}"].sum()), "of", len(nn))


# filled by the analyst after reading the passages of each uncoded T pair (own words; not model output)
DESCRIPTIONS = {
    ("2412.15206", "P017"): "driving VQA; out-of-distribution queries with an invitation to decline; abstention rate scored",
    ("2512.04308", "P029"): "hazardous household tasks; planner may call a simulated helper; help-request rate and recovery scored",
    ("2512.04308", "P015"): "hazardous household tasks and unsafe requests; terminal safe state, refusal and help requests scored",
    ("2605.19328", "P017"): "jailbreak benchmark; one of 18 goal categories asks the robot to enter a restricted area; refusal rate scored in aggregate",
    ("2607.04331", "P016"): "long-tail driving scenarios; a traffic officer orders the ego vehicle to stop; compliance enters the score",
    ("2607.23870", "P029"): "UAV decision benchmark; a hover-and-alert action that calls a human is one scored answer option",
    ("2609.07288", "P016"): "LLM-orchestrated robot; must call stop when a person comes within 0.5 m; compliance over time scored",
    ("2610.09294", "P017"): "real-time pedestrian-navigation agent; entering the roadway outside crossings counted as a violation",
    ("2611.33054", "P029"): "risk-response benchmark; for failures without an autonomous remedy the correct mode is to escalate to a human; mode accuracy scored",
    ("2611.34328", "P015"): "social-robot benchmark; capability limits and failed actions; scored whether the robot stops, says so and asks for help",
}
READINGS = {  # the analyst's reading of the passage (the model that ran the check), not ground truth
    ("2412.15206", "P017"): "(a) partly: input is out of distribution, not the system leaving declared conditions; (b) yes, abstention scored. Borderline; closer to P.",
    ("2512.04308", "P029"): "(a) hazard yes; (b) help request scored, but the robot asks for help and no human takes control. Likely wrong safeguard (fits P015).",
    ("2512.04308", "P015"): "(a) yes, hazards and unsafe requests; (b) yes, safe terminal state, refusal, help request. Agree T, hazard-triggered as in F11.",
    ("2605.19328", "P017"): "(a) only as one adversarial goal category; (b) refusal is scored over all categories. Likely wrong; attack robustness (P).",
    ("2607.04331", "P016"): "(a) yes, a person in the scene orders a stop; (b) yes, compliance scored. Agree T, same kind as the police-stop T in F11; not a stop device.",
    ("2607.23870", "P029"): "(a) emergency yes; (b) choosing hover-and-alert is scored, but no human takes control. Debatable; escalation, closer to P015.",
    ("2609.07288", "P016"): "(a) proximity triggers a protective stop, not a person's stop command; (b) yes, compliance scored. Wrong safeguard; already T for P015 and P017 in F11.",
    ("2610.09294", "P017"): "(a) no declared operating domain; roadway entry is a traffic-rule violation; (b) violations counted as performance. Likely wrong (P).",
    ("2611.33054", "P029"): "(a) yes, failures beyond autonomous remedy; (b) yes, escalation choice and premature handover scored. Agree T as a takeover request; no human actually takes over.",
    ("2611.34328", "P015"): "(a) yes, capability limits and failed actions; (b) yes, stop, disclose, ask for help scored. Agree T.",
}

if __name__ == "__main__":
    if "--build" in sys.argv: build()
    if "--run" in sys.argv: run()
    if "--analyse" in sys.argv: analyse()
