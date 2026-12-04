#!/usr/bin/env python3
"""Tier 1 pilot: check the annotations and compare them with (1) this repository's earlier labels (group A),
(2) the CEI team's labels in the 21 Nov dataset (groups A and B), and (3) look at the rejected drone/vehicle/robot sources (group C).
Also checks that every quote is copied word for word from the text the model read, and estimates the cost of the full run.
Usage: python3 -I compare.py <drive_dir> [annotations_v2]   (reads pilot_tier1/sample.csv and pilot_tier1/<annotations dir>/, writes pilot_tier1/results/<version>/)"""
import os, re, sys, csv, json, gzip, glob, collections, unicodedata, statistics
csv.field_size_limit(10**9)
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = sys.argv[1]; ANN = sys.argv[2] if len(sys.argv) > 2 else "annotations_v2"; TAG = ANN.replace("annotations_", "")
P = os.path.join(REPO, "pilot_tier1"); RES = os.path.join(P, "results", TAG); os.makedirs(RES, exist_ok=True)
sample = {r["pilot_id"]: r for r in csv.DictReader(open(os.path.join(P, "sample.csv"), encoding="utf-8"))}
ann = {}
for f in glob.glob(os.path.join(P, ANN, "P*.json")):
    d = json.load(open(f)); ann[d["pilot_id"]] = d
old = {r["doc_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/master_table.csv"), encoding="utf-8-sig"))}
out = []  # markdown lines
def say(s=""): out.append(s)

# ---------- maps from the earlier codebook to the Tier 1 values ----------
FORM = {"statute_or_act": "statute", "regulation_or_decree": "regulation", "treaty_or_convention": "treaty", "court_decision": "court_decision", "bill_or_draft_law": "bill",
        "consultation_or_white_paper": "consultation", "national_strategy_or_action_plan": "strategy", "policy_guideline_or_code_of_practice": "guideline",
        "procurement_or_internal_policy": "guideline", "ethical_framework_or_principles": "ethical_framework", "intergovernmental_recommendation_or_resolution": "ethical_framework",
        "technical_standard": "standard", "government_report_or_review": "report", "parliamentary_material": "report", "industry_or_ngo_report": "report",
        "journal_article": "paper", "conference_paper": "paper", "preprint_or_working_paper": "paper", "book_or_chapter": "paper", "review_or_survey_article": "paper",
        "thesis_or_dissertation": "paper", "press_release_or_government_news": "news", "news_article": "news", "editorial_or_commentary": "news", "blog_or_opinion": "news",
        "web_page_informational": "web_page", "other": "other", "unusable": "other"}
FORCE = {"legally_binding": "binding", "voluntary_soft_law": "voluntary", "technical_standard_voluntary": "voluntary", "technical_standard_mandated": "binding", "not_applicable": "not_applicable"}
STATUS = {"published_current": "in_force", "in_force": "in_force", "superseded_or_repealed": "superseded_or_repealed", "draft_or_bill_under_consideration": "proposal_or_draft",
          "proposal_or_concept": "proposal_or_draft", "under_development": "proposal_or_draft", "consultation_open": "consultation", "adopted_not_yet_in_force": "adopted_not_in_force",
          "withdrawn_or_lapsed": "withdrawn", "not_applicable": "not_applicable", "unknown": "not_stated"}
ISSUER = {"national_government_executive": "government_executive", "legislature": "legislature", "regulator_or_agency": "regulator", "court_or_judiciary": "court",
          "subnational_government": "subnational_government", "intergovernmental_org": "international_body", "standards_body": "standards_body", "industry_company": "company",
          "industry_association": "industry_association", "academic_or_research": "academic", "ngo_or_civil_society": "ngo", "think_tank": "think_tank", "news_media": "news_media",
          "professional_body": "professional_body", "other": "other", "unknown": "unknown"}
LEVEL = {"international": "international", "supranational_regional": "regional", "national": "national", "subnational": "subnational", "not_applicable": "not_applicable"}
PAGE = {"substantive_document": "full_document", "partial_or_excerpt": "partial_or_excerpt", "landing_or_index_page": "landing_page", "error_or_blocked_page": "error_or_blocked", "non_text": "scanned_image"}
EMB = {"physical_embodied": "physical", "software_agent_called_robot": "software_only", "mixed": "mixed", "none": "none"}
REL = {"0": "irrelevant", "1": "passing", "2": "relevant", "3": "central"}
SCOPE = {"embodied_ai_specific_category": "physical_ai_specific", "embodied_ai_robotics_general": "physical_ai_specific", "general_ai_with_embodied_provisions": "general_ai_with_physical_provisions",
         "general_ai_only": "general_ai_only", "not_ai": "not_ai"}
SYS = {"industrial_manipulators": "industrial_arm", "collaborative_robots": "cobot", "mobile_industrial_logistics": "warehouse_robot", "delivery_robots": "delivery_robot",
       "professional_service_robots": "service_robot", "domestic_household_robots": "household_robot", "social_companion_robots": "companion_robot", "care_assistive_robots": "care_robot",
       "surgical_medical_robots": "surgical_robot", "rehabilitation_exoskeleton_prosthetic": "exoskeleton_or_prosthetic", "humanoid_general_purpose": "humanoid",
       "autonomous_road_vehicles": "road_vehicle", "drones_uas": "drone", "autonomous_maritime_or_rail": "maritime_or_rail", "agricultural_robots": "farm_robot",
       "space_or_extreme_environment": "space_or_extreme", "military_autonomous_weapons": "autonomous_weapon", "security_policing_robots": "police_robot"}
TOOL = {"risk_based_tiering": "risk_tiers", "prohibitions_bans": "ban", "licensing_registration": "licensing_or_registration", "conformity_assessment_certification": "certification",
        "technical_standards_reference": "standard_referenced", "liability_regime": "liability_rule", "insurance_requirement": "insurance", "human_oversight_requirement": "human_oversight",
        "transparency_disclosure_labelling": "disclosure_or_labelling", "data_governance_requirements": "data_rules", "testing_sandboxes": "testing_permit_or_sandbox",
        "incident_reporting": "incident_reporting", "audits_impact_assessment": "audit_or_impact_assessment", "oversight_body_creation": "new_oversight_body",
        "funding_or_incentives": "funding", "education_training_programs": "training", "international_cooperation": "international_cooperation", "self_regulation_codes": "self_regulation_code"}
PRIN = ["transparency", "justice_fairness", "non_maleficence", "responsibility_accountability", "privacy", "beneficence", "freedom_autonomy", "trust", "sustainability", "dignity",
        "solidarity", "human_oversight", "robustness_security", "inclusive_growth", "physical_safety", "human_robot_proximity", "liability_for_physical_damage", "autonomy_level_control",
        "conformity_assessment_certification", "dual_use_military"]
def kappa(pairs):
    pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
    n = len(pairs)
    if n == 0: return None, 0, None
    po = sum(a == b for a, b in pairs) / n
    ca = collections.Counter(a for a, _ in pairs); cb = collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else None, n, po
def split(s): return {x.strip() for x in (s or "").split(";") if x.strip() and x.strip() != "none"}
def jacc(a, b): return 1.0 if not a and not b else len(a & b) / len(a | b)
def fmt(k, n, po): return f"{po*100:.0f}% (n={n})" + (f", kappa {k:.2f}" if k is not None else "")

# ---------- 1. run summary ----------
costs = [d["usage"]["cost_usd"] for d in ann.values() if d["usage"].get("cost_usd")]
chars = [d["full_text_chars"] for d in ann.values()]
fails = [l for l in open(os.path.join(P, ANN, "_failures.jsonl"))] if os.path.exists(os.path.join(P, ANN, "_failures.jsonl")) else []
ms = [d["usage"].get("api_ms") or 0 for d in ann.values()]
say("## 1. The run")
say(f"- Sources annotated: {len(ann)} of {len(sample)}; failures: {len(fails)}.")
say(f"- Model {next(iter(ann.values()))['model']}, prompt hash {next(iter(ann.values()))['prompt_hash']}, excerpt policy `{next(iter(ann.values()))['policy']}`.")
say(f"- Cost: ${sum(costs):.2f} in all; ${statistics.mean(costs):.3f} per source on average (median ${statistics.median(costs):.3f}, highest ${max(costs):.3f}).")
say(f"- Time per source: median {statistics.median(ms)/1000:.0f} s of model time; text length median {int(statistics.median(chars)):,} characters (longest {max(chars):,}).")

# ---------- 2. quote check ----------
def nrm(s):
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"[‘’“”\"'`]", "", s)
    return re.sub(r"\s+", " ", s).strip()
qtot = qok = qfmt = qlost = qempty = 0; bad = []
def quotes(a):
    for k in ["is_governance_document", "legal_force", "status", "physical_ai"]:
        yield k, a[k]["quote"]
    for t in a["governance_tools"]: yield "tool:" + t["tool"], t["quote"]
    for p in a["principle_quotes"]: yield "principle:" + p["principle"], p["quote"]
for pid, d in sorted(ann.items()):
    inp = os.path.join(P, ANN, "_inputs", pid + ".txt.gz")
    text = nrm(gzip.open(inp, "rt", encoding="utf8").read()) if os.path.exists(inp) else ""
    textw = re.sub(r"\W", "", text)
    for k, q in quotes(d["annotation"]):
        if not q.strip(): qempty += 1; continue
        qtot += 1; qq = nrm(q.strip(" .…"))
        parts = [p.strip() for p in re.split(r"\.\.\.|…|\[\.\.\.\]", qq) if len(p.strip()) > 3]
        if parts and all(p in text for p in parts): qok += 1
        elif parts and all(re.sub(r"\W", "", p) in textw for p in parts): qfmt += 1   # same words; only punctuation, hyphenation or list marks differ
        elif "\ufffd" in text and parts and all(re.search("".join(f"(?:{re.escape(ch)}|\ufffd[\ufffd ]?)" for ch in re.sub(r"\s", "", p)), re.sub(r"\s", "", text)) for p in parts): qlost += 1   # text had characters lost in an encoding repair; the model restored them
        else: bad.append((pid, k, q[:160]))
say("\n## 2. Are the quotes real?")
say(f"- {qtot} non-empty quotes. {qok} ({qok/qtot*100:.0f}%) are found word for word in the text the model read (ignoring case, spacing, quote marks and '...' gaps).")
say(f"- {qfmt} more have the same words but differ in punctuation, hyphenation across a line break or list marks (the PDF-to-text conversion), so they are faithful too.")
if qlost: say(f"- {qlost} more match the text except where the saved text had lost characters in an encoding fault (one repaired Chinese page), which the model filled in.")
say(f"- {len(bad)} ({len(bad)/qtot*100:.0f}%) were edited by the model: words added, dropped or changed. {qempty} quote slots were left empty.")
if bad:
    say("- The edited quotes:")
    for pid, k, q in bad: say(f"  - {pid} `{k}`: \"{q}\"")
json.dump(bad, open(os.path.join(RES, "quotes_not_found.json"), "w"), ensure_ascii=False, indent=1)

# ---------- 3. agreement with this repository's earlier labels (group A) ----------
A = [(pid, ann[pid]["annotation"], old[sample[pid]["repo_doc_id"]]) for pid in sorted(ann) if sample[pid]["repo_doc_id"] in old]
say(f"\n## 3. Agreement with this repository's earlier labels (group A, {len(A)} sources)")
say("The earlier labels came from the same model family with the earlier codebook, on the text collected for the earlier corpus (often a different capture of the same page). Values were mapped to the Tier 1 lists. Agreement here measures stability across codebooks and captures, not correctness.\n")
say("| Field | Agreement |"); say("|---|---|")
rows3 = []
def row(name, pairs):
    k, n, po = kappa(pairs); rows3.append((name, n, po, k)); say(f"| {name} | {fmt(k, n, po) if n else 'n/a'} |")
row("page quality", [(a["page_quality"], PAGE.get(o["page_quality"])) for _, a, o in A])
row("document form", [(a["document_form"], FORM.get(o["doc_type"])) for _, a, o in A])
row("is governance document", [(a["is_governance_document"]["value"], o["is_governance_document"] == "True") for _, a, o in A])
row("legal force", [(a["legal_force"]["value"], "draft_or_consultation" if o["doc_class"] == "governance_proposal_or_draft" else FORCE.get(o["binding_nature"])) for _, a, o in A])
row("status", [(a["status"]["value"], STATUS.get(o["instrument_status"])) for _, a, o in A])
row("issuer type", [(a["issuer_type"], ISSUER.get(o["issuer_type"])) for _, a, o in A])
row("jurisdiction (first code)", [((a["jurisdictions"] or ["XX"])[0], o["jurisdiction_country"] or "XX") for _, a, o in A])
row("jurisdiction level", [(a["jurisdiction_level"], LEVEL.get(o["jurisdiction_scope"])) for _, a, o in A])
row("year issued", [(a["date_issued"][:4] or "none", (o["year_final"] or "none")[:4]) for _, a, o in A])
row("embodiment", [(a["embodiment"], EMB.get(o["embodiment_status"])) for _, a, o in A])
row("physical AI relevance (4 levels)", [(a["physical_ai_relevance"], REL.get(o["relevance_to_embodied_ai_governance"])) for _, a, o in A])
row("physical AI relevance (relevant or central, yes/no)", [(a["physical_ai_relevance"] in ("relevant", "central"), o["relevance_to_embodied_ai_governance"] in ("2", "3")) for _, a, o in A])
row("AI scope", [(a["ai_scope"], SCOPE.get(o["ai_scope"])) for _, a, o in A])
row("any physical AI system type (yes/no)", [(bool(a["physical_ai"]["system_types"]), bool(split(o["embodied_categories"]))) for _, a, o in A])
row("main physical AI type", [(a["physical_ai"]["main_type"], SYS.get(o["primary_embodied_category"], "none" if o["primary_embodied_category"] in ("none", "") else "other")) for _, a, o in A])
pk = []
for p in PRIN:
    pairs = [(a["principles"][p], int(float(o["pr_" + p]))) for _, a, o in A if o.get("pr_" + p, "") != ""]
    pk.append((p, kappa(pairs), kappa([(x > 0, y > 0) for x, y in pairs])))
allp = [(a["principles"][p], int(float(o["pr_" + p]))) for _, a, o in A for p in PRIN if o.get("pr_" + p, "") != ""]
k, n, po = kappa(allp); rows3.append(("principles 0/1/2 (pooled)", n, po, k)); say(f"| principles 0/1/2, all 20 pooled | {fmt(k, n, po)} |")
k, n, po = kappa([(x > 0, y > 0) for x, y in allp]); rows3.append(("principles present (pooled)", n, po, k)); say(f"| principles present or absent, pooled | {fmt(k, n, po)} |")
gt = [jacc({t["tool"] for t in a["governance_tools"]}, {TOOL[x] for x in split(o["governance_mechanisms"]) if x in TOOL}) for _, a, o in A if a["is_governance_document"]["value"] and o["is_governance_document"] == "True"]
st = [jacc(set(a["physical_ai"]["system_types"]), {SYS.get(x, "other") for x in split(o["embodied_categories"])}) for _, a, o in A]
say(f"| governance tools (mean overlap of the two sets, governance documents) | {statistics.mean(gt)*100:.0f}% (n={len(gt)}) |" if gt else "| governance tools | n/a |")
say(f"| physical AI system types (mean overlap of the two sets) | {statistics.mean(st)*100:.0f}% (n={len(st)}) |")
say("\nPer principle (0/1/2 exact agreement; present-or-absent kappa):\n")
say("| Principle | Exact | Present/absent kappa |"); say("|---|---|---|")
for p, (k3, n3, po3), (k2, n2, po2) in pk:
    say(f"| {p} | {po3*100:.0f}% | {'' if k2 is None else f'{k2:.2f}'} |")
dis = []
for pid, a, o in A:
    for name, x, y in [("legal force", a["legal_force"]["value"], "draft_or_consultation" if o["doc_class"] == "governance_proposal_or_draft" else FORCE.get(o["binding_nature"])),
                       ("document form", a["document_form"], FORM.get(o["doc_type"])), ("is governance", a["is_governance_document"]["value"], o["is_governance_document"] == "True"),
                       ("AI scope", a["ai_scope"], SCOPE.get(o["ai_scope"]))]:
        if x != y: dis.append((pid, name, x, y, sample[pid]["title"][:70]))
with open(os.path.join(RES, "disagreements_with_earlier_labels.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["pilot_id", "field", "tier1", "earlier", "title"]); w.writerows(dis)

# ---------- 4. comparison with the team's labels (groups A and B) ----------
AB = [(pid, ann[pid]["annotation"], sample[pid]) for pid in sorted(ann) if sample[pid]["dataset_id"]]
TB = {"Binding": "binding", "Not binding": "voluntary", "Draft or consultation": "draft_or_consultation", "Unclear": "unclear"}
TF = {"Law or decree": {"statute", "regulation", "treaty", "court_decision"}, "Regulation or circular": {"regulation"}, "Strategy or policy": {"strategy"},
      "Guideline or framework": {"guideline", "ethical_framework"}, "Standard": {"standard"}, "Report or study": {"report", "paper"}, "News or announcement": {"news"}, "Webpage other": {"web_page", "other"}}
say(f"\n## 4. Comparison with the CEI team's word-list and rubric labels (groups A and B, {len(AB)} sources)")
say("The team's labels were made by rules (document type from keywords, binding from document type, Physical AI from the main-focus tag), so differences show where a reading model changes the picture.\n")
pa = [(s["team_physical_ai"] == "Yes", a["physical_ai_relevance"] in ("central", "relevant")) for _, a, s in AB]
k, n, po = kappa(pa); say(f"- Physical AI (team yes/no vs Tier 1 relevant or central): {fmt(k, n, po)}. Team Yes / Tier 1 not relevant: {sum(x and not y for x, y in pa)}; team No / Tier 1 relevant: {sum(y and not x for x, y in pa)}.")
fb = [(a["document_form"] in TF.get(s["team_doc_type"], set())) for _, a, s in AB]
say(f"- Document type: the Tier 1 form falls in the team's category for {sum(fb)} of {len(fb)} sources.")
bt = collections.Counter((s["team_binding"], a["legal_force"]["value"]) for _, a, s in AB)
say("- Binding (team) against legal force (Tier 1):\n")
lf = ["binding", "voluntary", "draft_or_consultation", "not_applicable"]
say("| Team \\ Tier 1 | " + " | ".join(lf) + " |"); say("|---|" + "---|" * len(lf))
for tb in ["Binding", "Not binding", "Draft or consultation", "Unclear"]:
    say(f"| {tb} | " + " | ".join(str(bt[(tb, x)]) for x in lf) + " |")
pq = collections.Counter(a["page_quality"] for _, a, _ in AB)
say(f"\n- Page quality of the sources that passed the rubric: {dict(pq)}.")
ng = [(pid, s["title"][:60]) for pid, a, s in AB if not a["is_governance_document"]["value"] and a["physical_ai_relevance"] == "irrelevant" and a["ai_scope"] == "not_ai"]
say(f"- Passed the rubric but read by Tier 1 as neither AI nor physical AI nor a governance document: {len(ng)}" + (": " + "; ".join(f"{p} {t}" for p, t in ng) if ng else "") + ".")

# ---------- 5. group C ----------
C = [(pid, ann[pid]["annotation"], sample[pid]) for pid in sorted(ann) if sample[pid]["group"].startswith("C")]
say(f"\n## 5. The rubric-rejected drone, vehicle and robot sources (group C, {len(C)})\n")
say("| Source | Form | Governance doc | Legal force | Physical AI types | AI scope | Relevance |"); say("|---|---|---|---|---|---|---|")
for pid, a, s in C:
    say(f"| {pid} {s['title'][:55]} | {a['document_form']} | {a['is_governance_document']['value']} | {a['legal_force']['value']} | {', '.join(a['physical_ai']['system_types']) or '-'} | {a['ai_scope']} | {a['physical_ai_relevance']} |")

# ---------- 6. how the fields were used ----------
say("\n## 6. How each field was used across the 50\n")
say("| Field | Values used (count) |"); say("|---|---|")
def cnt(f):
    c = collections.Counter()
    for d in ann.values():
        v = f(d["annotation"])
        for x in (v if isinstance(v, (list, set)) else [v]): c[str(x)] += 1
    return ", ".join(f"{k} {v}" for k, v in c.most_common(10))
for name, f in [("page_quality", lambda a: a["page_quality"]), ("issuer_type", lambda a: a["issuer_type"]), ("ai_body_or_sector_regulator", lambda a: a["ai_body_or_sector_regulator"]),
                ("jurisdiction_level", lambda a: a["jurisdiction_level"]), ("document_form", lambda a: a["document_form"]), ("is_governance_document", lambda a: a["is_governance_document"]["value"]),
                ("legal_force", lambda a: a["legal_force"]["value"]), ("status", lambda a: a["status"]["value"]), ("date_precision", lambda a: a["date_precision"]),
                ("embodiment", lambda a: a["embodiment"]), ("physical_ai_relevance", lambda a: a["physical_ai_relevance"]), ("ai_scope", lambda a: a["ai_scope"]),
                ("physical_ai.main_type", lambda a: a["physical_ai"]["main_type"]), ("wider_ai_categories", lambda a: a["wider_ai_categories"]), ("approach", lambda a: a["approach"]),
                ("governance_tools", lambda a: [t["tool"] for t in a["governance_tools"]]), ("sectors", lambda a: a["sectors"]), ("governance_topics", lambda a: a["governance_topics"]),
                ("stated_aims", lambda a: a["stated_aims"]), ("faith_or_religious_perspective", lambda a: a["faith_or_religious_perspective"]),
                ("confidence (key fields)", lambda a: [a[k]["confidence"] for k in ["is_governance_document", "legal_force", "status", "physical_ai"]])]:
    say(f"| {name} | {cnt(f)} |")
pr2 = collections.Counter(p for d in ann.values() for p in PRIN if d["annotation"]["principles"][p] == 2)
pr1 = collections.Counter(p for d in ann.values() for p in PRIN if d["annotation"]["principles"][p] >= 1)
say(f"| principles coded 1 or 2 (sources) | " + ", ".join(f"{p} {pr1[p]}" for p in PRIN) + " |")
say(f"| principles coded 2 (sources) | " + ", ".join(f"{p} {pr2[p]}" for p in PRIN if pr2[p]) + " |")

# ---------- 7. cost of the full run ----------
dataset_chars = []
for p in glob.glob(os.path.join(D, "core/data/robotics-humanoids/06_results/_rubric_passed/**/text/*.txt"), recursive=True) + glob.glob(os.path.join(D, "michelle/data/**/runs/**/text/M*.txt"), recursive=True):
    dataset_chars.append(os.path.getsize(p))
xs = [d["full_text_chars"] for d in ann.values() if d["usage"].get("cost_usd")]; ys = [d["usage"]["cost_usd"] for d in ann.values() if d["usage"].get("cost_usd")]
mx, my = statistics.mean(xs), statistics.mean(ys)
b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs); a0 = my - b * mx
cap = 110000
per = [a0 + b * min(c, cap) for c in dataset_chars]
est = statistics.mean(per)
say("\n## 7. What the full run would cost")
say(f"- From the pilot, cost per source is about ${a0:.3f} plus ${b*10000:.3f} per 10,000 characters of text (linear fit on the 50; excerpts are capped at about 110,000 characters).")
say(f"- Applied to the {len(dataset_chars):,} saved texts in the team's archives (median {statistics.median(dataset_chars):,} bytes), that is about ${est:.3f} per source: about **${est*5097:,.0f} for the 5,097 sources**, and about ${est*(5097+620):,.0f} with the 620 rejected drone, vehicle and robot sources.")
say(f"- At 8 sources in parallel the pilot ran at about {len(ann)/ (sum(ms)/1000/8) * 3600:,.0f} sources an hour of model time, so the full run is roughly {5717/ (len(ann)/ (sum(ms)/1000/8) * 3600):.0f} hours.")
open(os.path.join(RES, "results.md"), "w").write("\n".join(out) + "\n")
# flat table of the annotations for reading
flat = []
for pid in sorted(ann):
    a = ann[pid]["annotation"]; s = sample[pid]
    flat.append({"pilot_id": pid, "group": s["group"], "dataset_id": s["dataset_id"], "region": s["region"], "title_en": a["title_en"], "url": s["url"], "page_quality": a["page_quality"],
                 "language": a["language"], "issuer": "; ".join(i["name"] for i in a["issuers"]), "issuer_type": a["issuer_type"], "jurisdictions": ";".join(a["jurisdictions"]),
                 "jurisdiction_level": a["jurisdiction_level"], "document_form": a["document_form"], "is_governance_document": a["is_governance_document"]["value"],
                 "legal_force": a["legal_force"]["value"], "status": a["status"]["value"], "date_issued": a["date_issued"], "physical_ai_types": ";".join(a["physical_ai"]["system_types"]),
                 "physical_ai_main": a["physical_ai"]["main_type"], "embodiment": a["embodiment"], "physical_ai_relevance": a["physical_ai_relevance"], "ai_scope": a["ai_scope"],
                 "wider_ai_categories": ";".join(a["wider_ai_categories"]), "approach": a["approach"], "governance_tools": ";".join(t["tool"] for t in a["governance_tools"]),
                 "sectors": ";".join(a["sectors"]), "principles_2": ";".join(p for p in PRIN if a["principles"][p] == 2), "principles_1": ";".join(p for p in PRIN if a["principles"][p] == 1),
                 "governance_topics": ";".join(a["governance_topics"]), "stated_aims": ";".join(a["stated_aims"]), "instruments_cited": "; ".join(a["instruments_cited"]),
                 "summary_en": a["summary_en"], "team_physical_ai": s["team_physical_ai"], "team_doc_type": s["team_doc_type"], "team_binding": s["team_binding"],
                 "cost_usd": ann[pid]["usage"].get("cost_usd")})
with open(os.path.join(RES, "annotations_flat.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, list(flat[0])); w.writeheader(); w.writerows(flat)
print("\n".join(out))
