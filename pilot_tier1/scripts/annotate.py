#!/usr/bin/env python3
"""Tier 1 pilot: annotate the sources in pilot_tier1/sample.csv with the Tier 1 codebook and schema through the Claude Code CLI.
Usage: python3 -I annotate.py <drive_dir> [--model claude-sonnet-5-5] [--workers 8] [--out pilot_tier1/annotations_v2] [--codebook pilot_tier1/codebook_tier1.md]
Text cleaning and the excerpt policy are the same as the earlier study's (scripts/04_annotate.py, policy v2, blind,
head 100000, mid 6000, tail 4000). Model inputs are stored under <out>/_inputs/, which git ignores."""
import os, re, sys, csv, json, time, gzip, hashlib, argparse, subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap = argparse.ArgumentParser(); ap.add_argument("drive_dir"); ap.add_argument("--model", default="claude-sonnet-5-5")
ap.add_argument("--workers", type=int, default=8); ap.add_argument("--out", default="pilot_tier1/annotations_v2"); ap.add_argument("--codebook", default="pilot_tier1/codebook_tier1.md")
ap.add_argument("--head", type=int, default=100000); ap.add_argument("--mid", type=int, default=6000); ap.add_argument("--tail", type=int, default=4000)
a = ap.parse_args()
OUT = os.path.join(REPO, a.out); INP = os.path.join(OUT, "_inputs"); os.makedirs(INP, exist_ok=True)
codebook = open(os.path.join(REPO, a.codebook)).read()
schema = open(os.path.join(REPO, "pilot_tier1/schema_tier1.json")).read()
SYSTEM = ("You are an expert annotator for a research database on the governance of AI and physical AI (robots, autonomous vehicles, drones), "
          "combining AI-governance, legal and data-science expertise. Follow the codebook exactly. Output only the JSON object required by the schema.\n\n" + codebook)
prompt_hash = hashlib.sha256((SYSTEM + schema).encode()).hexdigest()[:12]
policy = f"tier1-pilot|v2-clean|head={a.head}|mid={a.mid}|tail={a.tail}|blind=True"
CJK = re.compile(r"[぀-ヿ㐀-鿿가-힯]")
def clean_text(t):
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
MOJI = re.compile(r"[\u00c2-\u00ef][\u0080-\u00bf]")
def fix_mojibake(t):
    """Repair UTF-8 text that was decoded as Latin-1 before it was saved (the team's 'garbled text' sources).
    Bytes lost in that step (a non-breaking space or NEL turned into a space) become U+FFFD."""
    if len(MOJI.findall(t)) < 50: return t, False
    b = bytearray()
    for ch in t:
        o = ord(ch); b += bytes([o]) if o < 256 else ch.encode("utf8")
    return b.decode("utf8", errors="replace"), True
def excerpt(path):
    t, fixed = fix_mojibake(open(path, encoding="utf8", errors="replace").read().replace("\x00", ""))
    excerpt.fixed = fixed
    t = clean_text(t)
    if len(t) <= a.head + a.mid + a.tail + 500: return t, len(t), False
    m = len(t) // 2
    return t[:a.head] + "\n\n[... middle of document ...]\n\n" + t[m:m + a.mid] + "\n\n[... end of document ...]\n\n" + t[-a.tail:], len(t), True
def call(inp):
    cmd = ["claude", "-p", "--no-session-persistence", "--model", a.model, "--tools", "", "--system-prompt", SYSTEM, "--json-schema", schema, "--output-format", "json"]
    r = subprocess.run(cmd, input=inp, capture_output=True, text=True, timeout=900)
    try: j = json.loads(r.stdout)
    except Exception: return None, {"error": "non-json stdout", "stdout": r.stdout[:300], "stderr": r.stderr[:300]}
    so = j.get("structured_output")
    if so is None and isinstance(j.get("result"), str):
        try: so = json.loads(j["result"])
        except Exception: so = None
    u = j.get("usage", {})
    return so, {"is_error": j.get("is_error"), "cost_usd": j.get("total_cost_usd"), "in": u.get("input_tokens"), "out": u.get("output_tokens"),
                "cache_read": u.get("cache_read_input_tokens"), "cache_create": u.get("cache_creation_input_tokens"), "api_ms": j.get("duration_api_ms")}
def work(row):
    path = os.path.join(OUT, row["pilot_id"] + ".json")
    if os.path.exists(path): return row["pilot_id"], "exists", None
    ex, n, trunc = excerpt(os.path.join(a.drive_dir, row["text_path"]))
    meta = {"source_id": row["pilot_id"], "full_text_chars": n, "excerpt_is_truncated": trunc}
    if excerpt.fixed: meta["note"] = "The saved text had a character-encoding fault and was repaired; some characters are lost (shown as U+FFFD)."
    inp = "METADATA:\n" + json.dumps(meta, indent=1) + "\n\nDOCUMENT TEXT:\n" + ex
    log = None
    for _ in range(2):
        try: so, log = call(inp)
        except subprocess.TimeoutExpired: so, log = None, {"error": "timeout"}
        if so:
            json.dump({"pilot_id": row["pilot_id"], "dataset_id": row["dataset_id"], "model": a.model, "codebook": os.path.basename(a.codebook), "prompt_hash": prompt_hash, "policy": policy,
                       "annotated_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "full_text_chars": n, "excerpt_is_truncated": trunc, "encoding_repaired": excerpt.fixed, "usage": log, "annotation": so},
                      open(path, "w"), ensure_ascii=False, indent=1)
            with gzip.open(os.path.join(INP, row["pilot_id"] + ".txt.gz"), "wt", encoding="utf8") as gz: gz.write(inp)
            return row["pilot_id"], "ok", log
        time.sleep(3)
    with open(os.path.join(OUT, "_failures.jsonl"), "a") as fh: fh.write(json.dumps({"pilot_id": row["pilot_id"], **(log or {})}) + "\n")
    return row["pilot_id"], "failed", log
rows = list(csv.DictReader(open(os.path.join(REPO, "pilot_tier1/sample.csv"), encoding="utf-8")))
print(f"model={a.model} prompt_hash={prompt_hash} sources={len(rows)}", flush=True)
t0 = time.time(); cost = 0.0; done = 0
with ThreadPoolExecutor(a.workers) as ex:
    for f in as_completed([ex.submit(work, r) for r in rows]):
        pid, st, log = f.result(); done += 1
        if log and log.get("cost_usd"): cost += log["cost_usd"]
        print(f"[{done}/{len(rows)}] {pid} {st} cost=${cost:.2f} {time.time()-t0:.0f}s", flush=True)
print(f"finished: cost=${cost:.2f} wall={time.time()-t0:.0f}s")
