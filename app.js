var A=["SP500","Nasdaq","Arany","DXY","WTI","BTC"],TF=1,DAY=0,CUR=0,AS=0,SS=0,LA=-1,EV=1,SCN="in_line",REAL=null,RMSG="",AUTO=false,NEWS=false,TN=["1 óra","1 nap","1 hét"],RK=["","Alacsony","Közepes","Magas"],$=function(x){return document.getElementById(x)};
var N=[],BO=0,TY=["Makro","Vállalati","Geopolitika","Kripto","AI"],DONE={},ARCH={},DAYS={},OPEN={};
function ens(){}
var T0=new Date();T0.setHours(0,0,0,0);var VM=new Date(T0.getFullYear(),T0.getMonth(),1);
function ad(o){return new Date(T0.getFullYear(),T0.getMonth(),T0.getDate()+o)}
function dt(o,s){return ad(o).toLocaleDateString("hu-HU",s?{month:"short",day:"numeric",weekday:"short"}:{year:"numeric",month:"long",day:"numeric",weekday:"long"})}
function rl(o){return {"0":"Ma","1":"Holnap","2":"Holnapután","-1":"Tegnap","-2":"Tegnapelőtt"}[o]||""}
function rb(r){return '<em class="rk r'+r+'">'+RK[r]+'</em>'}
function byDay(o){ens(o);var r=[];N.forEach(function(n,i){if(n.d==o)r.push(i)});return r.sort(function(a,b){return N[b].rk-N[a].rk||N[b].time.localeCompare(N[a].time)})}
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
function goDay(o){DAY=o;var d=ad(o);VM=new Date(d.getFullYear(),d.getMonth(),1);if(NEWS&&o<-13)loadArch(ky(d.getFullYear(),d.getMonth(),1).slice(0,7));var ids=byDay(o);CUR=ids.length?ids[0]:-1;render()}
function mv(k){VM=new Date(VM.getFullYear(),VM.getMonth()+k,1);render()}
var EL={"CPI_HEADLINE":"CPI főindex","CPI_CORE":"CPI maginfláció","NFP":"NFP","PPI_HEADLINE":"PPI főindex","PPI_CORE":"PPI mag (étel és energia nélkül)","RETAIL":"Kiskereskedelmi forgalom","PCE_HEADLINE":"PCE főindex","PCE_CORE":"PCE maginfláció","GDP":"GDP","FOMC":"Fed-döntés"},SCL={"neg":"Alacsonyabb a vártnál","in_line":"Várt körüli","pos":"Magasabb a vártnál"},SCLF={"neg":"Kamatcsökkentés","in_line":"Változatlan kamat","pos":"Kamatemelés"};
function setEV(k){EV=k;render()}
function setSC(b){SCN=b;render()}
function f2(v){return v==null?"–":(v>0?"+":"")+v.toFixed(2).replace(".",",")+"%"}
function realBox(n){
var h='<h3>Valós historikus reakciók, '+TN[TF]+'</h3>';
if(!REAL)return h+'<p class="note">Még nincs betöltve valós adat. Futtasd a collect.py szkriptet, és töltsd be a page_data.json fájlt a naptár alatti „Valós adatok betöltése" panelen. Addig az alábbi táblázat minta adat.</p>';
var ek=n.evs[Math.min(EV,n.evs.length-1)],st=REAL.stats[ek],key=["1h","1d","1w"][TF],SL=ek=="FOMC"?SCLF:SCL;
if(!st)return h+'<p class="note">Ehhez az eseményhez még nincs historikus statisztika az adatfájlban. Az adatfrissítés (Actions → Deploy → Run workflow) után jelenik meg.</p>';
if(REAL.demo)h+='<p class="note" style="color:var(--dn)">Figyelem: ez szintetikus demo adat, nem valós piaci mozgás.</p>';
h+='<div class="seg" role="group" aria-label="Mutató">'+n.evs.map(function(e,k){return '<button aria-pressed="'+(k==EV)+'" onclick="setEV('+k+')">'+EL[e]+'</button>'}).join("")+'</div> ';
h+='<div class="seg" role="group" aria-label="Meglepetés">'+["neg","in_line","pos"].map(function(b){return '<button aria-pressed="'+(b==SCN)+'" onclick="setSC(\''+b+'\')">'+SL[b]+(st[b]?' ('+st[b].n_events+')':'')+'</button>'}).join("")+'</div>';
if(ek=="FOMC")h+='<p class="note">A csoportot a döntés kamatváltozása adja (nem a várakozáshoz mért meglepetés). A reakció a döntés napjának zárásától mért napi mozgás.</p>';
var sb=st[SCN];
if(!sb)h+='<p class="note">Ebben a csoportban nincs esemény.</p>';
else{h+='<div class="tw"><table><tr><th>Eszköz</th><th>Átlag</th><th>Medián</th><th>Emelkedés aránya</th><th>Szórás</th><th>Minta</th></tr>';
A.forEach(function(a){var x=sb.assets[a]&&sb.assets[a][key];h+=x?'<tr><td>'+a+'</td><td class="'+cls(x.mean)+'">'+f2(x.mean)+'</td><td class="'+cls(x.median)+'">'+f2(x.median)+'</td><td>'+Math.round(x.share_up*100)+'%</td><td>'+f2(x.std).replace("+","")+'</td><td>'+x.n+'</td></tr>':'<tr><td>'+a+'</td><td colspan="5" style="text-align:center;color:var(--mu)">nincs elég adat ('+TN[TF]+')</td></tr>'});
h+='</table></div>'}
var ev=(REAL.events[ek]||[]).slice(-8).reverse(),a4=A.slice(0,4);
if(ev.length){h+='<h3>Legutóbbi események</h3><div class="tw"><table><tr><th>Dátum</th><th>Érték</th><th>Surprise</th><th>Csoport</th>'+a4.map(function(a){return '<th>'+a+'</th>'}).join("")+'</tr>';
ev.forEach(function(e){h+='<tr><td>'+e.d+'</td><td>'+e.a.toFixed(2).replace(".",",")+'</td><td>'+(e.s>0?"+":"")+e.s.toFixed(2).replace(".",",")+'</td><td>'+SL[e.b]+'</td>'+a4.map(function(a){var v=e.r[a]&&e.r[a][key];return '<td class="'+cls(v)+'">'+f2(v)+'</td>'}).join("")+'</tr>'});
h+='</table></div><p class="note">'+(ev.some(function(e){return e.ss.indexOf("naiv")==0})?'Figyelem: a surprise naiv becslés (az előző hónaphoz képest), nem a konszenzushoz mért különbség. ':'')+'Betöltve: '+REAL.generated+'.</p>'}
return h}
function loaderBox(){return '<details class="ld"'+(RMSG?' open':'')+'><summary>Valós adatok betöltése'+(REAL?' ✓':'')+'</summary><p class="note">Töltsd be a collect.py által készített page_data.json fájlt.</p><input type="file" accept=".json,application/json" onchange="loadFile(this)"><p class="note">'+(RMSG||(REAL?'Betöltve: '+REAL.generated+(REAL.demo?' (demo adat)':(AUTO?' (automatikus frissítés)':'')):'Nincs betöltve adat.'))+'</p>'+(REAL?'<button class="ch" onclick="clearReal()">Törlés</button>':'')+'</details>'}
function loadFile(inp){var f=inp.files[0];if(!f)return;var r=new FileReader();r.onload=function(){setReal(r.result)};r.readAsText(f)}
function setReal(t){try{var j=JSON.parse(t);if(!j.stats||!j.events)throw 0;REAL=j;RMSG="";try{localStorage.setItem("real",t)}catch(e){}}catch(e){RMSG="Hibás fájl: a collect.py által készített page_data.json kell."}render()}
function clearReal(){REAL=null;RMSG="";try{localStorage.removeItem("real")}catch(e){}render()}
function ky(f,m,d){return f+"-"+("0"+(m+1)).slice(-2)+"-"+("0"+d).slice(-2)}
function cv(x){var p=x.d.split("-");return {id:x.id,d:Math.round((new Date(+p[0],+p[1]-1,+p[2])-T0)/864e5),rk:x.rk,t:x.t,time:x.time,title:x.title,ot:x.ot,tr:x.tr,sum:x.sum,src:x.src,conf:x.conf||"",imp:null,st:x.st||[],evs:x.evs,upd:x.upd,rx:x.rx,pv:x.pv,cal:x.cal}}
function loadArch(ym){if(ARCH[ym])return;ARCH[ym]=1;fetch("data/archive/"+ym+".json",{cache:"no-store"}).then(function(r){return r.ok?r.json():null}).then(function(j){if(!j||!j.items)return;var have={};N.forEach(function(n){have[n.id]=1});j.items.filter(function(x){return !x.hid&&!have[x.id]}).forEach(function(x){N.push(cv(x))});if(CUR<0){var ids=byDay(DAY);CUR=ids.length?ids[0]:-1}render()}).catch(function(){})}
function rxRow(name,x){return '<tr><td>'+name+'</td>'+["h1","now","d1"].map(function(k){return '<td class="'+cls(x[k])+'">'+f2(x[k])+'</td>'}).join("")+'</tr>'}
function rxBox(n){var r=n.rx;if(!r)return"";
var h='<h3>Tényleges piaci reakció a hír megjelenése óta</h3><div class="tw"><table><tr><th>Eszköz</th><th>1 óra</th><th>Eddig</th><th>1 nap</th></tr>';
A.forEach(function(a){if(r.a&&r.a[a])h+=rxRow(a,r.a[a])});
Object.keys(r.s||{}).forEach(function(t){h+=rxRow(t,r.s[t])});
return h+'</table></div><p class="note">Mérés: '+r.asof+(r.final?' (végleges)':' (még frissül)')+'. 5 perces határidős és tőzsdei árakból számolva a '+(n.upd?'megjelent adat':'hír')+' időpontjától. Nem biztos, hogy a mozgást kizárólag ez a hír okozta. Zárt piacnál az érték üres (–).</p>'}
var RCK="";
function setRC(k){RCK=k;render()}
function realChart(n){var cs=n.rx&&n.rx.c;if(!cs)return"";var keys=Object.keys(cs);if(!keys.length)return"";
if(!cs[RCK])RCK=keys[0];
var d=cs[RCK],K=d.k,P=K.length,W=420,H=200,L=58,R=10,T=10,Bt=26,hi=d.p0,lo=d.p0;
K.forEach(function(q){hi=Math.max(hi,q[1]);lo=Math.min(lo,q[2])});
if(hi-lo<d.p0*.001){var pd=d.p0*.0005;hi+=pd;lo-=pd}
var st=(W-L-R)/P,Y=function(v){return T+(H-T-Bt)*(hi-v)/(hi-lo)},yl=function(v){return '<text x="'+(L-6)+'" y="'+(Y(v)+4)+'" text-anchor="end">'+fp(v)+'</text>'},ex=L+st*d.i;
var h='<h3>Valós árfolyam a hír körül</h3><div class="chips" role="group">'+keys.map(function(k){return '<button class="ch" aria-pressed="'+(k==RCK)+'" onclick="setRC(\''+k+'\')">'+k+'</button>'}).join("")+'</div>';
h+='<svg viewBox="0 0 '+W+' '+H+'" width="100%" role="img" aria-label="'+RCK+' japángyertya grafikon a hír körül">';
h+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Y(d.p0)+'" y2="'+Y(d.p0)+'" style="stroke:var(--mu)" stroke-dasharray="3 3"/>'+yl(d.p0);
if(Y(d.p0)-Y(hi)>14)h+=yl(hi);if(Y(lo)-Y(d.p0)>14)h+=yl(lo);
h+='<line x1="'+ex+'" x2="'+ex+'" y1="'+T+'" y2="'+(H-Bt)+'" style="stroke:var(--ac)" stroke-dasharray="2 3"/>';
K.forEach(function(q,i){var x=L+st*(i+.5),col=q[3]>=q[0]?"var(--up)":"var(--dn)",bw=Math.max(st*.55,3),y1=Y(Math.max(q[0],q[3])),hh=Math.max(Math.abs(Y(q[0])-Y(q[3])),1);
h+='<line x1="'+x+'" x2="'+x+'" y1="'+Y(q[1])+'" y2="'+Y(q[2])+'" style="stroke:'+col+'"/><rect x="'+(x-bw/2)+'" y="'+y1+'" width="'+bw+'" height="'+hh+'" style="fill:'+col+'"/>'});
h+='<text x="'+L+'" y="'+(H-6)+'">−2 óra</text><text x="'+ex+'" y="'+(H-6)+'" text-anchor="middle">hír</text><text x="'+(W-R)+'" y="'+(H-6)+'" text-anchor="end">'+(n.rx.final?'+24 óra':'most')+'</text></svg>';
return h+'<p class="note">Valós 5 perces árakból készült, '+d.bar+' perces gyertyák. A kék függőleges vonal a hír (vagy a megjelent adat) időpontja, a szaggatott vízszintes vonal az akkori ár. A zárt piaci időszakok kimaradnak.</p>'}
function lnk(s){return '<a href="'+s[0]+'" target="_blank" rel="noopener noreferrer">'+s[1]+' ↗</a>'}
function headHtml(n){
var pvh=n.pv?'<p><b>Sajtó előzetes:</b> '+n.pv.title+'. '+n.pv.sum+' <span>('+lnk(n.pv.src)+')</span></p>':'';
var h='<span class="tag">'+n.t+' · '+(rl(n.d)?rl(n.d)+' · ':'')+dt(n.d,1)+' · '+n.time+'</span> '+rb(n.rk)+'<h2>'+n.title+'</h2>';
if(n.upd){h+='<p><b>Előzetes várakozás:</b> '+n.sum.split("§").join(" ")+'</p><p><b>Megjelent ('+n.upd.d+' '+n.upd.time+'):</b> '+n.upd.sum+'</p><p class="src">Előzetes forrás: '+lnk(n.src)+' · Megjelent adat: '+lnk(n.upd.src)+' <span>('+n.src[2]+' nyelvű)</span></p>'+pvh}
else h+=pvh+(n.sum==n.title?'<p class="note">A forrás ehhez a hírhez nem adott leírást.</p>':sm(n.sum))+'<p class="src">Forrás: '+lnk(n.src)+' <span>('+n.src[2]+' nyelvű)</span></p>';
if(n.tr)h+='<p class="note">Automatikus gépi fordítás'+(n.ot?' (eredeti cím: '+n.ot+')':'')+'. A pontos tartalomért kattints a forrásra.</p>';
return h}
function plainDetail(n){
var h=headHtml(n);
if(n.rk>=2){h+=rxBox(n);h+=realChart(n)}
if(n.st&&n.st.length){h+='<h3>Érintett részvények</h3><div class="chips">'+n.st.map(function(s){return '<span class="ch" title="'+s[2]+'">'+s[0]+'</span>'}).join("")+'</div><p class="note">A lista a hírben említett cégek és az érintett ágazat alapján készült.</p>'}
h+='<p class="note">Előzetes hatásbecslés ehhez a hírhez nincs'+(n.rk>=2?(n.rx?', a mért mozgás fent látható':', a mért mozgás a hír megjelenése után jelenik meg'):'')+'.</p>';
if(n.evs)h+='<div class="seg" role="group" aria-label="Időablak">'+TN.map(function(x,k){return '<button aria-pressed="'+(k==TF)+'" onclick="setTF('+k+')">'+x+'</button>'}).join("")+'</div>'+realBox(n);
return h}
function useNews(j){
N=j.items.filter(function(x){return !x.hid}).map(cv);
NEWS=true;DONE={};LA=-1;
try{document.querySelector(".demo").textContent="Hírek: automatikus RSS-gyűjtés (frissítve: "+j.generated+"), kulcsszavas besorolással. A historikus adat valós, a referenciaárak az utolsó zárások."}catch(e){}
goDay(DAY)}
var VIEW="news",AN=null,ANA="SP500",ANL={"SP500":"S&P 500","Nasdaq":"Nasdaq","Arany":"Arany","WTI":"WTI olaj","Brent":"Brent olaj","BTC":"Bitcoin","DXY":"DXY","Kötvény":"Amerikai állampapírok"};
function setView(v){VIEW=v;try{$("main").className=v=="news"?"":v}catch(e){}render()}
function setAN(a){ANA=a;render()}
function dd(s){return new Date(+s.slice(0,4),+s.slice(5,7)-1,+s.slice(8,10))}
function dago(s){return Math.round((T0-dd(s))/864e5)}
function dshort(s){return dd(s).toLocaleDateString("hu-HU",{month:"short",day:"numeric"})}
function fv(a,v){return (a=="Arany"||a=="WTI"||a=="Brent"||a=="BTC"?"$":"")+fp(v)}
function qa(t){return String(t).replace(/"/g,"&quot;")}
var STL={"overweight":"Emelt súly","underweight":"Csökkentett súly","bullish":"Bullish","bearish":"Bearish","neutral":"Semleges","equal-weight":"Semleges","market-weight":"Semleges","upgrade":"Emelés","downgrade":"Leminősítés"};
function stl(l){return STL[String(l||"").toLowerCase()]||l||""}
function vt(v){return v.hu||v.title}
function kd(x){return x.v.kind||"target"}
function tgt(x){return kd(x)=="target"}
function anAll(){var o=[];if(AN)AN.analysts.forEach(function(a){a.views.forEach(function(v){o.push({a:a,v:v})})});
return o.filter(function(x){var k=kd(x);if(k=="note")return true;
if(k=="stance")return !o.some(function(y){return y!==x&&y.a.id===x.a.id&&kd(y)=="stance"&&y.v.asset==x.v.asset&&(y.v.d>x.v.d||(y.v.d==x.v.d&&o.indexOf(y)<o.indexOf(x)))});
if(x.v.horizon)return true;return !o.some(function(y){return y!==x&&y.a.id===x.a.id&&tgt(y)&&y.v.asset==x.v.asset&&y.v.horizon&&Math.abs(y.v.value-x.v.value)/x.v.value<=.005})})}
function viewBar(){var ch=anAll().filter(function(x){return x.v.prev!=null&&x.v.changed&&dago(x.v.changed)<=14}).length;
$("views").innerHTML='<button aria-pressed="'+(VIEW=="news")+'" onclick="setView(\'news\')">Hírek</button><button aria-pressed="'+(VIEW=="an")+'" onclick="setView(\'an\')">Elemzői várakozások'+(ch?'<span class="nb">'+ch+'</span>':'')+'</button><button aria-pressed="'+(VIEW=="st")+'" onclick="setView(\'st\')">Állapot'+(stBad()?'<span class="nb bad">'+stBad()+'</span>':'')+'</button>'}
function chgText(x){var v=x.v,up=v.value>v.prev;if(!tgt(x))return stl(v.plab)+' → <b class="'+(up?'an-up':'an-dn')+'">'+stl(v.lab)+'</b>';
return fv(v.asset,v.prev)+' → <b class="'+(up?'an-up':'an-dn')+'">'+fv(v.asset,v.value)+'</b> ('+(up?'+':'')+(100*(v.value/v.prev-1)).toFixed(1).replace(".",",")+'%)'}
function srcCell(v){return '<a href="'+v.url+'" target="_blank" rel="noopener noreferrer" title="'+qa('Eredeti cím: '+v.title)+'">'+(v.src||'forrás')+' ↗</a>'}
function dsort(p,q){var a=p.v.d,b=q.v.d;if(a!=b)return a<b?1:-1;a=p.v.changed||"";b=q.v.changed||"";return a<b?1:a>b?-1:0}
function dtab(key,head,list,rowFn){var s=list.slice().sort(dsort),th='<tr>'+head.map(function(x){return '<th>'+x+'</th>'}).join("")+'</tr>',
tb=function(l){return '<div class="tw"><table>'+th+l.map(rowFn).join("")+'</table></div>'},top=s.slice(0,4),rest=s.slice(4),k="an|"+key;
return tb(top)+(rest.length?'<details class="more"'+(OPEN[k]?' open':'')+' ontoggle="OPEN[\''+k+'\']=this.open"><summary>Összes adat megtekintése (+'+rest.length+', időrendben, a legfrissebb elöl)</summary>'+tb(rest)+'</details>':'')}
function anRender(){var el=$("an");if(VIEW!="an"){el.innerHTML="";return}
var h='<h2 class="dt">Elemzői várakozások</h2><p class="note">A várakozásokat és álláspontokat a szkript automatikusan olvassa ki a hírcímekből és kivonatokból (Google Hírek), ezért téves lehet: mindig ellenőrizd a forrásnál. A címek gépi fordítással készültek, az eredeti cím a forráslinkre víve olvasható. Mindegyik táblázatban a 4 legfrissebb adat látszik, a többi lenyitható. Nem befektetési tanács.'+(AN?' Frissítve: '+AN.generated+'.':'')+'</p>';
if(!AN){el.innerHTML=h+'<p class="note">Még nincs elemzői adat. Az első sikeres futás után jelenik meg (Actions → Deploy → Run workflow).</p>';return}
var all=anAll(),wd={};all.forEach(function(x){wd[x.a.id]=1});
var nod=AN.analysts.filter(function(a){return !wd[a.id]});
h+='<details class="more"'+(OPEN["an|ros"]?' open':'')+' ontoggle="OPEN[\'an|ros\']=this.open"><summary>Követett elemzők: '+AN.analysts.length+', adat nélkül: '+nod.length+'</summary><p class="note">'+(nod.length?'Ezekről az elmúlt 14 napban nem találtam számszerű várakozást, álláspontot vagy kilátásról szóló nyilatkozatot: '+nod.map(function(a){return '<a href="https://news.google.com/search?q='+encodeURIComponent((a.q||a.name)+' outlook')+'&hl=en-US" target="_blank" rel="noopener noreferrer">'+a.name+' ↗</a>'}).join(' · '):'Mindegyik követett elemzőhöz van adat.')+'</p></details>';
if(!all.length){el.innerHTML=h+'<p class="note">Még nincs számszerű várakozás, álláspont vagy nyilatkozat az elemzők listáján.</p>';return}
var chg=all.filter(function(x){return x.v.prev!=null&&x.v.changed&&dago(x.v.changed)<=30}).sort(function(a,b){return a.v.changed<b.v.changed?1:-1});
h+='<h3>Legutóbbi változások (30 nap)</h3>';
h+=chg.length?chg.map(function(x){var v=x.v;return '<div class="chg"><b>'+dshort(v.changed)+'</b><span>'+x.a.name+' · '+ANL[v.asset]+(tgt(x)?(v.horizon?' ('+v.horizon+')':''):' álláspont')+': '+chgText(x)+' · <a href="'+v.url+'" target="_blank" rel="noopener noreferrer">forrás ↗</a></span></div>'}).join(""):'<p class="note">Az elmúlt 30 napban nem volt változás.</p>';
var have=Object.keys(ANL).filter(function(k){return all.some(function(x){return tgt(x)&&x.v.asset==k})});
if(have.length){if(have.indexOf(ANA)<0)ANA=have[0];
h+='<h3>Célárak és várakozások eszközönként</h3><div class="chips" role="group">'+have.map(function(k){return '<button class="ch" aria-pressed="'+(k==ANA)+'" onclick="setAN(\''+k+'\')">'+ANL[k]+'</button>'}).join("")+'</div>';
var rows=all.filter(function(x){return tgt(x)&&x.v.asset==ANA}),hs={};
rows.forEach(function(x){var k=x.v.horizon||"–";(hs[k]=hs[k]||[]).push(x.v.value)});
var ref=REAL&&REAL.prices&&REAL.prices[ANA];
Object.keys(hs).sort().forEach(function(k){var a=hs[k].slice().sort(function(x,y){return x-y}),m=a.length%2?a[(a.length-1)/2]:(a[a.length/2-1]+a[a.length/2])/2;
h+='<p class="note"><b>'+(k=="–"?"Időtáv nélkül":k)+':</b> medián '+fv(ANA,m)+' ('+a.length+' elemző, tartomány '+fv(ANA,a[0])+'–'+fv(ANA,a[a.length-1])+')'+(ref?'. Utolsó ár: '+fv(ANA,ref.p)+', a medián '+(m>=ref.p?'+':'')+(100*(m/ref.p-1)).toFixed(1).replace(".",",")+'%-kal tér el tőle':'')+'.</p>'});
h+=dtab("t|"+ANA,["Elemző","Időtáv","Várakozás","Változás","Dátum","Forrás"],rows,function(x){var v=x.v,rec=v.changed&&dago(v.changed)<=14;
return '<tr><td>'+x.a.name+'<small>'+vt(v)+'</small></td><td>'+(v.horizon||'–')+'</td><td><b>'+fv(ANA,v.value)+'</b></td><td>'+(v.prev!=null?'<span class="'+(v.value>v.prev?'an-up':'an-dn')+'">'+fv(ANA,v.prev)+' → '+fv(ANA,v.value)+'</span> ('+dshort(v.changed)+')'+(rec?'<span class="nb">Frissült</span>':''):'–')+'</td><td>'+dshort(v.d)+'</td><td>'+srcCell(v)+'</td></tr>'})}
var st=all.filter(function(x){return kd(x)=="stance"});
if(st.length){h+='<h3>Álláspontok (emelt/csökkentett súly, bullish/bearish)</h3>'+dtab("st",["Elemző","Eszköz","Álláspont","Változás","Dátum","Forrás"],st,function(x){var v=x.v,rec=v.changed&&dago(v.changed)<=14;
return '<tr><td>'+x.a.name+'<small>'+vt(v)+'</small></td><td>'+ANL[v.asset]+'</td><td><b class="'+(v.value>0?'an-up':v.value<0?'an-dn':'')+'">'+stl(v.lab)+'</b></td><td>'+(v.prev!=null?stl(v.plab)+' → '+stl(v.lab)+' ('+dshort(v.changed)+')'+(rec?'<span class="nb">Frissült</span>':''):'–')+'</td><td>'+dshort(v.d)+'</td><td>'+srcCell(v)+'</td></tr>'})}
var nt=all.filter(function(x){return kd(x)=="note"});
if(nt.length){h+='<h3>Nyilatkozatok a piaci kilátásokról (szám nélkül)</h3>'+dtab("nt",["Elemző","Nyilatkozat","Dátum","Forrás"],nt,function(x){var v=x.v;return '<tr><td>'+x.a.name+'</td><td style="text-align:left">'+vt(v)+'</td><td>'+dshort(v.d)+'</td><td>'+srcCell(v)+'</td></tr>'})}
el.innerHTML=h}
var STA=null,JOBS=[["news","Hírgyűjtés","óránként",3],["analysts","Elemzői várakozások","háromóránként",8],["calendar","Gazdasági naptár","hétköznap este",80],["history","Historikus statisztika és árak","hétköznap este",80]];
function he(t){return String(t).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")}
function ageH(t){return (Date.now()-new Date(t).getTime())/36e5}
function ago(t){var h=ageH(t);return h<1?Math.max(1,Math.round(h*60))+" perce":h<48?Math.round(h)+" órája":Math.round(h/24)+" napja"}
function stState(j,limit){if(!j)return["none","Még nem futott"];if(!j.ok)return["err","Hiba"];if(ageH(j.run)>limit)return["err","Elavult"];if(j.warn&&j.warn.length)return["warn","Figyelmeztetés"];return["ok","Rendben"]}
function stBad(){if(!STA)return 0;return JOBS.filter(function(d){return stState(STA.jobs[d[0]],d[3])[0]=="err"}).length}
function stRender(){var el=$("st");if(VIEW!="st"){el.innerHTML="";return}
var h='<h2 class="dt">Rendszerállapot</h2>';
if(!STA){el.innerHTML=h+'<p class="note">Még nincs állapotadat. Az első futás után jelenik meg (Actions → Deploy → Run workflow).</p>';return}
h+=JOBS.map(function(d){var j=STA.jobs[d[0]],s=stState(j,d[3]);
var c='<div class="job"><h3>'+d[1]+' <span class="pill '+s[0]+'">'+s[1]+'</span></h3><p class="note">Ütemezés: '+d[2]+(j?'. Utolsó futás: '+ago(j.run)+' ('+j.sec+' mp).'+(j.ok?'':' Utolsó sikeres: '+(j.last_ok?ago(j.last_ok):'még nem volt')+'.'):'.')+'</p>';
if(j){if(j.metrics&&j.metrics.length)c+='<ul>'+j.metrics.map(function(m){return '<li>'+he(m[0])+': <b>'+he(m[1])+'</b></li>'}).join("")+'</ul>';
if(j.warn&&j.warn.length)c+='<ul class="warns">'+j.warn.map(function(w){return '<li>'+he(w)+'</li>'}).join("")+'</ul>';
if(j.info&&j.info.length)c+='<details class="more"><summary>Napló utolsó sorai</summary><p class="note">'+j.info.map(he).join('<br>')+'</p></details>'}
return c+'</div>'}).join("");
el.innerHTML=h}
function sm(x){var a=x.split("§");if(a.length<3)return '<p>'+x+'</p>';return ["Mi történt","Miért fontos a piacnak","Mire figyelj"].map(function(l,i){return '<p><b>'+l+':</b> '+a[i]+'</p>'}).join("")}
function pick(i){CUR=i;DAY=N[i].d;render()}
function setTF(k){TF=k;render()}
function setAS(k){AS=k;render()}
function setSS(k){SS=k;render()}
function render(){
viewBar();anRender();stRender();
var ids=byDay(DAY),tp=ids.length?N[ids[0]]:null,h='<h2 class="dt">'+(rl(DAY)?rl(DAY)+' · ':'')+dt(DAY)+'</h2>';
if(!NEWS)h+='<p class="note">Hírek betöltése…</p>';else if(!N.length)h+='<p class="note">Még nincs gyűjtött hír. Az első sikeres hírgyűjtés után jelennek meg.</p>';
var it=function(i){var n=N[i],tp=i==ids[0];return '<button class="item'+(tp?' feat':'')+' k'+n.rk+'" aria-current="'+(CUR==i)+'" onclick="pick('+i+')"><span>'+(tp?'<strong class="top">Legfontosabb hír</strong> · ':'')+n.time+' '+rb(n.rk)+'</span><b>'+n.title+'</b></button>'};
var byT=function(a,b){return N[b].time>N[a].time?1:N[b].time<N[a].time?-1:0};
var grp=function(key,list){if(!list.length)return '<p class="note">Nincs jelentős hír.</p>';
var top=list.slice().sort(function(a,b){return N[b].rk-N[a].rk||byT(a,b)}).slice(0,4),
rest=list.filter(function(i){return top.indexOf(i)<0}).sort(byT),
ft=top.indexOf(ids[0])>=0?[ids[0]]:[],
shown=ft.concat(top.filter(function(i){return ft.indexOf(i)<0}).sort(byT)),
k=DAY+"|"+key,open=OPEN[k]||rest.indexOf(CUR)>=0;
return shown.map(it).join("")+(rest.length?'<details class="more"'+(open?' open':'')+' ontoggle="OPEN[\''+k+'\']=this.open"><summary>Összes hír megtekintése (+'+rest.length+')</summary>'+rest.map(it).join("")+'</details>':'')};
var cnt=function(list){return list.length>4?' <span class="cnt">('+list.length+')</span>':''};
TY.forEach(function(t){var l=ids.filter(function(i){return N[i].t==t});h+='<h3>'+(t=="AI"?"AI hírek":t)+cnt(l)+'</h3>'+grp(t,l)});
var ot=ids.filter(function(i){return TY.indexOf(N[i].t)<0});if(ot.length)h+='<h3>Egyéb fontos hírek'+cnt(ot)+'</h3>'+grp("Egyéb",ot);
$("day").innerHTML=h;
var f=VM.getFullYear(),m=VM.getMonth(),lead=(new Date(f,m,1).getDay()+6)%7,nd=new Date(f,m+1,0).getDate(),o,l;
h='<div class="calh"><b>'+VM.toLocaleDateString("hu-HU",{year:"numeric",month:"long"})+'</b><div class="seg"><button onclick="mv(-1)" aria-label="Előző hónap">‹</button><button onclick="goDay(0)">Ma</button><button onclick="mv(1)" aria-label="Következő hónap">›</button></div></div><div class="grid">';
["H","K","Sze","Cs","P","Szo","V"].forEach(function(x){h+='<small>'+x+'</small>'});
for(var q=0;q<lead;q++)h+='<span></span>';
for(var dd=1;dd<=nd;dd++){o=Math.round((new Date(f,m,dd)-T0)/864e5);l=byDay(o);h+='<button class="dc'+(o==0?' td':'')+'" aria-current="'+(o==DAY)+'" aria-label="'+dt(o)+'" onclick="goDay('+o+')"><span>'+dd+'</span>'+(l.length?'<i class="dot r'+N[l[0]].rk+'"></i>':(DAYS[ky(f,m,dd)]?'<i class="dot r'+DAYS[ky(f,m,dd)]+'"></i>':''))+'</button>'}
h+='</div><p class="note">A jelölés színe a nap legfontosabb hírének fontosságát mutatja: '+rb(3)+' '+rb(2)+' '+rb(1)+'. Egy napra kattintva jelennek meg a hírei.</p>';
$("cal").innerHTML=h+loaderBox();
var el=$("detail");
if(CUR<0){el.innerHTML='<p class="note" style="margin:0">Válassz egy hírt a bal oldalon.</p>';return}
var n=N[CUR];
if(!n.imp){el.innerHTML=plainDetail(n);return}
if(CUR!==LA){LA=CUR;AS=am(n.imp.map(Math.abs));SS=am(n.st.map(function(s){return Math.abs(s[1])}))}
var im=n.imp.map(function(v,j){return sc(v,TF,j)}),sv=n.st.map(function(s,j){return sc(s[1],TF,j+6)}),mx=Math.max.apply(null,im.concat(sv).map(Math.abs))||1;
h=headHtml(n);
h+='<div class="seg" role="group" aria-label="Időablak">'+TN.map(function(x,k){return '<button aria-pressed="'+(k==TF)+'" onclick="setTF('+k+')">'+x+'</button>'}).join("")+'</div>';
h+='<h3>Várható hatás, '+TN[TF]+'</h3><div class="rows">';
A.forEach(function(a,k){h+='<div class="r"><span class="n">'+a+'</span>'+bar(im[k],mx)+'<span class="v '+cls(im[k])+'">'+pc(im[k])+'</span></div>'});
h+='</div><p class="note">Megbízhatóság: '+n.conf+'</p>'+chart("Eszköz becsült árfolyama az esemény után",A,AS,"setAS",im[AS],AS*2+CUR);
if(n.st.length){h+='<h3>Érintett részvények, '+TN[TF]+'</h3><div class="rows">';
n.st.forEach(function(s,j){h+='<div class="r"><span class="n">'+s[0]+'</span>'+bar(sv[j],mx)+'<span class="v '+cls(sv[j])+'">'+pc(sv[j])+'</span></div><div class="note" style="margin:-4px 0 4px 74px">'+s[2]+'</div>'});
h+='</div>'+chart("Részvény becsült árfolyama az esemény után",n.st.map(function(s){return s[0]}),SS,"setSS",sv[SS],SS*3+CUR+1)}
if(n.rk>=2){h+=rxBox(n);h+=realChart(n)}
if(n.evs){h+=realBox(n);if(REAL){el.innerHTML=h;return}}
if(!n.hd){el.innerHTML=h;return}
h+='<h3>Múltbeli hasonló események, '+TN[TF]+'</h3><div class="tw"><table><tr><th>Időpont</th>'+n.hd.map(function(x){return '<th>'+x+'</th>'}).join("")+'</tr>';
n.h.forEach(function(r,ri){h+='<tr><td>'+r[0]+'</td><td>'+r[1]+'</td>';for(var k=2;k<r.length;k++){var v=sc(r[k],TF,ri+k);h+='<td class="'+cls(v)+'">'+pc(v)+'</td>'}h+='</tr>'});
el.innerHTML=h+'</table></div><p class="note">'+n.hn+'</p>'}
try{var sv=localStorage.getItem("real");if(sv)REAL=JSON.parse(sv)}catch(e){}
goDay(0);
// automatikus betöltés: a GitHub Actions által napi rendszerességgel frissített adatfájl
fetch("data/page_data.json",{cache:"no-store"}).then(function(r){return r.ok?r.json():null}).then(function(j){if(j&&j.stats&&j.events){REAL=j;AUTO=true;RMSG="";render()}}).catch(function(){});
fetch("data/days.json",{cache:"no-store"}).then(function(r){return r.ok?r.json():null}).then(function(j){if(j){DAYS=j;render()}}).catch(function(){});
fetch("data/news.json",{cache:"no-store"}).then(function(r){return r.ok?r.json():null}).then(function(j){if(j&&j.items)useNews(j);else{NEWS=true;render()}}).catch(function(){NEWS=true;render()});
fetch("data/analysts.json",{cache:"no-store"}).then(function(r){return r.ok?r.json():null}).then(function(j){if(j&&j.analysts){AN=j;render()}}).catch(function(){});
fetch("data/status.json",{cache:"no-store"}).then(function(r){return r.ok?r.json():null}).then(function(j){if(j&&j.jobs){STA=j;render()}}).catch(function(){});
