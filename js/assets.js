// Grafiken (pixlarna i assets/, ritade i kod av tools/pix/): tre manifest – a miljön, b figurerna, c gränssnittet och typsnitten.
// Saknas en bild ritas en enkel reserv, så att spelet alltid går att köra.
const A = { sprites: {}, fonts: {}, rooms: {}, kvarter: {}, greenhouse: null, ready: false };
const img = (src) => new Promise((res) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(null); i.src = src; });
async function json(src) { try { const r = await fetch(src, { cache: 'no-cache' }); return (r.ok || r.status === 0) ? await r.json() : null; } catch { return null; } }

const RENAME = [{ rain: 'rain_fx' }, { can: 'gcan', seed: 'seed_fx' }, {}];
export async function loadAssets() {
  const ms = await Promise.all(['a', 'b', 'c'].map((l) => json(`assets/manifest-${l}.json`)));
  const jobs = [];
  ms.forEach((m, mi) => {
    if (!m) return;
    // namn som finns i två manifest: miljöns regnslöja och figurernas kanna/frö får egna namn (ikonerna heter likadant)
    for (const [k0, v] of Object.entries(m.sprites || {})) { const k = RENAME[mi]?.[k0] || k0; const s = { frames: 1, ...v, img: null }; A.sprites[k] = s; jobs.push(img('assets/' + v.file).then((i) => { s.img = i; if (i && !v.w) { s.w = i.width; s.h = i.height; } })); }
    for (const [k, v] of Object.entries(m.fonts || {})) { const f = { ...v, img: null, tint: new Map() }; A.fonts[k] = f; jobs.push(img('assets/' + v.file).then((i) => { f.img = i; })); }
    if (m.rooms) Object.assign(A.rooms, m.rooms);
    if (m.kvarter) Object.assign(A.kvarter, m.kvarter);
    if (m.greenhouse) A.greenhouse = m.greenhouse;
  });
  await Promise.all(jobs);
  A.ready = true;
  return A;
}
export const assets = A;
// Wrens rock (köpet «coats», rapporten p6): byter bilderna under samma namn, så att all ritkod fungerar som förut
const WREN = ['wren', 'wren_face_happy', 'wren_face_neutral', 'wren_face_think', 'wren_face_wow'], ORIG = {};
export function wrenRock(v) {
  for (const n of WREN) {
    if (!ORIG[n]) ORIG[n] = A.sprites[n];
    const alt = v ? A.sprites[n + '_' + v] : null;
    A.sprites[n] = alt && alt.img ? alt : ORIG[n];
  }
}
export const wrenBild = (n, v) => (v ? A.sprites[n + '_' + v] : ORIG[n] || A.sprites[n]);
export const spr = (name) => { const s = A.sprites[name]; return s && s.img ? s : null; };

// rita en bildruta ur en remsa. x,y = övre vänstra hörnet. → true om bilden fanns
export function draw(ctx, name, x, y, frame = 0, flip = false) {
  const s = A.sprites[name];
  if (!s || !s.img) return false;
  const f = ((frame | 0) % s.frames + s.frames) % s.frames;
  x = Math.round(x); y = Math.round(y);
  if (flip) { ctx.save(); ctx.translate(x + s.w, y); ctx.scale(-1, 1); ctx.drawImage(s.img, f * s.w, 0, s.w, s.h, 0, 0, s.w, s.h); ctx.restore(); }
  else ctx.drawImage(s.img, f * s.w, 0, s.w, s.h, x, y, s.w, s.h);
  return true;
}
// fotpunkten (nederkant mitten) i x,y
export const drawFoot = (ctx, name, x, y, frame = 0, flip = false) => { const s = A.sprites[name]; return s ? draw(ctx, name, x - (s.w >> 1), y - s.h, frame, flip) : false; };
// vilken ruta en animation visar vid tiden t (sekunder). once = stannar på sista rutan
export function animFrame(name, anim, t, once = false) {
  const s = A.sprites[name];
  if (!s) return 0;
  const a = s.anims?.[anim];
  if (!a) { const fps = s.fps || 6; const k = Math.floor(t * fps); return once ? Math.min(s.frames - 1, k) : k % s.frames; }
  const k = Math.floor(Math.max(0, t) * a[2]);
  return a[0] + (once ? Math.min(a[1] - 1, k) : k % a[1]);
}
export const animLen = (name, anim) => { const a = A.sprites[name]?.anims?.[anim]; return a ? a[1] / a[2] : 0; };
