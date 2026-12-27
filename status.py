#!/usr/bin/env python3
"""
Rendszerállapot: lefuttat egy adatgyűjtő parancsot, és az eredményét a data/status.json fájlba írja az oldal „Állapot" nézetéhez.

  python status.py news -- python news.py --out data/news.json
  python status.py check        # hibával tér vissza, ha ebben a futásban valamelyik gyűjtő elhasalt

A status.json nyilvános, ezért a kulcsokat a szkript kitakarja.
"""
import json, os, re, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path

DATA, BUILD = Path("data"), Path("build")
STATUS, FAILED = DATA / "status.json", BUILD / "failed.txt"
EXPECTED_STATS = ["CPI_HEADLINE", "CPI_CORE", "NFP", "PPI_HEADLINE", "PPI_CORE", "RETAIL", "PCE_HEADLINE", "PCE_CORE", "GDP", "FOMC"]


def redact(text):
    for name in ("FRED_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"):
        v = os.environ.get(name)
        if v:
            text = text.replace(v, "***")
    text = re.sub(r"(?i)((?:api_?key|token|authorization)[=:]\s*)[^&\s'\"]+", r"\1***", text)
    return re.sub(r"\b[0-9a-f]{32}\b", "***", text)


def load(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def metrics(job):
    """A létrejött adatfájlból számolt mutatók és figyelmeztetések."""
    m, w = [], []
    if job == "news":
        d = load(DATA / "news.json")
        if d:
            vis = [i for i in d.get("items", []) if not i.get("hid")]
            en = sum(1 for i in vis if not i.get("tr"))
            m += [["Látható hírek (14 nap)", len(vis)], ["Angolul maradt", en]]
            if not vis:
                w.append("Nincs egyetlen látható hír sem.")
    elif job == "analysts":
        d = load(DATA / "analysts.json")
        if d:
            a = d.get("analysts", [])
            m += [["Követett elemzők", len(a)], ["Adat nélkül", sum(1 for x in a if not x.get("views"))],
                  ["Várakozás és nyilatkozat", sum(len(x.get("views", [])) for x in a)]]
            if a and not any(x.get("views") for x in a):
                w.append("Egyetlen elemzőhöz sincs adat: a Google Hírek lekérdezés valószínűleg nem működik.")
    elif job == "calendar":
        d = load(DATA / "calendar.json")
        if d:
            ev = d.get("events", [])
            now = datetime.now(timezone.utc).isoformat()
            nxt = next((e for e in ev if e.get("utc", "") > now), None)
            m.append(["Események", len(ev)])
            if nxt:
                m.append(["Következő", f"{nxt['name']} ({nxt['d']} {nxt['time']})"])
            else:
                w.append("Nincs közelgő esemény a naptárban.")
    elif job == "history":
        d = load(BUILD / "page_data.json") or load(DATA / "page_data.json")
        if d:
            have = d.get("stats", {})
            missing = [k for k in EXPECTED_STATS if k not in have]
            m.append(["Statisztikával rendelkező események", f"{len(EXPECTED_STATS) - len(missing)} / {len(EXPECTED_STATS)}"])
            if missing:
                w.append("Hiányzó historikus statisztika: " + ", ".join(missing))
    return m, w


def run(job, cmd):
    start = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        code, out, err = p.returncode, p.stdout, p.stderr
    except Exception as e:
        code, out, err = 1, "", str(e)
    print(out, end="")
    print(err, end="", file=sys.stderr)
    lines = [l.strip() for l in out.splitlines() if l.strip()]
    warns = [l for l in lines if l.startswith("Figyelem")]
    info = [l for l in lines if not l.startswith("Figyelem")][-4:]
    ok = code == 0
    if not ok:
        tail = [l.strip() for l in (err or out).splitlines() if l.strip()][-1:]
        warns = ["Hiba: " + (tail[0] if tail else f"kilépési kód {code}")] + warns
    m, w = metrics(job) if ok else ([], [])
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    st = load(STATUS) or {"jobs": {}}
    prev = st["jobs"].get(job, {})
    st["jobs"][job] = {"run": now, "ok": ok, "last_ok": now if ok else prev.get("last_ok"), "sec": round(time.time() - start),
                       "info": [redact(x)[:300] for x in info], "metrics": m, "warn": [redact(x)[:300] for x in (warns + w)][:20]}
    DATA.mkdir(exist_ok=True)
    STATUS.write_text(json.dumps(st, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    if not ok:
        BUILD.mkdir(exist_ok=True)
        with FAILED.open("a", encoding="utf-8") as f:
            f.write(job + "\n")
    return 0  # a többi lépés és a közzététel fusson le; a hibát a "check" jelzi a végén


def main():
    a = sys.argv[1:]
    if a[:1] == ["check"]:
        if FAILED.exists():
            print("Sikertelen gyűjtők:", ", ".join(FAILED.read_text(encoding="utf-8").split()))
            return 1
        return 0
    if len(a) < 3 or a[1] != "--":
        print("Használat: python status.py NÉV -- parancs ...  |  python status.py check")
        return 2
    return run(a[0], a[2:])


if __name__ == "__main__":
    sys.exit(main())
