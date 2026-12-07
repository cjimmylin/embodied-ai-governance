"""Stage 5: one final record per distinct link, the lists, and the workbook.

Usage: python3 -I s5_assemble.py <work_dir> <out_dir> [--cite <cite_dir>] [--audit <audit.json>]
                                 [--saved <saved_matches.csv>] [--gapread <dir>]

Second-pass reads are merged from every <work_dir>/second/<name>/ that holds dec.pkl (the
decisions of s4_decide.py) and info.csv (key, cls, url, via): texts obtained after the
first assembly through another route (open scholarly indexes, another copy found by web
search, an official alternative address, a copy the team saved). cls is the kind of text:
open, official, elsewhere, saved, earlier (full texts) or abstract. "earlier" marks texts the
earlier pass fetched with a browser-like identity; they are used only where the team has
agreed to it, and the lists name that source.
--gapread names the folder in which the cited instruments the collection lacks (list F)
were fetched and read (map.pkl, dec.pkl): the verdicts are added to list F.

--saved names a table (Link, saved text, saved words) of links for which the team keeps
its own saved text; lists B and D then show where such a text exists. The saved copies
themselves are read as a second-pass set of the kind "saved".

<work_dir> holds what the earlier stages wrote: run3/features.pkl, read/main.pkl,
read/alt.pkl, run2/items_alt.jsonl, repair/repair.jsonl, render/render.jsonl,
follow/follow.jsonl and, if a web search for new addresses of dead links was run,
search/results.csv (key, outcome, new_url, same_as_listed, opened) with search/dec.pkl
(decisions on the texts found at the new addresses). Writes to <out_dir>: final.pkl (every link), one CSV per list,
physical_ai_governance_list.xlsx and counts.json (aggregate counts only).

Lists
  A  Verified: the document was read (from the link itself or an official or open copy),
     physical AI is central or a substantial part, it is an instrument, official
     guidance, governance analysis or stakeholder position, it holds specific governance
     content, and a quote from it was checked against its text.
  B  Relevant, full text not open: only an abstract, catalogue record or landing page
     could be read (paywalled papers, standards that are sold, pages whose document
     could not be reached).
  C  Relevant but general: the document was read; it concerns governing physical AI
     only in general terms.
  D  Relevant by its listing, could not be read: the link refuses automated readers, is
     dead or gives no text, and no other copy was found.
  E  Framework instruments: laws, treaties and standards that the list-A sources cite
     most often and that the collection holds; many are horizontal and say little about
     physical AI themselves (from the citation-mining step, --cite).
  F  Cited but not held: instruments at least three list-A sources cite that the
     collection lacks.
  X  Everything else, with the reason.
"""
import argparse, hashlib, json, os, re, sys, unicodedata, glob
from collections import Counter, defaultdict

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pa_common as pc  # noqa: E402

FULL = {"official", "open", "rendered", "followed", "link_itself", "found", "elsewhere", "saved", "earlier"}  # alternative texts that are the document


def last(path):
    d = {}
    if os.path.exists(path):
        for l in open(path):
            try:
                r = json.loads(l)
            except json.JSONDecodeError:
                continue
            d[r["key"]] = r
    return d


def squash(s):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", str(s)).lower())


def link_status(r):
    st = r.f_status
    if r.has_text:
        return "opens"
    if pd.isna(st):
        return "no answer (timeout or connection error)"
    st = int(st)
    if st < 400 and st != 202:
        return "opens, but gives an automated reader no text"
    if st in (202, 401, 403, 405, 406, 418, 429, 999):
        return "refuses automated readers (should open in a browser)"
    if st in (404, 410):
        return "page not found"
    return f"site error (HTTP {st})"


def out_reason(d):
    if d.get("text_kind") in ("error_or_blocked", "landing_or_menu") and d.get("pa_relevance") not in pa_ok:
        return "The link opens an error page, a menu or an unrelated page"
    if d.get("pa_relevance") == "passing":
        return "Physical AI is mentioned only in passing"
    if d.get("pa_relevance") == "irrelevant":
        return "Not about physical AI"
    return {"technical_or_scientific": "Technical or scientific work without governance content",
            "news_or_promo": "News, press or promotional item",
            "none": "Not a document about governance"}.get(d.get("role"), "No governance content about physical AI")


JUR = {"UK": "GB", "EL": "GR", "EUROPEAN UNION": "EU", "INTERNATIONAL": "INT", "GLOBAL": "INT", "UN": "INT"}


def jurisdictions(s):
    out = []
    for x in str(s or "").split(";"):
        x = JUR.get(x.strip().upper(), x.strip().upper())
        if x and x not in out and x not in ("NONE", "N/A", "UNKNOWN"):
            out.append(x)
    return "; ".join(sorted(out))


def year(v):
    m = re.search(r"(1[89]|20)\d\d", str(v or ""))
    return m.group(0) if m else ""


pa_ok = {"central", "relevant"}
CELEX = re.compile(r"(?:CELEX[:=%3A]+|/celex/)0?([1-9E][0-9]{4}[A-Z]{1,2}[0-9]{4})", re.I)
DOI = re.compile(r"(10\.\d{4,9}/[^\s\"<>?#]+)", re.I)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work"); ap.add_argument("out")
    ap.add_argument("--cite"); ap.add_argument("--audit"); ap.add_argument("--saved"); ap.add_argument("--gapread")
    a = ap.parse_args()
    W = a.work
    os.makedirs(a.out, exist_ok=True)
    F = pd.read_pickle(f"{W}/run3/features.pkl").set_index("key", drop=False)
    M = pd.read_pickle(f"{W}/read/main.pkl").set_index("key")
    A = pd.read_pickle(f"{W}/read/alt.pkl").set_index("key")
    alt_items = {json.loads(l)["key"]: json.loads(l) for l in open(f"{W}/run2/items_alt.jsonl")}
    rep, ren, fol = last(f"{W}/repair/repair.jsonl"), last(f"{W}/render/render.jsonl"), last(f"{W}/follow/follow.jsonl")

    srch, SDec = {}, pd.DataFrame()
    if os.path.exists(f"{W}/search/results.csv"):
        srch = pd.read_csv(f"{W}/search/results.csv").fillna("").set_index("key").to_dict("index")
        SDec = pd.read_pickle(f"{W}/search/dec.pkl").set_index("key")

    second = {}  # key -> (decision, kind of text, address, how it was obtained); full texts win
    # sets in name order, the earlier pass's own fetch last, so that on a tie another route keeps the entry
    for d in sorted(glob.glob(f"{W}/second/*/"), key=lambda x: (os.path.basename(x.rstrip("/")) == "earlier", x)):
        if not (os.path.exists(d + "dec.pkl") and os.path.exists(d + "info.csv")):
            continue
        dec = pd.read_pickle(d + "dec.pkl").set_index("key")
        for i in pd.read_csv(d + "info.csv").fillna("").itertuples():
            if i.key not in dec.index:
                continue
            new = (dec.loc[i.key].to_dict(), i.cls, i.url, i.via)
            old = second.get(i.key)
            better = lambda x: (x[0]["verdict"] == "IN" and x[1] in FULL,  # noqa: E731
                                x[1] in FULL and x[0].get("text_kind") == "document",
                                x[0].get("text_kind") in ("document", "summary_or_abstract"))
            if not old or better(new) > better(old):
                second[i.key] = new

    rows = []
    for k, r in F.iterrows():
        m = M.loc[k].to_dict() if (k in M.index and r.has_text) else None
        al = A.loc[k].to_dict() if k in A.index else None
        cls_alt = alt_items.get(k, {}).get("alt_class")
        sr = srch.get(k, {})
        if k in SDec.index and not (al and al["verdict"] == "IN"):  # the text at a new address found by web search
            al, cls_alt = SDec.loc[k].to_dict(), "found"
        sec = second.get(k)
        real = ("document", "summary_or_abstract")  # the text read is the source, not an error or menu page
        if sec and not (m and m["verdict"] == "IN") and not (al and al["verdict"] == "IN" and cls_alt in FULL) \
                and (not al or al.get("text_kind") not in real
                     or (sec[1] in FULL and sec[0].get("text_kind") == "document")):
            # a full text replaces an abstract; an abstract, or a copy that turns out to be a summary, an error
            # page or a menu, only fills a gap (nothing read before, or only an error or menu page)
            al, cls_alt = sec[0], sec[1]
        else:
            sec = None
        if al and al["verdict"] == "UNDECIDED":
            al["verdict"] = "THIN"
        if m and m["verdict"] == "UNDECIDED":
            m["verdict"] = "THIN"
        use, read_from, lst, reason = None, "", "X", ""
        if m and m["verdict"] == "IN":
            use, read_from, lst = m, "the link itself", "A"
        elif al and al["verdict"] == "IN" and cls_alt in FULL:
            use, read_from, lst = al, al.get("text_source") or "the link itself", "A"
        elif (m and m["verdict"] == "THIN") or (al and al["verdict"] in ("THIN", "IN")):
            cand = [x for x in (m, al) if x and x["verdict"] in ("THIN", "IN")]
            use = cand[0]
            read_from = "the link itself" if use is m else (al.get("text_source") or "")
            general = use.get("text_kind") == "document" and not (use is al and cls_alt in ("abstract", "catalogue"))
            lst = "C" if general else "B"
        elif r.route == "repair" and not r.has_text and not (
                al and al["verdict"] == "OUT" and al.get("text_kind") in ("document", "summary_or_abstract")):
            lst = "D"  # (an abstract or copy that was read and judged off topic goes to X instead)
        else:
            if m:
                reason = out_reason(m)
            elif al:
                reason = out_reason(al) + " (judged from " + {
                    "abstract": "its abstract", "catalogue": "its catalogue record", "open": "an open-access copy",
                    "official": "an official copy", "rendered": "the page as a browser builds it",
                    "followed": "the document the page links to", "found": "its new address",
                    "elsewhere": "another copy found by web search", "saved": "the copy the team saved",
                    "earlier": "the text the earlier pass fetched on 5 December"}.get(
                        cls_alt, "another copy") + ")"
            else:
                reason = {
                    "no_signal": "Opened: physical AI is not mentioned in the text or listing, or only once or twice",
                    "drop_no_text": "No readable text, and the listing does not point to physical AI",
                    "drop_technical_no_text": "No readable text; the listing is a technical paper with no governance angle",
                    "repair_maybe": "No readable text; a general instrument whose listing does not mention physical AI",
                    "repair": "No readable text",
                    "read": "Not decided"}.get(r.route, r.route)
        rp, rn, fo = rep.get(k, {}), ren.get(k, {}), fol.get(k, {})
        alt_url = ""
        if sec:
            alt_url = sec[2]
        elif cls_alt in ("official", "open", "abstract", "catalogue"):
            alt_url = rp.get("resolved_url", "")
        elif cls_alt == "followed":
            alt_url = fo.get("resolved_url", "")
        elif cls_alt == "found":
            alt_url = sr.get("new_url", "")
        status = "opens (text built by script)" if (rn.get("route") == "rendered" and not r.has_text) else link_status(r)
        opened_5dec = str(r.get("Fetch result (5 Dec)", "")).startswith("opened")
        dead = status.startswith(("page not found", "no answer", "site error")) and not opened_5dec
        candidate = ""  # an address a web search gave that the automated reader could not open
        if sr and not sr.get("opened") and sr.get("outcome") in ("found_verified", "found_blocked"):
            if sr.get("same_as_listed"):
                dead = False
                status = "no answer to the automated reader; search engines still list the address"
            else:
                candidate = sr.get("new_url", "")
        if not dead:
            best, repair_note = r.link, ""
        elif cls_alt == "found" and alt_url:
            best, repair_note = alt_url, "dead link replaced by a new address found by web search"
        elif alt_url and cls_alt in ("official", "open", "followed", "elsewhere"):
            best, repair_note = alt_url, "dead link replaced by " + (
                (sec[3] if sec else "") or rp.get("via") or fo.get("via") or "another copy")
        elif alt_url and cls_alt in ("abstract", "catalogue"):
            best, repair_note = alt_url, "dead link replaced by the record the abstract was read from"
        elif rp.get("archive_url"):
            best, repair_note = rp["archive_url"], "dead link replaced by the Internet Archive copy (not read here)"
        else:
            best, repair_note = "", "dead link, no working copy found"
        if lst == "A" and cls_alt in ("saved", "earlier") and use is al and not best:
            lst = "B"  # verified in a text held from before, but there is no working address to give
        if sec and not (use is al or (use is None and lst == "X" and not m)):
            sec = None  # the second-pass text did not decide this link
        row = {"key": k, "list": lst, "reason_excluded": reason,
               "title_listed": r.title, "link": r.link, "link_to_use": best, "link_status": status,
               "opened_on_5_dec": opened_5dec, "link_repair": repair_note,
               "other_copy": alt_url if alt_url and alt_url != best else "",
               "archive_copy": rp.get("archive_url", ""), "candidate_address": candidate,
               "search_outcome": sr.get("outcome", ""), "read_from": read_from,
               "second_pass": sec[3] if sec else "",
               "catalogue_issuer": r.issuer, "catalogue_type": r.type, "regions": r.regions_all,
               "listing_screen": f"{r.tri_pa}/{r.tri_gov}", "terms_in_text": r.x_n_strong,
               "team_stage": r.get("Stage"), "team_tier": r.get("Team: Tier"),
               "earlier_router": f"{r.get('Router: governance document')}/{r.get('Router: physical AI relevance')}"
               if pd.notna(r.get("Router: governance document")) else "",
               "earlier_jev": f"{r.get('Jev 1.14: governance document')}/{r.get('Jev 1.14: physical AI')}"
               if pd.notna(r.get("Jev 1.14: governance document")) else "",
               "route": r.route, "rows_with_link": r.get("Rows with this link"),
               "oa_title": (rp.get("openalex") or {}).get("oa_title", ""),
               "oa_venue": (rp.get("openalex") or {}).get("venue", ""),
               "oa_year": (rp.get("openalex") or {}).get("year", ""),
               "oa_status": (rp.get("openalex") or {}).get("oa_status", ""),
               "doi": (rp.get("openalex") or {}).get("doi", "") or "",
               "iso_reference": rp.get("iso_reference", "")}
        if use:
            for f in ("verdict", "basis", "votes", "text_kind", "matches_listing", "pa_relevance", "role",
                      "pa_governance_content", "document_form", "legal_force", "issuer_type", "year", "systems",
                      "jurisdictions", "issuer_read", "title_found", "gist", "n_quotes_verified", "text_path"):
                row[f] = use.get(f)
            row["jurisdictions"], row["year"] = jurisdictions(row["jurisdictions"]), year(row["year"])
            row["systems"] = "; ".join(sorted({{"maritime_rail": "maritime_or_rail"}.get(x, x)
                                               for x in str(row["systems"] or "").split("; ") if x}))
            q = list(use.get("quotes") or [])
            for i in range(3):
                row[f"quote_{i + 1}"] = q[i] if i < len(q) else ""
            row["cited_instruments"] = "; ".join(use.get("cited_instruments") or [])
        rows.append(row)
    R = pd.DataFrame(rows).set_index("key", drop=False)
    def pick_title(t, tl):
        """The title as read in the text; the listed one where none was read, or where what
        was read is only a short code (a bill number) and the listing says more."""
        t = t.strip() if isinstance(t, str) else ""
        if not t or (len(t) < 12 and t.isascii() and isinstance(tl, str) and len(tl) > len(t)):
            return tl
        return t

    R["title"] = [pick_title(t, tl) for t, tl in zip(R.title_found, R.title_listed)]
    R["listing_note"] = ["The text at the link is a different document from the one listed: the entry "
                         "describes what was read" if ml == "no" else "" for ml in R.matches_listing]

    # ---- same document under several links (lists A, B, C): keep one, note the others
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    groups = defaultdict(list)
    for k, r in R[R.list.isin(["A", "B", "C"])].iterrows():
        ids = set()
        for u in (r.link, r.other_copy, F.loc[k].f_final_url):
            if isinstance(u, str) and u:
                ids.add("url:" + pc.norm(re.sub(r"[?&](utm_[^&]+|ref=[^&]+|trk=[^&]+|pk_[^&]+)", "", u)))
                mm = CELEX.search(u)
                if mm:
                    ids.add("celex:" + mm.group(1).upper())
                mm = DOI.search(u)
                if mm:
                    ids.add("doi:" + mm.group(1).lower().rstrip(".,;)/"))
        if r.doi:
            ids.add("doi:" + str(r.doi).lower())
        t = squash(r.title_found if isinstance(r.title_found, str) else "")
        if len(t) >= 30 and r.matches_listing != "no":
            ids.add(f"title:{t[:120]}|{str(r.year)[:4]}")
        tp = r.get("text_path")
        if isinstance(tp, str) and os.path.exists(tp):
            s = squash(pc.read_gz(tp)[:60000])
            if len(s) >= 6000:
                ids.add("text:" + hashlib.sha1(s[1000:5000].encode()).hexdigest())
        for i in ids:
            groups[i].append(k)
    for ks in groups.values():
        for k in ks[1:]:
            parent[find(k)] = find(ks[0])
    comp = defaultdict(list)
    for k in R[R.list.isin(["A", "B", "C"])].index:
        comp[find(k)].append(k)
    rank = {"A": 0, "B": 1, "C": 2}
    R["same_document_as"] = ""
    R["other_links_same_document"] = ""
    for ks in comp.values():
        if len(ks) < 2:
            continue
        ks.sort(key=lambda k: (rank[R.at[k, "list"]], R.at[k, "link_status"] != "opens",
                               "/EN/" not in str(R.at[k, "link"]).upper(), R.at[k, "basis"] != "2 of 2 readers",
                               len(str(R.at[k, "link"]))))
        R.at[ks[0], "other_links_same_document"] = " ; ".join(R.at[k, "link"] for k in ks[1:])
        for k in ks[1:]:
            R.at[k, "same_document_as"] = ks[0]

    # ---- framework instruments from citation mining
    E = pd.DataFrame()
    G = pd.DataFrame()
    if a.cite and os.path.exists(f"{a.cite}/corpus_matches.csv"):
        ins = pd.read_csv(f"{a.cite}/instruments.csv").set_index("canon_id")
        cm = pd.read_csv(f"{a.cite}/corpus_matches.csv")
        cm = cm[cm.key.isin(R.index)]
        R["cited_as"] = R.key.map(cm.groupby("key").canon_id.first()).fillna("")
        R["cited_by_n_listed"] = R.cited_as.map(ins.n_citing_in).fillna(0).astype(int)
        e = []
        for cid, g in cm.groupby("canon_id"):
            if cid not in ins.index:
                continue
            ks = list(g.key)
            in_a = [k for k in ks if R.at[k, "list"] == "A"]
            ks.sort(key=lambda k: (R.at[k, "link_status"] != "opens", "/EN/" not in str(R.at[k, "link"]).upper(),
                                   len(str(R.at[k, "link"]))))
            i = ins.loc[cid]
            e.append({"canon_id": cid, "instrument": i.canonical_name, "identifier": i.identifier,
                      "jurisdiction": i.jurisdiction, "kind": i.kind, "about_physical_ai": i.about_physical_ai,
                      "cited_by_n_listA_sources": i.n_citing_in, "already_in_list_A": bool(in_a),
                      "link_to_use": R.at[ks[0], "link_to_use"] or R.at[ks[0], "link"],
                      "link_status": R.at[ks[0], "link_status"], "links_in_collection": len(ks),
                      "status_of_those_links": "; ".join(sorted({R.at[k, "list"] for k in ks})), "key": ks[0]})
        E = pd.DataFrame(e).sort_values("cited_by_n_listA_sources", ascending=False)
        if os.path.exists(f"{a.cite}/gaps.csv"):
            G = pd.read_csv(f"{a.cite}/gaps.csv").sort_values("n_citing_in", ascending=False)
            if os.path.exists(f"{a.cite}/gap_urls.csv"):  # addresses looked up for the gaps, each checked once
                u = pd.read_csv(f"{a.cite}/gap_urls.csv").fillna("").set_index("canon_id")
                G["official_url"] = [u.url.get(c, "") or (o if isinstance(o, str) else "")
                                     for c, o in zip(G.canon_id, G.official_url)]
                for col in ("http_status", "source_kind", "confidence", "note"):
                    G[col] = G.canon_id.map(u[col]).fillna("")
        if len(G):
            G["suggestion"] = ["Add to the collection: it is about physical AI" if x == "specific" else
                               "Background instrument (horizontal)" for x in G.about_physical_ai]
            G["checked"], G["gist"], G["quote"], G["read_from"] = "", "", "", ""
            if a.gapread:  # the instruments were fetched from their official address and read like any source
                gm, gd = None, []
                for d in a.gapread.split(","):
                    if os.path.exists(f"{d}/map.pkl"):
                        gm = pd.read_pickle(f"{d}/map.pkl").set_index("canon_id").key
                    if os.path.exists(f"{d}/dec.pkl"):
                        gd.append(pd.read_pickle(f"{d}/dec.pkl"))
                gd = pd.concat(gd).drop_duplicates("key", keep="last").set_index("key")
                for i, g in G.iterrows():
                    k = gm.get(g.canon_id)
                    if k is None or k not in gd.index:
                        G.at[i, "checked"] = ("Not read: no address found" if not g.official_url else
                                              "Not read: the address refuses automated readers, or the text is sold")
                        continue
                    d = gd.loc[k]
                    if d.verdict == "IN":
                        G.at[i, "checked"] = "Verified: read in full, quote checked"
                        G.at[i, "gist"] = d.gist or ""
                        G.at[i, "quote"] = (list(d.quotes or []) + [""])[0]
                        G.at[i, "suggestion"] = "Add to the collection: verified here"
                    elif d.text_kind != "document":
                        G.at[i, "checked"] = "Read: the address gave only a landing page or summary"
                    else:
                        G.at[i, "checked"] = "Read in full: little that is specific to physical AI"
                    src = str(d.get("text_source") or "")
                    G.at[i, "read_from"] = src.split(": ", 1)[1] if ": " in src else ""
            held = [R.at[pc.key(u), "list"] if u and pc.key(u) in R.index else "" for u in G.official_url]
            G["in_collection"] = [f"The collection has this address after all (list {x})" if x else "" for x in held]
            G["_v"] = G.checked.str.startswith("Verified")
            G = G.sort_values(["_v", "about_physical_ai", "n_citing_in"], ascending=[False, False, False]).drop(columns="_v")
        E = E.rename(columns=NAMES_E)
        G = G.rename(columns=NAMES_E)
    else:
        R["cited_as"] = ""; R["cited_by_n_listed"] = 0

    R["team_saved_words"] = 0
    if a.saved and os.path.exists(a.saved):
        sv = pd.read_csv(a.saved)
        sv = sv[sv["saved text"] == True]  # noqa: E712
        R["team_saved_words"] = R.key.map(sv.assign(key=sv.Link.map(pc.key)).groupby("key")["saved words"].max()
                                          ).fillna(0).astype(int)

    R.to_pickle(f"{a.out}/final.pkl")

    # ---- sheets
    def tidy(df, cols):
        df = df[[c for c in cols if c in df.columns]].copy()
        if "year" in df.columns:
            df["year"] = pd.to_numeric(df.year, errors="coerce").astype("Int64")
        return df.rename(columns=NAMES)

    role_order = {"instrument": 0, "official_guidance": 1, "governance_analysis": 2, "position": 3}
    core = ["title", "issuer_read", "issuer_type", "jurisdictions", "regions", "year", "document_form", "role",
            "legal_force", "systems", "pa_relevance", "gist", "quote_1", "quote_2", "quote_3", "link_to_use",
            "link_status", "other_copy", "read_from", "second_pass", "basis", "other_links_same_document", "cited_by_n_listed",
            "cited_instruments", "link_repair", "archive_copy", "listing_note", "title_listed", "catalogue_type", "team_stage",
            "team_tier", "earlier_router", "earlier_jev", "link", "key"]
    prim = R[R.same_document_as == ""]
    SA = prim[prim.list == "A"].assign(o=lambda d: d.role.map(role_order)).sort_values(
        ["o", "jurisdictions", "year", "title"]).drop(columns="o")
    SB = prim[prim.list == "B"].copy()
    SB["why_not_in_A"] = [
        "Verified in the team's saved copy, but the link did not answer and no other copy was found: check it in a browser"
        if (vd == "IN" and not ltu and "saved copy" in str(rf)) else
        "Verified in the text fetched on 5 December, but the link did not answer and no other copy was found: check it "
        "in a browser" if (vd == "IN" and not ltu and "5 December" in str(rf)) else
        "Standard sold by ISO: only its catalogue record is open" if "catalogue" in str(rf).lower() else
        "Paper behind a paywall: only its abstract is open" if "abstract" in str(rf).lower() else
        "Only a summary, abstract or record of the document could be read; the document itself was not found"
        if tk == "summary_or_abstract" else
        "The link opens a landing page; the document itself was not found" if tk == "landing_or_menu" else
        "No quote could be verified in the text" if tk == "document" else "Only part of the document could be read"
        for rf, tk, vd, ltu in zip(SB.read_from, SB.text_kind, SB.verdict, SB.link_to_use)]
    SB = SB.assign(o=lambda d: d.role.map(role_order)).sort_values(["o", "why_not_in_A", "jurisdictions", "year"])
    SC = prim[prim.list == "C"].assign(o=lambda d: d.role.map(role_order)).sort_values(["o", "jurisdictions", "year"])
    SD = R[R.list == "D"].copy()
    gone = SD.link_status.str.startswith(("page not found", "no answer (", "site error")) & ~SD.opened_on_5_dec

    def unlock(r, is_gone):
        if r.candidate_address:
            return "Try the candidate new address in a browser (a web search gave it; it did not open for the automated reader)"
        if r.link_status.startswith("no answer to the automated reader"):
            return "Open it in a browser (search engines still list the address)"
        if is_gone and r.archive_copy:
            return "Use the Internet Archive copy (located, not read here)"
        if is_gone and r.search_outcome in ("not_found", "unclear_listing"):
            return "Find the document again: the link is dead and a web search found no new address"
        if is_gone:
            return "Find the document again: the link is dead and no copy was found"
        if r.catalogue_type == "Research paper":
            return "Subscription or library access (no open copy or abstract in open indexes)"
        return "Open it in a browser (the site turns automated readers away or builds its text by script)"

    # later web searches looked for another copy of documents still unread (<work>/search2, search3: results.csv);
    # a later search overrides an earlier one
    cs = pd.Series(dtype=str)
    for sd in ("search2", "search3"):
        if os.path.exists(f"{W}/{sd}/results.csv"):
            x = pd.read_csv(f"{W}/{sd}/results.csv").fillna("").set_index("key").outcome
            cs = pd.concat([cs[~cs.index.isin(x.index)], x])
    SD["copy_search"] = SD.key.map(cs).fillna("")
    SD["what_would_unlock_it"] = [
        unlock(r, g) + (". An Internet Archive copy also exists (located, not read here)"
                        if (r.archive_copy and not g) else "")
        + (". A web search found no other copy that the automated reader could open"
           if r.copy_search == "not_found" else "") for r, g in zip(SD.itertuples(), gone)]
    kind_ok = SD.listing_screen.str.split("/").str[1].isin(["instrument", "analysis"])
    earlier = SD.earlier_router.str.match(r"yes/(central|relevant)") | SD.earlier_jev.eq("yes/yes") | \
        SD.team_stage.astype(str).str.startswith("4.")
    SD["priority"] = ["1 high: listing and an earlier read both point to a physical-AI governance document"
                      if (c and ko and e) else
                      "2 medium: the listing points to a physical-AI governance document" if (c and ko) else
                      "3 lower: physical AI is the subject, the kind of document is unclear"
                      for c, ko, e in zip(SD.listing_screen.str.startswith(("central", "section")), kind_ok, earlier)]
    SD.loc[SD.copy_search == "not_a_document", "priority"] = \
        "3 lower: a web search suggests a news item, FAQ, product or navigation page"
    SD = SD.sort_values(["priority", "catalogue_type", "regions", "title_listed"])
    dcols = ["priority", "title_listed", "catalogue_issuer", "catalogue_type", "regions", "listing_screen", "link",
             "link_status", "what_would_unlock_it", "team_saved_words", "candidate_address", "archive_copy", "oa_title", "oa_venue",
             "oa_year", "oa_status", "earlier_router", "earlier_jev", "team_stage", "team_tier", "key"]
    SX = R[(R.list == "X") | (R.same_document_as != "")].copy()
    SX.loc[SX.same_document_as != "", "reason_excluded"] = "Same document as another link on list " + \
        SX.loc[SX.same_document_as != "", "list"] + " (kept once)"
    xcols = ["title_listed", "catalogue_issuer", "catalogue_type", "regions", "reason_excluded", "link",
             "link_status", "listing_screen", "terms_in_text", "same_document_as", "team_stage", "key"]
    REP = R[R.list.isin(["A", "B", "C", "D"]) & (R.same_document_as == "") & (
        R.link_repair.str.startswith("dead link replaced") | (R.other_copy != "") | (R.candidate_address != "")
        | ((R.archive_copy != "") & (R.list == "D")))].copy()
    REP["what_was_done"] = [
        lr if lr.startswith("dead link replaced") else
        "candidate new address found by web search (not opened here)" if ca else
        "the link does not give its text to an automated reader; read from: " + str(rf) if oc else
        "archived copy located (not read here)"
        for lr, ca, oc, rf in zip(REP.link_repair, REP.candidate_address, REP.other_copy, REP.read_from)]
    REP = REP.sort_values(["list", "what_was_done", "title_listed"])
    rcols = ["list", "title_listed", "link", "link_status", "what_was_done", "link_to_use", "other_copy",
             "candidate_address", "archive_copy", "key"]

    sheets = {"A Verified list": tidy(SA, core),
              "B Full text not open": tidy(SB, ["why_not_in_A"] + core + ["oa_venue", "oa_status", "iso_reference",
                                                                           "team_saved_words"]),
              "C Relevant but general": tidy(SC, core),
              "D Could not be read": tidy(SD, dcols),
              "E Framework instruments": E, "F Cited but not held": G,
              "Repaired links": tidy(REP, rcols), "X Excluded": tidy(SX, xcols)}
    counts = {"links": len(R), "by_list_all_links": R.list.value_counts().to_dict(),
              "documents_after_merging_duplicates": {k: int(len(v)) for k, v in
                                                     (("A", SA), ("B", SB), ("C", SC), ("D", SD))},
              "A_by_role": SA.role.value_counts().to_dict(), "A_by_basis": SA.basis.value_counts().to_dict(),
              "A_by_weight": SA.pa_relevance.value_counts().to_dict(),
              "A_by_form": SA.document_form.value_counts().to_dict(),
              "A_by_legal_force": SA.legal_force.value_counts().to_dict(),
              "A_by_issuer_type": SA.issuer_type.value_counts().to_dict(),
              "A_by_catalogue_type": SA.catalogue_type.value_counts().to_dict(),
              "A_by_region": Counter(x for s in SA.regions for x in str(s).split("; ")),
              "A_by_system": Counter(x for s in SA.systems for x in str(s).split("; ") if x),
              "A_jurisdictions": len({x for s in SA.jurisdictions for x in str(s).split("; ") if x}),
              "A_link_status": SA.link_status.value_counts().to_dict(),
              "A_read_from": SA.read_from.map(lambda s: "the link itself" if s == "the link itself" else
                                              re.sub(r":.*", "", str(s))).value_counts().to_dict(),
              "B_by_reason": SB.why_not_in_A.value_counts().to_dict(),
              "D_by_unlock": SD.what_would_unlock_it.value_counts().to_dict(),
              "D_by_type": SD.catalogue_type.value_counts().to_dict(),
              "D_by_priority": SD.priority.str[:8].value_counts().to_dict(),
              "team_saved_text_of_300_words_or_more": {"B": int((SB.team_saved_words >= 300).sum()),
                                                       "D": int((SD.team_saved_words >= 300).sum())},
              "X_by_reason": SX.reason_excluded.value_counts().to_dict(),
              "link_status_all": R.link_status.value_counts().to_dict(),
              "repairs": R.link_repair.value_counts().to_dict(),
              "E_framework": {"instruments": int(len(E)),
                              "not_yet_in_A": int((~E["Already on list A"]).sum()) if len(E) else 0,
                              "gaps": int(len(G))},
              "F_checked": G["Checked here"].value_counts().to_dict() if len(G) else {},
              "second_pass": R[R.second_pass != ""].groupby("second_pass").list.value_counts().unstack(fill_value=0)
              .to_dict("index")}
    cov = pd.crosstab(SA.regions.map(lambda s: str(s).split("; ")[0]), SA.role)
    cov2 = pd.DataFrame([{"system": s, "role": r} for ss, r in zip(SA.systems, SA.role)
                         for s in str(ss).split("; ") if s])
    cov2 = pd.crosstab(cov2.system, cov2.role) if len(cov2) else pd.DataFrame()
    json.dump(counts, open(f"{a.out}/counts.json", "w"), indent=1, default=str)
    for name, df in sheets.items():
        df.to_csv(f"{a.out}/{name.split()[0]}_{'_'.join(name.split()[1:]).lower()}.csv", index=False)
    audit = json.load(open(a.audit)) if a.audit and os.path.exists(a.audit) else {}
    def flat(d, pre=""):
        for k, v in d.items():
            if isinstance(v, dict):
                yield from flat(v, f"{pre}{k} / ")
            else:
                yield [f"{pre}{k}", v]

    readme = [["Governance of physical AI: a verified reading list drawn from the collection"], [""],
              ["How the lists were made"],
              ["1", "Every distinct link was fetched by a crawler that says what it is, and its listing (title, "
                    "issuer, type) was screened for physical AI, so a link that does not open still counts."],
              ["2", "A text went to the readers if it or its listing used physical-AI terms (robots, automated "
                    "vehicles, drones, autonomous vessels and weapons, exoskeletons; about 40 languages)."],
              ["3", "Where a relevant link gave no text, a copy was looked for: official mirrors (EU, UN, US, "
                    "Japan), open-access copies, the page as a browser builds it, the document behind a landing "
                    "page, a new address by web search, the Internet Archive, and last an abstract or catalogue "
                    "record."],
              ["4", "Two readers from different model families read each text and had to quote it; the quotes "
                    "were checked against the text. A third reader settled disagreements, and a stronger reader, "
                    "shown more of the text, had the final word on every 2-to-1 decision."],
              ["5", "Links to the same document were merged. The instruments that list-A sources cite most often "
                    "were collected (sheets E and F). Samples of every list were re-read by the stronger reader "
                    "(Audits, below)."],
              ["6", "Second pass, for sources still unread or read only in an abstract: another copy of the same "
                    "document was looked for by web search (official hosts first), through more official "
                    "open-data services (European Parliament, EU Publications Office, US Code of Federal "
                    "Regulations) and through open scholarly indexes (Europe PMC, Semantic Scholar, Crossref and "
                    "the CORE index of university repositories; for a copy found through CORE the address given "
                    "is the repository's own page where it answered an automated check, otherwise CORE's page, "
                    "which opens in a browser). "
                    "The team's own saved copies (many cut at 20,000 characters) were read too, where a link was still "
                    "unread or read only in an abstract, or had no text and the saved copy mentions physical AI. "
                    "With the team's agreement, so were texts that the earlier pass fetched on 5 December 2026 with "
                    "a browser-like identity, for links that refuse this crawler; the lists mark them. "
                    "Every text found was read in the same way. The column 'Second pass' names the route. "
                    "The cited instruments on sheet F were fetched from their official address and read too."],
              [""], ["Sheet", "What it holds", "Rows"]]
    notes = {"A Verified list": "Documents read in full (or in an official/open copy) that hold specific governance "
             "content on physical AI; each has quotes checked against its text. One row per document.",
             "B Full text not open": "On topic and of the right kind, but only an abstract, catalogue record or "
             "landing page could be read (paywalled papers, standards that are sold).",
             "C Relevant but general": "Read in full; they concern governing physical AI only in general terms.",
             "D Could not be read": "The listing points to physical-AI governance, but the link refuses automated "
             "readers, is dead or gives no text, and no other copy could be read. Not verified: each row says "
             "what would unlock it, and how strongly the listing points to a governance document.",
             "E Framework instruments": "Laws, treaties and standards the list-A sources cite most often, with "
             "the collection's link for each. Many are horizontal (machinery, liability, AI act).",
             "F Cited but not held": "Instruments cited by at least three list-A sources that the collection "
             "does not hold, with an official address where one was found. 'Checked here' says whether the "
             "instrument was fetched from that address and read like any other source.",
             "Repaired links": "Links on lists A to D that are dead or closed to automated readers, with the "
             "working copy, new address or archived copy found for each.",
             "X Excluded": "Every other link, with the reason."}
    for n, df in sheets.items():
        readme.append([n, notes[n], len(df)])
    readme += [[""], ["Reading the columns"],
               ["Perspective", "instrument = law, regulation, standard, treaty text; official_guidance = guidance, "
                "strategy or report by a public body; governance_analysis = scholarly or expert analysis; "
                "position = statement by a state, company, union, NGO or other stakeholder."],
               ["Agreement of readers", "2 of 2 readers = the first two agreed; otherwise the stronger reader "
                "confirmed or decided."],
               ["Link status", "From one automated visit. 'Refuses automated readers' and 'no answer' usually "
                "open in a browser; the text was then read from another copy, named in 'Text read from'."],
               [""], ["Counts"], *flat(counts)]
    if audit:
        readme += [[""], ["Audits (a stronger reader re-read random samples)"], *flat(audit)]
    with pd.ExcelWriter(f"{a.out}/physical_ai_governance_list.xlsx", engine="openpyxl") as xw:
        pd.DataFrame(readme).to_excel(xw, sheet_name="Read me", index=False, header=False)
        for name, df in sheets.items():
            df.to_excel(xw, sheet_name=name[:31], index=False)
        cov.to_excel(xw, sheet_name="Coverage region x role")
        if len(cov2):
            cov2.to_excel(xw, sheet_name="Coverage system x role")
        for ws in xw.book.worksheets:
            ws.freeze_panes = "B2" if ws.title != "Read me" else None
            for col in ws.columns:
                head = str(col[0].value or "")
                w = 60 if head in ("Title", "What it says about governing physical AI", "Quote 1 (checked in the text)") \
                    else 45 if "Link" in head or "Quote" in head or "link" in head else 18
                ws.column_dimensions[col[0].column_letter].width = w
        xw.book["Read me"].column_dimensions["A"].width = 34
        xw.book["Read me"].column_dimensions["B"].width = 120
    print(json.dumps({k: counts[k] for k in ("by_list_all_links", "documents_after_merging_duplicates", "A_by_role",
                                             "A_by_basis", "A_link_status", "B_by_reason", "D_by_unlock",
                                             "repairs")}, indent=1, default=str))


NAMES_E = {"canon_id": "Instrument id", "instrument": "Instrument", "canonical_name": "Instrument",
           "identifier": "Identifier", "jurisdiction": "Jurisdiction", "kind": "Kind",
           "about_physical_ai": "Specific to physical AI, or horizontal",
           "cited_by_n_listA_sources": "Cited by this many list-A sources",
           "n_citing_in": "Cited by this many list-A sources", "already_in_list_A": "Already on list A",
           "link_to_use": "Link to use", "link_status": "Link status (automated check)",
           "links_in_collection": "Links to it in the collection",
           "status_of_those_links": "Lists those links are on", "key": "Link key",
           "official_url": "Official address", "http_status": "Answer to an automated check (HTTP status)",
           "source_kind": "Kind of source", "suggestion": "Suggestion", "confidence": "Confidence it is this instrument", "note": "Note",
           "checked": "Checked here", "gist": "What it says about governing physical AI",
           "quote": "Quote (checked in the text)", "read_from": "Text read from (if not the official address)",
           "in_collection": "Note on the collection"}

NAMES = {"title": "Title", "issuer_read": "Issuer (as read)", "issuer_type": "Issuer type",
         "jurisdictions": "Jurisdictions", "regions": "Region (as catalogued)", "year": "Year",
         "document_form": "Form", "role": "Perspective", "legal_force": "Legal force",
         "systems": "Physical-AI systems covered", "pa_relevance": "Weight of physical AI",
         "gist": "What it says about governing physical AI", "quote_1": "Quote 1 (checked in the text)",
         "quote_2": "Quote 2 (checked in the text)", "quote_3": "Quote 3 (checked in the text)",
         "link_to_use": "Link to use", "link_status": "Link status (automated check)",
         "other_copy": "Copy that was read (if not the link)", "read_from": "Text read from",
         "basis": "Agreement of readers", "other_links_same_document": "Other links to the same document",
         "cited_by_n_listed": "Cited by this many list-A sources", "cited_instruments": "Instruments it cites",
         "link_repair": "Link repair", "archive_copy": "Internet Archive copy", "title_listed": "Title (as listed)",
         "catalogue_type": "Type (as catalogued)", "catalogue_issuer": "Issuer or country (as catalogued)",
         "team_stage": "Team: stage", "team_tier": "Team: tier",
         "earlier_router": "Earlier read, router (governance doc / physical AI)",
         "earlier_jev": "Earlier read, Jev 1.14 (governance doc / physical AI)", "link": "Original link",
         "key": "Link key", "why_not_in_A": "Why it is not on list A", "oa_venue": "Journal or publisher",
         "oa_status": "Open-access status", "iso_reference": "ISO reference",
         "listing_screen": "Listing screen (physical AI / kind)", "what_would_unlock_it": "What would unlock it",
         "oa_title": "Title in OpenAlex", "oa_year": "Year in OpenAlex", "reason_excluded": "Why excluded",
         "terms_in_text": "Physical-AI terms found in the text", "same_document_as": "Same document as (link key)",
         "list": "List", "priority": "Priority for a manual check", "candidate_address": "Candidate new address",
         "what_was_done": "What was done", "listing_note": "Note on the listing",
         "team_saved_words": "Words in the team's own saved text (0 = none)",
         "second_pass": "Second pass: how the text was obtained"}

if __name__ == "__main__":
    main()
