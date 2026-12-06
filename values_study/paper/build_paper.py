#!/usr/bin/env python3
"""Assemble the report from its section files and render it.

    python3 build_paper.py [--no-pdf] [--no-supplement] [--no-brief]

Reads the sections listed in SECTIONS (Markdown files in this folder), fills the [[KEY]] markers from numbers.json
(written by ../scripts/41_paper_numbers.py from the analysis results), appends the reference list generated from
references.bib, and writes paper.md, paper.html (one self-contained file, figures embedded), paper.docx and, unless
--no-pdf, paper.pdf (printed from the HTML with the pre-installed Chromium). Markers that numbers.json does not
define are listed and left in place, so a missing number is visible in the output and never silently dropped.
A line <!-- TABLE:name#k --> is replaced by the k-th table of tables/name.md (written by ../scripts/42_paper_tables.py).
The supplements (methods in detail, all tables, the codebook) are assembled into supplement.md and rendered the same way,
and a policy brief (brief.md) is cut from the summary, the table of voices and the recommendations.
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SECTIONS = ["00_front.md", "01_introduction.md", "related_work.md", "methods.md", "04_findings.md",
            "05_voices.md", "06_discussion.md", "08_limitations.md", "09_conclusion.md", "10_back.md"]
CSS = """
:root{color-scheme:light dark;--ink:#1b1f24;--muted:#57606a;--rule:#d0d7de;--bg:#fff;--accent:#0b5cad;--soft:#f6f8fa}
@media (prefers-color-scheme:dark){:root{--ink:#e6edf3;--muted:#9da7b3;--rule:#30363d;--bg:#0d1117;--accent:#6cb0ff;--soft:#161b22}}
html{background:var(--bg)}body{font:17px/1.6 Georgia,'Times New Roman',serif;color:var(--ink);max-width:46rem;margin:2.5rem auto;padding:0 1.2rem}
h1,h2,h3,h4{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;line-height:1.25;margin:2.2em 0 .6em}
h1{font-size:1.75rem}h2{font-size:1.3rem}h3{font-size:1.08rem}h4{font-size:1rem}
header h1.title{font-size:2.05rem;margin-top:.5em}p.subtitle{font:1.1rem system-ui,sans-serif;color:var(--muted)}
a{color:var(--accent)}table{border-collapse:collapse;font:14px/1.4 system-ui,sans-serif;margin:1.2em 0;display:block;overflow-x:auto;max-width:100%}
th,td{border-bottom:1px solid var(--rule);padding:.35em .6em;text-align:left;vertical-align:top}th{border-bottom:2px solid var(--ink)}
figure{margin:1.8em 0}figure img,p>img{max-width:100%;height:auto;background:#fff;border-radius:4px}
figcaption{font:14px/1.45 system-ui,sans-serif;color:var(--muted);margin-top:.5em}
blockquote{border-left:3px solid var(--rule);margin:1em 0;padding:.1em 1em;color:var(--muted)}
code{font-size:.88em;background:var(--soft);padding:.1em .3em;border-radius:3px}
nav#TOC{font:14px/1.5 system-ui,sans-serif;background:var(--soft);padding:1em 1.4em;border-radius:6px}nav#TOC ul{padding-left:1.1em;margin:.2em 0}
.box{background:var(--soft);border:1px solid var(--rule);border-radius:6px;padding:.6em 1.2em;margin:1.4em 0}
div.csl-entry{font-size:.92em;margin:.5em 0;padding-left:1.6em;text-indent:-1.6em}
@media print{body{font-size:11pt;max-width:none;margin:0}nav#TOC{display:none}a{color:inherit;text-decoration:none}h1,h2,h3,h4{break-after:avoid}figure{break-inside:avoid}table{display:table;width:100%;break-inside:auto}tr{break-inside:avoid}thead{display:table-header-group}p{orphans:3;widows:3}}
"""


def table_block(name, k):
    """The k-th pipe table (1-based) of tables/<name>.md, without its title and note: the section text supplies those."""
    f = os.path.join(HERE, "tables", name + ".md")
    if not os.path.exists(f): return f"*(table {name} not built yet)*"
    blocks = re.findall(r"((?:^\|.*\n)+)", open(f, encoding="utf8").read() + "\n", flags=re.M)
    return blocks[k - 1].strip() if 0 < k <= len(blocks) else f"*(table {name}#{k} missing)*"


def render(md, stem, toc_depth=2, toc=True):
    """Markdown file to HTML (self-contained), DOCX and PDF."""
    meta = ["--metadata", "nocite=@*", "--bibliography", os.path.join(HERE, "references.bib"), "--citeproc", "--resource-path", HERE]
    html = os.path.join(HERE, stem + ".html")
    fmt = "markdown+pipe_tables+implicit_figures"
    subprocess.run(["pandoc", md, "-f", fmt, "-o", html, "--standalone", "--embed-resources"] + (["--toc", f"--toc-depth={toc_depth}"] if toc else []) + [
                    "--css", os.path.join(HERE, "paper.css"), "--metadata", "lang=en"] + meta, check=True, cwd=HERE)
    subprocess.run(["pandoc", md, "-f", fmt, "-o", os.path.join(HERE, stem + ".docx")] + meta, check=True, cwd=HERE)
    if "--no-pdf" not in sys.argv:
        js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
              f"await p.goto('file://{html}');await p.emulateMedia({{media:'print',colorScheme:'light'}});"
              f"await p.pdf({{path:'{os.path.join(HERE, stem + '.pdf')}',format:'A4',margin:{{top:'22mm',bottom:'22mm',left:'20mm',right:'20mm'}},printBackground:true}});await b.close()}})()")
        subprocess.run(["node", "-e", js], check=True, cwd=HERE)


def supplement(fill):
    """Supplements A (methods), B (tables) and C (codebook) in one document."""
    parts = []
    f = os.path.join(HERE, "supplement_methods.md")
    if os.path.exists(f): parts.append(open(f, encoding="utf8").read().strip())
    f = os.path.join(HERE, "tables", "ALL_TABLES.md")
    if os.path.exists(f):
        t = open(f, encoding="utf8").read()
        t = re.sub(r"^# .*$", "# Supplement B: tables of results\n\nTables B1 to B16 follow the order of Sections 4 and 5; Tables S1 to S7 "
                   "give every principle, group and trend. Shares are of sources that express at least one principle unless a note says "
                   "otherwise.", t, count=1, flags=re.M)
        t = re.sub(r"^## [ts](\d+)_(.*?)\.md$", lambda m: "## " + m.group(2).replace("_", " ").capitalize(), t, flags=re.M)
        t = re.sub(r"^\*\*Table (\d)", r"**Table B\1", t, flags=re.M)
        parts.append(t.strip())
    f = os.path.join(HERE, "supplement_codebook.md")
    if os.path.exists(f): parts.append(open(f, encoding="utf8").read().strip())
    if not parts: return
    head = ("---\ntitle: \"Many voices, one machine: supplementary materials\"\nsubtitle: \"Methods in detail, tables of results and the codebook\"\n---\n\n")
    text = re.sub(r"\[\[([A-Z0-9_]+)\]\]", fill, "\n\n".join(parts))
    md = os.path.join(HERE, "supplement.md"); open(md, "w", encoding="utf8").write(head + text + "\n")
    render(md, "supplement", toc_depth=2)
    print(f"supplement.md: {len(re.findall(chr(92) + 'w+', text)):,} words")


def brief(fill):
    """A policy brief cut from the report: the summary for decision-makers, one figure, what each voice brings and the recommendations."""
    rd = lambda f: open(os.path.join(HERE, f), encoding="utf8").read()
    front, disc = rd("00_front.md"), rd("06_discussion.md")
    summary = front.split("# Summary for decision-makers", 1)[1].strip()
    summary = summary.replace("Section 6.5 gives eighteen recommendations. The five that matter most:", "The five recommendations that matter most (all eighteen follow below):")
    voices = disc.split("## 6.4 What each voice can contribute", 1)[1].split("## 6.5 Recommendations", 1)[0].strip()
    voices = voices.replace("Table 7 turns the comparison into a working list.", "The table turns the comparison into a working list.").replace("**Table 7.**", "**Table.**")
    recs = disc.split("## 6.5 Recommendations", 1)[1].split("## 6.6", 1)[0].strip()
    recs = recs.replace("Tables 6 and 7 can serve as a checklist: for each thread", "the table above can serve as a checklist: for each voice")
    fig = ("![**Figure.** Share of sources that state at least one principle of each family, in sources on physical AI and in sources on AI "
           "in general. Sources that state at least one principle.](figures/fig01_families_physical_vs_general.png)")
    head = ("---\ntitle: \"Many voices, one machine\"\nsubtitle: \"Policy brief: the values and principles in the governance of physical AI, and who brings them\"\n"
            "author: \"Centre for Enterprise Innovation (CEI) AI Robotics project, with Claude Code\"\n"
            "date: \"December 2026. Brief of a working paper that has not been peer reviewed.\"\n---\n\n")
    body = "\n\n".join([summary.split("**What to do.**")[0].strip(), fig, "**What to do.**" + summary.split("**What to do.**", 1)[1],
                         "# What each voice can contribute", voices, "# Recommendations", recs,
                         "# About this brief", "This brief is cut from the report *Many voices, one machine: a corpus-scale map of the values and principles in "
                         "the governance of physical AI*, which gives the methods, every table and figure, the limitations and the references. Percentages describe the corpus as language models read it; validation by human coders is prepared "
                         "and not yet done."])
    for a, b in (("This report does so, and asks", "The report behind this brief does so, and asks"),          # the brief stands alone
                 ("Section 5 describes nine such ideas", "The report describes nine such ideas"),
                 ("(Section 3.7, Supplement B)", "(Section 3.7 and Supplement B of the report)"),
                 ("(Section 4.12)", "(Section 4.12 of the report)"), ("Section 8 lists the limitations.", "Section 8 of the report lists the limitations."),
                 ("Based on Sections 4.3 and 5.", "Based on Sections 4.3 and 5 of the report."),
                 ("the thin places listed in Section 6.2", "the thin places listed in Section 6.2 of the report")):
        if a not in body: print("  brief: phrase not found:", a)
        body = body.replace(a, b)
    body = re.sub(r"\[\[([A-Z0-9_]+)\]\]", fill, body)
    md = os.path.join(HERE, "brief.md"); open(md, "w", encoding="utf8").write(head + body + "\n")
    render(md, "brief", toc=False)
    print(f"brief.md: {len(re.findall(chr(92) + 'w+', body)):,} words")


def main():
    numbers = {}
    p = os.path.join(HERE, "numbers.json")
    if os.path.exists(p): numbers = json.load(open(p))
    parts, missing_files = [], []
    for s in SECTIONS:
        f = os.path.join(HERE, s)
        if not os.path.exists(f): missing_files.append(s); continue
        t = open(f, encoding="utf8").read()
        if s == "related_work.md": t = t.split("\n---\n")[0]          # drop the unverified reading list at the end
        if s == "methods.md":                                          # the analysis subsection is kept in its own file
            t = t.replace("<!-- ANALYSIS -->", open(os.path.join(HERE, "03b_analysis_methods.md"), encoding="utf8").read().strip())
        parts.append(t.strip())
    text = "\n\n".join(parts)
    unresolved = set()

    def fill(m):
        k = m.group(1)
        if k in numbers: return str(numbers[k])
        unresolved.add(k); return m.group(0)
    text = re.sub(r"<!-- TABLE:([A-Za-z0-9_]+)(?:#(\d+))? -->", lambda m: table_block(m.group(1), int(m.group(2) or 1)), text)
    text = re.sub(r"\[\[([A-Z0-9_]+)\]\]", fill, text)
    text += "\n\n# References\n\n::: {#refs}\n:::\n"
    md = os.path.join(HERE, "paper.md")
    open(md, "w", encoding="utf8").write(text + "\n")
    open(os.path.join(HERE, "paper.css"), "w").write(CSS)
    render(md, "paper")
    if "--no-supplement" not in sys.argv: supplement(fill)
    if "--no-brief" not in sys.argv: brief(fill)
    words = len(re.findall(r"\w+", text))
    print(f"paper.md: {words:,} words; sections missing: {missing_files or 'none'}; markers unresolved: {sorted(unresolved) or 'none'}")
    left = sorted(set(re.findall(r"\[\[(?:UPDATE|NEED)[^\]]*\]\]|\[CITE:[^\]]*\]", text)))
    if left: print("author markers still in the text:\n  " + "\n  ".join(left))


if __name__ == "__main__":
    main()
