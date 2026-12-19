// Lätt lägesfråga för väntskriptet (tools/vanta-och-skicka.sh): ett eller två ASC-anrop i stället för asc-app.mjs koll,
// som gör hundratals anrop och fastnar när nyckeln är strypt (429, 19 dec 2026). Bara läsning. Skriver aldrig ut nyckeln.
//   node app/tools/vanta-lage.mjs lage <version>    versionens appStoreState (tomt om den inte finns), exitkod 2 = ASC-paus/429
//   node app/tools/vanta-lage.mjs bygge <version>   numret på bygget som är kopplat till versionen (tomt om inget)
//   node app/tools/vanta-lage.mjs byggen            de tre senaste byggena: nummer, version, processingState
import fs from 'fs';
import crypto from 'crypto';
const ISS = '08e19ca3-bbeb-4a09-8096-06f1e3eb6e4b', KID = '94H7H2CY53', APP = '6846880020';
const key = fs.readFileSync('C:/Users/palss/Downloads/AuthKey_94H7H2CY53.p8', 'utf8');
const b64 = (o) => Buffer.from(JSON.stringify(o)).toString('base64url');
function jwt() {
  const n = Math.floor(Date.now() / 1000);
  const h = b64({ alg: 'ES256', kid: KID, typ: 'JWT' }), p = b64({ iss: ISS, iat: n - 60, exp: n + 1140, aud: 'appstoreconnect-v1' });
  return `${h}.${p}.${crypto.sign('sha256', Buffer.from(`${h}.${p}`), { key, dsaEncoding: 'ieee-p1363' }).toString('base64url')}`;
}
async function get(p) {
  let till = 0; try { till = JSON.parse(fs.readFileSync('D:/GamesProjects/_lock/asc-paus.json', 'utf8')).till || 0; } catch { /* ingen paus */ }
  if (Date.now() < till) { console.error(`ASC-paus till ${new Date(till).toLocaleTimeString('sv-SE')}`); process.exit(2); }
  const r = await fetch('https://api.appstoreconnect.apple.com' + p, { headers: { Authorization: `Bearer ${jwt()}` } });
  if (r.status === 429) { console.error('429'); process.exit(2); }
  if (!r.ok) { console.error(`${r.status} ${p}`); process.exit(3); }
  return r.json();
}
const [, , cmd, ver] = process.argv;
const versioner = async () => (await get(`/v1/apps/${APP}/appStoreVersions?filter[platform]=IOS&limit=10`)).data || [];
if (cmd === 'lage') {
  const v = (await versioner()).find((x) => x.attributes.versionString === ver);
  console.log(v ? v.attributes.appStoreState : '');
} else if (cmd === 'bygge') {
  const v = (await versioner()).find((x) => x.attributes.versionString === ver);
  if (!v) { console.log(''); process.exit(0); }
  const b = await get(`/v1/appStoreVersions/${v.id}/build`).catch(() => null);
  console.log(b?.data?.attributes?.version || '');
} else if (cmd === 'byggen') {
  const b = await get(`/v1/builds?filter[app]=${APP}&sort=-uploadedDate&limit=3&include=preReleaseVersion`);
  const pre = Object.fromEntries((b.included || []).map((x) => [x.id, x.attributes.version]));
  for (const x of b.data || []) console.log(x.attributes.version, pre[x.relationships?.preReleaseVersion?.data?.id] || '?', x.attributes.processingState, x.attributes.uploadedDate?.slice(0, 16));
} else { console.error('lage <version> | bygge <version> | byggen'); process.exit(1); }
