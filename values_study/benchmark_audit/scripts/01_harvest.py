#!/usr/bin/env python3
"""Step 1: harvest candidate papers from the arXiv API (title + abstract search, three term groups, date window).

Usage:
  python3 01_harvest.py --count            # only report totalResults per sub-query (no harvest)
  python3 01_harvest.py [--drop-dataset] [--drop-g3 adversarial,security,values,risk]

Writes raw Atom pages to WORK/raw/harvest/, the full candidate table (with abstracts) to WORK/candidates_full.jsonl,
the shareable table (no abstracts) to data/candidates.csv and the query log to data/harvest_queries.json.
Requests are >= 3.1 s apart with User-Agent 'research-script/1.0'. Resumable: saved pages are reused.
"""
import argparse, csv, json, os, re, sys, time, urllib.parse
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, WORK, polite_get

G1 = ["benchmark", "benchmarks", "benchmarking", "evaluation suite", "test suite", "evaluation framework", "testbed",
      "red teaming", "red-teaming", "stress test", "dataset"]
G2 = ["embodied", "robot", "robots", "robotic", "robotics", "vision-language-action", "VLA", "autonomous driving",
      "autonomous vehicle", "autonomous vehicles", "self-driving", "drone", "drones", "UAV", "humanoid", "physical AI",
      "mobile manipulation", "household agent", "embodied agent", "embodied agents"]
G3 = ["safety", "safe", "unsafe", "risk", "risks", "hazard", "hazards", "hazardous", "harm", "harmful", "ethics", "ethical",
      "moral", "trust", "trustworthy", "trustworthiness", "alignment", "jailbreak", "jailbreaking", "privacy", "fairness",
      "bias", "social norms", "norms", "values", "responsible", "oversight", "accountability", "dignity", "deception",
      "refusal", "misuse", "security", "adversarial"]
DATE = "submittedDate:[202201010000 TO 202611302359]"
API = "https://export.arxiv.org/api/query"
NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom", "os": "http://a9.com/-/spec/opensearch/1.1/"}

def term(t):
    t = f'"{t}"' if (" " in t or "-" in t) else t
    return f"ti:{t} OR abs:{t}"

def group(ts): return "(" + " OR ".join(term(t) for t in ts) + ")"

def build_queries(g1, g2, g3, n_chunks):
    """Split G2 into n_chunks sub-queries (the conjunction over all chunks equals the full query)."""
    chunks = [g2[i::n_chunks] for i in range(n_chunks)]
    return [f"{group(g1)} AND {group(c)} AND {group(g3)} AND {DATE}" for c in chunks]

def fetch(q, start, n, tag, save=True):
    d = os.path.join(WORK, "raw", "harvest"); os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, f"{tag}_{start:06d}_{n}.xml")
    if os.path.exists(fn) and os.path.getsize(fn) > 500:
        return open(fn, "rb").read()
    url = API + "?" + urllib.parse.urlencode({"search_query": q, "start": start, "max_results": n,
                                              "sortBy": "submittedDate", "sortOrder": "ascending"})
    for attempt in range(6):
        st, body, _ = polite_get(url, min_gap=3.1)
        if st == 200 and b"<feed" in body and b"arxiv.org/api/errors" not in body:
            root = ET.fromstring(body)
            total = int(root.find("os:totalResults", NS).text)
            got = len(root.findall("a:entry", NS))
            # arXiv sometimes returns an empty page transiently; retry before accepting it
            if got == 0 and start < total:
                print(f"  empty page at start={start} (total={total}); retry {attempt+1}", flush=True); time.sleep(20 * (attempt + 1)); continue
            if save: open(fn, "wb").write(body)
            return body
        print(f"  status {st} or API error feed; retry {attempt+1}", flush=True); time.sleep(30 * (attempt + 1))
    raise SystemExit(f"failed to fetch {tag} start={start}")

def parse(body):
    root = ET.fromstring(body)
    total = int(root.find("os:totalResults", NS).text)
    out = []
    for e in root.findall("a:entry", NS):
        aid = e.find("a:id", NS).text.rsplit("/abs/", 1)[-1]
        aid = re.sub(r"v\d+$", "", aid)
        pc = e.find("arxiv:primary_category", NS)
        out.append({"arxiv_id": aid,
                    "title": re.sub(r"\s+", " ", e.find("a:title", NS).text or "").strip(),
                    "abstract": re.sub(r"\s+", " ", e.find("a:summary", NS).text or "").strip(),
                    "authors": [a.find("a:name", NS).text for a in e.findall("a:author", NS)],
                    "primary_category": pc.get("term") if pc is not None else "",
                    "categories": [c.get("term") for c in e.findall("a:category", NS)],
                    "published": (e.find("a:published", NS).text or "")[:10]})
    return total, out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", action="store_true"); ap.add_argument("--drop-dataset", action="store_true")
    ap.add_argument("--drop-g3", default=""); ap.add_argument("--chunks", type=int, default=4)
    a = ap.parse_args()
    g1 = [t for t in G1 if not (a.drop_dataset and t == "dataset")]
    drop = {x.strip() for x in a.drop_g3.split(",") if x.strip()}
    g3 = [t for t in G3 if t not in drop]
    qs = build_queries(g1, G2, g3, a.chunks)
    variant = f"g1{'-nodataset' if a.drop_dataset else ''}_g3drop-{'-'.join(sorted(drop)) or 'none'}_c{a.chunks}"
    if a.count:
        for i, q in enumerate(qs):
            total, _ = parse(fetch(q, 0, 1, f"count_{variant}_{i}", save=False))
            print(f"sub-query {i}: totalResults={total}", flush=True)
        sys.exit()
    log = {"harvest_started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "api": API, "variant": variant,
           "G1": g1, "G2": G2, "G3": g3, "dropped_G3": sorted(drop), "dataset_in_G1": not a.drop_dataset,
           "date_filter": DATE, "sort": "submittedDate ascending", "sub_queries": []}
    allrecs = {}
    for i, q in enumerate(qs):
        tag = f"{variant}_q{i}"
        total, recs = parse(fetch(q, 0, 2000, tag)); start = 2000
        while start < total:
            t2, r2 = parse(fetch(q, start, 2000, tag)); recs += r2; start += 2000
        ids = {r["arxiv_id"] for r in recs}
        new = 0
        for r in recs:
            if r["arxiv_id"] not in allrecs: allrecs[r["arxiv_id"]] = r; new += 1
        log["sub_queries"].append({"index": i, "query": q, "totalResults": total, "records_returned": len(recs),
                                   "unique_ids": len(ids), "new_unique_ids": new})
        print(f"sub-query {i}: total={total} returned={len(recs)} unique={len(ids)} new={new}", flush=True)
    log["harvest_finished"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    # date window check on the published date (submittedDate filter is applied server-side to the first version)
    recs = sorted(allrecs.values(), key=lambda r: r["arxiv_id"])
    log["unique_candidates"] = len(recs)
    with open(os.path.join(WORK, "candidates_full.jsonl"), "w") as f:
        for r in recs: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(os.path.join(DATA, "candidates.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["arxiv_id", "title", "year", "primary_category"])
        for r in recs: w.writerow([r["arxiv_id"], r["title"], r["published"][:4], r["primary_category"]])
    json.dump(log, open(os.path.join(DATA, "harvest_queries.json"), "w"), indent=1)
    print("unique candidates:", len(recs))
