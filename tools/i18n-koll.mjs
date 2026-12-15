// Kollar översättningen: varje svensk sträng som når t() ska ha en engelsk text i js/i18n-en.js.
//   node tools/i18n-koll.mjs        (exit 0 = allt på plats)
// Skriver ut: antal nycklar, saknade översättningar, överflödiga nycklar i EN, platshållare som inte stämmer,
// och alla tecken som pixeltypsnittet saknar (glyferna läses ur assets/manifest-c.json, fonts.font_med.glyphs)
// – i de engelska texterna (fel), i de svenska nycklarna och i övriga strängar i koden (varning: spelkoden
// rättas för sig). Nycklarna samlas av tools/i18n-lista.mjs (t('…') + datatabellerna + sakerna i rummen).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { EN } from '../js/i18n-en.js';
import { collectKeys, manifestEn, jsFiles } from './i18n-lista.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const fonts = JSON.parse(fs.readFileSync(path.join(ROOT, 'assets/manifest-c.json'), 'utf8')).fonts;
const glyphSet = (f) => new Set([' ', ...(Array.isArray(f.glyphs) ? f.glyphs.map((g) => g.ch ?? g.c ?? g) : typeof f.glyphs === 'string' ? [...f.glyphs] : Object.keys(f.glyphs))]);
const GL = glyphSet(fonts.font_med);
const missing = (s) => [...new Set([...s].filter((ch) => ch !== '\n' && !GL.has(ch)))];
const show = (chs) => chs.map((ch) => `«${ch}» U+${ch.codePointAt(0).toString(16).toUpperCase().padStart(4, '0')}`).join(' ');
const ph = (s) => (s.match(/\{\d\}/g) || []).sort().join('');

const keys = await collectKeys();
const list = [...keys.keys()].sort((a, b) => a.localeCompare(b, 'sv'));
let fel = 0;
const head = (s) => console.log('\n' + s);

console.log(`Nycklar: ${list.length}   (engelska texter i EN: ${Object.keys(EN).length})`);
console.log(`Typsnittet font_med har ${GL.size} tecken.`);
for (const [n, f] of Object.entries(fonts)) { const d = [...GL].filter((ch) => !glyphSet(f).has(ch)); if (d.length) console.log(`  OBS: ${n} saknar ${show(d)} som font_med har`); }

const miss = list.filter((k) => typeof EN[k] !== 'string' || !EN[k]);
head(`Saknade översättningar: ${miss.length}`);
for (const k of miss) console.log(`  ${JSON.stringify(k)}  ← ${keys.get(k).join(', ')}`);
fel += miss.length;

const extra = Object.keys(EN).filter((k) => !keys.has(k));
head(`Överflödiga nycklar i EN (används inte i koden): ${extra.length}`);
for (const k of extra) console.log(`  ${JSON.stringify(k)}`);

const phBad = list.filter((k) => typeof EN[k] === 'string' && ph(k) !== ph(EN[k]));
head(`Platshållare som inte stämmer: ${phBad.length}`);
for (const k of phBad) console.log(`  ${JSON.stringify(k)} → ${JSON.stringify(EN[k])}`);
fel += phBad.length;

const enBad = Object.entries(EN).filter(([, v]) => typeof v === 'string' && missing(v).length);
head(`Engelska texter med tecken som typsnittet saknar: ${enBad.length}`);
for (const [k, v] of enBad) console.log(`  ${show(missing(v))}  i ${JSON.stringify(v)}  (nyckel ${JSON.stringify(k)})`);
fel += enBad.length;

const svBad = list.filter((k) => missing(k).length);
head(`Svenska nycklar med tecken som typsnittet saknar (varning, rättas i spelkoden): ${svBad.length}`);
for (const k of svBad) console.log(`  ${show(missing(k))}  i ${JSON.stringify(k)}  ← ${keys.get(k).join(', ')}`);

// övriga strängar i koden (inte nycklar) med tecken som typsnittet saknar. Bara tecken utanför ASCII och «$» i
// vanliga strängar räknas: resten är kod (mallsträngar, reguljära uttryck). Emoji i delningstexten (shareDaily i
// main.js) ritas aldrig och hoppas över.
const emoji = /[\p{Extended_Pictographic}️‍]/u;
const ovr = [];
for (const f of jsFiles()) {
  const lines = fs.readFileSync(path.join(ROOT, f), 'utf8').split('\n');
  let inShare = false;
  lines.forEach((ln, i) => {
    if (f === 'js/main.js') { if (/^\s*shareDaily\(/.test(ln)) inShare = true; else if (inShare && /^\s*\w+\([^)]*\)\s*\{/.test(ln)) inShare = false; }
    if (/^\s*(\/\/|\*|\/\*)/.test(ln)) return;
    for (const m of ln.matchAll(/(['"`])((?:(?!\1)[^\\\n]|\\.)*)\1/g)) {
      const raw = m[2].replace(/\\(['"`\\])/g, '$1');
      if (keys.has(raw)) continue;
      const s = m[1] === '`' ? raw.replace(/\$\{[^}]*\}/g, '') : raw;
      let bad = missing(s).filter((ch) => ch.codePointAt(0) > 126 || (ch === '$' && m[1] !== '`'));
      if (inShare) bad = bad.filter((ch) => !emoji.test(ch));
      if (bad.length) ovr.push(`  ${show(bad)}  i ${JSON.stringify(raw.length > 70 ? raw.slice(0, 70) + '…' : raw)}  ← ${f}:${i + 1}${inShare ? ' (delningstext, ritas inte)' : ''}`);
    }
  });
}
head(`Övriga strängar i koden med tecken som typsnittet saknar (varning): ${ovr.length}`);
ovr.forEach((l) => console.log(l));

// sakerna i rummen har engelska i manifestet: säg till om EN säger något annat
const man = manifestEn(), diff = Object.entries(man).filter(([sv, en]) => typeof EN[sv] === 'string' && EN[sv] !== en);
head(`Saker där EN skiljer sig från manifestets engelska (varning): ${diff.length}`);
for (const [sv, en] of diff) console.log(`  ${JSON.stringify(sv)}: EN ${JSON.stringify(EN[sv])}, manifestet ${JSON.stringify(en)}`);

// korta texter (knappar, rubriker) som blev klart längre än svenskan
const long = list.filter((k) => typeof EN[k] === 'string' && k.length <= 24 && EN[k].length > k.length + 4);
head(`Korta texter där engelskan är mer än 4 tecken längre (titta på knapparna): ${long.length}`);
for (const k of long) console.log(`  ${JSON.stringify(k)} (${k.length}) → ${JSON.stringify(EN[k])} (${EN[k].length})`);

// ---------- de övriga 13 språken (js/i18n-<id>.js: TX, ADJ, VAXT, MAN) ----------
// Arabiska ritas med systemets typsnitt (ui.js) och glyfkollas inte; övriga ska gå att rita med pixeltypsnitten.
// Saknas ett tecken: kör «node tools/i18n-tecken.mjs» och bygg om typsnitten (python tools/pix/c/build.py).
const SPRAK = ['da', 'de', 'es', 'fr', 'id', 'it', 'nb', 'nl', 'pl', 'pt', 'tr', 'vi', 'ar'];
const allGl = Object.values(fonts).map(glyphSet);
const missAll = (s) => [...new Set([...s].filter((ch) => ch !== '\n' && allGl.some((G) => !G.has(ch))))];
for (const id of SPRAK) {
  const f = path.join(ROOT, `js/i18n-${id}.js`);
  if (!fs.existsSync(f)) { head(`${id}: FIL SAKNAS`); fel++; continue; }
  const M = await import(pathToFileURL(f).href);
  const TX = M.TX || {}, rtl = id === 'ar';
  const miss2 = list.filter((k) => typeof TX[k] !== 'string' || !TX[k]);
  const ph2 = list.filter((k) => typeof TX[k] === 'string' && ph(k) !== ph(TX[k]));
  const gl2 = rtl ? [] : [...list.map((k) => TX[k]), ...(M.ADJ || []), ...(M.VAXT || []), ...(M.MAN || [])].filter((v) => typeof v === 'string' && missAll(v).length);
  const bad2 = Object.values(TX).filter((v) => /[“”„‘’·—  ]/.test(v));
  const ark = (M.ADJ?.length === 16 && M.VAXT?.length === 7 && M.MAN?.length === 12) ? 0 : 1;
  const n = miss2.length + ph2.length + gl2.length + bad2.length + ark;
  head(`${id}: ${list.length - miss2.length}/${list.length} texter${n ? `, ${n} fel` : ', allt på plats'}`);
  for (const k of miss2) console.log(`  saknas ${JSON.stringify(k)}`);
  for (const k of ph2) console.log(`  platshållare ${JSON.stringify(k)} → ${JSON.stringify(TX[k])}`);
  for (const v of gl2) console.log(`  tecken ${show(missAll(v))} i ${JSON.stringify(v)}`);
  for (const v of bad2) console.log(`  förbjudet tecken i ${JSON.stringify(v)}`);
  if (ark) console.log('  ADJ (16), VAXT (7) eller MAN (12) har fel längd');
  fel += n;
}

console.log(fel ? `\nFEL: ${fel} sak(er) att rätta.` : '\nAllt på plats: alla nycklar har engelska och de engelska texterna går att rita.');
process.exit(fel ? 1 : 0);
