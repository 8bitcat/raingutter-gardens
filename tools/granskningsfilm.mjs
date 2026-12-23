// Granskningsfilmen till App Review (engelska, stående iPhone-format 720×1564), inspelad ur spelet med Playwright:
//   node tools/granskningsfilm.mjs [ut.mp4]        → app/store/granskningsfilm.mp4
// Visar: första starten (Wrens genomgång på första taket), tak 1–3 lösta med riktiga tryck, spelets egen fråga om
// notiser, växthuset, kartan med det låsta Stormkvarteret och butiken, dagens gåva, vänner, inställningarna och dagens skur.
// Spelet körs i webbläsaren med samma kod som ligger i appen. Köp görs inte i filmen (i appen går de via StoreKit).
// Servrarna (statistik, vänner) är låtsade som i tools/prov.mjs, så inget skickas någonstans.
// Ladda upp: node app/tools/asc-app.mjs film app/store/granskningsfilm.mp4
import { chromium } from 'playwright';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const UT = path.resolve(process.argv[2] || path.join(ROOT, 'app', 'store', 'granskningsfilm.mp4'));
const PORT = 8987, W = 720, H = 1564;
const DIR = fs.mkdtempSync(path.join(os.tmpdir(), 'rgfilm-'));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const log = (s) => console.log(s);

// en ring som visar var «fingret» trycker, och listan över träffytor (som i tools/prov.mjs)
const INIT = `(() => {
  window.open = () => null;
  try { Object.defineProperty(navigator, 'share', { value: undefined, configurable: true }); } catch {}
  window.__dot = (x, y) => { const d = document.createElement('div'); d.style.cssText = 'position:fixed;z-index:9;pointer-events:none;width:56px;height:56px;border-radius:50%;border:5px solid rgba(255,255,255,.95);background:rgba(242,193,78,.45);box-shadow:0 0 0 2px rgba(34,48,63,.6);left:' + (x - 33) + 'px;top:' + (y - 33) + 'px;transition:opacity .45s, transform .45s'; document.body.appendChild(d); setTimeout(() => { d.style.opacity = '0'; d.style.transform = 'scale(1.5)'; }, 180); setTimeout(() => d.remove(), 700); };
  window.__regs = () => {
    const ui = window.__rg.ui, m = new Map();
    for (let y = 0; y < ui.H; y++) for (let x = 0; x < ui.W; x++) {
      const r = ui.find(x, y); if (!r || r.opt.block) continue;
      const k = [r.x, r.y, r.w, r.h].join(',');
      let e = m.get(k); if (!e) m.set(k, e = { x: r.x, y: r.y, w: r.w, h: r.h, pts: [] });
      e.pts.push([x, y]);
    }
    return [...m.values()].map((e) => { const cx = e.x + e.w / 2, cy = e.y + e.h / 2; let best = e.pts[0], bd = 1e9; for (const p of e.pts) { const d = (p[0] - cx) ** 2 + (p[1] - cy) ** 2; if (d < bd) { bd = d; best = p; } } return { x: e.x, y: e.y, w: e.w, h: e.h, px: best[0], py: best[1] }; }).sort((a, b) => a.y - b.y || a.x - b.x);
  };
})();`;

const srv = await startServer(PORT);
const browser = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, isMobile: true, hasTouch: true, bypassCSP: true, locale: 'en-US', recordVideo: { dir: DIR, size: { width: W, height: H } } });
await ctx.addInitScript(INIT);
const page = await ctx.newPage();
const errors = [];
page.on('pageerror', (e) => errors.push(String(e?.message || e)));
await page.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204, body: '' }));
await page.route('**/8bitcat.github.io/**', (r) => r.fulfill({ status: 404, body: '' }));
const friends = [{ kod: 'ABC234', namn: { a: 2, v: 1, n: 17 }, inne: true, dagens: { t: 102, h: 0, s: 3 }, svit: 9 }, { kod: 'XYZ789', namn: { a: 5, v: 4, n: 63 }, inne: false, dagens: null, svit: 0 }];
await page.route('**/raingutter.8bitcat.io/**', (r) => {
  const p = new URL(r.request().url()).pathname, me = { kod: 'KLM4PQ', namn: { a: 0, v: 0, n: 42 } };
  const body = p === '/hej' ? { ok: true, ...me } : p === '/vanner' ? { ok: true, ...me, vanner: friends } : p === '/dagens' ? { ok: true, plats: 2 } : { ok: false };
  return r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': 'content-type' }, body: JSON.stringify(body) });
});
// testkop=1: butikens knappar står som i appen före StoreKits pris («Buy»); inget köp görs i filmen.
// las=1: Stormkvarteret är låst som i appen. testnotis=1: spelets egen fråga om notiser visas (iOS-rutan finns bara i appen).
await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=en&las=1&testnotis=1&testkop=1`);
await page.waitForFunction(() => window.__rg?.ready);

const snap = () => page.evaluate(() => {
  const g = window.__rg, G = g.G, sc = G.scene, ui = g.ui;
  return { scene: G.sceneName, menu: G.menus.open, W: ui.W, wins: g.save.wins, play: sc?._test ? sc._test() : null };
});
async function tapG(gx, gy, paus = 550) {
  const [sx, sy] = await page.evaluate(([x, y]) => { const ui = window.__rg.ui, d = window.devicePixelRatio, cw = Math.round(window.innerWidth * d), OX = Math.floor((cw - ui.W * ui.S) / 2); const p = [((x + 0.5) * ui.S + OX) / d, ((y + 0.5) * ui.S) / d]; window.__dot(p[0], p[1]); return p; }, [gx, gy]);
  await sleep(120);
  await page.mouse.click(sx, sy);
  await sleep(paus);
}
const regs = async () => { await sleep(120); return page.evaluate(() => window.__regs()); };
async function tapReg(i, what, paus = 900) {
  const r = await regs(), b = r[i < 0 ? r.length + i : i];
  if (!b) throw new Error(`filmen: knappen «${what}» finns inte (${r.length} knappar)`);
  await tapG(b.px, b.py, paus);
}
const untilMenu = async (name, max = 15000) => { for (let t = 0; t < max; t += 150) { if ((await snap()).menu === name) return true; await sleep(150); } return false; };
const closeAll = () => page.evaluate(() => { const G = window.__rg.G; for (let i = 0; i < 9 && G.menus.open; i++) G.menus.hide(); });
// ett tak: tryck på bitarna som står fel (som en spelare), släpp regnet och vänta på vinstrutan
async function roof() {
  await sleep(1500);
  let s = await snap();
  for (const i of s.play.wrong) { const [x, y] = s.play.xy[i]; await tapG(x, y, 900); }
  s = await snap();
  if (s.play.tut) { await sleep(1500); }
  if (s.play.wrong.length) throw new Error('filmen: bitar står fortfarande fel');
  await tapReg(-1, 'Let it rain', 600);   // sista knappen på taket = Släpp regnet
  for (let i = 0; i < 6; i++) { s = await snap(); if (s.play?.tut && s.play.tutAt === 'pots') { await sleep(1800); await tapG(s.W >> 1, 300, 300); } else break; }
  if (!(await untilMenu('win'))) throw new Error('filmen: vinstrutan kom inte');
  await sleep(3500);
}
// startskärmens knappar: 0–2 brickorna överst, 3 Spela, 4 Dagens skur, 5–10 kartan, växthuset, gåvan, butiken, vänner, inställningar
const START = { spela: 3, dagens: 4, karta: 5, hus: 6, gava: 7, butik: 8, vanner: 9, inst: 10 };
async function start(name, paus = 3000) {
  await closeAll();
  if ((await snap()).scene !== 'start') { await page.evaluate(() => window.__rg.G.goto('start')); await closeAll(); await sleep(1200); }
  await tapReg(START[name], 'start/' + name, paus);
}

try {
  log('1 första starten: tak 1 med Wrens genomgång');
  await sleep(3000);
  await roof();
  await tapReg(-1, 'Next roof', 1500);
  log('2 tak 2, sedan spelets egen fråga om notiser');
  await roof();
  await tapReg(-1, 'Next roof', 600);
  if (await untilMenu('notis', 3000)) { await sleep(3500); await tapReg(-1, 'Yes please', 1500); }
  log('3 tak 3, sedan växthuset');
  await roof();
  await tapReg(-2, 'Greenhouse', 5000);
  log('4 kartan: det låsta Stormkvarteret och butiken');
  await closeAll();
  await page.evaluate(() => window.__rg.G.goto('map', 'storm'));
  await sleep(3000);
  await tapReg(-1, 'Open in the shop', 4500);
  await closeAll();
  log('5 startskärmen: gåvan, butiken, vänner, inställningar, dagens skur');
  await start('gava', 2500);
  await tapReg(-1, 'Collect', 3500);
  await start('butik', 4000);
  await start('vanner', 4000);
  await start('inst', 4000);
  await start('dagens', 2500);
  await sleep(3000);
  if (errors.length) throw new Error('filmen: fel i spelet: ' + errors.join(' | '));
} finally {
  const video = page.video();
  await ctx.close(); await browser.close(); srv.close?.();
  const webm = video ? await video.path() : null;
  if (webm && fs.existsSync(webm)) {
    fs.mkdirSync(path.dirname(UT), { recursive: true });
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', webm, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '23', '-r', '30', '-movflags', '+faststart', UT]);
    log(`Filmen: ${UT} (${(fs.statSync(UT).size / 1e6).toFixed(1)} MB)`);
  }
}
