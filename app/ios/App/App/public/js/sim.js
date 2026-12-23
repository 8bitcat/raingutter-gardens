// Vattnet: en liten partikelsimulering i ett rutnät av celler (2×2 spelpixlar, 8×8 celler per ruta på 16 px).
// Varje droppe är en cell som faller, rullar nerför lutningar och rinner av kanter, och dropparna stöter i varandra
// (så att vatten kan bli en pöl bakom en stängd lucka). Simuleringen är deterministisk (eget frö), så att samma tak
// med samma inställningar alltid ger samma resultat: bangeneratorn (tools/banor.mjs) kör den i Node och kontrollerar
// att varje tak går att klara med tre stjärnor, och spelet kör den varje bildruta.
//
// Banan (packad): { m: [rader], n: droppar, need: [per kruka, vänster→höger], cap: kannans storlek, sol: 'tillstånd' }
//   tecken:  .  tomt          #  tegelmur         ^  murkrön        =  stenhylla
//            \  takfall ner åt höger             /  takfall ner åt vänster
//            G  fast ränna ner åt höger          g  fast ränna ner åt vänster
//            R/r  vridbar ränna (ner åt höger/vänster)
//            B/b  blad fäst till vänster (utfällt/hopfällt) – utfällt rinner vattnet åt höger
//            D/d  blad fäst till höger (utfällt/hopfällt) – utfällt rinner vattnet åt vänster
//            H/h  lucka (stängd/öppen)        S/s  stuprör (utlopp åt höger/vänster)
//            P/p  pump (på/av): på suger den upp vattnet och släpper ut det ur sitt utlopp o högre upp; av rinner
//                 vattnet rakt igenom. Pump nr k (läsordning) hör till utlopp nr k (läsordning). (Pumphuset, rapporten s1)
//            K/k  kamin (tänd/släckt) – tänd smälter den isen i rutorna till vänster och höger om sig
//            i    isblock: fast som en mur, men smält (genomsläppligt) när en tänd kamin står bredvid (Frostkvarteret, s5)
//            V/v  ångpanna (ånga åt höger/vänster): vattnet i tratten blir ånga som stiger snett uppåt två rutor
//                 och regnar ner igen (Ångbacken, rapporten s5)
//            1–4  kruka (tomat, ros, solros, lavendel)    C  guldkannan    c  molnet (översta raden)
export const CPT = 8;               // celler per ruta
export const CELL = 2;              // spelpixlar per cell
export const KINDS = ['tomato', 'rose', 'sunflower', 'lavender'];
const TOG = { R: ['gutter', 0], r: ['gutter', 1], B: ['leafL', 1], b: ['leafL', 0], D: ['leafR', 1], d: ['leafR', 0], H: ['hatch', 1], h: ['hatch', 0], S: ['spout', 0], s: ['spout', 1], P: ['pump', 1], p: ['pump', 0], K: ['heater', 1], k: ['heater', 0], V: ['kettle', 0], v: ['kettle', 1] };
// tillståndens tecken (för lösningen och startläget): för varje sort, tecknet för tillstånd 0 och 1
const STCH = { gutter: ['R', 'r'], leafL: ['b', 'B'], leafR: ['d', 'D'], hatch: ['h', 'H'], spout: ['S', 's'], pump: ['p', 'P'], heater: ['k', 'K'], kettle: ['V', 'v'] };
export const isToggle = (ch) => !!TOG[ch];

export function rng(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// ---------- banan ----------
export function parse(L) {
  const rows = L.m, h = rows.length, w = rows[0].length;
  const P = { w, h, n: L.n, cap: L.cap | 0, pieces: [], fixed: [], pots: [], can: null, cloud: null, raw: L };
  let pi = 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const ch = rows[y][x];
    if (ch === '.') continue;
    if (ch === 'c') { if (!P.cloud) P.cloud = { x0: x, x1: x }; else P.cloud.x1 = x; continue; }
    if (TOG[ch]) { const [t, s] = TOG[ch]; P.pieces.push({ t, x, y, s, s0: s, i: P.pieces.length }); continue; }
    if (ch >= '1' && ch <= '4') { P.pots.push({ x, y, kind: KINDS[+ch - 1], need: (L.need && L.need[pi++]) || 6, n: 0 }); continue; }
    if (ch === 'C') { P.can = { x, y, need: L.cap || 6, n: 0 }; continue; }
    P.fixed.push({ t: ch, x, y });
  }
  // pumparna och deras utlopp, parvis i läsordning
  const outs = P.fixed.filter((f) => f.t === 'o');
  P.pieces.filter((p) => p.t === 'pump').forEach((p, k) => { p.out = outs[k] || null; });
  return P;
}
// lösningen / ett läge som sträng av tillståndstecken i bitarnas ordning
export const stateStr = (P, states) => P.pieces.map((p, i) => STCH[p.t][states[i]]).join('');
export function strStates(P, s) { return P.pieces.map((p, i) => { const ch = s[i]; return ch ? TOG[ch][1] : p.s0; }); }

// ---------- geometrin i en ruta: fast (1) eller fångstzon (vilken kruka) ----------
function cellsOf(t, s, put) {
  const all = (y0, y1) => { for (let cy = y0; cy <= y1; cy++) for (let cx = 0; cx < 8; cx++) put(cx, cy); };
  switch (t) {
    case '#': case '^': all(0, 7); break;
    case '=': all(0, 1); break;
    case '\\': for (let cx = 0; cx < 8; cx++) for (let cy = cx; cy < 8; cy++) put(cx, cy); break;
    case '/': for (let cx = 0; cx < 8; cx++) for (let cy = 7 - cx; cy < 8; cy++) put(cx, cy); break;
    case 'gutter': case 'G': case 'g': {
      const left = t === 'g' || (t === 'gutter' && s === 1);
      for (let i = 0; i < 8; i++) { const b = 2 + Math.floor(i * 3 / 7), cx = left ? 7 - i : i; put(cx, b); put(cx, b + 1); }
      put(left ? 7 : 0, 1);
      break;
    }
    case 'leafL': if (s) for (let cx = 0; cx < 8; cx++) { const b = 2 + Math.floor(cx * 2 / 7); put(cx, b); put(cx, b + 1); } break;
    case 'leafR': if (s) for (let i = 0; i < 8; i++) { const b = 2 + Math.floor(i * 2 / 7); put(7 - i, b); put(7 - i, b + 1); } break;
    case 'hatch': if (s) all(6, 7); break;
    case 'spout': for (let cy = 0; cy < 5; cy++) { put(0, cy); put(7, cy); } for (let cy = 5; cy < 8; cy++) for (let cx = 1; cx < 7; cx++) put(cx, cy); break;
    // pumpen: på = tratt med botten (som stupröret), av = bara sidorna, vattnet faller rakt igenom
    case 'pump': for (let cy = 0; cy < 8; cy++) { if (cy < 5 || !s) { put(0, cy); put(7, cy); } } if (s) for (let cy = 5; cy < 8; cy++) for (let cx = 1; cx < 7; cx++) put(cx, cy); break;
    // pumpens utlopp: ett munstycke överst i rutan, vattnet kommer ut under det
    case 'o': for (let cy = 0; cy < 4; cy++) for (let cx = 2; cx < 6; cx++) put(cx, cy); break;
    // kaminen: en låg spis i rutans nedre halva (vattnet rinner av den)
    case 'heater': for (let cy = 4; cy < 8; cy++) for (let cx = 1; cx < 7; cx++) put(cx, cy); break;
    // isblocket: fast när det är fruset (s = 0), borta när det har smält (s = 1)
    case 'i': if (!s) all(0, 7); break;
    // ångpannan: tratt med botten, som stupröret
    case 'kettle': for (let cy = 0; cy < 5; cy++) { put(0, cy); put(7, cy); } for (let cy = 5; cy < 8; cy++) for (let cx = 1; cx < 7; cx++) put(cx, cy); break;
    default: break;
  }
}

// ---------- simuleringen ----------
// opts: { seed, states } → sim med step(), toggle(i), drops, events, done, result()
export function makeSim(P, opts = {}) {
  const W = P.w * CPT, H = P.h * CPT, roofY = H - 1;
  const R = rng(opts.seed ?? 12345);
  const states = (opts.states || P.pieces.map((p) => p.s0)).slice();
  const solid = new Uint8Array(W * H), zone = new Int16Array(W * H), occ = new Uint8Array(W * H);
  const targets = [...P.pots.map((p) => ({ ...p, n: 0, kind: p.kind })), ...(P.can ? [{ ...P.can, n: 0, can: true }] : [])];
  const spouts = [];
  const sim = { P, W, H, states, drops: [], events: [], frame: 0, emitted: 0, lost: 0, targets, done: false, still: 0 };

  function build() {
    solid.fill(0); zone.fill(0);
    const put = (tx, ty) => (cx, cy) => { solid[(ty * 8 + cy) * W + tx * 8 + cx] = 1; };
    // isen smälter i rutorna bredvid en tänd kamin
    const warm = new Set();
    P.pieces.forEach((p, i) => { if (p.t === 'heater' && states[i]) { warm.add((p.x - 1) + ',' + p.y); warm.add((p.x + 1) + ',' + p.y); } });
    sim.warm = warm;
    for (const f of P.fixed) cellsOf(f.t, f.t === 'i' && warm.has(f.x + ',' + f.y) ? 1 : 0, put(f.x, f.y));
    P.pieces.forEach((p, i) => cellsOf(p.t, states[i], put(p.x, p.y)));
    // krukor och kannan: väggar + fångstzon (full = fylld med jord/vatten, alltså fast)
    targets.forEach((tg, k) => {
      const y0 = tg.can ? 3 : 2, bx = tg.x * 8, by = tg.y * 8;
      for (let cy = y0; cy < 8; cy++) { solid[(by + cy) * W + bx] = 1; solid[(by + cy) * W + bx + 7] = 1; }
      for (let cy = y0; cy < 8; cy++) for (let cx = 1; cx < 7; cx++) { const j = (by + cy) * W + bx + cx; if (tg.n >= tg.need) solid[j] = 1; else zone[j] = k + 1; }
    });
    // droppar som hamnat inne i något fast (biten vreds runt dem) flyttas upp
    for (const d of sim.drops) {
      if (!solid[d.y * W + d.x]) continue;
      occ[d.y * W + d.x] = 0;
      let k = 0; while (k < 10 && d.y > 0 && (solid[d.y * W + d.x] || occ[d.y * W + d.x])) { d.y--; k++; }
      if (solid[d.y * W + d.x] || occ[d.y * W + d.x]) d.dead = 1; else occ[d.y * W + d.x] = 1;
    }
    sim.drops = sim.drops.filter((d) => !d.dead);
    spouts.length = 0;
    P.pieces.forEach((p, i) => { if (p.t === 'spout' || p.t === 'kettle' || (p.t === 'pump' && p.out)) spouts.push({ p, i, q: [], pump: p.t === 'pump', steam: p.t === 'kettle' }); });
  }
  const spoutQ = new Map();   // bitens index → kö av droppar på väg genom röret
  build();
  sim.solid = solid; sim.zone = zone;

  const free = (x, y) => x >= 0 && x < W && y >= 0 && y < H && !solid[y * W + x] && !occ[y * W + x];
  const ev = (e) => { sim.events.push(e); };
  function remove(d) { d.dead = 1; occ[d.y * W + d.x] = 0; }
  // en droppe har flyttat till (x,y): fångas den, spills den, eller hamnar den i ett stuprör?
  function arrive(d) {
    const j = d.y * W + d.x, z = zone[j];
    if (z) {
      const tg = targets[z - 1];
      remove(d); tg.n++;
      ev({ e: 'catch', k: z - 1, x: d.x, y: d.y, can: !!tg.can });
      if (tg.n >= tg.need) { ev({ e: 'full', k: z - 1, can: !!tg.can }); build(); }
      return true;
    }
    if (d.y >= roofY) { remove(d); sim.lost++; ev({ e: 'lost', x: d.x, y: d.y, roof: true }); return true; }
    // stuprörets tratt
    const tx = d.x >> 3, ty = d.y >> 3, cx = d.x & 7, cy = d.y & 7;
    for (const sp of spouts) if (sp.p.x === tx && sp.p.y === ty && cx >= 1 && cx <= 6 && cy >= 1 && cy <= 4 && !(sp.pump && !states[sp.i])) {   // en avslagen pump tar inget, men tömmer sitt rör
      remove(d);
      let q = spoutQ.get(sp.i); if (!q) spoutQ.set(sp.i, (q = []));
      q.push(sim.frame + (sp.pump ? 10 + 3 * Math.max(0, sp.p.y - sp.p.out.y) : sp.steam ? 6 : 8));
      ev({ e: sp.pump ? 'pump' : sp.steam ? 'kettle' : 'spout', i: sp.i });
      return true;
    }
    return false;
  }
  function emitSpouts() {
    for (const sp of spouts) {
      const q = spoutQ.get(sp.i); if (!q || !q.length || q[0] > sim.frame) continue;
      if (sp.pump) {   // ut ur pumpens utlopp, rakt ner
        const o = sp.p.out, px = o.x * 8 + 3 + (sim.frame & 1), py = o.y * 8 + 5;
        if (!free(px, py)) continue;
        q.shift();
        const d = { x: px, y: py, vy: 0.4, acc: 0, sl: 0, dir: sim.frame & 2 ? 1 : -1, mv: 0, still: 0, id: sim.idc++ };
        occ[py * W + px] = 1; sim.drops.push(d); ev({ e: 'pumpout', i: sp.i, x: px, y: py });
        arrive(d);
        continue;
      }
      if (sp.steam) {   // ånga upp ur pannans skorsten, snett uppåt åt det håll pannan står
        const right = states[sp.i] === 0, px = sp.p.x * 8 + (right ? 5 : 2), py = sp.p.y * 8 - 1;
        if (py < 0) { q.shift(); sim.lost++; continue; }
        if (!free(px, py)) continue;
        q.shift();
        const d = { x: px, y: py, vy: 0, acc: 0, sl: 0, dir: right ? 1 : -1, mv: 0, still: 0, id: sim.idc++, steam: 1, rise: 0 };
        occ[py * W + px] = 1; sim.drops.push(d); ev({ e: 'steam', i: sp.i, x: px, y: py });
        continue;
      }
      const right = states[sp.i] === 0, ox = right ? sp.p.x * 8 + 8 : sp.p.x * 8 - 1, oy = sp.p.y * 8 + 5;
      if (ox < 0 || ox >= W) { q.shift(); sim.lost++; ev({ e: 'lost', x: Math.max(0, Math.min(W - 1, ox)), y: oy }); continue; }
      if (!free(ox, oy)) continue;
      q.shift();
      const d = { x: ox, y: oy, vy: 0, acc: 0, sl: 0, dir: right ? 1 : -1, mv: 4, still: 0, id: sim.idc++ };
      occ[oy * W + ox] = 1; sim.drops.push(d);
      if (!arrive(d)) { /* vidare */ }
    }
  }
  sim.idc = 0;

  sim.toggle = (i) => { states[i] = states[i] ? 0 : 1; build(); ev({ e: 'toggle', i }); };

  sim.step = () => {
    if (sim.done) return;
    sim.frame++;
    // molnet släpper en droppe var rate:e bildruta
    const C = P.cloud, rate = P.raw.rate || 5;
    if (C && sim.emitted < P.n && sim.frame % rate === 1) {
      for (let k = 0; k < 6; k++) {
        const x = C.x0 * 8 + 1 + Math.floor(R() * ((C.x1 - C.x0 + 1) * 8 - 2)), y = 3;
        if (free(x, y)) { const d = { x, y, vy: 0.5, acc: 0, sl: 0, dir: R() < 0.5 ? -1 : 1, mv: 0, still: 0, id: sim.idc++ }; occ[y * W + x] = 1; sim.drops.push(d); sim.emitted++; ev({ e: 'emit', x, y }); arrive(d); break; }
      }
    }
    emitSpouts();
    let moving = 0;
    for (const d of sim.drops) {
      if (d.dead) continue;
      const ox = d.x, oy = d.y;
      occ[d.y * W + d.x] = 0;
      let gone = false;
      // ånga: stiger snett uppåt en cell per bildruta (rakt upp om det snea är stängt) och blir vatten igen efter
      // två rutor eller när den slår i något
      if (d.steam) {
        let nx = d.x + d.dir, ny = d.y - 1;
        if (!free(nx, ny)) { nx = d.x; if (!free(nx, ny)) nx = null; }
        if (nx !== null) { d.x = nx; d.y = ny; d.rise++; }
        if (nx === null || d.rise >= 16) { d.steam = 0; d.vy = 0; ev({ e: 'condense', x: d.x, y: d.y }); }
        occ[d.y * W + d.x] = 1; d.still = 0; moving++;
        continue;
      }
      // utkastad ur ett stuprör: åker åt sidan några bildrutor
      if (d.mv > 0) { d.mv--; if (free(d.x + d.dir, d.y)) { d.x += d.dir; if (arrive(d)) gone = true; } else d.mv = 0; }
      // fall
      let fell = false;
      if (!gone) {
        if (free(d.x, d.y + 1)) {
          d.vy = Math.min(d.vy + 0.18, 2.6); d.acc += d.vy;
          while (d.acc >= 1 && !gone) { d.acc -= 1; if (free(d.x, d.y + 1)) { d.y++; fell = true; if (arrive(d)) gone = true; } else { d.acc = 0; break; } }
          if (!fell && !gone) fell = true;   // samlar fart (under en cell den här rutan)
        } else {
          if (d.vy > 1.2) ev({ e: 'land', x: d.x, y: d.y, v: d.vy });
          d.vy = 0; d.acc = 0;
        }
      }
      // på en yta: rinn nerför lutningen, annars åt det håll droppen redan rör sig
      if (!gone && !fell) {
        d.sl += 0.62;
        if (d.sl >= 1) {
          d.sl -= 1;
          const dl = free(d.x - 1, d.y + 1), dr = free(d.x + 1, d.y + 1);
          let m = 0;
          if (dl && dr) m = d.dir; else if (dl) m = -1; else if (dr) m = 1;
          if (m) { d.x += m; d.y += 1; d.dir = m; if (arrive(d)) gone = true; }
          else if (free(d.x + d.dir, d.y)) { d.x += d.dir; if (arrive(d)) gone = true; }
          else if (free(d.x - d.dir, d.y) && R() < 0.5) { d.dir = -d.dir; }
          else d.dir = -d.dir;
          if (!gone && (d.x < 0 || d.x >= W)) { remove(d); sim.lost++; ev({ e: 'lost', x: d.x, y: d.y }); gone = true; }
        }
      }
      if (gone) continue;
      if (d.x !== ox || d.y !== oy) { d.still = 0; moving++; } else d.still++;
      // droppar som bara vandrar i sidled (på en full kruka, en hylla) kommer aldrig någonstans: räkna tiden sedan
      // droppen senast kom längre ner
      if (d.y !== oy) d.flat = 0; else d.flat = (d.flat || 0) + 1;
      occ[d.y * W + d.x] = 1;
    }
    if (sim.drops.some((d) => d.dead)) sim.drops = sim.drops.filter((d) => !d.dead);
    // klart när allt är fullt (mer vatten ändrar inget), eller när molnet är tomt, rören tomma och inget vatten
    // har kommit längre ner på 1,5 sekunder
    if (targets.every((t) => t.n >= t.need)) sim.done = true;
    const pipe = [...spoutQ.values()].some((q) => q.length);
    if (sim.emitted >= P.n && !pipe && (sim.drops.length === 0 || sim.drops.every((d) => d.still > 75 || (d.flat || 0) > 90))) sim.done = true;
    if (sim.frame > 6000) sim.done = true;
  };

  sim.result = () => {
    const pots = targets.filter((t) => !t.can), can = targets.find((t) => t.can);
    const win = pots.every((t) => t.n >= t.need);
    const cn = can ? can.n : 0, cc = can ? can.need : 0;
    const stars = !win ? 0 : !can ? 3 : 1 + (cn >= Math.ceil(cc / 2) ? 1 : 0) + (cn >= cc ? 1 : 0);
    return { win, stars, can: cn, cap: cc, lost: sim.lost, frames: sim.frame, pots: pots.map((t) => t.n) };
  };
  return sim;
}

// hela skuren på en gång (bangeneratorn och tipset)
export function runSim(P, states, seed = 12345, max = 6000) {
  const s = makeSim(P, { states, seed });
  while (!s.done && s.frame < max) s.step();
  return s.result();
}
