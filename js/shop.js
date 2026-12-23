// Köpen i App Store (StoreKit 2 via @capgo/native-purchases, samma tillägg som Santa Surfer och Kurvkungen).
// Produkterna skapas i App Store Connect med app/tools/asc-iap.mjs (id io.eightbitcat.raingutter.<nyckel>).
// Engångsköpen går att återställa; kassapåsarna är förbrukningsköp och bokförs per transaktions-id, så att samma
// köp aldrig ger kassa två gånger. Webben har inga köp ("Finns i appen"). ?testkop=1 låtsas köpa (testerna).
import { kop, persistKop, grantProduct, PRODUCTS } from './kop.js';

const PFX = 'io.eightbitcat.raingutter.';
const consumable = (k) => !PRODUCTS[k]?.once;
const TEST = (() => { try { return new URLSearchParams(location.search).has('testkop'); } catch { return false; } })();
const plug = () => { try { return window.Capacitor?.isNativePlatform?.() ? window.Capacitor.Plugins?.NativePurchases || null : null; } catch { return null; } };
export const canBuy = () => !!plug() || TEST;
const prices = {};
const belopp = {};                                       // k → [pris som tal, valuta] ur App Store
// köpflödet mäts med stats8 version 2 (APPLE-FEL.md avsnitt D): vara, pris och varifrån butiken öppnades (stats8.butik i menus.js)
const mat = (f, k, ...a) => { try { window.stats8?.[f]?.(PFX + k, ...a); } catch { /* ingen statistik */ } };
const matKop = (k) => mat('kop', k, belopp[k]?.[0], belopp[k]?.[1]);
let kopPagar = false;                                    // ett köp via buy() pågår (statistiken räknar det där)
export const priceText = (k) => prices[k] || '';
// en ny produkt syns i appen när App Store har gett den ett pris (godkänd, eller i TestFlight/sandlådan)
export const synlig = (k) => !PRODUCTS[k]?.ny || !plug() || !!prices[k];      // Apples pris i spelarens valuta; tomt tills StoreKit svarat (aldrig ett hårdkodat pris)

function book(tx) {
  const id = String(tx?.productIdentifier || '');
  if (!id.startsWith(PFX)) return null;
  const k = id.slice(PFX.length);
  if (!PRODUCTS[k] || tx.revocationDate) return null;
  const tid = String(tx.transactionId || tx.id || '');
  if (tid && kop.tx.includes(tid)) return null;
  const ok = grantProduct(k);
  if (tid) { kop.tx.push(tid); if (kop.tx.length > 400) kop.tx.splice(0, kop.tx.length - 400); }
  persistKop();
  return ok ? k : null;
}

// → 'ok' | 'cancel' | 'pending' | 'error' | 'web' | 'owned'
export async function buy(k) {
  const p = PRODUCTS[k];
  if (!p) return 'error';
  if (p.once && kop.own[k]) return 'owned';
  const NP = plug();
  mat('kopStart', k);
  if (!NP) { if (TEST) { grantProduct(k); matKop(k); return 'ok'; } return 'web'; }
  kopPagar = true;
  try {
    const tx = await NP.purchaseProduct({ productIdentifier: PFX + k, productType: 'inapp', quantity: 1, isConsumable: consumable(k) });
    const tid = String(tx?.transactionId || tx?.id || '');
    // «Tack!» visas bara när varan verkligen är upplåst: bokförd nu, redan bokförd av transactionUpdated, eller ägd
    const gav = book(tx) === k || (!tid && !tx?.revocationDate && grantProduct(k)) || (p.once ? !!kop.own[k] : !!tid && kop.tx.includes(tid));
    if (!gav) { mat('kopFel', k, undefined, 'inget lastes upp'); return 'error'; }
    matKop(k);
    return 'ok';
  } catch (e) {
    const m = String(e?.message || e || '');
    if (/pending|deferred/i.test(m)) { mat('kopVantar', k); return 'pending'; }
    if (/cancel/i.test(m)) { mat('kopAvbrutet', k, undefined, 'avbrutet'); return 'cancel'; }
    mat('kopFel', k, undefined, m.slice(0, 120) || 'okant fel');
    return 'error';
  } finally { kopPagar = false; }
}
// → antal engångsköp som kom tillbaka, eller 'web' / 'error'
export async function restore(quiet = false) {
  const NP = plug();
  if (!quiet) try { window.stats8?.aterstall?.(); } catch { /* ingen statistik */ }
  if (!NP) return TEST ? 0 : 'web';
  try {
    if (!quiet) await NP.restorePurchases();
    const r = await NP.getPurchases({ productType: 'inapp', onlyCurrentEntitlements: true });
    let n = 0; const kvar = new Set();
    for (const tx of r?.purchases || []) { const k = String(tx.productIdentifier || '').slice(PFX.length); if (consumable(k)) continue; if (!tx.revocationDate) kvar.add(k); if (book(tx)) n++; }
    // återbetalda köp låses igen: det som står som ägt men inte längre finns bland Apples gällande köp
    if (Array.isArray(r?.purchases)) { let andrat = false; for (const k of Object.keys(kop.own)) if (PRODUCTS[k]?.once && kop.own[k] && !kvar.has(k)) { delete kop.own[k]; andrat = true; } if (andrat) { persistKop(); n = Math.max(n, 1); } }
    return n;
  } catch { return 'error'; }
}
// vid start: priser i rätt valuta och köp som blir klara senare (t.ex. när en förälder godkänner)
export function startShop(onBought) {
  const NP = plug();
  if (!NP) return;
  try { NP.addListener?.('transactionUpdated', (tx) => { const k = book(tx); if (k && !kopPagar) { matKop(k); onBought?.(k); } /* pågår buy() visar knappen själv tacket, annars blir det två rutor */ }); } catch { /* ok */ }
  NP.getProducts({ productIdentifiers: Object.keys(PRODUCTS).map((k) => PFX + k), productType: 'inapp', vantaTills: true })
    .then((r) => { for (const pr of r?.products || []) { const k = String(pr.identifier || pr.productIdentifier || '').slice(PFX.length); if (PRODUCTS[k] && pr.priceString) { prices[k] = pr.priceString; belopp[k] = [Number(pr.price) || pr.priceString, pr.currencyCode]; } } onBought?.(null); })
    .catch(() => {});
  setTimeout(() => { restore(true).then((n) => { if (n > 0) onBought?.(null); }).catch(() => {}); }, 3000);
}
