#!/usr/bin/env python3
"""
Piaci hírek app – elemzői várakozások v0.1 (ingyenes)

Mit csinál:
  1. Az analysts_watchlist.json elemzőire/bankjaira lekérdezi a Google Hírek RSS-t (ingyenes), az utolsó 14 napra.
  2. A hírcímekből és kivonatokból kinyeri a konkrét számszerű várakozásokat (célárak: S&P 500, Nasdaq, arany, olaj, Bitcoin, DXY)
     és az álláspontokat (emelt/csökkentett súly, bullish/bearish: amerikai részvények, arany, Bitcoin, állampapírok, dollár).
  3. Elemző + eszköz + időtáv szerint vezeti az aktuális várakozást (data/analysts.json). Ha valaki másik értéket mond,
     az előzőt eltárolja (prev), és megjelöli a változás dátumát.

Korlátok: a kinyerés szabályalapú, a hírcímekre és kivonatokra támaszkodik, ezért téves lehet. Mindig a forráslinken ellenőrizd.
Használat:  python analysts.py --out data/analysts.json
"""
import argparse, hashlib, html, json, re, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

LOCAL = ZoneInfo("Europe/Budapest")
UA = "FinanceNewsApp/1.0 (personal project)"
ASSETS = {  # eszköz: (minta, minimum, maximum)
    "SP500": (re.compile(r"S&P(?:\s*500)?(?!\s*Global)", re.I), 3000, 15000),
    "Nasdaq": (re.compile(r"Nasdaq(?:[- ]?100| Composite)?", re.I), 8000, 60000),
    "Arany": (re.compile(r"\bgold\b", re.I), 1000, 15000),
    "Brent": (re.compile(r"\bBrent\b", re.I), 20, 250),
    "WTI": (re.compile(r"\bWTI\b|West Texas", re.I), 20, 250),
    "BTC": (re.compile(r"\bbitcoin\b|\bBTC\b", re.I), 5000, 2000000),
    "DXY": (re.compile(r"dollar index|\bDXY\b", re.I), 70, 130),
}
VIEWKW = re.compile(r"\b(targets?|forecasts?|sees?|expects?|predicts?|projects?|raises?|lifts?|cuts?|lowers?|boosts?|"
                    r"outlook|year-end|reach\w*|hit|calls? for|says?)\b", re.I)
NUM = re.compile(r"(\$)?\s?(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s?(k\b|K\b|thousand|million|mn\b|m\b)?")
FROM_TO = re.compile(r"from\s+\$?\s?([\d,\.]+\s?(?:k\b|K\b|million|mn\b|m\b)?)\s+to\s+\$?\s?([\d,\.]+\s?(?:k\b|K\b|million|mn\b|m\b)?)", re.I)
FROM_TO2 = re.compile(r"to\s+\$?\s?([\d,\.]+\s?(?:k\b|K\b|million|mn\b|m\b)?)\s+from\s+\$?\s?([\d,\.]+\s?(?:k\b|K\b|million|mn\b|m\b)?)", re.I)
CRUDE = re.compile(r"\bcrude\b", re.I)
HORIZON = [re.compile(r"(?:year[- ]end|end of|end-|by|in|for)\s+(?:the\s+)?(20\d\d)", re.I),
           re.compile(r"(20\d\d)\s+(?:year[- ]end\s+)?(?:target|forecast|outlook|high)", re.I),
           re.compile(r"year[- ]end\s+(20\d\d)", re.I)]


DEFAULT_WATCHLIST = [  # beépített lista: a fájlra (analysts_watchlist.json) nincs szükség, az csak kiegészítésre vagy kikapcsolásra való
    {"id": "goldman", "name": "Goldman Sachs", "org": "Goldman Sachs", "aliases": ["Goldman Sachs", "Goldman"]},
    {"id": "morgan-stanley", "name": "Morgan Stanley (Mike Wilson)", "org": "Morgan Stanley", "aliases": ["Morgan Stanley", "Mike Wilson"]},
    {"id": "jpmorgan", "name": "JPMorgan", "org": "JPMorgan", "aliases": ["JPMorgan", "J.P. Morgan"]},
    {"id": "bofa", "name": "Bank of America", "org": "Bank of America", "aliases": ["Bank of America", "BofA"]},
    {"id": "citi", "name": "Citi", "org": "Citigroup", "aliases": ["Citigroup", "Citi"]},
    {"id": "deutsche", "name": "Deutsche Bank", "org": "Deutsche Bank", "aliases": ["Deutsche Bank"]},
    {"id": "ubs", "name": "UBS", "org": "UBS", "aliases": ["UBS"]},
    {"id": "wells", "name": "Wells Fargo", "org": "Wells Fargo", "aliases": ["Wells Fargo"]},
    {"id": "barclays", "name": "Barclays", "org": "Barclays", "aliases": ["Barclays"]},
    {"id": "hsbc", "name": "HSBC", "org": "HSBC", "aliases": ["HSBC"]},
    {"id": "evercore", "name": "Evercore ISI", "org": "Evercore ISI", "aliases": ["Evercore ISI", "Evercore"]},
    {"id": "bernstein", "name": "Bernstein", "org": "Bernstein", "aliases": ["Bernstein"]},
    {"id": "stanchart", "name": "Standard Chartered", "org": "Standard Chartered", "aliases": ["Standard Chartered"]},
    {"id": "fundstrat", "name": "Tom Lee (Fundstrat)", "org": "Fundstrat", "aliases": ["Tom Lee", "Fundstrat"]},
    {"id": "yardeni", "name": "Ed Yardeni", "org": "Yardeni Research", "aliases": ["Yardeni"]},
    {"id": "ark", "name": "Cathie Wood (ARK Invest)", "org": "ARK Invest", "aliases": ["Cathie Wood", "ARK Invest"]},
    {"id": "wedbush", "name": "Dan Ives (Wedbush)", "org": "Wedbush", "aliases": ["Dan Ives", "Wedbush"]},
    {"id": "gundlach", "name": "Jeffrey Gundlach (DoubleLine)", "org": "DoubleLine", "aliases": ["Gundlach", "DoubleLine"]},
    {"id": "blackrock", "name": "BlackRock", "org": "BlackRock", "aliases": ["BlackRock", "Rick Rieder"]},
    {"id": "vanguard", "name": "Vanguard", "org": "Vanguard", "aliases": ["Vanguard"]},
    {"id": "statestreet", "name": "State Street", "org": "State Street", "aliases": ["State Street"]},
    {"id": "fidelity", "name": "Fidelity", "org": "Fidelity", "aliases": ["Fidelity"]},
    {"id": "invesco", "name": "Invesco", "org": "Invesco", "aliases": ["Invesco"]},
    {"id": "troweprice", "name": "T. Rowe Price", "org": "T. Rowe Price", "aliases": ["T. Rowe Price"]},
    {"id": "pimco", "name": "PIMCO", "org": "PIMCO", "aliases": ["PIMCO"]},
    {"id": "schwab", "name": "Charles Schwab", "org": "Charles Schwab", "aliases": ["Charles Schwab", "Schwab"]},
    {"id": "franklin", "name": "Franklin Templeton", "org": "Franklin Templeton", "aliases": ["Franklin Templeton"]},
    {"id": "amundi", "name": "Amundi", "org": "Amundi", "aliases": ["Amundi"]},
    {"id": "capital", "name": "Capital Group", "org": "Capital Group", "aliases": ["Capital Group"]},
    {"id": "wellington", "name": "Wellington", "org": "Wellington Management", "aliases": ["Wellington Management", "Wellington"]},
    {"id": "bridgewater", "name": "Bridgewater (Ray Dalio)", "org": "Bridgewater", "aliases": ["Bridgewater", "Ray Dalio"]},
    {"id": "apollo", "name": "Apollo (Torsten Slok)", "org": "Apollo", "aliases": ["Torsten Slok", "Apollo Global"]},
]


def load_watchlist(path):
    """A beépített lista + a fájlban megadott kiegészítések (azonos id-jű elemzőt felülír), a fájl "disable" listájával kikapcsolhatók."""
    custom = {}
    p = Path(path)
    if p.exists():
        try:
            custom = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            print("Figyelem: az analysts_watchlist.json hibás, csak a beépített listát használom:", e)
    merged = {a["id"]: dict(a) for a in DEFAULT_WATCHLIST}
    for a in custom.get("analysts", []):
        merged[a["id"]] = a
    for i in custom.get("disable", []):
        merged.pop(i, None)
    return {"analysts": list(merged.values())}


def esc(t):
    return html.escape(t, quote=False)


def clean(t):
    t = re.sub(r"<[^>]+>", " ", t or "")
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def scale(num, unit):
    v = float(num.replace(",", ""))
    u = (unit or "").strip().lower()
    return v * (1000 if u in ("k", "thousand") else 1e6 if u in ("million", "mn", "m") else 1)


def parse_amount(s):
    m = NUM.search(s)
    return scale(m.group(2), m.group(3)) if m else None


LEVEL = re.compile(r"\b(?:(?:clos(?:e|es|ed|ing)|ended|ends|finish(?:es|ed)?|settle[sd]?|trad(?:es|ed|ing)|stands?|stood|hovers?|currently|now)"
                   r"(?:\s+[\w’'-]+){0,4}?\s+(?:at|near|around|above|below)|(?:rose|fell|climbed|dropped|jumped|slid|gained)(?:\s+[\w’'-]+){0,3}?\s+to|"
                   r"(?:from\s+(?:the\s+)?current(?:\s+level(?:\s+of)?)?|current level of))\s*\$?\s*$", re.I)
FORWARD = re.compile(r"\b(?:to|will|would|could|may|might|should|sees?|expects?|forecasts?|predicts?|projects?)\b[^.:;]{0,30}$", re.I)


def is_level(sent, pos):
    """Igaz, ha a szám egy elért árfolyam (pl. „closed at 7,431"), nem várakozás. A „could close at …" alak várakozás marad."""
    before = sent[:pos]
    m = LEVEL.search(before[-70:])
    if not m:
        return False
    start = len(before) - len(before[-70:]) + m.start()
    return not FORWARD.search(before[:start])


def numbers(sent, lo, hi):
    """A mondat számai az adott eszköz hihető tartományában (évszámokat nem fogad el)."""
    out = []
    for m in NUM.finditer(sent):
        raw = m.group(2)
        v = scale(raw, m.group(3))
        if 1990 <= v <= 2100 and not m.group(1) and "," not in raw and not m.group(3):
            continue  # évszám
        if is_level(sent, m.start(2)):
            continue  # elért árfolyam, nem célár
        if lo <= v <= hi:
            out.append((m.start(), v))
    return out


def horizon(sent):
    for rx in HORIZON:
        m = rx.search(sent)
        if m:
            return m.group(1)
    return ""


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z$])", text) if s.strip()]


def extract(text, aliases):
    """A szövegből a megadott elemzőhöz kötött várakozások: [{asset, horizon, value, prev}]."""
    out = []
    for sent in sentences(text):
        if not any(re.search(r"\b" + re.escape(a) + r"\b", sent, re.I) for a in aliases):
            continue
        for asset, (rx, lo, hi) in (ASSETS.items() if VIEWKW.search(sent) else ()):
            if not (rx.search(sent) or (asset == "WTI" and CRUDE.search(sent) and not ASSETS["Brent"][0].search(sent))):
                continue
            prev, val = None, None
            ft, ft2 = FROM_TO.search(sent), FROM_TO2.search(sent)
            if ft or ft2:
                p, v = (parse_amount(ft.group(1)), parse_amount(ft.group(2))) if ft else (parse_amount(ft2.group(2)), parse_amount(ft2.group(1)))
                if v is not None and lo <= v <= hi:
                    prev, val = (p if p is not None and lo <= p <= hi else None), v
            if val is None:
                cands = numbers(sent, lo, hi)
                if not cands:
                    continue
                pick = next((v for pos, v in cands if re.search(r"(?:to|at|of|near|above|below|reach\w*|hit)\s*\$?\s*$", sent[max(0, pos - 14):pos], re.I)), cands[0][1])
                val = pick
            out.append({"kind": "target", "asset": asset, "horizon": horizon(sent), "value": round(val, 2), "prev": prev})
        if any(re.search(r"\b" + re.escape(a) + r"\b", sent, re.I) for a in aliases):
            st = stance_of(sent)
            if st is not None:
                for asset, rx in STANCE_ASSETS.items():
                    if rx.search(sent):
                        out.append({"kind": "stance", "asset": asset, "horizon": "", "value": st[0], "lab": st[1], "prev": None})
    return out


STANCE_ASSETS = {
    "SP500": re.compile(r"(?:U\.?S\.?|American)\s+(?:stocks|equities|shares)|S&P(?:\s*500)?(?!\s*Global)|\bWall Street\b", re.I),
    "Arany": re.compile(r"\bgold\b", re.I),
    "BTC": re.compile(r"\bbitcoin\b|\bcrypto(?:currenc\w+)?\b", re.I),
    "Kötvény": re.compile(r"\bTreasur(?:y|ies)\b|U\.?S\.?\s+bonds", re.I),
    "DXY": re.compile(r"\bdollar\b", re.I),
}
TO_STANCE = re.compile(r"\bto\s+(overweight|underweight|neutral|equal[- ]weight|market[- ]weight)\b", re.I)
BULL = re.compile(r"\b(bullish|overweight|upgrades?)\b", re.I)
BEAR = re.compile(r"\b(bearish|underweight|downgrades?)\b", re.I)
NEUT = re.compile(r"\b(neutral|equal[- ]weight|market[- ]weight)\b", re.I)
SCORE = {"overweight": 1, "bullish": 1, "upgrade": 1, "upgrades": 1, "underweight": -1, "bearish": -1, "downgrade": -1, "downgrades": -1}


def stance_of(sent):
    """(pontszám: 1 / 0 / -1, címke) vagy None, ha a mondatból nem állapítható meg egyértelműen."""
    m = TO_STANCE.search(sent)
    if m:
        w = m.group(1).lower().replace(" ", "-")
        return (1 if w == "overweight" else -1 if w == "underweight" else 0), w
    b, r = BULL.search(sent), BEAR.search(sent)
    if b and not r:
        return 1, b.group(1).lower().rstrip("s") if b.group(1).lower().endswith("grades") else b.group(1).lower()
    if r and not b:
        return -1, r.group(1).lower().rstrip("s") if r.group(1).lower().endswith("grades") else r.group(1).lower()
    n = NEUT.search(sent)
    if n and not b and not r:
        return 0, n.group(1).lower().replace(" ", "-")
    return None


OUTLOOK = re.compile(r"\b(outlook|forecasts?|predicts?|expects?|sees|says|warns|bullish|bearish|overweight|underweight|targets?|raises|cuts|lifts|upgrades?|downgrades?|year[- ]ahead|top picks?|recommends?|favou?rs?)\b", re.I)
MARKETW = re.compile(r"\b(stocks?|equit\w+|markets?|S&P|Nasdaq|Treasur\w+|bonds?|yields?|gold|bitcoin|crypto\w*|oil|dollar|economy|inflation|rates?|Fed|recession|AI|investors?|portfolio\w*|etfs?)\b", re.I)


def google_url(aliases):
    q = "(" + " OR ".join(f'"{a}"' for a in aliases) + ') (S&P 500 OR Nasdaq OR gold OR bitcoin OR oil OR "price target" OR forecast OR overweight OR underweight OR bullish OR bearish) when:14d'
    return "https://news.google.com/rss/search?q=" + quote(q) + "&hl=en-US&gl=US&ceid=US:en"


def fetch_statements(analyst, url_fn=google_url, now=None):
    import feedparser
    now = now or datetime.now(timezone.utc)
    try:
        d = feedparser.parse(url_fn(analyst["aliases"]), agent=UA)
    except Exception as e:
        print(f"Figyelem: {analyst['name']}: nem tölthető le ({e})")
        return []
    res, seen = [], set()
    for e in d.entries:
        tm = e.get("published_parsed") or e.get("updated_parsed")
        title, link = clean(e.get("title")), e.get("link") or ""
        if not tm or not title or title.lower() in seen:
            continue
        seen.add(title.lower())
        dt = datetime(*tm[:6], tzinfo=timezone.utc)
        if dt > now + timedelta(minutes=10):
            continue
        pub = ""
        m = re.search(r"\s[-–]\s([^-–]{2,40})$", title)
        if m:
            pub, title = m.group(1).strip(), title[:m.start()].strip()
        text = title + ". " + clean(e.get("summary") or e.get("description"))
        found = extract(text, analyst["aliases"])
        for s in found:
            s.update({"dt": dt, "d": dt.astimezone(LOCAL).strftime("%Y-%m-%d"), "title": esc(title), "url": link, "src": esc(pub)})
            res.append(s)
        if not found and any(re.search(r"\b" + re.escape(x) + r"\b", title, re.I) for x in analyst["aliases"]) and OUTLOOK.search(title) and MARKETW.search(title):
            res.append({"kind": "note", "asset": "", "horizon": hashlib.sha1(link.encode()).hexdigest()[:8], "value": 0, "prev": None,
                        "dt": dt, "d": dt.astimezone(LOCAL).strftime("%Y-%m-%d"), "title": esc(title), "url": link, "src": esc(pub)})
    return res


def apply_statements(views, stmts, min_change=0.003):
    """A kinyert állításokat időrendben alkalmazza. Ha az érték (vagy az álláspont) változott, az előzőt eltárolja és jelöli a változás napját."""
    for v in views:
        v.setdefault("kind", "target")
    idx = {f"{v['kind']}|{v['asset']}|{v['horizon']}": v for v in views}
    for s in sorted(stmts, key=lambda x: x["dt"]):
        kind = s.get("kind", "target")
        k = f"{kind}|{s['asset']}|{s['horizon']}"
        v = idx.get(k)
        if kind == "note":  # szám nélküli nyilatkozat: cikkenként egy, változáskövetés nélkül
            if v is None:
                v = {"kind": "note", "asset": "", "horizon": s["horizon"], "value": 0, "prev": None, "changed": None, "history": [],
                     "hu": None, "d": s["d"], "title": s["title"], "url": s["url"], "src": s["src"]}
                views.append(v); idx[k] = v
            continue
        base = {"d": s["d"], "title": s["title"], "url": s["url"], "src": s["src"]}
        if v is None:
            v = {"kind": kind, "asset": s["asset"], "horizon": s["horizon"], "value": s["value"], "prev": s["prev"],
                 "changed": s["d"] if s["prev"] is not None else None, "history": [{"d": s["d"], "v": s["value"]}], "hu": None, **base}
            if kind == "stance":
                v["lab"], v["plab"] = s["lab"], None
            views.append(v); idx[k] = v
            continue
        if s["d"] < v["d"]:
            continue  # régebbi állítás, mint a tárolt
        changed = (s["value"] != v["value"]) if kind == "stance" else abs(s["value"] - v["value"]) / v["value"] > min_change
        if changed:
            v["prev"], v["value"], v["changed"] = v["value"], s["value"], s["d"]
            if kind == "stance":
                v["plab"], v["lab"] = v.get("lab"), s["lab"]
            v["history"] = (v["history"] + [{"d": s["d"], "v": s["value"]}])[-20:]
        if v.get("title") != base["title"]:
            v["hu"] = None  # új cím: újra kell fordítani
        v.update(base)
    return views


def fix_levels(views):
    """A korábban tévesen célárnak mentett záróárak helyreállítása a tárolt eredeti cím alapján."""
    out = []
    for v in views:
        if v.get("kind", "target") != "target" or v["asset"] not in ASSETS:
            out.append(v)
            continue
        title = html.unescape(v.get("title", ""))
        _, lo, hi = ASSETS[v["asset"]]
        hits = [m for m in NUM.finditer(title) if abs(scale(m.group(2), m.group(3)) - v["value"]) < 0.01]
        if not hits or not all(is_level(title, m.start(2)) for m in hits):
            out.append(v)
            continue
        right = numbers(title, lo, hi)
        good = right[0][1] if right else v.get("prev")
        if good is None:
            continue  # nincs mire javítani: a sor törlődik
        bad = v["value"]
        v.update({"value": good, "prev": None, "changed": None,
                  "history": [h for h in v.get("history", []) if h["v"] != bad] or [{"d": v["d"], "v": good}]})
        out.append(v)
    return out


def tidy(views):
    """Ismétlődések egyesítése: az időtáv nélküli célár elhagyható, ha ugyanaz az elemző ugyanarra az eszközre ugyanazt az értéket
    (±0,5%) időtávval is megadta. A frissebb forrást átveszi."""
    tg = [v for v in views if v.get("kind", "target") == "target"]
    drop = set()
    for v in tg:
        if v["horizon"] == "":
            for o in tg:
                if o is not v and o["asset"] == v["asset"] and o["horizon"] and abs(o["value"] - v["value"]) / v["value"] <= 0.005:
                    if v["d"] > o["d"]:
                        o.update({"d": v["d"], "title": v["title"], "url": v["url"], "src": v["src"], "hu": v.get("hu")})
                    drop.add(id(v))
                    break
    return [v for v in views if id(v) not in drop]


def translate_titles(analysts, tr, limit=60):
    """A címek magyarra fordítása (ingyenes gépi fordítás); a hibák nem állítják meg a futást."""
    cache, fails, n = {}, 0, 0
    for a in analysts:
        for v in a["views"]:
            if v.get("hu") or not v.get("title"):
                continue
            t = html.unescape(v["title"])
            if t not in cache:
                if n >= limit or fails >= 3:
                    continue
                try:
                    cache[t] = esc(tr(t)); n += 1; fails = 0
                    time.sleep(0.2)
                except Exception as e:
                    fails += 1
                    print("Figyelem: a fordítás nem sikerült:", str(e)[:200])
                    continue
            v["hu"] = cache[t]


def dedupe_across(out, watch):
    """Ha ugyanaz a cikk ugyanazt az állítást több elemzőnek is betenné, csak annak marad, akinek a neve a címben szerepel
    (a kivonatban említett, de a címben nem szereplő elemzőt a szkript tévesen rendelte hozzá)."""
    alias = {a["id"]: a["aliases"] for a in watch["analysts"]}
    groups = {}
    for a in out:
        for v in a["views"]:
            groups.setdefault((v.get("kind", "target"), v["asset"], v["url"], v["value"]), []).append((a, v))
    for lst in groups.values():
        if len(lst) < 2:
            continue
        title = html.unescape(lst[0][1]["title"]).lower()
        intitle = {id(v) for a, v in lst if any(re.search(r"\b" + re.escape(x.lower()) + r"\b", title) for x in alias[a["id"]])}
        if intitle and len(intitle) < len(lst):
            for a, v in lst:
                if id(v) not in intitle:
                    a["views"].remove(v)
    return out


def run(watch, now, url_fn=google_url, old=None, translate=True):
    old = {a["id"]: a for a in (old or {}).get("analysts", [])}
    out = []
    cutoff = (now.astimezone(LOCAL) - timedelta(days=400)).strftime("%Y-%m-%d")
    for a in watch["analysts"]:
        prev = old.get(a["id"], {})
        views = tidy(apply_statements(fix_levels(list(prev.get("views", []))), fetch_statements(a, url_fn, now)))
        views = [v for v in views if v["d"] >= cutoff]
        notes = sorted([v for v in views if v.get("kind") == "note"], key=lambda v: v["d"], reverse=True)[:6]  # elemzőnként a 6 legfrissebb nyilatkozat
        views = [v for v in views if v.get("kind") != "note"] + notes
        out.append({"id": a["id"], "name": a["name"], "org": a["org"], "q": a["aliases"][0], "views": sorted(views, key=lambda v: (v["kind"], v["asset"], v["horizon"]))})
    dedupe_across(out, watch)
    if translate:
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from news import make_translator, fix_tr
            tr0 = translate if callable(translate) else make_translator()
            translate_titles(out, lambda t: fix_tr(tr0(t)))
        except Exception as e:
            print("Figyelem: a fordító nem érhető el, a címek angolul maradnak:", e)
    return {"generated": now.astimezone(LOCAL).strftime("%Y-%m-%d %H:%M"), "analysts": out}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/analysts.json")
    ap.add_argument("--no-translate", action="store_true")
    ap.add_argument("--watchlist", default=str(Path(__file__).with_name("analysts_watchlist.json")))
    a = ap.parse_args()
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    watch = load_watchlist(a.watchlist)
    old = json.loads(out.read_text(encoding="utf-8")) if out.exists() else None
    res = run(watch, datetime.now(timezone.utc), old=old, translate=not a.no_translate)
    out.write_text(json.dumps(res, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    n = sum(len(x["views"]) for x in res["analysts"])
    ch = sum(1 for x in res["analysts"] for v in x["views"] if v.get("prev") is not None)
    hu = sum(1 for x in res["analysts"] for v in x["views"] if v.get("hu"))
    print(f"{len(res['analysts'])} elemző, {n} várakozás/álláspont, ebből {ch} változással, {hu} lefordított cím → {out}")


if __name__ == "__main__":
    main()
