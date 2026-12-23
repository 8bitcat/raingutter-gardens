// Prov: delningen ger App Store-länken och «Fler spel» visar listan från appar.8bitcat.io (och reservlistan offline).
//   node tools/dela-prov.mjs <utmapp>
import { chromium } from 'playwright';
import { startServer } from './serve.mjs';
const srv = startServer(8996);
const b = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
const ut = process.argv[2];
async function kor(offline) {
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, locale: 'sv-SE' });
  if (offline) await ctx.route('https://appar.8bitcat.io/**', (r) => r.abort());
  const page = await ctx.newPage();
  const errs = []; page.on('pageerror', (e) => errs.push(e.message)); page.on('console', (m) => m.type() === 'error' && errs.push(m.text()));
  await page.addInitScript(() => { window.__delat = []; navigator.share = async (d) => { window.__delat.push(d); }; });
  await page.goto('http://localhost:8996/?lang=sv&las');
  await page.waitForFunction(() => window.__gh?.ready, null, { timeout: 20000 });
  await page.evaluate(() => { const s = window.__gh.save; s.wins = 3; s.tut = { guide: 1 }; window.__gh.G.goto('start'); });
  // delning: inbjudan och dagens skur
  await page.evaluate(async () => { window.__gh.G.share('Klara dagens skur med mig! Min vänkod: ABC123'); });
  await new Promise((r) => setTimeout(r, 300));
  const delat = await page.evaluate(() => window.__delat);
  // fler spel
  await page.evaluate(async () => { await window.__gh.G.loadMore(); window.__gh.G.menus.show('more'); });
  await new Promise((r) => setTimeout(r, 2500));
  const lista = await page.evaluate(() => window.__gh.G.moreList.map((a) => [a.namn, a.url.slice(0, 40), !!a.ikon]));
  await page.screenshot({ path: `${ut}/flerspel-${offline ? 'offline' : 'online'}.png` });
  console.log(offline ? 'OFFLINE' : 'ONLINE', JSON.stringify(delat), '\n antal', lista.length, JSON.stringify(lista.slice(0, 4)), '\n raingutter i listan:', lista.some((a) => /Raingutter/.test(a[0])), 'fel:', errs);
  await ctx.close();
}
await kor(false); await kor(true);
await b.close(); srv.close?.(); process.exit(0);
