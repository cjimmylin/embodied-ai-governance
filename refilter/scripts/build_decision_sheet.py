"""Build one decision workbook: every row of the team's all-collected sheet, with
the re-fetch, Jev and recovery findings and a recommended decision in the first
columns, then the team's own columns, then the team's annotations (for sources in
its dataset).

Usage: python3 -I build_decision_sheet.py <All_Collected.xlsx> <AI_Governance_Sources.xlsx>
                                          <jev_link_results_with_recovery.xlsx> <out.xlsx>
                                          [<classify.jsonl> [<physical.jsonl>]] [--decider]
--decider: the verdicts come from Jev 1.14 as a decision model (jev_decide.py), not from
Jev Router (jev_check.py, jev_classify.py); only the Read me's wording changes.
--jev114 <classify.jsonl> <physical.jsonl>: Jev 1.14's own answers (jev_decide.py) on the
same sources, as four more columns beside the router's; the router's columns are then
labelled "Router:" instead of "Jev:".
The optional classify.jsonl (from jev_classify.py) adds the governance-document and
about-AI columns.
The output lists the team's sources: keep it out of the public repository.
"""
import hashlib, json, re, sys
from collections import Counter

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

def norm(u):
    return re.sub(r"^https?://(www\.)?", "", str(u).strip().lower()).rstrip("/")

def key(u):
    return hashlib.sha1(norm(u).encode()).hexdigest()[:16]

DEAD = ("did not open: page not found", "did not open: domain gone")
NO_DOC_KINDS = ("landing_or_menu", "listing_or_search", "listing_or_menu", "other")

def decide(r):
    """Return (decision, why, next step, text used, link verdict, full-text verdict)."""
    fetched_ok = r["Fetch result"] == "opened: readable text" and r["Jev page kind"] != "error_or_blocked"
    saved = isinstance(r["Saved text, Jev: link matches"], str) and r["Saved text, Jev: link matches"] != ""
    if fetched_ok or not saved:
        src = "Re-fetched 5 Dec" if r["Fetch result"] == "opened: readable text" else "None"
        lm, ft, kind = r["Jev: link matches"], r["Jev: full text"], r["Jev page kind"]
    else:
        src = "Team's saved copy"
        lm, ft, kind = r["Saved text, Jev: link matches"], r["Saved text, Jev: full text"], ""
    lm = lm if isinstance(lm, str) else ""
    ft = ft if isinstance(ft, str) else ""
    kind = kind if isinstance(kind, str) else ""
    repo = isinstance(r.get("Text in this repository's corpus (doc_id)"), str) and \
        r.get("Text in this repository's corpus (doc_id)") != ""
    words = r["Team's saved text: words"] if src == "Team's saved copy" else r["Words of text"]

    if lm == "yes" and ft == "full":
        why = ("Full text at the link" if src.startswith("Re-fetched") else
               "Link fails now, but the team's saved copy holds the full text")
        return "Keep", why, "", src, lm, ft
    if lm == "yes":
        if src == "Team's saved copy" and ft in ("partial", "abstract_only") and words and words >= 2500:
            return ("Check", "Right document; the team's saved copy was cut at 20,000 characters",
                    "Get the full text from the source or another copy", src, lm, ft)
        if ft == "none" and kind in NO_DOC_KINDS:
            return ("Drop", "The listed page itself, but it is a hub, menu, listing or profile page with no document",
                    "", src, lm, ft)
        what = {"partial": "only part of the text", "abstract_only": "only an abstract or summary",
                "none": "no document text"}.get(ft, "an unclear amount of text")
        return ("Check", f"Right document, but the page holds {what}",
                "Find the full text (PDF link on the page, publisher or official copy)", src, lm, ft)
    if lm == "partial":
        return ("Check", "The document's own page, but only a landing page or summary",
                "Follow the page's link to the full document", src, lm, ft)
    if lm == "unsure":
        return "Check", "Jev could not tell from the excerpt", "Open the link and look", src, lm, ft
    if lm == "no" and kind == "error_or_blocked":
        return ("Check", "Site showed a bot check, block or error page",
                "Try a browser fetch, Wayback or an open-access copy"
                + ("; text also held in the repository corpus" if repo else ""), src, lm, ft)
    if lm == "no":
        return ("Drop", "The link leads to a different page" + (f" ({kind.replace('_', ' ')})" if kind else ""),
                "", src, lm, ft)
    # nothing was read
    fr = str(r["Fetch result"])
    if repo:
        return ("Check", "Link fails now; text held in this repository's corpus",
                "Check the repository's copy", "Repository corpus (not read by Jev)", "", "")
    if fr in DEAD:
        return ("Drop", "Dead link (" + fr.split(": ")[1] + "), no saved copy",
                "Optional: look for a Wayback copy", "None", "", "")
    if fr == "opened: no readable text":
        return ("Check", "Opened, but no readable text (scanned PDF or a page that needs JavaScript)",
                "Try OCR or a browser fetch", "None", "", "")
    reason = {"did not open: no answer (timeout or connection error)": "timed out or could not connect",
              "did not open: site refuses automated readers": "the site refuses automated readers",
              "did not open: site error": "site error"}.get(fr, fr.replace("did not open: ", ""))
    return ("Check", "Did not open now: " + reason + "; no saved copy",
            "Try a browser fetch, Wayback or an open-access copy", "None", "", "")

def main():
    decider = "--decider" in sys.argv
    if decider:
        sys.argv.remove("--decider")
    j114 = None
    if "--jev114" in sys.argv:
        i = sys.argv.index("--jev114")
        j114 = sys.argv[i + 1:i + 3]
        del sys.argv[i:i + 3]
    allx, srcx, resx, out = sys.argv[1:5]
    cls_path = sys.argv[5] if len(sys.argv) > 5 else None
    phys_path = sys.argv[6] if len(sys.argv) > 6 else None
    A = pd.read_excel(allx, "All collected")
    A.insert(0, "Row in team's sheet", range(2, len(A) + 2))
    A["key"] = A.Link.map(key)
    R = pd.read_excel(resx)
    R["key"] = R.Link.map(key)
    R = R.drop_duplicates("key").set_index("key")

    dec = R.apply(decide, axis=1, result_type="expand")
    dec.columns = ["Recommended decision", "Why", "Next step", "Text the verdict is based on",
                   "Jev: link matches", "Jev: full text"]
    keep_cols = {
        "Jev page kind": "Jev: page kind (re-fetch)",
        "Jev: why (link)": "Jev: why, link (re-fetch)",
        "Jev: why (full text)": "Jev: why, full text (re-fetch)",
        "Saved text, Jev: why": "Jev: why (team's saved copy)",
        "Listing title OK": "Listing title looks right",
        "Page language": "Page language",
        "Fetch result": "Fetch result (5 Dec)", "HTTP status": "HTTP status", "Final address": "Final address",
        "Format": "Format", "Words of text": "Words of text (re-fetch)", "Page title": "Page title (re-fetch)",
        "Team's saved text: where": "Team's saved copy: where", "Team's saved text: retrieved via":
        "Team's saved copy: retrieved via", "Team's saved text: words": "Team's saved copy: words",
        "Text in this repository's corpus (doc_id)": "In this repository's corpus (doc_id)",
        "Jev model used": "Jev model (re-fetch)", "Saved text, Jev model": "Jev model (saved copy)",
        "Prompt version": "Jev prompt version",
    }
    E = pd.concat([dec, R[list(keep_cols)].rename(columns=keep_cols)], axis=1)
    E.insert(4, "Passes filter 1: accurate link", E["Jev: link matches"].eq("yes"))
    E.insert(5, "Passes filter 2: full text", E["Jev: link matches"].eq("yes") & E["Jev: full text"].eq("full"))
    cls_cols = []
    if cls_path:
        K = {}
        with open(cls_path) as f:
            for l in f:
                x = json.loads(l)
                if "answer" in x:
                    K[x["key"]] = x
        get = lambda f: E.index.map(lambda k: (K.get(k) or {}).get("answer", {}).get(f, ""))
        cls = {"Jev: governance document": get("governance_document"),
               "Jev: kind of document": get("governance_kind"),
               "Jev: about AI": get("about_ai"),
               "Jev: about robots, drones or automated vehicles": get("autonomous_systems"),
               "Jev: why (governance)": get("governance_reason"),
               "Jev: why (AI)": get("ai_reason"),
               "Jev: confidence (these four)": get("confidence"),
               "Basis for these four": E.index.map(lambda k: (K.get(k) or {}).get("basis", "")),
               "Jev model (these four)": E.index.map(lambda k: (K.get(k) or {}).get("model", ""))}
        passing = E["Passes filter 2: full text"].values
        for i, (c, v) in enumerate(cls.items()):  # only for sources that pass both filters
            E.insert(6 + i, c, [x if ok else "" for x, ok in zip(v, passing)])
        cls_cols = list(cls)
    if phys_path:
        P = {}
        with open(phys_path) as f:
            for l in f:
                try:
                    x = json.loads(l)
                except json.JSONDecodeError:
                    continue
                if "answer" in x:
                    P[x["key"]] = x
        pget = lambda f: E.index.map(lambda k: (P.get(k) or {}).get("answer", {}).get(f, ""))
        rel = list(pget("physical_ai_relevance"))
        phys = {"Jev: physical AI": ["yes" if v in ("central", "relevant") else "no" if v else "" for v in rel],
                "Jev: physical AI relevance": rel,
                "Jev: main physical AI type": pget("main_type"),
                "Jev: embodiment": pget("embodiment"),
                "Jev: why (physical AI)": pget("physical_ai_reason"),
                "Jev: confidence (physical AI)": pget("confidence"),
                "Jev model (physical AI)": E.index.map(lambda k: (P.get(k) or {}).get("model", ""))}
        passing = E["Passes filter 2: full text"].values
        at = 6 + len(cls_cols)
        for i, (c, v) in enumerate(phys.items()):
            E.insert(at + i, c, [x if ok else "" for x, ok in zip(v, passing)])
        cls_cols += list(phys)
    Z = None
    if j114:
        J = [{}, {}]
        for d, path in zip(J, j114):
            with open(path) as f:
                for l in f:
                    try:
                        x = json.loads(l)
                    except json.JSONDecodeError:
                        continue
                    if "answer" in x:
                        d[x["key"]] = x
        ja = lambda d, f: [((d.get(k) or {}).get("answer") or {}).get(f, "") for k in E.index]
        top = lambda d, q: [max((((d.get(k) or {}).get("probabilities") or {}).get(q) or {"": None}).items(),
                                key=lambda kv: kv[1] or 0) for k in E.index]
        rel = ja(J[1], "physical_ai_relevance")
        sure = []
        for g, a, p in zip(top(J[0], "governance_document"), top(J[0], "about_ai"),
                           top(J[1], "physical_ai_relevance")):
            parts = [f"{n} {v} {pr:.2f}" for n, (v, pr) in
                     (("governance", g), ("AI", a), ("physical AI", p)) if pr is not None]
            sure.append("; ".join(parts))
        new = {"Jev 1.14: governance document": ja(J[0], "governance_document"),
               "Jev 1.14: about AI": ja(J[0], "about_ai"),
               "Jev 1.14: physical AI": ["yes" if v in ("central", "relevant") else "no" if v else "" for v in rel],
               "Jev 1.14: how sure": sure}
        passing = E["Passes filter 2: full text"].values
        for i, (c, v) in enumerate(new.items()):
            E.insert(6 + i, c, [x if ok else "" for x, ok in zip(v, passing)])
        cls_cols = list(new) + cls_cols
    n_rows = A.groupby("key").size()
    E["Rows with this link"] = n_rows

    T = A.join(E, on="key")
    T["First row for this link"] = ~A.duplicated("key")
    S = pd.read_excel(srcx, "Sources")
    S = S.drop(columns=[c for c in ["Region", "Country or body", "Title", "Link", "Found by"] if c in S])
    S = S.rename(columns={c: f"Team: {c}" for c in S.columns if c != "ID"})
    T = T.merge(S, how="left", left_on="Dataset ID", right_on="ID").drop(columns=["ID", "key"])
    T.insert(0, "Your decision", "")
    T.insert(1, "Your notes", "")

    lead = ["Your decision", "Your notes", "Recommended decision", "Why", "Next step",
            "Passes filter 1: accurate link", "Passes filter 2: full text"] + cls_cols + [
            "Text the verdict is based on",
            "Jev: link matches", "Jev: full text"] + list(keep_cols.values()) + \
           ["Rows with this link", "First row for this link"]
    team = ["Row in team's sheet"] + [c for c in A.columns if c not in ("key", "Row in team's sheet")]
    annot = [c for c in T.columns if c.startswith("Team: ")]
    T = T[lead + team + annot]

    # counts
    C = pd.crosstab(T["Stage"], T["Recommended decision"], margins=True, margins_name="All")
    CL = pd.crosstab(T.loc[T["First row for this link"], "Stage"],
                     T.loc[T["First row for this link"], "Recommended decision"], margins=True, margins_name="All")
    W = T.groupby(["Recommended decision", "Why"]).size().rename("Rows").reset_index()
    G = H = None
    if "Jev: physical AI" in cls_cols:
        F2 = T[T["First row for this link"] & T["Passes filter 2: full text"]]
        H = pd.crosstab([F2["Jev: governance document"], F2["Jev: about AI"]], F2["Jev: physical AI relevance"],
                        margins=True, margins_name="All")
    if "Jev: governance document" in cls_cols:
        F = T[T["First row for this link"] & T["Passes filter 2: full text"]]
        G = pd.crosstab([F["Jev: governance document"], F["Jev: about robots, drones or automated vehicles"]],
                        F["Jev: about AI"], margins=True, margins_name="All")

    if j114 and "Jev: physical AI" in cls_cols:
        F3 = T[T["First row for this link"] & T["Passes filter 2: full text"]]
        zr = []
        for name, rc, jc, yes in [("Governance document = yes", "Jev: governance document",
                                   "Jev 1.14: governance document", ("yes",)),
                                  ("About AI = yes", "Jev: about AI", "Jev 1.14: about AI", ("yes",)),
                                  ("About AI = yes or partly", "Jev: about AI", "Jev 1.14: about AI", ("yes", "partly")),
                                  ("Physical AI = yes", "Jev: physical AI", "Jev 1.14: physical AI", ("yes",))]:
            a, b = F3[rc].isin(yes), F3[jc].isin(yes)
            zr.append({"Question": name, "Router": int(a.sum()), "Jev 1.14": int(b.sum()),
                       "Both": int((a & b).sum()), "Router only": int((a & ~b).sum()),
                       "Jev 1.14 only": int((~a & b).sum()), "Agreement": f"{(a == b).mean():.1%}"})
        Z = pd.DataFrame(zr).set_index("Question")

    readme = [
        ["Decision sheet: every collected source, with the link and full-text checks", ""],
        ["", ""],
        ["What this is", "All 26,402 rows of the team's 'All collected' sheet (21 Nov 2026), one row per source per "
         "region, in the team's order. The first columns (blue) hold the new findings and a recommended decision; "
         "the grey columns are the team's own; the green columns are the team's annotations, filled for the "
         "5,097 sources in its dataset."],
        ["How the findings were made", "Every distinct link (24,032) was fetched again on 5 Dec 2026. For each "
         "that opened with readable text, Jev Router on OpenRouter read the listing and an excerpt of the page and "
         "judged (1) whether the page is the listed document and (2) whether it holds the full text. For links "
         "that failed, the team's own saved copy (from its 21 Nov raw-data archives) was judged the same way."],
        ["Recommended decision", "Keep: the link is the listed document and the full text is there (or in the "
         "team's saved copy). Check: the right document may be reachable, but needs a person or another fetch "
         "(see 'Next step'). Drop: the link leads to a different page, a hub page with no document, or is dead "
         "with no saved copy. The decision is about the link and text only; it says nothing about relevance."],
        ["Governance document and about AI", "Four further Jev columns: is the source a governance document "
         "(it itself governs or prescribes: a law, regulation, bill, strategy, guideline, principles, standard, court "
         "decision; not a paper, report or news story about one), what kind, is AI a topic (yes = a main topic, "
         "partly = discussed substantively, no = absent or in passing), and is it substantively about robots, drones "
         "or automated vehicles (whether or not it calls them AI; the team's rubric rejected many such rules as not "
         "about AI). They are filled only for sources that pass both filters (accurate link and full text); "
         "'Basis for these four' says whether Jev read the page text or the team's saved copy."],
        ["Physical AI", "Jev's reading of how much the source is about physical AI: robots, autonomous or "
         "automated vehicles, drones and unmanned aircraft, autonomous vessels and weapons, exoskeletons and other "
         "machines that sense and act in the physical world (software 'robots' such as chatbots or trading bots do "
         "not count). Relevance as in the Tier 1 codebook: central (the main subject), relevant (a section, several "
         "provisions or a full paragraph), passing (an example or a list item), irrelevant. 'Jev: physical AI' is "
         "yes for central or relevant. Jev saw the start, middle and end of the text plus the passages around "
         "every robot, drone or vehicle word found anywhere in it. Filled only for sources that pass both filters."],
        *([["Router and Jev 1.14", "Columns starting 'Router:' are Jev Router's answers, as before (the "
           "router picked a model per source: OpenAI GPT-6 Luna for most governance and AI answers, Luna or "
           "DeepSeek for most physical AI answers). The four 'Jev 1.14:' columns are Jev itself, TypeSafe's "
           "decision model, answering the same three questions on the same text (the page, or the team's saved "
           "copy, given whole rather than as an excerpt): governance document, about AI, physical AI (yes = "
           "central or relevant). 'Jev 1.14: how sure' gives its top answer and probability for each. Jev writes "
           "no reasons. Filled only for sources that pass both filters. The Counts sheet compares the two."]]
          if j114 else []),
        ["Your decision", "Blank, with a Keep / Check / Drop list, for the team's own call."],
        ["Repeated links", "A link listed in several regions appears on several rows with the same findings. "
         "'First row for this link' is TRUE once per link; filter on it to count distinct sources."],
        *([] if decider else [["Jev Router", "A router that picks a model for each request; the model behind each verdict is recorded. "
         "Treat the verdicts as a filter, and have a person check a sample before reporting them as a measure."]]),
        *([["Jev 1.14", "A decision model (TypeSafe's Jev, through OpenRouter's Decisions API): it answers each "
           "question with a choice and a probability for every option, and writes no reasons. The 'why' columns "
           "show its top probabilities; a top probability below 0.6 is a weak call worth a look. Treat the "
           "verdicts as a filter, and have a person check a sample before reporting them as a measure."]]
          if decider else []),
        ["Sheets", "Decisions (the full table); Counts (by the team's stage, rows and distinct links); "
         "Reasons (rows by recommended decision and reason); Columns explained."],
    ]
    if decider:
        for row in readme:
            if row[0] == "How the findings were made":
                row[1] = ("Every distinct link (24,032) was fetched again on 5 Dec 2026. For each that opened with "
                          "readable text, Jev 1.14 (TypeSafe's decision model, through OpenRouter's Decisions API) "
                          "read the listing and the whole text (cut in the middle only beyond 150,000 characters) "
                          "and answered typed questions: (1) is the page the listed document and (2) does it hold "
                          "the full text. For links that failed, the team's own saved copy (from its 21 Nov "
                          "raw-data archives) was judged the same way.")
            if row[0] == "Physical AI" and not j114:  # with --jev114 this row describes the router, which saw the excerpt
                row[1] = row[1].replace("Jev saw the start, middle and end of the text",
                                        "Jev saw the whole text (cut in the middle only beyond 150,000 characters)")
    colexp = {
        "Your decision": "Your call: Keep, Check or Drop (drop-down).",
        "Your notes": "Free text.",
        "Recommended decision": "Keep, Check or Drop, from the findings (see Read me).",
        "Why": "The finding behind the recommendation.",
        "Next step": "For Check (and some Drop) rows: what would settle it.",
        "Passes filter 1: accurate link": "Jev: the page (or saved copy) is the listed document.",
        "Passes filter 2: full text": "Passes filter 1, and Jev: the text is the whole document.",
        "Text the verdict is based on": "Re-fetched 5 Dec, the team's saved copy (when the link fails now), the "
                                        "repository corpus (not read by Jev), or none.",
        "Jev: link matches": "yes / partial (the document's own page, but only part or a summary) / no / unsure.",
        "Jev: full text": "full / partial / abstract_only / none.",
        "Jev: page kind (re-fetch)": "document / landing_or_menu / listing_or_search / error_or_blocked / other.",
        "Listing title looks right": "FALSE when the team's listed title is a crawler leftover (a block notice, a "
                                     "file name, 'Microsoft Word - ...').",
        "Fetch result (5 Dec)": "What the link returned on 5 Dec 2026.",
        "Team's saved copy: retrieved via": "How the team's crawler got its copy (direct, Wayback, browser, "
                                            "Firecrawl scrape...), where recorded.",
        "Team's saved copy: words": "Length of the team's saved copy; its crawler cut texts at 20,000 characters.",
        "In this repository's corpus (doc_id)": "The document's ID in this repository's own corpus, when the "
                                                "link failed and the corpus holds its text.",
        "Jev: governance document": "yes / no / unclear: does the source itself govern or prescribe?",
        "Jev: kind of document": "law_or_regulation, bill_or_draft, treaty_or_international, strategy_or_policy, "
                                 "guideline_code_or_principles, standard, court_decision, consultation, "
                                 "other_instrument, not_governance, unclear.",
        "Jev: about AI": "yes (a main topic) / partly (discussed substantively) / no (absent or in passing).",
        "Jev: about robots, drones or automated vehicles": "yes if substantively about machines that sense and act "
                                                           "in the physical world, whether or not called AI.",
        "Jev: physical AI": "yes when the physical AI relevance is central or relevant; otherwise no.",
        "Jev: physical AI relevance": "central / relevant / passing / irrelevant (see Read me).",
        "Jev: main physical AI type": "The main kind of physical AI system, for central or relevant sources.",
        "Jev: embodiment": "physical / software_only (software called a robot) / mixed / none.",
        "Jev: physical AI": "yes when the physical AI relevance is central or relevant; otherwise no.",
        "Jev: physical AI relevance": "central / relevant / passing / irrelevant (see Read me).",
        "Jev: main physical AI type": "The main kind of physical AI system, for central or relevant sources.",
        "Jev: embodiment": "physical / software_only (software called a robot) / mixed / none.",
        "Jev 1.14: governance document": "Jev itself: yes / no / unclear, does the source itself govern or "
                                         "prescribe? Same question as the router's.",
        "Jev 1.14: about AI": "Jev itself: yes / partly / no, is AI a topic of the source?",
        "Jev 1.14: physical AI": "Jev itself: yes when it rates physical AI as central or relevant; otherwise no.",
        "Jev 1.14: how sure": "Jev's top answer and its probability for each of the three questions "
                              "(physical AI shows the relevance level). Below 0.6 is a weak call.",
        "Basis for these four": "page text, or the team's saved copy when the link fails now. Blank for sources "
                                "that do not pass both filters.",
        "Rows with this link": "How many rows of the team's sheet share this link.",
        "First row for this link": "TRUE on the first row of each distinct link.",
        "Row in team's sheet": "Row number in the team's 'All collected' sheet.",
    }
    CE = pd.DataFrame([(c, colexp.get(c, "The team's column; see its 'Columns explained' sheet."
                        if (c in team or c.startswith("Team: ")) else "")) for c in T.columns],
                      columns=["Column", "What it means"])

    if j114:
        link_cols = {"Jev: link matches", "Jev: full text", "Jev: page kind (re-fetch)", "Jev: why, link (re-fetch)",
                     "Jev: why, full text (re-fetch)", "Jev: why (team's saved copy)", "Jev model (re-fetch)",
                     "Jev model (saved copy)", "Jev prompt version"}
        # with --decider the link check is Jev 1.14's own; only the classification columns are the router's
        ren = lambda c: (c.replace("Jev: ", "Jev 1.14: ").replace("Jev model", "Jev 1.14 model")
                         .replace("Jev prompt", "Jev 1.14 prompt") if decider and c in link_cols else
                         c.replace("Jev: ", "Router: ").replace("Jev model", "Router model")
                         .replace("Jev prompt", "Router prompt"))
        T = T.rename(columns=ren)
        CE["Column"] = CE["Column"].map(ren)
        lead = [ren(c) for c in lead]
        for row in readme:
            if decider and row[0] == "Router and Jev 1.14":
                row[1] = ("Everything here comes from Jev 1.14, TypeSafe's decision model, unless marked 'Router:': "
                          "the two filters, the recommended decision and the four 'Jev 1.14:' columns on governance "
                          "document, about AI and physical AI (yes = central or relevant). 'Jev 1.14: how sure' gives "
                          "its top answer and probability for each; Jev writes no reasons. Columns starting 'Router:' "
                          "are Jev Router's answers to the same questions on the same text, for comparison (the router "
                          "picked a model per source: OpenAI GPT-6 Luna for most governance and AI answers, Luna or "
                          "DeepSeek for most physical AI answers; it gave short reasons). The Counts sheet compares "
                          "the two. An earlier version of this workbook used the router's filters, which pass 8,981 "
                          "sources; Jev 1.14's pass 8,691.")
            row[1] = (row[1].replace("Four further Jev columns", "Four further Router columns")
                      .replace("Jev's reading", "The router's reading").replace("'Jev: physical AI'", "'Router: physical AI'")
                      .replace("Jev saw", "The router saw").replace("whether Jev read", "whether the router read"))
    with pd.ExcelWriter(out, engine="openpyxl") as w:
        pd.DataFrame(readme).to_excel(w, sheet_name="Read me", index=False, header=False)
        T.to_excel(w, sheet_name="Decisions", index=False)
        C.to_excel(w, sheet_name="Counts", startrow=1)
        CL.to_excel(w, sheet_name="Counts", startrow=len(C) + 5)
        W.to_excel(w, sheet_name="Reasons", index=False)
        if G is not None:
            G.to_excel(w, sheet_name="Counts", startrow=len(C) + len(CL) + 9)
        if H is not None:
            H.to_excel(w, sheet_name="Counts", startrow=len(C) + len(CL) + len(G) + 14)
        if Z is not None:
            Z.to_excel(w, sheet_name="Counts", startrow=len(C) + len(CL) + len(G) + len(H) + 19)
        CE.to_excel(w, sheet_name="Columns explained", index=False)

    wb = load_workbook(out)
    ws = wb["Decisions"]
    fills = {"lead": PatternFill("solid", fgColor="DCE6F1"), "you": PatternFill("solid", fgColor="FFF2CC"),
             "team": PatternFill("solid", fgColor="E7E6E6"), "annot": PatternFill("solid", fgColor="E2EFDA")}
    for i, c in enumerate(T.columns, 1):
        cell = ws.cell(1, i)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        cell.fill = fills["you"] if c.startswith("Your") else fills["lead"] if c in lead else \
            fills["annot"] if c.startswith("Team: ") else fills["team"]
        wide = {"Why": 45, "Next step": 35, "Title": 50, "Link": 40, "Your notes": 25}
        ws.column_dimensions[get_column_letter(i)].width = wide.get(c, 16 if c in lead else 18)
    ws.row_dimensions[1].height = 45
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = ws.dimensions
    dv = DataValidation(type="list", formula1='"Keep,Check,Drop"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"A2:A{len(T) + 1}")
    col = {"Keep": "C6EFCE", "Check": "FFEB9C", "Drop": "FFC7CE"}
    for r in range(2, len(T) + 2):
        c = ws.cell(r, 3)
        if c.value in col:
            c.fill = PatternFill("solid", fgColor=col[c.value])
    wb["Counts"].cell(1, 1, "Rows of the team's sheet, by stage and recommended decision").font = Font(bold=True)
    wb["Counts"].cell(len(C) + 5, 1, "Distinct links, by stage and recommended decision").font = Font(bold=True)
    if H is not None:
        wb["Counts"].cell(len(C) + len(CL) + len(G) + 14, 1, "Sources passing both filters (distinct links): "
                          "governance document and about AI (rows) by physical AI relevance (columns)"
                          ).font = Font(bold=True)
    if G is not None:
        wb["Counts"].cell(len(C) + len(CL) + 9, 1, "Sources passing both filters (distinct links): governance "
                          "document and about robots, drones or vehicles (rows) by about AI (columns)").font = Font(bold=True)
    if Z is not None:
        wb["Counts"].cell(len(C) + len(CL) + len(G) + len(H) + 19, 1, "Sources passing both filters (distinct "
                          "links): the router's answers and Jev 1.14's, compared").font = Font(bold=True)
    rm = wb["Read me"]
    rm.column_dimensions["A"].width = 26
    rm.column_dimensions["B"].width = 120
    for row in rm.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    rm["A1"].font = Font(bold=True, size=14)
    for name in ("Columns explained", "Reasons"):
        wb[name].column_dimensions["A"].width = 40
        wb[name].column_dimensions["B"].width = 90
    wb.save(out)

    print(C.to_markdown())
    print()
    print(CL.to_markdown())
    print()
    print(W.to_markdown(index=False))
    if G is not None:
        print(); print(G.to_markdown())
    if H is not None:
        print(); print(H.to_markdown())
    if Z is not None:
        print(); print(Z.to_markdown())

if __name__ == "__main__":
    main()
