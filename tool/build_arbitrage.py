"""Build tool/arbitrage.html: the in-house deal screen. One self-contained page that works offline.

Design: checkpoint 3 (D3 + 10 improvements), docs/ideation/arbitrage/checkpoint_3.md.
- The verdict reuses the seed-42 draws (4,000; 10,000 only if the stability check fails) exported by notebooks/14_arbitrage_screen.py, so a listing gets the
  same chance, cutoff and verdict as in the deal screen (tests/test_arbitrage_tool.cjs checks 200 rows).
- The fair-rent check walks the LightGBM trees exported by notebooks/09_sewatepat.py (tool/sewatepat_params.json).
Run from repo root after notebooks 09 and 14:  python tool/build_arbitrage.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
A = json.loads((ROOT / "tool" / "arbitrage_params.json").read_text())
S = json.loads((ROOT / "tool" / "sewatepat_params.json").read_text())
R = {k: S[k] for k in ["features", "cats", "trees", "w_building", "min_n", "q_known", "q_new", "premium_ck", "cpi_uplift",
                       "buildings", "building_cols", "test"]}
# Tested numbers shown in "Why trust it" (each from a committed report)
A["trust"] = {
    "stage_b_auc": 0.69, "stage_b_rule_auc": 0.49,           # reports/price_edge.md (B5 gate)
    "stage_c_model": 343, "stage_c_rule": 346,               # reports/airbnb_demand.md (leave-one-out, RM a month)
}

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Deal screen: should we lease this unit for Airbnb?</title>
<style>
/* VOICE  an operator's screen: the verdict and the most we would pay first, then why
   COLOUR white ground, black ink; green = YES, amber = close call / less sure, red = NO */
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0e1116);--ink:light-dark(#121417,#eef0f3);--ink2:light-dark(#5d636c,#9aa1ab);
--line:light-dark(#e4e6ea,#262b33);--card:light-dark(#ffffff,#141920);--soft:light-dark(#f3f5f8,#1a2029);
--blue:#0a5cff;--green:#00a05a;--red:#e6261f;--amber:#c98800}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{position:relative;max-width:1080px;margin:0 auto;padding:clamp(18px,3vw,36px) max(4vw,16px) 48px}
.themebtn{position:absolute;top:clamp(18px,3vw,36px);right:max(4vw,16px);width:44px;height:44px;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer;display:grid;place-items:center;padding:0}
h1{font-size:clamp(26px,3.6vw,38px);line-height:1.1;font-weight:800;letter-spacing:-.02em;margin:0;padding-right:60px}
.tagline{color:var(--ink2);font-weight:600;margin:4px 0 0}
.tabs{display:flex;gap:6px;margin:20px 0 6px;border-bottom:1px solid var(--line)}
.tabs button{border:0;background:none;color:var(--ink2);font:700 15px system-ui,sans-serif;padding:10px 14px;cursor:pointer;border-bottom:3px solid transparent}
.tabs button.on{color:var(--ink);border-bottom-color:var(--ink)}
.pane{display:none}.pane.on{display:block}
textarea{width:100%;min-height:92px;border:1px solid var(--line);border-radius:12px;padding:10px 12px;font:15px/1.4 system-ui,sans-serif;background:var(--card);color:var(--ink);resize:vertical}
.grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px;align-items:end;margin:12px 0 4px}
.grid .w2{grid-column:span 2}
@media(max-width:820px){.grid{grid-template-columns:1fr 1fr}.grid .w2{grid-column:1/-1}}
label.l,span.l{display:block;font-size:13px;font-weight:600;color:var(--ink2);margin-bottom:6px}
.f{width:100%;height:44px;border:1px solid var(--line);border-radius:12px;padding:0 10px;font:700 16px system-ui,sans-serif;background:var(--card);color:var(--ink)}
.seg{display:flex;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--card);height:44px}
.seg button{flex:1;border:0;background:none;color:var(--ink);font:700 14px system-ui,sans-serif;padding:0 8px;cursor:pointer;white-space:nowrap}
.seg button.on{background:var(--ink);color:var(--bg)}
.f:focus-visible,.seg button:focus-visible,.themebtn:focus-visible,.tabs button:focus-visible,.pbtn:focus-visible,textarea:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.basis{font-size:14px;color:var(--ink2);margin:6px 0 0;min-height:21px}
.blk{border-top:1px solid var(--line);padding:20px 0 6px;display:grid;grid-template-columns:44px minmax(0,1fr);gap:4px 14px}
.no{font:800 15px system-ui,sans-serif;width:32px;height:32px;border-radius:50%;background:var(--ink);color:var(--bg);display:grid;place-items:center;margin-top:4px}
.blk h2{font:800 clamp(21px,2.6vw,28px)/1.2 system-ui,sans-serif;letter-spacing:-.01em;margin:0}
.blk .sub{color:var(--ink2);margin:4px 0 0}
.v-YES{color:var(--green)}.v-NO{color:var(--red)}.v-CLOSE{color:var(--amber)}
.badge{display:inline-block;font:700 13px system-ui,sans-serif;border-radius:999px;padding:3px 10px;margin:8px 6px 0 0;border:1px solid var(--line);background:var(--soft)}
.badge.amber{border-color:var(--amber);color:var(--amber);background:color-mix(in srgb,var(--amber) 10%,transparent)}
.badge.red{border-color:var(--red);color:var(--red);background:color-mix(in srgb,var(--red) 8%,transparent)}
.pbar{position:relative;height:74px;margin:14px 0 4px}
.pbar .axis{position:absolute;left:0;right:0;top:30px;height:12px;border-radius:6px;background:var(--soft)}
.pbar .band{position:absolute;top:30px;height:12px;background:color-mix(in srgb,var(--amber) 35%,transparent)}
.pbar .cut{position:absolute;top:20px;height:32px;border-left:3px dashed var(--ink)}
.pbar .pm{position:absolute;top:24px;width:20px;height:24px;margin-left:-10px;border-radius:6px;background:var(--blue)}
.pbar .lab{position:absolute;transform:translateX(-50%);font:700 13px system-ui,sans-serif;white-space:nowrap}
.pbar .lab.t{top:0}.pbar .lab.b{top:54px;color:var(--ink2);font-weight:600}
.kp{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:14px 0 6px}
@media(max-width:700px){.kp{grid-template-columns:1fr}}
.k{border:1px solid var(--line);border-radius:16px;padding:12px 16px;background:var(--card)}
.k .t{font-size:13px;font-weight:600;color:var(--ink2)}
.k .n{font:800 clamp(24px,3vw,32px)/1.1 system-ui,sans-serif;letter-spacing:-.02em;margin-top:4px;white-space:nowrap}
.k .s{font-size:13px;color:var(--ink2);margin-top:4px}
.k.win{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}
table{width:100%;border-collapse:collapse;font-size:14px;margin-top:10px}
th,td{text-align:right;padding:6px 8px;border-bottom:1px solid var(--line);white-space:nowrap}
th:first-child,td:first-child,th.lft,td.lft{text-align:left;white-space:normal}
th{font-size:12px;color:var(--ink2);font-weight:700}
.wf td{padding:4px 8px}.wf tr.tot td{font-weight:800;border-top:2px solid var(--ink)}
.warn{margin:10px 0 0;padding:10px 12px;border-left:4px solid var(--amber);background:color-mix(in srgb,var(--amber) 8%,transparent);border-radius:6px;font-size:14px}
ul.r{margin:8px 0 0;padding-left:20px}ul.r li{margin:4px 0}
.foot{font-size:13px;color:var(--ink2);margin-top:22px;border-top:1px solid var(--line);padding-top:12px}
.pbtn{height:44px;border:1px solid var(--ink);background:var(--ink);color:var(--bg);border-radius:12px;font:700 15px system-ui,sans-serif;padding:0 18px;cursor:pointer}
.counts{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0}
.counts .k{flex:1 1 200px}
.tscroll{overflow-x:auto}
@media print{.themebtn,.pbtn,.tabs,textarea,.seg button:not(.on){display:none}body{font-size:12px}
 :root{--bg:#fff;--ink:#000;--ink2:#444;--card:#fff;--soft:#eee;color-scheme:light}.blk{break-inside:avoid;padding-top:12px}}
</style></head><body><div class="wrap">
<button class="themebtn" id="theme" type="button" aria-label="Switch to dark mode"></button>
<h1>Deal screen: should we lease this unit for Airbnb?</h1>
<p class="tagline">In-house tool. Says NO to most units, and gives the most we would pay for the rest.</p>
<div class="tabs" role="tablist">
 <button type="button" class="on" data-p="check">Check a listing</button>
 <button type="button" data-p="deals">Deal list</button>
 <button type="button" data-p="ceil">Lease ceilings</button>
</div>

<div class="pane on" id="p-check">
 <label class="l" for="paste">Paste the listing text (from any site; nothing is fetched)</label>
 <textarea id="paste" placeholder="e.g. Fully furnished 3 bedroom unit at Pangsapuri ..., Cheras. 900 sq ft. RM 1,500 per month."></textarea>
 <div class="grid">
  <div class="w2"><label class="l" for="bld">Building</label><input class="f" id="bld" list="blist" autocomplete="off" placeholder="Building name"><datalist id="blist"></datalist></div>
  <div class="w2"><label class="l" for="area">Area</label><select class="f" id="area"></select></div>
  <div><label class="l" for="rooms">Bedrooms</label><input class="f" id="rooms" type="number" min="1" max="6" value="3"></div>
  <div><label class="l" for="size">Size, sq ft</label><input class="f" id="size" type="number" min="250" max="4000" step="10" value="900"></div>
  <div><label class="l" for="ask">Asking rent today, RM/month</label><input class="f" id="ask" type="number" min="300" step="50" value="1500"></div>
  <div class="w2"><span class="l">How we run it</span><div class="seg" id="skill" role="group" aria-label="Host skill"><button type="button" data-v="avg" class="on">Average host (base)</button><button type="button" data-v="top">Top-quarter host</button></div></div>
  <div><label class="l" for="disc">Lease discount we get: <b id="discv">0%</b></label><input class="f" id="disc" type="range" min="0" max="20" step="1" value="0" style="padding:0"></div>
  <div><label class="l" for="furn">Furnishing quote, RM</label><input class="f" id="furn" type="number" min="3000" max="60000" step="500" value="15000"></div>
  <div><label class="l" for="term">Lease term, months</label><input class="f" id="term" type="number" min="6" max="60" step="6" value="24"></div>
 </div>
 <p class="basis" id="basis"></p>

 <section class="blk"><div class="no">1</div><div>
  <h2 id="h1"></h2><p class="sub" id="s1"></p>
  <div class="pbar" id="pbar"></div>
  <div id="badges"></div>
 </div></section>
 <section class="blk"><div class="no">2</div><div>
  <h2 id="h2"></h2><p class="sub" id="s2"></p>
  <div class="kp" id="kp2"></div>
  <table class="wf" id="wf"></table>
  <div id="w2"></div>
 </div></section>
 <section class="blk"><div class="no">3</div><div>
  <h2 id="h3"></h2><p class="sub" id="s3"></p>
 </div></section>
 <section class="blk"><div class="no">4</div><div>
  <h2 id="h4"></h2><p class="sub" id="s4"></p>
 </div></section>
 <section class="blk"><div class="no">5</div><div>
  <h2>Risks, and what we do if it goes wrong</h2>
  <ul class="r" id="risks"></ul>
 </div></section>
 <section class="blk"><div class="no">6</div><div>
  <h2>Why trust it, and what is not tested yet</h2>
  <div class="kp" id="trust"></div>
  <p class="sub" id="untested"></p>
 </div></section>
 <p><button class="pbtn" type="button" onclick="window.print()">Print this check</button></p>
</div>

<div class="pane" id="p-deals">
 <p class="sub" id="dealhead"></p>
 <div class="counts" id="counts"></div>
 <div class="grid">
  <div class="w2"><label class="l" for="dv">Show</label><select class="f" id="dv"><option value="YES">Buildings with a YES</option><option value="CLOSE CALL" selected>YES or close call</option><option value="ALL">All buildings</option></select></div>
  <div class="w2"><label class="l" for="dq">Building or area contains</label><input class="f" id="dq" autocomplete="off"></div>
 </div>
 <div class="tscroll"><table id="dt"></table></div>
 <p class="sub" id="dnote"></p>
</div>

<div class="pane" id="p-ceil">
 <p class="sub">The most rent we could pay and still break even (base costs), by market and bedrooms. A ceiling below zero means: do not lease at any price.
 "Top-quarter host" is shown for comparison only: we use it only once a pilot proves we earn like one.</p>
 <div class="tscroll"><table id="ct"></table></div>
</div>
<div class="foot" id="foot"></div>
</div>
<script>{
const A=__ARB__,R=__RENT__;
{const root=document.documentElement,btn=document.getElementById("theme");
 const SUN='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
 const MOON='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>';
 const set=t=>{root.dataset.theme=t;btn.innerHTML=t==="dark"?SUN:MOON;btn.setAttribute("aria-label",t==="dark"?"Switch to light mode":"Switch to dark mode");try{localStorage.setItem("arb-theme",t)}catch(e){}};
 let t0=null;try{t0=localStorage.getItem("arb-theme")}catch(e){}
 set(t0||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"));btn.onclick=()=>set(root.dataset.theme==="dark"?"light":"dark")}
const $=id=>document.getElementById(id),rm=x=>(x<0?"−":"")+"RM "+Math.abs(Math.round(x)).toLocaleString("en-MY"),pct=x=>Math.round(x*100)+"%";
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const LABEL={"YES":"YES","CLOSE CALL":"CLOSE CALL","NO":"NO"},VC=v=>v==="YES"?"v-YES":v==="NO"?"v-NO":"v-CLOSE";

// ---------------- shared draws (same numbers as notebooks/14_arbitrage_screen.py)
const N=A.n_draws,raw=atob(A.draws_b64),u8=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)u8[i]=raw.charCodeAt(i);
const F=new Float32Array(u8.buffer),Z=new Float64Array(N),CL=new Float64Array(N),UT=new Float64Array(N),NT=new Float64Array(N),FU=new Float64Array(N),NG=new Float64Array(N);
for(let i=0;i<N;i++){Z[i]=F[i*6];CL[i]=F[i*6+1];UT[i]=F[i*6+2];NT[i]=F[i*6+3];FU[i]=F[i*6+4];NG[i]=F[i*6+5]}
const K=(1-A.fee)-A.maint,BASE={clean:A.cost.cleaning[1],util:A.cost.utilities[1],net:A.cost.internet[1]};
const monthProfit=(g,lease,adr,c,furn)=>g*K-c.clean*g/adr/A.stay-c.util-c.net-furn/36-lease;
// u: {a: area row, rooms, lease, skill, disc, furn}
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

// ---------------- fair rent (LightGBM tree walk, notebooks/09)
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

// ---------------- inputs
const AREAS=A.areas.map((a,i)=>({...a,i,key:a.area+" ("+a.region+")"}));
$("area").innerHTML=AREAS.slice().sort((x,y)=>y.n-x.n).map(a=>`<option value="${a.i}">${esc(a.key)} · ${a.n} listings</option>`).join("");
const findArea=(area,region)=>AREAS.find(a=>a.area===area&&a.region===region)||AREAS.find(a=>a.area===area);
$("blist").innerHTML=R.buildings.filter(r=>r[3]>=2).map(r=>`<option value="${esc(r[0])}">`).join("");
const start=findArea("Cheras","Kuala Lumpur");$("area").value=start.i;
let skill="avg";
$("skill").onclick=e=>{const b=e.target.closest("button");if(!b)return;skill=b.dataset.v;[...$("skill").children].forEach(x=>x.classList.toggle("on",x===b));draw()};
document.querySelector(".tabs").onclick=e=>{const b=e.target.closest("button");if(!b)return;[...b.parentNode.children].forEach(x=>x.classList.toggle("on",x===b));
 document.querySelectorAll(".pane").forEach(p=>p.classList.toggle("on",p.id==="p-"+b.dataset.p))};
// paste parser: picks out rent, size, bedrooms, building and area; every field stays editable
const PLACE=new Set(["kuala lumpur","selangor","kl",...A.areas.map(a=>a.area.toLowerCase())].filter(n=>!["i-city","solaris dutamas"].includes(n)));  // same exceptions as clean.PLACE_NOT  // a building named only after a place is not a building match
const BNAMES=R.buildings.map(r=>r[0]).filter(n=>n.length>=5&&!PLACE.has(n.toLowerCase())).sort((x,y)=>y.length-x.length);
function parse(t){const T=t.replace(/ /g," "),lo=T.toLowerCase();let m;
 if(m=T.match(/RM\s*([\d][\d,\s]{2,7})/i)){const v=+m[1].replace(/[,\s]/g,"");if(v>=300&&v<=30000)$("ask").value=v}
 if(m=T.match(/([\d][\d,]{2,5})\s*(sq\.?\s*ft|sqft|square\s*feet|sf\b)/i)){const v=+m[1].replace(/,/g,"");if(v>=200&&v<=6000)$("size").value=v}
 if(/studio/i.test(T))$("rooms").value=1;else if(m=T.match(/(\d)\s*(-|\s)?\s*(bed(room)?s?|br\b|rooms?)/i))$("rooms").value=m[1];
 const b=BNAMES.find(n=>lo.includes(n.toLowerCase()));
 if(b){$("bld").value=b;const bb=B.get(b),a=findArea(bb.area,A.bregion[b]);if(a)$("area").value=a.i}
 else{const hits=AREAS.filter(a=>lo.includes(a.area.toLowerCase())),named=hits.filter(a=>!/^(kuala lumpur|selangor)$/i.test(a.area));
  const a=(named.length?named:hits).sort((x,y)=>y.area.length-x.area.length||y.n-x.n)[0];if(a){$("bld").value="";$("area").value=(/selangor/i.test(T)?findArea(a.area,"Selangor"):/kuala lumpur|\bkl\b/i.test(T)?findArea(a.area,"Kuala Lumpur"):null||a).i}}
 draw()}
$("paste").addEventListener("input",e=>parse(e.target.value));
$("bld").addEventListener("change",()=>{const b=B.get($("bld").value.trim());if(b){const a=findArea(b.area,A.bregion[b.prop_name]);if(a)$("area").value=a.i}draw()});
function unit(){return{a:AREAS[+$("area").value],rooms:Math.max(1,Math.min(6,+$("rooms").value||3)),size:Math.max(250,Math.min(4000,+$("size").value||900)),
 lease:Math.max(0,+$("ask").value||0),skill,disc:(+$("disc").value||0)/100,furn:Math.max(1000,+$("furn").value||15000),term:Math.max(1,+$("term").value||24),bname:$("bld").value.trim()}}

const RULE={"1 exact name":["Own market data","", "Airbnb figures for this exact area"],
 "1b same city council (hand-checked)":["Same-council match","amber","Figures borrowed from the city council's market (mostly PJ). 15 in 100 of these listings pass vs 2 in 100 elsewhere: check the building's own Airbnb listings before signing"],
 "2 nearest town <= 8 km":["Nearest-town match","","Figures from the nearest market within 8 km"],
 "4 estimated (Stage C)":["Estimated area","amber","No market page nearby: average of other markets. Verdict capped at CLOSE CALL"],
 "KL city average":["KL city average","amber","KL areas without their own page use the average of other markets (KL city median as a ceiling). Verdict capped at CLOSE CALL"]};

function draw(){
 const u=unit(),a=u.a,D=decide(u);$("discv").textContent=Math.round(u.disc*100)+"%";
 const b=B.get(u.bname),furn=u.furn;
 $("basis").textContent=`${a.key}: Airbnb market "${a.market}" · ${a.n} listings of ours in this area`+(b?` · ${b.n} in this building`:"")+` · lease ${rm(D.lease)} a month${u.disc>0?` after a ${pct(u.disc)} discount`:""}.`;
 // 1. verdict + offer-up-to
 const my=maxYesLease(u),be=beLease(D.gm,a.adr,furn);
 let offer;
 if(my===null)offer=be>0?`no YES possible here (area data too thin); breaks even at ${rm(be)}`:"do not lease at any price";
 else if(my<0)offer="do not lease at any price";else offer=`offer up to ${rm(my)}`;
 $("h1").innerHTML=`<span class="${VC(D.v)}">${LABEL[D.v]}</span>: ${offer} <span style="color:var(--ink2);font-weight:600">· asking ${rm(u.lease)}</span>`;
 const gap=my!==null&&my>=0?u.lease-my:null;
 $("s1").textContent=`In ${Math.round(D.p*100)} of 100 simulated years the unit repays its furnishing within 12 months. It needs more than ${Math.round(D.cut*100)} in 100 to be worth the risk `
  +`(loss if wrong about ${rm(D.loss)}: 70% of the furniture plus 2 months' lease to exit; gain if right about ${rm(D.gain)}).`+(gap!==null&&gap>0?` The asking rent is ${rm(gap)} above what we would pay.`:"");
 const X=x=>(Math.max(0,Math.min(1,x))*100).toFixed(2)+"%",lo=Math.max(0,D.cut-A.close_band);
 $("pbar").innerHTML=`<div class="axis"></div><div class="band" style="left:${X(lo)};width:calc(${X(D.cut)} - ${X(lo)})"></div><div class="cut" style="left:${X(D.cut)}"></div><div class="pm" style="left:${X(D.p)}"></div>
  <div class="lab t" style="left:${X(D.p)}">Chance it pays: ${pct(D.p)}</div><div class="lab b" style="left:${X(D.cut)}">Needed: ${pct(D.cut)}</div>`;
 const rl=RULE[a.rule]||[a.rule,"",""];
 let bd=`<span class="badge ${rl[1]}" title="${esc(rl[2])}">${esc(rl[0])}</span>`;
 if(Math.abs(D.p-D.cut)<A.flip_band)bd+=`<span class="badge amber">Verdict could flip: chance within 2 points of the cutoff</span>`;
 if(u.skill==="top")bd+=`<span class="badge amber">Assumes top-quarter host: only once a pilot proves it</span>`;
 bd+=`<p class="sub">${esc(rl[2])}.</p>`;$("badges").innerHTML=bd;
 // 2. money
 const bf=D.bf,med=u.skill==="top"?a.p75:a.p50,ratio=med/a.p50,HI={clean:A.cost.cleaning[2],util:A.cost.utilities[2],net:A.cost.internet[2]},LO={clean:A.cost.cleaning[0],util:A.cost.utilities[0],net:A.cost.internet[0]};
 const low=monthProfit(a.p25*ratio*bf,D.lease,a.adr,HI,furn*A.cost.furnishing[2]/15000),base=D.bp,high=monthProfit(a.p75*ratio*bf,D.lease,a.adr,LO,furn*A.cost.furnishing[0]/15000);
 $("h2").innerHTML=`Monthly profit at the base case: <span class="${base>=0?"v-YES":"v-NO"}">${rm(base)}</span>`;
 $("s2").textContent=`Gross ${rm(D.gm)} a month: the ${u.skill==="top"?"top-quarter (75th percentile)":"median"} Airbnb in "${a.market}", adjusted for ${Math.min(u.rooms,4)}${u.rooms>=4?"+":""} bedrooms (×${bf.toFixed(2)}). Source: AirROI, 12 months to Oct 2026; estimate.`;
 $("kp2").innerHTML=`<div class="k"><div class="t">Low case</div><div class="n">${rm(low)}</div><div class="s">25th-percentile demand, high costs</div></div>
  <div class="k win"><div class="t">Base case</div><div class="n">${rm(base)}</div><div class="s">${u.skill==="top"?"top-quarter":"median"} demand, base costs</div></div>
  <div class="k"><div class="t">High case</div><div class="n">${rm(high)}</div><div class="s">75th-percentile demand, low costs</div></div>`;
 const g=D.gm,stays=g/a.adr/A.stay;
 const rows=[["Gross Airbnb income",g],["Airbnb host fee (15.5%)",-g*A.fee],["Maintenance (3%)",-g*A.maint],[`Cleaning (${stays.toFixed(1)} stays × RM ${BASE.clean})`,-BASE.clean*stays],
  ["Utilities and internet",-(BASE.util+BASE.net)],[`Furniture used up (${rm(furn)} over 36 months)`,-furn/36],["Lease to the owner",-D.lease]];
 $("wf").innerHTML=rows.map(r=>`<tr><td>${r[0]}</td><td>${rm(r[1])}</td></tr>`).join("")+`<tr class="tot"><td>Profit a month</td><td>${rm(base)}</td></tr>`;
 const cashm=base+furn/36,pay=cashm>0?furn/cashm:Infinity;
 $("w2").innerHTML=`<p class="sub">Months to repay the furnishing at the base case: <b>${isFinite(pay)?Math.round(pay):"never"}</b>. The deposit (3.5 months' rent, about ${rm(3.5*D.lease)}) is cash tied up, returned at the end.</p>`
  +(isFinite(pay)&&pay>u.term?`<p class="warn">Payback (${Math.round(pay)} months) is longer than the ${u.term}-month lease: we would need a renewal to get our money back.</p>`:"");
 // 3. break-even
 const beg=(D.lease+BASE.util+BASE.net+furn/36)/(K-BASE.clean/a.adr/A.stay),bp=Phi((Math.log(beg/bf)-Math.log(a.p50))/a.sigma);
 $("h3").textContent=`To break even it must earn more than ${pct(bp)} of local Airbnbs`;
 $("s3").textContent=`Break-even gross ${rm(beg)} a month against a median of ${rm(a.p50*bf)} for a unit this size in "${a.market}". The break-even lease at median demand is ${rm(be)}.`;
 // 4. lease check
 const FR=fair(b,b?b.area:a.area,u.size,u.rooms),fl=FR.e*Math.exp(FR.q[0]),fh=FR.e*Math.exp(FR.q[1]),edge=FR.e-u.lease;
 $("h4").textContent=Math.abs(edge)<100?"Asking rent is in line with similar empty units":edge>0?`Asking is ${rm(edge)} below similar empty units`:`Asking is ${rm(-edge)} above similar empty units`;
 $("s4").textContent=`Long-term rent estimate for an empty unit like this: ${rm(FR.e)} (8 in 10 fall between ${rm(fl)} and ${rm(fh)}). `+(b&&b.n>=R.min_n?`Uses this building's own ${b.n} listings and the model.`:`Model estimate from the area, size and rooms.`)+` A below-market lease is an edge; it does not change the Airbnb income.`;
 // 5. risks
 const fb=FR.e*(1+R.premium_ck[0]);
 $("risks").innerHTML=[`<b>Building rules.</b> Management can ban short-term stays (Federal Court, Innab Salil v Verve Suites, 2020). Check the house rules before signing.`,
  `<b>Regulation.</b> National short-term rental guidelines are not in force yet (Oct 2026); Selangor is studying a 180-night cap.`,
  `<b>Slow start.</b> At 60% of income in the first 3 months, the chance it pays barely moves on average (YES 2.0 vs 2.1 per 100), but early cash is lower.`,
  `<b>Fallback if Airbnb fails.</b> Let it long-term as a furnished unit: about ${rm(fb)} a month against the ${rm(D.lease)} lease (${fb>=D.lease?"covers":"does not cover"} the lease${fb>=D.lease?"":`, short by ${rm(D.lease-fb)}`}).`,
  `<b>Loss if wrong:</b> about ${rm(D.loss)} (70% of the furniture lost on resale, plus 2 months' lease to exit).`].map(x=>`<li>${x}</li>`).join("");
 // 6. trust
 const tn=R.test["New building (sealed 20% of buildings)"],T=A.trust;
 $("trust").innerHTML=`<div class="k"><div class="t">Lease estimate error, Cheras + Kajang</div><div class="n">${rm(tn.err_ck)}</div><div class="s">a month, buildings it never saw; the same-building rule: ${rm(tn.rule_ck)}</div></div>
  <div class="k"><div class="t">Rule of thumb "Airbnb gross ≥ 1.5 × lease"</div><div class="n">${A.rule_of_thumb.take_but_tool_no.toLocaleString()}</div><div class="s">listings the rule would take that fail here: the rule ignores the 15.5% fee and cleaning</div></div>
  <div class="k"><div class="t">Where-to-hunt rank (price edge)</div><div class="n">AUC ${T.stage_b_auc}</div><div class="s">vs ${T.stage_b_rule_auc} for the area rule; used to rank buildings, not as a probability</div></div>`;
 $("untested").textContent=`Not tested yet: no Airbnb results exist for our own units, so the verdict itself cannot be checked on held-out data; only its parts were tested. Airbnb income by area: distance from KLCC did not predict it (model RM ${T.stage_c_model} vs ${T.stage_c_rule} a month error for the all-market average), so the average is used. The pilot measures the rest.`;
 $("foot").textContent=`Asking rents (mudah.my, Mar 2023, raised ${pct(A.cpi_uplift-1)} by the DOSM rent index) and Airbnb market figures (AirROI, accessed Dec 2026). The same ${N.toLocaleString()} simulated years (seed ${A.seed}) as the deal screen. Costs: Airbnb Help Centre fee; cleaning, furnishing and utilities from cited quotes or labelled assumptions.`;
}
["bld","area","rooms","size","ask","disc","furn","term"].forEach(id=>$(id).addEventListener("input",draw));

// ---------------- deal list and lease ceilings (precomputed by notebook 14; building summaries only)
const DC=A.deal_cols,DL=A.deals.map(r=>Object.fromEntries(DC.map((c,i)=>[c,r[i]])));
const cnt=A.counts;
$("dealhead").textContent=`Every 2023 listing run through the same screen (rents raised to 2026). ${cnt["All listings"].YES} YES in ${A.yes_units.buildings} buildings out of ${cnt["All listings"].n.toLocaleString()} listings: our edge is the units we refuse. Sorted by the lease discount needed to break even.`;
$("counts").innerHTML=Object.entries(cnt).map(([k,c])=>`<div class="k"><div class="t">${esc(k)} · ${c.n.toLocaleString()} listings</div><div class="n" style="font-size:22px"><span class="v-YES">${c.YES}</span> / <span class="v-CLOSE">${c["CLOSE CALL"]}</span> / <span class="v-NO">${c.NO}</span></div><div class="s">YES / close call / NO</div></div>`).join("");
function drawDeals(){const f=$("dv").value,q=$("dq").value.trim().toLowerCase();
 let r=DL.filter(d=>f==="ALL"||(f==="YES"?d.yes>0:d.yes+d.close>0)).filter(d=>!q||(d.prop_name+" "+d.area).toLowerCase().includes(q));
 r.sort((x,y)=>(x.disc??9)-(y.disc??9));const shown=r.slice(0,200);
 $("dt").innerHTML=`<tr><th>Building</th><th class="lft">Area</th><th>Listings</th><th>YES</th><th>Close</th><th>Median asking lease</th><th>Break-even lease</th><th>Discount needed</th><th>Base profit</th><th class="lft">Data match</th></tr>`+
  shown.map(d=>`<tr><td>${esc(d.prop_name)}</td><td class="lft">${esc(d.area)}</td><td>${d.n}</td><td class="v-YES">${d.yes||""}</td><td class="v-CLOSE">${d.close||""}</td><td>${rm(d.lease)}</td>
   <td>${d.max_lease>0?rm(d.max_lease):"none"}</td><td>${d.disc==null?"any price fails":d.disc<=0?"none":pct(d.disc)}</td><td class="${d.profit>=0?"v-YES":"v-NO"}">${rm(d.profit)}</td><td class="lft">${esc((RULE[d.rule]||[d.rule])[0])}</td></tr>`).join("");
 $("dnote").textContent=`${r.length.toLocaleString()} buildings match; ${shown.length} shown. Medians over the building's listings.`}
$("dv").onchange=drawDeals;$("dq").oninput=drawDeals;drawDeals();
const MC=A.max_lease_cols,ML=A.max_lease.map(r=>Object.fromEntries(MC.map((c,i)=>[c,r[i]])));
$("ct").innerHTML=`<tr><th>Market</th><th class="lft">Bedrooms</th><th>Listings</th><th>Median asking lease</th><th>Most we pay: average host</th><th>Top-quarter host (if proven)</th></tr>`+
 ML.map(m=>`<tr><td>${esc(m.mkey)}</td><td class="lft">${m.beds}</td><td>${m.n}</td><td>${rm(m.lease)}</td><td class="${m.p50>=m.lease?"v-YES":"v-NO"}">${m.p50>0?rm(m.p50):"do not lease"}</td><td>${m.p75>0?rm(m.p75):"do not lease"}</td></tr>`).join("");

window.__arb={decide,maxYesLease,areas:AREAS,findArea,n:N,F};
draw();
}</script></body></html>"""

out = HTML.replace("__ARB__", json.dumps(A, separators=(",", ":"))).replace("__RENT__", json.dumps(R, separators=(",", ":")))
(ROOT / "tool" / "arbitrage.html").write_text(out)
print(f"Wrote tool/arbitrage.html ({len(out) / 1e3:,.0f} KB)")
