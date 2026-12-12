// Record the tool walk-through shown on the deck's demo slide.
// Writes reports/slides/tool_demo.mp4, tool_demo_poster.jpg and tool_demo_steps.json (step start times, seconds).
// Run from the repo root:  node reports/slides/record_demo.cjs   (needs Playwright + ffmpeg)
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path"), { execFileSync } = require("child_process");
const ROOT = path.resolve(__dirname, "../.."), OUT = __dirname, TMP = fs.mkdtempSync(path.join(require("os").tmpdir(), "demo-"));
const CURSOR = `(() => {
  const c = document.createElement('div');
  c.innerHTML = '<svg width="34" height="34" viewBox="0 0 24 24"><path d="M4 2l15 9-6.5 1.6L9.8 19z" fill="#111" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
  Object.assign(c.style, {position:'fixed', left:'0', top:'0', zIndex:99999, pointerEvents:'none'});
  const r = document.createElement('div');
  Object.assign(r.style, {position:'fixed', width:'44px', height:'44px', borderRadius:'50%', border:'3px solid #0a5cff', zIndex:99998, pointerEvents:'none', opacity:0, transform:'translate(-50%,-50%) scale(.4)'});
  document.body.append(r, c);
  addEventListener('mousemove', e => { c.style.transform = 'translate(' + (e.clientX - 4) + 'px,' + (e.clientY - 2) + 'px)'; }, true);
  addEventListener('mousedown', e => { r.style.left = e.clientX + 'px'; r.style.top = e.clientY + 'px'; r.style.transition = 'none'; r.style.opacity = 1; r.style.transform = 'translate(-50%,-50%) scale(.4)'; requestAnimationFrame(() => { r.style.transition = 'opacity .45s, transform .45s'; r.style.opacity = 0; r.style.transform = 'translate(-50%,-50%) scale(1.4)'; }); }, true);
})()`;

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, recordVideo: { dir: TMP, size: { width: 1280, height: 800 } } });
  const p = await ctx.newPage();
  const t0 = Date.now(), steps = [];
  const mark = label => steps.push({ t: +((Date.now() - t0) / 1000).toFixed(1), label });
  const clickOn = async sel => { const r = await (await p.$(sel)).boundingBox(); await p.mouse.move(r.x + r.width / 2, r.y + r.height / 2, { steps: 25 }); await p.waitForTimeout(250); await p.mouse.down(); await p.mouse.up(); };
  await p.goto("file://" + path.join(ROOT, "tool", "arbitrage.html"));
  await p.evaluate(CURSOR);
  await p.mouse.move(640, 400); await p.waitForTimeout(1000);

  mark("Type the area, bedrooms and asking rent");
  await clickOn("#where"); await p.fill("#where", ""); await p.keyboard.type("Cheras (Kuala Lumpur)", { delay: 45 });
  // review round 6 (B21): the script says staff enter bedrooms, so the recording sets them (3, a typical Cheras unit)
  await clickOn("#rooms"); await p.selectOption("#rooms", "3"); await p.waitForTimeout(400);
  // review round 5: the median ask on slide 7 (was 1500); review round 6: the 600 ms wait had slipped into this comment
  await clickOn("#ask"); await p.fill("#ask", ""); await p.keyboard.type("1487", { delay: 120 });
  await p.waitForTimeout(600);
  mark("Answer: NO, and the most we would pay");
  const h = await (await p.$("#h1")).boundingBox(); await p.mouse.move(h.x + 200, h.y + h.height / 2, { steps: 30 }); await p.waitForTimeout(3500);
  mark("Where the money goes");
  await p.evaluate(() => document.getElementById("wf").scrollIntoView({ behavior: "smooth", block: "center" })); await p.waitForTimeout(3600);
  mark("This unit pays only if we host like the top quarter");
  await p.evaluate(() => document.getElementById("skill").scrollIntoView({ behavior: "smooth", block: "center" })); await p.waitForTimeout(900);
  await clickOn("#skill button[data-v=top]"); await p.waitForTimeout(600);
  await p.evaluate(() => window.scrollTo({ top: 0, behavior: "smooth" })); await p.waitForTimeout(3000);
  await p.evaluate(() => document.getElementById("skill").scrollIntoView({ behavior: "smooth", block: "center" })); await p.waitForTimeout(700);
  await clickOn("#skill button[data-v=avg]"); await p.evaluate(() => window.scrollTo({ top: 0, behavior: "smooth" })); await p.waitForTimeout(700);
  mark("The pipeline: units worth viewing");
  await clickOn(".tabs button[data-p=deals]"); await p.waitForTimeout(3800);
  mark("end");
  const vid = p.video(); await ctx.close(); await b.close();
  const webm = await vid.path();
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-i", webm, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "30", "-preset", "slow", "-movflags", "+faststart", "-an", path.join(OUT, "tool_demo.mp4")]);
  const posterAt = String(steps[1].t + 1.5);
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-ss", posterAt, "-i", webm, "-frames:v", "1", "-q:v", "4", path.join(OUT, "tool_demo_poster.jpg")]);
  fs.writeFileSync(path.join(OUT, "tool_demo_steps.json"), JSON.stringify(steps.filter(s => s.label !== "end")));
  console.log(steps);
})();
