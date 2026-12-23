// Pusslet: ett tak i Drizzlewick. Spelaren trycker på rännor, blad, luckor och stuprör, släpper regnet och ser
// vattnet rinna (js/sim.js). Alla krukor fulla = taket räddat (en stjärna), guldkannan halvfull = två, full = tre.
// Bitarna går att trycka på även medan det regnar. Tipset ställer en bit som står fel rätt (och låser den).
import { ui, C, text, tw, nine, button, roundButton, icon, para, paraH, stars as drawStars, fit, box } from './ui.js';
import { assets, draw, drawFoot, spr, animFrame } from './assets.js';
import { play, music, loop } from './sound.js';
import { t } from './i18n.js';
import { parse, makeSim, strStates, CPT, CELL } from './sim.js';
import { save, persist, KVARTER, getLevel, getDaily, getVecka, recordWin, addTry, levelCount, dayNo } from './state.js';
import { VERKTYG, lagg, sparaUtkast, utkast, bevisa, kod as takKod, EW, EH, MAX_BITAR } from './egen.js';

const TS = 16;
const PIECE_SOUND = { gutter: 'turn', leafL: 'leaf', leafR: 'leaf', hatch: 'hatch', spout: 'spin', pump: 'hatch', heater: 'hatch', kettle: 'spin' };
// Wrens tips första gången en ny sorts bit dyker upp (och genomgången på första taket)
const FIRST = {
  leafL: 'Stora blad fälls ut och ihop när du trycker. Utfällda leder de vattnet åt sidan, hopfällda släpper de igenom det.',
  hatch: 'Luckor öppnas och stängs med ett tryck. En stängd lucka delar vattnet åt båda hållen, en öppen släpper rakt igenom.',
  spout: 'Stuprören fångar vattnet i tratten och sprutar ut det åt sidan. Tryck för att vrida utloppet.',
  heater: 'Isblocken stoppar vattnet. Tänd kaminen så smälter isen på båda sidor om den. Släckt fryser isen igen.',
  kettle: 'Ångpannan gör vattnet till ånga som stiger snett uppåt och regnar ner två rutor bort. Tryck för att vända ventilen.',
  pump: 'Pumpen lyfter vattnet genom röret till utloppet högre upp. Tryck för att slå på den. Avslagen släpper den vattnet rakt igenom.',
  can: 'Guldkannan ger stjärnor: halvfull ger två, full ger tre. Men först måste alla krukor bli fulla.',
  storm: 'Stormkvarteret: allt på en gång och knappt en droppe över. Lycka till!',
};

export function makePlay(G, spec) {
  // veckans storm (rapporten s6) går samma väg som dagens skur (tillbaka till start, ingen karta)
  const vecka = spec.vecka !== undefined;
  const daily = spec.daily !== undefined || vecka;
  // eget tak (rapporten s7): byggläget (edit) eller ett byggt tak som spelas (mitt eget eller en väns kod)
  const egen = spec.egen || null, edit = !!egen?.edit;
  const L = egen ? egen.L : vecka ? getVecka(spec.vecka) : daily ? getDaily(spec.daily) : getLevel(spec.room, spec.index);
  const key = egen ? 'egen' : vecka ? 'vecka' : daily ? 'daily' : spec.room + ':' + spec.index;
  let tool = egen?.tool || 'R', proving = null;
  const P = parse(L);
  const sol = L.sol ? strStates(P, L.sol) : null;
  let states = P.pieces.map((p) => p.s0);
  const vis = P.pieces.map((p) => p.s0);          // utritat läge (tonas mot states)
  const locked = new Set();
  let sim = null, phase = edit ? 'edit' : 'setup', time = 0, acc = 0, phaseT = 0, hintsUsed = 0, secs = 0, result = null;
  const fx = [], petals = [];
  const fullT = [];
  let lastSnd = {}, tapRing = null, hintRing = null, lastAct = 0, lastLo = null, lastXf = null, loose = null;
  const kv = daily || egen ? null : KVARTER.find((k) => k.id === spec.room);
  const seed = 777;   // samma frö som bangeneratorn bevisade lösningen med (tools/banor.mjs)
  // Wrens pratbubbla
  let tut = null;
  const tutQ = [];
  if (edit) { /* inga tips i byggläget */ } else if (!daily && !egen && spec.room === 'k1' && spec.index === 0 && !save.tut.guide) {
    tutQ.push({ s: 'Hej, jag är Wren! Regnet hamnar fel på det här taket. Tryck på kopparrännan så att den vrids mot krukan.', at: 'piece', until: 'toggle' });
    tutQ.push({ s: 'Bra! Nu leder rännan vattnet rätt. Tryck på Släpp regnet.', at: 'rain', until: 'rain' });
    tutQ.push({ s: 'Titta hur vattnet rinner! När krukan är full blommar taket.', at: 'pots', until: 'tap', small: true });
  } else {
    // en ny sorts bit lärs ut genom att spelaren trycker på den (rapporten m4, grundregel 1c): guiden går vidare
    // först när en bit av just den sorten vrids
    for (const ty of ['leafL', 'hatch', 'spout', 'pump', 'heater', 'kettle']) if (P.pieces.some((p) => p.t === ty || (ty === 'leafL' && p.t === 'leafR')) && !save.tut[ty]) { tutQ.push({ s: FIRST[ty], s2: 'Prova: tryck på den som blinkar.', at: 'piece:' + ty, until: 'toggle', ty, flag: ty }); break; }
    if (P.can && !save.tut.can) tutQ.push({ s: FIRST.can, at: 'can', until: 'tap', flag: 'can' });
    if (!daily && spec.room === 'storm' && !save.tut.storm) tutQ.push({ s: FIRST.storm, at: null, until: 'tap', flag: 'storm' });
  }
  const nextTut = () => { tut = tutQ.shift() || null; if (tut) { tut.t0 = time; if (tut.flag) { save.tut[tut.flag] = 1; persist(); } } else if (key === 'k1:0' && !save.tut.guide) { save.tut.guide = 1; persist(); G.st8Once?.('intro_klar'); } };
  nextTut();
  const tutDone = (ev, ty) => { if (tut && tut.until === ev && (!tut.ty || tut.ty === ty || (tut.ty === 'leafL' && ty === 'leafR'))) nextTut(); };

  music('tak');
  if (!daily && !egen) save.cur = { key }; persist();
  G.st8Once?.('forsta_tak_startat');

  // ---------- layout ----------
  const lay = () => {
    const W = ui.W, H = ui.H, BW = P.w * TS, BH = P.h * TS;
    const top = ui.safeT + 30, bottom = H - ui.safeB - (edit ? 92 : 52);
    const free = bottom - top - BH - TS;
    const bx = Math.round((W - BW) / 2), by = top + Math.max(4, Math.floor(free / 2));
    return { W, H, BW, BH, bx, by, roofY: by + BH, barY: Math.max(by + BH + TS + 2, bottom) };
  };

  const tilesSeed = (x, y) => ((x * 73856093) ^ (y * 19349663)) >>> 0;
  function toggle(i, silent) {
    if (locked.has(i)) { play('fel'); G.flash = { s: t('Den här står redan rätt.'), life: 1.5 }; return; }
    states[i] = states[i] ? 0 : 1;
    lastAct = time;
    if (sim) sim.toggle(i);
    if (!silent) { play(PIECE_SOUND[P.pieces[i].t] || 'turn'); const p = P.pieces[i]; tapRing = { x: p.x, y: p.y, t0: time }; }
    tutDone('toggle', P.pieces[i].t);
  }
  function release() {
    if (phase !== 'setup') return;
    sim = makeSim(P, { states, seed });
    phase = 'rain'; phaseT = time;
    if ((save.tut.regn || 0) < 8) { save.tut.regn = (save.tut.regn || 0) + 1; persist(); }
    play('rain'); loop('flow', 1);
    G.st8Once?.('forsta_skuren');
    tutDone('rain');
  }
  function restart(keep = true) {
    sim = null; loose = null; phase = 'setup'; result = null; fx.length = 0; petals.length = 0; fullT.length = 0;
    if (!keep) { states = P.pieces.map((p, i) => (locked.has(i) ? states[i] : p.s0)); }
    loop('flow', 0);
    G.menus.hide();
  }
  function hint() {
    if (!sol) return;
    if (save.hints <= 0) { G.menus.show('nohints'); return; }
    if (phase !== 'setup') restart(true);
    const wrong = P.pieces.map((p, i) => i).filter((i) => states[i] !== sol[i] && !locked.has(i));
    if (!wrong.length) { G.flash = { s: t('Allt står rätt. Släpp regnet!'), life: 2 }; play('hint'); return; }
    const i = wrong[0];
    states[i] = sol[i]; locked.add(i); vis[i] = states[i] ? 0 : 1;
    save.hints--; hintsUsed++; persist();
    play('hint'); hintRing = { i, t0: time };
    G.st8Once?.('forsta_tips');
  }

  // ---------- byggläget (rapporten s7) ----------
  const TOOL_SPR = { R: ['gutter', 0], B: ['leaf_r', 3], H: ['hatch', 0], S: ['spout', 0], K: ['heater', 3], i: ['ice', 0], V: ['kettle', 0], '#': ['brick_a', 0] };
  function drawEdit(c, Lo) {
    const W = Lo.W, yb = Lo.barY;
    // rutnätet: tunna linjer, så att det syns var en bit hamnar
    c.globalAlpha = 0.18; c.fillStyle = '#fff9ec';
    for (let x = 0; x <= EW; x++) c.fillRect(Lo.bx + x * TS, Lo.by, 1, Lo.BH);
    for (let y = 0; y <= EH; y++) c.fillRect(Lo.bx, Lo.by + y * TS, Lo.BW, 1);
    c.globalAlpha = 1;
    const tools = VERKTYG.filter((v) => !v.kv || save.opened?.[v.kv]);
    const cols = Math.min(6, tools.length), bw = 30, gap = 2, tot = cols * bw + (cols - 1) * gap, x0 = (W - tot) >> 1;
    tools.forEach((v, i) => {
      const x = x0 + (i % cols) * (bw + gap), y = yb + Math.floor(i / cols) * 28, sel = v.id === tool;
      button(c, x, y, bw, 26, '', () => { tool = v.id; if (egen) egen.tool = v.id; }, { color: sel ? 'yellow' : 'cream', sound: 'click' });
      const sp = TOOL_SPR[v.id];
      if (sp) draw(c, sp[0], x + 7, y + 4, sp[1]);
      else icon(c, v.id === 'moln' ? 'rain' : v.id === 'kruka' ? 'plant' : 'close', x + 7, y + 4);
    });
    const vt = tools.find((v) => v.id === tool);
    const nb = P.pieces.length, rad = yb + Math.ceil(tools.length / cols) * 28 + 2;
    text(c, fit(`${t(vt?.namn || '')} · ${t('Bitar {0}/{1}', nb, MAX_BITAR)}`, W - 16, 'small'), W / 2, rad, { font: 'small', align: 'center', color: C.paper, outline: C.ink });
    const by2 = rad + 11;
    button(c, 8, by2, 60, 26, t('Töm'), () => G.menus.show('egenTom'), { color: 'cream', icon: 'retry', font: 'med' });
    button(c, 72, by2, W - 80, 26, proving !== null ? t('Räknar … {0} %', Math.round(proving * 100)) : t('Prova taket'), prova, { color: 'yellow', icon: 'play' });
  }
  async function prova() {
    if (proving !== null) return;
    if (!P.pots.length) { play('fel'); G.flash = { s: t('Ställ minst en kruka på taket längst ner.'), life: 2 }; return; }
    if (!P.pieces.length) { play('fel'); G.flash = { s: t('Lägg minst en bit som går att vrida.'), life: 2 }; return; }
    proving = 0;
    const r = await bevisa(L, (q) => { proving = q; });
    proving = null;
    if (G.scene?.P !== P) return;   // spelaren har lämnat bygget
    if (!r.ok) { play('fel'); G.flash = { s: r.fel === 'tva' ? t('Taket går inte att klara med tre stjärnor. Ändra något.') : t('Inget läge räddar taket. Ändra något.'), life: 2.6 }; return; }
    G.st8Once?.('eget_tak_bevisat');
    G.goto('play', { egen: { L: r.L, mine: true, kod: takKod(r.L), latt: r.latt } });
  }

  function finish() {
    const r = sim.result();
    loop('flow', 0);
    if (r.win) {
      phase = 'bloom'; phaseT = time;
      play('solved');
      // dropparna som är kvar faller färdigt och tonas bort (rapporten a2: de hängde stilla under regnbågen)
      const Lo = lay();
      loose = sim.drops.map((d) => ({ x: Lo.bx + d.x * CELL, y: Lo.by + d.y * CELL, vy: Math.max(60, (d.vy || 0) * 40) }));
      const rec = egen ? {} : recordWin(vecka ? 'vecka' : daily ? 'daily' : spec.room, vecka ? spec.vecka : daily ? spec.daily : spec.index, r.stars, secs);
      result = { ...r, ...rec, spec, daily, vecka, egen, secs, hints: hintsUsed, key, L };
      for (let k = 0; k < 40; k++) petals.push({ x: Math.random() * ui.W, y: -10 - Math.random() * 120, vx: (Math.random() - 0.5) * 20, vy: 20 + Math.random() * 30, s: Math.random() < 0.5 ? 'petal_p' : 'petal_y', ph: Math.random() * 6 });
    } else {
      phase = 'fail'; phaseT = time;
      const tries = egen ? 1 : addTry(key);
      play('fel');
      const pt = sim.targets.filter((g) => !g.can);
      result = { ...r, tries, key, spec, daily, vecka, egen, need: pt.map((g) => g.need), kinds: pt.map((g) => g.kind) };
    }
  }

  // ---------- rita ----------
  // markskugga (Drömgården-stilen): platt pixelellips i varm skugga, ritas före det som står på marken
  function skugga(c, cx, cy, rx, ry) {
    c.fillStyle = 'rgba(58,28,56,0.26)';
    for (let dy = -ry; dy <= ry; dy++) { const hw = Math.round(rx * Math.sqrt(Math.max(0, 1 - (dy * dy) / ((ry + 0.5) * (ry + 0.5))))); c.fillRect(Math.round(cx - hw), Math.round(cy + dy), hw * 2, 1); }
  }
  function drawBg(c, Lo) {
    const W = Lo.W, H = Lo.H;
    const sky = spr('sky');
    // himlen i naturlig storlek (aldrig sträckt), nederkanten mot taket; ovanför fylls med översta tonen
    if (sky) { const sy = Lo.roofY - sky.h; if (sy > 0) { c.fillStyle = '#6fb6e4'; c.fillRect(0, 0, W, sy); } for (let x = 0; x < W; x += sky.w) draw(c, 'sky', x, sy); }
    else { const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#354a78'); g.addColorStop(1, '#84b6cc'); c.fillStyle = g; c.fillRect(0, 0, W, H); }
    const far = spr('city_far'), near = spr('city_near');
    if (far) for (let x = -((time * 2) % far.w); x < W; x += far.w) draw(c, 'city_far', x, Lo.roofY - far.h - 40);
    if (near) for (let x = -((time * 4) % near.w) - 30; x < W; x += near.w) draw(c, 'city_near', x, Lo.roofY - near.h + 10);
    // staden tonas ner bakom spelplanen, så att bitarna och vattnet syns tydligt mot den
    c.fillStyle = 'rgba(255,248,236,0.38)'; c.fillRect(0, Lo.roofY - 120, W, 120);
    c.fillStyle = 'rgba(255,248,236,0.2)'; c.fillRect(0, Lo.by - 10, W, Lo.roofY - 120 - Lo.by + 10);
    // taket under krukorna
    const ry = Lo.roofY;
    c.fillStyle = '#802a40'; c.fillRect(0, ry, W, H - ry);
    for (let x = Lo.bx - TS * 3; x < W + TS; x += TS) { const tx = Math.floor((x - Lo.bx) / TS); draw(c, (tx & 3) === 1 ? 'roof_b' : 'roof_a', x, ry) || (c.fillStyle = (tx & 1) ? '#d9574a' : '#b03c44', c.fillRect(x, ry, TS, TS)); }
    for (let y = ry + TS; y < H; y += TS) for (let x = Lo.bx - TS * 3; x < W + TS; x += TS) draw(c, 'roof_a', x, y);
    c.fillStyle = 'rgba(58,28,56,0.12)'; c.fillRect(0, ry + TS, W, H - ry - TS);
  }

  function drawPiece(c, p, i, x, y) {
    const v = vis[i];
    let ok = false;
    if (p.t === 'gutter') ok = draw(c, 'gutter', x, y, Math.round(v * 4));
    else if (p.t === 'leafL') ok = draw(c, 'leaf_r', x, y, Math.round(v * 3));
    else if (p.t === 'leafR') ok = draw(c, 'leaf_l', x, y, Math.round(v * 3));
    else if (p.t === 'hatch') ok = draw(c, 'hatch', x, y, Math.round((1 - v) * 3));
    else if (p.t === 'spout') ok = draw(c, 'spout', x, y, Math.round(v * 3));
    else if (p.t === 'pump') ok = draw(c, 'pump', x, y, Math.round(v * 3));
    else if (p.t === 'heater') { ok = draw(c, 'heater', x, y, Math.round(v * 3)); if (ok && v > 0.9) { c.fillStyle = (Math.floor(time * 10 + i) & 1) ? '#ffdc82' : '#fca94a'; c.fillRect(x + 7, y + 11, 2, 1); c.globalAlpha = 0.5; c.fillStyle = '#e4dccb'; const r = (time * 0.8 + i * 0.3) % 1; c.fillRect(x + 10 + Math.round(r * 2), y + 2 - Math.round(r * 6), 2, 2); c.globalAlpha = 1; } }
    else if (p.t === 'kettle') {
      ok = draw(c, 'kettle', x, y, Math.round(v * 3));
      // en liten ångpuff över ventilen visar åt vilket håll ångan går
      if (ok && (v < 0.05 || v > 0.95)) { const sd = v < 0.5 ? 1 : -1, r = (time * 0.9 + i * 0.37) % 1; c.globalAlpha = 0.85 - r * 0.6; c.fillStyle = '#fff9ec'; const px0 = x + (sd > 0 ? 14 : 0) + Math.round(sd * r * 6), py0 = y - 1 - Math.round(r * 7); c.fillRect(px0, py0, 3, 2); c.fillRect(px0 + 1, py0 - 1, 1, 1); c.globalAlpha = 1; }
    }
    return ok;
  }

  return {
    name: 'play', spec, P,
    restart: () => restart(true),
    get phase() { return phase; },
    draw(c, dt) {
      time += dt;
      const Lo = lay(), { W, H, bx, by } = Lo;
      lastLo = Lo; lastXf = ui.xf ? { ...ui.xf } : null;
      drawBg(c, Lo);
      // simuleringen: 60 steg i sekunden
      if (phase === 'rain' && sim) {
        secs += dt; acc += dt;
        let n = 0; while (acc >= 1 / 60 && n < 4) { sim.step(); acc -= 1 / 60; n++; }
        if (n === 4) acc = 0;
        for (const e of sim.events) {
          const ex = bx + e.x * CELL, ey = by + e.y * CELL;
          if (e.e === 'catch') { if (time - (lastSnd[e.can ? 'c' : 'k'] || 0) > 0.09) { play(e.can ? 'cancatch' : 'catch'); lastSnd[e.can ? 'c' : 'k'] = time; } fx.push({ s: 'ripple', x: ex - 6, y: ey - 2, t0: time, life: 0.4 }); }
          else if (e.e === 'full') { fullT[e.k] = time; play(e.can ? 'star' : 'bloom'); const tg = sim.targets[e.k]; fx.push({ s: 'bloom_ring', x: bx + tg.x * TS - 8, y: by + tg.y * TS - 16, t0: time, life: 0.6 }); }
          else if (e.e === 'lost') { if (time - (lastSnd.l || 0) > 0.12) { play('splash'); lastSnd.l = time; } if (e.roof) fx.push({ s: 'splash', x: ex - 5, y: ey - 4, t0: time, life: 0.35 }); }
          else if (e.e === 'land' && time - (lastSnd.d || 0) > 0.25) { play('drop'); lastSnd.d = time; }
          else if (e.e === 'steam' && time - (lastSnd.s || 0) > 0.3) { play('drop'); lastSnd.s = time; }
        }
        sim.events.length = 0;
        if (sim.done) finish();
      }
      // bitarnas utritade läge tonas mot det riktiga
      for (let i = 0; i < vis.length; i++) { const tgt = states[i]; vis[i] += Math.sign(tgt - vis[i]) * Math.min(Math.abs(tgt - vis[i]), dt * 9); }
      // pumparnas rör (Pumphuset, rapporten s1): från pumpens sida längs rutornas kanter upp till utloppet, bakom
      // allt annat. Varje par pump + utlopp får en egen färgprick när taket har flera pumpar.
      const parMark = [];
      { let pk = 0; const np = P.pieces.filter((p) => p.t === 'pump' && p.out).length;
        P.pieces.forEach((p, i) => {
          if (p.t !== 'pump' || !p.out) return;
          const k = pk++, sd = Math.sign(p.out.x - p.x) || 1, on = vis[i] > 0.5, px0 = bx + p.x * TS;
          const vx = px0 + (sd > 0 ? TS + 1 : -4) + sd * k * 4, y0 = by + p.y * TS + 9;
          const yt = by + p.out.y * TS - 3 - k * 4, xo = bx + p.out.x * TS + 6, oy = by + p.out.y * TS;
          const pipe = (x, y, w, h) => { c.fillStyle = '#552a26'; c.fillRect(x - 1, y - 1, w + 2, h + 2); c.fillStyle = on ? '#e57f3e' : '#b55232'; c.fillRect(x, y, w, h); c.fillStyle = on ? '#fab469' : '#c86a38'; if (w > h) c.fillRect(x, y, w, 1); else c.fillRect(x, y, 1, h); };
          const pe = sd > 0 ? px0 + 13 : px0;
          pipe(Math.min(pe, vx), y0, Math.abs(vx - pe) + 3, 3);
          pipe(vx, yt, 3, y0 - yt + 3);
          pipe(Math.min(vx, xo), yt, Math.abs(xo - vx) + 3, 3);
          pipe(xo, yt, 3, oy - yt + 2);
          // vattnet syns i röret medan pumpen arbetar
          if (on && phase === 'rain') { c.fillStyle = '#5ccdee'; const f = Math.floor(time * 20) % 6; for (let yy = y0 - f; yy > yt + 1; yy -= 6) c.fillRect(vx + 1, yy, 1, 2); }
          if (np > 1) { const col = ['#fdd24a', '#5ccdee', '#9ad060'][k % 3]; parMark.push([px0 + 6, by + p.y * TS - 3, col], [xo - 1, oy + 9, col]); }
        }); }
      // isblocken smälter i takt med kaminen bredvid (Frostkvarteret, rapporten s5)
      const meltOf = (f) => { let m = 0; P.pieces.forEach((p, i) => { if (p.t === 'heater' && p.y === f.y && Math.abs(p.x - f.x) === 1) m = Math.max(m, vis[i]); }); return m; };
      // fasta saker
      for (const f of P.fixed) {
        const x = bx + f.x * TS, y = by + f.y * TS, h = tilesSeed(f.x, f.y) % 3;
        const nm = f.t === '#' ? ['brick_a', 'brick_b', 'brick_c'][h] : f.t === '^' ? 'brick_cap' : f.t === '=' ? 'ledge' : f.t === '\\' ? 'slope_r' : f.t === '/' ? 'slope_l' : null;
        if (nm ? !draw(c, nm, x, y) : f.t === 'G' || f.t === 'g' ? !draw(c, 'gutter_fixed', x, y, f.t === 'g' ? 1 : 0) : f.t === 'o' ? !draw(c, 'pump_out', x, y) : f.t === 'i' ? !draw(c, 'ice', x, y, Math.round(meltOf(f) * 3)) : true) fallbackTile(c, f.t, f.t === 'i' && meltOf(f) > 0.5 ? 1 : 0, x, y);
      }
      // bitarna
      P.pieces.forEach((p, i) => {
        const x = bx + p.x * TS, y = by + p.y * TS;
        if (!drawPiece(c, p, i, x, y)) fallbackTile(c, p.t, states[i], x, y);
        if (locked.has(i)) {
          // tipset har ställt biten rätt: guldram och ett litet lås i hörnet (rapporten m7: förut en prick på 2×2)
          c.fillStyle = '#fdd24a'; c.fillRect(x - 1, y - 1, 18, 1); c.fillRect(x - 1, y + 16, 18, 1); c.fillRect(x - 1, y, 1, 16); c.fillRect(x + 16, y, 1, 16);
          c.fillStyle = C.ink; c.fillRect(x + 11, y + 10, 6, 6); c.fillRect(x + 12, y + 7, 4, 1); c.fillRect(x + 12, y + 8, 1, 2); c.fillRect(x + 15, y + 8, 1, 2);
          c.fillStyle = '#fdd24a'; c.fillRect(x + 12, y + 11, 4, 4); c.fillStyle = '#b86a2c'; c.fillRect(x + 13, y + 12, 2, 2);
        }
        else if (phase === 'setup' && Math.floor(time * 1.5 + i * 0.7) % 3 === 0) draw(c, 'tap_mark', x + 10, y, Math.floor(time * 4));
      });
      for (const [mx, my, col] of parMark) { c.fillStyle = '#33192a'; c.fillRect(mx - 1, my - 1, 6, 6); c.fillStyle = col; c.fillRect(mx, my, 4, 4); c.fillStyle = '#fff9ec'; c.fillRect(mx, my, 1, 1); }
      // krukorna och kannan
      const tg = sim ? sim.targets : [...P.pots.map((p) => ({ ...p, n: 0 })), ...(P.can ? [{ ...P.can, n: 0, can: true }] : [])];
      tg.forEach((g, k) => {
        const x = bx + g.x * TS, y = by + g.y * TS, f = g.n / g.need, full = g.n >= g.need;
        if (g.can) {
          if (!draw(c, 'gcan', x, y, full ? 4 : Math.min(3, Math.floor(f * 4)))) { c.fillStyle = C.gold; c.fillRect(x + 2, y + 6, 12, 10); }
          if (full) draw(c, 'can_shine', x, y, Math.floor(time * 8));
        } else {
          skugga(c, x + 8, y + TS - 1, 7, 2);
          const nm = 'plant_' + g.kind;
          let fr = 0;
          if (full) { const el = time - (fullT[k] ?? -9); fr = el < 0.3 ? 4 + Math.min(2, Math.floor(el * 10)) : 7 + Math.floor(time * 5 + k) % 4; }
          else if (g.n > 0) fr = 1 + Math.min(2, Math.floor(f * 3));
          if (!draw(c, nm, x, y - TS, fr)) { c.fillStyle = '#d9574a'; c.fillRect(x + 1, y + 4, 14, 12); c.fillStyle = full ? C.sun : g.n ? C.green : '#b3743f'; c.fillRect(x + 5, y - 8, 6, 12); }
        }
        if ((phase === 'fail' || phase === 'failed') && !full && !g.can && Math.floor(time * 4) % 2) { c.fillStyle = '#f0604e'; c.fillRect(x - 2, y - TS - 2, 20, 1); c.fillRect(x - 2, y + TS + 1, 20, 1); c.fillRect(x - 2, y - TS - 2, 1, TS * 2 + 4); c.fillRect(x + 17, y - TS - 2, 1, TS * 2 + 4); }
        // vatten kvar att ge
        // räknaren på en ljus platta (rapporten 19 dec, u1: syntes knappt mot taket)
        const s = full ? '✓' : `${g.n}/${g.need}`, pw = tw(s, 'small') + 6;
        box(c, x + 8 - (pw >> 1), Lo.roofY + 3, pw, 11, full ? '#e8f4d0' : C.cream, C.ink);
        text(c, s, x + 8, Lo.roofY + 5, { font: 'small', align: 'center', color: full ? '#24633f' : C.ink });
      });
      // molnet
      if (P.cloud) {
        const x0 = bx + P.cloud.x0 * TS - 8, x1 = bx + P.cloud.x1 * TS + 8, cy = by - 6 + Math.round(Math.sin(time * 1.5) * 1), fr = Math.floor(time * 2) % 2;
        if (spr('cloud_m')) { draw(c, 'cloud_l', x0, cy, fr); for (let x = x0 + 16; x < x1; x += 16) draw(c, 'cloud_m', x, cy, fr); draw(c, 'cloud_r', x1, cy, fr); }
        else { c.fillStyle = '#a9dce6'; c.fillRect(x0, cy + 4, x1 - x0 + 16, 12); }
        // ansiktet: väntar, regnar, glatt när taket är räddat, ledset bara när skuren misslyckats (rapporten a1:
        // läget won fick förut det ledsna ansiktet bakom rutan «Taket räddat!»)
        const face = phase === 'setup' ? 0 : phase === 'rain' ? 1 : phase === 'bloom' || phase === 'won' ? 2 : 3;
        draw(c, 'cloud_face', Math.round((x0 + x1 + 16) / 2) - 8, cy + 5, face);
      }
      // dropparna
      if (loose) {
        const el = time - phaseT;
        if (el > 0.8) loose = null;
        else {
          c.globalAlpha = Math.max(0, 1 - el / 0.8);
          for (const d of loose) { d.vy += 420 * dt; d.y += d.vy * dt; const x = Math.round(d.x), y = Math.round(d.y); c.fillStyle = '#2c6cc0'; c.fillRect(x, y - 3, 2, 6); c.fillRect(x - 1, y, 4, 2); c.fillStyle = '#5ccdee'; c.fillRect(x, y - 2, 2, 3); }
          c.globalAlpha = 1;
        }
      } else if (sim && phase !== 'bloom' && phase !== 'won') {
        // varje droppe ritas som en klump på 4×4 med ett kort blekt spår, så att vattnet syns som en ström
        // (simuleringen räknar i celler på 2×2; bara utseendet är större)
        c.globalAlpha = 0.4; c.fillStyle = '#5ccdee';
        for (const d of sim.drops) for (const [hx, hy] of d._h || []) c.fillRect(hx, hy, 2, 2);
        c.globalAlpha = 1;
        for (const d of sim.drops) {
          const x = bx + d.x * CELL, y = by + d.y * CELL;
          if (d.steam) {   // ånga: en vit puff som växer och bleknar medan den stiger
            const r = Math.min(1, d.rise / 16); c.globalAlpha = 0.9 - r * 0.35; c.fillStyle = '#fff9ec';
            const w = 3 + Math.round(r * 3); c.fillRect(x - (w >> 1), y - 1, w, 3); c.fillRect(x - (w >> 1) + 1, y - 2, w - 2, 5);
            c.fillStyle = '#e2f2f2'; c.fillRect(x - (w >> 1), y + 1, w, 1); c.globalAlpha = 1; d._h = null; continue;
          }
          const h = d._h || (d._h = []);
          if (!h.length || h[h.length - 1][0] !== x || h[h.length - 1][1] !== y) { h.push([x, y]); if (h.length > 4) h.shift(); }
          if (d.vy > 1) {   // faller: avlång droppe
            c.fillStyle = '#2c6cc0'; c.fillRect(x, y - 3, 2, 6); c.fillRect(x - 1, y, 4, 2);
            c.fillStyle = '#5ccdee'; c.fillRect(x, y - 2, 2, 3);
            c.fillStyle = '#eafcf8'; c.fillRect(x, y - 2, 1, 1);
          } else {          // rinner: rund klump
            c.fillStyle = '#2c6cc0'; c.fillRect(x - 1, y - 1, 4, 3); c.fillRect(x, y - 2, 2, 5);
            c.fillStyle = '#349cdf'; c.fillRect(x - 1, y - 1, 4, 2); c.fillRect(x, y - 2, 2, 3);
            c.fillStyle = '#eafcf8'; c.fillRect(x, y - 1, 1, 1);
          }
        }
      }
      // småeffekter
      for (const f of fx) { const el = time - f.t0; if (el < f.life) { const s = spr(f.s); draw(c, f.s, f.x, f.y, Math.floor((el / f.life) * (s?.frames || 4))); } }
      for (let i = fx.length - 1; i >= 0; i--) if (time - fx[i].t0 > fx[i].life) fx.splice(i, 1);
      if (tapRing) { const el = time - tapRing.t0; if (el > 0.3) tapRing = null; else draw(c, 'tap_ring', bx + tapRing.x * TS - 2, by + tapRing.y * TS - 2, Math.floor(el / 0.3 * 4)); }
      if (hintRing) { const el = time - hintRing.t0, p = P.pieces[hintRing.i]; if (el > 2.4) hintRing = null; else draw(c, 'hint_ring', bx + p.x * TS - 2, by + p.y * TS - 2, Math.floor(time * 6)) || (c.strokeStyle = C.sun, c.strokeRect(bx + p.x * TS - 1.5, by + p.y * TS - 1.5, 19, 19)); }
      // Wren på taket
      const wx = Math.max(16, bx - 12), wy = Lo.roofY + 3;   // en bit in från skärmkanten (rapporten u5)
      // när skuren misslyckas tittar Wren sig omkring, med en svettdroppe (rapporten a5)
      const sad = (phase === 'fail' || phase === 'failed') && time - phaseT < 2.2;
      const wm = phase === 'bloom' ? 'cheer' : phase === 'rain' ? 'umbrella' : sad ? 'turn' : 'idle';
      skugga(c, wx, wy - 1, 6, 2);
      drawFoot(c, 'wren', wx, wy, animFrame('wren', wm, time));
      if (sad) { const sy = wy - 34 + Math.round((time - phaseT) * 6) % 4; c.fillStyle = C.ink; c.fillRect(wx + 7, sy, 3, 4); c.fillRect(wx + 8, sy - 1, 1, 1); c.fillStyle = '#5ccdee'; c.fillRect(wx + 8, sy + 1, 1, 2); }
      // regnet över allt
      // (före skuren bara ett tunt duggregn, så att det syns att knappen släpper det riktiga regnet)
      const rn = spr('rain_fx');
      if (rn && phase !== 'bloom') { const o = Math.floor(time * 4) % 4; c.globalAlpha = phase === 'setup' || phase === 'edit' ? 0.25 : 1; for (let y = -64 + Math.floor((time * 90) % 64); y < H; y += 64) for (let x = 0; x < W; x += 64) draw(c, 'rain_fx', x, y, o); c.globalAlpha = 1; }
      // kronblad och regnbåge när taket är räddat
      if (phase === 'bloom') {
        const el = time - phaseT;
        const rb = spr('rainbow'); if (rb) { c.globalAlpha = Math.min(1, el * 2); draw(c, 'rainbow', W / 2 - rb.w / 2, by + 10); c.globalAlpha = 1; }
        for (const p of petals) { p.y += p.vy * dt; p.x += (p.vx + Math.sin(time * 2 + p.ph) * 12) * dt; draw(c, p.s, p.x, p.y, Math.floor(time * 6 + p.ph)) || (c.fillStyle = p.s === 'petal_p' ? '#ffbcd0' : C.sun, c.fillRect(p.x, p.y, 2, 2)); }
        if (el > 1.8 && result) {
          // guiden räknas klar när skuren är slut, även om spelaren inte tryckte på bubblan (m1: intro_klar räknades för lågt)
          if (tut?.at === 'pots') { tutQ.length = 0; nextTut(); }
          phase = 'won'; G.onWin(result);
        }
      }
      // krukorna som fick för lite blinkar en stund innan «Nästan!» (rapporten m6)
      if (phase === 'fail' && time - phaseT > 1.6 && !G.menus.open) { phase = 'failed'; G.menus.show('lose', result); }

      // ---------- överst: tillbaka, rubrik, stjärnor, tips ----------
      const y0 = ui.safeT + 3;
      // eget tak: tillbaka till bygget (mitt tak) eller till start (byggläget, en väns tak har pausrutan)
      if (edit) roundButton(c, 4, y0, 'back', () => G.goto('start'), { sound: 'close' });
      else if (egen?.mine) roundButton(c, 4, y0, 'back', () => G.goto('play', { egen: { L: utkast(), edit: true } }), { sound: 'close' });
      else roundButton(c, 4, y0, 'pause', () => G.menus.show('pause'), { sound: 'open' });
      const title = egen ? (edit ? t('Bygg ett tak') : egen.mine ? t('Ditt tak') : t('En väns tak')) : vecka ? t('Veckans storm') : daily ? t('Dagens skur') : t(kv.name), sub0 = kv?.gard ? t('Bakgården') + ' · ' : '', sub = egen ? (edit ? t('Tryck på en ruta') : egen.kod || '') : vecka ? `#${spec.vecka + 1}` : daily ? `#${spec.daily + 1}` : sub0 + t('Tak {0}', spec.index + 1);
      const wT = Math.max(tw(title, 'med'), tw(sub, 'small')) + 18;
      nine(c, 'panel_wood', (W - wT) >> 1, y0, wT, 24, (cc, X, Y, W2, H2) => { cc.fillStyle = '#e57f3e'; cc.fillRect(X, Y, W2, H2); });
      text(c, title, W / 2, y0 + 4, { align: 'center', color: C.paper, shadow: C.warm });
      text(c, sub, W / 2, y0 + 15, { font: 'small', align: 'center', color: C.cream2 });
      // med 0 tips visar knappen «+» och öppnar «Tipsen är slut» (rapporten p4)
      if (!egen) roundButton(c, W - 28, y0, 'hint', () => hint(), { badge: save.hints > 0 ? save.hints : '+', badgeColor: save.hints > 0 ? undefined : C.terra, sound: false });
      if (!egen) text(c, t('Tips'), Math.min(W - 14, W - 3 - Math.ceil(tw(t('Tips'), 'small') / 2)), y0 + 30, { font: 'small', align: 'center', color: C.paper, outline: C.ink });
      if (edit) { drawEdit(c, Lo); return; }
      // ---------- nedtill: droppar, krukor, knappar ----------
      const yb = Lo.barY;
      const potsFull = tg.filter((g) => !g.can && g.n >= g.need).length, pots = tg.filter((g) => !g.can).length;
      const left = sim ? P.n - sim.emitted : P.n;
      const dS = t('Droppar {0}', left), vS = t('Vattnat {0}/{1}', potsFull, pots);
      c.fillStyle = 'rgba(51,25,42,0.55)'; c.fillRect(5, yb - 1, tw(dS, 'small') + 21, 13); c.fillRect(W - 11 - tw(vS, 'small'), yb - 1, tw(vS, 'small') + 6, 13);
      icon(c, 's_drop', 8, yb + 1); text(c, dS, 21, yb + 3, { font: 'small', color: C.paper, outline: C.ink });
      text(c, vS, W - 8, yb + 3, { font: 'small', align: 'right', color: C.paper, outline: C.ink });
      const st = sim ? sim.result().stars : 0;
      for (let k = 0; k < 3; k++) { c.globalAlpha = k < st ? 1 : 0.35; draw(c, 's_star', W / 2 - 16 + k * 11, yb) || (c.fillStyle = C.sun, c.fillRect(W / 2 - 14 + k * 11, yb + 2, 6, 6)); } c.globalAlpha = 1;
      const by2 = yb + 14;
      button(c, 8, by2, 44, 28, '', () => { play('click'); restart(phase === 'setup' ? false : true); }, { color: 'cream', icon: 'retry' });
      if (phase === 'setup') {
        button(c, 56, by2, W - 64, 28, t('Släpp regnet'), release, { color: 'yellow', icon: 'rain' });
        // Carl 14 dec: «det regnar redan, så det är inte självklart att man ska slå på regnet» → en studsande pil
        // mot knappen. De första taken alltid, sedan när spelaren inte har tryckt på något på en stund.
        if (!tut && !G.menus.open && time > 0.8 && ((save.tut.regn || 0) < 8 || time - lastAct > 5)) drawArrow(c, 56 + ((W - 64) >> 1), yb - 3 - Math.round(Math.abs(Math.sin(time * 5)) * 4));
      } else button(c, 56, by2, W - 64, 28, phase === 'rain' ? t('Det regnar …') : t('Försök igen'), () => { if (phase !== 'rain') restart(true); }, { color: phase === 'rain' ? 'blue' : 'cream', icon: phase === 'rain' ? 'umbrella' : 'retry', disabled: false, sound: phase === 'rain' ? false : 'click' });

      // ---------- Wrens pratbubbla ----------
      if (tut && !G.menus.open) {
        const msg = t(tut.s) + (tut.s2 ? ' ' + t(tut.s2) : '');
        const bw = W - 16, th = paraH(msg, bw - 56) + 22, bxx = 8, byy = Math.max(ui.safeT + 30, by - 4 - (tut.at === 'rain' || tut.at === 'pots' ? 0 : 0));
        let yy = tut.at === 'rain' || tut.at === 'can' ? by + 30 : yb - th - 6;
        yy = Math.max(ui.safeT + 30, Math.min(yy, yb - th - 4));
        // steg 3 (titta på vattnet): bubblan över knappraden, som inte behövs medan det regnar, så att rännan och
        // vattnet syns (rapporten 19 dec, m1: bubblan låg över rännan)
        if (tut.at === 'pots' || tut.ty) yy = H - ui.safeB - th - 2;
        nine(c, 'bubble', bxx, yy, bw, th, (cc, X, Y, W2, H2) => { cc.fillStyle = C.cream; cc.fillRect(X, Y, W2, H2); });
        draw(c, 'wren_face_happy', bxx + 5, yy + 5) || (c.fillStyle = C.sun, c.fillRect(bxx + 6, yy + 6, 36, 36));
        para(c, msg, bxx + 48, yy + 6, bw - 56, { color: C.ink });
        if (tut.until === 'tap') { text(c, t('Tryck för att fortsätta'), bxx + bw - 6, yy + th - 9, { font: 'small', align: 'right', color: C.grey }); ui.hit(0, 0, W, H, () => nextTut(), { sound: 'click' }); }
        else { text(c, t('Hoppa över'), bxx + bw - 6, yy + th - 9, { font: 'small', align: 'right', color: C.grey }); ui.hit(bxx + bw - 72, yy + th - 22, 76, 26, () => { tutQ.length = 0; nextTut(); }, { sound: 'click' }); }
        // pekaren: en blinkande ring där det händer
        let px = null, py = null;
        if (tut.at === 'piece' || (tut.at || '').startsWith('piece:')) { const ty = (tut.at || '').split(':')[1]; const p = P.pieces.find((q) => !ty || q.t === ty || (ty === 'leafL' && q.t === 'leafR')); if (p) { px = bx + p.x * TS - 2; py = by + p.y * TS - 2; } }
        else if (tut.at === 'rain') { px = W / 2 - 10; py = by2 + 4; }
        else if (tut.at === 'can' && P.can) { px = bx + P.can.x * TS - 2; py = by + P.can.y * TS - 2; }
        else if (tut.at === 'pots' && P.pots[0]) { px = bx + P.pots[0].x * TS - 2; py = by + P.pots[0].y * TS - 2; }
        if (px !== null && Math.floor(time * 3) % 2) draw(c, 'hint_ring', px, py, Math.floor(time * 6)) || (c.strokeStyle = C.sun, c.lineWidth = 1, c.strokeRect(px + 0.5, py + 0.5, 19, 19));
      }
    },
    pointerDown(x, y) {
      if (phase === 'bloom' || phase === 'won') return;
      const Lo = lay();
      if (edit) {
        // byggläget: verktyget läggs i rutan som trycktes
        const tx = Math.floor((x - Lo.bx) / TS), ty = Math.floor((y - Lo.by) / TS);
        if (proving !== null || tx < 0 || ty < 0 || tx >= EW || ty >= EH) return;
        const r = lagg(L, VERKTYG.find((v) => v.id === tool), tx, ty);
        if (r.fel) { play('fel'); G.flash = { s: t(r.fel, r.arg), life: 1.8 }; return; }
        play(tool === 'sudd' ? 'close' : 'click'); sparaUtkast(r.L);
        G.scene = makePlay(G, { egen: { L: r.L, edit: true, tool } });
        return;
      }
      // närmaste bit inom en dryg ruta (bitarna är små på telefonen)
      let best = -1, bd = 1e9;
      P.pieces.forEach((p, i) => { const cx = Lo.bx + p.x * TS + 8, cy = Lo.by + p.y * TS + 8, d = Math.max(Math.abs(x - cx), Math.abs(y - cy)); if (d < 13 && d < bd) { bd = d; best = i; } });
      if (best >= 0) { if (phase === 'fail' || phase === 'failed') restart(true); toggle(best); }
    },
    hint, release,
    // testkrok (skärmbilder, granskningsfilm): ställ bitarna som lösningen utan tips
    solve() { if (sol) sol.forEach((v, i) => { if (states[i] !== v && !locked.has(i)) toggle(i, true); }); },
    // testkrok: var bitarna står (mitten i spelpixlar) och vilka som står fel
    // (i grundskalans koordinater även när scenen ritas större, se main.js)
    _test() { const Lo = lastLo || lay(), f = lastXf || { k: 1, dx: 0 }; return { phase, bx: Lo.bx, by: Lo.by, k: f.k, dx: f.dx, tool, tut: !!tut, tutAt: tut?.at || null, steam: sim ? sim.drops.filter((d) => d.steam).length : 0, wrong: sol ? sol.map((v, i) => (states[i] !== v ? i : -1)).filter((i) => i >= 0) : [], xy: P.pieces.map((p) => [(Lo.bx + p.x * TS + 8) * f.k + f.dx, (Lo.by + p.y * TS + 8) * f.k]) }; },
  };
}

// pilen mot Släpp regnet: spetsen i (x, y), gul med mörk kant
const ARROW = ['..#####..', '..#ooo#..', '..#ooo#..', '..#ooo#..', '###ooo###', '#ooooooo#', '.#ooooo#.', '..#ooo#..', '...#o#...', '....#....'];
function drawArrow(c, x, y) {
  const x0 = Math.round(x) - 9, y0 = Math.round(y) - ARROW.length * 2;   // varje punkt 2×2
  ARROW.forEach((row, j) => { for (let i = 0; i < row.length; i++) { const ch = row[i]; if (ch === '.') continue; c.fillStyle = ch === '#' ? C.ink : j < 5 ? C.sun : '#e89f34'; c.fillRect(x0 + i * 2, y0 + j * 2, 2, 2); } });
}

const FB = new Map();
// reserv när grafiken inte finns (prov utan bilder): rutans celler i enkla färger
function fallbackTile(c, t, s, x, y) {
  const col = { '#': '#b03c44', '^': '#d9574a', '=': '#948894', '\\': '#d9574a', '/': '#d9574a', G: '#b55232', g: '#b55232', gutter: '#e57f3e', leafL: '#54a544', leafR: '#54a544', hatch: '#b3743f', spout: '#4aae94', pump: '#e57f3e', o: '#e57f3e', heater: '#6b6078', i: '#a4eef2', kettle: '#e57f3e' }[t] || '#888';
  // samma geometri som simuleringen: rita fasta celler
  const k = t + s;
  let tmp = FB.get(k);
  if (!tmp) { tmp = makeSim({ w: 1, h: 1, n: 0, fixed: [], pots: [], can: null, cloud: null, raw: {}, pieces: [{ t, x: 0, y: 0, s, s0: s }] }, { states: [s] }); FB.set(k, tmp); }
  c.fillStyle = col;
  for (let cy = 0; cy < CPT; cy++) for (let cx = 0; cx < CPT; cx++) if (tmp.solid[cy * CPT + cx]) c.fillRect(x + cx * CELL, y + cy * CELL, CELL, CELL);
}
