#!/usr/bin/env python3
"""What each voice adds: principles by fine-grained voice block, against the establishment voices.

    python3 37_voice_adds.py [--layer closed|open] [--tables DIR]

The voice analyses of 21_groups.py use fifteen kinds of voice. This script cuts finer where the supplementary documents
allow it (labor, faith, Indigenous organisations, Global South civil society, Global South regional bodies, and the
advocacy and practitioner subgroups with at least five documents) and compares every block with the "establishment":
main-corpus sources from governments, regulators, intergovernmental bodies, standards bodies, industry and academia.
All shares are among normative sources (sources that express at least one principle in the chosen layer).

For each block and principle: n, k, share (Wilson interval), the establishment share, the difference in points, the
ratio, Fisher exact p and Benjamini-Hochberg q across principles. Then:
  * for each block its most frequent principles and its most distinctive ones (largest differences from the
    establishment among principles stated by at least 3 sources and 10% of the block);
  * "carried" principles: for each principle the share of all sources expressing it (main corpus plus supplement) that
    are thin-voice sources, and the principles that thin voices state at five times the establishment rate or more;
  * what the establishment states that each block does not (largest negative differences).
The supplement was collected on purpose: its shares describe the documents collected and are not prevalence
estimates. Writes to results/<layer>/voice_adds/: blocks.csv, block_principles.csv, carried.csv and
voice_adds_summary.md. Aggregates only.
"""
import argparse, os
import numpy as np, pandas as pd
from scipy import stats
from analysis_common import load, wilson, bh, RESULTS

EST = ["government", "regulator", "intergovernmental", "standards body", "industry", "academia"]
ADV = ["Humanitarian and peace", "Patients and health professions", "Disability", "Professional and practitioner bodies", "Consumers",
       "Road and public-space safety", "Children", "Older persons"]


def blocks(S):
    D = S.docs; plus = S.sets["plus_normative"]; main = S.sets["normative"]
    sup = D.is_supplement & plus
    b = {"establishment": main & D.voice.isin(EST)}
    for v in EST: b[v] = main & (D.voice == v)
    b["think tank"] = main & (D.voice == "think tank")
    b["civil society (main corpus)"] = main & (D.voice == "civil society") & ~D.is_supplement
    b["labor"] = plus & (D.voice == "labor")
    b["faith"] = plus & (D.voice == "faith")
    b["Indigenous organisations"] = plus & (D.voice == "indigenous")
    b["Global South civil society"] = sup & D.subgroup.astype(str).str.startswith("Civil society:")
    b["Global South regional bodies"] = sup & D.subgroup.astype(str).str.startswith("Regional intergovernmental")
    for a in ADV: b["advocacy: " + a.lower()] = sup & (D.subgroup == a)
    b["all thin voices"] = plus & (D.voice.isin(["labor", "faith", "indigenous", "civil society", "professional body", "multistakeholder"]) | sup) \
        & ~D.voice.isin(EST)
    return b


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed", choices=["closed", "open"]); ap.add_argument("--tables", default="/home/user/work/tables")
    a = ap.parse_args()
    S = load(a.tables, a.layer); B = S.B; D = S.docs
    out = os.path.join(RESULTS, a.layer, "voice_adds"); os.makedirs(out, exist_ok=True)
    bl = blocks(S); est = bl["establishment"]; ne = int(est.sum()); ke = B[est].sum()
    rows, info = [], []
    for name, m in bl.items():
        n = int(m.sum())
        info.append({"block": name, "normative_sources": n, "physical_ai_central_or_relevant": int((m & D.physical).sum()),
                     "from_supplement": int((m & D.is_supplement).sum()), "mean_principles": round(float(B[m].sum(axis=1).mean()), 2) if n else np.nan})
        if n < 5 or name == "establishment": continue
        k = B[m].sum(); p, lo, hi = wilson(k.values, n)
        other_k, other_n = (ke, ne) if name not in EST else (B[est & ~m].sum(), int((est & ~m).sum()))
        pv = [stats.fisher_exact([[int(x), n - int(x)], [int(y), other_n - int(y)]])[1] for x, y in zip(k.values, other_k.values)]
        df = pd.DataFrame({"block": name, "principle": S.ids, "name": [S.name[i] for i in S.ids], "family": [S.family[i] for i in S.ids],
                           "n": n, "k": k.values.astype(int), "share": p, "low": lo, "high": hi, "est_share": other_k.values / max(other_n, 1),
                           "p": pv})
        df["diff_pp"] = 100 * (df.share - df.est_share); df["ratio"] = (df.share + 0.005) / (df.est_share + 0.005); df["q"] = bh(df.p.values)
        rows.append(df)
    R = pd.concat(rows); R.round(4).to_csv(os.path.join(out, "block_principles.csv"), index=False)
    pd.DataFrame(info).to_csv(os.path.join(out, "blocks.csv"), index=False)
    # carried principles
    plus = S.sets["plus_normative"]; thin = bl["all thin voices"]
    tot = B[plus].sum(); kt = B[thin].sum(); nt = int(thin.sum())
    C = pd.DataFrame({"principle": S.ids, "name": [S.name[i] for i in S.ids], "origin": [S.origin[i] for i in S.ids],
                      "sources_all": tot.values.astype(int), "sources_thin": kt.values.astype(int),
                      "share_of_sources_from_thin_voices": (kt / tot.clip(lower=1)).values, "thin_share": (kt / max(nt, 1)).values,
                      "est_share": (ke / max(ne, 1)).values})
    C["ratio"] = (C.thin_share + 0.005) / (C.est_share + 0.005)
    C.sort_values("ratio", ascending=False).round(4).to_csv(os.path.join(out, "carried.csv"), index=False)
    L = [f"# What each voice adds ({a.layer} layer)\n",
         f"Establishment: {ne:,} normative main-corpus sources from governments, regulators, intergovernmental bodies, standards bodies, "
         f"industry and academia. Thin voices together: {nt:,} normative sources ({int((thin & D.is_supplement).sum())} from the supplement). "
         f"Thin-voice shares describe the documents collected; they are not prevalence estimates.\n",
         f"Share of the thin-voice sources of the whole set (main corpus plus supplement): {nt / max(int(plus.sum()), 1):.1%}.\n",
         "## Principles carried by thin voices\n", "Stated by thin voices at five times the establishment rate or more (at least 8 thin-voice sources):\n"]
    for r in C[(C.ratio >= 5) & (C.sources_thin >= 8)].sort_values("ratio", ascending=False).itertuples():
        L.append(f"- {r.name}: {r.thin_share:.0%} of thin-voice sources ({r.sources_thin}) against {r.est_share:.1%} of establishment sources; "
                 f"thin voices supply {r.share_of_sources_from_thin_voices:.0%} of all sources stating it.")
    L.append("\n## By block\n")
    for name in [b for b in bl if b not in EST and b != "establishment"]:
        df = R[R.block == name]
        if df.empty: continue
        n = int(df.n.iloc[0]); top = df.sort_values("k", ascending=False).head(10)
        dis = df[(df.k >= 3) & (df.share >= 0.10)].sort_values("diff_pp", ascending=False).head(10)
        low = df[df.est_share >= 0.08].sort_values("diff_pp").head(6)
        L.append(f"### {name} (n={n})\n")
        L.append("Most frequent: " + "; ".join(f"{r.name} {r.k} ({r.share:.0%})" for r in top.itertuples()) + ".\n")
        L.append("Most distinctive against the establishment: " + "; ".join(
            f"{r.name} {r.share:.0%} vs {r.est_share:.1%}{'' if r.q < 0.05 else ' (ns)'}" for r in dis.itertuples()) + ".\n")
        L.append("Least stated relative to the establishment: " + "; ".join(f"{r.name} {r.share:.0%} vs {r.est_share:.0%}" for r in low.itertuples()) + ".\n")
    L.append("## Establishment voices against each other\n")
    for name in EST:
        df = R[R.block == name]
        if df.empty: continue
        dis = df[(df.k >= 5)].sort_values("diff_pp", ascending=False).head(8)
        L.append(f"- **{name}** (n={int(df.n.iloc[0])}): " + "; ".join(f"{r.name} {r.share:.0%} vs {r.est_share:.0%}" for r in dis.itertuples()) + ".")
    open(os.path.join(out, "voice_adds_summary.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[:12]))


if __name__ == "__main__":
    main()
