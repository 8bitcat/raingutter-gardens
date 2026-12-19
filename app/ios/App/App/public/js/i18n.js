// Spelets texter på 15 språk. Svenskan är nyckeln; övriga språk slås upp i js/i18n-<id>.js (engelskan i i18n-en.js).
// Språket väljs i inställningarna (sparas per enhet i 'raingutter.lang'); utan val gäller enhetens språk, och
// engelska om enhetens språk inte finns. Byte av språk laddar om sidan, eftersom pixeltexterna cachas i bilder.
// Arabiska ritas höger till vänster med systemets typsnitt (ui.js), övriga språk med pixeltypsnitten.
import { EN } from './i18n-en.js';
import * as da from './i18n-da.js';
import * as de from './i18n-de.js';
import * as es from './i18n-es.js';
import * as fr from './i18n-fr.js';
import * as id from './i18n-id.js';
import * as it from './i18n-it.js';
import * as nb from './i18n-nb.js';
import * as nl from './i18n-nl.js';
import * as pl from './i18n-pl.js';
import * as pt from './i18n-pt.js';
import * as tr from './i18n-tr.js';
import * as vi from './i18n-vi.js';
import * as ar from './i18n-ar.js';

const MODS = { da, de, es, fr, id, it, nb, nl, pl, pt, tr, vi, ar };
// språken i den ordning de visas i väljaren, med namnet på det egna språket
export const SPRAK = [
  ['en', 'English'], ['sv', 'Svenska'], ['da', 'Dansk'], ['de', 'Deutsch'], ['es', 'Español'], ['fr', 'Français'],
  ['id', 'Bahasa Indonesia'], ['it', 'Italiano'], ['nb', 'Norsk'], ['nl', 'Nederlands'], ['pl', 'Polski'],
  ['pt', 'Português'], ['tr', 'Türkçe'], ['vi', 'Tiếng Việt'], ['ar', 'العربية'],
];
const IDS = SPRAK.map(([i]) => i);
const LANG_KEY = 'raingutter.lang';
// enhetens språkkod → spelets språk (no/nn → nb)
function fromNav(code) {
  const c = String(code || '').toLowerCase();
  const p = c.split(/[-_]/)[0];
  if (p === 'no' || p === 'nn' || p === 'nb') return 'nb';
  return IDS.includes(p) ? p : null;
}
function pick() {
  try { const q = new URLSearchParams(location.search).get('lang'); if (IDS.includes(q)) return q; } catch { /* ingen URL */ }
  try { const s = localStorage.getItem(LANG_KEY); if (IDS.includes(s)) return s; } catch { /* privat läge */ }
  const navs = (typeof navigator !== 'undefined' && (navigator.languages?.length ? navigator.languages : [navigator.language])) || [];
  for (const n of navs) { const l = fromNav(n); if (l) return l; }
  return 'en';
}
export const LANG = pick();
export const RTL = LANG === 'ar';
export function setLang(id) {
  try { localStorage.setItem(LANG_KEY, id); } catch { /* privat läge */ }
  location.reload();
}
const TX = LANG === 'en' ? EN : MODS[LANG]?.TX || null;
export const MOD = MODS[LANG] || null;

// t('Text {0} och {1}', a, b)
export function t(s, ...vals) {
  let out = s;
  if (TX && typeof TX[s] === 'string') out = TX[s];
  else if (LANG !== 'sv' && typeof EN[s] === 'string') out = EN[s];
  if (vals.length) out = out.replace(/\{(\d)\}/g, (_, i) => String(vals[+i] ?? ''));
  return out;
}
