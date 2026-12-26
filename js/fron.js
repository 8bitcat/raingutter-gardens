// Vad fröna räcker till (balansen 23 dec): regntunnan (klarade tak ger mer frön), bakgårdarna (tre nya tak i taget)
// och ett extra tips. Förut var allt köpt dag 2 och växthuset gav 26 gånger mer frön än taken.
// Alla priser i frön står här. Växthusets skördar, priser och köpen i App Store är oförändrade.
import { save, persist, KVARTER, gardKvarter, gardTak, levelCount, roomSolved, kvarterOppet, totalSolved, TUNNA_MAX } from './state.js';
import { dayKey } from './gavor.js';

// verkstaden öppnas när spelaren har hittat växthuset (eller klarat fem tak), så att guiden visar en sak i taget
export const verkstadOppen = () => !!save.tut.vaxthus || totalSolved() >= 5;
export const STEG = 3;                                    // tak per köp
const GARD_EFTER = 10;                                    // så många tak i kvarteret innan bakgården kan öppnas
const jamn = (n) => (n < 200 ? Math.round(n / 10) * 10 : n < 2000 ? Math.round(n / 50) * 50 : Math.round(n / 100) * 100);

// ---------- regntunnan ----------
export const tunnaPris = (l = save.tunna | 0) => (l >= TUNNA_MAX ? null : jamn(20 + 6 * l + 0.05 * l * l));
export function kopTunna() {
  const p = tunnaPris(); if (p === null || save.seeds < p) return false;
  save.seeds -= p; save.tunna = (save.tunna | 0) + 1; persist(); return true;
}

// ---------- bakgårdarna ----------
export const gardar = () => KVARTER.filter((k) => k.gard);
export const gardKopta = () => gardar().reduce((a, k) => a + gardTak(k.id) / STEG, 0);
const GARD_MAX = 35;
export const gardPris = (n = gardKopta()) => (n >= GARD_MAX ? null : jamn(330 + 60 * n + 0.5 * n * n));
// går nästa tre tak att köpa i den här gården? → 'full' | 'last' (kvarteret måste komma längre) | 'ok'
export function gardLage(id) {
  if (gardTak(id) >= levelCount(id)) return 'full';
  const f = gardKvarter(id);
  return kvarterOppet(f) && roomSolved(f.id) >= GARD_EFTER ? 'ok' : 'last';
}
export const GARD_KRAV = GARD_EFTER;
// gården som står på tur: den med minst öppnat, i kvarterens ordning
export function nastaGard() {
  return gardar().filter((k) => gardLage(k.id) === 'ok').sort((a, b) => gardTak(a.id) - gardTak(b.id))[0] || null;
}
export function kopGard(id) {
  const p = gardPris(); if (p === null || gardLage(id) !== 'ok' || save.seeds < p) return false;
  save.seeds -= p; (save.gard ||= {})[id] = Math.min(levelCount(id), gardTak(id) + STEG); save.gardSist = id; persist(); return true;
}

// ---------- ett extra tips: priset dubblas för varje köp samma dag och börjar om nästa dag ----------
export function tipsPris(now = Date.now()) { const d = dayKey(now), n = save.tipsKop?.d === d ? save.tipsKop.n : 0; return 200 * 2 ** Math.min(n, 10); }
export function kopTips(now = Date.now()) {
  const p = tipsPris(now); if (save.seeds < p) return false;
  const d = dayKey(now); save.tipsKop = { d, n: (save.tipsKop?.d === d ? save.tipsKop.n : 0) + 1 };
  save.seeds -= p; save.hints += 1; persist(); return true;
}

// närmaste köpet i verkstaden (tunnan eller en gård): för målet efter ett klarat tak → { typ, pris, id }
export function nastaKop() {
  const l = [], p = tunnaPris(), g = nastaGard();
  if (p !== null) l.push({ typ: 'tunna', pris: p });
  if (g && gardPris() !== null) l.push({ typ: 'gard', pris: gardPris(), id: g.id, kv: gardKvarter(g.id) });
  return l.sort((a, b) => a.pris - b.pris)[0] || null;
}
export const kanKopa = () => { const k = nastaKop(); return verkstadOppen() && !!k && save.seeds >= k.pris; };
