// Grannarnas beställningar (rapporten s3): en granne i taget beställer en sort ur växthuset («3 × Tomat»).
// Skördarna av sorten räknas av, och när beställningen är full lämnar spelaren över den mot frön och ett tips.
// Nästa granne kommer två timmar efter. Öppnas när Wrens växthusguide är klar och spelaren har skördat två gånger.
import { save, persist } from './state.js';

export const GRANNAR = ['Malva', 'Tumle', 'Sippa', 'Ekbom', 'Hassel', 'Pip'];
const PAUS = 2 * 3600e3, TIPS = 1;
let SORTER = [];
export const setSorter = (list) => { SORTER = list; };   // house.js skickar SPECIES (undviker en importcirkel)

export const bestallningOppen = () => !!save.tut?.vaxthus && (save.harvests | 0) >= 2;
const antal = (s) => (s.min <= 20 ? 3 : s.min <= 120 ? 2 : 1);
export const belonning = (s, n) => ({ seeds: Math.round(s.yield * n * 0.6 + 20), tips: TIPS });

// den aktuella beställningen (skapas när det är dags) → { granne, sort, n, fatt } eller null
export function bestallning(now = Date.now()) {
  if (!bestallningOppen()) return null;
  if (save.order) return save.order;
  if ((save.orderNext || 0) > now) return null;
  const kan = SORTER.filter((s) => !s.event && save.unlocked.includes(s.id));
  if (!kan.length) return null;
  const k = (save.orderN | 0);
  // den senaste sorten i listan oftare (det spelaren nyss låst upp), men aldrig samma sort två gånger i rad
  let s = kan[(k * 5 + 3) % kan.length];
  if (kan.length > 1 && s.id === save.orderLast) s = kan[(k * 5 + 4) % kan.length];
  save.order = { granne: GRANNAR[k % GRANNAR.length], sort: s.id, n: antal(s), fatt: 0 };
  persist();
  return save.order;
}
export const bestallningKlar = () => !!save.order && save.order.fatt >= save.order.n;
// en skörd av sorten räknas av (house.js harvest)
export function raknaSkord(sid) {
  const o = save.order;
  if (!o || o.sort !== sid || o.fatt >= o.n) return false;
  o.fatt++; persist();
  return true;
}
// lämna över → belöningen, eller null om den inte är full
export function lamnaOver(now = Date.now()) {
  const o = save.order;
  if (!o || o.fatt < o.n) return null;
  const s = SORTER.find((q) => q.id === o.sort), b = belonning(s, o.n);
  save.seeds += b.seeds; save.hints += b.tips;
  save.orderN = (save.orderN | 0) + 1; save.orderLast = o.sort; save.order = null; save.orderNext = now + PAUS;
  persist();
  return { ...b, granne: o.granne };
}
