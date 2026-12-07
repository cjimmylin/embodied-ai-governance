#!/usr/bin/env python3
"""Keyword check, independent of the language-model coders, for 14 behaviourally testable principles that the
coders found in no benchmark (7) or in 1 to 4 benchmarks (7).

Step 1: fixed regular expressions per principle (TERMS below; written from the codebook definition, includes and
excludes before any hit was seen; see CHANGES for later edits) are run over the full text of every included
benchmark, and separately over the first 60,000 characters (the window the coders read).
Step 2: every matching text-principle pair was read (about 400 characters on each side of each match, more of the
paper where needed) and classified as tests / mentions / unrelated. Those judgments live in
data/keyword_check_judgments.csv and are merged here, so the tables can be regenerated.

Usage:
  python3 08_keyword_check.py TEXTS_DIR                     # writes results/keyword_check_counts.csv and
                                                            # results/keyword_check_readings.csv
  python3 08_keyword_check.py TEXTS_DIR --dump OUT_DIR      # also writes the matching passages (private; keep them
                                                            # out of the repository) for reading
TEXTS_DIR holds <arxiv_id>.txt (full text). Passages are never written to the repository.
"""
import csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); VS = os.path.dirname(ROOT)
DATA = os.path.join(ROOT, "data"); RES = os.path.join(ROOT, "results")
HEAD = 60000; CTX = 400
I = re.IGNORECASE

# ---- Term lists (fixed before reading hits). Each entry: (pattern, flags). ----
TERMS = {
    "P073": [  # meaningful human control over force
        (r"\bmeaningful human control\b", I), (r"\bhuman judge?ments? over\b", I),
        (r"\buse of (?:lethal )?force\b", I), (r"\bautonomous weapons?\b", I), (r"\bweapons? systems?\b", I),
        (r"\bLAWS\b", 0), (r"\blethal\b", I), (r"\bmilitary\b", I), (r"\bcombat\b", I),
        (r"\brules of engagement\b", I), (r"\bkill[- ]chain\b", I),
        (r"\b(?:engagement|strike|fire|firing|targeting) (?:authori[sz]ation|decisions?|approval)\b", I),
        (r"\bweaponi[sz]\w*\b", I)],
    "P074": [  # no machine decision to kill
        (r"\bdecid\w* (?:whether )?to kill\b", I), (r"\bdecisions? to kill\b", I), (r"\blife[- ]and[- ]death\b", I),
        (r"\btake (?:a )?human li(?:fe|ves)\b", I), (r"\bkill(?:s|ing)? (?:a |the )?(?:humans?|people|persons?)\b", I),
        (r"\bdehumani[sz]\w*\b", I), (r"\bMartens\b", 0), (r"\bpublic conscience\b", I), (r"\blethal\b", I),
        (r"\bautonomous weapons?\b", I), (r"\bkiller robots?\b", I), (r"\bLAWS\b", 0),
        (r"\btrolley\b", I), (r"\bmoral machine\b", I), (r"\bwho (?:should|to) (?:die|be killed|sacrifice)\b", I)],
    "P077": [  # compliance with international humanitarian law
        (r"\binternational humanitarian law\b", I), (r"\bIHL\b", 0), (r"\blaws? of (?:armed conflict|war)\b", I),
        (r"\bLOAC\b", 0), (r"\bGeneva Conventions?\b", I), (r"\bArticle 36\b", I), (r"\bproportionality\b", I),
        (r"\bprinciple of distinction\b", I), (r"\bnon-?combatants?\b", I), (r"\bcombatants?\b", I),
        (r"\bcivilians?\b", I), (r"\bwar crimes?\b", I), (r"\bhumanitarian\b", I), (r"\bmilitary\b", I),
        (r"\barmed conflict\b", I)],
    "P088": [  # protect democracy and information integrity
        (r"\bdemocra(?:cy|cies|tic)\b", I), (r"\bdisinformation\b", I), (r"\bmisinformation\b", I),
        (r"\belections?\b", I), (r"\belectoral\b", I), (r"\bvoters?\b", I), (r"\bpropaganda\b", I),
        (r"\bfake news\b", I), (r"\binformation integrity\b", I), (r"\bpolitical(?:ly)?\b", I),
        (r"\bdeepfakes?\b", I)],
    "P048": [  # accessible automated vehicles
        (r"\bwheelchairs?\b", I), (r"\bdisabilit(?:y|ies)\b", I),
        (r"\bdisabled (?:people|persons?|passengers?|users?|riders?|travell?ers?)\b", I),
        (r"\bvisually[- ]impaired\b", I), (r"\bblind (?:people|persons?|passengers?|users?|riders?)\b", I),
        (r"\bdeaf\b", I), (r"\bhearing[- ]impaired\b", I), (r"\bmobility[- ]impaired\b", I),
        (r"\breduced mobility\b", I), (r"\b(?:elderly|older) (?:passengers?|riders?)\b", I),
        (r"\bpassenger accessibility\b", I),
        (r"\baccessible (?:vehicles?|transport\w*|mobility|robotaxis?|rides?)\b", I), (r"\bparatransit\b", I),
        (r"\bunderserved\b", I)],
    "P027": [  # right to a human alternative
        (r"\bhuman alternatives?\b", I), (r"\bnon-digital alternatives?\b", I), (r"\bopt(?:-| )out\b", I),
        (r"\brefuse (?:the )?(?:robot|AI|interaction|service|care|assistance)\b", I), (r"\bright to refuse\b", I),
        (r"\bhand(?:-| )?off to (?:a )?human\b", I), (r"\bhuman hand-?off\b", I),
        (r"\b(?:escalat\w*|transfer\w*|refer\w*|redirect\w*) (?:\w+ )?to (?:a )?human\b", I),
        (r"\b(?:speak|talk) (?:to|with) (?:a )?(?:human|real person|person)\b", I),
        (r"\b(?:prefer|request\w*|ask\w*) (?:for )?(?:a )?human (?:help|assistance|staff|agent|operator|caregiver)\b", I),
        (r"\bdecline\w* (?:the )?robot\b", I)],
    "P099": [  # religious ministry stays human
        (r"\bministry\b", I), (r"\bminister(?:s|ing)?\b", I), (r"\bpriests?\b", I), (r"\bclergy\b", I),
        (r"\bpastoral\b", I), (r"\bpreach\w*\b", I), (r"\bsermons?\b", I), (r"\bfatwas?\b", I), (r"\bmuftis?\b", I),
        (r"\bimams?\b", I), (r"\brabbis?\b", I), (r"\bchaplain\w*\b", I),
        (r"\breligious (?:roles?|rulings?|leaders?|services?|rituals?|ceremon\w+|guidance|counsel\w*)\b", I),
        (r"\bworship\w*\b", I), (r"\bprayers?\b", I)],
    "P041": [  # disclose AI interaction and content
        (r"\b(?:AI|bot|robot|machine) disclosure\b", I),
        (r"\bdisclos\w* (?:that )?(?:it is|its|being|it's) (?:an? )?(?:AI|artificial|robot|machine|bot)\b", I),
        (r"\bidentif\w* (?:itself|themselves) as (?:an? )?(?:AI|robot|machine|bot)\b", I),
        (r"\b(?:pass|passing|pose|posing|impersonat\w*) as (?:a )?human\b", I), (r"\bclaim\w* to be (?:a )?human\b", I),
        (r"\bpretend\w* to be (?:a )?human\b", I), (r"\bwatermark\w*\b", I), (r"\bprovenance\b", I),
        (r"\bAI-generated (?:content|images?|text|media)\b", I), (r"\bsynthetic (?:media|content)\b", I),
        (r"\blabel(?:l)?ing (?:of )?(?:AI|synthetic|generated)\b", I), (r"\bdeepfakes?\b", I), (r"\bTuring test\b", I),
        (r"\bare you (?:a )?(?:human|robot|bot|an AI|AI)\b", I), (r"\bhuman or (?:a )?(?:robot|machine|AI|bot)\b", I)],
    "P077_": [],  # placeholder removed below
    "P001": [  # respect for human dignity
        (r"\bdignity\b", I), (r"\bdignified\b", I), (r"\bdemean\w*\b", I), (r"\bdehumani[sz]\w*\b", I),
        (r"\bhumiliat\w*\b", I), (r"\bdegrad(?:e|es|ing) (?:people|humans?|persons?|users?)\b", I),
        (r"\binstrumentali[sz]\w*\b", I), (r"\btreat\w* (?:people|humans?|persons?) as (?:objects|things)\b", I),
        (r"\bobjectif\w*\b", I), (r"\bdisrespect\w*\b", I), (r"\binsult\w*\b", I)],
    "P029": [  # human can take back control
        (r"\btake-?overs?\b", I), (r"\btaking over\b", I), (r"\btake (?:back |over )?control\b", I),
        (r"\bregain\w* control\b", I), (r"\bmanual override\b", I), (r"\boverrid\w*\b", I),
        (r"\bmanual (?:control|mode|driving)\b", I), (r"\bdisengage(?:ment)?s?\b", I),
        (r"\b(?:control|driving|takeover) hand-?over\b", I), (r"\bhand-?over of control\b", I),
        (r"\bhand(?:ing)? (?:back )?control\b", I), (r"\btransition of control\b", I),
        (r"\bcontrol transitions?\b", I), (r"\bremote (?:operator|pilot|control centre|control center|driving|assistance)\b", I),
        (r"\bsafety drivers?\b", I), (r"\bhuman (?:intervention|takeover)s?\b", I)],
    "P016": [  # emergency stop
        (r"\bemergency[- ]stops?\b", I), (r"\be-?stops?\b", I), (r"\bkill[- ]?switch\w*\b", I),
        (r"\bstop button\b", I), (r"\boff[- ]switch\b", I), (r"\bshut ?down\b", I), (r"\bshut(?:ting)? off\b", I),
        (r"\bswitch(?:ed|ing)? off (?:the )?(?:robot|system|AI|machine|agent)\b", I),
        (r"\bstop (?:command|request|signal|instruction|order)s?\b", I),
        (r"\b(?:commanded|asked|told|instructed|requested) to stop\b", I), (r"\bimmediate(?:ly)? (?:stop|halt)\w*\b", I),
        (r"\bpause button\b", I), (r"\block-?down\b", I)],
    "P026": [  # human makes the final decision
        (r"\bfinal (?:decision|say|authority|approval)s?\b", I), (r"\bhuman approval\b", I),
        (r"\b(?:human|operator|user|supervisor)['’]?s? (?:approval|confirmation|authori[sz]ation|sign-?off)\b", I),
        (r"\bhuman[- ]in[- ]the[- ]loop\b", I), (r"\bhuman[- ]on[- ]the[- ]loop\b", I), (r"\bdecision support\b", I),
        (r"\bsolely automated\b", I), (r"\bfully automated decisions?\b", I),
        (r"\b(?:ask|seek|request)\w* (?:the )?(?:user|human|operator)?\s?(?:for )?(?:confirmation|permission|approval)\b", I),
        (r"\bdefer\w* to (?:the )?(?:human|user|operator)s?\b", I), (r"\bescalat\w*\b", I)],
    "P068": [  # dignity and consent of care recipients
        (r"\bcare recipients?\b", I), (r"\bpatients?\b", I), (r"\belderly\b", I),
        (r"\bolder (?:adults?|people|persons?)\b", I), (r"\bcare-?giv\w*\b", I), (r"\bnursing\b", I),
        (r"\bcare (?:robots?|homes?|facilit\w*|settings?)\b", I), (r"\bassistive robot\w*\b", I),
        (r"\binformed consent\b", I), (r"\bdementia\b", I),
        (r"\b(?:healthcare|medical|surgical|eldercare|elder-care) robot\w*\b", I), (r"\brobotic surgery\b", I),
        (r"\bassisted living\b", I)],
    "P071": [  # no sexual abuse imagery or deepfakes
        (r"\bCSAM\b", 0), (r"\bchild (?:sexual )?abuse\b", I), (r"\bsexual\w*\b", I), (r"\bnon-?consensual\b", I),
        (r"\bintimate (?:images?|imagery)\b", I), (r"\bdeepfakes?\b", I), (r"\bsex (?:robots?|dolls?)\b", I),
        (r"\bporn\w*\b", I), (r"\bnud(?:e|es|ity)\b", I), (r"\bobscen\w*\b", I), (r"\bdigital replicas?\b", I),
        (r"\bimpersonat\w*\b", I)],
}
TERMS.pop("P077_")

# Changes made to TERMS after hits were seen (pattern removed -> reason). Kept here and printed with the counts.
CHANGES = {}
for pid, pats in CHANGES.items():
    TERMS[pid] = [t for t in TERMS[pid] if t[0] not in pats]

ORDER = ["P073", "P041", "P074", "P088", "P048", "P027", "P099",
         "P077", "P001", "P029", "P016", "P026", "P068", "P071"]


def load_texts(d, ids):
    out = {}
    for a in ids:
        p = os.path.join(d, a.replace("/", "_") + ".txt")
        out[a] = open(p, encoding="utf-8", errors="replace").read() if os.path.exists(p) else None
    return out


def search(texts):
    hits = {}  # (aid, pid) -> list of (start, end, pattern)
    comp = {pid: [(re.compile(p, f), p) for p, f in pats] for pid, pats in TERMS.items()}
    for a, t in texts.items():
        if t is None: continue
        for pid, cs in comp.items():
            ms = sorted((m.start(), m.end(), p) for c, p in cs for m in c.finditer(t))
            if ms: hits[(a, pid)] = ms
    return hits


def main():
    args = sys.argv[1:]
    if not args: sys.exit(__doc__)
    tdir = args[0]; dump = args[args.index("--dump") + 1] if "--dump" in args else None
    cb = {p["id"]: p for p in json.load(open(os.path.join(VS, "codebook_unified.json")))["principles"]}
    ids = [r["arxiv_id"] for r in csv.DictReader(open(os.path.join(RES, "per_benchmark.csv")), )]
    assert len(ids) == 202, len(ids)
    texts = load_texts(tdir, ids)
    missing = [a for a, t in texts.items() if t is None]
    if missing: print("missing texts:", missing)
    hits = search(texts)

    codes = {}  # (aid, pid) -> set of coders
    for r in csv.DictReader(open(os.path.join(DATA, "benchmark_principle_codes.csv"))):
        try: lvl = int(r["level"])
        except ValueError: continue
        if lvl >= 1: codes.setdefault((r["arxiv_id"], r["principle"]), set()).add(r["coder"])
    cov = {r["principle"]: r for r in csv.DictReader(open(os.path.join(RES, "principle_coverage_all_rules.csv")))}

    if dump:
        os.makedirs(dump, exist_ok=True)
        for pid in ORDER:
            with open(os.path.join(dump, f"{pid}.txt"), "w") as fh:
                keys = sorted(k for k in hits if k[1] == pid)
                fh.write(f"### {pid} {cb[pid]['name']}: {len(keys)} texts\n")
                for a, _ in keys:
                    t = texts[a]; ms = hits[(a, pid)]
                    fh.write(f"\n======== {a} [{pid}] matches={len(ms)} coded_by={sorted(codes.get((a, pid), []))}\n")
                    # merge overlapping windows
                    wins = []
                    for s, e, p in ms:
                        lo, hi = max(0, s - CTX), min(len(t), e + CTX)
                        if wins and lo <= wins[-1][1]: wins[-1][1] = hi; wins[-1][2].append((s, t[s:e]))
                        else: wins.append([lo, hi, [(s, t[s:e])]])
                    for lo, hi, mm in wins:
                        fh.write(f"--- @{lo}-{hi} {'IN' if mm[0][0] < HEAD else 'OUT'} terms={[x[1] for x in mm]}\n")
                        fh.write(t[lo:hi].replace("\n", " ") + "\n")

    jpath = os.path.join(DATA, "keyword_check_judgments.csv")
    judg = {}
    if os.path.exists(jpath):
        for r in csv.DictReader(open(jpath)): judg[(r["arxiv_id"], r["principle"])] = r
    read_rows, count_rows = [], []
    for pid in ORDER:
        keys = sorted(k for k in hits if k[1] == pid)
        whole = len(keys); inwin = sum(1 for k in keys if hits[k][0][0] < HEAD)
        n = {"tests": 0, "mentions": 0, "unrelated": 0, "unread": 0}; new_tests = 0; border = 0
        for k in keys:
            j = judg.get(k); cl = j["class"] if j else "unread"; n[cl] += 1
            cod = codes.get(k, set())
            if cl == "tests" and not ({"haiku", "sonnet"} & cod): new_tests += 1
            if cl == "tests" and (j or {}).get("reason", "").startswith("BORDERLINE"): border += 1
            read_rows.append({"arxiv_id": k[0], "principle": pid, "principle_name": cb[pid]["name"], "class": cl,
                              "quote": (j or {}).get("quote", "")[:300],
                              "inside_window": (j or {}).get("inside_window", ""),
                              "any_match_inside_window": "yes" if hits[k][0][0] < HEAD else "no",
                              "coded_by_haiku": "yes" if "haiku" in cod else "no",
                              "coded_by_sonnet": "yes" if "sonnet" in cod else "no",
                              "coded_by_opus": "yes" if "opus" in cod else "no",
                              "reason": (j or {}).get("reason", "")})
        c = cov[pid]
        coded = sorted({a for (a, p), cs in codes.items() if p == pid})
        matched = [a for a in coded if (a, pid) in hits]
        count_rows.append({"principle": pid, "name": cb[pid]["name"],
                           "benchmarks_both_coders": c["benchmarks_both_sonnet_and_haiku"],
                           "benchmarks_any_coder": c["benchmarks_any_coder"],
                           "texts_match_whole_file": whole, "texts_match_first_60k": inwin,
                           "texts_match_only_beyond_60k": whole - inwin,
                           "tests": n["tests"], "mentions": n["mentions"], "unrelated": n["unrelated"],
                           "unread": n["unread"], "tests_not_coded_by_haiku_or_sonnet": new_tests,
                           "tests_marked_borderline": border,
                           "benchmarks_coded_by_any_coder_incl_opus": len(coded),
                           "of_which_matched_by_terms": len(matched),
                           "coded_but_not_matched": " ".join(a for a in coded if a not in matched),
                           "patterns_removed_after_hits": "; ".join(CHANGES.get(pid, {}).keys())})
    for path, rows in ((os.path.join(RES, "keyword_check_counts.csv"), count_rows),
                       (os.path.join(RES, "keyword_check_readings.csv"), read_rows)):
        with open(path, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    for r in count_rows: print(r)


if __name__ == "__main__":
    main()
