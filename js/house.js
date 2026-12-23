// Wrens växthus högst upp i staden (metan): frön från taken planteras i lådor och växer i verklig tid. Mogna plantor
// skördas för fler frön (regnliljan ger tips). En rad sorter syns överst och låses upp med frön. Köpet
// «Växthusvåning» ger sex lådor till och dubbel växttakt. Notisen «dina solrosor har blommat» planeras i notify.js
// (ripeAt).
import { ui, C, text, tw, nine, button, roundButton, bar, icon, fit, para, paraH, fmtTime, box } from './ui.js';
import { assets, draw, drawFoot, spr } from './assets.js';
import { play, music } from './sound.js';
import { t } from './i18n.js';
import { save, persist } from './state.js';
import { owns, roomOwned, erbjud } from './kop.js';
import { kanKopa, verkstadOppen } from './fron.js';
import { gcKolla } from './prestationer.js';
import { setSorter, bestallning, bestallningOppen, bestallningKlar, raknaSkord, lamnaOver, belonning } from './bestallning.js';

const MIN = 60000;
// sorterna i den ordning de låses upp: pris att låsa upp, pris att plantera, växttid (min), skörd (frön), tips
export const SPECIES = [
  { id: 'sunflower', name: 'Solros', plural: 'solrosor', unlock: 0, cost: 10, min: 20, yield: 30 },
  { id: 'tomato', name: 'Tomat', plural: 'tomater', unlock: 60, cost: 20, min: 60, yield: 70 },
  { id: 'rose', name: 'Ros', plural: 'rosor', unlock: 150, cost: 30, min: 120, yield: 120 },
  { id: 'rainlily', name: 'Regnlilja', plural: 'regnliljor', unlock: 200, cost: 40, min: 240, yield: 40, hints: 2 },
  { id: 'lavender', name: 'Lavendel', plural: 'lavendlar', unlock: 320, cost: 40, min: 240, yield: 200 },
  { id: 'pumpkin', name: 'Pumpa', plural: 'pumpor', unlock: 550, cost: 60, min: 480, yield: 360 },
  { id: 'moonflower', name: 'Månblomma', plural: 'månblommor', unlock: 900, cost: 80, min: 720, yield: 560 },
  // händelsens sort (Julskurarna, js/handelse.js): låses upp av fem klarade utmaningar, aldrig med frön
  { id: 'christmasrose', name: 'Julros', plural: 'julrosor', unlock: 0, cost: 20, min: 90, yield: 160, event: true },
  // Vårskurarnas sort (rapporten s2)
  { id: 'tulip', name: 'Tulpan', plural: 'tulpaner', unlock: 0, cost: 20, min: 90, yield: 160, event: true },
];
// sorterna som syns i valraden: händelsens sort först när man har den
setSorter(SPECIES);
export const shownSpecies = () => SPECIES.filter((s) => !s.event || save.unlocked.includes(s.id));
const SP = Object.fromEntries(SPECIES.map((s) => [s.id, s]));
export const plotCount = () => (roomOwned('floor') ? 12 : 6);
const speed = () => (plotCount() > 6 ? 2 : 1);
const plots = () => { while (save.plots.length < 12) save.plots.push(null); return save.plots; };
// en planta: { s: sort, t0: planterad (ms), d: växttid (ms) }
export const ripe = (p, now = Date.now()) => !!p && now >= p.t0 + p.d;
export const growth = (p, now = Date.now()) => (p ? Math.max(0, Math.min(1, (now - p.t0) / p.d)) : 0);
export const ripeCount = (now = Date.now()) => plots().slice(0, plotCount()).filter((p) => ripe(p, now)).length;
export const pendingItems = () => ripeCount() + (bestallningKlar() ? 1 : 0);
// nästa planta som mognar (för notisen)
export function ripeAt(now = Date.now()) {
  const g = plots().filter((p) => p && p.t0 + p.d > now).sort((a, b) => a.t0 + a.d - (b.t0 + b.d))[0];
  return g ? { t: g.t0 + g.d, plural: SP[g.s].plural } : null;
}
export const freePlots = () => plots().slice(0, plotCount()).filter((p) => !p).length;
// närmaste mål i valraden (visas efter ett klarat tak)
export function nextUnlock() {
  const nx = SPECIES.find((s) => !s.event && !save.unlocked.includes(s.id));
  if (!nx) return null;
  return { name: nx.name, left: Math.max(0, nx.unlock - save.seeds), frac: Math.min(1, save.seeds / nx.unlock), sp: nx };
}
export function plant(i, sid, now = Date.now()) {
  const s = SP[sid]; if (!s || plots()[i] || save.seeds < s.cost) return false;
  save.seeds -= s.cost; plots()[i] = { s: sid, t0: now, d: Math.round(s.min * MIN / speed()) }; persist(); return true;
}
export function harvest(i, now = Date.now()) {
  const p = plots()[i]; if (!ripe(p, now)) return null;
  const s = SP[p.s]; plots()[i] = null;
  save.seeds += s.yield; save.hints += s.hints || 0; save.harvests = (save.harvests | 0) + 1;
  if (s.id === 'christmasrose') save.julrosor = (save.julrosor | 0) + 1;
  if (s.id === 'tulip') save.tulpaner = (save.tulpaner | 0) + 1;
  const best = raknaSkord(s.id);   // grannens beställning (rapporten s3)
  persist(); gcKolla();
  return { seeds: s.yield, hints: s.hints || 0, s, best };
}
export function unlockSpecies(sid) {
  const s = SP[sid]; if (!s || s.event || save.unlocked.includes(sid) || save.seeds < s.unlock) return false;
  save.seeds -= s.unlock; save.unlocked.push(sid); save.sel = sid; persist(); gcKolla(); return true;
}

export function makeHouse(G) {
  let time = 0, toast = null;
  const fx = [], puff = [];            // frön som flyger upp vid skörd, jordpuff vid plantering
  const wren = { x: 60, dir: 1, mode: 'walk', t0: 0 };
  const say = (s) => { toast = { s, life: 2.6 }; };
  if (!save.sel || !save.unlocked.includes(save.sel)) save.sel = 'sunflower';
  music('vaxthus');
  G.st8Once?.('vaxthus_oppnat');
  // Wrens guide första besöket (rapporten m3, grundregel 1c): välj solrosen, tryck på en tom låda, sedan en rad om
  // att den växer. Varje steg går vidare när spelaren gör saken. Den som redan har planterat får ingen guide.
  const tutQ = [];
  let tut = null;
  if (!save.tut.vaxthus) {
    if (plots().some(Boolean) || save.harvests) { save.tut.vaxthus = 1; persist(); }
    else tutQ.push({ s: 'Det här är mitt växthus! Tryck på solrosen för att välja den.', at: 'slot', until: 'sel' }, { s: 'Tryck på en tom låda, så planterar jag den.', at: 'plot', until: 'plant' }, { s: 'Nu växer den. Jag säger till när den är mogen, och då skördar du frön.', at: null, until: 'tap' });
  }
  const nextTut = () => { tut = tutQ.shift() || null; if (!tut && !save.tut.vaxthus) { save.tut.vaxthus = 1; persist(); G.st8Once?.('vaxthus_guide'); } };
  if (tutQ.length) nextTut();
  const tutDone = (ev) => { if (!tut) return; if (tut.until === ev) nextTut(); else if (ev === 'plant' && tut.until === 'sel') { tutQ.shift(); nextTut(); } };

  return {
    name: 'house',
    draw(c, dt) {
      time += dt;
      const now = Date.now(), W = ui.W, H = ui.H, two = plotCount() > 6;
      c.fillStyle = '#885032'; c.fillRect(0, 0, W, H);
      // rubrikraden
      const y0 = ui.safeT + 3;
      // valraden: sorterna (låsta visar priset)
      const rowY = y0 + 28;
      // våningarna
      const gh = assets.greenhouse || {}, r1 = spr('gh_room'), r2 = spr(two ? 'gh_floor2' : 'gh_floor2_locked');
      const rw = r1?.w || 264, ox = Math.round((W - rw) / 2);
      const top2 = rowY + 44, h2 = r2?.h || 130, top1 = top2 + h2, h1 = r1?.h || 210;
      if (r2) draw(c, two ? 'gh_floor2' : 'gh_floor2_locked', ox, top2); else { c.fillStyle = '#354a78'; c.fillRect(0, top2, W, h2); }
      if (r1) draw(c, 'gh_room', ox, top1); else { c.fillStyle = '#466c98'; c.fillRect(0, top1, W, h1); }
      const spots = [...(gh.floor1 || [[60, 170], [132, 170], [204, 170], [60, 200], [132, 200], [204, 200]]).map(([x, y]) => [ox + x, top1 + y]),
        ...(gh.floor2 || [[40, 112], [76, 112], [112, 112], [152, 112], [188, 112], [224, 112]]).map(([x, y]) => [ox + x, top2 + y])];
      // lådorna
      const n = plotCount();
      spots.forEach(([fx0, fy], i) => {
        if (i >= n) return;
        const p = plots()[i], pw = 32, ph = 18, px = fx0 - (pw >> 1), py = fy - ph;
        draw(c, 'plot', px, py) || (c.fillStyle = '#885032', c.fillRect(px, py, pw, ph));
        if (!p) {
          if (Math.floor(time * 2 + i) % 2) draw(c, 'plot_empty_fx', px, py, 0);
          // tomma lådor lyser medan inget är planterat (rapporten u4: bruna på brunt golv)
          if ((tut?.at === 'plot' || !plots().some(Boolean)) && Math.floor(time * 3) % 2) { c.fillStyle = C.sun; c.fillRect(px - 1, py - 1, pw + 2, 1); c.fillRect(px - 1, py + ph, pw + 2, 1); c.fillRect(px - 1, py, 1, ph); c.fillRect(px + pw, py, 1, ph); }
        }
        else {
          const g = growth(p, now), r = g >= 1, fr = r ? 3 + (Math.floor(time * 2 + i) % 2) : Math.min(2, Math.floor(g * 3));
          drawFoot(c, 'gplant_' + p.s, fx0, py + 6, fr) || (c.fillStyle = r ? C.sun : C.green, c.fillRect(fx0 - 4, py - 10 - g * 10, 8, 10 + g * 10));
          if (!r) { const w0 = 26; c.fillStyle = 'rgba(51,25,42,0.7)'; c.fillRect(fx0 - 13, py + ph + 1, w0, 7); c.fillStyle = '#5ccdee'; c.fillRect(fx0 - 12, py + ph + 2, Math.round((w0 - 2) * g), 5); }
          else {
            if (Math.floor(time * 3) % 2) draw(c, 'sparkle', fx0 + 6, py - 26, Math.floor(time * 6));
            // «Skörda!» över mogna plantor (rapporten u4)
            const sk = t('Skörda!'), kw = tw(sk, 'small') + 6, ky = py - 40 - (Math.floor(time * 2) % 2);
            box(c, fx0 - (kw >> 1), ky, kw, 10, C.sun, C.ink); text(c, sk, fx0, ky + 2, { font: 'small', align: 'center', color: C.ink });
          }
        }
        ui.hit(px - 2, py - 26, pw + 4, ph + 34, () => {
          const q = plots()[i];
          if (!q) {
            const s = SP[save.sel];
            if (save.seeds < s.cost) { play('fel'); say(t('Du behöver {0} frön. Klara fler tak!', s.cost)); return; }
            plant(i, save.sel); play('plant'); tutDone('plant');
            // jordpuff när lådan planteras (rapporten a6)
            for (let k = 0; k < 8; k++) puff.push({ x: fx0, y: py + 4, vx: Math.cos(k * 0.785) * 26, vy: Math.sin(k * 0.785) * 14 - 10, life: 0.45 }); say(t('{0} planterad. Klar om {1}.', t(s.name), fmtLeft(s.min * MIN / speed())));
            G.st8Once?.('forsta_plantering');
            if (!freePlots() && !owns('floor') && !save.offered.floor && save.wins >= 10 && erbjud('floor')) { save.offered.floor = 1; persist(); G.st8Once?.('erbjudande_visat:floor_vaxthus'); G.menus.show('shop', 'floor'); }
          } else if (ripe(q)) {
            const h = harvest(i); play('harvest');
            for (let k = 0; k < 6; k++) fx.push({ x: fx0, y: py - 10, vx: (k - 2.5) * 12, vy: -50 - k * 6, life: 1 });
            say(h.best ? (bestallningKlar() ? t('Beställningen är klar! Lämna över den nedanför.') : t('+{0} frön, och en till beställningen', h.seeds)) : h.hints ? t('+{0} frön och {1} tips!', h.seeds, h.hints) : t('+{0} frön!', h.seeds));
            G.st8Once?.('forsta_skord');
          } else { play('click'); const ms = q.t0 + q.d - now; say(t('{0}: klar om {1}', t(SP[q.s].name), fmtLeft(ms))); }
        }, { sound: false });
      });
      if (!two) {
        button(c, W / 2 - 66, top2 + h2 / 2 - 12, 132, 24, t('Bygg en våning till'), () => G.menus.show('shop', 'floor'), { color: 'yellow', icon: 'floor', font: 'med' });
      }
      // Wren går omkring på bottenvåningen
      if (spr('wren')) {
        if (wren.mode === 'walk') { wren.x += wren.dir * 12 * dt; if (wren.x > rw - 40) wren.dir = -1; if (wren.x < 40) wren.dir = 1; if (time - wren.t0 > 6) { wren.mode = 'idle'; wren.t0 = time; } }
        else if (time - wren.t0 > 3) { wren.mode = 'walk'; wren.t0 = time; }
        drawFoot(c, 'wren', ox + Math.round(wren.x), top1 + h1 - 8, animFrameSafe('wren', wren.mode, time - wren.t0), wren.dir < 0);
      }
      for (const f of puff) { f.life -= dt; f.x += f.vx * dt; f.y += f.vy * dt; f.vy += 40 * dt; if (f.life > 0) { c.fillStyle = f.life > 0.2 ? '#b3743f' : '#885032'; c.fillRect(Math.round(f.x), Math.round(f.y), 2, 2); } }
      for (let i = puff.length - 1; i >= 0; i--) if (puff[i].life <= 0) puff.splice(i, 1);
      // flygande frön
      for (const f of fx) { f.life -= dt; f.x += f.vx * dt; f.y += f.vy * dt; f.vy += 160 * dt; if (f.life > 0) draw(c, 'seed_fx', f.x, f.y, Math.floor(time * 10)) || (c.fillStyle = C.sun, c.fillRect(f.x, f.y, 2, 2)); }
      for (let i = fx.length - 1; i >= 0; i--) if (fx[i].life <= 0) fx.splice(i, 1);
      // nedtill: utanför rummet
      c.fillStyle = '#885032'; c.fillRect(0, top1 + h1, W, H - top1 - h1);
      // valraden
      c.fillStyle = '#885032'; c.fillRect(0, 0, W, top2);
      // med julrosen blir det åtta sorter: är raden för bred lappar facken över varandra (det valda ritas överst)
      const SL = shownSpecies(), sw = 30, step = Math.min(sw + Math.max(1, Math.floor((W - 8 - SL.length * sw) / (SL.length - 1))), Math.floor((W - 6 - sw) / (SL.length - 1))), tot = (SL.length - 1) * step + sw, sx = (W - tot) >> 1;
      const order = SL.map((s, i) => [s, i]).sort((a, b) => (a[0].id === save.sel) - (b[0].id === save.sel));
      order.forEach(([s, i]) => {
        const x = sx + i * step, own = save.unlocked.includes(s.id), sel = save.sel === s.id;
        draw(c, sel ? 'slot_sel' : 'slot', x, rowY) || (c.fillStyle = sel ? C.sun : C.cream2, c.fillRect(x, rowY, sw, 36));
        if (own) { draw(c, 'icon_g_' + s.id, x + 7, rowY + 4) || draw(c, 'icon_' + s.id, x + 7, rowY + 4); text(c, String(s.cost), x + sw / 2, rowY + 25, { font: 'small', align: 'center', color: C.ink }); }
        else { icon(c, 's_lock', x + 10, rowY + 5); text(c, String(s.unlock), x + sw / 2, rowY + 25, { font: 'small', align: 'center', color: save.seeds >= s.unlock ? C.green3 : C.grey }); }
        ui.hit(x, rowY, Math.min(sw, step), 36, () => {
          if (own) { save.sel = s.id; persist(); play('click'); tutDone('sel'); say(t('{0}: {1} min, ger {2} frön', t(s.name), Math.round(s.min / speed()), s.yield) + (s.hints ? t(' och {0} tips', s.hints) : '')); }
          else if (unlockSpecies(s.id)) { play('kvarter'); G.menus.reward({ sprite: 'gplant_' + s.id, frame: 3, title: t('Ny sort: {0}', t(s.name)), text: s.hints ? t('Regnliljan ger tips när du skördar den.') : t('Plantera den i en ledig låda.') }); }
          else { play('fel'); say(t('{0} kostar {1} frön att låsa upp.', t(s.name), s.unlock)); }
        }, { sound: false });
      });
      // rubrik under sortraden (rapporten u4): siffran är priset, både för att plantera och för att låsa upp
      { const lb = t('Välj sort. Siffran är priset i frön.'), lw = Math.min(W - 8, tw(lb, 'small') + 8); box(c, (W - lw) >> 1, rowY + 37, lw, 10, '#e57f3e', C.ink); text(c, fit(lb, lw - 4, 'small'), W >> 1, rowY + 39, { font: 'small', align: 'center', color: C.paper }); }
      roundButton(c, 4, y0, 'back', () => G.goto('start'), { sound: 'close' });
      // Wrens verkstad: regntunnan, bakgårdarna och ett extra tips för frön (balansen 23 dec)
      if (verkstadOppen() && !tut) roundButton(c, 32, y0, 'build', () => G.menus.show('verkstad'), { sound: 'open', dot: kanKopa() });
      const title = t('Växthuset'), wT = tw(title, 'big') + 20;
      nine(c, 'panel_wood', (W - wT) >> 1, y0, wT, 24, (cc, X, Y, W2, H2) => { cc.fillStyle = '#e57f3e'; cc.fillRect(X, Y, W2, H2); });
      text(c, title, W / 2, y0 + 6, { font: 'big', align: 'center', color: C.paper, shadow: C.warm });
      // fröräknaren
      const st = String(save.seeds), sw2 = tw(st) + 26;
      nine(c, 'panel_glass', W - sw2 - 4, y0 + 2, sw2, 20, (cc, X, Y, W2, H2) => { cc.fillStyle = 'rgba(220,236,240,0.7)'; cc.fillRect(X, Y, W2, H2); });
      icon(c, 'seed', W - sw2 - 1, y0 + 4); text(c, st, W - 9, y0 + 9, { align: 'right', color: C.ink });
      // hjälptext under rummet
      const ty0 = top1 + h1 + 6, ty = ty0;
      // grannens beställning (rapporten s3) i stället för hjälptexten, när den har öppnats
      const ob = bestallning(now);
      if (ob) {
        const s = SP[ob.sort], b = belonning(s, ob.n), klar = ob.fatt >= ob.n, bx0 = 6, bw0 = W - 12, bh = 32;
        // får kortet inte plats under rummet (kort skärm, iPhone SE) ligger det högst upp på bottenvåningen
        const ty = ty0 + bh - 2 <= H - ui.safeB + 8 ? ty0 : top1 + 30;
        if (!G._bestSedd) { G._bestSedd = 1; G.st8Once?.('bestallning_visad'); }
        box(c, bx0, ty - 2, bw0, bh, klar ? '#fff096' : C.paper, C.ink);
        draw(c, 'icon_g_' + ob.sort, bx0 + 4, ty + 6) || icon(c, 'plant', bx0 + 4, ty + 6);
        const tx = bx0 + 24, tw0 = bw0 - 28 - (klar ? 60 : 0);
        text(c, fit(t('{0} beställer {1} × {2}', ob.granne, ob.n, t(s.name)), tw0), tx, ty + 3, { color: C.ink });
        text(c, fit(klar ? t('Klar att lämna över!') : t('Skördat {0} av {1}', ob.fatt, ob.n) + ' • ' + t('Belöning: {0} frön och {1} tips', b.seeds, b.tips), tw0, 'small'), tx, ty + 17, { font: 'small', color: klar ? C.green3 : C.grey });
        if (klar) button(c, bx0 + bw0 - 60, ty + 3, 56, 22, t('Lämna'), () => {
          const r = lamnaOver(); if (!r) return;
          play('kvarter'); G.st8Once?.('bestallning_klar'); G.st8Once?.('bestallning_klar_' + Math.min(5, save.orderN | 0));
          for (let k = 0; k < 8; k++) fx.push({ x: bx0 + bw0 - 32, y: ty, vx: (k - 3.5) * 14, vy: -70 - k * 5, life: 1 });
          say(t('{0} tackar! +{1} frön och {2} tips', r.granne, r.seeds, r.tips));
        }, { color: 'yellow', font: 'med', dot: true, sound: false });
      } else if (bestallningOppen() && save.orderNext) {
        para(c, t('Nästa granne kommer med en beställning om {0}.', fmtLeft(save.orderNext - now)), 8, ty, W - 16, { align: 'center', font: 'small', color: C.cream2 });
      } else para(c, two ? t('Allt växer dubbelt så fort med den nya våningen.') : t('Tryck på en låda för att plantera. Mogna plantor skördas med ett tryck.'), 8, ty, W - 16, { align: 'center', font: 'small', color: C.cream2 });
      if (tut && !G.menus.open) {
        const msg = t(tut.s), bw = W - 16, th = paraH(msg, bw - 56) + 22, yy = H - ui.safeB - th - 2;
        nine(c, 'bubble', 8, yy, bw, th, (cc, X, Y, W2, H2) => { cc.fillStyle = C.cream; cc.fillRect(X, Y, W2, H2); });
        draw(c, 'wren_face_happy', 13, yy + 5);
        para(c, msg, 56, yy + 6, bw - 56, { color: C.ink });
        if (tut.until === 'tap') { text(c, t('Tryck för att fortsätta'), 8 + bw - 6, yy + th - 9, { font: 'small', align: 'right', color: C.grey }); ui.hit(0, 0, W, H, () => nextTut(), { sound: 'click' }); }
        else { text(c, t('Hoppa över'), 8 + bw - 6, yy + th - 9, { font: 'small', align: 'right', color: C.grey }); ui.hit(8 + bw - 72, yy + th - 22, 76, 26, () => { tutQ.length = 0; nextTut(); }, { sound: 'click' }); }
        // pekaren: ringen runt solrosens fack eller den första tomma lådan
        let px = null, py = null;
        if (tut.at === 'slot') { const i = SL.findIndex((q) => q.id === 'sunflower'); px = sx + i * step + 5; py = rowY + 8; }
        else if (tut.at === 'plot') { const i = plots().slice(0, n).findIndex((q) => !q); if (i >= 0) { px = spots[i][0] - 10; py = spots[i][1] - 22; } }
        if (px !== null && Math.floor(time * 3) % 2) draw(c, 'hint_ring', px, py, Math.floor(time * 6));
      }
      if (toast) { toast.life -= dt; if (toast.life <= 0) toast = null; else { const w0 = Math.min(W - 8, tw(toast.s) + 16); nine(c, 'panel_dark', (W - w0) >> 1, top1 + 8, w0, 17, (cc, X, Y, W2, H2) => { cc.fillStyle = C.ink; cc.fillRect(X, Y, W2, H2); }); text(c, fit(toast.s, W - 20), W >> 1, top1 + 13, { align: 'center', color: C.cream }); } }
    },
  };
}
function animFrameSafe(name, anim, tt) { const s = assets.sprites[name]; const a = s?.anims?.[anim]; if (!a) return Math.floor(tt * 6); return a[0] + (Math.floor(tt * a[2]) % a[1]); }
export function fmtLeft(ms) { const m = Math.ceil(ms / MIN); return m >= 60 ? `${Math.floor(m / 60)} h ${m % 60} min` : `${m} min`; }
