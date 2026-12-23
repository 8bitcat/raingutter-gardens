// Bangeneratorn: bygger taken (banorna) och bevisar med simuleringen (js/sim.js) att varje tak går att klara med tre
// stjärnor, att startläget inte redan är klart och att få av alla lägen fungerar (så att det är ett pussel).
//   node tools/banor.mjs            alla kvarter + dagens skur → js/banor.js (+ tools/banor-stat.txt)
//   node tools/banor.mjs --prov k1  bara några tak ur ett kvarter, utskrivna som rutnät
// Körs parallellt i trådar (worker_threads). Samma frö ger samma banor.
import { Worker, isMainThread, parentPort, workerData } from 'worker_threads';
import os from 'os';
import fs from 'fs';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SIM = pathToFileURL(path.join(HERE, '..', 'js', 'sim.js')).href;
const { parse, runSim, rng, stateStr } = await import(SIM);

const W = 11, H = 13;
// kvarteren: bitarna som finns, hur många tak, och svårighetskurvan (bitar, krukor, extra droppar)
// Carl 14 dec (TestFlight): «mycket svårare snabbare, fler bitar, vattnet ska landa hos fler blommor tidigare».
// Tak 1 är guidens tak (en ränna, en kruka); redan tak 2 har två krukor och sedan stiger det snabbt.
export const KV = {
  k1: { n: 15, set: ['R'], must: 'R', k: [2, 5], pots: [2, 3], slack: [1.35, 1.2], cloud: [2, 3] },
  k2: { n: 15, set: ['R', 'B'], must: 'B', k: [3, 6], pots: [2, 3], slack: [1.3, 1.18], cloud: [2, 3] },
  k3: { n: 15, set: ['R', 'B', 'H'], must: 'H', k: [4, 7], pots: [2, 4], slack: [1.28, 1.15], cloud: [2, 3] },
  k4: { n: 15, set: ['R', 'B', 'H', 'S'], must: 'S', k: [5, 8], pots: [3, 4], slack: [1.25, 1.12], cloud: [2, 3] },
  storm: { n: 30, set: ['R', 'B', 'H', 'S'], must: null, k: [6, 9], pots: [3, 4], slack: [1.2, 1.08], cloud: [3, 3] },
  daily: { n: 120, set: ['R', 'B', 'H', 'S'], must: null, k: [4, 7], pots: [2, 3], slack: [1.3, 1.15], cloud: [2, 3] },
  // Veckans storm (rapporten s6): ett svårt tak i veckan med få droppar över. Byggs för sig: node tools/banor.mjs --vecka
  vecka: { n: 52, set: ['R', 'B', 'H', 'S'], must: null, k: [7, 9], pots: [3, 4], slack: [1.06, 1.0], cloud: [3, 3], egen: true },
  // Pumphuset (rapporten s1): pumpar som lyfter vattnet till ett utlopp högre upp. Sist i listan, så att de andra
  // kvarterens frön (platsen i listan) inte ändras.
  k5: { n: 15, set: ['R', 'B', 'H', 'S', 'P', 'P'], must: 'P', k: [5, 8], pots: [3, 4], slack: [1.25, 1.12], cloud: [2, 3] },
  // Frostkvarteret och Ångbacken (rapporten s5): kaminer som smälter is, och ångpannor som skickar vattnet uppåt
  k6: { n: 15, set: ['R', 'B', 'H', 'S', 'K', 'K'], must: 'K', k: [5, 8], pots: [3, 4], slack: [1.24, 1.11], cloud: [2, 3] },
  k7: { n: 15, set: ['R', 'B', 'H', 'S', 'V', 'V'], must: 'V', k: [5, 8], pots: [3, 4], slack: [1.23, 1.1], cloud: [2, 3] },
  // Bakgårdarna (balansen 23 dec): 15 tak till per kvarter med samma bitar, öppnas tre i taget för frön (js/gardar.js).
  // Byggs för sig: node tools/banor.mjs --gardar. Sist i listan, så att de äldre takens frön inte ändras.
  k1b: { n: 15, set: ['R'], must: 'R', k: [4, 7], pots: [2, 3], slack: [1.28, 1.15], cloud: [2, 3], gard: true },
  k2b: { n: 15, set: ['R', 'B'], must: 'B', k: [4, 7], pots: [2, 4], slack: [1.26, 1.14], cloud: [2, 3], gard: true },
  k3b: { n: 15, set: ['R', 'B', 'H'], must: 'H', k: [5, 8], pots: [3, 4], slack: [1.24, 1.12], cloud: [2, 3], gard: true },
  k4b: { n: 15, set: ['R', 'B', 'H', 'S'], must: 'S', k: [5, 8], pots: [3, 4], slack: [1.22, 1.1], cloud: [2, 3], gard: true },
  k5b: { n: 15, set: ['R', 'B', 'H', 'S', 'P', 'P'], must: 'P', k: [6, 8], pots: [3, 4], slack: [1.22, 1.1], cloud: [2, 3], gard: true },
  k6b: { n: 15, set: ['R', 'B', 'H', 'S', 'K', 'K'], must: 'K', k: [6, 8], pots: [3, 4], slack: [1.21, 1.1], cloud: [2, 3], gard: true },
  k7b: { n: 15, set: ['R', 'B', 'H', 'S', 'V', 'V'], must: 'V', k: [6, 8], pots: [3, 4], slack: [1.2, 1.1], cloud: [2, 3], gard: true },
};
const GUIDE = { n: 1, set: ['R'], must: 'R', k: [1, 1], pots: [1, 1], slack: [1.6, 1.6], cloud: [1, 1] };

// ---------- ett tak ----------
function generate(kv, t, R) {
  // t = 0..1 svårighet inom kvarteret
  const lerp = (a, b) => a + (b - a) * t, ri = (a, b) => a + Math.floor(R() * (b - a + 1));
  const g = Array.from({ length: H }, () => Array(W).fill('.'));
  const kTarget = Math.max(kv.k[0], Math.min(kv.k[1], Math.round(lerp(kv.k[0], kv.k[1]) + (R() < 0.3 ? 1 : 0) - (R() < 0.2 ? 1 : 0))));
  const span = Math.max(kv.cloud[0], Math.min(kv.cloud[1], Math.round(lerp(kv.cloud[0], kv.cloud[1]) + (R() < 0.3 ? 1 : 0))));
  const cx0 = ri(1, W - 1 - span);
  for (let x = cx0; x < cx0 + span; x++) g[0][x] = 'c';
  const empty = (x, y) => x >= 0 && x < W && y >= 1 && y < H - 1 && g[y][x] === '.';
  const colClear = (x, y0, y1) => { for (let y = y0; y < y1; y++) if (g[y][x] !== '.') return false; return true; };
  let flows = []; for (let x = cx0; x < cx0 + span; x++) flows.push({ x, y: 1 });
  const terminals = [], pumps = [];
  let placed = 0, mustDone = !kv.must, guard = 0;
  while (flows.length && guard++ < 60) {
    const fi = Math.floor(R() * flows.length), f = flows.splice(fi, 1)[0];
    if (placed >= kTarget || f.y > 10) { terminals.push(f); continue; }
    // ibland en fast bit som flyttar vattnet utan val (bara när det redan finns några val)
    let type;
    if (!mustDone && (placed >= kTarget - 1 || R() < 0.4)) type = kv.must;
    else type = kv.set[Math.floor(R() * kv.set.length)];
    const fixed = placed >= 2 && R() < 0.18;
    let ok = false;
    for (let tries = 0; tries < 6 && !ok; tries++) {
      const y = f.y + ri(1, 3);
      if (y > 10 || !empty(f.x, y) || !colClear(f.x, f.y, y)) continue;
      if (fixed) {
        const dir = R() < 0.5 ? 1 : -1, ex = f.x + dir;
        if (!empty(ex, y)) continue;
        g[y][f.x] = dir > 0 ? 'G' : 'g'; flows.push({ x: ex, y: y + 1 }); ok = true; break;
      }
      if (type === 'R') {
        if (!empty(f.x - 1, y) || !empty(f.x + 1, y)) continue;
        g[y][f.x] = R() < 0.5 ? 'R' : 'r'; flows.push({ x: f.x - 1, y: y + 1 }, { x: f.x + 1, y: y + 1 }); ok = true;
      } else if (type === 'B') {
        const dir = R() < 0.5 ? 1 : -1, ex = f.x + dir;
        if (!empty(ex, y) || y + 1 > 11) continue;
        g[y][f.x] = dir > 0 ? (R() < 0.5 ? 'B' : 'b') : (R() < 0.5 ? 'D' : 'd'); flows.push({ x: ex, y: y + 1 }, { x: f.x, y: y + 1 }); ok = true;
      } else if (type === 'H') {
        if (!empty(f.x - 1, y) || !empty(f.x + 1, y) || y + 1 > 11) continue;
        g[y][f.x] = R() < 0.5 ? 'H' : 'h'; flows.push({ x: f.x, y: y + 1 }, { x: f.x - 1, y: y + 1 }, { x: f.x + 1, y: y + 1 }); ok = true;
      } else if (type === 'P') {
        // pumpen i strålen, utloppet 2–4 rutor upp i en annan kolumn med fri väg nedanför
        if (y < 4) continue;
        const yo = y - ri(2, 4), xo = f.x + (R() < 0.5 ? -1 : 1) * ri(2, 4);
        if (yo < 1 || !empty(xo, yo) || !colClear(xo, yo + 1, Math.min(H - 1, yo + 3))) continue;
        if (pumps.some((q) => q.ox === xo || q.px === xo)) continue;
        g[y][f.x] = R() < 0.5 ? 'P' : 'p'; g[yo][xo] = 'o';
        pumps.push({ px: f.x, py: y, ox: xo, oy: yo });
        flows.push({ x: f.x, y: y + 1 }, { x: xo, y: yo + 1 }); ok = true;
      } else if (type === 'K') {
        // isblock i strålen och en kamin bredvid; ibland ett isblock till på kaminens andra sida (där annat vatten
        // kommer ner), så att samma kamin smälter två vägar
        const d = R() < 0.5 ? 1 : -1, hx = f.x + d;
        if (y + 1 > 11 || !empty(hx, y) || !empty(f.x - d, y + 1) && !empty(f.x - d, y)) continue;
        g[y][f.x] = 'i'; g[y][hx] = R() < 0.5 ? 'K' : 'k';
        flows.push({ x: f.x, y: y + 1 }, { x: f.x - d, y: y + 1 }, { x: hx + d, y: y + 1 });
        const x2 = hx + d, src = flows.find((q) => q.x === x2 && q.y <= y && colClear(x2, q.y, y));
        if (src && empty(x2, y) && R() < 0.6) { g[y][x2] = 'i'; flows.splice(flows.indexOf(src), 1); flows.push({ x: x2, y: y + 1 }, { x: x2 + d, y: y + 1 }); }
        ok = true;
      } else if (type === 'V') {
        // ångpanna: ångan stiger två rutor snett upp åt det ena eller andra hållet och regnar ner där
        if (y < 5) continue;
        const okSide = (d) => { const x1 = f.x + d, x2 = f.x + 2 * d; return x2 >= 0 && x2 < W && empty(x1, y - 1) && empty(x1, y - 2) && empty(x2, y - 2) && empty(x2, y - 3) && empty(x2, y - 1); };
        const L0 = okSide(-1), R0 = okSide(1);
        if (!L0 && !R0) continue;
        g[y][f.x] = L0 && R0 ? (R() < 0.5 ? 'V' : 'v') : R0 ? 'v' : 'V';   // startläget pekar ofta åt fel håll
        if (R0) flows.push({ x: f.x + 2, y: y - 2 });
        if (L0) flows.push({ x: f.x - 2, y: y - 2 });
        ok = true;
      } else if (type === 'S') {
        if (!empty(f.x - 1, y) || !empty(f.x + 1, y)) continue;
        g[y][f.x] = R() < 0.5 ? 'S' : 's'; flows.push({ x: f.x - 1, y: y + 1 }, { x: f.x + 1, y: y + 1 }); ok = true;
      }
    }
    if (ok) { if (!fixed) placed++; if (type === kv.must) mustDone = true; } else terminals.push(f);
  }
  terminals.push(...flows);
  if (!mustDone || placed < kv.k[0]) return null;
  // pump nr k och utlopp nr k måste komma i samma läsordning (så paras de i js/sim.js)
  if (pumps.length) { const ord = (a, b) => a[1] - b[1] || a[0] - b[0], P1 = pumps.map((q) => [q.px, q.py, q]).sort(ord).map((x) => x[2]), O1 = pumps.map((q) => [q.ox, q.oy, q]).sort(ord).map((x) => x[2]); if (P1.some((q, i) => q !== O1[i])) return null; }
  // pumpens rör går längs kolumnen bredvid pumpen (mot utloppet) upp till utloppets rad: där får ingen annan pump eller
  // något annat utlopp stå, annars ser det ut som att röret matar fel pump (rapporten s1)
  for (const q of pumps) {
    const cx = q.px + Math.sign(q.ox - q.px);
    for (let yy = q.oy; yy <= q.py; yy++) { const ch = g[yy]?.[cx]; if ((ch === 'P' || ch === 'p' || ch === 'o') && !(cx === q.ox && yy === q.oy)) return null; }
  }
  // krukor och kannan där vattnet kan landa (olika kolumner), resten blir tak
  const cols = [...new Set(terminals.map((f) => f.x).filter((x) => x >= 0 && x < W))];
  // ett smalt moln (en kolumn) kan bara vattna en sak: en kruka och ingen kanna
  const nPots = span === 1 ? 1 : Math.max(1, Math.min(kv.pots[1], Math.round(lerp(kv.pots[0], kv.pots[1]) + (R() < 0.25 ? 1 : 0))));
  // fler mål än vattenstrålar går bara om en lucka delar strålen
  // (bara en grov gräns: simuleringen avgör sedan om alla krukor går att fylla samtidigt)
  const splits = g.flat().filter((ch) => ch === 'H' || ch === 'h').length;
  const streams = span + splits;
  // krukorna går före guldkannan: kannan kommer bara med när det finns en stråle över
  const nPotsOk = Math.min(nPots, Math.max(1, streams));
  const useCan = span > 1 && streams > nPotsOk;
  if (cols.length < nPotsOk + (useCan ? 1 : 0)) return null;
  for (let i = cols.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [cols[i], cols[j]] = [cols[j], cols[i]]; }
  const potCols = cols.slice(0, nPotsOk), canCol = cols[nPotsOk];
  const kinds = '1234';
  const need = [];
  for (const x of potCols.sort((a, b) => a - b)) { g[H - 1][x] = kinds[Math.floor(R() * 4)]; }
  if (useCan) g[H - 1][canCol] = 'C';
  for (let x = 0; x < W; x++) if (g[H - 1][x] >= '1' && g[H - 1][x] <= '4') need.push(ri(5, 8));
  const cap = useCan ? ri(4, 6) : 0;
  // pynt: en skorsten eller en stenhylla där inget vatten väntas
  const used = new Set(); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (g[y][x] !== '.') used.add(x);
  const freeCols = [...Array(W).keys()].filter((x) => !used.has(x) && !terminals.some((f) => f.x === x));
  if (freeCols.length && R() < 0.7) { const x = freeCols[Math.floor(R() * freeCols.length)], top = ri(6, 10); if (colClear(x, top, H - 1)) { g[top][x] = '^'; for (let y = top + 1; y < H - 1; y++) g[y][x] = '#'; } }
  const sum = need.reduce((a, b) => a + b, 0) + cap;
  const n = Math.round(sum * lerp(kv.slack[0], kv.slack[1]) * (span > 1 ? 1 + 0.25 * (span - 1) : 1));
  return { m: g.map((r) => r.join('')), n, need, cap, rate: 3 };
}

// alla lägen: hitta lösningen och ett bra startläge
function evaluate(L, t) {
  const P = parse(L), k = P.pieces.length;
  if (k < 1 || k > 9) return null;
  const N = 1 << k, res = new Array(N);
  let three = [], any = 0;
  for (let m = 0; m < N; m++) {
    const st = P.pieces.map((_, i) => (m >> i) & 1);
    const r = runSim(P, st, 777);
    res[m] = r.stars;
    if (r.stars) any++;
    if (r.stars === 3) three.push(m);
  }
  if (!three.length) return null;
  // Pumphuset: pumpen ska behövas – ingen trestjärnig lösning med alla pumpar avslagna
  const pi = P.pieces.map((p, i) => (p.t === 'pump' ? i : -1)).filter((i) => i >= 0);
  if (pi.length && three.some((m) => !pi.some((i) => (m >> i) & 1))) return null;
  if (k >= 3 && any / N > (k >= 5 ? 0.2 : 0.3)) return null;       // för många lägen fungerar: inget pussel
  // lösningen ska hålla även med ett annat frö (spelet släpper dropparna lite olika när man vrider under skuren)
  three = three.filter((m) => runSim(P, P.pieces.map((_, i) => (m >> i) & 1), 4242).stars === 3);
  if (!three.length) return null;
  const pop = (x) => { let c = 0; while (x) { c += x & 1; x >>= 1; } return c; };
  // startläget: ett läge utan stjärnor, så långt från närmaste trestjärnorslösning som möjligt (men inte orimligt)
  let best = -1, bestD = -1;
  const want = Math.min(k, Math.max(1, Math.round(2 + t * 3)));
  for (let m = 0; m < N; m++) {
    if (res[m] > 0) continue;
    const d = Math.min(...three.map((s) => pop(m ^ s)));
    const score = d >= want ? 100 - Math.abs(d - want) : d;
    if (score > bestD) { bestD = score; best = m; }
  }
  if (best < 0) return null;
  const start = P.pieces.map((_, i) => (best >> i) & 1);
  const sol = three.map((s) => [pop(best ^ s), s]).sort((a, b) => a[0] - b[0])[0][1];
  const dist = pop(best ^ sol);
  if (dist < Math.min(want, k, 2)) return null;
  // skriv in startläget i rutnätet och lösningen som tillståndssträng
  const rows = L.m.map((r) => r.split(''));
  P.pieces.forEach((p, i) => { rows[p.y][p.x] = stateStr(P, start.map((s, j) => (j === i ? s : start[j])))[i]; });
  const out = { ...L, m: rows.map((r) => r.join('')), sol: stateStr(P, P.pieces.map((_, i) => (sol >> i) & 1)) };
  return { L: out, k, any: any / N, three: three.length, dist };
}

function makeOne(kvName, idx, seed) {
  const guide = kvName === 'k1' && idx === 0;
  const kv = guide ? GUIDE : KV[kvName], t = guide ? 0 : KV[kvName].n > 1 ? idx / (KV[kvName].n - 1) : 0.5;
  const tt = kvName === 'daily' ? (idx % 7) / 6 : kvName === 'vecka' ? (idx % 5) / 4 : t;
  const R = rng(seed);
  for (let a = 0; a < 4000; a++) {
    const L = generate(kv, tt, R);
    if (!L) continue;
    const e = evaluate(L, tt);
    if (e) return { ...e, tries: a + 1 };
  }
  return null;
}

// ---------- trådar ----------
if (!isMainThread) {
  parentPort.on('message', (j) => { const r = makeOne(j.kv, j.i, j.seed); parentPort.postMessage({ ...j, r }); });
} else {
  const args = process.argv.slice(2);
  const prov = args.includes('--prov') ? args[args.indexOf('--prov') + 1] : null, vecka = args.includes('--vecka'), gardar = args.includes('--gardar');
  const jobs = [];
  for (const [name, kv] of Object.entries(KV)) {
    if (prov && name !== prov) continue;
    if (!prov && (!!kv.egen !== vecka || !!kv.gard !== gardar)) continue;
    const n = prov ? 5 : kv.n;
    for (let i = 0; i < n; i++) jobs.push({ kv: name, i: prov ? Math.round(i * (kv.n - 1) / 4) : i, seed: 1000 * (Object.keys(KV).indexOf(name) + 1) + i * 7919 + 13 });
  }
  const out = {}, stat = [];
  let next = 0, done = 0;
  const nw = Math.max(1, Math.min(os.cpus().length - 1, args.includes('--tradar') ? +args[args.indexOf('--tradar') + 1] : 12));
  const t0 = Date.now();
  await new Promise((resolve) => {
    for (let w = 0; w < nw; w++) {
      const wk = new Worker(fileURLToPath(import.meta.url));
      const feed = () => { if (next < jobs.length) wk.postMessage(jobs[next++]); else wk.terminate(); };
      wk.on('message', (m) => {
        done++;
        (out[m.kv] ||= [])[m.i] = m.r ? m.r.L : null;
        stat.push(`${m.kv} ${String(m.i + 1).padStart(3)}  ${m.r ? `bitar ${m.r.k} avstånd ${m.r.dist} lösningar ${m.r.three} andel ${(m.r.any * 100).toFixed(0)}% försök ${m.r.tries}` : 'MISSLYCKADES'}`);
        if (done % 10 === 0 || done === jobs.length) process.stdout.write(`\r${done}/${jobs.length} (${Math.round((Date.now() - t0) / 1000)} s)   `);
        if (done === jobs.length) resolve();
        feed();
      });
      feed();
    }
  });
  console.log();
  stat.sort();
  if (prov) {
    for (const L of out[prov]) { if (!L) { console.log('—'); continue; } console.log(L.m.join('\n')); console.log(`n ${L.n} need ${L.need} cap ${L.cap} sol ${L.sol}\n`); }
    console.log(stat.join('\n'));
  } else if (gardar) {
    const miss = stat.filter((s) => s.includes('MISSLYCK'));
    if (miss.length) { console.log('Misslyckade:\n' + miss.join('\n')); process.exit(1); }
    fs.writeFileSync(path.join(HERE, '..', 'js', 'gardar.js'), `// Genererad av tools/banor.mjs --gardar ${new Date().toISOString().slice(0, 10)} – ändra inte för hand.\n// Bakgårdarna: 15 tak till per kvarter, öppnas tre i taget för frön.\nexport const GARDAR = ${JSON.stringify(out)};\n`);
    fs.writeFileSync(path.join(HERE, 'banor-gardar-stat.txt'), stat.join('\n') + '\n');
    console.log(`js/gardar.js: ${Object.values(out).reduce((a, b) => a + b.length, 0)} tak`);
  } else if (vecka) {
    const miss = stat.filter((s) => s.includes('MISSLYCK'));
    if (miss.length) { console.log('Misslyckade:\n' + miss.join('\n')); process.exit(1); }
    fs.writeFileSync(path.join(HERE, '..', 'js', 'veckans.js'), `// Genererad av tools/banor.mjs --vecka ${new Date().toISOString().slice(0, 10)} – ändra inte för hand.\n// Veckans storm: ett svårt tak per vecka (samma för alla), med få droppar över.\nexport const VECKANS = ${JSON.stringify(out.vecka)};\n`);
    fs.writeFileSync(path.join(HERE, 'banor-vecka-stat.txt'), stat.join('\n') + '\n');
    console.log(`js/veckans.js: ${out.vecka.length} veckostormar`);
  } else {
    const miss = stat.filter((s) => s.includes('MISSLYCK'));
    if (miss.length) { console.log('Misslyckade:\n' + miss.join('\n')); process.exit(1); }
    const { daily, ...rest } = out;
    const js = `// Genererad av tools/banor.mjs ${new Date().toISOString().slice(0, 10)} – ändra inte för hand.\n` +
      `// Varje tak: m = rutnätet (se js/sim.js), n = droppar, need = vatten per kruka, cap = kannan, sol = lösningen.\n` +
      `export const BANOR = ${JSON.stringify(rest)};\nexport const DAGENS = ${JSON.stringify(daily)};\n`;
    fs.writeFileSync(path.join(HERE, '..', 'js', 'banor.js'), js);
    fs.writeFileSync(path.join(HERE, 'banor-stat.txt'), stat.join('\n') + '\n');
    console.log(`js/banor.js: ${Object.values(rest).reduce((a, b) => a + b.length, 0)} tak + ${daily.length} dagens skurar`);
  }
}
