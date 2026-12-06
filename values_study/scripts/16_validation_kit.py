#!/usr/bin/env python3
"""Prepare the kit for validating the model coding against human coders.

    python3 16_validation_kit.py [--tables DIR] [--out DIR] [--seed 3]

Writes to the output folder (outside the repository: the workbooks hold titles, web addresses and quotes):

    validation_coder_A.xlsx, validation_coder_B.xlsx   identical workbooks, one per coder
        sheet "instructions"  what to do
        sheet "codebook"      the 128 principles with definitions
        sheet "precision"     sampled positive codes: does the source support the principle? (yes / partly / no)
        sheet "blind_sources" sources to read without seeing the model's codes
        sheet "blind_codes"   for each such source: the 16 families, and every principle of four families drawn
                              at random (0 absent, 1 present, 2 emphasised)
    answer_key.csv            the model's codes for the blind items (not for coders)
    kit_meta.json             counts, used by the report

Precision sample: for each principle up to five positive codes from the main corpus and the supplementary
documents, three emphasised (with their quote) and two present where available. Blind sample: sources drawn within
voices (thin voices oversampled), half on physical AI where the voice allows, at least a quarter not in English.
"""
import argparse, json, os
import numpy as np, pandas as pd
from analysis_common import load

BLIND = {"government": 20, "regulator": 10, "intergovernmental": 10, "industry": 10, "standards body": 5, "academia": 20, "think tank": 5,
         "labor": 10, "faith": 8, "indigenous": 6, "civil society": 10, "professional body": 6}
INSTR = [
    "Validation of the model coding: instructions for coders",
    "",
    "You are checking codes that a language model gave to public documents on the governance of AI and physical AI.",
    "Work alone; do not confer with the other coder until both workbooks are complete.",
    "",
    "Sheet 'precision'. Each row is one principle that the model found in one source. Open the source (column link). Read the",
    "definition of the principle (sheet 'codebook'). If a quote is given, find it. In column 'supported' write: yes (the source",
    "states, requires, recommends or argues for the principle), partly (it touches the idea but does not put it forward), or",
    "no (it does not, or it argues against it, or the quote is not in the source). Add a comment where useful.",
    "",
    "Sheet 'blind_codes'. For each source in 'blind_sources', read the whole source first. Then fill column 'your_code' for",
    "every row of that source: for a family row, 1 if the source puts forward any principle of that family and 0 if not; for a",
    "principle row, 0 absent, 1 present (stated, required, recommended or argued for, even briefly), 2 emphasised (a headline",
    "principle, given its own section, repeated, or the basis of binding rules). A source that only reports someone else's",
    "principle scores 1 at most. A source that argues against a principle scores 0 for it.",
    "",
    "If a source cannot be opened or is not the document described, write 'unavailable' in the comment column and move on.",
]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tables", default="/home/user/work/tables"); ap.add_argument("--out", default="/home/user/work/validation")
    ap.add_argument("--seed", type=int, default=3)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); rng = np.random.default_rng(a.seed)
    S = load(a.tables, "closed"); D = S.docs; M = S.M; plus = S.sets["plus"]
    Q = pd.read_csv(os.path.join(a.tables, "pass2_quotes.csv")); Q = Q.drop_duplicates(["key", "id"]).set_index(["key", "id"]).quote
    cb = {p["id"]: p for p in S.cb["principles"]}
    title = D.title if "title" in D else pd.Series("", index=D.index)
    # precision sample
    rows = []
    for pid in S.ids:
        col = M.loc[plus, pid]
        two, one = col.index[col == 2].to_numpy(), col.index[col == 1].to_numpy()
        pick = list(rng.choice(two, min(3, len(two)), replace=False)) if len(two) else []
        need = 5 - len(pick)
        pick += list(rng.choice(one, min(need, len(one)), replace=False)) if len(one) else []
        if len(pick) < 5 and len(two) > 3:
            rest = [k for k in two if k not in pick]; pick += list(rng.choice(rest, min(5 - len(pick), len(rest)), replace=False))
        for k in pick:
            rows.append({"principle": pid, "name": S.name[pid], "definition": cb[pid]["definition"], "source": k, "title": title.get(k, ""),
                         "link": D.link.get(k, ""), "language": D.language.get(k, ""), "model_code": int(M.at[k, pid]),
                         "quote": Q.get((k, pid), ""), "supported": "", "comment": ""})
    prec = pd.DataFrame(rows).sample(frac=1, random_state=a.seed).reset_index(drop=True); prec.insert(0, "item", [f"A{i + 1:04d}" for i in range(len(prec))])
    # blind sample
    chosen = []
    for v, k in BLIND.items():
        pool = D.index[plus & (D.voice == v)]
        phys = [x for x in pool if D.physical[x]]; gen = [x for x in pool if not D.physical[x]]
        a_, b_ = min(len(phys), k // 2), 0
        b_ = min(len(gen), k - a_); a_ = min(len(phys), k - b_)
        got = list(rng.choice(phys, a_, replace=False)) + list(rng.choice(gen, b_, replace=False))
        non_en = [x for x in pool if D.language[x] != "en" and x not in got]
        want = max(0, int(np.ceil(k / 4)) - sum(D.language[x] != "en" for x in got))
        for x in list(rng.choice(non_en, min(want, len(non_en)), replace=False)) if non_en else []:
            en = [y for y in got if D.language[y] == "en" and D.physical[y] == D.physical[x]] or [y for y in got if D.language[y] == "en"]
            if en: got[got.index(en[0])] = x
        chosen += got
    fams = [f["id"] for f in S.cb["families"]]
    src = pd.DataFrame({"source": chosen, "title": [title.get(k, "") for k in chosen], "link": [D.link.get(k, "") for k in chosen],
                        "language": [D.language.get(k, "") for k in chosen], "comment": ""})
    src.insert(0, "n", range(1, len(src) + 1))
    code_rows, key_rows = [], []
    for i, k in enumerate(chosen, 1):
        for f in fams:
            ids = [p for p in S.ids if S.family[p] == f]
            code_rows.append({"n": i, "source": k, "level": "family", "id": f, "name": S.fam_name[f], "definition": "", "your_code": "", "comment": ""})
            key_rows.append({"source": k, "level": "family", "id": f, "model_code": int((M.loc[k, ids] > 0).any())})
        for f in rng.choice(fams, 4, replace=False):
            for p in [p for p in S.ids if S.family[p] == f]:
                code_rows.append({"n": i, "source": k, "level": "principle", "id": p, "name": S.name[p], "definition": cb[p]["definition"],
                                  "your_code": "", "comment": ""})
                key_rows.append({"source": k, "level": "principle", "id": p, "model_code": int(M.at[k, p])})
    codes = pd.DataFrame(code_rows)
    book = pd.DataFrame([{"id": p, "family": S.fam_name[S.family[p]], "name": S.name[p], "definition": cb[p]["definition"],
                          "typical forms": cb[p].get("includes", ""), "not this code": cb[p].get("excludes", "")} for p in S.ids])
    for coder in "AB":
        with pd.ExcelWriter(os.path.join(a.out, f"validation_coder_{coder}.xlsx")) as w:
            pd.DataFrame({"instructions": INSTR}).to_excel(w, sheet_name="instructions", index=False)
            book.to_excel(w, sheet_name="codebook", index=False); prec.drop(columns=["model_code"]).to_excel(w, sheet_name="precision", index=False)
            src.to_excel(w, sheet_name="blind_sources", index=False); codes.to_excel(w, sheet_name="blind_codes", index=False)
    pd.concat([pd.DataFrame(key_rows), prec[["item", "source", "principle", "model_code"]].rename(columns={"principle": "id"}).assign(level="precision")]) \
        .to_csv(os.path.join(a.out, "answer_key.csv"), index=False)
    meta = {"cells": int(len(prec)), "sources": int(len(src)), "blind_rows": int(len(codes)),
            "blind_by_voice": D.voice.reindex(chosen).value_counts().to_dict(), "blind_physical": int(D.physical.reindex(chosen).sum()),
            "blind_non_english": int((D.language.reindex(chosen) != "en").sum())}
    json.dump(meta, open(os.path.join(a.out, "kit_meta.json"), "w"), indent=1); print(meta)


if __name__ == "__main__":
    main()
