var A=["SP500","Nasdaq","Arany","DXY","WTI","BTC"],TF=1,DAY=0,CUR=0,AS=0,SS=0,LA=-1,EV=1,SCN="in_line",REAL=null,RMSG="",AUTO=false,TN=["1 óra","1 nap","1 hét"],RK=["","Alacsony","Közepes","Magas"],$=function(x){return document.getElementById(x)};
var B=[
{d:0,rk:3,src:["https://www.bls.gov/cpi/","BLS – Consumer Price Index","angol"],t:"Makro",time:"14:30",title:"USA-infláció (CPI): 0,2 ponttal a várt felett",
sum:"A fogyasztói árindex éves üteme a konszenzusnál magasabb, a maginfláció is gyorsult. A piac a kamatcsökkentések későbbre tolódására árazhat.",
imp:[-0.6,-0.9,-0.5,0.4,0.2,-1.4],conf:"Közepes – 14 hasonló eset",
st:[["NVDA",-1.3,"növekedési részvény, kamatérzékeny"],["TSLA",-1.8,"kamatérzékeny"],["JPM",0.5,"magasabb kamat a banknak kedvez"],["HD",-0.9,"lakáspiaci kitettség"]],
hd:["Surprise","SP500","Nasdaq","Arany","DXY"],
h:[["2022. jún.","+0,1",-2.9,-3.5,-2.7,1.2],["2022. szept.","+0,2",-4.3,-5.2,-3.1,1.5],["2023. ápr.","0,0",1.0,1.1,0.4,-0.6],["2024. jan.","+0,1",-1.4,-1.2,-0.8,0.8]],
hn:"Illusztratív minta. Ugyanaz a surprise más rezsimben (2022 vs. 2024) eltérően hatott."},
{d:0,rk:2,t:"Vállalati",src:["https://investor.nvidia.com/","NVIDIA Investor Relations","angol"],time:"22:05",title:"NVIDIA gyorsjelentés: bevétel a vártnál magasabb, óvatos kilátás",
sum:"Az adatközpont-szegmens bevétele túlszárnyalta a várakozást, de a következő negyedéves útmutatás csak a konszenzus körül van.",
imp:[0.3,0.7,0.0,0.0,0.0,0.4],conf:"Közepes – 12 hasonló jelentés",
st:[["NVDA",3.5,"közvetlen: jelentő cég"],["AMD",1.6,"versenytárs, AI-chip"],["TSM",1.4,"gyártó"],["SMCI",2.2,"szerverszállító"]],
hd:["Surprise","NVDA","Nasdaq","SP500","AMD"],
h:[["2023. máj.","+12%",24.4,1.7,1.0,9.1],["2024. febr.","+8%",16.4,2.9,2.1,3.2],["2024. aug.","+4%",-6.4,-1.0,-0.8,-3.5],["2025. febr.","+3%",-8.5,-2.8,-1.6,-5.0]],
hn:"Illusztratív minta. A bevételi surprise mellett az útmutatás gyakran fontosabb."},
{d:0,rk:2,t:"Geopolitika",src:["https://www.opec.org/","OPEC hivatalos oldala","angol"],time:"08:15",title:"OPEC+ meglepetésszerű kitermelés-csökkentést jelentett be",
sum:"A kínálatszűkítés felfelé nyomhatja az olajárat, ami az inflációs várakozásokon keresztül a kamatokra és a dollárra is hat.",
imp:[-0.2,-0.3,0.2,0.3,3.1,0.0],conf:"Alacsony – 5 hasonló eset",
st:[["XOM",1.8,"kitermelő"],["OXY",2.9,"magas olajérzékenység"],["DAL",-2.1,"üzemanyagköltség"],["CVX",1.5,"kitermelő"]],
hd:["Esemény","WTI","SP500","DXY","Arany"],
h:[["2023. ápr.","–",6.3,-0.4,0.3,0.4],["2023. okt.","–",1.1,0.2,0.1,0.3],["2022. okt.","–",1.9,-0.1,0.4,-0.3]],
hn:"Kevés a minta, a hasonlóság gyenge. Óvatosan kezelendő."},
{d:0,rk:1,src:["https://farside.co.uk/btc/","Farside – Bitcoin ETF flows","angol"],t:"Kripto",time:"09:40",title:"Bitcoin-ETF-ekbe rekord nettó beáramlás egyetlen nap alatt",
sum:"Az amerikai spot Bitcoin-ETF-ek napi nettó beáramlása a korábbi csúcs fölé ment. A kereslet erősödését jelezheti, de a rövid távú hatás gyakran gyorsan kifullad.",
imp:[0.1,0.3,-0.1,-0.1,0.0,2.8],conf:"Közepes – 9 hasonló nap",
st:[["COIN",4.5,"tőzsdei kriptoplatform"],["MSTR",5.8,"BTC-tartalék, nagy tőkeáttétel"],["MARA",6.0,"bányász"],["HOOD",2.0,"kriptokereskedés"]],
hd:["Beáramlás","BTC","Nasdaq","COIN","MSTR"],
h:[["2024. márc.","+1,0 Mrd$",3.2,0.5,8.1,10.4],["2024. nov.","+1,1 Mrd$",4.0,0.9,9.5,12.2],["2025. jan.","+0,9 Mrd$",-1.5,-0.3,-3.0,-4.1]],
hn:"Illusztratív minta. A beáramlás ritkán hat egyedül, a tágabb kockázati hangulat is számít."}];
B.forEach(function(b){b.d=-999});
function cl(b,o,f){var x=JSON.parse(JSON.stringify(b));for(var k in o)x[k]=o[k];if(f){x.imp=x.imp.map(function(v){return Math.round(v*f*10)/10});x.st=x.st.map(function(s){return [s[0],Math.round(s[1]*f*10)/10,s[2]]})}x.hn="Illusztratív minta, a táblázat sablon adat.";return x}
var BO=Math.round((new Date(2026,11,9)-(function(){var t=new Date();t.setHours(0,0,0,0);return t})())/864e5);
var FED="https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm",BLS=["https://www.bls.gov/cpi/","BLS – Consumer Price Index","angol"];
var N=[
cl(B[0],{d:BO,rk:3,time:"20:00",title:"Fed kamatdöntés: 25 bázispontos emelés várható, 20:30-kor Warsh sajtótájékoztatója",
sum:"A Fed (FOMC) kétnapos ülése ma ér véget: a döntést 20:00-kor (magyar idő) hirdetik ki, 20:30-kor pedig Kevin Warsh elnök sajtótájékoztatót tart. A Reuters felmérésében megkérdezett közgazdászok mindegyike 25 bázispontos kamatemelést vár.§Mivel az emelés beárazott, nem maga a döntés, hanem a kommunikáció mozgatja a piacot. Ha a Fed további, 2027-es emeléseket jelez, az erősítheti a dollárt és a hozamokat, ami jellemzően nyomja a részvényeket (főleg a kamatérzékeny, növekedési Nasdaq-részvényeket), az aranyat és a Bitcoint.§A döntés szövegét és a sajtótájékoztatót: milyen a döntés egyhangúsága, és mit mutat az új előrejelzés a kamatpályáról és az inflációról. Holnap 14:30-kor jön a novemberi CPI, ami tovább alakíthatja a várakozásokat.",
src:[FED,"Federal Reserve – FOMC","angol"],conf:"Közepes – a döntés beárazott",imp:[-0.4,-0.6,-0.4,0.3,0.1,-1.2],
st:[["JPM",0.6,"magasabb kamat a banknak kedvez"],["TSLA",-1.5,"kamatérzékeny"],["NVDA",-1.0,"növekedési részvény"],["HD",-0.9,"lakáspiaci kitettség"]],
hd:["Döntés","SP500","Nasdaq","Arany","DXY"],h:[["2022. szept.","+75 bp",-1.7,-1.8,-0.4,0.6],["2023. júl.","+25 bp",0.0,-0.4,0.3,0.1],["2024. szept.","−50 bp",-0.3,-0.5,1.0,-0.3]]}),
cl(B[1],{d:BO,rk:2,time:"napközben",title:"NVIDIA: lejár a 10-Q benyújtásának meghosszabbított határideje",
sum:"Az NVIDIA elhalasztotta a negyedéves jelentése (10-Q) benyújtását, a meghosszabbított határidő ma jár le. A cég közölte, hogy a vezérigazgató, Jensen Huang és egy volt vezető magatartása lényeges hiányosságokat mutat a pénzügyi beszámolás belső kontrolljában. A részvény két nap alatt erősen esett, hétfőn 5,7%-ot, 130,87 dollárra.§Az NVIDIA az AI-trend legfontosabb mérőeszköze. A késedelem és a belső kontroll kérdései bizalmi kockázatot jelentenek, ami az egész AI-részvény-szektort és a Nasdaq-100-at is lehúzhatja, főleg ha a jelentés újabb problémát tár fel.§Hogy benyújtja-e a cég ma a 10-Q-t, és mit tartalmaz (újrakönyvelés, könyvvizsgálói megjegyzés). Holnap Huang zárt meghallgatáson jelenik meg a képviselőházban, ami újabb hírfolyamot hozhat.",
src:["https://investor.nvidia.com/","NVIDIA Investor Relations","angol"],conf:"Közepes – egyedi eset",imp:[-0.3,-0.6,0.0,0.0,0.0,-0.3],
st:[["NVDA",-3.0,"közvetlen: késedelmes beszámoló"],["AMD",-1.2,"AI-chip versenytárs"],["TSM",-1.0,"gyártó"],["SMCI",-2.0,"szerverszállító"]]}),
cl(B[1],{d:BO,rk:2,time:"nyitás",title:"Tesla–SpaceX: megszakadt az egyesülési tárgyalás, a Tesla hétfőn 10%-ot esett",
sum:"A Tesla és a SpaceX nem tudott megegyezni az árazásban és más feltételekben, ezért megszakadt a lehetséges egyesülésről szóló tárgyalás. A Tesla hétfőn 10,4%-ot esett és 368,08 dolláron zárt, a SpaceX részvénye 2,9%-ot esett.§A Tesla árfolyama az egyesülés reményében korábban emelkedett (december 1-jén 424,46 dolláron zárt), így a megállapodás elmaradása kiárazta az erre épülő felárat. Az eset a Nasdaq-100 egyik legnagyobb súlyú tagját érinti, ezért az index mozgására is hat.§Kapkodó vételt vagy további eladást a nyitáskor, valamint azt, hogy újraindulnak-e a tárgyalások: a bejelentés nem mondta ki, hogy véglegesen lezárultak-e.",
src:["https://investor.tesla.com/","Tesla Investor Relations","angol"],conf:"Alacsony – egyedi eset",imp:[-0.1,-0.2,0.0,0.0,0.0,0.0],
st:[["TSLA",-2.0,"közvetlen: a tárgyalás megszakadt"],["RIVN",-0.8,"EV-versenytárs"],["F",-0.4,"autógyártó"],["ALB",-0.7,"lítiumszállító"]],hd:["Surprise","TSLA","Nasdaq","SP500","RIVN"]}),
cl(B[2],{d:BO,rk:2,time:"09:15",title:"Hormuzi-szoros és olajár: a Brent 90 dollár körül ingadozik",
sum:"Az olajpiac továbbra is a Közel-Keleten zajló háború és a Hormuzi-szoroson át vezető hajózás elleni támadások hírei szerint mozog. A Brent hétfőn 1,9%-ot esve 89,89 dollárra gyengült, a WTI januári határidős szerződése 81,59 dolláron zárt.§A szoroson át halad a világ olajszállításának jelentős része, ezért egy zavar azonnal felfelé hajtja az árat. A magas olajár az inflációs várakozásokon keresztül a kamatpályára és a dollárra is hat, az olajtársaságok részvényeinek kedvez, a légitársaságoknak árt.§Újabb támadásokat vagy diplomáciai fejleményeket (tűzszünet, tárgyalások), valamint a mai amerikai olajkészlet-adatot.",
src:["https://www.eia.gov/todayinenergy/","EIA – Today in Energy","angol"],conf:"Alacsony – kevés hasonló eset",imp:[-0.2,-0.3,0.2,0.3,1.5,0.0]}),
cl(B[3],{d:BO,rk:2,time:"10:30",title:"Bitcoin a Fed-döntés előtt: extrém félelem a kriptopiacon",
sum:"A Bitcoin a decemberi zuhanás után 46–48 ezer dollár körül jár, jóval a 2025-ös, 126 ezer dollár feletti csúcs alatt. A kriptopiaci félelemindex extrém félelmet mutat, a spot Bitcoin-ETF-ekből hosszú kiáramlási sorozat volt, és erősödtek a kvantumszámítógépek kockázatáról szóló aggodalmak.§A Bitcoin kockázatos eszköz: az emelkedő kamatok és az erős dollár (DXY 105 felett) jellemzően nyomják, a Bitcoinhoz kötődő részvények (MSTR, COIN, MARA) pedig felerősítve követik a mozgását.§A Fed hangnemét ma este, az ETF-ek napi tőkeáramlási adatait, és azt, hogy megtartja-e a hónap eleji, 41 ezer dollár környéki mélypont feletti szintet.",
src:["https://alternative.me/crypto/fear-and-greed-index/","Crypto Fear & Greed Index","angol"],conf:"Közepes – 9 hasonló nap",imp:[-0.2,-0.4,-0.1,0.1,0.0,-2.5],
st:[["COIN",-3.5,"tőzsdei kriptoplatform"],["MSTR",-4.5,"BTC-tartalék, nagy tőkeáttétel"],["MARA",-4.0,"bányász"],["HOOD",-2.0,"kriptokereskedés"]]}),
cl(B[1],{d:BO,rk:2,t:"AI",time:"15:00",title:"AI-részvények eladása: a SOX hétfőn közel 4%-ot esett",
sum:"Hétfőn az AI-részvények eladása folytatódott: a Philadelphiai Félvezető-index (SOX) közel 4%-ot, a Nasdaq-100 1,6–1,7%-ot esett. Az NVIDIA 5,7%-ot, a Micron 6,8%-ot, a TSMC amerikai részvénye 4,9%-ot veszített.§Az AI-szektor adja a Nasdaq és az S&P 500 súlyának jelentős részét, ezért az itteni esés az egész indexet lehúzza. A mozgás az NVIDIA jelentésének késése, az AI-növekedéssel kapcsolatos aggodalmak és a kamatemelési félelmek együttes hatása.§Stabilizálódik-e a félvezető-index, vagy folytatódik az eladás. Fontos jel lesz az NVIDIA 10-Q-ja és a Fed-döntés utáni reakció.",
src:["https://www.nasdaq.com/market-activity/index/sox","Nasdaq – SOX index","angol"],conf:"Közepes – 12 hasonló nap",imp:[-0.3,-0.6,0.0,0.0,0.0,-0.4],
st:[["NVDA",-1.5,"AI-chip vezető"],["AVGO",-1.0,"AI-chip"],["TSM",-1.0,"gyártó"],["AMD",-1.3,"AI-chip"]],hd:["Surprise","NVDA","Nasdaq","SP500","AMD"]}),
cl(B[1],{d:BO,rk:1,t:"AI",time:"16:00",title:"CoreWeave: a Jane Street 60 dolláros áron vásárol 3 milliárd dollárnyi részvényt",
sum:"A Jane Street 3 milliárd dolláros részvényvásárlási megállapodást kötött a CoreWeave-vel 60 dolláros áron. A részvény hétfőn 5,7%-ot esve 45,23 dolláron zárt, vagyis a megállapodás szerinti ár 32,7%-kal a piaci ár fölött van.§A CoreWeave az AI-adatközponti kapacitás egyik jelzőrészvénye: az árfolyam megmutatja, mennyit hajlandó fizetni a piac az AI-infrastruktúráért. A nagy intézményi vásárlás bizalmat jelez, de a piaci ár a megállapodási ár alatt van.§A részvény alakulását a Fed-döntés után, és azt, hogy az AI-infrastruktúra-részvények (NVDA, MU, AMD) stabilizálódnak-e.",
src:["https://www.coreweave.com/","CoreWeave","angol"],conf:"Alacsony – egyedi eset",imp:[-0.1,-0.2,0.0,0.0,0.0,0.0],
st:[["CRWV",-2.0,"közvetlen: AI-felhő"],["NVDA",-0.8,"AI-chip szállító"],["SMCI",-1.0,"szerverszállító"],["ORCL",-0.6,"felhős versenytárs"]],hd:["Surprise","CRWV","Nasdaq","SP500","NVDA"]}),
cl(B[1],{d:BO,rk:2,t:"AI",time:"16:30",title:"Micron: a Bernstein 760 dollárra vágta a célárat a DRAM-árcsúcs miatt",
sum:"A Bernstein a Micron célárát 760 dollárra csökkentette, mert szerinte a DRAM-árak elérték a csúcsukat. A részvény hétfőn 6,8%-ot esve 677,49 dolláron zárt.§A memóriachip-árak ciklikusak: ha a DRAM-ár a csúcson van, a következő negyedévek bevétel- és árrésnövekedési várakozásai romolhatnak. A Micron az AI-szerverek HBM-memóriaigényének egyik fő haszonélvezője, ezért esése az AI-lánc többi tagjára is hat.§A memóriaárak (DRAM, HBM) alakulását és a Micron következő gyorsjelentését (a dátum még tájékoztató).",
src:["https://investors.micron.com/","Micron Investor Relations","angol"],conf:"Közepes – egyedi eset",imp:[-0.1,-0.3,0.0,0.0,0.0,-0.2],
st:[["MU",-2.0,"közvetlen: célárvágás"],["WDC",-1.0,"tárhely"],["NVDA",-0.5,"HBM-megrendelő"],["AMAT",-0.8,"gyártóeszköz"]],hd:["Surprise","MU","Nasdaq","SP500","WDC"]}),
cl(B[0],{d:BO,rk:2,t:"Egyéb",time:"napközben",title:"Az amerikai 10 éves hozam 5% körül",
sum:"Az amerikai 10 éves állampapír hozama 5% körül jár: hétfőn 5,01% volt. A magas szintet az inflációs és kamatemelési várakozások tartják fenn.§A hozam a részvények diszkontrátájaként működik: minél magasabb, annál kevésbé értékesek a távoli jövőbeli nyereségek, ezért különösen a növekedési részvényeket és a lakás-, ingatlanszektort nyomja. A bankoknak ugyanakkor a magasabb kamatkörnyezet kedvezhet.§A Fed-döntés és a holnapi CPI után a hozam elmozdulását: tartósan 5% feletti szint további nyomást jelenthet a Nasdaqra.",
src:["https://home.treasury.gov/resource-center/data-chart-center/interest-rates/","U.S. Treasury – hozamok","angol"],conf:"Közepes – 14 hasonló eset",imp:[-0.4,-0.6,-0.3,0.3,0.0,-0.8],
st:[["LEN",-1.5,"lakásépítő"],["O",-1.2,"kamatérzékeny ingatlan"],["TLT",-0.8,"hosszú kötvény-ETF"],["SCHW",0.5,"kamatbevétel"]]}),
cl(B[0],{d:BO,rk:1,t:"Egyéb",time:"napközben",title:"Erős dollár: a DXY 105 fölött, 2025 márciusa óta a legmagasabb",
sum:"A dollárindex (DXY) 105 fölé emelkedett, 2025 márciusa óta a legmagasabb szintre. A múlt pénteki gyenge foglalkoztatási adat sem fékezte az emelkedést.§Az erős dollár megdrágítja az árut a más devizával fizetőknek, ezért jellemzően nyomja az aranyat, az olajat és a kriptót, valamint a külföldi bevétellel rendelkező amerikai nagyvállalatok eredményét.§A Fed hangnemét és a holnapi CPI-t: lágyabb inflációs adat esetén a dollár visszaeshet, ami az arany és a kripto számára enyhülést hozhat.",
src:["https://fred.stlouisfed.org/series/DTWEXBGS","FRED – Dollar Index (broad)","angol"],conf:"Közepes – 10 hasonló eset",imp:[-0.3,-0.4,-0.6,0.5,-0.3,-0.8],
st:[["NEM",-1.0,"aranybányász"],["CAT",-0.6,"export-kitettség"],["KO",-0.5,"külföldi bevétel"],["EEM",-0.7,"feltörekvő piaci ETF"]]}),
cl(B[0],{d:BO+1,rk:3,time:"14:30",title:"USA-infláció (CPI), november: a főindex nagyjából változatlan, a maginfláció +0,3% várható",
sum:"A novemberi fogyasztói árindexet 14:30-kor (magyar idő) teszi közzé a BLS, 18 órával a Fed-döntés után. A konszenzus a főindexre nagyjából 0,0 és −0,1% közötti havi változást vár a benzinárak miatt, a maginflációra +0,3%-ot. Az októberi főindex (+0,4%) tíz bázisponttal a vártnál magasabb volt.§A CPI azt mutatja, mennyire lassul az infláció, ezért közvetlenül alakítja a Fed további lépéseiről szóló várakozásokat. A vártnál magasabb értékre jellemző reakció a dollár és a hozamok emelkedése, a részvények és az arany esése, a vártnál alacsonyabbra a fordítottja.§A maginflációt (főleg a lakhatási és szolgáltatási tételeket) és a főindex eltérését a konszenzustól: már 0,1 százalékpontos meglepetés is jelentős mozgást okozhat.",
src:BLS,conf:"Közepes – 14 hasonló eset",evs:["CPI_HEADLINE","CPI_CORE"]}),
cl(B[0],{d:BO+1,rk:1,time:"14:30",title:"Heti munkanélküli-segélykérelmek: 190 ezer várható (előző: 181 ezer)",
sum:"A munkanélküli-segélyért első alkalommal jelentkezők heti száma a konszenzus szerint 190 ezer lehet, az előző héten 181 ezer volt. A mutató a munkaerőpiac állapotát jelzi: alacsony szám a kamatemelési várakozásokat támogatja, gyengébb szám enyhítheti azokat. A CPI-hoz képest általában kisebb hatású, de ugyanabban az időpontban jön, ezért a két adat együtt mozgathatja a piacot.",
src:["https://www.dol.gov/","U.S. Department of Labor","angol"],conf:"Alacsony – minta"},.3),
cl(B[3],{d:BO+1,rk:1,time:"15:00",title:"Ethereum-fejlesztői hívás (193. konszenzusréteg-találkozó)",
sum:"Az Ethereum fejlesztői a protokollfrissítések műszaki részleteit egyeztetik. Az ilyen találkozók általában nem mozgatják az árfolyamot, de az ütemterv módosítása az ETH és a kapcsolódó kriptorészvények hangulatára hathat. Rövid távon a Fed-döntés és a CPI sokkal erősebben számít.",
src:["https://github.com/ethereum/pm","Ethereum Project Management","angol"],conf:"Alacsony – minta",imp:[0.0,0.1,0.0,0.0,0.0,0.3],
st:[["COIN",0.5,"tőzsdei kriptoplatform"],["HOOD",0.3,"kriptokereskedés"],["MARA",0.2,"bányász"],["MSTR",0.2,"BTC-tartalék"]]}),
cl(B[1],{d:BO+1,rk:2,t:"AI",time:"napközben",title:"Jensen Huang zárt meghallgatáson a képviselőház hírszerzési bizottsága előtt",
sum:"Az NVIDIA vezérigazgatója, Jensen Huang december 10-én zárt meghallgatáson jelenik meg az amerikai képviselőház hírszerzési bizottsága előtt, miután az amerikai törvényhozók az előző héten vizsgálták a céget.§A meghallgatás az NVIDIA belső kontroll-problémái és a szabályozói kockázat miatt fontos. Kedvezőtlen hírek esetén az AI-részvények újabb nyomás alá kerülhetnek, nyugtató válaszok viszont enyhíthetik a bizonytalanságot.§A meghallgatás után kiszivárgó információkat (a meghallgatás zárt), valamint azt, hogy a cég benyújtotta-e a 10-Q-t.",
src:["https://intelligence.house.gov/","House Permanent Select Committee on Intelligence","angol"],conf:"Alacsony – egyedi eset",imp:[-0.1,-0.3,0.0,0.0,0.0,-0.1],
st:[["NVDA",-2.0,"közvetlen: meghallgatás"],["AMD",-0.8,"AI-chip versenytárs"],["TSM",-0.6,"gyártó"],["SMCI",-1.2,"szerverszállító"]]}),
cl(B[0],{d:BO+6,rk:2,time:"14:30",title:"Termelői árindex (PPI), november",sum:"A termelői árindex a termelői szintű inflációt méri, és gyakran előrejelzi a fogyasztói árak későbbi alakulását. A CPI után ez a következő inflációs mutató, ezért a Fed-várakozásokra is hat, de általában gyengébben, mint a CPI. A magas érték a hozamokat és a dollárt emelheti, a részvényeket nyomhatja.",src:["https://www.bls.gov/ppi/","BLS – Producer Price Index","angol"],conf:"Közepes – minta"},.5),
cl(B[1],{d:BO+8,rk:2,time:"22:05",title:"Micron gyorsjelentés (MU), a dátum tájékoztató jellegű",sum:"A Micron negyedéves jelentése megmutatja, mekkora az AI-szerverek memóriaigénye, és hogyan alakulnak a memóriaárak. Mivel a részvény az utóbbi napokban esett, a jelentés és különösen a következő negyedéves kilátás erős reakciót válthat ki. A reakció a Nasdaq és az AI-lánc többi tagja (NVDA, AMD, WDC) felé is átgyűrűzhet.",src:["https://investors.micron.com/","Micron Investor Relations","angol"],conf:"Közepes – minta",st:[["MU",3.0,"közvetlen: jelentő cég"],["WDC",1.5,"memória és tárhely"],["NVDA",0.8,"HBM-kereslet"],["AMAT",1.0,"gyártóeszköz"]],hd:["Surprise","MU","Nasdaq","SP500","WDC"]}),
cl(B[0],{d:BO+14,rk:1,time:"14:30",title:"GDP, végleges adat (dátum tájékoztató)",sum:"A gazdasági növekedés végleges adata a korábbi becslések felülvizsgálata. Ritkán mozgatja a piacot nagyot, mert a nagy részét már ismerik a befektetők. Akkor számít, ha a felülvizsgálat jelentősen eltér a korábbitól, és ezzel a recesszió- vagy kamatvárakozásokat változtatja meg.",src:["https://www.bea.gov/data/gdp/gross-domestic-product","BEA – GDP","angol"],conf:"Alacsony – minta"},.4)
];
var TY=["Makro","Vállalati","Geopolitika","Kripto","AI"],BI={"Makro":0,"Vállalati":1,"Geopolitika":2,"Kripto":3,"AI":1},TM={"Makro":"14:30","Vállalati":"16:30","Geopolitika":"09:15","Kripto":"10:30","AI":"15:00","Egyéb":"17:00"},DONE={};
var PL={
"Makro":[["Személyes fogyasztási kiadások (PCE) árindexe","A PCE a Fed által preferált inflációs mutató, ezért a kamatpálya-várakozások egyik legfontosabb bemenete. A vártnál magasabb érték a hozamokat és a dollárt emelheti, a részvényeket nyomhatja, a vártnál alacsonyabb a fordítottját hozhatja.",["https://www.bea.gov/data/personal-consumption-expenditures-price-index","BEA – PCE árindex","angol"],.5],
["ISM feldolgozóipari PMI","Az ISM-index az ipari hangulatot méri: 50 felett bővülést, alatta zsugorodást jelez. Gyenge érték növekedési aggodalmat kelt, ami a hozamokat csökkentheti, de a ciklikus részvényeket nyomhatja.",["https://www.ismworld.org/","ISM","angol"],.3],
["Lakásépítési engedélyek és építkezések","A lakásépítés a kamatérzékeny gazdasági ágak egyik jelzője. A magas kamatok általában visszafogják, ezért a váratlanul erős adat a kamatemelési félelmeket erősítheti, a lakásépítő részvényeknek viszont kedvezhet.",["https://www.census.gov/construction/nrc/index.html","U.S. Census Bureau – Új lakásépítések","angol"],.3],
["Ipari termelés és kapacitáskihasználtság","Az ipari termelés a reálgazdaság lendületét mutatja. Az erős adat a gazdasági növekedést támasztja alá, de az inflációs nyomás miatt a kamatvárakozásokat is növelheti.",["https://www.federalreserve.gov/","Federal Reserve","angol"],.3]],
"Vállalati":[["Tesla negyedéves szállítási adat a vártnál gyengébb","A szállítási szám a Tesla bevételi és árrés-várakozásainak fontos előjele. A gyenge adat a részvényre és az EV-szektorra is nyomást gyakorol, a vártnál jobb adat gyors felpattanást hozhat.",["https://investor.tesla.com/","Tesla Investor Relations","angol"],.5,[["TSLA",-3.2,"közvetlen: érintett cég"],["RIVN",-1.4,"EV-versenytárs"],["F",-0.6,"autógyártó"],["ALB",-1.1,"lítiumszállító"]]],
["Apple gyorsjelentés: a szolgáltatások bevétele rekord","A szolgáltatási üzletág (App Store, felhő, előfizetések) magasabb árrésű, mint a hardver, ezért erőssége ellensúlyozhatja a készülékeladások lassulását. A piacot a következő negyedéves kilátás mozgatja leginkább.",["https://investor.apple.com/","Apple Investor Relations","angol"],.5,[["AAPL",2.4,"közvetlen: jelentő cég"],["QCOM",0.8,"beszállító"],["TSM",0.6,"gyártó"],["SWKS",1.0,"beszállító"]]],
["Microsoft: a felhős bevétel növekedése gyorsult","Az Azure-növekedés az AI-kiadások megtérülésének egyik fő mércéje. A gyorsuló növekedés megerősíti az AI-beruházások jogosságát, ami a felhős versenytársakra és a chipgyártókra is kedvezően hat.",["https://www.microsoft.com/en-us/investor","Microsoft Investor Relations","angol"],.5,[["MSFT",2.1,"közvetlen: jelentő cég"],["AMZN",0.9,"felhős versenytárs"],["GOOGL",0.8,"felhős versenytárs"],["ORCL",1.1,"felhős versenytárs"]]],
["JPMorgan gyorsjelentés: a kamatbevétel a vártnál erősebb","A banki eredmények a kamatpálya és a hitelkereslet jelzői. Az erős kamatbevétel a magas kamatkörnyezet előnyét mutatja, de a hitelminőségi céltartalékok alakulása is számít.",["https://www.jpmorganchase.com/ir","JPMorgan Chase Investor Relations","angol"],.4,[["JPM",2.2,"közvetlen: jelentő cég"],["BAC",1.2,"banki versenytárs"],["GS",1.0,"befektetési bank"],["C",0.9,"banki versenytárs"]]]],
"Geopolitika":[["Közel-keleti feszültség fokozódik","A szállítási útvonalak kockázata az olajárat és a kockázatkerülést is növeli. Ilyenkor jellemzően az olaj és az arany emelkedik, a részvények gyengülnek, az energiaszektor viszont erősödhet.",["https://www.reuters.com/world/middle-east/","Reuters – Közel-Kelet","angol"],.8],
["Új szankciócsomag az orosz olajexport ellen","A szankciók szűkíthetik az olajkínálatot, ami felfelé nyomja az árat. A hatás attól függ, mennyire kerülhető meg a szankció és mennyire reagálnak az OPEC+ országok.",["https://home.treasury.gov/policy-issues/financial-sanctions","U.S. Treasury – szankciók","angol"],.6],
["Hormuzi-szoros: korlátozott tankerforgalom","A szoroson át halad a világ olajszállításának jelentős része, ezért a forgalom korlátozása azonnal az árakban jelenik meg. A hosszabb zavar inflációs kockázatot is jelent.",["https://www.eia.gov/todayinenergy/","EIA – Today in Energy","angol"],.9],
["Líbiai olajkitermelés kiesése","A kitermelés kiesése rövid távon szűkítheti a kínálatot. A hatás általában kisebb és rövidebb, ha a nagy termelők tartalékkapacitása elegendő.",["https://www.eia.gov/","EIA","angol"],.5]],
"Kripto":[["Ethereum-ETF-ekből nettó kiáramlás","A kiáramlás azt jelzi, hogy az intézményi befektetők csökkentik a kitettségüket, ami a kripto-szektor hangulatát gyengítheti. A hatás gyakran átterjed a Bitcoinra és a kriptorészvényekre is.",["https://farside.co.uk/eth/","Farside – Ethereum ETF flows","angol"],-.6],
["Nagy tárcamozgás a Bitcoin-hálózaton","A nagy, régóta inaktív tárcák mozgása eladási félelmet kelthet. A rövid távú hatás a volatilitás növekedése, de a valódi eladás nem mindig következik.",["https://www.blockchain.com/explorer","Blockchain.com Explorer","angol"],.3],
["Bitcoin-bányászati hash rate rekordon","A rekord hash rate a hálózat biztonságának erősödését mutatja. A bányászrészvényekre kettős hatású: a verseny nő, a hálózat iránti bizalom viszont erősödik.",["https://www.blockchain.com/explorer/charts/hash-rate","Blockchain.com – Hash rate","angol"],.3],
["Stablecoin-szabályozási javaslat a Kongresszusban","A szabályozás iránya a kriptoplatformok és a stablecoin-kibocsátók működését érinti. A szigorúbb szabályok rövid távon nyomást helyezhetnek a szektorra.",["https://www.congress.gov/","Congress.gov","angol"],-.5]],
"AI":[["Hyperscaler AI-beruházási terv emelése","A nagy felhőszolgáltatók beruházási terve az AI-lánc bevételét határozza meg: a magasabb terv a chipgyártóknak és a hálózati szállítóknak kedvez. A piac azt figyeli, megtérülnek-e ezek a kiadások.",["https://www.microsoft.com/en-us/investor","Microsoft Investor Relations","angol"],.5,[["NVDA",1.5,"AI-chip vezető"],["MSFT",1.2,"felhős hyperscaler"],["AVGO",1.0,"AI-hálózati chip"],["ANET",0.9,"adatközponti hálózat"]]],
["Új vezető AI-modell kiadása","Egy új, jelentősen jobb AI-modell a versenyt újraosztja: a kibocsátó és a felhős partnerei nyerhetnek, a lemaradó versenytársak árfolyama gyengülhet.",["https://blog.google/technology/ai/","Google – AI","angol"],.4,[["GOOGL",0.9,"modellkibocsátó"],["MSFT",0.7,"felhős partner"],["META",0.8,"AI-versenytárs"],["NVDA",0.6,"AI-chip szállító"]]],
["AI-adatközpontok áramigénye: új energiaszerződés","Az AI-adatközpontok áramigénye gyorsan nő, ami az áramtermelők és az infrastruktúra-szállítók számára új keresletet jelent. A hír az AI-beruházások valós fizikai korlátait is mutatja.",["https://www.eia.gov/todayinenergy/","EIA – Today in Energy","angol"],.4,[["VST",2.0,"áramtermelő"],["CEG",1.8,"atomenergia"],["VRT",1.2,"adatközponti hűtés"],["ETN",0.9,"elektromos berendezés"]]],
["AI-szoftverek monetizációja: vállalati előfizetések","A vállalati AI-előfizetések bevétele azt mutatja, mennyire válik pénzzé az AI a szoftvercégeknél. Az erős adat a szoftverszektort támogatja, a gyenge az AI-buborék-aggodalmat erősíti.",["https://investor.salesforce.com/","Salesforce Investor Relations","angol"],.4,[["CRM",1.0,"vállalati szoftver"],["NOW",0.9,"vállalati szoftver"],["PLTR",1.4,"AI-platform"],["SNOW",0.8,"adatplatform"]]]],
"Egyéb":[["Új amerikai vámtarifa-javaslat egyes importtermékekre","A vámok az importköltségeken és az inflációs várakozásokon keresztül hatnak. A magasabb vám az importra támaszkodó kiskereskedőknek árt, a hazai termelőknek kedvezhet.",["https://ustr.gov/","USTR","angol"],.5,[["CAT",-1.2,"importált alapanyag"],["WMT",-0.8,"importtermékek"],["DE",-0.9,"export-kitettség"],["TGT",-0.7,"importkitettség"]]],
["Szövetségi bírósági döntés a chipexport-szabályokról","A döntés az amerikai chipgyártók exportlehetőségeit érinti. A szigorúbb szabályok a kínai bevételektől függő cégeknek ártanak, a hazai gyártóknak kedvezhetnek.",["https://www.federalregister.gov/","Federal Register","angol"],.4,[["NVDA",-1.5,"exportkitettség"],["AMD",-1.2,"exportkitettség"],["ASML",-1.0,"eszközszállító"],["INTC",0.6,"hazai gyártás előnye"]]],
["Államkincstári kötvényaukció: a kereslet a hozamokat mozgathatja","A gyenge aukciós kereslet felfelé tolja a hozamokat, ami a részvényekre és az ingatlanszektorra nehezedik. Az erős kereslet enyhítheti a hozamnyomást.",["https://www.treasurydirect.gov/","TreasuryDirect","angol"],.5,[["TLT",-0.9,"hosszú kötvény-ETF"],["LEN",-1.2,"lakásépítő"],["O",-0.9,"kamatérzékeny ingatlan"],["SCHW",0.4,"kamatbevétel"]]],
["Bankszabályozási döntés a tőkekövetelményekről","A szabályozás a bankok osztalék- és hitelezési mozgásterét érinti. A lazább követelmény a bankrészvényeknek kedvez, a szigorúbb nyomást jelent rájuk.",["https://www.federalreserve.gov/","Federal Reserve","angol"],.4,[["JPM",0.8,"nagybank"],["BAC",0.7,"nagybank"],["WFC",0.6,"nagybank"],["C",0.5,"nagybank"]]],
["Energiapolitikai döntés a stratégiai olajtartalékról","A tartalék feltöltése vagy felszabadítása rövid távon mozgatja az olajárat. A hatás mérete a mennyiségtől és attól függ, mennyire váratlan a lépés.",["https://www.energy.gov/","U.S. Department of Energy","angol"],.5,[["XOM",0.8,"kitermelő"],["CVX",0.7,"kitermelő"],["OXY",1.2,"olajérzékeny"],["VLO",0.6,"finomító"]]],
["Gyógyszerárazási szabályozási javaslat","A javaslat a gyógyszergyártók árbevételét és a biztosítók költségeit is érinti. Az árkorlátozás a gyártóknak árt, a biztosítóknak kedvezhet.",["https://www.cms.gov/","CMS – Centers for Medicare & Medicaid","angol"],.4,[["PFE",-0.9,"gyógyszergyártó"],["MRK",-0.8,"gyógyszergyártó"],["LLY",-1.0,"gyógyszergyártó"],["UNH",0.4,"biztosító"]]]]};
function ens(o){if(DONE[o])return;DONE[o]=1;var h=((o%5)+5)%5,pe=PL["Egyéb"],q=(((o*5+1)%pe.length)+pe.length)%pe.length;
function add(t,e,ti){var x=cl(B[BI[t]||0],{d:o,rk:1+(h+ti)%2,t:t,time:TM[t],title:e[0],sum:e[1],src:e[2],conf:"Alacsony – minta"},e[3]);if(e[4]){x.st=e[4];if(t=="Vállalati"||t=="AI")x.hd=["Surprise",e[4][0][0],"Nasdaq","SP500",e[4][1][0]]}N.push(x)}
TY.forEach(function(t,ti){if(N.some(function(n){return n.d==o&&n.t==t}))return;var p=PL[t];add(t,p[(((o*7+ti*3)%p.length)+p.length)%p.length],ti)});
var have=N.filter(function(n){return n.d==o&&n.t=="Egyéb"}).length,k=0;
while(have<2&&k<pe.length){add("Egyéb",pe[(q+k*2)%pe.length],k);have++;k++}}
var T0=new Date();T0.setHours(0,0,0,0);var VM=new Date(T0.getFullYear(),T0.getMonth(),1);
function ad(o){return new Date(T0.getFullYear(),T0.getMonth(),T0.getDate()+o)}
function dt(o,s){return ad(o).toLocaleDateString("hu-HU",s?{month:"short",day:"numeric",weekday:"short"}:{year:"numeric",month:"long",day:"numeric",weekday:"long"})}
function rl(o){return {"0":"Ma","1":"Holnap","2":"Holnapután","-1":"Tegnap","-2":"Tegnapelőtt"}[o]||""}
function rb(r){return '<em class="rk r'+r+'">'+RK[r]+'</em>'}
function byDay(o){ens(o);var r=[];N.forEach(function(n,i){if(n.d==o)r.push(i)});return r.sort(function(a,b){return N[b].rk-N[a].rk||N[a].time.localeCompare(N[b].time)})}
function sc(v,k,i){return k==1?v:k==0?Math.round(v*4)/10:Math.round((v*1.7+((i%3)-1)*0.3)*10)/10}
function pc(v){return (v>0?"+":"")+v.toFixed(1).replace(".",",")+"%"}
function cls(v){return v>0?"up":v<0?"dn":""}
function bar(v,m){var w=Math.min(Math.abs(v)/m*50,50);return '<div class="bar"><i style="'+(v>=0?"left:50%":"right:50%")+';width:'+w+'%;background:'+(v>=0?"var(--up)":"var(--dn)")+'"></i></div>'}
function am(a){return a.indexOf(Math.max.apply(null,a))}
function cand(e,P,seed){var c=[0],r=[],j;for(j=1;j<=P;j++){var t=j/P;c.push(e*(1-Math.exp(-3*t))/(1-Math.exp(-3))+Math.max(Math.abs(e)*.25,.1)*Math.sin(j*1.7+seed)*t*(1-t)*4)}
for(j=1;j<=P;j++){var o=c[j-1],k=c[j],w=Math.max(Math.abs(e)*.12,.06)*(.4+Math.abs(Math.sin(j*2.3+seed)));r.push([o,Math.max(o,k)+w,Math.min(o,k)-w,k])}return r}
var REF={"SP500":7209.54,"Nasdaq":23777.27,"Arany":3781,"DXY":105.3,"WTI":81.59,"BTC":46478,"NVDA":130.87,"TSLA":368.08,"MU":677.49,"AMD":428.69},
RN={"SP500":"zárás, 2026. dec. 8.","Nasdaq":"Composite zárás, dec. 8.","Arany":"spot, dec. 8.","DXY":"dec. 4. körüli szint","WTI":"januári határidős, dec. 7. elszámolóár","BTC":"dec. 7. reggeli ár","NVDA":"zárás, dec. 7.","TSLA":"zárás, dec. 7.","MU":"zárás, dec. 7.","AMD":"zárás, dec. 7."},
UN={"SP500":"pont","Nasdaq":"pont","DXY":"pont","Arany":"$/uncia","WTI":"$/hordó"};
function fp(v){return v>=1000?Math.round(v).toLocaleString("hu-HU"):v.toLocaleString("hu-HU",{minimumFractionDigits:2,maximumFractionDigits:2})}
function setRef(k,v){v=parseFloat(String(v).replace(",","."));if(v>0){REF[k]=v;RN[k]="kézzel megadott"}else delete REF[k];render()}
function chart(ttl,names,sel,fn,e,seed){
var P=[12,24,14][TF],nm=names[sel],au=REAL&&REAL.prices&&REAL.prices[nm],man=RN[nm]=="kézzel megadott",ref=man?REF[nm]:(au?au.p:REF[nm]),rsrc=man?"kézzel megadott":(au?"utolsó zárás, "+au.d+", automatikus":(RN[nm]||"")),W=420,H=200,L=ref?58:48,R=10,T=10,Bt=26,f=function(v){return ref?ref*(1+v/100):v},base=f(0),hi=base,lo=base,
cs=cand(e,P,seed).map(function(c){return c.map(f)});
cs.forEach(function(c){hi=Math.max(hi,c[1]);lo=Math.min(lo,c[2])});
if(hi-lo<(ref?ref*.002:.2)){var pd=ref?ref*.001:.1;hi+=pd;lo-=pd}
var st=(W-L-R)/P,Y=function(v){return T+(H-T-Bt)*(hi-v)/(hi-lo)},yl=function(v,z){return '<text x="'+(L-6)+'" y="'+(Y(v)+4)+'" text-anchor="end">'+(ref?fp(v):(z?"0%":pc(v)))+'</text>'};
var s='<h3>'+ttl+', '+TN[TF]+'</h3><div class="chips" role="group">'+names.map(function(a,k){return '<button class="ch" aria-pressed="'+(k==sel)+'" onclick="'+fn+'('+k+')">'+a+'</button>'}).join("")+'</div>';
s+='<label class="ref">Referenciaár ('+(UN[nm]||"$")+') <input type="number" step="any" value="'+(ref||"")+'" placeholder="add meg" onchange="setRef(\''+nm+'\',this.value)"></label>';
s+='<svg viewBox="0 0 '+W+' '+H+'" width="100%" role="img" aria-label="'+nm+' japángyertya grafikon, '+TN[TF]+'">';
s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Y(base)+'" y2="'+Y(base)+'" style="stroke:var(--mu)" stroke-dasharray="3 3"/>'+yl(base,1);
if(Y(base)-Y(hi)>14)s+=yl(hi);if(Y(lo)-Y(base)>14)s+=yl(lo);
cs.forEach(function(c,j){var x=L+st*(j+.5),col=c[3]>=c[0]?"var(--up)":"var(--dn)",bw=Math.max(st*.55,3),y1=Y(Math.max(c[0],c[3])),hh=Math.max(Math.abs(Y(c[0])-Y(c[3])),1);
s+='<line x1="'+x+'" x2="'+x+'" y1="'+Y(c[1])+'" y2="'+Y(c[2])+'" style="stroke:'+col+'"/><rect x="'+(x-bw/2)+'" y="'+y1+'" width="'+bw+'" height="'+hh+'" style="fill:'+col+'"/>'});
s+='<text x="'+L+'" y="'+(H-6)+'">esemény</text><text x="'+(W-R)+'" y="'+(H-6)+'" text-anchor="end">'+["+1 óra","+1 nap","+1 hét"][TF]+'</text></svg>';
return s+'<p class="note">'+(ref?'Becsült árfolyam-menet: referenciaár ('+rsrc+') és a becsült hatás alapján. Záró: '+fp(f(e))+' ('+pc(e)+').':'Ehhez nincs referenciaár: add meg fent, és árfolyamot mutat. Addig a százalékos mozgás látszik ('+pc(e)+').')+'</p>'}
function goDay(o){DAY=o;var d=ad(o);VM=new Date(d.getFullYear(),d.getMonth(),1);var ids=byDay(o);CUR=ids.length?ids[0]:-1;render()}
function mv(k){VM=new Date(VM.getFullYear(),VM.getMonth()+k,1);render()}
var EL={"CPI_HEADLINE":"CPI főindex","CPI_CORE":"CPI maginfláció","NFP":"NFP"},SCL={"neg":"Alacsonyabb a vártnál","in_line":"Várt körüli","pos":"Magasabb a vártnál"};
function setEV(k){EV=k;render()}
function setSC(b){SCN=b;render()}
function f2(v){return v==null?"–":(v>0?"+":"")+v.toFixed(2).replace(".",",")+"%"}
function realBox(n){
var h='<h3>Valós historikus reakciók, '+TN[TF]+'</h3>';
if(!REAL)return h+'<p class="note">Még nincs betöltve valós adat. Futtasd a collect.py szkriptet, és töltsd be a page_data.json fájlt a naptár alatti „Valós adatok betöltése" panelen. Addig az alábbi táblázat minta adat.</p>';
var ek=n.evs[Math.min(EV,n.evs.length-1)],st=REAL.stats[ek],key=["1h","1d","1w"][TF];
if(!st)return h+'<p class="note">A betöltött fájlban nincs ilyen esemény: '+ek+'.</p>';
if(REAL.demo)h+='<p class="note" style="color:var(--dn)">Figyelem: ez szintetikus demo adat, nem valós piaci mozgás.</p>';
h+='<div class="seg" role="group" aria-label="Mutató">'+n.evs.map(function(e,k){return '<button aria-pressed="'+(k==EV)+'" onclick="setEV('+k+')">'+EL[e]+'</button>'}).join("")+'</div> ';
h+='<div class="seg" role="group" aria-label="Meglepetés">'+["neg","in_line","pos"].map(function(b){return '<button aria-pressed="'+(b==SCN)+'" onclick="setSC(\''+b+'\')">'+SCL[b]+(st[b]?' ('+st[b].n_events+')':'')+'</button>'}).join("")+'</div>';
var sb=st[SCN];
if(!sb)h+='<p class="note">Ebben a csoportban nincs esemény.</p>';
else{h+='<div class="tw"><table><tr><th>Eszköz</th><th>Átlag</th><th>Medián</th><th>Emelkedés aránya</th><th>Szórás</th><th>Minta</th></tr>';
A.forEach(function(a){var x=sb.assets[a]&&sb.assets[a][key];h+=x?'<tr><td>'+a+'</td><td class="'+cls(x.mean)+'">'+f2(x.mean)+'</td><td class="'+cls(x.median)+'">'+f2(x.median)+'</td><td>'+Math.round(x.share_up*100)+'%</td><td>'+f2(x.std).replace("+","")+'</td><td>'+x.n+'</td></tr>':'<tr><td>'+a+'</td><td colspan="5" style="text-align:center;color:var(--mu)">nincs elég adat ('+TN[TF]+')</td></tr>'});
h+='</table></div>'}
var ev=(REAL.events[ek]||[]).slice(-8).reverse(),a4=A.slice(0,4);
if(ev.length){h+='<h3>Legutóbbi események</h3><div class="tw"><table><tr><th>Dátum</th><th>Érték</th><th>Surprise</th><th>Csoport</th>'+a4.map(function(a){return '<th>'+a+'</th>'}).join("")+'</tr>';
ev.forEach(function(e){h+='<tr><td>'+e.d+'</td><td>'+e.a.toFixed(2).replace(".",",")+'</td><td>'+(e.s>0?"+":"")+e.s.toFixed(2).replace(".",",")+'</td><td>'+SCL[e.b]+'</td>'+a4.map(function(a){var v=e.r[a]&&e.r[a][key];return '<td class="'+cls(v)+'">'+f2(v)+'</td>'}).join("")+'</tr>'});
h+='</table></div><p class="note">'+(ev.some(function(e){return e.ss.indexOf("naiv")==0})?'Figyelem: a surprise naiv becslés (az előző hónaphoz képest), nem a konszenzushoz mért különbség. ':'')+'Betöltve: '+REAL.generated+'.</p>'}
return h}
function loaderBox(){return '<details class="ld"'+(RMSG?' open':'')+'><summary>Valós adatok betöltése'+(REAL?' ✓':'')+'</summary><p class="note">Töltsd be a collect.py által készített page_data.json fájlt.</p><input type="file" accept=".json,application/json" onchange="loadFile(this)"><p class="note">'+(RMSG||(REAL?'Betöltve: '+REAL.generated+(REAL.demo?' (demo adat)':(AUTO?' (automatikus frissítés)':'')):'Nincs betöltve adat.'))+'</p>'+(REAL?'<button class="ch" onclick="clearReal()">Törlés</button>':'')+'</details>'}
function loadFile(inp){var f=inp.files[0];if(!f)return;var r=new FileReader();r.onload=function(){setReal(r.result)};r.readAsText(f)}
function setReal(t){try{var j=JSON.parse(t);if(!j.stats||!j.events)throw 0;REAL=j;RMSG="";try{localStorage.setItem("real",t)}catch(e){}}catch(e){RMSG="Hibás fájl: a collect.py által készített page_data.json kell."}render()}
function clearReal(){REAL=null;RMSG="";try{localStorage.removeItem("real")}catch(e){}render()}
function sm(x){var a=x.split("§");if(a.length<3)return '<p>'+x+'</p>';return ["Mi történt","Miért fontos a piacnak","Mire figyelj"].map(function(l,i){return '<p><b>'+l+':</b> '+a[i]+'</p>'}).join("")}
function pick(i){CUR=i;DAY=N[i].d;render()}
function setTF(k){TF=k;render()}
function setAS(k){AS=k;render()}
function setSS(k){SS=k;render()}
function render(){
var ids=byDay(DAY),tp=ids.length?N[ids[0]]:null,h='<h2 class="dt">'+(rl(DAY)?rl(DAY)+' · ':'')+dt(DAY)+'</h2>';
var it=function(i){var n=N[i],tp=i==ids[0];return '<button class="item'+(tp?' feat':'')+' k'+n.rk+'" aria-current="'+(CUR==i)+'" onclick="pick('+i+')"><span>'+(tp?'<strong class="top">Legfontosabb hír</strong> · ':'')+n.time+' '+rb(n.rk)+'</span><b>'+n.title+'</b></button>'};
TY.forEach(function(t){h+='<h3>'+(t=="AI"?"AI hírek":t)+'</h3>'+ids.filter(function(i){return N[i].t==t}).map(it).join("")});
var ot=ids.filter(function(i){return TY.indexOf(N[i].t)<0});if(ot.length)h+='<h3>Egyéb fontos hírek</h3>'+ot.map(it).join("");
$("day").innerHTML=h;
var f=VM.getFullYear(),m=VM.getMonth(),lead=(new Date(f,m,1).getDay()+6)%7,nd=new Date(f,m+1,0).getDate(),o,l;
h='<div class="calh"><b>'+VM.toLocaleDateString("hu-HU",{year:"numeric",month:"long"})+'</b><div class="seg"><button onclick="mv(-1)" aria-label="Előző hónap">‹</button><button onclick="goDay(0)">Ma</button><button onclick="mv(1)" aria-label="Következő hónap">›</button></div></div><div class="grid">';
["H","K","Sze","Cs","P","Szo","V"].forEach(function(x){h+='<small>'+x+'</small>'});
for(var q=0;q<lead;q++)h+='<span></span>';
for(var dd=1;dd<=nd;dd++){o=Math.round((new Date(f,m,dd)-T0)/864e5);l=byDay(o);h+='<button class="dc'+(o==0?' td':'')+'" aria-current="'+(o==DAY)+'" aria-label="'+dt(o)+'" onclick="goDay('+o+')"><span>'+dd+'</span>'+(l.length?'<i class="dot r'+N[l[0]].rk+'"></i>':'')+'</button>'}
h+='</div><p class="note">A jelölés színe a nap legfontosabb hírének fontosságát mutatja: '+rb(3)+' '+rb(2)+' '+rb(1)+'. Egy napra kattintva jelennek meg a hírei.</p>';
$("cal").innerHTML=h+loaderBox();
var el=$("detail");
if(CUR<0){el.innerHTML='<p class="note" style="margin:0">Válassz egy hírt a bal oldalon.</p>';return}
var n=N[CUR];
if(CUR!==LA){LA=CUR;AS=am(n.imp.map(Math.abs));SS=am(n.st.map(function(s){return Math.abs(s[1])}))}
var im=n.imp.map(function(v,j){return sc(v,TF,j)}),sv=n.st.map(function(s,j){return sc(s[1],TF,j+6)}),mx=Math.max.apply(null,im.concat(sv).map(Math.abs))||1;
h='<span class="tag">'+n.t+' · '+(rl(n.d)?rl(n.d)+' · ':'')+dt(n.d,1)+' · '+n.time+'</span> '+rb(n.rk)+'<h2>'+n.title+'</h2>'+sm(n.sum)+'<p class="src">Forrás: <a href="'+n.src[0]+'" target="_blank" rel="noopener noreferrer">'+n.src[1]+' ↗</a> <span>('+n.src[2]+' nyelvű)</span></p>';
h+='<div class="seg" role="group" aria-label="Időablak">'+TN.map(function(x,k){return '<button aria-pressed="'+(k==TF)+'" onclick="setTF('+k+')">'+x+'</button>'}).join("")+'</div>';
h+='<h3>Várható hatás, '+TN[TF]+'</h3><div class="rows">';
A.forEach(function(a,k){h+='<div class="r"><span class="n">'+a+'</span>'+bar(im[k],mx)+'<span class="v '+cls(im[k])+'">'+pc(im[k])+'</span></div>'});
h+='</div><p class="note">Megbízhatóság: '+n.conf+'</p>'+chart("Eszköz becsült árfolyama az esemény után",A,AS,"setAS",im[AS],AS*2+CUR);
h+='<h3>Érintett részvények, '+TN[TF]+'</h3><div class="rows">';
n.st.forEach(function(s,j){h+='<div class="r"><span class="n">'+s[0]+'</span>'+bar(sv[j],mx)+'<span class="v '+cls(sv[j])+'">'+pc(sv[j])+'</span></div><div class="note" style="margin:-4px 0 4px 74px">'+s[2]+'</div>'});
h+='</div>'+chart("Részvény becsült árfolyama az esemény után",n.st.map(function(s){return s[0]}),SS,"setSS",sv[SS],SS*3+CUR+1);
if(n.evs){h+=realBox(n);if(REAL){el.innerHTML=h;return}}
h+='<h3>Múltbeli hasonló események, '+TN[TF]+'</h3><div class="tw"><table><tr><th>Időpont</th>'+n.hd.map(function(x){return '<th>'+x+'</th>'}).join("")+'</tr>';
n.h.forEach(function(r,ri){h+='<tr><td>'+r[0]+'</td><td>'+r[1]+'</td>';for(var k=2;k<r.length;k++){var v=sc(r[k],TF,ri+k);h+='<td class="'+cls(v)+'">'+pc(v)+'</td>'}h+='</tr>'});
el.innerHTML=h+'</table></div><p class="note">'+n.hn+'</p>'}
try{var sv=localStorage.getItem("real");if(sv)REAL=JSON.parse(sv)}catch(e){}
goDay(0);
// automatikus betöltés: a GitHub Actions által napi rendszerességgel frissített adatfájl
fetch("data/page_data.json",{cache:"no-store"}).then(function(r){return r.ok?r.json():null}).then(function(j){if(j&&j.stats&&j.events){REAL=j;AUTO=true;RMSG="";render()}}).catch(function(){});
