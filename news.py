#!/usr/bin/env python3
"""
Piaci hírek app – hírgyűjtő v0.1 (ingyenes RSS-források)

Mit csinál:
  1. Letölti a hivatalos és a nagy pénzügyi hírforrások RSS-csatornáit.
  2. Kiszűri a piaci szempontból irreleváns híreket, és kulcsszavak alapján besorolja őket:
     Makro, Vállalati, Geopolitika, Kripto, AI, Egyéb.
  3. Pontozza a fontosságot (Alacsony / Közepes / Magas), kiszűri az ismétlődéseket.
  4. Felismeri a hírben említett cégeket (tickerek), a CPI/NFP híreket a valós historikus adathoz köti.
  5. Magyarra fordítja a címet és a kivonatot (ingyenes gépi fordítás, ha elérhető).
  6. Ha egy várt esemény (CPI, NFP, Fed-döntés, PPI, GDP, PCE) hivatalos adata megjelent, az előzetes hírt frissíti:
     hozzáteszi a megjelent adatot, és a hír megjelenése óta mért tényleges piaci reakciót (5 perces árakból).
  7. A friss (alapból 14 napos) híreket a data/news.json tartalmazza, a régebbieket havi fájlokba archiválja
     (data/archive/ÉÉÉÉ-HH.json), és vezeti a napi összesítőt (data/days.json) a naptár jelöléseihez.

Nincs benne előzetes hatásbecslés és AI-elemzés (ingyenes üzemmód).

Használat:
  python news.py --out data/news.json
  python news.py --out data/news.json --no-translate
"""
import argparse, hashlib, html, json, re, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

LOCAL = ZoneInfo("Europe/Budapest")
UA = "FinanceNewsApp/1.0 (personal project)"

# (név, URL, alaptípus, súly). Alaptípus None: csak akkor kerül be, ha a kulcsszavak besorolják.
FEEDS = [
    ("Federal Reserve", "https://www.federalreserve.gov/feeds/press_all.xml", "Makro", 2),
    ("BLS", "https://www.bls.gov/feed/bls_latest.rss", "Makro", 2),
    ("EIA – Today in Energy", "https://www.eia.gov/rss/todayinenergy.xml", "Egyéb", 1),
    ("SEC", "https://www.sec.gov/news/pressreleases.rss", "Egyéb", 1),
    ("CNBC – Top news", "https://www.cnbc.com/id/100003114/device/rss/rss.html", None, 1),
    ("CNBC – Economy", "https://www.cnbc.com/id/20910258/device/rss/rss.html", "Makro", 1),
    ("CNBC – Finance", "https://www.cnbc.com/id/10000664/device/rss/rss.html", None, 1),
    ("CNBC – Technology", "https://www.cnbc.com/id/19854910/device/rss/rss.html", None, 1),
    ("MarketWatch – Top stories", "https://feeds.content.dowjones.io/public/rss/mw_topstories", None, 1),
    ("MarketWatch – MarketPulse", "https://feeds.content.dowjones.io/public/rss/mw_marketpulse", None, 1),
    ("Yahoo Finance", "https://finance.yahoo.com/news/rssindex", None, 1),
    ("BBC – Business", "http://feeds.bbci.co.uk/news/business/rss.xml", None, 1),
    ("BBC – World", "http://feeds.bbci.co.uk/news/world/rss.xml", None, 1),
    ("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml", None, 1),
    ("CoinDesk", "https://www.coindesk.com/arc/outboundfeeds/rss/", "Kripto", 1),
    ("Cointelegraph", "https://cointelegraph.com/rss", "Kripto", 1),
    ("TechCrunch – AI", "https://techcrunch.com/category/artificial-intelligence/feed/", "AI", 1),
    ("The Verge – AI", "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml", "AI", 1),
]

# besorolás: az első találó szabály nyer
RULES = [
    ("Kripto", re.compile(r"\b(bitcoin|btc|ethereum|ether|crypto\w*|stablecoins?|coinbase|spot etfs?)\b", re.I)),
    ("AI", re.compile(r"\b(artificial intelligence|openai|anthropic|nvidia|semiconductors?|chipmakers?|"
                      r"data cent(?:er|re)s?|gpus?|hbm|llms?|ai (?:chips?|stocks?|models?|spending|boom|bubble))\b", re.I)),
    ("Makro", re.compile(r"\b(fed|fomc|federal reserve|inflation|cpi|ppi|pce|payrolls?|nonfarm|jobs report|"
                         r"unemployment|jobless claims|gdp|treasury yields?|interest rates?|rate (?:hike|cut|decision)s?|"
                         r"retail sales|consumer (?:price|confidence|sentiment)|recession|tariffs?)\b", re.I)),
    ("Vállalati", re.compile(r"\b(earnings|quarterly results|guidance|acquisitions?|merger|ipo|buyback|"
                             r"revenue|profit|shares (?:rose|fell|jump\w*|slump\w*|surge\w*|plung\w*)|"
                             r"stock (?:jump\w*|slump\w*|plung\w*|surg\w*))\b", re.I)),
]
GEO = re.compile(r"\b(war|iran\w*|russia\w*|ukrain\w*|israel\w*|gaza|ceasefire|missiles?|china|taiwan|nato|houthi\w*|red sea|middle east|venezuela\w*)\b", re.I)
ECON = re.compile(r"\b(oil|crude|gas|lng|energy|sanctions?|tariffs?|trade|shipping|tankers?|markets?|stocks?|economy|economic|currency|dollar|exports?|imports?|supply|embargo|pipeline|opec\+?|inflation|prices?|investors?)\b", re.I)
MIL = re.compile(r"\b(war|warfare|military|troops?|missiles?|drones?|air ?strikes?|strikes? (?:on|in|against)|invasion|invad\w*|ceasefire|truce|peace (?:talks|deal)|nuclear|nato|summit|treaty|blockade|coup|armed forces|navy|warships?|defen[cs]e (?:ministry|minister|spending|pact)|hostages?|annex\w*)\b", re.I)
STRONG_GEO = re.compile(r"\b(opec\+?|sanctions?|embargo|hormuz|strait of|oil prices?|crude|pipeline|tariffs?)\b", re.I)
NOISE = re.compile(r"\b(evict\w*|murder\w*|stabb\w*|football|soccer|cricket|tennis|celebrit\w*|obituar\w*|wedding|recipes?|horoscope|royal family|actor|actress|singer|film|movie|album|earthquake|wildfire|flood\w*)\b", re.I)
CRYPTO_KW = re.compile(r"\b(bitcoin|btc|ethereum|ether|eth|crypto\w*|blockchain|stablecoins?|tokens?|tokeni[sz]\w*|defi|nfts?|altcoins?|solana|xrp|ripple|dogecoin|binance|coinbase|kraken|tether|usdc|usdt|circle internet|digital assets?|web3|miners?|halving|satoshi|spot etfs?|etfs?|microstrategy|saylor|polymarket)\b", re.I)
BLOCKFILE = Path(__file__).with_name("blocklist.txt")


def is_geo(text):
    """Geopolitikai hír: katonai/diplomáciai esemény (háború, tűzszünet, NATO, csúcstalálkozó, szankció stb.) vagy piaci vonatkozású konfliktushír. Emberi sorsokról, bűnügyről, sportról, szórakozásról szóló hír nem az."""
    if STRONG_GEO.search(text):
        return True
    if NOISE.search(text):
        return False
    return bool(MIL.search(text) or (GEO.search(text) and ECON.search(text)))


def load_blocklist():
    """A blocklist.txt sorai (üres sorok és # megjegyzések nélkül) kis- és nagybetűtől független kifejezések: a találó hírek kimaradnak."""
    if not BLOCKFILE.exists():
        return None
    words = [l.strip() for l in BLOCKFILE.read_text(encoding="utf-8").splitlines() if l.strip() and not l.strip().startswith("#")]
    return re.compile("|".join(words), re.I) if words else None


BLOCK = load_blocklist()
AI_UP = re.compile(r"\bAI\b")
KEEP_BASE = {"Makro", "Kripto", "AI", "Egyéb"}

HIGH_KW = re.compile(r"\b(rate decision|rate hike|rate cut|raises rates|cuts rates|fomc|cpi|payrolls|nonfarm|jobs report|"
                     r"gdp|sanctions?|war|invasion|default|shutdown|bankrupt\w*|plung\w*|surg\w*|soar\w*|crash\w*|"
                     r"record|halt\w*|tariffs?|earnings|guidance|etf)\b", re.I)
TOP_KW = re.compile(r"\b(fomc|rate decision|cpi|consumer price index|producer price index|employment situation|nonfarm|payrolls|jobs report|gdp)\b", re.I)

COMPANIES = {
    "nvidia": "NVDA", "tesla": "TSLA", "apple": "AAPL", "microsoft": "MSFT", "amazon": "AMZN", "alphabet": "GOOGL",
    "google": "GOOGL", "meta platforms": "META", "jpmorgan": "JPM", "bank of america": "BAC", "goldman sachs": "GS",
    "citigroup": "C", "wells fargo": "WFC", "exxon": "XOM", "chevron": "CVX", "occidental": "OXY", "delta air": "DAL",
    "coinbase": "COIN", "microstrategy": "MSTR", "marathon digital": "MARA", "robinhood": "HOOD", "micron": "MU",
    "western digital": "WDC", "advanced micro devices": "AMD", "taiwan semiconductor": "TSM", "tsmc": "TSM",
    "broadcom": "AVGO", "super micro": "SMCI", "intel": "INTC", "qualcomm": "QCOM", "oracle": "ORCL",
    "palantir": "PLTR", "salesforce": "CRM", "servicenow": "NOW", "snowflake": "SNOW", "coreweave": "CRWV",
    "pfizer": "PFE", "merck": "MRK", "eli lilly": "LLY", "unitedhealth": "UNH", "walmart": "WMT",
    "caterpillar": "CAT", "deere": "DE", "coca-cola": "KO", "home depot": "HD", "lennar": "LEN", "schwab": "SCHW",
    "rivian": "RIVN", "ford motor": "F", "albemarle": "ALB", "newmont": "NEM", "valero": "VLO", "vistra": "VST",
    "constellation energy": "CEG", "vertiv": "VRT", "arista": "ANET", "asml": "ASML", "applied materials": "AMAT",
    "skyworks": "SWKS", "spacex": None,
}
SECTORS = [  # (minta, tickerek, indoklás)
    (re.compile(r"\b(oil|crude|opec|hormuz|pipeline)\b", re.I), ["XOM", "OXY", "CVX", "DAL"], "olajár-érzékeny"),
    (re.compile(r"\b(bitcoin|crypto\w*|ethereum|stablecoins?)\b", re.I), ["COIN", "MSTR", "MARA", "HOOD"], "kriptokitettség"),
    (re.compile(r"\b(chips?|semiconductors?|gpus?|ai)\b", re.I), ["NVDA", "AMD", "TSM", "AVGO"], "AI- és félvezetőlánc"),
    (re.compile(r"\b(bank|banks|banking)\b", re.I), ["JPM", "BAC", "GS", "C"], "banki kitettség"),
    (re.compile(r"\b(treasury yields?|rate (?:hike|cut)|fomc|fed)\b", re.I), ["JPM", "TLT", "LEN", "O"], "kamatérzékeny"),
]


def clean(t):
    t = re.sub(r"<[^>]+>", " ", t or "")
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def shorten(t, n=420):
    if len(t) <= n:
        return t
    cut = t[:n]
    k = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    return cut[:k + 1] if k > 150 else cut.rsplit(" ", 1)[0] + "…"


def esc(t):
    return html.escape(t, quote=False)


def classify(text, base):
    if BLOCK and BLOCK.search(text):
        return None
    for name, rx in RULES:
        if rx.search(text) or (name == "AI" and AI_UP.search(text)):
            return name
    if is_geo(text):
        return "Geopolitika"
    if base == "Kripto" and not CRYPTO_KW.search(text):
        return None  # kriptós csatorna, de a hír nem kriptóról szól
    return base if base in KEEP_BASE else None


def score(text, weight):
    s = weight + min(3, len(set(m.lower() for m in HIGH_KW.findall(text))))
    return s + (2 if TOP_KW.search(text) else 0)


def tickers(text, typ):
    low = text.lower()
    out = []
    for name, tk in COMPANIES.items():
        if tk and re.search(r"\b" + re.escape(name) + r"\b", low) and tk not in [t[0] for t in out]:
            out.append([tk, None, "a hírben említett cég"])
    for m in re.findall(r"\((?:NASDAQ|NYSE)[:\s]+([A-Z]{1,5})\)|\$([A-Z]{1,5})\b", text):
        tk = m[0] or m[1]
        if tk and tk not in [t[0] for t in out]:
            out.append([tk, None, "a hírben említett cég"])
    if len(out) < 3:
        for rx, tks, why in SECTORS:
            if rx.search(text):
                for tk in tks:
                    if tk not in [t[0] for t in out] and len(out) < 4:
                        out.append([tk, None, "érintett ágazat: " + why])
                break
    return out[:4]


EVENTS = [  # (kulcs, minta a címben)
    ("FOMC", re.compile(r"\b(fomc|federal open market committee)\b|\bfed\b.*\b(rate (?:decision|hike|cut)s?|raises?|hikes?|cuts?|holds?)\b", re.I)),
    ("CPI", re.compile(r"consumer price index|\bcpi\b", re.I)),
    ("PPI", re.compile(r"producer price index|\bppi\b", re.I)),
    ("NFP", re.compile(r"employment situation|nonfarm payrolls|jobs report", re.I)),
    ("GDP", re.compile(r"gross domestic product|\bgdp\b", re.I)),
    ("PCE", re.compile(r"personal consumption expenditures|personal income and outlays|\bpce\b", re.I)),
    ("RETAIL", re.compile(r"retail sales", re.I)),
]
FOMC_RELEASE = re.compile(r"fomc statement", re.I)  # hivatalos csatornán csak ez számít Fed-döntés kiadásnak
EVS = {"CPI": ["CPI_HEADLINE", "CPI_CORE"], "NFP": ["NFP"], "PPI": ["PPI_HEADLINE", "PPI_CORE"], "PCE": ["PCE_HEADLINE", "PCE_CORE"],
       "GDP": ["GDP"], "RETAIL": ["RETAIL"], "FOMC": ["FOMC"]}  # ezekhez van valós historikus statisztika


def event_key(title, official):
    for key, rx in EVENTS:
        if rx.search(title):
            if official and key == "FOMC" and not FOMC_RELEASE.search(title):
                continue
            return key
    return None


STOP = {"a", "an", "the", "as", "after", "is", "are", "of", "to", "in", "on", "for", "at", "by", "and", "with", "from", "its", "it"}


META_A = re.compile(r"""<meta[^>]+(?:property|name)=["'](?:og:description|twitter:description|description)["'][^>]*content=["']([^"']+)["']""", re.I)
META_B = re.compile(r"""<meta[^>]+content=["']([^"']+)["'][^>]*(?:property|name)=["'](?:og:description|twitter:description|description)["']""", re.I)
PUB_A = re.compile(r"""<meta[^>]+(?:property|name|itemprop)=["'](?:article:published_time|pubdate|publish-date|datePublished|og:published_time)["'][^>]*content=["']([^"']+)["']""", re.I)
PUB_B = re.compile(r"""<meta[^>]+content=["']([^"']+)["'][^>]*(?:property|name|itemprop)=["'](?:article:published_time|pubdate|publish-date|datePublished|og:published_time)["']""", re.I)
PUB_LD = re.compile(r'"datePublished"\s*:\s*"([^"]+)"')


def parse_dt(v):
    """ISO időbélyeg → UTC dátum. Időzóna nélküli értéket nem fogad el (nem tudni, melyik zóna)."""
    try:
        d = datetime.fromisoformat(v.strip().replace("Z", "+00:00"))
    except Exception:
        return None
    return d.astimezone(timezone.utc) if d.tzinfo else None


def page_info(url, timeout=8):
    """A cikk oldalából: rövid leírás (og:description) és a valós megjelenési idő (article:published_time / JSON-LD)."""
    import requests
    try:
        r = requests.get(url, timeout=timeout, headers={"User-Agent": "Mozilla/5.0 (compatible; FinanceNewsApp/1.0)"})
        if r.status_code != 200:
            return "", None
        head = r.text[:250000]
    except Exception:
        return "", None
    desc = ""
    for rx in (META_A, META_B):
        m = rx.search(head)
        if m:
            desc = clean(m.group(1))
            break
    pub = None
    for rx in (PUB_A, PUB_B, PUB_LD):
        m = rx.search(head)
        if m and parse_dt(m.group(1)):
            pub = parse_dt(m.group(1))
            break
    return desc, pub


def enrich_from_pages(items, now, limit=40, fetch=page_info):
    """Hírenként egyszer: pótolja a hiányzó leírást, és kijavítja az időpontot, ha a cikk saját megjelenési ideje eltér a csatornáétól
    (a csatornák gyakran a legutóbbi frissítés idejét adják meg)."""
    n = 0
    for it in sorted(items, key=lambda x: -x["score"]):
        if n >= limit:
            break
        if it.get("hid"):
            continue
        need_desc = it["sum"] == it["title"] and not it.get("sf")
        need_time = not it.get("pf")
        if not (need_desc or need_time):
            continue
        n += 1
        desc, pub = fetch(it["src"][0])
        it["sf"] = it["pf"] = 1
        if need_desc and len(desc) > 40 and desc.lower()[:40] != html.unescape(it["title"]).lower()[:40]:
            it["sum"] = esc(shorten(desc))
            if it["tr"]:
                it["snt"] = True  # a cím már magyar, csak a kivonatot kell lefordítani
        if need_time and pub and pub <= now + timedelta(minutes=10) and pub != iso(it["ts"]):
            it["ts"] = pub.isoformat()
            if not it.get("upd"):  # a megjelent adattal frissített hír a kiadás idejét mutatja
                loc = pub.astimezone(LOCAL)
                it["d"], it["time"] = loc.strftime("%Y-%m-%d"), loc.strftime("%H:%M")
            it["tf"] = 1
    return items


def tokens(t):
    return set(re.sub(r"[^a-z0-9 ]", "", t.lower()).split()) - STOP


def build_items(feeds, now, hours=72):
    import feedparser
    cutoff = now - timedelta(hours=hours)
    items = []
    for name, url, base, w in feeds:
        try:
            d = feedparser.parse(url, agent=UA)
        except Exception as e:
            print(f"Figyelem: {name} nem tölthető le ({e})"); continue
        if not d.entries:
            print(f"Figyelem: {name}: nincs elem (elérhetetlen vagy üres csatorna)"); continue
        for e in d.entries:
            title, link = clean(e.get("title")), e.get("link") or ""
            tm = e.get("published_parsed") or e.get("updated_parsed")
            if not title or not link or not tm:
                continue
            dt = datetime(*tm[:6], tzinfo=timezone.utc)
            if dt < cutoff:
                continue
            summ = clean(e.get("summary") or e.get("description"))
            if summ.lower().startswith(title.lower()[:40]):
                summ = ""
            text = title + " " + summ
            typ = classify(text, base)
            if not typ:
                continue
            loc = dt.astimezone(LOCAL)
            evk = event_key(title, w == 2)
            items.append({
                "id": hashlib.sha1(link.encode()).hexdigest()[:12], "ts": dt.isoformat(), "off": w == 2, "evk": evk,
                "d": loc.strftime("%Y-%m-%d"), "time": loc.strftime("%H:%M"), "t": typ,
                "score": score(text, w), "title": esc(title), "sum": esc(shorten(summ or title)),
                "src": [link, name, "angol"], "st": tickers(text, typ), "tr": False,
                "conf": "Automatikus besorolás (kulcsszavak)"})
            if evk in EVS and (evk != "FOMC" or w == 2):  # kamatdöntési statisztika csak a hivatalos közleményhez
                items[-1]["evs"] = EVS[evk]
    return items


def dedupe(items):
    keep = []
    for it in sorted(items, key=lambda x: -x["score"]):
        tk = tokens(it["title"])
        if any(k["d"] == it["d"] and tk and len(tk & tokens(k["title"])) / len(tk | tokens(k["title"])) >= 0.6 for k in keep):
            continue
        keep.append(it)
    return keep


def pick(items, per_type=6, per_day=30):
    out, cnt = [], {}
    for it in sorted(items, key=lambda x: (-x["score"], x["time"])):
        k, dk = (it["d"], it["t"]), it["d"]
        if cnt.get(k, 0) >= per_type or cnt.get(dk, 0) >= per_day:
            continue
        cnt[k] = cnt.get(k, 0) + 1; cnt[dk] = cnt.get(dk, 0) + 1
        out.append(it)
    return out


def rank(items):
    for it in items:
        it["rk"] = 3 if it["score"] >= 5 else 2 if it["score"] >= 3 else 1
    return items


TR_FIXES = [  # (minta, csere): a gépi fordítás jellemző hibáinak javítása. Szabadon bővíthető.
    (re.compile(r"\bG20-ak(?:nak|at|ban|ról|kal)?\b"), "G20"),
    (re.compile(r"\bG7-ek(?:nek|et|ben|ről|kel)?\b"), "G7"),
    (re.compile(r"\bNasdaq-ok\b"), "Nasdaq"),
    (re.compile(r"\bSzövetségi Tartalék(?:bank|rendszer)?\b"), "Fed"),
]


def fix_tr(text):
    for rx, rep_ in TR_FIXES:
        text = rx.sub(rep_, text)
    return text


def make_translator(g=None, m=None):
    """Google (ingyenes, nem hivatalos) először, hiba esetén MyMemory (ingyenes, napi korláttal)."""
    if g is None:
        from deep_translator import GoogleTranslator, MyMemoryTranslator
        g, m = GoogleTranslator(source="en", target="hu"), MyMemoryTranslator(source="en-US", target="hu-HU")

    def tr(t):
        try:
            out = g.translate(t)
            if out:
                return out
            raise RuntimeError("üres válasz")
        except Exception as e1:
            try:
                out = m.translate(t[:480]) if m else None
                if out:
                    return out
                raise RuntimeError("üres válasz")
            except Exception as e2:
                raise RuntimeError(f"Google: {e1}; MyMemory: {e2}")
    return tr


def translate_items(items, tr, limit=60):
    """A le nem fordított híreket (és a később pótolt kivonatokat) fordítja; minden futásnál újrapróbálja a kimaradtakat."""
    fails, done = 0, 0
    todo = [i for i in items if not i.get("hid") and (not i["tr"] or i.get("snt"))]
    for it in sorted(todo, key=lambda x: -x["score"])[:limit]:
        try:
            if it["tr"]:
                it["sum"] = esc(fix_tr(tr(html.unescape(it["sum"]))))
            else:
                ot = it["title"]
                it["title"], it["sum"] = esc(fix_tr(tr(html.unescape(it["title"])))), esc(fix_tr(tr(html.unescape(it["sum"]))))
                it["ot"], it["tr"] = ot, True
            it.pop("snt", None)
            fails, done = 0, done + 1
            time.sleep(0.2)
        except Exception as e:
            fails += 1
            if fails >= 3:
                print("Figyelem: a fordítás leállt (3 egymást követő hiba), a többi hír angol marad:", e)
                break
    print(f"Fordítás: {done} hír lefordítva, {len([i for i in todo if not i['tr']]) } még angol.")
    return items


def merge(old, new):
    byid = {i["id"]: i for i in old}
    for i in new:
        if i["id"] not in byid:
            byid[i["id"]] = i
    # a már meglévő elemek (fordítás, frissítés, reakció) változatlanok maradnak
    return sorted(byid.values(), key=lambda x: (x["d"], x["time"]))


SRC_BASE = {name: base for name, url, base, w in FEEDS}
RV = 3  # a szűrőszabályok verziója: növelésével a mentett hírek újra ellenőrződnek


def recheck(items):
    """A mentett híreket az aktuális szabályokkal újraellenőrzi. A nem releváns hírt elrejti (hid + hw: az ok), a szabályok
    enyhítésekor a szűrő által elrejtett hír visszakerül. A fordítási hibákat is javítja."""
    for it in items:
        if it.get("hw") == "cal":
            continue  # a naptári esemény mellé fűzött előzetes: így marad
        if it.get("hid") and not it.get("hw"):
            if it.get("rv") == 2 and it["t"] == "Geopolitika" and not it.get("mi") and SRC_BASE.get(it["src"][1], "x") is None:
                it["hw"] = "geo"  # a korábbi (szigorúbb) szűrő rejtette el
            else:
                continue  # összefűzés vagy elavult előzetes: így marad
        if not it.get("hid"):
            for k in ("title", "sum"):
                it[k] = esc(fix_tr(html.unescape(it[k]))) if it.get("tr") else it[k]
        if it.get("rv") == RV or it.get("upd"):
            continue
        it["rv"] = RV
        orig = html.unescape(it.get("ot") or it["title"])
        full = orig + " " + html.unescape(it["sum"])
        base = SRC_BASE.get(it["src"][1], "x")
        why = None
        if BLOCK and BLOCK.search(full):
            why = "block"
        elif it["t"] == "Geopolitika" and base is None and not is_geo(orig):
            why = "geo"
        elif base == "Kripto" and not CRYPTO_KW.search(full):
            why = "crypto"
        if why:
            it["hid"], it["hw"] = True, why
        elif it.get("hw") in ("geo", "crypto", "block"):
            it.pop("hid", None)
            it.pop("hw", None)
    return items


def iso(t):
    return datetime.fromisoformat(t)


def link_releases(items, max_gap_days=7):
    """Ha egy esemény hivatalos adata megjelent, a korábbi (előzetes) hírt frissíti vele, a hivatalos tételt elrejti."""
    by = {i["id"]: i for i in items}
    for p in items:  # a későbbi fordítás/frissítés átvezetése a már összefűzött hírekbe
        u = p.get("upd")
        if u and u.get("rid") in by:
            r = by[u["rid"]]
            u.update({"title": r["title"], "sum": r["sum"]})
            if p["title"].startswith("Megjelent: "):
                p["title"] = "Megjelent: " + r["title"]
    rels = {}
    for it in items:
        if it.get("off") and it.get("evk"):
            rels.setdefault(it["evk"], []).append(it)
    for key, rl in rels.items():
        for r in sorted(rl, key=lambda x: x["ts"]):
            pre = [p for p in items if p.get("evk") == key and not p.get("off") and not p.get("hid") and not p.get("upd")
                   and p["ts"] < r["ts"] and iso(r["ts"]) - iso(p["ts"]) <= timedelta(days=max_gap_days)]
            if not pre:
                continue
            if r.get("mi"):  # ehhez a kiadáshoz már van frissített hír, az újabb előzetesek elavultak
                for p in pre:
                    p["hid"] = True
                continue
            main_p = max(pre, key=lambda x: x["score"])
            for p in pre:
                if p is not main_p:
                    p["hid"] = True
            main_p["upd"] = {"rid": r["id"], "d": r["d"], "time": r["time"], "ts": r["ts"], "title": r["title"], "sum": r["sum"], "src": r["src"]}
            main_p.update({"d": r["d"], "time": r["time"], "rk": max(main_p["rk"], r["rk"]), "score": max(main_p["score"], r["score"])})
            if not main_p["title"].startswith("Megjelent: "):
                main_p["title"] = "Megjelent: " + r["title"]
            r["hid"], r["mi"] = True, main_p["id"]
    return items


def inject_calendar(items, cal, now):
    """A gazdasági naptár közelgő eseményeit előzetes hírként beteszi (Várható: ...), a meglévőket frissíti."""
    byid = {i["id"]: i for i in items}
    for e in (cal or {}).get("events", []):
        ts = iso(e["utc"])
        if not (now - timedelta(hours=36) <= ts <= now + timedelta(days=14)):
            continue
        iid = hashlib.sha1(f"cal|{e['key']}|{e['d']}".encode()).hexdigest()[:12]
        title = ("Várható: " + e["name"]) if ts > now else (e["name"] + " (megjelent)")
        it = byid.get(iid)
        if it is None:
            it = {"id": iid, "ts": (ts - timedelta(hours=1)).isoformat(), "off": False, "evk": e["key"], "d": e["d"], "time": e["time"],
                  "t": "Makro", "rk": e["imp"], "score": 10, "title": title, "sum": e["sum"], "src": [e["url"], "Hivatalos naptár", "angol"],
                  "st": [], "tr": True, "pf": 1, "sf": 1, "cal": True, "conf": "Gazdasági naptár", "rv": RV}
            if e["key"] in EVS:
                it["evs"] = EVS[e["key"]]
            items.append(it)
            byid[iid] = it
        elif not it.get("upd"):
            it.update({"title": title, "d": e["d"], "time": e["time"], "rk": e["imp"], "sum": e["sum"]})
    if cal and "events" in cal:  # a naptárban már nem szereplő (korábban téves) naptári hírek eltávolítása
        valid = {hashlib.sha1(f"cal|{e['key']}|{e['d']}".encode()).hexdigest()[:12] for e in cal["events"]}
        items[:] = [i for i in items if not (i.get("cal") and not i.get("upd") and i["id"] not in valid)]
    return items


def attach_previews(items):
    """A naptári eseményhez a sajtó előzetes cikkét (várakozások) hozzáfűzi, a külön megjelenő előzetest elrejti."""
    for c in items:
        if not c.get("cal") or c.get("upd") or c.get("hid"):
            continue
        t0 = iso(c["ts"]) + timedelta(hours=1)
        cands = [p for p in items if p is not c and not p.get("hid") and not p.get("off") and not p.get("cal") and p.get("tr")
                 and p.get("evk") == c["evk"] and t0 - timedelta(days=5) <= iso(p["ts"]) <= t0 + timedelta(hours=1)]
        if not cands:
            continue
        best = max(cands, key=lambda x: x["score"])
        if best["score"] > (c.get("pv") or {}).get("score", -1):
            c["pv"] = {"title": best["title"], "sum": best["sum"], "src": best["src"], "score": best["score"]}
        for p in cands:
            p["hid"], p["hw"] = True, "cal"
    return items


ASSET_TK = {"SP500": "ES=F", "Nasdaq": "NQ=F", "Arany": "GC=F", "DXY": "DX-Y.NYB", "WTI": "CL=F", "BTC": "BTC-USD"}


def download_intraday(tickers):
    """5 perces árak az utolsó 20 napra (a yfinance legfeljebb 60 napot ad ilyen felbontásban), előpiaci árakkal."""
    import pandas as pd
    import yfinance as yf
    tk = sorted(tickers)
    df = yf.download(tk, period="20d", interval="5m", progress=False, auto_adjust=True, prepost=True)["Close"]
    if isinstance(df, pd.Series):
        df = df.to_frame(tk[0])
    df.index = pd.to_datetime(df.index, utc=True)
    return df


def price_at(s, t, max_gap_h=72):
    s = s.dropna()
    s = s[s.index <= t]
    if s.empty or t - s.index[-1].to_pydatetime() > timedelta(hours=max_gap_h):
        return None, None
    return float(s.iloc[-1]), s.index[-1]


def candles(s, t0, now, pre_h=2, target=16):
    """A hír körüli 5 perces árakból gyertyák: [nyitó, max, min, záró]; a hír előtti 2 órától legfeljebb a hír utáni 24 óráig."""
    import math
    start, end = t0 - timedelta(hours=pre_h), min(now, t0 + timedelta(hours=24))
    w = s.dropna()
    w = w[(w.index >= start) & (w.index <= end)]
    if len(w) < 3:
        return None
    bar = max(5, int(math.ceil((end - start).total_seconds() / 60 / target / 5) * 5))
    rs = w.resample(f"{bar}min").agg(["first", "max", "min", "last"]).dropna()
    if len(rs) < 2:
        return None
    k = [[round(float(r["first"]), 2), round(float(r["max"]), 2), round(float(r["min"]), 2), round(float(r["last"]), 2)]
         for _, r in rs.iterrows()]
    i = int(sum(1 for t in rs.index if t.to_pydatetime() < t0))
    return {"i": i, "k": k, "bar": bar}


def compute_rx(df, it, now):
    t0 = iso(it["upd"]["ts"] if it.get("upd") else it["ts"])
    el = now - t0
    out = {"a": {}, "s": {}, "c": {}}
    cols = dict(ASSET_TK)
    cols.update({s[0]: s[0] for s in it.get("st", [])[:3]})
    for name, tk in cols.items():
        if tk not in df:
            continue
        s = df[tk]
        p0, i0 = price_at(s, t0)
        if p0 is None:
            continue
        res = {}
        for key, when, need in (("h1", t0 + timedelta(hours=1), timedelta(hours=1)), ("now", now, timedelta(0)),
                                ("d1", t0 + timedelta(hours=24), timedelta(hours=24))):
            p, i = price_at(s, when) if el >= need else (None, None)
            res[key] = None if p is None or i == i0 else round(100 * (p / p0 - 1), 2)
        if any(v is not None for v in res.values()):
            out["a" if name in ASSET_TK else "s"][name] = res
            c = candles(s, t0, now) if it["rk"] >= 2 or it.get("upd") else None
            if c:
                c["p0"] = round(p0, 2)
                out["c"][name] = c
    if not out["a"] and not out["s"]:
        return None
    out.update({"asof": now.astimezone(LOCAL).strftime("%m-%d %H:%M"), "final": el >= timedelta(hours=26)})
    return out


def add_rx(items, now, download=download_intraday, limit=80):
    need = []
    for it in items:
        if it["rk"] < 2:  # az Alacsony híreknél nem mutatunk mért mozgást, ezért nem is számoljuk
            it.pop("rx", None)
            continue
        if it.get("hid") or (it.get("rx") or {}).get("final") or (it.get("cal") and not it.get("upd")):
            continue
        t0 = iso(it["upd"]["ts"] if it.get("upd") else it["ts"])
        if timedelta(0) <= now - t0 < timedelta(days=14):
            need.append(it)
    need = sorted(need, key=lambda x: (-x["rk"], -x["score"]))[:limit]
    if not need:
        return items
    tk = set(ASSET_TK.values()) | {s[0] for it in need for s in it.get("st", [])[:3]}
    try:
        df = download(tk)
    except Exception as e:
        print("Figyelem: az árak nem tölthetők le, a piaci reakció most kimarad:", e)
        return items
    for it in need:
        rx = compute_rx(df, it, now)
        if rx:
            it["rx"] = rx
    return items


def archive_older(items, base_dir):
    """A friss ablakból kikerült híreket havi fájlokba menti (azonosító szerint, felülírva)."""
    by_month = {}
    for it in items:
        by_month.setdefault(it["d"][:7], []).append(it)
    for ym, lst in by_month.items():
        p = base_dir / f"{ym}.json"
        cur = {i["id"]: i for i in (json.loads(p.read_text(encoding="utf-8")).get("items", []) if p.exists() else [])}
        cur.update({i["id"]: i for i in lst})
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"items": sorted(cur.values(), key=lambda x: (x["d"], x["time"]))},
                                ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def update_days(items, path, cut="0000-00-00"):
    """Napi összesítő: dátum → a legfontosabb hír fontossága (a naptár jelöléséhez). A friss ablakot (cut dátumtól) minden futásnál
    újraszámolja, így az elrejtett vagy törölt hírek jelölései eltűnnek."""
    days = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    days = {d: r for d, r in days.items() if d < cut}
    for it in items:
        if not it.get("hid"):
            days[it["d"]] = max(days.get(it["d"], 0), it["rk"])
    path.write_text(json.dumps(dict(sorted(days.items())), separators=(",", ":")), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/news.json")
    ap.add_argument("--hours", type=int, default=72)
    ap.add_argument("--no-translate", action="store_true")
    ap.add_argument("--no-reaction", action="store_true", help="a tényleges piaci reakció mérésének kihagyása")
    ap.add_argument("--recent-days", type=int, default=14, help="ennyi napnyi hír marad a news.json fájlban")
    a = ap.parse_args()
    now = datetime.now(timezone.utc)
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    old = json.loads(out.read_text(encoding="utf-8")).get("items", []) if out.exists() else []
    new = rank(pick(dedupe(build_items(FEEDS, now, a.hours))))
    known = {i["id"] for i in old}
    fresh = [i for i in new if i["id"] not in known]
    items = merge(old, new)
    calp = out.parent / "calendar.json"
    inject_calendar(items, json.loads(calp.read_text(encoding="utf-8")) if calp.exists() else None, now)
    enrich_from_pages(items, now)
    if not a.no_translate:
        try:
            translate_items(items, make_translator())
        except Exception as e:
            print("Figyelem: a fordító nem érhető el, a hírek angolul maradnak:", e)
    attach_previews(items)
    recheck(items)
    items = link_releases(items)
    if not a.no_reaction:
        add_rx(items, now)
    cut = (now.astimezone(LOCAL) - timedelta(days=a.recent_days)).strftime("%Y-%m-%d")
    recent, older = [i for i in items if i["d"] >= cut], [i for i in items if i["d"] < cut]
    if older:
        archive_older(older, out.parent / "archive")
    update_days(items, out.parent / "days.json", cut)
    out.write_text(json.dumps({"generated": now.astimezone(LOCAL).strftime("%Y-%m-%d %H:%M"), "items": recent},
                              ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    vis = [i for i in recent if not i.get("hid")]
    print(f"{len(new)} friss hír ({len(fresh)} új), {len(vis)} látható a friss ablakban, {len(older)} került archívumba → {out}")


if __name__ == "__main__":
    main()
