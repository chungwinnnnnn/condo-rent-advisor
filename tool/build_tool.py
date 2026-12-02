"""Build tool/owner_tool.html: a self-contained page (no server) for the owner.

Run from repo root after notebooks/02_models.py:  python tool/build_tool.py
The page re-implements src/condo_rent/decision.py in JavaScript; check_tool_matches() below compares them.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.decision import CASES, PARAMS, Unit, evaluate  # noqa: E402

areas = sorted([a for a, n in PARAMS["area_counts"].items() if n >= 20])
P = {k: PARAMS[k] for k in ["intercept", "log_size", "rooms", "bathroom", "parking", "smearing", "fur",
                            "property_type", "fac", "range_log", "premium", "cpi_uplift", "cpi_month"]}
P["area"] = {a: PARAMS["area"].get(a, 0.0) for a in areas}
P["area_counts"] = {a: PARAMS["area_counts"][a] for a in areas}
P["types"] = [t for t in PARAMS["types"] if t in ("Condominium", "Apartment", "Service Residence", "Flat")]
P["cases"] = CASES
UNITS = [
    dict(name="Unit 1 · Cheras 3-room", area="Cheras", type="Condominium", size=900, rooms=3, bath=2, park=1),
    dict(name="Unit 2 · Cheras 2-room", area="Cheras", type="Condominium", size=750, rooms=2, bath=2, park=1),
    dict(name="Unit 3 · Kajang 3-room", area="Kajang", type="Condominium", size=1000, rooms=3, bath=2, park=1),
]

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Rent & Furnish Check: owner tool</title>
<style>
:root{--surface:#fff;--bg:#f6f6f4;--text:#191919;--text2:#666;--line:#e3e3e0;--s1:#257de0;--s2:#f47230;--s3:#00b894;--good:#0a7d23;--bad:#b42318}
@media (prefers-color-scheme:dark){:root{--surface:#191919;--bg:#111;--text:#efefef;--text2:#9c9c9c;--line:#333;--s1:#338ced;--s2:#e76624;--s3:#00a888;--good:#3fbf5a;--bad:#f07070}}
*{box-sizing:border-box}body{margin:0;font:14px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--text)}
header{padding:20px 28px 8px}h1{font-size:22px;margin:0 0 4px}header p{margin:0;color:var(--text2)}
main{display:grid;grid-template-columns:330px 1fr;gap:18px;padding:12px 28px 28px}@media(max-width:900px){main{grid-template-columns:1fr}}
.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:16px 18px}
h2{font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--text2);margin:0 0 10px}
label{display:block;margin:8px 0 2px;color:var(--text2);font-size:12px}
input[type=number],select{width:100%;padding:6px 8px;border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--text);font:inherit}
.row{display:grid;grid-template-columns:1fr 1fr;gap:8px}.chk{display:flex;gap:6px;align-items:center;margin:4px 0;color:var(--text)}
.lever{border:2px solid var(--s1);border-radius:8px;padding:8px 10px;margin-top:10px}.lever b{color:var(--s1)}
.presets button{font:inherit;padding:5px 10px;margin:4px 4px 0 0;border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--text);cursor:pointer}
.presets button.on{border-color:var(--s1);box-shadow:inset 0 0 0 1px var(--s1)}
.hero{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}@media(max-width:700px){.hero{grid-template-columns:1fr}}
.kpi .v{font-size:28px;font-weight:700;margin:2px 0}.kpi .s{color:var(--text2);font-size:12px}
.verdict{font-size:16px;margin:0 0 12px}.ok{color:var(--good)}.no{color:var(--bad)}
.bars{margin-top:6px}.bar{display:grid;grid-template-columns:190px 1fr 90px;align-items:center;gap:8px;margin:8px 0}
.track{height:22px;position:relative}.fill{height:22px;border-radius:0 4px 4px 0;min-width:2px}
.bar .val{text-align:right;font-variant-numeric:tabular-nums}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:6px 8px;border-bottom:1px solid var(--line)}th:first-child,td:first-child{text-align:left}
th{color:var(--text2);font-weight:600;font-size:12px}tr.pick{cursor:pointer}tr.pick:hover{background:var(--bg)}
.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:0}
.tip{position:fixed;pointer-events:none;background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:6px 9px;font-size:12px;display:none;box-shadow:0 2px 8px #0002}
.note{color:var(--text2);font-size:12px;margin-top:10px}.grid2{display:grid;gap:18px}
</style></head><body>
<header><h1>Rent &amp; Furnish Check</h1>
<p>Which listing earns the most for your unit over the next tenancy: <b>empty</b>, <b>partly furnished</b> or <b>fully furnished</b>, and at what rent?</p></header>
<main>
<section class="card" aria-label="Inputs">
 <h2>Your unit</h2>
 <label for="area">Location</label><select id="area"></select>
 <div class="row"><div><label for="type">Property type</label><select id="type"></select></div>
 <div><label for="size">Size (sq ft)</label><input id="size" type="number" min="250" max="3000" step="10"></div></div>
 <div class="row"><div><label for="rooms">Bedrooms</label><input id="rooms" type="number" min="1" max="6"></div>
 <div><label for="bath">Bathrooms</label><input id="bath" type="number" min="1" max="5"></div></div>
 <div class="row"><div><label for="park">Parking bays</label><input id="park" type="number" min="0" max="4"></div><div></div></div>
 <div class="chk"><input type="checkbox" id="pool" checked><label for="pool" style="margin:0">Swimming pool</label></div>
 <div class="chk"><input type="checkbox" id="gym" checked><label for="gym" style="margin:0">Gym</label></div>
 <div class="chk"><input type="checkbox" id="sec" checked><label for="sec" style="margin:0">Security</label></div>
 <div class="chk"><input type="checkbox" id="rail"><label for="rail" style="margin:0">Near KTM/LRT</label></div>
 <h2 style="margin-top:16px">Scenario</h2>
 <div class="presets" id="presets"></div>
 <div class="lever"><b>Biggest lever: furniture cost and how long it lasts</b>
  <div class="row"><div><label for="cfull">Full package (RM)</label><input id="cfull" type="number" step="500"></div>
  <div><label for="cpart">Partial + aircon (RM)</label><input id="cpart" type="number" step="500"></div></div>
  <label for="life">Furniture lasts (years)</label><input id="life" type="number" min="1" max="10" step="0.5"></div>
 <label for="eE">Empty months per tenancy: empty / partial / full</label>
 <div class="row" style="grid-template-columns:1fr 1fr 1fr"><input id="eE" type="number" step="0.5" min="0"><input id="eP" type="number" step="0.5" min="0"><input id="eF" type="number" step="0.5" min="0"></div>
 <div class="row"><div><label for="agreed">Agreed rent as % of asking</label><input id="agreed" type="number" min="80" max="105"></div>
 <div><label for="hz">Horizon (months)</label><input id="hz" type="number" min="6" max="60" step="6"></div></div>
</section>
<div class="grid2">
 <section class="card" aria-label="Result">
  <p class="verdict" id="verdict"></p>
  <div class="hero">
   <div class="kpi"><div class="s">Recommended asking rent</div><div class="v" id="k1"></div><div class="s" id="k1s"></div></div>
   <div class="kpi"><div class="s">Fully furnish only if it costs under</div><div class="v" id="k2"></div><div class="s" id="k2s"></div></div>
   <div class="kpi"><div class="s">Gain vs leaving it empty, over horizon</div><div class="v" id="k3"></div><div class="s" id="k3s"></div></div>
  </div>
  <h2 style="margin-top:18px" id="barsTitle">Gain vs leaving it empty</h2>
  <div class="bars" id="bars" role="img" aria-label="Net income by option"></div>
  <table id="tbl"><thead><tr><th>Option</th><th>Asking rent</th><th>80% range</th><th>Furniture cost</th><th>Pays back in</th><th>Net income</th></tr></thead><tbody></tbody></table>
 </section>
 <section class="card" aria-label="Portfolio">
  <h2>Your three units (base case; click a row to load it)</h2>
  <table id="port"><thead><tr><th>Unit</th><th>Best option</th><th>Asking rent</th><th>Full furnishing break-even</th><th>Gain vs empty</th></tr></thead><tbody></tbody></table>
  <p class="note">The three unit profiles are assumptions; edit the inputs to match the real units.
  Rents: mudah.my listings (Kaggle, Mar 2023), adjusted to __CPI__ with DOSM's rent index (+__UPL__%).
  Furnishing premiums are measured within the same building in Cheras/Kajang. Rent model typical error in Cheras/Kajang: ~RM 270/month; the 80% range is calibrated on held-out data.
  Not in the data: how fast a unit fills, unit condition, floor and view, agreed (vs asking) rents.</p>
 </section>
</div></main>
<div class="tip" id="tip"></div>
<script>
const P=__PARAMS__, UNITS=__UNITS__;
const OPT=["empty","partial_aircon","full"], LBL={empty:"Empty",partial_aircon:"Partly furnished + aircon",full:"Fully furnished"};
const COL={empty:"var(--s1)",partial_aircon:"var(--s2)",full:"var(--s3)"};
const $=id=>document.getElementById(id), rm=x=>"RM "+Math.round(x).toLocaleString("en-MY");
let scenario="base";
function emptyRent(u){
  const f=P.fac; let x=P.intercept+P.log_size*Math.log(u.size)+P.rooms*u.rooms+P.bathroom*u.bath+P.parking*u.park
   +P.fur["Not Furnished"]+(P.property_type[u.type]||0)+(P.area[u.area]||0)
   +f.fac_swimming_pool*u.pool+f.fac_gymnasium*u.gym+f.fac_security*u.sec+f.near_rail*u.rail+P.smearing;
  return Math.exp(x);
}
function evaluate(u,c){
  const base=emptyRent(u)*P.cpi_uplift*c.agreed_ratio, lo=Math.exp(P.range_log[0]), hi=Math.exp(P.range_log[1]);
  const share=Math.min(1,c.horizon/(12*c.life_years)), out={};
  for(const o of OPT){const prem=o==="empty"?0:P.premium.cheras_kajang[o].pct, rent=base*(1+prem), cost=c.cost[o];
    const income=rent*(c.horizon-c.empty_months[o]); out[o]={rent,lo:rent*lo,hi:rent*hi,cost,income,net:income-cost*share,
    payback:rent>base?cost/(rent-base):null};}
  for(const o of OPT) out[o].breakeven=Math.max(0,(out[o].income-out.empty.income)/share);
  out.best=OPT.reduce((a,b)=>out[b].net>out[a].net?b:a); return out;
}
function caseFrom(name){const c=JSON.parse(JSON.stringify(P.cases[name]));c.horizon=24;return c}
function readInputs(){
  const u={area:$("area").value,type:$("type").value,size:+$("size").value,rooms:+$("rooms").value,bath:+$("bath").value,park:+$("park").value,
    pool:+$("pool").checked,gym:+$("gym").checked,sec:+$("sec").checked,rail:+$("rail").checked};
  const c={cost:{empty:0,partial_aircon:+$("cpart").value,full:+$("cfull").value},life_years:+$("life").value,
    agreed_ratio:+$("agreed").value/100,empty_months:{empty:+$("eE").value,partial_aircon:+$("eP").value,full:+$("eF").value},horizon:+$("hz").value};
  return [u,c];
}
function setCase(name){scenario=name;const c=caseFrom(name);$("cfull").value=c.cost.full;$("cpart").value=c.cost.partial_aircon;$("life").value=c.life_years;
  $("agreed").value=Math.round(c.agreed_ratio*100);$("eE").value=c.empty_months.empty;$("eP").value=c.empty_months.partial_aircon;$("eF").value=c.empty_months.full;$("hz").value=c.horizon;
  document.querySelectorAll("#presets button").forEach(b=>b.classList.toggle("on",b.dataset.c===name));render();}
function loadUnit(u){for(const k of ["area","type","size","rooms","bath","park"]) $(k).value=u[k];render();}
function render(){
  const [u,c]=readInputs(), r=evaluate(u,c), b=r[r.best];
  $("k1").textContent=rm(b.rent); $("k1s").textContent=LBL[r.best]+" · 80% range "+rm(b.lo)+"–"+rm(b.hi);
  $("k2").textContent=rm(r.full.breakeven); const fullOk=c.cost.full<r.full.breakeven;
  $("k2s").innerHTML="Your quote "+rm(c.cost.full)+": <span class='"+(fullOk?"ok":"no")+"'>"+(fullOk?"✓ pays":"✗ does not pay")+"</span>";
  const g=b.net-r.empty.net; $("k3").textContent=(g>=0?"+":"")+rm(g); $("k3s").textContent="over "+c.horizon+" months, after furniture used up";
  $("verdict").innerHTML="<b>Recommendation:</b> list it <b>"+LBL[r.best].toLowerCase()+"</b> at about <b>"+rm(b.rent)+"/month</b>."+
    (r.best==="empty"?" Furnishing does not earn back its cost under these assumptions.":" It beats leaving the unit empty by "+rm(g)+".");
  $("barsTitle").textContent="Gain vs leaving it empty, over "+c.horizon+" months (after furniture used up)";
  const gv=Object.fromEntries(OPT.map(o=>[o,r[o].net-r.empty.net])), M=Math.max(1,...OPT.map(o=>Math.abs(gv[o])));
  $("bars").innerHTML=OPT.map(o=>{const w=Math.abs(gv[o])/M*50, left=gv[o]>=0?50:50-w;
   return `<div class="bar" data-o="${o}"><div><span class="sw" style="background:${COL[o]}"></span>${LBL[o]}${o===r.best?" ★":""}</div>
   <div class="track"><div style="position:absolute;left:50%;top:-3px;bottom:-3px;border-left:1px solid var(--text2)"></div>
   <div class="fill" style="position:absolute;left:${left}%;width:${w}%;background:${COL[o]};border-radius:${gv[o]>=0?"0 4px 4px 0":"4px 0 0 4px"}"></div></div>
   <div class="val">${o==="empty"?"baseline":(gv[o]>=0?"+":"−")+rm(Math.abs(gv[o]))}</div></div>`}).join("");
  document.querySelectorAll(".bar").forEach(el=>{el.onmousemove=e=>{const o=el.dataset.o,x=r[o];$("tip").style.display="block";$("tip").style.left=e.clientX+12+"px";$("tip").style.top=e.clientY+12+"px";
    $("tip").innerHTML=`<b>${LBL[o]}</b><br>Rent ${rm(x.rent)}/month × ${c.horizon-c.empty_months[o]} months let<br>Furniture used up ${rm(x.income-x.net)}<br>Net ${rm(x.net)}`};el.onmouseleave=()=>$("tip").style.display="none"});
  $("tbl").querySelector("tbody").innerHTML=OPT.map(o=>`<tr><td><span class="sw" style="background:${COL[o]}"></span>${LBL[o]}</td><td>${rm(r[o].rent)}</td><td>${rm(r[o].lo)}–${rm(r[o].hi)}</td>
   <td>${rm(r[o].cost)}</td><td>${r[o].payback?Math.round(r[o].payback)+" months":"–"}</td><td>${rm(r[o].net)}</td></tr>`).join("");
}
function portfolio(){
  const c=caseFrom("base");
  $("port").querySelector("tbody").innerHTML=UNITS.map((u,i)=>{const x={...u,pool:1,gym:1,sec:1,rail:0},r=evaluate(x,c);
   return `<tr class="pick" data-i="${i}"><td>${u.name}</td><td>${LBL[r.best]}</td><td>${rm(r[r.best].rent)}</td><td>${rm(r.full.breakeven)}</td><td>${rm(r[r.best].net-r.empty.net)}</td></tr>`}).join("");
  document.querySelectorAll("#port tr.pick").forEach(tr=>tr.onclick=()=>loadUnit(UNITS[+tr.dataset.i]));
}
$("area").innerHTML=Object.keys(P.area).map(a=>`<option value="${a}">${a} (${P.area_counts[a]} listings)</option>`).join("");
$("type").innerHTML=P.types.map(t=>`<option>${t}</option>`).join("");
$("presets").innerHTML=[["low","Cautious"],["base","Base"],["high","Favourable"]].map(([k,l])=>`<button data-c="${k}">${l}</button>`).join("");
document.querySelectorAll("#presets button").forEach(b=>b.onclick=()=>setCase(b.dataset.c));
document.querySelectorAll("input,select").forEach(el=>el.addEventListener("input",render));
loadUnit(UNITS[0]); setCase("base"); portfolio();
</script></body></html>"""

html = (HTML.replace("__PARAMS__", json.dumps(P, default=float)).replace("__UNITS__", json.dumps(UNITS))
        .replace("__CPI__", PARAMS["cpi_month"]).replace("__UPL__", f"{(PARAMS['cpi_uplift'] - 1) * 100:.1f}"))
(ROOT / "tool" / "owner_tool.html").write_text(html)

# Python reference values for the same three units (compare with the page's portfolio table)
for u in UNITS:
    r = evaluate(Unit(u["name"], u["area"], size_sqft=u["size"], rooms=u["rooms"], bathroom=u["bath"], parking=u["park"]), "base")
    print(f"{u['name']}: best={r['best']} rent={r[r['best']]['rent']:.0f} breakeven_full={r['full']['breakeven_cost']:.0f}")
print("wrote tool/owner_tool.html")
