"""Shared helpers: link keys, the physical-AI lexicon, passages around its hits,
and a small OpenRouter client with resume and a spend cap.

Physical AI here means machines that sense and act in the physical world: robots
(industrial, service, care, social, humanoid, surgical), automated and autonomous
vehicles, drones and unmanned aircraft, autonomous vessels and trains, autonomous
weapons, exoskeletons, and "embodied AI". Software called a robot (chatbots, RPA,
robo-advisors, crawlers) is not physical AI.
"""
import gzip, hashlib, json, os, re, threading, time

import requests

# --------------------------------------------------------------------------- keys

def norm(u):
    return re.sub(r"^https?://(www\.)?", "", str(u).strip().lower()).rstrip("/")


def key(u):
    return hashlib.sha1(norm(u).encode()).hexdigest()[:16]


def read_gz(path):
    with gzip.open(path, "rt", encoding="utf8", errors="replace") as f:
        return f.read()


# ------------------------------------------------------------------------ lexicon
# Families of terms. "strong" families name a physical-AI system; "weak" families
# name something that often, but not always, concerns one (generic autonomy,
# machinery law, driver assistance). Case-sensitive abbreviations are separate.

_I = re.I
FAMILIES = {
    # robots, in general and by kind
    "robot": (r"rob[oóôò]t|rob[ôó]s?\b|roboter|robotti|ρομπότ|ロボット|机器人|機器人|로봇|робот|روبوت|ربات|רובוט|"
              r"หุ่นยนต์|रोबोट|người máy|\bcobot|humanoid|humanoide|гуманоид|휴머노이드|人形机器|人型机器|ヒューマノイド|"
              r"android robot|რობოტ|ռոբոտ|রোবট|روبوٹ|ரோபோ|ሮቦት|រ៉ូបូត|ရိုဘော့|ໂຣບອດ|රොබෝ", _I),
    "embodied": (r"embodied (ai|artificial intelligence|intelligence|agent)|physical ai\b|physical artificial "
                 r"intelligence|具身智能|具身人工智能|フィジカルAI|身体性AI|피지컬\s?AI|체화\s?(지능|인공지능)|"
                 r"ia (incorporada|encarnada|física)|ia incarnée|verkörperte (ki|intelligenz)|"
                 r"cyber[- ]physical system", _I),
    "vehicle": (r"autonomous (vehicle|car|driving|truck|bus|shuttle|taxi|mobility)|automated (vehicle|driving|"
                r"lane keeping)|self[- ]driving|driverless|robotaxi|robo-taxi|connected and (automated|autonomous)|"
                r"highly automated|automated driving system|driving automation|"
                r"veh[ií]culos? aut[oó]nomos?|conducci[oó]n (aut[oó]noma|automatizada)|"
                r"ve[ií]culos? aut[ôó]nomos?|condução (aut[ôó]noma|automatizada)|"
                r"v[ée]hicules? (autonomes?|automatis[ée]s?|à délégation de conduite|sans conducteur)|"
                r"conduite (autonome|automatis[ée]e)|autonome[sn]? fahr|automatisierte[sn]? fahr|selbstfahrend|"
                r"fahrerlos|guida autonoma|veicol[oi] (a guida autonoma|autonom[oi])|zelfrijdend|självkörande|"
                r"selvkørende|selvkjørende|pojazd\w* autonomiczn|autonomn\w* vozidl|otonom ara[çc]|"
                r"sürücüsüz|kendaraan otonom|xe tự lái|ยานยนต์ไร้คนขับ|รถยนต์ไร้คนขับ|"
                r"自動運転|自动驾驶|自動駕駛|无人驾驶汽车|無人駕駛|自駕車|智能网联汽车|智能網聯|自动驾驶汽车|"
                r"자율주행|무인\s?차량|беспилотн\w* (автомобил|транспорт)|автономн\w* (автомобил|транспорт)|"
                r"высокоавтоматизированн|مركبات? ذاتية القيادة|المركبات ذاتية القيادة|رכב אוטונומי|"
                r"رانندگی خودکار|خودروی? خودران|"
                # smaller European languages, Greek, South Asian
                r"itseohjautuv|itseajav|automaattiajami|automaatti(nen|sen|set|sten) ajoneuvo|önvezető|"
                r"autonóm jármű|vehicul\w* autonom|conducere\w* autonom|autonomn\w* vozil|автономн\w* превозн|"
                r"автономн\w* возил|isesõitev|isejuhtiv|autonomin\w* (automobil|transporto)|"
                r"(autonom|bezpilota)\w* transportlīdzek|αυτόνομ\w* (όχημα|οχήμα|οδήγησ)|自動走行|自主驾驶|"
                r"स्वचालित वाहन|चालक रहित|kenderaan (autonomi|pandu sendiri)|автономн\w* транспортн\w* засоб|"
                r"безпілотн\w* (автомобіл|транспорт)", _I),
    "drone": (r"\bdrones?\b|\bdron(es)?\b|\bdroni\b|\bdrohnen?\b|drönare|unmanned aerial|unmanned aircraft|"
              r"uncrewed aircraft|uncrewed aerial|remotely piloted|unmanned air|"
              r"aeronaves? (no|não) tripuladas?|aeronaves? (pilotadas? a distancia|remotamente pilotadas?)|"
              r"a[ée]ronefs? (sans [ée]quipage|sans pilote|t[ée]l[ée]pilot[ée]s?|circulant sans)|"
              r"unbemannte[rsn]? (luftfahr|flug)|aeromobil[ei] a pilotaggio remoto|onbemande luchtva|"
              r"obemannade luftfart|bezzałogow|bezpilotn|μη επανδρωμέν|insansız hava ara|"
              r"pesawat (udara )?tanpa awak|tàu bay không người lái|phương tiện bay không người lái|"
              r"อากาศยานไร้คนขับ|โดรน|ड्रोन|ドローン|無人航空機|无人机|無人機|无人驾驶航空器|民用无人|"
              r"드론|무인항공기|무인비행장치|무인기|беспилотн\w* (летательн|авиацион|воздушн)|безпілотн|"
              r"طائرات? بدون طيار|الطائرات المسيرة|الطائرات بدون طيار|רחפ[ןנ]|כלי טיס בלתי מאויש|پهپاد|"
              r"u-space|beyond visual line of sight|"
              # further inflected forms and languages
              r"\bdr[oó]o?n[a-zăąęėįųūāēīõäöüåæø]{1,5}\b|\bдрон\w*|безпилотн|"
              r"беспилотн\w* (суд|аппарат|авиа)|ұшқышсыз|miehittämät\w* ilma-alu|pilóta nélküli|bezpilota|"
              r"bepiloč|mehitamata|bespilotn|brezpilotn|fără pilot|ubemand\w* (luftfart|fly)|"
              r"ड्रोन|ড্রোন|ڈرون|ட்ரோன்|ድሮን|ដ្រូន|ဒရုန်း|ໂດຣນ|ඩ්\u200dරෝන|დრონ|դրոն|pilotsuz|"
              r"ndege (zisizo|isiyo) na rubani|aeronav\w* fără|μη επανδρωμέν|συστήματα μη επανδρωμένων", _I),
    "vessel_rail": (r"autonomous (ship|vessel|surface|underwater|train|rail)|maritime autonomous|unmanned "
                    r"(surface|underwater|maritime|vessel|ship)|uncrewed (vessel|surface)|autonomous shipping|"
                    r"navires? autonomes?|buques? aut[oó]nomos?|自律航行|自动驾驶船|智能船舶|无人船|자율운항|"
                    r"автономн\w* суд", _I),
    "weapon": (r"lethal autonomous|autonomous weapon|killer robot|autonomy in weapon|weapons? systems? with "
               r"autonom|armed drone|military robot|loitering munition|armas? aut[oó]nomas?|robots asesinos|"
               r"armes? (l[ée]tales? )?autonomes?|autonome waffen|自律型致死|自律型兵器|致命性自主武器|自主武器|"
               r"자율\s?(살상)?\s?무기|автономн\w* (оружи|систем\w* вооруж)|الأسلحة (الفتاكة )?(ذاتية|المستقلة)", _I),
    "exo_medical": (r"exoskelet|exosquelette|exoesqueleto|exosuit|wearable robot|外骨格|外骨骼|외골격|"
                    r"robotic surgery|robot[- ]assisted|robotic[- ]assisted|surgical robot|cirug[ií]a rob[oó]tica|"
                    r"chirurgie robotique|手術支援ロボ|手术机器人|수술\s?로봇", _I),
    # weaker signals
    "autonomy_generic": (r"autonomous (system|machine|agent|device|technolog|mobile)|unmanned (system|vehicle|"
                         r"ground)|uncrewed (system|vehicle)|autonomous and intelligent systems|intelligent "
                         r"machine|sistemas? aut[oó]nomos?|syst[èe]mes? autonomes?|autonome systeme|"
                         r"无人系统|无人驾驶|無人化|무인이동체|무인\s?시스템|беспилотн", _I),
    "machinery_law": (r"machinery (regulation|directive)|2023/1230|2006/42/ec|safety of machinery|"
                      r"maschinenverordnung|reglamento (de|sobre) m[aá]quinas|règlement machines|"
                      r"driver assistance|advanced driver|type[- ]approval of (motor )?vehicles|"
                      r"low[- ]altitude econom|低空经济|低空經濟", _I),
}
# abbreviations that only mean physical AI in capitals
ABBREV = {
    "drone": r"\b(UAVs?|UAS|sUAS|RPAS|UASs|BVLOS|UTM|БПЛА|БпЛА|БАС|БВС|ΣμηΕΑ)\b",
    "weapon": r"\b(LAWS|AWS)\b(?= |,|\.|\))",
    "vehicle": r"\b(ADS|ADAS|CAVs?|AVs|ALKS)\b",
    "vessel_rail": r"\b(MASS|USVs?|UUVs?|AUVs?)\b",
    "robot": r"\b(AGVs?|AMRs?)\b",
}
# software "robots" and page furniture that must not count
NOT_PA = re.compile(r"robots\.txt|not a robot|i'?m not a robot|no soy un robot|robotic process automation|"
                    r"robo[- ]?advis|chat ?bots?|robocall|robot de (conversaci|charla)|web robots?|"
                    r"meta name=.robots", re.I)
STRONG = ("robot", "embodied", "vehicle", "drone", "vessel_rail", "weapon", "exo_medical")
WEAK = ("autonomy_generic", "machinery_law")

_RX = {f: re.compile(p, fl) for f, (p, fl) in FAMILIES.items()}
_AB = {f: re.compile(p) for f, p in ABBREV.items()}


def find_hits(text):
    """All lexicon hits as (start, end, family), software-robot phrases removed."""
    if not text:
        return []
    masked = NOT_PA.sub(lambda m: " " * len(m.group(0)), text)
    hits = []
    for fam, rx in _RX.items():
        hits += [(m.start(), m.end(), fam) for m in rx.finditer(masked)]
    for fam, rx in _AB.items():
        hits += [(m.start(), m.end(), fam) for m in rx.finditer(masked)]
    hits.sort()
    return hits


def hit_stats(text):
    """Counts by family, strong and weak totals, density per 10,000 characters, and
    how far through the text the hits spread (share of ten equal slices with a hit)."""
    hits = find_hits(text)
    by = {}
    for _, _, f in hits:
        by[f] = by.get(f, 0) + 1
    strong = sum(by.get(f, 0) for f in STRONG)
    weak = sum(by.get(f, 0) for f in WEAK)
    n = max(len(text), 1)
    slices = {min(9, s * 10 // n) for s, _, f in hits if f in STRONG}
    return {"n_strong": strong, "n_weak": weak, "by_family": by,
            "density": round(strong * 10000 / n, 2), "spread": len(slices),
            "first_pos": round(hits[0][0] / n, 3) if hits else None}


def passages(text, budget=14000, width=420, max_n=40):
    """Windows of text around hits, merged where they overlap. When there are more
    than fit the budget, windows are taken evenly through the document, so the
    reader can tell a document that is about physical AI throughout from one with
    a single section on it. Returns (list of (position share, passage), n windows found)."""
    hits = [h for h in find_hits(text)]
    if not hits:
        return [], 0
    wins = []
    for s, e, _ in hits:
        a, b = max(0, s - width), min(len(text), e + width)
        if wins and a <= wins[-1][1]:
            wins[-1][1] = max(wins[-1][1], b)
        else:
            wins.append([a, b])
    total = len(wins)
    per = max(300, min(2 * width + 200, budget // max(1, min(total, max_n))))
    if total > max_n or sum(b - a for a, b in wins) > budget:
        k = max(1, min(max_n, budget // per))
        idx = sorted({round(i * (total - 1) / max(1, k - 1)) for i in range(k)}) if total > k else range(total)
        wins = [wins[i] for i in idx]
    out, used = [], 0
    for a, b in wins:
        if b - a > per:  # trim a long merged window around its middle
            m = (a + b) // 2
            a, b = m - per // 2, m + per // 2
        seg = " ".join(text[a:b].split())
        if used + len(seg) > budget:
            break
        out.append((round(a / max(len(text), 1), 2), seg))
        used += len(seg)
    return out, total


# --------------------------------------------------------------------- OpenRouter
OR_URL = "https://openrouter.ai/api/v1/chat/completions"
OR_HEADERS = {"Content-Type": "application/json",
              "Authorization": "Bearer " + os.environ.get("OPENROUTER_API_KEY", "proxy-adds-key")}


def parse_json(content):
    s = re.sub(r"^```(?:json)?|```$", "", (content or "").strip(), flags=re.M).strip()
    return json.loads(s[s.find("{"):s.rfind("}") + 1])


def ask(model, system, user, max_tokens=1200, tries=5):
    body = {"model": model, "messages": [{"role": "system", "content": system},
                                         {"role": "user", "content": user}],
            "response_format": {"type": "json_object"}, "max_tokens": max_tokens,
            "temperature": 0, "usage": {"include": True}}
    last = None
    for attempt in range(tries):
        try:
            r = requests.post(OR_URL, headers=OR_HEADERS, json=body, timeout=240)
            if r.status_code in (429, 500, 502, 503, 504, 529):
                last = f"HTTP {r.status_code}: {r.text[:200]}"; time.sleep(2 ** attempt * 3); continue
            d = r.json()
            if "error" in d:
                last = json.dumps(d["error"])[:300]; time.sleep(2 ** attempt * 3); continue
            u = d.get("usage") or {}
            return {"answer": parse_json(d["choices"][0]["message"]["content"]), "model": d.get("model"),
                    "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
                    "cost": u.get("cost") or 0.0}
        except Exception as e:  # noqa: BLE001
            last = type(e).__name__ + ": " + str(e)[:200]; time.sleep(2 ** attempt * 2)
    return {"error": last}


class Log:
    """Append-only JSONL with resume: records that carry an answer are done."""

    def __init__(self, path):
        self.path, self.done, self.spent = path, set(), 0.0
        self.lock = threading.Lock()
        if os.path.exists(path):
            with open(path) as f:
                for l in f:
                    try:
                        x = json.loads(l)
                    except json.JSONDecodeError:
                        continue
                    if "answer" in x:
                        self.done.add(x["key"])
                    self.spent += x.get("cost") or 0.0
        self.f = open(path, "a")

    def write(self, rec):
        with self.lock:
            self.f.write(json.dumps(rec, ensure_ascii=False) + "\n"); self.f.flush()
            self.spent += rec.get("cost") or 0.0


def load_answers(path):
    """key -> last record with an answer."""
    out = {}
    if not os.path.exists(path):
        return out
    with open(path) as f:
        for l in f:
            try:
                x = json.loads(l)
            except json.JSONDecodeError:
                continue
            if "answer" in x:
                out[x["key"]] = x
    return out
