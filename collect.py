#!/usr/bin/env python3
"""
Piaci hírek app – adatréteg v0.1
CPI (fő- és maginfláció) és NFP események historikus piaci reakcióinak gyűjtése.

Mit csinál:
  1. FRED/ALFRED-ből kiolvassa az események valós megjelenési dátumát és az akkor ismert értéket.
  2. Árfolyamadatokat tölt le (alapból yfinance, napi zárások).
  3. Kiszámolja a reakciókat az utolsó megjelenés előtti záráshoz képest: 1 nap, 1 hét (és opcionálisan 1 óra).
  4. Surprise szerinti csoportokba (neg / in_line / pos) sorolja az eseményeket, és statisztikát készít.

Használat:
  export FRED_API_KEY=...            # ingyenes: https://fred.stlouisfed.org/docs/api/api_key.html
  python collect.py --start 2015-01-01 --out out
  python collect.py --demo --out out_demo      # szintetikus adat, hálózat nélkül (csak a csővezeték tesztelésére)

Opcionális konszenzusfájl (data/consensus.csv): event,date,consensus
  (a konszenzusadat nem ingyenes, ezért kézzel vagy fizetős forrásból tölthető be)
"""
import argparse, json, os, time
from pathlib import Path

import numpy as np
import pandas as pd

FRED = "https://api.stlouisfed.org/fred"
# esemény: (FRED-sorozat, számítás, surprise-küszöb)
EVENTS = {
    "CPI_HEADLINE": ("CPIAUCSL", "pct", 0.1),   # havi %-os változás, küszöb: 0,1 százalékpont
    "CPI_CORE":     ("CPILFESL", "pct", 0.1),
    "NFP":          ("PAYEMS",   "diff", 50.0), # havi változás ezer főben, küszöb: 50 ezer
    "PPI_HEADLINE": ("PPIFIS",   "pct", 0.1),   # termelői árindex (végső kereslet), havi változás
    "PPI_CORE":     ("PPIFES",   "pct", 0.1),   # termelői árindex étel és energia nélkül
    "RETAIL":       ("RSAFS",    "pct", 0.3),   # kiskereskedelmi forgalom, havi változás
    "PCE_HEADLINE": ("PCEPI",    "pct", 0.1),   # PCE-árindex, havi változás
    "PCE_CORE":     ("PCEPILFE", "pct", 0.1),   # maginfláció (PCE), havi változás
    "GDP":          ("A191RL1Q225SBEA", "val", 0.5),  # reál GDP negyedéves, éves ütemű növekedés (első becslés), küszöb: 0,5 százalékpont
}
# A Fed kamatdöntési napjai (a bizottsági ülés második napja). A reakciót a döntés napjának zárásától mérjük, a csoportot a célkamat változása adja.
FOMC_DECISIONS = """2015-01-28 2015-03-18 2015-04-29 2015-06-17 2015-07-29 2015-09-17 2015-10-28 2015-12-16
2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14
2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13
2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19
2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11
2020-01-29 2020-03-03 2020-03-15 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16
2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13
2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18
2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10
2026-01-28 2026-03-18 2026-04-29 2026-06-17 2026-07-29 2026-09-16 2026-10-28 2026-12-09""".split()
ASSETS = {"SP500": "^GSPC", "Nasdaq": "^IXIC", "Arany": "GC=F",
          "DXY": "DX-Y.NYB", "WTI": "CL=F", "BTC": "BTC-USD"}
INTRADAY = {"SP500": "ES=F", "Nasdaq": "NQ=F", "Arany": "GC=F",
            "DXY": "DX-Y.NYB", "WTI": "CL=F", "BTC": "BTC-USD"}
TFS = ["1d", "1w"]
# az oldalon szereplő részvények (a grafikonok referenciaárához)
STOCKS = ['AAPL', 'ALB', 'AMAT', 'AMD', 'AMZN', 'ANET', 'ASML', 'AVGO', 'BAC', 'C', 'CAT', 'CEG', 'COIN', 'CRM', 'CRWV', 'CVX', 'DAL', 'DE', 'EEM', 'ETN', 'F', 'GOOGL', 'GS', 'HD', 'HOOD', 'INTC', 'JPM', 'KO', 'LEN', 'LLY', 'MARA', 'META', 'MRK', 'MSFT', 'MSTR', 'MU', 'NEM', 'NOW', 'NVDA', 'O', 'ORCL', 'OXY', 'PFE', 'PLTR', 'QCOM', 'RIVN', 'SCHW', 'SMCI', 'SNOW', 'SWKS', 'TGT', 'TLT', 'TSLA', 'TSM', 'UNH', 'VLO', 'VRT', 'VST', 'WDC', 'WFC', 'WMT', 'XOM']


# ---------- FRED ----------
class FredError(Exception):
    pass


def fred_get(path, key, cache, **params):
    import requests
    ck = path + "|" + json.dumps(params, sort_keys=True)
    if ck in cache:
        return cache[ck]
    for attempt in range(3):
        r = requests.get(f"{FRED}/{path}", params={"api_key": key, "file_type": "json", **params}, timeout=30)
        if r.status_code == 429:
            time.sleep(5 * (attempt + 1)); continue
        if r.status_code != 200:  # a kulcsot szándékosan nem írjuk ki a hibaüzenetbe
            raise FredError(f"FRED hiba ({r.status_code}): {r.text[:300]}")
        cache[ck] = r.json()
        time.sleep(0.6)  # udvarias tempó a rate limit miatt
        return cache[ck]
    raise RuntimeError("FRED rate limit")


def release_dates(series, key, cache, start):
    """Az első megjelenés dátuma minden megfigyelésnél (ALFRED, output_type=4: csak az első kiadás)."""
    j = fred_get("series/observations", key, cache, series_id=series, observation_start="2000-01-01",
                 realtime_start="2000-01-01", realtime_end="9999-12-31", output_type=4)
    d = pd.to_datetime([o["realtime_start"] for o in j["observations"]])
    return sorted(x for x in set(d) if x >= pd.Timestamp(start))


def as_of(series, kind, key, cache, d):
    """Az érték és az előző havi változás úgy, ahogy a megjelenés napján ismert volt."""
    ds = d.strftime("%Y-%m-%d")
    j = fred_get("series/observations", key, cache, series_id=series, realtime_start=ds, realtime_end=ds,
                 sort_order="desc", limit=3, observation_start="2000-01-01")
    v = [float(o["value"]) for o in j["observations"] if o["value"] not in (".", "")]
    if kind == "val":  # maga az érték (pl. GDP-növekedés), az előző érték a viszonyítási alap
        return (v[0], v[1]) if len(v) >= 2 else None
    if len(v) < 3:
        return None
    f = (lambda a, b: 100 * (a / b - 1)) if kind == "pct" else (lambda a, b: a - b)
    return f(v[0], v[1]), f(v[1], v[2])


def fomc_events(key, cache, start):
    """Kamatdöntések: a csoportot a célkamat (felső határ) változása adja a döntés előtti és utáni érték különbségéből."""
    j = fred_get("series/observations", key, cache, series_id="DFEDTARU", observation_start="2014-06-01")
    s = pd.Series({pd.Timestamp(o["date"]): float(o["value"]) for o in j["observations"] if o["value"] not in (".", "")}).sort_index()
    rows = []
    for ds in FOMC_DECISIONS:
        d = pd.Timestamp(ds)
        if d < pd.Timestamp(start) or d > pd.Timestamp.now():
            continue
        b, a = s[:d - pd.Timedelta(days=1)], s[:d + pd.Timedelta(days=3)]
        if not b.empty and not a.empty:
            rows.append({"event": "FOMC", "date": d, "actual": float(a.iloc[-1]), "prev": float(b.iloc[-1]), "thr": 0.0})
    return rows


def build_events(key, start, cache):
    """Eseményenként próbálkozik: ha egy sorozat azonosítója hibás vagy nem elérhető, az esemény kimarad, a többi nem."""
    rows = []
    for name, (series, kind, thr) in EVENTS.items():
        try:
            for d in release_dates(series, key, cache, start):
                res = as_of(series, kind, key, cache, d)
                if res:
                    rows.append({"event": name, "date": d, "actual": res[0], "prev": res[1], "thr": thr})
        except FredError as e:
            print(f"Figyelem: {name} ({series}) kimarad: {str(e)[:160]}")
    try:
        rows += fomc_events(key, cache, start)
    except FredError as e:
        print("Figyelem: a kamatdöntések (FOMC) kimaradnak:", str(e)[:160])
    return pd.DataFrame(rows)


# ---------- árfolyamok ----------
def daily_prices(start):
    import yfinance as yf
    out = {}
    for n, t in ASSETS.items():
        s = yf.download(t, start=start, progress=False, auto_adjust=True)["Close"].squeeze().dropna()
        s.index = pd.to_datetime(s.index).tz_localize(None).normalize()
        out[n] = s
    return out


def reaction(s, d, days):
    """Mozgás %-ban: a megjelenés előtti zárástól a `days`. kereskedési nap zárásáig (1 nap = megjelenés napja)."""
    pos = s.index.searchsorted(d)
    if pos == 0 or pos + days - 1 >= len(s) or (s.index[pos] - d).days > 3:
        return np.nan
    return 100 * (s.iloc[pos + days - 1] / s.iloc[pos - 1] - 1)


def intraday_1h(ticker, d):
    """1 órás reakció a 8:30 (ET) megjelenés után. A yfinance csak az utolsó ~60 napra ad 5 perces adatot."""
    import yfinance as yf
    ts = pd.Timestamp(d.date(), tz="America/New_York") + pd.Timedelta(hours=8, minutes=30)
    if (pd.Timestamp.now(tz="UTC") - ts.tz_convert("UTC")).days > 55:
        return np.nan
    h = yf.download(ticker, start=ts.date() - pd.Timedelta(days=1), end=ts.date() + pd.Timedelta(days=2),
                    interval="5m", progress=False)["Close"].squeeze().dropna()
    if h.empty:
        return np.nan
    h.index = h.index.tz_convert("America/New_York")
    pre, post = h[:ts], h[:ts + pd.Timedelta(hours=1)]
    return np.nan if pre.empty or post.empty else 100 * (post.iloc[-1] / pre.iloc[-1] - 1)


def latest_prices(asset_series):
    """Az eszközök utolsó ismert záróára (a napi adatsorból)."""
    return {n: {"p": round(float(s.iloc[-1]), 2), "d": s.index[-1].strftime("%Y-%m-%d")}
            for n, s in asset_series.items() if len(s)}


def stock_prices(tickers):
    """A részvények utolsó záróára. Ha a letöltés nem sikerül, üres eredményt ad, a futás nem áll le."""
    out = {}
    try:
        import yfinance as yf
        df = yf.download(list(tickers), period="10d", progress=False, auto_adjust=True)["Close"]
        for t in tickers:
            if t in df:
                s = df[t].dropna()
                if len(s):
                    out[t] = {"p": round(float(s.iloc[-1]), 2), "d": pd.Timestamp(s.index[-1]).strftime("%Y-%m-%d")}
    except Exception as e:
        print("Figyelem: a részvényárak nem tölthetők le:", e)
    return out


# ---------- számítás ----------
def add_surprise(ev, consensus_path):
    ev = ev.copy()
    ev["consensus"] = np.nan
    if consensus_path.exists():
        c = pd.read_csv(consensus_path, parse_dates=["date"])
        ev = ev.drop(columns="consensus").merge(c[["event", "date", "consensus"]], on=["event", "date"], how="left")
    ev["surprise_src"] = np.where(ev["consensus"].notna(), "konszenzus", "naiv (előző hónaphoz képest)")
    base = ev["consensus"].fillna(ev["prev"])
    ev["surprise"] = ev["actual"] - base
    ev["bucket"] = np.where(ev["surprise"] > ev["thr"], "pos", np.where(ev["surprise"] < -ev["thr"], "neg", "in_line"))
    ev.loc[ev["event"] == "FOMC", "surprise_src"] = "kamatváltozás"  # a kamatdöntésnél a csoport a célkamat változása
    return ev


def add_reactions(ev, prices, intraday):
    for a, s in prices.items():
        ev[f"{a}_1d"] = [reaction(s, d, 1) for d in ev["date"]]
        ev[f"{a}_1w"] = [reaction(s, d, 5) for d in ev["date"]]
        if intraday:
            ev[f"{a}_1h"] = [intraday_1h(INTRADAY[a], d) for d in ev["date"]]
    return ev


def summarize(ev, tfs):
    out = {}
    for name, g in ev.groupby("event"):
        out[name] = {}
        for b, gb in g.groupby("bucket"):
            out[name][b] = {"n_events": int(len(gb)), "assets": {}}
            for a in ASSETS:
                out[name][b]["assets"][a] = {}
                for tf in tfs:
                    x = gb[f"{a}_{tf}"].dropna() if f"{a}_{tf}" in gb else pd.Series(dtype=float)
                    out[name][b]["assets"][a][tf] = None if len(x) < 3 else {
                        "n": int(len(x)), "mean": round(x.mean(), 3), "median": round(x.median(), 3),
                        "std": round(x.std(), 3), "share_up": round(float((x > 0).mean()), 3)}
    return out


# ---------- demo ----------
def demo_data(start):
    rng = np.random.default_rng(7)
    days = pd.bdate_range(start, "2026-12-04")
    prices = {a: pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(days)))), index=days) for a in ASSETS}
    rows = []
    for name, (_, _, thr) in EVENTS.items():
        for d in pd.date_range(start, "2026-11-30", freq="MS") + pd.Timedelta(days=12):
            d = d + pd.offsets.BDay(0)
            actual, prev = rng.normal(0.3, 0.15) if name != "NFP" else rng.normal(150, 80), 0.0
            prev = actual - rng.normal(0, 0.1 if name != "NFP" else 60)
            rows.append({"event": name, "date": d, "actual": actual, "prev": prev, "thr": thr})
    return pd.DataFrame(rows), prices


def load_env(path=".env"):
    """Egyszerű .env olvasó: KULCS=érték sorok, a már beállított környezeti változót nem írja felül."""
    p = Path(path)
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip("\"'"))


def main():
    load_env()
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2015-01-01")
    ap.add_argument("--out", default="out")
    ap.add_argument("--consensus", default="data/consensus.csv")
    ap.add_argument("--intraday", action="store_true", help="1 órás reakció (csak az utolsó ~55 napra)")
    ap.add_argument("--demo", action="store_true", help="szintetikus adat, hálózat nélkül")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

    if a.demo:
        ev, prices = demo_data(a.start)
    else:
        key = os.environ.get("FRED_API_KEY") or exit("Hiányzik a FRED_API_KEY: add meg a .env fájlban vagy környezeti változóként.")
        if key.startswith("ide_masold") or len(key) != 32:
            exit("A FRED_API_KEY nem érvényes: a .env fájlban a kulcsod 32 karakteres értékét kell megadni (szóköz és idézőjel nélkül).")
        cp = out / "fred_cache.json"
        cache = json.loads(cp.read_text()) if cp.exists() else {}
        ev = build_events(key, a.start, cache)
        cp.write_text(json.dumps(cache))
        prices = daily_prices(a.start)

    ev = add_surprise(ev.sort_values(["event", "date"]).reset_index(drop=True), Path(a.consensus))
    ev = add_reactions(ev, prices, a.intraday and not a.demo)
    tfs = TFS + (["1h"] if a.intraday and not a.demo else [])
    ev.to_csv(out / "events.csv", index=False)
    (out / "stats.json").write_text(json.dumps(summarize(ev, tfs), ensure_ascii=False, indent=2))
    # az oldalba tölthető, kompakt fájl: statisztika + az utolsó 12 esemény eseményenként
    pdata = {"generated": pd.Timestamp.now().strftime("%Y-%m-%d"), "demo": bool(a.demo),
             "stats": summarize(ev, tfs), "events": {}, "prices": latest_prices(prices)}
    if not a.demo:
        pdata["prices"].update(stock_prices(STOCKS))
    for name, g in ev.groupby("event"):
        pdata["events"][name] = [{
            "d": r["date"].strftime("%Y-%m-%d"), "a": round(float(r["actual"]), 3),
            "s": round(float(r["surprise"]), 3), "b": r["bucket"], "ss": r["surprise_src"],
            "r": {k: {tf: (None if pd.isna(r[f"{k}_{tf}"]) else round(float(r[f"{k}_{tf}"]), 3)) for tf in tfs}
                  for k in ASSETS}} for _, r in g.sort_values("date").tail(12).iterrows()]
    (out / "page_data.json").write_text(json.dumps(pdata, ensure_ascii=False, separators=(",", ":")))
    print(f"{len(ev)} esemény → {out}/events.csv, {out}/stats.json, {out}/page_data.json")


if __name__ == "__main__":
    main()
