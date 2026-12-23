// Prov av Julskurarna (js/handelse.js) och Game Center-kopplingen (js/gamecenter.js + js/prestationer.js) i
// webbläsaren, med låst datum (Playwright clock.setFixedTime) och en låtsasplugin för Game Center (window.__gcTest).
//   node tools/handelse-prov.mjs        skärmbilder i shots/jul-*.png, exit 1 vid fel
import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';
import { startServer } from './serve.mjs';

const srv = startServer(8997);
fs.mkdirSync('shots', { recursive: true });
const browser = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
const fel = [];
const ok = (c, s) => { if (!c) fel.push(s); console.log((c ? '✓ ' : '✗ ') + s); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function oppna(datum, { lang = 'sv', vw = 390, vh = 844 } = {}) {
  const ctx = await browser.newContext({ viewport: { width: vw, height: vh }, deviceScaleFactor: 3 });
  const page = await ctx.newPage();
  const errs = [];
  page.on('console', (m) => { if (m.type() === 'error' && !/stats\.8bitcat|raingutter\.8bitcat|appar\.8bitcat|ERR_|audio\//.test(m.text() + (m.location()?.url || ''))) errs.push(m.text()); });
  page.on('pageerror', (e) => errs.push('pageerror: ' + e.message));
  // handelse.json och övrigt från Pages serveras lokalt
  await page.route('**/8bitcat.github.io/raingutter-gardens/**', (r) => {
    const p = new URL(r.request().url()).pathname.replace('/raingutter-gardens/', '');
    const f = path.resolve(p);
    if (fs.existsSync(f)) r.fulfill({ path: f }); else r.fulfill({ status: 404, body: '' });
  });
  await page.clock.setFixedTime(new Date(datum));
  await page.addInitScript(() => {
    const logg = (window.__gcLogg = { ach: {}, lb: {} });
    window.__gcTest = {
      login: async () => ({ available: true, authenticated: true, displayName: 'Prov' }),
      status: async () => ({ available: true, authenticated: true, displayName: 'Prov' }),
      submitScore: async ({ leaderboardId, value }) => { logg.lb[leaderboardId] = value; return { ok: true }; },
      reportAchievement: async ({ achievementId, percent }) => { logg.ach[achievementId] = percent; return { ok: true }; },
      show: async ({ kind }) => { logg.visad = kind; return { shown: true }; },
      addListener: () => ({ remove() {} }),
    };
    // en spelare som redan spelat lite (startar på startskärmen, inte i tak 1)
    if (!localStorage.getItem('raingutter.save')) localStorage.setItem('raingutter.save', JSON.stringify({ v: 1, wins: 4, stars: { k1: [3, 3, 2, 1] }, seeds: 120, hints: 3, unlocked: ['sunflower', 'tomato', 'rose', 'rainlily', 'lavender', 'pumpkin', 'moonflower'], harvests: 3, daily: {}, days: [], tut: { done: 1 }, opened: { k1: 1 } }));
  });
  await page.goto(`http://localhost:8997/?lang=${lang}`);
  await page.waitForFunction(() => window.__rg?.ready, null, { timeout: 60000 });
  await sleep(900);
  await page.evaluate(() => { const G = window.__rg.G; for (let i = 0; i < 5 && G.menus.open; i++) G.menus.hide(); if (G.sceneName !== 'start') G.goto('start'); });
  await sleep(400);
  return { ctx, page, errs };
}
const H = (page) => page.evaluate(async () => { const m = await import('./js/handelse.js'); return { aktiv: m.eventActive(), snart: m.eventSoon(), dag: m.eventDayNo(), kvar: m.daysLeft() }; });

// 1) under händelsen: dag 3 (21 dec)
{
  const { ctx, page, errs } = await oppna('2026-12-21T10:00:00');
  const h = await H(page);
  ok(h.aktiv && h.dag === 2 && h.kvar === 12, `händelsen pågår 21 dec (dag ${h.dag + 1}, ${h.kvar} dagar kvar)`);
  await page.screenshot({ path: 'shots/jul-1-start.png' });
  await page.evaluate(() => window.__rg.G.menus.show('event'));
  await sleep(500);
  await page.screenshot({ path: 'shots/jul-2-meny.png' });
  const f0 = await page.evaluate(() => window.__rg.save.seeds);
  const g = await page.evaluate(async () => (await import('./js/handelse.js')).claimGift());
  const f1 = await page.evaluate(() => window.__rg.save.seeds);
  ok(g && f1 - f0 === g.seeds && g.seeds === 40 && g.tips === 1, `dagens julgåva dag 3 ger 40 frön och 1 tips (fick ${JSON.stringify(g)})`);
  ok((await page.evaluate(async () => (await import('./js/handelse.js')).claimGift())) === null, 'gåvan går inte att ta två gånger samma dag');
  // tre klarade tak i dag → utmaningen
  await page.evaluate(async () => { const m = await import('./js/handelse.js'); m.eventWin(); m.eventWin(); });
  ok((await page.evaluate(async () => (await import('./js/handelse.js')).claimChallenge())) === null, 'utmaningen kräver tre tak');
  await page.evaluate(async () => (await import('./js/handelse.js')).eventWin());
  await sleep(300);
  await page.screenshot({ path: 'shots/jul-3-utmaning-klar.png' });
  // fyra tidigare dagars utmaningar + dagens = fem → julrosen
  await page.evaluate(() => { const e = window.__rg.save.event; e.utm = { 0: 1, 1: 1 }; });
  const c1 = await page.evaluate(async () => (await import('./js/handelse.js')).claimChallenge());
  ok(c1 && c1.seeds === 40 && c1.tips === 1 && !c1.ros, 'utmaningen ger 40 frön och 1 tips (3 av 5, ingen julros än)');
  await page.evaluate(() => { const e = window.__rg.save.event; e.utm = { 0: 1, 1: 1, 3: 1, 4: 1 }; e.n[5] = 3; });
  await page.clock.setFixedTime(new Date('2026-12-24T10:00:00'));
  const c2 = await page.evaluate(async () => (await import('./js/handelse.js')).claimChallenge());
  ok(c2 && c2.ros && (await page.evaluate(() => window.__rg.save.unlocked.includes('christmasrose'))), 'femte utmaningen låser upp julrosen');
  await page.evaluate(() => window.__rg.G.menus.show('event'));
  await sleep(500);
  await page.screenshot({ path: 'shots/jul-4-meny-julros.png' });
  // växthuset med åtta sorter, julrosen planterad och skördad
  await page.evaluate(() => { window.__rg.G.menus.hide(); window.__rg.save.seeds = 900; window.__rg.save.sel = 'christmasrose'; window.__rg.G.goto('house'); });
  await sleep(500);
  const hs = await page.evaluate(async () => { const m = await import('./js/house.js'); const ok1 = m.plant(0, 'christmasrose', Date.now() - 2 * 3600e3); const r = m.harvest(0); return { ok1, r: r && r.s.id, jr: window.__rg.save.julrosor, n: m.shownSpecies().length, nx: m.nextUnlock() }; });
  ok(hs.ok1 && hs.r === 'christmasrose' && hs.jr === 1 && hs.n === 8 && hs.nx === null, `julrosen planteras och skördas, valraden har ${hs.n} sorter, nästa sort att låsa upp: ${JSON.stringify(hs.nx)}`);
  await page.evaluate(async () => { const m = await import('./js/house.js'); m.plant(1, 'christmasrose', Date.now() - 1800e3); m.plant(2, 'rose'); });
  await sleep(500);
  await page.screenshot({ path: 'shots/jul-5-vaxthus.png' });
  // Game Center: prestationer och topplistor via låtsaspluginen
  await page.evaluate(async () => { (await import('./js/prestationer.js')).gcKolla(); });
  await sleep(800);
  const gc = await page.evaluate(() => window.__gcLogg);
  ok(gc.ach['raingutter.tak1'] === 100 && gc.ach['raingutter.julros'] === 100 && gc.ach['raingutter.sorter'] === 100 && gc.ach['raingutter.guld'] === 100, 'Game Center: tak1, guld, sorter och julros är tagna');
  ok(gc.ach['raingutter.k1'] > 0 && gc.ach['raingutter.k1'] < 100, `Game Center: Kopparbacken delvis (${gc.ach['raingutter.k1']} %)`);
  ok(gc.lb['raingutter.stjarnor'] === 9 && gc.lb['raingutter.skordar'] === 4, `Game Center: topplistorna stjärnor=${gc.lb['raingutter.stjarnor']} skördar=${gc.lb['raingutter.skordar']}`);
  await page.evaluate(() => { window.__rg.G.goto('start'); window.__rg.G.menus.show('settings'); });
  await sleep(400);
  await page.screenshot({ path: 'shots/jul-6-installningar.png' });
  ok(errs.length === 0, 'inga fel i konsolen' + (errs.length ? ':\n  ' + errs.slice(0, 8).join('\n  ') : ''));
  await ctx.close();
}
// 2) innan: 16 dec – skylten «Börjar 19 dec»
{
  const { ctx, page, errs } = await oppna('2026-12-16T09:00:00');
  const h = await H(page);
  ok(!h.aktiv && h.snart, 'före start: händelsen kommer snart');
  await page.screenshot({ path: 'shots/jul-7-fore.png' });
  await page.evaluate(() => window.__rg.G.menus.show('event'));
  await sleep(400);
  await page.screenshot({ path: 'shots/jul-8-fore-meny.png' });
  const n = await page.evaluate(async () => (await import('./js/notify.js'))._notis.plan().map((x) => x.id + ':' + new Date(x.t).toISOString()));
  ok(n.some((x) => x.startsWith('506:2026-12-19')), 'notisen «Julskurarna har börjat» ligger på 19 dec');
  ok(errs.length === 0, 'inga fel i konsolen (före)' + (errs.length ? ':\n  ' + errs.join('\n  ') : ''));
  await ctx.close();
}
// 3) efter: 3 jan – ingen skylt; engelska under händelsen; smal och bred skärm
{
  const { ctx, page } = await oppna('2027-01-03T09:00:00');
  const h = await H(page);
  ok(!h.aktiv && !h.snart, 'efter slutet: ingen händelse');
  await ctx.close();
}
{
  const { ctx, page, errs } = await oppna('2026-12-19T09:00:00', { lang: 'en', vw: 440, vh: 956 });
  await page.screenshot({ path: 'shots/jul-9-start-en.png' });
  await page.evaluate(() => window.__rg.G.menus.show('event'));
  await sleep(400);
  await page.screenshot({ path: 'shots/jul-10-meny-en.png' });
  await page.evaluate(() => { window.__rg.G.menus.hide(); window.__rg.save.unlocked.push('christmasrose'); window.__rg.G.goto('house'); });
  await sleep(400);
  await page.screenshot({ path: 'shots/jul-11-vaxthus-smal.png' });
  ok(errs.length === 0, 'inga fel i konsolen (engelska)' + (errs.length ? ':\n  ' + errs.join('\n  ') : ''));
  await ctx.close();
}
// 4) Vårskurarna (rapporten s2): handelse.json:s lista väljer vårhändelsen när julen är slut
{
  const { ctx, page } = await oppna('2027-02-05T09:00:00');
  const h = await page.evaluate(async () => { const m = await import('./js/handelse.js'); await m.hamtaHandelse(); return { id: m.handelse().id, snart: m.eventSoon(), namn: m.tema().namn }; });
  ok(h.id === 'var27' && h.snart && h.namn === 'Vårskurarna', `5 feb: nästa händelse är Vårskurarna (${JSON.stringify(h)})`);
  await page.evaluate(() => window.__rg.G.menus.show('event'));
  await sleep(400);
  await page.screenshot({ path: 'shots/var-1-fore-meny.png' });
  await ctx.close();
}
{
  const { ctx, page, errs } = await oppna('2027-02-20T10:00:00');
  await page.evaluate(async () => { await (await import('./js/handelse.js')).hamtaHandelse(); });
  await sleep(1500);
  const h = await H(page);
  ok(h.aktiv && h.dag === 5, `20 feb: Vårskurarna pågår (dag ${h.dag + 1})`);
  await page.screenshot({ path: 'shots/var-2-start.png' });
  await page.evaluate(() => { const e = window.__rg.save; e.event = { id: 'var27', gava: {}, utm: { 0: 1, 1: 1, 2: 1, 3: 1 }, n: { 5: 3 } }; });
  const c = await page.evaluate(async () => (await import('./js/handelse.js')).claimChallenge());
  ok(c && c.ros && (await page.evaluate(() => window.__rg.save.unlocked.includes('tulip'))), 'femte vårutmaningen låser upp tulpanen');
  await page.evaluate(() => window.__rg.G.menus.show('event'));
  await sleep(500);
  await page.screenshot({ path: 'shots/var-3-meny.png' });
  const n = await page.evaluate(async () => (await import('./js/notify.js'))._notis.plan().find((x) => x.open === 'handelse')?.body);
  ok(/vårgåva/.test(n || ''), 'notisen i morgon gäller vårgåvan: ' + n);
  await page.evaluate(() => { window.__rg.G.menus.hide(); window.__rg.save.seeds = 900; window.__rg.G.goto('house'); });
  await sleep(500);
  const hs = await page.evaluate(async () => { const m = await import('./js/house.js'); const ok1 = m.plant(0, 'tulip', Date.now() - 2 * 3600e3); m.plant(1, 'tulip', Date.now() - 1800e3); return { ok1, ids: m.shownSpecies().map((s) => s.id) }; });
  ok(hs.ok1 && hs.ids.includes('tulip') && !hs.ids.includes('christmasrose'), 'tulpanen syns i växthuset och går att plantera: ' + hs.ids.join(','));
  await sleep(400);
  await page.screenshot({ path: 'shots/var-4-vaxthus.png' });
  ok(errs.length === 0, 'inga fel i konsolen (vår)' + (errs.length ? ':\n  ' + errs.join('\n  ') : ''));
  await ctx.close();
}
await browser.close(); try { srv.close?.(); } catch { /* ok */ }
console.log(fel.length ? `\n${fel.length} FEL` : '\ninga fel');
process.exit(fel.length ? 1 : 0);
