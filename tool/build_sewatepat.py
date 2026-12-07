"""Build tool/sewatepat.html: the SewaTepat owner brief, one self-contained page (works offline; hostable as an artifact).

The page walks the LightGBM trees exported by notebooks/09_sewatepat.py, so its estimate is the tested model's.
Run from repo root after notebooks/09_sewatepat.py:  python tool/build_sewatepat.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = json.loads((ROOT / "tool" / "sewatepat_params.json").read_text())

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SewaTepat: owner brief</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
/* VOICE  neutral numbers an agent can hand to an owner; verdict first, then why
   LAYOUT one input row, four numbered blocks, print button; nothing else
   COLOUR white ground, black ink; blue = estimate and range, green = inside, red = above the range */
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0e1116);--ink:light-dark(#121417,#eef0f3);--ink2:light-dark(#5d636c,#9aa1ab);
--line:light-dark(#e4e6ea,#262b33);--card:light-dark(#ffffff,#141920);--soft:light-dark(#f3f5f8,#1a2029);
--blue:#0a5cff;--green:#00a05a;--red:#e6261f;--amber:#c98800}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Figtree,system-ui,sans-serif}
.wrap{position:relative;max-width:1040px;margin:0 auto;padding:clamp(18px,3vw,36px) max(4vw,16px) 48px}
.themebtn{position:absolute;top:clamp(18px,3vw,36px);right:max(4vw,16px);width:44px;height:44px;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer;display:grid;place-items:center;padding:0}
.brand{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;padding-right:60px}
h1{font-size:clamp(28px,4vw,40px);line-height:1.05;font-weight:800;letter-spacing:-.02em;margin:0}
.tagline{color:var(--ink2);font-weight:600}
.agency{margin-left:auto;font:700 15px Figtree;color:var(--ink2);border:1px dashed var(--line);border-radius:10px;padding:6px 10px;background:none;outline:none;max-width:220px}
.inputs{display:grid;grid-template-columns:minmax(0,2.2fr) repeat(2,minmax(0,.8fr)) minmax(0,1fr) auto;gap:14px;align-items:end;margin:22px 0 8px}
@media(max-width:820px){.inputs{grid-template-columns:1fr 1fr}.inputs .b{grid-column:1/-1}}
label.l,span.l{display:block;font-size:13px;font-weight:600;color:var(--ink2);margin-bottom:6px}
.f{width:100%;height:46px;border:1px solid var(--line);border-radius:12px;padding:0 12px;font:700 17px Figtree;background:var(--card);color:var(--ink)}
.seg{display:flex;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--card);height:46px}
.seg button{border:0;background:none;color:var(--ink);font:700 15px Figtree;padding:0 14px;cursor:pointer;white-space:nowrap}
.seg button.on{background:var(--ink);color:var(--bg)}
.f:focus-visible,.seg button:focus-visible,.themebtn:focus-visible,.pbtn:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.newb{display:none;grid-template-columns:1fr 1fr;gap:14px;margin:6px 0 0}.newb.on{display:grid}
.basis{font-size:14px;color:var(--ink2);margin:6px 0 0;min-height:21px}
.blk{border-top:1px solid var(--line);padding:22px 0 6px;display:grid;grid-template-columns:44px minmax(0,1fr);gap:4px 14px}
.no{font:800 15px Figtree;width:32px;height:32px;border-radius:50%;background:var(--ink);color:var(--bg);display:grid;place-items:center;margin-top:4px}
.blk h2{font:800 clamp(22px,2.8vw,30px)/1.15 Figtree;letter-spacing:-.01em;margin:0}
.blk .sub{color:var(--ink2);margin:4px 0 0}
.verd{font-weight:800}.verd.up{color:var(--red)}.verd.ok{color:var(--green)}.verd.lo{color:var(--amber)}
.bar{position:relative;height:84px;margin:18px 0 6px}
.bar .axis{position:absolute;left:0;right:0;top:44px;height:10px;border-radius:5px;background:var(--soft)}
.bar .rng{position:absolute;top:44px;height:10px;border-radius:5px;background:color-mix(in srgb,var(--blue) 30%,transparent)}
.bar .mk{position:absolute;top:30px;height:38px;border-left:3px solid var(--blue)}
.bar .ask{position:absolute;top:24px;height:50px;border-left:3px dashed var(--ink)}
.bar .lab{position:absolute;transform:translateX(-50%);font:700 14px Figtree;white-space:nowrap}
.bar .lab.t{top:0}.bar .lab.b{top:70px;color:var(--ink2);font-weight:600}
.kp{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:16px 0 6px}
@media(max-width:700px){.kp{grid-template-columns:1fr}}
.k{border:1px solid var(--line);border-radius:16px;padding:12px 16px;background:var(--card)}
.k .t{font-size:13px;font-weight:600;color:var(--ink2)}
.k .n{font:800 clamp(26px,3.4vw,36px)/1.1 Figtree;letter-spacing:-.02em;margin-top:4px;white-space:nowrap}
.k .s{font-size:13px;color:var(--ink2);margin-top:4px}
.k.win{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}
.cost{display:flex;gap:16px;flex-wrap:wrap;align-items:end;margin-top:10px}
.cost .w{width:160px}
.trust{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:14px}
@media(max-width:700px){.trust{grid-template-columns:1fr}}
.mock{color:var(--ink2);opacity:.75;font-size:14px;margin-top:10px}
.foot{font-size:13px;color:var(--ink2);margin-top:22px;border-top:1px solid var(--line);padding-top:12px}
.pbtn{height:46px;border:1px solid var(--ink);background:var(--ink);color:var(--bg);border-radius:12px;font:700 15px Figtree;padding:0 18px;cursor:pointer}
@media print{.themebtn,.pbtn,.seg button:not(.on){display:none}.inputs,.newb{break-inside:avoid}body{font-size:12px}
 :root{--bg:#fff;--ink:#000;--ink2:#444;--card:#fff;--soft:#eee;color-scheme:light}.blk{break-inside:avoid;padding-top:12px}.agency{border:0}}
</style></head><body><div class="wrap">
<button class="themebtn" id="theme" type="button" aria-label="Switch to dark mode"></button>
<div class="brand"><h1>SewaTepat</h1><span class="tagline">The right rent, before you list.</span>
 <input class="agency" id="agency" value="Your Agency Sdn Bhd" aria-label="Agency name printed on the brief"></div>

<div class="inputs">
 <div class="b"><label class="l" for="bld">Building</label><input class="f" id="bld" list="blist" autocomplete="off" placeholder="Type a building name"><datalist id="blist"></datalist></div>
 <div><label class="l" for="size">Size, sq ft</label><input class="f" id="size" type="number" min="250" max="4000" step="10" value="900"></div>
 <div><label class="l" for="rooms">Bedrooms</label><input class="f" id="rooms" type="number" min="1" max="6" value="3"></div>
 <div><label class="l" for="ask">Owner's asking rent, RM</label><input class="f" id="ask" type="number" min="300" step="50" value="1800"></div>
 <div><span class="l">Unit is</span><div class="seg" id="fur" role="group" aria-label="Unit is empty or furnished"><button type="button" data-v="empty" class="on">Empty</button><button type="button" data-v="full">Furnished</button></div></div>
</div>
<div class="newb" id="newb">
 <div><label class="l" for="area">Area (new building)</label><select class="f" id="area"></select></div>
 <div><label class="l" for="ptype">Property type</label><select class="f" id="ptype"></select></div>
</div>
<p class="basis" id="basis"></p>

<section class="blk"><div class="no">1</div><div>
 <h2 id="h1"></h2><p class="sub" id="s1"></p>
 <div class="bar" id="bar"></div>
</div></section>

<section class="blk"><div class="no">2</div><div>
 <h2 id="h2"></h2><p class="sub" id="s2"></p>
</div></section>

<section class="blk"><div class="no">3</div><div>
 <h2 id="h3"></h2><p class="sub" id="s3"></p>
 <div class="kp" id="kp3"></div>
 <div class="cost"><div class="w"><label class="l" for="fcost">Furniture quote, RM</label><input class="f" id="fcost" type="number" min="0" step="500" value="15000"></div>
  <div class="w"><label class="l" for="life">Furniture lasts, years</label><input class="f" id="life" type="number" min="1" max="10" value="5"></div></div>
</div></section>

<section class="blk"><div class="no">4</div><div>
 <h2>Why trust these numbers</h2>
 <div class="trust" id="trust"></div>
 <p class="mock">Agreed rents reported back by agencies for this building: 0 of 3 needed (illustration; this data starts with the pilot).</p>
</div></section>

<div class="foot" id="foot"></div>
<p><button class="pbtn" type="button" onclick="window.print()">Print owner brief</button></p>
</div>
<script>{
const P=__PARAMS__;
{const root=document.documentElement,btn=document.getElementById("theme");
 const SUN='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
 const MOON='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>';
 const set=t=>{root.dataset.theme=t;btn.innerHTML=t==="dark"?SUN:MOON;btn.setAttribute("aria-label",t==="dark"?"Switch to light mode":"Switch to dark mode");try{localStorage.setItem("st-theme",t)}catch(e){}};
 let t0=null;try{t0=localStorage.getItem("st-theme")}catch(e){}
 set(t0||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"));btn.onclick=()=>set(root.dataset.theme==="dark"?"light":"dark")}
const $=id=>document.getElementById(id),rm=x=>"RM "+Math.round(x).toLocaleString("en-MY"),pc=x=>(x>=0?"+":"")+Math.round(x*100)+"%";
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const C=P.building_cols,B=new Map(P.buildings.map(r=>[r[0],Object.fromEntries(C.map((c,i)=>[c,r[i]]))]));
const CODE={};for(const c in P.cats)CODE[c]=new Map(P.cats[c].map((v,i)=>[v,i]));
// LightGBM: walk every tree; leaf values add up to the rent (RM/month, March 2023)
function lgbm(x){let s=0;for(const t of P.trees){let i=0,n=t[0];while(n.length>1){const v=x[n[0]],th=n[1];i=(Array.isArray(th)?th.includes(v):v<=th)?n[2]:n[3];n=t[i]}s+=n[0]}return s}
function feats(u,fur){const v={size_sqft:u.size,rooms:u.rooms,bathroom:u.bath,parking:u.park,has_aircon:u.has_aircon,near_rail:u.near_rail,
 fac_swimming_pool:u.fac_swimming_pool,fac_gymnasium:u.fac_gymnasium,fac_security:u.fac_security,fac_minimart:u.fac_minimart,
 fur:CODE.fur.get(fur),property_type:CODE.property_type.get(u.type),area:CODE.area.get(u.area)};return P.features.map(f=>v[f])}
// Empty-unit estimate: LightGBM; in a building with 3+ listings, blended with the building's own rent per sq ft (tested weight)
function estimate(u){const g=lgbm(feats(u,"Not Furnished"));
 if(u.b&&u.b.n>=P.min_n){const w=P.w_building;return{e:(w*u.b.psf*u.size+(1-w)*g)*P.cpi_uplift,q:P.q_known,known:true}}
 return{e:g*P.cpi_uplift,q:P.q_new,known:false}}
// inputs
const bl=$("blist");bl.innerHTML=P.buildings.filter(r=>r[3]>=2).map(r=>`<option value="${esc(r[0])}">`).join("");
$("area").innerHTML=P.areas.filter(a=>a[1]>=20).sort((a,b)=>a[0].localeCompare(b[0])).map(a=>`<option${a[0]==="Cheras"?" selected":""}>${esc(a[0])}</option>`).join("");
$("ptype").innerHTML=["Condominium","Apartment","Service Residence","Flat"].map(t=>`<option>${t}</option>`).join("");
let fur="empty";
$("fur").onclick=e=>{const b=e.target.closest("button");if(!b)return;fur=b.dataset.v;[...$("fur").children].forEach(x=>x.classList.toggle("on",x===b));draw()};
const start=P.buildings.filter(r=>/Cheras/.test(r[1])&&r[3]>=20).sort((a,b)=>b[3]-a[3])[0];
$("bld").value=start?start[0]:"";
function unit(){const name=$("bld").value.trim(),b=B.get(name),rooms=Math.max(1,Math.min(6,+$("rooms").value||3));
 const size=Math.max(250,Math.min(4000,+$("size").value||900));
 $("newb").classList.toggle("on",!b);
 if(b)return{b,name,size,rooms,area:b.area,type:b.type,bath:Math.max(1,Math.min(rooms,Math.round(b.bath))),park:b.park,
   has_aircon:b.has_aircon,near_rail:b.near_rail,fac_swimming_pool:b.fac_swimming_pool,fac_gymnasium:b.fac_gymnasium,fac_security:b.fac_security,fac_minimart:b.fac_minimart};
 return{b:null,name:name||"New building",size,rooms,area:$("area").value,type:$("ptype").value,bath:Math.min(rooms,2),park:1,
   has_aircon:0,near_rail:0,fac_swimming_pool:1,fac_gymnasium:1,fac_security:1,fac_minimart:0}}
function draw(){
 const u=unit(),E=estimate(u),pr=P.premium_ck,ask=Math.max(0,+$("ask").value||0);
 const empty=E.e,furn=empty*(1+pr[0]),mid=fur==="full"?furn:empty,lo=mid*Math.exp(E.q[0]),hi=mid*Math.exp(E.q[1]);
 $("basis").textContent=u.b?`${u.b.area} · ${u.b.type} · ${u.b.n} listing${u.b.n>1?"s":""} in our data`+(E.known?" (estimate uses this building's own rents and the model)":" (too few to use; model estimate)")
   :`New or unlisted building: model estimate from the area, type, size and rooms.`;
 // 1. asking rent vs range
 const over=ask-hi,under=lo-ask;let v,cls;
 if(over>0){v=`${rm(over)} above the range`;cls="up"}else if(under>0){v=`${rm(under)} below the range`;cls="lo"}else{v="Inside the range";cls="ok"}
 $("h1").innerHTML=`Asking ${rm(ask)}: <span class="verd ${cls}">${v}</span>`;
 $("s1").textContent=`${fur==="full"?"Furnished":"Empty"} units like this list at ${rm(lo)} to ${rm(hi)} (8 in 10 comparable rents fall here); best estimate ${rm(mid)}.`;
 const a=Math.min(lo,ask)*0.85,b=Math.max(hi,ask)*1.1,X=x=>((x-a)/(b-a)*100).toFixed(2)+"%";
 $("bar").innerHTML=`<div class="axis"></div><div class="rng" style="left:${X(lo)};width:calc(${X(hi)} - ${X(lo)})"></div>
  <div class="mk" style="left:${X(mid)}"></div><div class="ask" style="left:${X(ask)}"></div>
  <div class="lab t" style="left:${X(ask)}">Asking ${rm(ask)}</div>
  <div class="lab b" style="left:${X(lo)}">${rm(lo)}</div><div class="lab b" style="left:${X(hi)}">${rm(hi)}</div>`;
 // 2. cost of an empty week
 const week=ask*12/52,extra=ask-mid;
 $("h2").textContent=`Each empty week costs ${rm(week)}`;
 $("s2").innerHTML=extra>50?`Asking ${rm(extra)} above the estimate earns ${rm(extra*24)} more over a 24-month tenancy. <b>${(extra*24/week).toFixed(1)} extra empty weeks</b> cancel that out.`
   :extra<-50?`The asking rent is ${rm(-extra)} below the estimate: over a 24-month tenancy that is ${rm(-extra*24)} the owner may be leaving on the table.`
   :`The asking rent is close to the estimate. Every week the unit stands empty still costs ${rm(week)}.`;
 // 3. empty or furnished
 const cost=Math.max(0,+$("fcost").value||0),life=Math.max(1,+$("life").value||5),prem=furn-empty;
 const dep24=cost*Math.min(24,life*12)/(life*12),net=prem*24-dep24,pay=prem>0?cost/prem:Infinity,wk=empty*12/52;
 $("h3").innerHTML=net>=0?`Furnishing pays: <span class="verd ok">${rm(net)} ahead</span> over 24 months`:`List it empty: furnishing is <span class="verd up">${rm(-net)} behind</span> over 24 months`;
 $("s3").textContent=`Within the same building, full furniture adds ${pc(pr[0])} (likely ${pc(pr[1])} to ${pc(pr[2])}), not the RM 800 gap seen across all listings.`
   +(net<0?` It pays only if it saves ${(-net/wk).toFixed(1)} empty weeks.`:"");
 $("kp3").innerHTML=`<div class="k${net<0?" win":""}"><div class="t">List empty</div><div class="n">${rm(empty)}</div><div class="s">per month</div></div>
  <div class="k${net>=0?" win":""}"><div class="t">List furnished</div><div class="n">${rm(furn)}</div><div class="s">${rm(prem)} more a month (${rm(empty*pr[1])} to ${rm(empty*pr[2])})</div></div>
  <div class="k"><div class="t">Furniture pays back in</div><div class="n">${isFinite(pay)?Math.round(pay)+" months":"never"}</div><div class="s">${rm(cost)} quote, used up over ${life} years</div></div>`;
 // 4. trust
 const tn=P.test["New building (sealed 20% of buildings)"],tk=P.test["Building seen (random 20% of listings)"];
 $("trust").innerHTML=`<div class="k"><div class="t">Error on buildings it never saw (Cheras + Kajang)</div><div class="n">${rm(tn.err_ck)}</div><div class="s">vs ${rm(tn.rule_ck)} for the usual rule (same building's RM per sq ft); sealed test</div></div>
  <div class="k"><div class="t">Rents inside the range, held-out test</div><div class="n">${Math.round(tn.inside_ck*100)}%</div><div class="s">new buildings; ${Math.round(tk.inside_ck*100)}% where the building has listings (target 80%)</div></div>
  <div class="k"><div class="t">Data</div><div class="n">${P.buildings.length.toLocaleString()} buildings</div><div class="s">mudah.my asking rents, Mar 2023, raised ${pc(P.cpi_uplift-1)} by the DOSM rent index to ${P.cpi_month}</div></div>`;
 $("foot").textContent=`Prepared by ${$("agency").value} with SewaTepat. Asking rents, not agreed rents; the data has no time on market, so faster letting at a lower rent is an assumption, not a measurement. Not a valuation.`;
}
["bld","size","rooms","ask","area","ptype","fcost","life","agency"].forEach(id=>$(id).addEventListener("input",draw));
draw();
}</script></body></html>"""

out = HTML.replace("__PARAMS__", json.dumps(P, separators=(",", ":")))
(ROOT / "tool" / "sewatepat.html").write_text(out)
print(f"Wrote tool/sewatepat.html ({len(out) / 1e3:,.0f} KB)")
