// Namnbytet (NAMNVAL.md, rapporten p1): från 1.2 heter appen «Let It Rain: Pipe Puzzle». Självuppdateringen når
// både 1.1 och 1.2, så spelet frågar appen vilken version den är (CapacitorUpdater.current().native) och visar det
// nya namnet och logotypen först i 1.2 och senare, alltså samtidigt som namnet byts i App Store.
// ?namn=ny i adressen visar det nya namnet i webbläsaren (prov och skärmbilder).
let nativ = null;
const cmp = (a, b) => { const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number); for (let i = 0; i < 3; i++) { const d = (x[i] || 0) - (y[i] || 0); if (d) return d; } return 0; };
export async function lasNamn() {
  try { if (new URLSearchParams(location.search).get('namn') === 'ny') { nativ = '99'; return; } } catch { /* ok */ }
  try { const U = window.Capacitor?.isNativePlatform?.() ? window.Capacitor.Plugins?.CapacitorUpdater : null; if (U) { const r = await U.current(); nativ = r?.native || null; } } catch { /* ok */ }
}
export const nyttNamn = () => !!nativ && cmp(nativ, '1.2') >= 0;
export const NAMN = () => (nyttNamn() ? 'Let It Rain' : 'Raingutter Gardens');
// texter med det gamla namnet i sig (översättningarna) får det nya
export const medNamn = (s) => (nyttNamn() ? String(s).replace(/Raingutter Gardens/g, 'Let It Rain') : s);
