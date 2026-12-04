#!/usr/bin/env python3
"""Draw the 50-source pilot sample from the CEI team dataset (21 Nov 2026 snapshot).
Usage: python3 -I sample.py <drive_dir> <repo_dir>
  <drive_dir> holds core/ and michelle/ (the unzipped raw-data archives) and zips/Sources.xlsx.
Groups: A = 22 sources already in this repository's corpus (same link), B = 23 new sources,
C = 5 sources the rubric rejected as 'not about AI' that are about drones, vehicles or robots."""
import csv, os, re, sys, random, glob, collections, openpyxl
csv.field_size_limit(10**9)
D, REPO = sys.argv[1], sys.argv[2]
OUT = os.path.join(REPO, "pilot_tier1", "sample.csv")
rnd = random.Random(20261204)
def norm(u):
    u = (u or "").strip().lower(); u = re.sub(r"^https?://(www\.)?", "", u); return u.rstrip("/")
# text index: (region, cand_id) for the team searches, cand_id alone for the sitemap harvest (M ids are unique)
idx = {}
for p in glob.glob(os.path.join(D, "core/data/robotics-humanoids/06_results/_rubric_passed/**/text/*.txt"), recursive=True):
    parts = p.split(os.sep); region = parts[-3]; idx.setdefault((region, os.path.basename(p)[:-4]), p)
for p in glob.glob(os.path.join(D, "michelle/data/**/text/M*.txt"), recursive=True):
    idx.setdefault(("*", os.path.basename(p)[:-4]), p)
def text_for(region, cand):
    return idx.get((region, cand)) or (idx.get(("*", cand)) if cand.startswith("M") else None)
# dataset rows with the team's labels
wb = openpyxl.load_workbook(os.path.join(D, "zips/Sources.xlsx"), read_only=True)
rows = list(wb["Sources"].iter_rows(values_only=True)); h = rows[0]
team = {r[0]: dict(zip(h, r)) for r in rows[1:]}
alls = list(csv.DictReader(open(os.path.join(D, "core/data/robotics-humanoids/06_results/_rubric_passed/all_sources_2026-11-21.csv"), encoding="utf-8-sig")))
repo = {}
for r in csv.DictReader(open(os.path.join(REPO, "data/master_table.csv"), encoding="utf-8-sig")):
    if r["source_url"] and r["text_usable"] == "True": repo.setdefault(norm(r["source_url"]), r["doc_id"])
cands = []
seen = set()
for r in alls:
    did = r["dataset_id"]
    if not did or did in seen or not r["stage"].startswith("4 passed (in"): continue
    seen.add(did); t = team.get(did); tp = text_for(r["region"], r["cand_id"])
    if not t or not tp or os.path.getsize(tp) < 1500: continue
    cands.append(dict(dataset_id=did, region=r["region"], cand_id=r["cand_id"], run=r["run"], title=t["Title"], url=t["Link"], country=t["Country or body"],
        team_tier=t["Tier"], team_physical_ai=t["Physical AI"], team_doc_type=t["Document type"], team_binding=t["Binding"], team_language=t["Language"],
        found_by=t["Found by"], repo_doc_id=repo.get(norm(t["Link"]), ""), text_path=os.path.relpath(tp, D)))
pat = re.compile(r"drone|unmanned|remotely piloted|autonomous vehicle|automated vehicle|self-driving|robot", re.I)
rej = []
for r in alls:
    if r["rubric_failed_gate"] == "g2_ai_nexus" and pat.search(r["rubric_why"] + " " + r["title"]):
        tp = text_for(r["region"], r["cand_id"])
        if tp and os.path.getsize(tp) >= 1500:
            rej.append(dict(dataset_id="", region=r["region"], cand_id=r["cand_id"], run=r["run"], title=r["title"], url=r["url"], country=r["issuer_country"],
                team_tier="Rejected (g2 not about AI)", team_physical_ai="", team_doc_type="", team_binding="", team_language="", found_by=r["origin"],
                repo_doc_id=repo.get(norm(r["url"]), ""), text_path=os.path.relpath(tp, D)))
# region quotas for groups A+B (45), split as evenly as the pools allow
quota = {"Europe": 9, "Asia": 7, "USA": 6, "Latin America and Caribbean": 5, "Middle East": 4, "Africa": 4, "Oceania": 3, "Canada and Greenland": 3, "Global": 4}
pick = []
for region, q in quota.items():
    pool = [c for c in cands if c["region"] == region]; rnd.shuffle(pool)
    a = [c for c in pool if c["repo_doc_id"]]; b = [c for c in pool if not c["repo_doc_id"]]
    na = min(len(a), q // 2 + (q % 2 if region in ("Europe", "Asia", "Latin America and Caribbean", "Oceania") else 0))
    # within each half, prefer variety: physical AI yes/no and different doc types
    def varied(lst, n):
        out, types = [], collections.Counter()
        for c in sorted(lst, key=lambda c: (types[c["team_doc_type"]], rnd.random())):
            if len(out) == n: break
            out.append(c); types[c["team_doc_type"]] += 1
        return out
    sa = varied(a, na); sb = varied(b, q - len(sa))
    for c in sa: c["group"] = "A in repo"
    for c in sb: c["group"] = "B new"
    pick += sa + sb
# make sure non-English texts are represented: swap in up to 6 non-English B sources if fewer than 6 in the sample
non_en = [c for c in pick if c["team_language"] not in ("English", None)]
if len(non_en) < 6:
    extra = [c for c in cands if c not in pick and c["team_language"] not in ("English", None, "unknown (garbled text)") and not c["repo_doc_id"]]
    rnd.shuffle(extra)
    for c in extra[: 6 - len(non_en)]:
        drop = next(p for p in pick if p["group"] == "B new" and p["region"] == c["region"] and p["team_language"] == "English") if any(p["group"] == "B new" and p["region"] == c["region"] and p["team_language"] == "English" for p in pick) else None
        if drop: pick.remove(drop); c["group"] = "B new"; pick.append(c)
# top up to 45 when a region's pool is too small, preferring physical AI sources
short = 45 - len(pick)
if short > 0:
    extra = [c for c in cands if c not in pick and c["team_physical_ai"] == "Yes"]; rnd.shuffle(extra)
    for c in extra[:short]: c["group"] = "A in repo" if c["repo_doc_id"] else "B new"; pick.append(c)
rnd.shuffle(rej); seen_r = set(); rc = []
for c in rej:
    if len(rc) == 5: break
    if c["region"] in seen_r: continue
    seen_r.add(c["region"]); c["group"] = "C rejected drone/vehicle/robot"; rc.append(c)
pick += rc
cols = ["pilot_id","group","dataset_id","region","country","title","url","found_by","team_tier","team_physical_ai","team_doc_type","team_binding","team_language","repo_doc_id","cand_id","run","text_path"]
FOUND = {"Jimmy's list": "Project lead's list", "Michelle's sitemap harvest": "Sitemap harvest", "Michelle's sitemap harvest (D95)": "Sitemap harvest",
         "Our searches": "Team searches", "Search (Sept to Oct)": "Team searches"}
for c in pick: c["found_by"] = FOUND.get(c["found_by"], c["found_by"])
with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, cols); w.writeheader()
    for i, c in enumerate(pick, 1): w.writerow({"pilot_id": f"P{i:02d}", **{k: c.get(k, "") for k in cols if k != "pilot_id"}})
print("candidates", len(cands), "rejected with text", len(rej), "picked", len(pick))
for k in ["group", "region", "team_physical_ai", "team_doc_type", "team_language", "found_by"]:
    print(k, dict(collections.Counter(c[k] for c in pick)))
