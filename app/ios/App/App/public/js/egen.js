// Bygg ditt eget tak (rapporten s7): rutnätet, verktygen, koden som delas och lösaren som bevisar att taket går
// att klara. Taket är samma packade bana som generatorn gör (se js/sim.js), 11 × 13 rutor.
import { parse, runSim, stateStr } from './sim.js';
import { save, persist } from './state.js';

export const EW = 11, EH = 13, MAX_BITAR = 8;
export const tom = () => ({ m: ['...cc......', ...Array(EH - 2).fill('.'.repeat(EW)), '...1.......'], need: [6], cap: 0, n: 10, rate: 3 });

// verktygen: vad ett tryck lägger dit, och vad nästa tryck på samma ruta byter till
// kv = kvarteret som måste vara öppet för att verktyget ska finnas
export const VERKTYG = [
  { id: 'moln', ikon: 'cloud', namn: 'Molnet', kv: null },
  { id: 'R', ikon: 'gutter', namn: 'Ränna', kv: null, varv: ['R', 'r'] },
  { id: 'B', ikon: 'leafL', namn: 'Blad', kv: 'k2', varv: ['B', 'b', 'D', 'd'] },
  { id: 'H', ikon: 'hatch', namn: 'Lucka', kv: 'k3', varv: ['H', 'h'] },
  { id: 'S', ikon: 'spout', namn: 'Stuprör', kv: 'k4', varv: ['S', 's'] },
  { id: 'K', ikon: 'heater', namn: 'Kamin', kv: 'k6', varv: ['K', 'k'] },
  { id: 'i', ikon: 'ice', namn: 'Is', kv: 'k6', varv: ['i'] },
  { id: 'V', ikon: 'kettle', namn: 'Ångpanna', kv: 'k7', varv: ['V', 'v'] },
  { id: '#', ikon: 'brick', namn: 'Mur', kv: null, varv: ['#', '=', '\\', '/'] },
  { id: 'kruka', ikon: 'pot', namn: 'Kruka', kv: null, varv: ['1', '2', '3', '4', 'C'] },
  { id: 'sudd', ikon: 'erase', namn: 'Sudda', kv: null },
];
const BIT = 'RrBbDdHhSsKkVv';

// ett tryck med verktyget v på rutan (x, y): ny bana, eller ett felmeddelande
export function lagg(L, v, x, y) {
  const g = L.m.map((r) => r.split(''));
  const ch = g[y][x];
  if (v.id === 'moln') {
    if (y !== 0) return { fel: 'Molnet ligger högst upp.' };
    // samma startpunkt igen: bredare (1 → 2 → 3 → 1)
    const c0 = g[0].indexOf('c'), c1 = g[0].lastIndexOf('c'), w = c1 - c0 + 1;
    const nw = c0 === x ? (w % 3) + 1 : w;
    g[0] = Array(EW).fill('.');
    for (let i = 0; i < nw; i++) if (x + i < EW) g[0][x + i] = 'c';
  } else if (v.id === 'sudd') {
    if (y === 0) return { fel: 'Molnet kan flyttas men inte suddas.' };
    g[y][x] = '.';
  } else if (v.id === 'kruka') {
    if (y !== EH - 1) return { fel: 'Krukorna står på taket längst ner.' };
    const k = v.varv.indexOf(ch);
    const nx = k < 0 ? v.varv[0] : v.varv[(k + 1) % v.varv.length];
    if (nx === 'C' && g[y].includes('C')) g[y][x] = v.varv[0]; else g[y][x] = nx;
  } else {
    if (y === 0 || y === EH - 1) return { fel: 'Bitarna går mellan molnet och taket.' };
    const k = v.varv.indexOf(ch);
    const nx = k < 0 ? v.varv[0] : v.varv[(k + 1) % v.varv.length];
    if (BIT.includes(nx) && !BIT.includes(ch) && g.flat().filter((c) => BIT.includes(c)).length >= MAX_BITAR) return { fel: 'Högst {0} bitar som går att vrida.', arg: MAX_BITAR };
    g[y][x] = nx;
  }
  return { L: fyll({ ...L, m: g.map((r) => r.join('')) }) };
}

// droppar och vatten per kruka räknas fram som i bangeneratorn (lite extra så att det går)
export function fyll(L) {
  const bot = L.m[EH - 1], need = [], span = (L.m[0].match(/c/g) || []).length || 1;
  for (const ch of bot) if (ch >= '1' && ch <= '4') need.push(6);
  const cap = bot.includes('C') ? 5 : 0, sum = need.reduce((a, b) => a + b, 0) + cap;
  return { ...L, need, cap, n: Math.max(8, Math.round(sum * 1.3 * (1 + 0.25 * (span - 1)))), rate: 3 };
}

// ---------- koden ----------
// RLE av tomma rutor (a = 1 … z = 26 i rad) och ett tecken per sak; sist droppar, kanna och en kontrollsiffra
const TEK = '#=\\/GgRrBbDdHhSsKkiVv1234Cc', SYM = '0123456789ABCDEFGHIJKLMNOPQR';
const sum36 = (s) => { let h = 7; for (const ch of s) h = (h * 31 + ch.charCodeAt(0)) % 36; return h.toString(36).toUpperCase(); };
export function kod(L) {
  const flat = L.m.join('');
  let s = '', run = 0;
  const flush = () => { while (run > 0) { const k = Math.min(26, run); s += String.fromCharCode(96 + k); run -= k; } };
  for (const ch of flat) { if (ch === '.') { run++; continue; } flush(); s += SYM[TEK.indexOf(ch)]; }
  flush();
  const body = s + '-' + L.n.toString(36).toUpperCase();
  return 'T' + body + sum36(body);
}
export function avkoda(k) {
  const s = hittaKod(k) || String(k || '').replace(/\s/g, '');
  const m = /^T([0-9A-Ra-z]+)-([0-9A-Z]+)([0-9A-Z])$/.exec(s);
  if (!m || sum36(m[1] + '-' + m[2]) !== m[3]) return null;
  let flat = '';
  for (const ch of m[1]) { if (ch >= 'a' && ch <= 'z') flat += '.'.repeat(ch.charCodeAt(0) - 96); else { const i = SYM.indexOf(ch); if (i < 0) return null; flat += TEK[i]; } }
  if (flat.length !== EW * EH) return null;
  const rows = []; for (let y = 0; y < EH; y++) rows.push(flat.slice(y * EW, (y + 1) * EW));
  if (!rows[0].includes('c')) return null;
  const L = fyll({ m: rows });
  L.n = parseInt(m[2], 36) || L.n;
  return L;
}
// koden i en delad text: det sista ordet som ser ut som en takkod
export function hittaKod(text) { const all = String(text || '').match(/T[0-9A-Ra-z]+-[0-9A-Z]+/g); return all ? all[all.length - 1] : null; }

// ---------- lösaren ----------
// alla lägen (högst 2^8) med samma frö som spelet; ger lösningarna och ett startläge utan stjärnor, så långt från
// närmaste lösning som möjligt. Körs i omgångar så att skärmen inte fryser.
export async function bevisa(L, prog) {
  const P = parse(L), k = P.pieces.length, N = 1 << k;
  const three = [], res = new Array(N);
  for (let m = 0; m < N; m++) {
    res[m] = runSim(P, P.pieces.map((_, i) => (m >> i) & 1), 777).stars;
    if (res[m] === 3) three.push(m);
    if (m % 8 === 7) { prog?.((m + 1) / N); await new Promise((r) => setTimeout(r, 0)); }
  }
  if (!three.length) return { ok: false, fel: res.some((s) => s > 0) ? 'tva' : 'ingen' };
  const pop = (x) => { let c = 0; while (x) { c += x & 1; x >>= 1; } return c; };
  let best = -1, bd = -1;
  for (let m = 0; m < N; m++) { if (res[m] > 0) continue; const d = Math.min(...three.map((s) => pop(m ^ s))); if (d > bd) { bd = d; best = m; } }
  // varje läge ger stjärnor: taket är bara att släppa regnet på (det får ändå delas)
  const start = best < 0 ? three[0] : best;
  const rows = L.m.map((r) => r.split(''));
  const st = P.pieces.map((_, i) => (start >> i) & 1);
  P.pieces.forEach((p, i) => { rows[p.y][p.x] = stateStr(P, st)[i]; });
  const sol = stateStr(P, P.pieces.map((_, i) => (three[0] >> i) & 1));
  return { ok: true, L: { ...L, m: rows.map((r) => r.join('')), sol }, latt: best < 0, losningar: three.length, k };
}

// utkastet sparas, så att bygget finns kvar nästa gång
export function sparaUtkast(L) { save.egen = { ...(save.egen || {}), utkast: L }; persist(); }
export const utkast = () => save.egen?.utkast || tom();
