"""Build a package of the sources that pass both Jev 1.14 filters, for a collaborator.

Usage: python3 -I make_collaborator_package.py <decision workbook (Jev 1.14 filters)> <jev run dir>
                 <jev saved-copy run dir> <re-fetch texts dir> <saved texts dir> <out dir>

One row per distinct source (links equal after dropping http(s)://, www. and a trailing slash).
Writes, in <out dir>:
  sources_<n>.xlsx      Read me, Sources, Columns, Counts
  sources_<n>.csv       the Sources sheet (UTF-8 with BOM)
  texts_<n>.zip         texts/<source_id>.txt, the text Jev 1.14 judged
  jev114_answers_<n>.jsonl   every probability Jev 1.14 gave, per source
  jev114_questions.json      the questions Jev 1.14 was asked
  README.md, SHA256SUMS.txt
refilter/sources_8691/ in the repository holds this output without the texts zip.
"""
import gzip, hashlib, json, os, re, sys, zipfile
from collections import Counter

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jev_decide  # noqa: E402  (questions only)

DATE = "6 December 2026"

def norm(u):
    return re.sub(r"^https?://(www\.)?", "", str(u).strip().lower()).rstrip("/")

def key(u):
    return hashlib.sha1(norm(u).encode()).hexdigest()[:16]

def load(path):
    out = {}
    for line in open(path):
        try:
            x = json.loads(line)
        except json.JSONDecodeError:
            continue
        if "answer" in x:
            out[x.get("key") or key(x["link"])] = x
    return out

def blank(v):
    return v is None or (isinstance(v, float) and v != v) or v == ""

def joined(vals):
    seen = []
    for v in vals:
        if not blank(v):
            v = str(int(v)) if isinstance(v, float) and v.is_integer() else str(v)
            if v not in seen:
                seen.append(v)
    return "; ".join(seen)

def prob(rec, q, opt):
    p = ((rec or {}).get("probabilities") or {}).get(q) or {}
    v = p.get(opt)
    return None if v is None else round(float(v), 2)

def top(rec, q):
    p = ((rec or {}).get("probabilities") or {}).get(q) or {}
    if not p:
        return None, None
    k, v = max(p.items(), key=lambda kv: kv[1])
    return k, float(v)

# Output columns: (name, description). Names double as the CSV header.
COLUMNS = [
    ("Source ID", "Our ID for the source: the first 16 hex characters of the SHA-1 of the link, after lower-casing it and dropping http(s)://, www. and a trailing slash. The text file is texts/<Source ID>.txt."),
    ("Title", "The title in the team's list, in the document's own language."),
    ("Link", "The link in the team's list."),
    ("Final address", "Where the link led on 5 Dec 2026, after redirects (re-fetched sources only)."),
    ("Country or body", "The country or organisation the source comes from (team's column)."),
    ("Region", "One of 8 regions, or Global (international bodies). A source listed in several regions shows them all, separated by '; '."),
    ("Type", "Government, international body, standards body, research paper and so on, from the web address (team's column)."),
    ("Found by", "Our searches (Sept to Oct 2026), the physical AI searches (Nov 2026), Jimmy's list, or Michelle's sitemap harvest (team's column)."),
    ("Team stage", "How far the source got in the team's own pipeline of 21 Nov 2026: 1 could not be opened, 2 dropped by the filter, 3 judged by the rubric and not passed, 4 passed (in the team's dataset). Independent of this package's filters."),
    ("Why it stopped there", "The team's reason, in plain words."),
    ("Rows in team's sheet", "Row number(s) in the team's 'All collected' sheet (21 Nov 2026)."),
    ("Text file", "Path of the text inside texts_<n>.zip."),
    ("Text from", "Where the text comes from: 're-fetched 5 Dec 2026' (we opened the link again) or 'team's saved copy' (the link fails now; the team's crawler saved the text earlier, cut at 20,000 characters)."),
    ("Format", "html or pdf for re-fetched sources (the text was extracted from it); 'saved text' for the team's saved copies."),
    ("Characters", "Length of the text file, in characters."),
    ("Words", "Length of the text file, in words (split on white space)."),
    ("Page title (re-fetch)", "The title found in the re-fetched page or PDF, when there was one."),
    ("Jev 1.14: governance document", "yes / no / unclear: does the source itself govern or prescribe (a law, regulation, bill, strategy, policy, guideline, code, principles, standard, court decision)? A paper, report or news story about one is no."),
    ("Jev 1.14: kind of document", "law_or_regulation, bill_or_draft, treaty_or_international, strategy_or_policy, guideline_code_or_principles, standard, court_decision, consultation, other_instrument, not_governance, unclear. not_governance whenever the governance answer is no. Jev answers the two questions separately: where it says yes to governance but not_governance here, treat the source as uncertain."),
    ("Jev 1.14: about AI", "yes (a main topic) / partly (discussed substantively) / no (absent or only in passing)."),
    ("Jev 1.14: about robots, drones or automated vehicles", "yes when Jev's probability is 0.5 or more that the source is substantively about machines that sense and act in the physical world, whether or not it calls them AI."),
    ("Jev 1.14: physical AI", "yes when the physical AI relevance is central or relevant; otherwise no."),
    ("Jev 1.14: physical AI relevance", "central (the main subject) / relevant (a section, several provisions or a full paragraph) / passing (an example or a list item) / irrelevant, as in the Tier 1 codebook."),
    ("Jev 1.14: main physical AI type", "The main kind of physical AI system, for central or relevant sources; none otherwise. See 'Jev 1.14: main type (any relevance)' for Jev's answer on every source."),
    ("Jev 1.14: main type (any relevance)", "Jev's answer to the main-type question whatever the relevance."),
    ("Jev 1.14: embodiment", "physical / software_only (software called a robot or agent) / mixed / none."),
    ("P(governance document = yes)", "Jev's probability for yes (0 to 1). The probabilities for every option of every question are in jev114_answers_<n>.jsonl."),
    ("P(about AI = yes)", "Jev's probability for yes."),
    ("P(about AI = partly)", "Jev's probability for partly."),
    ("P(about robots = yes)", "Jev's probability for yes."),
    ("P(physical AI = central)", "Jev's probability for central."),
    ("P(physical AI = relevant)", "Jev's probability for relevant."),
    ("Jev 1.14: how sure", "Jev's top answer and its probability for governance, AI and physical AI relevance."),
    ("Jev 1.14: weak call", "TRUE when any of those three top probabilities is below 0.6: worth a person's look."),
    ("Router: governance document", "The same question answered by Jev Router (which chose a model per source, mostly OpenAI GPT-6 Luna), for comparison."),
    ("Router: kind of document", "As 'Jev 1.14: kind of document', from the router."),
    ("Router: about AI", "As 'Jev 1.14: about AI', from the router."),
    ("Router: about robots, drones or automated vehicles", "As the Jev 1.14 column, from the router."),
    ("Router: physical AI", "yes when the router's relevance is central or relevant."),
    ("Router: physical AI relevance", "As the Jev 1.14 column, from the router. The router saw the start, middle and end of the text plus the passages around every robot, drone or vehicle word; Jev 1.14 saw the whole text."),
    ("Router: main physical AI type", "As the Jev 1.14 column, from the router."),
    ("Router: embodiment", "As the Jev 1.14 column, from the router."),
    ("Router: why (governance)", "The router's short reason."),
    ("Router: why (AI)", "The router's short reason."),
    ("Router: why (physical AI)", "The router's short reason."),
    ("Router models", "The models the router chose (governance and AI; physical AI)."),
    ("Jev and router agree", "TRUE when Jev 1.14 and the router give the same answer on governance document, about AI and physical AI (yes/no)."),
    ("Team: Dataset ID", "The source's ID in the team's dataset (AI_Governance_Sources_2026-11-21), if it passed the team's rubric."),
    ("Team: Rubric result", "Core, Supporting or Context only (passed), Rejected or Unresolved, from Dr. K's rubric (Gemini). Empty if not judged."),
    ("Team: Rubric score (0-6)", "Dr. K's rubric score."),
    ("Team: Tier", "Core, Supporting or Context only. Team's dataset sources only, as are the columns below."),
    ("Team: Physical AI", "Yes if the team's rubric found the source is about robots, humanoids or physical AI."),
    ("Team: Main focus", "AI in general, robots, embodied / physical AI, or humanoid robots."),
    ("Team: Document type", "Law, strategy, guideline, standard, report, news, or other web page."),
    ("Team: Binding", "Binding, not binding (advice), draft, or unclear."),
    ("Team: Who wrote it", "Government, academic, international body, standards body, civil society, industry."),
    ("Team: Research paper", "Yes if it is an academic paper."),
    ("Team: Language", "The main language of the text."),
    ("Team: Sectors", "Areas of life the source talks about. Found by word lists, not read."),
    ("Team: Topics", "Governance topics it covers. Found by word lists, not read."),
    ("Team: Robot types", "Kinds of robots it mentions. Found by word lists, not read."),
    ("Team: Robot rules about", "What it says about robots. Found by word lists, not read."),
]
NAMES = [c for c, _ in COLUMNS]

TEAM_MAP = {"Team: Dataset ID": "Dataset ID", "Team: Rubric result": "Rubric result",
            "Team: Rubric score (0-6)": "Rubric score (0-6)"}
for c in NAMES:
    if c.startswith("Team: ") and c not in TEAM_MAP:
        TEAM_MAP[c] = c

def main():
    wb, run, saved_run, tdir, sdir, out = sys.argv[1:7]
    os.makedirs(out, exist_ok=True)
    D = pd.read_excel(wb, sheet_name="Decisions")
    D = D[D["Passes filter 2: full text"] == True].copy()  # noqa: E712
    D["k"] = D["Link"].map(key)
    groups = {k: g for k, g in D.groupby("k", sort=False)}
    first = D.drop_duplicates("k")
    n = len(first)
    cls = load(os.path.join(run, "classify_jev114.jsonl"))
    phy = load(os.path.join(run, "physical_jev114.jsonl"))
    lnk = load(os.path.join(run, "jev.jsonl"))
    lnk_saved = load(os.path.join(saved_run, "jev.jsonl"))

    rows, answers = [], []
    zpath = os.path.join(out, f"texts_{n}.zip")
    z = zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9)
    for _, r in first.iterrows():
        k, g = r["k"], groups[r["k"]]
        saved = r["Basis for these four"] != "page text"
        src = os.path.join(sdir if saved else tdir, k + ".txt.gz")
        with gzip.open(src, "rt", encoding="utf8", errors="replace") as f:
            txt = f.read().replace("\r\n", "\n")
        z.writestr(f"texts/{k}.txt", txt)
        c, p = cls[k], phy[k]
        ca, pa = c["answer"], p["answer"]
        L = (lnk_saved if saved else lnk).get(k)
        tops = [top(c, "governance_document"), top(c, "about_ai"), top(p, "physical_ai_relevance")]
        jg, ja, jp = ca["governance_document"], ca["about_ai"], "yes" if pa["physical_ai_relevance"] in ("central", "relevant") else "no"
        rg, ra, rp = r["Router: governance document"], r["Router: about AI"], r["Router: physical AI"]
        row = {
            "Source ID": k, "Title": r["Title"], "Link": r["Link"],
            "Final address": None if saved else r["Final address"],
            "Country or body": r["Country or body"], "Region": joined(g["Region"]), "Type": r["Type"],
            "Found by": joined(g["Found by"]), "Team stage": joined(g["Stage"]),
            "Why it stopped there": joined(g["Why it stopped here"]),
            "Rows in team's sheet": joined(g["Row in team's sheet"]),
            "Text file": f"texts/{k}.txt",
            "Text from": "team's saved copy" if saved else "re-fetched 5 Dec 2026",
            "Format": "saved text" if saved else r["Format"],
            "Characters": len(txt), "Words": len(txt.split()),
            "Page title (re-fetch)": None if saved else r["Page title (re-fetch)"],
            "Jev 1.14: governance document": jg, "Jev 1.14: kind of document": ca["governance_kind"],
            "Jev 1.14: about AI": ja,
            "Jev 1.14: about robots, drones or automated vehicles": ca["autonomous_systems"],
            "Jev 1.14: physical AI": jp,
            "Jev 1.14: physical AI relevance": pa["physical_ai_relevance"],
            "Jev 1.14: main physical AI type": pa["main_type"],
            "Jev 1.14: main type (any relevance)": pa.get("jev_main_type"),
            "Jev 1.14: embodiment": pa["embodiment"],
            "P(governance document = yes)": prob(c, "governance_document", "yes"),
            "P(about AI = yes)": prob(c, "about_ai", "yes"),
            "P(about AI = partly)": prob(c, "about_ai", "partly"),
            "P(about robots = yes)": prob(c, "autonomous_systems", "yes"),
            "P(physical AI = central)": prob(p, "physical_ai_relevance", "central"),
            "P(physical AI = relevant)": prob(p, "physical_ai_relevance", "relevant"),
            "Jev 1.14: how sure": "; ".join(f"{lab} {a} {v:.2f}" for lab, (a, v) in
                                           zip(["governance", "AI", "physical AI"], tops) if a),
            "Jev 1.14: weak call": any(v is not None and v < 0.6 for _, v in tops),
            "Router: governance document": rg,
            "Router: kind of document": r["Router: kind of document"], "Router: about AI": ra,
            "Router: about robots, drones or automated vehicles": r["Router: about robots, drones or automated vehicles"],
            "Router: physical AI": rp,
            "Router: physical AI relevance": r["Router: physical AI relevance"],
            "Router: main physical AI type": r["Router: main physical AI type"],
            "Router: embodiment": r["Router: embodiment"],
            "Router: why (governance)": r["Router: why (governance)"], "Router: why (AI)": r["Router: why (AI)"],
            "Router: why (physical AI)": r["Router: why (physical AI)"],
            "Router models": joined([r["Router model (these four)"], r["Router model (physical AI)"]]),
            "Jev and router agree": (jg == rg) and (ja == ra) and (jp == rp),
        }
        for c_out, c_in in TEAM_MAP.items():
            row[c_out] = joined(g[c_in]) if c_in in g else None
        rows.append(row)
        answers.append({"source_id": k, "link": r["Link"], "text_from": row["Text from"],
                        "model": c.get("model"),
                        "link_check": {"answer": (L or {}).get("answer"), "probabilities": (L or {}).get("probabilities"),
                                       "prompt_version": (L or {}).get("prompt_version")},
                        "governance_ai": {"answer": ca, "probabilities": c.get("probabilities"),
                                          "prompt_version": c.get("prompt_version")},
                        "physical_ai": {"answer": pa, "probabilities": p.get("probabilities"),
                                        "prompt_version": p.get("prompt_version")}})
    z.close()
    S = pd.DataFrame(rows, columns=NAMES)
    S = S.astype(object).where(S.notna(), None)
    for c in NAMES:
        S[c] = S[c].map(lambda v: None if v == "" else v)

    # Counts
    def vc(col, label):
        t = S[col].fillna("(blank)").value_counts()
        return pd.DataFrame({"Table": label, "Value": t.index, "Sources": t.values})
    reg = Counter(x for v in S["Region"].dropna() for x in v.split("; "))
    parts = [
        pd.DataFrame({"Table": "All sources", "Value": ["all"], "Sources": [n]}),
        pd.DataFrame({"Table": "Region (a source listed in several regions counts in each)",
                      "Value": list(reg), "Sources": list(reg.values())}).sort_values("Sources", ascending=False),
        vc("Found by", "Found by"), vc("Type", "Type"), vc("Text from", "Text from"), vc("Format", "Format"),
        vc("Jev 1.14: governance document", "Jev 1.14: governance document"),
        vc("Jev 1.14: kind of document", "Jev 1.14: kind of document"),
        vc("Jev 1.14: about AI", "Jev 1.14: about AI"),
        vc("Jev 1.14: about robots, drones or automated vehicles", "Jev 1.14: about robots, drones or automated vehicles"),
        vc("Jev 1.14: physical AI relevance", "Jev 1.14: physical AI relevance"),
        vc("Jev 1.14: main physical AI type", "Jev 1.14: main physical AI type"),
        vc("Jev 1.14: embodiment", "Jev 1.14: embodiment"),
        vc("Jev 1.14: weak call", "Jev 1.14: weak call"),
        vc("Jev and router agree", "Jev and router agree"),
        vc("Team stage", "Team stage"),
    ]
    gov, ai, phys = (S["Jev 1.14: governance document"] == "yes",
                     S["Jev 1.14: about AI"].isin(["yes", "partly"]), S["Jev 1.14: physical AI"] == "yes")
    combo = pd.DataFrame({"Table": "Jev 1.14 combinations", "Value": [
        "governance document", "governance document, about AI (yes or partly)",
        "governance document, physical AI", "governance document, about AI and physical AI",
        "about AI (yes or partly)", "physical AI"],
        "Sources": [gov.sum(), (gov & ai).sum(), (gov & phys).sum(), (gov & ai & phys).sum(), ai.sum(), phys.sum()]})
    parts.insert(1, combo)
    C = pd.concat(parts, ignore_index=True)

    readme_rows = readme_sheet(n, S)
    xpath = os.path.join(out, f"sources_{n}.xlsx")
    with pd.ExcelWriter(xpath, engine="openpyxl") as w:
        pd.DataFrame(readme_rows).to_excel(w, sheet_name="Read me", index=False, header=False)
        S.to_excel(w, sheet_name="Sources", index=False)
        pd.DataFrame(COLUMNS, columns=["Column", "What it means"]).to_excel(w, sheet_name="Columns", index=False)
        C.to_excel(w, sheet_name="Counts", index=False)
        style(w, S)
    S.to_csv(os.path.join(out, f"sources_{n}.csv"), index=False, encoding="utf-8-sig")
    with open(os.path.join(out, f"jev114_answers_{n}.jsonl"), "w") as f:
        for a in answers:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    qs = {"model": "typesafe/jev-1.14-20261014 (called as ~typesafe/jev-latest)",
          "endpoint": "POST https://openrouter.ai/api/alpha/decisions",
          "prompt_versions": jev_decide.PROMPT_VERSION,
          "note": "Each instruction ended with a sentence telling Jev to treat the page text as data.",
          "link_check": jev_decide.LINK_Q, "governance_ai": jev_decide.GOV_Q, "physical_ai": jev_decide.PHYS_Q}
    with open(os.path.join(out, "jev114_questions.json"), "w") as f:
        json.dump(qs, f, ensure_ascii=False, indent=1)
    stats = {"n": n, "gov": int(gov.sum()), "ai_yes": int((S["Jev 1.14: about AI"] == "yes").sum()),
             "ai_partly": int((S["Jev 1.14: about AI"] == "partly").sum()), "phys": int(phys.sum()),
             "gov_phys": int((gov & phys).sum()), "gov_ai_phys": int((gov & ai & phys).sum()),
             "saved": int((S["Text from"] == "team's saved copy").sum()),
             "weak": int(S["Jev 1.14: weak call"].sum()), "agree": int(S["Jev and router agree"].sum()),
             "pdf": int((S["Format"] == "pdf").sum()), "html": int((S["Format"] == "html").sum()),
             "dataset": int(S["Team: Dataset ID"].notna().sum()), "words": int(S["Words"].sum())}
    write_readme(out, n, S)
    with open(os.path.join(out, "SHA256SUMS.txt"), "w") as f:
        for fn in sorted(os.listdir(out)):
            if fn != "SHA256SUMS.txt" and not fn.startswith("."):
                h = hashlib.sha256()
                with open(os.path.join(out, fn), "rb") as g:
                    for b in iter(lambda: g.read(1 << 20), b""):
                        h.update(b)
                f.write(f"{h.hexdigest()}  {fn}\n")
    print(json.dumps(stats))

def agreement(S, jcol, rcol, pcols=None):
    a, b = S[jcol], S[rcol]
    out = {"agree": (a == b).mean()}
    if pcols:
        sure = S[pcols].max(axis=1) >= 0.9
        out["sure_share"], out["agree_sure"] = sure.mean(), (a[sure] == b[sure]).mean()
    return out

def write_readme(out, n, S):
    f = lambda x: f"{int(x):,}"
    pc = lambda x: f"{x:.1%}"
    gov = S["Jev 1.14: governance document"].eq("yes")
    ai_y, ai_p = S["Jev 1.14: about AI"].eq("yes"), S["Jev 1.14: about AI"].eq("partly")
    phys = S["Jev 1.14: physical AI"].eq("yes")
    rel = S["Jev 1.14: physical AI relevance"].value_counts()
    saved = S["Text from"].eq("team's saved copy")
    mism = (gov & S["Jev 1.14: kind of document"].eq("not_governance")).sum()
    longt, shortt = (S["Characters"] > 150000).sum(), (S["Words"] < 100).sum()
    zipmb = os.path.getsize(os.path.join(out, f"texts_{n}.zip")) / 1e6
    raw_mb = S["Characters"].sum() / 1e6
    # agreement with the router, overall and where Jev's top probability is 0.9 or more
    P = pd.DataFrame({
        "g": S[["P(governance document = yes)"]].assign(no=lambda d: 1 - d.iloc[:, 0]).max(axis=1),
        "a": S[["P(about AI = yes)", "P(about AI = partly)"]].assign(
            no=lambda d: 1 - d.sum(axis=1)).max(axis=1)})
    ag = {}
    for name, j, r, p in [("Governance document", "Jev 1.14: governance document", "Router: governance document", "g"),
                          ("About AI (yes / partly / no)", "Jev 1.14: about AI", "Router: about AI", "a"),
                          ("Physical AI (yes / no)", "Jev 1.14: physical AI", "Router: physical AI", None)]:
        a, b = S[j], S[r]
        if p:
            sure = P[p] >= 0.9
        else:
            sure = S[["P(physical AI = central)", "P(physical AI = relevant)"]].sum(axis=1).pipe(
                lambda s: (s >= 0.9) | (s <= 0.1))
        ag[name] = (S[j].eq("yes").sum(), S[r].eq("yes").sum(), (a == b).mean(), sure.mean(), (a[sure] == b[sure]).mean())
    agree_rows = "\n".join(f"| {k} | {f(v[0])} | {f(v[1])} | {pc(v[2])} | {pc(v[3])} | {pc(v[4])} |" for k, v in ag.items())
    kinds = S.loc[gov, "Jev 1.14: kind of document"].value_counts()
    kind_rows = "\n".join(f"| {k} | {f(v)} |" for k, v in kinds.items())
    types = S.loc[phys, "Jev 1.14: main physical AI type"].value_counts()
    type_rows = "\n".join(f"| {k} | {f(v)} |" for k, v in types.items())
    reg = Counter(x for v in S["Region"].dropna() for x in v.split("; "))
    reg_rows = "\n".join(f"| {k} | {f(v)} |" for k, v in reg.most_common())
    text = f"""# AI governance sources: {f(n)} documents with full text

Package of {DATE}. One row per source, with the full text of each, for further processing.

## In short

- **{f(n)} sources**: every source in the AI governance collection whose link leads to the listed
  document and whose full text we hold. Jev 1.14 (a decision model) made both judgements.
- **Texts included**: `texts_{n}.zip` holds one plain-text file per source ({f(S['Words'].sum())} words in all).
- **Labels included**, from Jev 1.14, with the probability of each answer:
  - {f(gov.sum())} are governance documents (laws, regulations, bills, strategies, guidelines, standards and so on);
  - {f(ai_y.sum())} are mainly about AI and {f(ai_p.sum())} discuss it substantively;
  - {f(phys.sum())} treat physical AI (robots, automated vehicles, drones and similar) as central or relevant;
  - {f((gov & phys).sum())} are governance documents on physical AI.
- **Not checked by a person.** The labels are model judgements: use them to sort, filter and sample,
  and check a sample before you report them as measures.

## Files

| File | What it holds |
|---|---|
| `README.md` | This file. |
| `sources_{n}.xlsx` | The table, with sheets **Read me**, **Sources** (one row per source), **Columns** (what each column means) and **Counts** (totals). |
| `sources_{n}.csv` | The Sources sheet as CSV (UTF-8 with BOM, comma-separated, quoted where needed). Same rows and columns. |
| `texts_{n}.zip` | `texts/<Source ID>.txt`, one UTF-8 text per source: the text Jev 1.14 judged. {zipmb:.0f} MB zipped, about {raw_mb:.0f} million characters unzipped. |
| `jev114_answers_{n}.jsonl` | One JSON object per line and source: every answer Jev 1.14 gave and the probability of every option, for the link check, governance and AI, and physical AI. |
| `jev114_questions.json` | The exact questions, options and criteria Jev 1.14 was given. |
| `SHA256SUMS.txt` | Checksums of the files above. Check with `sha256sum -c SHA256SUMS.txt`. |

The key that joins everything is **Source ID**: column `Source ID` in the table, `source_id` in the
JSONL file, and the file name in the zip (column `Text file` gives the path).

## Quick start (Python)

```python
import zipfile, pandas as pd

S = pd.read_csv("sources_{n}.csv")
z = zipfile.ZipFile("texts_{n}.zip")
text = lambda sid: z.read(f"texts/{{sid}}.txt").decode("utf-8")

# for example: governance documents on physical AI that Jev is sure about
pick = S[(S["Jev 1.14: governance document"] == "yes") & (S["Jev 1.14: physical AI"] == "yes")
         & ~S["Jev 1.14: weak call"]]
for sid in pick["Source ID"]:
    doc = text(sid)
    ...
```

In R: `S <- readr::read_csv("sources_{n}.csv")`, and `unzip("texts_{n}.zip")` gives a `texts/` folder.

## Where the sources come from

1. **Collection** (Sept to Nov 2026, the Center for Ethical Intelligence data science team): searches in 8 world
   regions, physical AI searches (self-driving vehicles, drones, autonomous weapons, medical and care robots),
   a curated list of international sources ("Jimmy's list") and pages from government and regulator sitemaps
   ("Michelle's sitemap harvest"). The team's sheet of 21 Nov 2026 has 26,402 rows (one per source per region)
   and 24,032 distinct links. Column `Found by` says which route found each source.
2. **Opening again** (5 Dec 2026): every link was fetched again and its text extracted (HTML pages and PDFs).
3. **Filter 1, accurate link**: Jev 1.14 read the team's listing (title, country, type) and the page text, and
   judged whether the page *is* the listed document. Hub, menu, search and error pages fail, as do pages
   for a different document.
4. **Filter 2, full text**: Jev 1.14 judged whether the text is the whole document, not a summary, an abstract
   or a fragment. **A source is in this package when both answers were yes and full.**
5. **Saved copies**: for links that fail now, the team's own saved copy of the text (from its crawl in Nov 2026)
   was judged the same way. {f(saved.sum())} sources are in the package through their saved copy
   (`Text from` = "team's saved copy").
6. **Labels**: Jev 1.14 then answered the classification questions below on the same text.

Duplicate links (the same address with or without `https://`, `www.` or a trailing slash) count as one
source. A source listed in several regions shows all of them in `Region`.

The team's own earlier pipeline (a filter and an AI rubric, column `Team stage`) is separate from this one. It is
kept for reference: {f(S['Team: Dataset ID'].notna().sum())} of these sources are in the team's dataset of
21 Nov 2026 and carry the team's annotations (the `Team:` columns); the rest were dropped or not passed by
the team's pipeline, often because the page could not be read then.

## What Jev 1.14 was asked

Jev 1.14 (`typesafe/jev-1.14-20261014`, TypeSafe's decision model, called through OpenRouter's Decisions API)
answers typed questions about a text: for each it returns a choice and a probability for every option. It
writes no reasons. Each source was judged on its whole text (for physical AI, also the passages
around every mention of robots, drones, vehicles and similar machines, with a count); texts over 150,000 characters
({f(longt)} sources) were shown as the first 120,000 and the last 30,000 characters.

| Question | Options |
|---|---|
| Governance document: does the source itself govern or prescribe? A paper, report or news story about a rule is no. | yes / no / unclear |
| Kind of document | law_or_regulation, bill_or_draft, treaty_or_international, strategy_or_policy, guideline_code_or_principles, standard, court_decision, consultation, other_instrument, not_governance, unclear |
| About AI | yes (a main topic) / partly (discussed substantively) / no (absent or in passing) |
| About robots, drones or automated vehicles, whether or not called AI | probability; yes at 0.5 or more |
| Physical AI relevance (as in the Tier 1 codebook) | central (the main subject) / relevant (a section, several provisions or a full paragraph) / passing (an example or list item) / irrelevant |
| Main physical AI type | industrial_robot, service_or_care_robot, humanoid, surgical_or_medical_robot, road_vehicle, drone, maritime_or_rail, farm_robot, autonomous_weapon, exoskeleton_or_prosthetic, space_or_extreme, robots_in_general, other, none |
| Embodiment | physical / software_only (software called a robot or agent) / mixed / none |

"Physical AI" means robots, autonomous or automated vehicles, drones and unmanned aircraft, autonomous vessels
and weapons, exoskeletons and other machines that sense and act in the physical world; software "robots" such
as chatbots or trading bots do not count. `Jev 1.14: physical AI` is yes when the relevance is central or relevant.
The full wording, with the criteria for each option, is in `jev114_questions.json`.

### Totals

Governance documents by kind (Jev 1.14):

| Kind | Sources |
|---|---|
{kind_rows}

Physical AI relevance: central {f(rel.get('central', 0))}, relevant {f(rel.get('relevant', 0))},
passing {f(rel.get('passing', 0))}, irrelevant {f(rel.get('irrelevant', 0))}.

Physical AI sources (central or relevant) by main type:

| Type | Sources |
|---|---|
{type_rows}

By region (a source listed in several regions counts in each):

| Region | Sources |
|---|---|
{reg_rows}

More totals are in the Counts sheet.

## How far to trust the labels

- **No person has checked them.** Read a random sample in your area before relying on a count.
- **Probabilities.** `P(...)` columns give Jev's probability for the main options; `Jev 1.14: how sure` gives
  its top answer and probability for each question. `Jev 1.14: weak call` is TRUE for the {f(S['Jev 1.14: weak call'].sum())}
  sources where any of the three top probabilities is below 0.6.
- **A second opinion.** The `Router:` columns are the answers of Jev Router (which picked a model per source,
  mostly OpenAI GPT-6 Luna, with short reasons) to the same questions. The two agree on all three for
  {f(S['Jev and router agree'].sum())} sources ({pc(S['Jev and router agree'].mean())}); column `Jev and router agree`.
  Where Jev is sure (top probability 0.9 or more) they agree far more often. In a sample of disagreements we read,
  the router's answer was more often the right one, so a disagreement is a good reason to look.

| Question | Jev 1.14: yes | Router: yes | Agree | Share where Jev is sure | Agree where Jev is sure |
|---|---|---|---|---|---|
{agree_rows}

- **Governance yes, kind not_governance.** Jev answers each question separately. For {f(mism)} sources it says
  yes to governance document but gives not_governance as the kind; treat those as uncertain.

## About the texts

- Plain UTF-8, extracted by machine from the web page or PDF. Expect leftovers: menus, headers and footers,
  cookie notices, page numbers, broken lines and hyphenation, and tables flattened to text.
- In the document's own language; many are not in English.
- `Text from` = "team's saved copy" ({f(saved.sum())} sources): the team's crawler cut those texts at 20,000 characters.
- Lengths vary widely (median {f(S['Words'].median())} words; {f(shortt)} texts have under 100 words, mostly short web pages
  such as press releases; the longest has {f(S['Words'].max())} words).
- Some sources are the same document at two different links, or a translation of another source.
- The texts are copies of documents published online, kept for research. Copyright stays with their publishers:
  do not republish the texts, and please ask before passing the package on.

## Columns

The Columns sheet of `sources_{n}.xlsx` describes every column. In brief:

- **Identity and listing**: `Source ID`, `Title`, `Link`, `Final address`, `Country or body`, `Region`, `Type`,
  `Found by`, `Team stage`, `Why it stopped there`, `Rows in team's sheet`.
- **Text**: `Text file`, `Text from`, `Format`, `Characters`, `Words`, `Page title (re-fetch)`.
- **Jev 1.14** (blue in the workbook): the answers, probabilities, `how sure` and `weak call`.
- **Router** (grey): the router's answers and reasons, and `Jev and router agree`.
- **Team** (green): the team's rubric result and its annotations for sources in its dataset. The tags
  (Sectors, Topics, Robot types, Robot rules about) were found by word lists, not read.

## JSONL fields

Each line of `jev114_answers_{n}.jsonl`:

```
{{"source_id": "...", "link": "...", "text_from": "re-fetched 5 Dec 2026" | "team's saved copy",
 "model": "typesafe/jev-1.14-20261014",
 "link_check":    {{"answer": {{page_kind, link_match, listing_title_ok, full_text, ...}}, "probabilities": {{...}}, "prompt_version": "..."}},
 "governance_ai": {{"answer": {{governance_document, governance_kind, about_ai, autonomous_systems, ...}}, "probabilities": {{...}}, ...}},
 "physical_ai":   {{"answer": {{physical_ai_relevance, main_type, jev_main_type, embodiment, ...}}, "probabilities": {{...}}, ...}}}}
```

`probabilities` maps each question to a probability for each option (yes/no questions give one number for yes).
The `*_reason` fields restate the top probabilities in words.
"""
    open(os.path.join(out, "README.md"), "w").write(text)

def readme_sheet(n, S):
    return [
        ("What this is", f"{n:,} sources on the governance of AI and physical AI, one row per source, from the "
         "Center for Ethical Intelligence (CEI) collection. These are the sources whose link leads to the listed "
         "document and whose full text we hold, as judged by Jev 1.14. The texts are in texts_" f"{n}.zip."),
        ("Made", f"{DATE}, from the team's 'All collected' sheet of 21 Nov 2026 (26,402 rows, 24,032 distinct links)."),
        ("How the sources were chosen", "Every link was opened again on 5 Dec 2026 and its text extracted. Jev 1.14, "
         "TypeSafe's decision model (through OpenRouter's Decisions API), read the team's listing and the whole text "
         "and answered: is this page the listed document, and is the full text there? A source is in this file when "
         "the answers were yes and full. For links that fail now, the team's own saved copy was judged the same way "
         "(424 sources). The filter says nothing about relevance."),
        ("Classification", "Jev 1.14 then answered, on the same text: is it a governance document, what kind, is it "
         "about AI, is it about robots, drones or automated vehicles, how central is physical AI, which kind, and "
         "what embodiment. Jev gives a probability for every option and writes no reasons. The 'Router:' columns "
         "give Jev Router's answers to the same questions, with short reasons, for comparison."),
        ("Please note", "No source has been read by a person for this file. The answers come from AI models: use "
         "them to sort and sample, and check a sample before reporting them as measures. 'Jev 1.14: weak call' marks "
         "the uncertain ones. The texts are machine extractions from web pages and PDFs, and may include menus, "
         "headers or broken lines. Some sources are the same document at two links, or a translation of another."),
        ("Sheets", "Sources: the table. Columns: what each column means. Counts: totals. The README.md file in "
         "the package explains the files, the method and the checks in more detail."),
    ]

def style(w, S):
    from openpyxl.styles import Alignment, Font, PatternFill
    ws = w.sheets["Sources"]
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions
    fills = {"Jev 1.14": "DDEBF7", "P(": "DDEBF7", "Router": "F2F2F2", "Team: ": "E2EFDA"}
    for i, c in enumerate(S.columns, 1):
        cell = ws.cell(row=1, column=i)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        for pre, col in fills.items():
            if c.startswith(pre):
                cell.fill = PatternFill("solid", fgColor=col)
        width = {"Title": 60, "Link": 45, "Final address": 30}.get(c, 30 if "why" in c.lower() else 16)
        ws.column_dimensions[cell.column_letter].width = width
    ws.row_dimensions[1].height = 60
    for name, widths in (("Read me", (26, 120)), ("Columns", (44, 120)), ("Counts", (50, 50, 10))):
        s = w.sheets[name]
        for j, wd in enumerate(widths):
            s.column_dimensions[chr(65 + j)].width = wd
        for row in s.iter_rows():
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        for cell in (s.iter_cols(max_col=1) and next(s.iter_cols(max_col=1)) if name == "Read me" else s[1]):
            cell.font = Font(bold=True)

if __name__ == "__main__":
    main()
