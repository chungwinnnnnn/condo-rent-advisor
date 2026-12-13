// Export deck_v4.html to reports/submission/ZZKS_slides.pdf.
// Usage: node reports/slides/export_pdf.cjs  (from the repo root; needs playwright and python3 with Pillow)
const {chromium}=require('playwright');const fs=require('fs');const os=require('os');const path=require('path');const {execFileSync}=require('child_process');
(async()=>{const dir=fs.mkdtempSync(path.join(os.tmpdir(),'deck-'));
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:2});
await p.goto('file://'+path.resolve('reports/slides/deck_v4.html'));
const n=await p.evaluate(()=>document.querySelectorAll('.s').length);
for(let i=1;i<=n;i++){await p.evaluate(i=>{location.hash='#s'+i;},i);await p.keyboard.press(i==1?'Home':'ArrowRight');await p.waitForTimeout(3000);
 await p.screenshot({path:path.join(dir,`s${String(i).padStart(2,'0')}.png`)});}
await b.close();
execFileSync('python3',['-c',`
import sys,glob,io
from PIL import Image
ims=[]
for f in sorted(glob.glob(sys.argv[1]+'/s*.png')):
    b=io.BytesIO();Image.open(f).convert('RGB').save(b,'JPEG',quality=80,optimize=True);b.seek(0);ims.append(Image.open(b))
ims[0].save('reports/submission/ZZKS_slides.pdf',save_all=True,append_images=ims[1:],resolution=192)
`,dir],{stdio:'inherit'});console.log('wrote reports/submission/ZZKS_slides.pdf,',n,'slides');})();
