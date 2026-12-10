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
<title>Deal screen: should we lease this unit for Airbnb?</title>
<style>
/* VOICE  an operator's screen: three inputs, one answer, the most we would pay; detail only on request
   COLOUR white ground, black ink; green = YES, amber = close call / caution, red = NO */
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0e1116);--ink:light-dark(#121417,#eef0f3);--ink2:light-dark(#5d636c,#9aa1ab);
--line:light-dark(#e4e6ea,#262b33);--card:light-dark(#ffffff,#141920);--soft:light-dark(#f3f5f8,#1a2029);
--blue:#0a5cff;--green:#00a05a;--red:#e6261f;--amber:#c98800}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{position:relative;max-width:880px;margin:0 auto;padding:clamp(18px,3vw,36px) max(4vw,16px) 40px}
.themebtn{position:absolute;top:clamp(18px,3vw,36px);right:max(4vw,16px);width:40px;height:40px;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer;display:grid;place-items:center;padding:0}
h1{font-size:clamp(24px,3.2vw,32px);line-height:1.15;font-weight:800;letter-spacing:-.02em;margin:0;padding-right:56px}
.scope{color:var(--ink2);font-size:14px;margin:4px 0 0}
.tabs{display:flex;gap:4px;margin:18px 0 16px;border-bottom:1px solid var(--line)}
.tabs button{border:0;background:none;color:var(--ink2);font:700 15px system-ui,sans-serif;padding:8px 12px;cursor:pointer;border-bottom:3px solid transparent}
.tabs button.on{color:var(--ink);border-bottom-color:var(--ink)}
.pane{display:none}.pane.on{display:block}
.in{display:grid;grid-template-columns:2fr 1fr 1.2fr;gap:12px;align-items:end}
@media(max-width:640px){.in{grid-template-columns:1fr 1fr}.in .wide{grid-column:1/-1}}
label.l,span.l{display:block;font-size:13px;font-weight:600;color:var(--ink2);margin-bottom:6px}
.f{width:100%;height:44px;border:1px solid var(--line);border-radius:12px;padding:0 12px;font:700 16px system-ui,sans-serif;background:var(--card);color:var(--ink)}
.seg{display:flex;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--card);height:44px}
.seg button{flex:1;border:0;background:none;color:var(--ink);font:700 14px system-ui,sans-serif;padding:0 8px;cursor:pointer;white-space:nowrap}
.seg button.on{background:var(--ink);color:var(--bg)}
.f:focus-visible,.seg button:focus-visible,.themebtn:focus-visible,.tabs button:focus-visible,summary:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.match{font-size:13px;color:var(--ink2);margin:6px 0 0;min-height:20px}
details{margin-top:10px}
summary{cursor:pointer;font-weight:700;font-size:14px;color:var(--ink2)}
.adv{display:grid;grid-template-columns:2fr 1fr 1fr 1fr;gap:12px;margin-top:10px;align-items:end}
@media(max-width:640px){.adv{grid-template-columns:1fr 1fr}}
.ans{margin-top:22px;border:1px solid var(--line);border-radius:18px;padding:20px 22px;background:var(--card)}
.ans h2{font:800 clamp(24px,3.4vw,34px)/1.15 system-ui,sans-serif;letter-spacing:-.02em;margin:0}
.ans h2 .ask{color:var(--ink2);font-weight:600;font-size:.6em;white-space:nowrap}
.why{color:var(--ink2);margin:6px 0 0}
.v-YES{color:var(--green)}.v-NO{color:var(--red)}.v-CLOSE{color:var(--amber)}
.kp{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:16px 0 4px}
@media(max-width:640px){.kp{grid-template-columns:1fr}}
.k{border:1px solid var(--line);border-radius:14px;padding:10px 14px}
.k .t{font-size:13px;font-weight:600;color:var(--ink2)}
.k .n{font:800 26px/1.15 system-ui,sans-serif;letter-spacing:-.02em;margin-top:2px;white-space:nowrap}
.k .s{font-size:13px;color:var(--ink2)}
.flag{margin:10px 0 0;padding:8px 12px;border-left:4px solid var(--amber);background:color-mix(in srgb,var(--amber) 9%,transparent);border-radius:6px;font-size:14px}
table{width:100%;border-collapse:collapse;font-size:14px;margin-top:8px}
th,td{text-align:right;padding:5px 8px;border-bottom:1px solid var(--line);white-space:nowrap}
th:first-child,td:first-child,th.lft,td.lft{text-align:left;white-space:normal}
th{font-size:12px;color:var(--ink2);font-weight:700}
tr.tot td{font-weight:800;border-top:2px solid var(--ink)}
.note{font-size:14px;color:var(--ink2);margin:8px 0 0}
.foot{font-size:13px;color:var(--ink2);margin-top:22px;border-top:1px solid var(--line);padding-top:10px}
.counts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-bottom:12px}
@media(max-width:640px){.counts{grid-template-columns:1fr 1fr}}
.tscroll{overflow-x:auto}
@media print{.themebtn,.tabs,details:not([open]){display:none}
 :root{--bg:#fff;--ink:#000;--ink2:#444;--card:#fff;--soft:#eee;color-scheme:light}}
</style></head><body><div class="wrap">
<button class="themebtn" id="theme" type="button" aria-label="Switch to dark mode"></button>
<h1>Should we lease this unit for Airbnb?</h1>
<p class="scope">Condos, apartments and service residences in KL and Selangor. Landed houses are not covered: our rent data has almost none.</p>
<div class="tabs" role="tablist">
 <button type="button" class="on" data-p="check">Check a unit</button>
 <button type="button" data-p="deals">Deal list</button>
</div>

<div class="pane on" id="p-check">
 <div class="in">
  <div class="wide"><label class="l" for="where">Building or area</label><input class="f" id="where" list="wlist" autocomplete="off" placeholder="e.g. Cheras (Kuala Lumpur) or a building name"><datalist id="wlist"></datalist></div>
  <div><label class="l" for="rooms">Bedrooms</label><select class="f" id="rooms"><option value="1">1 / studio</option><option value="2">2</option><option value="3" selected>3</option><option value="4">4+</option></select></div>
  <div><label class="l" for="ask">Asking rent, RM/month</label><input class="f" id="ask" type="number" min="300" step="50" value="1500" inputmode="numeric"></div>
 </div>
 <p class="match" id="match"></p>
 <details id="assume"><summary>Assumptions (base case unless changed)</summary>
  <div class="adv">
   <div><span class="l">How we run it</span><div class="seg" id="skill" role="group" aria-label="Host skill"><button type="button" data-v="avg" class="on">Average host</button><button type="button" data-v="top">Top-quarter host</button></div></div>
   <div><label class="l" for="disc">Lease discount: <b id="discv">0%</b></label><input class="f" id="disc" type="range" min="0" max="20" step="1" value="0" style="padding:0"></div>
   <div><label class="l" for="furn">Furnishing, RM</label><input class="f" id="furn" type="number" min="3000" max="60000" step="500" value="15000"></div>
   <div><label class="l" for="size">Size, sq ft</label><input class="f" id="size" type="number" min="250" max="4000" step="10" value="900"></div>
  </div>
 </details>

 <section class="ans" aria-live="polite">
  <h2 id="h1"></h2>
  <p class="why" id="why"></p>
  <div class="kp" id="kp"></div>
  <div id="flags"></div>
  <details id="more"><summary>How the profit is worked out</summary>
   <table id="wf"></table>
   <p class="note" id="mnote"></p>
  </details>
 </section>
</div>

<div class="pane" id="p-deals">
 <p class="note" id="dealhead" style="margin:0 0 12px"></p>
 <div class="counts" id="counts"></div>
 <div class="in" style="grid-template-columns:1fr 1fr">
  <div><label class="l" for="dv">Show</label><select class="f" id="dv"><option value="YES" selected>Buildings with a YES</option><option value="CLOSE CALL">YES or close call</option><option value="ALL">All buildings</option></select></div>
  <div><label class="l" for="dq">Building or area contains</label><input class="f" id="dq" autocomplete="off"></div>
 </div>
 <div class="tscroll"><table id="dt"></table></div>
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
// u: {a: area row, rooms, lease, skill, disc, furn, bname}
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
 return{p,cut,gain,loss,bp,v,gm,bf,lease}}
// the highest lease that still gives YES (verdict falls as the lease rises)
function maxYesLease(u){if(!u.a.own_page)return null;const t=x=>decide({...u,lease:x,disc:0}).v==="YES";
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
 const u={a,rooms:+$("rooms").value,lease:Math.max(0,+$("ask").value||0),skill,disc:(+$("disc").value||0)/100,furn,bname:b?b.prop_name:""};
 const D=decide(u);
 $("match").textContent=b?`${b.prop_name}: ${a.key} · ${b.n} of our listings in this building`:`${a.key} · ${a.n} of our listings in this area`;
 // the answer
 const my=maxYesLease(u),be=beLease(D.gm,a.adr,furn);
 const offer=my===null?(be>0?`breaks even at ${rm(be)}`:"do not lease at any price"):my<0?"do not lease at any price":`offer up to ${rm(my)}`;
 $("h1").innerHTML=`<span class="${VC(D.v)}">${LABEL[D.v]}</span>: ${offer} <span class="ask">asking ${rm(u.lease)}</span>`;
 const beg=(D.lease+BASE.util+BASE.net+furn/36)/(K-BASE.clean/a.adr/A.stay),bpct=Phi((Math.log(beg/D.bf)-Math.log(a.p50))/a.sigma);
 const who=skill==="top"?"a top-quarter Airbnb":"a typical Airbnb";
 $("why").textContent=(D.bp<0?`At ${who} here it loses ${rm(-D.bp)} a month.`:`At ${who} here it makes ${rm(D.bp)} a month.`)
  +` To break even it must earn more than ${pct(bpct)} of local Airbnbs.`;
 // three numbers
 const med=skill==="top"?a.p75:a.p50,ratio=med/a.p50,HI={clean:A.cost.cleaning[2],util:A.cost.utilities[2],net:A.cost.internet[2]},LO={clean:A.cost.cleaning[0],util:A.cost.utilities[0],net:A.cost.internet[0]};
 const low=monthProfit(a.p25*ratio*D.bf,D.lease,a.adr,HI,furn*A.cost.furnishing[2]/15000),high=monthProfit(a.p75*ratio*D.bf,D.lease,a.adr,LO,furn*A.cost.furnishing[0]/15000);
 const cashm=D.bp+furn/36,pay=cashm>0?furn/cashm:Infinity;
 $("kp").innerHTML=`<div class="k"><div class="t">Profit a month</div><div class="n ${D.bp>=0?"v-YES":"v-NO"}">${rm(D.bp)}</div><div class="s">${rm(low)} to ${rm(high)} (bad to good case)</div></div>
  <div class="k"><div class="t">Chance it repays the furniture in a year</div><div class="n">${pct(D.p)}</div><div class="s">needs more than ${pct(D.cut)} to be worth the risk</div></div>
  <div class="k"><div class="t">Furniture repaid in</div><div class="n">${isFinite(pay)?Math.round(pay)+" months":"never"}</div><div class="s">${rm(furn)} of furniture, 24-month lease</div></div>`;
 // warnings only when they apply
 const fl=[];
 if(RULE[a.rule])fl.push(RULE[a.rule]);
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
$("dealhead").textContent=`Every listing run through the same check: ${cnt["All listings"].YES} YES in ${A.yes_units.buildings} buildings out of ${cnt["All listings"].n.toLocaleString()} listings.`;
$("counts").innerHTML=Object.entries(cnt).map(([k,c])=>`<div class="k"><div class="t">${esc(k)}</div><div class="n" style="font-size:20px"><span class="v-YES">${c.YES}</span> / <span class="v-CLOSE">${c["CLOSE CALL"]}</span> / <span class="v-NO">${c.NO.toLocaleString()}</span></div><div class="s">YES / close / NO</div></div>`).join("");
function drawDeals(){const f=$("dv").value,q=$("dq").value.trim().toLowerCase();
 let r=DL.filter(d=>f==="ALL"||(f==="YES"?d.yes>0:d.yes+d.close>0)).filter(d=>!q||(d.prop_name+" "+d.area).toLowerCase().includes(q));
 r.sort((x,y)=>(y.profit??-1e9)-(x.profit??-1e9));const shown=r.slice(0,100);
 $("dt").innerHTML=`<tr><th>Building</th><th class="lft">Area</th><th>YES</th><th>Asking rent</th><th>Break-even rent</th><th>Profit a month</th></tr>`+
  shown.map(d=>`<tr><td>${esc(d.prop_name)}</td><td class="lft">${esc(d.area)}</td><td class="v-YES">${d.yes||""}</td><td>${rm(d.lease)}</td>
   <td>${d.max_lease>0?rm(d.max_lease):"none"}</td><td class="${d.profit>=0?"v-YES":"v-NO"}">${rm(d.profit)}</td></tr>`).join("");
 $("dnote").textContent=`${r.length.toLocaleString()} buildings match${r.length>shown.length?`; top ${shown.length} by profit shown`:""}. Medians over each building's listings. Break-even rent: the most rent that still breaks even at a typical Airbnb.`}
$("dv").onchange=drawDeals;$("dq").oninput=drawDeals;drawDeals();
$("foot").textContent=`Rents: mudah.my listings (Mar 2023) raised ${pct(A.cpi_uplift-1)} by the DOSM rent index. Airbnb figures: AirROI (Dec 2026). The answer uses the same ${N.toLocaleString()} simulated years (seed ${A.seed}) as the deal screen. Tested parts: reports/arbitrage_analysis.md.`;

window.__arb={decide,maxYesLease,areas:AREAS,findArea,n:N,F,where};
$("where").value=findArea("Cheras","Kuala Lumpur").key;
draw();
}</script></body></html>"""

out = HTML.replace("__ARB__", json.dumps(A, separators=(",", ":"))).replace("__RENT__", json.dumps(R, separators=(",", ":")))
(ROOT / "tool" / "arbitrage.html").write_text(out)
print(f"Wrote tool/arbitrage.html ({len(out) / 1e3:,.0f} KB)")
