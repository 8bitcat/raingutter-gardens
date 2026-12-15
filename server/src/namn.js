// Raingutter Gardens – spelarnamnen. Ingen skriver sitt eget namn: servern hittar på ett namnnummer av vänkoden
// ({a: adjektiv 0–15, v: växt 0–6, n: 10–99}) och både servern (pushtexterna) och klienten (vänlistan) gör texten med
// ordlistorna här, t.ex. «Glada Solrosen 42» / «Happy Sunflower 42». Filen har inga beroenden – den kopieras till klienten.
import { NAMN_SPRAK } from './namn-sprak.js';

export const ADJ = {
  sv: ['Glada', 'Soliga', 'Sömniga', 'Flitiga', 'Modiga', 'Kloka', 'Busiga', 'Snälla', 'Pigga', 'Lugna', 'Nyfikna', 'Stolta', 'Mjuka', 'Kvicka', 'Blyga', 'Lyckliga'],
  en: ['Happy', 'Sunny', 'Sleepy', 'Busy', 'Brave', 'Wise', 'Cheeky', 'Kind', 'Perky', 'Calm', 'Curious', 'Proud', 'Gentle', 'Quick', 'Shy', 'Lucky'],
};
export const VAXT = {
  sv: ['Solrosen', 'Ormbunken', 'Flugsvampen', 'Näckrosen', 'Orkidén', 'Kaktusen', 'Tulpanen'],
  en: ['Sunflower', 'Fern', 'Mushroom', 'Water Lily', 'Orchid', 'Cactus', 'Tulip'],
};

// namnnumret för en vänkod (FNV-1a över koden) – samma kod ger alltid samma namn
export function namnAvKod(kod) {
  let h = 2166136261;
  for (const c of String(kod)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619) >>> 0; }
  return { a: h % 16, v: (h >>> 8) % 7, n: 10 + (h >>> 16) % 90 };
}

// texten för ett namnnummer på språket lang (sv, en och de 13 i namn-sprak.js; okänt → engelska)
export function namnText(namn, lang) {
  const n = namn || {};
  const S = NAMN_SPRAK[lang];
  if (S) { const a = S.adj[n.a] || S.adj[0], v = S.vaxt[n.v] || S.vaxt[0]; return S.ordning === 'nv' ? `${v} ${a} ${n.n || 10}` : `${a} ${v} ${n.n || 10}`; }
  const l = lang === 'sv' ? 'sv' : 'en';
  return `${ADJ[l][n.a] || ADJ[l][0]} ${VAXT[l][n.v] || VAXT[l][0]} ${n.n || 10}`;
}
