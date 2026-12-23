// Före- och efterbilder för omritningen (OMRITNING.md): node tools/omritning.mjs fore|efter [vy,vy … | alla] [1/2]   (hela: kör 1/2 och 2/2 samtidigt)
// Fyra sidor parallellt på grafikkortet, 390×844 @3 → tools/out/omritning/<vy>-<fore|efter>.png
import { chromium } from 'playwright';
import fs from 'node:fs';
import { startServer } from './serve.mjs';
const [, , LED = 'efter', bara0, del] = process.argv, bara = bara0 === 'alla' ? null : bara0, UT = 'tools/out/omritning', PORT = 7600 + (process.pid % 300);
fs.mkdirSync(UT, { recursive: true });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const V = {};
const K = ['k1', 'k2', 'k3', 'k4', 'k5', 'k6', 'k7', 'storm'];
const goto = (p, n, a) => p.evaluate(([n, a]) => { const G = window.__rg.G; for (let i = 0; i < 9 && G.menus.open; i++) G.menus.hide(); G.goto(n, a); }, [n, a]);
const save = (p, js) => p.evaluate(async (s) => { const m = await import('/js/state.js'); new Function('save', s)(m.save); m.persist(); }, js);
const meny = (n, a = null) => async (p) => { await goto(p, 'start'); await p.evaluate(([n, a]) => window.__rg.G.menus.show(n, a), [n, a]); await wait(700); };
V['start'] = async (p) => { await goto(p, 'start'); await wait(700); };
V['start-torr'] = async (p) => { await save(p, 'save.stars={k1:[3]};save.blom=null'); await goto(p, 'start'); await wait(700); };
V['tak1-guide'] = async (p) => { await save(p, 'save.stars={};save.wins=0;save.tut={}'); await goto(p, 'play', { room: 'k1', index: 0 }); await wait(600); };
for (const [i, k] of K.entries()) {
  const ix = [9, 9, 7, 8, 6, 6, 6, 4][i];
  V[`tak-${k}`] = async (p) => { await goto(p, 'play', { room: k, index: ix }); await wait(600); };
  V[`regn-${k}`] = async (p) => { await goto(p, 'play', { room: k, index: ix }); await wait(300); await p.evaluate(() => { const s = window.__rg.G.scene; s.solve(); s.release(); }); await wait(2300); };
  V[`karta-${k}`] = async (p) => { await goto(p, 'map', k); await wait(600); };
}
V['karta-last'] = async (p) => { await save(p, 'save.stars={k1:[3,3,2]}'); await goto(p, 'map', 'k3'); await wait(600); };
V['blommar'] = async (p) => { await goto(p, 'play', { room: 'k2', index: 3 }); await wait(300); await p.evaluate(() => { const s = window.__rg.G.scene; s.solve(); s.release(); }); await p.waitForFunction(() => window.__rg.G.scene.phase === 'bloom', null, { timeout: 30000 }); await wait(900); };
V['vinst'] = async (p) => { await goto(p, 'play', { room: 'k1', index: 9 }); await wait(300); await p.evaluate(() => { const s = window.__rg.G.scene; s.solve(); s.release(); }); await p.waitForFunction(() => window.__rg.G.menus.open === 'win', null, { timeout: 30000 }); await wait(1900); };
V['nastan'] = async (p) => { await goto(p, 'play', { room: 'k1', index: 9 }); await wait(300); await p.evaluate(() => window.__rg.G.scene.release()); await p.waitForFunction(() => window.__rg.G.menus.open === 'lose', null, { timeout: 30000 }); await wait(600); };
const PLOT = (n) => `const M=60000,now=Date.now(),S=['sunflower','tomato','rose','rainlily','lavender','pumpkin','moonflower','christmasrose','tulip'],g=[1.2,.55,1.1,.3,1.2,.8,1.1,1.2,1.1,.15,.7,1.2];save.plots=g.slice(0,${n}).map((q,i)=>({s:S[i%9],t0:now-Math.round(q*100*M),d:100*M}));save.sel='rose';`;
V['vaxthus'] = async (p) => { await save(p, PLOT(6)); await goto(p, 'house'); await wait(900); };
V['vaxthus-tomt'] = async (p) => { await save(p, 'save.plots=[];save.unlocked=["sunflower"];'); await goto(p, 'house'); await wait(900); };
V['vaxthus-vaning'] = async (p) => { await save(p, PLOT(12)); await p.evaluate(() => localStorage.setItem('raingutter.kop', JSON.stringify({ own: { floor: 1, storm: 1, coats: 1 }, tx: [] }))); await goto(p, 'house'); await wait(900); };
for (const m of ['pause', 'shop', 'gift', 'settings', 'sprak', 'more', 'friends', 'notis', 'nohints', 'egen', 'vecka', 'event', 'verkstad', 'confirm']) V['meny-' + m] = meny(m);
V['meny-beloning'] = async (p) => { await goto(p, 'start'); await p.evaluate(() => window.__rg.G.menus.show('reward', { icon: 'raincoat', title: 'Regnrocken är på', text: 'Du fick 10 tips och 300 frön.' })); await wait(700); };
V['bygglage'] = async (p) => { await goto(p, 'play', { egen: { L: await p.evaluate(async () => (await import('/js/egen.js')).utkast()), edit: true } }); await wait(600); };

const FAR = `save.tut={guide:1,leafL:1,hatch:1,spout:1,can:1,storm:1,pump:1,heater:1,kettle:1,vaxthus:1,regn:9};for(const k of ['k1','k2','k3'])save.stars[k]=Array(15).fill(3);save.stars.k4=Array(8).fill(3);save.stars.k5=[3,3,2,3];save.stars.k6=[3,1];save.stars.k7=[2];save.stars.storm=[3,3];save.wins=64;save.seeds=640;save.days=['a','b','c','d'];save.unlocked=['sunflower','tomato','rose','rainlily','lavender'];save.opened={k1:1,k2:1,k3:1,k4:1,k5:1,k6:1,k7:1};save.blom={k1:99,k2:99,k3:99,k4:99};`;
const lista = Object.keys(V).filter((n) => !bara || bara.split(',').some((b) => n === b || (b.endsWith('*') && n.startsWith(b.slice(0, -1))))).filter((n, i) => !del || i % +del.split('/')[1] === +del.split('/')[0] - 1);
const srv = await startServer(PORT), fel = [], ko = [...lista];
const browser = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
try {
  await Promise.all(Array.from({ length: Math.min(4, ko.length) }, async () => {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, bypassCSP: true });
    const p = await ctx.newPage();
    p.on('pageerror', (e) => fel.push(e.message));
    await p.route(/(stats|appar)\.8bitcat\.io/, (r) => r.fulfill({ status: 204, body: '' }));
    await p.route('**/raingutter.8bitcat.io/**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ ok: true, kod: 'KLM4PQ', namn: { a: 0, v: 0, n: 42 }, vanner: [{ kod: 'ABC234', namn: { a: 2, v: 1, n: 17 }, inne: true, dagens: { t: 102, h: 0, s: 3 }, svit: 9 }] }) }));
    for (let n; (n = ko.shift());) {
      try {
        await p.goto(`http://127.0.0.1:${PORT}/version.json`); await p.evaluate(() => localStorage.clear()); await p.goto(`http://127.0.0.1:${PORT}/index.html?lang=sv&safe=1`);
        await p.waitForFunction(() => window.__rg?.ready); await save(p, FAR);
        await V[n](p); await p.screenshot({ path: `${UT}/${n}-${LED}.png` });
      } catch (e) { fel.push(n + ': ' + e.message.split('\n')[0]); }
    }
  }));
} finally { await browser.close(); srv.close(); }
console.log(`${lista.length} vyer ${LED}`, fel.length ? 'FEL:\n' + [...new Set(fel)].join('\n') : 'utan fel');
process.exit(fel.length ? 1 : 0);
