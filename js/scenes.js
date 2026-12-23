// Startskärmen och stadskartan (kvarteren och deras tak).
import { nyttNamn } from './appnamn.js';
import { ui, C, text, tw, nine, button, roundButton, bar, icon, fit, para, plankor } from './ui.js';
import { assets, draw, spr } from './assets.js';
import { play, music } from './sound.js';
import { t } from './i18n.js';
import { save, persist, KVARTER, levelCount, levelStars, levelOpen, roomStars, roomSolved, totalStars, totalSolved, nextLevel, dailyDone, dayNo, veckaDone, gardKvarter, gardTak } from './state.js';
const DAGENS_EFTER = 5, VECKA_EFTER = 15, BYGG_EFTER = 10;   // Egna tak (rapporten s7) efter tio klarade tak
import { gardPris, gardLage, GARD_KRAV } from './fron.js';
import { giftReady, speldagar } from './gavor.js';
import { pendingItems } from './house.js';
import { roomOwned } from './kop.js';
import { VERSION } from './config.js';
import { tema, handelse, eventActive, eventSoon, daysLeft, eventSomething, eventSeen } from './handelse.js';
import { datumText } from './menus.js';

// Drizzlewick blommar (rapporten s4): de torra takträdgårdarna slår ut kvarter för kvarter, ett klart kvarter
// blommar helt. Lapparna (title_bloom) ligger i manifestet med kvarteret de hör till.
export function blomAntal(k, n) {
  const tot = levelCount(k), sol = roomSolved(k);
  if (!tot || !sol) return 0;
  return sol >= tot ? n : Math.min(n - 1, Math.ceil(n * sol / tot));
}
function drawBloom(c, x, y, time, st) {
  const bl = spr('title_bloom');
  if (!bl || !bl.spots) return;
  const per = {}, seen = save.blom || {};
  let nya = false;
  for (const [sx, bx, by, w, h, k] of bl.spots) {
    const i = (per[k] = (per[k] || 0) + 1) - 1, n = bl.spots.filter((q) => q[5] === k).length, m = blomAntal(k, n);
    if (i >= m) continue;
    if (i < (seen[k] | 0)) { c.drawImage(bl.img, sx, 0, w, h, x + bx, y + by, w, h); continue; }
    // ny sedan förra besöket: växer upp nedifrån med ett glitter
    nya = true;
    if (st.t0 == null) st.t0 = time;
    const f = Math.min(1, Math.max(0, (time - st.t0 - 0.5 - i * 0.15) / 0.6)), hh = Math.max(0, Math.round(h * f));
    if (hh) c.drawImage(bl.img, sx, h - hh, w, hh, x + bx, y + by + h - hh, w, hh);
    if (f > 0.3 && f < 1) draw(c, 'title_glint', x + bx + (w >> 1) - 8, y + by - 8, Math.floor(f * 4));
  }
  if (nya && st.t0 != null && time - st.t0 > 2.4) {
    const ny = {};
    for (const k of Object.keys(per)) ny[k] = blomAntal(k, per[k]);
    save.blom = ny; persist(); st.t0 = null;
  }
}

export const kvOpen = (k) => (k.paid ? roomOwned(k.paid) : k.gard ? gardTak(k.id) > 0 : totalStars() >= k.need);

export function makeStart(G) {
  let time = 0;
  const blomSt = {};
  music('meny');
  return {
    name: 'start',
    draw(c, dt) {
      time += dt;
      const W = ui.W, H = ui.H, bg = spr('title_bg');
      c.fillStyle = '#6fb6e4'; c.fillRect(0, 0, W, H);
      if (bg) { const y = H > bg.h ? H - bg.h : Math.min(0, H - bg.h + 10), x = Math.round((W - bg.w) / 2); if (y > 0) c.drawImage(bg.img, 0, 0, bg.w, 1, x, 0, bg.w, y); draw(c, 'title_bg', x, y); drawBloom(c, x, y, time, blomSt); for (let k = 0; k < 3; k++) { const ph = (time * 0.5 + k * 0.37) % 1; if (ph < 0.25) draw(c, 'title_glint', x + 70 + k * 47, y + 200 + (k * 41) % 70, Math.floor(ph * 16)); } }
      const jul = eventActive();
      // Julskurarna: snö i stället för regn (1–2 bildpunkter, gräddvitt, olika fart per flinga)
      // Vårskurarna: rosa och gula kronblad som singlar och vajar (rapporten s2)
      const fx0 = jul ? tema().fx : null;
      if (fx0 === 'petals') for (let i = 0; i < 30; i++) { const sp = 7 + (i * 7) % 9, fx = (i * 53 + Math.sin(time * 1.1 + i) * 9) % W, fy = (i * 97 + time * sp) % (H + 8) - 4, X = Math.round((fx + W) % W), Y = Math.round(fy), fl = Math.floor(time * 3 + i) % 4; c.fillStyle = ['#f4a6b8', '#e87d98', '#ffd970'][i % 3]; c.fillRect(X, Y, fl < 2 ? 2 : 1, fl < 2 ? 1 : 2); c.fillStyle = '#fff9ec'; if (i % 5 === 0) c.fillRect(X, Y, 1, 1); }
      if (fx0 === 'snow') for (let i = 0; i < 46; i++) { const sp = 9 + (i * 7) % 13, fx = (i * 53 + Math.sin(time * 0.7 + i) * 6) % W, fy = (i * 97 + time * sp) % (H + 8) - 4; const X = Math.round((fx + W) % W), Y = Math.round(fy); c.fillStyle = '#fff9ec'; if (i % 3) c.fillRect(X, Y, 2, 2); else { c.fillRect(X, Y - 1, 1, 3); c.fillRect(X - 1, Y, 3, 1); } }
      const rn = jul ? null : spr('rain_fx'); if (rn) { const o = Math.floor(time * 4) % 4; for (let y = -64 + Math.floor((time * 70) % 64); y < H; y += 64) for (let x = 0; x < W; x += 64) draw(c, 'rain_fx', x, y, o); }
      // logotypen
      const lnm = nyttNamn() && spr('logo_rain') ? 'logo_rain' : 'logo', lg = spr(lnm), ly = ui.safeT + 30 + Math.round(Math.sin(time * 1.2) * 1.5);
      if (lg) draw(c, lnm, Math.round((W - lg.w) / 2), ly); else { text(c, 'RAINGUTTER', W / 2, ly + 10, { font: 'big', align: 'center', color: C.sun, outline: C.ink }); text(c, 'GARDENS', W / 2, ly + 28, { align: 'center', color: C.leaf, outline: C.ink }); }
      const cy = ui.safeT + 3;
      const sN = speldagar();
      // knapparna
      const bw = Math.min(W - 40, 156), bx = (W - bw) >> 1, by = H - ui.safeB - 124;
      const nx = G.nextSpec();
      button(c, bx, by, bw, 32, t('Spela'), () => G.playNext(), { color: 'yellow', icon: 'play', sub: nx ? t(gardKvarter(nx.room) ? 'Bakgården' : KVARTER.find((r) => r.id === nx.room).name) + ' · ' + t('Tak {0}', nx.index + 1) : null });
      // skylten för Julskurarna (pågår, eller börjar inom 14 dagar)
      // Julskurarna i den tomma himlen under logotypen, inte tätt över Spela (rapporten u2)
      if (jul || eventSoon()) { const left = daysLeft(), ey = Math.min(by - 30, (lg ? ly + lg.h : ly + 40) + 26); button(c, bx + 10, ey, bw - 20, 26, t(tema().namn), () => G.menus.show('event'), { color: tema().fx === 'petals' ? 'green' : 'terra', icon: tema().ikon, font: 'med', sub: jul ? (left === 1 ? t('sista dagen') : t('{0} dagar kvar', left)) : t('Börjar {0}', datumText(handelse().start)), dot: jul ? eventSomething() || !eventSeen() : !eventSeen(), sound: 'open' }); }
      const dd = dailyDone();
      // dagens skur öppnas efter tak 5 (rapporten m5: nya spelare hamnade på svåra tak med blad och luckor dag 1)
      const tl = totalSolved(), las = tl < DAGENS_EFTER && !dd;
      if (las) button(c, bx, by + 36, bw, 26, t('Dagens skur'), () => { play('fel'); G.flash = { s: t('Klara {0} tak till, så öppnas dagens skur.', DAGENS_EFTER - tl), life: 2 }; }, { color: 'cream', icon: 's_lock', font: 'med', sub: t('Öppnas efter tak {0} ({1}/{0})', DAGENS_EFTER, tl), sound: false });
      else {
        // veckans storm bredvid dagens skur när Kopparbacken är klar (rapporten s6)
        const vk = tl >= VECKA_EFTER, vl = vk ? t('Vecka') : '', vw = vk ? Math.min(66, Math.max(50, tw(vl, 'small') + 28)) : 0, vd = vk && veckaDone();
        button(c, bx, by + 36, bw - (vw ? vw + 4 : 0), 26, t('Dagens skur'), () => G.goto('play', { daily: dayNo() }), { color: dd ? 'cream' : 'blue', icon: dd ? 'check' : 'calendar', font: 'med', dot: !dd });
        if (vk) button(c, bx + bw - vw, by + 36, vw, 26, vl, () => G.menus.show('vecka'), { color: vd ? 'cream' : 'terra', icon: 'storm', font: 'small', dot: !vd, sound: 'open' });
      }
      // text under de runda knapparna (rapporten u2: sex knappar utan text, kartan och växthuset såg likadana ut)
      const icons = [['city', () => G.goto('map'), false, 'Karta'], ['home', () => G.goto('house'), pendingItems() > 0, 'Växthus'], ['gift', () => G.menus.show('gift'), giftReady(), 'Gåva'], ['shop', () => G.menus.show('shop'), false, 'Butik'], ['friends', () => G.menus.show('friends'), false, 'Vänner'], ...(tl >= BYGG_EFTER ? [['build', () => G.menus.show('egen'), !save.sent?.eget_tak_bygg, 'Bygg']] : []), ['gear', () => G.menus.show('settings'), false, 'Meny']];
      const gap = Math.min(8, Math.floor((W - 8 - icons.length * 24) / (icons.length - 1))), tot = icons.length * 24 + (icons.length - 1) * gap, ix = (W - tot) >> 1, iy = by + 70;
      nine(c, 'panel_glass', ix - 6, iy - 5, tot + 12, 42, (cc, X, Y, W2, H2) => { cc.fillStyle = 'rgba(220,236,240,0.7)'; cc.fillRect(X, Y, W2, H2); });
      icons.forEach(([nm, f, dot, lb], i) => { const x = ix + i * (24 + gap); roundButton(c, x, iy, nm, f, { dot, sound: 'open' }); text(c, fit(t(lb), 24 + gap, 'small'), x + 12, iy + 27, { font: 'small', align: 'center', color: C.ink }); ui.hit(x - (gap >> 1), iy + 24, 24 + gap, 10, f, { sound: 'open' }); });
      // räknarna överst: sviten, frön och stjärnor
      const chip = (x, w, ic, s, f) => { nine(c, 'panel_glass', x, cy, w, 20, (cc, X, Y, W2, H2) => { cc.fillStyle = 'rgba(220,236,240,0.7)'; cc.fillRect(X, Y, W2, H2); }); icon(c, ic, x + 3, cy + 2); text(c, s, x + w - 5, cy + 7, { align: 'right', color: C.ink }); ui.hit(x, cy, w, 20, f, { sound: 'open' }); };
      // en låga och antalet speldagar, som aldrig räknas ner (balansen 23 dec)
      { const ss = sN === 1 ? t('1 speldag') : t('{0} speldagar', sN), w = tw(ss, 'small') + 22; nine(c, 'panel_glass', 4, cy, w, 20, (cc, X, Y, W2, H2) => { cc.fillStyle = 'rgba(220,236,240,0.7)'; cc.fillRect(X, Y, W2, H2); }); flame(c, 9, cy + 4, sN > 0); text(c, ss, 21, cy + 8, { font: 'small', color: C.ink }); ui.hit(4, cy, w, 20, () => G.menus.show('gift'), { sound: 'open' }); }
      const st = String(totalStars()), sw = tw(st) + 30;
      chip(W - sw - 4, sw, 'star', st, () => G.goto('map'));
      const sd = String(Math.round(G.seedShow ?? save.seeds)), sdw = tw(String(save.seeds)) + 30;
      chip(W - sw - sdw - 8, sdw, 'seed', sd, () => G.goto('house'));
      G.seedChip = [W - sw - sdw - 8 + 9, cy + 8];   // hit flyger fröna (G.fly)
      text(c, 'v' + VERSION, W - 3, H - ui.safeB - 7, { font: 'small', align: 'right', color: 'rgba(51,25,42,0.55)' });
    },
  };
}

// sviten: en liten låga i bildpunkter (terrakotta, gul kärna), grå när sviten är bruten
const FLAME = ['...o...', '..oo...', '..ooo..', '.ooYoo.', '.oYYYo.', 'ooYYYoo', 'ooYYYoo', '.ooYoo.', '..ooo..'];
function flame(c, x, y, on) {
  FLAME.forEach((row, j) => { for (let i = 0; i < row.length; i++) { const ch = row[i]; if (ch === '.') continue; c.fillStyle = !on ? (ch === 'Y' ? '#b8aaa0' : '#948894') : ch === 'Y' ? '#fdd24a' : '#f0604e'; c.fillRect(x + i, y + j, 1, 1); } });
  c.fillStyle = 'rgba(51,25,42,0.6)'; c.fillRect(x + 1, y + 9, 5, 1);
}

// slingrande väg av noder om kartan saknar egna platser
function defaultNodes(n) {
  const out = [];
  for (let i = 0; i < n; i++) { const row = Math.floor(i / 3), col = row % 2 ? 2 - (i % 3) : i % 3; out.push([60 + col * 72, 340 - row * (n > 15 ? 30 : 62)]); }
  return out;
}

export function makeMap(G, startKv = null) {
  let time = 0;
  let ri = Math.max(0, KVARTER.findIndex((r) => r.id === (startKv || save.lastKv || G.nextSpec()?.room || 'k1')));
  music('meny');
  let slide = null;   // kvarteret glider in från sidan (rapporten a3)
  const go = (d) => { const r0 = ri; ri = Math.max(0, Math.min(KVARTER.length - 1, ri + d)); if (ri !== r0) slide = { d: Math.sign(d), t0: time }; save.lastKv = KVARTER[ri].id; persist(); };
  return {
    name: 'map',
    draw(c, dt) {
      time += dt;
      const W = ui.W, H = ui.H, kv = KVARTER[ri], open = kvOpen(kv), n = levelCount(kv.id);
      plankor(c, 0, 0, W, H);
      const y0 = ui.safeT + 3;
      // kvarterets skylt
      const pw = Math.min(W - 12, 220), px = (W - pw) >> 1, py = y0 + 28;
      const mapTop = py + 52, bild = kv.gard || kv.id, mp = spr('map_' + bild), mw = mp?.w || 264, mh = mp?.h || 360;
      const sq = slide ? Math.min(1, (time - slide.t0) / 0.22) : 1, sOff = sq < 1 ? Math.round((1 - (1 - (1 - sq) ** 3)) * slide.d * 70) : 0;
      const avail = H - ui.safeB - mapTop - 4, sc = 1, mx = Math.round((W - mw) / 2) + sOff, my = mapTop + Math.max(0, Math.floor((avail - mh) / 2));
      if (mp) draw(c, 'map_' + bild, mx, my); else { c.fillStyle = '#466c98'; c.fillRect(mx, my, mw, mh); }
      if (kv.id === 'storm' && Math.floor(time * 0.7) % 7 === 0) draw(c, 'lightning', mx + 180, my + 10, Math.floor(time * 10) % 3);
      // noderna
      const K = assets.kvarter?.[bild], nodes = K?.nodes?.length >= n ? K.nodes : defaultNodes(n), nl = nextLevel(kv.id);
      for (let i = 0; i < n; i++) {
        const [nx, ny] = nodes[i], x = mx + nx, y = my + ny;
        const st = levelStars(kv.id, i), lo = open && levelOpen(kv.id, i), nxt = lo && i === nl;
        if (nxt) draw(c, 'node_next', x - 13, y - 22, Math.floor(time * 6));
        const nm = !lo ? 'node_lock' : st ? 'node_bloom' : 'node_gray';
        draw(c, nm, x - 10, y - 18, Math.floor(time * 2 + i) % 2) || (c.fillStyle = !lo ? '#6b6078' : st ? '#fa82a8' : '#948894', c.fillRect(x - 9, y - 16, 18, 15));
        text(c, String(i + 1), x, y - 28, { font: 'small', align: 'center', color: lo ? C.paper : C.grey, outline: C.ink });
        if (st) for (let k = 0; k < st; k++) draw(c, 's_star', x - st * 5 + k * 10, y + 1);
        if (lo) ui.hit(x - 14, y - 30, 28, 34, () => G.goto('play', { room: kv.id, index: i }), { sound: 'open' });
        else if (open && kv.gard && i >= gardTak(kv.id)) ui.hit(x - 14, y - 30, 28, 34, () => G.menus.show('verkstad', { gard: kv.id }), { sound: 'open' });
        else if (open) ui.hit(x - 14, y - 30, 28, 34, () => { play('fel'); G.flash = { s: t('Klara taken före först.'), life: 1.6 }; }, { sound: false });
      }
      if (!open) {
        c.fillStyle = 'rgba(51,25,42,0.6)'; c.fillRect(mx, my, mw, mh);
        const bw0 = Math.min(W - 24, 190), bx0 = (W - bw0) >> 1, byy = my + 110;
        nine(c, 'panel_paper', bx0, byy, bw0, 96);
        icon(c, 'lock', W / 2 - 8, byy + 8);
        if (kv.paid) { para(c, t('30 extra svåra tak i åskvädret, med eget tema.'), bx0 + 10, byy + 28, bw0 - 20, { align: 'center', color: C.ink }); button(c, W / 2 - 64, byy + 62, 128, 24, t('Öppna i butiken'), () => G.menus.show('shop', kv.paid), { color: 'yellow', icon: 'shop', font: 'med' }); }
        else if (kv.gard) {
          const f = gardKvarter(kv.id), pris = gardPris();
          if (gardLage(kv.id) === 'ok') { para(c, t('3 nya tak i bakgården. {0} av {1} är öppna.', 0, n), bx0 + 10, byy + 28, bw0 - 20, { align: 'center', color: C.ink }); button(c, W / 2 - 64, byy + 62, 128, 24, t('{0} frön', pris), () => G.menus.show('verkstad', { gard: kv.id }), { color: save.seeds >= pris ? 'yellow' : 'cream', icon: 'seed', font: 'med' }); }
          else { para(c, t('Klara {0} tak i {1}, så öppnas bakgården.', GARD_KRAV, t(f.name)), bx0 + 10, byy + 28, bw0 - 20, { align: 'center', color: C.ink }); bar(c, bx0 + 20, byy + 70, bw0 - 40, roomSolved(f.id) / GARD_KRAV); }
        }
        else { para(c, t('Öppnas vid {0} stjärnor. Du har {1}.', kv.need, totalStars()), bx0 + 10, byy + 30, bw0 - 20, { align: 'center', color: C.ink }); bar(c, bx0 + 20, byy + 66, bw0 - 40, totalStars() / kv.need); }
      }
      // rubriken
      plankor(c, 0, 0, W, mapTop, true);
      nine(c, 'panel_paper', px, py, pw, 46);
      draw(c, open ? 'kv_' + bild : 'kv_locked', px + 5, py + 1) || (c.fillStyle = C.blue, c.fillRect(px + 5, py + 4, 60, 38));
      { const nf = tw(t(kv.name), 'big') > pw - 90 ? 'med' : 'big'; text(c, fit(t(kv.name), pw - 86, nf), px + 82, py + 6, { font: nf, color: C.ink }); }
      text(c, fit(kv.gard ? t('Bakgården') : t('Nytt: {0}', t(kv.partName)), pw - 86, 'small'), px + 82, py + 21, { font: 'small', color: C.green3 });
      icon(c, 's_star', px + 82, py + 30); text(c, `${roomStars(kv.id)}/${n * 3}`, px + 94, py + 32, { font: 'small', color: C.ink });
      bar(c, px + 132, py + 31, pw - 140, roomSolved(kv.id) / Math.max(1, n));
      roundButton(c, 4, y0, 'back', () => G.goto('start'), { sound: 'close' });
      const title = t('Stadskartan'), wT = tw(title, 'big') + 20;
      nine(c, 'panel_wood', (W - wT) >> 1, y0, wT, 24, (cc, X, Y, W2, H2) => { cc.fillStyle = '#e57f3e'; cc.fillRect(X, Y, W2, H2); });
      text(c, title, W / 2, y0 + 6, { font: 'big', align: 'center', color: C.paper, shadow: C.warm });
      roundButton(c, W - 28, y0, 'home', () => G.goto('house'), { dot: pendingItems() > 0 });
      if (ri > 0) roundButton(c, 2, py + 11, 'arrow_l', () => go(-1), { sound: 'page' });
      if (ri < KVARTER.length - 1) roundButton(c, W - 26, py + 11, 'arrow_r', () => go(1), { sound: 'page', dot: KVARTER.slice(ri + 1).some((k) => kvOpen(k) && nextLevel(k.id) >= 0 && !k.paid) });
      KVARTER.forEach((r, i) => { const kx = Math.round(W / 2 - KVARTER.length * 5 + i * 10), ky = mapTop - 10; c.fillStyle = '#33192a'; c.fillRect(kx - 1, ky - 1, 8, 5); c.fillStyle = i === ri ? C.sun : kvOpen(r) ? C.blue : '#6b6078'; c.fillRect(kx, ky, 6, 3); });
    },
    swipe(dx) { go(dx < 0 ? 1 : -1); play('page'); },
  };
}
