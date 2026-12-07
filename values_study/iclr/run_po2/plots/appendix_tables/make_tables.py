#!/usr/bin/env python3
"""Generate the appendix tables of the paper from experimental_log.md and its annex.

Second version. Every number is copied verbatim from the markdown tables (or, for a few
lists that the log prints as prose, from the exact text) of raw_materials/experimental_log.md
and raw_materials/experimental_log_annex.md (detail tables of Parts I, K and L). Nothing is
recomputed or re-rounded. Only typography changes: LaTeX escaping, American spelling of
words (behaviour -> behavior, labour -> labor, organisation -> organization, emphasised ->
emphasized), math minus signs, and short column headers. The script fails loudly when an
expected table, row count, column count or text pattern is not found.

Usage: python3 make_tables.py   (writes RUN/latex/tables/<name>.tex)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.abspath(os.path.join(HERE, "..", ".."))
LOG_PATH = os.path.join(RUN, "raw_materials", "experimental_log.md")
OUT_DIR = os.path.join(RUN, "latex", "tables")

ANNEX_PATH = os.path.join(RUN, "raw_materials", "experimental_log_annex.md")

LOG_TEXT = open(LOG_PATH, encoding="utf-8").read()
LOG = LOG_TEXT.splitlines()
ANNEX_TEXT = open(ANNEX_PATH, encoding="utf-8").read()
ANNEX = ANNEX_TEXT.splitlines()


def die(msg):
    sys.stderr.write("make_tables.py: ERROR: " + msg + "\n")
    sys.exit(1)


# ----------------------------------------------------------------------------- parsing

def find_line(pattern, start=0, src=None):
    src = LOG if src is None else src
    rx = re.compile(pattern)
    for i in range(start, len(src)):
        if rx.search(src[i]):
            return i
    die("anchor not found: %r" % pattern)


def md_table(anchor, rows=None, cols=None, after=0, src=None):
    """First markdown table after the line matching `anchor` (in the log, or in `src`)."""
    src = LOG if src is None else src
    i = find_line(anchor, find_line(after, src=src) if isinstance(after, str) else after, src=src)
    j = i + 1
    while j < len(src) and not src[j].lstrip().startswith("|"):
        if src[j].startswith("#") and j > i + 1 and not src[j].startswith("######"):
            die("no table after anchor %r before next heading" % anchor)
        j += 1
    if j >= len(src):
        die("no table after anchor %r" % anchor)
    lines = []
    while j < len(src) and src[j].lstrip().startswith("|"):
        lines.append(src[j].strip())
        j += 1

    def split(line):
        return [c.strip() for c in line.strip("|").split("|")]

    header = split(lines[0])
    if not re.match(r"^\|[\s\-:|]+\|$", lines[1]):
        die("second line of table after %r is not a separator" % anchor)
    body = [split(x) for x in lines[2:]]
    if cols is not None and len(header) != cols:
        die("table after %r: expected %d columns, found %d" % (anchor, cols, len(header)))
    for r in body:
        if len(r) != len(header):
            die("table after %r: ragged row %r" % (anchor, r))
    if rows is not None and len(body) != rows:
        die("table after %r: expected %d rows, found %d" % (anchor, rows, len(body)))
    return header, body


def grab(pattern, flags=0):
    m = re.search(pattern, LOG_TEXT, flags)
    if not m:
        die("pattern not found in log: %r" % pattern)
    return m


def prose_line(prefix):
    for line in LOG:
        if line.startswith(prefix):
            return line[len(prefix):]
    die("prose line not found: %r" % prefix)


# ----------------------------------------------------------------------------- LaTeX

SPELL = [
    (r"\bbehaviour\b", "behavior"), (r"\bBehaviour\b", "Behavior"),
    (r"\blabour\b", "labor"), (r"\bLabour\b", "Labor"),
    (r"\borganisations?\b", lambda m: m.group(0).replace("organisation", "organization")),
    (r"\bemphasised\b", "emphasized"), (r"\bdefence\b", "defense"),
    (r"(\w)isation\b", r"\1ization"), (r"\b([Aa])uthoris", r"\1uthoriz"), (r"\b([Pp])rioritis", r"\1rioritiz"),
    (r"\b([Mm])inimis", r"\1inimiz"),
    (r"\bai\b", "AI"), (r"\bav\b", "AV"),
]


def tex(s):
    s = s.strip()
    for pat, rep in SPELL:
        s = re.sub(pat, rep, s)
    # protect bold and code markers
    s = s.replace("\\", r"\textbackslash{}")
    for ch in "&%#$_{}":
        s = s.replace(ch, "\\" + ch)
    s = s.replace("~", r"\textasciitilde{}").replace("^", r"\textasciicircum{}")
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"`(.+?)`", r"\\texttt{\1}", s)
    s = re.sub(r'"(.+?)"', r"``\1''", s)
    rep = {
        "\u2212": "$-$", "\u2013": "--", "\u2265": "$\\geq$", "\u00b2": "$^2$",
        "\u00e9": "\\'{e}", "\u00e1": "\\'{a}", "\u2192": "$\\rightarrow$",
        "\u00d7": "$\\times$", "\u2264": "$\\leq$",
    }
    for k, v in rep.items():
        s = s.replace(k, v)
    s = s.replace("<", "$<$").replace(">", "$>$")
    # leading ASCII minus in a number -> math minus
    s = re.sub(r"^-(?=\d)", "$-$", s)
    # trailing asterisk (fewer than 5 sources) -> superscript star
    s = re.sub(r"(?<=[\d%])\*", r"$^{*}$", s)
    for c in s:
        if ord(c) > 127:
            die("unhandled non-ASCII character %r in %r" % (c, s))
    return s


def write(name, text):
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, name + ".tex"), "w", encoding="ascii") as f:
        f.write("% Generated by make_tables.py from the experimental log and its annex. Do not edit.\n")
        f.write(text)
    MADE.append(name)


MADE = []


def longtable(name, colspec, header, rows, caption, size=r"\footnotesize",
              group_rows=None, raw_rows=False):
    """header: list of LaTeX strings; rows: list of lists of raw log strings (escaped here)."""
    ncol = len(header)
    out = []
    out.append("{%s\n\\setlength{\\tabcolsep}{3pt}\n\\begin{longtable}{%s}\n" % (size, colspec))
    out.append("\\caption{%s}\\label{tab:%s}\\\\\n\\toprule\n" % (caption, name))
    head = " & ".join(header) + " \\\\\n\\midrule\n"
    out.append(head + "\\endfirsthead\n")
    out.append("\\multicolumn{%d}{l}{\\textit{Table \\thetable{} continued}}\\\\\n\\toprule\n" % ncol)
    out.append(head + "\\endhead\n")
    out.append("\\midrule\n\\multicolumn{%d}{r}{\\textit{continued on next page}}\\\\\n\\endfoot\n" % ncol)
    out.append("\\bottomrule\n\\endlastfoot\n")
    for k, r in enumerate(rows):
        if group_rows and k in group_rows:
            if k > 0:
                out.append("\\midrule\n")
            out.append("\\multicolumn{%d}{l}{\\textit{%s}}\\\\\n" % (ncol, tex(group_rows[k])))
        if len(r) != ncol:
            die("table %s: row has %d cells, header %d: %r" % (name, len(r), ncol, r))
        cells = r if raw_rows else [tex(c) for c in r]
        out.append(" & ".join(cells) + " \\\\\n")
    out.append("\\end{longtable}\n}\n")
    write(name, "".join(out))


# ----------------------------------------------------------------------------- family ids

_, FAM = md_table(r"^\*\*Families\.\*\*", rows=17, cols=3)
FAM_ID = {}
for fid, fname, n in FAM:
    if fid:
        FAM_ID[fname.lower()] = fid
if len(FAM_ID) != 16:
    die("expected 16 families, got %d" % len(FAM_ID))


def fam_id(name):
    k = name.strip().lower()
    if k not in FAM_ID:
        die("unknown family name %r" % name)
    return FAM_ID[k]


SUPP_MARK = {"Professional body", "Civil society", "Labor", "Faith", "Indigenous"}


def mark(voice):
    return voice + "*" if voice in SUPP_MARK else voice


def tex_mark(voice):
    return tex(voice) + ("$^{\\dagger}$" if voice in SUPP_MARK else "")


DAG = (r" $^{\dagger}$: voice drawn mostly or entirely from the purposive supplement "
       r"(supplementary share: professional body 62\%, civil society 67\%, labor 100\%, "
       r"faith 98\%, Indigenous 100\%; \cref{tab:voice_most}); its row describes those documents, "
       r"not a sample.")

# ============================================================================ A. codebook

# Families table
longtable("families", "llr", ["Id", "Family", "Principles"],
          [r for r in FAM],
          "The 16 families of the codebook and the number of principles in each (codebook version 1.0).")

h, ATTR = md_table(r"^\*\*Attributes\.\*\*", rows=4, cols=2)
longtable("attributes", "@{}p{1.25in}p{4.1in}@{}", ["Attribute", "Distribution over the 128 principles"],
          ATTR,
          "Attributes of the 128 principles. Kind and scope were assigned in codebook construction; "
          "the nearest of the eleven principles of \\citet{Jobin2019GlobalLandscape} is a judgment "
          "recorded in the codebook; origin marks principles kept because thin voices state them.")

# ---------------------------------------------------------------- benchmark counts per principle
# Annex, Part I table 3: class and benchmark counts for all 128 principles.


def norm_name(x):
    x = x.strip().lower().replace("labour", "labor").replace("behaviour", "behavior")
    x = x.replace("defence", "defense")
    x = re.sub(r"(\w)isation\b", r"\1ization", x)
    x = x.replace("authoris", "authoriz").replace("minimis", "minimiz")
    return re.sub(r"\s+", " ", x)


def lead_int(cell):
    m = re.match(r"^(\d+)", cell.strip())
    if not m:
        die("no leading count in %r" % cell)
    return int(m.group(1))


hI3, I3 = md_table(r"^Denominator: N = 202 benchmarks\. 'any' = coded", rows=128, cols=12,
                   after=r"^## 3\. Per principle \(128\)", src=ANNEX)
BM = {}
for r in I3:
    pid, name, fam, cls, bcomp, strict, broad, anyc, central, strict_any, gp, gg = r
    if cls not in ("B", "P", "I"):
        die("bad class %r" % cls)
    BM[pid] = dict(name=name, fam=fam, cls=cls, bcomp=bcomp, strict=(strict == "yes"), broad=(broad == "yes"),
                   sonnet=anyc, sonnet_n=lead_int(anyc), central=lead_int(central), both=lead_int(strict_any),
                   phys=gp, gen=gg)
if sum(v["strict"] for v in BM.values()) != 29 or sum(v["broad"] for v in BM.values()) != 62:
    die("annex table 3: strict/broad counts are not 29/62")

# any-coder counts, wherever the log gives them; checked for consistency across tables
ANY = {}


def put_any(name, s_, b_, a_, where):
    k = norm_name(name)
    rec = (int(s_), int(b_), int(a_))
    if k in ANY and ANY[k] != rec:
        die("inconsistent benchmark counts for %r: %r vs %r (%s)" % (name, ANY[k], rec, where))
    ANY[k] = rec


h, STR29 = md_table(r"^##### All behaviorally testable \(strict\) principles \(29\)", rows=29, cols=9)
for r in STR29:
    put_any(r[0], r[5], r[7], r[8], "strict 29")
h, SPEC28 = md_table(r"^##### All principles specific to physical AI: governance demand and benchmarks", rows=28, cols=6)
for r in SPEC28:
    put_any(r[0], r[3], r[4], r[5], "specific 28")
h, A6L1 = md_table(r"^List \(i\), the 20 principles most prevalent", rows=20, cols=12)
for r in A6L1:
    put_any(r[2], r[9], r[10], r[11], "A6 list (i)")


def slash_list(prefix, n):
    txt = prose_line(prefix)
    items = re.findall(r"([A-Z][^;()]*?(?:\([^)]*\)[^;()]*?)*) \((\d+)/(\d+)/(\d+)\)", txt)
    if len(items) != n:
        die("slash list %r: expected %d, got %d" % (prefix, n, len(items)))
    return items


A6L2 = slash_list("List (ii) general-AI top 20: ", 20)
for a, b, c, d in A6L2:
    put_any(a, b, c, d, "A6 list (ii)")
A6L3 = slash_list("List (iii): ", 28)
for a, b, c, d in A6L3:
    put_any(a, b, c, d, "A6 list (iii)")
for k, (s_, b_, a_) in ANY.items():
    hits = [pid for pid, v in BM.items() if norm_name(v["name"]) == k]
    if len(hits) != 1:
        die("any-coder name %r not matched to one principle" % k)
    v = BM[hits[0]]
    if v["sonnet_n"] != s_ or v["both"] != b_:
        die("benchmark counts of %r differ between annex table 3 and log tables" % k)
    v["any"] = a_
# the any-coder zero list (strict, 7) and the specific zero list (13): check against ANY
for anc, n in [(r"^##### Behaviorally testable \(strict\) principles with no benchmark under the any-coder rule", 7),
               (r"^##### Principles specific to physical AI with no benchmark under the any-coder rule", 13)]:
    h, Z = md_table(anc, rows=n, cols=5)
    for r in Z:
        if ANY.get(norm_name(r[0]), (None, None, None))[2] != 0:
            die("zero list entry %r has a non-zero any-coder count" % r[0])

# agreement markers: principles with small-mid kappa below 0.60, and the two not assessed
wk = prose_line("**Weakest principles, small and mid-sized models** (kappa below 0.70): ")
LOWK = {}
for nm, k in re.findall(r"([a-z][^;]*?) (0\.\d\d)(?=;|\.)", wk):
    if float(k) < 0.60:
        LOWK[norm_name(nm)] = k
if len(LOWK) != 7:
    die("expected 7 principles with kappa below 0.60, got %d" % len(LOWK))
m = grab(r'not assessed in the main pair, because too rare in the sample, are "([^"]+)" and "([^"]+)"')
NOTASS = {norm_name(m.group(1)), norm_name(m.group(2))}

# Master table (Part G)
h, G = md_table(r"^# Part G\. Master table", rows=128, cols=11)
KIND = {"ethical_value": "EV", "right_or_entitlement": "RE", "governance_principle": "GP",
        "technical_requirement": "TR", "procedural_requirement": "PR", "policy_goal": "PG"}
SCOPE = {"general": "gen", "both": "both", "physical_ai_specific": "phys"}
ORIG = {"common": "com", "thin_voice": "thin", "minority_view": "min"}
rows, groups, last = [], {}, None
seen_low = set()
for r in G:
    pid, fam, name, kind, scope, orig, a, p, g, d, q = r
    if kind not in KIND or scope not in SCOPE or orig not in ORIG:
        die("unexpected attribute in master row %r" % r)
    if norm_name(name) != norm_name(BM[pid]["name"]):
        die("master and annex names differ for %s" % pid)
    if fam != last:
        groups[len(rows)] = fam
        last = fam
    nm = tex(name)
    if norm_name(name) in LOWK:
        nm += "$^{\\ddagger}$"
        seen_low.add(norm_name(name))
    if norm_name(name) in NOTASS:
        nm += "$^{\\circ}$"
    v = BM[pid]
    bench = "%d/%d/%s" % (v["sonnet_n"], v["both"], v["any"] if "any" in v else "--")
    if pid == "P122":
        bench += "$^{\\dagger}$"
    rows.append([tex(pid), nm, KIND[kind], SCOPE[scope], ORIG[orig], v["cls"], tex(a), tex(p), tex(g), tex(d), tex(q),
                 bench])
if seen_low != set(LOWK):
    die("not every low-kappa principle found in the master table")
longtable("master", "@{}l p{1.42in} l l l c r r r r r r@{}",
          ["Id", "Principle", "Kind", "Scope", "Orig.", "Cl.", "All", "Phys.", "Gen.", "Diff.", "$q$", "Bench."],
          rows,
          "All 128 principles by family (closed layer). Shares are of normative main-corpus sources "
          "(all 5,279; physical AI 2,018; general AI 3,261) that express the principle (coded present or "
          "emphasized). Diff.: physical minus general, percentage points. $q$: Benjamini-Hochberg adjusted "
          "$p$ of Fisher's exact test, physical against general (unadjusted), as printed in the result file. "
          "Kind: EV ethical value, RE right or entitlement, GP governance principle, TR technical "
          "requirement, PR procedural requirement, PG policy goal. Scope: gen general, phys specific to "
          "physical AI, both. Orig.: com common, thin kept because thin voices state it, min minority view. "
          "Cl.: behavioral-testability class, the majority of three models' judgments from the definition "
          "(B behavioral, P process, I institutional; \\cref{app:benchmarks}). Bench.: number of the 202 "
          "benchmarks coded as measuring the principle by the mid-sized model / by both coders / by any coder; "
          "``--'' where the log gives no any-coder count. $^{\\dagger}$: coder artifact, not a measurement "
          "(\\cref{app:benchmarks}). $^{\\ddagger}$: between-model $\\kappa$ below 0.60 (small against "
          "mid-sized model); $^{\\circ}$: too rare in the agreement sample to be assessed. Codes were assigned by "
          "language models; they have not been checked against human coders.",
          size=r"\scriptsize", group_rows=groups, raw_rows=True)

# ============================================================================ B. corpus

h, T2 = md_table(r"^\*\*Table 2\.\*\* Sources by kind of voice", rows=16, cols=6)
longtable("voices", "lrrrrr",
          ["Voice", "Main set", "Physical AI", "Normative", "Suppl.\\ added", "Used for voice comparisons"],
          T2,
          "Sources by kind of voice. Main set: readable, non-duplicate sources about AI; physical AI and "
          "normative (stating at least one principle in the closed pass) are subsets of it. Suppl.\\ added: "
          "documents of the thin-voice supplement that were new and usable (252 in all). Last column: "
          "normative sources used when voices are compared (main plus supplement; 5,529). Because the last "
          "column counts normative sources only, it need not equal main-set normative plus added: faith has "
          "1 main-set source and 43 added documents (44 sources), of which 43 are used; Indigenous has 20 "
          "added documents, of which 19 are used. Supplement-based rows describe documents collected on "
          "purpose, not a sample.",
          size=r"\footnotesize")

h, A10 = md_table(r"^## A\.10 Known data-quality problems", rows=19, cols=5)
longtable("quality", "@{}p{0.15in}>{\\raggedright\\arraybackslash}p{0.95in}>{\\raggedright\\arraybackslash}p{1.15in}>{\\raggedright\\arraybackslash}p{1.45in}>{\\raggedright\\arraybackslash}p{1.5in}@{}",
          ["\\#", "Problem", "Scale", "How it was handled", "What remains"],
          A10,
          "Known data-quality problems and how each was handled (all 19 recorded problems).",
          size=r"\scriptsize")

i = find_line(r"^\| First-pass sources and statements by set")
hdr = [c.strip() for c in LOG[i].strip("|").split("|")]
body = []
for line in LOG[i + 2:]:
    if not line.startswith("|"):
        break
    body.append([c.strip() for c in line.strip("|").split("|")])
if len(body) != 5:
    die("A.5 result table: expected 5 rows, got %d" % len(body))
longtable("pass1_sets", "lrrr", ["Set", "Sources read", "With principles", "Statements"], body,
          "First (open) pass: sources and extracted statements by set (main corpus and supplement "
          "together). A source listed in both the supplement and the main corpus is read once and kept with "
          "the main-corpus reading.")

# ============================================================================ C. models

h, A4 = md_table(r"^## A\.4 Models and run settings", rows=3, cols=3)
longtable("models", "@{}p{3.0in}ll@{}", ["Role in the study", "Tier", "Identifier"], A4,
          "Model roles. All three models belong to one family.")

h, A5F = md_table(r"^The first-pass codebook is", rows=5, cols=2)
longtable("fields", "@{}p{0.9in}p{4.4in}@{}", ["Part", "Fields recorded by the first (open) pass"], A5F,
          "Fields of the first-pass schema (number of permitted values in parentheses).", size=r"\scriptsize")

h, A12 = md_table(r"^## A\.12 Analysis sets", rows=10, cols=2)
longtable("sets", "@{}lp{4.4in}@{}", ["Set", "Definition"], A12,
          "Analysis sets. Corpus-wide statistics use \\texttt{main}; the supplement enters only through "
          "\\texttt{plus} and \\texttt{supplement}.")

# ============================================================================ D. induction

i = find_line(r"^\| Added principle \| Family")
ADD = []
for line in LOG[i + 2:]:
    if not line.startswith("|"):
        break
    ADD.append([c.strip() for c in line.strip("|").split("|")])
if len(ADD) != 10:
    die("added principles: expected 10 rows")


def short_fam(label):
    """Map the shortened family names used in A.6.4 to family ids by prefix."""
    words = set(re.findall(r"[a-z-]+", label.lower())) - {"and", "the", "of"}
    hits = [fid for name, fid in FAM_ID.items() if words <= set(re.findall(r"[a-z-]+", name))]
    if len(hits) != 1:
        die("cannot map family label %r" % label)
    return hits[0]


ADD = [[a, short_fam(b), c, d] for a, b, c, d in ADD]
longtable("added", "@{}p{2.0in}llp{1.6in}@{}",
          ["Added principle", "Family", "Origin", "Cluster support (statements, sources)"], ADD,
          "The ten principles added in review of the draft codebook. ``none'': added on judgment from "
          "sub-themes of mixed clusters, with no cluster of their own.")

# ============================================================================ E. agreement

h, A91 = md_table(r"^### A\.9\.1 First pass, single-choice", rows=15, cols=4)
longtable("ag_single", "lrrr", ["Field", "Agree", "Cohen's $\\kappa$", "Gwet's AC1"], A91,
          "First pass, single-choice fields: agreement between the small and mid-sized models on 460 "
          "sources. Agreement between models of one family measures consistency, not correctness.")

h, A92 = md_table(r"^For multiple-choice fields, agreement", rows=8, cols=6)
longtable("ag_multi", "@{}lrrrrl@{}",
          ["Field", "Mean Jaccard", "Options", "Median $\\kappa$", "Median AC1", "Lowest $\\kappa$ (option)"],
          A92,
          "First pass, multiple-choice fields (small and mid-sized models, 460 sources): mean Jaccard "
          "overlap of the two option sets per source, and medians of per-option $\\kappa$ and AC1 for "
          "options chosen by either model in at least 2\\% of sources.", size=r"\scriptsize")

h, A92b = md_table(r"^\*\*Principles\.\*\* Each model's statements", rows=3, cols=5)
longtable("ag_match", "rrrrr",
          ["Similarity", "Small: all", "Mid: all", "Small: core", "Mid: core"], A92b,
          "First pass, extracted statements matched one to one between the two models by cosine "
          "similarity of their embeddings: share of each model's statements (all, and core only) with a "
          "match at each threshold.")

h, A93 = md_table(r"^### A\.9\.3 Assignment of statements", rows=5, cols=2)
longtable("ag_assign", "lr", ["Measure", "Value"], A93,
          "Assignment of 1,500 random statements to the codebook: small against mid-sized model.")

h, A94 = md_table(r"^### A\.9\.4 Second pass, pooled", rows=13, cols=4)
longtable("ag_pooled", "@{}p{2.3in}rrr@{}",
          ["Measure", "Small--mid (460)", "Small--largest (100)", "Mid--largest (100)"], A94,
          "Second (closed) pass, pooled over source-by-principle cells; presence means coded 1 or 2. "
          "The largest model codes fewer principles per source and fewer as emphasized than either "
          "smaller model.", size=r"\footnotesize")

h, A95 = md_table(r"^Per-principle agreement was computed", rows=3, cols=8)
longtable("ag_bands", "@{}lrlrrrrr@{}",
          ["Pair", "Assessed", "Median $\\kappa$ (quartiles)", "Med.\\ AC1", "$\\geq$0.80", "0.60--0.79",
           "0.40--0.59", "$<$0.40"], A95,
          "Second pass, per-principle $\\kappa$ for principles that either coder found in at least 5 "
          "sources; counts of principles by band.", size=r"\scriptsize")

h, A95f = md_table(r"^\*\*Families\*\* \(a source expresses a family", rows=16, cols=6)
A95f = [[fam_id(r[0])] + r for r in A95f]
longtable("ag_families", "@{}lp{2.2in}rrrrr@{}",
          ["Id", "Family", "Small/mid share", "$\\kappa$", "AC1", "Small--largest $\\kappa$",
           "Mid--largest $\\kappa$"], A95f,
          "Second pass, agreement per family (a source expresses a family if it expresses any principle in "
          "it). Share: share of the 460 sources coded as expressing the family by the small / mid-sized "
          "model.", size=r"\scriptsize")

h, A96 = md_table(r"^### A\.9\.6 Second pass, by kind of source", rows=8, cols=7)
longtable("ag_kind", "@{}p{1.7in}rrrrrr@{}",
          ["Kind of source", "$n$ (S--M)", "Cell $\\kappa$", "Jaccard", "$n$ (S--L)", "Cell $\\kappa$",
           "M--L $\\kappa$"], A96,
          "Second pass, cell agreement by kind of source. S: small, M: mid-sized, L: largest model; "
          "Jaccard: mean per-source Jaccard where any principle is found. The industry and standards row "
          "rests on 12 sources.", size=r"\scriptsize")

# ============================================================================ G. embodiment

h, DA = md_table(r"^### A\. Physical-AI against general-AI sources", rows=16, cols=7)
DA = [[fam_id(r[0])] + r for r in DA]
longtable("emb_families", "@{}lp{1.45in}rrllll@{}",
          ["Id", "Family", "Phys.", "Gen.", "OR unadj.\\ (95\\% CI)", "$q$ unadj.", "OR adj.\\ (95\\% CI)",
           "$q$ adj."], DA,
          "Families in physical-AI against general-AI sources, with and without adjustment (5,279 "
          "normative main sources: 2,018 physical AI, 3,261 general AI, from 3,108 issuing organizations). "
          "Logistic regression; the adjusted model adds voice (6 levels), world region (10, including "
          "unknown), period (6, including undated), document form (14), English against other languages "
          "and log text length; standard errors clustered by issuing organization \\citep{Cameron2015PractitionersGuide}; "
          "$q$: Benjamini-Hochberg adjusted $p$ within families \\citep{Benjamini1995ControllingFalse}. "
          "Associations with the topic of the source, not causal effects.", size=r"\scriptsize")

h, T3 = md_table(r"^\*\*Table 3\.\*\* The sixteen families", rows=16, cols=7)
T3 = [[fam_id(r[0])] + r for r in T3]
longtable("fam_shares", "@{}lp{2.2in}rrrrrr@{}",
          ["Id", "Family", "Princ.", "All", "Phys.", "Gen.", "Diff.", "Emph."], T3,
          "Families: share of normative main-corpus sources stating at least one principle of the family, "
          "in all sources, physical-AI and general-AI sources; Diff.: physical minus general, points; "
          "Emph.: share of sources that give a principle of the family emphasis.", size=r"\scriptsize")

for nm, anc, n, cap in [
        ("over", r"^\*\*Table 4a\.", 12, "General principles (scope general or both) most over-represented in physical-AI sources."),
        ("under", r"^\*\*Table 4b\.", 12, "General principles (scope general or both) most under-represented in physical-AI sources."),
        ("specific", r"^\*\*Table 4c\.", 15, "The most common principles specific to physical AI.")]:
    h, T = md_table(anc, rows=n, cols=6)
    T = [[r[0], fam_id(r[1]), r[2], r[3], r[4], r[5]] for r in T]
    longtable(nm, "@{}p{2.6in}lrrrc@{}", ["Principle", "Family", "Phys.", "Gen.", "Diff.", "$q<0.05$"], T,
              cap + " Share of normative main sources (5,279; physical AI 2,018, general AI 3,261). Diff.: "
              "physical minus general, points. $q<0.05$: Fisher's exact test with Benjamini-Hochberg "
              "adjustment across principles. Unadjusted associations.")

h, T5 = md_table(r"^\*\*Table 5\.\*\* Harms addressed", rows=12, cols=6)
longtable("harms", "lrrrrc", ["Harm", "All", "Phys.", "Gen.", "Diff.", "Notable"], T5,
          "Harms addressed (first-pass field): share of normative main-corpus sources addressing each kind "
          "of harm. Notable: Benjamini-Hochberg significant and at least five points apart.")

# ============================================================================ H. coverage

h, DB = md_table(r"^### B\. How much of what each group", rows=18, cols=11)


def grp(name):
    return name


cov_a = []
cov_b = []
for r in DB:
    g = r[0]
    gl = tex_mark(g) if g in SUPP_MARK else tex(g)
    cov_a.append([gl] + [tex(x) for x in r[1:7]])
    cov_b.append([gl] + [tex(x) for x in r[7:11]])
longtable("coverage_a", "@{}lrrrrrr@{}",
          ["Group", "Sources", "Expressions", "\\shortstack[r]{Pooled\\\\top 10}", "\\shortstack[r]{Pooled\\\\top 20}",
           "\\shortstack[r]{Pooled\\\\top 30}", "\\shortstack[r]{General-AI\\\\top 20}"], cov_a,
          "Coverage of each group by short lists: share of the group's expressions (one principle coded "
          "present or emphasized in one source) that fall on the $k$ principles most common among all "
          "normative main sources (pooled) or among general-AI sources only. Voices: main corpus plus the "
          "purposive supplement, voices with at least 15 normative sources." + DAG +
          " Coverage counts expressions, so sources that express many principles weigh more.",
          size=r"\footnotesize", raw_rows=True)
longtable("coverage_b", "@{}lrrrr@{}",
          ["Group", "\\shortstack[r]{Nearest a Jobin\\\\et al.\\ principle}", "\\shortstack[r]{Not specific\\\\to physical AI}",
           "\\shortstack[r]{Own top 10 in\\\\pooled top 20}", "\\shortstack[r]{Rank corr.\\\\with pooled}"], cov_b,
          "Coverage, continued: share of the group's expressions on principles that have a nearest "
          "principle among the eleven of \\citet{Jobin2019GlobalLandscape} (109 of 128 do) and on "
          "principles not specific to physical AI (100 of 128); how many of the group's own ten most "
          "common principles lie in the pooled top 20; rank correlation of the group's profile with the "
          "pooled profile." + DAG, size=r"\footnotesize", raw_rows=True)


def ranked_list(prefix, n):
    txt = prose_line(prefix).rstrip(".")
    items = [x.strip() for x in txt.split("; ")]
    if len(items) != n:
        die("list %r: expected %d items, got %d" % (prefix, n, len(items)))
    out = []
    for it in items:
        m = re.match(r"^(.+) \(([\d.]+%)\)$", it)
        if not m:
            die("cannot parse list item %r" % it)
        out.append((m.group(1), m.group(2)))
    return out


P20 = ranked_list("Pooled top 20, in order: ", 20)
G20 = ranked_list("General-AI top 20, in order: ", 20)
F20 = ranked_list("Physical-AI top 20, in order: ", 20)
rows = [[str(k + 1), "%s (%s)" % P20[k], "%s (%s)" % G20[k], "%s (%s)" % F20[k]] for k in range(20)]
longtable("top20", "@{}rp{1.68in}p{1.68in}p{1.68in}@{}",
          ["", "Pooled (all normative main)", "General-AI sources", "Physical-AI sources"], rows,
          "The three top-20 lists, in order, with the share of the respective normative main sources "
          "expressing each principle. The physical-AI and general-AI lists share 15 principles.",
          size=r"\scriptsize")


def rank_moves(prefix, n):
    txt = prose_line(prefix).rstrip(".")
    items = re.findall(r"([^;]+?) \((\d+) to (\d+)\)", txt)
    if len(items) != n:
        die("rank moves %r: expected %d, got %d" % (prefix, n, len(items)))
    return [(a.strip(), b, c) for a, b, c in items]


GAIN = rank_moves("- Largest gains in rank when voices are balanced: ", 10)
LOSS = rank_moves("- Largest losses: ", 10)
rows = [[GAIN[k][0], GAIN[k][1], GAIN[k][2], LOSS[k][0], LOSS[k][1], LOSS[k][2]] for k in range(10)]
longtable("rank_moves", "@{}p{1.75in}rrp{1.75in}rr@{}",
          ["Largest gains", "Pooled", "Bal.", "Largest losses", "Pooled", "Bal."], rows,
          "Principles whose rank (1 = most often expressed, of 128) changes most when each of the 15 voices "
          "weighs the same (voice-balanced) instead of every source (pooled); 5,529 normative sources of the "
          "main corpus plus the purposive supplement. A sensitivity analysis of the aggregation rule, not "
          "an estimate of what any population wants.", size=r"\scriptsize")

txt = prose_line("- Share of all expressions by family, pooled then voice-balanced: ").rstrip(".")
items = re.findall(r"([A-Z][^;]+?) ([\d.]+%) / ([\d.]+%)", txt)
if len(items) != 16:
    die("family pooled/balanced: expected 16, got %d" % len(items))
rows = [[fam_id(a), a, b, c] for a, b, c in items]
longtable("fam_balanced", "@{}lp{3.2in}rr@{}", ["Id", "Family", "Pooled", "Voice-balanced"], rows,
          "Share of all expressions falling in each family, pooled and voice-balanced (5,529 normative "
          "sources, main corpus plus supplement).", size=r"\footnotesize")

# ============================================================================ I. robustness


def g1(p):
    return grab(p).group(1)


ROB = [
    ("Prevalence ranking", "Both earlier screens accepted", g1(r"both earlier screens accepted \(Spearman correlation with the default ([\d.]+)\)")),
    ("Prevalence ranking", "Full documents", g1(r"to full documents \(([\d.]+)\)")),
    ("Prevalence ranking", "Untruncated texts", g1(r"texts that were not truncated \(([\d.]+)\)")),
    ("Prevalence ranking", "English only", g1(r"to English \(([\d.]+)\)")),
    ("Prevalence ranking", "Other languages only", g1(r"or to other languages \(([\d.]+)\)")),
    ("Prevalence ranking", "Organizations in place of sources", g1(r"count organizations in place of sources \(([\d.]+)\)")),
    ("Prevalence ranking", "At most 20 sources per organization", g1(r"cap each organization at 20 sources \(([\d.]+)\)")),
    ("Prevalence ranking", "Governance documents only", g1(r"only governance documents are kept \(([\d.]+)\)")),
    ("Prevalence ranking", "Dropping first-pass statements whose quote was not found (open layer)",
     "%s; largest change %s points" % (g1(r"Spearman correlation of the two rankings ([\d.]+); largest change"),
                                      g1(r"largest change ([\d.]+) percentage points"))),
    ("Physical vs.\\ general log OR", "Physical set: all three readers agree", g1(r"\(correlation of log odds ratios ([\d.]+)\)")),
    ("Physical vs.\\ general log OR", "Organizations counted in place of sources", g1(r"organizations are counted in place of sources \(([\d.]+)\)")),
    ("Physical vs.\\ general log OR", "Mid-sized model's codes vs.\\ small model's (460 sources)",
     "%s; same sign %s" % (g1(r"mid-sized model's codes correlate at ([\d.]+) with those from"),
                           g1(r"with the same sign for (\d+%) of principles\.\n"))),
    ("Physical vs.\\ general log OR", "Adjusted vs.\\ unadjusted (Pearson; Spearman)",
     "%s; %s" % (g1(r"adjusted with unadjusted log odds ratios ([\d.]+)"), g1(r"log odds ratios [\d.]+ \(Spearman ([\d.]+)\)"))),
    ("Open vs.\\ closed layer", "Prevalence across 128 principles (Pearson; Spearman)",
     "%s; %s" % (g1(r"shares correlate at Pearson r = ([\d.]+)"), g1(r"Pearson r = [\d.]+ \(Spearman ([\d.]+)\)"))),
    ("Open vs.\\ closed layer", "Physical vs.\\ general contrasts",
     "%s; same sign %s" % (g1(r"physical-against-general contrasts correlate at ([\d.]+)"),
                           g1(r"contrasts correlate at [\d.]+, with the same sign for (\d+%)"))),
    ("Open vs.\\ closed layer", "Single-code agreement (median $\\kappa$ per principle)", g1(r"\(median kappa per principle ([\d.]+)\)")),
    ("Length", "Text length vs.\\ number of principles (Spearman)", g1(r"Longer texts state more principles \(Spearman correlation ([\d.]+)\)")),
    ("Length", "Notable differences remaining with controls: voices; regions",
     "%s; %s" % (g1(r"(\d+%) of the notable differences between voices"), g1(r"and (\d+%) of those between regions remain"))),
    ("Repeat run", "Small model, 300 sources: cell agreement ($\\kappa$)",
     "%s (%s)" % (g1(r"agreed with the first on ([\d.]+%) of codes"), g1(r"of codes \(kappa ([\d.]+)\)"))),
]
rows = [[a, tex(b) if "\\" not in b else b, tex(c)] for a, b, c in ROB]
longtable("rob_summary", "@{}p{1.15in}p{2.75in}>{\\raggedright\\arraybackslash}p{1.3in}@{}", ["Check", "Alternative", "Value"],
          rows,
          "Robustness checks in one place. Prevalence ranking: Spearman correlation of the 128 principles' "
          "prevalence with the default main set. Physical vs.\\ general: correlation of the per-principle "
          "log odds ratios. All coders are models of one family; these checks show stability across "
          "procedures and subsets, not correctness.", size=r"\footnotesize", raw_rows=True)

for nm, anc, n, ncol, spec, hdr, cap in [
        ("rob_sets", r"^\*\*Table 15a\.", 12, 4, "lrrr", ["Set", "Sources", "Rank corr.\\ with default", "Principles moving $>$15 ranks"],
         "Prevalence in alternative analysis sets: Spearman correlation of principle prevalence with the default main set (physical sets: with the default physical set)."),
        ("rob_moves", r"^\*\*Table 15b\.", 10, 3, "llr", ["Set", "Principle", "Rank change"],
         "Principles whose prevalence rank moves most in an alternative set; positive: more common in the alternative set."),
        ("rob_contrast", r"^\*\*Table 15c\.", 7, 2, "p{3.6in}r", ["Check", "Value"],
         "The physical-versus-general contrast under alternative definitions (Fisher tests on 128 principles; not the regression of \\cref{tab:emb_families})."),
        ("rob_layers", r"^\*\*Table 15d\.", 10, 5, "p{2.5in}rrrr", ["Principle", "Open", "Closed", "Closed $-$ open", "$\\kappa$"],
         "Open and closed layers: the principles whose prevalence differs most (6,765 sources coded in both layers). Across all 128 principles the shares correlate at Pearson $r$ = 0.908 (Spearman 0.930); median $\\kappa$ 0.55. Levels depend on the threshold for a mention."),
        ("rob_conc", r"^\*\*Table 15e\.", 5, 2, "lr", ["Measure", "Value"],
         "Concentration of sources among organizations, as computed in the robustness analysis. The count of 3,108 is the number of issuing organizations of the 5,279 normative main sources (the label in the result file, ``organizations in the main set'', refers to these sources); the main set of 6,765 sources has 3,815 issuing organizations."),
]:
    h, T = md_table(anc, rows=n, cols=ncol)
    longtable(nm, spec, hdr, T, cap, size=r"\footnotesize")

# ============================================================================ J. supporting

for nm, anc, ncol, spec, hdr, cap in [
        ("voice_most", r"^\*\*Table 5a\.", 5, "@{}lrrrp{3.3in}@{}",
         ["Voice", "$n$", "Suppl.", "Mean princ.", "Most distinctive principles (share vs.\\ rest)"],
         "Voices: what each states most often compared with all other voices. Normative sources of the main corpus plus supplementary documents; voices with at least 15. Suppl.: share of the voice's sources that are supplementary documents (purposive; rows with a high share describe those documents, not a sample). Distinctive: largest positive differences among notable differences (BH $q<0.05$ and at least 5 points or an odds ratio beyond 1.5/0.67)."),
        ("voice_least", r"^\*\*Table 5b\.", 3, "@{}lrp{4.2in}@{}",
         ["Voice", "$n$", "Least stated compared with the rest (share vs.\\ rest)"],
         "Voices: what each states least often compared with all other voices (same sources and notability rule as \\cref{tab:voice_most}). $^{*}$: fewer than 5 sources."),
]:
    h, T = md_table(anc, rows=15, cols=ncol)
    longtable(nm, spec, hdr, T, cap, size=r"\scriptsize")

h, S2 = md_table(r"^\*\*Table S2\. Families by voice\*\*", rows=16, cols=16)
voices = h[1:]
for part, sl in (("a", slice(1, 9)), ("b", slice(9, 16))):
    hv = h[sl]
    hdr = ["Id"]
    for v in hv:
        m = re.match(r"^(.+) \((.+)\)$", v)
        nmv, nv = m.group(1), m.group(2)
        hdr.append("\\shortstack{%s%s\\\\(%s)}" % (tex(nmv), "$^{\\dagger}$" if nmv in SUPP_MARK else "", tex(nv)))
    rows = [[fam_id(r[0])] + r[sl] for r in S2]
    longtable("fam_voice_" + part, "@{}l" + "r" * len(hv) + "@{}", hdr, rows,
              ("Families by voice (%s): share of the voice's normative sources (main corpus plus supplement; "
               "$n$ in the column head) stating at least one principle of the family. Family ids as in "
               "\\cref{tab:families}. $^{*}$: fewer than 5 sources." % ("part 1 of 2" if part == "a" else "part 2 of 2"))
              + DAG, size=r"\scriptsize")

h, T4 = md_table(r"^\*\*Table 4\.\*\* Types of normative source", rows=7, cols=4)
longtable("types", "@{}p{1.1in}rp{2.1in}p{1.85in}@{}", ["Type", "Share", "Characteristic principles", "Where it is found"],
          T4,
          "Seven types of normative source, fitted on the 4,568 main-corpus sources stating at least three "
          "principles. Types are regions of a continuum, not camps: stable under resampling (mean adjusted "
          "Rand index 0.90) but poorly separated (silhouette 0.10). Names are the authors'.",
          size=r"\scriptsize")

h, T8a = md_table(r"^\*\*Table 8a\. Sources by period\*\*", rows=6, cols=5)
longtable("periods", "lrrrr", ["Period", "Main set", "Physical AI", "Normative", "Normative, physical AI"], T8a,
          "Sources by period (main set, 6,765; period from the year of issue). The year is known for 79\\% of sources and recent years are over-represented.")

for nm, anc, n, cap in [
        ("rise_phys", r"^\*\*Table 8b\.", 5, "Principles rising fastest, dated normative physical-AI sources ($n$ = 1,658)"),
        ("fall_phys", r"^\*\*Table 8c\.", 8, "Principles falling fastest, dated normative physical-AI sources ($n$ = 1,658)"),
        ("rise_all", r"^\*\*Table 8d\.", 4, "Principles rising fastest, all dated normative sources ($n$ = 3,984)"),
        ("fall_all", r"^\*\*Table 8e\.", 10, "Principles falling fastest, all dated normative sources ($n$ = 3,984)")]:
    h, T = md_table(anc, rows=n, cols=5)
    longtable(nm, "@{}p{2.3in}lrrr@{}", ["Principle", "OR per year (95\\% CI)", "$q$", "To 2016", "2025--26"], T,
              cap + ". Logistic trend on year of issue from 2015 with controls for kind of voice (and physical-AI "
              "focus where pooled), clustered by organization; only notable trends. Shares in the first and last "
              "period. The fitted trend can differ in direction from the change between these periods when a "
              "principle peaked in between or the first period holds sources older than 2015. $^{*}$: fewer than "
              "5 sources. Trends describe this corpus.", size=r"\scriptsize")

h, T6 = md_table(r"^\*\*Table 6\.\*\* Ideas carried by thin voices", rows=9, cols=4)
longtable("ideas", "@{}p{1.6in}p{1.1in}p{1.65in}p{0.85in}@{}", ["Idea", "Who states it", "In their documents", "Establishment share"],
          T6,
          "Nine ideas carried by thin voices (supplement-based). Counts are sources stating the principle "
          "in the closed pass, of the normative sources in each group; establishment share is the share of the "
          "5,016 establishment sources. Thin-voice documents were sought because of who issued them, so "
          "their own counts are not discoveries; the informative column is the establishment share.",
          size=r"\scriptsize")

h, T9a = md_table(r"^\*\*Table 9a\. Diversity", rows=15, cols=7)
T9a = [[tex_mark(r[0])] + [tex(x) for x in r[1:]] for r in T9a]
longtable("diversity", "lrrrrlr", ["Voice", "$n$", "Richness", "Hill 1", "Hill 2", "Hill 1 at 50 (95\\%)", "Mean princ."], T9a,
          "Diversity of principles by voice \\citep{Hill1973DiversityEvenness,Chao2014RarefactionExtrapolation}: "
          "richness (principles stated by at least one source), Hill numbers of order 1 and 2 (exponential "
          "Shannon, inverse Simpson), expected Hill 1 in random draws of 50 sources, mean principles per "
          "normative source. Richness saturates at the size of the codebook by construction." + DAG,
          size=r"\footnotesize", raw_rows=True)

h, T9b = md_table(r"^\*\*Table 9b\.", rows=5, cols=7)
longtable("permanova", "llrrrrr", ["Factor", "Within", "Sources", "Groups", "$R^2$", "$p$", "Dispersion $p$"], T9b,
          "Share of variation in principles accounted for by each factor (PERMANOVA on Jaccard distances, "
          "random subsample of normative sources, 300 permutations; \\citealp{Anderson2001NewMethod}); $p$ = 0.003 is the smallest "
          "value 300 permutations can give. A small dispersion $p$ \\citep{Anderson2005DistancebasedTests} means "
          "groups also differ in spread, so $R^2$ mixes location and spread.", size=r"\footnotesize")

h, T9c = md_table(r"^\*\*Table 9c\.", rows=15, cols=5)
T9c = [[tex_mark(r[0])] + [tex(x) for x in r[1:]] for r in T9c]
longtable("removal", "@{}lrrrp{2.9in}@{}", ["Voice removed", "$n$", "Share", "Halved", "Which (up to six)"], T9c,
          "Principles that depend on one voice: how many principles would lose more than half of the "
          "sources stating them if the voice were removed (normative sources, main corpus plus supplement)."
          + DAG, size=r"\scriptsize", raw_rows=True)

for nm, anc, cap in [("closest", r"^\*\*Table 9d\.", "Pairs of voices whose principle profiles are closest"),
                     ("farthest", r"^\*\*Table 9e\.", "Pairs of voices whose principle profiles are farthest apart")]:
    h, T = md_table(anc, rows=6, cols=5)
    longtable(nm, "lrlrr", ["Voice", "$n$", "Other voice", "$n$", "Bray-Curtis"], T,
              cap + " (Bray-Curtis distance between shares of normative sources stating each principle; 0 identical, 1 nothing in common; \\citealp{Bray1957OrdinationUpland}).",
              size=r"\footnotesize")

for nm, anc, cap in [("mech_best", r"^\*\*Table 11a\.", "Values most often accompanied by a mechanism"),
                     ("mech_least", r"^\*\*Table 11b\.", "Values least often accompanied by a mechanism")]:
    h, T = md_table(anc, rows=12, cols=7)
    longtable(nm, "@{}p{2.0in}rrrrrr@{}", ["Value", "Sources", "Prev.", "With mech.", "Without value", "Adj.\\ OR", "$q$"], T,
              cap + " (values stated by at least 40 normative main sources). With mech.: share of sources stating "
              "the value that also state at least one assurance or enforcement mechanism; Without value: the same "
              "share among normative sources that do not state it; adjusted OR for the number of principles, "
              "clustered by organization. Co-occurrence does not show that the mechanism serves the value.",
              size=r"\scriptsize")

h, T11c = md_table(r"^\*\*Table 11c\.", rows=15, cols=5)
T11c = [[tex_mark(r[0])] + [tex(x) for x in r[1:]] for r in T11c]
longtable("hard_voice", "lrrrr", ["Voice", "$n$", "Any mechanism", "Statements with a mode", "Binding"], T11c,
          "Hardness by voice: share of the voice's first-pass principle statements phrased as binding "
          "obligations; any mechanism: share of its normative sources stating at least one mechanism. "
          "Hardness reflects document form, since laws state obligations and reports do not." + DAG,
          size=r"\footnotesize", raw_rows=True)

h, T11d = md_table(r"^\*\*Table 11d\.", rows=16, cols=5)
T11d = [[fam_id(r[0])] + r for r in T11d]
longtable("hard_family", "@{}lp{2.6in}rrrr@{}", ["Id", "Family", "Statements", "Binding, all", "Phys.", "Gen."], T11d,
          "Hardness by family: share of first-pass principle statements in main-corpus sources phrased as "
          "binding obligations, pooled over the family's principles.", size=r"\footnotesize")

h, T11e = md_table(r"^\*\*Table 11e\.", rows=9, cols=2)
longtable("duty", "lr", ["Duty-bearer", "Share of statements"], T11e,
          "Who is asked to act: first-pass principle statements ($n$ = 35,960) by the duty-bearer they name. "
          "The result files give no physical versus general split.")

h, T11f = md_table(r"^\*\*Table 11f\.", rows=10, cols=2)
longtable("mech_values", "@{}p{1.6in}p{3.7in}@{}", ["Mechanism", "Values most often stated with it (sources; lift)"], T11f,
          "Values each mechanism most often accompanies (normative main sources stating both; lift: joint "
          "share over the product of the two shares).", size=r"\scriptsize")

h, T12a = md_table(r"^\*\*Table 12a\.", rows=12, cols=8)
longtable("tension_pairs", "@{}p{1.3in}p{1.3in}rrrrrr@{}",
          ["First", "Second", "Sources", "Tensions", "First prev.", "Second prev.", "Balanced", "Open"], T12a,
          "Principles most often named in tension by main-corpus sources (classified afterwards by the small "
          "model); shares of the pair's tensions. ``--'': not given in the result file. Which side prevails is "
          "the classifier's reading of how the source settles it.", size=r"\scriptsize")

h, T12b = md_table(r"^\*\*Table 12b\.", rows=10, cols=8)
T12b = [[fam_id(r[0]), fam_id(r[1])] + r[2:] for r in T12b]
longtable("tension_fams", "llrrrrrr",
          ["First", "Second", "Sources", "Tensions", "First prev.", "Second prev.", "Balanced", "Open"], T12b,
          "Families most often named in tension (ids as in \\cref{tab:families}; shares of the pair's tensions; "
          "``--'': not given in the result file).", size=r"\footnotesize")

for nm, anc, cap in [("prevail", r"^\*\*Table 12c\.", "Principles that most often prevail"),
                     ("yield", r"^\*\*Table 12d\.", "Principles that most often yield")]:
    h, T = md_table(anc, rows=8, cols=6)
    longtable(nm, "@{}p{2.4in}rrrrr@{}", ["Principle", "Tensions", "Settled", "Wins", "Losses", "Win share"], T,
              cap + " (principles in at least 30 classified tensions; win share: share of settled tensions in which it prevails).",
              size=r"\footnotesize")

h, T12e = md_table(r"^\*\*Table 12e\.", rows=10, cols=4)
longtable("gaps", "lrrr", ["Gap type", "All ($n$ = 3,051)", "General AI (1,756)", "Physical AI (1,295)"], T12e,
          "Kinds of governance gap named: share of main-corpus sources naming at least one governance gap "
          "that name a gap of this kind. $<$5: fewer than 5 sources, suppressed.", size=r"\footnotesize")


def gap_list(prefix, n):
    txt = prose_line(prefix).rstrip(".")
    items = re.findall(r"([A-Z][^;]+?) ([\d.]+) \((\d+) of ([\d,]+)\)", txt)
    if len(items) != n:
        die("gap list %r: expected %d, got %d" % (prefix, n, len(items)))
    return items


GA = gap_list("Highest gap intensity (all, principles with at least 30 gap-naming sources): ", 10)
GP = gap_list("Highest gap intensity (physical AI, principles with at least 30 gap-naming sources): ", 10)
rows = [[GA[k][0], GA[k][1], "%s of %s" % (GA[k][2], GA[k][3]), GP[k][0], GP[k][1], "%s of %s" % (GP[k][2], GP[k][3])]
        for k in range(10)]
longtable("gap_intensity", "@{}p{1.55in}rrp{1.55in}rr@{}",
          ["All sources", "Per 100", "Sources", "Physical-AI sources", "Per 100", "Sources"], rows,
          "Principles with the highest gap intensity: main-corpus sources naming a gap that concerns the "
          "principle per 100 sources expressing it (principles with at least 30 gap-naming sources), from the "
          "summary of the result file.", size=r"\scriptsize")

print("wrote %d tables to %s:" % (len(MADE), OUT_DIR))
print(" ".join(MADE))
