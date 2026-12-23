// Prov: djuplänken raingutter://handelse (här ?lank=handelse) öppnar Julskurarna.  node tools/lank-prov.mjs
import { chromium } from 'playwright';
import { startServer } from './serve.mjs';
const srv = startServer(8998); const b = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] }); const p = await b.newPage({ viewport: { width: 390, height: 844 } });
const errs = []; p.on('pageerror', (e) => errs.push(e.message));
await p.clock.setFixedTime(new Date('2026-12-21T10:00:00'));
await p.addInitScript(() => localStorage.setItem('raingutter.save', JSON.stringify({ v: 1, wins: 4, stars: { k1: [3, 3] }, seeds: 50, hints: 3, unlocked: ['sunflower'], daily: {}, days: [], tut: { done: 1 } })));
await p.goto('http://localhost:8998/?lank=handelse'); await p.waitForFunction(() => window.__rg?.ready, null, { timeout: 60000 }); await new Promise((r) => setTimeout(r, 800));
console.log('meny:', await p.evaluate(() => window.__rg.G.menus.open), 'scen:', await p.evaluate(() => window.__rg.G.sceneName), 'fel:', errs.length);
await b.close(); srv.close?.(); process.exit(0);
