"""Stage 6: audit the lists with a stronger reader.

Usage: python3 -I s6_audit.py sample <work_dir> [--seed 11]
       (then read each <work_dir>/audit/*.jsonl sample with s3_read.py: the precision and
        recall_OUT samples with the stronger model and --wide, recall_C with the stronger
        model, recall_nosignal with the two first readers)
       python3 -I s6_audit.py score <work_dir> > audit.json

sample draws, from the assembled lists (<work_dir>/out/final.pkl):
  precision_A      100 list-A documents (60 on which the first two readers agreed, 40 not)
  recall_OUT       150 texts that were read and judged OUT, by catalogued type
  recall_C          40 list-C documents (relevant but general)
  recall_nosignal  400 texts never sent to the readers: 150 with one or two physical-AI
                   terms, 150 with none whose listing was a general instrument, 100 others
score reports, per sample, how the stronger reader's verdicts compare, and scales the
recall samples to their strata. Counts only: no titles or links.
"""
import json, os, sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pa_common as pc  # noqa: E402
import s4_decide as s4  # noqa: E402


def sample(W, seed):
    R = pd.read_pickle(f"{W}/out/final.pkl")
    F = pd.read_pickle(f"{W}/run3/features.pkl").set_index("key", drop=False)
    M = pd.read_pickle(f"{W}/read/main.pkl").set_index("key")
    os.makedirs(f"{W}/audit", exist_ok=True)

    def item(k, text_path=None, source=""):
        r = F.loc[k]
        return {"key": k, "link": r.link, "title": r.title, "issuer": r.issuer, "type": r.type,
                "region": r.regions_all, "text_path": text_path or f"{W}/fetch2/texts/{k}.txt.gz",
                "text_source": source}

    def write(name, items):
        with open(f"{W}/audit/{name}.jsonl", "w") as f:
            for x in items:
                f.write(json.dumps(x, ensure_ascii=False, default=str) + "\n")

    def from_list(df):
        return [item(k, r.text_path, "" if r.read_from == "the link itself" else str(r.read_from))
                for k, r in df.iterrows()]

    A = R[(R.list == "A") & (R.same_document_as == "")]
    two = A.basis == "2 of 2 readers"
    pa = pd.concat([A[two].sample(60, random_state=seed), A[~two].sample(min(40, (~two).sum()), random_state=seed)])
    write("precision_A", from_list(pa))
    pa[["key", "basis"]].to_csv(f"{W}/audit/precision_A_strata.csv", index=False)

    O = M[M.verdict == "OUT"].join(F[["type", "has_text"]])
    O = O[O.has_text]
    rows = []
    for t, n in {"Government": 50, "International body": 30, "PDF, issuer to confirm": 25, "Unclear": 10,
                 "Research paper": 35}.items():
        X = O[O.type == t]
        rows.append(X.sample(min(n, len(X)), random_state=seed).assign(stratum=t, stratum_size=len(X)))
    ob = pd.concat(rows)
    write("recall_OUT", [item(k) for k in ob.index])
    ob[["stratum", "stratum_size", "basis"]].to_csv(f"{W}/audit/recall_OUT_strata.csv")

    C = R[(R.list == "C") & (R.same_document_as == "")].sample(40, random_state=seed)
    write("recall_C", from_list(C))

    N = F[F.route == "no_signal"]
    zero = N.x_n_strong.fillna(0) == 0
    rows = []
    for X, n, name in ((N[N.x_n_strong.between(1, 2)], 150, "1-2 terms"),
                       (N[zero & (N.tri_pa == "possible")], 150, "0 terms, listing: possible"),
                       (N[zero & (N.tri_pa != "possible")], 100, "0 terms, listing: unlikely")):
        rows.append(X.sample(n, random_state=seed).assign(stratum=name, stratum_size=len(X)))
    ns = pd.concat(rows)
    write("recall_nosignal", [item(k) for k in ns.index])
    ns[["stratum", "stratum_size"]].to_csv(f"{W}/audit/recall_nosignal_strata.csv")


def score(W):
    def verdicts(name):
        return {k: s4.verdict(r) for k, r in pc.load_answers(f"{W}/audit/{name}.jsonl").items()}

    out = {}
    v = verdicts("precision_A_sonnet")
    st = pd.read_csv(f"{W}/audit/precision_A_strata.csv").set_index("key")
    st["v"] = st.index.map(v)
    out["precision_list_A_before_arbitration"] = {
        b: {"sampled": int(len(g)), **{x: int(n) for x, n in g.v.value_counts().items()}}
        for b, g in st.groupby("basis")}
    v = verdicts("recall_OUT_sonnet")
    so = pd.read_csv(f"{W}/audit/recall_OUT_strata.csv").set_index("key")
    so["v"] = so.index.map(v)
    out["recall_among_texts_judged_OUT"] = {
        "sampled": int(len(so)), **{x: int(n) for x, n in so.v.value_counts().items()},
        "by_first_basis": {b: {x: int(n) for x, n in g.v.value_counts().items()} for b, g in so.groupby("basis")},
        "estimated_list_A_documents_among_all_OUT": round(sum(
            (g.v == "IN").mean() * g.stratum_size.iloc[0] for _, g in so.groupby("stratum")))}
    v = verdicts("recall_C_sonnet")
    out["list_C_sample"] = {"sampled": len(v), **{x: int(n) for x, n in pd.Series(v).value_counts().items()}}
    a, b = verdicts("recall_nosignal_luna"), verdicts("recall_nosignal_haiku")
    sn = pd.read_csv(f"{W}/audit/recall_nosignal_strata.csv").set_index("key")
    sn["either_not_out"] = [(a.get(k) != "OUT") or (b.get(k) != "OUT") for k in sn.index]
    strong = verdicts("nosignal_pos_sonnet") if os.path.exists(f"{W}/audit/nosignal_pos_sonnet.jsonl") else {}
    sn["strong_in"] = [strong.get(k) == "IN" for k in sn.index]
    out["recall_among_texts_never_sent_to_readers"] = {
        s: {"sampled": int(len(g)), "stratum_size": int(g.stratum_size.iloc[0]),
            "flagged_by_either_first_reader": int(g.either_not_out.sum()),
            "list_A_by_stronger_reader": int(g.strong_in.sum())} for s, g in sn.groupby("stratum")}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "sample":
        sample(sys.argv[2], int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 11)
    else:
        score(sys.argv[2])
