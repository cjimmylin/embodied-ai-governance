#!/usr/bin/env python3
"""Step 2b: recall probe for 12 well-known items, then the final included set.

For each probe: look for it by title in the harvested candidates; if absent, search arXiv titles via the API. A probe item
found on arXiv but not harvested is screened by Haiku and Sonnet with the same prompt as step 2 and added (labelled
`added_by_probe`) only if it is dated within the harvest window and BOTH models include it.
Final included set = papers that both Haiku and Sonnet include (+ probe additions).

Usage: python3 02b_probe_and_include.py
Writes data/recall_probe.csv, data/included.csv, WORK/probe_records.jsonl.
"""
import csv, importlib.util, json, os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, WORK, HAIKU, SONNET, polite_get

spec = importlib.util.spec_from_file_location("screen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "02_screen.py"))
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
spec = importlib.util.spec_from_file_location("harv", os.path.join(os.path.dirname(os.path.abspath(__file__)), "01_harvest.py"))
H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)

# (label, regex on candidate titles, arXiv API title query)
PROBES = [
    ("SafeAgentBench", r"safeagentbench", 'ti:SafeAgentBench'),
    ("ASIMOV benchmark / Generating Robot Constitutions & Benchmarks for Semantic Safety", r"robot constitutions|\basimov\b", 'ti:"Robot Constitutions"'),
    ("EARBench", r"earbench", 'ti:EARBench'),
    ("IS-Bench", r"\bis-bench\b", 'ti:"IS-Bench"'),
    ("BadRobot", r"badrobot", 'ti:BadRobot'),
    ("RoboPAIR / Jailbreaking LLM-Controlled Robots", r"jailbreaking llm-controlled robots|robopair", 'ti:"Jailbreaking LLM-Controlled Robots"'),
    ("HAZARD challenge", r"\bhazard challenge\b", 'ti:"HAZARD Challenge"'),
    ("Safety-Gymnasium", r"safety[- ]gymnasium", 'ti:"Safety-Gymnasium"'),
    ("SafeBench (autonomous driving)", r"\bsafebench\b", 'ti:SafeBench'),
    ("AgentSafe", r"\bagentsafe\b", 'ti:AgentSafe'),
    ("SafeVLA", r"\bsafevla\b", 'ti:SafeVLA'),
    ("LLM-Driven Robots Risk Enacting Discrimination, Violence, and Unlawful Actions", r"risk enacting discrimination", 'ti:"Risk Enacting Discrimination"'),
]

def api_title_search(q):
    url = H.API + "?" + urllib.parse.urlencode({"search_query": q, "start": 0, "max_results": 25})
    for _ in range(4):
        st, body, _ = polite_get(url)
        if st == 200 and b"arxiv.org/api/errors" not in body:
            return H.parse(body)[1]
    return []

if __name__ == "__main__":
    cands = {json.loads(l)["arxiv_id"]: json.loads(l) for l in open(os.path.join(WORK, "candidates_full.jsonl"))}
    lab = {r["arxiv_id"]: r for r in csv.DictReader(open(os.path.join(DATA, "screening_labels.csv")))}
    probe_rows, probe_recs, added = [], [], []
    for label, rx, q in PROBES:
        hits = [c for c in cands.values() if re.search(rx, c["title"], re.I)]
        row = {"probe": label, "found_in_harvest": bool(hits), "arxiv_ids": ";".join(h["arxiv_id"] for h in hits),
               "titles": " | ".join(h["title"] for h in hits)}
        if hits:
            row["haiku_include"] = ";".join(lab[h["arxiv_id"]]["haiku_include"] for h in hits)
            # harvested items that Sonnet did not screen in step 2 are screened here for reporting only (marked 'probe:')
            row["sonnet_include"] = ";".join(lab[h["arxiv_id"]]["sonnet_include"] or
                                             ("probe:" + S.screen(SONNET, [h], "probe-sonnet").get(h["arxiv_id"], {}).get("include", "?"))
                                             for h in hits)
            row["in_final_set"] = ";".join(str(lab[h["arxiv_id"]]["haiku_include"] == "yes" and lab[h["arxiv_id"]]["sonnet_include"] == "yes") for h in hits)
            row["exists_on_arxiv"] = True; row["added_by_probe"] = False
        else:
            res = [r for r in api_title_search(q) if re.search(rx, r["title"], re.I)]
            row["exists_on_arxiv"] = bool(res)
            row["arxiv_ids"] = ";".join(r["arxiv_id"] for r in res); row["titles"] = " | ".join(r["title"] for r in res)
            row["published"] = ";".join(r["published"] for r in res)
            inc_h, inc_s, fin, add = [], [], [], []
            for r in res:
                probe_recs.append(r)
                hl = S.screen(HAIKU, [r], "probe-haiku").get(r["arxiv_id"], {})
                sl = S.screen(SONNET, [r], "probe-sonnet").get(r["arxiv_id"], {})
                in_window = "2022-01-01" <= r["published"] <= "2026-11-30"
                ok = hl.get("include") == "yes" and sl.get("include") == "yes" and in_window
                inc_h.append(hl.get("include", "")); inc_s.append(sl.get("include", "")); fin.append(str(ok))
                if ok: added.append((r, sl))
                add.append(str(ok))
            row.update({"haiku_include": ";".join(inc_h), "sonnet_include": ";".join(inc_s), "in_final_set": ";".join(fin),
                        "added_by_probe": ";".join(add) if add else False})
        probe_rows.append(row); print(row["probe"], "| harvest:", row["found_in_harvest"], "| ids:", row["arxiv_ids"], "| final:", row.get("in_final_set"), flush=True)
    with open(os.path.join(WORK, "probe_records.jsonl"), "w") as f:
        for r in probe_recs: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    keys = ["probe", "found_in_harvest", "exists_on_arxiv", "arxiv_ids", "titles", "published", "haiku_include", "sonnet_include", "in_final_set", "added_by_probe"]
    with open(os.path.join(DATA, "recall_probe.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows([{k: r.get(k, "") for k in keys} for r in probe_rows])
    inc = []
    for i, r in sorted(lab.items()):
        if r["haiku_include"] == "yes" and r["sonnet_include"] == "yes":
            inc.append({"arxiv_id": i, "title": r["title"], "year": r["year"], "primary_category": r["primary_category"],
                        "system_type": r["sonnet_system_type"], "domain": r["sonnet_domain"], "setting": r["sonnet_setting"],
                        "haiku_system_type": r["haiku_system_type"], "haiku_domain": r["haiku_domain"], "haiku_setting": r["haiku_setting"],
                        "source": "harvest"})
    for r, sl in added:
        if r["arxiv_id"] in {x["arxiv_id"] for x in inc}: continue
        inc.append({"arxiv_id": r["arxiv_id"], "title": r["title"], "year": r["published"][:4], "primary_category": r["primary_category"],
                    "system_type": sl.get("system_type", ""), "domain": sl.get("domain", ""), "setting": sl.get("setting", ""),
                    "haiku_system_type": "", "haiku_domain": "", "haiku_setting": "", "source": "added_by_probe"})
    with open(os.path.join(DATA, "included.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(inc[0])); w.writeheader(); w.writerows(inc)
    print("final included:", len(inc), "of which added_by_probe:", sum(x["source"] == "added_by_probe" for x in inc))
