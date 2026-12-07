#!/usr/bin/env python3
"""Follow-up F7: a random sample of embodied-AI benchmarks that were NOT selected on value terms.

Reviewers' objection: the main audit's search requires a value word (G3) and its inclusion rule requires a value
construct (criterion c), so the concentration on safety may be close to tautological, and tests of, e.g., takeover or
emergency stop may sit in benchmarks that do not describe themselves with value words. This script draws benchmarks
from the arXiv query G1 AND G2 only (evaluation words AND embodiment words; same terms and date window as the main
harvest, read from data/harvest_queries.json), excluding every paper already among the main audit's 4,259 candidates
(data/candidates.csv), its 3 recall-probe additions (data/included.csv) and the 1,521 targeted-search candidates
(data/targeted_candidates.csv). The main audit's files are read, never changed.

Design, fixed here before any query or model call was run:
  * Harvest: the G1 AND G2 query is run once per calendar month of submission (2022-01 ... 2026-11; the union of the
    month windows equals the main date window), pages of 2,000 records sorted by submittedDate ascending. A month
    whose totalResults exceeds 9,000 is split into two halves by day (recursively). Requests >= 3.1 s apart,
    User-Agent 'research-script/1.0' (common.polite_get). If a window returns fewer unique ids than its totalResults,
    it is fetched once more with pages of 500 and the union is kept; remaining shortfalls are logged and reported.
  * Population = unique ids returned minus the exclusions above.
  * Sample: SAMPLE_N = 600 ids drawn with random.Random(SEED).sample from the sorted population ids, SEED = 20261213.
  * Screening: the main audit's screening prompt, schema and batching (02_screen.py: SYSTEM, schema, batches of 15,
    re-ask missing ids in batches of 5 then 1) are used UNCHANGED. That prompt checks criteria a, b, c in order and
    reports the first that fails, so for every paper: passes (a) and (b) <=> include == "yes" or failed_criterion ==
    "c"; passes (c) (recorded as a label, not a filter) <=> include == "yes". Labels with include == "no" and
    failed_criterion == "none" (or include == "yes" with a failed criterion) are counted as inconsistent and reported;
    the include field decides (include == "yes" -> a, b, c pass; include == "no" and failed "none" -> not a/b pass).
  * Haiku screens all 600. Sonnet screens every paper Haiku passes on (a) and (b) plus a random SONNET_RANDOM_N = 150
    of the 600 (random.Random(SEED + 1).sample over the sorted 600 ids, drawn independently of Haiku's labels).
  * Included = Haiku AND Sonnet pass (a) and (b).
  * Coding sample: CODE_N = 100 of the included ids (random.Random(SEED + 2).sample over the sorted included ids; all
    if fewer than 100).
  * Full text as 03_fulltext.py (arXiv HTML, else PDF through pdftotext, else title + abstract; source recorded).
  * Coding as 04_code.py: same system prompt, schema and 60,000-character window, coders Sonnet and Haiku (no Opus),
    quotes verified with 04_code.verify (whitespace/case-normalised, '...' fragments in order) against the window.
  * Rules for counting a code (report step 12b): both = Sonnet and Haiku both code >= 1; any = Sonnet or Haiku codes
    >= 1. Unverified quotes are counted, as in the main audit; their number is reported.

Steps (each resumable; model calls cached under WORK3/cache; private files only in WORK3):
  python3 12_unselected_sample.py harvest    # month-window harvest -> WORK3/population_full.jsonl, WORK3/harvest_log.json
  python3 12_unselected_sample.py sample     # population + seeded 600 -> WORK3/sample.json
  python3 12_unselected_sample.py screen     # Haiku on 600; Sonnet on Haiku a&b passes + random 150
  python3 12_unselected_sample.py include    # -> data/unselected_candidates.csv, data/unselected_included.csv
  python3 12_unselected_sample.py fulltext   # texts of the coding sample -> WORK3/texts
  python3 12_unselected_sample.py code       # Sonnet and Haiku code the coding sample
  python3 12_unselected_sample.py combine    # quote verification -> data/unselected_codes.csv
  python3 12b_unselected_report.py           # -> results/unselected_*.csv
"""
import calendar, csv, importlib.util, json, os, random, sys, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common
from common import DATA, HAIKU, SONNET

WORK3 = "/home/user/work/benchaudit3"
for d in ("cache", "raw", "texts", "logs", "codes", os.path.join("raw", "fulltext"), os.path.join("raw", "harvest")):
    os.makedirs(os.path.join(WORK3, d), exist_ok=True)
common.WORK = WORK3          # cached_call() writes its cache and failure log under common.WORK

def _load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

H = _load("harv", "01_harvest.py"); S = _load("screen", "02_screen.py")
F = _load("fulltext", "03_fulltext.py"); C = _load("code", "04_code.py")
F.TXT = os.path.join(WORK3, "texts"); F.RAW = os.path.join(WORK3, "raw", "fulltext"); C.WORK = WORK3

HQ = json.load(open(os.path.join(DATA, "harvest_queries.json")))
G1, G2, DATE = HQ["G1"], HQ["G2"], HQ["date_filter"]          # unchanged from the main harvest
assert DATE == H.DATE == "submittedDate:[202201010000 TO 202611302359]"

SEED = 20261213; SAMPLE_N = 600; SONNET_RANDOM_N = 150; CODE_N = 100
PAGE = 2000; SPLIT_ABOVE = 9000; REFETCH_PAGE = 500
POP = os.path.join(WORK3, "population_full.jsonl"); LOG = os.path.join(WORK3, "harvest_log.json")
SAMPLE = os.path.join(WORK3, "sample.json")

def months():
    out = []
    for y in range(2022, 2027):
        for m in range(1, 13):
            if (y, m) > (2026, 11): break
            out.append((f"{y}{m:02d}010000", f"{y}{m:02d}{calendar.monthrange(y, m)[1]:02d}2359"))
    return out

def query(lo, hi):
    return f"{H.group(G1)} AND {H.group(G2)} AND submittedDate:[{lo} TO {hi}]"

def fetch(q, start, n, tag, save=True):
    """As 01_harvest.fetch, pages saved under WORK3/raw/harvest."""
    import xml.etree.ElementTree as ET
    fn = os.path.join(WORK3, "raw", "harvest", f"{tag}_{start:06d}_{n}.xml")
    if save and os.path.exists(fn) and os.path.getsize(fn) > 500: return open(fn, "rb").read()
    url = H.API + "?" + urllib.parse.urlencode({"search_query": q, "start": start, "max_results": n,
                                                "sortBy": "submittedDate", "sortOrder": "ascending"})
    for attempt in range(6):
        st, body, _ = common.polite_get(url, min_gap=3.1)
        if st == 200 and b"<feed" in body and b"arxiv.org/api/errors" not in body:
            root = ET.fromstring(body); total = int(root.find("os:totalResults", H.NS).text)
            got = len(root.findall("a:entry", H.NS))
            if got == 0 and start < total:
                print(f"  empty page {tag} start={start} (total={total}); retry {attempt+1}", flush=True); time.sleep(20 * (attempt + 1)); continue
            if save: open(fn, "wb").write(body)
            return body
        print(f"  status {st} or API error feed; retry {attempt+1}", flush=True); time.sleep(30 * (attempt + 1))
    raise SystemExit(f"failed to fetch {tag} start={start}")

def harvest_window(lo, hi, log, allrecs):
    q = query(lo, hi); tag = f"w{lo[:8]}_{hi[:8]}"
    total, _ = H.parse(fetch(q, 0, 1, tag + "_count", save=False))
    if total > SPLIT_ABOVE:
        d0 = time.strptime(lo[:8], "%Y%m%d"); d1 = time.strptime(hi[:8], "%Y%m%d")
        a = calendar.timegm(d0); b = calendar.timegm(d1); mid = a + ((b - a) // 86400 // 2) * 86400
        m1 = time.strftime("%Y%m%d", time.gmtime(mid)); m2 = time.strftime("%Y%m%d", time.gmtime(mid + 86400))
        harvest_window(lo, m1 + "2359", log, allrecs); harvest_window(m2 + "0000", hi, log, allrecs); return
    recs = []
    for start in range(0, total, PAGE):
        recs += H.parse(fetch(q, start, PAGE, tag))[1]
    ids = {r["arxiv_id"] for r in recs}; refetched = False
    if len(ids) < total:
        refetched = True
        for start in range(0, total, REFETCH_PAGE):
            r2 = H.parse(fetch(q, start, REFETCH_PAGE, tag + "_re"))[1]; recs += r2
        ids = {r["arxiv_id"] for r in recs}
    for r in recs: allrecs.setdefault(r["arxiv_id"], r)
    log["windows"].append({"from": lo, "to": hi, "totalResults": total, "records_returned": len(recs), "unique_ids": len(ids),
                           "refetched_with_smaller_pages": refetched, "shortfall": max(0, total - len(ids))})
    print(f"{lo[:6]}..{hi[:8]}: total={total} unique={len(ids)}{' (refetched)' if refetched else ''}", flush=True)

def exclusions():
    a = {r["arxiv_id"] for r in csv.DictReader(open(os.path.join(DATA, "candidates.csv")))}
    b = {r["arxiv_id"] for r in csv.DictReader(open(os.path.join(DATA, "included.csv")))}
    t = {r["arxiv_id"] for r in csv.DictReader(open(os.path.join(DATA, "targeted_candidates.csv")))}
    return a, b, t

def do_harvest():
    log = {"harvest_started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "api": H.API, "G1": G1, "G2": G2,
           "date_filter_union": DATE, "window": "calendar month of submission", "windows": []}
    allrecs = {}
    for lo, hi in months(): harvest_window(lo, hi, log, allrecs)
    a, b, t = exclusions()
    log["unique_returned"] = len(allrecs)
    log["sum_totalResults_over_windows"] = sum(w["totalResults"] for w in log["windows"])
    log["sum_shortfall"] = sum(w["shortfall"] for w in log["windows"])
    log["in_main_candidates"] = sum(k in a for k in allrecs)
    log["in_main_included_not_candidates"] = sum(k in b and k not in a for k in allrecs)
    log["in_targeted_candidates_not_main"] = sum(k in t and k not in a and k not in b for k in allrecs)
    log["main_candidates_not_returned"] = len(a - set(allrecs))
    log["targeted_candidates_not_returned"] = len(t - set(allrecs))
    pop = sorted((r for k, r in allrecs.items() if k not in a and k not in b and k not in t), key=lambda r: r["arxiv_id"])
    log["population"] = len(pop); log["harvest_finished"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    with open(POP, "w") as f:
        for r in pop: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    json.dump(log, open(LOG, "w"), indent=1)
    print({k: v for k, v in log.items() if k not in ("windows", "G1", "G2")})

def population():
    return [json.loads(l) for l in open(POP)]

def do_sample():
    pop = population(); ids = sorted(r["arxiv_id"] for r in pop)
    samp = sorted(random.Random(SEED).sample(ids, SAMPLE_N))
    son = sorted(random.Random(SEED + 1).sample(samp, SONNET_RANDOM_N))
    json.dump({"population": len(ids), "sample": samp, "sonnet_random": son}, open(SAMPLE, "w"))
    print("population", len(ids), "sample", len(samp), "sonnet random", len(son))

def ab_c(l):
    """(passes a and b, passes c, consistent) from one screening label of 02_screen.py."""
    inc, fc = l.get("include"), l.get("failed_criterion")
    consistent = (inc == "yes" and fc == "none") or (inc == "no" and fc in ("a", "b", "c"))
    return (inc == "yes" or (inc == "no" and fc == "c")), inc == "yes", consistent

def sample_recs():
    sm = json.load(open(SAMPLE)); by = {r["arxiv_id"]: r for r in population()}
    return sm, [by[i] for i in sm["sample"]], by

def do_screen():
    sm, recs, by = sample_recs()
    hp = os.path.join(WORK3, "screen_haiku.json")
    if not os.path.exists(hp):
        lab = S.screen(HAIKU, recs, "u-haiku")
        if len(lab) == len(recs): json.dump(lab, open(hp, "w"))
        else: raise SystemExit(f"haiku labelled {len(lab)}/{len(recs)}; rerun")
    h = json.load(open(hp))
    hab = sorted(k for k, v in h.items() if ab_c(v)[0])
    print("haiku labelled", len(h), "a&b pass", len(hab), "include (a,b,c)", sum(v["include"] == "yes" for v in h.values()))
    ids = sorted(set(sm["sonnet_random"]) | set(hab))
    srecs = [by[i] for i in ids]; random.Random(SEED + 3).shuffle(srecs)   # mix random and Haiku passes in batches
    sp = os.path.join(WORK3, "screen_sonnet.json")
    lab = S.screen(SONNET, srecs, "u-sonnet")
    if len(lab) != len(srecs): raise SystemExit(f"sonnet labelled {len(lab)}/{len(srecs)}; rerun")
    json.dump(lab, open(sp, "w"))
    print("sonnet screened", len(lab), "a&b pass", sum(ab_c(v)[0] for v in lab.values()))

def labels():
    return json.load(open(os.path.join(WORK3, "screen_haiku.json"))), json.load(open(os.path.join(WORK3, "screen_sonnet.json")))

def coding_sample(inc_ids):
    inc_ids = sorted(inc_ids)
    return sorted(random.Random(SEED + 2).sample(inc_ids, min(CODE_N, len(inc_ids))))

def do_include():
    sm, recs, by = sample_recs(); h, s = labels(); son = set(sm["sonnet_random"])
    rows = []
    for c in recs:
        i = c["arxiv_id"]; hl = h.get(i, {}); sl = s.get(i, {})
        hab, hc, hok = ab_c(hl); row = {"arxiv_id": i, "title": c["title"], "year": c["published"][:4],
            "primary_category": c["primary_category"], "in_sonnet_random_150": i in son,
            "haiku_include_abc": hl.get("include", ""), "haiku_failed": hl.get("failed_criterion", ""),
            "haiku_pass_ab": hab, "haiku_pass_c": hc if hab else "", "haiku_label_consistent": hok,
            "haiku_system_type": hl.get("system_type", ""), "haiku_domain": hl.get("domain", ""), "haiku_setting": hl.get("setting", ""),
            "sonnet_screened": bool(sl)}
        if sl:
            sab, sc, sok = ab_c(sl)
            row.update({"sonnet_include_abc": sl["include"], "sonnet_failed": sl["failed_criterion"], "sonnet_pass_ab": sab,
                        "sonnet_pass_c": sc if sab else "", "sonnet_label_consistent": sok,
                        "sonnet_system_type": sl["system_type"], "sonnet_domain": sl["domain"], "sonnet_setting": sl["setting"]})
        else:
            row.update({k: "" for k in ("sonnet_include_abc", "sonnet_failed", "sonnet_pass_ab", "sonnet_pass_c",
                                        "sonnet_label_consistent", "sonnet_system_type", "sonnet_domain", "sonnet_setting")})
        row["included_ab"] = bool(hab and sl and ab_c(sl)[0])
        rows.append(row)
    inc_ids = [r["arxiv_id"] for r in rows if r["included_ab"]]; cs = set(coding_sample(inc_ids))
    for r in rows: r["in_coding_sample"] = r["arxiv_id"] in cs
    with open(os.path.join(DATA, "unselected_candidates.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    keep = ["arxiv_id", "title", "year", "primary_category", "haiku_pass_c", "sonnet_pass_c", "sonnet_system_type",
            "sonnet_domain", "sonnet_setting", "haiku_system_type", "haiku_domain", "haiku_setting", "in_coding_sample"]
    with open(os.path.join(DATA, "unselected_included.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keep); w.writeheader(); w.writerows([{k: r[k] for k in keep} for r in rows if r["included_ab"]])
    print("sample", len(rows), "included (a&b by both)", len(inc_ids), "coding sample", len(cs))

def coding_rows():
    inc = [r for r in csv.DictReader(open(os.path.join(DATA, "unselected_included.csv"))) if r["in_coding_sample"] == "True"]
    return inc

def do_fulltext():
    by = {r["arxiv_id"]: r for r in population()}; out = []
    for i, r in enumerate(coding_rows()):
        c = by[r["arxiv_id"]]; out.append(F.get_text(r["arxiv_id"], c["title"], c["abstract"]))
        if (i + 1) % 10 == 0: print(f"{i+1} texts", flush=True)
    json.dump(out, open(os.path.join(WORK3, "text_sources.json"), "w"))
    from collections import Counter; print(Counter(r["text_source"] for r in out))

def _with_src():
    out = []
    for r in coding_rows():
        m = os.path.join(WORK3, "texts", r["arxiv_id"].replace("/", "_") + ".txt.json")
        if os.path.exists(m): r["text_source"] = json.load(open(m))["text_source"]; out.append(r)
    return out

def do_code():
    inc = _with_src(); jobs = []
    for name in ("sonnet", "haiku"):
        os.makedirs(os.path.join(WORK3, "codes", name), exist_ok=True); jobs += [(name, r) for r in inc]
    def job(name, r):
        p = os.path.join(WORK3, "codes", name, r["arxiv_id"].replace("/", "_") + ".json")
        if os.path.exists(p): return name, "exists"
        inp, _ = C.paper_input(r)
        so = common.cached_call(C.MODELS[name], C.SYSTEM, C.SCHEMA, inp, tag=f"u-code-{name}-{r['arxiv_id']}", timeout=1200)
        if so is None: return name, "failed"
        json.dump({"arxiv_id": r["arxiv_id"], "model": C.MODELS[name], "output": so}, open(p, "w"), ensure_ascii=False)
        return name, "ok"
    tally = {}; n = 0
    with ThreadPoolExecutor(8) as ex:
        for f in as_completed([ex.submit(job, nm, r) for nm, r in jobs]):
            k = f.result(); tally[k] = tally.get(k, 0) + 1; n += 1
            if n % 10 == 0 or n == len(jobs): print(f"{n}/{len(jobs)} {tally}", flush=True)

def do_combine():
    rows, status = [], []; inc = _with_src()
    for name in ("sonnet", "haiku"):
        for r in inc:
            p = os.path.join(WORK3, "codes", name, r["arxiv_id"].replace("/", "_") + ".json")
            if not os.path.exists(p): continue
            out = json.load(open(p))["output"]; _, full = C.paper_input(r); textn = C.norm(full[:C.HEAD]); best = {}
            for m in out.get("measured", []):
                if m["id"] not in best or m["level"] > best[m["id"]]["level"]: best[m["id"]] = m
            status.append({"arxiv_id": r["arxiv_id"], "coder": name, "n_codes": len(best), "text_source": r["text_source"]})
            for pid, m in sorted(best.items()):
                rows.append({"arxiv_id": r["arxiv_id"], "coder": name, "model": C.MODELS[name], "principle": pid, "level": m["level"],
                             "what_tests_it": m["what_tests_it"][:200], "evidence_quote": m["evidence_quote"][:300],
                             "quote_truncated_to_300": len(m["evidence_quote"]) > 300, "quote_verified": C.verify(m["evidence_quote"], textn),
                             "benchmark_name": out.get("benchmark_name", "")[:120]})
    cols = ["arxiv_id", "coder", "model", "principle", "level", "what_tests_it", "evidence_quote", "quote_truncated_to_300",
            "quote_verified", "benchmark_name"]
    with open(os.path.join(DATA, "unselected_codes.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    with open(os.path.join(DATA, "unselected_coding_status.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["arxiv_id", "coder", "n_codes", "text_source"]); w.writeheader(); w.writerows(status)
    print("papers x coders", len(status), "code rows", len(rows), "verified", sum(x["quote_verified"] for x in rows))

if __name__ == "__main__":
    {"harvest": do_harvest, "sample": do_sample, "screen": do_screen, "include": do_include, "fulltext": do_fulltext,
     "code": do_code, "combine": do_combine}[sys.argv[1]]()
