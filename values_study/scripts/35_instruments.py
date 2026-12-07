"""What the sources anchor themselves to: the laws, treaties, standards and principle sets they cite.

The first pass lists, for each source, the instruments it cites (free text, many spellings and languages, technical
tools mixed in). This script normalises them with a dictionary of regular expressions (INSTRUMENTS below: name, type,
pattern), classifies each into a type, and treats citations that match nothing and do not look like a governance
instrument (GOVERNANCE_LIKE) as "technical tool or other". It then computes, at source level:
  * dictionary coverage: share of all citations, and of governance-looking citations, that are matched;
  * the 40 most cited instruments in the main corpus, physical-AI versus general-AI sources (two-group statistics of
    `odds_table`: shares, log odds ratio, Fisher p, Benjamini-Hochberg q);
  * instrument types by voice (main corpus plus supplementary documents), region and physical-AI type;
  * for physical-AI sources, the share citing at least one technical standard, binding law, human-rights instrument
    and soft-law principle set, by voice;
  * the 10 most distinctive instruments per voice and per region (each group against the rest; ranked by z among
    instruments cited by at least 5 sources of the group, q < 0.05).
Cells of 1 to 4 sources are blanked (labor, faith and Indigenous voices excepted). The per-citation matches and the
most frequent unmatched governance-looking strings go to the analysis folder outside the repository, for checking.

Writes to results/<layer>/35_instruments/: CSV tables, figures (PNG 200 dpi and PDF), 35_instruments_summary.md.
"""
import argparse, os, re

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis_common import RESULTS, VOICE_ORDER, bh, explode, load, odds_table, wilson

LAW, TREATY, HR, SOFT, STD, STRAT, RELIG, OTHER = ("binding law", "treaty or convention", "human-rights instrument",
                                                    "soft-law principles", "technical standard", "national strategy",
                                                    "religious or ethical text", "other")
TYPES = [LAW, TREATY, HR, SOFT, STD, STRAT, RELIG, OTHER]
INSTRUMENTS = [
    # binding law: European Union
    ("EU AI Act", LAW, r"(?<!colorado )(?<!utah )(?<!texas )\b(eu |european |e\.u\. )?(ai|artificial intelligence) act\b|2024/1689|reglamento (europeo )?de (ia|inteligencia artificial)|r[eè]glement (europ[ée]en )?sur l.(ia|intelligence artificielle)|ki-verordnung|regolamento (europeo )?sull.intelligenza artificiale"),
    ("GDPR", LAW, r"(?<!uk )\bgdpr\b|2016/679|(?<!uk )general data protection regulation|\brgpd\b|\bdsgvo\b|reglamento general de protecci[oó]n de datos|r[eè]glement g[ée]n[ée]ral sur la protection des donn[ée]es|datenschutz-grundverordnung|regolamento generale sulla protezione dei dati"),
    ("EU Data Protection Directive 95/46", LAW, r"95/46"),
    ("EU Law Enforcement Directive", LAW, r"2016/680|law enforcement directive"),
    ("EU ePrivacy Directive", LAW, r"2002/58|e-?privacy"),
    ("EU Machinery Directive / Regulation", LAW, r"2006/42|2023/1230|98/37/ec|machinery (directive|regulation)|maschinen(richtlinie|verordnung)|directiva de m[aá]quinas|directive machines|r[eè]glement machines"),
    ("EU Product Liability Directive", LAW, r"product liability directive|85/374|2024/2853|liability for defective products"),
    ("EU AI Liability Directive (proposal)", LAW, r"ai liability directive|artificial intelligence liability directive"),
    ("EU General Product Safety rules", LAW, r"general product safety (directive|regulation)|2001/95|2023/988"),
    ("EU medical devices law", LAW, r"2017/745|2017/746|medical devices? regulation|93/42|90/385|98/79"),
    ("EU Digital Services Act", LAW, r"digital services act|2022/2065"),
    ("EU Digital Markets Act", LAW, r"digital markets act|2022/1925"),
    ("EU Data Act", LAW, r"(?<!intelligence and )(?<!racism )\b(eu )?data act\b|2023/2854"),
    ("EU Data Governance Act", LAW, r"data governance act|2022/868"),
    ("EU Cyber Resilience Act", LAW, r"cyber ?resilience act|2024/2847"),
    ("EU NIS2 Directive", LAW, r"\bnis ?2\b|2022/2555"),
    ("EU Cybersecurity Act", LAW, r"\b(eu )?cybersecurity act\b|2019/881"),
    ("EU vehicle type-approval regulations", LAW, r"2018/858|2019/2144|2007/46|2022/1426|general safety regulation"),
    ("EU drone and aviation safety regulations", LAW, r"2019/947|2019/945|2018/1139|2021/664|\beasa\b|u-space|eu drone regulations?"),
    ("EU New Legislative Framework and market surveillance", LAW, r"765/2008|768/2008|2019/1020|new legislative framework"),
    ("EU Standardisation Regulation", LAW, r"1025/2012"),
    ("EU European Accessibility Act", LAW, r"accessibility act|2019/882"),
    # binding law: national
    ("UK GDPR and Data Protection Act 2018", LAW, r"uk gdpr|data protection act 2018"),
    ("UK Equality Act 2010", LAW, r"equality act 2010|public sector equality duty"),
    ("US Executive Orders on AI", LAW, r"executive order (no\.? )?(13859|13960|14110|14179|14148|14319|14318|14277|14141)|executive order on (the )?(safe, secure|maintaining american leadership|removing barriers|ai\b|artificial intelligence)|\beo ?14110|us executive order on ai"),
    ("US HIPAA", LAW, r"\bhipaa\b"),
    ("US state privacy and AI laws", LAW, r"\bccpa\b|\bcpra\b|california consumer privacy act|colorado ai act|sb ?24-205|\bsb ?1047\b|\bbipa\b|biometric information privacy act"),
    ("US FMVSS and NHTSA rules", LAW, r"fmvss|federal motor vehicle safety standards?|\bnhtsa\b|standing general order|motor vehicle safety act"),
    ("US DoD Directive 3000.09", LAW, r"3000\.09"),
    ("FAA Part 107 and US drone rules", LAW, r"part 107|14 c\.?f\.?r\.?|\bfaa\b"),
    ("Other national drone rules", LAW, r"(?<!eu )(drone|unmanned aircraft|uas|rpas)( systems?)? (regulations?|rules|law|act|order)|civil aviation (rules )?part 101"),
    ("National automated-vehicle acts", LAW, r"automated vehicles? act|automated and electric vehicles act|autonomous (vehicles?|driving) (act|law)|autonomes fahren|autonomen fahren|level 4 (act|law)"),
    ("National road traffic laws", LAW, r"road traffic (act|law|safety law)|stra[sß]enverkehrs|highway code|code de la route|ley de tr[aá]fico|\bstvg\b"),
    ("Canada AIDA (proposed)", LAW, r"artificial intelligence and data act|\baida\b"),
    ("Canada Directive on Automated Decision-Making", LAW, r"directive on automated decision-making"),
    ("Canada PIPEDA", LAW, r"pipeda|personal information protection and electronic documents act"),
    ("Brazil LGPD", LAW, r"\blgpd\b|lei geral de prote[cç][aã]o de dados"),
    ("China PIPL, Cybersecurity and Data Security Laws", LAW, r"\bpipl\b|personal information protection law of (the )?(people.s republic of )?china|china.? personal information protection law|cybersecurity law of (the )?(prc|people.s republic|china)|data security law"),
    ("Brazil AI bill (PL 2338/2023)", LAW, r"\bpl ?2338|2338/2023"),
    ("Other national data protection and privacy laws", LAW, r"privacy act|personal (data|information) protection (act|law)|data protection (act|law)(?! 2018)|act on the protection of personal information|data privacy act|information technology act"),
    ("Freedom of information and access to information acts", LAW, r"freedom of information act|access to information act"),
    ("US civil rights and disability laws", LAW, r"americans with disabilities act|civil rights act"),
    ("China generative AI, algorithm and deep-synthesis rules", LAW, r"interim measures for the (administration|management) of generative|deep synthesis|algorithm(ic)? recommendation|labell?ing (of )?(ai|artificial intelligence)[- ]generated (synthetic )?content (measures|rules)|measures for (the )?labell?ing"),
    ("Korea AI Basic Act", LAW, r"(ai|artificial intelligence) basic act|framework act on (the development of )?artificial intelligence"),
    ("Japan AI Promotion Act", LAW, r"ai promotion act|promotion of research and development,? and utili[sz]ation of (ai|artificial intelligence)"),
    ("UNECE vehicle regulations (WP.29, incl. R155-R157)", LAW, r"\bun(ece)? (regulation|r)\.? ?(no\.? ?)?\d+|\bunece\b|wp\.? ?29|\br15[5-7]\b"),
    # treaties and international law
    ("UN Charter", TREATY, r"\bun charter\b|charter of the united nations|united nations charter"),
    ("International humanitarian law (general)", TREATY, r"international humanitarian law|\bihl\b|law of armed conflict|\bloac\b|derecho internacional humanitario|droit international humanitaire|laws of war"),
    ("Geneva Conventions and Additional Protocols", TREATY, r"geneva conventions?(?!.*(road|refugee))|additional protocols? (i|ii|1|2)\b|article 36"),
    ("Martens Clause", TREATY, r"martens"),
    ("Convention on Certain Conventional Weapons (CCW)", TREATY, r"certain conventional weapons|\bccw\b"),
    ("Arms Trade Treaty", TREATY, r"arms trade treaty"),
    ("Other weapons treaties (cluster munitions, landmines, non-proliferation)", TREATY, r"cluster munitions|mine ban|ottawa (treaty|convention)|non-proliferation|\bnpt\b"),
    ("International criminal law and Rome Statute", TREATY, r"international criminal law|rome statute"),
    ("Biological and Chemical Weapons Conventions", TREATY, r"biological weapons convention|chemical weapons convention|\bbwc\b|\bcwc\b"),
    ("Road traffic conventions (Geneva 1949, Vienna 1968)", TREATY, r"convention on road traffic|conventions on road traffic|vienna convention.*road|geneva convention.*road"),
    ("Chicago Convention and ICAO rules", TREATY, r"chicago convention|convention on international civil aviation|\bicao\b"),
    ("Paris Agreement and UNFCCC", TREATY, r"paris agreement|paris climate|unfccc|framework convention on climate change"),
    ("Council of Europe AI Framework Convention", TREATY, r"framework convention on (artificial intelligence|ai)|council of europe (ai |artificial intelligence )?(framework )?convention(?! 108)|cets n?o?\.? ?225"),
    ("Council of Europe Convention 108", TREATY, r"convention 108|automatic processing of personal data"),
    ("Budapest Convention on Cybercrime", TREATY, r"budapest convention|convention on cybercrime"),
    ("African Union Malabo Convention", TREATY, r"malabo convention|african union convention on cyber"),
    ("EU Treaties (TEU, TFEU)", TREATY, r"treaty on the functioning of the european union|\btfeu\b|treaty on european union|\bteu\b"),
    ("IP treaties (Berne, TRIPS)", TREATY, r"berne convention|\btrips\b"),
    # human-rights instruments
    ("EU Charter of Fundamental Rights", HR, r"charter of fundamental rights|eu charter|carta de los derechos fundamentales|charte des droits fondamentaux|grundrechtecharta"),
    ("European Convention on Human Rights", HR, r"european convention (on|for the protection of) human rights|\bechr\b"),
    ("Universal Declaration of Human Rights", HR, r"universal declaration of human rights|\budhr\b|declaraci[oó]n universal de (los )?derechos humanos|d[ée]claration universelle des droits"),
    ("ICCPR", HR, r"international covenant on civil and political rights|\biccpr\b"),
    ("ICESCR", HR, r"international covenant on economic, social and cultural rights|\bicescr\b"),
    ("Convention on the Rights of Persons with Disabilities (CRPD)", HR, r"rights of persons with disabilities|\bun ?crpd\b"),
    ("Convention on the Rights of the Child (CRC)", HR, r"convention on the rights of the child|\buncrc\b"),
    ("CEDAW", HR, r"cedaw|discrimination against women"),
    ("UN Declaration on the Rights of Indigenous Peoples (UNDRIP)", HR, r"rights of indigenous peoples|\bundrip\b"),
    ("International human rights law (general)", HR, r"international human rights law|\bihrl\b"),
    ("African Charter on Human and Peoples' Rights", HR, r"african charter on human"),
    ("American Convention on Human Rights", HR, r"american convention on human rights|pact of san jos[eé]"),
    ("UN Guiding Principles on Business and Human Rights", HR, r"guiding principles on business and human rights|\bungps?\b"),
    ("ILO conventions and declarations", HR, r"\bilo\b|international labour (organi[sz]ation )?(convention|declaration)"),
    ("European Pillar of Social Rights and Social Charter", HR, r"pillar of social rights|european social charter"),
    ("National constitutions and bills of rights", HR, r"(?<!ilo )\bconstitution\b|charter of rights and freedoms|(?<!ai )bill of rights|human rights act"),
    # soft-law principles
    ("OECD AI Principles", SOFT, r"oecd (ai )?principles|oecd (council )?recommendation on (ai|artificial intelligence)|recommendation of the council on (ai|artificial intelligence)|principios de la ocde"),
    ("UNESCO Recommendation on the Ethics of AI", SOFT, r"unesco recommendation|recommendation on the ethics of (ai|artificial intelligence)|recomendaci[oó]n (de la unesco )?sobre la [eé]tica"),
    ("EU Ethics Guidelines for Trustworthy AI (HLEG)", SOFT, r"ethics guidelines for trustworthy|\bhleg\b|high-level expert group|assessment list for trustworthy|\baltai\b"),
    ("UN General Assembly resolutions on AI and autonomous weapons", SOFT, r"78/241|78/265|79/239|79/62|79/325|general assembly resolution.*(ai|artificial intelligence|autonomous)|unga resolution"),
    ("Global Digital Compact", SOFT, r"global digital compact"),
    ("G7 Hiroshima AI Process", SOFT, r"hiroshima"),
    ("G20 AI Principles", SOFT, r"g20 (ai )?principles"),
    ("Bletchley Declaration", SOFT, r"bletchley"),
    ("Other AI summit declarations (Seoul, Paris)", SOFT, r"seoul declaration|frontier ai safety commitments|paris (ai action )?summit|ai action summit"),
    ("Asilomar AI Principles", SOFT, r"asilomar"),
    ("Montreal Declaration for Responsible AI", SOFT, r"montr[eé]al declaration"),
    ("Toronto Declaration", SOFT, r"toronto declaration"),
    ("IEEE Ethically Aligned Design and 7000 series", SOFT, r"ethically aligned design|ieee (std )?p?70\d\d\b|ieee 7000"),
    ("EPSRC Principles of Robotics", SOFT, r"epsrc"),
    ("US Blueprint for an AI Bill of Rights", SOFT, r"ai bill of rights"),
    ("Singapore Model AI Governance Framework", SOFT, r"model ai governance framework"),
    ("European Parliament resolution on civil law rules on robotics", SOFT, r"civil law rules on robotics|2015/2103"),
    ("European Declaration on Digital Rights and Principles", SOFT, r"declaration on digital rights and principles"),
    ("Sustainable Development Goals and 2030 Agenda", SOFT, r"sustainable development goals|\bsdgs?\b|2030 agenda|agenda 2030|objetivos de desarrollo sostenible"),
    ("Military AI declarations (Political Declaration, REAIM, NATO, DoD principles)", SOFT, r"political declaration on responsible military|\breaim\b|nato.*(principles|ai strategy)|principles of responsible use|dod (ai )?ethical principles|ethical principles for (ai|artificial intelligence).*(defense|defence)"),
    ("EU general-purpose AI code of practice", SOFT, r"code of practice.*(general-purpose|gpai|ai-generated|transparency of ai)|general-purpose ai code"),
    ("EU AI Act Commission guidelines", SOFT, r"guidelines on (prohibited ai practices|the definition of an? (ai|artificial intelligence) system)"),
    ("Other national AI ethics principles and charters", SOFT, r"(ai|artificial intelligence) ethics (principles|framework)|feat principles|charter for responsible (ai|artificial intelligence)|algorithm charter|ai4people"),
    ("UK public-sector AI and data guidance (ATRS, Data Ethics Framework)", SOFT, r"algorithmic transparency recording standard|data ethics framework|technology code of practice"),
    ("UNICEF policy guidance on AI for children", SOFT, r"unicef policy guidance"),
    ("China AI ethics and governance principles", SOFT, r"new generation (of )?(ai|artificial intelligence) (governance|ethics)|beijing ai principles|china governance principles"),
    ("Japan Social Principles of Human-centric AI", SOFT, r"social principles of human-centric"),
    # technical standards and risk frameworks
    ("NIST AI Risk Management Framework", STD, r"nist ai (rmf|risk management framework)|ai risk management framework|ai rmf|nist ai 100-1"),
    ("SAE J3016 levels of driving automation", STD, r"j3016|sae levels?|levels of driving automation"),
    ("ISO 26262", STD, r"26262"),
    ("ISO 21448 (SOTIF)", STD, r"21448|sotif"),
    ("UL 4600", STD, r"ul ?4600"),
    ("ISO/SAE 21434", STD, r"21434"),
    ("ISO 10218", STD, r"10218"),
    ("ISO/TS 15066", STD, r"15066"),
    ("ISO 13482", STD, r"13482"),
    ("ISO 12100", STD, r"12100"),
    ("ISO 13849", STD, r"13849"),
    ("IEC 61508", STD, r"61508"),
    ("IEC 62443", STD, r"62443"),
    ("ISO 14971", STD, r"14971"),
    ("ANSI/RIA R15.06 and R15.08", STD, r"r15\.0[68]"),
    ("ISO/IEC 42001", STD, r"42001"),
    ("ISO/IEC 23894", STD, r"23894"),
    ("ISO/IEC 22989 and 23053", STD, r"22989|23053"),
    ("ISO/IEC 27001 and 27701", STD, r"27001|27701"),
    ("NIST Cybersecurity Framework", STD, r"nist cybersecurity framework|nist csf"),
    ("ISO standards for robots and medical devices (8373, 13485, 14155)", STD, r"\b(8373|13485|14155)\b"),
    ("ISO/IEC standards (unspecified)", STD, r"^(iso|iec|iso/iec)( standards?)?$"),
    ("ISO 31000", STD, r"31000"),
    ("European harmonised standards (CEN-CENELEC)", STD, r"harmoni[sz]ed standards?|cen-?cenelec|jtc ?21"),
    ("ISO/IEC JTC 1/SC 42 (AI standards committee)", STD, r"sc ?42|jtc ?1\b"),
    ("ASTM standards", STD, r"\bastm\b"),
    # national strategies and plans
    ("National AI strategies (various countries)", STRAT, r"national (ai|artificial intelligence) strategy|estrategia nacional de (ia|inteligencia artificial)|strat[ée]gie nationale (pour l.|en |d.)?(ia|intelligence artificielle)|pan-canadian"),
    ("UK AI white paper and action plans", STRAT, r"ai regulation white paper|pro-innovation approach|ai white paper regulatory principles|ai opportunities action plan|ai sector deal"),
    ("EU AI strategies and plans", STRAT, r"coordinated plan on (ai|artificial intelligence)|ai continent action plan|apply ai strategy|european (ai|data) strategy|white paper on (ai|artificial intelligence)|digital decade"),
    ("China New Generation AI Development Plan and Made in China 2025", STRAT, r"new generation (of )?(ai|artificial intelligence) development plan|made in china 2025"),
    ("African Union Agenda 2063 and Continental AI Strategy", STRAT, r"agenda 2063|continental (ai|artificial intelligence) strategy"),
    ("Gulf national visions (2030, 2040)", STRAT, r"vision 20[34]0"),
    ("Industrial and data strategies (various)", STRAT, r"(?<!european )(industrial|data) strategy|digital single market strategy|europe 2020 strategy"),
    # religious and ethical texts
    ("Papal and Vatican documents, Rome Call", RELIG, r"laudato|fratelli tutti|antiqua et nova|magnifica humanitas|dilexit|encyclical|pontifical|vatican|rome call|call for ai ethics|catholic social teaching"),
    ("Scripture and religious law (Quran, Hadith, Bible, Sharia)", RELIG, r"qur.?an|hadith|shari.?a\b|\bbible\b|talmud|torah"),
    ("Asimov's laws of robotics", RELIG, r"asimov|three laws of robotics"),
    ("Research ethics codes (Helsinki, Belmont, Nuremberg)", RELIG, r"declaration of helsinki|belmont report|nuremberg code"),
    # other governance programmes and bodies
    ("EU research and digital programmes (Horizon, Digital Europe)", OTHER, r"horizon (europe|2020)|digital europe programme|eurohpc"),
    ("Global Partnership on AI", OTHER, r"global partnership on (ai|artificial intelligence)|\bgpai\b(?!.*code)"),
]
RX = [(n, t, re.compile(p)) for n, t, p in INSTRUMENTS]
GOVERNANCE_LIKE = re.compile(
    r"\b(act|acts|law|laws|regulations?|directive|convention|treaty|declaration|charter|covenant|protocol|principles|guidelines?|"
    r"strategy|standards?|iso|iec|ieee|code of (practice|conduct|ethics)|framework|recommendation|resolution|bill|executive order|"
    r"decree|ordinance|constitution|agenda|white paper|action plan|guidance|rules|ley|loi|lei|legge|gesetz|reglamento|règlement|"
    r"regolamento|decreto|décret|directiva|estrategia|stratégie|déclaration|declaración|verordnung|richtlinie|cfr|article)\b|\d{2,4}/\d{2,4}")
EXEMPT = {"labor", "faith", "indigenous"}
MIN_N, MIN_K = 15, 5
plt.rcParams.update({"font.size": 7, "axes.titlesize": 8})


def pct(x): return "n too small" if pd.isna(x) else f"{100 * x:.0f}%"


def save(fig, path):
    fig.savefig(path + ".png", dpi=200); fig.savefig(path + ".pdf"); plt.close(fig)


def blank(T, k, shares, group=None):
    T = T.copy(); keep = T[group].isin(EXEMPT) if group else pd.Series(False, index=T.index)
    small = (T[k] > 0) & (T[k] < MIN_K) & ~keep
    T[k] = T[k].astype("Int64"); T.loc[small, k] = pd.NA; T.loc[small, shares] = np.nan
    return T


def match(text):
    t = str(text).lower()
    return [(n, ty) for n, ty, rx in RX if rx.search(t)]


def shares_by(X, groups, mask, order, label):
    """Share of sources in each group citing at least one instrument of each column of X."""
    rows = []
    for g in order:
        m = mask & (groups == g); n = int(m.sum()); k = X[m].sum()
        p, lo, hi = wilson(k.values, n)
        rows.append(pd.DataFrame({"grouping": label, "group": g, "column": X.columns, "n": n, "k": k.values, "share": p, "low": lo, "high": hi}))
    T = pd.concat(rows, ignore_index=True)
    T.loc[T.n < MIN_N, ["share", "low", "high"]] = np.nan
    return blank(T, "k", ["share", "low", "high"], "group")


def distinctive(X, groups, mask, order, label, top=10):
    rows = []
    for g in order:
        a = mask & (groups == g)
        if a.sum() < MIN_N: continue
        t = odds_table(X, a, mask & ~a).rename(columns={"principle": "instrument"}); t.insert(0, "group", g); rows.append(t)
    T = pd.concat(rows, ignore_index=True); T["q"] = bh(T.p.values); T.insert(0, "grouping", label)
    T = T[(T.q < .05) & (T.z > 0) & (T.k_a >= MIN_K) & (T.diff_pp > 0)]
    return T.sort_values(["group", "z"], ascending=[True, False]).groupby("group").head(top)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--layer", default="closed", choices=["open", "closed"])
    ap.add_argument("--tables", default="/home/user/work/tables")
    ap.add_argument("--private", default="/home/user/work/analysis", help="folder for per-source outputs (outside the repository)")
    a = ap.parse_args()
    S = load(a.tables, a.layer); D = S.docs
    out = os.path.join(RESULTS, a.layer, "35_instruments"); os.makedirs(out, exist_ok=True)
    I = pd.read_csv(os.path.join(a.tables, "instruments.csv"), keep_default_na=False)
    I = I[I.key.isin(D.index) & (I.instrument.str.strip() != "")].reset_index(drop=True)
    hits = I.instrument.map(match)
    I["matched"] = hits.str.len() > 0
    low = I.instrument.str.lower().str.strip()  # a bare "act" is a robot-learning method, not a law
    I["governance_like"] = I.matched | (low.map(lambda x: bool(GOVERNANCE_LIKE.search(x))) & (low != "act"))
    I["category"] = np.where(I.matched, "matched", np.where(I.governance_like, "unmatched governance-looking", "technical tool or other"))
    long = I.assign(hit=hits).explode("hit").dropna(subset=["hit"]).reset_index(drop=True)
    long["name"], long["type"] = long.hit.str[0], long.hit.str[1]
    os.makedirs(a.private, exist_ok=True)
    long[["key", "instrument", "name", "type"]].to_csv(os.path.join(a.private, f"35_instrument_matches_{a.layer}.csv"), index=False)
    I.loc[I.category == "unmatched governance-looking", "instrument"].str.lower().value_counts().head(400).to_csv(
        os.path.join(a.private, f"35_unmatched_governance_like_{a.layer}.csv"))

    main_, plus, phys, gen = S.sets["main"], S.sets["plus"], S.sets["physical"], S.sets["general"]
    inm = I.key.isin(D.index[main_])
    cov = pd.DataFrame({"citations": [len(I[inm])], "matched": [int(I.matched[inm].sum())],
                        "governance_looking": [int(I.governance_like[inm].sum())], "technical_or_other": [int((~I.governance_like[inm]).sum())],
                        "sources_citing_anything": [I.key[inm].nunique()], "sources_with_a_match": [long.key[long.key.isin(D.index[main_])].nunique()],
                        "main_sources": [int(main_.sum())], "dictionary_entries": [len(INSTRUMENTS)]})
    cov["share_of_citations_matched"] = cov.matched / cov.citations
    cov["share_of_governance_looking_matched"] = cov.matched / cov.governance_looking
    cov.to_csv(os.path.join(out, "coverage.csv"), index=False)
    pd.DataFrame(INSTRUMENTS, columns=["instrument", "type", "pattern"]).drop(columns="pattern").to_csv(os.path.join(out, "dictionary_types.csv"), index=False)

    names = [n for n, _, _ in INSTRUMENTS]; itype = {n: t for n, t, _ in INSTRUMENTS}
    X = pd.crosstab(long.key, long.name).clip(upper=1).reindex(index=D.index, columns=names).fillna(0).astype("int8")
    Y = pd.crosstab(long.key, long.type).clip(upper=1).reindex(index=D.index, columns=TYPES).fillna(0).astype("int8")
    Y["technical tool or other"] = I[I.category == "technical tool or other"].groupby("key").size().reindex(D.index).fillna(0).gt(0).astype("int8")
    Y["any governance instrument"] = Y[TYPES].max(axis=1)

    # top 40 in main, physical versus general
    t = odds_table(X, phys, gen).rename(columns={"principle": "instrument", "n_a": "n_physical", "k_a": "k_physical", "share_a": "share_physical",
                                                 "n_b": "n_general", "k_b": "k_general", "share_b": "share_general"})
    t.insert(1, "type", t.instrument.map(itype)); t.insert(2, "k_main", X[main_].sum().values)
    t["notable"] = (t.q < .05) & ((t.diff_pp.abs() >= 5) | (t.log_odds_ratio.abs() >= np.log(1.5)))
    t = t.sort_values("k_main", ascending=False)
    T40 = t.head(40)
    for side in ("physical", "general"):
        T40 = blank(T40, f"k_{side}", [f"share_{side}"])
    T40 = blank(T40, "k_main", [])
    T40.to_csv(os.path.join(out, "top40_physical_vs_general.csv"), index=False)
    blank(blank(t[t.k_main >= MIN_K], "k_physical", ["share_physical"]), "k_general", ["share_general"]).to_csv(
        os.path.join(out, "all_instruments_physical_vs_general.csv"), index=False)

    # types by voice (plus), region (main), physical-AI type (physical)
    voices = [v for v in VOICE_ORDER if (plus & (D.voice == v)).sum()]
    regions = sorted(set(D.wb_region[main_]) - {""})
    ty = explode(D[phys], "physical_ai_types"); ty = ty[ty.physical_ai_types.str.len() > 0]
    tcount = ty.physical_ai_types.value_counts(); ptypes = list(tcount[tcount >= MIN_N].index)
    rows = [shares_by(Y, D.voice, plus, voices, "voice (main plus supplementary)"), shares_by(Y, D.wb_region, main_, regions, "region"),
            shares_by(Y, pd.Series(np.where(phys, "physical AI", "general AI"), index=D.index), main_, ["physical AI", "general AI"], "physical or general")]
    for p_ in ptypes:
        m = pd.Series(D.index.isin(ty.key[ty.physical_ai_types == p_]), index=D.index) & phys
        rows.append(shares_by(Y, pd.Series(p_, index=D.index), m, [p_], "physical-AI type"))
    TY = pd.concat(rows, ignore_index=True); TY.to_csv(os.path.join(out, "instrument_types_by_group.csv"), index=False)
    PV = shares_by(Y[[STD, LAW, HR, SOFT]], D.voice, phys & plus, voices, "voice, physical-AI sources (main plus supplementary)")
    PV.to_csv(os.path.join(out, "physical_sources_anchor_types_by_voice.csv"), index=False)
    pd.concat([distinctive(X, D.voice, plus, voices, "voice (main plus supplementary)"),
               distinctive(X, D.wb_region, main_, regions, "region")]).to_csv(os.path.join(out, "distinctive_instruments.csv"), index=False)
    DV, DR = distinctive(X, D.voice, plus, voices, "voice"), distinctive(X, D.wb_region, main_, regions, "region")

    # figure 1: top instruments, physical vs general
    F = t.head(30).iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.1, 6.4)); y = np.arange(len(F))
    for off, side, col in ((0.2, "physical", "#257de0"), (-0.2, "general", "#f47230")):
        v = np.where((F[f"k_{side}"] > 0) & (F[f"k_{side}"] < MIN_K), np.nan, F[f"share_{side}"] * 100)
        ax.barh(y + off, v, height=0.38, color=col, label=f"{side} AI (n = {int((phys if side == 'physical' else gen).sum())} sources)")
    ax.set_yticks(y, [f"{n} [{itype[n]}]" for n in F.instrument]); ax.set_xlabel("% of sources citing the instrument")
    ax.set_title("The 30 most cited governance instruments in the main corpus,\nphysical-AI versus general-AI sources (bar missing: fewer than 5 sources)", loc="right")
    ax.legend(frameon=False, loc="lower right"); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); save(fig, os.path.join(out, "top_instruments_physical_vs_general"))

    # figure 2: instrument type by voice (heatmap of shares)
    V = TY[TY.grouping.str.startswith("voice")]
    cols = TYPES + ["technical tool or other"]
    P = V.pivot(index="group", columns="column", values="share").reindex(index=voices, columns=cols) * 100
    nn = V.drop_duplicates("group").set_index("group").n
    fig, ax = plt.subplots(figsize=(7.1, 1.6 + 0.24 * len(voices)))
    im = ax.imshow(P.values.astype(float), cmap="Blues", vmin=0, aspect="auto")
    for i in range(P.shape[0]):
        for j in range(P.shape[1]):
            v = P.values[i, j]
            if np.isfinite(v): ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=6, color="white" if v > 0.6 * np.nanmax(P.values) else "black")
    ax.set_xticks(range(len(cols)), cols, rotation=35, ha="right")
    ax.set_yticks(range(len(voices)), [f"{v} (n={nn[v]})" + (" n too small" if nn[v] < MIN_N else "") for v in voices])
    ax.set_title("Sources citing at least one instrument of each type, by voice (%)\nmain corpus plus supplementary documents; blank: fewer than 5 sources or n too small", loc="left")
    fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01).set_label("% of sources")
    fig.tight_layout(); save(fig, os.path.join(out, "instrument_type_by_voice"))

    # summary
    c = cov.iloc[0]
    def top_t(side, k=10):
        r = t.nlargest(k, f"k_{side}")
        return "; ".join(f"{n} {pct(s)}" for n, s in zip(r.instrument, r[f"share_{side}"]))
    tt = t[t.notable & (t.k_physical >= MIN_K) & (t.k_general >= MIN_K)]
    L = [f"# Cited instruments ({a.layer} layer)", "",
         f"Dictionary of {len(INSTRUMENTS)} normalised instruments. In the main corpus ({int(main_.sum())} sources), {int(c.sources_citing_anything)} sources "
         f"cite at least one instrument or tool ({int(c.citations)} citations). The dictionary matches {pct(c.share_of_citations_matched)} of all citations and "
         f"{pct(c.share_of_governance_looking_matched)} of the {int(c.governance_looking)} citations that look like governance instruments; "
         f"{int(c.technical_or_other)} citations ({pct(c.technical_or_other / c.citations)}) are technical tools or other references. "
         f"{int(c.sources_with_a_match)} sources ({pct(c.sources_with_a_match / c.main_sources)}) cite at least one dictionary instrument.", "",
         f"Most cited by physical-AI sources (n = {int(phys.sum())}): {top_t('physical')}.", "",
         f"Most cited by general-AI sources (n = {int(gen.sum())}): {top_t('general')}.", "",
         "Notably more often cited by physical-AI sources: " + "; ".join(f"{r.instrument} {pct(r.share_physical)} vs {pct(r.share_general)}" for r in tt[tt.log_odds_ratio > 0].nlargest(10, "z").itertuples()) + ".", "",
         "Notably more often cited by general-AI sources: " + "; ".join(f"{r.instrument} {pct(r.share_physical)} vs {pct(r.share_general)}" for r in tt[tt.log_odds_ratio < 0].nsmallest(10, "z").itertuples()) + ".", "",
         "Share of sources citing at least one instrument of each type, physical / general: " + "; ".join(
             f"{ty_} {pct(Y.loc[phys, ty_].mean())} / {pct(Y.loc[gen, ty_].mean())}" for ty_ in TYPES + ["any governance instrument"]) + ".", "",
         "## Physical-AI sources: what they anchor to, by voice (main plus supplementary; technical standard / binding law / human-rights instrument / soft-law principles)", ""]
    for v in voices:
        r = PV[PV.group == v].set_index("column")
        if r.n.iloc[0] >= MIN_N:
            L.append(f"- {v} (n = {r.n.iloc[0]}): " + " / ".join(pct(r.share[ty_]) for ty_ in (STD, LAW, HR, SOFT)))
    L += ["", "## Instrument types by voice (all sources, main plus supplementary)", ""]
    for v in voices:
        r = TY[(TY.grouping.str.startswith("voice")) & (TY.group == v)].set_index("column")
        if r.n.iloc[0] >= MIN_N:
            L.append(f"- {v} (n = {r.n.iloc[0]}): " + ", ".join(f"{ty_} {pct(r.share[ty_])}" for ty_ in TYPES[:6]))
    L += ["", "## Instrument types by physical-AI type (technical standard / binding law / human-rights instrument / soft law / treaty)", ""]
    for p_ in ptypes:
        r = TY[(TY.grouping == "physical-AI type") & (TY.group == p_)].set_index("column")
        L.append(f"- {p_} (n = {r.n.iloc[0]}): " + " / ".join(pct(r.share[ty_]) for ty_ in (STD, LAW, HR, SOFT, TREATY)))
    L += ["", "## Most distinctive instruments (group against the rest, q < 0.05, at least 5 sources)", ""]
    for lab, Dd in (("voice", DV), ("region", DR)):
        for g, d in Dd.groupby("group"):
            L.append(f"- {lab} {g}: " + "; ".join(f"{r.instrument} ({pct(r.share_a)} vs {pct(r.share_b)})" for r in d.head(5).itertuples()))
    L += ["", "## Caveats", "",
          "- Citations are the first-pass reader's list of what each source cites; long documents are read in excerpt, so citation counts are lower bounds.",
          "- The dictionary is built from the most frequent strings; less common national laws fall under 'unmatched governance-looking' and are not counted by type.",
          "- 'Technical tool or other' is a simple rule (no match and no legal or policy keyword) and includes datasets, simulators, algorithms and literature.",
          "- Several umbrella entries (international humanitarian law, national AI strategies, national constitutions) group references of different precision."]
    open(os.path.join(out, "35_instruments_summary.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
