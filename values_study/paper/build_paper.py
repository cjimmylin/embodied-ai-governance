#!/usr/bin/env python3
"""Assemble the report from its section files and render it.

    python3 build_paper.py [--no-pdf]

Reads the sections listed in SECTIONS (Markdown files in this folder), fills the [[KEY]] markers from numbers.json
(written by ../scripts/41_paper_numbers.py from the analysis results), appends the reference list generated from
references.bib, and writes paper.md, paper.html (one self-contained file, figures embedded), paper.docx and, unless
--no-pdf, paper.pdf (printed from the HTML with the pre-installed Chromium). Markers that numbers.json does not
define are listed and left in place, so a missing number is visible in the output and never silently dropped.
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
@media print{body{font-size:11pt;max-width:none;margin:0}nav#TOC{display:none}a{color:inherit;text-decoration:none}h1,h2,h3{break-after:avoid}figure,table{break-inside:avoid}}
"""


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
    text = re.sub(r"\[\[([A-Z0-9_]+)\]\]", fill, text)
    text += "\n\n# References\n\n::: {#refs}\n:::\n"
    md = os.path.join(HERE, "paper.md")
    open(md, "w", encoding="utf8").write(text + "\n")
    open(os.path.join(HERE, "paper.css"), "w").write(CSS)
    meta = ["--metadata", "nocite=@*", "--bibliography", os.path.join(HERE, "references.bib"), "--citeproc", "--resource-path", HERE]
    html = os.path.join(HERE, "paper.html")
    subprocess.run(["pandoc", md, "-f", "markdown+pipe_tables+implicit_figures", "-o", html, "--standalone", "--embed-resources", "--toc",
                    "--toc-depth=2", "--css", os.path.join(HERE, "paper.css"), "--metadata", "lang=en"] + meta, check=True, cwd=HERE)
    subprocess.run(["pandoc", md, "-f", "markdown+pipe_tables+implicit_figures", "-o", os.path.join(HERE, "paper.docx")] + meta, check=True, cwd=HERE)
    if "--no-pdf" not in sys.argv:
        js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
              f"await p.goto('file://{html}');await p.emulateMedia({{media:'print',colorScheme:'light'}});"
              f"await p.pdf({{path:'{os.path.join(HERE, 'paper.pdf')}',format:'A4',margin:{{top:'22mm',bottom:'22mm',left:'20mm',right:'20mm'}},printBackground:true}});await b.close()}})()")
        subprocess.run(["node", "-e", js], check=True, cwd=HERE)
    words = len(re.findall(r"\w+", text))
    print(f"paper.md: {words:,} words; sections missing: {missing_files or 'none'}; markers unresolved: {sorted(unresolved) or 'none'}")
    left = sorted(set(re.findall(r"\[\[(?:UPDATE|NEED)[^\]]*\]\]|\[CITE:[^\]]*\]", text)))
    if left: print("author markers still in the text:\n  " + "\n  ".join(left))


if __name__ == "__main__":
    main()
