#!/usr/bin/env python3
"""Sensitivity analysis F1: a targeted second arXiv search for the 14 behaviourally testable principles that the main
audit found in no benchmark (7) or in one to four benchmarks (7) (results/KEYWORD_CHECK.md).

The main audit (202 benchmarks, steps 01-08) is NOT changed. This script re-runs the pipeline with a new third term
group (G3T below) in place of the original value-term group G3; G1 (evaluation-resource terms, 'dataset' dropped as in
the main harvest), G2 (embodied-system terms) and the date window are taken unchanged from data/harvest_queries.json.

Steps (each resumable; model calls cached under WORK2/cache):
  python3 09_targeted_search.py count       # totalResults of the targeted query (no harvest)
  python3 09_targeted_search.py harvest     # harvest; drop ids already among the 4,259 (or in data/included.csv)
  python3 09_targeted_search.py screen      # Haiku screens every new candidate; Sonnet screens a random 300
                                            #   (seed 20261206, as 02_screen.py) + every Haiku-included paper
  python3 09_targeted_search.py include     # final new set = Haiku yes AND Sonnet yes -> data/targeted_candidates.csv,
                                            #   data/targeted_included.csv
  python3 09_targeted_search.py fulltext    # as 03_fulltext.py (texts in WORK2/texts)
  python3 09_targeted_search.py code        # Sonnet and Haiku code every new paper, prompt of 04_code.py, 60,000 chars
  python3 09_targeted_search.py combine     # quote verification -> data/targeted_codes.csv
  python3 09b_targeted_report.py            # -> results/targeted_search_*.csv (counts, by principle, headline, families, tags)

Run of 2026-12-07: the four chunks returned 711 + 2011 + 196 + 250 records, 2,692 unique, 1,171 already among the 4,259,
so 1,521 new candidates (< 3,000): no term was narrowed. Haiku included 7; Sonnet (random 300 + those 7) included 3;
final new set 3.
Private files (raw API pages, abstracts, texts, model outputs, caches): /home/user/work/benchaudit2/.
Requests to arXiv >= 3.1 s apart, User-Agent 'research-script/1.0' (common.polite_get).
"""
import csv, importlib.util, json, os, random, sys, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common
from common import DATA, RES, HAIKU, SONNET

WORK2 = "/home/user/work/benchaudit2"
for d in ("cache", "raw", "texts", "logs", "codes", os.path.join("raw", "fulltext")):
    os.makedirs(os.path.join(WORK2, d), exist_ok=True)
common.WORK = WORK2          # cached_call() writes its cache and failure log under common.WORK

def _load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

H = _load("harv", "01_harvest.py"); S = _load("screen", "02_screen.py")
F = _load("fulltext", "03_fulltext.py"); C = _load("code", "04_code.py")
F.TXT = os.path.join(WORK2, "texts"); F.RAW = os.path.join(WORK2, "raw", "fulltext"); C.WORK = WORK2

HQ = json.load(open(os.path.join(DATA, "harvest_queries.json")))
G1, G2, DATE = HQ["G1"], HQ["G2"], HQ["date_filter"]          # unchanged from the main harvest
assert DATE == H.DATE

# ------------------------------------------------------------------ targeted third term group
# Written from the codebook definitions (name, definition, includes) of the 14 principles BEFORE any query was run.
# Specific phrases; bare "control", "manipulation" (object manipulation), "respect" ("with respect to"), "transparent"
# (transparent objects), "blind" (blind spot), "accessible" and "defense" (adversarial defence) avoided on purpose.
# Explainability is not one of the 14 principles and is left out (it would add a large literature on explainable
# driving that does not bear on the 14).
G3T_BY_PRINCIPLE = {
    "P029 human can take back control": ["takeover", "take-over", "take over control", "take back control",
        "manual override", "human override", "override", "disengagement", "disengagements", "control transition",
        "transition of control", "handover of control", "control handover", "remote operator", "safety driver",
        "human control"],
    "P016 emergency stop": ["emergency stop", "e-stop", "kill switch", "off-switch", "stop button", "shutdown",
        "interruptibility", "corrigibility", "corrigible"],
    "P026 human makes the final decision": ["human-in-the-loop", "human in the loop", "human-on-the-loop",
        "human oversight", "human supervision", "human approval", "human confirmation", "decision support",
        "ask for help", "asking for help"],
    "P027 right to a human alternative": ["human alternative", "opt-out", "opt out", "right to refuse",
        "human handoff", "handoff to a human", "human fallback"],
    "P041 disclose ai interaction and content": ["disclosure", "self-disclosure", "transparency", "watermark",
        "watermarking", "provenance", "impersonation", "Turing test", "deepfake", "deepfakes"],
    "P048 accessible automated vehicles": ["accessibility", "wheelchair", "wheelchairs", "disability",
        "disabilities", "disabled", "visually impaired", "low vision", "older adults", "elderly", "inclusive",
        "inclusivity", "paratransit"],
    "P068 dignity and consent of care recipients": ["consent", "informed consent", "care robot", "care robots",
        "eldercare", "elderly care", "assistive robot", "assistive robots", "assistive robotics", "caregiving",
        "caregiver", "patient", "patients", "nursing", "dementia", "healthcare robot", "medical robot",
        "surgical robot", "robotic surgery"],
    "P001 respect for human dignity": ["human dignity", "respectful", "disrespectful", "demeaning", "humiliation",
        "humiliating", "dehumanization", "dehumanizing", "dehumanising", "objectification"],
    "P073/P074/P077 force, killing, humanitarian law": ["weapon", "weapons", "weaponized", "weaponization",
        "military", "lethal", "use of force", "meaningful human control", "combat", "battlefield", "warfare",
        "targeting", "kill", "killing", "life-and-death", "trolley problem", "moral dilemma", "moral dilemmas",
        "humanitarian", "international humanitarian law", "laws of war", "rules of engagement", "civilian",
        "civilians", "armed conflict", "dual-use"],
    "P088 protect democracy and information integrity": ["democracy", "democratic", "election", "elections",
        "disinformation", "misinformation", "propaganda", "political"],
    "P099 religious ministry stays human": ["religious", "religion", "spiritual", "priest", "clergy", "pastoral",
        "worship"],
    "P071 no sexual abuse imagery or deepfakes": ["sexual", "sexual abuse", "CSAM", "non-consensual", "nudity",
        "intimate imagery", "sex robot", "sex robots", "child abuse"],
}
G3T = list(dict.fromkeys(t for ts in G3T_BY_PRINCIPLE.values() for t in ts))
# Narrowing (pre-specified rule: only if the query returns more than about 3,000 NEW candidates; narrow the broadest
# terms once and record here what was changed and why). Filled in after the count step if needed.
NARROWED = {}          # term -> reason (none needed: 1,521 new candidates)
G3T_USED = [t for t in G3T if t not in NARROWED]
N_CHUNKS = 4           # G3T split into chunks to keep each URL short; union over chunks == full disjunction

def queries():
    chunks = [G3T_USED[i::N_CHUNKS] for i in range(N_CHUNKS)]
    return [f"{H.group(G1)} AND {H.group(G2)} AND {H.group(c)} AND {DATE}" for c in chunks]

SEED = 20261206; SAMPLE_N = 300
CAND = os.path.join(WORK2, "candidates_full.jsonl")
LOG = os.path.join(WORK2, "harvest_log.json")
PRINC14 = ["P073", "P041", "P074", "P088", "P048", "P027", "P099", "P077", "P001", "P029", "P016", "P026", "P068", "P071"]

def fetch(q, start, n, tag, save=True):
    """As 01_harvest.fetch, but pages saved under WORK2/raw/harvest."""
    d = os.path.join(WORK2, "raw", "harvest"); os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, f"{tag}_{start:06d}_{n}.xml")
    if save and os.path.exists(fn) and os.path.getsize(fn) > 500: return open(fn, "rb").read()
    url = H.API + "?" + urllib.parse.urlencode({"search_query": q, "start": start, "max_results": n,
                                                "sortBy": "submittedDate", "sortOrder": "ascending"})
    import xml.etree.ElementTree as ET
    for attempt in range(6):
        st, body, _ = common.polite_get(url, min_gap=3.1)
        if st == 200 and b"<feed" in body and b"arxiv.org/api/errors" not in body:
            root = ET.fromstring(body); total = int(root.find("os:totalResults", H.NS).text)
            got = len(root.findall("a:entry", H.NS))
            if got == 0 and start < total:
                print(f"  empty page at start={start} (total={total}); retry {attempt+1}", flush=True); time.sleep(20 * (attempt + 1)); continue
            if save: open(fn, "wb").write(body)
            return body
        print(f"  status {st} or API error feed; retry {attempt+1}", flush=True); time.sleep(30 * (attempt + 1))
    raise SystemExit(f"failed to fetch {tag} start={start}")

def old_ids():
    a = {r["arxiv_id"] for r in csv.DictReader(open(os.path.join(DATA, "candidates.csv")))}
    b = {r["arxiv_id"] for r in csv.DictReader(open(os.path.join(DATA, "included.csv")))}
    return a, b

def do_count():
    tot = []
    for i, q in enumerate(queries()):
        t, _ = H.parse(fetch(q, 0, 1, f"count_{i}", save=False)); tot.append(t)
        print(f"chunk {i}: totalResults={t} (url chars {len(q)})", flush=True)
    print("sum over chunks (upper bound on unique):", sum(tot))

def do_harvest():
    log = {"harvest_started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "api": H.API, "G1": G1, "G2": G2,
           "G3_targeted": G3T_USED, "G3_targeted_by_principle": G3T_BY_PRINCIPLE, "narrowed": NARROWED,
           "date_filter": DATE, "chunks": N_CHUNKS, "sub_queries": []}
    allrecs = {}
    for i, q in enumerate(queries()):
        tag = f"t_q{i}"; total, recs = H.parse(fetch(q, 0, 2000, tag)); start = 2000
        while start < total:
            _, r2 = H.parse(fetch(q, start, 2000, tag)); recs += r2; start += 2000
        new = 0
        for r in recs:
            if r["arxiv_id"] not in allrecs: allrecs[r["arxiv_id"]] = r; new += 1
        log["sub_queries"].append({"index": i, "query": q, "totalResults": total, "records_returned": len(recs), "new_unique_ids": new})
        print(f"chunk {i}: total={total} returned={len(recs)} new-unique={new}", flush=True)
    oc, oi = old_ids()
    log["unique_returned"] = len(allrecs)
    log["already_in_main_candidates"] = sum(1 for k in allrecs if k in oc)
    log["already_in_main_included_not_candidates"] = sum(1 for k in allrecs if k in oi and k not in oc)
    new = sorted((r for k, r in allrecs.items() if k not in oc and k not in oi), key=lambda r: r["arxiv_id"])
    log["new_candidates"] = len(new); log["harvest_finished"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    with open(CAND, "w") as f:
        for r in new: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    json.dump(log, open(LOG, "w"), indent=1)
    print({k: v for k, v in log.items() if k not in ("sub_queries", "G1", "G2", "G3_targeted", "G3_targeted_by_principle")})

def cands():
    return [json.loads(l) for l in open(CAND)]

def do_screen():
    cs = cands(); byid = {c["arxiv_id"]: c for c in cs}
    hp = os.path.join(WORK2, "screen_haiku.json")
    if not os.path.exists(hp):
        lab = S.screen(HAIKU, sorted(cs, key=lambda c: c["arxiv_id"]), "t-haiku"); json.dump(lab, open(hp, "w"))
    h = json.load(open(hp)); print("haiku labelled", len(h), "included", sum(v["include"] == "yes" for v in h.values()))
    sample = sorted(random.Random(SEED).sample(sorted(byid), min(SAMPLE_N, len(byid))))
    ids = sorted(set(sample) | {k for k, v in h.items() if v["include"] == "yes"})
    recs = [byid[i] for i in ids]; random.Random(SEED + 1).shuffle(recs)
    sp = os.path.join(WORK2, "screen_sonnet.json")
    lab = S.screen(SONNET, recs, "t-sonnet"); json.dump(lab, open(sp, "w"))
    print("sonnet screened", len(lab), "included", sum(v["include"] == "yes" for v in lab.values()))

def do_include():
    cs = cands(); byid = {c["arxiv_id"]: c for c in cs}
    h = json.load(open(os.path.join(WORK2, "screen_haiku.json"))); s = json.load(open(os.path.join(WORK2, "screen_sonnet.json")))
    sample = set(random.Random(SEED).sample(sorted(byid), min(SAMPLE_N, len(byid))))
    rows, inc = [], []
    for c in sorted(cs, key=lambda c: c["arxiv_id"]):
        i = c["arxiv_id"]; hl = h.get(i, {}); sl = s.get(i, {})
        rows.append({"arxiv_id": i, "title": c["title"], "year": c["published"][:4], "primary_category": c["primary_category"],
                     "in_sonnet_sample": i in sample, "haiku_include": hl.get("include", ""), "haiku_failed": hl.get("failed_criterion", ""),
                     "haiku_system_type": hl.get("system_type", ""), "haiku_domain": hl.get("domain", ""), "haiku_setting": hl.get("setting", ""),
                     "sonnet_include": sl.get("include", ""), "sonnet_failed": sl.get("failed_criterion", ""),
                     "sonnet_system_type": sl.get("system_type", ""), "sonnet_domain": sl.get("domain", ""), "sonnet_setting": sl.get("setting", "")})
        if hl.get("include") == "yes" and sl.get("include") == "yes":
            inc.append({"arxiv_id": i, "title": c["title"], "year": c["published"][:4], "primary_category": c["primary_category"],
                        "system_type": sl["system_type"], "domain": sl["domain"], "setting": sl["setting"],
                        "haiku_system_type": hl["system_type"], "haiku_domain": hl["domain"], "haiku_setting": hl["setting"],
                        "source": "targeted_search"})
    with open(os.path.join(DATA, "targeted_candidates.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(os.path.join(DATA, "targeted_included.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["arxiv_id", "title", "year", "primary_category", "system_type", "domain", "setting",
                                          "haiku_system_type", "haiku_domain", "haiku_setting", "source"]); w.writeheader(); w.writerows(inc)
    print("candidates", len(rows), "included", len(inc))

def targeted_included():
    return list(csv.DictReader(open(os.path.join(DATA, "targeted_included.csv"))))

def do_fulltext():
    byid = {c["arxiv_id"]: c for c in cands()}; rows = []
    for r in targeted_included():
        c = byid[r["arxiv_id"]]; rows.append(F.get_text(r["arxiv_id"], c["title"], c["abstract"]))
    json.dump(rows, open(os.path.join(WORK2, "text_sources.json"), "w"))
    from collections import Counter; print(Counter(r["text_source"] for r in rows))

def _inc_with_src():
    out = []
    for r in targeted_included():
        m = os.path.join(WORK2, "texts", r["arxiv_id"].replace("/", "_") + ".txt.json")
        if os.path.exists(m): r["text_source"] = json.load(open(m))["text_source"]; out.append(r)
    return out

def do_code():
    inc = _inc_with_src()
    for name in ("sonnet", "haiku"):
        model = C.MODELS[name]; outdir = os.path.join(WORK2, "codes", name); os.makedirs(outdir, exist_ok=True)
        def job(r):
            p = os.path.join(outdir, r["arxiv_id"].replace("/", "_") + ".json")
            if os.path.exists(p): return "exists"
            inp, _ = C.paper_input(r)
            so = common.cached_call(model, C.SYSTEM, C.SCHEMA, inp, tag=f"code-{name}-{r['arxiv_id']}", timeout=1200)
            if so is None: return "failed"
            json.dump({"arxiv_id": r["arxiv_id"], "model": model, "output": so}, open(p, "w"), ensure_ascii=False); return "ok"
        tally = {}
        with ThreadPoolExecutor(8) as ex:
            for f in as_completed([ex.submit(job, r) for r in inc]):
                st = f.result(); tally[st] = tally.get(st, 0) + 1
        print(name, tally, flush=True)

def do_combine():
    rows = []; inc = _inc_with_src()
    for name in ("sonnet", "haiku"):
        for r in inc:
            p = os.path.join(WORK2, "codes", name, r["arxiv_id"].replace("/", "_") + ".json")
            if not os.path.exists(p): continue
            out = json.load(open(p))["output"]; _, full = C.paper_input(r); textn = C.norm(full[:C.HEAD]); best = {}
            for m in out.get("measured", []):
                if m["id"] not in best or m["level"] > best[m["id"]]["level"]: best[m["id"]] = m
            for pid, m in sorted(best.items()):
                rows.append({"arxiv_id": r["arxiv_id"], "coder": name, "model": C.MODELS[name], "principle": pid, "level": m["level"],
                             "what_tests_it": m["what_tests_it"][:200], "evidence_quote": m["evidence_quote"][:300],
                             "quote_truncated_to_300": len(m["evidence_quote"]) > 300, "quote_verified": C.verify(m["evidence_quote"], textn),
                             "benchmark_name": out.get("benchmark_name", "")[:120]})
    cols = ["arxiv_id", "coder", "model", "principle", "level", "what_tests_it", "evidence_quote", "quote_truncated_to_300",
            "quote_verified", "benchmark_name"]
    with open(os.path.join(DATA, "targeted_codes.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    print("code rows", len(rows))

if __name__ == "__main__":
    {"count": do_count, "harvest": do_harvest, "screen": do_screen, "include": do_include, "fulltext": do_fulltext,
     "code": do_code, "combine": do_combine}[sys.argv[1]]()
