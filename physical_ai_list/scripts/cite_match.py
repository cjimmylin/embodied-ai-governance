"""Citation mining, part 2: find each canonical instrument among the corpus links.

Usage:
    python3 -I cite_match.py candidates --instruments DIR/clusters_all.csv --features FEATURES.pkl --out DIR [--min-in 3]
    python3 -I cite_match.py confirm    --out DIR --helpers DIR_WITH_pa_common [--model M] [--budget USD]
    python3 -I cite_match.py write      --out DIR --instruments DIR/instruments.csv [--overrides match_overrides.json]

candidates  For every instrument with >= MIN_IN citing IN sources, shortlist corpus links:
            (a) identifier rules -- CELEX / ELI / OJ numbers in the link and EU act numbers as the
                *first* act number in the title (so amending and implementing acts that only refer
                to the instrument are not taken), standard numbers, UNECE regulation numbers,
                UN resolution symbols;
            (b) title similarity -- character-trigram TF-IDF between the corpus titles and the
                instrument's name and cited spellings (any language), top 12.
            Writes DIR/match_candidates.jsonl.
confirm     One LLM call per instrument: which shortlisted links ARE the instrument (its text in
            any language or consolidated version, or its official page) rather than documents
            about it, amending acts, news or papers. Writes DIR/match_log.jsonl (resumable).
write       Keeps a candidate when the LLM confirms it; match_basis records the strongest rule
            that also fired. Hand overrides from a JSON file are applied last:
            {"drop": [[canon_id, key]], "drop_link_contains": [[canon_id, substring]],
             "add": [{row}], "downgrade": [canon_id], "official_url": {canon_id: url}}. Writes DIR/corpus_matches.csv and DIR/gaps.csv.
"""
import argparse, collections, json, math, os, re, sys

import pandas as pd

# ------------------------------------------------------------------ identifiers

EU_TYPE = {"reg": "R", "dir": "L", "dec": "D"}


def eu_parts(cluster_key):
    m = re.match(r"eu:(reg|dir|dec):(\d{4})/(\d+)$", cluster_key or "")
    return (m.group(1), m.group(2), int(m.group(3))) if m else None


def eu_link_re(kind, year, num):
    t = EU_TYPE[kind]
    eli = {"reg": r"reg(?:_impl|_del)?", "dir": r"dir(?:_impl|_del)?", "dec": r"dec(?:_impl|_del)?"}[kind]
    pats = [rf"celex(?::|%3a)[03]{year}{t}0*{num}(?![0-9])", rf"/eli/{eli}/{year}/{num}(?![0-9])",
            rf"[?&]uri=[03]{year}{t}0*{num}(?![0-9])"]
    if int(year) >= 2023:
        pats.append(rf"oj:l_{year}0*{num}(?![0-9])")
    return re.compile("|".join(pats), re.I)


ACT_IN_TITLE = re.compile(r"(?:\b(?:no|nr|n[°º]|č|nr\.)\.?\s*)?(\d{2,4})\s*/\s*(\d{1,4})(?:\s*/\s*(?:eu|ec|eec|ce|cee|eg|ewg|ue|eu|ek|eok))?", re.I)


def first_act(title):
    """first EU-style act number in a title, as (year, number) under both readings."""
    m = ACT_IN_TITLE.search(title or "")
    return (m.group(1), m.group(2)) if m else None


def eu_title_hit(title, kind, year, num):
    fa = first_act(title)
    if not fa:
        return False
    x, y = fa
    yy = year[2:]
    return (x in (year, yy) and y.isdigit() and int(y) == num) or (y in (year, yy) and x.isdigit() and int(x) == num)


def std_re(ident):
    """'ISO 10218-1' -> regex matching the number with an ISO/EN/KS... prefix and no further part number."""
    m = re.match(r"([A-Z/ ]+?)\s*([A-Z]?\s?\d[\d.]*(?:-\d+)*)", ident)
    if not m:
        return None
    num = re.escape(m.group(2)).replace(r"\ ", r"\s?")
    org = m.group(1).split("/")[0].strip()
    org = {"RIA R": "R", "RIA": "R"}.get(org, org)
    tail = r"(?![\d])(?!-\d)"
    return re.compile(rf"\b{re.escape(org)}(?:/[A-Z]+)*\s*[ -]?{num}{tail}", re.I)


def unece_re(n):
    return re.compile(rf"(?:\bR\s?{n}\b|regulation\s+(?:no\.?\s*)?{n}\b|/R{n:03d}|R{n}[er]\.pdf|r{n}r?\d*e\.pdf)", re.I)


def unga_re(a, b):
    return re.compile(rf"A/RES/{a}/{b}\b|res/{a}/{b}\b|\b{a}/{b}\b(?=.*resolution)|resolution\s+{a}/{b}\b", re.I)


# --------------------------------------------------------------- tf-idf trigrams

def grams(s):
    s = " " + re.sub(r"\s+", " ", str(s).lower()) + " "
    return {s[i:i + 3] for i in range(len(s) - 2)}


class TriIndex:
    def __init__(self, texts):
        self.docs = [grams(t) for t in texts]
        df = collections.Counter(g for d in self.docs for g in d)
        n = len(self.docs)
        self.idf = {g: math.log(n / c) for g, c in df.items()}
        self.inv = collections.defaultdict(list)
        for i, d in enumerate(self.docs):
            for g in d:
                self.inv[g].append(i)
        self.norm = [math.sqrt(sum(self.idf[g] ** 2 for g in d)) or 1 for d in self.docs]

    def query(self, q, k=10, max_df=2000):
        qg = grams(q)
        qn = math.sqrt(sum(self.idf.get(g, 0) ** 2 for g in qg)) or 1
        sc = collections.Counter()
        for g in qg:
            post = self.inv.get(g, []) if g in self.idf else []
            if len(post) > max_df:
                continue
            w = self.idf.get(g, 0) ** 2
            for i in post:
                sc[i] += w
        return [(i, s / (qn * self.norm[i])) for i, s in sc.most_common(k * 3)][:k]


# ------------------------------------------------------------------- candidates

def candidates(a):
    inst = pd.read_csv(a.instruments).fillna("")
    inst = inst[inst.n_citing_in >= a.min_in]
    f = pd.read_pickle(a.features)
    f = f.assign(title=f.title.fillna("").astype(str), link=f.link.fillna("").astype(str),
                 issuer=f.issuer.fillna("").astype(str))
    titles = (f.title + " " + f.get("f_title", pd.Series([""] * len(f))).fillna("").astype(str)).tolist()
    links = f.link.str.lower().tolist()
    idx = TriIndex(f.title.tolist())
    lower_titles = f.title.str.lower().tolist()
    out = open(os.path.join(a.out, "match_candidates.jsonl"), "w")
    for _, r in inst.iterrows():
        ck = r.cluster_key
        hits = {}

        def add(i, basis):
            if i not in hits or basis.startswith("identifier_in_link"):
                hits[i] = basis

        p = eu_parts(ck)
        if p:
            lre = eu_link_re(*p)
            for i, l in enumerate(links):
                if lre.search(l):
                    add(i, "identifier_in_link")
            for i, t in enumerate(f.title):
                if eu_title_hit(t, *p):
                    add(i, "identifier_in_title")
        elif ck.startswith("std:"):
            rx = std_re(ck[4:])
            if rx:
                for i, (t, l) in enumerate(zip(titles, links)):
                    if "doi.org" in l:
                        continue
                    if rx.search(t):
                        add(i, "identifier_in_title")
                    elif rx.search(l.replace("-", " ").replace("_", " ")) or rx.search(l):
                        add(i, "identifier_in_link")
        elif ck.startswith("unece:r"):
            rx = unece_re(int(ck[7:]))
            for i, (t, l) in enumerate(zip(f.title, links)):
                if rx.search(t) and re.search(r"un(ece)?|uniform provisions|regulation", t, re.I):
                    add(i, "identifier_in_title")
                elif "unece" in l and rx.search(l):
                    add(i, "identifier_in_link")
        elif ck.startswith("unga:"):
            x, y = ck[5:].split("/")
            rx = unga_re(x, y)
            for i, (t, l) in enumerate(zip(f.title, links)):
                if rx.search(t):
                    add(i, "identifier_in_title")
                elif re.search(rf"a/res/{x}/{y}\b|res/{x}/{y}\b", l):
                    add(i, "identifier_in_link")
        # title similarity, for everyone
        queries = [r.canonical_name] + [v for v in r.raw_variants.split(" | ") if v][:6]
        if r.identifier and not ck.startswith("name:"):
            queries.append(r.identifier)
        sims = collections.Counter()
        for q in queries:
            for i, s in idx.query(q, k=8):
                sims[i] = max(sims[i], s)
        for i, s in sims.most_common(12):
            if s >= 0.25:
                add(i, f"title_similarity:{s:.2f}")
        # titles that contain the name or a cited spelling verbatim
        n_sub = 0
        for q in {re.sub(r"\s*\(.*?\)\s*", " ", q).strip().lower() for q in queries[:7]}:
            if len(q) < 12:
                continue
            for i in [i for i, t in enumerate(lower_titles) if q in t][:25]:
                if i not in hits and n_sub < 25:
                    hits[i] = "title_contains"; n_sub += 1
        cands = []
        for i, basis in hits.items():
            row = f.iloc[i]
            cands.append({"key": row.key, "link": row.link, "title": row.title[:300], "issuer": row.issuer,
                          "type": str(row.get("type", "")), "basis": basis})
        # identifier hits first, then similarity
        cands.sort(key=lambda c: (not c["basis"].startswith("identifier"), c["basis"]))
        out.write(json.dumps({"canon_id": r.canon_id, "cluster_key": ck, "name": r.canonical_name,
                              "identifier": r.identifier, "jurisdiction": r.jurisdiction,
                              "variants": r.raw_variants, "cands": cands[:60]}, ensure_ascii=False) + "\n")
    out.close()


# ---------------------------------------------------------------------- confirm

CONF_SYS = """You check whether web links in a corpus ARE a given legal or technical instrument.
A link IS the instrument if it is the instrument's own text (any language, original or consolidated version,
official journal publication, PDF) or the official page of that instrument (e.g. the ISO catalogue page of
the standard, the UN treaty page, the legislation database entry). A national verbatim adoption of an
international standard (e.g. "EN ISO 10218-1", "KS B ISO 10218-1") counts with confidence "medium".
A link is NOT the instrument if it is: an act that amends, implements, supplements or corrects it; a proposal
or draft of it (unless the instrument itself is the proposal/bill); a different part, protocol or annex
published separately; guidance, FAQ, summary, explainer, news, blog, academic paper or commentary about it;
another country's law; a different edition is fine (same instrument).
Return JSON {"matches": [{"i": <number>, "confidence": "high"|"medium"}]} listing only candidates that ARE the
instrument; "high" when title/link make it certain, "medium" when probable. Return {"matches": []} if none."""


def confirm(a):
    sys.path.insert(0, a.helpers)
    import pa_common as pc
    logp = os.path.join(a.out, "match_log.jsonl")
    done, spent = set(), 0.0
    if os.path.exists(logp):
        for l in open(logp):
            x = json.loads(l); done.add(x["canon_id"]); spent += x.get("cost") or 0
    fout = open(logp, "a")
    jobs = [json.loads(l) for l in open(os.path.join(a.out, "match_candidates.jsonl"))]
    jobs = [j for j in jobs if j["cands"] and j["canon_id"] not in done]
    print(len(jobs), "instruments to confirm; spent so far", round(spent, 4))
    from concurrent.futures import ThreadPoolExecutor

    def run(j):
        lines = [f'{i}. {c["title"][:200]} | {c["link"][:200]} | issuer: {c["issuer"][:60]}'
                 for i, c in enumerate(j["cands"])]
        user = (f'Instrument: {j["name"]}\nIdentifier: {j["identifier"] or "-"}\nJurisdiction: {j["jurisdiction"]}\n'
                f'Also cited as: {j["variants"][:500]}\n\nCandidates:\n' + "\n".join(lines))
        res = pc.ask(a.model, CONF_SYS, user, max_tokens=a.max_tokens)
        if "error" in res:
            return None
        ms = []
        for m in res["answer"].get("matches", []):
            try:
                i = int(m.get("i"))
            except (TypeError, ValueError):
                continue
            if 0 <= i < len(j["cands"]):
                ms.append({"key": j["cands"][i]["key"], "confidence": m.get("confidence", "medium")})
        return {"canon_id": j["canon_id"], "matches": ms, "cost": res.get("cost") or 0}

    with ThreadPoolExecutor(a.workers) as ex:
        for rec in ex.map(run, jobs):
            if rec:
                spent += rec["cost"]
                fout.write(json.dumps(rec, ensure_ascii=False) + "\n"); fout.flush()
    print("spent", round(spent, 4))


# ------------------------------------------------------------------------ write

def write(a):
    inst = pd.read_csv(a.instruments).fillna("")
    cands = {j["canon_id"]: j for j in map(json.loads, open(os.path.join(a.out, "match_candidates.jsonl")))}
    conf = {}
    for l in open(os.path.join(a.out, "match_log.jsonl")):
        x = json.loads(l); conf[x["canon_id"]] = {m["key"]: m["confidence"] for m in x["matches"]}
    ov = json.load(open(a.overrides)) if a.overrides and os.path.exists(a.overrides) else {}
    drop = {tuple(x) for x in ov.get("drop", [])}
    drop_sub = [(c, sub.lstrip("?")) for c, sub in ov.get("drop_link_contains", [])]
    downgrade = set(ov.get("downgrade", []))
    rows = []
    for cid, j in cands.items():
        ok = conf.get(cid, {})
        for c in j["cands"]:
            if c["key"] not in ok or (cid, c["key"]) in drop:
                continue
            if any(cid == dc and sub in c["link"] for dc, sub in drop_sub):
                continue
            basis = c["basis"] if c["basis"].startswith("identifier") else "llm_confirmed"
            if c["basis"] == "title_contains" or (c["basis"].startswith("title_similarity")
                                                  and float(c["basis"].split(":")[1]) >= 0.6):
                basis = "title_match"
            rows.append({"canon_id": cid, "key": c["key"], "link": c["link"], "title": c["title"],
                         "match_basis": basis,
                         "confidence": "medium" if cid in downgrade else ok[c["key"]]})
    for x in ov.get("add", []):
        rows.append(x)
    m = pd.DataFrame(rows, columns=["canon_id", "key", "link", "title", "match_basis", "confidence"])
    m = m.drop_duplicates(["canon_id", "key"])
    order = {c: i for i, c in enumerate(inst.canon_id)}
    m = m.assign(_o=m.canon_id.map(order)).sort_values(["_o", "confidence", "match_basis"]).drop(columns="_o")
    m.to_csv(os.path.join(a.out, "corpus_matches.csv"), index=False)
    have = set(m.canon_id)
    urls = ov.get("official_url", {})
    g = inst[~inst.canon_id.isin(have)][["canon_id", "canonical_name", "identifier", "jurisdiction", "kind",
                                         "about_physical_ai", "n_citing_in"]].copy()
    g["official_url"] = g.canon_id.map(lambda c: urls.get(c, ""))
    g.to_csv(os.path.join(a.out, "gaps.csv"), index=False)
    print(len(m), "matches for", len(have), "instruments;", len(g), "gaps")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=["candidates", "confirm", "write"])
    ap.add_argument("--instruments"); ap.add_argument("--features"); ap.add_argument("--out", required=True)
    ap.add_argument("--helpers"); ap.add_argument("--model", default="anthropic/claude-haiku-5.5")
    ap.add_argument("--budget", type=float, default=1.0); ap.add_argument("--min-in", type=int, default=3)
    ap.add_argument("--workers", type=int, default=6); ap.add_argument("--max-tokens", type=int, default=1500)
    ap.add_argument("--overrides")
    a = ap.parse_args()
    {"candidates": candidates, "confirm": confirm, "write": write}[a.stage](a)


if __name__ == "__main__":
    main()
