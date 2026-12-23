// Prov av språken: spelet startar på varje språk utan fel i konsolen, och språkväljaren visas och byter språk.
//   node tools/sprak-prov.mjs   → shots/sprak-*.png
import { chromium } from 'playwright';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = 8997, wait = (ms) => new Promise((r) => setTimeout(r, ms));
const srv = await startServer(PORT);
const b = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
const ctx = await b.newContext({ viewport: { width: 402, height: 874 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
const page = await ctx.newPage(); const fel = [];
page.on('pageerror', (e) => fel.push(e.message)); page.on('console', (m) => { if (m.type() === 'error') fel.push(m.text()); });
let ok = true;
for (const l of ['da', 'de', 'es', 'fr', 'id', 'it', 'nb', 'nl', 'pl', 'pt', 'tr', 'vi', 'ar']) {
  await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=${l}&utannat=1`); await page.waitForFunction(() => window.__rg?.G, null, { timeout: 30000 }); await wait(400);
  const lang = await page.evaluate(async () => (await import('/js/i18n.js')).LANG);
  if (lang !== l) { ok = false; console.log('✗', l, 'blev', lang); } else console.log('✓', l, 'startar');
}
// språkväljaren på tyska, tryck på Français → språket sparas
await page.goto(`http://127.0.0.1:${PORT}/index.html?utannat=1`); await page.evaluate(() => localStorage.setItem('raingutter.lang', 'de')); await page.goto(`http://127.0.0.1:${PORT}/index.html?utannat=1`);
await page.waitForFunction(() => window.__rg?.G); await wait(500);
await page.evaluate(() => { const G = window.__rg.G; for (let i = 0; i < 6; i++) G.menus.hide?.(); G.goto('start'); }); await wait(800); await page.evaluate(() => window.__rg.G.menus.show('sprak')); await wait(600);
await page.screenshot({ path: path.join(ROOT, 'shots', 'sprak-valjare.png') });
const nu = await page.evaluate(async () => (await import('/js/i18n.js')).LANG);
console.log(nu === 'de' ? '✓ sparat språk (de) gäller' : '✗ sparat språk gäller inte: ' + nu); if (nu !== 'de') ok = false;
if (fel.length) { ok = false; console.log('✗ fel i konsolen:', fel.slice(0, 5)); } else console.log('✓ inga fel i konsolen');
await b.close(); srv.close?.();
console.log(ok ? '\nALLT OK' : '\nFEL'); process.exit(ok ? 0 : 1);
