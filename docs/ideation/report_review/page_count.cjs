// Page count of the proposal's main body (everything before "## Appendix"), printed as A4,
// Times New Roman 12 pt, 2.54 cm margins, single spacing, justified. Usage:
//   node docs/ideation/report_review/page_count.cjs reports/archive/proposal/proposal_v2_draft.md
const fs = require("fs"), path = require("path"), { execFileSync } = require("child_process"), { chromium } = require("playwright");
(async () => {
  const src = process.argv[2] || "reports/archive/proposal/proposal_v2_draft.md";
  const md = fs.readFileSync(src, "utf8"), cut = md.search(/^## Appendix/m);
  const out = {};
  for (const [name, part] of [["main body", cut > 0 ? md.slice(0, cut) : md], ["appendix", cut > 0 ? md.slice(cut) : ""]]) {
    if (!part.trim()) continue;
    const html = execFileSync("pandoc", ["-f", "gfm", "-t", "html"], { input: part }).toString();
    const css = `@page{size:A4;margin:2.54cm}body{font:12pt/1.15 "Times New Roman",Liberation Serif,serif;text-align:justify}
      h1{font-size:16pt}h2{font-size:14pt;margin:10pt 0 4pt}h3{font-size:12pt;margin:8pt 0 3pt}p,li{margin:0 0 5pt}
      table{border-collapse:collapse;width:100%;font-size:11pt;margin:4pt 0 6pt}td,th{border:1px solid #999;padding:2pt 4pt;text-align:left}`;
    const b = await chromium.launch(), p = await b.newPage();
    await p.setContent(`<html><head><style>${css}</style></head><body>${html}</body></html>`);
    const pdf = await p.pdf({ format: "A4", preferCSSPageSize: true });
    await b.close();
    out[name] = (pdf.toString("latin1").match(/\/Type\s*\/Page[^s]/g) || []).length;
    if (name === "main body") fs.writeFileSync(path.join(__dirname, "main_body_preview.pdf"), pdf);
  }
  console.log(JSON.stringify({ file: src, pages: out, words_main: (cut > 0 ? md.slice(0, cut) : md).split(/\s+/).filter(Boolean).length, limit: "main body <= 5 pages" }));
})();
