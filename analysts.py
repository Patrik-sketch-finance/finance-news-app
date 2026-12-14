#!/usr/bin/env python3
"""
Piaci hírek app – elemzői várakozások v0.1 (ingyenes)

Mit csinál:
  1. Az analysts_watchlist.json elemzőire/bankjaira lekérdezi a Google Hírek RSS-t (ingyenes), az utolsó 14 napra.
  2. A hírcímekből és kivonatokból kinyeri a konkrét számszerű várakozásokat (célárak: S&P 500, Nasdaq, arany, olaj, Bitcoin, DXY).
  3. Elemző + eszköz + időtáv szerint vezeti az aktuális várakozást (data/analysts.json). Ha valaki másik értéket mond,
     az előzőt eltárolja (prev), és megjelöli a változás dátumát.

Korlátok: a kinyerés szabályalapú, a hírcímekre és kivonatokra támaszkodik, ezért téves lehet. Mindig a forráslinken ellenőrizd.
Használat:  python analysts.py --out data/analysts.json
"""
import argparse, html, json, re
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


def numbers(sent, lo, hi):
    """A mondat számai az adott eszköz hihető tartományában (évszámokat nem fogad el)."""
    out = []
    for m in NUM.finditer(sent):
        raw = m.group(2)
        v = scale(raw, m.group(3))
        if 1990 <= v <= 2100 and not m.group(1) and "," not in raw and not m.group(3):
            continue  # évszám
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
        if not any(re.search(r"\b" + re.escape(a) + r"\b", sent, re.I) for a in aliases) or not VIEWKW.search(sent):
            continue
        for asset, (rx, lo, hi) in ASSETS.items():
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
            out.append({"asset": asset, "horizon": horizon(sent), "value": round(val, 2), "prev": prev})
    return out


def google_url(aliases):
    q = "(" + " OR ".join(f'"{a}"' for a in aliases) + ') (S&P 500 OR Nasdaq OR gold OR bitcoin OR oil OR "price target" OR forecast) when:14d'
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
        for s in extract(text, analyst["aliases"]):
            s.update({"dt": dt, "d": dt.astimezone(LOCAL).strftime("%Y-%m-%d"), "title": esc(title), "url": link, "src": esc(pub)})
            res.append(s)
    return res


def apply_statements(views, stmts, min_change=0.003):
    """A kinyert állításokat időrendben alkalmazza. Ha az érték változott, az előzőt eltárolja és jelöli a változás napját."""
    idx = {f"{v['asset']}|{v['horizon']}": v for v in views}
    for s in sorted(stmts, key=lambda x: x["dt"]):
        k = f"{s['asset']}|{s['horizon']}"
        v = idx.get(k)
        base = {"d": s["d"], "title": s["title"], "url": s["url"], "src": s["src"]}
        if v is None:
            v = {"asset": s["asset"], "horizon": s["horizon"], "value": s["value"], "prev": s["prev"],
                 "changed": s["d"] if s["prev"] is not None else None, "history": [{"d": s["d"], "v": s["value"]}], **base}
            views.append(v); idx[k] = v
            continue
        if s["d"] < v["d"]:
            continue  # régebbi állítás, mint a tárolt
        if abs(s["value"] - v["value"]) / v["value"] > min_change:
            v["prev"], v["value"], v["changed"] = v["value"], s["value"], s["d"]
            v["history"] = (v["history"] + [{"d": s["d"], "v": s["value"]}])[-20:]
        v.update(base)
    return views


def run(watch, now, url_fn=google_url, old=None):
    old = {a["id"]: a for a in (old or {}).get("analysts", [])}
    out = []
    cutoff = (now.astimezone(LOCAL) - timedelta(days=400)).strftime("%Y-%m-%d")
    for a in watch["analysts"]:
        prev = old.get(a["id"], {})
        views = apply_statements(list(prev.get("views", [])), fetch_statements(a, url_fn, now))
        views = [v for v in views if v["d"] >= cutoff]
        out.append({"id": a["id"], "name": a["name"], "org": a["org"], "views": sorted(views, key=lambda v: (v["asset"], v["horizon"]))})
    return {"generated": now.astimezone(LOCAL).strftime("%Y-%m-%d %H:%M"), "analysts": out}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/analysts.json")
    ap.add_argument("--watchlist", default=str(Path(__file__).with_name("analysts_watchlist.json")))
    a = ap.parse_args()
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    watch = json.loads(Path(a.watchlist).read_text(encoding="utf-8"))
    old = json.loads(out.read_text(encoding="utf-8")) if out.exists() else None
    res = run(watch, datetime.now(timezone.utc), old=old)
    out.write_text(json.dumps(res, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    n = sum(len(x["views"]) for x in res["analysts"])
    ch = sum(1 for x in res["analysts"] for v in x["views"] if v.get("prev") is not None)
    print(f"{len(res['analysts'])} elemző, {n} várakozás, ebből {ch} változással → {out}")


if __name__ == "__main__":
    main()
