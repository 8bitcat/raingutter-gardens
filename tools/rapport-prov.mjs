// Prov för rapportens förslag (19 dec): kör spelet i Playwright i flera iPhone-storlekar, trycker med riktiga tryck
// och tar skärmbilder till work/rapport-prov/. Tryckytorna läses genom att ui.hit lindas in (grundskalans koordinater).
//   node tools/rapport-prov.mjs [prov …]   (utan namn: alla)
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { startServer } from './serve.mjs';

const PORT = 7000 + (process.pid % 500), UT = path.resolve('work/rapport-prov');
fs.mkdirSync(UT, { recursive: true });
const SIZES = { s390: [390, 844, 3], s430: [430, 932, 3], se: [375, 667, 2] };
const fel = [];
const ok = (v, msg) => { console.log((v ? '  ✓ ' : '  ✗ ') + msg); if (!v) fel.push(msg); };

const ATTRAPP = `window.__hits=[];`;
async function oppna(browser, sz, saveObj, extra = '') {
  const [w, h, d] = SIZES[sz];
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: d, isMobile: true, hasTouch: true });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => fel.push(`${sz}: ${e.message}`));
  await page.addInitScript(([s]) => { localStorage.clear(); if (s) localStorage.setItem('raingutter.save', s); localStorage.setItem('raingutter.notis', JSON.stringify({ asked: 1 })); }, [saveObj ? JSON.stringify(saveObj) : null]);
  await page.goto(`http://127.0.0.1:${PORT}/index.html?safe=1&las=1${extra.includes('lang=') ? '' : '&lang=sv'}${extra}`);
  await page.waitForFunction(() => window.__gh?.ready, null, { timeout: 30000 });
  // tryckytorna i grundskalan: lägg på en mätare runt ui.hit
  await page.evaluate(() => {
    const ui = window.__gh.ui, oh = ui.hit.bind(ui), ob = ui.begin.bind(ui);
    ui.begin = () => { window.__hits = window.__hitsNy || []; window.__hitsNy = []; ob(); };
    ui.hit = (x, y, w, h, f, o) => { const k = ui.xf?.k || 1, dx = ui.xf?.dx || 0; window.__hitsNy.push({ x: x * k + dx, y: y * k, w: w * k, h: h * k, sw: w, sh: h, S: ui.S, W: ui.W }); return oh(x, y, w, h, f, o); };
  });
  await page.waitForTimeout(300);
  return { page, ctx };
}
const vanta = (page, ms) => page.waitForTimeout(ms);
// tryck på en punkt i grundskalans koordinater
async function tryck(page, gx, gy) {
  const [sx, sy] = await page.evaluate(([x, y]) => { const ui = window.__gh.ui, d = window.devicePixelRatio, cw = Math.round(window.innerWidth * d), OX = Math.floor((cw - ui.W * ui.S) / 2); return [(x * ui.S + OX) / d, (y * ui.S) / d]; }, [gx, gy]);
  await page.touchscreen.tap(sx, sy);
  await vanta(page, 250);
}
const hits = (page) => page.evaluate(() => window.__hits);
async function tryckHit(page, pred, namn) {
  const hs = await hits(page); const r = hs.find(new Function('r', 'return ' + pred));
  if (!r) { ok(false, `hittar ingen tryckyta: ${namn}`); return null; }
  await tryck(page, r.x + r.w / 2, r.y + r.h / 2); return r;
}
const bild = (page, namn) => page.screenshot({ path: path.join(UT, namn + '.jpg'), type: 'jpeg', quality: 70, scale: 'css' });
const test = (page) => page.evaluate(() => window.__gh.G.scene?._test?.() || null);
const scen = (page) => page.evaluate(() => ({ scene: window.__gh.G.sceneName, menu: window.__gh.G.menus.open, S: window.__gh.ui.S }));

const PROV = {
  // u1: taket i större skala, tryck på bitarna och knapparna, guiden på tak 1
  async u1(browser) {
    for (const sz of Object.keys(SIZES)) {
      console.log(`u1 ${sz}`);
      const { page, ctx } = await oppna(browser, sz, null);
      await page.evaluate(() => window.__gh.G.goto('play', { room: 'k1', index: 0 }));
      await vanta(page, 500);
      const S = await page.evaluate(() => ({ base: window.__gh.ui.S, hs: window.__hits.filter((h) => h.S !== window.__gh.ui.S).length }));
      await bild(page, `u1-${sz}-1`);
      const t0 = await test(page);
      ok(t0?.tutAt === 'piece', `${sz}: guiden pekar på rännan (${t0?.tutAt})`);
      const [x, y] = t0.xy[0];
      await tryck(page, x + 3, y + 3);
      const t1 = await test(page);
      ok(t1.tutAt === 'rain', `${sz}: tryck på rännan går vidare (${t1.tutAt})`);
      const sl = await tryckHit(page, 'r.sh === 28 && r.sw > 100', 'Släpp regnet');
      await vanta(page, 400);
      const t2 = await test(page);
      ok(t2.phase === 'rain', `${sz}: Släpp regnet startar skuren (${t2.phase})`);
      await bild(page, `u1-${sz}-2`);
      await vanta(page, 4500);
      const sc = await scen(page);
      ok(sc.menu === 'win', `${sz}: Taket räddat! (${sc.menu})`);
      ok(S.hs > 0 || sz === 'se' /* provet lägger på en notch som SE saknar */, `${sz}: scenen ritas i större skala (grund S=${S.base}, scenens ytor ${S.hs})`);
      await bild(page, `u1-${sz}-3`);
      await ctx.close();
    }
  },
};

// m1: steg 3 ligger över knappraden, och guiden räknas klar utan tryck på bubblan
PROV.m1 = async (browser) => {
  for (const sz of ['s390', 's430']) {
    console.log(`m1 ${sz}`);
    const { page, ctx } = await oppna(browser, sz, null);
    await page.evaluate(() => window.__gh.G.goto('play', { room: 'k1', index: 0 }));
    await vanta(page, 500);
    const t0 = await test(page); await tryck(page, t0.xy[0][0] + 3, t0.xy[0][1] + 3);
    await tryckHit(page, 'r.sh === 28 && r.sw > 100', 'Släpp regnet');
    await vanta(page, 900);
    await bild(page, `m1-${sz}-regn`);
    await vanta(page, 4200);
    const g = await page.evaluate(() => ({ guide: window.__gh.save.tut.guide, sent: !!window.__gh.save.sent?.intro_klar, menu: window.__gh.G.menus.open }));
    ok(g.menu === 'win', `${sz}: vinstrutan kom (${g.menu})`);
    ok(g.guide === 1 && g.sent, `${sz}: guiden räknas klar utan tryck på bubblan (guide=${g.guide}, intro_klar=${g.sent})`);
    await ctx.close();
  }
};

// spelare som kommit en bit (guiden klar), för prov på senare tak
const MITT = { v: 1, stars: { k1: [3, 3] }, tries: {}, hints: 3, seeds: 120, plots: [], unlocked: ['sunflower'], daily: {}, days: [], tut: { guide: 1, regn: 8, leafL: 1, hatch: 1, spout: 1, can: 1 }, wins: 2, cur: null, offered: {}, sent: {} };
// a1 + a2 + m7: molnet efter vinsten, dropparna i blomningen, låst bit efter tipset
PROV.a1 = async (browser) => {
  const { page, ctx } = await oppna(browser, 's390', MITT);
  await page.evaluate(() => window.__gh.G.goto('play', { room: 'k2', index: 2 }));
  await vanta(page, 500);
  await tryckHit(page, 'r.sw === 28 && r.x > 150', 'Tips');
  await vanta(page, 2800);
  await bild(page, 'm7-last');
  const lockt = await page.evaluate(() => window.__gh.save.hints);
  ok(lockt === 2, `tipset användes (tips kvar ${lockt})`);
  await page.evaluate(() => window.__gh.G.scene.solve());
  await tryckHit(page, 'r.sh === 28 && r.sw > 100', 'Släpp regnet');
  // vänta tills blomningen börjar
  for (let i = 0; i < 80; i++) { const p = (await test(page)).phase; if (p === 'bloom') break; await vanta(page, 100); }
  await vanta(page, 150); await bild(page, 'a2-bloom-1');
  await vanta(page, 400); await bild(page, 'a2-bloom-2');
  await vanta(page, 2000);
  const sc = await scen(page);
  ok(sc.menu === 'win', `vinstrutan (${sc.menu})`);
  await bild(page, 'a1-vinst');
  await ctx.close();
};

// m4: bladguiden går vidare först när ett blad vrids; m6: torra krukor och förlustrutan
PROV.m4 = async (browser) => {
  const sv = JSON.parse(JSON.stringify(MITT)); delete sv.tut.leafL;
  const { page, ctx } = await oppna(browser, 's390', sv);
  await page.evaluate(() => window.__gh.G.goto('play', { room: 'k2', index: 0 }));
  await vanta(page, 600);
  await bild(page, 'm4-blad');
  const t0 = await test(page);
  ok(t0.tutAt === 'piece:leafL', `bladguiden visas (${t0.tutAt})`);
  const typer = await page.evaluate(() => window.__gh.G.scene.P.pieces.map((p) => p.t));
  const iG = typer.findIndex((x) => x === 'gutter'), iL = typer.findIndex((x) => x === 'leafL' || x === 'leafR');
  await tryck(page, 100, 60);
  ok((await test(page)).tutAt === 'piece:leafL', 'tryck i himlen går inte vidare');
  if (iG >= 0) { await tryck(page, t0.xy[iG][0], t0.xy[iG][1]); ok((await test(page)).tutAt === 'piece:leafL', 'tryck på en ränna går inte vidare'); }
  await tryck(page, t0.xy[iL][0], t0.xy[iL][1]);
  const t1 = await test(page);
  ok(!t1.tut || t1.tutAt !== 'piece:leafL', `tryck på bladet går vidare (${t1.tutAt})`);
  await ctx.close();
};
PROV.m6 = async (browser) => {
  const { page, ctx } = await oppna(browser, 's390', MITT);
  await page.evaluate(() => window.__gh.G.goto('play', { room: 'k1', index: 3 }));
  await vanta(page, 500);
  await tryckHit(page, 'r.sh === 28 && r.sw > 100', 'Släpp regnet');
  for (let i = 0; i < 120; i++) { const p = (await test(page)).phase; if (p === 'fail' || p === 'bloom') break; await vanta(page, 100); }
  await vanta(page, 300); await bild(page, 'm6-blink');
  await vanta(page, 1800);
  const sc = await scen(page);
  ok(sc.menu === 'lose', `Nästan! (${sc.menu})`);
  await bild(page, 'm6-nastan');
  await ctx.close();
};

// u3 + m2 + m3 + u4: vinstrutan leder till växthuset, och guiden där går vidare på riktiga tryck
PROV.vx = async (browser) => {
  for (const sz of ['s390', 's430']) {
    console.log(`vx ${sz}`);
    const { page, ctx } = await oppna(browser, sz, null);
    await page.evaluate(() => window.__gh.G.goto('play', { room: 'k1', index: 0 }));
    await vanta(page, 500);
    const t0 = await test(page); await tryck(page, t0.xy[0][0] + 3, t0.xy[0][1] + 3);
    await tryckHit(page, 'r.sh === 28 && r.sw > 100', 'Släpp regnet');
    await vanta(page, 5200);
    await bild(page, `vx-${sz}-vinst`);
    ok((await scen(page)).menu === 'win', `${sz}: vinstrutan`);
    await tryckHit(page, 'r.h === 28 && r.w > 120', 'Du har frön!');
    await vanta(page, 500);
    const s1 = await scen(page);
    ok(s1.scene === 'house', `${sz}: knappen leder till växthuset (${s1.scene})`);
    await bild(page, `vx-${sz}-guide1`);
    const g = () => page.evaluate(() => ({ v: window.__gh.save.tut.vaxthus, plots: window.__gh.save.plots.filter(Boolean).length }));
    // steg 1: tryck i rummet (inte på solrosen) går inte vidare – sedan solrosens fack (första facket)
    const hs = await hits(page);
    const fack = hs.filter((r) => r.sh === 36).sort((a, b) => a.x - b.x);
    await tryck(page, fack[0].x + fack[0].w / 2, fack[0].y + fack[0].h / 2);
    await bild(page, `vx-${sz}-guide2`);
    // steg 2: en tom låda
    const lador = (await hits(page)).filter((r) => r.sh === 52);
    await tryck(page, lador[0].x + lador[0].w / 2, lador[0].y + lador[0].h / 2 + 10);
    const g2 = await g();
    ok(g2.plots === 1, `${sz}: lådan planterades (${g2.plots})`);
    await bild(page, `vx-${sz}-guide3`);
    await tryck(page, 100, 200);
    const g3 = await g();
    ok(g3.v === 1, `${sz}: guiden klar efter tre steg (${g3.v})`);
    await ctx.close();
  }
};

// u2: startskärmen med text under knapparna, svitens låga och Julskurarna under logotypen
PROV.u2 = async (browser) => {
  for (const [sz, lang] of [['s390', 'sv'], ['s430', 'sv'], ['s390', 'de'], ['s390', 'ar']]) {
    const { page, ctx } = await oppna(browser, sz, MITT, `&lang=${lang}`);
    await page.evaluate(() => window.__gh.G.goto('start'));
    await vanta(page, 600);
    await bild(page, `u2-${sz}-${lang}`);
    if (lang === 'sv') {
      // texten «Växthus» under andra knappen: en tryckyta 10 hög under ikonerna
      const r = (await hits(page)).filter((h) => h.sh === 10).sort((a, b) => a.x - b.x)[1];
      await tryck(page, r.x + r.w / 2, r.y + r.h / 2);
      ok((await scen(page)).scene === 'house', `${sz}: texten Växthus öppnar växthuset`);
    }
    await ctx.close();
  }
};

// u5: krysset innanför kanten, språklistan, vänkodens tangenter, Regnrockens pris (mått från tryckytorna)
PROV.u5 = async (browser) => {
  for (const sz of ['s390', 's430']) {
    const { page, ctx } = await oppna(browser, sz, MITT);
    const pt = await page.evaluate(() => 390 / window.innerWidth * 0 + window.innerWidth / window.__gh.ui.W);   // punkter per bildpunkt
    for (const m of ['settings', 'sprak', 'shop', 'gift']) {
      await page.evaluate((m) => { window.__gh.G.goto('start'); window.__gh.G.menus.show(m); }, m);
      await vanta(page, 500);
      const W = await page.evaluate(() => window.__gh.ui.W);
      const hs = await hits(page);
      const ut = hs.filter((r) => r.x < 0 || r.x + r.w > W);
      ok(!ut.length, `${sz} ${m}: inga tryckytor utanför skärmen (${ut.length})`);
      if (m === 'sprak') { const rad = hs.filter((r) => r.sh === 27); ok(rad.every((r) => r.h * pt >= 43), `${sz}: språkraderna ${Math.round(rad[0].h * pt)} pt`); }
      await bild(page, `u5-${sz}-${m}`);
    }
    await page.evaluate(() => { window.__gh.G.goto('start'); window.__gh.G.menus.show('friends'); window.__gh.G.menus._.fr.adding = true; });
    await vanta(page, 500);
    const k = (await hits(page)).filter((r) => r.sh === 28 && r.sw < 50 && r.sw >= 26);
    ok(k.length >= 30 && k.every((r) => r.w * pt >= 44 && r.h * pt >= 44), `${sz}: vänkodens tangenter ${k.length} st, ${Math.round(k[0]?.w * pt)}×${Math.round(k[0]?.h * pt)} pt`);
    await bild(page, `u5-${sz}-vankod`);
    await ctx.close();
  }
};

// m5: dagens skur är låst för nya spelare tills tak 5
PROV.m5 = async (browser) => {
  const { page, ctx } = await oppna(browser, 's390', null);
  await page.evaluate(() => window.__gh.G.goto('start'));
  await vanta(page, 500);
  await bild(page, 'm5-ny');
  const r = (await hits(page)).filter((h) => h.sw > 120 && h.sh < 32).sort((a, b) => b.y - a.y)[0];
  await tryck(page, r.x + r.w / 2, r.y + r.h / 2);
  const sc5 = await scen(page); ok(sc5.scene === 'start', `ny spelare: dagens skur öppnas inte (${sc5.scene}, ${JSON.stringify(r)})`);
  await ctx.close();
};

// p3: var butiken öppnas och vilka erbjudanden som syns
PROV.p3 = async (browser) => {
  const sv = JSON.parse(JSON.stringify(MITT)); sv.stars = { k1: Array(12).fill(3) };
  const { page, ctx } = await oppna(browser, 's390', sv);
  await page.evaluate(() => { window.__st8 = []; window.stats8 = { h: (n) => window.__st8.push(n), start() {}, butik: (pl) => window.__st8.push('butik_oppnad:' + pl) }; });
  const tl = await page.evaluate(() => { const g = window.__gh; return g.G.menus && (window.__ts = 1); });
  await page.evaluate(() => { window.__gh.G.goto('play', { room: 'k1', index: 3 }); window.__gh.G.menus.show('lose', { tries: 4, key: 'k1:3', pots: [1], need: [6], kinds: ['rose'], spec: { room: 'k1', index: 3 } }); });
  await vanta(page, 500);
  await bild(page, 'p3-forlust');
  await tryckHit(page, 'r.sh === 28 && r.sw === 54', 'Regnrockens pris');
  await vanta(page, 300);
  const st = await page.evaluate(() => window.__st8);
  ok(st.some((n) => n.startsWith('erbjudande_visat:raincoat')) && st.includes('butik_oppnad:forlust'), `händelser: ${st.join(', ')}`);
  await ctx.close();
};

// p4: 0 tips → «+» på knappen och Regnrocken från tak 6
PROV.p4 = async (browser) => {
  const sv = JSON.parse(JSON.stringify(MITT)); sv.stars = { k1: Array(5).fill(3) }; sv.hints = 0;
  const { page, ctx } = await oppna(browser, 's390', sv);
  await page.evaluate(() => window.__gh.G.goto('play', { room: 'k1', index: 5 }));
  await vanta(page, 500);
  await bild(page, 'p4-plus');
  await tryckHit(page, 'r.sw === 28 && r.x > 150', 'Tips');
  await vanta(page, 400);
  ok((await scen(page)).menu === 'nohints', 'tipsknappen öppnar Tipsen är slut');
  await bild(page, 'p4-slut');
  await tryckHit(page, 'r.sh === 28 && r.sw > 140', 'Regnrock: 10 tips');
  await vanta(page, 300);
  ok((await scen(page)).menu === 'shop', 'Regnrocken öppnar butiken');
  await ctx.close();
};

// p5: tre stjärnor i Luckhusen → Stormkvarteret med ett gratis tak
PROV.p5 = async (browser) => {
  const sv = JSON.parse(JSON.stringify(MITT)); sv.stars = { k1: Array(15).fill(3), k2: Array(15).fill(3), k3: [3, 3, 3, 3, 3] }; sv.wins = 40; sv.opened = { k1: 1, k2: 1, k3: 1, k4: 1 };
  const { page, ctx } = await oppna(browser, 's390', sv);
  await page.evaluate(() => window.__gh.G.goto('play', { room: 'k3', index: 5 }));
  await vanta(page, 500);
  await page.evaluate(() => window.__gh.G.scene.solve());
  await tryckHit(page, 'r.sh === 28 && r.sw > 100', 'Släpp regnet');
  for (let i = 0; i < 100; i++) { if ((await scen(page)).menu === 'win') break; await vanta(page, 100); }
  await vanta(page, 800);
  { const hs = await hits(page), s0 = Math.min(...hs.map((h) => h.S)); const r = hs.filter((h) => h.S === s0 && h.sh === 28 && h.sw > 100).sort((a, b) => b.y - a.y)[0]; await tryck(page, r.x + r.w / 2, r.y + r.h / 2); }
  await vanta(page, 500);
  const m = await page.evaluate(() => ({ menu: window.__gh.G.menus.open, title: window.__gh.G.menus._.arg?.title }));
  ok(m.menu === 'reward' && /svåra/.test(m.title || ''), `erbjudandet efter vinsten (${m.menu}: ${m.title})`);
  await bild(page, 'p5-erbjudande');
  await tryckHit(page, 'r.sh === 28 && r.sw > 50 && r.sw < 100 && r.x > 110', 'Prova gratis');
  await vanta(page, 500);
  const sp = await page.evaluate(() => window.__gh.G.scene?.spec);
  ok(sp?.room === 'storm' && sp.index === 0, `Prova gratis startar Stormkvarterets första tak (${JSON.stringify(sp)})`);
  await bild(page, 'p5-storm');
  await ctx.close();
};

// a3–a6: bilder mitt i rörelserna (pausad klocka i sidan: requestAnimationFrame körs, så korta väntor)
// s4: Drizzlewick blommar – takträdgårdarna slår ut per kvarter, ett klart kvarter blommar helt
PROV.s4 = async (browser) => {
  const sv = JSON.parse(JSON.stringify(MITT)); sv.stars = { k1: Array(15).fill(3), k2: [3, 3, 3, 3, 3, 3, 3] }; sv.wins = 22; sv.opened = { k1: 1, k2: 1 }; sv.tut.vaxthus = 1;
  const { page, ctx } = await oppna(browser, 's390', sv);
  await page.evaluate(() => window.__gh.G.goto('start'));
  const n = await page.evaluate(async () => { const m = await import('./js/scenes.js'); return { k1: m.blomAntal('k1', 6), k2: m.blomAntal('k2', 6), k3: m.blomAntal('k3', 6) }; });
  ok(n.k1 === 6 && n.k2 === 3 && n.k3 === 0, `kvarteren blommar: Kopparbacken klar = alla 6, Bladgränd 7/15 = 3, Luckhusen 0 (${JSON.stringify(n)})`);
  await vanta(page, 1100);
  await bild(page, 's4-blommar-ut');
  await vanta(page, 2600);
  await bild(page, 's4-klart');
  const b = await page.evaluate(() => window.__gh.save.blom);
  ok(b && b.k1 === 6 && b.k2 === 3, `sparar vad spelaren har sett blomma (${JSON.stringify(b)})`);
  await ctx.close();
  const ny = JSON.parse(JSON.stringify(MITT)); ny.stars = {}; ny.tut.vaxthus = 1;
  const o2 = await oppna(browser, 's390', ny);
  await o2.page.evaluate(() => window.__gh.G.goto('start'));
  await vanta(o2.page, 800);
  await bild(o2.page, 's4-ny-spelare');
  await o2.ctx.close();
};
// s6: veckans storm – knappen bredvid dagens skur efter 15 tak, rutan, taket och vinsten
PROV.s6 = async (browser) => {
  for (const sz of ['s390', 'se']) {
    const sv = JSON.parse(JSON.stringify(MITT)); sv.stars = { k1: Array(15).fill(3), k2: [3, 3] }; sv.wins = 17; sv.opened = { k1: 1, k2: 1 }; sv.tut.vaxthus = 1;
    const { page, ctx } = await oppna(browser, sz, sv);
    await page.evaluate(() => window.__gh.G.goto('start'));
    await vanta(page, 600);
    await bild(page, `s6-start-${sz}`);
    const r = await tryckHit(page, 'r.sw >= 50 && r.sw <= 70 && r.sh >= 26 && r.sh <= 28 && r.x > 120 && r.y > 120', 'Vecka-knappen');
    await vanta(page, 500);
    const m = await page.evaluate(() => window.__gh.G.menus.open);
    ok(m === 'vecka', `${sz}: Vecka-knappen öppnar rutan Veckans storm (${m}, knappen ${r && r.sw}×${r && r.sh})`);
    await bild(page, `s6-ruta-${sz}`);
    if (sz !== 's390') { await ctx.close(); continue; }
    { const hs = await hits(page), s0 = Math.min(...hs.map((h) => h.S)); const b = hs.filter((h) => h.S === s0 && h.sw > 100 && h.sh >= 24 && h.sh <= 28).pop(); if (b) await tryck(page, b.x + b.w / 2, b.y + b.h / 2); else ok(false, 'hittar ingen tryckyta: Spela'); }
    await vanta(page, 600);
    const sp = await page.evaluate(() => window.__gh.G.scene?.spec);
    ok(sp && sp.vecka >= 0, `Spela startar veckans tak (${JSON.stringify(sp)})`);
    await bild(page, 's6-taket');
    const f0 = await page.evaluate(() => window.__gh.save.seeds);
    await page.evaluate(() => window.__gh.G.scene.solve());
    await page.evaluate(() => window.__gh.G.scene.release());
    for (let i = 0; i < 150; i++) { if ((await scen(page)).menu === 'win') break; await vanta(page, 100); }
    await vanta(page, 900);
    await bild(page, 's6-vinst');
    const v = await page.evaluate(() => ({ v: window.__gh.save.vecka, f: window.__gh.save.seeds }));
    const k = Object.keys(v.v || {})[0];
    ok(k && v.v[k].stars === 3 && v.f - f0 >= 60, `vinsten sparas för veckan och ger frön (${JSON.stringify(v.v)}, +${v.f - f0})`);
    await ctx.close();
  }
};
// s1: Pumphuset – femte kvarteret öppnas vid 130 stjärnor, pumpguiden går vidare på tryck, röret och vinsten
PROV.s1 = async (browser) => {
  for (const sz of ['s390', 'se']) {
    // 129 stjärnor; tre till på Luckhusens tak 14 öppnar Pumphuset (130)
    const sv = JSON.parse(JSON.stringify(MITT)); sv.stars = { k1: Array(15).fill(3), k2: Array(15).fill(3), k3: Array(13).fill(3) }; sv.wins = 43;
    sv.opened = { k1: 1, k2: 1, k3: 1, k4: 1, storm: 1 }; sv.offered = { storm: 1 }; sv.tut.vaxthus = 1;
    const { page, ctx } = await oppna(browser, sz, sv);
    const fore = await page.evaluate(async () => (await import('./js/scenes.js')).kvOpen({ need: 130 }));
    await page.evaluate(() => window.__gh.G.goto('play', { room: 'k3', index: 13 }));
    await vanta(page, 500);
    await page.evaluate(() => { window.__gh.G.scene.solve(); window.__gh.G.scene.release(); });
    for (let i = 0; i < 150; i++) { if ((await scen(page)).menu === 'win') break; await vanta(page, 100); }
    await vanta(page, 1500);
    const nytt = await page.evaluate(() => ({ m: window.__gh.G.menus.open, o: window.__gh.save.opened?.k5 }));
    ok(!fore && nytt.o === 1, `${sz}: Pumphuset öppnas när stjärnorna når 130 (låst före: ${!fore}, rutan ${nytt.m})`);
    await bild(page, `s1-nytt-${sz}`);
    await page.evaluate(() => { for (let i = 0; i < 6 && window.__gh.G.menus.open; i++) window.__gh.G.menus.hide(); window.__gh.G.goto('map', 'k5'); });
    await vanta(page, 800);
    await bild(page, `s1-karta-${sz}`);
    const noder = await page.evaluate(() => window.__hits.filter((h) => h.sw === 28 && h.sh === 34).length);
    ok(noder === 15, `${sz}: kartan visar 15 tak (${noder})`);
    await page.evaluate(() => window.__gh.G.goto('play', { room: 'k5', index: 0 }));
    await vanta(page, 700);
    const t0 = await test(page);
    ok(t0?.tutAt === 'piece:pump', `${sz}: pumpguiden visas (${t0?.tutAt})`);
    await bild(page, `s1-guide-${sz}`);
    const typer = await page.evaluate(() => window.__gh.G.scene.P.pieces.map((p) => p.t));
    const iP = typer.indexOf('pump');
    ok(iP >= 0, `${sz}: taket har en pump (${typer.join(',')})`);
    if (iP >= 0) { await tryck(page, t0.xy[iP][0], t0.xy[iP][1]); const t1 = await test(page); ok(t1.tutAt !== 'piece:pump', `${sz}: tryck på pumpen går vidare (${t1.tutAt})`); }
    if (sz === 's390') {
      await page.evaluate(() => window.__gh.G.scene.solve());
      await vanta(page, 300);
      await bild(page, 's1-lost');
      await page.evaluate(() => window.__gh.G.scene.release());
      await vanta(page, 1600); await bild(page, 's1-regn');
      for (let i = 0; i < 200; i++) { if ((await scen(page)).menu === 'win') break; await vanta(page, 100); }
      const sc = await scen(page);
      ok(sc.menu === 'win', `lösningen med pumpen räddar taket (${sc.menu})`);
      await bild(page, 's1-vinst');
    }
    await ctx.close();
  }
};
// s5: Frostkvarteret och Ångbacken – kartorna, guiderna (tryck på kaminen/pannan), isen smälter, ångan stiger, vinsten
PROV.s5 = async (browser) => {
  for (const [kv, ty, need] of [['k6', 'heater', 170], ['k7', 'kettle', 210]]) {
    const sv = JSON.parse(JSON.stringify(MITT)); sv.stars = { k1: Array(15).fill(3), k2: Array(15).fill(3), k3: Array(15).fill(3), k4: Array(15).fill(3), k5: Array(15).fill(3) };
    sv.wins = 75; sv.opened = { k1: 1, k2: 1, k3: 1, k4: 1, k5: 1, k6: 1, k7: 1, storm: 1 }; sv.offered = { storm: 1 }; sv.tut.vaxthus = 1; sv.tut.pump = 1;
    const { page, ctx } = await oppna(browser, 's390', sv);
    const oppen = await page.evaluate(async (n) => (await import('./js/scenes.js')).kvOpen({ need: n }), need);
    ok(oppen, `${kv}: öppet med 225 stjärnor (kräver ${need})`);
    await page.evaluate((k) => window.__gh.G.goto('map', k), kv);
    await vanta(page, 800);
    await bild(page, `s5-karta-${kv}`);
    await page.evaluate((k) => window.__gh.G.goto('play', { room: k, index: 0 }), kv);
    await vanta(page, 700);
    const t0 = await test(page);
    ok(t0?.tutAt === 'piece:' + ty, `${kv}: guiden för ${ty} visas (${t0?.tutAt})`);
    await bild(page, `s5-guide-${kv}`);
    const typer = await page.evaluate(() => window.__gh.G.scene.P.pieces.map((p) => p.t));
    const iT = typer.indexOf(ty);
    if (iT >= 0) { await tryck(page, t0.xy[iT][0], t0.xy[iT][1]); const t1 = await test(page); ok(t1.tutAt !== 'piece:' + ty, `${kv}: tryck på ${ty} går vidare (${t1.tutAt})`); }
    else ok(false, `${kv}: taket saknar ${ty} (${typer.join(',')})`);
    await page.evaluate(() => window.__gh.G.scene.solve());
    await vanta(page, 500);
    await bild(page, `s5-lost-${kv}`);
    await page.evaluate(() => window.__gh.G.scene.release());
    let anga = 0;
    for (let i = 0; i < 220; i++) {
      const r = await page.evaluate(() => ({ m: window.__gh.G.menus.open, st: window.__gh.G.scene._test?.()?.steam || 0 }));
      if (r.st > anga) { anga = r.st; if (anga >= 2 && kv === 'k7') await bild(page, 's5-anga'); }
      if (r.m === 'win') break; await vanta(page, 100);
    }
    if (kv === 'k7') ok(anga > 0, `ångan stiger ur pannan (${anga} puffar samtidigt)`);
    const sc = await scen(page);
    ok(sc.menu === 'win', `${kv}: lösningen räddar taket (${sc.menu})`);
    await ctx.close();
  }
};
// s7: bygg ett eget tak med riktiga tryck, prova det, dela koden, och en vän spelar koden (inklistrad och som länk)
PROV.s7 = async (browser) => {
  const sv = JSON.parse(JSON.stringify(MITT)); sv.stars = { k1: Array(12).fill(3) }; sv.wins = 12; sv.tut.vaxthus = 1;
  const { page, ctx } = await oppna(browser, 's390', sv);
  await page.evaluate(() => window.__gh.G.goto('start'));
  await vanta(page, 700);
  await bild(page, 's7-start');
  // de runda knapparna: Bygg är den sjätte
  const runda = (await hits(page)).filter((h) => h.sw === 28 && h.sh === 28 && h.y > 300).sort((a, b) => a.x - b.x);
  ok(runda.length === 7, `startskärmen har 7 runda knappar med Bygg (${runda.length})`);
  if (runda[5]) await tryck(page, runda[5].x + 14, runda[5].y + 14);
  await vanta(page, 400);
  ok((await scen(page)).menu === 'egen', `Bygg öppnar Egna tak (${(await scen(page)).menu})`);
  await bild(page, 's7-meny');
  const menyKnapp = async (pg, fran, namn) => { const hs = (await hits(pg)).filter((h) => h.sw > 150 && h.sh >= 26 && h.sh <= 32); const r = hs[hs.length - fran]; if (!r) { ok(false, 'hittar ingen tryckyta: ' + namn); return; } await tryck(pg, r.x + r.w / 2, r.y + r.h / 2); };
  await menyKnapp(page, 2, 'Bygg ett tak');
  await vanta(page, 600);
  let t0 = await test(page);
  ok(t0?.phase === 'edit', `byggläget öppnas (${t0?.phase})`);
  const cell = async (tx, ty) => { const q = await test(page); await tryck(page, (q.bx + tx * 16 + 8) * q.k + q.dx, (q.by + ty * 16 + 8) * q.k); };
  const verktyg = async (i) => { const vs = (await hits(page)).filter((h) => h.sw === 30).sort((a, b) => a.y - b.y || a.x - b.x); await tryck(page, vs[i].x + 15, vs[i].y + 13); };
  // verktygen utan andra kvarter: moln, ränna, mur, kruka, sudda
  await verktyg(1); await cell(3, 5); await cell(3, 5); await cell(4, 5);
  await verktyg(3); await cell(2, 12); await cell(5, 12);
  await verktyg(4); await cell(3, 12);
  await bild(page, 's7-bygget');
  const m = await page.evaluate(() => window.__gh.G.scene.spec.egen.L.m);
  ok(m[5].slice(2, 6) === '.rR.' && m[12].slice(0, 7) === '..1..1.', `taket byggs med tryck (${m[5]} / ${m[12]})`);
  await tryckHit(page, 'r.sh >= 26 && r.sh <= 32 && r.sw > 100', 'Prova taket');
  for (let i = 0; i < 60; i++) { if ((await page.evaluate(() => window.__gh.G.scene?.spec?.egen?.mine))) break; await vanta(page, 100); }
  const k = await page.evaluate(() => window.__gh.G.scene?.spec?.egen?.kod);
  ok(/^T[0-9A-Za-z]+-[0-9A-Z]+$/.test(k || ''), `Prova taket bevisar det och ger en kod (${k})`);
  await bild(page, 's7-prova');
  await page.evaluate(() => { window.__gh.G.scene.solve(); window.__gh.G.scene.release(); });
  for (let i = 0; i < 150; i++) { if ((await scen(page)).menu === 'egenvinst') break; await vanta(page, 100); }
  await vanta(page, 500);
  ok((await scen(page)).menu === 'egenvinst', `vinsten visar rutan för mitt tak (${(await scen(page)).menu})`);
  await bild(page, 's7-vinst');
  { const hs = (await hits(page)).filter((h) => h.sw > 150 && h.sh >= 22 && h.sh <= 30); const r = hs[hs.length - 3]; if (r) await tryck(page, r.x + r.w / 2, r.y + r.h / 2); else ok(false, 'hittar ingen tryckyta: Dela koden'); }
  await vanta(page, 400);
  const delat = await page.evaluate(() => window.__gh.shared || '');
  ok(delat.includes(k), `delningen har koden (${delat.slice(0, 90)})`);
  const stj = await page.evaluate(() => JSON.stringify(window.__gh.save.stars));
  ok(stj === JSON.stringify({ k1: Array(12).fill(3) }), 'eget tak ändrar inte stjärnorna i kartan');
  await ctx.close();
  // vännen: klistrar in hela meddelandet
  for (const via of ['kod', 'lank']) {
    const o = await oppna(browser, 's390', sv, via === 'lank' ? `&lank=tak/${k}` : '');
    o.page.on('dialog', (d) => d.accept(delat));
    if (via === 'kod') {
      await o.page.evaluate(() => window.__gh.G.menus.show('egen'));
      await vanta(o.page, 400);
      await menyKnapp(o.page, 1, 'Spela en väns kod');
    }
    await vanta(o.page, 1500);
    const e = await o.page.evaluate(() => { const s = window.__gh.G.scene?.spec?.egen; return s ? { mine: !!s.mine, kod: s.kod } : null; });
    ok(e && !e.mine && e.kod === k, `${via}: vännens tak öppnas (${JSON.stringify(e)})`);
    if (via === 'kod') await bild(o.page, 's7-van');
    const q = await test(o.page);
    for (const [x, y] of q.xy) await tryck(o.page, x, y);   // startläget Rr → lösningen rR
    await tryckHit(o.page, 'r.sh === 28 && r.sw > 100', 'Släpp regnet');
    for (let i = 0; i < 150; i++) { if ((await scen(o.page)).menu === 'egenvinst') break; await vanta(o.page, 100); }
    ok((await scen(o.page)).menu === 'egenvinst', `${via}: vännen räddar taket (${(await scen(o.page)).menu})`);
    if (via === 'kod') await bild(o.page, 's7-van-vinst');
    await o.ctx.close();
  }
};
// s3: grannarnas beställningar i växthuset
PROV.s3 = async (browser) => {
  for (const sz of ['s390', 'se']) {
    const sv = JSON.parse(JSON.stringify(MITT)); sv.tut.vaxthus = 1; sv.harvests = 2; sv.unlocked = ['sunflower', 'tomato']; sv.seeds = 300;
    const { page, ctx } = await oppna(browser, sz, sv);
    await page.evaluate(() => window.__gh.G.goto('house'));
    await vanta(page, 600);
    const o = await page.evaluate(() => window.__gh.save.order);
    ok(o && o.sort === 'tomato' && o.n === 2 && o.fatt === 0, `${sz}: en granne beställer (${JSON.stringify(o)})`);
    await bild(page, `s3-bestallning-${sz}`);
    await page.evaluate(async () => { const m = await import('./js/house.js'); m.plant(0, 'tomato', Date.now() - 3 * 3600e3); m.plant(1, 'tomato', Date.now() - 3 * 3600e3); m.plant(2, 'sunflower', Date.now() - 3 * 3600e3); m.harvest(2); m.harvest(0); m.harvest(1); });
    await vanta(page, 400);
    const o2 = await page.evaluate(() => window.__gh.save.order);
    ok(o2 && o2.fatt === 2, `${sz}: två tomater räknas av, solrosen inte (${JSON.stringify(o2)})`);
    await bild(page, `s3-klar-${sz}`);
    const f0 = await page.evaluate(() => ({ s: window.__gh.save.seeds, h: window.__gh.save.hints }));
    await tryckHit(page, 'r.sw === 56 && r.sh >= 22 && r.sh <= 28', 'Lämna');
    await vanta(page, 400);
    const f1 = await page.evaluate(() => ({ s: window.__gh.save.seeds, h: window.__gh.save.hints, o: window.__gh.save.order, nx: window.__gh.save.orderNext }));
    ok(f1.s - f0.s === 104 && f1.h - f0.h === 1 && !f1.o && f1.nx > Date.now(), `${sz}: Lämna ger 104 frön och 1 tips, nästa granne om två timmar (+${f1.s - f0.s} frön, +${f1.h - f0.h} tips)`);
    await vanta(page, 600);
    await bild(page, `s3-lamnad-${sz}`);
    await ctx.close();
  }
};
// p6: Wrens garderob – tre rockar i butiken, byte av rock, Wren i växthuset med den nya rocken
PROV.p6 = async (browser) => {
  const sv = JSON.parse(JSON.stringify(MITT)); sv.tut.vaxthus = 1;
  const { page, ctx } = await oppna(browser, 's390', sv, '&lang=sv');
  await page.evaluate(() => { window.__gh.G.goto('start'); window.__gh.G.menus.show('shop', 'coats'); });
  await vanta(page, 700);
  await bild(page, 'p6-butik');
  // köpet gjort (samma modul som spelet använder)
  await page.evaluate(async () => { (await import('./js/kop.js')).kop.own.coats = true; });
  await vanta(page, 400);
  await bild(page, 'p6-butik-kopt');
  const n = await page.evaluate(() => window.__hits.filter((h) => h.sw === 26 && h.sh === 34).length);
  ok(n === 4, `garderoben visar fyra rockar att välja på (webben har allt öppet): ${n}`);
  const hs = await page.evaluate(() => window.__hits.filter((h) => h.sw === 26 && h.sh === 34));
  if (hs[2]) await tryck(page, hs[2].x + hs[2].w / 2, hs[2].y + hs[2].h / 2);
  await vanta(page, 300);
  const r = await page.evaluate(() => ({ rock: window.__gh.save.rock }));
  ok(r.rock === 'bla', `tryck på den tredje väljer blå rock (${r.rock})`);
  await bild(page, 'p6-bla-vald');
  await page.evaluate(() => { window.__gh.G.menus.hide(); window.__gh.G.goto('house'); });
  await vanta(page, 1200);
  await bild(page, 'p6-vaxthus-bla');
  await ctx.close();
};
PROV.anim = async (browser) => {
  const sv = JSON.parse(JSON.stringify(MITT)); sv.plots = [];
  const { page, ctx } = await oppna(browser, 's390', sv);
  // gåvan: ta emot och fånga vändningen och fröna
  await page.evaluate(() => { localStorage.removeItem('raingutter.gavor'); window.__gh.G.goto('start'); });
  await vanta(page, 500);
  await page.evaluate(() => window.__gh.G.menus.show('gift'));
  await vanta(page, 80); await bild(page, 'a3-ruta-glider');
  await vanta(page, 400);
  { const r = (await hits(page)).filter((h) => h.sh === 28 && h.sw > 120).pop(); const [sx, sy] = await page.evaluate(([x, y]) => { const ui = window.__gh.ui, d = window.devicePixelRatio, cw = Math.round(window.innerWidth * d), OX = Math.floor((cw - ui.W * ui.S) / 2); return [(x * ui.S + OX) / d, (y * ui.S) / d]; }, [r.x + r.w / 2, r.y + r.h / 2]); await page.touchscreen.tap(sx, sy); }
  await vanta(page, 60); await bild(page, 'a6-gava-1');
  await vanta(page, 250); await bild(page, 'a4-fron-1');
  await vanta(page, 900);
  // kartan: byt kvarter
  await page.evaluate(() => { window.__gh.G.menus.hide(); window.__gh.G.goto('map', 'k1'); });
  await vanta(page, 400);
  await page.evaluate(() => window.__gh.G.scene.swipe?.(-1));
  await vanta(page, 70); await bild(page, 'a3-karta');
  // växthuset: plantera
  await page.evaluate(() => { const s = window.__gh.save; s.tut.vaxthus = 1; window.__gh.G.goto('house'); });
  await vanta(page, 500);
  const l = (await hits(page)).filter((r) => r.sh === 52)[0];
  { const [sx, sy] = await page.evaluate(([x, y]) => { const ui = window.__gh.ui, d = window.devicePixelRatio, cw = Math.round(window.innerWidth * d), OX = Math.floor((cw - ui.W * ui.S) / 2); return [(x * ui.S + OX) / d, (y * ui.S) / d]; }, [l.x + l.w / 2, l.y + l.h / 2 + 10]); await page.touchscreen.tap(sx, sy); }
  await vanta(page, 90); await bild(page, 'a6-puff');
  // misslyckad skur: Wren
  await page.evaluate(() => window.__gh.G.goto('play', { room: 'k1', index: 3 }));
  await vanta(page, 500);
  await tryckHit(page, 'r.sh === 28 && r.sw > 100', 'Släpp regnet');
  for (let i = 0; i < 120; i++) { const p = (await test(page)).phase; if (p === 'fail') break; await vanta(page, 100); }
  await vanta(page, 300); await bild(page, 'a5-wren');
  await ctx.close();
};

const srv = await startServer(PORT);
const browser = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
const valda = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(PROV);
for (const n of valda) await PROV[n](browser);
await browser.close(); srv.close();
console.log(fel.length ? `\n${fel.length} FEL:\n` + fel.join('\n') : '\nInga fel.');
process.exit(fel.length ? 1 : 0);
