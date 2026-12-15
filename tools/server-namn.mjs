// Skriver spelarnamnens ordlistor för alla 15 språk till server/src/namn-sprak.js (ur js/namn.js och js/i18n-<id>.js),
// så att servern skriver vännernas namn i pushtexterna på mottagarens språk.  node tools/server-namn.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const out = {};
for (const id of ['da', 'de', 'es', 'fr', 'id', 'it', 'nb', 'nl', 'pl', 'pt', 'tr', 'vi', 'ar']) {
  const M = await import(pathToFileURL(path.join(ROOT, `js/i18n-${id}.js`)).href);
  out[id] = { adj: M.ADJ, vaxt: M.VAXT, ordning: M.NAMN_ORDNING || 'av' };
}
fs.writeFileSync(path.join(ROOT, 'server/src/namn-sprak.js'), `// Skrivs av tools/server-namn.mjs – ändra i js/i18n-<id>.js och kör om.\nexport const NAMN_SPRAK = ${JSON.stringify(out, null, 1)};\n`);
console.log('server/src/namn-sprak.js:', Object.keys(out).join(' '));
