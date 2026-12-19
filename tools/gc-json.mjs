// Skriver app/gamecenter.json (läses av app/tools/asc-gamecenter.mjs) ur js/prestationer.js och topplistorna nedan,
// så att spelet och App Store Connect alltid har samma id:n och texter.
//   node tools/gc-json.mjs
// Bilderna: app/store/gamecenter/<id>.png (1024×1024, tools/pix/gc_bilder.py).
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
// prestationer.js importerar spelets moduler (localStorage behövs inte för tabellen, men state.js läser den)
globalThis.localStorage = { getItem: () => null, setItem() {} };
const { PRESTATIONER } = await import('../js/prestationer.js');

const leaderboards = [
  { id: 'stjarnor', referens: 'Stjärnor (alla tak)', namn: { sv: 'Stjärnor', en: 'Stars' }, format: 'INTEGER', sort: 'DESC', typ: 'BEST_SCORE', min: 1, max: 1000,
    enhet: { sv: ' stjärnor', en: ' stars' }, enhetEtt: { sv: ' stjärna', en: ' star' } },
  // dagens skur: tid i hundradelar, lägst vinner, nollas varje dygn vid svensk midnatt (23:00 UTC)
  { id: 'dagens', referens: 'Dagens skur (tid, varje dag)', namn: { sv: 'Dagens skur', en: 'Daily Shower' }, format: 'ELAPSED_TIME_CENTISECOND', sort: 'ASC', typ: 'BEST_SCORE', min: 100, max: 360000,
    recurring: { start: '2026-12-16T23:00:00Z', duration: 'PT24H', rule: 'FREQ=DAILY;INTERVAL=1' } },
  // Veckans storm (rapporten s6): tid i hundradelar, nollas varje måndag vid svensk midnatt
  { id: 'veckans', referens: 'Veckans storm (tid, varje vecka)', namn: { sv: 'Veckans storm', en: 'Storm of the Week' }, format: 'ELAPSED_TIME_CENTISECOND', sort: 'ASC', typ: 'BEST_SCORE', min: 100, max: 360000,
    recurring: { start: '2026-12-20T23:00:00Z', duration: 'PT168H', rule: 'FREQ=DAILY;INTERVAL=7' } },
  { id: 'skordar', referens: 'Skördar i växthuset', namn: { sv: 'Skördar i växthuset', en: 'Greenhouse Harvests' }, format: 'INTEGER', sort: 'DESC', typ: 'BEST_SCORE', min: 1, max: 1000000,
    enhet: { sv: ' skördar', en: ' harvests' }, enhetEtt: { sv: ' skörd', en: ' harvest' } },
];
const achievements = PRESTATIONER.map(([id, poang, nsv, nen, tsv, ten]) => ({
  id, referens: `${nsv} (${id})`, poang, dold: false,
  namn: { sv: nsv, en: nen }, fore: { sv: tsv, en: ten }, efter: { sv: tsv, en: ten },
  bild: `store/gamecenter/${id}.png`,
}));
const summa = achievements.reduce((a, x) => a + x.poang, 0);
const ut = {
  _om: 'Skapad av tools/gc-json.mjs ur js/prestationer.js – ändra där, inte här. Läses av app/tools/asc-gamecenter.mjs (koll | allt | version | inskick). id blir raingutter.<id> i App Store Connect och i spelet.',
  leaderboards, achievements,
};
fs.writeFileSync(path.join(ROOT, 'app/gamecenter.json'), JSON.stringify(ut, null, 2) + '\n');
console.log(`app/gamecenter.json: ${leaderboards.length} topplistor, ${achievements.length} prestationer, ${summa} poäng`);
