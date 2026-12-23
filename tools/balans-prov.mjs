// Prov för balansen (1.0.17): bakgårdarnas tak, gamla sparfiler, verkstaden, ett erbjudande per pass, starten i 390×844.
//   node tools/balans-prov.mjs [tak] [spar] [ui] [start] [sprak]     (utan namn: alla). Skärmbilder i work/balans-prov/
// Sparfilerna i tools/sparfiler/ är gjorda av 1.0.16:s egen kod (balansagentens adapter, dag 1, 3, 6 och 24).
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), UT = path.join(ROOT, 'work/balans-prov'); fs.mkdirSync(UT, { recursive: true });
const fel = [], ok = (v, m) => { console.log((v ? '  ✓ ' : '  ✗ ') + m); if (!v) fel.push(m); };
const valda = process.argv.slice(2), kor = (n) => !valda.length || valda.includes(n);
const spar = (d) => JSON.parse(fs.readFileSync(path.join(ROOT, `tools/sparfiler/1.0.16-dag${d}.json`), 'utf8'));

if (kor('tak')) {
  const { GARDAR } = await import('../js/gardar.js'), { BANOR, DAGENS } = await import('../js/banor.js'), { parse, runSim, strStates } = await import('../js/sim.js');
  let n = 0; const bad = [], sedda = new Set([...Object.values(BANOR).flat(), ...DAGENS].map((L) => L.m.join('')));
  for (const [kv, l] of Object.entries(GARDAR)) l.forEach((L, i) => {
    n++; const P = parse(L), sol = strStates(P, L.sol), k = P.pieces.length;
    if (runSim(P, sol, 777).stars !== 3 || runSim(P, sol, 4242).stars !== 3) bad.push(`${kv}:${i} lösningen ger inte tre stjärnor`);
    if (runSim(P, P.pieces.map((p) => p.s0), 777).stars) bad.push(`${kv}:${i} är klart från start`);
    let tre = 0; for (let m = 0; m < 1 << k; m++) if (runSim(P, P.pieces.map((_, j) => (m >> j) & 1), 777).stars === 3) tre++;
    if (!tre || tre / (1 << k) > 0.3) bad.push(`${kv}:${i} ${tre} lösningar av ${1 << k}`);
    if (sedda.has(L.m.join(''))) bad.push(`${kv}:${i} finns redan`); sedda.add(L.m.join(''));
  });
  ok(n === 105 && !bad.length, `alla ${n} bakgårdstak går att lösa med tre stjärnor, är inte klara från start och är nya ${bad.join(', ')}`);
}

const behov = ['spar', 'ui', 'start', 'sprak'].some(kor);
if (behov) {
  const { chromium } = await import('playwright'), { startServer } = await import('./serve.mjs');
  const PORT = 8000 + Math.floor(Math.random() * 900), srv = await startServer(PORT), browser = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
  const oppna = async (lagring, { lang = 'sv', vh = [390, 844], las = true, tid = null } = {}) => {
    const ctx = await browser.newContext({ viewport: { width: vh[0], height: vh[1] }, deviceScaleFactor: vh[0] === 375 ? 2 : 3, isMobile: true, hasTouch: true }), page = await ctx.newPage();
    page.on('pageerror', (e) => fel.push('sidfel: ' + e.message)); page.on('console', (m) => { if (m.type() === 'error' && !/8bitcat|ERR_|audio/.test(m.text() + (m.location()?.url || ''))) fel.push('konsolfel: ' + m.text()); });
    if (tid) await page.clock.setFixedTime(tid);
    await page.addInitScript((l) => { if (sessionStorage.x) return; sessionStorage.x = 1; localStorage.clear(); for (const [k, v] of Object.entries(l || {})) localStorage.setItem(k, v); }, lagring);
    await page.goto(`http://127.0.0.1:${PORT}/index.html?safe=1${las ? '&las=1' : ''}&utannat=1&lang=${lang}`); await page.waitForFunction(() => window.__gh?.ready, null, { timeout: 30000 });
    await page.evaluate(() => { const ui = window.__gh.ui, oh = ui.hit.bind(ui), ob = ui.begin.bind(ui); ui.begin = () => { window.__hits = window.__ny || []; window.__ny = []; ob(); }; ui.hit = (x, y, w, h, f, o) => { const k = ui.xf?.k || 1; window.__ny.push({ x: x * k + (ui.xf?.dx || 0), y: y * k + (ui.xf?.dy || 0), w: w * k, h: h * k, sw: w, sh: h }); return oh(x, y, w, h, f, o); }; });
    await page.waitForTimeout(300); return { page, ctx, bild: (n) => page.screenshot({ path: path.join(UT, n + '.png') }) };
  };
  const tryck = async (page, x, y) => { const p = await page.evaluate(([x, y]) => { const ui = window.__gh.ui, d = devicePixelRatio, OX = Math.floor((Math.round(innerWidth * d) - ui.W * ui.S) / 2); return [(x * ui.S + OX) / d, y * ui.S / d]; }, [x, y]); await page.touchscreen.tap(...p); await page.waitForTimeout(250); };
  // tryck på den sista (översta) träffytan som passar
  const hit = async (page, pred, namn) => { const h = await page.evaluate((p) => { const l = (window.__hits || []).filter(new Function('r', 'return ' + p)); return l.at(-1) || null; }, pred); if (!h) { ok(false, `knappen finns: ${namn}`); return; } await tryck(page, h.x + h.w / 2, h.y + h.h / 2); };
  const spel = (page, f, a) => page.evaluate(f, a);

  if (kor('spar')) for (const d of [1, 3, 6, 24]) {
    const l = spar(d), f = JSON.parse(l['raingutter.save']), t0 = Math.max(...f.plots.filter(Boolean).map((p) => p.t0 + p.d), Date.parse('2026-12-24T09:00:00'));
    const { page, ctx, bild } = await oppna(l, { tid: new Date(t0 + 60000) });
    const r = await spel(page, async (f) => {
      const S = await import('./js/state.js'), H = await import('./js/house.js'), F = await import('./js/fron.js'), s = window.__gh.save, bort = [];
      for (const [k, a] of Object.entries(f.stars)) a.forEach((v, i) => { if (S.levelStars(k, i) !== v || !S.levelOpen(k, i)) bort.push(k + i); });
      const stj = Object.values(f.stars).flat().reduce((a, b) => a + (b | 0), 0), G = window.__gh.G, sc = await import('./js/scenes.js');
      const oppna = S.KVARTER.filter((k) => !k.gard && !k.paid && stj >= k.need).every((k) => sc.kvOpen(k));
      const fron0 = s.seeds, mogna = f.plots.map((p, i) => [p, i]).filter(([p]) => p), sk = mogna.map(([p, i]) => H.harvest(i)?.seeds - H.SPECIES.find((q) => q.id === p.s).yield);
      return { bort, stj: S.totalStars() === stj, oppna, fron: fron0 === f.seeds, tips: s.hints >= f.hints, sorter: f.unlocked.every((u) => s.unlocked.includes(u)), wins: s.wins === f.wins, sk, gava: (await import('./js/gavor.js')).speldagar(), pris: H.SPECIES.map((q) => q.unlock + ':' + q.cost + ':' + q.yield).join(), next: G.nextSpec(), verk: F.nastaKop() };
    }, f);
    ok(!r.bort.length && r.stj && r.oppna, `dag ${d}: alla stjärnor och öppna tak finns kvar`);
    ok(r.fron && r.tips && r.sorter && r.wins, `dag ${d}: ${f.seeds} frön, ${f.hints} tips och ${f.unlocked.length} sorter finns kvar`);
    ok(r.sk.every((x) => x === 0), `dag ${d}: plantorna som växte ger samma skörd (${r.sk.length} st)`);
    ok(r.pris === '0:10:30,60:20:70,150:30:120,200:40:40,320:40:200,550:60:360,900:80:560,0:20:160,0:20:160', `dag ${d}: växthusets priser är oförändrade`);
    ok(r.gava === (JSON.parse(l['raingutter.gavor'] || '{}').streak | 0), `dag ${d}: speldagarna börjar på svitens ${r.gava}`);
    await bild('spar-dag' + d); await ctx.close();
  }

  if (kor('ui')) {
    const l = spar(24); const { page, ctx, bild } = await oppna(l);
    await spel(page, () => window.__gh.G.menus.hide()); await bild('ui-start');
    ok((await spel(page, () => window.__gh.G.nextSpec())) === null, 'dag 24-spelaren hade slut på tak');
    await spel(page, () => { window.__gh.save.gava = 1; window.__gh.G.goto('house'); }); await page.waitForTimeout(500); await bild('ui-vaxthus');
    await hit(page, 'r.x > 28 && r.x < 34 && r.w === 28', 'verkstadsknappen i växthuset'); await bild('ui-verkstad');
    ok((await spel(page, () => window.__gh.G.menus.open)) === 'verkstad', 'knappen öppnar verkstaden');
    const lage = () => spel(page, () => { const s = window.__gh.save; return { seeds: s.seeds, t: s.tunna | 0, g: { ...s.gard }, h: s.hints }; });
    const knapp = async (i) => { const y = await spel(page, () => window.__hits.filter((r) => r.sw === 72).map((r) => r)); await tryck(page, y[i].x + 36, y[i].y + y[i].h / 2); };
    let a = await lage(); await knapp(0); let b = await lage(); ok(b.t === 1 && a.seeds - b.seeds === 20, `regntunnan nivå 1 för 20 frön (${a.seeds} → ${b.seeds})`);
    a = b; await knapp(2); b = await lage(); ok(b.h === a.h + 1 && a.seeds - b.seeds === 200, 'ett tips för 200 frön'); await bild('ui-verkstad-kopt');
    a = b; await knapp(2); b = await lage(); ok(a.seeds - b.seeds === 400, 'nästa tips kostar 400');
    a = b; await knapp(1); b = await lage(); ok(b.g.k1b === 3 && a.seeds - b.seeds === 350, 'tre nya tak i Kopparbackens bakgård för 350'); await page.waitForTimeout(400); await bild('ui-nya-tak');
    await hit(page, 'r.w > 80 && r.w < 110', 'Visa'); await page.waitForTimeout(700); await bild('ui-gard-karta');
    ok((await spel(page, () => window.__gh.G.sceneName)) === 'map', 'Visa går till kartan');
    ok((await spel(page, () => { const n = window.__gh.G.nextSpec(); return n.room + n.index; })) === 'k1b0', 'Spela går till det nya taket');
    await spel(page, () => window.__gh.G.goto('map', 'k3b')); await page.waitForTimeout(600); await bild('ui-gard-last');
    await spel(page, () => { window.__gh.G.goto('play', { room: 'k1b', index: 0 }); }); await page.waitForTimeout(500); await bild('ui-gard-tak');
    await spel(page, () => { window.__gh.G.scene.solve(); window.__gh.G.scene.release(); }); await page.waitForFunction(() => window.__gh.G.menus.open, null, { timeout: 30000 }); await page.waitForTimeout(2200);
    while ((await spel(page, () => window.__gh.G.menus.open)) === 'reward') { await spel(page, () => window.__gh.G.menus.hide()); await page.waitForTimeout(300); }
    await bild('ui-vinst'); ok((await spel(page, () => window.__gh.G.menus._.arg?.seeds)) === 37, 'taket ger 37 frön med regntunnan på nivå 1');
    await ctx.close();
    // låst verkstad för en ny spelare och en gård som väntar på kvarteret
    { const q = await oppna(spar(1)); await spel(q.page, () => { window.__gh.G.menus.hide(); window.__gh.G.goto('map', 'k3b'); }); await q.page.waitForTimeout(600); await q.bild('ui-gard-vantar'); await q.ctx.close(); }
    // ett erbjudande per pass: växthusvåningen, sedan inte Regnrocken i samma pass, men efter ett nytt pass
    { const q = await oppna(spar(6)); const r = await spel(q.page, async () => { const K = await import('./js/kop.js'), G = window.__gh.G, s = window.__gh.save; s.offered = {}; G.menus.hide(); const ut = [K.erbjud('floor')]; G.menus.show('lose', { tries: 5, key: 'k1:3', need: [], kinds: [], pots: [], spec: { room: 'k1', index: 3 } }); await new Promise((z) => setTimeout(z, 300)); ut.push(G.menus._.arg.erbj); G.menus.hide(); G.nyttPass(); G.menus.show('lose', { tries: 5, key: 'k1:3', need: [], kinds: [], pots: [], spec: { room: 'k1', index: 3 } }); await new Promise((z) => setTimeout(z, 300)); ut.push(G.menus._.arg.erbj); return ut; });
      ok(r.join() === 'true,false,true', `ett erbjudande per pass (${r})`); await q.ctx.close(); }
    // en missad vecka nollar inte speldagarna
    { const q = await oppna({ ...spar(6), 'raingutter.gavor': JSON.stringify({ ix: 6, last: '2026-12-01', streak: 6, freeze: 1, best: 6, weeks: 0 }) }); const r = await spel(q.page, async () => { const g = await import('./js/gavor.js'); const f = g.speldagar(), c = g.claim(); return [f, g.speldagar(), g.gv.streak, g.gv.best, c.milestone?.n]; }); ok(r.join() === '6,7,1,6,7', `missade dagar: speldagarna går 6 → 7, milstolpen dag 7 ges (${r})`); await q.ctx.close(); }
    // iPhone SE
    { const q = await oppna(spar(24), { vh: [375, 667] }); await spel(q.page, () => { window.__gh.G.menus.hide(); window.__gh.G.goto('house'); window.__gh.G.menus.show('verkstad'); }); await q.page.waitForTimeout(500); await q.bild('se-verkstad'); await q.ctx.close(); }
  }

  if (kor('sprak')) for (const lang of ['de', 'fr', 'vi', 'ar', 'pl']) { const q = await oppna(spar(6), { lang }); await spel(q.page, () => { window.__gh.G.menus.hide(); window.__gh.G.goto('house'); window.__gh.G.menus.show('verkstad'); }); await q.page.waitForTimeout(500); await q.bild('sprak-' + lang); await q.ctx.close(); }

  if (kor('start')) {
    // ny spelare: guiden med riktiga tryck, sedan tak efter tak i ungefär åtta minuters speltid
    const { page, ctx, bild } = await oppna({}, { las: true }), t0 = Date.now(), min = () => ((Date.now() - t0) / 60000).toFixed(1); let klara = 0, forsta = null, uppgr = null;
    const G = (f) => spel(page, f);
    for (let v = 0; v < 400 && klara < 14; v++) {
      const s = await G(() => ({ m: window.__gh.G.menus.open, sc: window.__gh.G.sceneName, tun: window.__gh.save.tunna | 0, seeds: window.__gh.save.seeds }));
      if (s.m === 'win') {
        await page.waitForTimeout(2200); klara++; forsta ??= min(); await bild(`start-vinst${String(klara).padStart(2, '0')}`);
        const vk = await G(async () => { const F = await import('./js/fron.js'); return F.kanKopa(); });
        if (vk && klara > 3) { await hit(page, 'r.sw > 150 && r.sh >= 22 && r.sh <= 28 && r.sw < 240', 'gröna knappen'); if ((await G(() => window.__gh.G.menus.open)) === 'verkstad') { if (!uppgr) await bild('start-verkstad'); await G(async () => { const F = await import('./js/fron.js'); while (F.nastaKop()?.typ === 'tunna' && F.kopTunna()); }); uppgr ??= min(); await G(() => window.__gh.G.menus.hide()); await G(() => window.__gh.G.playNext()); continue; } if ((await G(() => window.__gh.G.menus.open)) !== 'win') { await G(async () => { const H = await import('./js/house.js'), n = H.nextUnlock(); if (n && !n.left) H.unlockSpecies(n.sp.id); window.__gh.G.playNext(); }); continue; } }
        await G(() => { const G = window.__gh.G, r = G.menus._.arg; G.menus.hide(); const n = G.nextAfter(r.spec); n ? G.goto('play', n) : G.playNext(); });
      } else if (s.m) await G(() => window.__gh.G.menus.hide());
      else if (s.sc === "play") { await page.waitForTimeout(700); await G(() => { const sc = window.__gh.G.scene; sc.solve(); sc.release(); }); await page.waitForFunction(() => window.__gh.G.menus.open, null, { timeout: 40000 }); }
      else await G(() => window.__gh.G.playNext());
      if (klara === 2 && !(await G(() => window.__gh.save.tut.vaxthus))) { await G(() => { window.__gh.G.menus.hide(); window.__gh.G.goto('house'); }); await page.waitForTimeout(500); await bild('start-vaxthus-guide'); await G(async () => { const H = await import('./js/house.js'); for (let i = 0; i < 6; i++) H.plant(i, 'sunflower'); window.__gh.save.tut.vaxthus = 1; window.__gh.G.playNext(); }); }
    }
    ok(klara === 14, `14 tak klarade på ${min()} min med lösaren, första vinsten efter ${forsta} min, första köpet i verkstaden efter ${uppgr} min`); await bild('start-slut'); await ctx.close();
  }
  await browser.close(); srv.close();
}
console.log(fel.length ? `\n${fel.length} FEL:\n` + fel.join('\n') : '\nInga fel.'); process.exit(fel.length ? 1 : 0);
