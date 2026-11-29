// Draws public/poster.png from the built page: the case facing you, with its screen on.
// The poster is the picture for a browser without WebGL and for link previews.
// Run by tools/poster.sh:  node poster.mjs <page url> <out.png> <chromium binary>
import { chromium } from 'playwright-core';
const [url, out, bin] = process.argv.slice(2);
const browser = await chromium.launch({ executablePath: bin, headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
const page = await (await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 })).newPage();
await page.goto(url, { waitUntil: 'networkidle' });
await page.waitForFunction(() => document.querySelector('case-device')?.classList.contains('ready'), null, { timeout: 30000 });
// scroll the stage to where the case faces you and the screen plays a take
const y = await page.evaluate(() => { const s = document.querySelector('#stage'); return s.offsetTop + 0.93 * (s.offsetHeight - innerHeight); });
for (let i = 0; i < 5; i++) { await page.evaluate((y) => scrollTo(0, y), y); await page.waitForTimeout(400); }
await page.addStyleTag({ content: '.stage-sticky { visibility: hidden !important; }' });   // no words on the poster
await page.waitForTimeout(6000);   // the opening, then a take with some sound in it
await page.screenshot({ path: out, clip: { x: 120, y: 50, width: 1200, height: 800 } });
await browser.close();
console.log('wrote', out);
