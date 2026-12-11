# Piaci hírek és hatáselemzés – GitHub Pages változat

Az oldal egy ingyenes GitHub Pages weboldalként fut, az adatot (CPI/NFP historikus reakciók) egy ütemezett feladat naponta magától frissíti.

## Fájlok
| Fájl | Mire való | Ki változtatja |
|---|---|---|
| `index.html` | az oldal szerkezete | Claude-dal közösen, kézi feltöltéssel |
| `style.css` | kinézet (színek, betűk, elrendezés) | Claude-dal közösen, kézi feltöltéssel |
| `app.js` | működés, a (minta) hírek, a megjelenítés | Claude-dal közösen, kézi feltöltéssel |
| `data/page_data.json` | valós historikus adat | **a GitHub magától, ezt ne töltsd fel kézzel** |
| `collect.py`, `requirements.txt` | adatgyűjtő szkript | ritkán |
| `.github/workflows/deploy.yml` | az ütemezett frissítés és közzététel | ritkán |

## Beállítás lépésről lépésre
1. **Tároló létrehozása.** Lépj be a github.com-ra, jobb felül a **+** → **New repository**. Név: pl. `finance-news-app`. Válaszd a **Public** lehetőséget (az ingyenes Pages ezt kéri). Ne pipáld be a README hozzáadását. Kattints a **Create repository** gombra.
2. **Fájlok feltöltése.** Bontsd ki a zip-et. A tároló oldalán kattints az **uploading an existing file** linkre, és húzd be az `index.html`, `style.css`, `app.js`, `collect.py`, `requirements.txt`, `README.md`, `.gitignore` fájlokat és a `data` mappát. Alul kattints a **Commit changes** gombra.
3. **A frissítő fájl létrehozása.** **Add file → Create new file**. A névmezőbe írd be pontosan: `.github/workflows/deploy.yml` (a `/` jelek mappákat hoznak létre). Másold be a `deploy.yml` fájl teljes tartalmát, majd **Commit changes**.
4. **A FRED kulcs titkos megadása.** A tárolóban: **Settings → Secrets and variables → Actions → New repository secret**. Name: `FRED_API_KEY`, Secret: a 32 karakteres kulcsod. **Add secret**. A kulcs itt titkos marad, a kódban sehol nem szerepel.
5. **Pages bekapcsolása.** **Settings → Pages → Build and deployment → Source: GitHub Actions**.
6. **Első futtatás.** **Actions** fül → bal oldalon **Deploy** → **Run workflow** → **Run workflow**. Az első futás 5–10 percig tart (a FRED lassan válaszol). Ha az első, automatikus (feltöltés utáni) futás piros lett, az normális, mert akkor még nem volt bekapcsolva a Pages. Zöld pipa után az oldal címe: `https://FELHASZNÁLÓNÉV.github.io/finance-news-app/` (a futás összefoglalójában és a Pages beállításnál is látszik).

## Hogyan frissül
- **Adat:** hétköznap 21:30 UTC-kor (az amerikai zárás után) magától. Kézzel is indítható: Actions → Deploy → Run workflow.
- **Oldal (kód, kinézet):** ha módosítottunk valamit, a módosult fájlt töltsd fel: **Add file → Upload files**, húzd be a fájlt (azonos névvel felülírja), **Commit changes**. Az oldal kb. egy percen belül frissül.

## Hibaelhárítás
- **Piros futás:** kattints rá, nyisd meg a piros lépést, és másold ide a hibaüzenetet. A kulcsot a GitHub elrejti a naplóban.
- **„Pages is not enabled"-jellegű hiba:** az 5. lépés (Source: GitHub Actions) kimaradt.
- **Üres oldal vagy a „Valós adatok" panel szerint nincs adat:** még nem futott le sikeresen az adatfrissítés. Indítsd el kézzel (6. lépés).
- **Az ütemezés leáll:** a GitHub 60 nap tárolói inaktivitás után kikapcsolhatja az ütemezett futást. A napi adatmentés ezt általában megelőzi, de ha mégis megtörténik, az Actions fülön újra bekapcsolható.

## Mi nem automatikus (még)
A hírlista (mai és holnapi hírek, összefoglalók) jelenleg kézzel írt, minta tartalom az `app.js`-ben. Az automatikus hírgyűjtés a következő fejlesztési fázis.
