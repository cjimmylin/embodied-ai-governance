"""Add the recovered texts to the link-level table and recount the two filters.

Inputs: the link-level table from summarise_jev.py, the team's saved texts matched
by match_saved_texts.py and checked by jev_check.py (in <saved_dir>), and an
optional CSV of links whose text is held in this repository's own corpus
(columns Link, doc_id, text_chars).

Usage: python3 -I merge_recovered.py <jev_link_results.xlsx> <fetch_dir> <saved_dir>
                                     [<repo_text_matches.csv>] <out.xlsx>
"""
import hashlib, json, re, sys

import pandas as pd

def norm(u):
    return re.sub(r"^https?://(www\.)?", "", str(u).strip().lower()).rstrip("/")

def key(u):
    return hashlib.sha1(norm(u).encode()).hexdigest()[:16]

def main():
    xlsx, fetch_dir, saved_dir = sys.argv[1:4]
    repo_csv = sys.argv[4] if len(sys.argv) == 6 else None
    out = sys.argv[-1]
    R = pd.read_excel(xlsx)
    R["key"] = R.Link.map(key)
    M = pd.read_csv(f"{fetch_dir}/saved_matches.csv")
    M["key"] = M.Link.map(key)
    M = M[M["saved text"]].set_index("key")
    J = {}
    with open(f"{saved_dir}/jev.jsonl") as f:
        for l in f:
            r = json.loads(l); J[r["key"]] = r
    ans = lambda k, f: ((J.get(k) or {}).get("answer") or {}).get(f, "")
    R["Team's saved text: where"] = R.key.map(M["saved in"]).fillna("")
    R["Team's saved text: retrieved via"] = R.key.map(M["retrieved via"]).fillna("")
    R["Team's saved text: words"] = R.key.map(M["saved words"])
    R["Saved text, Jev: link matches"] = [ans(k, "link_match") if k in M.index else "" for k in R.key]
    R["Saved text, Jev: full text"] = [ans(k, "full_text") if k in M.index else "" for k in R.key]
    R["Saved text, Jev: why"] = [(ans(k, "link_reason") + " || " + ans(k, "full_text_reason"))
                                 if k in M.index else "" for k in R.key]
    R["Saved text, Jev model"] = [(J.get(k) or {}).get("model", "") if k in M.index else "" for k in R.key]
    rec1 = R["Saved text, Jev: link matches"].eq("yes")
    rec2 = rec1 & R["Saved text, Jev: full text"].eq("full")
    R["Recovered: accurate link"] = rec1 & ~R["Passes filter 1 (accurate link)"]
    R["Recovered: full text"] = rec2 & ~R["Passes filter 2 (full text)"]
    R["Passes filter 1, with recovery"] = R["Passes filter 1 (accurate link)"] | rec1
    R["Passes filter 2, with recovery"] = R["Passes filter 2 (full text)"] | rec2
    if repo_csv:
        P = pd.read_csv(repo_csv)
        P["key"] = P.Link.map(key)
        P = P.drop_duplicates("key").set_index("key")
        R["Text in this repository's corpus (doc_id)"] = R.key.map(P["doc_id"]).fillna("")
    R.drop(columns="key").to_excel(out, index=False)

    n = len(R)
    print("| Step | Re-fetch only | With the team's saved texts |\n|---|---|---|")
    print(f"| Filter 1: accurate link | {R['Passes filter 1 (accurate link)'].sum():,} | "
          f"{R['Passes filter 1, with recovery'].sum():,} |")
    print(f"| Filter 2: full text | {R['Passes filter 2 (full text)'].sum():,} | "
          f"{R['Passes filter 2, with recovery'].sum():,} |")
    g = R.groupby("Team stage").agg(**{"Filter 2 (re-fetch)": ("Passes filter 2 (full text)", "sum"),
                                      "Recovered": ("Recovered: full text", "sum"),
                                      "Filter 2 (with recovery)": ("Passes filter 2, with recovery", "sum")})
    g.loc["All"] = g.sum()
    print("\n" + g.to_markdown())

if __name__ == "__main__":
    main()
