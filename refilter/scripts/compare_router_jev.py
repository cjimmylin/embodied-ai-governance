"""Compare the Jev Router run with the Jev 1.14 decision-model run, step by step.

Usage: python3 -I compare_router_jev.py <router_with_recovery.xlsx> <jev_with_recovery.xlsx>
                                        <router_fetch_dir> <jev_fetch_dir>
Reads each run's link table (merge_recovered.py output) and its classify.jsonl and
physical.jsonl. Prints Markdown with aggregate counts only.
"""
import json, os, re, sys

import pandas as pd

def norm(u):
    return re.sub(r"^https?://(www\.)?", "", str(u).strip().lower()).rstrip("/")

def load(path):
    out = {}
    if os.path.exists(path):
        for l in open(path):
            try:
                x = json.loads(l)
            except json.JSONDecodeError:
                continue
            if "answer" in x:
                out[x["link"] if "link" in x else x["key"]] = x["answer"]
    return {norm(k): v for k, v in out.items()}

def table(a, b, la="Router", lb="Jev 1.14"):
    t = pd.crosstab(a.rename(la), b.rename(lb), margins=True, margins_name="All")
    return t.to_markdown()

def main():
    rx, jx, rd, jd = sys.argv[1:5]
    R = pd.read_excel(rx).assign(n=lambda d: d.Link.map(norm)).set_index("n")
    J = pd.read_excel(jx).assign(n=lambda d: d.Link.map(norm)).set_index("n")
    J = J.reindex(R.index)
    print("# Jev Router or Jev itself: the two runs compared\n")
    print(f"{len(R):,} distinct links. Counts only; the link-level tables stay out of the repository.\n")
    print("| Step | Jev Router | Jev 1.14 | Both | Agreement |\n|---|---|---|---|---|")
    for col in ["Passes filter 1 (accurate link)", "Passes filter 2 (full text)",
                "Passes filter 1, with recovery", "Passes filter 2, with recovery"]:
        a, b = R[col].astype(bool), J[col].fillna(False).astype(bool)
        print(f"| {col} | {a.sum():,} | {b.sum():,} | {(a & b).sum():,} | {(a == b).mean():.1%} |")
    opened = R["Fetch result"].eq("opened: readable text")
    for col, name in [("Jev: link matches", "Link match"), ("Jev: full text", "Full text"),
                      ("Jev page kind", "Page kind")]:
        a, b = R.loc[opened, col].fillna(""), J.loc[opened, col].fillna("")
        print(f"\n## {name}, links that opened with text ({opened.sum():,}; agreement {(a == b).mean():.1%})\n")
        print(table(a, b))

    both = R["Passes filter 2, with recovery"].astype(bool) & J["Passes filter 2, with recovery"].fillna(False).astype(bool)
    rc, jc = load(os.path.join(rd, "classify.jsonl")), load(os.path.join(jd, "classify.jsonl"))
    rp, jp = load(os.path.join(rd, "physical.jsonl")), load(os.path.join(jd, "physical.jsonl"))
    idx = [n for n in R.index[both] if n in rc and n in jc]
    print(f"\n## Classification, sources that pass both filters in both runs ({len(idx):,})\n")
    for f, name in [("governance_document", "Governance document"), ("about_ai", "About AI"),
                    ("autonomous_systems", "About robots, drones or automated vehicles")]:
        a = pd.Series([rc[n].get(f) or "" for n in idx]); b = pd.Series([jc[n].get(f) or "" for n in idx])
        print(f"\n### {name} (agreement {(a == b).mean():.1%})\n\n{table(a, b)}")
    idx = [n for n in R.index[both] if n in rp and n in jp]
    a = pd.Series([rp[n].get("physical_ai_relevance") or "" for n in idx])
    b = pd.Series([jp[n].get("physical_ai_relevance") or "" for n in idx])
    print(f"\n### Physical AI relevance ({len(idx):,} sources; agreement {(a == b).mean():.1%})\n\n{table(a, b)}")
    ya, yb = a.isin(["central", "relevant"]), b.isin(["central", "relevant"])
    print(f"\nPhysical AI yes (central or relevant): router {ya.sum():,}, Jev {yb.sum():,}, "
          f"both {(ya & yb).sum():,}, agreement {(ya == yb).mean():.1%}.")

if __name__ == "__main__":
    main()
