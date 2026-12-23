// Skärmbilder av valda tak före och under regnet (för granskning och App Store-bilder).
//   node tools/shot-tak.mjs [k2:7 k3:10 …] [--w 390 --h 844] [--ut shots/tak] [--sol] [--lang sv|en]
// --sol: bitarna ställs i lösningens läge innan regnet släpps (annars startläget).
import { chromium } from 'playwright';
import fs from 'fs';
import { startServer } from './serve.mjs';

const arg = (n, d) => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : d; };
const W = +arg('--w', 390), H = +arg('--h', 844), UT = arg('--ut', 'shots/tak'), LANG = arg('--lang', 'sv');
const SOL = process.argv.includes('--sol');
const skip = new Set(['--w', '--h', '--ut', '--lang']);
const tak = process.argv.slice(2).filter((a, i, all) => !a.startsWith('--') && !skip.has(all[i - 1]));
const lista = tak.length ? tak : ['k1:3', 'k2:7', 'k3:10', 'k4:12', 'storm:5'];
fs.mkdirSync(UT, { recursive: true });
const srv = startServer(8997);
const browser = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 3 });
const errs = [];
page.on('pageerror', (e) => errs.push(e.message));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
await page.goto(`http://localhost:8997/?lang=${LANG}&las`);
await page.waitForFunction(() => window.__rg?.ready, null, { timeout: 20000 });
await page.evaluate(() => { const s = window.__rg.save; s.tut = { guide: 1, leafL: 1, hatch: 1, spout: 1, can: 1, storm: 1 }; s.wins = 3; });
for (const t of lista) {
  const [room, ix] = t.split(':');
  await page.evaluate(([room, ix]) => { const G = window.__rg.G; G.menus.hide?.(); G.goto('play', room === 'daily' ? { daily: +ix } : { room, index: +ix }); }, [room, ix]);
  await sleep(700);
  const namn = t.replace(':', '-');
  await page.screenshot({ path: `${UT}/${namn}-a.png` });
  if (SOL) for (let k = 0; k < 10; k++) await page.evaluate(() => { window.__rg.save.hints = 9; window.__rg.G.scene.hint(); });
  await page.evaluate(() => window.__rg.G.scene.release());
  await sleep(2200);
  await page.screenshot({ path: `${UT}/${namn}-b.png` });
  await sleep(2500);
  await page.screenshot({ path: `${UT}/${namn}-c.png` });
}
await browser.close(); try { srv.close?.(); } catch { /* ok */ }
if (errs.length) { console.log('FEL:', errs.join('\n')); process.exit(1); }
console.log('klart:', lista.join(' '));
process.exit(0);
