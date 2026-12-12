// Evaluate the built Deal Desk's own decide() and maxYesLease() in node, with a stub DOM (no browser needed).
// Used by reports/slides/build_deck_v3.py so the deck's "offer up to" figure is the tool's (12 Dec).
// usage (repo root): node tool/eval_tool.cjs tool/arbitrage.html '[{"area":"Cheras","region":"Kuala Lumpur","rooms":3,"lease":1487}]'
// Each input may add "skill": "top" (top-quarter host). Furnishing is the tool's default, RM 15,000.
const fs = require('fs');
const html = fs.readFileSync(process.argv[2], 'utf8');
const m = html.match(/<script[^>]*>([\s\S]*?)<\/script>/);
const el = () => new Proxy(function () {}, {
  get: (t, k) => (k === Symbol.toPrimitive ? () => '' : k === 'value' ? '' : k === 'children' || k === 'classList' ? [] : el()),
  set: () => true, apply: () => el(),
});
global.document = new Proxy({}, { get: () => () => el() });
global.window = global; global.addEventListener = () => {}; global.requestAnimationFrame = () => {};
global.localStorage = { getItem: () => null, setItem: () => {} };
global.L = el(); global.matchMedia = () => ({ matches: false, addEventListener() {} });
try { eval(m[1]); } catch (e) { if (!global.__arb) { console.error('script failed before __arb:', e.message); process.exit(1); } }
const T = global.__arb, out = [];
for (const q of JSON.parse(process.argv[3])) {
  const a = T.findArea(q.area, q.region);
  const u = { a, rooms: q.rooms, lease: q.lease, skill: q.skill || 'avg', disc: 0, furn: 15000 };
  const d = T.decide(u);
  out.push({ ...q, own_page: a.own_page, verdict: d.v, base_profit: Math.round(d.bp), p: +d.p.toFixed(3), cut: +d.cut.toFixed(3),
             maxYesLease: (() => { const x = T.maxYesLease(u); return x == null ? null : Math.round(x); })() });
}
console.log(JSON.stringify(out, null, 1));
