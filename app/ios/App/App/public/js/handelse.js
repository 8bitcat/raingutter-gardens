// Händelsen i spelet (bonus 11): «Julskurarna» 19 dec 2026 – 1 jan 2027. App Store-händelsen (In-App Event,
// app/tools/asc-event.mjs) pekar hit och gäller samma dagar.
//   • en gåva per dag under händelsen (frön, tips på dag 3, 7, 10 och 14)
//   • dagens utmaning: klara tre tak samma dag (vilka tak som helst, dagens skur räknas) → 40 frön och ett tips
//   • fem klarade utmaningar → julrosen, en egen sort i växthuset (finns kvar efter händelsen)
//   • snö på startskärmen och en skylt under logotypen; före start en skylt «börjar 19 dec»
// Datumen styrs från servern utan bygge (G4): handelse.json på Pages ({ id, start: 'YYYY-MM-DD', dagar }) läses vid
// start och sparas, annars gäller STANDARD nedan. En ny händelse (nytt id) får nya gåvor och utmaningar; julrosen
// och andra belöningar man redan har finns kvar.
// Läget sparas i save.event (följer «Börja om» som resten av spelet).
import { save, persist } from './state.js';
import { dayKey } from './gavor.js';
import { WEB } from './config.js';

export const STANDARD = { id: 'jul26', start: '2026-12-19', dagar: 14 };
// Händelsens tema (rapporten s2, Vårskurarna): namn, texter, egen sort och effekten på startskärmen.
// handelse.json kan ha «tema» och en «lista» med kommande händelser; den som pågår eller kommer härnäst gäller.
// Texterna är svenska nycklar i i18n-filerna.
export const TEMAN = {
  jul: { namn: 'Julskurarna', gava: 'Dagens julgåva', sort: 'christmasrose', ikon: 'snow', fx: 'snow',
    snart: 'Julskurarna börjar {0}. I {1} dagar finns en julgåva varje dag, en utmaning om dagen och en julros till växthuset.',
    over: 'Julskurarna är över. Tack för att du var med!', ny: 'Julrosen växer nu i ditt växthus. Den finns kvar efter julen.',
    har: 'Julrosen växer i ditt växthus!', mal: 'Julrosen: klara {0} utmaningar', sortNamn: 'Julros',
    notisMorgon: 'Dagens julgåva väntar i Julskurarna. Det snöar på taken!', notisStart: 'Julskurarna har börjat! En julgåva varje dag och en julros till växthuset.' },
  var: { namn: 'Vårskurarna', gava: 'Dagens vårgåva', sort: 'tulip', ikon: 'icon_g_tulip', fx: 'petals',
    snart: 'Vårskurarna börjar {0}. I {1} dagar finns en vårgåva varje dag, en utmaning om dagen och en tulpan till växthuset.',
    over: 'Vårskurarna är över. Tack för att du var med!', ny: 'Tulpanen växer nu i ditt växthus. Den finns kvar efter våren.',
    har: 'Tulpanen växer i ditt växthus!', mal: 'Tulpanen: klara {0} utmaningar', sortNamn: 'Tulpan',
    notisMorgon: 'Dagens vårgåva väntar i Vårskurarna. Det blommar på taken!', notisStart: 'Vårskurarna har börjat! En vårgåva varje dag och en tulpan till växthuset.' },
};
const KEY = 'raingutter.handelse';
const giltig = (h) => h && typeof h.id === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(h.start || '') && h.dagar > 0 && h.dagar <= 31 && (!h.tema || !!TEMAN[h.tema]);
export const tema = () => TEMAN[H.tema] || (/^var/.test(H.id) ? TEMAN.var : TEMAN.jul);
// i en lista: den som pågår, annars den som börjar först (slut = start + dagar)
function valj(j) {
  const lista = [j, ...(Array.isArray(j.lista) ? j.lista : [])].filter(giltig), idag = Date.parse(dayKey() + 'T12:00:00');
  const kvar = lista.filter((h) => Date.parse(h.start + 'T12:00:00') + h.dagar * 864e5 > idag).sort((a, b) => a.start.localeCompare(b.start));
  return kvar[0] || (giltig(j) ? j : null);
}
let H = (() => { try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); return giltig(s) ? s : STANDARD; } catch { return STANDARD; } })();
export const handelse = () => H;

// handelse.json från Pages (tyst; utan nät gäller det sparade eller STANDARD)
export async function hamtaHandelse() {
  try {
    const ctl = typeof AbortController !== 'undefined' ? new AbortController() : null;
    const tm = setTimeout(() => ctl?.abort(), 4000);
    const r = await fetch(WEB + 'handelse.json?t=' + Date.now(), { cache: 'no-store', signal: ctl?.signal });
    clearTimeout(tm);
    if (!r.ok) return;
    const j = await r.json();
    const v = valj(j);
    if (v) { H = { id: v.id, start: v.start, dagar: v.dagar | 0, tema: v.tema || null }; try { localStorage.setItem(KEY, JSON.stringify(H)); } catch { /* ok */ } }
  } catch { /* inget nät */ }
}

const startMs = () => Date.parse(H.start + 'T12:00:00');
// dagen i händelsen räknat på telefonens datum: 0 = första dagen, < 0 = inte börjat, >= dagar = slut
export function eventDayNo(now = Date.now()) { return Math.round((Date.parse(dayKey(now) + 'T12:00:00') - startMs()) / 864e5); }
export const eventActive = (now = Date.now()) => { const d = eventDayNo(now); return d >= 0 && d < H.dagar; };
export const eventSoon = (now = Date.now()) => { const d = eventDayNo(now); return d < 0 && d >= -14; };
export const daysLeft = (now = Date.now()) => H.dagar - eventDayNo(now);
export const daysUntil = (now = Date.now()) => -eventDayNo(now);
// startdagen som «19 dec» / «Dec 19» (i18n tar månadens namn)
export const startDate = () => { const [, m, d] = H.start.split('-').map(Number); return { d, m }; };

// gåvorna dag 1–14 (fler dagar upprepar de sista sju)
export const GIFTS = [
  { seeds: 30 }, { seeds: 40 }, { seeds: 40, tips: 1 }, { seeds: 50 }, { seeds: 60 }, { seeds: 70 }, { seeds: 100, tips: 2 },
  { seeds: 60 }, { seeds: 70 }, { seeds: 80, tips: 1 }, { seeds: 90 }, { seeds: 100 }, { seeds: 120 }, { seeds: 200, tips: 3 },
];
export const giftFor = (d) => GIFTS[d < GIFTS.length ? d : 7 + ((d - 7) % 7)];
export const GOAL = 3, PRIZE = { seeds: 40, tips: 1 }, ROSE_AT = 5;

function ev() {
  if (!save.event || save.event.id !== H.id) { save.event = { id: H.id, gava: {}, utm: {}, n: {}, ros: !!save.event?.ros }; persist(); }
  return save.event;
}
export const giftReadyEv = (now = Date.now()) => eventActive(now) && !ev().gava[eventDayNo(now)];
export function claimGift(now = Date.now()) {
  if (!giftReadyEv(now)) return null;
  const d = eventDayNo(now), g = giftFor(d), e = ev();
  e.gava[d] = 1; save.seeds += g.seeds || 0; save.hints += g.tips || 0; persist();
  return { ...g, dag: d };
}
// dagens utmaning: { n, mal, klar, tagen }
export function challenge(now = Date.now()) {
  if (!eventActive(now)) return null;
  const d = eventDayNo(now), e = ev(), n = e.n[d] | 0;
  return { n: Math.min(n, GOAL), mal: GOAL, klar: n >= GOAL, tagen: !!e.utm[d] };
}
export const challengesDone = () => Object.keys(ev().utm).length;
export const roseOwned = () => save.unlocked.includes(tema().sort);   // händelsens sort (julrosen, tulpanen)
// ett klarat tak (anropas från G.onWin)
export function eventWin(now = Date.now()) {
  if (!eventActive(now)) return;
  const d = eventDayNo(now), e = ev();
  e.n[d] = (e.n[d] | 0) + 1; persist();
}
// → { seeds, tips, ros } (ros = julrosen låstes upp nu)
export function claimChallenge(now = Date.now()) {
  const c = challenge(now); if (!c || !c.klar || c.tagen) return null;
  const e = ev(); e.utm[eventDayNo(now)] = 1;
  save.seeds += PRIZE.seeds; save.hints += PRIZE.tips;
  let ros = false;
  if (challengesDone() >= ROSE_AT && !roseOwned()) { save.unlocked.push(tema().sort); e.ros = true; ros = true; }
  persist();
  return { ...PRIZE, ros };
}
// något att hämta (pricken på skylten)
export const eventSomething = (now = Date.now()) => giftReadyEv(now) || !!(challenge(now)?.klar && !challenge(now)?.tagen);
export const eventSeen = () => !!ev().sett;
export function markSeen() { const e = ev(); if (!e.sett) { e.sett = 1; persist(); } }
export const _handelse = { set: (h) => { H = h; }, STANDARD };
