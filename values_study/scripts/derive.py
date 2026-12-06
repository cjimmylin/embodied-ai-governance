"""Comparison groups derived from the first-pass readings (used by every analysis script).

add_groups(D, reference_dir) adds to the docs table:
  voice         who is speaking, in 15 groups. For supplementary documents the collectors' grouping, which rests on
                who the issuer is, overrides the reading for labor, faith and Indigenous organisations.
  org           the issuing organisation: the first issuer named in the reading, lower-cased; the web host if none.
                Used to cluster sources from the same organisation (web hosts mix many issuers in repositories).
  role          rule-maker, builder, scholar, advocate, media, other
  iso2          first issuer country (ISO 3166-1 alpha-2), or EU / INT
  wb_region, income, north_south   World Bank region and income group of that country
  year, period  year issued and five periods; where the reading found no date, the year in the web address
                (arXiv number or a year in the path) is used and year_source says so
  physical      True when the reading rates physical AI central or relevant
  physical_votes  how many of three readers (this reading, Jev router, Jev 1.14) rate it central or relevant
  usable        a readable document that is about AI at least in part
"""
import os, re
import pandas as pd

VOICE = {"national_government": "government", "legislature": "government", "subnational_government": "government", "court": "government",
         "regulator_or_agency": "regulator", "intergovernmental_body": "intergovernmental", "standards_body": "standards body",
         "company": "industry", "industry_association": "industry", "academic": "academia", "think_tank": "think tank",
         "civil_society": "civil society", "labor_union": "labor", "faith_body": "faith", "professional_body": "professional body",
         "multistakeholder_initiative": "multistakeholder", "news_media": "news media", "individual_or_other": "other", "unknown": "other"}
ROLE = {"government": "rule-maker", "regulator": "rule-maker", "intergovernmental": "rule-maker", "standards body": "builder", "industry": "builder",
        "academia": "scholar", "think tank": "scholar", "civil society": "advocate", "labor": "advocate", "faith": "advocate",
        "professional body": "advocate", "indigenous": "advocate", "multistakeholder": "other", "news media": "media", "other": "other"}
VOICE_ORDER = ["government", "regulator", "intergovernmental", "standards body", "industry", "academia", "think tank", "professional body",
               "civil society", "labor", "faith", "indigenous", "multistakeholder", "news media", "other"]
EU = {"AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE"}
FIX = {"UK": "GB", "EL": "GR", "INTL": "INT", "UN": "INT", "XX": "", "N/A": "", "NONE": ""}   # "NA" is kept: in the readings it is Namibia (checked: every use names a Namibian body)
PERIODS = [(0, 2016, "to 2016"), (2017, 2019, "2017 to 2019"), (2020, 2022, "2020 to 2022"), (2023, 2024, "2023 to 2024"), (2025, 2100, "2025 to 2026")]

def url_year(u):
    """Year from an arXiv number or a four-digit year in the path of a web address."""
    u = str(u)
    m = re.search(r"arxiv\.org/(?:abs|pdf|html)/(\d\d)\d\d\.\d{4,5}", u)
    if m and 7 <= int(m.group(1)) <= 26: return 2000.0 + int(m.group(1))
    m = re.search(r"(?<!\d)(199\d|20[0-2]\d)(?!\d)", u.split("?")[0])
    return float(m.group(1)) if m and 1990 <= int(m.group(1)) <= 2026 else float("nan")

def add_groups(D, reference_dir):
    D = D.copy()
    W = pd.read_csv(os.path.join(reference_dir, "countries_worldbank.csv"), keep_default_na=False).set_index("iso2")
    D["voice"] = D.issuer_type.map(VOICE).fillna("other")
    if "subgroup" in D:
        D.loc[D.subgroup.fillna("").str.startswith("Indigenous"), "voice"] = "indigenous"
    if "group" in D:
        D.loc[D.group.fillna("") == "labor", "voice"] = "labor"
        D.loc[D.group.fillna("") == "faith", "voice"] = "faith"
    host = D.link.map(lambda u: re.sub(r"^www\.", "", re.sub(r"^https?://", "", str(u)).split("/")[0].lower())) if "link" in D else ""
    first = D.issuer_names.fillna("").map(lambda v: re.sub(r"\s+", " ", str(v).split(" | ")[0].strip().lower()))
    D["org"] = first.where(first.str.len() > 0, host)
    D["role"] = D.voice.map(ROLE)
    def first_iso(s):
        for c in str(s if isinstance(s, str) else "").split("|"):
            c = FIX.get(c.strip().upper(), c.strip().upper())
            if c in W.index or c in ("EU", "INT"): return c
        return ""
    D["iso2"] = D.issuer_countries.map(first_iso)
    D["wb_region"] = D.iso2.map(lambda c: "International" if c == "INT" else "European Union (body)" if c == "EU" else W.wb_region.get(c, ""))
    D["income"] = D.iso2.map(lambda c: "International" if c in ("INT", "EU") else W.wb_income_group.get(c, ""))
    D["north_south"] = D.income.map(lambda v: "high income" if v == "High income" else "international" if v == "International"
                                    else "low and middle income" if v else "")
    y = D.date_issued.astype(str).str.extract(r"^((?:19|20)\d\d)")[0].astype(float)
    if "year" in D: y = y.fillna(pd.to_numeric(D.year, errors="coerce"))
    y = y.where((y >= 1990) & (y <= 2026))
    u = D.link.map(url_year) if "link" in D else pd.Series(float("nan"), index=D.index)
    D["year_source"] = ["reading" if a == a else "web address" if b == b else "" for a, b in zip(y, u)]
    D["year"] = y.fillna(u)
    D["period"] = D.year.map(lambda v: next((n for a, b, n in PERIODS if a <= v <= b), "") if v == v else "")
    cr = {"central", "relevant"}
    D["physical"] = D.physical_ai_relevance.isin(cr)
    votes = D.physical.astype(int)
    for c in ("router_physical_relevance", "jev114_physical_relevance"):
        if c in D: votes = votes + D[c].isin(cr).astype(int)
    D["physical_votes"] = votes
    D["usable"] = D.page_quality.isin(["full_document", "partial_or_excerpt"]) & D.about_ai.isin(["yes", "partly"])
    return D
