"""Shared paths and helpers for the governance-to-evaluation coverage audit.

- cached_call(): one structured model call through `claude -p` (see ../../scripts/llm.py), cached on disk under
  WORK/cache/<model>/<sha256 of model+system+schema+input>.json, so a rerun costs nothing.
- polite_get(): HTTP GET with a generic User-Agent, at least 3 s between requests (process-wide), back-off on errors.
"""
import hashlib, json, os, random, subprocess, sys, threading, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.dirname(HERE)                     # values_study/benchmark_audit
VS = os.path.dirname(AUDIT)                       # values_study
DATA = os.path.join(AUDIT, "data"); RES = os.path.join(AUDIT, "results")
WORK = "/home/user/work/benchaudit"               # raw responses, abstracts, texts, caches, logs (never committed)
for d in (DATA, RES, WORK, os.path.join(WORK, "cache"), os.path.join(WORK, "raw"), os.path.join(WORK, "texts"), os.path.join(WORK, "logs")):
    os.makedirs(d, exist_ok=True)

HAIKU, SONNET, OPUS = "claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"
UA = "research-script/1.0"

def load_codebook():
    return json.load(open(os.path.join(VS, "codebook_unified.json")))

# ---------------------------------------------------------------- model calls
_pause = [0.0]; _lock = threading.Lock()

def _one_call(model, system, schema, inp, timeout):
    cmd = ["claude", "-p", "--no-session-persistence", "--model", model, "--tools", "", "--system-prompt", system,
           "--json-schema", schema, "--output-format", "json"]
    r = subprocess.run(cmd, input=inp, capture_output=True, text=True, timeout=timeout)
    try: j = json.loads(r.stdout)
    except Exception: return None, {"error": "non-json stdout", "stdout": r.stdout[:300], "stderr": r.stderr[:300]}
    so = j.get("structured_output")
    if so is None and isinstance(j.get("result"), str):
        try: so = json.loads(j["result"])
        except Exception: so = None
    u = j.get("usage", {})
    log = {"is_error": j.get("is_error"), "cost_usd": j.get("total_cost_usd"), "in": u.get("input_tokens"),
           "out": u.get("output_tokens"), "cache_read": u.get("cache_read_input_tokens")}
    if so is None: log["result"] = str(j.get("result"))[:300]
    return so, log

def cached_call(model, system, schema, inp, tag="", timeout=900, tries=6):
    """Return structured output (dict) or None. Cached by input hash; usage-limit messages pause every worker."""
    schema = schema if isinstance(schema, str) else json.dumps(schema, sort_keys=True)
    h = hashlib.sha256("\x1e".join([model, system, schema, inp]).encode()).hexdigest()
    d = os.path.join(WORK, "cache", model); os.makedirs(d, exist_ok=True)
    path = os.path.join(d, h + ".json")
    if os.path.exists(path):
        return json.load(open(path))["output"]
    log = None
    for attempt in range(tries):
        while time.time() < _pause[0]: time.sleep(5)
        try: so, log = _one_call(model, system, schema, inp, timeout)
        except subprocess.TimeoutExpired: so, log = None, {"error": "timeout"}
        if so is not None:
            json.dump({"model": model, "tag": tag, "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "usage": log, "output": so},
                      open(path + ".tmp", "w"), ensure_ascii=False)
            os.replace(path + ".tmp", path)
            return so
        msg = json.dumps(log or {}).lower()
        if any(w in msg for w in ("limit", "overloaded", "429", "529", "rate")):
            with _lock: _pause[0] = max(_pause[0], time.time() + min(900, 60 * 2 ** attempt))
            print(f"  usage/overload message, pausing: {msg[:160]}", file=sys.stderr, flush=True)
        else:
            time.sleep(3 + random.random() * 5)
    with _lock, open(os.path.join(WORK, "logs", "failures.jsonl"), "a") as fh:
        fh.write(json.dumps({"model": model, "tag": tag, "hash": h, **(log or {})}) + "\n")
    return None

# ---------------------------------------------------------------- polite HTTP
_last = [0.0]; _hlock = threading.Lock()

def polite_get(url, min_gap=3.1, tries=5, timeout=90):
    """GET url; returns (status, bytes, content_type). Sleeps so requests are >= min_gap s apart. 404 is returned, not retried."""
    for attempt in range(tries):
        with _hlock:
            wait = _last[0] + min_gap - time.time()
            if wait > 0: time.sleep(wait)
            _last[0] = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read(), r.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            if e.code in (404, 410, 403, 400): return e.code, b"", ""
            time.sleep(min(300, 15 * 2 ** attempt))
        except Exception:
            time.sleep(min(300, 15 * 2 ** attempt))
    return None, b"", ""

# ---------------------------------------------------------------- statistics
def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"), float("nan"))
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / den
    return (max(0.0, c - h), min(1.0, c + h))

def cohen_kappa(a, b):
    import numpy as np
    a = np.asarray(a); b = np.asarray(b); cats = sorted(set(a) | set(b))
    po = (a == b).mean(); pe = sum((a == c).mean() * (b == c).mean() for c in cats)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)

def fleiss_kappa(labels_by_item, cats):
    """labels_by_item: list of lists (one label per rater)."""
    import numpy as np
    M = np.array([[row.count(c) for c in cats] for row in labels_by_item], dtype=float)
    n = M.sum(1)[0]; N = len(M)
    p = M.sum(0) / (N * n); P = ((M * M).sum(1) - n) / (n * (n - 1))
    Pb = P.mean(); Pe = (p * p).sum()
    return (Pb - Pe) / (1 - Pe)
