"""Ask Jev Router two questions about every collected source:
  1. Is it a governance document (does it itself govern or prescribe)?
  2. Is it about artificial intelligence?

Basis for each link:
  - "page text": the re-fetched page, when it opened and Jev judged it the listed
    document or its own page (link match yes, partial or unsure);
  - "team's saved copy": the team's saved text, when the link fails now and Jev judged
    that copy the same way;
  - "listing only": otherwise, the spreadsheet's title, issuer and type alone.

Usage: python3 -I jev_classify.py <All_Collected.xlsx> <jev_link_results_with_recovery.xlsx>
                                  <fetch_dir> [--workers 16] [--limit N] [--sample-seed S]
                                  [--max-usd 40] [--out classify.jsonl] [--only-passing]
                                  [--task governance_ai|physical_ai]
--task physical_ai asks instead how much the source is about physical AI (the Tier 1
codebook's relevance levels), adding the passages around robot, drone and vehicle words
found anywhere in the text.
Reads texts from <fetch_dir>/texts/ and <fetch_dir>/saved/; appends to
<fetch_dir>/<out>, so a rerun resumes.
"""
import argparse, gzip, hashlib, json, os, random, re, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import requests

URL = "https://openrouter.ai/api/v1/chat/completions"
PROMPT_VERSION = {"governance_ai": "jev-classify-v1", "physical_ai": "jev-physical-ai-v1"}

SYSTEM = """You classify sources in a database of AI-governance material. For one source \
you get its listing (title, issuer or country, type) and, when available, an excerpt of its text.

1. governance_document: does the source itself govern or prescribe?
   - "yes": it is an instrument that sets rules, policy or commitments: a law, regulation, \
decree, bill or draft law, treaty, court decision, national or sector strategy or policy, \
action plan, official guideline, code of practice, principles or ethics framework adopted by \
an organisation, recommendation by an official body, technical standard, procurement or \
licensing rule, or a government page that reproduces such an instrument's content.
   - "no": it writes about governance without itself governing: a research paper, book, \
report, analysis, commentary, news story or press release about an instrument, speech, event \
page, organisation profile, product page, or an unrelated page.
   - "unclear": the information is not enough to tell.
   governance_kind: law_or_regulation | bill_or_draft | treaty_or_international | \
strategy_or_policy | guideline_code_or_principles | standard | court_decision | \
consultation | other_instrument | not_governance | unclear

2. about_ai: is artificial intelligence a topic of the source?
   AI includes machine learning, algorithms and automated decision-making, generative AI and \
chatbots, computer vision and biometrics, and "intelligent" or "autonomous" systems described \
as using AI.
   - "yes": AI is the main topic, or one of the main topics.
   - "partly": AI is discussed substantively (a section, several provisions or at least a \
full paragraph) but is not a main topic.
   - "no": AI is absent or only mentioned in passing.
   autonomous_systems: "yes" if the source is substantively about robots, drones or unmanned \
aircraft, automated or self-driving vehicles, autonomous vessels or weapons, or other machines \
that sense and act in the physical world, whether or not it calls them AI; otherwise "no".

If only the listing is given, judge from it and lower your confidence.
Answer with JSON only:
{"governance_document": "yes|no|unclear", "governance_kind": "<one value>",
 "governance_reason": "<15 words or fewer>",
 "about_ai": "yes|partly|no", "autonomous_systems": "yes|no",
 "ai_reason": "<15 words or fewer>", "confidence": "high|medium|low"}"""

SYSTEM_PHYSICAL = """You classify sources in a database of AI-governance material. For one source \
you get its listing, an excerpt of its text (start, middle and end), and the passages around every \
mention of robots, drones, autonomous vehicles and similar machines found anywhere in the text, with \
a count of such mentions.

Physical AI means robots, autonomous or automated vehicles, drones and unmanned aircraft, autonomous \
vessels, autonomous weapons, exoskeletons and other machines that sense and act in the physical \
world. Autonomous or remotely piloted vehicles, aircraft and weapons count even when the text does \
not say "AI". Software called a "robot" (chatbots, RPA, trading bots, robo-advisors, web crawlers) \
is NOT physical AI.

physical_ai_relevance: how much of the source is about physical AI?
- "central": physical AI is the main subject; most of the text is about it. Examples: a drone \
regulation; a standard on care robots; a paper on the ethics of care robots; an autonomous-vehicle law.
- "relevant": one of several substantial themes: a dedicated section, chapter or article, several \
provisions, or at least a full paragraph of discussion. Examples: a national AI strategy with a \
section on robotics or autonomous vehicles; an AI act with articles on machinery or vehicles.
- "passing": only as an example, in a list, or in one or two sentences, not discussed. Example: a \
strategy that lists "robotics" among priority technologies without saying more.
- "irrelevant": no physical AI at all, or only software "robots".
Test: delete every passage about physical AI. If the source is still essentially the same, choose \
passing or irrelevant; if a section or main argument is gone, relevant; if little is left, central.

main_type (only for central or relevant, else "none"): industrial_robot | service_or_care_robot | \
humanoid | surgical_or_medical_robot | road_vehicle | drone | maritime_or_rail | farm_robot | \
autonomous_weapon | exoskeleton_or_prosthetic | space_or_extreme | robots_in_general | other | none
embodiment: physical | software_only | mixed | none
Answer with JSON only:
{"physical_ai_relevance": "central|relevant|passing|irrelevant", "main_type": "<one value>",
 "embodiment": "physical|software_only|mixed|none", "physical_ai_reason": "<20 words or fewer>",
 "confidence": "high|medium|low"}"""

PHYS = re.compile(
    r"robot|drone|unmanned|uncrewed|uav\b|uas\b|rpas\b|self-driving|driverless|autonomous (vehicle|car|"
    r"driving|ship|vessel|weapon|system|machine)|automated (vehicle|driving)|humanoid|exoskeleton|cobot|"
    r"lethal autonomous|remotely piloted|véhicule autonome|vehículo autónomo|veículo autônomo|"
    r"aeronave no tripulada|aeronave não tripulada|roboter|autonomes fahren|selbstfahrend|"
    r"ロボット|自動運転|ドローン|机器人|无人机|自动驾驶|智能网联汽车|로봇|드론|자율주행|"
    r"робот|беспилот|روبوت|طائرة بدون طيار|רובוט|רחפן", re.I)

def phys_passages(txt, n_max=8, width=60):
    w = txt.split()
    hits = [i for i, t in enumerate(w) if PHYS.search(t) or
            (i + 1 < len(w) and PHYS.search(t + " " + w[i + 1]))]
    out, last_end = [], -1
    for i in hits:
        if i <= last_end:
            continue
        a, b = max(0, i - width // 2), min(len(w), i + width // 2)
        out.append(" ".join(w[a:b]))
        last_end = b
        if len(out) >= n_max:
            break
    return len(hits), out

def norm(u):
    return re.sub(r"^https?://(www\.)?", "", str(u).strip().lower()).rstrip("/")

def key(u):
    return hashlib.sha1(norm(u).encode()).hexdigest()[:16]

def excerpt(txt, head=1200, mid=200, tail=300):
    w = txt.split()
    if len(w) <= head + mid + tail:
        return " ".join(w)
    m = len(w) // 2
    return (" ".join(w[:head]) + "\n[...]\n" + " ".join(w[m - mid // 2:m + mid // 2])
            + "\n[...]\n" + " ".join(w[-tail:]))

def parse(content):
    s = re.sub(r"^```(?:json)?|```$", "", content.strip(), flags=re.M).strip()
    return json.loads(s[s.find("{"):s.rfind("}") + 1])

def ask(model, user, headers, system=SYSTEM):
    body = {"model": model, "messages": [{"role": "system", "content": system},
                                         {"role": "user", "content": user}],
            "response_format": {"type": "json_object"}, "max_tokens": 4000,
            "usage": {"include": True}}
    last = None
    for attempt in range(5):
        try:
            r = requests.post(URL, headers=headers, json=body, timeout=180)
            if r.status_code in (429, 500, 502, 503, 504):
                last = f"HTTP {r.status_code}: {r.text[:200]}"; time.sleep(2 ** attempt * 3); continue
            d = r.json()
            if "error" in d:
                last = json.dumps(d["error"])[:300]; time.sleep(2 ** attempt * 3); continue
            u = d.get("usage") or {}
            return {"answer": parse(d["choices"][0]["message"]["content"] or ""), "model": d.get("model"),
                    "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
                    "cost": u.get("cost") or 0.0}
        except Exception as e:  # noqa: BLE001
            last = type(e).__name__ + ": " + str(e)[:200]; time.sleep(2 ** attempt * 3)
    return {"error": last}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx"); ap.add_argument("results"); ap.add_argument("fetch_dir")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--sample-seed", type=int)
    ap.add_argument("--max-usd", type=float, default=40.0)
    ap.add_argument("--model", default="typesafe/jev-router")
    ap.add_argument("--out", default="classify.jsonl")
    ap.add_argument("--task", choices=["governance_ai", "physical_ai"], default="governance_ai")
    ap.add_argument("--only-passing", action="store_true",
                    help="only sources that pass both filters (accurate link and full text, "
                         "counting the team's saved copies)")
    a = ap.parse_args()
    headers = {"Content-Type": "application/json",
               "Authorization": "Bearer " + os.environ.get("OPENROUTER_API_KEY", "proxy-adds-key")}

    A = pd.read_excel(a.xlsx, "All collected")
    A["n"] = A.Link.map(norm)
    first = A.drop_duplicates("n").set_index("n")
    R = pd.read_excel(a.results)
    ok = ("yes", "partial", "unsure")
    items = []
    if a.only_passing:
        R = R[R["Passes filter 2, with recovery"].astype(bool)]
    for _, r in R.iterrows():
        k = key(r.Link)
        fetched_ok = (r["Fetch result"] == "opened: readable text" and r["Jev page kind"] != "error_or_blocked"
                      and r["Jev: link matches"] in ok)
        saved_ok = r["Saved text, Jev: link matches"] in ok
        if fetched_ok:
            basis, path = "page text", os.path.join(a.fetch_dir, "texts", k + ".txt.gz")
        elif saved_ok:
            basis, path = "team's saved copy", os.path.join(a.fetch_dir, "saved", k + ".txt.gz")
        else:
            basis, path = "listing only", None
        items.append((k, r.Link, basis, path))

    out_path = os.path.join(a.fetch_dir, a.out)
    done, spent = set(), 0.0
    if os.path.exists(out_path):
        with open(out_path) as f:
            for l in f:
                try:
                    x = json.loads(l)
                except json.JSONDecodeError:  # a line cut off when a run was stopped
                    continue
                if "answer" in x:
                    done.add(x["key"])
                spent += x.get("cost") or 0.0
    todo = [i for i in items if i[0] not in done]
    if a.sample_seed is not None:
        random.Random(a.sample_seed).shuffle(todo)
    if a.limit:
        todo = todo[:a.limit]
    print(f"{len(items)} links, {len(done)} done (${spent:.2f}), {len(todo)} to classify", flush=True)

    stop = threading.Event()

    def work(item):
        if stop.is_set():
            return None
        k, link, basis, path = item
        L = first.loc[norm(link)]
        user = (f"LISTING\nTitle: {L['Title']}\nIssuer or country: {L['Country or body']}\n"
                f"Type (as the team recorded it): {L['Type']}\nLink: {link}\n")
        if path:
            with gzip.open(path, "rt", encoding="utf8") as f:
                txt = f.read()
            user += f"\nTEXT ({basis}, {len(txt.split())} words; start, middle and end):\n{excerpt(txt)}"
            if a.task == "physical_ai":
                n_hits, ps = phys_passages(txt)
                user += (f"\n\nMENTIONS OF ROBOTS, DRONES, AUTONOMOUS VEHICLES AND SIMILAR: {n_hits} in the "
                         f"whole text." + ("".join(f"\n[{i + 1}] ...{p}..." for i, p in enumerate(ps))
                                           if ps else " None found."))
        else:
            user += "\n(No usable text: judge from the listing only.)"
        res = ask(a.model, user, headers, SYSTEM_PHYSICAL if a.task == "physical_ai" else SYSTEM)
        res.update(key=k, link=link, basis=basis, prompt_version=PROMPT_VERSION[a.task])
        return res

    n = 0
    with open(out_path, "a") as out, ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(work, i) for i in todo]
        for fu in as_completed(futs):
            res = fu.result()
            if res is None:
                continue
            out.write(json.dumps(res, ensure_ascii=False) + "\n"); out.flush()
            spent += res.get("cost") or 0.0
            n += 1
            if n % 500 == 0:
                print(f"{n}/{len(todo)} classified, ${spent:.2f} spent", flush=True)
            if spent >= a.max_usd and not stop.is_set():
                print(f"stopping: spend ${spent:.2f} reached --max-usd {a.max_usd}", flush=True)
                stop.set()
                for f2 in futs:
                    f2.cancel()
    print(f"done: {n} classified this run, ${spent:.2f} spent in total", flush=True)

if __name__ == "__main__":
    main()
