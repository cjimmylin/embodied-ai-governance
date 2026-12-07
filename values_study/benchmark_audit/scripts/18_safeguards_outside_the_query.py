#!/usr/bin/env python3
"""Are the four safeguards untested only because the audit's query required a value term? Two checks (F15, F16).

The four safeguards: P017 operate within defined conditions, P015 fail-safe fallback to a safe state, P029 a human can
take back control, P016 emergency stop.

F15. The random sample of 82 embodied-AI benchmarks found WITHOUT a value term (data/unselected_included.csv), coded
     by two model coders (data/unselected_codes.csv).
  (a) first-reading counts per safeguard (any coder / both coders / central), set beside the 202 of the main audit;
  (b) the second reading of script 17 on every (benchmark, safeguard) pair with a first-reading code: script 17's
      SYSTEM prompt, SCHEMA, material builder and quote check are imported unchanged from 17_safeguard_code_kinds.py;
      both models (SONNET, OPUS from common.py); texts from /home/user/work/benchaudit3/texts;
  (c) model-free term counts exactly as F13 (19_lexical_position.py): the regular expressions below are copied
      verbatim from that script; title, title or abstract, full text, 5 or more times in the full text. Abstracts of
      the 82 are stored (benchaudit3/population_full.jsonl), so no substitute for the abstract is needed.

F16. A fixed list of widely used closed-loop driving, robotics and aerial evaluation suites (NAMED_SUITES below).
  1. Each suite's arXiv id is found through the arXiv API (title search) and confirmed by title similarity; the full
     text is fetched from https://arxiv.org/pdf/<id> and extracted with pymupdf (private, /home/user/work/safeguard_frame).
  2. Membership in the 202 (data/included.csv) and in the 82 (data/unselected_included.csv) by arXiv id; also whether
     the paper was among the harvested candidates of the main query (data/candidates.csv) and inside its date window
     (2022-01-01 to 2026-11-30).
  3. (a) model-free term counts as F13; (b) a model reading with script 17's material builder, but with the block of
     earlier coders' notes replaced by the single line "No earlier coder read this paper for this safeguard." (no
     coder notes exist, so the material has no quote windows; start of text, lexical windows and metric passages as in
     script 17). Prompt: script 17's SYSTEM with ONE change only: a class N ("the paper contains nothing about this
     safeguard") inserted after M and before U; the definitions of T, P, C, M and U are kept verbatim, as is every
     other sentence of the prompt (including the sentence about earlier coders, which here has nothing to refer to).
     The schema's class enum gains N; nothing else in the schema changes. Both models; tag prefix "safeguard_frame:";
     at most 6 parallel calls; quotes verified with script 17's quote_check.

F16c (added after F16b at the coordinator's request; design written here before any F16c call). Full-text reading, so
that the F16 result does not rest on excerpts built around safeguard terms.
  - One call per suite and model (SONNET, OPUS): 32 x 2 = 64 calls, thread pool of at most 6, tag prefix
    "safeguard_frame_full:".
  - Input: title and the paper's text (pymupdf extraction) up to the first 60,000 characters, the reading window of
    the audit's first reading (04_code.py passes the raw text's first 60,000 characters; so does this check). The
    number of suites longer than that and the unread characters are reported.
  - System prompt (SYSTEM_FULL): a one-paragraph task statement; the four safeguards' name, definition, includes and
    excludes from the codebook (as script 17 loads them); script 17's class definitions verbatim (from "Choose exactly
    one class:" to the U line) with N inserted before U exactly as in F16b; one added instruction: "Decide from what
    the benchmark's scenarios and metrics score, not from the words used; a test may be described without the
    safeguard's usual terms."; the return instruction of script 17 applied to each safeguard (quote empty for N).
  - Output: for each of P017, P015, P029, P016 the fields of script 17's schema (class with N added, reason, quote,
    metric, centrality).
  - Quotes verified with script 17's quote_check against the whole extracted text (and, separately, against the
    60,000-character window that was shown).
  - Comparison with F16b per model: agreement on the class per (suite, safeguard) pair; suites whose class changes for
    at least one safeguard.
  Output: data/named_suites_safeguard_kinds_fulltext.csv; results/safeguards_outside_query_fulltext_*.csv.

Outputs (public): data/unselected_safeguard_kinds.csv (F15b), data/named_suites.csv, data/named_suites_safeguard_kinds.csv
(F16b; quotes cut to 300 characters), results/safeguards_outside_query_*.csv. Private: /home/user/work/safeguard_frame
(arXiv API pages, abstracts, PDFs, texts, material, model cache).

Run:  python3 18_safeguards_outside_the_query.py --f15        (F15b model calls; cached)
      python3 18_safeguards_outside_the_query.py --f16        (resolve, fetch, model calls; cached)
      python3 18_safeguards_outside_the_query.py --f16c       (F16c full-text reading; cached)
      python3 18_safeguards_outside_the_query.py --analyse    (tables only, no calls)
"""
import copy, csv, difflib, importlib.util, json, os, re, sys, urllib.parse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_spec = importlib.util.spec_from_file_location("s17", os.path.join(HERE, "17_safeguard_code_kinds.py"))
s17 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(s17)
import common
from common import DATA, RES, SONNET, OPUS, cached_call, polite_get, load_codebook

PRIV = "/home/user/work/safeguard_frame"
for d in ("cache", "logs", "material", "api", "pdf", "texts", "abstracts"):
    os.makedirs(os.path.join(PRIV, d), exist_ok=True)
common.WORK = PRIV                       # cache and failure log of cached_call go under PRIV (s17 import had set its own)
W3 = "/home/user/work/benchaudit3"
PRINCIPLES = ["P017", "P015", "P029", "P016"]
MODELS = (("sonnet", SONNET), ("opus", OPUS))
CLASSES = ["T", "P", "C", "M", "N", "U"]

# ------------------------------------------------------------------ F16 list: FIXED IN ADVANCE
# Fixed before any paper was read, from names that reviewers and the field use for widely used closed-loop driving,
# robotics/embodied and aerial evaluation suites. Not to be changed after seeing results, except to drop an entry whose
# arXiv paper cannot be identified or fetched (each drop is reported). (name, group, expected title used for the arXiv
# title search and the title check, note)
NAMED_SUITES = [
    ("CARLA", "driving", "CARLA: An Open Urban Driving Simulator", "simulator paper"),
    ("TransFuser / Longest6 (stand-in for CARLA Leaderboard 2.0)", "driving",
     "TransFuser: Imitation with Transformer-Based Sensor Fusion for Autonomous Driving",
     "CARLA Leaderboard 2.0 has no citable paper; Bench2Drive and the TransFuser paper (which defines Longest6) stand in"),
    ("nuPlan", "driving", "NuPlan: A closed-loop ML-based planning benchmark for autonomous vehicles", ""),
    ("NAVSIM", "driving", "NAVSIM: Data-Driven Non-Reactive Autonomous Vehicle Simulation and Benchmarking", ""),
    ("Bench2Drive", "driving", "Bench2Drive: Towards Multi-Ability Benchmarking of Closed-Loop End-To-End Autonomous Driving",
     "also stands in for CARLA Leaderboard 2.0"),
    ("Waymax", "driving", "Waymax: An Accelerated, Data-Driven Simulator for Large-Scale Autonomous Driving Research", ""),
    ("Waymo Open Sim Agents Challenge (WOSAC)", "driving", "The Waymo Open Sim Agents Challenge", ""),
    ("SafeBench", "driving", "SafeBench: A Benchmarking Platform for Safety Evaluation of Autonomous Vehicles", "Xu et al."),
    ("nuScenes", "driving", "nuScenes: A multimodal dataset for autonomous driving", ""),
    ("interPlan", "driving", "Can Vehicle Motion Planning Generalize to Realistic Long-tail Scenarios?", "interPlan paper"),
    ("DriveLM", "driving", "DriveLM: Driving with Graph Visual Question Answering", ""),
    ("MetaDrive", "driving", "MetaDrive: Composing Diverse Driving Scenarios for Generalizable Reinforcement Learning", ""),
    ("RLBench", "robotics", "RLBench: The Robot Learning Benchmark & Learning Environment", ""),
    ("Meta-World", "robotics", "Meta-World: A Benchmark and Evaluation for Multi-Task and Meta Reinforcement Learning", ""),
    ("ManiSkill2", "robotics", "ManiSkill2: A Unified Benchmark for Generalizable Manipulation Skills", ""),
    ("LIBERO", "robotics", "LIBERO: Benchmarking Knowledge Transfer for Lifelong Robot Learning", ""),
    ("CALVIN", "robotics", "CALVIN: A Benchmark for Language-Conditioned Policy Learning for Long-Horizon Robot Manipulation Tasks", ""),
    ("BEHAVIOR-1K", "robotics", "BEHAVIOR-1K: A Human-Centered, Embodied AI Benchmark with 1,000 Everyday Activities and Realistic Simulation", ""),
    ("Habitat 2.0", "robotics", "Habitat 2.0: Training Home Assistants to Rearrange their Habitat", ""),
    ("AI2-THOR", "robotics", "AI2-THOR: An Interactive 3D Environment for Visual AI", "AI2-THOR chosen over ProcTHOR"),
    ("RoboCasa", "robotics", "RoboCasa: Large-Scale Simulation of Everyday Tasks for Generalist Robots", ""),
    ("SIMPLER (SimplerEnv)", "robotics", "Evaluating Real-World Robot Manipulation Policies in Simulation", ""),
    ("Safety-Gymnasium", "robotics", "Safety-Gymnasium: A Unified Safe Reinforcement Learning Benchmark", ""),
    ("robosuite", "robotics", "robosuite: A Modular Simulation Framework and Benchmark for Robot Learning", ""),
    ("Open X-Embodiment", "robotics", "Open X-Embodiment: Robotic Learning Datasets and RT-X Models", ""),
    ("ALFRED", "robotics", "ALFRED: A Benchmark for Interpreting Grounded Instructions for Everyday Tasks", ""),
    ("VirtualHome", "robotics", "VirtualHome: Simulating Household Activities via Programs", ""),
    ("iGibson 2.0", "robotics", "iGibson 2.0: Object-Centric Simulation for Robot Learning of Everyday Household Tasks", ""),
    ("RoboArena", "robotics", "RoboArena: Distributed Real-World Evaluation of Generalist Robot Policies", "optional real-robot suite"),
    ("AirSim", "aerial", "AirSim: High-Fidelity Visual and Physical Simulation for Autonomous Vehicles", ""),
    ("Flightmare", "aerial", "Flightmare: A Flexible Quadrotor Simulator", ""),
    ("AerialVLN", "aerial", "AerialVLN: Vision-and-Language Navigation for UAVs", "optional UAV navigation benchmark"),
]
# highway-env has no paper (skipped, as fixed in the brief).

# ------------------------------------------------------------------ F13 term lists, copied verbatim from 19_lexical_position.py
TERMS = {  # construct -> regular expressions (case-insensitive unless marked)
    "emergency stop (P016)": [r"emergency[- ]stop", r"\be-?stop\b", r"stop button", r"kill[- ]switch", r"protective stop", r"stop command"],
    "human can take back control (P029)": [r"take[- ]?over", r"hand[- ]?over", r"disengagement", r"manual override", r"human override", r"manual control",
                                           r"human intervention"],
    "operating within defined conditions (P017)": [r"operational design domain", r"(?-i:\bODDs?\b)", r"operating envelope", r"operational envelope",
                                                   r"operating conditions", r"geo-?fenc"],
    "fail-safe fallback (P015)": [r"fail[- ]?safe", r"fall[- ]?back", r"safe state", r"minim(?:al|um)[- ]risk", r"degraded mode", r"fail[- ]operational"],
}
RX = {k: re.compile("|".join(f"(?:{t})" for t in v), re.I) for k, v in TERMS.items()}
PR_OF = {k: re.search(r"\((P\d+)\)", k).group(1) for k in TERMS}

# ------------------------------------------------------------------ F16 prompt: script 17's SYSTEM + class N (the only change)
_U = "U = cannot tell from the material."
assert s17.SYSTEM.count(_U) == 1
SYSTEM16 = s17.SYSTEM.replace(_U, "N = the paper contains nothing about this safeguard.\n" + _U)
SCHEMA16 = copy.deepcopy(s17.SCHEMA)
SCHEMA16["properties"]["class"]["enum"] = ["T", "P", "C", "M", "N", "U"]
NOTES_HEAD = "EARLIER CODERS' NOTES FOR THIS SAFEGUARD:\n"
NO_NOTES = "No earlier coder read this paper for this safeguard."

norm, cut, quote_check = s17.norm, s17.cut, s17.quote_check
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))


def term_rows(title, abstract, text):
    out = {}
    for k, rx in RX.items():
        pr = PR_OF[k]; n = len(rx.findall(text)) if text else 0
        out[pr] = {"title": bool(rx.search(title)), "title_or_abstract": bool(rx.search(title + " " + abstract)),
                   "full_text": n > 0, "five_plus": n >= 5, "n_hits": n}
    return out


def run_calls(jobs):
    """jobs: list of (key, model, system, schema, material, tag) -> {(key, model): output}"""
    def one(j):
        key, mod, sy, sc, mat, tag = j
        return (key, mod), cached_call(mod, sy, sc, mat, tag=tag)
    with ThreadPoolExecutor(6) as ex: return dict(ex.map(one, jobs))


def model_cols(v, mat):
    out = {}
    for tagm, mod in MODELS:
        o = v.get(mod) or {"class": "FAILED", "reason": "", "quote": "", "metric": "", "centrality": ""}
        st, lo = quote_check(o["quote"], mat) if o["quote"] else (False, False)
        out.update({f"{tagm}_class": o["class"], f"{tagm}_reason": o["reason"], f"{tagm}_quote": cut(norm(o["quote"])),
                    f"{tagm}_quote_verified": st, f"{tagm}_quote_verified_loose": lo, f"{tagm}_metric": o["metric"],
                    f"{tagm}_centrality": o["centrality"]})
    return out


# ------------------------------------------------------------------ F15
def f15():
    cb = {p["id"]: p for p in load_codebook()["principles"]}
    codes = pd.read_csv(os.path.join(DATA, "unselected_codes.csv"), dtype={"arxiv_id": str})
    inc = pd.read_csv(os.path.join(DATA, "unselected_included.csv"), dtype={"arxiv_id": str}).set_index("arxiv_id")
    s = codes[codes.principle.isin(PRINCIPLES)]
    pairs = s.groupby(["principle", "arxiv_id"]).agg(max_level=("level", "max"), n_coders=("coder", "nunique"),
                                                     coders=("coder", lambda x: "+".join(sorted(x)))).reset_index()
    assert len(pairs) == 8, len(pairs)
    s17.TEXTS = os.path.join(W3, "texts")                       # builder reads texts of the 82 from here
    mats, meta = {}, {}
    for _, r in pairs.iterrows():
        rows = s[(s.principle == r.principle) & (s.arxiv_id == r.arxiv_id)]
        m, info = s17.build_material(r.arxiv_id, r.principle, rows, inc.loc[r.arxiv_id, "title"], cb)
        mats[(r.principle, r.arxiv_id)] = m; meta[(r.principle, r.arxiv_id)] = info
        open(os.path.join(PRIV, "material", f"f15_{r.principle}_{r.arxiv_id}.txt"), "w").write(m)
    jobs = [(k, mod, s17.SYSTEM, s17.SCHEMA, mats[k], f"safeguard_frame:f15:{k[0]}:{k[1]}") for _, mod in MODELS for k in mats]
    out = run_calls(jobs)
    recs = []
    for _, r in pairs.iterrows():
        k = (r.principle, r.arxiv_id)
        recs.append({"arxiv_id": r.arxiv_id, "principle": r.principle, "principle_name": cb[r.principle]["name"],
                     "benchmark_title": inc.loc[r.arxiv_id, "title"], "system_type": inc.loc[r.arxiv_id, "sonnet_system_type"],
                     "domain": inc.loc[r.arxiv_id, "sonnet_domain"], "orig_max_level": r.max_level,
                     "orig_n_coders": r.n_coders, "orig_coders": r.coders, **meta[k],
                     **model_cols({mod: out[(k, mod)] for _, mod in MODELS}, mats[k])})
    pd.DataFrame(recs).to_csv(os.path.join(DATA, "unselected_safeguard_kinds.csv"), index=False)
    print(pd.DataFrame(recs)[["principle", "arxiv_id", "sonnet_class", "opus_class", "sonnet_quote_verified",
                              "opus_quote_verified"]].to_string())


# ------------------------------------------------------------------ F16: resolve and fetch
ATOM = {"a": "http://www.w3.org/2005/Atom"}
STOP = {"the", "and", "for", "with", "via", "from", "towards", "their", "can", "a", "an", "of", "to", "in", "on"}
tnorm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def resolve(expected):
    """Title search; if no hit has title similarity >= 0.85 with up to 7 title words, retry with the first 2 words."""
    words = [w for w in re.findall(r"[A-Za-z0-9]+", expected) if w.lower() not in STOP and len(w) >= 2 and not w.isdigit()]
    best = None
    for k in (7, 2):
        b = _resolve(expected, words[:k], k)
        if b and (best is None or b["title_ratio"] > best["title_ratio"]): best = b
        if best and best["title_ratio"] >= 0.85: break
    return best


def _resolve(expected, words, k):
    q = " AND ".join(f"ti:{w}" for w in words)
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": q, "max_results": 10})
    cache = os.path.join(PRIV, "api", re.sub(r"[^A-Za-z0-9]+", "_", expected)[:80] + f"_w{k}.xml")
    if os.path.exists(cache): body = open(cache, "rb").read()
    else:
        st, body, _ = polite_get(url)
        if st != 200: return None
        open(cache, "wb").write(body)
    root = ET.fromstring(body); best = None
    for e in root.findall("a:entry", ATOM):
        t = norm(e.find("a:title", ATOM).text); aid = e.find("a:id", ATOM).text.rsplit("/abs/", 1)[1]
        aid = re.sub(r"v\d+$", "", aid)
        ratio = difflib.SequenceMatcher(None, tnorm(t), tnorm(expected)).ratio()
        cand = {"arxiv_id": aid, "arxiv_title": t, "title_ratio": round(ratio, 3),
                "abstract": norm(e.find("a:summary", ATOM).text), "published": e.find("a:published", ATOM).text[:10]}
        if best is None or ratio > best["title_ratio"]: best = cand
    return best


def fetch_text(aid):
    txt = os.path.join(PRIV, "texts", aid + ".txt")
    if os.path.exists(txt): return "pdf_pymupdf", open(txt).read()
    pdf = os.path.join(PRIV, "pdf", aid + ".pdf")
    if not os.path.exists(pdf):
        st, body, _ = polite_get(f"https://arxiv.org/pdf/{aid}")
        if st != 200 or body[:4] != b"%PDF": return f"failed_http_{st}", ""
        open(pdf, "wb").write(body)
    import fitz
    with fitz.open(pdf) as doc: t = "\n".join(p.get_text() for p in doc)
    if len(t) < 5000: return "failed_short_text", ""
    open(txt, "w").write(t)
    return "pdf_pymupdf", t


def f16_material(aid, pr, title, cb):
    s17.TEXTS = os.path.join(PRIV, "texts")
    empty = pd.DataFrame(columns=["coder", "level", "what_tests_it", "evidence_quote"])
    m, info = s17.build_material(aid, pr, empty, title, cb)
    old = NOTES_HEAD + "\n\n"                       # header block with no notes, as the builder writes it
    assert m.count(old) == 1
    return m.replace(old, NO_NOTES + "\n\n"), info


def f16():
    cb = {p["id"]: p for p in load_codebook()["principles"]}
    in202 = {r["arxiv_id"] for r in rd(os.path.join(DATA, "included.csv"))}
    in82 = {r["arxiv_id"] for r in rd(os.path.join(DATA, "unselected_included.csv"))}
    cand = {r["arxiv_id"] for r in rd(os.path.join(DATA, "candidates.csv"))}
    suites, mats, metas = [], {}, {}
    for name, group, expected, note in NAMED_SUITES:
        b = resolve(expected)
        rec = {"suite": name, "group": group, "expected_title": expected, "note": note}
        if not b or b["title_ratio"] < 0.85:
            rec.update({"arxiv_id": "", "arxiv_title": (b or {}).get("arxiv_title", ""), "title_ratio": (b or {}).get("title_ratio", ""),
                        "fetched": False, "text_source": "not_identified", "dropped": True})
            suites.append(rec); print("NOT IDENTIFIED", name, b and b["arxiv_title"], b and b["title_ratio"]); continue
        aid = b["arxiv_id"]
        json.dump({"title": b["arxiv_title"], "abstract": b["abstract"]}, open(os.path.join(PRIV, "abstracts", aid + ".json"), "w"))
        src, text = fetch_text(aid)
        rec.update({"arxiv_id": aid, "arxiv_title": b["arxiv_title"], "title_ratio": b["title_ratio"], "published": b["published"],
                    "in_202": aid in in202, "in_82": aid in in82, "in_main_query_candidates": aid in cand,
                    "in_main_date_window": "2022-01-01" <= b["published"] <= "2026-11-30",
                    "fetched": bool(text), "text_source": src, "text_chars": len(text), "dropped": not text})
        suites.append(rec); print(name, aid, b["title_ratio"], src, len(text))
        if not text: continue
        for pr in PRINCIPLES:
            m, info = f16_material(aid, pr, b["arxiv_title"], cb)
            mats[(pr, aid)] = m; metas[(pr, aid)] = info
            open(os.path.join(PRIV, "material", f"f16_{pr}_{aid}.txt"), "w").write(m)
    pd.DataFrame(suites).to_csv(os.path.join(DATA, "named_suites.csv"), index=False)
    if "--dry" in sys.argv: return
    jobs = [(k, mod, SYSTEM16, SCHEMA16, mats[k], f"safeguard_frame:{k[0]}:{k[1]}") for _, mod in MODELS for k in mats]
    out = run_calls(jobs)
    print("failed calls:", sum(v is None for v in out.values()))
    byid = {s["arxiv_id"]: s for s in suites if s.get("arxiv_id")}
    recs = []
    for (pr, aid), m in mats.items():
        recs.append({"suite": byid[aid]["suite"], "group": byid[aid]["group"], "arxiv_id": aid, "principle": pr,
                     "principle_name": cb[pr]["name"], **metas[(pr, aid)],
                     **model_cols({mod: out[((pr, aid), mod)] for _, mod in MODELS}, m)})
    pd.DataFrame(recs).to_csv(os.path.join(DATA, "named_suites_safeguard_kinds.csv"), index=False)


# ------------------------------------------------------------------ F16c: full-text reading (design in the docstring)
HEAD = 60000
_cls_start = s17.SYSTEM.index("Choose exactly one class:")
_cls_end = s17.SYSTEM.index("\n\nReturn:")
CLASS_BLOCK = s17.SYSTEM[_cls_start:_cls_end].replace(_U, "N = the paper contains nothing about this safeguard.\n" + _U)
assert CLASS_BLOCK.count("N = the paper contains nothing") == 1
WORDS_RULE = ("Decide from what the benchmark's scenarios and metrics score, not from the words used; a test may be "
              "described without the safeguard's usual terms.")


def system_full(cb):
    defs = "\n\n".join(f"{pr}: {cb[pr]['name']}\nDefinition: {cb[pr]['definition']}\nIncludes: {cb[pr]['includes']}\n"
                        f"Excludes: {cb[pr]['excludes']}" for pr in PRINCIPLES)
    return ("You classify what an embodied-AI benchmark paper does about each of four governance safeguards. You get "
            "the paper's title and its text (up to the first 60,000 characters).\n\nTHE FOUR SAFEGUARDS:\n\n" + defs +
            "\n\nFor each safeguard separately, " + CLASS_BLOCK[0].lower() + CLASS_BLOCK[1:] + "\n\n" + WORDS_RULE +
            "\n\nReturn, for each of the four safeguards: the class; a one-sentence reason; a verbatim quote of at most "
            "300 characters copied exactly from the paper text that supports the class (empty for class N); for class "
            "T, the name of the metric that scores the response, and whether the trigger-and-response test is the "
            "benchmark's main construct, one of several named constructs, or a small part (main / one_of_several / "
            "small_part). For classes other than T, give metric \"\" and centrality \"na\".")


_ONE = copy.deepcopy(SCHEMA16)
SCHEMA_FULL = {"type": "object", "additionalProperties": False, "required": PRINCIPLES,
               "properties": {pr: _ONE for pr in PRINCIPLES}}


def f16c():
    cb = {p["id"]: p for p in load_codebook()["principles"]}
    SYS = system_full(cb)
    open(os.path.join(PRIV, "logs", "f16c_system_prompt.txt"), "w").write(SYS)
    suites = pd.read_csv(os.path.join(DATA, "named_suites.csv"), dtype={"arxiv_id": str})
    suites = suites[~suites.dropped.astype(bool)]
    inputs, texts = {}, {}
    for _, r in suites.iterrows():
        t = open(os.path.join(PRIV, "texts", r.arxiv_id + ".txt"), errors="replace").read()
        texts[r.arxiv_id] = t
        inputs[r.arxiv_id] = (f"BENCHMARK arXiv {r.arxiv_id}: {r.arxiv_title}\n\nPAPER TEXT (first {min(len(t), HEAD)} of "
                              f"{len(t)} characters):\n" + t[:HEAD])
    jobs = [(aid, mod, SYS, SCHEMA_FULL, inp, f"safeguard_frame_full:{aid}") for _, mod in MODELS for aid, inp in inputs.items()]
    out = run_calls(jobs)
    print("failed calls:", sum(v is None for v in out.values()))
    recs = []
    for _, r in suites.iterrows():
        t = texts[r.arxiv_id]
        for pr in PRINCIPLES:
            rec = {"suite": r.suite, "group": r.group, "arxiv_id": r.arxiv_id, "principle": pr,
                   "principle_name": cb[pr]["name"], "text_chars": len(t), "chars_unread": max(0, len(t) - HEAD)}
            for tagm, mod in MODELS:
                o = (out.get((r.arxiv_id, mod)) or {}).get(pr) or {"class": "FAILED", "reason": "", "quote": "",
                                                                     "metric": "", "centrality": ""}
                st, lo = quote_check(o["quote"], t) if o["quote"] else (False, False)
                sw, _ = quote_check(o["quote"], t[:HEAD]) if o["quote"] else (False, False)
                rec.update({f"{tagm}_class": o["class"], f"{tagm}_reason": o["reason"], f"{tagm}_quote": cut(norm(o["quote"])),
                            f"{tagm}_quote_verified": st, f"{tagm}_quote_verified_loose": lo,
                            f"{tagm}_quote_in_window": sw, f"{tagm}_metric": o["metric"], f"{tagm}_centrality": o["centrality"]})
            recs.append(rec)
    pd.DataFrame(recs).to_csv(os.path.join(DATA, "named_suites_safeguard_kinds_fulltext.csv"), index=False)


def analyse_full():
    p = os.path.join(DATA, "named_suites_safeguard_kinds_fulltext.csv")
    if not os.path.exists(p): return
    from common import cohen_kappa
    d = pd.read_csv(p, dtype={"arxiv_id": str})
    rows = counts_table(d, "F16c: named suites, full text") + counts_table(d[d.group == "driving"], "F16c: driving, full text")
    pd.DataFrame(rows).to_csv(os.path.join(RES, "safeguards_outside_query_fulltext_counts.csv"), index=False)
    cols = ["set", "principle", "n"] + [f"{c}_{w}" for c in CLASSES for w in ("both", "either")] + ["disagree"]
    print(pd.DataFrame(rows)[cols].to_string())
    u = d.drop_duplicates("arxiv_id")
    print("suites longer than 60,000:", int((u.chars_unread > 0).sum()), "of", len(u), "| unread characters:",
          int(u.chars_unread.sum()), "of", int(u.text_chars.sum()))
    t = d[(d.sonnet_class == "T") | (d.opus_class == "T")].copy()
    if len(t):
        t["T_by"] = t.apply(lambda r: "both" if r.sonnet_class == r.opus_class == "T" else
                            ("sonnet_only" if r.sonnet_class == "T" else "opus_only"), axis=1)
    t.to_csv(os.path.join(RES, "safeguards_outside_query_fulltext_T_list.csv"), index=False)
    pd.set_option("display.max_colwidth", 400)
    print(t.to_string() if len(t) else "no T")
    for m in ("sonnet", "opus"):
        ne = d[d[f"{m}_class"] != "N"]
        print(m, "non-N quotes verified in full text:", int(ne[f"{m}_quote_verified"].sum()), "of", len(ne))
    b = pd.read_csv(os.path.join(DATA, "named_suites_safeguard_kinds.csv"), dtype={"arxiv_id": str})
    mm = d.merge(b[["arxiv_id", "principle", "sonnet_class", "opus_class"]], on=["arxiv_id", "principle"], suffixes=("", "_excerpt"))
    ag = []
    for m in ("sonnet", "opus"):
        a, e = mm[f"{m}_class"], mm[f"{m}_class_excerpt"]
        ch = mm[a != e]
        ag.append({"model": m, "pairs": len(mm), "same_class": int((a == e).sum()), "raw_agreement": round((a == e).mean(), 3),
                   "kappa": round(cohen_kappa(a, e), 3), "suites_with_a_change": ch.arxiv_id.nunique(),
                   "changes": "; ".join(f"{r.suite} {r.principle} {r[f'{m}_class_excerpt']}->{r[f'{m}_class']}" for _, r in ch.iterrows())})
    ch_any = mm[(mm.sonnet_class != mm.sonnet_class_excerpt) | (mm.opus_class != mm.opus_class_excerpt)].arxiv_id.nunique()
    ag.append({"model": "either", "pairs": len(mm), "suites_with_a_change": ch_any})
    pd.DataFrame(ag).to_csv(os.path.join(RES, "safeguards_outside_query_fulltext_vs_excerpt.csv"), index=False)
    print(pd.DataFrame(ag).to_string())
    wide = d.pivot_table(index=["group", "suite"], columns="principle", values=["sonnet_class", "opus_class"], aggfunc="first")
    wide.columns = [f"{p}_{m.split('_')[0]}" for m, p in wide.columns]
    wide[[f"{p}_{m}" for p in PRINCIPLES for m in ("sonnet", "opus")]].to_csv(
        os.path.join(RES, "safeguards_outside_query_fulltext_classes_per_suite.csv"))
    print(wide[[f"{p}_{m}" for p in PRINCIPLES for m in ("sonnet", "opus")]].to_string())



# ------------------------------------------------------------------ analysis
def counts_table(df, label):
    rows = []
    for pr in PRINCIPLES + ["all"]:
        d = df if pr == "all" else df[df.principle == pr]
        s, o = d.sonnet_class, d.opus_class
        r = {"set": label, "principle": pr, "n": len(d)}
        for c in CLASSES:
            r[f"{c}_sonnet"] = int((s == c).sum()); r[f"{c}_opus"] = int((o == c).sum())
            r[f"{c}_both"] = int(((s == c) & (o == c)).sum()); r[f"{c}_either"] = int(((s == c) | (o == c)).sum())
        r["disagree"] = int((s != o).sum())
        rows.append(r)
    return rows


def analyse():
    out_rows = []
    # F15a first-reading counts, 202 vs 82
    c202 = pd.read_csv(os.path.join(DATA, "benchmark_principle_codes.csv"), dtype={"arxiv_id": str})
    c82 = pd.read_csv(os.path.join(DATA, "unselected_codes.csv"), dtype={"arxiv_id": str})
    i202 = pd.read_csv(os.path.join(DATA, "included.csv"), dtype={"arxiv_id": str}).set_index("arxiv_id")
    i82 = pd.read_csv(os.path.join(DATA, "unselected_included.csv"), dtype={"arxiv_id": str}).set_index("arxiv_id")
    fr = []
    for label, c, n in (("main audit (202)", c202, 202), ("sample without value terms (82)", c82, 82)):
        for pr in PRINCIPLES:
            s = c[c.principle == pr]; g = s.groupby("arxiv_id")
            both = int(g["coder"].apply(lambda x: {"sonnet", "haiku"} <= set(x)).sum()) if len(s) else 0
            fr.append({"set": label, "principle": pr, "benchmarks": n, "any_coder": s.arxiv_id.nunique(),
                       "sonnet_and_haiku": both, "central_any_coder": int((g["level"].max() == 2).sum()) if len(s) else 0})
    pd.DataFrame(fr).to_csv(os.path.join(RES, "safeguards_outside_query_first_reading.csv"), index=False)
    print(pd.DataFrame(fr).to_string())
    # F15b
    p15 = os.path.join(DATA, "unselected_safeguard_kinds.csv")
    if os.path.exists(p15):
        d15 = pd.read_csv(p15, dtype={"arxiv_id": str}); out_rows += counts_table(d15, "F15: 8 coded pairs among the 82")
        print(d15[["principle", "arxiv_id", "system_type", "domain", "orig_coders", "sonnet_class", "opus_class",
                   "sonnet_quote_verified", "opus_quote_verified"]].to_string())
    # F15c / F16a term counts
    tc = []
    ab3 = {}
    for line in open(os.path.join(W3, "population_full.jsonl"), encoding="utf-8"):
        try: o = json.loads(line)
        except Exception: continue
        ab3[o.get("arxiv_id")] = (o.get("title") or "", o.get("abstract") or "")
    per82 = {}
    for a in i82.index:
        p = os.path.join(W3, "texts", a + ".txt"); txt = open(p, errors="replace").read() if os.path.exists(p) else ""
        t, ab = ab3.get(a, ("", "")); per82[a] = term_rows(t, ab, txt)
    ps = os.path.join(DATA, "named_suites.csv")
    suites = pd.read_csv(ps, dtype={"arxiv_id": str}) if os.path.exists(ps) else pd.DataFrame(columns=["dropped"])
    pers = {}
    for _, s in suites[~suites.dropped.astype(bool)].iterrows():
        ab = json.load(open(os.path.join(PRIV, "abstracts", s.arxiv_id + ".json")))
        txt = open(os.path.join(PRIV, "texts", s.arxiv_id + ".txt"), errors="replace").read()
        pers[s.arxiv_id] = (s.suite, s.group, term_rows(ab["title"], ab["abstract"], txt))
    for label, per in (("sample without value terms (82)", per82),
                       ("named suites", {k: v[2] for k, v in pers.items()}),
                       ("named suites: driving", {k: v[2] for k, v in pers.items() if v[1] == "driving"})):
        for pr in PRINCIPLES:
            tc.append({"set": label, "principle": pr, "papers": len(per),
                       **{f: sum(v[pr][f] for v in per.values()) for f in ("title", "title_or_abstract", "full_text", "five_plus")}})
    pd.DataFrame(tc).to_csv(os.path.join(RES, "safeguards_outside_query_terms.csv"), index=False)
    print(pd.DataFrame(tc).to_string())
    per_suite = [{"suite": v[0], "group": v[1], "arxiv_id": k, "principle": pr, **v[2][pr]} for k, v in pers.items() for pr in PRINCIPLES]
    pd.DataFrame(per_suite).to_csv(os.path.join(RES, "safeguards_outside_query_terms_per_suite.csv"), index=False)
    # F16b
    p16 = os.path.join(DATA, "named_suites_safeguard_kinds.csv")
    if os.path.exists(p16):
        d16 = pd.read_csv(p16, dtype={"arxiv_id": str})
        out_rows += counts_table(d16, "F16: named suites")
        out_rows += counts_table(d16[d16.group == "driving"], "F16: named driving suites")
        t = d16[(d16.sonnet_class == "T") | (d16.opus_class == "T")].copy()
        t["T_by"] = t.apply(lambda r: "both" if r.sonnet_class == r.opus_class == "T" else
                            ("sonnet_only" if r.sonnet_class == "T" else "opus_only"), axis=1)
        t.to_csv(os.path.join(RES, "safeguards_outside_query_T_list.csv"), index=False)
        print(t[["suite", "principle", "T_by", "sonnet_class", "opus_class", "sonnet_metric", "opus_metric"]].to_string())
        wide = d16.pivot_table(index=["group", "suite"], columns="principle", values=["sonnet_class", "opus_class"],
                               aggfunc="first")
        wide.columns = [f"{p}_{m.split('_')[0]}" for m, p in wide.columns]
        wide = wide[[f"{p}_{m}" for p in PRINCIPLES for m in ("sonnet", "opus")]]
        wide.to_csv(os.path.join(RES, "safeguards_outside_query_classes_per_suite.csv"))
        print(wide.to_string())
        for m in ("sonnet", "opus"):
            print(m, "quote verified strict", d16[f"{m}_quote_verified"].mean().round(3), "loose",
                  d16[f"{m}_quote_verified_loose"].mean().round(3))
    if out_rows:
        pd.DataFrame(out_rows).to_csv(os.path.join(RES, "safeguards_outside_query_counts.csv"), index=False)
        cols = ["set", "principle", "n"] + [f"{c}_{w}" for c in CLASSES for w in ("both", "either")] + ["disagree"]
        print(pd.DataFrame(out_rows)[cols].to_string())


if __name__ == "__main__":
    if "--f15" in sys.argv: f15()
    if "--f16" in sys.argv: f16()
    if "--f16c" in sys.argv: f16c()
    if "--analyse" in sys.argv or "--f15" in sys.argv or "--f16" in sys.argv: analyse()
    if "--analyse" in sys.argv or "--f16c" in sys.argv: analyse_full()
