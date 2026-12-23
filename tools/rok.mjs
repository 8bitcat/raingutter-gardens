// Röktest i webbläsaren: startar spelet, spelar första taket (vrider rätt och släpper regnet), kollar att det
// räddas, öppnar kartan, växthuset och menyerna och tar skärmbilder i shots/. Fel i konsolen räknas som fel.
//   node tools/rok.mjs            (stående iPhone, 390×844)
import { chromium } from 'playwright';
import fs from 'fs';
import { startServer } from './serve.mjs';

const srv = startServer(8996);
fs.mkdirSync('shots', { recursive: true });
const browser = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
const VW = +(process.env.VW || 390), VH = +(process.env.VH || 844);
const page = await browser.newPage({ viewport: { width: VW, height: VH }, deviceScaleFactor: 3 });
const errs = [];
page.on('console', (m) => { if (m.type() === 'error' && !/stats\.8bitcat|raingutter\.8bitcat|ERR_|audio\//.test(m.text() + (m.location()?.url || ''))) errs.push(m.text()); });
page.on('pageerror', (e) => errs.push('pageerror: ' + e.message));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const fel = [];
const ok = (c, s) => { if (!c) fel.push(s); console.log((c ? '✓ ' : '✗ ') + s); };

await page.goto('http://localhost:8996/?lang=sv');
await page.waitForFunction(() => window.__rg?.ready, null, { timeout: 20000 });
await sleep(800);
ok(await page.evaluate(() => window.__rg.G.sceneName === 'play'), 'första starten går rakt in i taket');
await page.screenshot({ path: 'shots/rok-1-tak1.png' });
// lös taket med lösningen och släpp regnet
const res = await page.evaluate(async () => {
  const G = window.__rg.G, sc = G.scene, P = sc.P, L = P.raw;
  const { strStates } = await import('./js/sim.js');
  const sol = strStates(P, L.sol);
  // hoppa över guiden
  return { sol, n: P.pieces.length };
});
for (let i = 0; i < res.n; i++) {
  const need = await page.evaluate((i) => { const sc = window.__rg.G.scene; return null; }, i);
}
await page.evaluate(async () => {
  const G = window.__rg.G, sc = G.scene, P = sc.P;
  const { strStates } = await import('./js/sim.js');
  const sol = strStates(P, P.raw.sol);
  // tryck på bitarna som står fel (via scenens tryck på rätt plats)
  const ui = window.__rg.ui;
  const W = ui.W, BW = P.w * 16, bx = Math.round((W - BW) / 2);
  window.__solve = { sol, bx };
});
// använd tipset tills allt står rätt (det är så spelaren också kan göra)
for (let k = 0; k < 8; k++) await page.evaluate(() => { window.__rg.save.hints = 9; window.__rg.G.scene.hint(); });
await page.evaluate(() => window.__rg.G.scene.release());
await page.screenshot({ path: 'shots/rok-2-regn.png' });
await sleep(1500);
await page.screenshot({ path: 'shots/rok-3-regn2.png' });
await page.waitForFunction(() => window.__rg.G.menus.open === 'win' || window.__rg.G.menus.open === 'lose', null, { timeout: 30000 }).catch(() => {});
const m = await page.evaluate(() => window.__rg.G.menus.open);
ok(m === 'win', 'första taket räddas med lösningen (meny: ' + m + ')');
await sleep(1200);
await page.screenshot({ path: 'shots/rok-4-vinst.png' });
await page.evaluate(() => { const G = window.__rg.G; G.menus.hide(); G.goto('start'); for (let i = 0; i < 5 && G.menus.open; i++) G.menus.hide(); });
await sleep(700);
await page.screenshot({ path: 'shots/rok-5-start.png' });
await page.evaluate(() => window.__rg.G.goto('map', 'k1'));
await sleep(500);
await page.screenshot({ path: 'shots/rok-6-karta.png' });
await page.evaluate(() => { window.__rg.save.seeds = 500; window.__rg.G.goto('house'); });
await sleep(500);
await page.screenshot({ path: 'shots/rok-7-vaxthus.png' });
for (const mn of ['shop', 'gift', 'settings', 'friends', 'more', 'pause']) {
  await page.evaluate((mn) => { const G = window.__rg.G; G.goto('start'); G.menus.show(mn); }, mn);
  await sleep(350);
  await page.screenshot({ path: `shots/rok-m-${mn}.png` });
}
// alla tak går att starta och lösas av simuleringen med sin lösning (snabbt, utan att rita)
const alla = await page.evaluate(async () => {
  const { BANOR, DAGENS } = await import('./js/banor.js');
  const { parse, runSim, strStates } = await import('./js/sim.js');
  const bad = [];
  for (const [kv, list] of Object.entries(BANOR)) list.forEach((L, i) => { const P = parse(L); if (runSim(P, strStates(P, L.sol), 777).stars < 3) bad.push(kv + ':' + i); });
  const { VECKANS } = await import('./js/veckans.js');
  VECKANS.forEach((L, i) => { const P = parse(L); if (runSim(P, strStates(P, L.sol), 777).stars < 3) bad.push('vecka:' + i); });
  return bad;
});
ok(alla.length === 0, 'alla tak ger tre stjärnor med lösningen och spelets frö' + (alla.length ? ': ' + alla.join(' ') : ''));
ok(errs.length === 0, 'inga fel i konsolen' + (errs.length ? ':\n  ' + errs.slice(0, 8).join('\n  ') : ''));
await browser.close(); try { srv.close?.(); } catch { /* ok */ }
console.log(fel.length ? `\n${fel.length} FEL` : '\nALLT OK');
process.exit(fel.length ? 1 : 0);
