// Skärmbilder av spelet (Playwright): node tools/shot.mjs [--only namn] [--en] [--size mini|iphone|ipad]
//   node tools/shot.mjs --butik [--en]   App Store-bilderna ur riktigt spel (aldrig startskärmen, APPLE-FEL 2.3.3):
//   app/store/skarmbilder/<en|sv>/iphone69-N.png (1320×2868), iphone65-N.png (1242×2688), ipad-N.png (2064×2752)
//   → shots/<storlek>-<namn>.png. Scenerna ställs upp med spelets egna testkrokar (window.__rg).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'shots');
fs.mkdirSync(OUT, { recursive: true });
const PORT = 7000 + (process.pid % 900);
const arg = (n) => (process.argv.includes('--' + n) ? process.argv[process.argv.indexOf('--' + n) + 1] : null);
let only = arg('only'); const lang = arg('lang') || (process.argv.includes('--en') ? 'en' : 'sv');   // --lang de m.fl. (15 språk)
const SIZES = {
  iphone: { viewport: { width: 402, height: 874 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
  mini: { viewport: { width: 375, height: 812 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
  ipad: { viewport: { width: 1032, height: 1376 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  iphone69: { viewport: { width: 440, height: 956 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
  iap: { viewport: { width: 414, height: 736 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },   // 1242×2208, köpens granskningsbild
  iphone65: { viewport: { width: 414, height: 896 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
};
const BUTIK = process.argv.includes('--butik') ? ['regn', 'blad', 'vinst', 'vaxthus', 'stuprör', 'karta'] : null;
const sizes = arg('size') ? [arg('size')] : BUTIK ? ['iphone69', 'ipad'] : ['iphone'];
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

// spara-läge: stjärnor i tak, frön och växthus
const seed = (page, js) => page.evaluate(async (src) => { const m = await import('/js/state.js'); new Function('save', 'm', src)(m.save, m); m.persist(); }, js);
const TUT = `save.tut = { guide: 1, leafL: 1, hatch: 1, spout: 1, can: 1, storm: 1 };`;
const PROGRESS = TUT + `save.stars.k1 = Array.from({length: 15}, (_, i) => (i % 5 === 3 ? 2 : 3)); save.stars.k2 = Array.from({length: 9}, () => 3); save.wins = 24; save.seeds = 420; save.days = ['a','b','c','d']; save.unlocked = ['sunflower','tomato','rose']; save.opened = {k1:1,k2:1,k3:1,k4:1};`;
const FAR = TUT + `save.stars.k1 = Array.from({length: 15}, () => 3); save.stars.k2 = Array.from({length: 15}, () => 3); save.stars.k3 = Array.from({length: 15}, () => 3); save.stars.k4 = Array.from({length: 8}, () => 3); save.wins = 53; save.seeds = 640; save.unlocked = ['sunflower','tomato','rose','rainlily','lavender']; save.opened = {k1:1,k2:1,k3:1,k4:1};`;
// ett tak: ställ bitarna som lösningen (eller låt ett par stå fel), släpp regnet och vänta tills vattnet rinner
async function rain(page, room, index, ms, wrong = 0) {
  await page.evaluate(([room, index]) => { const G = window.__rg.G; for (let i = 0; i < 6; i++) G.menus.hide?.(); G.goto('play', { room, index }); }, [room, index]);
  await wait(300);
  await page.evaluate(() => window.__rg.G.scene.solve());
  await page.evaluate(() => window.__rg.G.scene.release());
  await wait(ms);
}
const SCENES = {
  async forsta(page) { await wait(600); },
  async start(page) { await seed(page, PROGRESS); await page.reload(); await page.waitForFunction(() => window.__rg?.ready); await wait(700); },
  async regn(page) { await seed(page, PROGRESS); await rain(page, 'k2', 9, 1000); },
  async blad(page) { await seed(page, PROGRESS); await rain(page, 'k2', 13, 800); },
  async vinst(page) { await seed(page, PROGRESS); await rain(page, 'k1', 9, 0); await page.waitForFunction(() => window.__rg.G.menus.open === 'win', null, { timeout: 30000 }); await wait(1400); },
  async stuprör(page) { await seed(page, FAR); await rain(page, 'k4', 8, 800); },
  async storm(page) { await seed(page, FAR); await rain(page, 'storm', 4, 1500); },
  async karta(page) { await seed(page, PROGRESS); await page.evaluate(() => { const G = window.__rg.G; for (let i = 0; i < 6; i++) G.menus.hide?.(); G.goto('map', 'k2'); }); await wait(500); },
  async vaxthus(page) {
    await seed(page, PROGRESS);
    await page.evaluate(async () => {
      const m = await import('/js/state.js'); const MIN = 60000, now = Date.now();
      const sp = { sunflower: 20, tomato: 60, rose: 120 };
      const set = [['sunflower', 1.2], ['tomato', 0.55], ['rose', 0.8], ['sunflower', 0.3], ['tomato', 1.1], ['rose', 0.15]];
      m.save.plots = set.map(([s, g]) => ({ s, t0: now - Math.round(g * sp[s] * MIN), d: sp[s] * MIN }));
      m.save.sel = 'rose'; m.persist();
      const G = window.__rg.G; for (let i = 0; i < 6; i++) G.menus.hide?.(); G.goto('house');
    });
    await wait(2500);
  },
  async butik(page) { await seed(page, PROGRESS); await page.evaluate(() => { window.__rg.G.goto('start'); window.__rg.G.menus.show('shop'); }); await wait(500); },
  async gava(page) { await seed(page, PROGRESS); await page.evaluate(() => { window.__rg.G.goto('start'); window.__rg.G.menus.show('gift'); }); await wait(500); },
  async installningar(page) { await page.evaluate(() => { window.__rg.G.goto('start'); window.__rg.G.menus.show('settings'); }); await wait(500); },
  async vanner(page) { await page.evaluate(() => { window.__rg.G.goto('start'); window.__rg.G.menus.show('friends'); }); await wait(1500); },
};

const srv = await startServer(PORT);
const browser = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
const errors = [];
for (const sz of sizes) {
  const ctx = await browser.newContext({ ...SIZES[sz], bypassCSP: true });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('response', (r) => { if (r.status() >= 400) errors.push(r.status() + ': ' + r.url()); });
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204, body: '' }));
  await page.route('**/raingutter.8bitcat.io/**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ ok: true, kod: 'KLM4PQ', namn: { a: 0, v: 0, n: 42 }, vanner: [{ kod: 'ABC234', namn: { a: 2, v: 1, n: 17 }, inne: true, dagens: { t: 102, h: 0, s: 3 }, svit: 9 }, { kod: 'XYZ789', namn: { a: 5, v: 4, n: 63 }, inne: false, dagens: null, svit: 0 }] }) }));
  await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=${lang}${sz === 'ipad' ? '' : '&safe=1'}`);
  await page.waitForFunction(() => window.__rg?.ready);
  if (BUTIK) {
    const dir = path.join(ROOT, 'app', 'store', 'skarmbilder', lang); fs.mkdirSync(dir, { recursive: true });
    let n = 0;
    for (const name of BUTIK) { if (only && !only.split(',').includes(name)) { n++; continue; } await SCENES[name](page); await page.screenshot({ path: path.join(dir, `${sz === 'ipad' ? 'ipad' : sz}-${++n}.png`) }); console.log('✓ butik', lang, sz, n, name); }
    await ctx.close(); continue;
  }
  for (const [name, f] of Object.entries(SCENES)) {
    if (only && !only.split(',').includes(name)) continue;
    await f(page);
    await page.screenshot({ path: path.join(OUT, `${sz}-${name}${lang === 'sv' ? '' : '-' + lang}.png`) });
    console.log('✓', sz, name);
  }
  await ctx.close();
}
await browser.close(); try { srv.close?.(); } catch { /* ok */ }
if (errors.length) { console.log('FEL I SIDAN:\n' + [...new Set(errors)].slice(0, 12).join('\n')); process.exit(1); }
process.exit(0);
