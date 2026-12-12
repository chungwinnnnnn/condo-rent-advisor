"""Build tool/arbitrage.html: the in-house deal screen. One self-contained page; everything but the map's street tiles works offline.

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
Light mode only (10 Dec). Location map under the inputs: OpenStreetMap rail lines, stations and district outlines
(data/external/osm, ODbL; districts: geoBoundaries) drawn as SVG in the page (works offline), over Esri light-grey street tiles for roads and buildings (online only; no key, allowed from a local file, mistakes log #17); YES buildings placed from
data/external/yes_building_coords.csv (Nominatim), other buildings at their area centre (tool/area_coords.csv).
Run from repo root after notebooks 09 and 14:  python tool/build_arbitrage.py
"""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
A = json.loads((ROOT / "tool" / "arbitrage_params.json").read_text())
S = json.loads((ROOT / "tool" / "sewatepat_params.json").read_text())
R = {k: S[k] for k in ["features", "cats", "trees", "w_building", "min_n", "q_known", "q_new", "premium_ck", "cpi_uplift",
                       "buildings", "building_cols", "test"]}

# ---------------- map layer: OpenStreetMap rail lines and stations (data/external/osm, ODbL), area centres, YES buildings
import csv, math, re
LAT0, LON0 = 3.10, 101.65
KX, KY = 111.32 * math.cos(math.radians(LAT0)), 110.57
xy = lambda lat, lon: [round((lon - LON0) * KX, 3), round(-(lat - LAT0) * KY, 3)]
OSM = ROOT / "data" / "external" / "osm"
LINES = {"9": ("MRT Kajang", "#008000"), "12": ("MRT Putrajaya", "#e2b600"), "KJ": ("LRT Kelana Jaya", "#e0115f"),
         "AG": ("LRT Ampang", "#fe8e10"), "SP": ("LRT Sri Petaling", "#721422"), "11": ("LRT Shah Alam", "#5fb4e8"),
         "MR": ("KL Monorail", "#7dba00"), "6": ("KLIA Ekspres", "#800080"), "7": ("KLIA Transit", "#139593"),
         "2": ("KTM Port Klang", "#d52b1e"), "1": ("KTM Seremban", "#1f4fd6")}
ORDER = list(LINES)  # urban lines first, so a shared KTM/ETS track takes the commuter line
def simplify(pts, tol=0.03):  # drop points closer than 30 m to the last kept one
    out = [pts[0]]
    for q in pts[1:-1]:
        if math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) >= tol: out.append(q)
    return out + [pts[-1]] if len(pts) > 1 else out
def build_map():
    rel = [e for e in json.loads((OSM / "rel.json").read_text())["elements"] if e["type"] == "relation"]
    ways = {w["id"]: w for w in json.loads((OSM / "ways.json").read_text())["elements"]}
    way_line, node_lines = {}, {}
    for ref in ORDER:
        for r in rel:
            if r["tags"].get("ref") != ref: continue
            for m in r["members"]:
                if m["type"] == "way": way_line.setdefault(m["ref"], ref)
                elif m["role"].startswith("stop"): node_lines.setdefault(m["ref"], set()).add(ref)
    lines = {}
    for wid, ref in way_line.items():
        if wid in ways: lines.setdefault(ref, []).append(simplify([xy(g["lat"], g["lon"]) for g in ways[wid]["geometry"]]))
    stops = [s for s in json.loads((OSM / "stops.json").read_text())["elements"] if s["id"] in node_lines and s.get("tags", {}).get("name")]
    st = []  # one dot per station: same name within 400 m
    for s in stops:
        p = xy(s["lat"], s["lon"]); nm = re.sub(r"\s*\((Monorail|LRT|MRT|KTM)\)", "", s["tags"]["name"]).strip()
        hit = next((x for x in st if x["n"] == nm and math.hypot(x["p"][0] - p[0], x["p"][1] - p[1]) < 0.4), None)
        if hit: hit["l"] = sorted(set(hit["l"]) | node_lines[s["id"]], key=ORDER.index)
        else: st.append({"n": nm, "p": p, "l": sorted(node_lines[s["id"]], key=ORDER.index)})
    gj = json.loads((ROOT / "tool" / "districts_klang_valley.geojson").read_text())
    dist = []
    for f in gj["features"]:
        g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys: dist.append(simplify([xy(c[1], c[0]) for c in poly[0]], 0.15))
    areas = {f'{r["area"]}|{r["region"]}': xy(float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(ROOT / "tool" / "area_coords.csv"))}
    yes = {r["prop_name"]: {"p": xy(float(r["lat"]), float(r["lon"])), "exact": r["source"] != "area centre", "a": r["area"]}
           for r in csv.DictReader(open(OSM.parent / "yes_building_coords.csv"))}
    return {"lat0": LAT0, "lon0": LON0, "kx": KX, "ky": KY, "names": {k: v[0] for k, v in LINES.items()}, "cols": {k: v[1] for k, v in LINES.items()},
            "lines": lines, "st": st, "dist": dist, "areas": areas, "yes": yes}
MAP = build_map()

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ZZKS Deal Desk · lease screen</title>
<style>
/* VOICE  internal operator dashboard: inputs on the left, the answer on the right, detail on request
   COLOUR neutral greys; status only in colour: green = YES, amber = close call / caution, red = NO; indigo = focus */
:root{color-scheme:light;
--bg:#f6f7f9;--panel:#ffffff;--ink:#0f1115;--ink2:#646b76;
--ink3:#9aa1ab;--line:#e7e9ee;--soft:#f2f4f7;
--acc:#4f5bd5;--green:#0f8a4f;--red:#d1352b;--amber:#b07400}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased;font-feature-settings:"tnum" 1}
/* app bar */
.bar{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:20px;height:56px;padding:0 24px;background:color-mix(in srgb,var(--panel) 88%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.zlogo{height:22px;width:auto;display:block}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:15px;letter-spacing:-.01em;white-space:nowrap}
.tag{font:600 11px system-ui;color:var(--ink2);border:1px solid var(--line);border-radius:999px;padding:1px 8px}
.tabs{display:flex;gap:2px;background:var(--soft);border-radius:8px;padding:3px}
.tabs button{border:0;background:none;color:var(--ink2);font:600 13px system-ui,sans-serif;padding:5px 12px;border-radius:6px;cursor:pointer}
.tabs button.on{background:var(--panel);color:var(--ink);box-shadow:0 1px 2px rgba(0,0,0,.08)}
.stamp{margin-left:auto;font-size:12px;color:var(--ink3);white-space:nowrap}
@media(max-width:720px){.stamp{display:none}}
.wrap{max-width:1180px;margin:0 auto;padding:24px}
.wrap:has(#p-deals.on){max-width:1560px}
.pane{display:none}.pane.on{display:block}
/* screen a unit: inputs | answer */
.grid{display:grid;grid-template-columns:340px minmax(0,1fr);gap:20px;align-items:start}
@media(max-width:860px){.grid{grid-template-columns:1fr}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px}
.side{padding:18px}
.h{font:600 11px system-ui;letter-spacing:.06em;text-transform:uppercase;color:var(--ink3);margin:0 0 12px}
.in{display:grid;gap:12px}
label.l,span.l{display:block;font-size:12px;font-weight:500;color:var(--ink2);margin-bottom:5px}
.f{width:100%;height:36px;border:1px solid var(--line);border-radius:8px;padding:0 10px;font:500 14px system-ui,sans-serif;background:var(--panel);color:var(--ink);transition:border-color .15s}
.f:hover{border-color:var(--ink3)}
input[type=range].f{height:20px;border:0;padding:0;accent-color:var(--acc)}
.seg{display:flex;background:var(--soft);border-radius:8px;padding:3px;height:36px}
.seg button{flex:1;border:0;background:none;color:var(--ink2);font:600 12px system-ui,sans-serif;border-radius:6px;cursor:pointer;white-space:nowrap}
.seg button.on{background:var(--panel);color:var(--ink);box-shadow:0 1px 2px rgba(0,0,0,.08)}
.f:focus-visible,.seg button:focus-visible,.tabs button:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.match{font-size:12px;color:var(--ink2);margin:10px 0 0;min-height:18px}
.sec{border-top:1px solid var(--line);margin-top:14px;padding-top:12px}
.sh{margin:0 0 8px;font-size:12px;font-weight:600;color:var(--ink2)}
.adv{display:grid;gap:12px;margin-top:12px}
.scope{font-size:12px;color:var(--ink3);margin:14px 0 0}
/* location map (OpenStreetMap data, drawn in the page) */
.map{position:relative;margin-top:14px;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#f3f1ec}
.map svg{display:block;width:100%;height:250px;cursor:grab;touch-action:none}
.map svg:active{cursor:grabbing}
.map .zm{position:absolute;right:8px;top:8px;display:grid;gap:4px}
.map .zm button{width:26px;height:26px;border:1px solid var(--line);border-radius:6px;background:#fff;color:var(--ink2);font:600 14px system-ui;cursor:pointer;padding:0;box-shadow:0 1px 2px rgba(0,0,0,.06)}
.map .zm button:hover{color:var(--ink)}
.map .att{position:absolute;left:0;bottom:0;font-size:10px;color:var(--ink2);background:rgba(255,255,255,.8);padding:1px 6px;border-top-right-radius:6px}
.map .att a{color:inherit}
.map .scl{position:absolute;right:8px;bottom:6px;font-size:10px;color:var(--ink2);text-align:right}
.map .scl i{display:block;height:4px;border:1px solid var(--ink2);border-top:0;margin-bottom:1px}
.transit{font-size:12px;color:var(--ink2);margin:10px 0 0;display:grid;gap:6px}
.transit b{color:var(--ink);font-weight:600}
.chips{display:flex;flex-wrap:wrap;gap:5px}
.chip{display:inline-flex;align-items:center;gap:5px;font:600 11px system-ui;padding:2px 8px 2px 6px;border-radius:999px;background:var(--soft);color:var(--ink)}
.chip i{width:8px;height:8px;border-radius:50%;background:var(--c)}
.mlegend .stn::before{background:#fff;border:2px solid #7a808a;box-shadow:none;width:7px;height:7px}
.mlegend{margin-top:8px;display:flex;flex-wrap:wrap;gap:4px 12px;font-size:11px;color:var(--ink3)}
.mlegend span::before{content:"";display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;vertical-align:-1px;background:var(--c);border:2px solid #fff;box-shadow:0 0 0 1px var(--c)}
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
.det .sh{margin-bottom:10px}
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
#ukp{grid-template-columns:repeat(6,minmax(0,1fr));margin-bottom:16px}
#ukp .n{font-size:21px}
@media(max-width:900px){#ukp{grid-template-columns:1fr 1fr}}
#p-deals table{font-size:12px}#p-deals th{white-space:normal;vertical-align:bottom;font-size:10px}
#dt td.bn{min-width:190px}#dt td.rl{min-width:130px}
.sub{display:block;font-size:11px;color:var(--ink3);margin-top:1px}
.ck{font-size:11px;color:#a15c00;min-width:170px;max-width:220px;white-space:normal;text-align:left}
#dt tr.u{cursor:pointer}
.dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:currentColor;margin-right:8px;vertical-align:1px}
@media print{.tabs,.bar{display:none}.grid{grid-template-columns:1fr}.side{position:static}
 :root{--bg:#fff;--panel:#fff;--ink:#000;--ink2:#444;--soft:#eee;color-scheme:light}}
</style></head><body>
<header class="bar">
 <div class="brand"><img class="zlogo" src="__LOGO__" alt="ZZKS">Deal Desk <span class="tag">Internal</span></div>
 <nav class="tabs" role="tablist">
  <button type="button" class="on" data-p="check">Screen a unit</button>
  <button type="button" data-p="deals">Pipeline</button>
 </nav>
 <span class="stamp" id="stamp"></span>
</header>
<div class="wrap">
<div class="pane on" id="p-check"><div class="grid">
 <aside class="card side">
  <p class="h">Unit</p>
  <div class="in">
   <div><label class="l" for="where">Building or area</label><input class="f" id="where" list="wlist" autocomplete="off" placeholder="Building name or area"><datalist id="wlist"></datalist></div>
   <div><label class="l" for="rooms">Bedrooms</label><select class="f" id="rooms"><option value="1">1 / studio</option><option value="2">2</option><option value="3" selected>3</option><option value="4">4+</option></select></div>
   <div><label class="l" for="ask">Asking rent (RM / month)</label><input class="f" id="ask" type="number" min="300" step="50" value="1500" inputmode="numeric"><input class="f" id="askr" type="range" min="300" max="8000" step="50" value="1500" aria-label="Asking rent slider" style="margin-top:6px"></div>
  </div>
  <p class="match" id="match"></p>
  <div class="map" id="map"><svg id="msvg" role="img" aria-label="Map of the selected location with rail lines"></svg>
   <div class="zm"><button type="button" id="zin" aria-label="Zoom in">+</button><button type="button" id="zout" aria-label="Zoom out">−</button><button type="button" id="zre" aria-label="Recentre" style="font-size:12px">◎</button></div>
   <div class="scl" id="scl"></div>
   <div class="att">© Esri, HERE, Garmin · © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OSM</a></div></div>
  <div class="mlegend"><span style="--c:var(--acc)">This unit</span><span style="--c:var(--green)">YES building</span><span class="stn">Rail station</span></div>
  <div class="transit" id="transit"></div>
  <div class="sec" id="assume"><h3 class="sh">Assumptions</h3>
   <div class="adv">
    <div><span class="l">Operator level</span><div class="seg" id="skill" role="group" aria-label="Host skill"><button type="button" data-v="avg" class="on">Average</button><button type="button" data-v="top">Top quarter</button></div></div>
    <div><label class="l" for="disc">Extra lease discount (base case already pays 90% of asking) · <b id="discv">0%</b></label><input class="f" id="disc" type="range" min="0" max="20" step="1" value="0"></div>
    <div><label class="l" for="furn">Furnishing (RM)</label><input class="f" id="furn" type="number" min="3000" max="60000" step="500" value="15000"></div>
    <div><label class="l" for="size">Size (sq ft)</label><input class="f" id="size" type="number" min="250" max="4000" step="10" value="900"></div>
   </div>
  </div>
  <p class="scope">High-rise only (condo, apartment, serviced residence) in KL and Selangor. No landed houses.</p>
 </aside>
 <div class="main">
  <section class="card ans" aria-live="polite">
   <h2 id="h1"></h2>
   <p class="why" id="why"></p>
  </section>
  <div class="kp" id="kp"></div>
  <div class="card" id="flags"></div>
  <div class="card det" id="more"><h3 class="sh">Profit breakdown</h3>
   <table id="wf"></table>
   <p class="note" id="mnote"></p>
  </div>
 </div>
</div></div>

<div class="pane" id="p-deals">
 <div class="kp" id="ukp"></div>
 <div class="card">
  <div class="toolbar">
   <div><label class="l" for="dv">Status</label><select class="f" id="dv"><option value="YES" selected>YES units</option><option value="CLOSE CALL">YES and close-call units</option><option value="ALL">All buildings (summary)</option></select></div>
   <div><label class="l" for="dc">Costs</label><select class="f" id="dc"><option value="base" selected>Screen base case</option><option value="plan">Our plan: +5 points occupancy (untested)</option></select></div>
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
const A=__ARB__,R=__RENT__,MP=__MAP__,U=__UNITS__;
const $=id=>document.getElementById(id),rm=x=>(x<0?"−":"")+"RM "+Math.abs(Math.round(x)).toLocaleString("en-MY"),pct=x=>Math.round(x*100)+"%";
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const LABEL={"YES":"YES","CLOSE CALL":"Close call","NO":"NO"},VC=v=>v==="YES"?"v-YES":v==="NO"?"v-NO":"v-CLOSE";

// ---------------- shared draws (same numbers as notebooks/14_arbitrage_screen.py)
const N=A.n_draws,raw=atob(A.draws_b64),u8=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)u8[i]=raw.charCodeAt(i);
const F=new Float32Array(u8.buffer),Z=new Float64Array(N),CL=new Float64Array(N),UT=new Float64Array(N),NT=new Float64Array(N),FU=new Float64Array(N),NG=new Float64Array(N);
for(let i=0;i<N;i++){Z[i]=F[i*6];CL[i]=F[i*6+1];UT[i]=F[i*6+2];NT[i]=F[i*6+3];FU[i]=F[i*6+4];NG[i]=F[i*6+5]}
const K=(1-A.fee)-A.maint,BASE={clean:A.cost.cleaning[1],util:A.cost.utilities[1],net:A.cost.internet[1]},NEGM=(A.neg[0]+A.neg[1])/2,WEAR=1-A.resale;  // lease we pay = asking x NEGM; furniture used up net of resale
const monthProfit=(g,lease,adr,c,furn)=>g*K-c.clean*g/adr/A.stay-c.util-c.net-furn*WEAR/36-lease;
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
 const furn=u.furn||15000,bp=monthProfit(gm,lease*NEGM,a.adr,BASE,furn);
 let v=bp<0?"NO":p>cut?"YES":p>cut-A.close_band?"CLOSE CALL":"NO";  // checkpoint 4: a loss at the base case is always NO
 if(v==="YES"&&!a.own_page)v="CLOSE CALL";  // no market page of its own (mistakes log #35: this line sat inside the comment above)
 if(v==="YES"&&u.bname&&PLACE.has(u.bname.toLowerCase().trim()))v="CLOSE CALL";  // F3: a place name is not a building
 const bb=u.bname?B.get(u.bname):null;  // F8: far below the building's usual rent = probably a single room
 const rb=u.bname?A.room_b[u.bname]:null,rg=Math.min(Math.max(Math.round(u.rooms),1),4),mb=rb?rb[1][rg-1]:null;  // F8b: the building's own asking rents
 const room=!u.noroom&&(!!(bb&&bb.n>=R.min_n&&u.size&&u.lease<A.room_ratio*bb.psf*u.size*R.cpi_uplift)
  ||!!(rb&&((mb!=null&&u.lease<A.room_ratio_bed*mb)||u.lease<A.room_ratio_perbed*rb[0]*Math.max(u.rooms,1))));
 if(v==="YES"&&room)v="CLOSE CALL";
 const council=inPJ(a)&&u.btype?!TOK.has(u.btype):false;  // F7: known unit type the council will not license
 if(council)v="NO";else if(inPJ(a)&&!u.btype&&v==="YES")v="CLOSE CALL";  // PJ, type unknown: check before viewing
 return{p,cut,gain,loss,bp,v,gm,bf,lease:lease*NEGM,council,room}}
// the highest lease that still gives YES (verdict falls as the lease rises)
function maxYesLease(u){if(!u.a.own_page||(inPJ(u.a)&&!u.btype))return null;
 if(u.bname&&PLACE.has(u.bname.toLowerCase().trim()))return null;  // F3: no lease is ever YES for a place-name "building"; show break-even (review round 5)
 const t=x=>decide({...u,lease:x,disc:0,noroom:true}).v==="YES";  // F8 judges the asking rent, not our offer
 if(!t(0))return-1;let lo=0,hi=Math.max(20000,u.lease*3);for(let k=0;k<22;k++){const mid=(lo+hi)/2;t(mid)?lo=mid:hi=mid}return lo}
const beLease=(gm,adr,furn)=>gm*(K-BASE.clean/adr/A.stay)-BASE.util-BASE.net-furn*WEAR/36;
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
 +R.buildings.filter(r=>r[3]>=2&&A.bregion[r[0]]&&!PLACE.has(r[0].toLowerCase().trim())).map(r=>`<option value="${esc(r[0])}">`).join("");
// resolve the box: exact building name, else an area key, else an area name inside the text
// Review round 5: an exact area name wins over a building of the same name ("Puchong", "Taman Desa"); buildings the
// screen dropped (landed, townhouse: no region in A.bregion) are not offered.
// Review round 6 (B20): names match with spaces collapsed ("Zamrud  Residence" has two spaces in the data), and a building
// with listings in two regions opens the region that has its own Airbnb market page, as the screen's YES listing does.
const nrm=s=>String(s).toLowerCase().replace(/\s+/g," ").trim();
const BN=new Map();for(const n of B.keys())if(A.bregion[n]&&!BN.has(nrm(n)))BN.set(nrm(n),n);
function bWhere(n){const b=B.get(n);let a=findArea(b.area,A.bregion[n]);
 if(a&&!a.own_page){const alt=DL.filter(d=>d.prop_name===n).map(d=>findArea(d.area,d.region)).find(x=>x&&x.own_page&&x.area===a.area);if(alt)a=alt}
 return a?{a,b}:null}
function where(){const t=$("where").value.trim(),lo=nrm(t);
 if(!t)return null;
 const an=AREAS.filter(a=>a.area.toLowerCase()===lo).sort((x,y)=>y.n-x.n);if(an.length)return{a:an[0],b:null};
 if(B.has(t)&&A.bregion[t]){const r=bWhere(t);if(r)return r}
 const bi=BN.get(lo);if(bi){const r=bWhere(bi);if(r)return r}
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

// ---------------- location map: Esri light-grey street tiles (roads, buildings; need internet) under OpenStreetMap rail lines,
// stations and district outlines drawn as SVG (these work offline, so the map still reads without tiles)
const NS="http://www.w3.org/2000/svg",SVG=$("msvg"),MW=320,MH=250;let view={cx:0,cy:0,w:12},here=null;
const pth=pts=>"M"+pts.map(p=>p[0]+" "+p[1]).join("L");
SVG.innerHTML=`<g id="gd">${MP.dist.map(d=>`<path d="${pth(d)}Z"/>`).join("")}</g><g id="gtl"></g>`
 +`<g id="gl">${Object.entries(MP.lines).map(([k,ps])=>`<path data-l="${k}" d="${ps.map(pth).join("")}" stroke="${MP.cols[k]}"/>`).join("")}</g>`
 +`<g id="gr"></g><g id="gy"></g><g id="gs"></g><g id="gp"></g><g id="gt"></g>`;
const km=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const TILE="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/";
const t2lon=(x,n)=>x/n*360-180,t2lat=(y,n)=>Math.atan(Math.sinh(Math.PI*(1-2*y/n)))*180/Math.PI;
const toKm=(lat,lon)=>[(lon-MP.lon0)*MP.kx,(MP.lat0-lat)*MP.ky],TL=new Map();
function tiles(h){const px=(SVG.clientWidth||MW)/view.w*(window.devicePixelRatio||1);
 const z=Math.max(8,Math.min(16,Math.ceil(Math.log2(40020*px/256)))),n=2**z;
 const lonA=MP.lon0+(view.cx-view.w/2)/MP.kx,lonB=MP.lon0+(view.cx+view.w/2)/MP.kx,latA=MP.lat0-(view.cy-h/2)/MP.ky,latB=MP.lat0-(view.cy+h/2)/MP.ky;
 const lt=l=>(1-Math.asinh(Math.tan(l*Math.PI/180))/Math.PI)/2*n,x0=Math.floor((lonA+180)/360*n),x1=Math.floor((lonB+180)/360*n),y0=Math.floor(lt(latA)),y1=Math.floor(lt(latB));
 const need=new Set(),G=$("gtl");
 for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++){const k=z+"/"+y+"/"+x;need.add(k);if(TL.has(k))continue;
  const a=toKm(t2lat(y,n),t2lon(x,n)),b=toKm(t2lat(y+1,n),t2lon(x+1,n)),im=document.createElementNS(NS,"image");
  im.setAttribute("href",TILE+k);im.setAttribute("x",a[0]);im.setAttribute("y",a[1]);im.setAttribute("width",b[0]-a[0]+.002*view.w);im.setAttribute("height",b[1]-a[1]+.002*view.w);
  im.setAttribute("preserveAspectRatio","none");im.dataset.z=z;im.onerror=()=>im.remove();G.appendChild(im);TL.set(k,im)}
 // keep tiles of the old zoom underneath for a moment so the map does not flash while new ones load
 for(const[k,im]of TL)if(!need.has(k)){if(+im.dataset.z===z){im.remove();TL.delete(k)}else{G.prepend(im);TL.delete(k);setTimeout(()=>im.remove(),900)}}}
function paint(){const h=view.w*MH/MW,s=view.w/MW;SVG.setAttribute("viewBox",`${view.cx-view.w/2} ${view.cy-h/2} ${view.w} ${h}`);tiles(h);
 $("gd").setAttribute("style",`fill:#ebe8e1;stroke:#d6d1c6;stroke-width:${1.2*s}`);
 $("gl").setAttribute("style",`fill:none;stroke-width:${3.2*s};stroke-linecap:round;stroke-linejoin:round;opacity:.9`);
 const inV=p=>Math.abs(p[0]-view.cx)<view.w*.6&&Math.abs(p[1]-view.cy)<h*.6;
 $("gs").innerHTML=MP.st.filter(x=>inV(x.p)).map(x=>`<circle cx="${x.p[0]}" cy="${x.p[1]}" r="${(view.w<20?3.4:2.2)*s}" fill="#fff" stroke="${MP.cols[x.l[0]]}" stroke-width="${1.6*s}"><title>${esc(x.n)} · ${x.l.map(l=>MP.names[l]).join(", ")}</title></circle>`).join("");
 $("gy").innerHTML=Object.entries(MP.yes).filter(([,v])=>inV(v.p)).map(([n,v])=>`<circle cx="${v.p[0]}" cy="${v.p[1]}" r="${4*s}" fill="var(--green)" stroke="#fff" stroke-width="${1.5*s}" opacity="${v.exact?1:.55}"><title>YES: ${esc(n)}${v.exact?"":" (area centre)"}</title></circle>`).join("");
 if(here){$("gr").innerHTML=[1,3].map(r=>`<circle cx="${here.p[0]}" cy="${here.p[1]}" r="${r}" fill="none" stroke="var(--acc)" stroke-width="${1*s}" stroke-dasharray="${4*s} ${3*s}" opacity=".55"/>`).join("")
   +`<text x="${here.p[0]+1+2*s}" y="${here.p[1]-2*s}" font-size="${10*s}" fill="var(--acc)" opacity=".8">1 km</text><text x="${here.p[0]+3+2*s}" y="${here.p[1]-2*s}" font-size="${10*s}" fill="var(--acc)" opacity=".8">3 km</text>`;
  $("gp").innerHTML=`<circle cx="${here.p[0]}" cy="${here.p[1]}" r="${11*s}" fill="var(--acc)" opacity=".18"/><circle cx="${here.p[0]}" cy="${here.p[1]}" r="${5.5*s}" fill="var(--acc)" stroke="#fff" stroke-width="${2*s}"/>`}
 else{$("gr").innerHTML=$("gp").innerHTML=""}
 // station names: nearest to the centre first, skipping any that would overlap a name already placed
 const placed=[],lab=[];if(view.w<=16)MP.st.filter(x=>inV(x.p)).map(x=>({...x,d:km(x.p,[view.cx,view.cy])})).sort((a,b)=>a.d-b.d).forEach(x=>{
  const bx=[x.p[0]+5*s,x.p[1]-6*s,x.n.length*5.4*s,11*s];
  if(placed.some(q=>bx[0]<q[0]+q[2]&&q[0]<bx[0]+bx[2]&&bx[1]<q[1]+q[3]&&q[1]<bx[1]+bx[3]))return;placed.push(bx);
  lab.push(`<text x="${bx[0]}" y="${x.p[1]+3.5*s}" font-size="${9.5*s}" fill="#4a4f57" stroke="#f3f1ec" stroke-width="${2.5*s}" paint-order="stroke" style="font-weight:500">${esc(x.n)}</text>`)});
 $("gt").innerHTML=lab.join("");
 const bar=[0.1,0.2,0.5,1,2,5,10].find(b=>b/view.w*MW>=40)||10;$("scl").innerHTML=`<i style="width:${(bar/view.w*MW).toFixed(0)}px"></i>${bar<1?bar*1000+" m":bar+" km"}`}
const zoom=f=>{view.w=Math.min(80,Math.max(0.6,view.w*f));paint()};
$("zin").onclick=()=>zoom(1/1.6);$("zout").onclick=()=>zoom(1.6);$("zre").onclick=()=>{if(here){view={cx:here.p[0],cy:here.p[1],w:8};paint()}};
SVG.addEventListener("wheel",e=>{e.preventDefault();zoom(e.deltaY>0?1.25:0.8)},{passive:false});
{let d=null;SVG.addEventListener("pointerdown",e=>{d={x:e.clientX,y:e.clientY,cx:view.cx,cy:view.cy};SVG.setPointerCapture(e.pointerId)});
 SVG.addEventListener("pointermove",e=>{if(!d)return;const k=view.w/SVG.clientWidth;view.cx=d.cx-(e.clientX-d.x)*k;view.cy=d.cy-(e.clientY-d.y)*k;paint()});
 SVG.addEventListener("pointerup",()=>d=null)}
function locate(a,b){const yb=b&&MP.yes[b.prop_name],ap=MP.areas[a.area+"|"+a.region];
 const p=yb&&yb.exact?yb.p:ap;if(!p){here=null;paint();$("transit").innerHTML="No map position for this area.";return}
 here={p,exact:!!(yb&&yb.exact)};view={cx:p[0],cy:p[1],w:8};paint();
 const near=MP.st.map(x=>({...x,d:km(x.p,p)})).sort((x,y)=>x.d-y.d),n0=near[0];
 const within=[...new Set(near.filter(x=>x.d<=3).flatMap(x=>x.l))];
 const lat=(MP.lat0-p[1]/MP.ky).toFixed(5),lon=(MP.lon0+p[0]/MP.kx).toFixed(5);
 const chip=l=>`<span class="chip" style="--c:${MP.cols[l]}"><i></i>${esc(MP.names[l])}</span>`;
 $("transit").innerHTML=`<div>Nearest rail: <b>${esc(n0.n)}</b> (${n0.l.map(l=>MP.names[l]).join(", ")}) · <b>${n0.d<1?Math.round(n0.d*1000)+" m":n0.d.toFixed(1)+" km"}</b> straight line</div>`
  +`<div class="chips">${within.length?within.map(chip).join(""):`<span style="color:var(--ink3)">No rail line within 3 km</span>`}</div>`
  +`<div style="color:var(--ink3)">${here.exact?"Building position from OpenStreetMap":b?"Building not mapped: shown at the area centre":"Area centre"} · <a href="https://www.openstreetmap.org/?mlat=${lat}&mlon=${lon}#map=16/${lat}/${lon}" target="_blank" rel="noopener" style="color:var(--acc)">Open in OpenStreetMap ↗</a></div>`}

// a listing whose "building" is a place name opens its area, but keeps the name so the F3 cap still applies (as in the list)
let placeRow=null;
function draw(){
 const w=where();$("discv").textContent=$("disc").value+"%";
 if(!w){here=null;paint();$("transit").innerHTML="";$("match").textContent="Pick an area or building from the list.";$("h1").innerHTML="";$("why").textContent="";$("kp").innerHTML="";$("flags").innerHTML="";$("wf").innerHTML="";$("mnote").textContent="";return}
 const a=w.a,b=w.b,furn=Math.max(1000,+$("furn").value||15000),size=Math.max(250,Math.min(4000,+$("size").value||900));
 // review round 6 (B16): a blank, zero, negative, non-numeric (or under RM 1) asking rent gets no verdict (it used to read as RM 0 and show YES)
 if(!(+$("ask").value>=1)){const lk0=a.key+"|"+(b?b.prop_name:"");if(lk0!==draw.lk){draw.lk=lk0;locate(a,b)}
  $("match").textContent=b?`${b.prop_name}: ${a.key} · ${b.n} of our listings in this building`:`${a.key} · ${a.n} of our listings in this area`;
  $("h1").innerHTML="<span>Enter the asking rent</span>";$("why").textContent="";$("kp").innerHTML="";$("flags").innerHTML="";$("wf").innerHTML="";$("mnote").textContent="";return}
 const u={a,rooms:+$("rooms").value,lease:Math.max(0,+$("ask").value||0),skill,disc:(+$("disc").value||0)/100,furn,bname:b?b.prop_name:(placeRow&&$("where").value===placeRow.key?placeRow.name:""),btype:b?b.type:"",size};
 const D=decide(u);
 const lk=a.key+"|"+(b?b.prop_name:"");if(lk!==draw.lk){draw.lk=lk;locate(a,b)}
 $("match").textContent=b?`${b.prop_name}: ${a.key} · ${b.n} of our listings in this building`:`${a.key} · ${a.n} of our listings in this area`;
 // the answer
 const my=maxYesLease(u),be=beLease(D.gm,a.adr,furn);
 // review round 6 (B19): break-even is a lease we pay (asking x 0.90 x any extra discount); also shown as the asking rent it allows
 const beTxt=`breaks even if we pay ${rm(be)} (asking ${rm(be/NEGM/(1-u.disc))})`;
 const offer=D.council?"the council does not license short stays here":my===null?(be>0?beTxt:"do not lease at any price"):my<0?(be>0?`no lease makes it a YES; ${beTxt}`:"do not lease at any price"):`offer up to ${rm(my*NEGM)}`;  // review round 5: a close call that is never YES still shows its break-even
 $("h1").innerHTML=`<span class="pill ${VC(D.v)}">${LABEL[D.v]}</span> <span>${offer.charAt(0).toUpperCase()+offer.slice(1)}</span> <span class="ask">Asking ${rm(u.lease)}</span>`;
 const beg=(D.lease+BASE.util+BASE.net+furn*WEAR/36)/(K-BASE.clean/a.adr/A.stay),bpct=Phi((Math.log(beg/D.bf)-Math.log(a.p50))/a.sigma);
 const who=skill==="top"?"a top-quarter Airbnb":"a typical Airbnb";
 $("why").textContent=(D.bp<0?`At ${who} here it loses ${rm(-D.bp)} a month.`:`At ${who} here it makes ${rm(D.bp)} a month.`)
  +` To break even it must earn more than ${pct(bpct)} of local Airbnbs.`;
 // three numbers
 const med=skill==="top"?a.p75:a.p50,ratio=med/a.p50,HI={clean:A.cost.cleaning[2],util:A.cost.utilities[2],net:A.cost.internet[2]},LO={clean:A.cost.cleaning[0],util:A.cost.utilities[0],net:A.cost.internet[0]};
 const low=monthProfit(a.p25*ratio*D.bf,D.lease,a.adr,HI,furn*A.cost.furnishing[2]/15000),high=monthProfit(a.p75*ratio*D.bf,D.lease,a.adr,LO,furn*A.cost.furnishing[0]/15000);
 const cashm=D.bp+furn*WEAR/36,pay=cashm>0?furn/cashm:Infinity;
 $("kp").innerHTML=`<div class="k"><div class="t">Profit a month</div><div class="n ${D.bp>=0?"v-YES":"v-NO"}">${rm(D.bp)}</div><div class="s">${rm(low)} to ${rm(high)} (bad to good case)</div></div>
  <div class="k"><div class="t">Repays furniture in 12 months</div><div class="n">${pct(D.p)}</div><div class="s">needs more than ${pct(D.cut)} to be worth the risk</div></div>
  <div class="k"><div class="t">Payback</div><div class="n">${isFinite(pay)?Math.round(pay)+" months":"never"}</div><div class="s">${rm(furn)} of furniture, 24-month lease</div></div>`;
 // warnings only when they apply
 const fl=[];
 if(RULE[a.rule])fl.push(RULE[a.rule]);
 if(D.room)fl.push(`The asking rent is far below this building's usual rent (for ${size} sq ft, or for its bedroom count): probably a single room, not the whole unit. Check before viewing (size is under Assumptions).`);
 if(inPJ(a))fl.push(D.council?`Petaling Jaya City Council licenses short stays only in serviced apartments, SOHO/SOVO/SOFO or units in limited-commercial zones, never in low-cost flats. This building is listed as ${b.type}.`
  :b?`Petaling Jaya City Council licenses short stays here only with a yearly licence held by a registered company, with the building management's consent.`
  :"Petaling Jaya City Council licenses short stays only in serviced apartments, SOHO/SOVO/SOFO or units in limited-commercial zones, never in low-cost flats. Pick the building to check.");
 if(skill==="top")fl.push("Assumes we earn like a top-quarter host. Use this only once our first units prove it.");
 // review round 6 (B18): "Borderline" only when profit is within RM 100 a month of zero, or the unit makes money and its odds sit
 // within flip_band of the cutoff; never on a unit that loses hundreds a month
 if(Math.abs(D.bp)<100||(D.bp>=0&&Math.abs(D.p-D.cut)<A.flip_band))fl.push("Borderline: a small change in costs could flip the answer.");
 if(D.bp<0&&D.p>D.cut&&!D.council)fl.push("NO because it loses money at a typical Airbnb, whatever the odds.");
 if(isFinite(pay)&&pay>24&&D.v!=="NO")fl.push(`Repaying the furniture takes ${Math.round(pay)} months, longer than a 24-month lease: we would need a renewal.`);
 if(D.v!=="NO")fl.push("Before signing: check the building allows short stays (management can ban them).");
 $("flags").innerHTML=fl.map(x=>`<p class="flag">${esc(x)}</p>`).join("");
 // breakdown, folded away
 const g=D.gm,stays=g/a.adr/A.stay;
 const rows=[["Airbnb income ("+(skill==="top"?"top-quarter":"median")+" unit, "+(u.rooms>=4?"4+":u.rooms)+" bedrooms)",g],["Airbnb host fee (15.5%)",-g*A.fee],["Maintenance (3%)",-g*A.maint],[`Cleaning (${stays.toFixed(1)} stays × RM ${BASE.clean})`,-BASE.clean*stays],
  ["Utilities and internet",-(BASE.util+BASE.net)],[`Furniture used up (${rm(furn)} over 36 months, 30% sold at the end)`,-furn*WEAR/36],["Lease to the owner ("+pct(1-NEGM)+" below asking"+(u.disc>0?`, then ${pct(u.disc)} more`:"")+")",-D.lease]];
 $("wf").innerHTML=rows.map(r=>`<tr><td>${r[0]}</td><td>${rm(r[1])}</td></tr>`).join("")+`<tr class="tot"><td>Profit a month</td><td>${rm(D.bp)}</td></tr>`;
 const FR=fair(b,b?b.area:a.area,size,u.rooms);
 $("mnote").textContent=`Airbnb market: "${a.market}" (AirROI). Fair long-term rent for an empty unit like this: ${rm(FR.e)} (8 in 10 between ${rm(FR.e*Math.exp(FR.q[0]))} and ${rm(FR.e*Math.exp(FR.q[1]))}). `
  +`If it goes wrong we lose about ${rm(D.loss)}: 70% of the furniture plus 2 months' lease to leave. Deposits and advance rent: 3.5 months, ${rm(3.5*D.lease)} (2.5 months of deposit come back at the end).`;
}
["where","rooms","ask","disc","furn","size"].forEach(id=>$(id).addEventListener("input",draw));
$("ask").addEventListener("input",()=>{$("askr").value=$("ask").value});
$("askr").addEventListener("input",()=>{$("ask").value=$("askr").value;draw()});
$("where").addEventListener("change",draw);

// ---------------- deal list (precomputed by notebook 14; building summaries only)
const DC=A.deal_cols,DL=A.deals.map(r=>Object.fromEntries(DC.map((c,i)=>[c,r[i]])));
const cnt=A.counts;
const ALLC=cnt["All listings"],allTile=`<div class="k"><div class="t">All listings screened</div><div class="n"><span class="v-YES">${ALLC.YES}</span><span style="color:var(--ink3);font-weight:400"> / ${ALLC.n.toLocaleString()}</span></div><div class="s"><span class="v-CLOSE">${ALLC["CLOSE CALL"]} close</span> · <span class="v-NO">${ALLC.NO.toLocaleString()} no</span></div></div>`;
const UC=U.cols,UL=U.rows.map(r=>Object.fromEntries(UC.map((c,i)=>[c,r[i]])));
const railOf=u=>{const y=MP.yes[u.prop_name],p=y&&y.exact?y.p:MP.areas[u.area+"|"+u.region];if(!p)return null;
 const s=MP.st.map(x=>({...x,d:km(x.p,p)})).sort((a,b)=>a.d-b.d)[0];return{n:s.n,d:s.d,approx:!(y&&y.exact)}};
UL.forEach(u=>{u.rail=railOf(u);u.pay=U.furn/(u.profit+U.furn*WEAR/36)});  // cash = profit + furniture used up (70% / 36)
const med=a=>{const s=a.slice().sort((x,y)=>x-y),m=s.length>>1;return s.length?(s.length%2?s[m]:(s[m-1]+s[m])/2):0};
const avg=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:0,pc=x=>(x*100).toFixed(1)+"%";
function drawUnits(f,q){const r=UL.filter(u=>f==="CLOSE CALL"||u.verdict==="YES").filter(u=>!q||(u.prop_name+" "+u.area+" "+u.market).toLowerCase().includes(q));
 if(!r.length){$("ukp").innerHTML=allTile;$("dealhead").textContent="0 units";$("dt").innerHTML=`<tr><td>No listings match</td></tr>`;$("dnote").textContent="No listings match this search.";return}  // review round 6 (B17): no NaN%
 const yes=r.filter(u=>u.verdict==="YES"),PL=$("dc").value==="plan",furn=PL?U.plan_furn:U.furn;
 r.forEach(u=>{u.pv=PL?u.plan:u.profit;u.lv=PL?u.lease*U.plan_lease:u.lease;u.pay=furn/(u.pv+furn*WEAR/36)});
 const P=r.map(u=>u.pv),tot=P.reduce((x,y)=>x+y,0),fur=r.length*furn,dep=r.reduce((x,u)=>x+U.dep*u.lv,0),setup=r.length*U.setup,cin=fur+dep+setup;
 $("ukp").innerHTML=allTile+[["Units",r.length.toLocaleString(),`${new Set(r.map(u=>u.prop_name)).size} buildings · median lease ${rm(med(r.map(u=>u.lv)))}`],
  ["Profit / unit / month",`${rm(med(P))} <span style="color:var(--ink3);font-weight:400;font-size:.6em">median</span>`,`${rm(avg(P))} average · after furniture wear`],
  ["Profit a month, all units",rm(tot),`${rm(12*tot)} a year · cash ${rm(tot+r.length*furn*WEAR/36)} a month`],
  ["Money in",rm(cin),`furnishing ${rm(fur)} · deposits ${rm(dep)} · setup ${rm(setup)}`],
  ["Return a year",pc(12*tot/cin),`${pc(12*tot/(fur+setup))} on money at risk (deposits come back) · median payback ${Math.round(med(r.map(u=>u.pay)))} months`]]
  .map(([t,v,s])=>`<div class="k"><div class="t">${t}</div><div class="n">${v}</div><div class="s">${s}</div></div>`).join("");
 $("dealhead").textContent=`${r.length} units · ${yes.length} YES`;
 $("dt").innerHTML=`<tr><th>Building</th><th>Beds</th><th>Size (sq ft)</th><th class="lft">Furnished now</th><th>Lease / month (2026)</th><th>Airbnb income</th><th>Other costs</th><th>Profit / month</th><th>Furnishing (assumed)</th><th>Payback</th><th>Break-even lease (we pay)</th><th>Payback chance (cutoff)</th><th class="lft">Nearest rail</th><th class="lft">Check</th></tr>`
  +r.map((u,i)=>`<tr class="u" data-i="${UL.indexOf(u)}" title="Open in Screen a unit"><td class="bn"><span class="dot ${VC(u.verdict)}"></span>${esc(u.prop_name)}<span class="sub">${esc(u.area)} · ${u.n_bld} listing${u.n_bld>1?"s":""} in building</span></td>
   <td>${u.rooms}</td><td>${u.size.toLocaleString()}</td><td class="lft">${esc(u.fur)}</td><td>${rm(u.lv)}<span class="sub">asked ${rm(u.rent)} in 2023</span></td><td>${rm(u.gross)}</td>
   <td>${rm(u.gross-u.lv-u.pv)}</td><td class="${u.pv>=0?"v-YES":"v-NO"}">${rm(u.pv)}</td><td>${rm(furn)}</td><td>${Math.round(u.pay)} mo</td><td>${rm(u.max_lease)}</td>
   <td>${pct(u.p)} <span style="color:var(--ink3)">(${pct(u.cut)})</span></td>
   <td class="lft rl">${u.rail?`${u.rail.approx?"≈ ":""}${esc(u.rail.n)}<span class="sub">${u.rail.d<1?Math.round(u.rail.d*1000)+" m":u.rail.d.toFixed(1)+" km"}${u.rail.approx?" from area centre":""}</span>`:""}</td>
   <td class="ck">${u.checks.map(esc).join("<br>")}</td></tr>`).join("");
 $("dnote").textContent="One row per listing, best profit first. Lease = asking rent (Mar 2023) raised by the DOSM rent index, signed 10% below asking (assumption). Typical Airbnb income = the market's median, adjusted for bedrooms. Other costs = Airbnb fee 15.5%, maintenance 3%, cleaning RM 69 a stay (4 nights a stay), utilities RM 300, internet RM 89 and furniture used up (RM 15,000 over 36 months, 30% sold at the end). Payback = months of cash to earn back the furnishing. Break-even lease = the most we could pay (after the 10% off) and still break even at a typical Airbnb. Payback chance = chance 12 months of cash repays the furnishing; YES needs it above the cutoff (loss if wrong ÷ (loss + gain)) and profit ≥ 0. Furnishing is the screen's base case, the same for every unit; change it in Screen a unit. Click a row to open it there."+(PL?" Our plan (notebook 03): the base case with 5 more points of occupancy than the market median; not yet tested, and the YES list is still the screen's base-case list.":"")+" Money in = furnishing + deposits and advance rent (3.5 months' lease: 2.5 refundable, 1 in advance) + RM 500 setup a unit. Return a year = 12 months' profit after furniture wear ÷ money in."}
$("dt").addEventListener("click",e=>{const tr=e.target.closest("tr.u");if(!tr)return;const u=UL[+tr.dataset.i];
 const pl=PLACE.has(u.prop_name.toLowerCase().trim()),ak=findArea(u.area,u.region).key;placeRow=pl?{key:ak,name:u.prop_name}:null;
 $("where").value=A.bregion[u.prop_name]===u.region&&!pl?u.prop_name:ak;$("rooms").value=String(Math.min(4,u.rooms));$("ask").value=$("askr").value=u.ask_l;$("size").value=u.size;
 document.querySelector('.tabs button[data-p="check"]').click();draw();window.scrollTo(0,0)});
function drawDeals(){const f=$("dv").value,q=$("dq").value.trim().toLowerCase();
 if(f!=="ALL")return drawUnits(f,q);$("ukp").innerHTML=allTile;
 let r=DL.filter(d=>f==="ALL"||(f==="YES"?d.yes>0:d.yes+d.close>0)).filter(d=>!q||(d.prop_name+" "+d.area).toLowerCase().includes(q));
 if(!r.length){$("dealhead").textContent="0 buildings";$("dt").innerHTML=`<tr><td>No listings match</td></tr>`;$("dnote").textContent="No listings match this search.";return}  // review round 6 (B17)
 r.sort((x,y)=>(y.profit??-1e9)-(x.profit??-1e9));const shown=r.slice(0,100);
 $("dealhead").textContent=`${r.length.toLocaleString()} buildings`;
 $("dt").innerHTML=`<tr><th>Building</th><th class="lft">Area</th><th>YES</th><th>Asking rent</th><th>Break-even asking</th><th>Profit / month</th></tr>`+
  shown.map(d=>`<tr><td><span class="dot ${VC(d.best)}"></span>${esc(d.prop_name)}</td><td class="lft">${esc(d.area)}</td><td class="v-YES">${d.yes||""}</td><td>${rm(d.lease)}</td>
   <td>${d.max_lease>0?rm(d.max_lease/NEGM):"none"}</td><td class="${d.profit>=0?"v-YES":"v-NO"}">${rm(d.profit)}</td></tr>`).join("");
 $("dnote").textContent=`${r.length>shown.length?`Top ${shown.length} by profit shown. `:""}Medians over each building's listings. Break-even asking: the highest asking rent that still breaks even at a typical Airbnb once we pay 10% below it. Dot: best status in the building.`}
$("dv").onchange=$("dc").onchange=drawDeals;$("dq").oninput=drawDeals;drawDeals();
$("stamp").textContent=`${cnt["All listings"].n.toLocaleString()} listings · ${N.toLocaleString()} draws · seed ${A.seed}`;
$("foot").textContent=`Rents: mudah.my listings (Mar 2023) raised ${((A.cpi_uplift-1)*100).toFixed(1)}% by the DOSM rent index. Airbnb figures: AirROI, 27 KL and Selangor markets, to Oct 2026. The answer uses the same ${N.toLocaleString()} simulated years (seed ${A.seed}) as the screen in our analysis (notebook 14). Tested parts: reports/arbitrage_analysis.md.`;

window.__arb={decide,maxYesLease,areas:AREAS,findArea,n:N,F,where};
$("where").value=findArea("Cheras","Kuala Lumpur").key;
draw();
}</script></body></html>"""


# Notebook 03's money assumptions (ASSUME): deposit 3.5 months, setup RM 500 a unit. "Our plan" = the base case plus
# 5 points of occupancy (untested; notebook 03's plan case). Base costs as in notebook 14 (12 Dec).
PLAN_OCC = 5
LEASE_K, WEAR = A["neg"][0] / 2 + A["neg"][1] / 2, 1 - A["resale"]
OCC = {r["market"]: float(r["occupancy_pct"]) for r in csv.DictReader(open(ROOT / "data" / "external" / "airbnb_markets.csv"))}


def build_units():
    """YES and close-call listings from notebook 14's output (reports/arbitrage_screen.csv), one row per listing.
    Read only: no number is re-modelled. Typical income is recovered exactly from the screen's linear profit formula
    (profit = income x margin - fixed costs), using its base costs (utilities, internet, furniture used up net of resale)."""
    fixed = A["cost"]["utilities"][1] + A["cost"]["internet"][1] + 15000 * WEAR / 36
    bps = {r[0]: (r[S["building_cols"].index("psf")], r[S["building_cols"].index("n")]) for r in S["buildings"]}
    out = []
    with open(ROOT / "reports" / "arbitrage_screen.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["verdict"] not in ("YES", "CLOSE CALL"):
                continue
            lease, bp, be = float(r["lease"]), float(r["base_profit"]), float(r["be_gross"])
            ask_l = lease
            lease = lease * LEASE_K                    # the lease we pay (asking x 0.90), as in the screen's profit
            c = lease + fixed
            gross = be * (bp + c) / c
            psf, n = bps.get(r["prop_name"], (None, 0))
            rent, size = float(r["rent"]), float(r["size_sqft"])
            checks = []
            if psf and n >= S["min_n"] and rent < 0.55 * psf * size:
                checks.append("Rent far below the building's usual: check it is the whole unit")
            if int(float(r["n_building"])) == 1:
                checks.append("Only listing in this building: no comparison possible")
            if bp < 50:
                checks.append("Profit near zero: any change flips it")
            if r["verdict"] == "CLOSE CALL":
                if r.get("room_let") == "True":         # notebook 14's F8 / F8b flag
                    checks.insert(0, "Capped at close call: may be a room let")
                elif r["own_page"] != "True":
                    checks.insert(0, "Capped at close call: no Airbnb data for this exact area")
                else:
                    checks.insert(0, "Close call: payback chance near the cutoff")
            out.append([r["prop_name"], r["area"], r["region"], r["verdict"], int(float(r["rooms"])), round(size),
                        r["fur"].replace(" Furnished", "").replace("Fully", "Full").replace("Partially", "Partial").replace("Not", "None"),
                        round(rent), round(lease, 2), round(gross), round(bp, 1), round(float(r["max_lease_p50"])),
                        round(float(r["p_payback"]), 3), round(float(r["cutoff"]), 3), round(float(r["edge_rm"])),
                        int(float(r["n_building"])), r["market"], checks,
                        # our plan: income x (occupancy + 5) / occupancy; each extra RM of income keeps the margin c / be
                        round(bp + gross * PLAN_OCC / OCC.get(r["market"], OCC["Kuala Lumpur"]) * c / be, 1), round(ask_l, 2)])  # no market page: KL city occupancy
    out.sort(key=lambda u: -u[10])
    return {"cols": ["prop_name", "area", "region", "verdict", "rooms", "size", "fur", "rent", "lease", "gross", "profit",
                     "max_lease", "p", "cut", "edge", "n_bld", "market", "checks", "plan", "ask_l"], "rows": out, "furn": 15000, "fixed": fixed,
            "dep": 3.5, "setup": 500, "plan_lease": 1, "plan_furn": 15000}


UNITS = build_units()

out = (HTML.replace("__ARB__", json.dumps(A, separators=(",", ":"))).replace("__RENT__", json.dumps(R, separators=(",", ":")))
       .replace("__MAP__", json.dumps(MAP, separators=(",", ":"))).replace("__UNITS__", json.dumps(UNITS, separators=(",", ":")))
       .replace("__LOGO__", "data:image/png;base64," + base64.b64encode((ROOT / "tool" / "zzks_logo.png").read_bytes()).decode()))
(ROOT / "tool" / "arbitrage.html").write_text(out)
print(f"Wrote tool/arbitrage.html ({len(out) / 1e3:,.0f} KB)")
