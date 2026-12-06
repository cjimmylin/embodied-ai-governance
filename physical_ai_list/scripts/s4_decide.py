"""Stage 4: turn the readers' answers into one decision per source.

Usage: python3 -I s4_decide.py <items.jsonl> <out_prefix> <reader_A.jsonl> <reader_B.jsonl> [<reader_C.jsonl>]
                               [--tiebreak-items disagreements.jsonl]

Each reader's answer becomes a verdict:
  IN    the text is the document itself; physical AI is central or a substantial part;
        the source is an instrument, official guidance, governance analysis or a
        stakeholder position; it holds specific governance content about physical AI;
        and at least one quote the reader gave was found in the text
  THIN  on topic and of the right kind, but the text read is only a summary, abstract,
        landing page or catalogue record, or what it says about governing physical AI is
        general, or no quote could be verified
  OUT   everything else
Two readers that agree settle it. Where they differ, a third reader's verdict (if given)
decides by majority; three different verdicts give THIN. An IN or OUT reached only by
2 of 3 is the least certain outcome, so with --arbiter a stronger reader that is shown
more of the text has the final word on those. With --tiebreak-items the
sources on which the first two readers differ are written out for the third reader.
Writes <out_prefix>.pkl and <out_prefix>.csv, one row per source.
"""
import argparse, json, os, sys
from collections import Counter

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pa_common as pc  # noqa: E402

ROLE_OK = {"instrument", "official_guidance", "governance_analysis", "position"}
PA_OK = {"central", "relevant"}
FIELDS = ["text_kind", "matches_listing", "pa_relevance", "role", "pa_governance_content", "document_form",
          "legal_force", "issuer_type", "year", "confidence"]


def verdict(rec):
    a = rec.get("answer") or {}
    on_topic = a.get("pa_relevance") in PA_OK and a.get("role") in ROLE_OK
    if not on_topic or a.get("pa_governance_content") not in ("substantive", "some"):
        return "OUT"
    if a.get("text_kind") == "document" and a.get("pa_governance_content") == "substantive" \
            and any(rec.get("quotes_ok") or []):
        return "IN"
    return "THIN"


def as_list(x):
    if isinstance(x, list):
        return [str(v) for v in x if v]
    return [str(x)] if x else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("items"); ap.add_argument("out_prefix"); ap.add_argument("readers", nargs="+")
    ap.add_argument("--tiebreak-items")
    ap.add_argument("--arbiter", nargs="*", default=[],
                    help="answers of a stronger reader (given more of each text) for sources the three readers "
                         "split on; where it has read a source decided IN or OUT by 2 of 3, its verdict is final")
    a = ap.parse_args()
    arb = {}
    for p in a.arbiter:
        arb.update(pc.load_answers(p))
    items = [json.loads(l) for l in open(a.items) if l.strip()]
    reads = [pc.load_answers(p) for p in a.readers]
    names = [os.path.basename(p).replace("read_", "").replace(".jsonl", "") for p in a.readers]
    rows, tb = [], []
    for it in items:
        k = it["key"]
        rs = [(n, r[k]) for n, r in zip(names, reads) if k in r]
        if not rs:
            continue
        vs = [verdict(r) for _, r in rs]
        two = vs[:2]
        if len(rs) >= 2 and two[0] == two[1]:
            final, basis = two[0], "2 of 2 readers"
            used = rs[:2]
        elif len(rs) >= 3:
            c = Counter(vs).most_common()
            final = c[0][0] if c[0][1] >= 2 else "THIN"
            basis = f"{c[0][1]} of 3 readers" if c[0][1] >= 2 else "3 readers, 3 different verdicts"
            used = [x for x, v in zip(rs, vs) if v == final] or rs
        elif len(rs) == 2:
            final, basis, used = "UNDECIDED", "readers differ", rs
            tb.append(it)
        else:
            final, basis, used = vs[0], "1 reader only", rs
        if k in arb and basis == "2 of 3 readers" and final in ("IN", "OUT"):
            av = verdict(arb[k])
            used = (used + [("stronger", arb[k])]) if av == final else [("stronger", arb[k])]
            rs = rs + [("stronger", arb[k])]; vs = vs + [av]
            final, basis = av, ("2 of 3 readers, confirmed by the stronger reader" if av == final
                                else "readers split; decided by the stronger reader")
        row = {"key": k, "verdict": final, "basis": basis,
               "votes": "; ".join(f"{n}={v}" for (n, _), v in zip(rs, vs))}
        ans = [r.get("answer") or {} for _, r in used]
        for f in FIELDS:
            vals = [str(x.get(f)) for x in ans if x.get(f) not in (None, "")]
            row[f] = Counter(vals).most_common(1)[0][0] if vals else ""
        row["systems"] = "; ".join(sorted({s for x in ans for s in as_list(x.get("systems"))}))
        row["jurisdictions"] = "; ".join(sorted({s.upper() for x in ans for s in as_list(x.get("jurisdictions"))}))
        row["issuer_read"] = next((str(x.get("issuer")) for x in ans if x.get("issuer")), "")
        row["title_found"] = next((str(x.get("title_found")) for x in ans if x.get("title_found")), "")
        row["gist"] = next((str(x.get("gist")) for x in ans if x.get("gist")), "")
        q = []
        for _, r in used:
            for s, ok in zip(as_list((r.get("answer") or {}).get("evidence")), r.get("quotes_ok") or []):
                if ok and s not in q:
                    q.append(s)
        row["quotes"] = q[:3]
        row["n_quotes_verified"] = len(q)
        row["cited_instruments"] = sorted({s for x in ans for s in as_list(x.get("cited_instruments"))})
        row["text_source"] = it.get("text_source", "")
        row["text_path"] = it.get("text_path", "")
        rows.append(row)
    D = pd.DataFrame(rows)
    D.to_pickle(a.out_prefix + ".pkl")
    D.to_csv(a.out_prefix + ".csv", index=False)
    if a.tiebreak_items:
        with open(a.tiebreak_items, "w") as f:
            for it in tb:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")
    print(f"{len(D)} sources decided")
    print(D.verdict.value_counts().to_string())
    print(pd.crosstab(D.verdict, D.basis).to_string())


if __name__ == "__main__":
    main()
