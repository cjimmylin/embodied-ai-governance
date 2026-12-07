#!/usr/bin/env python3
"""Second- and third-coder reliability of two first-pass labels: the statement mode (hardness) and the tension
classification (kind, sides, resolution).

Part 1, modes. Population: first-pass statements in main-corpus sources that carry a codebook principle (the base of
the hardness index in 32_operationalisation.py). A stratified sample of 800 (seed 52): 150 for each prescriptive mode
(binding obligation, commitment, recommendation, value statement) and 200 for the other modes (analysis, critique,
reported) in proportion to their population counts; every mode stratum is split half physical-AI, half general-AI
sources. Each statement is re-coded without its original mode, from its label, statement, quote, a window of about
1,500 characters on each side of the quote in the cleaned source text (when the quote can be located), and the title,
issuer type, document form and legal force recorded by the first pass. The mode definitions are read verbatim from
codebook_pass1.md. Re-coders: claude-sonnet-5-5 on all 800; claude-opus-5-5 on a random 250 of them (seed 53).

Part 2, tensions. Population: classified tensions of main-corpus sources (coded/tensions.jsonl, written by
12_code_tensions_gaps.py with claude-haiku-5-5). A sample of 500 (seed 54) stratified by the original resolution class,
at least 60 per class, the rest in proportion. The prompt, schema and batch format of 12_code_tensions_gaps.py are
taken from that script itself (its code up to the coding loop is executed, so the prompt is byte-identical), in
batches of 25. Re-coders: claude-sonnet-5-5 on all 500; claude-opus-5-5 on a random 200 (seed 55).

Analysis. Cohen's kappa with stratified bootstrap 95% intervals (2,000 resamples within the sampling strata), unweighted
on the sample and weighted back to the population (weight = population count / sample count of the stratum). Hardness
and the tension headline shares are recomputed under each coder with the weights.

Usage (resumable; every model output is appended per item, so a rerun continues):
    python3 52_reliability_modes_tensions.py sample
    python3 52_reliability_modes_tensions.py code [--workers 6]
    python3 52_reliability_modes_tensions.py analyze
    python3 52_reliability_modes_tensions.py all

Per-item files (samples, model inputs and outputs) go to /home/user/work/relmt/ (outside the repository). Only
aggregate tables and SUMMARY.md are written to values_study/results/reliability_modes_tensions/.
"""
import argparse, gzip, json, os, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from analysis_common import load, RESULTS  # noqa: E402
from llm import call  # noqa: E402

STUDY = os.path.dirname(HERE)
WORK = "/home/user/work"
TABLES = os.path.join(WORK, "tables")
PRIV = os.path.join(WORK, "relmt")
OUT = os.path.join(RESULTS, "reliability_modes_tensions")
CODEBOOK = os.path.join(STUDY, "codebook_unified.json")
TENS_ORIG = os.path.join(WORK, "coded", "tensions.jsonl")
ASSIGN = os.path.join(WORK, "assign", "assign_v1.jsonl")
SONNET, OPUS = "claude-sonnet-5-5", "claude-opus-5-5"
MODES = ["binding_obligation", "commitment", "recommendation", "value_statement", "analysis", "critique", "reported"]
PRESC = MODES[:4]
RES = ["first_prevails", "second_prevails", "balanced_or_conditional", "left_open"]
RES3 = {"balanced_or_conditional": "balance_or_condition", "first_prevails": "one_side_prevails", "second_prevails": "one_side_prevails",
        "left_open": "left_open"}
KINDS = ["value_conflict", "engineering_tradeoff", "other"]
N_MODES, N_OPUS_MODES, N_TENS, N_OPUS_TENS = 800, 250, 500, 200
WIN = 1500
NBOOT = 2000

# ----------------------------------------------------------------------------- prompts
def mode_definitions():
    """The mode block of the first-pass codebook, verbatim (from '  - **`mode`**' up to the '  - **`kind`**' line)."""
    t = open(os.path.join(STUDY, "codebook_pass1.md")).read().splitlines()
    i = next(k for k, l in enumerate(t) if l.startswith("  - **`mode`**"))
    j = next(k for k, l in enumerate(t) if l.startswith("  - **`kind`**"))
    return "\n".join(t[i:j])


MODE_SYSTEM = ("You are an expert annotator for a research study of the values and principles in the governance of AI and physical AI "
               "(robots, autonomous vehicles, drones), combining expertise in AI governance, law, ethics and social science. "
               "A first reading of a source extracted the principle shown below, with a verbatim quote and, where available, the passage "
               "around the quote. Decide how the source puts this principle forward, using the codebook definition below exactly. "
               "Output only the JSON object required by the schema.\n\n" + mode_definitions())
MODE_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["mode"], "properties": {"mode": {"type": "string", "enum": MODES}}}


def tension_prompt():
    """Execute 12_code_tensions_gaps.py up to its coding loop to obtain SYSTEM, SCHEMA and the item text function unchanged."""
    src = open(os.path.join(HERE, "12_code_tensions_gaps.py")).read()
    cut = src.index('T["row"] = range(len(T))')
    ns = {"__file__": os.path.join(HERE, "12_code_tensions_gaps.py"), "__name__": "code12"}
    argv = sys.argv
    sys.argv = ["12_code_tensions_gaps.py", "tensions", TABLES, CODEBOOK, os.devnull]
    try: exec(compile(src[:cut], "12_code_tensions_gaps.py", "exec"), ns)
    finally: sys.argv = argv
    return ns["SYSTEM"], ns["SCHEMA"], ns["text"], ns["T"]


# ----------------------------------------------------------------------------- source text (as 03_annotate.py cleans it)
CJK = re.compile(r"[぀-ヿ㐀-鿿가-힯]")
def clean_text(t):  # copied from 03_annotate.py
    t = re.sub(r"data:[a-z]+/[a-z0-9.+-]+;base64,[A-Za-z0-9+/=]+", "", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"<[^>]{1,200}>", "", t)
    out = []
    for ln in t.splitlines():
        l = ln.strip()
        if not l: out.append(""); continue
        if CJK.search(l) or re.search(r"[。：；、」』）]$", l): out.append(l); continue
        if len(l.split()) <= 4 and len(out) < 400 and not re.search(r"[.:;]$", l) and not l.startswith("#") and not re.search(r"\d", l) and not (l.isupper() and len(l) > 5): continue
        out.append(l)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out))
MOJI = re.compile(r"[Â-ï][\u0080-¿]")
def fix_mojibake(t):  # copied from 03_annotate.py
    if len(MOJI.findall(t)) < 50: return t
    b = bytearray()
    for ch in t:
        o = ord(ch); b += bytes([o]) if o < 256 else ch.encode("utf8")
    return b.decode("utf8", errors="replace")


TRANS = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-", " ": " ", "…": "..."})
def normalise(t):
    """Lower case, unified quotes and dashes, whitespace collapsed, with a map from each kept character to its offset."""
    chars, idx, prev_space = [], [], True
    for i, ch in enumerate(t.translate(TRANS).lower()):
        if ch.isspace() or ch in "*#_|>`":
            if not prev_space: chars.append(" "); idx.append(i)
            prev_space = True; continue
        chars.append(ch); idx.append(i); prev_space = False
    return "".join(chars), idx


def locate(text, quote):
    """(start, end, how) of the quote in text, or None. Tries the whole quote, then its first, last and middle 60 characters."""
    if not text or not quote: return None
    nt, it = normalise(text); nq, _ = normalise(quote); nq = nq.strip(" .\"'")
    if len(nq) < 15: return None
    p = nt.find(nq)
    if p >= 0: return it[p], it[p + len(nq) - 1] + 1, "whole"
    for how, frag in (("start", nq[:60]), ("end", nq[-60:]), ("middle", nq[len(nq) // 2 - 30:len(nq) // 2 + 30])):
        if len(frag) >= 40:
            p = nt.find(frag)
            if p >= 0:
                s = it[p]; e = min(len(text), s + len(quote)) if how != "end" else it[p + len(frag) - 1] + 1
                if how == "end": s = max(0, e - len(quote))
                if how == "middle": s = max(0, s - len(quote) // 2); e = min(len(text), s + len(quote))
                return s, e, how
    return None


# ----------------------------------------------------------------------------- populations and samples
def populations():
    S = load(TABLES, "closed"); D = S.docs; main = S.sets["main"]
    P = pd.read_csv(os.path.join(TABLES, "principles.csv"), keep_default_na=False)
    A = pd.DataFrame([json.loads(l) for l in open(ASSIGN)]).drop_duplicates("pid", keep="last")
    P = P.merge(A[["pid", "code"]], on="pid"); P = P[P.code.isin(S.ids) & P.key.isin(D.index[main])].copy()
    P["physical"] = D.physical.reindex(P.key).values.astype(bool)
    T = pd.DataFrame([json.loads(l) for l in open(TENS_ORIG)]).drop_duplicates("row", keep="last")
    T = T[T.key.isin(D.index[main])].copy()
    T["physical"] = D.physical.reindex(T.key).values.astype(bool)
    return S, P, T


def allocate(counts, total, floor):
    """Integer allocation with a floor per class and the rest in proportion to population counts (largest remainder)."""
    alloc = {k: 0 for k in counts}
    fixed = {k: floor for k in counts if counts[k] * total / sum(counts.values()) < floor}
    rest = {k: v for k, v in counts.items() if k not in fixed}
    left = total - sum(fixed.values()); raw = {k: left * v / sum(rest.values()) for k, v in rest.items()}
    alloc.update(fixed); alloc.update({k: int(np.floor(v)) for k, v in raw.items()})
    for k in sorted(raw, key=lambda k: raw[k] - np.floor(raw[k]), reverse=True)[:total - sum(alloc.values())]: alloc[k] += 1
    return alloc


def do_sample():
    os.makedirs(PRIV, exist_ok=True)
    S, P, T = populations()
    # --- modes
    rng = np.random.default_rng(52)
    other = P[~P["mode"].isin(PRESC)]["mode"].value_counts().to_dict()
    alloc = {m: 150 for m in PRESC}; alloc.update(allocate(other, N_MODES - 600, 1))
    parts = []
    for m, n in alloc.items():
        for phys, nn in ((True, n // 2 + n % 2), (False, n // 2)):
            pool = P[(P["mode"] == m) & (P.physical == phys)]
            parts.append(pool.iloc[rng.choice(len(pool), nn, replace=False)])
    SM = pd.concat(parts)
    SM["stratum"] = SM["mode"] + "|" + np.where(SM.physical, "physical", "general")
    popn = P.assign(stratum=P["mode"] + "|" + np.where(P.physical, "physical", "general")).stratum.value_counts()
    SM["pop_n"] = SM.stratum.map(popn).values
    SM = SM.sample(frac=1, random_state=52).reset_index(drop=True)
    SM["item"] = [f"m{i:04d}" for i in range(len(SM))]
    op = np.random.default_rng(53).choice(len(SM), N_OPUS_MODES, replace=False)
    SM["opus"] = SM.index.isin(op)
    # model inputs
    D = S.docs
    C = pd.read_csv(os.path.join(WORK, "corpus", "corpus.csv"), usecols=["key", "text_path"], keep_default_na=False).set_index("key")
    cache, rows = {}, []
    for r in SM.itertuples():
        tp = C.text_path.get(r.key, "")
        tp = tp if os.path.isabs(tp) else os.path.join(WORK, tp)
        if r.key not in cache:
            try:
                with gzip.open(tp, "rt", encoding="utf8", errors="replace") as f: cache[r.key] = clean_text(fix_mojibake(f.read().replace("\x00", "")))
            except Exception: cache[r.key] = ""
        text = cache[r.key]; loc = locate(text, r.quote)
        d = D.loc[r.key]
        head = ("SOURCE (as recorded by the first reading)\n" f"title: {d.title_en}\nissuer type: {d.issuer_type}\n"
                f"document form: {d.document_form}\nlegal force: {d.legal_force}\n\n"
                f"PRINCIPLE\nlabel: {r.label}\nstatement: {r.statement}\nquote: {r.quote}\n\n")
        if loc:
            s, e, how = loc; a0, b0 = max(0, s - WIN), min(len(text), e + WIN)
            ctx = ("..." if a0 > 0 else "") + text[a0:s] + "[[QUOTE START]]" + text[s:e] + "[[QUOTE END]]" + text[e:b0] + ("..." if b0 < len(text) else "")
            body = "PASSAGE AROUND THE QUOTE IN THE SOURCE TEXT (the quoted passage is marked)\n" + ctx
        else:
            how = "not_located"
            body = "PASSAGE AROUND THE QUOTE: not available (the quote could not be located in the saved source text); judge from the quote."
        rows.append({"item": r.item, "located": how, "input": head + body})
    I = pd.DataFrame(rows)
    SM = SM.merge(I[["item", "located"]], on="item")
    SM.to_csv(os.path.join(PRIV, "modes_sample.csv"), index=False)
    with open(os.path.join(PRIV, "modes_inputs.jsonl"), "w") as fh:
        for r in rows: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    # --- tensions
    cls = T.resolution.value_counts().to_dict(); alloc_t = allocate(cls, N_TENS, 60)
    rng = np.random.default_rng(54); parts = []
    for c, n in alloc_t.items():
        pool = T[T.resolution == c]; parts.append(pool.iloc[rng.choice(len(pool), n, replace=False)])
    ST = pd.concat(parts)
    ST["pop_n"] = ST.resolution.map(T.resolution.value_counts()).values
    ST = ST.sample(frac=1, random_state=54).reset_index(drop=True)
    ST["item"] = [f"t{i:04d}" for i in range(len(ST))]
    ST["opus"] = ST.index.isin(np.random.default_rng(55).choice(len(ST), N_OPUS_TENS, replace=False))
    ST = ST.rename(columns={c: f"orig_{c}" for c in ("kind", "side_a", "side_b", "resolution")})
    ST.to_csv(os.path.join(PRIV, "tensions_sample.csv"), index=False)
    print("modes sample:", SM.stratum.value_counts().to_dict(), "| located:", SM.located.value_counts().to_dict())
    print("tensions sample:", ST.orig_resolution.value_counts().to_dict())


# ----------------------------------------------------------------------------- model calls
def done_items(path):
    return {json.loads(l)["item"] for l in open(path) if l.strip()} if os.path.exists(path) else set()


def code_modes(model, only_opus, workers):
    SM = pd.read_csv(os.path.join(PRIV, "modes_sample.csv"), keep_default_na=False)
    inputs = {json.loads(l)["item"]: json.loads(l)["input"] for l in open(os.path.join(PRIV, "modes_inputs.jsonl"))}
    items = list(SM.item[SM.opus.astype(str) == "True"]) if only_opus else list(SM.item)
    out = os.path.join(PRIV, f"modes_{model}.jsonl"); have = done_items(out)
    todo = [i for i in items if i not in have]
    print(f"modes {model}: {len(todo)} to code", flush=True)
    lock = threading.Lock()
    def one(it):
        so, log = call(model, MODE_SYSTEM, MODE_SCHEMA, inputs[it])
        if so and so.get("mode") in MODES:
            with lock, open(out, "a") as fh: fh.write(json.dumps({"item": it, "mode": so["mode"], "usage": log}) + "\n")
            return 1
        with lock, open(os.path.join(PRIV, "failures.jsonl"), "a") as fh: fh.write(json.dumps({"item": it, "model": model, "log": log}) + "\n")
        return 0
    n = 0
    with ThreadPoolExecutor(workers) as ex:
        for k, f in enumerate(as_completed([ex.submit(one, i) for i in todo])):
            n += f.result()
            if (k + 1) % 50 == 0: print(f"  [{k + 1}/{len(todo)}] ok {n}", flush=True)
    print(f"modes {model}: coded {n} of {len(todo)}", flush=True)


def code_tensions(model, only_opus, workers):
    SYSTEM, SCHEMA, text, T12 = tension_prompt()
    ST = pd.read_csv(os.path.join(PRIV, "tensions_sample.csv"), keep_default_na=False)
    if only_opus: ST = ST[ST.opus.astype(str) == "True"]
    out = os.path.join(PRIV, f"tensions_{model}.jsonl"); have = done_items(out)
    ST = ST[~ST.item.isin(have)]
    T12 = T12.reset_index(drop=True)
    print(f"tensions {model}: {len(ST)} to code", flush=True)
    lock = threading.Lock()
    batches = [ST.iloc[i:i + 25] for i in range(0, len(ST), 25)]
    def one(b):
        rows = list(T12.iloc[[int(r) for r in b.row]].itertuples())
        inp = "\n".join(f"{i + 1}. {text(r)[:600]}" for i, r in enumerate(rows))   # the batch format of 12_code_tensions_gaps.py
        so, log = call(model, SYSTEM, SCHEMA, inp)
        got = {x["n"]: x for x in (so or {}).get("items", [])}; n = 0
        with lock, open(out, "a") as fh:
            for i, it in enumerate(b.item):
                x = got.get(i + 1)
                if x: fh.write(json.dumps({"item": it, **{k: v for k, v in x.items() if k != "n"}}) + "\n"); n += 1
        return n
    n = 0
    with ThreadPoolExecutor(workers) as ex:
        for f in as_completed([ex.submit(one, b) for b in batches]): n += f.result()
    print(f"tensions {model}: coded {n} of {len(ST)}", flush=True)


def do_code(workers):
    code_tensions(SONNET, False, workers); code_tensions(OPUS, True, workers)
    code_modes(SONNET, False, workers); code_modes(OPUS, True, workers)
    # one retry pass for items that failed
    code_tensions(SONNET, False, workers); code_tensions(OPUS, True, workers)
    code_modes(SONNET, False, workers); code_modes(OPUS, True, workers)


# ----------------------------------------------------------------------------- statistics
def kappa(a, b, w=None):
    a, b = np.asarray(a, object), np.asarray(b, object)
    w = np.ones(len(a)) if w is None else np.asarray(w, float)
    if len(a) == 0: return np.nan
    labs = sorted(set(a) | set(b)); ix = {l: i for i, l in enumerate(labs)}
    C = np.zeros((len(labs), len(labs)))
    np.add.at(C, ([ix[x] for x in a], [ix[x] for x in b]), w)
    t = C.sum(); po = np.trace(C) / t; pe = (C.sum(1) * C.sum(0)).sum() / t ** 2
    return np.nan if pe >= 1 - 1e-12 else (po - pe) / (1 - pe)


def agree(a, b, w=None):
    a, b = np.asarray(a, object), np.asarray(b, object); w = np.ones(len(a)) if w is None else np.asarray(w, float)
    return np.nan if len(a) == 0 else float((w * (a == b)).sum() / w.sum())


def boot(fn, strata, nboot=NBOOT, seed=7):
    """Point estimate and percentile 95% interval of fn(index array), resampling items within strata."""
    strata = np.asarray(strata); groups = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    if not groups: return np.nan, np.nan, np.nan
    est = fn(np.arange(len(strata))); rng = np.random.default_rng(seed); vals = []
    for _ in range(nboot):
        idx = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups])
        v = fn(idx)
        vals.append(v)
    vals = np.array(vals, float)
    if np.ndim(est) == 0:
        v = vals[np.isfinite(vals)]
        return est, (np.percentile(v, 2.5) if len(v) else np.nan), (np.percentile(v, 97.5) if len(v) else np.nan)
    return est, np.nanpercentile(vals, 2.5, axis=0), np.nanpercentile(vals, 97.5, axis=0)


def weights(df, stratum_col):
    """Population count / sample count of the stratum, within the frame df."""
    return (df.pop_n / df.groupby(stratum_col)[stratum_col].transform("size")).values


def f2(x): return "" if pd.isna(x) else f"{x:.2f}"
def pc(x): return "" if pd.isna(x) else f"{100 * x:.1f}%"
def ci(e, l, h, f=f2): return f"{f(e)} [{f(l)}, {f(h)}]"


def md_table(df):
    cols = list(df.columns)
    L = ["| " + " | ".join(str(c) for c in cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    L += ["| " + " | ".join("" if (isinstance(v, float) and np.isnan(v)) else str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(L)


# ----------------------------------------------------------------------------- analysis, part 1
def read_codes(path, cols):
    if not os.path.exists(path): return pd.DataFrame(columns=["item"] + cols)
    return pd.DataFrame([json.loads(l) for l in open(path) if l.strip()]).drop_duplicates("item", keep="first")[["item"] + cols]


def analyze_modes(R):
    SM = pd.read_csv(os.path.join(PRIV, "modes_sample.csv"), keep_default_na=False)
    SM["physical"] = SM.physical.astype(str) == "True"; SM["opus"] = SM.opus.astype(str) == "True"
    SM = SM.rename(columns={"mode": "orig"})
    SM = SM.merge(read_codes(os.path.join(PRIV, f"modes_{SONNET}.jsonl"), ["mode"]).rename(columns={"mode": "sonnet"}), on="item", how="left")
    SM = SM.merge(read_codes(os.path.join(PRIV, f"modes_{OPUS}.jsonl"), ["mode"]).rename(columns={"mode": "opus_code"}), on="item", how="left")
    SM["has_context"] = SM.located != "not_located"
    popn = SM.drop_duplicates("stratum").set_index("stratum").pop_n
    # composition
    comp = pd.DataFrame({"population": popn}).join(SM.groupby("stratum").size().rename("sampled")).join(
        SM[SM.sonnet.notna()].groupby("stratum").size().rename(f"coded_{SONNET}")).join(
        SM[SM.opus & SM.opus_code.notna()].groupby("stratum").size().rename(f"coded_{OPUS}")).fillna(0).astype(int)
    comp = comp.reindex([f"{m}|{p}" for m in MODES for p in ("physical", "general")]).reset_index().rename(columns={"index": "stratum"})
    comp.to_csv(os.path.join(OUT, "modes_sample_composition.csv"), index=False); R["modes_comp"] = comp
    R["modes_n"] = {"sample": len(SM), "sonnet": int(SM.sonnet.notna().sum()), "opus": int((SM.opus & SM.opus_code.notna()).sum()),
                    "located": int(SM.has_context.sum()), "located_how": SM.located.value_counts().to_dict(),
                    "population": int(popn.sum())}
    pairs = [("original", "orig", SONNET, "sonnet", SM[SM.sonnet.notna()]),
             ("original", "orig", OPUS, "opus_code", SM[SM.opus & SM.opus_code.notna()]),
             (SONNET, "sonnet", OPUS, "opus_code", SM[SM.opus & SM.opus_code.notna() & SM.sonnet.notna()])]
    # confusion matrices
    conf = []
    for na, ca, nb, cb_, F in pairs:
        C = pd.crosstab(pd.Categorical(F[ca], MODES), pd.Categorical(F[cb_], MODES), dropna=False)
        C.index.name = None; C.columns.name = None
        C = C.reset_index().rename(columns={"index": f"{na} \\ {nb}"})
        C.to_csv(os.path.join(OUT, f"modes_confusion_{na}_vs_{nb}.csv".replace("claude-", "")), index=False)
        conf.append((na, nb, C))
    R["modes_conf"] = conf
    # agreement
    rows = []
    subsets = [("all", lambda F: F.index == F.index), ("physical-AI sources", lambda F: F.physical.values), ("general-AI sources", lambda F: ~F.physical.values),
               ("context window located", lambda F: F.has_context.values), ("quote not located", lambda F: ~F.has_context.values)]
    for na, ca, nb, cb_, F0 in pairs:
        for sname, sel in subsets:
            F = F0[sel(F0)].reset_index(drop=True)
            if len(F) < 10: continue
            w = weights(F, "stratum"); a, b = F[ca].values, F[cb_].values; st = F.stratum.values
            pa, pb = np.isin(a, PRESC), np.isin(b, PRESC)
            measures = [
                ("all seven modes", np.ones(len(F), bool), a, b),
                ("binding vs other prescriptive (both prescriptive)", pa & pb, a == "binding_obligation", b == "binding_obligation"),
                ("binding vs any other mode (unrestricted)", np.ones(len(F), bool), a == "binding_obligation", b == "binding_obligation"),
                ("prescriptive vs not", np.ones(len(F), bool), pa, pb)]
            for mname, keep, x, y in measures:
                def fk(idx, wt):
                    idx = idx[keep[idx]]; return kappa(x[idx], y[idx], None if wt is None else wt[idx])
                k_u = boot(lambda i: fk(i, None), st); k_w = boot(lambda i: fk(i, w), st)
                ag = boot(lambda i: agree(x[i[keep[i]]], y[i[keep[i]]], w[i[keep[i]]]), st)
                rows.append({"coder_a": na, "coder_b": nb, "subset": sname, "measure": mname, "n": int(keep.sum()),
                             "kappa": k_u[0], "kappa_lo": k_u[1], "kappa_hi": k_u[2],
                             "kappa_weighted": k_w[0], "kappa_weighted_lo": k_w[1], "kappa_weighted_hi": k_w[2],
                             "agreement_weighted": ag[0], "agreement_weighted_lo": ag[1], "agreement_weighted_hi": ag[2]})
    AG = pd.DataFrame(rows); AG.to_csv(os.path.join(OUT, "modes_agreement.csv"), index=False); R["modes_ag"] = AG
    # population mode distribution under each coder (weighted)
    dist = []
    for coder, col, F in (("original", "orig", SM[SM.sonnet.notna()]), (SONNET, "sonnet", SM[SM.sonnet.notna()]),
                          ("original (opus subsample)", "orig", SM[SM.opus & SM.opus_code.notna()]), (OPUS, "opus_code", SM[SM.opus & SM.opus_code.notna()])):
        F = F.reset_index(drop=True); w = weights(F, "stratum"); v = F[col].values
        for m in MODES:
            e = boot(lambda i: (w[i] * (v[i] == m)).sum() / w[i].sum(), F.stratum.values)
            dist.append({"coder": coder, "n": len(F), "mode": m, "weighted_share": e[0], "lo": e[1], "hi": e[2]})
    DI = pd.DataFrame(dist); DI.to_csv(os.path.join(OUT, "modes_weighted_distribution.csv"), index=False); R["modes_dist"] = DI
    # hardness by coder, physical vs general
    hrows = []
    def hard_fn(v, w, phys):
        def f(i):
            out = []
            for sel in (np.ones(len(i), bool), phys[i], ~phys[i]):
                ii = i[sel]; den = (w[ii] * np.isin(v[ii], PRESC)).sum(); num = (w[ii] * (v[ii] == "binding_obligation")).sum()
                out.append(num / den if den > 0 else np.nan)
            return np.array(out + [out[1] - out[2], out[1] / out[2] if out[2] > 0 else np.nan])
        return f
    for frame, F0, coders in (("sample of 800", SM[SM.sonnet.notna()], [("original", "orig"), (SONNET, "sonnet")]),
                              ("opus subsample", SM[SM.opus & SM.opus_code.notna() & SM.sonnet.notna()], [("original", "orig"), (SONNET, "sonnet"), (OPUS, "opus_code")])):
        F = F0.reset_index(drop=True); w = weights(F, "stratum"); phys = F.physical.values
        for coder, col in coders:
            v = F[col].values; e, lo, hi = boot(hard_fn(v, w, phys), F.stratum.values)
            nb = [(np.isin(v, PRESC) & s).sum() for s in (np.ones(len(F), bool), phys, ~phys)]
            for j, lab in enumerate(["all", "physical-AI", "general-AI", "difference physical minus general (points)", "ratio physical / general"]):
                hrows.append({"frame": frame, "coder": coder, "quantity": lab, "estimate": e[j], "lo": lo[j], "hi": hi[j],
                              "n_prescriptive_in_sample": nb[j] if j < 3 else np.nan})
    HA = pd.DataFrame(hrows); HA.to_csv(os.path.join(OUT, "modes_hardness_by_coder.csv"), index=False); R["modes_hard"] = HA
    # population hardness from the full table, for reference
    S, P, _ = populations()
    R["hard_pop"] = {lab: (P[m]["mode"] == "binding_obligation").sum() / P[m]["mode"].isin(PRESC).sum()
                     for lab, m in (("all", P.index == P.index), ("physical-AI", P.physical.values), ("general-AI", ~P.physical.values))}
    return SM


# ----------------------------------------------------------------------------- analysis, part 2
def analyze_tensions(R, S):
    ST = pd.read_csv(os.path.join(PRIV, "tensions_sample.csv"), keep_default_na=False)
    ST["opus"] = ST.opus.astype(str) == "True"
    cols = ["kind", "side_a", "side_b", "resolution"]
    for tag, model in (("son", SONNET), ("opu", OPUS)):
        X = read_codes(os.path.join(PRIV, f"tensions_{model}.jsonl"), cols).rename(columns={c: f"{tag}_{c}" for c in cols})
        ST = ST.merge(X, on="item", how="left")
    fam = lambda s: S.family.get(s, "other")
    for t in ("orig", "son", "opu"):
        ST[f"{t}_res3"] = ST[f"{t}_resolution"].map(RES3)
        ST[f"{t}_fam_a"] = ST[f"{t}_side_a"].map(fam); ST[f"{t}_fam_b"] = ST[f"{t}_side_b"].map(fam)
        ST[f"{t}_vc"] = ST[f"{t}_kind"] == "value_conflict"
    popn = ST.drop_duplicates("orig_resolution").set_index("orig_resolution").pop_n
    comp = pd.DataFrame({"population": popn, "sampled": ST.groupby("orig_resolution").size(),
                         f"coded_{SONNET}": ST[ST.son_kind.notna()].groupby("orig_resolution").size(),
                         f"coded_{OPUS}": ST[ST.opus & ST.opu_kind.notna()].groupby("orig_resolution").size()}).reindex(RES).fillna(0).astype(int)
    comp = comp.reset_index().rename(columns={"index": "original resolution", "orig_resolution": "original resolution"})
    comp.to_csv(os.path.join(OUT, "tensions_sample_composition.csv"), index=False); R["tens_comp"] = comp
    R["tens_n"] = {"sample": len(ST), "sonnet": int(ST.son_kind.notna().sum()), "opus": int((ST.opus & ST.opu_kind.notna()).sum()), "population": int(popn.sum())}
    pairs = [("original", "orig", SONNET, "son", ST[ST.son_kind.notna()]),
             ("original", "orig", OPUS, "opu", ST[ST.opus & ST.opu_kind.notna()]),
             (SONNET, "son", OPUS, "opu", ST[ST.opus & ST.opu_kind.notna() & ST.son_kind.notna()])]
    rows = []
    for na, a, nb, b, F in pairs:
        F = F.reset_index(drop=True); w = weights(F, "orig_resolution"); st = F.orig_resolution.values
        allk = np.ones(len(F), bool); bothvc = (F[f"{a}_vc"] & F[f"{b}_vc"]).values
        settled_a = F[f"{a}_resolution"].isin(["first_prevails", "second_prevails"]).values
        settled_b = F[f"{b}_resolution"].isin(["first_prevails", "second_prevails"]).values
        measures = [("kind (3 classes)", allk, f"{a}_kind", f"{b}_kind"),
                    ("value conflict vs engineering trade-off or other", allk, f"{a}_vc", f"{b}_vc"),
                    ("resolution (4 classes)", allk, f"{a}_resolution", f"{b}_resolution"),
                    ("resolution, 3 groups (balance or condition / one side prevails / left open)", allk, f"{a}_res3", f"{b}_res3"),
                    ("resolution (4 classes), both call it a value conflict", bothvc, f"{a}_resolution", f"{b}_resolution"),
                    ("resolution, 3 groups, both call it a value conflict", bothvc, f"{a}_res3", f"{b}_res3"),
                    ("side A principle (exact code, 'other' included)", allk, f"{a}_side_a", f"{b}_side_a"),
                    ("side B principle (exact code, 'other' included)", allk, f"{a}_side_b", f"{b}_side_b"),
                    ("side A family", allk, f"{a}_fam_a", f"{b}_fam_a"),
                    ("side B family", allk, f"{a}_fam_b", f"{b}_fam_b"),
                    ("side A principle, both call it a value conflict", bothvc, f"{a}_side_a", f"{b}_side_a"),
                    ("side B principle, both call it a value conflict", bothvc, f"{a}_side_b", f"{b}_side_b"),
                    ("side A family, both call it a value conflict", bothvc, f"{a}_fam_a", f"{b}_fam_a"),
                    ("side B family, both call it a value conflict", bothvc, f"{a}_fam_b", f"{b}_fam_b"),
                    ("which side prevails (both call it settled for one side)", settled_a & settled_b, f"{a}_resolution", f"{b}_resolution")]
        for mname, keep, ca, cb_ in measures:
            x, y = F[ca].values.astype(str), F[cb_].values.astype(str)
            def fk(i, wt):
                i = i[keep[i]]; return kappa(x[i], y[i], None if wt is None else wt[i])
            k_u = boot(lambda i: fk(i, None), st); k_w = boot(lambda i: fk(i, w), st)
            ag = boot(lambda i: agree(x[i[keep[i]]], y[i[keep[i]]], w[i[keep[i]]]), st)
            ag_u = agree(x[keep], y[keep])
            rows.append({"coder_a": na, "coder_b": nb, "measure": mname, "n": int(keep.sum()), "agreement": ag_u,
                         "kappa": k_u[0], "kappa_lo": k_u[1], "kappa_hi": k_u[2],
                         "kappa_weighted": k_w[0], "kappa_weighted_lo": k_w[1], "kappa_weighted_hi": k_w[2],
                         "agreement_weighted": ag[0], "agreement_weighted_lo": ag[1], "agreement_weighted_hi": ag[2]})
    AG = pd.DataFrame(rows); AG.to_csv(os.path.join(OUT, "tensions_agreement.csv"), index=False); R["tens_ag"] = AG
    conf = []
    for na, a, nb, b, F in pairs:
        for what, labs in (("resolution", RES), ("kind", KINDS)):
            C = pd.crosstab(pd.Categorical(F[f"{a}_{what}"], labs), pd.Categorical(F[f"{b}_{what}"], labs), dropna=False)
            C.index.name = None; C.columns.name = None
            C = C.reset_index().rename(columns={"index": f"{na} \\ {nb}"})
            C.to_csv(os.path.join(OUT, f"tensions_confusion_{what}_{na}_vs_{nb}.csv".replace("claude-", "")), index=False)
            conf.append((what, na, nb, C))
    R["tens_conf"] = conf
    # overlap of settled innovation conflicts between coders (does disagreement concern direction or membership?)
    def si(F, t):
        a, b, r = F[f"{t}_side_a"], F[f"{t}_side_b"], F[f"{t}_resolution"]
        vc = (F[f"{t}_kind"] == "value_conflict") & a.isin(S.ids) & b.isin(S.ids)
        s = vc & r.isin(["first_prevails", "second_prevails"]) & (a != b) & ((a == "P104") | (b == "P104"))
        lose = ((r == "first_prevails") & (b == "P104")) | ((r == "second_prevails") & (a == "P104"))
        return s.values, lose.values
    orow = []
    for na, a, nb, b, F in pairs:
        sa, la = si(F, a); sb, lb = si(F, b); both = sa & sb
        orow.append({"coder_a": na, "coder_b": nb, "settled_innovation_a": int(sa.sum()), "settled_innovation_b": int(sb.sum()),
                     "both": int(both.sum()), "both_same_direction": int((both & (la == lb)).sum()),
                     "both_innovation_gives_way": int((both & la & lb).sum()), "only_a": int((sa & ~sb).sum()), "only_a_gives_way": int((sa & ~sb & la).sum()),
                     "only_b": int((sb & ~sa).sum()), "only_b_gives_way": int((sb & ~sa & lb).sum())})
    OV = pd.DataFrame(orow); OV.to_csv(os.path.join(OUT, "tensions_innovation_settled_overlap.csv"), index=False); R["tens_ov"] = OV
    # headline shares under each coder
    def head_fn(F, t, w):
        vc = (F[f"{t}_kind"] == "value_conflict").values & F[f"{t}_side_a"].isin(S.ids).values & F[f"{t}_side_b"].isin(S.ids).values
        res = F[f"{t}_resolution"].values; sa, sb = F[f"{t}_side_a"].values, F[f"{t}_side_b"].values
        inno = (sa == "P104") | (sb == "P104")
        settled = np.isin(res, ["first_prevails", "second_prevails"]) & (sa != sb)
        loses = ((res == "first_prevails") & (sb == "P104")) | ((res == "second_prevails") & (sa == "P104"))
        def f(i):
            m = vc[i]; ww = w[i]
            den = (ww * m).sum()
            bal = (ww * m * (res[i] == "balanced_or_conditional")).sum() / den
            opn = (ww * m * (res[i] == "left_open")).sum() / den
            side = (ww * m * np.isin(res[i], ["first_prevails", "second_prevails"])).sum() / den
            ins = (ww * m * inno[i]).sum() / den
            si = m & inno[i] & settled[i]; dy = (ww * si).sum()
            yld = (ww * si * loses[i]).sum() / dy if dy > 0 else np.nan
            mapped = (ww * vc[i]).sum() / ww.sum()
            return np.array([bal, opn, side, ins, yld, mapped])
        cnt = {"n_value_conflicts_mapped": int(vc.sum()), "n_settled_innovation": int((vc & inno & settled).sum())}
        return f, cnt
    labels = ["share balance or condition", "share left open", "share one side prevails", "share with innovation as a party",
              "innovation gives way, share of settled innovation conflicts", "mapped value conflicts, share of all tensions"]
    hrows = []
    for frame, F0, coders in (("sample of 500", ST[ST.son_kind.notna()], [("original", "orig"), (SONNET, "son")]),
                              ("opus subsample", ST[ST.opus & ST.opu_kind.notna() & ST.son_kind.notna()], [("original", "orig"), (SONNET, "son"), (OPUS, "opu")])):
        F = F0.reset_index(drop=True)
        for wtag, w in (("weighted", weights(F, "orig_resolution")), ("unweighted", np.ones(len(F)))):
            for coder, t in coders:
                f, cnt = head_fn(F, t, w); e, lo, hi = boot(f, F.orig_resolution.values)
                for j, lab in enumerate(labels):
                    hrows.append({"frame": frame, "weighting": wtag, "coder": coder, "quantity": lab, "estimate": e[j], "lo": lo[j], "hi": hi[j],
                                  "n_base": cnt["n_settled_innovation"] if j == 4 else (len(F) if j == 5 else cnt["n_value_conflicts_mapped"])})
    HE = pd.DataFrame(hrows); HE.to_csv(os.path.join(OUT, "tensions_headline_by_coder.csv"), index=False); R["tens_head"] = HE
    # full-population values under the original coder (the published figures), recomputed here
    _, _, T = populations()
    vc = (T.kind == "value_conflict") & T.side_a.isin(S.ids) & T.side_b.isin(S.ids); Tv = T[vc]
    inno = (Tv.side_a == "P104") | (Tv.side_b == "P104")
    settled = Tv.resolution.isin(["first_prevails", "second_prevails"]) & (Tv.side_a != Tv.side_b)
    loses = ((Tv.resolution == "first_prevails") & (Tv.side_b == "P104")) | ((Tv.resolution == "second_prevails") & (Tv.side_a == "P104"))
    R["tens_pop"] = {"share balance or condition": (Tv.resolution == "balanced_or_conditional").mean(), "share left open": (Tv.resolution == "left_open").mean(),
                     "share one side prevails": Tv.resolution.isin(["first_prevails", "second_prevails"]).mean(),
                     "share with innovation as a party": inno.mean(),
                     "innovation gives way, share of settled innovation conflicts": loses[inno & settled].sum() / (inno & settled).sum(),
                     "mapped value conflicts, share of all tensions": vc.mean(), "n_mapped": int(vc.sum()), "n_settled_innovation": int((inno & settled).sum())}
    return ST


# ----------------------------------------------------------------------------- report
def g(AG, **kw):
    m = np.ones(len(AG), bool)
    for k, v in kw.items(): m &= (AG[k] == v).values
    r = AG[m]
    return r.iloc[0] if len(r) else None


def write_summary(R):
    MN, TN = R["modes_n"], R["tens_n"]
    AGm, AGt, HA, HE, TP, HP = R["modes_ag"], R["tens_ag"], R["modes_hard"], R["tens_head"], R["tens_pop"], R["hard_pop"]
    L = ["# Reliability of the mode labels and the tension classification (second and third model coders)", "",
         f"Generated by `scripts/52_reliability_modes_tensions.py` on {time.strftime('%Y-%m-%d')}. Only aggregates are reported here; per-item samples, "
         "model inputs and model outputs are kept outside the repository.", "",
         "## What was done", "",
         "Two labels behind headline results had no reliability figure: the **mode** of each first-pass statement (coded by "
         "`claude-haiku-5-5` in the first reading; the basis of the hardness index, binding obligations as a share of prescriptive statements), "
         "and the **classification of named tensions** (coded by `claude-haiku-5-5` with `12_code_tensions_gaps.py`: kind, the codebook principle on each side, "
         f"and how the source settles it). Each was re-coded by `{SONNET}` (second coder) on a stratified sample and by `{OPUS}` (third coder) on a random subsample of it.", "",
         "**Part 1, modes.** Population: first-pass statements in main-corpus sources that carry a codebook principle, the base of the published hardness index "
         f"({MN['population']:,} statements). Sample: {MN['sample']} statements (seed 52), 150 for each prescriptive mode (binding obligation, commitment, recommendation, "
         "value statement) and 200 for the other three modes in proportion to their population counts; every mode stratum is split half physical-AI, half general-AI sources "
         "(the physical/general definitions of `analysis_common.py`). The re-coder saw the statement label and text, the verbatim quote, the title, issuer type, document form "
         "and legal force recorded by the first pass, and a window of about 1,500 characters on each side of the quote in the cleaned source text (cleaned as in "
         "`03_annotate.py`) when the quote could be located; it did not see the original mode. The mode definitions are the codebook text of the first pass, verbatim. "
         f"Quotes located: {MN['located']} of {MN['sample']} ({', '.join(f'{k} {v}' for k, v in MN['located_how'].items())}; 'whole' = the full quote was found after "
         "normalizing case, quotation marks and whitespace; 'start', 'end', 'middle' = a 60-character fragment was found).", "",
         f"**Part 2, tensions.** Population: classified tensions named by main-corpus sources ({TN['population']:,}). Sample: {TN['sample']} tensions (seed 54), stratified by the "
         "original resolution class with at least 60 per class and the rest in proportion. The prompt, schema and batch format (25 items per call) are those of "
         "`12_code_tensions_gaps.py`, obtained by executing that script's own code, so the instructions are identical.", "",
         f"Models coded: Part 1 {MN['sonnet']} of {MN['sample']} by {SONNET}, {MN['opus']} of {N_OPUS_MODES} by {OPUS}; "
         f"Part 2 {TN['sonnet']} of {TN['sample']} by {SONNET}, {TN['opus']} of {N_OPUS_TENS} by {OPUS}.", "",
         "**Statistics.** Cohen's kappa and percentage agreement, with 95% intervals from 2,000 bootstrap resamples drawn within the sampling strata (mode by physical/general "
         "in Part 1; original resolution class in Part 2). 'Weighted' figures weight each item by population count / sample count of its stratum, so they estimate the "
         "agreement and the shares in the population rather than in the stratified sample. Items are resampled individually; statements or tensions from the same source "
         "are treated as independent.", ""]
    # ---- part 1 tables
    L += ["## Part 1. Mode labels", "", "### Sample", "", md_table(R["modes_comp"]), ""]
    for na, nb, C in R["modes_conf"]:
        L += [f"### Confusion matrix: {na} (rows) by {nb} (columns), counts in the sample", "", md_table(C), ""]
    T = AGm.copy()
    T["kappa [95% CI]"] = [ci(a, b, c) for a, b, c in zip(T.kappa, T.kappa_lo, T.kappa_hi)]
    T["weighted kappa [95% CI]"] = [ci(a, b, c) for a, b, c in zip(T.kappa_weighted, T.kappa_weighted_lo, T.kappa_weighted_hi)]
    T["weighted agreement [95% CI]"] = [ci(a, b, c, pc) for a, b, c in zip(T.agreement_weighted, T.agreement_weighted_lo, T.agreement_weighted_hi)]
    L += ["### Agreement", "", "Binary 'binding vs other prescriptive' is restricted to statements both coders call prescriptive (binding obligation, commitment, "
          "recommendation, value statement); 'unrestricted' compares binding obligation against every other mode on all statements.", "",
          md_table(T[["coder_a", "coder_b", "subset", "measure", "n", "kappa [95% CI]", "weighted kappa [95% CI]", "weighted agreement [95% CI]"]]), ""]
    D = R["modes_dist"].copy(); D["weighted share [95% CI]"] = [ci(a, b, c, pc) for a, b, c in zip(D.weighted_share, D.lo, D.hi)]
    DP = D.pivot(index="mode", columns="coder", values="weighted share [95% CI]").reindex(MODES).reset_index()
    L += ["### Mode distribution in the population, estimated from the sample under each coder (weighted)", "", md_table(DP), ""]
    H = HA.copy()
    H["estimate [95% CI]"] = [ci(a, b, c, (lambda x: f"{x:.2f}") if "ratio" in q else (lambda x: f"{100 * x:.1f}")) for a, b, c, q in zip(H.estimate, H.lo, H.hi, H.quantity)]
    HP_ = H.pivot_table(index=["frame", "quantity"], columns="coder", values="estimate [95% CI]", aggfunc="first").reset_index()
    order = ["all", "physical-AI", "general-AI", "difference physical minus general (points)", "ratio physical / general"]
    HP_["o"] = HP_.quantity.map(order.index); HP_ = HP_.sort_values(["frame", "o"], ascending=[False, True]).drop(columns="o")
    L += ["### Hardness under each coder (weighted to the population; percent of prescriptive statements that are binding obligations)", "",
          f"Published values from the full population under the original coder: all {100 * HP['all']:.1f}%, physical-AI {100 * HP['physical-AI']:.1f}%, "
          f"general-AI {100 * HP['general-AI']:.1f}% (difference {100 * (HP['physical-AI'] - HP['general-AI']):.1f} points). "
          "Because the sample is stratified by original mode and physical/general, the original coder's weighted hardness equals the population value by "
          "construction and has no sampling interval; the re-coders' intervals carry the sampling uncertainty of the comparison.", "",
          md_table(HP_[["frame", "quantity"] + [c for c in ("original", SONNET, OPUS) if c in HP_.columns]]), ""]
    # ---- part 2 tables
    L += ["## Part 2. Tension classification", "", "### Sample", "", md_table(R["tens_comp"]), ""]
    for what, na, nb, C in R["tens_conf"]:
        L += [f"### Confusion matrix, {what}: {na} (rows) by {nb} (columns), counts in the sample", "", md_table(C), ""]
    T = AGt.copy()
    T["agreement"] = T.agreement.map(pc)
    T["kappa [95% CI]"] = [ci(a, b, c) for a, b, c in zip(T.kappa, T.kappa_lo, T.kappa_hi)]
    T["weighted kappa [95% CI]"] = [ci(a, b, c) for a, b, c in zip(T.kappa_weighted, T.kappa_weighted_lo, T.kappa_weighted_hi)]
    L += ["### Agreement", "", "Family of 'other' is 'other'. The three-way grouping follows the paper (balanced or conditional / first or second prevails / left open). "
          "'Which side prevails' compares first versus second prevails among tensions both coders call settled for one side.", "",
          md_table(T[["coder_a", "coder_b", "measure", "n", "agreement", "kappa [95% CI]", "weighted kappa [95% CI]"]]), ""]
    H = HE.copy(); H["estimate [95% CI]"] = [ci(a, b, c, pc) for a, b, c in zip(H.estimate, H.lo, H.hi)]
    H["cell"] = H["estimate [95% CI]"] + " (n=" + H.n_base.astype(str) + ")"
    HT = H.pivot_table(index=["frame", "weighting", "quantity"], columns="coder", values="cell", aggfunc="first").reset_index()
    HT["o"] = HT.quantity.map(list(dict.fromkeys(HE.quantity)).index)
    HT = HT.sort_values(["frame", "weighting", "o"], ascending=[False, False, True]).drop(columns="o")
    L += ["### Headline shares under each coder", "",
          "Definitions follow `34_tensions_gaps.py` and `41_paper_numbers.py`: the base is value conflicts with both sides mapped to a codebook principle "
          "(under the coder in question); innovation = P104 'Promote innovation and competitiveness' on either side; settled innovation conflicts = first or second "
          "prevails with two different principles and P104 on one side; innovation gives way when the other side prevails. n is the number of sample items in the base.", "",
          "Full-population values under the original coder (recomputed here; the published figures): "
          f"balance or condition {pc(TP['share balance or condition'])}, left open {pc(TP['share left open'])}, one side prevails {pc(TP['share one side prevails'])}, "
          f"innovation a party {pc(TP['share with innovation as a party'])}, innovation gives way {pc(TP['innovation gives way, share of settled innovation conflicts'])}; "
          f"mapped value conflicts {pc(TP['mapped value conflicts, share of all tensions'])} of all tensions (n = {TP['n_mapped']:,} mapped value conflicts, {TP['n_settled_innovation']} settled innovation conflicts).", "",
          md_table(HT[["frame", "weighting", "quantity"] + [c for c in ("original", SONNET, OPUS) if c in HT.columns]]), ""]
    L += ["### Settled innovation conflicts: overlap between coders (sample counts, unweighted)", "",
          "Items that a coder counts as a settled innovation conflict (mapped value conflict, one side prevails, P104 on one side, two different principles); "
          "'same direction' = both coders agree whether innovation prevails or gives way.", "", md_table(R["tens_ov"]), ""]
    L += ["## What the numbers show", ""] + R.get("findings", []) + [""]
    L += ["## Limitations", "",
          "- All three coders are models of one family (Claude Haiku, Sonnet and Opus 5.5). Agreement between them measures consistency within that family, not "
          "agreement with human experts, and errors the family shares would not show up. No human coding was done for this check.",
          "- In Part 1 the re-coder saw a window of about 1,500 characters on each side of the quote and the first pass's document-level fields, not the whole document "
          "the first coder read. Where the quote could not be located it saw only the quote. Disagreement can therefore come from the different input as well as from the label.",
          "- The document-level fields shown to the re-coder (document form, legal force) were themselves coded by the first pass and may steer the re-coder toward "
          "the first coder's reading, which would inflate agreement on binding obligations.",
          "- In Part 2 the re-coders, like the original coder, saw only the free-text tension and its one-line settlement written by the first pass, not the source. "
          "The check measures the reliability of the classification step, not of the first-pass extraction of tensions.",
          "- Bootstrap intervals treat items as independent; items from the same source are few in samples of this size but are not clustered.",
          "- The opus subsamples are small (250 and 200), so intervals for the third coder are wide, especially for the share of settled innovation conflicts."]
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(L) + "\n")


def findings(R):
    """Plain factual statements built from the computed figures."""
    AGm, AGt, HA, HE, TP, HP = R["modes_ag"], R["tens_ag"], R["modes_hard"], R["tens_head"], R["tens_pop"], R["hard_pop"]
    F = []
    def km(a, b, subset, measure, w=False):
        r = g(AGm, coder_a=a, coder_b=b, subset=subset, measure=measure)
        if r is None: return "n/a"
        return ci(r.kappa_weighted, r.kappa_weighted_lo, r.kappa_weighted_hi) if w else ci(r.kappa, r.kappa_lo, r.kappa_hi)
    F.append(f"- Modes, original vs {SONNET} (n = {g(AGm, coder_a='original', coder_b=SONNET, subset='all', measure='all seven modes').n}): kappa over all seven modes "
             f"{km('original', SONNET, 'all', 'all seven modes')} on the sample, {km('original', SONNET, 'all', 'all seven modes', True)} weighted to the population. "
             f"Binding vs other prescriptive (both prescriptive): {km('original', SONNET, 'all', 'binding vs other prescriptive (both prescriptive)')} "
             f"(weighted {km('original', SONNET, 'all', 'binding vs other prescriptive (both prescriptive)', True)}); binding vs any other mode: "
             f"{km('original', SONNET, 'all', 'binding vs any other mode (unrestricted)')} (weighted {km('original', SONNET, 'all', 'binding vs any other mode (unrestricted)', True)}).")
    F.append(f"- Modes, original vs {OPUS}: all modes {km('original', OPUS, 'all', 'all seven modes')}, binding vs other prescriptive "
             f"{km('original', OPUS, 'all', 'binding vs other prescriptive (both prescriptive)')}; {SONNET} vs {OPUS}: all modes {km(SONNET, OPUS, 'all', 'all seven modes')}, "
             f"binding vs other prescriptive {km(SONNET, OPUS, 'all', 'binding vs other prescriptive (both prescriptive)')}.")
    F.append(f"- By subset (original vs {SONNET}, all seven modes): physical-AI {km('original', SONNET, 'physical-AI sources', 'all seven modes')}, general-AI "
             f"{km('original', SONNET, 'general-AI sources', 'all seven modes')}, context located {km('original', SONNET, 'context window located', 'all seven modes')}, "
             f"quote not located {km('original', SONNET, 'quote not located', 'all seven modes')}. Binding vs other prescriptive: physical-AI "
             f"{km('original', SONNET, 'physical-AI sources', 'binding vs other prescriptive (both prescriptive)')}, general-AI "
             f"{km('original', SONNET, 'general-AI sources', 'binding vs other prescriptive (both prescriptive)')}.")
    def hv(frame, coder, q):
        r = HA[(HA.frame == frame) & (HA.coder == coder) & (HA.quantity == q)]
        if not len(r): return "n/a"
        r = r.iloc[0]; f = (lambda x: f"{x:.2f}") if "ratio" in q else (lambda x: f"{100 * x:.1f}")
        return ci(r.estimate, r.lo, r.hi, f)
    for coder in ("original", SONNET):
        F.append(f"- Hardness on the sample of 800, weighted, {coder}: all {hv('sample of 800', coder, 'all')}%, physical-AI {hv('sample of 800', coder, 'physical-AI')}%, "
                 f"general-AI {hv('sample of 800', coder, 'general-AI')}%, difference {hv('sample of 800', coder, 'difference physical minus general (points)')} points, "
                 f"ratio {hv('sample of 800', coder, 'ratio physical / general')}.")
    F.append(f"- Hardness on the opus subsample, weighted: original physical minus general {hv('opus subsample', 'original', 'difference physical minus general (points)')} points; "
             f"{SONNET} {hv('opus subsample', SONNET, 'difference physical minus general (points)')}; {OPUS} {hv('opus subsample', OPUS, 'difference physical minus general (points)')}. "
             f"Overall hardness: original {hv('opus subsample', 'original', 'all')}%, {SONNET} {hv('opus subsample', SONNET, 'all')}%, {OPUS} {hv('opus subsample', OPUS, 'all')}%.")
    def kt(a, b, measure, w=False):
        r = g(AGt, coder_a=a, coder_b=b, measure=measure)
        if r is None: return "n/a"
        return (ci(r.kappa_weighted, r.kappa_weighted_lo, r.kappa_weighted_hi) if w else ci(r.kappa, r.kappa_lo, r.kappa_hi)) + f" (n={r.n}, agreement {pc(r.agreement)})"
    for a, b in (("original", SONNET), ("original", OPUS), (SONNET, OPUS)):
        F.append(f"- Tensions, {a} vs {b}: value conflict vs not {kt(a, b, 'value conflict vs engineering trade-off or other')}; resolution 4 classes "
                 f"{kt(a, b, 'resolution (4 classes)')}; 3 groups {kt(a, b, 'resolution, 3 groups (balance or condition / one side prevails / left open)')}; "
                 f"side A code {kt(a, b, 'side A principle (exact code, ' + chr(39) + 'other' + chr(39) + ' included)')}; side B code "
                 f"{kt(a, b, 'side B principle (exact code, ' + chr(39) + 'other' + chr(39) + ' included)')}; side A family {kt(a, b, 'side A family')}; "
                 f"side B family {kt(a, b, 'side B family')}; which side prevails {kt(a, b, 'which side prevails (both call it settled for one side)')}.")
    def he(frame, coder, q, wt="weighted"):
        r = HE[(HE.frame == frame) & (HE.coder == coder) & (HE.quantity == q) & (HE.weighting == wt)]
        if not len(r): return "n/a"
        r = r.iloc[0]; return ci(r.estimate, r.lo, r.hi, pc) + f" (n={r.n_base})"
    for coder in ("original", SONNET):
        F.append(f"- Tension headline shares on the sample of 500, weighted, {coder}: balance or condition {he('sample of 500', coder, 'share balance or condition')}; "
                 f"left open {he('sample of 500', coder, 'share left open')}; innovation a party {he('sample of 500', coder, 'share with innovation as a party')}; "
                 f"innovation gives way {he('sample of 500', coder, 'innovation gives way, share of settled innovation conflicts')}.")
    F.append(f"- Tension headline shares on the opus subsample, weighted, {OPUS}: balance or condition {he('opus subsample', OPUS, 'share balance or condition')}; "
             f"left open {he('opus subsample', OPUS, 'share left open')}; innovation a party {he('opus subsample', OPUS, 'share with innovation as a party')}; "
             f"innovation gives way {he('opus subsample', OPUS, 'innovation gives way, share of settled innovation conflicts')}.")
    return F


INTERPRETATION = [
    "- **The binding-obligation label is reliable; the finer mode distinctions are less so.** Over all seven modes, agreement between the original coder and "
    "the re-coders is moderate to substantial (kappa about 0.63 to 0.65), and the two re-coders agree with each other more (0.79). The binary label that hardness "
    "rests on, binding obligation versus any other prescriptive mode, reaches kappa 0.87 with Sonnet and 0.89 with Opus (0.94 between them), with similar values "
    "in physical-AI and general-AI sources and after weighting to the population.",
    "- **Where the coders disagree.** Most disagreement lies among the softer modes: commitments and value statements are confused with each other, value "
    "statements and critiques are often re-coded as analysis, and the re-coders almost never use `critique` (about 1% of statements in the weighted population "
    "estimate, against 3% under the original coder). Sonnet assigns fewer commitments than the original coder (10% against 14%) and Opus more (18%). Shares of "
    "single soft modes, such as the share of value statements or critiques, should therefore be read as coder-dependent.",
    "- **Hardness holds under the second coder.** Weighted to the population, Sonnet gives a hardness of 17.0% overall (original 15.8%), 23.6% in physical-AI "
    "sources (21.2%) and 12.3% in general-AI sources (11.8%). The physical-over-general difference keeps its direction and is, if anything, slightly larger "
    "(11.3 points, interval 8.3 to 14.7, against 9.4). On the smaller Opus subsample the difference is 11.8 points (7.0 to 16.3) under Opus.",
    "- **Context window.** For the 33 statements whose quote could not be located in the saved text, agreement is not lower than for the rest, but the group "
    "is small and its interval wide.",
    "- **The tension classification is reliable for kind and resolution, less so for the exact principle on each side.** Value conflict versus not: kappa "
    "0.83 to 0.93 across pairs of coders. Resolution class: 0.82 (original vs Sonnet) to 0.86 (original vs Opus), the same for the paper's three-way grouping. "
    "Where both coders call a tension settled for one side, they almost always agree which side prevails (kappa 0.94 to 1.00). The codebook principle on each "
    "side agrees less: exact code kappa 0.68 to 0.81, family 0.73 to 0.82, with side B lower than side A.",
    "- **Balance or condition holds; left open is somewhat lower under the re-coders.** Weighted to the population, the share of mapped value conflicts settled "
    "by balance or condition is 63.0% under the original coder and 62.7% under Sonnet; on the Opus subsample 65.5% (original), 68.2% (Sonnet) and 67.7% (Opus). "
    "The share left open is 13.9% (original) against 11.8% (Sonnet), and on the Opus subsample 12.7% (original) against 8.7% (Opus). The 63% figure is robust "
    "to the coder; the 14% left-open figure may be somewhat high, with the re-coders pointing to about 9% to 12%.",
    "- **The share of tensions with innovation as a party depends on the coder.** It is 48.5% under the original coder on the sample (published 47%), 41.2% "
    "under Sonnet, and on the Opus subsample 52.6% (original), 42.7% (Sonnet) and 55.5% (Opus). Much of the Sonnet difference comes from the denominator: Sonnet "
    "maps more tensions to a codebook principle on both sides (83% of all tensions against 72%), adding conflicts that do not involve innovation; at item level "
    "the original coder and Sonnet flag innovation on a similar number of tensions. A range of roughly 40% to 55% is a fairer statement than a single figure.",
    "- **Innovation gives way: the direction holds, the size is uncertain.** Under the original coder the weighted sample estimate is 76.8% (42 settled "
    "innovation conflicts in the sample; published 75% on 436), under Sonnet 75.3% (35 items). On the Opus subsample the original coder gives 81.4% (18 items) "
    "and Opus 62.2% (19 items, interval 40.8% to 81.0%). Where two coders both count a tension as a settled innovation conflict, they agree on the direction in "
    "every case; the differences come from which tensions each coder counts as settled innovation conflicts. Innovation gives way in a majority of settled "
    "conflicts under every coder, but the Opus estimate is lower and all sample-based intervals are wide, so the 75% figure should carry an uncertainty range.",
    "- **Reproduction.** The original coder's weighted sample estimates (63.0% balance or condition, 13.9% left open, 48.5% innovation a party, 76.8% innovation "
    "gives way) come within 1.8 points of the published figures (63%, 14%, 47%, 75%). For hardness the original coder's weighted estimate equals the published "
    "values exactly because the sample is stratified on the original mode.",
]


def do_analyze():
    os.makedirs(OUT, exist_ok=True)
    R = {}
    S = load(TABLES, "closed")
    analyze_modes(R); analyze_tensions(R, S)
    R["findings"] = findings(R) + R.get("extra_findings", [])
    R["findings"] += ["", "### Reading of these figures (written after inspecting the run of 2026-12-07; the figures above are regenerated on each run)", ""] + INTERPRETATION
    write_summary(R)
    print("\n".join(R["findings"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("step", choices=["sample", "code", "analyze", "all"])
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    if a.workers > 6: sys.exit("at most 6 workers")
    if a.step in ("sample", "all") and not os.path.exists(os.path.join(PRIV, "modes_sample.csv")): do_sample()
    elif a.step == "sample": print("samples exist; delete them in", PRIV, "to redraw")
    if a.step in ("code", "all"): do_code(a.workers)
    if a.step in ("analyze", "all"): do_analyze()
