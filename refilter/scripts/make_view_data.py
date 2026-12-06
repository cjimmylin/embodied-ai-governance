"""Rows for the filtered view: one row per distinct link that passes both Jev filters.

Reads the Decisions sheet of the decision workbook, keeps the first row of each link
where "Passes filter 2: full text" is true, and writes {rows, meta} as JSON.
Usage: python3 -I make_view_data.py <decisions.xlsx> <out.json>
"""
import json, math, sys

import pandas as pd

def clean(v, n=None):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return None
    if hasattr(v, "item"):
        v = v.item()
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    if isinstance(v, str):
        v = " ".join(v.split())
        if n and len(v) > n:
            v = v[: n - 1].rstrip() + "…"
    return v

COLS = {  # output column: (sheet column, max characters)
    "row": ("Row in team's sheet", None), "title": ("Title", 300), "link": ("Link", None),
    "country": ("Country or body", 80), "region": ("Region", None), "stage": ("Stage", None),
    "found_by": ("Found by", None), "governance": ("Jev: governance document", None),
    "gov_kind": ("Jev: kind of document", None), "about_ai": ("Jev: about AI", None),
    "robots_flag": ("Jev: about robots, drones or automated vehicles", None),
    "physical_ai": ("Jev: physical AI", None), "physical_relevance": ("Jev: physical AI relevance", None),
    "physical_type": ("Jev: main physical AI type", None), "embodiment": ("Jev: embodiment", None),
    "why_governance": ("Jev: why (governance)", 260), "why_ai": ("Jev: why (AI)", 260),
    "why_physical": ("Jev: why (physical AI)", 260), "text_basis": ("Basis for these four", None),
    "language": ("Page language", None), "words": ("Words of text (re-fetch)", None),
    "team_tier": ("Team: Tier", None), "dataset_id": ("Dataset ID", None),
    "rubric": ("Rubric result", None), "rows_with_link": ("Rows with this link", None),
    "jev_governance": ("Jev 1.14: governance document", None), "jev_about_ai": ("Jev 1.14: about AI", None),
    "jev_physical_ai": ("Jev 1.14: physical AI", None), "jev_how_sure": ("Jev 1.14: how sure", None),
}

def main():
    src, out = sys.argv[1], sys.argv[2]
    D = pd.read_excel(src, "Decisions")
    # a workbook built with --jev114 labels the router's columns "Router:" rather than "Jev:"
    D = D.rename(columns=lambda c: c.replace("Router: ", "Jev: ").replace("Router model", "Jev model"))
    D = D[D["First row for this link"].astype(bool) & D["Passes filter 2: full text"].astype(bool)]
    cols = {k: v for k, v in COLS.items() if v[0] in D.columns}
    rows = [{k: clean(r[c], n) for k, (c, n) in cols.items()} for _, r in D.iterrows()]
    meta = [{"label": "make_view_data.py", "value": open(__file__).read(), "type": "code", "lang": "python"},
            {"label": "Input", "value": "AI_Governance_All_Collected_with_decisions_2026-12-05.xlsx, sheet Decisions"}]
    json.dump({"rows": rows, "meta": meta}, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
    print(len(rows), "rows")

if __name__ == "__main__":
    main()
