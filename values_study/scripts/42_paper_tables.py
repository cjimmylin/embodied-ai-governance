#!/usr/bin/env python3
"""Markdown tables for the report, built from the analysis result files of one layer.

    python3 42_paper_tables.py [--layer closed|open] [--tables /home/user/work/tables] [--out DIR]

Reads the result files under results/<layer>/ (written by scripts 20 to 37) and, for the corpus table and the
voice-by-family supplement, the loader in analysis_common. Writes one Markdown file per table to --out (default
values_study/paper/tables/): sixteen main tables t01 to t16 and supplement tables s01 to s07, each with a bold title
above every table and a one-line note beneath giving the analysis set, n and how to read it; and ALL_TABLES.md, which
concatenates them in order under their file names. A table whose input is missing is skipped with a printed note; a
part of a table whose input is missing or empty is replaced by a sentence saying so.

Formatting: principles and families by display name; percentages as integers from 10%, one decimal below, "<0.1%"
for non-zero values under 0.05%; differences in points with a sign; odds ratios to two decimals; counts with
thousands separators. A share based on fewer than 5 sources carries "*"; groups with fewer than 15 normative sources
are left out of group tables. Aggregates only: no titles, addresses or organization names.
"""
import argparse, glob, math, os, re, sys, time
import numpy as np
import pandas as pd
from analysis_common import load, display, RESULTS, VOICE_ORDER, PERIOD_ORDER, STUDY

MIN_N = 15          # smallest group shown in group tables (normative sources)
MIN_K = 5           # cells below this many sources carry an asterisk
STAR = "* fewer than 5 sources."
MINUS = "\u2212"
_US2 = {"organisation": "organization", "organisations": "organizations", "Organisations": "Organizations",
        "defence": "defense", "emphasised": "emphasized", "programme": "program", "labour": "labor",
        "minimisation": "minimization", "authorisation": "authorization", "authorised": "authorized", "behaviour": "behavior",
        "centred": "centered", "harmonisation": "harmonization", "optimisation": "optimization", "recognised": "recognized",
        "marginalised": "marginalized", "Marginalised": "Marginalized"}
COLUMNS = {"wb_region": "World Bank region", "north_south": "High or low and middle income", "physical": "Physical or general AI",
           "physical_or_general": "Physical or general AI", "voice": "Voice", "income": "Income group", "period": "Period"}


class Missing(Exception):
    pass


# ---------------------------------------------------------------- formatting
def isnan(x):
    try:
        return x is None or (isinstance(x, float) and math.isnan(x)) or pd.isna(x)
    except (TypeError, ValueError):
        return False


def pct(x, k=None):
    """Share (0..1) as a percentage; '*' when based on fewer than 5 sources."""
    if isnan(x):
        return "–"
    v = 100 * float(x)
    if v == 0:
        s = "0%"
    elif v < 0.05:
        s = "<0.1%"
    elif round(v, 1) < 10:
        s = f"{v:.1f}%"
    else:
        s = f"{v:.0f}%"
    return s + ("*" if k is not None and not isnan(k) and 0 < k < MIN_K else "")


def pcts(x, k=None):
    """As pct, but a share the result file suppressed (blank share and count) is shown as '<5'."""
    return "<5" if isnan(x) and (k is None or isnan(k)) else pct(x, k)


def pp(x):
    """Difference in percentage points with a sign."""
    if isnan(x):
        return "–"
    a = abs(float(x))
    s = f"{a:.1f}" if round(a, 1) < 10 else f"{a:.0f}"
    if float(s) == 0:
        return "0"
    return ("+" if x > 0 else MINUS) + s


def num(x, d=2):
    if isnan(x):
        return "–"
    s = f"{float(x):.{d}f}"
    return s.replace("-", MINUS) if not re.fullmatch(r"-0\.0*", s) else s[1:]


def cnt(x):
    return "–" if isnan(x) else f"{int(round(float(x))):,}"


def cnt5(x):
    """Count that the source file suppressed below 5 (blank) shown as '<5'."""
    return "<5" if isnan(x) else cnt(x)


def pval(p):
    if isnan(p):
        return "–"
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def label(s):
    """Group or category label: underscores to spaces, sentence case, American spelling."""
    s = COLUMNS.get(str(s), str(s)).replace("_", " ").strip()
    if not s:
        return "Unknown"
    s = re.sub(r"[A-Za-z]+", lambda m: _US2.get(m.group(0), m.group(0)), s)
    return display(s)


def md(df):
    """Pipe table from a data frame of strings."""
    esc = lambda v: str(v).replace("|", "\\|").replace("\n", " ")
    lines = ["| " + " | ".join(esc(c) for c in df.columns) + " |", "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(esc(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(lines)


# ---------------------------------------------------------------- context
class Ctx:
    def __init__(self, a):
        self.layer, self.tables, self.out = a.layer, a.tables, a.out
        self.res = os.path.join(RESULTS, a.layer)
        self.S = retry(lambda: load(a.tables, a.layer))
        S = self.S
        self.raw2name = {display(S.raw_name[i]).lower(): S.name[i] for i in S.ids}
        self.raw2name.update({S.raw_name[i].lower(): S.name[i] for i in S.ids})
        self.order = {i: j for j, i in enumerate(S.ids)}
        fams = [f["id"] for f in S.cb["families"]]
        self.fam_order = fams
        self.famraw = {f["name"].lower(): f["id"] for f in S.cb["families"]}

    def read(self, rel, required=True):
        path = os.path.join(self.res, rel)
        if not os.path.exists(path):
            if required:
                raise Missing(rel)
            return None
        return retry(lambda: pd.read_csv(path))

    def pname(self, pid=None, raw=None):
        if pid is not None and pid in self.S.name:
            return self.S.name[pid]
        return self.raw2name.get(str(raw).strip().lower(), display(str(raw).strip()))

    def fname(self, fid=None, raw=None):
        if fid is not None and fid in self.S.fam_name:
            return self.S.fam_name[fid]
        r = str(raw).strip().lower()
        r = re.sub(r"^f\d+\s+", "", r)
        return self.S.fam_name.get(self.famraw.get(r), display(r))


def retry(fn, tries=4, wait=5):
    for t in range(tries):
        try:
            return fn()
        except (pd.errors.ParserError, pd.errors.EmptyDataError, KeyError, ValueError, UnicodeDecodeError, OSError) as e:
            if t == tries - 1:
                raise
            print(f"  read failed ({type(e).__name__}); retrying in {wait} s", file=sys.stderr)
            time.sleep(wait)


class Doc:
    """Sections of one table file: (title, table or sentence, note)."""
    def __init__(self):
        self.parts = []

    def add(self, title, body, note):
        self.parts.append((title, body if isinstance(body, str) else md(body), note))

    def part(self, fn):
        try:
            fn()
        except Missing as e:
            print(f"    part skipped: missing input {e}")
        except Exception as e:
            print(f"    part failed: {type(e).__name__}: {e}")

    def text(self):
        if len(self.parts) > 1:   # letter the tables of a file in order: Table 8a, 8b, ...
            ps, num_ = [], None
            for j, (t, b, n) in enumerate(self.parts):
                m = re.match(r"^Table (S?\d+)[a-z]?\. ", t)
                if m:
                    t = f"Table {m.group(1)}{chr(97 + j)}. " + t[m.end():]
                ps.append((t, b, n))
            self.parts = ps
        return "\n\n".join(f"**{t}**\n\n{b}\n\n{n}" for t, b, n in self.parts) + "\n"


def top_list(df, fmt):
    return "; ".join(fmt(r) for r in df.itertuples()) or "none notable"


def distinctive(VR, group, k, positive=True):
    """Most distinctive principles of a group from a versus-rest file: notable rows, else q < 0.05."""
    g = VR[VR.group == group]
    flag = g.notable.astype(str).str.lower().eq("true") if "notable" in g else g.q < 0.05
    g = g[flag & ((g.diff_pp > 0) if positive else (g.diff_pp < 0))]
    return g.sort_values("diff_pp", ascending=not positive).head(k)


def share_pair(C, r):
    ka = getattr(r, "k", None)
    kb = getattr(r, "k_rest", None)
    return f"{C.pname(r.principle, r.name)} ({pct(r.share, ka)} vs {pct(r.share_rest, kb)})"


# ---------------------------------------------------------------- main tables
def t01(C, d):
    S = C.S; D = S.docs; st = S.sets
    rows = []
    for v in VOICE_ORDER + sorted(set(D.voice) - set(VOICE_ORDER)):
        m = D.voice == v
        r = dict(main=(st["main"] & m).sum(), phys=(st["physical"] & m).sum(), norm=(st["normative"] & m).sum(),
                 sup=(st["plus"] & ~st["main"] & m).sum(), used=(st["plus_normative"] & m).sum())
        if sum(r.values()):
            rows.append([label(v)] + [cnt(x) for x in r.values()])
    tot = ["All voices", cnt(st["main"].sum()), cnt(st["physical"].sum()), cnt(st["normative"].sum()),
           cnt((st["plus"] & ~st["main"]).sum()), cnt(st["plus_normative"].sum())]
    T = pd.DataFrame(rows + [tot], columns=["Voice", "Main set", "Physical AI", "Normative", "Supplementary added",
                                            "Used for voice comparisons"])
    d.add("Table 1a. Sources by voice", T,
          "Main set: readable, non-duplicate sources about AI in the main corpus; physical AI and normative (expressing at least "
          "one principle) are subsets of it. Supplementary added: purposively collected thin-voice documents outside the main "
          "set. Voice comparisons use normative sources of the main corpus plus the supplementary documents.")
    for col, ttl in (("wb_region", "Table 1b. Main-set sources by World Bank region"), ("income", "Table 1c. Main-set sources by income group")):
        g = D[st["main"]].groupby(D[col].astype(str))
        T = pd.DataFrame({"n": g.size(), "phys": g.physical.sum(), "noten": g.language.apply(lambda s: (s.astype(str) != "en").mean())})
        T = T.sort_values("n", ascending=False)
        T = pd.DataFrame({ttl.split(" by ")[-1].replace("World Bank region", "Region").capitalize(): [label(i) for i in T.index],
                          "Main set": T.n.map(cnt), "Physical AI": T.phys.map(cnt), "Not in English": T.noten.map(pct)})
        d.add(ttl, T, f"Main set, n = {cnt(st['main'].sum())}. Not in English: share of the group's sources whose text language is "
                      "not English. Unknown: no country assigned.")


def norm_n(C):
    st = C.S.sets
    return {"": st["normative"].sum(), "physical_": (st["normative"] & st["physical"]).sum(),
            "general_": (st["normative"] & st["general"]).sum()}


def prev_norm(C, P):
    """Shares among normative sources from the counts of a prevalence file (sources that express nothing add 0 to k)."""
    N = norm_n(C); main_n = C.S.sets["main"].sum()
    ok = int(P.n.iloc[0]) in (int(main_n), int(N[""]))      # counts are the same whether the file counted all or normative sources
    for pre in N:
        P[pre + "nshare"] = P[pre + "k"] / N[pre] if ok else P[pre + "share"]
    P["ndiff"] = 100 * (P.physical_nshare - P.general_nshare)
    base = (f"normative sources (n = {cnt(N[''])}; physical AI {cnt(N['physical_'])}, general AI {cnt(N['general_'])})" if ok else
            f"main-set sources (n = {cnt(P.n.iloc[0])}; the result file does not match the current loader, so shares are of all main-set sources)")
    return P, base


def t02(C, d):
    F, base = prev_norm(C, C.read("prevalence/families.csv"))
    F = F.sort_values("nshare", ascending=False)
    T = pd.DataFrame({"Family": [C.fname(f, n) for f, n in zip(F.family, F.name)], "Principles": F.n_principles.map(cnt),
                      "All": F.nshare.map(pct), "Physical AI": F.physical_nshare.map(pct), "General AI": F.general_nshare.map(pct),
                      "Difference (points)": F.ndiff.map(pp), "Emphasized": F.share_emphasised.map(pct)})
    d.add("Table 2. The sixteen families of principles", T,
          f"Share of {base} expressing at least one principle of the family. Difference: physical minus general AI. "
          "Emphasized: share of the same sources that give the family emphasis (code 2 for at least one of its principles).")


def t03(C, d):
    P, base = prev_norm(C, C.read("prevalence/principles.csv"))
    P = P.sort_values("k", ascending=False).head(20)
    T = pd.DataFrame({"Principle": [C.pname(i) for i in P.principle], "Family": [C.fname(f) for f in P.family_id],
                      "All": [pct(s, k) for s, k in zip(P.nshare, P.k)], "Physical AI": [pct(s, k) for s, k in zip(P.physical_nshare, P.physical_k)],
                      "General AI": [pct(s, k) for s, k in zip(P.general_nshare, P.general_k)], "Emphasized": P.share_emphasised.map(pct)})
    d.add("Table 3. The twenty most common principles", T,
          f"Share of {base} expressing the principle. Emphasized: share of the same sources that give the principle emphasis (code 2).")


def t04(C, d):
    P, base = prev_norm(C, C.read("prevalence/principles.csv"))
    qcol = "phys_vs_gen_q" if "phys_vs_gen_q" in P else None

    def tab(X, physical_only=False):
        T = pd.DataFrame({"Principle": [C.pname(i) for i in X.principle], "Family": [C.fname(f) for f in X.family_id],
                          "Physical AI": [pct(s, k) for s, k in zip(X.physical_nshare, X.physical_k)],
                          "General AI": [pct(s, k) for s, k in zip(X.general_nshare, X.general_k)], "Difference": X.ndiff.map(pp)})
        if qcol:
            T["q < 0.05"] = np.where(X[qcol] < 0.05, "yes", "no")
        return T
    gen = P[P.scope.isin(["general", "both"])]
    note = (f"Share of {base}. Difference in points, physical minus general AI." +
            (" q < 0.05: the difference passes a Fisher test with Benjamini-Hochberg adjustment across principles." if qcol else ""))
    d.add("Table 4a. General principles most over-represented in physical-AI sources", tab(gen.sort_values("ndiff", ascending=False).head(12)),
          note + " Principles of scope general or both.")
    d.add("Table 4b. General principles most under-represented in physical-AI sources", tab(gen.sort_values("ndiff").head(12)),
          note + " Principles of scope general or both.")
    ps = P[P.scope == "physical_ai_specific"].sort_values("physical_k", ascending=False).head(15)
    d.add("Table 4c. The most common principles specific to physical AI", tab(ps), note + " " + STAR)


def group_sizes(C, folder):
    G = C.read(f"{folder}/group_sizes.csv")
    G = G[G.n >= MIN_N]
    return G


def mean_breadth(C, grouping, col, groups, set_name):
    Br = C.read("30_breadth_by_group.csv", required=False)
    out = {}
    if Br is not None:
        b = Br[Br.grouping == grouping]
        out = dict(zip(b.group.astype(str), b.mean_principles))
    if not out and col in C.S.docs:
        m = C.S.sets[set_name]; per = C.S.B[m].sum(axis=1); g = C.S.docs.loc[m, col].astype(str)
        out = per.groupby(g).mean().to_dict()
    return [out.get(str(x), np.nan) for x in groups]


def group_block(C, d, folder, title, what, grouping, col, set_name, setdesc, order=None):
    G = group_sizes(C, folder)
    if order:
        G = G.assign(o=G.group.map({v: i for i, v in enumerate(order)}).fillna(99)).sort_values(["o", "n"], ascending=[True, False])
    else:
        G = G.sort_values("n", ascending=False)
    VR = C.read(f"{folder}/versus_rest.csv")
    mb = mean_breadth(C, grouping, col, G.group, set_name)
    T = pd.DataFrame({what: G.group.map(label), "n": G.n.map(cnt),
                      "Supplementary": [pct(s / n) for s, n in zip(G.n_supplementary, G.n)],
                      "Mean principles": [num(x, 1) for x in mb],
                      "Most distinctive principles (share vs rest)": [top_list(distinctive(VR, g, 4), lambda r: share_pair(C, r)) for g in G.group]})
    if not G.n_supplementary.any():
        T = T.drop(columns="Supplementary")
    note = (f"{setdesc}; groups with at least {MIN_N} normative sources (n). Supplementary: share of the group's sources that are "
            "supplementary documents. Distinctive: largest positive differences against all other groups among differences that are "
            "notable (BH q < 0.05 and at least 5 points or an odds ratio beyond 1.5/0.67). " + STAR)
    d.add(f"{title}: what each states most, compared with the rest", T, note)
    T2 = pd.DataFrame({what: G.group.map(label), "n": G.n.map(cnt),
                       "Least stated compared with the rest (share vs rest)": [top_list(distinctive(VR, g, 4, False), lambda r: share_pair(C, r)) for g in G.group]})
    d.add(f"{title}: what each states least, compared with the rest", T2, note.replace("largest positive", "most negative"))


def t05(C, d):
    group_block(C, d, "groups_voice", "Table 5. Voices", "Voice", "voice", "voice", "plus_normative",
                "Normative sources of the main corpus plus supplementary documents", VOICE_ORDER)


def country_names(C):
    D = C.S.docs
    out = {"EU": "European Union (body)", "INT": "International"}
    if "country" in D:
        c = D[D.country.astype(str).str.len() > 3].groupby("iso2").country.agg(lambda s: s.value_counts().index[0])
        out = {**c.to_dict(), **out}
    return out


def t06(C, d):
    for folder, ttl, what, grouping, col in (("groups_wb_region", "Table 6a. World Bank regions", "Region", "wb_region", "wb_region"),
                                              ("groups_income", "Table 6b. Income groups", "Income group", "income", "income"),
                                              ("groups_north_south", "Table 6c. High income and low and middle income", "Group", "north_south", "north_south")):
        d.part(lambda: group_block(C, d, folder, ttl, what, grouping, col, "normative", "Normative sources of the main corpus"))

    def countries():
        G = C.read("groups_country/group_sizes.csv")
        G = G[G.group.isin(set(C.S.docs.iso2.astype(str))) & (G.n >= MIN_N)].sort_values("n", ascending=False).head(12)
        VR = C.read("groups_country/versus_rest.csv"); names = country_names(C)
        T = pd.DataFrame({"Country": [names.get(g, g) for g in G.group], "n": G.n.map(cnt),
                          "Most distinctive principles (share vs rest)": [top_list(distinctive(VR, g, 3), lambda r: share_pair(C, r)) for g in G.group]})
        d.add("Table 6d. The twelve countries with the most normative sources", T,
              "Normative sources of the main corpus (n per country); compared with all other sources. Distinctive as in Table 6a. " + STAR)
    d.part(countries)


def t07(C, d):
    for kind, ttl, what in (("type", "Table 7a. Kinds of physical AI", "Kind of physical AI"), ("sector", "Table 7b. Sectors", "Sector")):
        def one(kind=kind, ttl=ttl, what=what):
            Pv = C.read(f"embodiment_sector/prevalence_{kind}.csv")
            n = Pv.groupby("group").n.first().sort_values(ascending=False)
            n = n[n >= 30]
            VR = C.read(f"embodiment_sector/versus_rest_{kind}.csv")
            T = pd.DataFrame({what: n.index.map(label), "n": n.map(cnt).values,
                              "Most distinctive principles (share vs other physical-AI sources)":
                                  [top_list(distinctive(VR, g, 4), lambda r: share_pair(C, r)) for g in n.index]})
            d.add(f"{ttl} with at least 30 sources", T,
                  "Normative physical-AI sources of the main corpus; a source can name several kinds or sectors. Each group is compared "
                  "with the other physical-AI sources; notable differences (BH q < 0.05 and at least 5 points or OR beyond 1.5/0.67). " + STAR)
        d.part(one)


def t08(C, d):
    S = C.S; D = S.docs; st = S.sets
    per = D.period.astype(str).where(D.period.astype(str).isin(PERIOD_ORDER), "undated")
    rows = []
    for p in PERIOD_ORDER + ["undated"]:
        m = per == p
        rows.append([label(p) if p == "undated" else p, cnt((st["main"] & m).sum()), cnt((st["physical"] & m).sum()),
                     cnt((st["normative"] & m).sum()), cnt((st["normative"] & st["physical"] & m).sum())])
    d.add("Table 8a. Sources by period", pd.DataFrame(rows, columns=["Period", "Main set", "Physical AI", "Normative", "Normative, physical AI"]),
          f"Main set, n = {cnt(st['main'].sum())}; period from the year of issue.")
    Tr = C.read("time/trends.csv"); PP = C.read("time/period_principles.csv")
    for sub in sorted(Tr.subset.unique(), key=lambda s: "physical" not in s):
        X = Tr[(Tr.subset == sub) & (Tr.status == "ok")]
        flag = X.notable.astype(str).str.lower().eq("true") if "notable" in X else X.q < 0.05
        X = X[flag]
        subs = ["physical"] if "physical" in sub else list(PP.subset.unique())
        Q = PP[PP.subset.isin(subs)].groupby(["period", "principle"])[["n", "k"]].sum().reset_index()
        npp = Q.groupby("period").n.first()
        okp = [p for p in PERIOD_ORDER if npp.get(p, 0) >= 30]
        if not okp:
            continue
        first, last = okp[0], okp[-1]
        sh = {p: Q[Q.period == p].set_index("principle") for p in (first, last)}
        nsub = int(Tr[Tr.subset == sub].n.max())
        sub = sub.replace("physical normative", "normative physical-AI")
        for asc, word in ((False, "rising"), (True, "falling")):
            Y = X[(X.or_per_year > 1) if not asc else (X.or_per_year < 1)].sort_values("or_per_year", ascending=asc).head(10)
            if Y.empty:
                d.add(f"Table 8b. Principles {word} fastest, {sub} sources", "No principle passes the threshold.", "")
                continue
            cell = lambda p, pid: pct(sh[p].k.get(pid, 0) / sh[p].n.get(pid, np.nan), sh[p].k.get(pid, 0))
            T = pd.DataFrame({"Principle": [C.pname(i) for i in Y.principle],
                              "Odds ratio per year (95% CI)": [f"{num(o)} ({num(l)}–{num(h)})" for o, l, h in zip(Y.or_per_year, Y.lo, Y.hi)],
                              "q": Y.q.map(pval), f"Share {first}": [cell(first, i) for i in Y.principle],
                              f"Share {last}": [cell(last, i) for i in Y.principle]})
            d.add(f"Table 8b. Principles {word} fastest, {sub} sources", T,
                  f"Dated {sub} sources (n = {cnt(nsub)}); logistic trend on year of issue from 2015, with controls for kind of voice (and physical-AI focus where both kinds of source are pooled). Only notable trends (BH q < 0.05 and "
                  f"odds ratio per year beyond the notability threshold of the analysis). Shares in the first and last period with "
                  f"at least 30 normative sources (n = {cnt(npp[first])} and {cnt(npp[last])}). The fitted trend can differ in direction from the change between these two "
                  f"periods when a principle peaked in the periods between or when the first period holds sources older than 2015. " + STAR)


def t09(C, d):
    def rich():
        R = C.read("30_richness_by_group.csv"); R = R[(R.grouping == "voice") & (R.n_normative >= MIN_N)]
        mb = mean_breadth(C, "voice", "voice", R.group, "plus_normative")
        sizes = sorted({int(m) for m in (re.findall(r"hill1_rare(\d+)$", c) for c in R.columns) for m in m})
        T = pd.DataFrame({"Voice": R.group.map(label), "n": R.n_normative.map(cnt), "Richness": R.hill0.map(lambda x: num(x, 0)),
                          "Hill 1": R.hill1.map(lambda x: num(x, 0)), "Hill 2": R.hill2.map(lambda x: num(x, 0))})
        extra = ""
        if sizes:
            z = max(sizes)
            T[f"Hill 1 at {z} sources (95% interval)"] = [f"{num(v, 0)} ({num(l, 0)}–{num(h, 0)})" if not isnan(v) else f"n < {z}"
                                                          for v, l, h in zip(R[f"hill1_rare{z}"], R[f"hill1_rare{z}_lo"], R[f"hill1_rare{z}_hi"])]
            extra = f" Rarefied: expected Hill 1 in random draws of {z} sources."
        T["Mean principles"] = [num(x, 1) for x in mb]
        d.add("Table 9a. Diversity of principles by voice", T,
              "Normative sources of the main corpus plus supplementary documents, voices with at least 15. Richness: principles "
              "stated by at least one source; Hill 1 and Hill 2: effective numbers of principles (exponential Shannon, inverse "
              "Simpson)." + extra + " Mean principles: per normative source.")
    d.part(rich)

    def perm():
        P = C.read("30_permanova.csv")
        T = pd.DataFrame({"Factor": P.grouping.map(label), "Within": P.within.map(label), "Sources": P.n_sources_tested.map(cnt),
                          "Groups": P.n_groups.map(cnt), "R²": P.R2.map(lambda x: num(x, 3)), "p": P.p.map(pval),
                          "Dispersion test p": P.dispersion_p.map(pval)})
        d.add("Table 9b. How much of the variation in principles each factor accounts for (PERMANOVA)", T,
              f"Random subsample of normative sources (Jaccard distances; {cnt(P.permutations.iloc[0])} permutations). R²: share of "
              "variation between groups. A small dispersion p means the groups also differ in spread, so R² mixes location and spread.")
    d.part(perm)

    def loo():
        L = C.read("30_leave_one_out.csv"); L = L[(L.grouping == "voice") & (L.n_removed >= MIN_N)]
        def names(s, k):
            if isnan(s) or not str(s).strip():
                return "–"
            parts = [C.pname(raw=x) for x in str(s).split("; ") if x.strip()]
            return "; ".join(parts[:6]) + (f"; and {len(parts) - 6} more" if len(parts) > 6 else "")
        T = pd.DataFrame({"Voice removed": L.removed.map(label), "n": L.n_removed.map(cnt), "Share of sources": L.share_of_sources_removed.map(pct),
                          "Principles losing over half their sources": L.n_principles_more_than_halved.map(cnt),
                          "Which (up to six)": [names(s, k) for s, k in zip(L.principles_more_than_halved, L.n_principles_more_than_halved)]})
        d.add("Table 9c. Principles that depend on one voice", T,
              "Normative sources of the main corpus plus supplementary documents. For each voice: how many principles would lose more "
              "than half of the sources stating them if the voice were removed.")
    d.part(loo)

    def beta():
        Bd = C.read("30_beta_distances.csv"); Bd = Bd[(Bd.grouping == "voice") & (Bd.n_a >= MIN_N) & (Bd.n_b >= MIN_N)]
        for asc, w in ((True, "closest"), (False, "farthest apart")):
            X = Bd.sort_values("bray_curtis", ascending=asc).head(6)
            T = pd.DataFrame({"Voice": X.group_a.map(label), "n": X.n_a.map(cnt), "Other voice": X.group_b.map(label), "n ": X.n_b.map(cnt),
                              "Bray-Curtis distance": X.bray_curtis.map(num)})
            d.add(f"Table 9d. Pairs of voices {w}", T,
                  "Distance between the voices' principle profiles (shares of normative sources stating each principle); 0 identical, "
                  "1 nothing in common. Voices with at least 15 normative sources.")
    d.part(beta)


def type_label(C, s):
    s = str(s)
    m = re.match(r"^(T\d+):\s*(.*)$", s)
    head, rest = (m.group(1), m.group(2)) if m else ("", s)
    rest = " / ".join(C.pname(raw=x) for x in rest.split(" / "))
    return f"{head}: {rest}" if head else rest


def t10(C, d):
    def types():
        Z = C.read("31_type_sizes.csv"); Pr = C.read("31_type_profiles.csv"); Co = C.read("31_composition.csv")
        tshare = dict(zip(Z.type, Z.share))

        def over(t, var, k):
            X = Co[(Co.type == t) & (Co.variable == var) & (Co.n_group >= MIN_N) & (Co.n >= MIN_K)].copy()
            X["ratio"] = X.share_of_group / tshare[t]
            X = X[X.ratio > 1].sort_values("ratio", ascending=False).head(k)
            return "; ".join(f"{label(g)} ({num(r, 1)}×)" for g, r in zip(X.group, X.ratio)) or "–"
        prof = lambda t: "; ".join(C.pname(p) for p in Pr[(Pr.type == t) & (Pr.which == "highest lift")].sort_values("rank").principle.head(6))
        physvar = next((v for v in Co.variable.unique() if "physical" in v), None)
        T = pd.DataFrame({"Type": Z.working_name.map(lambda s: type_label(C, s)), "n": Z.n_sources.map(cnt), "Share": Z.share.map(pct),
                          "Most characteristic principles": Z.type.map(prof), "Voices over-represented": Z.type.map(lambda t: over(t, "voice", 2)),
                          "Regions over-represented": Z.type.map(lambda t: over(t, "wb_region", 2))})
        if physvar:
            T["Physical or general"] = Z.type.map(lambda t: over(t, physvar, 1))
        d.add("Table 10a. Types of normative profile", T,
              f"Normative sources clustered on their principles (n = {cnt(Z.n_sources.sum())}); the type name lists its three "
              "defining principles. Characteristic principles: highest lift (share in the type over share overall). Over-represented: "
              "the group's share in the type divided by the type's overall share (groups with at least 15 sources and 5 in the type).")
    d.part(types)

    def sel():
        M = C.read("31_model_selection.csv")
        chosen = M[M.chosen.astype(str).str.lower() == "true"]
        meth = chosen.method.iloc[0] if len(chosen) else M.method.iloc[0]
        X = M[M.method == meth]
        T = pd.DataFrame({"Types (k)": X.k.map(cnt), "Stability (ARI ± sd)": [f"{num(a)} ± {num(s, 3)}" for a, s in zip(X.stability_ari, X.stability_ari_sd)],
                          "Silhouette": X.silhouette.map(lambda x: num(x, 3)), "Smallest type": X.smallest_type_share.map(pct),
                          "Largest type": X.largest_type_share.map(pct), "Chosen": np.where(X.chosen.astype(str).str.lower() == "true", "yes", "")})
        d.add(f"Table 10b. Choice of the number of types ({meth.upper() if len(meth) <= 4 else meth})", T,
              "Stability: mean adjusted Rand index between solutions on resampled sources. Silhouette on Jaccard distances. "
              "Other methods are in the result files.")
    d.part(sel)

    def cooc():
        P = C.read("31_cooccurrence_top.csv")
        P = P[P.direction == "positive"] if "direction" in P else P
        P = P.sort_values("phi", ascending=False).head(15)
        T = pd.DataFrame({"Principle": [C.pname(a) for a in P.principle_a], "Stated with": [C.pname(b) for b in P.principle_b],
                          "Sources stating both": P.n_both.map(cnt), "Phi": P.phi.map(num), "Lift": P.lift.map(lambda x: num(x, 1))})
        d.add("Table 10c. The fifteen strongest co-occurrences", T,
              "Normative sources of the main corpus. Phi: correlation of the two 0/1 codes; lift: observed over expected joint share.")
    d.part(cooc)


def t11(C, d):
    def backing():
        Bk = C.read("32_value_mechanism_backing.csv")
        Bk = Bk[(Bk.n_sources >= 40) & Bk.mech_backing.notna()]
        Op = C.read("32_operationalisation_table.csv", required=False)
        prev = {}
        if Op is not None:
            o = Op[Op.scope == Op.scope.iloc[0]]
            prev = dict(zip(o.principle, o.prevalence))
        has_or = "adj_log_odds" in Bk
        for asc, w in ((False, "best"), (True, "least")):
            X = Bk.sort_values("mech_backing", ascending=asc).head(12)
            T = pd.DataFrame({"Value": [C.pname(p) for p in X.principle], "Sources": X.n_sources.map(cnt),
                              "Prevalence": [pct(prev.get(p, np.nan)) for p in X.principle],
                              "With any mechanism": X.mech_backing.map(pct), "Sources without the value": X.backing_without_value.map(pct)})
            if has_or:
                T["Adjusted odds ratio"] = X.adj_log_odds.map(lambda x: num(math.exp(x)) if not isnan(x) else "–")
                T["q"] = X.adj_q.map(pval)
            d.add(f"Table 11a. Values {w} backed by mechanisms", T,
                  f"Values stated by at least 40 normative sources of the main corpus. With any mechanism: share of the sources stating "
                  "the value that also state at least one assurance or enforcement mechanism; compared with normative sources that do "
                  "not state the value. Prevalence: share of the main set." + (" Adjusted odds ratio: logistic model adjusted for the "
                  "number of principles, standard errors clustered by organization; q across values." if has_or else ""))
    d.part(backing)

    def hard_voice():
        V = C.read("32_voices_operationalise.csv"); V = V[V.n_normative >= MIN_N]
        V = V.assign(o=V.voice.map({v: i for i, v in enumerate(VOICE_ORDER)}).fillna(99)).sort_values("o")
        T = pd.DataFrame({"Voice": V.voice.map(label), "n": V.n_normative.map(cnt), "Any mechanism": V.share_any_mechanism.map(pct),
                          "Statements with a mode": V.n_hardness_base.map(cnt), "Binding": V.hardness.map(pct)})
        d.add("Table 11b. Hardness by voice", T,
              "Normative sources of the main corpus plus supplementary documents. Any mechanism: share of sources stating at least one "
              "mechanism. Binding: share of the voice's principle statements phrased as binding obligations.")
    d.part(hard_voice)

    def hard_family():
        H = C.read("32_hardness_by_principle.csv")
        H = H.assign(fam=H.family)
        rows = []
        for f in C.fam_order:
            r = [C.fname(f)]
            for sc in ("all", "physical", "general"):
                x = H[(H.fam == f) & (H.scope == sc)]
                b, k = x.n_hardness_base.sum(), x.n_binding.sum()
                r += ([cnt(b)] if sc == "all" else []) + [pct(k / b if b else np.nan, k)]
            rows.append(r)
        T = pd.DataFrame(rows, columns=["Family", "Statements", "Binding, all", "Physical AI", "General AI"])
        d.add("Table 11c. Hardness by family", T,
              "Principle statements of the first reading in main-corpus sources, pooled over the family's principles. Binding: share "
              "phrased as binding obligations. " + STAR)
    d.part(hard_family)

    def duty():
        Du = C.read("32_duty_bearers_by_principle.csv")
        cols = [c for c in Du.columns if c not in ("principle", "name", "family", "n_statements")]
        w = Du.n_statements
        sh = {c: (Du[c] * w).sum() / w.sum() for c in cols}
        T = pd.DataFrame({"Duty-bearer": [label(c) for c in sh], "Share of statements": [pct(v) for v in sh.values()]})
        T = T.iloc[np.argsort([-v for v in sh.values()])]
        d.add("Table 11d. Who is asked to act", T,
              f"Principle statements of the first reading (n = {cnt(w.sum())}), by the duty-bearer the statement names. The result "
              "files give no physical versus general split.")
    d.part(duty)

    def by_mech():
        V = C.read("32_value_by_mechanism.csv")
        rows = []
        for m, g in V.groupby("mechanism", sort=False):
            g = g.sort_values("n_both", ascending=False).head(3)
            rows.append([C.pname(m, g.mechanism_name.iloc[0]),
                         "; ".join(f"{C.pname(v)} ({cnt(n)}; lift {num(l, 1)})" for v, n, l in zip(g.value, g.n_both, g.lift))])
        rows.sort(key=lambda r: r[0])
        d.add("Table 11e. Values each mechanism most often accompanies", pd.DataFrame(rows, columns=["Mechanism", "Values most often stated with it (sources; lift)"]),
              "Normative sources of the main corpus stating both the mechanism and the value; lift: joint share over the product of the two shares.")
    d.part(by_mech)


def t12(C, d):
    def pairs(file, k, ttl, fam):
        P = C.read(f"34_tensions_gaps/{file}")
        P = P[P.n_tensions.notna()].sort_values("n_tensions", ascending=False).head(k)
        note = ("Value conflicts named in main-corpus sources and classified afterwards; shares of the pair's tensions. Pairs with "
                "fewer than 5 sources are suppressed in the result file.")
        if P.empty:
            d.add(ttl, "No pair reaches 5 sources in the result file.", note)
            return
        nm = (lambda i, r: C.fname(i, r)) if fam else (lambda i, r: C.pname(i, r))
        T = pd.DataFrame({"First": [nm(x, r) for x, r in zip(P.x, P.x_name)], "Second": [nm(y, r) for y, r in zip(P.y, P.y_name)],
                          "Sources": P.n_sources.map(cnt5), "Tensions": P.n_tensions.map(cnt), "First prevails": P.share_x_prevails.map(pct),
                          "Second prevails": P.share_y_prevails.map(pct), "Balanced": P.share_balanced.map(pct), "Left open": P.share_left_open.map(pct)})
        d.add(ttl, T, note)
    d.part(lambda: pairs("tension_principle_pairs.csv", 12, "Table 12a. Principles most often in tension", False))
    d.part(lambda: pairs("tension_family_pairs.csv", 10, "Table 12b. Families most often in tension", True))

    def wl():
        W = C.read("34_tensions_gaps/tension_winners_losers.csv")
        W = W[W.n_tensions_involved >= 30]
        note = "Principles involved in at least 30 classified tensions; win share: share of settled tensions in which it prevails."
        if W.empty:
            d.add("Table 12c. Principles that prevail and yield", "No principle is involved in 30 or more classified tensions.", note)
            return
        for asc, w in ((False, "most often prevail"), (True, "most often yield")):
            X = W.sort_values("win_share", ascending=asc).head(8)
            d.add(f"Table 12c. Principles that {w}", pd.DataFrame({"Principle": [C.pname(p) for p in X.principle], "Tensions": X.n_tensions_involved.map(cnt),
                                                                     "Settled": X.n_settled.map(cnt5), "Wins": X.wins.map(cnt5), "Losses": X.losses.map(cnt5),
                                                                     "Win share": X.win_share.map(pct)}), note)
    d.part(wl)

    def gtypes():
        G = C.read("34_tensions_gaps/gap_types_by_group.csv")
        cols = [("all", None, "All")] + [("physical", g, label(g)) for g in G[G.grouping == "physical"].group.unique()]
        types = list(G[G.grouping == "all"].sort_values("k", ascending=False).type) or list(G.type.unique())
        ns, out = [], {"Gap type": [label(t) for t in types]}
        for grouping, grp, name in cols:
            X = G[(G.grouping == grouping) & ((G.group == grp) if grp else True)].set_index("type")
            n = X.n.iloc[0] if len(X) else np.nan
            ns.append(f"{name} {cnt(n)}")
            if isnan(n) or n < MIN_N:
                continue
            out[f"{name} (n = {cnt(n)})"] = [("<5" if isnan(X.k.get(t, np.nan)) else pct(X.share.get(t, np.nan))) if t in X.index else "0" for t in types]
        d.add("Table 12d. Kinds of governance gap named", pd.DataFrame(out),
              "Share of main-corpus sources naming at least one governance gap that name a gap of this kind (sources: " + ", ".join(ns) +
              f"; groups under {MIN_N} sources not shown). <5: fewer than 5 sources, suppressed in the result file.")
    d.part(gtypes)

    def gint():
        G = C.read("34_tensions_gaps/gap_intensity_top20.csv")
        src = "top-20 file"
        if G.empty:
            G = C.read("34_tensions_gaps/gap_intensity_principles.csv")
            G = G[(G.set == G.set.iloc[0]) & (G.n_gap_sources >= MIN_K)]
            src = "principle file (the top-20 file is empty)"
        G = G.sort_values("gap_intensity", ascending=False).head(15)
        note = "Main-corpus sources naming a gap that concerns the principle, per 100 sources expressing it. "
        if G.empty:
            d.add("Table 12e. Principles with the most gaps", "No principle has 5 or more gap-naming sources in the result files.", note)
            return
        d.add("Table 12e. Principles with the most gaps", pd.DataFrame({"Principle": [C.pname(p) for p in G.principle],
                                                                        "Sources naming a gap": G.n_gap_sources.map(cnt5),
                                                                        "Sources expressing it": G.n_expressing.map(cnt),
                                                                        "Gaps per 100": G.gap_intensity.map(lambda x: num(x, 1))}), note + f"From the {src}.")
    d.part(gint)


FIELDS = ["normative_foundations", "harms_addressed", "protected_groups", "participation", "robot_framing", "stance"]


def t13(C, d):
    cov = C.read("33_context_fields/coverage.csv", required=False)
    for f in FIELDS:
        def one(f=f):
            P = C.read(f"33_context_fields/{f}_physical_vs_general.csv").sort_values("share_all", ascending=False).head(12)
            T = pd.DataFrame({label(f).split(" ")[0] if False else "Category": P.option.map(label), "All": P.share_all.map(pct),
                              "Physical AI": [pct(s, k) for s, k in zip(P.share_physical, P.k_physical)],
                              "General AI": [pct(s, k) for s, k in zip(P.share_general, P.k_general)], "Difference": P.diff_pp.map(pp),
                              "Notable": np.where(P.notable.astype(str).str.lower() == "true", "yes", "")})
            n = ""
            if cov is not None and f in set(cov.field):
                c = cov.set_index("field").loc[f]
                n = f" (n = {cnt(c.n_normative)}; physical AI {cnt(c.n_physical)}, general AI {cnt(c.n_general)})"
            d.add(f"Table 13. {label(f)}", T, f"Share of normative main-corpus sources{n} naming the category; a source can name several. "
                                              "Notable: BH q < 0.05 and at least 5 points or OR beyond 1.5/0.67. " + STAR)
        d.part(one)

    def distinct():
        cols, voices, sizes = {}, None, {}
        for f in FIELDS:
            X = C.read(f"33_context_fields/{f}_distinctive.csv", required=False)
            if X is None:
                continue
            X = X[(X.grouping == "voice") & (X.n_a >= MIN_N)]
            sizes.update(dict(zip(X.group, X.n_a)))
            fl = X[(X.notable.astype(str).str.lower() == "true") & (X.diff_pp > 0)].sort_values("diff_pp", ascending=False).drop_duplicates("group")
            cols[label(f)] = {g: f"{label(o)} ({pp(x)})" for g, o, x in zip(fl.group, fl.option, fl.diff_pp)}
        if not cols:
            raise Missing("33_context_fields/*_distinctive.csv")
        vs = sorted(sizes, key=lambda v: VOICE_ORDER.index(v) if v in VOICE_ORDER else 99)
        T = pd.DataFrame({"Voice": [label(v) for v in vs], "n": [cnt(sizes[v]) for v in vs],
                          **{c: [m.get(v, "–") for v in vs] for c, m in cols.items()}})
        d.add("Table 13g. The most distinctive category of each field, by voice", T,
              "Normative sources by voice, against all other voices; the category with the largest notable positive difference "
              "(points). –: no notable positive difference.")
    d.part(distinct)


def t14(C, d):
    def top():
        P = C.read("35_instruments/top40_physical_vs_general.csv").sort_values("k_physical", ascending=False).head(20)
        T = pd.DataFrame({"Instrument": P.instrument, "Type": P.type.map(label), "Physical AI": [pcts(s, k) for s, k in zip(P.share_physical, P.k_physical)],
                          "General AI": [pcts(s, k) for s, k in zip(P.share_general, P.k_general)], "Difference": P.diff_pp.map(pp)})
        d.add("Table 14a. The twenty instruments most cited by physical-AI sources", T,
              f"Main-corpus sources (physical AI n = {cnt(P.n_physical.iloc[0])}, general AI n = {cnt(P.n_general.iloc[0])}) citing the "
              "instrument, matched against a dictionary of instruments. <5: fewer than 5 sources, suppressed in the result file. " + STAR)
    d.part(top)

    def types():
        G = C.read("35_instruments/instrument_types_by_group.csv")
        G = G[G.grouping.str.startswith("voice") & (G.n >= MIN_N)]
        order = ["any governance instrument"] + [c for c in G.groupby("column").k.sum().sort_values(ascending=False).index
                                                  if c not in ("any governance instrument", "other", "technical tool or other")]
        vs = sorted(G.group.unique(), key=lambda v: VOICE_ORDER.index(v) if v in VOICE_ORDER else 99)
        X = G.set_index(["group", "column"])
        T = pd.DataFrame({"Voice": [label(v) for v in vs], "n": [cnt(X.loc[(v, order[0]), "n"]) if (v, order[0]) in X.index else "–" for v in vs],
                          **{label(c): [pcts(X.loc[(v, c), "share"], X.loc[(v, c), "k"]) if (v, c) in X.index else "–" for v in vs] for c in order}})
        d.add("Table 14b. Kinds of instrument cited, by voice", T,
              "Main-corpus sources plus supplementary documents; share of the voice's sources citing at least one instrument of the kind. "
              "<5: fewer than 5 sources, suppressed in the result file. " + STAR)
    d.part(types)


def t15(C, d):
    def sets():
        Z = C.read("36_robustness/set_sizes.csv"); R = C.read("36_robustness/prevalence_rank_correlation.csv", required=False)
        r = R.set_index("set") if R is not None else pd.DataFrame()
        T = pd.DataFrame({"Set": Z.set.map(label), "Sources": Z.n_sources.map(cnt),
                          "Rank correlation with default": [num(r.spearman_rho.get(s), 3) if s in r.index else "–" for s in Z.set],
                          "Principles moving over 15 ranks": [cnt(r.n_rank_moves_over_15.get(s)) if s in r.index else "–" for s in Z.set]})
        d.add("Table 15a. Prevalence in alternative analysis sets", T,
              "Spearman correlation of principle prevalence in each set with the default main set (physical sets: with the default "
              "physical set).")
    d.part(sets)

    def moves():
        M = C.read("36_robustness/prevalence_rank_moves.csv")
        M = M.reindex(M.rank_change.abs().sort_values(ascending=False).index).head(10)
        d.add("Table 15b. Principles whose rank moves most", pd.DataFrame({"Set": M.set.map(label), "Principle": [C.pname(p) for p in M.principle],
                                                                            "Rank change": M.rank_change.map(lambda x: ("+" if x > 0 else MINUS if x < 0 else "") + cnt(abs(x)))}),
              "Change in prevalence rank against the default set; positive: higher (more common) in the alternative set.")
    d.part(moves)

    def lor():
        L = C.read("36_robustness/physical_general_lor_robustness.csv")
        sig = L[L.q_default < 0.05]
        rows = [["Principles differing between physical and general AI (q < 0.05)", cnt(len(sig))]]
        for alt, w in (("physical3", "physical by all three readers"), ("organisation", "organization level")):
            if f"lor_{alt}" in L:
                keep = ((np.sign(sig[f"lor_{alt}"]) == np.sign(sig.lor_default)) & (sig[f"q_{alt}"] < 0.05)).sum()
                rows.append([f"of which same sign and q < 0.05 with {w}", cnt(keep)])
                rows.append([f"Sign changes with {w} (all principles)", cnt(L[f"sign_change_{alt}"].astype(str).str.lower().eq("true").sum())])
                rows.append([f"Correlation of log odds ratios with {w}", num(L.lor_default.corr(L[f"lor_{alt}"]), 3)])
        d.add("Table 15c. The physical-versus-general contrast under alternative definitions", pd.DataFrame(rows, columns=["Check", "Value"]),
              f"Log odds ratios of each principle, physical against general AI sources, {cnt(len(L))} principles.")
    d.part(lor)

    def ovc():
        O = C.read("36_robustness/open_vs_closed_by_principle.csv")
        n = (O.k_open / O.share_open).replace([np.inf], np.nan).dropna()
        n = int(round(n.median())) if len(n) else np.nan
        r = O.share_open.corr(O.share_closed); rho = O.share_open.corr(O.share_closed, method="spearman")
        X = O.reindex(O.diff_pp_closed_minus_open.abs().sort_values(ascending=False).index).head(10)
        T = pd.DataFrame({"Principle": [C.pname(p) for p in X.principle], "Open": [pct(s, k) for s, k in zip(X.share_open, X.k_open)],
                          "Closed": [pct(s, k) for s, k in zip(X.share_closed, X.k_closed)], "Closed minus open": X.diff_pp_closed_minus_open.map(pp),
                          "Kappa": X.kappa.map(num)})
        d.add("Table 15d. Open and closed layers: principles that differ most", T,
              f"Sources coded in both layers (n = {cnt(n)}). Across all {cnt(len(O))} principles the shares correlate at Pearson "
              f"r = {num(r, 3)} (Spearman {num(rho, 3)}); median kappa {num(O.kappa.median())}. " + STAR)
    d.part(ovc)

    def conc():
        H = C.read("36_robustness/dominant_hosts.csv"); Z = C.read("36_robustness/set_sizes.csv", required=False)
        org = Z[Z.set.str.contains("organi")].n_sources.iloc[0] if Z is not None and Z.set.str.contains("organi").any() else C.S.docs.host[C.S.sets["main"]].nunique()
        H = H.sort_values("rank")
        rows = [["Organizations in the main set", cnt(org)], ["Share of the largest organization", pct(H.share_of_main.iloc[0])]]
        for k in (5, 10, len(H)):
            if len(H) >= k:
                rows.append([f"Share of the {k} largest", pct(H.cumulative_share.iloc[k - 1])])
        d.add("Table 15e. Concentration of sources", pd.DataFrame(rows, columns=["Measure", "Value"]),
              "Main set, organization as in the robustness analysis (the first issuer named; the web host when none is named); organizations are not named.")
    d.part(conc)


def t16(C, d):
    vdir = os.path.join(C.res, "voice_adds")
    if not os.path.exists(os.path.join(vdir, "blocks.csv")):
        print("    voice_adds missing: running 37_voice_adds.py")
        os.system(f"cd {os.path.dirname(os.path.abspath(__file__))} && nice python3 37_voice_adds.py --layer {C.layer} --tables {C.tables}")
    Bl = C.read("voice_adds/blocks.csv"); BP = C.read("voice_adds/block_principles.csv")
    fine = Bl[(Bl.from_supplement > 0.5 * Bl.normative_sources) & ~Bl.block.str.lower().str.startswith("all ")]
    rows = []
    for b, n in zip(fine.block, fine.normative_sources):
        X = BP[BP.block == b].sort_values(["k", "share"], ascending=False).head(8)
        rows.append([label(b) + ("†" if n < MIN_N else ""), cnt(n),
                     "; ".join(f"{C.pname(p)}: {cnt(k)}{'*' if k < MIN_K else ''} of {cnt(n)} ({pct(e)})" for p, k, e in zip(X.principle, X.k, X.est_share))])
    est = Bl[Bl.block == "establishment"].normative_sources
    d.add("Table 16a. The most stated principles of each thin-voice block", pd.DataFrame(rows, columns=["Block", "n", "Most stated principles: sources (establishment share)"]),
          "Normative sources, main corpus plus supplementary documents; blocks drawn mainly from the purposive supplement, so shares describe "
          "the documents collected. Establishment: governments, regulators, intergovernmental bodies, standards bodies, industry and academia "
          f"in the main corpus (n = {cnt(est.iloc[0]) if len(est) else '–'}). † fewer than 15 normative sources: read as examples. " + STAR)

    def carried():
        Ca = C.read("voice_adds/carried.csv").sort_values("ratio", ascending=False).head(25)
        T = pd.DataFrame({"Principle": [C.pname(p) for p in Ca.principle], "Thin voices": [pct(s, k) for s, k in zip(Ca.thin_share, Ca.sources_thin)], "Establishment": Ca.est_share.map(pct),
                          "Ratio": Ca.ratio.map(lambda x: num(x, 1)), "Sources stating it": Ca.sources_all.map(cnt),
                          "From thin voices": Ca.share_of_sources_from_thin_voices.map(pct)})
        nt = Bl[Bl.block.str.lower().str.startswith("all ")].normative_sources
        d.add("Table 16b. Principles carried by thin voices", T,
              f"Share of thin-voice normative sources (n = {cnt(nt.iloc[0]) if len(nt) else '–'}) and of establishment sources stating the "
              "principle; ratio of the two. From thin voices: share of all sources stating it (main corpus plus supplement) that are thin-voice sources. " + STAR)
    d.part(carried)


# ---------------------------------------------------------------- supplement
def by_family(C, d, title, frame, note):
    """frame: data frame indexed by principle id; one table per family in codebook order."""
    for f in C.fam_order:
        ids = [i for i in C.S.ids if C.S.family[i] == f and i in frame.index]
        if ids:
            d.add(f"{title}: {C.fname(f)}", frame.loc[ids].reset_index(drop=True), note)


def s01(C, d):
    P, base = prev_norm(C, C.read("prevalence/principles.csv"))
    P = P.set_index("principle")
    kap = reliability(C)
    F = pd.DataFrame({"ID": P.index, "Principle": [C.pname(i) for i in P.index], "Scope": P.scope.map(label), "Origin": P.origin.map(label),
                      "All": [pct(s, k) for s, k in zip(P.nshare, P.k)], "Physical AI": [pct(s, k) for s, k in zip(P.physical_nshare, P.physical_k)],
                      "General AI": [pct(s, k) for s, k in zip(P.general_nshare, P.general_k)], "Difference": P.ndiff.map(pp),
                      "Emphasized": P.share_emphasised.map(pct), "Sources": P.k.map(cnt)}, index=P.index)
    knote = ""
    if kap is not None:
        F["Kappa"] = [num(kap.kappa.get(i)) if i in kap.index else "–" for i in P.index]
        knote = " Kappa: agreement between the small and mid-sized coder on a reliability sample (–: too rare to estimate)."
    by_family(C, d, "Table S1. All principles", F, f"Share of {base}. Sources: number of normative sources expressing it. " + STAR + knote)


def wide(C, d, title, P, groups, gname, note, colname="group"):
    X = P[P[colname].isin(groups)]
    sh = X.pivot(index="principle", columns=colname, values="share"); k = X.pivot(index="principle", columns=colname, values="k")
    n = X.groupby(colname).n.first()
    F = pd.DataFrame({"Principle": [C.pname(i) for i in sh.index]}, index=sh.index)
    for g in groups:
        F[f"{label(g)} ({cnt(n[g])})"] = [pct(s, kk) for s, kk in zip(sh[g], k[g])]
    by_family(C, d, title, F, note)


def s02(C, d):
    S = C.S; m = S.sets["plus_normative"]; D = S.docs[m]; B = S.B[m]
    fam = pd.DataFrame({f: B[[i for i in S.ids if S.family[i] == f]].max(axis=1) for f in C.fam_order})
    vs = [v for v in VOICE_ORDER if (D.voice == v).sum() >= MIN_N]
    T = pd.DataFrame({"Family": [C.fname(f) for f in C.fam_order]})
    for v in vs:
        g = fam[D.voice == v]
        T[f"{label(v)} ({cnt(len(g))})"] = [pct(g[f].mean(), g[f].sum()) for f in C.fam_order]
    d.add("Table S2. Families by voice", T,
          "Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head) expressing at least one "
          "principle of the family; computed from the document-by-principle matrix. Families in rows so the table fits the page. " + STAR)


def s03(C, d):
    G = group_sizes(C, "groups_voice")
    vs = sorted(G.group, key=lambda v: VOICE_ORDER.index(v) if v in VOICE_ORDER else 99)
    wide(C, d, "Table S3. Principles by voice", C.read("groups_voice/prevalence.csv"), vs, "Voice",
         "Share of the voice's normative sources (main corpus plus supplementary documents; n in the column head). " + STAR)


def s04(C, d):
    G = group_sizes(C, "groups_wb_region").sort_values("n", ascending=False)
    wide(C, d, "Table S4. Principles by World Bank region", C.read("groups_wb_region/prevalence.csv"), list(G.group), "Region",
         "Share of the region's normative main-corpus sources (n in the column head). " + STAR)


def s05(C, d):
    P = C.read("embodiment_sector/prevalence_type.csv")
    n = P.groupby("group").n.first().sort_values(ascending=False)
    wide(C, d, "Table S5. Principles by kind of physical AI", P, list(n[n >= 30].index), "Kind",
         "Share of normative physical-AI main-corpus sources naming the kind (n in the column head); kinds with at least 30 sources. " + STAR)


def s06(C, d):
    Tr = C.read("time/trends.csv")
    subs = sorted(Tr.subset.unique(), key=lambda s: "physical" not in s)
    F = pd.DataFrame({"Principle": [C.pname(i) for i in C.S.ids]}, index=C.S.ids)
    for s in subs:
        X = Tr[Tr.subset == s].set_index("principle")
        F[f"{label(s)}: odds ratio per year (95% CI)"] = [f"{num(X.or_per_year[i])} ({num(X.lo[i])}–{num(X.hi[i])})" if i in X.index and X.status[i] == "ok"
                                                          else (label(X.status[i]) if i in X.index else "–") for i in C.S.ids]
        F[f"{label(s)}: q"] = [pval(X.q[i]) if i in X.index and X.status[i] == "ok" else "–" for i in C.S.ids]
    ns = "; ".join(f"{s} n = {cnt(Tr[Tr.subset == s].n.max())}" for s in subs)
    by_family(C, d, "Table S6. Trends in all principles", F, f"Dated normative main-corpus sources ({ns}); logistic trend on year of issue from 2015 with controls for kind of voice and physical-AI focus, BH q across principles.")


def reliability(C):
    path = os.path.join(STUDY, "reliability_pass2_by_principle.csv")
    if not os.path.exists(path):
        return None
    R = retry(lambda: pd.read_csv(path))
    return R.drop_duplicates("id").set_index("id")


def s07(C, d):
    R = reliability(C)
    if R is None:
        raise Missing("reliability_pass2_by_principle.csv")
    n = ""
    mdp = os.path.join(STUDY, "reliability_pass2.md")
    if os.path.exists(mdp):
        m = re.search(r"^## .*\((\d[\d,]*) sources\)", open(mdp).read(), re.M)
        n = f" (n = {cnt(int(m.group(1).replace(',', '')))})" if m else ""
    F = pd.DataFrame({"Principle": [C.pname(i) for i in R.index], "Share, small coder": R.share_a.map(pct), "Share, mid-sized coder": R.share_b.map(pct),
                      "Kappa": R.kappa.map(num), "AC1": R.ac1.map(num)}, index=R.index)
    missing = [C.pname(i) for i in C.S.ids if i not in R.index]
    by_family(C, d, "Table S7. Agreement between the small and mid-sized coder by principle", F,
              f"Second-pass coding of the same reliability sample of sources{n} by two coders; presence means present or emphasized. "
              "Cohen's kappa and Gwet's AC1." + (f" Not estimable (too rare): {'; '.join(missing)}." if missing else ""))


# ---------------------------------------------------------------- driver
TABLES = [("t01_corpus", t01), ("t02_families", t02), ("t03_top_principles", t03), ("t04_physical_contrast", t04), ("t05_voices", t05),
          ("t06_geography", t06), ("t07_machines", t07), ("t08_time", t08), ("t09_diversity", t09), ("t10_worldviews", t10),
          ("t11_words_and_force", t11), ("t12_tensions_gaps", t12), ("t13_context", t13), ("t14_instruments", t14),
          ("t15_robustness", t15), ("t16_voice_blocks", t16), ("s01_all_principles", s01), ("s02_voice_by_family", s02),
          ("s03_voice_by_principle", s03), ("s04_region_by_principle", s04), ("s05_type_by_principle", s05), ("s06_trends_all", s06),
          ("s07_reliability", s07)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed", choices=["closed", "open"])
    ap.add_argument("--tables", default="/home/user/work/tables")
    ap.add_argument("--out", default=os.path.join(STUDY, "paper", "tables"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    C = Ctx(a)
    print(f"layer {a.layer}: results from {C.res}")
    done = []
    for name, fn in TABLES:
        d = Doc()
        try:
            fn(C, d)
        except Missing as e:
            print(f"  {name}: skipped, missing input {e}")
            continue
        except Exception as e:
            print(f"  {name}: failed ({type(e).__name__}: {e}); {len(d.parts)} part(s) kept")
        if not d.parts:
            print(f"  {name}: skipped, no part could be built")
            continue
        text = d.text()
        open(os.path.join(a.out, name + ".md"), "w").write(text)
        done.append((name, text))
        print(f"  {name}: {len(d.parts)} table(s)")
    open(os.path.join(a.out, "ALL_TABLES.md"), "w").write(
        f"# Tables ({a.layer} layer)\n\n" + "\n".join(f"## {n}.md\n\n{t}" for n, t in done))
    print(f"wrote {len(done)} files and ALL_TABLES.md to {a.out}")


if __name__ == "__main__":
    main()
