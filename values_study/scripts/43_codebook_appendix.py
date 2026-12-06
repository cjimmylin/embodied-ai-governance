#!/usr/bin/env python3
"""Write the codebook as a readable appendix: paper/supplement_codebook.md.

    python3 43_codebook_appendix.py [--tables DIR]

For each of the 16 families: its description, then one entry per principle with its definition, typical forms,
boundary against neighbouring codes, kind, scope, origin, the share of normative sources that express it in the
second reading (all, physical AI, general AI) and, where the reliability file is present, the agreement between the
small and the mid-sized model. Only aggregates are written.
"""
import argparse, os
import pandas as pd
from analysis_common import load, STUDY, display

SCOPE = {"general": "general", "physical_ai_specific": "specific to physical AI", "both": "general, with a physical-AI form"}
ORIGIN = {"common": "found across the corpus", "thin_voice": "found mainly in thin voices", "minority_view": "a minority position kept distinct"}


def pct(x):
    x = 100 * float(x)
    return "0%" if x == 0 else (f"{x:.1f}%" if x < 9.95 else f"{x:.0f}%")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tables", default="/home/user/work/tables"); a = ap.parse_args()
    S = load(a.tables, "closed"); B = S.B; s = S.sets
    norm, phys, gen = s["normative"], s["normative"] & s["physical"], s["normative"] & s["general"]
    rel = {}
    rp = os.path.join(STUDY, "reliability_pass2_by_principle.csv")
    if os.path.exists(rp):
        R = pd.read_csv(rp); idc = [c for c in R.columns if c.lower() in ("id", "principle", "pid")][0]
        if "pair" in R: R = R[R.pair == R.pair.iloc[0]]          # the first pair listed: small against mid-sized model
        kc = [c for c in R.columns if "kappa" in c.lower()][0]; rel = dict(zip(R[idc], R[kc]))
    out = ["# Supplement C: the codebook", "",
           f"Version {S.cb['version']}: {len(S.ids)} principles in {len(S.cb['families'])} families. Shares are of the "
           f"{int(norm.sum()):,} main-corpus sources that express at least one principle in the second reading "
           f"({int(phys.sum()):,} on physical AI, {int(gen.sum()):,} on AI in general). Agreement is Cohen's kappa between the "
           "small and the mid-sized model on the reliability sample (present or absent).", ""]
    for f in S.cb["families"]:
        out += [f"## {f['id']} {display(f['name'])}", "", f.get("description", ""), ""]
        for p in [p for p in S.cb["principles"] if p["family"] == f["id"]]:
            i = p["id"]
            line = (f"Share of sources: {pct(B.loc[norm, i].mean())} (physical AI {pct(B.loc[phys, i].mean())}, "
                    f"general AI {pct(B.loc[gen, i].mean())}).")
            if i in rel and pd.notna(rel[i]): line += f" Agreement: {float(rel[i]):.2f}."
            out += [f"**{i} {display(p['name'])}.** {p['definition']}", ""]
            if p.get("includes"): out += [f"*Typical forms:* {p['includes'].rstrip('.')}.", ""]
            if p.get("excludes"): out += [f"*Not this code:* {p['excludes'].rstrip('.')}.", ""]
            out += [f"*Kind:* {p.get('kind', '').replace('_', ' ')}. *Scope:* {SCOPE.get(p.get('scope'), p.get('scope'))}. "
                    f"*Origin:* {ORIGIN.get(p.get('origin'), p.get('origin'))}. {line}", ""]
    path = os.path.join(STUDY, "paper", "supplement_codebook.md")
    open(path, "w", encoding="utf8").write("\n".join(out) + "\n")
    print("wrote", path, len(out), "lines")


if __name__ == "__main__":
    main()
