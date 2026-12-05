"""Two-step model check on the re-fetched links, using Jev Router on OpenRouter.

For every distinct link that opened and gave readable text, Jev reads the
spreadsheet's listing (title, issuer or country, type) and an excerpt of the
page, and answers:
  1. link_match: is this page the document the spreadsheet lists?
  2. full_text:  does the page hold the document's full text?
Links that did not open, or gave no readable text, fail step 1 without a call.

Usage:
  python3 -I jev_check.py <All_Collected.xlsx> <fetch_dir> [--workers 16]
                          [--limit N] [--max-usd 60] [--model typesafe/jev-router]

Needs OPENROUTER_API_KEY, or a proxy that adds the key to openrouter.ai.
Writes <fetch_dir>/jev.jsonl (one record per link, appended, so a rerun resumes).
Each record keeps the model that answered and the cost, because the router
can pick a different model for each request.
"""
import argparse, gzip, json, os, re, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import requests

URL = "https://openrouter.ai/api/v1/chat/completions"
PROMPT_VERSION = "jev-linkcheck-v2"

SYSTEM = """You check links in a database of AI-governance sources (laws, regulations, \
policies, strategies, standards, guidelines, reports and research papers).
You get the listing for one source as the database records it, and an excerpt of the \
text that its link returned today. Decide two things.

1. link_match: is the page the document the listing names?
   - "yes": the same document. A translation, another format (PDF or web page) or a \
slightly different title still counts.
   - "partial": the right document's own page, but only part of it (one chapter, an \
abstract or summary page, a press release about that exact document, a publisher page \
for that exact paper).
   - "no": something else: a home page, menu, search or listing page, error page, \
login or cookie wall, bot check, a different document, or an unrelated page.
   - "unsure": the excerpt is not enough to tell.
   Some listing titles are crawler leftovers rather than real titles (a block or error \
notice such as "This Website is Blocked", a file name, "Microsoft Word - ...", "[PDF]", a \
site name alone). Then judge from the issuer, type and link instead, and say "yes" if the \
page is one substantive document that fits them; set listing_title_ok to false.
2. full_text: does the returned text hold the document's full text?
   - "full": the whole document, or nearly all of it.
   - "partial": a substantial part, but clearly cut short or missing sections.
   - "abstract_only": only an abstract, summary, press release or description.
   - "none": no text of the document itself. A home page, menu, hub, topic page, \
organisation profile, listing or search page has no document text, so it is "none" even \
when the listing names that very page.

Judge from the excerpt, the word count and the page title. A full law, policy or paper \
usually runs to thousands of words; a few hundred words is rarely full text unless the \
document itself is short (a short decree, a statement, a one-page notice).
Answer with JSON only, in this form:
{"page_kind": "document|landing_or_menu|listing_or_search|error_or_blocked|other",
 "link_match": "yes|partial|no|unsure", "link_reason": "<15 words or fewer>",
 "listing_title_ok": true|false,
 "full_text": "full|partial|abstract_only|none", "full_text_reason": "<15 words or fewer>",
 "language": "<ISO 639-1 code of the page text>"}"""

def norm(u):
    return re.sub(r"^https?://(www\.)?", "", str(u).strip().lower()).rstrip("/")

def excerpt(txt, head=1200, mid=200, tail=300):
    w = txt.split()
    n = len(w)
    if n <= head + mid + tail:
        return " ".join(w)
    m = n // 2
    return (" ".join(w[:head]) + "\n[...]\n" + " ".join(w[m - mid // 2:m + mid // 2])
            + "\n[...]\n" + " ".join(w[-tail:]))

def parse(content):
    s = content.strip()
    s = re.sub(r"^```(?:json)?|```$", "", s, flags=re.M).strip()
    i, j = s.find("{"), s.rfind("}")
    return json.loads(s[i:j + 1])

def ask(model, listing, rec, txt, headers):
    user = (f"LISTING\nTitle: {listing['Title']}\nIssuer or country: {listing['Country or body']}\n"
            f"Type: {listing['Type']}\nRegion: {listing['Region']}\nLink: {rec['link']}\n\n"
            f"WHAT THE LINK RETURNED\nFinal address: {rec.get('final_url')}\n"
            f"Format: {rec.get('kind')}\nPage title: {rec.get('title') or '(none)'}\n"
            f"Words of text: {rec.get('text_words')}\n\nEXCERPT (start, middle and end):\n"
            f"{excerpt(txt)}")
    body = {"model": model, "messages": [{"role": "system", "content": SYSTEM},
                                         {"role": "user", "content": user}],
            "response_format": {"type": "json_object"}, "max_tokens": 4000,
            "usage": {"include": True}}
    last = None
    for attempt in range(5):
        try:
            r = requests.post(URL, headers=headers, json=body, timeout=180)
            if r.status_code in (429, 500, 502, 503, 504):
                last = f"HTTP {r.status_code}: {r.text[:200]}"
                time.sleep(2 ** attempt * 3); continue
            d = r.json()
            if "error" in d:
                last = json.dumps(d["error"])[:300]
                time.sleep(2 ** attempt * 3); continue
            out = parse(d["choices"][0]["message"]["content"] or "")
            u = d.get("usage") or {}
            return {"answer": out, "model": d.get("model"), "provider": d.get("provider"),
                    "prompt_tokens": u.get("prompt_tokens"),
                    "completion_tokens": u.get("completion_tokens"),
                    "cost": u.get("cost") or 0.0}
        except Exception as e:  # noqa: BLE001
            last = type(e).__name__ + ": " + str(e)[:200]
            time.sleep(2 ** attempt * 3)
    return {"error": last}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx"); ap.add_argument("fetch_dir")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--max-usd", type=float, default=60.0)
    ap.add_argument("--model", default="typesafe/jev-router")
    ap.add_argument("--sample-seed", type=int, help="take a random --limit sample")
    a = ap.parse_args()

    headers = {"Content-Type": "application/json",
               "Authorization": "Bearer " + os.environ.get("OPENROUTER_API_KEY", "proxy-adds-key")}
    df = pd.read_excel(a.xlsx, "All collected")
    df["n"] = df.Link.map(norm)
    first = df.drop_duplicates("n").set_index("n")

    fetched = {}
    with open(os.path.join(a.fetch_dir, "fetch.jsonl")) as f:
        for l in f:
            try:
                r = json.loads(l)
            except json.JSONDecodeError:  # a line still being written
                continue
            fetched[r["key"]] = r
    out_path = os.path.join(a.fetch_dir, "jev.jsonl")
    done = set()
    spent = 0.0
    if os.path.exists(out_path):
        with open(out_path) as f:
            for l in f:
                r = json.loads(l); done.add(r["key"]); spent += r.get("cost") or 0.0

    todo = [r for k, r in fetched.items() if k not in done
            and r.get("status") and r["status"] < 400 and (r.get("text_words") or 0) > 0]
    if a.limit:
        if a.sample_seed is not None:
            import random
            random.Random(a.sample_seed).shuffle(todo)
        todo = todo[:a.limit]
    print(f"{len(fetched)} fetched, {len(done)} already checked (${spent:.2f}), "
          f"{len(todo)} to check", flush=True)

    lock = threading.Lock()
    stop = threading.Event()

    def work(rec):
        if stop.is_set():
            return None
        listing = first.loc[norm(rec["link"])]
        with gzip.open(os.path.join(a.fetch_dir, "texts", rec["key"] + ".txt.gz"), "rt",
                       encoding="utf8") as f:
            txt = f.read()
        res = ask(a.model, listing, rec, txt, headers)
        res.update(key=rec["key"], link=rec["link"], prompt_version=PROMPT_VERSION)
        return res

    n = 0
    with open(out_path, "a") as out, ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(work, r) for r in todo]
        for fu in as_completed(futs):
            res = fu.result()
            if res is None:
                continue
            with lock:
                out.write(json.dumps(res, ensure_ascii=False) + "\n"); out.flush()
                spent += res.get("cost") or 0.0
                n += 1
                if n % 250 == 0:
                    print(f"{n}/{len(todo)} checked, ${spent:.2f} spent", flush=True)
                if spent >= a.max_usd and not stop.is_set():
                    print(f"stopping: spend ${spent:.2f} reached --max-usd {a.max_usd}", flush=True)
                    stop.set()
                    for f2 in futs:
                        f2.cancel()
    print(f"done: {n} checked this run, ${spent:.2f} spent in total", flush=True)

if __name__ == "__main__":
    main()
