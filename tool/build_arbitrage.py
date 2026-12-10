"""Build tool/arbitrage.html: the in-house deal screen. One self-contained page that works offline.

Design: checkpoint 3, simplified on 10 Dec (Sean: "too verbose, step by step and cluttered"):
- 3 inputs (building or area, bedrooms, asking rent); everything else sits under "Assumptions" with base-case defaults.
- 1 answer (YES / close call / NO and the most we would pay), 3 numbers, warnings only when they apply,
  and the profit breakdown folded away.
- Two tabs: check a unit, deal list.
The verdict reuses the seed-42 draws (4,000; 10,000 only if the stability check fails) exported by notebooks/14_arbitrage_screen.py, so a listing gets the same chance,
cutoff and verdict as in the deal screen (tests/test_arbitrage_tool.cjs checks 200 rows). The fair long-term rent
walks the LightGBM trees exported by notebooks/09_sewatepat.py (tool/sewatepat_params.json).
Scope: high-rise homes only (condo, apartment, service residence, flat, studio). The listing data has 3 landed houses
in 19,991 rows, so landed property is out of scope and the page says so.
Run from repo root after notebooks 09 and 14:  python tool/build_arbitrage.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
A = json.loads((ROOT / "tool" / "arbitrage_params.json").read_text())
S = json.loads((ROOT / "tool" / "sewatepat_params.json").read_text())
R = {k: S[k] for k in ["features", "cats", "trees", "w_building", "min_n", "q_known", "q_new", "premium_ck", "cpi_uplift",
                       "buildings", "building_cols", "test"]}

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ZZKS Deal Desk · lease screen</title>
<style>
/* VOICE  internal operator dashboard: inputs on the left, the answer on the right, detail on request
   COLOUR neutral greys; status only in colour: green = YES, amber = close call / caution, red = NO; indigo = focus */
:root{color-scheme:light dark;
--bg:light-dark(#f6f7f9,#0b0d10);--panel:light-dark(#ffffff,#121519);--ink:light-dark(#0f1115,#e9ecf1);--ink2:light-dark(#646b76,#8d95a1);
--ink3:light-dark(#9aa1ab,#5d6570);--line:light-dark(#e7e9ee,#21262d);--soft:light-dark(#f2f4f7,#171b21);
--acc:#4f5bd5;--green:light-dark(#0f8a4f,#35c07a);--red:light-dark(#d1352b,#ff6b5f);--amber:light-dark(#b07400,#f0b429)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased;font-feature-settings:"tnum" 1}
/* app bar */
.bar{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:20px;height:56px;padding:0 24px;background:color-mix(in srgb,var(--panel) 88%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:15px;letter-spacing:-.01em;white-space:nowrap}
.logo{width:22px;height:22px;border-radius:6px;background:var(--ink);display:grid;place-items:center;color:var(--panel);font:800 12px system-ui}
.tag{font:600 11px system-ui;color:var(--ink2);border:1px solid var(--line);border-radius:999px;padding:1px 8px}
.tabs{display:flex;gap:2px;background:var(--soft);border-radius:8px;padding:3px}
.tabs button{border:0;background:none;color:var(--ink2);font:600 13px system-ui,sans-serif;padding:5px 12px;border-radius:6px;cursor:pointer}
.tabs button.on{background:var(--panel);color:var(--ink);box-shadow:0 1px 2px rgba(0,0,0,.08)}
.stamp{margin-left:auto;font-size:12px;color:var(--ink3);white-space:nowrap}
@media(max-width:720px){.stamp{display:none}}
.themebtn{width:32px;height:32px;border-radius:8px;border:1px solid var(--line);background:var(--panel);color:var(--ink2);cursor:pointer;display:grid;place-items:center;padding:0}
.wrap{max-width:1180px;margin:0 auto;padding:24px}
.pane{display:none}.pane.on{display:block}
/* screen a unit: inputs | answer */
.grid{display:grid;grid-template-columns:300px minmax(0,1fr);gap:20px;align-items:start}
@media(max-width:860px){.grid{grid-template-columns:1fr}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px}
.side{padding:18px;position:sticky;top:76px}
.h{font:600 11px system-ui;letter-spacing:.06em;text-transform:uppercase;color:var(--ink3);margin:0 0 12px}
.in{display:grid;gap:12px}
label.l,span.l{display:block;font-size:12px;font-weight:500;color:var(--ink2);margin-bottom:5px}
.f{width:100%;height:36px;border:1px solid var(--line);border-radius:8px;padding:0 10px;font:500 14px system-ui,sans-serif;background:var(--panel);color:var(--ink);transition:border-color .15s}
.f:hover{border-color:var(--ink3)}
input[type=range].f{height:20px;border:0;padding:0;accent-color:var(--acc)}
.seg{display:flex;background:var(--soft);border-radius:8px;padding:3px;height:36px}
.seg button{flex:1;border:0;background:none;color:var(--ink2);font:600 12px system-ui,sans-serif;border-radius:6px;cursor:pointer;white-space:nowrap}
.seg button.on{background:var(--panel);color:var(--ink);box-shadow:0 1px 2px rgba(0,0,0,.08)}
.f:focus-visible,.seg button:focus-visible,.themebtn:focus-visible,.tabs button:focus-visible,summary:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.match{font-size:12px;color:var(--ink2);margin:10px 0 0;min-height:18px}
details{border-top:1px solid var(--line);margin-top:14px;padding-top:12px}
summary{cursor:pointer;font-size:12px;font-weight:600;color:var(--ink2);list-style:none;display:flex;justify-content:space-between}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";color:var(--ink3);font-weight:400}
details[open]>summary::after{content:"−"}
.adv{display:grid;gap:12px;margin-top:12px}
.scope{font-size:12px;color:var(--ink3);margin:14px 0 0}
/* answer */
.main{display:grid;gap:16px}
.ans{padding:22px 24px}
.ans h2{font:650 clamp(20px,2.4vw,26px)/1.25 system-ui,sans-serif;letter-spacing:-.02em;margin:0;display:flex;flex-wrap:wrap;align-items:center;gap:10px}
.pill{display:inline-flex;align-items:center;gap:6px;font:700 12px system-ui;letter-spacing:.04em;text-transform:uppercase;padding:4px 10px;border-radius:999px;background:color-mix(in srgb,currentColor 12%,transparent)}
.pill::before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor}
.ans h2 .ask{color:var(--ink3);font-weight:500;font-size:14px;margin-left:auto}
.why{color:var(--ink2);margin:8px 0 0}
.v-YES{color:var(--green)}.v-NO{color:var(--red)}.v-CLOSE{color:var(--amber)}
.kp{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
@media(max-width:640px){.kp{grid-template-columns:1fr}}
.k{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.k .t{font:600 11px system-ui;letter-spacing:.06em;text-transform:uppercase;color:var(--ink3)}
.k .n{font:650 26px/1.2 system-ui,sans-serif;letter-spacing:-.02em;margin-top:6px;white-space:nowrap}
.k .s{font-size:12px;color:var(--ink2);margin-top:2px}
#flags:empty{display:none}
#flags{padding:6px 0}
.flag{margin:0;padding:10px 18px 10px 38px;position:relative;font-size:13px;color:var(--ink2);border-bottom:1px solid var(--line)}
.flag:last-child{border-bottom:0}
.flag::before{content:"";position:absolute;left:18px;top:17px;width:7px;height:7px;border-radius:50%;background:var(--amber)}
.det{padding:4px 18px 14px}
.det details{border:0;margin:0;padding-top:12px}
table{width:100%;border-collapse:collapse;font-size:13px;margin-top:8px}
th,td{text-align:right;padding:8px 10px;border-bottom:1px solid var(--line);white-space:nowrap}
th:first-child,td:first-child,th.lft,td.lft{text-align:left;white-space:normal}
th{font:600 11px system-ui;letter-spacing:.06em;text-transform:uppercase;color:var(--ink3);background:var(--panel);position:sticky;top:0}
tbody tr:hover td,#dt tr:hover td{background:var(--soft)}
tr.tot td{font-weight:700;border-bottom:0;border-top:1px solid var(--ink3)}
.note{font-size:12px;color:var(--ink2);margin:10px 0 0}
.foot{font-size:12px;color:var(--ink3);margin-top:24px}
/* pipeline */
.counts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin-bottom:16px}
@media(max-width:720px){.counts{grid-template-columns:1fr 1fr}}
.toolbar{display:flex;gap:12px;align-items:end;padding:14px 18px;border-bottom:1px solid var(--line)}
.toolbar>div{width:240px}
.toolbar .note{margin:0 0 8px auto}
.tscroll{overflow:auto;max-height:65vh;padding:0 8px 8px}
.dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:currentColor;margin-right:8px;vertical-align:1px}
@media print{.themebtn,.tabs,.bar,details:not([open]){display:none}.grid{grid-template-columns:1fr}.side{position:static}
 :root{--bg:#fff;--panel:#fff;--ink:#000;--ink2:#444;--soft:#eee;color-scheme:light}}
</style></head><body>
<header class="bar">
 <div class="brand"><span class="logo">Z</span>ZZKS Deal Desk <span class="tag">Internal</span></div>
 <nav class="tabs" role="tablist">
  <button type="button" class="on" data-p="check">Screen a unit</button>
  <button type="button" data-p="deals">Pipeline</button>
 </nav>
 <span class="stamp" id="stamp"></span>
 <button class="themebtn" id="theme" type="button" aria-label="Switch to dark mode"></button>
</header>
<div class="wrap">
<div class="pane on" id="p-check"><div class="grid">
 <aside class="card side">
  <p class="h">Unit</p>
  <div class="in">
   <div><label class="l" for="where">Building or area</label><input class="f" id="where" list="wlist" autocomplete="off" placeholder="Building name or area"><datalist id="wlist"></datalist></div>
   <div><label class="l" for="rooms">Bedrooms</label><select class="f" id="rooms"><option value="1">1 / studio</option><option value="2">2</option><option value="3" selected>3</option><option value="4">4+</option></select></div>
   <div><label class="l" for="ask">Asking rent (RM / month)</label><input class="f" id="ask" type="number" min="300" step="50" value="1500" inputmode="numeric"></div>
  </div>
  <p class="match" id="match"></p>
  <details id="assume"><summary>Assumptions</summary>
   <div class="adv">
    <div><span class="l">Operator level</span><div class="seg" id="skill" role="group" aria-label="Host skill"><button type="button" data-v="avg" class="on">Average</button><button type="button" data-v="top">Top quarter</button></div></div>
    <div><label class="l" for="disc">Lease discount · <b id="discv">0%</b></label><input class="f" id="disc" type="range" min="0" max="20" step="1" value="0"></div>
    <div><label class="l" for="furn">Furnishing (RM)</label><input class="f" id="furn" type="number" min="3000" max="60000" step="500" value="15000"></div>
    <div><label class="l" for="size">Size (sq ft)</label><input class="f" id="size" type="number" min="250" max="4000" step="10" value="900"></div>
   </div>
  </details>
  <p class="scope">High-rise only (condo, apartment, serviced residence) in KL and Selangor. No landed houses.</p>
 </aside>
 <div class="main">
  <section class="card ans" aria-live="polite">
   <h2 id="h1"></h2>
   <p class="why" id="why"></p>
  </section>
  <div class="kp" id="kp"></div>
  <div class="card" id="flags"></div>
  <div class="card det"><details id="more"><summary>Profit breakdown</summary>
   <table id="wf"></table>
   <p class="note" id="mnote"></p>
  </details></div>
 </div>
</div></div>

<div class="pane" id="p-deals">
 <div class="counts" id="counts"></div>
 <div class="card">
  <div class="toolbar">
   <div><label class="l" for="dv">Status</label><select class="f" id="dv"><option value="YES" selected>YES</option><option value="CLOSE CALL">YES or close call</option><option value="ALL">All buildings</option></select></div>
   <div><label class="l" for="dq">Search</label><input class="f" id="dq" autocomplete="off" placeholder="Building or area"></div>
   <p class="note" id="dealhead"></p>
  </div>
  <div class="tscroll"><table id="dt"></table></div>
 </div>
 <p class="note" id="dnote"></p>
</div>
<div class="foot" id="foot"></div>
</div>
<script>{
const A=__ARB__,R=__RENT__;
{const root=document.documentElement,btn=document.getElementById("theme");
 const SUN='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
 const MOON='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>';
 const set=t=>{root.dataset.theme=t;btn.innerHTML=t==="dark"?SUN:MOON;btn.setAttribute("aria-label",t==="dark"?"Switch to light mode":"Switch to dark mode");try{localStorage.setItem("arb-theme",t)}catch(e){}};
 let t0=null;try{t0=localStorage.getItem("arb-theme")}catch(e){}
 set(t0||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"));btn.onclick=()=>set(root.dataset.theme==="dark"?"light":"dark")}
const $=id=>document.getElementById(id),rm=x=>(x<0?"−":"")+"RM "+Math.abs(Math.round(x)).toLocaleString("en-MY"),pct=x=>Math.round(x*100)+"%";
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const LABEL={"YES":"YES","CLOSE CALL":"Close call","NO":"NO"},VC=v=>v==="YES"?"v-YES":v==="NO"?"v-NO":"v-CLOSE";

// ---------------- shared draws (same numbers as notebooks/14_arbitrage_screen.py)
const N=A.n_draws,raw=atob(A.draws_b64),u8=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)u8[i]=raw.charCodeAt(i);
const F=new Float32Array(u8.buffer),Z=new Float64Array(N),CL=new Float64Array(N),UT=new Float64Array(N),NT=new Float64Array(N),FU=new Float64Array(N),NG=new Float64Array(N);
for(let i=0;i<N;i++){Z[i]=F[i*6];CL[i]=F[i*6+1];UT[i]=F[i*6+2];NT[i]=F[i*6+3];FU[i]=F[i*6+4];NG[i]=F[i*6+5]}
const K=(1-A.fee)-A.maint,BASE={clean:A.cost.cleaning[1],util:A.cost.utilities[1],net:A.cost.internet[1]};
const monthProfit=(g,lease,adr,c,furn)=>g*K-c.clean*g/adr/A.stay-c.util-c.net-furn/36-lease;
// a building named only after a place is not a building (same exceptions as clean.PLACE_NOT)
const PLACE=new Set(["kuala lumpur","selangor","kl",...A.areas.map(a=>a.area.toLowerCase())].filter(n=>!["i-city","solaris dutamas"].includes(n)));
// F7: Petaling Jaya council licenses short stays only in serviced apartments / SOHO (and SOVO/SOFO or limited-commercial zones)
const MBPJ=new Set(A.council.areas),TOK=new Set(A.council.types_ok);
const inPJ=a=>a.region==="Selangor"&&MBPJ.has(a.area);
// u: {a: area row, rooms, lease, skill, disc, furn, bname, btype}
function decide(u){
 const a=u.a,bf=a.bed[Math.min(Math.max(Math.round(u.rooms),1),4)-1],med=u.skill==="top"?a.p50*(a.p75/a.p50):a.p50;
 const lease=u.lease*(1-(u.disc||0)),fs=(u.furn||15000)/15000,s=a.season;
 let wins=0,Lsum=0,Gsum=0;const gm=med*bf;
 for(let i=0;i<N;i++){const g0=gm*Math.exp(a.sigma*Z[i]),li=lease*NG[i],fi=FU[i]*fs;let cash=0;
  for(let m=0;m<A.months;m++){const g=g0*s[m];cash+=g*K-CL[i]*g/a.adr/A.stay-UT[i]-NT[i]-li}
  Lsum+=0.7*fi+2*li;if(cash>=fi){wins++;Gsum+=cash-fi}}
 const p=wins/N,loss=Lsum/N,gain=wins?Gsum/wins:0,cut=gain>0?loss/(loss+gain):1;
 const furn=u.furn||15000,bp=monthProfit(gm,lease,a.adr,BASE,furn);
 let v=bp<0?"NO":p>cut?"YES":p>cut-A.close_band?"CLOSE CALL":"NO";  // checkpoint 4: a loss at the base case is always NO
 if(v==="YES"&&!a.own_page)v="CLOSE CALL";  // no market page of its own (mistakes log #35: this line sat inside the comment above)
 if(v==="YES"&&u.bname&&PLACE.has(u.bname.toLowerCase().trim()))v="CLOSE CALL";  // F3: a place name is not a building
 const bb=u.bname?B.get(u.bname):null;  // F8: far below the building's usual rent = probably a single room
 const room=!u.noroom&&!!(bb&&bb.n>=R.min_n&&u.size&&u.lease<A.room_ratio*bb.psf*u.size*R.cpi_uplift);
 if(v==="YES"&&room)v="CLOSE CALL";
 const council=inPJ(a)&&u.btype?!TOK.has(u.btype):false;  // F7: known unit type the council will not license
 if(council)v="NO";else if(inPJ(a)&&!u.btype&&v==="YES")v="CLOSE CALL";  // PJ, type unknown: check before viewing
 return{p,cut,gain,loss,bp,v,gm,bf,lease,council,room}}
// the highest lease that still gives YES (verdict falls as the lease rises)
function maxYesLease(u){if(!u.a.own_page||(inPJ(u.a)&&!u.btype))return null;const t=x=>decide({...u,lease:x,disc:0,noroom:true}).v==="YES";  // F8 judges the asking rent, not our offer
 if(!t(0))return-1;let lo=0,hi=Math.max(20000,u.lease*3);for(let k=0;k<22;k++){const mid=(lo+hi)/2;t(mid)?lo=mid:hi=mid}return lo}
const beLease=(gm,adr,furn)=>gm*(K-BASE.clean/adr/A.stay)-BASE.util-BASE.net-furn/36;
function erf(x){const t=1/(1+0.3275911*Math.abs(x)),y=1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-0.284496736)*t+0.254829592)*t*Math.exp(-x*x);return x>=0?y:-y}
const Phi=z=>0.5*(1+erf(z/Math.SQRT2));

// ---------------- fair long-term rent (LightGBM tree walk, notebooks/09)
const C=R.building_cols,B=new Map(R.buildings.map(r=>[r[0],Object.fromEntries(C.map((c,i)=>[c,r[i]]))]));
const CODE={};for(const c in R.cats)CODE[c]=new Map(R.cats[c].map((v,i)=>[v,i]));
function lgbm(x){let s=0;for(const t of R.trees){let i=0,n=t[0];while(n.length>1){const v=x[n[0]],th=n[1];i=(Array.isArray(th)?th.includes(v):v<=th)?n[2]:n[3];n=t[i]}s+=n[0]}return s}
function fair(b,area,size,rooms){const u=b?{size,rooms,bath:Math.max(1,Math.min(rooms,Math.round(b.bath))),park:b.park,type:b.type,area:b.area,has_aircon:b.has_aircon,near_rail:b.near_rail,fac_swimming_pool:b.fac_swimming_pool,fac_gymnasium:b.fac_gymnasium,fac_security:b.fac_security,fac_minimart:b.fac_minimart}
  :{size,rooms,bath:Math.min(rooms,2),park:1,type:"Condominium",area,has_aircon:0,near_rail:0,fac_swimming_pool:1,fac_gymnasium:1,fac_security:1,fac_minimart:0};
 const v={size_sqft:u.size,rooms:u.rooms,bathroom:u.bath,parking:u.park,has_aircon:u.has_aircon,near_rail:u.near_rail,fac_swimming_pool:u.fac_swimming_pool,fac_gymnasium:u.fac_gymnasium,
  fac_security:u.fac_security,fac_minimart:u.fac_minimart,fur:CODE.fur.get("Not Furnished"),property_type:CODE.property_type.get(u.type),area:CODE.area.get(u.area)};
 const g=lgbm(R.features.map(f=>v[f]));
 if(b&&b.n>=R.min_n){const w=R.w_building;return{e:(w*b.psf*size+(1-w)*g)*R.cpi_uplift,q:R.q_known}}
 return{e:g*R.cpi_uplift,q:R.q_new}}

// ---------------- inputs: one "building or area" box, bedrooms, asking rent
const AREAS=A.areas.map((a,i)=>({...a,i,key:a.area+" ("+a.region+")"}));
const findArea=(area,region)=>AREAS.find(a=>a.area===area&&a.region===region)||AREAS.find(a=>a.area===area);
const BYKEY=new Map(AREAS.map(a=>[a.key.toLowerCase(),a]));
$("wlist").innerHTML=AREAS.slice().sort((x,y)=>y.n-x.n).map(a=>`<option value="${esc(a.key)}">`).join("")
 +R.buildings.filter(r=>r[3]>=2).map(r=>`<option value="${esc(r[0])}">`).join("");
// resolve the box: exact building name, else an area key, else an area name inside the text
function where(){const t=$("where").value.trim(),lo=t.toLowerCase();
 if(!t)return null;
 if(B.has(t)){const b=B.get(t),a=findArea(b.area,A.bregion[t]);if(a)return{a,b}}
 const bi=[...B.keys()].find(n=>n.toLowerCase()===lo);if(bi){const b=B.get(bi),a=findArea(b.area,A.bregion[bi]);if(a)return{a,b}}
 if(BYKEY.has(lo))return{a:BYKEY.get(lo),b:null};
 const hits=AREAS.filter(a=>lo.includes(a.area.toLowerCase())).sort((x,y)=>y.area.length-x.area.length||y.n-x.n);
 if(hits.length){const reg=/selangor/.test(lo)?"Selangor":/kuala lumpur|\bkl\b/.test(lo)?"Kuala Lumpur":null;
  return{a:(reg&&hits.find(a=>a.region===reg&&a.area===hits[0].area))||hits[0],b:null}}
 return null}
let skill="avg";
$("skill").onclick=e=>{const b=e.target.closest("button");if(!b)return;skill=b.dataset.v;[...$("skill").children].forEach(x=>x.classList.toggle("on",x===b));draw()};
document.querySelector(".tabs").onclick=e=>{const b=e.target.closest("button");if(!b)return;[...b.parentNode.children].forEach(x=>x.classList.toggle("on",x===b));
 document.querySelectorAll(".pane").forEach(p=>p.classList.toggle("on",p.id==="p-"+b.dataset.p))};

const RULE={"1 exact name":"",
 "1b same city council (hand-checked)":"Airbnb figures borrowed from the city council's market. Check this building's own Airbnb listings before signing.",
 "2 nearest town <= 8 km":"Airbnb figures from the nearest market within 8 km.",
 "4 estimated (Stage C)":"No Airbnb market data for this area: we use the average of other markets, so the answer is a close call at most.",
 "KL city average":"No Airbnb market data for this area: we use the average of other KL markets, so the answer is a close call at most."};

function draw(){
 const w=where();$("discv").textContent=$("disc").value+"%";
 if(!w){$("match").textContent="Pick an area or building from the list.";$("h1").textContent="";$("why").textContent="";$("kp").innerHTML="";$("flags").innerHTML="";$("wf").innerHTML="";$("mnote").textContent="";return}
 const a=w.a,b=w.b,furn=Math.max(1000,+$("furn").value||15000),size=Math.max(250,Math.min(4000,+$("size").value||900));
 const u={a,rooms:+$("rooms").value,lease:Math.max(0,+$("ask").value||0),skill,disc:(+$("disc").value||0)/100,furn,bname:b?b.prop_name:"",btype:b?b.type:"",size};
 const D=decide(u);
 $("match").textContent=b?`${b.prop_name}: ${a.key} · ${b.n} of our listings in this building`:`${a.key} · ${a.n} of our listings in this area`;
 // the answer
 const my=maxYesLease(u),be=beLease(D.gm,a.adr,furn);
 const offer=D.council?"the council does not license short stays here":my===null?(be>0?`breaks even at ${rm(be)}`:"do not lease at any price"):my<0?"do not lease at any price":`offer up to ${rm(my)}`;
 $("h1").innerHTML=`<span class="pill ${VC(D.v)}">${LABEL[D.v]}</span> <span>${offer.charAt(0).toUpperCase()+offer.slice(1)}</span> <span class="ask">Asking ${rm(u.lease)}</span>`;
 const beg=(D.lease+BASE.util+BASE.net+furn/36)/(K-BASE.clean/a.adr/A.stay),bpct=Phi((Math.log(beg/D.bf)-Math.log(a.p50))/a.sigma);
 const who=skill==="top"?"a top-quarter Airbnb":"a typical Airbnb";
 $("why").textContent=(D.bp<0?`At ${who} here it loses ${rm(-D.bp)} a month.`:`At ${who} here it makes ${rm(D.bp)} a month.`)
  +` To break even it must earn more than ${pct(bpct)} of local Airbnbs.`;
 // three numbers
 const med=skill==="top"?a.p75:a.p50,ratio=med/a.p50,HI={clean:A.cost.cleaning[2],util:A.cost.utilities[2],net:A.cost.internet[2]},LO={clean:A.cost.cleaning[0],util:A.cost.utilities[0],net:A.cost.internet[0]};
 const low=monthProfit(a.p25*ratio*D.bf,D.lease,a.adr,HI,furn*A.cost.furnishing[2]/15000),high=monthProfit(a.p75*ratio*D.bf,D.lease,a.adr,LO,furn*A.cost.furnishing[0]/15000);
 const cashm=D.bp+furn/36,pay=cashm>0?furn/cashm:Infinity;
 $("kp").innerHTML=`<div class="k"><div class="t">Profit a month</div><div class="n ${D.bp>=0?"v-YES":"v-NO"}">${rm(D.bp)}</div><div class="s">${rm(low)} to ${rm(high)} (bad to good case)</div></div>
  <div class="k"><div class="t">Repays furniture in 12 months</div><div class="n">${pct(D.p)}</div><div class="s">needs more than ${pct(D.cut)} to be worth the risk</div></div>
  <div class="k"><div class="t">Payback</div><div class="n">${isFinite(pay)?Math.round(pay)+" months":"never"}</div><div class="s">${rm(furn)} of furniture, 24-month lease</div></div>`;
 // warnings only when they apply
 const fl=[];
 if(RULE[a.rule])fl.push(RULE[a.rule]);
 if(D.room)fl.push(`The asking rent is less than half of what this building usually rents for at ${size} sq ft: probably a single room, not the whole unit. Check before viewing (size is under Assumptions).`);
 if(inPJ(a))fl.push(D.council?`Petaling Jaya City Council licenses short stays only in serviced apartments, SOHO/SOVO/SOFO or units in limited-commercial zones, never in low-cost flats. This building is listed as ${b.type}.`
  :b?`Petaling Jaya City Council licenses short stays here only with a yearly licence held by a registered company, with the building management's consent.`
  :"Petaling Jaya City Council licenses short stays only in serviced apartments, SOHO/SOVO/SOFO or units in limited-commercial zones, never in low-cost flats. Pick the building to check.");
 if(skill==="top")fl.push("Assumes we earn like a top-quarter host. Use this only once the pilot proves it.");
 if(Math.abs(D.p-D.cut)<A.flip_band)fl.push("Borderline: a small change in costs could flip the answer.");
 if(isFinite(pay)&&pay>24&&D.v!=="NO")fl.push(`Repaying the furniture takes ${Math.round(pay)} months, longer than a 24-month lease: we would need a renewal.`);
 if(D.v!=="NO")fl.push("Before signing: check the building allows short stays (management can ban them).");
 $("flags").innerHTML=fl.map(x=>`<p class="flag">${esc(x)}</p>`).join("");
 // breakdown, folded away
 const g=D.gm,stays=g/a.adr/A.stay;
 const rows=[["Airbnb income ("+(skill==="top"?"top-quarter":"median")+" unit, "+(u.rooms>=4?"4+":u.rooms)+" bedrooms)",g],["Airbnb host fee (15.5%)",-g*A.fee],["Maintenance (3%)",-g*A.maint],[`Cleaning (${stays.toFixed(1)} stays × RM ${BASE.clean})`,-BASE.clean*stays],
  ["Utilities and internet",-(BASE.util+BASE.net)],[`Furniture used up (${rm(furn)} over 36 months)`,-furn/36],["Lease to the owner"+(u.disc>0?` (${pct(u.disc)} discount)`:""),-D.lease]];
 $("wf").innerHTML=rows.map(r=>`<tr><td>${r[0]}</td><td>${rm(r[1])}</td></tr>`).join("")+`<tr class="tot"><td>Profit a month</td><td>${rm(D.bp)}</td></tr>`;
 const FR=fair(b,b?b.area:a.area,size,u.rooms);
 $("mnote").textContent=`Airbnb market: "${a.market}" (AirROI). Fair long-term rent for an empty unit like this: ${rm(FR.e)} (8 in 10 between ${rm(FR.e*Math.exp(FR.q[0]))} and ${rm(FR.e*Math.exp(FR.q[1]))}). `
  +`If it goes wrong we lose about ${rm(D.loss)}: 70% of the furniture plus 2 months' lease to leave. The deposit (3.5 months, ${rm(3.5*D.lease)}) comes back at the end.`;
}
["where","rooms","ask","disc","furn","size"].forEach(id=>$(id).addEventListener("input",draw));
$("where").addEventListener("change",draw);

// ---------------- deal list (precomputed by notebook 14; building summaries only)
const DC=A.deal_cols,DL=A.deals.map(r=>Object.fromEntries(DC.map((c,i)=>[c,r[i]])));
const cnt=A.counts;
$("counts").innerHTML=Object.entries(cnt).map(([k,c])=>`<div class="k"><div class="t">${esc(k)}</div><div class="n"><span class="v-YES">${c.YES}</span><span style="color:var(--ink3);font-weight:400"> / ${c.n.toLocaleString()}</span></div><div class="s"><span class="v-CLOSE">${c["CLOSE CALL"]} close</span> · <span class="v-NO">${c.NO.toLocaleString()} no</span></div></div>`).join("");
function drawDeals(){const f=$("dv").value,q=$("dq").value.trim().toLowerCase();
 let r=DL.filter(d=>f==="ALL"||(f==="YES"?d.yes>0:d.yes+d.close>0)).filter(d=>!q||(d.prop_name+" "+d.area).toLowerCase().includes(q));
 r.sort((x,y)=>(y.profit??-1e9)-(x.profit??-1e9));const shown=r.slice(0,100);
 $("dealhead").textContent=`${r.length.toLocaleString()} buildings`;
 $("dt").innerHTML=`<tr><th>Building</th><th class="lft">Area</th><th>YES</th><th>Asking rent</th><th>Break-even rent</th><th>Profit / month</th></tr>`+
  shown.map(d=>`<tr><td><span class="dot ${VC(d.best)}"></span>${esc(d.prop_name)}</td><td class="lft">${esc(d.area)}</td><td class="v-YES">${d.yes||""}</td><td>${rm(d.lease)}</td>
   <td>${d.max_lease>0?rm(d.max_lease):"none"}</td><td class="${d.profit>=0?"v-YES":"v-NO"}">${rm(d.profit)}</td></tr>`).join("");
 $("dnote").textContent=`${r.length>shown.length?`Top ${shown.length} by profit shown. `:""}Medians over each building's listings. Break-even rent: the most rent that still breaks even at a typical Airbnb. Dot: best status in the building.`}
$("dv").onchange=drawDeals;$("dq").oninput=drawDeals;drawDeals();
$("stamp").textContent=`${cnt["All listings"].n.toLocaleString()} listings · ${N.toLocaleString()} draws · seed ${A.seed}`;
$("foot").textContent=`Rents: mudah.my listings (Mar 2023) raised ${pct(A.cpi_uplift-1)} by the DOSM rent index. Airbnb figures: AirROI (Dec 2026). The answer uses the same ${N.toLocaleString()} simulated years (seed ${A.seed}) as the deal screen. Tested parts: reports/arbitrage_analysis.md.`;

window.__arb={decide,maxYesLease,areas:AREAS,findArea,n:N,F,where};
$("where").value=findArea("Cheras","Kuala Lumpur").key;
draw();
}</script></body></html>"""

out = HTML.replace("__ARB__", json.dumps(A, separators=(",", ":"))).replace("__RENT__", json.dumps(R, separators=(",", ":")))
(ROOT / "tool" / "arbitrage.html").write_text(out)
print(f"Wrote tool/arbitrage.html ({len(out) / 1e3:,.0f} KB)")
