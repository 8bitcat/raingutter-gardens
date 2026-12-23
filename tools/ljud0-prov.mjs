// Prov: ljudet laddas även när filservern svarar status 0 (iPhone, Capacitors WebViewAssetHandler).
//   node tools/ljud0-prov.mjs
// Kör spelet två gånger: en gång som vanligt (status 200) och en gång där fetch() för audio/ låtsas svara som
// iPhone gör: status 0 och ok = false, men med hela filen. Båda gångerna ska samma ljudfiler laddas, och de som
// finns i audio/ ska vara laddade. Före rättningen (16 dec) laddades ingenting i det andra fallet.
// Saknade filer (404) får fortsatt 404, så att syntljuden tar över precis som förut.
import { chromium } from 'playwright';
import fs from 'node:fs';
import { startServer } from './serve.mjs';

const PORT = 8997;
const srv = startServer(PORT);
const browser = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
const finns = [
  ...fs.readdirSync('audio/music').filter((f) => f.endsWith('.m4a')).map((f) => 'm_' + f.slice(0, -4)),
  ...fs.readdirSync('audio/sfx').filter((f) => f.endsWith('.m4a')).map((f) => 's_' + f.slice(0, -4)),
];
const fel = [];
const ok = (c, s) => { if (!c) fel.push(s); console.log((c ? '✓ ' : '✗ ') + s); };

// iPhone-läget: svaret från filservern får status 0 och ok = false, men kroppen finns kvar
const STATUS0 = () => {
  const f0 = window.fetch.bind(window);
  window.__status0 = 0;
  window.fetch = async (...a) => {
    const r = await f0(...a);
    const u = String(a[0]?.url || a[0]);
    if (!/\/audio\//.test(u) || r.status !== 200) return r;
    window.__status0++;
    return new Proxy(r, { get: (t, k) => (k === 'ok' ? false : k === 'status' ? 0 : typeof t[k] === 'function' ? t[k].bind(t) : t[k]) });
  };
};

async function kor(iphone) {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const errs = [];
  page.on('pageerror', (e) => errs.push(e.message));
  if (iphone) await page.addInitScript(STATUS0);
  await page.goto(`http://localhost:${PORT}/?lang=sv`);
  await page.waitForFunction(() => window.__rg?.ready, null, { timeout: 20000 });
  await page.mouse.click(195, 700);                      // första trycket låser upp ljudet och startar laddningen
  await page.waitForFunction((n) => {
    const s = window.__rgSound.status();
    return s.loaded.length + s.failed.length >= n;
  }, finns.length, { timeout: 30000 }).catch(() => {});
  await new Promise((r) => setTimeout(r, 1500));
  const s = await page.evaluate(() => ({ ...window.__rgSound.status(), n0: window.__status0 ?? null }));
  await page.close();
  return { ...s, errs };
}

const vanlig = await kor(false);
const iphone = await kor(true);
console.log(`vanlig: ${vanlig.loaded.length} laddade, ${vanlig.failed.length} saknas`);
console.log(`status 0: ${iphone.loaded.length} laddade, ${iphone.failed.length} saknas, ${iphone.n0} svar med status 0`);
ok(iphone.n0 > 0, 'iPhone-läget gav ljudsvar med status 0');
for (const k of finns) ok(iphone.loaded.includes(k), `${k} laddas med status 0`);
ok(JSON.stringify([...iphone.loaded].sort()) === JSON.stringify([...vanlig.loaded].sort()), 'samma filer laddas med status 0 som med status 200');
ok(!vanlig.errs.length && !iphone.errs.length, 'inga fel i sidan' + (iphone.errs.length ? ': ' + iphone.errs[0] : ''));

await browser.close();
srv.close?.();
console.log(fel.length ? `\nLJUDPROV UNDERKÄNT (${fel.length})` : '\nLJUDPROV GODKÄNT');
process.exit(fel.length ? 1 : 0);
