// Sparningen (localStorage 'raingutter.save'): stjärnor per tak, tips, frön, växthuset, dagens skur.
// Köp, notiser, sviten och betygsfrågan sparas för sig, så att «Börja om» aldrig tar bort dem.
import { BANOR, DAGENS } from './banor.js';
import { VECKANS } from './veckans.js';

const KEY = 'raingutter.save';
// kvarteren på stadskartan: need = stjärnor som öppnar kvarteret, paid = köpet som öppnar det
export const KVARTER = [
  { id: 'k1', name: 'Kopparbacken', need: 0, part: 'gutter', partName: 'Kopparrännor' },
  { id: 'k2', name: 'Bladgränd', need: 24, part: 'leaf', partName: 'Stora blad' },
  { id: 'k3', name: 'Luckhusen', need: 54, part: 'hatch', partName: 'Luckor' },
  { id: 'k4', name: 'Stuprörstorget', need: 90, part: 'spout', partName: 'Snurrande stuprör' },
  // Pumphuset (rapporten s1): pumpar som lyfter vattnet. Öppnas med 130 stjärnor (k1–k4 ger högst 180).
  { id: 'k5', name: 'Pumphuset', need: 130, part: 'pump', partName: 'Pumpar' },
  // Frostkvarteret och Ångbacken (rapporten s5)
  { id: 'k6', name: 'Frostkvarteret', need: 170, part: 'heater', partName: 'Kaminer och is' },
  { id: 'k7', name: 'Ångbacken', need: 210, part: 'kettle', partName: 'Ångpannor' },
  { id: 'storm', name: 'Stormkvarteret', need: 0, paid: 'storm', part: 'storm', partName: 'Åskskurar' },
];
export const ROOMS = KVARTER;    // gamla namnet (appskalet)
const fresh = () => ({ v: 1, stars: {}, tries: {}, hints: 3, seeds: 30, plots: [], unlocked: ['sunflower'], daily: {}, days: [], tut: {}, wins: 0, cur: null, offered: {}, sent: {} });
function read() { try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); return s && s.v === 1 ? { ...fresh(), ...s } : fresh(); } catch { return fresh(); } }
export const save = read();
export function persist() { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* full eller privat */ } }
export function resetSave() { const f = fresh(); f.sent = save.sent || {};   // statistikens engångssteg skickas inte om
  for (const k of Object.keys(save)) delete save[k]; Object.assign(save, f); persist(); }

// ---------- taken ----------
export const levelCount = (kv) => BANOR[kv]?.length || 0;
export const levelStars = (kv, i) => save.stars[kv]?.[i] | 0;
export const roomStars = (kv) => (save.stars[kv] || []).reduce((a, b) => a + (b | 0), 0);
export const roomSolved = (kv) => (save.stars[kv] || []).filter((s) => s > 0).length;
export const totalStars = () => KVARTER.reduce((a, r) => a + roomStars(r.id), 0);
export const totalSolved = () => KVARTER.reduce((a, r) => a + roomSolved(r.id), 0);
// ett tak är öppet om de två före är klarade (man kan alltid hoppa över ett tak man fastnat på)
export function levelOpen(kv, i) {
  if (i < 2) return true;
  const st = save.stars[kv] || [];
  let solvedBefore = 0; for (let k = 0; k < i; k++) if (st[k] > 0) solvedBefore++;
  return solvedBefore >= i - 1;
}
export function nextLevel(kv) { const n = levelCount(kv); for (let i = 0; i < n; i++) if (!levelStars(kv, i)) return i; return -1; }
export const getLevel = (kv, i) => BANOR[kv][i];

// ---------- dagens skur (samma för alla: dagnumret räknas på telefonens datum) ----------
const EPOCH = Date.UTC(2026, 11, 1);
export function dayNo(ms = Date.now()) { const d = new Date(ms); return Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - EPOCH) / 864e5); }
export const getDaily = (no = dayNo()) => DAGENS[((no % DAGENS.length) + DAGENS.length) % DAGENS.length];
export const dailyDone = (no = dayNo()) => save.daily[no] || null;
// ---------- veckans storm (rapporten s6): ett svårt tak per vecka, veckan börjar på måndag (dag -1 = mån 30 nov) ----------
export const weekNo = (ms = Date.now()) => Math.floor((dayNo(ms) + 1) / 7);
export const getVecka = (no = weekNo()) => VECKANS[((no % VECKANS.length) + VECKANS.length) % VECKANS.length];
export const veckaDone = (no = weekNo()) => (save.vecka || {})[no] || null;
export const VECKA_FRON = 60;

// ---------- frön för ett klarat tak ----------
export const seedsFor = (gained, first) => gained * 10 + (first ? 5 : 2);

// → { stars, gained (nya stjärnor), first, seeds }
export function recordWin(kv, i, stars, secs) {
  let prev;
  if (kv === 'daily') { prev = save.daily[i]?.stars | 0; if (!save.daily[i] || stars > prev) save.daily[i] = { stars, t: Math.round(secs) }; }
  else if (kv === 'vecka') { const V = (save.vecka ||= {}), o = V[i]; prev = o?.stars | 0; if (!o || stars > prev || (stars === prev && secs < o.t)) V[i] = { stars, t: Math.round(secs * 10) / 10 }; }
  else { const a = (save.stars[kv] ||= []); prev = a[i] | 0; if (stars > prev) a[i] = stars; }
  const gained = Math.max(0, stars - prev), first = !prev;
  const seeds = kv === 'daily' ? (first ? 25 + stars * 5 : 0) : kv === 'vecka' ? (first ? VECKA_FRON : 0) + gained * 10 : seedsFor(gained, first);
  save.seeds += seeds;
  save.wins++;
  persist();
  return { stars, gained, first, seeds };
}
// försök per tak (Regnrocken erbjuds den som fastnat)
export function addTry(key) { save.tries[key] = (save.tries[key] | 0) + 1; persist(); return save.tries[key]; }
