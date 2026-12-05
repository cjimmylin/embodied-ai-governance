"""Count what is left after the two Jev filters, and write the link-level table.

Filter 1 (accurate link): the link opened with readable text AND Jev says the
page is the listed document (link_match = "yes"). "partial" (the right
document's own page, but only part of it) is counted separately.
Filter 2 (full text): of those, Jev says the page holds the full text
(full_text = "full").

Usage: python3 -I summarise_jev.py <All_Collected.xlsx> <fetch_dir> <out_dir>
Writes <out_dir>/jev_link_results.xlsx (one row per distinct link; keep it out
of the public repository) and prints the counts as Markdown.
"""
import json, os, re, sys
from collections import Counter

import pandas as pd

def norm(u):
    return re.sub(r"^https?://(www\.)?", "", str(u).strip().lower()).rstrip("/")

def fetch_outcome(r):
    st, w = r.get("status"), r.get("text_words") or 0
    if st is None:
        e = r.get("error", "")
        if any(k in e for k in ("NameResolution", "getaddrinfo", "Failed to resolve")):
            return "did not open: domain gone"
        return "did not open: no answer (timeout or connection error)"
    if st in (404, 410):
        return "did not open: page not found"
    if st in (401, 403, 429, 418, 202):
        return "did not open: site refuses automated readers"
    if st >= 400:
        return "did not open: site error"
    if w == 0:
        return "opened: no readable text"
    return "opened: readable text"

def pct(a, b):
    return f"{a / b:.0%}" if b else "–"

def main():
    xlsx, d, out = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(out, exist_ok=True)
    fetched = {}
    with open(os.path.join(d, "fetch.jsonl")) as f:
        for l in f:
            r = json.loads(l); fetched[r["key"]] = r
    jev = {}
    with open(os.path.join(d, "jev.jsonl")) as f:
        for l in f:
            r = json.loads(l); jev[r["key"]] = r
    links = pd.read_csv(os.path.join(d, "links.csv"))

    df = pd.read_excel(xlsx, "All collected")
    df["norm"] = df.Link.map(norm)
    first = df.drop_duplicates("norm").set_index("norm")
    # a link listed in several regions can sit at several stages: keep the furthest
    order = ["4. Passed", "4b.", "3. Rubric: Unresolved", "3. Rubric: Rejected", "3c.", "2c.",
             "2b.", "2. Dropped", "1. Could"]
    rank = lambda st: next((i for i, o in enumerate(order) if str(st).startswith(o)), len(order))
    df["rank"] = df.Stage.map(rank)
    stage = df.sort_values("rank").drop_duplicates("norm").set_index("norm").Stage

    rows = []
    for _, L in links.iterrows():
        r = fetched.get(L.key, {})
        j = jev.get(L.key, {})
        a = j.get("answer") or {}
        fo = fetch_outcome(r) if r else "not fetched"
        lm = a.get("link_match") if a else ("" if fo == "opened: readable text" else "no (did not open)")
        if fo == "opened: readable text" and not a:
            lm = "not checked (model error)" if "error" in j else "not checked"
        ft = a.get("full_text", "") if a else ""
        n = norm(L.link)
        rows.append({
            "Link": L.link, "Title": first.at[n, "Title"], "Country or body": first.at[n, "Country or body"],
            "Type": first.at[n, "Type"], "Region": first.at[n, "Region"], "Found by": first.at[n, "Found by"],
            "Team stage": stage.get(n, L.best_stage), "Spreadsheet rows": L.rows, "Rows": L.n_rows,
            "Fetch result": fo, "HTTP status": r.get("status"), "Final address": r.get("final_url"),
            "Format": r.get("kind"), "Words of text": r.get("text_words"), "Page title": r.get("title"),
            "Jev page kind": a.get("page_kind", ""), "Jev: link matches": lm,
            "Jev: why (link)": a.get("link_reason", ""), "Listing title OK": a.get("listing_title_ok", ""),
            "Jev: full text": ft, "Jev: why (full text)": a.get("full_text_reason", ""),
            "Page language": a.get("language", ""),
            "Passes filter 1 (accurate link)": lm == "yes",
            "Passes filter 2 (full text)": lm == "yes" and ft == "full",
            "Jev model used": j.get("model", ""), "Cost (USD)": j.get("cost"),
            "Prompt version": j.get("prompt_version", ""),
        })
    S = pd.DataFrame(rows)
    S.to_excel(os.path.join(out, "jev_link_results.xlsx"), index=False)

    n = len(S)
    opened = S["Fetch result"] == "opened: readable text"
    f1 = S["Passes filter 1 (accurate link)"]
    f2 = S["Passes filter 2 (full text)"]
    print(f"# What is left after the two Jev filters\n")
    print(f"{n:,} distinct links (the team's 26,402 spreadsheet rows, with repeats across regions removed).\n")
    print("| Step | Links left | Share of all |\n|---|---|---|")
    print(f"| All distinct links | {n:,} | 100% |")
    print(f"| Opened with readable text | {opened.sum():,} | {pct(opened.sum(), n)} |")
    print(f"| **Filter 1: accurate link** (Jev: the page is the listed document) | **{f1.sum():,}** | {pct(f1.sum(), n)} |")
    print(f"| **Filter 2: full text** (Jev: the page holds the whole document) | **{f2.sum():,}** | {pct(f2.sum(), n)} |")
    rows_left = S.loc[f2, "Rows"].sum()
    print(f"\nThe {f2.sum():,} links that pass both cover {rows_left:,} of the 26,402 spreadsheet rows.\n")

    print("## Why links dropped out\n")
    print("| Reason | Links |\n|---|---|")
    for k, v in S.loc[~opened, "Fetch result"].value_counts().items():
        print(f"| {k} | {v:,} |")
    for k, v in S.loc[opened & ~f1, "Jev: link matches"].value_counts().items():
        print(f"| opened, but Jev link match = {k} | {v:,} |")
    for k, v in S.loc[f1 & ~f2, "Jev: full text"].value_counts().items():
        print(f"| accurate link, but Jev full text = {k} | {v:,} |")

    print("\n## By the team's stage\n")
    g = S.groupby("Team stage").agg(links=("Link", "size"), opened=("Fetch result", lambda s: (s == "opened: readable text").sum()),
                                    filter1=("Passes filter 1 (accurate link)", "sum"),
                                    filter2=("Passes filter 2 (full text)", "sum"))
    g.loc["All"] = g.sum()
    g["left after both"] = [pct(a, b) for a, b in zip(g.filter2, g.links)]
    print(g.rename(columns={"links": "Links", "opened": "Opened with text", "filter1": "Filter 1",
                            "filter2": "Filter 2"}).to_markdown())

    print("\n## By how the source was found\n")
    g = S.groupby("Found by").agg(links=("Link", "size"), filter1=("Passes filter 1 (accurate link)", "sum"),
                                  filter2=("Passes filter 2 (full text)", "sum"))
    print(g.rename(columns={"links": "Links", "filter1": "Filter 1", "filter2": "Filter 2"}).to_markdown())

    print("\n## Model check\n")
    J = [j for j in jev.values()]
    cost = sum(j.get("cost") or 0 for j in J)
    print(f"{len(J):,} links sent to Jev Router; {sum('error' in j for j in J):,} model errors; "
          f"total cost ${cost:.2f}.\n")
    print("| Model the router picked | Requests |\n|---|---|")
    for k, v in Counter(j.get("model") for j in J if "answer" in j).most_common():
        print(f"| {k} | {v:,} |")

if __name__ == "__main__":
    main()
