#!/usr/bin/env python3
"""Step 3: fetch full text for every paper in data/included.csv.

Tries https://arxiv.org/html/<id> (tags stripped) first, then https://arxiv.org/pdf/<id> through pdftotext; falls back
to title + abstract. Requests >= 3.1 s apart, User-Agent 'research-script/1.0'. Texts go to WORK/texts/<id>.txt
(outside the repository). Resumable. Writes data/text_sources.csv (id, text_source, chars).

Usage: python3 03_fulltext.py
"""
import csv, html, json, os, re, subprocess, sys, tempfile
from html.parser import HTMLParser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, WORK, polite_get

TXT = os.path.join(WORK, "texts"); RAW = os.path.join(WORK, "raw", "fulltext")
os.makedirs(TXT, exist_ok=True); os.makedirs(RAW, exist_ok=True)

class Strip(HTMLParser):
    SKIP = {"script", "style", "nav", "header", "footer", "button", "svg", "annotation", "annotation-xml"}
    BLOCK = {"p", "div", "section", "h1", "h2", "h3", "h4", "h5", "li", "tr", "br", "figcaption", "table", "caption"}
    def __init__(self):
        super().__init__(convert_charrefs=True); self.out = []; self.skip = 0
    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP: self.skip += 1
        elif tag == "math":
            alt = dict(attrs).get("alttext")
            if alt and not self.skip: self.out.append(" " + alt + " ")
            self.skip += 1
        elif tag in self.BLOCK: self.out.append("\n")
    def handle_endtag(self, tag):
        if tag in self.SKIP or tag == "math": self.skip = max(0, self.skip - 1)
        elif tag in self.BLOCK: self.out.append("\n")
    def handle_data(self, d):
        if not self.skip: self.out.append(d)

def html_to_text(b):
    s = b.decode("utf8", errors="replace")
    m = re.search(r"<article[\s\S]*</article>", s)
    if m: s = m.group(0)
    p = Strip(); p.feed(s)
    t = "".join(p.out)
    t = re.sub(r"[ \t\r\f\v]+", " ", t); t = re.sub(r"\n\s*\n+", "\n\n", t)
    return t.strip()

def get_text(aid, title, abstract):
    out = os.path.join(TXT, aid.replace("/", "_") + ".txt"); meta = out + ".json"
    if os.path.exists(meta): return json.load(open(meta))
    src, text = None, ""
    st, body, ct = polite_get(f"https://arxiv.org/html/{aid}")
    if st == 200 and "html" in ct:
        t = html_to_text(body)
        if len(t) > 5000 and "HTML is not available" not in t[:3000]: src, text = "arxiv_html", t
    if not src:
        st, body, ct = polite_get(f"https://arxiv.org/pdf/{aid}")
        if st == 200 and body[:4] == b"%PDF":
            with tempfile.NamedTemporaryFile(suffix=".pdf", dir=RAW, delete=False) as f: f.write(body); pdf = f.name
            try:
                r = subprocess.run(["pdftotext", "-enc", "UTF-8", "-nopgbrk", pdf, "-"], capture_output=True, text=True, timeout=180)
                t = re.sub(r"[ \t]+", " ", r.stdout).strip()
                if len(t) > 5000: src, text = "arxiv_pdf", t
            except Exception: pass
            finally: os.remove(pdf)
    if not src: src, text = "title_abstract", f"{title}\n\n{abstract}"
    open(out, "w").write(text)
    m = {"arxiv_id": aid, "text_source": src, "chars": len(text)}
    json.dump(m, open(meta, "w")); return m

if __name__ == "__main__":
    inc = list(csv.DictReader(open(os.path.join(DATA, "included.csv"))))
    full = {}
    for l in open(os.path.join(WORK, "candidates_full.jsonl")):
        r = json.loads(l); full[r["arxiv_id"]] = r
    pf = os.path.join(WORK, "probe_records.jsonl")
    if os.path.exists(pf):
        for l in open(pf):
            r = json.loads(l); full.setdefault(r["arxiv_id"], r)
    rows = []
    for i, r in enumerate(inc):
        c = full[r["arxiv_id"]]
        m = get_text(r["arxiv_id"], c["title"], c["abstract"]); rows.append(m)
        if (i + 1) % 20 == 0: print(f"{i+1}/{len(inc)}", flush=True)
    with open(os.path.join(DATA, "text_sources.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["arxiv_id", "text_source", "chars"]); w.writeheader(); w.writerows(rows)
    from collections import Counter
    print(Counter(r["text_source"] for r in rows))
