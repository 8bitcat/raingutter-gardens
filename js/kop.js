// Köpen i appen: vilka produkter som finns och vad som är köpt.
// Det köpta sparas för sig (raingutter.kop), inte i sparfilen, så att «Börja om» aldrig tar bort ett köp.
// Inget köp låser grundspelet: alla tak i de fyra kvarteren går att klara utan att betala, och tips kan också
// skördas i växthuset (regnliljan). Köpen ger tips och frön (Regnrock), en våning till i växthuset med dubbel
// växttakt, och 30 extra svåra tak i Stormkvarteret. Betalplanen står i KONCEPT.md.
import { save, persist } from './state.js';
export const KOP_KEY = 'raingutter.kop';

// usd = reservpriset som visas tills StoreKit har svarat (StoreKit visar spelarens egen valuta)
export const PRODUCTS = {
  storm: { once: true, usd: '$7.99', name: 'Stormkvarteret', desc: '30 extra svåra tak i ett åskväderskvarter, med eget tema', icon: 'storm' },
  floor: { once: true, usd: '$4.99', name: 'Växthusvåning', desc: 'En våning till i växthuset med sex nya lådor, och allt växer dubbelt så fort', icon: 'floor' },
  raincoat: { usd: '$2.99', hints: 10, seeds: 300, name: 'Regnrock', desc: '10 tips som visar en bit som står fel, och 300 frön', icon: 'raincoat' },
  // Wrens garderob (rapporten p6): bara utseende. Visas i appen först när App Store har svarat med ett pris (ny produkt).
  coats: { once: true, usd: '$1.99', name: 'Wrens garderob', desc: 'Tre regnrockar och stövlar till Wren', icon: 'icon_coats', ny: true },
};
export const ORDER = ['storm', 'floor', 'raincoat', 'coats'];
export const ROCKAR = ['', 'rod', 'bla', 'gron'];      // '' = den gula

// Högst ett självvisande erbjudande per spelpass (balansen 23 dec). Passet börjar vid start, och på nytt när appen har
// varit undan i 30 minuter (main.js). Det som inte fick visas kommer i ett senare pass.
let visat = null;
export function erbjud(k) { if (visat) return false; visat = k; return true; }
export const erbjudVisat = () => visat;
export function nyttPass() { visat = null; }

function read() { try { const k = JSON.parse(localStorage.getItem(KOP_KEY) || '{}'); return { own: k.own || {}, tx: k.tx || [] }; } catch { return { own: {}, tx: [] }; } }
export const kop = read();
export function persistKop() { try { localStorage.setItem(KOP_KEY, JSON.stringify(kop)); } catch { /* ingen lagring */ } }
// nyckeln ger alla rum
export const owns = (k) => !!kop.own[k];
export const hasKey = () => false;
export const hasFloor = () => owns('floor') || webOpen();
// webben har inga köp: där är allt öppet (window.__test.las = true slår på låset för prov och skärmbilder)
const web = () => { try { return !window.Capacitor?.isNativePlatform?.() && !window.__test?.las && !new URLSearchParams(location.search).has('las'); } catch { return false; } };
export const roomOwned = (k) => owns(k) || web();
function webOpen() { return web(); }

// ger köpet; → true om något nytt gavs
export function grantProduct(k) {
  const p = PRODUCTS[k];
  if (!p) return false;
  if (p.once && kop.own[k]) return false;
  if (p.once) kop.own[k] = true;
  if (p.hints || p.seeds) { save.hints += p.hints || 0; save.seeds += p.seeds || 0; persist(); }
  persistKop();
  return true;
}
