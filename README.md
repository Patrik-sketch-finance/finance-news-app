# Piaci hírek és hatáselemzés – GitHub Pages változat

Az oldal egy ingyenes GitHub Pages weboldalként fut, az adatot (CPI/NFP historikus reakciók) egy ütemezett feladat naponta magától frissíti.

## Fájlok
| Fájl | Mire való | Ki változtatja |
|---|---|---|
| `index.html` | az oldal szerkezete | Claude-dal közösen, kézi feltöltéssel |
| `style.css` | kinézet (színek, betűk, elrendezés) | Claude-dal közösen, kézi feltöltéssel |
| `app.js` | működés, a (minta) hírek, a megjelenítés | Claude-dal közösen, kézi feltöltéssel |
| `data/page_data.json` | valós historikus adat és utolsó árak | **a GitHub magától, ezt ne töltsd fel kézzel** |
| `data/news.json` | automatikusan gyűjtött hírek (14 nap) | **a GitHub magától, ezt ne töltsd fel kézzel** |
| `news.py` | ingyenes RSS hírgyűjtő | ritkán |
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
- **Historikus adat és árak:** hétköznap 21:30 UTC-kor (az amerikai zárás után) magától.
- **Hírek:** óránként magától (hétvégén is).
- Mindkettő kézzel is indítható: Actions → Deploy → Run workflow (ez egyszerre mindkettőt lefuttatja).
- **Oldal (kód, kinézet):** ha módosítottunk valamit, a módosult fájlt töltsd fel: **Add file → Upload files**, húzd be a fájlt (azonos névvel felülírja), **Commit changes**. Az oldal kb. egy percen belül frissül.

## Rendszerállapot
Az oldal tetején az „Állapot" fül mutatja a négy adatgyűjtőt (hírek, elemzők, naptár, historikus adat): mikor futottak utoljára, sikerült-e, mit találtak, és milyen figyelmeztetést adtak. A fülön piros szám jelzi, ha valamelyik hibás vagy elavult.
- **Rendben / Figyelmeztetés / Hiba / Elavult / Még nem futott.** Elavult, ha a szokásosnál jóval régebben futott (hírek 3 óra, elemzők 8 óra, naptár és historikus adat 80 óra, hogy a hétvége ne jelezzen tévesen).
- A `status.py` futtatja a gyűjtőket, és a `data/status.json` fájlba írja az eredményt. Ha egy gyűjtő elhasal, a többi és a közzététel lefut, a GitHub-futás pedig a végén pirosra vált.
- A fájl nyilvános, ezért a szkript a kulcsokat kitakarja.
- Ha már a csomagok telepítése sem sikerül, az állapot nem frissül, ezt az „Elavult" jelzés mutatja.

## Hibaelhárítás
- **Piros futás:** kattints rá, nyisd meg a piros lépést, és másold ide a hibaüzenetet. A kulcsot a GitHub elrejti a naplóban.
- **„Pages is not enabled"-jellegű hiba:** az 5. lépés (Source: GitHub Actions) kimaradt.
- **Üres oldal vagy a „Valós adatok" panel szerint nincs adat:** még nem futott le sikeresen az adatfrissítés. Indítsd el kézzel (6. lépés).
- **Az ütemezés leáll:** a GitHub 60 nap tárolói inaktivitás után kikapcsolhatja az ütemezett futást. A napi adatmentés ezt általában megelőzi, de ha mégis megtörténik, az Actions fülön újra bekapcsolható.

## Hírek: hogyan működik az ingyenes gyűjtés
- **Források (RSS):** Federal Reserve, BLS, EIA, SEC, CNBC, MarketWatch, Yahoo Finance, BBC, Al Jazeera, CoinDesk, Cointelegraph, TechCrunch és The Verge AI-rovata. A lista a `news.py` elején szerkeszthető. Ha egy csatorna megszűnik vagy átkerül, a szkript figyelmeztet, de a futás nem áll le.
- **Besorolás:** kulcsszavak alapján (Makro, Vállalati, Geopolitika, Kripto, AI, Egyéb). Ami piaci szempontból nem releváns (sport, életmód), kimarad. Előfordulhat téves besorolás.
- **Megjelenítés:** a napi nézetben csoportonként a 4 legfontosabb hír látszik. A nap legfontosabb híre (kiemelve) a saját csoportjában mindig legfelül van, alatta a többi időrendben, a legfrissebb felül. Ha egy csoportban ennél több hír van, az „Összes hír megtekintése" lenyitható részben, szintén a legfrissebbtől lefelé rendezve olvasható. A lenyitott állapot megmarad, amíg hírek között lépkedsz.
- **Geopolitika szűrése:** geopolitikai hírnek számít a katonai és diplomáciai esemény (háború, légicsapás, tűzszünet, NATO, csúcstalálkozó, szankció, vám, blokád stb.) és a piaci vonatkozású konfliktushír. Az emberi sorsokról, bűnügyről, sportról, szórakozásról szóló hírek kimaradnak, akkor is, ha szerepel bennük egy ország neve.
- **Kripto csatornák:** a CoinDesk és a Cointelegraph híreiből csak azok kerülnek be, amelyek kriptós témát tartalmaznak (Bitcoin, Ethereum, stablecoin, ETF, token, tőzsdék stb.). A szabályok a `news.py` elején (`MIL`, `GEO`, `CRYPTO_KW`) szerkeszthetők.
- **Tiltólista (`blocklist.txt`):** szerkeszthető fájl, soronként egy kifejezéssel (reguláris kifejezés is lehet). Ha egy hír címében vagy kivonatában szerepel, kimarad, és a már mentett ilyen híreket is elrejti. Ezzel bármilyen téma kizárható, amit nem szeretnél látni.
- **Fordítás utójavítása:** a gépi fordítás jellemző hibáit (pl. „G20-ak" helyett „G20", „Szövetségi Tartalék" helyett „Fed") a `news.py` `TR_FIXES` listája javítja, minden futásnál a már mentett hírekre is. A lista bővíthető.
- **Fontosság:** a forrás súlya és kulcsszavak (pl. kamatdöntés, CPI, szankció, gyorsjelentés) alapján, Alacsony / Közepes / Magas.
- **Ismétlődések:** a hasonló címek közül a fontosabbat tartja meg. Egy nap egy csoportban legfeljebb 6 hír marad.
- **Részvények:** a hírben említett cégek és az érintett ágazat alapján. Az irány és a mérték nincs becsülve.
- **Nyelv:** a cím és a kivonat ingyenes gépi fordítással magyarra fordítódik (deep-translator: először Google, hiba esetén MyMemory). Ami nem sikerül, azt a következő órás futás újra megpróbálja. A futás naplójában a „Fordítás: X hír lefordítva, Y még angol" sor mutatja az eredményt. A forráslink mindig az eredeti cikkre mutat.
- **Időpont:** a hír valós megjelenési idejét mutatja (magyar idő szerint), nem a frissítését. Mivel sok csatorna a legutóbbi módosítás idejét adja meg, a szkript minden híreknél egyszer megnézi a cikk saját megjelenési idejét (article:published_time vagy JSON-LD), és ha ez eltér a csatornáétól, azt használja. Az időzóna nélküli időpontokat nem fogadja el. Futásonként legfeljebb 40 hírnél ellenőriz, a korábbi hírek is így javulnak az óránkénti futások során.
- **Leírás:** az RSS kivonatát használja. Ha a csatorna nem ad kivonatot, egyszer megpróbálja kiolvasni a cikk oldalának rövid leírását (og:description). Ha ez sem sikerül, az oldal jelzi, hogy a forrás nem adott leírást.
- **Mért piaci reakció (Közepes és Magas hírekhez):** a szkript a Közepes és Magas fontosságú hírekhez kiszámolja, mennyit mozdult a piac a hír megjelenése óta (1 óra, eddig, 1 nap): SP500, Nasdaq, arany, DXY, WTI, Bitcoin és a hírben említett részvények. A számítás az elmúlt 14 nap híreire fut (5 perces árakból). Az eredmény csak a megnyitott hírben látszik (táblázat és gyertyagrafikon), a hírlistában nem, és az Alacsony híreknél nincs. A mérés 26 óráig frissül, utána végleges. Zárt piacnál a mező üres, és a mozgást nem biztos, hogy kizárólag az adott hír okozta.
- **Valós gyertyagrafikon:** a Közepes és Magas fontosságú híreknél, valamint a megjelent adattal frissített híreknél a hír körüli valós 5 perces árakból (−2 órától legfeljebb +24 óráig) gyertyagrafikon készül a hat eszközre és a hírben említett részvényekre.
- **Archívum:** az utolsó 14 nap hírei a `data/news.json` fájlban vannak, a régebbiek havi fájlokba kerülnek (`data/archive/ÉÉÉÉ-HH.json`), és határidő nélkül megmaradnak. Az oldal a régebbi napokat a naptárban rájuk kattintva tölti be. A `data/days.json` a naptár jelöléseihez vezeti a napi összesítőt. A korábban lefordított szövegeket nem fordítja újra.
- **Megtörtént esemény frissítése:** ha egy várt esemény (CPI, NFP, PPI, GDP, PCE, Fed-döntés) hivatalos adata megjelent, az előzetes hír frissül: megjelenik a „Megjelent" adat, és a hír alatt a tényleges piaci reakció (1 óra, eddig, 1 nap; 5 perces árakból, a megjelenés időpontjától). A reakció 26 óráig frissül, utána végleges. Az árfolyam-letöltés csak az utolsó 5 napra működik, ezért régebbi hírekhez nem készül utólag reakció.
- **CPI és NFP hírek** a valós historikus reakciókhoz kötődnek (a hír alatt megjelenik a „Valós historikus reakciók" rész).

## Gazdasági naptár (előre látható események)
A fontos amerikai makroadatok (Fed-döntés, CPI, NFP, **PPI**, PCE, GDP, kiskereskedelmi forgalom, heti munkanélküli-igénylések stb.) a megjelenésük előtt is látszanak a hírek között („Várható: …"), a saját napjukon, a Makro csoportban.
- **Honnan:** az `econ_calendar.py` a FRED ingyenes kiadási naptárából olvassa a következő 3 hét (és az elmúlt 2 hét) időpontjait (hétköznap esténként frissül, a FRED-kulcsot használja). A **Fed kamatdöntéseit** nem a FRED-ből, hanem a Fed hivatalos naptárából veszi (a 2026-os dátumok be vannak építve, a későbbi éveket a Fed oldaláról olvassa ki). Az időpontot magyar időre váltja.
- **Hihetőségi ellenőrzés:** minden eseménynél van egy felső korlát az időablakban hihető dátumok számára (pl. a CPI havonta egyszer jelenik meg). Ha a forrás ennél lényegesen többet ad (téves adat), az esemény kimarad, és a napló figyelmeztet. A naptárból kikerült, korábban téves hírek és naptári jelölések a következő futásnál eltűnnek.
- **Fontosság:** az `EVENTS` listában szerkeszthető (alapból Magas: Fed-döntés, CPI, NFP, PPI, PCE, GDP; Közepes: kiskereskedelem, munkanélküli-igénylések, JOLTS; Alacsony: ipari termelés, lakásépítés, Michigani bizalom).
- **Előzetes elemzések:** ha a sajtóban megjelent az eseményhez tartozó előzetes cikk (várakozások), a szkript a naptári hír alá fűzi „Sajtó előzetes" néven, és a külön előzetes hírt elrejti, így nincs ismétlődés.
- **Ha megjelent az adat:** a hír „Megjelent: …" címet kap, megjelenik a megjelent adat és a tényleges piaci reakció (CPI és NFP esetén a historikus statisztika is). Hivatalos eredményt automatikusan a BLS-csatornán (CPI, PPI, NFP) és a Fed-csatornán (kamatdöntés) talál; a többi esemény (pl. GDP, kiskereskedelem) a naptárban marad, az eredményt a forrásnál vagy a sajtócikkekben olvashatod.
- **Korlát:** konszenzus (várt érték) ingyenesen nincs, ezt csak a sajtó előzetesekből lehet látni, ha megjelennek. Ha a naplóban „nem találtam a FRED-ben" üzenet jelenik meg egy eseményre, annak a kiadásnak a neve megváltozott, szólj, és javítom.

## Historikus reakció-statisztika
A hírek alatt (és a „Várható: …" naptári híreknél előre) látszik, mit szokott csinálni a piac az adott típusú eseményre. Ez a `collect.py` napi futásából jön, az ingyenes FRED-adatból és az árfolyamokból.
- **Események:** CPI (fő- és maginfláció), NFP, PPI (fő- és maginfláció), kiskereskedelmi forgalom, PCE (fő- és maginfláció), GDP és a Fed kamatdöntései.
- **Csoportok:** a meglepetés szerint (alacsonyabb a vártnál / várt körüli / magasabb a vártnál). Konszenzus nélkül a meglepetés naiv becslés (az előző értékhez képest), ezt a táblázat alatt jelzi az oldal. A **Fed-döntésnél** a csoportot a célkamat változása adja (kamatcsökkentés / változatlan / kamatemelés), és a reakció a döntés napjának zárásától mért napi mozgás.
- **Mit mutat:** eszközönként és időablakonként az átlagot, a mediánt, az emelkedések arányát, a szórást és a mintaszámot, alatta a legutóbbi eseményeket.
- **Fontos:** a FRED-sorozatok azonosítói (pl. `PPIFES`, `RSAFS`, `PCEPILFE`) és a kamatdöntési dátumok a `collect.py` elején vannak. Ha egy sorozat azonosítója hibás vagy nem elérhető, az az esemény kimarad, és a napló figyelmeztet („Figyelem: … kimarad"), a többi nem. A kamatdöntési napok beépítettek (2015–2026), hibát szólj, és javítom.
- Az első futásnál a letöltés több percig is tarthat (több esemény), a további futások gyorsabbak a gyorsítótár miatt.

## Elemzői várakozások
Az oldal tetején a „Hírek / Elemzői várakozások" kapcsolóval érhető el.
- **Kiket követ:** a követett elemzők listája **be van építve** az `analysts.py`-ba (nagybankok, nagy alapkezelők: BlackRock, Vanguard, State Street, Fidelity, Invesco, T. Rowe Price, PIMCO, Schwab, Franklin Templeton, Amundi, Capital Group, Wellington, Bridgewater, Apollo, valamint néhány ismert stratéga), ezért nem függ a feltöltött `analysts_watchlist.json` fájltól. A fájl opcionális kiegészítés: új elemzőt a `name`, `org`, `aliases` megadásával vehetsz fel, azonos `id`-jű bejegyzéssel felülírhatsz egy beépítettet, a `disable` listával kikapcsolhatsz egyet. A személyek szerepkörét ellenőrizd, mert változhat.
- **Megjelenítés:** minden táblázatban (célárak, álláspontok, nyilatkozatok) a **4 legfrissebb adat** látszik, a többi az „Összes adat megtekintése" lenyitható részben, időrendben, a legfrissebb elöl. A „Követett elemzők" lenyitóban látszik, ki kapott adatot, és ki nem (hozzájuk Google Hírek keresőlink tartozik).
- **Nyilatkozatok:** ha egy elemző nevét tartalmazó cikkcím piaci kilátásról szól, de nincs benne konkrét szám vagy álláspont, külön „Nyilatkozatok" táblázatba kerül. Elemzőnként a 6 legfrissebb marad meg.
- **Honnan:** háromóránként a Google Hírek ingyenes RSS-éből, az utolsó 14 napra (`analysts.py`).
- **Mit olvas ki:** (1) számszerű várakozásokat (célárak) az S&P 500-ra, Nasdaqra, aranyra, Brent és WTI olajra, Bitcoinra és a dollárindexre, az időtávval (pl. 2026 év vége), ha a hírcímben szerepel; (2) **álláspontokat** (emelt súly / csökkentett súly / semleges, bullish / bearish) az amerikai részvényekre, aranyra, Bitcoinra, amerikai állampapírokra és a dollárra. Utóbbi főleg a nagy alapkezelőknél jellemző, mert ők ritkábban adnak konkrét célárat.
- **Ismétlődések:** ugyanaz az elemző ugyanarra az eszközre és időtávra egyetlen sorban szerepel, akárhány cikk írja le. Ha egy célár időtáv nélkül és időtávval is megjelenik ugyanazzal az értékkel (±0,5%), egyesül. Az oldal a korábban mentett adatból is kiszűri az ilyen duplikátumokat.
- **Fordítás:** a címek ingyenes gépi fordítással (Google, hiba esetén MyMemory) magyarra fordítódnak, a fordítás hibája nem állítja meg a futást. Az eredeti cím a forráslink fölé víve olvasható.
- **Változáskövetés:** elemző + eszköz + időtáv szerint tárolja az aktuális várakozást. Ha valaki másik értéket mond, az előzőt megőrzi, rögzíti a változás napját, és az oldalon a „Legutóbbi változások" listában és a táblázatban „Frissült" jelzéssel megjelenik (előző → új érték, százalékos eltérés, forráslink). A régebbi állítások nem írják felül az újabbat.
- **Téves hozzárendelés kiszűrése:** ha ugyanaz a cikk ugyanazt az értéket több elemzőnek is betenné, de csak az egyik neve szerepel a címben, a többiektől a szkript eltávolítja (a kivonatban futólag említett elemzőt tévesen rendelné hozzá).
- **Összesítés:** eszközönként és időtávonként a medián és a tartomány, és ha van utolsó ár (SP500, arany, Bitcoin, WTI), a medián eltérése tőle.
- **Korlát (fontos):** a kinyerés szabályalapú, csak a hírcímekre és kivonatokra támaszkodik, ezért téves lehet (rossz szám, rossz időtáv, félreértett mondat). Ezért minden sor alatt látszik az eredeti cím és a forráslink. Csak azt rögzíti, ami konkrét számként szerepel a címben vagy a kivonatban és az elemző neve ugyanabban a mondatban van.

## Mi nincs benne (még)
- Előzetes hatásbecslés és háromrészes (Mi történt / Miért fontos / Mire figyelj) elemzés az automatikus hírekhez. Ehhez AI-elemzés kellene, jelenleg nincs bekapcsolva.
- Mintahírek nincsenek: az oldal csak a valós, gyűjtött híreket mutatja. Ahol nincs hír, ott „Nincs jelentős hír" áll.
