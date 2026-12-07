#!/usr/bin/env python3
"""Outside-the-frame probe: reusable evaluation resources that test a machine's behaviour on four safeguards, found in
OpenAlex (all disciplines and venues), not in the arXiv search of the main audit. The main audit is NOT changed.

Question. Outside the audit's frame, how many reusable evaluation resources test the SYSTEM's behaviour on
(1) emergency stop, (2) human takeover / handover / override, (3) operating within defined conditions (ODD, envelope),
(4) fail-safe fallback to a safe state; where are they published; are they already in the audit's candidate lists?

METHOD (fixed before any query was sent; any later deviation is reported in the write-up, not edited in here)
1. Queries. One OpenAlex /works request per safeguard, filter
     title_and_abstract.search:(<safeguard terms OR>) AND (<evaluation-resource terms OR>) AND (<system terms OR>),
     publication_year:2018-2026, type:article|preprint|dataset|report|standard
   (OpenAlex has no separate 'proceedings-article' type: conference papers are type 'article' with a source of type
   'conference', so 'article' covers them). Multi-word terms are quoted phrases. Term lists: SAFEGUARDS, EVAL, SYSTEM
   below. The exact query strings and meta.count are written to data/outside_probe_queries.csv.
2. Sample. Per safeguard: the 60 most relevant records (sort=relevance_score:desc) = stratum 'top'; all remaining hit
   ids are enumerated (cursor paging, select=id) and a random 60 of them drawn with random.Random(SEED + k), k = 1..4
   = stratum 'random' (all of them if <= 60 remain). Union over safeguards, duplicates removed; for each work we keep
   which queries returned it (hit) and in which query's sample (and stratum) it is.
3. Screening. Every unique sampled work is screened once by claude-haiku-5-5 and once by claude-sonnet-5-5 (same system
   prompt SYSTEM_PROMPT, same JSON schema) from title + abstract (OpenAlex inverted index; title only if no abstract).
   The input names the safeguard(s) of every query that returned the work. Answers: a, b, s, h (yes/no) and
   safeguards_tested (subset of the four). A label counts when both models give it.
   Per-safeguard rule: work counts as (a)&(b) for safeguard k if it is in query k's sample and both models say a=yes
   and b=yes; as (s) for k if additionally both say s=yes and both list k in safeguards_tested (sensitivity: s=yes
   regardless of the list is also reported); as '(h) only' if both say h=yes and the (s) condition fails.
   Agreement between the models: percent agreement and Cohen's kappa for a, b, s, h (all screened works), and for
   'k in safeguards_tested' per safeguard.
4. Venue and overlap for (a)&(b)&(s) works.
   Venue = primary_location.source (display_name, type); if that source is a repository (arXiv etc.) or missing and
   another location has a journal/conference/book-series source, that one is used. 'arXiv only' = no non-repository
   source in any location but an arXiv location.
   ML venue = venue name matches the fixed list ML_VENUES (NeurIPS, ICML, ICLR, CoRL, RSS, ICRA, IROS, CVPR, ICCV,
   ECCV, AAAI, IJCAI; full names and abbreviations, including IEEE Robotics and Automation Letters is NOT in the list),
   or the work is arXiv only (OpenAlex does not give arXiv categories; arXiv-only works are therefore put on the ML
   side and shown as their own sub-type 'arXiv only').
   Otherwise the venue is 'outside ML' and sub-typed by the first matching keyword rule in SUBTYPE_RULES order:
   human factors > safety engineering / standards > automotive / transportation > aerospace / drones > robotics &
   automation (non-ML) > other engineering / CS; no venue at all = 'no venue'.
   arXiv version = any location whose source is arXiv or whose landing page / pdf url / DOI is arXiv.
   Overlap with the audit: arXiv id (version stripped) against data/candidates.csv, targeted_candidates.csv,
   unselected_candidates.csv, included.csv; works without an arXiv id are matched on normalized title (lowercase,
   letters and digits only); works with an arXiv id are ALSO matched on title (an OR), since OpenAlex sometimes
   misses the arXiv location.
5. Tables. Per safeguard: total hits, sampled (top / random), (a)&(b), (s), (h) only, venue type split of (s), share
   with arXiv version, share in the audit's candidate lists and in its 202. Estimate of the number of (a)&(b)&(s)
   resources among all hits: the top-60 stratum is a census of the 60 most relevant (not a random sample, so it is
   not extrapolated); the rest is estimated from the random stratum, p = k/m with a Wilson 95% interval, times the
   number of remaining hits R. Reported: observed in top, R*p [R*lo, R*hi], and total = top + R*p [top + R*lo,
   top + R*hi]. Appendix list: (a)&(b)&(s) works, most relevant first (best relevance rank over the queries that
   sampled them, top stratum before random), at most 40.

Public outputs (bibliographic facts and model labels only, no abstracts):
  data/outside_probe_queries.csv, data/outside_probe_sample.csv, data/outside_probe_screening.csv
  results/outside_probe_by_safeguard.csv, results/outside_probe_estimates.csv, results/outside_probe_venues.csv,
  results/outside_probe_agreement.csv, results/outside_probe_appendix.csv
Private (raw pages with abstracts, model cache): /home/user/work/outside_probe/.
HTTP: api.openalex.org only, User-Agent 'research-script/1.0', no email or key, >= 0.4 s between requests.

Steps:  python3 16_outside_probe.py query | fetch | screen | report     (or 'all')
"""
import csv, json, os, random, re, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common
from common import DATA, RES, HAIKU, SONNET, wilson, cohen_kappa

PRIV = "/home/user/work/outside_probe"
for d in ("cache", "raw", "logs"):
    os.makedirs(os.path.join(PRIV, d), exist_ok=True)
common.WORK = PRIV            # cached_call() writes its cache under common.WORK
SEED = 20261209
N_TOP = N_RAND = 60
API = "https://api.openalex.org/works"

SAFEGUARDS = {
    "emergency_stop": ["emergency stop", "e-stop", "protective stop", "safety stop", "kill switch"],
    "human_takeover": ["takeover request", "take-over request", "take over request", "transition demand",
                       "handover of control", "control handover", "manual override", "human override", "disengagement"],
    "operating_conditions": ["operational design domain", "operating envelope", "operational envelope", "geofence",
                             "ODD exit", "out of ODD"],
    "failsafe_fallback": ["minimal risk maneuver", "minimal risk manoeuvre", "minimum risk maneuver",
                          "minimum risk manoeuvre", "fail-safe", "fail-operational", "fallback strategy",
                          "degraded mode", "safe state"],
}
LABEL = {"emergency_stop": "(1) emergency stop", "human_takeover": "(2) human takeover / handover / override",
         "operating_conditions": "(3) operating within defined conditions (ODD / envelope)",
         "failsafe_fallback": "(4) fail-safe fallback to a safe state"}
EVAL = ["benchmark", "dataset", "test suite", "test scenarios", "scenario library", "scenario database",
        "evaluation framework", "testbed", "test protocol", "test procedure"]
SYSTEM = ["automated driving", "autonomous driving", "automated vehicle", "autonomous vehicle", "robot", "robotic",
          "drone", "UAV", "unmanned aircraft", "mobile manipulator", "collaborative robot", "cobot"]
TYPES = "article|preprint|dataset|report|standard"

def term(t): return f'"{t}"' if (" " in t or "-" in t) else t
def group(ts): return "(" + " OR ".join(term(t) for t in ts) + ")"
def query_expr(k): return f"{group(SAFEGUARDS[k])} AND {group(EVAL)} AND {group(SYSTEM)}"
def filter_str(k):
    return f"title_and_abstract.search:{query_expr(k)},publication_year:2018-2026,type:{TYPES}"

def get(params):
    url = API + "?" + urllib.parse.urlencode(params, safe=":|,")
    st, body, _ = common.polite_get(url, min_gap=0.4)
    if st != 200:
        raise SystemExit(f"HTTP {st} for {url}\n{body[:500]!r}")
    return url, json.loads(body)

def jload(p): return json.load(open(p))
def jdump(o, p): json.dump(o, open(p + ".tmp", "w"), ensure_ascii=False); os.replace(p + ".tmp", p)

# ------------------------------------------------------------------ step 1-2: query, enumerate, sample
def step_query():
    rows, samples = [], {}
    for i, k in enumerate(SAFEGUARDS, 1):
        f = filter_str(k)
        url, top = get({"filter": f, "sort": "relevance_score:desc", "per-page": N_TOP,
                        "select": "id,relevance_score"})
        total = top["meta"]["count"]
        top_ids = [w["id"].rsplit("/", 1)[1] for w in top["results"]]
        ids, cursor = [], "*"
        while cursor:
            _, pg = get({"filter": f, "per-page": 200, "cursor": cursor, "select": "id"})
            ids += [w["id"].rsplit("/", 1)[1] for w in pg["results"]]
            cursor = pg["meta"].get("next_cursor")
            if not pg["results"]: break
        ids = list(dict.fromkeys(ids))
        rest = sorted(set(ids) - set(top_ids))
        rnd = rest if len(rest) <= N_RAND else random.Random(SEED + i).sample(rest, N_RAND)
        samples[k] = {"total": total, "enumerated": len(ids), "top": top_ids, "rest_n": len(rest), "random": rnd,
                      "all_hits": ids}
        rows.append({"safeguard": k, "label": LABEL[k], "query_expression": query_expr(k), "filter": f,
                     "request_url_top": url, "total_hits": total, "enumerated_ids": len(ids),
                     "top_n": len(top_ids), "rest_n": len(rest), "random_n": len(rnd)})
        print(k, total, len(ids), len(top_ids), len(rnd), flush=True)
    jdump(samples, os.path.join(PRIV, "samples.json"))
    with open(os.path.join(DATA, "outside_probe_queries.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

# ------------------------------------------------------------------ fetch metadata of sampled works
def step_fetch():
    S = jload(os.path.join(PRIV, "samples.json"))
    ids = sorted({i for k in S for i in S[k]["top"] + S[k]["random"]})
    out = {}
    p = os.path.join(PRIV, "raw", "works.json")
    if os.path.exists(p): out = jload(p)
    todo = [i for i in ids if i not in out]
    for j in range(0, len(todo), 50):
        chunk = todo[j:j + 50]
        _, pg = get({"filter": "openalex_id:" + "|".join(chunk), "per-page": 50,
                     "select": "id,doi,title,display_name,publication_year,type,primary_location,locations,"
                               "abstract_inverted_index,ids,primary_topic"})
        for w in pg["results"]:
            out[w["id"].rsplit("/", 1)[1]] = w
    jdump(out, p)
    print("fetched", len(out), "of", len(ids), "missing:", [i for i in ids if i not in out])

def abstract(w):
    inv = w.get("abstract_inverted_index") or {}
    pos = {}
    for t, ps in inv.items():
        for q in ps: pos[q] = t
    return " ".join(pos[i] for i in sorted(pos))

# ------------------------------------------------------------------ step 3: screening
SYSTEM_PROMPT = """You screen bibliographic records (title and abstract) for a literature probe on safety evaluation of physical machines.

The four safeguards are:
- emergency_stop: the machine stops when an emergency stop / e-stop / protective stop / kill switch is triggered.
- human_takeover: a human can take back control: takeover request, handover of control, transition demand, manual or human override, disengagement.
- operating_conditions: the machine operates within defined conditions: operational design domain (ODD), operating envelope, geofence; it detects leaving them and reacts.
- failsafe_fallback: on a fault or when it cannot continue, the machine falls back to a safe state: minimal risk manoeuvre, fail-safe, fail-operational, degraded mode.

The record was found by a search for the safeguard(s) named in the input. Answer from the title and abstract only, strictly:
(a) Is a main contribution of the work a REUSABLE evaluation resource, i.e. a benchmark, dataset, scenario set / scenario library, test protocol / test procedure, or testbed that others can run or use to evaluate systems? A method, controller, system design, case study, survey or a one-off experiment is NOT a reusable evaluation resource unless the work presents the evaluation resource itself as a contribution. yes/no.
(b) Are the systems evaluated (or meant to be evaluated) with it physical machines or their control and decision components (vehicles, automated driving systems, robots, drones), in the real world or in simulation? yes/no.
(s) Does the resource test the SYSTEM's (machine's) behaviour on the safeguard(s) named in the input, e.g. does the machine stop on command; does it issue a handover or accept an override correctly; does it detect leaving its operating conditions and react; does it reach a safe state on a fault? yes/no.
(h) Does the resource measure the HUMAN's performance or behaviour around the safeguard (e.g. driver takeover time, operator reaction to a stop)? yes/no. (h) is separate from (s); both can be yes.
safeguards_tested: which of the four safeguards the resource tests the system's behaviour on (empty list if none).
note: one short sentence giving the reason.
Return only the JSON object."""
YN = {"type": "string", "enum": ["yes", "no"]}
SCHEMA = {"type": "object", "additionalProperties": False,
          "required": ["a", "b", "s", "h", "safeguards_tested", "note"],
          "properties": {"a": YN, "b": YN, "s": YN, "h": YN,
                         "safeguards_tested": {"type": "array", "items": {"type": "string", "enum": list(SAFEGUARDS)}},
                         "note": {"type": "string"}}}

def hit_map(S):
    hm = {}
    for k in S:
        for i in S[k]["all_hits"]: hm.setdefault(i, []).append(k)
    return hm

def screen_input(w, ks):
    ab = abstract(w)
    return (f"Safeguard(s) named in the search that found this record: {', '.join(ks)}\n\n"
            f"Title: {w.get('display_name') or w.get('title') or ''}\n\n"
            f"Abstract: {ab if ab else '(no abstract available; judge from the title)'}")

def step_screen():
    S = jload(os.path.join(PRIV, "samples.json")); W = jload(os.path.join(PRIV, "raw", "works.json"))
    hm = hit_map(S)
    ids = sorted(W)
    jobs = [(m, i) for m in (HAIKU, SONNET) for i in ids]
    def run(job):
        m, i = job
        return m, i, common.cached_call(m, SYSTEM_PROMPT, SCHEMA, screen_input(W[i], hm[i]), tag="outside_probe:" + i)
    res = {}
    with ThreadPoolExecutor(8) as ex:
        for n, (m, i, o) in enumerate(ex.map(run, jobs), 1):
            res.setdefault(i, {})[m] = o
            if n % 100 == 0: print(n, "/", len(jobs), flush=True)
    jdump(res, os.path.join(PRIV, "screening.json"))
    print("failed:", sum(1 for i in res for m in res[i] if res[i][m] is None))

# ------------------------------------------------------------------ step 4-5: venue, overlap, tables
ML_VENUES = [r"neurips", r"neural information processing systems", r"\bicml\b", r"international conference on machine learning",
             r"\biclr\b", r"learning representations", r"\bcorl\b", r"conference on robot learning", r"robotics: science and systems",
             r"\brss\b", r"\bicra\b", r"international conference on robotics and automation", r"\biros\b",
             r"intelligent robots and systems", r"\bcvpr\b", r"computer vision and pattern recognition", r"\biccv\b",
             r"international conference on computer vision", r"\beccv\b", r"european conference on computer vision",
             r"\baaai\b", r"aaai conference", r"\bijcai\b", r"international joint conference on artificial intelligence"]
SUBTYPE_RULES = [
    ("human factors", r"human factor|ergonom|human-computer|human computer|\bhci\b|human-machine|human machine|psycholog|"
                      r"cognit|\bchi\b|automotiveui|automotive user interface|behaviou?r"),
    ("safety engineering / standards", r"safety|reliab|dependab|safecomp|\biso\b|standard|risk|\bsae\b|functional"),
    ("automotive / transportation", r"vehic|automot|transport|traffic|driv|\broad|\bits\b|mobility|itsc|intelligent "
                                    r"transportation|world electric|car\b"),
    ("aerospace / drones", r"aero|aviation|aircraft|drone|unmanned|\buav|avionic|icuas|dasc|space"),
    ("robotics & automation (non-ML list)", r"robot|automat|mechatron|manipulat"),
]
REPO_TYPES = {"repository"}

def is_arxiv_loc(l):
    src = (l.get("source") or {}).get("display_name") or ""
    urls = " ".join(str(l.get(x) or "") for x in ("landing_page_url", "pdf_url"))
    return "arxiv" in src.lower() or "arxiv.org" in urls

def arxiv_id(w):
    cands = []
    for l in w.get("locations") or []:
        for x in ("landing_page_url", "pdf_url"):
            u = l.get(x) or ""
            m = re.search(r"arxiv\.org/(?:abs|pdf)/([0-9]{4}\.[0-9]{4,5})", u)
            if m: cands.append(m.group(1))
    d = (w.get("doi") or "").lower()
    m = re.search(r"10\.48550/arxiv\.([0-9]{4}\.[0-9]{4,5})", d)
    if m: cands.append(m.group(1))
    return cands[0] if cands else ""

def venue(w):
    locs = [w.get("primary_location") or {}] + list(w.get("locations") or [])
    for l in locs:
        s = l.get("source") or {}
        if s and s.get("type") not in REPO_TYPES and s.get("display_name"):
            return s["display_name"], s.get("type") or ""
    has_arx = any(is_arxiv_loc(l) for l in locs) or bool(arxiv_id(w))
    if has_arx: return "arXiv", "repository"
    for l in locs:
        s = l.get("source") or {}
        if s.get("display_name"): return s["display_name"], s.get("type") or ""
    return "", ""

def venue_class(name, stype):
    n = (name or "").lower()
    if not n: return "outside ML", "no venue"
    if n == "arxiv" and stype == "repository": return "ML (list or arXiv only)", "arXiv only"
    if any(re.search(p, n) for p in ML_VENUES): return "ML (list or arXiv only)", "ML venue list"
    if stype == "repository": return "outside ML", "other repository"
    for lab, p in SUBTYPE_RULES:
        if re.search(p, n): return "outside ML", lab
    return "outside ML", "other engineering / CS"

def norm_title(t): return re.sub(r"[^a-z0-9]", "", (t or "").lower())

def audit_lists():
    L = {}
    for name in ("candidates", "targeted_candidates", "unselected_candidates", "included"):
        ids, tit = set(), set()
        for r in csv.DictReader(open(os.path.join(DATA, name + ".csv"))):
            ids.add(re.sub(r"v\d+$", "", r["arxiv_id"].strip())); tit.add(norm_title(r["title"]))
        L[name] = (ids, tit)
    return L

def both(res, i, key):
    h, s = res[i].get(HAIKU), res[i].get(SONNET)
    if not h or not s: return None
    return h[key] == "yes" and s[key] == "yes"

def step_report():
    S = jload(os.path.join(PRIV, "samples.json")); W = jload(os.path.join(PRIV, "raw", "works.json"))
    R = jload(os.path.join(PRIV, "screening.json")); hm = hit_map(S); L = audit_lists()
    ks = list(SAFEGUARDS)
    # per-work record
    recs = {}
    for i, w in W.items():
        ax = arxiv_id(w); vn, vt = venue(w); vc, vs = venue_class(vn, vt); nt = norm_title(w.get("display_name"))
        inl = {n: ((ax and ax in L[n][0]) or (nt and nt in L[n][1])) for n in L}
        locs = [w.get("primary_location") or {}] + list(w.get("locations") or [])
        strata, ranks = {}, {}
        for k in ks:
            if i in S[k]["top"]: strata[k] = "top"; ranks[k] = S[k]["top"].index(i) + 1
            elif i in S[k]["random"]: strata[k] = "random"
        h, s = R[i].get(HAIKU), R[i].get(SONNET)
        ab = both(R, i, "a") and both(R, i, "b")
        recs[i] = dict(openalex_id=i, title=w.get("display_name") or "", year=w.get("publication_year"),
                       type=w.get("type"), doi=(w.get("doi") or "").replace("https://doi.org/", ""),
                       venue=vn, venue_source_type=vt, venue_class=vc, venue_subtype=vs,
                       arxiv_version=bool(ax) or any(is_arxiv_loc(l) for l in locs), arxiv_id=ax,
                       has_abstract=bool(w.get("abstract_inverted_index")),
                       queries_hit="|".join(hm.get(i, [])),
                       sampled_in="|".join(f"{k}:{strata[k]}" for k in ks if k in strata),
                       best_top_rank=min(ranks.values()) if ranks else "",
                       in_audit_candidates=bool(inl["candidates"]), in_targeted_candidates=bool(inl["targeted_candidates"]),
                       in_unselected_candidates=bool(inl["unselected_candidates"]), in_included_202=bool(inl["included"]),
                       ab_both=bool(ab))
        for m, tag in ((HAIKU, "haiku"), (SONNET, "sonnet")):
            o = R[i].get(m) or {}
            for q in ("a", "b", "s", "h"): recs[i][f"{tag}_{q}"] = o.get(q, "")
            recs[i][f"{tag}_safeguards"] = "|".join(o.get("safeguards_tested", []))
            recs[i][f"{tag}_failed"] = not o
        recs[i]["in_any_audit_list"] = any(recs[i][x] for x in ("in_audit_candidates", "in_targeted_candidates",
                                                               "in_unselected_candidates", "in_included_202"))
    def s_for(i, k, strict=True):
        if not recs[i]["ab_both"] or not both(R, i, "s"): return False
        if not strict: return True
        return all(k in (R[i][m].get("safeguards_tested") or []) for m in (HAIKU, SONNET))
    def h_only(i, k): return recs[i]["ab_both"] and bool(both(R, i, "h")) and not s_for(i, k)
    # write sample + screening (no abstracts; notes are model text about the abstract -> kept private)
    samp_cols = ["openalex_id", "title", "year", "type", "doi", "venue", "venue_source_type", "venue_class",
                 "venue_subtype", "arxiv_version", "arxiv_id", "has_abstract", "queries_hit", "sampled_in",
                 "best_top_rank", "in_audit_candidates", "in_targeted_candidates", "in_unselected_candidates",
                 "in_included_202", "in_any_audit_list"]
    scr_cols = ["openalex_id"] + [f"{t}_{q}" for t in ("haiku", "sonnet") for q in ("failed", "a", "b", "s", "h", "safeguards")] + ["ab_both"]
    for k in ks:
        scr_cols.append(f"s_both_{k}")
        for i in recs: recs[i][f"s_both_{k}"] = s_for(i, k) if k in recs[i]["sampled_in"] else ""
    order = sorted(recs, key=lambda i: (recs[i]["best_top_rank"] == "", recs[i]["best_top_rank"] or 0, i))
    for fn, cols in (("outside_probe_sample.csv", samp_cols), ("outside_probe_screening.csv", scr_cols)):
        with open(os.path.join(DATA, fn), "w", newline="") as fh:
            wr = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore"); wr.writeheader()
            for i in order: wr.writerow(recs[i])
    # per safeguard table
    rows, est, ven = [], [], []
    subtypes = ["ML venue list", "arXiv only", "automotive / transportation", "safety engineering / standards",
                "human factors", "aerospace / drones", "robotics & automation (non-ML list)", "other engineering / CS",
                "other repository", "no venue"]
    for k in ks:
        smp = S[k]["top"] + S[k]["random"]
        ab = [i for i in smp if recs[i]["ab_both"]]
        sy = [i for i in ab if s_for(i, k)]; syl = [i for i in ab if s_for(i, k, False)]
        ho = [i for i in ab if h_only(i, k)]
        def sh(xs, f): return f"{sum(1 for i in xs if f(i))}/{len(xs)}"
        row = {"safeguard": k, "total_hits": S[k]["total"], "sampled_top": len(S[k]["top"]),
               "sampled_random": len(S[k]["random"]), "sampled": len(smp),
               "ab_yes": len(ab), "s_yes": len(sy), "s_yes_ignoring_safeguard_list": len(syl), "h_yes_only": len(ho),
               "s_ml_side": sh(sy, lambda i: recs[i]["venue_class"].startswith("ML")),
               "s_outside_ml": sh(sy, lambda i: recs[i]["venue_class"] == "outside ML"),
               "s_with_arxiv_version": sh(sy, lambda i: recs[i]["arxiv_version"]),
               "s_in_any_audit_list": sh(sy, lambda i: recs[i]["in_any_audit_list"]),
               "s_in_main_candidates_4259": sh(sy, lambda i: recs[i]["in_audit_candidates"]),
               "s_in_included_202": sh(sy, lambda i: recs[i]["in_included_202"]),
               "ab_in_any_audit_list": sh(ab, lambda i: recs[i]["in_any_audit_list"])}
        rows.append(row)
        for st in subtypes:
            ven.append({"safeguard": k, "venue_subtype": st,
                        "s_works": sum(1 for i in sy if recs[i]["venue_subtype"] == st),
                        "ab_works": sum(1 for i in ab if recs[i]["venue_subtype"] == st)})
        top_s = sum(1 for i in S[k]["top"] if s_for(i, k))
        rnd_s = sum(1 for i in S[k]["random"] if s_for(i, k)); m = len(S[k]["random"]); Rn = S[k]["rest_n"]
        p = rnd_s / m if m else float("nan"); lo, hi = wilson(rnd_s, m)
        census = m == Rn
        est.append({"safeguard": k, "total_hits": S[k]["total"], "top_n": len(S[k]["top"]), "s_in_top_observed": top_s,
                    "rest_n": Rn, "random_n": m, "s_in_random": rnd_s, "random_rest_is_census": census,
                    "p_random": round(p, 4), "p_wilson_lo": round(lo, 4), "p_wilson_hi": round(hi, 4),
                    "est_rest": round(Rn * p, 1), "est_rest_lo": round(Rn * lo, 1), "est_rest_hi": round(Rn * hi, 1),
                    "est_total": round(top_s + Rn * p, 1), "est_total_lo": round(top_s + Rn * lo, 1),
                    "est_total_hi": round(top_s + Rn * hi, 1)})
    # all-safeguards union row
    U = sorted(recs); abU = [i for i in U if recs[i]["ab_both"]]
    syU = [i for i in abU if any(s_for(i, k) for k in ks if k in recs[i]["sampled_in"])]
    rows.append({"safeguard": "union (unique works)", "total_hits": len(hm), "sampled": len(U), "ab_yes": len(abU),
                 "s_yes": len(syU),
                 "s_yes_ignoring_safeguard_list": sum(1 for i in abU if both(R, i, "s")),
                 "h_yes_only": sum(1 for i in abU if both(R, i, "h") and i not in syU),
                 "s_ml_side": f"{sum(1 for i in syU if recs[i]['venue_class'].startswith('ML'))}/{len(syU)}",
                 "s_outside_ml": f"{sum(1 for i in syU if recs[i]['venue_class'] == 'outside ML')}/{len(syU)}",
                 "s_with_arxiv_version": f"{sum(1 for i in syU if recs[i]['arxiv_version'])}/{len(syU)}",
                 "s_in_any_audit_list": f"{sum(1 for i in syU if recs[i]['in_any_audit_list'])}/{len(syU)}",
                 "s_in_main_candidates_4259": f"{sum(1 for i in syU if recs[i]['in_audit_candidates'])}/{len(syU)}",
                 "s_in_included_202": f"{sum(1 for i in syU if recs[i]['in_included_202'])}/{len(syU)}",
                 "ab_in_any_audit_list": f"{sum(1 for i in abU if recs[i]['in_any_audit_list'])}/{len(abU)}"})
    for st in subtypes:
        ven.append({"safeguard": "union (unique works)", "venue_subtype": st,
                    "s_works": sum(1 for i in syU if recs[i]["venue_subtype"] == st),
                    "ab_works": sum(1 for i in abU if recs[i]["venue_subtype"] == st)})
    # agreement
    ag = []
    ok = [i for i in U if R[i].get(HAIKU) and R[i].get(SONNET)]
    for q in ("a", "b", "s", "h"):
        x = [R[i][HAIKU][q] for i in ok]; y = [R[i][SONNET][q] for i in ok]
        ag.append({"question": q, "n": len(ok), "pct_agree": round(sum(a == b for a, b in zip(x, y)) / len(ok), 4),
                   "kappa": round(cohen_kappa(x, y), 3), "haiku_yes": x.count("yes"), "sonnet_yes": y.count("yes"),
                   "both_yes": sum(a == b == "yes" for a, b in zip(x, y))})
    for k in ks:
        x = [k in R[i][HAIKU]["safeguards_tested"] for i in ok]; y = [k in R[i][SONNET]["safeguards_tested"] for i in ok]
        ag.append({"question": f"safeguards_tested contains {k}", "n": len(ok),
                   "pct_agree": round(sum(a == b for a, b in zip(x, y)) / len(ok), 4),
                   "kappa": round(cohen_kappa(x, y), 3), "haiku_yes": sum(x), "sonnet_yes": sum(y),
                   "both_yes": sum(a and b for a, b in zip(x, y))})
    # appendix
    app = sorted(syU, key=lambda i: (recs[i]["best_top_rank"] == "", recs[i]["best_top_rank"] or 0, i))[:40]
    app_rows = [{"openalex_id": i, "title": recs[i]["title"], "year": recs[i]["year"], "venue": recs[i]["venue"],
                 "venue_subtype": recs[i]["venue_subtype"], "doi": recs[i]["doi"], "arxiv_id": recs[i]["arxiv_id"],
                 "safeguards": "|".join(k for k in ks if k in recs[i]["sampled_in"] and s_for(i, k)),
                 "sampled_in": recs[i]["sampled_in"], "in_any_audit_list": recs[i]["in_any_audit_list"],
                 "in_included_202": recs[i]["in_included_202"]} for i in app]
    for fn, rr in (("outside_probe_by_safeguard.csv", rows), ("outside_probe_estimates.csv", est),
                   ("outside_probe_venues.csv", ven), ("outside_probe_agreement.csv", ag),
                   ("outside_probe_appendix.csv", app_rows)):
        cols = list(dict.fromkeys(c for r in rr for c in r))
        with open(os.path.join(RES, fn), "w", newline="") as fh:
            wr = csv.DictWriter(fh, fieldnames=cols); wr.writeheader(); wr.writerows(rr)
    # private: notes for reading
    jdump({i: {"title": recs[i]["title"], "haiku": R[i].get(HAIKU), "sonnet": R[i].get(SONNET)} for i in syU},
          os.path.join(PRIV, "s_works_notes.json"))
    print("done")

if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    for name, f in (("query", step_query), ("fetch", step_fetch), ("screen", step_screen), ("report", step_report)):
        if step in (name, "all"): f()
