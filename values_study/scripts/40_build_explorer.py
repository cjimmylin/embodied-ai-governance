"""Build the interactive document-by-principle explorer (a heatmap page) from the private tables.

    python3 40_build_explorer.py --tables /path/to/tables --out /path/to/explorer [--assign /path/to/assign.jsonl]

Reads the tables with analysis_common.load() and writes, to the output folder (which must stay outside the
repository, because it holds link-level data):

    index.html          copied from values_study/explorer/index.html (the template holds no data)
    meta.json           codebook, option lists, counts, similarity orders, quote-chunk boundaries
    docs.json           one lean record per source (short keys; categorical fields as indices into meta lists)
    matrix_closed.txt   one line per source in docs.json order: 128 characters 0/1/2; an empty line when the source
    matrix_open.txt     has no reading in that layer (the closed layer may cover only part of the sources)
    quotes_NN.json      per-source link, summary, closed-layer quotes and open-layer statements, split into chunks
                        of at most about 1.5 MB; the page loads a chunk when a source in it is opened

Sources kept: usable sources and the supplementary documents. Rerun whenever the tables change.
"""
import argparse, json, os, shutil, sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from analysis_common import load, VOICE_ORDER, PERIOD_ORDER  # noqa: E402

TEMPLATE = os.path.join(os.path.dirname(HERE), "explorer", "index.html")
CHUNK_BYTES = 1_400_000
UNKNOWN = "unknown"
INCOME_ORDER = ["High income", "Upper middle income", "Lower middle income", "Low income", "International"]
SALIENCE = ["core", "supporting", "mentioned"]


def pretty(s):
    s = str(s).strip()
    return s.replace("_", " ") if s else UNKNOWN


def ordered(values, preferred=None):
    """Option list: preferred order first, then the rest by frequency; 'unknown' last."""
    counts = pd.Series(values).value_counts()
    out = [v for v in (preferred or []) if v in counts.index]
    out += [v for v in counts.index if v not in out and v != UNKNOWN]
    if UNKNOWN in counts.index: out.append(UNKNOWN)
    return out


def split_list(s):
    return [x.strip() for x in str(s).split("|") if x.strip()]


def similarity_rank(M, have):
    """Cheap seriation: rows scaled to unit length, two-component truncated SVD, order by angle in that plane.

    Returns a rank per source (-1 where the source has no reading in the layer)."""
    rank = np.full(len(M), -1, dtype=np.int64)
    idx = np.flatnonzero(have)
    if len(idx) == 0: return rank
    B = (M[idx] > 0).astype(np.float64)
    norm = np.linalg.norm(B, axis=1); norm[norm == 0] = 1
    X = B / norm[:, None]
    try:
        U, s, _ = np.linalg.svd(X, full_matrices=False)
        u1, u2 = U[:, 0] * s[0], (U[:, 1] * s[1] if U.shape[1] > 1 else np.zeros(len(idx)))
        if u1.sum() < 0: u1 = -u1
        key = np.arctan2(u2, u1)
        key[B.sum(1) == 0] = np.inf  # empty rows last
    except np.linalg.LinAlgError:
        key = -B.sum(1)
    rank[idx[np.argsort(key, kind="stable")]] = np.arange(len(idx))
    return rank


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tables", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--assign", default=None, help="open-layer assignment file (default: ../assign/assign_v1.jsonl next to the tables)")
    a = ap.parse_args()
    assign_path = a.assign or os.path.join(os.path.dirname(os.path.abspath(a.tables)), "assign", "assign_v1.jsonl")
    out = os.path.abspath(a.out)
    repo = os.path.abspath(os.path.join(HERE, "..", ".."))
    if os.path.commonpath([out, repo]) == repo:
        sys.exit("refusing to write private data inside the repository: choose an output folder outside it")
    os.makedirs(out, exist_ok=True)

    S = load(a.tables, layer="closed")
    ids, D = S.ids, S.docs
    pindex = {p: i for i, p in enumerate(ids)}
    keep = D.usable | (D.set == "supplement")
    D = D[keep].copy()
    keys = list(D.index)
    n = len(keys)

    # matrices: read directly so a missing source stays missing (load() fills it with zeros)
    def read_matrix(layer):
        path = os.path.join(a.tables, f"matrix_{layer}.csv")
        if not os.path.exists(path): return np.zeros((n, len(ids)), np.int8), np.zeros(n, bool)
        M = pd.read_csv(path).drop_duplicates("key").set_index("key")
        have = np.asarray(D.index.isin(M.index))
        M = M.reindex(D.index)[ids].fillna(0).clip(0, 2).astype(np.int8).to_numpy()
        return M, have

    mats = {layer: read_matrix(layer) for layer in ("closed", "open")}
    for layer, (M, have) in mats.items():
        with open(os.path.join(out, f"matrix_{layer}.txt"), "w") as f:
            for row, h in zip(M, have):
                f.write(("".join("012"[v] for v in row) if h else "") + "\n")

    # option lists
    col = lambda c: D[c].astype(str).map(lambda s: s.strip() or UNKNOWN) if c in D else pd.Series(UNKNOWN, index=D.index)
    voice, region, income, period = col("voice"), col("wb_region"), col("income"), col("period")
    form, legal, stance = col("document_form"), col("legal_force"), col("stance")
    types = D.physical_ai_types.map(split_list) if "physical_ai_types" in D else pd.Series([[]] * n, index=D.index)
    sectors = D.sectors.map(split_list) if "sectors" in D else pd.Series([[]] * n, index=D.index)
    opts = {
        "voice": ordered(voice, VOICE_ORDER), "region": ordered(region), "income": ordered(income, INCOME_ORDER),
        "period": ordered(period, PERIOD_ORDER), "form": ordered(form), "legal": ordered(legal), "stance": ordered(stance),
        "type": ordered([t for ts in types for t in ts]), "sector": ordered([s for ss in sectors for s in ss]),
    }
    pos = {k: {v: i for i, v in enumerate(vs)} for k, vs in opts.items()}

    def text(r, *cols):
        for c in cols:
            v = str(r.get(c, "") or "").strip()
            if v and v.lower() != "nan": return v
        return ""

    is_supp = (D.set == "supplement").to_numpy()
    docs = []
    for j, (k, r) in enumerate(D.iterrows()):
        country = text(r, "country")
        if len(country) <= 3: country = text(r, "iso2", "country", "issuer_country_or_region")
        y = r.get("year")
        rec = {"t": text(r, "title_en", "title") or "(untitled)", "i": text(r, "issuer_names", "issuer").replace(" | ", "; "),
               "c": country, "y": int(y) if pd.notna(y) else None,
               "v": pos["voice"][voice[k]], "r": pos["region"][region[k]], "n": pos["income"][income[k]],
               "p": pos["period"][period[k]], "f": pos["form"][form[k]], "l": pos["legal"][legal[k]], "s": pos["stance"][stance[k]],
               "ph": int(bool(r.get("physical"))), "ty": [pos["type"][t] for t in types[k]], "se": [pos["sector"][s] for s in sectors[k]]}
        if is_supp[j]: rec["sp"] = 1
        docs.append(rec)
    with open(os.path.join(out, "docs.json"), "w", encoding="utf-8") as f:
        json.dump(docs, f, ensure_ascii=False, separators=(",", ":"))

    # quotes and statements per source
    row_of = {k: j for j, k in enumerate(keys)}
    closed_q = [[] for _ in range(n)]
    qpath = os.path.join(a.tables, "pass2_quotes.csv")
    if os.path.exists(qpath):
        Q = pd.read_csv(qpath, keep_default_na=False)
        for r in Q.itertuples(index=False):
            j = row_of.get(r.key); p = pindex.get(r.id)
            if j is None or p is None or not str(r.quote).strip(): continue
            closed_q[j].append([p, str(r.quote), int(str(r.quote_ok).lower() in ("true", "1"))])
    open_s = [[] for _ in range(n)]
    ppath = os.path.join(a.tables, "principles.csv")
    if os.path.exists(ppath):
        assign = {}
        if os.path.exists(assign_path):
            with open(assign_path) as f:
                for line in f:
                    line = line.strip()
                    if not line: continue
                    x = json.loads(line); assign[x["pid"]] = (x.get("code"), x.get("second"))
        P = pd.read_csv(ppath, keep_default_na=False, low_memory=False,
                        usecols=["pid", "key", "label", "statement", "quote", "salience", "quote_ok"])
        P = P[P.key.isin(row_of)]
        for r in P.itertuples(index=False):
            code, second = assign.get(r.pid, (None, None))
            sal = SALIENCE.index(r.salience) if r.salience in SALIENCE else 2
            open_s[row_of[r.key]].append([pindex.get(code, -1), pindex.get(second, -1), sal, str(r.label), str(r.statement),
                                          str(r.quote), int(str(r.quote_ok).lower() in ("true", "1"))])

    links = D.link.astype(str).tolist() if "link" in D else [""] * n
    summ = D.summary_en.astype(str).tolist() if "summary_en" in D else [""] * n
    for fn in os.listdir(out):
        if fn.startswith("quotes_") and fn.endswith(".json"): os.remove(os.path.join(out, fn))
    starts, buf, size = [], [], 0

    def flush():
        if not buf: return
        with open(os.path.join(out, f"quotes_{len(starts) - 1:02d}.json"), "w", encoding="utf-8") as f:
            f.write("[" + ",".join(buf) + "]")
    for j in range(n):
        s = json.dumps({"u": links[j], "s": summ[j], "c": closed_q[j], "o": open_s[j]}, ensure_ascii=False, separators=(",", ":"))
        b = len(s.encode("utf-8")) + 1
        if not buf or size + b > CHUNK_BYTES:
            flush(); starts.append(j); buf, size = [], 0
        buf.append(s); size += b
    flush()

    cb = S.cb
    meta = {
        "families": [{"id": f["id"], "name": S.fam_name[f["id"]], "description": f.get("description", "")} for f in cb["families"]],
        "principles": [dict({k: p.get(k, "") for k in ("id", "family", "definition", "includes", "excludes", "kind", "scope", "origin")},
                            name=S.name[p["id"]]) for p in cb["principles"]],
        "options": {k: [pretty(v) for v in vs] for k, vs in opts.items()},
        "counts": {"sources": n, "supplement": int(is_supp.sum()),
                   "closed": int(mats["closed"][1].sum()), "open": int(mats["open"][1].sum()),
                   "closed_quotes": int(sum(map(len, closed_q))), "open_statements": int(sum(map(len, open_s)))},
        "sim": {layer: similarity_rank(M, have).tolist() for layer, (M, have) in mats.items()},
        "chunks": starts,
        "built": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
    }
    with open(os.path.join(out, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, separators=(",", ":"))
    shutil.copyfile(TEMPLATE, os.path.join(out, "index.html"))
    print(f"{n} sources ({meta['counts']['supplement']} supplementary); closed readings {meta['counts']['closed']}, "
          f"open readings {meta['counts']['open']}; {len(starts)} quote chunks -> {out}")


if __name__ == "__main__":
    main()
