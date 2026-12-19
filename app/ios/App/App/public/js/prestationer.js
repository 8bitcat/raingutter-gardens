// Prestationerna och topplistorna i Game Center (bonus 12). Varje prestation räknas fram ur sparningen med mal()
// (0–1), så att spelare som redan kommit långt får allt de gjort första gången 1.1 startar. Delvis klara skickas
// med procent. Id:t i Game Center är 'raingutter.<id>'. Samma tabell blir app/gamecenter.json (node tools/gc-json.mjs),
// som app/tools/asc-gamecenter.mjs läser. Poängen är högst 100 per prestation och 1 000 totalt (Apple).
import { save, KVARTER, levelCount, roomSolved, roomStars, totalStars } from './state.js';
import { gv } from './gavor.js';
import { gcAchieve, gcScore } from './gamecenter.js';

const FRIA = ['k1', 'k2', 'k3', 'k4'];
const fria = () => FRIA.reduce((a, k) => a + roomSolved(k), 0);
const friaMax = () => FRIA.reduce((a, k) => a + levelCount(k), 0) || 60;
const friaStj = () => FRIA.reduce((a, k) => a + roomStars(k), 0);
const kv = (k) => () => roomSolved(k) / Math.max(1, levelCount(k));
const dagliga = () => Object.keys(save.daily || {}).length;
const VANLIGA = ['sunflower', 'tomato', 'rose', 'rainlily', 'lavender', 'pumpkin', 'moonflower'];
const guld = () => (Object.values(save.stars || {}).some((a) => (a || []).some((s) => s >= 3)) || Object.values(save.daily || {}).some((d) => d?.stars >= 3) ? 1 : 0);
const q = (n, m) => Math.min(1, n / m);

// [id, poäng, namn sv, namn en, text sv, text en, mal()]
export const PRESTATIONER = [
  ['tak1', 10, 'Första taket', 'First Roof', 'Rädda ditt första tak', 'Save your first roof', () => q(fria() + dagliga(), 1)],
  ['tak10', 20, 'Tio tak', 'Ten Roofs', 'Rädda 10 tak i staden', 'Save 10 roofs in town', () => q(fria(), 10)],
  ['tak30', 40, 'Trettio tak', 'Thirty Roofs', 'Rädda 30 tak i staden', 'Save 30 roofs in town', () => q(fria(), 30)],
  ['tak60', 80, 'Hela staden', 'The Whole Town', 'Rädda alla 60 tak i de fyra kvarteren', 'Save all 60 roofs in the four districts', () => q(fria(), friaMax())],
  ['k1', 30, 'Kopparbacken räddad', 'Copper Hill Saved', 'Rädda alla tak i Kopparbacken', 'Save every roof on Copper Hill', kv('k1')],
  ['k2', 40, 'Bladgränd räddad', 'Leaf Lane Saved', 'Rädda alla tak i Bladgränd', 'Save every roof on Leaf Lane', kv('k2')],
  ['k3', 50, 'Luckhusen räddade', 'Hatch Houses Saved', 'Rädda alla tak i Luckhusen', 'Save every roof in Hatch Houses', kv('k3')],
  ['k4', 60, 'Stuprörstorget räddat', 'Downpipe Square Saved', 'Rädda alla tak på Stuprörstorget', 'Save every roof on Downpipe Square', kv('k4')],
  ['storm', 100, 'Stormkvarteret räddat', 'Storm Quarter Saved', 'Rädda alla 30 tak i Stormkvarteret', 'Save all 30 roofs in the Storm Quarter', kv('storm')],
  ['guld', 10, 'Guldkannan', 'The Golden Can', 'Fyll guldkannan och få tre stjärnor', 'Fill the golden can for three stars', guld],
  ['stj100', 40, 'Hundra stjärnor', 'A Hundred Stars', 'Samla 100 stjärnor', 'Collect 100 stars', () => q(totalStars(), 100)],
  ['stj180', 100, 'Alla stjärnor', 'Every Star', 'Tre stjärnor på alla 60 tak i de fyra kvarteren', 'Three stars on all 60 roofs in the four districts', () => q(friaStj(), friaMax() * 3)],
  ['dagens1', 10, 'Första skuren', 'First Shower', 'Klara dagens skur', 'Solve the daily shower', () => q(dagliga(), 1)],
  ['dagens7', 30, 'En vecka av skurar', 'A Week of Showers', 'Klara dagens skur 7 gånger', 'Solve the daily shower 7 times', () => q(dagliga(), 7)],
  ['dagens30', 60, 'Regnmästare', 'Rain Master', 'Klara dagens skur 30 gånger', 'Solve the daily shower 30 times', () => q(dagliga(), 30)],
  ['svit7', 30, 'En vecka i rad', 'A Week in a Row', 'Ta emot dagens gåva 7 dagar i rad', "Claim the daily gift 7 days in a row", () => q(gv.best | 0, 7)],
  ['svit30', 80, 'En månad i rad', 'A Month in a Row', 'Ta emot dagens gåva 30 dagar i rad', "Claim the daily gift 30 days in a row", () => q(gv.best | 0, 30)],
  ['skord1', 10, 'Första skörden', 'First Harvest', 'Skörda en planta i växthuset', 'Harvest a plant in the greenhouse', () => q(save.harvests | 0, 1)],
  ['sorter', 60, 'Hela växthuset', 'The Full Greenhouse', 'Lås upp alla sju sorterna i växthuset', 'Unlock all seven kinds in the greenhouse', () => q(VANLIGA.filter((s) => save.unlocked?.includes(s)).length, 7)],
  ['skord100', 50, 'Hundra skördar', 'A Hundred Harvests', 'Skörda 100 plantor i växthuset', 'Harvest 100 plants in the greenhouse', () => q(save.harvests | 0, 100)],
  ['van', 20, 'En vän i staden', 'A Friend in Town', 'Lägg till en vän med vänkoden', 'Add a friend with their friend code', () => (save.van ? 1 : 0)],
  ['julros', 40, 'Julrosen', 'The Christmas Rose', 'Skörda en julros i växthuset', 'Harvest a Christmas rose in the greenhouse', () => ((save.julrosor | 0) > 0 ? 1 : 0)],
];

// skicka allt som har ändrats (gamecenter.js skickar bara det som är nytt eller högre, och köar utan inloggning)
export function gcKolla() {
  try {
    for (const [id, , , , , , mal] of PRESTATIONER) {
      const p = Math.floor(Math.max(0, Math.min(1, mal())) * 100);
      if (p > 0) gcAchieve('raingutter.' + id, p);
    }
    const st = totalStars(); if (st > 0) gcScore('stjarnor', st);
    if ((save.harvests | 0) > 0) gcScore('skordar', save.harvests | 0);
  } catch { /* Game Center får aldrig stoppa spelet */ }
}
// dagens skur: tid i hundradelar (bara med tre stjärnor, så att topplistan visar riktiga lösningar)
export function gcDagens(secs, stars) { if (stars >= 3 && secs > 0) gcScore('dagens', Math.round(secs * 100)); }
export function gcVecka(secs, stars) { if (stars >= 3 && secs > 0) gcScore('veckans', Math.round(secs * 100)); }
export const _prest = { FRIA, KVARTER };
