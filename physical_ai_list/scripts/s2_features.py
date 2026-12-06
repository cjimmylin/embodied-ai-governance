"""Stage 2a: one row of evidence per distinct link, and the routing decision.

Usage: python3 -I s2_features.py <decisions.pkl> <fetch_dir> <triage.jsonl> <handoff_dir> <out_dir>

Joins, per link: the listing; today's fetch (status, text length); physical-AI
lexicon counts in the listing and in the full text; the listing screen (stage 1);
and the earlier thread's findings (5 Dec fetch result, Jev link and full-text
verdicts, Jev and router physical-AI and governance answers) for comparison only.

Routes each link to one of:
  read          it has text with a physical-AI signal: goes to the readers
  no_signal     it has text, but nothing in the text or listing points to physical AI
  repair        no usable text, and the listing points to physical-AI governance
  repair_maybe  no usable text; the listing is a kind of instrument that often has a part on physical AI
  drop_no_text  no usable text and nothing in the listing points to physical AI
Writes <out_dir>/features.pkl, features.csv and items_read.jsonl.
"""
import json, os, re, sys
from multiprocessing import Pool

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pa_common as pc  # noqa: E402

BLOCK = re.compile(r"enable javascript|javascript is (disabled|required)|access denied|are you a robot|"
                   r"verify you are human|checking your browser|just a moment|captcha|request blocked|"
                   r"403 forbidden|page not found|404 not found|error 404|no longer available|"
                   r"temporarily unavailable|cookies? (must be|are) enabled|unusual traffic", re.I)
MIN_WORDS, MIN_CHARS_CJK = 60, 200


def text_feats(args):
    k, path = args
    try:
        t = pc.read_gz(path)
    except OSError:
        return k, None
    st = pc.hit_stats(t)
    head = t[:1500]
    return k, {"chars": len(t), "words": len(t.split()), "n_strong": st["n_strong"], "n_weak": st["n_weak"],
               "density": st["density"], "spread": st["spread"],
               "families": json.dumps(st["by_family"], ensure_ascii=False),
               "blockish": bool(BLOCK.search(head)) and len(t) < 3000}


def rank(r):
    """Order fetch records of one link: one that opened beats one that did not, then more text."""
    if r is None:
        return (-1, -1, -1)
    st = r.get("status")
    return (int(bool(st) and st < 400), int(bool(r.get("reextracted"))), r.get("text_words") or 0)


def main():
    dec_path, fetch_dir, triage_path, handoff, out = sys.argv[1:6]
    os.makedirs(out, exist_ok=True)
    D = pd.read_pickle(dec_path)
    F = D[D["First row for this link"] == True].copy()  # noqa: E712
    F["key"] = F.Link.map(pc.key)
    keep = ["key", "Link", "Title", "Country or body", "Type", "Region", "Found by", "Stage",
            "Why it stopped here", "Rubric result", "Rubric's reason", "Team: Physical AI", "Team: Tier",
            "Dataset ID", "Fetch result (5 Dec)", "Final address", "Jev 1.14: link matches",
            "Jev 1.14: full text", "Jev 1.14: page kind (re-fetch)", "Passes filter 2: full text",
            "Jev 1.14: governance document", "Jev 1.14: about AI", "Jev 1.14: physical AI",
            "Router: governance document", "Router: kind of document", "Router: physical AI relevance",
            "Rows with this link"]
    F = F[keep].rename(columns={"Link": "link", "Title": "title", "Country or body": "issuer", "Type": "type",
                                "Region": "region"})
    regions = D.groupby(D.Link.map(pc.key)).Region.agg(lambda s: "; ".join(sorted(set(s))))
    F["regions_all"] = F.key.map(regions)

    # today's fetch
    recs = {}
    for fn in sorted(os.listdir(fetch_dir)):
        if fn.startswith("fetch") and fn.endswith(".jsonl"):
            for l in open(os.path.join(fetch_dir, fn)):
                try:
                    r = json.loads(l)
                except json.JSONDecodeError:
                    continue
                if rank(r) >= rank(recs.get(r["key"])):  # keep the best answer of all passes
                    recs[r["key"]] = r
    for c in ("status", "final_url", "kind", "content_type", "error", "text_words", "text_chars"):
        F["f_" + c] = F.key.map(lambda k, c=c: (recs.get(k) or {}).get(c))
    F["f_title"] = F.key.map(lambda k: (recs.get(k) or {}).get("title"))

    # lexicon in the listing (title and link) and in the text
    tl = F.title.fillna("").astype(str) + " || " + F.link.astype(str).str.replace(r"[-_/+%.=?&]", " ", regex=True)
    st = tl.map(pc.hit_stats)
    F["t_strong"] = st.map(lambda s: s["n_strong"]); F["t_weak"] = st.map(lambda s: s["n_weak"])
    jobs = [(k, os.path.join(fetch_dir, "texts", k + ".txt.gz")) for k in F.key
            if os.path.exists(os.path.join(fetch_dir, "texts", k + ".txt.gz"))]
    with Pool(4) as p:
        tf = dict(p.imap_unordered(text_feats, jobs, chunksize=50))
    for c in ("chars", "words", "n_strong", "n_weak", "density", "spread", "families", "blockish"):
        F["x_" + c] = F.key.map(lambda k, c=c: (tf.get(k) or {}).get(c))

    # listing screen
    tri = pc.load_answers(triage_path)
    F["tri_pa"] = F.key.map(lambda k: (tri.get(k) or {}).get("answer", {}).get("pa"))
    F["tri_gov"] = F.key.map(lambda k: (tri.get(k) or {}).get("answer", {}).get("gov"))
    F["tri_why"] = F.key.map(lambda k: (tri.get(k) or {}).get("answer", {}).get("why"))

    # earlier thread's physical-AI levels (both models), for comparison
    for name, fn in (("jev_pa", "jev114/physical_jev114.jsonl"), ("router_pa", "jev114/physical_router.jsonl"),
                     ("router_pa_old", "router/physical.jsonl"), ("jev_pa_old", "router/jev114_physical_ai.jsonl")):
        a = pc.load_answers(os.path.join(handoff, fn))
        F[name] = F.key.map(lambda k, a=a: (a.get(k) or {}).get("answer", {}).get("physical_ai_relevance"))
    F["prior_pa"] = F[["jev_pa", "router_pa", "router_pa_old", "jev_pa_old"]].apply(
        lambda r: next((v for v in ("central", "relevant", "passing", "irrelevant")
                        if v in set(r.dropna())), None), axis=1)  # the highest level any earlier answer gave

    # usable text?
    cjk = F.x_chars.fillna(0) >= MIN_CHARS_CJK
    F["has_text"] = ((F.f_status.fillna(0).astype(float) < 400) & (F.f_status.notna())
                     & ((F.x_words.fillna(0) >= MIN_WORDS) | (cjk & (F.x_words.fillna(0) < MIN_WORDS)
                                                              & (F.x_chars.fillna(0) > 12 * F.x_words.fillna(0))))
                     & ~F.x_blockish.fillna(False).astype(bool))
    listing_pa = F.tri_pa.isin(["central", "section"]) | (F.t_strong > 0)
    prior_pa = F.prior_pa.isin(["central", "relevant"])
    ns = F.x_n_strong.fillna(0)
    signal = (ns >= 3) | ((ns >= 1) & (listing_pa | prior_pa)) | (F.tri_pa.isin(["central", "section"])) | prior_pa \
        | ((ns >= 2) & (F.x_words.fillna(0) < 1500))
    gov_ok = ~F.tri_gov.isin(["technical"])
    route = pd.Series("drop_no_text", index=F.index)
    route[F.has_text & signal] = "read"
    route[F.has_text & ~signal] = "no_signal"
    route[~F.has_text & listing_pa & gov_ok] = "repair"
    route[~F.has_text & ~listing_pa & (F.tri_pa == "possible") & (F.tri_gov == "instrument")] = "repair_maybe"
    route[~F.has_text & listing_pa & ~gov_ok] = "drop_technical_no_text"
    F["route"] = route
    F.to_pickle(os.path.join(out, "features.pkl"))
    F.to_csv(os.path.join(out, "features.csv"), index=False)
    with open(os.path.join(out, "items_read.jsonl"), "w") as f:
        for _, r in F[F.route == "read"].iterrows():
            f.write(json.dumps({"key": r.key, "link": r.link, "title": r.title, "issuer": r.issuer,
                                "type": r.type, "region": r.regions_all,
                                "text_path": os.path.join(fetch_dir, "texts", r.key + ".txt.gz"),
                                "text_source": ""}, ensure_ascii=False, default=str) + "\n")
    print(F.route.value_counts().to_string())
    print(pd.crosstab(F.route, F.type).to_string())


if __name__ == "__main__":
    main()
