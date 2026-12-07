#!/usr/bin/env python3
"""F18. The 82 benchmarks found without value terms, read for each of the four safeguards (as F17 did for the 202).

Thin wrapper around 23_safeguards_uncoded_recall.py; script 23 itself is not changed and its outputs for the 202 are
not touched. Everything that defines the reading is imported from script 23 / 18 unchanged:
  - instruction: s18.system_full(codebook), byte-identical to F17 (its sha256 is logged);
  - schema: s18.SCHEMA_FULL; models: claude-sonnet-5-5 (mid-sized) and claude-opus-5-5 (largest), via
    common.cached_call (claude -p); one call per paper and model, all four safeguards at once; at most 6 in parallel;
  - material: s23.material (first 60,000 characters plus up to six windows of 1,500 characters on each side of
    safeguard-term hits beyond them; term lists of 19_lexical_position.py), with the 82's first-reading codes used only
    to order the later windows, as script 23 does for the 202;
  - invalid replies are retried by cached_call and counted by script 23's wrapper of the claude -p call.
Papers: data/unselected_included.csv (82); texts /home/user/work/benchaudit3/texts (fetched by 12_unselected_sample.py;
if one is missing it is fetched as script 03 did, User-Agent research-script/1.0, and if that fails it is counted as
unread, not dropped). Domain label: sonnet_domain, as used in F15. First-reading codes: data/unselected_codes.csv (two
coders). F15 classes (data/unselected_safeguard_kinds.csv) are carried for the 8 coded pairs.
--build fixes the paper list and every paper's material and logs their sha256 and the time before any call.
Counting rule (as in FOLLOWUP5 "Counting rule used in the paper"): agreed = both models, coded pairs as classed in F15,
other pairs as classed in F18; upper bound = at least one model in at least one reading.
Outputs: data/unselected_recall_kinds.csv (328 rows); results/unselected_recall_counts.csv, _T_list.csv,
_agreement.csv, _log.txt. Private: /home/user/work/safeguard_frame/unselected_recall.
Run: python3 24_safeguards_unselected_recall.py --build | --run | --analyse
"""
import hashlib, importlib.util, json, os, sys, time
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_argv = sys.argv; sys.argv = [sys.argv[0]]
_spec = importlib.util.spec_from_file_location("s23", os.path.join(HERE, "23_safeguards_uncoded_recall.py"))
s23 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(s23); sys.argv = _argv
s18 = s23.s18
import common
from common import DATA, RES, cached_call, cohen_kappa, load_codebook, polite_get

PRIV = "/home/user/work/safeguard_frame/unselected_recall"
for d in ("cache", "logs", "material"): os.makedirs(os.path.join(PRIV, d), exist_ok=True)
common.WORK = PRIV
TEXTS = "/home/user/work/benchaudit3/texts"
PRINCIPLES, MODELS, RX, K = s23.PRINCIPLES, s23.MODELS, s23.RX, ["T", "P", "C", "M", "N", "U"]
LOG_PUB = os.path.join(RES, "unselected_recall_log.txt")
LIST_JSON = os.path.join(PRIV, "papers.json")
sha = lambda b: hashlib.sha256(b.encode() if isinstance(b, str) else b).hexdigest()


def log(msg):
    line = time.strftime("%Y-%m-%dT%H:%M:%S ") + msg
    print(line)
    for p in (LOG_PUB, os.path.join(PRIV, "logs", "recall.log")): open(p, "a").write(line + "\n")


def load():
    inc = pd.read_csv(os.path.join(DATA, "unselected_included.csv"), dtype={"arxiv_id": str})
    assert len(inc) == 82
    codes = pd.read_csv(os.path.join(DATA, "unselected_codes.csv"), dtype={"arxiv_id": str})
    coded = {(r.arxiv_id, r.principle) for r in codes[codes.principle.isin(PRINCIPLES)].itertuples()}
    assert len(coded) == 8
    return inc, coded


def get_text(aid):
    p = os.path.join(TEXTS, aid + ".txt")
    if os.path.exists(p): return open(p, errors="replace").read(), "on_disk"
    st, body, ct = polite_get(f"https://arxiv.org/pdf/{aid}")          # fallback, not expected to be needed
    if st == 200 and body[:4] == b"%PDF":
        import fitz
        with fitz.open(stream=body, filetype="pdf") as doc: t = "\n".join(pg.get_text() for pg in doc)
        if len(t) > 5000:
            open(os.path.join(PRIV, "material", aid + ".fetched.txt"), "w").write(t); return t, "fetched_pdf"
    return "", "unread_fetch_failed"


def build():
    inc, coded = load()
    cb = {p["id"]: p for p in load_codebook()["principles"]}
    SYS = s18.system_full(cb)
    mats, srcs = {}, {}
    for r in inc.itertuples():
        t, src = get_text(r.arxiv_id); srcs[r.arxiv_id] = src
        if not t: continue
        m, info = s23.material(r.arxiv_id, r.title, t, coded)
        info["text_source"] = src
        open(os.path.join(PRIV, "material", r.arxiv_id + ".txt"), "w").write(m)
        json.dump(info, open(os.path.join(PRIV, "material", r.arxiv_id + ".json"), "w"))
        mats[r.arxiv_id] = sha(m)
    papers = sorted(inc.arxiv_id)
    json.dump({"papers": papers, "material_sha256": mats, "text_source": srcs}, open(LIST_JSON, "w"), indent=1)
    log(f"BUILD before any call: papers={len(papers)} sha256(list)={sha(json.dumps(papers))} "
        f"sha256(materials)={sha(json.dumps(mats, sort_keys=True))} materials built={len(mats)} "
        f"unread (fetch failed)={sum(v == 'unread_fetch_failed' for v in srcs.values())}")
    log(f"  instruction sha256={sha(SYS)} (s18.system_full, as in F17); schema sha256={sha(json.dumps(s18.SCHEMA_FULL, sort_keys=True))}")
    log("  papers: " + " ".join(papers))


def run():
    from concurrent.futures import ThreadPoolExecutor
    L = json.load(open(LIST_JSON))
    cb = {p["id"]: p for p in load_codebook()["principles"]}
    SYS = s18.system_full(cb)
    for a, h in L["material_sha256"].items():          # material unchanged since --build
        assert sha(open(os.path.join(PRIV, "material", a + ".txt")).read()) == h, a
    jobs = [(a, mod) for _, mod in MODELS for a in sorted(L["material_sha256"])]
    log(f"RUN start: {len(jobs)} calls; instruction sha256={sha(SYS)}")
    def one(j):
        a, mod = j
        return j, cached_call(mod, SYS, s18.SCHEMA_FULL, open(os.path.join(PRIV, "material", a + ".txt")).read(),
                              tag=f"unselected_recall:{a}")
    with ThreadPoolExecutor(6) as ex: out = dict(ex.map(one, jobs))
    json.dump({f"{m}|{a}": v for (a, m), v in out.items()}, open(os.path.join(PRIV, "raw_outputs.json"), "w"),
              ensure_ascii=False, indent=1)
    log(f"RUN done: claude -p invocations {s23._calls['n']}, invalid replies retried {s23._calls['invalid']}, "
        f"calls without a valid reply {sum(v is None for v in out.values())}")


def analyse():
    inc, coded = load(); I = inc.set_index("arxiv_id")
    L = json.load(open(LIST_JSON))
    raw = json.load(open(os.path.join(PRIV, "raw_outputs.json")))
    f15 = pd.read_csv(os.path.join(DATA, "unselected_safeguard_kinds.csv"), dtype={"arxiv_id": str}).set_index(["arxiv_id", "principle"])
    recs, priv = [], []
    for a in L["papers"]:
        mp = os.path.join(PRIV, "material", a + ".json")
        info = json.load(open(mp)) if os.path.exists(mp) else {"share_of_text_read": 0.0}
        t, _ = get_text(a)
        for p in PRINCIPLES:
            r = {"arxiv_id": a, "principle": p, "domain": I.loc[a, "sonnet_domain"], "system_type": I.loc[a, "sonnet_system_type"],
                 "in_set_A": False, "in_set_B": I.loc[a, "sonnet_domain"] == "driving", "in_set_C": I.loc[a, "sonnet_domain"] == "aerial",
                 "in_set_D": I.loc[a, "sonnet_domain"] not in ("driving", "aerial"),
                 "coded_first_reading": (a, p) in coded, "term_in_full_text": bool(RX[p].search(t)),
                 "share_of_text_read": info["share_of_text_read"]}
            r["in_set_A"] = r["term_in_full_text"] and not r["coded_first_reading"]
            for tag, mod in MODELS:
                o = (raw.get(f"{mod}|{a}") or {}).get(p) or {"class": "UNREAD", "quote": "", "metric": "", "centrality": ""}
                q = o.get("quote", "")
                r[f"class_{tag}"] = o["class"]; r[f"metric_{tag}"] = o.get("metric", "") if o["class"] == "T" else ""
                r[f"centrality_{tag}"] = o.get("centrality", "")
                r[f"quote_verified_{tag}"] = s18.quote_check(q, t)[0] if q else False
                if (a, p) in coded:
                    r[f"f15_class_{tag}"] = f15.loc[(a, p), "sonnet_class" if tag == "mid" else "opus_class"]
                priv.append({"arxiv_id": a, "principle": p, "model": tag, "class": o["class"], "reason": o.get("reason", ""),
                             "quote_30_words": " ".join(s18.norm(q).split()[:30])})
            recs.append(r)
    df = pd.DataFrame(recs); assert len(df) == 328
    df.to_csv(os.path.join(DATA, "unselected_recall_kinds.csv"), index=False)
    pd.DataFrame(priv).to_csv(os.path.join(PRIV, "quotes_private.csv"), index=False)
    T = lambda s: s == "T"
    df["agreed"] = [(T(r.f15_class_mid) and T(r.f15_class_largest)) if r.coded_first_reading else (T(r.class_mid) and T(r.class_largest))
                    for r in df.itertuples()]
    df["upper"] = [T(r.class_mid) or T(r.class_largest) or (r.coded_first_reading and (T(r.f15_class_mid) or T(r.f15_class_largest)))
                   for r in df.itertuples()]
    rows = []
    for label, d in (("all 82", df), ("driving", df[df.in_set_B]), ("aerial", df[df.in_set_C]), ("other", df[df.in_set_D])):
        r = {"benchmarks": label, "n": d.arxiv_id.nunique()}
        for p in PRINCIPLES:
            x = d[d.principle == p]
            r[f"{p}_agreed"] = int(x.agreed.sum()); r[f"{p}_upper"] = int(x.upper.sum())
        r["any_agreed"] = d[d.agreed].arxiv_id.nunique(); r["any_upper"] = d[d.upper].arxiv_id.nunique()
        rows.append(r)
    cnt = pd.DataFrame(rows)
    # class distribution of this pass, both / either, coded vs uncoded
    dist = []
    for cd in (True, False):
        d = df[df.coded_first_reading == cd]
        for w in ("both", "either"):
            x = {"coded_first_reading": cd, "labels": w, "pairs": len(d)}
            for c in K + ["UNREAD"]:
                x[c] = int(((d.class_mid == c) & (d.class_largest == c)).sum() if w == "both" else ((d.class_mid == c) | (d.class_largest == c)).sum())
            dist.append(x)
    cnt.to_csv(os.path.join(RES, "unselected_recall_counts.csv"), index=False)
    pd.DataFrame(dist).to_csv(os.path.join(RES, "unselected_recall_class_distribution.csv"), index=False)
    print(cnt.to_string()); print(pd.DataFrame(dist).to_string())
    t = df[df.upper].copy()
    t["title"] = [I.loc[a, "title"][:70] for a in t.arxiv_id]
    t["description"] = [DESCRIPTIONS.get((r.arxiv_id, r.principle), "") for r in t.itertuples()]
    t["analyst_reading"] = [READINGS.get((r.arxiv_id, r.principle), "") for r in t.itertuples()]
    keep = ["arxiv_id", "title", "domain", "principle", "coded_first_reading", "class_mid", "class_largest",
            "metric_mid", "metric_largest", "quote_verified_mid", "quote_verified_largest", "agreed", "description", "analyst_reading"]
    t[[c for c in keep if c in t]].to_csv(os.path.join(RES, "unselected_recall_T_list.csv"), index=False)
    pd.set_option("display.max_colwidth", 100); pd.set_option("display.width", 250)
    print(t[["arxiv_id", "title", "domain", "principle", "coded_first_reading", "class_mid", "class_largest", "metric_mid", "metric_largest"]].to_string())
    ag = []
    def tvn(x, y, label):
        a, b = (x == "T"), (y == "T")
        ag.append({"comparison": label, "pairs": len(x), "percent_agreement_T_vs_not_T": round(100 * (a == b).mean(), 1),
                   "kappa_T_vs_not_T": round(cohen_kappa(a, b), 3), "T_T": int((a & b).sum()), "T_notT": int((a & ~b).sum()),
                   "notT_T": int((~a & b).sum()), "notT_notT": int((~a & ~b).sum())})
    u = df[~df.coded_first_reading]; tvn(u.class_mid, u.class_largest, "uncoded pairs: mid vs largest (T_notT = mid T only)")
    c = df[df.coded_first_reading]
    for tag in ("mid", "largest"): tvn(c[f"f15_class_{tag}"], c[f"class_{tag}"], f"coded pairs, {tag}: F15 vs F18 (T_notT = T in F15 only)")
    pd.DataFrame(ag).to_csv(os.path.join(RES, "unselected_recall_agreement.csv"), index=False)
    print(pd.DataFrame(ag).to_string())
    infos = [json.load(open(os.path.join(PRIV, "material", a + ".json"))) for a in L["material_sha256"]]
    lg = [i for i in infos if i["text_chars"] > s23.HEAD]
    print("papers longer than 60,000:", len(lg), "| late hits", sum(i["n_late_hits"] for i in lg), "| left unread",
          sum(i["late_hits_unread"] for i in lg), "| share read median", pd.Series([i["share_of_text_read"] for i in infos]).median(),
          "min", min(i["share_of_text_read"] for i in infos), "| chars read", sum(i["chars_shown"] for i in infos), "of", sum(i["text_chars"] for i in infos))
    for tag in ("mid", "largest"):
        nn = df[~df[f"class_{tag}"].isin(["N", "UNREAD"])]
        print(tag, "non-N quotes verified", int(nn[f"quote_verified_{tag}"].sum()), "of", len(nn))


# analyst's own words, filled after reading the passages (a model's reading, not a person's)
DESCRIPTIONS = {}
READINGS = {}

if __name__ == "__main__":
    if "--build" in sys.argv: build()
    if "--run" in sys.argv: run()
    if "--analyse" in sys.argv: analyse()
