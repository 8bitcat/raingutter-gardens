// Köpprov (APPLE-FEL.md avsnitt D): en låtsad App Store i iPhone-läget. Varje vara köps med riktiga tryck, och provet kollar
// att den låses upp, att den finns kvar efter omstart, att Återställ köp, avbrutet, väntande och misslyckat köp fungerar, och att
// mätningen (stats8 version 2) har vara, plats och feltext. Inget når stats.8bitcat.io: anropen fångas och besvaras här.
//   node tools/kop-prov.mjs        skärmbilder i work/kop-prov/
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright'; import { startServer } from './serve.mjs';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), UT = path.join(ROOT, 'work/kop-prov'); fs.mkdirSync(UT, { recursive: true });
const fel = [], ok = (v, m) => { console.log((v ? '  ✓ ' : '  ✗ ') + m); if (!v) fel.push(m); };
const PFX = 'io.eightbitcat.raingutter.', PRIS = { storm: 99, floor: 59, raincoat: 35, coats: 25 };
const PORT = 7000 + Math.floor(Math.random() * 900), srv = await startServer(PORT);
const browser = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });

// StoreKit på låtsas: window.__lage styr svaret, köpen ligger kvar i localStorage (prov.apple) som hos Apple
const BUTIK = ({ PFX, PRIS }) => {
  Object.defineProperty(navigator, 'webdriver', { get: () => false });
  const las = () => JSON.parse(localStorage.getItem('prov.apple') || '[]'), lyss = [];
  window.__lage = 'ok'; window.__sen = (tx) => lyss.forEach((f) => f(tx));
  const NativePurchases = {
    addListener: (n, f) => { if (n === 'transactionUpdated') lyss.push(f); },
    getProducts: async ({ productIdentifiers }) => ({ products: productIdentifiers.map((id) => { const k = id.slice(PFX.length); return { identifier: id, price: PRIS[k], priceString: PRIS[k] + ',00 kr', currencyCode: 'SEK' }; }) }),
    purchaseProduct: async ({ productIdentifier }) => {
      await new Promise((r) => setTimeout(r, 60));
      const l = window.__lage;
      if (l === 'avbryt') throw new Error('User cancelled');
      if (l === 'vantar') throw new Error('Transaction pending');
      if (l === 'fel') throw new Error('Cannot connect to iTunes Store');
      const tx = { productIdentifier, transactionId: 't' + Date.now() + Math.random() };
      if (l === 'aterbetald') return { ...tx, revocationDate: '2026-12-01' };
      localStorage.setItem('prov.apple', JSON.stringify([...las(), tx]));
      if (l === 'dubbel') window.__sen(tx);            // Apple meddelar samma köp en gång till medan rutan är öppen
      return tx;
    },
    restorePurchases: async () => {}, getPurchases: async () => ({ purchases: las() }),
  };
  window.Capacitor = { isNativePlatform: () => true, getPlatform: () => 'ios', Plugins: { NativePurchases } };
};
async function oppna(lagring = {}) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }), page = await ctx.newPage(), st = [];
  page.on('pageerror', (e) => fel.push('sidfel: ' + e.message));
  await page.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => { const q = r.request(); if (q.url() === 'https://stats.8bitcat.io/p') { try { st.push(...JSON.parse(q.postData()).h); } catch { /* ok */ } return r.fulfill({ status: 200, headers: { 'access-control-allow-origin': '*' }, body: '{}' }); } return r.abort(); });
  await page.addInitScript(BUTIK, { PFX, PRIS });
  await page.addInitScript((l) => { if (sessionStorage.x) return; sessionStorage.x = 1; localStorage.clear(); for (const [k, v] of Object.entries(l)) localStorage.setItem(k, v); }, lagring);
  const ladda = async () => { await page.goto(`http://127.0.0.1:${PORT}/index.html?safe=1&utannat=1&lang=sv`); await page.waitForFunction(() => window.__gh?.ready, null, { timeout: 30000 });
    await page.evaluate(() => { const ui = window.__gh.ui, oh = ui.hit.bind(ui), ob = ui.begin.bind(ui); ui.begin = () => { window.__hits = window.__ny || []; window.__ny = []; ob(); }; ui.hit = (x, y, w, h, f, o) => { const k = ui.xf?.k || 1; window.__ny.push({ x: x * k + (ui.xf?.dx || 0), y: y * k + (ui.xf?.dy || 0), w: w * k, h: h * k, sw: w, sh: h }); return oh(x, y, w, h, f, o); }; });
    await page.waitForTimeout(400); };
  await ladda();
  const tryck = async (w, i, namn) => {                // knapp nr i (uppifrån) med bredden w
    const p = await page.evaluate(([w, i]) => { const l = (window.__hits || []).filter(new Function('r', 'return ' + w)).sort((a, b) => a.y - b.y), r = l.at(i); if (!r) return null; const ui = window.__gh.ui, d = devicePixelRatio, OX = Math.floor((Math.round(innerWidth * d) - ui.W * ui.S) / 2); return [((r.x + r.w / 2) * ui.S + OX) / d, (r.y + r.h / 2) * ui.S / d]; }, [w, i]);
    if (!p) return ok(false, 'knappen finns: ' + namn); await page.touchscreen.tap(...p); await page.waitForTimeout(350);
  };
  const lage = () => page.evaluate(async () => { const K = await import('./js/kop.js'), s = window.__gh.save; return { own: Object.keys(K.kop.own).sort().join(), storm: K.roomOwned('storm'), floor: K.hasFloor(), coats: K.roomOwned('coats'), h: s.hints, f: s.seeds, rock: s.rock || '', meny: window.__gh.G.menus.open }; });
  const butik = async (scen, fore) => { await page.evaluate(([scen, fore]) => { const G = window.__gh.G; for (let i = 0; i < 9 && G.menus.open; i++) G.menus.hide(); G.goto(scen, scen === 'play' ? { room: 'k1', index: 0 } : undefined); if (fore) G.menus.show(...fore); G.menus.show('shop'); }, [scen, fore]); await page.waitForTimeout(500); };
  const kop = async (k, l = 'ok') => { await page.evaluate((l) => { window.__lage = l; }, l); const i = await page.evaluate(async (k) => { const K = await import('./js/kop.js'), S = await import('./js/shop.js'); return K.ORDER.filter((x) => S.synlig(x) && !K.roomOwned(x)).indexOf(k); }, k); await tryck('r.sw === 54 && r.sh >= 22 && r.sh <= 30', i, 'köp ' + k); };
  const handelser = async () => { await page.waitForTimeout(3200); return st; };
  return { page, ctx, ladda, tryck, lage, butik, kop, handelser, bild: (n) => page.screenshot({ path: path.join(UT, n + '.png') }) };
}
const har = (st, n, f) => st.some((e) => e.n === n && Object.entries(f).every(([k, v]) => e[k] === v));

const delar = {
  async varor() {
    const t = await oppna(); let a = await t.lage(); ok(!a.storm && !a.floor && !a.coats, 'inget är upplåst från start i iPhone-läget');
    await t.butik('start'); await t.bild('butik');
    await t.kop('storm'); let b = await t.lage(); ok(b.storm && b.meny === 'reward', 'Stormkvarteret: upplåst och «Tack!» visas'); await t.bild('tack-storm');
    await t.butik('house'); await t.kop('floor'); b = await t.lage(); ok(b.floor && b.meny === 'reward', 'Växthusvåning: upplåst');
    await t.butik('map'); a = await t.lage(); await t.kop('raincoat'); b = await t.lage(); ok(b.h === a.h + 10 && b.f === a.f + 300, `Regnrock: +${b.h - a.h} tips, +${b.f - a.f} frön`);
    await t.butik('play'); a = await t.lage(); await t.kop('raincoat', 'dubbel'); b = await t.lage(); ok(b.h === a.h + 10 && b.f === a.f + 300 && b.meny === 'reward', 'Regnrock som Apple meddelar två gånger ger tipsen en gång');
    await t.butik('start'); await t.kop('coats'); b = await t.lage(); ok(b.coats && b.rock === 'rod', 'Wrens garderob: upplåst, Wren har röd rock'); await t.bild('tack-rockar');
    const st = await t.handelser();
    for (const [k, plats] of [['storm', 'start'], ['floor', 'vaxthus'], ['raincoat', 'karta'], ['raincoat', 'tak'], ['coats', 'start']]) ok(har(st, 'butik_oppnad', { plats }) && har(st, 'kop_start', { sku: PFX + k, plats }) && har(st, 'kop', { sku: PFX + k, plats, pris: PRIS[k], valuta: 'SEK' }), `mätt: butik, köpstart och köp av ${k} från ${plats}, ${PRIS[k]} SEK`);
    ok(st.filter((e) => e.n === 'kop').length === 5 && !st.some((e) => /^(kop|butik_oppnad)/.test(e)), 'fem köp räknas som fem, inga gamla händelsenamn');
    await t.page.evaluate(() => { window.__gh.G.menus.hide(); }); await t.ladda(); b = await t.lage(); ok(b.own === 'coats,floor,storm', 'köpen finns kvar efter omstart');
    await t.ctx.close();
  },
  async aterstall() {
    const apple = ['storm', 'floor', 'coats'].map((k, i) => ({ productIdentifier: PFX + k, transactionId: 'gammal' + i }));
    const t = await oppna(); await t.butik('start'); await t.page.waitForTimeout(3200);   // den tysta återställningen vid start är klar
    let a = await t.lage(); ok(a.own === '', 'ny telefon: inget upplåst');
    await t.page.evaluate((l) => localStorage.setItem('prov.apple', JSON.stringify(l)), apple);
    await t.tryck('r.sh >= 20 && r.sh <= 30 && r.sw > 90 && r.sw < 300 && r.y > Math.max(...window.__hits.filter((q) => q.sw === 54).map((q) => q.y))', 0, 'Återställ köp'); a = await t.lage(); ok(a.own === 'coats,floor,storm', 'Återställ köp ger tillbaka alla tre'); await t.bild('aterstallt');
    const st = await t.handelser(); ok(st.filter((e) => e === 'aterstall' || e.n === 'aterstall').length === 1, 'aterstall mäts en gång (inte den tysta vid start)');
    ok(!st.some((e) => e.n === 'kop'), 'återställda köp räknas inte som nya'); await t.ctx.close();
  },
  async nekat() {
    const t = await oppna(); await t.butik('start', ['nohints']);
    const a = await t.lage();
    for (const l of ['avbryt', 'vantar', 'fel', 'aterbetald']) { await t.kop('storm', l); const b = await t.lage(); ok(!b.storm && b.meny === 'shop' && b.h === a.h, `${l}: inget upplåst, inget «Tack!», butiken är kvar`); await t.bild('nekat-' + l); }
    await t.kop('raincoat', 'aterbetald'); ok((await t.lage()).h === a.h, 'återbetald regnrock ger inga tips');
    // köpet som väntade godkänns senare av en förälder
    await t.page.evaluate((id) => window.__sen({ productIdentifier: id, transactionId: 'sen1' }), PFX + 'storm'); await t.page.waitForTimeout(300); ok((await t.lage()).storm, 'köpet som väntade låses upp när det godkänns');
    const st = await t.handelser(), f = { sku: PFX + 'storm', plats: 'tips_slut' };
    ok(har(st, 'kop_avbrutet', f) && har(st, 'kop_vantar', f), 'avbrutet och väntande mäts med vara och plats');
    ok(har(st, 'kop_fel', { ...f, fel: 'Cannot connect to iTunes Store' }) && har(st, 'kop_fel', { ...f, fel: 'inget lastes upp' }), 'köpfelen mäts med butikens feltext');
    ok(st.filter((e) => e.n === 'kop').length === 1, 'bara det godkända köpet räknas'); await t.ctx.close();
  },
};
await Promise.all(Object.entries(delar).map(async ([n, f]) => { try { await f(); } catch (e) { ok(false, `${n}: ${e.message.split('\n')[0]}`); } }));
await browser.close(); srv.close();
console.log(fel.length ? `KÖPPROVET UNDERKÄNT: ${fel.length} fel\n  ` + fel.join('\n  ') : 'KÖPPROVET GODKÄNT'); process.exit(fel.length ? 1 : 0);
