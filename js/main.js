// Raingutter Gardens – start. En canvas i enhetens egna pixlar; allt ritas i spelpixlar med HELTALSSKALA
// (aldrig bråkskala, aldrig suddigt). Stående skärm: ca 206–264 spelpixlar bred (taket är 176) och minst 330 hög.
// På breda skärmar (dator, liggande) ritas spelet i en mittkolumn.
// Scenerna: start → stadskartan → taket (pusslet), och växthuset. Ovanpå ligger rutorna i menus.js.
import { lasNamn, NAMN, medNamn } from './appnamn.js';
import { avkoda as avkodaTak } from './egen.js';
import { ui, C, text, tw, nine, plankor } from './ui.js';
import { loadAssets, draw, wrenRock } from './assets.js';
import { unlockAudio, play, loop } from './sound.js';
import { t, LANG } from './i18n.js';
import { save, persist, KVARTER, levelCount, levelStars, levelOpen, nextLevel, dayNo, totalStars, totalSolved, roomSolved } from './state.js';
import { makePlay } from './play.js';
import { makeMenus } from './menus.js';
import { makeStart, makeMap, kvOpen } from './scenes.js';
import { makeHouse, pendingItems } from './house.js';
import { VERSION, STATS_APP, APP_STORE_ID } from './config.js';
import { startaAppuppdatering } from './appupdate.js';
import { happyMoment } from './rate.js';
import { startShop } from './shop.js';
import { startNotify, canAsk } from './notify.js';
import { sendDaily, V, nameText } from './vanner.js';
import { MORE, BUNDLE, reserv } from './more.js';
import { fmtTime } from './ui.js';
import { owns, roomOwned, erbjud, nyttPass } from './kop.js';
import { kanKopa } from './fron.js';
import { gcLogin } from './gamecenter.js';
import { gcKolla, gcDagens, gcVecka } from './prestationer.js';
import { hamtaHandelse, eventWin } from './handelse.js';

startaAppuppdatering();   // tidigt: Capgo vill ha notifyAppReady inom 15 s

const canvas = document.getElementById('game');
const ctx = canvas.getContext('2d', { alpha: false });
let S = 4, dpr = 1, OX = 0;
const probe = document.createElement('div');
probe.style.cssText = 'position:fixed;left:0;top:0;width:0;height:0;visibility:hidden;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)';
document.body.appendChild(probe);
let lastSafe = '';
function safe() {
  const cs = getComputedStyle(probe);
  let top = parseFloat(cs.paddingTop) || 0, bot = parseFloat(cs.paddingBottom) || 0;
  // WKWebView ger ibland 0 de första bildrutorna: på en hög, smal iPhone i appen antas kameraön och hemstrecket
  const native = !!window.Capacitor?.isNativePlatform?.();
  if (native && !top && window.innerHeight / window.innerWidth > 1.9) { top = 50; bot = 30; }
  try { const q = new URLSearchParams(location.search); if (q.has('safe')) { top = 59; bot = 34; } } catch { /* ok */ }
  return [top, bot];
}
function resize() {
  dpr = window.devicePixelRatio || 1;
  const cw = Math.round(window.innerWidth * dpr), ch = Math.round(window.innerHeight * dpr);
  canvas.width = cw; canvas.height = ch;
  canvas.style.width = window.innerWidth + 'px'; canvas.style.height = window.innerHeight + 'px';
  S = Math.max(1, Math.floor(Math.min(cw / 200, ch / 330)));
  // iPad: hela kartan (360 hög) och växthusets båda våningar ska få plats, så de ritas ett par steg mindre
  if (cw / ch > 0.6 && ['map', 'house'].includes(G?.sceneName)) S = Math.max(1, Math.min(S, Math.floor(ch / 450)));
  ui.S = S; ui.H = Math.ceil(ch / S);
  const fullW = Math.floor(cw / S);
  ui.W = Math.min(fullW, 264);
  OX = Math.floor((cw - ui.W * S) / 2);
  const [st, sb] = safe();
  lastSafe = st + '/' + sb;
  ui.safeT = Math.ceil(st * dpr / S); ui.safeB = Math.ceil(sb * dpr / S);
}
setInterval(() => { const [a, b] = safe(); if (a + '/' + b !== lastSafe) resize(); }, 500);

// Taket ett steg större (rapporten 19 dec, u1): spelscenen ritas i skala S+1 när taket och knapparna får plats
// (390 → 6, 430 → 7, SE → 4). Menyerna, kartan och växthuset behåller skalan S. Scenens tryckytor räknas om till
// S-koordinater (ui.xf), så att menyerna och provverktygen fungerar som förut.
let SP = null;
function sceneScale() {
  const sc = G.scene;
  if (G.sceneName !== 'play' || !sc?.P) return null;
  const S2 = S + 1, cw = canvas.width, ch = canvas.height;
  const W2 = Math.min(Math.floor(cw / S2), 264), H2 = Math.ceil(ch / S2);
  const [st, sb] = safe();
  const sT = Math.ceil(st * dpr / S2), sB = Math.ceil(sb * dpr / S2);
  const BW = sc.P.w * 16, BH = sc.P.h * 16;
  if (W2 < BW + 8 || H2 - sB - 52 - (sT + 30) - BH - 16 < 12) return null;
  const OX2 = Math.floor((cw - W2 * S2) / 2);
  return { S: S2, W: W2, H: H2, safeT: sT, safeB: sB, OX: OX2, k: S2 / S, dx: (OX2 - OX) / S };
}
const BASE = ['S', 'W', 'H', 'safeT', 'safeB'];
// kör fn med scenens mått i ui (rita, tryck), och lägg tillbaka grundmåtten efteråt
function inScene(fn) {
  if (!SP) return fn();
  const keep = BASE.map((k) => ui[k]);
  BASE.forEach((k) => { ui[k] = SP[k]; }); ui.xf = { k: SP.k, dx: SP.dx };
  try { return fn(); } finally { BASE.forEach((k, i) => { ui[k] = keep[i]; }); ui.xf = null; }
}

const st8 = (h) => { try { window.stats8?.h(h); } catch { /* ingen statistik */ } };
const G = {
  scene: null, menus: null, sceneName: null, moreIcons: {},
  st8,
  // statistikhändelser som bara ska räknas en gång per installation
  st8Once(h) { const f = (save.sent ||= {}); if (f[h]) return; f[h] = 1; persist(); st8(h); },
  goto(name, arg) {
    if (G.sceneName) G.fadeT = 0.2;   // scenbytet tonas in från mörkt (rapporten a3)
    G.seedChip = null;
    if (G.menus?.open !== 'reward') G.menus?.hide();   // en belöningsruta (nytt rum, köp) följer med till nästa scen
    G.sceneName = name;
    if (name === 'play') G.scene = makePlay(G, arg);
    else if (name === 'map') G.scene = makeMap(G, arg);
    else if (name === 'house') G.scene = makeHouse(G, arg);
    else G.scene = makeStart(G);
    window.__gh.scene = name; resize();
  },
  // nästa oklarade tak: första öppna kvarteret som har ett
  nextSpec() {
    // bakgården som spelaren nyss öppnade först, sedan kvarteren i ordning
    const ny = KVARTER.find((r) => r.id === save.gardSist);
    for (const r of ny ? [ny, ...KVARTER] : KVARTER) { if (!kvOpen(r)) continue; const i = nextLevel(r.id); if (i >= 0 && levelOpen(r.id, i)) return { room: r.id, index: i }; }
    return null;
  },
  playNext() { const s = G.nextSpec(); if (s) G.goto('play', s); else G.goto('map'); },
  nextAfter(spec) {
    if (!spec || spec.daily !== undefined || spec.vecka !== undefined) return null;
    // provtaket i Stormkvarteret: inga fler tak utan köpet, kartan visar vägen dit
    if (spec.room === 'storm' && !roomOwned('storm')) return null;
    for (let i = spec.index + 1; i < levelCount(spec.room); i++) if (!levelStars(spec.room, i) && levelOpen(spec.room, i)) return { room: spec.room, index: i };
    return G.nextSpec();
  },
  pendingItems,
  // frön som flyger i en båge (rapporten a4). add > 0: räknaren på startskärmen räknar upp medan de landar
  flyers: [],
  fly(x0, y0, x1, y1, n, add = 0) {
    if (add) G.seedShow = (G.seedShow ?? save.seeds - add);
    for (let i = 0; i < n; i++) G.flyers.push({ x0: x0 + (i - n / 2) * 3, y0, x1, y1, t: -i * 0.07, add: add / n });
  },
  onWin(r) {
    if (r.egen) { G.menus.show('egenvinst', r); return; }   // eget tak (rapporten s7): inga stjärnor i kartan
    eventWin();   // dagens utmaning i Julskurarna (räknar bara medan händelsen pågår)
    gcKolla(); if (r.vecka) gcVecka(r.secs, r.stars); else if (r.daily) gcDagens(r.secs, r.stars);
    window.balans8?.niva(totalSolved());
    if (!r.daily && save.tut.vaxthus && !kanKopa()) window.balans8?.valutaSlut();
    if (save.wins === 1) st8('forsta_vinst');
    if (save.wins === 5) G.st8Once('fem_tak');
    if (r.vecka) st8('veckans_klar');
    else if (r.daily) { G.st8Once('dagens_klar'); sendDaily(r.spec.daily, r.secs, 0, r.stars).then((x) => { if (x?.ok && x.plats) r.plats = x.plats; }); }
    // nya kvarter som öppnades av stjärnorna
    const opened = (save.opened ||= { k1: 1 });
    for (const kv of KVARTER) if (!kv.paid && !kv.gard && kvOpen(kv) && !opened[kv.id]) { opened[kv.id] = 1; persist(); play('room', { delay: 1.2 }); G.menus.reward({ icon: 'city', title: t('Nytt kvarter: {0}', t(kv.name)), text: t('Nytt där: {0}.', t(kv.partName)), go: () => G.goto('map', kv.id) }); G.st8Once('kvarter_' + kv.id); }
    // Stormkvarteret erbjuds när Luckhusen (kvarter 3) är klart, och tidigast efter tio klarade tak
    // (visas efter ett valfritt tak om passets enda erbjudande redan var använt)
    if (roomSolved('k3') >= levelCount('k3') && !owns('storm') && !save.offered.storm && totalSolved() >= 10 && erbjud('storm')) { save.offered.storm = 1; persist(); G.st8Once('erbjudande_visat:storm_luckhusen'); G.menus.reward({ icon: 'storm', title: t('Stormkvarteret'), text: t('Hela Luckhusen räddat! Det finns 30 extra svåra tak i åskvädret.'), go: () => G.menus.show('shop', 'storm') }); }
    // Stormkvarteret efter en vinst med tre stjärnor i Luckhusen, en gång, med det första taket gratis (rapporten p5)
    else if (!r.daily && r.spec.room === 'k3' && r.stars === 3 && roomSolved('k3') >= 5 && !owns('storm') && !save.offered.storm && !save.offered.stormProv && erbjud('storm')) { save.offered.stormProv = 1; persist(); G.st8Once('erbjudande_visat:storm_vinst'); G.menus.reward({ icon: 'storm', title: t('Gillar du svåra tak?'), text: t('Stormkvarteret har 30 till. Prova det första gratis!'), goLabel: t('Prova gratis'), later: true, go: () => { G.st8Once('storm_prov'); G.goto('play', { room: 'storm', index: 0 }); } }); }
    // efter provtaket: vägen till butiken
    if (!r.daily && r.spec.room === 'storm' && !owns('storm') && erbjud('storm')) { G.st8Once('erbjudande_visat:storm_provtak'); G.menus.reward({ icon: 'storm', title: t('Stormkvarteret'), text: t('30 extra svåra tak i åskvädret, med eget tema.'), goLabel: t('Öppna i butiken'), later: true, go: () => G.menus.show('shop', 'storm') }); }
    G.menus.show('win', r);
  },
  // efter «Taket räddat!»: först frågan om notiser (efter andra klarade taket), sedan betygsfrågan i ett glatt ögonblick
  afterWin(r, where) {
    const go = () => { if (where === 'next') { const n = G.nextAfter(r.spec); n ? G.goto('play', n) : G.goto('map'); } else G.goto(where, where === 'map' ? r.spec.room : undefined); };
    go();
    if (save.wins >= 2 && canAsk()) { G.menus.show('notis'); return; }
    if (r.stars === 3 && (save.wins === 8 || save.wins % 25 === 0 || r.daily)) happyMoment(r.daily ? 'dagens' : 'tak', save.days.length);
  },
  setRock(v) { wrenRock(roomOwned('coats') ? v || '' : ''); },
  onBought(k) {
    if (k === 'storm') G.menus.reward({ icon: 'storm', title: t('Tack!'), text: t('Stormkvarteret är öppet: 30 nya tak.'), go: () => G.goto('map', 'storm') });
    else if (k === 'floor') G.menus.reward({ icon: 'floor', title: t('Tack!'), text: t('Växthuset har en våning till, och allt växer dubbelt så fort.'), go: () => G.goto('house') });
    else if (k === 'raincoat') G.menus.reward({ icon: 'raincoat', title: t('Regnrocken är på'), text: t('Du fick 10 tips och 300 frön.') });
    else if (k === 'coats') { save.rock = 'rod'; persist(); G.setRock('rod'); G.menus.reward({ icon: 'icon_coats', title: t('Tack!'), text: t('Wren har tre nya regnrockar. Byt rock i butiken.'), go: () => G.menus.show('shop', 'coats') }); }
  },
  // delningsbilden för dagens skur: stjärnor och tid, och taket i emoji (rännor och krukor, inte lösningen)
  shareDaily(r) {
    const L = r.L || null; let grid = '';
    if (L) for (const row of L.m.slice(1)) { let l = ''; for (const ch of row) l += ch === '.' ? '⬛' : '#^='.includes(ch) ? '🟫' : '1234'.includes(ch) ? '🌷' : ch === 'C' ? '🏆' : '🟧'; grid += l + '\n'; }
    const s = `${NAMN()} – ${r.vecka ? t('Veckans storm') + ' #' + (r.spec.vecka + 1) : t('Dagens skur') + ' #' + (r.spec.daily + 1)}\n${'⭐'.repeat(r.stars)} ${fmtTime(r.secs)}\n${grid}`;
    G.share(s); G.st8Once('dagens_delad');
  },
  shareInvite() { G.share(t('Klara dagens skur med mig i Raingutter Gardens! Min vänkod: {0}', V.kod)); G.st8Once('van_inbjudan'); },
  // allt som delas får appens riktiga App Store-länk (flerspel8.dela: delningsrutan, annars kopiera)
  async share(textS) {
    textS = medNamn(textS);
    window.__gh.shared = `${textS} https://apps.apple.com/app/id${APP_STORE_ID}`;
    const r = window.flerspel8 ? await window.flerspel8.dela({ id: APP_STORE_ID, text: textS, titel: NAMN() }) : 'avbruten';
    if (r === 'kopierad') G.flash = { s: t('Kopierat!'), life: 2 };
  },
  // «Fler spel»: listan från appar.8bitcat.io (våra spel som är ute), den inbyggda som reserv utan nät
  async loadMore() {
    const lista = window.flerspel8 ? await window.flerspel8.hamta({ app: 'raingutter', bundle: BUNDLE, reserv: reserv(LANG) }) : reserv(LANG);
    G.moreList = lista;
    for (const a of lista) if (a.ikon && G.moreIcons[a.id]?.src !== a.ikon) { const im = new Image(); im.onload = () => { G.moreIcons[a.id] = im; }; im.src = a.ikon; }
    return lista;
  },
  deepLink(o) {
    // ett delat eget tak: raingutter://tak/<kod> (rapporten s7)
    if (o.startsWith('tak/')) { const L = avkodaTak(o.slice(4)); if (L) G.goto('play', { egen: { L, kod: o.slice(4) } }); else G.goto('start'); return; }
    if (o === 'gava') { G.goto('start'); G.menus.show('gift'); } else if (o === 'handelse') { G.goto('start'); G.menus.show('event'); } else if (o === 'vanner') { G.goto('start'); G.menus.show('friends'); } else if (o === 'vaxthus') G.goto('house'); else if (o === 'vecka') { G.goto('start'); G.menus.show('vecka'); } else G.goto('play', { daily: dayNo() });
  },
};
window.__gh = { G, scene: null, save, ui };
window.__rg = window.__gh;
G.nyttPass = nyttPass;
G.menus = makeMenus(G);
resize();
window.addEventListener('resize', resize);
window.addEventListener('orientationchange', () => setTimeout(resize, 200));

// ---------- rita ----------
let last = performance.now(), ambT = 8;
function frame(now) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = '#24101f'; ctx.fillRect(0, 0, canvas.width, canvas.height);
  ui.ctx = ctx; ui.begin(); ui.markScrolls();
  SP = sceneScale();
  ctx.imageSmoothingEnabled = false;
  if (SP) {
    ctx.setTransform(SP.S, 0, 0, SP.S, SP.OX, 0);
    ctx.save(); ctx.beginPath(); ctx.rect(0, 0, SP.W, SP.H); ctx.clip();
    inScene(() => G.scene?.draw(ctx, dt));
    ctx.restore();
  }
  ctx.setTransform(S, 0, 0, S, OX, 0);
  ctx.imageSmoothingEnabled = false;
  if (OX > 0 && !SP) { const m = Math.ceil(OX / S); plankor(ctx, -m, 0, m, ui.H); plankor(ctx, ui.W, 0, m + 1, ui.H); ctx.fillStyle = '#552a26'; ctx.fillRect(-2, 0, 2, ui.H); ctx.fillRect(ui.W, 0, 2, ui.H); }
  ctx.save(); ctx.beginPath(); ctx.rect(0, 0, ui.W, ui.H); ctx.clip();
  if (!SP) G.scene?.draw(ctx, dt);
  G.menus.draw(ctx, dt);
  if (!document.hidden) window.balans8?.tick(dt);
  // flygande frön
  for (const f of G.flyers) {
    f.t += dt; if (f.t < 0) continue;
    const q = Math.min(1, f.t / 0.6), x = f.x0 + (f.x1 - f.x0) * q, y = f.y0 + (f.y1 - f.y0) * q - Math.sin(q * Math.PI) * 30;
    draw(ctx, 'seed_fx', Math.round(x) - 2, Math.round(y) - 2, Math.floor(f.t * 10)) || (ctx.fillStyle = C.sun, ctx.fillRect(Math.round(x), Math.round(y), 3, 3));
    if (q >= 1 && !f.done) { f.done = 1; if (f.add && G.seedShow !== undefined) G.seedShow += f.add; play('drop'); }
  }
  G.flyers = G.flyers.filter((f) => !f.done);
  if (!G.flyers.length && G.seedShow !== undefined) G.seedShow = undefined;
  if (G.flash) {
    G.flash.life -= dt;
    if (G.flash.life <= 0) G.flash = null;
    else { const w0 = tw(G.flash.s) + 16; nine(ctx, 'panel_dark', (ui.W - w0) >> 1, ui.H - ui.safeB - 26, w0, 17); text(ctx, G.flash.s, ui.W >> 1, ui.H - ui.safeB - 21, { align: 'center', color: C.cream }); }
  }
  ctx.restore();
  if (G.fadeT > 0) { G.fadeT -= dt; ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(36,16,31,${Math.max(0, G.fadeT / 0.2) * 0.85})`; ctx.fillRect(0, 0, canvas.width, canvas.height); }
  // stadens småljud: en droppe då och då
  ambT -= dt; if (ambT <= 0) { ambT = 9 + Math.random() * 14; play('drip'); }
  requestAnimationFrame(frame);
}

// ---------- inmatning ----------
const pts = new Map();
const toUi = (e) => [Math.floor((e.clientX * dpr - OX) / S), Math.floor(e.clientY * dpr / S)];
canvas.addEventListener('pointerdown', (e) => {
  unlockAudio(); loop('amb', 1);
  canvas.setPointerCapture?.(e.pointerId);
  const [x, y] = toUi(e);
  const p = { x, y, sx: x, sy: y };
  pts.set(e.pointerId, p);
  if (pts.size > 1) return;
  const r = ui.pointerDown(x, y);
  p.ui = !!r;
  p.scroll = ui.scrollAt(x, y);
  if (p.scroll) p.sy0 = p.scroll.y;
  if (!r && !G.menus.open) toScene(e, (sx, sy) => G.scene?.pointerDown?.(sx, sy));
});
// scenens egna tryck (bitarna på taket) i scenens koordinater
const toScene = (e, fn) => { if (!SP) { const [x, y] = toUi(e); return fn(x, y); } return inScene(() => fn(Math.floor((e.clientX * dpr - SP.OX) / SP.S), Math.floor(e.clientY * dpr / SP.S))); };
canvas.addEventListener('pointermove', (e) => {
  const p = pts.get(e.pointerId); if (!p) return;
  const [x, y] = toUi(e); p.x = x; p.y = y;
  if (p.scroll) { if (Math.abs(y - p.sy) > 3) p.scrolled = true; if (p.scrolled) p.scroll.y = Math.max(0, Math.min(p.scroll.max, p.sy0 - (y - p.sy))); return; }
  if (!p.ui && !G.menus.open) toScene(e, (sx, sy) => G.scene?.pointerMove?.(sx, sy));
});
function up(e) {
  const p = pts.get(e.pointerId); if (!p) return;
  pts.delete(e.pointerId);
  const [x, y] = toUi(e);
  const moved = Math.abs(x - p.sx) + Math.abs(y - p.sy) > 6;
  if (p.scroll && p.scrolled) { ui.pointerDown(-1, -1); return; }
  if (p.ui) { if (!moved) ui.tap(p.sx, p.sy); ui.pointerDown(-1, -1); return; }
  if (!G.menus.open) toScene(e, (sx, sy) => G.scene?.pointerUp?.(sx, sy));
  ui.pointerDown(-1, -1);
}
canvas.addEventListener('pointerup', up);
canvas.addEventListener('pointercancel', (e) => { pts.delete(e.pointerId); ui.pointerDown(-1, -1); G.scene?.pointerUp?.(); });
canvas.addEventListener('wheel', (e) => { e.preventDefault(); const [x, y] = toUi(e); const s = ui.scrollAt(x, y); if (s) s.y = Math.max(0, Math.min(s.max, s.y + e.deltaY * 0.3)); }, { passive: false });
window.addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (G.menus.open) G.menus.hide(); else if (G.sceneName === 'play') G.menus.show('pause'); else if (G.sceneName !== 'start') G.goto('start'); } });

// ---------- appen kommer fram / går undan ----------
let undan = 0;
document.addEventListener('visibilitychange', () => { if (document.hidden) { persist(); undan = Date.now(); } else if (undan && Date.now() - undan > 30 * 60e3) nyttPass(); });
window.addEventListener('pagehide', () => persist());
// speldagar (betygsfrågan kräver några)
{ const d = new Date(), k = `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; if (!save.days.includes(k)) { save.days.push(k); if (save.days.length > 90) save.days.shift(); persist(); } }

// ---------- start ----------
try { window.stats8?.start(STATS_APP, { version: VERSION, befintlig: false }); } catch { /* ingen statistik */ }
startNotify(G);
hamtaHandelse();                                    // händelsens datum från servern (handelse.json), tyst
// djuplänkar raingutter://handelse | gava | vaxthus | vanner | dagens (App Store-händelsen, Info.plist har schemat):
// appUrlOpen när appen redan kör, getLaunchUrl när länken startade den
{
  const lank = (u) => { const m = /^raingutter:\/\/([a-z]+)(?:\/([0-9A-Za-z-]+))?/i.exec(String(u || '')); const o = m ? m[1].toLowerCase() + (m[2] ? '/' + m[2] : '') : null; if (o && window.__gh.ready) G.deepLink(o); else if (o) G.vantandeLank = o; };
  try { const A = window.Capacitor?.isNativePlatform?.() ? window.Capacitor.Plugins?.App : null; if (A) { A.addListener?.('appUrlOpen', (e) => lank(e?.url))?.catch?.(() => {}); A.getLaunchUrl?.().then((r) => lank(r?.url)).catch(() => {}); } } catch { /* ingen app */ }
  try { const q = new URLSearchParams(location.search).get('lank'); if (q) lank('raingutter://' + q); } catch { /* ok */ }
}
lasNamn();   // namnbytet i 1.2 (js/namn.js): logotypen och delningarna
gcLogin().then(() => gcKolla()).catch(() => {});    // Game Center: tyst inloggning, aldrig en ruta vid start
startShop((k) => { if (k) G.onBought(k); });
for (const m of MORE) { const im = new Image(); im.onload = () => { if (!G.moreIcons[m.id]) G.moreIcons[m.id] = im; }; im.src = `img/more/${m.id}.jpg`; }
G.moreList = reserv(LANG); G.loadMore().catch(() => { /* reservlistan står kvar */ });

loadAssets().then(() => {
  G.setRock(save.rock);
  // första starten går rakt in i spelet (ingen meny, ingen fråga): tak 1 med Wrens genomgång
  if (!save.wins && (!save.cur || save.cur.key === 'k1:0')) G.goto('play', { room: 'k1', index: 0 }); else G.goto('start');
  if (G.vantandeLank && save.wins) { G.deepLink(G.vantandeLank); G.vantandeLank = null; }
  requestAnimationFrame((n) => { last = n; frame(n); });
  window.__gh.ready = true;
});
