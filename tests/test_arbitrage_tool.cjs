// Playwright check of tool/arbitrage.html (checkpoint 3 design, simplified 10 Dec).
// Run from repo root after notebook 14 and tool/build_arbitrage.py:  node tests/test_arbitrage_tool.cjs
// Needs reports/arbitrage_screen.csv (built by notebook 14; not committed).
const fs = require("fs"), path = require("path"), crypto = require("crypto");
const { chromium } = require("playwright");
const ROOT = path.resolve(__dirname, ".."), OUT = process.env.SHOTS || path.join(ROOT, "reports", "figures");
let fails = 0;
const check = (ok, msg) => { console.log((ok ? "PASS " : "FAIL ") + msg); if (!ok) fails++; };

function readCsv(file) {  // small CSV reader (quoted fields allowed)
  const rows = []; let row = [], f = "", q = false; const s = fs.readFileSync(file, "utf8");
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (q) { if (c === '"') { if (s[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
    else if (c === '"') q = true; else if (c === ",") { row.push(f); f = ""; }
    else if (c === "\n") { row.push(f); rows.push(row); row = []; f = ""; } else if (c !== "\r") f += c;
  }
  if (f || row.length) { row.push(f); rows.push(row); }
  const h = rows.shift(); return rows.filter(r => r.length === h.length).map(r => Object.fromEntries(h.map((k, i) => [k, r[i]])));
}

(async () => {
  // 1. the shared draws in the params file are the notebook's (hash)
  const P = JSON.parse(fs.readFileSync(path.join(ROOT, "tool", "arbitrage_params.json"), "utf8"));
  const raw = Buffer.from(P.draws_b64, "base64");
  check(crypto.createHash("sha256").update(raw).digest("hex") === P.draws_sha256, `draws hash matches notebook 14 (${P.n_draws} draws)`);

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 1 });
  const errors = [], external = [], tileReq = [];
  page.on("console", m => { if (m.type() === "error" && !(m.location().url || "").includes("arcgisonline")) errors.push(m.text()); });
  page.on("pageerror", e => errors.push(String(e)));
  await page.route("**/*", r => { const u = r.request().url(); if (u.startsWith("https://server.arcgisonline.com/")) { tileReq.push(u); return r.abort(); } if (!u.startsWith("file:")) { external.push(u); return r.abort(); } return r.continue(); });
  await page.goto("file://" + path.join(ROOT, "tool", "arbitrage.html"));
  check(await page.evaluate(n => window.__arb.n === n && window.__arb.F.length === n * 6, P.n_draws), "page embeds the same number of draws");

  // 2. parity with the deal screen on 200 random listings (fixed seed)
  const rows = readCsv(path.join(ROOT, "reports", "arbitrage_screen.csv"));
  let seed = 42; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
  const sample = Array.from({ length: 200 }, () => rows[Math.floor(rnd() * rows.length)]);
  const res = await page.evaluate(S => S.map(r => {
    const a = window.__arb.findArea(r.area, r.region);
    const d = window.__arb.decide({ a, rooms: +r.rooms, lease: +r.lease, skill: "avg", disc: 0, furn: 15000, bname: r.prop_name, btype: r.property_type, size: +r.size_sqft });
    return { p: d.p, cut: d.cut, bp: d.bp, v: d.v };
  }), sample);
  let worstP = 0, worstC = 0, worstB = 0, same = 0;
  res.forEach((x, i) => { const r = sample[i];
    worstP = Math.max(worstP, Math.abs(x.p - +r.p_payback)); worstC = Math.max(worstC, Math.abs(x.cut - +r.cutoff));
    worstB = Math.max(worstB, Math.abs(x.bp - +r.base_profit)); same += x.v === r.verdict; });
  check(worstP < 0.001, `chance it pays matches within 0.001 (worst ${worstP.toExponential(1)})`);
  check(worstC < 0.001, `cutoff matches within 0.001 (worst ${worstC.toExponential(1)})`);
  check(worstB < 1, `base profit matches within RM 1 (worst RM ${worstB.toFixed(4)})`);
  check(same === 200, `verdict identical on ${same}/200 listings`);
  const yesRow = rows.find(r => r.verdict === "YES");
  if (yesRow) { const v = await page.evaluate(r => window.__arb.decide({ a: window.__arb.findArea(r.area, r.region), rooms: +r.rooms, lease: +r.lease, skill: "avg" }).v, yesRow);
    check(v === "YES", `a YES listing from the screen is YES in the tool (${yesRow.prop_name})`); }

  // 3. three units typed into the three inputs
  const yesB = (rows.find(r => r.verdict === "YES" && r.area !== "Cheras") || rows[0]);
  const units = [
    ["cheras", "Cheras (Kuala Lumpur)", "3", "1500"],
    ["pj", yesB.prop_name, String(Math.min(4, +yesB.rooms)), String(Math.round(+yesB.lease))],
    ["unknown", "Kajang (Selangor)", "3", "1200"],
  ];
  for (const [name, where, rooms, ask] of units) {
    await page.fill("#where", where); await page.selectOption("#rooms", rooms); await page.fill("#ask", ask);
    const h = await page.textContent("#h1"), wf = await page.$$eval("#wf tr", t => t.length), k = await page.$$eval("#kp .k", t => t.length);
    check(/^(YES|NO|Close call) /.test(h) && !(/^YES/.test(h) && /any price/.test(h)) && wf === 8 && k === 3, `unit "${name}": ${h.trim()}`);
    await page.screenshot({ path: path.join(OUT, `arbitrage_tool_check_${name}.png`), fullPage: true });
  }
  // the pj building is a YES in the screen, so it must not read NO here
  await page.fill("#where", units[1][1]); await page.selectOption("#rooms", units[1][2]); await page.fill("#ask", units[1][3]);
  check(!/^NO/.test(await page.textContent("#h1")), `a YES building from the screen is not NO in the page (${units[1][1]})`);
  // an area without its own market page is never YES, however low the lease (checkpoint 3 cap)
  const capped = await page.evaluate(() => { const a = window.__arb.areas.find(x => !x.own_page && x.n > 50);
    return [a.key, window.__arb.decide({ a, rooms: 3, lease: 1, skill: "top", disc: 0, furn: 15000 }).v]; });
  check(capped[1] !== "YES", `no-market-page area capped at close call (${capped[0]}: ${capped[1]})`);
  // host-skill switch changes the result
  await page.fill("#where", units[0][1]); await page.selectOption("#rooms", "3"); await page.fill("#ask", "1500");
  const before = await page.textContent("#kp");
  await page.click("#skill button[data-v=top]");
  check(before !== await page.textContent("#kp"), "top-quarter switch changes the profit");
  await page.click("#skill button[data-v=avg]");
  // Assumptions and Profit breakdown are always open (no dropdowns)
  await page.reload();
  const shut = await page.$$eval("details", e => e.length);
  const wfRows = await page.$$eval("#wf tr", e => e.filter(x => x.checkVisibility()).length);
  check(shut === 0 && wfRows > 0 && await page.isVisible("#furn"), `assumptions and profit breakdown shown open (${wfRows} rows)`);

  // 4. deal list
  await page.click(".tabs button[data-p=deals]");
  check(await page.$$eval("#dt tr", t => t.length) > 1, "deal list has rows");
  await page.screenshot({ path: path.join(OUT, "arbitrage_tool_deal_list.png") });
  // pipeline: one row per YES listing, and each row opened in "Screen a unit" gives YES again
  const nYes = rows.filter(r => r.verdict === "YES").length;
  const nU = await page.$$eval("#dt tr.u", t => t.length);
  check(nU === nYes, `pipeline lists every YES unit (${nU} of ${nYes})`);
  const back = [];
  for (let i = 0; i < nU; i++) {
    await page.click(".tabs button[data-p=deals]");
    await (await page.$$("#dt tr.u"))[i].click();
    back.push((await page.textContent("#h1")).startsWith("YES"));
  }
  check(back.every(Boolean), `each pipeline row opens as YES in Screen a unit (${back.filter(Boolean).length}/${nU})`);
  await page.click(".tabs button[data-p=deals]"); await page.selectOption("#dv", "ALL");
  check(await page.$$eval("#dt tr", t => t.length) > 1, "building summary still available");
  await page.selectOption("#dv", "YES");
  await page.click(".tabs button[data-p=check]");

  // 5. light mode only, location map, print, offline
  check(await page.$("#theme") === null && await page.evaluate(() => getComputedStyle(document.documentElement).colorScheme) === "light", "light mode only (no theme switch)");
  await page.fill("#where", "Cheras (Kuala Lumpur)");
  check(await page.$$eval("#gl path", p => p.length) >= 8 && await page.$$eval("#gs circle", c => c.length) > 0 && /Nearest rail/.test(await page.textContent("#transit")),
    "map draws rail lines and stations, and names the nearest station");
  await page.emulateMedia({ media: "print" });
  check(await page.$eval(".tabs", e => getComputedStyle(e).display) === "none", "print layout hides the tabs");
  await page.emulateMedia({ media: "screen" });
  check(external.length === 0, `no network requests other than map tiles: ${external.length}`);
  check(tileReq.length > 0, `map asks for street tiles (${tileReq.length}), and still draws when they fail (test blocks them)`);
  check(errors.length === 0, `no console errors${errors.length ? ": " + errors.join(" | ") : ""}`);
  await browser.close();
  console.log(fails ? `${fails} check(s) failed` : "All checks passed");
  process.exit(fails ? 1 : 0);
})();
