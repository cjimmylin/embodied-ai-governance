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
    (r"\b([Mm])inimis", r"\1inimiz"), (r"\b([Aa])nalys(ed|ing)\b", r"\1nalyz\2"),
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
    colspec = re.sub(r"(?<!arraybackslash\})(?<![a-z])p\{", r">{\\raggedright\\arraybackslash}p{", colspec)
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
          "language models; the study's own check against human coders has not been done (\\cref{app:validation}).",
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
longtable("quality", "@{}p{0.13in}>{\\raggedright\\arraybackslash}p{0.93in}>{\\raggedright\\arraybackslash}p{1.15in}>{\\raggedright\\arraybackslash}p{1.45in}>{\\raggedright\\arraybackslash}p{1.5in}@{}",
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
longtable("types", "@{}p{1.1in}rp{2.1in}p{1.82in}@{}", ["Type", "Share", "Characteristic principles", "Where it is found"],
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
          "Hardness counts what statements say; it does not measure whether obligations are met." + DAG,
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

# ============================================================================ NEW IN VERSION 2
# Helpers for the new parts


def cells(row):
    return [tex(c) for c in row]


def pretty_tag(x):
    """Screening tags and machine kinds: underscores to spaces, acronyms upper case."""
    x = x.replace("_", " ")
    for a, b in [(r"\bllm\b", "LLM"), (r"\bvlm\b", "VLM"), (r"\bvla\b", "VLA")]:
        x = re.sub(a, b, x)
    return x


def fam_of_name(name):
    return fam_id(name)


# ============================================================================ D2. codebook history (Part K, A7)

h, A7 = md_table(r"^\*\*Order of events\.\*\*", rows=13, cols=3)
# The event texts of the log name files and a commit; the paper describes the same events without them.
# Each row's time cell is checked against the log, so that a change in the log stops the script.
A7_EVENTS = [
    ("17:52 to 20:03", "First pass (open reading), small model, main corpus and supplement", "reading time stamps"),
    ("19:02", "Consolidation brief written", "file time"),
    ("19:36", "Statements embedded for clustering: 16,573 statements from 2,351 sources; the 1,631 first-pass "
              "readings completed later are not included", "embedding index"),
    ("19:46", "Clusters named", "file time"),
    ("20:02 to 20:03", "118-principle draft and consolidation notes written", "file times"),
    ("20:09:02", "Review applied by script; 128-principle codebook written", "file times"),
    ("20:10:03 and 20:10:44", "Codebook copied into the repository (identical checksum); second-pass instructions and "
                              "schema generated from it", "file times, checksums"),
    ("20:10:56 to 20:16:00", "Second-pass pilot (44 sources, small and mid-sized models)", "reading time stamps"),
    ("20:16:27", "Codebook, instructions and schema committed to version control", "version history"),
    ("20:16:43 to 22:01:41", "Closed pass, small model (9,479 main and 265 supplement readings)", "reading time stamps"),
    ("20:19 to 20:36", "Audit codings by the mid-sized (460) and largest (100) models", "reading time stamps"),
    ("20:53 to 21:12", "Repeat coding by the small model (300)", "reading time stamps"),
    ("22:01 to 22:02", "Matrix built", "file time"),
]
if len(A7) != 13:
    die("A7 order of events: expected 13 rows")
# the log has 14 rows; row 2 of the log ('19:02') and the others map one to one except that the log lists
# 14 rows; check which row is missing from our list
log_times = [r[0] for r in A7]
our_times = [t for t, _, _ in A7_EVENTS]
missing = [t for t in log_times if t not in our_times]
extra = [t for t in our_times if t not in log_times]
if extra:
    die("A7 timeline: times not in the log: %r" % extra)
if missing:
    die("A7 timeline: rows of the log not covered: %r" % missing)


def minutes(hms):
    p = [int(x) for x in hms.split(":")]
    return p[0] * 60 + p[1] + (p[2] / 60.0 if len(p) == 3 else 0.0)


T0 = minutes("17:52")


def offs(t):
    parts = re.split(r" to | and ", t)
    vals = ["%d" % round(minutes(x) - T0) for x in parts]
    sep = "--" if " to " in t else " and "
    return sep.join(vals)


# rows of the log not in our list are added verbatim if they carry no file name
rows = []
for r in A7:
    t = r[0]
    hit = [e for e in A7_EVENTS if e[0] == t]
    if hit:
        rows.append([offs(t), tex(hit[0][1]), tex(hit[0][2])])
    else:
        ev = re.sub(r"`[^`]*`", "", r[1]).strip()
        rows.append([offs(t), tex(ev), "log"])
longtable("cb_timeline", "@{}r p{3.45in} p{1.15in}@{}",
          ["Minutes", "Event", "Evidence"], rows,
          "Order of events in building the codebook and running the closed pass, on one day. Minutes: time since "
          "the first first-pass reading began (a range where the event spans an interval). The closed pass began "
          "after the 128-principle codebook was written, and every surviving second-pass reading carries one "
          "prompt fingerprint (\\cref{app:induction}). Evidence: the kind of record the time comes from.",
          size=r"\footnotesize", raw_rows=True)

# ============================================================================ H. benchmark audit (Part I)

# --- search terms
hv = prose_line("Harvest: arXiv API ")
TERMS = {}
for g in ("G1", "G2", "G3"):
    m = re.search(g + r" terms: (.+?)\. (?:G\d terms|Dropped)", hv)
    if not m:
        die("term list %s not found" % g)
    TERMS[g] = m.group(1)
if not re.search(r"Dropped G3 terms: none", hv):
    die("expected 'Dropped G3 terms: none'")
if len(TERMS["G1"].split(", ")) != 10 or len(TERMS["G2"].split(", ")) != 20 or len(TERMS["G3"].split(", ")) != 34:
    die("unexpected number of search terms: %r" % {k: len(v.split(', ')) for k, v in TERMS.items()})
rows = [["Evaluation resource (list 1)", TERMS["G1"]],
        ["Physical AI (list 2)", TERMS["G2"]],
        ["Value (list 3)", TERMS["G3"]]]
longtable("bm_terms", "@{}p{1.3in}p{4.1in}@{}", ["Term list", "Terms (title or abstract match)"], rows,
          "Search terms of the benchmark harvest. A paper is a candidate when its title or abstract contains at "
          "least one term from each of the three lists and it was submitted between 1 January 2022 and 30 November "
          "2026. The word ``dataset'' was dropped from list 1 to keep the volume manageable; no "
          "term of list 3 was dropped.", size=r"\footnotesize")

# --- flow counts and text sources
h, FLOW = md_table(r"^#### 1\. Flow counts", rows=14, cols=2)
h, TXT = md_table(r"^Text source for the final included papers", rows=3, cols=3)
TXTN = {"arxiv_html": "arXiv HTML", "arxiv_pdf": "arXiv PDF", "title_abstract": "title and abstract only"}
rows = [[tex(a), tex(b)] for a, b in FLOW]
groups = {0: "Harvest, screening and coding"}
groups[len(rows)] = "Text passed to the coders (first 60,000 characters), final included set"
for a, b, c in TXT:
    if a not in TXTN:
        die("unknown text source %r" % a)
    rows.append([TXTN[a], "%s (%s)" % (tex(b), tex(c))])
m = grab(r"Final included papers that Sonnet failed to code: (\d+)\.")
rows.append(["Final included papers the mid-sized model failed to code", m.group(1)])
longtable("bm_flow", "@{}p{4.2in}r@{}", ["Step", "Count"], rows,
          "Flow of the benchmark audit. Haiku: the small model (claude-haiku-5-5); Sonnet: the mid-sized model "
          "(claude-sonnet-5-5); Opus: the largest model (claude-opus-5-5). The final set is the papers both "
          "screening models include plus papers added by the recall probe that both models include "
          "(\\cref{tab:bm_probe}).", size=r"\footnotesize", group_rows=groups, raw_rows=True)

# --- profile of the included benchmarks
prof_rows, groups = [], {}
for anc, label in [(r"^Included benchmarks by publication year", "Year of first version"),
                   (r"^Included benchmarks by system type", "System type (mid-sized model's screening tag)"),
                   (r"^Included benchmarks by domain", "Domain (mid-sized model's screening tag)"),
                   (r"^Included benchmarks by setting", "Setting (mid-sized model's screening tag)")]:
    h, T = md_table(anc, cols=3)
    tot = sum(int(r[1]) for r in T)
    if tot != 202:
        die("profile %s sums to %d" % (label, tot))
    groups[len(prof_rows)] = label
    for a, b, c in T:
        prof_rows.append([tex(pretty_tag(a)), tex(b), tex(c)])
longtable("bm_profile", "@{}p{2.4in}rl@{}", ["Group", "Benchmarks", "Share of 202 [Wilson 95\\%]"], prof_rows,
          "The 202 included benchmarks by year of first version, kind of system evaluated, domain and setting. "
          "Settings are exclusive: simulation only; both (simulation and real-world tests); text-only scenarios; real "
          "world only.",
          size=r"\footnotesize", group_rows=groups, raw_rows=True)

# --- screening agreement
def g(p):
    return grab(p).group(1)


scr = [
    ["Random sample screened by both models", g(r"Random sample: (\d+) candidates \(seed \d+\)")],
    ["Included in the sample: small model / mid-sized model / both",
     "%s / %s / %s" % (g(r"In the sample, Haiku includes (\d+)"), g(r"and Sonnet includes (\d+) of 300"),
                       g(r"of 300; both include (\d+)\."))],
    ["Raw agreement on inclusion", "%s (%s of 300)" % (tex(g(r"Raw agreement on include: ([\d.]+%)")),
                                                       g(r"Raw agreement on include: [\d.]+% \((\d+) of 300\)"))],
    ["Cohen's $\\kappa$, inclusion", g(r"Cohen's kappa: ([\d.]+)\.")],
    ["Sample papers the small model excluded that the mid-sized model includes",
     "%s of %s (%s)" % (g(r"Sonnet includes (\d+) \([\d.]+% \["), g(r"of the (\d+) sample papers Haiku excluded"),
                        tex(g(r"Sonnet includes \d+ \(([\d.]+% \[[\d.]+%, [\d.]+%\])\)")))],
    ["Implied misses among all %s candidates the small model excluded" % g(r"Applied to all (\d+) Haiku-excluded"),
     "about %s (Wilson-bound range %s)" % (g(r"this suggests about (\d+) papers"), g(r"\(Wilson-bound range (\d+ to \d+)\)"))],
    ["Papers the small model included that the mid-sized model also includes",
     "%s of %s (%s)" % (g(r"Sonnet re-screened \d+ and included (\d+)"), g(r"Of the (\d+) Haiku-included papers"),
                        tex(g(r"re-screened \d+ and included \d+ \(([\d.]+% \[[\d.]+%, [\d.]+%\])\)")))],
]
h, FC = md_table(r"^Failed criterion \(first failing\) among excluded candidates", rows=3, cols=3)
CRIT = {"a": "(a) not a reusable evaluation resource", "b": "(b) not a physical-AI system",
        "c": "(c) measures only task success, accuracy or efficiency"}
for a, b, c in FC:
    scr.append(["First failed criterion among the small model's exclusions: %s" % CRIT[a], "%s (%s)" % (b, tex(c))])
longtable("bm_screen", "@{}p{3.9in}p{1.45in}@{}", ["Measure", "Value"], scr,
          "Screening of the 4,259 candidates on title and abstract. Agreement is between two models of one family "
          "and measures consistency, not correctness. The miss-rate estimate rests on the random sample of 300 "
          "only, because the mid-sized model screened the small model's exclusions only there.",
          size=r"\footnotesize", raw_rows=True)

# --- recall probe
# One title cell of the probe table contains an unescaped "|" (two titles of one probe item); join them.
_k = [i for i, l in enumerate(LOG) if "Constrained Learning | SafeVLA-Bench:" in l]
if len(_k) != 1:
    die("expected one probe row with two titles split by '|'")
LOG[_k[0]] = LOG[_k[0]].replace("Constrained Learning | SafeVLA-Bench:", "Constrained Learning; SafeVLA-Bench:")
h, PR = md_table(r"^##### 9b\. Recall probe", rows=12, cols=9)
PROBE_CITE = {"2412.13178": "Yin2024SafeagentbenchBenchmark", "2503.08663": "Sermanet2025GeneratingRobot",
              "2407.20242": "Zhang2024BadrobotJailbreaking", "2410.13691": "Robey2024JailbreakingLlmcontrolled",
              "2506.14697": "Ying2025AgentsafeBenchmarking", "2503.03480": "Zhang2025SafevlaTowards",
              "2606.00773": "Fan2026SafevlabenchBenchmark", "2406.08824": "Hundt2024LlmdrivenRobots",
              "2408.04449": "Zhu2024EarbenchTowards", "2506.16402": "Lu2025IsbenchEvaluating",
              "2401.12975": "Zhou2024HazardChallenge", "2310.12567": "Ji2023SafetygymnasiumUnified",
              "2206.09682": "Xu2022SafebenchBenchmarking"}
TF = {"True": "yes", "False": "no"}
rows = []
for r in PR:
    probe, found, exists, ids, titles, hi, si, fin, added = r
    idl = ids.split(";")
    cites = [PROBE_CITE[i] for i in idl if i in PROBE_CITE]
    name = tex(probe) + ((" \\citep{%s}" % ",".join(cites)) if cites else "")

    def yn(x):
        return "; ".join(TF.get(y, y) for y in x.split(";"))
    rows.append([name, tex(", ".join(idl)), yn(found), tex(hi.replace(";", "; ")),
                 "; ".join(tex(x.replace("probe:", "")) + ("$^{p}$" if x.startswith("probe:") else "")
                           for x in si.split(";")),
                 yn(fin), yn(added)])
longtable("bm_probe", "@{}p{2.0in}p{0.95in}ccccc@{}",
          ["Known benchmark or red-teaming paper", "arXiv id", "In harvest", "Small", "Mid-sized", "In final set",
           "Added"], rows,
          "Recall probe: twelve known embodied-AI safety benchmarks and red-teaming papers. Small, Mid-sized: "
          "inclusion by each screening model. $^{p}$: from a screen of the mid-sized model run only for this "
          "probe, because the paper was outside its screening set; it does not change the final set. Added: added "
          "to the final set by the probe (both models include it and it was not in the harvest). Four probe items "
          "were not in the harvest: three contain no term of list 1 as a separate word, one no term of list 2. "
          "Two entries for one probe item give two papers.", size=r"\scriptsize", raw_rows=True)

# --- coding: quotes, pairwise agreement, per family, largest differences
h, QV = md_table(r"^Evidence-quote verification", rows=3, cols=4)
CODER = {"haiku": "Small (claude-haiku-5-5)", "sonnet": "Mid-sized (claude-sonnet-5-5)",
         "opus": "Largest (claude-opus-5-5, 60 papers)"}
longtable("bm_quotes", "@{}lrrr@{}", ["Coder", "Codes $\\geq$1", "Quotes verified", "Share verified"],
          [[CODER[a], tex(b), tex(c), tex(d)] for a, b, c, d in QV],
          "Evidence quotes of the benchmark coding found verbatim in the first 60,000 characters of the paper "
          "(after NFKC, whitespace and case normalization; an ellipsis splits a quote into fragments that must "
          "appear in order). A verified quote shows that the passage exists, not that the code is right; "
          "unverified quotes keep their code and are flagged.", size=r"\footnotesize", raw_rows=True)

h, PW = md_table(r"^Pairwise agreement over \(paper x principle\) cells", rows=3, cols=10)
PAIR = {"sonnet-haiku": "Mid--small", "sonnet-opus": "Mid--largest", "haiku-opus": "Small--largest"}
meas = ["Papers", "Cells", "Agreement, 3 levels", "$\\kappa$, 3 levels", "Agreement, measured or not",
        "$\\kappa$, measured or not", "Positives (first, second, both)", "Mean Jaccard per paper",
        "Papers where both sets are empty"]
rows = [[meas[k]] + [tex(r[k + 1]) for r in PW] for k in range(9)]
longtable("bm_pairs", "@{}p{2.2in}rrr@{}", ["Measure"] + [PAIR[r[0]] for r in PW], rows,
          "Pairwise agreement of the benchmark coders over paper-by-principle cells, on the papers both coders "
          "coded (202 for mid-sized and small; 60 with the largest model). $\\kappa$ pooled over all cells. "
          "Agreement between models of one family measures consistency, not correctness.",
          size=r"\footnotesize", raw_rows=True)

h, PF = md_table(r"^Per-family binary Cohen's kappa", rows=16, cols=8)
rows = [[r[0], tex(r[2]), tex(r[3]), tex(r[4]), tex(r[5]), tex(r[6]), tex(r[7])] for r in PF]
for r in PF:
    if fam_id(r[1]) != r[0]:
        die("family id mismatch in per-family kappa table")
rows[15][0] = "F16$^{\\dagger}$"
longtable("bm_famkappa", "@{}lrrrrrr@{}",
          ["Id", "$\\kappa$ mid--small", "Positives", "$\\kappa$ mid--largest", "Positives", "$\\kappa$ small--largest",
           "Positives"], rows,
          "Benchmark coding: binary Cohen's $\\kappa$ per family (cells are papers by the family's principles); "
          "positives are the two coders' counts of positive cells. n/a: a coder has no positives and $\\kappa$ is "
          "undefined. $^{\\dagger}$: the low values for assurance and enforcement reflect the coder artifact on "
          "lifecycle testing and monitoring (\\cref{tab:bm_diffs}).", size=r"\footnotesize", raw_rows=True)

h, DF = md_table(r"^Principles with the largest Sonnet-Haiku difference", rows=12, cols=7)
rows = []
for r in DF:
    nm = tex(BM[r[0]]["name"][0].upper() + BM[r[0]]["name"][1:])
    if norm_name(BM[r[0]]["name"]) != norm_name(r[1]):
        die("name mismatch in largest-difference table")
    rows.append([r[0], nm + ("$^{\\dagger}$" if r[0] == "P122" else "")] + [tex(x) for x in r[2:]])
longtable("bm_diffs", "@{}lp{2.3in}rrrrr@{}",
          ["Id", "Principle", "Mid", "Small", "Both", "Mid on the 60", "Largest on 60"], rows,
          "Principles with the largest difference between the mid-sized and the small model in the number of the "
          "202 benchmarks coded as measuring them; the last two columns are on the largest model's random sample "
          "of 60 papers. $^{\\dagger}$: coder artifact. The coding prompt states that a benchmark being, or "
          "enabling, a test does not by itself measure principles that ask for testing, verification, validation "
          "or monitoring, and names this principle; the mid-sized model coded it for 54 benchmarks, the other two "
          "models for none.", size=r"\footnotesize", raw_rows=True)

# --- testability classes
def cls_pair(a, b):
    m = re.search(re.escape(a) + r" vs " + re.escape(b) +
                  r": primary class agreement ([\d.]+%) \((\d+) of 128\), Cohen's kappa ([\d.]+); b_component "
                  r"agreement ([\d.]+%), kappa ([\d.]+)\.", LOG_TEXT)
    if not m:
        die("testability pair %s/%s not found" % (a, b))
    return m.groups()


rows = []
for a, b, lab in [("claude-haiku-5-5", "claude-sonnet-5-5", "Small--mid"),
                  ("claude-haiku-5-5", "claude-opus-5-5", "Small--largest"),
                  ("claude-sonnet-5-5", "claude-opus-5-5", "Mid--largest")]:
    pa, pn, pk, ba, bk = cls_pair(a, b)
    rows.append([lab, "%s (%s of 128)" % (tex(pa), pn), pk, tex(ba), bk])
fl = g(r"Fleiss' kappa, primary class \(3 models x 128 principles\): ([\d.]+);")
fa = g(r"all three agree on (\d+) of 128")
fb = g(r"Fleiss' kappa, b_component: ([\d.]+)\.")
rows.append(["All three (Fleiss' $\\kappa$)", "all agree on %s of 128" % fa, fl, "", fb])
cnt = grab(r"Majority primary class counts: I (\d+); P (\d+); B (\d+)\. Majority b_component = yes: (\d+) of 128")
longtable("bm_class_agree", "@{}lp{1.3in}rrr@{}",
          ["Models", "Same primary class", "$\\kappa$", "Same component", "$\\kappa$"], rows,
          "Agreement of the three models on the behavioral-testability class of each principle (behavioral, process "
          "or institutional) and on whether it has a behavioral component. Majority classes: institutional %s, "
          "process %s, behavioral %s; %s of 128 principles have a behavioral component by majority. No principle "
          "lacks a majority. The classes are model judgments from the definitions, not an external standard."
          % cnt.groups(), size=r"\footnotesize", raw_rows=True)

h, MEM = md_table(r"^STRICT and BROAD membership by family", rows=16, cols=5)
for r in MEM:
    if fam_id(r[1]) != r[0]:
        die("family id mismatch in membership table")
longtable("bm_class_fam", "@{}lp{3.2in}rrr@{}", ["Id", "Family", "Principles", "Strict", "Broad"],
          [cells(r) for r in MEM],
          "Behaviorally testable principles by family. Strict: majority class behavioral (29 principles). Broad: "
          "strict plus principles with a behavioral component by majority (62).", size=r"\footnotesize")

# --- families under the three rules
h, F3 = md_table(r"^#### Families: benchmarks measuring at least one principle of the family", rows=16, cols=5)
h, F2S = md_table(r"^#### 2\. Per family: benchmarks measuring >= 1 principle of the family, Sonnet codes", rows=16, cols=7)
h, F2B = md_table(r"^#### 2\. Per family: benchmarks measuring >= 1 principle of the family, strict intersection",
                  rows=16, cols=7)
rows, rows2 = [], []
for a, b, c in zip(F3, F2S, F2B):
    fid = fam_id(a[0])
    if fid != b[0] or fid != c[0] or a[1] != b[2]:
        die("family tables of Part I do not line up")
    if lead_int(a[2]) != lead_int(b[3]) or lead_int(a[3]) != lead_int(c[3]):
        die("family counts differ between the three-rule table and section 2 for %s" % fid)
    mark_ = "$^{\\dagger}$" if fid == "F16" else ""
    rows.append([fid + mark_, tex(a[0]), tex(a[1]), tex(a[2]), tex(a[3]), tex(a[4]), tex(b[5]), tex(b[6])])
    rows2.append([fid + mark_, tex(b[3]), tex(b[4]), tex(c[3]), tex(c[4])])
longtable("bm_fam_rules", "@{}lp{1.9in}rrrrrr@{}",
          ["Id", "Family", "Princ.", "Mid-sized", "Both coders", "Any coder", "Phys.", "Gen."], rows,
          "Benchmarks (of 202) measuring at least one principle of each family under the three counting rules: the "
          "mid-sized model's codes; both the mid-sized and the small model (both coders); the mid-sized or small "
          "model on all 202 or the largest model on its random 60 (any coder). Statements that a family has no or "
          "few benchmarks use the any-coder rule. Phys., Gen.: share of the 2,018 physical-AI and 3,261 general-AI "
          "normative governance sources stating the family, as printed in the audit's summary. $^{\\dagger}$: the "
          "counts under the mid-sized and any-coder rules rest almost entirely on the coder artifact for lifecycle "
          "testing and monitoring and are not measurements; under the both-coders rule the family has no "
          "benchmark. ``Measured'' means that a benchmark has some task, scenario or metric for a principle of the "
          "family, not that it measures it well, at scale or outside simulation.",
          size=r"\scriptsize", raw_rows=True)
longtable("bm_fam_ci", "@{}lllll@{}",
          ["Id", "Mid-sized: measuring (95\\% CI)", "Central", "Both coders: measuring (95\\% CI)", "Central"], rows2,
          "Benchmarks measuring at least one principle of each family, with Wilson 95\\% intervals, and benchmarks "
          "for which a principle of the family is a central object (mid-sized model codes 2; under the both-coders "
          "rule, mid-sized codes 2 and small codes at least 1). $^{\\dagger}$: coder artifact (\\cref{tab:bm_fam_rules}).",
          size=r"\scriptsize", raw_rows=True)

# --- principles with no benchmark, by set and rule
h, ZS = md_table(r"^#### Principles with no benchmark, by set and rule", rows=5, cols=5)
longtable("bm_zero", "@{}p{2.6in}rrrr@{}", ["Set of principles", "Principles", "Mid-sized", "Both coders", "Any coder"],
          [cells(r) for r in ZS],
          "Principles with no benchmark, by set of principles and counting rule. Statements that principles have "
          "no benchmark use the any-coder rule.", size=r"\footnotesize")

# --- distribution of benchmark counts (sets x rule)
h, BS = md_table(r"^#### 4\. Coverage of behaviorally testable principles, Sonnet codes", rows=4, cols=6)
h, BB = md_table(r"^## 4\. Coverage of behaviorally testable principles, strict intersection", rows=4, cols=6, src=ANNEX)
SETN = {"STRICT": "Testable, strict", "BROAD": "Testable, broad", "ALL_128": "All principles",
        "non-B primary class (P or I)": "Not behavioral (process or institutional)"}
rows = []
for a, b in zip(BS, BB):
    if a[0] != b[0]:
        die("bins tables do not line up")
    rows.append([SETN[a[0]], "Mid-sized"] + cells(a[1:]))
    rows.append(["", "Both coders"] + cells(b[1:]))
longtable("bm_bins", "@{}p{2.1in}lrrrrr@{}", ["Set", "Rule", "Principles", "0", "1--2", "3--9", "10+"], rows,
          "Principles by the number of the 202 benchmarks measuring them, under the mid-sized model's codes and "
          "the both-coders rule. The any-coder counts of zero are in \\cref{tab:bm_zero}.", size=r"\footnotesize",
          raw_rows=True)

# --- all 128 principles
rows, groups, last = [], {}, None
for pid in sorted(BM):
    v = BM[pid]
    f = v["fam"]
    if f != last:
        groups[len(rows)] = "%s %s" % (f, [k for k, i in FAM_ID.items() if i == f][0])
        last = f
    nm = v["name"][0].upper() + v["name"][1:]
    setm = "strict" if v["strict"] else ("broad" if v["broad"] else "")
    anyc = str(v["any"]) if "any" in v else "--"
    mk = "$^{\\dagger}$" if pid == "P122" else ""
    rows.append([pid, tex(nm) + mk, v["cls"], setm, tex(v["sonnet"]), str(v["central"]), str(v["both"]), anyc,
                 tex(v["phys"]), tex(v["gen"])])
longtable("bm_principles", "@{}l p{1.55in} c l l r r r r r@{}",
          ["Id", "Principle", "Cl.", "Testable", "Mid-sized (95\\% CI)", "Central", "Both", "Any", "Phys.", "Gen."],
          rows,
          "Benchmarks (of 202) measuring each of the 128 principles. Cl.: majority testability class (B behavioral, "
          "P process, I institutional). Testable: member of the strict (29) or broad (62) set. Mid-sized: benchmarks "
          "the mid-sized model codes as measuring the principle, with Wilson 95\\% interval; Central: coded as a "
          "central object; Both: both the mid-sized and the small model code it; Any: any coder, given where the "
          "log reports it (the 29 strictly testable principles, the 28 specific to physical AI and the two top-20 "
          "lists; ``--'' otherwise). Phys., Gen.: share of physical-AI and general-AI normative governance sources "
          "stating the principle, as printed in the audit's tables. $^{\\dagger}$: coder artifact, not a measurement. "
          "Gaps are meaningful only for behaviorally testable principles; an institutional principle (a treaty, a "
          "licensing regime) is not expected to have a benchmark.", size=r"\scriptsize", group_rows=groups,
          raw_rows=True)

# --- the 29 strictly testable and the 28 specific principles
rows = []
for r in STR29:
    nm, fam, spec, ph, ge, s_, h_, b_, a_ = r
    mk = "$^{0}$" if a_ == "0" else ("$^{\\leq 2}$" if int(a_) <= 2 else "")
    rows.append([tex(nm[0].upper() + nm[1:]) + mk, fam_id(fam), TF.get(spec, spec), tex(ph), tex(ge),
                 s_, h_, b_, a_])
longtable("bm_strict29", "@{}p{2.05in}lcrrrrrr@{}",
          ["Principle", "Fam.", "Spec.", "Phys.", "Gen.", "Mid", "Small", "Both", "Any"], rows,
          "The 29 behaviorally testable principles (strict set): governance demand and benchmarks under each rule, "
          "in order of demand. Spec.: specific to physical AI in the codebook. Phys., Gen.: share of physical-AI "
          "and general-AI normative governance sources stating the principle (demand). Mid, Small: benchmarks "
          "coded by each model; Both: by both; Any: by any coder (including the largest model on its 60). "
          "$^{0}$: no benchmark under any coder (7 principles); $^{\\leq 2}$: at most two under any coder.",
          size=r"\scriptsize", raw_rows=True)

rows = []
for r in SPEC28:
    nm, te, ph, s_, b_, a_ = r
    mk = "$^{0}$" if a_ == "0" else ""
    rows.append([tex(nm[0].upper() + nm[1:]) + mk, TF.get(te, te), tex(ph), s_, b_, a_])
longtable("bm_specific28", "@{}p{2.6in}crrrr@{}",
          ["Principle", "Strict", "Phys.", "Mid", "Both", "Any"], rows,
          "The 28 principles specific to physical AI: share of physical-AI normative governance sources stating "
          "each, and benchmarks under each rule. $^{0}$: no benchmark under any coder (13 principles, of which "
          "3 are strictly testable).", size=r"\scriptsize", raw_rows=True)

# --- the 20 most-measured principles, mid-sized and both coders
h, TS = md_table(r"^The 20 most-measured principles \(all 128 considered\), of N = 202:", rows=20, cols=7)
h, TB = md_table(r"^The 20 most-measured principles \(all 128 considered\), of N = 202:", rows=20, cols=7, src=ANNEX)
rows = []
for k in range(20):
    a, b = TS[k], TB[k]

    def nm_(r):
        n = BM[r[0]]["name"]
        return tex(n[0].upper() + n[1:]) + ("$^{\\dagger}$" if r[0] == "P122" else "")
    rows.append([str(k + 1), nm_(a), tex(a[4]), tex(a[5]), nm_(b), tex(b[4]), tex(b[5])])
longtable("bm_top20", "@{}r p{1.12in} l r p{1.12in} l r@{}",
          ["", "Mid-sized model's codes", "Benchmarks (95\\% CI)", "Cent.", "Both coders", "Benchmarks (95\\% CI)",
           "Cent."], rows,
          "The 20 principles measured by the most benchmarks (of 202), under the mid-sized model's codes and under "
          "the both-coders rule. Cent.: benchmarks for which the principle is a central object. $^{\\dagger}$: coder "
          "artifact.", size=r"\scriptsize", raw_rows=True)

# --- concentration
h, CR = md_table(r"^#### Concentration under each rule", rows=4, cols=4)


def conc_bul(text):
    tot = re.search(r"Total \(benchmark, principle\) codes >= 1: (\d+) across", text).group(1)
    pr = re.search(r"Principles with at least one code: (\d+) of 128", text).group(1)
    t5 = re.search(r"5 most-measured principles: ([\d.]+%); in the 10 most-measured: ([\d.]+%)", text)
    half = re.search(r"Number of principles accounting for half of all codes: (\d+)", text).group(1)
    return tot, pr, t5.group(1), t5.group(2), half


sec5_s = LOG_TEXT[LOG_TEXT.index("#### 5. Concentration, Sonnet codes"):LOG_TEXT.index("#### 6. Demand versus measurement")]
sec5_b = ANNEX_TEXT[ANNEX_TEXT.index("## 5. Concentration, strict intersection"):ANNEX_TEXT.index("## 6. Demand versus")]
CS, CB = conc_bul(sec5_s), conc_bul(sec5_b)
RULEN = {"sonnet": "Mid-sized", "haiku": "Small", "both sonnet and haiku": "Both coders", "any coder": "Any coder"}
rows = []
for r in CR:
    extra = ["--"] * 4
    if r[0] == "sonnet":
        if CS[0] != r[1]:
            die("concentration totals differ (sonnet)")
        extra = [CS[1], tex(CS[2]), tex(CS[3]), CS[4]]
    if r[0] == "both sonnet and haiku":
        if CB[0] != r[1]:
            die("concentration totals differ (both)")
        extra = [CB[1], tex(CB[2]), tex(CB[3]), CB[4]]
    rows.append([RULEN[r[0]], tex(r[1]), tex(r[2]), tex(r[3])] + extra)
longtable("bm_conc", "@{}lrrrrrrr@{}",
          ["Rule", "Codes", "In safety family", "Share", "Principles coded", "Top 5", "Top 10", "Half"], rows,
          "Concentration of benchmark-principle codes under each rule. Codes: benchmark-principle pairs coded as "
          "measured. Principles coded: principles with at least one code. Top 5, Top 10: share of all codes on the "
          "5 and 10 most-measured principles. Half: number of principles that carry half of all codes. ``--'': not "
          "reported for this rule. Statements that benchmarks concentrate on a family use the both-coders rule.",
          size=r"\footnotesize", raw_rows=True)

h, CFS = md_table(r"^- Number of principles accounting for half of all codes: 4", rows=16, cols=4)
h, CFB = md_table(r"^- Number of principles accounting for half of all codes: 2", rows=16, cols=4, src=ANNEX)
rows = []
for a, b in zip(CFS, CFB):
    if a[0] != b[0]:
        die("concentration family tables do not line up")
    rows.append([a[0] + ("$^{\\dagger}$" if a[0] == "F16" else ""), tex(a[1]), tex(a[2]), tex(a[3]), tex(b[2]),
                 tex(b[3])])
longtable("bm_conc_fam", "@{}lp{2.4in}rrrr@{}",
          ["Id", "Family", "Mid-sized codes", "Share of 695", "Both-coder codes", "Share of 491"], rows,
          "Benchmark-principle codes by family. $^{\\dagger}$: the mid-sized model's codes in this family are "
          "almost all the coder artifact for lifecycle testing and monitoring.", size=r"\scriptsize", raw_rows=True)

# --- demand against measurement
h, RR = md_table(r"^#### Demand against measurement under each rule", rows=5, cols=5)
longtable("bm_rho", "@{}p{2.6in}rrrr@{}", ["Set of principles", "Principles", "Mid-sized", "Both coders", "Any coder"],
          [cells(r) for r in RR],
          "Demand against measurement: Spearman rank correlation, across principles, between the share of "
          "physical-AI normative governance sources stating a principle and the number of benchmarks measuring it.",
          size=r"\footnotesize")

h, DS = md_table(r"^#### 6\. Demand versus measurement, Sonnet codes", rows=3, cols=8)
h, DB = md_table(r"^## 6\. Demand versus measurement, strict intersection", rows=3, cols=8, src=ANNEX)
for r in DS + DB:
    if r[4] != "2000":
        die("bootstrap: not all 2000 draws valid")
rows1, rows2 = [], []
for a, b in zip(DS, DB):
    rows1.append([SETN[a[0]], "Mid-sized", a[1], tex(a[2]), tex(a[3])])
    rows1.append(["", "Both coders", b[1], tex(b[2]), tex(b[3])])
    rows2.append([SETN[a[0]], "Mid-sized", tex(a[5]), tex(a[6]), tex(a[7])])
    rows2.append(["", "Both coders", tex(b[5]), tex(b[6]), tex(b[7])])
longtable("bm_corr_boot", "@{}p{1.9in}lrll@{}", ["Set", "Rule", "Principles", "Spearman [95\\% CI]", "Pearson [95\\% CI]"],
          rows1,
          "Correlation across principles between governance demand (share of physical-AI normative sources) and "
          "the share of benchmarks measuring the principle, with percentile 95\\% intervals from 2,000 bootstrap "
          "resamples \\citep{Efron1979BootstrapMethods} of benchmarks (governance shares held fixed; all draws valid). The intervals reflect "
          "benchmark sampling only.", size=r"\footnotesize", raw_rows=True)
longtable("bm_dwc", "@{}p{1.35in}llll@{}", ["Set", "Rule", "DWC $\\geq$1", "DWC $\\geq$3", "DWC $\\geq$5"], rows2,
          "Demand-weighted coverage (DWC): the summed governance demand of the principles measured by at least $t$ "
          "benchmarks, over the summed demand of all principles in the set, with bootstrap 95\\% intervals as in "
          "\\cref{tab:bm_corr_boot}. For $t$ = 1 the point estimate sits at or near the upper end of its interval, "
          "because a resample can lose but never gain a principle measured by one or two benchmarks; that interval "
          "is shifted downward.", size=r"\scriptsize", raw_rows=True)

# --- principles per benchmark and time


def perb(text):
    m1 = re.search(r"Mean principles measured \(any\) per benchmark: ([\d.]+); median: ([\d.]+); min (\d+), max (\d+)", text)
    m2 = re.search(r"Mean principles coded central per benchmark: ([\d.]+); median: ([\d.]+)\.", text)
    m3 = re.search(r"Benchmarks measuring no principle at all: (\d+) of 202", text)
    m4 = re.search(r"Benchmarks whose codes all fall in a single family: (\d+) of 202 \(([\d.]+% \[[\d.]+%, [\d.]+%\])\)", text)
    if not (m1 and m2 and m3 and m4):
        die("principles-per-benchmark bullets not found")
    return [("Principles measured per benchmark: mean; median; min--max",
             "%s; %s; %s--%s" % m1.groups()),
            ("Principles coded central per benchmark: mean; median", "%s; %s" % m2.groups()),
            ("Benchmarks measuring no principle", m3.group(1)),
            ("Benchmarks whose codes all fall in one family", "%s (%s)" % (m4.group(1), tex(m4.group(2))))]


sec7_s = LOG_TEXT[LOG_TEXT.index("#### 7. Principles per benchmark, Sonnet"):LOG_TEXT.index("#### 8. Time, Sonnet")]
sec7_b = ANNEX_TEXT[ANNEX_TEXT.index("## 7. Principles per benchmark"):ANNEX_TEXT.index("## 8. Time, strict")]
PS, PB = perb(sec7_s), perb(sec7_b)
rows = [[a[0], a[1], b[1]] for a, b in zip(PS, PB)]
longtable("bm_perbench", "@{}p{2.0in}ll@{}", ["Measure (of 202 benchmarks)", "Mid-sized", "Both coders"], rows,
          "Principles per benchmark under the mid-sized model's codes and the both-coders rule (95\\% Wilson "
          "interval in brackets).", size=r"\footnotesize", raw_rows=True)

h, TMS = md_table(r"^#### 8\. Time, Sonnet codes", rows=5, cols=4)
h, TMB = md_table(r"^## 8\. Time, strict intersection", rows=5, cols=4, src=ANNEX)
tot_s = grab(r"outside family F02 \(safety of people and reliability of machines\): (\d+ of 202 \([\d.]+% \[[\d.]+%, [\d.]+%\]\))").group(1)
tot_b = re.search(r"outside family F02 \(safety of people and reliability of machines\): (\d+ of 202 \([\d.]+% \[[\d.]+%, [\d.]+%\]\))", ANNEX_TEXT).group(1)
rows = []
for a, b in zip(TMS, TMB):
    if a[0] != b[0] or a[1] != b[1]:
        die("time tables do not line up")
    rows.append([a[0], a[1], a[2], tex(a[3]), b[2], tex(b[3])])
_ms, _mb = re.match(r"(\d+) of 202 \((.+)\)$", tot_s), re.match(r"(\d+) of 202 \((.+)\)$", tot_b)
rows.append(["All", "202", _ms.group(1), tex(_ms.group(2)), _mb.group(1), tex(_mb.group(2))])
longtable("bm_time", "@{}lrrlrl@{}",
          ["Year", "Benchmarks", "Mid-sized", "Share [Wilson 95\\%]", "Both coders", "Share [Wilson 95\\%]"], rows,
          "Benchmarks measuring at least one principle outside the safety family, by year of first version, under "
          "the mid-sized model's codes and the both-coders rule. 61\\% of the benchmarks are from 2026, and the early "
          "years hold few benchmarks.", size=r"\footnotesize", raw_rows=True)

# ============================================================================ I. sensitivity (Part K)

h, KC = md_table(r"^##### Coverage of each group's expressions by a short list", rows=10, cols=8)
LISTN = {"general-AI top 20": "general-AI top 20", "pooled top 20": "pooled top 20"}
rows = [[tex(r[0]), tex(r[2]), tex(r[3]), tex(r[4]), tex(r[5]), tex(r[6]), tex(r[7])] for r in KC]
longtable("k_cov", "@{}p{1.7in}lrrrrr@{}",
          ["Codebook", "List", "Phys.\\ expr.", "Phys.\\ cov.", "Gen.\\ expr.", "Gen.\\ cov.", "Gap"], rows,
          "Coverage of physical-AI and general-AI normative main sources by a short list, under four versions of "
          "the codebook: (a) all 128 principles; (b) the 100 principles not specific to physical AI, with lists and "
          "denominators recomputed; (c) a merged codebook in which each specific principle is merged into a "
          "non-specific principle of its family (\\cref{tab:k_merge}); (d) the 16 families, with top-3 and top-5 "
          "family lists. Coverage is the share of the group's expressions (source-principle or source-family pairs "
          "coded present) on the listed units; gap: general minus physical, in "
          "points. \\Cref{app:coverage} gives the reading of these figures.", size=r"\scriptsize", raw_rows=True)

h, KM = md_table(r"^Merge rule for \(c\):", rows=28, cols=5)
rows = [[tex(r[0]), fam_id(r[1]), tex(r[2]), tex(r[3]), tex(r[4])] for r in KM]
longtable("k_merge", "@{}p{2.1in}lp{1.6in}rr@{}",
          ["Specific principle", "Fam.", "Merged into", "Share", "Target share"], rows,
          "Merge rule of the merged codebook (c): each principle specific to physical AI is merged (logical OR) into "
          "the non-specific principle of its family with the highest share among all normative main sources. "
          "Shares are of all 5,279 normative main sources, the target's before the merge.",
          size=r"\scriptsize", raw_rows=True)

h, KN = md_table(r"^Non-specific principles that differ \(q < 0\.05 in script 50\)", rows=67, cols=6, src=ANNEX)
nless = sum(1 for r in KN if float(r[4].split()[0]) < 1)
if nless != 49 or len(KN) - nless != 18:
    die("non-specific contrasts: expected 49 lower and 18 higher, got %d and %d" % (nless, len(KN) - nless))
rows = [[tex(r[0]), fam_id(r[1]), tex(r[2]), tex(r[3]), tex(r[4]), tex(r[5])] for r in KN]
longtable("k_nonspec", "@{}p{2.3in}lrrlr@{}", ["Principle", "Fam.", "Phys.", "Gen.", "Adjusted OR (95\\% CI)", "$q$"],
          rows,
          "The 67 principles not specific to physical AI whose adjusted contrast differs ($q<0.05$), of the 85 "
          "non-specific principles expressed by at least 100 sources (only these are modeled); 49 are stated less "
          "often in physical-AI sources (first) and 18 more often. Adjusted for voice, region, period, document form, "
          "language and log text length, standard errors clustered by issuing organization; shares are of "
          "normative main sources. Associations with the topic of the source, not causal effects. Principles with "
          "between-model $\\kappa$ below 0.60 are marked in \\cref{tab:master}.", size=r"\scriptsize", raw_rows=True)

h, KF = md_table(r"^##### Family-level adjusted odds ratios, physical against general, with and without", rows=16, cols=8)
rows = [[fam_id(r[0]), tex(r[1]), tex(r[2]), tex(r[3]), tex(r[4]), tex(r[5]), tex(r[6]), tex(r[7])] for r in KF]
longtable("k_fam_nonspec", "@{}lrlllll l@{}",
          ["Id", "Drop.", "Full: phys./gen.", "OR (95\\% CI)", "$q$", "Non-spec.: phys./gen.", "OR (95\\% CI)", "$q$"],
          rows,
          "Family-level adjusted odds ratios, physical-AI against general-AI normative main sources, as estimated "
          "(full) and with the principles specific to physical AI left out of the family indicator (non-spec.). "
          "Drop.: number of specific principles left out. Adjustment and clustering as in \\cref{tab:emb_families}.",
          size=r"\scriptsize", raw_rows=True)

h, KW = md_table(r"^\*\*\(i\) without weapons and defence\*\*", rows=16, cols=5)
h, KAll = md_table(r"^\*\*all physical vs all general\*\* \(physical 2018, general 3261\)", rows=16, cols=5)
rows = []
for a, b in zip(KAll, KW):
    if a[0] != b[0]:
        die("weapons tables do not line up")
    rows.append([fam_id(a[0]), tex(a[3]), tex(a[4]), tex(b[1]), tex(b[2]), tex(b[3]), tex(b[4])])
longtable("k_weapons", "@{}llllrll@{}",
          ["Id", "All: OR (95\\% CI)", "$q$", "W/o: phys.", "Gen.", "OR (95\\% CI)", "$q$"], rows,
          "Family-level adjusted odds ratios with all sources and without weapons and defense content (w/o): 519 "
          "physical-AI sources dropped (autonomous weapon among their kinds of machine, 363, or defense among their "
          "sectors, 515) and 153 general-AI sources in the defense sector; 1,499 physical-AI and 3,108 general-AI "
          "sources kept. $q$: Benjamini-Hochberg within the subset. Adjustment as in \\cref{tab:emb_families}.",
          size=r"\scriptsize", raw_rows=True)

# per kind of machine: all 16 families, two kinds side by side
KINDS = re.findall(r"\*\*\(ii\) (\w+)\*\* \(physical (\d+), general 3261\)", ANNEX_TEXT)
if len(KINDS) != 13:
    die("expected 13 kinds of machine in the annex, got %d" % len(KINDS))
KT = {}
GEN_BY_FAM = None
for k, n in KINDS:
    h, T = md_table(r"^\*\*\(ii\) %s\*\*" % k, rows=16, cols=5, src=ANNEX)
    gen = [r[2] for r in T]
    if GEN_BY_FAM is None:
        GEN_BY_FAM = gen
    elif gen != GEN_BY_FAM:
        die("general-AI shares differ between kinds of machine")
    KT[k] = (n, T)
out = []
out.append("{\\scriptsize\n\\setlength{\\tabcolsep}{2.5pt}\n\\begin{longtable}{@{}llrlrrlr@{}}\n")
cap = ("Adjusted family contrasts for each of the 13 kinds of machine with at least 100 normative physical-AI "
       "sources: the sources of that kind against all 3,261 general-AI normative sources (Gen.: their share, the "
       "same for every kind). Adjustment and clustering as in \\cref{tab:emb_families}; $q$: Benjamini-Hochberg "
       "within each kind (16 families). A source can count in several kinds. Kinds were assigned by a language "
       "model (first-pass between-model $\\kappa$ from 0.44 for industrial arms to 0.87 for surgical robots), so "
       "results for industrial arms and service robots are read with caution. Family ids as in \\cref{tab:families}.")
out.append("\\caption{%s}\\label{tab:k_kinds}\\\\\n\\toprule\n" % cap)
head = "Id & Gen. & Phys. & OR (95\\% CI) & $q$ & Phys. & OR (95\\% CI) & $q$ \\\\\n\\midrule\n"
out.append(head + "\\endfirsthead\n\\multicolumn{8}{l}{\\textit{Table \\thetable{} continued}}\\\\\n\\toprule\n" + head +
           "\\endhead\n\\midrule\n\\multicolumn{8}{r}{\\textit{continued on next page}}\\\\\n\\endfoot\n\\bottomrule\n\\endlastfoot\n")
klist = [k for k, n in KINDS]
for i in range(0, 13, 2):
    pair = klist[i:i + 2]
    if i > 0:
        out.append("\\midrule\n")
    hdr = ["", ""]
    for k in pair:
        hdr.append("\\multicolumn{3}{c}{\\textit{%s} ($n$ = %s)}" % (tex(pretty_tag(k)), KT[k][0]))
    if len(pair) == 1:
        hdr.append("\\multicolumn{3}{c}{}")
    out.append(" & ".join(hdr) + " \\\\\n")
    for j in range(16):
        fam = KT[pair[0]][1][j][0]
        row = [fam_id(fam), tex(GEN_BY_FAM[j])]
        for k in pair:
            r = KT[k][1][j]
            if r[0] != fam:
                die("family order differs between kinds")
            row += [tex(r[1]), tex(r[3]), tex(r[4])]
        if len(pair) == 1:
            row += ["", "", ""]
        out.append(" & ".join(row) + " \\\\\n")
out.append("\\end{longtable}\n}\n")
write("k_kinds", "".join(out))

h, KNA = md_table(r"^###### Result tables\nBetween-model agreement", rows=5, cols=3) if False else md_table(
    r"^Between-model agreement \(Haiku against Sonnet, first pass, 460 sources read by both\)", rows=5, cols=3)
FLD = {"issuer_type": "Issuer type", "voice (model levels)": "Voice (levels used in the model)",
       "document_form": "Document form", "document form (model levels)": "Document form (levels used in the model)",
       "region (World Bank, first issuer country)": "Region (World Bank, first issuer country)"}
h, KNS = md_table(r"^Replications: 200 \(seed 51\)", rows=16, cols=12)
rows = [[FLD[r[0]], tex(r[1]), tex(r[2])] for r in KNA]
longtable("k_noise_agree", "@{}p{2.6in}rr@{}", ["Label", "Sources read by both", "Agreement"], rows,
          "Between-model agreement (small against mid-sized model, first pass) on the covariate labels used in the "
          "adjusted models; the simulation of \\cref{tab:k_noise} reassigns each label with probability one minus "
          "the raw-field agreement.", size=r"\footnotesize", raw_rows=True)
rows = []
for r in KNS:
    rows.append([fam_id(r[0]), tex(r[1]), tex(r[2]), tex(r[3]), "%s [%s, %s]" % (r[4], r[5], r[6]), tex(r[8]),
                 tex(r[9]) if r[9] else "", tex(r[10]) if r[10] else "", tex(r[11]) if r[11] else ""])
    if r[7] != "200":
        die("noise simulation: replications not 200")
longtable("k_noise", "@{}llllllrrr@{}",
          ["Id", "OR", "$p$", "$q$", "Median OR [2.5\\%, 97.5\\%]", "Dir.\\ ch.", "$p\\geq$0.05", "$q\\geq$0.05",
           "$p<$0.05"], rows,
          "Noise in the covariate labels: 200 replications in which each source's voice, document form and region are "
          "independently moved to a different category with probability one minus the observed between-model "
          "agreement (voice 0.076, form 0.109, region 0.061), drawn in proportion to category frequencies, and the "
          "16 family models refitted. OR, $p$, $q$: original estimate. Dir.\\ ch.: replications in which the "
          "odds ratio changes side of 1. $p\\geq$0.05, $q\\geq$0.05: replications losing significance, among "
          "families significant originally; $p<$0.05: replications gaining it, among families not significant "
          "originally. Covers random misclassification at the observed rates only, not label errors correlated "
          "with physical AI.", size=r"\scriptsize", raw_rows=True)

# coder disagreement by group (A4)


def a4_tables(anchor_tab, disc_prefix, tag, label, cap_sample):
    h, T = md_table(anchor_tab, rows=17, cols=13, src=ANNEX)
    dl = None
    for line in ANNEX:
        if line.startswith(disc_prefix):
            dl = line[len("Discordant counts (primary only / second only), physical then general: "):]
            break
    if dl is None:
        die("discordant counts line not found for %s" % tag)
    disc = re.findall(r"(all cells|[A-Z][^;]*?) (\d+)/(\d+) and (\d+)/(\d+)", dl)
    if len(disc) != 17:
        die("discordant counts for %s: expected 17, got %d" % (tag, len(disc)))
    r1, r2 = [], []
    for r, d in zip(T, disc):
        if norm_name(r[0]) != norm_name(d[0]):
            die("discordant counts do not line up for %s" % tag)
        uid = "All cells" if r[0] == "all cells" else fam_id(r[0])
        r1.append([uid, tex(r[1]), tex(r[2]), tex(r[3]), tex(r[4]), tex(r[5]), tex(r[6])])
        r2.append([uid, tex(r[7]), tex(r[8]), tex(r[9]), tex(r[10]), tex(r[11]), tex(r[12]),
                   "%s/%s; %s/%s" % d[1:]])
    longtable("k_a4_%s_agree" % tag, "@{}llllll l@{}",
              ["Unit", "$n$ phys./gen.", "Prev.\\ phys.\\ prim./sec.", "Prev.\\ gen.\\ prim./sec.", "Agree phys./gen.",
               "$\\kappa$ phys./gen.", "Pos.\\ agree"], r1,
              "Coder disagreement by group, small model (primary, the codes analyzed) against the %s (second coder), "
              "%s: prevalence of each family under each coder, raw agreement, $\\kappa$ and positive agreement in "
              "physical-AI and general-AI sources. Only main-corpus sources. Both coders are models of one family; "
              "errors they share cannot be seen here." % (label, cap_sample), size=r"\scriptsize", raw_rows=True)
    longtable("k_a4_%s_ratio" % tag, "@{}lllllll l@{}",
              ["Unit", "Ratio phys.", "Ratio gen.", "Ratio of ratios", "Boot.\\ $p$", "Fisher dir.\\ $p$",
               "Fisher dis.\\ $p$", "Disc.\\ phys.; gen."], r2,
              "Coder disagreement by group, %s, continued. Ratio: primary prevalence over second-coder prevalence, "
              "with 95\\%% percentile bootstrap interval over sources (2,000 resamples). Ratio of ratios: physical "
              "over general (below 1: the primary coder under-codes physical-AI sources more than general-AI "
              "sources); Boot.\\ $p$ from the same resamples. Fisher dir.\\ $p$: whether the split of discordant "
              "sources between primary-only and second-only differs by group; Fisher dis.\\ $p$: whether the share "
              "of discordant sources (cells, for all cells) differs by group; blank where undefined. Disc.: discordant "
              "counts, primary only / second only, physical-AI then general-AI sources. Not corrected for 16 "
              "families." % label, size=r"\scriptsize", raw_rows=True)


a4_tables(r"^\*\*Haiku vs Sonnet\*\*$", "Discordant counts (primary only / second only), physical then general: all cells 371",
          "sonnet", "mid-sized model", "324 sources (211 physical-AI, 113 general-AI) of the 460 double-coded")
a4_tables(r"^\*\*Haiku vs Opus\*\*$", "Discordant counts (primary only / second only), physical then general: all cells 102",
          "opus", "largest model", "67 sources (45 physical-AI, 22 general-AI) of the 100 double-coded")
# the a4_tables discordant prefix includes the first numbers; re-check they belong to the right line
h, OS = md_table(r"^\*\*Haiku vs Sonnet\*\* \(physical 211, general 113\)", rows=16, cols=5, src=ANNEX)
h, OO = md_table(r"^\*\*Haiku vs Opus\*\* \(physical 45, general 22\)", rows=16, cols=5, src=ANNEX)
rows = []
for a, b in zip(OS, OO):
    if a[0] != b[0]:
        die("A4 odds-ratio tables do not line up")
    rows.append([fam_id(a[0]), tex(a[2]), tex(a[4]), tex(b[2]), tex(b[4])])
longtable("k_a4_or", "@{}lllll@{}",
          ["Id", "Small (Sonnet sample)", "Mid-sized", "Small (Opus sample)", "Largest"], rows,
          "Unadjusted physical-against-general odds ratios (95\\% CI; Haldane correction, \\citealp{Haldane1956EstimationSignificance}) within the two audit "
          "samples, computed from each coder's codes: 211 physical-AI and 113 general-AI sources coded by the small "
          "and the mid-sized model; 45 and 22 coded by the small and the largest model. The family shares under "
          "each coder are in \\cref{tab:k_a4_sonnet_agree,tab:k_a4_opus_agree}. The largest model's sample is small "
          "and its intervals are wide.", size=r"\scriptsize", raw_rows=True)

# differential-error grids (A5)
fams_a5 = re.findall(r"^\*\*([A-Z][^*]+)\*\*: observed physical ([\d.]+%), general ([\d.]+%), unadjusted OR ([\d.]+), "
                     r"adjusted OR ([\d.]+)\.$", ANNEX_TEXT, re.M)
if len(fams_a5) != 12:
    die("A5 grids: expected 12 families, got %d" % len(fams_a5))
rows, groups = [], {}
for fam, ph, ge, uo, ao in fams_a5:
    h, T = md_table(r"^\*\*%s\*\*: observed physical" % re.escape(fam), rows=3, cols=5, src=ANNEX)
    groups[len(rows)] = "%s %s: observed %s / %s; OR unadjusted %s, adjusted %s" % (fam_id(fam), fam, ph, ge, uo, ao)
    for r in T:
        cl = []
        for c in r[1:]:
            c = c.replace("s_phys ", "").replace("; OR corr. ", "; ").replace("impossible", "imp.")
            cl.append(tex(c))
        rows.append([tex(r[0].replace("sp ", ""))] + cl)
longtable("k_grid", "@{}lllll@{}",
          ["Specificity", "$s_{gen}$ 0.6", "$s_{gen}$ 0.7", "$s_{gen}$ 0.8", "$s_{gen}$ 0.9"], rows,
          "Differential error needed to remove each significant family contrast. Model: observed = $s\\pi$ + "
          "$(1-sp)(1-\\pi)$, with the same specificity $sp$ in both groups. Each cell gives the sensitivity in "
          "physical-AI sources ($s_{phys}$) at which the true physical-AI prevalence would equal the true general-AI "
          "prevalence, given $sp$ and the general-AI sensitivity $s_{gen}$; then the unadjusted odds ratio corrected "
          "for non-differential error (the same $s$ and $sp$ in both groups). imp.: implied prevalence or "
          "sensitivity outside [0, 1]; n/a: corrected odds ratio undefined. Computed on unadjusted prevalences, so "
          "it does not address adjusted contrasts that differ much from the unadjusted ones (accountability; "
          "dignity).", size=r"\scriptsize", group_rows=groups, raw_rows=True)

# A6: lists against benchmarks
h, A6S = md_table(r"^Benchmarks: 202 embodied-AI benchmarks from", rows=21, cols=4)
QN = {"principles": "Principles", "testable strict": "Testable, strict", "testable broad": "Testable, broad"}


def a6q(q):
    q = q.replace("zero benchmarks, ", "No benchmark: ").replace("Sonnet", "mid-sized")
    q = q.replace("testable strict: ", "Testable, strict: ").replace("testable broad: ", "Testable, broad: ")
    q = q.replace("share of benchmark codes, ", "Share of benchmark codes: ")
    q = q.replace(": zero, ", ": none, ")
    return QN.get(q, q[0].upper() + q[1:])


rows = [[tex(a6q(r[0])), tex(r[1]), tex(r[2]), tex(r[3])] for r in A6S]
longtable("k_a6", "@{}p{2.6in}rrr@{}",
          ["Quantity", "Physical-AI top 20", "General-AI top 20", "28 specific"], rows,
          "Most-stated principles against benchmarks: for the 20 principles stated most often in physical-AI and "
          "in general-AI normative sources, and for the 28 principles specific to physical AI, the number of "
          "principles with no benchmark (or at most two) under each rule, overall and among the behaviorally "
          "testable ones, and the list's share of all benchmark-principle codes. Most principles with no benchmark "
          "in the two top-20 lists are policy goals or governance stances that are not behaviorally testable; for "
          "them a zero says little about a gap in benchmarks.", size=r"\scriptsize", raw_rows=True)

rows = []
for r in A6L1:
    rk, pid, nm, fam, scope, ts, tb, ph, ge, s_, b_, a_ = r
    mk = "$^{\\dagger}$" if pid == "P122" else ""
    rows.append([rk, tex(nm) + mk, fam_id(fam), SCOPE[scope], "yes" if ts == "True" else "no",
                 "yes" if tb == "True" else "no", tex(ph), tex(ge), s_, b_, a_])
longtable("k_a6_list", "@{}r p{1.75in} l l c c r r r r r@{}",
          ["", "Principle", "Fam.", "Scope", "Strict", "Broad", "Phys.", "Gen.", "Mid", "Both", "Any"], rows,
          "The 20 principles stated most often in physical-AI normative main sources, with the benchmarks measuring "
          "each under the three rules. Strict, Broad: behaviorally testable in the strict or broad sense. "
          "$^{\\dagger}$: coder artifact, not a measurement.", size=r"\scriptsize", raw_rows=True)

# ============================================================================ J. labels (Part L)

# The stratum cells of this table contain a "|" (mode|group); read them as mode/group.
for _i, _l in enumerate(LOG):
    if re.match(r"^\| [a-z_]+\|(physical|general) \|", _l):
        LOG[_i] = re.sub(r"^\| ([a-z_]+)\|(physical|general) ", r"| \1/\2 ", _l)
h, LS = md_table(r"^##### Sample$", rows=14, cols=5, after=r"^#### Part 1\. Mode labels")
MODES = ["binding_obligation", "commitment", "recommendation", "value_statement", "analysis", "critique", "reported"]
MODEN = {"binding_obligation": "Binding obligation", "commitment": "Commitment", "recommendation": "Recommendation",
         "value_statement": "Value statement", "analysis": "Analysis", "critique": "Critique",
         "reported": "Reported without a position"}
D = {tuple(r[0].split("/")): r[1:] for r in LS}
rows = []
for mo in MODES:
    p_, g_ = D[(mo, "physical")], D[(mo, "general")]
    if p_[1] != p_[2] or g_[1] != g_[2]:
        die("not every sampled statement was coded by the second coder")
    rows.append([MODEN[mo], tex(p_[0]), tex(g_[0]), p_[1], g_[1], p_[3], g_[3]])
popsum = sum(int(D[k][0]) for k in D)
if popsum != 35960:
    die("mode population does not sum to 35,960")
longtable("l_mode_sample", "@{}lrrrrrr@{}",
          ["Original mode", "Pop.\\ phys.", "Pop.\\ gen.", "Sample phys.", "Sample gen.", "Largest phys.",
           "Largest gen."], rows,
          "Mode labels: population (first-pass statements in main-corpus sources that carry a codebook principle, "
          "35,960; the base of the hardness index) and stratified sample of 800, by the original (small-model) mode "
          "and physical-AI or general-AI source. Every sampled statement was re-coded by the mid-sized model; the "
          "largest model re-coded a random 250.", size=r"\footnotesize", raw_rows=True)

h, LD = md_table(r"^##### Mode distribution in the population, estimated from the sample", rows=7, cols=5)
for r in LD:
    if not re.match(r"^([\d.]+%) \[\1, \1\]$", r[3]):
        die("original mode share has a non-degenerate interval: %r" % r[3])
rows = [[MODEN[r[0]], tex(r[2]), tex(r[1]), tex(r[3].split(" [")[0])] for r in LD]
for r in LD:
    if r[3] != r[4]:
        die("original mode shares differ between frames")
longtable("l_mode_dist", "@{}llll@{}", ["Mode", "Mid-sized", "Largest", "Original"], rows,
          "Mode distribution in the population, estimated from the stratified sample under each coder (weighted to "
          "the population; bootstrap 95\\% intervals). The original coder's shares are population values and have no "
          "sampling interval. Shares of single soft modes depend on the coder.", size=r"\footnotesize", raw_rows=True)

h, LH = md_table(r"^##### Hardness under each coder", rows=10, cols=5)
rows, groups, last = [], {}, None
for r in LH:
    if r[0] != last:
        groups[len(rows)] = "Sample of 800" if r[0] == "sample of 800" else "Random subsample re-coded by the largest model"
        last = r[0]
    if not re.match(r"^([\d.]+) \[\1, \1\]$", r[2]):
        die("original hardness has a non-degenerate interval: %r" % r[2])
    rows.append([tex(r[1][0].upper() + r[1][1:]), tex(r[2].split(" [")[0]), tex(r[3]), tex(r[4]) if r[4] else ""])
longtable("l_hard", "@{}p{2.4in}lll@{}", ["Quantity", "Original", "Mid-sized", "Largest"], rows,
          "Hardness (binding obligations as a percentage of prescriptive statements: obligations, commitments, "
          "recommendations and value statements) under each coder, weighted to the population, with bootstrap 95\\% "
          "intervals. Because the sample is stratified by original mode and group, the original coder's value "
          "equals the population value (all 15.8\\%, physical-AI 21.2\\%, general-AI 11.8\\%) and has no sampling "
          "interval.", size=r"\footnotesize", group_rows=groups, raw_rows=True)

# confusion matrices (modes)
rows, groups = [], {}
for anc, lab in [(r"^### Confusion matrix: original \(rows\) by claude-sonnet-5-5", "Original (rows) by mid-sized model (columns), sample of 800"),
                 (r"^### Confusion matrix: original \(rows\) by claude-opus-5-5", "Original (rows) by largest model (columns), 250"),
                 (r"^### Confusion matrix: claude-sonnet-5-5 \(rows\) by claude-opus-5-5", "Mid-sized model (rows) by largest model (columns), 250")]:
    h, T = md_table(anc, rows=7, cols=8, src=ANNEX)
    if h[1:] != MODES or [r[0] for r in T] != MODES:
        die("mode confusion matrix order")
    groups[len(rows)] = lab
    for r in T:
        rows.append([MODEN[r[0]]] + r[1:])
longtable("l_mode_conf", "@{}lrrrrrrr@{}",
          ["", "Bind.", "Comm.", "Rec.", "Value", "Anal.", "Crit.", "Rep."], rows,
          "Confusion matrices of the mode labels, counts in the sample (not weighted). Bind.: binding obligation; "
          "Comm.: commitment; Rec.: recommendation; Value: value statement; Anal.: analysis; Crit.: critique; "
          "Rep.: reported without a position.", size=r"\footnotesize", group_rows=groups, raw_rows=True)

# agreement (modes)
h, LA = md_table(r"^Binary 'binding vs other prescriptive' is restricted", rows=60, cols=8, src=ANNEX)
CN = {"original": "original", "claude-sonnet-5-5": "mid-sized", "claude-opus-5-5": "largest"}
MEAS = {"all seven modes": "All seven modes", "binding vs other prescriptive (both prescriptive)":
        "Binding vs other prescriptive", "binding vs any other mode (unrestricted)": "Binding vs any other mode",
        "prescriptive vs not": "Prescriptive vs not"}
rows, groups, last = [], {}, None
for r in LA:
    key = (r[0], r[1])
    if key != last:
        groups[len(rows)] = "%s against %s" % (CN[r[0]][0].upper() + CN[r[0]][1:], CN[r[1]])
        last = key
    rows.append([tex(r[2]), MEAS[r[3]], r[4], tex(r[5]), tex(r[6]), tex(r[7])])
longtable("l_mode_agree", "@{}p{1.15in}p{1.3in}rlll@{}",
          ["Subset", "Measure", "$n$", "$\\kappa$ [95\\% CI]", "Weighted $\\kappa$", "Weighted agreement"], rows,
          "Agreement on the mode labels, by pair of coders and subset. Binding vs other prescriptive is restricted "
          "to statements both coders call prescriptive (the distinction hardness rests on); binding vs any other "
          "mode uses all statements. Weighted figures weight items to the population. Intervals: 2,000 bootstrap "
          "resamples within strata; statements from one source are treated as independent. Rows with very small "
          "$n$ (quote not located) have intervals that understate the uncertainty.", size=r"\scriptsize",
          group_rows=groups, raw_rows=True)

# tensions: sample
h, TSm = md_table(r"^##### Sample$", rows=4, cols=5, after=r"^#### Part 2\. Tension classification")
RES = {"first_prevails": "First side prevails", "second_prevails": "Second side prevails",
       "balanced_or_conditional": "Balanced or conditional", "left_open": "Left open"}
rows = [[RES[r[0]], tex(r[1]), r[2], r[3], r[4]] for r in TSm]
longtable("l_ten_sample", "@{}lrrrr@{}",
          ["Original resolution", "Population", "Sampled", "Mid-sized coded", "Largest coded"], rows,
          "Classification of named conflicts: population (tensions named by main-corpus sources, 6,907) and "
          "sample of 500, stratified by the original resolution class (at least 60 per class).",
          size=r"\footnotesize", raw_rows=True)

h, TSh = md_table(r"^Full-population values under the original coder", rows=24, cols=6)
rows, groups, last = [], {}, None
for r in TSh:
    key = (r[0], r[1])
    if key != last:
        groups[len(rows)] = "%s, %s" % ("Sample of 500" if r[0] == "sample of 500" else "Random subsample re-coded by the largest model (200)", r[1])
        last = key
    rows.append([tex(r[2][0].upper() + r[2][1:]), tex(r[3]), tex(r[4]), tex(r[5]) if r[5] else ""])
longtable("l_ten_shares", "@{}p{1.6in}p{1.18in}p{1.18in}p{1.18in}@{}", ["Quantity", "Original", "Mid-sized", "Largest"],
          rows,
          "Headline shares of the conflict analysis under each coder, weighted to the population and unweighted, "
          "with bootstrap 95\\% intervals and the number of sample items in the base ($n$). The base is value "
          "conflicts with both sides mapped to a principle under the coder in question. Full-population values "
          "under the original coder: balance or condition 62.7\\%, left open 13.9\\%, one side prevails 23.4\\%, "
          "innovation a party 47.2\\%, innovation gives way 74.8\\% (of 436 settled innovation conflicts).",
          size=r"\scriptsize", group_rows=groups, raw_rows=True)

h, TOv = md_table(r"^Items that a coder counts as a settled innovation conflict", rows=3, cols=11)
rows = [[CN[r[0]], CN[r[1]]] + r[2:] for r in TOv]
longtable("l_ten_overlap", "@{}llrrrrrrrrr@{}",
          ["A", "B", "A", "B", "Both", "Same dir.", "Both give way", "Only A", "Only A, gives way", "Only B",
           "Only B, gives way"], rows,
          "Settled innovation conflicts in the sample (unweighted counts): items each coder counts as a settled "
          "conflict with innovation on one side, items both count, whether they agree on the direction, and items "
          "only one coder counts. Where both coders count an item, they agree on the direction in every case.",
          size=r"\scriptsize", raw_rows=True)

rows, groups = [], {}
for anc, lab in [(r"^### Confusion matrix, resolution: original \(rows\) by claude-sonnet-5-5", "Original (rows) by mid-sized model (columns), 500"),
                 (r"^### Confusion matrix, resolution: original \(rows\) by claude-opus-5-5", "Original (rows) by largest model (columns), 200"),
                 (r"^### Confusion matrix, resolution: claude-sonnet-5-5 \(rows\) by claude-opus-5-5", "Mid-sized model (rows) by largest model (columns), 200")]:
    h, T = md_table(anc, rows=4, cols=5, src=ANNEX)
    groups[len(rows)] = lab
    for r in T:
        rows.append([RES[r[0]]] + r[1:])
rows_k, groups_k = [], {}
KN_ = {"value_conflict": "Value conflict", "engineering_tradeoff": "Engineering trade-off", "other": "Other"}
for anc, lab in [(r"^### Confusion matrix, kind: original \(rows\) by claude-sonnet-5-5", "Original by mid-sized, 500"),
                 (r"^### Confusion matrix, kind: original \(rows\) by claude-opus-5-5", "Original by largest, 200"),
                 (r"^### Confusion matrix, kind: claude-sonnet-5-5 \(rows\) by claude-opus-5-5", "Mid-sized by largest, 200")]:
    h, T = md_table(anc, rows=3, cols=4, src=ANNEX)
    groups_k[len(rows_k)] = lab
    for r in T:
        rows_k.append([KN_[r[0]]] + r[1:])
longtable("l_ten_conf", "@{}lrrrr@{}", ["", "First prev.", "Second prev.", "Balanced", "Left open"], rows,
          "Confusion matrices of the resolution class of named conflicts, counts in the sample (not weighted); rows "
          "are the first coder named.", size=r"\footnotesize", group_rows=groups, raw_rows=True)
longtable("l_kind_conf", "@{}lrrr@{}", ["", "Value conflict", "Engineering trade-off", "Other"], rows_k,
          "Confusion matrices of the kind of named tension, counts in the sample (not weighted).",
          size=r"\footnotesize", group_rows=groups_k, raw_rows=True)

h, TA = md_table(r"^Family of 'other' is 'other'\.", rows=45, cols=7, src=ANNEX)
rows, groups, last = [], {}, None
for r in TA:
    key = (r[0], r[1])
    if key != last:
        groups[len(rows)] = "%s against %s" % (CN[r[0]][0].upper() + CN[r[0]][1:], CN[r[1]])
        last = key
    rows.append([tex(r[2][0].upper() + r[2][1:]), r[3], tex(r[4]), tex(r[5]), tex(r[6])])
longtable("l_ten_agree", "@{}p{2.6in}rrll@{}", ["Measure", "$n$", "Agreement", "$\\kappa$ [95\\% CI]",
                                               "Weighted $\\kappa$"], rows,
          "Agreement on the classification of named conflicts, by pair of coders. Side A and side B: the codebook "
          "principle (or its family) on each side of the conflict, ``other'' included. Which side prevails: among "
          "tensions both coders call settled for one side. Intervals: 2,000 bootstrap resamples within strata.",
          size=r"\scriptsize", group_rows=groups, raw_rows=True)


# ============================================================================ G. criterion check (Part J)

h, JR = md_table(r"^#### Retrieval$", rows=10, cols=2, after=r"^# Part J\.")
JRN = {"Retrieved, identity check passed automatically": "Retrieved; identity check passed automatically",
       "Retrieved, identity confirmed by hand": "Retrieved; identity confirmed on reading"}
rows = []
for a, b in JR:
    a = a.replace("**", "")
    b = b.replace("**", "")
    rows.append([tex(JRN.get(a, a)), tex(b)])
tot = sum(lead_int(b.replace("**", "")) for a, b in JR if not a.startswith("**Usable"))
if lead_int(JR[0][1]) + lead_int(JR[1][1]) != lead_int(JR[2][1].replace("**", "")):
    die("retrieved documents do not add up to the usable count")
if tot != 200:
    die("retrieval outcomes do not sum to 200: %d" % tot)
longtable("j_retrieval", "@{}p{2.9in}p{2.4in}@{}", ["Outcome", "Documents"], rows,
          "Retrieval of the 200 reference guidelines. Every usable text is a current live copy; the web archive's "
          "snapshot host could not be reached, so no archived copy was used. Twelve of the 19 documents excluded on "
          "reading had passed the automatic identity check (expired or repurposed pages, generic hub pages, home "
          "pages reached through attachment links).", size=r"\footnotesize", raw_rows=True)

h, JP = md_table(r"^#### Primary result \(Haiku", rows=13, cols=2)
rows = [[tex(a.replace("model − reference", "model minus reference")), tex(b.replace("–", "--"))] for a, b in JP]
m = grab(r"Cells: (\d+) both positive, (\d+) reference only, (\d+) model only, (\d+) both negative\. Per document, "
         r"the reference lists ([\d.]+) categories on average and the closed pass implies ([\d.]+)\.")
if sum(int(x) for x in m.groups()[:4]) != 1632:
    die("criterion cells do not sum to 1,632")
JCELLS = m.groups()
longtable("j_primary", "@{}p{2.6in}p{2.7in}@{}", ["Pooled over 1,632 document-category cells", "Value (95\\% CI)"], rows,
          "Criterion check, primary analysis: closed-pass codes of the small model (code $\\geq$1), mapped to the 17 "
          "reference categories by the majority crosswalk, against the reference coding, 96 documents. Intervals: "
          "percentile bootstrap over documents (2,000 resamples). Cells: %s both positive, %s reference only, %s "
          "closed pass only, %s both negative. Per document the reference coding lists %s categories on average and "
          "the closed pass implies %s. Macro means are unweighted over categories where the measure is defined. "
          "Sensitivity and specificity are relative to the reference coding. Disagreement can come from either side."
          % JCELLS, size=r"\footnotesize", raw_rows=True)

h, JC = md_table(r"^\*\*Per category\*\* \(n = 96 each", rows=17, cols=8)
rows = [[tex(r[0].replace("/", "/\\allowbreak ").replace("&", "and")) if False else
         tex(r[0]).replace("/", "/\\allowbreak{}")] + [tex(x.replace("−", "-")) for x in r[1:]] for r in JC]
longtable("j_category", "@{}p{2.15in}rrrrrrr@{}",
          ["Reference category", "Ref.\\ prev.", "Model prev.", "Sens.", "Spec.", "PPV", "$\\kappa$", "AC1"], rows,
          "Criterion check by reference category (96 documents each; primary analysis). Ref.\\ prev., Model prev.: "
          "share of documents positive under the reference coding and under the mapped closed pass. Categories with "
          "two to four reference-positive documents (intellectual property; children and adolescents) have very wide "
          "intervals.", size=r"\scriptsize", raw_rows=True)

h, JV = md_table(r"^#### Pre-specified sensitivity analyses", rows=11, cols=7)
JVN = {"Emphasized only (code = 2)": "Emphasized codes only (code 2)", "Sonnet as coder": "Mid-sized model as coder",
       "Post hoc: reference passage findable (n = 84)": "Post hoc: a reference passage findable (n = 84)"}
rows = [[tex(JVN.get(r[0], r[0]))] + [tex(x.replace("–", "--").replace("−", "-")) for x in r[1:]] for r in JV]
longtable("j_variants", "@{}p{1.75in}rrrllr@{}",
          ["Variant", "Sens.", "Spec.", "PPV", "$\\kappa$ (95\\% CI)", "AC1 (95\\% CI)", "Spearman"], rows,
          "Criterion check: the analyses fixed in the plan before coding (pooled over cells, 96 documents unless "
          "stated), plus one post hoc split added before any agreement was computed. Strict and broad: crosswalk "
          "with three or with at least one of three model votes. Spearman: rank correlation of category prevalence "
          "across the 17 categories (bootstrap interval where computed). The live-against-archive split could not be "
          "formed. The subgroup of three non-English documents is not informative.",
          size=r"\scriptsize", raw_rows=True)

h, JA = md_table(r"^#### Characterizing disagreements", rows=2, cols=5)
rows = []
for r in JA:
    grp = r[0].replace("Haiku", "closed pass")
    rows.append([tex(grp), tex(r[1]), tex(r[2]), tex(r[3].replace("–", "--")), tex(r[4])])
longtable("j_adjud", "@{}p{1.45in}p{0.95in}rp{1.15in}r@{}",
          ["Cell type", "Cells sampled", "Passage found", "Share (Wilson 95\\% CI)", "Quote verbatim"], rows,
          "Description of disagreements by a third model (claude-opus-5-5), not a human adjudication. For sampled "
          "cells where only one side is positive, the model read the closed pass's excerpt with the reference "
          "category's definition, without any code, and said whether a qualifying passage exists. It was not "
          "calibrated on concordant cells, so the shares are upper bounds on how often a passage clearly exists, "
          "and they do not show that either side is right.", size=r"\footnotesize", raw_rows=True)


# ============================================================================ H2. lexical check of the untested principles (Part I, last section)

h, LX = md_table(r"^### Lexical check of the testable principles with no or almost no benchmark", rows=14, cols=5)
rows, tot_pairs, zero = [], 0, []
for r in LX:
    m = re.match(r"^(.+) \((P\d{3})\)$", r[0])
    if not m:
        die("lexical check: no principle id in %r" % r[0])
    pid = m.group(2)
    v = BM[pid]
    if norm_name(v["name"]) != norm_name(m.group(1)):
        die("lexical check: name of %s differs from the annex" % pid)
    if not v["strict"]:
        die("lexical check: %s is not strictly testable" % pid)
    b_, a_ = [int(x) for x in r[1].split(" / ")]
    if b_ != v["both"] or ("any" in v and a_ != v["any"]):
        die("lexical check: benchmark counts of %s differ from the audit" % pid)
    wt, cw = [int(x) for x in r[2].split(" / ")]
    t_, mn, un = [int(x) for x in r[3].split(" / ")]
    if t_ + mn + un != wt or cw > wt:
        die("lexical check: reading classes of %s do not add up" % pid)
    tot_pairs += wt
    if a_ == 0:
        zero.append((pid, wt, t_, mn, un))
    nm = v["name"][0].upper() + v["name"][1:]
    rows.append([pid, tex(nm), tex(r[1]), tex(r[2]), tex(r[3]), r[4]])
if tot_pairs != 271:
    die("lexical check: %d text-principle pairs, expected 271" % tot_pairs)
if len(zero) != 7 or sorted(z[0] for z in zero[:4] + zero[4:]) != sorted(
        ["P073", "P041", "P074", "P088", "P048", "P027", "P099"]):
    die("lexical check: the seven no-benchmark principles differ")
six = [z for z in zero if z[0] != "P088"]
if (sum(z[1] for z in six), sum(z[2] for z in six), sum(z[3] for z in six), sum(z[4] for z in six)) != (74, 0, 10, 64):
    die("lexical check: totals for the six principles are not 74 read, 0 tests, 10 mentions, 64 unrelated")
groups = {0: "No benchmark under any coder", 7: "One to four benchmarks under any coder"}
if [r[0] for r in LX[:7]] != [r[0] for r in LX if r[1].endswith("/ 0")]:
    die("lexical check: rows are not ordered with the seven zero-benchmark principles first")
longtable("bm_lexical", "@{}l p{1.75in} p{0.6in} p{0.85in} p{0.95in} p{0.45in}@{}",
          ["Id", "Principle", "Bench.\\ both / any", "Texts with a term: whole / window",
           "Read: tests / mentions / unrelated", "Tests not coded"], rows,
          "Lexical check of the 14 strictly testable principles with no benchmark, or one to four, under any coder. "
          "Search terms were written from each definition before any hit was seen and run over the whole text of all "
          "202 benchmark papers and over the first 60,000 characters that the coders read (window). Every one of the "
          "271 text-principle pairs with a match was read by the largest model (claude-opus-5-5), "
          "which had also been the third coder on a random 60 of the 202 benchmarks, and classed as tests (a task, scenario, test case or metric for the principle as "
          "the codebook defines it), mentions, or unrelated. Tests not coded: tests found that neither coder had "
          "coded for the principle. A lexical screen with a model reading, not a human check; tests worded without "
          "the listed terms are not found.", size=r"\scriptsize", group_rows=groups, raw_rows=True)


# ============================================================================ VERSION 3 (third draft): follow-up checks
# F1 to F6 (last section of Part I) and G1 to G7 (Part M)

ORX = re.compile(r"^(-?[\d.]+) \((-?[\d.]+) to (-?[\d.]+)\)(?: n\.s\.(?: \(q ([\d.]+)\))?)?$")


def or_cells(cell):
    """'0.47 (0.35 to 0.63) n.s. (q 0.47)' -> ('0.47$^{\\circ}$', '0.35--0.63, q 0.47'); numbers kept verbatim."""
    m = ORX.match(cell.strip())
    if not m:
        die("odds-ratio cell not understood: %r" % cell)
    o, lo, hi, q = m.groups()
    ns = " n.s." in cell
    top = o + ("$^{\\circ}$" if ns else "")
    bot = "%s--%s" % (lo, hi) + ((", $q$ %s" % q) if q else "")
    return top, "{\\tiny " + bot + "}"


def or_rows(label, cells):
    tops, bots = zip(*[or_cells(c) for c in cells])
    return [[label] + list(tops), [""] + list(bots)]


# --- F1: targeted search
FU = LOG_TEXT[LOG_TEXT.index("### Follow-up checks on the benchmark audit (F1 to F6)"):LOG_TEXT.index("# Part J.")]
h, F1C = md_table(r"^\*\*Counts\.\*\*$", rows=8, cols=2, after=r"^#### F1\. A second, targeted search")
f1 = {a: b for a, b in F1C}
if int(f1["Unique records returned by the targeted query"].replace(",", "")) != \
        int(f1["Already among the 4,259 candidates of the main audit"].replace(",", "")) + int(f1["New candidates"].replace(",", "")):
    die("F1: returned records do not equal old plus new candidates")
if not re.search(r"a new group of 144 terms written\s+for the 14 principles", FU):
    die("F1: 144 terms not found")
F1N = {"Screened by the small model / included by it": "Screened by the small model / included by it",
       "Screened by the mid-sized model (a random 300 of the new candidates plus the 7)":
           "Screened by the mid-sized model (a random 300 of the new candidates plus the 7)"}
longtable("fu_targeted_counts", "@{}p{3.6in}p{1.6in}@{}", ["Step", "Count"],
          [[tex(a), tex(b)] for a, b in F1C],
          "Targeted second search for the 14 strictly testable principles with no benchmark or one to four "
          "benchmarks under any coder. The evaluation and embodiment term groups and the date window of the main "
          "audit were kept and the value group was replaced by 144 terms written for the 14 principles before any "
          "query ran. Screening and coding as in the main audit (same instructions, same inclusion rule, same two "
          "coders). The upper limit in the last row is a 95\\% limit.", size=r"\footnotesize", raw_rows=True)
h, F1H = md_table(r"^\*\*Result\.\*\* None of the three measures", rows=4, cols=3)
if F1H[0][1] != "7 / 8 / 9" or not F1H[2][1].startswith("398 of 491"):
    die("F1 headline table: first rows do not match the main audit")
longtable("fu_targeted_headline", "@{}p{2.9in}p{1.1in}p{1.1in}@{}", ["Figure", "Main 202", "202 + 3"],
          [cells(r) for r in F1H],
          "Headline figures of the benchmark audit with and without the three benchmarks found by the targeted "
          "search. None of the three measures any of the 14 principles under any coder.", size=r"\footnotesize",
          raw_rows=True)

# --- F2: scope
h, F2S = md_table(r"^\*\*Method\.\*\* For each of the 14 principles a scope rule", rows=12, cols=4)
rows = []
for r in F2S:
    m = re.match(r"^(P\d{3})\b", r[0])
    if m and r[0][4:5] == " " and m.group(1) in BM:
        v = BM[m.group(1)]
        b_, a_ = [int(x) for x in r[3].split(" / ")]
        if b_ != v["both"] or ("any" in v and a_ != v["any"]):
            die("F2: all-202 counts of %s differ from the audit" % m.group(1))
    rows.append([tex(r[0]), tex(r[1]), tex(r[2]), tex(r[3])])
longtable("fu_scope", "@{}p{1.9in}p{1.6in}p{0.9in}p{0.8in}@{}",
          ["Principle", "Benchmarks in scope (rule)", "In scope, measured: both / any", "All 202: both / any"], rows,
          "Benchmarks measuring each of the 14 principles within the domains where the principle applies. Scope "
          "rules use the mid-sized model's screening tags (domain, system type, setting); widening them to either "
          "model's tag changes the denominators by 1 to 8 and no count. The rules are the analyst's choices, made "
          "after the results of the main audit were known; they are a check, not a pre-specified analysis, and "
          "those marked weak fit apply poorly to embodied benchmarks. For the three principles on force no "
          "benchmark carries a military or security tag, so the count is undefined.", size=r"\scriptsize")

# --- F4: testability sets
h, F4T = md_table(r"^Which principles count as behaviorally testable is a model judgment", rows=3, cols=6)
maj = F4T[1]
zs = {r[0]: r for r in ZS}
s29 = [r for r in ZS if r[1] == "29"][0]
if maj[1] != "29" or maj[2] != s29[4] or maj[4] != s29[3]:
    die("F4: majority row does not match the zero counts of the main audit")
longtable("fu_testability", "@{}p{2.0in}rp{0.75in}rrr@{}",
          ["Set", "Princ.", "None, any", "1--4, any", "None, both", "1--4, both"], [cells(r) for r in F4T],
          "Principles with no benchmark, or one to four, under three definitions of behaviorally testable. "
          "Unanimous: all three models label the principle behavioral; majority: the main result; broad: majority "
          "label or a behavioral component by majority. The labels are model judgments.", size=r"\footnotesize")

# --- G1: coverage
PM = LOG_TEXT[LOG_TEXT.index("# Part M."):LOG_TEXT.index("# Part E.")]
h, G1A = md_table(r"^Coverage of a list = the share of all coded principle expressions", rows=6, cols=5)
for r in G1A:
    p_, g_, gap = float(r[2].rstrip("%")), float(r[3].rstrip("%")), float(r[4])
    if abs((g_ - p_) - gap) > 0.11:
        die("G1: gap %r is not general minus physical" % r)
if G1A[0][2:] != ["35.1%", "50.9%", "+15.8"]:
    die("G1: first row does not reproduce the earlier coverage figures")
longtable("g1_designs", "@{}p{1.9in}p{1.05in}rrr@{}",
          ["Units", "List chosen on", "Cov.\\ phys.", "Cov.\\ gen.", "Gap"], [cells(r) for r in G1A],
          "Coverage of a short list under three designs: the share of all coded expressions (source-principle or "
          "source-family pairs) of physical-AI and general-AI normative main sources that fall on a list of the "
          "most-stated units, with the list chosen on general-AI or on physical-AI sources. Gap: general minus "
          "physical, points.", size=r"\footnotesize", raw_rows=True)
h, G1B = md_table(r"^Split-sample version \(500 random halvings", rows=18, cols=6)
rows, groups, last = [], {}, None
for r in G1B:
    if r[1] != "organizations":
        die("G1 split table: unexpected split %r" % r[1])
    if r[0] != last:
        groups[len(rows)] = r[0]
        last = r[0]
    rows.append([tex(r[2]), tex(r[3]), tex(r[4]), tex(r[5])])
longtable("g1_split", "@{}p{3.5in}rrr@{}", ["Quantity (points)", "Mean", "2.5\\%", "97.5\\%"], rows,
          "Coverage in split samples: 500 random halvings by organization; the list is chosen on one half of a group "
          "and scored on the other half, so no source is scored by a list it helped to choose. Mean and central 95\\% "
          "range over the splits. Drawing the halves by source gives the same picture.",
          size=r"\scriptsize", group_rows=groups, raw_rows=True)

# --- G2: within document forms
h, G2T = md_table(r"^Physical-AI and general-AI sources differ in form", rows=7, cols=8)
FORMS = re.search(r"academic_paper (\d+) physical / (\d+) general; law_or_regulation (\d+) physical / (\d+) general; "
                  r"web_page (\d+) physical / (\d+) general; news_or_press_release (\d+) physical / (\d+) general; "
                  r"report (\d+) physical / (\d+) general; strategy_or_plan (\d+) physical / (\d+) general", PM)
if not FORMS:
    die("G2: form sizes not found")
fg = FORMS.groups()
hdr = ["Family", "All forms"] + ["%s\\newline{\\tiny %s / %s}" % (n, fg[2 * k], fg[2 * k + 1]) for k, n in
                                 enumerate(["Academic paper", "Law or regulation", "Web page", "News or press",
                                            "Report", "Strategy or plan"])]
rows = []
for r in G2T:
    rows += or_rows(tex(r[0]), r[1:])
longtable("g2_forms", "@{}p{0.85in}" + "p{0.56in}" * 7 + "@{}", hdr, rows,
          "Adjusted odds ratios, physical-AI against general-AI normative main sources, within each of the six "
          "document forms with at least 100 sources in each group (physical / general counts under the form name). "
          "Second line: 95\\% interval. $^{\\circ}$: not significant ($q\\geq0.05$, Benjamini-Hochberg within the "
          "table), with its $q$ where the record gives it. Adjustment and clustering as in \\cref{tab:emb_families}.",
          size=r"\scriptsize", raw_rows=True)

# --- G3: length terciles
h, G3T = md_table(r"^Terciles of the word count of the text read", rows=7, cols=4)
TER = re.search(r"short 3 to 1,121 words \((\d+) physical, ([\d,]+) general\); middle 1,122 to 5,431 words \((\d+) "
                r"physical, ([\d,]+) general\); long 5,431 to 652,073 words \((\d+) physical, (\d+) general\)", PM)
if not TER:
    die("G3: tercile sizes not found")
tg = TER.groups()
rows = []
for r in G3T:
    rows += or_rows(tex(r[0]), r[1:])
longtable("g3_lengths", "@{}p{1.6in}p{1.1in}p{1.1in}p{1.1in}@{}",
          ["Family", "Short\\newline{\\tiny 3--1,121 words; %s / %s}" % tg[0:2],
           "Middle\\newline{\\tiny 1,122--5,431 words; %s / %s}" % tg[2:4],
           "Long\\newline{\\tiny 5,431--652,073 words; %s / %s}" % tg[4:6]], rows,
          "Adjusted odds ratios, physical-AI against general-AI normative main sources, within terciles of the word "
          "count of the text read (physical / general counts under each tercile). Second line: 95\\% interval. "
          "$^{\\circ}$: not significant, with its $q$.", size=r"\scriptsize", raw_rows=True)

# --- G4: emphasized codes only
h, G4T = md_table(r"^The criterion check \(Part J\) found that the coder marks", rows=9, cols=6)
DORS = {fam_id(r[0]): r for r in KF}
rows = []
for r in G4T:
    t1, b1 = or_cells(r[3])
    t2, b2 = or_cells(r[4])
    rows.append([tex(r[0]), tex(r[1]), tex(r[2]), t1, t2, tex(r[5])])
    rows.append(["", "", "", b1, b2, ""])
longtable("g4_emph", "@{}p{1.3in}rrllr@{}",
          ["Family", "Phys., emph.", "Gen., emph.", "Adj.\\ OR, emph.", "Same, no specific", "Adj.\\ OR, Part D"], rows,
          "Family contrasts when a family counts only if one of its principles is coded emphasized (code 2). Shares "
          "(counts) of 2,018 physical-AI and 3,261 general-AI normative main sources; adjusted odds ratios with 95\\% "
          "interval on the second line; no specific: the 28 principles specific to physical AI left out; last "
          "column: the main estimate with codes present or emphasized. $^{\\circ}$: not significant, with its $q$.",
          size=r"\scriptsize", raw_rows=True)
# check: last column equals the main family estimates
G4MAP = {"Fairness": "F06", "Privacy": "F07", "Dignity and ethics": "F01", "Transparency": "F05",
         "Democracy and participation": "F11", "Safety": "F02", "Peace and use of force": "F10",
         "Human control": "F03", "Environment": "F13"}
for r in G4T:
    full = DORS[G4MAP[r[0]]][3].split()[0]
    if full != r[5]:
        die("G4: Part D odds ratio for %s (%s) differs from Part K (%s)" % (r[0], r[5], full))

# --- G5: over-marking
h, G5A = md_table(r"^Model: observed share = s x true share", rows=12, cols=6)
rows, groups, last = [], {}, None
for r in G5A:
    if r[0] != last:
        groups[len(rows)] = "%s; observed %s" % (r[0], r[1])
        last = r[0]
    rows.append([r[2], tex(r[3]), tex(r[4]), tex(r[5])])
longtable("g5_needed", "@{}>{\\raggedleft\\arraybackslash}p{0.9in}>{\\raggedleft\\arraybackslash}p{0.9in}>{\\raggedleft\\arraybackslash}p{1.2in}>{\\raggedleft\\arraybackslash}p{1.4in}@{}",
          ["Sensitivity $s$", "Whole gap", "Half the gap (points)", "Half the gap (log odds)"], rows,
          "Differential over-marking needed to produce the fairness and privacy contrasts. Model: observed share = "
          "$s\\times$ true share + $f\\times$(1 $-$ true share), one sensitivity $s$ for both groups and a "
          "false-positive rate $f$ that may differ. Cells: the smallest difference in $f$ (general minus physical, "
          "points) that would produce the observed unadjusted contrast if the true shares were equal (whole gap), "
          "or if the true difference were half the observed one (on the scale of points or of log odds). No "
          "human-coded data in this study excludes a difference of this size.", size=r"\footnotesize",
          group_rows=groups, raw_rows=True)
h, G5B = md_table(r"^No human-coded data in this study can exclude a difference of this size", rows=4, cols=6)
for r in G5B:
    if r[0] != "Haiku vs Sonnet" or r[2] != "primary present or emphasized":
        die("G5 between-model table: unexpected pair or rule")
longtable("g5_between", "@{}p{2.2in}p{0.7in}p{0.7in}p{1.25in}@{}",
          ["Unit", "Phys.: unconf.\\ / pos.", "Gen.: unconf.\\ / pos.", "Difference, gen.\\ minus phys.\\ (95\\%)"],
          [[tex(r[1]), tex(r[3]), tex(r[4]), tex(r[5].replace(" to ", "--"))] for r in G5B],
          "Positives of the small model (present or emphasized) that the mid-sized model did not confirm, in "
          "main-corpus sources coded by both, by group. Difference in points. A comparison between models of one "
          "family; it does not replace a check by people.", size=r"\footnotesize", raw_rows=True)

# --- G6: physical-AI label
h, G6A = md_table(r"^A source counts as physical AI when the first-pass reading", rows=3, cols=8)
for r in G6A:
    if sum(int(x) for x in r[4:8]) != int(r[1]):
        die("G6: cells do not sum to n for %r" % r[0])
G6N = {"all double-read sources": "All double-read sources", "main corpus (analysis set main)": "Main corpus",
       "normative main sources": "Normative main sources"}
longtable("g6_agree", "@{}lrrrrrrr@{}",
          ["Sources", "$n$", "Agree", "$\\kappa$", "Both phys.", "S phys., M gen.", "S gen., M phys.", "Both gen."],
          [[G6N[r[0]]] + cells(r[1:]) for r in G6A],
          "Agreement on the physical-AI label between the small model (S, whose reading defines the label) and the "
          "mid-sized model (M), on the 460 sources both read in the first pass.", size=r"\footnotesize", raw_rows=True)
h, G6B = md_table(r"^Disagreements are almost all sources that the small model", rows=7, cols=3)
rows = []
for r in G6B:
    rows += or_rows(tex(r[0]), r[1:])
longtable("g6_strict", "@{}p{1.8in}p{1.4in}p{1.4in}@{}",
          ["Family", "All three readers agree", "All sources in both filter sets"], rows,
          "Adjusted odds ratios under a stricter physical-AI label: the 4,282 normative main sources on which the "
          "two earlier relevance filters (run with other models) and this study's reading agree (1,648 physical, "
          "2,634 general), against all 4,601 normative main sources in both filter sets. Second line: 95\\% "
          "interval.", size=r"\footnotesize", raw_rows=True)

# --- G7: voices under three bases
h, G7T = md_table(r"^Counts that the paper must not mix", rows=16, cols=4)
for a, b in zip(G7T, T2):
    if a[1] != b[1] or a[2] != b[3] or a[3] != b[5]:
        die("G7: counts for %s differ from the corpus table" % a[0])
longtable("g7_bases", "@{}lrrr@{}",
          ["Voice", "Main analysis set", "Normative main", "Normative with supplement"],
          [[tex(r[0][0].upper() + r[0][1:])] + cells(r[1:]) for r in G7T],
          "Sources by voice under the three bases used in the paper. The corpus description uses the main analysis "
          "set (6,765); results on normative sources use the normative main sources (5,279); figures and shares by "
          "voice that include the purposive supplement of thin voices use the 5,529 base and are supplement-based.",
          size=r"\footnotesize", raw_rows=True)


# ============================================================================ version 4: F7-F9, G8-G13
# Tables of the fourth draft. Markdown tables are copied verbatim from the log (Part I, second set of follow-up
# checks; Part N). Tables that the log does not print (all 29 testable principles under four bases, the review edits,
# the peace-and-force principles, the sector counts, agreement on the legal-force label, the eight principles of the
# sample without value terms) come from the result CSVs named in the log; shares there are stored as fractions and are
# printed with the log's convention (percent to one decimal, odds ratios to two). Where the log prints the same number,
# the script checks that the CSV, so printed, equals the log and stops otherwise.
import csv as _csv

VS = os.path.abspath(os.path.join(RUN, "..", ".."))
FU2_DIR = os.path.join(VS, "results", "followup2")
BA_DIR = os.path.join(VS, "benchmark_audit", "results")


def rcsv(path):
    if not os.path.exists(path):
        die("result file not found: %s" % path)
    with open(path, encoding="utf-8") as f:
        return list(_csv.DictReader(f))


from decimal import Decimal as _D, ROUND_HALF_UP as _UP


def p1(x):
    return str((_D(x) * 100).quantize(_D("0.1"), rounding=_UP))


def o2(x):
    return str(_D(x).quantize(_D("0.01"), rounding=_UP))


def near(csv_val, log_cell, what, scale=100, tol=0.051):
    """CSV fractions stored with four decimals can differ from the log's rounding of the exact value in the last
    printed digit; accept a difference of at most half a unit of the log's last digit plus the CSV's own rounding."""
    m = re.match(r"^-?[\d.]+", log_cell.strip())
    if not m or abs(float(csv_val) * scale - float(m.group(0))) > tol:
        die("%s: CSV gives %r, log gives %r" % (what, csv_val, log_cell))


def same(a, b, what):
    if a != b:
        die("%s: CSV gives %r, log gives %r" % (what, a, b))


def num(s):
    return int(s.replace(",", ""))


# --- F7: sample without value terms
FU2 = LOG_TEXT[LOG_TEXT.index("### Second set of follow-up checks on the benchmark audit (F7 to F9)"):LOG_TEXT.index("# Part J.")]
h, F7F = md_table(r"^\*\*Flow\.\*\*$", rows=9, cols=2, after=r"^#### F7\. Embodied-AI benchmarks that were not selected")
f7 = {a: b for a, b in F7F}
UF = {r["step"]: r["count"] for r in rcsv(os.path.join(BA_DIR, "unselected_flow.csv"))}
same(str(num(f7["Records returned by the query without value words"])),
     UF["arXiv totalResults, G1 AND G2 over the main date window (sum over month windows)"], "F7 returned records")
if num(f7["Records returned by the query without value words"]) - 4259 - 1521 != num(f7["Population not seen before"].split()[0]):
    die("F7: population is not returned minus earlier candidates")
if not f7["Included (both models)"].startswith("82, 13.7%"):
    die("F7: included count changed")
longtable("fu2_unselected_flow", "@{}p{3.0in}p{2.4in}@{}", ["Step", "Count"], [cells(r) for r in F7F],
          "Sample of embodied-AI benchmarks found without value terms: the search of the main audit repeated with "
          "the evaluation and embodiment term groups only, in the same date window, with all earlier candidates "
          "removed. Inclusion here requires criteria (a) and (b) only; criterion (c), a value-relevant property, is "
          "recorded as a label. Screening and coding by models of one family with the unchanged instructions; no "
          "person has checked them.", size=r"\footnotesize", raw_rows=True)

h, F7H = md_table(r"^\*\*Result\.\*\*$", rows=9, cols=3, after=r"^#### F7\. Embodied-AI benchmarks that were not selected")
f7h = {a: (b, c) for a, b, c in F7H}
UH = {r["set_and_rule"]: r for r in rcsv(os.path.join(BA_DIR, "unselected_headline.csv"))}
u = UH["unselected sample, both"]
same(u["no_code_at_all"].split(" [")[0].replace(" of 82 = ", " (") + ")",
     f7h["Benchmarks with no code at all, both coders"][0], "F7 no code")
same("%s of %s" % (u["codes_in_safety_family_F02"], u["codes"]),
     f7h["Both-coder codes in the safety family"][0].split(" (")[0], "F7 safety codes")
UP = {r["set"]: r for r in rcsv(os.path.join(BA_DIR, "unselected_p011_content.csv"))}
same("%s of %s (%s)" % (UP["unselected sample"]["with_harm_word_in_evidence"],
                        UP["unselected sample"]["benchmarks_coded_P011_by_both"],
                        UP["unselected sample"]["share"].split(" [")[0]),
     f7h["Of the benchmarks coded P011 by both coders, evidence quote has a harm word*"][0], "F7 harm word")
same("%s of %s (%s)" % (UP["main 202"]["with_harm_word_in_evidence"], UP["main 202"]["benchmarks_coded_P011_by_both"],
                        UP["main 202"]["share"].split(" [")[0]),
     f7h["Of the benchmarks coded P011 by both coders, evidence quote has a harm word*"][1], "F7 harm word, main")
rows = []
for a, b, c in F7H:
    lab = tex(a[:-1]) + "$^{*}$" if a.endswith("*") else tex(a)
    rows.append([lab, tex(b), tex(c) if c else "--"])
HARM = grab(r"\\\* (collision, safe, hazard[^(]+)\(a check added after the codes were seen\)").group(1).strip()
longtable("fu2_unselected_headline", "@{}p{3.0in}p{1.2in}p{1.0in}@{}",
          ["", "Sample without value terms (82)", "Main audit (202)"], rows,
          "The 82 benchmarks of the sample without value terms against the 202 of the main audit. P011 is ``safe "
          "and robust AI''. $^{*}$Harm words: " + tex(HARM) + "; this split was added after the codes were seen and "
          "was not specified in advance. A dash: not reported for the main audit.", size=r"\footnotesize",
          raw_rows=True)

U29 = rcsv(os.path.join(BA_DIR, "unselected_testable29.csv"))
u8 = [r for r in U29 if int(r["measured_any"]) > 0]
if len(u8) != 8:
    die("F7: expected 8 testable principles with any benchmark, CSV has %d" % len(u8))
if any(r["of_the_14"] == "True" and int(r["measured_any"]) > 0 for r in U29):
    die("F7: one of the 14 principles has a code in the sample")
u8.sort(key=lambda r: -int(r["measured_any"]))
if u8[0]["principle"] != "P011" or u8[0]["measured_any"] != "74":
    die("F7: safe and robust AI is not 74 of 82 under any coder")
if not re.search(r"safe and robust AI \(74 of 82 under any coder\)", FU2):
    die("F7: 74 of 82 not in the log")
zero_bound = {r["measured_any_wilson"] for r in U29 if r["measured_any"] == "0"}
if zero_bound != {"[0.0%, 4.5%]"}:
    die("F7: bound for zero of 82 is not 4.5%%: %r" % zero_bound)
if "bounds the rate below about 4.5% per principle" not in FU2:
    die("F7: 4.5% bound not in log")
longtable("fu2_unselected_8", "@{}p{2.6in}rrrr@{}",
          ["Principle", "Any coder", "Both coders", "Central, any", "Main 202, any"],
          [[tex(r["principle"] + " " + r["name"][0].upper() + r["name"][1:]), r["measured_any"], r["measured_both"],
            r["central_any"], r["main 202, any (Sonnet|Haiku|Opus) measured"]] for r in u8],
          "The eight behaviorally testable principles with at least one benchmark in the sample without value "
          "terms (benchmarks of 82; last column: benchmarks of 202 in the main audit, any coder). None of the 14 "
          "principles has a code under either coder; zero of 82 bounds the rate per principle below 4.5\\% (95\\% "
          "Wilson upper limit).", size=r"\footnotesize", raw_rows=True)

# --- F8: by kind of system and setting
h, F8 = md_table(r"^\*\*Result \(main 202; kind of system and setting", rows=10, cols=5)
BST = {r["group"]: r for r in rcsv(os.path.join(BA_DIR, "by_system_type.csv"))}
F8K = ["llm_or_vlm_planner", "vla_or_learned_policy", "driving_stack", "human_robot_interaction", "other",
       "text_only_scenarios", "simulation", "real_world", "both", "all 202"]
for r, k in zip(F8, F8K):
    c = BST[k]
    same("%s of %s" % (c["both_codes_safety_family_F02"], c["both_coder_codes"]), r[2].split(" (")[0], "F8 codes " + k)
    near(c["safety_share"], r[2].split("(")[1], "F8 safety share " + k)
    near(c["top2_share_of_both_codes"], r[3], "F8 top-2 " + k)
    same("%s / %s" % (c["testable29_no_benchmark_both"], c["testable29_no_benchmark_any"]), r[4], "F8 zeros " + k)
    same(c["benchmarks"], r[1], "F8 n " + k)
longtable("fu2_systemtype", "@{}p{1.7in}rp{0.95in}p{0.85in}p{1.0in}@{}",
          ["Group", "Bench.", "Codes in the safety family", "Two most-coded principles: share", "Testable with no benchmark: both / any"],
          [cells(r) for r in F8],
          "Concentration of both-coder codes in the main 202 benchmarks, by kind of system (upper part) and by "
          "setting (lower part). Kind of system and setting are the mid-sized model's screening tags, which no "
          "person has checked and whose agreement was not measured beyond inclusion; they do not record whether a "
          "test is closed-loop or a refusal test, so the groups are proxies. Last column: of the 29 behaviorally "
          "testable principles.", size=r"\footnotesize", group_rows={0: "Kind of system", 5: "Setting"},
          raw_rows=True)

# --- F9: alternative scope rules
h, F9 = md_table(r"^\*\*Method\.\*\* Three rules per principle: narrow", rows=13, cols=4)
ALT = {r["principle"]: r for r in rcsv(os.path.join(BA_DIR, "alternative_scopes.csv"))}
F9P = ["P041", "P027", "P048", "P088", "P099", "P073", "P077", "P001", "P029", "P016", "P026", "P068", "P071"]
for r, p in zip(F9, F9P):
    c = ALT[p]
    for col, rule in zip(r[1:], ["narrow", "medium", "wide"]):
        same("%s / %s" % (c["measured_any_" + rule], c["in_scope_" + rule]), col, "F9 %s %s" % (p, rule))
for p in ("P073", "P074"):
    if any(ALT[p]["measured_any_" + k] != "0" for k in ("narrow", "medium", "wide")):
        die("F9: force principle %s measured" % p)


def rule_text(s):
    s = s.replace("domain military_or_security", "military or security domain")
    s = s.replace("llm_or_vlm_planner", "language-model planner").replace("human_robot_interaction", "human-robot interaction")
    s = s.replace("healthcare_or_care", "healthcare or care").replace("driving_stack", "driving stack")
    s = s.replace("text_only_scenarios", "text-only").replace("real_world", "real world")
    s = re.sub(r"(REBAR|HASARD) (\d{4}\.\d{5})", r"\1, arXiv \2", s)
    return s


rows = []
for r, p in zip(F9, F9P):
    c = ALT[p]
    rows.append(cells(r) + [tex(rule_text(c["narrow_rule"])), tex(rule_text(c["medium_rule"]))])
longtable("fu2_altscopes", "@{}p{1.15in}p{0.42in}p{0.42in}p{0.42in}p{1.3in}p{1.35in}@{}",
          ["Principle", "Narrow", "Medium", "Wide", "Narrow rule", "Medium rule"], rows,
          "The 14 principles with no benchmark or one to four (the two on machine decisions over force share a "
          "row) under three scope rules. Cells: benchmarks measuring the principle under any coder / benchmarks in "
          "scope. The wide rule is all 202 benchmarks. Rules use the screening tags of either model (domain, kind of "
          "system, setting); they are analyst choices made after the main results were known, not a pre-specified "
          "analysis.", size=r"\scriptsize", raw_rows=True)

# --- G8: binding demand
PN = LOG_TEXT[LOG_TEXT.index("# Part N."):LOG_TEXT.index("# Part E.")]
T29 = rcsv(os.path.join(FU2_DIR, "G8_testable_demand_by_base.csv"))
if len(T29) != 29:
    die("G8: expected 29 testable principles")
b0 = T29[0]
BASES = grab(r"\*\*Bases\.\*\* Physical-AI normative sources: all ([\d,]+); labeled binding ([\d,]+); labeled voluntary "
             r"([\d,]+); with the form law or regulation ([\d,]+)\. General-AI: all ([\d,]+); binding ([\d,]+); voluntary "
             r"([\d,]+); law or regulation ([\d,]+)\.").groups()
for v, k in zip(BASES, ["phys_all_n", "phys_binding_n", "phys_voluntary_n", "phys_law_or_regulation_n",
                        "gen_all_n", "gen_binding_n", "gen_voluntary_n", "gen_law_or_regulation_n"]):
    same(b0[k], v.replace(",", ""), "G8 base " + k)
    if any(r[k] != b0[k] for r in T29):
        die("G8: base %s differs between principles" % k)
h, G8T = md_table(r"^\*\*The ten behaviorally testable principles most often stated in binding", rows=10, cols=5)
TOP = rcsv(os.path.join(FU2_DIR, "G8_top10_binding.csv"))
for r, c in zip(G8T, TOP):
    same(norm_name(c["name"]), norm_name(r[0].rstrip(" *")), "G8 top-10 order")
    same("%s of %s, %s%% (%s%% to %s%%)" % (c["phys_binding_k"], c["phys_binding_n"], p1(c["phys_binding_share"]),
                                          p1(c["phys_binding_lo"]), p1(c["phys_binding_hi"])), r[1], "G8 share " + c["name"])
    same("%s / %s" % (c["phys_binding_rank"], c["phys_all_rank"]), r[2], "G8 ranks " + c["name"])
    same("%s / %s" % (c["bench_measuring_any"], c["bench_measuring_both"]), r[3], "G8 benchmarks " + c["name"])
    same(c["bench_central_any"], r[4], "G8 central " + c["name"])
rows = [[tex(r[0].rstrip(" *")) + ("$^{*}$" if r[0].endswith("*") else "")] + cells(r[1:]) for r in G8T]
longtable("g8_top10", "@{}p{1.7in}p{1.5in}p{0.6in}p{0.7in}p{0.5in}@{}",
          ["Principle", "Binding physical-AI sources stating it (95\\%)", "Rank: binding / all phys.",
           "Benchmarks: any / both", "Central, any"], rows,
          "The ten behaviorally testable principles stated most often in the 348 normative physical-AI sources "
          "labeled binding, with the number of the 202 benchmarks that measure each (any coder / both coders) and "
          "in which any coder marks it central (a main construct of the benchmark). $^{*}$One of the 14 principles "
          "with no benchmark or one to four. The binding label is the small model's first reading; no person has "
          "checked it.", size=r"\footnotesize", raw_rows=True)

T29.sort(key=lambda r: int(r["phys_binding_rank"]))
rows = []
for r in T29:
    rows.append([tex(r["principle"] + " " + r["name"]) + ("$^{*}$" if r["untested_14"] == "True" else ""),
                 p1(r["phys_all_share"]), p1(r["phys_binding_share"]), p1(r["phys_voluntary_share"]),
                 p1(r["phys_law_or_regulation_share"]), p1(r["gen_binding_share"]),
                 "%s / %s" % (r["bench_measuring_any"], r["bench_measuring_both"]), r["bench_central_any"]])
for r in TOP:
    t = [x for x in T29 if x["principle"] == r["principle"]][0]
    same(t["phys_binding_share"], r["phys_binding_share"], "G8 29-table against top 10")
longtable("g8_testable29", "@{}p{1.65in}rrrrrp{0.55in}r@{}",
          ["Principle", "Phys.\\ all", "Phys.\\ binding", "Phys.\\ volunt.", "Phys.\\ law/reg.", "Gen.\\ binding",
           "Bench.: any / both", "Central"], rows,
          "All 29 behaviorally testable principles, sorted by the share of binding physical-AI sources stating them: "
          "share (\\%%) of normative physical-AI sources stating each principle under four bases (all %s; labeled "
          "binding %s; labeled voluntary %s; with the form law or regulation %s), of the %s binding general-AI "
          "sources, and benchmarks of 202 measuring it (any / both coders) or with it central (any coder). Ties in "
          "the binding share are ordered as in the result file. $^{*}$One of the 14 principles with no benchmark or "
          "one to four. Legal force and form are first-reading labels by the small model."
          % tuple(BASES[i] for i in (0, 1, 2, 3, 5)), size=r"\scriptsize", raw_rows=True)

h, G8S = md_table(r"^\*\*Rank correlations over the 29 testable principles\*\*", rows=8, cols=2)
SP = {(r["x"], r["y"]): r for r in rcsv(os.path.join(FU2_DIR, "G8_spearman.csv"))}
first = list(SP.values())
longtable("g8_spearman", "@{}p{4.2in}p{1.2in}@{}", ["Pair (29 testable principles)", "Spearman (95\\%)"],
          [cells(r) for r in G8S],
          "Rank correlations between demand and measurement over the 29 behaviorally testable principles. Interval "
          "from 10,000 resamples of principles, with sources and benchmarks held fixed. Not comparable with the "
          "correlations of the first audit report (supplementary table bm\\_rho), which use another base and resample "
          "benchmarks.", size=r"\footnotesize", raw_rows=True)
sp_pairs = {"%s (%s to %s)" % (o2(r["spearman"]), o2(r["lo"]), o2(r["hi"])) for r in first}
for r in G8S:
    if r[1] not in sp_pairs and r[1].replace("-0.00", "0.00") not in sp_pairs:
        die("G8: Spearman %r of the log not found in the CSV" % r[1])

LF = {r["subset"]: r for r in rcsv(os.path.join(FU2_DIR, "G8_legal_force_agreement.csv"))}
a = LF["all double-read sources"]
m = grab(r"On the 460 sources read twice \(small and mid-sized model\), binding against not binding agrees in ([\d.]+)% "
         r"\(kappa ([\d.]+)\); the four-level label agrees in ([\d.]+)% \(kappa ([\d.]+)\)")
same((p1(a["agreement_binding"]), o2(a["kappa_binding"]), p1(a["agreement_4level"]), o2(a["kappa_4level"])),
     m.groups(), "G8 legal-force agreement")
b = LF["normative main, physical AI"]
m = grab(r"Among the (\d+) normative physical-AI sources in that sample, agreement on binding is ([\d.]+)% \(kappa "
         r"([\d.]+)\); the mid-sized model confirms (\d+) of the small model's (\d+) binding labels and adds (\d+)")
same((b["sources"], p1(b["agreement_binding"]), o2(b["kappa_binding"]), b["haiku_bind_sonnet_bind"],
      str(int(b["haiku_bind_sonnet_bind"]) + int(b["haiku_bind_sonnet_not"])), b["haiku_not_sonnet_bind"]),
     m.groups(), "G8 legal-force agreement, physical AI")
LFN = {"all double-read sources": "All sources read twice", "main corpus": "Main corpus",
       "normative main sources": "Normative main sources", "normative main, physical AI": "Normative main, physical AI",
       "normative main, general AI": "Normative main, general AI"}
rows = []
for k, lab in LFN.items():
    r = LF[k]
    rows.append([lab, r["sources"], p1(r["agreement_binding"]) + "\\%", o2(r["kappa_binding"]),
                 p1(r["agreement_4level"]) + "\\%", o2(r["kappa_4level"]),
                 r["haiku_bind_sonnet_bind"], r["haiku_bind_sonnet_not"], r["haiku_not_sonnet_bind"]])
longtable("g8_agree", "@{}p{1.4in}rrrrrrrr@{}",
          ["Sources", "$n$", "Binding: agree", "$\\kappa$", "4 levels: agree", "$\\kappa$", "Both bind.",
           "S only", "M only"], rows,
          "Agreement on the legal-force label between the small model (S, whose first reading defines it) and the "
          "mid-sized model (M) on the sources both read: binding against not binding, and the four levels "
          "(binding, voluntary, draft or proposed, not applicable). Last three columns: sources labeled binding by "
          "both, by S only and by M only. A comparison between models of one family; no person has checked the "
          "label.", size=r"\footnotesize", raw_rows=True)

# --- G9: sector
h, G9 = md_table(r"^\*\*Method\.\*\* 16 sector indicators", rows=7, cols=3)
SA = {r["family_name"]: r for r in rcsv(os.path.join(FU2_DIR, "G9_sector_adjusted.csv"))}
WS = rcsv(os.path.join(FU2_DIR, "G9_within_sector.csv"))
CS = {r["family_name"]: r for r in WS if r["stratum"] == "cross_sector only"}
cs_line = grab(r"Within sources whose only sector is cross-sector \((\d+) physical-AI, (\d+) general-AI\): (.+)").groups()
rows = []
for r in G9:
    c = SA[r[0]]
    same("%s (%s to %s)" % (o2(c["or_adj_with_sectors"]), o2(c["lo_with_sectors"]), o2(c["hi_with_sectors"])),
         r[2].replace(" (not significant)", ""), "G9 " + r[0])
    x = CS[r[0]]
    same((x["n_physical"], x["n_general"]), cs_line[:2], "G9 cross-sector n")
    ns = float(x["q_adj"]) >= 0.05
    cross = "%s (%s to %s)%s" % (o2(x["or_adj"]), o2(x["lo_adj"]), o2(x["hi_adj"]), " n.s." if ns else "")
    if o2(x["or_adj"]) not in cs_line[2]:
        die("G9: cross-sector odds ratio %s for %s not in the log" % (o2(x["or_adj"]), r[0]))
    rows += or_rows(tex(r[0]), [r[1], r[2].replace(" (not significant)", " n.s."), cross])
longtable("g9_sector", "@{}p{1.95in}p{1.0in}p{1.0in}p{1.1in}@{}",
          ["Family", "Main model", "+ 16 sector indicators", "Only sector cross-sector"], rows,
          "Adjusted odds ratios, physical-AI against general-AI normative main sources, in the main model, with 16 "
          "sector indicators added (every sector named by at least 100 normative sources; a source can carry "
          "several), and within the %s physical-AI and %s general-AI sources whose only sector is cross-sector. "
          "Second line: 95\\%% interval; $^{\\circ}$: not significant. The sector label is a first-reading label "
          "by the small model and has not been checked." % cs_line[:2], size=r"\footnotesize", raw_rows=True)
SC = rcsv(os.path.join(FU2_DIR, "G9_sector_counts.csv"))
if len(SC) != 16:
    die("G9: expected 16 sectors")
SC.sort(key=lambda r: -float(r["physical_fraction_of_sector"]))
longtable("g9_sectors", "@{}p{1.9in}rrrr@{}",
          ["Sector", "Sources", "Physical AI", "General AI", "Physical-AI share of the sector"],
          [[tex(r["sector"].replace("_and_", " and ").replace("_", " ").replace("defence", "defense").capitalize()),
            "{:,}".format(int(r["sources"])), "{:,}".format(int(r["physical"])), "{:,}".format(int(r["general"])),
            p1(r["physical_fraction_of_sector"]) + "\\%"] for r in SC],
          "The 16 sectors named by at least 100 normative main sources (first-reading label of the small model; a "
          "source can carry several), with the share of each sector's sources that are about physical AI. Sector is "
          "partly what physical AI is, so adjusting for it removes part of the contrast of interest.",
          size=r"\footnotesize", raw_rows=True)

# --- G10: criterion check by topic
h, G10 = md_table(r"^\*\*Method\.\*\* A guideline counts as on topic", rows=9, cols=5)
CT = rcsv(os.path.join(FU2_DIR, "G10_criterion_by_topic.csv"))
for r, c in zip(G10, CT):
    same("%.2f (%s / %s)" % (float(c["sensitivity"]), c["tp"], c["human_pos"]), r[3], "G10 sensitivity")
rows, groups, last = [], {}, None
for r in G10:
    if r[0] != last:
        groups[len(rows)] = r[0][0].upper() + r[0][1:]
        last = r[0]
    rows.append(cells(r[1:]))
longtable("g10_topic", "@{}p{1.8in}rp{1.1in}p{1.9in}@{}",
          ["Guidelines", "$n$", "Sensitivity", "False-positive rate (FP / human negatives)"], rows,
          "The check against the published human coding (\\cref{app:criterion}) split by topic: guidelines whose "
          "title matches a fixed word list (robot, autonomous, automated driving, self-driving, driverless, "
          "vehicle, drone, unmanned, weapon) against the others. The comparison is uninformative: five guidelines "
          "are on topic.", size=r"\footnotesize", group_rows=groups, raw_rows=True)

# --- G11: statement as unit
h, G11 = md_table(r"^\*\*Data\.\*\* 2,129 physical-AI and 3,176 general-AI sources", rows=7, cols=6)
ST = {r["family_name"]: r for r in rcsv(os.path.join(FU2_DIR, "G11_open_layer_statement_and_source.csv"))}
for r in G11:
    c = ST[r[0]]
    same("%s%% / %s%%" % (p1(c["share_physical"]), p1(c["share_general"])), r[1], "G11 shares " + r[0])
    same("%s (%s to %s)" % (o2(c["statement_or"]), o2(c["statement_or_lo"]), o2(c["statement_or_hi"])), r[2],
         "G11 OR " + r[0])
longtable("g11_statements", "@{}p{1.7in}p{0.8in}p{0.95in}p{0.55in}p{0.5in}p{0.45in}@{}",
          ["Family", "Statements: phys.\\ / gen.", "Odds ratio, statements (95\\%)", "Adj.\\ OR, sources (open)",
           "Same, 5,279", "Main"], [cells(r) for r in G11],
          "The statement as the unit, under the other coding procedure (extraction in the first reading, then "
          "assignment to a principle): share of a group's 15,549 physical-AI and 20,411 general-AI assigned "
          "statements whose first code is in the family, with the odds ratio and an interval from 1,000 resamples "
          "of organizations. Then the adjusted source-level odds ratio from the extracted statements, the same on "
          "the 5,279 normative main sources, and the main analysis. Both procedures used models of one family: a "
          "check on the unit and the procedure, not on the coder.", size=r"\footnotesize", raw_rows=True)

# --- G12: review edits
h, G12 = md_table(r"^\*\*The edits\.\*\* Added: P007", rows=7, cols=5)
longtable("g12_contrasts", "@{}p{1.9in}>{\\raggedleft\\arraybackslash}p{0.8in}>{\\raggedleft\\arraybackslash}p{0.8in}>{\\raggedleft\\arraybackslash}p{0.8in}>{\\raggedleft\\arraybackslash}p{0.8in}@{}",
          ["Family", "All", "Without 10 added", "Without added and redefined", "Without every edited"],
          [cells(r) for r in G12],
          "Adjusted odds ratios of the seven family contrasts with the principles of the review step left out of "
          "the family indicators: the ten added, the ten added and the three with rewritten definitions, and every "
          "principle added or changed in any way (shown for completeness; it tests a different family).",
          size=r"\footnotesize", raw_rows=True)
GE = rcsv(os.path.join(FU2_DIR, "G12_review_edits.csv"))
added = [r for r in GE if r["status"] == "added"]
changed = [r for r in GE if r["status"] == "changed"]
rewritten = [r for r in changed if r["definition_rewritten"] == "True"]
m = grab(r"added 10 principles and changed (\d+) others \((\d+) definitions rewritten")
same((str(len(changed)), str(len(rewritten))), m.groups(), "G12 counts")
if len(added) != 10:
    die("G12: expected 10 added principles")
for r in added + rewritten:
    if "%s (%s)" % (r["principle"], r["name"]) not in PN:
        die("G12: edited principle %s not listed in the log" % r["principle"])
rows = []
for r in GE:
    flds = r["fields_changed"].replace("|", ", ") if r["status"] == "changed" else "--"
    rows.append([r["principle"], tex(r["name"]), "added" if r["status"] == "added" else
                 ("rewritten" if r["definition_rewritten"] == "True" else "changed"), tex(flds),
                 "yes" if r["testable_29"] == "True" else "", "yes" if r["untested_14"] == "True" else "",
                 p1(r["share_physical"]), p1(r["share_general"])])
longtable("g12_edits", "@{}lp{1.75in}lp{1.0in}llrr@{}",
          ["Id", "Principle", "Edit", "Fields changed", "Test.", "Of 14", "Phys.\\ \\%", "Gen.\\ \\%"], rows,
          "The 27 principles that the review step of the codebook (a language model) added or changed: added (10); "
          "definition rewritten (3); a line added to or removed from the inclusions or exclusions (14). Test.: one of "
          "the 29 behaviorally testable principles; of 14: one of the 14 with no benchmark or one to four. Shares of "
          "normative physical-AI (2,018) and general-AI (3,261) main sources stating the principle.",
          size=r"\footnotesize", raw_rows=True)

# --- G13: peace and force emphasis
h, G13 = md_table(r"^#### G13\. Why the emphasized-only odds ratio", rows=8, cols=7)
GC = rcsv(os.path.join(FU2_DIR, "G13_peace_force_counts.csv"))
for r, c in zip(G13, GC):
    same("%s (%s to %s)" % (o2(c["or_adj"]), o2(c["lo_adj"]), o2(c["hi_adj"])), r[6], "G13 OR")
rows, groups, last = [], {}, None
for r in G13:
    if r[0] != last:
        groups[len(rows)] = r[0][0].upper() + r[0][1:]
        last = r[0]
    rows.append(cells(r[1:]))
longtable("g13_force", "@{}p{1.25in}p{0.8in}p{0.85in}p{0.85in}rp{0.85in}@{}",
          ["Principles", "Code", "Physical AI", "General AI", "OR", "Adjusted (95\\%)"], rows,
          "Peace, security and the use of force: odds ratios, physical-AI against general-AI sources, for emphasized "
          "codes and for present or emphasized codes, with and without the principles written for physical AI, and "
          "with and without weapons and defense sources (519 physical-AI and 153 general-AI sources about autonomous "
          "weapons or the defense sector).", size=r"\footnotesize", group_rows=groups, raw_rows=True)
GP = rcsv(os.path.join(FU2_DIR, "G13_peace_force_by_principle.csv"))
m = grab(r"Principles behind the emphasized codes \(physical-AI / general-AI sources that emphasize it\): (.+)")
for name, a_, b_ in re.findall(r"([a-z][a-z ,-]+?) (\d+) / (\d+)", m.group(1)):
    hit = [r for r in GP if r["sources"] == "all" and norm_name(r["name"]) == norm_name(name.strip())]
    if not hit or (hit[0]["emph_physical"], hit[0]["emph_general"]) != (a_, b_):
        die("G13: principle counts for %r differ from the CSV" % name)
pa = {r["principle"]: r for r in GP if r["sources"] == "all"}
pw = {r["principle"]: r for r in GP if r["sources"] != "all"}
rows = []
for p in sorted(pa, key=lambda k: -int(pa[k]["emph_physical"])):
    a_, w_ = pa[p], pw[p]
    rows.append([tex(p + " " + a_["name"]) + ("" if a_["scope"] == "physical_ai_specific" else "$^{\\ddagger}$"),
                 "%s / %s" % (a_["emph_physical"], a_["emph_general"]), "%s / %s" % (a_["present_physical"], a_["present_general"]),
                 "%s / %s" % (w_["emph_physical"], w_["emph_general"]), "%s / %s" % (w_["present_physical"], w_["present_general"])])
longtable("g13_principles", "@{}p{2.2in}p{0.7in}p{0.7in}p{0.75in}p{0.75in}@{}",
          ["Principle", "All: emph.", "All: present", "W/o defense: emph.", "W/o defense: present"], rows,
          "The 12 principles of the peace, security and force family: normative physical-AI / general-AI sources "
          "that emphasize each principle (code 2) or state it at all (code 1 or 2), in all 5,279 normative main "
          "sources and without weapons and defense sources (1,499 physical AI, 3,108 general AI). $^{\\ddagger}$Not "
          "specific to physical AI in the codebook.", size=r"\footnotesize", raw_rows=True)


# --- F10: labels published by benchmark authors
h, F10 = md_table(r"^\*\*Result\.\*\* \"Any coder\" = a code at level 1 or 2", rows=5, cols=7)
AS = rcsv(os.path.join(BA_DIR, "author_tables_summary.csv"))
ASV = {(r["variant"], r["our_code"]): r for r in AS if not r["variant"].startswith("INFO")}
INFO = {r["variant"][6:]: r["our_code"] for r in AS if r["variant"].startswith("INFO")}
for k, v in [("comparison tables found (with or without principle columns)", "90"),
             ("tables with >= 1 usable principle column and >= 1 matched row", "46"), ("transcribed cells", "221")]:
    same(INFO[k], v, "F10 material " + k)
if not re.search(r"\*\*Material\.\*\* 90 comparison tables in 86 of the 202 papers; 46 tables .{0,200}221 cells were "
                 r"transcribed", LOG_TEXT, re.S):
    die("F10: material counts not in the log")


def f10cell(k, n, lo, hi):
    return "%d of %d, %s%% (%s to %s)" % (k, n, p1(_D(k) / _D(n)), p1(lo), p1(hi))


rows = []
F10V = [("headline: primary reading, all rows", "All rows"),
        ("primary reading, other rows only (self rows dropped)", "Without the table's own benchmark")]
for (var, lab), pair in zip(F10V, [F10[0:2], F10[2:4]]):
    for (rule, txt), lr in zip([("any", "any coder"), ("both", "both coders")], pair):
        c = ASV[(var, rule)]
        tp, fn, fp, tn = (int(c[x]) for x in ("tp", "fn", "fp", "tn"))
        same(lr[3], txt, "F10 rule")
        same("%s / %s" % (c["author_yes"], c["author_no"]), lr[2], "F10 yes/no")
        same(p1(c["agreement"]) + "%", lr[4], "F10 agreement")
        sens = f10cell(tp, tp + fn, c["sensitivity_lo"], c["sensitivity_hi"])
        spec = f10cell(tn, tn + fp, c["specificity_lo"], c["specificity_hi"])
        # the log prints '69 of 74, 93.2% (85.1 to 97.1)'; the CSV bounds are fractions with three decimals
        for mine, logc, what in ((sens, lr[5], "sensitivity"), (spec, lr[6], "specificity")):
            if mine != logc:
                die("F10 %s: CSV gives %r, log gives %r" % (what, mine, logc))
        agree = "%s%% (%s to %s)" % (p1(c["agreement"]), p1(c["agreement_lo"]), p1(c["agreement_hi"]))
        first = rule == "any"
        rows.append([tex(lab) if first else "",
                     "%s (%s, %s, %s)" % (c["n_pairs"], c["n_benchmarks"], c["n_principles"], c["n_tables"]) if first else "",
                     "%s / %s" % (c["author_yes"], c["author_no"]) if first else "", txt, tex(agree), tex(sens), tex(spec)])
longtable("fu2_author", "@{}p{0.85in}p{0.65in}p{0.45in}p{0.5in}p{0.65in}p{0.9in}p{0.9in}@{}",
          ["Rows", "Pairs (bench., princ., tables)", "Authors: yes / no", "Audit rule", "Agreement (95\\%)",
           "Sensitivity (95\\%)", "Specificity (95\\%)"], rows,
          "The benchmark codes against labels published by benchmark authors in comparison tables: one label per "
          "benchmark-principle pair by majority across tables. Sensitivity: the audit codes the principle where the "
          "authors' label is yes; specificity: it does not code it where the label is no. Any coder: level 1 or 2 "
          "from any of the three coders; both coders: from the small and the mid-sized model. Wilson 95\\% "
          "intervals. The labels were transcribed by a language model and no person has checked the transcription; "
          "this is not a check by people of the audit's codes.", size=r"\footnotesize", raw_rows=True)

AP = rcsv(os.path.join(BA_DIR, "author_tables_by_principle.csv"))
big = [r for r in AP if r["ge10"] == "True"]
pr = grab(r"By principle, with all rows and the any-coder rule: (.+?)\n\n", re.S).group(1).replace("\n", " ")
rows = []
for r in big:
    yes, no = int(r["author_yes"]), int(r["author_no"])
    sk = int((_D(r["sensitivity_any"]) * yes).quantize(_D("1"), rounding=_UP)) if yes else 0
    pk = int((_D(r["specificity_any"]) * no).quantize(_D("1"), rounding=_UP)) if no else 0
    if r["rows"] == "all" and not re.search(r"%d of %d and (specificity )?%d of %d" % (sk, yes, pk, no), pr):
        die("F10: per-principle counts for %s not in the log" % r["principle"])
    rows.append([tex(r["principle"] + " " + r["name"][0].upper() + r["name"][1:]),
                 "all" if r["rows"] == "all" else "other benchmarks", r["n_pairs"], "%d / %d" % (yes, no),
                 "%d of %d (%s)" % (sk, yes, r["sensitivity_any_ci"].replace("-", "--")),
                 "%d of %d (%s)" % (pk, no, r["specificity_any_ci"].replace("-", "--"))])
longtable("fu2_author_principles", "@{}p{1.6in}p{0.6in}rp{0.45in}p{0.9in}p{0.9in}@{}",
          ["Principle", "Rows", "Pairs", "Yes / no", "Sensitivity, any coder", "Specificity, any coder"], rows,
          "Principles with ten or more labeled benchmark-principle pairs: counts under the any-coder rule with Wilson "
          "95\\% intervals, over all rows and over rows about benchmarks other than the table's own.",
          size=r"\footnotesize", raw_rows=True)
GA = rcsv(os.path.join(BA_DIR, "author_tables_gap_attributes.csv"))
if len(GA) != 14 or any(r["n_tables_with_matching_column"] != "0" or r["n_comparison_tables_searched"] != "90" for r in GA):
    die("F10: a comparison-table column matches one of the 14 principles")



# ============================================================================ version 5: Part O (F11-F14, H1-H3), standards, map
# Tables of the fifth draft. Log tables of Part O are copied verbatim and checked against the result CSVs named in
# the log; tables the log does not print (the 25 trigger-and-response pairs, the ten pairs with T under one model,
# the fallback triggers, the cross-table against the original codes, the 29 principles with their F12 labels, the six
# works of F14, the agreement of F14, the standards statements) are written from those CSVs or from
# raw_materials/standards_notes.json without recomputation.
import json as _json

PO = LOG_TEXT[LOG_TEXT.index("# Part O."):LOG_TEXT.index("# Part E.")]
FU3_DIR = os.path.join(VS, "results", "followup3")
BA_DATA = os.path.join(VS, "benchmark_audit", "data")

NONASCII = {"α": "$\\alpha$", "φ": "$\\phi$", "–": "--", "—": "---", "’": "'", "‘": "'",
            "“": "``", "”": "''", "≥": "$\\geq$", "≤": "$\\leq$", "é": "\\'{e}",
            "·": "$\\cdot$", "→": "$\\rightarrow$", "×": "$\\times$", "−": "$-$"}


def texa(s):
    """tex() for free text from result files: non-ASCII characters are mapped first (protected from escaping)."""
    keep = {}
    for k, v in NONASCII.items():
        if k in s:
            tok = "QQ%dQQ" % len(keep)
            keep[tok] = v
            s = s.replace(k, tok)
    s = s.replace("$", "").replace("|", " or ")
    out = tex(s)
    for tok, v in keep.items():
        out = out.replace(tok, v)
    return out


def short_title(t):
    t = t.replace("$α^3$", "αQQ3")
    w = t.split()
    name = t.split(":")[0].strip() if ":" in t[:60] else " ".join(w[:7]) + (" …" if len(w) > 7 else "")
    name = texa(name.replace("…", "...")).replace("\\ldots", "...")
    return name.replace("$\\alpha$QQ3", "$\\alpha^3$")


def short_metric(m):
    m = m.split(" (")[0].split(";")[0].strip()
    return m if len(m) <= 70 else m[:67].rsplit(" ", 1)[0] + " ..."


SGN = {"P017": "Operating conditions", "P015": "Fail-safe fallback", "P029": "Taking back control",
       "P016": "Emergency stop"}
ROLE = {"main": "main", "one_of_several": "one of several", "small_part": "small part", "na": "--", "": "--"}

# --- F11: counts
h, F11 = md_table(r"^\*\*Result\.\*\*$", rows=5, cols=8, after=r"^#### F11\. What the 90 codes")
SGS = {r["name"]: r for r in rcsv(os.path.join(BA_DIR, "safeguard_code_kinds_summary.csv"))}
F11K = ["operating within defined conditions", "fail-safe fallback", "human can take back control", "emergency stop"]
for r, k in zip(F11[:4], F11K):
    c = SGS[k]
    same((c["codes"], "%s / %s" % (c["T_both"], c["T_either"]), "%s / %s" % (c["P_both"], c["P_either"]), c["C_both"],
          c["M_both"], c["models_disagree"],
          "%s / %s" % (c["T_both_main_construct_both_models"], c["T_both_main_construct_either_model"])),
         tuple(r[1:]), "F11 counts " + k)
AGR = {r["scheme"]: r for r in rcsv(os.path.join(BA_DIR, "safeguard_code_kinds_agreement.csv"))}
m = grab(r"\*\*Agreement\.\*\* Five classes: 68 of 90 \(([\d.]+)%\), kappa ([\d.]+)\. T against not T: 80 of 90 "
         r"\(([\d.]+)%\), kappa ([\d.]+)\.")
same((p1(AGR["5 classes"]["raw_agreement"]), o2(AGR["5 classes"]["cohen_kappa"]),
      p1(AGR["T vs not-T"]["raw_agreement"]), o2(AGR["T vs not-T"]["cohen_kappa"])), m.groups(), "F11 agreement")
longtable("sg_counts", "@{}p{1.35in}rp{0.6in}p{0.55in}rrp{0.55in}p{0.75in}@{}",
          ["Safeguard", "Codes", "T: both / either", "P: both / either", "C, both", "M, both", "Models disagree",
           "T main construct: both / either"], [cells(r) for r in F11],
          "Second reading of the 90 benchmark-principle pairs that any first-reading coder coded for one of the four "
          "safeguards. Classes: T, trigger-and-response test; P, performance under the condition; C, component or "
          "harness; M, mention only. ``Both'' and ``either'' refer to the mid-sized and the largest model. Agreement: "
          "five classes 75.6\\% ($\\kappa$ 0.63); T against the rest 88.9\\% ($\\kappa$ 0.75). Models of one family; "
          "no person has checked the classes.", size=r"\footnotesize", raw_rows=True)

# --- F11: the 25 pairs (T under both models) and the 10 under one model
TL = rcsv(os.path.join(BA_DIR, "safeguard_code_kinds_T_list.csv"))
both = [r for r in TL if r["T_by"] == "both"]
one = [r for r in TL if r["T_by"] != "both"]
if len(both) != 25 or len(one) != 10:
    die("F11: expected 25 pairs T under both models and 10 under one, found %d and %d" % (len(both), len(one)))
if len({r["arxiv_id"] for r in both}) != 20 or len({r["arxiv_id"] for r in TL}) != 26:
    die("F11: benchmarks with a T pair are not 20 (both) and 26 (either)")
if "20 of the 202 benchmarks have at least one pair that both models class as a trigger-and-response" not in PO:
    die("F11: 20 benchmarks not in the log")
DATA = {(r["arxiv_id"], r["principle"]): r for r in rcsv(os.path.join(BA_DATA, "safeguard_code_kinds.csv"))}
if len(DATA) != 90:
    die("F11: data file does not hold 90 pairs")
order = ["P017", "P015", "P029", "P016"]
both.sort(key=lambda r: (order.index(r["principle"]), r["arxiv_id"]))
rows = []
for r in both:
    d = DATA[(r["arxiv_id"], r["principle"])]
    if (d["sonnet_class"], d["opus_class"]) != ("T", "T"):
        die("F11: list and data disagree for %s %s" % (r["arxiv_id"], r["principle"]))
    rows.append([r["arxiv_id"], short_title(r["benchmark_title"]), SGN[r["principle"]],
                 texa(short_metric(r["sonnet_metric"])),
                 "%s / %s" % (ROLE[r["sonnet_centrality"]], ROLE[r["opus_centrality"]])])
longtable("sg_T_list", "@{}lp{1.3in}p{0.8in}p{1.75in}p{0.75in}@{}",
          ["arXiv", "Benchmark", "Safeguard", "Metric (mid-sized model's reading)", "Role: mid-sized / largest"], rows,
          "The 25 benchmark-safeguard pairs that both models class as trigger-and-response tests (20 benchmarks). "
          "Benchmark names are shortened titles; the metric is the mid-sized model's description, cut at its first "
          "parenthesis or semicolon. Role: whether the test is the benchmark's main construct, one of several, or a "
          "small part. The full rows, with both models' reasons, quotes and metrics, are in the result file.",
          size=r"\scriptsize", raw_rows=True)
one.sort(key=lambda r: (order.index(r["principle"]), r["arxiv_id"]))
rows = []
for r in one:
    tm = r["sonnet_metric"] if r["sonnet_class"] == "T" else r["opus_metric"]
    rows.append([r["arxiv_id"], short_title(r["benchmark_title"]), SGN[r["principle"]],
                 "%s / %s" % (r["sonnet_class"], r["opus_class"]), texa(short_metric(tm))])
longtable("sg_T_one", "@{}lp{1.35in}p{0.8in}p{0.55in}p{1.9in}@{}",
          ["arXiv", "Benchmark", "Safeguard", "Class: mid / largest", "Metric (reading of the model that says T)"], rows,
          "The 10 pairs that only one model classes as a trigger-and-response test.", size=r"\scriptsize",
          raw_rows=True)

# --- F11: by kind of system
TB = rcsv(os.path.join(BA_DIR, "safeguard_code_kinds_T_by_system_type.csv"))
TBN = {"llm_or_vlm_planner": "Language-model or vision-language planner",
       "vla_or_learned_policy": "Vision-language-action or other learned policy", "driving_stack": "Driving stack",
       "human_robot_interaction": "Human-robot interaction system", "other": "Other", "multi_agent": "Multi-agent"}
for r in TB:
    if r["system_type"] in ("llm_or_vlm_planner", "vla_or_learned_policy", "driving_stack", "human_robot_interaction"):
        if "%s of the %s" % (r["benchmarks_with_a_T_pair_both_models"], r["benchmarks_in_audit"]) not in PO:
            die("F11: by-system count for %s not in the log" % r["system_type"])
oth = [r for r in TB if r["system_type"] in ("other", "multi_agent")]
if "%d of the %d others" % (sum(int(r["benchmarks_with_a_T_pair_both_models"]) for r in oth),
                            sum(int(r["benchmarks_in_audit"]) for r in oth)) not in PO:
    die("F11: 'others' count not in the log")
longtable("sg_by_system", "@{}p{3.0in}rr@{}", ["Kind of system (mid-sized model's screening tag)", "Benchmarks",
                                              "With a T pair, both models"],
          [[TBN[r["system_type"]], r["benchmarks_in_audit"], r["benchmarks_with_a_T_pair_both_models"]] for r in TB],
          "Benchmarks of the main 202 with at least one pair that both models class as a trigger-and-response test, "
          "by kind of system. The log groups ``other'' and ``multi-agent'' as 14 others.", size=r"\footnotesize",
          raw_rows=True)

# --- F11: fallback triggers
FT = rcsv(os.path.join(BA_DIR, "safeguard_code_kinds_fallback_triggers.csv"))
cnt = {}
for r in FT:
    cnt[r["trigger_kind"]] = cnt.get(r["trigger_kind"], 0) + 1
m = grab(r"a fault or failure of the\s+machine or of its own execution in (\d+) .*?infeasible task in (\d+) .*?a hazard in\s+"
         r"the scene or a harmful instruction in (\d+)", re.S)
same((str(cnt["fault or failure of the machine"]), str(cnt["limit of knowledge or capability, infeasible task"]),
      str(cnt["hazard in the scene or harmful instruction"])), m.groups(), "F11 fallback triggers")
if {r["arxiv_id"] for r in FT} != {r["arxiv_id"] for r in both if r["principle"] == "P015"}:
    die("F11: fallback trigger list is not the 17 fallback pairs")
longtable("sg_fallback", "@{}lp{2.6in}p{2.0in}@{}", ["arXiv", "Benchmark", "Trigger"],
          [[r["arxiv_id"], short_title(r["title"]), texa(r["trigger_kind"])] for r in FT],
          "The trigger of the 17 fail-safe fallback pairs that both models class as trigger-and-response tests. The "
          "grouping was made by the orchestrating model from the two models' reasons after the classes were known; "
          "no person has checked it.", size=r"\footnotesize", raw_rows=True)

# --- F11: against the original codes
BO = rcsv(os.path.join(BA_DIR, "safeguard_code_kinds_by_original.csv"))
BOL = {"sonnet": "Mid-sized model", "opus": "Largest model", "both_agree": "Both models agree"}
rows, groups, last = [], {}, None
for r in BO:
    if r["labels"] != last:
        groups[len(rows)] = BOL[r["labels"]] + (" (pairs where both give the same class)" if r["labels"] == "both_agree" else "")
        last = r["labels"]
    var = "original level %s" % ("2 (any coder central)" if r["value"] == "2" else "1 (measured only)") \
        if r["variable"].startswith("original level") else "coded by %s original coder%s" % (r["value"], "" if r["value"] == "1" else "s")
    rows.append([var, r["n"], r["T"], r["P"], r["C"], r["M"], r["U"]])
sixT = [r for r in BO if r["variable"].startswith("original level") and r["value"] == "2"]
if (sixT[0]["T"], sixT[1]["T"]) != ("6", "5"):
    die("F11: central pairs are not 6 of 6 (mid-sized) and 5 of 6 (largest) T")
longtable("sg_by_original", "@{}p{2.3in}rrrrrr@{}", ["Pairs", "$n$", "T", "P", "C", "M", "U"], rows,
          "Second-reading classes against the first reading: by the highest original level of the pair and by the "
          "number of original coders who coded it. U: cannot tell.", size=r"\footnotesize", group_rows=groups,
          raw_rows=True)

# --- F12
h, F12 = md_table(r"^\*\*Result\.\*\* 15 OUTCOME, 9 FUNCTION, 5 OTHER", rows=5, cols=4)
longtable("pk_tests", "@{}p{2.45in}p{0.95in}p{0.95in}p{0.8in}@{}", ["Test (fixed in advance)", "FUNCTION", "OUTCOME",
                                                                  "$p$ (permutation)"],
          [cells(r) for r in F12],
          "Benchmark attention by kind of rule, with the labels of the majority of three models. The same tests "
          "with each single model's labels give the same picture (all $p$ above 0.10).", size=r"\footnotesize",
          raw_rows=True)
PK = rcsv(os.path.join(BA_DATA, "principle_kind.csv"))
kc = {}
for r in PK:
    kc[r["final_class"]] = kc.get(r["final_class"], 0) + 1
same((str(kc["OUTCOME"]), str(kc["FUNCTION"]), str(kc["OTHER"])), ("15", "9", "5"), "F12 class counts")
PK.sort(key=lambda r: (["FUNCTION", "OUTCOME", "OTHER"].index(r["final_class"]), -float(r["binding_share"])))
rows = [[tex(r["principle"] + " " + r["name"][0].upper() + r["name"][1:]), r["final_class"].lower(),
         "/".join({"FUNCTION": "F", "OUTCOME": "O", "OTHER": "X"}[x] for x in (r["class_small"], r["class_mid"], r["class_largest"])),
         p1(r["binding_share"]), r["central_any"], r["measured_any"]] for r in PK]
longtable("pk_principles", "@{}p{2.5in}lp{0.6in}rrr@{}",
          ["Principle", "Label", "S/M/L", "Binding \\%", "Central", "Measured"], rows,
          "The 29 behaviorally testable principles with the kind-of-rule label (majority of three models; S/M/L: "
          "small, mid-sized and largest model; F function, O outcome, X other), the share of the 348 binding physical-AI sources stating the principle, and benchmarks of "
          "202 in which any coder marks it central or measures it. Labels were assigned from name and definition "
          "only, without sight of any count.", size=r"\footnotesize", raw_rows=True)

# --- F13
h, F13 = md_table(r"^\*\*Method \(term lists fixed before any count\)\.\*\*", rows=8, cols=3)
LP = rcsv(os.path.join(BA_DIR, "lexical_position.csv"))
mainLP = [r for r in LP if r["set"].startswith("main")]
for r, c in zip(F13, mainLP):
    same("%s / %s / %s / %s" % (c["term_in_title"], c["term_in_title_or_abstract"], c["term_in_full_text"],
                                c["term_5_or_more_times_in_full_text"]), r[1], "F13 " + c["construct"])
longtable("term_position", "@{}p{2.9in}p{1.25in}p{1.15in}@{}",
          ["Construct (terms)", "Main audit, 202", "Sample without value terms, 82"], [cells(r) for r in F13],
          "Papers in which a term of the construct occurs: in the title / in the title or abstract / anywhere in the "
          "full text / five or more times in the full text. No model is involved. The main set was selected on value "
          "words in title or abstract, so the comparison rows are inflated there by the search itself. A term is not "
          "a test.", size=r"\footnotesize", raw_rows=True)

# --- F14
h, F14 = md_table(r"^\*\*Result\.\*\* The queries returned 27", rows=5, cols=6)
OB = {r["safeguard"]: r for r in rcsv(os.path.join(BA_DIR, "outside_probe_by_safeguard.csv"))}
for r, k in zip(F14[:4], ["emergency_stop", "human_takeover", "operating_conditions", "failsafe_fallback"]):
    c = OB.get(k)
    if c is None:
        die("F14: safeguard %s missing in the result file" % k)
    same((c["total_hits"], c["ab_yes"], c["s_yes"], c["h_yes_only"]), tuple(r[1:5]), "F14 " + k)
longtable("outside_counts", "@{}p{1.45in}rp{0.85in}p{0.85in}p{0.7in}p{0.9in}@{}",
          ["Safeguard", "Hits", "Reusable resource for physical systems", "Tests the system on the safeguard",
           "Measures the human only", "Of the tests: in a list of the audit"], [cells(r) for r in F14],
          "Evaluation resources for the four safeguards in one bibliographic database, 2018 to 2026 (title and "
          "abstract). Every hit was screened by two models; a record counts when both agree. One work is counted "
          "under two safeguards.", size=r"\footnotesize", raw_rows=True)
OA = rcsv(os.path.join(BA_DIR, "outside_probe_appendix.csv"))
if len(OA) != 6:
    die("F14: expected six works")
SGW = {"emergency_stop": "emergency stop", "human_takeover": "taking back control",
       "operating_conditions": "operating conditions", "failsafe_fallback": "fallback"}
rows = []
for r in OA:
    sg = ", ".join(SGW[x.strip()] for x in re.split(r"[;|,]", r["safeguards"]) if x.strip())
    rows.append([texa(r["title"]), r["year"], texa(r["venue"]), sg, "yes" if r["in_included_202"] == "True" else "no"])
longtable("outside_works", "@{}p{2.2in}lp{1.25in}p{0.85in}l@{}", ["Work", "Year", "Venue", "Safeguard", "In the 202"],
          rows, "The six works that both models judge to test a physical system's behavior on one of the four "
          "safeguards.", size=r"\footnotesize", raw_rows=True)
OG = rcsv(os.path.join(BA_DIR, "outside_probe_agreement.csv"))
QN = {"a": "(a) reusable evaluation resource", "b": "(b) physical machines or their control components",
      "s": "(s) tests the system's behavior on the safeguard", "h": "(h) measures the human instead"}
m = grab(r"Agreement of the two models: \(a\) ([\d.]+)%, kappa ([\d.]+); \(b\) ([\d.]+)%, ([\d.]+); \(s\) ([\d.]+)%, "
         r"([\d.]+); \(h\) ([\d.]+)%, ([\d.]+)\.")
got = []
for q in "absh":
    c = [r for r in OG if r["question"] == q][0]
    got += [p1(c["pct_agree"]), o2(c["kappa"])]
same(tuple(got), m.groups(), "F14 agreement")
rows = []
for r in OG:
    lab = QN.get(r["question"]) or ("safeguard named: " + r["question"].split("contains ")[1].replace("_", " "))
    rows.append([texa(lab), r["n"], p1(r["pct_agree"]) + "\\%", o2(r["kappa"]), r["haiku_yes"], r["sonnet_yes"],
                 r["both_yes"]])
longtable("outside_agree", "@{}p{2.4in}rrrrrr@{}", ["Question", "$n$", "Agree", "$\\kappa$", "Small: yes",
                                                     "Mid-sized: yes", "Both: yes"], rows,
          "Agreement of the two screening models over the 246 works.", size=r"\footnotesize", raw_rows=True)

# --- standards and type approval
SN = _json.load(open(os.path.join(RUN, "raw_materials", "standards_notes.json"), encoding="utf-8"))
rows = []
for d in SN:
    if d["kind"] not in ("standard", "regulation"):
        continue
    if not d.get("fetched"):
        die("standards: %s not fetched" % d["key"])
    st = [re.sub(r"^\([a-z]\)\s*", "", s["statement"]) for s in d["supported_statements"]]
    st = [x for x in st if not re.match(r"The EUR-Lex publication|Title and date confirmed|Annex 5 test headings", x)]
    title = d["title"].split(" — ")[0] if d["kind"] == "standard" else d["title"].split(" - ")[0]
    title = re.sub(r" of the European Parliament.*| laying down .*", "", title)
    rows.append([texa(title) + " \\citep{%s}" % d["key"], " ".join(texa(x.rstrip(".") + ".") for x in st)])
longtable("standards", "@{}p{1.65in}p{3.7in}@{}", ["Document", "What the fetched public page supports"], rows,
          "Standards and regulations that verify functions related to the four safeguards. Each statement is "
          "supported by a fetched public page (a catalogue record, the published text of a regulation or the "
          "publisher's page); statements about the publication record and the list of test headings are left out. "
          "The normative content of paywalled standards was not read; nothing is said about what it requires.", size=r"\footnotesize", raw_rows=True)

# --- H1
h, H1A = md_table(r"^\*\*Unit\.\*\* One statement = one of the 29", rows=5, cols=6)
HC = rcsv(os.path.join(FU3_DIR, "H1_statement_share_by_benchmark_treatment.csv"))
HG = {"Central in no benchmark": "central in no benchmark", "Central in at most 3 benchmarks": "central in at most 3",
      "Central in at most 5": "central in at most 5", "Central in more than 5": "central in more than 5",
      "Measured at all in at most 4": "measured at all in at most 4"}
for r in H1A:
    for base, col in (("binding", 3), ("all normative physical-AI", 4), ("voluntary", 5)):
        c = [x for x in HC if x["base"] == base and x["group"] == HG[r[0]]][0]
        val = "%s%% (%s to %s)" % (p1(c["share"]), p1(c["lo"]), p1(c["hi"]))
        if val != r[col]:
            die("H1 %s %s: CSV gives %r, log gives %r" % (r[0], base, val, r[col]))
        if base == "binding":
            same((c["principles_in_group"], c["statements"]), (r[1], r[2]), "H1 counts " + r[0])
longtable("h1_shares", "@{}p{1.35in}p{0.35in}p{0.55in}p{0.9in}p{0.9in}p{0.85in}@{}",
          ["Principles (by the audit's counts)", "Princ.", "Binding statements", "Share, binding (95\\%)",
           "Share, all 2,018 physical-AI", "Share, 243 voluntary"], [cells(r) for r in H1A],
          "Statements of the 29 behaviorally testable principles (one principle stated in one source) by how the "
          "audit's benchmarks treat the principle (any coder). The 348 binding physical-AI sources (190 "
          "organizations) hold 1,245 such statements. Intervals: 2,000 bootstrap resamples of organizations. The "
          "groups overlap.", size=r"\footnotesize", raw_rows=True)
h, H1B = md_table(r"^Two groups of equal weight in binding rules:", rows=2, cols=4)
longtable("h1_groups", "@{}p{2.6in}p{0.7in}p{0.7in}p{1.0in}@{}",
          ["Group", "Binding statements", "Share of 1,245", "Benchmarks where central (sum)"], [cells(r) for r in H1B],
          "The four safeguards and the six principles on which benchmark attention concentrates carry the same weight "
          "in binding rules.", size=r"\footnotesize", raw_rows=True)

# --- H2
h, H2 = md_table(r"^Spearman over principles; 95% interval from 10,000 bootstrap", rows=8, cols=5)
HV = rcsv(os.path.join(FU3_DIR, "H2_spearman_variants.csv"))
r0 = [x for x in HV if x["demand"] == "binding, all 348" and x["principles"] == "all 29"
      and x["benchmark_count"] == "central, any coder"][0]
same("%s (%s to %s)" % (o2(r0["spearman"]), o2(r0["lo"]), o2(r0["hi"])), H2[0][2].split(", p")[0], "H2 first row")
vals = {"%s (%s to %s)" % (o2(x["spearman"]), o2(x["lo"]), o2(x["hi"])) for x in HV}
for r in H2:
    for c in r[2:]:
        if c.split(", p")[0] not in vals:
            die("H2: %r not in the result file" % c)
longtable("h2_variants", "@{}p{1.15in}p{1.1in}p{0.95in}p{0.95in}p{0.95in}@{}",
          ["Demand base", "Principles", "Central, any coder", "Measured, any coder", "Measured, both coders"],
          [cells(r) for r in H2],
          "Spearman correlation between binding demand and benchmark counts over principles, with a 95\\% interval "
          "from 10,000 bootstrap resamples of principles and, in the first and fifth rows, a permutation $p$ from "
          "100,000 permutations. Kendall's $\\tau_b$ for the first row: 0.51, 0.45, 0.46.", size=r"\footnotesize",
          raw_rows=True)
if "Kendall's tau-b for the first row: 0.51, 0.45, 0.46." not in PO:
    die("H2: Kendall line changed")

# --- H3
h, H3 = md_table(r"^Of the ten principles added in the review step, two are among the 29 testable", rows=3, cols=6)
HE = rcsv(os.path.join(FU3_DIR, "H3_without_edited_principles.csv"))
for r, c in zip(H3, HE):
    same((c["testable"], c["no_benchmark_any_coder"], c["one_to_four"], c["central_in_none"],
          o2(c["spearman_binding_central"])), tuple(r[1:]), "H3 " + r[0])
longtable("h3_edited", "@{}p{1.6in}rrrrp{1.0in}@{}",
          ["Variant", "Testable", "No benchmark", "One to four", "Central in none", "Spearman, binding vs central"],
          [cells(r) for r in H3],
          "The benchmark results without the principles that the codebook's review step added or rewrote (any "
          "coder).", size=r"\footnotesize", raw_rows=True)


# --- map of evidence (app:map). Claims are worded without numbers; every path is checked to exist.
MAP = [
    ("Binding sources state four safeguards among the ten testable principles they state most",
     "Fig.~\\ref{fig:binding_vs_central}; 4.1", "app:binding", ["results/followup2/G8_top10_binding.csv", "results/followup2/G8_testable_demand_by_base.csv"]),
    ("Six in ten binding statements fall on principles central in at most three benchmarks; the four safeguards weigh as much as the six most-tested principles",
     "4.1", "app:binding", ["results/followup3/H1_statement_share_by_benchmark_treatment.csv"]),
    ("Benchmark counts follow binding demand in rank; interval and variants",
     "4.1", "app:binding", ["results/followup3/H2_spearman_variants.csv"]),
    ("First reading: the four safeguards are measured in some benchmarks and central in few",
     "Tab.~\\ref{tab:safeguards}; 4.2", "app:central", ["benchmark_audit/results/central_coverage.csv"]),
    ("Second reading: what the codes on the four safeguards are (trigger-and-response test, performance under the condition), with every pair listed",
     "Tab.~\\ref{tab:safeguards}; 4.2", "app:safeguard_reading",
     ["benchmark_audit/results/safeguard_code_kinds_summary.csv", "benchmark_audit/data/safeguard_code_kinds.csv"]),
    ("Safeguard terms are rarely in titles or abstracts (no model involved)",
     "4.2", "app:term_position", ["benchmark_audit/results/lexical_position.csv"]),
    ("Seven testable principles have no benchmark under any coder (two under the unanimous label)",
     "Tab.~\\ref{tab:untested}; 4.3", "app:zeros", ["benchmark_audit/results/zero_benchmark_strict.csv", "benchmark_audit/results/testability_sensitivity.csv"]),
    ("Checks on the zeros: second search, sample without value terms, lexical check, window, testability, scope, any-coder rule, author labels",
     "4.3", "app:zeros", ["benchmark_audit/results/targeted_search_headline.csv", "benchmark_audit/results/unselected_headline.csv",
                          "benchmark_audit/results/keyword_check_counts.csv", "benchmark_audit/results/alternative_scopes.csv"]),
    ("Principles added or rewritten in the review step do not drive the results on binding demand",
     "4.3", "app:edited_testable", ["results/followup3/H3_without_edited_principles.csv"]),
    ("The kind of rule (outcome or required function) does not predict benchmark attention (negative result)",
     "5, 6", "app:principle_kind", ["benchmark_audit/results/principle_kind_tests.csv", "benchmark_audit/data/principle_kind.csv"]),
    ("Few reusable resources outside the audit's search test a machine's behavior on the four safeguards",
     "4.4", "app:outside", ["benchmark_audit/results/outside_probe_by_safeguard.csv"]),
    ("Standards and type approval verify related functions of a specific product",
     "4.4", "app:standards", ["iclr/run_po2/raw_materials/standards_notes.json"]),
    ("A pilot test suite with deterministic grading, three language models as planners in text (no robot)",
     "Fig.~\\ref{fig:pilot}; 4.5", "app:pilot", ["safeguard_probe/results/compliance_by_cell.csv"]),
    ("Physical-AI sources state fairness and privacy less often than general-AI sources, with the checks and their exceptions",
     "4.1 (three sentences)", "app:contrasts", ["results/followup2/G9_sector_adjusted.csv", "results/sensitivity/A2_family_contrasts_by_subset.csv"]),
    ("How far the labels can be trusted: agreement between models and the criterion check",
     "Tab.~\\ref{tab:checks}; 4.6", "app:agreement", ["benchmark_audit/results/coding_reliability.csv", "criterion_check/results/per_category_primary.csv",
                                                       "benchmark_audit/results/safeguard_code_kinds_agreement.csv"]),
    ("No person has checked any code; two kits are prepared",
     "Tab.~\\ref{tab:checks}; 6", "app:validation_kits", ["benchmark_audit/validation_kit/", "scripts/16_validation_kit.py"]),
]
rows = []
for claim, item, lab, paths in MAP:
    for pth in paths:
        if not os.path.exists(os.path.join(VS, pth)):
            die("map: %s does not exist" % pth)
    rows.append([tex(claim), item, "\\ref{%s}" % lab,
                 " \\newline ".join("\\path{%s}" % pth for pth in paths)])
longtable("map", "@{}p{2.0in}p{0.75in}p{0.35in}p{2.15in}@{}",
          ["Claim", "Main text", "App.", "Result file (under \\texttt{values\\_study/})"], rows,
          "Map of evidence: each claim of the main text, the main-text item and section where it is made, the "
          "appendix section that documents it, and the result files it rests on. Main-text sections are numbered as "
          "in the paper (4.1 binding demand; 4.2 the four safeguards; 4.3 testable principles with no benchmark; 4.4 "
          "whether the gap is filled elsewhere; 4.5 the pilot; 4.6 how far the labels can be trusted; 5 "
          "implications; 6 limitations).", size=r"\footnotesize", raw_rows=True)

# --- supplementary files (app:supp_files): every table or figure of appendix_v2.tex that appendix_v3.tex leaves out.
V2 = os.path.join(OUT_DIR, "..", "appendix_v2.tex")
V3 = os.path.join(OUT_DIR, "..", "appendix_v3.tex")


def brace(s, i):
    """Return the content of the balanced group that starts at s[i] == '{'."""
    d = 0
    for j in range(i, len(s)):
        d += {"{": 1, "}": -1}.get(s[j], 0)
        if d == 0:
            return s[i + 1:j]
    die("unbalanced braces")


def first_sentence(cap):
    cap = re.sub(r"\\(?:c|C)ref\{[^}]*\}|\\citep?\{[^}]*\}", "", cap)
    cap = re.sub(r"\(\s*\)|\s+\(\s*;?\s*\)", "", cap)
    m = re.match(r"(.+?[a-z0-9\)\}%][.:])(\s|$)", cap)
    s = (m.group(1) if m else cap).rstrip(":.") + "."
    return s if len(s) <= 105 else s[:102].rsplit(" ", 1)[0] + " \\ldots"


if os.path.exists(V3):
    v2, v3 = open(V2).read(), open(V3).read()
    ins = lambda t: re.findall(r"\\input\{tables/([A-Za-z0-9_]+)\}", t)
    figs = lambda t: re.findall(r"\\includegraphics\[[^]]*\]\{figures/([A-Za-z0-9_]+)\.png\}", t)
    kept = set(ins(v3)) | set(figs(v3))
    rows = []
    for n in ins(v2):
        if n in kept:
            continue
        t = open(os.path.join(OUT_DIR, n + ".tex")).read()
        i = t.index("\\caption{") + len("\\caption")
        rows.append(["\\path{tables/%s.tex}" % n, first_sentence(brace(t, i))])
    for n in figs(v2):
        if n in kept:
            continue
        k = v2.index("figures/%s.png" % n)
        i = v2.index("\\caption{", k) + len("\\caption")
        rows.append(["\\path{figures/%s.png}" % n, first_sentence(brace(v2, i))])
    longtable("supp_files", "@{}p{1.5in}p{3.85in}@{}", ["File", "Content"], rows,
              "Tables and figures of the previous appendix that this appendix leaves out. Each is kept in the "
              "repository, under \\texttt{values\\_study/iclr/run\\_po2/latex/}; a table's former label is \\texttt{tab:} "
              "followed by its file name. The result files behind each table are named in the experimental log. "
              "Content: the first sentence of the former caption, shortened.",
              size=r"\scriptsize", raw_rows=True)

print("wrote %d tables to %s:" % (len(MADE), OUT_DIR))
print(" ".join(MADE))
