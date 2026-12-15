// Samlar bokstäverna utanför ASCII som översättningarna använder (utom arabiskan, som ritas med systemets
// typsnitt) och skriver dem, med versal och gemen, till tools/pix/c/extra.txt. Typsnitten bygger dem sedan
// ur grundbokstäverna (tools/pix/c/fontext.py):  node tools/i18n-tecken.mjs && python tools/pix/c/build.py
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BAS = new Set([...' !"#%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_abcdefghijklmnopqrstuvwxyz{|}~ÅÄÖåäöÉéÜü«»…–•×°★♥→←↑↓✓']);
const ut = new Set();
const ta = (s) => { for (const ch of String(s)) if (!BAS.has(ch) && ch !== '\n' && /\p{L}|[¡¿]/u.test(ch) && !/[֐-ࣿיִ-﻿]/.test(ch)) { ut.add(ch); for (const v of [ch.toUpperCase(), ch.toLowerCase()]) if (v.length === 1 && !BAS.has(v)) ut.add(v); } };
for (const id of ['da', 'de', 'es', 'fr', 'id', 'it', 'nb', 'nl', 'pl', 'pt', 'tr', 'vi']) {
  const M = await import(pathToFileURL(path.join(ROOT, `js/i18n-${id}.js`)).href);
  for (const v of [...Object.values(M.TX), ...M.ADJ, ...M.VAXT, ...M.MAN]) ta(v);
}
const { SPRAK } = await import(pathToFileURL(path.join(ROOT, 'js/i18n.js')).href);
for (const [, n] of SPRAK) ta(n);
ta('İı');   // turkiska versaler/gemener åt båda hållen
const s = [...ut].sort((a, b) => a.codePointAt(0) - b.codePointAt(0)).join('');
fs.writeFileSync(path.join(ROOT, 'tools/pix/c/extra.txt'), s + '\n');
console.log(`${ut.size} tecken → tools/pix/c/extra.txt\n${s}`);
