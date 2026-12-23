// Rutorna som ligger ovanpå scenerna: paus, löst!, regelboken, butiken, dagens belöning, vänner, inställningar,
// fler spel, frågan om notiser och belöningsrutan. Allt ritat i Drizzlewicks eget formspråk (ui.js).
import { ui, C, text, tw, nine, button, roundButton, panel, bar, stars, dim, para, paraH, wrap, lineH, icon, fmtTime, fit } from './ui.js';
import { draw, animFrame, spr, wrenBild } from './assets.js';
import { play, isMuted, setMuted, isMusicOff, setMusicOff } from './sound.js';
import { t, LANG, setLang, SPRAK, MOD } from './i18n.js';
import { save, persist, resetSave, KVARTER, totalStars, totalSolved, dayNo, dailyDone, weekNo, veckaDone, veckaFron, gardKvarter, gardTak, levelCount, seedsFor, tunnaGanger, TUNNA_MAX } from './state.js';
import { tunnaPris, kopTunna, gardPris, gardLage, nastaGard, kopGard, GARD_KRAV, gardar, tipsPris, kopTips, nastaKop, kanKopa, verkstadOppen } from './fron.js';
import { PRODUCTS, ORDER, owns, roomOwned, ROCKAR, erbjud, erbjudVisat } from './kop.js';
import { buy, restore, priceText, canBuy, synlig } from './shop.js';
import { CARDS, MILESTONES, gv, giftReady, speldagar, claim, nextMilestone } from './gavor.js';
import { askOnce, declineAsk, notisOn, setNotis, notisAvailable } from './notify.js';
import { V, nameText, addFriend, removeFriend, loadFriends, hello } from './vanner.js';
import { MORE, moreUrl } from './more.js';
import { APP_STORE_ID, VERSION, WEB } from './config.js';
import { nextUnlock, SPECIES } from './house.js';
import { gcKolla } from './prestationer.js';
import { gcShow, gcState } from './gamecenter.js';
import { utkast as egenUtkast, avkoda as egenAvkoda, hittaKod as egenHitta, tom as egenTomt, sparaUtkast as egenSpara } from './egen.js';
import { tema, handelse, eventActive, eventSoon, eventDayNo, daysLeft, daysUntil, giftReadyEv, claimGift, giftFor, challenge, claimChallenge, challengesDone, roseOwned, GOAL, PRIZE, ROSE_AT, markSeen } from './handelse.js';

const MAN = { sv: ['jan', 'feb', 'mars', 'april', 'maj', 'juni', 'juli', 'aug', 'sep', 'okt', 'nov', 'dec'], en: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'] };
// «19 dec» / «Dec 19»
export const datumText = (iso) => { const [, m, d] = iso.split('-').map(Number); return LANG === 'en' ? `${MAN.en[m - 1]} ${d}` : `${d} ${(MOD?.MAN || MAN[LANG] || MAN.en)[m - 1]}`; };

const openUrl = (u) => { try { window.open(u, '_blank'); } catch { /* ok */ } };

export function makeMenus(G) {
  let cur = null, arg = null, t0 = 0, time = 0, msg = null, busy = false, flip = null;
  const queue = [];
  const M = {
    get open() { return cur; },
    show(name, a = null) { if (cur && name === 'reward') { queue.push(a); return; }
      // var butiken öppnades (rapporten p3): förra rutan eller scenen, «butik_oppnad:forlust» osv.
      if (name === 'shop') { const pl = { lose: 'forlust', nohints: 'tips_slut', reward: 'erbjudande', win: 'vinst' }[cur] || { house: 'vaxthus', map: 'karta', play: 'tak', start: 'start' }[G.sceneName] || cur || G.sceneName || 'start'; try { window.stats8?.butik?.(pl); } catch { /* ingen statistik */ } } if (cur === 'reward' && arg) queue.unshift(arg); /* en belöningsruta som täcks av en annan ruta visas efteråt */ cur = name; arg = a; t0 = time; msg = null; if (name !== 'win') play('open'); if (name === 'friends') refreshFriends(); },
    hide() { cur = null; arg = null; if (queue.length) M.show('reward', queue.shift()); },
    reward(r) { if (cur) queue.push(r); else M.show('reward', r); },
    draw(c, dt) {
      time += dt;
      if (!cur || !DRAW[cur]) return;
      ui.block(); /* tryck bredvid rutan får inte nå knapparna under */
      // rutan glider upp 14 bildpunkter och studsar (rapporten a3), «Taket räddat!» har en egen
      const el = time - t0, q = Math.min(1, el / 0.22), off = cur === 'win' || q >= 1 ? 0 : Math.round((1 - (1 + 2.2 * (q - 1) ** 3 + 1.2 * (q - 1) ** 2)) * 14);
      if (off) { c.save(); c.translate(0, off); ui.xf = { k: 1, dx: 0, dy: off }; }
      try { DRAW[cur](c); } finally { if (off) { c.restore(); ui.xf = null; } }
    },
  };
  const close = () => { play('close'); M.hide(); };
  const center = (w, h) => [Math.round((ui.W - w) / 2), Math.round(ui.safeT + (ui.H - ui.safeT - ui.safeB - h) / 2)];
  const PW = () => Math.min(ui.W - 10, 216);
  const say = (s) => { msg = { s, t: time }; };
  let armed = null;                                       // vännen som ett första tryck på krysset har pekat ut
  // svaret under en ruta (butiken, menyn): på en egen papperslapp, annars syns det knappt mot taken (köpprovet 23 dec)
  const lapp = (c, x, y, w) => { if (!msg || time - msg.t >= 4) return; const h = paraH(msg.s, w - 16, 'small', 8) + 14; y = Math.min(y, ui.H - h - 6);
    nine(c, 'panel_paper', x, y, w, h, (cc, X, Y, W2, H2) => { cc.fillStyle = C.paper; cc.fillRect(X, Y, W2, H2); }); para(c, msg.s, x + 8, y + 7, w - 16, { align: 'center', color: C.ink, font: 'small', lh: 8 }); };
  const msgLine = (c, x, y, w) => { if (msg && time - msg.t < 4) para(c, msg.s, x, y, w, { align: 'center', color: C.terra2, font: 'small' }); };

  // ---------- vänner ----------
  let fr = { loading: false, err: false, code: '', adding: false };
  async function refreshFriends() { fr.loading = true; fr.err = false; await hello(); const r = await loadFriends(dayNo()); fr.loading = false; fr.err = !r.ok; }

  const DRAW = {
    pause(c) {
      dim(c);
      const w = 150, h = 150, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Paus'), close);
      const b = (i, label, f, o = {}) => button(c, p.x + 6, p.y + 4 + i * 26, p.w - 12, 22, label, f, o);
      b(0, t('Fortsätt'), close);
      b(1, t('Börja om taket'), () => { G.scene.restart?.(); M.hide(); }, { color: 'cream', icon: 'retry' });
      b(2, t('Inställningar'), () => M.show('settings'), { color: 'cream', icon: 'gear' });
      b(3, G.scene?.spec?.egen ? t('Till start') : t('Till kartan'), () => { M.hide(); G.goto(G.scene?.spec?.daily !== undefined || G.scene?.spec?.egen ? 'start' : 'map', G.scene?.spec?.room); }, { color: 'terra', icon: 'city' });
    },

    win(c) {
      const r = arg, el = time - t0, w = PW(), sort = nextUnlock(), kop = !sort && verkstadOppen() ? nastaKop() : null, nu = sort ? { left: sort.left, frac: sort.frac, pris: sort.sp.unlock } : kop ? { left: Math.max(0, kop.pris - save.seeds), frac: Math.min(1, save.seeds / kop.pris), pris: kop.pris } : null, news = G.pendingItems();
      // vägen till växthuset (rapporten u3/m2): första gångerna «Du har frön! Plantera i växthuset», sedan «Lås upp X»
      // när fröna räcker. Rutan är bara så hög som raderna (förut alltid 172, med tomt under knapparna).
      const vx = r.daily || news ? null : !save.tut.vaxthus && save.seeds >= 10 ? { s: t('Du har frön! Plantera i växthuset'), puls: true } : sort && sort.left === 0 ? { s: t('Lås upp {0} i växthuset', t(sort.name)) } : kanKopa() ? { s: t('Wrens verkstad'), verk: true } : null;
      const h = 140 + (news ? 26 : 0) + (vx ? 26 : 0) + (r.daily ? 26 : 0), [x, y0] = center(w, h), y = y0 + Math.round(Math.max(0, 1 - el * 4) * 40);
      dim(c, Math.min(0.45, el));
      const p = panel(c, x, y, w, h, null, null, 'panel_seed');
      nine(c, 'ribbon', x + 14, y - 8, w - 28, 22, (cc, X, Y, W2, H2) => { cc.fillStyle = C.terra; cc.fillRect(X, Y, W2, H2); });
      text(c, t('Taket räddat!'), x + w / 2, y - 4, { font: 'big', align: 'center', color: C.paper, shadow: '#8e2448' });
      // stjärnorna slår in en i taget
      const sx = x + w / 2 - 37;
      for (let i = 0; i < 3; i++) {
        const on = i < r.stars && el > 0.35 + i * 0.3;
        if (on && !r['s' + i]) { r['s' + i] = 1; play('star'); }
        icon(c, 'star_big' + (on ? '' : '_empty'), sx + i * 25, y + 24 - (on && el < 0.5 + i * 0.3 ? 3 : 0));
      }
      const info = r.stars < 3 && r.cap ? t('Guldkannan: {0}/{1}', r.can, r.cap) : r.cap ? t('Guldkannan är full!') : t('Alla krukor blommar!');
      text(c, info, x + w / 2, y + 55, { align: 'center', color: C.ink });
      // fröna och nästa sort i växthuset
      let yy = y + 68;
      icon(c, 'seed', p.x, yy - 3);
      text(c, r.seeds ? t('+{0} frön', r.seeds) : t('Inga nya frön (redan klarat)'), p.x + 18, yy + 1, { color: C.ink });
      if (nu) {
        text(c, nu.left > 0 ? t('{0} kvar', nu.left) : sort ? t('Kan låsas upp!') : '', p.x + p.w - 2, yy + 1, { font: 'small', align: 'right', color: C.terra2 });
        // stapeln fylls med de nya fröna, som flyger dit från «+N frön» (rapporten a4)
        const f0 = r.seeds ? Math.max(0, Math.min(1, (save.seeds - r.seeds) / nu.pris)) : nu.frac, q = Math.max(0, Math.min(1, (el - 1.2) / 0.6));
        if (r.seeds && !r.flog && el > 0.9) { r.flog = 1; G.fly(p.x + 10, yy + 2, p.x + 2 + Math.round((p.w - 4) * nu.frac), yy + 14, 6, 0, 'win'); }
        bar(c, p.x + 2, yy + 13, p.w - 4, f0 + (nu.frac - f0) * q);
        text(c, fit(sort ? t('Nästa sort i växthuset: {0}', t(sort.name)) : t('Nästa mål: {0}', kop.typ === 'tunna' ? t('Regntunnan') : t('3 nya tak')), p.w - 4, 'small'), p.x + 2, yy + 24, { font: 'small', color: C.ink });
      }
      yy += 36;
      if (vx) {
        button(c, p.x + 4, yy, p.w - 8, 22, fit(vx.s, p.w - 30, 'med'), () => { if (vx.verk) { M.show('verkstad', { vinst: r }); return; } M.hide(); G.afterWin(r, 'house'); }, { color: 'green', icon: vx.verk ? 'build' : 'harvest' });
        if (vx.puls && Math.floor(time * 3) % 2) { c.fillStyle = C.sun; c.fillRect(p.x + 2, yy - 2, p.w - 4, 1); c.fillRect(p.x + 2, yy + 23, p.w - 4, 1); c.fillRect(p.x + 2, yy - 2, 1, 26); c.fillRect(p.x + p.w - 3, yy - 2, 1, 26); }
        yy += 26;
      }
      if (news) { button(c, p.x + 4, yy, p.w - 8, 22, t('Skörda i växthuset'), () => { M.hide(); G.goto('house'); }, { color: 'green', icon: 'harvest', dot: true }); yy += 26; }
      if (r.daily) {
        button(c, p.x + 4, yy, (p.w - 12) >> 1, 22, t('Dela'), () => G.shareDaily(r), { color: 'blue', icon: 'share' });
        if (r.vecka && gcState().available) button(c, p.x + 8 + ((p.w - 12) >> 1), yy, (p.w - 12) >> 1, 22, t('Topplistan'), () => { gcKolla(); gcShow('veckans'); }, { color: 'cream', icon: 'trophy' });
        else button(c, p.x + 8 + ((p.w - 12) >> 1), yy, (p.w - 12) >> 1, 22, t('Vänner'), () => { M.hide(); G.afterWin(r, 'start'); if (!cur || cur === 'reward') M.show('friends'); }, { color: 'cream', icon: 'friends' });
        yy += 26;
        button(c, p.x + 4, yy, p.w - 8, 24, t('Klar'), () => { M.hide(); G.afterWin(r, 'start'); }, { color: 'yellow' });
      } else {
        const nxt = G.nextAfter(r.spec);
        button(c, p.x + 4, yy, 38, 24, '', () => { M.hide(); G.afterWin(r, 'map'); }, { color: 'cream', icon: 'city' });
        button(c, p.x + 46, yy, p.w - 50, 24, nxt ? t('Nästa tak') : t('Till kartan'), () => { M.hide(); G.afterWin(r, nxt ? 'next' : 'map'); }, { color: 'yellow', icon: nxt ? 'play' : null });
      }
      lapp(c, p.x, y + h + 4, p.w);
    },

    lose(c) {
      const r = arg, w = PW(), offer = r.erbj ??= r.tries >= 4 && totalSolved() >= 10 && !save.offered['rc_' + r.key] && !r.daily && !r.egen && erbjud('raincoat');
      // vilka krukor som fick för lite (rapporten m6): «Ros: 3 av 7 droppar»
      const torra = (r.need || []).map((nd, i) => (r.pots[i] < nd ? `${t(SPECIES.find((s) => s.id === r.kinds[i])?.name || '')}: ${t('{0} av {1} droppar', r.pots[i], nd)}` : null)).filter(Boolean).slice(0, 2);
      const h = (offer ? 168 : 128) + (torra.length ? 12 : 0), [x, y] = center(w, h);
      dim(c, 0.35);
      const p = panel(c, x, y, w, h, t('Nästan!'), null, 'panel_paper');
      para(c, t('Plantorna fick inte nog med vatten. Vrid några bitar och försök igen.'), p.x, p.y + 2, p.w, { align: 'center', color: C.ink });
      let yy = p.y + 34;
      if (torra.length) { text(c, fit(torra.join(', '), p.w, 'small'), p.x + p.w / 2, yy - 2, { font: 'small', align: 'center', color: C.terra2 }); yy += 12; }
      if (offer) {
        G.st8Once?.('erbjudande_visat:raincoat_forlust');
        nine(c, 'panel_seed', p.x, yy, p.w, 40, (cc, X, Y, W2, H2) => { cc.fillStyle = C.sun; cc.fillRect(X, Y, W2, H2); });
        icon(c, 'raincoat', p.x + 5, yy + 4);
        para(c, t('Fastnat? Regnrocken ger 10 tips och 300 frön.'), p.x + 24, yy + 5, p.w - 30, { font: 'small', color: C.ink, lh: 8 });
        button(c, p.x + p.w - 58, yy + 16, 54, 22, priceText('raincoat') || t('Visa'), () => { save.offered['rc_' + r.key] = 1; persist(); M.show('shop', 'raincoat'); }, { color: 'yellow', font: 'small' });
        yy += 46;
      }
      if (r.egen) {
        // eget tak: inga tips; mitt tak går tillbaka till bygget, en väns till start
        button(c, p.x, yy, p.w, 24, t('Försök igen'), () => { M.hide(); G.scene.restart?.(); }, { color: 'yellow', icon: 'retry' });
        button(c, p.x + 20, yy + 28, p.w - 40, 20, r.egen.mine ? t('Tillbaka till bygget') : t('Till start'), () => { M.hide(); r.egen.mine ? G.goto('play', { egen: { L: egenUtkast(), edit: true } }) : G.goto('start'); }, { color: 'cream', font: 'med' });
        return;
      }
      button(c, p.x, yy, (p.w - 4) >> 1, 24, t('Tips'), () => { M.hide(); G.scene.restart?.(); G.scene.hint?.(); }, { color: 'blue', icon: 'hint' });
      button(c, p.x + ((p.w + 4) >> 1), yy, (p.w - 4) >> 1, 24, t('Försök igen'), () => { M.hide(); G.scene.restart?.(); }, { color: 'yellow', icon: 'retry' });
      button(c, p.x + 20, yy + 28, p.w - 40, 20, t('Till kartan'), () => { M.hide(); G.goto(r.daily ? 'start' : 'map', r.spec?.room); }, { color: 'cream', font: 'med' });
    },

    shop(c) {
      dim(c);
      const LIST = ORDER.filter(synlig), w = PW(), RH = (k) => (k === 'storm' ? 64 : k === 'coats' ? 74 : 54), h = 58 + LIST.reduce((a, k) => a + RH(k), 0) + 44, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Butiken'), close, 'panel_seed');
      let yy = p.y + 2;
      for (const k of LIST) {
        const pr = PRODUCTS[k], own = pr.once && owns(k), big = k === 'storm', hl = arg === k, rowH = RH(k);
        nine(c, big ? 'panel_wood' : 'panel_paper', p.x, yy, p.w, rowH - 4, (cc, X, Y, W2, H2) => { cc.fillStyle = big ? '#e0c890' : C.paper; cc.fillRect(X, Y, W2, H2); });
        if (hl && Math.floor(time * 3) % 2) { c.strokeStyle = C.sun; c.lineWidth = 1; c.strokeRect(p.x + 0.5, yy + 0.5, p.w - 1, rowH - 5); }
        icon(c, pr.icon, p.x + 6, yy + 6);
        text(c, t(pr.name), p.x + 26, yy + 6, { color: big ? C.paper : C.ink, shadow: big ? C.warm : null });
        para(c, t(pr.desc), p.x + 26, yy + 18, p.w - 90, { font: 'small', color: big ? C.cream : C.green3, lh: 8 });
        const bw = 54;
        // garderoben: Wren i rockarna. Köpt: tryck på en för att byta (den gula finns alltid kvar)
        if (k === 'coats') {
          const har = roomOwned('coats'), vis = har ? ROCKAR : ROCKAR.slice(1), cur = har ? save.rock || '' : null;
          vis.forEach((v, i) => {
            const wx = p.x + 26 + i * 27, wy = yy + 36, sp = wrenBild('wren', v);
            if (v === cur) { c.fillStyle = C.sun; c.fillRect(wx - 1, wy - 1, 26, 34); }
            if (sp?.img) c.drawImage(sp.img, 0, 0, sp.w, sp.h, wx, wy, sp.w, sp.h);
            if (har) ui.hit(wx - 1, wy - 1, 26, 34, () => { save.rock = v; persist(); G.setRock(v); play('click'); G.st8Once?.('rock_bytt'); });
          });
        }
        if (own) { icon(c, 'check', p.x + p.w - 36, yy + rowH - 30); }
        else button(c, p.x + p.w - bw - 5, yy + rowH - 33, bw, 22, canBuy() ? (priceText(k) || t('Köp')) : t('I appen'), async () => {
          if (busy) return; busy = true; const r = await buy(k); busy = false;
          if (r === 'ok') { play('buy'); if (cur === 'shop') { cur = null; arg = null; } /* annars väntar «Tack!» bakom butiken */ G.onBought(k); } else if (r === 'web') say(t('Köpen finns i iPhone-appen.')); else if (r === 'pending') say(t('Köpet väntar på godkännande.')); else if (r === 'error') say(t('Köpet gick inte igenom. Försök igen.'));
        }, { color: big ? 'yellow' : 'green', font: 'med', disabled: !canBuy() && false });
        yy += rowH;
      }
      button(c, p.x + 20, yy + 2, p.w - 40, 20, t('Återställ köp'), async () => { const r = await restore(); say(r === 'web' ? t('Köpen finns i iPhone-appen.') : r === 'error' ? t('Det gick inte att nå App Store.') : r > 0 ? t('Dina köp är tillbaka!') : t('Inga köp att återställa.')); if (r > 0) G.onBought(null); }, { color: 'cream', icon: 'restore' });
      para(c, t('Engångsköp – inga prenumerationer. Köpen följer ditt Apple-konto.'), p.x, yy + 27, p.w, { font: 'small', align: 'center', color: C.warm, lh: 8 });
      lapp(c, p.x, y + h + 4, p.w);
    },

    // Wrens verkstad (balansen 23 dec): det fröna räcker till. Regntunnan, tre nya tak i en bakgård, ett extra tips.
    // arg: { vinst } = tillbaka till «Taket räddat!» när rutan stängs, { gard } = visa just den bakgården
    verkstad(c) {
      dim(c);
      const back = arg?.vinst, stang = () => { if (back) { play('close'); M.show('win', back); } else close(); };
      const l = save.tunna | 0, tp = tunnaPris(), full = tp === null;
      const gId = arg?.gard && gardLage(arg.gard) === 'ok' ? arg.gard : nastaGard()?.id || null, gp = gardPris(), hp = tipsPris();
      const alla = gardar().every((k) => gardLage(k.id) === 'full'), nasta = gardar().find((k) => gardLage(k.id) === 'last');
      const nu3 = seedsFor(3, true), sen = Math.round(35 * tunnaGanger(l + 1));
      const rader = [
        { ic: 'umbrella', namn: t('Regntunnan'), s: (full ? t('Ett nytt tak med tre stjärnor ger {0} frön.', nu3) : t('Ett nytt tak med tre stjärnor ger {0} frön. Nästa nivå: {1}.', nu3, sen)), hoger: t('Nivå {0} av {1}', l, TUNNA_MAX), pris: tp, kop: () => { if (!kopTunna()) return false; play('gift'); G.st8Once?.('tunna_kopt'); say(t('Regntunnan är nu på nivå {0}!', save.tunna)); return true; } },
        { ic: 'city', namn: gId ? t(gardKvarter(gId).name) : t('Bakgården'), s: gId ? t('3 nya tak i bakgården. {0} av {1} är öppna.', gardTak(gId), levelCount(gId)) : alla ? t('Alla bakgårdar är öppna!') : t('Klara {0} tak i {1}, så öppnas bakgården.', GARD_KRAV, t(nasta.name)), pris: gId ? gp : null, kop: () => { if (!kopGard(gId)) return false; play('kvarter'); G.st8Once?.('gard_oppnad'); M.hide(); M.reward({ icon: 'city', title: t('3 nya tak'), text: t('Nu finns det fler tak att rädda i bakgården.'), go: () => G.goto('map', gId) }); return true; } },
        { ic: 'hint', namn: t('Ett tips'), s: t('Visar en bit som står fel. Priset börjar om i morgon.'), pris: hp, kop: () => { if (!kopTips()) return false; play('gift'); say(t('{0} tips', save.hints)); return true; } },
      ];
      const w = PW(), RH = rader.map((r) => 50 + paraH(r.s, w - 18 - 34, 'small', 8)), h = 56 + RH.reduce((a, b) => a + b, 0), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Wrens verkstad'), stang, 'panel_seed');
      icon(c, 'seed', p.x + 2, p.y - 3); text(c, t('{0} frön', save.seeds), p.x + 21, p.y + 1, { color: C.ink });
      let yy = p.y + 15;
      rader.forEach((r, i) => {
        const rh = RH[i] - 4;
        nine(c, 'panel_paper', p.x, yy, p.w, rh, (cc, X, Y, W2, H2) => { cc.fillStyle = C.paper; cc.fillRect(X, Y, W2, H2); });
        icon(c, r.ic, p.x + 6, yy + 6);
        const hw = r.hoger ? tw(r.hoger, 'small') + 6 : 0;
        text(c, fit(r.namn, p.w - 34 - hw), p.x + 26, yy + 7, { color: C.ink });
        if (r.hoger) text(c, r.hoger, p.x + p.w - 7, yy + 9, { font: 'small', align: 'right', color: C.terra2 });
        para(c, r.s, p.x + 26, yy + 19, p.w - 34, { font: 'small', color: C.green3, lh: 8 });
        if (r.pris !== null) button(c, p.x + p.w - 78, yy + rh - 26, 72, 21, String(r.pris), () => { if (!r.kop()) { play('fel'); say(t('Du behöver {0} frön. Klara fler tak!', r.pris)); window.balans8?.valutaSlut(); } }, { color: save.seeds >= r.pris ? 'yellow' : 'cream', icon: 'seed', font: 'med', sound: false });
        else if (r.ic === 'umbrella' || alla) icon(c, 'check', p.x + p.w - 24, yy + rh - 24);
        yy += RH[i];
      });
      msgLine(c, p.x, yy, p.w);
    },

    gift(c) {
      dim(c);
      const w = PW(), h = 222, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Dagens gåva'), close, 'panel_paper');
      const ready = giftReady(), n = speldagar();
      // speldagarna: räknas aldrig ner, så inget frysskydd behövs
      icon(c, 'streak', p.x + 2, p.y);
      text(c, n === 1 ? t('1 speldag') : t('{0} speldagar', n), p.x + 21, p.y + 1, { color: C.ink });
      const nm = nextMilestone(n);
      text(c, nm ? t('Dag {0}: {1}', nm.n, nm.seeds ? t('{0} frön', nm.seeds) : t('{0} tips', nm.tips)) : t('Du har klarat alla svitens mål!'), p.x + 21, p.y + 11, { font: 'small', color: C.green3 });
      // sju kort
      const cw = 30, gap = Math.floor((p.w - 4 * cw) / 3), ix = gv.ix % 7;
      CARDS.forEach((cd, i) => {
        const row = i < 4 ? 0 : 1, col = i < 4 ? i : i - 4, bx = p.x + (row ? Math.round((p.w - 3 * cw - 2 * gap) / 2) : 0) + col * (cw + gap), by = p.y + 26 + row * 46;
        const taken = ready ? i < ix : i < ix || (ix === 0 && !ready), today = ready && i === ix;
        const lift = today ? Math.round(Math.sin(time * 4) * 1.5) : 0;
        // kortet vänds när gåvan tas (rapporten a6): det smalnar av och blir brett igen, med gnistor
        const fl = flip && flip.i === i ? time - flip.t0 : 9;
        if (fl < 0.6) for (let k = 0; k < 4; k++) draw(c, 'sparkle', bx + 11 + Math.cos(k * 1.6 + fl * 6) * 18, by + 16 + Math.sin(k * 1.6 + fl * 6) * 20, Math.floor(time * 8 + k));
        if (fl < 0.3) { const fw = Math.max(2, Math.round(cw * Math.abs(Math.cos((fl / 0.3) * Math.PI)))); ui.clip(c, bx + ((cw - fw) >> 1), by - 2, fw, 44); }
        draw(c, taken ? 'card_taken' : today ? 'card_today' : cd.big ? 'card_big' : 'card', bx, by + lift) || (c.fillStyle = taken ? C.cream2 : today ? C.sun : C.cream, c.fillRect(bx, by, cw, 40));
        if (!taken) {
          const ic = cd.mystery ? 'gift' : cd.tips && cd.seeds ? 'trophy' : cd.tips ? 'drop' : 'seed';
          icon(c, ic, bx + 7, by + 8 + lift);
          text(c, cd.mystery ? '?' : cd.tips ? '+' + cd.tips : '+' + cd.seeds, bx + 15, by + 27 + lift, { align: 'center', font: 'small', color: C.ink });
        }
        text(c, String(i + 1), bx + 3, by + 3 + lift, { font: 'small', color: taken ? C.grey : C.green3 });
        if (fl < 0.3) ui.unclip(c);
      });
      const by = p.y + 26 + 92 + 6;
      if (ready) button(c, p.x + 14, by, p.w - 28, 26, t('Ta emot'), () => {
        const i0 = gv.ix % 7, r = claim(); if (!r) return;
        play('gift'); flip = { i: i0, t0: time };
        // fröna flyger till räknaren på startskärmen (rapporten a4)
        if (r.seeds && G.seedChip) G.fly(p.x + p.w / 2, by + 10, G.seedChip[0], G.seedChip[1], 6, r.seeds);
        const bits = [];
        if (r.tips) bits.push(t('{0} tips', r.tips)); if (r.seeds) bits.push(t('+{0} frön', r.seeds));
        say(bits.join(' • '));
        if (r.milestone) M.reward({ icon: 'streak', title: t('{0} speldagar!', r.dagar), text: r.milestone.seeds ? t('Wren ger dig {0} extra frön.', r.milestone.seeds) : t('Du får {0} extra tips.', r.milestone.tips) });
        G.st8Once?.('gava_tagen');
        gcKolla();
      }, { icon: 'gift' });
      else text(c, t('Kom tillbaka i morgon för nästa kort!'), p.x + p.w / 2, by + 8, { align: 'center', color: C.green3 });
      msgLine(c, p.x, by + 30, p.w);
    },

    settings(c) {
      dim(c);
      const rows = [
        [t('Musik'), !isMusicOff(), () => setMusicOff(!isMusicOff()), 'music'],
        [t('Ljud'), !isMuted(), () => setMuted(!isMuted()), 'sound'],
        ...(notisAvailable() ? [[t('Notiser'), notisOn(), () => setNotis(!notisOn()), 'bell']] : []),
      ];
      const gc = gcState().available, w = PW(), h = 40 + rows.length * 24 + (gc ? 8 : 7) * 24 + 16, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Inställningar'), close);
      let yy = p.y + 2;
      for (const [label, on, f, ic] of rows) {
        icon(c, ic, p.x + 2, yy + 2);
        text(c, label, p.x + 22, yy + 7, { color: C.ink });
        button(c, p.x + p.w - 44, yy, 44, 20, on ? t('På') : t('Av'), f, { color: on ? 'green' : 'cream', font: 'med' });
        yy += 24;
      }
      const b = (label, f, o = {}) => { button(c, p.x + 4, yy, p.w - 8, 20, label, f, { color: 'cream', font: 'med', ...o }); yy += 24; };
      b((SPRAK.find(([i]) => i === LANG) || SPRAK[0])[1], () => M.show('sprak'), { icon: 'globe' });
      if (gc) b('Game Center', () => { gcKolla(); gcShow('dashboard'); }, { icon: 'trophy' });
      b(t('Fler spel från 8bitcat'), () => { G.loadMore?.().catch(() => {}); M.show('more'); }, { icon: 'more' });
      b(t('Visa guiden igen'), () => { save.tut = {}; persist(); M.hide(); G.goto('play', { room: 'k1', index: 0 }); }, { icon: 'book' });
      b(t('Betygsätt spelet'), () => openUrl(`https://apps.apple.com/app/id${APP_STORE_ID}?action=write-review`), { icon: 'heart' });
      b(t('Återställ köp'), async () => { const r = await restore(); say(r === 'web' ? t('Köpen finns i iPhone-appen.') : r === 'error' ? t('Det gick inte att nå App Store.') : r > 0 ? t('Dina köp är tillbaka!') : t('Inga köp att återställa.')); if (r > 0) G.onBought(null); }, { icon: 'restore' });
      b(t('Integritet och support'), () => openUrl(WEB + 'privacy.html'), { icon: 'info' });
      b(t('Börja om från början'), () => M.show('confirm'), { icon: 'trowel' });
      text(c, 'v' + VERSION, p.x + p.w / 2, yy, { font: 'small', align: 'center', color: C.grey });
      lapp(c, p.x, y + h + 4, p.w);   // svaret på «Återställ köp»
    },

    confirm(c) {
      dim(c);
      const w = 170, h = 110, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Börja om?'), close);
      para(c, t('Alla stjärnor, frön och hela växthuset försvinner. Köp och sviten finns kvar.'), p.x, p.y + 2, p.w, { align: 'center', color: C.ink });
      button(c, p.x, p.y + p.h - 24, (p.w - 4) >> 1, 22, t('Nej'), close, {});
      button(c, p.x + ((p.w + 4) >> 1), p.y + p.h - 24, (p.w - 4) >> 1, 22, t('Börja om'), () => { resetSave(); M.hide(); G.goto('start'); }, { color: 'terra' });
    },

    // språkväljaren: alla 15 språk, det valda markerat; ett tryck byter och laddar om
    sprak(c) {
      dim(c);
      const w = PW(), rowH = 27, vis = Math.min(SPRAK.length, Math.floor((ui.H - ui.safeT - ui.safeB - 70) / rowH)), h = 36 + vis * rowH, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Språk'), close);
      const sc = ui.scroll('sprak', p.x, p.y, p.w, vis * rowH, SPRAK.length * rowH);
      ui.clip(c, p.x, p.y, p.w, vis * rowH);
      SPRAK.forEach(([id, namn], i) => {
        const yy = p.y + i * rowH - Math.round(sc.y);
        if (yy < p.y - rowH || yy > p.y + vis * rowH) return;
        const valt = id === LANG;
        if (valt) { c.fillStyle = C.cream2; c.fillRect(p.x + 2, yy + 1, p.w - 4, rowH - 2); }
        text(c, namn, p.x + 10, yy + 9, { color: C.ink });
        if (valt) text(c, '✓', p.x + p.w - 16, yy + 9, { color: C.green3 });
        c.fillStyle = C.cream2; c.fillRect(p.x + 6, yy + rowH - 1, p.w - 12, 1);
        ui.hit(p.x, yy, p.w, rowH, () => { if (!valt) setLang(id); else M.hide(); });
      });
      ui.unclip(c);
    },

    more(c) {
      dim(c);
      const list = G.moreList || MORE.filter((m) => !m.only || m.only === LANG).map((m) => ({ id: m.id, namn: m[LANG] || m.en, url: moreUrl(m.id) }));
      const w = PW(), rowH = 28, vis = Math.min(list.length, Math.floor((ui.H - ui.safeT - ui.safeB - 70) / rowH)), h = 36 + vis * rowH, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Fler spel'), close);
      const sc = ui.scroll('more', p.x, p.y, p.w, vis * rowH, list.length * rowH);
      ui.clip(c, p.x, p.y, p.w, vis * rowH);
      list.forEach((m, i) => {
        const yy = p.y + i * rowH - Math.round(sc.y);
        if (yy < p.y - rowH || yy > p.y + vis * rowH) return;
        const im = G.moreIcons[m.id];
        if (im) c.drawImage(im, p.x + 2, yy + 2, 24, 24); else { c.fillStyle = C.cream2; c.fillRect(p.x + 2, yy + 2, 24, 24); }
        text(c, fit(m.namn, p.w - 52), p.x + 31, yy + 10, { color: C.ink });
        icon(c, 'arrow_r', p.x + p.w - 18, yy + 6);
        c.fillStyle = C.cream2; c.fillRect(p.x + 30, yy + rowH - 1, p.w - 32, 1);
        ui.hit(p.x, yy, p.w, rowH, () => { G.st8Once?.('flerspel_tryck'); openUrl(m.url || moreUrl(m.id)); });
      });
      ui.unclip(c);
    },

    friends(c) {
      dim(c);
      const w = PW(), h = Math.min(ui.H - ui.safeT - ui.safeB - 30, 300), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Vänner'), close);
      if (fr.adding) return DRAW.friendCode(c, p);
      // jag
      nine(c, 'panel_dark', p.x, p.y, p.w, 30, (cc, X, Y, W2, H2) => { cc.fillStyle = C.ink; cc.fillRect(X, Y, W2, H2); });
      text(c, V.namn ? nameText(V.namn) : t('Du'), p.x + 6, p.y + 6, { color: C.cream });
      text(c, V.kod ? t('Din vänkod: {0}', V.kod) : t('Ingen kontakt med servern'), p.x + 6, p.y + 18, { font: 'small', color: C.leaf });
      const done = dailyDone();
      if (done) text(c, fmtTime(done.t), p.x + p.w - 6, p.y + 11, { align: 'right', color: C.sun2 });
      // listan
      const top = p.y + 36, lh = 22, listH = p.h - 36 - 54;
      const list = V.lista || [];
      if (!list.length) para(c, fr.loading ? t('Hämtar …') : t('Lägg till en vän med vänkoden, så ser ni varandras tid på dagens skur.'), p.x + 4, top + 8, p.w - 8, { align: 'center', color: C.green3 });
      const sc = ui.scroll('friends', p.x, top, p.w, listH, list.length * lh);
      ui.clip(c, p.x, top, p.w, listH);
      list.forEach((f, i) => {
        const yy = top + i * lh - Math.round(sc.y);
        c.fillStyle = f.inne ? C.green2 : C.sand; c.fillRect(p.x + 2, yy + 7, 5, 5);
        text(c, fit(nameText(f.namn), p.w - 70), p.x + 11, yy + 3, { color: C.ink });
        text(c, f.svit > 1 ? t('{0} dagar i rad', f.svit) : f.kod, p.x + 11, yy + 13, { font: 'small', color: C.grey });
        if (f.dagens) { text(c, fmtTime(f.dagens.t), p.x + p.w - 20, yy + 4, { align: 'right', color: C.ink }); for (let k = 0; k < f.dagens.s; k++) draw(c, 's_star', p.x + p.w - 50 + k * 10, yy + 12); }
        else text(c, '–', p.x + p.w - 22, yy + 6, { align: 'right', color: C.grey });
        ui.hit(p.x + p.w - 22, yy, 24, lh, async () => { if (armed !== f.kod) { armed = f.kod; say(t('Tryck en gång till för att ta bort vännen.')); return; } armed = null; await removeFriend(f.kod); refreshFriends(); }, { sound: 'dig' });
        icon(c, 'cross', p.x + p.w - 13, yy + 6) ;
        c.fillStyle = C.cream2; c.fillRect(p.x + 2, yy + lh - 1, p.w - 4, 1);
      });
      ui.unclip(c);
      const by = p.y + p.h - 50;
      button(c, p.x, by, (p.w - 4) >> 1, 22, t('Lägg till'), () => { fr.adding = true; fr.code = ''; msg = null; }, { icon: 'plus', font: 'med' });
      button(c, p.x + ((p.w + 4) >> 1), by, (p.w - 4) >> 1, 22, t('Bjud in'), () => G.shareInvite(), { color: 'blue', icon: 'share', font: 'med', disabled: !V.kod });
      msgLine(c, p.x, by + 27, p.w);
      if (fr.err && !msg) text(c, t('Ingen kontakt med servern just nu.'), p.x + p.w / 2, by + 30, { font: 'small', align: 'center', color: C.grey });
    },
    // eget litet tangentbord för vänkoden (inga systemrutor)
    friendCode(c, p) {
      text(c, t('Skriv din väns kod'), p.x + p.w / 2, p.y + 2, { align: 'center', color: C.ink });
      const bw = 20;
      for (let i = 0; i < 6; i++) { const bx = Math.round(p.x + p.w / 2 - 3 * (bw + 2) + i * (bw + 2)); nine(c, 'panel_dark', bx, p.y + 16, bw, 24, (cc, X, Y, W2, H2) => { cc.fillStyle = C.ink; cc.fillRect(X, Y, W2, H2); }); if (fr.code[i]) text(c, fr.code[i], bx + bw / 2, p.y + 22, { font: 'big', align: 'center', color: C.sun2 }); }
      const keys = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', cols = 6, kw = Math.floor(p.w / cols), ky = p.y + 50;   // sex i bredd: 44 pt breda tangenter (rapporten u5)
      [...keys].forEach((k, i) => { const kx = p.x + Math.round((p.w - cols * kw) / 2) + (i % cols) * kw, yy = ky + ((i / cols) | 0) * 24; button(c, kx, yy, kw - 1, 22, k, () => { if (fr.code.length < 6) fr.code += k; }, { color: 'cream', font: 'med' }); });
      const by = ky + Math.ceil(keys.length / cols) * 24 + 6;
      button(c, p.x, by, 44, 22, '', () => { fr.code = fr.code.slice(0, -1); }, { color: 'cream', icon: 'arrow_l' });
      button(c, p.x + 48, by, p.w - 96, 22, t('Lägg till'), async () => {
        if (busy) return; busy = true; const r = await addFriend(fr.code); busy = false;
        if (r.ok) { play('gift'); fr.adding = false; save.van = 1; persist(); gcKolla(); say(t('{0} är nu din vän!', nameText(r.van.namn))); refreshFriends(); }
        else say(r.fel === 'okand_kod' ? t('Den koden finns inte.') : r.fel === 'egen_kod' ? t('Det där är din egen kod.') : r.fel === 'for_manga' ? t('Vänlistan är full.') : t('Ingen kontakt med servern just nu.'));
      }, { disabled: fr.code.length !== 6, font: 'med' });
      button(c, p.x + p.w - 44, by, 44, 22, '', () => { fr.adding = false; }, { color: 'terra', icon: 'close' });
      msgLine(c, p.x, by + 28, p.w);
    },

    notis(c) {
      dim(c);
      const w = PW(), s = t('Ska jag säga till när det regnar på ett nytt tak och när växthuset är moget? Högst två påminnelser om dagen.'), h = 74 + paraH(s, w - 70), [x, y] = center(w, h);
      nine(c, 'bubble', x, y, w, h); ui.block(x, y, w, h);
      draw(c, 'wren_face_happy', x + 6, y + 8);
      para(c, s, x + 52, y + 10, w - 62, { color: C.ink });
      button(c, x + 8, y + h - 30, (w - 22) >> 1, 22, t('Inte nu'), () => { declineAsk(); M.hide(); }, { color: 'cream', font: 'med' });
      button(c, x + 14 + ((w - 22) >> 1), y + h - 30, (w - 22) >> 1, 22, t('Ja tack'), () => { M.hide(); askOnce(); }, { icon: 'bell', font: 'med' });
    },

    nohints(c) {
      dim(c);
      // Regnrocken från tak 6 (rapporten p4: förut tak 10, och då har de flesta redan slutat)
      const w = 180, offer = totalSolved() >= 5 && (erbjudVisat() === 'raincoat' || erbjud('raincoat')), h = offer ? 132 : 104, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Tipsen är slut'), close);
      icon(c, 'hint', p.x + p.w / 2 - 8, p.y);
      para(c, t('Regnliljor i växthuset och dagens gåva ger nya tips.'), p.x, p.y + 20, p.w, { align: 'center', color: C.ink });
      if (offer) G.st8Once?.('erbjudande_visat:raincoat_tips_slut');
      if (offer) button(c, p.x + 6, p.y + p.h - 50, p.w - 12, 22, t('Regnrock: 10 tips'), () => M.show('shop', 'raincoat'), { color: 'yellow', icon: 'raincoat', font: 'med' });
      button(c, p.x + 30, p.y + p.h - 24, p.w - 60, 22, t('Till växthuset'), () => { M.hide(); G.goto('house'); }, { font: 'med', color: 'green', icon: 'home' });
    },

    // Bygg ditt eget tak (rapporten s7): bygga, spela en väns kod
    egen(c) {
      dim(c);
      const w = PW(), h = 168, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Egna tak'), close);
      icon(c, 'build', p.x + p.w / 2 - 8, p.y);
      para(c, t('Bygg ett eget tak och dela koden. Din vän får försöka rädda det.'), p.x + 2, p.y + 20, p.w - 4, { align: 'center', color: C.ink });
      button(c, p.x + 6, p.y + 62, p.w - 12, 26, t('Bygg ett tak'), () => { M.hide(); G.st8Once?.('eget_tak_bygg'); G.goto('play', { egen: { L: egenUtkast(), edit: true } }); }, { color: 'yellow', icon: 'build' });
      button(c, p.x + 6, p.y + 92, p.w - 12, 26, t('Spela en väns kod'), () => {
        let s = null; try { s = window.prompt(t('Klistra in koden från din vän'), ''); } catch { /* ok */ }
        if (!s) return;
        const L = egenAvkoda(s);
        if (!L) { play('fel'); say(t('Den koden fungerar inte. Kopiera hela meddelandet och försök igen.')); return; }
        M.hide(); G.st8Once?.('eget_tak_kod'); G.goto('play', { egen: { L, kod: egenHitta(s) } });
      }, { color: 'blue', icon: 'friends' });
      msgLine(c, p.x, p.y + 124, p.w);
    },
    egenTom(c) {
      dim(c);
      const w = 170, h = 100, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Börja om?'), close);
      para(c, t('Allt på taket tas bort.'), p.x, p.y + 6, p.w, { align: 'center', color: C.ink });
      button(c, p.x, p.y + p.h - 24, (p.w - 4) >> 1, 22, t('Nej'), close, {});
      button(c, p.x + ((p.w + 4) >> 1), p.y + p.h - 24, (p.w - 4) >> 1, 22, t('Ja'), () => { M.hide(); const L = egenTomt(); egenSpara(L); G.goto('play', { egen: { L, edit: true } }); }, { color: 'terra' });
    },
    // ett eget tak räddat: mitt tak kan delas, en väns tak leder till bygget
    egenvinst(c) {
      const r = arg, w = PW(), mine = !!r.egen?.mine, h = mine ? 176 : 150, [x, y] = center(w, h);
      dim(c, 0.35);
      const p = panel(c, x, y, w, h, t('Taket räddat!'), null, 'panel_paper');
      stars(c, p.x + p.w / 2 - 25, p.y + 4, r.stars);
      para(c, mine ? (r.egen.latt ? t('Ditt tak fungerar, men alla lägen räddar det. Gör det svårare, eller dela det ändå.') : t('Ditt tak fungerar! Dela koden, så får en vän försöka.')) : t('Du räddade din väns tak på {0}.', fmtTime(r.secs)), p.x + 2, p.y + 30, p.w - 4, { align: 'center', color: C.ink });
      let yy = p.y + p.h - (mine ? 80 : 54);
      if (mine) { button(c, p.x + 6, yy, p.w - 12, 24, t('Dela koden'), () => { G.st8Once?.('eget_tak_delat'); G.share(t('Klarar du mitt tak i Raingutter Gardens? Öppna Egna tak och klistra in koden: {0}', r.egen.kod)); }, { color: 'yellow', icon: 'share' }); yy += 28; }
      button(c, p.x + 6, yy, p.w - 12, 22, mine ? t('Bygg vidare') : t('Bygg ett eget tak'), () => { M.hide(); G.goto('play', { egen: { L: egenUtkast(), edit: true } }); }, { color: 'cream', icon: 'build', font: 'med' });
      button(c, p.x + 6, yy + 26, p.w - 12, 22, t('Till start'), () => { M.hide(); G.goto('start'); }, { color: 'cream', icon: 'home', font: 'med' });
    },

    // Veckans storm (rapporten s6): ett svårt tak i veckan, samma för alla, med tiden i Game Center
    vecka(c) {
      dim(c);
      const no = weekNo(), d = veckaDone(no), gc = gcState().available, w = PW(), h = 150 + (gc ? 26 : 0), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Veckans storm'), close);
      icon(c, 'storm', p.x + p.w / 2 - 8, p.y);
      para(c, t('Ett svårt tak i veckan med få droppar över. Samma tak för alla, och den snabbaste tiden hamnar i topplistan.'), p.x + 2, p.y + 20, p.w - 4, { align: 'center', color: C.ink });
      const kvar = 7 - ((dayNo() + 1) % 7);
      text(c, d ? t('Din bästa tid: {0}', fmtTime(d.t)) + '  ' + '★'.repeat(d.stars) : t('{0} frön första gången', veckaFron()), p.x + p.w / 2, p.y + 66, { align: 'center', color: d ? C.green3 : C.terra2 });
      text(c, kvar === 1 ? t('Nytt tak i morgon') : t('Nytt tak om {0} dagar', kvar), p.x + p.w / 2, p.y + 80, { font: 'small', align: 'center', color: C.ink });
      let yy = p.y + p.h - (gc ? 52 : 26);
      if (gc) { button(c, p.x + 6, yy, p.w - 12, 22, t('Topplistan'), () => { gcKolla(); gcShow('veckans'); }, { color: 'cream', icon: 'trophy', font: 'med' }); yy += 26; }
      button(c, p.x + 6, yy, p.w - 12, 24, d ? t('Spela igen') : t('Spela'), () => { M.hide(); G.st8Once?.('veckans_start'); G.goto('play', { vecka: no }); }, { color: 'yellow', icon: 'play' });
    },

    // Julskurarna (js/handelse.js): dagens julgåva, dagens utmaning och julrosen
    event(c) {
      dim(c); markSeen();
      const H0 = handelse(), act = eventActive(), soon = eventSoon();
      const w = PW(), h = act ? 196 : 150, [x, y] = center(w, h), p = panel(c, x, y, w, h, t(tema().namn), close, 'panel_paper');
      for (let i = 0; i < 14; i++) { const fx = (i * 37 + time * (8 + (i % 3) * 3)) % (w - 6), fy = (i * 23 + time * (10 + (i % 4) * 2)) % (h - 6); c.fillStyle = C.paper; c.fillRect(Math.round(x + 3 + fx), Math.round(y + 3 + fy), 1, 1); }
      if (!act) {
        para(c, soon ? t(tema().snart, datumText(H0.start), H0.dagar) : t(tema().over), p.x + 2, p.y + 4, p.w - 4, { align: 'center', color: C.ink });
        if (soon) text(c, daysUntil() === 1 ? t('I morgon!') : t('Om {0} dagar', daysUntil()), p.x + p.w / 2, p.y + 62, { font: 'big', align: 'center', color: C.terra2 });
        button(c, p.x + 30, p.y + p.h - 26, p.w - 60, 22, t('Fint!'), close, { font: 'med' });
        return;
      }
      const d = eventDayNo(), left = daysLeft();
      text(c, t('Dag {0} av {1}', d + 1, H0.dagar) + ' • ' + (left === 1 ? t('sista dagen') : t('{0} dagar kvar', left)), p.x + p.w / 2, p.y + 1, { font: 'small', align: 'center', color: C.green3 });
      // dagarna: en prick per dag (fylld = gåvan hämtad)
      const dw = Math.min(12, Math.floor((p.w - 4) / H0.dagar)), dx0 = p.x + ((p.w - dw * H0.dagar) >> 1), e = save.event || { gava: {} };
      for (let i = 0; i < H0.dagar; i++) { c.fillStyle = C.ink; c.fillRect(dx0 + i * dw + 1, p.y + 11, dw - 2, 6); c.fillStyle = e.gava?.[i] ? C.terra : i === d ? C.sun : i < d ? C.grey : C.cream2; c.fillRect(dx0 + i * dw + 2, p.y + 12, dw - 4, 4); }
      // 1) dagens julgåva
      let yy = p.y + 22;
      const g = giftFor(d), gr = giftReadyEv();
      nine(c, 'panel_seed', p.x, yy, p.w, 46, (cc, X, Y, W2, H2) => { cc.fillStyle = C.cream; cc.fillRect(X, Y, W2, H2); });
      icon(c, 'gift', p.x + 5, yy + 5);
      text(c, t(tema().gava), p.x + 24, yy + 6, { color: C.ink });
      text(c, [g.seeds ? t('+{0} frön', g.seeds) : '', g.tips ? t('{0} tips', g.tips) : ''].filter(Boolean).join(' • '), p.x + 24, yy + 18, { font: 'small', color: C.green3 });
      if (gr) button(c, p.x + p.w - 66, yy + 18, 62, 22, t('Ta emot'), () => { const r = claimGift(); if (!r) return; play('gift'); say([r.seeds ? t('+{0} frön', r.seeds) : '', r.tips ? t('{0} tips', r.tips) : ''].filter(Boolean).join(' • ')); G.st8Once?.('jul_gava'); }, { font: 'med', color: 'yellow' });
      else { icon(c, 'check', p.x + p.w - 22, yy + 20); text(c, t('Ny i morgon'), p.x + p.w - 26, yy + 32, { font: 'small', align: 'right', color: C.grey }); }
      // 2) dagens utmaning
      yy += 50;
      const ch = challenge();
      nine(c, 'panel_seed', p.x, yy, p.w, 58, (cc, X, Y, W2, H2) => { cc.fillStyle = C.cream; cc.fillRect(X, Y, W2, H2); });
      icon(c, 'umbrella', p.x + 5, yy + 5);
      text(c, t('Dagens utmaning'), p.x + 24, yy + 6, { color: C.ink });
      text(c, fit(t('Rädda {0} tak i dag', GOAL), p.w - 30, 'small'), p.x + 24, yy + 18, { font: 'small', color: C.green3 });
      text(c, `${ch.n}/${ch.mal}`, p.x + p.w - 6, yy + 6, { align: 'right', color: C.ink }); bar(c, p.x + 6, yy + 34, p.w - 80, ch.n / ch.mal);
      if (ch.tagen) { icon(c, 'check', p.x + p.w - 22, yy + 36); }
      else if (ch.klar) button(c, p.x + p.w - 66, yy + 32, 62, 22, t('Hämta'), () => { const r = claimChallenge(); if (!r) return; play('star'); say(t('+{0} frön', r.seeds) + ' • ' + t('{0} tips', r.tips)); G.st8Once?.(tema().fx === 'petals' ? 'var_utmaning' : 'jul_utmaning'); if (r.ros) M.reward({ sprite: 'gplant_' + tema().sort, frame: 3, title: t('Ny sort: {0}', t(tema().sortNamn)), text: t(tema().ny), go: () => G.goto('house') }); }, { font: 'med', color: 'yellow', dot: true });
      else button(c, p.x + p.w - 66, yy + 32, 62, 22, t('Spela'), () => { M.hide(); G.playNext(); }, { font: 'med', icon: 'play' });
      text(c, t('Belöning: {0} frön och {1} tips', PRIZE.seeds, PRIZE.tips), p.x + 6, yy + 43, { font: 'small', color: C.grey });
      // 3) julrosen
      yy += 62;
      const k = Math.min(ROSE_AT, challengesDone());
      draw(c, 'icon_g_' + tema().sort, p.x + 4, yy + 2) || icon(c, 'plant', p.x + 4, yy + 2);
      if (roseOwned()) para(c, t(tema().har), p.x + 26, yy + 5, p.w - 30, { color: C.ink });
      else { text(c, fit(t(tema().mal, ROSE_AT), p.w - 30, 'small'), p.x + 26, yy + 2, { font: 'small', color: C.ink }); bar(c, p.x + 26, yy + 12, p.w - 60, k / ROSE_AT); text(c, `${k}/${ROSE_AT}`, p.x + p.w - 4, yy + 12, { font: 'small', align: 'right', color: C.ink }); }
      lapp(c, p.x, y + h + 4, p.w);
    },

    reward(c) {
      dim(c);
      const r = arg, w = 176, h = 132, [x, y] = center(w, h), el = time - t0;
      const p = panel(c, x, y, w, h, null, null, 'panel_seed');
      // glitter
      for (let i = 0; i < 6; i++) { const a = i * 1.05 + time * 0.8, rr = 34 + Math.sin(time * 2 + i) * 4; draw(c, 'sparkle', x + w / 2 + Math.cos(a) * rr - 4, y + 34 + Math.sin(a) * 18 - 4, Math.floor(time * 6 + i)); }
      const bob = Math.round(Math.max(0, 1 - el * 3) * -10);
      if (r.sprite) { const s = spr(r.sprite); if (s) draw(c, r.sprite, x + ((w - s.w) >> 1), y + 44 - s.h + bob, r.frame ?? Math.floor(time * (s.fps || 4))); }
      else icon(c, r.icon || 'gift', x + w / 2 - 8, y + 22 + bob);
      { const tf = tw(r.title, 'big') > w - 12 ? 'med' : 'big'; text(c, fit(r.title, w - 12, tf), x + w / 2, y + (tf === 'big' ? 52 : 55), { font: tf, align: 'center', color: C.ink }); }
      para(c, r.text || '', p.x, y + 70, p.w, { align: 'center', color: C.green3 });
      // ett erbjudande (r.later) får «Inte nu» bredvid, och knappen kan ha en egen text (r.goLabel)
      if (r.later) { button(c, p.x, y + h - 30, (p.w - 4) >> 1, 22, t('Inte nu'), () => M.hide(), { color: 'cream', font: 'med' }); button(c, p.x + ((p.w + 4) >> 1), y + h - 30, (p.w - 4) >> 1, 22, r.goLabel || t('Visa'), () => { M.hide(); r.go?.(); }, { font: 'med', color: 'yellow' }); }
      else button(c, x + 40, y + h - 30, w - 80, 22, r.go ? r.goLabel || t('Visa') : t('Fint!'), () => { M.hide(); r.go?.(); }, { font: 'med' });
    },
  };
  M._ = { get arg() { return arg; }, fr };
  return M;
}
