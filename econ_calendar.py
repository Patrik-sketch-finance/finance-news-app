#!/usr/bin/env python3
"""
Piaci hírek app – gazdasági naptár v0.2

Az amerikai makroadatok közelgő kiadási időpontjait gyűjti, hogy a hírek már a megjelenés előtt látszódjanak (pl. a PPI is előre).
A news.py ezeket előzetes hírként (Várható: ...) teszi a napi nézetbe, és ha a hivatalos adat megjelent, frissíti a hírt
a megjelent adattal és a piaci reakcióval.

Források:
  - a legtöbb eseménynél a FRED kiadási naptára (ingyenes kulcs, FRED_API_KEY);
  - a Fed kamatdöntéseinél a Fed hivatalos naptára (a FRED erre megbízhatatlan dátumokat ad).
Minden eseménynél van egy hihetőségi ellenőrzés: ha a forrás a szokásosnál lényegesen több dátumot ad, az adat kimarad.

Használat:  FRED_API_KEY=... python econ_calendar.py --out data/calendar.json
A fontosság (imp: 3 Magas, 2 Közepes, 1 Alacsony) és a szövegek az EVENTS listában szerkeszthetők.
"""
import argparse, json, os, re, sys
from datetime import date, datetime, time as dtime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

FRED = "https://api.stlouisfed.org/fred"
ET, LOCAL = ZoneInfo("America/New_York"), ZoneInfo("Europe/Budapest")
# hihető dátumok maximális száma az időablakban (14 nap múlt + 21 nap jövő); ennél többet adó adat gyanús, és kimarad
MAX_N = {"FOMC": 2, "CPI": 3, "NFP": 3, "PPI": 3, "PCE": 3, "GDP": 4, "RETAIL": 3, "CLAIMS": 6, "JOLTS": 3, "IP": 3, "HOUSING": 3, "UMICH": 4}
# A Fed 2026-os kamatdöntési napjai (a bizottsági ülés második napja). A későbbi évek dátumait a Fed hivatalos oldaláról olvassuk ki.
FOMC_2026 = ["2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09"]
FED_URL = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"

# kulcs, a FRED kiadás nevére illesztett minta (None: nem a FRED-ből), fontosság, magyar név, időpont (ET), szöveg (Mi ez§Miért fontos§Mire figyelj), hivatalos oldal
EVENTS = [
    ("FOMC", None, 3, "Fed kamatdöntés (FOMC)", "14:00",
     "A Fed kamatdöntő bizottsága bejelenti a döntést az irányadó kamatról.§A kamat minden eszközosztályra hat. Ha a döntés vagy a hangnem szigorúbb a vártnál, a dollár és a hozamok emelkedhetnek, a részvények, az arany és a kripto gyengülhetnek.§A döntés szövegét, az egyhangúságot és a sajtótájékoztatót.",
     "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"),
    ("CPI", r"^Consumer Price Index$", 3, "Fogyasztói árindex (CPI)", "08:30",
     "Az amerikai fogyasztói árindex a lakossági árak havi és éves változását méri.§A Fed legfontosabb inflációs bemenete: a vártnál magasabb érték a kamatemelési várakozásokat erősíti (dollár, hozamok fel, részvények és arany le), a vártnál alacsonyabb a fordítottját hozza.§A magindexet (étel és energia nélkül), a lakhatási és szolgáltatási tételeket és az előző hónapok módosítását.",
     "https://www.bls.gov/cpi/"),
    ("NFP", r"^Employment Situation$", 3, "Munkaerőpiaci jelentés (NFP)", "08:30",
     "A havi foglalkoztatási jelentés: a nem mezőgazdasági foglalkoztatottak száma, a munkanélküliségi ráta és a bérdinamika.§A munkaerőpiac állapota a Fed kamatpályájának egyik fő alapja, ezért a jelentés a legnagyobb piacmozgató adatok közé tartozik.§A foglalkoztatotti számot a konszenzushoz képest, a bérnövekedést és a korábbi hónapok módosítását.",
     "https://www.bls.gov/ces/"),
    ("PPI", r"^Producer Price Index$", 3, "Termelői árindex (PPI)", "08:30",
     "A termelői árindex azt méri, hogyan változnak a termelők által kapott árak, ezért az inflációs folyamat korai jelzője.§A vártnál magasabb érték a kamatemelési várakozásokat és a hozamokat növelheti, ami a részvényekre és az aranyra nehezedhet. A vártnál alacsonyabb érték enyhítheti a nyomást.§A főindexet és a magindexet (étel és energia nélkül) a konszenzushoz képest, és a korábbi hónapok módosítását.",
     "https://www.bls.gov/ppi/"),
    ("PCE", r"^Personal Income and Outlays$", 3, "Személyes jövedelem és kiadások (PCE-árindex)", "08:30",
     "A PCE-árindex a lakossági kiadások inflációját méri, ez a Fed által preferált inflációs mutató.§Közvetlenül a Fed céljához (2%) viszonyítják, ezért a kamatpálya-várakozások fontos bemenete.§A magindexet és a fogyasztási kiadások alakulását.",
     "https://www.bea.gov/data/personal-consumption-expenditures-price-index"),
    ("GDP", r"^Gross Domestic Product$", 3, "GDP (bruttó hazai termék)", "08:30",
     "Az amerikai gazdaság növekedésének negyedéves mérőszáma.§A növekedés erőssége a recessziós és kamatvárakozásokat is alakítja, a váratlan érték a részvény- és kötvénypiacot is mozgathatja.§A negyedéves éves ütemet és a fogyasztás, a beruházás hozzájárulását.",
     "https://www.bea.gov/data/gdp/gross-domestic-product"),
    ("RETAIL", r"Advance Monthly Sales for Retail and Food Services", 2, "Kiskereskedelmi forgalom", "08:30",
     "A lakossági fogyasztás egyik legfontosabb havi mutatója.§Az amerikai GDP nagy részét a fogyasztás adja, ezért az erős vagy gyenge adat a növekedési várakozásokat és a kamatpályát is érinti.§A főindexet és az ellenőrző csoportot (autók és üzemanyag nélkül).",
     "https://www.census.gov/retail/index.html"),
    ("CLAIMS", r"Unemployment Insurance Weekly Claims", 2, "Heti munkanélküli-segélykérelmek", "08:30",
     "A munkanélküli-segélyért első alkalommal jelentkezők heti száma.§A munkaerőpiac gyors jelzője: a hirtelen emelkedés gyengülő munkaerőpiacot jelezhet, ami a kamatvárakozásokat enyhítheti.§A heti számot a konszenzushoz képest és a négyhetes átlagot.",
     "https://www.dol.gov/ui/data.pdf"),
    ("JOLTS", r"Job Openings and Labor Turnover", 2, "Üres álláshelyek (JOLTS)", "10:00",
     "A betöltetlen álláshelyek és a fluktuáció havi adata.§A munkaerőpiac feszességét mutatja, amit a Fed közelről figyel.§Az álláshelyek számát és a lemondások arányát.",
     "https://www.bls.gov/jlt/"),
    ("IP", r"G\.17", 1, "Ipari termelés", "09:15",
     "Az ipari termelés és a kapacitás-kihasználtság havi adata.§A reálgazdasági lendületről ad képet, a piaci hatása általában mérsékelt.§A feldolgozóipari termelést és a kapacitás-kihasználtságot.",
     "https://www.federalreserve.gov/releases/g17/current/"),
    ("HOUSING", r"New Residential Construction", 1, "Lakásépítések", "08:30",
     "Az új lakásépítések és az építési engedélyek száma.§A kamatérzékeny lakáspiaci ágazat jelzője, a lakásépítő részvényekre hat erősebben.§Az építések kezdetét és az engedélyeket.",
     "https://www.census.gov/construction/nrc/index.html"),
    ("UMICH", r"Surveys of Consumers", 1, "Michigani fogyasztói bizalom", "10:00",
     "A lakosság hangulatát és inflációs várakozásait mérő felmérés.§Az inflációs várakozások a Fed egyik figyelt mutatója, a fogyasztói hangulat pedig a költekezést jelzi előre.§A hosszú távú inflációs várakozásokat.",
     "https://www.sca.isr.umich.edu/"),
]
MONTHS = {m: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"])}


def fred_get(path, key, **params):
    import requests
    r = requests.get(f"{FRED}/{path}", params={"api_key": key, "file_type": "json", **params}, timeout=30)
    if r.status_code != 200:  # a kulcsot nem írjuk ki
        raise SystemExit(f"FRED hiba ({r.status_code}): {r.text[:300]}")
    return r.json()


def parse_fomc_html(html):
    """A Fed kamatdöntési naptár oldalából kiolvassa a döntés napjait (az ülés második napja). Hiba esetén üres lista."""
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"&nbsp;|\s+", " ", text)
    out = []
    parts = re.split(r"(20\d\d)\s+FOMC Meetings", text)
    for k in range(1, len(parts) - 1, 2):
        year = int(parts[k])
        for mon, d1, d2 in re.findall(r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s*(\d{1,2})(?:\s*[-–]\s*(\d{1,2}))?", parts[k + 1], re.I):
            try:
                out.append(date(year, MONTHS[mon.lower()], int(d2 or d1)).isoformat())
            except ValueError:
                pass
    return sorted(set(out))


def fomc_dates(fetch=None):
    ds = set(FOMC_2026)
    try:
        if fetch is None:
            import requests
            fetch = lambda: requests.get(FED_URL, timeout=30, headers={"User-Agent": "Mozilla/5.0 (compatible; FinanceNewsApp/1.0)"}).text
        ds |= set(parse_fomc_html(fetch()))
    except Exception as e:
        print("Figyelem: a Fed naptár oldala nem olvasható, csak a 2026-os kamatdöntési napokat használom:", str(e)[:120])
    return sorted(ds)


def to_event(k, imp, name, hhmm, text, url, dd):
    h, m = map(int, hhmm.split(":"))
    utc = datetime.combine(dd, dtime(h, m), tzinfo=ET).astimezone(timezone.utc)
    loc = utc.astimezone(LOCAL)
    return {"key": k, "name": name, "imp": imp, "utc": utc.isoformat(), "d": loc.strftime("%Y-%m-%d"), "time": loc.strftime("%H:%M"), "sum": text, "url": url}


def upcoming(key, today, days=21, getter=fred_get, fomc=None, past=14):
    lo, hi = today - timedelta(days=past), today + timedelta(days=days)
    rels = getter("releases", key).get("releases", [])
    out, missing, suspicious = [], [], []
    for k, pat, imp, name, hhmm, text, url in EVENTS:
        if pat is None:  # kamatdöntés: a Fed hivatalos naptárából
            dates = {date.fromisoformat(d) for d in (fomc if fomc is not None else fomc_dates())}
        else:
            r = next((x for x in rels if re.search(pat, x["name"], re.I)), None)
            if not r:
                missing.append(k)
                continue
            j = getter("release/dates", key, release_id=r["id"], realtime_start=lo.isoformat(), realtime_end="9999-12-31",
                       include_release_dates_with_no_data="true", sort_order="asc", limit=60)
            dates = {date.fromisoformat(d["date"]) for d in j.get("release_dates", [])}
        dates = sorted(d for d in dates if lo <= d <= hi)
        if len(dates) > MAX_N[k]:
            suspicious.append(f"{k} ({len(dates)} dátum)")  # pl. minden napra adott dátum: nem hihető
            continue
        out += [to_event(k, imp, name, hhmm, text, url, d) for d in dates]
    if missing:
        print("Figyelem: ezeket a kiadásokat nem találtam a FRED-ben (a név megváltozhatott):", ", ".join(missing))
    if suspicious:
        print("Figyelem: ezeknél a naptár gyanús (túl sok dátum), ezek kimaradnak:", ", ".join(suspicious))
    return sorted(out, key=lambda e: e["utc"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/calendar.json")
    ap.add_argument("--days", type=int, default=21)
    a = ap.parse_args()
    key = os.environ.get("FRED_API_KEY") or sys.exit("Hiányzik a FRED_API_KEY.")
    ev = upcoming(key, date.today(), a.days)
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"generated": datetime.now(LOCAL).strftime("%Y-%m-%d %H:%M"), "events": ev}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(ev)} esemény → {out}")


if __name__ == "__main__":
    main()
