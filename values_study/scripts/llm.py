"""Small helper: one structured call to a Claude model through the Claude Code command line."""
import json, subprocess, time, random

def call(model, system, schema, inp, timeout=900, tries=4):
    """Return (structured_output or None, log). Retries with back-off on errors and usage limits."""
    log = None
    for attempt in range(tries):
        cmd = ["claude", "-p", "--no-session-persistence", "--model", model, "--tools", "", "--system-prompt", system,
               "--json-schema", schema if isinstance(schema, str) else json.dumps(schema), "--output-format", "json"]
        try:
            r = subprocess.run(cmd, input=inp, capture_output=True, text=True, timeout=timeout)
            j = json.loads(r.stdout)
        except subprocess.TimeoutExpired:
            log = {"error": "timeout"}; continue
        except Exception:
            log = {"error": "non-json stdout"}; time.sleep(5); continue
        so = j.get("structured_output")
        if so is None and isinstance(j.get("result"), str):
            try: so = json.loads(j["result"])
            except Exception: so = None
        u = j.get("usage", {})
        log = {"is_error": j.get("is_error"), "cost_usd": j.get("total_cost_usd"), "in": u.get("input_tokens"), "out": u.get("output_tokens")}
        if so is not None: return so, log
        msg = str(j.get("result", "")).lower(); log["result"] = msg[:200]
        time.sleep(min(900, 60 * 2 ** attempt) if any(w in msg for w in ("limit", "overloaded", "429", "529")) else 3 + random.random() * 5)
    return None, log
