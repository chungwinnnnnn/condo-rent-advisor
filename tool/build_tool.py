"""Build tool/owner_tool.html: map-first owner tool (Leaflet + OpenStreetMap/CARTO tiles, no API key).

Run from repo root after notebooks/02_models.py and tool/geocode_areas.py:  python tool/build_tool.py
The page re-implements src/condo_rent/decision.py in JavaScript; the numbers printed below must match the page.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.decision import CASES, PARAMS, Unit, chance_full_pays, evaluate  # noqa: E402

coords = [r for r in csv.DictReader(open(ROOT / "tool" / "area_coords.csv")) if r["lat"]]
PINS = [dict(area=r["area"], region=r["region"], n=int(r["n"]), lat=round(float(r["lat"]), 4), lon=round(float(r["lon"]), 4))
        for r in coords if r["area"] in PARAMS["area"] and int(r["n"]) >= 10 and r["area"] != "Others"]
P = {k: PARAMS[k] for k in ["intercept", "log_size", "rooms", "bathroom", "parking", "smearing", "fur",
                            "property_type", "fac", "range_log", "premium", "cpi_uplift", "cpi_month"]}
P["area"] = {p["area"]: PARAMS["area"].get(p["area"], 0.0) for p in PINS}
P["types"] = ["Condominium", "Apartment", "Service Residence", "Flat"]
P["cases"] = CASES

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Rent & Furnish Check</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
:root{--bg:#f7f5f1;--card:#fff;--ink:#16181d;--ink2:#5f646d;--line:#e7e3dc;--accent:#1f6feb;--s1:#257de0;--s2:#f47230;--s3:#00b894;--good:#0a7d23;--bad:#c0362c;--pill:#fff}
*{box-sizing:border-box}html,body{margin:0;height:100%}
body{font:15px/1.45 Manrope,system-ui,sans-serif;background:var(--bg);color:var(--ink)}
.num,.big,h1{font-family:"Bricolage Grotesque",Manrope,system-ui,sans-serif}
.app{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(380px,1fr);height:100vh}
@media(max-width:900px){.app{grid-template-columns:1fr;height:auto}#map{height:52vh}}
#map{height:100%;border-right:1px solid var(--line)}
.panel{overflow:auto;padding:22px 26px 40px}
h1{font-size:26px;font-weight:800;letter-spacing:-.02em;margin:0}
.sub{color:var(--ink2);margin:2px 0 18px}
.place{font:700 20px/1.2 "Bricolage Grotesque",sans-serif;margin:0 0 2px}.place small{font:500 13px Manrope;color:var(--ink2)}
.basics{display:flex;gap:14px;align-items:flex-end;margin:14px 0 18px;flex-wrap:wrap}
.field label{display:block;font-size:12px;color:var(--ink2);margin-bottom:4px;font-weight:600}
.field input{width:110px;padding:9px 10px;border:1px solid var(--line);border-radius:10px;font:600 16px Manrope;background:var(--card)}
.seg{display:flex;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:var(--card)}
.seg button{border:0;background:none;padding:9px 14px;font:600 15px Manrope;cursor:pointer;color:var(--ink)}
.seg button.on{background:var(--ink);color:#fff}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px}
.card.hero{grid-column:1/-1;display:flex;justify-content:space-between;align-items:center;gap:12px}
.lab{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--ink2)}
.big{font-size:40px;font-weight:800;letter-spacing:-.03em;line-height:1.05;margin-top:4px}
.mid{font-size:28px;font-weight:800;letter-spacing:-.02em;margin-top:4px}
.small{font-size:13px;color:var(--ink2);margin-top:4px}
.tag{display:inline-block;padding:6px 12px;border-radius:999px;font:700 14px Manrope;white-space:nowrap}
.tag.yes{background:#e3f4e6;color:var(--good)}.tag.no{background:#fbe6e3;color:var(--bad)}
.chart{margin-top:12px}.chart h3{margin:0 0 6px;font-size:13px;font-weight:700;color:var(--ink2)}
details{margin-top:18px;background:var(--card);border:1px solid var(--line);border-radius:16px}
summary{cursor:pointer;padding:14px 18px;font-weight:700;list-style:none}summary::after{content:"＋";float:right;color:var(--ink2)}
details[open] summary::after{content:"－"}
.adv{padding:0 18px 16px;display:grid;grid-template-columns:1fr 1fr;gap:10px 14px}
.adv h4{grid-column:1/-1;margin:10px 0 0;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--ink2)}
.adv label{font-size:13px;color:var(--ink2);display:block;margin-bottom:3px}
.adv input[type=number],.adv select{width:100%;padding:7px 9px;border:1px solid var(--line);border-radius:8px;font:500 14px Manrope;background:var(--card)}
.chk{display:flex;gap:8px;align-items:center;font-size:14px}
.presets{grid-column:1/-1;display:flex;gap:6px}.presets button{flex:1;padding:8px;border:1px solid var(--line);border-radius:8px;background:var(--card);font:600 13px Manrope;cursor:pointer}
.presets button.on{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}
.foot{font-size:12px;color:var(--ink2);margin-top:16px}
.pin{background:var(--pill);border:1px solid #d8d3ca;border-radius:999px;padding:3px 8px;font:700 12px Manrope;color:var(--ink);white-space:nowrap;box-shadow:0 1px 3px #0002;transform:translate(-50%,-50%);display:inline-block;cursor:pointer}
.pin.thin{opacity:.55;font-weight:600}.pin.sel{background:var(--ink);color:#fff;border-color:var(--ink);z-index:1000;transform:translate(-50%,-50%) scale(1.12)}
.leaflet-div-icon{background:none;border:0}.dot{display:inline-block;width:9px;height:9px;border-radius:50%;background:#16181d;opacity:.45;border:2px solid #fff;transform:translate(-50%,-50%);cursor:pointer}
.tip{position:fixed;pointer-events:none;background:#fff;border:1px solid var(--line);border-radius:8px;padding:6px 9px;font-size:12px;display:none;box-shadow:0 2px 8px #0002;z-index:2000}
</style></head><body>
<div class="app">
 <div id="map" aria-label="Map of areas with estimated rents"></div>
 <div class="panel">
  <h1>Rent &amp; Furnish Check</h1>
  <div class="sub">Pick an area on the map. Enter size and bedrooms.</div>
  <div class="place" id="place"></div>
  <div class="basics">
   <div class="field"><label for="size">Size, sq ft</label><input id="size" type="number" min="300" max="3000" step="10" value="900"></div>
   <div class="field"><label>Bedrooms</label><div class="seg" id="rooms"></div></div>
  </div>
  <div class="cards">
   <div class="card hero"><div><div class="lab">List it as</div><div class="mid" id="best"></div><div class="small" id="bestSub"></div></div><span class="tag" id="decTag"></span></div>
   <div class="card"><div class="lab">Ask</div><div class="big num" id="rent"></div><div class="small" id="range"></div></div>
   <div class="card"><div class="lab">Furnish only if under</div><div class="big num" id="be"></div><div class="small" id="beSub"></div></div>
   <div class="card" style="grid-column:1/-1">
    <div class="chart"><h3 id="c1t">Chance full furnishing pays, by furniture budget</h3><svg id="c1" width="100%" height="150" role="img" aria-label="Chance furnishing pays by budget"></svg></div>
    <div class="chart"><h3 id="c2t">Expected gain vs leaving it empty, 24 months</h3><svg id="c2" width="100%" height="104" role="img" aria-label="Gain by option"></svg></div>
   </div>
  </div>
  <details id="advd"><summary>Fine-tune</summary><div class="adv">
   <h4>Unit</h4>
   <div><label for="type">Property type</label><select id="type"></select></div>
   <div><label for="bath">Bathrooms</label><input id="bath" type="number" min="1" max="5" value="2"></div>
   <div><label for="park">Parking bays</label><input id="park" type="number" min="0" max="4" value="1"></div><div></div>
   <h4>Building</h4>
   <div class="chk"><input type="checkbox" id="pool" checked><label for="pool" style="margin:0">Pool</label></div>
   <div class="chk"><input type="checkbox" id="gym" checked><label for="gym" style="margin:0">Gym</label></div>
   <div class="chk"><input type="checkbox" id="sec" checked><label for="sec" style="margin:0">Security</label></div>
   <div class="chk"><input type="checkbox" id="rail"><label for="rail" style="margin:0">Near public transport (MRT/LRT/KTM)</label></div>
   <h4>Furniture: the biggest lever</h4>
   <div><label for="cfull">Your full-package quote (RM)</label><input id="cfull" type="number" step="500"></div>
   <div><label for="cpart">Partial + aircon (RM)</label><input id="cpart" type="number" step="500"></div>
   <div><label for="life">Lasts (years)</label><input id="life" type="number" min="1" max="10" step="0.5"></div><div></div>
   <h4>Market</h4>
   <div class="presets" id="presets"></div>
   <div><label for="eE">Empty months: empty unit</label><input id="eE" type="number" step="0.5" min="0"></div>
   <div><label for="eF">Empty months: furnished</label><input id="eF" type="number" step="0.5" min="0"></div>
   <div><label for="agreed">Agreed rent, % of asking</label><input id="agreed" type="number" min="80" max="105"></div>
   <div><label for="hz">Horizon (months)</label><input id="hz" type="number" min="6" max="60" step="6"></div>
  </div></details>
  <div class="foot">Estimates from 13,626 mudah.my listings (Mar 2023) adjusted to __CPI__ (DOSM rent index, +__UPL__%). Furnishing effect measured inside the same buildings in Cheras/Kajang. Zoom in for more areas. Faded pins: fewer than 40 listings, less sure. Not in the data: how fast units let, condition, floor, view.</div>
 </div>
</div>
<div class="tip" id="tip"></div>
<script>
const P=__PARAMS__, PINS=__PINS__;
const OPT=["empty","partial_aircon","full"],LBL={empty:"Empty",partial_aircon:"Partly furnished",full:"Fully furnished"},COL={empty:"var(--s1)",partial_aircon:"var(--s2)",full:"var(--s3)"};
const $=id=>document.getElementById(id),rm=x=>"RM "+Math.round(x).toLocaleString("en-MY"),k=x=>"RM "+(x/1000).toFixed(x<10000?1:0)+"k";
let sel=PINS.find(p=>p.area==="Cheras"&&p.region==="Kuala Lumpur")||PINS[0],rooms=3,scen="base";
function U(area){return{area,type:$("type").value,size:+$("size").value||900,rooms,bath:+$("bath").value,park:+$("park").value,pool:+$("pool").checked,gym:+$("gym").checked,sec:+$("sec").checked,rail:+$("rail").checked}}
function C(){return{cost:{empty:0,partial_aircon:+$("cpart").value,full:+$("cfull").value},life_years:+$("life").value,agreed_ratio:+$("agreed").value/100,empty_months:{empty:+$("eE").value,partial_aircon:+$("eE").value,full:+$("eF").value},horizon:+$("hz").value}}
function emptyRent(u){const f=P.fac;return Math.exp(P.intercept+P.log_size*Math.log(u.size)+P.rooms*u.rooms+P.bathroom*u.bath+P.parking*u.park+P.fur["Not Furnished"]+(P.property_type[u.type]||0)+(P.area[u.area]||0)+f.fac_swimming_pool*u.pool+f.fac_gymnasium*u.gym+f.fac_security*u.sec+f.near_rail*u.rail+P.smearing)}
function evaluate(u,c){const base=emptyRent(u)*P.cpi_uplift*c.agreed_ratio,share=Math.min(1,c.horizon/(12*c.life_years)),o={};
 for(const x of OPT){const pr=x==="empty"?0:P.premium.cheras_kajang[x].pct,rent=base*(1+pr),inc=rent*(c.horizon-c.empty_months[x]);o[x]={rent,inc,cost:c.cost[x],net:inc-c.cost[x]*share}}
 for(const x of OPT)o[x].be=Math.max(0,(o[x].inc-o.empty.inc)/share);o.best=OPT.reduce((a,b)=>o[b].net>o[a].net?b:a);return o}
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function chance(u,c,quote,n=3000){const r=rng(42),pr=P.premium.cheras_kajang.full,se=(pr.hi-pr.lo)/3.92,e=emptyRent(u)*P.cpi_uplift,hz=c.horizon,eE=c.empty_months.empty,d=eE-c.empty_months.full;let pos=0,gp=0,gn=0,np=0;
 for(let i=0;i<n;i++){const z=Math.sqrt(-2*Math.log(r()+1e-12))*Math.cos(2*Math.PI*r()),prem=pr.pct+se*z,life=Math.max(1,c.life_years-1+2*r()),ag=c.agreed_ratio-.03+.06*r(),eF=eE-Math.max(0,d-.5+r()),b=e*ag;
  const g=b*(1+prem)*(hz-eF)-b*(hz-eE)-quote*Math.min(1,hz/(12*life));if(g>0){pos++;gp+=g}else{np++;gn-=g}}
 const p=pos/n,lw=np?gn/np:0,gr=pos?gp/pos:0;return{p,cut:lw+gr>0?lw/(lw+gr):.5,eg:(gp-gn)/n}}
// ---- map
const map=L.map("map",{zoomControl:true}).setView([3.10,101.66],11);
const ESRI="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/";
L.tileLayer(ESRI+"World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",{attribution:"Tiles &copy; Esri &mdash; Esri, HERE, Garmin, &copy; OpenStreetMap contributors",maxZoom:16}).addTo(map);
L.tileLayer(ESRI+"World_Light_Gray_Reference/MapServer/tile/{z}/{y}/{x}",{maxZoom:16}).addTo(map);
const markers=PINS.map(p=>{const m=L.marker([p.lat,p.lon],{icon:L.divIcon({html:"",className:""})}).addTo(map);m.on("click",()=>{sel=p;render()});return m});
function decide(u,c,n=3000){const o=evaluate(u,c),me=chance(u,c,c.cost.full,n);
 o.me=me;o.best=me.p>me.cut?"full":(o.partial_aircon.net>o.empty.net?"partial_aircon":"empty");return o}
function pins(c){const z=map.getZoom();PINS.forEach((p,i)=>{const show=p===sel||z>=13||(z>=12&&p.n>=30)||p.n>=150;
 if(!show){markers[i].setIcon(L.divIcon({className:"",html:`<span class="dot" title="${p.area}: zoom in"></span>`}));markers[i].setZIndexOffset(-100);return}
 const o=decide(U(p.area),c,600),cls="pin"+(p.n<40?" thin":"")+(p===sel?" sel":"");
 markers[i].setIcon(L.divIcon({className:"",html:`<span class="${cls}" title="${p.area}, ${p.region}: ${p.n} listings">${k(o[o.best].rent)}</span>`}));markers[i].setZIndexOffset(p===sel?1000:p.n)})}
map.on("zoomend",()=>pins(C()));
// ---- charts (inline SVG)
function chart1(u,c,o){const s=$("c1"),W=s.clientWidth||520,H=150,l=40,r=12,t=10,b=26,xs=q=>l+(q-5000)/(30000-5000)*(W-l-r),ys=p=>t+(1-p)*(H-t-b);
 let pts=[];for(let q=5000;q<=30000;q+=1000){const x=chance(u,c,q,1200);pts.push([q,x.p])}
 const me=chance(u,c,c.cost.full);let g=`<line x1="${l}" x2="${W-r}" y1="${ys(.5)}" y2="${ys(.5)}" stroke="var(--line)"/>`;
 [0,.5,1].forEach(v=>g+=`<text x="${l-6}" y="${ys(v)+4}" font-size="11" text-anchor="end" fill="var(--ink2)">${v*100}%</text>`);
 [5000,10000,15000,20000,25000,30000].forEach(q=>g+=`<text x="${xs(q)}" y="${H-8}" font-size="11" text-anchor="${q===30000?"end":q===5000?"start":"middle"}" fill="var(--ink2)">${k(q)}</text>`);
 g+=`<polyline fill="none" stroke="var(--s3)" stroke-width="2.5" points="${pts.map(([q,p])=>xs(q)+","+ys(p)).join(" ")}"/>`;
 g+=`<circle cx="${xs(Math.min(30000,Math.max(5000,c.cost.full)))}" cy="${ys(me.p)}" r="6" fill="var(--ink)" stroke="#fff" stroke-width="2"/>`;
 const px=xs(Math.min(30000,Math.max(5000,c.cost.full))),py=ys(me.p),right=px>W-130,ly=me.p>0.8?py+20:py-10;
 g+=`<text x="${right?px-10:px+10}" y="${ly}" text-anchor="${right?"end":"start"}" font-size="12" font-weight="700" fill="var(--ink)" paint-order="stroke" stroke="#fff" stroke-width="4">Your quote: ${Math.round(me.p*100)}%</text>`;
 s.innerHTML=g;return me}
function chart2(o,c){const s=$("c2"),W=s.clientWidth||520,l=130,r=70,gv=OPT.map(x=>x==="full"?o.me.eg:o[x].net-o.empty.net),M=Math.max(1,...gv.map(Math.abs)),mid=l+(W-l-r)/2,sc=(W-l-r)/2/M;let g=`<line x1="${mid}" x2="${mid}" y1="0" y2="100" stroke="var(--ink2)"/>`;
 OPT.forEach((x,i)=>{const y=6+i*32,v=gv[i],w=Math.abs(v)*sc,x0=v>=0?mid:mid-w;g+=`<text x="0" y="${y+15}" font-size="13" fill="var(--ink)">${LBL[x]}${x===o.best?" ★":""}</text>`;
  if(x!=="empty")g+=`<rect x="${x0}" y="${y}" width="${Math.max(2,w)}" height="20" rx="4" fill="${COL[x]}"><title>${LBL[x]}: ${v>=0?"+":"−"}${rm(Math.abs(v))}</title></rect>`;
  g+=`<text x="${W-2}" y="${y+15}" font-size="13" font-weight="700" text-anchor="end" fill="var(--ink)">${x==="empty"?"baseline":(v>=0?"+":"−")+k(Math.abs(v))}</text>`});s.innerHTML=g}
function render(){const c=C(),u=U(sel.area),o=decide(u,c),b=o[o.best];
 $("place").innerHTML=`${sel.area}, ${sel.region==="Kuala Lumpur"?"KL":sel.region} <small>· ${sel.n} listings${sel.n<40?" · thin data, less sure":""}</small>`;
 $("best").textContent=LBL[o.best];$("bestSub").textContent=o.best==="empty"?"Furniture won't pay back":(o.best==="full"?Math.round(o.me.p*100)+"% chance it pays (needs "+Math.round(o.me.cut*100)+"%)":"Cheaper option that still beats empty");
 $("rent").textContent=rm(b.rent);$("range").textContent="per month · 8 in 10 between "+k(b.rent*Math.exp(P.range_log[0]))+"–"+k(b.rent*Math.exp(P.range_log[1]));
 $("be").textContent=k(o.full.be);chart1(u,c,o);const me=o.me,ok=o.best==="full";
 $("beSub").textContent=`Your quote ${k(c.cost.full)}: ${Math.round(me.p*100)}% chance it pays`;
 $("decTag").className="tag "+(ok?"yes":"no");$("decTag").textContent=ok?"✓ Full furnishing pays":"✗ Full furnishing doesn't pay";
 chart2(o,c);pins(c)}
function setCase(n){scen=n;const c=JSON.parse(JSON.stringify(P.cases[n]));$("cfull").value=c.cost.full;$("cpart").value=c.cost.partial_aircon;$("life").value=c.life_years;$("agreed").value=Math.round(c.agreed_ratio*100);$("eE").value=c.empty_months.empty;$("eF").value=c.empty_months.full;$("hz").value=24;
 document.querySelectorAll("#presets button").forEach(b=>b.classList.toggle("on",b.dataset.c===n));render()}
$("type").innerHTML=P.types.map(t=>`<option>${t}</option>`).join("");
$("rooms").innerHTML=[1,2,3,4].map(n=>`<button data-n="${n}" class="${n===rooms?"on":""}">${n}</button>`).join("");
$("rooms").querySelectorAll("button").forEach(b=>b.onclick=()=>{rooms=+b.dataset.n;$("rooms").querySelectorAll("button").forEach(x=>x.classList.toggle("on",x===b));render()});
$("presets").innerHTML=[["low","Cautious"],["base","Base"],["high","Favourable"]].map(([k,l])=>`<button data-c="${k}">${l}</button>`).join("");
$("presets").querySelectorAll("button").forEach(b=>b.onclick=()=>setCase(b.dataset.c));
document.querySelectorAll("input,select").forEach(e=>e.addEventListener("input",render));window.addEventListener("resize",render);
setCase("base");
</script></body></html>"""

html = (HTML.replace("__PARAMS__", json.dumps(P, default=float)).replace("__PINS__", json.dumps(PINS))
        .replace("__CPI__", PARAMS["cpi_month"]).replace("__UPL__", f"{(PARAMS['cpi_uplift'] - 1) * 100:.1f}"))
(ROOT / "tool" / "owner_tool.html").write_text(html)
u = Unit("Unit 1", "Cheras", size_sqft=900, rooms=3, bathroom=2)
r = evaluate(u, "base")
print(f"Python check, Cheras 900 sq ft 3-room base: best={r['best']} rent={r[r['best']]['rent']:.0f} "
      f"breakeven={r['full']['breakeven_cost']:.0f} chance@15k={chance_full_pays(u, 15000)['p']:.2f}")
print(f"wrote tool/owner_tool.html with {len(PINS)} map pins")
