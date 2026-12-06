"""Citation mining, part 1: collect the instruments that read sources cite and
cluster their many spellings into canonical instruments.

Usage:
    python3 -I cite_cluster.py collect  --three THREE.pkl --logs L1.jsonl [L2.jsonl ...] --out DIR
    python3 -I cite_cluster.py normalize --out DIR --helpers DIR_WITH_pa_common [--model M] [--budget USD]
    python3 -I cite_cluster.py merge     --out DIR --helpers DIR_WITH_pa_common [--model M] [--budget USD]
    python3 -I cite_cluster.py build     --three THREE.pkl --out DIR [--overrides overrides.json] [--min-in 3]

Stages
    collect    union of `cited_instruments` over the readers for every read source;
               writes DIR/raw_strings.jsonl (one normalised spelling per line, with the
               keys citing it split by verdict and the jurisdictions of those sources).
    normalize  LLM pass: each spelling -> canonical name, identifier, jurisdiction,
               kind, physical-AI scope, or a flag that it names no specific instrument.
               Writes DIR/norm_log.jsonl (resumable).
    merge      LLM pass over the provisional clusters of each jurisdiction that are
               cited by at least two sources, asking which of them are the same
               instrument. Writes DIR/merge_log.jsonl (resumable).
    build      applies clustering (+ optional hand overrides), counts distinct IN and
               THIN citing sources, writes DIR/instruments.csv and DIR/clusters_all.csv.

Spellings that name no instrument unless the country is known ("Road Traffic Act")
are split by the jurisdiction of the citing source when that source has exactly one
national jurisdiction, and dropped otherwise.
"""
import argparse, collections, json, os, re, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor

import pandas as pd


def nstr(s):
    s = unicodedata.normalize("NFKC", str(s))
    return re.sub(r"\s+", " ", s).strip(" .;,:\"'“”").lower()


def jlist(v):
    if isinstance(v, (list, tuple)):
        return [str(x).strip() for x in v if str(x).strip()]
    return [x.strip() for x in str(v or "").replace(",", ";").split(";") if x.strip() and x.strip() != "nan"]


# ----------------------------------------------------------------------- collect

def collect(a):
    t = pd.read_pickle(a.three)
    verdict = dict(zip(t.key, t.verdict))
    jur = dict(zip(t.key, t.jurisdictions))
    cites = collections.defaultdict(set)
    for k, lst in zip(t.key, t.cited_instruments):
        for s in (lst if isinstance(lst, (list, tuple)) else []):
            if isinstance(s, str) and s.strip():
                cites[k].add(s.strip())
    for path in a.logs:
        with open(path) as f:
            for line in f:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                for s in ((d.get("answer") or {}).get("cited_instruments") or []):
                    if isinstance(s, str) and s.strip():
                        cites[d["key"]].add(s.strip())
    rows = {}
    for k, ss in cites.items():
        v = verdict.get(k)
        if v not in ("IN", "THIN"):
            continue
        for s in ss:
            n = nstr(s)
            if len(n) < 2:
                continue
            r = rows.setdefault(n, {"s": n, "forms": collections.Counter(), "IN": set(), "THIN": set(),
                                    "jur": collections.Counter()})
            r["forms"][s] += 1
            r[v].add(k)
            for j in jlist(jur.get(k)):
                r["jur"][j] += 1
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "raw_strings.jsonl"), "w") as f:
        for n, r in sorted(rows.items()):
            f.write(json.dumps({"s": n, "form": r["forms"].most_common(1)[0][0], "IN": sorted(r["IN"]),
                                "THIN": sorted(r["THIN"]), "jur": dict(r["jur"].most_common(4))},
                               ensure_ascii=False) + "\n")
    print(len(rows), "distinct spellings")


# --------------------------------------------------------------------- normalize

NORM_SYS = """You normalise citations of legal and technical instruments (laws, regulations, directives,
treaties, conventions, protocols, resolutions, standards, guidelines, court decisions, bills) found in
governance documents about robots, automated vehicles, drones, autonomous weapons and similar.
For each numbered citation string you get the jurisdictions of the sources that cite it (context only).
Return JSON {"items":[{"i":<number>, "name":..., "id":..., "jur":..., "kind":..., "scope":..., "status":...}, ...]}
with one item per input, where
- name: the instrument's official short name in English (translate if needed), WITHOUT edition years for
  standards and without words like "amended"; e.g. "Machinery Directive", "EU AI Act" -> "Artificial
  Intelligence Act", "CCW" -> "Convention on Certain Conventional Weapons".
- id: the best identifier in a fixed format, or "" if none is known: EU acts as "Regulation (EU) 2019/947",
  "Directive 2006/42/EC", "Decision No 768/2008/EC" (drop "Implementing"/"Delegated"/"Commission");
  standards as "ISO 10218-1:2011", "ISO/TS 15066:2016", "IEC 61508", "SAE J3016", "UL 4600" (keep the part
  number; add the edition year only if given); UNECE vehicle regulations as "UN Regulation No. 157";
  UN resolutions as "A/RES/78/241"; US code as "49 U.S.C. 30101"; national laws by their official number if
  you know it with certainty (e.g. Japan "Act No. 105 of 1960"), else "".
- jur: ISO 3166 alpha-2 of the issuing country, "EU" for EU law, "INT" for international (UN, UNECE, ICAO,
  ISO, IEC, IEEE, SAE standards, treaties, Council of Europe, OECD).
- kind: binding_law | treaty | soft_law | standard | bill_or_proposal | court_decision | other
- scope: "specific" if the instrument itself is about a physical-AI system (drones/unmanned aircraft,
  automated or autonomous vehicles, robots, autonomous weapons, autonomous ships); "horizontal" if general.
- status: "ok" if the string names one specific instrument; "needs_country" if it names a type of national
  law that exists in many countries and the country is not in the string (e.g. "Road Traffic Act",
  "Civil Aviation Act", "Product Liability Act", "Criminal Code"); then fill name/kind generically and
  leave jur "" -- the caller adds the country; "generic" if it names no specific instrument at all (e.g.
  "international humanitarian law", "national law", "the Constitution", "EU law", "data protection
  legislation", "ISO standards", "relevant regulations"); "unclear" if you cannot identify it.
Be consistent: identical instruments must get identical name and id."""


def load_jsonl(path):
    out = []
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return out


def raw_rows(out):
    return load_jsonl(os.path.join(out, "raw_strings.jsonl"))


def normalize(a):
    sys.path.insert(0, a.helpers)
    import pa_common as pc
    rows = raw_rows(a.out)
    logp = os.path.join(a.out, "norm_log.jsonl")
    prev = load_jsonl(logp)
    done = {x["s"] for p in prev for x in p.get("items", [])}
    spent = sum(p.get("cost") or 0 for p in prev)
    todo = [r for r in rows if r["s"] not in done]
    # group roughly by context so similar instruments share a batch
    todo.sort(key=lambda r: (next(iter(r["jur"]), "~"), r["s"]))
    batches = [todo[i:i + a.batch] for i in range(0, len(todo), a.batch)]
    print(len(todo), "to do in", len(batches), "batches; spent so far", round(spent, 4))
    fout = open(logp, "a")

    def run(b):
        lines = [f'{i}. "{r["form"]}"  [cited from: {", ".join(r["jur"]) or "?"}]' for i, r in enumerate(b)]
        res = pc.ask(a.model, NORM_SYS, "\n".join(lines), max_tokens=a.max_tokens)
        if "error" in res:
            return None
        items = []
        for it in res["answer"].get("items", []):
            try:
                i = int(it.get("i"))
            except (TypeError, ValueError):
                continue
            if 0 <= i < len(b):
                it = dict(it); it["s"] = b[i]["s"]; items.append(it)
        return {"items": items, "cost": res.get("cost") or 0}

    with ThreadPoolExecutor(a.workers) as ex:
        for rec in ex.map(run, batches):
            if rec is None:
                continue
            spent += rec["cost"]
            fout.write(json.dumps(rec, ensure_ascii=False) + "\n"); fout.flush()
            if spent > a.budget:
                print("budget reached"); break
    print("spent", round(spent, 4))


# ----------------------------------------------------------------- cluster keys

EU_ACT = re.compile(r"\b(regulation|directive|decision)\b.*?\b(?:no\.?\s*)?(\d{2,4})/(\d{1,4})\b", re.I)


def eu_key(idstr):
    m = EU_ACT.search(idstr or "")
    if not m:
        return None
    kind, x, y = m.group(1).lower()[:3], m.group(2), m.group(3)
    isyear = lambda z: len(z) == 4 and 1950 <= int(z) <= 2030
    if isyear(x) and not (isyear(y) and kind == "reg" and int(x) < 2015):
        year, num = x, y
    elif isyear(y):
        year, num = y, x
    elif kind in ("dir", "dec"):          # old directives/decisions: 85/374/EEC (year first)
        year, num = x, y
    else:                          # old regulations: 3820/85 (number first)
        year, num = y, x
    if len(year) == 2:
        year = ("19" if int(year) > 50 else "20") + year
    return f"eu:{kind}:{year}/{int(num)}"


STD = re.compile(r"\b(iso(?:/iec|/ts|/tr|/pas|/sae)?(?:\s*/\s*(?:ts|tr|pas|dis|fdis))?|iec(?:/ts|/tr)?|en|sae|ul|ieee|ansi/ria|ansi/uL|ria)"
                 r"\s*([a-z]?\s?\d[\d.]*(?:-\d+)*)", re.I)


def std_key(idstr):
    s = (idstr or "").strip()
    if not re.match(r"^(ISO|IEC|EN|SAE|UL|IEEE|ANSI|RIA|BS|DIN|ASTM|GB/T|GB|JIS|KS|IS)\b", s, re.I):
        return None
    s = re.sub(r":\s*\d{4}.*$", "", s)           # drop edition
    s = re.sub(r"\b(EN|BS|DIN)\s+(?=ISO|IEC)", "", s, flags=re.I)  # EN ISO 10218 = ISO 10218
    s = re.sub(r"\s+", " ", s.upper()).replace(" /", "/").replace("/ ", "/")
    s = re.sub(r"^(ISO|IEC)/(TS|TR|PAS)\s*", r"\1 ", s)   # ISO/TS 15066 = ISO 15066 as a key
    s = re.sub(r"^ISO/IEC\s+", "ISO ", s)
    s = re.sub(r"^ANSI/RIA\s+R?\s*", "RIA R", s)
    return "std:" + s


def other_key(idstr):
    s = (idstr or "").strip()
    m = re.search(r"UN Regulation No\.?\s*(\d+)", s, re.I) or re.search(r"^(?:UN\s*)?R\s*(\d{2,3})\b(?![.\-])", s)
    if m:
        return f"unece:r{int(m.group(1))}"
    m = re.search(r"A/RES/(\d+)/(\d+)", s, re.I)
    if m:
        return f"unga:{m.group(1)}/{m.group(2)}"
    return None


def name_key(name, jur):
    n = nstr(name)
    n = re.sub(r"^the ", "", n)
    n = re.sub(r"\(.*?\)", "", n)
    n = re.sub(r"[^\w]+", " ", n).strip()
    return f"name:{jur or '?'}:{n}"


def provisional_key(it):
    idk = it.get("id") or ""
    return eu_key(idk) or std_key(idk) or other_key(idk) or \
        name_key(it.get("name") or "", (it.get("jur") or "").upper())


def assignments(out):
    """spelling -> normalisation item (last answer wins)."""
    norm = {}
    for p in load_jsonl(os.path.join(out, "norm_log.jsonl")):
        for it in p.get("items", []):
            norm[it["s"]] = it
    return norm


NATIONAL = re.compile(r"^[A-Z]{2}$")


def source_jur(k, jur_of):
    js = [j for j in jlist(jur_of.get(k)) if NATIONAL.match(j) and j not in ("EU",)]
    return js[0] if len(set(js)) == 1 else None


def explode(out, jur_of):
    """(cluster key, spelling, citing key, verdict, item) for every usable citation."""
    norm = assignments(out)
    for r in raw_rows(out):
        it = norm.get(r["s"])
        if not it:
            continue
        st = it.get("status", "ok")
        if st in ("generic", "unclear"):
            continue
        for v in ("IN", "THIN"):
            for k in r[v]:
                if st == "needs_country":
                    j = source_jur(k, jur_of)
                    if not j:
                        continue
                    it2 = dict(it, jur=j, id="")
                    yield name_key(it2.get("name") or "", j), r, k, v, it2
                else:
                    yield provisional_key(it), r, k, v, it


# ------------------------------------------------------------------------- merge

MERGE_SYS = """You are given numbered provisional clusters of cited legal/technical instruments, all from the
same jurisdiction. Each line: number, name, identifier, sample spellings. Several lines may denote the SAME
instrument (different names, languages, abbreviations, amended/consolidated versions, implementing vs
the instrument itself only when it is literally the same act). Return JSON {"groups": [[n, n, ...], ...]} listing
ONLY groups of 2+ lines that are the same instrument. Do not merge: different parts of a standard (ISO 10218-1 vs
-2), a convention and its protocols, an act and a separate amending act or bill with its own title, a law and
its implementing regulation, different countries' laws. Different editions of the same standard ARE the same.
If unsure, do not merge."""


def merge(a):
    sys.path.insert(0, a.helpers)
    import pa_common as pc
    t = pd.read_pickle(a.three) if a.three else None
    jur_of = dict(zip(t.key, t.jurisdictions)) if t is not None else {}
    cl = collections.defaultdict(lambda: {"keys": set(), "forms": collections.Counter(), "items": []})
    for ck, r, k, v, it in explode(a.out, jur_of):
        c = cl[ck]; c["keys"].add(k); c["forms"][r["form"]] += 1; c["items"].append(it)
    byjur = collections.defaultdict(list)
    for ck, c in cl.items():
        if len(c["keys"]) < a.min_sources:
            continue
        its = c["items"]
        jur = collections.Counter((i.get("jur") or "?").upper() for i in its).most_common(1)[0][0]
        name = collections.Counter(i.get("name") or "" for i in its).most_common(1)[0][0]
        idk = collections.Counter(i.get("id") or "" for i in its).most_common(1)[0][0]
        byjur[jur].append((ck, name, idk, [f for f, _ in c["forms"].most_common(3)]))
    logp = os.path.join(a.out, "merge_log.jsonl")
    done = {p["jur"] + "#" + str(p.get("part", 0)) for p in load_jsonl(logp)}
    spent = sum(p.get("cost") or 0 for p in load_jsonl(logp))
    jobs = []
    for jur, lst in byjur.items():
        if len(lst) < 2:
            continue
        lst.sort(key=lambda x: x[1].lower())
        for part in range(0, len(lst), a.chunk):
            if f"{jur}#{part}" not in done:
                jobs.append((jur, part, lst[part:part + a.chunk]))
    print(len(jobs), "merge jobs")
    fout = open(logp, "a")

    def run(job):
        jur, part, lst = job
        lines = [f'{i}. {n} | {idk or "-"} | {" ; ".join(fs)}' for i, (_, n, idk, fs) in enumerate(lst)]
        res = pc.ask(a.model, MERGE_SYS, f"Jurisdiction: {jur}\n" + "\n".join(lines), max_tokens=a.max_tokens)
        if "error" in res:
            return None
        groups = []
        for g in res["answer"].get("groups", []):
            ks = [lst[i][0] for i in g if isinstance(i, int) and 0 <= i < len(lst)]
            if len(set(ks)) > 1:
                groups.append(sorted(set(ks)))
        return {"jur": jur, "part": part, "groups": groups, "cost": res.get("cost") or 0}

    with ThreadPoolExecutor(a.workers) as ex:
        for rec in ex.map(run, jobs):
            if rec:
                spent += rec["cost"]
                fout.write(json.dumps(rec, ensure_ascii=False) + "\n"); fout.flush()
    print("spent", round(spent, 4))


# ------------------------------------------------------------------------- build

class UF:
    def __init__(self):
        self.p = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]; x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            # prefer identifier keys as representative
            if ra.startswith("name:") and not rb.startswith("name:"):
                ra, rb = rb, ra
            self.p[rb] = ra


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s if len(s) <= 56 else s[:56].rsplit("-", 1)[0]


def build(a):
    t = pd.read_pickle(a.three)
    verdict = dict(zip(t.key, t.verdict))
    jur_of = dict(zip(t.key, t.jurisdictions))
    ov = json.load(open(a.overrides)) if a.overrides and os.path.exists(a.overrides) else {}
    drop_keys = set(ov.get("drop", []))
    remap = ov.get("remap", {})              # spelling (normalised) -> cluster key, or "" to drop
    uf = UF()
    if not ov.get("ignore_llm_merges"):
        for p in load_jsonl(os.path.join(a.out, "merge_log.jsonl")):
            for g in p.get("groups", []):
                if any(x in ov.get("block_merge", []) for x in g):
                    continue
                for x in g[1:]:
                    uf.union(g[0], x)
    for g in ov.get("merge", []):
        for x in g[1:]:
            uf.union(g[0], x)
    cl = collections.defaultdict(lambda: {"IN": set(), "THIN": set(), "forms": collections.Counter(),
                                          "items": [], "raw": set()})
    for ck, r, k, v, it in explode(a.out, jur_of):
        if r["s"] in remap:
            ck = remap[r["s"]]
            if not ck:
                continue
        root = uf.find(ck)
        if root in drop_keys or ck in drop_keys:
            continue
        c = cl[root]; c[v].add(k); c["forms"][r["form"]] += 1; c["items"].append(it); c["raw"].add(ck)
    meta = ov.get("meta", {})
    rows, used = [], set()
    for root, c in cl.items():
        its = c["items"]
        def top(f):
            vals = [i.get(f) or "" for i in its if i.get(f)]
            return collections.Counter(vals).most_common(1)[0][0] if vals else ""
        m = meta.get(root, {})
        name = m.get("canonical_name") or top("name")
        jur = (m.get("jurisdiction") or top("jur")).upper()
        ids = collections.Counter(i.get("id") for i in its if i.get("id"))
        if m.get("identifier"):
            ident = m["identifier"]
        elif root.startswith("std:"):
            eds = sorted({e for i in ids for e in re.findall(r":\s*(\d{4})", i)})
            ident = root[4:] + (f" (editions cited: {', '.join(eds)})" if eds else "")
        else:
            ident = ids.most_common(1)[0][0] if ids else ""
        if root.startswith("eu:"):
            auto = "eu-" + root[3:].replace(":", "-").replace("/", "-")
        elif root.startswith(("std:", "unece:", "unga:")):
            auto = root.split(":", 1)[0].replace("std", "") + "-" + root.split(":", 1)[1]
        else:
            auto = ("" if jur in ("INT", "") else jur.lower() + "-") + name
        sl = m.get("canon_id") or slug(auto)
        base, n = sl, 2
        while sl in used:
            sl = f"{base}-{n}"; n += 1
        used.add(sl)
        rows.append({"canon_id": sl, "canonical_name": name, "identifier": ident, "jurisdiction": jur,
                     "kind": m.get("kind") or top("kind"), "about_physical_ai": m.get("about_physical_ai") or top("scope"),
                     "n_citing_in": len(c["IN"]), "n_citing_thin": len(c["THIN"]),
                     "raw_variants": " | ".join(f for f, _ in c["forms"].most_common(8)),
                     "citing_keys_in": ";".join(sorted(c["IN"])), "cluster_key": root,
                     "member_keys": ";".join(sorted(c["raw"]))})
    df = pd.DataFrame(rows).sort_values(["n_citing_in", "n_citing_thin"], ascending=False)
    assert all(verdict.get(k) == "IN" for ks in df.citing_keys_in for k in ks.split(";") if k)
    df.to_csv(os.path.join(a.out, "clusters_all.csv"), index=False)
    sel = df[df.n_citing_in >= a.min_in].drop(columns=["cluster_key", "member_keys"])
    sel.to_csv(os.path.join(a.out, "instruments.csv"), index=False)
    print(len(df), "clusters;", len(sel), f"with >= {a.min_in} IN sources")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=["collect", "normalize", "merge", "build"])
    ap.add_argument("--three"); ap.add_argument("--logs", nargs="*", default=[])
    ap.add_argument("--out", required=True); ap.add_argument("--helpers")
    ap.add_argument("--model", default="anthropic/claude-haiku-5.5")
    ap.add_argument("--budget", type=float, default=1.0)
    ap.add_argument("--batch", type=int, default=50); ap.add_argument("--chunk", type=int, default=150)
    ap.add_argument("--workers", type=int, default=6); ap.add_argument("--max-tokens", type=int, default=8000)
    ap.add_argument("--overrides"); ap.add_argument("--min-in", type=int, default=3)
    ap.add_argument("--min-sources", type=int, default=1)
    a = ap.parse_args()
    {"collect": collect, "normalize": normalize, "merge": merge, "build": build}[a.stage](a)


if __name__ == "__main__":
    main()
