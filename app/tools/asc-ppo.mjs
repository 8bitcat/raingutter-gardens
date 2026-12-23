try { await import('file:///C:/GamesProjects/_lock/asc-vakt.mjs'); } catch { /* gemensam spärr för Apples timkvot, se APPSTORE-AUTOMATION.md */ }
// Product Page Optimization för Raingutter Gardens (bonus 13): A/B-test av skärmbilderna på produktsidan via ASC API v2.
// Kopierad från Frostline Anglers verktyg 2026-12-15. Apple visar originalet och varianterna för olika besökare och
// räknar nedladdningar per variant. Skärmbilder kräver inget nytt bygge; en ikonvariant kräver alternativa ikoner i
// bygget (finns inte i 1.1, se BESLUT.md).
// Nyckeln (94H7H2CY53, App Manager) läses bara för att signera anropen – skrivs aldrig ut.
//
//   node app/tools/asc-ppo.mjs lage                   experimenten, varianterna och deras bilder
//   node app/tools/asc-ppo.mjs skapa                  experimentet + varianterna + språken en-US och sv
//   node app/tools/asc-ppo.mjs bilder [variant]       laddar upp app/store/ppo-<variant>/<en|sv>/ (tools/ppo-bilder.mjs)
//   node app/tools/asc-ppo.mjs skicka <version>       experimentet till App Review (egen reviewSubmission);
//                                                     stoppar om <version> inte är READY_FOR_SALE eller en nyare väntar
//   node app/tools/asc-ppo.mjs starta <version>       startar testet när Apple godkänt det
//   node app/tools/asc-ppo.mjs stoppa                 avslutar testet
//
// ORDNING: testet går på den version som är ute. 1.1 (med nya bilder i Drömgården-stilen som original) väntar hos
// Apple, så: skapa + bilder nu → när 1.1 är READY_FOR_SALE: skicka 1.1 → när experimentet är godkänt: starta 1.1.
//   Släpps en ny version (inte självuppdatering) under testet avbryts det; lägg testet mellan två App Store-versioner.
//
// Testet «Skarmbilder: taket, vaxthuset eller staden (dec 2026)»: originalet börjar med pusslet (regnet på taket,
// bladen, vinsten, växthuset, stuprören, kartan) mot
//   vaxthus = det mysiga först: växthuset, regnet, vinsten, bladen, kartan, stuprören
//   stad    = staden först: kartan, regnet, stuprören, bladen, växthuset, vinsten
// Samma riktiga bilder ur spelet i ny ordning (tools/ppo-bilder.mjs), så att testet mäter vad som lockar: pusslet,
// trädgården eller staden. trafficProportion 66: två tredjedelar ser en variant (delas lika), en tredjedel originalet.
//
// UTVÄRDERING: tidigast efter 14 dagar, gärna 4–6 veckor. Resultatet läses i App Store Connect → Product Page
// Optimization (API:t ger inte siffrorna). Byt bara om Apple visar en variant som «performing better» med ≈90 %
// sannolikhet; annars står originalet kvar. Vinnaren görs till standard med «Apply treatment» eller kopieras till nästa
// version (asc-app.mjs bilder --om med variantens mapp).
import fs from 'fs';
import path from 'path';
import crypto from 'crypto';
import { fileURLToPath } from 'url';

const APPDIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ISS = '08e19ca3-bbeb-4a09-8096-06f1e3eb6e4b', KID = '94H7H2CY53', APP = '6846880020';
const key = fs.readFileSync('C:/Users/palss/Downloads/AuthKey_94H7H2CY53.p8', 'utf8');
const b64 = (o) => Buffer.from(JSON.stringify(o)).toString('base64url');
function jwt() {
  const n = Math.floor(Date.now() / 1000);
  const h = b64({ alg: 'ES256', kid: KID, typ: 'JWT' }), p = b64({ iss: ISS, iat: n - 60, exp: n + 1080, aud: 'appstoreconnect-v1' });
  return `${h}.${p}.${crypto.sign('sha256', Buffer.from(`${h}.${p}`), { key, dsaEncoding: 'ieee-p1363' }).toString('base64url')}`;
}
const API = 'https://api.appstoreconnect.apple.com';
// nyckeln delas av alla sessioner: tornets paus (_lock/asc-paus.json) och högst ett anrop var 3:e sekund
let senast = 0;
async function call(method, p, body, forsok = 0) {
  for (;;) {
    let till = 0; try { till = JSON.parse(fs.readFileSync('D:/GamesProjects/_lock/asc-paus.json', 'utf8')).till || 0; } catch { /* ingen paus */ }
    if (Date.now() >= till) break;
    console.log(`ASC-paus (tornet) till ${new Date(till).toLocaleTimeString('sv-SE')} – väntar`);
    await new Promise((ok) => setTimeout(ok, Math.min(60000, till - Date.now() + 500)));
  }
  const vanta = senast + 3000 - Date.now(); if (vanta > 0) await new Promise((ok) => setTimeout(ok, vanta));
  senast = Date.now();
  const r = await fetch(p.startsWith('http') ? p : API + p, { method, headers: { Authorization: `Bearer ${jwt()}`, 'Content-Type': 'application/json' }, body: body ? JSON.stringify(body) : undefined });
  if (r.status === 429 && forsok < 70) { console.log('429 – väntar 60 s'); await new Promise((ok) => setTimeout(ok, 60000)); return call(method, p, body, forsok + 1); }
  const txt = await r.text();
  let j = null; try { j = JSON.parse(txt); } catch { /* tomt */ }
  if (!r.ok) { const e = new Error(`${method} ${p} → ${r.status}: ${txt.slice(0, 900)}`); e.status = r.status; throw e; }
  return j;
}
const get = (p) => call('GET', p);
async function alla(p) { const out = []; let next = p; while (next) { const j = await get(next); out.push(...(j.data || [])); next = j.links?.next || null; } return out; }
const rel = (type, id) => ({ data: { type, id } });

export const TEST = { namn: 'Skarmbilder: taket, vaxthuset eller staden (dec 2026)', trafik: 66, varianter: { vaxthus: 'Vaxthuset forst', stad: 'Staden forst' } };
// ASC-språk → bildmapp (bara språken med egna bilder i Drömgården-stilen)
const MAPP = { 'en-US': 'en', sv: 'sv' };
const BILDSET = [{ typ: 'APP_IPHONE_67', prefix: 'iphone69-' }, { typ: 'APP_IPHONE_65', prefix: 'iphone65-' }, { typ: 'APP_IPAD_PRO_3GEN_129', prefix: 'ipad-' }];

const experiment = async () => (await alla(`/v1/apps/${APP}/appStoreVersionExperimentsV2?limit=50`)).find((e) => e.attributes.name === TEST.namn);
const varianter = (ex) => alla(`/v2/appStoreVersionExperiments/${ex.id}/appStoreVersionExperimentTreatments?limit=50`);
const sprakAv = (t) => alla(`/v1/appStoreVersionExperimentTreatments/${t.id}/appStoreVersionExperimentTreatmentLocalizations?limit=50`);

async function lage() {
  const ex = await alla(`/v1/apps/${APP}/appStoreVersionExperimentsV2?limit=50`);
  if (!ex.length) console.log('inga experiment');
  for (const e of ex) {
    const a = e.attributes;
    console.log(`${e.id} «${a.name}» ${a.state} trafik ${a.trafficProportion}% start ${a.startDate || '-'} slut ${a.endDate || '-'} ${a.reviewRequired ? '(granskning krävs)' : ''}`);
    for (const t of await varianter(e)) {
      const lok = await sprakAv(t);
      const n = {};
      for (const l of lok) for (const s of await alla(`/v1/appStoreVersionExperimentTreatmentLocalizations/${l.id}/appScreenshotSets?limit=10`)) {
        const b = await alla(`/v1/appScreenshotSets/${s.id}/appScreenshots?limit=20`);
        const k = `${s.attributes.screenshotDisplayType}=${b.length}${b.some((x) => x.attributes.assetDeliveryState?.state !== 'COMPLETE') ? '!' : ''}`;
        (n[k] ||= []).push(l.attributes.locale);
      }
      console.log(`  variant ${t.id} «${t.attributes.name}» ${lok.length} språk`);
      for (const [k, v] of Object.entries(n)) console.log(`    ${k}: ${v.length} (${v.join(' ')})`);
    }
  }
}

async function skapa() {
  let ex = await experiment();
  if (!ex) {
    ex = (await call('POST', '/v2/appStoreVersionExperiments', { data: { type: 'appStoreVersionExperiments', attributes: { name: TEST.namn, platform: 'IOS', trafficProportion: TEST.trafik }, relationships: { app: rel('apps', APP) } } })).data;
    console.log(`✓ experiment ${ex.id}`);
  } else console.log(`- experimentet finns: ${ex.id} ${ex.attributes.state}`);
  const har = await varianter(ex);
  for (const [id, namn] of Object.entries(TEST.varianter)) {
    let t = har.find((x) => x.attributes.name === namn);
    if (!t) {
      t = (await call('POST', '/v1/appStoreVersionExperimentTreatments', { data: { type: 'appStoreVersionExperimentTreatments', attributes: { name: namn }, relationships: { appStoreVersionExperimentV2: rel('appStoreVersionExperiments', ex.id) } } })).data;
      console.log(`✓ variant ${id} ${t.id}`);
    } else console.log(`- variant ${id} finns: ${t.id}`);
    const lok = await sprakAv(t);
    let nya = 0;
    for (const locale of Object.keys(MAPP)) {
      if (lok.some((l) => l.attributes.locale === locale)) continue;
      await call('POST', '/v1/appStoreVersionExperimentTreatmentLocalizations', { data: { type: 'appStoreVersionExperimentTreatmentLocalizations', attributes: { locale }, relationships: { appStoreVersionExperimentTreatment: rel('appStoreVersionExperimentTreatments', t.id) } } });
      nya++;
    }
    console.log(`  ${id}: ${nya} nya språk (${lok.length + nya} totalt)`);
  }
}

async function laddaUpp(setId, fil) {
  const buf = fs.readFileSync(fil), fileName = path.basename(fil);
  const r = await call('POST', '/v1/appScreenshots', { data: { type: 'appScreenshots', attributes: { fileName, fileSize: buf.length }, relationships: { appScreenshotSet: rel('appScreenshotSets', setId) } } });
  for (const op of r.data.attributes.uploadOperations) {
    const h = {}; for (const x of op.requestHeaders) h[x.name] = x.value;
    const u = await fetch(op.url, { method: op.method, headers: h, body: buf.subarray(op.offset, op.offset + op.length) });
    if (!u.ok) throw new Error(`uppladdningen av ${fileName}: ${u.status}`);
  }
  await call('PATCH', `/v1/appScreenshots/${r.data.id}`, { data: { type: 'appScreenshots', id: r.data.id, attributes: { uploaded: true, sourceFileChecksum: crypto.createHash('md5').update(buf).digest('hex') } } });
  for (let i = 0; i < 40; i++) {
    await new Promise((ok) => setTimeout(ok, 3000));
    const st = (await get(`/v1/appScreenshots/${r.data.id}`)).data.attributes.assetDeliveryState;
    if (st?.state === 'COMPLETE') return 'COMPLETE';
    if (st?.state === 'FAILED') return `FAILED ${JSON.stringify(st.errors)}`;
  }
  return 'väntar fortfarande';
}

async function bilder(bara) {
  const ex = await experiment();
  if (!ex) throw new Error('experimentet finns inte – kör skapa först');
  const har = await varianter(ex);
  for (const [id, namn] of Object.entries(TEST.varianter)) {
    if (bara && bara !== id) continue;
    const t = har.find((x) => x.attributes.name === namn);
    if (!t) throw new Error(`variant ${id} saknas – kör skapa`);
    for (const l of await sprakAv(t)) {
      const mapp = path.join(APPDIR, 'store', `ppo-${id}`, MAPP[l.attributes.locale] || 'en');
      if (!fs.existsSync(mapp)) { console.log(`✗ ${id} ${l.attributes.locale}: ${mapp} saknas`); process.exitCode = 1; continue; }
      const sets = await alla(`/v1/appStoreVersionExperimentTreatmentLocalizations/${l.id}/appScreenshotSets?limit=10`);
      for (const B of BILDSET) {
        const filer = fs.readdirSync(mapp).filter((f) => f.startsWith(B.prefix) && f.endsWith('.png')).sort((a, b) => +a.match(/-(\d+)\.png$/)[1] - +b.match(/-(\d+)\.png$/)[1]).slice(0, 10);
        if (!filer.length) continue;
        let set = sets.find((s) => s.attributes.screenshotDisplayType === B.typ);
        if (!set) set = (await call('POST', '/v1/appScreenshotSets', { data: { type: 'appScreenshotSets', attributes: { screenshotDisplayType: B.typ }, relationships: { appStoreVersionExperimentTreatmentLocalization: rel('appStoreVersionExperimentTreatmentLocalizations', l.id) } } })).data;
        const gamla = await alla(`/v1/appScreenshotSets/${set.id}/appScreenshots?limit=20`);
        // Apple kopierar originalets bilder (samma filnamn som våra) till en ny variant: jämför innehållet (md5), inte namnet
        const md5 = (f) => crypto.createHash('md5').update(fs.readFileSync(path.join(mapp, f))).digest('hex');
        if (!process.argv.includes('--om') && gamla.length === filer.length && gamla.every((g, i) => g.attributes.sourceFileChecksum === md5(filer[i]) && g.attributes.assetDeliveryState?.state === 'COMPLETE')) { console.log(`- ${id} ${l.attributes.locale} ${B.typ}: redan uppladdade`); continue; }
        for (const g of gamla) await call('DELETE', `/v1/appScreenshots/${g.id}`);
        const res = [];
        for (const f of filer) res.push(await laddaUpp(set.id, path.join(mapp, f)));
        const fel = res.filter((x) => x !== 'COMPLETE');
        console.log(`${fel.length ? '✗' : '✓'} ${id} ${l.attributes.locale} ${B.typ}: ${filer.length} bilder${fel.length ? ' ' + fel.join(', ') : ''}`);
        if (fel.length) process.exitCode = 1;
      }
    }
  }
}

// Testet visas på den version som är ute. Släpps en ny version medan ett test går avbryts testet, så skicka/starta
// kräver versionen som argument och att den är READY_FOR_SALE (och att ingen nyare version väntar i granskningen).
async function kollaVersion(ver) {
  if (!/^\d+\.\d+(\.\d+)?$/.test(ver || '')) throw new Error('ange versionen som testet ska gå på, t.ex. 1.1');
  const v = await alla(`/v1/apps/${APP}/appStoreVersions?filter[platform]=IOS&limit=10`);
  const den = v.find((x) => x.attributes.versionString === ver);
  if (den?.attributes.appStoreState !== 'READY_FOR_SALE') throw new Error(`${ver} är ${den?.attributes.appStoreState || 'okänd'} – vänta tills den är READY_FOR_SALE`);
  const vantar = v.filter((x) => ['WAITING_FOR_REVIEW', 'IN_REVIEW', 'PENDING_DEVELOPER_RELEASE', 'PROCESSING_FOR_APP_STORE'].includes(x.attributes.appStoreState));
  if (vantar.length) throw new Error(`${vantar.map((x) => x.attributes.versionString).join(', ')} väntar på att släppas – testet skulle avbrytas; vänta`);
  console.log(`version ${ver} är ute – ok`);
}

async function skicka() {
  await kollaVersion(a1);
  const ex = await experiment();
  if (!ex) throw new Error('experimentet finns inte');
  // en egen reviewSubmission (ett pågående appversions-inskick får inte blandas in)
  const oppna = (await alla(`/v1/reviewSubmissions?filter[app]=${APP}&filter[platform]=IOS&limit=50`)).filter((s) => ['READY_FOR_REVIEW'].includes(s.attributes.state));
  let sub = null;
  for (const s of oppna) {
    const items = await alla(`/v1/reviewSubmissions/${s.id}/items?limit=50`);
    if (!items.length) { sub = s; break; }
  }
  sub ||= (await call('POST', '/v1/reviewSubmissions', { data: { type: 'reviewSubmissions', attributes: { platform: 'IOS' }, relationships: { app: rel('apps', APP) } } })).data;
  await call('POST', '/v1/reviewSubmissionItems', { data: { type: 'reviewSubmissionItems', relationships: { reviewSubmission: rel('reviewSubmissions', sub.id), appStoreVersionExperimentV2: rel('appStoreVersionExperiments', ex.id) } } });
  await call('PATCH', `/v1/reviewSubmissions/${sub.id}`, { data: { type: 'reviewSubmissions', id: sub.id, attributes: { submitted: true } } });
  console.log(`✓ experimentet ${ex.id} inskickat (${sub.id})`);
}

async function satt(attributes, text) {
  const ex = await experiment();
  if (!ex) throw new Error('experimentet finns inte');
  await call('PATCH', `/v2/appStoreVersionExperiments/${ex.id}`, { data: { type: 'appStoreVersionExperiments', id: ex.id, attributes } });
  console.log(`✓ ${text} (${ex.id})`);
}

const [, , cmd = 'lage', ...rest] = process.argv;
const a1 = rest.find((x) => !x.startsWith('--'));   // --om är en flagga, inte en variant
const K = { lage, skapa, bilder: () => bilder(a1), skicka, starta: async () => { await kollaVersion(a1); await satt({ started: true }, 'testet startat'); }, stoppa: () => satt({ started: false }, 'testet stoppat') };
if (!K[cmd]) { console.error(`okänt kommando ${cmd}: ${Object.keys(K).join(' | ')}`); process.exit(1); }
await K[cmd]();
