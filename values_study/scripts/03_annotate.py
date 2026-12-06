#!/usr/bin/env python3
"""Read every source in a corpus table with a codebook and a JSON schema, through the Claude Code command line.

Usage: python3 -I 03_annotate.py <corpus.csv> <out_dir> [--model claude-haiku-5-5] [--workers 12]
                                 [--codebook values_study/codebook_pass1.md] [--schema values_study/schema_pass1.json]
                                 [--keys keys.txt] [--limit N] [--minutes M]

One JSON file per source is written to <out_dir>/<key>.json, so a rerun resumes where it stopped. The text sent to
the model is cleaned and, when long, cut to the first 100,000 characters plus 6,000 from the middle and 4,000 from
the end. The model sees the text and the web host only, none of the listing's labels. Outputs hold link-level data:
keep <out_dir> out of the public repository.
"""
import argparse, csv, gzip, hashlib, json, os, random, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlsplit

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap = argparse.ArgumentParser()
ap.add_argument("corpus"); ap.add_argument("out")
ap.add_argument("--model", default="claude-haiku-5-5"); ap.add_argument("--workers", type=int, default=12)
ap.add_argument("--codebook", default="values_study/codebook_pass1.md"); ap.add_argument("--schema", default="values_study/schema_pass1.json")
ap.add_argument("--keys"); ap.add_argument("--limit", type=int); ap.add_argument("--minutes", type=float, default=110)
ap.add_argument("--reverse", action="store_true", help="work through the list from the end, so two runs on the same list do not collide")
ap.add_argument("--head", type=int, default=100000); ap.add_argument("--mid", type=int, default=6000); ap.add_argument("--tail", type=int, default=4000)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
codebook = open(os.path.join(REPO, a.codebook)).read()
schema = open(os.path.join(REPO, a.schema)).read()
SYSTEM = ("You are an expert annotator for a research study of the values and principles in the governance of AI and physical AI "
          "(robots, autonomous vehicles, drones), combining expertise in AI governance, law, ethics and social science. "
          "Follow the codebook exactly. Output only the JSON object required by the schema.\n\n" + codebook)
prompt_hash = hashlib.sha256((SYSTEM + schema).encode()).hexdigest()[:12]
policy = f"v2-clean|head={a.head}|mid={a.mid}|tail={a.tail}|blind+host"
DEADLINE = time.time() + a.minutes * 60
pause_until = [0.0]; lock = threading.Lock()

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
MOJI = re.compile(r"[Â-ï][\u0080-¿]")
def fix_mojibake(t):
    """Repair UTF-8 text that was decoded as Latin-1 before it was saved."""
    if len(MOJI.findall(t)) < 50: return t, False
    b = bytearray()
    for ch in t:
        o = ord(ch); b += bytes([o]) if o < 256 else ch.encode("utf8")
    return b.decode("utf8", errors="replace"), True
def excerpt(path):
    with gzip.open(path, "rt", encoding="utf8", errors="replace") as f:
        t, fixed = fix_mojibake(f.read().replace("\x00", ""))
    t = clean_text(t)
    if len(t) <= a.head + a.mid + a.tail + 500: return t, len(t), False, fixed
    m = len(t) // 2
    return (t[:a.head] + "\n\n[... middle of document ...]\n\n" + t[m:m + a.mid] + "\n\n[... end of document ...]\n\n" + t[-a.tail:]), len(t), True, fixed

def call(inp):
    cmd = ["claude", "-p", "--no-session-persistence", "--model", a.model, "--tools", "", "--system-prompt", SYSTEM,
           "--json-schema", schema, "--output-format", "json"]
    r = subprocess.run(cmd, input=inp, capture_output=True, text=True, timeout=900)
    try: j = json.loads(r.stdout)
    except Exception: return None, {"error": "non-json stdout", "stdout": r.stdout[:300], "stderr": r.stderr[:300]}
    so = j.get("structured_output")
    if so is None and isinstance(j.get("result"), str):
        try: so = json.loads(j["result"])
        except Exception: so = None
    u = j.get("usage", {})
    log = {"is_error": j.get("is_error"), "cost_usd": j.get("total_cost_usd"), "in": u.get("input_tokens"), "out": u.get("output_tokens"),
           "cache_read": u.get("cache_read_input_tokens"), "cache_create": u.get("cache_creation_input_tokens"), "api_ms": j.get("duration_api_ms")}
    if so is None: log["result"] = str(j.get("result"))[:300]
    return so, log

def work(row):
    k = row["key"]; path = os.path.join(a.out, k + ".json")
    if os.path.exists(path): return k, "exists", None
    if not row.get("text_path") or not os.path.exists(row["text_path"]): return k, "no_text", None
    ex, n, trunc, fixed = excerpt(row["text_path"])
    if len(ex.split()) < 30 and len(ex) < 200: return k, "too_short", None
    meta = {"web_host": urlsplit(row["link"]).hostname or "", "full_text_chars": n, "excerpt_is_truncated": trunc}
    if fixed: meta["note"] = "The saved text had a character-encoding fault and was repaired; some characters are lost."
    inp = "METADATA:\n" + json.dumps(meta, indent=1) + "\n\nDOCUMENT TEXT:\n" + ex
    log = None
    for attempt in range(4):
        while time.time() < pause_until[0]: time.sleep(5)
        if time.time() > DEADLINE: return k, "deadline", None
        try: so, log = call(inp)
        except subprocess.TimeoutExpired: so, log = None, {"error": "timeout"}
        if so:
            json.dump({"key": k, "model": a.model, "codebook": os.path.basename(a.codebook), "prompt_hash": prompt_hash, "policy": policy,
                       "annotated_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "full_text_chars": n, "excerpt_is_truncated": trunc,
                       "encoding_repaired": fixed, "usage": log, "annotation": so}, open(path + ".tmp", "w"), ensure_ascii=False, indent=1)
            os.replace(path + ".tmp", path)
            return k, "ok", log
        msg = json.dumps(log or {}).lower()
        if any(w in msg for w in ("limit", "overloaded", "429", "529", "rate")):   # shared pause for every worker
            with lock: pause_until[0] = max(pause_until[0], time.time() + min(900, 60 * 2 ** attempt))
        else:
            time.sleep(3 + random.random() * 5)
    with lock, open(os.path.join(a.out, "_failures.jsonl"), "a") as fh: fh.write(json.dumps({"key": k, **(log or {})}) + "\n")
    return k, "failed", log

rows = list(csv.DictReader(open(a.corpus, encoding="utf-8")))
if a.keys:
    want = {l.strip() for l in open(a.keys) if l.strip()}; rows = [r for r in rows if r["key"] in want]
rows = [r for r in rows if not os.path.exists(os.path.join(a.out, r["key"] + ".json"))]
random.Random(7).shuffle(rows)
if a.reverse: rows.reverse()
if a.limit: rows = rows[:a.limit]
print(f"model={a.model} prompt_hash={prompt_hash} to_do={len(rows)} workers={a.workers}", flush=True)
t0 = time.time(); cost = 0.0; done = 0; tally = {}
with ThreadPoolExecutor(a.workers) as ex:
    for f in as_completed([ex.submit(work, r) for r in rows]):
        k, st, log = f.result(); done += 1; tally[st] = tally.get(st, 0) + 1
        if log and log.get("cost_usd"): cost += log["cost_usd"]
        if done % 50 == 0 or done == len(rows):
            print(f"[{done}/{len(rows)}] {tally} nominal_cost=${cost:.2f} {time.time()-t0:.0f}s", flush=True)
print(f"finished: {tally} nominal_cost=${cost:.2f} wall={time.time()-t0:.0f}s")
