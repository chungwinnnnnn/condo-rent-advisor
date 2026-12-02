"""Build tool/owner_tool.html: a self-contained page (no external scripts, no map tiles), so it works offline
and can be hosted as a Claude artifact. The map is drawn from geoBoundaries district outlines (CC BY 3.0).

Run from repo root after notebooks/02_models.py:  python tool/build_tool.py
The page re-implements src/condo_rent/decision.py in JavaScript; the Python check printed below must match it.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.decision import CASES, PARAMS, Unit, chance_full_pays, evaluate  # noqa: E402

# ---------------------------------------------------------------- map geometry (km grid; y grows southwards)
LAT0, LON0, KX, KY = 3.80, 101.00, 110.8, 111.0
proj = lambda lat, lon: (round((lon - LON0) * KX, 1), round((LAT0 - lat) * KY, 1))
geo = json.loads((ROOT / "tool" / "districts_klang_valley.geojson").read_text())
paths = []
for f in geo["features"]:
    g = f["geometry"]
    polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    d = ""
    for poly in polys:
        for ring in poly:
            pts = [proj(lat, lon) for lon, lat in ring]
            d += "M" + "L".join(f"{x},{y}" for x, y in pts) + "Z"
    paths.append({"name": f["properties"]["shapeName"], "d": d})

coords = [r for r in csv.DictReader(open(ROOT / "tool" / "area_coords.csv")) if r["lat"]]
PINS = []
for r in coords:
    if r["area"] in PARAMS["area"] and int(r["n"]) >= 10 and r["area"] != "Others":
        x, y = proj(float(r["lat"]), float(r["lon"]))
        PINS.append(dict(area=r["area"], region=r["region"], n=int(r["n"]), x=x, y=y))

P = {k: PARAMS[k] for k in ["intercept", "log_size", "rooms", "bathroom", "parking", "smearing", "fur",
                            "property_type", "fac", "range_log", "premium", "cpi_uplift", "cpi_month"]}
P["area"] = {p["area"]: PARAMS["area"].get(p["area"], 0.0) for p in PINS}
P["types"] = ["Condominium", "Apartment", "Service Residence", "Flat"]
P["cases"] = CASES
xs_, ys_ = [q["x"] for q in PINS], [q["y"] for q in PINS]
pad = 4
VIEW = [min(xs_) - pad, min(ys_) - pad, max(xs_) - min(xs_) + 2 * pad, max(ys_) - min(ys_) + 2 * pad]

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Condo Rent & Furnish Check</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
/* VOICE  calm money tool: verdict first, three big numbers, two honest charts
   IDEA   a transit map: areas are stops; you pick your stop once, then ride the numbers
   PICTURE the Klang Valley drawn as district shapes with rent pills; it folds to a strip once you choose
   COLOUR white ground, black ink; metro blue (empty), amber (partly), green (fully), red only for "doesn't pay"
   TYPE   Figtree 800 for figures and titles, Figtree for text; LAYOUT one column: map band, inputs row, results */
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0e1116);--ink:light-dark(#121417,#eef0f3);--ink2:light-dark(#5d636c,#9aa1ab);
--line:light-dark(#e4e6ea,#262b33);--card:light-dark(#ffffff,#141920);--land:light-dark(#eef0f3,#161b22);--edge:light-dark(#c9cdd4,#353c46);
--blue:#0a5cff;--amber:#ffb400;--green:#00a05a;--red:#e6261f;--pill:light-dark(#ffffff,#1d232c)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Figtree,system-ui,sans-serif;overflow-x:clip}
.wrap{position:relative;max-width:1120px;margin:0 auto;padding:clamp(18px,3vw,36px) max(4vw,16px) 48px}
.themebtn{position:absolute;top:clamp(18px,3vw,36px);right:max(4vw,16px);width:44px;height:44px;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer;display:grid;place-items:center;padding:0}
.themebtn:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
h1{padding-right:60px;font-size:clamp(28px,4vw,40px);line-height:1.05;font-weight:800;letter-spacing:-.02em;margin:0 0 6px;text-wrap:balance}
.lede{color:var(--ink2);margin:0 0 18px}
.mapcard{position:relative;border:1px solid var(--line);border-radius:18px;overflow:hidden;background:var(--land);height:440px;transition:height .7s cubic-bezier(.65,0,.35,1)}
.mapcard.small{height:132px}
@media(prefers-reduced-motion:reduce){.mapcard{transition:none}}
.mapcard svg{position:absolute;inset:0;width:100%;height:100%;touch-action:none;cursor:grab}
.mapcard svg path{fill:var(--bg);stroke:var(--edge);stroke-width:1;vector-effect:non-scaling-stroke}
.pins{position:absolute;inset:0;pointer-events:none}
.pin{position:absolute;transform:translate(-50%,-50%);pointer-events:auto;border:1px solid var(--edge);background:var(--pill);color:var(--ink);
border-radius:999px;padding:3px 9px;font:700 13px Figtree;white-space:nowrap;cursor:pointer;box-shadow:0 1px 3px #0002}
.pin.thin{opacity:.6}.pin.pend{background:var(--blue);color:#fff;border-color:var(--blue);opacity:1;box-shadow:0 0 0 4px color-mix(in srgb,var(--blue) 30%,transparent)}.pin.sel{background:var(--ink);color:var(--bg);border-color:var(--ink);z-index:3}
.dot{position:absolute;width:10px;height:10px;margin:-5px 0 0 -5px;border-radius:50%;background:var(--ink2);border:2px solid var(--bg);pointer-events:auto;cursor:pointer;padding:0}
.mapbar{position:absolute;left:12px;right:12px;top:12px;display:flex;gap:8px;align-items:center;z-index:4}
.search{flex:1;max-width:340px;height:44px;border:1px solid var(--line);border-radius:12px;padding:0 14px;font:500 16px Figtree;background:var(--card);color:var(--ink)}
.mbtn{height:44px;min-width:44px;border:1px solid var(--line);border-radius:12px;background:var(--card);color:var(--ink);font:700 16px Figtree;cursor:pointer;padding:0 14px}
.mbtn:focus-visible,.search:focus-visible,.seg button:focus-visible,input:focus-visible,.pin:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.zoom{position:absolute;right:12px;bottom:12px;display:flex;flex-direction:column;gap:6px;z-index:4}
.mapcard.small .zoom,.mapcard.small .search{display:none}
.place{position:absolute;left:12px;bottom:12px;z-index:4;font:800 20px/1.1 Figtree;background:var(--card);padding:8px 12px;border-radius:12px;border:1px solid var(--line)}
.place small{display:block;font:500 13px Figtree;color:var(--ink2)}.cf{display:flex;gap:8px;margin-top:10px}.mbtn.go{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.mapcard.small .mapbar{left:auto}
.inputs{display:grid;grid-template-columns:150px auto minmax(0,1fr);gap:18px;align-items:end;margin:20px 0 18px}
@media(max-width:700px){.inputs{grid-template-columns:1fr 1fr}.inputs .q{grid-column:1/-1}}
label.l{display:block;font-size:13px;font-weight:600;color:var(--ink2);margin-bottom:6px}
.num{width:100%;height:44px;border:1px solid var(--line);border-radius:12px;padding:0 12px;font:700 18px Figtree;background:var(--card);color:var(--ink)}
.seg{display:flex;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--card);height:44px}
.seg button{border:0;background:none;color:var(--ink);font:700 16px Figtree;min-width:44px;cursor:pointer}
.seg button.on{background:var(--ink);color:var(--bg)}
.q .row{display:flex;justify-content:space-between;align-items:baseline}.q b{font:800 18px Figtree}
input[type=range]{width:100%;height:44px;accent-color:var(--ink)}
.verdict{display:flex;justify-content:space-between;gap:16px;align-items:center;flex-wrap:wrap;border-top:3px solid var(--ink);padding:16px 0 4px}
.verdict .v{font:800 clamp(26px,3.6vw,36px)/1.05 Figtree;letter-spacing:-.02em}
.verdict .s{color:var(--ink2);margin-top:4px}
.tag{font:700 15px Figtree;padding:8px 14px;border-radius:999px;white-space:nowrap}
.tag.yes{background:color-mix(in srgb,var(--green) 16%,transparent);color:var(--green)}
.tag.no{background:color-mix(in srgb,var(--red) 14%,transparent);color:var(--red)}
.kpis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:16px 0}
@media(max-width:700px){.kpis{grid-template-columns:1fr}}
.k{border:1px solid var(--line);border-radius:16px;padding:14px 16px;background:var(--card)}
.k .t{font-size:13px;font-weight:600;color:var(--ink2)}
.k .n{font:800 clamp(30px,4vw,44px)/1.05 Figtree;letter-spacing:-.03em;margin-top:6px;white-space:nowrap}
.k .s{font-size:13px;color:var(--ink2);margin-top:6px}
.charts{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:14px}
@media(max-width:800px){.charts{grid-template-columns:1fr}}
.ch{border:1px solid var(--line);border-radius:16px;padding:14px 16px;background:var(--card);display:flex;flex-direction:column}
.ch h2{font:700 15px Figtree;margin:0 0 8px}
.fig{position:relative;height:190px}.fig>svg{position:absolute;inset:0;width:100%;height:100%}
.bars{flex:1;display:flex;flex-direction:column;justify-content:center;gap:14px;padding:4px 0}
.bars .r{display:grid;grid-template-columns:minmax(0,1fr);gap:8px}
.bars .rl{display:flex;justify-content:space-between;align-items:baseline;font:600 16px Figtree}.bars .rl b{font:800 18px Figtree;white-space:nowrap}.bars .r.net{border-top:1px solid var(--line);padding-top:12px}.bars .r.net .rl{font-weight:800}.bars .r.net b{font-size:22px}.bars .r.net .tr{height:24px}.bars .rl b.base{font:600 15px Figtree;color:var(--ink2)}
.bars .tr{position:relative;height:18px;background:color-mix(in srgb,var(--line) 45%,transparent);border-radius:6px}.bars .tr i{position:absolute;top:0;bottom:0;border-radius:4px}
.bars .mid{position:absolute;left:50%;top:-4px;bottom:-4px;border-left:1px solid var(--ink2)}
.bars .val{text-align:right;font-weight:700;white-space:nowrap}
details{margin-top:16px;border:1px solid var(--line);border-radius:16px;background:var(--card)}
summary{cursor:pointer;padding:14px 16px;font-weight:700;min-height:44px}
.adv{padding:0 16px 16px;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px 16px}
@media(max-width:700px){.adv{grid-template-columns:1fr 1fr}}
.adv h3{grid-column:1/-1;margin:8px 0 0;font:700 14px Figtree}
.adv label{font-size:13px;color:var(--ink2);display:block;margin-bottom:4px}
.adv input[type=number],.adv select{width:100%;height:44px;border:1px solid var(--line);border-radius:10px;padding:0 10px;font:500 16px Figtree;background:var(--card);color:var(--ink)}
.chk{display:flex;gap:8px;align-items:center;min-height:44px}.chk input{width:20px;height:20px}
.presets{grid-column:1/-1;display:flex;gap:8px;flex-wrap:wrap}.presets button{height:44px;padding:0 16px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);font:600 15px Figtree;cursor:pointer}
.presets button.on{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}
.foot{font-size:13px;color:var(--ink2);margin-top:18px}
</style></head><body><div class="wrap">
<button class="themebtn" id="theme" type="button" aria-label="Switch to dark mode"></button>
<h1>Condo Rent &amp; Furnish Check</h1>
<p class="lede">Your asking rent, and whether furniture pays. Pick your area, then set size, bedrooms and your furniture quote.</p>
<div class="mapcard" id="mc">
 <svg id="map" aria-label="Map of Klang Valley areas with estimated rents"></svg>
 <div class="pins" id="pins"></div>
 <div class="mapbar"><input class="search" id="search" list="areas" placeholder="Search an area, e.g. Kajang" aria-label="Search an area"><datalist id="areas"></datalist>
  <button class="mbtn" id="toggle" type="button">Use this area</button></div>
 <div class="zoom"><button class="mbtn" id="zin" type="button" aria-label="Zoom in">+</button><button class="mbtn" id="zout" type="button" aria-label="Zoom out">−</button></div>
 <div class="place" id="place"></div>
</div>
<div class="inputs">
 <div><label class="l" for="size">Size, sq ft</label><input class="num" id="size" type="number" min="300" max="3000" step="10" value="900"></div>
 <div><label class="l">Bedrooms</label><div class="seg" id="rooms"></div></div>
 <div class="q"><div class="row"><label class="l" for="quote">Your full-furniture quote</label><b id="qv"></b></div><input id="quote" type="range" min="5000" max="30000" step="500" value="15000"></div>
</div>
<div class="verdict"><div><div class="v" id="best"></div><div class="s" id="bestSub"></div></div><span class="tag" id="tag"></span></div>
<div class="kpis">
 <div class="k"><div class="t">Ask</div><div class="n" id="rent"></div><div class="s" id="range"></div></div>
 <div class="k"><div class="t">Furnish only if it costs under</div><div class="n" id="be"></div><div class="s" id="beS"></div></div>
 <div class="k"><div class="t">Chance full furnishing pays</div><div class="n" id="pc"></div><div class="s" id="pcS"></div></div>
</div>
<div class="charts">
 <div class="ch"><h2 id="c1t">Chance it pays, by furniture budget</h2><div class="fig"><svg id="c1" role="img" aria-label="Chance full furnishing pays at each budget"></svg></div></div>
 <div class="ch"><h2 id="c2t">If you furnish</h2><div class="bars" id="bars"></div></div>
</div>
<details><summary>Fine-tune</summary><div class="adv">
 <h3>Unit</h3>
 <div><label for="type">Property type</label><select id="type"></select></div>
 <div><label for="bath">Bathrooms</label><input id="bath" type="number" min="1" max="5" value="2"></div>
 <div><label for="park">Parking bays</label><input id="park" type="number" min="0" max="4" value="1"></div><div></div>
 <h3>Building</h3>
 <div class="chk"><input type="checkbox" id="pool" checked><label for="pool" style="margin:0">Pool</label></div>
 <div class="chk"><input type="checkbox" id="gym" checked><label for="gym" style="margin:0">Gym</label></div>
 <div class="chk"><input type="checkbox" id="sec" checked><label for="sec" style="margin:0">Security</label></div>
 <div class="chk"><input type="checkbox" id="rail"><label for="rail" style="margin:0">Near public transport (MRT/LRT/KTM)</label></div>
 <h3>Furniture and market</h3>
 <div class="presets" id="presets"></div>
 <div><label for="life">Furniture lasts (years)</label><input id="life" type="number" min="1" max="10" step="0.5"></div>
 <div><label for="eE">Empty months, unfurnished</label><input id="eE" type="number" step="0.5" min="0"></div>
 <div><label for="eF">Empty months, furnished</label><input id="eF" type="number" step="0.5" min="0"></div>
 <div><label for="agreed">Agreed rent, % of asking</label><input id="agreed" type="number" min="80" max="105"></div>
 <div><label for="hz">Horizon, months</label><input id="hz" type="number" min="6" max="60" step="6"></div>
</div></details>
<p class="foot">Estimates from 13,626 mudah.my listings (Kaggle, Mar 2023, CC BY 4.0), adjusted to __CPI__ with DOSM's rent index (+__UPL__%). Furnishing effect measured inside the same buildings in Cheras/Kajang. Faded pins: under 40 listings, less sure. Not in the data: how fast units let, condition, floor, view. Map: district outlines from geoBoundaries (CC BY 3.0); area points from OpenStreetMap Nominatim.</p>
</div>
<script>{
const P=__PARAMS__,PINS=__PINS__,DIST=__DIST__;
// light/dark toggle: remembers the choice in this browser, otherwise follows the system setting
{const root=document.documentElement,btn=document.getElementById("theme");
 const SUN='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
 const MOON='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>';
 const set=t=>{root.dataset.theme=t;btn.innerHTML=t==="dark"?SUN:MOON;btn.setAttribute("aria-label",t==="dark"?"Switch to light mode":"Switch to dark mode");try{localStorage.setItem("rfc-theme",t)}catch(e){}};
 let t0=null;try{t0=localStorage.getItem("rfc-theme")}catch(e){}
 set(t0||(root.dataset.theme==="dark"||(!root.dataset.theme&&matchMedia("(prefers-color-scheme: dark)").matches)?"dark":"light"));
 btn.onclick=()=>set(root.dataset.theme==="dark"?"light":"dark")}
const OPT=["empty","full"],LBL={empty:"Empty",full:"Fully furnished"},COL={empty:"var(--blue)",full:"var(--green)"};
const $=id=>document.getElementById(id),rm=x=>"RM "+Math.round(x).toLocaleString("en-MY"),k=x=>"RM "+(x>=10000?Math.round(x/1000)+"k":(x/1000).toFixed(1)+"k");
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
let sel=PINS.find(p=>p.area==="Cheras"&&p.region==="Kuala Lumpur")||PINS[0],rooms=3;
const U=area=>({area,type:$("type").value,size:Math.max(300,+$("size").value||900),rooms,bath:+$("bath").value,park:+$("park").value,pool:+$("pool").checked,gym:+$("gym").checked,sec:+$("sec").checked,rail:+$("rail").checked});
const C=()=>({cost:{empty:0,full:+$("quote").value},life_years:+$("life").value||5,agreed_ratio:(+$("agreed").value||97)/100,empty_months:{empty:+$("eE").value,full:+$("eF").value},horizon:+$("hz").value||24});
function emptyRent(u){const f=P.fac;return Math.exp(P.intercept+P.log_size*Math.log(u.size)+P.rooms*u.rooms+P.bathroom*u.bath+P.parking*u.park+P.fur["Not Furnished"]+(P.property_type[u.type]||0)+(P.area[u.area]||0)+f.fac_swimming_pool*u.pool+f.fac_gymnasium*u.gym+f.fac_security*u.sec+f.near_rail*u.rail+P.smearing)}
function evaluate(u,c){const base=emptyRent(u)*P.cpi_uplift*c.agreed_ratio,share=Math.min(1,c.horizon/(12*c.life_years)),o={};
 for(const x of OPT){const pr=x==="empty"?0:P.premium.cheras_kajang[x].pct,rent=base*(1+pr),inc=rent*(c.horizon-c.empty_months[x]);o[x]={rent,inc,net:inc-c.cost[x]*share}}
 for(const x of OPT)o[x].be=Math.max(0,(o[x].inc-o.empty.inc)/share);return o}
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
function chance(u,c,quote,n){const r=rng(42),pr=P.premium.cheras_kajang.full,se=(pr.hi-pr.lo)/3.92,e=emptyRent(u)*P.cpi_uplift,hz=c.horizon,eE=c.empty_months.empty,d=eE-c.empty_months.full;let pos=0,gp=0,gn=0,np=0,si=0,su=0;
 for(let i=0;i<n;i++){const z=Math.sqrt(-2*Math.log(r()+1e-12))*Math.cos(2*Math.PI*r()),prem=pr.pct+se*z,life=Math.max(1,c.life_years-1+2*r()),ag=c.agreed_ratio-.03+.06*r(),eF=eE-Math.max(0,d-.5+r()),b=e*ag;
  const inc=b*(1+prem)*(hz-eF)-b*(hz-eE),used=quote*Math.min(1,hz/(12*life)),g=inc-used;si+=inc;su+=used;if(g>0){pos++;gp+=g}else{np++;gn-=g}}
 const p=pos/n,lw=np?gn/np:0,gr=pos?gp/pos:0;return{p,cut:lw+gr>0?lw/(lw+gr):.5,eg:(gp-gn)/n,ei:si/n,eu:su/n}}
function decide(u,c,n){const o=evaluate(u,c),me=chance(u,c,c.cost.full,n);o.me=me;o.best=me.p>me.cut?"full":"empty";return o}
// ---- map: SVG districts, HTML pins positioned from the current view
const svg=$("map"),mc=$("mc"),pinsEl=$("pins"),FULL=__VIEW__;let vb=FULL.slice(),pending=null,PRICE={},anim=null,raf=0;
svg.innerHTML=DIST.map(d=>`<path d="${d.d}"><title>${esc(d.name)}</title></path>`).join("");
svg.setAttribute("preserveAspectRatio","xMidYMid meet");
function fit(){const w=mc.clientWidth,h=mc.clientHeight,s=Math.min(w/vb[2],h/vb[3]);return{s,ox:(w-vb[2]*s)/2,oy:(h-vb[3]*s)/2,w,h}}
function setVB(v){vb=v;svg.setAttribute("viewBox",v.join(" "));schedule()}
function schedule(){if(!raf)raf=requestAnimationFrame(()=>{raf=0;place()})}
const ease=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2,reduce=matchMedia("(prefers-reduced-motion: reduce)").matches;
function animTo(t,ms=520){if(anim)cancelAnimationFrame(anim.id);if(reduce){setVB(t);return}const f=vb.slice(),t0=performance.now();
 const step=now=>{const k=Math.min(1,(now-t0)/ms),e=ease(k);setVB(f.map((v,i)=>v+(t[i]-v)*e));if(k<1)anim.id=requestAnimationFrame(step);else anim=null};anim={id:requestAnimationFrame(step)}}
// pins are created once and only moved; prices come from a cache filled once per input change
const EL=PINS.map((p,i)=>{const b=document.createElement("button");b.type="button";b.dataset.i=i;b.setAttribute("aria-label",`${p.area}, ${p.region}`);b.onclick=e=>{e.stopPropagation();preview(p)};pinsEl.appendChild(b);return b});
function prices(c){PINS.forEach((p,i)=>{const o=decide(U(p.area),c,300);PRICE[i]=o[o.best].rent});place()}
function place(){const f=fit(),small=mc.classList.contains("small"),boxes=[];
 const order=PINS.map((p,i)=>i).sort((a,b)=>(PINS[b]===sel||PINS[b]===pending)-(PINS[a]===sel||PINS[a]===pending)||PINS[b].n-PINS[a].n);
 for(const i of order){const p=PINS[i],el=EL[i],x=f.ox+(p.x-vb[0])*f.s,y=f.oy+(p.y-vb[1])*f.s,key=p===sel||p===pending;
  if(x<-60||y<-30||x>f.w+60||y>f.h+30){el.style.display="none";continue}el.style.display="";
  const box=[x-34,y-14,x+34,y+14],hit=boxes.some(b=>!(box[2]<b[0]||box[0]>b[2]||box[3]<b[1]||box[1]>b[3]));
  const asPin=key||(!small&&!hit);if(asPin)boxes.push(box);
  el.className=asPin?"pin"+(p.n<40?" thin":"")+(p===sel?" sel":"")+(p===pending?" pend":""):"dot";
  el.textContent=asPin?k(PRICE[i]||0):"";el.title=`${p.area}, ${p.region}: ${p.n} listings`;el.style.left=x+"px";el.style.top=y+"px";el.style.zIndex=key?5:asPin?2:1}}
function focusSel(){const w=28,h=11;return[sel.x-w*.68,sel.y-h*.3,w,h]}
function around(p,w){const h=w*FULL[3]/FULL[2];return[p.x-w/2,p.y-h/2,w,h]}
function placeCard(){const p=pending||sel,c=pending?`<div class="cf"><button class="mbtn go" id="ok" type="button">Use this area</button><button class="mbtn" id="no" type="button">Cancel</button></div>`:"";
 $("place").innerHTML=`${esc(p.area)}, ${p.region==="Kuala Lumpur"?"KL":esc(p.region)}<small>${p.n.toLocaleString()} listings${p.n<40?" · thin data, less sure":""}${pending?" · about "+k(PRICE[PINS.indexOf(p)]||0)+" a month":""}</small>${c}`;
 $("toggle").style.display=mc.classList.contains("small")?"":"none";  // open map: the card holds the buttons
 if(pending){$("ok").onclick=confirmArea;$("no").onclick=()=>{pending=null;collapse()}}}
// keep the pin comfortably in view: pan only as far as needed, never re-centre or zoom
function ensureVisible(p){const f=fit(),x=f.ox+(p.x-vb[0])*f.s,y=f.oy+(p.y-vb[1])*f.s,mx=f.w*.18,top=80,bottom=f.h-150,left=Math.max(mx,300);
 let dx=0,dy=0;if(x<left)dx=x-left;else if(x>f.w-mx)dx=x-(f.w-mx);if(y<top)dy=y-top;else if(y>bottom)dy=y-bottom;
 if(dx||dy)animTo([vb[0]+dx/f.s,vb[1]+dy/f.s,vb[2],vb[3]],750)}
function preview(p){if(mc.classList.contains("small"))return expand();if(p===pending)return;pending=p;placeCard();place();ensureVisible(p)}  // the current area can be re-confirmed too
function confirmArea(){if(pending){sel=pending;pending=null}$("search").value="";collapse();render()}
function collapse(){mc.classList.add("small");$("toggle").textContent="Change area";placeCard();animTo(focusSel(),700)}
function expand(){mc.classList.remove("small");pending=sel;$("toggle").textContent="Use this area";placeCard();animTo(around(sel,FULL[2]*.75),700)}
$("toggle").onclick=()=>mc.classList.contains("small")?expand():(pending?confirmArea():collapse());
const zoomAt=(f,cx,cy)=>{const w=Math.min(FULL[2]*1.2,Math.max(6,vb[2]*f)),h=w*FULL[3]/FULL[2],r=w/vb[2];return[cx-(cx-vb[0])*r,cy-(cy-vb[1])*r,w,h]};
const centre=()=>[vb[0]+vb[2]/2,vb[1]+vb[3]/2];
$("zin").onclick=()=>animTo(zoomAt(1/1.6,...centre()),320);$("zout").onclick=()=>animTo(zoomAt(1.6,...centre()),320);
const toMap=e=>{const f=fit(),r=mc.getBoundingClientRect();return[vb[0]+(e.clientX-r.left-f.ox)/f.s,vb[1]+(e.clientY-r.top-f.oy)/f.s]};
mc.addEventListener("wheel",e=>{if(mc.classList.contains("small"))return;e.preventDefault();if(anim){cancelAnimationFrame(anim.id);anim=null}setVB(zoomAt(Math.exp(e.deltaY*.0015),...toMap(e)))},{passive:false});
svg.addEventListener("dblclick",e=>{if(!mc.classList.contains("small"))animTo(zoomAt(1/1.8,...toMap(e)),320)});
let drag=null;svg.addEventListener("pointerdown",e=>{if(mc.classList.contains("small"))return expand();if(anim){cancelAnimationFrame(anim.id);anim=null}drag={x:e.clientX,y:e.clientY,v:vb.slice()};svg.setPointerCapture(e.pointerId);svg.style.cursor="grabbing"});
svg.addEventListener("pointermove",e=>{if(!drag)return;const s=fit().s;setVB([drag.v[0]-(e.clientX-drag.x)/s,drag.v[1]-(e.clientY-drag.y)/s,drag.v[2],drag.v[3]])});
const endDrag=()=>{drag=null;svg.style.cursor=""};svg.addEventListener("pointerup",endDrag);svg.addEventListener("pointercancel",endDrag);
$("areas").innerHTML=PINS.map(p=>`<option value="${esc(p.area)}, ${esc(p.region)}">`).join("");
$("search").addEventListener("change",e=>{const v=e.target.value.toLowerCase(),p=PINS.find(p=>`${p.area}, ${p.region}`.toLowerCase()===v)||PINS.find(p=>p.area.toLowerCase().startsWith(v));if(p){preview(p);e.target.blur()}});
// ---- charts
function chart1(u,c){const s=$("c1"),W=s.clientWidth,H=s.clientHeight;if(!W)return;const l=38,r=8,t=8,b=24,xs=q=>l+(q-5000)/25000*(W-l-r),ys=p=>t+(1-p)*(H-t-b),narrow=W<420;
 const pts=[];for(let q=5000;q<=30000;q+=1250)pts.push([q,chance(u,c,q,700).p]);const me=chance(u,c,c.cost.full,2500);
 let g=[0,.5,1].map(v=>`<line x1="${l}" x2="${W-r}" y1="${ys(v)}" y2="${ys(v)}" stroke="var(--line)"/><text x="${l-6}" y="${ys(v)+4}" font-size="12" text-anchor="end" fill="var(--ink2)">${v*100}%</text>`).join("");
 g+=(narrow?[5000,15000,30000]:[5000,10000,15000,20000,25000,30000]).map(q=>`<text x="${xs(q)}" y="${H-6}" font-size="12" text-anchor="${q===30000?"end":q===5000?"start":"middle"}" fill="var(--ink2)">${k(q)}</text>`).join("");
 g+=`<polyline fill="none" stroke="var(--green)" stroke-width="2.5" points="${pts.map(([q,p])=>xs(q)+","+ys(p)).join(" ")}"/>`;
 const px=xs(c.cost.full),py=ys(me.p);
 g+=`<line x1="${px}" x2="${px}" y1="${t}" y2="${H-b}" stroke="var(--ink2)" stroke-dasharray="3 4"/><circle cx="${px}" cy="${py}" r="7" fill="var(--ink)" stroke="var(--card)" stroke-width="2.5"/>`;
 $("c1t").textContent="Chance it pays, by furniture budget · at your "+k(c.cost.full)+": "+Math.round(me.p*100)+"%";
 s.innerHTML=g}
function bars(o,c){const m=o.me,rows=[["Extra rent from furnishing",m.ei,"var(--green)",0],["Furniture depreciation",-m.eu,"var(--red)",0],["Net gain",m.eg,m.eg>=0?"var(--green)":"var(--red)",1]],M=Math.max(1,...rows.map(r=>Math.abs(r[1])));
 $("c2t").textContent="If you furnish: expected over "+c.horizon+" months, furniture lasting "+c.life_years+" years";
 $("bars").innerHTML=rows.map(([l,v,col,net])=>`<div class="r${net?" net":""}"><div class="rl"><span>${l}</span><b>${(v>=0?"+":"−")+k(Math.abs(v))}</b></div><div class="tr"><i style="left:0;width:${Math.max(1,Math.abs(v)/M*100)}%;background:${col}"></i></div></div>`).join("")}
function render(){const c=C(),u=U(sel.area),o=decide(u,c,2500),b=o[o.best],me=o.me;
 $("qv").textContent=rm(c.cost.full);
 $("best").textContent="List it "+LBL[o.best].toLowerCase();
 $("bestSub").textContent=o.best==="full"?"Furniture should earn back its cost":"Furniture won't earn back its cost";
 $("tag").className="tag "+(o.best==="full"?"yes":"no");$("tag").textContent=o.best==="full"?"Full furnishing pays":"Full furnishing doesn't pay";
 $("rent").textContent=rm(b.rent);$("range").textContent="a month · 8 in 10 between "+k(b.rent*Math.exp(P.range_log[0]))+" and "+k(b.rent*Math.exp(P.range_log[1]));
 $("be").textContent=k(o.full.be);$("beS").textContent="Your quote: "+k(c.cost.full);
 $("pc").textContent=Math.round(me.p*100)+"%";$("pcS").textContent="Needs over "+Math.round(me.cut*100)+"% to be worth it";
 chart1(u,c);bars(o,c);prices(c);placeCard()}
function setCase(n){const c=P.cases[n];$("life").value=c.life_years;$("agreed").value=Math.round(c.agreed_ratio*100);$("eE").value=c.empty_months.empty;$("eF").value=c.empty_months.full;$("hz").value=24;
 document.querySelectorAll("#presets button").forEach(b=>b.classList.toggle("on",b.dataset.c===n));render()}
$("type").innerHTML=P.types.map(t=>`<option>${t}</option>`).join("");
$("rooms").innerHTML=[1,2,3,4].map(n=>`<button type="button" data-n="${n}" class="${n===rooms?"on":""}" aria-label="${n} bedrooms">${n}</button>`).join("");
$("rooms").querySelectorAll("button").forEach(b=>b.onclick=()=>{rooms=+b.dataset.n;$("rooms").querySelectorAll("button").forEach(x=>x.classList.toggle("on",x===b));render()});
$("presets").innerHTML=[["low","Cautious"],["base","Base"],["high","Favourable"]].map(([v,l])=>`<button type="button" data-c="${v}">${l}</button>`).join("");
$("presets").querySelectorAll("button").forEach(b=>b.onclick=()=>setCase(b.dataset.c));
document.querySelectorAll(".inputs input,.adv input,.adv select").forEach(e=>e.addEventListener("input",render));
const ro=new ResizeObserver(()=>chart1(U(sel.area),C()));ro.observe($("c1"));const ro2=new ResizeObserver(()=>place());ro2.observe(mc);
pending=sel;setVB(FULL);setCase("base");
}</script></body></html>"""

html = (HTML.replace("__PARAMS__", json.dumps(P, default=float)).replace("__PINS__", json.dumps(PINS))
        .replace("__DIST__", json.dumps(paths)).replace("__VIEW__", json.dumps([round(v, 1) for v in VIEW]))
        .replace("__CPI__", PARAMS["cpi_month"]).replace("__UPL__", f"{(PARAMS['cpi_uplift'] - 1) * 100:.1f}"))
(ROOT / "tool" / "owner_tool.html").write_text(html)
u = Unit("Unit 1", "Cheras", size_sqft=900, rooms=3, bathroom=2)
r = evaluate(u, "base")
print(f"Python check, Cheras 900 sq ft 3-room base: rent full={r['full']['rent']:.0f} breakeven={r['full']['breakeven_cost']:.0f} "
      f"chance@15k={chance_full_pays(u, 15000)['p']:.2f}")
print(f"wrote tool/owner_tool.html: {len(PINS)} pins, {len(paths)} districts, {len(html)/1024:.0f} KB")
